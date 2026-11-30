# Kirill x402 API Hub & MCP Bridge

Open-source Model Context Protocol (MCP) client and skill connecting AI agents to 20 live `x402` v2 endpoints on Base mainnet USDC (`eip155:8453`), with zero API keys or subscriptions required.

## Live x402 endpoints & discovery

- Hub catalog and health: https://kirill-x402-api-hub.srbrkirill.workers.dev/health
- Remote Streamable HTTP MCP: https://kirill-x402-api-hub.srbrkirill.workers.dev/mcp
- Official MCP Registry: https://registry.modelcontextprotocol.io/v0/servers?search=sitepulse-x402-mcp
- x402scan Explorer (20 resources): https://www.x402scan.com/server/be7af0a2-a824-4805-83c1-2f37100d1cbb
- OpenAPI 3.1 spec: https://kirill-x402-api-hub.srbrkirill.workers.dev/openapi.json
- Agent discovery (`llms.txt`): https://kirill-x402-api-hub.srbrkirill.workers.dev/llms.txt
- Legacy SitePulse mirror: https://sitepulse-audit-x402.srbrkirill.workers.dev/health

### Popular endpoints ($0.01 to $0.02 USDC)

- `/v1/read/markdown?url=...` converts any public webpage to clean Markdown while keeping code blocks and links.
- `/v1/extract/contacts?url=...` pulls emails, LinkedIn, X, GitHub, Telegram, and Discord links.
- `/v1/extract/schema?url=...` extracts OpenGraph, Twitter Cards, JSON-LD, and RSS/Atom feeds.
- `/v1/audit/seo?url=...` runs technical SEO checks and returns a 0-100 score.
- `/v1/audit/security?url=...` inspects HSTS, CSP, X-Frame-Options, Referrer-Policy, and Permissions-Policy.
- `/v1/audit/crawl?url=...` checks `/robots.txt`, AI bot rules (`GPTBot`, `ClaudeBot`, `PerplexityBot`), and `/sitemap.xml`.
- `/v1/audit/dns?domain=...` checks SPF, DMARC, MX, and CAA records over Cloudflare DoH.
- `/v1/crypto/token-price?id=solana` fetches live USD price and 24h change.
- `/v1/crypto/dex-pair?address=...` reads live DEX liquidity, volume, FDV, and buy/sell counts.
- `/v1/network/redirect-trace?url=...` traces HTTP redirects safely up to 10 hops.

### Niche endpoints ($0.05 to $0.08 USDC)

- `/v1/niche/ai-text-audit?text=...` detects AI writing tells and returns concrete edits.
- `/v1/niche/prompt-injection-scan?url=...` scans untrusted pages or text for indirect prompt-injection patterns and zero-width characters.
- `/v1/niche/json-to-schema?json=...` compiles raw JSON into TypeScript, Zod, and JSON Schema Draft-2020-12.
- `/v1/niche/llms-txt-audit?url=...` scores AI-agent readiness (`/llms.txt`, `/.well-known/agent.json`, AI crawlers).
- `/v1/niche/x402-probe?target=...` validates x402 v2 and Base USDC compliance for any endpoint.
- `/v1/niche/token-risk-check?address=...` scores DEX liquidity and token risk heuristics.
- `/v1/niche/cron-schedule-eval?expr=...` parses 5-field Cron expressions and calculates the next 10 UTC runs.
- `/v1/niche/github-bounty-check?url=...` inspects a GitHub issue for repo activity, reward amount, and prompt-injection traps.
- `/v1/niche/email-auth-deep?domain=...` audits RFC 7208 recursive SPF lookup counts (against the 10-lookup limit), DMARC policy, and MTA-STS.
- `/v1/niche/rss-atom-normalize?url=...` normalizes RSS 2.0, Atom, and JSON Feed sources into uniform JSON.

## Connect via Remote MCP (Streamable HTTP)

Add this entry to Claude Desktop, Cursor, or any Streamable HTTP MCP client (`initialize` and `tools/list` require no API key):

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

## Run the local MCP stdio bridge

```bash
python mcp_bridge.py
```

Set `X402_PAYMENT_SIGNATURE` in your environment when forwarding a pre-signed header, or let an x402-capable wallet settle directly against any endpoint URL above.

## More tools and storefront

[srbrkirill-arch.github.io](https://srbrkirill-arch.github.io/)
