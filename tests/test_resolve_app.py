"""Offline unit tests for scripts/resolve_app.py (Prompt 6)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import collect_web  # noqa: E402
import resolve_app  # noqa: E402


class TestResolveApp(unittest.TestCase):
    def test_url_parsing_apple_play_and_website(self) -> None:
        a1 = resolve_app.parse_input_url("https://apps.apple.com/nl/app/my-app/id123456789")
        self.assertEqual(a1["kind"], "apple")
        self.assertEqual(a1["ios_app_id"], "123456789")
        self.assertEqual(a1["country"], "NL")

        a2 = resolve_app.parse_input_url("https://apps.apple.com/app/id987654321")
        self.assertEqual(a2["kind"], "apple")
        self.assertEqual(a2["ios_app_id"], "987654321")

        p = resolve_app.parse_input_url("https://play.google.com/store/apps/details?id=com.test.app&hl=de-DE&gl=DE&referrer=utm")
        self.assertEqual(p["kind"], "play")
        self.assertEqual(p["android_package_id"], "com.test.app")
        self.assertEqual(p["country"], "DE")
        self.assertEqual(p["language"], "de")

        w = resolve_app.parse_input_url("https://example.org/pricing")
        self.assertEqual(w["kind"], "website")
        self.assertEqual(w["website_url"], "https://example.org/pricing")

    def test_business_model_inference_marketplace_utility_and_saas(self) -> None:
        mkt = resolve_app.rank_business_model_candidates({
            "name": "LocalHost",
            "description": "Peer-to-peer marketplace connecting travelers and verified locals for city meetups.",
            "primary_genre": "Travel",
            "ios_app_id": "111",
        })
        self.assertEqual(mkt[0]["archetype"], "two_sided_marketplace")
        self.assertEqual(mkt[0]["evidence_status"], "HYPOTHESIS")

        util = resolve_app.rank_business_model_candidates({
            "name": "BillMate",
            "description": "Personal budget planner, expense tracker, and bill reminder utility.",
            "primary_genre": "Finance",
            "ios_app_id": "222",
        })
        self.assertEqual(util[0]["archetype"], "b2c_mobile_app")

        saas = resolve_app.rank_business_model_candidates({
            "name": "RepoAudit",
            "description": "B2B SaaS compliance workspace for enterprise engineering teams and CI/CD repositories.",
            "primary_genre": "Developer Tools",
        })
        self.assertEqual(saas[0]["archetype"], "b2b_saas")

    def test_resolve_from_apple_url_discovers_website_and_defaults_regional(self) -> None:
        lookup_body = json.dumps({
            "results": [{
                "trackName": "PocketPulse",
                "sellerName": "PocketPulse Labs",
                "sellerUrl": "https://pocketpulse.example",
                "primaryGenreName": "Finance",
                "description": "Personal budget tracker and bill planner.",
                "userRatingCount": 35,
                "languageCodesISO2A": ["EN"],
            }]
        })

        def fake_http(url: str):
            if "itunes.apple.com/lookup" in url:
                return True, 200, lookup_body, None
            if "pocketpulse.example" in url:
                return True, 200, '<a href="https://play.google.com/store/apps/details?id=com.pocketpulse.app">Play</a>', None
            return False, None, "", "blocked"

        with mock.patch.object(collect_web, "capture_rendered_dom", return_value={"status": "NOT_ASSESSED"}):
            draft = resolve_app.resolve_from_url("https://apps.apple.com/us/app/pocketpulse/id999000111", http_fn=fake_http)

        self.assertEqual(draft["properties"]["website_url"], "https://pocketpulse.example")
        self.assertEqual(draft["properties"]["android_package_id"], "com.pocketpulse.app")
        self.assertEqual(draft["markets"]["market_scope"], "regional")
        self.assertEqual(len(draft["confirmation_questions"]), 5)


if __name__ == "__main__":
    unittest.main()
