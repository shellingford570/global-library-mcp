"""b12 Stage 3 (section 18): entity-identifier enrichment overlay
for the b11 evaluation set.

The frozen ``eval/b11-cases.json`` is NOT modified: its expected
labels, provenance counts and SHA-256 stay exactly as released.
This script builds an OVERLAY (``b12-stage3-entity-enrichment.json``)
that assigns entity identifiers to cases only where an authority
source confirms the identity, and a coverage report
(``b12-stage3-coverage.json``) that re-measures assignment rates
with the overlay applied in memory.

Confirmation basis (recorded per author in
``b12-stage3-lobid-verification.json``, live lobid.org GND checks
2026-11-29, 31 requests, all HTTP 200):

- 6 authors were already authority_source_supported in b11
  (Marx, Descartes, Spencer, Adam Smith, Hugo, Nishida).
- 10 authors carried a GND id in the project lexicon; each id was
  verified by a DIRECT lobid record fetch whose preferredName and
  dateOfBirth year match the lexicon entry (Kant, Charles Darwin,
  Erasmus Darwin, Max Weber, Alfred Weber, Rousseau, Newton,
  Soseki, Fukuzawa, Ogai).
- 7 authors were ``unresolved`` in b11 because the earlier
  exact-name search method did not confirm them.  A lobid search
  followed by a direct fetch of the birth-year-matching candidate
  now confirms each of them (Einstein 118529579, Hegel 118547739,
  Goethe 118540238, Nietzsche 118587943, Herschel 118703897,
  Dostoevsky 118527053, Tolstoy 11864291X).  Their b11 ``expect``
  (gnd: None, "must not be asserted") is a frozen label and is NOT
  rewritten; the overlay records the new confirmation separately
  and the divergence is disclosed in docs/b12-stage3.md.

Case-level assignment rules (deterministic, dataset-internal):
- persons: from ``expect.author`` matched against lexicon name
  forms of a VERIFIED author; from ``expect.known_work`` via the
  lexicon work's author; from the work slug of
  original/edition cases via the lexicon work's author.
- works: from ``expect.known_work`` matched to a lexicon work by
  original title, a translated title, or an original-title prefix;
  from dataset work slugs (marx-kapital, kant-kritik, ...) mapped
  to lexicon work ids; edition slugs map to their work.
- concepts: only exact slug -> concept-id suffix matches
  (steam_engine, railway, printing, telegraph).  Slugs with no
  exact lexicon concept (sericulture, vaccination, textile_mill,
  lighthouse, canal, hydroelectric) stay UNASSIGNED - no guessing.
- documents: edition slugs are the dataset's own edition-level
  identifiers, assigned as document identifiers for edition cases.
- source_families: cases gaining a verified person gain "gnd",
  following the b11 pattern for GND-backed cases.

Anything not matched by these rules stays unassigned.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKED_AT = "2026-11-29"

# author_id -> GND, confirmed as described in the module docstring.
VERIFIED_GND = {
    "author:marx": "118578537", "author:descartes": "118524844",
    "author:spencer": "118616080", "author:smith-adam": "118615033",
    "author:hugo": "118554654", "author:nishida": "118588230",
    "author:kant": "118559796", "author:darwin": "118523813",
    "author:darwin-erasmus": "118671049", "author:weber-max": "118629743",
    "author:weber-alfred": "118765787", "author:rousseau": "118603426",
    "author:newton": "118587544", "author:soseki": "118785737",
    "author:fukuzawa": "118952633", "author:ogai": "118736957",
    "author:einstein": "118529579", "author:hegel": "118547739",
    "author:goethe": "118540238", "author:nietzsche": "118587943",
    "author:herschel": "118703897", "author:dostoevsky": "118527053",
    "author:tolstoy": "11864291X",
}

WORK_SLUGS = {
    "marx-kapital": "work:das-kapital", "smith-wealth": "work:wealth-of-nations",
    "hugo-miserables": "work:les-miserables", "kant-kritik": "work:kritik-reinen-vernunft",
    "darwin-origin": "work:origin-of-species", "rousseau-contrat": "work:contrat-social",
    "goethe-faust": "work:faust", "dostoevsky-crime": "work:crime-and-punishment",
    "tolstoy-war": "work:war-and-peace", "newton-principia": "work:principia",
}
EDITION_WORK = {
    "kant-kritik": "work:kritik-reinen-vernunft",
    "darwin-origin": "work:origin-of-species",
    "newton-principia": "work:principia", "goethe-faust": "work:faust",
}
CONCEPT_SLUGS = {"steam_engine": "concept:steam-engine",
                 "railway": "concept:railway", "printing": "concept:printing",
                 "telegraph": "concept:telegraph"}


def build_overlay() -> dict:
    dataset = json.loads((ROOT / "eval/b11-cases.json").read_text())
    lex = json.loads((ROOT / "src/global_library_mcp/data/"
                      "search_lexicon.json").read_text())
    name_to_author: dict[str, str] = {}
    for a in lex["authors"]:
        if a["author_id"] in VERIFIED_GND:
            for forms in (a.get("names") or {}).values():
                for n in forms:
                    name_to_author[n] = a["author_id"]
    works = {w["work_id"]: w for w in lex["works"]}

    def work_by_title(title: str) -> str | None:
        for wid, w in works.items():
            titles = [w["original_title"]] + [
                t for ts in (w.get("translated_titles") or {}).values()
                for t in ts]
            if title in titles or any(
                    t.startswith(title) for t in titles if len(title) >= 10):
                return wid
        return None

    overlay_cases = []
    for c in dataset["cases"]:
        exp = c.get("expect") or {}
        add = {"persons": [], "works": [], "concepts": [],
               "documents": [], "source_families": []}
        basis = []
        person = None
        if isinstance(exp.get("author"), str):
            person = name_to_author.get(exp["author"])
            if person:
                basis.append(f"expect.author {exp['author']!r} is a name "
                             f"form of GND-verified {person}")
        work_id = None
        if isinstance(exp.get("known_work"), str):
            work_id = work_by_title(exp["known_work"])
            if work_id:
                basis.append(f"expect.known_work {exp['known_work']!r} "
                             f"matches lexicon {work_id}")
                if person is None:
                    person = works[work_id]["author_id"]
                    if person not in VERIFIED_GND:
                        person = None
        if isinstance(exp.get("work"), str) and exp["work"] in WORK_SLUGS:
            work_id = WORK_SLUGS[exp["work"]]
            basis.append(f"dataset work slug {exp['work']!r} = {work_id}")
            if person is None:
                cand = works[work_id]["author_id"]
                person = cand if cand in VERIFIED_GND else None
        if isinstance(exp.get("edition"), str):
            slug = exp["edition"]
            add["documents"] = [f"edition:{slug}"]
            basis.append(f"dataset edition identifier {slug!r}")
            for prefix, wid in EDITION_WORK.items():
                if slug.startswith(prefix):
                    work_id = wid
                    if person is None:
                        cand = works[wid]["author_id"]
                        person = cand if cand in VERIFIED_GND else None
                    break
        if isinstance(exp.get("concept"), str) and exp["concept"] in CONCEPT_SLUGS:
            add["concepts"] = [CONCEPT_SLUGS[exp["concept"]]]
            basis.append(f"concept slug {exp['concept']!r} exact-matches "
                         f"{CONCEPT_SLUGS[exp['concept']]}")
        if person:
            add["persons"] = [person]
            add["source_families"] = ["gnd"]
        if work_id:
            add["works"] = [work_id]
        if any(add.values()):
            overlay_cases.append({
                "case_id": c["case_id"], "add_entities": add,
                "basis": basis,
                "authority": ({"author_id": person,
                               "gnd": VERIFIED_GND[person],
                               "source_url": f"https://lobid.org/gnd/"
                                             f"{VERIFIED_GND[person]}.html",
                               "checked_at": CHECKED_AT,
                               "checked_fields": ["preferredName",
                                                  "dateOfBirth"]}
                              if person else None)})
    return {"overlay_for": "b11-research-validation",
            "dataset_sha256": dataset["sha256"],
            "created": CHECKED_AT,
            "method": "see eval/b12_stage3_enrichment.py docstring",
            "case_count": len(overlay_cases), "cases": overlay_cases}


def coverage_with_overlay() -> dict:
    import sys
    sys.path.insert(0, str(ROOT / "eval"))
    import b11_grouped_splits as gs
    dataset = json.loads((ROOT / "eval/b11-cases.json").read_text())
    overlay = build_overlay()
    by_id = {o["case_id"]: o["add_entities"] for o in overlay["cases"]}
    enriched = []
    for c in dataset["cases"]:
        e = {k: list(v) for k, v in (c.get("entities") or {}).items()}
        for kind, vals in (by_id.get(c["case_id"]) or {}).items():
            for v in vals:
                if v not in e[kind]:
                    e[kind].append(v)
        enriched.append({**c, "entities": e})
    kinds = ("persons", "works", "concepts", "documents", "source_families")
    total = len(enriched)
    per_kind = {}
    for kind in kinds:
        n = sum(1 for c in enriched if c["entities"].get(kind))
        per_kind[kind] = {"assigned_cases": n,
                          "assignment_rate": round(n / total, 4),
                          "unassigned_cases": total - n}
    ungroupable = sum(1 for c in enriched
                      if not any(c["entities"].get(k) for k in kinds))
    splits = gs.assign(enriched)
    return {"dataset": "b11-research-validation + b12-stage3 overlay",
            "total_cases": total, "per_kind": per_kind,
            "ungroupable_cases": ungroupable,
            "groupable_cases": total - ungroupable,
            "cross_split_entity_overlap_among_assigned":
                splits["cross_split_entity_overlap"],
            "split_case_counts": {k: v["case_count"] for k, v in
                                  splits["splits"].items()},
            "note": "rates are for the frozen b11 set with the "
                    "Stage 3 overlay applied in memory; the frozen "
                    "file itself is unchanged"}


def main() -> None:
    overlay = build_overlay()
    (ROOT / "eval/b12-stage3-entity-enrichment.json").write_text(
        json.dumps(overlay, ensure_ascii=False, indent=1))
    cov = coverage_with_overlay()
    (ROOT / "eval/b12-stage3-coverage.json").write_text(
        json.dumps(cov, ensure_ascii=False, indent=1))
    print("overlay cases:", overlay["case_count"])
    print(json.dumps(cov, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
