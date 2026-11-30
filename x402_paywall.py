"""HTTP 402 (x402 v2) payment challenge and PayAI facilitator helper."""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Optional

BASE_MAINNET_CAIP2 = "eip155:8453"
BASE_USDC_ADDRESS = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
DEFAULT_FACILITATOR_URL = "https://facilitator.payai.network"


@dataclass(frozen=True)
class X402Config:
    pay_to_address: str
    network: str = BASE_MAINNET_CAIP2
    asset: str = BASE_USDC_ADDRESS
    price_usdc: str = "0.02"
    facilitator_url: str = DEFAULT_FACILITATOR_URL

    @classmethod
    def from_env(cls) -> "X402Config":
        return cls(
            pay_to_address=os.environ.get("X402_PAY_TO", "0x491fa9497e33e8513430755626b31ecb4802987e"),
            network=os.environ.get("X402_NETWORK", BASE_MAINNET_CAIP2),
            price_usdc=os.environ.get("X402_PRICE_USDC", "0.02"),
            facilitator_url=os.environ.get("X402_FACILITATOR_URL", DEFAULT_FACILITATOR_URL),
        )


def build_payment_requirements(cfg: X402Config) -> dict:
    """Build x402 v2 paymentRequirements object for Base mainnet USDC."""
    micro_units = str(int(round(float(cfg.price_usdc) * 1_000_000)))
    return {
        "scheme": "exact",
        "network": cfg.network,
        "asset": cfg.asset,
        "amount": micro_units,
        "payTo": cfg.pay_to_address,
        "maxTimeoutSeconds": 300,
        "extra": {"name": "USD Coin", "version": "2"},
    }


def build_402_challenge(resource_url: str, cfg: X402Config, description: str = "") -> dict:
    """Build standard x402 v2 Payment Required payload."""
    return {
        "x402Version": 2,
        "error": "Payment Required",
        "resource": {
            "url": resource_url,
            "description": description or f"SitePulse Audit API ({cfg.price_usdc} USDC)",
            "mimeType": "application/json",
        },
        "accepts": [build_payment_requirements(cfg)],
    }


def encode_b64_json(obj: dict) -> str:
    return base64.b64encode(json.dumps(obj, separators=(",", ":")).encode("utf-8")).decode("ascii")


def _post_json(url: str, payload: dict, timeout: int = 10) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": "SitePulseAuditMCP/2.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace") if exc.fp else "{}"
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, {"error": raw}


def verify_payment_with_facilitator(
    headers: dict[str, str],
    cfg: X402Config,
    api_key: Optional[str] = None,
    post_fn=_post_json,
) -> tuple[bool, Optional[dict], str]:
    """Verify static Pro API key or real x402 v2 PAYMENT-SIGNATURE via facilitator."""
    lowered = {k.lower(): v for k, v in headers.items()}
    if api_key and lowered.get("x-api-key") == api_key:
        return True, None, "api_key"

    sig_b64 = lowered.get("payment-signature")
    if not sig_b64:
        return False, None, "missing_payment"

    try:
        payment_payload = json.loads(base64.b64decode(sig_b64).decode("utf-8"))
    except Exception:
        return False, None, "malformed_payment_signature"

    body = {
        "x402Version": 2,
        "paymentPayload": payment_payload,
        "paymentRequirements": build_payment_requirements(cfg),
    }
    status, verify_res = post_fn(f"{cfg.facilitator_url.rstrip('/')}/verify", body)
    if status != 200 or not verify_res.get("isValid"):
        return False, None, verify_res.get("invalidReason") or f"verify_http_{status}"
    return True, body, "x402_verified"


def settle_payment_with_facilitator(cfg: X402Config, verify_body: dict, post_fn=_post_json) -> tuple[bool, dict]:
    """Settle a verified x402 payment through the facilitator."""
    status, settle_res = post_fn(f"{cfg.facilitator_url.rstrip('/')}/settle", verify_body)
    if status != 200 or not settle_res.get("success"):
        return False, settle_res
    return True, settle_res
