# Seed Packs, Releases, Snapshots, Clone and Rollback

## 1. Seed Pack structure

Suggested:

```text
seed-data/worlds/
  cuny-political-philosophy/
    world.yaml
    scenarios/
      political-philosophy.json
    sources/
    media/
    README.md
```

A World can contain multiple scenario payloads.

## 2. Manifest

Example fields:

```yaml
world_key: cuny-political-philosophy
title: CUNY Political Philosophy
pack_version: 1.3.0
world_contract: kx-world-pack/v1

requires:
  ethikos_scenario_schema: ethikos-demo-scenario/v3
  fixtures:
    - isced-f

scenarios:
  - scenarios/political-philosophy.json
```

The pack must have a deterministic checksum.

## 3. Build flow

```text
DISCOVER PACK
    |
VALIDATE MANIFEST
    |
CREATE WorldRelease(status=building)
    |
CREATE domain + ekoh schemas
    |
RUN scoped migrations
    |
LOAD deterministic fixtures
    |
IMPORT scenarios
    |
COMPUTE/prepare derived indexes where required
    |
RUN integrity tests
    |
status=ready
```

Build failure:
- mark Release failed;
- preserve logs;
- do not modify current release.

## 4. Promote flow

Promotion is atomic at the control-plane pointer level:

```text
World.current_release = ready_release
```

Before promotion:
- Release must be `ready`;
- schema canaries must match;
- migration checks pass;
- seed provenance recorded;
- critical smoke tests pass.

After promotion:
- invalidate only World-scoped route/cache metadata as needed;
- existing in-flight requests remain pinned to their previously resolved Release.

## 5. Runtime mutation and dirty state

A current Release can receive legitimate live interactions:
- votes;
- new arguments;
- moderation;
- EkoH changes;
- consultation activity.

Such mutation sets:

```text
is_dirty = true
dirty_since = ...
```

Do not change the stored seed checksum to pretend the seed includes runtime changes.

## 6. Snapshot

Snapshot captures runtime state.

Recommended implementation:
- schema-level logical backup (`pg_dump`/`pg_restore` or equivalent);
- manifest including World/Release IDs and migration fingerprints;
- media manifest/checksum;
- optional search-index rebuild marker rather than backing up disposable indexes.

Snapshot restore:
- creates a new Release;
- restores into new schemas;
- validates;
- then may be promoted.

Never overwrite a current schema pair in place.

## 7. Rollback

Rollback target should be a known good snapshot/release state.

Preferred safe rollback:
1. identify frozen/known-good state;
2. clone/restore it into a new Release;
3. validate;
4. promote the new Release.

This preserves history and avoids mutating an old supposedly known state after rollback.

A faster direct pointer rollback MAY exist for local demo mode, but production-grade mode should prefer restore-to-new-release semantics.

## 8. Clone

Clone creates a new logical World from an existing World state or Seed Pack.

Examples:

```text
CUNY canonical
→ CUNY experimental
```

Cloned World gets:
- new World ID/key;
- new schema pair;
- independent future state.

## 9. Fork

"Fork" is a product-level label for clone + explicit lineage.

Store lineage metadata:

```text
parent_world_id
parent_snapshot_id or parent_release_id
reason
```

There is no live shared mutable storage after the fork.

## 10. Reset

Reset must be scoped.

Possible meanings:
- reset one imported scenario inside a Release;
- rebuild a World from Seed Pack;
- restore a Snapshot.

The UI and API must state which operation is being performed.

"Reset World" must never mean "delete whatever demo data has a prefix."

## Cross-ecosystem naming guard

`Seed Pack`, `WorldRelease` and `Snapshot` are Konnaxion Worlds lifecycle artifacts. They MUST NOT be renamed or documented as Kristal v6 `kristal_state` objects or Kristal state/exchange artifacts.

`promote_release()` changes the Konnaxion-local `World.current_release` pointer. It does not perform host Runtime Pack activation, does not derive from Kristal `actionability`, and does not confer Kristal validation/recognition authority.


## 11. Universe composition

World Seed Packs remain the lifecycle artifact for isolated WorldReleases. Multi-World installation/composition uses `kx-universe-pack/v1` as documented in `21_UNIVERSE_PACKS.md`. A Universe Pack references exact World Pack versions; it never merges their schemas or business data.

<!-- operations-documentary-03-20261211:begin -->
## 12. Organisation-operations — candidate recovery boundary (2026-12-11)

This is a proposed use case for review; sections 1–11 and the current host private-row marker policy remain authoritative. In particular the [private clone row policy](../../status/2026-12-07-private-clone-row-policy.md) narrows the meaning of Snapshot completeness. A seed, WorldRelease, lifecycle Snapshot, private disaster-recovery backup and Kristal State are different objects. The Kristal design neither changes lifecycle semantics nor grants any new operation.

For an authorized semantic export, pin the instance identity, Universe, World, exact WorldRelease, owner scope, source revision and observed migration/seed provenance. Resolve the release before reading, and require a coherent read point across relevant planes; fail on scope change. Derived indices and public reference catalogues are not private state. Do not copy the global catalogue into each release. An immutable artifact reference must not be resolved through a later current-release alias.

For the candidate private recovery linkage, record the exact recovery scope, consistency point, version/compatibility evidence, required control-plane and domain/auxiliary dependencies and media policy under the responsible owner. A lifecycle Snapshot intentionally excludes host models marked `worlds_clone_rows = False`; it is not a complete backup of those private rows. A Kristal export/import must never be used to bypass that policy by inserting private rows into a new or different release, including a clone, fork, snapshot restore or rollback. A distinct disaster-recovery policy for non-clonable data, retaining original ownership and release identity, is OPEN; no exception, restoration recipe or activation authorization is granted here. Preserve the separate active-release repair procedure and its pins; no seed rebuild or promotion to repair private schema.

Acceptance candidate: two isolated synthetic Worlds with exact release provenance, negative cross-scope/clone cases, missing dependency and mismatched migration refusal, integrity of both schema planes and explicit evidence of excluded private rows. Any separately approved disaster-recovery drill must be isolated and compatible, with no production pointer changes. See [security and failure modes](12_SECURITY_AND_FAILURE_MODES.md) and [v7 boundary](23_KRISTAL_V7_BOUNDARY.md).
<!-- operations-documentary-03-20261211:end -->
