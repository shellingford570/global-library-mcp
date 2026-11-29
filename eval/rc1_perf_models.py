"""rc1 (§33): model-present and concurrent-operation measurements.

Conditions: no model (eval/rc1_perf.py), MiniLM present, NLI
present (shadow backend, loaded explicitly), and concurrent
operations (graph + progress + report in parallel threads at
1,000-document scale). Output: eval/rc1-perf-models.json.
Models are read from ~/workspace/glm-models (outside the repo).
"""
from __future__ import annotations

import json
import resource
import statistics
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from global_library_mcp import service as _LS  # noqa: F401

from b11_perf_final import seed  # noqa: E402
from global_library_mcp.evidence_graph import build_project_graph  # noqa: E402
from global_library_mcp.semantic_local import LocalSemanticBackend  # noqa: E402
from global_library_mcp.synthesis import generate_research_report  # noqa: E402
from global_library_mcp.workspace.research_artefacts import (  # noqa: E402
    project_research_progress)
from global_library_mcp.workspace.store import WorkspaceStore  # noqa: E402

MODELS = Path.home() / "workspace" / "glm-models"


def timed(fn, runs=3):
    samples = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        samples.append(round((time.perf_counter() - t0) * 1000, 1))
    return {"median_ms": statistics.median(samples), "runs": samples}


def main() -> None:
    out: dict = {"environment": "this VM (1.5 shared CPU class)"}

    # -- MiniLM present -------------------------------------------------
    minilm_dir = MODELS / "paraphrase-multilingual-MiniLM-L12-v2"
    if minilm_dir.exists():
        t0 = time.perf_counter()
        backend = LocalSemanticBackend(minilm_dir)
        load_ms = round((time.perf_counter() - t0) * 1000, 1)
        texts = [f"railway steam engine history document {i}" for i in range(20)]
        embed = timed(lambda: backend.encode(texts), runs=3)
        out["minilm"] = {"present": True, "load_ms": load_ms,
                         "embed_20_texts": embed,
                         "rss_mb_after": round(
                             resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}
    else:
        out["minilm"] = {"present": False}

    # -- NLI present (shadow) -------------------------------------------
    nli_dir = MODELS / "nli-mdeberta"
    if nli_dir.exists():
        from global_library_mcp.nli_backend import OnnxNLIBackend
        t0 = time.perf_counter()
        nli = OnnxNLIBackend(nli_dir)
        load_ms = round((time.perf_counter() - t0) * 1000, 1)
        pair = ("Steam engines powered early railways.",
                "Steam engines were used on early railways.")
        infer = timed(lambda: nli.predict(*pair), runs=3)
        out["nli"] = {"present": True, "load_ms": load_ms,
                      "predict_one_pair": infer,
                      "rss_mb_after": round(
                          resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}
    else:
        out["nli"] = {"present": False}

    # -- concurrent operations (1,000 docs) ------------------------------
    store = WorkspaceStore(":memory:")
    pid = store.create_project("perf-concurrent")["project_id"]
    seed(store, pid, 1000, 3, 100)
    results: dict = {}
    errors: list = []

    def run(name, fn):
        try:
            t0 = time.perf_counter()
            fn()
            results[name] = round((time.perf_counter() - t0) * 1000, 1)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{name}: {exc!r}")

    t0 = time.perf_counter()
    threads = [
        threading.Thread(target=run, args=("graph", lambda: build_project_graph(store, pid, limit=50))),
        threading.Thread(target=run, args=("progress", lambda: project_research_progress(store, pid))),
        threading.Thread(target=run, args=("report", lambda: generate_research_report(store, pid))),
        threading.Thread(target=run, args=("progress2", lambda: project_research_progress(store, pid))),
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    out["concurrent_1000docs"] = {
        "wall_ms": round((time.perf_counter() - t0) * 1000, 1),
        "per_op_ms": results, "errors": errors,
        "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}

    Path(__file__).with_name("rc1-perf-models.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
