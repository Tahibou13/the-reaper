// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* appwin.js - the app windows' own small things (2026-12-01): the Editor window (/editor) and the Niche window (/nicheapp) load it in
   their <head>, deferred (it runs once the page is there, after the page's own scripts).
   1. "This window is open": GET /api/windows?beat=<editor|nicheapp>&id=<this page>[&app=1] at once, then every 30 s - shown or
      minimised (a browser runs a hidden page's timers less often, at least once a minute) - again within seconds when the studio
      answers after it did not (it was off, or restarting), and when the window is shown again; GET ...?bye= when the page goes
      (keepalive: it leaves with the page). app=1: the page is in an app window of its own (display-mode standalone: Edge / Chrome
      --app=, or the installed app; in full screen: what it was before) - a browser tab, or Claude's Browser pane, is not.
      app/autostart.py asks GET /api/windows before it opens a window when Claude starts: a window that is open already is never
      opened twice (and python -m app.editor open <slug> points an open Editor window at the video instead).
   2. The pin tip, ONCE: in an app window of its own on Windows, a strip under the top bar - right-click my icon in the taskbar ->
      Pin to taskbar. "Got it" hides it for good (this browser remembers it: yta_pintip_<window>). Never in a tab or the Browser
      pane (their icon is the browser's), never on macOS: an app window's Dock icon is Chrome's / Edge's own, so Keep in Dock would
      keep the browser (the Mac way: the desktop icon of app/shortcut.py dragged into the Dock).
   Texts: t() only (keys appwin.* in app/static/i18n/*.json). Never a local variable named t / th / tn.
   Check: python tools/autostart_selftest.py */
(function () {
  "use strict";
  const W = { "/editor": "editor", "/nicheapp": "nicheapp" }[location.pathname];
  if (!W || window.AppWin) return;
  const ID = (Math.random().toString(36).replace(/[^a-z0-9]/g, "") + "00000000").slice(0, 8);
  const BEAT_MS = 30000, RETRY_MS = 5000, AGAIN_MS = 10000, TIP_KEY = "yta_pintip_" + W;
  const mem = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
  };
  // an app window of its own (Edge / Chrome --app=, the installed app): never a tab, never Claude's Browser pane. Full screen (F11, the
  // macOS green button, a video's own full-screen button) reports display-mode fullscreen whatever the window is: the mode it had
  // before full screen counts (an app window stays one - else Claude's next start would open a second window meanwhile)
  let wasApp = false;
  function appWin() {
    try {
      if (!window.matchMedia) return false;
      const is = m => window.matchMedia("(display-mode:" + m + ")").matches;
      if (is("fullscreen")) return wasApp;
      return (wasApp = ["standalone", "minimal-ui", "window-controls-overlay"].some(is));
    } catch (e) { return false; }
  }

  // ------------------------------------------------------------------------------------------------ 1. this window is open
  let timer = null, last = 0;
  async function beat() {
    clearTimeout(timer);
    last = Date.now();
    let heard = false;
    try {
      const r = await fetch(`/api/windows?beat=${W}&id=${ID}` + (appWin() ? "&app=1" : ""), { cache: "no-store" });
      heard = !!r && r.status > 0;                       // (any answer: the studio is there - one from before the route says 404)
    } catch (e) {}
    timer = setTimeout(beat, heard ? BEAT_MS : RETRY_MS);   // no answer: again in a few seconds, so a studio that is back hears at once
  }
  function bye() {
    clearTimeout(timer);
    try { fetch(`/api/windows?bye=${W}&id=${ID}`, { cache: "no-store", keepalive: true }).catch(() => {}); } catch (e) {}
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden && Date.now() - last > AGAIN_MS) beat(); });
  window.addEventListener("pagehide", bye);
  window.addEventListener("pageshow", e => { if (e && e.persisted) beat(); });   // (back from the browser's page cache)

  // ------------------------------------------------------------------------------------------------ 2. the pin tip, once
  const CSS = ".pintip{flex:none;display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;padding:7px 14px;font-size:13px;"
    + "color:var(--tx,#f2f4f9);background:var(--panel,#10131b);border-bottom:1px solid var(--line,#252b3a);"
    + "border-inline-start:3px solid var(--acc,#ffd23f)}.pintip span{flex:1 1 240px;min-width:0}"
    + ".pintip button{flex:none;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer;color:var(--tx,#f2f4f9);"
    + "background:var(--panel2,#161a25);border:1px solid var(--line,#252b3a);border-radius:9px;padding:4px 12px}";
  function tip() {
    const plat = String((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "");
    if (/mac/i.test(plat) || !appWin() || mem.get(TIP_KEY) || document.getElementById("pinTip")) return;   // (macOS: no tip - see above)
    const css = document.createElement("style");
    css.textContent = CSS;
    document.head.appendChild(css);
    const box = document.createElement("div");
    box.className = "pintip"; box.id = "pinTip"; box.setAttribute("role", "note");
    const say = document.createElement("span");
    say.textContent = t("appwin.pin_win");
    const ok = document.createElement("button");
    ok.type = "button"; ok.textContent = t("appwin.pin_ok");
    ok.addEventListener("click", () => { mem.set(TIP_KEY, "1"); box.remove(); });
    box.appendChild(say); box.appendChild(ok);
    const bar = document.querySelector(".bar");
    if (bar && bar.parentNode) bar.parentNode.insertBefore(box, bar.nextSibling);
    else document.body.insertBefore(box, document.body.firstChild);
  }

  window.AppWin = Object.freeze({ win: W, id: ID, app: appWin });
  beat();
  try { tip(); } catch (e) {}
})();
