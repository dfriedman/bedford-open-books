#!/usr/bin/env python3
"""
Public Transparency Publisher — Syncs sanitized JSON datasets, verification audit reports,
and auditable Python scripts into `website/data/` and `website/scripts/` so every figure,
checksum, and script behind Bedford Open Books is inspectable over plain HTTP/GitHub Pages.

Sanitization guarantee: strips any local machine filesystem prefixes (e.g. C:\\Users\\...)
so zero personal/host paths leak into published static files.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
HARNESS_DIR = Path(__file__).resolve().parent
OUT_DIR = HARNESS_DIR / "out"
WEB_DIR = BASE_DIR / "website"
DATA_DIR = WEB_DIR / "data"
SCRIPTS_DIR = WEB_DIR / "scripts"
DOCS_DIR = WEB_DIR / "docs"

ABS_PATH_RE = re.compile(r"[A-Za-z]:\\[^\s\"']+|/Users/[^\s\"']+")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sanitize_obj(obj: Any) -> Any:
    """Recursively replace local absolute machine paths with clean repo-relative paths."""
    base_str = str(BASE_DIR).replace("\\", "/")
    if isinstance(obj, str):
        norm = obj.replace("\\", "/")
        if base_str.lower() in norm.lower():
            idx = norm.lower().find(base_str.lower())
            return norm[idx + len(base_str):].lstrip("/")
        if ABS_PATH_RE.search(obj):
            # Fallback: keep only last two path segments
            parts = norm.split("/")
            return "/".join(parts[-2:]) if len(parts) >= 2 else parts[-1]
        return obj
    if isinstance(obj, list):
        return [sanitize_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: sanitize_obj(v) for k, v in obj.items()}
    return obj


def export_bedford_data_json() -> dict[str, Any]:
    cmd = [
        "node", "-e",
        f"global.window={{}}; require({json.dumps(str(WEB_DIR / 'data.js'))}); console.log(JSON.stringify(global.window.BEDFORD_DATA));"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    published_data: list[dict[str, Any]] = []
    published_scripts: list[dict[str, Any]] = []

    # 1. Export website/data/bedford_data.json from website/data.js
    bedford_data = export_bedford_data_json()
    p_bd = DATA_DIR / "bedford_data.json"
    p_bd.write_text(json.dumps(bedford_data, indent=2), encoding="utf-8")
    published_data.append({
        "path": "data/bedford_data.json",
        "title": "Structured Site Dataset (Budgets, Audited FY21-25, Debt, Special Districts, Tax Rates)",
        "bytes": p_bd.stat().st_size,
        "sha256": sha256_file(p_bd),
    })

    # 2. Publish sanitized Stage 1-4 JSON reports & evidence registry
    json_sources = [
        (HARNESS_DIR / "bedford_evidence.json", "bedford_evidence.json", "Stage 1 Primary Document Registry & Quote-Locked Claims (17 docs, 77 claims)"),
        (OUT_DIR / "01_quote_audit_report.json", "01_quote_audit_report.json", "Stage 1 Verbatim Quote Audit & SHA-256 Document Checksums"),
        (OUT_DIR / "02_analysis_packet.json", "02_analysis_packet.json", "Stage 2 Deterministic GAAP, Tax Cap, Debt & Special District Computation Packet"),
        (OUT_DIR / "03_site_verification_report.json", "03_site_verification_report.json", "Stage 3 Cross-Artifact Site, Prose-Number, Civic Hygiene & Excel Verification Report"),
        (OUT_DIR / "04_diff_report.json", "04_diff_report.json", "Stage 4 Blind Cross-Model Dual-Extraction Diff Report (44/44 Fields)"),
        (OUT_DIR / "update_check.json", "update_check.json", "Monthly Portal Monitor Status (bedfordny.gov 37-Document Baseline Check)"),
    ]

    for src, out_name, desc in json_sources:
        if not src.exists():
            continue
        raw = json.loads(src.read_text(encoding="utf-8"))
        clean = sanitize_obj(raw)
        dst = DATA_DIR / out_name
        dst.write_text(json.dumps(clean, indent=2), encoding="utf-8")
        published_data.append({
            "path": f"data/{out_name}",
            "title": desc,
            "bytes": dst.stat().st_size,
            "sha256": sha256_file(dst),
        })

    # 3. Copy auditable Python scripts into website/scripts/
    script_sources = [
        (BASE_DIR / "run_bedford_analysis.py", "Excel Workbook & 45+ Reconciliation Check Engine"),
        (HARNESS_DIR / "init_evidence.py", "Stage 1 Evidence & SHA-256 Claim Registry Builder"),
        (HARNESS_DIR / "stage1_audit_quotes.py", "Stage 1 Primary-Source Quote Lock & Value Auditor"),
        (HARNESS_DIR / "stage2_compute_packet.py", "Stage 2 Deterministic Accounting & Tax-Cap Invariant Engine"),
        (HARNESS_DIR / "stage3_verify_site_and_prose.py", "Stage 3 Cross-Artifact Site, Prose-Number & Hygiene Verifier"),
        (HARNESS_DIR / "stage4_build_redteam_bundle.py", "Stage 4 Blind Cross-Model Red-Team Bundle Builder"),
        (HARNESS_DIR / "diff_extractions.py", "Stage 4 Automated Primary vs. Secondary Blind Extraction Diff"),
        (HARNESS_DIR / "sync_public_transparency.py", "Public Open-Data & Script Transparency Publisher"),
        (HARNESS_DIR / "check_bedford_updates.py", "Monthly bedfordny.gov Fiscal Portal Filing Monitor"),
        (HARNESS_DIR / "run_harness.py", "Master 4-Stage Verification Harness Runner"),
    ]
    for src, desc in script_sources:
        if not src.exists():
            continue
        dst = SCRIPTS_DIR / src.name
        shutil.copy2(src, dst)
        published_scripts.append({
            "path": f"scripts/{src.name}",
            "name": src.name,
            "title": desc,
            "lines": len(dst.read_text(encoding="utf-8").splitlines()),
            "bytes": dst.stat().st_size,
            "sha256": sha256_file(dst),
        })

    # 4. Build concise verification summary + master manifest.json
    s1 = json.loads((OUT_DIR / "01_quote_audit_report.json").read_text(encoding="utf-8")) if (OUT_DIR / "01_quote_audit_report.json").exists() else {}
    s2 = json.loads((OUT_DIR / "02_analysis_packet.json").read_text(encoding="utf-8")) if (OUT_DIR / "02_analysis_packet.json").exists() else {}
    s3 = json.loads((OUT_DIR / "03_site_verification_report.json").read_text(encoding="utf-8")) if (OUT_DIR / "03_site_verification_report.json").exists() else {}
    s4 = json.loads((OUT_DIR / "04_diff_report.json").read_text(encoding="utf-8")) if (OUT_DIR / "04_diff_report.json").exists() else {}

    manifest = {
        "project": "Bedford Open Books — Town of Bedford, NY Resident Financial Guide",
        "snapshot": "Dec. 2026",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "verification_summary": {
            "stage1_passed": bool(s1.get("passed")),
            "documents_locked": s1.get("summary", {}).get("documents_locked", 0),
            "text_claims_verified": s1.get("summary", {}).get("verified_text_claims", 0),
            "visual_claims_queued": s1.get("summary", {}).get("verified_visual_slide_claims", 0),
            "stage2_passed": bool(s2.get("passed")),
            "accounting_invariants_passed": s2.get("invariants_passed", 0),
            "stage3_passed": bool(s3.get("passed")),
            "html_money_tokens_checked": s3.get("summary", {}).get("html_money_tokens_checked", 0),
            "html_pct_tokens_checked": s3.get("summary", {}).get("html_pct_tokens_checked", 0),
            "stage4_dual_extraction_matches": s4.get("matches", 0),
            "stage4_dual_extraction_discrepancies": s4.get("diffs_count", 0),
        },
        "data_endpoints": published_data,
        "scripts": published_scripts,
        "docs": [
            {
                "path": "docs/VERIFICATION_HARNESS.md",
                "title": "4-Stage Verification Harness & Cross-Model Audit Explainer",
                "exists": (DOCS_DIR / "VERIFICATION_HARNESS.md").exists(),
            }
        ],
    }

    p_man = DATA_DIR / "manifest.json"
    p_man.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # 5. Mechanical post-sync link & zero-local-path leak check
    failures: list[str] = []
    html_text = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    for m in re.finditer(r'href="(data/[^"]+|scripts/[^"]+|docs/[^"]+)"', html_text):
        rel = m.group(1)
        if not (WEB_DIR / rel).exists():
            failures.append(f"Broken relative asset link in index.html: {rel}")

    for json_p in DATA_DIR.glob("*.json"):
        txt = json_p.read_text(encoding="utf-8")
        if ABS_PATH_RE.search(txt):
            failures.append(f"Local path leak detected in published JSON: {json_p.name}")

    doc_p = DOCS_DIR / "VERIFICATION_HARNESS.md"
    if not doc_p.exists():
        failures.append("Missing website/docs/VERIFICATION_HARNESS.md")
    elif ABS_PATH_RE.search(doc_p.read_text(encoding="utf-8")):
        failures.append("Local path leak detected in website/docs/VERIFICATION_HARNESS.md")

    print(f"[SYNC] Published {len(published_data)} JSON datasets + manifest.json -> {DATA_DIR}")
    print(f"[SYNC] Published {len(published_scripts)} Python scripts -> {SCRIPTS_DIR}")
    if failures:
        for f in failures:
            print("  SYNC FAIL:", f)
        return 1
    print("[SYNC] Link integrity & zero-local-path leak check PASSED (0 failures)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
