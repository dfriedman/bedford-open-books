#!/usr/bin/env python3
"""
Monthly Portal Monitor — Pings the Town of Bedford Fiscal & Governance Transparency page
(https://bedfordny.gov/169/Fiscal-and-Governance-Transparency) to detect newly posted,
renamed, or removed public filings compared against the archived baseline manifest.

Design rule: Detection is automated; incorporation is human-gated. New filings are flagged
in `website/data/update_check.json` (and via optional `--fail-on-new` exit code 2 in CI)
so they can be downloaded, verified through Stages 1-4 + blind cross-model review, and
published deliberately—never auto-summarized onto the live site.

Usage:
    python harness/check_bedford_updates.py
    python harness/check_bedford_updates.py --fail-on-new
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
MANIFEST_PATH = BASE_DIR / "manifest.json"
OUT_PATH = BASE_DIR / "harness" / "out" / "update_check.json"
PUBLIC_OUT_PATH = BASE_DIR / "website" / "data" / "update_check.json"
PORTAL_URL = "https://bedfordny.gov/169/Fiscal-and-Governance-Transparency"
DOC_ID_RE = re.compile(r"/DocumentCenter/View/(\d+)(?:/|$)", re.IGNORECASE)


class DocLinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._in_a = False
        self._cur_href: str | None = None
        self._cur_text: list[str] = []
        self.docs: dict[str, dict[str, str]] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "a":
            href = dict(attrs).get("href") or ""
            m = DOC_ID_RE.search(href)
            if m:
                self._in_a = True
                self._cur_href = href.strip()
                self._cur_text = []

    def handle_data(self, data: str) -> None:
        if self._in_a:
            self._cur_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._in_a:
            href = self._cur_href or ""
            m = DOC_ID_RE.search(href)
            if m:
                doc_id = m.group(1)
                title = re.sub(r"\s+", " ", "".join(self._cur_text)).strip()
                url = href if href.startswith("http") else f"https://bedfordny.gov{href if href.startswith('/') else '/' + href}"
                # Keep longest non-empty title if same DocumentCenter ID appears twice
                if doc_id not in self.docs or len(title) > len(self.docs[doc_id]["title"]):
                    self.docs[doc_id] = {"id": doc_id, "title": title, "url": url}
            self._in_a = False
            self._cur_href = None
            self._cur_text = []


def fetch_portal_html(url: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw = resp.read()
        charset = resp.headers.get_content_charset() or "utf-8"
        return raw.decode(charset, errors="replace")


def load_baseline() -> dict[str, dict[str, str]]:
    if not MANIFEST_PATH.exists():
        return {}
    items = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    baseline: dict[str, dict[str, str]] = {}
    for it in items:
        url = it.get("url") or it.get("href") or ""
        m = DOC_ID_RE.search(url)
        if m:
            doc_id = m.group(1)
            baseline[doc_id] = {
                "id": doc_id,
                "title": it.get("title", ""),
                "section": it.get("section", ""),
                "url": it.get("url", ""),
            }
    return baseline


def main() -> int:
    ap = argparse.ArgumentParser(description="Check Town of Bedford Transparency Portal for newly posted filings.")
    ap.add_argument("--fail-on-new", action="store_true", help="Exit with code 2 if new or removed filings are detected (useful for CI alerts).")
    args = ap.parse_args()

    baseline = load_baseline()
    now_iso = datetime.now(timezone.utc).isoformat()
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    try:
        html = fetch_portal_html(PORTAL_URL)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"[MONITOR] ERROR fetching {PORTAL_URL}: {exc}", file=sys.stderr)
        return 1

    parser = DocLinkParser()
    parser.feed(html)
    live = parser.docs

    base_ids = set(baseline.keys())
    live_ids = set(live.keys())

    new_docs = [live[i] for i in sorted(live_ids - base_ids, key=int)]
    removed_docs = [baseline[i] for i in sorted(base_ids - live_ids, key=int)]
    renamed_docs = []
    for i in sorted(base_ids & live_ids, key=int):
        old_t = re.sub(r"\s+", " ", baseline[i].get("title", "")).strip()
        new_t = re.sub(r"\s+", " ", live[i].get("title", "")).strip()
        if old_t and new_t and old_t.lower() != new_t.lower():
            renamed_docs.append({"id": i, "old_title": old_t, "new_title": new_t, "url": live[i]["url"]})

    report: dict[str, Any] = {
        "portal_url": PORTAL_URL,
        "cadence": "Monthly (1st of each month via GitHub Actions or local CLI)",
        "last_checked_utc": now_iso,
        "last_checked_date": today_str,
        "status": "new_filings_detected" if (new_docs or removed_docs) else "up_to_date",
        "baseline_document_count": len(baseline),
        "live_document_count": len(live),
        "new_documents_count": len(new_docs),
        "removed_documents_count": len(removed_docs),
        "renamed_documents_count": len(renamed_docs),
        "new_documents": new_docs,
        "removed_documents": removed_docs,
        "renamed_documents": renamed_docs,
        "incorporation_policy": "Detection is automated; incorporation requires downloading new filings, updating Stage 1-2 scripts, passing all 4 verification gates + blind cross-model review, and human sign-off.",
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    PUBLIC_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    PUBLIC_OUT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"[MONITOR] Checked {PORTAL_URL} on {today_str}")
    print(f"[MONITOR] Baseline: {len(baseline)} docs | Live: {len(live)} docs | New: {len(new_docs)} | Removed: {len(removed_docs)} | Renamed: {len(renamed_docs)}")
    for d in new_docs:
        print(f"  + NEW [{d['id']}]: {d['title']} -> {d['url']}")
    for d in removed_docs:
        print(f"  - REMOVED [{d['id']}]: {d['title']} -> {d['url']}")
    print(f"[MONITOR] Wrote -> {PUBLIC_OUT_PATH}")

    if args.fail_on_new and (new_docs or removed_docs):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
