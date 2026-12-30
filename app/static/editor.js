// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* editor.js - the Editor window (app/static/editor.html; answered by app/editor_api.py, the work is app/editor.py).
   ONE video at a time, three zones (a slim top bar, a preview, a timeline) and three steps:
     1 Your video  a small request form -> the SAME POST /api/upload HOME's Send uses (style, format, title, auto + the audio file, or
                   script + voice) -> then the sentence to type to Claude. "More choices" holds HOME's OWN boxes (sfxpick.js,
                   effortpick.js, footagepick.js, smartfinder.js, aibroll.js - the same form key "cat", so each one adds its field
                   exactly as on HOME): sound effects, effort, footage, niche / more photos, AI images. Closed = their defaults.
                   "Your rules" and the channel badge are HOME's fields too (rules / channel); the rules live under HOME's own
                   storage key, so what a member wrote on HOME is already here (and says so while the box is closed).
                   The window never edits: Claude does, in the chat.
     2 Timeline    GET /api/editor/<slug>/timeline every few seconds (?sig= : nothing is sent again while nothing changed): the lanes
                   Words / Footage / Graphics / Voice / Sound fill in shot by shot - a shot without footage is an empty block, never a
                   stand-in. A click on a shot: the preview plays its clip, the side panel says where it comes from and takes a note
                   for Claude (POST .../note: text and / or a one-tap chip). "For Claude" lists every note; Claude ticks them.
                   "Play the edit" (Space): a rough cut of the WHOLE video in the preview - the voice-over (GET .../voice) is the
                   clock, each shot's own file plays under it, a playhead runs over the lanes. Graphics are named, not drawn.
     3 Render      every shot has its footage + no open note -> ONE button, "Render my video" (POST .../render): the member's
                   approval AND the render on this PC, started by the studio as its own run (the render, the sound, the tool's own
                   done) - no sentence to type. "Approve the timeline" (POST .../approve) stays as the other way: Claude renders it
                   in the chat. A finished video plays in the preview, with Download and the link to its Post on YouTube box.
     CapCut / Premiere Pro  a box of its own under the preview (#fxBox): a ready timeline goes there through HOME's own Fast export
                   (GET / POST /api/fastexport: its why-not lines, the estimate, a look every 2 s while it builds), a finished video
                   through HOME's own finished-video exports (/api/capcut, /api/premiere) - the member's click, no route of the window's.
   Texts: t() / th() / tn() only (keys ed.* in app/static/i18n/*.json); the sentences for Claude come from the server (English on
   purpose, as on HOME). Never a local variable named t / th / tn. Never the browser's own confirm / alert / prompt boxes: say() from
   ask.js. */
(function () {
  "use strict";
  const $ = sel => document.querySelector(sel);
  const esc = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const mem = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
  };
  const CHIPS = ["wrong_subject", "something_else", "no_graphic", "too_long"];   // app/editor.py CHIPS: the codes Claude reads as words
  const POLL_MS = 4000, LIST_MS = 30000, PPS_MAX = 80, THUMBS_AT_ONCE = 3;
  const S = { list: [], listAt: 0, slug: "", view: "", tl: null, sig: "", sel: "", pps: 0, styles: [], style: "", mode: "audio", file: null,
              sending: false, off: false, gone: false, saved: 0, pvKey: "", layout: "", keys: new Map(), els: new Map(), flight: null,
              again: false, voices: false, busy: false };
  const SLUG = /^[A-Za-z0-9_][A-Za-z0-9_.-]{0,119}$/;

  async function api(path, body) {
    const opt = body === undefined ? { cache: "no-store" }
      : { method: "POST", headers: { "Content-Type": "application/json", "X-Studio": "1" }, body: JSON.stringify(body) };
    let res;
    try { res = await fetch(path, opt); } catch (e) { return { ok: false, status: 0, data: {} }; }
    let data = null;
    try { data = await res.json(); } catch (e) {}
    return { ok: res.ok, status: res.status, data: data && typeof data === "object" ? data : {} };
  }
  const link = (kind, id, v) => `/api/editor/${encodeURIComponent(S.slug)}/${kind}` + (id == null ? "" : "/" + encodeURIComponent(id)) + (v ? "?v=" + encodeURIComponent(v) : "");
  const clock = sec => I18N.clock(sec);
  const secs = v => I18N.unit(v, "second", { display: "narrow", digits: 1 });
  const pct = v => I18N.pct((Number(v) || 0) / 100);
  const pretty = v => String(v || "").replace(/_/g, " ");
  const kslug = v => String(v || "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
  const statusWord = code => (code === "waiting" ? t("idx.vids.waiting_for_claude")
    : I18N.has(`idx.vids.status_${kslug(code)}`) ? t(`idx.vids.status_${kslug(code)}`) : String(code || ""));
  const errText = code => (I18N.has(`ed.err.${kslug(code)}`) ? t(`ed.err.${kslug(code)}`) : t("ed.err.unknown"));
  function span(sec) {                                   // "about 1 h 20 min" for the time left
    sec = Math.max(60, Number(sec) || 0);
    const h = Math.floor(sec / 3600), m = Math.round((sec % 3600) / 60);
    return h ? I18N.unit(h, "hour") + " " + I18N.unit(m, "minute") : I18N.unit(m, "minute");
  }
  function whyNot(tl) {                                  // why the timeline cannot be approved yet, in one plain line
    if (tl.auto) return t("ed.why.auto");
    if (tl.elsewhere) return t("ed.why.elsewhere");
    if (tl.phase === "rendering") return t("ed.why.rendering");
    if (!tl.shots.length) return t("ed.why.no_plan");
    if (tl.counts.n_empty) return tn("ed.why.empty", tl.counts.n_empty);
    if (tl.counts.notes_open) return tn("ed.why.notes", tl.counts.notes_open);
    return "";
  }
  const canRender = tl => !!tl && (tl.ready || tl.phase === "approved");   // the Render button: a ready timeline, or one already approved
  const renderStopped = tl => !!tl && !!tl.render && !tl.render.on && tl.render.step === "stopped" && tl.phase !== "done" && tl.phase !== "rendering";
  const shotOf = id => (S.tl ? S.tl.shots.find(x => String(x.id) === String(id)) : null) || null;
  const noteWhere = n => (n.shot == null || n.gone ? t("ed.notes.whole") : t("ed.shot.n", { n: n.shot }));

  // ------------------------------------------------------------------------------------------------ which video
  function hashSlug() {
    let h = location.hash.replace(/^#/, "");
    try { h = decodeURIComponent(h); } catch (e) {}
    return h;
  }
  function setHash(h) { try { history.replaceState(null, "", "#" + h); } catch (e) {} }

  async function loadList(force) {
    if (!force && Date.now() - S.listAt < LIST_MS) return;
    const r = await api("/api/editor/projects"), was = S.off;
    if (S.view !== "work") S.off = r.status === 0;        // (an open video's own look says whether the studio answers)
    if (r.ok && Array.isArray(r.data.projects)) { S.list = r.data.projects; S.listAt = Date.now(); }
    if (was !== S.off) drawBar(); else drawPicker();
  }

  async function route() {
    const h = hashSlug();
    await loadList(true);
    if (h === "new") return showNew();
    if (SLUG.test(h)) return openProject(h);
    const last = mem.get("yta_ed_last");
    const first = S.list.find(p => p.slug === last) || S.list[0];
    if (first) return openProject(first.slug);
    showNew();
  }

  function showNew() {
    S.view = "new"; S.slug = ""; S.tl = null; S.sig = ""; S.sel = ""; S.gone = false;
    stopPreview();
    setHash("new");
    $("#vWork").hidden = true; $("#vNew").hidden = false;
    closeDrawer();
    loadStyles();
    drawBar(); drawForm();
  }

  function openProject(slug) {
    if (S.view === "work" && S.slug === slug && S.tl) return;
    S.view = "work"; S.slug = slug; S.tl = null; S.sig = ""; S.sel = ""; S.gone = false; S.pvKey = ""; S.layout = ""; S.pps = 0;
    S.keys.clear(); S.els.clear();
    stopPreview();
    setHash(slug); mem.set("yta_ed_last", slug);
    $("#vNew").hidden = true; $("#vWork").hidden = false;
    for (const id of ["lWords", "lFoot", "lGfx", "lRuler", "lVoice", "lSound"]) { $("#" + id).innerHTML = ""; delete $("#" + id).dataset.key; }
    closeDrawer();
    drawAll();
    load(true);
  }

  // ONE look at the video at a time. A tick that comes while a look is under way (a slow studio: this PC is making a video) starts
  // no second one - and the look under way is always used, never thrown away. must = something was just saved (a note, the
  // approval) or another video was opened: one more look right after the one under way. The promise ends when all of it is drawn.
  function load(must) {
    if (S.view !== "work" || !S.slug) return Promise.resolve();
    if (S.flight) { if (must) S.again = true; return S.flight; }
    const end = () => { S.flight = null; };
    S.flight = look().then(end, end);
    return S.flight;
  }
  async function look() {
    const slug = S.slug;
    const r = await api(`/api/editor/${encodeURIComponent(slug)}/timeline` + (S.sig ? "?sig=" + encodeURIComponent(S.sig) : ""));
    if (slug === S.slug && S.view === "work") took(r);    // (else the member opened another video meanwhile)
    if (S.again) { S.again = false; if (S.view === "work" && S.slug) return look(); }
  }
  function took(r) {                                      // what the studio answered -> the page
    const was = S.off;
    S.off = r.status === 0;
    if (r.status === 404) { S.gone = true; S.tl = null; S.listAt = 0; drawAll(); return; }
    if (!r.ok) { if (was !== S.off) drawBar(); return; }
    if (r.data.same) { if (was) drawBar(); return; }
    if (typeof r.data.phase !== "string" || !Array.isArray(r.data.shots)) { if (was) drawBar(); return; }   // (an answer cut off on the way - a busy PC, a studio that just restarted: no timeline in it, so the page keeps what it shows and looks again)
    S.gone = false;
    S.tl = r.data; S.sig = r.data.sig || "";
    if (S.sel && !shotOf(S.sel)) S.sel = "";
    drawAll();
  }

  function drawAll() { drawBar(); drawStage(); drawFx(); drawTimeline(); drawSide(); drawDrawer(); }

  // ------------------------------------------------------------------------------------------------ the top bar
  function drawPicker() {
    const cur = S.tl && S.tl.slug === S.slug ? S.tl : S.list.find(p => p.slug === S.slug);
    $("#pickT").textContent = S.view === "new" ? t("ed.pick.new") : cur ? cur.title : S.slug;
    const box = $("#pickList");
    if (box.hidden) return;
    box.innerHTML = `<button type="button" class="prow new" data-slug="">${th("ed.pick.new_row")}</button>`
      + (S.list.length ? S.list.map(p => `<button type="button" class="prow${p.slug === S.slug ? " on" : ""}" data-slug="${esc(p.slug)}">`
        + `<b>${esc(p.title)}</b><i class="${esc(kslug(p.status))}">${esc(statusWord(p.status))}${p.status === "running" ? " · " + esc(pct(p.pct)) : ""}</i>`
        + `<span>${esc(p.style_name || p.style || "")}</span>${p.notes ? `<em>${esc(tn("ed.pick.notes", p.notes))}</em>` : p.approved ? `<em>${th("ed.pick.approved")}</em>` : ""}</button>`).join("")
        : `<div class="pempty">${th("ed.pick.empty")}</div>`);
  }
  function togglePicker(open) {
    const box = $("#pickList");
    open = open == null ? box.hidden : open;
    box.hidden = !open;
    $("#pickB").setAttribute("aria-expanded", String(open));
    if (open) { drawPicker(); loadList(true); }
  }

  function pillNow() {
    if (S.off) return [t("ed.pill.offline"), "err"];
    if (Date.now() - S.saved < 2500) return [t("ed.pill.saved"), "ok"];
    if (S.view === "new") { const f = formState(); return [f.why, f.ok ? "go" : ""]; }   // what is still missing, next to the button
    const tl = S.tl;
    if (S.gone) return [t("ed.pill.gone"), "err"];
    if (!tl) return [t("common.loading"), ""];
    if (tl.stopped) return [t("ed.pill.stopped"), "err"];
    if (tl.phase === "editing" || tl.phase === "rendering") {
      const cur = tl.progress.steps.find(x => x.now);
      if (!cur && tl.phase === "rendering") return [t("ed.pill.step", { step: t("ed.pstep.render"), pct: pct(tl.progress.pct) }), "run"];   // (a render between two written steps - the window's own run too: never "Claude is working")
      return [cur ? t("ed.pill.step", { step: t(`ed.pstep.${cur.key}`), pct: pct(tl.progress.pct) }) : t("ed.pill.working", { pct: pct(tl.progress.pct) }), "run"];
    }
    return [t(`ed.pill.${tl.phase}`), tl.phase === "done" || tl.phase === "approved" ? "ok" : tl.phase === "ready" ? "go" : ""];
  }

  function drawBar() {
    drawPicker();
    const tl = S.tl, step = S.view === "new" ? 1 : tl ? tl.step : 2;
    document.querySelectorAll("#steps li").forEach((li, i) => {
      const n = i + 1;
      li.classList.toggle("on", n === step);
      li.classList.toggle("done", n < step || (n === 3 && S.view === "work" && !!tl && tl.phase === "done"));
      if (n === step) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
    });
    const [words, kind] = pillNow(), pill = $("#pill");
    pill.textContent = words; pill.className = "pill" + (kind ? " " + kind : "");
    const go = $("#go"), post = $("#post");
    let label = t("ed.go.approve"), on = false, why = "", showPost = false;
    if (S.view === "new") {
      const f = formState();
      if (wayNow() === "clone") { label = t("ed.new.clone_copy"); on = f.ok; why = f.ok ? "" : f.why; }   // (a style, not a video: the sentence for Claude)
      else { label = S.sending ? t("idx.common.saving") : t("idx.common.send_to_claude"); on = f.ok && !S.sending; why = f.ok ? "" : f.why; }
    } else if (tl) {
      if (tl.phase === "done") { showPost = !!tl.video; label = t("ed.go.done"); why = tl.video ? "" : t("ed.why.no_video"); }
      else if (tl.phase === "rendering") { label = t("ed.go.rendering"); why = t("ed.why.rendering"); }
      else { label = t("ed.go.render"); on = canRender(tl) && !S.busy; why = canRender(tl) ? "" : whyNot(tl); }
    }
    const dl = $("#dl");
    go.hidden = showPost; post.hidden = !showPost; dl.hidden = !showPost;
    if (showPost) { post.href = "/#post:" + encodeURI(tl.video.post); dl.href = link("video", null, tl.video.v); dl.setAttribute("download", tl.slug + ".mp4"); }
    go.textContent = label; go.disabled = !on; go.title = why;
    drawPlay();
  }

  // ------------------------------------------------------------------------------------------------ step 1: Your video
  // ---- three ways to a style (2026-11-30, the owner: "not sleeping on the features we built"): the Reaper builds it (HOME's own
  //      option - no style to pick - while the studio's reaper_style switch is on), pick one, or clone one from a channel (the
  //      Video Reaper: started in the chat by the sentence this box writes - the window sends no reap request itself)
  const YT_LINK = /^(https?:\/\/)?((www|m)\.)?(youtube\.com\/|youtu\.be\/)\S+$|^@[\w.\-]{2,100}$/i;
  const wayNow = () => (S.way === "reaper" && !S.reaper ? "pick" : S.way || "pick");
  function cloneLink() { const v = $("#cLink").value.trim(); return YT_LINK.test(v) ? (v.startsWith("@") ? "https://www.youtube.com/" + v : v) : ""; }
  const cloneSay = () => `reap the style of this channel ${cloneLink()}`;
  function setWay(w) { S.way = w; S.wayPicked = true; styleChoices(); drawForm(); }
  function drawWays() {
    const w = wayNow();
    $("#wReaper").hidden = !S.reaper;
    for (const b of document.querySelectorAll("#ways .way")) { const on = b.dataset.way === w; b.classList.toggle("on", on); b.setAttribute("aria-pressed", String(on)); }
    $("#boxReaper").hidden = w !== "reaper"; $("#boxClone").hidden = w !== "clone";
    $("#styles").hidden = w !== "pick"; $("#styleSub").hidden = w !== "pick";
    const say = cloneLink() ? cloneSay() : "";
    $("#cSay").hidden = !say;
    $("#cSay").innerHTML = say ? `<code>${esc(say)}</code><button type="button" class="ghost sm" data-copy="${esc(say)}">${th("common.copy")}</button>` : "";
  }
  function formState() {
    const w = wayNow();
    if (w === "clone") return cloneLink() ? { ok: true, why: t("ed.new.clone_ready") } : { ok: false, why: t("ed.new.why_clone") };
    if (S.mode === "audio" && !S.file) return { ok: false, why: t("ed.new.why_audio") };
    if (S.mode === "script" && $("#nScript").value.trim().length <= 20) return { ok: false, why: t("ed.new.why_script") };
    if (S.mode === "script" && !$("#nVoice").value) return { ok: false, why: t("ed.new.why_voice") };
    if (w === "pick" && !S.style) return { ok: false, why: t("ed.new.why_style") };
    return { ok: true, why: t("ed.new.ready") };
  }
  const RULES_KEY = "yta_rules_cat";                       // HOME's own key (index.html rulesSave): one set of rules for both forms
  const RULES_OLD = "B-roll first: real footage of exactly what is said. Graphics only as accents (max one every ~8 s), never a graphic every second. No filler stock.";   // the old pre-filled default: never the member's own words (index.html rulesInit)
  function rulesLoad() { const own = mem.get(RULES_KEY); $("#nRules").value = own && own !== RULES_OLD ? own : ""; rulesDraw(); }
  function rulesDraw() { const on = !!$("#nRules").value.trim(); $("#nRulesOn").hidden = !on; $("#nMoreOn").hidden = !on; }
  function rulesSave() { mem.set(RULES_KEY, $("#nRules").value.trim()); rulesDraw(); }
  function drawForm() {
    $("#mAudio").classList.toggle("on", S.mode === "audio"); $("#mAudio").setAttribute("aria-pressed", String(S.mode === "audio"));
    $("#mScript").classList.toggle("on", S.mode === "script"); $("#mScript").setAttribute("aria-pressed", String(S.mode === "script"));
    $("#boxAudio").hidden = S.mode !== "audio"; $("#boxScript").hidden = S.mode !== "script";
    drawWays();
    $("#picked").textContent = S.file ? t("ed.new.picked", { name: S.file.name, size: I18N.bytes(S.file.size) }) : "";
    const words = $("#nScript").value.trim().split(/\s+/).filter(Boolean).length;
    $("#wc").textContent = words ? tn("ed.new.wc", words, { min: Math.max(1, Math.round(words / 150)) }) : "";
    if (window.SfxPick) SfxPick.set("cat", { seconds: S.mode === "audio" ? S.fileSecs : words > 20 ? words / 150 * 60 : null });   // the honest extra time of the sound pass, as on HOME
    $("#nWhy").textContent = formState().why;
    drawBar();
  }
  function setMode(m) {
    S.mode = m;
    if (m === "script" && !S.voices && window.MyVoices) {  // the studio's own voice picker (My voices first), filled once
      S.voices = true;
      MyVoices.fill($("#nVoice"), { skip: ["auto", "own"], preferMine: true, onChange: drawForm }).then(drawForm);
    }
    drawForm();
  }
  function pickFile(f) {
    if (!f) return;
    S.file = f; S.fileSecs = null;
    if (!$("#nTitle").value.trim()) $("#nTitle").value = f.name.replace(/\.[^.]+$/, "");
    if (window.SfxPick) SfxPick.duration(f).then(s => { if (S.file === f) { S.fileSecs = s; drawForm(); } });
    drawForm();
  }
  async function loadStyles() {
    if (S.styles.length) return drawStyles();
    const r = await api("/api/styles");
    if (!r.ok || !Array.isArray(r.data.styles)) return;
    const mine = s => (s.user || s.mine ? 1 : 0);
    S.styles = r.data.styles.map((s, i) => [s, i]).sort((a, b) => mine(b[0]) - mine(a[0]) || a[1] - b[1]).map(x => x[0]);   // the member's own styles first
    const last = S.list.length ? S.list[0].style : "";   // the style of their newest video is picked to begin with
    if (!S.style && last && S.styles.some(s => s.id === last)) S.style = last;
    if (S.reaper === undefined) {                         // the studio's own switch for "the Reaper builds my style" (HOME reads the same)
      const fl = await api("/api/flags");
      S.reaper = !!(fl.ok && fl.data.reaper_style);
    }
    wayDefault();
    drawStyles(); styleChoices(); drawForm();
  }
  function wayDefault() {                                 // to begin with: the style of their newest video; none yet = the Reaper builds it
    if (!S.wayPicked) S.way = S.style ? "pick" : S.reaper ? "reaper" : "pick";   // (as on HOME, where that option starts selected)
  }
  function styleChoices() {                               // the choices that depend on the style (more photos: only where the style allows it)
    if (window.SmartFinder && SmartFinder.style) SmartFinder.style(wayNow() === "pick" ? (S.styles.find(s => s.id === S.style) || null) : null);
  }
  function drawStyles() {
    $("#styles").innerHTML = S.styles.map(s => `<button type="button" class="sc${s.id === S.style ? " on" : ""}" data-style="${esc(s.id)}" aria-pressed="${s.id === S.style}">`
      + `<span class="ph">${s.poster ? `<img src="${esc(s.poster)}" alt="" loading="lazy">` : ""}${s.user || s.mine ? `<i>${th("idx.common.your_style_badge")}</i>` : ""}</span>`
      + `<b>${esc(s.name)}</b><span class="ni">${esc(s.niche || s.tagline || "")}</span></button>`).join("");
    const on = $("#styles .sc.on");
    if (on && on.scrollIntoView) on.scrollIntoView({ block: "nearest", inline: "nearest" });
  }
  function stylePreview(card, on) {                       // hover (or keyboard focus): the style's own preview plays in its card
    const s = S.styles.find(x => x.id === card.dataset.style), ph = card.querySelector(".ph");
    let v = ph.querySelector("video");
    if (!on) { if (v) v.remove(); return; }
    if (v || !s || !s.preview) return;
    v = document.createElement("video");
    v.muted = true; v.loop = true; v.playsInline = true; v.src = s.preview;
    ph.appendChild(v);
    v.play().catch(() => {});
  }
  // ---- a voice heard before it is chosen (GET /api/voices/sample: a free voice or one of My voices; the others have none here)
  let hearA = null;
  function hearEnd(a, msg) {
    if (a && hearA !== a) return;
    hearA = null;
    const b = $("#nHear");
    b.disabled = false; b.textContent = t("ed.new.hear");
    $("#nHearMsg").textContent = msg || "";
  }
  function hearVoice() {
    const v = $("#nVoice").value, b = $("#nHear");
    if (hearA) { try { hearA.pause(); } catch (e) {} return hearEnd(null, ""); }
    if (!v) return;
    const a = new Audio();
    a.src = "/api/voices/sample?voice=" + encodeURIComponent(v);
    hearA = a;
    b.textContent = t("ed.new.hear_wait"); $("#nHearMsg").textContent = "";
    a.addEventListener("playing", () => { if (hearA === a) b.textContent = t("ed.new.hear_stop"); });
    a.addEventListener("ended", () => hearEnd(a, ""));
    a.addEventListener("error", () => hearEnd(a, t("ed.new.hear_none")));
    const pr = a.play();
    if (pr && pr.catch) pr.catch(() => hearEnd(a, t("ed.new.hear_none")));
  }
  async function send() {
    if (!formState().ok || S.sending) return;
    const fd = new FormData();                            // HOME's own fields (index.html's Send; app/reqopts.py catalog)
    const reaper = wayNow() === "reaper";                 // (no style field = the Reaper builds it: app/reqopts.py catalog, as HOME sends it)
    if (!reaper) fd.append("style", S.style);
    else {
      const mine = $("#rChan").value.trim(), refs = $("#rRefs").value.split(/[\s,]+/).filter(Boolean).slice(0, 3);
      if (mine) fd.append("my_channel", mine);
      if (refs.length) fd.append("niche_refs", refs.join("\n"));
    }
    fd.append("format", "long"); fd.append("title", $("#nTitle").value.trim()); fd.append("channel", $("#nChannel").value.trim()); fd.append("auto", "on");
    fd.append("rules", $("#nRules").value.trim()); rulesSave();
    if (S.mode === "audio") fd.append("audio", S.file);
    else { fd.append("script", $("#nScript").value); fd.append("voice", $("#nVoice").value || ""); }
    for (const box of [window.SfxPick, window.AiBroll, window.EffortPick, window.SmartFinder]) if (box && box.add) box.add(fd, "cat");   // HOME's own choices, as HOME sends them
    S.sending = true; drawBar();
    let j = null;
    try { j = await (await fetch("/api/upload", { method: "POST", body: fd })).json(); } catch (e) { j = null; }
    S.sending = false;
    if (!j || j.error || !j.slug) { drawBar(); say((j && j.error) || t("ed.err.offline")); return; }
    S.file = null; S.fileSecs = null; $("#file").value = ""; $("#nTitle").value = ""; $("#nScript").value = "";
    S.listAt = 0;
    await loadList(true);
    openProject(j.slug);                                  // step 2: the timeline, with the sentence to type to Claude
  }

  // ------------------------------------------------------------------------------------------------ the preview
  function stopPreview() { stopPlay(true); P.t = 0; const v = $("#pvBox video"); if (v) { try { v.pause(); } catch (e) {} v.removeAttribute("src"); try { v.load(); } catch (e) {} } S.pvKey = ""; $("#pvBox").innerHTML = ""; }
  function card(title, sub, sentence, extra) {
    return `<div class="msg"><b>${esc(title)}</b>${sub ? `<p>${esc(sub)}</p>` : ""}`
      + (sentence ? `<div class="cmd"><code>${esc(sentence)}</code><button type="button" class="ghost sm" data-copy="${esc(sentence)}">${th("common.copy")}</button></div>` : "")
      + (extra || "") + `</div>`;
  }
  // the other ways to render this video - a rented GPU (its price is shown first, the yes to it is given there), a Premiere /
  // CapCut project: HOME's own boxes on that video's card (My videos), one click away (the CapCut / Premiere Pro exports are also
  // in the window's own box under the preview: drawFx). The window never starts a paid render.
  const otherWays = tl => `<p class="ways"><a href="/#vids:${encodeURIComponent(tl.slug)}&focus=video:${encodeURIComponent(tl.slug)}" target="_blank" rel="noopener">${th("ed.card.other_ways")}</a></p>`;
  function drawStage() {
    if (P.on) return;                                     // (Play the edit has the preview until it stops)
    const box = $("#pvBox"), cap = $("#pvCap"), tl = S.tl;
    let key = "", html = "", capHtml = "";
    if (S.gone) { key = "gone"; html = card(t("ed.card.gone"), t("ed.card.gone_sub")); }
    else if (!tl) { key = "load"; html = card(t("common.loading"), ""); }
    else {
      const shot = S.sel ? shotOf(S.sel) : null;
      if (shot) {
        key = `s|${tl.slug}|${shot.id}|${shot.kind}|${shot.v || ""}`;
        if (shot.kind === "video") html = `<video src="${esc(link("clip", shot.id, shot.v))}" muted loop autoplay playsinline controls></video>`;
        else if (shot.kind === "photo") html = `<img src="${esc(link("clip", shot.id, shot.v))}" alt="">`;
        else if (shot.kind === "graphic") html = card(t("ed.pv.graphic"), t("ed.pv.graphic_sub"));
        else html = card(t("ed.pv.none"), t("ed.pv.none_sub"));
        capHtml = `<b>${th("ed.shot.n", { n: shot.id })}</b><span>${esc(clock(shot.start))} – ${esc(clock(shot.start + shot.dur))}</span><span>${esc(secs(shot.dur))}</span><span>${th(`ed.kind.${shot.kind}`)}</span>`;
      } else {
        const rn = tl.render;
        key = `ph|${tl.slug}|${tl.phase}|${tl.stopped}|${tl.error}|${tl.video ? tl.video.v : ""}|${tl.approved_at || ""}|${tl.auto}|${tl.shots.length ? 1 : 0}|${rn ? rn.step + (rn.on ? 1 : 0) + rn.note + (rn.qc ? 1 : 0) + rn.error + rn.sound : ""}`;
        if (tl.phase === "done" && tl.video) html = `<video src="${esc(link("video", null, tl.video.v))}" controls playsinline></video>`;
        else if (tl.phase === "done") html = card(t("ed.card.done"), t("ed.card.done_sub"));
        else if (tl.stopped) html = card(t("ed.card.stopped"), t("ed.card.stopped_sub"), tl.say.make, tl.error ? `<p class="muted" dir="ltr">${esc(tl.error)}</p>` : "");
        else if (tl.elsewhere) html = card(t("ed.why.elsewhere"), "");
        else if (tl.auto) html = card(t("ed.card.auto"), t("ed.card.auto_sub"));
        else if (tl.phase === "waiting") html = card(t("ed.card.waiting"), t("ed.card.waiting_sub"), tl.say.make);
        else if (renderStopped(tl) && rn.error === "check") html = card(t("ed.card.render_check"), t("ed.card.render_check_sub"), tl.say.render);   // (the last check refused the video: another press cannot fix that)
        else if (renderStopped(tl)) html = card(t("ed.card.render_stopped"), t("ed.card.render_stopped_sub"), tl.say.render);
        else if (tl.phase === "approved") html = card(t("ed.card.approved", { time: I18N.time(tl.approved_at) }), t("ed.card.approved_sub"), tl.say.render,
          `<button type="button" class="link" data-act="unapprove">${th("ed.card.unapprove")}</button>` + otherWays(tl));
        else if (tl.phase === "rendering") html = card(t("ed.card.rendering"), rn && rn.on ? t("ed.card.win_render_sub", { step: t(`ed.rstep.${rn.step}`) }) : t("ed.card.rendering_sub"));
        else if (tl.phase === "ready") html = card(t("ed.card.ready"), t("ed.card.ready_sub"), "",
          `<button type="button" class="link" data-act="approve">${th("ed.go.approve")}</button>` + otherWays(tl));
        else html = card(t("ed.card.editing"), tl.shots.length ? t("ed.card.editing_sub") : t("ed.card.planning_sub"));
        if (tl.shots.length) capHtml = `<span>${th("ed.cap.count", { placed: tl.counts.placed, need: tl.counts.need })}</span>`
          + (tl.counts.graphics ? `<span>${esc(tn("ed.cap.graphics", tl.counts.graphics))}</span>` : "");
        if (tl.counts.unfree && (tl.phase === "ready" || tl.phase === "approved" || tl.phase === "done"))   // what Claude says at delivery - said here too: a render from this window has no delivery report
          capHtml += `<span class="warn">${th("ed.cap.rights", { n: tl.counts.unfree, all: tl.counts.need })}</span>`;
        if (tl.phase === "done" && rn && rn.note === "sound") capHtml += `<span class="warn">${th("ed.done.note_sound")}</span>`;
        if (tl.phase === "done" && rn && rn.step === "done" && rn.sound === "auto") capHtml += `<span>${th("ed.done.note_auto")}</span>`
          + `<span class="cmd"><code>${esc(tl.say.sound)}</code><button type="button" class="ghost sm" data-copy="${esc(tl.say.sound)}">${th("common.copy")}</button></span>`;
        if (tl.phase === "done" && rn && rn.qc) capHtml += `<span class="warn">${th("ed.done.note_qc")}</span>`;
      }
    }
    if (key !== S.pvKey) {                                // (the same picture is never loaded again: a look every few seconds must not restart a clip)
      const old = box.querySelector("video");
      if (old) { try { old.pause(); } catch (e) {} }
      S.pvKey = key; box.innerHTML = html;
    }
    cap.innerHTML = capHtml;
  }

  // ------------------------------------------------------------------------------------------------ play the whole edit
  // A ROUGH CUT in the preview, before anything renders: the voice-over is the clock and each shot's own file plays under it from
  // the second the render starts it on (tl.clip_in); a photo pushes in slowly; a shot without footage says so - never a stand-in.
  // The style's graphics are only NAMED on their shot (they are drawn at the render); no sound effects, no music. Nothing is
  // written, nothing is rendered. Space / the Play button; a click on the timeline moves the play there; a pause lands on its shot.
  const P = { on: false, slug: "", t: 0, audio: null, raf: 0, id: "", at0: 0, t0: 0, sec: -1 };
  const playable = tl => !!tl && !S.gone && tl.shots.length > 0 && !(tl.phase === "done" && tl.video);
  function shotIndex(sec) {                               // the shot on screen at that second (the first one, before any starts)
    const a = S.tl.shots;
    let lo = 0, hi = a.length - 1;
    while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (a[mid].start <= sec) lo = mid; else hi = mid - 1; }
    return lo;
  }
  const playClock = () => (P.audio ? P.audio.currentTime : P.at0 + (performance.now() - P.t0) / 1000);
  const playVids = () => Array.from(document.querySelectorAll("#plyr video"));
  function drawPlay() {                                   // the Play button and its clock
    const tl = S.tl, ok = S.view === "work" && playable(tl);
    const b = $("#playB");
    b.disabled = !ok && !P.on;
    b.classList.toggle("on", P.on); b.setAttribute("aria-pressed", String(P.on));
    $("#playI").textContent = P.on ? "❚❚" : "▶";
    $("#playT").textContent = P.on ? t("ed.play.pause") : t("ed.play.play");
    $("#playTime").textContent = ok || P.on ? `${clock(P.t)} / ${clock(tl ? tl.duration : 0)}` : "";
  }
  function setClip(v, x) {                                // a <video> of the play layer takes a shot's own file, parked on its first frame
    v.dataset.id = String(x.id);
    v.src = link("clip", x.id, x.v);
    v.addEventListener("loadedmetadata", () => {
      if (v.dataset.id !== String(x.id) || P.id === String(x.id)) return;
      try { v.currentTime = Math.min((S.tl && S.tl.clip_in) || 0, Math.max(0, (v.duration || 1) - 0.1)); } catch (e) {}
    }, { once: true });
  }
  function clipAt(v, x, now) {                            // where the shot's file stands at this moment (a short file holds its last frame)
    const at = ((S.tl && S.tl.clip_in) || 0) + Math.max(0, now - x.start);
    return isFinite(v.duration) && v.duration > 0 ? Math.min(at, Math.max(0, v.duration - 0.05)) : at;
  }
  function keepStep(x, now) {                             // the clip stays on the voice: a drift or a stall is put right
    if (x.kind !== "video") return;
    const v = playVids().find(e => e.dataset.id === String(x.id) && !e.classList.contains("hid"));
    if (!v || v.readyState < 1) return;
    const at = clipAt(v, x, now), waiting = !!P.audio && (P.audio.paused || P.audio.readyState < 3);
    if (Math.abs(v.currentTime - at) > 0.4) { try { v.currentTime = at; } catch (e) {} }
    const held = isFinite(v.duration) && at >= v.duration - 0.06;
    if (waiting || held) { if (!v.paused) v.pause(); } else if (v.paused) v.play().catch(() => {});
  }
  function showShot(i, now) {
    const tl = S.tl, x = tl.shots[i], pl = $("#plyr");
    if (!pl) return;
    P.id = String(x.id);
    const vs = playVids(), img = pl.querySelector("img"), msg = pl.querySelector(".pmsg");
    let v = null;
    if (x.kind === "video" && vs.length) {
      v = vs.find(e => e.dataset.id === P.id) || vs.find(e => e.classList.contains("hid")) || vs[0];
      if (v.dataset.id !== P.id) setClip(v, x);
      const go = () => { if (!P.on || P.id !== String(x.id)) return; try { v.currentTime = clipAt(v, x, playClock()); } catch (e) {} v.play().catch(() => {}); };
      if (v.readyState >= 1) go(); else v.addEventListener("loadedmetadata", go, { once: true });
    }
    for (const e of vs) { const mine = e === v; e.classList.toggle("hid", !mine); if (!mine) { try { e.pause(); } catch (err) {} } }
    const photo = x.kind === "photo";
    img.classList.toggle("hid", !photo);
    if (photo) {
      img.classList.remove("kb"); img.src = link("clip", x.id, x.v);
      img.style.setProperty("--kb", Math.max(x.dur, 1) + "s");
      void img.offsetWidth; img.classList.add("kb");      // (the slow push-in starts again on every photo)
    }
    const words = x.kind === "graphic" || x.kind === "none";
    msg.hidden = !words;
    if (words) msg.innerHTML = x.kind === "none" ? card(t("ed.pv.none"), t("ed.pv.none_sub"))
      : card(t("ed.pv.graphic"), (x.graphics || []).map(g => pretty(g.type) + (g.text ? ": " + g.text : "")).join(" · ") || t("ed.pv.graphic_sub"));
    $("#plG").innerHTML = words ? "" : (x.graphics || []).slice(0, 3).map(g => `<span dir="auto"><b>${esc(pretty(g.type))}</b>${esc(g.text || "")}</span>`).join("");
    const nx = tl.shots.slice(i + 1, i + 4).find(s => s.kind === "video" && s.v), free = vs.find(e => e !== v);
    if (nx && free && !vs.some(e => e.dataset.id === String(nx.id))) setClip(free, nx);   // the next clip loads now: the cut to it shows its picture at once
    document.querySelectorAll("#track .b.now").forEach(el => el.classList.remove("now"));
    const e = S.els.get(P.id);
    if (e) { e.w.classList.add("now"); e.f.classList.add("now"); }
    $("#pvCap").innerHTML = `<b>${th("ed.shot.n", { n: x.id })}</b><span>${esc(clock(x.start))} – ${esc(clock(x.start + x.dur))}</span><span>${th(`ed.kind.${x.kind}`)}</span><span dir="auto">${esc(x.words)}</span>`;
  }
  function tick() {
    if (!P.on) return;
    const tl = S.tl;
    if (!tl || tl.slug !== P.slug || S.view !== "work" || !tl.shots.length) { stopPlay(true); drawStage(); return; }
    const now = playClock();
    if (now >= tl.duration - 0.05) { P.t = tl.duration; stopPlay(); return; }
    P.t = now;
    const i = shotIndex(now), x = tl.shots[i];
    if (String(x.id) !== P.id) showShot(i, now); else keepStep(x, now);
    const head = $("#pHead"), sc = scroller(), px = now * S.pps;
    head.hidden = false; head.style.setProperty("--s", String(now));
    if (px < sc.scrollLeft + 20 || px > sc.scrollLeft + sc.clientWidth - 60) sc.scrollLeft = Math.max(0, px - sc.clientWidth * 0.15);
    const whole = Math.floor(now);
    if (whole !== P.sec) { P.sec = whole; $("#playTime").textContent = `${clock(now)} / ${clock(tl.duration)}`; }
    P.raf = requestAnimationFrame(tick);
  }
  function startPlay(from) {
    const tl = S.tl;
    if (!playable(tl)) return;
    stopPlay(true);
    from = Math.min(Math.max(0, Number(from) || 0), Math.max(0, tl.duration - 0.2));
    const old = $("#pvBox video");
    if (old) { try { old.pause(); } catch (e) {} }
    P.on = true; P.slug = tl.slug; P.id = ""; P.t = from; P.at0 = from; P.t0 = performance.now(); P.sec = -1;
    if (S.sel) { S.sel = ""; $("#noteText").value = ""; drawSel(); drawSide(); }   // while it plays the side panel says where the video stands; a pause picks its shot
    S.pvKey = "play";
    $("#pvBox").innerHTML = `<div class="plyr" id="plyr"><video muted playsinline preload="auto"></video><video class="hid" muted playsinline preload="auto"></video>`
      + `<img class="hid" alt=""><div class="pmsg" hidden></div><div class="gch" id="plG"></div>`
      + `<span class="rough" title="${esc(tl.voice ? t("ed.play.note") : t("ed.play.novoice"))}">${th("ed.play.rough")}</span></div>`;
    if (tl.voice) {
      const a = new Audio();
      const drop = () => { if (P.audio === a) { P.audio = null; P.at0 = P.t; P.t0 = performance.now(); } };   // (a voice file this browser cannot play: the edit still plays, silent)
      a.preload = "auto"; a.src = link("voice", null, tl.voice.v);
      a.addEventListener("error", drop);
      a.addEventListener("ended", () => { if (P.audio === a) { P.t = tl.duration; stopPlay(); } });
      try { a.currentTime = from; } catch (e) {}
      P.audio = a;
      a.play().catch(drop);
    }
    drawPlay();
    P.raf = requestAnimationFrame(tick);
  }
  function stopPlay(quiet) {                              // quiet: the caller draws the preview itself (another video, the form)
    if (!P.on) return;
    P.on = false;
    cancelAnimationFrame(P.raf);
    const a = P.audio;
    P.audio = null;
    if (a) { try { a.pause(); } catch (e) {} a.removeAttribute("src"); try { a.load(); } catch (e) {} }
    for (const v of playVids()) { try { v.pause(); } catch (e) {} v.removeAttribute("src"); try { v.load(); } catch (e) {} }
    document.querySelectorAll("#track .b.now").forEach(el => el.classList.remove("now"));
    $("#pHead").hidden = true;
    S.pvKey = "";
    const tl = S.tl, ended = !tl || P.t >= tl.duration - 0.3;
    if (ended) P.t = 0;                                   // played to the end: the next Play starts over
    drawPlay();
    if (quiet) return;
    const x = !ended && tl.shots.length ? tl.shots[shotIndex(P.t)] : null;
    if (x) select(x.id, true); else drawStage();          // a pause lands on its shot: its details and the note box are right there
  }
  function togglePlay() {
    if (P.on) return stopPlay();
    const tl = S.tl;
    if (S.view !== "work" || !playable(tl)) return;
    const x = S.sel ? shotOf(S.sel) : null;               // from the shot that is picked - or from where the last play paused inside it
    startPlay(x && !(P.t >= x.start && P.t < x.start + x.dur) ? x.start : P.t);
  }
  function seekPlay(sec) {
    const tl = S.tl;
    sec = Math.min(Math.max(0, Number(sec) || 0), Math.max(0, tl.duration - 0.2));
    if (P.audio) { try { P.audio.currentTime = sec; } catch (e) {} }
    P.at0 = sec; P.t0 = performance.now(); P.t = sec; P.id = "";
  }

  // ------------------------------------------------------------------------------------------------ the timeline
  const scroller = () => $("#scroll");
  function fitPps() { const tl = S.tl; return tl && tl.duration ? Math.max(0.05, (scroller().clientWidth - 2) / tl.duration) : 1; }
  function startPps() {
    const tl = S.tl, saved = parseFloat(mem.get("yta_ed_pps") || "");
    const avg = tl.shots.length ? tl.duration / tl.shots.length : 5;
    const want = saved > 0 ? saved : 110 / Math.max(avg, 0.5);       // about 110 px a shot: wide enough for its thumbnail and words
    return Math.min(PPS_MAX, Math.max(fitPps(), want));
  }
  function setPps(v, keep) {                              // pixels a second; the moment in the middle of the view stays there
    const sc = scroller(), first = !S.pps, mid = first ? 0 : (sc.scrollLeft + sc.clientWidth / 2) / S.pps;
    S.pps = Math.min(PPS_MAX, Math.max(fitPps(), v));
    $("#track").style.setProperty("--pps", String(S.pps));
    if (keep) mem.set("yta_ed_pps", String(S.pps));
    sc.scrollLeft = first ? 0 : Math.max(0, mid * S.pps - sc.clientWidth / 2);   // (a video just opened starts at its first shot)
    const lo = Math.log(fitPps()), hi = Math.log(PPS_MAX);
    $("#zoom").value = String(hi > lo ? Math.round(100 * (Math.log(S.pps) - lo) / (hi - lo)) : 0);
    drawRuler(); watchThumbs();
  }

  const io = "IntersectionObserver" in window ? new IntersectionObserver(seen, { root: $("#scroll"), rootMargin: "0px 400px" }) : null;
  const queue = [];
  let loadingThumbs = 0;
  function seen(entries) {
    for (const en of entries) if (en.isIntersecting) { io.unobserve(en.target); queue.push(en.target); }
    pump();
  }
  function pump() {                                       // a few thumbnails at a time: the studio makes each one on first request
    while (loadingThumbs < THUMBS_AT_ONCE && queue.length) {
      const el = queue.shift(), img = el.querySelector("img");
      if (!el.isConnected || !img || el.dataset.loaded) continue;
      if (el.offsetWidth < 10) { el.dataset.wait = "1"; continue; }   // too narrow to show a picture at this zoom
      loadingThumbs++;
      const done = ok => { loadingThumbs--; el.dataset.loaded = ok ? "1" : "0"; pump(); };
      img.onload = () => done(true); img.onerror = () => done(false);
      img.src = el.dataset.thumb;
    }
  }
  function watchThumbs() {
    document.querySelectorAll("#lFoot .fb[data-wait]").forEach(el => { delete el.dataset.wait; if (io) io.observe(el); else queue.push(el); });
    if (!io) pump();
  }
  function watch(el) { if (!el.dataset.thumb) return; if (io) io.observe(el); else { queue.push(el); pump(); } }

  function place(el, x) { el.style.setProperty("--s", String(x.start)); el.style.setProperty("--d", String(x.dur)); el.dataset.id = String(x.id); return el; }
  function mkWords(x) {
    const el = place(document.createElement("div"), x);
    el.className = "b wc"; el.title = x.words;
    el.innerHTML = `<span dir="auto">${esc(x.words)}</span>`;
    return el;
  }
  function mkFoot(x, open, done) {
    const el = place(document.createElement("div"), x);
    el.className = `b fb k-${x.kind}${x.own ? " own" : ""}`;
    el.title = t("ed.fb.title", { n: x.id, time: clock(x.start), kind: t(`ed.kind.${x.kind}`) });
    if (x.v) el.dataset.thumb = link("thumb", x.id, x.v);
    el.innerHTML = (x.v ? `<img alt="" decoding="async">` : "") + `<span class="bdg">${th(`ed.kind.${x.kind}`)}</span><span class="sec">${esc(secs(x.dur))}</span>`
      + (open ? `<span class="nt">${open}</span>` : done ? `<span class="nt ok">✓</span>` : "");
    return el;
  }
  function mkGfx(x) {
    if (!x.graphics || !x.graphics.length) return null;
    const el = place(document.createElement("div"), x), g = x.graphics[0];
    el.className = "b gc";
    el.title = x.graphics.map(y => pretty(y.type) + (y.text ? ": " + y.text : "")).join("\n");
    el.innerHTML = `<b>${esc(pretty(g.type))}</b><span dir="auto">${esc(g.text)}</span>${x.graphics.length > 1 ? `<i>+${x.graphics.length - 1}</i>` : ""}`;
    return el;
  }
  function noteCounts(tl) {
    const open = {}, done = {};
    for (const n of tl.notes) if (n.shot != null && !n.gone) { const m = n.done ? done : open; m[n.shot] = (m[n.shot] || 0) + 1; }
    return [open, done];
  }
  function drawTimeline() {
    const tl = S.tl, track = $("#track");
    $("#tlEmpty").hidden = !!(tl && tl.shots.length);
    $("#notesBtn").disabled = !tl;
    if (!tl) { $("#tlInfo").textContent = ""; $("#notesN").hidden = true; return; }
    track.style.setProperty("--dur", String(tl.duration || 1));
    if (!S.pps) setPps(startPps(), false);
    const [open, done] = noteCounts(tl);
    const keyOf = x => [x.kind, x.v || "", x.words, JSON.stringify(x.graphics || 0), open[x.id] || 0, done[x.id] || 0].join("|");
    const layout = tl.shots.map(x => `${x.id}:${x.start}:${x.dur}`).join("|");
    if (layout !== S.layout) {                            // another plan (or the first look): every lane is drawn
      S.layout = layout; S.keys.clear(); S.els.clear();
      const fw = document.createDocumentFragment(), ff = document.createDocumentFragment(), fg = document.createDocumentFragment();
      for (const x of tl.shots) {
        const e = { w: mkWords(x), f: mkFoot(x, open[x.id], done[x.id]), g: mkGfx(x) };
        fw.appendChild(e.w); ff.appendChild(e.f); if (e.g) fg.appendChild(e.g);
        S.els.set(String(x.id), e); S.keys.set(String(x.id), keyOf(x));
      }
      $("#lWords").replaceChildren(fw); $("#lFoot").replaceChildren(ff); $("#lGfx").replaceChildren(fg);
      S.els.forEach(e => watch(e.f));
    } else {                                              // the same plan: only the shots that changed are drawn again
      for (const x of tl.shots) {
        const id = String(x.id), k = keyOf(x);
        if (S.keys.get(id) === k) continue;
        const e = S.els.get(id), was = e.f.classList.contains("k-none"), nu = { w: mkWords(x), f: mkFoot(x, open[x.id], done[x.id]), g: mkGfx(x) };
        e.w.replaceWith(nu.w); e.f.replaceWith(nu.f);
        if (e.g && nu.g) e.g.replaceWith(nu.g); else if (e.g) e.g.remove(); else if (nu.g) $("#lGfx").appendChild(nu.g);
        if (was && x.v) nu.f.classList.add("fresh");      // footage just arrived on this shot
        S.els.set(id, nu); S.keys.set(id, k); watch(nu.f);
      }
    }
    drawRuler(); drawVoice(); drawSound(); drawSel();
    $("#tlInfo").textContent = tl.shots.length ? t("ed.cap.count", { placed: tl.counts.placed, need: tl.counts.need }) : "";
    const waiting = tl.counts.notes_open;
    $("#notesN").hidden = !waiting; $("#notesN").textContent = waiting ? String(waiting) : "";
  }
  function drawRuler() {
    const tl = S.tl, el = $("#lRuler");
    if (!tl) return;
    const key = `${tl.duration}|${S.pps}`;
    if (el.dataset.key === key) return;
    el.dataset.key = key;
    const major = [1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 1800].find(v => v * S.pps >= 64) || 3600;
    let h = "";
    for (let sec = 0; sec <= tl.duration; sec += major) h += `<span style="--s:${sec}">${esc(clock(sec))}</span>`;
    el.innerHTML = h;
  }
  function drawVoice() {
    const tl = S.tl, lane = $("#lVoice"), key = tl.voice ? tl.voice.v : "none";
    if (lane.dataset.key === key) return;
    lane.dataset.key = key;
    if (!tl.voice) { lane.innerHTML = `<span class="lmsg">${th("ed.voice.none")}</span>`; return; }
    lane.innerHTML = `<span class="lmsg">${th("ed.voice.loading")}</span>`;
    const src = link("wave", null, tl.voice.v), img = new Image();
    img.onload = () => {
      if (lane.dataset.key !== key) return;
      lane.innerHTML = `<div class="wv"></div>`;
      lane.firstChild.style.setProperty("--wave", `url("${src}")`);
    };
    img.onerror = () => { if (lane.dataset.key === key) lane.innerHTML = `<span class="lmsg">${th("ed.voice.failed")}</span>`; };
    img.src = src;
  }
  function drawSound() {
    const tl = S.tl, lane = $("#lSound"), so = tl.sound;
    const key = so ? `${so.cues.length}|${so.cues.length ? so.cues[so.cues.length - 1].t : 0}|${so.music}|${so.from}|${so.to}` : "none";
    if (lane.dataset.key === key) return;
    lane.dataset.key = key;
    if (!so) { lane.innerHTML = `<span class="lmsg">${th("ed.sound.none")}</span>`; return; }
    const a = Number(so.from) || 0, b = Number(so.to) || tl.duration;
    lane.innerHTML = (so.music ? `<span class="lmsg music">${th("ed.sound.music", { name: so.music })}</span><div class="mbar" style="--s:${a};--d:${Math.max(b - a, 0)}"></div>`
      : `<span class="lmsg">${esc(tn("ed.sound.cues", so.cues.length))}</span>`)
      + so.cues.map(c => `<i class="cue" style="--s:${Number(c.t) || 0}" title="${esc(clock(c.t) + (c.k ? " · " + c.k : ""))}"></i>`).join("");
  }
  function drawSel() {
    document.querySelectorAll("#track .b.sel").forEach(el => el.classList.remove("sel"));
    const col = $("#selCol"), x = S.sel ? shotOf(S.sel) : null, e = x ? S.els.get(String(x.id)) : null;
    col.hidden = !x;
    if (!x || !e) return;
    place(col, x);
    e.w.classList.add("sel"); e.f.classList.add("sel"); if (e.g) e.g.classList.add("sel");
  }
  function select(id, reveal) {
    const x = id === "" ? null : shotOf(id);
    S.sel = x ? String(x.id) : "";
    $("#noteText").value = "";
    drawStage(); drawSide(); drawSel();
    if (x && reveal) {
      const sc = scroller(), a = x.start * S.pps, b = (x.start + x.dur) * S.pps;
      if (a < sc.scrollLeft || b > sc.scrollLeft + sc.clientWidth) sc.scrollLeft = Math.max(0, (a + b) / 2 - sc.clientWidth / 2);
    }
  }
  function move(by) {                                     // the arrow keys: the shot before / after
    const tl = S.tl;
    if (!tl || !tl.shots.length) return;
    const i = tl.shots.findIndex(x => String(x.id) === S.sel);
    const j = i < 0 ? (by > 0 ? 0 : tl.shots.length - 1) : Math.min(tl.shots.length - 1, Math.max(0, i + by));
    select(tl.shots[j].id, true);
  }

  // ------------------------------------------------------------------------------------------------ the side panel + notes
  function noteHtml(n, where) {
    const tags = (n.chips || []).filter(c => CHIPS.includes(c)).map(c => t(`ed.chip.${c}`)).join(" · ");
    return `<div class="note${n.done ? " done" : ""}"${where && n.shot != null && !n.gone ? ` data-shot="${esc(n.shot)}"` : ""}>`
      + `<span class="who">${where ? esc(noteWhere(n)) + " · " : ""}${esc(I18N.ago(n.at))}${n.done ? " · " + th("ed.note.done") : ""}</span>`
      + (tags ? `<span class="tags">${esc(tags)}</span>${n.text ? " - " : ""}` : "") + `<span dir="auto">${esc(n.text || "")}</span>`
      + (n.done && n.reply ? `<span class="re" dir="auto">${th("ed.note.reply", { reply: n.reply })}</span>` : "")
      + `<button type="button" class="del" data-del="${esc(n.id)}" title="${esc(t("ed.note.remove"))}" aria-label="${esc(t("ed.note.remove"))}">&times;</button></div>`;
  }
  function drawSide() {
    const tl = S.tl, x = tl && S.sel ? shotOf(S.sel) : null;
    $("#sideProg").hidden = !!x; $("#sideShot").hidden = !x;
    if (!tl) { $("#progPct").textContent = ""; $("#progLeft").textContent = ""; $("#progList").innerHTML = ""; $("#progWhy").textContent = ""; return; }
    if (!x) {
      const p = tl.progress;
      $("#progPct").textContent = pct(p.pct);
      $("#progLeft").textContent = p.left ? t("ed.prog.left", { time: span(p.left) }) : "";
      $("#progList").innerHTML = p.steps.map(r => `<li class="${r.pct >= 100 ? "done" : r.now ? "now" : ""}"><i></i><span>${th(`ed.pstep.${r.key}`)}</span>`
        + `<b>${r.pct >= 100 ? "✓" : r.pct ? esc(pct(r.pct)) : ""}</b>${r.now && r.detail ? `<em dir="ltr">${esc(r.detail)}</em>` : ""}</li>`).join("");
      $("#progWhy").textContent = tl.phase === "ready" ? t("ed.prog.ready") : tl.phase === "waiting" || tl.phase === "editing" ? whyNot(tl) : "";
      return;
    }
    $("#ssTitle").textContent = t("ed.shot.n", { n: x.id });
    const src = x.source;
    let h = `<div class="kv"><span>${th("ed.lane.words")}</span><p dir="auto">${esc(x.words) || "–"}</p></div>`;
    if (x.want) h += `<div class="kv"><span>${th("ed.shot.want")}</span><p dir="auto">${esc(x.want)}</p></div>`;
    h += `<div class="kv"><span>${th("ed.lane.footage")}</span>`;
    if (x.kind === "none") h += `<p>${th("ed.src.none")}</p>`;
    else if (x.kind === "graphic") h += `<p>${th("ed.src.graphic")}</p>`;
    else if (x.own) h += `<p dir="auto">${th("ed.own.on", { name: ownName(x) })}</p>`;
    else if (!src) h += `<p>${th("ed.src.unknown")}</p>`;
    else h += `<p dir="auto">${esc(src.title || "–")}</p>`
      + (src.channel ? `<p dir="auto">${th("ed.src.by", { name: src.channel })}</p>` : "")
      + `<p>${src.licence ? th("ed.src.licence", { licence: src.licence }) : th("ed.src.no_licence")}</p>`
      + (src.url ? `<p><a href="${esc(src.url)}" target="_blank" rel="noopener noreferrer">${th("ed.src.open")}</a></p>` : "");
    h += `</div>`;
    if (x.graphics && x.graphics.length) h += `<div class="kv"><span>${th("ed.lane.graphics")}</span>`
      + x.graphics.map(g => `<p dir="auto"><b>${esc(pretty(g.type))}</b>${g.text ? " - " + esc(g.text) : ""}</p>`).join("") + `<p class="muted">${th("ed.shot.graphics_sub")}</p></div>`;
    $("#ssInfo").innerHTML = h;
    drawOwn();
    const mine = tl.notes.filter(n => !n.gone && String(n.shot) === String(x.id));
    $("#ssNotes").innerHTML = mine.sort((a, b) => Number(!!a.done) - Number(!!b.done)).map(n => noteHtml(n, false)).join("");
  }
  // ---- the member's OWN picture / clip on the picked shot (studio/ownshot.py): it fills a shot the search left empty, or
  //      replaces what is on it. One file, read by its bytes on the server; the page only sends it.
  const ownName = x => String((x.source && x.source.title) || "").replace(/^your own file:\s*/, "") || "–";
  function drawOwn() {
    const tl = S.tl, x = tl && S.sel ? shotOf(S.sel) : null, box = $("#ownBox");
    const can = !!x && x.kind !== "graphic" && !tl.auto && !tl.elsewhere && tl.phase !== "done" && tl.phase !== "rendering";
    box.hidden = !can;
    if (!can) return;
    if (S.ownFor !== x.id) { S.ownFor = x.id; S.ownMsg = ""; }   // (what was said about another shot's file is not about this one)
    $("#ownOn").hidden = !x.own;
    $("#ownDrop").classList.toggle("busy", !!S.ownBusy);
    $("#ownMsg").textContent = S.ownBusy ? t("ed.own.saving") : (S.ownMsg || "");
  }
  function ownErr(res, d) {
    const c = d && d.error, w = (d && d.why) || {};
    if (!res) return t("ed.err.offline");
    if (res.status === 423 && typeof c === "string" && c) return c;
    if (c === "own_type") return t("ed.own.err.type");
    if (c === "own_big") return t("ed.own.err.big");
    if (c === "own_short") return t("ed.own.err.short", { have: secs(w.have || 0), need: secs(w.need || 0) });
    if (c === "own_graphic") return t("ed.own.err.graphic");
    if (c === "own_busy") return t("ed.own.err.busy");
    if (c === "own_read") return t("ed.own.err.read");
    return errText(c);
  }
  async function ownSend(f) {
    const tl = S.tl, x = tl && S.sel ? shotOf(S.sel) : null;
    if (!f || !x || S.ownBusy) return;
    if (f.size > (/^image\//.test(f.type || "") ? 25 : 600) * 1048576) { S.ownMsg = t("ed.own.err.big"); return drawOwn(); }
    const fd = new FormData();
    fd.append("file", f); fd.append("start", $("#ownStart").value || "0");
    S.ownBusy = true; S.ownMsg = ""; drawOwn();
    let res = null, data = {};
    try { res = await fetch(link("shot", x.id) + "/own", { method: "POST", headers: { "X-Studio": "1" }, body: fd }); data = await res.json(); } catch (e) { data = {}; }
    S.ownBusy = false; $("#ownFile").value = "";
    if (res && res.ok) { S.ownMsg = ""; S.sig = ""; await load(true); flashSaved(); }
    else S.ownMsg = ownErr(res, data);
    drawOwn();
  }
  async function ownOut() {
    const tl = S.tl, x = tl && S.sel ? shotOf(S.sel) : null;
    if (!x || S.ownBusy) return;
    S.ownBusy = true; drawOwn();
    const r = await api(link("shot", x.id) + "/own/clear", {});
    S.ownBusy = false; S.ownMsg = r.ok ? "" : ownErr(r.status ? r : null, r.data); S.sig = "";
    await load(true);
    drawOwn();
  }
  function drawDrawer() {
    const d = $("#drawer"), tl = S.tl;
    if (d.hidden) return;
    if (!tl) { $("#drawerList").innerHTML = ""; $("#drawerTell").hidden = true; return; }
    const rows = tl.notes.slice().sort((a, b) => Number(!!a.done) - Number(!!b.done) || (b.at || 0) - (a.at || 0));
    $("#drawerList").innerHTML = rows.length ? rows.map(n => noteHtml(n, true)).join("") : `<p class="muted">${th("ed.notes.none")}</p>`;
    const tell = $("#drawerTell"), open = tl.counts.notes_open;
    tell.hidden = !open;
    if (open) tell.innerHTML = `<span>${th("ed.notes.tell")}</span><div class="cmd"><code>${esc(tl.say.notes)}</code><button type="button" class="ghost sm" data-copy="${esc(tl.say.notes)}">${th("common.copy")}</button></div>`;
  }
  function openDrawer() { $("#drawer").hidden = false; $("#notesBtn").setAttribute("aria-expanded", "true"); drawDrawer(); }
  function closeDrawer() { $("#drawer").hidden = true; $("#notesBtn").setAttribute("aria-expanded", "false"); }

  function flashSaved() { S.saved = Date.now(); drawBar(); setTimeout(drawBar, 2600); }
  async function addNote(shot, text, chips, field) {
    if (S.busy || !S.tl) return;
    text = String(text || "").trim();
    if (!text && !(chips && chips.length)) { if (field) field.focus(); return; }
    S.busy = true;
    const r = await api(`/api/editor/${encodeURIComponent(S.slug)}/note`, { shot: shot === "" ? null : shot, text, chips: chips || [] });
    S.busy = false;
    if (!r.ok) { say(r.status === 0 ? t("ed.err.offline") : errText(r.data.error)); return; }
    if (field) field.value = "";
    S.sig = ""; flashSaved();
    await load(true);
    if (r.data.took_back) say(t("ed.note.took_back"));
  }
  async function delNote(id) {
    if (S.busy) return;
    S.busy = true;
    const r = await api(`/api/editor/${encodeURIComponent(S.slug)}/note/delete`, { id });
    S.busy = false;
    if (!r.ok && r.status !== 404) { say(r.status === 0 ? t("ed.err.offline") : errText(r.data.error)); return; }
    S.sig = ""; flashSaved();
    load(true);
  }
  async function approve(on) {
    if (S.busy || !S.tl) return;
    S.busy = true; drawBar();
    const r = await api(`/api/editor/${encodeURIComponent(S.slug)}/approve`, { on });
    S.busy = false; S.sig = "";
    await load(true);                                     // (what the studio says now: the reason below is the current one)
    if (r.ok) flashSaved();
    else say(r.status === 0 ? t("ed.err.offline") : (on && S.tl && whyNot(S.tl)) || errText(r.data.error));
    drawBar();
  }
  async function renderNow() {                            // the Render button: the member's approval + the render on this PC, by itself
    const tl = S.tl;
    if (S.busy || !canRender(tl)) return;
    const snd = tl.render_sound === "designed" ? t("ed.render.sound_designed") : tl.render_sound === "off" ? t("ed.render.sound_off") : t("ed.render.sound_auto");   // which sound this press gives
    if (!await ask(t("ed.render.ask") + "\n\n" + snd, { ok: t("ed.render.yes"), cancel: t("common.cancel") })) return;
    stopPlay(true);
    S.busy = true; drawBar();
    const r = await api(`/api/editor/${encodeURIComponent(S.slug)}/render`, {});
    S.busy = false; S.sig = "";
    await load(true);                                     // (what the studio says now: rendering, or why not)
    if (r.ok) flashSaved();
    else say(r.status === 0 ? t("ed.err.offline") : r.status === 423 && typeof r.data.error === "string" && r.data.error ? r.data.error : (r.data.error === "not_ready" && S.tl && whyNot(S.tl)) || errText(r.data.error));
    drawBar();
  }
  function copy(text, btn) { return copyText(text, { btn, title: t("idx.common.copy_for_claude") }); }

  // ------------------------------------------------------------------------------------------------ CapCut / Premiere Pro
  // 2026-12-01, a member's wish the owner liked: "import this timeline into CapCut if we love it, and render it in CapCut". A box of
  // its OWN under the preview (#fxBox - never part of the preview's keyed redraw), on HOME's own routes (none of the window's):
  //   a timeline that is ready or approved, not rendered: HOME's Fast export (app/fastexport_api.py -> studio/fastexport.py). GET
  //     /api/fastexport?slug= = can it run here (its why-not lines: HOME hides them, the window shows them - and under them that Claude
  //     does those steps in the chat, with the timeline's own "make my video" sentence and Copy), how long it takes on this
  //     PC (HOME's verdict: faster under 0.85x, slower over 1.15x) and the export's own state; "Open this timeline in CapCut / in
  //     Premiere Pro" = POST {slug, editor}: an export of minutes in its own process (only the graphics render, the sound is mastered),
  //     looked at every 2 s while it builds - then the CapCut project's name or the Premiere zip, and Open the folder.
  //   a finished video (exactly <slug>/out/<file>.mp4): HOME's finished-video exports, /api/capcut and /api/premiere {video}.
  // HOME's own texts (idx.fx / idx.cc / idx.pp). The server's reasons and errors are its own words (English, as on HOME); a refusal
  // (the 48-hour update rule's 423 says its own translated words) stays on screen - the server keeps none - until something changed.
  const FX_MS = 2000, FX_STALE = 20000;
  const F = { key: "", kind: "", slug: "", v: "", n: 0, st: null, at: 0, err: null, busy: false, wait: false, go: "", html: "",
              fin: { capcut: {}, premiere: {} } };
  const fxMin = x => Math.max(1, Math.round(x || 0));
  const fxPct = x => Math.max(0, Math.min(100, Math.round(Number(x) || 0)));
  const iso = s => "\u2068" + s + "\u2069";               // a server word inside a translated sentence keeps its own direction
  const stepWord = s => (s ? iso(String(s)[0].toUpperCase() + String(s).slice(1)) : "");   // the server's step (English), as HOME shows it
  function finVideo(tl) {                                 // the finished video HOME's exports take: exactly <slug>/out/<file>.mp4 | ""
    const v = tl && tl.video && typeof tl.video.post === "string" ? tl.video.post : "", p = v.split("/"), name = p[2] || "";
    return p.length === 3 && p[0] === tl.slug && p[1] === "out" && name.length > 4 && name.toLowerCase().endsWith(".mp4") && name[0] !== "."
      && !name.includes("\\") ? v : "";
  }
  function fxKind(tl) {                                   // the box this video gets now: "fast" | "done" | "" (none)
    if (!tl || S.gone || S.view !== "work" || tl.stopped || tl.elsewhere) return "";
    if (tl.phase === "done") return finVideo(tl) ? "done" : "";
    return !tl.auto && (tl.phase === "ready" || tl.phase === "approved") ? "fast" : "";
  }
  function drawFx() {
    const tl = S.tl, kind = fxKind(tl), v = kind === "done" ? finVideo(tl) : "", key = kind ? `${kind}|${tl.slug}|${v}` : "";
    if (key !== F.key) {                                  // another video or another step: what the box said belongs to the old one
      Object.assign(F, { key, kind, slug: kind ? tl.slug : "", v, n: F.n + 1, st: null, at: 0, err: null, busy: false, wait: false, go: "",
                         fin: { capcut: {}, premiere: {} } });          // (n: an answer still on its way for the old one is dropped)
      if (kind === "fast") fxLook();
      else if (kind === "done") { finLook("capcut"); finLook("premiere"); }
    }
    const box = $("#fxBox"), h = kind === "fast" ? fxHtml() : kind === "done" ? finHtml() : "";
    box.hidden = !h;
    if (h !== F.html) { F.html = h; box.innerHTML = h; }  // (the same box is never drawn again: a button under the mouse stays)
  }
  const fxBase = st => (st ? [st.state, st.editor || "", st.built || "", st.ready ? 1 : 0, (st.why || []).join("|")].join("~") : "");
  async function fxLook() {                               // GET /api/fastexport: can it run, its estimate on this PC, the export's state
    if (F.kind !== "fast" || F.busy) return;
    const n = F.n;
    F.busy = true;
    const r = await api("/api/fastexport?slug=" + encodeURIComponent(F.slug));
    if (n !== F.n) return;                                // (another video meanwhile: its own look runs)
    F.busy = false;
    if (r.ok && typeof r.data.state === "string") {
      if (F.err && (!F.err.keep || fxBase(r.data) !== F.err.base)) F.err = null;   // a refusal stays until something changed
      F.st = r.data; F.at = Date.now();
    }
    drawFx();
    fxNext();
  }
  function fxNext() {                                     // while it builds: the next look in 2 s (one at a time)
    if (F.kind !== "fast" || F.wait || !F.st || F.st.state !== "building") return;
    const n = F.n;
    F.wait = true;
    setTimeout(() => { if (n !== F.n) return; F.wait = false; fxLook(); }, FX_MS);
  }
  function fxTick() {                                     // the window's own look every few seconds: the box looks again after 20 s
    if (F.kind === "fast" && !F.wait && !F.go && (!F.st || (F.st.state !== "building" && Date.now() - F.at > FX_STALE))) fxLook();
  }
  async function fxGo(editor) {                           // "Open this timeline in CapCut / in Premiere Pro": HOME's Fast export starts
    if (F.kind !== "fast" || F.go || (F.st && F.st.state === "building")) return;
    editor = editor === "capcut" ? "capcut" : "premiere";
    const n = F.n, base = fxBase(F.st);
    F.go = editor; F.err = null;
    drawFx();
    const r = await api("/api/fastexport", { slug: F.slug, editor });
    if (n !== F.n) return;
    F.go = "";
    const d = r.data;
    if (r.ok && typeof d.state === "string" && d.state !== "error") { F.st = Object.assign({}, F.st, d); F.at = Date.now(); }
    else F.err = { base, keep: r.status !== 0,           // (not ready, the update rule, a request that is gone: the server keeps none of it)
                   text: r.status === 0 ? t("idx.fx.no_answer") : (typeof d.error === "string" && d.error) || t("idx.fx.error_generic") };
    drawFx();
    fxNext();
  }
  async function fxShow() {                               // Open the folder: the Premiere export, or the CapCut project's kit, on this PC
    const r = await api("/api/fastexport/show", { slug: F.slug });
    if (!r.ok || !r.data.ok) say(r.status === 0 ? t("idx.common.no_answer") : (typeof r.data.error === "string" && r.data.error) || t("idx.fx.cant_open"));
  }
  function fxHtml() {
    const st = F.go ? Object.assign({}, F.st, { state: "building", pct: 0, detail: "", editor: F.go }) : F.st || (F.err ? { state: "none", ready: true } : null);
    if (!st) return "";
    const cap = st.editor === "capcut", pct = fxPct(st.pct);
    if (st.state === "building") return `<b class="fxt">${cap ? th("idx.fx.title_capcut") : th("idx.fx.title")}</b>`
      + `<div class="fxbar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}"><i style="width:${pct}%"></i></div>`
      + `<p>${cap ? th("ed.fx.building_capcut", { what: stepWord(st.detail) || t("idx.fx.starting"), pct })
        : th("idx.fx.building", { what: stepWord(st.detail) || t("idx.fx.starting"), pct })}</p>`;
    const goCC = `<button type="button" class="ghost sm" data-fx="capcut" title="${esc(t("idx.fx.capcut_button_title"))}">${th("ed.fx.capcut")}</button>`;
    const goPP = `<button type="button" class="ghost sm" data-fx="premiere" title="${esc(t("idx.fx.button_title"))}">${th("ed.fx.premiere")}</button>`;
    const needs = `<p>${th("idx.fx.capcut_note")}</p><p>${th("ed.fx.locked")}</p>`;   // CapCut's conditions: closed, a project of their own, not encrypted
    const warn = F.err ? `<p class="fxe" dir="auto">${esc(F.err.text)}</p>` : "";
    const more = (st.stale ? `<p class="fxp">${th("idx.fx.stale")} <button type="button" class="lnk" data-fx="${cap ? "capcut" : "premiere"}">${th("idx.fx.again")}</button></p>` : "")
      + (Array.isArray(st.plain) ? st.plain : []).map(x => `<p class="fxp" dir="auto">${esc(x)}</p>`).join("");
    if (st.state === "ready" && cap) return `<b class="fxt">${th("idx.fx.done_title_capcut")}</b>${warn}<p>${th("idx.fx.capcut_how_html", { name: iso(st.name || "") })}</p>`
      + `<div class="fxa"><button type="button" class="ghost sm" data-fx="show">${th("idx.fx.open_folder")}</button>${goPP}</div>${more}`;
    if (st.state === "ready") return `<b class="fxt">${th("idx.fx.done_title")}</b>${warn}<div class="fxa">`
      + `<a class="ghost sm" href="/api/fastexport/zip?slug=${encodeURIComponent(F.slug)}" download>${st.mb ? th("idx.fx.download_mb", { mb: st.mb }) : th("idx.fx.download")}</a>`
      + `<button type="button" class="ghost sm" data-fx="show">${th("idx.fx.open_folder")}</button>${goCC}</div><p>${th("idx.fx.how_html")}</p>${more}${needs}`;
    // not possible yet: the server's own lines (console words, English, as they are), then who does them - Claude, in the chat - with
    // the cards' own sentence and Copy (2026-12-01 review: "use --auto-sound" was the only next step shown, and the page never passes it)
    const sentence = S.tl && S.tl.slug === F.slug && S.tl.say && typeof S.tl.say.make === "string" ? S.tl.say.make : "";
    const why = `<p>${th("ed.fx.why")}</p><ul>${(Array.isArray(st.why) && st.why.length ? st.why : [t("idx.fx.error_generic")]).map(w => `<li dir="auto">${esc(w)}</li>`).join("")}</ul>`
      + (sentence ? `<p>${th("ed.fx.claude")}</p><div class="cmd"><code>${esc(sentence)}</code><button type="button" class="ghost sm" data-copy="${esc(sentence)}">${th("common.copy")}</button></div>` : "");
    if (st.state === "error") return `<b class="fxt">${cap ? th("idx.fx.title_capcut") : th("idx.fx.title")}</b>${warn}`
      + `<p class="fxe" dir="auto">${esc(st.error || t("idx.fx.error_generic"))}</p>` + (st.ready ? `<div class="fxa">${goCC}${goPP}</div>${needs}` : why);
    if (!st.ready) return `<b class="fxt">${th("ed.fx.title")}</b>${warn}${why}`;
    const e = st.estimate || {}, ep = { fast: fxMin(e.fast_min), normal: fxMin(e.normal_min) };
    const est = !e.fast_min ? "" : e.fast_min < 0.85 * e.normal_min ? th("idx.fx.estimate_html", ep)
      : e.fast_min > 1.15 * e.normal_min ? th("idx.fx.estimate_slower_html", ep) : th("idx.fx.estimate_same_html", ep);
    return `<b class="fxt">${th("ed.fx.title")}</b>${warn}<p>${th("ed.fx.sub")}</p><div class="fxa">${goCC}${goPP}</div>${est ? `<p>${est}</p>` : ""}${needs}`;
  }
  // ---- a finished video: HOME's finished-video exports (a CapCut project made from it / the Premiere Pro zip), each with its own state
  async function finLook(ed) {                            // GET /api/capcut | /api/premiere ?video=: made already? how far is it?
    const x = F.fin[ed];
    if (F.kind !== "done" || !x || x.busy) return;
    const n = F.n;
    x.busy = true;
    const r = await api(`/api/${ed}?video=` + encodeURIComponent(F.v));
    if (n !== F.n) return;
    x.busy = false;
    let st = r.ok && typeof r.data.state === "string" ? r.data : null;
    if (st && st.state === "none" && x.st && x.st.state === "building")     // (it was being made and is gone: the studio restarted)
      st = { state: "error", error: ed === "capcut" ? t("idx.cc.stopped") : t("idx.pp.stopped") };
    if (st) x.st = st;
    drawFx();
    finNext(ed);
  }
  function finNext(ed) {
    const x = F.fin[ed];
    if (F.kind !== "done" || !x || x.wait || !x.st || x.st.state !== "building") return;
    const n = F.n;
    x.wait = true;
    setTimeout(() => { if (n !== F.n) return; x.wait = false; finLook(ed); }, FX_MS);
  }
  async function finGo(ed, again) {                       // Open in CapCut / Download for Premiere Pro: POST /api/capcut | /api/premiere
    const x = F.fin[ed], cc = ed === "capcut";
    if (F.kind !== "done" || !x || x.go || (x.st && x.st.state === "building")) return;
    const n = F.n;
    x.go = true; x.st = { state: "building", pct: 0, detail: "" };
    drawFx();
    const r = await api(`/api/${ed}`, cc ? { video: F.v, again: !!again } : { video: F.v });
    if (n !== F.n) return;
    x.go = false;
    const d = r.data;
    x.st = r.ok && typeof d.state === "string" ? d : { state: "error", error: r.status === 0 ? (cc ? t("idx.cc.no_answer") : t("idx.pp.no_answer"))
      : (typeof d.error === "string" && d.error) || (cc ? t("idx.cc.error_generic") : t("idx.pp.error_generic")) };
    drawFx();
    finNext(ed);
  }
  async function finShow(ed) {                            // Open the folder: the CapCut project's kit / the Premiere export, on this PC
    const r = await api(`/api/${ed}/show`, { video: F.v });
    if (!r.ok || !r.data.ok) say(r.status === 0 ? t("idx.common.no_answer") : (typeof r.data.error === "string" && r.data.error)
      || (ed === "capcut" ? t("idx.cc.cant_open") : t("idx.pp.cant_open")));
  }
  function finHtml() {
    const cc = F.fin.capcut.st || { state: "none" }, pp = F.fin.premiere.st || { state: "none" };
    const plain = x => (Array.isArray(x.plain) ? x.plain : []).map(s => `<p class="fxp" dir="auto">${esc(s)}</p>`).join("");
    const a = (cc.state === "building" ? `<button type="button" class="ghost sm" data-fx="cc" disabled>${th("idx.cc.making", { pct: fxPct(cc.pct) })}</button>`
      : `<button type="button" class="ghost sm" data-fx="cc" title="${esc(t("idx.cc.button_title"))}">${th("idx.cc.button")}</button>`)
      + (pp.state === "ready" ? `<a class="ghost sm" href="/api/premiere/zip?video=${encodeURIComponent(F.v)}" download>${pp.mb ? th("idx.fx.download_mb", { mb: pp.mb }) : th("idx.fx.download")}</a>`
        : pp.state === "building" ? `<button type="button" class="ghost sm" data-fx="pp" disabled>${th("idx.pp.preparing", { pct: fxPct(pp.pct) })}</button>`
        : `<button type="button" class="ghost sm" data-fx="pp" title="${esc(t("idx.pp.button_title"))}">${th("idx.pp.button")}</button>`);
    let h = `<b class="fxt">${th("ed.fx.done_title")}</b><p>${th("ed.fx.done_sub")}</p><div class="fxa">${a}</div>`;
    if (cc.state === "building") h += `<p>${th("idx.cc.building", { what: stepWord(cc.detail) || t("idx.cc.starting") })}</p>`;
    else if (cc.state === "ready") h += `<p>${cc.existing ? th("idx.cc.ready_existing_html", { name: iso(cc.name || "") }) : th("idx.cc.ready_done_html", { name: iso(cc.name || "") })} `
      + `<button type="button" class="lnk" data-fx="cc_show">${th("idx.cc.open_folder")}</button> · <button type="button" class="lnk" data-fx="cc_again">${th("idx.cc.make_copy")}</button></p>${plain(cc)}`;
    else if (cc.state === "error") h += `<p class="fxe" dir="auto">${esc(cc.error || t("idx.cc.error_generic"))}</p>`;
    if (pp.state === "building") h += `<p>${th("idx.fx.building", { what: stepWord(pp.detail) || t("idx.pp.starting"), pct: fxPct(pp.pct) })}</p>`;
    else if (pp.state === "ready") h += `<p>${th("idx.pp.unzip_html")} <button type="button" class="lnk" data-fx="pp_show">${th("idx.pp.open_folder")}</button></p>${plain(pp)}`;
    else if (pp.state === "error") h += `<p class="fxe" dir="auto">${esc(pp.error || t("idx.pp.error_generic"))}</p>`;
    return h;
  }

  // ------------------------------------------------------------------------------------------------ wiring
  $("#pickB").addEventListener("click", e => { e.stopPropagation(); togglePicker(); });
  $("#pickList").addEventListener("click", e => {
    const row = e.target.closest("[data-slug]");
    if (!row) return;
    togglePicker(false);
    if (row.dataset.slug) openProject(row.dataset.slug); else showNew();
  });
  document.addEventListener("click", e => { if (!$("#pickList").hidden && !e.target.closest(".pick")) togglePicker(false); });
  $("#go").addEventListener("click", () => {
    if (S.view === "new") return wayNow() === "clone" ? (formState().ok ? copy(cloneSay(), $("#go")) : undefined) : send();
    const tl = S.tl;
    if (!tl) return;
    if (canRender(tl)) renderNow();
  });
  $("#mAudio").addEventListener("click", () => setMode("audio"));
  $("#mScript").addEventListener("click", () => setMode("script"));
  const drop = $("#drop"), fileIn = $("#file");
  drop.addEventListener("click", () => fileIn.click());
  drop.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileIn.click(); } });
  fileIn.addEventListener("change", () => pickFile(fileIn.files[0]));
  for (const ev of ["dragenter", "dragover"]) drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add("hover"); });
  for (const ev of ["dragleave", "drop"]) drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove("hover"); });
  drop.addEventListener("drop", e => pickFile(e.dataTransfer && e.dataTransfer.files[0]));
  // a file dropped next to the drop zone must never replace the window with that file
  window.addEventListener("dragover", e => e.preventDefault());
  window.addEventListener("drop", e => { if (!(e.target.closest && e.target.closest("textarea,input"))) e.preventDefault(); });
  $("#nScript").addEventListener("input", drawForm);
  $("#nTitle").addEventListener("input", drawForm);
  $("#nRules").addEventListener("input", rulesSave);
  $("#ways").addEventListener("click", e => { const b = e.target.closest(".way"); if (b && b.dataset.way) setWay(b.dataset.way); });
  $("#cLink").addEventListener("input", drawForm);
  $("#cSay").addEventListener("click", e => { const cp = e.target.closest("[data-copy]"); if (cp) copy(cp.dataset.copy, cp); });
  // ---- Settings: the language, the member's lasting footage choices, and the studio's other settings one click away
  const setShow = on => { $("#setDr").hidden = !on; $("#setB").setAttribute("aria-expanded", String(on)); };
  $("#setB").addEventListener("click", () => {
    const sel = $("#setLang");
    if (!sel.dataset.filled) { sel.innerHTML = (I18N.langs || []).map(l => `<option value="${esc(l.code)}"${l.code === I18N.lang ? " selected" : ""}>${esc(l.name || l.code)}</option>`).join(""); sel.dataset.filled = "1"; }   // (each language in its own name)
    if ($("#setDr").hidden) { scLoad(); autoLoad(); }
    setShow($("#setDr").hidden);
  });
  // (the Editor's desktop icon - app/shortcut.py: a double click starts the studio and opens this window)
  const scDraw = (st, err) => {
    const can = !!(st && st.can);
    $("#setSc").hidden = !can;
    if (!can) return;
    S.scOn = !!st.on;
    $("#scSay").textContent = S.scOn ? t("ed.set.sc_on") : t("ed.set.sc_off");
    $("#scB").textContent = S.scOn ? t("ed.set.sc_remove") : t("ed.set.sc_add");
    $("#scErr").hidden = !err;
    $("#scErr").textContent = err ? t("ed.set.sc_err") : "";
  };
  const scLoad = async () => { const r = await api("/api/editor/shortcut"); if (r.ok) scDraw(r.data, false); };
  $("#scB").addEventListener("click", async () => {
    const btn = $("#scB");
    if (btn.disabled) return;
    btn.disabled = true;
    const r = await api("/api/editor/shortcut", { on: !S.scOn });
    btn.disabled = false;
    scDraw({ can: true, on: r.ok ? !!r.data.on : S.scOn }, !r.ok);
  });
  // (this window and the Niche window open by themselves when a new Claude session starts - app/autostart.py: the member's setting,
  // ON by default; the same one as python -m app.autostart on / off)
  const autoDraw = (st, err) => {
    const can = !!(st && st.can);
    $("#setAuto").hidden = !can;
    if (!can) return;
    $("#autoCk").checked = !!st.on;
    $("#autoErr").hidden = !err;
    $("#autoErr").textContent = err ? t("ed.set.auto_err") : "";
  };
  const autoLoad = async () => { const r = await api("/api/editor/autostart"); if (r.ok) autoDraw(r.data, false); };
  $("#autoCk").addEventListener("change", async () => {
    const ck = $("#autoCk"), want = !!ck.checked;
    if (ck.disabled) return;
    ck.disabled = true;
    const r = await api("/api/editor/autostart", { on: want });
    ck.disabled = false;
    autoDraw({ can: true, on: r.ok ? !!r.data.on : !want }, !r.ok);
  });
  $("#setX").addEventListener("click", () => setShow(false));
  $("#setLang").addEventListener("change", () => { if ($("#setLang").value !== I18N.lang) I18N.set($("#setLang").value); });
  const ownDrop = $("#ownDrop"), ownFile = $("#ownFile");
  ownDrop.addEventListener("click", () => ownFile.click());
  ownDrop.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); ownFile.click(); } });
  ownFile.addEventListener("change", () => ownSend(ownFile.files && ownFile.files[0]));
  for (const ev of ["dragenter", "dragover"]) ownDrop.addEventListener(ev, e => { e.preventDefault(); ownDrop.classList.add("hover"); });
  for (const ev of ["dragleave", "drop"]) ownDrop.addEventListener(ev, e => { e.preventDefault(); ownDrop.classList.remove("hover"); });
  ownDrop.addEventListener("drop", e => ownSend(e.dataTransfer && e.dataTransfer.files[0]));
  $("#ownOut").addEventListener("click", ownOut);
  rulesLoad();
  $("#nVoice").addEventListener("change", () => { if (hearA) { try { hearA.pause(); } catch (e) {} hearEnd(null, ""); } else $("#nHearMsg").textContent = ""; drawForm(); });
  $("#nHear").addEventListener("click", hearVoice);
  $("#styles").addEventListener("click", e => {
    const c = e.target.closest(".sc");
    if (!c) return;
    S.style = c.dataset.style;
    document.querySelectorAll("#styles .sc").forEach(x => { const on = x === c; x.classList.toggle("on", on); x.setAttribute("aria-pressed", String(on)); });
    styleChoices();
    drawForm();
  });
  $("#styles").addEventListener("mouseover", e => { const c = e.target.closest(".sc"); if (c && !c.contains(e.relatedTarget)) stylePreview(c, true); });
  $("#styles").addEventListener("mouseout", e => { const c = e.target.closest(".sc"); if (c && !c.contains(e.relatedTarget)) stylePreview(c, false); });

  $("#track").addEventListener("click", e => {
    if (P.on && S.tl) return seekPlay((e.clientX - $("#track").getBoundingClientRect().left) / S.pps);   // while the edit plays: play from there
    const blk = e.target.closest(".b[data-id]");
    if (blk) return select(blk.dataset.id, false);
    const tl = S.tl;
    if (!tl || !tl.shots.length) return;
    const sec = (e.clientX - $("#track").getBoundingClientRect().left) / S.pps;   // the voice / sound lanes: the shot at that moment
    const hit = tl.shots.find(x => sec >= x.start && sec < x.start + x.dur);
    if (hit) select(hit.id, false);
  });
  $("#track").addEventListener("keydown", e => {
    if (e.key === "ArrowRight") { e.preventDefault(); move(1); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); move(-1); }
  });
  $("#playB").addEventListener("click", togglePlay);
  document.addEventListener("keydown", e => {
    if (e.key === " " && S.view === "work" && !e.repeat && !document.querySelector(".askbg,#copybox,.mvd")
        && !(e.target && e.target.closest && e.target.closest("textarea,input,select,button,a,[contenteditable]"))) { e.preventDefault(); return togglePlay(); }
    if (e.key !== "Escape" || document.querySelector(".askbg,#copybox,.mvd")) return;
    if (!$("#pickList").hidden) return togglePicker(false);
    if (!$("#drawer").hidden) return closeDrawer();
    const typing = e.target && e.target.matches && e.target.matches("textarea,input") && e.target.value;
    if (S.sel && !typing) select("", false);              // (never while a note is being typed: Esc would throw it away)
  });
  $("#zoom").addEventListener("input", () => {
    const lo = Math.log(fitPps()), hi = Math.log(PPS_MAX);
    setPps(Math.exp(lo + (hi - lo) * Number($("#zoom").value) / 100), true);
  });
  $("#fit").addEventListener("click", () => setPps(fitPps(), true));
  window.addEventListener("resize", () => { if (S.tl && S.pps < fitPps()) setPps(fitPps(), false); });

  $("#ssClose").addEventListener("click", () => select("", false));
  $("#noteChips").innerHTML = CHIPS.map(c => `<button type="button" class="chip" data-chip="${c}">${th(`ed.chip.${c}`)}</button>`).join("");
  $("#noteChips").addEventListener("click", e => { const b = e.target.closest("[data-chip]"); if (b && S.sel) addNote(S.sel, $("#noteText").value, [b.dataset.chip], $("#noteText")); });
  $("#noteSave").addEventListener("click", () => { if (S.sel) addNote(S.sel, $("#noteText").value, [], $("#noteText")); });
  $("#noteText").addEventListener("keydown", e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && S.sel) { e.preventDefault(); addNote(S.sel, $("#noteText").value, [], $("#noteText")); } });
  $("#allSave").addEventListener("click", () => addNote("", $("#allText").value, [], $("#allText")));
  $("#notesBtn").addEventListener("click", () => ($("#drawer").hidden ? openDrawer() : closeDrawer()));
  $("#drawerX").addEventListener("click", closeDrawer);
  $("#vWork").addEventListener("click", e => {
    const del = e.target.closest("[data-del]"), cp = e.target.closest("[data-copy]"), act = e.target.closest("[data-act]"), go = e.target.closest(".note[data-shot]");
    if (del) return delNote(del.dataset.del);
    if (cp) return copy(cp.dataset.copy, cp);
    if (act && act.dataset.act === "unapprove") return approve(false);
    if (act && act.dataset.act === "approve") return approve(true);
    if (go) select(go.dataset.shot, true);
  });
  $("#fxBox").addEventListener("click", e => {            // the CapCut / Premiere Pro box: its own buttons (a zip link just downloads)
    const b = e.target.closest("[data-fx]");
    if (!b || b.disabled) return;
    const a = b.dataset.fx;
    if (a === "capcut" || a === "premiere") return fxGo(a);
    if (a === "show") return fxShow();
    if (a === "cc" || a === "cc_again") return finGo("capcut", a === "cc_again");
    if (a === "pp") return finGo("premiere");
    if (a === "cc_show" || a === "pp_show") return finShow(a === "cc_show" ? "capcut" : "premiere");
  });

  // ------------------------------------------------------------------------------------------------ Claude: "show this video"
  // (2026-12-01) this window opens by itself when Claude starts (app/autostart.py), so `python -m app.editor open <slug>` and the
  // studio's Editor tab find it open: they point it at the video (app/editor.py show) instead of opening a second window. The page
  // looks at every tick (GET /api/editor/show): a number it has not seen = open that video; its first look takes only one made while
  // it loaded (SHOW_NEW_S). Never under the member's hands: while they type a note or a request, send one or play the edit, the video
  // waits - and opens as soon as they are done.
  const SHOW_NEW_S = 20, SH = { seq: null, want: "" };
  async function showLook() {
    const r = await api("/api/editor/show"), d = r.data, seq = Number(d.seq);
    if (r.ok && Number.isFinite(seq)) {
      const fresh = SH.seq == null ? d.age != null && Number(d.age) <= SHOW_NEW_S : seq > SH.seq;
      if (fresh && typeof d.slug === "string" && SLUG.test(d.slug)) SH.want = d.slug;
      SH.seq = SH.seq == null ? seq : Math.max(SH.seq, seq);
    }
    showNow();
  }
  function busyHere() {
    const typed = id => !!String($("#" + id).value || "").trim();
    if (S.sending || S.busy || S.ownBusy || P.on) return true;
    return S.view === "new" ? !!S.file || typed("nTitle") || typed("nScript") : typed("noteText") || typed("allText");
  }
  function showNow() {
    if (!SH.want || busyHere()) return;
    const slug = SH.want;
    SH.want = "";
    openProject(slug);
  }

  window.addEventListener("hashchange", () => { const h = hashSlug(); if (h === "new") { if (S.view !== "new") showNew(); } else if (SLUG.test(h) && h !== S.slug) openProject(h); });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) { load(); loadList(); showLook(); } });
  let ticks = 0;
  setInterval(() => {
    ticks++;
    if (document.hidden && ticks % 5) return;             // a window in the background looks 5 times less often
    if (S.view === "work") { load(); fxTick(); }
    if (S.off || !$("#pickList").hidden) loadList(true); else loadList();
    showLook();
  }, POLL_MS);
  route().catch(() => showNew()).then(showLook);
})();
