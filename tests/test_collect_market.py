"""Offline fixture unit tests for scripts/collect_market.py (Prompt 5)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import collect_market  # noqa: E402


class TestCollectMarket(unittest.TestCase):
    def test_seed_terms_cap_and_provenance(self) -> None:
        profile = {"project_name": "PocketPulse", "seed_keywords": [f"term {i}" for i in range(60)]}
        seeds = collect_market.build_seed_terms(profile)
        self.assertEqual(len(seeds), 40)
        self.assertTrue(all("source" in s and "term" in s for s in seeds))

    def test_market_collector_with_fixtures_and_popularity_csv(self) -> None:
        itunes_json = (FIXTURES / "itunes_search_budget.json").read_text(encoding="utf-8")
        play_app_html = (FIXTURES / "play_product_page.html").read_text(encoding="utf-8")
        play_search_html = '<a href="/store/apps/details?id=com.syn.one">One</a><a href="/store/apps/details?id=com.pocketpulse.app">Ours</a>'

        def fake_http(url: str):
            if "itunes.apple.com/search" in url:
                return True, 200, itunes_json, None
            if "play.google.com/store/search" in url:
                return True, 200, play_search_html, None
            if "play.google.com/store/apps/details" in url:
                return True, 200, play_app_html, None
            return False, None, "", "unexpected url"

        profile = {
            "project_name": "PocketPulse",
            "properties": {"ios_app_id": "999000111", "android_package_id": "com.pocketpulse.app"},
            "markets": {"primary_country": "US", "languages": ["en"]},
            "seed_keywords": ["bill reminder"],
        }

        with tempfile.TemporaryDirectory() as td:
            pop_csv = Path(td) / "pop.csv"
            pop_csv.write_text("term,country,popularity,source,date\nbill reminder,US,48,Apple Ads,2026-12-20\n", encoding="utf-8")
            payload, code = collect_market.collect_market_evidence(
                profile=profile,
                popularity_csv=str(pop_csv),
                cache_dir=Path(td) / "cache",
                http_fn=fake_http,
                sleep_fn=lambda _s: None,
            )

        self.assertEqual(code, 0)
        self.assertEqual(payload["evidence_status"], "VERIFIED_CURRENT")
        self.assertIn("approximates App Store search", payload["disclaimer"])
        a_snap = payload["apple_search_snapshots"][0]
        self.assertEqual(a_snap["our_rank"], 2)
        self.assertEqual(a_snap["signals"]["popularity"], "48")
        self.assertEqual(a_snap["signals"]["popularity_status"], "VERIFIED_AT_DATE")
        self.assertGreater(len(payload["qa_questions_from_public_sources"]), 0)


if __name__ == "__main__":
    unittest.main()
