// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* nicheapp.js - the Niche window (app/static/nicheapp.html, served as GET /nicheapp). Everything before the video in ONE window beside
   the Editor, in 5 steps; each step shows ONE page at a time - a page of the studio in the frame (?embed=1, its own header hidden as
   the Ideation tab does it) or a panel of the research board (/static/nicheboard.js):
     1 find   Find a niche      start = Where to start? (/start), niche = the Niche Finder (/niche; #niche:run=<rid> = one search)
     2 watch  Watch it          videos = All videos (#vBoard), feeds = My feeds (/feeds), saved = Saved (#vSaved)
     3 study  Study it          channel = the channel card (#chCard), tx = the transcript (#txPanel), check = the Niche Finder's
                                Is it saturated? / blueprint (/niche#sat=<key>, /niche#bp=<id>)
     4 topic  Pick a topic      ideas = the idea board (/niche#board[=<name>]), autopilot = Autopilot (/autopilot)
     5 make   Script and video  scripts = the Script Reaper (/scripts: its own voice, style, Sound effects and Send), voices = My voices
                                (/voices) - and the bar's button "Open the Editor" (POST /api/editor/open {} with X-Studio: 1; no
                                window here = /editor in a tab). The newest script is a Short: the sentence that makes ITS video
                                instead, for after the Script Reaper's Send - by the engine it was written for (studio/scripter.py
                                _to_short): 3D / commentary = a Shorts Studio request ("make my shorts"), stickman = a Stickman Studio
                                request ("make my stickman"), fact / story / list / explainer / silent = a shorts-engine project with
                                no request ("make my short").
   The address: #<page>[:<its own #part>] - #find #watch #study #topic #make (a step = its first page) and Ideation's names, so every
   hand-off that lands on /ideation lands here too: #start, #niche, #niche:sat=<key> / :board[=<name>] / :bp=<id>, #feeds, #scripts,
   #voices, #autopilot, and Ideation's plain #sat=<key> / #board=<name>. A page the window cannot show falls back to its step's first
   page; no address = Watch it when the member follows a niche, else Find a niche. history.replaceState only, and after its first
   load the frame changes page by location.replace only - an emptied frame too (an src change would be a push into the browser's
   history): the browser's Back leaves the window, as in Ideation. A framed page that leaves the 5 steps (its link to HOME, to My
   videos ...) opens in a new tab, and the step's page comes back in the frame - never the whole window. Focus names
   (static/focus.js) of the frame's page are handed to the frame once it shows (the Ideation tab's lane A), the window's own ones
   ([data-focus] here: niche-steps) are ringed here.
   The bar: the niche picker (the member's My feeds sections - GET /api/feeds?auto=0, never the call that starts a refresh), the 5
   steps, the status pill, the gear (the language; Download proxies, the Gemini key and the full studio in new tabs) and ONE coloured
   button for the next step. The pill reads GET /api/feeds?auto=0, /api/start and /api/scripts every 30 s while the window is shown,
   and /api/niche only while no Niche Finder page is in the frame (that page reads it itself and shows its own jobs and its writer
   box: the pill and the strip drop the niche part meanwhile - never an old copy - and read it again at once when that page goes):
   running work (a feed refresh, Where to start, a Niche Finder job, a script being written) and "Waiting for your Claude" - niche /
   script requests waiting while the auto mode is off - with the sentence to copy. A 423 (the 48-hour update rule) shows the
   server's own words and nothing asks again. The gear's language reloads the whole window: text typed in the window or in the
   frame's page is asked about first (lang.reload_warn), as the studio's globe does. The window never calls GET /api/alerts or GET
   /api/autopilot (both hide feed items) and starts no YouTube read of its own.
   The research board (Builder C's nicheboard.js, loaded before this file; missing = its 4 panels stay hidden, every step still has
   its frame pages): NicheBoard.mount({app: NicheApp, el: {videos, saved, channel, tx}}) once, NicheBoard.show(page, part) each time
   one of its panels is shown, NicheBoard.niche(section) when the member picks another niche - each optional, each in try / catch.
   window.NicheApp (for the board): go(address), view() -> {step, view, inner}, niche() (the picked My feeds section or null),
   niches(), feeds() (the last GET /api/feeds?auto=0 answer), inner(part) (the shown panel's own state in the address, no reload),
   copy(text, button).
   Texts: t() / th() / tn() only (keys na.bar.* / na.step.* / na.set.* / na.err.* in app/static/i18n/*.json); feature names stay
   English. Never a local variable named t / th / tn. Never the browser's own confirm / alert / prompt boxes: say() from ask.js.
   Check: python tools/nicheapp_page_selftest.py */
(function () {
  "use strict";
  if (window.NicheApp) return;
  const $ = id => document.getElementById(id);
  const esc = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const mem = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
  };
  const POLL_MS = 30000, LAND_MS = 4000, WATCH_MS = 20000, SID_KEY = "yta_na_sid";
  const EMBED_CSS = "body>header{display:none!important}";      // (a page that is not embed-aware - niche.html - loses its header here)
  const STEPS = ["find", "watch", "study", "topic", "make"];
  const VIEWS = { find: ["start", "niche"], watch: ["videos", "feeds", "saved"], study: ["channel", "tx", "check"],
                  topic: ["ideas", "autopilot"], make: ["scripts", "voices"] };
  const FRAME = { start: "/start", niche: "/niche", feeds: "/feeds", check: "/niche", ideas: "/niche", autopilot: "/autopilot",
                  scripts: "/scripts", voices: "/voices" };
  const PANEL = { videos: "vBoard", saved: "vSaved", channel: "chCard", tx: "txPanel" };
  const NICHE_VIEWS = { niche: 1, check: 1, ideas: 1 };       // the pages that show /niche (it reads GET /api/niche itself)
  const STEP_OF = {};
  STEPS.forEach(s => VIEWS[s].forEach(v => { STEP_OF[v] = s; }));
  const NEXT = { find: "watch", watch: "study", study: "topic", topic: "make" };
  const STEP_NAME = { find: () => t("na.step.find"), watch: () => t("na.step.watch"), study: () => t("na.step.study"),
                      topic: () => t("na.step.topic"), make: () => t("na.step.make") };
  const HINT = { find: () => t("na.step.hint_find"), watch: () => t("na.step.hint_watch"), study: () => t("na.step.hint_study"),
                 topic: () => t("na.step.hint_topic"), make: () => t("na.step.hint_make") };
  const GO = { watch: () => t("na.bar.go_watch"), study: () => t("na.bar.go_study"), topic: () => t("na.bar.go_topic"),
               make: () => t("na.bar.go_make") };
  const VNAME = { start: () => t("ideation.start_short"), niche: () => "Niche Finder", videos: () => t("na.step.v_videos"),
                  feeds: () => "My feeds", saved: () => t("na.step.v_saved"), channel: () => t("na.step.v_channel"),
                  tx: () => t("na.step.v_tx"), check: () => t("na.step.v_check"), ideas: () => t("niche.tab.board"),
                  autopilot: () => "Autopilot", scripts: () => "Script Reaper", voices: () => "My voices" };
  const S = { view: "", inner: "", feeds: null, start: null, scripts: null, niche: null, off: false, lock: "", board: false,
              sid: mem.get(SID_KEY) || "", opening: false, polling: false, again: false, hid: {}, tab: "", rows: [], sayHtml: null,
              awayAt: 0, leaving: false, framed: false };
  const fr = $("frame"), loading = $("loading");
  let lastDoc = null, watchT = null, missingDoc = null, want = null;

  // ------------------------------------------------------------------------------------------------ the studio's answers
  async function api(path, body) {
    const opt = body === undefined ? { cache: "no-store" }
      : { method: "POST", headers: { "Content-Type": "application/json", "X-Studio": "1" }, body: JSON.stringify(body) };
    let res;
    try { res = await fetch(path, opt); } catch (e) { return { ok: false, status: 0, data: {} }; }
    let data = null;
    try { data = await res.json(); } catch (e) {}
    return { ok: res.ok, status: res.status, data: data && typeof data === "object" ? data : {} };
  }
  // the 48-hour update rule's refusal: the server's own words (already in the member's language) - shown, never asked again
  const refused = r => (r && r.status === 423 && typeof r.data.error === "string" && r.data.error ? r.data.error : "");
  const sections = () => (S.feeds && Array.isArray(S.feeds.sections) ? S.feeds.sections.filter(s => s && s.id) : []);
  function picked() { const ss = sections(); return ss.find(s => s.id === S.sid) || ss[0] || null; }
  const listOf = (d, k) => (d && Array.isArray(d[k]) ? d[k].filter(Boolean) : []);
  const waiting = d => (d && d.auto !== true ? listOf(d, "requests").filter(r => r.status === "waiting") : []);
  function newestScript() {
    let s = null;
    for (const x of listOf(S.scripts, "scripts")) if (!s || (+x.created || 0) > (+s.created || 0)) s = x;
    return s;
  }
  const shortNow = () => { const s = newestScript(); return !!(s && s.short); };
  // the sentence that makes a Short script's video, by the engine it was written for (its meta.json "engine", in GET /api/scripts):
  // studio/scripter.py _to_short makes 3D / commentary a Shorts Studio request, stickman a Stickman Studio request, and every other
  // Short (fact, story, list, explainer, silent) a shorts-engine project with no request - which "make my shorts" would never find
  function shortCmd(s) {
    const eng = String((s && s.engine) || "").trim().toLowerCase().replace(/\s+/g, "_");
    if (eng === "threed" || eng === "shorts_commentary") return t("na.bar.cmd_shorts");
    if (eng === "stickman") return t("na.bar.cmd_stickman");
    return t("na.bar.cmd_short");
  }

  // ------------------------------------------------------------------------------------------------ the address -> a page
  const available = v => !PANEL[v] || S.board;
  const first = step => VIEWS[step].find(available);
  const land = () => ({ view: first(sections().length ? "watch" : "find"), inner: "" });
  function clean(view, inner) {
    inner = String(inner == null ? "" : inner);
    if (view === "check") return /^(?:sat|bp)=[\w-]+$/.test(inner) ? inner : "";
    if (view === "ideas") return /^board(?:=[\w-]+)?$/.test(inner) ? inner : "board";
    if (view === "niche") return /^run=[\w-]+$/.test(inner) ? inner : "";
    return inner.slice(0, 200);
  }
  function parse(hash) {
    const h = String(hash == null ? "" : hash).replace(/^#/, "");
    if (!h) return land();
    const i = h.indexOf(":");
    let name = i < 0 ? h : h.slice(0, i), inner = i < 0 ? "" : h.slice(i + 1);
    try { name = decodeURIComponent(name); } catch (e) {}
    name = name.toLowerCase();
    if (/^(?:sat|bp|run)=/.test(h) || /^board(?:=|$)/.test(h)) { name = "niche"; inner = h; }   // Ideation's own Niche Finder links
    if (VIEWS[name]) return { view: first(name), inner: "" };                                   // a step: its first page
    if (name === "niche") name = /^(?:sat|bp)=/.test(inner) ? "check" : /^board(?:=|$)/.test(inner) ? "ideas" : "niche";
    if (!STEP_OF[name]) return land();
    if (!available(name)) return { view: first(STEP_OF[name]), inner: "" };                   // a board panel without the board
    return { view: name, inner: clean(name, inner) };
  }
  // the page a frame shows -> its view (null = a page outside the 5 steps). /niche is 3 views: its own #part says which
  function viewOf(path, inner) {
    inner = String(inner || "");
    if (path === "/niche") {
      if (/^(?:sat|bp)=/.test(inner)) return "check";
      if (/^board(?:=|$)/.test(inner)) return "ideas";
      return S.view === "check" ? "check" : "niche";
    }
    for (const v in FRAME) if (FRAME[v] === path && !NICHE_VIEWS[v]) return v;
    return null;
  }
  const urlFor = (view, inner) => FRAME[view] + "?embed=1" + (inner ? "#" + inner : "");
  function setHash() {
    const h = "#" + S.view + (S.inner ? ":" + S.inner : "");
    if (location.hash !== h) try { history.replaceState(null, "", h); } catch (e) {}
  }
  function nav(hash) {
    const p = parse(hash);
    if (p.view === S.view && p.inner === S.inner && !PANEL[p.view] && frameWin()) return;   // (already shown: never loaded again)
    route(p.view, p.inner);
  }
  // a link of a framed page to the window itself, to an Ideation step or to one of the frame's pages -> the window's address (null = elsewhere)
  function inWindow(u) {
    if (u.origin !== location.origin) return null;
    if (u.pathname === "/nicheapp" || u.pathname === "/ideation") return u.hash || "#";
    for (const v of ["start", "niche", "feeds", "autopilot", "scripts", "voices"])
      if (FRAME[v] === u.pathname) return "#" + v + (u.hash.length > 1 ? ":" + u.hash.slice(1) : "");
    return null;
  }

  // ------------------------------------------------------------------------------------------------ one page at a time
  function frameWin() {                                   // the frame's window, or null (empty, or another site)
    try { const w = fr.contentWindow; return w && w.location.href && w.location.href !== "about:blank" ? w : null; } catch (e) { return null; }
  }
  // the page shown. A Niche Finder page in the frame shows its own jobs and requests (and reads GET /api/niche itself): the pill and the
  // strip drop the niche part at once - never an old copy -, and when that page goes the pill reads /api/niche at once
  function setView(v) {
    const was = S.view;
    S.view = v;
    if (NICHE_VIEWS[v]) S.niche = null;
    else if (NICHE_VIEWS[was]) poll();
  }
  // the frame changes page by location.replace only: after its first load an src change is a push into the browser's history (Back
  // would then show an empty frame under the bar, or load a page behind a panel, with its own reads). Its first load, from the frame's
  // initial about:blank, is a replace by itself; fr.src stays the fallback when replace() fails
  function frameTo(u) {
    if (!S.framed) {
      if (u === "about:blank") return;                    // (never loaded: nothing to empty)
      S.framed = true; fr.src = u; return;
    }
    try { fr.contentWindow.location.replace(u); } catch (e) { try { fr.src = u; } catch (x) {} }
  }
  function hide() { fr.classList.add("wait"); loading.hidden = false; loading.textContent = t("common.loading"); }
  function show() { fr.classList.remove("wait"); loading.hidden = true; give(); }
  function panels(v) { for (const k in PANEL) { const el = $(PANEL[k]); if (el) el.hidden = k !== v; } }
  function board(fn, ...args) {
    const NB = window.NicheBoard;
    if (!S.board || !NB || typeof NB[fn] !== "function") return;
    try { NB[fn](...args); } catch (e) { try { console.warn("[nicheapp] the research board failed in", fn, e); } catch (x) {} }
  }
  function route(view, inner) {
    setView(view); S.inner = clean(view, inner); S.leaving = false;
    setHash(); mark();
    if (PANEL[view]) {                                    // a board panel: the frame is emptied (one page at a time, nothing polls behind it)
      clearInterval(watchT); watchT = null; lastDoc = null;
      fr.hidden = true; fr.classList.add("wait"); loading.hidden = true;
      frameTo("about:blank");                             // (also when it shows nothing yet: a page still loading there is cancelled)
      panels(view);
      board("show", view, S.inner);
      give();
      return;
    }
    panels(null); fr.hidden = false;
    const u = urlFor(view, S.inner), w = frameWin();
    hide();
    if (w) {
      let same = false;
      try { same = w.location.pathname === FRAME[view] && w.location.search === "?embed=1"; } catch (e) {}
      try {
        w.location.replace(u);                            // replace: the browser's Back button leaves the window
        if (same && S.inner) w.location.reload();         // only a new #part: the page loads again so it opens that part
      } catch (e) { fr.src = u; }
    } else frameTo(u);                                    // (an emptied frame, or its first page)
    watch();
  }
  function pick(view) { if (view === S.view && (PANEL[view] || frameWin())) return; route(view, ""); }
  function pickStep(step) { if (STEP_OF[S.view] === step) return; route(first(step), ""); }

  // the new page in the frame: its header hidden, its step marked, then shown (looked for from its first bytes: no flash of its header)
  function prep() {
    let d;
    try { d = fr.contentDocument; } catch (e) { return false; }
    if (!d || d === lastDoc || d.URL === "about:blank" || !d.documentElement) return false;
    lastDoc = d;
    const w = d.defaultView;
    let path = "", inner = "";
    try { path = w.location.pathname; inner = w.location.hash.slice(1); } catch (e) { return false; }
    const v = viewOf(path, inner);
    if (!v) { away(w); return true; }
    S.leaving = false;
    try {
      if (!d.getElementById("nicheapp-embed")) {
        const st = d.createElement("style"); st.id = "nicheapp-embed"; st.textContent = EMBED_CSS; (d.head || d.documentElement).appendChild(st);
      }
    } catch (e) {}
    try { w.addEventListener("pagehide", () => { if (lastDoc === d) { hide(); watch(); } }); } catch (e) {}
    try { d.addEventListener("click", outLink, true); } catch (e) {}
    try { d.addEventListener("pointerdown", () => closeMenus(null), true); } catch (e) {}   // a click in the page = outside the menus
    if (v !== S.view) { setView(v); mark(); }
    S.inner = inner; setHash();
    follow(d, w);
    if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", shown, { once: true }); else shown();
    return true;
  }
  // a page outside the 5 steps came into the frame: it opens in a new tab and the step's page comes back
  function away(w) {
    let u = "";
    try { const x = new URL(w.location.href); x.searchParams.delete("embed"); u = x.pathname + x.search + x.hash; } catch (e) {}
    const again = Date.now() - S.awayAt < 1500;           // (never a loop of tabs)
    S.awayAt = Date.now(); S.leaving = true;
    if (u && !again) openTab(u);
    const back = urlFor(S.view, S.inner);                 // (lastDoc stays this page: only the next document is prepared)
    try { w.location.replace(back); } catch (e) { fr.src = back; }
    hide(); watch();
  }
  // <a target="_parent|_top"> in a framed page (Autopilot's proxy links, My voices' step links): never the whole window
  function outLink(e) {
    if (e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    const a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
    if (!a) return;
    const tg = String(a.getAttribute("target") || "").toLowerCase();
    if (tg !== "_parent" && tg !== "_top") return;
    let u;
    try { u = new URL(a.href, location.href); } catch (x) { return; }   // (a.href: already resolved against the framed page)
    e.preventDefault();
    const h = inWindow(u);
    if (h === null) openTab(u.href);
    else if (h.indexOf("focus=") >= 0) location.hash = h;   // (a link with a focus part: focus.js takes it, then the router)
    else nav(h);
  }
  // the page changes its own #part without a new load (the Niche Finder's #sat=<key>, #board=<name>, #bp=<id>): into the address too
  function follow(d, w) {
    const sync = () => {
      try {
        if (lastDoc !== d) return;
        const inner = w.location.hash.slice(1), v = viewOf(w.location.pathname, inner) || S.view;
        if (v !== S.view) { setView(v); mark(); }
        S.inner = inner; setHash();
      } catch (e) {}
    };
    try {
      ["replaceState", "pushState"].forEach(k => {
        const f = w.history[k];
        w.history[k] = function () { const r = f.apply(this, arguments); sync(); return r; };
      });
      w.addEventListener("hashchange", sync); w.addEventListener("popstate", sync);
    } catch (e) {}
  }
  function watch() {
    clearInterval(watchT);
    const t0 = Date.now();
    watchT = setInterval(() => {
      const done = prep();
      if (done || Date.now() - t0 > WATCH_MS) { clearInterval(watchT); watchT = null; if (!done && !fr.hidden) show(); }
    }, 30);
  }
  // a page this studio does not have yet (it started before an update): the restart banner (/static/restart.js), never a blank page
  function shown() { const d = lastDoc; if (d && window.StudioUpdate && StudioUpdate.isNotFound(d)) { missing(d); return; } show(); }
  function missing(d) {
    fr.classList.add("wait"); loading.hidden = false; loading.textContent = t("ideation.missing");
    if (missingDoc === d) return;
    missingDoc = d;
    try { StudioUpdate.need(VNAME[S.view](), location.pathname + location.hash); } catch (e) {}
  }
  fr.addEventListener("load", () => {
    if (fr.hidden) return;
    prep();
    let d = null;
    try { d = fr.contentDocument; } catch (e) {}
    if ((d && d.URL === "about:blank") || S.leaving) return;
    if (d && window.StudioUpdate && StudioUpdate.isNotFound(d)) { missing(d); return; }
    show();                                               // (a fallback - prep() normally showed it already)
  });

  // a new tab for a page outside the window; a browser that kept it from opening: one link in the sentence strip instead
  function openTab(u) {
    let w = null;
    try { w = window.open(u, "_blank"); } catch (e) {}
    if (w) { try { w.opener = null; } catch (e) {} return true; }
    S.tab = String(u); drawSay();
    return false;
  }

  // ------------------------------------------------------------------------------------------------ the bar
  function mark() {
    const step = STEP_OF[S.view];
    for (const s of STEPS) {
      const b = $("st-" + s), on = s === step;
      if (!b) continue;
      b.setAttribute("aria-selected", on ? "true" : "false");
      b.tabIndex = on ? 0 : -1;
      b.classList.toggle("on", on);
    }
    $("stage").setAttribute("aria-labelledby", "st-" + step);
    document.title = t("na.bar.doc_title", { step: STEP_NAME[step]() });
    fr.title = VNAME[S.view]();
    const vs = VIEWS[step].filter(available), box = $("views");
    box.hidden = vs.length < 2;
    box.innerHTML = vs.length < 2 ? "" : vs.map(v => `<button type="button" class="vw${v === S.view ? " on" : ""}" data-view="${v}" aria-pressed="${v === S.view}">${esc(VNAME[v]())}</button>`).join("");
    $("hint").textContent = HINT[step]();
    drawBar();
  }
  function running() {
    const out = [];
    for (const s of sections()) if (s.run && !s.run.error) out.push(t("na.bar.pill_feed", { name: s.name || "" }));
    if (S.start && S.start.running) out.push(t("na.bar.pill_start"));
    for (const j of listOf(S.niche, "jobs"))
      if (j.status === "running" || j.status === "queued")
        out.push(t("na.bar.pill_niche", { what: I18N.has("niche.job." + j.kind) ? t(`niche.job.${j.kind}`) : String(j.kind || "") }));
    for (const r of listOf(S.scripts, "requests")) if (r.status === "running") out.push(t("na.bar.pill_script"));
    return out;
  }
  function pillNow() {
    if (S.lock) return [S.lock, "err"];
    if (S.off) return [t("na.bar.pill_offline"), "err"];
    const run = running(), wait = waiting(S.niche).length + waiting(S.scripts).length;
    const what = run.length > 1 ? t("na.bar.pill_more", { what: run[0], n: run.length - 1 }) : run[0] || "";
    if (wait) return [what ? t("na.bar.pill_wait_run", { what }) : t("na.bar.pill_wait"), "go"];
    return [what, what ? "run" : ""];
  }
  const nicheCmd = () => t("na.bar.cmd_niche") + (S.niche && S.niche.root ? " - " + t("na.bar.folder_niche", { root: S.niche.root }) : "");
  const scriptsCmd = () => t("scripts.cmd.process") + (S.scripts && S.scripts.root ? " - " + t("scripts.ask.folder", { root: S.scripts.root }) : "");
  function sayRows() {
    const rows = [], wn = waiting(S.niche), ws = waiting(S.scripts), sh = newestScript();
    if (wn.length) rows.push({ k: "niche", sig: wn.map(r => r.id).join(","), text: t("na.bar.say_niche"), cmd: nicheCmd() });
    if (ws.length) rows.push({ k: "scripts", sig: ws.map(r => r.id).join(","), text: t("na.bar.say_scripts"), cmd: scriptsCmd() });
    if (STEP_OF[S.view] === "make" && sh && sh.short)       // (its line: for after the Script Reaper's Send - until then nothing waits)
      rows.push({ k: "shorts", sig: String(sh.id || ""), text: t("na.bar.say_shorts", { send: t("scripts.send") }), cmd: shortCmd(sh) });
    if (S.tab) rows.push({ k: "tab", sig: S.tab, text: t("na.err.tab"), link: S.tab });
    return rows.filter(r => S.hid[r.k] !== r.sig);
  }
  function drawSay() {
    const rows = sayRows(), box = $("say");
    S.rows = rows;
    const html = rows.map((r, i) => `<div class="sayr"><span class="sayt">${esc(r.text)}</span>` +
      (r.link ? `<a href="${esc(r.link)}" target="_blank" rel="noopener" data-tab="1">${esc(t("na.err.tab_link"))}</a>`
              : `<code>${esc(r.cmd)}</code><button type="button" class="ghost sm" data-copy="${i}">${esc(t("common.copy"))}</button>`) +
      `<button type="button" class="x" data-hide="${i}" title="${esc(t("common.close"))}" aria-label="${esc(t("common.close"))}">&times;</button></div>`).join("");
    box.hidden = !rows.length;
    if (html !== S.sayHtml) { S.sayHtml = html; box.innerHTML = html; }   // (never drawn again while nothing changed: a Copy keeps its "Copied ✓")
  }
  function drawGo() {
    const b = $("go"), step = STEP_OF[S.view];
    let kind, label;
    if (step === "make") {
      if (shortNow()) { kind = "shorts"; label = t("na.bar.go_shorts", { cmd: shortCmd(newestScript()) }); }
      else { kind = "editor"; label = S.opening ? t("na.bar.go_opening") : t("na.bar.go_editor"); }
    } else { kind = NEXT[step]; label = GO[kind](); }
    b.dataset.go = kind;
    if (b.dataset.copyLabel === undefined && b.textContent !== label) b.textContent = label;   // (not while it says "Copied ✓")
    b.title = kind === "editor" ? t("na.bar.go_editor_title") : "";
    b.disabled = !!S.opening;
  }
  function drawPicker() {
    const p = picked();
    $("pickT").textContent = p ? String(p.name || p.id) : t("na.bar.pick_none");
    if ($("pickList").hidden) return;
    const meta = s => {
      const read = s.refreshed ? t("na.bar.pick_read", { ago: I18N.ago(s.refreshed) }) : t("na.bar.pick_unread");
      const kind = s.kind === "long" ? t("feeds.sec.kind_long") : s.kind === "shorts" ? t("feeds.sec.kind_shorts") : "";
      return kind ? kind + " · " + read : read;
    };
    $("pickList").innerHTML = sections().map(s => `<button type="button" class="prow${p && s.id === p.id ? " on" : ""}" data-sid="${esc(s.id)}"><b>${esc(s.name || s.id)}</b><span>${esc(meta(s))}</span></button>`).join("")
      + `<button type="button" class="prow new" data-new="1">${esc(t("na.bar.pick_new"))}</button>`;
  }
  function drawBar() {
    if (!S.view) return;
    drawPicker();
    const [words, kind] = pillNow(), pill = $("pill");
    pill.textContent = words; pill.title = words; pill.className = "pill" + (kind ? " " + kind : "");   // (title: the whole text when it is cut short)
    drawGo(); drawSay();
  }
  function togglePicker(open) {
    const box = $("pickList");
    open = open == null ? box.hidden : !!open;
    box.hidden = !open;
    $("pickB").setAttribute("aria-expanded", String(open));
    if (open) drawPicker();
  }
  const setShow = on => { $("setDr").hidden = !on; $("setB").setAttribute("aria-expanded", String(on)); };
  function closeMenus(target) {
    const inside = (a, b) => !!target && (a.contains(target) || b.contains(target));
    if (!$("pickList").hidden && !inside($("pickList"), $("pickB"))) togglePicker(false);
    if (!$("setDr").hidden && !inside($("setDr"), $("setB"))) setShow(false);
  }
  const copyFor = (text, btn) => copyText(text, { btn, title: t("idx.common.copy_for_claude") });

  // step 5: the Editor in its own window (the tab bar's Editor tab does the same); no window here = /editor in a tab
  async function openEditor() {
    if (S.opening) return;
    S.opening = true; drawGo();
    const r = await api("/api/editor/open", {});
    S.opening = false; drawGo();
    const no = refused(r);
    if (no) { say(no); return; }
    if (r.status === 0) { say(t("na.err.offline")); return; }
    if (!(r.ok && r.data.window === true)) openTab("/editor");
    else if (r.data.already === true) say(t("appwin.editor_open"));   // (the Editor window that opened when Claude started: no second one)
  }

  // ------------------------------------------------------------------------------------------------ the pill's reads
  async function poll() {
    if (S.lock) return;
    if (S.polling) { S.again = true; return; }            // (one at a time: one asked for meanwhile runs right after it)
    S.polling = true; S.again = false;
    const nicheToo = !NICHE_VIEWS[S.view];                // (a Niche Finder page in the frame reads GET /api/niche itself)
    const urls = ["/api/feeds?auto=0", "/api/start", "/api/scripts"].concat(nicheToo ? ["/api/niche"] : []);
    let res;
    try { res = await Promise.all(urls.map(u => api(u))); } finally { S.polling = false; }
    const no = res.map(refused).find(Boolean);
    if (no) { S.lock = no; drawBar(); return; }           // its own words; nothing asks again
    S.off = res.every(r => r.status === 0);
    if (res[0].ok) S.feeds = res[0].data;
    if (res[1].ok) S.start = res[1].data;
    if (res[2].ok) S.scripts = res[2].data;
    if (NICHE_VIEWS[S.view]) S.niche = null;              // a Niche Finder page is in the frame now (also one that came while this ran)
    else if (nicheToo && res[3].ok) S.niche = res[3].data;
    drawBar();
    if (S.again) { S.again = false; poll(); }
  }

  // ------------------------------------------------------------------------------------------------ the research board (nicheboard.js)
  function mountBoard() {
    const NB = window.NicheBoard;
    if (!NB || typeof NB.mount !== "function") return false;
    try { NB.mount({ app: window.NicheApp, el: { videos: $("vBoard"), saved: $("vSaved"), channel: $("chCard"), tx: $("txPanel") } }); return true; }
    catch (e) { try { console.warn("[nicheapp] the research board did not start - its pages stay hidden:", e); } catch (x) {} return false; }
  }
  window.NicheApp = Object.freeze({
    go: hash => nav(hash),
    view: () => ({ step: STEP_OF[S.view] || "", view: S.view, inner: S.inner }),
    niche: () => picked(),
    niches: () => sections().slice(),
    feeds: () => S.feeds,
    inner: part => { if (!PANEL[S.view]) return; S.inner = clean(S.view, part); setHash(); },
    copy: (text, btn) => copyFor(String(text == null ? "" : text), btn),
  });

  // ------------------------------------------------------------------------------------------------ "Claude: here" (static/focus.js)
  // focus.js takes "&focus=<name>" off this window's address first (the router reads a clean #part, the page is never reloaded) and hands
  // the name here: the window's own anchor is ringed here, any other goes to the page in the frame once it shows
  function give() {
    if (!want) return;
    const k = want; want = null;
    try { const w = frameWin(); if (w && w.FocusRing && viewOf(w.location.pathname, w.location.hash.slice(1)) === k.view) w.FocusRing.show(k.name); } catch (e) {}
  }
  const ownAnchor = n => { try { return !!document.querySelector('[data-focus="' + n + '"]'); } catch (e) { return false; } };
  if (window.FocusRing) FocusRing.handoff(n => {
    if (ownAnchor(n)) { FocusRing.show(n); return; }
    want = { name: n, view: parse(location.hash).view };
    if (!fr.classList.contains("wait")) give();
  });

  // ------------------------------------------------------------------------------------------------ what the member does
  const stepBtns = STEPS.map(s => $("st-" + s));
  stepBtns.forEach((b, i) => {
    b.addEventListener("click", () => pickStep(STEPS[i]));
    b.addEventListener("keydown", e => {                  // the arrows follow the row (right to left in Arabic)
      const f = document.documentElement.dir === "rtl" ? -1 : 1;
      const k = { ArrowRight: i + f, ArrowLeft: i - f, Home: 0, End: STEPS.length - 1 }[e.key];
      if (k === undefined) return;
      e.preventDefault();
      stepBtns[(k + STEPS.length) % STEPS.length].focus();
    });
  });
  $("views").addEventListener("click", e => { const b = e.target.closest ? e.target.closest("[data-view]") : null; if (b && STEP_OF[b.dataset.view]) pick(b.dataset.view); });
  $("go").addEventListener("click", () => {
    const k = $("go").dataset.go;
    if (k === "editor") return openEditor();
    if (k === "shorts") { delete S.hid.shorts; drawSay(); return copyFor(shortCmd(newestScript()), $("go")); }
    if (VIEWS[k]) pickStep(k);
  });
  $("pickB").addEventListener("click", () => togglePicker());
  $("pickList").addEventListener("click", e => {
    const b = e.target.closest ? e.target.closest("[data-sid],[data-new]") : null;
    if (!b) return;
    togglePicker(false);
    if (b.dataset.new) return pickStep("find");
    S.sid = b.dataset.sid; mem.set(SID_KEY, S.sid);
    drawBar();
    board("niche", picked());
  });
  $("say").addEventListener("click", e => {
    const c = e.target.closest ? e.target.closest("[data-copy],[data-hide],[data-tab]") : null;
    if (!c) return;
    if (c.dataset.tab) { S.tab = ""; setTimeout(drawSay, 0); return; }   // (the link itself opens the page)
    const r = S.rows[+(c.dataset.copy != null ? c.dataset.copy : c.dataset.hide)];
    if (!r) return;
    if (c.dataset.copy == null) { if (r.k === "tab") S.tab = ""; else S.hid[r.k] = r.sig; drawSay(); return; }
    copyFor(r.cmd, c);
  });
  $("setB").addEventListener("click", () => {
    const sel = $("setLang");
    if (!sel.dataset.filled) { sel.innerHTML = (I18N.langs || []).map(l => `<option value="${esc(l.code)}"${l.code === I18N.lang ? " selected" : ""}>${esc(l.name || l.code)}</option>`).join(""); sel.dataset.filled = "1"; }   // (each language in its own name)
    setShow($("setDr").hidden);
  });
  $("setX").addEventListener("click", () => setShow(false));
  // the language reloads the whole window: text typed in it (a board panel) or in the frame's page (a Script Reaper request, a Niche
  // Finder search, saturation numbers) is asked about first, as the studio's globe does (i18n.js typed())
  $("setLang").addEventListener("change", async () => {
    const sel = $("setLang"), code = sel.value;
    if (code === I18N.lang) return;
    let typed = false;
    try {
      const w = frameWin();
      typed = !!((I18N.typed && I18N.typed()) || (w && w.I18N && w.I18N.typed && w.I18N.typed()));
    } catch (e) {}
    if (typed && !await ask(t("lang.reload_warn"), { ok: t("lang.reload_ok") })) { sel.value = I18N.lang; return; }
    I18N.set(code);
  });
  document.addEventListener("pointerdown", e => closeMenus(e.target), true);
  document.addEventListener("keydown", e => {
    if (e.key !== "Escape" || document.querySelector(".askbg,#copybox")) return;
    if (!$("pickList").hidden) { togglePicker(false); $("pickB").focus(); }
    else if (!$("setDr").hidden) { setShow(false); $("setB").focus(); }
  });
  window.addEventListener("hashchange", () => {
    const p = parse(location.hash);
    if (window.FocusRing && FocusRing.took && FocusRing.took() && p.view === S.view) { setHash(); return; }   // a focus-only change: the page stays
    if (p.view !== S.view || p.inner !== S.inner) route(p.view, p.inner); else setHash();
  });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) poll(); });
  try { const ttl = document.querySelector("title"); if (ttl) ttl.removeAttribute("data-i18n"); } catch (e) {}   // (mark() writes the title)

  // ------------------------------------------------------------------------------------------------ start
  (async () => {
    S.board = mountBoard();
    let tm = null;
    const f = await Promise.race([api("/api/feeds?auto=0"), new Promise(r => { tm = setTimeout(() => r(null), LAND_MS); })]);
    clearTimeout(tm);
    if (f && refused(f)) S.lock = refused(f);
    else if (f && f.ok) S.feeds = f.data;
    nav(location.hash);
    poll();
    setInterval(() => { if (!document.hidden) poll(); }, POLL_MS);
  })();
})();
