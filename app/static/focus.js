// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* focus.js - Claude shows the member the exact spot on the studio page (the chat-first plan, 2026-11-23, lane A; the owner: "on the
   claude chat we see the exact reaper section we had to click on"). Claude opens the page next to the chat at a named place
   (app/places.py - python -m app.open --pane --at <place> prints its PANE url) whose hash ENDS with "&focus=<name>", or is only
   "#focus=<name>", and this script draws a ring with a small "Claude: here" label around the page's [data-focus="<name>"]:
     /#cat&focus=send   /#style:caprae&focus=style:caprae   /#vids:<slug>&focus=video:<slug>   /#gemini&focus=gemini-key
     /ideation#scripts&focus=script-topic   /gta6#footage&focus=gameplay-link   /addons#focus=addons-market
   <name> = [A-Za-z0-9:._-]{1,80}, URL-decoded. Never ?focus=: a query change reloads the page and loses a picked voice-over file or
   a pasted script - a hash never reloads it.

   LOAD IT right after i18n.js in every page's <head>, before every other script:
       <script src="/static/i18n.js"></script>
       <script src="/static/focus.js"></script>
   At load it takes the focus part off the address (history.replaceState) and keeps the name, so the page's own router reads a clean
   hash; its hashchange listener is registered before the page's own (listeners run in the order they were added), so it strips first
   there too. Every router reads location.hash (index.html, ideation.html, gta6.html) - keep it that way.

   FocusRing.show(name) waits up to 10 s for the anchor (cards draw after their fetch), looking every 250 ms. Of every
   [data-focus="<name>"] it rings the first one shown on the page now (a copy in a hidden tab or a folded list is skipped), else the
   first [data-focus-alt~="<name>"] (the switch that shows it: HOME's Script -> AI voice tab while the script box is hidden). It opens
   the closed <details> around it, slides the tab bar to More when its tab sits there (navmore.js) and scrolls it into the middle -
   none of that while the member types in a field of this page (a field that has the focus, in a window that has it): what they type
   in never moves. The ring follows its anchor (scrolls, resizes, a list drawn again = the new card), pulses 3 times (steady with
   prefers-reduced-motion) and goes away on a click or a key inside the anchor, on Escape or after 15 s - one ring at a time. A screen
   reader hears one polite line: focus.live with the anchor's own label.
   It NEVER clicks, focuses, fills or submits anything (the member does that) and never throws. An anchor still missing after 10 s
   = one console.info line, nothing else.
   window.FocusRing = {show(name), clear(), handoff(fn), took()}: took() = the hashchange being handled carried a focus part (Ideation
   then keeps its step as it is, never reloaded); handoff(fn) = the names of this page's address go to fn instead of a ring
   here (the Ideation tab hands them to its step's frame). Colours: the accent token with its classic fallback (--yta-ring; the Night
   look's rule is in theme.css; the GTA 6 Farm keeps its own look). Texts: focus.here, focus.live, focus.live_none
   (app/static/i18n/*.json, 7 languages). The places and their anchors: app/places.py. Check: python tools/focus_places_selftest.py */
(function (G) {
  "use strict";
  const NAME = /^[A-Za-z0-9:._-]{1,80}$/;
  const PART = /(?:^|&)focus=([^&]*)$/;

  /* the focus part of a hash: "#cat&focus=send" -> {hash: "#cat", name: "send"}, "#focus=x" -> {hash: "", name: "x"}; a hash without
     one -> {hash: as it was, name: null, had: false}; a part with a bad name is taken off too (name null): the router never sees it */
  function split(hash) {
    const h = String(hash == null ? "" : hash), body = h.charAt(0) === "#" ? h.slice(1) : h, m = PART.exec(body);
    if (!m) return { hash: h, name: null, had: false };
    let name = null;
    try { name = decodeURIComponent(m[1]); } catch (e) { name = null; }
    if (name !== null && !NAME.test(name)) name = null;
    const rest = body.slice(0, m.index);
    return { hash: rest ? "#" + rest : "", name: name, had: true };
  }

  if (typeof document === "undefined" || typeof window === "undefined") {   // node (tools/focus_places_selftest.py)
    if (typeof module !== "undefined") module.exports = { split: split, NAME: NAME };
    return;
  }
  const W = window, D = document;
  if (W.FocusRing) return;                                                  // loaded twice
  const POLL = 250, WAIT = 10000, LIFE = 15000, SETTLE = 250, PAD = 5;
  let R = null, seq = 0, via = null, hadAt = 0;                            // R = the ring shown now; hadAt = when the address last
  //                                                                           carried a focus part (took())

  /* the address without its focus part (a reload / the Back button never brings the ring back) -> the name, or null */
  function take() {
    try {
      const s = split(W.location.hash);
      if (!s.had) return null;
      hadAt = Date.now();
      W.history.replaceState(W.history.state, "", W.location.pathname + W.location.search + s.hash);
      return s.name;
    } catch (e) { return null; }
  }

  /* the member types on this page: a field has the focus in a window that has it (the Claude app's chat next to the pane = no) */
  function typing() {
    try {
      const a = D.activeElement;
      if (!a || !(/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) || a.isContentEditable)) return false;
      return typeof D.hasFocus !== "function" || D.hasFocus();
    } catch (e) { return false; }
  }
  function shown(el) {
    try {
      if (!el || !el.isConnected || !el.getClientRects().length) return false;
      return !W.getComputedStyle || W.getComputedStyle(el).visibility !== "hidden";
    } catch (e) { return false; }
  }
  /* the closed <details> around el (never the one whose own summary holds it): opened, outermost first, when the outermost one is
     shown on the page (a box in another tab stays as it is) -> true when it opened */
  function unfold(el) {
    const ds = [];
    for (let p = el.parentElement; p; p = p.parentElement) {
      if (p.localName !== "details" || p.open) continue;
      const s = p.querySelector(":scope>summary");
      if (!(s && s.contains(el))) ds.push(p);
    }
    if (!ds.length || !shown(ds[ds.length - 1])) return false;
    for (let i = ds.length - 1; i >= 0; i--) ds[i].open = true;
    return true;
  }
  /* the tab bar's More menu holds the anchor (a tab under More): the More button, the bar slid to it */
  function underMore(el, move) {
    const menu = D.getElementById("navMoreMenu"), more = D.getElementById("tMore");
    if (!menu || !more || !menu.contains(el) || !shown(more)) return null;
    if (move && W.NavMore && W.NavMore.reveal) W.NavMore.reveal();
    return more;
  }
  /* HOME's page whose own tab sits under More (#pPod <-> #tPod, #pHead <-> #tHead): the bar slides to More, as page() does */
  function moreTab(el) {
    const menu = D.getElementById("navMoreMenu");
    if (!menu || !W.NavMore || !W.NavMore.reveal) return;
    for (let p = el; p && p !== D.body; p = p.parentElement) {
      if (!p.id || !/^p[A-Z]/.test(p.id)) continue;
      const tb = D.getElementById("t" + p.id.slice(1));
      if (!tb) continue;                                                  // (a wrapper like #pUpW: its page is further up)
      if (menu.contains(tb)) W.NavMore.reveal();
      return;
    }
  }
  /* the anchor to ring now: the first [data-focus=name] shown (after its folded boxes opened, when the page may move), else the
     More button over it, else the first [data-focus-alt~=name] shown; null = not on the page (yet) */
  function locate(name, move) {
    const prim = [...D.querySelectorAll('[data-focus="' + name + '"]')];    // (name = NAME: no quote, no backslash)
    for (const el of prim) if (shown(el)) return el;
    for (const el of prim) { const m = underMore(el, move); if (m) return m; }
    if (move) for (const el of prim) if (unfold(el) && shown(el)) return el;
    for (const el of D.querySelectorAll('[data-focus-alt~="' + name + '"]')) if (shown(el)) return el;
    return null;
  }

  function reduced() { try { return !!(W.matchMedia && W.matchMedia("(prefers-reduced-motion: reduce)").matches); } catch (e) { return false; } }
  function inView(el) {
    try {
      const r = el.getBoundingClientRect(), h = W.innerHeight || D.documentElement.clientHeight;
      return r.height > h ? r.top < h * 0.4 && r.bottom > h * 0.6 : r.top >= 0 && r.bottom <= h;
    } catch (e) { return true; }
  }
  function scrollTo(el) {
    try { el.scrollIntoView({ block: "center", inline: "nearest", behavior: reduced() ? "auto" : "smooth" }); }
    catch (e) { try { el.scrollIntoView(); } catch (e2) {} }
  }
  /* the anchor's own words for a screen reader: aria-label, its <label>, the label right before it, a placeholder / title, its heading
     or (not a field) its text - at most 90 characters */
  function labelOf(el) {
    try {
      const field = /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName);
      let s = el.getAttribute("aria-label") || "";
      if (!s && el.labels && el.labels.length) s = el.labels[0].textContent || "";
      if (!s && field) { const p = el.previousElementSibling; if (p && p.localName === "label") s = p.textContent || ""; }
      if (!s) s = el.getAttribute("placeholder") || el.getAttribute("title") || "";
      if (!s && !field) { const h = el.querySelector("h1,h2,h3,h4,h5"); s = (h && h.textContent) || el.textContent || ""; }
      s = s.replace(/\s+/g, " ").trim();
      return s.length > 90 ? s.slice(0, 89).replace(/\s+\S*$/, "") + "…" : s;
    } catch (e) { return ""; }
  }

  function css() {
    if (D.getElementById("yta-focus-css")) return;
    const s = D.createElement("style");
    s.id = "yta-focus-css";
    s.textContent = `#yta-focus{--yta-ring:var(--acc,#ffd23f);position:fixed;z-index:2147482100;pointer-events:none;box-sizing:border-box;margin:0;
    border:3px solid var(--yta-ring);border-radius:12px;box-shadow:0 0 0 4px color-mix(in srgb,var(--yta-ring) 30%,transparent),0 0 24px color-mix(in srgb,var(--yta-ring) 45%,transparent)}
  #yta-focus.pulse{animation:yta-focus-pulse 1.2s ease-in-out 3}
  @keyframes yta-focus-pulse{50%{box-shadow:0 0 0 12px color-mix(in srgb,var(--yta-ring) 12%,transparent),0 0 36px color-mix(in srgb,var(--yta-ring) 70%,transparent)}}
  #yta-focus>b{position:absolute;inset-block-end:calc(100% + 6px);inset-inline-start:-3px;max-width:min(260px,calc(100vw - 24px));overflow:hidden;
    text-overflow:ellipsis;white-space:nowrap;font-weight:700;font-size:12.5px;line-height:1.25;font-family:var(--yta-font,"Segoe UI",system-ui,sans-serif);
    color:#1b1400;background:var(--yta-ring);border-radius:8px;padding:4px 10px;box-shadow:0 4px 14px rgba(0,0,0,.45)}
  #yta-focus.below>b{inset-block-end:auto;inset-block-start:calc(100% + 6px)}
  #yta-focus-live{position:fixed;inset-block-start:0;inset-inline-start:0;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
  @media (prefers-reduced-motion:reduce){#yta-focus.pulse{animation:none}}`;
    (D.head || D.documentElement).appendChild(s);
  }

  /* the ring box over the anchor's rectangle (kept inside the window: nothing overflows a narrow pane); the anchor drawn again (a
     list refreshed) = its new copy; gone from the page = no ring */
  function place(r) {
    let el = r.el;
    if (!shown(el)) {
      const again = locate(r.name, false);
      if (!again) { stop(); return; }
      r.el = el = again;
    }
    const b = el.getBoundingClientRect(), vw = D.documentElement.clientWidth || W.innerWidth || 0;
    const x0 = Math.max(2, b.left - PAD), x1 = vw ? Math.min(vw - 2, b.right + PAD) : b.right + PAD, y0 = b.top - PAD, y1 = b.bottom + PAD;
    const k = [x0, y0, x1, y1].map(Math.round).join(",");
    if (k === r.k) return;
    r.k = k;
    const s = r.box.style;
    s.left = Math.round(x0) + "px"; s.top = Math.round(y0) + "px";
    s.width = Math.max(0, Math.round(x1 - x0)) + "px"; s.height = Math.max(0, Math.round(y1 - y0)) + "px";
    r.box.classList.toggle("below", y0 < 30);                               // no room above it: the label under the ring
  }
  function frame(fn) { return W.requestAnimationFrame ? W.requestAnimationFrame(fn) : W.setTimeout(fn, 50); }
  function loop(r) {
    if (R !== r) return;
    try { place(r); } catch (e) {}
    if (R === r) r.raf = frame(() => loop(r));
  }
  function later(r, fn, ms) {
    r.timers.push(W.setTimeout(() => { if (R === r) try { fn(); } catch (e) {} }, Math.max(0, ms)));
  }

  function ring(name, el, t0, move) {
    css();
    const host = D.body || D.documentElement, box = D.createElement("div"), lab = D.createElement("b"), live = D.createElement("div");
    box.id = "yta-focus"; box.setAttribute("aria-hidden", "true");
    lab.textContent = t("focus.here");
    box.appendChild(lab);
    if (!reduced()) box.classList.add("pulse");
    live.id = "yta-focus-live"; live.setAttribute("role", "status"); live.setAttribute("aria-live", "polite");
    host.appendChild(box); host.appendChild(live);
    const r = R = { name: name, el: el, box: box, live: live, k: "", moved: false, timers: [], raf: 0 };
    loop(r);
    if (move) moreTab(el);
    const what = labelOf(el);
    later(r, () => { live.textContent = what ? t("focus.live", { what: what }) : t("focus.live_none"); }, 150);
    const go = () => { if (!r.moved && !typing() && !inView(r.el)) scrollTo(r.el); };
    const wait = Math.max(0, SETTLE - (Date.now() - t0));                   // (after the page's own short scroll of the same route)
    later(r, go, wait);
    later(r, go, wait + 700);                                               // the page's own scroll took it out of view: once more
    later(r, go, wait + 1600);
    later(r, stop, LIFE);
  }

  /* the ring off, a wait for an anchor ended */
  function stop() {
    seq++;
    const r = R;
    if (!r) return;
    R = null;
    try { if (r.raf && W.cancelAnimationFrame) W.cancelAnimationFrame(r.raf); } catch (e) {}
    r.timers.forEach(x => { try { W.clearTimeout(x); } catch (e) {} });
    try { r.box.remove(); } catch (e) {}
    try { r.live.remove(); } catch (e) {}
  }

  function show(name) {
    try {
      name = String(name == null ? "" : name);
      if (!NAME.test(name)) return false;
      stop();
      const my = seq, t0 = Date.now();
      const tick = () => {
        try {
          if (my !== seq) return;                                           // a newer ring / clear()
          const move = !typing(), el = locate(name, move);
          if (el) { ring(name, el, t0, move); return; }
          if (Date.now() - t0 >= WAIT) { try { console.info("[focus] no anchor on this page now:", name); } catch (e) {} return; }
          W.setTimeout(tick, POLL);
        } catch (e) {}
      };
      tick();
      return true;
    } catch (e) { return false; }
  }
  function deliver(name) {
    if (!name) return;
    if (via) { try { via(name); } catch (e) {} return; }
    show(name);
  }

  try {
    D.addEventListener("pointerdown", e => {
      try { if (R) { if (R.el.contains(e.target)) stop(); else R.moved = true; } } catch (x) {}
    }, true);
    D.addEventListener("keydown", e => {
      try { if (R) { if (e.key === "Escape" || R.el.contains(e.target)) stop(); else R.moved = true; } } catch (x) {}
    }, true);
    const moved = () => { if (R) R.moved = true; };                         // the member scrolls: the page is theirs again
    W.addEventListener("wheel", moved, { capture: true, passive: true });
    W.addEventListener("touchmove", moved, { capture: true, passive: true });
    W.addEventListener("hashchange", () => { const n = take(); if (n) W.setTimeout(() => deliver(n), 0); });   // (before the page's own)
    const first = take();
    if (first) {
      if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", () => deliver(first), { once: true });
      else W.setTimeout(() => deliver(first), 0);
    }
  } catch (e) {}

  G.FocusRing = { show: show, clear: stop, handoff: fn => { via = typeof fn === "function" ? fn : null; },
                   took: () => Date.now() - hadAt < 500 };
})(typeof window !== "undefined" ? window : globalThis);
