#!/usr/bin/env python3
"""Zero-API Web Chat bundler for ChatGPT, Claude.ai, or Gemini Web UI (v2.0.0).

Upgrades:
- Includes ONLY the matching business-model archetype section from references/archetypes.md.
- Drops CLI script-run instructions from --mode audit bundles (chats have no shell).
- Adds matching archetype + output templates + canonical Agent 3 Gatekeeper prompt to --mode gatekeeper.
- Prints estimated token count (~chars/4) and warns above 60,000 tokens.

Pure Python 3.10+ stdlib only.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rules import parse_profile_yaml  # noqa: E402

TOKEN_WARN_THRESHOLD = 60_000


def read_if_exists(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.exists() else None


def section(title: str, content: str, fence: str = "") -> str:
    if fence:
        return f"\n---\n\n## {title}\n\n```{fence}\n{content.strip()}\n```\n"
    return f"\n---\n\n## {title}\n\n{content.strip()}\n"


def extract_matching_archetype(archetypes_md: str, business_model: str) -> str:
    """Return ONLY the matching business_model block + Section 2 Stage-Adaptive Ops."""
    bm = (business_model or "").strip().lower()
    # Split on ### headings inside section 1, and preserve ## 2. Stage-Adaptive section
    sec2_idx = archetypes_md.find("## 2.")
    sec1 = archetypes_md[:sec2_idx] if sec2_idx != -1 else archetypes_md
    sec2 = archetypes_md[sec2_idx:] if sec2_idx != -1 else ""

    blocks = re.split(r"(?m)^(?=###\s+)", sec1)
    matched = [b.strip() for b in blocks[1:] if f"`{bm}`" in b.lower() or bm in b.lower()]
    if matched:
        return matched[0] + ("\n\n---\n\n" + sec2.strip() if sec2 else "")
    return archetypes_md


def strip_cli_instructions(skill_md: str) -> str:
    """Remove bash CLI command blocks when packing for a tool-less chat window."""
    # Remove fenced bash blocks and Step 0/Step 2 CLI invocation boilerplate
    cleaned = re.sub(r"```bash\n.*?```", "_(Evidence already collected and attached below.)_", skill_md, flags=re.DOTALL)
    return cleaned


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def build_bundle(
    skill_root: Path,
    profile_path: Path,
    evidence_dir: Path,
    mode: str,
    brand_truth: str = "",
    draft_plan: str = "",
    aso_json: str = "",
) -> tuple[str, int]:
    refs = skill_root / "references"
    profile_data = parse_profile_yaml(profile_path)
    business_model = str(profile_data.get("business_model") or "")
    archetype_excerpt = extract_matching_archetype((refs / "archetypes.md").read_text(encoding="utf-8"), business_model)

    parts: list[str] = []
    if mode == "audit":
        parts.append(
            "# Organic Growth Audit Prompt Bundle (Tool-less Chat Mode)\n\n"
            "All live evidence is already collected and attached below. Do NOT ask to run scripts.\n"
            "Follow the governance rules, matched archetype module, v4.1 output template (§0–§11 + Appendix A & B), and platform rules.\n"
            "Tag every factual claim and growth number with one of the 8 evidence statuses or NOT_ASSESSED.\n"
        )
        parts.append(section("Skill Instructions (Adapted for Chat)", strip_cli_instructions((skill_root / "SKILL.md").read_text(encoding="utf-8"))))
        parts.append(section("Growth Governance", (refs / "growth-governance.md").read_text(encoding="utf-8")))
        parts.append(section(f"Matched Archetype ({business_model or 'ALL'})", archetype_excerpt))
        parts.append(section("Output Templates (v4.1 §0–§11)", (refs / "output_templates.md").read_text(encoding="utf-8")))
        if (refs / "gates.md").exists():
            parts.append(section("Execution Gates", (refs / "gates.md").read_text(encoding="utf-8")))
        if (refs / "operating_model.md").exists():
            parts.append(section("Operating Model & Kill Criteria", (refs / "operating_model.md").read_text(encoding="utf-8")))
    else:
        parts.append(
            "# Independent QA Gatekeeper Bundle (Run in a Different Model / Fresh Session)\n\n"
            "Execute Agent 3 (Independent Gatekeeper — 22-Point Verification Matrix) strictly against the attached Draft Plan and raw Live Evidence.\n"
            "Emit PASSED, FAILED, or NEEDS_VALIDATION with exact BLOCK/WARN counts and line-level fixes.\n"
        )
        gatekeeper_src = (refs / "agent_prompts.md") if (refs / "agent_prompts.md").exists() else (refs / "gatekeeper_checklist.md")
        parts.append(section("Canonical Gatekeeper Prompt & 22-Point Checklist", gatekeeper_src.read_text(encoding="utf-8")))
        parts.append(section("Growth Governance", (refs / "growth-governance.md").read_text(encoding="utf-8")))
        parts.append(section(f"Matched Archetype ({business_model or 'ALL'})", archetype_excerpt))
        parts.append(section("Output Templates (v4.1 §0–§11)", (refs / "output_templates.md").read_text(encoding="utf-8")))

    parts.append(section("Live Platform Rules (platform_rules.json)", (refs / "platform_rules.json").read_text(encoding="utf-8"), fence="json"))
    parts.append(section("Per-Project Profile (profile.yaml)", profile_path.read_text(encoding="utf-8"), fence="yaml"))

    if brand_truth:
        bt = read_if_exists(Path(brand_truth))
        if bt:
            parts.append(section("Brand Truth (BRAND_TRUTH.md)", bt))

    if evidence_dir.exists():
        for ev_file in sorted(evidence_dir.glob("*.json")):
            parts.append(section(f"Live Evidence: {ev_file.name}", ev_file.read_text(encoding="utf-8"), fence="json"))

    if mode == "gatekeeper":
        parts.append(section("Draft Plan Under Review", Path(draft_plan).read_text(encoding="utf-8")))
        if aso_json:
            aso_text = read_if_exists(Path(aso_json))
            if aso_text:
                parts.append(section("Draft ASO JSON Under Review", aso_text, fence="json"))

    bundle_text = "\n".join(parts).strip() + "\n"
    return bundle_text, estimate_tokens(bundle_text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pack skill + live evidence for any Web Chat LLM.")
    parser.add_argument("--profile", required=True, help="Path to per-project profile.yaml")
    parser.add_argument("--evidence-dir", required=True, help="Directory containing evidence JSON files")
    parser.add_argument("--mode", choices=["audit", "gatekeeper"], default="audit")
    parser.add_argument("--brand-truth", default="", help="Optional path to BRAND_TRUTH.md")
    parser.add_argument("--draft-plan", default="", help="Required in gatekeeper mode: path to draft MASTER_GROWTH_PLAN.md")
    parser.add_argument("--aso-json", default="", help="Optional path to aso_draft.json")
    parser.add_argument("--out", required=True, help="Output Markdown bundle path")
    args = parser.parse_args()

    if args.mode == "gatekeeper" and not args.draft_plan:
        print("Error: --draft-plan is required when --mode gatekeeper.", file=sys.stderr)
        return 2

    skill_root = Path(__file__).resolve().parent.parent
    bundle_text, est_tokens = build_bundle(
        skill_root=skill_root,
        profile_path=Path(args.profile),
        evidence_dir=Path(args.evidence_dir),
        mode=args.mode,
        brand_truth=args.brand_truth,
        draft_plan=args.draft_plan,
        aso_json=args.aso_json,
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(bundle_text, encoding="utf-8")
    print(f"[pack_for_chat] Wrote {args.mode} bundle ({out_path.stat().st_size} bytes, ~{est_tokens:,} tokens) to {out_path}")
    if est_tokens > TOKEN_WARN_THRESHOLD:
        print(
            f"[pack_for_chat] WARN: Estimated bundle size (~{est_tokens:,} tokens) exceeds {TOKEN_WARN_THRESHOLD:,} tokens. "
            "Consider trimming large raw snapshots or splitting evidence files.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
