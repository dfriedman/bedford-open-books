# Inside the Bedford Open Books 4-Stage Verification Harness

Municipal financial statements combine two accounting bases (modified-accrual Governmental Funds and full-accrual Government-Wide statements), separate tax-levy tables, scanned legacy budget PDFs, and multi-district property tax rates. Prompting an AI assistant to "double-check its numbers" in the same context window does not reliably catch scanned-PDF misreads, basis-mixing ratios, stale equalization ratios, or subtle scope drift.

To keep **Bedford Open Books** verifiable by any resident, municipal finance officer, or researcher, every number on the site is backed by a **4-stage mechanical verification harness** (zero external web dependencies; Python standard library + `openpyxl` + Node.js) paired with a fresh-context pre-screen and a blind cross-model audit. Every underlying JSON dataset and Python script is published alongside the site so anyone can inspect or re-run the pipeline.

---

## 1. Pipeline Architecture

Each stage emits a machine-readable JSON audit report and exits non-zero on any failure.

1. **Primary Source Capture (`bedfordny.gov`):** All 37 public documents from the Town of Bedford Fiscal & Governance Transparency portal are archived locally. The 17 load-bearing audited statements, adopted/preliminary budgets, S&P credit report, sustainability report, and budget slide deck are SHA-256 hashed.
2. **Stage 1 — Primary-Source Quote Lock & Value Audit (`scripts/stage1_audit_quotes.py`):**
   - Verifies SHA-256 checksums of all **17 locked primary documents**.
   - Verifies **68 structured claims** verbatim against extracted primary filing text (Layer 1 substring lock) and confirms every structured numeric field appears inside its supporting quote (Layer 2 value check).
   - Queues **9 visual items** (4 embedded slide-image tables from the 2027 PowerPoint deck + 5 scanned 2020–2024 Adopted Budget Tax Cap PDFs) for explicit visual inspection.
   - *Catches:* paraphrased quotes, broken unit conversions, silent tampering with cached source files.
   - *Doesn't catch:* facts omitted from the extraction schema or developments posted outside the cached document set.
3. **Stage 2 — Pure-Code Deterministic Computation (`scripts/stage2_compute_packet.py`):**
   - Computes every derived ratio, CAGR, days-cash-on-hand, debt amortization schedule, OPEB stress scenario, tax bill, and 14-district reconciliation into `data/02_analysis_packet.json`.
   - Enforces **116 accounting & roll-forward invariants** (including Fund Balance roll-forwards `Beginning + Change == Ending`, `Assets + Deferred Outflows - Liabilities - Deferred Inflows == Net Position`, Town-Wide budget balance `Exp - Rev - AppFB == Levy`, NYS Tax Cap headroom arithmetic, debt principal summing to FY2025 GO bonds, and all 14 Special Districts summing identically to the audited Special Districts Fund totals for revenues, expenditures, transfers, net change, restricted FB, and assigned FB).
   - *Catches:* arithmetic mistakes, base-mixing percentages, net-pension netting errors, and special-district aggregation errors.
   - *Doesn't catch:* wrong upstream inputs from scanned PDFs or policy assumptions outside the formulas.
4. **Stage 3 — Cross-Artifact Site, Prose-Number & Hygiene Gate (`scripts/stage3_verify_site_and_prose.py`):**
   - **Gate 3A (Data & Code Parity):** Parses `data.js` via Node.js, checks syntax of `data.js` and `app.js`, and verifies exact numeric equality against `02_analysis_packet.json` (including `equalizationRate2026 == 0.0675`, non-netted `nplERS`/`nplPFRS`, 10-year budgets, 5-year audited series, debt schedule, and all 14 special districts).
   - **Gate 3B (Prose-Number Gate):** Parses every visible dollar figure (`111+` tokens) and percentage (`71+` tokens) in `index.html` and proves 100% trace back to `02_analysis_packet.json` or `bedford_evidence.json`.
   - **Gate 3C (Civic Hygiene & Freshness Linter):** Blocks local filesystem links (`file:///` and absolute machine paths), sensationalist/AI-fluff terms, stale `"Pre-Adoption"` labels, and enforces mandatory Unofficial / Not-Affiliated / Dec. 1 adoption / 6.75% RAR / School-District / STAR disclaimers.
   - **Gate 3D (Excel Workbook Parity):** Verifies zero Excel formula errors (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`) and key balance-sheet parity in the companion workbook.
5. **Stage 3.5 — Fresh-Context Same-Model Pre-Screen:**
   - An isolated subagent with zero memory of the drafting conversation audits the site, packet, and raw filing texts for basis mismatches, denominator drift, and omissions before external review.
6. **Stage 4 — Blind Cross-Model Audit & Dual-Extraction Diff (`scripts/stage4_build_redteam_bundle.py`, `scripts/diff_extractions.py`):**
   - Packages a self-contained review bundle (instructions mechanically checked for zero leaked dollar/percent targets, `index.html`, `data.js`, `app.js`, `02_analysis_packet.json`, `01_quote_audit_report.json`, blank 44-field extraction schema, and 12 full raw primary filing texts).
   - An independent model family (**Claude**) fills the 44-field blind extraction template from the raw filings *before* opening any site file (`Pass A`), verifies embedded PowerPoint slide images (`Pass B`), and audits the full site and data against primary sources (`Pass C`).

---

## 2. Live Audit Log — What the Harness Caught & Fixed

Publishing what verification actually caught is the clearest test of whether a harness has teeth:

### Caught in Stage 3.5 (Fresh-Context Pre-Screen)
- **Library Tax Bill Example:** Corrected the Bedford Hills library line item in prose from `$209` to `$313` (`$72,165 AV × $4.33/$1,000`).
- **General Fund Reserve Denominator:** Updated the headline GF unassigned ratio from `59.2%` of expenditures to `52.7%` of total expenditures + transfers out (disclosing both bases), and separated non-capital liquidity (`$34.80M`, `272` operating days cash) from total cash including Capital Projects (`$41.72M`, `326` days).
- **Slide 12 vs. Budget-Book Town Tax Change:** Surfaced the `$105.27` (Slide 12 rounded 2026 billed rates) vs. `$110` (2026 Adopted Budget book rates) variance and documented both transparently.

### Caught in Stage 4 (Independent Blind Audit by Claude)
- **Pass A (Blind Dual Extraction):** `44 / 44` extracted FY2025 audited and 2026–2027 budget figures matched `02_analysis_packet.json` with `0` discrepancies (`data/04_dual_extraction_diff.json`).
- **Critical Catch 1 — 2027 Budget Adoption Date:** Flagged that the Bedford Town Board adopted the 2027 budget on Dec. 1, 2026 (Town-Wide spending `+$250`; rate unchanged at `$41.65/$1,000`). Replaced all `"Pre-Adoption"` badges with accurate preliminary-hearing + Dec. 1 adoption disclosures pending the Town's final posted PDF.
- **Critical Catch 2 — 2020–2024 Scanned Tax Cap PDFs:** Caught that 19 of 20 legacy 2020–2024 Tax Cap figures were misread from scanned PDFs (missed initially because only 2025–2027 PDFs were quote-locked in Stage 1). Re-read every 2020–2024 scanned PDF at high resolution (e.g., 2020 headroom `$1,578`, not `$20,063`), updated the site and Excel model, and added all five 2020–2024 scanned PDFs to Stage 1 SHA-256 locking.
- **Critical Catch 3 — 2026 Assessor RAR (`6.75%`):** Caught that Market-Value mode used a 2023 S&P implied ratio (`9.31%`), overstating market-value taxes by ~38%. Updated to the Town Assessor's 2026 Residential Assessment Ratio (`6.75%`, July 1, 2025 valuation date).
- **Major Structural & Accounting Fixes:** Hid the unadjusted 2026–2027 NYS Tax Cap line on the constant-library-baseline chart; suppressed Bedford Hills non-Town rates when Bedford Village or Katonah is selected; split GASB 68 `nplERS` and `nplPFRS` rather than netting; added `FY25 Net Chg` and `Assigned (Avail.)` columns to the 14 Special Districts scorecard (reclassifying Bedford Hills Park to `Tight Available FB` because `$247,616` / `80%` of its fund balance is restricted for debt service, and detailing BHK Business Sewer's `-$179,000` drop and `$3,822` cash vs. `$144k` AP); separated `$592,500` cumulative sustainability grants from `$15.7M` FY2024–2025 Gov-Wide capital grants; and added `app.js` to the Stage 4 bundle.

---

## 3. Monthly Portal Monitoring & Update Cadence

Municipal filings are released intermittently—most notably the **Adopted Budget PDF** (December/January), **Audited Financial Statements** (typically spring/summer of the following year), and **Town Assessor RAR / equalization updates**.

To avoid stale snapshots without introducing unverified AI auto-publishing:
- **Automated Monthly Ping (`scripts/check_bedford_updates.py`):** Scheduled on the **1st of every month** (14:00 UTC via `.github/workflows/monthly-bedford-check.yml`, or run locally via CLI). The zero-dependency script fetches `https://bedfordny.gov/169/Fiscal-and-Governance-Transparency`, parses every `DocumentCenter/View/<id>/...` link, and compares live documents against the archived 37-document baseline in `manifest.json`.
- **Public Status Endpoint (`data/update_check.json`):** Records the `last_checked_date`, live vs. baseline document counts, and any newly posted, renamed, or removed Town filings.
- **Human-Gated Incorporation:** When new filings appear (such as the final Dec. 1, 2026 Adopted Budget PDF or FY2026 Audited Statements), CI opens an alert issue (exit code `2` with `--fail-on-new`) rather than auto-editing the site. New filings are downloaded, SHA-256 locked in Stage 1, reconciled in Stage 2, verified through Stages 3–4 + blind cross-model review, and signed off before publishing.

---

## 4. What Remains Human-Owned & Project Authorship

**Bedford Open Books** is created and maintained by **Dave Friedman** ([dave@davefriedman.co](mailto:dave@davefriedman.co) · [@friedmandave on X](https://x.com/friedmandave)) as an independent, non-partisan resident civic project (unofficial and not affiliated with the Town of Bedford).

Mechanical checks guarantee quote fidelity, arithmetic consistency, and cross-artifact parity. Four responsibilities remain strictly human-owned:
1. Reviewing monthly portal alerts and downloading newly posted Town filings (such as the final Dec. 1, 2026 Adopted Budget PDF).
2. Verifying parcel-specific tax bills directly with the Town of Bedford Receiver of Taxes or Assessor.
3. Judging civic framing, tone, and what context helps residents understand municipal trade-offs.
4. Deciding whether and when to publish or update the site.

---

## 5. Reproducing Locally

With Python 3.11+, `openpyxl`, and Node.js installed:

```bash
# Check bedfordny.gov for newly posted Town filings (monthly monitor)
python harness/check_bedford_updates.py

# Re-run Excel model + 45+ reconciliation checks
python run_bedford_analysis.py

# Re-run all 4 mechanical verification gates + publish website/data/ & website/scripts/
python harness/run_harness.py

# Diff an independent blind extraction against Stage 2 packet
python harness/diff_extractions.py --secondary harness/redteam_bundle/secondary_extraction.json
```
