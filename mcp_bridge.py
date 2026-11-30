"""Stdlib MCP stdio bridge to Kirill x402 API Hub (20 live Base USDC endpoints)."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "https://kirill-x402-api-hub.srbrkirill.workers.dev"

ALLOWED_ROUTES = {
    "/v1/read/markdown",
    "/v1/extract/contacts",
    "/v1/extract/schema",
    "/v1/audit/seo",
    "/v1/audit/security",
    "/v1/audit/crawl",
    "/v1/audit/dns",
    "/v1/crypto/token-price",
    "/v1/crypto/dex-pair",
    "/v1/network/redirect-trace",
    "/v1/niche/ai-text-audit",
    "/v1/niche/prompt-injection-scan",
    "/v1/niche/json-to-schema",
    "/v1/niche/llms-txt-audit",
    "/v1/niche/x402-probe",
    "/v1/niche/token-risk-check",
    "/v1/niche/cron-schedule-eval",
    "/v1/niche/github-bounty-check",
    "/v1/niche/email-auth-deep",
    "/v1/niche/rss-atom-normalize",
    "/v1/sales/pricing-page-extract",
    "/v1/sales/careers-intent-scan",
    "/v1/sales/tech-stack-detect",
    "/v1/sales/trust-security-signals",
    "/v1/sales/obfuscated-contact-decode",
    "/v1/sales/b2b-lead-dedupe-normalize",
    "/v1/sales/changelog-freshness",
    "/v1/parse/html-tables-json",
    "/v1/parse/sitemap-tree-extract",
    "/v1/parse/ics-calendar-json",
    "/v1/parse/dirty-csv-repair",
    "/v1/parse/xml-soap-json",
    "/v1/parse/nav-hierarchy",
    "/v1/parse/microdata-rdfa-extract",
    "/v1/dev/curl-to-code",
    "/v1/dev/openapi-breaking-diff",
    "/v1/dev/webhook-payload-inspect",
    "/v1/dev/env-secret-lint",
    "/v1/dev/jwt-saml-inspect",
    "/v1/dev/security-txt-audit",
}

TOOLS = [
    {
        "name": "x402_hub_catalog",
        "description": "Fetch live list, pricing, and schemas for all 40 x402 Base USDC endpoints.",
        "annotations": {"title": "Fetch x402 Catalog", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "x402_hub_call",
        "description": "Call any of the 40 paid routes on Kirill x402 API Hub. Returns JSON on 200 or x402 payment challenge on 402.",
        "annotations": {"title": "Call x402 Route", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
        "inputSchema": {
            "type": "object",
            "properties": {
                "route": {"type": "string", "enum": sorted(ALLOWED_ROUTES), "description": "Target x402 endpoint path on Kirill API Hub."},
                "params": {"type": "object", "description": "Query parameters such as {url: '...'} or {domain: '...'}."},
                "payment_signature": {"type": "string", "description": "Optional base64 PAYMENT-SIGNATURE header for paid execution."},
            },
            "required": ["route"],
        },
    },
]


def _get_json(endpoint: str, extra_headers: dict[str, str] | None = None) -> dict[str, Any]:
    headers = {"Accept": "application/json", "User-Agent": "sitepulse-x402-mcp-client/2.0"}
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(endpoint, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return {"status": resp.status, "body": json.loads(resp.read().decode("utf-8"))}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace") if exc.fp else "{}"
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {"raw": raw}
        return {
            "status": exc.code,
            "payment_required": exc.headers.get("PAYMENT-REQUIRED") if exc.headers else None,
            "body": body,
        }


def call_hub(
    route: str,
    params: dict[str, Any] | None = None,
    payment_signature: str | None = None,
    base_url: str = DEFAULT_BASE_URL,
) -> dict[str, Any]:
    if route not in ALLOWED_ROUTES:
        raise ValueError(f"Unsupported route: {route}")
    query = urllib.parse.urlencode({k: str(v) for k, v in (params or {}).items()})
    endpoint = f"{base_url.rstrip('/')}{route}" + (f"?{query}" if query else "")
    sig = payment_signature or os.environ.get("X402_PAYMENT_SIGNATURE")
    headers = {"PAYMENT-SIGNATURE": sig.strip()} if sig else {}
    return _get_json(endpoint, headers)


def handle_rpc(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "sitepulse-x402-mcp-client", "version": "2.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "x402_hub_catalog":
                res = _get_json(f"{DEFAULT_BASE_URL}/health")
            elif name == "x402_hub_call":
                res = call_hub(args.get("route", ""), args.get("params"), args.get("payment_signature"))
            else:
                raise ValueError(f"Unknown tool: {name}")
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2)}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"isError": True, "content": [{"type": "text", "text": str(exc)}]},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def main() -> int:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        req = json.loads(raw)
        resp = handle_rpc(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
