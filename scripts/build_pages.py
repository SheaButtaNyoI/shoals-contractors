#!/usr/bin/env python3
"""Build Shoals Contractors HTML pages from Lori Marketing paste-ready copy."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]

HOME_DISCLOSURE = (
    "Shoals Contractors is an independent local referral service connecting homeowners in "
    "Lauderdale and Colbert counties with independent local contractors. We do not perform "
    "contracting work directly. Calls and requests are passed to independent local contractors, "
    "licensed or permitted where Alabama requires it."
)
FOOTER_NOT_CONTRACTOR = (
    "Shoals Contractors does not move, install, build, pump, drill, repair, or remove anything, "
    "and does not employ the contractors it refers to. Contractors are independent businesses. "
    "Any price, contract, schedule, warranty, or workmanship is between you and the contractor you hire."
)
FOOTER_LICENSES = (
    "Shoals Contractors does not hold contractor licenses and does not display any contractor's "
    "license number. Before hiring, ask the contractor for their license, certification, or permit "
    "and check it with the issuing Alabama agency."
)
CONSENT_TCPA = (
    "I agree that Shoals Contractors and the independent local contractor(s) it refers my request to "
    "may contact me about my request at the phone number I provided, including by calls and text "
    "messages, which may be sent using automated technology or an artificial or prerecorded voice. "
    "Consent is not a condition of any purchase. Message and data rates may apply. I can revoke "
    "consent at any time by any reasonable means, including replying STOP to a text."
)
REFERRAL_SUBLINE = (
    "Referral only — Shoals Contractors connects homeowners with independent, third-party local "
    "contractors and does not perform work or hold a trade license."
)
HOME_H1 = "Find Independent Local Contractors in Lauderdale & Colbert Counties"
SEPTIC_H1 = "Septic Pumping & Service Referrals in Lauderdale & Colbert Counties"
GOATCOUNTER_COUNT = "https://shoalscontractors.goatcounter.com/count"
GOATCOUNTER_SCRIPT = (
    '  <script data-goatcounter="https://shoalscontractors.goatcounter.com/count" '
    'async src="https://gc.zgo.at/count.js"></script>'
)
MEMBERSHIP_APP_URL = "https://members.shoalscontractors.com"
GOATCOUNTER_CONFIG = """  <script>
    window.goatcounter = window.goatcounter || {};
    window.goatcounter.referrer = function () {
      function clean(value) {
        var text = String(value || "").trim().toLowerCase();
        if (!text) return "";
        if (text.indexOf("@") !== -1) return "";
        var digits = text.replace(/\\D/g, "");
        if (digits.length >= 10 && digits.length >= text.replace(/\\s/g, "").length - 2) return "";
        return text.replace(/[^a-z0-9._-]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40);
      }
      try {
        var params = new URLSearchParams(location.search || "");
        var source = clean(params.get("utm_source"));
        var medium = clean(params.get("utm_medium"));
        var campaign = clean(params.get("utm_campaign"));
        var ref = clean(params.get("ref"));
        var parts = [];
        if (source || medium || campaign) {
          parts.push("utm:" + (source || "-") + "/" + (medium || "-") + "/" + (campaign || "-"));
        }
        if (ref) parts.push("ref:" + ref);
        var packed = parts.join(" ").slice(0, 120);
        if (packed) return packed;
      } catch (err) {}
      return document.referrer || "";
    };
  </script>"""


def goatcounter_block(path: str, title: str) -> str:
    pixel_path = quote(path, safe="")
    pixel_title = quote(title, safe="")
    return (
        f"{GOATCOUNTER_CONFIG}\n"
        f"{GOATCOUNTER_SCRIPT}\n"
        "  <noscript>\n"
        f'    <img src="{GOATCOUNTER_COUNT}?p={pixel_path}&amp;t={pixel_title}" '
        'width="1" height="1" style="position:absolute;left:-9999px" alt="">\n'
        "  </noscript>"
    )


def goatcounter_path(canonical: str, *, not_found: bool = False) -> str:
    if not_found:
        return "/404.html"
    if canonical.rstrip("/") == "https://shoalscontractors.com":
        return "/"
    prefix = "https://shoalscontractors.com"
    if canonical.startswith(prefix):
        path = canonical[len(prefix) :] or "/"
        return path if path.startswith("/") else "/" + path
    return "/"
CONSENT_VERSION = "2026-12-22-v2"
CONTACT_EMAIL = "info@shoalscontractors.com"
FACEBOOK_URL = "https://www.facebook.com/profile.php?id=61598329942633"
FACEBOOK_LINK = (
    f'<a href="{FACEBOOK_URL}" target="_blank" rel="noopener noreferrer">Facebook</a>'
)
EFFECTIVE_DATE = "December 31, 2026"
PRIVACY_UPDATED_DATE = "December 31, 2026"
FORMSPREE_ENDPOINT = "https://formspree.io/f/mpprodnv"
MAILTO_LINK = f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>'
HOME_TITLE = "Shoals Contractors | Lauderdale & Colbert Referrals"
PHONE_DISCLAIMER = (
    "Calls to this number are routed to an independent local contractor or to our referral line. "
    "Shoals Contractors is a referral service, not the contractor."
)
MAIN_PHONE = {"display": "(256) 804-0061", "tel": "+12568040061"}
TRADE_PHONES = {
    "mobile-home-setup": {"label": "Mobile home set-up", "display": "(256) 588-9975", "tel": "+12565889975"},
    "boat-docks": {"label": "Boat docks", "display": "(256) 607-8224", "tel": "+12566078224"},
    "septic": {"label": "Septic", "display": "(256) 314-9525", "tel": "+12563149525"},
    "water-wells": {"label": "Water wells", "display": "(256) 818-3536", "tel": "+12568183536"},
    "wildlife-removal": {"label": "Wildlife removal", "display": "(256) 871-4073", "tel": "+12568714073"},
}
NOT_FOUND_BASE_SCRIPT = """  <script>
    (function () {
      var prefix = location.pathname.startsWith('/shoals-contractors/') ? '/shoals-contractors/' : '/';
      document.write('<base href="' + prefix + '">');
      document.write('<link rel="icon" href="' + prefix + 'assets/favicon-32.png" type="image/png" sizes="32x32">');
      document.write('<link rel="apple-touch-icon" href="' + prefix + 'assets/apple-touch-icon.png">');
      document.write('<link rel="preconnect" href="https://fonts.googleapis.com">');
      document.write('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>');
      document.write('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,560;9..144,650&family=Source+Sans+3:wght@400;600;700&display=swap" media="print" onload="this.media=\\'all\\'">');
      document.write('<link rel="stylesheet" href="' + prefix + 'assets/css/site.css">');
      document.addEventListener('DOMContentLoaded', function () {
        var img = document.querySelector('.brand img');
        if (img) img.src = prefix + 'assets/shoals-bridge-seal.png';
      });
    })();
  </script>"""
NOT_FOUND_BOOT_SCRIPT = """  <script>
    (function () {
      var prefix = location.pathname.startsWith('/shoals-contractors/') ? '/shoals-contractors/' : '/';
      document.write('<script src="' + prefix + 'config.js"><\\/script>');
      document.write('<script src="' + prefix + 'assets/js/site.js"><\\/script>');
      document.write('<script src="' + prefix + 'assets/js/analytics.js"><\\/script>');
    })();
  </script>"""
RETENTION_COPY = (
    "We keep homeowner form requests and call records for up to 24 months, and consent records for 4 years, "
    "then delete them. We keep unapproved contractor membership applications for up to 24 months, and we keep "
    "active member, billing, and contract records for the duration of the membership plus up to 7 years as needed "
    "for tax, accounting, and legal compliance."
)
SHARE_COPY = (
    "We do not sell your personal information for money to unrelated third parties. We share your "
    "request with independent local contractors so they can respond to you. Those contractors may "
    "pay us a flat advertising or referral fee. We do not share your information for their unrelated "
    "marketing."
)
GOOGLE_FONTS_COPY = (
    "Our pages load fonts from Google Fonts, so Google receives your IP address and browser "
    "information when a page loads."
)
ANALYTICS_COLLECT_COPY = (
    "basic technical information such as browser type, pages visited, the page or search that "
    "brought you here, campaign/UTM and referrer attribution (including UTM parameters and ad click IDs), the referring "
    "page, device type, viewport size, session page views, and time on page, plus which buttons "
    "or links were used (for example phone, email, quote buttons, FAQ opens, scroll depth, and "
    "form submissions). We collect this through GoatCounter, a privacy-friendly, cookieless "
    "website analytics service, through GitHub Pages hosting logs, and through first-touch "
    "campaign and referrer attribution stored in your browser session storage. When you send a "
    "callback request, that campaign, referrer, device, and viewport context is submitted with "
    "the form. If we enable optional behavioral analytics or session-replay tools such as Google "
    "Analytics 4, Microsoft Clarity, or advertising conversion pixels, those tools may also "
    "receive page-visit and event information. Form fields that contain personal contact "
    "information are masked from session replays. Analytics events do not include names, phone "
    "numbers, email addresses, street addresses, or message text from the forms."
)
MICROSOFT_PRIVACY_URL = "https://privacy.microsoft.com/privacystatement"
GOOGLE_PRIVACY_URL = "https://policies.google.com/technologies/partner-sites"
ANALYTICS_SHARE_HTML = (
    "GoatCounter provides privacy-friendly, cookieless website analytics, including counts of "
    "page visits and button, link, and form-submit events (form field contents are not sent to "
    "GoatCounter). If enabled by Shoals Contractors, optional third-party tools — including "
    "Google Analytics 4 (Google LLC), Microsoft Clarity (Microsoft Corporation), or a dedicated "
    "Meta advertising conversion pixel (Meta Platforms, Inc.) — may receive visit, device, and "
    "interaction event data using cookies or similar identifiers. If Microsoft Clarity is enabled, "
    "it captures behavioral metrics, heatmaps, and session replays to help us improve the site; "
    "form fields containing personal contact information are masked from replays. See the "
    f'<a href="{MICROSOFT_PRIVACY_URL}" target="_blank" rel="noopener noreferrer">Microsoft Privacy Statement</a> '
    "and "
    f'<a href="{GOOGLE_PRIVACY_URL}" target="_blank" rel="noopener noreferrer">Google Privacy &amp; Terms</a> '
    "for how those providers handle data."
)
PRIVACY_CHOICES_COPY = (
    "You can ask us to tell you what information we have about you, correct it, or delete it, "
    "and you can ask us not to share future requests. You can revoke consent to calls or texts "
    "at any time by any reasonable means, including replying STOP to a text. You can also use "
    "your browser's cookie and storage controls to clear session storage, install the Google "
    "Analytics opt-out browser add-on, and turn on Do Not Track or Global Privacy Control. When "
    "those privacy signals are on, optional analytics and advertising scripts stay off. Contact "
    "us at {email} or through the service phone numbers listed on this site. "
    "Contractor applicants and members may also email {email} to request access to, correction of, "
    "or deletion of their application data (subject to records we must retain for billing, tax, or legal compliance)."
)

TOWNS = [
    {
        "id": "florence",
        "name": "Florence",
        "overview": "Florence is the largest city in the Shoals and the county seat of Lauderdale County, on the north side of the Tennessee River. About 42,700 people live in the city (Census, 2024), and Florence holds close to half of Lauderdale County's housing. Many homes on septic, private wells, or rural lots are in the unincorporated areas around the city, and Wilson Lake runs along the river here.",
        "notes": {
            "mobile-home-setup": "For mobile and manufactured homes in and around Florence, including set-up on lots outside the city.",
            "boat-docks": "For docks, boathouses, and lifts on Wilson Lake near Florence.",
            "septic": "For septic pumping and service on properties around Florence that aren't on city sewer.",
            "water-wells": "For well and pump problems at homes outside Florence's city water lines.",
            "wildlife-removal": "For bats, squirrels, and other animals in attics and crawlspaces in and around Florence.",
        },
    },
    {
        "id": "muscle-shoals",
        "name": "Muscle Shoals",
        "overview": "Muscle Shoals is the largest city in Colbert County, on the south side of the Tennessee River across from Florence. About 17,400 people live in the city (Census, 2024). Outside the city, much of Colbert County is rural, and about a third of Colbert residents live outside the incorporated towns.",
        "notes": {
            "mobile-home-setup": "For moving, set-up, and re-leveling of mobile homes in Muscle Shoals and rural Colbert County.",
            "boat-docks": "For boat lifts and dock work on the river and nearby lakes.",
            "septic": "For septic service on rural Colbert County properties outside Muscle Shoals.",
            "water-wells": "For well pump repair at homes on private wells in Colbert County.",
            "wildlife-removal": "For wildlife in attics, walls, and crawlspaces in Muscle Shoals.",
        },
    },
    {
        "id": "killen",
        "name": "Killen",
        "overview": "Killen is a small town in Lauderdale County, north of Florence, with about 1,000 people in town (Census, 2024). More than half of Lauderdale County's residents live outside the incorporated towns, and the countryside around Killen, toward Wilson Lake and Shoal Creek, includes many homes on septic systems and rural lots.",
        "notes": {
            "mobile-home-setup": "For setting a manufactured home on family land or a rural lot around Killen, including leveling and skirting.",
            "boat-docks": "For dock repair and new docks on Wilson Lake near Killen.",
            "septic": "For septic pumping around Killen, Wilson Lake, and Shoal Creek.",
            "water-wells": "For well drilling and pump repair on rural property around Killen.",
            "wildlife-removal": "For bats and squirrels in attics of country homes around Killen.",
        },
    },
    {
        "id": "tuscumbia",
        "name": "Tuscumbia",
        "overview": "Tuscumbia is the county seat of Colbert County, just south of Muscle Shoals and Sheffield, with about 9,200 people (Census, 2024). Homes inside town are more likely to be on city services, while properties in the surrounding countryside are more likely to use septic systems and, in some cases, private wells.",
        "notes": {
            "mobile-home-setup": "For mobile home set-up, leveling, and skirting in and around Tuscumbia.",
            "boat-docks": "For dock and lift work for Tuscumbia homeowners with property on Wilson, Pickwick, or Wheeler lakes.",
            "septic": "For septic pumping and service in Tuscumbia and nearby rural Colbert County.",
            "water-wells": "For well and pump problems on rural property near Tuscumbia.",
            "wildlife-removal": "For animals in attics and under homes in Tuscumbia.",
        },
    },
    {
        "id": "sheffield",
        "name": "Sheffield",
        "overview": "Sheffield sits in Colbert County on the south bank of the Tennessee River, next to Muscle Shoals and Tuscumbia, with about 9,300 people (Census, 2024). Homes outside the city limits in rural Colbert County are more likely to be on septic.",
        "notes": {
            "mobile-home-setup": "For mobile home moving, set-up, and leveling in Sheffield and nearby Colbert County.",
            "boat-docks": "For dock, boathouse, and lift work along the river near Sheffield.",
            "septic": "For septic pumping and service in Sheffield and nearby rural areas.",
            "water-wells": "For well pump repair at homes on private wells near Sheffield.",
            "wildlife-removal": "For bats, squirrels, and other wildlife in attics and crawlspaces in Sheffield.",
        },
    },
    {
        "id": "rogersville",
        "name": "Rogersville",
        "overview": "Rogersville is a small town in eastern Lauderdale County, with about 1,400 people in town (Census, 2024). The area around it is rural, toward Wheeler Lake, and many homes there use septic systems and sit on rural lots.",
        "notes": {
            "mobile-home-setup": "For setting and leveling mobile homes on rural lots around Rogersville.",
            "boat-docks": "For docks, boathouses, and lifts on Wheeler Lake near Rogersville.",
            "septic": "For septic pumping in Rogersville, around Wheeler Lake, and rural east Lauderdale County.",
            "water-wells": "For well drilling and pump repair in rural east Lauderdale County.",
            "wildlife-removal": "For wildlife removal and attic exclusion around Rogersville.",
        },
    },
]

SERVICES = [
    {
        "slug": "mobile-home-setup",
        "nav": "Mobile home set-up",
        "title": "Mobile Home Moving, Set-Up & Leveling | Lauderdale & Colbert County AL",
        "meta": "Connect with independent local manufactured and mobile home movers and installers in Florence, Killen, Muscle Shoals, Tuscumbia, Sheffield, and Rogersville. Free referral. Ask about AMHC certification.",
        "disclosure": HOME_DISCLOSURE + " Mobile home requests are passed to independent local installers and movers; in Alabama, manufactured home installers are certified by the Alabama Manufactured Housing Commission (AMHC).",
        "h1": "Mobile Home Moving, Set-Up & Leveling in the Shoals",
        "call_label": "Call about mobile home set-up",
        "intro": [
            "Setting a manufactured or mobile home on a rural lot takes more than getting it down the road. The site has to be ready, the home has to be blocked and leveled, tied down, and usually skirted, and the utilities have to be connected. If you're placing a new home, moving one, or fixing one that has settled, this page explains what the work involves and how to reach an independent local installer.",
            "There are about 5,700 mobile and manufactured homes across Lauderdale and Colbert counties (Census, 2020–24), and many sit on country lots outside the towns.",
        ],
        "problems_h": "Common problems Shoals homeowners call about",
        "problems": [
            "<strong>Doors and windows that stick.</strong> Often a sign the home has settled or shifted on its piers.",
            "<strong>Soft or sloping floors.</strong> Can come from piers settling into wet ground, especially after heavy rain.",
            "<strong>Gaps or cracks in the skirting.</strong> Lets cold air, water, and animals in under the home.",
            "<strong>A new home arriving on family land or a bought lot.</strong> The pad, access for the truck, septic or sewer, water, and power all have to be lined up before set-up day.",
            "<strong>Moving a home to a new lot.</strong> Needs a crew that can transport it and set it up at the other end.",
            "<strong>Tie-downs that are loose or missing.</strong> Anchors and straps hold the home down in high wind.",
        ],
        "expect_intro": "Use this as a checklist when you talk with an installer:",
        "expect": [
            "<strong>Site and access.</strong> Is the lot level enough, and can the truck get in? Low limbs, narrow drives, soft ground, and ditches can change the plan.",
            "<strong>Pad or foundation.</strong> Gravel pad, concrete runners, or piers, depending on the home and the lot.",
            "<strong>Blocking and leveling.</strong> Piers set and the home leveled.",
            "<strong>Anchoring and tie-downs.</strong> Anchors and straps installed to the manufacturer's instructions and Alabama rules.",
            "<strong>Skirting.</strong> Vinyl, metal, or block skirting, with vents and an access door.",
            "<strong>Utilities.</strong> Who connects water, sewer or septic, and power, and whether those are included.",
            "<strong>Steps and decks.</strong> Entry steps or landings, if needed.",
            "<strong>Permits.</strong> County move permit if the home is being transported, and any county or town permits for set-up.",
            "<strong>Installation decal.</strong> Ask whether an AMHC installation decal will be placed on the home.",
            "<strong>Price in writing.</strong> What's included, what's extra, and when payment is due.",
        ],
        "license_h": "Alabama licensing note",
        "license": "In Alabama, manufactured home installers are certified by the <strong>Alabama Manufactured Housing Commission (AMHC)</strong>. Transport is handled by AMHC licensees or certified installers, or by federally certified motor carriers, and moving a home may need a county move permit. Before you hire anyone, ask to see their AMHC certification, and check it on the state's AMHC license lookup at licensesearch.alabama.gov/AMHC.",
        "price_intro": "These are published ranges from secondary cost guides, not quotes. Your price depends on the home, the lot, and the distance.",
        "prices": [
            ("Single-wide local move (under 50 miles)", "$3,000–$5,000"),
            ("Set-up, single-wide", "$1,500–$4,000"),
            ("Set-up, double-wide", "$3,500–$8,000"),
            ("Re-leveling", "$500–$1,500"),
            ("Skirting", "$1,000–$2,500"),
        ],
        "price_note": "Source note: published ranges from secondary cost-guide sites, not local quotes.",
        "questions": [
            "Are you an AMHC-certified installer, and what is your certification number?",
            "Have you set homes on lots like mine (slope, soil, access)?",
            "Does your price include anchoring, skirting, steps, and utility hookups?",
            "Who handles the permits?",
            "Can I get the price and scope in writing?",
        ],
        "faqs": [
            ("Do I need an AMHC-certified installer to set up my manufactured home?",
             "Alabama regulates manufactured home installation through the Alabama Manufactured Housing Commission, and installers are certified by AMHC. Ask any installer you're considering for their certification and check it on the state lookup."),
            ("How do I know if my mobile home needs re-leveling?",
             "Common signs are doors or windows that stick or won't close, floors that feel soft or slope, cracks in the skirting, and gaps where the skirting meets the ground. An installer can check the piers and level and tell you what's going on."),
            ("What should be ready before a home is delivered to a rural lot?",
             "Usually the site needs to be cleared and graded, the driveway needs to handle a truck and the home, and septic or sewer, water, and power need to be planned. Ask the installer what they need done before delivery day so you're not paying for a crew to wait."),
            ("Can the same company move my home and set it up?",
             "Some installers also transport homes, and some moves are done by licensed motor carriers. Ask who will do each part, and whether a county move permit is needed."),
            ("Is Shoals Contractors the installer?",
             "No. Shoals Contractors is an independent referral service. We pass your call or request to an independent local installer or mover, and the work, price, and agreement are between you and them."),
        ],
        "form_h": "Request a call back about mobile home set-up",
        "consent": "I agree that Shoals Contractors may share my name, phone number, and request details with an independent local mobile home installer or mover, and that they may call me about my request.",
        "extra_label": "Single-wide or double-wide (optional)",
        "details_label": "Anything the installer should know? (optional)",
        "other": [
            ("Boat docks", "boat-docks/"),
            ("Septic", "septic/"),
            ("Water wells", "water-wells/"),
            ("Wildlife removal", "wildlife-removal/"),
        ],
        "card_h": "Mobile Home Moving, Set-Up & Leveling",
        "card_p": "For manufactured and mobile homes on rural lots in Lauderdale and Colbert counties: moving, set-up, re-leveling, and skirting. In Alabama, installers are certified by the Alabama Manufactured Housing Commission (AMHC).",
        "card_link": "Mobile home set-up",
    },
    {
        "slug": "boat-docks",
        "nav": "Boat docks",
        "title": "Boat Docks, Boathouses & Lifts | Wilson, Pickwick & Wheeler Lakes AL",
        "meta": "Connect with independent local dock, boathouse, and boat lift contractors around Wilson, Pickwick, and Wheeler lakes in Lauderdale and Colbert counties. Free referral. TVA Section 26a permit basics.",
        "disclosure": HOME_DISCLOSURE + " Dock, boathouse, and lift requests are passed to independent local marine contractors.",
        "h1": "Boat Docks, Boathouses & Lifts on Wilson, Pickwick & Wheeler Lakes",
        "call_label": "Call about dock work",
        "intro": [
            "A dock takes weather, waves, and changing lake levels year-round. Whether you're planning a new dock or boathouse, replacing worn decking, or adding a lift, this page covers what to think about, including the TVA permit that usually comes with building on these lakes, and how to reach an independent local contractor.",
        ],
        "problems_h": "Common problems Shoals lake homeowners call about",
        "problems": [
            "<strong>Soft, rotting, or loose decking and railings.</strong>",
            "<strong>A dock or boathouse that leans, shifts, or sits unevenly</strong> after storms or high water.",
            "<strong>Floats that ride low or take on water.</strong>",
            "<strong>A boat lift that won't raise, drops slowly, or has a worn cable or motor.</strong>",
            "<strong>Storm damage</strong> to the roof, walkway, or pilings.",
            "<strong>Planning a new dock or covered boathouse</strong> and not sure where to start with permits.",
        ],
        "expect_intro": "Use this as a checklist when you talk with a contractor:",
        "expect": [
            "<strong>Site visit.</strong> Water depth at the end of the dock, shoreline slope, and how the lake level changes through the year.",
            "<strong>Type of dock.</strong> Fixed, floating, or a combination, and whether it will be covered.",
            "<strong>Size and layout.</strong> Slip size for your boat, walkway width, and roof clearance.",
            "<strong>Materials.</strong> Decking, framing, floats, roofing, and hardware.",
            "<strong>Boat lift.</strong> Type, capacity for your boat's weight, and power supply to the dock.",
            "<strong>TVA permit.</strong> Who prepares and submits the TVA Section 26a application, and whether that cost is included.",
            "<strong>Access.</strong> How materials and equipment reach the site, by land or by water.",
            "<strong>Timeline.</strong> When work can start once permits are approved.",
            "<strong>Price in writing.</strong> What's included, what's extra, and the payment schedule.",
        ],
        "license_h": "Permits and licensing note",
        "license": "Wilson, Pickwick, and Wheeler are TVA reservoirs. Building or changing a dock, boathouse, or similar structure on TVA shoreline usually requires a <strong>TVA Section 26a permit</strong>. Ask the contractor how they handle the permit, and confirm requirements with TVA before work starts. For residential construction or repair work over $10,000, Alabama's <strong>Home Builders Licensure Board (HBLB)</strong> license may apply. Ask the contractor whether their work requires it, and ask to see the license.",
        "price_intro": "These are published ranges from secondary cost guides, not quotes. Your price depends on size, materials, water depth, and access.",
        "prices": [
            ("Small residential dock", "$8,000–$20,000"),
            ("Mid-range dock", "$20,000–$40,000"),
            ("Covered dock", "$30,000–$65,000"),
            ("Boat lift, installed", "$3,000–$30,000+"),
        ],
        "price_note": "Source note: published ranges from secondary cost-guide sites, not local quotes.",
        "questions": [
            "Have you built or repaired docks on my lake?",
            "Will you handle the TVA Section 26a permit, and is it included in the price?",
            "Does this job need an HBLB license, and do you hold one?",
            "What materials do you use, and what warranty comes with the work?",
            "Can I get the price and scope in writing?",
        ],
        "faqs": [
            ("Do I need a permit to build a dock on Wilson, Pickwick, or Wheeler Lake?",
             "Usually, yes. These are TVA reservoirs, and docks and boathouses on TVA shoreline usually need a TVA Section 26a permit. Check with TVA and your contractor before work begins, including for changes to an existing structure."),
            ("Should I repair my dock or replace it?",
             "It depends on the framing, pilings, and floats, not just the decking. If the structure underneath is sound, replacing boards or hardware may be enough. If the frame or supports have shifted or rotted, a contractor can tell you whether repair makes sense."),
            ("What size boat lift do I need?",
             "The lift has to be rated for your boat's weight, including fuel, gear, and anything stored on board. Give the contractor your boat's make, model, and approximate weight so they can size it."),
            ("How long does a new dock take?",
             "Much of the timeline depends on permit approval, plus the contractor's schedule, materials, and weather. Ask for an estimated timeline after the site visit."),
            ("Is Shoals Contractors the dock builder?",
             "No. Shoals Contractors is an independent referral service. We pass your call or request to an independent local marine contractor, and the work, price, and agreement are between you and them."),
        ],
        "form_h": "Request a call back about dock work",
        "consent": "I agree that Shoals Contractors may share my name, phone number, and request details with an independent local dock or marine contractor, and that they may call me about my request.",
        "extra_label": "Lake (Wilson / Pickwick / Wheeler / Not sure)",
        "extra_options": ["Wilson", "Pickwick", "Wheeler", "Not sure"],
        "details_label": "Anything the contractor should know? (optional)",
        "job_type_label": "New build or repair",
        "other": [
            ("Mobile home set-up", "mobile-home-setup/"),
            ("Septic", "septic/"),
            ("Water wells", "water-wells/"),
            ("Wildlife removal", "wildlife-removal/"),
        ],
        "card_h": "Boat Docks, Boathouses & Lifts",
        "card_p": "New docks, dock repair, boathouses, and boat lifts on Wilson, Pickwick, and Wheeler lakes. Most dock and boathouse work on these TVA lakes needs a TVA Section 26a permit.",
        "card_link": "Boat docks",
    },
    {
        "slug": "septic",
        "nav": "Septic",
        "title": "Septic Pumping, Cleaning & Service | Lauderdale & Colbert County AL",
        "meta": "Connect with independent local septic pumping and service pros in rural Lauderdale and Colbert counties, including Killen, Rogersville, Tuscumbia, and Sheffield. Free referral. AOWB licensing explained.",
        "disclosure": HOME_DISCLOSURE + " Septic requests are passed to independent local septic professionals; in Alabama, septic work is done by Alabama Onsite Wastewater Board (AOWB) licensees.",
        "h1": SEPTIC_H1,
        "call_label": "Call about septic service",
        "intro": [
            "A lot of Shoals homes outside the towns are on septic. In Lauderdale County, about half of occupied homes use a septic system (Census, 2025), and much of the county's population lives outside the incorporated towns. If your tank is due for pumping, drains are slow, or you're selling a home and need the system checked, this page explains what to expect and how to reach an independent local septic professional.",
        ],
        "problems_h": "Common problems Shoals homeowners call about",
        "problems": [
            "<strong>Slow drains or gurgling toilets</strong> throughout the house.",
            "<strong>Sewage smell</strong> in the yard or near the tank.",
            "<strong>Standing water or soggy ground</strong> over the drain field.",
            "<strong>Backups</strong> into tubs, showers, or floor drains.",
            "<strong>It's been several years since the last pump-out,</strong> or you don't know when it was done.",
            "<strong>Buying or selling a home on septic</strong> and a lender wants the system evaluated.",
        ],
        "expect_intro": "Use this as a checklist when you talk with a septic professional:",
        "expect": [
            "<strong>Find the tank and lids.</strong> If you don't know where the tank is, say so. Locating and uncovering it can affect the price.",
            "<strong>Pumping and cleaning.</strong> The tank is pumped out and the inside cleaned.",
            "<strong>Condition check.</strong> Ask them to look at the baffles, inlet and outlet, and the tank walls, and tell you what they see.",
            "<strong>Drain field.</strong> Mention any wet spots or smells in the yard.",
            "<strong>Record of service.</strong> Ask for a receipt showing the date and that an AOWB-licensed pumper did the work. You may need it for a lender or the county health department.",
            "<strong>Next pumping date.</strong> Ask when they recommend pumping again.",
            "<strong>Price in writing.</strong> What's included, and any charges for locating the tank, extra distance, or after-hours calls.",
        ],
        "license_h": "Alabama licensing and permit note",
        "license": "In Alabama, only an <strong>Alabama Onsite Wastewater Board (AOWB)</strong> licensee, or a business whose responsible person is licensed, may install, service, clean, or maintain an onsite sewage system (Ala. Code § 34-21A-12(e)). You can check a license on the AOWB license lookup at licensesearch.alabama.gov/AOWB. Septic permits are handled through the county health departments under Alabama Department of Public Health rules. If a lender or owner asks the county health department to evaluate an existing system, Alabama rules call for evidence that the septic tank was pumped within the last 3 years by an AOWB-licensed pumper (Ala. Admin. Code r. 420-3-1-.33(3)).",
        "price_intro": "These are published ranges from secondary cost guides, not quotes.",
        "prices": [
            ("Routine pump-out, Florence–Muscle Shoals", "$270–$360 (average about $315)"),
            ("After-hours emergency pumping, Alabama", "$400–$650"),
            ("Drain field replacement, conventional", "$5,000–$15,000"),
            ("New conventional system, Alabama", "$3,800–$10,000"),
        ],
        "price_note": "Source note: published ranges from a secondary cost-guide site, not local quotes.",
        "extra_section_h": "How often should a septic tank be pumped?",
        "extra_section_p": "The EPA suggests pumping every 3 to 5 years for most households. How often yours needs it depends on tank size, how many people live in the home, and what goes down the drains.",
        "questions": [
            "Are you AOWB-licensed, and what is your license number?",
            "Does the price include locating and uncovering the tank?",
            "Will I get a receipt showing the pumping date?",
            "What did you see when you checked the tank?",
            "When should I plan to pump again?",
        ],
        "faqs": [
            ("How do I know my septic tank needs pumping?",
             "Warning signs include slow drains, gurgling, sewage smells, and wet or soggy spots over the drain field. If it's been more than a few years, or you don't know when it was last pumped, it's worth having it checked."),
            ("Do I need the tank pumped before selling my house?",
             "Alabama has no statewide rule requiring a septic inspection at sale. But if a lender or buyer asks the county health department to evaluate the system, state rules call for evidence the tank was pumped within the last 3 years by an AOWB-licensed pumper. Keep your receipt."),
            ("Who is allowed to pump a septic tank in Alabama?",
             "An AOWB licensee, or a business whose responsible person holds an AOWB license. Ask for the license number and check it on the state lookup."),
            ("Where do I go for a septic permit?",
             "Septic permits are handled by your county health department: the Lauderdale County Health Department or the Colbert County Health Department, under Alabama Department of Public Health rules. Call them before installing or replacing a system."),
            ("Is Shoals Contractors the septic company?",
             "No. Shoals Contractors is an independent referral service. We pass your call or request to an independent local septic professional, and the work, price, and agreement are between you and them."),
        ],
        "form_h": "Request a call back about septic service",
        "consent": "I agree that Shoals Contractors may share my name, phone number, and request details with an independent local septic professional, and that they may call me about my request.",
        "extra_label": "Pumping, repair, or inspection (optional)",
        "details_label": "Anything the septic professional should know? (optional)",
        "other": [
            ("Mobile home set-up", "mobile-home-setup/"),
            ("Boat docks", "boat-docks/"),
            ("Water wells", "water-wells/"),
            ("Wildlife removal", "wildlife-removal/"),
        ],
        "card_h": "Septic Pumping, Cleaning & Service",
        "card_p": "Pumping, cleaning, and repairs for septic systems, mostly on rural property outside the towns. In Alabama, septic work is done by Alabama Onsite Wastewater Board (AOWB) licensees.",
        "card_link": "Septic service",
    },
    {
        "slug": "water-wells",
        "nav": "Water wells",
        "title": "Water Well Drilling & Pump Repair | Lauderdale & Colbert County AL",
        "meta": "Connect with independent well drillers and pump repair pros serving rural Lauderdale and Colbert counties, Alabama. Free referral. ADEM driller licensing explained.",
        "disclosure": HOME_DISCLOSURE + " Well and pump requests are passed to independent well drillers and pump repair professionals; in Alabama, water well drillers are licensed by the Alabama Department of Environmental Management (ADEM).",
        "h1": "Water Well Drilling & Pump Repair in Lauderdale & Colbert Counties",
        "call_label": "Call about well or pump work",
        "intro": [
            "If your home is on a private well, a pump problem means no water for drinking, cooking, washing, or livestock. Some rural Shoals homes use private wells; one estimate puts about 15% of Lauderdale County residents on private wells. Whether you need a new well drilled, a pump replaced, or help with low pressure, this page covers what to expect and how to reach an independent well or pump professional.",
        ],
        "problems_h": "Common problems Shoals homeowners call about",
        "problems": [
            "<strong>No water at all</strong> from the taps.",
            "<strong>Low or sputtering water pressure.</strong>",
            "<strong>The pump runs constantly,</strong> or clicks on and off quickly.",
            "<strong>Cloudy, sandy, or discolored water.</strong>",
            "<strong>A waterlogged or leaking pressure tank.</strong>",
            "<strong>Planning a new home or mobile home on land without city water,</strong> and needing a well drilled.",
        ],
        "expect_intro": "Use this as a checklist when you talk with a well or pump professional:",
        "expect": [
            "<strong>Describe the symptoms.</strong> When the problem started, whether there's any water, and any noises from the pump or pressure tank.",
            "<strong>Pump type.</strong> Submersible (down in the well) or jet pump (above ground), if you know.",
            "<strong>Diagnosis first.</strong> Ask what they'll check before quoting a repair: pump, pressure switch, pressure tank, wiring, and well yield.",
            "<strong>Repair or replace.</strong> Ask whether the pump can be repaired or needs replacing, and why.",
            "<strong>New wells.</strong> Ask about expected depth, casing, the pump and pressure tank, and how the well connects to the house.",
            "<strong>Water testing.</strong> Ask whether testing the water is included or recommended after drilling or a pump change.",
            "<strong>Price in writing.</strong> What's included, what's extra, and any trip charge.",
        ],
        "license_h": "Alabama licensing note",
        "license": "Alabama requires a <strong>water well driller license from the Alabama Department of Environmental Management (ADEM)</strong> to drill a water well (Ala. Code § 22-24-5). Before you hire a driller, ask for their ADEM license and check that it's current. Pump repair is often done by plumbers or pump service companies; ask who will do the work and what license they hold.",
        "price_intro": "These are published ranges from secondary cost guides, not quotes. Well cost depends heavily on depth and ground conditions.",
        "prices": [
            ("New well, about 120 ft complete system, Florence", "About $4,320 average ($24–$52 per foot)"),
            ("Pump replacement", "$1,500–$4,000"),
        ],
        "price_note": "Source note: published ranges from secondary cost-guide sites, not local quotes.",
        "questions": [
            "For drilling: do you hold a current ADEM water well driller license?",
            "What will you check before giving me a price?",
            "Is the pressure tank or switch part of the problem?",
            "What warranty comes with a new pump or a new well?",
            "Can I get the price and scope in writing?",
        ],
        "faqs": [
            ("Why did my well suddenly stop producing water?",
             "It can be the pump, the pressure switch, the pressure tank, a wiring or breaker problem, or the water level in the well itself. A professional can test these to find the cause before recommending a repair."),
            ("Should I repair or replace my well pump?",
             "It depends on the pump's age, what's broken, and the cost of pulling and repairing it compared with replacing it. Ask the professional to explain the options and prices."),
            ("Who can drill a water well in Alabama?",
             "A driller licensed by the Alabama Department of Environmental Management (ADEM). Ask for the license and confirm it's current before work starts."),
            ("I'm putting a mobile home on land without city water. What should I plan for?",
             "You'll likely need a well or another water source, plus septic and power. Talk with a licensed driller early, because well location and depth affect cost and timing."),
            ("Is Shoals Contractors the well driller?",
             "No. Shoals Contractors is an independent referral service. We pass your call or request to an independent well driller or pump repair professional, and the work, price, and agreement are between you and them."),
        ],
        "form_h": "Request a call back about well or pump work",
        "consent": "I agree that Shoals Contractors may share my name, phone number, and request details with an independent well driller or pump repair professional, and that they may call me about my request.",
        "extra_label": "New well, pump repair, or pressure tank (optional)",
        "details_label": "Anything the professional should know? (optional)",
        "other": [
            ("Mobile home set-up", "mobile-home-setup/"),
            ("Boat docks", "boat-docks/"),
            ("Septic", "septic/"),
            ("Wildlife removal", "wildlife-removal/"),
        ],
        "card_h": "Water Well Drilling & Pump Repair",
        "card_p": "New wells, well pump repair, and pressure tank problems for homes on private wells. Alabama requires ADEM licensing for water well drillers.",
        "card_link": "Water wells",
    },
    {
        "slug": "wildlife-removal",
        "nav": "Wildlife removal",
        "title": "Wildlife, Bat & Squirrel Removal & Attic Exclusion | Shoals AL",
        "meta": "Connect with independent nuisance wildlife operators serving Lauderdale and Colbert counties for bats, squirrels, and animals in the attic, plus sealing entry points. Free referral. Permit basics.",
        "disclosure": HOME_DISCLOSURE + " Wildlife requests are passed to independent nuisance wildlife operators; in Alabama, nuisance wildlife control operators are permitted by the Alabama Department of Conservation and Natural Resources (Outdoor Alabama).",
        "h1": "Wildlife, Bat & Squirrel Removal and Attic Exclusion in the Shoals",
        "call_label": "Call about wildlife removal",
        "intro": [
            "Scratching in the ceiling at night, bats circling the house at dusk, or droppings in the attic usually means an animal has found a way in. Getting the animal out is only half the job. If the gaps it used stay open, another one can move in. This page explains what to expect, including sealing entry points, and how to reach an independent permitted wildlife operator.",
        ],
        "problems_h": "Common problems Shoals homeowners call about",
        "problems": [
            "<strong>Bats in the attic</strong> or coming out from under the eaves at dusk.",
            "<strong>Squirrels in the attic or walls,</strong> often heard running or chewing during the day.",
            "<strong>Raccoons or other animals</strong> in the attic, crawlspace, or under a deck or mobile home.",
            "<strong>Animals under a mobile home,</strong> getting in through damaged or open skirting.",
            "<strong>Droppings, smells, or damaged insulation</strong> in the attic.",
            "<strong>Animals coming back</strong> after an earlier removal.",
        ],
        "expect_intro": "Use this as a checklist when you talk with a wildlife operator:",
        "expect": [
            "<strong>Inspection.</strong> They look for entry points, droppings, and signs of nesting, inside and outside.",
            "<strong>Identify the animal.</strong> Bats, squirrels, raccoons, and others are handled differently.",
            "<strong>Removal plan.</strong> How the animals will be removed, and whether one-way doors will be used so animals can leave but not get back in.",
            "<strong>Exclusion.</strong> Sealing the gaps and holes the animals used, such as eaves, vents, roofline gaps, and damaged skirting.",
            "<strong>Young animals.</strong> Ask whether there could be young in the attic that can't leave yet, and how that affects timing.",
            "<strong>Cleanup.</strong> Whether removing droppings or damaged insulation is included or quoted separately.",
            "<strong>Follow-up.</strong> Whether they come back to check, and any warranty on the exclusion work.",
            "<strong>Price in writing.</strong> What's included and what's extra.",
        ],
        "license_h": "Alabama permit note",
        "license": "In Alabama, nuisance wildlife control is done by operators who hold a <strong>Nuisance Wildlife Control Operator (NWCO) permit from the Alabama Department of Conservation and Natural Resources (ADCNR)</strong>, listed through Outdoor Alabama. Before you hire anyone, ask for their NWCO permit.",
        "extra_section_h": "A note on bats and timing",
        "extra_section_p": "Bats raise their young in the warmer months, and young bats can't fly yet. Sealing bats in during that time can trap the young inside. Ask the operator about timing before any exclusion work on bats.",
        "safety_h": "Safety",
        "safety_p": "Don't try to catch or handle bats or other wild animals yourself. Bats and some other wildlife can carry rabies. If you or someone in your home was bitten or scratched, or you woke up with a bat in the room, contact your doctor or the county health department.",
        "price_intro": "This is a published range from secondary cost guides, not a quote.",
        "prices": [
            ("Bat removal and exclusion", "$700–$2,200 typical"),
        ],
        "price_note": "Source note: published range from secondary cost-guide sites, not a local quote.",
        "questions": [
            "Do you hold an Alabama NWCO permit?",
            "What animal is it, and where is it getting in?",
            "Does your price include sealing the entry points?",
            "Could there be young animals inside, and does that change the timing?",
            "Do you offer a warranty on the exclusion work?",
        ],
        "faqs": [
            ("Why do animals keep coming back after removal?",
             "Usually because the entry points were left open. Removal without sealing the gaps often leads to another animal moving in. Ask whether exclusion is part of the job."),
            ("How can I tell if it's bats or squirrels?",
             "Squirrels are usually active during the day, with running and chewing sounds. Bats are usually active at dusk and at night, and you may see them leaving from a small gap near the roofline. Droppings and stains near entry points also give clues. An inspection can confirm it."),
            ("Can I just seal the hole myself?",
             "Sealing a hole while animals are still inside can trap them, and with bats it can trap young that can't fly. It's better to have the animals out first, which is why many operators use one-way doors before sealing."),
            ("Do I need a permitted operator?",
             "Nuisance wildlife control in Alabama is permitted by ADCNR through the Nuisance Wildlife Control Operator permit. Ask to see the permit before hiring."),
            ("Is Shoals Contractors the wildlife company?",
             "No. Shoals Contractors is an independent referral service. We pass your call or request to an independent nuisance wildlife operator, and the work, price, and agreement are between you and them."),
        ],
        "form_h": "Request a call back about wildlife removal",
        "consent": "I agree that Shoals Contractors may share my name, phone number, and request details with an independent nuisance wildlife operator, and that they may call me about my request.",
        "extra_label": "Animal, if known (optional)",
        "details_label": "Where you're seeing or hearing it (optional)",
        "other": [
            ("Mobile home set-up", "mobile-home-setup/"),
            ("Boat docks", "boat-docks/"),
            ("Septic", "septic/"),
            ("Water wells", "water-wells/"),
        ],
        "card_h": "Wildlife, Bat & Squirrel Removal",
        "card_p": "Animals in the attic, walls, or crawlspace, and sealing the spots they get in. Nuisance wildlife work in Alabama is done by operators permitted by the Alabama Department of Conservation and Natural Resources (Outdoor Alabama).",
        "card_link": "Wildlife removal",
    },
]


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def live_main_phone_markup() -> str:
    return (
        f'<a href="tel:{MAIN_PHONE["tel"]}">{esc(MAIN_PHONE["display"])}</a><br>'
        f'<span class="phone-disclaimer">{esc(PHONE_DISCLAIMER)}</span>'
    )


def live_trade_phone_markup(slug: str, call_label: str, *, compact: bool = False) -> str:
    info = TRADE_PHONES[slug]
    button = (
        f'<a class="btn btn-primary" href="tel:{info["tel"]}">'
        f"{esc(call_label)} {esc(info['display'])}</a>"
    )
    disclaimer = f'<span class="phone-disclaimer">{esc(PHONE_DISCLAIMER)}</span>'
    if compact:
        return f"{button}\n              {disclaimer}"
    return f"<p>Call:</p>\n          {button}\n          {disclaimer}"


FOUNDING_MEMBERS_BANNER_COPY = (
    "The first Founding Members to join start with a 14-day free proof test before billing "
    "starts, then receive an exclusive 1-year discounted rate "
    "(monthly or annual billing; pricing varies by trade and placement). "
    "Standard rates apply after Year 1."
)


def membership_embed(view: str) -> str:
    return f'<script src="{MEMBERSHIP_APP_URL}/embed.js" data-shoals-embed="{view}" async></script>'


def founding_members_banner() -> str:
    return (
        '      <aside class="founding-members-banner" role="note" aria-label="Founding Members">\n'
        "        <p><strong>Founding Members:</strong> "
        f"{esc(FOUNDING_MEMBERS_BANNER_COPY)}</p>\n"
        "      </aside>"
    )


def prefix(depth: int) -> str:
    return "./" if depth == 0 else "../"


def fonts() -> str:
    return """  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,560;9..144,650&family=Source+Sans+3:wght@400;600;700&display=swap" media="print" onload="this.media='all'">
  <noscript>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,560;9..144,650&family=Source+Sans+3:wght@400;600;700&display=swap">
  </noscript>"""


def area_served() -> str:
    return """[
          {"@type": "AdministrativeArea", "name": "Lauderdale County, AL"},
          {"@type": "AdministrativeArea", "name": "Colbert County, AL"},
          {"@type": "City", "name": "Florence, AL"},
          {"@type": "City", "name": "Muscle Shoals, AL"},
          {"@type": "City", "name": "Killen, AL"},
          {"@type": "City", "name": "Tuscumbia, AL"},
          {"@type": "City", "name": "Sheffield, AL"},
          {"@type": "City", "name": "Rogersville, AL"}
        ]"""


def faq_schema(faqs: list[tuple[str, str]]) -> str:
    items = []
    for q, a in faqs:
        items.append(
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
        )
    return json.dumps(items, ensure_ascii=False, indent=10)[1:-1]


def schema_block(url: str, service_name: str, faqs: list[tuple[str, str]], crumbs: list[tuple[str, str]]) -> str:
    crumb_items = []
    for i, (name, item) in enumerate(crumbs, 1):
        crumb_items.append({"@type": "ListItem", "position": i, "name": name, "item": item})
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": "https://shoalscontractors.com/#website",
                "name": "Shoals Contractors",
                "url": "https://shoalscontractors.com/",
                "description": "Independent local referral service for Lauderdale and Colbert counties, Alabama.",
                "inLanguage": "en-US",
            },
            {
                "@type": "Service",
                "@id": url + "#service",
                "name": service_name,
                "serviceType": "Independent contractor referral",
                "provider": {
                    "@type": "Organization",
                    "name": "Shoals Contractors",
                    "url": "https://shoalscontractors.com/",
                    "description": "Independent local referral service. Not a licensed contractor.",
                    "sameAs": [FACEBOOK_URL],
                },
                "areaServed": json.loads(area_served()),
                "description": "Shoals Contractors connects homeowners with independent local contractors and does not perform contracting work directly.",
            },
            {
                "@type": "FAQPage",
                "@id": url + "#faq",
                "mainEntity": json.loads("[" + faq_schema(faqs) + "]") if faqs else [],
            },
            {
                "@type": "BreadcrumbList",
                "@id": url + "#breadcrumb",
                "itemListElement": crumb_items,
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2)


TRADE_NAV = [
    ("mobile-home-setup", "Mobile home set-up"),
    ("boat-docks", "Boat docks"),
    ("septic", "Septic"),
    ("water-wells", "Water wells"),
    ("wildlife-removal", "Wildlife removal"),
]
TRADE_SLUGS = {slug for slug, _label in TRADE_NAV}
HOME_MATCH_DISCLAIMER = (
    "Using Shoals Contractors is free for homeowners. We are not the contractor, we don't set prices, "
    "and we don't guarantee a contractor's work or schedule. Before you hire anyone, ask to see their "
    "Alabama license, insurance, or permit for the work."
)
SERVICE_TOWNS = [
    ("florence", "Florence"),
    ("muscle-shoals", "Muscle Shoals"),
    ("sheffield", "Sheffield"),
    ("tuscumbia", "Tuscumbia"),
    ("killen", "Killen"),
    ("rogersville", "Rogersville"),
    ("lexington", "Lexington"),
    ("cherokee", "Cherokee"),
    ("leighton", "Leighton"),
    ("town-creek", "Town Creek"),
    ("waterloo", "Waterloo"),
    ("greenhill", "Greenhill"),
]


def how_href(depth: int, current: str) -> str:
    if current == "home":
        return "#how-it-works"
    return prefix(depth) + "#how-it-works"


def callback_nav_href(depth: int, current: str) -> str:
    if current in TRADE_SLUGS or current == "home":
        return "#callback"
    if depth == 0:
        return "./#callback"
    return "../#callback"


def hero_cta_row(call_tel: str, call_display: str, callback_href: str, callback_label: str = "Request Callback") -> str:
    return f"""        <div class="hero-cta-row">
          <a class="btn btn-primary" href="tel:{call_tel}">Call {esc(call_display)}</a>
          <a class="btn btn-secondary" href="{callback_href}">{esc(callback_label)}</a>
          <p class="phone-disclaimer">{esc(PHONE_DISCLAIMER)}</p>
        </div>"""


def sticky_bar(callback_href: str, tel: str, display: str) -> str:
    return f"""  <div class="sticky-bar" data-sticky-cta>
    <div class="sticky-bar-actions">
      <a class="btn btn-call" href="tel:{tel}">Call {esc(display)}</a>
      <a class="btn btn-secondary" href="{callback_href}">Request Callback</a>
    </div>
    <p class="phone-disclaimer">{esc(PHONE_DISCLAIMER)}</p>
  </div>
  <noscript>
    <style>@media (max-width:768px){{.sticky-bar{{opacity:1!important;pointer-events:auto!important;transform:none!important}}}}</style>
  </noscript>"""


def nav(depth: int, current: str) -> str:
    p = prefix(depth)
    trade_items = []
    for slug, label in TRADE_NAV:
        cur = ' aria-current="page"' if slug == current else ""
        trade_items.append(f'              <li><a href="{p}{slug}/"{cur}>{label}</a></li>')
    faq_cur = ' aria-current="page"' if current == "faq" else ""
    contractors_cur = ' aria-current="page"' if current == "for-contractors" else ""
    trades_current = ' data-current="true"' if current in TRADE_SLUGS else ""
    return f"""          <li class="nav-trades">
            <button class="nav-dropdown-toggle" type="button" id="trades-toggle" aria-expanded="false" aria-controls="trades-menu"{trades_current}>Trades</button>
            <ul class="nav-dropdown-menu" id="trades-menu">
{chr(10).join(trade_items)}
            </ul>
          </li>
          <li><a href="{how_href(depth, current)}">How It Works</a></li>
          <li><a href="{p}faq/"{faq_cur}>FAQ</a></li>
          <li><a href="{p}for-contractors/"{contractors_cur}>For Contractors</a></li>
          <li class="nav-cta-item"><a class="btn btn-primary nav-cta" href="{callback_nav_href(depth, current)}">Request Callback</a></li>"""


def header(depth: int, current: str, disclosure: str, logo_src: str | None = None) -> str:
    p = prefix(depth)
    src = f"{p}assets/shoals-bridge-seal.png" if logo_src is None else logo_src
    img = f'<img src="{src}" width="48" height="48" alt="">' if src else '<img width="48" height="48" alt="">'
    return f"""  <a class="skip-link" href="#main">Skip to content</a>
  <div class="compliance-bar">
    <div class="wrap">
      <p>Independent referral &amp; advertising website · Not a licensed contractor</p>
    </div>
  </div>
  <div class="disclosure">
    <div class="wrap">
      <p>{esc(disclosure)}</p>
    </div>
  </div>
  <header class="site-header">
    <div class="wrap header-row">
      <a class="brand" href="{p}">
        {img}
        <span class="brand-text">Shoals Contractors <small>Lauderdale &amp; Colbert counties</small></span>
      </a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
      <nav class="site-nav" id="site-nav" aria-label="Primary">
        <ul class="nav-list">
{nav(depth, current)}
        </ul>
      </nav>
    </div>
  </header>"""


def footer(
    depth: int,
    callback_href: str = "#callback",
    boot_scripts: bool = True,
    call_tel: str | None = None,
    call_display: str | None = None,
) -> str:
    p = prefix(depth)
    tel = call_tel or MAIN_PHONE["tel"]
    display = call_display or MAIN_PHONE["display"]
    return f"""  <footer class="site-footer">
    <div class="wrap footer-grid">
      <div>
        <p>{esc(HOME_DISCLOSURE)}</p>
        <p>{esc(FOOTER_NOT_CONTRACTOR)}</p>
        <p>{esc(FOOTER_LICENSES)}</p>
        <div class="footer-contact">
          <p>Phone: <span data-config="main-phone">{live_main_phone_markup()}</span></p>
          <p>Email: <span data-config="email-link">{MAILTO_LINK}</span></p>
          <p class="footer-social">{FACEBOOK_LINK}</p>
          <p>© <span data-config="year">2027</span> <span data-config="entity">Shoals Contractors</span>. Shoals Contractors is a referral and advertising service.</p>
        </div>
      </div>
      <div>
        <ul class="footer-nav">
          <li><a href="{p}mobile-home-setup/">Mobile home set-up</a></li>
          <li><a href="{p}boat-docks/">Boat docks</a></li>
          <li><a href="{p}septic/">Septic</a></li>
          <li><a href="{p}water-wells/">Water wells</a></li>
          <li><a href="{p}wildlife-removal/">Wildlife removal</a></li>
          <li><a href="{p}faq/">FAQ</a></li>
          <li><a href="{p}for-contractors/">For Contractors</a></li>
          <li><a href="{p}directory/">Member Directory</a></li>
          <li><a href="{p}privacy/">Privacy Policy</a></li>
          <li><a href="{p}terms/">Terms of Use</a></li>
        </ul>
      </div>
    </div>
  </footer>
{sticky_bar(callback_href, tel, display)}
{NOT_FOUND_BOOT_SCRIPT if not boot_scripts else f'  <script src="{p}config.js"></script>\n  <script src="{p}assets/js/site.js"></script>\n  <script src="{p}assets/js/analytics.js"></script>'}"""


def town_badges(depth: int) -> str:
    home = prefix(depth)
    chips = []
    for town in TOWNS:
        chips.append(f'          <li><a class="chip" href="{home}#{town["id"]}">{town["name"]}</a></li>')
    return "\n".join(chips)


def honeypot(fid: str) -> str:
    return f"""            <div class="hp" aria-hidden="true">
              <label for="{fid}-gotcha">Company website</label>
              <input id="{fid}-gotcha" name="_gotcha" type="text" tabindex="-1" autocomplete="off">
            </div>"""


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


def hidden_consent_fields() -> str:
    return f"""            <input type="hidden" name="consent_version" value="{CONSENT_VERSION}">
            <input type="hidden" name="page_url" value="">
            <input type="hidden" name="submitted_at" value="">"""


def hidden_attribution_fields() -> str:
    lines = [
        f'            <input type="hidden" name="{name}" value="">'
        for name in ATTRIBUTION_FIELDS
    ]
    return "\n".join(lines)


def consent_box(fid: str, depth: int) -> str:
    p = prefix(depth)
    return f"""            <div class="consent">
              <input id="{fid}-consent" name="consent" type="checkbox" required>
              <label for="{fid}-consent">{esc(CONSENT_TCPA)} I have read the <a href="{p}privacy/">Privacy Policy</a> and agree to the <a href="{p}terms/">Terms of Use</a>.</label>
            </div>"""


def social_meta(title: str, meta: str, canonical: str) -> str:
    return f"""  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(meta)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="Shoals Contractors">
  <meta property="og:image" content="https://shoalscontractors.com/assets/og-card.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Shoals Contractors — Independent local contractor referrals for Lauderdale and Colbert counties, Alabama">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(meta)}">
  <meta name="twitter:image" content="https://shoalscontractors.com/assets/og-card.png">"""


def noscript_phones(trade: str) -> str:
    if trade == "general":
        items = "\n".join(
            f'              <li><a href="tel:{info["tel"]}">{esc(info["label"])} {esc(info["display"])}</a></li>'
            for info in TRADE_PHONES.values()
        )
        return f"""            <noscript>
              <p>If the form does not send, call the line for the service you need:</p>
              <ul class="list-plain">
{items}
              </ul>
              <p>{esc(PHONE_DISCLAIMER)}</p>
            </noscript>"""
    info = TRADE_PHONES[trade]
    return f"""            <noscript>
              <p>If the form does not send, call <a href="tel:{info["tel"]}">{esc(info["display"])}</a>.</p>
              <p>{esc(PHONE_DISCLAIMER)}</p>
            </noscript>"""


def page_shell(
    depth: int,
    title: str,
    meta: str,
    canonical: str,
    schema: str,
    body_attrs: str,
    inner: str,
    *,
    indexable: bool = True,
) -> str:
    p = prefix(depth)
    head_start = f"""  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">"""
    if not indexable:
        head_start = f"""  <meta charset="utf-8">
{NOT_FOUND_BASE_SCRIPT}
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">"""
    canonical_tag = f'  <link rel="canonical" href="{canonical}">\n' if indexable else ""
    social = f"{social_meta(title, meta, canonical)}\n" if indexable else ""
    assets = (
        f"""  <link rel="icon" href="{p}assets/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png">
{fonts()}
  <link rel="stylesheet" href="{p}assets/css/site.css">"""
        if indexable
        else """  <noscript>
    <link rel="stylesheet" href="./assets/css/site.css">
  </noscript>"""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{head_start}
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(meta)}">
{canonical_tag}{social}{assets}
{goatcounter_block(goatcounter_path(canonical, not_found=not indexable), title)}
  <script type="application/ld+json">
{schema}
  </script>
</head>
<body {body_attrs}>
{inner}
</body>
</html>
"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


def home_faqs() -> list[tuple[str, str]]:
    return [
        ("Is using Shoals Contractors free for homeowners?",
         "Using Shoals Contractors is free for homeowners. We are not the contractor, we don't set prices, and we don't guarantee a contractor's work or schedule."),
        ("Where does Shoals Contractors cover?",
         "Shoals Contractors serves homeowners in Lauderdale County and Colbert County, Alabama, including Florence, Muscle Shoals, Sheffield, Tuscumbia, Killen, Rogersville, Lexington, Cherokee, Leighton, Town Creek, Waterloo, and Greenhill, plus rural areas outside the towns."),
        ("What happens after I call or send the form?",
         "Your request goes to an independent local contractor in that trade. The contractor talks with you directly. They look at the job, give you their own price, and you decide whether to hire them."),
    ]


def service_town_chips() -> str:
    chips = []
    for town_id, name in SERVICE_TOWNS:
        chips.append(f'          <li class="chip" id="{town_id}">{esc(name)}</li>')
    return "\n".join(chips)


def build_home() -> None:
    faqs = home_faqs()
    cards = []
    for svc in SERVICES:
        cards.append(f"""          <article class="card">
            <h3>{esc(svc["card_h"])}</h3>
            <p>{esc(svc["card_p"])}</p>
            <div class="phone-slot" data-phone-slot="{svc["slug"]}" data-phone-compact data-call-label="Call">
              {live_trade_phone_markup(svc["slug"], "Call", compact=True)}
            </div>
            <p><a class="card-link" href="./{svc["slug"]}/">{esc(svc["card_link"])}</a></p>
          </article>""")
    inner = f"""{header(0, "home", HOME_DISCLOSURE)}
  <main id="main" tabindex="-1">
    <section class="hero">
      <div class="wrap">
        <h1>{esc(HOME_H1)}</h1>
        <p class="lede">Need a mobile home set, dock, septic, well, or wildlife help? Calling or the form is free.</p>
        <p class="hero-trust">Free for homeowners · Independent local referral · Not a licensed contractor</p>
{hero_cta_row(MAIN_PHONE["tel"], MAIN_PHONE["display"], "#callback")}
      </div>
    </section>
    <section class="section" id="services">
      <div class="wrap">
        <h2>Choose a service</h2>
        <div class="card-grid five">
{chr(10).join(cards)}
        </div>
      </div>
    </section>
    <section id="how-it-works" class="section video-section">
      <div class="wrap video-split">
        <div class="video-card">
          <video class="overview-video" preload="none" playsinline controls width="720" height="1280" poster="assets/media/shoals-overview-poster.jpg" data-video-id="shoals-overview" aria-label="65-second Shoals Contractors overview video">
            <source src="assets/media/shoals-overview-720p.mp4" type="video/mp4">
          </video>
          <button type="button" class="video-play-btn" aria-label="Play 65-second Shoals Contractors overview video">
            <span class="video-play-icon" aria-hidden="true"></span>
            <span class="video-play-badge">Watch · 1:05</span>
          </button>
        </div>
        <div class="video-copy">
          <p class="kicker">65-SECOND OVERVIEW</p>
          <h2>How Shoals Contractors works</h2>
          <p>Watch the short overview, then pick a trade or request a callback. Each trade has its own phone line, so a septic call does not end up with a dock builder.</p>
          <ol class="video-steps">
            <li>Tell us what you need. Call the number for your service, or fill out the short form.</li>
            <li>Your request goes to an independent local contractor in that trade.</li>
            <li>The contractor talks with you directly, gives you their own price, and you decide whether to hire them.</li>
          </ol>
          <p class="match-disclaimer">{esc(HOME_MATCH_DISCLAIMER)}</p>
          <p class="video-cta"><a class="btn btn-primary" href="#callback">Request a call back</a></p>
        </div>
      </div>
      <noscript>
        <style>.video-play-btn{{display:none}}</style>
      </noscript>
    </section>
    <section class="section section-alt" id="service-area">
      <div class="wrap">
        <h2>Where we cover</h2>
        <p>Shoals Contractors serves homeowners in <strong>Lauderdale County</strong> and <strong>Colbert County</strong>, Alabama, including the towns below and rural areas outside town limits.</p>
        <ul class="town-list">
{service_town_chips()}
        </ul>
        <p class="area-note">Live elsewhere in Lauderdale or Colbert County? You are still in the service area. Call the number for the service you need, or request a callback.</p>
      </div>
    </section>
    <section class="section" id="callback">
      <div class="wrap split">
        <div>
          <h2>Request a call back</h2>
          <p>Tell us what you need and an independent local contractor for that service can contact you. It's free, and there's no obligation to hire anyone.</p>
          <p>More detail is on the <a href="./faq/">homeowner FAQ</a>. Independent local contractors can read <a href="./for-contractors/">For Contractors</a>.</p>
        </div>
        <form class="form-panel callback-form" data-trade="general" action="{FORMSPREE_ENDPOINT}" method="post" novalidate data-clarity-mask="true">
          <div class="form-grid">
{honeypot("home")}
            <div>
              <label for="home-service">What do you need help with?</label>
              <select id="home-service" name="service" required>
                <option value="">Select a service</option>
                <option value="mobile-home-setup">Mobile home set-up</option>
                <option value="boat-docks">Boat dock or boathouse</option>
                <option value="septic">Septic</option>
                <option value="water-wells">Water well</option>
                <option value="wildlife-removal">Wildlife removal</option>
                <option value="general">Not sure</option>
              </select>
            </div>
            <div>
              <label for="home-name">Your name</label>
              <input id="home-name" name="name" type="text" autocomplete="name" required>
            </div>
            <div>
              <label for="home-phone">Phone number</label>
              <input id="home-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required>
            </div>
            <div>
              <label for="home-location">Town or ZIP</label>
              <input id="home-location" name="location" type="text" list="home-towns" required>
              <datalist id="home-towns" data-town-list></datalist>
            </div>
            <fieldset>
              <legend>Is this urgent?</legend>
              <div class="radio-row">
                <label><input type="radio" name="urgency" value="Urgent" required> Urgent</label>
                <label><input type="radio" name="urgency" value="Routine" required> Routine</label>
              </div>
            </fieldset>
            <div>
              <label for="home-details">Anything the contractor should know? (optional)</label>
              <textarea id="home-details" name="details" maxlength="600"></textarea>
            </div>
{hidden_consent_fields()}
{hidden_attribution_fields()}
{consent_box("home", 0)}
            <button class="btn btn-primary" type="submit">Send my request</button>
            <p class="form-status" role="status" aria-live="polite"></p>
{noscript_phones("general")}
            <p class="note">Shoals Contractors is an independent referral service and does not perform contracting work.</p>
          </div>
        </form>
      </div>
    </section>
  </main>
{footer(0)}"""
    html = page_shell(
        0,
        HOME_TITLE,
        "Find independent local contractors for mobile home set-up, boat docks, septic, water wells, and wildlife removal in Lauderdale and Colbert counties, Alabama. Free referral service.",
        "https://shoalscontractors.com/",
        schema_block(
            "https://shoalscontractors.com/",
            "Local contractor referral and quote matching",
            faqs,
            [("Home", "https://shoalscontractors.com/")],
        ),
        'data-trade="general" data-home="./"',
        inner,
    )
    write(ROOT / "index.html", html)


def build_service(svc: dict) -> None:
    slug = svc["slug"]
    problems = "\n".join(f"          <li>{item}</li>" for item in svc["problems"])
    expect = "\n".join(f"          <li>{item}</li>" for item in svc["expect"])
    prices = "\n".join(f"              <tr><td>{esc(job)}</td><td>{esc(price)}</td></tr>" for job, price in svc["prices"])
    questions = "\n".join(f"          <li>{esc(q)}</li>" for q in svc["questions"])
    faqs = "\n".join(
        f"""        <details>
          <summary>{esc(q)}</summary>
          <p>{esc(a)}</p>
        </details>"""
        for q, a in svc["faqs"]
    )
    town_notes = "\n".join(
        f'          <li><a href="../#{town["id"]}">{town["name"]}</a>: {esc(town["notes"][slug])}</li>'
        for town in TOWNS
    )
    other = " · ".join(f'<a href="../{href}">{esc(label)}</a>' for label, href in svc["other"])
    other += ' · <a href="../">Home</a>'
    extra_section = ""
    if svc.get("extra_section_h"):
        extra_section = f"""        <h2>{esc(svc["extra_section_h"])}</h2>
        <p>{esc(svc["extra_section_p"])}</p>"""
    safety = ""
    if svc.get("safety_h"):
        safety = f"""        <h2>{esc(svc["safety_h"])}</h2>
        <p>{esc(svc["safety_p"])}</p>"""
    extra_field = ""
    if svc.get("extra_options"):
        opts = "\n".join(f'                <option value="{esc(o)}">{esc(o)}</option>' for o in svc["extra_options"])
        extra_field = f"""            <div>
              <label for="{slug}-extra">{esc(svc["extra_label"])}</label>
              <select id="{slug}-extra" name="extra">
                <option value="">Select</option>
{opts}
              </select>
            </div>"""
    elif svc.get("extra_label"):
        extra_field = f"""            <div>
              <label for="{slug}-extra">{esc(svc["extra_label"])}</label>
              <input id="{slug}-extra" name="extra" type="text">
            </div>"""
    job_type = ""
    if svc.get("job_type_label"):
        job_type = f"""            <div>
              <label for="{slug}-jobtype">{esc(svc["job_type_label"])}</label>
              <input id="{slug}-jobtype" name="job_type" type="text">
            </div>"""
    urgency = f"""            <fieldset>
              <legend>Urgent or routine</legend>
              <div class="radio-row">
                <label><input type="radio" name="urgency" value="Urgent" required> Urgent</label>
                <label><input type="radio" name="urgency" value="Routine" required> Routine</label>
              </div>
            </fieldset>"""
    intro = "\n".join(f"        <p>{esc(p)}</p>" for p in svc["intro"])
    inner = f"""{header(1, slug, svc["disclosure"])}
  <main id="main" tabindex="-1">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>{esc(svc["h1"])}</h1>
          <p class="hero-subline">{esc(REFERRAL_SUBLINE)}</p>
{hero_cta_row(TRADE_PHONES[slug]["tel"], TRADE_PHONES[slug]["display"], "#callback")}
        </div>
        <aside class="phone-slot" data-phone-slot="{slug}" data-call-label="{esc(svc["call_label"])}" aria-live="polite">
          {live_trade_phone_markup(slug, svc["call_label"])}
        </aside>
      </div>
    </section>
    <section class="section" id="callback">
      <div class="wrap split">
        <div>
          <h2>{esc(svc["form_h"])}</h2>
        </div>
        <form class="form-panel callback-form" data-trade="{slug}" action="{FORMSPREE_ENDPOINT}" method="post" novalidate data-clarity-mask="true">
          <div class="form-grid">
{honeypot(slug)}
            <input type="hidden" name="service" value="{slug}">
            <div>
              <label for="{slug}-name">Your name</label>
              <input id="{slug}-name" name="name" type="text" autocomplete="name" required>
            </div>
            <div>
              <label for="{slug}-phone">Phone number</label>
              <input id="{slug}-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required>
            </div>
            <div>
              <label for="{slug}-location">Town or ZIP</label>
              <input id="{slug}-location" name="location" type="text" list="{slug}-towns" required>
              <datalist id="{slug}-towns" data-town-list></datalist>
            </div>
{urgency}
{extra_field}
{job_type}
            <div>
              <label for="{slug}-details">{esc(svc["details_label"])}</label>
              <textarea id="{slug}-details" name="details" maxlength="600"></textarea>
            </div>
{hidden_consent_fields()}
{hidden_attribution_fields()}
{consent_box(slug, 1)}
            <button class="btn btn-primary" type="submit">Send my request</button>
            <p class="form-status" role="status" aria-live="polite"></p>
{noscript_phones(slug)}
          </div>
        </form>
      </div>
    </section>
    <section class="section section-alt">
      <div class="wrap">
        <h2>Towns we cover</h2>
        <ul class="town-list">
{town_badges(1)}
        </ul>
        <ul class="list-plain">
{town_notes}
        </ul>
      </div>
    </section>
    <section class="section">
      <div class="wrap">
{intro}
        <h2>{esc(svc["problems_h"])}</h2>
        <ul class="list-plain">
{problems}
        </ul>
        <h2>What to expect</h2>
        <p>{esc(svc["expect_intro"])}</p>
        <ul class="checklist">
{expect}
        </ul>
        <h2>{esc(svc["license_h"])}</h2>
        <p>{svc["license"]}</p>
{extra_section}
{safety}
        <h2>Published price ranges</h2>
        <p>{esc(svc["price_intro"])}</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Job</th><th>Published range</th></tr></thead>
            <tbody>
{prices}
            </tbody>
          </table>
        </div>
        <p class="source-note">{esc(svc["price_note"])}</p>
        <h2>Questions to ask before you hire</h2>
        <ol>
{questions}
        </ol>
      </div>
    </section>
    <section class="section section-alt faq" id="faq">
      <div class="wrap">
        <h2>FAQ</h2>
{faqs}
      </div>
    </section>
    <section class="section">
      <div class="wrap">
        <h2>Other services</h2>
        <p class="other-services">{other}</p>
      </div>
    </section>
  </main>
{footer(1, call_tel=TRADE_PHONES[slug]["tel"], call_display=TRADE_PHONES[slug]["display"])}"""
    html = page_shell(
        1,
        svc["title"],
        svc["meta"],
        f"https://shoalscontractors.com/{slug}/",
        schema_block(
            f"https://shoalscontractors.com/{slug}/",
            svc["card_h"] + " referral",
            svc["faqs"],
            [("Home", "https://shoalscontractors.com/"), (svc["card_h"], f"https://shoalscontractors.com/{slug}/")],
        ),
        f'data-trade="{slug}" data-home="../"',
        inner,
    )
    write(ROOT / slug / "index.html", html)


def build_privacy() -> None:
    faqs = [
        ("Who do you share form details with?",
         "Independent local contractors for the service you asked about, so they can contact you about your request."),
        ("Do you sell personal information?",
         SHARE_COPY),
    ]
    inner = f"""{header(1, "privacy", HOME_DISCLOSURE)}
  <main id="main" class="section legal" tabindex="-1">
    <div class="wrap">
      <h1>Privacy Policy</h1>
{hero_cta_row(MAIN_PHONE["tel"], MAIN_PHONE["display"], "../#callback")}
      <p><em>Last updated: <span data-config="privacy-updated">{PRIVACY_UPDATED_DATE}</span></em></p>
      <p>Shoals Contractors ("we," "us") is an independent local referral service operated by <span data-config="entity">Shoals Contractors</span>. This policy explains what information we collect when you call or use our website, how we use it, and who we share it with.</p>
      <h2>Information we collect</h2>
      <ul class="list-plain">
        <li><strong>Information you give us on a form:</strong> your name, phone number, town or ZIP, the service you need, whether it's urgent, anything you choose to write in the details box, and consent records such as the consent version, page URL, and submission time.</li>
        <li><strong>Information from phone calls:</strong> your phone number, the date and time of the call, how long it lasted, and which service number you called. <span data-recording-copy>Inbound calls to our automated receptionist/assistant may be recorded or transcribed to help handle the caller's referral request and route project details accurately.</span></li>
        <li><strong>Website information:</strong> {esc(ANALYTICS_COLLECT_COPY)}</li>
        <li><strong>Google Fonts:</strong> {esc(GOOGLE_FONTS_COPY)}</li>
        <li><strong>Contractor membership applications:</strong> If you apply for a paid contractor membership on this site, we collect your business name, contact name, phone number, email address, trade category, service area, licensing or insurance details you submit, selected plan tier, and any notes you include in your application.</li>
      </ul>
      <p>Please don't send sensitive information, such as payment details or Social Security numbers, through our forms. We don't ask for payment.</p>
      <h2>How we use it</h2>
      <ul class="list-plain">
        <li>To pass your request to an independent local contractor for the service you chose.</li>
        <li>To return your call or follow up about your request.</li>
        <li>To count and review calls and requests, so we know which services homeowners use.</li>
        <li>To keep a record of consent when you submit a form.</li>
        <li>To prevent spam and misuse of the site.</li>
        <li>To review contractor membership applications, send application confirmation and administrative emails via <a href="mailto:info@shoalscontractors.com">info@shoalscontractors.com</a>, verify trade eligibility, and manage active contractor memberships and billing.</li>
      </ul>
      <h2>Who we share it with</h2>
      <ul class="list-plain">
        <li><strong>Independent local contractors</strong> for the service you asked about, so they can contact you about your request.</li>
        <li><strong>Formspree, Inc.</strong> processes quote form submissions.</li>
        <li><strong>Twilio Inc.</strong> provides phone and call routing.</li>
        <li><strong>GitHub Pages / GitHub, Inc.</strong> hosts this website. GitHub Pages (GitHub, Inc.) receives standard hosting logs.</li>
        <li><strong>GoatCounter and optional analytics:</strong> {ANALYTICS_SHARE_HTML}</li>
        <li><strong>Google Fonts:</strong> {esc(GOOGLE_FONTS_COPY)}</li>
        <li><strong>Membership application, email, and payment infrastructure:</strong> Contractor membership applications are hosted and stored through <strong>Freebuff</strong>, and confirmation and administrative emails are delivered through <strong>Brevo</strong> via <a href="mailto:info@shoalscontractors.com">info@shoalscontractors.com</a>. If you become a paid member, payment processing is handled by our third-party payment processor (such as Stripe, Inc.); Shoals Contractors does not store raw payment card numbers.</li>
        <li><strong>When required by law,</strong> or to protect our rights or the safety of others.</li>
      </ul>
      <p>{esc(SHARE_COPY)}</p>
      <h2>Cookies, session storage, and optional analytics</h2>
      <p>GoatCounter is cookieless. We use browser session storage to remember first-touch campaign tags, the referring page, the landing page, and a session page-view count while you move between pages on this site. Optional tools such as Google Analytics 4, Microsoft Clarity, or advertising conversion pixels may use cookies or similar storage if we enable them. Form fields that contain personal contact information are masked from session replays.</p>
      <h2>Calls and recording</h2>
      <p data-recording-copy>Inbound calls to our automated receptionist/assistant may be recorded or transcribed to help handle the caller's referral request and route project details accurately.</p>
      <h2>How long we keep it</h2>
      <p>{esc(RETENTION_COPY)}</p>
      <h2>Your choices</h2>
      <p>{PRIVACY_CHOICES_COPY.format(email=f'<span data-config="email-link">{MAILTO_LINK}</span>')}</p>
      <h2>Children</h2>
      <p>This site is meant for adults looking for home services. We don't knowingly collect information from children under 13.</p>
      <h2>Changes</h2>
      <p>If we change this policy, we'll update the last updated date above.</p>
      <h2>Contact</h2>
      <p><span data-config="entity">Shoals Contractors</span><br>
      Lauderdale &amp; Colbert counties, Alabama<br>
      <span data-config="email-link">{MAILTO_LINK}</span><br>
      <span data-config="main-phone">{live_main_phone_markup()}</span></p>
      <div class="faq" id="faq">
        <h2>Privacy questions</h2>
        <details>
          <summary>Who do you share form details with?</summary>
          <p>Independent local contractors for the service you asked about, so they can contact you about your request.</p>
        </details>
        <details>
          <summary>Do you sell personal information?</summary>
          <p>{esc(SHARE_COPY)}</p>
        </details>
      </div>
    </div>
  </main>
{footer(1, "../#callback")}"""
    html = page_shell(
        1,
        "Privacy Policy | Shoals Contractors",
        "How Shoals Contractors collects, uses, and shares information from calls and quote requests.",
        "https://shoalscontractors.com/privacy/",
        schema_block(
            "https://shoalscontractors.com/privacy/",
            "Local contractor referral and quote matching",
            faqs,
            [("Home", "https://shoalscontractors.com/"), ("Privacy Policy", "https://shoalscontractors.com/privacy/")],
        ),
        'data-trade="general" data-home="../"',
        inner,
    )
    write(ROOT / "privacy" / "index.html", html)


def build_terms() -> None:
    faqs = [
        ("Is Shoals Contractors a party to my contractor agreement?",
         "We are not a party to any agreement between you and a contractor. The contractor is responsible for their own prices, scheduling, permits, work, and warranties."),
        ("Which law governs these terms?",
         "These Terms are governed by Alabama law. Any dispute will be brought in the state or federal courts located in Lauderdale County, Alabama, unless applicable law requires otherwise."),
    ]
    inner = f"""{header(1, "terms", HOME_DISCLOSURE)}
  <main id="main" class="section legal" tabindex="-1">
    <div class="wrap">
      <h1>Terms of Use</h1>
{hero_cta_row(MAIN_PHONE["tel"], MAIN_PHONE["display"], "../#callback")}
      <p><em>Effective date: <span data-config="effective">{EFFECTIVE_DATE}</span></em></p>
      <h2>Acceptance</h2>
      <p>By using this site or submitting a form, you agree to these Terms and our Privacy Policy.</p>
      <h2>What Shoals Contractors is</h2>
      <p>Shoals Contractors is an independent local referral service connecting homeowners in Lauderdale and Colbert counties with independent local contractors. We do not perform contracting work directly. Using this site is free for homeowners.</p>
      <h2>Referral only</h2>
      <p>When you call or submit a form, we pass your request to an independent contractor for that service. We are not a party to any agreement between you and a contractor. The contractor is responsible for their own prices, scheduling, permits, work, and warranties.</p>
      <h2>Independent contractors; no verification warranty</h2>
      <p>Contractors are independent businesses, not our employees, agents, or partners. We do not guarantee that any contractor is licensed, certified, permitted, bonded, or insured, or that any contractor's work will be satisfactory. You are responsible for verifying licenses and insurance before hiring.</p>
      <h2>No guarantee of work or results</h2>
      <p>We don't guarantee that a contractor will be available, will contact you within a certain time, or will take your job. We don't guarantee any contractor's work. You are responsible for deciding whether to hire a contractor, checking their license, certification, or permit, and agreeing on price and scope directly with them.</p>
      <h2>Price information</h2>
      <p>Any price ranges on this site come from published secondary sources and are for general information only. They are not quotes. Only the contractor can give you a price for your job.</p>
      <h2>Paid contractor memberships</h2>
      <p>Shoals Contractors (operated by Shea Peden, an individual doing business as Shoals Contractors) offers paid advertising and lead-routing memberships for independent local contractors ($499–$799 per month or $5,988–$9,588 per year per trade, depending on the selected trade and plan).</p>
      <p><strong>Application and approval.</strong> Submitting a contractor membership application on this site does not create a binding membership or guarantee slot availability. Membership begins only after Shoals Contractors confirms availability in writing, verifies your trade scope, receives your signed Contractor Agreement (including proof of any required Alabama trade license and general liability insurance), and confirms initial payment. We may decline any application at our discretion.</p>
      <p><strong>No guarantee of lead volume or revenue.</strong> Membership fees pay for directory placement and call/form routing availability for your selected trade and service area. Shoals Contractors does not guarantee a specific number of calls, callback requests, estimates, or booked jobs.</p>
      <p><strong>Exclusivity.</strong> While your membership is active and in good standing, Shoals Contractors will route paid homeowner calls and callback requests for your selected trade within Lauderdale and Colbert counties exclusively to your business. If you cancel your membership, exclusivity remains active through the end of your current paid billing period, after which Shoals Contractors may reassign the trade slot. Exclusivity ends immediately upon non-payment, suspension, termination for cause, or lapse of required licensing or insurance, at which point Shoals Contractors may reassign the trade slot. Membership grants no ownership interest in shoalscontractors.com, its website content, ad accounts, or any (256) tracking phone numbers, all of which remain the sole property of Shoals Contractors.</p>
      <p><strong>Renewal terms.</strong></p>
      <ul class="list-plain">
        <li><strong>Monthly memberships ($499–$799/mo):</strong> Renew automatically each month on your billing anniversary unless canceled at least <strong>5 business days</strong> before the next billing date.</li>
        <li><strong>Annual memberships ($5,988–$9,588/yr):</strong> Annual memberships do <strong>not</strong> auto-renew. We will send you a renewal notice and invoice at least <strong>30 days</strong> before your annual term expires; your membership renews only if you approve and pay the renewal invoice.</li>
        <li><strong>Price changes:</strong> We will give you at least <strong>30 days' advance email notice</strong> before any membership rate change takes effect on a future renewal cycle.</li>
      </ul>
      <p><strong>Cancellation policy.</strong> You may cancel at any time by emailing <a href="mailto:info@shoalscontractors.com">info@shoalscontractors.com</a> with the subject line <strong>"Cancel Membership"</strong> (or via your billing portal link, if provided) at least <strong>5 business days</strong> before your next monthly billing date. We will confirm your cancellation by email. Your listing, call/form routing, and trade exclusivity remain active through the end of your current paid billing period, after which routing and exclusivity stop and no further charges occur. We may suspend or terminate a membership immediately for non-payment, misrepresentation, lapsed required licensing/insurance, or unlawful telemarketing practices.</p>
      <p><strong>Refund policy.</strong></p>
      <ul class="list-plain">
        <li><strong>Pre-activation cooling-off period:</strong> If you cancel in writing within <strong>3 business days</strong> of initial payment and before call/form routing is activated for your business, you will receive a <strong>100% refund</strong>.</li>
        <li><strong>Monthly memberships:</strong> Once a monthly billing period begins and routing is active, monthly fees are non-refundable and partial months are not prorated.</li>
        <li><strong>Annual memberships:</strong> Once an annual term begins and routing is active, annual fees are non-refundable for the remainder of the term, <strong>except</strong> that if Shoals Contractors discontinues your trade category or terminates your membership without cause, we will issue a <strong>pro-rata refund</strong> for all unused full months within <strong>15 business days</strong>.</li>
        <li><strong>Billing disputes:</strong> Please contact <a href="mailto:info@shoalscontractors.com">info@shoalscontractors.com</a> within 15 days of any billing question so we can resolve it promptly before initiating a payment dispute.</li>
      </ul>
      <p><strong>Assignment to successor entity.</strong> Shoals Contractors may assign any contractor membership agreement, upon written notice and without requiring prior consent, to a limited liability company or other business entity formed and majority-owned or controlled by Shea Peden that assumes prospective obligations under these terms.</p>
      <h2>Consent to be contacted</h2>
      <p>By submitting a form and checking the consent box, you agree that Shoals Contractors and the independent local contractor(s) it refers your request to may contact you about your request at the phone number you provided, including by calls and text messages, which may be sent using automated technology or an artificial or prerecorded voice. Consent is not a condition of any purchase. Message and data rates may apply. You can revoke consent at any time by any reasonable means, including replying STOP to a text. You confirm that you have read the <a href="../privacy/">Privacy Policy</a> and agree to these Terms of Use.</p>
      <h2>Acceptable use</h2>
      <p>Please don't use the site or forms to send spam, false requests, or anything unlawful, or to interfere with how the site works.</p>
      <h2>Disclaimer of warranties</h2>
      <p class="legal-caps">THE SITE AND REFERRAL SERVICE ARE PROVIDED "AS IS" AND "AS AVAILABLE," WITHOUT WARRANTIES OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NON-INFRINGEMENT, TO THE EXTENT PERMITTED BY LAW.</p>
      <h2>Limitation of liability</h2>
      <p class="legal-caps">TO THE MAXIMUM EXTENT PERMITTED BY LAW, SHOALS CONTRACTORS AND ITS OWNER WILL NOT BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES, OR FOR ANY ACT, OMISSION, WORK, OR CONDUCT OF ANY INDEPENDENT CONTRACTOR. OUR TOTAL LIABILITY FOR ANY CLAIM RELATING TO THE SITE WILL NOT EXCEED ONE HUNDRED DOLLARS ($100).</p>
      <h2>Indemnification</h2>
      <p>You agree to indemnify and hold harmless Shoals Contractors and its owner from claims arising out of your misuse of the site or your dealings with any contractor, to the extent permitted by law.</p>
      <h2>Governing law and venue</h2>
      <p>These Terms are governed by Alabama law. Any dispute will be brought in the state or federal courts located in Lauderdale County, Alabama, unless applicable law requires otherwise.</p>
      <h2>Changes</h2>
      <p>If we change these terms, we'll update the effective date above.</p>
      <h2>Contact</h2>
      <p><span data-config="entity">Shoals Contractors</span><br>
      Lauderdale &amp; Colbert counties, Alabama<br>
      <span data-config="email-link">{MAILTO_LINK}</span><br>
      <span data-config="main-phone">{live_main_phone_markup()}</span></p>
      <div class="faq" id="faq">
        <h2>Terms questions</h2>
        <details>
          <summary>Is Shoals Contractors a party to my contractor agreement?</summary>
          <p>We are not a party to any agreement between you and a contractor. The contractor is responsible for their own prices, scheduling, permits, work, and warranties.</p>
        </details>
        <details>
          <summary>Which law governs these terms?</summary>
          <p>These Terms are governed by Alabama law. Any dispute will be brought in the state or federal courts located in Lauderdale County, Alabama, unless applicable law requires otherwise.</p>
        </details>
      </div>
    </div>
  </main>
{footer(1, "../#callback")}"""
    html = page_shell(
        1,
        "Terms of Use | Shoals Contractors",
        "Terms for using the Shoals Contractors independent local referral service.",
        "https://shoalscontractors.com/terms/",
        schema_block(
            "https://shoalscontractors.com/terms/",
            "Local contractor referral and quote matching",
            faqs,
            [("Home", "https://shoalscontractors.com/"), ("Terms of Use", "https://shoalscontractors.com/terms/")],
        ),
        'data-trade="general" data-home="../"',
        inner,
    )
    write(ROOT / "terms" / "index.html", html)


def build_404() -> None:
    faqs = [
        ("Where can I find the trade pages?",
         "Use the links on this page to open mobile home set-up, boat docks, septic, water wells, or wildlife removal."),
    ]
    cards = "\n".join(
        f"""        <article class="card">
          <h2>{esc(svc["card_h"])}</h2>
          <p><a href="./{svc["slug"]}/">{esc(svc["card_link"])}</a></p>
        </article>"""
        for svc in SERVICES
    )
    inner = f"""{header(0, "404", HOME_DISCLOSURE, logo_src="")}
  <main id="main" class="not-found" tabindex="-1">
    <div class="wrap">
      <h1>That page is not on this hub</h1>
      <p class="lede">The link may be outdated. Start from the home page or open one of the five trade sections below.</p>
      <p><a class="btn btn-primary" href="./">Back to home</a></p>
      <div class="card-grid five" style="margin-top:1.5rem">
{cards}
      </div>
      <div class="faq" id="faq" style="margin-top:2rem">
        <h2>FAQ</h2>
        <details>
          <summary>Where can I find the trade pages?</summary>
          <p>Use the links on this page to open mobile home set-up, boat docks, septic, water wells, or wildlife removal.</p>
        </details>
      </div>
    </div>
  </main>
{footer(0, "./#callback", boot_scripts=False)}"""
    html = page_shell(
        0,
        "Page not found | Shoals Contractors",
        "That page is not on Shoals Contractors. Return home or open one of the five local trade hubs.",
        "https://shoalscontractors.com/404.html",
        schema_block(
            "https://shoalscontractors.com/404.html",
            "Local contractor referral and quote matching",
            faqs,
            [("Home", "https://shoalscontractors.com/"), ("Page not found", "https://shoalscontractors.com/404.html")],
        ),
        'data-trade="general" data-home="./"',
        inner,
        indexable=False,
    )
    write(ROOT / "404.html", html)


def faq_items() -> list[tuple[str, str]]:
    phone_bits = "; ".join(
        f'{info["label"]} {info["display"]}' for info in TRADE_PHONES.values()
    )
    return [
        (
            "Is using Shoals Contractors free for homeowners?",
            "Using Shoals Contractors is free for homeowners. We are not the contractor, we don't set prices, and we don't guarantee a contractor's work or schedule.",
        ),
        (
            "How does free matching work?",
            "You pick a trade, call that trade's local (256) line, or send the callback form with your name, phone number, town or ZIP, and whether the job is urgent. Your request goes to an independent local contractor in that trade. The contractor talks with you directly, looks at the job, gives you their own price, and you decide whether to hire them.",
        ),
        (
            "How do the trade phone lines work?",
            "Each of the five trades has its own local (256) number: "
            + phone_bits
            + ". Calls to those numbers are routed to an independent local contractor or to the referral line. Shoals Contractors is a referral service, not the contractor. There is no separate site-wide main phone line.",
        ),
        (
            "What happens after I call or send the form?",
            "Your request goes to an independent local contractor in that trade. The contractor talks with you directly. They look at the job, give you their own price, and you decide whether to hire them. Any contract, payment, and warranty is between you and the contractor.",
        ),
        (
            "How do I verify an Alabama license, insurance, or permit?",
            "Before you hire anyone, ask to see their Alabama license, insurance, or permit for the work, and check it with the issuing agency. Manufactured home installers are certified by the Alabama Manufactured Housing Commission (AMHC). Septic work is done by Alabama Onsite Wastewater Board (AOWB) licensees. Water well drillers need an ADEM license. Nuisance wildlife operators need an ADCNR Nuisance Wildlife Control Operator permit. Dock and boathouse work on Wilson, Pickwick, and Wheeler lakes usually needs a TVA Section 26a permit. Shoals Contractors does not hold contractor licenses and does not display any contractor's license number.",
        ),
        (
            "Where does Shoals Contractors cover?",
            "Shoals Contractors serves homeowners in Lauderdale County and Colbert County, Alabama, including Florence, Muscle Shoals, Sheffield, Tuscumbia, Killen, Rogersville, Lexington, Cherokee, Leighton, Town Creek, Waterloo, and Greenhill, plus rural areas outside the towns.",
        ),
        (
            "Is Shoals Contractors the contractor?",
            "No. Shoals Contractors is an independent local referral and advertising service. We do not move, install, build, pump, drill, repair, or remove anything, and we do not employ the contractors we refer to. Contractors are independent businesses.",
        ),
        (
            "What information do you collect, and who sees it?",
            "If you send the callback form, we collect the details you enter so the request can be passed to an independent local contractor for that service. Those contractors may pay a flat advertising or referral fee. We do not sell your personal information for money to unrelated third parties. See the Privacy Policy for the full list of processors and your choices.",
        ),
        (
            "Do you guarantee a contractor's work, price, or schedule?",
            "No. We do not set prices, and we do not guarantee a contractor's work, availability, or schedule. Ask for the price and scope in writing, and decide with the contractor directly.",
        ),
    ]


def contractor_faqs() -> list[tuple[str, str]]:
    return [
        (
            "Does Shoals Contractors employ the contractors it refers to?",
            "No. Contractors are independent businesses. Shoals Contractors is a referral and advertising service and does not perform contracting work.",
        ),
        (
            "How do homeowner inquiries reach independent contractors?",
            "Homeowners call the local (256) line for one of the five trades, or they send the callback form. Those calls and requests are passed to independent local contractors for that trade in Lauderdale and Colbert counties.",
        ),
        (
            "What license, insurance, or permit should a contractor expect homeowners to ask about?",
            "Homeowners are told to ask for the Alabama license, insurance, or permit that applies to the work, such as AMHC certification, an AOWB license, an ADEM water well driller license, an ADCNR nuisance wildlife permit, or a TVA Section 26a permit for covered dock work. Shoals Contractors does not display contractor license numbers.",
        ),
        (
            "How can a contractor get in touch?",
            "Email info@shoalscontractors.com or use the callback form on this site. Include the trade you work in and the Lauderdale or Colbert County areas you serve.",
        ),
    ]


def faq_details(faqs: list[tuple[str, str]]) -> str:
    return "\n".join(
        f"""        <details>
          <summary>{esc(q)}</summary>
          <p>{esc(a)}</p>
        </details>"""
        for q, a in faqs
    )


def build_faq() -> None:
    faqs = faq_items()
    phone_list = "\n".join(
        f'          <li><a href="../{slug}/">{esc(info["label"])}</a>: {esc(info["display"])}</li>'
        for slug, info in TRADE_PHONES.items()
    )
    inner = f"""{header(1, "faq", HOME_DISCLOSURE)}
  <main id="main" class="section" tabindex="-1">
    <div class="wrap">
      <h1>Homeowner FAQ</h1>
      <p class="lede">Straight answers about free matching, the five trade phone lines, licenses and permits, the Lauderdale and Colbert County service area, and how this independent referral site handles your information.</p>
{hero_cta_row(MAIN_PHONE["tel"], MAIN_PHONE["display"], "../#callback")}
      <div class="faq" id="faq">
        <h2>Questions homeowners ask</h2>
{faq_details(faqs)}
      </div>
      <h2>Trade phone lines</h2>
      <p>Each trade has its own local (256) number. Calls are routed to an independent local contractor or to the referral line.</p>
      <ul class="list-plain">
{phone_list}
      </ul>
      <p>{esc(PHONE_DISCLAIMER)}</p>
      <h2>Before you hire</h2>
      <p>{esc(HOME_MATCH_DISCLAIMER)}</p>
      <p>Read the trade page for the license or permit notes that apply to that work, then request a callback if you want an independent local contractor to contact you.</p>
{hero_cta_row(MAIN_PHONE["tel"], MAIN_PHONE["display"], "../#callback")}
    </div>
  </main>
{footer(1, "../#callback")}"""
    html = page_shell(
        1,
        "Homeowner FAQ | Shoals Contractors",
        "Honest answers about free contractor matching, trade phone lines, Alabama licenses and permits, and the Lauderdale and Colbert County service area.",
        "https://shoalscontractors.com/faq/",
        schema_block(
            "https://shoalscontractors.com/faq/",
            "Local contractor referral and quote matching",
            faqs,
            [("Home", "https://shoalscontractors.com/"), ("FAQ", "https://shoalscontractors.com/faq/")],
        ),
        'data-trade="general" data-home="../"',
        inner,
    )
    write(ROOT / "faq" / "index.html", html)


def build_contractors() -> None:
    faqs = contractor_faqs()
    trade_list = "\n".join(
        f'          <li><a href="../{svc["slug"]}/">{esc(svc["nav"])}</a> — {esc(TRADE_PHONES[svc["slug"]]["display"])}</li>'
        for svc in SERVICES
    )
    inner = f"""{header(1, "for-contractors", HOME_DISCLOSURE)}
  <main id="main" class="section" tabindex="-1">
    <div class="wrap">
      <h1>For independent local contractors</h1>
      <p class="lede">Shoals Contractors routes Lauderdale and Colbert County homeowner inquiries for five specialty trades to independent local contractors. This page explains how that works and how to get in touch.</p>
{hero_cta_row(MAIN_PHONE["tel"], MAIN_PHONE["display"], "#callback")}
      <p><a href="#membership">Apply for contractor membership online</a> — no payment today for signing up.</p>
      <h2>How homeowner inquiries are routed</h2>
      <p>Homeowners pick a trade, call that trade's local (256) line, or send the callback form. Calls and form requests are passed to independent local contractors for that trade. The contractor talks with the homeowner directly, sets their own price, and decides whether to take the job. Shoals Contractors does not perform the work and does not employ the contractors it refers to.</p>
      <h2>Trades on this site</h2>
      <ul class="list-plain">
{trade_list}
      </ul>
      <p>{esc(PHONE_DISCLAIMER)}</p>
      <h2>License, insurance, and permit expectations</h2>
      <p>Homeowners are told to ask for the Alabama license, insurance, or permit that applies before they hire anyone. Depending on the trade, that can include AMHC certification for manufactured home installation, an AOWB license for septic work, an ADEM water well driller license, an ADCNR nuisance wildlife permit, or a TVA Section 26a permit for covered dock work. Shoals Contractors does not hold contractor licenses and does not display any contractor's license number. Contractors remain responsible for their own licensing, insurance, permits, prices, schedule, and workmanship.</p>
      <h2 id="membership">Contractor membership</h2>
{founding_members_banner()}
      <p>Apply online to join Shoals Contractors as a member contractor. Choose each trade you want as a separate membership, the towns you serve, and the license or permit you hold for each trade. We check every license before a listing goes live. There is no payment today for signing up.</p>
      <p>Homeowners can browse current members in the <a href="../directory/">member directory</a>. Fees are set by trade and listed in the application.</p>
      <div class="site-embed">
        {membership_embed("join")}
      </div>
      <noscript>
        <p>The membership application needs JavaScript to load. <a href="{MEMBERSHIP_APP_URL}/#/join">Open the membership application</a>.</p>
      </noscript>
      <h2>Get in touch</h2>
      <p>Email <span data-config="email-link">{MAILTO_LINK}</span> or use the callback form. Say which trade you work in and which Lauderdale or Colbert County areas you serve.</p>
{hero_cta_row(MAIN_PHONE["tel"], MAIN_PHONE["display"], "#callback")}
    </div>
    <section class="section" id="callback">
      <div class="wrap split">
        <div>
          <h2>Request a call back</h2>
          <p>Send a short note and we can follow up. Homeowners can also use this form to ask for an independent local contractor in one of the five trades.</p>
        </div>
        <form class="form-panel callback-form" data-trade="general" action="{FORMSPREE_ENDPOINT}" method="post" novalidate data-clarity-mask="true">
          <div class="form-grid">
{honeypot("contractors")}
            <div>
              <label for="contractors-service">What is this about?</label>
              <select id="contractors-service" name="service" required>
                <option value="">Select a service</option>
                <option value="mobile-home-setup">Mobile home set-up</option>
                <option value="boat-docks">Boat dock or boathouse</option>
                <option value="septic">Septic</option>
                <option value="water-wells">Water well</option>
                <option value="wildlife-removal">Wildlife removal</option>
                <option value="general">Contractor inquiry / not sure</option>
              </select>
            </div>
            <div>
              <label for="contractors-name">Your name</label>
              <input id="contractors-name" name="name" type="text" autocomplete="name" required>
            </div>
            <div>
              <label for="contractors-phone">Phone number</label>
              <input id="contractors-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required>
            </div>
            <div>
              <label for="contractors-location">Town or ZIP</label>
              <input id="contractors-location" name="location" type="text" list="contractors-towns" required>
              <datalist id="contractors-towns" data-town-list></datalist>
            </div>
            <fieldset>
              <legend>Is this urgent?</legend>
              <div class="radio-row">
                <label><input type="radio" name="urgency" value="Urgent" required> Urgent</label>
                <label><input type="radio" name="urgency" value="Routine" required> Routine</label>
              </div>
            </fieldset>
            <div>
              <label for="contractors-details">Anything we should know? (optional)</label>
              <textarea id="contractors-details" name="details" maxlength="600"></textarea>
            </div>
{hidden_consent_fields()}
{hidden_attribution_fields()}
{consent_box("contractors", 1)}
            <button class="btn btn-primary" type="submit">Send my request</button>
            <p class="form-status" role="status" aria-live="polite"></p>
{noscript_phones("general")}
            <p class="note">Shoals Contractors is an independent referral service and does not perform contracting work.</p>
          </div>
        </form>
      </div>
    </section>
    <section class="section section-alt faq" id="faq">
      <div class="wrap">
        <h2>Contractor questions</h2>
{faq_details(faqs)}
      </div>
    </section>
  </main>
{footer(1, "#callback")}"""
    html = page_shell(
        1,
        "For Contractors | Shoals Contractors",
        "How Shoals Contractors routes Lauderdale and Colbert County homeowner inquiries to independent local contractors in five specialty trades.",
        "https://shoalscontractors.com/for-contractors/",
        schema_block(
            "https://shoalscontractors.com/for-contractors/",
            "Local contractor referral and quote matching",
            faqs,
            [("Home", "https://shoalscontractors.com/"), ("For Contractors", "https://shoalscontractors.com/for-contractors/")],
        ),
        'data-trade="general" data-home="../"',
        inner,
    )
    write(ROOT / "for-contractors" / "index.html", html)


def build_directory() -> None:
    inner = f"""{header(1, "directory", HOME_DISCLOSURE)}
  <main id="main" class="section directory-page" tabindex="-1">
    <div class="wrap">
      <h1>Member directory</h1>
      <p class="lede">Shoals Contractors is onboarding founding independent local contractors across Lauderdale and Colbert counties. Approved founding members will be listed here once verified.</p>
{hero_cta_row(MAIN_PHONE["tel"], MAIN_PHONE["display"], "../#callback")}
      <article class="card directory-soon-card" id="listings">
        <p class="kicker">Lauderdale &amp; Colbert counties</p>
        <h2>Founding Member Directory Opening Soon</h2>
        <p>Shoals Contractors is onboarding founding independent local contractors across Lauderdale and Colbert counties for Mobile Home Set-Up, Boat Docks, Septic, Water Wells, and Wildlife Removal. Approved founding members will be listed here once verified. There are no public member listings on this page yet.</p>
        <div class="directory-soon-actions">
          <a class="btn btn-primary directory-apply-cta" href="../for-contractors/#membership">Apply to Claim Your Position as a Contractor</a>
        </div>
        <div class="directory-homeowner">
          <p>Need a contractor right now? Call the referral line or request a callback.</p>
          <div class="hero-cta-row">
            <a class="btn btn-primary" href="tel:{MAIN_PHONE["tel"]}">Call {esc(MAIN_PHONE["display"])}</a>
            <a class="btn btn-secondary" href="../#callback">Request Callback</a>
            <p class="phone-disclaimer">{esc(PHONE_DISCLAIMER)}</p>
          </div>
        </div>
      </article>
      <!--
        The member directory embed is paused until the first real founding member is approved.
        Re-enable it here by restoring:
        <div class="site-embed">
          <script src="{MEMBERSHIP_APP_URL}/embed.js" data-shoals-embed="directory" async></script>
        </div>
        and the noscript fallback that opens {MEMBERSHIP_APP_URL}/#/directory.
        Keep the /for-contractors/ join embed (data-shoals-embed="join") unchanged.
      -->
    </div>
  </main>
{footer(1, "../#callback")}"""
    html = page_shell(
        1,
        "Member Directory | Shoals Contractors",
        "The Shoals Contractors founding member directory for Lauderdale and Colbert counties is opening soon. Approved independent local contractors will be listed here once verified. This is an independent referral service, not a licensed contractor.",
        "https://shoalscontractors.com/directory/",
        schema_block(
            "https://shoalscontractors.com/directory/",
            "Local contractor referral and quote matching",
            [],
            [("Home", "https://shoalscontractors.com/"), ("Member Directory", "https://shoalscontractors.com/directory/")],
        ),
        'data-trade="general" data-home="../" data-page="directory"',
        inner,
    )
    write(ROOT / "directory" / "index.html", html)


def main() -> None:
    build_home()
    for svc in SERVICES:
        build_service(svc)
    build_faq()
    build_contractors()
    build_directory()
    build_privacy()
    build_terms()
    build_404()


if __name__ == "__main__":
    main()
