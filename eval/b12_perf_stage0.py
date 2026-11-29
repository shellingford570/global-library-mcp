"""b12 Stage 0 performance measurement (section 5.3).

Same seeding and scales as eval/b11_perf_final.py (100 / 1,000 /
10,000 documents, 3 citations per document, artefacts 10 / 100 /
1,000), so the numbers are directly comparable with
eval/b11-perf-final.json. Additions: the graph is measured both
with the default build budget (which truncates honestly) and
with an effectively unlimited budget (full build), and the
processed totals + totals_exact flag are recorded for each.
Output: eval/b12-perf-stage0.json.
"""
from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from global_library_mcp import service as _LS  # noqa: F401

from b11_perf_final import seed, timed  # noqa: E402  (same seed/timing)
from global_library_mcp.evidence_graph import build_project_graph  # noqa: E402
from global_library_mcp.synthesis import generate_research_report  # noqa: E402
from global_library_mcp.workspace.research_artefacts import (  # noqa: E402
    project_research_progress, save_artefact)
from global_library_mcp.workspace.store import WorkspaceStore  # noqa: E402


def main() -> None:
    out = {"environment": "this VM (1.5 shared CPU class)",
           "seed": "identical to eval/b11_perf_final.py",
           "scales": []}
    for docs, cits_per_doc, arts in ((100, 3, 10), (1000, 3, 100),
                                     (10000, 3, 1000)):
        store = WorkspaceStore(":memory:")
        pid = store.create_project(f"perf-{docs}")["project_id"]
        t0 = time.perf_counter()
        seed(store, pid, docs, cits_per_doc, arts)
        seed_ms = round((time.perf_counter() - t0) * 1000, 1)
        budgeted = build_project_graph(store, pid, limit=50)
        full = build_project_graph(store, pid, limit=50,
                                   max_build_nodes=10 ** 9)
        row = {
            "documents": docs,
            "citations": docs * cits_per_doc,
            "artefacts": arts,
            "seed_ms": seed_ms,
            "graph_total_nodes": full["total_nodes"],
            "graph_total_edges": full["total_edges"],
            "graph_build_and_page_budgeted": timed(
                lambda: build_project_graph(store, pid, limit=50)),
            "graph_budgeted_processed_nodes": budgeted["total_nodes"],
            "graph_budgeted_totals_exact": budgeted["totals_exact"],
            "graph_build_and_page_full": timed(
                lambda: build_project_graph(
                    store, pid, limit=50, max_build_nodes=10 ** 9)),
            "progress": timed(
                lambda: project_research_progress(store, pid)),
            "report": timed(
                lambda: generate_research_report(store, pid), runs=2),
            "artefact_save_at_scale": timed(
                lambda: save_artefact(store, pid, "claim_assessment",
                                      "scale-probe",
                                      {"assessments": []}), runs=2),
            "peak_rss_mb": round(
                resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
        }
        out["scales"].append(row)
        print(json.dumps(row, ensure_ascii=False))
    out_path = Path(__file__).with_name("b12-perf-stage0.json")
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                        encoding="utf-8")


if __name__ == "__main__":
    main()
