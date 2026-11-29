"""b12 Stage 3 tests (sections 18-21): enrichment overlay,
formalised review package, Quick variant cap, claim structuring."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from global_library_mcp import service as _LS  # noqa: F401,E402

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_b11_dataset_unchanged():
    payload = json.loads((ROOT / "eval/b11-cases.json").read_text())
    assert payload["sha256"] == \
        "5a5b50bf2c01b129fb0637d50f644bc94e8e1e487b304e47869256b0dbc452aa"
    from collections import Counter
    prov = Counter(c["label"]["provenance"] for c in payload["cases"])
    assert prov["authority_source_supported"] == 6
    assert prov["unresolved"] == 7


def test_enrichment_overlay_improves_coverage_without_guessing():
    sys.path.insert(0, str(ROOT / "eval"))
    import b12_stage3_enrichment as en
    cov = en.coverage_with_overlay()
    assert cov["per_kind"]["persons"]["assigned_cases"] == 81
    assert cov["per_kind"]["works"]["assigned_cases"] == 55
    assert cov["per_kind"]["concepts"]["assigned_cases"] == 16
    assert cov["per_kind"]["documents"]["assigned_cases"] == 18
    assert cov["cross_split_entity_overlap_among_assigned"] == 0
    overlay = en.build_overlay()
    by_id = {o["case_id"]: o for o in overlay["cases"]}
    # a previously unresolved author is confirmed in the OVERLAY
    # only; the frozen case still expects gnd None.
    assert "b11-carry-b10-orig-007" in by_id
    for o in overlay["cases"]:
        if o["authority"]:
            assert o["authority"]["gnd"] == \
                en.VERIFIED_GND[o["authority"]["author_id"]]
    # unconfirmed concept slugs stay unassigned
    assert all("concept:sericulture" not in str(o) for o in overlay["cases"])


def test_lobid_verification_record_covers_23_authors():
    sys.path.insert(0, str(ROOT / "eval"))
    import b12_stage3_enrichment as en
    rec = json.loads((ROOT / "eval/b12-stage3-lobid-verification.json")
                     .read_text())
    for aid, gid in en.VERIFIED_GND.items():
        if aid in ("author:marx", "author:descartes", "author:spencer",
                   "author:smith-adam", "author:hugo", "author:nishida"):
            continue  # b11-confirmed; search records corroborate
        assert rec["records"][aid]["gnd"] == gid
        assert rec["records"][aid]["status"] == 200


def test_review_package_manifest_and_import_rules():
    sys.path.insert(0, str(ROOT / "eval"))
    import b11_review as br
    payload = json.loads((ROOT / "eval/b11-cases.json").read_text())
    man = br.package_manifest(payload)
    assert man["case_count"] == 294
    assert man["human_evaluation"] == {"reviewers": 0, "judgements": 0,
                                       "agreement": "unmeasured"}
    html = br.review_html(br.blind_rows(payload["cases"]))
    assert "レビュー者ID" in html and "118578537" not in html
    out = br.import_judgements(
        '{"r1": {"c1": "correct"}, "r2": {"c1": "correct"}}', "json")
    assert out["agreement"]["status"] == "measured"
    try:
        br.import_judgements('{"r1": {"c1": "bogus"}}', "json")
        raise AssertionError("vocabulary must be enforced")
    except ValueError:
        pass
    try:
        br.import_judgements(
            "case_id,reviewer_id,judgement\nc1,r1,correct\n"
            "c1,r1,incorrect\n", "csv")
        raise AssertionError("conflicting duplicates must be rejected")
    except ValueError:
        pass


def test_quick_variant_cap_raised_generally():
    from global_library_mcp.expansion import _MODE_CAPS
    assert _MODE_CAPS["quick"] == 5
    assert _MODE_CAPS["standard"] == 8 and _MODE_CAPS["deep"] == 14


def test_claim_quantity_prefers_non_calendar_and_units():
    from global_library_mcp.research import structure_claim
    c = structure_claim("1890年に横浜の発電所は40キロワットを発電した。")
    assert c.quantity["value"] == 40.0
    assert c.quantity["unit"] == "キロワット"
    assert c.object == "40キロワット" and c.predicate == "発電した"
    c2 = structure_claim("発電所は明治30年に完成し、出力は120キロワットだった")
    assert c2.quantity["value"] == 120.0
    assert c2.subject == "発電所"
    c3 = structure_claim("明治時代の日本で水力発電所が建設された")
    assert c3.quantity is None  # a year alone is not a quantity


def test_claim_english_year_and_power_unit():
    from global_library_mcp.research import structure_claim
    c = structure_claim("The mill produced 40 kW in 1890.")
    assert 1890 in c.time["years_mentioned"]
    assert c.quantity["unit"] == "kW"


def test_stage3_fixture_all_fields_measured():
    sys.path.insert(0, str(ROOT / "eval"))
    import b12_stage3_quality as q
    payload = json.loads((ROOT / "eval/b12-stage3-claim-fixtures.json")
                         .read_text())
    m = q.measure(payload["cases"])
    assert m["fields_without_labelled_cases"] == []
    assert m["original_statement_preservation_rate"] == 1.0
    assert m["per_field_rate"]["year"] == 1.0
    assert m["per_field_rate"]["quantity"] == 1.0
    assert m["per_field_rate"]["unit"] == 1.0
    # the one subject miss is a place-qualified verbatim span,
    # recorded honestly rather than relabelled
    assert m["per_field_counts"]["subject"] == {"hit": 8, "of": 9}
