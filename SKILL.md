---
name: sitepulse-x402-audit
description: Call 20 pay-per-call x402 Base USDC endpoints for web reading, SEO/security/DNS audits, prompt-injection scanning, schema compilation, and DEX risk checks.
---

# Kirill x402 API Hub Skill

Use this skill when an agent needs live web extraction, technical audits, email DNS diagnostics, prompt-injection checks, or DEX metrics and can settle `x402` v2 micro-payments (`$0.01` to `$0.08 USDC` on Base `eip155:8453`).

## Discovery

- Catalog JSON: `https://kirill-x402-api-hub.srbrkirill.workers.dev/health`
- OpenAPI 3.1: `https://kirill-x402-api-hub.srbrkirill.workers.dev/openapi.json`
- Agent summary: `https://kirill-x402-api-hub.srbrkirill.workers.dev/llms.txt`

## Payment flow

1. Send `GET` to any `/v1/...` route.
2. Read the `402` JSON body or base64 `PAYMENT-REQUIRED` header (`x402Version: 2`, `eip155:8453`, `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`).
3. Sign the exact-amount EIP-3009 USDC authorization and resend with `PAYMENT-SIGNATURE`.
4. Read the response JSON and settlement receipt in `PAYMENT-RESPONSE`.
