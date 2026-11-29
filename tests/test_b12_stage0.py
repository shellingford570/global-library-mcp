"""b12 Stage 0 regression tests (finalization brief section 5).

- 5.1: saved citations never self-admit from stored statuses.
- 5.2: independence requires a REGISTERED review bound to the
  exact document; caller-typed review dicts are assertions.
- 5.3: graph build budget / scope / cancellation; bulk store
  reads keep identical semantics.
- 5.4a: aggregated research overview endpoint.
- 5.4b: IA adapter dedupes repeated identifiers in a response.
- 5.4c: surface subject extraction (verbatim, never inferred).
- 5.4e/f/g: invalidation and rights changes propagate to
  graph / report; import and restore downgrade trust.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from global_library_mcp.research import (  # noqa: E402
    compare_facts, independence_state, register_independence_review,
    structure_claim)
from global_library_mcp.web.workspace_api import _assess_claim_citations  # noqa: E402
from global_library_mcp.workspace.store import WorkspaceStore  # noqa: E402

TEXT = "明治25年に横浜で発電所が建設された。"
CLAIM = {"claim_id": "c1", "original_statement": TEXT,
         "place": "横浜", "time": {"years_mentioned": [1892]}}
_CHECKS = {"page_fetch": "ok", "page_identity": True,
           "document_identity": True, "excerpt_present": True,
           "excerpt_hash_matches": True}


def _store(tmp_path):
    store = WorkspaceStore(str(tmp_path / "ws.db"))
    pid = store.create_project("P")["project_id"]
    doc = store.save_document(pid, "ndl", "R1", {"title": "Doc"})
    return store, pid, doc


def _genuine_citation(store, doc, **overrides):
    fields = {
        "page_id": "p1", "citation_key": "ndl:R1:p1",
        "original_excerpt": TEXT,
        "excerpt_hash": hashlib.sha256(TEXT.encode()).hexdigest(),
        "excerpt_start": 0, "excerpt_end": len(TEXT),
        "ocr_source": "ndl", "provenance": "system_fetched",
        "quotation_verification_status": "verified_against_fetched_ocr",
        "page_mapping_status": "verified",
        "verified_at": "2026-01-01T00:00:00Z",
        "rights_at_save": {"statement": "Public domain",
                           "category": "public_domain"}}
    fields.update(overrides)
    cit = store.save_citation(doc["saved_document_id"], fields)
    store.add_verification_observation(
        cit["citation_id"], "unchanged", {"checks": dict(_CHECKS)})
    return cit


# ------------------------------------------------------------------ 5.1

def test_51_bare_status_strings_do_not_admit(tmp_path):
    store, pid, doc = _store(tmp_path)
    cit = store.save_citation(doc["saved_document_id"], {
        "page_id": "p1", "citation_key": "ndl:R1:p1",
        "original_excerpt": TEXT,
        "quotation_verification_status": "verified",
        "page_mapping_status": "verified"})
    rows = _assess_claim_citations(store, pid, CLAIM, [cit["citation_id"]])
    assert rows[0]["status"] == "evidence_reference_only"


def test_51_real_status_without_reverification_needs_revalidation(tmp_path):
    store, pid, doc = _store(tmp_path)
    cit = store.save_citation(doc["saved_document_id"], {
        "page_id": "p1", "citation_key": "ndl:R1:p1",
        "original_excerpt": TEXT,
        "excerpt_hash": hashlib.sha256(TEXT.encode()).hexdigest(),
        "excerpt_start": 0, "excerpt_end": len(TEXT),
        "ocr_source": "ndl", "provenance": "system_fetched",
        "quotation_verification_status": "verified_against_fetched_ocr",
        "page_mapping_status": "verified",
        "verified_at": "2026-01-01T00:00:00Z",
        "rights_at_save": {"statement": "Public domain",
                           "category": "public_domain"}})
    rows = _assess_claim_citations(store, pid, CLAIM, [cit["citation_id"]])
    assert rows[0]["status"] == "revalidation_required"
    assert "no_server_reverification_recorded" in rows[0]["reason"]


def test_51_genuine_chain_is_assessed(tmp_path):
    store, pid, doc = _store(tmp_path)
    cit = _genuine_citation(store, doc)
    rows = _assess_claim_citations(store, pid, CLAIM, [cit["citation_id"]])
    assert rows[0]["status"] in (
        "supported_candidate", "partially_supported",
        "contextual_only", "insufficient_evidence")


def test_51_hash_mismatch_blocks_admission(tmp_path):
    store, pid, doc = _store(tmp_path)
    cit = _genuine_citation(
        store, doc, excerpt_hash=hashlib.sha256(b"other").hexdigest())
    rows = _assess_claim_citations(store, pid, CLAIM, [cit["citation_id"]])
    assert rows[0]["status"] == "revalidation_required"
    assert "excerpt_hash_unverifiable" in rows[0]["reason"]


def test_51_restrictive_current_rights_block_admission(tmp_path):
    store, pid, doc = _store(tmp_path)
    cit = _genuine_citation(store, doc)
    store.add_rights_observation(doc["saved_document_id"],
                                 "In Copyright", "in_copyright",
                                 "reverify", "rights_changed")
    rows = _assess_claim_citations(store, pid, CLAIM, [cit["citation_id"]])
    assert rows[0]["status"] == "revalidation_required"
    assert "current_rights" in rows[0]["reason"]


def test_51_failed_reverification_ledger_blocks_admission(tmp_path):
    store, pid, doc = _store(tmp_path)
    cit = _genuine_citation(store, doc)
    store.add_verification_observation(
        cit["citation_id"], "rights_changed", {"checks": dict(_CHECKS)})
    rows = _assess_claim_citations(store, pid, CLAIM, [cit["citation_id"]])
    assert rows[0]["status"] in (
        "revalidation_required", "evidence_reference_only")
    assert rows[0]["status"] != "supported_candidate"


def test_51_user_entered_citation_stays_reference_only(tmp_path):
    store, pid, doc = _store(tmp_path)
    cit = store.save_citation(doc["saved_document_id"], {
        "page_id": "p1", "citation_key": "k",
        "original_excerpt": TEXT, "provenance": "user_entered",
        "quotation_verification_status": "user_entered_unverified",
        "page_mapping_status": "unknown"})
    rows = _assess_claim_citations(store, pid, CLAIM, [cit["citation_id"]])
    assert rows[0]["status"] == "evidence_reference_only"


# ------------------------------------------------------------------ 5.2

_REVIEW = {"basis": "distinct primary sources verified against "
                    "publisher records",
           "source": "reviewer:made-up-by-caller"}


def test_52_fabricated_review_dict_is_only_asserted():
    fact = {"library_id": "ndl", "record_id": "1",
            "document_id": "ndl:1", "independence_review": dict(_REVIEW)}
    assert independence_state(fact) == "user_asserted_independence"
    out = compare_facts([fact, dict(fact, record_id="2",
                                    document_id="ndl:2")])
    assert out["independently_confirmed_source_count"] == 0


def test_52_registered_review_confirms_only_its_document():
    rid = register_independence_review(
        basis=_REVIEW["basis"], reviewer="provenance-check",
        source="server_independence_review",
        library_id="ndl", record_id="1")
    fact = {"library_id": "ndl", "record_id": "1",
            "independence_review": {**_REVIEW, "review_id": rid}}
    assert independence_state(fact) == "independently_reviewed_independence"
    other = dict(fact, record_id="2")
    assert independence_state(other) == "user_asserted_independence"
    forged = dict(fact, independence_review={
        **_REVIEW, "review_id": "ivr_forged"})
    assert independence_state(forged) == "user_asserted_independence"


def test_52_registration_is_validated():
    with pytest.raises(ValueError):
        register_independence_review(
            basis="verified", reviewer="x",
            source="server_independence_review",
            library_id="ndl", record_id="1")
    with pytest.raises(ValueError):
        register_independence_review(
            basis=_REVIEW["basis"], reviewer="x",
            source="reviewer:untrusted",
            library_id="ndl", record_id="1")
    with pytest.raises(ValueError):
        register_independence_review(
            basis=_REVIEW["basis"], reviewer="x",
            source="server_independence_review")
    with pytest.raises(ValueError):
        register_independence_review(
            basis=_REVIEW["basis"], reviewer="",
            source="server_independence_review",
            library_id="ndl", record_id="1")


def test_52_imported_or_restored_facts_are_downgraded():
    rid = register_independence_review(
        basis=_REVIEW["basis"], reviewer="provenance-check",
        source="server_independence_review",
        library_id="ndl", record_id="9")
    fact = {"library_id": "ndl", "record_id": "9",
            "trust": "imported_unverified",
            "independence_review": {**_REVIEW, "review_id": rid}}
    assert independence_state(fact) == "user_asserted_independence"
    fact2 = dict(fact, trust="server_generated")
    assert independence_state(fact2) == "independently_reviewed_independence"


def test_52_dependence_pair_requires_both_sides_registered():
    from global_library_mcp.research import assess_source_dependence
    rid = register_independence_review(
        basis=_REVIEW["basis"], reviewer="provenance-check",
        source="server_independence_review", document_id="a")
    a = {"document_id": "a",
         "independence_review": {**_REVIEW, "review_id": rid}}
    b = {"document_id": "b", "independence_review": dict(_REVIEW)}
    assert assess_source_dependence(a, b)["state"] == \
        "user_asserted_independence"


# ------------------------------------------------------------------ 5.3

def _seed_many(store, pid, docs=30):
    for i in range(docs):
        d = store.save_document(pid, "ndl", f"R{100 + i}",
                                {"title": f"D{i}"})
        store.save_citation(d["saved_document_id"], {
            "page_id": "p1", "citation_key": f"k{i}",
            "quotation_verification_status": "verified",
            "page_mapping_status": "verified"})
    return store


def test_53_graph_budget_truncates_honestly(tmp_path):
    from global_library_mcp.evidence_graph import build_project_graph
    store, pid, _doc = _store(tmp_path)
    _seed_many(store, pid, docs=60)
    g = build_project_graph(store, pid, limit=10, max_build_nodes=100)
    assert g["build_truncated"] is True
    assert g["totals_exact"] is False
    assert g["total_nodes"] <= 100 + 4  # in-flight doc finishes its nodes
    full = build_project_graph(store, pid, limit=10)
    assert full["totals_exact"] is True
    assert full["total_nodes"] > g["total_nodes"]


def test_53_graph_scoped_build(tmp_path):
    from global_library_mcp.evidence_graph import build_project_graph
    store, pid, doc = _store(tmp_path)
    _seed_many(store, pid, docs=5)
    g = build_project_graph(
        store, pid, only_document_ids={doc["saved_document_id"]})
    doc_nodes = [n for n in g["nodes"] if n["type"] == "document"]
    assert len(doc_nodes) == 1
    assert g["scoped_to_documents"] == [doc["saved_document_id"]]


def test_53_graph_cancel_event(tmp_path):
    import threading

    from global_library_mcp.evidence_graph import build_project_graph
    store, pid, _doc = _store(tmp_path)
    _seed_many(store, pid, docs=10)
    ev = threading.Event()
    ev.set()
    g = build_project_graph(store, pid, cancel_event=ev)
    assert g["cancelled"] is True
    assert g["totals_exact"] is False


def test_53_bulk_rights_matches_single(tmp_path):
    store, pid, doc = _store(tmp_path)
    did = doc["saved_document_id"]
    store.add_rights_observation(did, "Public Domain", "public_domain",
                                 "live_fetch", "observed")
    store.add_rights_observation(did, "In Copyright", "in_copyright",
                                 "live_fetch", "observed")
    bulk = store.latest_rights_observations_bulk([did, "missing"])
    single = store.latest_rights_observation(did)
    assert bulk[did]["category"] == single["category"] == "in_copyright"
    assert bulk["missing"] is None


def test_53_bulk_lists_match_single_gets(tmp_path):
    store, pid, doc = _store(tmp_path)
    cit = _genuine_citation(store, doc)
    docs = store.list_documents(pid)
    assert docs[0]["saved_document_id"] == doc["saved_document_id"]
    assert docs[0]["identifiers"] == {}
    assert docs[0]["tags"] == []
    cits = store.list_citations(pid)
    assert cits[0]["citation_id"] == cit["citation_id"]
    assert cits[0]["observations"], "bulk list must attach observations"
    assert cits[0]["rights_at_save"]["category"] == "public_domain"
    lite = store.list_citations_lite(pid)
    assert lite[0]["citation_id"] == cit["citation_id"]


# ------------------------------------------------------------------ 5.4a

def test_54a_overview_endpoint_aggregates(tmp_path):
    import re
    import threading
    import urllib.request
    from http.cookiejar import CookieJar
    from http.server import ThreadingHTTPServer

    import global_library_mcp.web.server as server_mod
    from global_library_mcp.web.workspace_api import WorkspaceWebRuntime

    store = WorkspaceStore(str(tmp_path / "ws.db"))
    ws = WorkspaceWebRuntime(store)
    old_ws = server_mod.RUNTIME.ws
    server_mod.RUNTIME.ws = ws
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server_mod.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    jar = CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar))
    try:
        with opener.open(base + "/", timeout=30) as res:
            html = res.read().decode()
        csrf = re.search(
            r'name="glm-csrf" content="([^"]+)"', html).group(1)

        def call(method, path, body=None):
            import json as _json
            data = _json.dumps(body).encode() if body is not None else None
            headers = {}
            if method != "GET":
                headers["X-GLM-CSRF"] = csrf
            if data is not None:
                headers["Content-Type"] = "application/json"
            req = urllib.request.Request(
                base + path, data=data, method=method, headers=headers)
            with opener.open(req, timeout=60) as res:
                import json as _json2
                return res.status, _json2.loads(res.read().decode() or "{}")

        status, proj = call("POST", "/api/workspace/projects",
                            {"title": "overview-test"})
        assert status == 201
        pid = proj["project_id"]
        status, ov = call(
            "GET", f"/api/workspace/projects/{pid}/research/overview")
        assert status == 200
        assert set(ov) >= {"progress", "graph", "timeline",
                           "artefacts", "claims"}
        assert ov["progress"]["project_id"] == pid
        assert ov["graph"]["project_id"] == pid
    finally:
        httpd.shutdown()
        server_mod.RUNTIME.ws = old_ws


def test_54a_production_rate_limit_unchanged():
    import inspect

    from global_library_mcp.web import workspace_api
    src = inspect.getsource(workspace_api)
    assert "120" in src  # documented production limiter value stays
    js = (Path(__file__).resolve().parents[1] / "src" /
          "global_library_mcp" / "web" / "static" /
          "workspace.js").read_text(encoding="utf-8")
    assert "/overview" in js
    assert "fetchResearchOverview" in js


# ------------------------------------------------------------------ 5.4b

def test_54b_ia_search_dedupes_identifiers():
    import asyncio

    import global_library_mcp.adapters.internet_archive as ia_mod
    from global_library_mcp.adapters.internet_archive import (
        InternetArchiveAdapter)

    payload = {"response": {"docs": [
        {"identifier": "same", "title": "T"},
        {"identifier": "same", "title": "T"},
        {"identifier": "other", "title": "U"},
        {"identifier": "same", "title": "T"}]}}
    orig = ia_mod.get_json

    async def fake_get_json(client, url, params=None, attempts=1):
        return payload

    ia_mod.get_json = fake_get_json
    try:
        results = asyncio.run(
            InternetArchiveAdapter(None).search("q", limit=10))
    finally:
        ia_mod.get_json = orig
    assert [r.record_id for r in results] == ["same", "other"]


# ------------------------------------------------------------------ 5.4c

def test_54c_surface_subject_extraction():
    cases = [
        ("明治二十三年に東京で蒸気機関が導入された。", "concept:steam-engine"),
        ("1890年に横浜で発電所が建設された。", "発電所"),
        ("大正五年に大阪で電話が開通した。", "電話"),
        ("1900年に京都で市電が運行を開始した。", "市電"),
    ]
    for statement, want in cases:
        assert structure_claim(statement).subject == want, statement
    # nothing is invented for a statement without the pattern
    assert structure_claim("何かが起きた。").subject == ""


# ------------------------------------------------------------------ 5.4e/f/g

def test_54efg_invalidation_rights_and_downgrades(tmp_path):
    from global_library_mcp.evidence_graph import build_project_graph
    from global_library_mcp.research import (
        evidence_ref_status, register_admitted_evidence)
    from global_library_mcp.synthesis import generate_research_report
    from global_library_mcp.workspace.research_artefacts import (
        import_artefact, save_artefact)

    store, pid, doc = _store(tmp_path)
    cit = _genuine_citation(store, doc)
    save_artefact(store, pid, "claim_assessment", "c", {
        "claim": {"claim_id": "c1", "original_statement": "S."},
        "assessments": [{"claim_id": "c1", "status": "supported_candidate",
                         "library_id": "ndl", "record_id": "R1",
                         "citation_id": cit["citation_id"],
                         "page_id": "p1"}]})
    tok = register_admitted_evidence(
        library_id="ndl", record_id="R1", page_id="p1", text=TEXT,
        citation_id=cit["citation_id"], project_id=pid,
        document_identity_state="upstream_confirmed",
        page_identity_state="verified_mapping",
        admission_state="admitted", rights_state="public_domain")
    assert evidence_ref_status(tok, store)["state"] == "current"
    # (f) restrictive rights change: graph + report + ref status
    store.add_rights_observation(doc["saved_document_id"],
                                 "In Copyright", "in_copyright",
                                 "reverify", "rights_changed")
    g = build_project_graph(store, pid)
    cit_node = [n for n in g["nodes"] if n["type"] == "citation"][0]
    assert cit_node["excerpt_display"] == "forbidden"
    rep = generate_research_report(store, pid)
    assert rep["rights"][0]["rights_status"] == "in_copyright"
    assert evidence_ref_status(tok, store)["state"] == \
        "revalidation_required"
    # (e) citation deletion invalidates ref, graph and report
    store.delete_citation(cit["citation_id"])
    assert evidence_ref_status(tok, store)["state"] == "invalidated"
    rep2 = generate_research_report(store, pid)
    assert rep2["claim_states"][0]["state"] == "unresolved"
    g2 = build_project_graph(store, pid)
    assert not [e for e in g2["edges"]
                if e["type"] == "supports_candidate"]
    # (g) import + restore downgrades
    imp = import_artefact(store, pid, "research_question", "q",
                          {"question": {"text": "Q?"}})
    assert imp["trust"] == "imported_unverified"
    store.apply_restore_trust_downgrade()
    trusts = {r["artefact_id"]: r["trust"]
              for r in store.list_artefact_rows(pid)}
    assert trusts[imp["artefact_id"]] == "imported_unverified"
    assert all(t != "server_generated" for t in trusts.values())
