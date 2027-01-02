// 紹介ページの計測（Google Analytics）と、同意の管理。
// ヨーロッパの人（タイムゾーンで見分ける。分からないときもヨーロッパとみなす）は、許可するまで Google に何も送らない。
// 紹介ページ: <script data-id="G-…">。プライバシーポリシーのページ: data-id なし（計測せず、選び直しだけを行う）。
(function () {
  var KEY = "oyogo-analytics";
  var id = document.currentScript.dataset.id;

  // 入口のページ（swim/）が「#from=」で渡した、本来の参照元。読んだら URL から消す。
  var referrer = document.referrer;
  var from = /^#from=(.*)$/.exec(location.hash);
  if (from) {
    try { referrer = decodeURIComponent(from[1]); } catch (e) { /* 壊れた値は使わない */ }
    history.replaceState(null, "", location.pathname + location.search);
  }

  function read() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function save(value) {
    try { localStorage.setItem(KEY, value); } catch (e) { /* 保存できなければ、次の訪問でもう一度たずねる */ }
  }

  function needsConsent() {
    var zone = "";
    try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) { /* 分からない */ }
    if (!zone || /^(Etc\/|UTC$|GMT$)/.test(zone)) return true;
    return /^(Europe|Arctic)\//.test(zone) || [
      "Atlantic/Reykjavik", "Atlantic/Canary", "Atlantic/Madeira", "Atlantic/Azores", "Atlantic/Faroe", "Atlantic/Faeroe",
      "Africa/Ceuta", "Asia/Nicosia", "Asia/Famagusta", "Indian/Reunion", "Indian/Mayotte",
      "America/Martinique", "America/Guadeloupe", "America/Cayenne", "America/Marigot", "America/St_Barthelemy"
    ].indexOf(zone) >= 0;
  }

  function allowed() {
    var choice = read();
    return choice ? choice === "granted" : !needsConsent();
  }

  function start() {
    if (!id || window.gtag) return;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    gtag("consent", "default", {
      analytics_storage: "granted", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied"
    });
    // Google Analytics 側の設定で、config に書いた指定は無視される。js より前の set で渡す。
    gtag("set", {
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      page_referrer: referrer
    });
    gtag("js", new Date());
    gtag("config", id);
    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(script);
  }

  function clearCookies() {
    document.cookie.split("; ").forEach(function (pair) {
      var name = pair.split("=")[0];
      if (!/^_ga(_|$)/.test(name)) return;
      // 保存した場所（path と domain）が一致しないと消えないので、ありうる組み合わせをすべて消す。
      ["/", "/oyogo/"].forEach(function (path) {
        var expired = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=" + path;
        document.cookie = expired;
        document.cookie = expired + "; domain=" + location.hostname;
      });
    });
  }

  if (allowed()) start();

  document.addEventListener("DOMContentLoaded", function () {
    var banner = document.querySelector("[data-consent-banner]");
    var settings = document.querySelector("[data-consent-settings]");

    function show() {
      if (banner) banner.hidden = !!read() || !needsConsent();
      if (settings) {
        settings.hidden = false;
        settings.querySelector("[data-state=on]").hidden = !allowed();
        settings.querySelector("[data-state=off]").hidden = allowed();
      }
    }
    document.querySelectorAll("[data-consent]").forEach(function (button) {
      button.addEventListener("click", function () {
        save(button.dataset.consent);
        if (button.dataset.consent === "granted") start(); else clearCookies();
        show();
      });
    });
    show();
  });
})();
