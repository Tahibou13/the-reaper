// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* Studio update banner (Style catalog + Ideation).
   The studio server keeps the code it loaded when it started. After an update (the 12-hourly auto-update or "update") these pages
   are new - they are read from disk - but the server's routes are not, so a new tab (Ideation, My voices...) answered Not Found:
   a blank page. GET /api/version says when the server is behind ("stale"); this banner then offers "Restart now"
   (POST /api/restart -> wait for the new server -> reload). A studio started before V3.1 has no /api/version: it is restarted by
   hand (close it + start_app, or "restart my studio" in Claude). StudioUpdate.go(url) opens a studio page only when its route
   answers, StudioUpdate.need(what, url) shows the banner for a page that answered Not Found.
   The update bar (#ugBar, 2026-11-15): GET /api/version also says when the studio could not update itself ("update"):
   yellow = paused since <date> ("tell Claude: update", the day it would stop - the member may hide it for this session), red =
   the 48-hour rule stops new work (no hide). It clears itself after the update. Both bars sit in one sticky wrapper (#stBars),
   the update bar first; framed pages never draw the update bar (the page around them does).
   The renderer bar (#rrBar, 2026-11-23): GET /api/version's "renderer" (studio/renderer.py) - amber "Installing the renderer
   (a few minutes)" while HyperFrames is put back by itself (an empty node_modules: npm ci from the lock file; the videos wait for it),
   red when that failed: why + the one command. Looked at every 10 s while it installs, every minute after a failure. */
(function () {
  if (window.StudioUpdate) return;
  const PAGES = { "/ideation": t("restart.page.ideation"), "/voices": t("restart.page.voices"), "/niche": t("restart.page.niche"),
    "/scripts": t("restart.page.scripts"), "/addons": t("restart.page.addons") };
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));   // (security report 1, H-04: ' too)
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const S = { mode: null, boot: null, what: "", target: null, msg: "", hidden: false, last: 0, timer: null };
  const U = { g: null, hidden: false, timer: null, seen: "" };
  const R = { timer: null, every: 0, html: "" };
  let bar = null, wrap = null, ubar = null, rbar = null, styled = false;
  const TOP = (() => { try { return window.top === window.self; } catch (e) { return false; } })();
  try { U.hidden = sessionStorage.getItem("yta_ug_hidden") === "1"; } catch (e) {}

  const css = `#stBars{position:sticky;top:0;z-index:60;flex:none}
    #suBar{position:relative;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;
      padding:9px 28px;padding-inline-end:52px;background:#2b2307;border-bottom:1px solid #6d5a12;color:#fff4cc;font:14px/1.45 "Segoe UI",system-ui,sans-serif}
    #ugBar{position:relative;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:9px 28px;padding-inline-end:52px;
      font:14px/1.45 "Segoe UI",system-ui,sans-serif;color:var(--tx,#f2f4f9)}
    #ugBar[hidden]{display:none!important}
    #ugBar.amber{background:#2b2307;background:color-mix(in srgb,var(--acc,#ffd23f) 16%,var(--bg,#07080c));
      border-bottom:1px solid #6d5a12;border-bottom-color:color-mix(in srgb,var(--acc,#ffd23f) 55%,transparent)}
    #ugBar.amber b{color:var(--acc,#ffd23f)}
    #ugBar.red{background:#3a1418;background:color-mix(in srgb,var(--err,#ff6b6b) 24%,var(--bg,#07080c));border-bottom:1px solid var(--err,#ff6b6b)}
    #ugBar.red b{color:var(--err,#ff6b6b)}
    #ugBar .m{flex:1 1 260px;min-width:0;overflow-wrap:anywhere}
    #ugX{position:absolute;top:5px;inset-inline-end:8px;font:inherit;border:0;border-radius:10px;background:transparent;
      color:var(--mut,#d8cfa6);padding:6px 10px;font-size:18px;line-height:1;cursor:pointer}
    #ugX:focus-visible{outline:2px solid var(--acc,#ffd23f);outline-offset:2px}
    @media(max-width:640px){#ugBar{padding:8px 16px;padding-inline-end:46px;font-size:13.5px}#ugX{top:3px;inset-inline-end:4px}}
    #rrBar{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:9px 28px;font:14px/1.45 "Segoe UI",system-ui,sans-serif;
      color:var(--tx,#f2f4f9)}
    #rrBar[hidden]{display:none!important}
    #rrBar.amber{background:#2b2307;background:color-mix(in srgb,var(--acc,#ffd23f) 16%,var(--bg,#07080c));
      border-bottom:1px solid #6d5a12;border-bottom-color:color-mix(in srgb,var(--acc,#ffd23f) 55%,transparent)}
    #rrBar.amber b{color:var(--acc,#ffd23f)}
    #rrBar.red{background:#3a1418;background:color-mix(in srgb,var(--err,#ff6b6b) 24%,var(--bg,#07080c));border-bottom:1px solid var(--err,#ff6b6b)}
    #rrBar.red b{color:var(--err,#ff6b6b)}
    #rrBar .m{flex:1 1 260px;min-width:0;overflow-wrap:anywhere}
    #rrBar code{font:13px/1.4 Consolas,ui-monospace,monospace;background:rgba(var(--bg-rgb,7,8,12),.55);padding:1px 6px;border-radius:6px;
      direction:ltr;unicode-bidi:isolate;display:inline-block}
    @media(max-width:640px){#rrBar{padding:8px 16px;font-size:13.5px}}
    #suBar[hidden]{display:none!important}
    #suBar .m{flex:1 1 260px;min-width:0;overflow-wrap:anywhere} #suBar b{color:var(--acc,#ffd23f)}
    #suBar button{font:inherit;font-weight:700;border:0;border-radius:10px;padding:7px 14px;cursor:pointer;white-space:nowrap}
    #suGo{flex:none;background:var(--acc,#ffd23f);color:#1b1400} #suGo[disabled]{opacity:.65;cursor:wait}
    #suX{position:absolute;top:5px;inset-inline-end:8px;background:transparent;color:#d8cfa6;padding:6px 10px;font-size:18px;line-height:1}
    #suBar button:focus-visible{outline:2px solid var(--acc,#ffd23f);outline-offset:2px}
    @media(max-width:640px){#suBar{padding:8px 16px;padding-inline-end:46px;font-size:13.5px}#suBar .m{flex-basis:100%}#suX{top:3px;inset-inline-end:4px}}`;

  async function version() {               // {...} | {old: true} (a studio from before V3.1) | null (no answer)
    try {
      const r = await fetch("/api/version", { cache: "no-store" });
      if (r.status === 404) return { old: true };
      return r.ok ? await r.json() : null;
    } catch (e) { return null; }
  }

  function header() { return document.querySelector("body>header"); }
  function place() {                       // a sticky page header sits under the bars instead of on top of them
    const h = header();
    if (!h) return;
    const sticky = getComputedStyle(h).position === "sticky";
    const hgt = wrap ? wrap.offsetHeight : 0;
    h.style.top = hgt && sticky ? hgt + "px" : "";
  }

  function holder() {                      // the one sticky wrapper: the update bar first, then the restart bar
    if (!styled) { const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st); styled = true; }
    if (!wrap) {
      wrap = document.createElement("div"); wrap.id = "stBars";
      document.body.insertBefore(wrap, document.body.firstChild);
      addEventListener("resize", place);
    }
    return wrap;
  }

  function render() {
    if (!bar) {
      bar = document.createElement("div"); bar.id = "suBar"; bar.setAttribute("role", "status"); bar.setAttribute("aria-live", "polite");
      holder().appendChild(bar);
    }
    const what = S.what ? " " + th("restart.opens_after", { what: S.what }) : "";
    const lead = th("restart.lead");
    let m = "", go = "";
    switch (S.mode) {
      case "old": m = `${lead}${what} ${th("restart.old_html")}`; break;
      case "busy": m = `${lead} ${th("restart.busy_html", { job: S.msg })}`; go = th("restart.btn_now"); break;
      case "restarting": m = th("restart.restarting"); go = th("restart.btn_restarting"); break;
      case "failed": m = th("restart.failed_html", { error: S.msg }); go = th("common.try_again"); break;
      case "slow": m = th("restart.slow_html"); go = th("common.reload"); break;
      case "down": m = th("restart.down_html"); break;
      default: m = `${lead}${what}`; go = th("restart.btn_now");
    }
    bar.innerHTML = `<div class="m">${m}</div>${go ? `<button id="suGo" type="button"${S.mode === "restarting" ? " disabled" : ""}>${go}</button>` : ""}` +
      `${S.mode === "restarting" ? "" : `<button id="suX" type="button" aria-label="${esc(t("restart.hide"))}">&times;</button>`}`;
    const b = bar.querySelector("#suGo"), x = bar.querySelector("#suX");
    if (b) b.onclick = () => (S.mode === "slow" ? location.reload() : restart());
    if (x) x.onclick = () => { S.hidden = true; bar.hidden = true; place(); };
    bar.hidden = S.hidden && !S.target;
    place();
  }

  function show(mode, extra) {
    Object.assign(S, { mode }, extra || {});
    render();
    clearInterval(S.timer);                // while it shows: look again every 30 s (an auto-update may restart it meanwhile)
    if (["stale", "missing", "busy", "old", "failed", "down"].includes(mode)) S.timer = setInterval(() => check(true), 30000);
  }

  function hide() {
    clearInterval(S.timer); S.timer = null;
    Object.assign(S, { mode: null, what: "", target: null, msg: "" });
    if (bar) { bar.hidden = true; place(); }
  }

  function why(u) {                        // the reason in plain words (literal keys: the i18n self-test reads them)
    const r = String(u.reason || ""), files = (u.files || []).join(", ");
    if (["edits", "conflict", "protected", "binary", "deleted", "too_big", "untracked"].includes(r)) return files ? th("update.why.edits", { files }) : "";
    if (r === "diverged" || r === "detached") return th("update.why.commits");
    if (["auth", "notfound", "noremote", "network", "proxy", "tls", "server", "slow", "transfer"].includes(r)) return th("update.why.github");
    if (r === "locked") return th("update.why.locked");
    if (r === "disk") return th("update.why.disk");
    if (["ownership", "git_broken", "unmerged", "lock", "nogit", "corrupt", "rewritten"].includes(r)) return th("update.why.setup");
    return "";
  }

  function renderUpd(u) {                  // the yellow / red update bar from /api/version's "update"
    if (!TOP) return;
    const st = u && u.state;
    if (st !== "paused" && st !== "stopped") {
      if (ubar) { ubar.hidden = true; place(); }
      clearInterval(U.timer); U.timer = null; U.g = null;
      return;
    }
    U.g = u;
    if (!ubar) {
      ubar = document.createElement("div"); ubar.id = "ugBar";
      const h = holder(); h.insertBefore(ubar, h.firstChild);
    }
    const red = st === "stopped", parts = [];
    const day = I18N.date(u.last_ok || u.since || Date.now() / 1000), since = I18N.date(u.since || u.last_ok || Date.now() / 1000);
    if (red) {
      parts.push(`<b>${th("update.stop", { date: since })}</b>`, why(u), th("update.stop_more"));
      ubar.setAttribute("role", "alert");
      ubar.setAttribute("aria-label", t("update.stop", { date: since }));
    } else {
      parts.push(th("update.paused_html", { date: day }), why(u));
      if (u.stop_at) parts.push(th("update.stops_at", { date: I18N.dateTime(u.stop_at) }));
      ubar.setAttribute("role", "status");
      ubar.setAttribute("aria-label", t("update.paused", { date: day }));
    }
    if (u.clock) parts.push(th("update.clock"));
    ubar.className = red ? "red" : "amber";
    ubar.innerHTML = `<div class="m">${parts.filter(Boolean).join(" ")}</div>` +
      (red ? "" : `<button id="ugX" type="button" aria-label="${esc(t("restart.hide"))}">&times;</button>`);
    const x = ubar.querySelector("#ugX");
    if (x) x.onclick = () => { U.hidden = true; try { sessionStorage.setItem("yta_ug_hidden", "1"); } catch (e) {} ubar.hidden = true; place(); };
    ubar.hidden = !red && U.hidden;
    const key = st + "|" + (u.since || u.last_ok || "");
    if (!ubar.hidden && U.seen !== key) {   // the member sees the bar: the day of warning counts from now (a POST: only this
      U.seen = key;                       //  page can send it, never another web site's GET)
      fetch("/api/update/seen", { method: "POST", cache: "no-store" }).catch(() => { U.seen = ""; });
    }
    if (!U.timer) U.timer = setInterval(() => check(true), 60000);   // while it shows: look again every minute
    place();
  }

  function whyRR(code) {                   // a failed repair's reason (literal keys: the i18n self-test reads them)
    switch (code) {
      case "net": return t("renderer.why.net");
      case "cert": return t("renderer.why.cert");
      case "npm": return t("renderer.why.npm");
      case "disk": return t("renderer.why.disk");
      case "busy": return t("renderer.why.busy");
      case "perm": return t("renderer.why.perm");
      case "install": return t("renderer.why.install");
      case "lock": return t("renderer.why.lock");
      case "timeout": return t("renderer.why.timeout");
      case "chrome": return t("renderer.why.chrome");
      case "died": return t("renderer.why.died");
      case "start": return t("renderer.why.start");
      default: return t("renderer.why.error");
    }
  }

  function renderRR(r) {                   // the renderer bar from /api/version's "renderer": installing (amber) / failed (red)
    if (!TOP) return;
    const st = r && r.state, bad = st === "failed", on = bad || st === "running" || st === "missing";
    const every = on ? (bad ? 60000 : 10000) : 0;
    if (R.every !== every) {               // (while it shows: looked at again soon - it clears itself once the renderer is back)
      clearInterval(R.timer); R.timer = every ? setInterval(() => check(true), every) : null; R.every = every;
    }
    if (!on) { if (rbar) { rbar.hidden = true; R.html = ""; place(); } return; }
    if (!rbar) { rbar = document.createElement("div"); rbar.id = "rrBar"; holder().appendChild(rbar); }
    const html = `<div class="m">${bad ? th("renderer.failed_html", { why: whyRR(r.code), cmd: r.cmd || "" }) : th("renderer.installing_html")}</div>`;
    if (R.html !== html) {                 // (only when it changed: an alert region is never read out again every minute)
      rbar.className = bad ? "red" : "amber";
      rbar.setAttribute("role", bad ? "alert" : "status");
      rbar.innerHTML = html; R.html = html;
    }
    rbar.hidden = false;
    place();
  }

  async function check(quiet) {            // on load, every 10 min, when the tab comes back
    if (S.mode === "restarting") return;
    S.last = Date.now();
    const v = await version();
    if (!v) { if (S.mode === "down" && !quiet) render(); return; }
    if (v.old) { if (S.mode !== "old") show("old"); return; }
    renderUpd(v.update);
    renderRR(v.renderer);
    S.boot = v.boot;
    if (v.stale) { if (!["stale", "missing", "busy", "failed"].includes(S.mode)) show("stale"); }
    else if (S.mode && S.mode !== "missing") hide();
    else if (S.mode === "missing" && S.target) {   // the restart happened elsewhere: does the page answer now?
      try { if ((await fetch(S.target.split("#")[0], { method: "HEAD", cache: "no-store" })).ok) hide(); } catch (e) {}
    }
  }

  function leave() {                       // the new studio answers: open what the member clicked, or reload this page
    const here = location.pathname + location.search + location.hash;
    if (!S.target || S.target === here) location.reload(); else location.href = S.target;
  }

  async function restart() {
    const before = S.boot;
    show("restarting");
    let r, d = {};
    try {
      r = await fetch("/api/restart", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}", cache: "no-store" });
      d = await r.json().catch(() => ({}));
    } catch (e) { return show("failed", { msg: t("restart.err.no_answer") }); }
    if (r.status === 404) return show("old");
    if (d.busy) return show("busy", { msg: d.busy });
    if (!r.ok || !d.ok) return show("failed", { msg: d.error || t("restart.err.status", { status: String(r.status) }) });
    const old = d.boot || before, t0 = Date.now();
    while (Date.now() - t0 < 30000) {
      await sleep(1000);
      const v = await version();
      if (!v || v.old) continue;           // between the two studios nothing answers for a moment
      if (v.boot && v.boot !== old) return leave();
      const x = v.restart || {};
      if (x.state === "failed") return show("failed", { msg: x.error || t("restart.err.not_started") });
      if (x.state === "busy") return show("busy", { msg: x.busy || t("restart.err.new_job") });
    }
    show("slow");
  }

  /* a page of the studio (its route answered 404 = the server is behind this page) */
  async function need(what, target) {
    S.hidden = false;
    const v = await version();
    if (v && !v.old) S.boot = v.boot;
    show(v && v.old ? "old" : !v ? "down" : "missing", { what: what || "", target: target || null });
    try { window.scrollTo(0, 0); } catch (e) {}
  }

  async function go(url) {                 // open a studio page only when its route answers (else the banner, not a blank page)
    const path = url.split("#")[0].split("?")[0];
    let r = null;
    try { r = await fetch(url.split("#")[0], { method: "HEAD", cache: "no-store" }); } catch (e) {}
    if (r && r.ok) { location.href = url; return; }
    if (r && r.status === 404) return need(PAGES[path] || t("restart.page.this"), url);
    if (!r) return need("", url);
    location.href = url;                   // any other answer: let the page say it
  }

  function isNotFound(doc) {               // Flask's own "Not Found" page (a route this server does not have yet)
    try { return /^\s*404\b/.test(doc.title || "") && !doc.querySelector("main,header,nav"); } catch (e) { return false; }
  }

  /* links to the studio's own pages: checked first (plain clicks only; links with their own onclick handle it themselves) */
  document.addEventListener("click", e => {
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target.closest && e.target.closest("a[href]");
    if (!a || a.hasAttribute("onclick") || a.hasAttribute("download") || (a.target && a.target !== "_self")) return;
    let u; try { u = new URL(a.href, location.href); } catch (err) { return; }
    if (u.origin !== location.origin || !PAGES[u.pathname] || u.pathname === location.pathname) return;
    e.preventDefault(); go(u.pathname + u.search + u.hash);
  }, true);

  window.StudioUpdate = { check, go, need, isNotFound, restart };
  const start = () => { check(); setInterval(() => { if (!document.hidden) check(true); }, 600000); };
  if (document.body) start(); else document.addEventListener("DOMContentLoaded", start);
  document.addEventListener("visibilitychange", () => { if (!document.hidden && Date.now() - S.last > 60000) check(true); });
})();
