# Active release repair — EkoH and reference consistency (2026-12-10)

**Scope:** local operator evidence, active WorldRelease maintenance; no change to seed-pack, release or engine semantics. Konnaxion_Worlds is the canonical owner of schema provisioning, validation, release identity, promotion and clone policies. The host owns its migrations, CITE-F fixture and private-model markers.

## Incident and recovery choice

The local server applied host migrations `ekoh.0004_experience_revision`, `0005_competence_revision`, `0006_experience_consent` to the host auxiliary schema, but an existing FakePlant active release (132, r1) lacked those tables in its release-specific EkoH schema. The personal dossier endpoint returned HTTP 503. A build of candidate 138 (r2 from seed pack `fp-electromecanique-informatique@1.0.0`) reached ready and had all three tables. It was not promoted; rebuilding from seed is not the appropriate recovery for existing working state.

The generic `worlds_clone_rows = False` policy of 7 December remains authoritative. Provision and validate the private tables; do not copy private rows into cloned targets. Do not use a release promotion, fork, snapshot or restore as a substitute for a scoped migration of an existing release. Existing pointers, source state and domain data must remain intact.

## Additive upgrade pack

`Konnaxion-Mise-a-Niveau-EkoH.zip` installs the reviewed local maintenance command `worlds_upgrade_auxiliary` in the Worlds engine checkout (development 0.3.7). It uses the host migration plan and proper release-scoped schema context. It checks current active release identity and the approved additive migrations, locks the control rows, updates auxiliary fingerprint/canary and validates before committing. Failures roll back that release. Any further domain or reference discrepancy blocks the plan. Do not change package delivery pins or bypass normal delivery qualification.

Operator preflight from the extracted package: `Mettre-a-niveau-EkoH.ps1` (read-only planning; selection by `-Univers` or `-ReleaseId`). Application requires explicit selection and `-Mode Appliquer -ReleaseId ...` after copy qualification. The original optional ESCO PostgreSQL import mode is independent, is not required by the local SQLite reference choice, and must not run implicitly. No commands are executed by this documentation update.

## Historical 44-release repair

Audit identified 44 blocked active releases with identical historical domain migration and reference consistency discrepancies. `Konnaxion-Correctif-44-Releases.zip` provides the bounded repair, not an unrestricted schema reconciler:

- Two reviewed ethiKos migrations for publication subject identity and receipt fields.
- Three EkoH additive private-table migrations.
- CITE-F fixture: preserve the 52 existing rows and add the 61 missing codes only. Verify identifiers, labels, parents, depths and paths before/after.
- Verify active release ID and baseline fingerprints; update domain and auxiliary canaries and fingerprints, validate and record an audit event in one transaction.
- Plan uses read-only transactions. Apply one explicit active release per invocation. On failure rollback; replay returns `already_ready`. No promotion, seed reimport, deletion, or source clone.

Use the reviewed pack and its plan, not manual fingerprint edits. `Reparer-Releases-EkoH.ps1` is the read-only plan; `-ReleaseId <ID> -Appliquer` is an explicit mutation requiring operator approval. A change from the recorded baseline must be diagnosed, never forced.

## Evidence (operator logs)

- Candidate 138: ready, all three tables, active pointer remained 132.
- All 44 plans reported planned; PostgreSQL qualification returned PASS for rollback, active release identity, subject UUID conversion, 52 preserved + 61 added, replay.
- Pilot release 69, Cuba: applied then already_ready. This transcript alone does not prove completion of all other 43.
- FakePlant diagnostic on 10 December: six active releases 132–137 PASS_SCHEMA. Playwright scenario ran on 132 and passed 5/6/5 discovery. No promotion to 138 required.
- Full 55-World catalogue health, other 43 applications, backups/restores, production/capsule qualification remain to be independently checked when required.

The catalogue is a public reference owned by the Konnaxion host (local immutable SQLite option); no per-release catalogue replication or new Worlds storage ownership is introduced. The private dossier tables remain in each release auxiliary schema. This note does not alter the 7 December clone policy or the published engine lock.
