(function () {
  var CONSENT_VERSION = "2026-12-22-v2";
  var PHONE_DISCLAIMER =
    "Calls to this number are routed to an independent local contractor or to our referral line. Shoals Contractors is a referral service, not the contractor.";

  function ready(fn) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", fn);
    } else {
      fn();
    }
  }

  function digits(phone) {
    return String(phone || "").replace(/\D/g, "");
  }

  function isLivePhone(slot) {
    if (!slot) return false;
    var d = digits(slot.phone);
    return slot.phoneActive === true && d.length >= 10;
  }

  function telHref(slot) {
    var d = digits(slot.phone);
    if (d.length === 10) d = "1" + d;
    return "tel:+" + d;
  }

  function displayPhone(slot) {
    return slot.phoneDisplay || slot.phone;
  }

  function tradeKey() {
    return document.body.getAttribute("data-trade") || "general";
  }

  function callbackHref() {
    if (document.getElementById("callback")) return "#callback";
    return (document.body.getAttribute("data-home") || "./") + "#callback";
  }

  function mainSlot(config) {
    return {
      phone: config.mainPhone || "",
      phoneDisplay: config.mainPhoneDisplay || "",
      phoneActive: config.mainPhoneActive === true
    };
  }

  function callSlot(config) {
    var key = tradeKey();
    if (key !== "general") {
      var trade = getSlot(config, key);
      if (isLivePhone(trade)) return trade;
    }
    return mainSlot(config);
  }

  function getSlot(config, key) {
    if (key === "general") {
      return {
        phone: config.mainPhone || "",
        phoneDisplay: config.mainPhoneDisplay || "",
        phoneActive: config.mainPhoneActive === true,
        formEndpoint: (config.general && config.general.formEndpoint) || "",
        tradeTag: (config.general && config.general.tradeTag) || "general",
        subjectPrefix: (config.general && config.general.subjectPrefix) || "[Shoals Contractors] General callback"
      };
    }
    return (config.services && config.services[key]) || null;
  }

  function filled(value) {
    return String(value || "").trim().length > 0;
  }

  function disclaimerText(config) {
    return (config && filled(config.phoneDisclaimer) && config.phoneDisclaimer) || PHONE_DISCLAIMER;
  }

  function makeDisclaimer(config) {
    var note = document.createElement("span");
    note.className = "phone-disclaimer";
    note.textContent = disclaimerText(config);
    return note;
  }

  function fillTowns(config) {
    var towns = config.towns || [];
    document.querySelectorAll("datalist[data-town-list]").forEach(function (list) {
      if (list.options.length) return;
      towns.forEach(function (town) {
        var opt = document.createElement("option");
        opt.value = town;
        list.appendChild(opt);
      });
    });
    document.querySelectorAll("select[data-town-select]").forEach(function (select) {
      if (select.options.length > 1) return;
      towns.forEach(function (town) {
        var opt = document.createElement("option");
        opt.value = town;
        opt.textContent = town;
        select.appendChild(opt);
      });
    });
  }

  function renderPhones(config) {
    var key = tradeKey();
    var inactive = config.inactivePhoneMessage || "Local (256) call line activating soon — request a free callback below";

    document.querySelectorAll("[data-phone-slot]").forEach(function (el) {
      var slotKey = el.getAttribute("data-phone-slot") || key;
      var slot = getSlot(config, slotKey);
      var live = isLivePhone(slot);
      var compact = el.hasAttribute("data-phone-compact");
      el.innerHTML = "";

      if (live) {
        var a = document.createElement("a");
        a.className = "btn btn-primary";
        a.href = telHref(slot);
        a.textContent = (el.getAttribute("data-call-label") || "Call") + " " + displayPhone(slot);
        if (!compact) {
          var p = document.createElement("p");
          p.textContent = "Call:";
          el.appendChild(p);
        }
        el.appendChild(a);
        el.appendChild(makeDisclaimer(config));
      } else {
        var banner = document.createElement("p");
        banner.className = "phone-status";
        banner.textContent = inactive;
        var jump = document.createElement("a");
        jump.className = "btn btn-primary";
        jump.href = "#callback";
        jump.textContent = "Request Callback";
        el.appendChild(banner);
        if (!compact) el.appendChild(jump);
      }
    });

    document.querySelectorAll("[data-sticky-cta]").forEach(function (el) {
      var slot = callSlot(config);
      el.innerHTML = "";
      var actions = document.createElement("div");
      actions.className = "sticky-bar-actions";
      if (isLivePhone(slot)) {
        var call = document.createElement("a");
        call.className = "btn btn-call";
        call.href = telHref(slot);
        call.textContent = "Call " + displayPhone(slot);
        actions.appendChild(call);
      }
      var callback = document.createElement("a");
      callback.className = "btn btn-secondary";
      callback.href = callbackHref();
      callback.textContent = "Request Callback";
      actions.appendChild(callback);
      el.appendChild(actions);
      if (isLivePhone(slot)) el.appendChild(makeDisclaimer(config));
    });
  }

  function firstCallbackField() {
    var section = document.getElementById("callback");
    if (!section) return null;
    var fields = section.querySelectorAll("select, input, textarea");
    for (var i = 0; i < fields.length; i++) {
      var field = fields[i];
      if (!field || field.disabled) continue;
      if (field.type === "hidden" || field.name === "_gotcha") continue;
      if (field.closest && field.closest(".hp")) continue;
      return field;
    }
    return section;
  }

  function focusCallbackField() {
    var field = firstCallbackField();
    if (!field) return;
    try {
      field.focus({ preventScroll: true });
    } catch (err) {
      field.focus();
    }
  }

  function bindCallbackJumps() {
    document.addEventListener("click", function (event) {
      var node = event.target;
      if (!node) return;
      if (node.nodeType !== 1) node = node.parentElement;
      var link = node && node.closest ? node.closest("a") : null;
      if (!link) return;
      var href = link.getAttribute("href") || "";
      if (href !== "#callback" && !/#callback$/.test(href)) return;
      if (!document.getElementById("callback")) return;
      window.setTimeout(focusCallbackField, 280);
    });
    if (location.hash === "#callback") {
      window.setTimeout(focusCallbackField, 80);
    }
  }

  function setText(selector, value) {
    document.querySelectorAll(selector).forEach(function (el) {
      el.textContent = value;
    });
  }

  function renderConfigText(config) {
    var entity = filled(config.businessEntityName) ? config.businessEntityName : (config.inactiveEntityMessage || "Shoals Contractors");
    var year = filled(config.copyrightYear) ? config.copyrightYear : "2026";
    var email = filled(config.contactEmail) ? config.contactEmail : (config.inactiveEmailMessage || "Email Shoals Contractors");
    var mail = filled(config.mailingAddress) ? config.mailingAddress : "";
    var effective = filled(config.effectiveDate) ? config.effectiveDate : (config.inactiveEffectiveDateMessage || "December 22, 2026");
    var privacyUpdated = filled(config.privacyUpdatedDate) ? config.privacyUpdatedDate : "December 28, 2026";
    var formProvider = filled(config.formProvider) ? config.formProvider : (config.inactiveProviderMessage || "the form provider, once connected");
    var callProvider = filled(config.callTrackingProvider) ? config.callTrackingProvider : (config.inactiveProviderMessage || "the phone provider, once connected");
    var analytics = filled(config.analyticsProvider)
      ? config.analyticsProvider
      : (config.analytics && filled(config.analytics.provider) ? config.analytics.provider : "our hosting provider's standard logs");
    var retention = filled(config.retentionPeriod) ? config.retentionPeriod : (config.inactiveRetentionMessage || "only as long as needed for the purposes in this policy");

    setText("[data-config='entity']", entity);
    setText("[data-config='year']", year);
    setText("[data-config='email']", email);
    setText("[data-config='mail']", mail);
    setText("[data-config='effective']", effective);
    setText("[data-config='privacy-updated']", privacyUpdated);
    setText("[data-config='formProvider']", formProvider);
    setText("[data-config='callProvider']", callProvider);
    setText("[data-config='analytics']", analytics);
    setText("[data-config='retention']", retention);

    document.querySelectorAll("[data-config='email-link']").forEach(function (el) {
      if (filled(config.contactEmail)) {
        el.innerHTML = "";
        var a = document.createElement("a");
        a.href = "mailto:" + config.contactEmail;
        a.textContent = config.contactEmail;
        el.appendChild(a);
      } else {
        el.textContent = config.inactiveEmailMessage || "Email Shoals Contractors";
      }
    });

    document.querySelectorAll("[data-config='mail']").forEach(function (el) {
      var row = el.closest("p") || el;
      if (filled(config.mailingAddress)) {
        el.textContent = config.mailingAddress;
        row.hidden = false;
      } else {
        el.textContent = "";
        row.hidden = true;
      }
    });

    document.querySelectorAll("[data-config='main-phone']").forEach(function (el) {
      var slot = {
        phone: config.mainPhone,
        phoneDisplay: config.mainPhoneDisplay,
        phoneActive: config.mainPhoneActive
      };
      el.innerHTML = "";
      if (isLivePhone(slot)) {
        var a = document.createElement("a");
        a.href = telHref(slot);
        a.textContent = displayPhone(slot);
        el.appendChild(a);
        el.appendChild(document.createElement("br"));
        el.appendChild(makeDisclaimer(config));
      } else {
        var services = config.services || {};
        var live = Object.keys(services).filter(function (k) { return isLivePhone(services[k]); });
        if (live.length) {
          live.forEach(function (k, i) {
            if (i) el.appendChild(document.createTextNode(" · "));
            var a = document.createElement("a");
            a.href = telHref(services[k]);
            a.textContent = (services[k].shortName || k) + " " + displayPhone(services[k]);
            el.appendChild(a);
          });
          el.appendChild(makeDisclaimer(config));
        } else {
          el.textContent = config.inactivePhoneMessage || "Local (256) call line activating soon — request a free callback below";
        }
      }
    });

    document.querySelectorAll("[data-recording-copy]").forEach(function (el) {
      if (config.callRecordingEnabled) {
        el.textContent = "Inbound calls to our automated receptionist/assistant may be recorded or transcribed to help handle the caller's referral request and route project details accurately.";
      }
    });
  }

  function setHidden(form, name, value) {
    var el = form.elements[name];
    if (el) el.value = value;
  }

  var ATTRIBUTION_FIELDS = [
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
    "time_on_page_sec"
  ];

  function stampAttribution(form) {
    try {
      if (window.shoalsAnalytics && typeof window.shoalsAnalytics.stampForms === "function") {
        window.shoalsAnalytics.stampForms();
        return;
      }
    } catch (err) {}
  }

  function attributionPayload(form) {
    var payload = {};
    ATTRIBUTION_FIELDS.forEach(function (name) {
      payload[name] = fieldValue(form, name);
    });
    return payload;
  }

  function invalidFieldCount(form) {
    var count = 0;
    Array.prototype.forEach.call(form.elements || [], function (el) {
      if (!el || el.disabled || el.type === "hidden" || el.name === "_gotcha") return;
      if (typeof el.checkValidity === "function" && !el.checkValidity()) count += 1;
    });
    return count;
  }

  function stampFormMeta(form, config, onSubmit) {
    var version = (config && filled(config.consentVersion) && config.consentVersion) || CONSENT_VERSION;
    setHidden(form, "consent_version", version);
    setHidden(form, "page_url", window.location.href);
    if (onSubmit) {
      setHidden(form, "submitted_at", new Date().toISOString());
    }
    stampAttribution(form);
  }

  function setStatus(form, state, message) {
    var status = form.querySelector(".form-status");
    if (!status) return;
    status.dataset.state = state;
    status.textContent = message;
  }

  function fieldValue(form, name) {
    var el = form.elements[name];
    if (!el) return "";
    if (el instanceof RadioNodeList || (el.length && el[0] && el[0].type === "radio")) {
      return el.value || "";
    }
    return (el.value || "").trim();
  }

  function bindForms(config) {
    document.querySelectorAll("form.callback-form").forEach(function (form) {
      stampFormMeta(form, config, false);
      form.addEventListener("submit", function (event) {
        event.preventDefault();
        stampFormMeta(form, config, true);
        var hp = form.querySelector("[name='_gotcha']");
        if (hp && hp.value) {
          setStatus(form, "ok", "Thanks. If this was a real request, a local follow-up can happen after we review it.");
          return;
        }

        if (!form.checkValidity()) {
          form.reportValidity();
          setStatus(form, "error", "Please complete every required field, including the consent checkbox.");
          try {
            if (window.shoalsAnalytics && typeof window.shoalsAnalytics.trackFormError === "function") {
              window.shoalsAnalytics.trackFormError(form, { validation_errors: invalidFieldCount(form) || 1 });
            }
          } catch (err) {}
          return;
        }

        if (digits(fieldValue(form, "phone")).length < 10) {
          setStatus(form, "error", "Please enter a phone number with at least 10 digits.");
          try {
            if (window.shoalsAnalytics && typeof window.shoalsAnalytics.trackFormError === "function") {
              window.shoalsAnalytics.trackFormError(form, { validation_errors: 1 });
            }
          } catch (err) {}
          return;
        }

        var key = form.getAttribute("data-trade") || tradeKey();
        if (key === "general" && form.elements.service) {
          var chosen = form.elements.service.value;
          if (chosen && chosen !== "general") key = chosen;
        }
        var slot = getSlot(config, key) || getSlot(config, "general");
        var endpoint = "";
        if (slot && slot.formEndpoint) endpoint = String(slot.formEndpoint).trim();
        if (!endpoint && config.general && config.general.formEndpoint) {
          endpoint = String(config.general.formEndpoint).trim();
        }
        if (!endpoint) endpoint = String(form.getAttribute("action") || "").trim();

        var payload = {
          name: fieldValue(form, "name"),
          phone: fieldValue(form, "phone"),
          location: fieldValue(form, "location"),
          urgency: fieldValue(form, "urgency"),
          details: fieldValue(form, "details"),
          service: fieldValue(form, "service") || key,
          extra: fieldValue(form, "extra"),
          job_type: fieldValue(form, "job_type"),
          trade: (slot && slot.tradeTag) || key,
          consent: "yes",
          consent_version: fieldValue(form, "consent_version"),
          page_url: fieldValue(form, "page_url"),
          submitted_at: fieldValue(form, "submitted_at"),
          _gotcha: fieldValue(form, "_gotcha"),
          _subject: (slot && slot.subjectPrefix) || "[Shoals Contractors] Callback"
        };
        var attribution = attributionPayload(form);
        Object.keys(attribution).forEach(function (name) {
          payload[name] = attribution[name];
        });

        if (!endpoint) {
          setStatus(
            form,
            "warn",
            "The request could not be delivered. Please try again in a few minutes or call the number for your service."
          );
          try {
            if (window.shoalsAnalytics && typeof window.shoalsAnalytics.trackFormError === "function") {
              window.shoalsAnalytics.trackFormError(form, { status: 0 });
            }
          } catch (err) {}
          return;
        }

        try {
          if (window.shoalsAnalytics && typeof window.shoalsAnalytics.trackForm === "function") {
            window.shoalsAnalytics.trackForm(form);
          }
          if (window.shoalsAnalytics && typeof window.shoalsAnalytics.trackFormAttempt === "function") {
            window.shoalsAnalytics.trackFormAttempt(form);
          }
        } catch (err) {}

        setStatus(form, "ok", "Sending your request…");
        fetch(endpoint, {
          method: "POST",
          headers: {
            Accept: "application/json",
            "Content-Type": "application/json"
          },
          body: JSON.stringify(payload)
        })
          .then(function (res) {
            if (!res.ok) {
              var failed = new Error("submit failed");
              failed.status = res.status;
              throw failed;
            }
            try {
              if (window.shoalsAnalytics && typeof window.shoalsAnalytics.trackFormSuccess === "function") {
                window.shoalsAnalytics.trackFormSuccess(form);
              }
            } catch (err) {}
            form.reset();
            stampFormMeta(form, config, false);
            setStatus(
              form,
              "ok",
              "Thanks. Your request was received and will be passed to an independent local contractor for that service. If it's urgent, calling the number for your service is usually faster."
            );
          })
          .catch(function (err) {
            try {
              if (window.shoalsAnalytics && typeof window.shoalsAnalytics.trackFormError === "function") {
                window.shoalsAnalytics.trackFormError(form, { status: err && err.status ? err.status : 0 });
              }
            } catch (ignore) {}
            setStatus(
              form,
              "error",
              "The request could not be delivered. Please try again in a few minutes. No contractor has been contacted from this failed attempt."
            );
          });
      });
    });
  }

  function hideVideoOverlay(card, button) {
    if (card) card.classList.add("is-playing");
    if (button) {
      button.hidden = true;
      button.setAttribute("aria-hidden", "true");
    }
  }

  function bindOverviewVideo() {
    document.querySelectorAll(".video-card").forEach(function (card) {
      var video = card.querySelector("video.overview-video");
      var button = card.querySelector(".video-play-btn");
      if (!video || !button) return;

      video.controls = false;

      function startPlayback() {
        hideVideoOverlay(card, button);
        video.controls = true;
        var playAttempt = video.play();
        if (playAttempt && typeof playAttempt.catch === "function") {
          playAttempt.catch(function () {});
        }
      }

      button.addEventListener("click", startPlayback);
      video.addEventListener("play", function () {
        hideVideoOverlay(card, button);
        video.controls = true;
      });
    });
  }

  function bindStickyBarVisibility() {
    var bar = document.querySelector(".sticky-bar");
    if (!bar) return;
    var heroCta = document.querySelector(".hero-cta-row");
    var formSection = document.getElementById("callback") || document.getElementById("request-callback");

    function isMobileBar() {
      return window.matchMedia("(max-width: 768px)").matches;
    }

    function setVisible(visible) {
      bar.classList.toggle("is-visible", visible);
      bar.setAttribute("aria-hidden", visible ? "false" : "true");
    }

    if (!heroCta) {
      setVisible(true);
      return;
    }

    if (typeof IntersectionObserver !== "function") {
      setVisible(true);
      return;
    }

    var heroVisible = true;
    var formVisible = false;

    function sync() {
      if (!isMobileBar()) {
        setVisible(false);
        return;
      }
      setVisible(!heroVisible && !formVisible);
    }

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.target === heroCta) heroVisible = entry.isIntersecting;
        if (formSection && entry.target === formSection) formVisible = entry.isIntersecting;
      });
      sync();
    }, { threshold: 0.01 });

    observer.observe(heroCta);
    if (formSection) observer.observe(formSection);
    window.addEventListener("resize", sync);
    sync();
  }

  function bindNav() {
    var toggle = document.querySelector(".nav-toggle");
    var nav = document.querySelector(".site-nav");
    var trades = document.querySelector(".nav-trades");
    var tradesToggle = document.querySelector(".nav-dropdown-toggle");
    var tradesMenu = document.getElementById("trades-menu");
    if (!toggle || !nav) return;

    function setMenu(open) {
      nav.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    }

    function setTrades(open) {
      if (!trades || !tradesToggle || !tradesMenu) return;
      trades.classList.toggle("is-open", open);
      tradesMenu.classList.toggle("is-open", open);
      tradesToggle.setAttribute("aria-expanded", open ? "true" : "false");
    }

    toggle.addEventListener("click", function () {
      setMenu(!nav.classList.contains("is-open"));
    });

    if (tradesToggle) {
      tradesToggle.addEventListener("click", function (event) {
        event.preventDefault();
        setTrades(tradesToggle.getAttribute("aria-expanded") !== "true");
      });
      tradesToggle.addEventListener("keydown", function (event) {
        if (event.key === "ArrowDown") {
          event.preventDefault();
          setTrades(true);
          var first = tradesMenu && tradesMenu.querySelector("a");
          if (first) first.focus();
        }
      });
    }

    document.addEventListener("click", function (event) {
      if (!trades || !trades.classList.contains("is-open")) return;
      if (trades.contains(event.target)) return;
      setTrades(false);
    });

    document.addEventListener("keydown", function (event) {
      if (event.key !== "Escape") return;
      if (trades && trades.classList.contains("is-open")) {
        setTrades(false);
        if (tradesToggle) tradesToggle.focus();
        return;
      }
      if (!nav.classList.contains("is-open")) return;
      setMenu(false);
      toggle.focus();
    });
  }

  ready(function () {
    bindNav();
    bindOverviewVideo();
    bindCallbackJumps();
    bindStickyBarVisibility();
    var start = window.SHOALS_CONFIG_READY || Promise.resolve(window.SHOALS_CONFIG || {});
    start.then(function (config) {
      fillTowns(config);
      renderPhones(config);
      renderConfigText(config);
      bindForms(config);
    });
  });
})();
