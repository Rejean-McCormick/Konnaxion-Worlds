# Host-owned non-clonable row policy

<!-- ekoh-local-20261210:begin -->
**Operational follow-up (2026-12-10):** [active-release repair note](2026-12-10-active-release-repair.md). The clone-row policy is unchanged; historical active-release schema repair is a separate operation, not a clone or promotion.
<!-- ekoh-local-20261210:end -->

Worlds owns schema creation and release state copying. A host Django model
may declare `worlds_clone_rows = False` on its class (not on `Meta`). The
installed model registry is the policy source; callers cannot override it.
Tables remain provisioned and validated. The clone engine excludes their
rows from INSERT SELECT for both schema planes and verifies the target is
empty before and after transfer, including after persona remapping. The
release copy transaction checks both planes for retained tables with foreign
keys to excluded tables and refuses inconsistent policy rather than silently
losing dependent rows. Existing models without a marker retain legacy clone
behavior. No DDL or migration changes and no source row deletion.

Fork, snapshots, restore and rollback share clone_release_state. Promotion
of a newly cloned release therefore retains the empty private tables.
Promotion of an existing release is not a clone and does not delete data.
Snapshots are not backups of non-clonable data; those data remain bound to
the original release. This policy is not an export/backup sanitization
system; external database dumps and historical copies need separate controls.
Every process performing clones must run the updated Worlds source and
installed host models. EkoH integration tests in the host exercise real
PostgreSQL clone paths and direct physical counts.

## Operator qualification / closeout

KonnaxionDiag v4.2.5 `ekoh-validation` run `20261208T005331Z-035c6f17` (2026-12-07 evening America/Toronto) passed N00/N02/N03/N04; N02 took 166.4 s and includes the two real physical clone scenarios in the host. This establishes the tested host policy behavior, not a separate full Worlds suite or production release qualification. No additional code or version/lock changes in GC4. The canonical specification, ownership matrix, failure modes, test plan and operations runbook now reflect this policy.
