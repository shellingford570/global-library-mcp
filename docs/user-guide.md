# User guide / 利用ガイド

This is the canonical short guide. Deep dives:
`docs/quickstart.md`, `docs/workspace-user-guide.md`,
`docs/research-agent-guide.md`.

## What this software is

A research-materials search service and MCP gateway over
official library / digital-archive APIs. It discovers
materials across institutions, fetches page-level OCR, and
links every excerpt to the original page image so you can
verify it yourself. Search results are materials for your
own investigation — never proof of an answer. The AI answer
features are experimental and disabled by default.

## The web UI (screenshots: README "Screenshots")

1. **Cross-library search** — type a question or keywords,
   choose libraries, press 検索する. Bibliographic results
   only; no OCR is fetched at this stage.
2. **研究資料 (research materials)** — the deeper path: OCR
   fetching, passage extraction, original-page verification,
   and (with multilingual expansion on) query variants in
   other languages / historical spellings, each shown with
   its reason in the discovery block.
3. **Original page view** — open a page by ID (ID指定で資料を開く)
   or from a result: OCR text, the original image link, and
   the page↔image correspondence status. "Verified" means
   only that correspondence — not OCR correctness or truth.
4. **Compare** — side-by-side comparison of two documents on
   chosen aspects, with excerpts gated by rights.
5. **Workspace** (`web --workspace`) — projects, saved
   documents and citations, notes, comparisons, exports
   (BibTeX / RIS / CSL JSON / Markdown / portable JSON),
   the research tab (progress, Evidence Graph, reports) and
   the research-agent tab. Local SQLite only; see
   `docs/workspace-user-guide.md`.

## MCP use

`global-library-mcp mcp` (stdio, 15 tools full profile /
14 research profile) or a local Streamable HTTP transport.
Client-by-client setup: `docs/mcp-clients.md`. The workspace
is deliberately not reachable through MCP.

## Rights

Rights are per item, shown verbatim from each library.
Unknown rights are never treated as permission; excerpts are
stored/exported only where the rights policy allows, and
access-restricted items are refused. `docs/rights-policy.md`.

## When nothing is found

"No evidence within the request budget" is reported as such.
It never means the fact does not exist — only that the
selected libraries, budgets and upstream availability did
not yield verifiable material. `docs/limitations.md`.
