"""b12 Stage 6 (sections 26/50): self-review regression pins.

Consolidates the Stage 6 reviewer-stance probes that were not
already pinned elsewhere: nested plan-field forgery, artefact
status forgery, fake independence review ids, current-rights
reflection into the agent gap analysis / integrated report and
the Evidence Graph, and the graph build-budget clamp. This is
the developers' own self-review, NOT an independent human
security audit.
"""
from __future__ import annotations

import pytest

import global_library_mcp.service  # noqa: F401
from global_library_mcp import research_agent as ra
from global_library_mcp.evidence_graph import build_project_graph
from global_library_mcp.research import independence_state
from global_library_mcp.workspace.research_artefacts import validate_payload
from global_library_mcp.workspace.store import WorkspaceStore


def _store(tmp_path):
    store = WorkspaceStore(tmp_path / "w.db")
    pid = store.create_project("stage6")["project_id"]
    return store, pid


def test_plan_nested_task_dict_cannot_forge_trust_fields():
    with pytest.raises(ra.PlanError):
        ra.validate_plan({"research_question": "q",
                          "search_tasks": [{"query": "x", "admitted": True}]})
    with pytest.raises(ra.PlanError):
        ra.validate_plan({"research_question": "q",
                          "verification_tasks": [{"query": "x",
                                                  "verified": True}]})


def test_artefact_payload_cannot_forge_admitted_status_or_text():
    with pytest.raises(ValueError):
        validate_payload("claim_assessment",
                         {"assessments": [{"status": "admitted"}]})
    with pytest.raises(ValueError):
        validate_payload("claim_assessment",
                         {"assessments": [], "claim": {"ocr_text": "x"}})


def test_fake_independence_review_id_stays_user_asserted():
    fact = {"library_id": "ndl", "record_id": "1",
            "independence_review": {
                "basis": "a long plausible basis typed by the caller",
                "source": "server_independence_review",
                "reviewer": "caller", "review_id": "ivr_0000fake"}}
    assert independence_state(fact) == "user_asserted_independence"


def test_current_rights_reflected_in_agent_gaps_and_graph(tmp_path):
    store, pid = _store(tmp_path)
    doc = store.save_document(pid, "ndl", "r1", {
        "title": "Restricted work",
        "rights_snapshot": {"statement": "Public Domain"}})
    store.add_rights_observation(
        doc["saved_document_id"], "In Copyright", "in_copyright",
        "live_fetch", "observed")
    gaps = ra.analyze_gaps(store, pid)
    assert any(g["kind"] == "rights_restricted" for g in gaps)
    graph = build_project_graph(store, pid)
    doc_nodes = [n for n in graph["nodes"] if n["type"] == "document"]
    assert doc_nodes and doc_nodes[0]["excerpt_display"] == "forbidden"
    assert doc_nodes[0]["rights_category"] == "in_copyright"


def test_integrated_report_carries_no_excerpt_text(tmp_path):
    store, pid = _store(tmp_path)
    payload = ra.validate_plan({"research_question": "q",
                                "approval_state": "approved"})
    row = store.create_research_plan(pid, payload)
    report = ra.build_integrated_report(store, row)
    import json
    blob = json.dumps(report)
    assert "original_excerpt" not in blob
    assert report["conclusion"].startswith("insufficient_evidence")


def test_graph_limit_is_clamped_to_hard_cap(tmp_path):
    store, pid = _store(tmp_path)
    graph = build_project_graph(store, pid, limit=10**9)
    assert graph["limit"] == 2000
    assert graph["build_node_budget"] == 20000
