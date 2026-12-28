#!/usr/bin/env python3
"""Central loader for references/platform_rules.json (Python 3.10+ stdlib).

Every script in organic-growth-audit reads limits, blocklists, storefront
localizations, crawler tiers, preview-host heuristics, and freshness windows
from here — zero hard-coded platform rules in script code.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any

DEFAULT_RULES_PATH = Path(__file__).resolve().parent.parent / "references" / "platform_rules.json"


class PlatformRules:
    def __init__(self, data: dict[str, Any], path: Path) -> None:
        self.data = data
        self.path = path

    @classmethod
    def load(cls, path: str | Path | None = None) -> "PlatformRules":
        target = Path(path) if path else DEFAULT_RULES_PATH
        return cls(json.loads(target.read_text(encoding="utf-8")), target)

    @property
    def freshness_window_days(self) -> int:
        return int(self.data.get("freshness_window_days", 90))

    def limit(self, store: str, field: str) -> int:
        store_map = {
            "apple": "apple_app_store",
            "apple_app_store": "apple_app_store",
            "google_play": "google_play",
            "play": "google_play",
        }
        section = self.data[store_map[store]]
        return int(section["limits"][field]["value"])

    def limit_unit(self, store: str, field: str) -> str:
        store_map = {
            "apple": "apple_app_store",
            "apple_app_store": "apple_app_store",
            "google_play": "google_play",
            "play": "google_play",
        }
        return str(self.data[store_map[store]]["limits"][field].get("unit", "characters"))

    def web_limit(self, field: str) -> int:
        return int(self.data["technical_seo"]["web_meta_recommended"][field]["value"])

    def apple_forbidden_tokens(self) -> list[str]:
        return [str(t) for t in self.data["apple_app_store"]["keyword_rules"]["forbidden_generic_tokens"]["value"]]

    def title_blocklist(self) -> list[str]:
        return [str(t) for t in self.data["google_play"]["title_blocklist"]["value"]]

    def storefront_locales(self, country: str) -> dict[str, Any] | None:
        table = self.data["apple_app_store"]["storefront_localizations"]["value"]
        return table.get(country.strip().upper())

    def preview_host_rules(self) -> dict[str, list[str]]:
        val = self.data["recommendations"]["preview_and_admin_hosts"]["value"]
        return {
            "preview_suffixes": [str(s).lower() for s in val["preview_suffixes"]],
            "admin_first_labels": [str(s).lower() for s in val["admin_first_labels"]],
        }

    def update_cadence_days_max(self) -> int:
        return int(self.data["recommendations"]["update_cadence_days_max"]["value"])

    def play_full_description_min_chars(self) -> int:
        return int(self.data["recommendations"]["play_full_description_recommended_min_chars"]["value"])

    def ab_test_min_weekly_store_views(self) -> int:
        return int(self.data["recommendations"]["ab_test_min_weekly_store_views"]["value"])

    def aso_scorecard_weights(self) -> dict[str, int]:
        return {str(k): int(v) for k, v in self.data["recommendations"]["aso_scorecard_weights"]["value"].items()}

    def crawler_groups(self) -> dict[str, list[str]]:
        geo = self.data["geo_aeo_ai_crawlers"]
        tiers = geo["three_tier_taxonomy"]["value"]
        return {
            "search_engines": [str(x) for x in geo["search_engines"]["value"]],
            "search_indexing": [str(x) for x in tiers["search_indexing"]],
            "user_requested_fetch": [str(x) for x in tiers["user_requested_fetch"]],
            "training": [str(x) for x in tiers["training"]],
            "control_tokens": [str(x) for x in tiers["control_tokens"]],
        }

    def all_crawlers(self) -> list[str]:
        groups = self.crawler_groups()
        ordered: list[str] = []
        for key in ("search_engines", "search_indexing", "user_requested_fetch", "training", "control_tokens"):
            ordered.extend(groups[key])
        return ordered

    def forbidden_generic_store_urls(self) -> list[str]:
        return [str(u) for u in self.data["technical_seo"]["forbidden_generic_store_urls"]["value"]]

    def faq_deprecation_date(self) -> str:
        return str(self.data["technical_seo"]["faq_rich_results_change"]["value"])

    def app_language_schema_rule(self) -> tuple[str, str]:
        rule = self.data["technical_seo"]["schema_org_app_language_property"]
        return str(rule["value"]), str(rule["forbidden"])

    def stale_sections(self, today: dt.date | None = None) -> list[dict[str, Any]]:
        ref = today or dt.date.today()
        window = self.freshness_window_days
        stale: list[dict[str, Any]] = []
        for section_name, section in self.data.items():
            if not isinstance(section, dict) or "last_verified_date" not in section:
                continue
            raw_date = str(section["last_verified_date"])
            try:
                verified = dt.date.fromisoformat(raw_date)
                age = (ref - verified).days
                if age > window:
                    stale.append({
                        "section": section_name,
                        "last_verified_date": raw_date,
                        "age_days": age,
                        "window_days": window,
                    })
            except ValueError:
                stale.append({
                    "section": section_name,
                    "last_verified_date": raw_date,
                    "age_days": None,
                    "window_days": window,
                })
        return stale


def load_rules(path: str | Path | None = None) -> PlatformRules:
    return PlatformRules.load(path)


def parse_profile_yaml(path: str | Path) -> dict[str, Any]:
    """Pure-stdlib parser for per-project profile.yaml (supports flat keys, nested sections, inline lists)."""
    raw = Path(path).read_text(encoding="utf-8")
    result: dict[str, Any] = {}
    current_section: str | None = None

    def _parse_val(val: str) -> Any:
        v = val.strip()
        if not v:
            return ""
        if v.startswith("[") and v.endswith("]"):
            inner = v[1:-1].strip()
            if not inner:
                return []
            return [item.strip().strip('"').strip("'") for item in inner.split(",") if item.strip()]
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            return v[1:-1]
        if v.lower() in ("true", "false"):
            return v.lower() == "true"
        return v

    def _strip_comment(line: str) -> str:
        in_sq = False
        in_dq = False
        for i, ch in enumerate(line):
            if ch == "'" and not in_dq:
                in_sq = not in_sq
            elif ch == '"' and not in_sq:
                in_dq = not in_dq
            elif ch == "#" and not in_sq and not in_dq:
                return line[:i]
        return line

    for raw_line in raw.splitlines():
        cleaned = _strip_comment(raw_line).rstrip()
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        stripped = cleaned.strip()
        if stripped.startswith("- ") and current_section:
            if not isinstance(result.get(current_section), list):
                result[current_section] = []
            result[current_section].append(_parse_val(stripped[2:]))
            continue
        if ":" not in stripped:
            continue
        key, val = stripped.split(":", 1)
        key = key.strip()
        val = val.strip()
        if indent == 0:
            if val == "":
                result[key] = {}
                current_section = key
            else:
                result[key] = _parse_val(val)
                current_section = None
        else:
            if current_section and isinstance(result.get(current_section), dict):
                result[current_section][key] = _parse_val(val)
            else:
                result[key] = _parse_val(val)
    return result
