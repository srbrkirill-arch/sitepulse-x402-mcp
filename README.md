# SitePulse Audit MCP Server (with x402 API Bridge)

[![Kirill x402 API Hub MCP connector](https://glama.ai/mcp/connectors/dev.workers.srbrkirill.kirill-x402-api-hub/kirill-x402-api-hub-mcp/badges/score.svg)](https://glama.ai/mcp/connectors/dev.workers.srbrkirill.kirill-x402-api-hub/kirill-x402-api-hub-mcp)

Standalone, zero-dependency Python 3.10+ Model Context Protocol (MCP) server for technical SEO, HTTP security header, and AI-crawler (`robots.txt` / `sitemap.xml`) audits. It runs locally over `stdio` or as a local HTTP server with optional `x402` Base USDC paywall support (`server.py`), and also ships an optional bridge client (`mcp_bridge.py`) and agent skill (`SKILL.md`) for connecting to 20 hosted endpoints.

## Local MCP server tools (runs directly from source)

- `audit_seo_and_meta`: checks title, meta description, H1 tags, canonical link, OpenGraph metadata, image alt coverage, and JSON-LD blocks, returning a 0-100 score.
- `audit_security_headers`: inspects HSTS, CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, and leaked server banners.
- `audit_robots_and_sitemap`: parses `/robots.txt` rules for `GPTBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, and counts URLs in `/sitemap.xml`.

## Run locally from source (stdio MCP)

```bash
python server.py
```

Or run inside Docker:

```bash
docker build -t sitepulse-x402-mcp .
docker run -i --rm sitepulse-x402-mcp
```

MCP client configuration for Claude Desktop, Cursor, or Antigravity:

```json
{
  "mcpServers": {
    "sitepulse-audit": {
      "command": "python",
      "args": ["/absolute/path/to/sitepulse-x402-mcp/server.py"]
    }
  }
}
```

### Local CLI & x402 HTTP modes

```bash
python server.py --cli seo https://example.com
python server.py --cli security https://example.com
python server.py --cli crawl https://example.com

# Optional local x402 pay-per-call HTTP server
export X402_PAY_TO=0x491fa9497e33e8513430755626b31ecb4802987e
export X402_PRICE_USDC=0.02
python server.py --http 8787
```

## Optional hosted Streamable HTTP MCP & bridge

For 17 additional niche tools (prompt-injection scan, AI-writing tells, recursive SPF/DMARC lookup audit, JSON-to-Zod schema compiler, DEX liquidity risk) without running local Python for each route, connect to our remote Streamable HTTP MCP endpoint or run the bridge:

```json
{
  "mcpServers": {
    "kirill-x402-api-hub": {
      "type": "streamable-http",
      "url": "https://kirill-x402-api-hub.srbrkirill.workers.dev/mcp"
    }
  }
}
```

- Hub catalog: https://kirill-x402-api-hub.srbrkirill.workers.dev/health
- x402scan Explorer: https://www.x402scan.com/server/be7af0a2-a824-4805-83c1-2f37100d1cbb
- Official MCP Registry: https://registry.modelcontextprotocol.io/v0/servers?search=sitepulse-x402-mcp
- Storefront: https://srbrkirill-arch.github.io/
