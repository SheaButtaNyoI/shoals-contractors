# Shoals Contractors

Static referral hub for [shoalscontractors.com](https://shoalscontractors.com/). The site connects Lauderdale and Colbert County, Alabama homeowners with independent local contractors for five trades. It is not a licensed contractor and does not perform contracting work directly.

## Pages

- `/` home
- `/mobile-home-setup/`
- `/boat-docks/`
- `/septic/`
- `/water-wells/`
- `/wildlife-removal/`
- `/faq/`
- `/for-contractors/`
- `/directory/`
- `/privacy/`
- `/terms/`
- `/llms.txt`
- `404.html`

Town coverage lives as a compact service-area strip on the home page (`/#florence`, `/#muscle-shoals`, `/#killen`, `/#tuscumbia`, `/#sheffield`, `/#rogersville`, plus Lexington, Cherokee, Leighton, Town Creek, Waterloo, and Greenhill) and as town notes on each service page. There are no standalone town URLs.

All asset, config, and page links use relative paths so the same files work on the GitHub Pages project preview and on the custom domain.

## Membership app

Contractor applications run in the Shoals Contractors membership app at `https://members.shoalscontractors.com`. `/for-contractors/` embeds it with `embed.js` and `data-shoals-embed="join"` for the four-step application. The noscript fallback opens `https://members.shoalscontractors.com/#/join`. A Founding Members banner sits with that signup and states that the first Founding Members start with a 14-day free proof test before billing starts, then receive an exclusive 1-year discounted rate, with pricing that varies by trade and placement.

`/directory/` currently shows a founding-member opening-soon card instead of the live directory embed, because no founding member has been approved yet. An HTML comment on that page marks where `data-shoals-embed="directory"` can be restored from `https://members.shoalscontractors.com` after the first real member is verified.

The script adds a frame and resizes it to fit the content. Rebuild the HTML with `python3 scripts/build_pages.py` after changing the embed or page copy.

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

The five service lines are live local `(256)` numbers with `phoneActive: true`. The site-wide `mainPhone` is `(256) 804-0061` (`tel:+12568040061`) and is used on the homepage, FAQ, For Contractors, Privacy, Terms, and the mobile sticky bar on those pages. Trade pages keep their dedicated `(256)` Twilio numbers, which route to the same referral line.

When a number is empty or `phoneActive` is `false`, the UI shows:

> Call (256) 804-0061 — or request a free callback below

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

Every HTML page loads GoatCounter with the official `count.js` tracker, a campaign/referrer callback, and a `<noscript>` pixel fallback:

```html
<script>
  window.goatcounter = window.goatcounter || {};
  window.goatcounter.referrer = function () { /* utm_source/utm_medium/utm_campaign/ref or document.referrer */ };
</script>
<script data-goatcounter="https://shoalscontractors.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
<noscript>
  <img src="https://shoalscontractors.goatcounter.com/count?p=%2F&amp;t=..." width="1" height="1" style="position:absolute;left:-9999px" alt="">
</noscript>
```

Native `count.js` pageviews collect path, title, screen/viewport size, browser, OS, location, referrer, and campaign query parameters. The referrer callback stores sanitized `utm:source/medium/campaign` or `ref:<val>` values, capped at 120 characters, and never includes names, phone numbers, or emails. `no_onload` and `no_events` are not set, so native pageviews stay active. Custom events are sent only from `assets/js/analytics.js`; pages do not also use `data-goatcounter-click`, which would double-count the same interaction.

Custom GoatCounter events use `window.goatcounter.count({ path, title, event: true })`. Paths never start with `/`. Repeatable click, submit, and error events set `no_session: true` so every interaction counts. One-per-load events are `form-start`, `scroll-depth`, `section-view`, `video-play`, `video-progress-50`, and `video-complete`. If `count.js` is still loading, `analytics.js` queues events and flushes them for up to 5 seconds. Dashboard: [shoalscontractors.goatcounter.com](https://shoalscontractors.goatcounter.com/).

GoatCounter events:

- `phone-click/<trade>` — `tel:` taps for the five live `(256)` numbers (`placement` in the title)
- `email-click/<page-slug>` — `mailto:` taps
- `trade-card-click/<trade>` — homepage and 404 trade cards
- `nav-click/<slug>` — header, footer, brand, town, and other internal navigation
- `cta-click/<placement>` — `#callback` / request-callback buttons
- `form-start/<trade>` — first form focus or input, once per page load
- `form-submit/<trade>` — valid callback form submit
- `form-validation-error/<trade>` — failed validation; title includes invalid field names and count only
- `outbound-click/<hostname>` — external links, including the Facebook Page
- `scroll-depth/<page-slug>/25|50|75|90` — once per threshold per page load
- `section-view/<page-slug>/<section-id>` — once per key section per page load (`services`, `how-it-works`, `service-area`, `callback`, `faq`, and similar)
- `video-play/shoals-overview` — first overview-video play, once per page load
- `video-progress-50/shoals-overview` — overview video reaches 50%, once per page load
- `video-complete/shoals-overview` — overview video ends, once per page load
- `404-not-found/<sanitized-path>` — branded `404.html` load, using the missing URL path

Keep `config.js` and `assets/js/config.js` in sync with `site-config.json`. Google Analytics 4 (`G-RR1FZL7L38`) and Microsoft Clarity (`zzuglaebj2`) load after `load`/`requestIdleCallback` unless Do Not Track or Global Privacy Control is on. `metaPixelId` stays empty, so the Meta Pixel script does not load.

GA4 and Clarity continue to receive the existing `snake_case` funnel events. Those payloads never include names, phone numbers, emails, street addresses, or message bodies:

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
