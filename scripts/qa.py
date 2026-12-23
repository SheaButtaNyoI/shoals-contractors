#!/usr/bin/env python3
"""Static QA for the Shoals Contractors site."""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
HTML_PAGES = [
    ROOT / "index.html",
    ROOT / "404.html",
    ROOT / "mobile-home-setup" / "index.html",
    ROOT / "boat-docks" / "index.html",
    ROOT / "septic" / "index.html",
    ROOT / "water-wells" / "index.html",
    ROOT / "wildlife-removal" / "index.html",
    ROOT / "privacy" / "index.html",
    ROOT / "terms" / "index.html",
]
TRADE_PAGES = [
    ROOT / "mobile-home-setup" / "index.html",
    ROOT / "boat-docks" / "index.html",
    ROOT / "septic" / "index.html",
    ROOT / "water-wells" / "index.html",
    ROOT / "wildlife-removal" / "index.html",
]
DISCLOSURE_CORE = (
    "Shoals Contractors is an independent local referral service connecting homeowners in "
    "Lauderdale and Colbert counties with independent local contractors. We do not perform "
    "contracting work directly."
)
FORBIDDEN = [
    r"Project Crew",
    r"projectcrewai",
    r"\bShea\b",
    r"\bPeden\b",
    r"555-",
    r"PostalAddress",
    r"LocalBusiness",
    r"HomeAndConstructionBusiness",
    r"aggregateRating",
    r"reviewCount",
    r"\b5-star\b",
    r"\bstar rating\b",
    r"\btestimonial",
    r"\[NEED:",
    r"\[PLACEHOLDER",
]
AREA_NAMES = [
    "Lauderdale County",
    "Colbert County",
    "Florence",
    "Muscle Shoals",
    "Killen",
    "Tuscumbia",
    "Sheffield",
    "Rogersville",
]
REQUIRED_JSONLD = {"WebSite", "Service", "FAQPage", "BreadcrumbList"}
CONFIG_KEYS = [
    "copyrightYear",
    "effectiveDate",
    "contactEmail",
    "businessEntityName",
    "mailingAddress",
    "mainPhone",
    "mainPhoneDisplay",
    "mainPhoneActive",
    "formProvider",
    "callTrackingProvider",
    "analyticsProvider",
    "retentionPeriod",
    "callRecordingEnabled",
]


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.jsonld: list[str] = []
        self._in_ld = False
        self._ld_chunks: list[str] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if tag in {"link", "script", "img"}:
            for key in ("href", "src"):
                if key in attrs:
                    self.links.append(attrs[key])
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self._in_ld = True
            self._ld_chunks = []

    def handle_endtag(self, tag):
        if tag == "script" and self._in_ld:
            self.jsonld.append("".join(self._ld_chunks))
            self._in_ld = False

    def handle_data(self, data):
        if self._in_ld:
            self._ld_chunks.append(data)


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def resolve_link(page: Path, href: str) -> Path | None:
    if href.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
        return None
    if href.startswith("#"):
        return None
    parsed = urlparse(href)
    path = unquote(parsed.path)
    fragment = parsed.fragment
    if not path:
        if fragment:
            return page
        return None
    target = (page.parent / path).resolve()
    if path.endswith("/") or (target.exists() and target.is_dir()):
        target = target / "index.html"
    return target


def collect_types(node, found: set[str]) -> None:
    if isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            found.add(t)
        elif isinstance(t, list):
            found.update(x for x in t if isinstance(x, str))
        for value in node.values():
            collect_types(value, found)
    elif isinstance(node, list):
        for item in node:
            collect_types(item, found)


def collect_text(node) -> str:
    return json.dumps(node, ensure_ascii=False)


def main() -> int:
    errors: list[str] = []

    required_files = [
        ROOT / "config.js",
        ROOT / "site-config.json",
        ROOT / "sitemap.xml",
        ROOT / "robots.txt",
        ROOT / "CNAME.ready",
        ROOT / ".nojekyll",
        ROOT / "assets" / "css" / "site.css",
        ROOT / "assets" / "js" / "site.js",
    ]
    for path in required_files + HTML_PAGES:
        if not path.exists():
            fail(errors, f"missing file: {path.relative_to(ROOT)}")

    cname = (ROOT / "CNAME.ready").read_text(encoding="utf-8").strip()
    if cname != "shoalscontractors.com":
        fail(errors, "CNAME.ready must contain shoalscontractors.com")
    if (ROOT / "CNAME").exists():
        fail(errors, "CNAME should not exist yet; keep CNAME.ready until DNS is pointed")

    config = json.loads((ROOT / "site-config.json").read_text(encoding="utf-8"))
    for key in CONFIG_KEYS:
        if key not in config:
            fail(errors, f"site-config.json missing {key}")
    services = config.get("services", {})
    expected = {
        "mobile-home-setup",
        "boat-docks",
        "septic",
        "water-wells",
        "wildlife-removal",
    }
    if set(services) != expected:
        fail(errors, "site-config.json must define the five service keys")
    for key, slot in services.items():
        for field in ("phone", "phoneDisplay", "phoneActive", "formEndpoint", "tradeTag", "subjectPrefix"):
            if field not in slot:
                fail(errors, f"{key} missing {field}")
        if slot.get("phoneActive") is not False:
            fail(errors, f"{key} phoneActive should start false")
        if slot.get("phone"):
            fail(errors, f"{key} phone should start empty")

    scan_files = list(ROOT.rglob("*"))
    for path in scan_files:
        if not path.is_file():
            continue
        if ".git" in path.parts:
            continue
        if path.suffix.lower() not in {".html", ".css", ".js", ".json", ".xml", ".txt", ".md", ".svg", ".py"} and path.name not in {
            "CNAME.ready",
            ".nojekyll",
        }:
            continue
        # Build scripts may mention placeholder names in comments; homeowner HTML/JS/JSON must not.
        if path.suffix.lower() == ".py":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for pattern in FORBIDDEN:
            if re.search(pattern, text, flags=re.IGNORECASE):
                fail(errors, f"forbidden pattern {pattern!r} in {path.relative_to(ROOT)}")

    home = (ROOT / "index.html").read_text(encoding="utf-8")
    for town_id in ("florence", "muscle-shoals", "killen", "tuscumbia", "sheffield", "rogersville"):
        if f'id="{town_id}"' not in home:
            fail(errors, f"home page missing town anchor #{town_id}")

    for page in HTML_PAGES:
        html = page.read_text(encoding="utf-8")
        if DISCLOSURE_CORE not in html:
            fail(errors, f"above-the-fold disclosure missing on {page.relative_to(ROOT)}")
        if 'class="disclosure"' not in html:
            fail(errors, f"disclosure block missing on {page.relative_to(ROOT)}")
        disclosure_at = html.find('class="disclosure"')
        h1_at = html.find("<h1")
        if disclosure_at == -1 or h1_at == -1 or disclosure_at > h1_at:
            fail(errors, f"disclosure is not before the H1 on {page.relative_to(ROOT)}")

        parser = LinkParser()
        parser.feed(html)
        if not parser.jsonld:
            fail(errors, f"JSON-LD missing on {page.relative_to(ROOT)}")
        types: set[str] = set()
        blob = ""
        for raw in parser.jsonld:
            try:
                data = json.loads(raw)
            except json.JSONDecodeError as exc:
                fail(errors, f"invalid JSON-LD on {page.relative_to(ROOT)}: {exc}")
                continue
            collect_types(data, types)
            blob += collect_text(data)
            if "PostalAddress" in blob:
                fail(errors, f"PostalAddress found in JSON-LD on {page.relative_to(ROOT)}")
        missing = REQUIRED_JSONLD - types
        if missing:
            fail(errors, f"{page.relative_to(ROOT)} JSON-LD missing types: {sorted(missing)}")
        for area in AREA_NAMES:
            if area not in blob:
                fail(errors, f"{page.relative_to(ROOT)} JSON-LD missing areaServed {area}")

        ids = set(re.findall(r'\bid="([^"]+)"', html))
        for href in parser.links:
            if href.startswith(("http://", "https://")):
                continue
            parsed = urlparse(href)
            target = resolve_link(page, href)
            if href.startswith("#"):
                if href[1:] and href[1:] not in ids:
                    fail(errors, f"{page.relative_to(ROOT)} missing fragment {href}")
                continue
            if target is None:
                continue
            try:
                target.relative_to(ROOT)
            except ValueError:
                fail(errors, f"{page.relative_to(ROOT)} link escapes site: {href}")
                continue
            if not target.exists():
                fail(errors, f"{page.relative_to(ROOT)} broken link: {href} -> {target}")
                continue
            if parsed.fragment:
                target_html = target.read_text(encoding="utf-8")
                if f'id="{parsed.fragment}"' not in target_html:
                    fail(errors, f"{page.relative_to(ROOT)} broken fragment {href}")

        if 'href="/' in html or "href='/" in html or 'src="/' in html:
            fail(errors, f"{page.relative_to(ROOT)} uses root-absolute paths")

    form_pages = TRADE_PAGES + [ROOT / "index.html"]
    for page in form_pages:
        html = page.read_text(encoding="utf-8")
        for needle in (
            'name="name"',
            'name="phone"',
            'name="location"',
            'name="consent"',
            'name="company_website"',
            "callback-form",
        ):
            if needle not in html:
                fail(errors, f"{page.relative_to(ROOT)} missing form field {needle}")
        if 'type="checkbox"' not in html or "required" not in html:
            fail(errors, f"{page.relative_to(ROOT)} missing required consent checkbox")
        if 'name="consent"' in html and 'checked' in html[html.find('name="consent"') - 80 : html.find('name="consent"') + 80]:
            fail(errors, f"{page.relative_to(ROOT)} consent checkbox must be unchecked by default")

    for page in TRADE_PAGES:
        html = page.read_text(encoding="utf-8")
        if "data-phone-slot" not in html:
            fail(errors, f"{page.relative_to(ROOT)} missing tap-to-call slot")
        if "Towns we cover" not in html:
            fail(errors, f"{page.relative_to(ROOT)} missing town coverage section")

    privacy = (ROOT / "privacy" / "index.html").read_text(encoding="utf-8")
    if "Independent local contractors" not in privacy:
        fail(errors, "privacy policy must explain sharing quote-form data with contractors")
    terms = (ROOT / "terms" / "index.html").read_text(encoding="utf-8")
    if "State of Alabama" not in terms:
        fail(errors, "terms must state Alabama governing law")
    if "don't guarantee any contractor's work" not in terms and "do not warrant" not in terms.lower():
        fail(errors, "terms must disclaim warranty on contractor work")

    if errors:
        print("QA FAIL")
        for item in errors:
            print(" -", item)
        return 1

    print("QA PASS")
    print(f"Checked {len(HTML_PAGES)} HTML pages, config, SEO files, and relative links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
