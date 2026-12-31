#!/usr/bin/env python3
"""Mobile codebase Technical ASO, Localization, Deep-Link & Privacy auditor (Python 3.10+ stdlib).

Scans a Flutter, Android, or iOS repository for ASO and store-compliance gaps that
public store scraping alone cannot see:
- Non-ARB custom localization files (e.g. `app_strings_nl.dart`, `.lproj`, `res/values-*`)
  alongside `.arb` files so custom runtime string tables are never misreported as absent.
- iOS `CFBundleLocalizations` parity vs detected app languages (`ios/Runner/Info.plist`).
- Deep-link parity: Android `android:autoVerify="true"` vs iOS `com.apple.developer.associated-domains` (`applinks:`).
- Shipped privacy/analytics/auth/monetization SDKs (`pubspec.yaml`, manifests, plists),
  including Meta/Facebook SDK Android auto-logging flags (`AutoLogAppEventsEnabled`,
  `AdvertiserIDCollectionEnabled`), iOS `PrivacyInfo.xcprivacy`, and `NSLocationAlways*`.
- Android release shrinking (`isMinifyEnabled` / `isShrinkResources`) for AAB size & CVR.
- In-app analytics event calls, `in_app_review` / StoreKit / Play Core review presence,
  IAP SKU catalogs, and `fastlane/metadata/` store-release readiness.

Pure Python 3.10+ standard library only. Never logs secrets or file contents beyond metadata.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

SDK_PATTERNS: dict[str, list[str]] = {
    "firebase_core": ["firebase_core"],
    "firebase_analytics": ["firebase_analytics"],
    "firebase_crashlytics": ["firebase_crashlytics"],
    "firebase_auth": ["firebase_auth"],
    "firebase_messaging": ["firebase_messaging"],
    "firebase_remote_config": ["firebase_remote_config"],
    "didit_sdk": ["didit_sdk", "didit"],
    "in_app_purchase": ["in_app_purchase", "purchases_flutter"],
    "in_app_review": ["in_app_review"],
    "signalr": ["signalr_netcore", "signalr_core"],
    "facebook_sdk": ["flutter_facebook_auth", "facebook_app_events"],
    "google_sign_in": ["google_sign_in"],
    "sign_in_with_apple": ["sign_in_with_apple"],
    "geolocator": ["geolocator", "location"],
    "google_maps": ["google_maps_flutter"],
    "smart_auth": ["smart_auth"],
}

LOCALE_FILE_RE = re.compile(
    r"(?:^|[/_-])(?:strings|app_strings|messages|l10n|i18n|translations)[_-]([a-z]{2})(?:[_-][A-Za-z]{2})?\.(?:dart|json|yaml|arb)$",
    re.IGNORECASE,
)


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _detect_framework(repo: Path) -> str:
    if (repo / "pubspec.yaml").is_file():
        return "Flutter (iOS + Android)"
    has_android = (repo / "android").is_dir() or (repo / "app" / "build.gradle").is_file() or (repo / "app" / "build.gradle.kts").is_file()
    has_ios = (repo / "ios").is_dir() or any(repo.glob("*.xcodeproj"))
    if has_android and has_ios:
        return "Native / Cross-Platform (iOS + Android)"
    if has_android:
        return "Android"
    if has_ios:
        return "iOS"
    return "UNKNOWN"


def _detect_pubspec_sdks(pubspec_text: str) -> list[str]:
    detected: list[str] = []
    for canonical, needles in SDK_PATTERNS.items():
        for needle in needles:
            if re.search(rf"(?m)^\s*{re.escape(needle)}\s*:", pubspec_text):
                detected.append(canonical)
                break
    return detected


def _scan_localizations(repo: Path) -> dict[str, Any]:
    arb_files: list[str] = []
    custom_locale_files: list[str] = []
    detected_codes: set[str] = set()

    lib_dir = repo / "lib"
    if lib_dir.is_dir():
        for p in sorted(lib_dir.rglob("*")):
            if not p.is_file():
                continue
            rel = str(p.relative_to(repo))
            if p.suffix == ".arb":
                arb_files.append(rel)
                m = re.search(r"_([a-z]{2})(?:_[A-Z]{2})?\.arb$", p.name)
                if m:
                    detected_codes.add(m.group(1).lower())
            elif p.suffix in {".dart", ".json", ".yaml"}:
                m = LOCALE_FILE_RE.search(rel)
                if m:
                    custom_locale_files.append(rel)
                    detected_codes.add(m.group(1).lower())

    android_values_locales: list[str] = []
    for res_dir in (repo / "android" / "app" / "src" / "main" / "res", repo / "app" / "src" / "main" / "res"):
        if res_dir.is_dir():
            for d in sorted(res_dir.glob("values-*")):
                if d.is_dir():
                    code = d.name.removeprefix("values-")
                    if re.fullmatch(r"[a-z]{2}(?:-r[A-Z]{2})?", code):
                        android_values_locales.append(code)
                        detected_codes.add(code.split("-")[0].lower())

    ios_lproj_locales: list[str] = []
    ios_runner = repo / "ios" / "Runner"
    if ios_runner.is_dir():
        for d in sorted(ios_runner.glob("*.lproj")):
            if d.is_dir() and d.name != "Base.lproj":
                code = d.name.removesuffix(".lproj")
                ios_lproj_locales.append(code)
                detected_codes.add(code.split("-")[0].lower())

    return {
        "arb_files": arb_files,
        "custom_locale_files": custom_locale_files,
        "android_values_locales": android_values_locales,
        "ios_lproj_locales": ios_lproj_locales,
        "detected_language_codes": sorted(detected_codes),
    }


def _scan_ios(repo: Path) -> dict[str, Any]:
    runner_dir = repo / "ios" / "Runner"
    info_plist = runner_dir / "Info.plist"
    entitlements = runner_dir / "Runner.entitlements"
    privacy_manifest = runner_dir / "PrivacyInfo.xcprivacy"

    plist_text = _read_text(info_plist)
    ent_text = _read_text(entitlements)

    has_cfbundle_localizations = "<key>CFBundleLocalizations</key>" in plist_text
    cfbundle_locales: list[str] = []
    m_loc = re.search(
        r"<key>CFBundleLocalizations</key>\s*<array>(.*?)</array>",
        plist_text,
        flags=re.DOTALL,
    )
    if m_loc:
        cfbundle_locales = re.findall(r"<string>([^<]+)</string>", m_loc.group(1))

    has_associated_domains = "<key>com.apple.developer.associated-domains</key>" in ent_text
    associated_domains: list[str] = []
    m_dom = re.search(
        r"<key>com\.apple\.developer\.associated-domains</key>\s*<array>(.*?)</array>",
        ent_text,
        flags=re.DOTALL,
    )
    if m_dom:
        associated_domains = re.findall(r"<string>([^<]+)</string>", m_dom.group(1))

    return {
        "info_plist_present": info_plist.is_file(),
        "has_CFBundleLocalizations": has_cfbundle_localizations,
        "CFBundleLocalizations": cfbundle_locales,
        "has_privacy_manifest_xcprivacy": privacy_manifest.is_file(),
        "has_associated_domains": has_associated_domains,
        "associated_domains": associated_domains,
        "requests_always_location": "NSLocationAlwaysUsageDescription" in plist_text or "NSLocationAlwaysAndWhenInUseUsageDescription" in plist_text,
        "facebook_auto_log_disabled": bool(re.search(r"<key>FacebookAutoLogAppEventsEnabled</key>\s*<false\s*/>", plist_text)),
        "facebook_advertiser_id_disabled": bool(re.search(r"<key>FacebookAdvertiserIDCollectionEnabled</key>\s*<false\s*/>", plist_text)),
    }


def _scan_android(repo: Path) -> dict[str, Any]:
    manifest = repo / "android" / "app" / "src" / "main" / "AndroidManifest.xml"
    if not manifest.is_file():
        manifest = repo / "app" / "src" / "main" / "AndroidManifest.xml"
    manifest_text = _read_text(manifest)

    gradle_path = next(
        (
            p
            for p in (
                repo / "android" / "app" / "build.gradle.kts",
                repo / "android" / "app" / "build.gradle",
                repo / "app" / "build.gradle.kts",
                repo / "app" / "build.gradle",
            )
            if p.is_file()
        ),
        repo / "android" / "app" / "build.gradle.kts",
    )
    gradle_text = _read_text(gradle_path)

    has_auto_verify = 'android:autoVerify="true"' in manifest_text
    auto_verify_hosts = re.findall(r'android:host="([^"]+)"', manifest_text) if has_auto_verify else []
    has_facebook_manifest = "com.facebook.sdk.ApplicationId" in manifest_text
    fb_autolog_disabled = bool(
        re.search(
            r'com\.facebook\.sdk\.AutoLogAppEventsEnabled[^>]*android:value="false"',
            manifest_text,
            flags=re.DOTALL,
        )
    )
    fb_aaid_disabled = bool(
        re.search(
            r'com\.facebook\.sdk\.AdvertiserIDCollectionEnabled[^>]*android:value="false"',
            manifest_text,
            flags=re.DOTALL,
        )
    )

    has_r8_minify = bool(re.search(r"\b(?:isMinifyEnabled|minifyEnabled)\s*=?\s*true\b", gradle_text))
    has_shrink_resources = bool(re.search(r"\b(?:isShrinkResources|shrinkResources)\s*=?\s*true\b", gradle_text))
    ump_analytics_default_off = bool(
        re.search(
            r'firebase_analytics_collection_enabled[^>]*android:value="false"',
            manifest_text,
            flags=re.DOTALL,
        )
    )
    ump_crashlytics_default_off = bool(
        re.search(
            r'firebase_crashlytics_collection_enabled[^>]*android:value="false"',
            manifest_text,
            flags=re.DOTALL,
        )
    )

    return {
        "manifest_present": manifest.is_file(),
        "has_app_links_auto_verify": has_auto_verify,
        "app_link_hosts": sorted(set(auto_verify_hosts)),
        "has_facebook_sdk_manifest": has_facebook_manifest,
        "facebook_auto_log_disabled": fb_autolog_disabled,
        "facebook_advertiser_id_disabled": fb_aaid_disabled,
        "gradle_present": gradle_path.is_file(),
        "release_r8_minify_enabled": has_r8_minify,
        "release_shrink_resources_enabled": has_shrink_resources,
        "ump_analytics_default_off": ump_analytics_default_off,
        "ump_crashlytics_default_off": ump_crashlytics_default_off,
    }


CORE_PAYMENT_FUNNEL_EVENTS = (
    "paywall_viewed",
    "payment_offerings_fetched",
    "payment_offerings_failed",
    "payment_initiated",
    "payment_subscribed",
    "payment_cancelled",
    "payment_failed",
)

HARDCODED_PROD_ADMOB_RE = re.compile(r"ca-app-pub-(?!3940256099942544)\d{16}/\d{10}")


def _scan_lib_signals(repo: Path) -> dict[str, Any]:
    source_files: list[Path] = []
    for root_dir, pattern in (
        (repo / "lib", "*.dart"),
        (repo / "app" / "src" / "main", "*.kt"),
        (repo / "app" / "src" / "main", "*.java"),
    ):
        if root_dir.is_dir():
            source_files.extend(root_dir.rglob(pattern))

    analytics_calls = 0
    in_app_review_calls = 0
    iap_product_ids: set[str] = set()
    payment_events_found: set[str] = set()
    has_onboarding_completion_event = False
    has_pii_sanitizer = False

    uses_admob = False
    hardcoded_admob_files: set[str] = set()
    uses_admob_banner = False
    has_banner_pause_resume = False
    uses_admob_native = False
    has_native_adchoices = False
    has_native_destroy = False

    for p in source_files:
        text = _read_text(p)
        analytics_calls += len(re.findall(r"\bFirebaseAnalytics\b", text))
        in_app_review_calls += len(re.findall(r"\b(?:InAppReview|ReviewManagerFactory|SKStoreReviewController)\b", text))
        for m in re.finditer(r"storeProductId\s*:\s*['\"]([a-zA-Z0-9_.-]+)['\"]", text):
            iap_product_ids.add(m.group(1))

        for ev in CORE_PAYMENT_FUNNEL_EVENTS:
            if ev in text:
                payment_events_found.add(ev)
        if "onboarding_completed" in text or "onboarding_step_completed" in text:
            has_onboarding_completion_event = True
        if "PII_BLOCKED_PARAM_KEYS" in text or "sanitizeBundle" in text:
            has_pii_sanitizer = True

        if "com.google.android.gms.ads" in text or "google_mobile_ads" in text:
            uses_admob = True
        if HARDCODED_PROD_ADMOB_RE.search(text):
            hardcoded_admob_files.add(p.name)
        if re.search(r"\bAdView\b", text):
            uses_admob_banner = True
            if ".pause()" in text and ".resume()" in text:
                has_banner_pause_resume = True
        if re.search(r"\bNativeAdView\b", text):
            uses_admob_native = True
            if "AdChoicesView" in text:
                has_native_adchoices = True
            if ".destroy()" in text:
                has_native_destroy = True

    return {
        "lib_firebase_analytics_call_count": analytics_calls,
        "lib_in_app_review_call_count": in_app_review_calls,
        "detected_iap_product_ids": sorted(iap_product_ids),
        "payment_funnel_events_found": sorted(payment_events_found),
        "payment_funnel_missing": sorted(set(CORE_PAYMENT_FUNNEL_EVENTS) - payment_events_found),
        "has_onboarding_completion_event": has_onboarding_completion_event,
        "has_pii_sanitizer": has_pii_sanitizer,
        "uses_admob": uses_admob,
        "hardcoded_prod_admob_files": sorted(hardcoded_admob_files),
        "uses_admob_banner": uses_admob_banner,
        "has_banner_pause_resume": has_banner_pause_resume,
        "uses_admob_native": uses_admob_native,
        "has_native_adchoices": has_native_adchoices,
        "has_native_destroy": has_native_destroy,
    }


def audit_mobile_repo(repo_path: Path) -> dict[str, Any]:
    repo = repo_path.resolve()
    pubspec_path = repo / "pubspec.yaml"
    pubspec_text = _read_text(pubspec_path)
    version_match = re.search(r"(?m)^version:\s*([^\s#]+)", pubspec_text)
    app_version = version_match.group(1) if version_match else None

    sdks = _detect_pubspec_sdks(pubspec_text)
    l10n = _scan_localizations(repo)
    ios = _scan_ios(repo)
    android = _scan_android(repo)
    lib_signals = _scan_lib_signals(repo)
    has_fastlane_metadata = (repo / "fastlane" / "metadata").is_dir()

    flags: list[dict[str, str]] = []

    if "firebase_analytics" in sdks and lib_signals["lib_firebase_analytics_call_count"] == 0:
        flags.append({
            "severity": "P1",
            "code": "ANALYTICS_SDK_UNUSED",
            "detail": "firebase_analytics is declared in pubspec.yaml but 0 FirebaseAnalytics references exist in lib/.",
        })

    if "in_app_review" not in sdks and lib_signals["lib_in_app_review_call_count"] == 0:
        flags.append({
            "severity": "P1",
            "code": "IN_APP_REVIEW_ABSENT",
            "detail": "in_app_review package is absent; add neutral delayed post-value review prompt (zero gating).",
        })

    if l10n["detected_language_codes"] and ios["info_plist_present"] and not ios["has_CFBundleLocalizations"]:
        flags.append({
            "severity": "P1",
            "code": "IOS_MISSING_CFBUNDLELOCALIZATIONS",
            "detail": f"Detected in-app locale files ({l10n['detected_language_codes']}) but ios/Runner/Info.plist omits CFBundleLocalizations.",
        })

    if android["has_app_links_auto_verify"] and ios["info_plist_present"] and not ios["has_associated_domains"]:
        flags.append({
            "severity": "P1",
            "code": "IOS_MISSING_UNIVERSAL_LINK_ENTITLEMENT",
            "detail": "AndroidManifest.xml declares autoVerify App Links, but ios/Runner/Runner.entitlements omits com.apple.developer.associated-domains.",
        })

    if ios["info_plist_present"] and not ios["has_privacy_manifest_xcprivacy"]:
        flags.append({
            "severity": "P1",
            "code": "IOS_MISSING_PRIVACY_MANIFEST",
            "detail": "ios/Runner/PrivacyInfo.xcprivacy is missing (required-reason API privacy manifest).",
        })

    if ("facebook_sdk" in sdks or android["has_facebook_sdk_manifest"]) and (
        not android["facebook_auto_log_disabled"] or not android["facebook_advertiser_id_disabled"]
    ):
        flags.append({
            "severity": "P0",
            "code": "ANDROID_META_SDK_AUTOLOG_UNCONFIGURED",
            "detail": "Meta/Facebook SDK is present on Android without disabling AutoLogAppEventsEnabled & AdvertiserIDCollectionEnabled in AndroidManifest.xml (Data Safety risk).",
        })

    if android["gradle_present"] and (not android["release_r8_minify_enabled"] or not android["release_shrink_resources_enabled"]):
        flags.append({
            "severity": "P2",
            "code": "ANDROID_RELEASE_SHRINKING_DISABLED",
            "detail": "build.gradle(.kts) does not enable R8 isMinifyEnabled & isShrinkResources for smaller AAB download size.",
        })

    if ios["requests_always_location"]:
        flags.append({
            "severity": "P1",
            "code": "IOS_BACKGROUND_LOCATION_DECLARED",
            "detail": "Info.plist declares NSLocationAlways* usage descriptions; confirm background location is genuinely needed and disclosed in Privacy Labels.",
        })

    if not has_fastlane_metadata:
        flags.append({
            "severity": "P2",
            "code": "FASTLANE_METADATA_ABSENT",
            "detail": "fastlane/metadata/ directory not found; version-controlling store metadata improves multi-locale ASO velocity.",
        })

    if lib_signals["hardcoded_prod_admob_files"]:
        flags.append({
            "severity": "P0",
            "code": "ADMOB_HARDCODED_PROD_ID",
            "detail": f"Production AdMob unit IDs hardcoded in source ({lib_signals['hardcoded_prod_admob_files']}); move to BuildConfig/secrets.",
        })

    if lib_signals["uses_admob_banner"] and not lib_signals["has_banner_pause_resume"]:
        flags.append({
            "severity": "P1",
            "code": "ADMOB_BANNER_MISSING_PAUSE_RESUME",
            "detail": "AdMob AdView detected without lifecycle pause()/resume() calls (prevents background impression IVT).",
        })

    if lib_signals["uses_admob_native"] and (not lib_signals["has_native_adchoices"] or not lib_signals["has_native_destroy"]):
        flags.append({
            "severity": "P1",
            "code": "ADMOB_NATIVE_MISSING_ADCHOICES_OR_DESTROY",
            "detail": "NativeAdView detected without AdChoicesView attribution and/or destroy() teardown.",
        })

    if lib_signals["lib_firebase_analytics_call_count"] > 0 and lib_signals["payment_funnel_events_found"] and lib_signals["payment_funnel_missing"]:
        flags.append({
            "severity": "P2",
            "code": "PAYMENT_FUNNEL_EVENTS_INCOMPLETE",
            "detail": f"Partial payment journey analytics; missing core events: {lib_signals['payment_funnel_missing']}.",
        })

    if lib_signals["uses_admob"] and android["manifest_present"] and not android["ump_analytics_default_off"]:
        flags.append({
            "severity": "P1",
            "code": "UMP_CONSENT_ANALYTICS_DEFAULT_ON",
            "detail": "AdMob app does not set firebase_analytics_collection_enabled=false by default in AndroidManifest.xml for UMP Consent Mode v2.",
        })

    return {
        "collector": "audit_mobile_codebase.py",
        "evidence_status": "CODEBASE_CONFIRMED",
        "collected_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "framework": _detect_framework(repo),
        "app_version": app_version,
        "pubspec_detected_sdks": sdks,
        "localizations": l10n,
        "ios": ios,
        "android": android,
        "lib_signals": lib_signals,
        "has_fastlane_metadata": has_fastlane_metadata,
        "auto_flags": flags,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a mobile app repository for Technical ASO, Localization, Deep-Link & Privacy gaps.")
    parser.add_argument("--repo", required=True, help="Path to mobile app repository root")
    parser.add_argument("--out", required=True, help="Output JSON path (e.g. evidence/codebase_evidence.json)")
    args = parser.parse_args()

    repo = Path(args.repo)
    if not repo.is_dir():
        print(f"[audit_mobile_codebase] ERROR: Repo directory not found: {repo}", file=sys.stderr)
        return 1

    report = audit_mobile_repo(repo)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"[audit_mobile_codebase] OK: {out_path} ({len(report['pubspec_detected_sdks'])} SDKs, {len(report['auto_flags'])} flags)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
