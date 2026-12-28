# Shoals Contractors

Static referral hub for [shoalscontractors.com](https://shoalscontractors.com/). The site connects Lauderdale and Colbert County, Alabama homeowners with independent local contractors for five trades. It is not a licensed contractor and does not perform contracting work directly.

## Pages

- `/` home
- `/mobile-home-setup/`
- `/boat-docks/`
- `/septic/`
- `/water-wells/`
- `/wildlife-removal/`
- `/privacy/`
- `/terms/`
- `/llms.txt`
- `404.html`

Town coverage lives as sections on the home page (`/#florence`, `/#muscle-shoals`, `/#killen`, `/#tuscumbia`, `/#sheffield`, `/#rogersville`) and as town notes on each service page. There are no standalone town URLs.

All asset, config, and page links use relative paths so the same files work on the GitHub Pages project preview and on the custom domain.

## Local preview

```bash
python3 -m http.server 8080
```

Open `http://127.0.0.1:8080/`.

To rebuild HTML from `scripts/build_pages.py`:

```bash
python3 scripts/build_pages.py
```

## Plug-and-play config

Edit **`site-config.json`** and keep **`config.js`** in sync.

### Phone slots

Each of the five services, plus the main line, has `phone`, `phoneDisplay`, and `phoneActive` (`mainPhone`, `mainPhoneDisplay`, `mainPhoneActive` for the site-wide number).

The five service lines are live local `(256)` numbers with `phoneActive: true`. The site-wide `mainPhone` slot stays inactive so the homepage sends visitors to the trade-specific lines and the callback form.

When a number is empty or `phoneActive` is `false`, the UI shows:

> Local (256) call line activating soon — request a free callback below

Each live `(256)` button or number is shown with this disclaimer:

> Calls to this number are routed to an independent local contractor or to our referral line. Shoals Contractors is a referral service, not the contractor.

### Other launch fields

| Key | Purpose |
|---|---|
| `contactEmail` | Public contact email |
| `facebookUrl` | Official Facebook Page URL |
| `businessEntityName` | Legal entity operating Shoals Contractors |
| `mailingAddress` | Business mailing address, P.O. box only — never a home address |
| `copyrightYear` | Footer year |
| `effectiveDate` | Privacy and terms effective date |
| `formProvider` | Form processor name |
| `callTrackingProvider` | Phone or call-tracking provider name |
| `analyticsProvider` | Analytics provider name, if used |
| `analytics` | GoatCounter provider, site code, and count endpoint, plus Shoals `ga4MeasurementId` `G-RR1FZL7L38` and `clarityProjectId` `zzuglaebj2`. `metaPixelId` stays empty until a dedicated Meta pixel is added |
| `retentionPeriod` | How long form and call records are kept |
| `callRecordingEnabled` | Set `true` only if calls are actually recorded |
| `formEndpoint` | Formspree form URL used by every callback form |

The live contact email is `info@shoalscontractors.com`. Mailing address stays omitted until a P.O. box exists. Homeowner-facing pages never show raw placeholder brackets.

### Forms

Each service has `formEndpoint`, `tradeTag`, and `subjectPrefix`. Every callback form posts to Formspree, including the non-JavaScript fallback.

Every form includes a required consent checkbox that is unchecked by default, plus hidden `consent_version`, `page_url`, and `submitted_at` fields filled by `site.js`. Each form also carries `data-clarity-mask="true"` and hidden campaign/attribution fields filled by `assets/js/analytics.js`.

## Analytics

Every HTML page loads the Shoals Contractors GoatCounter script:

```html
<script data-goatcounter="https://shoalscontractors.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
```

Custom click and conversion events are recorded by the shared `assets/js/analytics.js` script, which every page loads after `site.js`. Events use `window.goatcounter.count({ path, title, event: true })` and never include form field values. Dashboard: [shoalscontractors.goatcounter.com](https://shoalscontractors.goatcounter.com/).

Keep `config.js` and `assets/js/config.js` in sync with `site-config.json`. Google Analytics 4 (`G-RR1FZL7L38`) and Microsoft Clarity (`zzuglaebj2`) load after `load`/`requestIdleCallback` unless Do Not Track or Global Privacy Control is on. `metaPixelId` stays empty, so the Meta Pixel script does not load.

Funnel events use `snake_case` names and never include names, phone numbers, emails, street addresses, or message bodies:

- `attribution_landing` — once per session, with non-PII UTM, referrer host, and device type
- `scroll_depth` — `25`, `50`, `75`, `90` once per threshold per page
- `trade_card_click` — trade cards and trade nav links (`trade`, `placement`)
- `phone_call_click` — `tel:` taps (`trade`, `placement`)
- `facebook_page_click` / `outbound_link_click` — external links, including the Shoals Contractors Facebook Page (`host`, `placement`)
- `sticky_cta_click` — mobile sticky-bar CTA (`placement`)
- `faq_toggle` — FAQ `<details>` opened (`placement`)
- `form_start` / `form_field_interact` — first form engagement and non-PII field names only (`placement`)
- `form_submit_attempt` / `form_submit_success` / `form_submit_error` — callback form lifecycle (`placement`); GA4 also receives `generate_lead` on success when GA4 is active
- `video_play` — first play of the homepage overview video, once per page load (`video`: `shoals-overview`, `placement`: `how-it-works`)
- `video_complete` — homepage overview video reaches the end, once per page load (`video`: `shoals-overview`, `placement`: `how-it-works`)

Existing GoatCounter path events remain in place:

- `click/phone/<page>/<placement>/<service>` — `tel:` taps, with placement such as `card`, `hero-phone`, `sticky`, or `footer`
- `click/email/<page>/<placement>` — `mailto:` taps
- `click/cta/<page>/<label>/<placement>` — quote / callback buttons such as `request-callback`
- `form/submit/callback-<page>` — valid callback form submissions (`callback-home` may append the selected service)
- `click/service/<slug>` — homepage and 404 service-card links
- `click/nav/<placement>/<target>` — header, footer, and in-page navigation
- `click/town/<town>` — town chips and town-section links
- `click/outbound/<host>` — outbound links that leave this site

## GitHub Pages

This repository includes `.nojekyll` so Pages serves the static files without Jekyll.

`CNAME` contains `shoalscontractors.com` so GitHub Pages can serve the custom domain. Point DNS for `shoalscontractors.com` at GitHub Pages.

Canonical URLs in `sitemap.xml`, `robots.txt`, and page `<link rel="canonical">` tags use `https://shoalscontractors.com/`.

`robots.txt` allows all crawlers and points to `https://shoalscontractors.com/sitemap.xml`. `sitemap.xml` lists every live public HTML page. `llms.txt` is the LLM-readable overview of the same pages.

IndexNow ownership is verified by the UTF-8 key file at the site root: `https://shoalscontractors.com/85f6e5a0cd537c0332074e8415178866.txt`. After a deploy, submit the sitemap URLs with that key.

## QA

```bash
python3 scripts/qa.py
python3 -m http.server 8080
node scripts/browser_qa.mjs
```
