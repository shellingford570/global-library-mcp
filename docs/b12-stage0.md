# b12 Stage 0 記録（Phase A Stage 0: b11残存問題の最終修正）

実施日: 2026-11-29（JST）。ブランチ `feat/research-agent-b12`。
起点: 687423a（master 64b9b82 = v1.0.0b11 の上）。
再現スクリプト: `~/workspace/glm-scratch/b12-stage0-repro.py`
（修正前出力 `b12-stage0-repro-before.txt`、修正後出力
`b12-stage0-repro-after.txt`、性能 `b12-stage0-perf-before.txt` /
`eval/b12-perf-stage0.json`）。有料API呼び出し: **0**。
採用ゲート（§45相当）は緩和していない。外部MCP構成は
full 15 / research 14 / external 5 のまま不変（b9テスト群で確認）。
外部セキュリティ評価: **164/164**（eval/b9_security_eval.py 再実行）。

## §5.1 保存済み引用からの admitted 生成の廃止

再現: **あり**。
- 修正前、引用行に `quotation_verification_status="verified"` /
  `page_mapping_status="verified"` の文字列だけを持たせた引用
  （抜粋ハッシュなし・オフセットなし・権利記録なし・検証観測なし・
  資料同一性の記録なし）が `_assess_claim_citations()` で
  `contextual_only` まで評価された（= admitted 経路に到達）。
  恒常化していた原因は、コードが `page_identity_state=
  "verified_mapping"` と `admission_state="admitted"` を明示的に
  書き込んでいたこと。
- 逆方向の不整合も再現: 実際の保存経路が書く状態
  `verified_against_fetched_ocr` は比較文字列 `"verified"` と
  一致せず、正規の引用ほど常に reference_only になっていた。

修正（`src/global_library_mcp/web/workspace_api.py`）:
保存済み引用は、次の全てを現在のストア状態に対して実際に
再確認できた場合にのみ admitted とする。資料/ページ同一性の
状態は、最新のサーバー検証観測（全項目合格の `unchanged`）の
チェック台帳（page_identity / document_identity /
excerpt_present / excerpt_hash_matches）から導出する。
- 引用・ページ対応状態がサーバー発行の検証済み状態であること、
  provenance が system_fetched、サーバー検証時刻があること
- 保存抜粋のハッシュが保存テキストと一致し、オフセットが
  存在し抜粋長と整合すること、OCR出所が記録されていること
- 資料の権利信頼が server_observed で、現在の権利区分
  （最新観測、なければ保存時区分）が抜粋利用可能な区分であること
- 欠けている場合は `evidence_reference_only`、再検証で回復
  可能な欠落（ハッシュ/オフセット/観測台帳/現在権利）は
  `revalidation_required`。admitted にはしない。

既存テスト `test_assess_claim_citations_verified_path_unit` は
真正な証拠チェーン（ハッシュ・オフセット・権利・全合格観測）を
構築するよう更新した（期待値の緩和ではない）。

## §5.2 独立性の真正性

再現: **あり**。basis（12文字以上）と source を持つ
`independence_review` 辞書を呼び出し側が捏造するだけで
`independently_reviewed_independence` となり、
`compare_facts` の独立確認済み情報源数が 2 になった。

修正（`src/global_library_mcp/research.py`）:
- サーバー側登録 `register_independence_review()` を新設。
  登録には、具体的な調査根拠（12文字以上・自明文字列不可）、
  レビュー者識別、信頼されたレビュー出所
  （`server_independence_review` / `glm_independence_review`）、
  対象資料への厳密な束縛（(library_id, record_id) または
  document_id）が必須で、不透明ID `ivr_`+128bit を返す。
- `independence_state()` は、登録IDが実在し・束縛が対象資料と
  一致し・事実側が imported/restored の降格信頼状態でない
  場合にのみ独立確認済みとする。辞書だけの申告は
  `user_asserted_independence`。実在しない場合は独立確認済み
  情報源数 = 0 が正直な結果。
- レポート（synthesis）の独立性ラベルも同じ状態関数に統一
  （従来は basis の有無だけで "confirmed" としていた箇所）。
- 成果物スキーマの independence_review に review_id /
  reviewer / library_id / record_id / document_id を追加。
- 既存テスト2件（b11 stage0/stage3）は登録APIを使うよう更新。

## §5.3 Evidence Graph 大規模処理

修正前測定（同一シード・同一VM、中央値）: グラフ 2,283.7ms /
進捗 3,933.7ms / レポート 13,718.6ms / RSS 364.4MB
（b11記録値: 約3,002 / 7,074 / 20,782ms、375.6MB）。

修正:
- store: `list_documents` / `list_citations` を一括実装に
  （行一括＋タグ/観測一括で N+1 解消）、
  `latest_rights_observations_bulk()`（同一の fail-closed
  タイブレークを共有）、軽量行 `list_documents_lite` /
  `list_citations_lite`、`rights_observations` /
  `verification_observations` への索引をオープン時に作成
  （スキーマバージョンは不変 = v6 のまま）。
- evidence_graph: 権利の一括解決、BFS の deque 化、
  構築予算 `MAX_BUILD_NODES=20000`（到達時は
  `build_truncated=true` / `totals_exact=false` を正直に返す）、
  `only_document_ids` による範囲構築、`cancel_event` による
  キャンセル。
- synthesis: スナップショットと権利行が一括権利クエリを使用。

修正後測定（eval/b12_perf_stage0.py、b11と同一シード・
同一スケール = 10,000資料 / 30,000引用 / 1,000成果物、
グラフ・進捗は3回、レポート・保存は2回の中央値）:

| 項目 | b11記録 | Stage 0 修正前（再測） | Stage 0 修正後 |
|---|---|---|---|
| グラフ構築+ページ（limit=50） | 3,002.1ms | 2,283.7ms | **335.9ms**（予算内構築、処理ノード20,001件・totals_exact=false）／ 全構築 946.2ms |
| 研究進捗 | 7,073.7ms | 3,933.7ms | **2,277.1ms** |
| レポート生成 | 20,781.5ms | 13,718.6ms | **6,892.3ms** |
| 成果物保存（大規模時） | 1,581.9ms | （未測定） | **129.4ms** |
| ピークRSS | 375.6MB | 364.4MB | **189.8MB** |

小スケール（100資料/1,000資料）でも総ノード・総辺は b11 と
同一（712/810、7,102/8,100）で、予算内では totals_exact=true。
進捗・レポートは依然として全件走査を含むため線形時間は残る
（Phase B の努力目標 進捗2s/レポート10s に対して進捗は
2.28sで僅かに超過、レポートは達成圏）。

## §5.4 その他

### (a) 研究タブの逐次fetch・429・部分表示
再現: **あり**（静的証拠: renderResearch が GET 5本を逐次
await し、失敗時の部分表示がなかった）。
修正: 集約エンドポイント `GET /research/overview` を追加し、
タブは1リクエストで取得（プロジェクト別30秒キャッシュ＋
単一 in-flight プロミス、変更時は無効化）。集約が失敗した
場合は個別エンドポイントへ逐次フォールバックし、セクション
単位で「取得できませんでした」を表示して他を表示する。
本番レート制限（120/分）は**引き上げていない**。
Playwright 研究ジャーニー＋ワークスペース6件 = 7/7 通過。

### (b) 横断検索一覧の同一IAレコード重複
再現: **あり**（IA Advanced Search の1応答内に同一
identifier が複数回現れると、そのまま一覧に出た）。
(library_id, record_id) 完全重複排除は検索層・収集層で
既存のまま維持し、一覧の発生源である IA アダプター内で
identifier 単位の重複排除を追加（異なる identifier は
決して統合しない）。

### (c) 主体抽出率 0/4
再現: **あり**（eval/b11_quality_metrics.py で subject 0.0）。
原因は2つ: (1) 語彙概念に一致しない名詞（発電所・電話・市電）
は主体として一切抽出されていなかった、(2) 測定側が概念IDと
表層文字列を直接比較していた。
修正: (1) `structure_claim` が「<場所>で<主体>が」の表層
パターンから逐語コピーで主体を抽出（推測で補わない。
パターンがなければ空のまま）、(2) 測定側は概念IDを語彙
ラベル経由で解決する。結果: **subject 4/4（率 1.0）**、
year / place は従来どおり 1.0。生成による補完はしていない。

### (d) 外部MCPセッション再利用テストのフレーク
原因特定: **テスト側のタイミング競合**。セッション束縛は
Authorization トークンの完全一致ハッシュで照合される。
当該テストは同一ユーザー用トークンを複数回発行しており、
JWT の変動クレームは exp のみのため、発行が秒境界を跨ぐと
所有者自身のトークンが別文字列になり、所有者リクエストが
403 になっていた（実行順序・負荷依存）。
修正: テストがトークンを一度だけ発行して再利用するよう変更
（束縛そのものの仕様は変更していない）。修正後、セッション
再利用テスト2件（http_security / integration）を5回連続
実行し全回通過。両ファイル全体（31件）は全体回帰の中で通過。

### (e) 根拠参照失効時の全経路整合 — **確認のみ（既存担保）**
再現スクリプトと新規テストで確認: 引用削除で
evidence_ref_status = invalidated、レポートの主張状態は
unresolved、グラフの支持辺は消え unresolved_references が
増える。トークン失効（revoke）時は候補構築自体が拒否される。

### (f) 権利変更後の反映 — **確認のみ（既存担保）**
制限的権利観測の追加で、グラフの引用ノードは
excerpt_display=forbidden、レポートの rights_status が
in_copyright に更新され、バインド済み参照は
revalidation_required になることを確認。

### (g) 成果物・研究計画のインポート/復元時降格 — **確認のみ＋§5.2側の穴を修正**
import_artefact / transfer インポートは trust を
imported_unverified に固定し、復元降格は server_generated を
restored_unverified に書き換えることを確認（既存担保）。
ただし成果物ペイロード内の independence_review 辞書が
レポートで "confirmed" と表示され得た穴は §5.2 で修正済み。

## 新規テスト

`tests/test_b12_stage0.py`（22件）: §5.1 ×7、§5.2 ×5、
§5.3 ×5、§5.4a ×2、§5.4b ×1、§5.4c ×1、§5.4e/f/g ×1。
既存テストの更新: test_b11_final_review.py（真正チェーン化）、
test_b11_stage0.py / test_b11_stage3.py（登録レビュー化）、
test_b9_http_security.py（トークン単一発行）。

## 回帰結果

- pytest 全体: **764件**（b11 の 742件 = 736 + 統合6 に
  新規22件）/ 失敗 0 / skip 0。
- 外部セキュリティ評価: 164/164。
- Playwright: workspace 6件 + research 1件 = 7/7
  （フィクスチャサーバー、GLM_RATE_LIMIT_PER_MINUTE=1200 は
  CI と同じテストサーバー専用設定。本番既定は不変）。
- 品質メトリクス: subject 1.0 / year 1.0 / place 1.0、
  偽支持 0、偽矛盾 0、独立性誤認 0。

## 未解決・残存事項

- §5.1 の帰結として、保存済み引用の主張評価は「全合格の
  再検証観測」がある引用でのみ支持候補になり得る。これは
  意図した fail-closed 化であり、回避策は引用の再検証
  （reverify_citation）である。
- 進捗 2,277ms は Phase B 努力目標（2s）を僅かに超過。
  レポート 6,892ms は目標（10s）内、グラフは目標（1.5s）を
  大幅に下回る。
- 登録された独立性レビューの実在件数は現時点で 0 件が通常
  状態（レビュー発行UI/経路は Stage 1 以降の課題）。
  独立確認済み情報源数 = 0 は正直な結果として扱う。
- 人手評価 0、NLI 未取得、Zotero 実機未検証、Quick Recall、
  カント順位、NDL 上流 500 は b11 からの残存制約のまま
  （Stage 0 の対象外）。
