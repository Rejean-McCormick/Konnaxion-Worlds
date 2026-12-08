"""Narrow recovery gate: a new release may provision omitted private tables.

No live schema migration, no general health bypass, no seed rebuild.
Host callers must identify the exact migration gap and owner-declared private
models; this gate never authorizes copying rows from those tables.
"""
from __future__ import annotations

GOOD_FLAGS = (
    'domain_schema_exists', 'auxiliary_schema_exists', 'domain_canary_ok',
    'auxiliary_canary_ok', 'domain_business_tables_ok', 'domain_migrations_ok',
    'domain_migration_fingerprint_ok', 'auxiliary_migration_fingerprint_ok',
    'fixture_checksum_ok', 'fk_isolation_ok',
)
BAD_FLAGS = ('auxiliary_business_tables_ok', 'auxiliary_migrations_ok', 'public_fallback_guard_ok')


def exact_private_schema_gap(report: dict, *, expected_tables: frozenset[str],
                             expected_migrations: frozenset[str],
                             non_clonable: frozenset[str]) -> bool:
    """Only a known absent-private-table gap, not damaged or partially applied DDL."""
    return bool(
        expected_tables and expected_migrations
        and expected_tables <= non_clonable
        and report.get('ok') is False
        and all(report.get(key) is True for key in GOOD_FLAGS)
        and all(report.get(key) is False for key in BAD_FLAGS)
        and report.get('domain_missing_tables') == []
        and report.get('domain_missing_migrations') == []
        and report.get('fk_isolation_violations') == []
        and isinstance(report.get('auxiliary_missing_tables'), list)
        and frozenset(report['auxiliary_missing_tables']) == expected_tables
        and isinstance(report.get('auxiliary_missing_migrations'), list)
        and frozenset(report['auxiliary_missing_migrations']) == expected_migrations
    )
