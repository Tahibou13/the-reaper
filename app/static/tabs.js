// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* Studio tab toggles (home page + Ideation tab): members switch off the main features they don't use, so the bar stays simple.
   Every nav item carries data-f="<feature>"; the choice lives in this browser (localStorage "yta_tabs_off"); HOME (the first
   tab, data-f="cat") and My videos always stay. A hidden tab still opens from a link (/#reap ...) - it is only taken out of the bar. The tabs that sit under the bar's
   More button (navmore.js: Clipping Farm, Head Cast Studio, Instagram styles) are listed and hidden the same way. */
(function () {
  const KEY = "yta_tabs_off", KEEP = ["cat", "vids"];
  const off = () => { try { return new Set(JSON.parse(localStorage.getItem(KEY) || "[]")); } catch (e) { return new Set(); } };
  const save = s => { try { localStorage.setItem(KEY, JSON.stringify([...s])); } catch (e) {} };
  const items = () => [...document.querySelectorAll("#nav [data-f], #navMoreMenu [data-f]")];
  const label = el => (el.childNodes[0] && el.childNodes[0].textContent || el.textContent).trim();
  function apply() {
    const o = off();
    for (const el of items()) {
      const f = el.dataset.f, hide = o.has(f) && !KEEP.includes(f);
      if (hide) el.dataset.offByUser = "1"; else delete el.dataset.offByUser;
      el.classList.toggle("tab-off", hide);
    }
    if (window.NavMore) try { window.NavMore.sync(); } catch (e) {}      // the More button leaves the bar when all its tabs are off
    if (window.navArrows) try { window.navArrows(); } catch (e) {}
  }
  function panel(btn) {
    let p = document.getElementById("tabsPanel");
    if (p) { p.remove(); return; }
    const o = off();
    p = document.createElement("div"); p.id = "tabsPanel";
    p.innerHTML = `<b>${th("tabs.panel_title")}</b><span class="sub">${th("tabs.panel_sub")}</span>` +
      items().filter(el => getComputedStyle(el).display !== "none" || el.classList.contains("tab-off")).map(el => {
        const f = el.dataset.f, k = KEEP.includes(f);
        return `<label${k ? ' class="keep"' : ""}><input type="checkbox" data-t="${f}"${o.has(f) && !k ? "" : " checked"}${k ? " disabled" : ""}> ${label(el)}${k ? ` <i>${th("tabs.always")}</i>` : ""}</label>`;
      }).join("") + `<button type="button" id="tabsAll">${th("tabs.show_all")}</button>`;
    document.body.appendChild(p);
    const r = btn.getBoundingClientRect(); p.style.top = (r.bottom + 8 + scrollY) + "px";
    const x = getComputedStyle(btn).direction === "rtl" ? r.right - 280 : r.left;     // right to left (Arabic): its right edge under the button's
    p.style.left = Math.max(12, Math.min(x, innerWidth - 292)) + "px";             // under the button, always fully on screen
    p.addEventListener("change", e => { const t = e.target.dataset.t; if (!t) return; const s = off(); e.target.checked ? s.delete(t) : s.add(t); save(s); apply(); });
    p.querySelector("#tabsAll").onclick = () => { save(new Set()); apply(); p.remove(); };
    setTimeout(() => document.addEventListener("click", function close(e) {
      if (!p.contains(e.target) && e.target !== btn) { p.remove(); document.removeEventListener("click", close); } }), 0);
  }
  const css = document.createElement("style");
  css.textContent = `#nav .tab-off{display:none!important}
    #tabsBtn{flex:none;margin-inline-start:6px;background:transparent;border:1px solid var(--line,#252b3a);color:var(--mut,#8f99ad);border-radius:10px;padding:6px 10px;font-weight:700;cursor:pointer}
    #tabsBtn:hover{color:var(--tx,#f2f4f9);border-color:var(--mut,#8f99ad)}
    #tabsPanel{position:absolute;z-index:60;width:280px;background:var(--panel,#10131b);border:1px solid var(--line,#252b3a);border-radius:14px;padding:14px;box-shadow:0 18px 50px rgba(0,0,0,.55);
      color:var(--tx,#f2f4f9);font:14px/1.45 "Segoe UI",system-ui,sans-serif;display:flex;flex-direction:column;gap:6px}
    #tabsPanel .sub{color:var(--mut,#8f99ad);font-size:12.5px;margin-bottom:4px}
    #tabsPanel label{display:flex;align-items:center;gap:8px;cursor:pointer;padding:3px 0}
    #tabsPanel label.keep{color:var(--mut,#8f99ad);cursor:default} #tabsPanel label i{margin-inline-start:auto;font-size:11.5px;font-style:normal;color:var(--mut,#8f99ad)}
    #tabsPanel button{margin-top:6px;background:var(--panel2,#161a25);border:1px solid var(--line,#252b3a);color:var(--tx,#f2f4f9);border-radius:10px;padding:7px 10px;font-weight:700;cursor:pointer}`;
  document.head.appendChild(css);
  function init() {
    const nav = document.getElementById("nav"); if (!nav || document.getElementById("tabsBtn")) return;
    const b = document.createElement("button"); b.id = "tabsBtn"; b.type = "button"; b.title = t("tabs.button_title"); b.textContent = t("tabs.button");
    b.setAttribute("aria-label", t("tabs.button_title"));
    (nav.parentElement.parentElement || nav.parentElement).insertBefore(b, nav.parentElement.nextSibling);
    b.onclick = e => { e.stopPropagation(); panel(b); };
    apply();
  }
  // The Editor tab (data-f="editor", 2026-11-30): the Editor in a window of its own - the studio starts it on this PC (POST
  // /api/editor/open: Microsoft Edge / Google Chrome in app mode); when it cannot (no such browser, another device) a browser tab.
  document.addEventListener("click", async e => {
    const a = e.target && e.target.closest ? e.target.closest('#nav [data-f="editor"], #navMoreMenu [data-f="editor"]') : null;
    if (!a) return;
    e.preventDefault();
    if (a.dataset.busy) return;
    a.dataset.busy = "1"; setTimeout(() => { delete a.dataset.busy; }, 2500);
    let own = false, there = false;
    try {
      const r = await fetch("/api/editor/open", { method: "POST", headers: { "Content-Type": "application/json", "X-Studio": "1" }, body: "{}" });
      const j = r.ok ? await r.json() : {};
      own = j.window === true; there = own && j.already === true;   // (already: the window that opened when Claude started - no second one)
    } catch (err) {}
    if (!own) window.open("/editor", "_blank", "noopener");
    else if (there && window.say) say(t("appwin.editor_open"));
  });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  window.StudioTabs = { apply };
})();
