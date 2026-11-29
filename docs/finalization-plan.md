# Global Library MCP — v1.0.0 正式版までの最終化計画

本書は2026-11-29の包括指示（55節）を整理した開発計画である。個別承認方式は終了し、
本計画の範囲内で b12 → rc1 → v1.0.0 まで自律的に進める。

## 到達点

- Phase A: v1.0.0b12 — Research Agent & Investigation Orchestration
  - Branch: `feat/research-agent-b12`（起点 master 64b9b82）
- Phase B: v1.0.0rc1 — Release Candidate
  - Branch: `release/v1.0.0rc1`（起点 b12リリース済みmaster）
- Phase C: v1.0.0 — Stable Research Edition（正式Release、Pre-release=false）
  - Branch: `release/v1.0.0`（起点 rc1リリース済みmaster）

b13/b14は作らない。新機能はv1.1以降候補へ。

## Phase A Stage構成

- Stage 0（§5）: b11残存問題の最終修正（再現→修正→回帰テスト）
  - §5.1 保存済み引用の状態だけから admitted を生成しない
  - §5.2 独立情報源の真正性（信頼レビュー記録の識別、利用者申告との区別、降格）
  - §5.3 Evidence Graph大規模処理（範囲取得、索引、一括解決、上限前停止、キャンセル）
  - §5.4 研究タブ429/部分表示、IA重複、主体抽出0/4、外部MCPフレーク、
    根拠参照失効の全経路整合、権利変更後の整合、成果物・計画の移行
- Stage 1（§6〜§14）: 研究エージェント（ResearchPlan、3モード、タスク管理、
  暴走防止、反証探索、不足分析、統合、プロンプトインジェクション対策）
- Stage 2（§15〜§17）: NLI条件付き取得（mDeBERTa-v3-base-mnli-xnli @8adb042d、
  合計≤400MiB、ファイル別ハッシュ、隔離配置、GitHubコミット禁止）と限定評価。
  条件を満たせなければ未導入のまま継続。shadow/参考信号に限定。
- Stage 3（§18〜§21）: 研究品質評価の改善、ブラインドレビューパッケージ整備
  （人手評価は実績のみ、0件なら0件）、検索品質（Quick改善試行、ハードコード禁止）、
  主張構造化の改善
- Stage 4（§22〜§23）: 図書館能力表（31機関の状態区別）、上流の最小再確認
- Stage 5（§24〜§25）: 研究UI完成、Zotero隔離検証（合成データのみ。不可なら形式検証済み・実機未検証）
- Stage 6（§26）: b12リリース（回帰→PR→CI→Merge Commit→master CI→注釈タグ→日英Pre-release）

## Phase B（§27〜§39）

全機能実経路検証、研究シナリオA〜L、セキュリティ最終レビュー、外部MCP安全性、
AIクライアント接続文書、性能改善（グラフ1.5s/進捗2s/レポート10s/RSS300MBが努力目標）、
データ保護、パッケージング（wheel/sdist/クリーン環境）、対応OS、文書完成、
スクリーンショット、RC公開条件（§39）→ Pre-release。

## Phase C（§40〜§46）

最終回帰、リリースゲート20条件（§43）、正式Release（Pre-release=false）、
wheel/sdist/SHA-256添付、日英リリースノート。PyPI公開は対象外。

## 禁止事項（§48、抜粋）

有料LLM/API/翻訳/埋め込みAPI、GPUクラウド、ChatGPT契約変更・実接続、キー発行
（OpenAI/DPLA/Europeana/Trove）、Secure MCP Tunnel、本番IdP、一般公開デプロイ、
研究データ・実機関OCRの外部送信、モデル重みのGitHub公開、PyPI公開、外部評価者募集、
Zotero既存ライブラリ変更、大規模クロール、アクセス制限回避、master直接push、
force push、履歴書き換え、既存タグ/Release改変、ATIDS変更。有料API呼び出しは常に0。

## 進行ルール（§49〜§52）

- Stage/ブランチ/PR/マージ/リリースで承認待ち停止をしない。
- 各Phaseで自己レビュー（レビュアー視点）を実施し、問題は再現→修正→回帰テスト。
- 修正ラウンドは限定。安全性を確保できない機能は無効化/隔離。
- §43の20条件を満たせなければ v1.0.0 タグを作らず、到達可能な最終版と阻害条件を報告。
- 状態は docs/finalization-status.md に記録し、各Stageでコミット・pushする。
