// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* i18n.js - the studio's interface languages: English (default), Deutsch, Español, Português (Brasil), Français, Nederlands and
   العربية (written right to left). Feature / product names stay English in every language (The Reaper, Claude, Channel Autopilot,
   Clipping Farm, Head Cast, Shorts Studio, ... - the list: KEEP_EN in app/i18n.py).

   LOAD IT FIRST in every page's <head>, right after the viewport meta and before every other script:
       <script src="/static/i18n.js"></script>
   It picks the language (the studio's own setting GET /api/settings, else this browser's localStorage "yta_lang", else English; a
   page URL with ?lang=de previews a language in this browser tab only, ?lang=auto ends the preview), loads app/static/i18n/en.json +
   <lang>.json synchronously (the page's own scripts call t() while they run), sets <html lang dir> (Arabic: dir="rtl" + rtl.css +
   an Arabic font) and translates the page. The picker sits in the page header (next to ⚙ Tabs and the bell); frames of the studio
   (the Ideation steps) read the same setting, so the whole studio changes at once.

   HTML - keep the English inside the tag too (the self-test checks it equals en.json):
     <span data-i18n="nav.home">HOME</span>                           text (the element must hold text only: no child elements)
     <p data-i18n-html="vids.empty">No videos yet - <b>pick a style</b></p>    the key's text holds our own markup
     <input data-i18n-placeholder="niche.ph" placeholder="..."> + data-i18n-title / -aria-label / -alt / -label / -value
     data-i18n-params='{"n":3}'                                        params for any of the above
     <option value="English" data-i18n="...">                          an option always keeps an English value=
   JS:
     t("niche.saved")                       plain text: textContent, toasts, ask() / say(), setAttribute, title
     t("feeds.added", {name: s.name})       {name} filled; numbers are written the member's way (1234.5 -> "1.234,5" in German)
     th("vids.wait_html", {title: j.title}) for innerHTML: the key's own markup stays, every param is HTML-escaped
                                            (I18N.raw("<b>x</b>") = a param that is already safe HTML)
     tn("vids.count", n) = t("vids.count", {n})   plurals: en.json "vids.count.one": "{n} video", "vids.count.other": "{n} videos";
                                            other languages add the forms they need (Arabic: zero / one / two / few / many / other)
     I18N.apply(el)                         translate data-i18n* inside HTML you inserted (new nodes are also translated by themselves)
   A function with its own local variable "t" (const t=...) hides the global t(): call I18N.t(...) there.
   Numbers and dates (Intl, in the member's language; ts = epoch seconds, ms or a Date):
     I18N.num(1234.5)  I18N.compact(12300) "12K" (null -> "–")  I18N.pct(0.12) "12%"  I18N.money(12300) "$12K"  I18N.bytes(2.5e9)
     I18N.unit(5, "minute") "5 min"  I18N.clock(83) "1:23"  I18N.date(ts)  I18N.time(ts)  I18N.dateTime(ts)  I18N.ago(ts) "3 hours ago"
     I18N.list(["a","b"])  I18N.langName("fr")  I18N.plural(n)  I18N.lang / I18N.locale / I18N.dir / I18N.langs
   Keys: "<area>.<name>" in app/static/i18n/en.json (lower case, dots between parts). Translations: de / es / pt-BR / fr / nl / ar.json
   (a missing key falls back to English). Self-test: .venv\Scripts\python.exe tools\i18n_selftest.py */
(function (G) {
  "use strict";
  const LANGS = [
    { code: "en", name: "English", dir: "ltr" },
    { code: "de", name: "Deutsch", dir: "ltr" },
    { code: "es", name: "Español", dir: "ltr" },
    { code: "pt-BR", name: "Português (Brasil)", dir: "ltr" },
    { code: "fr", name: "Français", dir: "ltr" },
    { code: "nl", name: "Nederlands", dir: "ltr" },
    { code: "ar", name: "العربية", dir: "rtl" }];
  const CODES = LANGS.map(l => l.code), DEF = "en";
  const ATTRS = ["title", "placeholder", "aria-label", "alt", "label", "value"];
  const SEL = "[data-i18n],[data-i18n-html]," + ATTRS.map(a => "[data-i18n-" + a + "]").join(",");
  const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
  const ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ESC[c]);
  function Raw(s) { this.s = String(s == null ? "" : s); }
  const raw = s => new Raw(s);

  /* a supported code for any language tag: "de-AT" -> "de", "pt" / "pt-PT" / "pt_br" -> "pt-BR"; null when unsupported */
  function norm(c) {
    if (!c || typeof c !== "string") return null;
    c = c.trim().replace("_", "-").toLowerCase();
    for (const k of CODES) if (k.toLowerCase() === c) return k;
    const base = c.split("-")[0];
    if (base === "pt") return "pt-BR";
    return CODES.includes(base) ? base : null;
  }

  /* the translator for one language (pure: no page needed - tools/i18n_selftest.py runs it in node) */
  function create(lang, en, dict, now) {
    lang = norm(lang) || DEF;
    en = en || {};
    dict = lang === DEF ? en : (dict || {});
    const meta = LANGS.find(l => l.code === lang);
    const locale = lang === "ar" ? "ar-u-nu-latn" : lang;          // Arabic text, Western digits (product names, 1080p, 3x sit in it)
    const cache = {};
    const intl = (kind, o) => {
      const k = kind + JSON.stringify(o || {});
      if (!cache[k]) {
        try { cache[k] = kind === "DisplayNames" ? new Intl.DisplayNames([locale], o) : new Intl[kind](locale, o); }
        catch (e) { cache[k] = kind === "DisplayNames" ? new Intl.DisplayNames(["en"], o) : new Intl[kind]("en", o); }
      }
      return cache[k];
    };
    const plural = n => { try { return intl("PluralRules").select(n); } catch (e) { return n === 1 ? "one" : "other"; } };
    const enPlural = n => (n === 1 ? "one" : "other");
    const missing = new Set();

    function find(key, n) {
      if (own(dict, key)) return dict[key];
      if (own(en, key)) return en[key];
      const forms = n == null ? [[dict, "other"], [en, "other"]] : [[dict, plural(n)], [dict, "other"], [en, enPlural(n)], [en, "other"]];
      for (const [d, f] of forms) if (own(d, key + "." + f)) return d[key + "." + f];
      return null;
    }
    const pnum = v => { try { return intl("NumberFormat", { useGrouping: "min2", maximumFractionDigits: 2 }).format(v); } catch (e) { return String(v); } };
    function fill(s, p, html) {
      if (!p) return s;
      return s.replace(/\{([A-Za-z_][A-Za-z0-9_]*)\}/g, (m, k) => {
        if (!own(p, k) || p[k] == null) return m;
        const v = p[k];
        if (v instanceof Raw) return v.s;
        const out = typeof v === "number" && isFinite(v) ? pnum(v) : String(v);
        return html ? esc(out) : out;
      });
    }
    function look(key, p, html) {
      const n = p && typeof p.n === "number" ? p.n : null;
      const s = find(String(key), n);
      if (s == null) {
        if (!missing.has(key)) { missing.add(key); try { console.warn("[i18n] no text for key:", key); } catch (e) {} }
        return html ? esc(key) : String(key);
      }
      return fill(s, p, html);
    }
    const t = (key, p) => look(key, p, false);
    const th = (key, p) => look(key, p, true);
    const tn = (key, n, p) => look(key, Object.assign({}, p, { n: n }), false);
    const has = key => find(key, null) != null;

    // ---- numbers, dates, units ----
    const fin = v => v != null && v !== "" && isFinite(+v);
    const num = (v, o) => (fin(v) ? intl("NumberFormat", o).format(+v) : "");
    const compact = (v, dash) => (fin(v) ? intl("NumberFormat", { notation: "compact" }).format(+v) : (dash == null ? "–" : dash));
    const pct = (ratio, digits) => (fin(ratio) ? intl("NumberFormat", { style: "percent", maximumFractionDigits: digits || 0 }).format(+ratio) : "");
    function money(v, o) {
      if (!fin(v)) return "";
      o = o || {};
      const c = o.compact == null ? Math.abs(+v) >= 1e4 : o.compact;
      return intl("NumberFormat", { style: "currency", currency: o.currency || "USD", notation: c ? "compact" : "standard",
        maximumFractionDigits: o.digits != null ? o.digits : (c ? 1 : 0) }).format(+v);
    }
    const unit = (v, u, o) => {
      if (!fin(v)) return "";
      o = o || {};
      return intl("NumberFormat", { style: "unit", unit: u, unitDisplay: o.display || "short",
        maximumFractionDigits: o.digits != null ? o.digits : 1 }).format(+v);
    };
    function bytes(b, o) {
      if (!fin(b)) return "";
      const U = ["byte", "kilobyte", "megabyte", "gigabyte", "terabyte"];
      let v = Math.abs(+b), i = 0;
      while (v >= 1000 && i < U.length - 1) { v /= 1000; i++; }
      o = o || {};
      return unit((+b < 0 ? -v : v), U[i], { digits: o.digits != null ? o.digits : (v < 10 && i ? 1 : 0), display: o.display });
    }
    function clock(sec) {                                       // 83 -> "1:23", 3725 -> "1:02:05"
      if (!fin(sec)) return "";
      let s = Math.max(0, Math.round(+sec));
      const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
      s %= 60;
      return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0");
    }
    const toDate = v => (v instanceof Date ? v : new Date(typeof v === "number" ? (Math.abs(v) < 1e11 ? v * 1000 : v) : v));
    const okDate = d => d instanceof Date && !isNaN(d.getTime());
    const dt = (v, o, def) => { const d = toDate(v); return v != null && v !== "" && okDate(d) ? intl("DateTimeFormat", o || def).format(d) : ""; };
    const date = (v, o) => dt(v, o, { day: "numeric", month: "short", year: "numeric" });
    const time = (v, o) => dt(v, o, { hour: "numeric", minute: "2-digit" });
    const dateTime = (v, o) => dt(v, o, { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });
    function ago(v, empty) {                                    // "just now" / "5 minutes ago" / "3 hours ago" / "4 days ago" / "in 2 hours"
      const d = toDate(v);
      if (v == null || v === "" || v === 0 || !okDate(d)) return empty == null ? "" : empty;
      const s = ((now ? now() : Date.now()) - d.getTime()) / 1000, a = Math.abs(s), sign = s >= 0 ? -1 : 1;
      if (a < 60) return t("fmt.just_now");
      const rt = intl("RelativeTimeFormat", { numeric: "auto" });
      if (a < 3600) return rt.format(sign * Math.round(a / 60), "minute");
      if (a < 48 * 3600) return rt.format(sign * Math.round(a / 3600), "hour");
      if (a < 60 * 86400) return rt.format(sign * Math.round(a / 86400), "day");
      if (a < 730 * 86400) return rt.format(sign * Math.round(a / (30.44 * 86400)), "month");
      return rt.format(sign * Math.round(a / (365.25 * 86400)), "year");
    }
    const list = (arr, type) => { try { return intl("ListFormat", { type: type || "conjunction" }).format((arr || []).map(String)); } catch (e) { return (arr || []).join(", "); } };
    const langName = code => { try { return intl("DisplayNames", { type: "language" }).of(code) || code; } catch (e) { return code; } };

    return { lang, locale, dir: meta.dir, name: meta.name, t, th, tn, has, plural, raw, esc, num, compact, pct, money, unit, bytes,
      clock, date, time, dateTime, ago, list, langName, missing: () => [...missing] };
  }

  if (typeof document === "undefined" || typeof window === "undefined") {   // node (the self-test)
    if (typeof module !== "undefined") module.exports = { create, norm, LANGS };
    return;
  }

  // ================================================== the page ==================================================
  const W = window, D = document, H = D.documentElement;
  if (W.I18N && W.I18N.create) return;                          // loaded twice
  const K_LANG = "yta_lang", K_SUG = "yta_lang_suggested", K_PREV = "yta_lang_preview";
  const TOP = (() => { try { return W.top === W; } catch (e) { return false; } })();
  const store = (s, k, v) => {
    try {
      const st = s === "s" ? W.sessionStorage : W.localStorage;
      if (v === undefined) return st.getItem(k);
      if (v === null) st.removeItem(k); else st.setItem(k, v);
    } catch (e) {}
    return null;
  };
  function getSync(url) {                                       // the page's scripts need the texts before they run
    try {
      const x = new XMLHttpRequest();
      x.open("GET", url, false);
      x.setRequestHeader("Cache-Control", "no-cache");
      x.send(null);
      if (x.status === 200) return JSON.parse(x.responseText);
    } catch (e) {}
    return null;
  }
  const post = body => {
    try { return fetch("/api/settings", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).catch(() => null); }
    catch (e) { return Promise.resolve(null); }
  };

  let q = null;
  try { q = new URLSearchParams(location.search).get("lang"); } catch (e) {}
  if (q != null) store("s", K_PREV, norm(q));                     // ?lang=xx previews it in this tab (frames too); ?lang=auto ends it
  const preview = norm(store("s", K_PREV));
  const srv = getSync("/api/settings");                          // null = a studio from before this setting (or no answer)
  const srvLang = srv && norm(srv.lang), local = norm(store("l", K_LANG));
  const chosen = srvLang || local;
  const lang = preview || chosen || DEF;
  if (srvLang && srvLang !== local) store("l", K_LANG, srvLang);  // the studio's setting wins: the same language in every browser
  if (srv && !srvLang && local && TOP) post({ lang: local });     // chosen before the studio could store it
  const en = getSync("/static/i18n/en.json") || {};
  const dict = lang === DEF ? en : (getSync("/static/i18n/" + lang + ".json") || {});
  const core = create(lang, en, dict);
  const meta = LANGS.find(l => l.code === lang);
  H.lang = lang;
  H.dir = meta.dir;

  // ---- look: the picker, the Arabic font, rtl.css; the page stays hidden until it is translated (no flash of English) ----
  const head = D.head || H;

  // ---- the studio's LOOK (2026-11-09): "night" = the GTA 6 Farm's colours on every page (app/static/theme.css - the default),
  // "classic" = the look before. The studio's setting (GET /api/settings "look") wins, then this browser's choice. The GTA 6 Farm
  // has its own (<html data-own-look>); a page inside the Ideation frame lets the frame's sky show through (data-framed).
  const K_LOOK = "yta_look", LOOKS = ["night", "classic"], DEF_LOOK = (srv && srv.look_default) || "night";
  const normLook = v => (LOOKS.indexOf(v) >= 0 ? v : null);
  const srvLook = srv && normLook(srv.look), localLook = normLook(store("l", K_LOOK));
  let look = srvLook || localLook || DEF_LOOK;
  if (srvLook && srvLook !== localLook) store("l", K_LOOK, srvLook);
  if (srv && !srvLook && localLook && TOP) post({ look: localLook });   // chosen before the studio could store it
  const OWN_LOOK = H.hasAttribute("data-own-look");
  if (!OWN_LOOK) {
    H.setAttribute("data-look", look);
    if (!TOP) H.setAttribute("data-framed", "");
    if (!D.getElementById("yta-look")) {
      const l = D.createElement("link");
      l.rel = "stylesheet"; l.href = "/static/theme.css"; l.id = "yta-look";
      l.setAttribute("blocking", "render");                    // (no flash of the other look while it loads)
      head.appendChild(l);
    }
  }
  function setLook(v) {
    v = normLook(v) || DEF_LOOK;
    look = v;
    if (!OWN_LOOK) H.setAttribute("data-look", v);
    store("l", K_LOOK, v);                                       // other tabs and the Ideation frame switch at once (storage event)
    post({ look: v });
  }
  W.addEventListener("storage", e => {
    if (e.key !== K_LOOK || OWN_LOOK) return;
    const v = normLook(e.newValue);
    if (v && v !== look) { look = v; H.setAttribute("data-look", v); }
  });
  let cssWait = null;
  if (meta.dir === "rtl") {
    const l = D.createElement("link");
    l.rel = "stylesheet"; l.href = "/static/rtl.css"; l.id = "i18n-rtl";
    cssWait = new Promise(r => { l.onload = l.onerror = r; setTimeout(r, 1500); });
    head.appendChild(l);
  }
  if (lang === "ar") {                                          // Windows' Segoe UI has Arabic; elsewhere Noto Sans Arabic (Google Fonts, Arabic letters only)
    const pc = D.createElement("link"); pc.rel = "preconnect"; pc.href = "https://fonts.gstatic.com"; pc.crossOrigin = "";
    const f = D.createElement("link"); f.rel = "stylesheet";
    f.href = "https://fonts.googleapis.com/css2?family=Noto+Sans+Arabic:wght@400..800&display=swap";
    head.appendChild(pc); head.appendChild(f);
  }
  const css = D.createElement("style");
  css.id = "i18n-css";
  css.textContent = `html.i18n-wait body{visibility:hidden}
  html[lang="ar"]{--yta-font:"Segoe UI",system-ui,"Noto Sans Arabic","Geeza Pro",Tahoma,sans-serif}
  html[lang="ar"] body,html[lang="ar"] button,html[lang="ar"] input,html[lang="ar"] select,html[lang="ar"] textarea,
  html[lang="ar"] :is(.askbox,#tabsPanel,#apBellP,#apTrk,#suBar,#ugBar,#wnBox,#langPanel,#langTip){font-family:var(--yta-font)}
  #langBtn{flex:none;display:inline-flex;align-items:center;gap:6px;margin-inline-start:6px;height:34px;background:transparent;border:1px solid var(--line,#252b3a);
    color:var(--mut,#8f99ad);border-radius:10px;padding:0 10px;font:700 13px/1 "Segoe UI",system-ui,sans-serif;cursor:pointer;white-space:nowrap}
  #langBtn.push{margin-inline-start:auto}
  #langBtn:hover,#langBtn[aria-expanded="true"]{color:var(--tx,#f2f4f9);border-color:var(--mut,#8f99ad)}
  #langBtn:focus-visible,#langPanel button:focus-visible,#langTip button:focus-visible{outline:2px solid var(--acc,#ffd23f);outline-offset:2px}
  #langBtn svg{width:16px;height:16px;flex:none}
  #langPanel,#langTip{position:absolute;z-index:61;width:260px;background:var(--panel,#10131b);border:1px solid var(--line,#252b3a);border-radius:14px;padding:14px;
    box-shadow:0 18px 50px rgba(0,0,0,.55);color:var(--tx,#f2f4f9);font:14px/1.45 "Segoe UI",system-ui,sans-serif;display:flex;flex-direction:column;gap:4px}
  #langPanel .sub,#langTip .sub{color:var(--mut,#8f99ad);font-size:12.5px;margin-bottom:6px}
  #langPanel button.l{display:flex;align-items:center;gap:8px;width:100%;text-align:start;background:transparent;border:1px solid transparent;color:var(--tx,#f2f4f9);
    border-radius:10px;padding:8px 10px;font-weight:600;font-size:14.5px;line-height:1.3;font-family:inherit;cursor:pointer}
  #langPanel button.l:hover{background:var(--panel2,#161a25);border-color:var(--line,#252b3a)}
  #langPanel button.l[aria-pressed="true"]{border-color:var(--acc,#ffd23f);background:var(--panel2,#161a25)}
  #langPanel button.l i{margin-inline-start:auto;font-style:normal;color:var(--acc,#ffd23f)}
  #langPanel .warn{color:#ffcf5a;font-size:13px;margin:4px 0 8px}
  #langPanel b.lk{margin-top:10px;padding-top:10px;border-top:1px solid var(--line,#252b3a)}
  #langPanel .looks{display:flex;gap:6px;margin-top:4px}
  #langPanel .looks button{flex:1 1 0;border-radius:10px;padding:8px 10px;font-weight:700;font-size:13.5px;line-height:1.2;font-family:inherit;cursor:pointer;border:1px solid var(--line,#252b3a);
    background:var(--panel2,#161a25);color:var(--tx,#f2f4f9)}
  #langPanel .looks button[aria-pressed="true"]{border-color:var(--acc,#ffd23f)}
  #langPanel .row,#langTip .row{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
  #langPanel .row button,#langTip .row button{flex:1 1 auto;border-radius:10px;padding:8px 12px;font-weight:700;font-size:13.5px;line-height:1.2;font-family:inherit;cursor:pointer;border:1px solid var(--line,#252b3a);background:var(--panel2,#161a25);color:var(--tx,#f2f4f9)}
  #langPanel .row button.go,#langTip .row button.go{background:var(--acc,#ffd23f);border-color:var(--acc,#ffd23f);color:#1b1400}
  #langTip b{font-size:15px}
  #langBar{position:fixed;inset-inline:16px;bottom:16px;z-index:2147482000;display:flex;align-items:center;gap:12px;flex-wrap:wrap;max-width:560px;margin-inline:auto;
    background:#2b2307;border:1px solid #6d5a12;color:#fff4cc;border-radius:14px;padding:10px 14px;font:14px/1.4 "Segoe UI",system-ui,sans-serif;box-shadow:0 12px 40px rgba(0,0,0,.5)}
  #langBar span{flex:1 1 220px} #langBar button{font-weight:700;font-size:13.5px;line-height:1;font-family:inherit;border:0;border-radius:10px;padding:8px 12px;cursor:pointer;background:var(--acc,#ffd23f);color:#1b1400}
  #langBar button.x{background:transparent;color:#d8cfa6;font-size:18px;padding:4px 8px}`;
  head.appendChild(css);
  if (lang !== DEF) H.classList.add("i18n-wait");
  const reveal = () => H.classList.remove("i18n-wait");
  setTimeout(reveal, 2500);                                     // never a blank page, whatever happens

  // ---- translate data-i18n* (the parser's nodes as they arrive, later inserts too) ----
  function one(el) {
    let p = null;
    const ps = el.getAttribute("data-i18n-params");
    if (ps) { try { p = JSON.parse(ps); } catch (e) {} }
    const k = el.getAttribute("data-i18n");
    if (k) { const s = core.t(k, p); if (el.textContent !== s) el.textContent = s; }
    const kh = el.getAttribute("data-i18n-html");
    if (kh) { const s = core.th(kh, p); if (el.innerHTML !== s) el.innerHTML = s; }
    for (const a of ATTRS) {
      const ka = el.getAttribute("data-i18n-" + a);
      if (ka) { const s = core.t(ka, p); if (el.getAttribute(a) !== s) el.setAttribute(a, s); }
    }
  }
  function apply(root) {
    root = root || D.documentElement;
    if (root.nodeType !== 1 && root.nodeType !== 9 && root.nodeType !== 11) return root;
    if (root.nodeType === 1 && root.matches(SEL)) one(root);
    if (root.querySelectorAll) root.querySelectorAll(SEL).forEach(one);
    return root;
  }
  try {
    new MutationObserver(recs => {
      // while the HTML is still being parsed an element can arrive before its own text (the parser is between two network
      // chunks): translating it then left the English that followed next to the translation. ready() translates the whole
      // page at DOMContentLoaded (the page stays hidden until then), so nodes added while loading wait for it.
      if (D.readyState === "loading") return;
      for (const r of recs) for (const n of r.addedNodes) if (n.nodeType === 1 && (n.firstElementChild || n.hasAttributes())) apply(n);
    }).observe(H, { childList: true, subtree: true });
  } catch (e) {}

  // ---- what the member typed (a language change reloads the page: ask first when text would be lost) ----
  const typedEls = new Set();
  D.addEventListener("input", e => {
    const el = e.target;
    if (el && (el.tagName === "TEXTAREA" || el.tagName === "INPUT" || el.isContentEditable)) typedEls.add(el);
  }, true);
  function typedHere() {
    for (const el of typedEls) {
      if (!el.isConnected) continue;
      if (el.isContentEditable ? el.textContent.trim() : (el.value || "").trim() && el.value !== el.defaultValue) return true;
    }
    return false;
  }
  function typed() {
    if (typedHere()) return true;
    for (const f of D.querySelectorAll("iframe")) {
      try { const w = f.contentWindow; if (w && w.I18N && w.I18N.typed && w.I18N.typed()) return true; } catch (e) {}
    }
    return false;
  }
  function reloadTop() {
    let w = W;
    try { if (!TOP && W.top.location.origin === location.origin) w = W.top; } catch (e) {}
    try {
      const u = new URL(w.location.href);
      if (u.searchParams.has("lang")) { u.searchParams.delete("lang"); w.location.replace(u.toString()); return; }
    } catch (e) {}
    w.location.reload();
  }
  async function setLang(code) {
    code = norm(code) || DEF;
    store("l", K_LANG, code);
    store("l", K_SUG, "1");
    store("s", K_PREV, null);
    await post({ lang: code, lang_suggested: true });
    reloadTop();
  }

  // ---- the picker (page header: next to ⚙ Tabs and the bell) ----
  const GLOBE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">' +
    '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.9 5.6 3.9 9s-1.3 6.4-3.9 9c-2.6-2.6-3.9-5.6-3.9-9S9.4 5.6 12 3z"/></svg>';
  const short = c => c.split("-")[0].toUpperCase();
  function place(p, btn) {                                      // under the button, its end edge under the button's end, always on screen
    const r = btn.getBoundingClientRect(), w = p.offsetWidth;
    p.style.top = (r.bottom + 8 + W.scrollY) + "px";
    const x = meta.dir === "rtl" ? r.left : r.right - w;
    p.style.left = Math.max(12, Math.min(x, W.innerWidth - w - 12)) + W.scrollX + "px";
  }
  function closeAll() {
    for (const id of ["langPanel", "langTip"]) { const e = D.getElementById(id); if (e) e.remove(); }
    const b = D.getElementById("langBtn");
    if (b) b.setAttribute("aria-expanded", "false");
  }
  function outside(p, btn, onClose) {
    const off = e => {
      if (!p.isConnected) { D.removeEventListener("click", off, true); D.removeEventListener("keydown", key, true); return; }
      if (!p.contains(e.target) && !btn.contains(e.target)) { done(); }
    };
    const key = e => { if (e.key === "Escape" && p.isConnected) { e.preventDefault(); done(); btn.focus(); } };
    function done() { D.removeEventListener("click", off, true); D.removeEventListener("keydown", key, true); p.remove(); closeAll(); if (onClose) onClose(); }
    setTimeout(() => { D.addEventListener("click", off, true); D.addEventListener("keydown", key, true); }, 0);
  }
  function panel(btn) {
    if (D.getElementById("langPanel")) { closeAll(); return; }
    closeAll();
    const p = D.createElement("div");
    p.id = "langPanel"; p.setAttribute("role", "dialog"); p.setAttribute("aria-label", core.t("lang.title"));
    const list = () => `<b>${core.th("lang.title")}</b><span class="sub">${core.th("lang.sub")}</span>` +
      LANGS.map(l => `<button type="button" class="l" data-l="${l.code}" lang="${l.code}" dir="${l.dir}" aria-pressed="${l.code === lang}">` +
        `<span>${esc(l.name)}</span>${l.code === lang ? '<i aria-hidden="true">✓</i>' : ""}</button>`).join("") +
      `<b class="lk">${core.th("look.title")}</b><div class="looks" role="group" aria-label="${core.th("look.title")}">` +
      `<button type="button" data-look="night" aria-pressed="${look === "night"}">${core.th("look.night")}</button>` +
      `<button type="button" data-look="classic" aria-pressed="${look === "classic"}">${core.th("look.classic")}</button></div>`;
    p.innerHTML = list();
    D.body.appendChild(p);
    place(p, btn);
    btn.setAttribute("aria-expanded", "true");
    const cur = p.querySelector('[aria-pressed="true"]');
    if (cur) cur.focus({ preventScroll: true });
    p.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.look) {                                        // the look changes at once - no reload, nothing lost
        setLook(b.dataset.look);
        p.innerHTML = list(); place(p, btn);
        const now = p.querySelector('.looks [aria-pressed="true"]');
        if (now) now.focus({ preventScroll: true });
        return;
      }
      if (b.dataset.l) {
        const c = b.dataset.l;
        if (c === lang && !preview) { closeAll(); btn.focus(); return; }
        if (!typed()) { setLang(c); return; }
        p.innerHTML = `<b>${esc(LANGS.find(l => l.code === c).name)}</b><p class="warn">${core.th("lang.reload_warn")}</p>` +
          `<div class="row"><button type="button" class="go" data-go="${c}">${core.th("lang.reload_ok")}</button>` +
          `<button type="button" data-back="1">${core.th("common.cancel")}</button></div>`;
        p.querySelector(".go").focus({ preventScroll: true });
      } else if (b.dataset.go) setLang(b.dataset.go);
      else if (b.dataset.back) { p.innerHTML = list(); place(p, btn); }
    });
    p.addEventListener("keydown", e => {                         // arrow keys move through the languages
      if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
      const bs = [...p.querySelectorAll("button.l")], i = bs.indexOf(D.activeElement);
      if (i < 0) return;
      e.preventDefault();
      bs[(i + (e.key === "ArrowDown" ? 1 : bs.length - 1)) % bs.length].focus();
    });
    outside(p, btn);
  }
  function picker() {
    const hd = D.querySelector("body>header");
    if (!hd || D.getElementById("langBtn")) return null;
    const b = D.createElement("button");
    b.id = "langBtn"; b.type = "button";
    b.setAttribute("aria-haspopup", "dialog"); b.setAttribute("aria-expanded", "false");
    b.title = core.t("lang.button");
    b.setAttribute("aria-label", core.t("lang.button_aria", { name: meta.name }));
    b.innerHTML = GLOBE + `<span class="c" lang="${lang}">${short(lang)}</span>`;
    const ref = D.getElementById("apTrk") || D.getElementById("apBell");
    if (ref && ref.parentNode === hd) hd.insertBefore(b, ref); else hd.appendChild(b);
    if (!hd.querySelector("nav,.navw")) b.classList.add("push");
    b.addEventListener("click", e => { e.stopPropagation(); panel(b); });
    return b;
  }

  // ---- the browser's language, suggested ONCE (only when that language is translated) ----
  function suggest(btn) {
    if (!TOP || !btn || preview || chosen || store("l", K_SUG) || (srv && srv.lang_suggested)) return;
    const c = norm((navigator.languages && navigator.languages[0]) || navigator.language);
    if (!c || c === DEF) return;
    fetch("/static/i18n/" + c + ".json", { cache: "no-cache" }).then(r => (r.ok ? r.json() : {})).catch(() => ({})).then(d => {
      const keys = Object.keys(en);
      if (!keys.length || keys.filter(k => own(d, k)).length < keys.length * 0.5) return;   // not translated yet
      if (D.getElementById("langPanel") || D.getElementById("langTip")) return;
      const c2 = create(c, en, d), m2 = LANGS.find(l => l.code === c);
      const tip = D.createElement("div");
      tip.id = "langTip"; tip.setAttribute("role", "dialog"); tip.lang = c; tip.dir = m2.dir;
      tip.innerHTML = `<b>${c2.th("lang.suggest", { name: m2.name })}</b>` +
        `<div class="row"><button type="button" class="go">${c2.th("lang.suggest_yes", { name: m2.name })}</button>` +
        `<button type="button" class="no">${c2.th("lang.suggest_no")}</button></div>`;
      D.body.appendChild(tip);
      place(tip, btn);
      store("l", K_SUG, "1");                                   // shown once: never again, whatever the member clicks
      post({ lang_suggested: true });
      tip.querySelector(".go").onclick = () => { tip.remove(); setLang(c); };
      tip.querySelector(".no").onclick = () => { tip.remove(); btn.focus(); };
      outside(tip, btn);
    });
  }

  // ---- another tab changed the language: offer a reload here (never reload by itself: text could be lost) ----
  W.addEventListener("storage", e => {
    if (e.key !== K_LANG || !TOP || preview) return;
    const c = norm(e.newValue);
    if (!c || c === lang || D.getElementById("langBar")) return;
    const bar = D.createElement("div");
    bar.id = "langBar"; bar.setAttribute("role", "status");
    bar.innerHTML = `<span>${core.th("lang.changed", { name: LANGS.find(l => l.code === c).name })}</span>` +
      `<button type="button" class="go">${core.th("common.reload")}</button><button type="button" class="x" aria-label="${core.th("common.close")}">&times;</button>`;
    D.body.appendChild(bar);
    bar.querySelector(".go").onclick = () => location.reload();
    bar.querySelector(".x").onclick = () => bar.remove();
  });

  function ready() {
    apply(D.documentElement);
    const b = picker();
    (cssWait || Promise.resolve()).then(reveal);
    if (b) setTimeout(() => suggest(b), 1200);
  }
  if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", ready); else ready();
  W.addEventListener("load", reveal);

  G.I18N = Object.assign(core, { create, norm, langs: LANGS, apply, set: setLang, typed: typedHere, preview: !!preview, chosen: !!chosen,
                               look: () => look, setLook });
  G.t = core.t;
  G.th = core.th;
  G.tn = core.tn;
})(typeof window !== "undefined" ? window : globalThis);
