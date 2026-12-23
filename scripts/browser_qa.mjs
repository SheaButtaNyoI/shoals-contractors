import puppeteer from "puppeteer-core";
import fs from "node:fs";
import path from "node:path";

const BASE = "http://127.0.0.1:8080";
const ARTIFACTS = "/opt/cursor/artifacts";
const PAGES = [
  "/",
  "/mobile-home-setup/",
  "/boat-docks/",
  "/septic/",
  "/water-wells/",
  "/wildlife-removal/",
  "/privacy/",
  "/terms/",
  "/404.html",
];
const VIEWPORTS = [
  { name: "desktop-1440", width: 1440, height: 900 },
  { name: "mobile-390", width: 390, height: 844 },
  { name: "mobile-320", width: 320, height: 720 },
];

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
  page.on("pageerror", (err) => consoleErrors.push(String(err)));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });

  for (const route of PAGES) {
    consoleErrors.length = 0;
    const url = BASE + route;
    const resp = await page.goto(url, { waitUntil: "networkidle0", timeout: 30000 });
    if (!resp || ![200, 304].includes(resp.status())) failures.push(`${vp.name} ${route} HTTP ${resp && resp.status()}`);
    await page.waitForSelector(".disclosure", { timeout: 5000 });
    await new Promise((r) => setTimeout(r, 250));

    const metrics = await page.evaluate(() => {
      const doc = document.documentElement;
      const body = document.body;
      const overflow = Math.max(doc.scrollWidth, body.scrollWidth) - window.innerWidth;
      const disclosure = document.querySelector(".disclosure");
      const h1 = document.querySelector("h1");
      const disclosureBeforeH1 = Boolean(
        disclosure && h1 && disclosure.compareDocumentPosition(h1) & Node.DOCUMENT_POSITION_FOLLOWING
      );
      const telLinks = [...document.querySelectorAll('a[href^="tel:"]')].map((a) => a.getAttribute("href"));
      const placeholders = document.body.innerText.includes("[NEED:") || document.body.innerText.includes("[PLACEHOLDER");
      const consent = document.querySelector('input[name="consent"]');
      return {
        overflow,
        disclosureBeforeH1,
        telLinks,
        placeholders,
        consentChecked: consent ? consent.checked : null,
        title: document.title,
      };
    });

    if (metrics.overflow > 1) failures.push(`${vp.name} ${route} horizontal overflow ${metrics.overflow}px`);
    if (!metrics.disclosureBeforeH1) failures.push(`${vp.name} ${route} disclosure not before H1`);
    if (metrics.telLinks.length) failures.push(`${vp.name} ${route} unexpected tel links: ${metrics.telLinks.join(",")}`);
    if (metrics.placeholders) failures.push(`${vp.name} ${route} raw placeholder visible`);
    if (metrics.consentChecked === true) failures.push(`${vp.name} ${route} consent prechecked`);
    if (consoleErrors.length) failures.push(`${vp.name} ${route} console: ${consoleErrors.join(" | ")}`);

    if ((route === "/" || route === "/septic/") && (vp.width === 1440 || vp.width === 390)) {
      const slug = route === "/" ? "home" : "septic";
      const file = path.join(ARTIFACTS, `${slug}_${vp.width}.png`);
      await page.screenshot({ path: file, fullPage: false });
    }
  }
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
console.log("Screenshots: home_1440.png, home_390.png, septic_1440.png, septic_390.png");
