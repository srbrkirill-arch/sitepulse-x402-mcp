---
name: sitepulse-x402-audit
description: Call 45 pay-per-call x402 Base USDC endpoints for USA/China deep business data, GoPlus/CISA/OSV security, 10 live alpha feeds, prompt-injection scanning, and web/DNS audits.
---

# Kirill x402 API Hub Skill (`v3.0.0`)

Use this skill when an agent needs live USA/China deep business data, crypto/supply-chain security, real-time alpha feeds, or web/DNS diagnostics settled via `x402` v2 (`$0.01–$0.10 USDC` on Base `eip155:8453`), `X-Feed-Key` Prepaid Pass, or Bitcoin `L402`.

## Discovery

- Catalog JSON (45 endpoints): `https://kirill-x402-api-hub.srbrkirill.workers.dev/health`
- Free Signal Preview: `https://kirill-x402-api-hub.srbrkirill.workers.dev/v1/feeds/preview`
- OpenAPI 3.1 (`x-payment-info` + `x-guidance`): `https://kirill-x402-api-hub.srbrkirill.workers.dev/openapi.json`
- Agent summary: `https://kirill-x402-api-hub.srbrkirill.workers.dev/llms.txt`
- SDK / CLI / GitHub Action / n8n / ElizaOS Kit: `https://github.com/srbrkirill-arch/x402-deep-intel-kit`

## Core Categories

- **5 USA Deep Data (`/v1/us/*`):** `sec-edgar-filings`, `federal-contracts`, `clinical-trials-pipeline`, `treasury-fed-rates`, `nhtsa-vehicle-safety`.
- **5 China Deep Data (`/v1/cn/*`):** `macro-nbs-pulse`, `ashare-northbound-flows`, `hkex-filings-radar`, `export-controls-entity`, `trade-comtrade-lei`.
- **10 Deep Intel (`/v1/intel/*`):** `token-deep-security`, `wallet-threat-screen`, `stablecoin-peg-flows`, `cisa-kev-exploits`, `oss-package-risk`, `company-kyb-lei`, `domain-rdap-intel`, `wp-plugin-ecosystem`, `github-hn-traction`, `global-fx-macro`.
- **10 Live Feeds + Pass (`/v1/feeds/*`):** `hyperliquid-funding`, `polymarket-alpha`, `dex-momentum`, `market-regime`, `regulatory-recalls`, `x402-demand-pulse`, `alpha-bundle`, `archive`, `audit-dataset`, `bounty-opportunities`, `POST /v1/feeds/pass`.
- **11 Core Utilities + State/Oracle:** `token-risk-check`, `prompt-injection-scan`, `ai-text-audit`, `pricing-page-extract`, `tech-stack-detect`, `email-auth-deep`, `llms-txt-audit`, `read/markdown`, `extract/contacts`, `extract/schema`, `network/redirect-trace`, `state/memory`, `state/watch`, `oracle/attest`.

## Payment flow

1. Send `GET` to any `/v1/...` route (or call `GET /v1/feeds/preview` for free signals).
2. Either include a prepaid `X-Feed-Key` header (minted at `POST /v1/feeds/pass`), or read the `402` base64 `PAYMENT-REQUIRED` header (`x402Version: 2`, `eip155:8453`, `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`).
3. Sign the exact-amount EIP-3009 USDC authorization and resend with `PAYMENT-SIGNATURE`.
4. Read the response JSON and settlement receipt in `PAYMENT-RESPONSE`.
