# Host-owned non-clonable row policy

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
