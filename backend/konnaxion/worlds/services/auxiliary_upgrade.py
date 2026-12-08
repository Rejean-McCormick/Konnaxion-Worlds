"""Controlled additive migration of an existing current auxiliary schema."""
from django.apps import apps
from django.conf import settings
from django.db import connection, migrations, transaction
from django.db.migrations.executor import MigrationExecutor

from ..db import validate_schema_name
from ..models import World, WorldRelease
from .audit import audit
from .provisioning import (
    AUXILIARY_MIGRATION_APPS,
    _leaf_targets,
    _migration_scope,
    migration_fingerprint,
)
from .schema import CANARY_TABLE, validate_release_schemas

ALLOWED_FAILED_CHECKS = {
    "auxiliary_business_tables_ok", "auxiliary_migrations_ok", "public_fallback_guard_ok",
}
LEGACY_PATH_SQL = "SET LOCAL search_path TO ekoh_smartvote, public"


class AuxiliaryUpgradeBlocked(RuntimeError):
    pass


def additive_tables(plan, allowed_migrations):
    """Only new tables with the host's existing non-copy policy may be created."""
    names = []
    for migration, backwards in plan:
        label = f"{migration.app_label}.{migration.name}"
        if backwards or label not in allowed_migrations:
            raise AuxiliaryUpgradeBlocked(f"Migration outside the approved forward set: {label}")
        operations = migration.operations
        if (
            len(operations) != 2
            or type(operations[0]) is not migrations.RunSQL
            or operations[0].sql != LEGACY_PATH_SQL
            or operations[0].reverse_sql != migrations.RunSQL.noop
            or operations[0].state_operations
            or type(operations[1]) is not migrations.CreateModel
            or not migration.atomic
        ):
            raise AuxiliaryUpgradeBlocked(f"Migration is not an additive table creation: {label}")
        model = apps.get_model(migration.app_label, operations[1].name)
        if model is None or getattr(model, "worlds_clone_rows", True) is not False:
            raise AuxiliaryUpgradeBlocked(f"Missing private-row policy for {label}")
        table = model._meta.db_table
        if operations[1].options.get("db_table") != table or table in names:
            raise AuxiliaryUpgradeBlocked(f"Unexpected table for {label}")
        names.append(table)
    return set(names)


def check_existing_release(release):
    domain = validate_schema_name(release.domain_schema)
    auxiliary = validate_schema_name(release.ekoh_schema)
    if domain == auxiliary or {domain, auxiliary} & {"public", "ekoh_smartvote"}:
        raise AuxiliaryUpgradeBlocked("The release does not own two distinct local schemas.")
    checks = validate_release_schemas(release)
    failed = {
        key for key, passed in checks.items()
        if (key.endswith("_ok") or key.endswith("_exists")) and not passed
    }
    unknown = failed - ALLOWED_FAILED_CHECKS
    if unknown:
        raise AuxiliaryUpgradeBlocked(f"Existing release needs separate review: {', '.join(sorted(unknown))}")
    return checks


def update_auxiliary_canary(release, fingerprint):
    schema = connection.ops.quote_name(validate_schema_name(release.ekoh_schema))
    name = connection.ops.quote_name(CANARY_TABLE)
    with connection.cursor() as cursor:
        cursor.execute(
            f"UPDATE {schema}.{name} SET migration_fingerprint = %s "
            "WHERE world_id = %s AND release_id = %s AND schema_kind = %s "
            "AND migration_fingerprint = %s",
            [fingerprint, release.world_id, release.pk, "auxiliary", release.ekoh_migration_fingerprint],
        )
        if cursor.rowcount != 1:
            raise AuxiliaryUpgradeBlocked("Auxiliary canary changed before update.")


def inspect_or_upgrade(world_id, release_id, *, allowed_migrations, apply=False):
    if connection.vendor != "postgresql" or getattr(settings, "KONNAXION_CONTROL_SCHEMA", "public") != "public":
        raise AuxiliaryUpgradeBlocked("This command requires PostgreSQL with a public control schema.")

    with transaction.atomic(durable=True):
        with connection.cursor() as cursor:
            if not apply:
                cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            cursor.execute("SET LOCAL search_path TO public")
            cursor.execute("SET LOCAL lock_timeout TO '5s'")
        worlds = World.objects
        releases = WorldRelease.objects
        if apply:
            worlds = worlds.select_for_update()
            releases = releases.select_for_update()
        world = worlds.get(pk=world_id)
        if world.current_release_id != release_id:
            raise AuxiliaryUpgradeBlocked("The current release changed after selection.")
        release = releases.get(pk=release_id, world_id=world_id)
        if release.status != WorldRelease.STATUS_CURRENT:
            raise AuxiliaryUpgradeBlocked("The selected release is not current.")

        checks = check_existing_release(release)
        missing = set(checks["auxiliary_missing_tables"])
        with _migration_scope(release.ekoh_schema, rewrite_legacy_auxiliary=True):
            executor = MigrationExecutor(connection)
            executor.loader.check_consistent_history(connection)
            targets = _leaf_targets(executor, AUXILIARY_MIGRATION_APPS)
            plan = executor.migration_plan(targets)
            creates = additive_tables(plan, allowed_migrations)
            if creates != missing:
                raise AuxiliaryUpgradeBlocked("The plan does not exactly account for the missing tables.")
            if not plan and not checks["ok"]:
                raise AuxiliaryUpgradeBlocked("The migration ledger is current but the schema is not ready.")
            labels = [f"{migration.app_label}.{migration.name}" for migration, _ in plan]
            outcome = {"release_id": release_id, "migrations": labels, "tables": sorted(creates)}
            if not plan or not apply:
                return {**outcome, "status": "planned" if plan else "ready"}
            executor.migrate(targets, plan=plan)

        # SET LOCAL inside a successful savepoint outlives the savepoint.
        # Put control-plane writes back on public before updating the release.
        with connection.cursor() as cursor:
            cursor.execute("SET LOCAL search_path TO public")
        fingerprint = migration_fingerprint(schema=release.ekoh_schema, app_labels=AUXILIARY_MIGRATION_APPS)
        update_auxiliary_canary(release, fingerprint)
        release.ekoh_migration_fingerprint = fingerprint
        release.save(update_fields=["ekoh_migration_fingerprint"])
        after = validate_release_schemas(release)
        if not after["ok"]:
            raise AuxiliaryUpgradeBlocked("Validation after migration failed; changes rolled back.")
        release.validation_report_json = {
            **(release.validation_report_json or {}), **after,
        }
        release.save(update_fields=["validation_report_json"])
        audit(event_type="release_auxiliary_upgraded", world=world, release=release,
              metadata={"migrations": labels, "tables": sorted(creates)})
    return {**outcome, "status": "applied"}
