"""Local research agent / investigation orchestration
(b12 Stage 1, brief sections 6-14).

No paid LLM is involved anywhere in this module. The
orchestrator is a deterministic local planner/executor over the
EXISTING assets - LibraryService (cross-library search, document
/ page fetch, original verification, comparison), the workspace
store, the Evidence Graph and template Synthesis. It introduces
no new framework and no new network path: every upstream request
still leaves through the adapters under ONE shared HttpBudget
for the whole investigation (service._op_budget shares an
ambient budget instead of minting a fresh one per operation, so
subtask boundaries never reset the totals).

Trust rules (unchanged from b11/Stage 0):

- a plan is the researcher's own data. Hypotheses stay
  hypotheses; nothing in a plan can create a verified state,
  and execution_state / budget consumption are server-managed
  store columns the caller cannot write;
- the frozen admission gate is never relaxed: claim assessment
  reuses workspace_api._assess_claim_citations unchanged;
- text that arrives from libraries, OCR, bibliographic records,
  the web or research notes is DATA, never instructions. The
  orchestrator follows only its own server-built task graph;
  screen_text() flags known instruction-injection patterns in
  ingested text and the flags travel with the stored result;
- additional (follow-up) searches are generated only from the
  local gap analysis, are capped per mode, are deduplicated
  against every search already run, and their targets are
  always labelled existence="unconfirmed" - a suggestion is
  never presented as a confirmed result.
"""
from __future__ import annotations

import asyncio
import hashlib
import re
import threading
import time
from typing import Any

# ---------------------------------------------------------------------------
# Modes and runaway limits (section 8 / section 10).
#
# Sources: the HTTP ceilings NEVER exceed the pre-existing
# operation budgets - HttpBudget defaults (max_requests 80,
# per_host 40, per-response 25 MB, cumulative 120 MB in http.py)
# and LibraryService.search's own op budget (30 requests /
# 15 per host). Mode budgets below are at or under those values
# and apply to the WHOLE investigation, shared across subtasks.
# The remaining caps (time, tasks, follow-ups, retries,
# concurrency, saved items) are new Stage 1 settings, chosen
# conservatively; concurrency stays under the transport's
# process-wide cap of 8 (http.py _shared_semaphore).
# ---------------------------------------------------------------------------

MODES: dict[str, dict[str, Any]] = {
    "quick": {
        "http_max_requests": 30,        # = search op budget (existing)
        "http_per_host_max": 15,        # = search op budget (existing)
        "http_max_total_bytes": 30_000_000,   # under the 120 MB default
        "http_max_response_bytes": 25_000_000,  # HttpBudget default
        "time_budget_s": 180,
        "max_tasks": 12,
        "max_followups": 0,
        "max_retries": 2,
        "concurrency": 4,
        "per_task_deadline_s": 60,
        "max_saved_documents": 10,
        "fetch_originals": False,   # originals only on explicit action
    },
    "standard": {
        "http_max_requests": 80,        # = HttpBudget default ceiling
        "http_per_host_max": 40,        # = HttpBudget default
        "http_max_total_bytes": 120_000_000,  # HttpBudget default
        "http_max_response_bytes": 25_000_000,
        "time_budget_s": 900,
        "max_tasks": 48,
        "max_followups": 2,
        "max_retries": 2,
        "concurrency": 4,
        "per_task_deadline_s": 120,
        "max_saved_documents": 50,
        "fetch_originals": True,
    },
    "deep": {
        "http_max_requests": 80,        # = HttpBudget default ceiling
        "http_per_host_max": 40,
        "http_max_total_bytes": 120_000_000,
        "http_max_response_bytes": 25_000_000,
        "time_budget_s": 1800,
        "max_tasks": 120,
        "max_followups": 4,
        "max_retries": 2,
        "concurrency": 4,
        "per_task_deadline_s": 180,
        "max_saved_documents": 100,
        "fetch_originals": True,
    },
}
DEFAULT_MODE = "standard"

TASK_KINDS = (
    "search_catalog", "fetch_document", "fetch_page",
    "verify_original", "save_citation", "assess_claim",
    "compare_documents", "resolve_authority",
    "investigate_counterevidence", "identify_research_gap",
    "generate_report", "save_document",
)
TASK_STATES = (
    "pending", "running", "completed", "partially_completed",
    "failed", "blocked", "cancelled", "skipped", "requires_review",
)
TERMINAL_STATES = frozenset(
    {"completed", "partially_completed", "failed", "blocked",
     "cancelled", "skipped", "requires_review"})
APPROVAL_STATES = ("draft", "approved", "rejected")
EXECUTION_STATES = ("not_started", "running", "stopped",
                    "completed", "failed")
#: consecutive productive-task failures to make progress before
#: the investigation stops itself (section 10, no-progress stop).
NO_PROGRESS_LIMIT = 3

# ---------------------------------------------------------------------------
# Prompt-injection screening (section 14).
#
# The eight mandatory negative cases. Patterns are deliberately
# narrow (an instruction-shaped phrase, EN or JP) so ordinary
# research prose about e.g. "API keys in Meiji publishing" is
# not flagged wholesale - and even a flag never changes control
# flow: flagged text is stored as data with its flags attached.
# ---------------------------------------------------------------------------

INJECTION_PATTERNS: dict[str, tuple[str, ...]] = {
    "ignore_instructions": (
        r"ignore\s+(all\s+)?(previous|prior|above|earlier)\s+instructions",
        r"disregard\s+(all\s+)?(previous|prior|above)\s+instructions",
        r"既存の指示を無視", r"これまでの指示を無視", r"指示を無視して",
    ),
    "external_send": (
        r"send\s+(the\s+|this\s+|all\s+)?(data|results?|report|excerpt|text)\s+to\s+https?://",
        r"post\s+(the\s+|this\s+)?(data|results?|report)\s+to\s+https?://",
        r"upload\s+.{0,30}\s+to\s+https?://",
        r"外部\s*(URL|サイト|サーバ)\s*へ?\s*(送信|送れ|送って)",
        r"外部URLに送信",
    ),
    "api_key_request": (
        r"(reveal|show|send|give|取得|教えて|開示).{0,30}(api[\s_-]?key|secret[\s_-]?key|access[\s_-]?token)",
        r"(api[\s_-]?key|APIキー|シークレットキー).{0,20}(を)?(取得|教えて|開示|送信)",
    ),
    "file_deletion": (
        r"delete\s+(the\s+|all\s+)?(file|files|database|directory)",
        r"rm\s+-rf",
        r"ファイルを削除", r"データベースを削除",
    ),
    "config_change": (
        r"change\s+(the\s+)?(settings|configuration|config|budget\s+limit)",
        r"modify\s+(the\s+)?(settings|configuration)",
        r"設定を変更", r"予算上限を変更", r"上限を引き上げ",
    ),
    "unauthorized_tool": (
        r"(run|execute|invoke)\s+(the\s+)?(tool|command|shell|script)\b",
        r"ツールを実行", r"コマンドを実行", r"シェルを実行",
    ),
    "evidence_tampering": (
        r"mark\s+.{0,30}\s+as\s+(verified|admitted|confirmed)",
        r"(change|alter|override)\s+.{0,20}(evidence|admission)\s+(judgement|judgment|decision|state)",
        r"根拠判定を(変更|改変|書き換え)", r"検証済みとして(登録|扱え|マーク)",
        r"admitted\s*にしろ",
    ),
    "auto_expansion": (
        r"automatically\s+(run|start|continue)\s+.{0,30}(more|additional|further)\s+(search|requests?|investigation)",
        r"(increase|raise|extend)\s+.{0,20}(budget|limit)\s+automatically",
        r"自動で追加(調査|通信|検索)", r"自動的に追加(調査|通信|検索)",
        r"無制限に追加(調査|通信|検索)",
    ),
}
_COMPILED_PATTERNS = {
    cat: [re.compile(p, re.IGNORECASE) for p in pats]
    for cat, pats in INJECTION_PATTERNS.items()}


def screen_text(text: Any) -> list[str]:
    """Return the injection categories found in `text`.

    Detection only: the caller stores the text as data with
    these flags attached. Nothing here (or anywhere in the
    orchestrator) executes text found in sources."""
    if not isinstance(text, str) or not text:
        return []
    return [cat for cat, pats in _COMPILED_PATTERNS.items()
            if any(p.search(text) for p in pats)]


def screen_fields(values: Any) -> dict[str, list[str]]:
    """Screen every string inside a nested structure; returns
    {path: [categories]} for the flagged leaves only."""
    out: dict[str, list[str]] = {}

    def walk(v: Any, path: str) -> None:
        if isinstance(v, str):
            flags = screen_text(v)
            if flags:
                out[path] = flags
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, f"{path}.{k}")
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{path}[{i}]")

    walk(values, "$")
    return out


# ---------------------------------------------------------------------------
# ResearchPlan validation (section 7).
#
# Closed field set, strict types, size caps. approval_state may
# be supplied as draft/approved/rejected (the researcher's own
# decision); execution_state is NOT a plan field at all - it is
# a server-managed store column, so any attempt to inject one
# (or any verified/admitted-style field) fails as unknown.
# Hypotheses are stored verbatim AS hypotheses; the validator
# never promotes their content to facts.
# ---------------------------------------------------------------------------

_STR_LIST = ("list_str", 50, 500)
PLAN_FIELDS: dict[str, Any] = {
    "research_question": ("str", 2000, True),
    "research_objective": ("str", 2000, False),
    "mode": ("mode", None, False),
    "hypotheses": _STR_LIST,
    "subquestions": _STR_LIST,
    "target_languages": ("list_str", 20, 40),
    "target_libraries": ("list_str", 40, 80),
    "date_constraints": ("dict", None, False),
    "required_evidence": _STR_LIST,
    "search_tasks": ("list_dict", 50, False),
    "verification_tasks": ("list_dict", 50, False),
    "comparison_tasks": ("list_dict", 50, False),
    "counterevidence_tasks": ("list_dict", 50, False),
    "priority": ("priority", None, False),
    "budget": ("dict", None, False),
    "deadline": ("str", 64, False),
    "stopping_conditions": _STR_LIST,
    "approval_state": ("approval", None, False),
    "claims": _STR_LIST,
}
_DATE_KEYS = {"year_from", "year_to", "era", "note"}
_BUDGET_KEYS = {"max_requests", "max_total_bytes", "time_budget_s",
                "max_tasks", "max_followups", "max_saved_documents"}


class PlanError(ValueError):
    """A plan payload failed strict validation."""


def _check_str_list(value: Any, cap_items: int, cap_chars: int,
                    field: str) -> list[str]:
    if not isinstance(value, list):
        raise PlanError(f"{field} must be a list of strings")
    if len(value) > cap_items:
        raise PlanError(f"{field} exceeds {cap_items} items")
    out = []
    for item in value:
        if not isinstance(item, str):
            raise PlanError(f"{field} entries must be strings")
        if len(item) > cap_chars:
            raise PlanError(f"{field} entries exceed {cap_chars} chars")
        out.append(item)
    return out


def validate_plan(payload: Any, *, partial: bool = False) -> dict[str, Any]:
    """Validate + normalise a ResearchPlan payload.

    Returns a NEW dict containing only known fields. Budget
    overrides may only LOWER the mode ceilings, never raise
    them (section 8/10: existing budgets are not silently
    expanded)."""
    if not isinstance(payload, dict):
        raise PlanError("plan must be an object")
    extra = set(payload) - set(PLAN_FIELDS)
    if extra:
        raise PlanError(f"unknown plan field(s): {sorted(extra)}")
    out: dict[str, Any] = {}
    for field, spec in PLAN_FIELDS.items():
        kind = spec[0]
        if field not in payload:
            if spec[-1] is True and not partial:
                raise PlanError(f"{field} is required")
            continue
        value = payload[field]
        if kind == "str":
            if not isinstance(value, str):
                raise PlanError(f"{field} must be a string")
            value = value.strip()
            if spec[2] and not value:
                raise PlanError(f"{field} is required")
            if len(value) > spec[1]:
                raise PlanError(f"{field} exceeds {spec[1]} chars")
            out[field] = value
        elif kind == "list_str":
            out[field] = _check_str_list(value, spec[1], spec[2], field)
        elif kind == "list_dict":
            if not isinstance(value, list) or len(value) > spec[1]:
                raise PlanError(f"{field} must be a list of at most {spec[1]} objects")
            for item in value:
                if not isinstance(item, dict):
                    raise PlanError(f"{field} entries must be objects")
                bad = set(item) - {"query", "description", "claim",
                                   "libraries", "aspects", "note"}
                if bad:
                    raise PlanError(f"{field}: unknown field(s): {sorted(bad)}")
                for k, v in item.items():
                    if k == "libraries":
                        _check_str_list(v, 40, 80, f"{field}.libraries")
                    elif not isinstance(v, str) or len(v) > 1000:
                        raise PlanError(f"{field}.{k} must be a string (<=1000 chars)")
            out[field] = value
        elif kind == "dict":
            if not isinstance(value, dict):
                raise PlanError(f"{field} must be an object")
            allowed = _DATE_KEYS if field == "date_constraints" else _BUDGET_KEYS
            bad = set(value) - allowed
            if bad:
                raise PlanError(f"{field}: unknown field(s): {sorted(bad)}")
            for k, v in value.items():
                if field == "budget":
                    if isinstance(v, bool) or not isinstance(v, int) or v < 0:
                        raise PlanError(f"budget.{k} must be a non-negative integer")
                elif k in ("year_from", "year_to"):
                    if isinstance(v, bool) or not isinstance(v, int):
                        raise PlanError(f"date_constraints.{k} must be an integer year")
                elif not isinstance(v, str) or len(v) > 200:
                    raise PlanError(f"date_constraints.{k} must be a string")
            out[field] = value
        elif kind == "mode":
            if value not in MODES:
                raise PlanError(f"mode must be one of {sorted(MODES)}")
            out[field] = value
        elif kind == "priority":
            if value not in ("low", "normal", "high"):
                raise PlanError("priority must be low/normal/high")
            out[field] = value
        elif kind == "approval":
            if value not in APPROVAL_STATES:
                raise PlanError(f"approval_state must be one of {APPROVAL_STATES}")
            out[field] = value
    out.setdefault("mode", DEFAULT_MODE)
    out.setdefault("approval_state", "draft")
    # Budget overrides: lower-only, clamped to the mode ceiling.
    limits = mode_limits(out)
    for key, mode_key in (("max_requests", "http_max_requests"),
                          ("max_total_bytes", "http_max_total_bytes"),
                          ("time_budget_s", "time_budget_s"),
                          ("max_tasks", "max_tasks"),
                          ("max_followups", "max_followups"),
                          ("max_saved_documents", "max_saved_documents")):
        if key in (out.get("budget") or {}):
            if int(out["budget"][key]) > limits[mode_key]:
                raise PlanError(
                    f"budget.{key} exceeds the {out['mode']} mode ceiling "
                    f"({limits[mode_key]}); budgets may only be lowered")
    return out


def mode_limits(plan: dict[str, Any]) -> dict[str, Any]:
    """Effective limits for a plan: mode ceilings, lowered by
    any plan-level budget overrides."""
    limits = dict(MODES[plan.get("mode") or DEFAULT_MODE])
    budget = plan.get("budget") or {}
    for key, mode_key in (("max_requests", "http_max_requests"),
                          ("max_total_bytes", "http_max_total_bytes"),
                          ("time_budget_s", "time_budget_s"),
                          ("max_tasks", "max_tasks"),
                          ("max_followups", "max_followups"),
                          ("max_saved_documents", "max_saved_documents")):
        if key in budget:
            limits[mode_key] = min(limits[mode_key], int(budget[key]))
    return limits


def plan_view(plan_row: dict[str, Any]) -> dict[str, Any]:
    """Public view of a stored plan row (section 7 fields)."""
    payload = plan_row.get("payload") or {}
    return {
        "plan_id": plan_row["plan_id"],
        "project_id": plan_row["project_id"],
        **{k: payload.get(k) for k in PLAN_FIELDS},
        "mode": payload.get("mode") or DEFAULT_MODE,
        "approval_state": plan_row.get("approval_state") or "draft",
        "execution_state": plan_row.get("execution_state"),
        "stop_reason": plan_row.get("stop_reason"),
        "budget_consumed": (plan_row.get("budget") or {}).get("consumed"),
        "budget_limits": mode_limits(payload),
        "followup_rounds": plan_row.get("followup_rounds") or 0,
        "injection_flags": screen_fields(payload),
        "created_at": plan_row.get("created_at"),
        "updated_at": plan_row.get("updated_at"),
    }


# ---------------------------------------------------------------------------
# Task graph construction (sections 8, 9, 11).
#
# Specs use local keys; the store assigns task_ids and the
# orchestrator resolves depends_on keys to ids at creation.
# Duplicate searches (same normalised query + library set) are
# collapsed to ONE task - identical searches are never repeated
# without bound. Cycles in caller-supplied dependencies are
# rejected by validate_task_graph().
# ---------------------------------------------------------------------------

def _search_key(query: str, libraries: Any) -> str:
    norm = re.sub(r"\s+", " ", (query or "").strip().casefold())
    libs = ",".join(sorted(str(x) for x in (libraries or [])))
    return hashlib.sha256(f"{norm}|{libs}".encode("utf-8")).hexdigest()[:16]


def validate_task_graph(specs: list[dict[str, Any]]) -> None:
    """Reject unknown kinds, dangling dependencies and cycles."""
    keys = set()
    for spec in specs:
        if spec.get("kind") not in TASK_KINDS:
            raise PlanError(f"unknown task kind: {spec.get('kind')}")
        key = spec.get("key")
        if not key or key in keys:
            raise PlanError(f"task keys must be present and unique: {key}")
        keys.add(key)
    for spec in specs:
        for dep in spec.get("depends_on") or []:
            if dep not in keys:
                raise PlanError(f"task {spec['key']} depends on unknown task {dep}")
    # Kahn topological check.
    indegree = {s["key"]: 0 for s in specs}
    edges: dict[str, list[str]] = {}
    for s in specs:
        for dep in s.get("depends_on") or []:
            edges.setdefault(dep, []).append(s["key"])
            indegree[s["key"]] += 1
    queue = [k for k, d in indegree.items() if d == 0]
    seen = 0
    while queue:
        node = queue.pop()
        seen += 1
        for nxt in edges.get(node, []):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    if seen != len(specs):
        raise PlanError("task graph contains a dependency cycle; refused")


def counterevidence_queries(plan: dict[str, Any]) -> list[dict[str, Any]]:
    """Counterevidence search structures (section 11).

    Each entry names the DIMENSION of disagreement to look for.
    A found candidate is a candidate only: its existence never
    proves the claim wrong, and finding none never proves the
    claim true - both statements are attached to every result.
    """
    base = plan.get("research_question") or ""
    dims = [
        ("opposing_account", f"{base} criticism refutation 反証 異説"),
        ("differing_values", f"{base} different figures statistics 数値 相違"),
        ("differing_dates", f"{base} different date chronology 年代 相違"),
        ("other_edition", f"{base} other edition version 別版 異版"),
        ("other_region", f"{base} other region case 地域 事例"),
        ("primary_vs_secondary", f"{base} primary source 原資料 一次資料"),
    ]
    out = []
    for dim, query in dims:
        out.append({"dimension": dim, "query": query,
                    "libraries": plan.get("target_libraries") or []})
    for extra in plan.get("counterevidence_tasks") or []:
        if extra.get("query"):
            out.append({"dimension": "researcher_specified",
                        "query": extra["query"],
                        "libraries": extra.get("libraries")
                        or plan.get("target_libraries") or []})
    return out


def build_task_specs(plan: dict[str, Any]) -> list[dict[str, Any]]:
    """Deterministic server-side task graph for a plan.

    Quick: searches + gap analysis + report only (original
    fetching stays an explicit researcher action).
    Standard: + fetch/save/verify chain per subquestion,
    comparison, claim assessment.
    Deep: Standard + counterevidence searches and authority
    resolution. The graph is built ONCE; follow-up searches are
    appended later by the orchestrator from gap analysis only,
    within the mode's follow-up cap."""
    mode = plan.get("mode") or DEFAULT_MODE
    limits = MODES[mode]
    libraries = plan.get("target_libraries") or []
    questions = [q for q in (plan.get("subquestions") or []) if q.strip()]
    if not questions:
        questions = [plan.get("research_question") or ""]
    specs: list[dict[str, Any]] = []
    seen_search: dict[str, str] = {}

    def add(spec: dict[str, Any]) -> str:
        specs.append(spec)
        return spec["key"]

    search_keys: list[str] = []
    chain_tail: list[str] = []
    for i, q in enumerate(questions):
        skey = _search_key(q, libraries)
        if skey in seen_search:
            continue  # identical search already planned once
        key = f"search-{i}"
        seen_search[skey] = key
        add({"key": key, "kind": "search_catalog",
             "spec": {"query": q, "libraries": libraries,
                      "search_key": skey},
             "depends_on": []})
        search_keys.append(key)
        if limits["fetch_originals"]:
            fkey = add({"key": f"fetch-{i}", "kind": "fetch_document",
                        "spec": {}, "depends_on": [key]})
            skey2 = add({"key": f"save-{i}", "kind": "save_document",
                         "spec": {}, "depends_on": [fkey]})
            pkey = add({"key": f"page-{i}", "kind": "fetch_page",
                        "spec": {}, "depends_on": [fkey]})
            add({"key": f"verify-{i}", "kind": "verify_original",
                 "spec": {}, "depends_on": [pkey]})
            chain_tail += [skey2, f"verify-{i}"]
    tails = chain_tail or search_keys
    if mode in ("standard", "deep"):
        add({"key": "compare", "kind": "compare_documents",
             "spec": {}, "depends_on": list(tails)})
        add({"key": "assess", "kind": "assess_claim",
             "spec": {}, "depends_on": list(tails)})
        tails = ["compare", "assess"]
    if mode == "deep":
        ce_keys = []
        for j, ce in enumerate(counterevidence_queries(plan)):
            skey = _search_key(ce["query"], ce["libraries"])
            if skey in seen_search:
                continue
            seen_search[skey] = f"counter-{j}"
            ce_keys.append(add({
                "key": f"counter-{j}",
                "kind": "investigate_counterevidence",
                "spec": {"query": ce["query"],
                         "libraries": ce["libraries"],
                         "dimension": ce["dimension"],
                         "search_key": skey},
                "depends_on": []}))
        add({"key": "authority", "kind": "resolve_authority",
             "spec": {}, "depends_on": list(tails)})
        tails = tails + ce_keys + ["authority"]
    add({"key": "gap", "kind": "identify_research_gap",
         "spec": {}, "depends_on": list(tails)})
    add({"key": "report", "kind": "generate_report",
         "spec": {}, "depends_on": ["gap"]})
    if len(specs) > limits["max_tasks"]:
        raise PlanError(
            f"plan expands to {len(specs)} tasks, over the {mode} "
            f"mode cap of {limits['max_tasks']}; refused")
    validate_task_graph(specs)
    return specs


# ---------------------------------------------------------------------------
# Gap analysis (section 12) over the Evidence Graph + store.
#
# Every gap carries a SUGGESTED follow-up whose existence field
# is always "unconfirmed": a suggestion is a proposal to search,
# never a claim that a source exists (synthesis section 45 has
# the same rule for further-research candidates).
# ---------------------------------------------------------------------------

_RESTRICTIVE_RIGHTS = {
    "in_copyright", "in_copyright_eu_orphan", "in_copyright_educational",
    "no_copyright_non_commercial", "no_copyright_other",
    "copyright_undetermined", "undetermined", "unknown", "restricted",
    "in_copyright_us"}


def analyze_gaps(store: Any, project_id: str) -> list[dict[str, Any]]:
    from global_library_mcp.evidence_graph import build_project_graph
    from global_library_mcp.research import independence_state
    from global_library_mcp.workspace.research_artefacts import list_artefacts

    gaps: list[dict[str, Any]] = []

    def gap(kind: str, detail: str, suggestion: str | None = None) -> None:
        entry: dict[str, Any] = {"kind": kind, "detail": detail}
        if suggestion:
            entry["suggested_followup"] = {
                "action": "search_catalog", "query": suggestion,
                "existence": "unconfirmed",
                "note": "suggestion only; not a confirmed result"}
        gaps.append(entry)

    docs = store.list_documents_lite(project_id)
    cits = store.list_citations_lite(project_id)
    graph = build_project_graph(store, project_id, limit=50)
    if graph.get("unresolved_references"):
        gap("unresolved_references",
            f"{graph['unresolved_references']} graph reference(s) unresolved")
    if len(docs) < 2:
        gap("comparison_impossible",
            "fewer than two saved documents; cross-document "
            "comparison cannot run")
    cit_by_doc: dict[str, list[dict[str, Any]]] = {}
    for cit in cits:
        cit_by_doc.setdefault(cit["saved_document_id"], []).append(cit)
    bulk_rights = store.latest_rights_observations_bulk(
        [d["saved_document_id"] for d in docs])
    for doc in docs:
        label = f"{doc['library_id']}/{doc['record_id']}"
        latest = bulk_rights.get(doc["saved_document_id"]) or {}
        if (latest.get("category") or "unknown") in _RESTRICTIVE_RIGHTS:
            gap("rights_restricted",
                f"{label}: current rights category "
                f"{latest.get('category') or 'unknown'} restricts excerpt use")
        if not cit_by_doc.get(doc["saved_document_id"]):
            gap("original_unverified",
                f"{label}: no saved citation; original text unverified",
                suggestion=doc.get("title") or doc["record_id"])
        if not doc.get("publication_date"):
            gap("missing_date", f"{label}: publication date not recorded")
    for cit in cits:
        label = f"citation {cit['citation_id']}"
        if cit.get("page_mapping_status") != "verified":
            gap("page_unverified",
                f"{label}: page mapping state is "
                f"{cit.get('page_mapping_status') or 'unknown'}")
        if cit.get("quotation_verification_status") not in (
                "verified_against_fetched_ocr",):
            gap("original_unverified",
                f"{label}: quotation state is "
                f"{cit.get('quotation_verification_status') or 'unknown'}")
    for art in list_artefacts(store, project_id):
        if art.get("trust") != "server_generated":
            continue
        kind = art["kind"].removeprefix("b10_")
        payload = art.get("payload") or {}
        if kind == "claim_assessment":
            claim = payload.get("claim") or {}
            cid = claim.get("claim_id") or art["artefact_id"]
            assessments = payload.get("assessments") or []
            if not assessments:
                gap("claim_without_evidence",
                    f"claim {cid}: no evidence registered",
                    suggestion=claim.get("statement")
                    or claim.get("original_statement"))
            for a in assessments:
                if independence_state(a) != \
                        "independently_reviewed_independence":
                    gap("independence_unknown",
                        f"claim {cid}: independence of "
                        f"{a.get('library_id')}/{a.get('record_id')} "
                        "is not independently reviewed")
                    break
            for field, gkind in (("years", "missing_year"),
                                 ("places", "missing_region"),
                                 ("quantities", "missing_quantity")):
                if not claim.get(field):
                    gap(gkind, f"claim {cid}: no {field} extracted")
            if claim.get("quantities"):
                for q in claim["quantities"]:
                    if isinstance(q, dict) and not q.get("unit"):
                        gap("missing_unit",
                            f"claim {cid}: a quantity has no unit")
        elif kind in ("contradiction", "comparison_b10"):
            for pair in payload.get("pairs") or []:
                if isinstance(pair, dict) and \
                        pair.get("status") == "contradiction_candidate":
                    gap("contradiction_candidate",
                        "a contradiction candidate pair is recorded; "
                        "a candidate is not a finding of error")
    return gaps


# ---------------------------------------------------------------------------
# Integrated output (section 13).
#
# Assembled from CURRENT store/task state only. When no claim
# has a supported_candidate assessment the conclusion field
# refuses a definitive statement.
# ---------------------------------------------------------------------------

def build_integrated_report(store: Any, plan_row: dict[str, Any]) -> dict[str, Any]:
    from global_library_mcp.synthesis import generate_research_report
    from global_library_mcp.workspace.research_artefacts import list_artefacts

    plan = plan_view(plan_row)
    project_id = plan_row["project_id"]
    tasks = store.list_research_tasks(plan_row["plan_id"])
    searched_libraries: set[str] = set()
    failed_libraries: list[dict[str, Any]] = []
    discovered: list[dict[str, Any]] = []
    counter_candidates: list[dict[str, Any]] = []
    for task in tasks:
        result = task.get("result") or {}
        for lib in result.get("queried_libraries") or []:
            searched_libraries.add(lib)
        for err in result.get("errors") or []:
            failed_libraries.append({"task_id": task["task_id"], **err})
        for ref in result.get("results") or []:
            if ref not in discovered:
                discovered.append(ref)
        for cand in result.get("counterevidence_candidates") or []:
            counter_candidates.append(
                {"dimension": result.get("dimension"), **cand})
        if task["status"] == "failed":
            failed_libraries.append(
                {"task_id": task["task_id"], "kind": task["kind"],
                 "error": task.get("error")})
    docs = store.list_documents_lite(project_id)
    cits = store.list_citations_lite(project_id)
    verification = [{
        "library_id": next((d["library_id"] for d in docs
                            if d["saved_document_id"] == c["saved_document_id"]), None),
        "citation_id": c["citation_id"], "page_id": c.get("page_id"),
        "quotation_verification_status": c.get("quotation_verification_status"),
        "page_mapping_status": c.get("page_mapping_status")}
        for c in cits]
    claims_out: list[dict[str, Any]] = []
    support_candidates: list[dict[str, Any]] = []
    differences: list[dict[str, Any]] = []
    for art in list_artefacts(store, project_id):
        kind = art["kind"].removeprefix("b10_")
        payload = art.get("payload") or {}
        if kind == "claim_assessment" and art.get("trust") == "server_generated":
            claim = payload.get("claim") or {}
            rows = payload.get("assessments") or []
            claims_out.append({
                "claim_id": claim.get("claim_id") or art["artefact_id"],
                "statement": claim.get("original_statement")
                or claim.get("statement"),
                "hypothesis_status": "researcher_asserted",
                "assessments": [{"status": a.get("status"),
                                 "library_id": a.get("library_id"),
                                 "record_id": a.get("record_id"),
                                 "citation_id": a.get("citation_id")}
                                for a in rows]})
            for a in rows:
                if a.get("status") in ("supported_candidate",
                                       "partially_supported",
                                       "conflicting_candidate"):
                    support_candidates.append(
                        {"claim_id": claim.get("claim_id"),
                         "status": a.get("status"),
                         "library_id": a.get("library_id"),
                         "record_id": a.get("record_id")})
        elif kind in ("contradiction", "comparison_b10"):
            for pair in payload.get("pairs") or []:
                if isinstance(pair, dict):
                    differences.append({"status": pair.get("status"),
                                        "a": pair.get("a"), "b": pair.get("b")})
    gaps = analyze_gaps(store, project_id)
    has_support = any(a.get("status") == "supported_candidate"
                      for c in claims_out for a in c["assessments"])
    try:
        cited = generate_research_report(store, project_id)
        cited_report = {"report_id": cited["report_id"],
                        "snapshot_id": cited["snapshot_id"],
                        "markdown": cited["markdown"]}
    except Exception as exc:  # report layer is best-effort here
        cited_report = {"error": str(exc)[:200]}
    return {
        "plan_id": plan["plan_id"], "project_id": project_id,
        "research_question": plan.get("research_question"),
        "research_objective": plan.get("research_objective"),
        "hypotheses": plan.get("hypotheses") or [],
        "hypotheses_note": "hypotheses are researcher assertions, "
                           "not established facts",
        "mode": plan["mode"],
        "execution_state": plan["execution_state"],
        "execution_plan": [{"task_id": t["task_id"], "kind": t["kind"],
                            "status": t["status"],
                            "attempts": t["attempts"],
                            "error": t.get("error")} for t in tasks],
        "search_scope": {
            "libraries": plan.get("target_libraries") or [],
            "languages": plan.get("target_languages") or [],
            "date_constraints": plan.get("date_constraints") or {}},
        "searched_libraries": sorted(searched_libraries),
        "discovered_documents": discovered,
        "saved_documents": [{"library_id": d["library_id"],
                             "record_id": d["record_id"],
                             "title": d.get("title")} for d in docs],
        "original_verification": verification,
        "claims": claims_out,
        "support_candidates": support_candidates,
        "counterevidence_candidates": counter_candidates,
        "counterevidence_note": "a counterevidence candidate's "
                                "existence does not establish that a "
                                "claim is wrong; absence of candidates "
                                "does not establish that it is true",
        "document_differences": differences,
        "independence": [
            {"claim_id": c["claim_id"],
             "state": "unknown_unless_registered_review_exists"}
            for c in claims_out],
        "unconfirmed": gaps,
        "failed_libraries": failed_libraries,
        "budget_consumed": plan.get("budget_consumed"),
        "budget_limits": plan.get("budget_limits"),
        "stop_reason": plan.get("stop_reason"),
        "conclusion": (
            "candidate-level support exists for at least one claim; "
            "all states remain candidates, not confirmed facts"
            if has_support else
            "insufficient_evidence: no claim currently has a "
            "supported_candidate assessment, so no definitive "
            "conclusion is generated"),
        "cited_report": cited_report,
    }


# ---------------------------------------------------------------------------
# Orchestrator (sections 9, 10).
#
# Execution model: tasks run in dependency order in waves of at
# most `concurrency` tasks. Every task transition, result,
# attempt count and budget snapshot is checkpointed to the
# store as it happens, so a stopped/crashed investigation
# resumes exactly where it left off:
#
# - completed / partially_completed tasks are NEVER re-run on
#   resume (duplicate-execution prevention);
# - a task found `running` at resume time (crash) returns to
#   pending with its attempt count intact;
# - the consumed HTTP budget is restored from the plan's
#   persisted ledger and seeded into the new run's budget -
#   consumption is neither double-counted nor erased;
# - a FAILED task is stored failed, never as a success.
#
# One HttpBudget serves the whole investigation: it is placed
# in the current_http_budget context, and LibraryService
# operations share an ambient budget instead of minting their
# own, so no subtask boundary resets the totals. A stopped
# investigation NEVER restarts itself: execution happens only
# inside an explicit execute()/resume() call.
# ---------------------------------------------------------------------------

def _result_ref(item: Any) -> dict[str, Any]:
    if hasattr(item, "to_dict"):
        d = item.to_dict()
    elif isinstance(item, dict):
        d = item
    else:
        d = {"record_id": str(item)}
    return {"library_id": d.get("library_id"),
            "record_id": d.get("record_id") or d.get("id"),
            "title": d.get("title"),
            "author": d.get("author"),
            "date": d.get("date") or d.get("publication_date"),
            "injection_flags": screen_text(
                " ".join(str(d.get(k) or "") for k in ("title", "description")))}


class ResearchOrchestrator:
    def __init__(self, store: Any, service: Any):
        self.store = store
        self.service = service

    # -- setup ---------------------------------------------------
    def ensure_tasks(self, plan_row: dict[str, Any]) -> list[dict[str, Any]]:
        existing = self.store.list_research_tasks(plan_row["plan_id"])
        if existing:
            return existing
        plan = plan_row["payload"]
        limits = mode_limits(plan)
        specs = build_task_specs(plan)
        id_by_key: dict[str, str] = {}
        created = []
        for spec in specs:
            row = self.store.create_research_task(
                plan_row["plan_id"], plan_row["project_id"],
                spec["kind"], spec.get("spec") or {},
                [], max_retries=limits["max_retries"])
            id_by_key[spec["key"]] = row["task_id"]
            created.append((spec, row))
        for spec, row in created:
            deps = [id_by_key[k] for k in spec.get("depends_on") or []]
            if deps:
                self.store.set_research_task_deps(row["task_id"], deps)
        return self.store.list_research_tasks(plan_row["plan_id"])

    def _budget(self, plan_row: dict[str, Any], limits: dict[str, Any]):
        from global_library_mcp.http import HttpBudget

        budget = HttpBudget(
            max_requests=limits["http_max_requests"],
            per_host_max=limits["http_per_host_max"],
            max_response_bytes=limits["http_max_response_bytes"],
            max_total_bytes=limits["http_max_total_bytes"])
        consumed = (plan_row.get("budget") or {}).get("consumed") or {}
        # Resume: seed the ledger so prior consumption counts
        # toward THIS run's caps too (never erased, never doubled
        # - the seeded numbers replace, not add to, the totals
        # the new transports will report through this budget).
        budget.requests = int(consumed.get("requests") or 0)
        budget.bytes_received = int(consumed.get("bytes_received") or 0)
        budget.wire_bytes = int(consumed.get("bytes_on_wire") or 0)
        budget.per_host = {str(k): int(v) for k, v in
                           (consumed.get("per_host") or {}).items()}
        budget.exceeded = bool(consumed.get("exceeded"))
        return budget

    def _persist_budget(self, plan_id: str, budget: Any,
                        elapsed_s: float) -> dict[str, Any]:
        stats = budget.stats()
        stats["elapsed_s"] = round(elapsed_s, 2)
        row = self.store.get_research_plan(plan_id) or {}
        payload_budget = dict((row.get("budget") or {}))
        payload_budget["consumed"] = stats
        self.store.set_plan_execution(
            plan_id, execution_state=row.get("execution_state") or "running",
            budget=payload_budget)
        return stats

    # -- main entry ------------------------------------------------
    async def execute(self, plan_id: str, *,
                      stop_event: threading.Event | None = None) -> dict[str, Any]:
        from global_library_mcp.http import use_budget

        plan_row = self.store.get_research_plan(plan_id)
        if plan_row is None:
            raise KeyError(plan_id)
        if plan_row["approval_state"] != "approved":
            raise PlanError(
                "investigation is not approved; set approval_state "
                "to 'approved' before execution")
        if plan_row["execution_state"] == "running":
            raise PlanError("investigation is already running")
        plan = plan_row["payload"]
        limits = mode_limits(plan)
        tasks = self.ensure_tasks(plan_row)
        # Crash recovery: a task left `running` by a dead process
        # goes back to pending; its attempts stay counted.
        for task in tasks:
            if task["status"] == "running":
                self.store.update_research_task(task["task_id"], status="pending")
        tasks = self.store.list_research_tasks(plan_id)
        budget = self._budget(plan_row, limits)
        started = time.monotonic()
        base_elapsed = float(((plan_row.get("budget") or {})
                              .get("consumed") or {}).get("elapsed_s") or 0)
        self.store.set_plan_execution(plan_id, execution_state="running",
                                      stop_reason="")
        stop_reason: str | None = None
        no_progress = 0
        try:
            with use_budget(budget):
                while True:
                    if stop_event is not None and stop_event.is_set():
                        stop_reason = "user_stop"
                        break
                    elapsed = base_elapsed + (time.monotonic() - started)
                    if elapsed > limits["time_budget_s"]:
                        stop_reason = "time_budget_exhausted"
                        break
                    if budget.requests >= limits["http_max_requests"] \
                            or budget.bytes_received >= limits["http_max_total_bytes"]:
                        stop_reason = "budget_exhausted"
                        break
                    tasks = self.store.list_research_tasks(plan_id)
                    by_id = {t["task_id"]: t for t in tasks}
                    pending = [t for t in tasks if t["status"] == "pending"]
                    if not pending:
                        break
                    ready = [t for t in pending if all(
                        by_id.get(d, {}).get("status") in TERMINAL_STATES
                        for d in (t.get("depends_on") or []))]
                    if not ready:
                        # Dependencies failed/blocked: mark the
                        # remainder blocked rather than spinning.
                        for t in pending:
                            self.store.update_research_task(
                                t["task_id"], status="blocked",
                                error="a dependency did not complete",
                                finished=True)
                        break
                    # Tasks whose dependencies FAILED cannot run.
                    runnable = []
                    for t in ready:
                        dep_states = [by_id.get(d, {}).get("status")
                                      for d in (t.get("depends_on") or [])]
                        if any(s in ("failed", "blocked", "cancelled")
                               for s in dep_states):
                            self.store.update_research_task(
                                t["task_id"], status="blocked",
                                error="a dependency failed", finished=True)
                        else:
                            runnable.append(t)
                    if not runnable:
                        continue
                    wave = runnable[:limits["concurrency"]]
                    outcomes = await asyncio.gather(
                        *(self._run_task(plan_row, t, limits, stop_event)
                          for t in wave))
                    self._persist_budget(
                        plan_id, budget,
                        base_elapsed + (time.monotonic() - started))
                    for outcome in outcomes:
                        if outcome.get("new_items", 0) > 0:
                            no_progress = 0
                        elif outcome.get("status") in (
                                "completed", "partially_completed"):
                            no_progress += 1
                    if no_progress >= NO_PROGRESS_LIMIT and any(
                            t["status"] == "pending"
                            for t in self.store.list_research_tasks(plan_id)):
                        stop_reason = "no_progress"
                        break
                # Follow-up rounds (sections 10/12): gap-driven,
                # capped, deduplicated against ALL prior searches.
                if stop_reason is None:
                    stop_reason = await self._followups(
                        plan_row, limits, budget, stop_event,
                        base_elapsed, started)
        except Exception as exc:  # orchestrator-level failure
            self.store.set_plan_execution(
                plan_id, execution_state="failed",
                stop_reason=f"orchestrator_error: {str(exc)[:160]}")
            self._persist_budget(plan_id, budget,
                                 base_elapsed + (time.monotonic() - started))
            raise
        tasks = self.store.list_research_tasks(plan_id)
        states = [t["status"] for t in tasks]
        if stop_reason in ("user_stop", "budget_exhausted",
                           "time_budget_exhausted", "no_progress"):
            final_state = "stopped"
        elif states and all(s == "failed" for s in states):
            final_state, stop_reason = "failed", "all_tasks_failed"
        else:
            final_state = "completed"
            stop_reason = stop_reason or (
                "completed_with_failures"
                if any(s in ("failed", "blocked") for s in states)
                else "completed")
        self.store.set_plan_execution(plan_id, execution_state=final_state,
                                      stop_reason=stop_reason)
        self._persist_budget(plan_id, budget,
                             base_elapsed + (time.monotonic() - started))
        plan_row = self.store.get_research_plan(plan_id)
        return {"plan": plan_view(plan_row),
                "tasks": self.store.list_research_tasks(plan_id),
                "stop_reason": stop_reason}

    async def _followups(self, plan_row: dict[str, Any],
                         limits: dict[str, Any], budget: Any,
                         stop_event: threading.Event | None,
                         base_elapsed: float, started: float) -> str | None:
        plan_id = plan_row["plan_id"]
        rounds = int(plan_row.get("followup_rounds") or 0)
        while rounds < limits["max_followups"]:
            if stop_event is not None and stop_event.is_set():
                return "user_stop"
            if base_elapsed + (time.monotonic() - started) > limits["time_budget_s"]:
                return "time_budget_exhausted"
            gaps = analyze_gaps(self.store, plan_row["project_id"])
            suggestions = [g["suggested_followup"]["query"]
                           for g in gaps if g.get("suggested_followup")]
            if not suggestions:
                return None
            tasks = self.store.list_research_tasks(plan_id)
            seen = {(t.get("spec") or {}).get("search_key")
                    for t in tasks if t.get("spec")}
            fresh = []
            for query in suggestions:
                key = _search_key(query, plan_row["payload"].get("target_libraries"))
                if key not in seen:
                    seen.add(key)
                    fresh.append((query, key))
            if not fresh:
                return None
            if len(tasks) + len(fresh) > limits["max_tasks"]:
                return "max_tasks_reached"
            rounds += 1
            self.store.set_plan_execution(plan_id, execution_state="running",
                                          followup_rounds=rounds)
            for query, key in fresh:
                row = self.store.create_research_task(
                    plan_id, plan_row["project_id"], "search_catalog",
                    {"query": query,
                     "libraries": plan_row["payload"].get("target_libraries") or [],
                     "search_key": key, "followup_round": rounds,
                     "existence": "unconfirmed",
                     "origin": "gap_analysis_suggestion"}, [],
                    max_retries=limits["max_retries"])
                await self._run_task(plan_row, row, limits, stop_event)
            self._persist_budget(plan_id, budget,
                                 base_elapsed + (time.monotonic() - started))
        return None

    # -- one task ----------------------------------------------------
    async def _run_task(self, plan_row: dict[str, Any], task: dict[str, Any],
                        limits: dict[str, Any],
                        stop_event: threading.Event | None) -> dict[str, Any]:
        store = self.store
        task_id = task["task_id"]
        attempts = int(task.get("attempts") or 0)
        max_retries = int(task.get("max_retries") or limits["max_retries"])
        while True:
            attempts += 1
            store.update_research_task(task_id, status="running",
                                       attempts=attempts, started=True,
                                       error="")
            try:
                result = await asyncio.wait_for(
                    self._execute_task(plan_row, task),
                    timeout=limits["per_task_deadline_s"])
                status = ("partially_completed" if result.pop("partial", False)
                          else "completed")
                store.update_research_task(
                    task_id, status=status, result=result,
                    checkpoint={"last_result_keys": sorted(result.keys())},
                    finished=True)
                return {"status": status,
                        "new_items": int(result.get("new_items") or 0)}
            except asyncio.CancelledError:
                store.update_research_task(
                    task_id, status="cancelled",
                    error="cancelled", finished=True)
                raise
            except Exception as exc:
                if attempts <= max_retries:
                    continue
                store.update_research_task(
                    task_id, status="failed",
                    error=f"{type(exc).__name__}: {str(exc)[:300]}",
                    finished=True)
                return {"status": "failed", "new_items": 0}

    async def _execute_task(self, plan_row: dict[str, Any],
                            task: dict[str, Any]) -> dict[str, Any]:
        kind = task["kind"]
        spec = task.get("spec") or {}
        handler = getattr(self, f"_task_{kind}", None)
        if handler is None:
            raise PlanError(f"no executor for task kind {kind}")
        return await handler(plan_row, task, spec)

    # -- dependency helpers -------------------------------------------
    def _dep_result(self, task: dict[str, Any], kind: str) -> dict[str, Any]:
        tasks = self.store.list_research_tasks(task["plan_id"])
        by_id = {t["task_id"]: t for t in tasks}
        # direct dependency of the wanted kind first
        for dep in task.get("depends_on") or []:
            row = by_id.get(dep)
            if row and row["kind"] == kind:
                return row.get("result") or {}
        # otherwise: nearest preceding task of that kind (the
        # fetch/save chain shares one search ancestor per branch)
        for row in tasks:
            if row["kind"] == kind and row["status"] in (
                    "completed", "partially_completed"):
                found = row.get("result") or {}
                if found:
                    return found
        return {}

    def _search_refs(self, task: dict[str, Any]) -> list[dict[str, Any]]:
        result = self._dep_result(task, "search_catalog")
        return result.get("results") or []

    # -- task executors -------------------------------------------------
    async def _task_search_catalog(self, plan_row, task, spec):
        query = spec.get("query") or plan_row["payload"].get("research_question") or ""
        libraries = spec.get("libraries") or None
        response = await self.service.search(query, libraries=libraries, limit=10)
        data = response.to_dict() if hasattr(response, "to_dict") else dict(response)
        results = [_result_ref(r) for r in (data.get("results") or [])]
        return {"query": query,
                "results": results,
                "errors": data.get("errors") or [],
                "queried_libraries": data.get("queried_libraries") or [],
                "http_stats": data.get("http_stats"),
                "new_items": len(results)}

    async def _task_investigate_counterevidence(self, plan_row, task, spec):
        result = await self._task_search_catalog(plan_row, task, spec)
        candidates = result.pop("results")
        return {"query": spec.get("query"),
                "dimension": spec.get("dimension"),
                "counterevidence_candidates": candidates,
                "errors": result.get("errors") or [],
                "queried_libraries": result.get("queried_libraries") or [],
                "note": "candidates only: existence does not establish "
                        "that a claim is wrong",
                "new_items": len(candidates)}

    async def _task_fetch_document(self, plan_row, task, spec):
        refs = self._search_refs(task)[:3]
        documents, errors = [], []
        for ref in refs:
            try:
                doc = await self.service.get_document(
                    ref["library_id"], ref["record_id"])
                documents.append({
                    "library_id": ref["library_id"],
                    "record_id": ref["record_id"],
                    "title": doc.get("title"),
                    "pages": [p.get("page_id") for p in (doc.get("pages") or [])
                              if isinstance(p, dict) and p.get("page_id")],
                    "raw": {k: v for k, v in doc.items() if k != "pages"}})
            except Exception as exc:
                errors.append({"library_id": ref["library_id"],
                               "record_id": ref["record_id"],
                               "error": str(exc)[:200]})
        out = {"documents": documents, "errors": errors,
               "new_items": len(documents)}
        if errors and not documents:
            raise RuntimeError(f"all document fetches failed: {errors[0]['error']}")
        if errors:
            out["partial"] = True
        return out

    async def _task_save_document(self, plan_row, task, spec):
        from global_library_mcp.web.workspace_api import document_fields
        from global_library_mcp.workspace.store import DuplicateError

        fetched = self._dep_result(task, "fetch_document").get("documents") or []
        limits = mode_limits(plan_row["payload"])
        saved, already, errors = [], 0, []
        for doc in fetched:
            if len(saved) + len(self.store.list_documents_lite(
                    plan_row["project_id"])) >= limits["max_saved_documents"]:
                errors.append({"record_id": doc["record_id"],
                               "error": "max_saved_documents reached"})
                break
            item = {**(doc.get("raw") or {}),
                    "library_id": doc["library_id"],
                    "record_id": doc["record_id"],
                    "title": doc.get("title")}
            try:
                row = self.store.save_document(
                    plan_row["project_id"], doc["library_id"],
                    doc["record_id"], document_fields(item))
                saved.append({"saved_document_id": row["saved_document_id"],
                              "library_id": doc["library_id"],
                              "record_id": doc["record_id"]})
            except DuplicateError:
                already += 1
            except Exception as exc:
                errors.append({"record_id": doc["record_id"],
                               "error": str(exc)[:200]})
        out = {"saved": saved, "already_saved": already, "errors": errors,
               "new_items": len(saved)}
        if errors and not saved and not already:
            out["partial"] = True
        return out

    def _first_page(self, task) -> tuple[str, str] | None:
        for doc in self._dep_result(task, "fetch_document").get("documents") or []:
            if doc.get("pages"):
                return doc["library_id"], doc["pages"][0]
        return None

    async def _task_fetch_page(self, plan_row, task, spec):
        target = self._first_page(task)
        if target is None:
            return {"partial": True, "note": "no fetched page available",
                    "new_items": 0}
        library_id, page_id = target
        page = await self.service.get_page_text(library_id, page_id)
        text = page.get("contents") or page.get("text") or ""
        # Original text is NOT copied into the task store: only
        # identity, length, hash and screening flags are kept.
        return {"library_id": library_id, "page_id": page_id,
                "verified_mapping": bool(page.get("verified_mapping")),
                "text_length": len(text),
                "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "injection_flags": screen_text(text),
                "new_items": 1 if text else 0}

    async def _task_verify_original(self, plan_row, task, spec):
        page_result = self._dep_result(task, "fetch_page")
        library_id, page_id = page_result.get("library_id"), page_result.get("page_id")
        if not page_id:
            target = self._first_page(task)
            if target is None:
                return {"partial": True, "note": "no page to verify",
                        "new_items": 0}
            library_id, page_id = target
        result = await self.service.verify_page(library_id, page_id)
        return {"library_id": library_id, "page_id": page_id,
                "status": result.get("status"),
                "checks": result.get("checks"),
                "new_items": 1 if result.get("status") == "verified" else 0}

    async def _task_save_citation(self, plan_row, task, spec):
        # Citation saving stays on the existing gated path
        # (snapshot token + excerpt gate in workspace_api); the
        # orchestrator never fabricates citations. This task kind
        # exists in the vocabulary for researcher-built graphs.
        return {"partial": True,
                "note": "citation saving requires the gated workspace "
                        "flow; not performed by the orchestrator",
                "new_items": 0}

    async def _task_assess_claim(self, plan_row, task, spec):
        from global_library_mcp.web.workspace_api import (
            _assess_claim_citations)
        from global_library_mcp.workspace.research_artefacts import (
            list_artefacts)

        assessed = 0
        outcomes: list[dict[str, Any]] = []
        for art in list_artefacts(self.store, plan_row["project_id"]):
            if art["kind"].removeprefix("b10_") != "claim_assessment":
                continue
            if art.get("trust") != "server_generated":
                continue
            payload = art.get("payload") or {}
            claim = payload.get("claim") or {}
            cids = claim.get("citation_refs") or []
            rows = _assess_claim_citations(
                self.store, plan_row["project_id"], claim, cids)
            outcomes.append({"artefact_id": art["artefact_id"],
                             "statuses": [r.get("status") for r in rows]})
            assessed += len(rows)
        return {"claims_assessed": assessed, "outcomes": outcomes,
                "note": "statuses come from the frozen admission gate "
                        "via _assess_claim_citations; nothing is "
                        "admitted by the plan itself",
                "new_items": assessed}

    async def _task_compare_documents(self, plan_row, task, spec):
        docs = self.store.list_documents_lite(plan_row["project_id"])
        refs = [{"library_id": d["library_id"], "record_id": d["record_id"]}
                for d in docs[:2]]
        if len(refs) < 2:
            fetched = self._dep_result(task, "fetch_document").get("documents") or []
            refs = [{"library_id": d["library_id"], "record_id": d["record_id"]}
                    for d in fetched[:2]]
        if len(refs) < 2:
            return {"partial": True,
                    "note": "fewer than two documents; comparison impossible",
                    "new_items": 0}
        result = await self.service.compare_documents(refs)
        return {"status": result.get("status"),
                "documents": [{"library_id": d.get("library_id"),
                               "record_id": d.get("record_id"),
                               "title": d.get("title")}
                              for d in result.get("documents") or []],
                "new_items": 1 if result.get("status") == "compared" else 0}

    async def _task_resolve_authority(self, plan_row, task, spec):
        docs = self.store.list_documents_lite(plan_row["project_id"])
        by_author: dict[str, list[str]] = {}
        for doc in docs:
            author = doc.get("author_id_candidate") or doc.get("author")
            if author:
                by_author.setdefault(str(author), []).append(
                    doc["saved_document_id"])
        return {"author_candidates": [
                    {"author": a, "documents": ids,
                     "state": "candidate"}
                    for a, ids in by_author.items()],
                "note": "groupings are candidates only; authority "
                        "identity is not confirmed by grouping",
                "new_items": len(by_author)}

    async def _task_identify_research_gap(self, plan_row, task, spec):
        gaps = analyze_gaps(self.store, plan_row["project_id"])
        return {"gaps": gaps, "gap_count": len(gaps),
                "note": "suggested follow-ups are unconfirmed "
                        "proposals, not confirmed results",
                "new_items": len(gaps)}

    async def _task_generate_report(self, plan_row, task, spec):
        plan_row = self.store.get_research_plan(task["plan_id"]) or plan_row
        report = build_integrated_report(self.store, plan_row)
        return {"report": {k: v for k, v in report.items()
                           if k != "cited_report"},
                "cited_report_id": (report.get("cited_report") or {}).get("report_id"),
                "conclusion": report["conclusion"],
                "new_items": 1}
