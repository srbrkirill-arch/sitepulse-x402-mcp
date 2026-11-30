import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from auditor import analyze_robots_txt, analyze_security_headers, analyze_seo_html  # noqa: E402
from server import handle_mcp_request  # noqa: E402
from x402_paywall import (  # noqa: E402
    X402Config,
    build_402_challenge,
    encode_b64_json,
    verify_payment_with_facilitator,
)


class SitePulseTests(unittest.TestCase):
    def test_analyze_seo_html_detects_missing_and_valid_elements(self) -> None:
        html = """
        <html lang="en">
        <head>
          <title>SitePulse - Automated Technical SEO & Security Audits</title>
          <meta name="description" content="Run instant technical SEO, OpenGraph, JSON-LD, and security header checks from any AI agent or CI pipeline.">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <link rel="canonical" href="https://example.com/">
          <meta property="og:title" content="SitePulse">
          <meta property="og:description" content="SEO audit">
          <meta property="og:image" content="https://example.com/og.png">
          <script type="application/ld+json">{"@context":"https://schema.org","@type":"SoftwareApplication"}</script>
        </head>
        <body>
          <h1>Technical SEO Audit</h1>
          <img src="/a.png" alt="Dashboard preview">
          <img src="/b.png">
        </body>
        </html>
        """
        res = analyze_seo_html(html, "https://example.com/")
        self.assertGreaterEqual(res["score"], 90)
        self.assertEqual(res["images"], {"total": 2, "missing_alt": 1})
        self.assertEqual(res["jsonld"], {"valid": 1, "invalid": 0})

    def test_svg_nested_title_ignored(self) -> None:
        html = """
        <html lang="en"><head><title>Main Page Title - Product Name</title></head>
        <body><h1>Main</h1><svg><title>Icon Title</title></svg></body></html>
        """
        res = analyze_seo_html(html, "https://example.com/")
        self.assertEqual(res["title"], "Main Page Title - Product Name")

    def test_analyze_security_headers_scores_correctly(self) -> None:
        headers = {
            "Strict-Transport-Security": "max-age=31536000",
            "Content-Security-Policy": "default-src 'self'",
            "X-Content-Type-Options": "nosniff",
            "Server": "nginx/1.25",
        }
        res = analyze_security_headers(headers, "https://example.com")
        self.assertEqual(res["score"], 65)
        self.assertIn("server", res["exposed_tech_headers"])
        self.assertGreater(len(res["recommendations"]), 0)

    def test_analyze_robots_txt_parses_ai_bots(self) -> None:
        robots = """
        User-agent: GPTBot
        Disallow: /private/
        User-agent: *
        Allow: /
        Sitemap: https://example.com/sitemap.xml
        """
        parsed = analyze_robots_txt(robots)
        self.assertEqual(parsed["sitemaps"], ["https://example.com/sitemap.xml"])
        self.assertIn("GPTBot", parsed["ai_crawler_policies"])

    def test_mcp_initialize_and_tools_list(self) -> None:
        init_resp = handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "sitepulse-audit-mcp")
        tools_resp = handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools_resp["result"]["tools"]]
        self.assertEqual(
            names,
            ["audit_seo_and_meta", "audit_security_headers", "audit_robots_and_sitemap"],
        )

    def test_x402_paywall_challenge_and_api_key(self) -> None:
        cfg = X402Config(pay_to_address="0x1111111111111111111111111111111111111111", price_usdc="0.02")
        challenge = build_402_challenge("https://api.test/audit/seo", cfg)
        self.assertEqual(challenge["x402Version"], 2)
        self.assertEqual(challenge["accepts"][0]["network"], "eip155:8453")
        self.assertEqual(challenge["accepts"][0]["amount"], "20000")

        ok_key, _, reason_key = verify_payment_with_facilitator({"X-API-Key": "secret123"}, cfg, api_key="secret123")
        self.assertTrue(ok_key)
        self.assertEqual(reason_key, "api_key")

        fake_sig = encode_b64_json({"x402Version": 2, "payload": {"signature": "0xfake"}})
        ok_fake, _, _ = verify_payment_with_facilitator(
            {"PAYMENT-SIGNATURE": fake_sig},
            cfg,
            post_fn=lambda _u, _b: (400, {"isValid": False, "invalidReason": "invalid_payload"}),
        )
        self.assertFalse(ok_fake)

        ok_real, body_real, _ = verify_payment_with_facilitator(
            {"PAYMENT-SIGNATURE": fake_sig},
            cfg,
            post_fn=lambda _u, _b: (200, {"isValid": True}),
        )
        self.assertTrue(ok_real)
        self.assertIsNotNone(body_real)


if __name__ == "__main__":
    unittest.main()
