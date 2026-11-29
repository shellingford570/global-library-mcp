# Backup and restore / バックアップと復元

Canonical entry point; the full specification is
`docs/workspace-backup-restore.md`.

- **Backup**: from the workspace UI/API (エクスポート/バックアップ)
  or `WorkspaceStore.backup(path)`. A backup records its
  sha256; `inspect_backup` recomputes it, so a modified or
  corrupted file is detectable before you restore it.
  Backup files are written with permissions 0600.
- **Restore**: restoring swaps in the backup's contents and
  writes a pre-restore backup first. Restored trust states
  are downgraded (`restored_unverified`) — a restore never
  resurrects evidence as currently verified; re-verify
  before relying on it.
- **Project portability**: for moving one project (rather
  than the whole database) use the portable JSON
  export/import (`docs/project-import-export.md`); imports
  are strictly validated and imported trust is downgraded
  to `imported_unverified`.
- **Not yet measured**: a dedicated restore-failure rollback
  / restore-time exclusion measurement does not exist
  (recorded in `docs/rc1-verification.md` §34); the store
  lock and the b7–b12 backup tests are the current cover.
- Keep backups outside the repository; workspace data must
  never be committed (`.gitignore` enforces `*.db`).
