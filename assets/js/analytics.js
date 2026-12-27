/* Shoals Contractors — GoatCounter custom events.
   One delegated listener covers every page. Payloads never include form field values. */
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
  var pending = [];
  var flushTimer = 0;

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

  function trackPhone(link) {
    var page = pageKey();
    var place = placementFor(link);
    var service = serviceFromTel(link.getAttribute("href")) || (document.body && document.body.getAttribute("data-trade")) || "";
    if (service === "general") service = "";
    var path = "click/phone/" + page + "/" + place + (service ? "/" + service : "");
    count(path, "Phone click: " + page + " / " + place + (service ? " / " + service : ""));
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

  function onClick(event) {
    try {
      var node = event.target;
      if (!node) return;
      if (node.nodeType !== 1) node = node.parentElement;
      if (!node || !node.closest) return;
      var link = node.closest("a, button");
      if (!link) return;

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
        trackOutbound(new URL(href, location.href).host);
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

  window.shoalsAnalytics = {
    count: count,
    trackForm: trackForm,
    pageKey: pageKey
  };

  document.addEventListener("click", onClick, true);
})();
