"""Offline unit tests for scripts/check_network.py, ingest_agent_fetch.py, and pack_for_chat.py (Prompt 7)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import check_network  # noqa: E402
import ingest_agent_fetch  # noqa: E402
import pack_for_chat  # noqa: E402


class TestNetworkIngestAndPack(unittest.TestCase):
    def test_check_network_all_reachable_exits_0(self) -> None:
        payload, code = check_network.check_required_hosts(
            website_url="https://example.test",
            opener=lambda _url, _to: (True, 200, "reachable"),
        )
        self.assertEqual(code, 0)
        self.assertTrue(payload["all_reachable"])
        self.assertEqual(len(payload["hosts"]), 6)

    def test_check_network_one_blocked_exits_3(self) -> None:
        def fake_opener(url: str, _to: int):
            if "play.google.com" in url:
                return False, None, "blocked (ECONNREFUSED)"
            return True, 200, "reachable"

        payload, code = check_network.check_required_hosts(website_url="https://example.test", opener=fake_opener)
        self.assertEqual(code, 3)
        self.assertEqual(payload["blocked_hosts"], ["play.google.com"])

    def test_ingest_agent_fetch_marks_verified_with_agent_source_and_not_assessed_headers(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fetch_dir = Path(td) / "agent_fetch" / "example.test"
            fetch_dir.mkdir(parents=True)
            (fetch_dir / "home.md").write_text(
                "URL: https://example.test/\n"
                "Fetched: 2026-12-22T10:00:00Z\n\n"
                "# ExampleApp\n\n"
                "ExampleApp tracks weekly bills for busy households. Contact help@example.test.\n"
                "Download on https://apps.apple.com/us/app/id123456789\n",
                encoding="utf-8",
            )
            out_dir = Path(td) / "evidence"
            summary = ingest_agent_fetch.ingest_directory(Path(td) / "agent_fetch", out_dir)
            self.assertEqual(summary["web_pages"], 1)
            web_ev = json.loads((out_dir / "web_evidence.json").read_text(encoding="utf-8"))
            self.assertEqual(web_ev["evidence_status"], "VERIFIED_CURRENT")
            self.assertEqual(web_ev["source"], "agent web fetch")
            self.assertEqual(web_ev["homepage"]["headers"], "NOT_ASSESSED")
            self.assertEqual(web_ev["robots_txt"]["status"], "NOT_ASSESSED")

    def test_pack_for_chat_includes_only_matching_archetype_and_strips_cli_in_audit(self) -> None:
        demo_profile = SKILL_ROOT / "examples" / "demo-app" / "profile.yaml"
        demo_plan = SKILL_ROOT / "examples" / "demo-app" / "SAMPLE_MASTER_GROWTH_PLAN.md"
        with tempfile.TemporaryDirectory() as td:
            ev_dir = Path(td) / "evidence"
            ev_dir.mkdir()
            audit_bundle, audit_tokens = pack_for_chat.build_bundle(
                skill_root=SKILL_ROOT,
                profile_path=demo_profile,
                evidence_dir=ev_dir,
                mode="audit",
            )
            self.assertIn("`b2c_mobile_app`", audit_bundle)
            self.assertNotIn("### A. `two_sided_marketplace`", audit_bundle)
            self.assertNotIn("```bash\npython3 scripts/collect_web.py", audit_bundle)
            self.assertGreater(audit_tokens, 100)

            gk_bundle, _ = pack_for_chat.build_bundle(
                skill_root=SKILL_ROOT,
                profile_path=demo_profile,
                evidence_dir=ev_dir,
                mode="gatekeeper",
                draft_plan=str(demo_plan),
            )
            self.assertIn("22-Point", gk_bundle)
            self.assertIn("Output Templates", gk_bundle)
            self.assertIn("Matched Archetype", gk_bundle)


if __name__ == "__main__":
    unittest.main()
