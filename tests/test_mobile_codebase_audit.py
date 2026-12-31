"""Unit tests for scripts/audit_mobile_codebase.py and v2.1.0 ASO linter/rules upgrades."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import audit_mobile_codebase as auditor  # noqa: E402
import lint_deliverables as linter  # noqa: E402
from rules import load_rules  # noqa: E402


class TestMobileCodebaseAuditAndAsoV21(unittest.TestCase):
    def test_detects_custom_non_arb_locale_meta_autolog_privacy_manifest_and_applinks_gaps(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "pubspec.yaml").write_text(
                "name: sample_app\nversion: 1.2.0+5\ndependencies:\n"
                "  firebase_analytics: ^11.0.0\n  flutter_facebook_auth: ^7.0.0\n  in_app_purchase: ^3.0.0\n",
                encoding="utf-8",
            )
            (repo / "lib" / "core" / "constants").mkdir(parents=True)
            (repo / "lib" / "core" / "constants" / "app_strings_nl.dart").write_text(
                "const Map<String, String> nl = {'hello': 'Hallo'};\n",
                encoding="utf-8",
            )
            (repo / "lib" / "passes.dart").write_text(
                "const p = Pass(storeProductId: 'sample_day_pass');\n",
                encoding="utf-8",
            )
            (repo / "ios" / "Runner").mkdir(parents=True)
            (repo / "ios" / "Runner" / "Info.plist").write_text(
                "<plist><dict><key>NSLocationAlwaysUsageDescription</key><string>bg</string></dict></plist>",
                encoding="utf-8",
            )
            (repo / "ios" / "Runner" / "Runner.entitlements").write_text(
                "<plist><dict><key>aps-environment</key><string>development</string></dict></plist>",
                encoding="utf-8",
            )
            (repo / "android" / "app" / "src" / "main").mkdir(parents=True)
            (repo / "android" / "app" / "src" / "main" / "AndroidManifest.xml").write_text(
                '<manifest><application><activity><intent-filter android:autoVerify="true">'
                '<data android:scheme="https" android:host="example.app" />'
                '</intent-filter></activity>'
                '<meta-data android:name="com.facebook.sdk.ApplicationId" android:value="123" />'
                '</application></manifest>',
                encoding="utf-8",
            )
            (repo / "android" / "app" / "build.gradle.kts").write_text(
                "android { buildTypes { release { signingConfig = signingConfigs.getByName(\"release\") } } }\n",
                encoding="utf-8",
            )

            result = auditor.audit_mobile_repo(repo)
            flag_codes = {f["code"] for f in result["auto_flags"]}

            self.assertEqual(result["localizations"]["detected_language_codes"], ["nl"])
            self.assertIn("sample_day_pass", result["lib_signals"]["detected_iap_product_ids"])
            self.assertIn("ANALYTICS_SDK_UNUSED", flag_codes)
            self.assertIn("IN_APP_REVIEW_ABSENT", flag_codes)
            self.assertIn("IOS_MISSING_CFBUNDLELOCALIZATIONS", flag_codes)
            self.assertIn("IOS_MISSING_UNIVERSAL_LINK_ENTITLEMENT", flag_codes)
            self.assertIn("IOS_MISSING_PRIVACY_MANIFEST", flag_codes)
            self.assertIn("ANDROID_META_SDK_AUTOLOG_UNCONFIGURED", flag_codes)
            self.assertIn("ANDROID_RELEASE_SHRINKING_DISABLED", flag_codes)
            self.assertIn("IOS_BACKGROUND_LOCATION_DECLARED", flag_codes)

    def test_linter_warns_on_thin_play_description_and_validates_events_liveops(self) -> None:
        rules = load_rules()
        aso = {
            "locales": {
                "en-US": {
                    "apple": {
                        "name": "Example: Meet People",
                        "subtitle": "Local cafe meetups",
                        "keywords": "friends,travel,coffee",
                        "in_app_events": [
                            {"name": "This Event Name Is Way Too Long For Apple", "short_description": "Short ok"}
                        ],
                    },
                    "google_play": {
                        "title": "Example: Meet People",
                        "short_description": "Meet locals at real cafes.",
                        "full_description": "Too short for Play NLP.",
                        "promotional_content": [
                            {"headline": "A" * 85, "description": "Valid description"}
                        ],
                    },
                }
            }
        }
        errors: list[str] = []
        warnings: list[str] = []
        linter.lint_aso_json(aso, rules, errors, warnings)

        self.assertTrue(any("PLAY_FULL_DESC_THIN" in w for w in warnings))
        self.assertTrue(any("APPLE_EVENT_NAME_OVERFLOW" in e for e in errors))
        self.assertTrue(any("PLAY_LIVEOPS_HEADLINE_OVERFLOW" in e for e in errors))

    def test_linter_validates_custom_pages_cpp_and_csl(self) -> None:
        rules = load_rules()
        aso = {
            "custom_pages": [
                {
                    "id": "locals-supply",
                    "apple": {
                        "promotional_text": "P" * 175,
                        "keywords": "host, resident,local",
                    },
                    "google_play": {
                        "title": "Best Free Host App!",
                        "short_description": "S" * 85,
                    },
                }
            ]
        }
        errors: list[str] = []
        warnings: list[str] = []
        linter.lint_aso_json(aso, rules, errors, warnings)

        self.assertTrue(any("APPLE_CPP_PROMOTIONAL_TEXT_OVERFLOW" in e for e in errors))
        self.assertTrue(any("APPLE_CPP_KEYWORDS_SPACES" in e for e in errors))
        self.assertTrue(any("PLAY_CSL_TITLE_POLICY_VIOLATION" in e for e in errors))
        self.assertTrue(any("PLAY_CSL_SHORT_DESCRIPTION_OVERFLOW" in e for e in errors))

    def test_client_aso_review_pack_template_includes_v23_guardrails(self) -> None:
        templates_md = (SKILL_ROOT / "references" / "output_templates.md").read_text(encoding="utf-8")
        for required_phrase in [
            "What We Need From You",
            "brand collisions",
            "On-Device Autocomplete Check",
            "English Meaning",
            "Cultural & Municipal Trademark Check",
            "Claims-to-Confirm Verification Table",
            "Multi-City Expansion Sync Checklist",
        ]:
            self.assertIn(required_phrase, templates_md)

    def test_native_android_admob_ump_and_payment_funnel_checks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "app" / "src" / "main" / "java" / "com" / "example").mkdir(parents=True)
            (repo / "app" / "src" / "main" / "AndroidManifest.xml").write_text(
                "<manifest><application></application></manifest>",
                encoding="utf-8",
            )
            (repo / "app" / "build.gradle.kts").write_text(
                "android { buildTypes { release { isMinifyEnabled = true; isShrinkResources = true } } }\n",
                encoding="utf-8",
            )
            (repo / "app" / "src" / "main" / "java" / "com" / "example" / "Ads.kt").write_text(
                "import com.google.android.gms.ads.AdView\n"
                "import com.google.android.gms.ads.nativead.NativeAdView\n"
                "const val PROD_ID = \"ca-app-pub-1234567890123456/1234567890\"\n"
                "fun analytics() { FirebaseAnalytics.getInstance(ctx); val e = \"paywall_viewed\" }\n",
                encoding="utf-8",
            )

            result = auditor.audit_mobile_repo(repo)
            codes = {f["code"] for f in result["auto_flags"]}
            self.assertIn("ADMOB_HARDCODED_PROD_ID", codes)
            self.assertIn("ADMOB_BANNER_MISSING_PAUSE_RESUME", codes)
            self.assertIn("ADMOB_NATIVE_MISSING_ADCHOICES_OR_DESTROY", codes)
            self.assertIn("UMP_CONSENT_ANALYTICS_DEFAULT_ON", codes)
            self.assertIn("PAYMENT_FUNNEL_EVENTS_INCOMPLETE", codes)

    def test_web_cro_geo_and_app_ads_txt_checks(self) -> None:
        import collect_web as web

        rules = load_rules()
        raw_html = (
            "<html><head><title>Offline App</title>"
            "<meta name='description' content='Direct answer lead paragraph.'/>"
            "<link rel='canonical' href='https://example.com/'/>"
            "<meta property='og:title' content='Offline App'/>"
            "<script type='application/ld+json'>{\"@type\":\"Organization\"}</script></head>"
            "<body><h1>Offline App</h1><p>Direct answer lead paragraph.</p>"
            "<a href='/features'>Features</a>"
            "<a href='https://play.google.com/store/apps/details?id=com.example.app'>Get App</a>"
            + (" word" * 220)
            + "</body></html>"
        )
        homepage = web.inspect_html_body(
            {
                "ok": True,
                "status_code": 200,
                "requested_url": "https://example.com/",
                "final_url": "https://example.com/",
                "redirect_hops": 0,
                "content_type": "text/html",
                "headers": {"cache-control": "public"},
                "body": raw_html,
                "byte_length": len(raw_html),
                "error": None,
            },
            expected_android_id="com.example.app",
            expected_ios_id="",
        )
        cro_geo = web.inspect_landing_cro_and_geo(raw_html, homepage, {})
        flags = web.build_auto_flags(
            "https://example.com",
            homepage,
            {},
            {"ok": True, "is_html_shell": False, "status_code": 200},
            {"ok": True, "is_html_shell": False, "status_code": 200},
            {"ok": True, "is_html_shell": False, "status_code": 200},
            {"ok": False},
            {"ok": False},
            {"ok": True, "status_code": 404},
            [],
            rules,
            expected_android_id="com.example.app",
            app_ads={"ok": True, "status_code": 200, "is_html_shell": False, "valid_ad_entries": 0},
            landing_cro_geo=cro_geo,
        )
        codes = {f["code"] for f in flags}
        self.assertIn("APP_ADS_TXT_INVALID", codes)
        self.assertIn("MISSING_DESKTOP_QR_BRIDGE", codes)
        self.assertIn("NO_STRUCTURED_QA_OR_TABLE", codes)


if __name__ == "__main__":
    unittest.main()
