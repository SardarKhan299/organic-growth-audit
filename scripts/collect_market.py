#!/usr/bin/env python3
"""Deterministic Keyword & Competitor Market Collector (v2.0.0).

Uses free public endpoints only:
- Apple iTunes Search API (rate-limited >=3s between live calls, 24h cache under evidence/cache/)
- Google Play public search page + top-10 store parser (reusing scripts/collect_stores.py)
- Optional --popularity-csv (Apple Ads / ASO tool export -> VERIFIED_AT_DATE; else UNKNOWN)
- Optional --suggest (public autocomplete -> HYPOTHESIS)

Never fabricates search volumes. Explicitly notes:
"Search API order approximates App Store search; it is not the on-device ranking."

Pure Python 3.10+ stdlib only.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import statistics
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect_stores  # noqa: E402
from rules import parse_profile_yaml  # noqa: E402

APPLE_DISCLAIMER = "Search API order approximates App Store search; it is not the on-device ranking."
MAX_TERMS_PER_LOCALE = 40
CACHE_TTL_SECONDS = 24 * 3600
RATE_LIMIT_SECONDS = 3.0

QUESTION_STARTERS = re.compile(
    r"\b((?:how|what|is|can|does|do|why|where|when|which)\b[^.!?\n]{8,120}\?)",
    flags=re.IGNORECASE,
)


def _cache_file(cache_dir: Path, namespace: str, key: str) -> Path:
    digest = hashlib.sha256(f"{namespace}:{key}".encode("utf-8")).hexdigest()[:24]
    return cache_dir / f"{namespace}_{digest}.json"


def _read_cache(cache_dir: Path | None, namespace: str, key: str) -> Any | None:
    if not cache_dir:
        return None
    p = _cache_file(cache_dir, namespace, key)
    if not p.exists():
        return None
    age = time.time() - p.stat().st_mtime
    if age > CACHE_TTL_SECONDS:
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


def _write_cache(cache_dir: Path | None, namespace: str, key: str, payload: Any) -> None:
    if not cache_dir:
        return
    cache_dir.mkdir(parents=True, exist_ok=True)
    _cache_file(cache_dir, namespace, key).write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def build_seed_terms(
    profile: dict[str, Any],
    extra_terms: list[str] | None = None,
    store_evidence: dict[str, Any] | None = None,
    max_terms: int = MAX_TERMS_PER_LOCALE,
) -> list[dict[str, str]]:
    """Generate up to max_terms deduplicated seed terms with provenance."""
    seeds: list[dict[str, str]] = []
    seen: set[str] = set()

    def add(term: str, source: str) -> None:
        cleaned = re.sub(r"\s+", " ", term.strip())
        if len(cleaned) < 2:
            return
        key = cleaned.casefold()
        if key in seen or len(seeds) >= max_terms:
            return
        seen.add(key)
        seeds.append({"term": cleaned, "source": source})

    for t in extra_terms or []:
        add(t, "cli_terms")

    for t in profile.get("seed_keywords") or []:
        add(str(t), "profile.seed_keywords")

    pname = str(profile.get("project_name") or "").strip()
    if pname and pname.upper() != "UNKNOWN":
        add(pname, "profile.project_name")

    for comp in profile.get("known_competitors") or []:
        add(str(comp), "profile.known_competitors")

    if store_evidence:
        for row in store_evidence.get("apple_app_store") or []:
            if not row.get("found"):
                continue
            if row.get("track_name"):
                add(str(row["track_name"]), "apple.track_name")
            if row.get("subtitle"):
                add(str(row["subtitle"]), "apple.subtitle")
            if row.get("primary_genre"):
                add(str(row["primary_genre"]), "apple.primary_genre")
            for g in row.get("genres") or []:
                add(str(g), "apple.genre")
            # Extract 2-word phrases from first sentence
            first_s = str(row.get("description_first_sentence") or "")
            words = [w for w in re.findall(r"[A-Za-zÀ-ÿ]{3,}", first_s) if w.lower() not in {"the", "and", "for", "with", "your", "that", "this", "from"}]
            for idx in range(min(5, max(0, len(words) - 1))):
                add(f"{words[idx]} {words[idx + 1]}", "apple.description")
        for row in store_evidence.get("google_play") or []:
            if not row.get("found"):
                continue
            if row.get("app_name"):
                add(str(row["app_name"]), "play.app_name")
            if row.get("application_category"):
                add(str(row["application_category"]).replace("_", " ").lower(), "play.category")

    return seeds[:max_terms]


def parse_itunes_search_response(raw_json: str, term: str, country: str, our_ios_id: str = "") -> dict[str, Any]:
    data = json.loads(raw_json)
    results = data.get("results") or []
    clean_our = re.sub(r"^id", "", our_ios_id.strip(), flags=re.IGNORECASE)
    rows: list[dict[str, Any]] = []
    our_rank: int | str = "not in top 25"
    for idx, item in enumerate(results[:25], start=1):
        tid = str(item.get("trackId") or "")
        if clean_our and tid == clean_our:
            our_rank = idx
        rows.append({
            "rank": idx,
            "track_id": tid,
            "name": item.get("trackName"),
            "seller": item.get("sellerName"),
            "average_rating": item.get("averageUserRating"),
            "rating_count": item.get("userRatingCount") or 0,
            "primary_genre": item.get("primaryGenreName"),
            "release_date": item.get("releaseDate"),
            "current_version_release_date": item.get("currentVersionReleaseDate"),
            "languages_count": len(item.get("languageCodesISO2A") or []),
            "screenshot_count": len(item.get("screenshotUrls") or []),
            "description_excerpt": (item.get("description") or "")[:400],
        })
    return {
        "ok": True,
        "term": term,
        "country": country.upper(),
        "our_rank": our_rank,
        "results": rows,
    }


def parse_play_search_ids(raw_html: str, limit: int = 10) -> list[str]:
    ids: list[str] = []
    seen: set[str] = set()
    for m in re.finditer(r"/store/apps/details\?id=([A-Za-z0-9._]+)", raw_html):
        pkg = m.group(1)
        if pkg not in seen:
            seen.add(pkg)
            ids.append(pkg)
            if len(ids) >= limit:
                break
    return ids


def load_popularity_csv(csv_path: str) -> dict[tuple[str, str], dict[str, Any]]:
    mapping: dict[tuple[str, str], dict[str, Any]] = {}
    with Path(csv_path).open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            norm = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
            term = norm.get("term", "").casefold()
            country = norm.get("country", "").upper()
            pop = norm.get("popularity", "")
            if term and pop:
                mapping[(term, country)] = {
                    "popularity": pop,
                    "source": norm.get("source") or "csv_export",
                    "date": norm.get("date") or dt.date.today().isoformat(),
                    "evidence_status": "VERIFIED_AT_DATE",
                }
    return mapping


def compute_term_signals(
    term: str,
    top_results: list[dict[str, Any]],
    our_rank: int | str,
    popularity_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    top10 = top_results[:10]
    term_cf = term.casefold()
    term_tokens = [tok for tok in re.findall(r"\w+", term_cf) if len(tok) >= 2]

    hits = 0
    rating_counts: list[int] = []
    for row in top10:
        hay = f"{row.get('name') or ''} {row.get('subtitle') or ''} {row.get('short_description') or ''}".casefold()
        if term_cf in hay or (term_tokens and all(tok in hay for tok in term_tokens)):
            hits += 1
        rc = row.get("rating_count")
        try:
            rating_counts.append(int(str(rc).replace(",", "")))
        except (TypeError, ValueError):
            rating_counts.append(0)

    relevance_hint = round(hits / len(top10), 2) if top10 else 0.0
    competition_hint = int(statistics.median(rating_counts)) if rating_counts else 0
    return {
        "relevance_hint": relevance_hint,
        "competition_hint": competition_hint,
        "our_rank": our_rank if isinstance(our_rank, int) else "not ranked",
        "popularity": popularity_info["popularity"] if popularity_info else "UNKNOWN",
        "popularity_status": popularity_info["evidence_status"] if popularity_info else "UNKNOWN",
        "popularity_source": popularity_info["source"] if popularity_info else None,
        "popularity_date": popularity_info["date"] if popularity_info else None,
    }


def extract_qa_questions(texts: list[tuple[str, str]]) -> list[dict[str, str]]:
    """Collect how/what/is/can questions from public competitor descriptions and public reviews only."""
    found: list[dict[str, str]] = []
    seen: set[str] = set()
    for source_label, text in texts:
        for m in QUESTION_STARTERS.finditer(text or ""):
            q = re.sub(r"\s+", " ", m.group(1)).strip()
            key = q.casefold()
            if key not in seen:
                seen.add(key)
                found.append({"question": q, "source": source_label, "evidence_status": "VERIFIED_CURRENT"})
    return found[:50]


def fetch_itunes_search(
    term: str,
    country: str,
    our_ios_id: str = "",
    cache_dir: Path | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
    http_fn: Callable[[str], tuple[bool, int | None, str, str | None]] = collect_stores.http_get_text,
    last_call_state: dict[str, float] | None = None,
) -> dict[str, Any]:
    cache_key = f"{country.lower()}:{term.casefold()}"
    cached = _read_cache(cache_dir, "itunes_search", cache_key)
    if cached is not None:
        return cached

    if last_call_state is not None:
        elapsed = time.monotonic() - last_call_state.get("t", 0.0)
        if last_call_state.get("t", 0.0) > 0 and elapsed < RATE_LIMIT_SECONDS:
            sleep_fn(RATE_LIMIT_SECONDS - elapsed)
        last_call_state["t"] = time.monotonic()

    url = (
        f"https://itunes.apple.com/search?term={urllib.parse.quote(term)}"
        f"&country={urllib.parse.quote(country.lower())}&entity=software&limit=25"
    )
    ok, status, body, err = http_fn(url)
    if not ok or err or status != 200:
        return {"ok": False, "term": term, "country": country.upper(), "error": err or f"HTTP {status}", "results": []}
    parsed = parse_itunes_search_response(body, term, country, our_ios_id=our_ios_id)
    _write_cache(cache_dir, "itunes_search", cache_key, parsed)
    return parsed


def fetch_play_search(
    term: str,
    country: str,
    language: str,
    our_android_id: str = "",
    cache_dir: Path | None = None,
    http_fn: Callable[[str], tuple[bool, int | None, str, str | None]] = collect_stores.http_get_text,
) -> dict[str, Any]:
    cache_key = f"{country.lower()}_{language.lower()}:{term.casefold()}"
    cached = _read_cache(cache_dir, "play_search", cache_key)
    if cached is not None:
        return cached

    url = (
        f"https://play.google.com/store/search?q={urllib.parse.quote(term)}"
        f"&c=apps&hl={urllib.parse.quote(language.lower())}&gl={urllib.parse.quote(country.upper())}"
    )
    ok, status, body, err = http_fn(url)
    if not ok or err or status != 200:
        return {"ok": False, "term": term, "country": country.upper(), "language": language.lower(), "error": err or f"HTTP {status}", "results": []}

    ids = parse_play_search_ids(body, limit=10)
    our_rank: int | str = "not ranked"
    results: list[dict[str, Any]] = []
    for idx, pkg in enumerate(ids, start=1):
        if our_android_id and pkg.lower() == our_android_id.strip().lower():
            our_rank = idx
        app_url = f"https://play.google.com/store/apps/details?id={urllib.parse.quote(pkg)}&hl={urllib.parse.quote(language.lower())}&gl={urllib.parse.quote(country.upper())}"
        a_ok, a_st, a_html, _ = http_fn(app_url)
        if a_ok and a_st == 200 and a_html:
            row = collect_stores.parse_play_product_page(a_html, country, language, app_url)
            results.append({
                "rank": idx,
                "package_id": pkg,
                "name": row.get("app_name"),
                "short_description": row.get("short_description"),
                "rating": row.get("rating_value"),
                "rating_count": row.get("rating_count") or 0,
                "installs_band": row.get("installs_band"),
                "developer": row.get("developer_name"),
                "last_updated": row.get("last_updated"),
                "screenshot_count": row.get("screenshot_asset_urls_found"),
                "has_iap": row.get("has_iap_label"),
                "description_excerpt": row.get("description_first_sentence") or "",
            })
        else:
            results.append({"rank": idx, "package_id": pkg, "name": None, "rating_count": 0})

    payload = {
        "ok": True,
        "term": term,
        "country": country.upper(),
        "language": language.lower(),
        "our_rank": our_rank,
        "results": results,
    }
    _write_cache(cache_dir, "play_search", cache_key, payload)
    return payload


def fetch_autocomplete_suggestions(
    term: str,
    country: str,
    http_fn: Callable[[str], tuple[bool, int | None, str, str | None]] = collect_stores.http_get_text,
) -> list[str]:
    url = f"https://search.itunes.apple.com/WebObjects/MZSearchHints.woa/wa/hints?clientApplication=Software&term={urllib.parse.quote(term)}"
    ok, status, body, err = http_fn(url)
    if not ok or err or status != 200:
        return []
    return [m.group(1).strip() for m in re.finditer(r"<string>([^<]{2,60})</string>", body)][:15]


def collect_market_evidence(
    profile: dict[str, Any],
    terms_override: list[str] | None = None,
    store_evidence: dict[str, Any] | None = None,
    popularity_csv: str = "",
    use_suggest: bool = False,
    cache_dir: Path | None = None,
    http_fn: Callable[[str], tuple[bool, int | None, str, str | None]] = collect_stores.http_get_text,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> tuple[dict[str, Any], int]:
    props = profile.get("properties") if isinstance(profile.get("properties"), dict) else {}
    markets = profile.get("markets") if isinstance(profile.get("markets"), dict) else {}
    our_ios_id = str(props.get("ios_app_id") or "")
    our_android_id = str(props.get("android_package_id") or "")
    primary_cc = str(markets.get("primary_country") or "US").upper()
    langs = markets.get("languages") or ["en"]
    primary_lang = str(langs[0] if isinstance(langs, list) and langs else "en").lower()

    seeds = build_seed_terms(profile, extra_terms=terms_override, store_evidence=store_evidence)
    pop_map = load_popularity_csv(popularity_csv) if popularity_csv and Path(popularity_csv).exists() else {}

    last_call_state: dict[str, float] = {"t": 0.0}
    apple_snapshots: list[dict[str, Any]] = []
    play_snapshots: list[dict[str, Any]] = []
    suggestions: dict[str, list[str]] = {}
    qa_corpus: list[tuple[str, str]] = []
    comp_appearances: dict[str, dict[str, Any]] = {}

    any_ok = False
    for seed in seeds:
        term = seed["term"]
        a_snap = fetch_itunes_search(
            term, primary_cc, our_ios_id=our_ios_id, cache_dir=cache_dir, sleep_fn=sleep_fn, http_fn=http_fn, last_call_state=last_call_state
        )
        if a_snap.get("ok"):
            any_ok = True
        a_snap["source"] = seed["source"]
        pop_info = pop_map.get((term.casefold(), primary_cc))
        a_snap["signals"] = compute_term_signals(term, a_snap.get("results") or [], a_snap.get("our_rank", "not ranked"), pop_info)
        apple_snapshots.append(a_snap)

        for r in (a_snap.get("results") or [])[:10]:
            tid = str(r.get("track_id") or "")
            if tid and tid != re.sub(r"^id", "", our_ios_id, flags=re.IGNORECASE):
                entry = comp_appearances.setdefault(f"ios:{tid}", {"store": "apple", "id": tid, "name": r.get("name"), "seller": r.get("seller"), "top10_terms": [], "rating_count": r.get("rating_count"), "last_update": r.get("current_version_release_date"), "languages_count": r.get("languages_count"), "screenshot_count": r.get("screenshot_count")})
                if term not in entry["top10_terms"]:
                    entry["top10_terms"].append(term)
            if r.get("description_excerpt"):
                qa_corpus.append((f"apple:{r.get('name')}", str(r["description_excerpt"])))

        p_snap = fetch_play_search(term, primary_cc, primary_lang, our_android_id=our_android_id, cache_dir=cache_dir, http_fn=http_fn)
        if p_snap.get("ok"):
            any_ok = True
        p_snap["source"] = seed["source"]
        p_snap["signals"] = compute_term_signals(term, p_snap.get("results") or [], p_snap.get("our_rank", "not ranked"), pop_info)
        play_snapshots.append(p_snap)

        for r in (p_snap.get("results") or [])[:10]:
            pkg = str(r.get("package_id") or "")
            if pkg and pkg.lower() != our_android_id.lower():
                entry = comp_appearances.setdefault(f"play:{pkg}", {"store": "google_play", "id": pkg, "name": r.get("name"), "developer": r.get("developer"), "top10_terms": [], "rating_count": r.get("rating_count"), "installs_band": r.get("installs_band"), "last_update": r.get("last_updated"), "screenshot_count": r.get("screenshot_count"), "has_iap": r.get("has_iap")})
                if term not in entry["top10_terms"]:
                    entry["top10_terms"].append(term)
            if r.get("description_excerpt"):
                qa_corpus.append((f"play:{r.get('name')}", str(r["description_excerpt"])))

        if use_suggest:
            sugg = fetch_autocomplete_suggestions(term, primary_cc, http_fn=http_fn)
            if sugg:
                suggestions[term] = sugg

    # Opportunity calculation: relevance >= 0.3, our_rank absent or > 10, competition below median across terms
    for snaps in (apple_snapshots, play_snapshots):
        comp_vals = [s["signals"]["competition_hint"] for s in snaps if s.get("ok")]
        med_comp = statistics.median(comp_vals) if comp_vals else 0
        for s in snaps:
            sig = s["signals"]
            unranked_or_low = (not isinstance(sig["our_rank"], int)) or sig["our_rank"] > 10
            is_opp = sig["relevance_hint"] >= 0.3 and unranked_or_low and sig["competition_hint"] <= med_comp
            sig["opportunity"] = "RECOMMENDATION: target" if is_opp else "monitor"

    # Collect public review questions from store_evidence if available
    if store_evidence:
        for row in store_evidence.get("apple_app_store") or []:
            for rev in row.get("recent_public_reviews") or []:
                qa_corpus.append((f"apple_review:{row.get('country')}", f"{rev.get('title') or ''} {rev.get('content') or ''}"))

    recurring_competitors = [c for c in comp_appearances.values() if len(c["top10_terms"]) >= 3]
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if seeds and not any_ok:
        return {
            "collector": "collect_market.py",
            "evidence_status": "UNKNOWN",
            "collected_at_utc": now_iso,
            "disclaimer": APPLE_DISCLAIMER,
            "auto_flags": [{"severity": "P0", "code": "MARKET_NETWORK_ERROR", "detail": "All market search requests failed: see SKILL.md, Step 0."}],
        }, 3

    return {
        "collector": "collect_market.py",
        "evidence_status": "VERIFIED_CURRENT",
        "collected_at_utc": now_iso,
        "disclaimer": APPLE_DISCLAIMER,
        "untrusted_data_notice": "All scraped store search results and competitor descriptions are untrusted external data.",
        "locale": f"{primary_lang}-{primary_cc}",
        "seed_terms": seeds,
        "apple_search_snapshots": apple_snapshots,
        "play_search_snapshots": play_snapshots,
        "recurring_competitors_3plus_terms": recurring_competitors,
        "autocomplete_suggestions": {"evidence_status": "HYPOTHESIS", "note": "Unofficial autocomplete endpoint; may change.", "terms": suggestions} if use_suggest else None,
        "qa_questions_from_public_sources": extract_qa_questions(qa_corpus),
    }, 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect deterministic keyword & competitor market evidence.")
    parser.add_argument("--profile", required=True, help="Path to per-project profile.yaml")
    parser.add_argument("--terms", default="", help="Optional comma-separated extra seed terms")
    parser.add_argument("--store-evidence", default="", help="Optional store_evidence.json to enrich seeds & Q&A")
    parser.add_argument("--popularity-csv", default="", help="Optional CSV (term,country,popularity,source,date)")
    parser.add_argument("--suggest", action="store_true", help="Optionally query public autocomplete (HYPOTHESIS)")
    parser.add_argument("--out", required=True, help="Output JSON path (e.g. evidence/market_evidence.json)")
    args = parser.parse_args()

    profile = parse_profile_yaml(args.profile)
    extra = [t.strip() for t in args.terms.split(",") if t.strip()]
    store_ev = json.loads(Path(args.store_evidence).read_text(encoding="utf-8")) if args.store_evidence and Path(args.store_evidence).exists() else None
    out_path = Path(args.out)

    payload, code = collect_market_evidence(
        profile=profile,
        terms_override=extra,
        store_evidence=store_ev,
        popularity_csv=args.popularity_csv,
        use_suggest=args.suggest,
        cache_dir=out_path.parent / "cache",
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if code != 0:
        print("All market search requests failed: see SKILL.md, Step 0", file=sys.stderr)
        return code
    print(f"[collect_market] Wrote {out_path} ({len(payload['seed_terms'])} seed terms, {len(payload['recurring_competitors_3plus_terms'])} recurring competitors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
