# Implementation status

Last updated: 2026-11-29 (branch `feat/research-agent-b12`, b12 Stage 6 / release).

## b12 Stage 6 addendum (2026-11-29)

- Version 1.0.0b12. Developer self-review completed (NOT an
  independent human security audit): plan/task/artefact
  forgery, fake independence review ids, rights reflection
  into graph/report/export/agent results, agent and graph
  resource caps, and unverified-data promotion were probed;
  no P0/P1 defect was found; 6 new regression pins in
  tests/test_b12_stage6.py. See docs/b12-release-review.md.
- NLI note corrected from b11: the specified model WAS
  acquired in b12 Stage 2 under the stated conditions and
  evaluated locally; it remains shadow-only and excluded
  from defaults (accuracy 0.7714 / 35, false-support 0.1818).

## b12 Stage 4-5 addendum (2026-11-29)

- Library capability table for all 31 registry entries:
  docs/library-capabilities.md (+ .json), generated from
  libraries.yaml by eval/generate_library_capabilities.py;
  13 implemented, 8 with some live-verified capability;
  registration is not full support.
- Minimal upstream recheck (2026-11-29): NDL page API still
  HTTP 500, Finna 403, Gallica 403, Digi unreachable,
  KB :image 404, lobid GND 200. See docs/b12-stage4-5.md.
- Research UI completed: agent tab (Stage 1 plan API) and
  settings tab added; mandatory agent Playwright journey
  in CI. Search 17 / workspace 6 / research 1 / agent 1.
- Zotero: real-app verification NOT done - the official
  7.0.11 binary cannot load on this VM (missing libXtst;
  installing needs admin rights, out of scope). Format
  checks 13/13 only. Evidence in docs/b12-stage4-5.md.
Labels: **implemented** = code exists; **verified** = exercised against the real
service or a full local test; **not implemented** = absent by design or pending.

## Research Validation & Knowledge Synthesis (b11)

| Area | Status | Notes |
|---|---|---|
| Artefact/evidence trust boundaries | implemented, verified | Schema v5 research_artefacts table; registry-issued evidence tokens; forged promotions 0 (docs/b11-b10-regression-hardening.md) |
| b11 evaluation set | implemented | 294 cases, section-19 provenance, grouped splits overlap 0; human evaluation 0 (docs/b11-dataset-design.md) |
| Human review package | implemented, unused | Blind CSV + local HTML; agreement unmeasured - no reviewers (docs/b11-human-review.md) |
| NLI | design only (b11); acquired + shadow-evaluated in b12 | b11: no model downloaded. b12 Stage 2 supersedes: specified model acquired under conditions, shadow-only, excluded from defaults (docs/b12-stage2-nli.md) |
| Evidence Graph | implemented, verified | Trusted inputs only, rebuilt per read, caps 2000/5000 (docs/b11-evidence-graph.md) |
| Synthesis + reports | implemented, verified | Template-based; Markdown+JSON reports with reproducibility fields (docs/b11-research-report.md) |
| Research Web API/UI | implemented, verified | Workspace boundary; real-HTTP journey tests (docs/b11-workspace-integration.md) |
| Final-review hardening | implemented, verified | Evidence-derived refs with caps/bindings, reviewed-record independence, recursive artefact schemas, rights sequence (schema v6), graph/report rebuild, research API completion, process-wide MiniLM gate; docs/b11-final-review.md |
| Split identifier coverage | measured, low | persons 4.42% / works 0% / concepts 0% / documents 0% / source families 4.42% of 294 cases; 281 ungroupable (eval/b11-split-coverage.json) |
| Scale | measured | 10,000 docs / 30,000 citations / 1,000 artefacts: graph 3.0 s, report 20.8 s, RSS 375.6 MB on this VM class (eval/b11-perf-final.json) |
| Zotero real-app verification | NOT done | Additional-approval item since b7; format checks 13/13 only |

## Advanced Research Intelligence (b10)

| Capability | Status | Notes |
|---|---|---|
| b9 residual-risk hardening | implemented, verified | Consent expiry at send/return, per-class consent, send-level library binding, budget ledger, per-user session caps, typed projections, reference-host allowlists, identity states, consent-file hardening; docs/b10-b9-regression-hardening.md |
| Multilingual allocation + routing | implemented, verified (simulation) | Legacy allocation adopted; simulation routing aligned with production; b6 fixed 0.9167 / challenge 1.0000 |
| AuthorityResolver | implemented, verified | Local lexicon + lobid GND / Wikidata clients (opt-in live); GND ids live-verified for 10 authors; VIAF implemented, live-blocked, off by default; zero false verifications on the b10 dataset |
| Lexical search (TF-IDF) | implemented, verified | lexical.py; whole-corpus R@10 0.7286 (fixed corpus) |
| Local semantic search | implemented, opt-in | paraphrase-multilingual-MiniLM-L12-v2 ONNX quint8 (127 MB, Apache-2.0, pinned revision); whole-corpus R@10 1.0000 fixed; never feeds admission |
| ResearchRanker | implemented, opt-in, NOT default | Hybrid comparison mixed (nDCG up, Recall@5 down); GLM_RESEARCH_RANKER=1 with ranking reasons |
| Adaptive search planning | implemented, verified | Standard-mode adaptive stop on strict title-tier match; attempts 22.9 -> 22.1 on fixture eval |
| Structured questions/claims | implemented, verified | research.py; candidate-level mapping only; unadmitted candidates never assessed |
| Contradiction candidates | implemented, verified | Rule-based pair classification; no confirmed state exists; document vs independent counts separated |
| Workspace b10 artefacts | implemented, verified | Versioned JSON envelopes in notes; no schema change; progress + candidate graph |
| Zotero compatibility | format-verified only | 13/13 format checks on synthetic records; Zotero app absent - real import NOT verified |
| NLI | not implemented | Second model needs separate approval; rule-based mapping is the shipped behaviour |
| ChatGPT connection / tunnel / DNS pinning | not performed / not implemented | Unchanged b9 blockers; separate approval required |

## External MCP Readiness (b9)

| Capability | Status | Notes |
|---|---|---|
| external-research profile | implemented, verified locally | Separate FastMCP server; 5 allowlisted tools verified at startup (final review reduced 9 -> 5); full 15 / research 14 unchanged |
| search / fetch (OpenAI shape) | implemented, verified locally | Typed projections; no raw fields; offset pagination (continuation tokens removed in the final review) |
| External document/page ids | implemented, verified | Versioned strict tokens over (library_id, record_id) |
| External transfer rights policy | implemented, verified | Independent of workspace policy; matrix for 13 adapters; full text/binaries never; excerpts default-off |
| OAuth 2.1 resource-server validation | implemented, verified with a synthetic AS | JWKS/iss/aud/exp/scopes via PyJWT; RFC 9728 PRM + 401 challenge over real HTTP; NOT a production IdP |
| Consent / budgets / isolation | implemented, verified | Server-side consent; per-user budgets, concurrency, deadlines; per-user caches/ledgers |
| Audit log / kill switch / revocation | implemented, verified | Pseudonymised, no research content; GLM_EXTERNAL_DISABLED |
| doctor CLI | implemented, verified | No-network diagnostics; --live is opt-in |
| Secure MCP Tunnel | **not created** | Runbook only (docs/secure-mcp-tunnel.md); separate approval required |
| ChatGPT connection | **not performed** | Official research: full MCP for Business/Enterprise-Edu, Pro read/fetch, Plus unconfirmed; docs/b9-openai-compatibility.md |
| Workspace from external profile | unreachable by construction | Import-boundary + canary tests |

## Global Coverage II (b8)

| Capability | Status | Notes |
|---|---|---|
| Stage 0 rights trust model | implemented, verified | Imported/restored claims never permit excerpts; restore quiescence + downgrade; schema v3; docs/b8-b7-regression-hardening.md |
| Finna adapter | implemented, fixture-verified | Search/detail/rights; live blocked by a bot challenge (403) from the server network - NOT live-verified; docs/finna-integration.md |
| NLF Digi adapter | implemented, fixture-verified | OAI identity, ALTO OCR, image verification, in-document search; host unreachable from this network - NOT live-verified; docs/finland-national-library-integration.md |
| Finna -> Digi handoff | implemented, fixture-verified | Exact host + binding path grammar; ambiguity refused; docs/provider-handoff.md |
| KB / Delpher adapter | implemented, live-verified for search and ARTICLE OCR fetch (title correspondence only) | SRU + resolver; final review: verified_mapping is always false (the OCR payload carries no article identifier), page identity and original image unverified; :image answered 404 live; docs/b8-final-review.md §2 |
| Japan Search adapter | implemented, live-verified (search, detail) | SPARQL fixed template + JSON-LD; accessInfo licence/restrictions; NDL pid handoff candidate |
| DPLA adapter | implemented, authentication-pending | No key issued (not approved); calls state authentication_required; docs/dpla-integration.md |
| BNE / ONB-ANNO | research only | BNE: SPARQL + CC0 confirmed. ANNO: no official API exists |
| fi/sv/nl multilingual | implemented, verified | Language normalisation fi/sv; 18 concepts gained fi/sv/nl labels + independence concept (all unverified); translation interleave fix |
| Registry | 31 entries | 13 adapters; counts in docs/b8-global-coverage-ii.md - registry size is not a usable-library count |

## Research workspace (b7)

| Capability | Status | Notes |
|---|---|---|
| SQLite store (schema v1) | implemented, verified | stdlib sqlite3; WAL; FK on; future-schema DBs refused untouched; docs/workspace-database-schema.md |
| Projects / documents / citations | implemented, verified | Server-side save snapshots; client-supplied verified flags never trusted; verbatim excerpt check + SHA-256 |
| Notes / history / comparisons | implemented, verified | History opt-in only; comparisons keep semantic_status not_checked |
| Tags / collections / local search | implemented, verified | NFKC+casefold substring search; FTS5 evaluated and not adopted (CJK tokenisation) |
| Rights policy for storage | implemented, verified | Excerpts only for permissive categories; full text and images never stored; docs/workspace-rights-policy.md |
| Exports (BibTeX/RIS/CSL/Markdown/JSON) | implemented, verified | BibTeX parsed by independent bibtexparser in checks; no real Zotero import performed |
| Import / backup / restore | implemented, verified | Strict validation, id remapping, single-transaction rollback; online backup API |
| Workspace web security | implemented, verified | Loopback-only, Host/Origin checks, per-process CSRF token, body caps; docs/workspace-security.md |
| MCP workspace tools | not implemented | By design in b7; MCP (full 15 / research 14) has no workspace access |
| Docker workspace mode | not verified | Search-only Docker mode unchanged; workspace defaults off in Docker |

## Multilingual discovery (b6)

| Capability | Status | Notes |
|---|---|---|
| Discovery language model | implemented, verified | discovery.py; separate from admission analysis; unknown for short proper nouns |
| Search lexicon | implemented | 98 entries (61 concepts / 22 authors / 15 works); validated loader; sources + verification status per entry |
| Query expansion | implemented, verified | Typed/reasoned/capped variants; ambiguous authors skipped with reasons; user-disableable |
| Language routing | implemented, verified | Only when libraries are not user-pinned; ID-only libraries never keyword-searched |
| Work/author resolution | implemented, verified | Candidate links with basis; author-mismatch and shared-surname refusals; no merging |
| DDB -> BSB handoff | implemented, live-verified | Official-URN extraction + provider check; strict BSB checks decide at fetch |
| LoC newspaper issue discovery | implemented, live-verified | LoC search API, structural issue ids, title anchor required |
| Structured filters | implemented | Local application to fetched candidates, reported with metadata-missing counts |
| Multilingual comparison | implemented | dictionary_concept_overlap; semantic_comparison always not_checked |
| Fixture evaluation | implemented | eval/b6_eval.py; agent-assigned proxy labels; ablation in docs/b6-evaluation.md |

## Core pipeline

| Capability | Status | Notes |
|---|---|---|
| Cross-library catalog search | implemented, verified | LoC, NDL, Internet Archive, DDB live-verified 2026-11-22; Gallica blocked by upstream 403 from the verification network; Europeana needs an API key |
| Library registry (`libraries.yaml`) | implemented | Per-library capabilities, auth, rights, verification state |
| In-document (page) search | implemented (NDL, Internet Archive) | NDL via Page API; IA via local search over the item's public djvu OCR |
| Page OCR retrieval | implemented (NDL, IA), verified | NDL Book/Page APIs; IA djvu.xml by leaf (djvu.txt fallback). Gallica page text implemented via texteBrut but NOT live-verified (upstream 403) |
| Evidence model + OCR quality gate | implemented, verified | `Evidence` records; quality is a screening heuristic, not a correctness proof |
| Verified evidence collection | implemented, verified | `LibraryService.collect_evidence`, MCP tool `get_verified_evidence`, Web `/api/evidence` |
| Candidate pool + bibliographic ranking (Phase 6) | implemented, verified | All query variants run; series dedupe; ranking by title families, metadata match, query multiplicity (`rank_candidates`) |
| Staged document fetching (Phase 6) | implemented, verified | Wave 1 screens up to max_documents+6 candidates x2 pages, wave 2 deepens partially relevant documents (incl. adjacent pages), wave 3 extends to deeper candidates |
| Page kinds + document-union promotion (Phase 6) | implemented, verified | `classify_page_kind` (front_matter/photo_plate/table/body); union promotion when one document's pages jointly cover all concept families under era + non-contradiction guards |
| Semantic / temporal screening (Phase 5, maintained Phase 6) | implemented, verified | Rule-based stance checker + temporal anchoring; onset detection per sentence; year-gated anchor inheritance; `GLM_SEMANTIC_EMBED_MODEL` attaches the embedding checker as a signal (model itself unverified in this environment) |
| English question analysis (Phase 6) | implemented, verified live | Content-word phrases, word-century/decade/era-name dates; IA and NDL both yield evidence for the reference questions |
| Evidence admission rule (Phase 7) | implemented, verified | `admission_decision` governs direct/promotion/union paths: era answers need anchored assertions; mentions never ground era answers; structured promotion record on every admitted page |
| Numeric binding (Phase 7) | implemented, verified | Kanji/Arabic quantity values; a numeric claim needs the value bound to the asked target; table-only values unverified (`numeric.py`) |
| Page kinds v2 + usage policy (Phase 7) | implemented, verified | index/colophon/admin_list/title_page/damaged added; bibliographic questions may use title/colophon, structure questions front matter |
| Search cache (Phase 7) | implemented, verified | Per-instance bibliographic cache + substring-variant dedupe (`cache_stats`) |
| Original verification | implemented (NDL IIIF, IA), verified | NDL: manifest/canvas/image checks. IA: metadata/access/djvu/page-range/OCR/image checks. Gallica IIIF verification implemented, not live-verified |
| Evidence-grounded answers | implemented, verified with mock provider | Real LLM is optional and disabled by default; citations whitelist-validated twice (provider and service layer) |
| Insufficient-evidence handling | implemented, verified | Status `insufficient_evidence`; no answer is produced from bibliographic data alone |
| Web UI (search + answers + evidence) | implemented, verified | Citation chips jump to evidence cards; inline IIIF verification; JA/EN toggle; claim support badges; IIIF image previews; query-language hint; document comparison view |
| Claim-level grounding screening | implemented, verified with mock provider | Per-claim support status (lexical screening + date-token checks + material numeric check); not a semantic proof |
| Evidence states + stage log (Phase 8-B) | implemented, verified | Per-page states (discovered / accessible / source_verified / relevant_candidate / supporting_passage / assessed_evidence / rejected_for_answer) with plain-language rejection reasons; per-stage outcome log on every collect |
| Passage extraction (Phase 8-C) | implemented, verified | Verbatim, char-located passages with context, era anchors, stance cues; `verify_quote` re-checks quotations against the fetched OCR (`passages.py`) |
| Research-materials mode (Phase 8-D) | implemented, verified | Same pipeline as answer mode (no duplicate calls); candidates presented as candidates with not-admitted reasons; MCP tool + `/api/materials` + Web UI mode |
| NLI checker interface (Phase 8-E) | implemented, model unverified here | Hypothesis-based (`nli.py`); verdict is an auxiliary signal, never an approval; load attempted once with a hard timeout - transformers/weights unavailable in this environment, recorded `not_checked` |
| Gold passage dataset (Phase 8-F) | implemented | `eval/gold-passages.json`: pipeline-admitted supporting passages + frozen Phase 7 must-reject fixtures, dev/eval split, agent-verified (no human-expert claim) |
| Real-LLM evaluation readiness (Phase 8-G) | implemented, not run | `llm_budget.BudgetPlan` guard (key, opt-in, priced model, estimate <= cap, --approve) + `eval/real_llm_run.py`; blocks with reasons and makes no call otherwise |
| Structured claims + partial answers (Phase 8-H) | implemented, verified with mock provider | claim_id / passage links / temporal scope / numeric values / support status / limitations; unverifiable claims are removed and the verified remainder is published as `answered_partial` |
| Request budget + circuit breaker (Phase 8-I) | implemented | `GLM_REQUEST_BUDGET` caps fetch waves; budget-limited insufficiency is worded as 'not confirmed within the budget'; per-library circuit breaker; FIFO-bounded search cache |
| Question understanding | implemented (Phase 4) | Rule-based analysis: core concepts vs generic terms, era (incl. era-year conversion), region, intent, structured requirements; no LLM required |
| Relevance gate | implemented (Phase 4), live-evaluated | Per-page relevance screening (relevant / partially_relevant / irrelevant / uncertain) with reasons, separate from the OCR quality gate; only `relevant` pages ground answers, the rest are shown as related reference material |
| Answer withholding | implemented (Phase 4) | Answers are withheld when a screened claim is unsupported/conflicting (`answer_withheld`), and refusals name the missing core concepts with related documents attached |
| Answer-quality evaluation | implemented, Phase 4 runs done | 70-question dataset + fixture suite + runner in `eval/`; before/after results and failure analysis in `docs/evaluation.md` |
| Document comparison | implemented, verified | `compare_documents` (MCP + Web): aspect rows over verified pages, shared/unique terms, gaps, era notes |
| Web API rate limiting | implemented | Per-IP sliding window, 120 req/min default (`GLM_RATE_LIMIT_PER_MINUTE`), 429 on excess |
| MCP server | implemented | Tools listed in README.md |

## Adapters

| Library | Search | In-document | OCR pages | IIIF verify | Live status (2026-11-22) |
|---|---|---|---|---|---|
| NDL (JP) | yes | yes | yes | yes | verified end-to-end |
| Library of Congress (US) | yes | no | no | no | search verified |
| Internet Archive | yes | yes | yes (djvu.xml) | yes (non-IIIF checks) | page evidence live-verified 2026-11-22 (Phase 3) |
| DDB (DE) | yes | no | no | no | search verified |
| Gallica / BnF (FR) | yes | no (no official API) | yes (texteBrut) | yes (IIIF) | implemented but upstream 403 from verification network; NOT live-verified |
| Europeana (EU) | yes | no | no | no | awaiting `EUROPEANA_API_KEY` |
| All other registry entries | no | no | no | no | research only (see `libraries.yaml`) |

## Not implemented

- Page-level evidence for non-NDL libraries (Gallica ALTO / IIIF Content Search is the
  most promising next step; Internet Archive full-text endpoints are another).
- Printed-page-number resolution for NDL pages (the Page API does not expose it; the
  field stays `unknown` rather than guessed).
- Cross-document comparison beyond two documents' token contrast (LLM-assisted synthesis with per-claim citations) — the deterministic `compare_documents` exists; interpretive synthesis does not.
- Vector search / embeddings (deliberately out of scope for this design).
- Any production deployment.

## b5 addendum (2026-11-25) — Global Coverage candidate

- BSB/MDZ: adapter implemented and live end-to-end verified
  (IIIF manifest, per-page hOCR, original image, proven page
  mapping, per-item manifest rights). ID-addressed: MDZ
  publishes no keyword search API. In-document search is
  bounded (20 pages) with explicit coverage.
- LoC: Chronicling America newspaper page OCR implemented and
  live verified (issue JSON segments + text-services full
  text + IIIF image info). General LoC remains bibliographic.
- e-rara: OAI-PMH metadata-by-ID adapter implemented and live
  verified; search and page OCR unsupported (no official
  interfaces confirmed). The OAI endpoint intermittently
  returns 503 (observed 2026-11-25, recovered minutes later).
- Shared IIIF module (Presentation v2/v3, ALTO, hOCR) in
  `iiif.py`; transport refuses unsupported content-encodings,
  treats truncated compressed streams as errors, and follows
  adapter redirects only within the same registrable domain.
- Registry: 25 entries; duplicate YAML keys are now refused by
  the loader; implemented libraries carry per-capability
  statuses. Adapters: 8. Page-OCR live-verified institutions:
  NDL, Internet Archive, BSB/MDZ, LoC (newspapers only).
- Details: docs/b5-global-coverage.md,
  docs/b5-live-verification.md, docs/library-coverage-roadmap.md.

## b5 final-review addendum (2026-11-26)

The external review of the first b5 candidate found real
defects (weak BSB/LoC mapping checks, an SSRF surface on
upstream URLs, BSB results invisible to the service pipeline,
a Retry-After extension gap, and a multi-member gzip loss
bug). All were reproduced, fixed and pinned by 63 new
regression tests (pytest 309 total, Playwright 15). Live
re-verification under the strict rules: BSB 7 pages / 3 items
with every check true and real-image verification on 2 items;
LoC Chronicling America 2 issues with full verification;
e-rara identity-checked. Full record:
docs/b5-final-review.md. Capability counts: registry 25,
adapters 8, keyword-searchable 6, ID-addressed 2, page-OCR
live-verified institutions 4 (NDL, IA, BSB, LoC newspapers).

---

## Final-review addendum (2026-11-28)

This document describes the b10 candidate as submitted in
PR #21 (head `dc8d794`). The external final review reproduced
defects in several of the areas covered here; the fixes,
re-measurements and corrected claims are recorded in
`docs/b10-final-review.md`, which supersedes this document
wherever the two disagree (notably: semantic search is now
wired into the real service path as an opt-in ranking mode;
`authority_verified` can no longer be reached from the local
lexicon alone; editions are candidates; independent-source
counting was replaced; the Docker CI job is fixture-mandatory
with the live smoke separated as an informational job).
