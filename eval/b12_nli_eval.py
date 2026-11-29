"""b12 Stage 2 real-model NLI evaluation (sections 16-17).

LOCAL-ONLY script - NOT part of the required CI suite.  It runs
only when a verified model directory is available:

    GLM_NLI_MODEL_DIR=~/workspace/glm-models/nli-mdeberta \
        .venv/bin/python eval/b12_nli_eval.py [--out eval/b12-nli-result.json]

Without the env var (or with an unverifiable directory) it prints
the explicit skip reason and exits 0 without evaluating anything.

Metrics: accuracy, macro F1, per-class precision/recall,
confusion matrix, false-support rate (predicted entailment where
expected is contradiction/neutral, over non-entailment cases),
false-contradiction rate (predicted contradiction where expected
is entailment, over entailment cases), per-language accuracy,
OCR-noise subset accuracy, per-case CPU inference time, peak RSS.
NLI is evaluated as a SHADOW signal only; nothing here feeds any
admission gate.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

LABELS = ("entailment", "contradiction", "neutral")


def _norm(relation: str) -> str:
    return "contradiction" if relation == "contradiction_candidate" else relation


def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    correct = sum(1 for r in rows if r["predicted"] == r["expected"])
    confusion: Counter = Counter()
    per_class = {}
    for lab in LABELS:
        tp = sum(1 for r in rows if r["expected"] == lab and r["predicted"] == lab)
        fp = sum(1 for r in rows if r["expected"] != lab and r["predicted"] == lab)
        fn = sum(1 for r in rows if r["expected"] == lab and r["predicted"] != lab)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        per_class[lab] = {"precision": round(prec, 4), "recall": round(rec, 4),
                          "f1": round(f1, 4), "support": tp + fn}
    for r in rows:
        confusion[(r["expected"], r["predicted"])] += 1
    non_ent = [r for r in rows if r["expected"] != "entailment"]
    ent = [r for r in rows if r["expected"] == "entailment"]
    by_lang: dict[str, dict] = {}
    grouped: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        grouped[r["language"]].append(r)
    for lang, rs in sorted(grouped.items()):
        by_lang[lang] = {"cases": len(rs),
                         "accuracy": round(
                             sum(1 for r in rs if r["predicted"] == r["expected"])
                             / len(rs), 4)}
    ocr = [r for r in rows if r["kind"] == "ocr_noise"]
    times = [r["seconds"] for r in rows]
    return {
        "cases": n,
        "accuracy": round(correct / n, 4) if n else 0.0,
        "macro_f1": round(sum(per_class[l]["f1"] for l in LABELS) / 3, 4),
        "per_class": per_class,
        "confusion": {f"{k[0]}->{k[1]}": v for k, v in sorted(confusion.items())},
        "false_support_rate": {
            "value": round(sum(1 for r in non_ent if r["predicted"] == "entailment")
                           / len(non_ent), 4) if non_ent else None,
            "denominator": len(non_ent),
            "definition": "predicted entailment among cases whose expected "
                          "relation is contradiction or neutral"},
        "false_contradiction_rate": {
            "value": round(sum(1 for r in ent if r["predicted"] == "contradiction")
                           / len(ent), 4) if ent else None,
            "denominator": len(ent),
            "definition": "predicted contradiction among entailment cases"},
        "per_language": by_lang,
        "ocr_noise": {"cases": len(ocr),
                      "accuracy": round(
                          sum(1 for r in ocr if r["predicted"] == r["expected"])
                          / len(ocr), 4) if ocr else None},
        "inference_seconds": {"mean": round(sum(times) / len(times), 4) if times else None,
                              "max": round(max(times), 4) if times else None},
        "peak_rss_mb": round(
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", nargs="+",
                    default=["eval/b11_nli_cases.json", "eval/b12_nli_cases.json"])
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    from global_library_mcp.nli_backend import (
        NLINotAvailable, OnnxNLIBackend, nli_backend_unavailable_reason)

    model_dir = os.environ.get("GLM_NLI_MODEL_DIR")
    if not model_dir:
        print("SKIP: GLM_NLI_MODEL_DIR unset - real NLI model not "
              "configured in this environment; no evaluation performed. "
              "This is a local-only script, not part of required CI.")
        return 0
    try:
        backend = OnnxNLIBackend(model_dir)
    except NLINotAvailable as exc:
        print(f"SKIP: real NLI model unavailable: {exc}")
        return 0

    cases: list[dict] = []
    for path in args.cases:
        cases.extend(json.loads((ROOT / path).read_text())["cases"])
    rows = []
    for c in cases:
        t0 = time.perf_counter()
        out = backend.predict(c["premise"], c["hypothesis"])
        dt = time.perf_counter() - t0
        rows.append({"case_id": c["case_id"], "language": c["language"],
                     "kind": c["kind"], "expected": c["expected_relation"],
                     "predicted": _norm(out["label"]),
                     "scores": out["scores"], "seconds": round(dt, 4)})
    result = {
        "evaluation_kind": "real_model_shadow",
        "model_id": backend.model_id,
        "model_revision": backend.model_revision,
        "backend_kind": backend.backend_kind,
        "nli_status": backend.status(),
        "note": "Shadow/reference signal only. ja/fi are NOT in the "
                "XNLI fine-tuning languages; per-language numbers for "
                "ja/fi are zero-shot transfer measurements, not "
                "supervised quality. Cases: b11 proxy set (agent-"
                "labelled) + b12 synthetic extension (agent-authored).",
        "metrics": metrics(rows),
        "rows": rows,
    }
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.out:
        (ROOT / args.out).write_text(text)
    m = result["metrics"]
    print(f"accuracy {m['accuracy']} macroF1 {m['macro_f1']} "
          f"cases {m['cases']} rssMB {m['peak_rss_mb']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
