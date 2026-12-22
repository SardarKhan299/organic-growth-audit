"""Unit & Prompt-0/Prompt-3 offline fixture tests for scripts/collect_web.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import collect_web  # noqa: E402
from rules import load_rules  # noqa: E402


def _resp(url: str, status: int = 200, body: str = "", content_type: str = "text/html", ok: bool = True, err: str | None = None) -> dict:
    return {
        "ok": ok,
        "requested_url": url,
        "final_url": url if ok else None,
        "redirect_hops": 0,
        "redirect_chain": [],
        "status_code": status if ok else None,
        "content_type": content_type,
        "server": "",
        "cache_control": "",
        "x_robots_tag": "",
        "hsts": "",
        "byte_length": len(body.encode("utf-8")),
        "body": body,
        "error": err,
    }


class TestCollectWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rules = load_rules()

    def test_spa_shell_zero_links_and_generic_store_links(self) -> None:
        spa_html = "<html><head><title>App</title></head><body><div id='root'></div><script src='/app.js'></script></body></html>"
        insp = collect_web.inspect_html_body(_resp("https://example.test/", body=spa_html))
        self.assertEqual(insp["raw_visible_word_count"], 0)
        self.assertEqual(insp["ssr_internal_link_count"], 0)

        generic_html = (
            "<html><head><title>MyApp</title></head><body><h1>MyApp</h1>"
            "<a href='https://apps.apple.com/'>Download iOS</a>"
            "<a href='https://play.google.com/store'>Download Android</a></body></html>"
        )
        g_insp = collect_web.inspect_html_body(_resp("https://example.test/", body=generic_html))
        broken = [s for s in g_insp["store_links"] if not s["has_app_id"]]
        self.assertGreaterEqual(len(broken), 2)

    def test_robots_blocks_gptbot_allows_oai_searchbot(self) -> None:
        robots_txt = (
            "User-agent: *\nAllow: /\n\n"
            "User-agent: GPTBot\nDisallow: /\n\n"
            "User-agent: OAI-SearchBot\nAllow: /\n"
        )
        matrix = collect_web.parse_robots_per_agent(robots_txt, "https://example.test", ["/"], self.rules)
        self.assertTrue(matrix["Googlebot"]["can_fetch"]["/"])
        self.assertTrue(matrix["Bingbot"]["can_fetch"]["/"])
        self.assertTrue(matrix["OAI-SearchBot"]["can_fetch"]["/"])
        self.assertFalse(matrix["GPTBot"]["can_fetch"]["/"])

    def test_sitemap_contains_noindex_url_flagged(self) -> None:
        home_html = "<html><head><title>Home Page Title</title><link rel='canonical' href='https://example.test/'/></head><body><h1>Welcome Home</h1><p>Useful visible text for indexing.</p></body></html>"
        hidden_html = "<html><head><title>Hidden</title><meta name='robots' content='noindex'/></head><body><p>Hidden page</p></body></html>"
        responses = {
            "https://example.test/": _resp("https://example.test/", body=home_html),
            "https://example.test/robots.txt": _resp("https://example.test/robots.txt", body="User-agent: *\nAllow: /\n", content_type="text/plain"),
            "https://example.test/sitemap.xml": _resp("https://example.test/sitemap.xml", body="<urlset><url><loc>https://example.test/hidden</loc></url></urlset>", content_type="application/xml"),
            "https://example.test/hidden": _resp("https://example.test/hidden", body=hidden_html),
        }

        def fake_fetch(url: str, timeout: int = 15, user_agent: str = ""):
            return responses.get(url, _resp(url, status=404, body="Not Found", content_type="text/plain", err="HTTP 404"))

        with mock.patch.object(collect_web, "fetch_url", side_effect=fake_fetch), \
             mock.patch.object(collect_web, "capture_rendered_dom", return_value={"status": "NOT_ASSESSED"}):
            payload, code = collect_web.collect_web_evidence("https://example.test", self.rules, run_bot_checks=False)

        self.assertEqual(code, 0)
        self.assertEqual(payload["evidence_status"], "VERIFIED_CURRENT")
        flag_codes = [f["code"] for f in payload["auto_flags"]]
        self.assertIn("SITEMAP_NOINDEX_URL", flag_codes)
        for flag in payload["auto_flags"]:
            self.assertIn("closure_command", flag)

    # Prompt 0 Regression #11 (Web collector)
    def test_total_network_failure_returns_unknown_and_exit_3(self) -> None:
        def failing_fetch(url: str, timeout: int = 15, user_agent: str = ""):
            return _resp(url, ok=False, err="Connection refused (simulated)")

        with mock.patch.object(collect_web, "fetch_url", side_effect=failing_fetch), \
             mock.patch.object(collect_web, "capture_rendered_dom", return_value={"status": "NOT_ASSESSED"}):
            payload, code = collect_web.collect_web_evidence("https://example.test", self.rules)

        self.assertEqual(code, 3)
        self.assertEqual(payload["evidence_status"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
