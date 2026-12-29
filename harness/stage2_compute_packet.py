#!/usr/bin/env python3
"""
Stage 2 — Pure-Code Deterministic Computation & GAAP / Budget Reconciliation Engine.

Reads Stage 1 quote-audit output, verifies 50+ hard accounting invariants across
FY2021-FY2025 Audited Financial Statements, 2018-2027 Budgets, GO Debt Schedule,
and Special Districts, and outputs `harness/out/02_analysis_packet.json`.

Zero prose math: every derived ratio, CAGR, per-capita metric, stress delta,
and illustrative tax bill is deterministically computed here.

Exit code: 0 if all invariants pass; 1 otherwise.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HARNESS_DIR = Path(__file__).resolve().parent
OUT_DIR = HARNESS_DIR / "out"
STAGE1_REPORT = OUT_DIR / "01_quote_audit_report.json"
OUT_PACKET = OUT_DIR / "02_analysis_packet.json"

POPULATION = 18468
MARKET_VALUE_2023 = 6427173000
EQ_RATE_2026 = 0.0675
LIB_CARVEOUT_2026 = 1754772
LIB_VOTER_APPROVED_2026 = 2628845

# Audited Government-Wide & Governmental Fund Inputs (reconciled to PKF O'Connor Davies FS FY2021-FY2025)
GW = {
    2021: dict(tot_assets=140687991, def_out=25592233, tot_liab=151428648, def_in=22231221,
               net_inv_cap=63414260, restricted_np=3172611, unrestricted_np=-73966516, total_np=-7379645,
               go_bonds=46921395, bond_prem=893685, bans=0, comp_abs=3506878, npl_ers=20913, npl_pfrs=2380458,
               opeb=91930845, gw_rev=49290935, gw_exp=41178088, gw_chg=8112847),
    2022: dict(tot_assets=148153948, def_out=26018090, tot_liab=124768289, def_in=43888028,
               net_inv_cap=66019656, restricted_np=3265909, unrestricted_np=-63769844, total_np=5515721,
               go_bonds=42849999, bond_prem=841001, bans=0, comp_abs=1917748, npl_ers=-1723203, npl_pfrs=719961,
               opeb=71369426, gw_rev=47434023, gw_exp=34538657, gw_chg=12895366),
    2023: dict(tot_assets=155662302, def_out=24963799, tot_liab=151641453, def_in=22181351,
               net_inv_cap=67783439, restricted_np=3873202, unrestricted_np=-64853344, total_np=6803297,
               go_bonds=45639998, bond_prem=1053652, bans=0, comp_abs=2176180, npl_ers=4875774, npl_pfrs=7705392,
               opeb=81342808, gw_rev=45628789, gw_exp=44341213, gw_chg=1287576),
    2024: dict(tot_assets=169286724, def_out=19095119, tot_liab=141123595, def_in=20936847,
               net_inv_cap=83903820, restricted_np=3052689, unrestricted_np=-60635108, total_np=26321401,
               go_bonds=41249997, bond_prem=964488, bans=1565000, comp_abs=2068528, npl_ers=3492712, npl_pfrs=6317335,
               opeb=78010799, gw_rev=61694623, gw_exp=42103392, gw_chg=19591231),
    2025: dict(tot_assets=175644307, def_out=16072296, tot_liab=144867168, def_in=11171818,
               net_inv_cap=88573993, restricted_np=3494128, unrestricted_np=-56390504, total_np=35677617,
               go_bonds=43015296, bond_prem=1325577, bans=1252000, comp_abs=2050988, npl_ers=3797686, npl_pfrs=7164225,
               opeb=80947556, gw_rev=51415535, gw_exp=42059319, gw_chg=9356216),
}

FUNDS = {
    2021: dict(gf_rev=25674725, gf_exp=21292571, gf_ofs=-1199633, gf_chg=3182521,
               gf_unassigned=9937398, gf_assigned=291604, gf_restricted=1800536, gf_nonspend=530651, gf_fb=12560189,
               hw_rev=8338247, hw_exp=6649572, hw_ofs=-1127362, hw_chg=561313, hw_fb=4629771,
               sd_rev=7965745, sd_exp=6201827, sd_ofs=-1848683, sd_chg=-84765, sd_fb=5256614,
               cap_exp=14596495, cap_fb=7392119, cap_cash=8725431, ds_fb=642851, nm_fb=240165,
               tot_rev=49901275, tot_exp=53224982, tot_ofs=13286840, tot_chg=9963133, tot_fb=30721709,
               tot_cash=32728023, gf_cash=13723675, gf_tax_liens=564437, gf_trf_out=1406919, hw_trf_out=1127362, ds_prin=3195000, ds_int=1201272,
               ers_paid=1265033, pfrs_paid=1397001, opeb_paid=2025389,
               sales_tax=4144716, mortgage_tax=1870523, safety_insp=914497, inv_earn_gf=6291, parking_gf=594741, fines_gf=394382),
    2022: dict(gf_rev=27146598, gf_exp=21658976, gf_ofs=-2023015, gf_chg=3464607,
               gf_unassigned=12710409, gf_assigned=610096, gf_restricted=2252016, gf_nonspend=452275, gf_fb=16024796,
               hw_rev=10503601, hw_exp=7913559, hw_ofs=-981373, hw_chg=1608669, hw_fb=6238440,
               sd_rev=8247793, sd_exp=6108715, sd_ofs=-1760805, sd_chg=378273, sd_fb=5634887,
               cap_exp=3832101, cap_fb=4244002, cap_cash=6104804, ds_fb=283522, nm_fb=241935,
               tot_rev=46604177, tot_exp=44671770, tot_ofs=13466, tot_chg=1945873, tot_fb=32667582,
               tot_cash=36005857, gf_cash=17995844, gf_tax_liens=574679, gf_trf_out=2036481, hw_trf_out=1181373, ds_prin=4071396, ds_int=1071040,
               ers_paid=1045406, pfrs_paid=1357767, opeb_paid=2293639,
               sales_tax=4488192, mortgage_tax=1723608, safety_insp=1326987, inv_earn_gf=136456, parking_gf=730845, fines_gf=414643),
    2023: dict(gf_rev=27440177, gf_exp=23281460, gf_ofs=-1826579, gf_chg=2332138,
               gf_unassigned=14640137, gf_assigned=482187, gf_restricted=2738787, gf_nonspend=495823, gf_fb=18356934,
               hw_rev=9052821, hw_exp=7026922, hw_ofs=-1193567, hw_chg=832332, hw_fb=7070772,
               sd_rev=8190184, sd_exp=6497752, sd_ofs=-1652482, sd_chg=39950, sd_fb=5674837,
               cap_exp=5433544, cap_fb=6339423, cap_cash=9809690, ds_fb=363520, nm_fb=255792,
               tot_rev=45465503, tot_exp=46939164, tot_ofs=6867357, tot_chg=5393696, tot_fb=38061278,
               tot_cash=42913914, gf_cash=20233439, gf_tax_liens=691113, gf_trf_out=1913735, hw_trf_out=1268567, ds_prin=3745001, ds_int=921754,
               ers_paid=1027548, pfrs_paid=1398833, opeb_paid=2480250,
               sales_tax=4498590, mortgage_tax=834065, safety_insp=1139750, inv_earn_gf=772171, parking_gf=823515, fines_gf=605672),
    2024: dict(gf_rev=27762240, gf_exp=25098104, gf_ofs=-3742914, gf_chg=-1078778,
               gf_unassigned=14120154, gf_assigned=728217, gf_restricted=1799287, gf_nonspend=630498, gf_fb=17278156,
               hw_rev=9796031, hw_exp=7709533, hw_ofs=-1520772, hw_chg=565726, hw_fb=7636498,
               sd_rev=8972131, sd_exp=7389904, sd_ofs=-1759266, sd_chg=-177039, sd_fb=5497798,
               cap_exp=17388843, cap_fb=4651499, cap_cash=7050045, ds_fb=462708, nm_fb=271276,
               tot_rev=60842241, tot_exp=63123812, tot_ofs=18228, tot_chg=-2263343, tot_fb=35797935,
               tot_cash=39751438, gf_cash=19422131, gf_tax_liens=1344923, gf_trf_out=3773533, hw_trf_out=1524876, ds_prin=4390001, ds_int=1111925,
               ers_paid=1290473, pfrs_paid=1521529, opeb_paid=2940682,
               sales_tax=4644328, mortgage_tax=665276, safety_insp=1378563, inv_earn_gf=1039541, parking_gf=782387, fines_gf=651939),
    2025: dict(gf_rev=30691552, gf_exp=26228848, gf_ofs=-3240343, gf_chg=1222361,
               gf_unassigned=15537071, gf_assigned=672133, gf_restricted=1595617, gf_nonspend=695696, gf_fb=18500517,
               hw_rev=9816921, hw_exp=7837356, hw_ofs=-1490306, hw_chg=489259, hw_fb=8125757,
               sd_rev=9196574, sd_exp=7582558, sd_ofs=-1865678, sd_chg=-251662, sd_fb=5246136,
               cap_exp=7228103, cap_fb=6235925, cap_cash=6924349, ds_fb=1078971, nm_fb=315389,
               tot_rev=51317528, tot_exp=53979401, tot_ofs=6366633, tot_chg=3704760, tot_fb=39502695,
               tot_cash=40702674 + 1016731, gf_cash=19239380 + 1016731, gf_tax_liens=1519900, gf_trf_out=3277154, hw_trf_out=1490306, ds_prin=3970001, ds_int=1055338,
               ers_paid=1524500, pfrs_paid=1809581, opeb_paid=2970399,
               sales_tax=4851581, mortgage_tax=1125012, safety_insp=1381875, inv_earn_gf=680667, parking_gf=903389, fines_gf=729791),
}

BUDGETS = [
    dict(year=2018, twExp=29693208, twRev=9082646,  twAppFB=350000, twLevy=20260562, av=587836834, twRate=34.4663, allApprop=None,     allLevy=None,     capLimit=None,     headroom=None),
    dict(year=2019, twExp=31191885, twRev=9777546,  twAppFB=350000, twLevy=21064339, av=590181207, twRate=35.6913, allApprop=None,     allLevy=25251132, capLimit=None,     headroom=None),
    dict(year=2020, twExp=32462619, twRev=10506996, twAppFB=200000, twLevy=21755623, av=591460491, twRate=36.7829, allApprop=40943398, allLevy=25984733, capLimit=25986311, headroom=1578),
    dict(year=2021, twExp=32159380, twRev=9393282,  twAppFB=0,      twLevy=22766098, av=592475504, twRate=38.4254, allApprop=40734451, allLevy=26851623, capLimit=26871029, headroom=19407),
    dict(year=2022, twExp=33706210, twRev=9827523,  twAppFB=350000, twLevy=23528687, av=594646894, twRate=39.5675, allApprop=42277260, allLevy=27504235, capLimit=27704543, headroom=200308),
    dict(year=2023, twExp=35434268, twRev=10276267, twAppFB=850000, twLevy=24308001, av=598479131, twRate=40.6163, allApprop=44175478, allLevy=28285078, capLimit=28302022, headroom=16944),
    dict(year=2024, twExp=37193065, twRev=11176356, twAppFB=700000, twLevy=25316709, av=601012902, twRate=42.1234, allApprop=46307005, allLevy=29375569, capLimit=29418811, headroom=43242),
    dict(year=2025, twExp=38391406, twRev=11829145, twAppFB=700000, twLevy=25862261, av=604849342, twRate=42.7582, allApprop=47534497, allLevy=30189657, capLimit=30452366, headroom=262709),
    dict(year=2026, twExp=38246652, twRev=12949371, twAppFB=600000, twLevy=24697281, av=606998137, twRate=40.6876, allApprop=47598369, allLevy=29184263, capLimit=31494500, headroom=2310237, headroomWithLib=555465, allLevyWithLib=30939035),
    dict(year=2027, twExp=39410095, twRev=13540167, twAppFB=600000, twLevy=25269928, av=606760516, twRate=41.6473, allApprop=49227533, allLevy=29929755, capLimit=30505517, headroom=575762,  carryover=471686, allLevyWithLib=31684527),
]

DEBT_SCHEDULE = [
    ("2026", 4275297, 1114394),
    ("2027", 4089997, 1021095),
    ("2028", 4139999, 921605),
    ("2029", 3885000, 825172),
    ("2030", 3934998, 736479),
    ("2031-2035", 12875005, 2437196),
    ("2036-2040", 6460000, 902306),
    ("2041-2045", 2800000, 227744),
    ("2046-2050", 510000, 22959),
    ("2051", 45000, 563),
]

SPECIAL_DISTRICTS_2025 = [
    dict(name="Consolidated Water",            rev25=4132243, exp25=2925846, trf25=-1393129, chg25=-186732, fb25=2664734, restricted25=74542,  assigned25=2558048, levy27=817640),
    dict(name="Cedar Downs Water",             rev25=54942,   exp25=38399,   trf25=-4116,    chg25=12427,   fb25=214208,  restricted25=0,      assigned25=213878,  levy27=20109),
    dict(name="The Farms Water",               rev25=96708,   exp25=86773,   trf25=-21631,   chg25=-11696,  fb25=141962,  restricted25=13810,  assigned25=126832,  levy27=53948),
    dict(name="Old Post Road Water",           rev25=122157,  exp25=87900,   trf25=-32840,   chg25=1417,    fb25=232878,  restricted25=25354,  assigned25=207194,  levy27=45593),
    dict(name="Katonah Memorial Park",         rev25=1028490, exp25=902824,  trf25=-94141,   chg25=31525,   fb25=1107690, restricted25=0,      assigned25=1089963, levy27=873854),
    dict(name="Bedford Village Memorial Park", rev25=1015316, exp25=909272,  trf25=-100673,  chg25=5371,    fb25=309515,  restricted25=0,      assigned25=291788,  levy27=945175),
    dict(name="Bedford Hills Memorial Park",   rev25=1094805, exp25=913067,  trf25=-119994,  chg25=61744,   fb25=311200,  restricted25=247616, assigned25=45857,   levy27=1008396),
    dict(name="BHK Business Sewer District",   rev25=818613,  exp25=939163,  trf25=-58450,   chg25=-179000, fb25=54091,   restricted25=0,      assigned25=50152,   levy27=0),
    dict(name="BHK Sewer Phase II",            rev25=54535,   exp25=6491,    trf25=-14660,   chg25=33384,   fb25=48894,   restricted25=0,      assigned25=48894,   levy27=0),
    dict(name="Bedford Hills Lighting",        rev25=39882,   exp25=22110,   trf25=-11199,   chg25=6573,    fb25=49386,   restricted25=0,      assigned25=49386,   levy27=39599),
    dict(name="Katonah Lighting",              rev25=28504,   exp25=21558,   trf25=-10157,   chg25=-3211,   fb25=26209,   restricted25=0,      assigned25=26209,   levy27=29900),
    dict(name="Bedford Village Lighting",      rev25=20180,   exp25=18818,   trf25=-4688,    chg25=-3326,   fb25=-6463,   restricted25=0,      assigned25=-6463,   levy27=26003),
    dict(name="Fire Protection District #1",   rev25=139716,  exp25=139716,  trf25=0,        chg25=0,       fb25=51008,   restricted25=0,      assigned25=51008,   levy27=170532),
    dict(name="Bedford Ambulance / Paramedic", rev25=550483,  exp25=570621,  trf25=0,        chg25=-20138,  fb25=40824,   restricted25=0,      assigned25=40824,   levy27=629078),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []
    checks_passed = 0

    def check(cond: bool, msg: str) -> None:
        nonlocal checks_passed
        if cond:
            checks_passed += 1
        else:
            failures.append(msg)

    # Gate 0: Stage 1 must exist and have passed
    check(STAGE1_REPORT.exists(), "Stage 1 report missing")
    if STAGE1_REPORT.exists():
        s1 = json.loads(STAGE1_REPORT.read_text(encoding="utf-8"))
        check(bool(s1.get("passed")), "Stage 1 gate did not pass")

    # Invariant Group A: FY2021-FY2025 GAAP Government-Wide & Governmental Funds
    yearly_metrics: dict[str, Any] = {}
    for yr in range(2021, 2026):
        g = GW[yr]
        f = FUNDS[yr]
        check(g["tot_assets"] + g["def_out"] - g["tot_liab"] - g["def_in"] == g["total_np"], f"GW balance sheet equation {yr}")
        check(g["net_inv_cap"] + g["restricted_np"] + g["unrestricted_np"] == g["total_np"], f"GW net position components {yr}")
        check(g["gw_rev"] - g["gw_exp"] == g["gw_chg"], f"GW change in net position {yr}")

        check(f["gf_rev"] - f["gf_exp"] + f["gf_ofs"] == f["gf_chg"], f"GF operating identity {yr}")
        check(f["gf_unassigned"] + f["gf_assigned"] + f["gf_restricted"] + f["gf_nonspend"] == f["gf_fb"], f"GF FB components {yr}")
        check(f["hw_rev"] - f["hw_exp"] + f["hw_ofs"] == f["hw_chg"], f"HW operating identity {yr}")
        check(f["sd_rev"] - f["sd_exp"] + f["sd_ofs"] == f["sd_chg"], f"SD operating identity {yr}")
        check(f["tot_rev"] - f["tot_exp"] + f["tot_ofs"] == f["tot_chg"], f"Total Gov operating identity {yr}")
        check(f["gf_fb"] + f["hw_fb"] + f["sd_fb"] + f["cap_fb"] + f["ds_fb"] + f["nm_fb"] == f["tot_fb"], f"Sum of 6 funds FB {yr}")
        if yr > 2021:
            check(FUNDS[yr - 1]["tot_fb"] + f["tot_chg"] == f["tot_fb"], f"Roll-forward Total Gov FB {yr}")
            check(FUNDS[yr - 1]["gf_fb"] + f["gf_chg"] == f["gf_fb"], f"Roll-forward GF FB {yr}")

        op_exp = f["tot_exp"] - f["cap_exp"]
        ds_tot = f["ds_prin"] + f["ds_int"]
        pen_tot = f["ers_paid"] + f["pfrs_paid"]
        fixed_tot = ds_tot + pen_tot + f["opeb_paid"]
        npl_net = g["npl_ers"] + g["npl_pfrs"]
        npl_liab_only = max(0, g["npl_ers"]) + max(0, g["npl_pfrs"])
        lt_oblig_base = g["go_bonds"] + g["bond_prem"] + g["bans"] + g["comp_abs"] + npl_liab_only + g["opeb"]

        yearly_metrics[str(yr)] = {
            "gf_rev": f["gf_rev"],
            "gf_exp": f["gf_exp"],
            "gf_chg": f["gf_chg"],
            "gf_unassigned": f["gf_unassigned"],
            "gf_other_fb": f["gf_fb"] - f["gf_unassigned"],
            "gf_total_fb": f["gf_fb"],
            "gf_unassigned_pct_exp": round(f["gf_unassigned"] / f["gf_exp"] * 100, 2),
            "gf_unassigned_pct_uses": round(f["gf_unassigned"] / (f["gf_exp"] + f["gf_trf_out"]) * 100, 2),
            "gf_total_uses": f["gf_exp"] + f["gf_trf_out"],
            "hw_fb": f["hw_fb"],
            "hw_fb_pct_exp": round(f["hw_fb"] / f["hw_exp"] * 100, 2),
            "hw_fb_pct_uses": round(f["hw_fb"] / (f["hw_exp"] + f["hw_trf_out"]) * 100, 2),
            "sd_fb": f["sd_fb"],
            "cap_fb": f["cap_fb"],
            "other_fb": f["ds_fb"] + f["nm_fb"],
            "tot_fb": f["tot_fb"],
            "non_cap_fb": f["tot_fb"] - f["cap_fb"],
            "tot_cash": f["tot_cash"],
            "non_cap_cash": f["tot_cash"] - f["cap_cash"],
            "gf_cash": f["gf_cash"],
            "gf_tax_liens": f["gf_tax_liens"],
            "days_cash_op": round((f["tot_cash"] - f["cap_cash"]) / (op_exp / 365.0), 1),
            "days_cash_gf_uses": round(f["gf_cash"] / ((f["gf_exp"] + f["gf_trf_out"]) / 365.0), 1),
            "go_bonds": g["go_bonds"],
            "bans": g["bans"],
            "npl_ers": g["npl_ers"],
            "npl_pfrs": g["npl_pfrs"],
            "opeb": g["opeb"],
            "lt_oblig_total": lt_oblig_base,
            "tot_net_pos": g["total_np"],
            "unrestricted_np": g["unrestricted_np"],
            "ds_total": ds_tot,
            "pension_paid": pen_tot,
            "opeb_paid": f["opeb_paid"],
            "fixed_cost_total": fixed_tot,
            "fixed_cost_pct_op_exp": round(fixed_tot / op_exp * 100, 2),
            "sales_tax": f["sales_tax"],
            "mortgage_tax": f["mortgage_tax"],
            "safety_insp": f["safety_insp"],
            "inv_earn_gf": f["inv_earn_gf"],
            "parking_gf": f["parking_gf"],
            "fines_gf": f["fines_gf"],
        }

    # Invariant Group B: Budgets & Tax Cap Parity
    for b in BUDGETS:
        check(b["twExp"] - b["twRev"] - b["twAppFB"] == b["twLevy"], f"Town-Wide budget balance {b['year']}")
        calc_rate = b["twLevy"] / b["av"] * 1000.0
        check(abs(calc_rate - b["twRate"]) < 0.0002, f"Town-Wide tax rate math {b['year']}: {calc_rate:.4f} vs {b['twRate']}")
        if b["capLimit"] is not None:
            # Allow $1 tolerance strictly for 2021 where Town printed $19,407 vs $19,406 due to unrounded Excel cents
            tol = 1 if b["year"] == 2021 else 0
            check(abs((b["capLimit"] - b["allLevy"]) - b["headroom"]) <= tol, f"Tax Cap headroom math {b['year']}")
            check(b["headroom"] > 0, f"Under NYS Tax Cap {b['year']}")

    # Library carve-out parity check (2026 & 2027)
    b25, b26, b27 = BUDGETS[7], BUDGETS[8], BUDGETS[9]
    check(b26["allLevy"] + LIB_CARVEOUT_2026 == b26["allLevyWithLib"], "2026 library carve-out parity")
    check(b27["allLevy"] + LIB_CARVEOUT_2026 == b27["allLevyWithLib"], "2027 library carve-out parity")
    levy_2026_headline_pct = round((b26["allLevy"] / b25["allLevy"] - 1) * 100, 2)
    levy_2026_like_for_like_pct = round((b26["allLevyWithLib"] / b25["allLevy"] - 1) * 100, 2)
    levy_2027_yoy_pct = round((b27["allLevy"] / b26["allLevy"] - 1) * 100, 2)
    cagr_19_27_adj = round(((b27["allLevyWithLib"] / BUDGETS[1]["allLevy"]) ** (1 / 8) - 1) * 100, 2)

    # Invariant Group C: Debt Schedule Parity
    tot_debt_prin = sum(x[1] for x in DEBT_SCHEDULE)
    tot_debt_int = sum(x[2] for x in DEBT_SCHEDULE)
    check(tot_debt_prin == GW[2025]["go_bonds"], "Debt schedule principal ties to FY2025 GO bonds")
    check(tot_debt_int == 8209513, "Debt schedule interest ties to FY2025 Note 3E")
    p_5yr = sum(x[1] for x in DEBT_SCHEDULE[:5])
    p_10yr = sum(x[1] for x in DEBT_SCHEDULE[:6])
    amort_5yr_pct = round(p_5yr / tot_debt_prin * 100, 2)
    amort_10yr_pct = round(p_10yr / tot_debt_prin * 100, 2)

    # Invariant Group D: Special Districts 14-District Sum Ties to Audited Statement
    sd_sum_rev = sum(d["rev25"] for d in SPECIAL_DISTRICTS_2025)
    sd_sum_exp = sum(d["exp25"] for d in SPECIAL_DISTRICTS_2025)
    sd_sum_trf = sum(d["trf25"] for d in SPECIAL_DISTRICTS_2025)
    sd_sum_chg = sum(d["chg25"] for d in SPECIAL_DISTRICTS_2025)
    sd_sum_fb = sum(d["fb25"] for d in SPECIAL_DISTRICTS_2025)
    sd_sum_rest = sum(d["restricted25"] for d in SPECIAL_DISTRICTS_2025)
    sd_sum_ass = sum(d["assigned25"] for d in SPECIAL_DISTRICTS_2025)
    for d in SPECIAL_DISTRICTS_2025:
        check(d["rev25"] - d["exp25"] + d["trf25"] == d["chg25"], f"SD net change {d['name']}")
    check(sd_sum_rev == FUNDS[2025]["sd_rev"], f"SD sum rev {sd_sum_rev} == {FUNDS[2025]['sd_rev']}")
    check(sd_sum_exp == FUNDS[2025]["sd_exp"], f"SD sum exp {sd_sum_exp} == {FUNDS[2025]['sd_exp']}")
    check(sd_sum_trf == FUNDS[2025]["sd_ofs"], f"SD sum trf {sd_sum_trf} == {FUNDS[2025]['sd_ofs']}")
    check(sd_sum_chg == FUNDS[2025]["sd_chg"], f"SD sum chg {sd_sum_chg} == {FUNDS[2025]['sd_chg']}")
    check(sd_sum_fb == FUNDS[2025]["sd_fb"], f"SD sum fb {sd_sum_fb} == {FUNDS[2025]['sd_fb']}")
    check(sd_sum_rest == 361322, f"SD sum restricted {sd_sum_rest} == 361322")
    check(sd_sum_ass == 4793570, f"SD sum assigned {sd_sum_ass} == 4793570")

    # Derived Stress Scenarios (12/31/2025)
    debt_other_25 = GW[2025]["go_bonds"] + GW[2025]["bond_prem"] + GW[2025]["bans"] + GW[2025]["comp_abs"]
    pen_base = GW[2025]["npl_ers"] + GW[2025]["npl_pfrs"]
    opeb_base = GW[2025]["opeb"]
    scenarios = {
        "base":     dict(debtOther=debt_other_25, pension=pen_base,             opeb=opeb_base),
        "rateDown": dict(debtOther=debt_other_25, pension=10990981 + 15106072,  opeb=92903152),
        "hcUp":     dict(debtOther=debt_other_25, pension=pen_base,             opeb=93466088),
        "rateUp":   dict(debtOther=debt_other_25, pension=609373,               opeb=71279608),
    }
    for k, sc in scenarios.items():
        sc["total"] = sc["debtOther"] + sc["pension"] + sc["opeb"]
        sc["per_capita"] = round(sc["total"] / POPULATION, 2)
        sc["delta_vs_base"] = sc["total"] - (debt_other_25 + pen_base + opeb_base)

    # Derived Median Bedford Hills Tax Bill ($72,165 AV)
    av_k = 72.165
    bh_town_26 = round(av_k * (25.3898 + 14.5000 + 0.7978 + 0.97 + 4.94 + 5.82), 2)
    bh_town_27 = round(av_k * (26.1069 + 14.7237 + 0.8166 + 1.03 + 5.19 + 6.08), 2)
    bh_school_27 = round(av_k * 176.76, 2)
    bh_cf_27 = round(av_k * (30.26 + 14.31), 2)
    bh_lib_27 = round(av_k * 4.33, 2)
    bh_total_27 = round(bh_town_27 + bh_school_27 + bh_cf_27 + bh_lib_27, 2)

    # Growth metrics cited in website
    tot_fb_growth_21_25 = round((FUNDS[2025]["tot_fb"] / FUNDS[2021]["tot_fb"] - 1) * 100, 1)
    sales_tax_cagr_20_25 = round(((4851581 / 3593365) ** (1 / 5) - 1) * 100, 1)
    gf_labor_share_27 = round((12566921 + 10422666) / 28914425 * 100, 1)
    hw_labor_share_27 = round((3001917 + 2188486) / 10000181 * 100, 1)
    hw_matls_share_27 = round(3344444 / 10000181 * 100, 1)
    go_debt_pct_mv = round(GW[2025]["go_bonds"] / MARKET_VALUE_2023 * 100, 2)

    packet = {
        "stage": "Stage 2 — Pure-Code Deterministic Computation Packet",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "invariants_passed": checks_passed,
        "invariants_failed": len(failures),
        "failures": failures,
        "passed": len(failures) == 0,
        "constants": {
            "population": POPULATION,
            "market_value_2023": MARKET_VALUE_2023,
            "equalization_rate_2026": EQ_RATE_2026,
            "equalization_rate_2026_pct": 6.75,
            "library_carveout_2026": LIB_CARVEOUT_2026,
            "library_voter_approved_2026": LIB_VOTER_APPROVED_2026,
            "library_combined_2026_growth_pct": round(((29184263 + LIB_VOTER_APPROVED_2026) / 30189657 - 1) * 100, 1),
            "median_residential_av": 70095,
            "bh_example_av": 72165,
            "bh_example_mv_at_2026_rar": round(72165 / EQ_RATE_2026 / 5000) * 5000,
            "bh_slide12_town_2026": 3787.57,
            "bh_slide12_town_chg": 105.27,
            "opeb_growth_since_sp23_pct": round((80947556 / 71300000 - 1) * 100, 1),
            "opeb_sp23_m": 71300000,
            "cap_grants_24_25_gw": 14274270 + 1439332,
            "sewer_state_aid_2024": 10990000,
            "sales_tax_cagr_22_25_pct": round(((4851581 / 4488192) ** (1 / 3) - 1) * 100, 1),
            "mortgage_tax_below_2021_pct": round((1 - 1125012 / 1870523) * 100, 1),
            "inv_earn_gf_drop_2025_pct": round((1 - 680667 / 1039541) * 100, 1),
            "non_cap_fb_growth_21_25_pct": round((33266770 / 23329590 - 1) * 100, 1),
            "non_cap_restricted_cash_approx": 10000000,
            "gf_deposits_payable_2025": 1666562,
            "go_bonds_net_chg_2025": 43015296 - 41249997,
            "go_bonds_issued_2025": 5735300,
            "go_bonds_retired_2025": 3970001,
            "ban_prin_paid_2025": 313000,
            "app_fb_all_funds_2027": 850000,
            "cap_2027_ex_carryover": 575762 - 471686,
            "cap_2027_carryover": 471686,
            "cap_2026_pre_lib_headroom": 555465,
            "gw_net_inv_cap_2025": 88573993,
            "fb_policy_min_pct": 15.0,
            "opeb_retirees_2025": 147,
            "opeb_actives_2025": 116,
            "opeb_retiree_active_ratio": round(147 / 116, 2),
            "nyship_single_2020": 12382, "nyship_single_2026": 19338, "nyship_single_chg_pct": 56.2,
            "nyship_family_2020": 28651, "nyship_family_2026": 43965, "nyship_family_chg_pct": 53.4,
            "nyship_budget_share_pct": 16.0,
            "ers_2020": 14.6, "ers_2028": 17.3,
            "pfrs_2020": 23.5, "pfrs_2028": 37.4,
            "cec_grants_total": 592500, "cec_townhouse_grant": 457500, "cec_energy_savings_pct": 30.0,
            "capital_grants_24_25_approx_m": 15.0,
            "sales_tax_2020": 3593365, "sales_tax_cagr_20_25_pct": sales_tax_cagr_20_25,
            "arpa_2025_passthrough": 1176800,
            "gf_prop_tax_share_2025_pct": round(17198764 / 30691552 * 100, 1),
            "gf_prop_tax_share_ex_arpa_pct": round(17198764 / (30691552 - 1176800) * 100, 1),
            "gf_nontax_share_2025_pct": round((1 - 17198764 / 30691552) * 100, 1),
            "hw_fb_pct_adopted_2025": round(8125757 / 9628297 * 100, 1),
            "audited_lt_liabilities_2025": 138301328,
            "ban_jan2026_paydown": 150000,
            "ban_jan2026_renewal": 1102000,
            "ban_jan2026_rate_pct": 3.5,
            "lib_former_town_median_home": round(1754772 / 606998137 * 72165, 2),
            "overall_net_debt_pct_mv_sp23": 1.5,
            "gf_labor_share_2027_pct": gf_labor_share_27,
            "hw_labor_share_2027_pct": hw_labor_share_27,
            "hw_matls_share_2027_pct": hw_matls_share_27,
            "go_debt_pct_market_value": go_debt_pct_mv,
            "tot_fb_growth_21_25_pct": tot_fb_growth_21_25,
            "gw_func_shares_2025": {
                "public_safety": round(14064300 / 42059319 * 100, 1),
                "transportation": round(8639343 / 42059319 * 100, 1),
                "culture_rec": round(6660928 / 42059319 * 100, 1),
                "gen_gov": round(6330432 / 42059319 * 100, 1),
                "home_comm": round(4593311 / 42059319 * 100, 1),
                "interest_health_other": round((990167 + 776398 + 4440) / 42059319 * 100, 1),
            }
        },
        "audited_yearly": yearly_metrics,
        "budgets": BUDGETS,
        "tax_cap_summary": {
            "levy_2026_headline_pct": levy_2026_headline_pct,
            "levy_2026_like_for_like_pct": levy_2026_like_for_like_pct,
            "levy_2027_yoy_pct": levy_2027_yoy_pct,
            "cagr_2019_2027_library_adjusted_pct": cagr_19_27_adj,
            "years_under_cap_consecutive": 8,
            "ny_cap_override_vote_pct": 60.0,
            "ny_cap_carryover_max_pct": 1.5,
            "ny_cap_base_pct": 2.0,
        },
        "debt": {
            "total_principal": tot_debt_prin,
            "total_interest": tot_debt_int,
            "total_debt_service": tot_debt_prin + tot_debt_int,
            "peak_2026_ds": DEBT_SCHEDULE[0][1] + DEBT_SCHEDULE[0][2],
            "ds_2030": DEBT_SCHEDULE[4][1] + DEBT_SCHEDULE[4][2],
            "bonds_2011_outstanding": 7805000,
            "prin_5yr": p_5yr,
            "prin_10yr": p_10yr,
            "amort_5yr_pct": amort_5yr_pct,
            "amort_10yr_pct": amort_10yr_pct,
            "schedule": [{"period": p, "principal": pr, "interest": it} for p, pr, it in DEBT_SCHEDULE],
        },
        "lt_scenarios": scenarios,
        "special_districts_2025": SPECIAL_DISTRICTS_2025,
        "median_bedford_hills_taxbill": {
            "av": 72165,
            "approx_mv": round(72165 / EQ_RATE_2026 / 5000) * 5000,
            "town_2026": bh_town_26,
            "town_2027": bh_town_27,
            "town_yoy_chg": round(bh_town_27 - bh_town_26, 2),
            "town_yoy_pct": round((bh_town_27 / bh_town_26 - 1) * 100, 1),
            "town_monthly_chg": round((bh_town_27 - bh_town_26) / 12.0, 2),
            "school_2027": bh_school_27,
            "county_fire_2027": bh_cf_27,
            "library_2027": bh_lib_27,
            "total_2027": bh_total_27,
            "town_share_pct": round(bh_town_27 / bh_total_27 * 100, 1),
        }
    }

    OUT_PACKET.write_text(json.dumps(packet, indent=2), encoding="utf-8")
    print(f"[STAGE 2] Accounting invariants passed: {checks_passed} | Failed: {len(failures)}")
    if failures:
        for f in failures:
            print("  FAIL:", f)
        return 1
    print(f"[STAGE 2] GATE PASSED -> {OUT_PACKET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
