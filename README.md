# SitePulse Audit x402 MCP Client

Lightweight Model Context Protocol (MCP) client and skill for calling the live [SitePulse x402 API](https://sitepulse-audit-x402.srbrkirill.workers.dev/health) over Base USDC (`eip155:8453`, `$0.02 USDC` per call, no account or API key required).

## Available endpoints

- `GET https://sitepulse-audit-x402.srbrkirill.workers.dev/audit/seo?url=<target>` checks `<title>`, meta description, `<h1>`, canonical URL, OpenGraph, image `alt` coverage, and JSON-LD.
- `GET https://sitepulse-audit-x402.srbrkirill.workers.dev/audit/security?url=<target>` scores HSTS, CSP, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, and exposed server headers.
- `GET https://sitepulse-audit-x402.srbrkirill.workers.dev/audit/crawl?url=<target>` inspects `/robots.txt`, AI crawler rules (`GPTBot`, `ClaudeBot`, `PerplexityBot`), and `/sitemap.xml` URL counts.

## Payment model

Every audit route implements `x402` v2 (`scheme: "exact"`, `network: "eip155:8453"`, `USD Coin`). Call any route without a payment header to receive the `402 Payment Required` challenge and `PAYMENT-REQUIRED` header, sign the Base USDC transfer for `$0.02`, and retry with `PAYMENT-SIGNATURE`.

## Run the local MCP stdio bridge

```bash
python mcp_bridge.py
```

Set `X402_PAYMENT_SIGNATURE` in your environment when passing a pre-signed header, or let your x402-aware agent wallet handle the `402` challenge directly against the Worker URL.

## Storefront and custom audits

More tools and direct USDC settlement details: [srbrkirill-arch.github.io](https://srbrkirill-arch.github.io/)
