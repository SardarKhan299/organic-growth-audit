#!/usr/bin/env python3
"""Zero-API Web Chat bundler for ChatGPT, Claude.ai, or Gemini Web UI.

Packs this skill's rules + references + per-project profile + live collected
evidence into a single clean Markdown file so ANY LLM web chat can run either:
- --mode audit       (draft the full v4.1-grade plan from live evidence)
- --mode gatekeeper  (independent 15-point QA pass on a second LLM)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def read_if_exists(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.exists() else None


def section(title: str, content: str, fence: str = "") -> str:
    if fence:
        return f"\n---\n\n## {title}\n\n```{fence}\n{content.strip()}\n```\n"
    return f"\n---\n\n## {title}\n\n{content.strip()}\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Pack skill + live evidence for any Web Chat LLM.")
    parser.add_argument("--profile", required=True, help="Path to per-project profile.yaml")
    parser.add_argument("--evidence-dir", required=True, help="Directory containing web_evidence.json / store_evidence.json")
    parser.add_argument("--mode", choices=["audit", "gatekeeper"], default="audit")
    parser.add_argument("--brand-truth", default="", help="Optional path to BRAND_TRUTH.md")
    parser.add_argument("--draft-plan", default="", help="Required in gatekeeper mode: path to draft MASTER_GROWTH_PLAN.md")
    parser.add_argument("--aso-json", default="", help="Optional path to aso_draft.json (gatekeeper mode)")
    parser.add_argument("--out", required=True, help="Output Markdown bundle path")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    refs = skill_root / "references"

    if args.mode == "gatekeeper" and not args.draft_plan:
        print("Error: --draft-plan is required when --mode gatekeeper.", file=sys.stderr)
        return 2

    parts: list[str] = []
    if args.mode == "audit":
        parts.append(
            "# Organic Growth Audit Prompt Bundle (LLM-Agnostic)\n\n"
            "Follow the instructions, governance rules, platform rules, archetype module, and output templates below.\n"
            "Use ONLY the live evidence and project profile attached. Tag every factual claim with one of the 8 evidence statuses.\n"
        )
        parts.append(section("Skill Instructions (SKILL.md)", (skill_root / "SKILL.md").read_text(encoding="utf-8")))
        parts.append(section("Growth Governance", (refs / "growth-governance.md").read_text(encoding="utf-8")))
        parts.append(section("Business-Model Archetypes", (refs / "archetypes.md").read_text(encoding="utf-8")))
        parts.append(section("Output Templates", (refs / "output_templates.md").read_text(encoding="utf-8")))
    else:
        parts.append(
            "# Independent QA Gatekeeper Audit Bundle (Run in a Fresh Chat / 2nd LLM)\n\n"
            "Execute the 15-Point Gatekeeper Checklist strictly against the attached Draft Plan and raw Live Evidence.\n"
            "Emit PASS or FAIL — REVISION REQUIRED with exact line/section citations.\n"
        )
        parts.append(section("Gatekeeper Checklist", (refs / "gatekeeper_checklist.md").read_text(encoding="utf-8")))
        parts.append(section("Growth Governance", (refs / "growth-governance.md").read_text(encoding="utf-8")))

    parts.append(section("Live Platform Rules (platform_rules.json)", (refs / "platform_rules.json").read_text(encoding="utf-8"), fence="json"))
    parts.append(section("Per-Project Profile (profile.yaml)", Path(args.profile).read_text(encoding="utf-8"), fence="yaml"))

    if args.brand_truth:
        bt = read_if_exists(Path(args.brand_truth))
        if bt:
            parts.append(section("Signed Brand Truth (BRAND_TRUTH.md)", bt))

    ev_dir = Path(args.evidence_dir)
    for ev_file in sorted(ev_dir.glob("*.json")):
        parts.append(section(f"Live Evidence: {ev_file.name}", ev_file.read_text(encoding="utf-8"), fence="json"))

    if args.mode == "gatekeeper":
        parts.append(section("Draft Plan Under Review", Path(args.draft_plan).read_text(encoding="utf-8")))
        if args.aso_json:
            aso_text = read_if_exists(Path(args.aso_json))
            if aso_text:
                parts.append(section("Draft ASO JSON Under Review", aso_text, fence="json"))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(parts).strip() + "\n", encoding="utf-8")
    print(f"[pack_for_chat] Wrote {args.mode} bundle ({out_path.stat().st_size} bytes) to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
