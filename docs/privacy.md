# Privacy / プライバシー

Canonical summary. Detail: `docs/workspace-privacy.md`,
`docs/b9-audit-logging.md`, `docs/rc1-security-review.md`.

## Local-first

- The research workspace is a local SQLite database in your
  OS user data directory (override: `GLM_WORKSPACE_PATH`),
  file permissions 0600, directory 0700. There is no account,
  no telemetry, and no analytics.
- **Database encryption is NOT implemented.** Protection is
  the file permissions above plus your OS account. This is a
  stated limitation, not a feature.

## What leaves your machine

- Search queries go only to the library APIs you selected,
  over HTTPS, under per-operation request/byte budgets.
- In the default (Research Beta) configuration **no user
  data is sent to any LLM** — the beta paths make zero LLM
  calls, which a trap-route test verifies. The experimental
  AI answering path is off unless an operator explicitly
  configures a provider.
- The external MCP profile (experimental, not for
  production) applies server-side consent per data class and
  per library, per-user budgets, and an audit log that
  records pseudonymised user ids and tool outcomes — never
  research content. Research data, workspace contents and
  OCR text are not sent to external AI by any profile in
  this build (see `docs/rights-policy.md`).

## Logs and errors

- Errors returned to clients pass through `sanitize_error`,
  which redacts credentials in URLs and in header/key=value
  shapes (rc1 §30). Server logs contain no API keys; the
  beta configuration uses no API keys at all.
- The external audit log is bounded (~10 MiB) and
  pseudonymised with an operator HMAC key when configured.

## Deleting your data

Delete the workspace database file (see
`docs/installation.md` for its location) and any backups you
made. Uninstalling the package does not delete it.
