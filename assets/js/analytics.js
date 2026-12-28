/* Shoals Contractors — full-funnel analytics.
   GoatCounter stays active. GA4, Microsoft Clarity, and Meta Pixel load only when
   dedicated Shoals IDs are present in config. Event payloads never include names,
   phone numbers, emails, street addresses, or free-text message bodies. */
(function () {
  var SERVICES = [
    "mobile-home-setup",
    "boat-docks",
    "septic",
    "water-wells",
    "wildlife-removal"
  ];
  var TEL_SERVICE = {
    "12565889975": "mobile-home-setup",
    "12566078224": "boat-docks",
    "12563149525": "septic",
    "12568183536": "water-wells",
    "12568714073": "wildlife-removal"
  };
  var TOWNS = [
    "florence",
    "muscle-shoals",
    "killen",
    "tuscumbia",
    "sheffield",
    "rogersville"
  ];
  var ATTR_KEYS = [
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid"
  ];
  var FORM_ATTR_FIELDS = ATTR_KEYS.concat([
    "initial_referrer",
    "landing_page",
    "current_page",
    "device_type",
    "viewport",
    "session_pageviews",
    "time_on_page_sec"
  ]);
  var STORAGE_KEY = "shoals_attr";
  var LANDING_FLAG = "shoals_attr_landing";
  var PII_FIELD_NAMES = {
    name: true,
    phone: true,
    email: true,
    details: true,
    location: true,
    extra: true,
    job_type: true
  };
  var pending = [];
  var flushTimer = 0;
  var pageStartedAt = Date.now();
  var scrollSeen = {};
  var formStarted = {};
  var fieldTouched = {};
  var videoPlaySeen = {};
  var videoCompleteSeen = {};
  var providersRequested = false;
  var clarityTagsApplied = false;

  function slug(value) {
    return String(value || "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, 80) || "unknown";
  }

  function pageKey() {
    var path = String(location.pathname || "/").replace(/\/+$/, "") || "/";
    if (/\/404\.html$/i.test(path) || /page not found/i.test(document.title || "")) return "404";
    var trade = document.body && document.body.getAttribute("data-trade");
    if (trade && trade !== "general") return slug(trade);
    if (/\/privacy$/i.test(path) || /\/privacy\//i.test(location.pathname || "")) return "privacy";
    if (/\/terms$/i.test(path) || /\/terms\//i.test(location.pathname || "")) return "terms";
    if (/\/mobile-home-setup(\/|$)/i.test(path)) return "mobile-home-setup";
    if (/\/boat-docks(\/|$)/i.test(path)) return "boat-docks";
    if (/\/septic(\/|$)/i.test(path)) return "septic";
    if (/\/water-wells(\/|$)/i.test(path)) return "water-wells";
    if (/\/wildlife-removal(\/|$)/i.test(path)) return "wildlife-removal";
    return "home";
  }

  function digits(value) {
    return String(value || "").replace(/\D/g, "");
  }

  function serviceFromTel(href) {
    var d = digits(href);
    if (d.length === 10) d = "1" + d;
    return TEL_SERVICE[d] || "";
  }

  function serviceFromHref(href) {
    var value = String(href || "");
    for (var i = 0; i < SERVICES.length; i++) {
      if (value.indexOf(SERVICES[i]) !== -1) return SERVICES[i];
    }
    return "";
  }

  function townFromHref(href) {
    var value = String(href || "");
    var hash = value.split("#")[1] || "";
    hash = hash.replace(/\/+$/, "");
    for (var i = 0; i < TOWNS.length; i++) {
      if (hash === TOWNS[i]) return TOWNS[i];
    }
    return "";
  }

  function placementFor(el) {
    if (!el || !el.closest) return "page";
    if (el.closest("[data-sticky-cta], .sticky-bar")) return "sticky";
    if (el.closest(".hero .phone-slot, .hero [data-phone-slot]")) return "hero-phone";
    if (el.closest(".card .phone-slot, .card [data-phone-slot], article.card")) return "card";
    if (el.closest(".hero-actions, .hero")) return "hero";
    if (el.closest("[data-config='main-phone'], .footer-contact, .site-footer")) return "footer";
    if (el.closest("main.legal, .legal")) return "contact";
    if (el.closest("noscript, form.callback-form")) return "form-fallback";
    if (el.closest(".site-header, .site-nav")) return "header";
    if (el.closest("[data-phone-slot]")) return "service-section";
    return "page";
  }

  function navPlacement(el) {
    if (!el || !el.closest) return "page";
    if (el.closest(".site-nav, .site-header")) return "header";
    if (el.closest(".footer-nav, .site-footer")) return "footer";
    if (el.closest(".other-services")) return "other-services";
    if (el.closest(".card-grid, article.card")) return "card";
    if (el.closest(".town-block, .town-list, .list-plain")) return "town";
    if (el.closest(".consent")) return "consent";
    if (el.classList && el.classList.contains("brand")) return "brand";
    return "page";
  }

  function filled(value) {
    return String(value || "").trim().length > 0;
  }

  function deviceType() {
    var width = window.innerWidth || document.documentElement.clientWidth || 0;
    if (width > 0 && width < 768) return "mobile";
    if (width >= 768 && width < 1024) return "tablet";
    return "desktop";
  }

  function viewportSize() {
    var width = window.innerWidth || document.documentElement.clientWidth || 0;
    var height = window.innerHeight || document.documentElement.clientHeight || 0;
    return String(width) + "x" + String(height);
  }

  function timeOnPageSec() {
    return String(Math.max(0, Math.round((Date.now() - pageStartedAt) / 1000)));
  }

  function currentPage() {
    return String(location.pathname || "/") + String(location.search || "");
  }

  function referrerHost(referrer) {
    var value = String(referrer || "");
    if (!value || value === "direct") return "direct";
    try {
      return new URL(value).host || "direct";
    } catch (err) {
      return "direct";
    }
  }

  function readStore() {
    try {
      var raw = sessionStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (err) {
      return null;
    }
  }

  function writeStore(data) {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    } catch (err) {}
  }

  function urlAttribution() {
    var params = new URLSearchParams(location.search || "");
    var found = {};
    var hasNew = false;
    for (var i = 0; i < ATTR_KEYS.length; i++) {
      var key = ATTR_KEYS[i];
      var value = String(params.get(key) || "").trim();
      found[key] = value;
      if (value) hasNew = true;
    }
    found.hasNew = hasNew;
    return found;
  }

  function captureAttribution() {
    var stored = readStore() || {};
    var incoming = urlAttribution();
    var firstVisit = !stored.landing_page;
    if (firstVisit) {
      stored.initial_referrer = document.referrer || "direct";
      stored.landing_page = currentPage();
      stored.session_pageviews = 0;
      for (var i = 0; i < ATTR_KEYS.length; i++) {
        stored[ATTR_KEYS[i]] = incoming[ATTR_KEYS[i]] || "";
      }
    } else if (incoming.hasNew) {
      for (var j = 0; j < ATTR_KEYS.length; j++) {
        if (incoming[ATTR_KEYS[j]]) stored[ATTR_KEYS[j]] = incoming[ATTR_KEYS[j]];
      }
    }
    stored.session_pageviews = Number(stored.session_pageviews || 0) + 1;
    stored.device_type = deviceType();
    writeStore(stored);
    return stored;
  }

  function attributionSnapshot() {
    var stored = readStore() || captureAttribution();
    var snap = {};
    for (var i = 0; i < ATTR_KEYS.length; i++) {
      snap[ATTR_KEYS[i]] = stored[ATTR_KEYS[i]] || "";
    }
    snap.initial_referrer = stored.initial_referrer || "direct";
    snap.landing_page = stored.landing_page || currentPage();
    snap.current_page = currentPage();
    snap.device_type = deviceType();
    snap.viewport = viewportSize();
    snap.session_pageviews = String(stored.session_pageviews || 1);
    snap.time_on_page_sec = timeOnPageSec();
    snap.referrer_host = referrerHost(snap.initial_referrer);
    return snap;
  }

  function setField(form, name, value) {
    var el = form.elements[name];
    if (el) el.value = value == null ? "" : String(value);
  }

  function stampForms() {
    var snap = attributionSnapshot();
    document.querySelectorAll("form.callback-form").forEach(function (form) {
      for (var i = 0; i < FORM_ATTR_FIELDS.length; i++) {
        setField(form, FORM_ATTR_FIELDS[i], snap[FORM_ATTR_FIELDS[i]]);
      }
    });
    return snap;
  }

  function looksLikePii(value) {
    var text = String(value || "");
    if (!text) return false;
    if (text.indexOf("@") !== -1) return true;
    if (/tel:/i.test(text)) return true;
    var onlyDigits = text.replace(/\D/g, "");
    if (onlyDigits.length >= 10 && onlyDigits.length >= text.replace(/\s/g, "").length - 2) return true;
    return false;
  }

  function cleanParams(params) {
    var out = {};
    if (!params) return out;
    Object.keys(params).forEach(function (key) {
      if (PII_FIELD_NAMES[key]) return;
      var value = params[key];
      if (value == null) return;
      var text = String(value).slice(0, 180);
      if (looksLikePii(text)) return;
      out[key] = text;
    });
    return out;
  }

  function titleFor(name, params) {
    var bits = [name];
    Object.keys(params || {}).forEach(function (key) {
      if (params[key]) bits.push(key + "=" + params[key]);
    });
    return bits.join(" ").slice(0, 180);
  }

  function flushPending() {
    var gc = window.goatcounter;
    if (!gc || typeof gc.count !== "function") return false;
    var queued = pending.splice(0, pending.length);
    for (var i = 0; i < queued.length; i++) {
      try {
        gc.count(queued[i]);
      } catch (err) {}
    }
    return true;
  }

  function scheduleFlush() {
    if (flushTimer) return;
    var tries = 0;
    flushTimer = window.setInterval(function () {
      tries += 1;
      if (flushPending() || tries >= 40) {
        window.clearInterval(flushTimer);
        flushTimer = 0;
        if (tries >= 40) pending.length = 0;
      }
    }, 250);
  }

  function count(path, title) {
    var payload = {
      path: path,
      title: title,
      event: true
    };
    try {
      var gc = window.goatcounter;
      if (gc && typeof gc.count === "function") {
        gc.count(payload);
        return;
      }
      pending.push(payload);
      scheduleFlush();
    } catch (err) {}
  }

  function applyClarityTags() {
    if (clarityTagsApplied) return;
    if (typeof window.clarity !== "function") return;
    var snap = attributionSnapshot();
    try {
      window.clarity("set", "utm_source", snap.utm_source || "none");
      window.clarity("set", "utm_campaign", snap.utm_campaign || "none");
      window.clarity("set", "device_type", snap.device_type || deviceType());
      clarityTagsApplied = true;
    } catch (err) {}
  }

  function dispatch(name, params, options) {
    var clean = cleanParams(params);
    var opts = options || {};
    count(name, titleFor(name, clean));
    try {
      if (typeof window.gtag === "function") {
        window.gtag("event", name, clean);
        if (opts.ga4Lead) window.gtag("event", "generate_lead", clean);
      }
    } catch (err) {}
    try {
      if (typeof window.clarity === "function") {
        applyClarityTags();
        window.clarity("event", name);
      }
    } catch (err) {}
    try {
      if (typeof window.fbq === "function" && opts.metaEvent) {
        window.fbq("track", opts.metaEvent);
      }
    } catch (err) {}
  }

  function trackPhone(link) {
    var page = pageKey();
    var place = placementFor(link);
    var service = serviceFromTel(link.getAttribute("href")) || (document.body && document.body.getAttribute("data-trade")) || "";
    if (service === "general") service = "";
    var path = "click/phone/" + page + "/" + place + (service ? "/" + service : "");
    count(path, "Phone click: " + page + " / " + place + (service ? " / " + service : ""));
    dispatch("phone_call_click", {
      trade: service || page,
      placement: place
    }, { metaEvent: "Contact" });
  }

  function trackEmail(link) {
    var page = pageKey();
    var place = placementFor(link);
    count("click/email/" + page + "/" + place, "Email click: " + page + " / " + place);
  }

  function trackCta(link, label) {
    var page = pageKey();
    var place = placementFor(link);
    var cta = slug(label);
    count("click/cta/" + page + "/" + cta + "/" + place, "CTA click: " + page + " / " + cta + " / " + place);
  }

  function trackService(service, place) {
    var page = pageKey();
    count(
      "click/service/" + service,
      "Service click: " + service + " from " + page + " / " + place
    );
    dispatch("trade_card_click", { trade: service, placement: place });
  }

  function trackNav(target, place) {
    var page = pageKey();
    count("click/nav/" + place + "/" + target, "Nav click: " + page + " / " + place + " / " + target);
  }

  function trackTown(town) {
    var page = pageKey();
    count("click/town/" + town, "Town click: " + town + " from " + page);
  }

  function trackOutbound(host) {
    var page = pageKey();
    count("click/outbound/" + slug(host), "Outbound click: " + host + " from " + page);
  }

  function formName(form) {
    var trade = (form && form.getAttribute("data-trade")) || pageKey();
    if (trade === "general" || trade === "home") return "callback-home";
    return "callback-" + slug(trade);
  }

  function formTrade(form) {
    var trade = (form && form.getAttribute("data-trade")) || pageKey();
    try {
      if (form && form.elements && form.elements.service && form.elements.service.value) {
        trade = slug(form.elements.service.value);
      }
    } catch (err) {}
    return trade || "general";
  }

  function trackForm(form) {
    if (!form) return;
    var name = formName(form);
    var service = "";
    try {
      if (form.elements && form.elements.service && form.elements.service.value) {
        service = slug(form.elements.service.value);
      }
    } catch (err) {}
    var path = "form/submit/" + name + (service && service !== "unknown" ? "/" + service : "");
    count(path, "Form submit: " + name + (service && service !== "unknown" ? " / " + service : ""));
  }

  function trackFormAttempt(form) {
    stampForms();
    dispatch("form_submit_attempt", {
      trade: formTrade(form),
      placement: pageKey()
    });
  }

  function trackFormSuccess(form) {
    dispatch("form_submit_success", {
      trade: formTrade(form),
      placement: pageKey()
    }, { ga4Lead: true, metaEvent: "Lead" });
  }

  function trackFormError(form, detail) {
    var payload = {
      trade: formTrade(form),
      placement: pageKey()
    };
    if (detail && detail.status) payload.http_status = String(detail.status);
    if (detail && detail.validation_errors != null) payload.validation_errors = String(detail.validation_errors);
    dispatch("form_submit_error", payload);
  }

  function isOutbound(link) {
    var href = link.getAttribute("href") || "";
    if (!/^https?:\/\//i.test(href)) return false;
    try {
      var url = new URL(href, location.href);
      return url.host && url.host !== location.host && url.host !== "shoalscontractors.com";
    } catch (err) {
      return false;
    }
  }

  function isFacebookHost(host) {
    var value = String(host || "").toLowerCase();
    return value === "facebook.com" || value === "www.facebook.com" || value.slice(-13) === ".facebook.com" || value === "fb.com" || value === "www.fb.com";
  }

  function onClick(event) {
    try {
      var node = event.target;
      if (!node) return;
      if (node.nodeType !== 1) node = node.parentElement;
      if (!node || !node.closest) return;
      var link = node.closest("a, button");
      if (!link) return;

      if (link.closest && link.closest("[data-sticky-cta], .sticky-bar")) {
        dispatch("sticky_cta_click", {
          trade: (document.body && document.body.getAttribute("data-trade")) || pageKey(),
          placement: "sticky"
        });
      }

      if (link.matches && link.matches("button.nav-toggle")) {
        trackNav("menu", "header");
        return;
      }

      if (link.tagName !== "A") return;
      var href = link.getAttribute("href") || "";

      if (/^tel:/i.test(href)) {
        trackPhone(link);
        return;
      }
      if (/^mailto:/i.test(href)) {
        trackEmail(link);
        return;
      }
      if (isOutbound(link)) {
        var outbound = new URL(href, location.href);
        trackOutbound(outbound.host);
        var outboundPlace = placementFor(link);
        if (isFacebookHost(outbound.host)) {
          dispatch("facebook_page_click", { host: outbound.host, placement: outboundPlace });
        }
        dispatch("outbound_link_click", { host: outbound.host, placement: outboundPlace });
        return;
      }

      var text = (link.textContent || "").replace(/\s+/g, " ").trim();
      if (/request a call back/i.test(text) || href === "#callback" || /#callback$/.test(href)) {
        trackCta(link, "request-callback");
        return;
      }
      if (/back to home/i.test(text)) {
        trackCta(link, "back-to-home");
        return;
      }

      var town = townFromHref(href);
      if (town && (link.classList.contains("chip") || link.closest(".town-list, .town-block, .list-plain"))) {
        trackTown(town);
        return;
      }

      var service = serviceFromHref(href);
      var place = navPlacement(link);
      if (service && (place === "card" || link.classList.contains("card-link"))) {
        trackService(service, place);
        return;
      }
      if (service) {
        trackNav(service, place);
        dispatch("trade_card_click", { trade: service, placement: place });
        return;
      }

      if (link.classList.contains("brand") || /(^|\/)(\.\/)?$/.test(href) || href === "./" || href === "../") {
        trackNav("home", place === "page" ? "brand" : place);
        return;
      }
      if (/privacy\/?$/.test(href)) {
        trackNav("privacy", place);
        return;
      }
      if (/terms\/?$/.test(href)) {
        trackNav("terms", place);
      }
    } catch (err) {}
  }

  function scrollPercent() {
    var doc = document.documentElement;
    var body = document.body;
    var scrollTop = window.pageYOffset || doc.scrollTop || body.scrollTop || 0;
    var height = Math.max(doc.scrollHeight, body.scrollHeight) - window.innerHeight;
    if (height <= 0) return 100;
    return Math.round((scrollTop / height) * 100);
  }

  function onScroll() {
    var pct = scrollPercent();
    [25, 50, 75, 90].forEach(function (mark) {
      if (pct >= mark && !scrollSeen[mark]) {
        scrollSeen[mark] = true;
        dispatch("scroll_depth", { percent: String(mark), placement: pageKey() });
      }
    });
  }

  function onFaqToggle(event) {
    var details = event.target;
    if (!details || details.tagName !== "DETAILS" || !details.open) return;
    if (!details.closest || !details.closest(".faq, #faq")) return;
    dispatch("faq_toggle", { placement: pageKey() });
  }

  function formKey(form) {
    return formName(form) + "@" + pageKey();
  }

  function onFormFocus(event) {
    var field = event.target;
    if (!field || !field.form || !field.form.classList || !field.form.classList.contains("callback-form")) return;
    var form = field.form;
    var key = formKey(form);
    if (!formStarted[key]) {
      formStarted[key] = true;
      dispatch("form_start", { trade: formTrade(form), placement: pageKey() });
    }
    var fieldName = field.getAttribute("name") || "";
    if (!fieldName || fieldName === "_gotcha" || field.type === "hidden") return;
    var touchKey = key + ":" + fieldName;
    if (fieldTouched[touchKey]) return;
    fieldTouched[touchKey] = true;
    dispatch("form_field_interact", {
      field: fieldName,
      trade: formTrade(form),
      placement: pageKey()
    });
  }

  function videoPlacement(video) {
    if (video && video.closest && video.closest("#how-it-works, .video-section")) return "how-it-works";
    return pageKey();
  }

  function bindVideoAnalytics() {
    document.querySelectorAll("video[data-video-id]").forEach(function (video) {
      var videoId = video.getAttribute("data-video-id") || "unknown";
      video.addEventListener("play", function () {
        if (videoPlaySeen[videoId]) return;
        videoPlaySeen[videoId] = true;
        dispatch("video_play", {
          video: videoId,
          placement: videoPlacement(video)
        });
      });
      video.addEventListener("ended", function () {
        if (videoCompleteSeen[videoId]) return;
        videoCompleteSeen[videoId] = true;
        dispatch("video_complete", {
          video: videoId,
          placement: videoPlacement(video)
        });
      });
    });
  }

  function maybeTrackLanding() {
    try {
      if (sessionStorage.getItem(LANDING_FLAG) === "1") return;
      sessionStorage.setItem(LANDING_FLAG, "1");
    } catch (err) {}
    var snap = attributionSnapshot();
    dispatch("attribution_landing", {
      utm_source: snap.utm_source,
      utm_medium: snap.utm_medium,
      utm_campaign: snap.utm_campaign,
      referrer_host: snap.referrer_host,
      device_type: snap.device_type
    });
  }

  function privacyOptOut() {
    try {
      if (navigator.globalPrivacyControl === true) return true;
      var dnt = navigator.doNotTrack || window.doNotTrack || navigator.msDoNotTrack;
      if (dnt === "1" || dnt === "yes") return true;
    } catch (err) {}
    return false;
  }

  function injectScript(src) {
    var script = document.createElement("script");
    script.src = src;
    script.async = true;
    script.defer = true;
    document.head.appendChild(script);
    return script;
  }

  function loadGa4(id) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", id, { anonymize_ip: true });
    injectScript("https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id));
  }

  function loadClarity(id) {
    window.clarity = window.clarity || function () {
      (window.clarity.q = window.clarity.q || []).push(arguments);
    };
    injectScript("https://www.clarity.ms/tag/" + encodeURIComponent(id));
    window.setTimeout(applyClarityTags, 1200);
  }

  function loadMeta(id) {
    if (!window.fbq) {
      var n = window.fbq = function () {
        n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
      };
      if (!window._fbq) window._fbq = n;
      n.push = n;
      n.loaded = true;
      n.version = "2.0";
      n.queue = [];
    }
    injectScript("https://connect.facebook.net/en_US/fbevents.js");
    window.fbq("init", id);
    window.fbq("track", "PageView");
  }

  function loadProviders(config) {
    if (providersRequested) return;
    providersRequested = true;
    if (privacyOptOut()) return;
    var analytics = (config && config.analytics) || {};
    var ga4 = String(analytics.ga4MeasurementId || "").trim();
    var clarityId = String(analytics.clarityProjectId || "").trim();
    var pixel = String(analytics.metaPixelId || "").trim();
    if (!ga4 && !clarityId && !pixel) return;
    if (ga4) loadGa4(ga4);
    if (clarityId) loadClarity(clarityId);
    if (pixel) loadMeta(pixel);
  }

  function afterLoadIdle(fn) {
    function run() {
      if (typeof window.requestIdleCallback === "function") {
        window.requestIdleCallback(function () { fn(); }, { timeout: 2500 });
      } else {
        window.setTimeout(fn, 1);
      }
    }
    if (document.readyState === "complete") run();
    else window.addEventListener("load", run);
  }

  function startProviders() {
    var ready = window.SHOALS_CONFIG_READY || Promise.resolve(window.SHOALS_CONFIG || {});
    ready.then(function (config) {
      afterLoadIdle(function () {
        loadProviders(config || window.SHOALS_CONFIG || {});
      });
    }).catch(function () {});
  }

  window.shoalsAnalytics = {
    count: count,
    dispatch: dispatch,
    trackForm: trackForm,
    trackFormAttempt: trackFormAttempt,
    trackFormSuccess: trackFormSuccess,
    trackFormError: trackFormError,
    stampForms: stampForms,
    attribution: attributionSnapshot,
    pageKey: pageKey
  };

  captureAttribution();
  stampForms();
  maybeTrackLanding();
  startProviders();

  document.addEventListener("click", onClick, true);
  document.addEventListener("scroll", onScroll, { passive: true });
  document.addEventListener("toggle", onFaqToggle, true);
  document.addEventListener("focusin", onFormFocus, true);
  document.addEventListener("input", onFormFocus, true);
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", stampForms);
    document.addEventListener("DOMContentLoaded", bindVideoAnalytics);
  } else {
    bindVideoAnalytics();
  }
})();
