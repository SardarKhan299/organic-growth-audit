"""Unit tests for references/platform_rules.json and scripts/rules.py (Prompt 1)."""

from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import rules as rules_mod  # noqa: E402


class TestPlatformRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rules = rules_mod.load_rules()

    def test_apple_keyword_unit_is_characters(self) -> None:
        self.assertEqual(self.rules.limit("apple", "keywords"), 100)
        self.assertEqual(self.rules.limit_unit("apple", "keywords"), "characters")

    def test_storefront_localizations_accuracy(self) -> None:
        us = self.rules.storefront_locales("US")
        self.assertIsNotNone(us)
        self.assertEqual(len(us["additional"]), 9)

        es = self.rules.storefront_locales("ES")
        self.assertIsNotNone(es)
        self.assertIn("ca", es["additional"])

        ca = self.rules.storefront_locales("CA")
        self.assertIsNotNone(ca)
        self.assertEqual(ca["additional"], ["fr-CA"])

    def test_screenshot_caption_ocr_is_hypothesis(self) -> None:
        hyps = self.rules.data.get("hypotheses") or {}
        self.assertIn("apple_screenshot_caption_ocr_ranking", hyps)
        self.assertEqual(hyps["apple_screenshot_caption_ocr_ranking"]["evidence_status"], "HYPOTHESIS")

    def test_every_rule_has_required_provenance_fields(self) -> None:
        def walk(obj: object, path: str) -> None:
            if isinstance(obj, dict):
                if "value" in obj:
                    for key in ("source_url", "verified_at", "evidence_status"):
                        self.assertIn(key, obj, f"Rule at {path} missing {key}")
                        self.assertTrue(str(obj[key]).strip(), f"Rule at {path} has empty {key}")
                else:
                    for k, v in obj.items():
                        walk(v, f"{path}.{k}")

        for top_key in ("apple_app_store", "google_play", "technical_seo", "geo_aeo_ai_crawlers", "recommendations", "hypotheses"):
            walk(self.rules.data[top_key], top_key)

    def test_stale_sections_detection(self) -> None:
        fresh_ref = dt.date(2026, 12, 22)
        self.assertEqual(self.rules.stale_sections(fresh_ref), [])
        stale_ref = dt.date(2027, 6, 1)
        self.assertGreater(len(self.rules.stale_sections(stale_ref)), 0)


if __name__ == "__main__":
    unittest.main()
