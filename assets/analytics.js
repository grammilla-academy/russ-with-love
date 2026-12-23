// Russ with Love — Google Analytics 4 with consent banner.
// GA loads only after the visitor clicks "Accept" (GDPR / ePrivacy). The choice is kept in localStorage.
// A link with data-analytics-reset (privacy page) clears the choice so the banner appears again.
(function () {
  var GA_ID = "G-TF3L1NLRX2";
  var KEY = "rwl-analytics-consent";
  var lang = (document.documentElement.lang || "en").slice(0, 2);
  var T = {
    en: ["We use Google Analytics to count visits and improve this site. Allow analytics cookies?", "Accept", "Decline"],
    it: ["Usiamo Google Analytics per contare le visite e migliorare il sito. Accetti i cookie analitici?", "Accetto", "Rifiuto"],
    ru: ["Мы используем Google Analytics, чтобы считать посещения и улучшать сайт. Разрешить аналитические cookie?", "Разрешить", "Отклонить"],
    de: ["Wir nutzen Google Analytics, um Besuche zu zählen und die Seite zu verbessern. Analyse-Cookies erlauben?", "Akzeptieren", "Ablehnen"],
    es: ["Usamos Google Analytics para contar visitas y mejorar el sitio. ¿Permites las cookies analíticas?", "Aceptar", "Rechazar"],
    fr: ["Nous utilisons Google Analytics pour compter les visites et améliorer le site. Autoriser les cookies d’analyse ?", "Accepter", "Refuser"],
    pt: ["Usamos o Google Analytics para contar as visitas e melhorar o site. Você permite os cookies de análise?", "Aceitar", "Recusar"]
  };
  var t = T[lang] || T.en;

  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  function loadGA() {
    if (window.__rwlGA) return;
    window.__rwlGA = true;
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", GA_ID);
  }

  function banner() {
    if (document.getElementById("rwl-consent")) return;
    var box = document.createElement("div");
    box.id = "rwl-consent";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-live", "polite");
    // Small card in the site's warm palette. On phones it sits at the top, so the fixed bottom bar stays usable.
    var narrow = window.matchMedia && window.matchMedia("(max-width: 600px)").matches;
    box.style.cssText = "position:fixed;z-index:9999;box-sizing:border-box;" +
      (narrow ? "left:0;right:0;top:0;border-radius:0 0 12px 12px;padding:8px 12px 10px;font:12.5px/1.35 "
              : "left:16px;bottom:16px;max-width:520px;border-radius:12px;padding:10px 14px;font:13.5px/1.4 ") +
      "Onest,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;" +
      "background:#fffcfa;color:#22314f;border:1px solid #22314f33;box-shadow:0 4px 18px rgba(34,49,79,.18);" +
      "display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;justify-content:flex-end";
    var p = document.createElement("span");
    p.textContent = t[0];
    p.style.cssText = narrow ? "flex:1 1 100%" : "flex:1 1 240px";
    var yes = document.createElement("button");
    var no = document.createElement("button");
    yes.type = "button";
    no.type = "button";
    yes.textContent = t[1];
    no.textContent = t[2];
    var btn = "border-radius:8px;padding:" + (narrow ? "6px 14px" : "7px 14px") + ";font:inherit;font-weight:700;cursor:pointer;min-height:32px;";
    yes.style.cssText = btn + "background:#b5452d;color:#fff;border:1px solid #b5452d";
    no.style.cssText = btn + "background:transparent;color:#22314f;border:1px solid #22314f66";
    yes.onclick = function () { set("granted"); box.remove(); loadGA(); };
    no.onclick = function () { set("denied"); box.remove(); };
    box.appendChild(p); box.appendChild(yes); box.appendChild(no);
    document.body.appendChild(box);
  }

  function bindReset() {
    var links = document.querySelectorAll("[data-analytics-reset]");
    for (var i = 0; i < links.length; i++) {
      links[i].addEventListener("click", function (ev) {
        ev.preventDefault();
        try { localStorage.removeItem(KEY); } catch (e) {}
        location.reload();
      });
    }
  }

  function start() {
    bindReset();
    var c = get();
    if (c === "granted") loadGA();
    else if (c !== "denied") banner();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
