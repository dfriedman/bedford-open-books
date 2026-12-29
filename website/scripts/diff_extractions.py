#!/usr/bin/env python3
"""
Stage 4 — Blind Dual-Extraction Differ (`diff_extractions.py`).

Compares a second model's blind extraction JSON (`secondary_extraction.json`, built from
`04_blind_extraction_template.json` and `05_primary_extracts/`) against our Stage 2
`02_analysis_packet.json` and Stage 1 `bedford_evidence.json`, surfacing every
OMISSION_PRIMARY, OMISSION_SECONDARY, and VALUE_CONFLICT mechanically.

Usage:
    python harness/diff_extractions.py --secondary path/to/secondary_extraction.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

HARNESS_DIR = Path(__file__).resolve().parent
PACKET_PATH = HARNESS_DIR / "out" / "02_analysis_packet.json"


def build_primary_flat(packet: dict[str, Any]) -> dict[str, Any]:
    fy25 = packet["audited_yearly"]["2025"]
    b26 = next(b for b in packet["budgets"] if b["year"] == 2026)
    b27 = next(b for b in packet["budgets"] if b["year"] == 2027)
    sd = {d["name"]: d for d in packet["special_districts_2025"]}
    return {
        "sp_2023.go_rating": "AAA",
        "sp_2023.outlook": "Stable",
        "sp_2023.population_most_recent": packet["constants"]["population"],
        "sp_2023.market_value_thousands": int(packet["constants"]["market_value_2023"] / 1000),
        "sp_2023.ebi_pct_of_us": 203.4,
        "fy2025_audited.gw_total_net_position": fy25["tot_net_pos"],
        "fy2025_audited.gw_unrestricted_net_position": fy25["unrestricted_np"],
        "fy2025_audited.gw_total_revenues": 51415535,
        "fy2025_audited.gw_total_expenses": 42059319,
        "fy2025_audited.gf_total_revenues": fy25["gf_rev"],
        "fy2025_audited.gf_total_expenditures": fy25["gf_exp"],
        "fy2025_audited.gf_unassigned_fund_balance": fy25["gf_unassigned"],
        "fy2025_audited.gf_total_fund_balance": fy25["gf_total_fb"],
        "fy2025_audited.hw_total_fund_balance": fy25["hw_fb"],
        "fy2025_audited.sd_total_fund_balance": fy25["sd_fb"],
        "fy2025_audited.total_gov_fund_balances": fy25["tot_fb"],
        "fy2025_audited.total_gov_cash_and_equivalents": 40702674,
        "fy2025_audited.total_gov_investments": 1016731,
        "fy2025_audited.go_bonds_payable": fy25["go_bonds"],
        "fy2025_audited.unamortized_bond_premium": 1325577,
        "fy2025_audited.bans_payable": fy25["bans"],
        "fy2025_audited.compensated_absences": 2050988,
        "fy2025_audited.npl_ers": 3797686,
        "fy2025_audited.npl_pfrs": 7164225,
        "fy2025_audited.total_opeb_liability": fy25["opeb"],
        "fy2025_audited.opeb_retirees_count": packet["constants"]["opeb_retirees_2025"],
        "fy2025_audited.opeb_actives_count": packet["constants"]["opeb_actives_2025"],
        "fy2025_audited.opeb_paygo_benefit_payments": fy25["opeb_paid"],
        "fy2025_audited.ers_funded_pct": 93.08,
        "fy2025_audited.pfrs_funded_pct": 87.53,
        "fy2025_audited.sales_tax_county_dist": fy25["sales_tax"],
        "fy2025_audited.mortgage_tax": fy25["mortgage_tax"],
        "fy2025_audited.safety_inspection_fees": fy25["safety_insp"],
        "fy2025_audited.arpa_federal_aid": packet["constants"]["arpa_2025_passthrough"],
        "fy2025_audited.bhk_business_sewer_ending_fb": sd["BHK Business Sewer District"]["fb25"],
        "fy2025_audited.bedford_village_lighting_ending_fb": sd["Bedford Village Lighting"]["fb25"],
        "budgets.fy2026_library_carveout": packet["constants"]["library_carveout_2026"],
        "budgets.fy2026_all_funds_levy_after_library": b26["allLevy"],
        "budgets.fy2026_all_funds_levy_before_library": b26["allLevyWithLib"],
        "budgets.fy2027_tentative_all_funds_appropriations": b27["allApprop"],
        "budgets.fy2027_tentative_all_funds_levy": b27["allLevy"],
        "budgets.fy2027_tax_cap_limit": b27["capLimit"],
        "budgets.fy2027_tax_cap_headroom": b27["headroom"],
        "budgets.fy2027_townwide_rate_per_1000": b27["twRate"],
    }


def flatten(d: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in d.items():
        if k == "instructions":
            continue
        nk = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(flatten(v, nk))
        else:
            out[nk] = v
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--secondary", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=HARNESS_DIR / "out" / "04_diff_report.json")
    args = ap.parse_args()

    packet = json.loads(PACKET_PATH.read_text(encoding="utf-8"))
    primary = build_primary_flat(packet)
    secondary = flatten(json.loads(args.secondary.read_text(encoding="utf-8")))

    diffs = []
    matches = 0
    for key in sorted(set(primary) | set(secondary)):
        p_val = primary.get(key)
        s_val = secondary.get(key)
        if p_val is None and s_val is not None:
            diffs.append({"field": key, "type": "OMISSION_PRIMARY", "primary": p_val, "secondary": s_val})
        elif p_val is not None and s_val is None:
            diffs.append({"field": key, "type": "OMISSION_SECONDARY", "primary": p_val, "secondary": s_val})
        elif isinstance(p_val, (int, float)) and isinstance(s_val, (int, float)):
            if abs(float(p_val) - float(s_val)) > 0.01:
                diffs.append({"field": key, "type": "VALUE_CONFLICT", "primary": p_val, "secondary": s_val})
            else:
                matches += 1
        elif str(p_val).strip().lower() != str(s_val).strip().lower():
            diffs.append({"field": key, "type": "VALUE_CONFLICT", "primary": p_val, "secondary": s_val})
        else:
            matches += 1

    res = {"matches": matches, "diffs_count": len(diffs), "passed": len(diffs) == 0, "diffs": diffs}
    args.out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"[DIFF] Matches: {matches} | Discrepancies: {len(diffs)}")
    for d in diffs:
        print(" ", d)
    return 0 if not diffs else 1


if __name__ == "__main__":
    sys.exit(main())
