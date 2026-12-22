"""Unit & Prompt-0 regression tests for scripts/lint_deliverables.py (Prompts 0, 2, 8)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import lint_deliverables as linter  # noqa: E402
from rules import load_rules  # noqa: E402


class TestDeliverablesLinter(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rules = load_rules()

    def _lint_aso(self, data: dict) -> tuple[list[str], list[str]]:
        errors: list[str] = []
        warnings: list[str] = []
        linter.lint_aso_json(data, self.rules, errors, warnings)
        return errors, warnings

    def _lint_plan(self, text: str, require_v41: bool = False) -> tuple[list[str], list[str]]:
        errors: list[str] = []
        warnings: list[str] = []
        linter.lint_plan_markdown(text, self.rules, errors, warnings, require_v41_sections=require_v41)
        return errors, warnings

    # Prompt 0 Regression #1
    def test_play_title_number_one_fails(self) -> None:
        errors, _ = self._lint_aso({
            "locales": {"en-US": {"google_play": {"title": "#1 Budget Planner"}}}
        })
        self.assertTrue(any("PLAY_TITLE_POLICY_VIOLATION" in e for e in errors), errors)

    # Prompt 0 Regression #2
    def test_play_title_top_fails(self) -> None:
        errors, _ = self._lint_aso({
            "locales": {"en-US": {"google_play": {"title": "Top Budget Planner"}}}
        })
        self.assertTrue(any("PLAY_TITLE_POLICY_VIOLATION" in e for e in errors), errors)

    # Prompt 2 extra test: "No Ads Budget"
    def test_play_title_no_ads_fails(self) -> None:
        errors, _ = self._lint_aso({
            "locales": {"en-US": {"google_play": {"title": "No Ads Budget"}}}
        })
        self.assertTrue(any("PLAY_TITLE_POLICY_VIOLATION" in e for e in errors), errors)

    # Prompt 0 Regression #3 (Japanese CJK)
    def test_ja_jp_apple_repeated_name_words_fails(self) -> None:
        errors, _ = self._lint_aso({
            "locales": {
                "ja-JP": {
                    "apple": {
                        "name": "家計簿 節約",
                        "subtitle": "支出 管理",
                        "keywords": "家計簿,節約,貯金",
                    }
                }
            }
        })
        self.assertTrue(any("APPLE_KEYWORD_REPEATS_METADATA" in e for e in errors), errors)

    # Prompt 0 Regression #4 (Arabic)
    def test_ar_sa_apple_repeated_name_words_fails(self) -> None:
        errors, _ = self._lint_aso({
            "locales": {
                "ar-SA": {
                    "apple": {
                        "name": "ميزانية ذكية",
                        "subtitle": "تتبع المصاريف",
                        "keywords": "ميزانية,ذكية,ادخار",
                    }
                }
            }
        })
        self.assertTrue(any("APPLE_KEYWORD_REPEATS_METADATA" in e for e in errors), errors)

    # Prompt 0 Regression #5 (Japanese 44 chars / 108 UTF-8 bytes MUST PASS length)
    def test_ja_jp_apple_keywords_counted_in_characters_not_bytes(self) -> None:
        kw = "家計簿,支出,節約,貯金,予算,管理,記録,レシート,固定費,サブスク,口座,資産,投資"
        self.assertEqual(len(kw), 44)
        self.assertGreater(len(kw.encode("utf-8")), 100)
        errors, _ = self._lint_aso({
            "locales": {
                "ja-JP": {
                    "apple": {
                        "name": "お金ノート",
                        "subtitle": "毎日の記録",
                        "keywords": kw,
                    }
                }
            }
        })
        self.assertFalse(any("OVERFLOW" in e for e in errors), errors)

    # Prompt 0 Regression #6 (English guard)
    def test_en_us_apple_repeated_words_fails(self) -> None:
        errors, _ = self._lint_aso({
            "locales": {
                "en-US": {
                    "apple": {
                        "name": "Budget Smart",
                        "subtitle": "Track spending",
                        "keywords": "budget,smart,savings",
                    }
                }
            }
        })
        self.assertTrue(any("APPLE_KEYWORD_REPEATS_METADATA" in e for e in errors), errors)

    # Prompt 2 Turkish diacritic / casefold check
    def test_turkish_repeated_keyword_fails(self) -> None:
        errors, _ = self._lint_aso({
            "locales": {
                "tr-TR": {
                    "apple": {
                        "name": "Bütçe Planlayıcı",
                        "subtitle": "Harcama takibi",
                        "keywords": "bütçe,tasarruf",
                    }
                }
            }
        })
        self.assertTrue(any("APPLE_KEYWORD_REPEATS_METADATA" in e for e in errors), errors)

    def test_faqpage_json_ld_warns_not_fails(self) -> None:
        errors, warnings = self._lint_aso({
            "json_ld_snippets": [{"@context": "https://schema.org", "@type": "FAQPage"}]
        })
        self.assertTrue(any("FAQ" in w for w in warnings), warnings)
        self.assertFalse(any("FAQ" in e for e in errors), errors)

    def test_plan_untagged_growth_number_fails_and_tagged_passes(self) -> None:
        bad_err, _ = self._lint_plan("Plan Date: 2026-12-22\nDownloads grew 40%\n")
        self.assertTrue(any("UNTAGGED_GROWTH_NUMBER" in e for e in bad_err), bad_err)

        good_err, _ = self._lint_plan("Plan Date: 2026-12-22\nDownloads grew 40% (HYPOTHESIS)\n")
        self.assertFalse(any("UNTAGGED_GROWTH_NUMBER" in e for e in good_err), good_err)

    def test_plan_v41_sections_and_kill_criteria_required(self) -> None:
        incomplete = "## 0. Executive Summary\nShort plan without sections 1-11.\n"
        errors, _ = self._lint_plan(incomplete, require_v41=True)
        self.assertTrue(any("MISSING_V41_SECTION" in e for e in errors), errors)
        self.assertTrue(any("KILL_CRITERIA" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
