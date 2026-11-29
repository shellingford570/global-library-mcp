# v1.0.0rc1 パッケージング・対応OS実測（§35 / §36）

実施日: 2026-11-29。ブランチ `release/v1.0.0rc1`。
有料API呼び出し 0。有料クラウド契約なし。

## §35 構築とクリーン環境インストール（実測）

構築物（ローカル dist/、リポジトリにはコミットしない）:

- `global_library_mcp-1.0.0rc1-py3-none-any.whl`（85ファイル）
- `global_library_mcp-1.0.0rc1.tar.gz`（sdist、570ファイル）

### 発見した欠陥と修正

**wheel に `libraries.yaml` が含まれておらず、インストール
環境ではレジストリを解決できなかった。** MCP/Web 両サーバーが
ソースツリー相対（`parents[2]` / `parents[3]`）で
`libraries.yaml` を探していたため、開発チェックアウト以外では
起動経路が壊れる。§28 の前半実測は `--help` / `doctor` までで、
Web の `/api/libraries` と MCP の実ツール経路までは届いて
いなかったことが原因。

修正:
- pyproject に wheel の force-include を追加
  （`libraries.yaml` → `global_library_mcp/data/libraries.yaml`）。
- `registry.default_registry_path()` を新設し、解決順序を
  `GLM_LIBRARIES_YAML` 環境変数 → ソースツリー → パッケージ
  内 data の順に統一。MCP/Web 両サーバーがこれを使う。
- 回帰テスト `tests/test_rc1_packaging.py`（2件）。

### クリーン環境での再実測（新規 venv、wheel のみインストール）

| 項目 | 結果 |
|---|---|
| `global-library-mcp --help` | 起動OK |
| `global-library-mcp doctor` | 全チェック合格 except `auth_config`（本番IdP未設定＝既知事項、fail-closed 表示） |
| Web 起動 | `/health` ok、`GET /api/libraries` が31機関を返却、トップHTML配信OK |
| MCP stdio | initialize＋tools/list で **15ツール**を確認 |
| レジストリ解決 | インストール先 `site-packages/global_library_mcp/data/libraries.yaml` から31件読み込み |

GitHub の開発ディレクトリには依存していない（検証は
`/tmp` の新規 venv で実施し、リポジトリ外から起動）。

### 整備した配布物・設定物

- `pyproject.toml`（force-include 追加）、CLI（`mcp` / `web` /
  `doctor` の3サブコマンド、不変）
- `Dockerfile`（検証済み構成を維持: python:3.11-slim、
  非root、ヘルスチェック）、`docker-compose.yml`
  （read_only、cap_drop ALL、no-new-privileges）
- `.env.example`（新規: ワークスペース/モデル/外部
  プロファイル/実験AI の全環境変数を注記付きで列挙）
- モデル導入手順と未導入時の説明: `docs/model-guide.md`
  （未導入時は `unavailable` / `not_checked` を正直に返し、
  他機能は継続）
- クイックスタート: `docs/quickstart.md` / `.en.md`、
  インストール: `docs/installation.md`（アンインストール、
  データ保存場所、バックアップ、アップグレードを含む）、
  トラブルシューティング: `docs/troubleshooting.md`

## §36 対応OS

| 環境 | 状態 |
|---|---|
| Linux（本VM、Python 3.12） | **実測済み**（全回帰＋クリーンvenv＋Playwright） |
| Docker | **本ラウンドでは実測不可**（検証VMにコンテナランタイムが無い）。Dockerfile / compose は静的確認のみ。過去の fixture smoke は Docker イメージで実施された記録があるが、rc1 の再実測とは書かない |
| macOS | 手順整備済み・**実機未検証**（データ保存先 `~/Library/Application Support/GlobalLibraryMCP/` 等を文書化） |
| Windows | 手順整備済み・**実機未検証**（`%LOCALAPPDATA%\GlobalLibraryMCP\`、Claude Desktop 設定パス等を文書化） |

未検証環境を正式対応済みとは表現しない。

## 回帰（本ラウンド最終）

- pytest: **885件 / 失敗0 / skip0**（統合6件を含む）
- 外部セキュリティ評価: 164/164
- Playwright: 25/25（フィクスチャ上流＋ワークスペースモード）
- スクリーンショット: 9枚（`docs/screenshots/`、合成データのみ）
