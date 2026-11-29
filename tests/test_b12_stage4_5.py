"""b12 Stage 4/5 (sections 22-25): capability table integrity,
research-UI wiring, Zotero decision record."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_capability_table_covers_all_31_and_is_in_sync():
    payload = json.loads(
        (ROOT / "docs" / "library-capabilities.json").read_text("utf-8"))
    assert payload["library_count"] == 31
    assert payload["implemented_count"] == 13
    ids = {row["id"] for row in payload["libraries"]}
    assert len(ids) == 31
    result = subprocess.run(
        [sys.executable, "eval/generate_library_capabilities.py", "--check"],
        cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_capability_table_never_claims_full_coverage():
    md = (ROOT / "docs" / "library-capabilities.md").read_text("utf-8")
    assert "31機関登録は31機関完全対応を意味しない" in md
    payload = json.loads(
        (ROOT / "docs" / "library-capabilities.json").read_text("utf-8"))
    kb = next(r for r in payload["libraries"] if r["id"] == "kb-delpher")
    # KB mapping is title correspondence only - never a verified page
    assert kb["capabilities"]["ページ対応確認"] == "未確認"
    dpla = next(r for r in payload["libraries"] if r["id"] == "dpla")
    assert dpla["authentication_waiting"] is True
    research_only = [r for r in payload["libraries"] if not r["implemented"]]
    assert len(research_only) == 18
    assert all(r["citation_generation"] == "未確認" for r in research_only)


def test_every_implemented_library_has_an_adapter_source():
    payload = json.loads(
        (ROOT / "docs" / "library-capabilities.json").read_text("utf-8"))
    for row in payload["libraries"]:
        if row["implemented"]:
            assert (ROOT / row["source"]).exists(), row["id"]
        else:
            assert row["source"].startswith("libraries.yaml")


def test_research_ui_has_agent_and_settings_tabs():
    index = (ROOT / "src/global_library_mcp/web/static/index.html").read_text("utf-8")
    js = (ROOT / "src/global_library_mcp/web/static/workspace.js").read_text("utf-8")
    assert 'data-ws-tab="agent"' in index
    assert 'data-ws-tab="settings"' in index
    for needle in ("renderAgent", "renderSettings", "/research/plans",
                   "/execute", "/stop", "/resume", "/report",
                   "統合レポートを表示", "データ保存場所"):
        assert needle in js, needle
    # honest-state rules kept: no green verified styling is added
    # by the new tabs and scores are not probabilities
    assert "badge-verified" not in js.split("renderAgent")[1].split("renderDocuments")[0]


def test_agent_journey_is_mandatory_in_ci():
    ci = (ROOT / ".github" / "workflows" / "test.yml").read_text("utf-8")
    assert "tests/e2e/agent.spec.js" in ci
    assert "the mandatory agent journey skipped" in ci
    spec = (ROOT / "tests" / "e2e" / "agent.spec.js").read_text("utf-8")
    for step in ("計画を作成", "実行", "状態を表示", "統合レポートを表示", "停止", "再開"):
        assert step in spec, step


def test_stage_record_documents_zotero_decision():
    doc = (ROOT / "docs" / "b12-stage4-5.md").read_text("utf-8")
    assert "実機未検証" in doc
    assert "libXtst" in doc  # the concrete launch blocker, with evidence
