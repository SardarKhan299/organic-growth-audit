"""PDF export (Prompt 0 #12), demo honesty (Prompt 10), and generic skill hygiene tests."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import export_pdf  # noqa: E402
import lint_deliverables as linter  # noqa: E402
from rules import load_rules  # noqa: E402


class TestPdfExportAndDemoHonesty(unittest.TestCase):
    # Prompt 0 Regression #12
    def test_pdf_export_strips_mermaid_and_github_callout_tags(self) -> None:
        if not export_pdf.find_browser_binary():
            self.skipTest("No Chrome/Chromium binary found for PDF export test.")

        md_sample = (
            "# PDF Verification Test\n\n"
            "> [!NOTE]\n"
            "> Important boxed callout body text.\n\n"
            "```mermaid\n"
            "flowchart TD\n"
            "    A[Start] --> B[End]\n"
            "```\n\n"
            "| Col A | Col B |\n"
            "|---|---|\n"
            "| Value 1 | Value 2 |\n"
        )
        with tempfile.TemporaryDirectory() as td:
            in_md = Path(td) / "sample.md"
            out_pdf = Path(td) / "sample.pdf"
            in_md.write_text(md_sample, encoding="utf-8")

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SKILL_ROOT / "scripts" / "export_pdf.py"),
                    "--input", str(in_md),
                    "--out", str(out_pdf),
                    "--gatekeeper-status", "PASSED",
                    "--blocks", "0",
                    "--warns", "0",
                ],
                capture_output=True,
                text=True,
                timeout=90,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            self.assertTrue(out_pdf.exists())
            extracted, _ = export_pdf.extract_pdf_text(out_pdf)
            self.assertNotIn("flowchart TD", extracted)
            self.assertNotIn("[!NOTE]", extracted)
            self.assertEqual(export_pdf.check_pdf_text_artifacts(extracted), [])

    # Prompt 10 item 5: Demo contains NO VERIFIED_* status unless backed by evidence files
    def test_demo_plan_has_no_unbacked_verified_status_and_passes_linter(self) -> None:
        demo_dir = SKILL_ROOT / "examples" / "demo-app"
        demo_md = demo_dir / "SAMPLE_MASTER_GROWTH_PLAN.md"
        text = demo_md.read_text(encoding="utf-8")
        has_evidence = (demo_dir / "evidence").exists() and any((demo_dir / "evidence").glob("*.json"))
        if not has_evidence:
            self.assertIsNone(
                re.search(r"\bVERIFIED_(?:CURRENT|AT_DATE)\b", text),
                "Fictional demo without live evidence JSON files must not contain VERIFIED_* statuses.",
            )
        rules = load_rules()
        errors: list[str] = []
        warnings: list[str] = []
        linter.lint_plan_markdown(text, rules, errors, warnings, require_v41_sections=True)
        self.assertEqual(errors, [], f"Demo plan failed v4.1 lint: {errors}")

    def test_generic_skill_files_have_no_froy_or_local_path_leakage(self) -> None:
        checked_paths = [
            SKILL_ROOT / "SKILL.md",
            *sorted((SKILL_ROOT / "references").glob("*")),
            *sorted((SKILL_ROOT / "scripts").glob("*.py")),
        ]
        for p in checked_paths:
            if not p.is_file():
                continue
            content = p.read_text(encoding="utf-8")
            self.assertNotIn("Did the meetup happen?", content, f"FROY leftover in {p.name}")
            self.assertNotRegex(content, r"/Users/[A-Za-z0-9_.-]+/", f"Personal local path leaked in {p.name}")


if __name__ == "__main__":
    unittest.main()
