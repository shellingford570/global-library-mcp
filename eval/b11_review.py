"""Human-review package for the b11 evaluation set (section 20).

Produces a BLIND review CSV: reviewers see the case material and
the system's output, never the expected label or the label
provenance.  Judgement options follow the brief: correct /
partially_correct / incorrect / insufficient_evidence /
cannot_judge / out_of_scope.  Blank judgements are NEVER counted
as reviewed (see b11_agreement.py).  Also emits a standalone local
HTML review page (no network, no expected labels embedded) that
exports the filled judgements as JSON in the browser.

No reviewer has been recruited and no human evaluation exists at
b11 submission time; this tooling only prepares the package.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path

JUDGEMENTS = ["correct", "partially_correct", "incorrect",
              "insufficient_evidence", "cannot_judge", "out_of_scope"]

COLUMNS = ["case_id", "category", "material", "system_output",
           "reviewer_id", "judgement", "comment", "reviewed_at"]


def blind_rows(cases: list[dict]) -> list[dict]:
    rows = []
    for c in cases:
        rows.append({
            "case_id": c["case_id"],
            "category": c.get("category") or "",
            "material": json.dumps(c.get("task"), ensure_ascii=False)[:2000],
            "system_output": "",   # filled by the evaluation runner
            "reviewer_id": "", "judgement": "", "comment": "",
            "reviewed_at": "",
        })
    return rows


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS)
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


DATASET_VERSION = "b11-research-validation (frozen 2026-11-28; " \
                  "review package formalised b12 Stage 3, 2026-11-29)"


def package_manifest(payload: dict) -> dict:
    """b12 Stage 3 (section 19): explicit package identity so a
    later reviewer can tell exactly which dataset version their
    judgements belong to.  ``human_evaluation`` records the true
    state - zero reviewers, agreement unmeasured - and is only
    ever updated by importing real judgement files."""
    return {
        "package": "blind human-review package",
        "dataset": payload.get("dataset"),
        "dataset_version": DATASET_VERSION,
        "dataset_sha256": payload.get("sha256"),
        "case_count": payload.get("case_count"),
        "judgement_vocabulary": JUDGEMENTS,
        "import_format": "CSV with COLUMNS, or JSON "
                           "{reviewer_id: {case_id: judgement}}",
        "import_rules": [
            "reviewer_id is required",
            "judgements outside the vocabulary are rejected",
            "blank judgements are excluded, never counted as reviewed",
            "conflicting duplicates (same reviewer, same case, "
            "different judgement) are rejected; identical duplicates "
            "are idempotent",
        ],
        "agreement": "b11_agreement.agreement_report: percent "
                     "agreement + Cohen's kappa (2 reviewers) / "
                     "Krippendorff's alpha (nominal)",
        "human_evaluation": {"reviewers": 0, "judgements": 0,
                             "agreement": "unmeasured"},
    }


def import_judgements(text: str, fmt: str = "csv") -> dict:
    """Import filled judgements and compute agreement, delegating
    the validation rules to b11_agreement.load_judgements."""
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).resolve().parent))
    import b11_agreement as _ag
    reviewers = _ag.load_judgements(text, fmt)
    return {"reviewers": reviewers,
            "agreement": _ag.agreement_report(reviewers)}


def review_html(rows: list[dict]) -> str:
    data = json.dumps(rows, ensure_ascii=False)
    options = "".join(f'<option value="{j}">{j}</option>' for j in JUDGEMENTS)
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<title>b11 blind review (local only)</title></head>
<body><h1>b11 人手レビュー（ブラインド・ローカル専用）</h1>
<p>データセット版: {DATASET_VERSION}</p>
<p>期待ラベルは含まれていません。空欄の判定はレビュー済みとして数えられません。</p>
<label>レビュー者ID（必須） <input id="rid" type="text"></label>
<div id="app"></div>
<button id="dl">判定をJSONでダウンロード</button>
<script>
const ROWS = {data};
const OPTS = `{options}`;
const state = {{}};
const app = document.getElementById('app');
ROWS.forEach(r => {{
  const d = document.createElement('div');
  d.style.border = '1px solid #888'; d.style.margin = '8px'; d.style.padding = '8px';
  d.innerHTML = '<b>' + r.case_id + '</b> [' + r.category + ']<pre>' +
    r.material.replace(/</g, '&lt;') + '</pre>';
  const sel = document.createElement('select');
  sel.innerHTML = '<option value=""></option>' + OPTS;
  sel.onchange = () => {{ state[r.case_id] = sel.value; }};
  d.appendChild(sel); app.appendChild(d);
}});
document.getElementById('dl').onclick = () => {{
  const rid = document.getElementById('rid').value.trim();
  if (!rid) {{ alert('レビュー者IDを入力してください'); return; }}
  const filled = {{}};
  Object.keys(state).forEach(k => {{ if (state[k]) filled[k] = state[k]; }});
  const out = {{}};
  out[rid] = filled;
  const blob = new Blob([JSON.stringify(out, null, 1)],
    {{type: 'application/json'}});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = 'b11-review.json';
  a.click();
}};
</script></body></html>"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="eval/b11-cases.json")
    ap.add_argument("--out-dir", default="eval/b11-review")
    args = ap.parse_args()
    payload = json.loads(Path(args.dataset).read_text())
    rows = blind_rows(payload["cases"])
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "b11-review.csv").write_text(to_csv(rows))
    (out / "b11-review.html").write_text(review_html(rows))
    (out / "manifest.json").write_text(json.dumps(
        package_manifest(payload), ensure_ascii=False, indent=1))
    (out / "README.md").write_text(
        "# Blind human-review package\n\n"
        f"Dataset version: {DATASET_VERSION}\n\n"
        "Reviewers judge each case in `b11-review.html` (local "
        "only, no expected labels) or in `b11-review.csv`, entering "
        "their reviewer_id and one judgement per case from the "
        "closed vocabulary in `manifest.json`. Blank judgements "
        "are never counted as reviewed. Exported JSON has the form "
        "`{reviewer_id: {case_id: judgement}}` and imports through "
        "`b11_review.import_judgements` (validation: reviewer_id "
        "required, out-of-vocabulary judgements rejected, "
        "conflicting duplicates rejected, identical duplicates "
        "idempotent); agreement is computed by "
        "`b11_agreement.agreement_report`.\n\n"
        "Current state: **0 human reviewers, 0 judgements, "
        "agreement unmeasured.** No human evaluation exists; "
        "nothing in this package is a human-evaluation result.\n")
    print("review rows:", len(rows), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
