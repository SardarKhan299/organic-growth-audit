#!/usr/bin/env python3
"""Environment & Network Preflight Checker (Step 0, v2.0.0).

Probes ONLY the required hosts for an audit with a strict 5-second timeout:
- The profile's website host (if given via --url or --profile)
- itunes.apple.com
- apps.apple.com
- play.google.com
- www.googleapis.com
- chromeuxreport.googleapis.com

Exits 0 when all required hosts are reachable; exits 3 if any host is blocked or unreachable.
Pure Python 3.10+ stdlib only.
"""

from __future__ import annotations

import argparse
import json
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

REQUIRED_HOSTS = [
    ("itunes.apple.com", "https://itunes.apple.com/lookup?id=0"),
    ("apps.apple.com", "https://apps.apple.com/"),
    ("play.google.com", "https://play.google.com/store/apps"),
    ("www.googleapis.com", "https://www.googleapis.com/"),
    ("chromeuxreport.googleapis.com", "https://chromeuxreport.googleapis.com/"),
]

USER_AGENT = "organic-growth-audit/2.0.0 (+network-check)"


def default_opener(url: str, timeout: int = 5) -> tuple[bool, int | None, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="HEAD")
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return True, resp.status, "reachable"
    except urllib.error.HTTPError as exc:
        # An HTTP status response proves network reachability to the host (even 400/404/405).
        return True, exc.code, f"reachable (HTTP {exc.code})"
    except Exception as exc:  # noqa: BLE001
        return False, None, f"blocked ({exc})"


def extract_website_from_profile(profile_path: str) -> str:
    text = Path(profile_path).read_text(encoding="utf-8")
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("website_url:"):
            val = s.split(":", 1)[1].split("#", 1)[0].strip().strip('"').strip("'")
            if val:
                return val
    return ""


def check_required_hosts(
    website_url: str = "",
    timeout: int = 5,
    opener: Callable[[str, int], tuple[bool, int | None, str]] | None = None,
) -> tuple[dict[str, Any], int]:
    probe = opener or default_opener
    targets: list[tuple[str, str]] = []
    seen_hosts: set[str] = set()

    if website_url.strip():
        u = website_url.strip()
        if "://" not in u:
            u = f"https://{u}"
        host = (urllib.parse.urlparse(u).hostname or "").lower()
        if host:
            targets.append((host, u))
            seen_hosts.add(host)

    for host, url in REQUIRED_HOSTS:
        if host not in seen_hosts:
            targets.append((host, url))
            seen_hosts.add(host)

    results: list[dict[str, Any]] = []
    blocked_hosts: list[str] = []
    for host, url in targets:
        ok, status, detail = probe(url, timeout)
        results.append({
            "host": host,
            "url": url,
            "status": "reachable" if ok else "blocked",
            "http_status": status,
            "detail": detail,
        })
        if not ok:
            blocked_hosts.append(host)

    exit_code = 0 if not blocked_hosts else 3
    payload = {
        "checker": "check_network.py",
        "all_reachable": len(blocked_hosts) == 0,
        "timeout_seconds": timeout,
        "hosts": results,
        "blocked_hosts": blocked_hosts,
    }
    return payload, exit_code


def main() -> int:
    parser = argparse.ArgumentParser(description="Check reachability of required audit hosts (5s timeout each).")
    parser.add_argument("--url", default="", help="Optional profile website URL")
    parser.add_argument("--profile", default="", help="Optional path to profile.yaml")
    parser.add_argument("--timeout", type=int, default=5, help="Per-host timeout in seconds (default: 5)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    website = args.url.strip()
    if not website and args.profile and Path(args.profile).exists():
        website = extract_website_from_profile(args.profile)

    payload, code = check_required_hosts(website_url=website, timeout=args.timeout)
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        for row in payload["hosts"]:
            print(f"{row['host']:34s} {row['status']} ({row['detail']})")
        if code != 0:
            print(
                "\nBlocked hosts detected: " + ", ".join(payload["blocked_hosts"]) + "\n"
                "See SKILL.md Step 0 to allow these domains or use the agent web-fetch fallback (scripts/ingest_agent_fetch.py).",
                file=sys.stderr,
            )
    return code


if __name__ == "__main__":
    sys.exit(main())
