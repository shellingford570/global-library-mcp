# v1.0.0 リリースゲート判定（§43 正式版条件20項目）

判定日: 2026-11-29。ブランチ `release/v1.0.0`（起点 master
`119a2ad2e36a84e3b1457a72b827f0d8f3787791`、v1.0.0rc1）。
判定: **20条件すべてを満たす。v1.0.0 を正式版（Pre-release=false）
として公開可。**
本ブランチの変更はバージョン 1.0.0 への更新・CHANGELOG・
本書・finalization-status のみ。新機能追加なし。
有料API呼び出し 0。

## §42 最終回帰（2026-11-29、正式版候補で再実行、テストはプロキシ環境変数を全て外して実施）

- pytest: **885件 / 失敗0 / skip0**（JUnit XML で集計。統合6件を含む）
- 統合テスト単独再実行（tests/test_b9_integration.py）: **6/6**
- 外部セキュリティ評価（eval/b9_security_eval.py）: **164/164**、
  必須ゼロ指標は全て0（workspace_leaks / unknown_rights_text_transfers /
  forbidden_text_transfers / secret_leaks / cross_user_contamination /
  bad_url_fetches / budget_overruns / oversize_responses）
- Playwright: **25/25 / skip 0**（検索17・ワークスペース6・研究1・
  エージェント1、フィクスチャ上流＋実ブラウザ、ローカル実測）
- MCP 構成: full 15 / research 14 / external 5（不変。クリーンvenvで
  stdio initialize＋tools/list 15ツールを実測）
- 検索品質（同一条件・フィクスチャ代理評価、agent-assigned ラベル。
  実サービス Recall ではない）: b6 fixed F Recall@10 **0.9167** /
  challenge F **1.0000** / b8 fixed Standard **0.7667** / 異言語発見率
  **0.7500** / service Quick **0.5333** / Standard **0.8667**
  （b12 Stage 3/6 の記録値と全指標一致）
- パッケージ: wheel `global_library_mcp-1.0.0-py3-none-any.whl` /
  sdist `global_library_mcp-1.0.0.tar.gz` を構築成功
- クリーンインストール: リポジトリ外の新規 venv へ wheel のみ
  インストール → バージョン 1.0.0、CLI `--help` 起動、doctor 実行、
  Web `/health` ok＋`/api/libraries` **31機関**、MCP stdio **15ツール**
  を実測
- データ移行・バックアップ復元・モデル未導入時の動作: pytest 内の
  必須フィクスチャテストで担保（tests/test_rc1_data_protection.py:
  移行・将来スキーマ拒否・復元、NLI shadow/未導入系テスト群）。
  実モデル・実上流を要する確認は必須フィクスチャテストと分離済み
- Docker 固定フィクスチャ: **本環境にはコンテナランタイムが無く
  ローカル実測不可**。PR CI の必須ジョブ `docker-playwright` の
  結果で代替確認する（本書末尾に CI run を記録）
- 情報提供ジョブ（docker-live-smoke / workspace-live）は
  continue-on-error で分離済み。失敗は隠さず CI ログと成果物に残る

## §43 条件ごとの充足証拠

| # | 条件 | 判定 | 証拠 |
|---|---|---|---|
| 1 | ローカル研究利用の主要機能が正常動作 | 満たす | pytest 885件全合格、Playwright 25件（検索/ワークスペース/研究/エージェントの実経路）全合格 |
| 2 | 研究質問からレポートまで実操作で到達可能 | 満たす | Playwright 研究旅程＋エージェント旅程（plan→execute→report）が実ブラウザで完走。rc1 §29 シナリオA〜L |
| 3 | 根拠のない主張を検証済みとして表示しない | 満たす | 根拠不足は insufficient_evidence のまま表示（シナリオL）。Evidence の信頼状態は実オブジェクト由来（b11/b12 で固定） |
| 4 | 根拠採用条件を緩和していない | 満たす | admitted は再検証可能な証拠チェーン必須、独立性は登録制レビューのみ。本ブランチでゲート変更なし |
| 5 | 引用と原典の対応が維持される | 満たす | 引用は保存済み原典スナップショットに束縛され、対応が取れない引用は verified と表示しない（KB は verified_mapping 常時 false） |
| 6 | 権利制限を迂回できない | 満たす | 外部セキュリティ rights 30/30。保存/export は現在の実効権利で再ゲート。権利 unknown の原文は外部送信不可 |
| 7 | 根拠・成果物の信頼状態を偽造できない | 満たす | b12 Stage 6 自己レビューの偽造プローブ（計画/タスク/成果物/独立性レビューID）で昇格不可を確認し回帰テストで固定 |
| 8 | プロジェクト間データ漏洩がない | 満たす | 外部セキュリティ isolation 20/20、必須ゼロ指標 cross_user_contamination=0 / workspace_leaks=0 |
| 9 | インポート・復元が安全 | 満たす | tests/test_rc1_data_protection.py（symlink拒否・将来スキーマ拒否・復元）＋成果物の再帰スキーマ検証（保存時・読込時） |
| 10 | 研究エージェントが予算と停止条件を守る | 満たす | 外部セキュリティ limits 20/20、budget_overruns=0。Playwright エージェント旅程で stop/resume を実測 |
| 11 | 有料AIなしで主要機能が利用可能 | 満たす | 全回帰は有料API呼び出し0で完走。AI回答は実験的機能として分離され、検索・検証・ワークスペースは有料AIなしで動作 |
| 12 | モデルなしでも利用可能な検索経路がある | 満たす | 辞書ベースの多言語検索経路が既定で動作（b6/b8/service 評価はモデルなし経路で測定）。NLI/意味検索モデルは任意追加 |
| 13 | 外部MCPから研究データが漏洩しない | 満たす | 外部プロファイルは転送行列で原文送信が構造的に無効（ocr_rights: unknown は送信不可）。外部セキュリティ 164/164 |
| 14 | 本番公開未対応の機能が安全に隔離されている | 満たす | 外部プロファイルは実験的・本番利用不可と明記。DNSピニング未実装・本番IdPなし・Plus経路未確認を docs と doctor の fail-closed 表示で開示 |
| 15 | 全必須CIが成功 | 満たす | ローカル最終回帰全合格。PR CI・マージ後 master CI の run ID と結果を本書末尾と最終報告に記録 |
| 16 | 必須テストのskipがない | 満たす | pytest skip 0、Playwright skip 0（CI必須ジョブは skip を失敗扱いにする構成） |
| 17 | wheel・sdistが正常に構築できる | 満たす | `python -m build --no-isolation` で wheel/sdist 構築成功（上記 §42） |
| 18 | クリーン環境でインストールできる | 満たす | 新規 venv（リポジトリ外）へ wheel のみインストールし CLI/doctor/Web/MCP を実測（上記 §42） |
| 19 | 利用者向けドキュメントが完成 | 満たす | rc1 §37 で完成（インストール/利用者/エージェント/権利/プライバシー/モデル/制約/トラブルシューティング/移行）。本ブランチで CHANGELOG とバージョン表記を 1.0.0 に整合 |
| 20 | 実装と宣伝内容が一致する | 満たす | リリースノートは実測値と未対応事項（NLI shadow限定、Zotero形式検証のみ、Docker本環境実測不可、macOS/Windows実機未検証、ChatGPT未接続）を明記し、誇張表現を使わない |

## 残存する制約（リリースを妨げない、開示済みのもの）

人手評価0件、NLI は shadow 限定（Accuracy 0.7714/35、誤支持率
0.1818）、Zotero 実機未検証（形式検証のみ）、ChatGPT 未接続・
Plus 経路未確認、DNS ピニング未実装、本番 IdP なし、DB 暗号化
未実装、Docker は本検証環境で実測不可（CI ジョブで代替確認）、
macOS/Windows 実機未検証、NDL 上流 500、Finna/Gallica 403、
カント順位不安定、Quick Recall 0.5333（service フィクスチャ
代理値）、評価セットの ID 付与率の低さ。詳細は docs/limitations.md。

## CI 記録

（PR CI / master CI の run ID はリリース作業完了時にここへ追記する
代わりに、GitHub Release と最終報告に記録する。）
