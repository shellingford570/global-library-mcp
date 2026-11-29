# MCPクライアント接続ガイド / MCP client guide

Global Library MCP は stdio 型の MCP サーバーです
（起動コマンド：`global-library-mcp mcp`）。

**検証状況の区別**：
- **実接続検証済み**：
  - 公式Python SDKクライアント（MCPプロトコルレベル：
    initialize／ツール一覧15件／実ツール呼び出し）
  - **Claude Code**（2026-11-25）：`claude mcp add` で登録し、
    アプリのヘルスチェックで `✔ Connected` を確認。アプリ内
    セッションからのツール実行は Anthropic ログインが必要なため
    本環境では未実施。
  - 公式Python SDKクライアントから `research_materials`
    （quick／standard）、`search_catalog` を実際に呼び出し、
    正常な応答を確認（2026-11-25、b3.1修正後）。
- **設定例のみ（未検証）**：Claude Desktop、Cursor、
  Google Antigravity — 各アプリ上での接続確認は行っていません。
  動作を保証するものではありません。

The server speaks MCP over stdio (`global-library-mcp mcp`).
Protocol-level connection (initialize, 15 tools listed, a real tool
call) is verified with the official Python SDK client. The GUI
clients below are **configuration examples only** — not individually
connection-tested.

先にインストールを済ませてください
（[quickstart.md](quickstart.md)）。以下の例では、インストールした
仮想環境の絶対パスを使います。`which global-library-mcp`
（Windowsは `where global-library-mcp`）で確認できます。

## Claude Desktop

設定ファイル：

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "global-library": {
      "command": "/path/to/.venv/bin/global-library-mcp",
      "args": ["mcp"]
    }
  }
}
```

## Claude Code

```sh
claude mcp add global-library /path/to/.venv/bin/global-library-mcp mcp
```

## Cursor

`~/.cursor/mcp.json`（グローバル）またはプロジェクトの
`.cursor/mcp.json`：

```json
{
  "mcpServers": {
    "global-library": {
      "command": "/path/to/.venv/bin/global-library-mcp",
      "args": ["mcp"]
    }
  }
}
```

## Google Antigravity

設定ファイル：`~/.gemini/config/mcp_config.json`
（ワークスペース単位は `.agents/mcp_config.json`）。
`mcpServers` の下に `command`（stdio）で登録します
（公式ドキュメント：https://antigravity.google/docs/ide/mcp/）。

```json
{
  "mcpServers": {
    "global-library": {
      "command": "/path/to/.venv/bin/global-library-mcp",
      "args": ["mcp"]
    }
  }
}
```

## その他の stdio 対応クライアント

`command` に上記の実行ファイル、`args` に `["mcp"]` を指定する
形式のクライアントであれば同じ設定で接続できます。

## ChatGPT について

ChatGPT はローカル stdio サーバーを直接登録できません。
OpenAI公式ドキュメント（https://platform.openai.com/docs/guides/developer-mode）
によれば、ChatGPT が接続できるのは Server URL で指定するリモート
MCP サーバー（Plugins のカスタムMCPサーバー）で、対応プロトコルは
SSE と streaming HTTP のみです。stdio は対象外です。

そのため本サーバーを ChatGPT から使うには、次のいずれかが必要です。

1. サーバーを Streamable HTTP トランスポートで公開ホスティングする
   （本リリースにはリモート公開機能は含まれていません）
2. OpenAI の Secure MCP Tunnel でローカルサーバーを中継する
   （公式に用意された方式ですが、本プロジェクトでは未検証であり、
   動作を保証しません）

現時点では ChatGPT からの直接接続は **未対応** です。

## 利用できるツール（15件）

`search_catalog`、`research_materials`、`get_page_text`、
`verify_original_page`、`compare_documents` ほか。
AI回答系ツールは Research Beta の初期設定では無効です。

## b4追補：Streamable HTTPと検証状況（2026-11-25）

- **Streamable HTTP（ローカル）実装済み・実接続検証済み**:
  `global-library-mcp mcp --transport streamable-http --host 127.0.0.1 --port 8001`
  で起動し、公式Python SDKクライアントとMCP Inspector CLIの両方から
  initialize／tools/list／tools/callを確認した。stdioと同じ
  LibraryServiceを共有する。初期バインドは127.0.0.1で、DNS
  リバインディング対策（Host/Origin許可リスト）が有効。
  認証機能は内蔵されていないため、外部公開には使わないこと。
- **読み取り専用プロファイル**: `--profile research` で実験的
  ツール `research_question` を公開対象から外す（14ツール）。
  全ツールに読み取り専用アノテーション（readOnlyHint）が付いた。
- **MCP Inspector**: CLIモードで検証済み（stdioのtools/list・
  tools/call、HTTPのtools/list）。
- **ChatGPT**: 接続準備は `docs/chatgpt-connectivity.md` に分離
  した。Secure MCP Tunnel方式なら既存のstdioサーバーをそのまま
  使える（tunnel-clientがstdioコマンドを中継できる）ことが公式
  文書で確認できたが、トンネルの作成自体は未実施であり、
  **ChatGPT接続は引き続き未対応（準備のみ）**。
- **Google Antigravity**: stdioの設定例のみ（未検証）。

## b6: multilingual options on research_materials

`research_materials` accepts optional `languages`,
`expand_multilingual`, `expand_historical`, `author`,
`title`, `year_from`, `year_to` and `ocr_required`. The
response gains a `discovery` block (query language, every
variant used with kind/relation/reason, skipped candidates
with reasons, ambiguous authors) and per-material
`matched_variant`, `discovery_reasons`, `work_link`,
`author_link`, `duplicate_group` and, for DDB records,
`bsb_handoff`. Tool counts are unchanged (15 full / 14
research profile).

Final-review clarification: `search_catalog` and
`search_across_libraries` are plain bibliographic searches —
no multilingual expansion and no structured filters. Those
live only on `research_materials`, in all modes including
Quick. The discovery block distinguishes planned variants
from executed ones (`variant_execution`).

## b8: new libraries through the same tools

Tool counts and profiles are unchanged in b8 (15 full / 14
research). The new adapters are reachable through the
existing tools by `library_id`: `finna`, `finland-nl-digi`
(ID-addressed, via the Finna handoff), `kb-delpher`,
`japan-search`, and `dpla` (which reports
`authentication_required` until an operator configures a
key - none was issued for this project). `list_libraries`
now returns 31 registry entries, including research-only
records (e.g. `bne`, `onb-anno`) that have no adapter.

## b7: MCP and the research workspace

The b7 research workspace (projects, saved documents,
citations, notes) is **not** exposed through MCP. Tool
counts and profiles are unchanged (15 full / 14 research,
all research tools read-only), the research profile still
has no write tools, and no MCP call can read or modify
workspace data. Workspace data is reachable only through
the local web UI/API of a workspace-enabled server.
Workspace MCP tools are a future candidate that would
require separate approval plus an authentication and audit
design (see docs/b7-research-workspace.md).

## b9: the external-research profile (2026-11-27)

A third profile now exists: `--profile external-research`
(port 8002 by convention). It is a SEPARATE server built only
from an allowlist of 9 read-only tools (search, fetch,
list_libraries, get_library_capabilities, get_document_rights,
(final review: reduced to search, fetch, list_libraries,
get_library_capabilities, get_document_rights),
with OAuth 2.1 token validation, per-tool scopes, server-side
consent, per-user budgets and an independent external
transfer rights policy. It never exposes the workspace, the
AI answering tool, OCR full text or image binaries.

ChatGPT status, updated by the 2026-11-27 official research
(docs/b9-openai-compatibility.md): custom MCP connections are
documented for Business and Enterprise/Edu (full MCP) and
Pro (read/fetch); no official route is documented for Plus.
The connection route for this project is Secure MCP Tunnel;
the runbook is docs/chatgpt-connection.md /
docs/secure-mcp-tunnel.md. **Not connected**: no tunnel has
been created and no ChatGPT connection has been made; both
need separate approval. Local clients (Claude Code etc.)
keep using stdio with the full/research profiles as before.

## rc1 (§32): client-by-client routes, re-checked 2026-11-29

Checked against official documentation on 2026-11-29. Only
routes the vendors document are listed; anything else is
marked unconfirmed rather than implied.

| Client | Local stdio | Local Streamable HTTP | Remote MCP | Auth | Status for this server |
|---|---|---|---|---|---|
| Claude Code | yes (`claude mcp add … mcp`) | yes | yes | client account | **Verified 2026-11-25**: registered, health check `✔ Connected`; in-session tool runs need the client's own Anthropic sign-in |
| Claude Desktop | yes (`claude_desktop_config.json`, command/args) | via config | custom connectors (remote URL) | client account | Config example only — not connection-tested in this project |
| Cursor | yes (`mcp.json`, stdio) | yes | yes (OAuth) | manual / OAuth | Config example only |
| VS Code (Copilot) | yes (`.vscode/mcp.json`, top-level `servers`; or portable `.mcp.json`, top-level `mcpServers`) | yes | yes | OAuth / env | Config example only |
| ChatGPT (web) | **no** | **no** (not directly) | yes — public HTTPS endpoint (SSE / streaming HTTP) as a plugin, or a local server via Secure MCP Tunnel | OAuth / none / mixed | **Not connected.** No tunnel created, no connection made |
| Google Antigravity | yes (`mcp_config.json`) | — | — | manual | Config example only |

VS Code example (VS Code format, `.vscode/mcp.json`):

```json
{
  "servers": {
    "global-library": {
      "type": "stdio",
      "command": "/path/to/.venv/bin/global-library-mcp",
      "args": ["mcp"]
    }
  }
}
```

### ChatGPT and the Plus question — stated honestly

OpenAI's own documents, checked 2026-11-29, do not agree
with each other about Plus:

- The Help Center article "Connecting custom MCP servers in
  ChatGPT" documents **full MCP for Business and
  Enterprise/Edu**, and for **Pro** read/fetch connections
  only; its FAQ states "Full MCP is only available to
  Business and Enterprise/Edu users, currently." **Plus is
  not mentioned in that article.**
- The developer guide "Add custom MCP server" describes the
  current Plugins flow (Plugins → + → Add custom MCP server;
  Developer Mode no longer needs to be switched on first)
  and gives no per-plan table.
- Because of that, a custom-MCP route for **ChatGPT Plus is
  UNCONFIRMED / 未確認** in this guide. Do not rely on a Plus
  connection working. Independently of plan: ChatGPT cannot
  register a local stdio server — it needs a public HTTPS
  remote endpoint or a Secure MCP Tunnel — and this project
  has **not** created a tunnel or connected ChatGPT (both
  need separate approval; contract changes / key issuance
  are out of scope).

Consent and data limits for any external client: the local
profiles send nothing to the client vendor by themselves —
the *client* is operated by its vendor, so what you ask the
client is processed under the vendor's terms. This server's
external-research profile additionally enforces server-side
consent, and never exposes the workspace, OCR full text or
image binaries (docs/b9-external-mcp-readiness.md).

### Sources (checked 2026-11-29)

- OpenAI developer guide, "Add custom MCP server":
  https://developers.openai.com/api/docs/guides/developer-mode
- OpenAI Help Center, "Connecting custom MCP servers in ChatGPT":
  https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
- MCP documentation, "Connect to local MCP servers"
  (Claude Desktop config, approval model):
  https://modelcontextprotocol.io/docs/develop/connect-local-servers
- Anthropic, "Desktop Extensions: one-click MCP installs":
  https://www.anthropic.com/research/desktop-extensions
- Cursor documentation, "Model Context Protocol (MCP)":
  https://cursor.com/docs/mcp
- VS Code documentation, "Manage and troubleshoot MCP servers":
  https://code.visualstudio.com/docs/agents/run/manage-mcp-servers
- VS Code Learn, "Extending agents with MCP servers":
  https://code.visualstudio.com/learn/agents/2-extending-agents-with-mcp-servers
