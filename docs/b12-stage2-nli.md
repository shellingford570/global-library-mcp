# b12 Stage 2 — NLI 実モデルの条件付き取得・実装・限定評価（§15〜§17）

実施日: 2026-11-29。結論: **§15 の取得条件をすべて満たしたため取得を実施**。
モデルは shadow / 参考信号専用に留め、**正式版の既定は従来どおり
Unavailable（GLM_NLI_MODEL_DIR 未設定時は NLI 無効）** とする判断を
本書で確定する（§17: 精度・誤支持率が昇格利用には不十分なため）。

## §15 取得条件の充足証拠

| 条件 | 充足 | 証拠 |
|---|---|---|
| 公式配布元のみ・固定 revision | ✓ | HF 公式 `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli`、`resolve/8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c/…` から個別取得。取得前に HF API (`?blobs=true`) で `sha` が固定 revision と一致することを確認 |
| ライセンス再確認 | ✓ | HF API の `cardData.license = mit`、`tags` に `license:mit` を取得当日再確認 |
| ファイル単位バイト数・SHA-256 照合 | ✓ | 下表。全ファイル一致 |
| 合計 ≤400MiB・リポジトリ全体取得禁止 | ✓ | 取得 7 ファイル合計 **359,318,185 バイト**（≤419,430,400）。全リポジトリ約2.59GB は取得していない。`model.safetensors` / `pytorch_model.bin` / 非量子化 ONNX は取得していない |
| GitHub にコミットしない・リポジトリ外配置 | ✓ | 配置 `~/workspace/glm-models/nli-mdeberta/`（リポジトリ外、MiniLM と同方針）。各コミット前に `git status` でモデルファイル不在を確認 |
| ローカル CPU 推論のみ・有料不使用・リモートコード禁止 | ✓ | ONNX Runtime `CPUExecutionProvider` のみ、`tokenizers` 標準経路のみ。`trust_remote_code` 相当は不使用。有料 API 呼び出し 0 |
| 既存環境を破壊しない | ✓ | venv への新規インストール **なし**（既存 onnxruntime 1.32.0 / tokenizers 0.23.3 をそのまま使用、pyproject 不変） |
| 外部データ依存なし | ✓ | HF API のファイル一覧（12件）に `*.onnx_data` なし。取得した ONNX 本体のバイト列に `onnx_data` / `external_data` 参照なし。単一ファイルでセッション構築成功 |

### ファイル別照合結果（HF API メタデータ ⇔ 実ファイル）

| ファイル | バイト数 | 照合 |
|---|---|---|
| `onnx/model_quantized.onnx` | 338,679,133 | SHA-256 `27c39e884c14b03cf46cfc5485971b6db70ff330220d93dfe729c63fde43af0e` 一致 |
| `tokenizer.json` | 16,331,396 | SHA-256 `3aca3ce69a0a35aeb144a52c4f1d41c4246b8785f8f398315cc8fb6b24057810` 一致 |
| `spm.model` | 4,305,025 | SHA-256 `13c8d666d62a7bc4ac8f040aab68e942c861f93303156cc28f5c7e885d86d6e3` 一致 |
| `config.json` | 1,066 | git blob `25b875998a15441ca06ee6d96b4cae362514549d` 一致（`git hash-object` で再計算） |
| `tokenizer_config.json` | 1,256 | git blob `173d68ceeb1e02125bda27f0867401b1deaad258` 一致 |
| `special_tokens_map.json` | 286 | git blob `2c9cb07c8fdeeb5ac3ceafb170592e990b204dcd` 一致 |
| `added_tokens.json` | 23 | git blob `d8d263667449f525ae294e10a31b032d4b7eaf1b` 一致 |
| **合計** | **359,318,185** | 配置先ディスク使用量も同値 |

ダウンロードはプロキシ環境変数を継承し `NO_PROXY=localhost,127.0.0.1`
を設定してファイル単位で実施し、各ファイルのサイズを確認した。

## §16 実装

- `OnnxNLIBackend`（`src/global_library_mcp/nli_backend.py`）:
  量子化 ONNX + fast tokenizer。ロード前に固定マニフェスト
  （バイト数・SHA-256・`config.json` の id2label）で検証し、
  不一致・symlink は拒否。プロセス全体シングルトン
  （`get_nli_backend()`、環境変数 `GLM_NLI_MODEL_DIR`）。
- 判定: entailment / neutral / contradiction（argmax、スコア併記）、
  空入力は `insufficient_context`、ロード/推論失敗は
  `NLINotAvailable`（= `unavailable` として記録、推測しない）。
- ラベルマッピング: 0=entailment / 1=neutral / 2=contradiction
  （config.json で検証）。入力はペア符号化し **512 トークンで
  切り詰め**（実測: 長文前提は 512 に切り詰められて推論成功）。
- 同時推論: MiniLM と**同一のプロセス全体ゲート**（同時2・
  キュー8・取得期限5秒）を共用。6並行呼び出しの正常完了を実測。
- 実測: ロード 3.35 秒、推論 0.018〜0.136 秒/件（評価時平均
  0.0343 秒、最大 0.1062 秒）、**最大 RSS 901.9 MB**。
- キャンセル: 同期 `predict` は ONNX 実行自体の中断はできない。
  executor 経由の場合もゲート予約はスレッド実終了まで保持され
  （MiniLM と同方針）、上限超過はフェイルクローズで
  `NLINotAvailable` になる。

### XNLI 制約の明記
**XNLI の教師データに日本語・フィンランド語は含まれていない**
（XNLI 15言語に ja/fi なし）。基盤エンコーダは多言語だが、
ja/fi の NLI 精度は教師なし転移であり**高精度を前提にしない**。
この制約は本書・`nli_backend.py` のコード内コメント・
評価結果 JSON の note の三箇所に明記した。

## §17 評価（shadow 限定）と運用判断

評価: `eval/b12_nli_eval.py`（ローカル専用、必須 CI 外。
未設定時は理由を明示して SKIP 終了）。ケースは b11 プロキシ
14件（エージェントラベル）＋ b12 合成追加 21件
（`eval/b12_nli_cases.json`、合成である旨を明記）= **35件**。
結果の生データ: `eval/b12-nli-result.json`。

| 指標 | 値（分母） |
|---|---|
| Accuracy | **0.7714（27/35）** |
| Macro F1 | **0.7497** |
| entailment P/R/F1 | 0.7500 / 0.9231 / 0.8276（support 13） |
| contradiction P/R/F1 | 0.9091 / 0.7692 / 0.8333（support 13） |
| neutral P/R/F1 | 0.6250 / 0.5556 / 0.5882（support 9） |
| 混同行列 | entailment→entailment 12, →neutral 1 / contradiction→contradiction 10, →entailment 1, →neutral 2 / neutral→neutral 5, →entailment 3, →contradiction 1 |
| 誤支持率 | **0.1818（4/22）**（期待が contradiction/neutral なのに entailment 予測） |
| 誤矛盾率 | **0.0000（0/13）**（entailment 期待で contradiction 予測） |
| 言語別 Accuracy | en 0.5833（7/12）、ja 0.7778（7/9）、de 0.8333（5/6）、fr 1.0000（4/4）、fi 1.0000（4/4） |
| OCRノイズ耐性 | 1.0000（4/4） |
| CPU 推論時間 | 平均 0.0343 秒 / 最大 0.1062 秒 |
| 最大 RSS | 901.9 MB |

部分集計: b11 既存14件のみでは 13/14（0.9286）、追加21件では
14/21（0.6667）。主な誤りは条件文・推測表現を entailment と
誤支持するケース（en/de の conditional、en の speculation）と、
単位換算（2m→200cm を neutral 化）、時代不一致の取りこぼし。
fi の 4/4 は分母が小さく教師なし転移の偶然を含むため、
fi 高精度の証拠とは扱わない。

### 運用判断
- **NLI は shadow / 参考信号に限定し、正式版の既定機能からは
  除外する**（既定 = Unavailable、明示的に `GLM_NLI_MODEL_DIR`
  を設定した場合のみ shadow 評価）。理由: 誤支持率 0.1818 は
  根拠支持の誤判定として無視できず、条件・推測の区別が弱い。
  無理な採用はしない。
- 不変条件の再固定: `shadow_assess` は実モデルでも
  `rule_based_status` を一切変更せず、ゲート不合格候補を
  昇格させないことを単体テストで固定（rejected /
  insufficient_evidence の両状態で確認）。
- 採用ゲート緩和なし。MCP 構成不変（15/14/5）。

## テスト
- 新規単体テスト 10件（`tests/test_b12_stage2_nli.py`、
  実モデル不要: フェイクセッション注入・マニフェスト検証・
  ファクトリ既定・shadow 不昇格・eval スクリプト SKIP 明示）。
- 全回帰: **pytest 817件（807 + 新規10）/ 失敗0 / skip0**。
  実モデル依存の評価は必須 CI に入れていない。

## 未達・残存事項
- 人手アノテーションによる評価は依然 0（全ケースが
  エージェント作成のプロキシ/合成）。実モデル品質の確定値
  ではない。
- ja/fi は XNLI 教師外（上記）。大規模評価セットでの測定なし
  （本 Stage の方針どおり小規模に限定）。
- 同期推論の途中キャンセルは不可（ゲート予約保持で代替）。
