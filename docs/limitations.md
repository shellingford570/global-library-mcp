# Limitations / 制限事項

Stated plainly, for the 1.0.0 release line. Anything not
listed as working here or in `docs/library-capabilities.md`
should be assumed not covered.

## Product limits

- This is a **local research tool for a single user**. The
  local web UI / HTTP MCP transport has no multi-user
  authentication; operation ids are capability tokens, not
  an authorization system.
- The **external MCP profile is experimental and NOT for
  production**: DNS pinning is unimplemented (a DNS
  pre-check exists; resolution is not pinned), there is no
  production identity provider, the ChatGPT Plus route for
  custom MCP servers is unconfirmed in OpenAI's own docs,
  and real-library text transfer is disabled by construction
  (every transfer-matrix row is `ocr_rights: unknown`).
  See `docs/rc1-security-review.md`.
- **ChatGPT is not connected.** No tunnel has been created;
  see `docs/mcp-clients.md`.
- AI answering is experimental, disabled by default, and
  claim verification — not generation — is its binding
  constraint. Human evaluation of answers is 0 cases.
- The NLI model is shadow-only and excluded from the
  default (false-support rate 0.1818 on 35 cases).

## Data limits

- Workspace database encryption is **not implemented**
  (0600 file permissions only).
- Restore-failure rollback and restore-time exclusion have
  no dedicated measurement (existing store locks + tests).
- Zotero **real-application** import is unverified (format
  checks pass; no real Zotero in the verification
  environment).

## Library / upstream limits (as of 2026-11-29)

- NDL page API returns upstream 500 (search works).
- Finna: unreachable from the development network (403 bot
  challenge); Digi: live verification not achieved.
- Gallica: upstream 403 from this network.
- DPLA and Europeana need API keys that were not issued for
  this project; calls report `authentication_required`.
- KB/Delpher page identity is unverified (article-level OCR,
  title correspondence only; `verified_mapping` is always
  false for KB).
- Search quality: service Quick Recall@10 is 0.5333 on the
  fixed evaluation set; Kant （純粋理性批判） ranking is
  unstable across runs. Numbers: `docs/evaluation.md`.

## Platform limits

- Linux: verified. Docker: image/compose provided, not
  re-verified in the rc1 round (no container runtime in the
  verification VM). macOS / Windows: install procedures
  written, **not verified on real machines**. See
  `docs/rc1-packaging.md`.
