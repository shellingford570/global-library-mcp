# b12 リリースレビュー（Stage 6: §26・§50）

実施日: 2026-11-29。ブランチ `feat/research-agent-b12`。
起点: master 64b9b828cd500edaeb6823f54db4ef65d4c91269
（v1.0.0b11）。有料API呼び出し: **0**。採用ゲート緩和なし。
MCP構成は full 15 / research 14 / external 5 のまま不変。
ワークスペース・スキーマは v7 のまま。

本書のレビューは **開発者自身による自己レビュー** であり、
独立した人間のセキュリティ監査ではない。人手評価は
本リリースでも **0件** で、評価者間一致は未測定である。

## §50 自己レビュー（レビュアー視点、限定ラウンド）

各項目を実コードと再現プローブで確認した。プローブで
受け入れられた（＝欠陥だった）項目はなく、**P0/P1 の
新規欠陥は発見されなかった**。確認した防御は新規回帰
テスト `tests/test_b12_stage6.py`（6件）で固定した。
新規P2は本ラウンドでは必須化していない。

### CIで発見した実欠陥（再現→修正→回帰）

- **未宣言依存 numpy への暗黙依存**: PR #23 の初回CIで
  `test` ジョブが失敗した（ローカルは全合格）。
  `OnnxNLIBackend._infer` と Stage 2 テストのフェイク
  セッションが numpy を無条件に import していたが、numpy
  は pyproject の宣言依存ではなく、開発venvに偶然存在
  しただけでクリーンインストールには存在しない。再現:
  CI（pip install '.[test]' のみ）で Stage 2 の2件が
  ModuleNotFoundError。修正: `_infer` は numpy がある
  場合のみ int64 配列でフィードし（実ORT環境では
  onnxruntime と共に numpy が入る）、ない場合はリストで
  フィードする。フェイクセッションは numpy 配列ではなく
  リストを返すよう変更（アサーションは不変）。回帰:
  numpy の import を遮断した環境でも Stage 2 の10件が
  全合格することを確認し、CI再実行で確認する。

### 1. 研究エージェントの実経路接続 — 発見なし

- API（workspace_api の plans ルート: 作成/編集/実行/停止/
  再開/状態/レポート）→ `ResearchOrchestrator` →
  `LibraryService`（検索・取得・ページ・原典確認・比較）→
  ワークスペースストア（計画/タスク/資料）→
  `build_integrated_report` の経路が実在し、実HTTP
  ジャーニー（test_b12_stage1_http: フィクスチャ上流で
  検索・取得・保存・評価・比較→状態→レポート）と
  Playwright エージェントジャーニー（計画作成→実行→
  状態→統合レポート→停止→再開）で検証済み。
- 主張評価は凍結ゲート経路
  `workspace_api._assess_claim_citations()` の再利用のみで、
  計画・タスク結果から admitted を作る経路は存在しない。
  `save_citation` タスクは自動実行せず、既存のゲート付き
  経路に委ねて partially_completed と正直に記録する。

### 2. 文字列/フラグからの信頼偽造 — 発見なし（全て再現・拒否確認）

- 計画API: `execution_state` / `admitted` / `verified` /
  `trust` 等の未知フィールドは `validate_plan` が 422 で
  拒否。入れ子のタスク辞書（search_tasks 等）内の
  `admitted` / `verified` も未知フィールドとして拒否
  （Stage 6 で新規に固定）。予算の上書きはモード上限の
  引き下げのみで、引き上げは拒否。
- 成果物: ステータス語彙は閉じており `admitted` は拒否。
  原文保持フィールド（ocr_text 等）は payload のどこに
  あっても拒否。リスト長・ノード数・深さの上限も作用。
- 独立性: 呼び出し側が長い basis/source 文字列や偽の
  `review_id`（ivr_…）を提示しても
  `user_asserted_independence` のまま。登録済みレビューでも
  対象資料への束縛が一致しない場合、または資料が
  import/restore で降格した信頼状態の場合は確認済みに
  ならない（束縛一致＋非降格の場合のみ
  independently_reviewed_independence）。
- 実行状態・消費予算台帳はサーバー管理列であり、利用者
  入力の経路では書けない（ストア設計と Stage 1 テストで固定）。

### 3. 権利制限の迂回と現在権利の反映 — 発見なし

- グラフ: 最新の権利観測から rights_category を引き、
  制限区分では citation/document の excerpt_display が
  forbidden になる（Stage 6 テストで、保存時は Public
  Domain→後に In Copyright 観測、のケースを固定）。
- エージェント: `analyze_gaps` は最新の権利観測（bulk）を
  読み、制限区分を rights_restricted ギャップとして報告。
  統合レポートは抜粋テキスト自体を含まない（fetch_page
  タスクは同一性・長さ・SHA-256・検査フラグのみ保持し、
  OCR本文をタスクストアへ複写しない）。
- レポート/エクスポート: synthesis は最新の権利観測IDと
  区分を再現性フィールドに含め、exports は表示時と同じ
  信頼済み権利判定で抜粋をゲートする（b8/b11 で固定済みの
  経路を再確認）。

### 4. 大規模入力での資源上限 — 発見なし

- エージェント: モード別上限（タスク Quick 12 / Standard 48 /
  Deep 120、HTTP Quick 30 / Standard・Deep 80、時間
  180/900/1800秒、追加調査 0/2/4回、再試行2、同時実行4、
  保存 10/50/100件）が検証・実行の両方で作用する。
  展開後タスク数が上限を超える計画は拒否（Stage 6 でも
  Quick 50サブ質問→52タスクで拒否を確認）。追加調査は
  上限回数内・既実行検索と重複しないもののみで、
  max_tasks 到達時は停止理由を記録する。進展なし停止・
  予算/時間枯渇停止・利用者停止も Stage 1 テストで固定。
- グラフ: 表示上限は 2000 にクランプされ（Stage 6 で
  limit=10^9 のクランプを固定）、構築予算は 20000 ノード、
  範囲構築とキャンセルに対応。Stage 0 実測: 10,000資料/
  30,000引用/1,000成果物でグラフ約0.34秒。

### 5. 未検証データの昇格と未達事項の記載 — 発見なし

- imported/restored の申告は現在の根拠に数えず、未検証
  引用は revalidation_required / reference_only のまま。
  不足分析の提案は existence="unconfirmed" 必須、反証候補
  には「候補≠誤り」の注記が常時付く。支持候補がなければ
  統合レポートの結論は insufficient_evidence で断定しない
  （Stage 6 テストで固定）。
- 未達事項は各 Stage 記録・能力表・README・本書に記載
  されている（下記「残存制約」）。

## 回帰結果（同一条件の再測定）

- pytest: **837件**（Stage 5 時点 831 + Stage 6 新規6）/
  失敗 0 / skip 0。実経路統合6件（test_b9_integration）
  を含む。
- 外部セキュリティ評価: **164/164**
  （eval/b9_security_eval.py）。
- Playwright（フィクスチャ上流＋ワークスペースモード
  サーバー、テストサーバー専用レート制限のみ、本番既定
  不変）: 検索 **17/17**、ワークスペース **6/6**、
  研究 **1/1**、エージェント **1/1**、skip 0。
- 検索品質（Stage 3 と同一評価器・同一条件）:

| 指標 | Stage 3 | Stage 6 再測定 |
|---|---|---|
| b6 sim fixed Recall@10 (F) | 0.9167 | 0.9167 |
| b6 sim challenge Recall@10 (F) | 1.0000 | 1.0000 |
| b8 fixed Standard Recall@10 | 0.7667 | 0.7667 |
| b8 fixed Quick Recall@10 | 0.5583 | 0.5583 |
| b8 異言語発見 (Standard) | 0.7500 | 0.7500 |
| b8 異言語発見 (Quick) | 0.3333 | 0.3333 |
| b6 service Quick Recall@10 | 0.5333 (HTTP 18.7) | 0.5333 (HTTP 18.7) |
| b6 service Standard Recall@10 | 0.8667 (HTTP 22.1) | 0.8667 (HTTP 22.1) |

  乖離なし。個別ケース F14 の Quick 悪化（0.333→0.0、
  Stage 3 で開示済み）も含め、内訳は Stage 3 と同一。

## バージョンと文書

- pyproject と synthesis の code_version 既定値を
  `1.0.0b12` へ更新。CHANGELOG.md、README.md、
  README.ja.md、docs/implementation-status.md を b12 の
  実態へ更新（b11 節の「NLI未取得」記述は b12 Stage 2 の
  取得・shadow評価済みに訂正）。

## 残存制約（リリースノートにも開示）

- 人手評価 0件・評価者間一致未測定。本レビューは開発者の
  自己レビューであり独立監査ではない。
- NLI は実モデル取得・評価済み（35件: Accuracy 0.7714、
  誤支持率 0.1818）だが **shadow限定・既定除外** のまま。
  NLI品質が実証されたとは表現しない。
- Zotero 実機検証は未達成（公式バイナリが本VMで起動不可、
  証拠は docs/b12-stage4-5.md）。形式検証 13/13 のみ。
- カント原著（Kritik der reinen Vernunft）の順位不安定は
  未解消。Quick の個別ケース F14 悪化は開示済み。
- 上流: NDLページAPI 500継続、Finna 403、Gallica 403、
  Digi 到達不可、KB :image 404（2026-11-29 最小再確認）。
- 外部接続の阻害条件は不変: DNSピニング未実装、本番IdP
  なし、Plus経路未確認、実資料テキスト送信は構造的に無効。
  **ChatGPTは未接続**、Secure MCP Tunnel は未作成。
- グラフ進捗表示 2,277ms は Phase B 努力目標 2s を僅かに
  超過（Stage 0 記録）。登録済み独立性レビューは通常0件。

## リリース判定

**リリース可（Pre-release）**。根拠: 自己レビューで
P0/P1 なし、全必須回帰（pytest 837・外部セキュリティ
164/164・Playwright 25件）が skip 0 で成功し、検索品質は
Stage 3 と同一、重大な未開示事項はない。有料API呼び出し 0。
