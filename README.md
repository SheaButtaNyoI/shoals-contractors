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
- `404.html`

Town coverage lives as sections on the home page (`/#florence`, `/#muscle-shoals`, `/#killen`, `/#tuscumbia`, `/#sheffield`, `/#rogersville`) and as town notes on each service page. There are no standalone town URLs.

All asset, config, and page links use relative paths so the same files work on a GitHub Pages project URL (`https://sheabuttanyoi.github.io/shoals-contractors/`) and on the custom domain.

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

When a number is empty or `phoneActive` is `false`, the UI shows:

> Local (256) call line activating soon — request a free callback below

No `tel:` link is rendered until a real `(256)` number is pasted in and the matching `*Active` flag is `true`.

### Other launch fields

| Key | Purpose |
|---|---|
| `contactEmail` | Public contact email |
| `businessEntityName` | Legal entity operating Shoals Contractors |
| `mailingAddress` | Business mailing address, P.O. box only — never a home address |
| `copyrightYear` | Footer year |
| `effectiveDate` | Privacy and terms effective date |
| `formProvider` | Form processor name |
| `callTrackingProvider` | Phone or call-tracking provider name |
| `analyticsProvider` | Analytics provider name, if used |
| `retentionPeriod` | How long form and call records are kept |
| `callRecordingEnabled` | Set `true` only if calls are actually recorded |

Empty values render honest fallbacks such as “Contact email coming soon.” Homeowner-facing pages never show raw placeholder brackets.

### Forms

Each service has `formEndpoint`, `tradeTag`, and `subjectPrefix`. When `formEndpoint` is empty, the callback form stays on the page and shows an honest “not connected yet” status instead of a fake success.

Every form includes a required consent checkbox that is unchecked by default.

## GitHub Pages

This repository includes `.nojekyll` so Pages serves the static files without Jekyll.

`CNAME.ready` contains `shoalscontractors.com`. It is **not** named `CNAME` yet, so the project preview at `https://sheabuttanyoi.github.io/shoals-contractors/` can work before DNS is pointed.

When the custom domain is ready, rename the file in one line:

```bash
mv CNAME.ready CNAME
```

Then commit and push. Point DNS for `shoalscontractors.com` at GitHub Pages after that rename.

Canonical URLs in `sitemap.xml`, `robots.txt`, and page `<link rel="canonical">` tags use `https://shoalscontractors.com/`.

## QA

```bash
python3 scripts/qa.py
```
