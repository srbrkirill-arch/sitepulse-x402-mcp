---
name: sitepulse-x402-audit
description: Run pay-per-call technical SEO, HTTP security header, and robots/sitemap audits via the live SitePulse x402 endpoint on Base USDC.
---

# SitePulse x402 Audit Skill

Use this skill when an agent needs an instant technical SEO, HTTP security header, or AI-crawler audit of a public website and can settle `x402` v2 micro-payments (`$0.02 USDC` on Base `eip155:8453`).

## Endpoints

- SEO and metadata: `https://sitepulse-audit-x402.srbrkirill.workers.dev/audit/seo?url={url}`
- HTTP security headers: `https://sitepulse-audit-x402.srbrkirill.workers.dev/audit/security?url={url}`
- Crawlability and AI bots: `https://sitepulse-audit-x402.srbrkirill.workers.dev/audit/crawl?url={url}`
- Health and pricing metadata: `https://sitepulse-audit-x402.srbrkirill.workers.dev/health`

## Protocol flow

1. Send `GET` to the target endpoint.
2. Parse the `402` response body or base64 `PAYMENT-REQUIRED` header (`x402Version: 2`, `eip155:8453`, `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`).
3. Sign the exact-amount EIP-3009 USDC authorization and resend with `PAYMENT-SIGNATURE`.
4. Read the audit JSON and settlement receipt in `PAYMENT-RESPONSE`.
