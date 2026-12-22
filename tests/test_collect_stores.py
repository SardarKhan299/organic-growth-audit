"""Unit & Prompt-0/Prompt-4 offline fixture tests for scripts/collect_stores.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import collect_stores  # noqa: E402
from rules import load_rules  # noqa: E402


class TestCollectStores(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rules = load_rules()

    # Prompt 0 Regression #7
    def test_play_preview_admin_vercel_host_raises_p0(self) -> None:
        play_rows = [{
            "ok": True, "found": True, "country": "US", "language": "en",
            "app_name": "MyApp Budget Tool", "app_name_chars": 17,
            "short_description": "Track budgets daily.",
            "developer_url_in_ld": "https://myapp-admin.vercel.app",
            "rating_count": "25",
        }]
        flags = collect_stores.build_store_flags([], play_rows, ["en"], self.rules, profile_website="https://myapp.com")
        p0 = [f for f in flags if f["severity"] == "P0" and "DEVELOPER_URL" in f["code"]]
        self.assertEqual(len(p0), 1)

    # Prompt 0 Regression #8
    def test_badmintonclub_is_not_flagged_as_admin(self) -> None:
        sev, _ = collect_stores.classify_store_url("https://www.badmintonclub.com", "https://www.badmintonclub.com", self.rules)
        self.assertIsNone(sev)
        sev2, _ = collect_stores.classify_store_url("https://www.badmintonclub.com", "https://other.example", self.rules)
        self.assertNotEqual(sev2, "P0")

    # Prompt 0 Regression #9
    def test_english_only_app_across_16_countries_deduplicates_missing_languages(self) -> None:
        countries = ["US", "GB", "DE", "FR", "ES", "MX", "BR", "IT", "JP", "KR", "NL", "TR", "ID", "IN", "SA", "TW"]
        apple_rows = [{
            "ok": True, "found": True, "country": cc, "track_name": "MyApp Budget Tool",
            "track_name_chars": 17, "user_rating_count": 50, "languages_iso2a": ["EN"],
            "iphone_screenshot_count": 5, "days_since_last_update": 10,
        } for cc in countries]
        flags = collect_stores.build_store_flags(apple_rows, [], ["en", "de", "fr"], self.rules)
        de_flags = [f for f in flags if f["code"] == "APPLE_MISSING_LANGUAGE_DE"]
        fr_flags = [f for f in flags if f["code"] == "APPLE_MISSING_LANGUAGE_FR"]
        self.assertEqual(len(de_flags), 1)
        self.assertEqual(len(fr_flags), 1)
        self.assertIn("US", de_flags[0]["detail"])
        self.assertIn("DE", de_flags[0]["detail"])

    # Prompt 0 Regression #10
    def test_same_brand_title_different_short_descriptions_not_flagged_as_fallback(self) -> None:
        play_rows = [
            {"ok": True, "found": True, "country": "US", "language": "en", "app_name": "PocketPulse", "app_name_chars": 11, "short_description": "Track bills and save weekly.", "rating_count": "100"},
            {"ok": True, "found": True, "country": "DE", "language": "de", "app_name": "PocketPulse", "app_name_chars": 11, "short_description": "Verwalte Rechnungen und spare jede Woche.", "rating_count": "100"},
            {"ok": True, "found": True, "country": "FR", "language": "fr", "app_name": "PocketPulse", "app_name_chars": 11, "short_description": "Suivez vos factures chaque semaine.", "rating_count": "100"},
        ]
        flags = collect_stores.build_store_flags([], play_rows, ["en", "de", "fr"], self.rules)
        fallback_flags = [f for f in flags if f["code"] == "PLAY_SHORT_DESC_FALLBACK_TO_EN"]
        self.assertEqual(fallback_flags, [])

    # Prompt 0 Regression #11 (Store collector)
    def test_total_network_failure_returns_unknown_and_exit_3(self) -> None:
        with mock.patch.object(collect_stores, "http_get_text", return_value=(False, None, "", "DNS error")):
            payload, code = collect_stores.collect_stores_evidence(
                android_id="com.example.app",
                ios_id="123456789",
                countries=["US"],
                languages=["en"],
                rules=self.rules,
            )
        self.assertEqual(code, 3)
        self.assertEqual(payload["evidence_status"], "UNKNOWN")

    def test_apple_and_play_fixture_parsers_and_cross_surface(self) -> None:
        apple_html = (FIXTURES / "apple_product_page.html").read_text(encoding="utf-8")
        a_parsed = collect_stores.parse_apple_product_page(apple_html)
        self.assertEqual(a_parsed["subtitle"], "Smart Weekly Budget Tracker")
        self.assertEqual(len(a_parsed["in_app_purchases"]), 2)
        self.assertIn("Data Linked to You", a_parsed["privacy_labels"])
        self.assertEqual(a_parsed["developer_website"], "https://syntheticapp.example")

        play_html = (FIXTURES / "play_product_page.html").read_text(encoding="utf-8")
        p_parsed = collect_stores.parse_play_product_page(play_html, "US", "en", "https://play.google.com/store/apps/details?id=com.syn")
        self.assertEqual(p_parsed["app_name"], "SyntheticApp")
        self.assertEqual(p_parsed["installs_band"], "50K+")
        self.assertTrue(p_parsed["contains_ads"])
        self.assertTrue(p_parsed["has_iap_label"])
        self.assertEqual(p_parsed["support_email"], "support@syntheticapp.example")
        self.assertEqual(p_parsed["last_updated"], "Dec 10, 2026")

        ds_html = (FIXTURES / "play_datasafety.html").read_text(encoding="utf-8")
        ds = collect_stores.parse_play_datasafety(ds_html)
        self.assertTrue(ds["no_data_shared"])
        self.assertTrue(ds["data_encrypted_in_transit"])

        table, c_flags = collect_stores.build_cross_surface_table(
            {"organization_name": "SyntheticApp", "legal_name": "Different Legal Co", "website": "https://syntheticapp.example"},
            [{"found": True, "track_name": "SyntheticApp", "seller_name": "Synthetic Labs", "developer_website": "https://syntheticapp.example", "languages_iso2a": ["EN"]}],
            [p_parsed],
        )
        self.assertGreaterEqual(len(table), 8)
        self.assertIn("CROSS_SURFACE_MISMATCH_DEVELOPER_OR_LEGAL_NAME", [f["code"] for f in c_flags])

    def test_stale_release_is_recommendation_not_policy_fail(self) -> None:
        apple_rows = [{
            "ok": True, "found": True, "country": "US", "track_name": "MyApp Budget Tool",
            "track_name_chars": 17, "user_rating_count": 50, "languages_iso2a": ["EN"],
            "iphone_screenshot_count": 5, "days_since_last_update": 120,
        }]
        flags = collect_stores.build_store_flags(apple_rows, [], ["en"], self.rules)
        stale = [f for f in flags if "STALE_RELEASE" in f["code"]]
        self.assertEqual(len(stale), 1)
        self.assertEqual(stale[0]["severity"], "RECOMMENDATION")


if __name__ == "__main__":
    unittest.main()
