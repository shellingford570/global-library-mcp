# 図書館能力表（b12 Stage 4 / §22）

生成元: `libraries.yaml`（各機関の `capability_status` /
`verification`）＋アダプター実装。生成スクリプト:
`eval/generate_library_capabilities.py`、機械可読版:
`docs/library-capabilities.json`。

登録機関は **31機関**、アダプター実装済みは
**13機関**、何らかの能力が実地検証済みの機関は
**8機関**である。
**31機関登録は31機関完全対応を意味しない。** 確認できない能力は
「未確認」とし、推測で埋めていない。

状態の意味: 実地検証済み=実サービスで確認 / フィクスチャのみ=
記録フィクスチャでのみ確認 / 実装済み（実地未検証）=コードはあるが
実地未確認 / 認証待ち=キー未発行・未設定 / 非対応=公式経路なし等 /
調査のみ=アダプターなし / 未確認=記録なし。

| 機関 | 国 | 実装 | 書誌検索 | ID取得 | 原典取得 | OCR取得 | ページ対応 | 原本画像 | 引用生成 | 権利確認 | 実地検証 | フィクスチャのみ | 認証待ち | 出典 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| loc | US | 実装済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 可能（実地取得ページから作成） | 実地検証済み | あり | ― | ― | src/global_library_mcp/adapters/loc.py |
| ndl | JP | 実装済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 可能（実地取得ページから作成） | 実装済み（実地未検証） | あり | ― | ― | src/global_library_mcp/adapters/ndl.py |
| japan-search | JP | 実装済み | 実地検証済み | 実地検証済み | 非対応 | 非対応 | 非対応 | 非対応 | 未確認 | フィクスチャのみ | あり | ― | ― | src/global_library_mcp/adapters/japan_search.py |
| ndli | IN | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| kr-nlk | KR | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| tw-ncl | TW | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| sg-nlb | SG | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| europeana | EU | 実装済み | 認証待ち | 認証待ち | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | はい | はい | src/global_library_mcp/adapters/aggregators.py |
| ddb | DE | 実装済み | 実地検証済み | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | あり | ― | ― | src/global_library_mcp/adapters/aggregators.py |
| bsb | DE | 実装済み | 非対応 | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 可能（実地取得ページから作成） | 実地検証済み | あり | ― | ― | src/global_library_mcp/adapters/bsb.py |
| e-rara | CH | 実装済み | 非対応 | 実地検証済み | 非対応 | 非対応 | 非対応 | 非対応 | 未確認 | 実装済み（実地未検証） | あり | ― | ― | src/global_library_mcp/adapters/erara.py |
| gallica | FR | 実装済み | 実装済み（実地未検証） | 実装済み（実地未検証） | 実装済み（実地未検証） | 実装済み（実地未検証） | 実装済み（実地未検証） | 実装済み（実地未検証） | 実装済み（実地未検証） | 未確認 | なし | ― | ― | src/global_library_mcp/adapters/gallica.py |
| bl | GB | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| ape | EU | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| hathitrust | US | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| qdl | QA | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| nli-il | IL | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| nlsa | ZA | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| trove | AU | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| digitalnz | NZ | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| internet-archive | US | 実装済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 実地検証済み | 可能（実地取得ページから作成） | 実装済み（実地未検証） | あり | ― | ― | src/global_library_mcp/adapters/internet_archive.py |
| open-library | US | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| lac | CA | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| bn-br | BR | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| worldcat | INTL | 調査のみ | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | なし | ― | ― | libraries.yaml（調査記録） |
| finna | FI | 実装済み | フィクスチャのみ | フィクスチャのみ | 非対応 | 非対応 | 非対応 | 非対応 | 未確認 | フィクスチャのみ | なし | はい | ― | src/global_library_mcp/adapters/finna.py |
| finland-nl-digi | FI | 実装済み | 非対応 | フィクスチャのみ | フィクスチャのみ | フィクスチャのみ | フィクスチャのみ | フィクスチャのみ | フィクスチャ範囲で可能 | フィクスチャのみ | なし | ― | ― | src/global_library_mcp/adapters/digi.py |
| dpla | US | 実装済み | 認証待ち | 認証待ち | 非対応 | 非対応 | 非対応 | 非対応 | 未確認 | フィクスチャのみ | なし | はい | はい | src/global_library_mcp/adapters/dpla.py |
| kb-delpher | NL | 実装済み | 実地検証済み | 実地検証済み | 実地取得（記事単位・タイトル対応のみ） | 実地取得（記事単位・タイトル対応のみ） | 未確認 | 未確認 | 可能（実地取得ページから作成） | フィクスチャのみ | あり | ― | ― | src/global_library_mcp/adapters/kb.py |
| bne | ES | 調査のみ | 調査のみ | 調査のみ | 非対応 | 非対応 | 非対応 | 非対応 | 未確認 | 調査のみ | なし | ― | ― | libraries.yaml（調査記録） |
| onb-anno | AT | 調査のみ | 調査のみ | 調査のみ | 非対応 | 非対応 | 非対応 | 非対応 | 未確認 | 調査のみ | なし | ― | ― | libraries.yaml（調査記録） |

## 機関別の根拠（libraries.yaml verification 転記）

- **loc**（最終確認: 2026-11-22）: adapter implemented; live search verified 2026-11-22 (3 results for 'railway'). b5 (2026-11-25): Chronicling America newspaper page OCR verified live on sn83030214/1907-01-01/ed-1/seq-2 (issue JSON segment + text-services full text + IIIF image info); this applies to Chronicling America newspapers only, not to all LoC materials.
- **ndl**（最終確認: 2026-11-22）: adapter implemented on the NDL Lab Book/Page APIs; live-verified 2026-11-22: catalog search, in-document search, page OCR, and IIIF manifest/canvas/image checks all pass for reference pages 994120_50, 1018770_21, 1886468_121
- **japan-search**（最終確認: 2026-11-26）: b8 (2026-11-26): live through the adapter from this network - SPARQL search for a Japanese art term returned real items and the item JSON-LD parsed (title, provider); a manually probed NDL item carried an InC licence, NDL-only access restrictions and an info:ndljp/pid identifier (also pinned in fixtures). Japan Search is an aggregator: page OCR belongs to the providers (NDL handoff via the pid identifier).
- **ndli**（最終確認: 2026-11-19）: official site/terms review; no API implementation
- **kr-nlk**（最終確認: 2026-11-19）: API description reviewed; live test pending
- **tw-ncl**（最終確認: 2026-11-19）: official collections reviewed; API unknown
- **sg-nlb**（最終確認: 2026-11-19）: dataset/API page reviewed
- **europeana**（最終確認: 2026-11-22）: adapter implemented; live search not attempted without key: EUROPEANA_API_KEY is required (free key); awaiting credentials as of 2026-11-22
- **ddb**（最終確認: 2026-11-22）: adapter implemented; live search verified 2026-11-22 (3 results for 'Berlin' without an API key on the used endpoint)
- **bsb**（最終確認: 2026-11-25）: b5 live verified 2026-11-25, re-verified 2026-11-26 under the strict final-review rules: manifest @id, canvas @id, image-service id, manifest OCR link and parsed hOCR <title> must ALL agree structurally (7 pages over bsb10120542/bsb00046575/bsb00012345; verify_original additionally fetches a real image rendition). No official keyword search API exists in the MDZ interfaces documentation, so the adapter is ID-addressed; BSB holdings are discovered via DDB (no automated DDB->BSB hand-off).
- **e-rara**（最終確認: 2026-11-25）: b5 live verified 2026-11-25: OAI-PMH Identify and GetRecord (oai_dc) work; metadata-by-ID adapter implemented. OAI-PMH is a harvesting protocol, not a keyword search interface. No officially documented per-page OCR/IIIF endpoint was confirmed in this phase, so page access is unsupported rather than scraped. e-rara is the delivery platform; holding institutions are the Swiss member libraries (OAI sets).
- **gallica**（最終確認: 2026-11-22）: search adapter implemented; live check 2026-11-22 was denied by the upstream (HTTP 403, challenge or policy restriction) from this network, so live search is not verified here; specs (SRU/IIIF/ALTO) reviewed. Phase 3: page-level methods implemented and unit-tested (get_page_text via the official per-page texteBrut view, get_document and verify_original via the IIIF manifest/image service); a live probe on 2026-11-22 still returned upstream 403, so page methods are NOT live-verified. In-document search has no official Gallica API and stays unsupported.
- **bl**（最終確認: 2026-11-19）: metadata service page reviewed
- **ape**（最終確認: 2026-11-19）: portal reviewed; external API unknown
- **hathitrust**（最終確認: 2026-11-19）: bibliographic API reviewed; old Data API currentness unknown
- **qdl**（最終確認: 2026-11-19）: manifest and Canvas/Image service observed
- **nli-il**（最終確認: 2026-11-19）: official API documentation reviewed
- **nlsa**（最終確認: 2026-11-19）: search endpoint observed; OCR/compound unknown
- **trove**（最終確認: 2026-11-19）: v3 documentation reviewed
- **digitalnz**（最終確認: 2026-11-19）: v3 docs reviewed
- **internet-archive**（最終確認: 2026-11-22）: Phase 3 live verified 2026-11-22: catalog search (mediatype:texts), in-document search over djvu.xml page OCR, page text by leaf (page_id = identifier@leaf), and original verification (metadata/access/djvu/page-range/OCR/image checks) all pass on hydroelectricdev00koesrich (1909, 506 leaves). Access-restricted items are refused. Note: some items' djvu.txt has no form-feed separators, so djvu.xml is the primary page source; in-document search downloads the item OCR once per session (large books are slow).
- **open-library**（最終確認: 2026-11-19）: official API docs reviewed
- **lac**（最終確認: 2026-11-19）: official search/update pages reviewed
- **bn-br**（最終確認: 2026-11-19）: Sophia/BNDigital pages reviewed
- **worldcat**（最終確認: 2026-11-19）: official API page reviewed
- **finna**（最終確認: 2026-11-26）: b8 (2026-11-26): response shape confirmed against a real API response observed in the user's ordinary browser (status OK, resultCount 530965 for 'Suomen historia'); from this development network api.finna.fi answers a Cloudflare bot challenge (HTTP 403 via curl, the project HTTP client and a text fetch), so LibraryService live verification is NOT achieved and no evasion was attempted. Finna is a cross-search platform, not a holding library; holdings come from the record buildings hierarchy.
- **finland-nl-digi**（最終確認: 2026-11-26）: b8 (2026-11-26): adapter implemented from the documented Digi interfaces (binding sub-components: ALTO page XML, page text, page image; OAI-PMH qdc_finna identity, genre recovered from the record's own file links). FINAL REVIEW (2026-11-26): page identity was hardened - PHYSICAL_IMG_NR alone no longer verifies anything; verified_mapping now requires a single-Page ALTO whose fileName carries the binding id as a full delimited token with no foreign binding token, a non-contradictory page signal, and membership in the OAI kk:checksum page set when present. Genre is never guessed (unknown/ambiguous leaves landing_url unset). digi.kansalliskirjasto.fi was unreachable from this development network (empty reply via the proxy), so live verification is NOT achieved; fixture-verified only. Discovery runs through Finna; this adapter is ID-addressed via the validated Finna -> Digi handoff.
- **dpla**（最終確認: 2026-11-26）: b8 (2026-11-26): adapter implemented fixture-first from the official developer documentation (pro.dp.la); with DPLA_API_KEY unset every call reports authentication_required. No key was requested or issued.
- **kb-delpher**（最終確認: 2026-11-26）: b8 (2026-11-26): live through the adapter from this network - SRU search returned real records (waterkracht, 32487 total) and the resolver OCR for article ddd:010286065:mpeg21:a0141 was fetched non-empty (711 chars). FINAL REVIEW RECLASSIFICATION (2026-11-26): the OCR payload carries no article identifier, so the only correspondence signal is that the OCR title equals the SRU record title selected by exact URN - title correspondence, NOT strict article or page identity. verified_mapping is therefore always false for KB, page_mapping is unverified, and KB pages never enter verified evidence. The OCR unit is the ARTICLE, not the physical page. The resolver :image suffix answered 404 for that article URN; original-image reachability and identity are unverified and no page-URN image route was guessed.
- **bne**（最終確認: 2026-11-26）: b8 research only (2026-11-26): SPARQL endpoint and CC0 data publication confirmed from official sources; no per-page OCR API confirmed; not implemented in b8.
- **onb-anno**（最終確認: 2026-11-26）: b8 research only (2026-11-26): ANNO publishes no official API (only the web application's undocumented internal REST backend and the annoshow CGI); an undocumented backend does not meet the b8 official-API condition, so nothing was implemented.

## アクセス制限・上流障害（§23 再確認を含む）

- NDL ページAPI: 上流 HTTP 500 が継続（§23、2026-11-29 再確認）。
- Finna: 当ネットワークから HTTP 403（Cloudflare bot challenge、§23 再確認）。回避は行わない。
- Gallica: 当ネットワークから HTTP 403（§23 再確認）。回避は行わない。
- Digi（フィンランド国立図書館）: 当ネットワークから到達不可（empty reply、§23 再確認）。実資料の実地検証は未達成。
- KB/Delpher: 書誌検索と記事OCR取得は実地確認済みだが、OCRは記事単位でタイトル対応のみ（verified_mapping は常に false、検証済みページに数えない）。原本画像は resolver の :image が 404（§23 再確認）で未確認。
- DPLA: APIキー未発行のため認証待ち（キー発行は本Stageの許可範囲外）。
- Europeana: APIキー未設定のため認証待ち。
- VIAF（典拠）: Cloudflare でブロック。クライアント既定オフのまま、回避しない。
