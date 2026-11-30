"""SitePulse Audit MCP Server, CLI, and x402 Pay-Per-Call HTTP Server.

Zero external dependencies (Python 3.10+ stdlib).
Modes:
  1) MCP stdio server:  python server.py
  2) CLI audit tool:    python server.py --cli seo https://example.com
  3) HTTP x402 API:     python server.py --http 8787
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from auditor import audit_crawlability, audit_security, audit_seo
from x402_paywall import (
    X402Config,
    build_402_challenge,
    encode_b64_json,
    settle_payment_with_facilitator,
    verify_payment_with_facilitator,
)

TOOLS = [
    {
        "name": "audit_seo_and_meta",
        "description": "Audit a URL for title, meta description, H1s, canonical, OpenGraph, image alt text, and JSON-LD.",
        "annotations": {"title": "Audit SEO & Meta", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
        "inputSchema": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Full HTTP/HTTPS URL to audit"}},
            "required": ["url"],
        },
    },
    {
        "name": "audit_security_headers",
        "description": "Inspect HTTP security headers (HSTS, CSP, X-Frame-Options, Referrer-Policy, Permissions-Policy) and leaked banners.",
        "annotations": {"title": "Audit Security Headers", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
        "inputSchema": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Full HTTP/HTTPS URL to inspect"}},
            "required": ["url"],
        },
    },
    {
        "name": "audit_robots_and_sitemap",
        "description": "Check /robots.txt, AI crawler rules (GPTBot, ClaudeBot), and /sitemap.xml URL counts.",
        "annotations": {"title": "Audit Robots & Sitemap", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
        "inputSchema": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Root or page URL of target site"}},
            "required": ["url"],
        },
    },
]


def dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    url = str(arguments.get("url", "")).strip()
    if name == "audit_seo_and_meta":
        return audit_seo(url)
    if name == "audit_security_headers":
        return audit_security(url)
    if name == "audit_robots_and_sitemap":
        return audit_crawlability(url)
    raise KeyError(f"Unknown tool: {name}")


def handle_mcp_request(req: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 MCP message."""
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "initialize":
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "sitepulse-audit-mcp", "version": "1.0.0"},
        }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        tool_name = params.get("name", "")
        arguments = params.get("arguments") or {}
        try:
            output = dispatch_tool(tool_name, arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(output, ensure_ascii=False, indent=2)}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "isError": True,
                    "content": [{"type": "text", "text": f"Audit error: {exc}"}],
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_mcp_stdio() -> int:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        resp = handle_mcp_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


def run_http_server(port: int) -> None:
    cfg = X402Config.from_env()
    pro_api_key = os.environ.get("SITEPULSE_API_KEY")

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: dict[str, Any], extra_headers: dict[str, str] | None = None) -> None:
            data = json.dumps(body, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            for k, v in (extra_headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/health":
                self._send(200, {"status": "ok", "service": "sitepulse-audit-mcp", "x402Version": 2, "network": cfg.network})
                return
            if parsed.path not in {"/audit/seo", "/audit/security", "/audit/crawl"}:
                self._send(404, {"error": "Not Found"})
                return

            headers = {k: v for k, v in self.headers.items()}
            ok, settle_body, reason = verify_payment_with_facilitator(headers, cfg, api_key=pro_api_key)
            if not ok:
                challenge = build_402_challenge(self.path, cfg)
                challenge["reason"] = reason
                self._send(402, challenge, {"PAYMENT-REQUIRED": encode_b64_json(challenge)})
                return

            qs = urllib.parse.parse_qs(parsed.query)
            target = (qs.get("url") or [""])[0]
            try:
                tool_map = {
                    "/audit/seo": "audit_seo_and_meta",
                    "/audit/security": "audit_security_headers",
                    "/audit/crawl": "audit_robots_and_sitemap",
                }
                result = dispatch_tool(tool_map[parsed.path], {"url": target})
                extra_headers = {}
                if settle_body is not None:
                    settled, settle_res = settle_payment_with_facilitator(cfg, settle_body)
                    if not settled:
                        self._send(402, {"error": "Settlement failed", "details": settle_res})
                        return
                    extra_headers["PAYMENT-RESPONSE"] = encode_b64_json(settle_res)
                self._send(200, result, extra_headers)
            except Exception as exc:
                self._send(400, {"error": str(exc)})

    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"SitePulse x402 HTTP server listening on http://127.0.0.1:{port}")
    server.serve_forever()


def main() -> int:
    parser = argparse.ArgumentParser(description="SitePulse Audit MCP Server")
    parser.add_argument("--cli", choices=["seo", "security", "crawl"], help="Run single CLI audit")
    parser.add_argument("target", nargs="?", help="Target URL for CLI mode")
    parser.add_argument("--http", type=int, help="Run HTTP x402 server on given port")
    args = parser.parse_args()

    if args.cli:
        if not args.target:
            parser.error("Target URL required with --cli")
        tool_map = {
            "seo": "audit_seo_and_meta",
            "security": "audit_security_headers",
            "crawl": "audit_robots_and_sitemap",
        }
        print(json.dumps(dispatch_tool(tool_map[args.cli], {"url": args.target}), ensure_ascii=False, indent=2))
        return 0

    if args.http:
        run_http_server(args.http)
        return 0

    return run_mcp_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
