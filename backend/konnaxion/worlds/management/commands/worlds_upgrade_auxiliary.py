import json

from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError

from konnaxion.worlds.models import World
from konnaxion.worlds.services.auxiliary_upgrade import AuxiliaryUpgradeBlocked, inspect_or_upgrade


class Command(BaseCommand):
    help = "Plan or apply an explicitly selected additive auxiliary WorldRelease upgrade."

    def add_arguments(self, parser):
        parser.add_argument("--universe")
        parser.add_argument("--release-id", action="append", type=int, default=[])
        parser.add_argument("--allow-migration", action="append", required=True)
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--strict", action="store_true", help="Exit unsuccessfully if a release is blocked.")

    def handle(self, *args, **options):
        requested = set(options["release_id"])
        if options["apply"] and (not requested or min(requested) < 1):
            raise CommandError("--apply requires one or more explicit positive --release-id values.")
        worlds = World.objects.filter(current_release__isnull=False)
        if options["universe"]:
            worlds = worlds.filter(universe__key=options["universe"])
        if requested:
            worlds = worlds.filter(current_release_id__in=requested)
        rows = list(worlds.order_by("universe__key", "key").values_list(
            "pk", "universe__key", "key", "current_release_id",
        ))
        if not rows or requested - {row[3] for row in rows}:
            raise CommandError("One or more requested current releases were not found.")

        counts = {}
        for world_id, universe, key, release_id in rows:
            try:
                result = inspect_or_upgrade(
                    world_id, release_id, allowed_migrations=set(options["allow_migration"]),
                )
            except (AuxiliaryUpgradeBlocked, DatabaseError, RuntimeError, ValueError) as exc:
                result = {"release_id": release_id, "status": "blocked", "detail": str(exc)}
            self.stdout.write(json.dumps({"universe": universe, "world": key, **result}, ensure_ascii=True))
            status = result["status"]
            counts[status] = counts.get(status, 0) + 1
        self.stdout.write(json.dumps({"summary": counts}, ensure_ascii=True))
        if counts.get("blocked") and (options["apply"] or options["strict"]):
            raise CommandError("At least one release was blocked by the read-only plan.")
        if not options["apply"]:
            return

        for world_id, universe, key, release_id in rows:
            try:
                result = inspect_or_upgrade(
                    world_id, release_id, allowed_migrations=set(options["allow_migration"]), apply=True,
                )
            except (AuxiliaryUpgradeBlocked, DatabaseError, RuntimeError, ValueError) as exc:
                raise CommandError(f"Stopped at release {release_id}: {exc}") from exc
            self.stdout.write(json.dumps({"universe": universe, "world": key, **result}, ensure_ascii=True))
