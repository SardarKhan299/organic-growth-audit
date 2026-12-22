#!/usr/bin/env python3
"""Console Analytics CSV Ingestor & Week-over-Week Delta Calculator (v2.0.0).

Reads user-downloaded CSV exports from:
- App Store Connect Analytics (--asc-csv)
- Google Play Console Store Listing Acquisition (--play-csv)
- Google Search Console Performance (--gsc-csv)
- Optional GA4 / Firebase Event Counts (--ga4-csv)

Detects columns dynamically by header names, parses locale-formatted numbers
(e.g. "1,234.56", "1.234,56", "4,52%", "12.4%"), NEVER estimates missing numbers,
tags every metric `VERIFIED_CURRENT (console export)`, and computes WoW deltas
against an optional --previous metrics JSON.

Pure Python 3.10+ stdlib only.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any


def parse_locale_number(raw: Any, eu_locale: bool = False) -> float | None:
    """Parse US or European formatted numbers and percentages; return None if blank/unparseable."""
    if raw is None:
        return None
    s = str(raw).strip()
    if not s or s.lower() in {"-", "--", "n/a", "null", "unknown", "none"}:
        return None
    s = s.replace("\u00a0", "").replace(" ", "")
    is_pct = s.endswith("%")
    if is_pct:
        s = s[:-1]
    s = re.sub(r"^[$€£¥]", "", s)

    # Disambiguate "," vs "." decimal separators
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            # European: 1.234,56
            s = s.replace(".", "").replace(",", ".")
        else:
            # US: 1,234.56
            s = s.replace(",", "")
    elif "," in s:
        parts = s.split(",")
        if len(parts) == 2 and len(parts[1]) <= 2:
            # Likely decimal comma: 4,52 or 12,5
            s = s.replace(",", ".")
        else:
            # Thousands separator: 1,234 or 1,234,567
            s = s.replace(",", "")
    elif "." in s and eu_locale and re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        # European thousands separator: 1.200 or 1.234.567
        s = s.replace(".", "")

    try:
        val = float(s)
        return round(val, 4)
    except ValueError:
        return None


def _read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]], bool]:
    text = path.read_text(encoding="utf-8-sig")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return [], [], False
    # Skip leading console metadata preamble lines until the real CSV header row appears
    header_idx = 0
    for idx, ln in enumerate(lines[:10]):
        if ln.count(",") >= 2 or ln.count(";") >= 2:
            header_idx = idx
            break
    sample = "\n".join(lines[header_idx : header_idx + 5])
    delimiter = ";" if sample.count(";") > sample.count(",") else ","
    eu_locale = delimiter == ";" or bool(re.search(r"\d,\d{1,2}%", sample))
    reader = csv.DictReader(lines[header_idx:], delimiter=delimiter)
    headers = [h.strip() for h in (reader.fieldnames or []) if h]
    rows: list[dict[str, str]] = []
    for row in reader:
        rows.append({(k or "").strip(): (v or "").strip() for k, v in row.items() if k})
    return headers, rows, eu_locale


def _find_col(headers: list[str], patterns: list[str]) -> str | None:
    for pat in patterns:
        rx = re.compile(pat, re.IGNORECASE)
        for h in headers:
            if rx.search(h):
                return h
    return None


def ingest_asc_csv(path: Path) -> dict[str, Any]:
    headers, rows, eu = _read_csv_rows(path)
    src_col = _find_col(headers, [r"source", r"channel", r"referrer", r"date"])
    imp_col = _find_col(headers, [r"impression"])
    ppv_col = _find_col(headers, [r"product\s*page\s*view", r"page\s*view"])
    dl_col = _find_col(headers, [r"total\s*download", r"first[- ]time\s*download", r"download", r"units"])
    cvr_col = _find_col(headers, [r"conversion\s*rate", r"\bcvr\b"])

    by_source: dict[str, dict[str, float | None]] = {}
    totals = {"impressions": 0.0, "product_page_views": 0.0, "downloads": 0.0}
    seen_totals = {"impressions": False, "product_page_views": False, "downloads": False}

    for r in rows:
        label = r.get(src_col or "", "all") or "all"
        imp = parse_locale_number(r.get(imp_col), eu) if imp_col else None
        ppv = parse_locale_number(r.get(ppv_col), eu) if ppv_col else None
        dl = parse_locale_number(r.get(dl_col), eu) if dl_col else None
        cvr = parse_locale_number(r.get(cvr_col), eu) if cvr_col else None
        by_source[label] = {"impressions": imp, "product_page_views": ppv, "downloads": dl, "conversion_rate_pct": cvr}
        if imp is not None:
            totals["impressions"] += imp
            seen_totals["impressions"] = True
        if ppv is not None:
            totals["product_page_views"] += ppv
            seen_totals["product_page_views"] = True
        if dl is not None:
            totals["downloads"] += dl
            seen_totals["downloads"] = True

    final_totals = {k: (round(v, 2) if seen_totals[k] else None) for k, v in totals.items()}
    if final_totals["product_page_views"] and final_totals["downloads"] is not None:
        final_totals["computed_cvr_pct"] = round(100.0 * final_totals["downloads"] / final_totals["product_page_views"], 2)
    else:
        final_totals["computed_cvr_pct"] = None

    return {
        "source": "App Store Connect",
        "file": path.name,
        "evidence_status": "VERIFIED_CURRENT (console export)",
        "rows_parsed": len(rows),
        "totals": final_totals,
        "by_source": by_source,
    }


def ingest_play_csv(path: Path) -> dict[str, Any]:
    headers, rows, eu = _read_csv_rows(path)
    src_col = _find_col(headers, [r"search\s*term", r"traffic\s*source", r"acquisition\s*channel", r"source", r"country", r"date"])
    vis_col = _find_col(headers, [r"store\s*listing\s*visitor", r"visitor"])
    acq_col = _find_col(headers, [r"store\s*listing\s*acquisition", r"acquisition", r"install"])
    cvr_col = _find_col(headers, [r"conversion\s*rate", r"\bcvr\b"])

    by_dim: dict[str, dict[str, float | None]] = {}
    totals = {"visitors": 0.0, "acquisitions": 0.0}
    seen = {"visitors": False, "acquisitions": False}

    for r in rows:
        label = r.get(src_col or "", "all") or "all"
        vis = parse_locale_number(r.get(vis_col), eu) if vis_col else None
        acq = parse_locale_number(r.get(acq_col), eu) if acq_col else None
        cvr = parse_locale_number(r.get(cvr_col), eu) if cvr_col else None
        by_dim[label] = {"visitors": vis, "acquisitions": acq, "conversion_rate_pct": cvr}
        if vis is not None:
            totals["visitors"] += vis
            seen["visitors"] = True
        if acq is not None:
            totals["acquisitions"] += acq
            seen["acquisitions"] = True

    final_totals = {k: (round(v, 2) if seen[k] else None) for k, v in totals.items()}
    if final_totals["visitors"] and final_totals["acquisitions"] is not None:
        final_totals["computed_cvr_pct"] = round(100.0 * final_totals["acquisitions"] / final_totals["visitors"], 2)
    else:
        final_totals["computed_cvr_pct"] = None

    return {
        "source": "Google Play Console",
        "file": path.name,
        "evidence_status": "VERIFIED_CURRENT (console export)",
        "rows_parsed": len(rows),
        "totals": final_totals,
        "by_segment": by_dim,
    }


def ingest_gsc_csv(path: Path) -> dict[str, Any]:
    headers, rows, eu = _read_csv_rows(path)
    dim_col = _find_col(headers, [r"top\s*quer", r"query", r"top\s*page", r"page", r"date"])
    clk_col = _find_col(headers, [r"click"])
    imp_col = _find_col(headers, [r"impression"])
    ctr_col = _find_col(headers, [r"\bctr\b"])
    pos_col = _find_col(headers, [r"position"])

    items: list[dict[str, Any]] = []
    clicks_sum = 0.0
    impr_sum = 0.0
    seen_c = False
    seen_i = False
    for r in rows:
        clk = parse_locale_number(r.get(clk_col), eu) if clk_col else None
        imp = parse_locale_number(r.get(imp_col), eu) if imp_col else None
        ctr = parse_locale_number(r.get(ctr_col), eu) if ctr_col else None
        pos = parse_locale_number(r.get(pos_col), eu) if pos_col else None
        items.append({
            "dimension": r.get(dim_col or "", ""),
            "clicks": clk,
            "impressions": imp,
            "ctr_pct": ctr,
            "position": pos,
        })
        if clk is not None:
            clicks_sum += clk
            seen_c = True
        if imp is not None:
            impr_sum += imp
            seen_i = True

    totals = {
        "clicks": round(clicks_sum, 2) if seen_c else None,
        "impressions": round(impr_sum, 2) if seen_i else None,
        "computed_ctr_pct": round(100.0 * clicks_sum / impr_sum, 2) if (seen_c and seen_i and impr_sum > 0) else None,
    }
    return {
        "source": "Google Search Console",
        "file": path.name,
        "evidence_status": "VERIFIED_CURRENT (console export)",
        "rows_parsed": len(rows),
        "totals": totals,
        "top_rows": items[:50],
    }


def ingest_ga4_csv(path: Path) -> dict[str, Any]:
    headers, rows, eu = _read_csv_rows(path)
    ev_col = _find_col(headers, [r"event\s*name", r"event"])
    cnt_col = _find_col(headers, [r"event\s*count", r"count", r"conversions"])
    usr_col = _find_col(headers, [r"total\s*user", r"active\s*user", r"user"])

    events: dict[str, dict[str, float | None]] = {}
    for r in rows:
        name = r.get(ev_col or "", "")
        if not name:
            continue
        events[name] = {
            "event_count": parse_locale_number(r.get(cnt_col), eu) if cnt_col else None,
            "users": parse_locale_number(r.get(usr_col), eu) if usr_col else None,
        }
    return {
        "source": "GA4 / Firebase",
        "file": path.name,
        "evidence_status": "VERIFIED_CURRENT (console export)",
        "rows_parsed": len(rows),
        "events": events,
    }


def compute_wow_deltas(current: dict[str, Any], previous: dict[str, Any]) -> dict[str, Any]:
    deltas: dict[str, Any] = {}
    for section in ("app_store_connect", "google_play_console", "google_search_console"):
        cur_t = (current.get(section) or {}).get("totals") or {}
        prev_t = (previous.get(section) or {}).get("totals") or {}
        if not cur_t or not prev_t:
            continue
        sec_delta: dict[str, Any] = {}
        for k, cur_v in cur_t.items():
            prev_v = prev_t.get(k)
            if isinstance(cur_v, (int, float)) and isinstance(prev_v, (int, float)):
                diff = round(cur_v - prev_v, 2)
                pct = round(100.0 * diff / prev_v, 2) if prev_v != 0 else None
                sec_delta[k] = {"previous": prev_v, "current": cur_v, "abs_delta": diff, "pct_delta": pct}
        if sec_delta:
            deltas[section] = sec_delta
    return deltas


def ingest_metrics(
    period: str,
    asc_csv: str = "",
    play_csv: str = "",
    gsc_csv: str = "",
    ga4_csv: str = "",
    previous_json: str = "",
) -> dict[str, Any]:
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload: dict[str, Any] = {
        "collector": "ingest_metrics.py",
        "evidence_status": "VERIFIED_CURRENT (console export)",
        "collected_at_utc": now_iso,
        "period": period or "UNKNOWN",
        "app_store_connect": ingest_asc_csv(Path(asc_csv)) if asc_csv and Path(asc_csv).exists() else None,
        "google_play_console": ingest_play_csv(Path(play_csv)) if play_csv and Path(play_csv).exists() else None,
        "google_search_console": ingest_gsc_csv(Path(gsc_csv)) if gsc_csv and Path(gsc_csv).exists() else None,
        "ga4_firebase": ingest_ga4_csv(Path(ga4_csv)) if ga4_csv and Path(ga4_csv).exists() else None,
        "wow_deltas": {},
    }
    if previous_json and Path(previous_json).exists():
        prev = json.loads(Path(previous_json).read_text(encoding="utf-8"))
        payload["wow_deltas"] = compute_wow_deltas(payload, prev)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest ASC, Play Console, GSC, and GA4 CSV exports with WoW deltas.")
    parser.add_argument("--period", default="", help="Reporting window (e.g. 2026-12-15..2026-12-21)")
    parser.add_argument("--asc-csv", default="", help="App Store Connect analytics CSV")
    parser.add_argument("--play-csv", default="", help="Google Play Console store-listing acquisition CSV")
    parser.add_argument("--gsc-csv", default="", help="Google Search Console performance CSV")
    parser.add_argument("--ga4-csv", default="", help="Optional GA4/Firebase events CSV")
    parser.add_argument("--previous", default="", help="Optional previous metrics_<date>.json for WoW deltas")
    parser.add_argument("--out", required=True, help="Output JSON path (e.g. evidence/metrics_2026-12-22.json)")
    args = parser.parse_args()

    payload = ingest_metrics(
        period=args.period,
        asc_csv=args.asc_csv,
        play_csv=args.play_csv,
        gsc_csv=args.gsc_csv,
        ga4_csv=args.ga4_csv,
        previous_json=args.previous,
    )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[ingest_metrics] Wrote {out_path} (WoW sections={list(payload['wow_deltas'].keys())})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
