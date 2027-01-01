/* Shoals Contractors — plug-and-play site config.
   Keep this file in sync with site-config.json.
   Fill phone, email, entity, mailing address (P.O. box only), providers, and dates here
   when they exist. Empty values render honest fallbacks, never fake numbers or raw placeholders. */
(function (root) {
  var config = {
    siteName: "Shoals Contractors",
    canonicalOrigin: "https://shoalscontractors.com",
    copyrightYear: "2026",
    effectiveDate: "December 31, 2026",
    privacyUpdatedDate: "December 31, 2026",
    contactEmail: "info@shoalscontractors.com",
    facebookUrl: "https://www.facebook.com/profile.php?id=61598329942633",
    businessEntityName: "Shoals Contractors",
    mailingAddress: "",
    mainPhone: "+12568040061",
    mainPhoneDisplay: "(256) 804-0061",
    mainPhoneActive: true,
    formProvider: "Formspree, Inc.",
    callTrackingProvider: "Twilio Inc.",
    analyticsProvider: "GoatCounter",
    analytics: {
      provider: "GoatCounter",
      siteCode: "shoalscontractors",
      endpoint: "https://shoalscontractors.goatcounter.com/count",
      ga4MeasurementId: "G-RR1FZL7L38",
      clarityProjectId: "zzuglaebj2",
      metaPixelId: ""
    },
    retentionPeriod: "We keep homeowner form requests and call records for up to 24 months, and consent records for 4 years, then delete them. We keep unapproved contractor membership applications for up to 24 months, and we keep active member, billing, and contract records for the duration of the membership plus up to 7 years as needed for tax, accounting, and legal compliance.",
    callRecordingEnabled: true,
    phoneDisclaimer: "Calls to this number are routed to an independent local contractor or to our referral line. Shoals Contractors is a referral service, not the contractor.",
    consentVersion: "2026-12-22-v2",
    inactivePhoneMessage: "Call (256) 804-0061 — or request a free callback below",
    inactiveEmailMessage: "Email Shoals Contractors",
    inactiveMailMessage: "",
    inactiveEntityMessage: "Shoals Contractors",
    inactiveEffectiveDateMessage: "December 31, 2026",
    inactiveProviderMessage: "the provider that runs this part of the service, once connected",
    inactiveRetentionMessage: "only as long as needed for the purposes in this policy",
    towns: [
      "Florence",
      "Muscle Shoals",
      "Killen",
      "Tuscumbia",
      "Sheffield",
      "Rogersville",
      "Other Lauderdale/Colbert"
    ],
    general: {
      tradeTag: "general",
      subjectPrefix: "[Shoals Contractors] General callback",
      formEndpoint: "https://formspree.io/f/mpprodnv"
    },
    services: {
      "mobile-home-setup": {
        name: "Mobile Home Moving, Set-Up & Leveling",
        shortName: "Mobile home set-up",
        path: "mobile-home-setup/",
        phone: "+12565889975",
        phoneDisplay: "(256) 588-9975",
        phoneActive: true,
        formEndpoint: "https://formspree.io/f/mpprodnv",
        tradeTag: "mobile-home-setup",
        subjectPrefix: "[Shoals Contractors] Mobile home set-up callback"
      },
      "boat-docks": {
        name: "Boat Docks, Boathouses & Lifts",
        shortName: "Boat docks",
        path: "boat-docks/",
        phone: "+12566078224",
        phoneDisplay: "(256) 607-8224",
        phoneActive: true,
        formEndpoint: "https://formspree.io/f/mpprodnv",
        tradeTag: "boat-docks",
        subjectPrefix: "[Shoals Contractors] Boat dock callback"
      },
      "septic": {
        name: "Septic Pumping, Cleaning & Service",
        shortName: "Septic",
        path: "septic/",
        phone: "+12563149525",
        phoneDisplay: "(256) 314-9525",
        phoneActive: true,
        formEndpoint: "https://formspree.io/f/mpprodnv",
        tradeTag: "septic",
        subjectPrefix: "[Shoals Contractors] Septic callback"
      },
      "water-wells": {
        name: "Water Well Drilling & Pump Repair",
        shortName: "Water wells",
        path: "water-wells/",
        phone: "+12568183536",
        phoneDisplay: "(256) 818-3536",
        phoneActive: true,
        formEndpoint: "https://formspree.io/f/mpprodnv",
        tradeTag: "water-wells",
        subjectPrefix: "[Shoals Contractors] Water well callback"
      },
      "wildlife-removal": {
        name: "Wildlife, Bat & Squirrel Removal",
        shortName: "Wildlife removal",
        path: "wildlife-removal/",
        phone: "+12568714073",
        phoneDisplay: "(256) 871-4073",
        phoneActive: true,
        formEndpoint: "https://formspree.io/f/mpprodnv",
        tradeTag: "wildlife-removal",
        subjectPrefix: "[Shoals Contractors] Wildlife removal callback"
      }
    }
  };

  root.SHOALS_CONFIG = config;

  function scriptBase() {
    var scripts = document.getElementsByTagName("script");
    for (var i = 0; i < scripts.length; i++) {
      var src = scripts[i].getAttribute("src") || "";
      if (src.indexOf("config.js") !== -1) {
        return src.replace(/config\.js.*$/, "");
      }
    }
    return "./";
  }

  root.SHOALS_CONFIG_BASE = scriptBase();

  root.SHOALS_CONFIG_READY = fetch(root.SHOALS_CONFIG_BASE + "site-config.json", { cache: "no-store" })
    .then(function (res) {
      if (!res.ok) throw new Error("config json unavailable");
      return res.json();
    })
    .then(function (json) {
      root.SHOALS_CONFIG = json;
      return json;
    })
    .catch(function () {
      return config;
    });
})(window);
