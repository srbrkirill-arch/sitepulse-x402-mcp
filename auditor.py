"""Core SEO, Security Headers, and Crawlability Audit Engine (stdlib-only)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any, Optional


class _MetadataHTMLParser(HTMLParser):
    """Lightweight HTML parser extracting SEO tags, headings, and image alt stats."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_svg = 0
        self.in_title = False
        self.title_parts: list[str] = []
        self.in_h1 = False
        self.current_h1: list[str] = []
        self.h1_list: list[str] = []
        self.in_jsonld = False
        self.current_jsonld: list[str] = []
        self.jsonld_blocks: list[str] = []
        self.meta_tags: list[dict[str, str]] = []
        self.canonicals: list[str] = []
        self.total_images = 0
        self.images_missing_alt = 0
        self.lang: Optional[str] = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "svg":
            self.in_svg += 1
        elif t == "html" and attr_map.get("lang"):
            self.lang = attr_map["lang"]
        elif t == "title" and self.in_svg == 0:
            self.in_title = True
        elif t == "h1":
            self.in_h1 = True
            self.current_h1 = []
        elif t == "meta":
            self.meta_tags.append(attr_map)
        elif t == "link":
            rel = attr_map.get("rel", "").lower().split()
            if "canonical" in rel and attr_map.get("href"):
                self.canonicals.append(attr_map["href"])
        elif t == "img":
            self.total_images += 1
            if "alt" not in attr_map or not attr_map["alt"].strip():
                self.images_missing_alt += 1
        elif t == "script" and attr_map.get("type", "").lower() == "application/ld+json":
            self.in_jsonld = True
            self.current_jsonld = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "svg" and self.in_svg > 0:
            self.in_svg -= 1
        elif t == "title" and self.in_title:
            self.in_title = False
        elif t == "h1" and self.in_h1:
            self.in_h1 = False
            text = "".join(self.current_h1).strip()
            if text:
                self.h1_list.append(text)
        elif t == "script" and self.in_jsonld:
            self.in_jsonld = False
            block = "".join(self.current_jsonld).strip()
            if block:
                self.jsonld_blocks.append(block)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_h1:
            self.current_h1.append(data)
        if self.in_jsonld:
            self.current_jsonld.append(data)


@dataclass
class FetchResult:
    url: str
    status: int
    headers: dict[str, str]
    body: str


def fetch_url(url: str, timeout: int = 15) -> FetchResult:
    """Fetch a public HTTP/HTTPS URL safely."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"Invalid HTTP/HTTPS URL: {url}")

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "SitePulseAuditMCP/1.0 (+https://github.com/sitepulse-mcp)",
            "Accept": "text/html,application/xml,text/plain;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(1_500_000)
            headers = {k.lower(): v for k, v in resp.headers.items()}
            return FetchResult(
                url=resp.geturl(),
                status=resp.status,
                headers=headers,
                body=raw.decode("utf-8", errors="replace"),
            )
    except urllib.error.HTTPError as exc:
        raw = exc.read(250_000) if exc.fp else b""
        headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
        return FetchResult(
            url=url,
            status=exc.code,
            headers=headers,
            body=raw.decode("utf-8", errors="replace"),
        )


def analyze_seo_html(html: str, url: str = "") -> dict[str, Any]:
    """Analyze HTML content for technical SEO, OpenGraph, and structured data."""
    parser = _MetadataHTMLParser()
    parser.feed(html)

    title = "".join(parser.title_parts).strip()
    meta_by_name: dict[str, str] = {}
    meta_by_prop: dict[str, str] = {}
    for meta in parser.meta_tags:
        name = meta.get("name", "").lower()
        prop = meta.get("property", "").lower()
        content = meta.get("content", "").strip()
        if name and content:
            meta_by_name[name] = content
        if prop and content:
            meta_by_prop[prop] = content

    description = meta_by_name.get("description", "")
    viewport = meta_by_name.get("viewport", "")
    robots = meta_by_name.get("robots", "")
    og_tags = {k: v for k, v in meta_by_prop.items() if k.startswith("og:")}
    twitter_tags = {k: v for k, v in meta_by_name.items() if k.startswith("twitter:")}

    valid_jsonld = 0
    invalid_jsonld = 0
    for block in parser.jsonld_blocks:
        try:
            json.loads(block)
            valid_jsonld += 1
        except json.JSONDecodeError:
            invalid_jsonld += 1

    issues: list[str] = []
    score = 100

    if not title:
        issues.append("Missing <title> tag.")
        score -= 20
    elif not (25 <= len(title) <= 65):
        issues.append(f"Title length ({len(title)} chars) outside ideal 25-65 char range.")
        score -= 8

    if not description:
        issues.append("Missing <meta name='description'> tag.")
        score -= 15
    elif not (70 <= len(description) <= 165):
        issues.append(f"Meta description length ({len(description)} chars) outside ideal 70-165 range.")
        score -= 6

    if len(parser.h1_list) == 0:
        issues.append("Missing <h1> heading.")
        score -= 12
    elif len(parser.h1_list) > 1:
        issues.append(f"Multiple <h1> headings detected ({len(parser.h1_list)}). Keep one primary H1.")
        score -= 6

    if not parser.canonicals:
        issues.append("Missing <link rel='canonical'> tag.")
        score -= 8

    if not viewport:
        issues.append("Missing <meta name='viewport'> (mobile readiness).")
        score -= 8

    if not parser.lang:
        issues.append("Missing lang attribute on <html> element.")
        score -= 4

    if not {"og:title", "og:description", "og:image"}.issubset(og_tags):
        issues.append("Incomplete OpenGraph tags (recommend og:title, og:description, og:image).")
        score -= 8

    if parser.total_images > 0 and parser.images_missing_alt > 0:
        issues.append(f"{parser.images_missing_alt}/{parser.total_images} images lack alt text.")
        score -= min(10, parser.images_missing_alt * 2)

    if valid_jsonld == 0:
        issues.append("No valid JSON-LD structured data found.")
        score -= 5
    if invalid_jsonld > 0:
        issues.append(f"{invalid_jsonld} malformed JSON-LD block(s) detected.")
        score -= 6

    return {
        "url": url,
        "score": max(0, score),
        "title": title,
        "title_length": len(title),
        "description": description,
        "description_length": len(description),
        "h1": parser.h1_list,
        "canonical": parser.canonicals[0] if parser.canonicals else None,
        "lang": parser.lang,
        "robots_meta": robots or None,
        "opengraph_count": len(og_tags),
        "twitter_card_count": len(twitter_tags),
        "images": {
            "total": parser.total_images,
            "missing_alt": parser.images_missing_alt,
        },
        "jsonld": {"valid": valid_jsonld, "invalid": invalid_jsonld},
        "issues": issues,
    }


SECURITY_HEADER_WEIGHTS = {
    "strict-transport-security": (25, "Add Strict-Transport-Security: max-age=31536000; includeSubDomains"),
    "content-security-policy": (25, "Define a restrictive Content-Security-Policy header"),
    "x-content-type-options": (15, "Add X-Content-Type-Options: nosniff"),
    "x-frame-options": (15, "Add X-Frame-Options: DENY (or frame-ancestors in CSP)"),
    "referrer-policy": (10, "Add Referrer-Policy: strict-origin-when-cross-origin"),
    "permissions-policy": (10, "Add Permissions-Policy to restrict camera/mic/geolocation"),
}


def analyze_security_headers(headers: dict[str, str], url: str = "") -> dict[str, Any]:
    """Evaluate HTTP security headers and return score + actionable recommendations."""
    lowered = {k.lower(): v for k, v in headers.items()}
    score = 0
    present: dict[str, str] = {}
    recommendations: list[str] = []

    for header, (weight, advice) in SECURITY_HEADER_WEIGHTS.items():
        if header in lowered and lowered[header].strip():
            score += weight
            present[header] = lowered[header]
        else:
            recommendations.append(advice)

    exposed_tech = {}
    for leak_header in ("server", "x-powered-by"):
        if leak_header in lowered:
            exposed_tech[leak_header] = lowered[leak_header]
            recommendations.append(f"Consider hiding '{leak_header}: {lowered[leak_header]}' banner.")

    return {
        "url": url,
        "score": score,
        "present_headers": present,
        "exposed_tech_headers": exposed_tech,
        "recommendations": recommendations,
    }


def analyze_robots_txt(content: str) -> dict[str, Any]:
    """Parse robots.txt directives, sitemaps, and AI crawler policies."""
    sitemaps: list[str] = []
    disallows: list[str] = []
    ai_bots: dict[str, list[str]] = {}
    current_agent = "*"
    tracked_ai = {"gptbot", "claudebot", "perplexitybot", "google-extended", "ccbot"}

    for raw_line in content.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = [part.strip() for part in line.split(":", 1)]
        low_key = key.lower()
        if low_key == "user-agent":
            current_agent = val
        elif low_key == "sitemap":
            sitemaps.append(val)
        elif low_key == "disallow":
            disallows.append(f"{current_agent}: {val}")
            if current_agent.lower() in tracked_ai:
                ai_bots.setdefault(current_agent, []).append(f"Disallow: {val}")
        elif low_key == "allow" and current_agent.lower() in tracked_ai:
            ai_bots.setdefault(current_agent, []).append(f"Allow: {val}")

    return {
        "sitemaps": sitemaps,
        "disallow_rules_count": len(disallows),
        "sample_disallows": disallows[:15],
        "ai_crawler_policies": ai_bots,
    }


def audit_seo(url: str) -> dict[str, Any]:
    res = fetch_url(url)
    report = analyze_seo_html(res.body, url=res.url)
    report["http_status"] = res.status
    return report


def audit_security(url: str) -> dict[str, Any]:
    res = fetch_url(url)
    report = analyze_security_headers(res.headers, url=res.url)
    report["http_status"] = res.status
    return report


def audit_crawlability(base_url: str) -> dict[str, Any]:
    parsed = urllib.parse.urlparse(base_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"Invalid URL: {base_url}")
    root = f"{parsed.scheme}://{parsed.netloc}"
    robots = fetch_url(f"{root}/robots.txt")
    sitemap_res = fetch_url(f"{root}/sitemap.xml")
    robots_data = analyze_robots_txt(robots.body) if robots.status == 200 else {"error": f"HTTP {robots.status}"}
    return {
        "root": root,
        "robots_status": robots.status,
        "robots": robots_data,
        "sitemap_status": sitemap_res.status,
        "sitemap_detected_urls": sitemap_res.body.count("<loc>") if sitemap_res.status == 200 else 0,
    }
