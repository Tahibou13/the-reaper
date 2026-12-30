// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* navmore.js - the "More" button of the studio's tab bar (home page, Ideation, GTA 6 Farm).
   Papa Tahibou TALL, 2026-11-09: "we have too many tabs - every other tab not related to youtube faceless should be on another button, the tool
   should be clean and easy to use". The bar keeps the faceless YouTube tools; every nav item marked data-more (Clipping Farm, Head
   Cast Studio, Instagram styles) moves into one small menu under a More button at the end of the bar. The items keep their id,
   data-f, onclick / href and classes, so page('pod'), links like /#head and ⚙ Tabs (tabs.js) work as before.
   The More button lights up while one of them is the open page and leaves the bar when ⚙ Tabs hid all of them.
   A disclosure menu (no role=menu): the button says expanded / collapsed, Tab walks into the open menu (it sits right after the
   tab bar), the arrow keys move between its items, Escape closes it and gives the focus back to the button.
   Texts: nav.more, nav.more_title, nav.more_hint.<data-f> (app/static/i18n/*.json, 7 languages). Without this script the items
   simply stay in the bar. */
(function () {
  "use strict";
  const nav = document.getElementById("nav");
  if (!nav || document.getElementById("tMore")) return;
  const items = [...nav.querySelectorAll("[data-more]")];
  if (!items.length) return;
  const host = nav.parentElement;                                   // .navw: outside the nav's own scroll box (no clipping)

  const css = document.createElement("style");
  css.id = "navMoreCss";
  css.textContent = `
  #tMore{flex:none;display:inline-flex;align-items:center;gap:6px;white-space:nowrap;background:transparent;color:var(--mut,#8f99ad);
    border:1px solid transparent;border-radius:999px;padding:8px 14px 8px 16px;font:inherit;font-weight:700;cursor:pointer}
  #tMore:hover,#tMore[aria-expanded=true]{color:var(--tx,#f2f4f9)}
  #tMore.on,#tMore[aria-expanded=true]{color:var(--tx,#f2f4f9);border-color:var(--line,#252b3a);background:var(--panel,#10131b)}
  #tMore:focus-visible{outline:2px solid var(--cyan,#3ad7ff);outline-offset:2px}
  #tMore svg{width:12px;height:12px;flex:none;transition:transform .15s}
  #tMore[aria-expanded=true] svg{transform:rotate(180deg)}
  #tMore[hidden]{display:none!important}
  #navMoreMenu{position:absolute;z-index:60;width:max-content;min-width:230px;max-width:min(330px,calc(100vw - 24px));box-sizing:border-box;
    padding:6px;display:flex;flex-direction:column;gap:2px;background:var(--panel,#10131b);border:1px solid var(--line,#252b3a);
    border-radius:14px;box-shadow:0 18px 50px rgba(0,0,0,.55);font-size:14px;line-height:1.35;text-align:start}
  #navMoreMenu[hidden]{display:none}
  #navMoreMenu>[data-f]{display:block;width:100%;box-sizing:border-box;margin:0;text-align:start;white-space:normal;background:transparent;
    border:1px solid transparent;border-radius:10px;padding:9px 12px;color:var(--tx,#f2f4f9);text-decoration:none;font:inherit;font-weight:700;
    cursor:pointer;box-shadow:none}
  #navMoreMenu>[data-f]:hover{background:var(--panel2,#161a25);border-color:var(--line,#252b3a)}
  #navMoreMenu>[data-f]:focus-visible{outline:2px solid var(--cyan,#3ad7ff);outline-offset:-2px;background:var(--panel2,#161a25)}
  #navMoreMenu>[data-f].on{border-color:var(--acc,#ffd23f);background:var(--panel2,#161a25)}
  #navMoreMenu small{display:block;margin-top:2px;font-weight:500;font-size:12.5px;color:var(--mut,#8f99ad)}
  #navMoreMenu .nb,#navMoreMenu .hot{font-style:normal;margin-inline-start:6px;font-size:10px;font-weight:900;letter-spacing:.06em;
    background:#ff4f6a;color:#fff;border-radius:999px;padding:1px 7px;vertical-align:1px}
  #navMoreMenu .tab-off{display:none!important}
  @media(prefers-reduced-motion:reduce){#tMore svg{transition:none}}`;
  document.head.appendChild(css);

  const btn = document.createElement("button");
  btn.type = "button"; btn.id = "tMore";
  btn.setAttribute("aria-expanded", "false");
  btn.setAttribute("aria-controls", "navMoreMenu");
  btn.title = t("nav.more_title");
  btn.innerHTML = `<span>${th("nav.more")}</span><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  nav.appendChild(btn);

  const menu = document.createElement("div");
  menu.id = "navMoreMenu"; menu.hidden = true;
  menu.setAttribute("aria-label", t("nav.more_title"));
  for (const el of items) {
    const f = el.dataset.f;                                         // a one-line hint under each name (nav.more_hint.shorts / stick / doc3d / pod / head / ig)
    if (I18N.has(`nav.more_hint.${f}`)) { const s = document.createElement("small"); s.textContent = t(`nav.more_hint.${f}`); el.appendChild(s); }
    menu.appendChild(el);
  }
  host.appendChild(menu);

  const shown = () => items.filter(el => !el.classList.contains("tab-off") && el.style.display !== "none");
  let open = false;
  function place() {
    const r = btn.getBoundingClientRect(), op = menu.offsetParent || document.documentElement, o = op.getBoundingClientRect();
    const vw = document.documentElement.clientWidth, w = menu.offsetWidth, M = 12;
    const rtl = getComputedStyle(btn).direction === "rtl";
    const x = Math.max(M, Math.min(rtl ? r.right - w : r.left, vw - w - M));    // under the button, always fully on screen
    menu.style.left = Math.round(x - o.left - op.clientLeft) + "px";
    menu.style.top = Math.round(r.bottom + 6 - o.top - op.clientTop) + "px";
  }
  function show(focusFirst) {
    if (open || !shown().length) return;
    open = true; menu.hidden = false; btn.setAttribute("aria-expanded", "true");
    place();
    if (focusFirst) { const f = shown()[0]; if (f) f.focus(); }
    setTimeout(() => { if (open) document.addEventListener("click", outside, true); }, 0);
    addEventListener("resize", close); addEventListener("blur", close);         // blur: a click into the Ideation step frame
    nav.addEventListener("scroll", follow, { passive: true });
    document.addEventListener("keydown", onKey, true);
  }
  function hide(back) {
    if (!open) return;
    open = false; menu.hidden = true; btn.setAttribute("aria-expanded", "false");
    document.removeEventListener("click", outside, true);
    removeEventListener("resize", close); removeEventListener("blur", close); nav.removeEventListener("scroll", follow);
    document.removeEventListener("keydown", onKey, true);
    if (back) try { btn.focus({ preventScroll: true }); } catch (e) {}
  }
  function close() { hide(false); }
  function follow() {                                               // the bar slides (its arrows, a smooth scroll, a tap that brings
    if (!open) return;                                              // the button into view): the menu stays under the button and
    const r = btn.getBoundingClientRect(), n = nav.getBoundingClientRect();   // closes only once the button left the bar's view
    if (r.right <= n.left + 1 || r.left >= n.right - 1) hide(false); else place();
  }
  function outside(e) { if (!menu.contains(e.target) && !btn.contains(e.target)) hide(false); }
  function onKey(e) {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); hide(true); return; }
    const v = shown(), a = document.activeElement, i = v.indexOf(a);
    if ((e.key === "ArrowDown" || e.key === "ArrowUp") && (i >= 0 || a === btn) && v.length) {
      e.preventDefault();
      const n = e.key === "ArrowDown" ? (i + 1) % v.length : (i <= 0 ? v.length - 1 : i - 1);
      v[n].focus();
      return;
    }
    if (e.key === "Tab" && !e.shiftKey && i === v.length - 1) hide(false);      // tabbing past the last item closes it
  }
  btn.addEventListener("click", e => { if (open) hide(false); else show(e.detail === 0); });   // keyboard: focus the first item
  // (no stopPropagation: the click goes on to the ⚙ Tabs / bell panels, which close; outside() ignores this button)
  menu.addEventListener("click", e => { if (e.target.closest("[data-f]")) hide(menu.contains(document.activeElement)); });   // keyboard: back on More
  menu.addEventListener("focusout", e => { if (open && e.relatedTarget && !menu.contains(e.relatedTarget) && e.relatedTarget !== btn) hide(false); });

  function reveal() {                                   // More is the bar's last item: slide the bar to its very end. The scroll arrows
    const go = () => {                                  // change the bar's width while it slides (the left one shows up), which moves
      const rtl = getComputedStyle(nav).direction === "rtl", x = rtl ? -nav.scrollWidth : nav.scrollWidth;   // the end: aim again
      try { nav.scrollTo({ left: x }); } catch (e) { nav.scrollLeft = x; }                                  // once they settled
    };
    go(); setTimeout(go, 500); setTimeout(go, 1100);
  }
  let wasOn = false;
  function sync() {
    const cur = items.some(el => el.classList.contains("on"));
    btn.classList.toggle("on", cur);
    if (cur && !wasOn) reveal();                                    // one of its tools opened (a link, the deck, page()): More shows
    wasOn = cur;
    if (cur) btn.setAttribute("aria-current", "page"); else btn.removeAttribute("aria-current");
    btn.hidden = !shown().length;
    if (btn.hidden) hide(false);
    if (window.navArrows) try { window.navArrows(); } catch (e) {}
  }
  if (window.MutationObserver) new MutationObserver(sync).observe(menu, { subtree: true, attributes: true, attributeFilter: ["class"] });
  sync();
  window.NavMore = { sync, reveal, open: () => show(false), close };
})();
