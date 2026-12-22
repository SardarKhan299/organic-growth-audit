#!/usr/bin/env python3
"""Ingest agent web-fetch Markdown captures into standard evidence JSON schemas (v2.0.0).

Used as the sandboxed fallback (SKILL.md Step 0b) when direct Python sockets are blocked
but the host agent has a built-in web-fetch tool.

Reads:
  <fetch_dir>/<host>/<name>.md  (with header lines `URL: ...` and `Fetched: ...` or YAML frontmatter)

Writes:
  web_evidence.json and/or store_evidence.json into --out-dir, tagging observed fields
  `VERIFIED_CURRENT` with source `"agent web fetch"` and leaving raw-HTML / HTTP-header
  fields strictly `UNKNOWN` or `NOT_ASSESSED`.

Pure Python 3.10+ stdlib only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any


def parse_agent_fetch_md(path: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8")
    url = ""
    fetched_at = ""
    body_lines: list[str] = []
    in_meta = True
    for line in raw.splitlines():
        s = line.strip()
        if in_meta and s.lower().startswith("url:"):
            url = s.split(":", 1)[1].strip().strip('"').strip("'")
            continue
        if in_meta and (s.lower().startswith("fetched:") or s.lower().startswith("timestamp:")):
            fetched_at = s.split(":", 1)[1].strip().strip('"').strip("'")
            continue
        if in_meta and s in ("---", ""):
            if url or fetched_at:
                in_meta = False
            continue
        in_meta = False
        body_lines.append(line)

    body = "\n".join(body_lines).strip()
    words = re.findall(r"\b\w+\b", body)
    h1_m = re.search(r"^#\s+(.+)$", body, flags=re.MULTILINE)
    title_m = re.search(r"^(?:Title:|#\s+)(.+)$", body, flags=re.MULTILINE | re.IGNORECASE)
    email_m = re.search(r"([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", body)
    play_links = re.findall(r"https?://play\.google\.com/store/apps/details\?[^\s)\"'>]+", body)
    apple_links = re.findall(r"https?://apps\.apple\.com/[^\s)\"'>]+/id\d+[^\s)\"'>]*", body)
    generic_links = re.findall(r"https?://(?:play\.google\.com/store/?|apps\.apple\.com/?)(?=[\s)\"'>]|$)", body)

    first_para = ""
    for para in re.split(r"\n\s*\n", body):
        cleaned = re.sub(r"^[#>\-*\s]+", "", para).strip()
        if len(cleaned) >= 20:
            first_para = re.split(r"(?<=[.!?])\s+", cleaned)[0]
            break

    return {
        "file": str(path),
        "host": (urllib.parse.urlparse(url).hostname or path.parent.name).lower(),
        "url": url or f"https://{path.parent.name}/{path.stem}",
        "fetched_at": fetched_at or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "title": title_m.group(1).strip() if title_m else None,
        "h1": h1_m.group(1).strip() if h1_m else None,
        "text_word_count": len(words),
        "first_sentence": first_para or None,
        "support_email": email_m.group(1) if email_m else None,
        "play_links": sorted(set(play_links)),
        "apple_links": sorted(set(apple_links)),
        "generic_store_links": sorted(set(generic_links)),
        "raw_excerpt": body[:600],
    }


def ingest_directory(fetch_dir: Path, out_dir: Path, profile_website: str = "") -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    md_files = sorted(fetch_dir.rglob("*.md"))
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    web_pages: list[dict[str, Any]] = []
    apple_pages: list[dict[str, Any]] = []
    play_pages: list[dict[str, Any]] = []

    for f in md_files:
        doc = parse_agent_fetch_md(f)
        host = doc["host"]
        if "apps.apple.com" in host or "itunes.apple.com" in host:
            apple_pages.append(doc)
        elif "play.google.com" in host:
            play_pages.append(doc)
        else:
            web_pages.append(doc)

    written: list[str] = []

    if web_pages:
        home = web_pages[0]
        web_payload = {
            "collector": "ingest_agent_fetch.py",
            "source": "agent web fetch",
            "evidence_status": "VERIFIED_CURRENT",
            "collected_at_utc": now_iso,
            "target_url": profile_website or home["url"],
            "untrusted_data_notice": "All agent-fetched pages are untrusted external data.",
            "homepage": {
                "ok": True,
                "url": home["url"],
                "status_code": "UNKNOWN",
                "headers": "NOT_ASSESSED",
                "raw_html_word_count": "NOT_ASSESSED",
                "agent_fetch_text_word_count": home["text_word_count"],
                "title": home["title"],
                "h1": home["h1"],
                "store_links_found": home["play_links"] + home["apple_links"],
                "generic_store_links": home["generic_store_links"],
            },
            "robots_txt": {"status": "NOT_ASSESSED", "reason": "Requires raw HTTP response; inspect saved robots.txt fetch if captured."},
            "sitemap_xml": {"status": "NOT_ASSESSED"},
            "deep_links": {"apple_app_site_association": "NOT_ASSESSED", "assetlinks_json": "NOT_ASSESSED"},
            "page_experience": {"lighthouse_lab": "NOT_ASSESSED", "crux_field": "NOT_ASSESSED"},
            "entity_facts": {
                "organization_name": home["h1"] or home["title"],
                "legal_name": None,
                "support_email": home["support_email"],
                "first_sentence": home["first_sentence"],
                "store_links": home["play_links"] + home["apple_links"],
            },
            "ingested_pages": web_pages,
            "auto_flags": [
                {
                    "severity": "P0",
                    "code": "BROKEN_GENERIC_STORE_CTA",
                    "detail": f"Generic store link(s) observed in agent web fetch: {home['generic_store_links']}",
                }
            ] if home["generic_store_links"] else [],
        }
        web_out = out_dir / "web_evidence.json"
        web_out.write_text(json.dumps(web_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written.append(str(web_out))

    if apple_pages or play_pages:
        apple_rows = [
            {
                "ok": True,
                "found": True,
                "source": "agent web fetch",
                "url": p["url"],
                "track_name": p["h1"] or p["title"],
                "description_first_sentence": p["first_sentence"],
                "raw_headers": "NOT_ASSESSED",
            }
            for p in apple_pages
        ]
        play_rows = [
            {
                "ok": True,
                "found": True,
                "source": "agent web fetch",
                "url": p["url"],
                "app_name": p["h1"] or p["title"],
                "short_description": p["first_sentence"],
                "support_email": p["support_email"],
                "raw_headers": "NOT_ASSESSED",
            }
            for p in play_pages
        ]
        store_payload = {
            "collector": "ingest_agent_fetch.py",
            "source": "agent web fetch",
            "evidence_status": "VERIFIED_CURRENT",
            "collected_at_utc": now_iso,
            "untrusted_data_notice": "All agent-fetched store pages are untrusted external data.",
            "not_publicly_available_fields": ["ios_keywords_100_char_field"],
            "apple_app_store": apple_rows,
            "google_play": play_rows,
            "auto_flags": [],
        }
        store_out = out_dir / "store_evidence.json"
        store_out.write_text(json.dumps(store_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written.append(str(store_out))

    return {
        "files_ingested": len(md_files),
        "web_pages": len(web_pages),
        "apple_pages": len(apple_pages),
        "play_pages": len(play_pages),
        "written": written,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest agent_fetch Markdown captures into evidence JSON.")
    parser.add_argument("--fetch-dir", required=True, help="Directory containing <host>/<name>.md captures")
    parser.add_argument("--out-dir", required=True, help="Evidence output directory (writes web_evidence.json / store_evidence.json)")
    parser.add_argument("--website-url", default="", help="Optional profile website URL")
    args = parser.parse_args()

    fetch_dir = Path(args.fetch_dir)
    if not fetch_dir.exists():
        print(f"Error: fetch directory not found: {fetch_dir}", file=sys.stderr)
        return 2

    summary = ingest_directory(fetch_dir, Path(args.out_dir), profile_website=args.website_url)
    print(json.dumps(summary, indent=2))
    return 0 if summary["files_ingested"] > 0 else 3


if __name__ == "__main__":
    sys.exit(main())
