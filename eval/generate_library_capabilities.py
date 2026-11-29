"""b12 Stage 4 (section 22): generate the library capability table.

The single source of truth is ``libraries.yaml`` at the repo root
(per-library ``implementation_status`` / ``capability_status`` /
``verification`` fields, each grounded in an adapter file or a
live-verification record). This script renders:

- ``docs/library-capabilities.md``   (human-readable, formal doc set)
- ``docs/library-capabilities.json`` (machine-readable)

Nothing is inferred beyond the recorded statuses: a capability
whose status is absent or ``unknown`` is rendered 未確認 (not
confirmed), never filled in by guesswork. Registry size is NOT a
usable-library count and the generated text says so.

Run: python eval/generate_library_capabilities.py [--check]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
YAML_PATH = ROOT / "libraries.yaml"
MD_PATH = ROOT / "docs" / "library-capabilities.md"
JSON_PATH = ROOT / "docs" / "library-capabilities.json"
ADAPTER_DIR = ROOT / "src" / "global_library_mcp" / "adapters"

# capability_status key -> (column label, libraries.yaml source key)
COLUMNS = [
    ("catalog_search", "書誌検索"),
    ("document_by_id", "ID取得"),
    ("page_ocr", "OCR取得"),
    ("page_mapping", "ページ対応確認"),
    ("original_image", "原本画像確認"),
    ("rights", "権利確認"),
]

# status value -> display. Anything unmapped renders 未確認.
DISPLAY = {
    "live_catalog_verified": "実地検証済み",
    "live_end_to_end_verified": "実地検証済み",
    "live_page_verified": "実地検証済み",
    "live_article_ocr_fetched": "実地取得（記事単位・タイトル対応のみ）",
    "fixture_verified": "フィクスチャのみ",
    "implemented": "実装済み（実地未検証）",
    "bounded": "実装済み（範囲限定）",
    "unsupported": "非対応",
    "research_only": "調査のみ",
    "authentication_required": "認証待ち",
    "unverified": "未確認",
    "unknown": "未確認",
}


def display(status) -> str:
    if status is None:
        return "未確認"
    return DISPLAY.get(str(status), "未確認")


ADAPTER_FILES = {
    "loc": "loc.py", "ndl": "ndl.py", "gallica": "gallica.py",
    "internet-archive": "internet_archive.py", "ddb": "aggregators.py",
    "europeana": "aggregators.py", "bsb": "bsb.py", "e-rara": "erara.py",
    "finna": "finna.py", "finland-nl-digi": "digi.py", "dpla": "dpla.py",
    "kb-delpher": "kb.py", "japan-search": "japan_search.py",
}


def adapter_file(library_id: str) -> str | None:
    name = ADAPTER_FILES.get(library_id)
    if name and (ADAPTER_DIR / name).exists():
        return f"src/global_library_mcp/adapters/{name}"
    return None


def row_for(lib: dict) -> dict:
    lid = lib["id"]
    caps = lib.get("capability_status") or {}
    impl = lib.get("implementation_status") or (
        "implemented" if adapter_file(lid) else "research_only")
    statuses = {key: (caps.get(key) if caps else None) for key, _ in COLUMNS}
    # 原典取得: the fetch of original page content - grounded in
    # the page_ocr status only (a metadata-by-ID fetch is not an
    # original fetch).
    fetch_status = caps.get("page_ocr")
    if fetch_status in ("unsupported", "research_only"):
        fetch_status = "unsupported"
    # 引用生成: the workspace builds citations from fetched PAGES,
    # so it follows the page_ocr status, nothing else.
    ocr = str(caps.get("page_ocr") or "")
    if ocr.startswith("live_"):
        citation = "可能（実地取得ページから作成）"
    elif ocr == "fixture_verified":
        citation = "フィクスチャ範囲で可能"
    elif ocr in ("implemented", "bounded"):
        citation = "実装済み（実地未検証）"
    else:
        citation = "未確認"
    live = any(str(v).startswith("live_") for v in caps.values())
    fixture_only = bool(caps) and all(
        str(v) in ("fixture_verified", "unsupported", "authentication_required")
        for v in caps.values() if v is not None)
    auth_waiting = any(v == "authentication_required" for v in caps.values()) \
        or (lid == "europeana" and impl == "implemented")
    return {
        "id": lid,
        "name": lib.get("name") or lid,
        "country": lib.get("country") or "未確認",
        "registered": True,
        "implemented": impl == "implemented",
        "implementation_status": impl,
        "capabilities": {label: display(statuses[key]) for key, label in COLUMNS},
        "original_fetch": display(fetch_status),
        "citation_generation": citation,
        "live_verified": live,
        "fixture_only": fixture_only,
        "authentication_waiting": auth_waiting,
        "source": adapter_file(lid) or "libraries.yaml（調査記録）",
        "verification_note": (lib.get("verification") or "").strip(),
        "last_verified": lib.get("last_verified") or "未確認",
    }


def build() -> tuple[str, dict]:
    data = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    rows = [row_for(lib) for lib in data["libraries"]]
    payload = {
        "generated_from": "libraries.yaml",
        "library_count": len(rows),
        "implemented_count": sum(1 for r in rows if r["implemented"]),
        "live_verified_count": sum(1 for r in rows if r["live_verified"]),
        "note": "登録機関数は完全対応数ではない。未確認は推測で埋めていない。",
        "libraries": rows,
    }
    lines = [
        "# 図書館能力表（b12 Stage 4 / §22）",
        "",
        "生成元: `libraries.yaml`（各機関の `capability_status` /",
        "`verification`）＋アダプター実装。生成スクリプト:",
        "`eval/generate_library_capabilities.py`、機械可読版:",
        "`docs/library-capabilities.json`。",
        "",
        f"登録機関は **{len(rows)}機関**、アダプター実装済みは",
        f"**{payload['implemented_count']}機関**、何らかの能力が実地検証済みの機関は",
        f"**{payload['live_verified_count']}機関**である。",
        "**31機関登録は31機関完全対応を意味しない。** 確認できない能力は",
        "「未確認」とし、推測で埋めていない。",
        "",
        "状態の意味: 実地検証済み=実サービスで確認 / フィクスチャのみ=",
        "記録フィクスチャでのみ確認 / 実装済み（実地未検証）=コードはあるが",
        "実地未確認 / 認証待ち=キー未発行・未設定 / 非対応=公式経路なし等 /",
        "調査のみ=アダプターなし / 未確認=記録なし。",
        "",
        "| 機関 | 国 | 実装 | 書誌検索 | ID取得 | 原典取得 | OCR取得 | ページ対応 | 原本画像 | 引用生成 | 権利確認 | 実地検証 | フィクスチャのみ | 認証待ち | 出典 |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        c = r["capabilities"]
        lines.append(
            f"| {r['id']} | {r['country']} | "
            f"{'実装済み' if r['implemented'] else '調査のみ'} | "
            f"{c['書誌検索']} | {c['ID取得']} | {r['original_fetch']} | "
            f"{c['OCR取得']} | {c['ページ対応確認']} | {c['原本画像確認']} | "
            f"{r['citation_generation']} | {c['権利確認']} | "
            f"{'あり' if r['live_verified'] else 'なし'} | "
            f"{'はい' if r['fixture_only'] else '―'} | "
            f"{'はい' if r['authentication_waiting'] else '―'} | {r['source']} |")
    lines += ["", "## 機関別の根拠（libraries.yaml verification 転記）", ""]
    for r in rows:
        lines.append(f"- **{r['id']}**（最終確認: {r['last_verified']}）: "
                     f"{r['verification_note'] or '未確認'}")
    lines += [
        "",
        "## アクセス制限・上流障害（§23 再確認を含む）",
        "",
        "- NDL ページAPI: 上流 HTTP 500 が継続（§23、2026-11-29 再確認）。",
        "- Finna: 当ネットワークから HTTP 403（Cloudflare bot challenge、§23 再確認）。回避は行わない。",
        "- Gallica: 当ネットワークから HTTP 403（§23 再確認）。回避は行わない。",
        "- Digi（フィンランド国立図書館）: 当ネットワークから到達不可（empty reply、§23 再確認）。実資料の実地検証は未達成。",
        "- KB/Delpher: 書誌検索と記事OCR取得は実地確認済みだが、OCRは記事単位でタイトル対応のみ（verified_mapping は常に false、検証済みページに数えない）。原本画像は resolver の :image が 404（§23 再確認）で未確認。",
        "- DPLA: APIキー未発行のため認証待ち（キー発行は本Stageの許可範囲外）。",
        "- Europeana: APIキー未設定のため認証待ち。",
        "- VIAF（典拠）: Cloudflare でブロック。クライアント既定オフのまま、回避しない。",
        "",
    ]
    return "\n".join(lines), payload


def main() -> int:
    md, payload = build()
    if "--check" in sys.argv:
        ok = MD_PATH.read_text(encoding="utf-8") == md and json.loads(
            JSON_PATH.read_text(encoding="utf-8")) == payload
        print("capabilities doc in sync" if ok else "OUT OF SYNC")
        return 0 if ok else 1
    MD_PATH.write_text(md, encoding="utf-8")
    JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=1),
                         encoding="utf-8")
    print(f"wrote {MD_PATH.name} / {JSON_PATH.name}: "
          f"{payload['library_count']} libraries, "
          f"{payload['implemented_count']} implemented, "
          f"{payload['live_verified_count']} live-verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
