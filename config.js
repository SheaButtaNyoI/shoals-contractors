/* Shoals Contractors — plug-and-play site config.
   Keep this file in sync with site-config.json.
   Fill phone, email, entity, mailing address (P.O. box only), providers, and dates here
   when they exist. Empty values render honest fallbacks, never fake numbers or raw placeholders. */
(function (root) {
  var config = {
    siteName: "Shoals Contractors",
    canonicalOrigin: "https://shoalscontractors.com",
    copyrightYear: "2026",
    effectiveDate: "",
    contactEmail: "",
    businessEntityName: "",
    mailingAddress: "",
    mainPhone: "",
    mainPhoneDisplay: "",
    mainPhoneActive: false,
    formProvider: "",
    callTrackingProvider: "",
    analyticsProvider: "",
    retentionPeriod: "",
    callRecordingEnabled: false,
    inactivePhoneMessage: "Local (256) call line activating soon — request a free callback below",
    inactiveEmailMessage: "Contact email coming soon",
    inactiveMailMessage: "Business mailing address coming soon",
    inactiveEntityMessage: "Shoals Contractors",
    inactiveEffectiveDateMessage: "Effective date to be posted before launch",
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
      formEndpoint: ""
    },
    services: {
      "mobile-home-setup": {
        name: "Mobile Home Moving, Set-Up & Leveling",
        shortName: "Mobile home set-up",
        path: "mobile-home-setup/",
        phone: "",
        phoneDisplay: "",
        phoneActive: false,
        formEndpoint: "",
        tradeTag: "mobile-home-setup",
        subjectPrefix: "[Shoals Contractors] Mobile home set-up callback"
      },
      "boat-docks": {
        name: "Boat Docks, Boathouses & Lifts",
        shortName: "Boat docks",
        path: "boat-docks/",
        phone: "",
        phoneDisplay: "",
        phoneActive: false,
        formEndpoint: "",
        tradeTag: "boat-docks",
        subjectPrefix: "[Shoals Contractors] Boat dock callback"
      },
      "septic": {
        name: "Septic Pumping, Cleaning & Service",
        shortName: "Septic",
        path: "septic/",
        phone: "",
        phoneDisplay: "",
        phoneActive: false,
        formEndpoint: "",
        tradeTag: "septic",
        subjectPrefix: "[Shoals Contractors] Septic callback"
      },
      "water-wells": {
        name: "Water Well Drilling & Pump Repair",
        shortName: "Water wells",
        path: "water-wells/",
        phone: "",
        phoneDisplay: "",
        phoneActive: false,
        formEndpoint: "",
        tradeTag: "water-wells",
        subjectPrefix: "[Shoals Contractors] Water well callback"
      },
      "wildlife-removal": {
        name: "Wildlife, Bat & Squirrel Removal",
        shortName: "Wildlife removal",
        path: "wildlife-removal/",
        phone: "",
        phoneDisplay: "",
        phoneActive: false,
        formEndpoint: "",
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
