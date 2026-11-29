# Migration / 移行

## Workspace database schema

- Current schema: **v7** (since b12). Opening an older
  database (b7–b11 shapes) migrates it in place: data,
  citation keys, notes, rights-observation history and
  research history are preserved, and a pre-migration backup
  (`<db>.pre-migration-v<old>.bak`, permissions 0600) is
  written first. Measured in `docs/rc1-verification.md` §34.
- A database from a **newer** schema is refused
  (`FutureSchemaError`) and left byte-identical — downgrading
  the software never silently rewrites newer data.
- Project-level moves between machines: use the portable
  JSON export/import (strictly validated; imported trust is
  downgraded to `imported_unverified` and re-verified on
  use) or copy a SQLite backup. See
  `docs/workspace-backup-restore.md` and
  `docs/project-import-export.md`.

## Version-to-version

- **b11 → b12**: schema v6 → v7 (research plan/task tables).
  Automatic on first open, as above.
- **b12 → rc1**: no schema change (v7), no data migration.
  Packaging change only: the wheel now bundles
  `libraries.yaml`; `GLM_LIBRARIES_YAML` can override the
  registry location.
- **Any earlier beta → rc1**: install the new wheel over the
  old environment (`pip install --upgrade <wheel>`), open
  the workspace once, confirm the pre-migration backup
  exists, then proceed.

## Rollback

Restore the pre-migration backup with the build that wrote
it, or keep the older wheel installed in a separate venv —
schema refusal on downgrade is deliberate, so plan the
rollback *before* the first open with a newer build.
