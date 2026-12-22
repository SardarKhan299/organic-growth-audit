#!/usr/bin/env python3
"""Single-Link App & Website Resolver -> profile.draft.yaml (v2.0.0).

Given ONE link (Apple App Store, Google Play, or plain Website URL):
- Extracts store IDs and cross-discovers the remaining surfaces (Lookup API,
  website raw + rendered DOM store links, and developer-verified Play search).
- Ranks business-model archetype candidates (HYPOTHESIS) with reasons & confidence.
- Infers launch market (default market_scope: regional) and stage band (HYPOTHESIS).
- Adds up to 5 confirmation questions for the user to answer once.
- Encodes the v4.1 evidence-gated translation policy.

Pure Python 3.10+ stdlib only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect_stores  # noqa: E402
import collect_web  # noqa: E402


def parse_input_url(url: str) -> dict[str, str]:
    """Identify whether URL is Apple App Store, Google Play, or Website and extract IDs."""
    u = url.strip()
    if "://" not in u:
        u = f"https://{u}"
    parsed = urllib.parse.urlparse(u)
    host = (parsed.hostname or "").lower()
    qs = urllib.parse.parse_qs(parsed.query)

    if "apps.apple.com" in host or "itunes.apple.com" in host:
        id_m = re.search(r"/id(\d+)", parsed.path)
        cc_m = re.match(r"^/([a-z]{2})/", parsed.path, flags=re.IGNORECASE)
        return {
            "kind": "apple",
            "ios_app_id": id_m.group(1) if id_m else (qs.get("id", [""])[0]),
            "country": (cc_m.group(1).upper() if cc_m else "US"),
            "website_url": "",
            "android_package_id": "",
        }

    if "play.google.com" in host:
        pkg = (qs.get("id", [""])[0]).strip()
        gl = (qs.get("gl", [""])[0] or "US").upper()
        hl = (qs.get("hl", [""])[0] or "en").lower().split("-")[0]
        return {
            "kind": "play",
            "android_package_id": pkg,
            "country": gl,
            "language": hl,
            "website_url": "",
            "ios_app_id": "",
        }

    return {
        "kind": "website",
        "website_url": f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/"),
        "android_package_id": "",
        "ios_app_id": "",
        "country": "US",
    }


def rank_business_model_candidates(metadata: dict[str, Any]) -> list[dict[str, Any]]:
    """Rank business-model archetypes strictly as HYPOTHESIS with reasons and confidence."""
    corpus = " ".join([
        str(metadata.get("name") or ""),
        str(metadata.get("description") or ""),
        str(metadata.get("primary_genre") or ""),
        " ".join(str(g) for g in (metadata.get("genres") or [])),
    ]).lower()

    scores: dict[str, tuple[float, list[str]]] = {
        "two_sided_marketplace": (0.15, []),
        "b2c_mobile_app": (0.20, []),
        "b2b_saas": (0.15, []),
        "local_service_ecommerce": (0.10, []),
        "game": (0.05, []),
        "content_community": (0.10, []),
    }

    def bump(model: str, pts: float, reason: str) -> None:
        s, reasons = scores[model]
        scores[model] = (min(0.95, s + pts), reasons + [reason])

    if any(w in corpus for w in ("marketplace", "hosts", "locals", "visitors", "book a", "peer-to-peer", "buyers and sellers", "meetup", "meet locals", "drivers", "riders")):
        bump("two_sided_marketplace", 0.55, "Two distinct user sides or peer-to-peer matching detected in metadata")
    if any(w in corpus for w in ("game", "puzzle", "arcade", "multiplayer", "rpg", "leaderboard", "levels")) or "games" in str(metadata.get("primary_genre") or "").lower():
        bump("game", 0.65, "Game genre or gameplay mechanics detected")
    if any(w in corpus for w in ("saas", "teams", "enterprise", "workspace", "compliance", "api", "crm", "invoice teams", "sso", "b2b", "developer", "repositories", "ci/cd")):
        bump("b2b_saas", 0.55, "Team/workflow/B2B terminology detected")
    if any(w in corpus for w in ("clinic", "appointment", "delivery", "storefront", "shop now", "cart", "order online", "salon", "restaurant")):
        bump("local_service_ecommerce", 0.50, "Local booking or e-commerce checkout signals detected")
    if any(w in corpus for w in ("forum", "community", "podcast", "newsletter", "creator", "articles", "stories", "social feed")):
        bump("content_community", 0.45, "Community or editorial content signals detected")
    if any(w in corpus for w in ("budget", "habit", "tracker", "planner", "utility", "transfer", "scanner", "fitness", "meditation", "notes", "bill", "calculator")):
        bump("b2c_mobile_app", 0.50, "Consumer utility/personal productivity signals detected")
    if metadata.get("ios_app_id") or metadata.get("android_package_id"):
        bump("b2c_mobile_app", 0.15, "Public consumer mobile store listing present")

    ranked = sorted(scores.items(), key=lambda kv: kv[1][0], reverse=True)
    return [
        {
            "archetype": k,
            "confidence": round(v[0], 2),
            "evidence_status": "HYPOTHESIS",
            "reasons": v[1] or ["Fallback baseline prior"],
        }
        for k, v in ranked[:3]
    ]


def infer_stage_band(rating_count: int | None, installs_band: str | None) -> tuple[str, str]:
    """Infer lean vs scale stage and user band as HYPOTHESIS from public store signals."""
    rc = rating_count or 0
    inst = (installs_band or "").upper()
    if any(tok in inst for tok in ("100K+", "500K+", "1M+", "10M+", "50M+", "100M+")) or rc >= 500:
        return "scale", "10k+ (HYPOTHESIS)"
    if any(tok in inst for tok in ("10K+", "50K+")) or rc >= 100:
        return "lean", "1k-10k (HYPOTHESIS)"
    if any(tok in inst for tok in ("1K+", "5K+")) or rc >= 20:
        return "lean", "100-1k (HYPOTHESIS)"
    return "lean", "<100 (HYPOTHESIS)"


def discover_play_id_verified(
    app_name: str,
    developer_name: str,
    website_host: str,
    http_fn: Callable[[str], tuple[bool, int | None, str, str | None]] = collect_stores.http_get_text,
) -> str:
    """Search Google Play for app_name + developer_name; accept ONLY if developer or website host matches."""
    if not app_name:
        return ""
    q = f"{app_name} {developer_name}".strip()
    url = f"https://play.google.com/store/search?q={urllib.parse.quote(q)}&c=apps&hl=en&gl=US"
    ok, st, body, err = http_fn(url)
    if not ok or err or st != 200:
        return ""
    candidates = re.findall(r"/store/apps/details\?id=([A-Za-z0-9._]+)", body)
    dev_cf = developer_name.strip().lower()
    for pkg in dict.fromkeys(candidates[:5]):
        d_url = f"https://play.google.com/store/apps/details?id={urllib.parse.quote(pkg)}&hl=en&gl=US"
        d_ok, d_st, d_html, _ = http_fn(d_url)
        if not d_ok or d_st != 200:
            continue
        parsed = collect_stores.parse_play_product_page(d_html, "US", "en", d_url)
        p_dev = (parsed.get("developer_name") or "").strip().lower()
        p_host = collect_stores.normalize_host(parsed.get("developer_url_in_ld"))
        if (dev_cf and p_dev and (dev_cf in p_dev or p_dev in dev_cf)) or (website_host and p_host and p_host == website_host):
            return pkg
    return ""


def resolve_from_url(
    url: str,
    worldwide: bool = False,
    http_fn: Callable[[str], tuple[bool, int | None, str, str | None]] = collect_stores.http_get_text,
) -> dict[str, Any]:
    parsed = parse_input_url(url)
    ios_id = parsed.get("ios_app_id", "")
    android_id = parsed.get("android_package_id", "")
    website_url = parsed.get("website_url", "")
    primary_country = parsed.get("country", "US")

    meta: dict[str, Any] = {
        "name": "",
        "developer": "",
        "description": "",
        "primary_genre": "",
        "genres": [],
        "languages": ["en"],
        "rating_count": 0,
        "installs_band": "",
    }

    # 1. If Apple ID is known, lookup metadata via iTunes API
    if ios_id:
        lk_url = f"https://itunes.apple.com/lookup?id={urllib.parse.quote(ios_id)}&country={primary_country.lower()}"
        ok, st, body, err = http_fn(lk_url)
        if ok and not err and st == 200:
            results = (json.loads(body).get("results") or [])
            if results:
                app = results[0]
                meta["name"] = app.get("trackName") or ""
                meta["developer"] = app.get("sellerName") or ""
                meta["description"] = app.get("description") or ""
                meta["primary_genre"] = app.get("primaryGenreName") or ""
                meta["genres"] = app.get("genres") or []
                meta["rating_count"] = app.get("userRatingCount") or 0
                langs = [str(x).lower() for x in (app.get("languageCodesISO2A") or [])]
                if langs:
                    meta["languages"] = langs
                if not website_url and app.get("sellerUrl"):
                    website_url = str(app["sellerUrl"])

    # 2. If Play ID is known, parse Play product page
    if android_id:
        p_url = f"https://play.google.com/store/apps/details?id={urllib.parse.quote(android_id)}&hl=en&gl={primary_country}"
        ok, st, body, err = http_fn(p_url)
        if ok and not err and st == 200:
            p = collect_stores.parse_play_product_page(body, primary_country, "en", p_url)
            meta["name"] = meta["name"] or (p.get("app_name") or "")
            meta["developer"] = meta["developer"] or (p.get("developer_name") or "")
            meta["description"] = meta["description"] or (p.get("short_description") or "")
            meta["primary_genre"] = meta["primary_genre"] or (p.get("application_category") or "")
            meta["installs_band"] = p.get("installs_band") or ""
            if not meta["rating_count"] and p.get("rating_count"):
                try:
                    meta["rating_count"] = int(str(p["rating_count"]).replace(",", ""))
                except ValueError:
                    pass
            if not website_url and p.get("developer_url_in_ld"):
                website_url = str(p["developer_url_in_ld"])

    # 3. Inspect website (raw + rendered if Chrome exists) to discover missing store IDs
    if website_url:
        ok, st, body, err = http_fn(website_url)
        html_sources = [body] if (ok and not err and st == 200 and body) else []
        rendered = collect_web.capture_rendered_dom(website_url)
        if isinstance(rendered, dict) and rendered.get("status") == "VERIFIED_CURRENT":
            store_block = rendered.get("rendered_store_links") or {}
            html_sources.append(json.dumps(store_block))
        for src in html_sources:
            if not ios_id:
                m = re.search(r"https?://apps\.apple\.com/[^\s\"'<>]+/id(\d+)", src)
                if m:
                    ios_id = m.group(1)
            if not android_id:
                m = re.search(r"https?://play\.google\.com/store/apps/details\?id=([A-Za-z0-9._]+)", src)
                if m:
                    android_id = m.group(1)
            if not meta["name"]:
                t_m = re.search(r"<title>(.*?)</title>", src, flags=re.IGNORECASE | re.DOTALL)
                if t_m:
                    meta["name"] = re.sub(r"\s+", " ", t_m.group(1)).strip()[:60]
            if not meta["description"]:
                d_m = re.search(r'<meta\b(?=[^>]*name=["\']description["\'])(?=[^>]*content=["\']([^"\']+)["\'])', src, flags=re.IGNORECASE)
                if d_m:
                    meta["description"] = d_m.group(1).strip()

    # 4. If Play ID still unknown and we have app_name, attempt developer-verified Play search
    if not android_id and meta["name"]:
        android_id = discover_play_id_verified(
            meta["name"], meta["developer"], collect_stores.normalize_host(website_url), http_fn=http_fn
        )

    meta["ios_app_id"] = ios_id
    meta["android_package_id"] = android_id
    candidates = rank_business_model_candidates(meta)
    stage, users_band = infer_stage_band(meta.get("rating_count"), meta.get("installs_band"))
    slug = re.sub(r"[^a-z0-9]+", "-", (meta["name"] or urllib.parse.urlparse(website_url).hostname or "app").lower()).strip("-") or "app"

    return {
        "project_name": meta["name"] or "UNKNOWN",
        "slug": slug,
        "legal_entity": meta["developer"] or "UNKNOWN",
        "business_model": candidates[0]["archetype"],
        "business_model_status": "HYPOTHESIS",
        "business_model_candidates": candidates,
        "stage": stage,
        "current_active_users_band": users_band,
        "properties": {
            "website_url": website_url or "",
            "android_package_id": android_id or "",
            "ios_app_id": ios_id or "",
            "repo_path": "",
        },
        "markets": {
            "market_scope": "worldwide" if worldwide else "regional",
            "primary_country": primary_country,
            "secondary_countries": [],
            "languages": meta["languages"][:5] or ["en"],
            "launch_city_or_region": "UNKNOWN",
        },
        "north_star_metric": "UNKNOWN",
        "translation_policy": (
            "Recommend a new locale ONLY when market data shows demand there (our terms rank or are searched there, "
            "or competitors are localized there) AND a named native reviewer is assigned; otherwise list under 'later' with required evidence."
        ),
        "confirmation_questions": [
            f"1. Business model: top hypothesis is '{candidates[0]['archetype']}' (runner-up: '{candidates[1]['archetype']}'). Which fits best?",
            f"2. Live markets / cities: confirm primary country ({primary_country}) and any live launch cities.",
            "3. Languages with a named native reviewer: which non-English locales have a real person who will approve copy?",
            "4. Binding constraint: what is the single biggest bottleneck today (supply, activation, buyer trust, or local bookings)?",
            "5. North Star metric: what single weekly outcome defines real growth (not raw installs)?",
        ],
    }


def render_draft_yaml(draft: dict[str, Any]) -> str:
    cands = draft["business_model_candidates"]
    langs_str = ", ".join(f'"{x}"' for x in draft["markets"]["languages"])
    lines = [
        "# Auto-resolved Draft Project Profile (confirm the 5 questions below before finalizing)",
        f'project_name: "{draft["project_name"]}"',
        f'slug: "{draft["slug"]}"',
        f'legal_entity: "{draft["legal_entity"]}"',
        "",
        f'# Business model hypothesis: {cands[0]["archetype"]} ({cands[0]["confidence"]}); runner-up: {cands[1]["archetype"]} ({cands[1]["confidence"]})',
        f'business_model: "{draft["business_model"]}"  # HYPOTHESIS — confirm below',
        f'stage: "{draft["stage"]}"  # lean | scale',
        "",
        "properties:",
        f'  website_url: "{draft["properties"]["website_url"]}"',
        f'  android_package_id: "{draft["properties"]["android_package_id"]}"',
        f'  ios_app_id: "{draft["properties"]["ios_app_id"]}"',
        '  repo_path: ""',
        "",
        "markets:",
        f'  market_scope: "{draft["markets"]["market_scope"]}"  # default regional; set worldwide only when requested',
        f'  primary_country: "{draft["markets"]["primary_country"]}"',
        "  secondary_countries: []",
        f"  languages: [{langs_str}]",
        '  launch_city_or_region: "UNKNOWN"',
        "",
        'team_timezone: "UTC"',
        'audience_timezones: ["UTC"]',
        f'north_star_metric: "{draft["north_star_metric"]}"',
        f'current_active_users_band: "{draft["current_active_users_band"]}"',
        "known_competitors: []",
        'brand_truth_path: "./BRAND_TRUTH.md"',
        "",
        "# Confirmation questions (ask the user ONCE in one message; proceed with UNKNOWN for unanswered items):",
    ]
    for q in draft["confirmation_questions"]:
        lines.append(f"# {q}")
    lines.append(f"# Translation policy: {draft['translation_policy']}")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve one App Store, Google Play, or website link into profile.draft.yaml.")
    parser.add_argument("--url", required=True, help="Single starting URL (Apple App Store, Google Play, or website)")
    parser.add_argument("--worldwide", action="store_true", help="Opt into worldwide market_scope (default is regional)")
    parser.add_argument("--out", required=True, help="Output path for profile.draft.yaml")
    args = parser.parse_args()

    draft = resolve_from_url(args.url, worldwide=args.worldwide)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_draft_yaml(draft), encoding="utf-8")
    print(f"[resolve_app] Wrote {out_path}")
    print(f"[resolve_app] Top business_model hypothesis: {draft['business_model']} | website={draft['properties']['website_url'] or 'UNKNOWN'} | ios={draft['properties']['ios_app_id'] or 'UNKNOWN'} | play={draft['properties']['android_package_id'] or 'UNKNOWN'}")
    for q in draft["confirmation_questions"]:
        print(" ", q)
    return 0


if __name__ == "__main__":
    sys.exit(main())
