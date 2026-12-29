#!/usr/bin/env python3
"""
Master Runner for Town of Bedford, NY Municipal Finance 4-Stage Mechanical Verification Harness.

Usage:
    python harness/run_harness.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HARNESS_DIR = Path(__file__).resolve().parent

STAGES = [
    ("Stage 1: Primary-Source Quote Lock & Value Audit", HARNESS_DIR / "stage1_audit_quotes.py"),
    ("Stage 2: Deterministic GAAP & Budget Computation", HARNESS_DIR / "stage2_compute_packet.py"),
    ("Stage 3: Website, Prose-Number & Excel Verification", HARNESS_DIR / "stage3_verify_site_and_prose.py"),
    ("Stage 4: Blind Cross-Model Red-Team Bundle", HARNESS_DIR / "stage4_build_redteam_bundle.py"),
    ("Publish: Sanitized Public JSON & Script Transparency Sync", HARNESS_DIR / "sync_public_transparency.py"),
]


def main() -> int:
    print("=" * 72)
    print("TOWN OF BEDFORD, NY — 4-STAGE MECHANICAL VERIFICATION HARNESS")
    print("=" * 72)
    for label, script in STAGES:
        print(f"\n>>> Running {label} ({script.name})")
        res = subprocess.run([sys.executable, str(script)])
        if res.returncode != 0:
            print(f"\n[ABORTED] {label} failed with exit code {res.returncode}.")
            return res.returncode
    print("\n" + "=" * 72)
    print("ALL 4 MECHANICAL VERIFICATION GATES PASSED (EXIT 0)")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
