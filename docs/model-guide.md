# Model guide / モデルガイド

Canonical summary. Detail: `docs/semantic-models.md`,
`docs/b10-model-card.md`, `docs/b11-nli-model-selection.md`,
`docs/b12-stage2-nli.md`.

## Software vs model licences

The software is Apache-2.0. The optional models below are
separate works with their own licences; installing the
software does not license any model.

| Model | Role | Licence (as recorded at acquisition) | Default |
|---|---|---|---|
| MiniLM (multilingual paraphrase) | Local semantic ranking / embeddings | per upstream model card | Not bundled; local install only |
| MoritzLaurer/mDeBERTa-v3-base-mnli-xnli @ 8adb042d | NLI claim screening | MIT (re-confirmed at acquisition) | **Excluded from the default** — shadow only |

## MiniLM (semantic search)

- Install the model files locally and point
  `GLM_SEMANTIC_MODEL_DIR` (or `GLM_SEMANTIC_EMBED_MODEL`) at
  them. Inference is local CPU only, behind a process-wide
  gate (cap 2 / queue 8 / 5 s, shared with the NLI backend).
- Without it, semantic ranking reports `unavailable` and the
  other ranking modes work unchanged.
- rc1 measurement: load ≈3.3 s, 20-text encode median
  ≈72.8 ms, process RSS ≈533 MB with the model loaded
  (`docs/rc1-verification.md` §33).

## NLI (shadow only — read this before enabling)

- Acquired in b12 under strict conditions: exact revision,
  total download 359,318,185 bytes ≤ 400 MiB, per-file
  SHA-256 verified, stored OUTSIDE the repository, never
  committed, local CPU only.
- Limited evaluation (35 cases): accuracy 0.7714, macro F1
  0.7497, **false-support rate 0.1818** — too high to gate
  evidence admission. Decision (unchanged in rc1): the NLI
  backend stays **shadow-only and out of the default
  configuration**; it runs only when `GLM_NLI_MODEL_DIR` is
  set explicitly, and its output never admits evidence.
- XNLI training data does not cover Japanese or Finnish as
  supervised languages; per-language results are recorded in
  `docs/b12-stage2-nli.md`.
- Without any model, claim verification reports
  `not_checked` honestly rather than guessing.

## No-model behaviour

Everything in the Research Beta set — search, OCR, original
verification, comparison, workspace, research agent —
works with no model installed. Models only affect the
optional semantic ranking and the shadow NLI screening.
