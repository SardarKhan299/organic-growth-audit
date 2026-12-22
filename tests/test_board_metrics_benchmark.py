"""Offline unit tests for make_board.py, ingest_metrics.py, and benchmark_sheet.py (Prompts 8 & 9)."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import benchmark_sheet  # noqa: E402
import ingest_metrics  # noqa: E402
import make_board  # noqa: E402


class TestBoardMetricsAndBenchmark(unittest.TestCase):
    def test_make_board_seeds_lv_rows_and_5_csvs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ev_dir = Path(td) / "evidence"
            ev_dir.mkdir()
            (ev_dir / "web_evidence.json").write_text(json.dumps({
                "collector": "collect_web.py",
                "evidence_status": "VERIFIED_CURRENT",
                "collected_at_utc": "2026-12-22T10:00:00Z",
                "auto_flags": [
                    {"severity": "P0", "code": "BROKEN_GENERIC_STORE_CTA", "detail": "Generic store CTA", "closure_proof_command": "curl -s https://example.test | grep id123"}
                ],
            }), encoding="utf-8")
            out_dir = Path(td) / "board"
            counts = make_board.build_board_files(ev_dir, out_dir)
            self.assertEqual(counts["discrepancy_rows"], 1)
            for fname in ("evidence.csv", "discrepancies.csv", "items.csv", "experiments.csv", "signoff.csv"):
                self.assertTrue((out_dir / fname).exists(), f"Missing {fname}")
            with (out_dir / "discrepancies.csv").open("r", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(rows[0]["lv_id"], "LV-01")
            self.assertEqual(rows[0]["owner"], "UNKNOWN")
            self.assertIn("curl -s", rows[0]["closure_test"])

    def test_ingest_metrics_console_csvs_and_wow_deltas(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            prev_path = Path(td) / "metrics_prev.json"
            prev_path.write_text(json.dumps({
                "app_store_connect": {"totals": {"impressions": 1500.0, "product_page_views": 500.0, "downloads": 120.0}},
                "google_play_console": {"totals": {"visitors": 1400.0, "acquisitions": 300.0}},
                "google_search_console": {"totals": {"clicks": 100.0, "impressions": 2000.0}},
            }), encoding="utf-8")

            res = ingest_metrics.ingest_metrics(
                period="2026-12-15..2026-12-21",
                asc_csv=str(FIXTURES / "asc_export.csv"),
                play_csv=str(FIXTURES / "play_console_export.csv"),
                gsc_csv=str(FIXTURES / "gsc_export.csv"),
                ga4_csv=str(FIXTURES / "ga4_export.csv"),
                previous_json=str(prev_path),
            )
            self.assertEqual(res["evidence_status"], "VERIFIED_CURRENT (console export)")
            self.assertEqual(res["app_store_connect"]["totals"]["impressions"], 1700.0)
            self.assertEqual(res["google_play_console"]["totals"]["visitors"], 1600.0)
            self.assertEqual(res["google_play_console"]["totals"]["acquisitions"], 380.0)
            self.assertEqual(res["google_search_console"]["totals"]["clicks"], 127.0)
            self.assertEqual(res["ga4_firebase"]["events"]["first_bill_created"]["event_count"], 140.0)
            self.assertEqual(res["wow_deltas"]["app_store_connect"]["downloads"]["abs_delta"], 27.0)
            self.assertEqual(res["wow_deltas"]["google_play_console"]["acquisitions"]["abs_delta"], 80.0)

    def test_benchmark_sheet_init_and_summarize(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            sheet = Path(td) / "bench.csv"
            prompts = [{"prompt_id": "P-01", "audience_side": "B2C", "locale": "en-US", "prompt_text": "Best bill reminder app?"}]
            n = benchmark_sheet.init_sheet(sheet, prompts, engines=["ChatGPT", "Perplexity"], runs_per_engine=3, country="US")
            self.assertEqual(n, 6)

            # Fill rows cleanly and summarize
            with sheet.open("r", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            rows[0]["mentioned"] = "yes"
            rows[0]["facts_accuracy"] = "correct"
            rows[1]["mentioned"] = "yes"
            rows[1]["facts_accuracy"] = "incorrect"
            rows[1]["incorrect_or_outdated_fact"] = "Stated app costs $99/month"
            rows[2]["mentioned"] = "no"
            rows[2]["competitors_named"] = "YNAB;Copilot"
            with sheet.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=benchmark_sheet.CSV_COLUMNS)
                w.writeheader()
                w.writerows(rows)

            summary = benchmark_sheet.summarize_sheet(sheet)
            self.assertEqual(summary["completed_runs"], 3)
            self.assertEqual(summary["mention_rate_by_engine"]["ChatGPT"]["mention_rate_pct"], 66.7)
            self.assertEqual(len(summary["incorrect_or_outdated_facts"]), 1)


if __name__ == "__main__":
    unittest.main()
