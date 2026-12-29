#!/usr/bin/env python3
"""Deterministic linter for Organic Growth deliverables (ASO JSON + Plan Markdown).

Reads every limit, blocklist, and rule strictly through scripts/rules.py
(references/platform_rules.json). Supports Unicode NFC character counting,
CJK/Arabic/Thai/Turkish word repetition checks, Play title/developer policy
validation, Markdown evidence-tag enforcement, and exact field counts table.
Exits with code 0 on PASS, 1 on FAIL.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rules import PlatformRules, load_rules  # noqa: E402

EVIDENCE_TAGS = [
    "VERIFIED_CURRENT",
    "VERIFIED_AT_DATE",
    "CODEBASE_CONFIRMED",
    "FOUNDER_CONFIRMED",
    "HYPOTHESIS",
    "RECOMMENDATION",
    "UNKNOWN",
    "EXPIRED",
    "NOT_ASSESSED",
    "ILLUSTRATIVE",
]

EVIDENCE_TAG_RE = re.compile(r"\b(" + "|".join(EVIDENCE_TAGS) + r")\b")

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

REVIEW_GATING_PATTERNS = [
    re.compile(
        r"(ask|prompt|show).{0,60}(enjoy|happy|satisfied|4|5\s*star).{0,80}(in_app_review|store\s*review|play\s*review|skstorereview)",
        re.IGNORECASE,
    ),
    re.compile(
        r"if\s+rating\s*(>=|>|==)\s*[45].{0,80}(in_app_review|app\s*store\s*review|google\s*play\s*review|skstorereview)",
        re.IGNORECASE,
    ),
]

NO_SPACE_SCRIPT_RE = re.compile(
    r"[\u4E00-\u9FFF\u3400-\u4DBF\u3040-\u309F\u30A0-\u30FF\uAC00-\uD7AF\u0E00-\u0E7F]"
)

EMOJI_OR_EMOTICON_RE = re.compile(
    r"[\U0001F300-\U0001FAFF\u2600-\u27BF]|(?::\)|:-\)|;\)|:D|:-D|<3)"
)

REPEATED_SPECIAL_RE = re.compile(r"([!?*#$@~^_=+])\1+")

GROWTH_METRIC_RE = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*%|\b\d+(?:,\d{3})*(?:\.\d+)?\+?\s*"
    r"(?:installs?|downloads?|impressions?|searches?|search\s+volumes?|conversions?|cvr|retention|ratings?|reviews?|revenue|cpi|cpa)\b|"
    r"\b(?:installs?|downloads?|impressions?|search\s+volumes?|conversion|cvr|retention|rating|reviews?|revenue|cpi|cpa)\s*[:=]?\s*\d+(?:\.\d+)?)",
    re.IGNORECASE,
)

UNATTRIBUTED_TESTIMONIAL_RE = re.compile(
    r'["“][^"”]{12,180}["”](?!\s*[-—–]\s*[A-Z0-9])'
)

DATE_ISO_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")

REQUIRED_V41_SECTIONS = [
    (0, re.compile(r"^##\s+0[\.\s—–-]", re.MULTILINE)),
    (1, re.compile(r"^##\s+1[\.\s—–-]", re.MULTILINE)),
    (2, re.compile(r"^##\s+2[\.\s—–-]", re.MULTILINE)),
    (3, re.compile(r"^##\s+3[\.\s—–-]", re.MULTILINE)),
    (4, re.compile(r"^##\s+4[\.\s—–-]", re.MULTILINE)),
    (5, re.compile(r"^##\s+5[\.\s—–-]", re.MULTILINE)),
    (6, re.compile(r"^##\s+6[\.\s—–-]", re.MULTILINE)),
    (7, re.compile(r"^##\s+7[\.\s—–-]", re.MULTILINE)),
    (8, re.compile(r"^##\s+8[\.\s—–-]", re.MULTILINE)),
    (9, re.compile(r"^##\s+9[\.\s—–-]", re.MULTILINE)),
    (10, re.compile(r"^##\s+10[\.\s—–-]", re.MULTILINE)),
    (11, re.compile(r"^##\s+11[\.\s—–-]", re.MULTILINE)),
]


def nfc_len(text: str) -> int:
    return len(unicodedata.normalize("NFC", text))


def norm_case(text: str) -> str:
    return unicodedata.normalize("NFKC", text).casefold()


def tokenize_words(text: str) -> set[str]:
    return {w for w in re.findall(r"\w+", norm_case(text)) if len(w) >= 2}


def has_no_space_script(text: str) -> bool:
    return bool(NO_SPACE_SCRIPT_RE.search(text))


def match_blocked_term(text: str, term: str) -> bool:
    norm_text = norm_case(text)
    norm_term = norm_case(term).strip()
    if not norm_term:
        return False
    # Use lookarounds so symbol terms like "#1" work cleanly alongside word terms like "top" / "no ads"
    escaped = re.escape(norm_term)
    pattern = rf"(?<![\w#]){escaped}(?!\w)"
    return bool(re.search(pattern, norm_text))


def check_rule_freshness(
    rules: PlatformRules,
    errors: list[str],
    warnings: list[str],
    allow_stale: bool = False,
    today: dt.date | None = None,
) -> None:
    for item in rules.stale_sections(today=today):
        msg = (
            f"RULE_STALE: '{item['section']}' was last verified {item['age_days']} days ago "
            f"({item['last_verified_date']} > {item['window_days']}-day window). Re-verify before publishing."
        )
        if allow_stale:
            warnings.append(msg)
        else:
            errors.append(msg)


def lint_aso_json(
    aso: dict[str, Any],
    rules: PlatformRules,
    errors: list[str],
    warnings: list[str],
) -> list[dict[str, Any]]:
    counts_rows: list[dict[str, Any]] = []
    forbidden_apple_tokens = {norm_case(t) for t in rules.apple_forbidden_tokens()}
    play_blocklist = rules.title_blocklist()
    correct_lang_prop, forbidden_lang_prop = rules.app_language_schema_rule()

    raw_competitors = [norm_case(str(c)).strip() for c in (aso.get("competitor_names") or []) if str(c).strip()]
    single_word_competitors = {c for c in raw_competitors if len(tokenize_words(c)) == 1}
    multi_word_competitors = [c for c in raw_competitors if len(tokenize_words(c)) > 1]

    dev_name = str(aso.get("developer_name") or "").strip()
    if dev_name:
        for term in play_blocklist:
            if match_blocked_term(dev_name, term):
                errors.append(f"[developer_name] PLAY_DEV_NAME_BLOCKED_TERM: '{term}' not allowed in developer name.")
        if EMOJI_OR_EMOTICON_RE.search(dev_name):
            errors.append("[developer_name] PLAY_DEV_NAME_EMOJI: Remove emojis/emoticons from developer name.")
        if REPEATED_SPECIAL_RE.search(dev_name):
            errors.append("[developer_name] PLAY_DEV_NAME_REPEATED_PUNCT: Remove repeated special characters.")

    locales = aso.get("locales") or {}
    if not locales and not aso.get("web_pages"):
        warnings.append("ASO_EMPTY: No 'locales' or 'web_pages' entries found in draft JSON.")

    for locale, stores in locales.items():
        stores = stores or {}
        primary_category = str(stores.get("primary_category") or "")
        apple = stores.get("apple") or {}
        if apple:
            for field in ("name", "subtitle", "keywords", "promotional_text", "description"):
                val = apple.get(field)
                if val is not None:
                    val_str = str(val)
                    max_len = rules.limit("apple", field)
                    clen = nfc_len(val_str)
                    counts_rows.append({"locale": locale, "field": f"apple.{field}", "chars": clen, "limit": max_len})
                    if clen > max_len:
                        errors.append(f"[{locale}] APPLE_{field.upper()}_OVERFLOW: {clen}/{max_len} chars.")

            name_raw = str(apple.get("name") or "")
            sub_raw = str(apple.get("subtitle") or "")
            name_norm = norm_case(name_raw)
            sub_norm = norm_case(sub_raw)
            cat_norm = norm_case(primary_category)

            # Name vs Subtitle repetition -> WARN (wasteful reach, not a policy breach)
            name_words = tokenize_words(name_raw)
            sub_words = tokenize_words(sub_raw)
            overlap = sorted(name_words & sub_words)
            if overlap:
                warnings.append(
                    f"[{locale}] APPLE_NAME_SUBTITLE_OVERLAP: Words repeated across Name & Subtitle (wastes keyword reach): {overlap}."
                )

            kw = str(apple.get("keywords") or "")
            if kw:
                if ", " in kw or " ," in kw or "， " in kw or " ，" in kw:
                    errors.append(f"[{locale}] APPLE_KEYWORDS_SPACES: Remove spaces around commas in Apple keywords field.")
                kw_terms = [t.strip() for t in re.split(r"[,，]", kw) if t.strip()]
                seen_terms: set[str] = set()
                title_sub_cat_words = tokenize_words(f"{name_raw} {sub_raw} {primary_category}")

                for term in kw_terms:
                    term_norm = norm_case(term)
                    if term_norm in seen_terms:
                        errors.append(f"[{locale}] APPLE_KEYWORD_DUPLICATE: '{term}' repeated in keywords.")
                    seen_terms.add(term_norm)

                    if term_norm in forbidden_apple_tokens:
                        errors.append(f"[{locale}] APPLE_KEYWORD_FORBIDDEN_TOKEN: Remove generic/reserved token '{term}'.")

                    if term_norm in single_word_competitors or any(
                        comp == term_norm or comp.replace(" ", "") == term_norm.replace(" ", "")
                        for comp in multi_word_competitors
                    ):
                        errors.append(f"[{locale}] APPLE_KEYWORD_COMPETITOR_TRADEMARK: '{term}' matches competitor list.")

                    if has_no_space_script(term):
                        if (name_norm and term_norm in name_norm) or (sub_norm and term_norm in sub_norm) or (cat_norm and term_norm in cat_norm):
                            errors.append(
                                f"[{locale}] APPLE_KEYWORD_REPEATS_METADATA: '{term}' already appears in Apple Name/Subtitle/Primary Category."
                            )
                    else:
                        for word in tokenize_words(term):
                            if word in title_sub_cat_words:
                                errors.append(
                                    f"[{locale}] APPLE_KEYWORD_REPEATS_METADATA: '{word}' already exists in Apple Name/Subtitle/Primary Category."
                                )
                            if word in single_word_competitors:
                                errors.append(
                                    f"[{locale}] APPLE_KEYWORD_COMPETITOR_TRADEMARK: '{word}' matches competitor list."
                                )

            for ev_idx, ev in enumerate(apple.get("in_app_events") or []):
                if not isinstance(ev, dict):
                    continue
                for ev_field, rule_field in (("name", "in_app_event_name"), ("short_description", "in_app_event_short_description"), ("long_description", "in_app_event_long_description")):
                    ev_val = ev.get(ev_field)
                    if ev_val is not None:
                        max_len = rules.limit("apple", rule_field)
                        clen = nfc_len(str(ev_val))
                        counts_rows.append({"locale": locale, "field": f"apple.in_app_events[{ev_idx}].{ev_field}", "chars": clen, "limit": max_len})
                        if clen > max_len:
                            errors.append(f"[{locale}] APPLE_EVENT_{ev_field.upper()}_OVERFLOW: {clen}/{max_len} chars.")

        play = stores.get("google_play") or {}
        if play:
            for field in ("title", "short_description", "full_description", "whats_new"):
                val = play.get(field)
                if val is not None:
                    val_str = str(val)
                    max_len = rules.limit("google_play", field)
                    clen = nfc_len(val_str)
                    counts_rows.append({"locale": locale, "field": f"google_play.{field}", "chars": clen, "limit": max_len})
                    if clen > max_len:
                        errors.append(f"[{locale}] PLAY_{field.upper()}_OVERFLOW: {clen}/{max_len} chars.")

            p_title = str(play.get("title") or "")
            if p_title:
                for term in play_blocklist:
                    if match_blocked_term(p_title, term):
                        errors.append(f"[{locale}] PLAY_TITLE_POLICY_VIOLATION: Blocked term '{term}' in Google Play title.")
                if EMOJI_OR_EMOTICON_RE.search(p_title):
                    errors.append(f"[{locale}] PLAY_TITLE_EMOJI: Remove emojis/emoticons from Google Play title.")
                if REPEATED_SPECIAL_RE.search(p_title):
                    errors.append(f"[{locale}] PLAY_TITLE_REPEATED_PUNCT: Remove repeated special characters from Google Play title.")

            full_desc = str(play.get("full_description") or "")
            if full_desc:
                play_min_desc = rules.play_full_description_min_chars()
                if nfc_len(full_desc) < play_min_desc:
                    warnings.append(
                        f"[{locale}] PLAY_FULL_DESC_THIN: Full description is {nfc_len(full_desc)}/4000 chars (< {play_min_desc} recommended for Google Play NLP keyword indexing)."
                    )
                if UNATTRIBUTED_TESTIMONIAL_RE.search(full_desc):
                    warnings.append(
                        f"[{locale}] PLAY_UNATTRIBUTED_TESTIMONIAL: Quoted text in full description may violate Play's ban on unattributed/anonymous testimonials."
                    )

            for pc_idx, pc in enumerate(play.get("promotional_content") or []):
                if not isinstance(pc, dict):
                    continue
                for pc_field, rule_field in (("headline", "promotional_content_headline"), ("description", "promotional_content_description")):
                    pc_val = pc.get(pc_field)
                    if pc_val is not None:
                        max_len = rules.limit("google_play", rule_field)
                        clen = nfc_len(str(pc_val))
                        counts_rows.append({"locale": locale, "field": f"google_play.promotional_content[{pc_idx}].{pc_field}", "chars": clen, "limit": max_len})
                        if clen > max_len:
                            errors.append(f"[{locale}] PLAY_LIVEOPS_{pc_field.upper()}_OVERFLOW: {clen}/{max_len} chars.")

    for cp_idx, cp in enumerate(aso.get("custom_pages") or []):
        if not isinstance(cp, dict):
            continue
        cp_id = str(cp.get("id") or f"custom_pages[{cp_idx}]")
        cp_apple = cp.get("apple") or {}
        if cp_apple:
            for field in ("promotional_text", "keywords"):
                val = cp_apple.get(field)
                if val is not None:
                    val_str = str(val)
                    max_len = rules.limit("apple", field)
                    clen = nfc_len(val_str)
                    counts_rows.append({"locale": cp_id, "field": f"apple_cpp.{field}", "chars": clen, "limit": max_len})
                    if clen > max_len:
                        errors.append(f"[{cp_id}] APPLE_CPP_{field.upper()}_OVERFLOW: {clen}/{max_len} chars.")
                    if field == "keywords" and (", " in val_str or " ," in val_str):
                        errors.append(f"[{cp_id}] APPLE_CPP_KEYWORDS_SPACES: Remove spaces around commas in Apple CPP keywords.")

        cp_play = cp.get("google_play") or {}
        if cp_play:
            for field in ("title", "short_description", "full_description"):
                val = cp_play.get(field)
                if val is not None:
                    val_str = str(val)
                    max_len = rules.limit("google_play", field)
                    clen = nfc_len(val_str)
                    counts_rows.append({"locale": cp_id, "field": f"play_csl.{field}", "chars": clen, "limit": max_len})
                    if clen > max_len:
                        errors.append(f"[{cp_id}] PLAY_CSL_{field.upper()}_OVERFLOW: {clen}/{max_len} chars.")
            cp_title = str(cp_play.get("title") or "")
            if cp_title:
                for term in play_blocklist:
                    if match_blocked_term(cp_title, term):
                        errors.append(f"[{cp_id}] PLAY_CSL_TITLE_POLICY_VIOLATION: Blocked term '{term}' in Play CSL title.")
                if EMOJI_OR_EMOTICON_RE.search(cp_title):
                    errors.append(f"[{cp_id}] PLAY_CSL_TITLE_EMOJI: Remove emojis/emoticons from Play CSL title.")
                if REPEATED_SPECIAL_RE.search(cp_title):
                    errors.append(f"[{cp_id}] PLAY_CSL_TITLE_REPEATED_PUNCT: Remove repeated special characters from Play CSL title.")

    for idx, snippet in enumerate(aso.get("json_ld_snippets") or []):
        if not isinstance(snippet, dict):
            continue
        stype = str(snippet.get("@type") or "")
        if stype == "FAQPage":
            warnings.append(
                f"[json_ld[{idx}]] FAQPAGE_OPTIONAL: FAQ rich results stopped showing in Google on 7 May 2026; the markup is optional."
            )
        if stype in {"MobileApplication", "SoftwareApplication"} and forbidden_lang_prop in snippet:
            errors.append(
                f"[json_ld[{idx}]] SCHEMA_INVALID_PROPERTY: Use '{correct_lang_prop}' instead of '{forbidden_lang_prop}' on {stype}."
            )

    web_title_max = rules.web_limit("title_max_chars")
    web_desc_max = rules.web_limit("meta_description_max_chars")
    for idx, page in enumerate(aso.get("web_pages") or []):
        if not isinstance(page, dict):
            continue
        url = str(page.get("url") or f"web_pages[{idx}]")
        title = str(page.get("title") or "")
        desc = str(page.get("meta_description") or "")
        if title:
            clen = nfc_len(title)
            counts_rows.append({"locale": url, "field": "web.title", "chars": clen, "limit": web_title_max})
            if clen > web_title_max:
                errors.append(f"[{url}] WEB_TITLE_OVERFLOW: {clen}/{web_title_max} chars.")
        if desc:
            clen = nfc_len(desc)
            counts_rows.append({"locale": url, "field": "web.meta_description", "chars": clen, "limit": web_desc_max})
            if clen > web_desc_max:
                errors.append(f"[{url}] WEB_META_DESC_OVERFLOW: {clen}/{web_desc_max} chars.")

    return counts_rows


def extract_plan_date(plan_text: str) -> dt.date:
    m = re.search(r"Audit Date:\*\*?\s*`?(20\d{2}-\d{2}-\d{2})`?", plan_text, re.IGNORECASE)
    if m:
        try:
            return dt.date.fromisoformat(m.group(1))
        except ValueError:
            pass
    return dt.date.today()


def lint_plan_markdown(
    plan_text: str,
    rules: PlatformRules,
    errors: list[str],
    warnings: list[str],
    require_v41_sections: bool = False,
) -> None:
    correct_lang_prop, forbidden_lang_prop = rules.app_language_schema_rule()
    plan_date = extract_plan_date(plan_text)

    for label, pattern in SECRET_PATTERNS:
        if pattern.search(plan_text):
            errors.append(f"SECRET_LEAK_{label}: Possible API key/token detected in plan Markdown!")

    if LOCAL_PATH_PATTERN.search(plan_text):
        errors.append("LOCAL_PATH_LEAK: Found machine-local file path (file:/// or /Users/...) in stakeholder plan.")

    for match in GENERIC_STORE_LINK_PATTERN.finditer(plan_text):
        ctx = plan_text[max(0, match.start() - 60) : min(len(plan_text), match.end() + 60)].lower()
        if not any(word in ctx for word in ("broken", "generic", "instead of", "fix", "discrepancy", "lv-", "wrong")):
            errors.append(f"GENERIC_STORE_URL: Store link lacks app ID near: '{match.group(0).strip()}'")

    for pat in REVIEW_GATING_PATTERNS:
        match = pat.search(plan_text)
        if match:
            ctx = plan_text[max(0, match.start() - 50) : min(len(plan_text), match.end() + 50)].lower()
            if not any(word in ctx for word in ("never", "forbid", "do not", "don't", "prohibit", "avoid", "no review gating")):
                errors.append(f"POLICY_REVIEW_GATING: Possible pre-prompt review gating detected: '{match.group(0)}'")

    if re.search(
        rf'"@type"\s*:\s*"(?:MobileApplication|SoftwareApplication)"[^}}]*"({re.escape(forbidden_lang_prop)})"',
        plan_text,
        flags=re.DOTALL,
    ):
        errors.append(f"SCHEMA_INVALID_PROPERTY: Found '{forbidden_lang_prop}' inside App JSON-LD; use '{correct_lang_prop}'.")

    if re.search(r'"@type"\s*:\s*"FAQPage"', plan_text):
        warnings.append("FAQPAGE_OPTIONAL: FAQ rich results stopped showing in Google on 7 May 2026; the markup is optional.")

    in_code_fence = False
    for lineno, raw_line in enumerate(plan_text.splitlines(), start=1):
        line = raw_line.strip()
        if line.startswith("```"):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence or not line or line.startswith("#"):
            continue
        # Skip markdown table separator rows
        if re.match(r"^\|?[\s:\-|]+\|?$", line):
            continue

        # 1. Check LV- discrepancy rows for evidence status, owner, and closure test
        if re.match(r"^\|\s*\*\*`?LV-\d+`?\*\*|\|\s*`?LV-\d+`?\s*\|", line):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not EVIDENCE_TAG_RE.search(line):
                errors.append(f"Line {lineno}: LV_ROW_MISSING_EVIDENCE_STATUS: Discrepancy row lacks an evidence status tag.")
            if len(cells) < 7 or not cells[5] or not cells[6]:
                errors.append(f"Line {lineno}: LV_ROW_INCOMPLETE: Discrepancy row must include both Owner and Closure/Acceptance Test columns.")

        # 2. Check evidence date staleness rules
        if "VERIFIED_CURRENT" in line:
            for d_str in DATE_ISO_RE.findall(line):
                try:
                    d_val = dt.date.fromisoformat(d_str)
                    if (plan_date - d_val).days > 7:
                        errors.append(
                            f"Line {lineno}: STALE_VERIFIED_CURRENT: {d_str} is >7 days before plan date {plan_date}; downgrade to VERIFIED_AT_DATE or EXPIRED."
                        )
                except ValueError:
                    pass
        if "VERIFIED_AT_DATE" in line and "EXPIRED" not in line:
            for d_str in DATE_ISO_RE.findall(line):
                try:
                    d_val = dt.date.fromisoformat(d_str)
                    if (plan_date - d_val).days > 30:
                        errors.append(
                            f"Line {lineno}: STALE_VERIFIED_AT_DATE: {d_str} is >30 days before plan date {plan_date}; mark EXPIRED."
                        )
                except ValueError:
                    pass

        # 3. Check untagged growth numbers (ignore pure config/table header/gate lines without metrics)
        if GROWTH_METRIC_RE.search(line) and not EVIDENCE_TAG_RE.search(line):
            # Ignore lines that only reference a character/day/split/confidence rule or pure template placeholder
            lower = line.lower()
            is_rule_or_config = any(
                k in lower
                for k in (
                    "split",
                    "confidence",
                    "char",
                    "characters",
                    "freshness",
                    "window",
                    "cooldown",
                    "rubric",
                    "threshold",
                    "pass:",
                    "kill / pivot",
                    "pivot trigger",
                    "kill trigger",
                )
            )
            if not is_rule_or_config:
                errors.append(
                    f"Line {lineno}: UNTAGGED_GROWTH_NUMBER: Line cites a growth metric without an evidence status tag: '{line[:110]}'"
                )

    if not EVIDENCE_TAG_RE.search(plan_text):
        errors.append("NO_EVIDENCE_TAGS: Plan does not use any of the mandatory evidence status tags.")

    if not re.search(r"kill\s+criteria|stop\s*/\s*pivot|day-60", plan_text, flags=re.IGNORECASE):
        errors.append("MISSING_KILL_CRITERIA: No Day-60 / automation kill criteria section detected.")

    if require_v41_sections:
        for sec_num, sec_re in REQUIRED_V41_SECTIONS:
            if not sec_re.search(plan_text):
                errors.append(f"MISSING_V41_SECTION_{sec_num}: Plan is missing required v4.1 section ## {sec_num}.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic linter for Organic Growth deliverables.")
    parser.add_argument("--rules", default="", help="Path to platform_rules.json (defaults to references/platform_rules.json)")
    parser.add_argument("--aso-json", default="", help="Optional path to ASO / web draft JSON")
    parser.add_argument("--plan", default="", help="Optional path to MASTER_GROWTH_PLAN.md")
    parser.add_argument("--allow-stale", action="store_true", help="Downgrade stale platform_rules.json sections from FAIL to WARN")
    parser.add_argument("--require-v41-sections", action="store_true", help="Require full v4.1 sections ## 0 through ## 11")
    args = parser.parse_args()

    if not args.aso_json and not args.plan:
        print("Error: Provide at least one of --aso-json or --plan.", file=sys.stderr)
        return 2

    rules = load_rules(args.rules or None)
    errors: list[str] = []
    warnings: list[str] = []
    counts_rows: list[dict[str, Any]] = []

    check_rule_freshness(rules, errors, warnings, allow_stale=args.allow_stale)

    if args.aso_json:
        aso_data = json.loads(Path(args.aso_json).read_text(encoding="utf-8"))
        counts_rows = lint_aso_json(aso_data, rules, errors, warnings)

    if args.plan:
        plan_text = Path(args.plan).read_text(encoding="utf-8")
        lint_plan_markdown(
            plan_text,
            rules,
            errors,
            warnings,
            require_v41_sections=args.require_v41_sections,
        )

    if counts_rows:
        print("Field Character Counts:")
        print(f"  {'Locale/URL':<16} {'Field':<28} {'Chars':>6} / {'Limit':<6}")
        for row in counts_rows:
            print(f"  {row['locale']:<16} {row['field']:<28} {row['chars']:>6} / {row['limit']:<6}")

    verdict = "PASS" if not errors else "FAIL"
    print(f"=== ORGANIC GROWTH LINTER: {verdict} ({len(errors)} errors, {len(warnings)} warnings) ===")
    for e in errors:
        print(f"  [FAIL] {e}")
    for w in warnings:
        print(f"  [WARN] {w}")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
