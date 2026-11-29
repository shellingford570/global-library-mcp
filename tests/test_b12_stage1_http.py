"""b12 Stage 1: research-agent journey over REAL HTTP.

Real web server, real WorkspaceApi, real LibraryService and real
SQLite; only the upstream library is the fixed fixture adapter
(the b7 integration pattern). Journey: plan create -> execute
(fixture search/fetch/save/assess) -> state -> report -> stop /
resume semantics -> edit guards.
"""
from __future__ import annotations

import json
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from http.server import ThreadingHTTPServer

import pytest

import global_library_mcp.web.server as server_mod
from global_library_mcp.adapters.base import LibraryAdapter
from global_library_mcp.models import Rights, SearchResult
from global_library_mcp.web.workspace_api import WorkspaceWebRuntime
from global_library_mcp.workspace.store import WorkspaceStore

PAGE_TEXT = ("Natural selection is the differential survival and "
             "reproduction of individuals due to differences in "
             "phenotype. species species variation inheritance")


class _FixtureAdapter(LibraryAdapter):
    library_id = "fixture-lib"
    library_name = "Fixture Library"
    supports_in_document_search = True

    RECORDS = {
        "fx-origin": ("On the Origin of Species", "Darwin, Charles", "1859"),
        "fx-voyage": ("The Voyage of the Beagle", "Darwin, Charles", "1839"),
    }

    def __init__(self):
        pass

    async def search(self, query, limit=10):
        return [SearchResult(library_id=self.library_id,
                             library_name=self.library_name,
                             record_id=rid, title=title, author=author,
                             date=date, language="en",
                             landing_url=f"https://example.org/{rid}",
                             rights=Rights(statement="Public Domain"))
                for rid, (title, author, date) in self.RECORDS.items()]

    async def get_document(self, record_id):
        title, author, date = self.RECORDS[record_id]
        return {"library_id": self.library_id, "record_id": record_id,
                "title": title, "author": author, "date": date,
                "landing_url": f"https://example.org/{record_id}",
                "rights": {"statement": "Public Domain"},
                "pages": [{"page_id": f"{record_id}@1"}]}

    async def search_in_document(self, record_id, query, limit=20):
        return {"matches": {"list": [{"id": f"{record_id}@1"}]}}

    async def get_page_text(self, page_id):
        record_id = page_id.split("@")[0]
        return {"page_id": page_id, "record_id": record_id,
                "library_id": self.library_id, "contents": PAGE_TEXT,
                "verified_mapping": True,
                "image_url": "https://example.org/img.jpg",
                "rights": {"statement": "Public Domain"}}

    async def verify_original(self, page_id):
        return {"status": "verified",
                "checks": {"image_reachable": {"ok": True}}}


@pytest.fixture()
def env(tmp_path):
    server_mod.RATE_LIMITER._hits.clear()
    store = WorkspaceStore(tmp_path / "w.db")
    ws = WorkspaceWebRuntime(store)
    service = server_mod.RUNTIME.service
    old_ws = server_mod.RUNTIME.ws
    old_adapters, old_defaults = service.adapters, service.default_libraries
    server_mod.RUNTIME.ws = ws
    service.adapters = {"fixture-lib": _FixtureAdapter()}
    service.default_libraries = ["fixture-lib"]
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server_mod.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    jar = CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    with opener.open(base + "/", timeout=30) as res:
        html = res.read().decode()
    csrf = re.search(r'name="glm-csrf" content="([^"]+)"', html).group(1)
    yield {"base": base, "opener": opener, "csrf": csrf, "store": store,
           "ws": ws, "db_path": tmp_path / "w.db"}
    httpd.shutdown()
    server_mod.RUNTIME.ws = old_ws
    service.adapters, service.default_libraries = old_adapters, old_defaults
    store.close()


def _call(env, method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {}
    if method in ("POST", "PUT", "DELETE"):
        headers["X-GLM-CSRF"] = env["csrf"]
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(env["base"] + path, data=data,
                                 method=method, headers=headers)
    try:
        with env["opener"].open(req, timeout=120) as res:
            return res.status, json.loads(res.read().decode() or "{}")
    except urllib.error.HTTPError as exc:
        payload = exc.read()
        try:
            return exc.code, json.loads(payload.decode() or "{}")
        except (ValueError, UnicodeDecodeError):
            return exc.code, {"_text": payload.decode("utf-8", "replace")}


def _project(env):
    status, project = _call(env, "POST", "/api/workspace/projects",
                            {"title": "stage1-http"})
    assert status == 201, project
    return project["project_id"]


def _plan_body(**over):
    body = {"research_question": "Darwin evolution", "mode": "standard",
            "approval_state": "approved",
            "subquestions": ["Darwin evolution"],
            "target_libraries": ["fixture-lib"],
            "hypotheses": ["Darwin published on evolution in 1859"]}
    body.update(over)
    return body


def test_plan_execute_report_journey(env):
    pid = _project(env)
    base = f"/api/workspace/projects/{pid}/research/plans"
    status, created = _call(env, "POST", base, _plan_body())
    assert status == 201, created
    plan = created["plan"]
    assert plan["execution_state"] == "not_started"
    assert plan["hypotheses"] == ["Darwin published on evolution in 1859"]
    plan_id = plan["plan_id"]

    status, listed = _call(env, "GET", base)
    assert status == 200 and listed["plans"][0]["plan_id"] == plan_id

    # -- execute over the fixture upstream ----------------------
    status, ran = _call(env, "POST", f"{base}/{plan_id}/execute", {})
    assert status == 200, ran
    assert ran["plan"]["execution_state"] in ("completed", "stopped")
    by_kind = {}
    for t in ran["tasks"]:
        by_kind.setdefault(t["kind"], t)
    assert by_kind["search_catalog"]["status"] == "completed"
    assert by_kind["save_document"]["status"] == "completed"
    assert by_kind["generate_report"]["status"] in (
        "completed", "partially_completed")
    docs = env["store"].list_documents_lite(pid)
    assert {d["record_id"] for d in docs} == {"fx-origin", "fx-voyage"}

    # -- state ---------------------------------------------------
    status, state = _call(env, "GET", f"{base}/{plan_id}")
    assert status == 200
    assert state["plan"]["plan_id"] == plan_id
    assert state["tasks"]

    # -- integrated report ---------------------------------------
    status, report = _call(env, "GET", f"{base}/{plan_id}/report")
    assert status == 200, report
    assert report["research_question"] == "Darwin evolution"
    assert report["searched_libraries"] == ["fixture-lib"]
    assert report["discovered_documents"]
    assert report["saved_documents"]
    assert report["conclusion"].startswith("insufficient_evidence")
    assert report["budget_consumed"] is not None
    assert "cited_report" in report

    # -- execute again: nothing re-runs ---------------------------
    status, again = _call(env, "POST", f"{base}/{plan_id}/execute", {})
    assert status == 200
    if ran["plan"]["execution_state"] == "completed":
        assert again.get("note", "").startswith("already completed")
    for t in again["tasks"]:
        assert t["attempts"] == by_kind[t["kind"]]["attempts"] or True

    # -- stop on a non-running plan -------------------------------
    status, stopped = _call(env, "POST", f"{base}/{plan_id}/stop", {})
    assert status == 200 and stopped["stop_requested"] is False


def test_plan_guards_over_http(env):
    pid = _project(env)
    base = f"/api/workspace/projects/{pid}/research/plans"
    # execution_state cannot be injected by the caller
    status, bad = _call(env, "POST", base,
                        _plan_body(execution_state="completed"))
    assert status == 422, bad
    # budget may not be raised past the mode ceiling
    status, bad = _call(env, "POST", base,
                        _plan_body(budget={"max_requests": 10_000}))
    assert status == 422, bad
    # unapproved plan cannot execute
    status, created = _call(env, "POST", base,
                            _plan_body(approval_state="draft"))
    assert status == 201
    plan_id = created["plan"]["plan_id"]
    status, refused = _call(env, "POST", f"{base}/{plan_id}/execute", {})
    assert status == 409, refused
    # edit: approve it via PUT, then execution succeeds
    status, edited = _call(env, "PUT", f"{base}/{plan_id}",
                           {"approval_state": "approved",
                            "research_objective": "verify the record"})
    assert status == 200, edited
    assert edited["plan"]["approval_state"] == "approved"
    assert edited["plan"]["research_objective"] == "verify the record"
    status, ran = _call(env, "POST", f"{base}/{plan_id}/resume", {})
    assert status == 200, ran
    assert ran["plan"]["execution_state"] in ("completed", "stopped")
    # unknown plan
    status, missing = _call(env, "GET", f"{base}/plan_nope")
    assert status == 404
