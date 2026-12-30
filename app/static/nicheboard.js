// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* The Niche window's research board (2026-12-01, the owner: "all the features related to niche, search and the algorithm feeds in
   a different app, like the Editor app"). NicheBoard.mount() fills the window's four places (app/static/nicheapp.html):
     #vBoard   All videos: every video the studio already read for the member (feeds, past searches, this week's breakouts, Shorts
               winners, watch pages and Script Reaper sources read before) as Long / Shorts tabs - never one list (a 61-180 s video
               with nothing else that says Short has its own "type not known" tab); each tab reads its own answer
               (?type=long|shorts|unknown: the newest 1,500 of that type). Filters that each say how many of the tab have their
               number (a video without it drops out of that filter, nothing is guessed); sorts that rank only the ages where they
               mean something (views per hour: uploads up to 30 days old; small channel - big views: up to 90 days; x never on a
               fallback row; the rest follow after a divider, not ranked); bucket ages ("2 weeks ago") marked "about"; the read
               time on the numbers (and "up to N d older" when a source keeps older numbers); 60 cards at a time + Show more (no
               endless scroll); the New outliers strip on top; one video's similar videos (YouTube's up-next list a feed refresh
               kept). A video the member hid in a feed (Not for me: it, or its channel) never shows
     #vSaved   Saved: one read-only list of what the member kept - saved videos, Saved channels, analysed channels, saturation
               checks, comment sets, past searches, idea boards, niche blueprints - each opening where it lives. A route that
               answers 404 (the blueprint switched off) or fails hides its group; nothing at all hides the place
     #chCard   the channel card: a full read (its numbers with their read time - the long-video ones and the Shorts' own under
               their own headings, never one read as the whole channel's -, checks, opportunity - not scored on a thin card -, the
               money and the Partner bar as ranges marked estimate - only here, never on a video), a light read (its own numbers,
               "age not read", "at least" on a weekly rate its list cut short), or "never read"; its newest uploads, newest Shorts
               and top outliers ("so far" on an x still growing)
     #txPanel  the transcript panel: READ-ONLY - chapters, timed lines, most-replayed peaks. No whole-text Copy (the owner decides
               that one). Titles and transcripts are other people's words: drawn as text, never run, never put into a request
   Reads files only: GET /api/nicheapp/videos?type=, /channel/<cid>, /transcript/<vid>, /similar/<vid> (app/nicheapp_api.py; its
   errors are codes, worded here) and, for Saved, GET /api/feeds?auto=0 (ALWAYS ?auto=0: the plain GET starts the daily feed
   refresh), /api/start, /api/niche, /api/niche/boards, /api/niche/blueprint. Never GET /api/alerts or /api/autopilot (both hide
   feed items). Nothing is polled: the window stays open for days, so a list is read again only when it is shown again - Saved each
   time it shows, a tab of All videos when its last read is over a minute old (also when the window comes back to the front), its
   cards, tab, sort, filters and Show more kept while it reads. A tab's label counts the videos it can show (never a hidden one).
   Buttons = the existing routes, on the member's own click: Save / Not for me (POST /api/feeds/<sid>/save | hide, DELETE
   /api/feeds/saved/<vid>) on FEED rows only (another row would be saved as a bare id and steer the feed off its niche), Script
   (POST /api/scripts/request {kind: "catalog", url}), Is it saturated? (POST /api/niche/saturation {link}); on the channel card
   Similar channels / Is it saturated? / Analyze with Claude / Get ideas / Mine comments (the Niche Finder's own jobs). A 423 (the
   48-hour update rule) shows the studio's own words and is never retried.

   The Niche window (app/static/nicheapp.js) calls NicheBoard.mount({app: NicheApp, el: {videos, saved, channel, tx}}) once,
   NicheBoard.show(view, part) each time it shows one of those panels (its router shows one at a time - the board never touches their
   hidden - and keeps each panel's state in its address: #channel:<cid>, #tx:<vid>, #videos:sim=<vid>; the board asks for them through
   NicheApp.go / inner) and NicheBoard.niche(section) when the member picks another niche (NicheApp.niche() too). On another page:
   mount({board, saved, channel, transcript: an element or a selector, sid, go(hash)}), or nothing (a page with #vBoard mounts it by
   itself; there Saved hides when it holds nothing). A second mount() takes the new options, never a second set of listeners. The
   videos are read when the board or Saved first shows (show(), or when it scrolls into view). Also refresh() | setNiche(sid) |
   openChannel(cid) | openTranscript(vid) | openSimilar(vid), and window.dispatchEvent(new CustomEvent("nicheapp:niche", {detail: {sid}})).
   Self-test: tools/nicheboard_selftest.py (node, against sample answers; with tools/fixtures/nicheapp_sample.json, A's too). */
(function (G) {
  "use strict";
  const PAGE = 60, VPH_DAYS = 30, VPS_DAYS = 90, STRIP = 12, GROUP = 8, PREF = "yta_nicheboard", STALE = 60e3, MIN_N = 8;
  const FEEDS = "/api/feeds?auto=0";                   // (never the plain GET /api/feeds: it starts the daily refresh = YouTube reads)
  const TYPES = ["long", "shorts", "unknown"], CK = { long: "long", shorts: "shorts", unknown: "type_unknown" };   // (counts' names)
  const VID = /^[\w-]{11}$/, CID = /^UC[\w-]{22}$/, HKEY = /^[\w-]{1,120}$/;
  const isNum = v => typeof v === "number" && isFinite(v);
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const big = v => (isNum(v) ? I18N.compact(v) : "–");
  const xx = v => I18N.num(v, { maximumFractionDigits: v >= 10 ? 0 : v >= 1 ? 1 : 2 });     // 12 / 3.2 / 0.05
  const ago = ts => (isNum(ts) && ts > 0 ? I18N.ago(ts) : "");
  const clk = s => (isNum(s) && s > 0 ? I18N.clock(s) : "");
  const ytv = id => "https://youtu.be/" + id;
  const ytc = cid => "https://www.youtube.com/channel/" + cid;
  function ageWords(d) {                                // 5 h / 12 d / 14 mo, in the member's language
    if (!isNum(d)) return "";
    if (d < 1) return tn("feeds.age.hours", Math.max(1, Math.round(d * 24)));
    return d < 60 ? tn("feeds.age.days", Math.round(d)) : tn("niche.months", Math.round(d / 30.4));
  }

  // ------------------------------------------------------------------ the rows (pure: the self-test runs these in node)
  const tabOf = r => (r.short === true ? "shorts" : r.short === false ? "long" : "unknown");
  const ageHi = r => (isNum(r.age_hi) ? r.age_hi : isNum(r.age_days) ? r.age_days : null);      // the oldest it can be
  const ageOf = r => (isNum(r.age_days) ? r.age_days : isNum(r.age_lo) ? r.age_lo : null);
  function feedSid(r, sid) {                            // the My feeds section a row comes from (the picked niche first) - or null
    const f = (Array.isArray(r.src) ? r.src : []).filter(s => s && s.kind === "feed" && s.sid);
    return f.length ? (f.find(s => s.sid === sid) || f[0]).sid : null;
  }
  const FIL = {                                         // the filters: has = the row has the number, pass = it passes the choice
    subs: { opts: [1e4, 5e4, 1e5, 5e5], has: r => isNum(r.subs), pass: (r, v) => r.subs < v },
    views: { opts: [1e4, 1e5, 1e6], has: r => isNum(r.views), pass: (r, v) => r.views > v },
    age: { opts: [7, 30, 90], has: r => ageHi(r) != null, pass: (r, v) => ageHi(r) <= v },
    chage: { opts: [6, 12], has: r => isNum(r.ch_age_m), pass: (r, v) => r.ch_age_m < v },
    len: { opts: [8, 20], has: r => isNum(r.secs), pass: (r, v) => r.secs >= v * 60 },
    faceless: { flag: true, has: r => r.faceless === true || r.faceless === false, pass: r => r.faceless === true },
    niche: { flag: true, has: (r, sid) => !!sid && Array.isArray(r.niches) && r.niches.includes(sid), pass: (r, v, sid) => Array.isArray(r.niches) && r.niches.includes(sid) },
    far: { flag: true, has: r => r.prox === "far", pass: r => r.prox !== "far" },   // (a row with no feed mark is never far)
  };
  const ORDER = ["subs", "views", "age", "chage", "len", "faceless", "niche", "far"];
  const defaults = () => ({ subs: 0, views: 0, age: 0, chage: 0, len: 0, faceless: false, niche: false, far: true });
  function pass(r, f, sid) {
    for (const k of ORDER) {
      const v = f[k], F = FIL[k];
      if (!v || (k === "niche" && !sid)) continue;
      if (!F.flag && !F.has(r, sid)) return false;      // no number: out of this filter, never guessed
      if (!F.pass(r, v, sid)) return false;
    }
    return true;
  }
  const SORT = {                                        // rank = the rows this sort can rank; the others follow, not ranked
    vph: { rank: r => isNum(r.vph) && ageHi(r) != null && ageHi(r) <= VPH_DAYS, val: r => r.vph },
    xc: { rank: r => isNum(r.xc) && !r.fallback, val: r => r.xc },
    xn: { rank: r => isNum(r.xn) && !r.fallback, val: r => r.xn },
    vps: { rank: r => isNum(r.vps) && ageHi(r) != null && ageHi(r) <= VPS_DAYS, val: r => r.vps },
    new: { rank: r => ageOf(r) != null, val: r => -ageOf(r) },
    views: { rank: r => isNum(r.views), val: r => r.views },
  };
  const SK = ["vph", "xc", "xn", "vps", "new", "views"];
  function order(rows, key) {
    const S = SORT[key] || SORT.vph, ranked = [], rest = [];
    for (const r of rows) (S.rank(r) ? ranked : rest).push(r);
    ranked.sort((a, b) => S.val(b) - S.val(a) || (b.views || 0) - (a.views || 0));
    rest.sort((a, b) => (ageOf(a) == null ? 1e9 : ageOf(a)) - (ageOf(b) == null ? 1e9 : ageOf(b)));
    return { ranked, rest };
  }
  function acts(r, sid) {                               // the buttons a row may have
    const a = [];
    if (feedSid(r, sid)) a.push("save", "hide");        // feed rows only
    a.push("script", "sat");
    if (CID.test(String(r.cid || ""))) a.push("channel");
    if (r.tx) a.push("tx");
    if (r.sim) a.push("sim");
    return a;
  }

  // ------------------------------------------------------------------ the state (one board per page)
  const B = {};
  function reset() {
    Object.assign(B, { o: {}, el: {}, bound: [], types: {}, byId: new Map(), strip: [], counts: null, tab: "long", tabSet: false,
      f: defaults(), sort: "vph", shown: PAGE, sid: null, feeds: null, saved: null, gopen: new Set(), sim: null, simById: new Map(),
      ch: null, tx: null, msg: { board: "", saved: "", channel: "", tx: "" }, sent: new Set(), satSent: new Set(), busy: new Set(),
      woke: false, io: null, jobs: [], prefs: false, savedP: null, savedAt: 0 });
  }
  reset();
  const app = () => (B.o.app && typeof B.o.app === "object" ? B.o.app : null);   // the Niche window (window.NicheApp): it shows the panels
  function curSid() {                                   // the niche picked in the window: an option, the window's own picker, setNiche()
    try {
      const s = B.o.sid !== undefined ? B.o.sid : B.o.niche;
      if (typeof s === "function") return s() || null;
      const A = app();
      if (s === undefined && A && typeof A.niche === "function") { const x = A.niche(); return (x && typeof x === "object" ? x.id : x) || null; }
    } catch (e) { /* the window's answer failed: the last niche set */ }
    return B.sid;
  }
  const track = p => { B.jobs.push(p); return p; };
  async function settle() { while (B.jobs.length) await Promise.allSettled(B.jobs.splice(0)); }
  const allRows = () => [].concat(...TYPES.map(k => (B.types[k] && B.types[k].rows) || []));

  const CODES = { read: () => t("na.board.errc.read"), id: () => t("na.board.errc.id") };   // (the codes the window's routes answer)
  async function api(u, o) {
    const f = B.o.fetch || G.fetch;
    const r = await f.call(G, u, o);                     // (the window's own fetch wants the window as this)
    let j = null, whole = true;
    try { j = await r.json(); } catch (e) { j = null; whole = false; }
    if (!r.ok) {
      const said = j && typeof j.error === "string" ? j.error : "";
      const code = /^[a-z_]{1,24}$/.test(said);         // the window's own routes answer a code ("read", "id"): worded here
      const e = new Error(said && !code ? said : code && CODES[said] ? CODES[said]() : t("na.board.err_http", { status: r.status }));
      e.status = r.status; e.body = j;
      throw e;
    }
    if (!whole) {                                        // a 2xx answer that did not arrive whole (the connection cut on the way: the
      const e = new Error(t("na.board.err_cut"));        //  1 MB list on the owner's PC, 2026-12-01) is an error the loader reads
      e.status = r.status; e.cut = true;                 //  again - never an empty board that says "No videos yet"
      throw e;
    }
    return j || {};
  }
  const post = (u, body) => api(u, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
  const askBox = async (q, o) => (typeof G.ask === "function" ? !!(await G.ask(q, o)) : false);
  function go(h) {                                      // "channel:<cid>", "tx:<vid>", "scripts", "niche", "niche:sat=<key>" ...
    if (!h) return;
    const A = app();
    if (A && typeof A.go === "function") { try { A.go("#" + h); return; } catch (e) { /* the window's router failed: below */ } }
    if (typeof B.o.go === "function") { try { B.o.go(h); return; } catch (e) { /* the page's router failed: the hash below */ } }
    try { G.location.hash = h; } catch (e) { /* no page (the self-test) */ }
  }
  function inner(part) { const A = app(); if (A && typeof A.inner === "function") try { A.inner(part); } catch (e) { /* the address stays */ } }
  function prefsLoad() {
    if (B.prefs) return;
    B.prefs = true;
    try {
      const p = JSON.parse(G.localStorage.getItem(PREF) || "null");
      if (!p) return;
      if (TYPES.includes(p.tab)) { B.tab = p.tab; B.tabSet = true; }
      if (SORT[p.sort]) B.sort = p.sort;
      for (const k of ORDER) if (p.f && k in p.f) B.f[k] = FIL[k].flag ? !!p.f[k] : (FIL[k].opts.includes(+p.f[k]) ? +p.f[k] : 0);
    } catch (e) { /* no storage here: the defaults */ }
  }
  function prefsSave() { try { G.localStorage.setItem(PREF, JSON.stringify({ tab: B.tab, sort: B.sort, f: B.f })); } catch (e) { /* none */ } }

  // ------------------------------------------------------------------ reading
  const stale = at => !(isNum(at) && Date.now() - at < STALE);   // (a list read over a minute ago is read again when it shows again)
  function tabCount(tp) {                               // a tab's label = the videos it can show: a video hidden in a feed never counts
    const T = B.types[tp], ok = !!T && T.state === "ok", c = (ok && T.counts) || B.counts;
    const all = c && isNum(c[CK[tp]]) ? c[CK[tp]] : c && tp === "unknown" && isNum(c.unknown) ? c.unknown : null;
    if (ok && !(isNum(all) && T.counts && isNum(T.counts.shown) && all > T.counts.shown)) return T.rows.length;   // read whole: its cards
    return isNum(all) ? all : ((T && T.rows) || []).length;   // (not read yet, or capped to the newest: the studio's count of that type)
  }
  function take(tp, a) {
    a = a && typeof a === "object" ? a : {};
    const seen = new Set();                            // (one row per id; a video hidden in a feed never shows; that tab's type only)
    const rows = (Array.isArray(a.rows) ? a.rows : []).filter(r => r && VID.test(String(r.id || "")) && r.hidden !== true && tabOf(r) === tp
      && !seen.has(r.id) && seen.add(r.id));
    B.types[tp] = { state: "ok", rows, counts: a.counts && typeof a.counts === "object" ? a.counts : null, at: Date.now() };
    if (B.types[tp].counts) B.counts = B.types[tp].counts;
    const strip = (Array.isArray(a.strip) ? a.strip : []).map(x => (typeof x === "string" ? B.byId.get(x) || rows.find(r => r.id === x)
      : x && VID.test(String(x.id || "")) && x.hidden !== true ? x : null)).filter(Boolean).slice(0, STRIP);
    B.byId = new Map(allRows().map(r => [r.id, r]));
    B.strip = strip.map(x => B.byId.get(x.id) || x);
    for (const x of B.strip) if (!B.byId.has(x.id)) B.byId.set(x.id, x);
  }
  const AGAIN = [1500, 4000];                          // (ms before the 2nd and the 3rd read of a list that did not arrive)
  async function loadType(tp, quiet) {                 // quiet: a tab read before is read again - its cards stay up until the answer
    const old = B.types[tp], keep = !!quiet && !!old && old.state === "ok";
    if (keep) old.at = Date.now();                     // (a second show within the minute reads nothing)
    else { B.types[tp] = { state: "loading", rows: [] }; draw("board"); }
    const mine = B.types[tp];
    for (let k = 0; ; k++) {
      try { take(tp, await api("/api/nicheapp/videos?type=" + tp)); break; }
      catch (e) {
        const waits = Array.isArray(B.o.again) ? B.o.again : AGAIN;    // (the self-test's own short waits)
        if ((e.cut || !e.status) && k < waits.length) {  // cut on the way, or no answer at all (fetch's own failure has no status: the
          await new Promise(ok => setTimeout(ok, waits[k]));   // studio restarting, a reset): read again by itself, twice
          if (B.types[tp] !== mine) return;              // (a Try again or another read took this tab over meanwhile)
          continue;
        }
        const err = e.message || String(e);
        if (keep) Object.assign(old, { at: Date.now(), qerr: err });   // (the cards read before stay, the error above them)
        else B.types[tp] = { state: "error", rows: [], err };
        break;
      }
    }
    if (!B.tabSet && tp === B.tab && B.types[tp].state === "ok" && !B.types[tp].rows.length) {   // nothing of this type to show: the
      const nx = TYPES.find(k => !B.types[k] && tabCount(k) > 0);                                  // first tab NOT read yet that has some
      if (nx) { B.tab = nx; draw("board"); return loadType(nx); }                                  // opens instead (each one once: no loop)
    }
    draw("board");
  }
  function stars(saved) {                               // the cards' Save stars follow a saved list just read -> true when one changed
    const ids = new Set(saved.map(x => x && x.id));
    let changed = false;
    for (const r of B.byId.values()) if (!!r.saved !== ids.has(r.id)) { r.saved = ids.has(r.id); changed = true; }
    return changed;
  }
  function loadSaved() {                                // one read at a time: a show while it reads waits for the same answer
    if (B.savedP) return B.savedP;
    const get = u => api(u).then(j => j, () => null);   // a route that answers 404 (or fails): its groups stay hidden
    const p = (async () => {
      const [fe, st, ni, bo, bp] = await Promise.all([get(FEEDS), get("/api/start"), get("/api/niche"), get("/api/niche/boards"), get("/api/niche/blueprint")]);
      if (fe) B.feeds = fe;
      if (fe && Array.isArray(fe.saved) && stars(fe.saved)) draw("board");   // (a save made elsewhere: its card's star too)
      const prev = B.saved || {};                       // (a route that fails on a later read keeps what it showed)
      const L = (g, o, k, ok) => (!o ? prev[g] || null : Array.isArray(o[k]) ? o[k].filter(x => x && ok(x)) : null);
      B.saved = {
        videos: L("videos", fe, "saved", x => VID.test(String(x.id || ""))),
        channels: L("channels", st, "box", x => CID.test(String(x.cid || ""))),
        analyses: L("analyses", ni, "analyses", x => CID.test(String(x.id || ""))),
        sat: L("sat", ni, "saturations", x => HKEY.test(String(x.key || ""))),
        comments: L("comments", ni, "comments", x => !!x.cid),
        runs: L("runs", ni, "runs", x => !!x.id),
        boards: L("boards", bo, "boards", x => HKEY.test(String(x.name || ""))),
        bps: L("bps", bp, "runs", x => !!x.id),
      };
      B.savedAt = Date.now();
      draw("saved");
    })();
    const done = () => { if (B.savedP === p) B.savedP = null; };
    B.savedP = p; p.then(done, done);
    return p;
  }
  function wake() { if (B.woke) return Promise.resolve(); B.woke = true; return track(Promise.all([loadType(B.tab), loadSaved()])); }
  function again(which) {                               // a list shown again: read again when its last read is over a minute old
    if (!B.woke) return;
    const T = B.types[B.tab];
    if (which !== "saved" && T && T.state === "ok" && stale(T.at)) track(loadType(B.tab, true));
    if (which !== "videos" && stale(B.savedAt)) track(loadSaved());
  }
  function front() {                                    // the window came back to the front: the lists it shows, when stale
    const shown = el => !!el && !el.hidden;
    if (shown(B.el.board)) again("videos");
    if (shown(B.el.saved)) again("saved");
  }
  function refresh() { if (B.io) { B.io.disconnect(); B.io = null; } B.types = {}; B.woke = false; return wake(); }
  function watch() {                                    // the videos are read once the board (or Saved) first shows
    if (B.woke || B.io) return;
    const els = [B.el.board, B.el.saved].filter(Boolean);
    if (!els.length) return;
    if (typeof G.IntersectionObserver !== "function") { wake(); return; }
    B.io = new G.IntersectionObserver(es => { if (es.some(x => x.isIntersecting)) { B.io.disconnect(); B.io = null; wake(); } });
    els.forEach(x => B.io.observe(x));
  }
  const sectionName = sid => { const s = ((B.feeds && B.feeds.sections) || []).find(x => x && x.id === sid); return s ? s.name || "" : ""; };

  // ------------------------------------------------------------------ All videos
  // x its usual, by the one formula (xc - never a source's own x); an upload under 4 days old at that read (xc_how growing) says "so far"
  const xcHtml = v => (v.xc_how === "growing" ? th("na.board.c.xc_so_far", { x: xx(v.xc) }) : th("na.board.c.xc", { x: xx(v.xc) }));
  function ageHtml(r) {
    const d = ageOf(r);
    if (d == null) return `<span class="nb-no">${th("na.board.c.age_none")}</span>`;
    const w = ageWords(d);
    return r.age_exact === true ? th("na.board.c.age", { age: w })
      : `<span class="nb-ab" title="${esc(t("na.board.c.age_about_title"))}">${th("na.board.c.age_about", { age: w })}</span>`;
  }
  const readTxt = (ts, late) => (isNum(ts) && ts > 0 ? (isNum(late) && late > 0 ? t("na.board.c.read_old", { ago: ago(ts), d: ageWords(late) }) : t("na.board.c.read", { ago: ago(ts) })) : "");
  const readHtml = (ts, late) => { const s = readTxt(ts, late); return s ? `<span class="nb-rd">${esc(s)}</span>` : ""; };
  function srcHtml(r) {
    const seen = new Set();
    return (Array.isArray(r.src) ? r.src : []).map(s => {
      if (!s || !s.kind) return "";
      const lab = String(s.label || "").slice(0, 70), k = s.kind;
      const txt = k === "feed" ? t("na.board.c.src.feed", { name: lab || sectionName(s.sid) || "–" })
        : k === "search" ? t("na.board.c.src.search", { words: lab || "–" }) : k === "run" ? t("na.board.c.src.run", { words: lab || "–" })
        : k === "start" ? (lab ? t("na.board.c.src.start", { name: lab }) : t("ideation.start_short")) : k === "shorts" ? t("na.board.c.src.shorts")
        : k === "video" ? t("na.board.c.src.page") : k === "script" ? t("na.board.c.src.script") : lab;
      if (!txt || seen.has(txt)) return "";
      seen.add(txt);
      return `<span class="nb-sc" title="${esc(txt)}">${esc(txt)}</span>`;
    }).join("");
  }
  function btn(k, id, label, o) {
    o = o || {};
    const busy = B.busy.has(k + ":" + id) || o.off;
    return `<button type="button" class="nb-ib${o.on ? " on" : ""}" data-nb="${k}" data-v="${esc(id)}"`
      + `${o.title ? ` title="${esc(o.title)}"` : ""}${o.aria ? ` aria-label="${esc(o.aria)}"` : ""}${busy ? " disabled" : ""}>${label}</button>`;
  }
  function actHtml(r, sid) {
    const id = r.id;
    return acts(r, sid).map(k => k === "save" ? btn("save", id, r.saved ? th("feeds.card.saved") : th("feeds.card.save"), { on: r.saved, title: t("feeds.card.save_title") })
      : k === "hide" ? btn("hide", id, "⊘", { title: t("feeds.card.hide_title"), aria: t("na.board.c.hide") })
      : k === "script" ? (B.sent.has(id) ? btn("script", id, th("feeds.card.sent"), { off: true }) : btn("script", id, th("feeds.card.script"), { title: t("feeds.card.script_title") }))
      : k === "sat" ? (B.satSent.has(id) ? btn("sat", id, th("na.board.c.sat_sent"), { off: true }) : btn("sat", id, th("na.board.c.sat"), { title: t("na.board.c.sat_title") }))
      : k === "tx" ? btn("tx", id, th("na.board.c.tx"), { title: t("na.board.c.tx_title") })
      : k === "sim" ? btn("sim", id, th("na.board.c.sim"), { title: t("na.board.c.sim_title") }) : "").join("");
  }
  function card(r, compact) {
    const id = r.id, sid = curSid(), bx = [];
    if (!r.fallback && isNum(r.xc)) {                   // x its usual: one formula (the channel's settled median), never on a fallback row
      const ti = [isNum(r.xc_n) ? t("na.board.c.xc_title", { n: r.xc_n }) : t("na.board.c.xc_title_nn"), r.xc_how === "growing" ? t("na.board.c.xc_growing") : "",
        readTxt(isNum(r.xc_at) ? r.xc_at : r.subs_at)].filter(Boolean).join(" · ");
      bx.push(`<span class="nb-x" title="${esc(ti)}">${xcHtml(r)}</span>`);   // (growing: "so far" on the card itself - a touch screen shows no title)
    }
    if (!r.fallback && isNum(r.xn)) bx.push(`<span class="nb-x nb-xn" title="${esc(t("na.board.c.xn_title"))}">${th("na.board.c.xn", { x: xx(r.xn) })}</span>`);
    const px = r.prox === "close" || r.prox === "near" || r.prox === "far" ? `<span class="nb-px nb-${r.prox}">${th(`feeds.card.${r.prox}`)}</span>` : "";
    const chan = CID.test(String(r.cid || "")) ? `<button type="button" class="nb-chn" data-nb="channel" data-c="${r.cid}" data-v="${id}" title="${esc(t("na.board.c.channel_title"))}">${esc(r.channel || r.cid)}</button>`
      : `<span class="nb-chn">${esc(r.channel || "")}</span>`;
    const L = [`<p class="nb-n">${[isNum(r.views) ? `<b>${th("na.board.c.views", { n: big(r.views) })}</b>` : "", ageHtml(r), readHtml(r.views_at, r.views_late)].filter(Boolean).join(" · ")}</p>`];
    if (!compact) {
      if (isNum(r.vph)) L.push(`<p class="nb-n" title="${esc(t("na.board.c.vph_title"))}">● ${th("na.board.c.vph", { n: big(r.vph) })}</p>`);
      L.push(isNum(r.subs) ? `<p class="nb-n">${[th("na.board.c.subs", { n: big(r.subs) }), readHtml(r.subs_at, r.subs_late)].filter(Boolean).join(" · ")}</p>`
        : `<p class="nb-n nb-no">${th("na.board.c.subs_none")}</p>`);
      if (isNum(r.vps)) L.push(`<p class="nb-n">${th("na.board.c.vps", { x: xx(r.vps) })}</p>`);
      const sc = srcHtml(r);
      if (sc) L.push(`<p class="nb-src">${sc}</p>`);
    }
    return `<article class="nb-card" data-id="${id}"><a class="nb-th" href="${ytv(id)}" target="_blank" rel="noopener"><img loading="lazy" src="https://i.ytimg.com/vi/${id}/mqdefault.jpg" alt="">`
      + `${bx.length ? `<span class="nb-bx">${bx.join("")}</span>` : ""}${px}${clk(r.secs) ? `<span class="nb-du">${clk(r.secs)}</span>` : ""}`
      + `${r.short === true ? `<span class="nb-shc">${th("na.board.c.short")}</span>` : ""}</a>`
      + `<h3 class="nb-tt"><a href="${ytv(id)}" target="_blank" rel="noopener" title="${esc(r.title || id)}">${esc(r.title || id)}</a></h3>${chan}${L.join("")}`
      + `<div class="nb-acts">${actHtml(r, sid)}</div></article>`;
  }
  function filHtml(rows, sid) {
    const m = rows.length;
    return ORDER.filter(k => k !== "niche" || sid).map(k => {
      const F = FIL[k], v = B.f[k], n = rows.filter(r => F.has(r, sid)).length;
      const note = k === "niche" ? tn("na.board.f.in_niche", n, { m }) : k === "far" ? tn("na.board.f.are_far", n, { m }) : tn("na.board.f.have", n, { m });
      if (F.flag) {
        return `<label class="nb-fc"><span class="nb-fl"><input type="checkbox" data-nbf="${k}" data-nbk="f-${k}"${v ? " checked" : ""}${k === "far" ? ` title="${esc(t("na.board.f.far_title"))}"` : ""}>`
          + `${th(`na.board.f.${k}`)}</span><small>${esc(note)}</small></label>`;
      }
      const lab = x => (k === "subs" ? t("na.board.f.under", { n: I18N.compact(x) }) : k === "views" ? t("na.board.f.over", { n: I18N.compact(x) })
        : k === "age" ? t("na.board.f.within", { n: tn("feeds.age.days", x) }) : k === "chage" ? t("na.board.f.under", { n: tn("niche.months", x) })
        : t("na.board.f.min", { n: x }));
      return `<label class="nb-fc"><span class="nb-fl">${th(`na.board.f.${k}`)}</span><select data-nbf="${k}" data-nbk="f-${k}"><option value="0">${th("na.board.f.any")}</option>`
        + `${F.opts.map(x => `<option value="${x}"${v === x ? " selected" : ""}>${esc(lab(x))}</option>`).join("")}</select><small>${esc(note)}</small></label>`;
    }).join("");
  }
  function simHtml() {
    const S = B.sim;
    if (!S) return "";
    const head = `<div class="nb-sth"><h3>${th("na.sim.title", { title: S.title || S.vid })}</h3><button type="button" class="nb-x0" data-nb="simx" aria-label="${esc(t("common.close"))}" title="${esc(t("common.close"))}">×</button></div>`;
    if (S.state === "loading") return `<section class="nb-sim">${head}<p class="nb-note">${th("common.loading")}</p></section>`;
    if (S.err) return `<section class="nb-sim">${head}<p class="nb-msg">${esc(S.err)}</p></section>`;
    return `<section class="nb-sim">${head}${S.items.length ? `<p class="nb-note">${isNum(S.read_at) ? th("na.sim.read", { ago: ago(S.read_at) }) : th("na.sim.read_nt")}</p>`
      + `<div class="nb-row">${S.items.map(r => card(r, true)).join("")}</div>` : `<p class="nb-note">${th("na.sim.none")}</p>`}</section>`;
  }
  function gridHtml(T, sid) {
    const rows = T.rows, list = rows.filter(r => pass(r, B.f, sid));
    const { ranked, rest } = order(list, B.sort), all = ranked.concat(rest), shown = all.slice(0, B.shown);
    const cards = shown.map((r, i) => (i === ranked.length && rest.length ? `<div class="nb-div" role="separator">${th("na.board.s.rest", { n: rest.length })}</div>` : "") + card(r)).join("");
    const c = T.counts || {}, total = c[CK[B.tab]];
    const anyF = ORDER.some(k => B.f[k] && !(k === "far" && B.f.far === defaults().far) && !(k === "niche" && !sid));
    return `<div class="nb-fil" role="group" aria-label="${esc(t("na.board.f.aria"))}">${filHtml(rows, sid)}${anyF ? `<button type="button" class="nb-more" data-nb="clear">${th("na.board.f.clear")}</button>` : ""}</div>`
      + `<div class="nb-sort" role="group" aria-label="${esc(t("na.board.s.label"))}"><span class="nb-sl">${th("na.board.s.label")}</span>${SK.map(k => `<button type="button" class="nb-pill${B.sort === k ? " on" : ""}" aria-pressed="${B.sort === k}" data-nb="sort" data-s="${k}" data-nbk="s-${k}">${th(`na.board.s.${k}`)}</button>`).join("")}</div>`
      + `<p class="nb-note">${th(`na.board.s.note.${B.sort}`, { n: ranked.length, m: list.length })}</p>`
      + (isNum(c.shown) && isNum(total) && total > c.shown ? `<p class="nb-note">${th("na.board.capped", { n: rows.length, total })}</p>` : "")
      + (list.length ? `<div class="nb-grid">${cards}</div>` : `<p class="nb-empty">${th("na.board.none")}${anyF ? ` <button type="button" class="nb-ghost" data-nb="clear">${th("na.board.f.clear")}</button>` : ""}</p>`)
      + (list.length ? `<div class="nb-foot"><span>${th("na.board.count", { shown: shown.length, total: all.length })}</span>${all.length > shown.length ? `<button type="button" class="nb-ghost" data-nb="more" data-nbk="more">${th("na.board.more", { n: all.length - shown.length })}</button>` : ""}</div>` : "");
  }
  function boardHtml() {
    const head = `<div class="nb-head"><h2 class="nb-h">${th("na.board.title")}</h2><p class="nb-lead">${th("na.board.lead")}</p></div>`;
    const msg = `<p class="nb-msg" role="status" aria-live="polite">${esc(B.msg.board)}</p>`;
    const T = B.types[B.tab];
    if (!B.woke || (!B.counts && (!T || T.state === "loading"))) return head + `<p class="nb-wait">${th("common.loading")}</p>`;
    if (!B.counts && T && T.state === "error") return head + `<p class="nb-msg" role="alert">${th("na.board.err", { error: T.err })}</p><button type="button" class="nb-ghost" data-nb="reload">${th("common.try_again")}</button>`;
    if (B.counts && B.counts.all === 0) return head + simHtml() + msg + `<p class="nb-empty">${th("na.board.empty")}</p>`;
    const sid = curSid(), tabs = ["long", "shorts"].concat(tabCount("unknown") || B.tab === "unknown" ? ["unknown"] : []);
    const strip = B.strip.length ? `<section class="nb-strip"><div class="nb-sth"><h3>${th("na.board.strip.title")}</h3><small>${th("na.board.strip.note")}</small></div>`
      + `<div class="nb-row">${B.strip.map(r => card(r, true)).join("")}</div></section>` : "";
    const bar = `<div class="nb-tabs" role="group" aria-label="${esc(t("na.board.tabs_aria"))}">${tabs.map(k => `<button type="button" class="nb-pill nb-tab${k === B.tab ? " on" : ""}" aria-pressed="${k === B.tab}" data-nb="tab" data-s="${k}" data-nbk="t-${k}"`
      + `${k === "unknown" ? ` title="${esc(t("na.board.tab.unknown_title"))}"` : ""}>${th(`na.board.tab.${k}`, { n: tabCount(k) })}</button>`).join("")}</div>`;
    const body = !T || T.state === "loading" ? `<p class="nb-wait">${th("common.loading")}</p>`
      : T.state === "error" ? `<p class="nb-msg" role="alert">${th("na.board.err", { error: T.err })}</p><button type="button" class="nb-ghost" data-nb="reload">${th("common.try_again")}</button>`
      : !T.rows.length ? `<p class="nb-empty">${th("na.board.empty")}</p>` : gridHtml(T, sid);
    const qerr = T && T.state === "ok" && T.qerr ? `<p class="nb-msg" role="alert">${th("na.board.err", { error: T.qerr })}`   // (read again and
      + ` <button type="button" class="nb-ghost" data-nb="reload">${th("common.try_again")}</button></p>` : "";                      // it failed: the cards read before stay)
    return head + simHtml() + strip + msg + bar + qerr + body;
  }

  // ------------------------------------------------------------------ Saved
  function hashBtn(h, label) { return `<button type="button" class="nb-lk" data-nb="go" data-h="${esc(h)}">${esc(label)}</button>`; }
  const verdict = v => (v ? `<b class="nb-v" lang="en" dir="auto">${esc(typeof v === "string" ? v : v.verdict || v.label || "")}</b>` : "");
  const meta = parts => { const p = parts.filter(Boolean); return p.length ? `<small>${p.join(" · ")}</small>` : ""; };
  const ITEM = {
    videos: x => `<li><a href="${ytv(x.id)}" target="_blank" rel="noopener">${esc(x.title || x.id)}</a>${meta([esc(x.channel || ""), x.sid && sectionName(x.sid) ? th("na.saved.in_feed", { name: sectionName(x.sid) }) : "", isNum(x.saved) ? esc(ago(x.saved)) : ""])}</li>`,
    channels: x => `<li><button type="button" class="nb-lk" data-nb="channel" data-c="${x.cid}">${esc(x.name || x.cid)}</button>${meta([esc(x.niche || ""), isNum(x.subs) ? th("na.board.c.subs", { n: big(x.subs) }) : ""])}</li>`,
    analyses: x => `<li><button type="button" class="nb-lk" data-nb="channel" data-c="${x.id}">${esc(x.name || x.id)}</button>${meta([x.verdict ? `<span dir="auto">${esc(x.verdict)}</span>` : "", isNum(x.created) ? esc(ago(x.created)) : ""])}</li>`,
    sat: x => `<li>${hashBtn("niche:sat=" + x.key, x.title || x.input || x.key)}${meta([verdict(x.verdict), isNum(x.score) ? esc(I18N.num(x.score)) + "/100" : "", isNum(x.created) ? esc(ago(x.created)) : ""])}</li>`,
    comments: x => `<li>${hashBtn("niche", x.channel || x.cid)}${meta([isNum(x.commenters) ? th("na.saved.people", { n: x.commenters }) : "", isNum(x.created) ? esc(ago(x.created)) : ""])}</li>`,
    runs: x => `<li>${HKEY.test(String(x.id)) ? hashBtn("niche:run=" + x.id, x.title || x.seed || x.id) : esc(x.title || x.seed || "")}${meta([verdict(x.verdict), isNum(x.n) ? th("na.saved.channels_n", { n: x.n }) : "", isNum(x.created) ? esc(ago(x.created)) : ""])}</li>`,
    boards: x => `<li>${hashBtn("niche:board=" + x.name, x.title || x.name)}${meta([isNum(x.ideas) ? th("na.saved.ideas", { n: x.ideas }) : "", isNum(x.updated) ? esc(ago(x.updated)) : ""])}</li>`,
    bps: x => `<li>${HKEY.test(String(x.id)) ? hashBtn("niche:bp=" + x.id, x.words || x.id) : esc(x.words || "")}${meta([x.state ? `<span lang="en" dir="auto">${esc(x.state)}</span>` : "", isNum(x.created) ? esc(ago(x.created)) : ""])}</li>`,
  };
  const GROUPS = ["videos", "channels", "analyses", "sat", "comments", "runs", "boards", "bps"];
  function savedHtml() {
    const S = B.saved;
    const gs = S ? GROUPS.filter(k => Array.isArray(S[k]) && S[k].length) : [];
    const head = `<div class="nb-head"><h2 class="nb-h">${th("na.saved.title")}</h2><p class="nb-lead">${th("na.saved.lead")}</p></div>`;
    if (!gs.length) return !app() ? ""                  // (on its own page nothing at all hides the place; in the window it says so)
      : head + (S ? `<p class="nb-empty">${th("na.saved.empty")}</p>` : `<p class="nb-wait">${th("common.loading")}</p>`);
    return head + `<p class="nb-msg" role="status" aria-live="polite">${esc(B.msg.saved)}</p>`
      + gs.map(k => {
        const list = S[k], open = B.gopen.has(k), show = open ? list : list.slice(0, GROUP);
        return `<section class="nb-g" data-g="${k}"><h3>${th(`na.saved.${k}`, { n: list.length })}</h3><ul class="nb-gl">${show.map(ITEM[k]).join("")}</ul>`
          + `${list.length > GROUP && !open ? `<button type="button" class="nb-more" data-nb="gmore" data-s="${k}">${th("na.saved.more", { n: list.length })}</button>` : ""}</section>`;
      }).join("");
  }

  // ------------------------------------------------------------------ the channel card
  const YPP = { meets_bar: "likely", close: "maybe", under_1k: "not" };
  function chNorm(a) {
    a = a && typeof a === "object" ? a : {};
    const m = a.metrics && typeof a.metrics === "object" ? a.metrics : {}, est = a.estimate && typeof a.estimate === "object" ? a.estimate : {};
    const g = (...ks) => { for (const k of ks) for (const o of [m, a, est]) if (o[k] != null) return o[k]; return null; };
    const st = String(a.state || "").toLowerCase();
    const level = a.read === "full" || a.read === "light" ? a.read : a.read === false || /none|not/.test(st) ? "none"
      : st === "full" || st === "light" ? st : a.metrics ? "full" : "none";
    const yp = String(g("ypp") || "").toLowerCase();
    const opp = a.opportunity;
    const L = v => (Array.isArray(v) ? v.filter(x => x && VID.test(String(x.id || ""))) : []);
    // (per_week, last_upload_days, views_per_sub, best_x and hit_rate count LONG uploads only: n = the settled long uploads the median
    //  holds, per_week_floor = the list read ended inside 90 days, so the rate is only a floor; the Shorts have their own ratio and x)
    return { level, name: a.name || g("name") || "", read_at: [a.at, a.read_at].find(isNum) || null, subs: g("subs"), age_m: g("age_months"),
      age_read: a.age_read !== false && level === "full", per_week: g("per_week"), floor: g("per_week_floor") === true, median: g("median_views"),
      median_s: g("median_short_views"), n: isNum(g("n")) ? g("n") : null, kind: String(g("kind") || ""), n_shorts: g("n_shorts"), best_x: g("best_x"),
      thin: a.thin === true, hit: g("hit_rate"), vps: g("views_per_sub"), last: g("last_upload_days"), vps_s: g("short_views_per_sub"), best_xs: g("best_short_x"),
      monthly: est.monthly_views || m.monthly_views || null, revenue: est.revenue || m.revenue || null,
      ypp: YPP[yp] || (/^likely/.test(yp) ? "likely" : /^maybe/.test(yp) ? "maybe" : /^not/.test(yp) ? "not" : ""),
      flags: Array.isArray(g("flags")) ? g("flags") : [], checks: g("checks"), opp: isNum(opp) ? { score: opp } : opp && typeof opp === "object" ? opp : null,
      newest: L(a.uploads || a.newest), shorts: L(a.shorts), outliers: L(a.outliers || m.outliers), short_outliers: L(a.short_outliers) };
  }
  function vidList(list) {
    if (!list.length) return `<p class="nb-note">${th("na.ch.none_list")}</p>`;
    return `<ol class="nb-ol">${list.slice(0, 12).map(v => {
      const d = isNum(v.days) ? { age_days: v.days, age_exact: v.age_exact } : v;
      return `<li><a href="${ytv(v.id)}" target="_blank" rel="noopener">${esc(v.title || v.id)}</a><small>${[isNum(v.views) ? th("na.board.c.views", { n: big(v.views) }) : "",
        isNum(v.xc) ? xcHtml(v) : "", ageOf(d) != null ? ageHtml(d) : ""].filter(Boolean).join(" · ")}</small></li>`;
    }).join("")}</ol>`;
  }
  function chHtml() {
    const C = B.ch;
    if (!C) return `<div class="nb-head"><h2 class="nb-h">${th("na.ch.title")}</h2></div><p class="nb-empty">${th("na.ch.empty")}</p>`;
    const row = allRows().find(r => r.cid === C.cid) || [...B.byId.values()].find(r => r.cid === C.cid), box = ((B.saved && B.saved.channels) || []).find(x => x.cid === C.cid);
    const c = chNorm(C.a), name = c.name || (row && row.channel) || (box && box.name) || C.cid;
    const head = `<div class="nb-head"><h2 class="nb-h">${esc(name)}</h2><a href="${ytc(C.cid)}" target="_blank" rel="noopener">${th("na.ch.open_yt")}</a></div>`;
    if (C.state === "loading") return head + `<p class="nb-wait">${th("common.loading")}</p>`;
    if (C.err) return head + `<p class="nb-msg" role="alert">${esc(C.err)}</p>`;
    const msg = `<p class="nb-msg" role="status" aria-live="polite">${esc(B.msg.channel)}</p>`;
    const bt = (k, label, title) => `<button type="button" class="nb-ib" data-nb="chact" data-a="${k}" data-c="${C.cid}"${title ? ` title="${esc(title)}"` : ""}${B.busy.has("ch" + k + ":" + C.cid) ? " disabled" : ""}>${label}</button>`;
    const buttons = `<div class="nb-acts">${bt("similar", th("niche.find.similar"), t("niche.find.similar_title"))}${bt("sat", th("na.board.c.sat"), t("na.board.c.sat_title"))}`
      + `${bt("analyze", th("niche.btn.analyze"))}${bt("ideas", th("niche.btn.ideas"))}${bt("comments", th("niche.btn.mine"))}</div>`;
    if (c.level === "none") return head + `<p class="nb-note">${th("na.ch.none")}</p>` + buttons + msg;
    const tile = (label, val) => `<div class="nb-st"><span>${label}</span><b>${val}</b></div>`;
    const nr = `<i class="nb-no">${th("na.ch.not_read")}</i>`;
    const xOf = v => th("na.board.c.xc", { x: xx(v) }), wk = v => I18N.num(v, { maximumFractionDigits: 1 });
    // the long-video numbers under their own heading (uploads a week, the median, x, hit rate, views per subscriber and the last upload
    // count long uploads only), the Shorts' own under theirs - never one number read as the whole channel's. No settled long upload
    // (n 0): no median, so no views per subscriber either. The last upload is a list date: "about".
    const medOk = isNum(c.median) && (isNum(c.n) ? c.n > 0 : c.median > 0 || !c.n_shorts);
    const long = [tile(th("na.ch.per_week"), !isNum(c.per_week) ? nr : c.floor ? th("na.ch.at_least", { n: wk(c.per_week) }) : esc(wk(c.per_week))),
      tile(th("na.ch.median"), medOk ? esc(big(c.median)) : nr),
      tile(th("na.ch.best_x"), c.thin ? `<i class="nb-no">${th("na.ch.thin")}</i>` : isNum(c.best_x) && c.best_x > 0 ? xOf(c.best_x) : nr),
      tile(th("na.ch.hit"), isNum(c.hit) && !c.thin ? esc(I18N.pct(c.hit)) : nr),
      tile(th("na.ch.vps"), isNum(c.vps) && medOk ? esc(xx(c.vps)) : nr),
      tile(th("na.ch.last"), !isNum(c.last) ? nr : c.last < 1 ? th("bell.today") : ageHtml({ age_days: c.last }))];   // (whole days: 0 = today)
    const shorts = !(isNum(c.n_shorts) && c.n_shorts > 0) ? [] : [tile(th("na.ch.median_s"), isNum(c.median_s) ? esc(big(c.median_s)) : nr)]
      .concat(c.level !== "full" ? [] : [tile(th("na.ch.vps"), isNum(c.vps_s) ? esc(xx(c.vps_s)) : nr),
        tile(th("na.ch.best_x"), c.n_shorts < MIN_N ? `<i class="nb-no">${th("na.ch.thin_s")}</i>` : isNum(c.best_xs) && c.best_xs > 0 ? xOf(c.best_xs) : nr)]);
    const groups = [[th("na.ch.g_long"), long], [th("na.ch.g_shorts"), shorts]].filter(x => x[1].length);
    if (c.kind === "shorts") groups.reverse();          // (a Shorts channel: its Shorts first)
    const tiles = tile(th("na.ch.subs"), isNum(c.subs) ? esc(big(c.subs)) : nr)
      + tile(th("na.ch.age"), isNum(c.age_m) && c.age_read ? esc(tn("niche.months", Math.round(c.age_m))) : nr)
      + groups.map(([h, list]) => `<p class="nb-sg">${h}</p>${list.join("")}`).join("");
    let est = "";
    if (c.level === "full") {                           // estimates: ranges, at channel level only, with their basis line
      const rg = (v, f) => (Array.isArray(v) && v.length === 2 && isNum(v[0]) && isNum(v[1]) ? th("na.ch.range", { lo: f(v[0]), hi: f(v[1]) }) : "");
      const lines = [rg(c.monthly, big) && `<p><span>${th("na.ch.monthly")}</span> <b>${rg(c.monthly, big)}</b></p>`,
        rg(c.revenue, v => I18N.money(v)) && `<p><span>${th("na.ch.revenue")}</span> <b>${rg(c.revenue, v => I18N.money(v))}</b></p>`,
        c.ypp && `<p><span>${th("na.ch.ypp")}</span> <b>${th(`na.ch.ypp.${c.ypp}`)}</b></p>`].filter(Boolean);
      if (lines.length) est = `<div class="nb-est">${lines.join("")}<p class="nb-note">${th("na.ch.est_note")}</p></div>`;
    }
    const why = c.opp && Array.isArray(c.opp.why) ? c.opp.why.filter(x => typeof x === "string") : [];
    // a thin card (under 8 settled long uploads, but some): the score's hit rate and 5x+ count - and its why-lines - would rest on them,
    // as the hidden Hit rate and Best x tiles would: not scored here. With none at all (n 0: a Shorts channel) no x enters it
    const oppThin = c.thin && c.n !== 0;
    const opp = !(c.opp && isNum(c.opp.score)) ? "" : oppThin ? `<p class="nb-note">${th("na.ch.opp_thin")}</p>`
      : `<h3>${th("na.ch.opp", { n: Math.round(c.opp.score) })}</h3>${why.length ? `<ul class="nb-ul" lang="en" dir="auto">${why.slice(0, 8).map(w => `<li>${esc(w)}</li>`).join("")}</ul>` : ""}`;
    const ck = [];
    for (const f of c.flags) if (typeof f === "string") ck.push(f);
    if (c.checks && typeof c.checks === "object") for (const v of Object.values(c.checks)) if (v && typeof v.reading === "string" && !ck.includes(v.reading)) ck.push(v.reading);
    const checks = ck.length ? `<h3>${th("na.ch.flags")}</h3><ul class="nb-ul" lang="en" dir="auto">${ck.slice(0, 10).map(w => `<li>${esc(w)}</li>`).join("")}</ul>` : "";
    const outl = c.outliers.length ? c.outliers : c.short_outliers;
    return head + `<p class="nb-rd">${isNum(c.read_at) ? th("na.ch.read", { ago: ago(c.read_at) }) : ""}</p>` + (c.level === "light" ? `<p class="nb-note">${th("na.ch.light")}</p>` : "")
      + `<div class="nb-stats">${tiles}</div>${est}${opp}${checks}`
      + `<div class="nb-cols"><section><h3>${th("na.ch.newest")}</h3>${vidList(c.newest)}</section>`
      + (c.shorts.length ? `<section><h3>${th("na.ch.shorts")}</h3>${vidList(c.shorts)}</section>` : "")
      + (c.level === "full" ? `<section><h3>${th("na.ch.outliers")}</h3>${vidList(outl)}</section>` : "") + `</div>`
      + buttons + msg;
  }

  // ------------------------------------------------------------------ the transcript panel (read-only)
  function txNorm(a) {
    a = a && typeof a === "object" ? a : {};
    const at = x => (isNum(x.t) ? x.t : isNum(x.start) ? x.start : isNum(x.start_time) ? x.start_time : null);
    const lines = (Array.isArray(a.lines) ? a.lines : []).map(x => x && ({ t: at(x), s: String(x.text != null ? x.text : x.s != null ? x.s : "") })).filter(x => x && x.s.trim());
    const chapters = (Array.isArray(a.chapters) ? a.chapters : []).map(x => x && ({ t: at(x), title: String(x.title || "") })).filter(x => x && x.title.trim());
    const peaks = (Array.isArray(a.peaks) ? a.peaks : []).map(x => x && ({ t: at(x), v: isNum(x.v) ? x.v : 0 })).filter(x => x && x.t != null);
    const text = typeof a.text === "string" ? a.text : "";
    const read = a.read === false || /not/.test(String(a.state || "").toLowerCase()) ? false : !!(lines.length || text.trim() || chapters.length);
    return { read, lines, chapters, peaks, text, cut: a.cut === true, read_at: [a.at, a.read_at].find(isNum) || null, title: a.title || "" };
  }
  function txHtml() {
    const X = B.tx;
    if (!X) return `<div class="nb-head"><h2 class="nb-h">${th("na.tx.title")}</h2></div><p class="nb-empty">${th("na.tx.empty")}</p>`;
    const row = B.byId.get(X.vid) || B.simById.get(X.vid), d = txNorm(X.a), title = d.title || (row && row.title) || X.vid;
    const head = `<div class="nb-head"><h2 class="nb-h">${th("na.tx.title")}</h2><a href="${ytv(X.vid)}" target="_blank" rel="noopener" dir="auto">${esc(title)}</a></div>`;
    if (X.state === "loading") return head + `<p class="nb-wait">${th("common.loading")}</p>`;
    if (X.err) return head + `<p class="nb-msg" role="alert">${esc(X.err)}</p>`;
    const write = `<div class="nb-acts">${B.sent.has(X.vid) ? btn("script", X.vid, th("feeds.card.sent"), { off: true }) : btn("script", X.vid, th("na.tx.write"), { title: t("na.tx.write_title") })}</div>`
      + `<p class="nb-msg" role="status" aria-live="polite">${esc(B.msg.tx)}</p>`;
    if (!d.read) return head + `<p class="nb-note">${th("na.tx.none")}</p>` + write;
    const tm = s => (isNum(s) ? `<a class="nb-tm" href="${ytv(X.vid)}?t=${Math.max(0, Math.floor(s))}" target="_blank" rel="noopener">${I18N.clock(s)}</a>` : "");
    const chap = d.chapters.length ? `<h3>${th("na.tx.chapters")}</h3><ol class="nb-chap">${d.chapters.map(c => `<li>${tm(c.t)}<span dir="auto">${esc(c.title)}</span></li>`).join("")}</ol>` : "";
    const top = d.peaks.slice().sort((a, b) => b.v - a.v).slice(0, 5).sort((a, b) => a.t - b.t);
    const peaks = top.length ? `<h3>${th("na.tx.peaks")}</h3><p class="nb-peaks">${top.map(p => tm(p.t)).join("")}</p>` : "";
    const box = inner => `<div class="nb-lines${d.lines.length ? "" : " nb-plain"}" role="region" tabindex="0" aria-label="${esc(t("na.tx.lines"))}" dir="auto">${inner}</div>`;
    const body = d.lines.length ? `<h3>${th("na.tx.lines")}</h3>${box(d.lines.map(l => `<p>${tm(l.t)}${esc(l.s)}</p>`).join(""))}`
      : d.text.trim() ? `<h3>${th("na.tx.lines")}</h3><p class="nb-note">${th("na.tx.no_lines")}</p>${box(esc(d.text))}` : "";
    return head + `<p class="nb-rd">${isNum(d.read_at) ? th("na.tx.read", { ago: ago(d.read_at) }) : ""}</p><p class="nb-note">${th("na.tx.note")}</p>` + chap + peaks + body
      + (d.cut ? `<p class="nb-note">${th("na.tx.cut")}</p>` : "") + write;
  }

  // ------------------------------------------------------------------ drawing
  const HTML = { board: boardHtml, saved: savedHtml, channel: chHtml, tx: txHtml };
  function draw(place) {
    const el = B.el[place];
    if (!el) return;
    const html = HTML[place]();
    let k = null;
    try { const a = G.document && G.document.activeElement; if (a && el.contains(a)) k = a.getAttribute("data-nbk"); } catch (e) { k = null; }
    el.innerHTML = `<div class="nb nb-${place}">${html}</div>`;
    if (!app()) el.hidden = place === "saved" ? !html : false;   // (in the Niche window its router shows one panel at a time)
    if (k) { try { const n = el.querySelector(`[data-nbk="${k}"]`); if (n) n.focus({ preventScroll: true }); } catch (e) { /* the focus stays */ } }
  }
  function drawAll() { for (const p of Object.keys(HTML)) draw(p); }

  // ------------------------------------------------------------------ the member's clicks
  async function run(place, key, fn) {                 // one request; its answer or the studio's own words (a 423 too), never retried
    B.msg[place] = "";
    B.busy.add(key); draw(place);
    try { return await fn(); } catch (e) { B.msg[place] = e.message || String(e); return null; } finally { B.busy.delete(key); draw(place); }
  }
  function markSaved(view) {
    if (!view || !Array.isArray(view.saved)) return;
    B.feeds = view;
    stars(view.saved);
    if (B.saved) { B.saved.videos = view.saved.filter(x => x && VID.test(String(x.id || ""))); draw("saved"); }
  }
  async function act(k, d, e, place) {
    const vid = VID.test(String(d.v || "")) ? d.v : null, r = vid ? (B.byId.get(vid) || B.simById.get(vid) || null) : null;
    if (k === "tab" && TYPES.includes(d.s)) {
      B.tab = d.s; B.tabSet = true; B.shown = PAGE; prefsSave();
      const T = B.types[d.s];
      if (!T || T.state === "error") { track(loadType(d.s)); return; }
      if (T.state === "ok" && stale(T.at)) track(loadType(d.s, true));   // read over a minute ago: again, its cards up meanwhile
      draw("board"); return;
    }
    if (k === "sort" && SORT[d.s]) { B.sort = d.s; B.shown = PAGE; prefsSave(); draw("board"); return; }
    if (k === "more") { B.shown += PAGE; draw("board"); return; }
    if (k === "clear") { B.f = defaults(); B.shown = PAGE; prefsSave(); draw("board"); return; }
    if (k === "reload") { refresh(); return; }
    if (k === "gmore" && GROUPS.includes(d.s)) { B.gopen.add(d.s); draw("saved"); return; }
    if (k === "go" && d.h) { go(d.h); return; }
    if (k === "channel") { openChannel(d.c); return; }
    if (k === "tx" && vid) { openTranscript(vid); return; }
    if (k === "sim" && vid) { openSimilar(vid); return; }
    if (k === "simx") { B.sim = null; B.simById = new Map(); inner(""); draw("board"); return; }
    if (k === "save" && r) {
      const sid = feedSid(r, curSid());
      if (!sid) return;                                  // (never on a row that is not from a feed)
      const view = await run(place, "save:" + vid, () => (r.saved ? api("/api/feeds/saved/" + vid, { method: "DELETE" })
        : post(`/api/feeds/${encodeURIComponent(sid)}/save`, { vid })));
      if (view) { markSaved(view); draw(place); }
      return;
    }
    if (k === "hide" && r) {
      const sid = feedSid(r, curSid()), whole = !!(e && e.shiftKey);
      if (!sid) return;
      const view = await run(place, "hide:" + vid, () => post(`/api/feeds/${encodeURIComponent(sid)}/hide`, { vid, channel: whole }));
      if (!view) return;
      const gone = x => x.id === vid || (whole && r.cid && x.cid === r.cid && feedSid(x, sid) === sid);
      for (const tp of TYPES) if (B.types[tp] && B.types[tp].rows) B.types[tp].rows = B.types[tp].rows.filter(x => !gone(x));
      B.strip = B.strip.filter(x => !gone(x));
      for (const x of [...B.byId.values()]) if (gone(x)) B.byId.delete(x.id);
      draw("board");
      return;
    }
    if (k === "script" && vid) {
      const j = await run(place, "script:" + vid, () => post("/api/scripts/request", { kind: "catalog", url: ytv(vid) }));
      if (!j) return;
      B.sent.add(vid); draw("board"); draw("tx");
      if (await askBox(t("feeds.ask.sent"), { ok: t("feeds.ask.open_it"), cancel: t("feeds.ask.later") })) go("scripts");
      return;
    }
    if (k === "sat" && vid) {
      const link = r && r.short === true ? "https://www.youtube.com/shorts/" + vid : "https://www.youtube.com/watch?v=" + vid;
      const j = await run(place, "sat:" + vid, () => post("/api/niche/saturation", { link }));
      if (!j) return;
      B.satSent.add(vid); draw("board");
      if (await askBox(t("na.board.ask.sat"), { ok: t("feeds.ask.open_it"), cancel: t("feeds.ask.later") })) go("niche");
      return;
    }
    if (k === "chact" && CID.test(String(d.c || ""))) {
      const link = ytc(d.c);
      const call = { similar: () => post("/api/niche/search", { seed: link }), sat: () => post("/api/niche/saturation", { link }),
        analyze: () => post("/api/niche/analyze", { url: link }), ideas: () => post("/api/niche/ideas", { url: link }),
        comments: () => post("/api/niche/comments", { url: link }) }[d.a];
      if (!call) return;
      const j = await run("channel", "ch" + d.a + ":" + d.c, call);
      if (j && await askBox(t("na.ch.started"), { ok: t("feeds.ask.open_it"), cancel: t("feeds.ask.later") })) go("niche");
    }
  }
  function onClick(e, place) {
    const b = e.target && e.target.closest ? e.target.closest("[data-nb]") : null;
    if (!b || b.disabled) return;
    if (e.preventDefault) e.preventDefault();
    track(act(b.dataset.nb, b.dataset, e, place).catch(() => {}));
  }
  function onChange(e) {
    const x = e.target, k = x && x.dataset ? x.dataset.nbf : null;
    if (!k || !FIL[k]) return;
    B.f[k] = FIL[k].flag ? !!x.checked : (FIL[k].opts.includes(+x.value) ? +x.value : 0);
    B.shown = PAGE; prefsSave(); draw("board");
  }

  // ------------------------------------------------------------------ opening one channel / transcript / similar list
  // (nav = false: the window itself asked - show() - so it already shows that panel with that address)
  function openChannel(cid, nav) {
    if (!CID.test(String(cid || ""))) return null;
    B.ch = { cid, state: "loading" }; B.msg.channel = ""; draw("channel");
    if (nav !== false) go("channel:" + cid);           // Study it -> the channel card, its id in the address (a reload keeps it)
    return track((async () => {
      try { B.ch = { cid, a: await api("/api/nicheapp/channel/" + cid) }; } catch (e) { B.ch = { cid, err: e.message || String(e) }; }
      draw("channel");
    })());
  }
  function openTranscript(vid, nav) {
    if (!VID.test(String(vid || ""))) return null;
    B.tx = { vid, state: "loading" }; B.msg.tx = ""; draw("tx");
    if (nav !== false) go("tx:" + vid);
    return track((async () => {
      try { B.tx = { vid, a: await api("/api/nicheapp/transcript/" + vid) }; } catch (e) { B.tx = { vid, err: e.message || String(e) }; }
      draw("tx");
    })());
  }
  function openSimilar(vid, nav) {
    if (!VID.test(String(vid || ""))) return null;
    const row = B.byId.get(vid) || B.simById.get(vid);
    B.sim = { vid, title: row ? row.title : "", state: "loading", items: [] }; B.simById = new Map(); draw("board");
    if (nav !== false) inner("sim=" + vid);             // (the window keeps it in its address: #videos:sim=<id>)
    try { if (B.el.board && B.el.board.scrollIntoView) B.el.board.scrollIntoView({ block: "start", behavior: "smooth" }); } catch (e) { /* stays */ }
    return track((async () => {
      let a = null, err = "";
      try { a = await api("/api/nicheapp/similar/" + vid); } catch (e) { err = e.message || String(e); }
      const items = a && a.kept !== false ? (Array.isArray(a.items) ? a.items : []).filter(x => x && VID.test(String(x.id || "")) && x.id !== vid).slice(0, 60) : [];
      B.sim = { vid, title: row ? row.title : "", err, items, read_at: a ? [a.at, a.read_at].find(isNum) || null : null };
      B.simById = new Map(B.sim.items.map(x => [x.id, x]));
      draw("board");
    })());
  }
  function setNiche(sid) { B.sid = (sid && typeof sid === "object" ? sid.id : sid) || null; draw("board"); }
  function show(view, part) {                           // the Niche window shows one of the board's panels (its own #part = its state)
    part = String(part == null ? "" : part);
    if (view === "videos" || view === "saved") {
      if (!B.woke) wake();                              // (the first show reads the tab and Saved)
      else if (view === "saved") track(loadSaved());    // Saved: read again each time it shows (five file reads, the feeds with ?auto=0)
      else again("videos");                             // All videos: its tab again when its last read is over a minute old
      const m = view === "videos" ? part.match(/^sim=([\w-]{11})$/) : null;
      if (m && (!B.sim || B.sim.vid !== m[1])) openSimilar(m[1], false);
    } else if (view === "channel") {
      if (CID.test(part) && (!B.ch || B.ch.cid !== part)) openChannel(part, false);
    } else if (view === "tx") {
      if (VID.test(part) && (!B.tx || B.tx.vid !== part)) openTranscript(part, false);
    }
  }

  // ------------------------------------------------------------------ mounting
  const CSS = `.nb{color:var(--tx,#f2f4f9);font-size:14px;line-height:1.45}
.nb button{font:inherit;cursor:pointer}.nb button:disabled{opacity:.45;cursor:default}.nb a{color:var(--cyan,#3ad7ff)}
.nb :focus-visible{outline:2px solid var(--acc,#ffd23f);outline-offset:2px}
.nb-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px}.nb-h{margin:0;font-size:20px;line-height:1.25;overflow-wrap:anywhere}
.nb-lead{flex-basis:100%;margin:2px 0 10px;color:var(--mut,#8f99ad);font-size:13.5px;max-width:920px}
.nb-msg{margin:6px 0;font-size:13px;color:var(--err,#ff6b6b)}.nb-msg:empty{display:none}
.nb-wait,.nb-empty{margin:10px 0;padding:18px;border:1px dashed var(--line,#252b3a);border-radius:12px;color:var(--mut,#8f99ad);text-align:center}
.nb-tabs,.nb-sort{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:10px 0}
.nb-pill{background:transparent;border:1px solid var(--line,#252b3a);color:var(--mut,#8f99ad);border-radius:999px;padding:5px 12px;font-size:13px;font-weight:600}
.nb-pill:hover{color:var(--tx,#f2f4f9)}.nb-pill.on{border-color:var(--ok,#2ee59d);color:var(--ok,#2ee59d);background:var(--panel2,#161a25)}
.nb-tab{font-size:14px;padding:7px 16px}.nb-sl{margin-inline-end:4px;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--mut,#8f99ad)}
.nb-fil{display:flex;flex-wrap:wrap;align-items:flex-end;gap:10px 18px;padding:10px 12px;border:1px solid var(--line,#252b3a);border-radius:12px;background:var(--panel,#10131b)}
.nb-fc{display:flex;flex-direction:column;gap:3px;min-width:0;font-size:13px}.nb-fl{display:flex;align-items:center;gap:6px;font-weight:600}
.nb-fc select{max-width:100%;padding:5px 8px;border:1px solid var(--line,#252b3a);border-radius:8px;background:var(--nd0,#05070b);color:var(--tx,#f2f4f9);font:inherit}
.nb-fc small,.nb-note,.nb-rd{color:var(--mut,#8f99ad);font-size:12px}.nb-note{margin:4px 0 0}.nb-rd{font-size:11.5px}
.nb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,232px),1fr));gap:14px;margin-top:12px}
.nb-div{grid-column:1/-1;padding-block-start:8px;border-block-start:1px dashed var(--line,#252b3a);color:var(--mut,#8f99ad);font-size:12.5px}
.nb-card{display:flex;flex-direction:column;gap:3px;min-width:0;padding:8px 8px 10px;border:1px solid var(--line,#252b3a);border-radius:12px;background:var(--panel,#10131b)}
.nb-th{position:relative;display:block;aspect-ratio:16/9;overflow:hidden;border-radius:8px;background:var(--nd0,#05070b)}
.nb-th img{display:block;width:100%;height:100%;object-fit:cover}
.nb-bx{position:absolute;inset-block-start:6px;inset-inline-start:6px;display:flex;flex-direction:column;align-items:flex-start;gap:3px}
.nb-x{padding:2px 6px;border:1px solid var(--line,#252b3a);border-radius:5px;background:rgba(0,0,0,.8);color:var(--ok,#2ee59d);font:600 11.5px Consolas,monospace}
.nb-x.nb-xn{color:var(--acc,#ffd23f)}
.nb-px{position:absolute;inset-block-start:6px;inset-inline-end:6px;padding:2px 6px;border-radius:5px;background:rgba(0,0,0,.8);font:700 10px Consolas,monospace;letter-spacing:.06em}
.nb-px.nb-close{color:var(--ok,#2ee59d)}.nb-px.nb-near{color:var(--acc,#ffd23f)}.nb-px.nb-far{color:var(--mut,#8f99ad)}
.nb-du{position:absolute;inset-block-end:6px;inset-inline-end:6px;padding:1px 6px;border-radius:5px;background:rgba(0,0,0,.82);color:#fff;font:600 12px Consolas,monospace}
.nb-shc{position:absolute;inset-block-end:6px;inset-inline-start:6px;padding:2px 6px;border-radius:5px;background:var(--pink,#ff4f9a);color:#fff;font:700 10px Consolas,monospace}
.nb-tt{margin:6px 0 0;font-size:14px;font-weight:600;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.nb-tt a{color:var(--tx,#f2f4f9);text-decoration:none}.nb-tt a:hover{text-decoration:underline}
.nb-chn{align-self:flex-start;max-width:100%;padding:0;border:0;background:none;color:var(--cyan,#3ad7ff);font-size:12.5px;text-align:start;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
button.nb-chn:hover{text-decoration:underline}span.nb-chn{color:var(--mut,#8f99ad)}
.nb-n{margin:0;font-size:12.5px;color:var(--nl3,#c4cbda)}.nb-n b{color:var(--tx,#f2f4f9);font-weight:600}
.nb-no{color:var(--mut,#8f99ad);font-style:italic}.nb-ab{border-block-end:1px dotted var(--mut,#8f99ad);cursor:help}
.nb-src{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0 0}
.nb-sc{max-width:100%;overflow:hidden;padding:1px 7px;border:1px solid var(--line,#252b3a);border-radius:999px;background:var(--panel2,#161a25);color:var(--mut,#8f99ad);font-size:11px;white-space:nowrap;text-overflow:ellipsis}
.nb-acts{display:flex;flex-wrap:wrap;gap:5px;margin-top:auto;padding-top:6px}
.nb-ib{padding:4px 8px;border:1px solid var(--line,#252b3a);border-radius:8px;background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);font-size:12px;font-weight:600}
.nb-ib:hover:not(:disabled){border-color:var(--mut,#8f99ad)}.nb-ib.on{border-color:var(--acc,#ffd23f);color:var(--acc,#ffd23f)}
.nb-foot{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px;margin:16px 0 6px;color:var(--mut,#8f99ad);font-size:13px}
.nb-ghost{padding:8px 16px;border:1px solid var(--line,#252b3a);border-radius:10px;background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);font-weight:700}
.nb-strip,.nb-sim{margin:6px 0 12px;padding:10px 12px 12px;border:1px solid var(--line,#252b3a);border-inline-start:3px solid var(--pink,#ff4f9a);border-radius:12px;background:var(--nd1,#0b0d13)}
.nb-sim{border-inline-start-color:var(--cyan,#3ad7ff)}.nb-sth{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px}
.nb-strip h3,.nb-sim h3{margin:0;font-size:15px;overflow-wrap:anywhere}.nb-strip small{color:var(--mut,#8f99ad)}
.nb-x0{margin-inline-start:auto;padding:0 6px;border:0;background:none;color:var(--mut,#8f99ad);font-size:22px;line-height:1}
.nb-row{display:flex;gap:10px;overflow-x:auto;padding:8px 0 4px;scroll-snap-type:x proximity}.nb-row .nb-card{flex:0 0 210px;scroll-snap-align:start}
.nb-g{margin-top:12px}.nb-g h3{margin:0 0 6px;font-size:14px;color:var(--nl3,#c4cbda)}
.nb-gl{display:grid;gap:4px;margin:0;padding:0;list-style:none}
.nb-gl li{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;min-width:0;padding:6px 10px;border:1px solid var(--line,#252b3a);border-radius:9px;background:var(--panel,#10131b)}
.nb-gl li>a,.nb-lk{min-width:0;font-weight:600;overflow-wrap:anywhere}.nb-gl small{color:var(--mut,#8f99ad);font-size:12px}
.nb-lk{padding:0;border:0;background:none;color:var(--cyan,#3ad7ff);text-align:start}.nb-lk:hover{text-decoration:underline}
.nb-v{font-size:10.5px;font-weight:800;letter-spacing:.05em}.nb-more{margin-top:6px;padding:2px 0;border:0;background:none;color:var(--cyan,#3ad7ff);font-size:12.5px}
.nb-stats{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,150px),1fr));gap:8px;margin:10px 0}
.nb-st{min-width:0;padding:8px 10px;border:1px solid var(--line,#252b3a);border-radius:10px;background:var(--panel,#10131b)}
.nb-st span{display:block;color:var(--mut,#8f99ad);font-size:11px;letter-spacing:.05em;text-transform:uppercase}.nb-st b{font:600 16px Consolas,monospace}
.nb-sg{grid-column:1/-1;margin:4px 0 -2px;padding-block-start:6px;border-block-start:1px solid var(--line,#252b3a);color:var(--nl3,#c4cbda);font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.nb-est{margin:8px 0;padding:10px 12px;border:1px dashed var(--line,#252b3a);border-radius:10px}.nb-est p{margin:2px 0;font-size:13px}.nb-est span{color:var(--mut,#8f99ad)}
.nb-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px;margin-top:6px}
.nb h3{margin:12px 0 4px;font-size:14px}.nb-ol,.nb-ul{margin:4px 0 0;padding-inline-start:20px;font-size:13px}.nb-ul{color:var(--nl3,#c4cbda)}
.nb-ol li{margin:3px 0;overflow-wrap:anywhere}.nb-ol small{margin-inline-start:6px;color:var(--mut,#8f99ad)}
.nb-chap{margin:4px 0;padding:0;list-style:none;font-size:13px}.nb-chap li{margin:2px 0}
.nb-tm{margin-inline-end:8px;font:600 12px Consolas,monospace;text-decoration:none}.nb-peaks{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0}
.nb-lines{max-height:440px;overflow:auto;padding:8px 10px;border:1px solid var(--line,#252b3a);border-radius:10px;background:var(--nd0,#05070b);font-size:13.5px}
.nb-lines p{margin:0 0 4px}.nb-plain{white-space:pre-wrap}
@media (max-width:640px){.nb-row .nb-card{flex-basis:170px}.nb-h{font-size:18px}.nb-fil{gap:8px 12px}}`;
  function css() {
    const D = G.document;
    if (!D || D.getElementById("nicheboard-css")) return;
    const s = D.createElement("style");
    s.id = "nicheboard-css"; s.textContent = CSS;
    (D.head || D.documentElement).appendChild(s);
  }
  function mount(o) {
    o = o || {};
    if (o.nodeType === 1) o = { root: o };
    B.o = Object.assign({}, B.o, o);
    const root = o.root || G.document, el = o.el && typeof o.el === "object" ? o.el : {};   // (the window: el = {videos, saved, channel, tx})
    const find = (v, id) => {
      if (v && typeof v === "object") return v;
      try { return typeof v === "string" ? root.querySelector(v) : root ? (root.getElementById ? root.getElementById(id) : root.querySelector("#" + id)) : null; } catch (e) { return null; }
    };
    B.el = { board: find(o.board || el.videos || el.board, "vBoard") || B.el.board || null, saved: find(o.saved || el.saved, "vSaved") || B.el.saved || null,
      channel: find(o.channel || el.channel, "chCard") || B.el.channel || null, tx: find(o.transcript || el.tx || el.transcript, "txPanel") || B.el.tx || null };
    const s = o.sid !== undefined ? o.sid : o.niche;
    if (s !== undefined && typeof s !== "function") B.sid = s || null;
    css(); prefsLoad();
    for (const place of Object.keys(B.el)) {
      const el = B.el[place];
      if (!el || B.bound.includes(el)) continue;
      B.bound.push(el);
      el.addEventListener("click", e => onClick(e, place));
      el.addEventListener("change", onChange);
    }
    drawAll(); watch();
    return API;
  }

  const API = { mount, show, niche: setNiche, refresh, setNiche, openChannel, openTranscript, openSimilar,
    core: { PAGE, VPH_DAYS, VPS_DAYS, FIL, ORDER, SORT, SK, TYPES, tabOf, ageHi, ageOf, feedSid, pass, order, acts, chNorm, txNorm, defaults },
    _state: () => B, _reset: reset, _settle: settle, _front: front };
  if (typeof document === "undefined" || typeof window === "undefined") {   // node (tools/nicheboard_selftest.py)
    if (typeof module !== "undefined") module.exports = API;
    return;
  }
  G.NicheBoard = API;
  G.addEventListener("nicheapp:niche", e => setNiche(e && e.detail ? e.detail.sid : null));
  G.addEventListener("focus", front);                   // the window back in front (it stays open for days beside the Editor): the
  G.document.addEventListener("visibilitychange", () => { if (!G.document.hidden) front(); });   // list it shows, when over a minute old
  const auto = () => { if (!B.bound.length && !G.NicheApp && G.document.getElementById("vBoard")) mount(); };   // a page that never calls
  //                                                       mount() (the Niche window calls it itself, with its router)
  if (G.document.readyState === "loading") G.document.addEventListener("DOMContentLoaded", () => setTimeout(auto, 0));
  else setTimeout(auto, 0);
})(typeof window !== "undefined" ? window : globalThis);
