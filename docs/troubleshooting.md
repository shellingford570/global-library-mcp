# Troubleshooting / トラブルシューティング

Start with `global-library-mcp doctor` — it checks the
configuration offline and names what is missing. The
`auth_config` check failing simply means no production IdP
is configured (expected for local use; the external profile
fails closed by design).

## Installation / startup

| Symptom | Cause / fix |
|---|---|
| `command not found: global-library-mcp` | The venv is not activated, or the install used a different Python. Use the venv's absolute path (MCP clients need this anyway). |
| Web UI opens but library list is empty | Registry not found in very old builds. rc1 bundles `libraries.yaml` in the wheel; upgrade, or set `GLM_LIBRARIES_YAML` to a registry file. |
| Port already in use | Another server is running; choose `--port` or stop it. |
| Workspace section is hidden | Start with `web --workspace`. Workspace mode binds to loopback only and refuses other hosts. |

## Search / upstream

| Symptom | Explanation |
|---|---|
| A library errors while others succeed | Partial results are by design. Gallica may answer 403, Finna may be unreachable, the NDL *page* API currently answers upstream 500 — the UI shows the error per library instead of failing the whole search. |
| DPLA / Europeana report `authentication_required` | No API key was issued for this project. This is a state, not a bug; the project does not self-issue keys. |
| "No evidence found" | Nothing verifiable was found within the request budget in the selected libraries. It does not mean the material does not exist — widen libraries/mode or check the original catalogues directly. |
| Semantic ranking says unavailable | The optional MiniLM model is not installed. See `docs/model-guide.md`; other ranking modes are unaffected. |

## MCP clients

| Symptom | Fix |
|---|---|
| Client shows no tools | Use the venv's **absolute** path as `command` and `["mcp"]` as args; GUI apps do not inherit your shell PATH. Restart the client fully. |
| Claude Code connected but tools not run in-session | In-app sessions may need the client's own account sign-in; the registration/health check is separate (see `docs/mcp-clients.md`). |
| ChatGPT cannot add the server | ChatGPT only accepts remote (SSE / Streamable HTTP) servers or a Secure MCP Tunnel; a local stdio server cannot be registered, and the Plus route is unconfirmed. See `docs/mcp-clients.md` §rc1. |

## Workspace data

| Symptom | Fix |
|---|---|
| Database will not open after a downgrade | A newer schema (v7) is refused by older builds by design (`FutureSchemaError`). Use the matching version or restore a backup with the newer build. |
| Import rejects a file | Imports are strict: duplicate JSON keys, non-finite numbers, oversize/deep structures and unknown references reject the whole file (nothing is partially imported). |
| Backup checksum mismatch | The file was modified or corrupted; `inspect_backup` reports the actual sha256. Restore from an intact backup. |
