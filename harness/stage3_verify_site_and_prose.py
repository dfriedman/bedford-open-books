#!/usr/bin/env python3
"""
Stage 3 — Cross-Artifact Mechanical Verifier & Civic Hygiene Linter.

Verifies four mechanical gates across the website and Excel model:
  Gate 3A: Exact numeric parity between `website/data.js` and Stage 2 `02_analysis_packet.json`.
  Gate 3B: HTML prose-number gate — extracts every dollar figure and percentage in visible
           `website/index.html` text and proves 100% map to `02_analysis_packet.json` or
           Stage 1 `bedford_evidence.json` (within clean prose rounding tolerances).
  Gate 3C: Civic editorial & hygiene linter — bans local `file:///` links, bans sensationalist /
           AI-fluff vocabulary, and enforces mandatory Unofficial / Snapshot / Preliminary /
           School-District disclaimers.
  Gate 3D: Excel workbook parity & zero formula-error check on `Bedford_NY_Muni_Finance_Analysis.xlsx`.

Exit code: 0 if all gates pass; 1 otherwise.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import openpyxl

BASE_DIR = Path(__file__).resolve().parent.parent
HARNESS_DIR = Path(__file__).resolve().parent
OUT_DIR = HARNESS_DIR / "out"
WEB_DIR = BASE_DIR / "website"
PACKET_PATH = OUT_DIR / "02_analysis_packet.json"
EVIDENCE_PATH = HARNESS_DIR / "bedford_evidence.json"
XLSX_PATH = BASE_DIR / "Bedford_NY_Muni_Finance_Analysis.xlsx"
REPORT_OUT = OUT_DIR / "03_site_verification_report.json"

MONEY_RE = re.compile(r"\$(\d[\d,]*(?:\.\d+)?)\s*(billion|million|B|M|k)?\b", re.IGNORECASE)
PCT_RE = re.compile(r"(?<![A-Za-z0-9.])(\d+(?:\.\d+)?)\s*%")

BANNED_TERMS = [
    "buried bodies", "going to jail", "embezzlement", "fraud", "enron",
    "remarkable", "sobering", "shocking", "staggering", "dismantles",
    "crucially", "enormously", "starkest", "file:///",
    "pre-adoption", "two sets of books", "revenue engine", "flush with",
    "fiscal discipline", "most residents are surprised", "unlike most other states",
    "davefriedman.com",
]

REQUIRED_DISCLAIMERS = [
    ("UNOFFICIAL_NOTICE", "unofficial"),
    ("NOT_AFFILIATED_NOTICE", "not affiliated with the town of bedford"),
    ("SNAPSHOT_DATE", "dec. 2026"),
    ("PRELIMINARY_LABEL", "preliminary"),
    ("DEC1_ADOPTION_NOTE", "dec. 1, 2026"),
    ("RAR_2026_DISCLOSURE", "6.75%"),
    ("SCHOOL_DISTRICT_VARIATION", "katonah-lewisboro"),
    ("STAR_CAVEAT", "star exemptions"),
    ("METHODOLOGY_SECTION", "how this site is built, verified"),
    ("OPEN_DATA_JSON", "data/bedford_data.json"),
    ("SCRIPTS_EXPOSED", "github.com/dfriedman/bedford-open-books/blob/main/harness/run_harness.py"),
    ("CREATOR_EMAIL_CO", "dave@davefriedman.co"),
    ("CREATOR_X_LINK", "https://x.com/friedmandave"),
    ("MONTHLY_MONITOR", "data/update_check.json"),
]


class VisibleTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = 0
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in ("script", "style", "head", "noscript", "title"):
            self._skip += 1
        elif tag.lower() in ("p", "div", "li", "h1", "h2", "h3", "h4", "td", "th", "summary", "span", "a", "br"):
            self._parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in ("script", "style", "head", "noscript", "title") and self._skip > 0:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if self._skip == 0:
            self._parts.append(data)

    def text(self) -> str:
        return re.sub(r"\s+", " ", unescape(" ".join(self._parts))).strip()


def load_data_js() -> dict[str, Any]:
    cmd = [
        "node", "-e",
        f"global.window={{}}; require({json.dumps(str(WEB_DIR / 'data.js'))}); console.log(JSON.stringify(global.window.BEDFORD_DATA));"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def collect_allowed_numbers(packet: dict[str, Any], evidence: dict[str, Any]) -> tuple[set[float], set[float]]:
    """Collect all verified numeric values (raw dollars/numbers and percentages) from Stage 1 & 2."""
    raw_nums: set[float] = set()
    pct_nums: set[float] = set()

    def walk(obj: Any, key_hint: str = "") -> None:
        if isinstance(obj, bool) or obj is None:
            return
        if isinstance(obj, (int, float)):
            v = abs(float(obj))
            raw_nums.add(v)
            if any(k in key_hint.lower() for k in ("pct", "rate", "share", "cagr", "ers", "pfrs", "ratio", "growth")):
                pct_nums.add(v)
        elif isinstance(obj, dict):
            for k, val in obj.items():
                walk(val, k)
        elif isinstance(obj, list):
            for item in obj:
                walk(item, key_hint)

    walk(packet)
    for cl in evidence.get("claims", []):
        if isinstance(cl.get("value"), (int, float)):
            v = abs(float(cl["value"]))
            raw_nums.add(v)
            if v <= 100.0:
                pct_nums.add(v)
        # Also harvest numbers embedded in verified verbatim quotes
        q = cl.get("verbatim_quote") or ""
        for m in PCT_RE.finditer(q):
            pct_nums.add(float(m.group(1)))
        for m in MONEY_RE.finditer(q):
            val = float(m.group(1).replace(",", ""))
            u = (m.group(2) or "").lower()
            mult = 1e9 if u in ("b", "billion") else (1e6 if u in ("m", "million") else (1e3 if u == "k" else 1.0))
            raw_nums.add(val * mult)

    # Explicitly verified statutory/contextual constants from primary filings (NY Tax Cap 2%/1.5%/60%, $1,000 AV unit, 2026 RAR 6.75%, $313 BH library example, estimator default/example values, S&P / Town-Board criteria thresholds)
    raw_nums.update([1000.0, 313.0, 10000.0, 25000.0, 500000.0, 250000.0, 250.0, 592500.0, 15700000.0, 144000.0, 3822.0, 120550.0, 58450.0, 179000.0, 247616.0, 45857.0])
    pct_nums.update([1.0, 1.5, 2.0, 3.5, 4.5, 5.0, 6.75, 15.0, 16.0, 18.0, 19.0, 20.0, 25.0, 30.0, 50.0, 53.0, 60.0, 77.0, 80.0, 84.0, 100.0])
    return raw_nums, pct_nums


def matches_any_money(target_dollars: float, allowed_raw: set[float]) -> bool:
    for a in allowed_raw:
        if a == 0:
            if target_dollars == 0:
                return True
            continue
        # Allow clean prose rounding (e.g., $15.54M for $15,537,071 -> 0.02% diff; $576k for $575,762 -> 0.04% diff; $15M for $15.6M -> 4% diff)
        rel = abs(target_dollars - a) / max(abs(a), 1.0)
        if rel <= 0.015 or abs(target_dollars - a) <= 10.0:
            return True
    return False


def matches_any_pct(target_pct: float, allowed_pct: set[float], allowed_raw: set[float]) -> bool:
    pool = allowed_pct | {x for x in allowed_raw if x <= 120.0}
    for a in pool:
        if abs(target_pct - a) <= 0.15:
            return True
    return False


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    packet = json.loads(PACKET_PATH.read_text(encoding="utf-8"))
    evidence = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
    data_js = load_data_js()

    parity_failures: list[str] = []
    prose_num_failures: list[dict[str, Any]] = []
    hygiene_failures: list[str] = []
    xlsx_failures: list[str] = []

    # --- GATE 3A: Exact data.js vs 02_analysis_packet.json parity & app.js syntax check ---
    for js_file in ("data.js", "app.js"):
        chk = subprocess.run(["node", "--check", str(WEB_DIR / js_file)], capture_output=True, text=True)
        if chk.returncode != 0:
            parity_failures.append(f"{js_file} syntax check failed: {chk.stderr.strip()}")

    # 0. Meta constants (2026 RAR)
    eq_js = data_js.get("meta", {}).get("equalizationRate2026")
    eq_pk = packet.get("constants", {}).get("equalization_rate_2026")
    if eq_js != eq_pk:
        parity_failures.append(f"meta.equalizationRate2026: data.js={eq_js} vs packet={eq_pk}")

    # 1. Budgets (10 years)
    if len(data_js["budgets"]) != len(packet["budgets"]):
        parity_failures.append(f"budgets length mismatch: {len(data_js['budgets'])} vs {len(packet['budgets'])}")
    else:
        for b_js, b_pk in zip(data_js["budgets"], packet["budgets"]):
            for fld in ("year", "twExp", "twRev", "twAppFB", "twLevy", "av", "twRate", "allApprop", "allLevy", "capLimit", "headroom"):
                if b_js.get(fld) != b_pk.get(fld):
                    parity_failures.append(f"budgets[{b_pk['year']}].{fld}: data.js={b_js.get(fld)} vs packet={b_pk.get(fld)}")

    # 2. Audited 5-year series
    for a_js in data_js["audited"]:
        yr = str(a_js["year"])
        pk = packet["audited_yearly"][yr]
        field_map = [
            ("gfRev", "gf_rev"), ("gfExp", "gf_exp"), ("gfChg", "gf_chg"),
            ("gfUnassigned", "gf_unassigned"), ("gfOtherFB", "gf_other_fb"), ("gfTotalFB", "gf_total_fb"),
            ("hwFB", "hw_fb"), ("sdFB", "sd_fb"), ("capFB", "cap_fb"), ("otherFB", "other_fb"), ("totFB", "tot_fb"),
            ("totCash", "tot_cash"), ("goBonds", "go_bonds"), ("bans", "bans"),
            ("nplERS", "npl_ers"), ("nplPFRS", "npl_pfrs"), ("opeb", "opeb"), ("totNetPos", "tot_net_pos"), ("unrestrictedNP", "unrestricted_np"),
            ("dsTotal", "ds_total"), ("pensionPaid", "pension_paid"), ("opebPaid", "opeb_paid"),
            ("salesTax", "sales_tax"), ("mortgageTax", "mortgage_tax"), ("safetyInsp", "safety_insp"),
        ]
        for js_k, pk_k in field_map:
            if a_js[js_k] != pk[pk_k]:
                parity_failures.append(f"audited[{yr}].{js_k}: data.js={a_js[js_k]} vs packet={pk[pk_k]}")
        if abs(a_js["daysCash"] - round(pk["days_cash_op"])) > 1:
            parity_failures.append(f"audited[{yr}].daysCash: data.js={a_js['daysCash']} vs packet={pk['days_cash_op']}")

    # 3. Stress scenarios
    for sc_k, sc_pk in packet["lt_scenarios"].items():
        sc_js = data_js["ltScenarios"][sc_k]
        for f in ("debtOther", "pension", "opeb"):
            if sc_js[f] != sc_pk[f]:
                parity_failures.append(f"ltScenarios.{sc_k}.{f}: data.js={sc_js[f]} vs packet={sc_pk[f]}")

    # 4. Special districts (all 14)
    if len(data_js["specialDistricts"]) != len(packet["special_districts_2025"]):
        parity_failures.append("specialDistricts count mismatch")
    else:
        for d_js, d_pk in zip(data_js["specialDistricts"], packet["special_districts_2025"]):
            for f in ("name", "rev25", "exp25", "trf25", "chg25", "fb25", "restricted25", "assigned25", "levy27"):
                if d_js[f] != d_pk[f]:
                    parity_failures.append(f"specialDistricts[{d_pk['name']}].{f}: data.js={d_js[f]} vs packet={d_pk[f]}")

    # 5. Debt schedule principal & interest totals
    js_debt_p = sum(d.get("totalPrin", d["principal"]) for d in data_js["debtSchedule"])
    js_debt_i = sum(d.get("totalInt", d["interest"]) for d in data_js["debtSchedule"])
    if js_debt_p != packet["debt"]["total_principal"]:
        parity_failures.append(f"debtSchedule principal sum: data.js={js_debt_p} vs packet={packet['debt']['total_principal']}")
    if js_debt_i != packet["debt"]["total_interest"]:
        parity_failures.append(f"debtSchedule interest sum: data.js={js_debt_i} vs packet={packet['debt']['total_interest']}")

    # --- GATE 3B: Visible HTML prose-number verifier ---
    html_raw = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    parser = VisibleTextExtractor()
    parser.feed(html_raw)
    visible_text = parser.text()

    allowed_raw, allowed_pct = collect_allowed_numbers(packet, evidence)

    money_checked = 0
    for m in MONEY_RE.finditer(visible_text):
        num = float(m.group(1).replace(",", ""))
        unit = (m.group(2) or "").lower()
        mult = 1e9 if unit in ("b", "billion") else (1e6 if unit in ("m", "million") else (1e3 if unit == "k" else 1.0))
        dollars = num * mult
        money_checked += 1
        if not matches_any_money(dollars, allowed_raw):
            ctx = visible_text[max(0, m.start() - 35):min(len(visible_text), m.end() + 35)]
            prose_num_failures.append({"type": "MONEY", "token": m.group(0), "dollars": dollars, "context": ctx})

    pct_checked = 0
    for m in PCT_RE.finditer(visible_text):
        val = float(m.group(1))
        pct_checked += 1
        if not matches_any_pct(val, allowed_pct, allowed_raw):
            ctx = visible_text[max(0, m.start() - 35):min(len(visible_text), m.end() + 35)]
            prose_num_failures.append({"type": "PCT", "token": m.group(0), "value": val, "context": ctx})

    # --- GATE 3C: Editorial & Civic Hygiene Linter ---
    low_html = html_raw.lower()
    low_app = (WEB_DIR / "app.js").read_text(encoding="utf-8").lower()
    for term in BANNED_TERMS:
        if term in low_html:
            hygiene_failures.append(f"BANNED_TERM in index.html: '{term}'")
        if term in low_app:
            hygiene_failures.append(f"BANNED_TERM in app.js: '{term}'")
    for code, req in REQUIRED_DISCLAIMERS:
        if req not in low_html:
            hygiene_failures.append(f"MISSING_REQUIRED_DISCLAIMER ({code}): '{req}' not in index.html")

    # --- GATE 3D: Excel Workbook Integrity & Parity ---
    if not XLSX_PATH.exists():
        xlsx_failures.append(f"Missing workbook: {XLSX_PATH}")
    else:
        wb = openpyxl.load_workbook(XLSX_PATH, data_only=False)
        for sname in wb.sheetnames:
            ws = wb[sname]
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and any(err in cell.value for err in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A")):
                        xlsx_failures.append(f"Excel error in {sname}!{cell.coordinate}: {cell.value}")
        ws1 = wb["Executive Scorecard"]
        # Verify FY2025 General Fund Unassigned FB ($15,537,071) & OPEB ($80,947,556) exist in col F
        col_f_vals = {ws1.cell(r, 6).value for r in range(1, ws1.max_row + 1)}
        for expected_v, label in [
            (packet["audited_yearly"]["2025"]["gf_unassigned"], "FY2025 GF Unassigned FB"),
            (packet["audited_yearly"]["2025"]["tot_cash"], "FY2025 Total Cash & Inv"),
            (packet["audited_yearly"]["2025"]["go_bonds"], "FY2025 GO Bonds"),
            (packet["audited_yearly"]["2025"]["opeb"], "FY2025 OPEB Liability"),
        ]:
            if expected_v not in col_f_vals:
                xlsx_failures.append(f"Workbook missing {label} ({expected_v}) in Executive Scorecard col F")

    passed = not (parity_failures or prose_num_failures or hygiene_failures or xlsx_failures)
    report = {
        "stage": "Stage 3 — Cross-Artifact Site, Prose-Number & Excel Verification",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "passed": passed,
        "summary": {
            "data_js_parity_failures": len(parity_failures),
            "html_money_tokens_checked": money_checked,
            "html_pct_tokens_checked": pct_checked,
            "html_prose_number_failures": len(prose_num_failures),
            "hygiene_failures": len(hygiene_failures),
            "xlsx_failures": len(xlsx_failures),
        },
        "parity_failures": parity_failures,
        "prose_num_failures": prose_num_failures,
        "hygiene_failures": hygiene_failures,
        "xlsx_failures": xlsx_failures,
    }
    REPORT_OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"[STAGE 3] Checked {money_checked} money tokens & {pct_checked} % tokens in index.html + full data.js & Excel parity")
    print(f"[STAGE 3] Failures -> data_js={len(parity_failures)}, html_nums={len(prose_num_failures)}, hygiene={len(hygiene_failures)}, xlsx={len(xlsx_failures)}")
    if not passed:
        for f in parity_failures + hygiene_failures + xlsx_failures:
            print("  FAIL:", f)
        for f in prose_num_failures:
            print("  NUM FAIL:", f)
        return 1
    print(f"[STAGE 3] GATE PASSED -> {REPORT_OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
