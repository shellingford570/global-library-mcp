# 最終化ステータス

- 現在のPhase: C（v1.0.0 正式版）完了。本プロジェクトの最終到達点に到達。以後の機能追加・v1.1+ 開発は開始しない。
- 現在のStage: Phase C 完了・**v1.0.0 正式版リリース（2026-11-29、Pre-release=false）**。ブランチ `release/v1.0.0`（起点 master 119a2ad2e36a84e3b1457a72b827f0d8f3787791、v1.0.0rc1）でバージョンを 1.0.0 へ更新し、§42 最終回帰を再実行（pytest 885件/失敗0/skip0、外部セキュリティ164/164、統合6/6、Playwright 25/25、検索品質は同一条件で b6 fixed 0.9167 / challenge 1.0000 / b8 0.7667 / 異言語 0.7500 / service Quick 0.5333 / Standard 0.8667 と全指標一致、wheel/sdist 構築成功、クリーンvenvでインストール＋CLI/doctor/Web 31機関/MCP stdio 15 を実測。Docker は本環境にランタイムが無く CI の docker-playwright ジョブ結果で代替確認）。§43 リリースゲート20条件を全て満たすことを docs/v1-release-gate.md に証拠付きで記録。PR・マージ（Merge Commit）・注釈付きタグ v1.0.0・正式 Release（wheel/sdist/SHA-256 チェックサム添付）の詳細は GitHub Release と最終報告を参照。有料API呼び出し0。残存制約は不変（人手評価0、NLI shadow限定、Zotero実機未検証、ChatGPT未接続・Plus経路未確認、DNSピニング未実装、本番IdPなし、DB暗号化未実装、macOS/Windows実機未検証、NDL上流500、Finna/Gallica 403、カント順位不安定）。以下は Phase B までの記録:
- （旧）Phase B 完了・v1.0.0rc1 リリース（2026-11-29）。§39 RC公開条件を全て満たすことを docs/rc1-release-gate.md に証拠付きで記録し、最終回帰を再実行（pytest 885件/失敗0/skip0、外部セキュリティ164/164、統合6/6、Playwright 25/25、クリーンvenvで wheel インストール＋CLI/doctor/Web/MCP stdio 15 を再実測）。PR・マージ（Merge Commit）・注釈付きタグ v1.0.0rc1・Pre-release の詳細は GitHub Release と最終報告を参照。有料API呼び出し0。以下は Phase B 後半までの記録: §30セキュリティ最終レビュー（自己レビュー。欠陥3件を修正: XML DTD拒否の統一 xmlsafe、ドット区切り代替IPのSSRF拒否、sanitize_error 遮蔽拡張。新規負例24件）、§31外部MCP点検（構成15/14/5不変、DNSピニング未実装・本番IdPなし・Plus経路未確認・原文送信無効を維持し、外部プロファイルは実験的・本番利用不可と明記）、§32接続文書（公式資料を2026-11-29に再確認、出典URL付き。ChatGPT Plus は公式文書間の不一致により未確認）、§35パッケージング（wheel に libraries.yaml が無くインストール環境でレジストリ解決不能だった欠陥を修正し、クリーンvenvで CLI/doctor/Web/MCP stdio 15 を実測）、§36 OS（Linux実測、Docker は検証VMにランタイム無く本ラウンド実測不可、macOS/Windows は手順のみ・実機未検証と明記）、§37文書完成（新規9文書＋SUPPORT.md/CITATION.cff/.env.example）、§38スクリーンショット9枚（合成データのみ）。pytest 885件/失敗0/skip0、外部セキュリティ164/164、Playwright 25/25。有料API呼び出し0。RCのPR/マージ/タグは未実施（指示により行わない）。記録: docs/rc1-security-review.md、docs/rc1-packaging.md。次は Phase C- 起点: master 64b9b828cd500edaeb6823f54db4ef65d4c91269（v1.0.0b11）
- ブランチ: release/v1.0.0（起点 master 119a2ad2e36a84e3b1457a72b827f0d8f3787791、v1.0.0rc1）。旧: release/v1.0.0rc1（起点 master 09111b7f7a4df83d62c453a8d277e0374e45ce7a、v1.0.0b12）
- 完了済み項目:
  - Stage 0 §5.1: 保存済み引用からの admitted 生成を廃止。
    再確認可能な証拠チェーン（サーバー検証状態・抜粋ハッシュ/
    オフセット・全合格の再検証観測台帳・現在の権利）がある
    引用のみ admitted、それ以外は reference_only /
    revalidation_required。
  - Stage 0 §5.2: 独立性は登録制レビュー
    （register_independence_review、対象資料への束縛・
    レビュー者・信頼出所が必須）でのみ確認済み。呼び出し側の
    辞書申告は user_asserted。import/restore は降格。
  - Stage 0 §5.3: グラフ/ストア大規模処理（一括取得・索引・
    構築予算20000・範囲構築・キャンセル）。10,000資料/
    30,000引用/1,000成果物: グラフ 335.9ms（予算内）/
    全構築 946.2ms、進捗 2,277.1ms、レポート 6,892.3ms、
    成果物保存 129.4ms、RSS 189.8MB（b11: 約3,002ms /
    7,074ms / 20,782ms / 1,582ms / 375.6MB）。
    詳細は eval/b12-perf-stage0.json。
  - Stage 0 §5.4a: 研究タブ集約API（/research/overview）＋
    キャッシュ＋部分表示。本番レート制限 120/分は不変。
  - Stage 0 §5.4b: IAアダプター内で identifier 重複排除。
  - Stage 0 §5.4c: 主体抽出 0/4 → 4/4（表層パターンの逐語
    抽出＋測定側の概念ID解決。生成補完なし）。
  - Stage 0 §5.4d: セッション再利用テストのフレーク原因
    （トークン再発行が秒境界で束縛ハッシュを変える）を
    特定し、テストを単一発行に安定化。対象2件を5回連続通過。
  - Stage 0 §5.4e/f/g: 既存担保を確認（失効・権利変更の
    全経路反映、import/restore 降格）。§5.2側の表示穴は修正。
  - 回帰: pytest 764件（736 + 統合6 + 新規22）/ 失敗0 /
    skip0、外部セキュリティ 164/164、Playwright 7/7。
  - 記録: docs/b12-stage0.md
- Stage 1（§6〜§14）: ローカル研究オーケストレーターを実装
  （`research_agent.py`）。ResearchPlan は専用テーブル
  （スキーマ v7: research_plans / research_tasks）＋閉じた
  フィールド検証で保持し、execution_state と消費予算台帳は
  サーバー管理列（利用者入力では書けない）。3モード
  （Quick 30req/原典取得なし、Standard 80req、Deep 80req＋
  反証6次元・権威候補）は調査全体で 1つの HttpBudget を共有
  （ambient budget 共有＋再開時台帳シードで二重計上/消去なし）。
  タスク管理（依存・同時実行4・再試行2・期限・部分結果・
  チェックポイント・重複実行防止・失敗は失敗のまま）、
  暴走防止（時間/タスク数/追加調査 0・2・4 回/保存件数、
  進展なし停止、循環・同一検索拒否）、反証探索（候補≠誤り
  の注記を常時付記）、不足分析（提案は existence=unconfirmed）、
  統合レポート（根拠不足時は断定なし）、インジェクション
  8分類の検出（負例16件をテスト固定、制御フロー不変）。
  API: plans の作成/編集/実行/停止/再開/状態/レポート。
  MCPプロファイル不変・外部公開なし。引用自動保存は未実装
  （ゲート付き既存経路のみ）、詳細は docs/b12-stage1.md。
  回帰: pytest 807件（764 + 新規43）/ 失敗0 / skip0、
  外部セキュリティ 164/164、Playwright 7/7。
- Stage 2（§15〜§17）: NLI実モデルを取得条件を全て満たして
  取得（mDeBERTa-v3-base-mnli-xnli 量子化ONNX 7ファイル、
  359,318,185バイト、全ファイルのバイト数・SHA-256/git blob
  照合一致、リポジトリ外 `~/workspace/glm-models/nli-mdeberta/`、
  MIT再確認、外部データなし、venv変更なし）。
  `OnnxNLIBackend` 実装（マニフェスト検証・512トークン切詰め・
  MiniLMと同一のプロセス全体ゲート共用・CPU専用）。
  実測: ロード3.35秒、推論平均0.0343秒、最大RSS 901.9MB。
  限定評価35件（b11 14件＋合成追加21件）: Accuracy 0.7714、
  Macro F1 0.7497、誤支持率0.1818（4/22）、誤矛盾率0、
  OCR 4/4、言語別 en 0.5833/ja 0.7778/de 0.8333/fr・fi 4/4。
  **判断: NLIはshadow限定のまま、正式版の既定からは除外**
  （既定=Unavailable、GLM_NLI_MODEL_DIR明示時のみshadow）。
  XNLIにja/fi教師なしの制約をコード・文書に明記。
  回帰: pytest 817件（807 + 新規10）/ 失敗0 / skip0。
  詳細: docs/b12-stage2-nli.md
- Stage 3（§18〜§21）: 評価セット品質改善は凍結 b11 を
  変更せずオーバーレイで実施（lobid GND ライブ確認31件・
  全て200: 既存6＋直接確認10＋unresolved だった7名も
  検索＋直接取得で確認。付与率 人物 13→81・作品 0→55・
  概念 0→16・資料 0→18・情報源 13→81、グループ化不能
  281→197、分割間重複0。概念6スラッグは正確一致なしの
  ため未付与）。レビューパッケージ正式化（manifest・
  README・HTMLエクスポートのレビュー者ID互換修正）。
  人手評価は 0件のまま・一致度未測定。検索品質: Quick
  バリアント上限 3→5 の一般施策を採用（service Quick
  0.4667→0.5333、b8 Quick 0.4583→0.5583、異言語 Quick
  0.1667→0.3333、Standard・b6 sim・negative は不変。
  上限6は negative 悪化のため不採用。個別 F14 の悪化
  0.333→0.0 と Quick の HTTP 増を docs に開示。カント
  順位不安定は未解消）。主張構造化: 合成16件で12項目を
  測定（主体 8/9、他は全項目 1.0、原文保持 1.0）し、
  数量の年代化・物理単位・述語/目的語・主題主体・英語
  西暦の5欠陥を表層範囲で修正。回帰: pytest 825件 /
  失敗0 / skip0、セキュリティ 164/164。詳細:
  docs/b12-stage3.md
- Stage 4（§22〜§23）: 31機関の能力表を libraries.yaml から
  生成（docs/library-capabilities.md/.json、生成スクリプト
  eval/generate_library_capabilities.py、同期を pytest で検証）。
  登録31/実装13/実地検証あり8。ddb/europeana/gallica の
  capability_status を verification 記録に基づき整備。
  上流最小再確認（2026-11-29、合計9リクエスト）: NDLページ
  API 500継続、Finna 403、Gallica 403、Digi 到達不可、
  KB :image 404、lobid GND 200。詳細: docs/b12-stage4-5.md
- Stage 5（§24〜§25）: 研究エージェントタブ（Stage 1 計画
  API接続: 作成/実行/停止/再開/状態/統合レポート）と設定
  タブを新規追加。Playwright は検索17+ワークスペース6+
  研究1+新規エージェント1 が全合格、CI必須化済み。
  Zotero: 公式7.0.11を隔離取得したが libXtst 不足で起動不可
  （導入は管理者権限が必要で許可範囲外）→ 形式検証済み・
  実機未検証として証拠付きで記録。回帰: pytest 831件
  （825 + 新規6）/ 失敗0 / skip0、セキュリティ 164/164。
- Stage 6（§26・§50）: 開発者自己レビュー（独立した人間の
  監査ではない）を実施。計画/タスク/成果物の信頼偽造、
  偽の独立性レビューID、権利の現在状態のグラフ/レポート/
  エクスポート/エージェント結果への反映、エージェントと
  グラフの資源上限、未検証データの昇格を再現プローブで
  確認し、P0/P1 の新規欠陥は発見なし。新規回帰テスト6件
  （tests/test_b12_stage6.py）で固定。バージョンを
  1.0.0b12 へ更新し、CHANGELOG/README/README.ja/
  implementation-status を実態へ更新。回帰: pytest 837件
  （831 + 新規6）/ 失敗0 / skip0、外部セキュリティ
  164/164、Playwright 検索17+ワークスペース6+研究1+
  エージェント1（全て合格・skip 0）。検索品質は同一条件で
  再測定し Stage 3 と全指標一致（b6 fixed 0.9167 /
  challenge 1.0000 / b8 Standard 0.7667 / 異言語 0.7500 /
  service Quick 0.5333 / Standard 0.8667）。詳細:
  docs/b12-release-review.md
- 未完了項目: Phase C
- 最終コミット: （本書のコミットで更新。Stage 6 本体は a8e5768）
- PR: #23 https://github.com/shellingford570/global-library-mcp/pull/23
- CI: ブランチCIは push により実行（結果は別途確認）
- 失敗内容: PR #23 初回CIの test ジョブが未宣言依存 numpy への暗黙依存で失敗 → Stage 6 で修正し再実行（詳細は docs/b12-release-review.md）
- 次の作業: Phase B（本Stageでは進まない）
- リリース判定: b12 は Pre-release 可（自己レビューでP0/P1なし、全必須回帰 skip 0 で成功、検索品質はStage 3と同一）。詳細は docs/b12-release-review.md
- 残存問題: 進捗 2,277ms は Phase B 努力目標 2s を僅かに
  超過。登録済み独立性レビューは通常 0 件（発行経路は
  Stage 1 以降）。NLIは取得・shadow評価済みだが既定除外
  （人手評価0は不変）。b11残存制約（人手評価0、
  Zotero実機未検証、Quick Recall 0.4667、カント順位不安定、
  NDL上流500、評価セット294件 等）は不変。
- 有料API呼び出し: 0
