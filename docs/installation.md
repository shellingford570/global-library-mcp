# Installation / インストール

Global Library MCP 1.0.0rc1. Software licence: Apache-2.0
(see `LICENSE`). Library materials and models have their own
licences — see `docs/rights-policy.md` and `docs/model-guide.md`.

## Requirements

- Python 3.11 or later (3.12 verified), pip, and (for the web
  UI tests only) Node.js for Playwright.
- No paid API key is required for the Research Beta feature
  set. No LLM is configured by default.

## From a built wheel (recommended for users)

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install global_library_mcp-1.0.0rc1-py3-none-any.whl
global-library-mcp --help
global-library-mcp doctor        # offline configuration check
global-library-mcp web --workspace --port 8000
```

Open http://127.0.0.1:8000 . The wheel is self-contained: the
library registry (`libraries.yaml`) is bundled inside the
package (`global_library_mcp/data/libraries.yaml`); an
operator can override it with `GLM_LIBRARIES_YAML`.
Verified for rc1 in a clean virtual environment: CLI help,
`doctor`, web `/health` + `/api/libraries`, and MCP stdio
(initialize + tools/list, 15 tools) — see
`docs/rc1-packaging.md`.

## From source (development)

```bash
git clone https://github.com/shellingford570/global-library-mcp
cd global-library-mcp
python3 -m venv .venv && . .venv/bin/activate
pip install -e '.[test]'
pytest
```

## Docker

```bash
docker compose up --build   # serves the web UI on :8000
```

The image runs as a non-root user, the compose file drops all
capabilities and mounts the filesystem read-only. Docker was
**not** re-verified in the rc1 packaging round (no container
runtime in the verification VM); the Dockerfile is unchanged
since its last verified build — see `docs/rc1-packaging.md`.

## Models (optional)

Semantic search (MiniLM) and the shadow NLI model are
optional local models; without them the corresponding
features report `unavailable` / `not_checked` and everything
else works. See `docs/model-guide.md`.

## Configuration

Copy `.env.example` to `.env` (or export the variables) and
adjust. Nothing secret is required for local use. Data
locations, backup and upgrade: `docs/backup-and-restore.md`
(canonical: `docs/workspace-backup-restore.md`) and
`docs/migration.md`.

## Uninstall

```bash
pip uninstall global-library-mcp
```

Your workspace database is NOT removed by uninstalling; it
lives in the OS user data directory (Linux:
`~/.local/share/global-library-mcp/`, macOS:
`~/Library/Application Support/GlobalLibraryMCP/`, Windows:
`%LOCALAPPDATA%\GlobalLibraryMCP\`) or at `GLM_WORKSPACE_PATH`
when set. Delete that directory manually if you want the
research data gone too.
