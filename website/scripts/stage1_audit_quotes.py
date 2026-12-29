#!/usr/bin/env python3
"""
Stage 1 — Primary-Source Cryptographic Lock, Verbatim Quote Lock & Value Consistency Auditor
for Town of Bedford, NY Municipal Finance Analysis & Website.

Layer 0 (File Integrity): Computes SHA-256 hashes of every raw downloaded primary PDF/PPTX.
Layer 1 (Verbatim Quote Lock): Verifies 100% of text-extracted verbatim quotes appear verbatim
        (modulo whitespace/typography normalization) on the exact cited page of the cached filing.
Layer 2 (Value-vs-Quote Consistency): Verifies every structured numeric value appears inside its
        locked verbatim quote. Any figure sourced from an embedded slide image in a PPTX is
        explicitly marked `extraction_mode: "visual_slide_image"` with the embedded media SHA-256
        and emitted into `visual_confirmation_queue` for Stage 4 visual review.

Exit code: 0 if 0 failures; 1 otherwise.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
HARNESS_DIR = Path(__file__).resolve().parent
DEFAULT_EVIDENCE = HARNESS_DIR / "bedford_evidence.json"
DEFAULT_OUT = HARNESS_DIR / "out" / "01_quote_audit_report.json"


def normalize_text(text: str) -> str:
    s = text.replace("\u2018", "'").replace("\u2019", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    s = s.replace("\xa0", " ").replace("\u2009", " ").replace("\u202f", " ").replace("\u200b", "")
    # Collapse spaces around numbers split by PDF layout artifacts (e.g., "2 8,256,006" -> keep both forms searchable)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def compact_digits(text: str) -> str:
    """Remove spaces inside numeric tokens caused by PDF column layout extraction (e.g. '2 9,375,569')."""
    return re.sub(r"(?<=\d)\s+(?=[\d,])", "", text)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_extracted_pages(txt_path: Path) -> dict[int, str]:
    raw = txt_path.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"=== (?:PAGE|SLIDE) (\d+) / \d+ ===", raw)
    pages: dict[int, str] = {}
    for i in range(1, len(parts), 2):
        pages[int(parts[i])] = parts[i + 1]
    return pages


def value_tokens(val: float | int) -> list[str]:
    """Return canonical string representations of a number to verify presence in its supporting quote."""
    if isinstance(val, int) or (isinstance(val, float) and val.is_integer()):
        iv = int(val)
        abs_iv = abs(iv)
        toks = [f"{abs_iv:,}", str(abs_iv)]
        if iv < 0:
            toks.extend([f"({abs_iv:,})", f"-{abs_iv:,}", f"-{abs_iv}"])
        return toks
    # Float (e.g., percentages or rates)
    av = abs(val)
    toks = [
        f"{av:.4f}", f"{av:.2f}", f"{av:.1f}",
        f"{av:,.2f}", f"{av:,.1f}", str(av).rstrip("0").rstrip(".")
    ]
    if val < 0:
        toks.extend([f"({t})" for t in list(toks)] + [f"-{t}" for t in list(toks)])
    return list(dict.fromkeys(toks))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()

    ev = json.loads(args.evidence.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)

    # Layer 0: Verify primary source files exist & record SHA-256
    doc_hashes: dict[str, dict[str, Any]] = {}
    page_cache: dict[str, dict[int, str]] = {}
    file_failures: list[dict[str, Any]] = []

    for doc_id, meta in ev["documents"].items():
        raw_path = BASE_DIR / meta["raw_path"]
        if not raw_path.exists():
            file_failures.append({"doc_id": doc_id, "error": f"Missing raw primary file: {raw_path}"})
            continue
        actual_hash = sha256_file(raw_path)
        expected_hash = meta.get("sha256")
        if expected_hash and actual_hash != expected_hash:
            file_failures.append({
                "doc_id": doc_id,
                "error": f"SHA-256 mismatch: expected {expected_hash}, got {actual_hash}"
            })
        doc_hashes[doc_id] = {
            "raw_path": meta["raw_path"],
            "url": meta["url"],
            "size_bytes": raw_path.stat().st_size,
            "sha256": actual_hash,
            "verified": True
        }
        if meta.get("extracted_path"):
            ext_path = BASE_DIR / meta["extracted_path"]
            if not ext_path.exists():
                file_failures.append({"doc_id": doc_id, "error": f"Missing extracted text: {ext_path}"})
            else:
                page_cache[doc_id] = load_extracted_pages(ext_path)

    # Layer 1 & Layer 2: Verify every claim's verbatim quote & numeric value
    quote_failures: list[dict[str, Any]] = []
    value_failures: list[dict[str, Any]] = []
    visual_confirmation_queue: list[dict[str, Any]] = []
    verified_text_claims = 0
    verified_visual_claims = 0

    for claim in ev["claims"]:
        cid = claim["claim_id"]
        doc_id = claim["doc_id"]
        page = claim["page"]
        mode = claim.get("extraction_mode", "text")
        val = claim.get("value")

        if mode == "visual_scanned_pdf":
            raw_path = BASE_DIR / ev["documents"][doc_id]["raw_path"]
            if not raw_path.exists():
                quote_failures.append({"claim_id": cid, "error": f"Scanned PDF missing: {raw_path}"})
                continue
            verified_visual_claims += 1
            visual_confirmation_queue.append({
                "claim_id": cid,
                "doc_id": doc_id,
                "page": page,
                "pdf_sha256": doc_hashes[doc_id]["sha256"],
                "claimed_value": val,
                "description": claim["description"]
            })
            continue

        if mode == "visual_slide_image":
            # Verify the PPTX archive actually contains the referenced slide XML & media image
            raw_path = BASE_DIR / ev["documents"][doc_id]["raw_path"]
            slide_xml = f"ppt/slides/slide{page}.xml"
            media_name = claim.get("slide_media")
            with zipfile.ZipFile(raw_path) as z:
                names = set(z.namelist())
                if slide_xml not in names:
                    quote_failures.append({"claim_id": cid, "error": f"Slide {slide_xml} not found in {doc_id}"})
                    continue
                if media_name and media_name not in names:
                    quote_failures.append({"claim_id": cid, "error": f"Media {media_name} not found in {doc_id}"})
                    continue
                media_sha = hashlib.sha256(z.read(media_name)).hexdigest() if media_name else None
            verified_visual_claims += 1
            visual_confirmation_queue.append({
                "claim_id": cid,
                "doc_id": doc_id,
                "slide": page,
                "slide_media": media_name,
                "media_sha256": media_sha,
                "claimed_value": val,
                "description": claim["description"]
            })
            continue

        # Text-based claim verification
        if doc_id not in page_cache or page not in page_cache[doc_id]:
            quote_failures.append({"claim_id": cid, "error": f"Page {page} unavailable for {doc_id}"})
            continue

        page_norm = normalize_text(page_cache[doc_id][page])
        page_compact = compact_digits(page_norm)
        quote_norm = normalize_text(claim["verbatim_quote"])
        quote_compact = compact_digits(quote_norm)

        if quote_norm not in page_norm and quote_compact not in page_compact:
            quote_failures.append({
                "claim_id": cid,
                "doc_id": doc_id,
                "page": page,
                "error": "VERBATIM_QUOTE_NOT_FOUND",
                "quote": claim["verbatim_quote"]
            })
            continue

        # Layer 2: Verify numeric value appears inside the locked quote
        if val is not None and isinstance(val, (int, float)):
            toks = value_tokens(val)
            if not any(t in quote_compact or t in quote_norm for t in toks):
                value_failures.append({
                    "claim_id": cid,
                    "doc_id": doc_id,
                    "page": page,
                    "value": val,
                    "checked_tokens": toks[:6],
                    "quote": claim["verbatim_quote"],
                    "error": "VALUE_NOT_IN_QUOTE"
                })
                continue

        verified_text_claims += 1

    passed = (len(file_failures) == 0 and len(quote_failures) == 0 and len(value_failures) == 0)
    report = {
        "stage": "Stage 1 — Primary-Source Capture, Quote Lock & Value Consistency",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "passed": passed,
        "summary": {
            "documents_locked": len(doc_hashes),
            "total_claims": len(ev["claims"]),
            "verified_text_claims": verified_text_claims,
            "verified_visual_slide_claims": verified_visual_claims,
            "file_failures": len(file_failures),
            "quote_failures": len(quote_failures),
            "value_failures": len(value_failures)
        },
        "documents": doc_hashes,
        "file_failures": file_failures,
        "quote_failures": quote_failures,
        "value_failures": value_failures,
        "visual_confirmation_queue": visual_confirmation_queue
    }
    args.out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"[STAGE 1] Documents locked: {len(doc_hashes)} | Text claims verified: {verified_text_claims} | "
          f"Visual slide claims queued: {verified_visual_claims}")
    print(f"[STAGE 1] Failures -> files={len(file_failures)}, quotes={len(quote_failures)}, values={len(value_failures)}")
    if not passed:
        for f in file_failures + quote_failures + value_failures:
            print("  FAIL:", f)
        return 1
    print(f"[STAGE 1] GATE PASSED -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
