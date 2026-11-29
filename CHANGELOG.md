# Changelog

## 1.0.0 — Stable Research Edition

- First stable release of the 1.0.0 line. No new features over
  v1.0.0rc1: version bump, final regression (§42) and the
  20-condition release gate (§43) recorded in
  docs/v1-release-gate.md.
- Cross-library search across 31 registered libraries,
  multilingual discovery, original-text verification, citation
  generation, research workspace with evidence trust states,
  local semantic search, authority candidates, Evidence Graph,
  research agent with budgets and stop conditions, investigation
  plans, counter-evidence search and cited research reports.
- Honest scope: NLI remains shadow-only (measured Accuracy
  0.7714 / 35, false-support rate 0.1818); Zotero integration is
  format-verified only (no real-app verification); the external
  MCP profile stays experimental and is not for production use
  (no DNS pinning, no production IdP, ChatGPT Plus route
  unconfirmed, real-library text transfer disabled by
  construction). Linux is the only measured OS; Docker could
  not be run in the verification environment (CI job result
  used instead); macOS/Windows are documented but unverified
  on real machines. Paid API calls: 0.

## 1.0.0rc1 — Release candidate: verification, security, packaging

- Phase B first half (§28/§29/§33/§34): real-path
  verification of every feature class, final research
  scenarios A–L, final performance at 10,000 documents
  (graph 291 ms / progress 18.5 ms / report 4.7 s / RSS
  189 MB — all targets met; the progress path was rebuilt
  to a lightweight aggregation), and data-protection checks
  (WAL, 0600 permissions, symlink refusal, migration from
  pre-v5 shapes, future-schema refusal). Record:
  docs/rc1-verification.md.
- Phase B second half (§30–§32, §35–§38): final security
  review (developer self-review, not an independent audit).
  Fixes: uniform XML DTD/entity refusal across all upstream
  parsers (`xmlsafe`); dotted alternate-IP encodings
  (0x7f.0.0.1, 0177.0.0.1) refused by URL validation;
  `sanitize_error` now also redacts Bearer tokens and
  key=value credentials outside URLs. Negative tests:
  tests/test_rc1_security_review.py. Dependency audit
  (pip-audit): no vulnerabilities in runtime dependencies;
  findings only in the venv's own pip and dev-only pytest.
  Record: docs/rc1-security-review.md.
- Packaging fix (§35): the wheel did not contain
  `libraries.yaml`, so an installed web/MCP server could not
  resolve the registry outside a source checkout. The wheel
  now force-includes it as package data and both servers
  resolve it via `default_registry_path()` (env override
  `GLM_LIBRARIES_YAML`). Re-verified in a clean venv: CLI,
  doctor, web health + library list, MCP stdio (15 tools).
  Record: docs/rc1-packaging.md.
- MCP client guide re-checked against official vendor docs
  (2026-11-29): ChatGPT's current Plugins flow documented;
  the Plus route remains **unconfirmed** because OpenAI's
  Help Center and developer guide do not agree; ChatGPT is
  still not connected and no tunnel was created.
- Documentation completed for the 1.0.0 line (installation,
  user / research-agent guides, rights policy, privacy,
  model guide, limitations, troubleshooting, migration,
  backup-and-restore, SUPPORT.md, CITATION.cff,
  .env.example) and nine UI screenshots from fixture
  upstreams + synthetic data (docs/screenshots/).
- Regression at rc1 close: see docs/rc1-packaging.md /
  docs/finalization-status.md. Paid API calls: 0.

## 1.0.0b12 — Research Agent & Investigation Orchestration

- Stage 0: admitted state is no longer generated from a saved
  citation alone (a re-verifiable evidence chain is required);
  independence requires a registered server-side review
  (caller assertions stay user_asserted); Evidence Graph /
  store large-scale rebuild (bulk reads, build budget 20000,
  scoped builds, cancellation): 10,000 documents / 30,000
  citations / 1,000 artefacts — graph about 0.34 s, report
  about 6.9 s, RSS about 190 MB; research-tab aggregation API.
- Stage 1: local research orchestrator (schema v7 plan/task
  tables, server-managed execution state and budget ledger,
  one shared HttpBudget per investigation, mode ceilings,
  runaway guards, counterevidence, gap analysis with
  existence="unconfirmed" suggestions, injection screening,
  integrated report refusing definitive conclusions without
  candidate support) with plan API and, in Stage 5, agent and
  settings UI tabs plus a mandatory agent Playwright journey.
- Stage 2: the specified NLI model was acquired under the
  stated conditions (hash-verified, local CPU only, never
  committed) and evaluated on 35 cases: accuracy 0.7714,
  false-support rate 0.1818. Decision: shadow-only, excluded
  from the default configuration.
- Stage 3: GND-verified entity enrichment overlay for the
  frozen b11 set (persons 27.55% after overlay; frozen dataset
  untouched); blind review package formalised (human
  evaluation still 0); Quick variant cap 3 to 5 (service
  Quick Recall@10 0.4667 to 0.5333; individual case F14
  regressed 0.333 to 0.0, disclosed); structured-claim
  extraction measured over 12 fields on 16 synthetic cases.
- Stage 4-5: library capability table for all 31 registry
  entries (13 adapters, 8 with some live-verified capability;
  registration is not full support); minimal upstream recheck
  (NDL page API still 500, Finna/Gallica 403, Digi
  unreachable); Zotero real-app verification NOT achieved
  (official binary cannot load on this VM; format checks only).
- Stage 6: developer self-review (not an independent human
  audit), full regression and release. See
  docs/b12-release-review.md.


## 1.0.0b11 — Research Validation & Knowledge Synthesis (in development)

- Final review fixes: evidence references derive from the
  actual Evidence object and are bound to session/project/
  citation with registry caps; independence requires a reviewed
  record (bare assertions count as user-asserted only); complete
  recursive artefact schemas with nested reference integrity;
  monotonic rights-observation sequence (schema v6) with
  fail-closed same-timestamp conflicts; Evidence Graph rebuilt
  over real store fields with a closed status-to-edge mapping
  and provenance separated from judgement; reports separate
  imported/restored assertions from current evidence, display
  evidence-less claims, re-check citation integrity, escape
  Markdown at the b7 standard and hash full snapshot content;
  research API completed (question/claim linking, citation
  assessment through the frozen gate, split revalidation
  semantics, strict input validation); MiniLM inference gate is
  process-wide; cross-search dedupe by exact (library_id,
  record_id); new research Playwright journey. See
  docs/b11-final-review.md.

- Stage 0: research artefacts moved to a dedicated schema-v5
  table; note envelopes (including forged v2 envelopes with a
  correct self-computed SHA-256) are user_asserted only and
  never feed progress, graphs or reports. Evidence references
  are registry-issued by the admission pipeline (snapshot, TTL,
  hash/offset verification); compare_facts requires an
  independence basis and full identity conditions; semantic
  fallback ranks by the effective mode in Quick and Standard;
  local semantic inference is resource-gated.
- Stage 1: new 294-case b11 evaluation set with section-19
  label provenance (human evaluation still 0), entity-grouped
  splits with zero cross-split entity overlap, blind human
  review package (CSV + local HTML); six additional GND
  confirmations via lobid (+50 target not reached).
- Stage 2: NLI researched and designed only - no model
  downloaded. LocalNLIBackend interface, synthetic backend,
  shadow contract (NLI never changes the governing status);
  approval proposal documented.
- Stage 3: Evidence Graph built only from trusted material,
  rebuilt from current state on every read; claim structuring
  with per-field extraction states; source-dependence rules
  (similarity alone confirms nothing).
- Stage 4: template-based synthesis that never mints
  confirmed facts; research reports in Markdown + JSON with
  full reproducibility fields and validated references.
- Stage 5: research Web API + UI tab inside the existing
  workspace security boundary; Zotero exports gain
  original-title and translator handling; MCP profiles
  unchanged (full 15 / research 14 / external 5).
- Stage 6: regression, scenarios, CI research-validation job.
  See docs/b11-evaluation.md and docs/b11-live-verification.md.

## 1.0.0b10 — Advanced Research Intelligence

Final review (docs/b10-final-review.md): semantic search wired
into the real service path as opt-in ranking modes
(legacy/lexical/semantic/hybrid) with model-manifest SHA-256
verification and a singleton backend; authority_verified now
requires a fetched official record (local lexicon alone never
verifies) with pre-merge contradiction detection; dedupe is
exact (library_id, record_id) only and editions are candidates;
adaptive stop respects filters and research intent; claim
assessment requires trusted pipeline-issued evidence references;
unit conversion and honest independence accounting in fact
comparison; strict workspace artefact schemas with provenance
and trust downgrade; atomic external session reservations;
Docker CI split into a mandatory fixture job and an
informational live-smoke job.

## 1.0.0b10 — Advanced Research Intelligence (in development)

Stage 0 (b9 external-profile regression hardening;
docs/b10-b9-regression-hardening.md):

- Authorisation currency now includes **expiry**: natural
  consent expiry and access-token expiry refuse sends and void
  responses at every checkpoint (post-queue, pre-send,
  pre-return), not only grant/revoke generation changes.
- Consent is applied **per data class at projection time**:
  bibliographic fields, the rights block, reference URLs and
  image URLs (new `images` class) are gated independently.
- Sends carry their **library identity** to the send-path
  guard; a send for a library outside the consent record's
  library set is refused whatever host it targets.
- **Budget history survives eviction and revocation** (separate
  ledger); the tracked-user capacity is strict — new users are
  refused at capacity instead of silently exceeding it.
- Session bindings expire on an idle TTL, are capped **per
  user** as well as per token, and new-session creation is
  refused at capacity before the SDK runs.
- Typed projections hardened: `clean_text` drops containers
  instead of stringifying them; library capabilities are
  projected field-by-field with types; reference URLs require
  a known per-library host and carry no credential-shaped
  query parameters.
- Document identity distinguishes **upstream-confirmed**
  identifiers from request echoes; rights are never certified
  for an identity-less payload. The Internet Archive adapter
  confirms identity from the metadata payload's own identifier.
- The persisted consent file is strictly validated (a NaN
  expiry no longer loads as permanent consent), versioned, and
  written owner-only; direct server construction applies the
  same startup gates as the CLI; audit events name the basis
  of the recorded response size, and auth/session-layer
  rejections are audited.
- Tests: 599 pytest (29 new Stage 0 regressions); the b9
  security evaluation still passes 164/164.

## 1.0.0b9 — External MCP Readiness

- New **external-research MCP profile**: a separate FastMCP
  server that registers only 9 allowlisted read-only tools
  (search, fetch, list_libraries, get_library_capabilities,
  get_document_rights, verify_original_reference,
  get_allowed_excerpt, research_materials_external,
  compare_documents_external), verified against the allowlist
  at startup. The local full (15) and research (14) profiles
  are unchanged; research_question, the workspace and every
  write path are structurally unreachable from this profile.
- External document/page identifiers: versioned, strictly
  parsed tokens over (library_id, record_id); URLs and paths
  can never be identifiers.
- **External transfer rights policy**, independent of the
  workspace storage policy: per-library transfer matrix for
  all 13 adapters grounded in official terms (unknown where
  unconfirmed); OCR full text and image binaries never
  transfer; CC BY-NC is not assumed to satisfy NonCommercial
  for AI-service transfer; excerpts are disabled by default
  and, when enabled, require identity + rights + matrix +
  consent + cumulative caps (500/1,000/2,000/5,000 chars).
- OAuth 2.1 resource-server validation (MCP authorization
  spec): RFC 9728 Protected Resource Metadata, 401 challenge,
  JWKS signature + issuer + audience + expiry + per-tool
  scopes via PyJWT; fail-closed startup. Server-side user
  consent per data class; per-user budgets, concurrency,
  deadlines (90 s); per-user session/cache isolation.
  [Final review, 2026-11-27: profile reduced to 5 tools
  (search, fetch, list_libraries, get_library_capabilities,
  get_document_rights); continuation tokens removed; per-user
  HTTP budget enforced on the send path; per-library consent;
  session-principal binding; per-library id grammars;
  RS256/ES256 in non-test mode. See docs/b9-final-review.md.]
- Security: upstream exceptions surface only as stable error
  codes; the external profile enables the DNS public-address
  pre-check by default (residual rebinding risk documented,
  managed egress recorded as a production precondition);
  audit log with pseudonymised users and no research content;
  kill switch and per-user revocation.
- `global-library-mcp doctor` diagnostics (no network by
  default).
- Stage 0 hardening: the workspace rights trust model no
  longer treats trust-less observations with server-looking
  source strings as server-observed, and missing/malformed
  observation timestamps cannot establish trust.
- Official-spec research (2026-11-27): OpenAI custom MCP in
  ChatGPT (full MCP for Business/Enterprise-Edu; Pro
  read/fetch; **no documented route for Plus**), Secure MCP
  Tunnel requirements and limits, Responses API MCP, MCP
  authorization spec — docs/b9-openai-compatibility.md.
  Connection runbooks: docs/chatgpt-connection.md (.ja.md),
  docs/secure-mcp-tunnel.md. **No tunnel was created, no
  ChatGPT connection was made, no API key was issued, and no
  research data was sent anywhere.**
- Evaluation: 164-case synthetic security evaluation, all
  passing (docs/b9-security-evaluation.md), plus a 6-test
  real-path MCP integration suite and an OS-level isolation
  check (both in docs/b9-final-review.md); synthetic
  performance evaluation (docs/b9-performance-evaluation.md);
  new CI jobs external-mcp and external-security.
- b10 design only: docs/b10-candidates.md (including the
  multilingual expansion rebalance carried from b9 §5.4).

## 1.0.0b8 — Global Coverage II

- Stage 0 (b7 residual fixes): a rights trust model for the
  workspace - only server-observed rights statements can
  permit excerpt storage; imported project data never stores
  excerpt text (references only) and restored backups are
  downgraded until re-verified; the latest rights observation
  gates new citation/comparison saves; CC BY-NC excerpts need
  an explicit purpose confirmation; cross-library comparison
  identity is the composite (library_id, record_id) everywhere;
  workspace restore is quiesced and reports its trust
  downgrade; schema v3 (pre-migration backups kept). The
  final review hardened this further (schema v4, below).
- New opt-in adapters (default searches unchanged, zero new
  traffic): Finna (Finland's discovery platform; provider vs
  holding institution vs Finna record kept distinct; metadata
  CC0 never confused with item rights), National Library of
  Finland Digi (OAI-PMH identity, ALTO page OCR with
  structural page identity, original-image verification,
  bounded in-document search; reached via a validated
  Finna -> Digi handoff), KB / Delpher (SRU newspaper search
  + resolver ARTICLE OCR; live-verified for search and
  article-OCR fetching - the final review reclassified the
  earlier "page identity" claim: the OCR payload carries no
  article identifier, so title correspondence is not
  identity and verified_mapping is always false), Japan Search
  (fixed-template SPARQL search + JSON-LD detail; accessInfo
  licence and access restrictions surfaced; NDL pid handoff
  candidates; live-verified for search and detail), DPLA
  (authentication-pending: no key issued, calls report
  authentication_required).
- Multilingual: Finnish and Swedish language normalisation;
  fi/sv/nl labels for 18 dictionary concepts plus a new
  independence concept (all unverified); concept translations
  are diagonally interleaved so the new languages are not
  starved by the variant cap; German compound splits rank
  with the other same-language spelling variants.
- Registry: 31 entries (BNE and ONB/ANNO added as
  research-only; ANNO publishes no official API).
- Evaluation: fixed fixture sets for the new libraries
  (dev 20 / fixed 20 / negative 10, agent-assigned proxy
  labels) - fixed-set Standard Recall@10 0.75, cross-language
  discovery 0.67; performance A/B/C confirms zero new-host
  traffic in default searches. Live verification is recorded
  separately and honestly: Finna (bot challenge 403 from the
  server network) and Digi (unreachable) are fixture-verified
  only; Gallica remains 403. No paid API calls, no keys
  issued, evidence-admission gates unchanged.
- Final review (release-blocking fixes, docs/b8-final-review.md):
  Digi page identity hardened (a matching PHYSICAL_IMG_NR alone
  no longer verifies; binding identity and page identity are
  checked independently, genre is never guessed, page sets are
  never extrapolated); KB article/page identity separated with
  verified_mapping always false and image reachability kept
  distinct from image identity; Finna -> Digi handoff requires
  structured NLF provider evidence and refuses ambiguous genre
  signals; the rights trust model was closed (trusted sources
  are a closed set, restored observations are ALL downgraded
  to restored_claim in schema v4, unknown/future-dated trust
  fails closed, one trusted decision now governs saving,
  display, local search, Markdown, JSON and comparisons);
  pre-v3 (b7) workspace data is conservatively marked
  imported_claim without deleting anything; citation
  re-verification requires current rights and re-confirmed
  identity and re-applies the 2,000-character limit; restore
  is atomically exclusive and its trust downgrade runs inside
  the rollback scope; strict rights-URI parsing is shared
  (rights_uri.py); KB CQL/URN parsing hardened; DPLA errors
  can no longer leak an API key; mandatory CI is now
  fixture-based (real server/service/adapters/SQLite, fixed
  upstream fixtures) and fails on any skipped mandatory
  journey, with live checks split into an informational job;
  unselected expansion languages are reported explicitly
  (a fairer allocation was evaluated and NOT adopted because
  it regressed the b6 fixed simulation). Re-run evaluations
  are recorded in docs/b8-evaluation.md, including the b6
  simulation regression caused by the b8 lexicon additions.

## 1.0.0b7 — Research Workspace & Citation Management

- Local-first research workspace on SQLite (stdlib only):
  projects, saved documents (server-side snapshot
  provenance, per-project deduplication, editions kept
  distinct), page-level citations with verbatim excerpt
  verification, SHA-256 and re-verification history,
  research notes, opt-in search history with rerun,
  saved comparisons (semantic_status stays not_checked),
  tags, collections, local substring search.
- Rights policy for persistence: metadata always storable;
  excerpts stored/exported only for public-domain and
  permissive-CC categories by default; OCR full text and
  image bytes never stored; imported verification claims
  are downgraded to historical claims.
- Exports: BibTeX (classic, single-pass escaping, stable
  keys), RIS (injection-safe), CSL JSON (literal names when
  the split is unsafe), plain text, deterministic Markdown
  project reports, versioned JSON project export/import
  (strict validation, id remapping, single-transaction
  rollback), online backup/restore with integrity checks.
- Web security for the stateful mode: loopback-only bind
  (non-loopback refused at startup), strict Host parsing
  with port match, Origin checks on reads and writes,
  session-bound CSRF tokens (per-page-load session cookie),
  body caps, no-store. MCP is unchanged and has no
  workspace access.
- Final review hardening (see docs/b7-final-review.md):
  citations bind to the exact document of their OCR
  snapshot (cross-document/cross-library/edition reuse
  rejected; identity from payload fields, never page-id
  splitting); rights classification is fail-closed
  (structural CC parsing, negation veto, no CC BY
  fallback, NoC-NC no longer excerpt-permitted) and the
  latest rights observation re-gates views, search and
  exports; oversize excerpts are rejected instead of
  truncated so text, offsets and SHA-256 always agree;
  re-verification reports an honest per-check ledger;
  JSON import applies the storage policy, downgrades all
  verification fields and preserves rights/verification
  histories as claims; restore requires confirmation,
  deep candidate validation, quiesce and automatic
  rollback; backups are POST-created by ID (GET never
  creates); cross-project references are rejected;
  notes survive document/citation deletion (SET NULL);
  synchronous=FULL; stored stable citation keys; per-format
  material types and full dates in exports; hardened
  Markdown reports; server-vouched search history;
  real-HTTP integration tests and a workspace CI job.
- Fixes: /api/search's structured options were parsed and
  never used — stage-1 now applies them via the Quick path
  and the UI shares one parameter builder; /api/materials
  referenced a variable that only existed in the /api/search
  branch, so every real HTTP materials call failed with a
  NameError masked as a 502 (hidden by the mocked
  Playwright route) — fixed with a shared parser and
  verified live.
- Suites: pytest 442, Playwright 17 (search-only) + 5
  workspace journeys (workspace-enabled). Paid API
  calls: 0.

## 1.0.0b6 — Multilingual Research & Intelligent Discovery

Final-review fixes (2026-11-26, docs/b6-final-review.md):
Quick mode now applies the structured options (discovery
plan cap 3, bibliographic filters, no OCR fetching, own
HTTP budget); author/title filters are real bibliographic
filters applied BEFORE OCR fetching; expansion toggles gate
every generation path, and plan variants execute in plan
order even when duplicating legacy script variants;
author/work resolution is equality-based with an explicit
status vocabulary (nothing is authority-verified);
same-edition classification requires edition-level evidence;
DDB→BSB identifiers are validated structurally (URN form,
exact MDZ host, structured provider code); empty OCR is
reported separately from verified page identity
(`ocr_state`); language filters normalise ISO 639 codes and
names; Europeana is not routed while its API key is pending;
planned vs executed variants are distinguished in responses
and the Web UI; the evaluation is split into simulation (A)
and a real-LibraryService fixture evaluation (B), with a
pre-fixed 20-case challenge set. Suites: pytest 362,
Playwright 17. Paid API calls: 0.

## 1.0.0b6 — Multilingual Research (candidate)

Discovery from already-connected libraries, in the user's
own language: a discovery language model separate from the
admission analysis; a local search lexicon (61 concepts /
22 authors / 15 works, sources + verification status); a
QueryExpansionEngine emitting typed, reasoned, capped
variants (titles, author forms, concept translations,
historical spellings); language routing when libraries are
not pinned; work/author candidate resolution with
first-class refusals (author mismatch, shared surnames);
DDB -> BSB handoff candidates from official URNs
(live-verified); LoC newspaper issue discovery via the LoC
search API (live-verified); local structured filters with
metadata-missing reporting; work-based grouping without
merging; multilingual comparison with dictionary-concept
overlap and semantic_comparison not_checked. Fixture
ablation (agent-assigned proxy labels): fixed-set Recall@10
0.486 -> 0.910, cross-language discovery 0.028 -> 0.611.
Evidence admission unchanged; the pre-b6 suite passes
unmodified. Gallica still upstream-403 from the
verification network (one re-check, no evasion). Paid LLM
calls: 0. Docs: docs/b6-multilingual-research.md,
docs/b6-evaluation.md, docs/b6-live-verification.md.

## 1.0.0b5 — Global Coverage

Final-review fixes (2026-11-26, docs/b5-final-review.md):
strict structural page mapping for BSB and LoC Chronicling
America (parsed identifiers, all signals required);
verify_original unified with page results and based on real
image responses; an upstream-URL safety layer (https-only,
exact host allowlists, per-hop redirect validation, DNS
pre-check with a stated scope); Retry-After extensions
honoured under one absolute send window; a multi-member
gzip loss bug at chunk boundaries found by the new tests and
fixed; BSB in-document results wired into the shared service
schema with partial-result reporting and page windows; IIIF
parser robustness; e-rara identity checks; printed page no
longer guessed from canvas labels; rights classification
distinguishes CC0 / Public Domain Mark / NoC-NC.


- New BSB/MDZ adapter: IIIF Presentation 2 manifests, per-page
  hOCR via the documented MDZ OCR API, IIIF Image 2 originals,
  per-item manifest rights, proven page mapping; ID-addressed
  (no official MDZ search API); bounded in-document search with
  explicit coverage. Live end-to-end verified 2026-11-25.
- LoC: Chronicling America newspaper page OCR (issue-JSON
  segments + text-services full text + IIIF image checks),
  live verified; general LoC remains bibliographic.
- New e-rara adapter: OAI-PMH metadata by ID, live verified;
  search/page OCR unsupported by design (no official interface).
- Shared IIIF module (Presentation v2/v3, ALTO, hOCR).
- Transport: explicit Accept-Encoding (gzip, deflate);
  unsupported encodings refused; truncated compressed streams
  are errors; multi-member gzip supported; adapter redirects
  restricted to the same registrable domain, each hop budgeted.
- Registry: duplicated top-level notes removed; the YAML loader
  refuses duplicate keys; per-capability status vocabulary;
  BSB and e-rara entries added (25 entries, 8 adapters).
- Multilingual discovery: German umlaut transliteration and
  German/French diacritic folding as search-only variants.
- Comparison: shared/unique terms now computed for 3-4
  documents (was silently empty beyond two).
- Web UI: registry-driven library directory with region /
  language / OCR-capable filters and per-capability statuses;
  opt-in checkboxes for the ID-addressed adapters.

## 1.0.0b4 — MCP Connectivity & Research Integration (2026-11-25)

- Streamable HTTP transport for local use (`mcp --transport
  streamable-http`, binds 127.0.0.1, DNS-rebinding protection on),
  sharing the same LibraryService as stdio; verified with the
  official SDK client and the MCP Inspector CLI.
- Read-only research profile (`--profile research`): the
  experimental research_question tool is not exposed; every tool
  carries read-only annotations.
- HTTP byte accounting is now incremental: bytes are charged as
  they stream, so concurrent responses share one cumulative total
  and aborted/cancelled transfers keep the bytes they received.
- A 429's Retry-After now raises a process-wide per-host gate, so
  other operations (and other users of the process) do not ignore
  a library's back-off instruction.
- The shared HTTP client is closed from the MCP server lifespan,
  inside the event loop that created it.
- Japanese discovery widened with historical script variants
  (old/new kanji); evidence admission rules unchanged.
- Materials responses carry a data notice (OCR text is untrusted
  external data, not instructions) and an explicit search scope
  with partial failures.
- Docs: ChatGPT connectivity preparation (Secure MCP Tunnel
  research), MCP security audit, IA fetch-efficiency research.
- Final review fixes: tool docstrings restored to the top of
  every tool (descriptions verified via tools/list); the
  research profile now fails startup if the tool allowlist does
  not match exactly, and generative answering is disabled under
  it even if an LLM is configured; the HTTP transport refuses
  non-loopback binds; Retry-After is re-checked immediately
  before sending and sends are refused beyond a 30s window;
  gzip/deflate responses are decoded incrementally with wire
  and decoded bytes recorded separately; data_notice now covers
  page text, in-document search and comparison results;
  search_scope reports per-library with-results / no-results /
  failed / skipped outcomes.

## 1.0.0b3 — Research Beta (2026-11-25)

Performance and review-hardening release. No new features.

- Review fixes (b3.1): the HTTP budget now reserves attempts
  atomically before sending (concurrent requests cannot race past
  the cap; timeouts, failures and cancellations are counted;
  request counts and received bytes are recorded separately;
  budget contexts are restored with try/finally). Response size
  is enforced while streaming (Content-Length pre-check, decoded-
  size counting so compressed bombs are caught, abort + close on
  overflow, cumulative per-operation byte cap).
- MCP: `research_materials` could not execute at all (an
  `async with` on a non-context-manager left from the b3 refactor)
  - fixed to the shared-service call pattern, verified end-to-end
  with the official Python SDK client (quick and standard modes);
  the shared HTTP client is closed on server shutdown.
- Cancellation is now effective server-side: investigations run
  under client-chosen operation ids, `/api/cancel` cancels the
  server task, states distinguish completed / failed / cancelled
  / timeout, and the UI shows "cancelled" only after the server
  confirms the stop. Bibliographic results stay on screen during
  and after an investigation (separate materials container).
- Budgets now apply to every path (quick search, catalog search,
  document/page fetch, verification, comparison), each reporting
  `http_stats`; the concurrency cap is shared across proxy and
  direct transports. Retry-After is honoured in full (seconds and
  HTTP-date); a wait beyond the retry deadline is not retried and
  surfaces as a partial failure; 429s feed the circuit breaker.
- Cache safety with the shared service: IA metadata cache TTL
  300s / OCR cache TTL 3600s with count and byte bounds; the
  access-restriction check runs against current metadata before
  cached pages are served, so newly restricted items stop being
  served; concurrent fetches of the same page/metadata are
  deduplicated; partial-failure searches are cached only 30s;
  per-search timings travel with each response so concurrent
  searches never mix measurements.

- Search: per-library deadline (default 10s, `GLM_SEARCH_DEADLINE_S`)
  and a cross-request circuit breaker (3 failures → 60s pause); a
  slow library is reported as a partial failure instead of gating
  the whole search. Measured cause: LoC consumed 168s of a 209s
  question (see docs/b3-performance.md).
- Real HTTP request budget: every wire request is counted per
  operation (Standard 80 / Deep 200, per-host caps, 25MB response
  cap, concurrency 8) and reported as `http_stats`; the older
  service-unit budget remains as the processing budget. This
  addresses the limitation recorded in 1.0.0b2 below: the budget
  now caps actual HTTP requests, retries and redirect hops
  included, for traffic through the standard client.
- Modes: `research_materials` accepts `mode` = quick (bibliographic
  only) / standard (variant early-stop once enough candidates are
  pooled) / deep (full sweep). Web UI offers the same modes with
  staged display, run states (processing/complete/partial/failed/
  cancelled), a cancel button, and elapsed/HTTP-request display.
- Web and MCP servers now share one long-lived service per
  process, so the bibliographic cache (TTL 300s), page cache and
  circuit breaker persist across requests.
- Materials carry `access_state` (bibliographic / OCR fetched /
  mapping confirmed / passage found / assessed as evidence).
- Docs: rights guide (docs/rights-guide.md); Europeana limits
  re-verified (API key required; no official numeric daily cap
  currently published); Claude Code recorded as a verified MCP
  client (health check).

## 1.0.0b2 — Research Beta (2026-11-25)

- Internet Archive: `get_page_text` now reports the OCR file
  actually fetched (name, format, URL) as its source instead of
  a guessed `{identifier}_djvu.txt`; `search_in_document`
  names the real format and file.
- Multi-volume items: page-to-image correspondence is marked
  unverified (`verified_mapping=false`, `mapping_status`,
  `mapping_note`) and `verify_original` no longer returns
  `status=verified` for them; single-file items keep the
  verified mapping.
- OCR file names from metadata are treated as untrusted:
  names with path separators or traversal are never selected,
  and download URLs percent-encode the file name.
- Note on page mapping: even for single-file items, a verified
  mapping means the OCR leaf order is consistent with the
  item's page-image sequence as far as the metadata shows; it
  is not a pixel-level collation against the original image,
  so quotations should still be checked against the original
  page image before scholarly use.

## 1.0.0b1 — Research Beta release candidate (2026-11-24)

Integration of Phases 1–10 (PRs #1–#10, merge commits into
`master`). Research Beta is the product: library materials
search, page-level OCR, original-page viewing (IIIF), document
comparison and verifiable citations — usable with no LLM and
no API key. AI answering remains a separate experimental
track, disabled by default.

Release-prep changes on this branch:

- Internet Archive: djvu OCR file names are resolved from the
  item's metadata file list instead of a guessed
  `{identifier}_djvu.xml`, which returned 404 for multi-volume
  and renamed items (found in live integration checks).
  Multi-volume items currently expose the first volume's OCR.
- Package version aligned to 1.0.0b1 (PEP 440).

Known limitations (verified at integration time):

- The per-question request budget counts service-level units;
  most units are one outbound HTTP request, but retries and
  multi-request adapter operations can exceed the unit count.
  The evaluation harness counts actual HTTP requests.
- Gallica/BnF: adapter implemented, upstream returns 403 from
  the development network; not live-verified.
- Europeana's current numeric daily API limit is unverified;
  see docs/phase10-library-terms.md for the per-library terms
  posture before any public deployment.
- Page and search caches are size-capped (FIFO) with no TTL.

## Phase 9 — AI validation readiness (2026-11-24)

- Critical fix (9-A): the real-LLM path compacted evidence
  twice and sent an empty OCR body; compaction now happens
  exactly once, passage-aware and idempotent, with the actual
  HTTP payload under test. Published answers are composed
  from verified claims; unsupplied passage IDs invalidate a
  claim.
- Runtime cost enforcement (9-B): UsageLedger refuses a call
  whose worst case could exceed the remaining budget; the
  evaluation runner cannot be driven directly (approval
  hand-off required); approved/priced/executed/recorded
  models are forced identical.
- Gold data v2 (9-C): audited labels (entailment /
  contradiction / neutral / ambiguous / unverified),
  group-wise splits, strict scoring (uncertain no longer
  counts as recognition).
- Shadow mode (9-F): auxiliary checker verdicts recorded,
  never consulted by admission.
- Materials mode (9-G): citation copy, record-page links,
  admitted-only filter.
- Security audit and PR integration plan (9-I / 9-J) under
  docs/. Real-LLM evaluation remains unapproved and unrun;
  the approval request is docs/phase9-llm-experiment-plan.md.

## Phase 8 — research-engine restructure (2026-11-24)

- Architecture audit (8-A, docs/phase8-audit.md): the single
  `verified` flag conflated discovery, identity and factual
  certification; two weaker certification paths named honestly.
- Evidence states + stage log (8-B): discovery, access,
  identity, relevance, passage support and answer
  certification are separate per-page facts with reasons.
- Passage extraction (8-C): verbatim, char-located passages
  are the unit of evidence; quotations re-verified against
  the fetched OCR.
- Research-materials mode (8-D): the answer pipeline's output
  presented as materials for the reader's own judgment - MCP
  tool, `/api/materials`, Web UI mode - with no duplicate API
  calls and explicit not-admitted reasons.
- NLI (8-E): hypothesis-based checker interface; verdicts are
  auxiliary signals that never approve an answer; model load
  attempted once, bounded - unavailable in this environment,
  recorded `not_checked` (docs/phase8-models.md).
- Gold passage dataset (8-F): `eval/gold-passages.json` -
  pipeline-admitted supporting passages plus the frozen
  Phase 7 must-reject fixtures, dev/eval split, agent-verified.
- Real-LLM readiness (8-G): budget guard (key, opt-in, priced
  model, estimate <= cap, explicit approval) - blocks with
  reasons and makes no call otherwise; results stay separate.
- Structured claims + partial answers (8-H): claims carry ids,
  passage links, temporal scope, numeric values and support
  status; unverifiable claims are removed and the verified
  remainder published as `answered_partial`.
- Load (8-I): per-question request budget with honest
  budget-limited wording, per-library circuit breaker,
  FIFO-bounded search cache, `libraries=None` cache-key fix.
- Web UI (8-J): materials mode with state chips; MockProvider
  output badged as demo/test mode; partial-answer badge.
- Measured outcome: see docs/evaluation-phase8.md.

## Phase 7 — evidence-promotion safety (2026-11-23)

- The eight Phase 6 false answers reproduced as fixed fixtures
  (7-A); four generalised mechanisms (docs/phase7-diagnosis.md).
- One admission rule for every evidence path (7-B): era-bound
  answers require anchored assertions; mentions_only /
  insufficient never ground era answers; unions need an
  asserting member and per-page era conditions; structured
  promotion records on admitted pages.
- Numeric binding (7-C): kanji-numeral quantities, target-bound
  claim screening, table-only values unverified.
- Page kinds v2 (7-D): index/colophon/admin_list/title_page/
  damaged + per-question-kind usage policy. Corrections rest
  on narrative pages only (7-E).
- Independent set v2 frozen before any run (7-F); Recall split
  into A (record reached: 0.667) and B (verified page obtained).
- Load (7-G): search cache + variant dedupe; refused questions
  still exhaust the fetch waves, so totals rose - documented
  in docs/evaluation-phase7.md.
- Measured outcome: main-set false answers 4 -> 0 and handled
  1.000, at answerable 0.841 -> 0.591 (the brief's safety-first
  tradeoff, reported unresolved); holdout keeps 2 false answers
  via non-fixture pages.

## Phase 6 — retrieval reachability (2026-11-23)

- Failure diagnosis (6-A): the 34 failed answerable questions
  split into gate rejects 15 / candidate misses 10 / budget
  misses 6 / semantic rejects 3 — three different problems, three
  different fixes (docs/phase6-diagnosis.md).
- Search (6-B): full query-variant pool (no early stop), series
  dedupe, multiplicity-aware bibliographic ranking; question
  analysis drops aspect pseudo-concepts, demotes bare city
  names, folds 寫眞/橫濱-type period spellings, and the
  hiragana-fragment filter now uses a real Unicode range.
- Fetching (6-C/6-D): three waves (screen / deepen / extend),
  hit-multiplicity page selection, adjacent pages, page-kind
  classification, document-level union promotion.
- English (6-E): phrase concepts, word-century eras; IA + NDL
  verified live. Phrase families match on all content words.
- Semantics (6-F): onset cues 開通/実現, scoped bare negation,
  per-sentence onset detection, year-gated anchor inheritance;
  GLM_SEMANTIC_EMBED_MODEL now actually activates the embedding
  signal. Era-bound enumerative pages that only mention a topic
  no longer ground answers.
- Evaluation (6-G): answerable 0.591 -> 0.841 (main), 0.304 ->
  0.652 (holdout), 0.667 on a new frozen independent set with
  zero false answers; false answers on the tuning sets rose
  0 -> 4 / 2 -> 4 (mechanisms and rejected mitigations in
  docs/evaluation-phase6.md). Requests/question ~1.5-2.3x.

# Changelog

All notable changes are recorded here. Dates are JST. Anything not
listed as verified was not live-verified; see
`docs/implementation-status.md` for the per-feature truth table.

## Phase 5 — semantic grounding (branch feat/global-library-semantic-v5)

- Semantic grounding checker (semantics.py): replaceable
  SemanticChecker interface; deterministic rule-based primary
  engine classifying a page's stance toward the question premise
  (supports / contradicts / mentions_only / insufficient /
  uncertain / not_checked). Optional embedding checker behind the
  same interface; never a pipeline dependency.
- Temporal verification (temporal.py): era-name / western-year /
  era-year anchors per sentence, onset-after-era detection, and
  retrospective-source anchoring (undated stance in post-era
  publications does not support an era premise).
- Gate integration: contradicting pages become correction
  material; retrospective mentions-only pages are demoted;
  semantically supported partially-relevant pages are promoted.
- New answer status corrected_premise: grounded premise
  corrections quoting the contradicting page verbatim.
- Search: graded Stage-1 candidate scoring, one-shot dynamic
  budget extension, retrieval summary (candidate ranks, failure
  reasons) feeding Recall@K / MRR in the evaluation runner.
- Evaluation: 70-question set — insufficient handled 1.000
  (Phase 4: 0.808), false answers 0, answerable 0.591 (Phase 4:
  0.682); frozen 32-question holdout — answerable 0.304,
  correction cases safely refused. See docs/evaluation-phase5.md
  for the full run history and honest trade-off analysis.

## Phase 4 — reliability v4 (2026-11-22, branch `feat/global-library-reliability-v4`)

- Question understanding (`question.py`): rule-based analysis —
  core concepts vs generic terms (old-form/synonym normalisation),
  era detection incl. era-year conversion, regions, intent, and
  structured requirements. No LLM required.
- Relevance gate (`relevance.py`): every quality-passed page is
  screened against the question (relevant / partially_relevant /
  irrelevant / uncertain, with reasons). Only relevant pages ground
  answers; the rest are returned as related reference material.
  Era-distance, numeric-requirement, compound and anchor rules are
  documented in `docs/evaluation.md`.
- Answer withholding: answers whose claims screen unsupported or
  conflicting are withheld whole (`answer_withheld`); refusals name
  the missing core concepts and attach related documents. Claims
  with invented quantities are now screened unsupported.
- Evaluation v2: 70-question dataset + deterministic fixture suite.
  Live NDL/mock runs (see `docs/evaluation.md`): insufficient-
  evidence correctness 0.20 → 0.808, answerable success 0.682,
  citation resolution 1.00; targets of 0.90 are not yet met and the
  residual failure classes (retrospective era mentions; retrieval
  misses) are documented with examples. One label (q27) was
  corrected with disclosed rationale.
- Web UI: relevance badges and reasons on evidence cards, a related
  documents section, withheld-answer display; efficiency: query
  deduplication, per-instance page caching, early termination on
  document-level search failure (requests/question 26.1 → 18.8).
- IA catalog search excludes lending-only items; English function
  words no longer become search terms or core concepts.

## Phase 3 — research v3 (2026-11-22, branch `feat/global-library-research-v3`)

- Claim-level grounding: answers carry per-claim support screening
  (supported / uncertain / unsupported / conflicting / not_checked),
  shown in the Web UI with citation chips.
- Answer-quality evaluation harness: 30-question dataset
  (`eval/questions.json`) and live runner; first run and findings in
  `docs/evaluation.md` (discovery 1.00, OCR capture 0.94, image
  reachability 1.00, insufficient-evidence correctness 0.20 — the
  relevance gap is documented, not hidden).
- Internet Archive page-level evidence, live-verified: in-document
  search and page OCR from djvu.xml by leaf, original verification,
  access-restricted items refused.
- Gallica page methods implemented and unit-tested (texteBrut page
  text, IIIF manifest verification); upstream still returns 403 from
  the development network, so they are not live-verified.
- `compare_documents` MCP tool, service method and Web UI: verified
  pages compared aspect by aspect with citations, gaps and era notes.
- Web UI: IIIF image previews on evidence cards, query-language hint,
  per-IP API rate limiting (429 over 120 req/min by default).
- Release hygiene: `requirements.lock.txt`, CycloneDX SBOM
  (`sbom.cyclonedx.json`, generator in `scripts/`), pip-audit scan
  (no vulnerabilities in runtime dependencies; findings only in the
  venv's bundled pip and in pytest — see SECURITY.md).

## v2 — evidence (2026-11-22, branch `feat/global-library-evidence-v2`, PR #2)

- OCR evidence pipeline (`Evidence` model, OCR quality gate,
  `collect_evidence`, `get_verified_evidence`).
- IIIF original-page verification for NDL (manifest / canvas / image),
  with the three reference pages live-verified.
- Evidence-first answers: citation-key whitelist validation in the
  provider and service layers, `insufficient_evidence` handling,
  deterministic MockProvider (`LLM_PROVIDER=mock`).
- Web UI evidence view with citation jump, inline IIIF verification
  and a JA/EN toggle; `/api/evidence` and `/api/verify` endpoints.

## v1 — core (branch `feat/v1-core`, PR #1)

- MCP server and Web UI with cross-library catalog search
  (NDL, Library of Congress, Gallica, Internet Archive, DDB,
  Europeana), library registry (`libraries.yaml`), NDL Book/Page API
  page OCR and IIIF image URLs, Docker, GitHub Actions, pytest and
  Playwright suites.
- b10 Stage 2: AuthorityResolver (local lexicon + lobid GND /
  Wikidata clients, VIAF implemented but live-blocked and off by
  default); signal-based person resolution with hard year-conflict
  exclusion and a one-year calendar-ambiguity rule; work/edition
  resolution with a never-merge edition table; GND identifiers
  live-verified for ten focus authors and recorded in the
  lexicon; resolver evaluation over the frozen b10 dataset with
  zero false verifications on all splits.
- b10 Stage 3: simulation routing aligned with production (plan
  language, not text detection) - b6 fixed F Recall@10 recovered
  to 0.9167 and challenge to 1.0000 in simulation; Wasserkraft
  label added for hydroelectric power (de). Lexical TF-IDF
  scorer and ResearchRanker (strict tier + lexical/semantic
  fusion, OCR as usability only) added; hybrid comparison did
  not show a uniform win, so the incumbent ranker stays default
  and ResearchRanker is opt-in (GLM_RESEARCH_RANKER=1) with
  per-item ranking reasons. Local semantic backend
  (paraphrase-multilingual-MiniLM-L12-v2, ONNX quint8, 127 MB,
  Apache-2.0, pinned revision) evaluated: whole-corpus
  Recall@10 1.0000 fixed vs 0.7286 lexical. Adaptive stop added
  to standard-mode variant search (strict title-tier match).
- b10 Stage 4: research.py - ResearchQuestion/ResearchClaim
  structuring, claim-evidence candidate mapping (candidate-level
  statuses only; unadmitted candidates are never assessed),
  cross-source fact comparison with document vs independent
  source counts and contradiction CANDIDATES (never confirmed).
- b10 Stage 5: workspace b10 artefacts as versioned JSON
  envelopes in research notes (no schema change), research
  progress summary and candidate relationship graph; /api/features
  endpoint and UI features line (semantic availability is only
  ever reported when a local backend exists); ranking reasons
  rendered when present. Zotero: format-level compatibility
  verified on synthetic records (13/13 checks); the Zotero
  application is not present in this environment, so real-app
  import remains unverified.
- b10 Stage 6: scenario evaluation A-L (live Kant check:
  original-work candidates at #1 (French translation, IA) and
  #10 (German original, DDB) in a live standard search);
  performance measurements; consolidated evaluation and
  ablation record; b11 candidates drafted (not started).
