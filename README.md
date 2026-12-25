# SitePulse Audit MCP Server (with x402 API Bridge)

[![Kirill x402 API Hub MCP connector](https://glama.ai/mcp/connectors/dev.workers.srbrkirill.kirill-x402-api-hub/kirill-x402-api-hub-mcp/badges/score.svg)](https://glama.ai/mcp/connectors/dev.workers.srbrkirill.kirill-x402-api-hub/kirill-x402-api-hub-mcp)
[![Kirill x402 API Hub MCP server](https://mcprush.com/badge/kirill-x402-api-hub-mcp/card.svg)](https://mcprush.com/to/kirill-x402-api-hub-mcp?ref=badge)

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

## Optional hosted Streamable HTTP MCP, 3-Call Free Trial & Instant Pass

For **45 hosted pay-per-call endpoints** (**47 MCP tools**) without running local Python for each route, connect to our remote Streamable HTTP MCP endpoint:

- **Free to try right inside MCP:** Interactive MCP clients (Cursor, Claude Desktop, Glama, etc.) automatically get **3 free read-only calls/day** (or pass `"trial": true` explicitly) — no wallet or API key required.
- **Standard `@x402/mcp` + Multi-Chain USDC (`x402 v1 & v2`):** Supports `_meta["x402/payment"]` (and `_meta["x402/payment-response"]`) as well as `PAYMENT-SIGNATURE` / `X-PAYMENT` across **Base, Arbitrum, Polygon, and Solana** USDC, plus Bitcoin L402.
- **1-Click Prepaid Pass (recommended for Cursor / Claude Desktop / OpenClaw):** Buy an instant `X-Feed-Key` from **$0.10 USDC** (`10` calls) with Rabby/MetaMask at **https://kirill-x402-api-hub.srbrkirill.workers.dev/pass** (or https://srbrkirill-arch.github.io/pass.html) — zero per-call signatures needed.

- **5 USA Deep Data (`/v1/us/*`):** SEC EDGAR filings, USASpending federal contracts, ClinicalTrials.gov v2 pipeline, NY Fed SOFR / US Treasury rates, NHTSA safety recalls (`$0.03–$0.07 USDC`).
- **5 China Deep Data (`/v1/cn/*`):** NBS PMI/Customs/CPI & PBOC LPR, A-Share & Northbound flows, HKEX filings, BIS export controls + SEC 20-F/6-K, UN Comtrade + LEI (`$0.06–$0.07 USDC`).
- **10 Deep Intel (`/v1/intel/*`):** GoPlus + Jupiter/RugCheck token deep security, EVM wallet threat screen, stablecoin peg flows, CISA KEV exploits, OSV.dev supply-chain CVEs, GLEIF KYB/LEI, RDAP/DNSSEC, WordPress M&A, GitHub+HN traction, Global FX (`$0.02–$0.07 USDC`).
- **10 Live Data Feeds + Prepaid Pass (`/v1/feeds/*`):** Hyperliquid funding APR, Polymarket odds/arb gaps, Base & Solana DEX momentum, Composite Market Regime, Regulatory Recalls, Alpha Bundle, 48h Archive, GitHub Bounties, Audit Dataset & free `GET /v1/feeds/preview`.
- **11 Core Utilities + State/Oracle (`/v1/*`):** Prompt-injection & MCP hijack scan, token risk check, AI text audit, SaaS pricing extractor, recursive SPF/DMARC, HTML-to-Markdown, KV memory/cron watcher, Ed25519 oracle attestations.

```json
{
  "mcpServers": {
    "kirill-x402-api-hub": {
      "type": "streamable-http",
      "url": "https://kirill-x402-api-hub.srbrkirill.workers.dev/mcp",
      "headers": {
        "X-Feed-Key": "OPTIONAL_KPASS_FROM_PASS_CHECKOUT"
      }
    }
  }
}
```

### Node.js SDK, CLI, GitHub Action, n8n & ElizaOS Kit

Use our zero-dependency integration kit [`srbrkirill-arch/x402-deep-intel-kit`](https://github.com/srbrkirill-arch/x402-deep-intel-kit) directly via `npx` or in CI/workflows:

```bash
npx github:srbrkirill-arch/x402-deep-intel-kit preview
npx github:srbrkirill-arch/x402-deep-intel-kit call sec-edgar --ticker NVDA --limit 3
```

- **PayAPI Settlement-Verified Listings:** [SitePulse Audit](https://payapi.market/api/sitepulse-website-seo-security-ai-crawler-audit-3a6241f6) | [Market Search (`srbrkirill`)](https://payapi.market/marketplace?q=srbrkirill)
- **Hub Catalog:** https://kirill-x402-api-hub.srbrkirill.workers.dev/health
- **OpenAPI 3.1 (`x-payment-info`):** https://kirill-x402-api-hub.srbrkirill.workers.dev/openapi.json
- **x402scan Explorer:** https://www.x402scan.com/server/be7af0a2-a824-4805-83c1-2f37100d1cbb
- **Official MCP Registry:** https://registry.modelcontextprotocol.io/v0/servers?search=sitepulse-x402-mcp
- **mcprush Listing:** https://mcprush.com/to/kirill-x402-api-hub-mcp?ref=badge
- **Storefront:** https://srbrkirill-arch.github.io/
