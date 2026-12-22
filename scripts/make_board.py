#!/usr/bin/env python3
"""Generate the 5-table v4.1 Operations Board CSVs from live evidence JSONs (v2.0.0).

Creates:
- evidence.csv      (seeded from web/store/market evidence)
- discrepancies.csv (seeded from auto_flags as LV-01 onward with severity, surface, closure_test, owner=UNKNOWN)
- items.csv         (schema ready for 8-state lifecycle & Founder Digest)
- experiments.csv   (schema ready for activation-judged experiments)
- signoff.csv       (pre-seeded with Gate 1 / Brand Truth v1 & v1.1 / Gate 2 / Gate 3 sign-off rows)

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


def _infer_surface(code: str, source_file: str) -> str:
    c = code.upper()
    if c.startswith("APPLE"):
        return "Apple App Store"
    if c.startswith("PLAY"):
        return "Google Play"
    if c.startswith("CROSS_SURFACE"):
        return "Cross-Surface"
    if "store" in source_file:
        return "Store"
    if "market" in source_file:
        return "Market"
    return "Web"


def build_board_files(evidence_dir: Path, out_dir: Path, start_lv: int = 1, today: dt.date | None = None) -> dict[str, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    ref_date = today or dt.date.today()
    today_iso = ref_date.isoformat()
    exp_7d = (ref_date + dt.timedelta(days=7)).isoformat()

    evidence_rows: list[dict[str, str]] = []
    discrepancy_rows: list[dict[str, str]] = []
    ev_idx = 1
    lv_idx = start_lv

    json_files = sorted(evidence_dir.glob("*.json")) if evidence_dir.exists() else []
    for jf in json_files:
        try:
            data: dict[str, Any] = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue

        collector = str(data.get("collector") or jf.name)
        status = str(data.get("evidence_status") or "UNKNOWN")
        collected = str(data.get("collected_at_utc") or today_iso)[:10]

        ev_id = f"EV-{ev_idx:03d}"
        ev_idx += 1
        evidence_rows.append({
            "evidence_id": ev_id,
            "date_checked": collected,
            "surface": _infer_surface("", jf.name),
            "claim_or_metric": f"Collector run: {collector}",
            "observed_value": f"status={status}; flags={len(data.get('auto_flags') or [])}",
            "evidence_status": status,
            "source_url_or_file": f"evidence/{jf.name}",
            "expires_on": exp_7d if status == "VERIFIED_CURRENT" else "",
            "owner": "UNKNOWN",
        })

        for flag in data.get("auto_flags") or []:
            if not isinstance(flag, dict):
                continue
            code = str(flag.get("code") or "FLAG")
            sev = str(flag.get("severity") or "P1")
            detail = str(flag.get("detail") or "")
            closure = str(flag.get("closure_proof_command") or f"Re-run {collector} and confirm {code} no longer appears.")
            lv_id = f"LV-{lv_idx:02d}"
            lv_idx += 1
            discrepancy_rows.append({
                "lv_id": lv_id,
                "severity": sev,
                "surface": _infer_surface(code, jf.name),
                "issue_summary": f"[{code}] {detail}",
                "evidence_id": ev_id,
                "recommended_fix": f"Resolve {code} and verify with closure test.",
                "owner": "UNKNOWN",
                "status": "OPEN",
                "closure_test": closure,
            })

    signoff_rows = [
        {
            "signoff_id": "SO-01",
            "item_or_gate": "BRAND_TRUTH.md v1 (Entity, URLs, Markets, Safety, Crawler Policy)",
            "version": "v1",
            "role": "Founder / Growth Owner",
            "owner": "UNKNOWN",
            "due_date": (ref_date + dt.timedelta(days=7)).isoformat(),
            "status": "PENDING",
            "signed_at": "",
            "proof_link": "BRAND_TRUTH.md",
        },
        {
            "signoff_id": "SO-02",
            "item_or_gate": "Gate 1 — All P0 LV-* rows closed or accepted in writing",
            "version": "v1",
            "role": "Founder / Growth Owner",
            "owner": "UNKNOWN",
            "due_date": (ref_date + dt.timedelta(days=14)).isoformat(),
            "status": "PENDING",
            "signed_at": "",
            "proof_link": "board/discrepancies.csv",
        },
        {
            "signoff_id": "SO-03",
            "item_or_gate": "BRAND_TRUTH.md v1.1 (Pricing, Mechanics, Privacy/SDKs, Consent, UI Locales)",
            "version": "v1.1",
            "role": "Founder + Privacy / Compliance Specialist",
            "owner": "UNKNOWN",
            "due_date": (ref_date + dt.timedelta(days=21)).isoformat(),
            "status": "PENDING",
            "signed_at": "",
            "proof_link": "BRAND_TRUTH.md",
        },
        {
            "signoff_id": "SO-04",
            "item_or_gate": "Gate 2 — Activation & Attribution End-to-End (Unlocks Promotion)",
            "version": "v1",
            "role": "Founder / Growth Owner",
            "owner": "UNKNOWN",
            "due_date": (ref_date + dt.timedelta(days=30)).isoformat(),
            "status": "PENDING",
            "signed_at": "",
            "proof_link": "evidence/",
        },
        {
            "signoff_id": "SO-05",
            "item_or_gate": "Gate 3 — Repeat Use & Operational Capacity Verified",
            "version": "v1",
            "role": "Founder / Growth Owner",
            "owner": "UNKNOWN",
            "due_date": (ref_date + dt.timedelta(days=60)).isoformat(),
            "status": "PENDING",
            "signed_at": "",
            "proof_link": "board/experiments.csv",
        },
    ]

    def write_csv(filename: str, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
        with (out_dir / filename).open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    write_csv(
        "evidence.csv",
        ["evidence_id", "date_checked", "surface", "claim_or_metric", "observed_value", "evidence_status", "source_url_or_file", "expires_on", "owner"],
        evidence_rows,
    )
    write_csv(
        "discrepancies.csv",
        ["lv_id", "severity", "surface", "issue_summary", "evidence_id", "recommended_fix", "owner", "status", "closure_test"],
        discrepancy_rows,
    )
    write_csv(
        "items.csv",
        ["item_id", "version", "state", "channel", "audience_side", "locale", "title", "linked_lv_or_goal", "claim_ids", "native_reviewer", "gatekeeper_verdict", "approved_by_founder", "target_date", "publish_mode", "published_url"],
        [],
    )
    write_csv(
        "experiments.csv",
        ["exp_id", "hypothesis", "variable", "surface_and_locale", "primary_metric", "guardrail_metric", "sample_window", "baseline_value", "result", "decision"],
        [],
    )
    write_csv(
        "signoff.csv",
        ["signoff_id", "item_or_gate", "version", "role", "owner", "due_date", "status", "signed_at", "proof_link"],
        signoff_rows,
    )

    return {
        "evidence_rows": len(evidence_rows),
        "discrepancy_rows": len(discrepancy_rows),
        "signoff_rows": len(signoff_rows),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create 5-table v4.1 operations board CSVs from live evidence JSONs.")
    parser.add_argument("--evidence-dir", required=True, help="Directory with web_evidence.json / store_evidence.json / market_evidence.json")
    parser.add_argument("--out-dir", required=True, help="Output directory for board CSV files")
    parser.add_argument("--start-lv", type=int, default=1, help="Starting LV number (default: 1 -> LV-01)")
    args = parser.parse_args()

    counts = build_board_files(Path(args.evidence_dir), Path(args.out_dir), start_lv=args.start_lv)
    print(f"[make_board] Created 5 CSVs in {args.out_dir}: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
