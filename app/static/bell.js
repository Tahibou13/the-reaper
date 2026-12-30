// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* The bell (home page + Ideation): a red badge when a new outlier shows up - a video in the member's niche at 3x+ its feed in the
   last 3 days (My feeds, faceless only, on the channel's subjects) or one of their own uploads turning outlier (Autopilot tracker) -
   and Papa Tahibou TALL's reminders (library/notices.json, kind "notice": shown first while their condition holds on this PC, e.g. a proxy
   lane without its own YouTube login).
   GET /api/alerts, POST /api/alerts/seen (opening the list marks them read). Checks again every 10 min while the page is open.
   Next to it, while the Autopilot tracker is on: its status dot (GET /api/autopilot/status, files only - no YouTube call; every
   60 s while the page is visible): green "Tracker on" / orange "Tracker paused" (a video's clips are being downloaded) / red "Tracker
   blocked" or "Tracker problem" / grey; a shape and these words next to the colour (on phones too), the tip of every channel in its
   title. Click = the Autopilot page. */
(function () {
  const css = `#apTrk{margin-inline-start:auto;display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 10px;border:1px solid var(--line,#2a2f3a);
    border-radius:10px;color:inherit;text-decoration:none;font:600 12.5px/1 system-ui,sans-serif;flex:0 0 auto;white-space:nowrap}
  #apTrk[hidden]{display:none} #apTrk:hover{border-color:#4b5263}
  #apTrk .d{display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border-radius:50%;font:700 9px/1 system-ui,sans-serif}
  #apTrk.c-green .d{background:rgba(46,229,157,.2);color:var(--ok,#2ee59d);font-size:13px} #apTrk.c-orange .d{background:rgba(255,159,26,.22);color:#ff9f1a}
  #apTrk.c-red .d{background:rgba(255,107,107,.22);color:var(--err,#ff6b6b)} #apTrk.c-grey .d{background:var(--nd2,#1b2030);color:var(--mut,#8f99ad)}
  #apTrk.c-green .w{color:var(--ok,#2ee59d)} #apTrk.c-orange .w{color:#ff9f1a} #apTrk.c-red .w{color:var(--err,#ff6b6b)} #apTrk.c-grey .w{color:var(--mut,#8f99ad)}
  #apTrk:not([hidden])+#apBell{margin-inline-start:8px}
  @media (max-width:480px){#apTrk{padding:0 7px;gap:4px;font-size:11.5px}}
  #apBell{position:relative;margin-inline-start:auto;background:none;border:1px solid var(--line,#2a2f3a);border-radius:10px;color:inherit;
    width:38px;height:34px;cursor:pointer;font-size:17px;line-height:1;flex:0 0 auto}
  #apBell:hover{border-color:#4b5263}
  #apBell .bd{position:absolute;top:-6px;inset-inline-end:-6px;min-width:18px;height:18px;padding:0 5px;border-radius:9px;background:#e5484d;color:#fff;
    font:700 11px/18px system-ui,sans-serif;display:none}
  #apBell.has .bd{display:block}
  #apBellP{position:absolute;z-index:60;inset-inline-end:16px;width:min(420px,calc(100vw - 32px));max-height:70vh;overflow:auto;background:var(--nd1,#14161c);
    border:1px solid var(--nd4,#2c313a);border-radius:14px;box-shadow:0 18px 50px rgba(0,0,0,.5);padding:12px;font:14px/1.4 system-ui,sans-serif;color:var(--nl4,#eceff4)}
  #apBellP h4{margin:2px 4px 8px;font-size:14px} #apBellP .sub{color:var(--nl1,#9aa3b2);font-size:12px;margin:0 4px 10px}
  #apBellP a.it{display:block;padding:9px 10px;border-radius:10px;color:inherit;text-decoration:none;border:1px solid transparent}
  #apBellP a.it:hover{background:var(--nd2,#1c2029);border-color:var(--nd4,#2c313a)}
  #apBellP a.it.new{border-color:#3a2a2c;background:#1d1517}
  #apBellP .t{font-weight:600} #apBellP .m{color:var(--nl1,#9aa3b2);font-size:12px;margin-top:2px}
  #apBellP .x{display:inline-block;font:700 11px system-ui;border-radius:6px;padding:1px 6px;margin-inline-end:6px;background:#2a3b26;color:#8fdc7a}
  #apBellP .x.y{background:#3a2f12;color:#ffcf5a}
  #apBellP .empty{color:var(--nl1,#9aa3b2);padding:10px 4px}
  #apBellP .nt{padding:10px 11px;border-radius:10px;border:1px solid var(--nd4,#2c313a);background:var(--nd2,#171a21);margin-bottom:8px}
  #apBellP .nt.new{border-color:#5a4a1a;background:#1f1b12}
  #apBellP .nt .x{background:#3a2f12;color:#ffcf5a} #apBellP .nt .m{font-size:12.5px;line-height:1.45;margin-top:5px;color:var(--nl3,#c3cad6)}
  #apBellP .nt a.go{display:inline-block;margin-top:8px;padding:5px 12px;border-radius:999px;background:#ffcf5a;color:#1a1505;
    font-weight:700;font-size:12.5px;text-decoration:none}`;
  const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
  const head = document.querySelector("header");
  if (!head) return;
  const b = document.createElement("button");
  b.id = "apBell"; b.type = "button"; b.title = t("bell.title"); b.setAttribute("aria-label", t("bell.title"));
  b.innerHTML = '&#128276;<span class="bd"></span>';
  const tk = document.createElement("a");
  tk.id = "apTrk"; tk.href = "/ideation#autopilot"; tk.hidden = true; tk.target = "_top";
  tk.innerHTML = '<span class="d" aria-hidden="true"></span><span class="w"></span>';
  head.appendChild(tk);
  head.appendChild(b);
  const GLY = {green: "●", orange: "❚❚", red: "✕", grey: "○"};          // an older studio's answer (no "glyph" / "head" yet)
  async function track() {
    if (document.hidden) return;
    try {
      const r = await fetch("/api/autopilot/status"); if (!r.ok) return;
      const s = await r.json(), live = (s.channels || []).filter(c => c.tracking);
      tk.hidden = !s.show;
      if (!s.show) return;
      tk.className = "c-" + s.dot;
      tk.querySelector(".d").textContent = s.glyph || GLY[s.dot] || "○";
      tk.querySelector(".w").textContent = s.head || t("bell.tracker_word", {word: s.word ?? ""});    // "Tracker paused" - never a bare "Paused"
      const tip = t("bell.tracker_tip", {word: s.word ?? ""}) + "\n" + live.map(c => c.name + ": " + c.tip).join("\n");
      tk.title = tip; tk.setAttribute("aria-label", tip.replace(/\n/g, ". "));
    } catch (e) {}
  }
  track(); setInterval(track, 60 * 1000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) track(); });
  let data = {items: [], unseen: 0};
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));   // (security report 1, H-04: ' too)
  const fmt = n => n >= 1e3 ? I18N.num(n, {notation: "compact", maximumFractionDigits: 1}) : I18N.num(Math.round(n || 0), {useGrouping: false});   // 12.3K, in the member's language
  function paint() {
    b.classList.toggle("has", data.unseen > 0);
    b.querySelector(".bd").textContent = data.unseen > 9 ? "9+" : String(data.unseen || "");
  }
  async function load() {
    try { const r = await fetch("/api/alerts"); if (r.ok) { data = await r.json(); paint(); } } catch (e) {}
  }
  function panel() {
    let p = document.getElementById("apBellP");
    if (p) { p.remove(); return; }
    p = document.createElement("div"); p.id = "apBellP";
    const all = data.items || [], nts = all.filter(i => i.kind === "notice"), it = all.filter(i => i.kind !== "notice");
    const pxl = i => ({list: I18N.list(i.proxies.map(n => t("idx.pxy.row_proxy", {n})))});
    const LF = i => i.why === "failed";                   // (2026-11-28) download proxies that failed their last lane test (studio/lanecheck.py)
    const px = i => (i.proxies || []).length ? `<div class="m"><b>${esc(LF(i)   // which proxy boxes it is about
        ? t("bell.failed_proxies", {...pxl(i), ago: I18N.ago(i.at)})   // (the test when a video starts, or the box's own Test)
        : i.why === "stale"
        ? tn("bell.stale_login_proxies", i.proxies.length, pxl(i))   // (a saved login that stopped working - bug mwdh701b)
        : tn("bell.no_login_proxies", i.proxies.length, pxl(i)))}</b></div>` : "";
    const lfT = i => i.none ? th("bell.lanes_none") : th("bell.lanes_failed");   // (every proxy failed: none passed - their own true words)
    const lfX = i => !i.none ? th("bell.lanes_failed_text") : i.home ? th("bell.lanes_none_home_text") : th("bell.lanes_none_text");
    const nt = i => `<div class="nt${i.seen ? "" : " new"}"><div class="t"><span class="x">${th("bell.reminder")}</span>${LF(i) ? lfT(i) : esc(i.title)}</div>
        <div class="m">${LF(i) ? lfX(i) : esc(i.text)}</div>${px(i)}${i.url ? `<a class="go" href="${esc(i.url)}">${LF(i) ? th("idx.slow.manage") : i.cta ? esc(i.cta) : th("bell.open")}</a>` : ""}</div>`;
    p.innerHTML = nts.map(nt).join("") + `<h4>${th("bell.new_outliers")}</h4><div class="sub">${th("bell.sub")}</div>` +
      (it.length ? it.map(i => `<a class="it${i.seen ? "" : " new"}" href="${esc(i.url)}" target="_blank" rel="noopener">
        <div class="t"><span class="x${i.kind === "yours" ? " y" : ""}">${i.kind === "yours" ? th("bell.yours") + " " : ""}${esc(i.x)}x</span>${esc(i.title)}</div>
        <div class="m">${i.kind === "yours" && i.channel ? th("bell.your_channel", {name: i.channel}) : esc(i.channel || "")}${i.vph ? " · " + th("bell.vph", {views: fmt(i.vph)}) : ""}${i.age_days != null ? " · " + (i.age_days < 1 ? th("bell.today") : th("bell.days_ago", {n: Math.round(i.age_days)})) : ""}</div></a>`).join("")
        : `<div class="empty">${th("bell.empty")}</div>`);
    document.body.appendChild(p);
    p.querySelectorAll("a.go").forEach(a => a.addEventListener("click", e => {    // the home page opens its proxy box at once
      p.remove();                                                                   // (a hash already #proxies fires no hashchange)
      if (a.getAttribute("href") === "/#proxies" && typeof openProxies === "function") { e.preventDefault(); openProxies(); }
      if (a.getAttribute("href") === "/#gemini" && typeof openGemini === "function") { e.preventDefault(); openGemini(); }
    }));
    const r = b.getBoundingClientRect(); p.style.top = (r.bottom + 8 + scrollY) + "px";
    if (data.unseen) fetch("/api/alerts/seen", {method: "POST", headers: {"Content-Type": "application/json"}, body: "{}"})
      .then(r => r.json()).then(d => { data = d; paint(); }).catch(() => {});
  }
  b.addEventListener("click", e => { e.stopPropagation(); panel(); });
  document.addEventListener("click", e => { const p = document.getElementById("apBellP"); if (p && !p.contains(e.target)) p.remove(); });
  load(); setInterval(load, 10 * 60 * 1000);
})();
