"""rc1 (§29): final research scenarios A-L over REAL HTTP with a
fixture upstream (only the upstream library is fixed; server,
service, adapters, workspace and agent are real).

Each scenario records its outcome class in its name/docstring:
discovery-only / original-unverified / insufficient-evidence /
partial / failure. Facts are never forced: H (false premise)
must find nothing, F/I (rights) must withhold excerpts, J caller
assertions stay user_asserted.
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
from global_library_mcp.research import independence_state
from global_library_mcp.web.workspace_api import WorkspaceWebRuntime
from global_library_mcp.workspace.store import WorkspaceStore

TEXT = ("hydroelectric power generation railway steam engine kant "
        "critique pure reason darwin species variation selection "
        "newspaper industry transport history technology society")

# rid -> (title, author, date, lang, rights, topics)
RECORDS = {
    "hydro1891": ("明治期の水力発電", "Tanaka", "1891", "ja",
                  "Public Domain", {"hydroelectric", "水力発電", "hydro"}),
    "rail1906": ("明治大正の鉄道技術と社会", "Sato", "1906", "ja",
                 "Public Domain", {"railway", "鉄道"}),
    "kant1781": ("Kritik der reinen Vernunft", "Kant, Immanuel", "1781",
                 "de", "Public Domain", {"kant", "カント"}),
    "kant1887": ("Critique of Pure Reason", "Kant, Immanuel", "1887",
                 "en", "Public Domain", {"kant", "カント"}),
    "kant1961": ("純粋理性批判", "Kant, Immanuel", "1961", "ja",
                 "item-specific; verify before use", {"kant", "カント"}),
    "darwin1859": ("On the Origin of Species", "Darwin, Charles", "1859",
                   "en", "Public Domain", {"darwin", "ダーウィン", "species"}),
    "darwin1872": ("On the Origin of Species (6th ed.)", "Darwin, Charles",
                   "1872", "en", "Public Domain",
                   {"darwin", "ダーウィン", "species"}),
    "steam1800": ("The Steam Engine", "Watt", "1800", "en",
                  "Public Domain", {"steam", "蒸気機関", "höyrykone"}),
    "steam1830": ("Die Dampfmaschine", "Mayer", "1830", "de",
                  "Public Domain", {"steam", "蒸気機関", "höyrykone"}),
    "steam1825": ("La machine à vapeur", "Dupont", "1825", "fr",
                  "Public Domain", {"steam", "蒸気機関", "höyrykone"}),
    "news1905": ("Railway and Industry News", "Daily Press", "1905", "en",
                 "In Copyright", {"newspaper", "新聞"}),
}


class _Adapter(LibraryAdapter):
    library_id = "fixture-lib"
    library_name = "Fixture Library"
    supports_in_document_search = True

    def __init__(self):
        pass

    async def search(self, query, limit=10):
        q = query.lower()
        out = []
        for rid, (title, author, date, lang, rights, topics) in RECORDS.items():
            if any(t in q for t in topics):
                out.append(SearchResult(
                    library_id=self.library_id, library_name=self.library_name,
                    record_id=rid, title=title, author=author, date=date,
                    language=lang,
                    landing_url=f"https://example.org/{rid}",
                    rights=Rights(statement=rights)))
        return out[:limit]

    async def get_document(self, record_id):
        title, author, date, lang, rights, _ = RECORDS[record_id]
        return {"library_id": self.library_id, "record_id": record_id,
                "title": title, "author": author, "date": date,
                "landing_url": f"https://example.org/{record_id}",
                "rights": {"statement": rights},
                "pages": [{"page_id": f"{record_id}@1"}]}

    async def search_in_document(self, record_id, query, limit=20):
        return {"matches": {"list": [{"id": f"{record_id}@1"}]}}

    async def get_page_text(self, page_id):
        rid = page_id.split("@")[0]
        return {"page_id": page_id, "record_id": rid,
                "library_id": self.library_id, "contents": TEXT,
                "verified_mapping": True,
                "image_url": "https://example.org/img.jpg",
                "rights": {"statement": RECORDS[rid][4]}}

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
    service.adapters = {"fixture-lib": _Adapter()}
    service.default_libraries = ["fixture-lib"]
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server_mod.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    jar = CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar))
    with opener.open(base + "/", timeout=30) as res:
        html = res.read().decode()
    csrf = re.search(r'name="glm-csrf" content="([^"]+)"', html).group(1)
    yield {"base": base, "opener": opener, "csrf": csrf, "store": store,
           "db_path": tmp_path / "w.db"}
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
            payload = res.read()
            try:
                return res.status, json.loads(payload.decode() or "{}")
            except (ValueError, UnicodeDecodeError):
                return res.status, {"_text": payload.decode("utf-8", "replace")}
    except urllib.error.HTTPError as exc:
        payload = exc.read()
        try:
            return exc.code, json.loads(payload.decode() or "{}")
        except (ValueError, UnicodeDecodeError):
            return exc.code, {"_text": payload.decode("utf-8", "replace")}


def _search(env, q):
    status, payload = _call(env, "GET", "/api/search?" + urllib.parse.urlencode(
        {"q": q, "libraries": "fixture-lib"}))
    assert status == 200, payload
    return payload


def _save_doc(env, q, record_id):
    payload = _search(env, q)
    token = next(r["save_token"] for r in payload["results"]
                 if r["record_id"] == record_id)
    status, project = _call(env, "POST", "/api/workspace/projects",
                            {"title": f"P-{record_id}"})
    assert status == 201
    status, doc = _call(env, "POST", "/api/workspace/documents",
                        {"project_id": project["project_id"],
                         "save_token": token})
    assert status == 201, doc
    return project, doc


# A: discovery-only (found, nothing saved/verified yet)
def test_scenario_a_hydro_discovery(env):
    payload = _search(env, "水力発電")
    assert [r["record_id"] for r in payload["results"]] == ["hydro1891"]
    assert payload["results"][0]["language"] == "ja"


# B: discovery-only, period check (Meiji/Taisho)
def test_scenario_b_railway_discovery(env):
    payload = _search(env, "鉄道")
    assert [r["record_id"] for r in payload["results"]] == ["rail1906"]
    assert 1868 <= int(payload["results"][0]["date"]) <= 1926


# C: partial - original + translations discovered and distinguished
def test_scenario_c_kant_editions(env):
    payload = _search(env, "kant")
    by_id = {r["record_id"]: r for r in payload["results"]}
    assert set(by_id) == {"kant1781", "kant1887", "kant1961"}
    assert by_id["kant1781"]["language"] == "de"
    assert by_id["kant1781"]["date"] == "1781"  # the original
    assert {by_id[r]["language"] for r in by_id} == {"de", "en", "ja"}


# D: partial - editions of the same work distinguished by date
def test_scenario_d_darwin_editions(env):
    payload = _search(env, "darwin species")
    dates = sorted(r["date"] for r in payload["results"])
    assert dates == ["1859", "1872"]


# E: discovery-only across en/de/fr
def test_scenario_e_steam_multilingual(env):
    payload = _search(env, "steam")
    assert {r["language"] for r in payload["results"]} == {"en", "de", "fr"}


# F+I: rights-restricted - discovered but excerpt never stored/sent
def test_scenario_f_i_newspaper_rights_restricted(env):
    project, doc = _save_doc(env, "newspaper", "news1905")
    status, page = _call(env, "GET", "/api/page?" + urllib.parse.urlencode(
        {"library": "fixture-lib", "id": "news1905@1"}))
    assert status == 200 and page["save_token"]
    status, cit = _call(env, "POST", "/api/workspace/citations",
                        {"project_id": project["project_id"],
                         "save_token": page["save_token"],
                         "saved_document_id": doc["saved_document_id"],
                         "excerpt": "railway steam engine"})
    assert status == 201, cit
    assert cit["original_excerpt"] is None and cit["excerpt_stored"] is False
    status, exported = _call(env, "GET", "/api/workspace/export/project?" +
                             urllib.parse.urlencode(
                                 {"project_id": project["project_id"],
                                  "format": "json"}))
    assert "railway steam engine" not in json.dumps(exported)


# G: the same topic reachable from ja/en/de/fr/fi queries
@pytest.mark.parametrize("q", ["蒸気機関", "steam", "Dampfmaschine steam",
                               "vapeur steam", "höyrykone"])
def test_scenario_g_multilingual_queries(env, q):
    payload = _search(env, q)
    assert payload["results"], q


# H: false premise - anachronistic query finds nothing, honestly
def test_scenario_h_false_premise_no_results(env):
    payload = _search(env, "明治時代のテレビ放送 television broadcast meiji")
    assert payload["results"] == []


# J: shared-source / caller-asserted independence stays user_asserted
def test_scenario_j_independence_not_self_certified():
    fact = {"document_id": "fixture-lib:news1905",
            "independence_review": {"basis": "looks independent to me",
                                    "reviewer": "caller",
                                    "source": "caller"}}
    assert independence_state(fact) == "user_asserted_independence"
    reprint = {"document_id": "fixture-lib:steam1825",
               "independence_review": {"basis": "reprint of steam1800",
                                       "reviewer": "caller",
                                       "source": "caller"}}
    assert independence_state(reprint) == "user_asserted_independence"


# K: project migration - export, import, restart, reverify
def test_scenario_k_project_migration(env):
    project, doc = _save_doc(env, "hydroelectric", "hydro1891")
    status, page = _call(env, "GET", "/api/page?" + urllib.parse.urlencode(
        {"library": "fixture-lib", "id": "hydro1891@1"}))
    status, cit = _call(env, "POST", "/api/workspace/citations",
                        {"project_id": project["project_id"],
                         "save_token": page["save_token"],
                         "saved_document_id": doc["saved_document_id"],
                         "excerpt": "hydroelectric power generation"})
    assert status == 201 and cit["original_excerpt"]
    status, exported = _call(env, "GET", "/api/workspace/export/project?" +
                             urllib.parse.urlencode(
                                 {"project_id": project["project_id"],
                                  "format": "json"}))
    assert status == 200
    status, imported = _call(env, "POST", "/api/workspace/import", exported)
    assert status == 201, imported
    new_pid = imported["project"]["project_id"]
    new_cits = env["store"].list_citations(new_pid)
    assert new_cits and new_cits[0]["citation_key"] == cit["citation_key"]
    # restart on the same file keeps the imported project
    reopened = WorkspaceStore(env["db_path"])
    try:
        assert reopened.get_project(new_pid) is not None
        assert reopened.list_citations(new_pid)
    finally:
        reopened.close()
    # reverify the imported citation: trust is downgraded, not faked
    status, obs = _call(env, "POST",
                        f"/api/workspace/citations/{new_cits[0]['citation_id']}/reverify",
                        {})
    assert status == 200 and obs["status"] in (
        "partial_verification", "unchanged", "revalidation_required",
        "rights_changed"), obs


# L: research agent - question -> plan -> run -> organise -> report;
# conclusion stays insufficient_evidence (no forced certainty)
def test_scenario_l_research_agent(env):
    status, project = _call(env, "POST", "/api/workspace/projects",
                            {"title": "scenario-l"})
    assert status == 201
    pid = project["project_id"]
    base = f"/api/workspace/projects/{pid}/research/plans"
    body = {"research_question": "Darwin evolution", "mode": "standard",
            "approval_state": "approved", "subquestions": ["darwin species"],
            "target_libraries": ["fixture-lib"],
            "hypotheses": ["Darwin published on evolution in 1859"]}
    status, created = _call(env, "POST", base, body)
    assert status == 201, created
    plan_id = created["plan"]["plan_id"]
    status, ran = _call(env, "POST", f"{base}/{plan_id}/execute", {})
    assert status == 200, ran
    assert ran["plan"]["execution_state"] in ("completed", "stopped")
    status, report = _call(env, "GET", f"{base}/{plan_id}/report")
    assert status == 200, report
    assert report["discovered_documents"]
    assert report["conclusion"].startswith("insufficient_evidence")
