# Rights policy / 権利ポリシー

Canonical summary. Detail: `docs/rights-guide.md`,
`docs/workspace-rights-policy.md`,
`docs/b9-external-rights-policy.md`,
`docs/library-rights-normalization.md`.

## Three different licence domains — do not confuse them

1. **This software** is Apache-2.0 (`LICENSE`).
2. **Library materials** keep the rights of their holding
   institution and rightsholders. The software's licence
   grants nothing over them.
3. **Models** (optional local MiniLM / NLI) keep their own
   licences; see `docs/model-guide.md`.

## Rules the software enforces

- Rights are **per item**, displayed verbatim from the
  holding library. A metadata licence (e.g. CC0 catalogue
  metadata) is never confused with the item's own rights.
- **Unknown rights are not permission.** Where the rights
  category does not permit it, excerpts are neither stored
  nor exported, and the omission is reported, not hidden.
- Access-restricted items (e.g. Internet Archive
  lending-only) are refused before any content fetch, and
  the refusal is re-checked before cached pages are served.
- A restriction learned *after* saving applies retroactively
  to exports (current effective rights win over save-time
  claims). Imported or restored rights claims can restrict
  but never permit.
- **External transfer is stricter than local storage.** The
  external MCP profile never sends OCR full text or image
  binaries, excerpts are disabled by default, and for real
  libraries the transfer matrix is `ocr_rights: unknown` on
  every row — so no real library text is transferred at all
  in the current build.
- Short excerpts plus a link back to the original page are
  the default citation shape.
