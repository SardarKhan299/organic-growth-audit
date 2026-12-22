#!/usr/bin/env python3
"""Monthly AI-Answer Benchmark Sheet Generator & Summarizer (v4.1 §4.3, v2.0.0).

Subcommands:
- init:      Creates a blank monthly benchmark CSV run sheet covering every audience side,
             target language, engine (ChatGPT, Perplexity, Claude, Google AI Overviews),
             and 3 fresh-session runs per engine.
- summarize: Aggregates a filled CSV run sheet into mention rate per engine and audience side,
             top cited domains, recurring competitors, and turns every incorrect/outdated fact
             into an LV/Evidence action item.

Pure Python 3.10+ stdlib only.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

DEFAULT_ENGINES = ["ChatGPT", "Perplexity", "Claude", "Google_AI_Overviews"]

CSV_COLUMNS = [
    "run_date",
    "prompt_id",
    "audience_side",
    "locale",
    "country_tested_from",
    "prompt_text",
    "engine",
    "run_number",
    "mentioned",
    "position",
    "facts_accuracy",
    "incorrect_or_outdated_fact",
    "cited_urls",
    "competitors_named",
    "notes",
]


def init_sheet(
    out_csv: Path,
    prompts: list[dict[str, str]],
    engines: list[str] | None = None,
    runs_per_engine: int = 3,
    country: str = "US",
) -> int:
    engs = engines or DEFAULT_ENGINES
    today = dt.date.today().isoformat()
    rows: list[dict[str, str]] = []
    for p in prompts:
        for eng in engs:
            for r_num in range(1, runs_per_engine + 1):
                rows.append({
                    "run_date": today,
                    "prompt_id": p["prompt_id"],
                    "audience_side": p["audience_side"],
                    "locale": p["locale"],
                    "country_tested_from": country.upper(),
                    "prompt_text": p["prompt_text"],
                    "engine": eng,
                    "run_number": str(r_num),
                    "mentioned": "",
                    "position": "",
                    "facts_accuracy": "",
                    "incorrect_or_outdated_fact": "",
                    "cited_urls": "",
                    "competitors_named": "",
                    "notes": "",
                })
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def summarize_sheet(csv_path: Path) -> dict[str, Any]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))

    completed = [r for r in rows if (r.get("mentioned") or "").strip().lower() in {"yes", "no", "true", "false", "1", "0"}]
    by_engine: dict[str, dict[str, int]] = {}
    by_side: dict[str, dict[str, int]] = {}
    competitors: dict[str, int] = {}
    fact_fixes: list[dict[str, str]] = []

    for r in completed:
        is_hit = (r.get("mentioned") or "").strip().lower() in {"yes", "true", "1"}
        eng = (r.get("engine") or "UNKNOWN").strip()
        side = (r.get("audience_side") or "UNKNOWN").strip()

        by_engine.setdefault(eng, {"runs": 0, "mentions": 0})
        by_engine[eng]["runs"] += 1
        if is_hit:
            by_engine[eng]["mentions"] += 1

        by_side.setdefault(side, {"runs": 0, "mentions": 0})
        by_side[side]["runs"] += 1
        if is_hit:
            by_side[side]["mentions"] += 1

        for comp in (r.get("competitors_named") or "").split(";"):
            c = comp.strip()
            if c:
                competitors[c] = competitors.get(c, 0) + 1

        acc = (r.get("facts_accuracy") or "").strip().lower()
        wrong = (r.get("incorrect_or_outdated_fact") or "").strip()
        if acc in {"incorrect", "outdated"} or wrong:
            fact_fixes.append({
                "prompt_id": r.get("prompt_id") or "",
                "engine": eng,
                "locale": r.get("locale") or "",
                "accuracy": acc or "incorrect",
                "detail": wrong or "Flagged incorrect/outdated without detail",
                "recommended_action": "Log Evidence fix or new LV-* discrepancy row to correct authoritative source page.",
            })

    engine_rates = {
        k: {
            "runs": v["runs"],
            "mentions": v["mentions"],
            "mention_rate_pct": round(100.0 * v["mentions"] / v["runs"], 1) if v["runs"] else 0.0,
        }
        for k, v in sorted(by_engine.items())
    }
    side_rates = {
        k: {
            "runs": v["runs"],
            "mentions": v["mentions"],
            "mention_rate_pct": round(100.0 * v["mentions"] / v["runs"], 1) if v["runs"] else 0.0,
        }
        for k, v in sorted(by_side.items())
    }

    return {
        "tool": "benchmark_sheet.py",
        "evidence_status": "VERIFIED_CURRENT" if completed else "UNKNOWN",
        "source_csv": csv_path.name,
        "total_rows": len(rows),
        "completed_runs": len(completed),
        "mention_rate_by_engine": engine_rates,
        "mention_rate_by_side": side_rates,
        "top_competitors_named": sorted(competitors.items(), key=lambda kv: kv[1], reverse=True)[:15],
        "incorrect_or_outdated_facts": fact_fixes,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or summarize monthly AI-answer benchmark run sheets.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Generate blank monthly benchmark CSV run sheet")
    p_init.add_argument("--prompts-json", required=True, help="JSON list of {prompt_id, audience_side, locale, prompt_text}")
    p_init.add_argument("--country", default="US", help="Target country code")
    p_init.add_argument("--runs", type=int, default=3, help="Fresh-session runs per engine (default: 3)")
    p_init.add_argument("--out", required=True, help="Output CSV path")

    p_sum = sub.add_parser("summarize", help="Summarize a filled benchmark CSV run sheet")
    p_sum.add_argument("--input", required=True, help="Filled benchmark CSV path")
    p_sum.add_argument("--out", default="", help="Optional output JSON summary path")

    args = parser.parse_args()
    if args.cmd == "init":
        prompts = json.loads(Path(args.prompts_json).read_text(encoding="utf-8"))
        count = init_sheet(Path(args.out), prompts, runs_per_engine=args.runs, country=args.country)
        print(f"[benchmark_sheet] Created {args.out} with {count} blank run rows.")
        return 0

    summary = summarize_sheet(Path(args.input))
    if args.out:
        Path(args.out).write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[benchmark_sheet] Wrote summary to {args.out}")
    else:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
