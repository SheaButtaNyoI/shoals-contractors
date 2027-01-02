#!/usr/bin/env python3
"""Static QA for the Shoals Contractors site."""
from __future__ import annotations

import hashlib
import json
import re
import struct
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
    ROOT / "faq" / "index.html",
    ROOT / "for-contractors" / "index.html",
    ROOT / "directory" / "index.html",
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
GOATCOUNTER = (
    '<script data-goatcounter="https://shoalscontractors.goatcounter.com/count" '
    'async src="https://gc.zgo.at/count.js"></script>'
)
HOME_H1 = "Find Independent Local Contractors in Lauderdale &amp; Colbert Counties"
SEPTIC_H1 = "Septic Pumping &amp; Service Referrals in Lauderdale &amp; Colbert Counties"
REFERRAL_SUBLINE = (
    "Referral only — Shoals Contractors connects homeowners with independent, third-party local "
    "contractors and does not perform work or hold a trade license."
)
MEMBERSHIP_APP_URL = "https://members.shoalscontractors.com"
CONSENT_CORE = (
    "I agree that Shoals Contractors and the independent local contractor(s) it refers my request to "
    "may contact me about my request at the phone number I provided, including by calls and text "
    "messages, which may be sent using automated technology or an artificial or prerecorded voice. "
    "Consent is not a condition of any purchase. Message and data rates may apply. I can revoke "
    "consent at any time by any reasonable means, including replying STOP to a text."
)
PHONE_DISCLAIMER = (
    "Calls to this number are routed to an independent local contractor or to our referral line. "
    "Shoals Contractors is a referral service, not the contractor."
)
PRIVACY_CLAUSES = [
    "Formspree, Inc.",
    "Twilio Inc.",
    "GitHub Pages / GitHub, Inc.",
    "GoatCounter",
    "privacy-friendly, cookieless website analytics",
    "campaign/UTM and referrer attribution",
    "session storage",
    "Google Analytics 4",
    "Microsoft Clarity",
    "advertising conversion pixel",
    "masked from replays",
    "privacy.microsoft.com/privacystatement",
    "policies.google.com/technologies/partner-sites",
    "Google LLC",
    "Microsoft Corporation",
    "Meta Platforms, Inc.",
    "Google Analytics opt-out",
    "Do Not Track",
    "Global Privacy Control",
    "browser's cookie and storage controls",
    "Our pages load fonts from Google Fonts, so Google receives your IP address and browser information when a page loads.",
    "We keep homeowner form requests and call records for up to 24 months, and consent records for 4 years, then delete them. We keep unapproved contractor membership applications for up to 24 months, and we keep active member, billing, and contract records for the duration of the membership plus up to 7 years as needed for tax, accounting, and legal compliance.",
    "Contractor membership applications:",
    "Freebuff",
    "Brevo",
    "Stripe, Inc.",
    "Contractor applicants and members may also email",
    "We do not sell your personal information for money to unrelated third parties. We share your request with independent local contractors so they can respond to you. Those contractors may pay us a flat advertising or referral fee. We do not share your information for their unrelated marketing.",
]
TERMS_CLAUSES = [
    "By using this site or submitting a form, you agree to these Terms and our Privacy Policy.",
    "Contractors are independent businesses, not our employees, agents, or partners. We do not guarantee that any contractor is licensed, certified, permitted, bonded, or insured, or that any contractor's work will be satisfactory. You are responsible for verifying licenses and insurance before hiring.",
    'THE SITE AND REFERRAL SERVICE ARE PROVIDED "AS IS" AND "AS AVAILABLE," WITHOUT WARRANTIES OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NON-INFRINGEMENT, TO THE EXTENT PERMITTED BY LAW.',
    "TO THE MAXIMUM EXTENT PERMITTED BY LAW, SHOALS CONTRACTORS AND ITS OWNER WILL NOT BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES, OR FOR ANY ACT, OMISSION, WORK, OR CONDUCT OF ANY INDEPENDENT CONTRACTOR. OUR TOTAL LIABILITY FOR ANY CLAIM RELATING TO THE SITE WILL NOT EXCEED ONE HUNDRED DOLLARS ($100).",
    "You agree to indemnify and hold harmless Shoals Contractors and its owner from claims arising out of your misuse of the site or your dealings with any contractor, to the extent permitted by law.",
    "These Terms are governed by Alabama law. Any dispute will be brought in the state or federal courts located in Lauderdale County, Alabama, unless applicable law requires otherwise.",
    "including by calls and text messages, which may be sent using automated technology or an artificial or prerecorded voice",
    "Consent is not a condition of any purchase. Message and data rates may apply.",
    "replying STOP to a text",
    "Paid contractor memberships",
    "operated by Shea Peden, an individual doing business as Shoals Contractors",
    "Cancel Membership",
    "100% refund",
    "Assignment to successor entity.",
]
EXPECTED_PHONES = {
    "mobile-home-setup": {"phone": "+12565889975", "phoneDisplay": "(256) 588-9975"},
    "boat-docks": {"phone": "+12566078224", "phoneDisplay": "(256) 607-8224"},
    "septic": {"phone": "+12563149525", "phoneDisplay": "(256) 314-9525"},
    "water-wells": {"phone": "+12568183536", "phoneDisplay": "(256) 818-3536"},
    "wildlife-removal": {"phone": "+12568714073", "phoneDisplay": "(256) 871-4073"},
}
# Brand checks use SHA-256 of lowercase phrases so this public
# script never stores the blocked strings themselves.
HASH_CHECKS = [
    (12, "b9037a2d96276a00c4efd6922c010f194b12501f56512f36c3dc755e8a5b3217", False),
    (13, "a6f2d9d76fb7dd46d72229abf1b62a494ee08a2ef0c08b88789f72b8ab6ca4c7", False),
    (12, "1b91e546a22a12f4969ed24ca8b1aba0d857bbfc9dfe8d9b6549a1dc436c1637", False),
    (8, "80c6df31793527f6a648e782f267a9ad4597200058c040c28e4c3367cd75532c", False),
    (14, "cdd678b8b9e9f43be0427a813b63f38320bf73ab8f75e28bc3b3ce435b238ad1", False),
    (13, "f703c7ab445848dde0769174c89ebc33573ecda3fe945cd3bd4c53e386617feb", False),
]
FACEBOOK_URL = "https://www.facebook.com/profile.php?id=61598329942633"
FACEBOOK_LINK = (
    f'<a href="{FACEBOOK_URL}" target="_blank" rel="noopener noreferrer">Facebook</a>'
)
ATTRIBUTION_FIELDS = [
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
    "initial_referrer",
    "landing_page",
    "current_page",
    "device_type",
    "viewport",
    "session_pageviews",
    "time_on_page_sec",
]
ANALYTICS_PROVIDER_IDS = {
    "ga4MeasurementId": "G-RR1FZL7L38",
    "clarityProjectId": "zzuglaebj2",
    "metaPixelId": "",
}
THIRD_PARTY_ANALYTICS_HOSTS = [
    "googletagmanager.com",
    "google-analytics.com",
    "clarity.ms",
    "connect.facebook.net",
    "facebook.net/en_US/fbevents.js",
]
FORBIDDEN = [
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
INDEXABLE_PAGES = [page for page in HTML_PAGES if page.name != "404.html"]
CANONICAL_ROUTES = [
    "/",
    "/mobile-home-setup/",
    "/boat-docks/",
    "/septic/",
    "/water-wells/",
    "/wildlife-removal/",
    "/faq/",
    "/for-contractors/",
    "/directory/",
    "/privacy/",
    "/terms/",
]
DIRECTORY_ROUTES = [route.strip("/") for route in CANONICAL_ROUTES if route != "/"]
CONVERSION_PAGES = [
    ROOT / "index.html",
    ROOT / "mobile-home-setup" / "index.html",
    ROOT / "boat-docks" / "index.html",
    ROOT / "septic" / "index.html",
    ROOT / "water-wells" / "index.html",
    ROOT / "wildlife-removal" / "index.html",
    ROOT / "faq" / "index.html",
    ROOT / "for-contractors" / "index.html",
]
MAIN_CALL_PAGES = [
    ROOT / "index.html",
    ROOT / "faq" / "index.html",
    ROOT / "for-contractors" / "index.html",
    ROOT / "directory" / "index.html",
    ROOT / "privacy" / "index.html",
    ROOT / "terms" / "index.html",
]
OG_TAGS = [
    'property="og:title"',
    'property="og:description"',
    'property="og:type"',
    'property="og:url"',
    'property="og:site_name"',
    'property="og:image" content="https://shoalscontractors.com/assets/og-card.png"',
    'property="og:image:width" content="1200"',
    'property="og:image:height" content="630"',
    'property="og:image:alt" content="Shoals Contractors — Independent local contractor referrals for Lauderdale and Colbert counties, Alabama"',
    'name="twitter:card" content="summary_large_image"',
    'name="twitter:title"',
    'name="twitter:description"',
    'name="twitter:image" content="https://shoalscontractors.com/assets/og-card.png"',
]
OG_CARD = ROOT / "assets" / "og-card.png"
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
    "privacyUpdatedDate",
    "contactEmail",
    "facebookUrl",
    "businessEntityName",
    "mailingAddress",
    "mainPhone",
    "mainPhoneDisplay",
    "mainPhoneActive",
    "formProvider",
    "callTrackingProvider",
    "analyticsProvider",
    "analytics",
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
        if tag in {"link", "script", "img", "source"}:
            for key in ("href", "src"):
                if key in attrs:
                    self.links.append(attrs[key])
        if tag == "video" and "poster" in attrs:
            self.links.append(attrs["poster"])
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


def tel_href(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 10:
        digits = "1" + digits
    return "tel:+" + digits


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def route_missing_slash(url: str) -> str | None:
    raw = (url or "").strip()
    if not raw or raw.startswith(("mailto:", "tel:", "data:", "#")):
        return None
    parsed = urlparse(raw)
    host = (parsed.netloc or "").lower()
    if host and host not in {"shoalscontractors.com", "www.shoalscontractors.com"}:
        return None
    path = unquote(parsed.path or "")
    if not path:
        return None
    cleaned = path
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    while cleaned.startswith("../"):
        cleaned = cleaned[3:]
    cleaned = cleaned.lstrip("/")
    if cleaned in DIRECTORY_ROUTES:
        return raw
    return None


def collect_url_candidates(text: str) -> list[str]:
    found: list[str] = []
    found.extend(re.findall(r"""(?:href|src|content)\s*=\s*["']([^"']+)["']""", text, flags=re.I))
    found.extend(re.findall(r"""["'](?:url|item|@id)["']\s*:\s*["']([^"']+)["']""", text))
    found.extend(re.findall(r"""<(?:loc)>(.*?)</(?:loc)>""", text))
    found.extend(re.findall(r"""\((https://shoalscontractors\.com[^)\s]*)\)""", text))
    found.extend(re.findall(r"""["']((?:\./|\.\./)+(?:faq|for-contractors|directory|privacy|terms|mobile-home-setup|boat-docks|septic|water-wells|wildlife-removal)[^"']*)["']""", text))
    found.extend(re.findall(r"""["'](https://shoalscontractors\.com/[^"']+)["']""", text))
    return found


def official_phone_context(lowered: str, index: int, length: int) -> bool:
    start = max(0, index - 12)
    end = min(len(lowered), index + length + 8)
    window = lowered[start:end]
    compact = re.sub(r"\D", "", window)
    return "2568040061" in compact or "8040061" in compact


def hashed_hit(text: str) -> str | None:
    lowered = text.lower()
    size = len(lowered)
    for length, digest, boundary in HASH_CHECKS:
        if size < length:
            continue
        for i in range(size - length + 1):
            chunk = lowered[i : i + length]
            if sha256_hex(chunk) != digest:
                continue
            if official_phone_context(lowered, i, length):
                continue
            if boundary:
                before = lowered[i - 1] if i else ""
                after = lowered[i + length] if i + length < size else ""
                if (before.isalnum() or before == "_") or (after.isalnum() or after == "_"):
                    continue
            return digest[:12]
    return None


def main() -> int:
    errors: list[str] = []

    required_files = [
        ROOT / "config.js",
        ROOT / "assets" / "js" / "config.js",
        ROOT / "site-config.json",
        ROOT / "sitemap.xml",
        ROOT / "robots.txt",
        ROOT / "llms.txt",
        ROOT / "CNAME",
        ROOT / ".nojekyll",
        ROOT / "assets" / "css" / "site.css",
        ROOT / "assets" / "js" / "site.js",
        ROOT / "assets" / "js" / "analytics.js",
        OG_CARD,
        ROOT / "assets" / "media" / "shoals-overview-720p.mp4",
        ROOT / "assets" / "media" / "shoals-overview-poster.jpg",
    ]
    for path in required_files + HTML_PAGES:
        if not path.exists():
            fail(errors, f"missing file: {path.relative_to(ROOT)}")

    overview_mp4 = ROOT / "assets" / "media" / "shoals-overview-720p.mp4"
    overview_poster = ROOT / "assets" / "media" / "shoals-overview-poster.jpg"
    if overview_mp4.exists():
        mp4_size = overview_mp4.stat().st_size
        if mp4_size >= 25 * 1024 * 1024:
            fail(errors, f"assets/media/shoals-overview-720p.mp4 must be < 25 MB, got {mp4_size} bytes")
        mp4_head = overview_mp4.read_bytes()[:12]
        if mp4_head[4:8] != b"ftyp":
            fail(errors, "assets/media/shoals-overview-720p.mp4 must be an MP4 file")
    if overview_poster.exists():
        poster_size = overview_poster.stat().st_size
        if poster_size >= 150 * 1024:
            fail(errors, f"assets/media/shoals-overview-poster.jpg must be < 150 KB, got {poster_size} bytes")
        poster_bytes = overview_poster.read_bytes()
        if poster_bytes[:2] != b"\xff\xd8":
            fail(errors, "assets/media/shoals-overview-poster.jpg must be a JPEG file")

    if not (ROOT / "CNAME").exists():
        fail(errors, "CNAME must exist at repo root")
    else:
        cname = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
        if cname != "shoalscontractors.com":
            fail(errors, "CNAME must contain shoalscontractors.com")
    if (ROOT / "CNAME.ready").exists():
        fail(errors, "CNAME.ready must be removed after launch rename")

    if OG_CARD.exists():
        png = OG_CARD.read_bytes()
        if png[:8] != b"\x89PNG\r\n\x1a\n" or len(png) < 24:
            fail(errors, "assets/og-card.png must be a PNG file")
        else:
            width, height = struct.unpack(">II", png[16:24])
            if (width, height) != (1200, 630):
                fail(errors, f"assets/og-card.png must be 1200x630, got {width}x{height}")
    css = (ROOT / "assets" / "css" / "site.css").read_text(encoding="utf-8")
    if "--sticky-bar-clearance" not in css:
        fail(errors, "CSS must reserve mobile sticky-bar clearance with a custom property")
    if 'html:has(body[data-trade="general"])' not in css:
        fail(errors, "CSS must keep a mobile sticky-bar clearance rule for general pages")
    if "@media (max-width: 768px)" not in css:
        fail(errors, "CSS must show the sticky conversion bar at max-width 768px")
    if "body:has(.hero-cta-row) .sticky-bar:not(.is-visible)" not in css:
        fail(errors, "CSS must hide the mobile sticky bar while the hero CTA block is in view")
    if "translateY(100%)" not in css:
        fail(errors, "CSS must slide the deferred sticky bar off-screen")
    if "env(safe-area-inset-bottom)" not in css:
        fail(errors, "CSS sticky bar must pad for the iPhone safe area")

    config = json.loads((ROOT / "site-config.json").read_text(encoding="utf-8"))
    config_js = (ROOT / "config.js").read_text(encoding="utf-8")
    assets_config_js = (ROOT / "assets" / "js" / "config.js").read_text(encoding="utf-8")
    site_js = (ROOT / "assets" / "js" / "site.js").read_text(encoding="utf-8")
    for key in CONFIG_KEYS:
        if key not in config:
            fail(errors, f"site-config.json missing {key}")
    analytics = config.get("analytics") or {}
    if analytics.get("provider") != "GoatCounter":
        fail(errors, "site-config.json analytics.provider must be GoatCounter")
    if analytics.get("siteCode") != "shoalscontractors":
        fail(errors, "site-config.json analytics.siteCode must be shoalscontractors")
    if analytics.get("endpoint") != "https://shoalscontractors.goatcounter.com/count":
        fail(errors, "site-config.json analytics.endpoint is incorrect")
    for key, expected_id in ANALYTICS_PROVIDER_IDS.items():
        if analytics.get(key) != expected_id:
            fail(errors, f"site-config.json analytics.{key} must be {expected_id!r}")
        json_needle = f'"{key}": "{expected_id}"'
        js_needle = f'{key}: "{expected_id}"'
        if json_needle not in (ROOT / "site-config.json").read_text(encoding="utf-8"):
            fail(errors, f"site-config.json must set analytics.{key} to {expected_id!r}")
        if js_needle not in config_js:
            fail(errors, f"config.js must set analytics.{key} to {expected_id!r}")
        if js_needle not in assets_config_js:
            fail(errors, f"assets/js/config.js must set analytics.{key} to {expected_id!r}")
    if '"provider": "GoatCounter"' not in config_js and "provider: \"GoatCounter\"" not in config_js:
        fail(errors, "config.js missing GoatCounter analytics provider")
    if "shoalscontractors.goatcounter.com/count" not in config_js:
        fail(errors, "config.js missing GoatCounter endpoint")
    if "shoalscontractors.goatcounter.com/count" not in assets_config_js:
        fail(errors, "assets/js/config.js missing GoatCounter endpoint")
    if config.get("mainPhoneActive") is not True:
        fail(errors, "mainPhoneActive must be true for the live (256) 804-0061 referral line")
    if config.get("mainPhone") != "+12568040061":
        fail(errors, "mainPhone must be +12568040061")
    if config.get("mainPhoneDisplay") != "(256) 804-0061":
        fail(errors, "mainPhoneDisplay must be (256) 804-0061")
    if "+12568040061" not in config_js or "(256) 804-0061" not in config_js:
        fail(errors, "config.js missing live main phone (256) 804-0061")
    if "+12568040061" not in assets_config_js or "(256) 804-0061" not in assets_config_js:
        fail(errors, "assets/js/config.js missing live main phone (256) 804-0061")
    if config.get("contactEmail") != "info@shoalscontractors.com":
        fail(errors, "site-config.json contactEmail must be info@shoalscontractors.com")
    if "info@shoalscontractors.com" not in config_js:
        fail(errors, "config.js missing contact email")
    if config.get("facebookUrl") != FACEBOOK_URL:
        fail(errors, "site-config.json facebookUrl must be the official Facebook Page URL")
    if FACEBOOK_URL not in config_js:
        fail(errors, "config.js missing official Facebook Page URL")
    if config.get("effectiveDate") != "December 31, 2026":
        fail(errors, "site-config.json effectiveDate must be December 31, 2026")
    if "December 31, 2026" not in config_js:
        fail(errors, "config.js missing effective date")
    if config.get("privacyUpdatedDate") != "December 31, 2026":
        fail(errors, "site-config.json privacyUpdatedDate must be December 31, 2026")
    if "December 31, 2026" not in config_js or "December 31, 2026" not in assets_config_js:
        fail(errors, "config files must include privacyUpdatedDate December 31, 2026")
    if config.get("callRecordingEnabled") is not True:
        fail(errors, "callRecordingEnabled must stay true")
    if (config.get("general") or {}).get("formEndpoint") != "https://formspree.io/f/mpprodnv":
        fail(errors, "general formEndpoint must be the live Formspree URL")
    if "https://formspree.io/f/mpprodnv" not in config_js:
        fail(errors, "config.js missing Formspree endpoint")
    if config.get("mailingAddress"):
        fail(errors, "mailingAddress should stay empty until a P.O. box exists")
    if PHONE_DISCLAIMER not in site_js:
        fail(errors, "site.js must render the live-phone disclaimer")
    if "2026-12-22-v2" not in site_js:
        fail(errors, "site.js must stamp consent_version 2026-12-22-v2")
    if "window.location.href" not in site_js:
        fail(errors, "site.js must stamp page_url from window.location.href")
    if "toISOString" not in site_js:
        fail(errors, "site.js must stamp submitted_at as an ISO timestamp")
    analytics_js = (ROOT / "assets" / "js" / "analytics.js").read_text(encoding="utf-8")
    if "window.goatcounter.count" not in analytics_js and "gc.count" not in analytics_js:
        fail(errors, "analytics.js must send GoatCounter events through goatcounter.count")
    if "event: true" not in analytics_js:
        fail(errors, "analytics.js must mark GoatCounter hits as events")
    if "phone-click/" not in analytics_js or "form-submit/" not in analytics_js:
        fail(errors, "analytics.js must record phone clicks and form submissions")
    for event_name in (
        "email-click/",
        "trade-card-click/",
        "nav-click/",
        "cta-click/",
        "form-start/",
        "form-validation-error/",
        "outbound-click/",
        "scroll-depth/",
        "section-view/",
        "video-play/",
        "video-progress-50/",
        "video-complete/",
        "404-not-found/",
        "no_session",
        "IntersectionObserver",
    ):
        if event_name not in analytics_js:
            fail(errors, f"analytics.js missing GoatCounter capability {event_name}")
    if "data-goatcounter-click" in analytics_js:
        fail(errors, "analytics.js must not also bind data-goatcounter-click")
    for event_name in (
        "attribution_landing",
        "scroll_depth",
        "trade_card_click",
        "phone_call_click",
        "facebook_page_click",
        "outbound_link_click",
        "sticky_cta_click",
        "faq_toggle",
        "form_start",
        "form_field_interact",
        "form_submit_attempt",
        "form_submit_success",
        "form_submit_error",
        "generate_lead",
        "video_play",
        "video_complete",
    ):
        if event_name not in analytics_js:
            fail(errors, f"analytics.js missing funnel event {event_name}")
    if "sessionStorage" not in analytics_js:
        fail(errors, "analytics.js must persist attribution in sessionStorage")
    if "requestIdleCallback" not in analytics_js:
        fail(errors, "analytics.js must load optional providers after idle/load")
    if "location: true" not in analytics_js:
        fail(errors, "analytics.js must keep location in the PII field blocklist")
    if "placement:" not in analytics_js:
        fail(errors, "analytics.js funnel events must send a placement parameter")
    if re.search(r'dispatch\([^)]*location:', analytics_js):
        fail(errors, "analytics.js must not send location as a funnel event parameter")
    if "video[data-video-id]" not in analytics_js:
        fail(errors, "analytics.js must listen for play and ended on video[data-video-id]")
    if "data-video-id" not in analytics_js or "video:" not in analytics_js:
        fail(errors, "analytics.js must send the data-video-id value on overview video events")
    if "how-it-works" not in analytics_js:
        fail(errors, "analytics.js must send placement=how-it-works on overview video events")
    if "bindOverviewVideo" not in site_js or "video.play()" not in site_js:
        fail(errors, "site.js must wire the click-to-play overview video button")
    if "shoalsAnalytics.trackForm" not in site_js:
        fail(errors, "site.js must report valid form submissions to analytics.js")
    if "trackFormSuccess" not in site_js or "trackFormError" not in site_js:
        fail(errors, "site.js must report form submit success and error to analytics.js")
    for field in ATTRIBUTION_FIELDS:
        if field not in site_js:
            fail(errors, f"site.js must submit attribution field {field}")

    services = config.get("services", {})
    expected = set(EXPECTED_PHONES)
    if set(services) != expected:
        fail(errors, "site-config.json must define the five service keys")
    for key, slot in services.items():
        for field in ("phone", "phoneDisplay", "phoneActive", "formEndpoint", "tradeTag", "subjectPrefix"):
            if field not in slot:
                fail(errors, f"{key} missing {field}")
        want = EXPECTED_PHONES[key]
        if slot.get("formEndpoint") != "https://formspree.io/f/mpprodnv":
            fail(errors, f"{key} formEndpoint must be the live Formspree URL")
        if slot.get("phoneActive") is not True:
            fail(errors, f"{key} phoneActive must be true")
        if slot.get("phone") != want["phone"]:
            fail(errors, f"{key} phone must be {want['phone']}")
        if slot.get("phoneDisplay") != want["phoneDisplay"]:
            fail(errors, f"{key} phoneDisplay must be {want['phoneDisplay']}")
        if tel_href(slot.get("phone", "")) != f"tel:{want['phone']}":
            fail(errors, f"{key} tel: link would be invalid")
        if want["phone"] not in config_js or want["phoneDisplay"] not in config_js:
            fail(errors, f"config.js missing live number for {key}")

    scan_files = list(ROOT.rglob("*"))
    for path in scan_files:
        if not path.is_file():
            continue
        if ".git" in path.parts or "node_modules" in path.parts:
            continue
        if path.suffix.lower() not in {".html", ".css", ".js", ".json", ".xml", ".txt", ".md", ".svg", ".py", ".mjs"} and path.name not in {
            "CNAME",
            ".nojekyll",
        }:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = str(path.relative_to(ROOT))
        hit = hashed_hit(text)
        if hit:
            fail(errors, f"blocked brand or personal-name hash {hit} in {rel}")
        if path.suffix.lower() in {".html", ".css", ".js", ".json"}:
            lowered_scan = text.lower()
            blocked_brand = "project" + "crewai"
            blocked_brand_spaced = "project" + " crew"
            if blocked_brand in lowered_scan or blocked_brand_spaced in lowered_scan:
                fail(errors, f"{rel} must contain zero blocked brand mentions")
            for host in THIRD_PARTY_ANALYTICS_HOSTS:
                if host in lowered_scan and path.suffix.lower() in {".html", ".json"}:
                    fail(errors, f"{rel} must not hardcode optional analytics host {host}")
        if path.suffix.lower() in {".py", ".mjs"}:
            continue
        for pattern in FORBIDDEN:
            if re.search(pattern, text, flags=re.IGNORECASE):
                fail(errors, f"forbidden pattern {pattern!r} in {path.relative_to(ROOT)}")

    home = (ROOT / "index.html").read_text(encoding="utf-8")
    title_match = re.search(r"<title>(.*?)</title>", home)
    if not title_match or len(title_match.group(1).replace("&amp;", "&")) > 60:
        fail(errors, "home page title must be 60 characters or fewer")
    if f"<h1>{HOME_H1}</h1>" not in home:
        fail(errors, "home page H1 is not the required pre-launch heading")
    for town_id in ("florence", "muscle-shoals", "killen", "tuscumbia", "sheffield", "rogersville"):
        if f'id="{town_id}"' not in home:
            fail(errors, f"home page missing town anchor #{town_id}")
    trades_at = home.find('id="services"')
    how_at = home.find('id="how-it-works"')
    area_at = home.find('id="service-area"')
    callback_at = home.find('id="callback"')
    matching_at = home.find('id="how-matching-works"')
    towns_at = home.find('id="towns"')
    home_faq_at = home.find('id="faq"')
    if trades_at == -1 or how_at == -1 or how_at < trades_at:
        fail(errors, "home page #how-it-works video section must sit below the trade cards")
    if matching_at != -1:
        fail(errors, "home page must retire the duplicate #how-matching-works band")
    if towns_at != -1:
        fail(errors, "home page must not keep the long #towns band")
    if home_faq_at != -1:
        fail(errors, "home page must move the homeowner FAQ accordion off the homepage")
    if not (trades_at < how_at < area_at < callback_at):
        fail(errors, "home page bands must run services, how-it-works, service-area, then callback")
    if home.count("<section") != 5:
        fail(errors, f"home page must contain exactly 5 focused bands, got {home.count('<section')}")
    how_section = home[how_at : area_at if area_at != -1 else how_at + 3500]
    for needle in (
        'class="section video-section"',
        'preload="none"',
        'playsinline',
        'poster="assets/media/shoals-overview-poster.jpg"',
        'data-video-id="shoals-overview"',
        'src="assets/media/shoals-overview-720p.mp4"',
        'class="video-play-btn"',
        'aria-label="Play 65-second Shoals Contractors overview video"',
        "Watch · 1:05",
        "65-SECOND OVERVIEW",
        "How Shoals Contractors works",
        "Tell us what you need.",
        "Your request goes to an independent local contractor in that trade.",
        "The contractor talks with you directly",
        "Using Shoals Contractors is free for homeowners. We are not the contractor, we don't set prices, and we don't guarantee a contractor's work or schedule. Before you hire anyone, ask to see their Alabama license, insurance, or permit for the work.",
        'href="#callback"',
        "Request a call back",
    ):
        if needle not in how_section:
            fail(errors, f"home page #how-it-works missing {needle}")
    if "autoplay" in how_section.lower():
        fail(errors, "home page overview video must not autoplay")
    if home.count('id="how-it-works"') != 1:
        fail(errors, "home page must contain exactly one #how-it-works section")
    for town_name in (
        "Florence",
        "Muscle Shoals",
        "Sheffield",
        "Tuscumbia",
        "Killen",
        "Rogersville",
        "Lexington",
        "Cherokee",
        "Leighton",
        "Town Creek",
        "Waterloo",
        "Greenhill",
    ):
        if town_name not in home[area_at:callback_at]:
            fail(errors, f"home page service-area strip missing {town_name}")
    if 'href="./faq/"' not in home or 'href="./for-contractors/"' not in home:
        fail(errors, "home page must link to /faq/ and /for-contractors/")

    septic = (ROOT / "septic" / "index.html").read_text(encoding="utf-8")
    if f"<h1>{SEPTIC_H1}</h1>" not in septic:
        fail(errors, "septic page H1 is not the required referrals heading")

    for page in HTML_PAGES:
        html = page.read_text(encoding="utf-8")
        rel = str(page.relative_to(ROOT))
        if "footer-credit" in html:
            fail(errors, f"{rel} still contains a footer-credit element")
        lowered = html.lower()
        blocked_brand = "project" + "crewai"
        blocked_brand_spaced = "project" + " crew"
        if lowered.count(blocked_brand) != 0 or lowered.count(blocked_brand_spaced) != 0:
            fail(errors, f"{rel} must contain zero blocked brand mentions")
        if GOATCOUNTER not in html:
            fail(errors, f"GoatCounter script missing on {page.relative_to(ROOT)}")
        config_at = html.find("window.goatcounter")
        referrer_at = html.find("window.goatcounter.referrer")
        count_at = html.find('src="https://gc.zgo.at/count.js"')
        pixel_at = html.find("https://shoalscontractors.goatcounter.com/count?p=")
        if config_at == -1 or referrer_at == -1 or count_at == -1 or not (config_at < referrer_at < count_at):
            fail(errors, f"{rel} must define the GoatCounter referrer callback before count.js")
        if "no_onload" in html or "no_events" in html:
            fail(errors, f"{rel} must not disable GoatCounter onload or events")
        if "utm_source" not in html or "utm_medium" not in html or "utm_campaign" not in html or "document.referrer" not in html:
            fail(errors, f"{rel} GoatCounter referrer callback must read campaign params and document.referrer")
        if pixel_at == -1 or "<noscript>" not in html[max(0, pixel_at - 80) : pixel_at]:
            fail(errors, f"{rel} missing GoatCounter noscript pixel fallback")
        if 'width="1" height="1" style="position:absolute;left:-9999px" alt=""' not in html:
            fail(errors, f"{rel} GoatCounter noscript pixel must be a hidden 1x1 image")
        if page.name == "404.html" and "p=%2F404.html" not in html:
            fail(errors, "404.html GoatCounter pixel must use p=/404.html")
        if "data-goatcounter-click" in html:
            fail(errors, f"{rel} must not double-bind data-goatcounter-click")
        if "assets/js/analytics.js" not in html:
            fail(errors, f"GoatCounter event script missing on {page.relative_to(ROOT)}")
        if '<main id="main"' not in html or 'tabindex="-1"' not in html[html.find("<main") : html.find("<main") + 80]:
            fail(errors, f"{page.relative_to(ROOT)} main landmark must be keyboard-focusable")
        if page.name != "404.html":
            for tag in OG_TAGS:
                if tag not in html:
                    fail(errors, f"{page.relative_to(ROOT)} missing social tag {tag}")
        else:
            if 'name="robots" content="noindex, nofollow"' not in html:
                fail(errors, "404.html must be noindex, nofollow")
            if 'rel="canonical"' in html:
                fail(errors, "404.html must not include a canonical link")
            if "location.pathname.startsWith('/shoals-contractors/')" not in html:
                fail(errors, "404.html must set a base href for nested GitHub Pages paths")
            head = html.split("</head>", 1)[0]
            script_at = head.find("shoals-contractors/")
            link_at = head.find("<link")
            if script_at == -1 or (link_at != -1 and script_at > link_at):
                fail(errors, "404.html base script must appear before any stylesheet or link")
            if "assets/css/site.css" not in html or "assets/js/site.js" not in html:
                fail(errors, "404.html must load site CSS and JS")
            if "assets/js/analytics.js" not in html:
                fail(errors, "404.html must load analytics.js")
        if 'aria-controls="trades-menu"' not in html or 'id="trades-toggle"' not in html:
            fail(errors, f"{rel} missing accessible Trades dropdown")
        if 'aria-expanded="false"' not in html:
            fail(errors, f"{rel} Trades dropdown must start with aria-expanded=false")
        for trade_href in (
            "mobile-home-setup/",
            "boat-docks/",
            "septic/",
            "water-wells/",
            "wildlife-removal/",
        ):
            if trade_href not in html:
                fail(errors, f"{rel} nav missing trade link {trade_href}")
        if "How It Works" not in html or "For Contractors" not in html or ">FAQ<" not in html:
            fail(errors, f"{rel} missing How It Works, FAQ, or For Contractors nav labels")
        if "Request Callback" not in html:
            fail(errors, f"{rel} missing header Request Callback button")
        if "Request a Call Back" in html:
            fail(errors, f"{rel} still uses the wrapping Request a Call Back label")
        if 'href="faq/"' in html or 'href="for-contractors/"' in html:
            if page.parent != ROOT:
                fail(errors, f"{rel} must use relative parent paths for FAQ and For Contractors")
        if DISCLOSURE_CORE not in html:
            fail(errors, f"above-the-fold disclosure missing on {page.relative_to(ROOT)}")
        if 'class="disclosure"' not in html:
            fail(errors, f"disclosure block missing on {page.relative_to(ROOT)}")
        disclosure_at = html.find('class="disclosure"')
        h1_at = html.find("<h1")
        if disclosure_at == -1 or h1_at == -1 or disclosure_at > h1_at:
            fail(errors, f"disclosure is not before the H1 on {page.relative_to(ROOT)}")
        if re.search(r"\[[A-Z0-9 _:-]{3,}\]", html):
            fail(errors, f"raw placeholder brackets in {page.relative_to(ROOT)}")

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
        lowered = html.lower()
        for phrase in (
            "coming soon",
            "activating soon",
            "arriving soon",
            "draft for legal review",
            "to be posted before launch",
            "not connected to an inbox yet",
        ):
            if phrase in lowered:
                fail(errors, f"{page.relative_to(ROOT)} still contains placeholder copy: {phrase}")
        if "activating soon" in lowered or "arriving soon" in lowered:
            fail(errors, f"{page.relative_to(ROOT)} must contain zero activating soon or arriving soon phone-line copy")
        if "freebuff.site" in html.lower():
            fail(errors, f"{rel} must contain zero freebuff.site URLs")
        if "mailto:info@shoalscontractors.com" not in html:
            fail(errors, f"{page.relative_to(ROOT)} missing mailto contact link")
        footer_match = re.search(r'<footer class="site-footer">.*?</footer>', html, flags=re.S)
        if not footer_match or FACEBOOK_LINK not in footer_match.group(0):
            fail(errors, f"{page.relative_to(ROOT)} missing footer Facebook link")
        if html.count(FACEBOOK_LINK) != 1:
            fail(errors, f"{page.relative_to(ROOT)} must contain the Facebook footer link exactly once")
        if FACEBOOK_URL not in blob or '"sameAs"' not in blob:
            fail(errors, f"{page.relative_to(ROOT)} JSON-LD missing Organization sameAs Facebook URL")

    form_pages = TRADE_PAGES + [ROOT / "index.html", ROOT / "for-contractors" / "index.html"]
    for page in form_pages:
        html = page.read_text(encoding="utf-8")
        rel_privacy = "./privacy/" if page.name == "index.html" and page.parent == ROOT else "../privacy/"
        rel_terms = "./terms/" if page.name == "index.html" and page.parent == ROOT else "../terms/"
        for needle in (
            'name="name"',
            'name="phone"',
            'name="location"',
            'name="consent"',
            'name="_gotcha"',
            'action="https://formspree.io/f/mpprodnv"',
            'name="service"',
            'name="consent_version"',
            'name="page_url"',
            'name="submitted_at"',
            'data-clarity-mask="true"',
            "callback-form",
            'method="post"',
            'inputmode="tel"',
            "<noscript>",
            CONSENT_CORE,
            f'href="{rel_privacy}"',
            f'href="{rel_terms}"',
            "I have read the",
            "Privacy Policy",
            "Terms of Use",
        ):
            if needle not in html:
                fail(errors, f"{page.relative_to(ROOT)} missing form field or consent copy {needle}")
        if 'type="checkbox"' not in html or "required" not in html:
            fail(errors, f"{page.relative_to(ROOT)} missing required consent checkbox")
        consent_at = html.find('name="consent"')
        window = html[max(0, consent_at - 80) : consent_at + 80]
        if "checked" in window:
            fail(errors, f"{page.relative_to(ROOT)} consent checkbox must be unchecked by default")
        if 'name="consent_version" value="2026-12-22-v2"' not in html:
            fail(errors, f"{page.relative_to(ROOT)} missing consent_version 2026-12-22-v2")
        for field in ATTRIBUTION_FIELDS:
            if f'name="{field}"' not in html:
                fail(errors, f"{page.relative_to(ROOT)} missing hidden attribution field {field}")
        if page.parent.name == "boat-docks":
            if 'name="job_type"' not in html:
                fail(errors, "boat-docks form must use job_type instead of service")
            if 'id="boat-docks-jobtype" name="service"' in html:
                fail(errors, "boat-docks job type input must not use name=service")
            if 'name="urgency"' not in html:
                fail(errors, "boat-docks form must include Urgent / Routine timing")
        for display in (slot["phoneDisplay"] for slot in EXPECTED_PHONES.values()):
            if page.parent == ROOT and page.name == "index.html" and display not in html:
                fail(errors, f"home noscript fallback missing {display}")
            if page.parent.name == "for-contractors" and display not in html:
                fail(errors, f"for-contractors noscript fallback missing {display}")
        if page.parent.name in EXPECTED_PHONES and EXPECTED_PHONES[page.parent.name]["phoneDisplay"] not in html:
            fail(errors, f"{page.relative_to(ROOT)} noscript fallback missing live number")

    for page in TRADE_PAGES:
        html = page.read_text(encoding="utf-8")
        if "data-phone-slot" not in html:
            fail(errors, f"{page.relative_to(ROOT)} missing tap-to-call slot")
        if "Towns we cover" not in html:
            fail(errors, f"{page.relative_to(ROOT)} missing town coverage section")
        h1_match = re.search(r"<h1>.*?</h1>\s*<p class=\"hero-subline\">(.*?)</p>", html, flags=re.S)
        if not h1_match or h1_match.group(1) != REFERRAL_SUBLINE:
            fail(errors, f"{page.relative_to(ROOT)} missing referral subline directly under the H1")

    faq_html = (ROOT / "faq" / "index.html").read_text(encoding="utf-8")
    contractors_html = (ROOT / "for-contractors" / "index.html").read_text(encoding="utf-8")
    if 'rel="canonical" href="https://shoalscontractors.com/faq/"' not in faq_html:
        fail(errors, "faq/index.html canonical must be https://shoalscontractors.com/faq/")
    if "p=%2Ffaq%2F" not in faq_html:
        fail(errors, "faq/index.html GoatCounter pixel must use p=/faq/")
    if 'href="../#callback"' not in faq_html:
        fail(errors, "faq/index.html must CTA to /#callback")
    if "FAQPage" not in faq_html:
        fail(errors, "faq/index.html must include FAQPage JSON-LD")
    if 'rel="canonical" href="https://shoalscontractors.com/for-contractors/"' not in contractors_html:
        fail(errors, "for-contractors/index.html canonical must be https://shoalscontractors.com/for-contractors/")
    if "p=%2Ffor-contractors%2F" not in contractors_html:
        fail(errors, "for-contractors/index.html GoatCounter pixel must use p=/for-contractors/")
    if "mailto:info@shoalscontractors.com" not in contractors_html:
        fail(errors, "for-contractors/index.html must include the contact email")
    if "callback-form" not in contractors_html:
        fail(errors, "for-contractors/index.html must include the callback form")
    if 'data-shoals-embed="join"' not in contractors_html or f"{MEMBERSHIP_APP_URL}/embed.js" not in contractors_html:
        fail(errors, "for-contractors/index.html must embed the membership application")
    if f"{MEMBERSHIP_APP_URL}/#/join" not in contractors_html:
        fail(errors, "for-contractors/index.html noscript fallback must open the membership join URL")
    if MEMBERSHIP_APP_URL != "https://members.shoalscontractors.com":
        fail(errors, "membership app URL must be https://members.shoalscontractors.com")
    founding_banner_copy = (
        "The first Founding Members to join start with a 14-day free proof test before billing "
        "starts, then receive an exclusive 1-year discounted rate "
        "(monthly or annual billing; pricing varies by trade and placement). "
        "Standard rates apply after Year 1."
    )
    if 'class="founding-members-banner"' not in contractors_html:
        fail(errors, "for-contractors/index.html must show the Founding Members banner")
    if "<strong>Founding Members:</strong>" not in contractors_html:
        fail(errors, "for-contractors/index.html Founding Members banner must keep the required label")
    if founding_banner_copy not in contractors_html:
        fail(errors, "for-contractors/index.html Founding Members banner copy is not exact")
    membership_at = contractors_html.find('id="membership"')
    banner_at = contractors_html.find('class="founding-members-banner"')
    embed_at = contractors_html.find('data-shoals-embed="join"')
    if membership_at == -1 or banner_at == -1 or embed_at == -1 or not (membership_at < banner_at < embed_at):
        fail(errors, "Founding Members banner must sit with the membership signup, before the join embed")
    banner_html = contractors_html[banner_at:embed_at] if banner_at != -1 and embed_at != -1 else ""
    if re.search(r"\$\d", banner_html):
        fail(errors, "Founding Members banner must not list a flat dollar price")

    directory_html = (ROOT / "directory" / "index.html").read_text(encoding="utf-8")
    if 'rel="canonical" href="https://shoalscontractors.com/directory/"' not in directory_html:
        fail(errors, "directory/index.html canonical must be https://shoalscontractors.com/directory/")
    if "p=%2Fdirectory%2F" not in directory_html:
        fail(errors, "directory/index.html GoatCounter pixel must use p=/directory/")
    directory_live = re.sub(r"<!--.*?-->", "", directory_html, flags=re.S)
    if 'data-shoals-embed="directory"' in directory_live or (
        f"{MEMBERSHIP_APP_URL}/embed.js" in directory_live and 'data-shoals-embed="join"' not in directory_live
    ):
        fail(errors, "directory/index.html must not load the empty member directory embed")
    if "Founding Member Directory Opening Soon" not in directory_html:
        fail(errors, "directory/index.html must show the founding member opening-soon headline")
    if "Apply to Claim Your Position as a Contractor" not in directory_html:
        fail(errors, "directory/index.html must include the founding contractor application CTA")
    if 'data-shoals-embed="directory"' not in directory_html:
        fail(errors, "directory/index.html must leave a comment noting where the directory embed can be re-enabled")
    if f"{MEMBERSHIP_APP_URL}/embed.js" not in directory_html or f"{MEMBERSHIP_APP_URL}/#/directory" not in directory_html:
        fail(errors, "directory/index.html paused restore snippet must use the live membership app URL")
    if 'href="../for-contractors/#membership"' not in directory_html:
        fail(errors, "directory/index.html must link to the membership application")

    privacy_html = (ROOT / "privacy" / "index.html").read_text(encoding="utf-8")
    terms_html = (ROOT / "terms" / "index.html").read_text(encoding="utf-8")
    if "December 31, 2026" not in privacy_html or "Last updated" not in privacy_html:
        fail(errors, "privacy/index.html must show Last updated December 31, 2026")
    if "December 31, 2026" not in terms_html:
        fail(errors, "terms/index.html missing effective date December 31, 2026")
    if "Inbound calls to our automated receptionist/assistant may be recorded or transcribed" not in privacy_html:
        fail(errors, "privacy/index.html must keep the call-recording disclosure")
    for legal, legal_html in (
        (ROOT / "privacy" / "index.html", privacy_html),
        (ROOT / "terms" / "index.html", terms_html),
    ):
        if "Business mailing address" in legal_html or "P.O." in legal_html:
            fail(errors, f"{legal.relative_to(ROOT)} should omit mailing address until one exists")

    privacy = (ROOT / "privacy" / "index.html").read_text(encoding="utf-8")
    if "Independent local contractors" not in privacy:
        fail(errors, "privacy policy must explain sharing quote-form data with contractors")
    for clause in PRIVACY_CLAUSES:
        if clause not in privacy:
            fail(errors, f"privacy policy missing required clause: {clause}")
    fallback = "the provider that runs this part of the service, once connected"
    if privacy.count(fallback) > 1:
        fail(errors, "privacy policy repeats the inactive provider fallback")
    if "GitHub, Inc." not in privacy:
        fail(errors, "privacy policy must name GitHub, Inc.")
    if "Draft" in privacy:
        fail(errors, "privacy policy must not contain Draft labels")
    if "info@shoalscontractors.com" not in privacy:
        fail(errors, "privacy policy must keep info@shoalscontractors.com")
    if "privacy.microsoft.com/privacystatement" not in privacy:
        fail(errors, "privacy policy must link the Microsoft Privacy Statement")
    if "policies.google.com/technologies/partner-sites" not in privacy:
        fail(errors, "privacy policy must link Google Privacy & Terms")
    terms = (ROOT / "terms" / "index.html").read_text(encoding="utf-8")
    if "Alabama law" not in terms:
        fail(errors, "terms must state Alabama governing law")
    if "don't guarantee any contractor's work" not in terms and "do not warrant" not in terms.lower() and "will be satisfactory" not in terms:
        fail(errors, "terms must disclaim warranty on contractor work")
    for clause in TERMS_CLAUSES:
        if clause not in terms:
            fail(errors, f"terms missing required clause: {clause}")

    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    url_count = sitemap.count("<url>")
    if url_count != 11 or len(re.findall(r"<lastmod>\d{4}-\d{2}-\d{2}</lastmod>", sitemap)) != url_count:
        fail(errors, "sitemap.xml must list 11 URLs, each with a lastmod date")
    if sitemap.count("<lastmod>2026-12-30</lastmod>") != 2:
        fail(errors, "sitemap.xml must set lastmod 2026-12-30 on for-contractors and directory")
    sitemap_locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
    expected_locs = [
        "https://shoalscontractors.com/",
        "https://shoalscontractors.com/mobile-home-setup/",
        "https://shoalscontractors.com/boat-docks/",
        "https://shoalscontractors.com/septic/",
        "https://shoalscontractors.com/water-wells/",
        "https://shoalscontractors.com/wildlife-removal/",
        "https://shoalscontractors.com/faq/",
        "https://shoalscontractors.com/for-contractors/",
        "https://shoalscontractors.com/directory/",
        "https://shoalscontractors.com/privacy/",
        "https://shoalscontractors.com/terms/",
    ]
    if sitemap_locs != expected_locs:
        fail(errors, "sitemap.xml must list every live public HTML page")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if "User-agent: *" not in robots or "Allow: /" not in robots:
        fail(errors, "robots.txt must allow all crawlers")
    if "Disallow:" in robots:
        fail(errors, "robots.txt must not disallow crawlers")
    if "Sitemap: https://shoalscontractors.com/sitemap.xml" not in robots:
        fail(errors, "robots.txt must reference https://shoalscontractors.com/sitemap.xml")
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    if not llms.startswith("# Shoals Contractors\n"):
        fail(errors, "llms.txt must start with the site name as an H1")
    if "\n> " not in llms:
        fail(errors, "llms.txt must include a summary blockquote")
    if "referral service" not in llms.lower() or "not a licensed contractor" not in llms.lower():
        fail(errors, "llms.txt must state that Shoals Contractors is a referral service, not a licensed contractor")
    if "404.html" in llms:
        fail(errors, "llms.txt must not list the noindex 404 page")
    for loc in expected_locs:
        if loc not in llms:
            fail(errors, f"llms.txt missing sitemap URL {loc}")
    key_files = sorted(ROOT.glob("[0-9a-f]" * 32 + ".txt"))
    if len(key_files) != 1:
        fail(errors, "site root must contain exactly one 32-character IndexNow key file")
    else:
        key_file = key_files[0]
        key = key_file.stem
        key_body = key_file.read_text(encoding="utf-8")
        if key_body.strip() != key or key_body.strip() != key.lower() or len(key) != 32:
            fail(errors, f"{key_file.name} must contain only the IndexNow key")
        if not re.fullmatch(r"[0-9a-f]{32}", key):
            fail(errors, "IndexNow key must be 32 lowercase hexadecimal characters")
    css = (ROOT / "assets" / "css" / "site.css").read_text(encoding="utf-8")
    if "footer-credit" in css:
        fail(errors, "CSS must not keep unused footer-credit rules")
    if "scroll-padding-top: 92px" not in css or "scroll-margin-top: 92px" not in css:
        fail(errors, "CSS must keep anchored headings clear of the sticky header")
    if "#766f63" not in css:
        fail(errors, "form control borders must use the darker WCAG-compliant color")
    if 'event.key !== "Escape"' not in site_js and "Escape" not in site_js:
        fail(errors, "site.js must close the mobile menu on Escape")
    if "nav-dropdown-toggle" not in site_js or "trades-menu" not in site_js:
        fail(errors, "site.js must wire the Trades dropdown")
    if "bindStickyBarVisibility" not in site_js or "IntersectionObserver" not in site_js:
        fail(errors, "site.js must reveal the mobile sticky bar with IntersectionObserver")
    if "hero-cta-row" not in site_js:
        fail(errors, "site.js must watch the hero CTA block before showing the sticky bar")
    if "faq" not in analytics_js or "for-contractors" not in analytics_js:
        fail(errors, "analytics.js must recognize FAQ and For Contractors pages")
    if "at least 10 digits" not in site_js:
        fail(errors, "site.js must validate phone numbers with at least 10 digits")
    if "prefers-reduced-motion" not in css:
        fail(errors, "CSS must respect prefers-reduced-motion")
    if ".video-play-btn" not in css or ".video-card" not in css:
        fail(errors, "CSS must style the overview video card and play button")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if MEMBERSHIP_APP_URL not in readme:
        fail(errors, "README.md must document the live membership app URL")
    if "freebuff.site" in readme.lower():
        fail(errors, "README.md must contain zero freebuff.site URLs")
    if "`video_play`" not in readme or "`video_complete`" not in readme:
        fail(errors, "README.md must document video_play and video_complete events")
    for needle in (
        "phone-click/<trade>",
        "email-click/<page-slug>",
        "trade-card-click/<trade>",
        "nav-click/<slug>",
        "cta-click/<placement>",
        "form-start/<trade>",
        "form-submit/<trade>",
        "form-validation-error/<trade>",
        "outbound-click/<hostname>",
        "scroll-depth/<page-slug>",
        "section-view/<page-slug>",
        "video-play/shoals-overview",
        "video-progress-50/shoals-overview",
        "video-complete/shoals-overview",
        "404-not-found/<sanitized-path>",
        "gc.zgo.at/count.js",
        "noscript",
    ):
        if needle not in readme:
            fail(errors, f"README.md must document GoatCounter capability {needle}")

    slash_files = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or "node_modules" in path.parts:
            continue
        if path.suffix.lower() not in {".html", ".js", ".json", ".py", ".xml", ".txt", ".md", ".mjs"}:
            continue
        slash_files.append(path)
    for path in slash_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = str(path.relative_to(ROOT))
        for candidate in collect_url_candidates(text):
            missing = route_missing_slash(candidate)
            if missing:
                fail(errors, f"{rel} internal route missing trailing slash: {missing}")
        if path.suffix.lower() in {".html", ".xml", ".txt", ".md", ".json"}:
            for route in DIRECTORY_ROUTES:
                if re.search(rf"https://shoalscontractors\.com/{re.escape(route)}(?!/)", text):
                    fail(errors, f"{rel} absolute URL missing trailing slash for /{route}/")

    for page in HTML_PAGES:
        html = page.read_text(encoding="utf-8")
        rel = str(page.relative_to(ROOT))
        if 'class="sticky-bar"' not in html or "Request Callback" not in html:
            fail(errors, f"{rel} missing two-button sticky conversion bar")
        if page in CONVERSION_PAGES or page in MAIN_CALL_PAGES:
            if 'class="hero-cta-row"' not in html:
                fail(errors, f"{rel} missing above-the-fold hero CTA row")
            if 'href="#callback"' not in html and 'href="../#callback"' not in html and 'href="./#callback"' not in html:
                fail(errors, f"{rel} missing callback jump link")
        if page in MAIN_CALL_PAGES:
            if 'href="tel:+12568040061"' not in html or "(256) 804-0061" not in html:
                fail(errors, f"{rel} missing tap-to-call (256) 804-0061")
        if page in TRADE_PAGES:
            want = EXPECTED_PHONES[page.parent.name]
            if f'href="tel:{want["phone"]}"' not in html or want["phoneDisplay"] not in html:
                fail(errors, f"{rel} missing trade tap-to-call {want['phoneDisplay']}")
        if page in TRADE_PAGES or page == ROOT / "index.html" or page == ROOT / "for-contractors" / "index.html":
            if 'inputmode="tel"' not in html:
                fail(errors, f"{rel} callback form missing inputmode=tel")

    if errors:
        print("QA FAIL")
        for item in errors:
            print(" -", item)
        return 1

    print("QA PASS")
    print(f"Checked {len(HTML_PAGES)} HTML pages, config, SEO files, live phones, consent, legal copy, and relative links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
