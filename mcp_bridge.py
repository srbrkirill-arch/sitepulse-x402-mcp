"""Stdlib MCP stdio bridge to the live SitePulse x402 Worker API."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "https://sitepulse-audit-x402.srbrkirill.workers.dev"

TOOLS = [
    {
        "name": "sitepulse_x402_call",
        "description": "Call the live SitePulse x402 API (seo, security, or crawl). Returns audit JSON on 200 or the x402 payment challenge on 402.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "audit_type": {"type": "string", "enum": ["seo", "security", "crawl"]},
                "url": {"type": "string"},
                "payment_signature": {"type": "string", "description": "Optional base64 PAYMENT-SIGNATURE header"},
            },
            "required": ["audit_type", "url"],
        },
    }
]


def call_sitepulse(
    audit_type: str,
    target_url: str,
    payment_signature: str | None = None,
    base_url: str = DEFAULT_BASE_URL,
) -> dict[str, Any]:
    if audit_type not in {"seo", "security", "crawl"}:
        raise ValueError("audit_type must be seo, security, or crawl")
    endpoint = f"{base_url.rstrip('/')}/audit/{audit_type}?{urllib.parse.urlencode({'url': target_url})}"
    headers = {"Accept": "application/json", "User-Agent": "sitepulse-x402-mcp-client/1.0"}
    sig = payment_signature or os.environ.get("X402_PAYMENT_SIGNATURE")
    if sig:
        headers["PAYMENT-SIGNATURE"] = sig.strip()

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
                "serverInfo": {"name": "sitepulse-x402-mcp-client", "version": "1.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        args = params.get("arguments") or {}
        try:
            res = call_sitepulse(
                args.get("audit_type", ""),
                args.get("url", ""),
                args.get("payment_signature"),
            )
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
