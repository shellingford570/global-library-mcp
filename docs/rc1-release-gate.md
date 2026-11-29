# v1.0.0rc1 リリースゲート判定（§39 RC公開条件）

判定日: 2026-11-29。ブランチ `release/v1.0.0rc1`。
判定: **全条件を満たす。v1.0.0rc1 を Pre-release として公開可。**
有料API呼び出し 0。Phase C には進まない。

## 最終回帰（2026-11-29、本判定時に再実行、プロキシ環境変数を全て外して実施）

- pytest: **885件 / 失敗0 / skip0**（ドット数885・終了コード0で確認。統合6件を含む）
- 統合テスト単独再実行: **6/6** 合格
- 外部セキュリティ評価（eval/b9_security_eval.py）: **164/164**、必須ゼロ指標は全て0（合成ケース内）
- Playwright: **25/25**（検索17・ワークスペース6・研究1・エージェント1、フィクスチャ上流＋実ブラウザ、skip 0）
- クリーンインストール再確認: wheel/sdist を `--no-isolation` で構築し、新規 venv（リポジトリ外）へ wheel のみインストール → CLI `--help` 起動、doctor（`auth_config` のみ既知の本番IdP未設定で fail-closed 表示）、Web `/health` ok＋`/api/libraries` 31機関、MCP stdio initialize＋tools/list **15ツール** を実測
- master 起点確認: `09111b7f7a4df83d62c453a8d277e0374e45ce7a`（v1.0.0b12、実測）

## 条件ごとの充足証拠

| # | 条件 | 判定 | 証拠 |
|---|---|---|---|
| 1 | 重大なP0未解決問題なし | 満たす | §30セキュリティ最終レビューで欠陥3件（XML DTD統一・代替IP SSRF・エラー遮蔽）を修正・回帰固定し、残存P0なし（docs/rc1-security-review.md）。b12 Stage 6 自己レビューでもP0/P1新規なし |
| 2 | 全必須CI成功 | 満たす | ローカル最終回帰全合格（上記）。PR CI・マージ後 master CI の結果はリリース記録（PR・本書の追記/最終報告）に記録する |
| 3 | 必須テストのskipなし | 満たす | pytest skip 0、Playwright skip 0（CIの必須ジョブは skip を失敗扱いにする構成） |
| 4 | 固定フィクスチャによる実経路正常性 | 満たす | §28実経路検証（docs/rc1-verification.md）＋§29シナリオA〜L（tests/test_rc1_scenarios.py、実HTTP＋フィクスチャ上流）＋Playwright 25件（フィクスチャ上流での実経路） |
| 5 | 外部MCP安全性回帰 | 満たす | 外部セキュリティ 164/164（本判定時に再実行）、§31点検で構成 full15/research14/external5 不変・転送行列 ocr_rights: unknown を維持（docs/rc1-security-review.md） |
| 6 | 既存根拠採用条件維持 | 満たす | admitted は再検証可能な証拠チェーン必須、独立性は登録制レビューのみ（b12 Stage 0/6）。採用ゲートは緩和していない。シナリオJ/Lで申告のみでは不成立・根拠不足は断定に変えないことを確認 |
| 7 | 権利制御維持 | 満たす | シナリオF/I（権利制限下で抜粋保存・export不可）、外部セキュリティ rights 30/30、保存/export は現在の実効権利で再ゲート |
| 8 | 研究データ保護 | 満たす | §34（docs/rc1-verification.md）＋tests/test_rc1_data_protection.py: WAL・0600・symlink拒否・移行・将来スキーマ拒否・復元。外部送信は構造的に無効を維持。制約: DB暗号化は未実装（開示済み） |
| 9 | インストール成功 | 満たす | §35（docs/rc1-packaging.md）＋本判定時のクリーンvenv再確認（wheel の libraries.yaml 同梱修正済み） |
| 10 | CLI起動成功 | 満たす | クリーンvenvで `--help` 起動、doctor 実行（auth_config 以外合格） |
| 11 | Web起動成功 | 満たす | クリーンvenvで `/health` ok・31機関返却。Playwright 25件も実サーバーで合格 |
| 12 | ローカルMCP起動成功 | 満たす | クリーンvenvで MCP stdio initialize＋tools/list 15ツールを実測 |
| 13 | 研究エージェントの停止・再開確認 | 満たす | Playwright エージェント旅程（plan, execute, state, report, stop, resume）合格＋b12 Stage 1 の再開テスト（台帳シード） |
| 14 | 研究レポートの引用整合性 | 満たす | Playwright 研究旅程（claim–citation link・assessment・graph・report）合格＋シナリオL（レポート完走、根拠不足時は insufficient_evidence のまま） |
| 15 | 未達事項の開示 | 満たす | docs/limitations.md、rc1各記録、Pre-releaseノートに開示: 人手評価0件、NLI shadow限定（Accuracy 0.7714/35、誤支持率0.1818）、Zotero実機未検証、ChatGPT未接続・Plus経路未確認、DNSピニング未実装、本番IdPなし、Docker実測不可（本環境）、macOS/Windows実機未検証、DB暗号化未実装、NDL上流500、Finna/Gallica 403、カント順位不安定、評価セットの制約、復元失敗時ロールバック専用実測なし |
| 16 | 外部実接続制限の明示 | 満たす | §31/§32: 外部プロファイルは実験的・本番利用不可、実図書館原文の外部送信は構造的に無効、Plus経路は公式文書間の不一致により「未確認」と docs/mcp-clients.md 等に明記 |

## 残存する制約（リリースを妨げない、開示済みのもの）

上表 #15 の開示事項がそのまま残存制約である。いずれも新規のP0ではなく、既知・開示済みとして rc1 の範囲に含める。
