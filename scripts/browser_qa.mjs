import puppeteer from "puppeteer-core";
import fs from "node:fs";
import path from "node:path";

const BASE = process.env.QA_BASE || "http://127.0.0.1:8080";
const ARTIFACTS = "/opt/cursor/artifacts";
const PAGES = [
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
  "/404.html",
];
const TRADE_ROUTES = {
  "/mobile-home-setup/": { display: "(256) 588-9975", tel: "tel:+12565889975" },
  "/boat-docks/": { display: "(256) 607-8224", tel: "tel:+12566078224" },
  "/septic/": { display: "(256) 314-9525", tel: "tel:+12563149525" },
  "/water-wells/": { display: "(256) 818-3536", tel: "tel:+12568183536" },
  "/wildlife-removal/": { display: "(256) 871-4073", tel: "tel:+12568714073" },
};
const HOME_TELS = Object.values(TRADE_ROUTES).map((item) => item.tel);
const VIEWPORTS = [
  { name: "desktop-1440", width: 1440, height: 900 },
  { name: "tablet-768", width: 768, height: 1024 },
  { name: "mobile-430", width: 430, height: 932 },
  { name: "mobile-390", width: 390, height: 844 },
  { name: "mobile-375", width: 375, height: 667 },
  { name: "mobile-320", width: 320, height: 720 },
];
const MAIN_TEL = "tel:+12568040061";
const MAIN_DISPLAY = "(256) 804-0061";
const CONVERSION_ROUTES = new Set([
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
]);
const PHONE_DISCLAIMER =
  "Calls to this number are routed to an independent local contractor or to our referral line. Shoals Contractors is a referral service, not the contractor.";
const HOME_H1 = "Find Independent Local Contractors in Lauderdale & Colbert Counties";
const SEPTIC_H1 = "Septic Pumping & Service Referrals in Lauderdale & Colbert Counties";
const REFERRAL_SUBLINE =
  "Referral only — Shoals Contractors connects homeowners with independent, third-party local contractors and does not perform work or hold a trade license.";
const ATTRIBUTION_FIELDS = [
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
];
const OPTIONAL_ANALYTICS_HOSTS = [
  "googletagmanager.com",
  "google-analytics.com",
  "clarity.ms",
  "connect.facebook.net",
];
const GA4_SCRIPT = "googletagmanager.com/gtag/js?id=G-RR1FZL7L38";
const CLARITY_SCRIPT = "clarity.ms/tag/zzuglaebj2";
const META_HOST = "connect.facebook.net";

async function stubOptionalAnalytics(page, hits, mediaHits) {
  await page.setRequestInterception(true);
  page.on("request", (req) => {
    const url = req.url();
    if (mediaHits && /\.mp4(\?|$)/i.test(url)) mediaHits.push(url);
    if (url.includes("gc.zgo.at/count.js")) {
      req.respond({
        status: 200,
        contentType: "application/javascript",
        body: "window.goatcounter=window.goatcounter||{};window.goatcounter.count=window.goatcounter.count||function(payload){(window.__gcEvents=window.__gcEvents||[]).push(payload);};",
      }).catch(() => {});
      return;
    }
    if (OPTIONAL_ANALYTICS_HOSTS.some((host) => url.includes(host))) {
      hits.push(url);
      req.respond({
        status: 200,
        contentType: "application/javascript",
        body: "/* shoals qa stub: do not contact live analytics dashboards */",
      }).catch(() => {});
      return;
    }
    req.continue().catch(() => {});
  });
}

async function waitForLiveAnalytics(hits, timeoutMs = 4500) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    const ga4 = hits.some((url) => url.includes(GA4_SCRIPT));
    const clarity = hits.some((url) => url.includes(CLARITY_SCRIPT));
    if (ga4 && clarity) return;
    await new Promise((resolve) => setTimeout(resolve, 150));
  }
}

function documentPixelPath(route, html) {
  const encoded = route.replace(/\//g, "%2F");
  return html.includes(`p=${encoded}`) || html.includes(`p=${encodeURIComponent(route)}`);
}

function assertNormalAnalytics(label, hits) {
  if (!hits.some((url) => url.includes(GA4_SCRIPT))) {
    failures.push(`${label} missing GA4 request ${GA4_SCRIPT}: ${hits.join(", ") || "none"}`);
  }
  if (!hits.some((url) => url.includes(CLARITY_SCRIPT))) {
    failures.push(`${label} missing Clarity request ${CLARITY_SCRIPT}: ${hits.join(", ") || "none"}`);
  }
  if (hits.some((url) => url.includes(META_HOST))) {
    failures.push(`${label} Meta Pixel request fired while metaPixelId is empty: ${hits.join(", ")}`);
  }
}

function relLum(hex) {
  const h = hex.replace("#", "");
  const rgb = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  const lin = rgb.map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
}

function contrast(a, b) {
  const L1 = relLum(a);
  const L2 = relLum(b);
  const [hi, lo] = L1 > L2 ? [L1, L2] : [L2, L1];
  return (hi + 0.05) / (lo + 0.05);
}

function parseRgb(value) {
  const m = String(value).match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
  if (!m) return null;
  return [Number(m[1]), Number(m[2]), Number(m[3])];
}

function relLumRgb(rgb) {
  const lin = rgb.map((c) => {
    const s = c / 255;
    return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
}

function contrastRgb(fg, bg) {
  const L1 = relLumRgb(fg);
  const L2 = relLumRgb(bg);
  const [hi, lo] = L1 > L2 ? [L1, L2] : [L2, L1];
  return (hi + 0.05) / (lo + 0.05);
}

fs.mkdirSync(ARTIFACTS, { recursive: true });

const browser = await puppeteer.launch({
  executablePath: "/usr/local/bin/google-chrome",
  headless: "new",
  args: ["--no-sandbox", "--disable-gpu", "--hide-scrollbars"],
});

const failures = [];

for (const vp of VIEWPORTS) {
  const page = await browser.newPage();
  await page.setViewport({ width: vp.width, height: vp.height, deviceScaleFactor: 1 });
  const consoleErrors = [];
  const optionalAnalyticsHits = [];
  const mediaHits = [];
  await stubOptionalAnalytics(page, optionalAnalyticsHits, mediaHits);
  page.on("pageerror", (err) => consoleErrors.push(String(err)));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });

  for (const route of PAGES) {
    consoleErrors.length = 0;
    optionalAnalyticsHits.length = 0;
    mediaHits.length = 0;
    const url = BASE + route;
    const resp = await page.goto(url, { waitUntil: "networkidle0", timeout: 30000 });
    if (!resp || ![200, 304].includes(resp.status())) failures.push(`${vp.name} ${route} HTTP ${resp && resp.status()}`);
    await page.waitForSelector(".disclosure", { timeout: 5000 });
    await page.waitForFunction(() => {
      const slot = document.querySelector("[data-phone-slot], [data-config='main-phone']");
      return !slot || slot.querySelector("a[href^='tel:'], .phone-status, .phone-disclaimer") || slot.textContent.trim().length > 0;
    }, { timeout: 5000 }).catch(() => {});
    await new Promise((r) => setTimeout(r, 300));
    await waitForLiveAnalytics(optionalAnalyticsHits);

    const metrics = await page.evaluate((expected) => {
      const doc = document.documentElement;
      const body = document.body;
      const overflow = Math.max(doc.scrollWidth, body.scrollWidth) - window.innerWidth;
      const disclosure = document.querySelector(".disclosure");
      const h1 = document.querySelector("h1");
      const disclosureBeforeH1 = Boolean(
        disclosure && h1 && disclosure.compareDocumentPosition(h1) & Node.DOCUMENT_POSITION_FOLLOWING
      );
      const telLinks = [...document.querySelectorAll('a[href^="tel:"]')].map((a) => a.getAttribute("href"));
      const mailLinks = [...document.querySelectorAll('a[href^="mailto:"]')].map((a) => a.getAttribute("href"));
      const visible = document.body.innerText.toLowerCase();
      const placeholders = document.body.innerText.includes("[NEED:") || document.body.innerText.includes("[PLACEHOLDER") || /\[[A-Z0-9 _:-]{3,}\]/.test(document.body.innerText)
        || visible.includes("coming soon")
        || visible.includes("activating soon")
        || visible.includes("arriving soon")
        || visible.includes("draft for legal review")
        || visible.includes("to be posted before launch")
        || visible.includes("not connected to an inbox yet");
      const forms = [...document.querySelectorAll("form.callback-form")].map((form) => ({
        action: form.getAttribute("action"),
        method: (form.getAttribute("method") || "").toLowerCase(),
        service: form.querySelector('[name="service"]') ? true : false,
        gotcha: Boolean(form.querySelector('[name="_gotcha"]')),
        clarityMask: form.getAttribute("data-clarity-mask") === "true",
        attribution: expected.fields.every((name) => Boolean(form.querySelector(`input[type="hidden"][name="${name}"]`))),
      }));
      const consent = document.querySelector('input[name="consent"]');
      const consentLabel = consent ? document.querySelector(`label[for="${consent.id}"]`) : null;
      const privacyLink = consentLabel ? [...consentLabel.querySelectorAll("a")].some((a) => /privacy\/?$/.test(a.getAttribute("href") || "")) : null;
      const termsLink = consentLabel ? [...consentLabel.querySelectorAll("a")].some((a) => /terms\/?$/.test(a.getAttribute("href") || "")) : null;
      const goat = Boolean(document.querySelector('script[data-goatcounter="https://shoalscontractors.goatcounter.com/count"]'));
      const goatConfig = [...document.scripts].some((script) => /window\.goatcounter\.referrer/.test(script.textContent || ""));
      const goatPixel = /<noscript>[\s\S]*shoalscontractors\.goatcounter\.com\/count\?p=/.test(document.documentElement.outerHTML);
      const goatClickDupes = document.querySelectorAll("[data-goatcounter-click]").length;
      const analytics = Boolean(document.querySelector('script[src*="assets/js/analytics.js"]'));
      const subline = document.querySelector(".hero-subline");
      const h1Next = h1 && h1.nextElementSibling;
      const disclaimers = [...document.querySelectorAll(".phone-disclaimer")].map((el) => el.textContent.trim());
      const liveButtons = [...document.querySelectorAll('a[href^="tel:"]')];
      const missingDisclaimer = liveButtons.some((a) => {
        const host = a.closest("[data-phone-slot], [data-sticky-cta], [data-config='main-phone'], .footer-contact") || a.parentElement;
        return !(host && host.textContent.includes(expected.disclaimer));
      });
      const footerCredit = document.querySelector(".footer-credit");
      const facebookLink = document.querySelector('.site-footer a[href="https://www.facebook.com/profile.php?id=61598329942633"]');
      const pageSource = document.documentElement.outerHTML.toLowerCase();
      const blockedBrand = ["project", "crewai"].join("");
      const blockedBrandSpaced = ["project", "crew"].join(" ");
      const freebuffHits = pageSource.split("freebuff.site").length - 1;
      const joinEmbed = document.querySelector('script[data-shoals-embed="join"]');
      const directoryEmbedLive = Boolean(document.querySelector('script[data-shoals-embed="directory"]'));
      const joinNoscript = document.documentElement.outerHTML;
      const contrastSamples = [];
      const nodes = [h1, document.querySelector(".hero-subline"), document.querySelector(".phone-disclaimer"), document.querySelector(".consent label"), document.querySelector(".legal-caps"), facebookLink, document.querySelector("#how-it-works .kicker"), document.querySelector("#how-it-works h2"), document.querySelector("#how-it-works .video-copy p"), document.querySelector(".video-play-badge")].filter(Boolean);
      for (const el of nodes) {
        const style = getComputedStyle(el);
        let bgEl = el;
        let bg = "rgba(0, 0, 0, 0)";
        while (bgEl) {
          bg = getComputedStyle(bgEl).backgroundColor;
          if (bg && bg !== "rgba(0, 0, 0, 0)" && bg !== "transparent") break;
          bgEl = bgEl.parentElement;
        }
        contrastSamples.push({
          text: (el.textContent || "").slice(0, 40),
          color: style.color,
          background: bg,
        });
      }
      return {
        overflow,
        disclosureBeforeH1,
        telLinks,
        mailLinks,
        forms,
        placeholders,
        consentChecked: consent ? consent.checked : null,
        consentRequired: consent ? consent.required : null,
        privacyLink,
        termsLink,
        goat,
        goatConfig,
        goatPixel,
        goatClickDupes,
        analytics,
        h1: h1 ? h1.textContent.trim() : "",
        subline: subline ? subline.textContent.trim() : "",
        sublineDirect: Boolean(h1Next && h1Next.classList.contains("hero-subline")),
        disclaimers,
        missingDisclaimer,
        pageUrl: document.querySelector('input[name="page_url"]')?.value || "",
        consentVersion: document.querySelector('input[name="consent_version"]')?.value || "",
        contrastSamples,
        title: document.title,
        footerCreditPresent: Boolean(footerCredit),
        blockedBrandHits: pageSource.split(blockedBrand).length - 1,
        blockedBrandSpacedHits: pageSource.split(blockedBrandSpaced).length - 1,
        facebookHref: facebookLink ? facebookLink.getAttribute("href") : "",
        facebookText: facebookLink ? facebookLink.textContent.trim() : "",
        facebookTarget: facebookLink ? facebookLink.getAttribute("target") : "",
        facebookRel: facebookLink ? facebookLink.getAttribute("rel") : "",
        freebuffHits,
        joinEmbedSrc: joinEmbed ? joinEmbed.getAttribute("src") || "" : "",
        directoryEmbedLive,
        joinNoscript,
      };
    }, { disclaimer: PHONE_DISCLAIMER, fields: ATTRIBUTION_FIELDS });

    if (metrics.overflow > 1) failures.push(`${vp.name} ${route} horizontal overflow ${metrics.overflow}px`);
    if (!metrics.disclosureBeforeH1) failures.push(`${vp.name} ${route} disclosure not before H1`);
    if (metrics.placeholders) failures.push(`${vp.name} ${route} raw placeholder visible`);
    if (metrics.consentChecked === true) failures.push(`${vp.name} ${route} consent prechecked`);
    if (metrics.consentRequired === false) failures.push(`${vp.name} ${route} consent not required`);
    if (metrics.privacyLink === false) failures.push(`${vp.name} ${route} consent missing Privacy Policy link`);
    if (metrics.termsLink === false) failures.push(`${vp.name} ${route} consent missing Terms of Use link`);
    if (!metrics.goat) failures.push(`${vp.name} ${route} GoatCounter script missing`);
    if (!metrics.goatConfig) failures.push(`${vp.name} ${route} GoatCounter referrer config missing`);
    if (!metrics.goatPixel) failures.push(`${vp.name} ${route} GoatCounter noscript pixel missing`);
    if (metrics.goatClickDupes) failures.push(`${vp.name} ${route} data-goatcounter-click would duplicate analytics.js events`);
    if (!metrics.analytics) failures.push(`${vp.name} ${route} GoatCounter event script missing`);
    if (metrics.footerCreditPresent) {
      failures.push(`${vp.name} ${route} footer-credit element is still present`);
    }
    if (metrics.blockedBrandHits !== 0 || metrics.blockedBrandSpacedHits !== 0) {
      failures.push(`${vp.name} ${route} blocked brand mention count must be 0`);
    }
    if (metrics.freebuffHits !== 0) {
      failures.push(`${vp.name} ${route} must contain zero freebuff.site URLs`);
    }
    if (route === "/for-contractors/") {
      if (metrics.joinEmbedSrc !== "https://members.shoalscontractors.com/embed.js") {
        failures.push(`${vp.name} for-contractors join embed src mismatch: ${metrics.joinEmbedSrc}`);
      }
      if (!metrics.joinNoscript.includes('href="https://members.shoalscontractors.com/#/join"')) {
        failures.push(`${vp.name} for-contractors noscript fallback must open the membership join URL`);
      }
      const founding = await page.evaluate(() => {
        const banner = document.querySelector(".founding-members-banner");
        const membership = document.querySelector("#membership");
        const embed = document.querySelector(".site-embed");
        const copy = banner ? banner.textContent.replace(/\s+/g, " ").trim() : "";
        const expected =
          "Founding Members: The first Founding Members to join receive an exclusive 1-year discounted rate (monthly or annual billing; pricing varies by trade and placement). Standard rates apply after Year 1.";
        const style = banner ? getComputedStyle(banner) : null;
        const textEl = banner && banner.querySelector("p");
        const textStyle = textEl ? getComputedStyle(textEl) : null;
        const strong = banner && banner.querySelector("strong");
        const strongStyle = strong ? getComputedStyle(strong) : null;
        const rect = banner ? banner.getBoundingClientRect() : null;
        const embedRect = embed ? embed.getBoundingClientRect() : null;
        return {
          present: Boolean(banner),
          copy,
          expected,
          afterMembership: Boolean(
            membership && banner && membership.compareDocumentPosition(banner) & Node.DOCUMENT_POSITION_FOLLOWING
          ),
          beforeEmbed: Boolean(
            banner && embed && banner.compareDocumentPosition(embed) & Node.DOCUMENT_POSITION_FOLLOWING
          ),
          visible: Boolean(rect && rect.width > 0 && rect.height > 0),
          width: rect ? rect.width : 0,
          overflow: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth,
          color: textStyle ? textStyle.color : "",
          background: style ? style.backgroundColor : "",
          strongColor: strongStyle ? strongStyle.color : "",
          dollarPrice: /\$\d/.test(copy),
          embedBeside: Boolean(embedRect && rect && Math.abs(embedRect.top - rect.bottom) < 420),
        };
      });
      if (!founding.present) failures.push(`${vp.name} for-contractors missing Founding Members banner`);
      if (founding.copy !== founding.expected) {
        failures.push(`${vp.name} for-contractors Founding Members banner copy mismatch: ${founding.copy}`);
      }
      if (!founding.afterMembership || !founding.beforeEmbed) {
        failures.push(`${vp.name} for-contractors Founding Members banner is not beside the membership signup`);
      }
      if (!founding.visible) failures.push(`${vp.name} for-contractors Founding Members banner is not visible`);
      if (founding.dollarPrice) failures.push(`${vp.name} for-contractors Founding Members banner lists a dollar price`);
      if (founding.overflow > 1) {
        failures.push(`${vp.name} for-contractors Founding Members banner overflow ${founding.overflow}px`);
      }
      if (vp.width === 1440 && founding.width > 1120) {
        failures.push(`${vp.name} for-contractors Founding Members banner wider than content wrap: ${founding.width}`);
      }
      {
        const fg = parseRgb(founding.color);
        const bg = parseRgb(founding.background);
        const ratio = fg && bg ? contrastRgb(fg, bg) : 0;
        if (ratio < 4.5) {
          failures.push(`${vp.name} for-contractors Founding Members banner contrast ${ratio.toFixed(2)}`);
        }
        const strongFg = parseRgb(founding.strongColor);
        const strongRatio = strongFg && bg ? contrastRgb(strongFg, bg) : 0;
        if (strongRatio < 4.5) {
          failures.push(`${vp.name} for-contractors Founding Members label contrast ${strongRatio.toFixed(2)}`);
        }
      }
    }
    if (route === "/directory/" && metrics.directoryEmbedLive) {
      failures.push(`${vp.name} directory must keep the live member directory embed paused`);
    }
    if (metrics.facebookHref !== "https://www.facebook.com/profile.php?id=61598329942633" || metrics.facebookText !== "Facebook" || metrics.facebookTarget !== "_blank" || metrics.facebookRel !== "noopener noreferrer") {
      failures.push(`${vp.name} ${route} footer Facebook link missing or altered`);
    }
    if (consoleErrors.length) failures.push(`${vp.name} ${route} console: ${consoleErrors.join(" | ")}`);
    if (metrics.telLinks.length === 0) failures.push(`${vp.name} ${route} missing live tel: links`);
    if ((route === "/" || route === "/faq/" || route === "/for-contractors/" || route === "/directory/" || route === "/privacy/" || route === "/terms/") && !metrics.telLinks.includes(MAIN_TEL)) {
      failures.push(`${vp.name} ${route} missing main tel ${MAIN_TEL}`);
    }
    if (metrics.telLinks.some((href) => !/^tel:\+1\d{10}$/.test(href || ""))) {
      failures.push(`${vp.name} ${route} invalid tel: link`);
    }
    if (!metrics.mailLinks.length || metrics.mailLinks.some((href) => href !== "mailto:info@shoalscontractors.com")) {
      failures.push(`${vp.name} ${route} missing or invalid mailto link`);
    }
    if (metrics.forms.some((form) => form.action !== "https://formspree.io/f/mpprodnv" || form.method !== "post" || !form.service || !form.gotcha)) {
      failures.push(`${vp.name} ${route} form is not wired for Formspree POST`);
    }
    if (metrics.forms.some((form) => !form.clarityMask || !form.attribution)) {
      failures.push(`${vp.name} ${route} form missing Clarity mask or hidden attribution fields`);
    }
    assertNormalAnalytics(`${vp.name} ${route}`, optionalAnalyticsHits);
    if (metrics.missingDisclaimer) failures.push(`${vp.name} ${route} live phone missing disclaimer`);
    if (!metrics.disclaimers.length) failures.push(`${vp.name} ${route} phone disclaimer not rendered`);
    if (metrics.disclaimers.some((text) => text !== PHONE_DISCLAIMER)) {
      failures.push(`${vp.name} ${route} phone disclaimer text mismatch`);
    }

    if (route === "/") {
      if (metrics.h1 !== HOME_H1) failures.push(`${vp.name} home H1 mismatch: ${metrics.h1}`);
      for (const tel of HOME_TELS) {
        if (!metrics.telLinks.includes(tel)) failures.push(`${vp.name} home missing ${tel}`);
      }
      if (metrics.consentVersion !== "2026-12-22-v2") failures.push(`${vp.name} home consent_version not stamped`);
      if (!metrics.pageUrl.includes(route === "/" ? "/" : route)) failures.push(`${vp.name} home page_url not stamped`);
      const videoMeta = await page.evaluate(() => {
        const section = document.querySelector("#how-it-works");
        const video = section && section.querySelector("video.overview-video");
        const button = section && section.querySelector("button.video-play-btn");
        const trades = document.querySelector("#services");
        return {
          present: Boolean(section),
          afterTrades: Boolean(trades && section && trades.compareDocumentPosition(section) & Node.DOCUMENT_POSITION_FOLLOWING),
          preload: video ? video.getAttribute("preload") : "",
          poster: video ? video.getAttribute("poster") : "",
          videoId: video ? video.getAttribute("data-video-id") : "",
          autoplay: video ? video.hasAttribute("autoplay") : true,
          source: video ? (video.querySelector("source") && video.querySelector("source").getAttribute("src")) : "",
          buttonLabel: button ? button.getAttribute("aria-label") : "",
          heading: section && section.querySelector("h2") ? section.querySelector("h2").textContent.trim() : "",
        };
      });
      if (!videoMeta.present) failures.push(`${vp.name} home missing #how-it-works`);
      if (!videoMeta.afterTrades) failures.push(`${vp.name} home #how-it-works is not below the trade cards`);
      if (videoMeta.preload !== "none") failures.push(`${vp.name} home overview video preload must be none`);
      if (videoMeta.poster !== "assets/media/shoals-overview-poster.jpg") failures.push(`${vp.name} home overview poster mismatch`);
      if (videoMeta.videoId !== "shoals-overview") failures.push(`${vp.name} home overview video id mismatch`);
      if (videoMeta.autoplay) failures.push(`${vp.name} home overview video must not autoplay`);
      if (videoMeta.source !== "assets/media/shoals-overview-720p.mp4") failures.push(`${vp.name} home overview video source mismatch`);
      if (videoMeta.buttonLabel !== "Play 65-second Shoals Contractors overview video") {
        failures.push(`${vp.name} home play button aria-label mismatch`);
      }
      if (videoMeta.heading !== "How Shoals Contractors works") failures.push(`${vp.name} home video heading mismatch`);
      if (mediaHits.length) failures.push(`${vp.name} home loaded .mp4 before interaction: ${mediaHits.join(", ")}`);
      const homeLayout = await page.evaluate(() => {
        const bands = [...document.querySelectorAll("main#main > section")].map((section) => section.id || section.className);
        return {
          height: Math.max(document.documentElement.scrollHeight, document.body.scrollHeight),
          matching: Boolean(document.querySelector("#how-matching-works")),
          towns: Boolean(document.querySelector("#towns")),
          faq: Boolean(document.querySelector("main #faq")),
          bands,
          bandCount: document.querySelectorAll("main#main > section").length,
          disclaimer: (document.querySelector("#how-it-works .match-disclaimer") || {}).textContent || "",
          tradesToggle: Boolean(document.querySelector("#trades-toggle")),
          faqLink: Boolean(document.querySelector('.site-nav a[href$="faq/"], .footer-nav a[href$="faq/"]')),
          contractorsLink: Boolean(document.querySelector('.site-nav a[href$="for-contractors/"], .footer-nav a[href$="for-contractors/"]')),
        };
      });
      if (homeLayout.matching) failures.push(`${vp.name} home still has #how-matching-works`);
      if (homeLayout.towns) failures.push(`${vp.name} home still has the long #towns band`);
      if (homeLayout.faq) failures.push(`${vp.name} home still has the homepage FAQ accordion`);
      if (homeLayout.bandCount !== 5) failures.push(`${vp.name} home band count ${homeLayout.bandCount} != 5`);
      if (!/Alabama license, insurance, or permit/.test(homeLayout.disclaimer)) {
        failures.push(`${vp.name} home how-it-works missing the free/independent referral disclaimer`);
      }
      if (!homeLayout.tradesToggle) failures.push(`${vp.name} home missing Trades dropdown`);
      if (!homeLayout.faqLink || !homeLayout.contractorsLink) failures.push(`${vp.name} home missing FAQ or For Contractors links`);
      if (vp.width === 1440 && homeLayout.height > 5200) {
        failures.push(`${vp.name} home height ${homeLayout.height}px is not cleanly reduced`);
      }
      if (vp.width === 390 && homeLayout.height > 9000) {
        failures.push(`${vp.name} home height ${homeLayout.height}px is not cleanly reduced`);
      }
    }
    if (route === "/faq/" || route === "/for-contractors/" || route === "/directory/") {
      const extra = await page.evaluate(() => ({
        canonical: document.querySelector('link[rel="canonical"]')?.getAttribute("href") || "",
        html: document.documentElement.outerHTML,
      }));
      const wantCanonical = `https://shoalscontractors.com${route}`;
      if (extra.canonical !== wantCanonical) failures.push(`${vp.name} ${route} canonical mismatch: ${extra.canonical}`);
      if (!documentPixelPath(route, extra.html)) {
        failures.push(`${vp.name} ${route} GoatCounter pixel path mismatch`);
      }
    }
    if (TRADE_ROUTES[route]) {
      const expected = TRADE_ROUTES[route];
      if (!metrics.telLinks.includes(expected.tel)) failures.push(`${vp.name} ${route} missing ${expected.tel}`);
      if (metrics.subline !== REFERRAL_SUBLINE) failures.push(`${vp.name} ${route} referral subline mismatch`);
      if (!metrics.sublineDirect) failures.push(`${vp.name} ${route} referral subline is not directly under H1`);
      if (metrics.consentVersion !== "2026-12-22-v2") failures.push(`${vp.name} ${route} consent_version not stamped`);
      if (!metrics.pageUrl) failures.push(`${vp.name} ${route} page_url not stamped`);
    }
    if (route === "/septic/" && metrics.h1 !== SEPTIC_H1) {
      failures.push(`${vp.name} septic H1 mismatch: ${metrics.h1}`);
    }
    if (route === "/terms/") {
      const termsMeta = await page.evaluate(() => document.body.innerText);
      if (!termsMeta.includes("December 31, 2026") || !/Effective date/i.test(termsMeta)) {
        failures.push(`${vp.name} terms page missing Effective date December 31, 2026`);
      }
      if (!termsMeta.includes("Paid contractor memberships")) {
        failures.push(`${vp.name} terms page missing paid contractor memberships section`);
      }
    }
    if (route === "/privacy/") {
      const privacyMeta = await page.evaluate(() => ({
        text: document.body.innerText,
        html: document.documentElement.outerHTML,
      }));
      if (!privacyMeta.text.includes("December 31, 2026") || !/Last updated/i.test(privacyMeta.text)) {
        failures.push(`${vp.name} privacy page missing Last updated December 31, 2026`);
      }
      if (!privacyMeta.text.includes("Inbound calls to our automated receptionist/assistant may be recorded or transcribed")) {
        failures.push(`${vp.name} privacy page missing call-recording disclosure`);
      }
      if (!privacyMeta.html.includes("privacy.microsoft.com/privacystatement")) {
        failures.push(`${vp.name} privacy page missing Microsoft Privacy Statement link`);
      }
      if (!privacyMeta.html.includes("policies.google.com/technologies/partner-sites")) {
        failures.push(`${vp.name} privacy page missing Google Privacy & Terms link`);
      }
    }
    if (route === "/" && metrics.title.length > 60) {
      failures.push(`${vp.name} home title longer than 60 characters`);
    }
    if (CONVERSION_ROUTES.has(route)) {
      const conversion = await page.evaluate((expected) => {
        const hero = document.querySelector(".hero-cta-row");
        const heroCall = hero && hero.querySelector('a[href^="tel:"]');
        const heroCallback = hero && [...hero.querySelectorAll("a")].find((a) => /#callback$/.test(a.getAttribute("href") || ""));
        const sticky = document.querySelector(".sticky-bar");
        const stickyStyle = sticky ? getComputedStyle(sticky) : null;
        const stickyCall = sticky && sticky.querySelector('a[href^="tel:"]');
        const stickyCallback = sticky && sticky.querySelector('a[href*="#callback"]');
        const heroCallRect = heroCall ? heroCall.getBoundingClientRect() : null;
        const heroCallbackRect = heroCallback ? heroCallback.getBoundingClientRect() : null;
        const stickyRect = sticky ? sticky.getBoundingClientRect() : null;
        const stickyCallRect = stickyCall ? stickyCall.getBoundingClientRect() : null;
        const stickyCallbackRect = stickyCallback ? stickyCallback.getBoundingClientRect() : null;
        return {
          heroCallHref: heroCall ? heroCall.getAttribute("href") : "",
          heroCallText: heroCall ? heroCall.textContent.trim() : "",
          heroCallbackHref: heroCallback ? heroCallback.getAttribute("href") : "",
          heroCallbackText: heroCallback ? heroCallback.textContent.trim() : "",
          heroCallHeight: heroCallRect ? heroCallRect.height : 0,
          heroCallbackHeight: heroCallbackRect ? heroCallbackRect.height : 0,
          heroCallVisible: Boolean(heroCallRect && heroCallRect.bottom > 0 && heroCallRect.top < window.innerHeight && heroCallRect.height >= 47),
          heroCallbackVisible: Boolean(heroCallbackRect && heroCallbackRect.bottom > 0 && heroCallbackRect.top < window.innerHeight && heroCallbackRect.height >= 47),
          stickyDisplay: stickyStyle ? stickyStyle.display : "missing",
          stickyOpacity: stickyStyle ? Number(stickyStyle.opacity) : 0,
          stickyCallHref: stickyCall ? stickyCall.getAttribute("href") : "",
          stickyCallText: stickyCall ? stickyCall.textContent.trim() : "",
          stickyCallbackText: stickyCallback ? stickyCallback.textContent.trim() : "",
          stickyCallHeight: stickyCallRect ? stickyCallRect.height : 0,
          stickyCallbackHeight: stickyCallbackRect ? stickyCallbackRect.height : 0,
          stickyVisible: Boolean(stickyRect && stickyStyle && stickyStyle.display !== "none" && Number(stickyStyle.opacity) > 0.9 && stickyRect.height > 40 && stickyRect.top < window.innerHeight - 8),
          expectedTel: expected.tel,
          expectedDisplay: expected.display,
        };
      }, {
        tel: TRADE_ROUTES[route] ? TRADE_ROUTES[route].tel : MAIN_TEL,
        display: TRADE_ROUTES[route] ? TRADE_ROUTES[route].display : MAIN_DISPLAY,
      });
      if (conversion.heroCallHref !== conversion.expectedTel) {
        failures.push(`${vp.name} ${route} hero call href ${conversion.heroCallHref} != ${conversion.expectedTel}`);
      }
      if (!conversion.heroCallText.includes(conversion.expectedDisplay)) {
        failures.push(`${vp.name} ${route} hero call text missing ${conversion.expectedDisplay}`);
      }
      if (!/#callback$/.test(conversion.heroCallbackHref)) {
        failures.push(`${vp.name} ${route} hero callback href mismatch: ${conversion.heroCallbackHref}`);
      }
      if (conversion.heroCallbackText !== "Request Callback") {
        failures.push(`${vp.name} ${route} hero callback text mismatch: ${conversion.heroCallbackText}`);
      }
      if (vp.width <= 430 || vp.width === 1440) {
        if (!conversion.heroCallVisible) failures.push(`${vp.name} ${route} hero call CTA not above the fold`);
        if (!conversion.heroCallbackVisible) failures.push(`${vp.name} ${route} hero callback CTA not above the fold`);
      }
      if (vp.width <= 768) {
        if (conversion.stickyVisible) failures.push(`${vp.name} ${route} sticky bar should stay hidden while hero CTAs are visible`);
        await page.evaluate(() => {
          const hero = document.querySelector(".hero-cta-row");
          if (!hero) return;
          const top = hero.getBoundingClientRect().bottom + window.scrollY + 32;
          window.scrollTo(0, top);
        });
        await page.waitForFunction(() => {
          const sticky = document.querySelector(".sticky-bar");
          if (!sticky) return false;
          const style = getComputedStyle(sticky);
          const rect = sticky.getBoundingClientRect();
          const form = document.getElementById("callback");
          const formRect = form ? form.getBoundingClientRect() : null;
          const formInView = Boolean(formRect && formRect.bottom > 0 && formRect.top < window.innerHeight);
          const hidden = Number(style.opacity) < 0.05;
          const shown = Number(style.opacity) > 0.95 && rect.top < window.innerHeight - 8;
          return formInView ? hidden : shown;
        }, { timeout: 4000 }).catch(() => {});
        const afterHero = await page.evaluate(() => {
          const sticky = document.querySelector(".sticky-bar");
          const style = sticky ? getComputedStyle(sticky) : null;
          const rect = sticky ? sticky.getBoundingClientRect() : null;
          const form = document.getElementById("callback");
          const formRect = form ? form.getBoundingClientRect() : null;
          const formInView = Boolean(formRect && formRect.bottom > 0 && formRect.top < window.innerHeight);
          return {
            visible: Boolean(rect && style && style.display !== "none" && Number(style.opacity) > 0.9 && rect.top < window.innerHeight - 8),
            formInView,
            callText: sticky && sticky.querySelector('a[href^="tel:"]') ? sticky.querySelector('a[href^="tel:"]').textContent.trim() : "",
            callbackText: sticky && sticky.querySelector('a[href*="#callback"]') ? sticky.querySelector('a[href*="#callback"]').textContent.trim() : "",
            callHref: sticky && sticky.querySelector('a[href^="tel:"]') ? sticky.querySelector('a[href^="tel:"]').getAttribute("href") : "",
            callHeight: sticky && sticky.querySelector('a[href^="tel:"]') ? sticky.querySelector('a[href^="tel:"]').getBoundingClientRect().height : 0,
            callbackHeight: sticky && sticky.querySelector('a[href*="#callback"]') ? sticky.querySelector('a[href*="#callback"]').getBoundingClientRect().height : 0,
          };
        });
        if (afterHero.formInView) {
          if (afterHero.visible) failures.push(`${vp.name} ${route} sticky bar should hide while the callback form is in view`);
          await page.evaluate(() => {
            const form = document.getElementById("callback");
            if (!form) return;
            const top = form.getBoundingClientRect().bottom + window.scrollY + 32;
            window.scrollTo(0, Math.min(top, document.body.scrollHeight));
          });
          await page.waitForFunction(() => {
            const sticky = document.querySelector(".sticky-bar");
            if (!sticky) return false;
            const style = getComputedStyle(sticky);
            const rect = sticky.getBoundingClientRect();
            return Number(style.opacity) > 0.95 && rect.top < window.innerHeight - 8;
          }, { timeout: 4000 }).catch(() => {});
          const awayFromForm = await page.evaluate(() => {
            const sticky = document.querySelector(".sticky-bar");
            const style = sticky ? getComputedStyle(sticky) : null;
            const rect = sticky ? sticky.getBoundingClientRect() : null;
            const form = document.getElementById("callback");
            const formRect = form ? form.getBoundingClientRect() : null;
            const formInView = Boolean(formRect && formRect.bottom > 80 && formRect.top < window.innerHeight - 80);
            const hero = document.querySelector(".hero-cta-row");
            const heroRect = hero ? hero.getBoundingClientRect() : null;
            const heroInView = Boolean(heroRect && heroRect.bottom > 0 && heroRect.top < window.innerHeight);
            return {
              formInView,
              heroInView,
              visible: Boolean(rect && style && style.display !== "none" && Number(style.opacity) > 0.9 && rect.top < window.innerHeight - 8),
            };
          });
          if (!awayFromForm.formInView && !awayFromForm.heroInView && !awayFromForm.visible) {
            failures.push(`${vp.name} ${route} sticky bar not visible after leaving hero and callback form`);
          }
        } else if (!afterHero.visible) {
          failures.push(`${vp.name} ${route} sticky bar not visible after scrolling past hero`);
        }
        if (afterHero.callHref !== conversion.expectedTel) {
          failures.push(`${vp.name} ${route} sticky call href ${afterHero.callHref} != ${conversion.expectedTel}`);
        }
        if (!afterHero.callText.includes("Call") || !afterHero.callText.includes(conversion.expectedDisplay)) {
          failures.push(`${vp.name} ${route} sticky call text mismatch: ${afterHero.callText}`);
        }
        if (afterHero.callbackText !== "Request Callback") {
          failures.push(`${vp.name} ${route} sticky callback text mismatch: ${afterHero.callbackText}`);
        }
        if (afterHero.visible && (afterHero.callHeight < 47 || afterHero.callbackHeight < 47)) {
          failures.push(`${vp.name} ${route} sticky buttons under 48px`);
        }
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
        const footerClear = await page.evaluate(() => {
          const sticky = document.querySelector(".sticky-bar");
          const links = [...document.querySelectorAll(".site-footer a, .footer-nav a")];
          const stickyTop = sticky ? sticky.getBoundingClientRect().top : window.innerHeight;
          const covered = links.filter((link) => {
            const rect = link.getBoundingClientRect();
            return rect.height > 0 && rect.bottom > stickyTop + 1 && rect.top < window.innerHeight;
          }).map((link) => (link.textContent || "").trim());
          const submit = document.querySelector('form.callback-form button[type="submit"]');
          let submitCovered = false;
          if (submit) {
            submit.scrollIntoView({ block: "center", behavior: "instant" });
            const rect = submit.getBoundingClientRect();
            submitCovered = rect.bottom > stickyTop + 1 && rect.top < stickyTop;
          }
          return { covered, submitCovered };
        });
        if (footerClear.covered.length) {
          failures.push(`${vp.name} ${route} sticky bar covers footer links: ${footerClear.covered.join(", ")}`);
        }
        if (footerClear.submitCovered) {
          failures.push(`${vp.name} ${route} sticky bar covers the form submit button`);
        }
        await page.evaluate(() => window.scrollTo(0, 0));
      } else if (vp.width >= 1440) {
        if (conversion.stickyDisplay !== "none") {
          failures.push(`${vp.name} ${route} sticky bar should be hidden on desktop`);
        }
      }
    }

    for (const sample of metrics.contrastSamples) {
      const fg = parseRgb(sample.color);
      const bg = parseRgb(sample.background);
      if (!fg || !bg) continue;
      const ratio = contrastRgb(fg, bg);
      if (ratio < 4.5) {
        failures.push(`${vp.name} ${route} contrast ${ratio.toFixed(2)} for "${sample.text}"`);
      }
    }

    if ((route === "/" || route === "/septic/" || route === "/faq/" || route === "/for-contractors/") && (vp.width === 1440 || vp.width === 390)) {
      const slug = route === "/" ? "home" : route.replace(/\//g, "") || "home";
      const file = path.join(ARTIFACTS, `${slug}_${vp.width}_v2.png`);
      await page.screenshot({ path: file, fullPage: route === "/" });
    }
    if (route === "/" && (vp.width === 1440 || vp.width === 390)) {
      const frameHeight = vp.width === 1440 ? 1400 : 1680;
      await page.setViewport({ width: vp.width, height: frameHeight, deviceScaleFactor: 1 });
      await page.evaluate(() => {
        const section = document.querySelector("#how-it-works");
        if (section) section.scrollIntoView({ block: "start", behavior: "instant" });
      });
      await page.waitForFunction(() => {
        const section = document.querySelector("#how-it-works");
        if (!section) return false;
        const rect = section.getBoundingClientRect();
        return rect.top >= 0 && rect.top < 180 && rect.height > 200;
      }, { timeout: 5000 }).catch(() => {});
      const framed = await page.evaluate(() => {
        const section = document.querySelector("#how-it-works");
        const card = document.querySelector("#how-it-works .video-card");
        const heading = document.querySelector("#how-it-works h2");
        const cta = document.querySelector("#how-it-works .video-cta a");
        const overflow = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth;
        const cardRect = card ? card.getBoundingClientRect() : null;
        return {
          overflow,
          heading: heading ? heading.textContent.trim() : "",
          cta: cta ? cta.textContent.trim() : "",
          cardWidth: cardRect ? Math.round(cardRect.width) : 0,
          cardVisible: Boolean(cardRect && cardRect.bottom > 0 && cardRect.top < window.innerHeight),
        };
      });
      if (framed.overflow > 1) failures.push(`${vp.name} framed #how-it-works horizontal overflow ${framed.overflow}px`);
      if (framed.heading !== "How Shoals Contractors works") failures.push(`${vp.name} framed #how-it-works heading missing`);
      if (framed.cta !== "Request a call back") failures.push(`${vp.name} framed #how-it-works CTA missing`);
      if (!framed.cardVisible) failures.push(`${vp.name} framed #how-it-works video card not visible`);
      if (vp.width === 1440 && framed.cardWidth > 340) failures.push(`${vp.name} desktop video card wider than 340px: ${framed.cardWidth}`);
      if (vp.width === 390 && framed.cardWidth > 320) failures.push(`${vp.name} mobile video card wider than 320px: ${framed.cardWidth}`);
      const file = path.join(ARTIFACTS, `how_it_works_${vp.width}.png`);
      await page.screenshot({ path: file, fullPage: false });
      await page.setViewport({ width: vp.width, height: vp.height, deviceScaleFactor: 1 });
    }
  }
  await page.close();
}

{
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  const consoleErrors = [];
  const optionalAnalyticsHits = [];
  await stubOptionalAnalytics(page, optionalAnalyticsHits);
  page.on("pageerror", (err) => consoleErrors.push(String(err)));
  page.on("console", (msg) => {
    if (msg.type() === "error" && !/status of 404/.test(msg.text())) consoleErrors.push(msg.text());
  });
  const failedAssets = [];
  page.on("response", (res) => {
    if (res.status() >= 400 && !res.url().endsWith("/missing/nested/path") && !res.url().endsWith("/favicon.ico")) failedAssets.push(res.url());
  });
  await page.evaluateOnNewDocument(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
  });
  const resp = await page.goto(BASE + "/missing/nested/path", { waitUntil: "networkidle0", timeout: 30000 });
  if (!resp) failures.push("nested 404 missing response");
  await page.waitForSelector(".disclosure", { timeout: 5000 }).catch(() => failures.push("nested 404 did not render site chrome"));
  await page.evaluate(() => {
    window.__gcEvents = window.__gcEvents || [];
    window.goatcounter = window.goatcounter || {};
    window.goatcounter.count = function (payload) {
      window.__gcEvents.push(payload);
    };
    if (!(window.__gcEvents || []).some((item) => item && /^404-not-found\//.test(item.path || "")) && window.shoalsAnalytics && typeof window.shoalsAnalytics.trackNotFound === "function") {
      window.shoalsAnalytics.trackNotFound(true);
    }
  });
  const nested = await page.evaluate(() => {
    const css = [...document.styleSheets].some((sheet) => {
      try {
        return Boolean(sheet.href && sheet.href.includes("site.css") && sheet.cssRules.length);
      } catch {
        return Boolean(sheet.href && sheet.href.includes("site.css"));
      }
    });
    const homeLink = document.querySelector('a.brand, a[href="./"], a[href="/"], a[href="/shoals-contractors/"]');
    return {
      css,
      robots: document.querySelector('meta[name="robots"]')?.getAttribute("content") || "",
      canonical: Boolean(document.querySelector('link[rel="canonical"]')),
      base: document.querySelector("base")?.getAttribute("href") || "",
      overflow: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth,
      homeHref: homeLink ? homeLink.getAttribute("href") : "",
      goat: Boolean(document.querySelector('script[data-goatcounter="https://shoalscontractors.goatcounter.com/count"]')),
      pixel: /<noscript>[\s\S]*p=%2F404\.html/.test(document.documentElement.outerHTML),
      events: window.__gcEvents || [],
    };
  });
  if (!nested.css) failures.push("nested 404 did not load site.css");
  if (nested.robots !== "noindex, nofollow") failures.push("nested 404 missing noindex");
  if (nested.canonical) failures.push("nested 404 still has canonical");
  if (nested.overflow > 1) failures.push(`nested 404 horizontal overflow ${nested.overflow}px`);
  if (!nested.goat) failures.push("nested 404 missing GoatCounter count.js");
  if (!nested.pixel) failures.push("nested 404 missing GoatCounter noscript pixel for /404.html");
  if (!(nested.events || []).some((item) => item && /^404-not-found\//.test(item.path || "") && item.event === true && !String(item.path || "").startsWith("/"))) {
    failures.push(`nested 404 GoatCounter event missing: ${JSON.stringify(nested.events || [])}`);
  }
  if (failedAssets.length) failures.push(`nested 404 missing assets: ${failedAssets.join(", ")}`);
  if (consoleErrors.length) failures.push(`nested 404 console: ${consoleErrors.join(" | ")}`);
  await page.close();
}

{
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 900, deviceScaleFactor: 1 });
  const events = [];
  const optionalAnalyticsHits = [];
  await stubOptionalAnalytics(page, optionalAnalyticsHits);
  await page.evaluateOnNewDocument(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
  });
  await page.goto(BASE + "/", { waitUntil: "networkidle0", timeout: 30000 });
  await page.waitForSelector('a[href^="tel:"]', { timeout: 5000 });
  await page.evaluate(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
    const phone = document.querySelector('.card a[href^="tel:"]');
    const mail = document.querySelector('a[href^="mailto:"]');
    const service = document.querySelector("a.card-link");
    const cta = document.querySelector(".sticky-bar a[href*='#callback']");
    [phone, mail, service, cta].forEach((el) => {
      el && el.addEventListener("click", (event) => event.preventDefault());
    });
    phone && phone.click();
    mail && mail.click();
    service && service.click();
    cta && cta.click();
  });
  const homeEvents = await page.evaluate(() => window.__gcEvents || []);
  const paths = homeEvents.map((item) => item && item.path);
  if (!paths.some((path) => /^phone-click\//.test(path || ""))) {
    failures.push(`home phone card event missing: ${paths.join(", ")}`);
  }
  if (!paths.includes("email-click/home")) {
    failures.push(`home email event missing: ${paths.join(", ")}`);
  }
  if (!paths.some((path) => /^trade-card-click\//.test(path || ""))) {
    failures.push(`home service card event missing: ${paths.join(", ")}`);
  }
  if (!paths.some((path) => /^cta-click\//.test(path || ""))) {
    failures.push(`home CTA event missing: ${paths.join(", ")}`);
  }
  const phoneFunnel = homeEvents.find((item) => item && /^phone-click\//.test(item.path || ""));
  const tradeFunnel = homeEvents.find((item) => item && /^trade-card-click\//.test(item.path || ""));
  const stickyFunnel = homeEvents.find((item) => item && /^cta-click\//.test(item.path || ""));
  if (!phoneFunnel || !/Phone click:/.test(phoneFunnel.title || "")) {
    failures.push(`home phone-click missing title: ${phoneFunnel && phoneFunnel.title}`);
  }
  if (!tradeFunnel || !/Trade card click:/.test(tradeFunnel.title || "")) {
    failures.push(`home trade-card-click missing title: ${tradeFunnel && tradeFunnel.title}`);
  }
  if (!stickyFunnel || !/CTA click:/.test(stickyFunnel.title || "")) {
    failures.push(`home cta-click missing title: ${stickyFunnel && stickyFunnel.title}`);
  }
  if (homeEvents.some((item) => item && String(item.path || "").startsWith("/"))) {
    failures.push("home GoatCounter event paths must not start with /");
  }
  if (homeEvents.some((item) => !item || item.event !== true || !item.path || !item.title)) {
    failures.push("home GoatCounter payloads must include path, title, and event:true");
  }
  if (homeEvents.some((item) => item && /^(phone-click|email-click|trade-card-click|cta-click)\//.test(item.path || "") && item.no_session !== true)) {
    failures.push("repeatable home click events must set no_session:true");
  }
  const leaked = JSON.stringify(homeEvents).toLowerCase();
  if (leaked.includes("info@") || leaked.includes("256588") || leaked.includes("tel:")) {
    failures.push("GoatCounter event payloads must not include phone numbers or email addresses");
  }

  await page.goto(BASE + "/septic/", { waitUntil: "networkidle0", timeout: 30000 });
  await page.waitForSelector('a[href^="tel:"]', { timeout: 5000 });
  await page.waitForFunction(() => (window.__gcEvents || []).some((item) => item && /^section-view\/septic\//.test(item.path || "")), { timeout: 5000 }).catch(() => {});
  const septicLoadEvents = await page.evaluate(() => window.__gcEvents || []);
  if (!septicLoadEvents.some((item) => item && /^section-view\/septic\//.test(item.path || ""))) {
    failures.push(`septic section-view event missing: ${septicLoadEvents.map((item) => item && item.path).join(", ")}`);
  }
  await page.evaluate(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
    const phone = document.querySelector('.hero a[href^="tel:"], [data-phone-slot] a[href^="tel:"]');
    phone && phone.addEventListener("click", (event) => event.preventDefault());
    phone && phone.click();
  });
  const septicEvents = await page.evaluate(() => window.__gcEvents || []);
  const septicPaths = septicEvents.map((item) => item && item.path);
  if (!septicPaths.some((path) => path === "phone-click/septic")) {
    failures.push(`septic phone event missing: ${septicPaths.join(", ")}`);
  }

  await page.evaluate(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
    const name = document.querySelector("#septic-name");
    name && name.focus();
  });
  const formStartEvents = await page.evaluate(() => window.__gcEvents || []);
  if (!formStartEvents.some((item) => item && item.path === "form-start/septic")) {
    failures.push(`septic form-start event missing: ${formStartEvents.map((item) => item && item.path).join(", ")}`);
  }

  await page.evaluate(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
    const form = document.querySelector("form.callback-form");
    form && form.querySelector('button[type="submit"]')?.click();
  });
  await page.waitForFunction(() => (window.__gcEvents || []).some((item) => item && item.path === "form-validation-error/septic"), { timeout: 5000 }).catch(() => {});
  const validationEvents = await page.evaluate(() => window.__gcEvents || []);
  const validationEvent = validationEvents.find((item) => item && item.path === "form-validation-error/septic");
  if (!validationEvent) failures.push(`septic form-validation-error missing: ${validationEvents.map((item) => item && item.path).join(", ")}`);
  if (validationEvent && !/count=\d+/.test(validationEvent.title || "")) {
    failures.push(`septic form-validation-error missing field count: ${validationEvent && validationEvent.title}`);
  }

  await page.evaluate(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
    window.fetch = async () => ({ ok: true });
  });
  await page.type("#septic-name", "Test User");
  await page.type("#septic-phone", "2565550100");
  await page.type("#septic-location", "Florence");
  await page.click('input[name="urgency"][value="Routine"]');
  await page.click("#septic-consent");
  await page.click('form.callback-form button[type="submit"]');
  await page.waitForFunction(() => (window.__gcEvents || []).some((item) => String(item.path || "").startsWith("form-submit/")), { timeout: 5000 }).catch(() => {});
  const formEvents = await page.evaluate(() => window.__gcEvents || []);
  const formPaths = formEvents.map((item) => item && item.path);
  if (!formPaths.includes("form-submit/septic")) {
    failures.push(`septic form submit event missing: ${formPaths.join(", ")}`);
  }
  const formBlob = JSON.stringify(formEvents);
  if (/Test User|2565550100|Florence/.test(formBlob)) {
    failures.push("form submit events must not include visitor-entered PII");
  }
  if (formEvents.some((item) => item && String(item.path || "").startsWith("/"))) {
    failures.push("form GoatCounter event paths must not start with /");
  }

  await page.evaluate(() => {
    window.__gcEvents = [];
    window.__gaEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
    window.gtag = function () {
      window.__gaEvents.push([...arguments]);
    };
    window.shoalsAnalytics.dispatch("phone_call_click", {
      trade: "septic",
      placement: "hero-phone",
      location: "Florence",
      name: "Test User",
      phone: "2565550100",
    });
  });
  const sanitized = await page.evaluate(() => ({ gc: window.__gcEvents || [], ga: window.__gaEvents || [] }));
  const sanitizedBlob = JSON.stringify(sanitized);
  if (sanitized.gc.length) {
    failures.push(`dispatch must not send duplicate GoatCounter events: ${JSON.stringify(sanitized.gc)}`);
  }
  if (!sanitized.ga.some((item) => item && item[0] === "event" && item[1] === "phone_call_click" && item[2] && item[2].placement === "hero-phone")) {
    failures.push(`sanitized phone_call_click missing placement: ${sanitizedBlob}`);
  }
  if (/location=|Florence|Test User|2565550100/.test(sanitizedBlob)) {
    failures.push("analytics dispatch must strip location and other PII fields");
  }

  await page.evaluate(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
    window.scrollTo(0, document.body.scrollHeight);
    window.dispatchEvent(new Event("scroll"));
  });
  await new Promise((resolve) => setTimeout(resolve, 200));
  const scrollEvents = await page.evaluate(() => window.__gcEvents || []);
  if (!scrollEvents.some((item) => item && /^scroll-depth\/septic\/(25|50|75|90)$/.test(item.path || ""))) {
    failures.push(`septic scroll-depth event missing: ${scrollEvents.map((item) => item && item.path).join(", ")}`);
  }


  await page.evaluate(() => {
    delete window.goatcounter;
    const mail = document.querySelector('a[href^="mailto:"]');
    mail && mail.addEventListener("click", (event) => event.preventDefault());
    mail && mail.click();
  });
  await page.close();
}

{
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 900, deviceScaleFactor: 1 });
  const optionalAnalyticsHits = [];
  const consoleErrors = [];
  await stubOptionalAnalytics(page, optionalAnalyticsHits);
  page.on("pageerror", (err) => consoleErrors.push(String(err)));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  const landing = BASE + "/?utm_source=facebook&utm_medium=social&utm_campaign=launch_test&fbclid=test123";
  await page.goto(landing, { waitUntil: "networkidle0", timeout: 30000 });
  await page.waitForSelector('form.callback-form input[name="utm_source"]', { timeout: 5000 });
  await page.waitForFunction(() => {
    const form = document.querySelector("form.callback-form");
    return form && form.querySelector('[name="utm_source"]')?.value === "facebook";
  }, { timeout: 5000 }).catch(() => {});
  const homeAttr = await page.evaluate((fields) => {
    const form = document.querySelector("form.callback-form");
    const values = {};
    for (const name of fields) values[name] = form?.querySelector(`[name="${name}"]`)?.value || "";
    return {
      values,
      clarity: form?.getAttribute("data-clarity-mask") || "",
      stored: sessionStorage.getItem("shoals_attr") || "",
    };
  }, ATTRIBUTION_FIELDS);
  if (homeAttr.values.utm_source !== "facebook") failures.push(`home UTM source not populated: ${homeAttr.values.utm_source}`);
  if (homeAttr.values.utm_medium !== "social") failures.push(`home UTM medium not populated: ${homeAttr.values.utm_medium}`);
  if (homeAttr.values.utm_campaign !== "launch_test") failures.push(`home UTM campaign not populated: ${homeAttr.values.utm_campaign}`);
  if (homeAttr.values.fbclid !== "test123") failures.push(`home fbclid not populated: ${homeAttr.values.fbclid}`);
  if (!homeAttr.values.landing_page.includes("utm_source=facebook")) failures.push(`home landing_page missing UTM query: ${homeAttr.values.landing_page}`);
  if (!homeAttr.values.device_type) failures.push("home device_type not populated");
  if (!homeAttr.values.viewport) failures.push("home viewport not populated");
  if (homeAttr.clarity !== "true") failures.push("home form missing data-clarity-mask");

  await page.goto(BASE + "/septic/", { waitUntil: "networkidle0", timeout: 30000 });
  await page.waitForSelector('form.callback-form input[name="utm_source"]', { timeout: 5000 });
  await page.waitForFunction(() => {
    const form = document.querySelector("form.callback-form");
    return form && form.querySelector('[name="utm_source"]')?.value === "facebook";
  }, { timeout: 5000 }).catch(() => {});
  const septicAttr = await page.evaluate((fields) => {
    const form = document.querySelector("form.callback-form");
    const values = {};
    for (const name of fields) values[name] = form?.querySelector(`[name="${name}"]`)?.value || "";
    return values;
  }, ATTRIBUTION_FIELDS);
  if (septicAttr.utm_source !== "facebook") failures.push(`septic UTM source did not persist: ${septicAttr.utm_source}`);
  if (septicAttr.utm_medium !== "social") failures.push(`septic UTM medium did not persist: ${septicAttr.utm_medium}`);
  if (septicAttr.utm_campaign !== "launch_test") failures.push(`septic UTM campaign did not persist: ${septicAttr.utm_campaign}`);
  if (septicAttr.fbclid !== "test123") failures.push(`septic fbclid did not persist: ${septicAttr.fbclid}`);
  if (!septicAttr.landing_page.includes("utm_source=facebook")) failures.push(`septic landing_page lost first-touch query: ${septicAttr.landing_page}`);
  if (!septicAttr.current_page.includes("/septic")) failures.push(`septic current_page mismatch: ${septicAttr.current_page}`);
  if (Number(septicAttr.session_pageviews) < 2) failures.push(`session_pageviews did not increment: ${septicAttr.session_pageviews}`);
  await waitForLiveAnalytics(optionalAnalyticsHits);
  assertNormalAnalytics("attribution QA", optionalAnalyticsHits);
  if (consoleErrors.length) failures.push(`attribution QA console: ${consoleErrors.join(" | ")}`);
  await page.close();
}

{
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 900, deviceScaleFactor: 1 });
  const optionalAnalyticsHits = [];
  const consoleErrors = [];
  await stubOptionalAnalytics(page, optionalAnalyticsHits);
  page.on("pageerror", (err) => consoleErrors.push(String(err)));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  await page.evaluateOnNewDocument(() => {
    Object.defineProperty(navigator, "globalPrivacyControl", { configurable: true, get: () => true });
    Object.defineProperty(navigator, "doNotTrack", { configurable: true, get: () => "1" });
    window.doNotTrack = "1";
  });
  await page.goto(BASE + "/", { waitUntil: "networkidle0", timeout: 30000 });
  await new Promise((resolve) => setTimeout(resolve, 3000));
  if (optionalAnalyticsHits.some((url) => url.includes("googletagmanager.com") || url.includes("clarity.ms") || url.includes(META_HOST))) {
    failures.push(`GPC/DNT visit still requested optional analytics: ${optionalAnalyticsHits.join(", ")}`);
  }
  if (consoleErrors.length) failures.push(`GPC/DNT QA console: ${consoleErrors.join(" | ")}`);
  await page.close();
}

{
  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900, deviceScaleFactor: 1 });
  const optionalAnalyticsHits = [];
  const mediaHits = [];
  const consoleErrors = [];
  await stubOptionalAnalytics(page, optionalAnalyticsHits, mediaHits);
  page.on("pageerror", (err) => consoleErrors.push(String(err)));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  await page.evaluateOnNewDocument(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
  });
  await page.goto(BASE + "/", { waitUntil: "networkidle0", timeout: 30000 });
  await page.waitForSelector("#how-it-works .video-play-btn", { timeout: 5000 });
  if (mediaHits.length) failures.push(`overview video requested .mp4 on initial load: ${mediaHits.join(", ")}`);
  const beforePlay = await page.evaluate(() => {
    const button = document.querySelector("#how-it-works .video-play-btn");
    const video = document.querySelector("#how-it-works video.overview-video");
    return {
      hidden: button ? button.hidden || getComputedStyle(button).display === "none" : true,
      paused: video ? video.paused : true,
      preload: video ? video.getAttribute("preload") : "",
    };
  });
  if (beforePlay.hidden) failures.push("overview play overlay should be visible before click");
  if (!beforePlay.paused) failures.push("overview video should be paused before click");
  if (beforePlay.preload !== "none") failures.push("overview video preload must stay none");
  await page.evaluate(() => {
    window.__gcEvents = [];
    window.goatcounter = {
      count(payload) {
        window.__gcEvents.push(payload);
      },
    };
  });
  await page.click("#how-it-works .video-play-btn");
  await page.waitForFunction(() => {
    const button = document.querySelector("#how-it-works .video-play-btn");
    const hidden = !button || button.hidden || getComputedStyle(button).display === "none";
    const played = (window.__gcEvents || []).some((item) => item && item.path === "video-play/shoals-overview");
    return hidden && played;
  }, { timeout: 8000 }).catch(() => {});
  const afterPlay = await page.evaluate(() => {
    const button = document.querySelector("#how-it-works .video-play-btn");
    const video = document.querySelector("#how-it-works video.overview-video");
    const events = window.__gcEvents || [];
    return {
      hidden: !button || button.hidden || getComputedStyle(button).display === "none",
      paused: video ? video.paused : true,
      events,
    };
  });
  if (!afterPlay.hidden) failures.push("clicking the overview play button must hide the overlay");
  const playEvent = afterPlay.events.find((item) => item && item.path === "video-play/shoals-overview");
  if (!playEvent) failures.push(`video-play event missing after click: ${JSON.stringify(afterPlay.events)}`);
  if (playEvent && (!/shoals-overview/.test(playEvent.title || "") || !/how-it-works/.test(playEvent.title || ""))) {
    failures.push(`video-play payload mismatch: ${playEvent && playEvent.title}`);
  }
  const playBlob = JSON.stringify(afterPlay.events).toLowerCase();
  if (playBlob.includes("info@") || playBlob.includes("256588") || playBlob.includes("tel:")) {
    failures.push("video-play payload must not include phone numbers or email addresses");
  }
  await page.waitForFunction(() => {
    const video = document.querySelector("#how-it-works video.overview-video");
    return video && video.duration && video.duration !== Infinity && video.duration > 1;
  }, { timeout: 15000 }).catch(() => {});
  await page.evaluate(async () => {
    const video = document.querySelector("#how-it-works video.overview-video");
    if (!video || !video.duration || video.duration === Infinity) return;
    video.pause();
    const target = Math.max(video.duration * 0.51, 0.1);
    const canSeek = video.seekable && video.seekable.length && video.seekable.end(0) > 1;
    if (canSeek && Math.abs(video.currentTime - target) > 0.05) {
      await new Promise((resolve) => {
        const done = () => resolve();
        video.addEventListener("seeked", done, { once: true });
        video.currentTime = target;
        window.setTimeout(done, 2000);
      });
    }
    if ((Number(video.currentTime || 0) / video.duration) < 0.5) {
      Object.defineProperty(video, "currentTime", { configurable: true, get: () => target });
    }
    video.dispatchEvent(new Event("timeupdate"));
  });
  const afterProgress = await page.evaluate(() => window.__gcEvents || []);
  if (!afterProgress.some((item) => item && item.path === "video-progress-50/shoals-overview")) {
    failures.push(`video-progress-50 event missing: ${JSON.stringify(afterProgress)}`);
  }
  await page.evaluate(() => {
    const video = document.querySelector("#how-it-works video.overview-video");
    if (video) video.dispatchEvent(new Event("ended"));
  });
  const afterEnded = await page.evaluate(() => window.__gcEvents || []);
  const completeEvent = afterEnded.find((item) => item && item.path === "video-complete/shoals-overview");
  if (!completeEvent) failures.push(`video-complete event missing after ended: ${JSON.stringify(afterEnded)}`);
  if (completeEvent && (!/shoals-overview/.test(completeEvent.title || "") || !/how-it-works/.test(completeEvent.title || ""))) {
    failures.push(`video-complete payload mismatch: ${completeEvent && completeEvent.title}`);
  }
  if (afterEnded.some((item) => item && String(item.path || "").startsWith("/"))) {
    failures.push("video GoatCounter event paths must not start with /");
  }
  if (consoleErrors.length) failures.push(`overview video QA console: ${consoleErrors.join(" | ")}`);
  await page.close();
}

{
  const page = await browser.newPage();
  const optionalAnalyticsHits = [];
  const consoleErrors = [];
  await stubOptionalAnalytics(page, optionalAnalyticsHits);
  page.on("pageerror", (err) => consoleErrors.push(String(err)));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  await page.setViewport({ width: 1440, height: 900, deviceScaleFactor: 1 });
  await page.goto(BASE + "/", { waitUntil: "networkidle0", timeout: 30000 });
  const closed = await page.evaluate(() => {
    const toggle = document.querySelector("#trades-toggle");
    const menu = document.querySelector("#trades-menu");
    return {
      expanded: toggle?.getAttribute("aria-expanded") || "",
      controls: toggle?.getAttribute("aria-controls") || "",
      visible: menu ? getComputedStyle(menu).display !== "none" : false,
    };
  });
  if (closed.controls !== "trades-menu") failures.push("desktop Trades toggle missing aria-controls");
  if (closed.expanded !== "false") failures.push("desktop Trades toggle should start collapsed");
  await page.click("#trades-toggle");
  const opened = await page.evaluate(() => {
    const toggle = document.querySelector("#trades-toggle");
    const menu = document.querySelector("#trades-menu");
    const links = [...(menu?.querySelectorAll("a") || [])].map((a) => a.textContent.trim());
    const overflow = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth;
    return {
      expanded: toggle?.getAttribute("aria-expanded") || "",
      visible: menu ? getComputedStyle(menu).display !== "none" : false,
      links,
      overflow,
    };
  });
  if (opened.expanded !== "true" || !opened.visible) failures.push("desktop Trades dropdown did not open");
  if (opened.links.join("|") !== "Mobile home set-up|Boat docks|Septic|Water wells|Wildlife removal") {
    failures.push(`desktop Trades dropdown links mismatch: ${opened.links.join(", ")}`);
  }
  if (opened.overflow > 1) failures.push(`desktop Trades dropdown overflow ${opened.overflow}px`);
  const desktopCta = await page.evaluate(() => {
    const cta = document.querySelector(".site-nav .nav-cta");
    const style = cta ? getComputedStyle(cta) : null;
    return {
      text: cta ? cta.textContent.trim() : "",
      color: style ? style.color : "",
      background: style ? style.backgroundColor : "",
    };
  });
  if (desktopCta.text !== "Request Callback") failures.push(`desktop header CTA text mismatch: ${desktopCta.text}`);
  if (desktopCta.color !== "rgb(255, 255, 255)") failures.push(`desktop header CTA color ${desktopCta.color} is not #ffffff`);
  {
    const fg = parseRgb(desktopCta.color);
    const bg = parseRgb(desktopCta.background);
    const ratio = fg && bg ? contrastRgb(fg, bg) : 0;
    if (ratio < 5.5) failures.push(`desktop header CTA contrast ${ratio.toFixed(2)} < 5.5`);
  }
  await page.hover(".site-nav .nav-cta");
  const desktopCtaHover = await page.evaluate(() => {
    const style = getComputedStyle(document.querySelector(".site-nav .nav-cta"));
    return { color: style.color, background: style.backgroundColor };
  });
  if (desktopCtaHover.color !== "rgb(255, 255, 255)") failures.push(`desktop header CTA hover color ${desktopCtaHover.color} is not #ffffff`);
  await page.screenshot({ path: path.join(ARTIFACTS, "trades_dropdown_1440.png") });
  await page.keyboard.press("Escape");
  const afterEscape = await page.evaluate(() => document.querySelector("#trades-toggle")?.getAttribute("aria-expanded") || "");
  if (afterEscape !== "false") failures.push("Escape did not close the desktop Trades dropdown");
  await page.click("#trades-toggle");
  await page.mouse.click(20, 20);
  const afterOutside = await page.evaluate(() => document.querySelector("#trades-toggle")?.getAttribute("aria-expanded") || "");
  if (afterOutside !== "false") failures.push("outside click did not close the desktop Trades dropdown");
  await page.focus("#trades-toggle");
  await page.keyboard.press("Enter");
  const afterEnter = await page.evaluate(() => document.querySelector("#trades-toggle")?.getAttribute("aria-expanded") || "");
  if (afterEnter !== "true") failures.push("Enter did not open the desktop Trades dropdown");

  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await page.goto(BASE + "/", { waitUntil: "networkidle0", timeout: 30000 });
  await page.click(".nav-toggle");
  const mobileNav = await page.evaluate(() => {
    const nav = document.querySelector("#site-nav");
    const links = [...document.querySelectorAll("#site-nav a, #trades-toggle, .nav-toggle")];
    const small = links.filter((el) => {
      const rect = el.getBoundingClientRect();
      return rect.height > 0 && rect.height < 44;
    }).map((el) => (el.textContent || "").trim());
    const overflow = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth;
    const header = document.querySelector(".site-header");
    const tradesToggle = document.querySelector("#trades-toggle");
    const cta = document.querySelector(".site-nav .nav-cta");
    const ctaStyle = cta ? getComputedStyle(cta) : null;
    return {
      open: nav?.classList.contains("is-open") || false,
      trades: [...document.querySelectorAll("#trades-menu a")].map((a) => a.textContent.trim()),
      how: Boolean(document.querySelector('#site-nav a[href="#how-it-works"]')),
      faq: Boolean(document.querySelector('#site-nav a[href="./faq/"]')),
      contractors: Boolean(document.querySelector('#site-nav a[href="./for-contractors/"]')),
      cta: Boolean(cta),
      small,
      overflow,
      headerBottom: header ? header.getBoundingClientRect().bottom : 0,
      tradesTop: tradesToggle ? tradesToggle.getBoundingClientRect().top : 0,
      navPaddingTop: nav ? getComputedStyle(nav).paddingTop : "",
      ctaColor: ctaStyle ? ctaStyle.color : "",
      ctaBackground: ctaStyle ? ctaStyle.backgroundColor : "",
      ctaText: cta ? cta.textContent.trim() : "",
    };
  });
  if (!mobileNav.open) failures.push("mobile menu did not open");
  if (mobileNav.trades.join("|") !== "Mobile home set-up|Boat docks|Septic|Water wells|Wildlife removal") {
    failures.push(`mobile Trades group mismatch: ${mobileNav.trades.join(", ")}`);
  }
  if (!mobileNav.how || !mobileNav.faq || !mobileNav.contractors || !mobileNav.cta) {
    failures.push("mobile menu missing How It Works, FAQ, For Contractors, or callback CTA");
  }
  if (mobileNav.small.length) failures.push(`mobile tap targets under 44px: ${mobileNav.small.join(", ")}`);
  if (mobileNav.overflow > 1) failures.push(`mobile menu overflow ${mobileNav.overflow}px`);
  if (!(mobileNav.tradesTop >= mobileNav.headerBottom)) {
    failures.push(`mobile Trades button top ${mobileNav.tradesTop} is above header bottom ${mobileNav.headerBottom}`);
  }
  if (parseFloat(mobileNav.navPaddingTop) < 16) {
    failures.push(`mobile drawer top padding ${mobileNav.navPaddingTop} is under 16px`);
  }
  if (mobileNav.ctaText !== "Request Callback") failures.push(`mobile drawer CTA text mismatch: ${mobileNav.ctaText}`);
  if (mobileNav.ctaColor !== "rgb(255, 255, 255)") failures.push(`mobile drawer CTA color ${mobileNav.ctaColor} is not #ffffff`);
  {
    const fg = parseRgb(mobileNav.ctaColor);
    const bg = parseRgb(mobileNav.ctaBackground);
    const ratio = fg && bg ? contrastRgb(fg, bg) : 0;
    if (ratio < 5.5) failures.push(`mobile drawer CTA contrast ${ratio.toFixed(2)} < 5.5`);
  }
  await page.screenshot({ path: path.join(ARTIFACTS, "trades_dropdown_390.png") });
  if (consoleErrors.length) failures.push(`nav QA console: ${consoleErrors.join(" | ")}`);
  await page.close();
}

await browser.close();

const pairs = [
  ["#FFFFFF", "#A84018"],
  ["#15232E", "#F8F7F4"],
  ["#3D4A54", "#F8F7F4"],
  ["#F8F7F4", "#15232E"],
  ["#E8E2D6", "#15232E"],
  ["#A84018", "#F8F7F4"],
  ["#3D4A54", "#FFFFFF"],
  ["#E8E2D6", "#15232E"],
  ["#E8C9A8", "#15232E"],
  ["#FFFFFF", "#15232E"],
  ["#8B3A16", "#F8F7F4"],
];
for (const [fg, bg] of pairs) {
  const ratio = contrast(fg, bg);
  if (ratio < 4.5) failures.push(`contrast ${fg} on ${bg} = ${ratio.toFixed(2)}`);
}

if (failures.length) {
  console.log("BROWSER QA FAIL");
  for (const f of failures) console.log(" -", f);
  process.exit(1);
}
console.log("BROWSER QA PASS");
console.log("Screenshots: home_1440_v2.png, home_390_v2.png, faq_1440_v2.png, faq_390_v2.png, for-contractors_1440_v2.png, for-contractors_390_v2.png, trades_dropdown_1440.png, trades_dropdown_390.png, septic_1440_v2.png, septic_390_v2.png, how_it_works_1440.png, how_it_works_390.png");
