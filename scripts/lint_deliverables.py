#!/usr/bin/env python3
"""Deterministic linter for Organic Growth deliverables (ASO JSON + Plan Markdown).

Enforces live platform limits, Apple keyword hygiene, schema.org gotchas,
no-review-gating compliance, zero leaked secrets/local paths, and rule freshness.
Exits with code 0 on PASS, 1 on FAIL.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

EVIDENCE_TAGS = [
    "VERIFIED_CURRENT",
    "VERIFIED_AT_DATE",
    "CODEBASE_CONFIRMED",
    "FOUNDER_CONFIRMED",
    "HYPOTHESIS",
    "RECOMMENDATION",
    "UNKNOWN",
    "EXPIRED",
]

SECRET_PATTERNS = [
    ("GITHUB_PAT", re.compile(r"\bghp_[A-Za-z0-9]{20,}\b")),
    ("MONID_KEY", re.compile(r"\bmonid_live_[A-Za-z0-9]{12,}\b")),
    ("OPENAI_KEY", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIzaSy[A-Za-z0-9_-]{25,}\b")),
]

LOCAL_PATH_PATTERN = re.compile(r"(file:///|/Users/[A-Za-z0-9._-]+/|C:\\\\Users\\\\)")

GENERIC_STORE_LINK_PATTERN = re.compile(
    r"https?://(?:play\.google\.com/?(?:\s|\)|\]|\"|'|$)|apps\.apple\.com/?(?:\s|\)|\]|\"|'|$))"
)

PLAY_TITLE_SPAM_TOKENS = {"free", "best", "#1", "top 1", "discount", "sale", "promo"}

REVIEW_GATING_PATTERNS = [
    re.compile(r"(ask|prompt|show).{0,60}(enjoy|happy|met|4|5\s*star).{0,80}(in_app_review|store\s*review|play\s*review)", re.IGNORECASE),
    re.compile(r"if\s+rating\s*(>=|>|==)\s*[45].{0,80}(in_app_review|app\s*store\s*review|google\s*play\s*review)", re.IGNORECASE),
]


def tokenize_words(text: str) -> set[str]:
    return {w.lower() for w in re.findall(r"[A-Za-z0-9À-ÿ]+", text) if len(w) >= 2}


def check_rule_freshness(rules: dict[str, Any], warnings: list[str]) -> None:
    window = int(rules.get("freshness_window_days", 90))
    today = dt.date.today()
    for section_name, section in rules.items():
        if isinstance(section, dict) and "last_verified_date" in section:
            try:
                verified = dt.date.fromisoformat(section["last_verified_date"])
                age = (today - verified).days
                if age > window:
                    warnings.append(
                        f"RULE_STALE: '{section_name}' was last verified {age} days ago "
                        f"({section['last_verified_date']} > {window}-day window). Re-verify before publishing."
                    )
            except ValueError:
                warnings.append(f"RULE_DATE_INVALID: '{section_name}' has invalid date {section['last_verified_date']}.")


def lint_aso_json(aso: dict[str, Any], rules: dict[str, Any], errors: list[str], warnings: list[str]) -> None:
    apple_limits = rules["apple_app_store"]["limits"]
    play_limits = rules["google_play"]["limits"]
    forbidden_apple_tokens = {t.lower() for t in rules["apple_app_store"]["keyword_rules"]["forbidden_generic_tokens"]}
    raw_competitors = [str(c).strip().lower() for c in (aso.get("competitor_names") or []) if str(c).strip()]
    single_word_competitors = {c for c in raw_competitors if len(tokenize_words(c)) == 1}
    multi_word_competitors = [c for c in raw_competitors if len(tokenize_words(c)) > 1]

    locales = aso.get("locales") or {}
    if not locales:
        warnings.append("ASO_EMPTY: No 'locales' entries found in ASO draft JSON.")

    for locale, stores in locales.items():
        apple = (stores or {}).get("apple") or {}
        if apple:
            for field, rule_key in [
                ("name", "name_max_chars"),
                ("subtitle", "subtitle_max_chars"),
                ("keywords", "keywords_max_chars"),
                ("promotional_text", "promotional_text_max_chars"),
                ("description", "description_max_chars"),
            ]:
                val = apple.get(field)
                if val is not None:
                    max_len = int(apple_limits[rule_key])
                    if len(val) > max_len:
                        errors.append(f"[{locale}] APPLE_{field.upper()}_OVERFLOW: {len(val)}/{max_len} chars.")

            # Check duplicate words between Apple Name and Subtitle themselves
            name_words = tokenize_words(apple.get("name") or "")
            sub_words = tokenize_words(apple.get("subtitle") or "")
            overlap = sorted(name_words & sub_words)
            if overlap:
                errors.append(
                    f"[{locale}] APPLE_NAME_SUBTITLE_DUPLICATE: Words repeated across Name & Subtitle: {overlap}."
                )

            kw = apple.get("keywords") or ""
            if kw:
                kw_bytes = len(kw.encode("utf-8"))
                max_kw = int(apple_limits["keywords_max_chars"])
                if kw_bytes > max_kw:
                    errors.append(f"[{locale}] APPLE_KEYWORDS_UTF8_BYTES_OVERFLOW: {kw_bytes}/{max_kw} UTF-8 bytes.")
                if ", " in kw or " ," in kw:
                    errors.append(f"[{locale}] APPLE_KEYWORDS_SPACES: Remove spaces around commas in Apple keywords field.")
                kw_tokens = [tok.strip().lower() for tok in kw.split(",") if tok.strip()]
                seen: set[str] = set()
                title_sub_words = tokenize_words(f"{apple.get('name', '')} {apple.get('subtitle', '')}")
                for tok in kw_tokens:
                    if tok in seen:
                        errors.append(f"[{locale}] APPLE_KEYWORD_DUPLICATE: '{tok}' repeated in keywords.")
                    seen.add(tok)
                    if tok in forbidden_apple_tokens:
                        errors.append(f"[{locale}] APPLE_KEYWORD_FORBIDDEN_TOKEN: Remove generic/reserved token '{tok}'.")
                    if tok in single_word_competitors or any(
                        comp == tok or comp.replace(" ", "") == tok.replace(" ", "")
                        for comp in multi_word_competitors
                    ):
                        errors.append(
                            f"[{locale}] APPLE_KEYWORD_COMPETITOR_TRADEMARK: '{tok}' matches competitor list."
                        )
                    for subword in tokenize_words(tok):
                        if subword in title_sub_words:
                            errors.append(
                                f"[{locale}] APPLE_KEYWORD_DUP_TITLE_SUBTITLE: '{subword}' already exists in Apple Name/Subtitle."
                            )
                        if subword in single_word_competitors:
                            errors.append(
                                f"[{locale}] APPLE_KEYWORD_COMPETITOR_TRADEMARK: '{subword}' matches competitor list."
                            )

        play = (stores or {}).get("google_play") or {}
        if play:
            for field, rule_key in [
                ("title", "title_max_chars"),
                ("short_description", "short_description_max_chars"),
                ("full_description", "full_description_max_chars"),
            ]:
                val = play.get(field)
                if val is not None:
                    max_len = int(play_limits[rule_key])
                    if len(val) > max_len:
                        errors.append(f"[{locale}] PLAY_{field.upper()}_OVERFLOW: {len(val)}/{max_len} chars.")

            p_title = play.get("title") or ""
            lower_title = p_title.lower()
            for spam in PLAY_TITLE_SPAM_TOKENS:
                if re.search(rf"\b{re.escape(spam)}\b", lower_title):
                    errors.append(f"[{locale}] PLAY_TITLE_PROMO_SPAM: Avoid '{spam}' in Google Play title.")

    for idx, snippet in enumerate(aso.get("json_ld_snippets") or []):
        if not isinstance(snippet, dict):
            continue
        stype = str(snippet.get("@type") or "")
        if stype == "FAQPage":
            errors.append(f"[json_ld[{idx}]] DEPRECATED_FAQPAGE: Google deprecated FAQPage rich results (May 2026).")
        if stype in {"MobileApplication", "SoftwareApplication"} and "availableLanguage" in snippet:
            errors.append(
                f"[json_ld[{idx}]] SCHEMA_INVALID_PROPERTY: Use 'inLanguage' instead of 'availableLanguage' on {stype}."
            )

    for idx, page in enumerate(aso.get("web_pages") or []):
        if not isinstance(page, dict):
            continue
        url = page.get("url") or f"web_pages[{idx}]"
        title = page.get("title") or ""
        desc = page.get("meta_description") or ""
        if title and len(title) > 60:
            errors.append(f"[{url}] WEB_TITLE_OVERFLOW: {len(title)}/60 chars.")
        if desc and len(desc) > 160:
            errors.append(f"[{url}] WEB_META_DESC_OVERFLOW: {len(desc)}/160 chars.")


def lint_plan_markdown(plan_text: str, errors: list[str], warnings: list[str]) -> None:
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(plan_text):
            errors.append(f"SECRET_LEAK_{label}: Possible API key/token detected in plan Markdown!")

    if LOCAL_PATH_PATTERN.search(plan_text):
        errors.append("LOCAL_PATH_LEAK: Found machine-local file path (file:/// or /Users/...) in stakeholder plan.")

    for match in GENERIC_STORE_LINK_PATTERN.finditer(plan_text):
        # Allow mentioning them inside an audit finding explaining they are broken, warn instead of hard-fail unless uncontextualized
        ctx = plan_text[max(0, match.start() - 60) : min(len(plan_text), match.end() + 60)].lower()
        if not any(word in ctx for word in ("broken", "generic", "instead of", "fix", "discrepancy", "lv-", "wrong")):
            errors.append(f"GENERIC_STORE_URL: Store link lacks app ID near: '{match.group(0).strip()}'")

    for pat in REVIEW_GATING_PATTERNS:
        match = pat.search(plan_text)
        if match:
            ctx = plan_text[max(0, match.start() - 40) : min(len(plan_text), match.end() + 40)].lower()
            if not any(word in ctx for word in ("never", "forbid", "do not", "don't", "prohibit", "avoid")):
                errors.append(f"POLICY_REVIEW_GATING: Possible pre-prompt review gating detected: '{match.group(0)}'")

    if re.search(r'"@type"\s*:\s*"MobileApplication"[^}]*"availableLanguage"', plan_text, flags=re.DOTALL):
        errors.append("SCHEMA_INVALID_PROPERTY: Found 'availableLanguage' inside MobileApplication JSON-LD; use 'inLanguage'.")

    if not any(tag in plan_text for tag in EVIDENCE_TAGS):
        warnings.append("NO_EVIDENCE_TAGS: Plan does not appear to use any of the 8 mandatory evidence status tags.")

    if not re.search(r"kill\s+criteria|stop\s*/\s*pivot|day-60", plan_text, flags=re.IGNORECASE):
        warnings.append("MISSING_KILL_CRITERIA: No Day-60 kill/pivot criteria section detected.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic linter for Organic Growth deliverables.")
    parser.add_argument("--rules", default="", help="Path to platform_rules.json (defaults next to script)")
    parser.add_argument("--aso-json", default="", help="Optional path to ASO draft JSON")
    parser.add_argument("--plan", default="", help="Optional path to MASTER_GROWTH_PLAN.md")
    args = parser.parse_args()

    if not args.aso_json and not args.plan:
        print("Error: Provide at least one of --aso-json or --plan.", file=sys.stderr)
        return 2

    rules_path = Path(args.rules) if args.rules else (Path(__file__).resolve().parent.parent / "references" / "platform_rules.json")
    rules = json.loads(rules_path.read_text(encoding="utf-8"))

    errors: list[str] = []
    warnings: list[str] = []

    check_rule_freshness(rules, warnings)

    if args.aso_json:
        aso_data = json.loads(Path(args.aso_json).read_text(encoding="utf-8"))
        lint_aso_json(aso_data, rules, errors, warnings)

    if args.plan:
        plan_text = Path(args.plan).read_text(encoding="utf-8")
        lint_plan_markdown(plan_text, errors, warnings)

    verdict = "PASS" if not errors else "FAIL"
    print(f"=== ORGANIC GROWTH LINTER: {verdict} ({len(errors)} errors, {len(warnings)} warnings) ===")
    for e in errors:
        print(f"  [FAIL] {e}")
    for w in warnings:
        print(f"  [WARN] {w}")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
