"""b12 Stage 3 (section 21): extended claim-structuring metrics.

The b11 fixture measured only subject / year / place over 4 cases;
predicate, object, quantity, unit, negation and condition had NO
labelled cases.  This script measures all twelve structuring
fields over a small SYNTHETIC fixture set authored for this stage
(``b12-stage3-claim-fixtures.json``; every case records its basis).
Labels are the fixture author's reading of each synthetic
statement - agent-assigned, not human annotation and not
source-confirmed ground truth.  A field with no labelled case is
reported "unmeasured"; a labelled field the extractor misses is
reported with its real rate, never rounded up.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from global_library_mcp import service as _LS  # noqa: F401
from global_library_mcp.research import structure_claim  # noqa: E402

FIELDS = ("subject", "predicate", "object", "event", "year", "place",
          "quantity", "unit", "negation", "condition", "attribution",
          "modality", "uncertainty")


def _subject_hit(got, want: str) -> bool:
    if got == want:
        return True
    if isinstance(got, str) and got.startswith("concept:"):
        from global_library_mcp import lexicon as _lx
        for e in _lx.load_lexicon()["concepts"]:
            if e["concept_id"] != got:
                continue
            forms = []
            for group in ((e.get("labels") or {}),
                          (e.get("historical_variants") or {})):
                for vals in group.values():
                    forms.extend(vals)
            return want in forms
    return False


def measure(cases: list[dict]) -> dict:
    hits = {f: 0 for f in FIELDS}
    totals = {f: 0 for f in FIELDS}
    preserved = 0
    rows = []
    for case in cases:
        claim = structure_claim(case["statement"])
        d = claim.to_dict()
        if claim.original_statement == case["statement"]:
            preserved += 1
        row = {"case_id": case["case_id"], "fields": {}}
        for field, want in (case.get("expect") or {}).items():
            totals[field] += 1
            if field == "subject":
                hit = _subject_hit(d.get("subject"), want)
            elif field == "year":
                hit = want in ((d.get("time") or {}).get(
                    "years_mentioned") or [])
            elif field == "quantity":
                hit = (d.get("quantity") or {}).get("value") == want
            elif field == "unit":
                hit = (d.get("quantity") or {}).get("unit") == want
            elif field == "negation":
                hit = (d.get("negation") is True) == want
            elif field == "condition":
                hit = (bool(d.get("condition")) == want)
            elif field == "attribution":
                hit = (bool(d.get("attribution")) == want)
            elif field == "uncertainty":
                hit = (bool(d.get("uncertainty")) == want)
            else:  # predicate, object, event, place, modality: verbatim/label
                hit = d.get(field) == want
            hits[field] += 1 if hit else 0
            row["fields"][field] = hit
        rows.append(row)
    rates = {f: (round(hits[f] / totals[f], 4) if totals[f]
                 else "unmeasured") for f in FIELDS}
    return {"cases": len(cases), "per_field_rate": rates,
            "per_field_counts": {f: {"hit": hits[f], "of": totals[f]}
                                 for f in FIELDS},
            "fields_without_labelled_cases":
                [f for f in FIELDS if not totals[f]],
            "original_statement_preservation_rate":
                round(preserved / len(cases), 4) if cases else 0,
            "rows": rows}


def main() -> None:
    payload = json.loads((ROOT / "eval/b12-stage3-claim-fixtures.json")
                         .read_text(encoding="utf-8"))
    result = {"fixture": payload["fixture_note"],
              "extraction": measure(payload["cases"])}
    out = ROOT / "eval/b12-stage3-quality-metrics.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print(json.dumps(result["extraction"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
