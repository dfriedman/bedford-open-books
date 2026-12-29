#!/usr/bin/env python3
"""
Stage 4 — Full-Source Cross-Model Red-Team Bundle Builder & Blindness Gate.

Packages a self-contained `harness/redteam_bundle/` folder for an independent second model
(e.g., Claude) or human municipal finance reviewer, including:
  - 00_REDTEAM_INSTRUCTIONS.md (mechanically verified for Pass A blindness — zero leaked target answers)
  - 01_site_index.html & 01_site_data.js (deliverable under review)
  - 02_analysis_packet.json (Stage 2 deterministic computations)
  - 03_quote_audit_report.json (Stage 1 SHA-256 hashes, verbatim quote results & visual slide queue)
  - 04_blind_extraction_template.json (blank schema for Pass A independent extraction from raw filings)
  - 05_primary_extracts/ (full extracted text of primary audited statements, budgets, S&P report & slides)
  - manifest.json (all_gates_passed status + SHA-256 integrity of bundle files)

Exit code: 0 if all gates & blindness checks pass; 1 otherwise.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
HARNESS_DIR = Path(__file__).resolve().parent
OUT_DIR = HARNESS_DIR / "out"
BUNDLE_DIR = HARNESS_DIR / "redteam_bundle"

REDTEAM_INSTRUCTIONS = """# Independent Cross-Model Red-Team & Blind Verification Instructions
## Target: Town of Bedford, NY Municipal Finance Analysis & Resident Website ("Bedford Open Books")

You are acting as an **independent municipal credit and GAAP auditor**. Complete **Pass A strictly BEFORE opening `01_site_index.html`, `01_site_data.js`, or `02_analysis_packet.json`**.

### Pass A — Blind Extraction (Read ONLY `05_primary_extracts/` and `04_blind_extraction_template.json`)
1. Open `04_blind_extraction_template.json` and fill every `null` field strictly from the full primary filing texts in `05_primary_extracts/` (`fs_2025.txt`, `fs_2024.txt`, `fs_2023.txt`, `fs_2022.txt`, `fs_2021.txt`, `sp_2023.txt`, `budget_2026_adopted_top.txt`, `budget_2027_tentative_top.txt`, `sustainability_2025.txt`).
2. Never assume or interpolate missing fields: if a primary text omits a value (for example, tables embedded only as images in the PowerPoint deck), set `null` and flag it for visual slide inspection.
3. Save your completed file as `secondary_extraction.json` for automated diffing against `02_analysis_packet.json`.

### Pass B — Visual Slide-Image Confirmation
1. Review every item listed in `visual_confirmation_queue` inside `03_quote_audit_report.json` against the original `5445_2027_BUDGET_POWER_POINT_002.pptx` slide images (NYSHIP rate table, Bedford Hills homeowner tax bill example, and General/Highway Fund spending charts).
2. Confirm exact transcription and flag any discrepancy.

### Pass C — Full-Source Factual, Accounting & Civic-Framing Red-Team Audit
Now open `01_site_index.html`, `01_site_data.js`, `01_site_app.js`, and `02_analysis_packet.json` and audit ruthlessly against the full primary texts in `05_primary_extracts/` for:
1. **Basis Parity:** Modified-accrual Governmental Fund metrics vs. accrual Government-Wide metrics (ensure no silent blending of GAAP expenses with modified-accrual expenditures, or headline tax levy with library-adjusted levy).
2. **Stock vs. Flow & Pass-Throughs:** Check treatment of ARPA federal pass-throughs, interfund transfers, and cash vs. operating results.
3. **Omission Check:** Identify any material footnote disclosure (tax liens, expired collective bargaining agreements, subsequent events, special district deficits, or actuarial assumptions) that materially qualifies a resident-facing claim.
4. **Civic Tone & Disclaimers:** Verify non-partisan framing, clear unofficial/not-affiliated disclaimers, and accurate labeling of preliminary/tentative vs. adopted budget figures.
"""

BLIND_TEMPLATE = {
    "instructions": "Populate strictly from 05_primary_extracts/ BEFORE opening 01_site_* or 02_analysis_packet.json.",
    "sp_2023": {
        "go_rating": None,
        "outlook": None,
        "population_most_recent": None,
        "market_value_thousands": None,
        "ebi_pct_of_us": None
    },
    "fy2025_audited": {
        "gw_total_net_position": None,
        "gw_unrestricted_net_position": None,
        "gw_total_revenues": None,
        "gw_total_expenses": None,
        "gf_total_revenues": None,
        "gf_total_expenditures": None,
        "gf_unassigned_fund_balance": None,
        "gf_total_fund_balance": None,
        "hw_total_fund_balance": None,
        "sd_total_fund_balance": None,
        "total_gov_fund_balances": None,
        "total_gov_cash_and_equivalents": None,
        "total_gov_investments": None,
        "go_bonds_payable": None,
        "unamortized_bond_premium": None,
        "bans_payable": None,
        "compensated_absences": None,
        "npl_ers": None,
        "npl_pfrs": None,
        "total_opeb_liability": None,
        "opeb_retirees_count": None,
        "opeb_actives_count": None,
        "opeb_paygo_benefit_payments": None,
        "ers_funded_pct": None,
        "pfrs_funded_pct": None,
        "sales_tax_county_dist": None,
        "mortgage_tax": None,
        "safety_inspection_fees": None,
        "arpa_federal_aid": None,
        "bhk_business_sewer_ending_fb": None,
        "bedford_village_lighting_ending_fb": None
    },
    "budgets": {
        "fy2026_library_carveout": None,
        "fy2026_all_funds_levy_after_library": None,
        "fy2026_all_funds_levy_before_library": None,
        "fy2027_tentative_all_funds_appropriations": None,
        "fy2027_tentative_all_funds_levy": None,
        "fy2027_tax_cap_limit": None,
        "fy2027_tax_cap_headroom": None,
        "fy2027_townwide_rate_per_1000": None
    }
}


def check_instructions_blindness(text: str) -> list[str]:
    """Ensure 00_REDTEAM_INSTRUCTIONS.md leaks zero dollar figures or percentage targets before Pass A."""
    leaks = []
    for m in re.finditer(r"\$\d[\d,]*(?:\.\d+)?[BMk]?", text):
        leaks.append(f"Leaked dollar figure in instructions: {m.group(0)}")
    for m in re.finditer(r"\b\d+(?:\.\d+)?%", text):
        leaks.append(f"Leaked percentage in instructions: {m.group(0)}")
    return leaks


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    # Verify Stages 1-3 all passed first
    s1 = json.loads((OUT_DIR / "01_quote_audit_report.json").read_text(encoding="utf-8"))
    s2 = json.loads((OUT_DIR / "02_analysis_packet.json").read_text(encoding="utf-8"))
    s3 = json.loads((OUT_DIR / "03_site_verification_report.json").read_text(encoding="utf-8"))
    if not (s1["passed"] and s2["passed"] and s3["passed"]):
        print("[STAGE 4] ABORT: Prior gates have not all passed.")
        return 1

    leaks = check_instructions_blindness(REDTEAM_INSTRUCTIONS)
    if leaks:
        print("[STAGE 4] BLINDNESS CHECK FAILED:", leaks)
        return 1

    # Preserve any prior cross-model red-team reports or blind extractions before rebuilding bundle
    preserved: dict[str, bytes] = {}
    if BUNDLE_DIR.exists():
        archive_dir = OUT_DIR / "redteam_archive"
        archive_dir.mkdir(parents=True, exist_ok=True)
        for keep_name in ("redteam_report.md", "secondary_extraction.json"):
            kp = BUNDLE_DIR / keep_name
            if kp.exists():
                preserved[keep_name] = kp.read_bytes()
                shutil.copy2(kp, archive_dir / keep_name)
        shutil.rmtree(BUNDLE_DIR)
    extracts_dest = BUNDLE_DIR / "05_primary_extracts"
    extracts_dest.mkdir(parents=True, exist_ok=True)
    for keep_name, raw_bytes in preserved.items():
        (BUNDLE_DIR / keep_name).write_bytes(raw_bytes)

    (BUNDLE_DIR / "00_REDTEAM_INSTRUCTIONS.md").write_text(REDTEAM_INSTRUCTIONS, encoding="utf-8")
    shutil.copy2(BASE_DIR / "website" / "index.html", BUNDLE_DIR / "01_site_index.html")
    shutil.copy2(BASE_DIR / "website" / "data.js", BUNDLE_DIR / "01_site_data.js")
    shutil.copy2(BASE_DIR / "website" / "app.js", BUNDLE_DIR / "01_site_app.js")
    shutil.copy2(OUT_DIR / "02_analysis_packet.json", BUNDLE_DIR / "02_analysis_packet.json")
    shutil.copy2(OUT_DIR / "01_quote_audit_report.json", BUNDLE_DIR / "03_quote_audit_report.json")
    (BUNDLE_DIR / "04_blind_extraction_template.json").write_text(json.dumps(BLIND_TEMPLATE, indent=2), encoding="utf-8")

    primary_files = [
        "fs_2025.txt", "fs_2024.txt", "fs_2023.txt", "fs_2022.txt", "fs_2021.txt",
        "sp_2023.txt", "budget_2025_adopted_top.txt", "budget_2026_adopted_top.txt",
        "budget_2027_tentative_top.txt", "proj_summary_2024_2028.txt",
        "ppt_2027.txt", "sustainability_2025.txt"
    ]
    copied = []
    for fn in primary_files:
        src = BASE_DIR / "extracted" / fn
        if src.exists():
            dst = extracts_dest / fn
            shutil.copy2(src, dst)
            copied.append({"file": f"05_primary_extracts/{fn}", "bytes": dst.stat().st_size, "sha256": sha256_file(dst)})

    manifest = {
        "bundle": "Town of Bedford, NY Municipal Finance — Stage 4 Cross-Model Red-Team Bundle",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "all_gates_passed": True,
        "blindness_check_passed": True,
        "gates": {
            "stage1_quote_lock": s1["passed"],
            "stage2_accounting_invariants": s2["passed"],
            "stage3_site_and_prose": s3["passed"],
        },
        "visual_confirmation_items": len(s1.get("visual_confirmation_queue", [])),
        "primary_extracts_included": len(copied),
        "files": copied
    }
    (BUNDLE_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[STAGE 4] Blindness check PASSED (0 leaks) | Packaged {len(copied)} full primary extracts -> {BUNDLE_DIR}")
    print(f"[STAGE 4] GATE PASSED -> {BUNDLE_DIR / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
