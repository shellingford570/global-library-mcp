# Blind human-review package

Dataset version: b11-research-validation (frozen 2026-11-28; review package formalised b12 Stage 3, 2026-11-29)

Reviewers judge each case in `b11-review.html` (local only, no expected labels) or in `b11-review.csv`, entering their reviewer_id and one judgement per case from the closed vocabulary in `manifest.json`. Blank judgements are never counted as reviewed. Exported JSON has the form `{reviewer_id: {case_id: judgement}}` and imports through `b11_review.import_judgements` (validation: reviewer_id required, out-of-vocabulary judgements rejected, conflicting duplicates rejected, identical duplicates idempotent); agreement is computed by `b11_agreement.agreement_report`.

Current state: **0 human reviewers, 0 judgements, agreement unmeasured.** No human evaluation exists; nothing in this package is a human-evaluation result.
