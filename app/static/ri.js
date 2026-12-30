// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* ri.js - the Reaper Intelligence tab's content (app/static/index.html: #pRi > #riApp; its numbers: GET /api/ri, app/ri_api.py).
   Five cards, all of it on this PC only:
   1. Let the Reaper build my style (BETA, only while studio.flags.reaper_style is on) - no direction needed: ONE field takes the
      member's niche words OR their own channel link (HOME's ytLink() tells which; the "Use my channel" chip = GET /api/ri "mine",
      Autopilot's channel), then up to 3 channels to learn from (#riMore; the channels this PC analyzed are one-click chips: "analyzed").
      Continue on HOME -> HOME with NO style picked and its form filled: the words in #sfNiche, the link in #myChan, the channels in
      #reapRefs. No style + a niche, a channel link or channels (+ a voice-over or a script) = options.compose on the server
      (app/reqopts.py catalog: niche, my_channel, niche_refs). This tab never sends a request itself.
   2. AI assistant (BETA, only while GET /api/ri says flags.assistant - studio.flags.assistant): 1 Your channel, 2 Autopilot,
      3 Posting, each opening the /assistant page at that step (HOME's goAssist(): /assistant#channel, #autopilot or #posting); the
      intro then starts with ri.intro_assist - the assistant is part of Reaper Intelligence, with no tab button of its own.
   3. What it remembers (studio/taste.py, "Say it once"): the member's taste lines, each with an x (forget). One Undo brings back the
      last forget (taste.forget keeps forgotten lines for undo; a video already planned keeps a line that was forgotten).
   4. Niche studies (studio/nichestudy.py): the studies this PC made, each with "Use this niche" (fills the niche box of card 1).
   5. Styles the Reaper built: the composed styles of /api/styles ("composed": the REAPER badge) - "Use this style" opens HOME with it.
   The cards follow the switches the API reports (taste, reaper_style, scenes, assistant): a feature that is off is not named.
   It loads on the first open of the tab and again on every later open (HOME's page('ri') calls RI.open(); a page opened on /#ri is read at start-up when nothing read it yet); RI.load()
   does the same by hand. Never the browser's own dialogs (ask.js's rule: errors through say()); every word through t() (7 languages);
   colours are tokens with the classic value as fallback; logical CSS so Arabic mirrors by itself. */
(function () {
  const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const CSS = `
  #riApp{display:grid;gap:18px}
  #riApp .ri-intro{margin:0;max-width:760px;color:var(--nl3,#c4cbda);font-size:16px}
  #riApp .ri-card{background:var(--panel,#10131b);border:1px solid var(--line,#252b3a);border-radius:18px;padding:20px 22px;min-width:0}
  #riApp .ri-hl{border-color:var(--acc,#ffd23f)}
  #riApp .ri-card h3{margin:0 0 6px;font-size:19px;line-height:1.25}
  #riApp .ri-card p{margin:6px 0}
  #riApp .ri-sub,#riApp .ri-hint,#riApp .ri-foot,#riApp .ri-empty{color:var(--mut,#8f99ad);font-size:13.5px}
  #riApp .ri-foot{margin:0}
  #riApp .ri-card label{display:block;font-size:12.5px;color:var(--mut,#8f99ad);margin:12px 0 5px}
  #riApp .ri-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
  #riApp .ri-row input{flex:1 1 240px;min-width:0;width:auto;padding:11px 13px;border-radius:11px;border:1px solid var(--line,#252b3a);
    background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);font:inherit}
  #riApp .ri-row button{flex:none}
  #riApp .ri-go{margin-top:14px}
  #riApp .ri-card textarea{display:block;width:100%;min-width:0;min-height:68px;padding:11px 13px;border-radius:11px;resize:vertical;
    border:1px solid var(--line,#252b3a);background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);font:inherit}
  #riApp .ri-chips{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 0}
  #riApp .ri-chip{max-width:100%;padding:6px 14px;border-radius:999px;border:1px solid var(--line,#252b3a);background:var(--panel2,#161a25);
    color:var(--tx,#f2f4f9);font-size:13.5px;font-weight:600;text-align:start;overflow-wrap:anywhere}
  #riApp .ri-chip:hover{border-color:var(--mut,#8f99ad)}
  #riApp .ri-chip[aria-pressed="true"]{border-color:var(--acc,#ffd23f);background:var(--panel,#10131b)}
  #riApp .ri-chip[aria-pressed="true"]::before{content:"✓";margin-inline-end:6px;color:var(--acc,#ffd23f)}
  #riApp .ri-chip:disabled{opacity:.45;cursor:default}
  #riApp h3 .ri-pill{font-size:11px;font-weight:900;letter-spacing:.06em;vertical-align:middle}
  #riApp .ri-steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:12px}
  #riApp .ri-step{--c:var(--acc,#ffd23f);display:flex;align-items:center;gap:10px;min-width:0;text-align:start;color:var(--tx,#f2f4f9);
    background:var(--panel2,#161a25);border:2px solid var(--line,#252b3a);border-radius:16px;padding:12px 14px;transition:border-color .15s}
  #riApp .ri-step:hover{border-color:var(--c,#ffd23f)}
  #riApp .ri-n{flex:none;display:grid;place-items:center;width:32px;height:32px;border-radius:50%;background:var(--c,#ffd23f);
    color:var(--nd0,#111);font-size:15px;font-weight:900}
  #riApp .ri-st{min-width:0;font-size:16px;line-height:1.25;overflow-wrap:break-word}
  #riApp .ri-st span{display:block;font-size:12.5px;font-weight:400;color:var(--mut,#8f99ad);margin-top:1px}
  #riApp .ri-hint{min-height:1.3em;margin:6px 0 0}
  #riApp .ri-lines{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:8px}
  #riApp .ri-line{display:flex;gap:12px;align-items:flex-start;justify-content:space-between;background:var(--panel2,#161a25);
    border:1px solid var(--line,#252b3a);border-radius:12px;padding:10px 12px}
  #riApp .ri-lt{min-width:0;overflow-wrap:anywhere}
  #riApp .ri-lt b{display:block}
  #riApp .ri-meta{display:flex;flex-wrap:wrap;gap:4px 10px;margin-top:4px;font-size:12.5px;color:var(--mut,#8f99ad)}
  #riApp .ri-pill{display:inline-block;border:1px solid var(--line,#252b3a);border-radius:999px;padding:0 9px;color:var(--tx,#f2f4f9);
    background:var(--panel,#10131b)}
  #riApp .ri-live{border-color:var(--cyan,#3ad7ff)}
  #riApp .ri-stale{color:var(--acc,#ffd23f)}
  #riApp .ri-x{flex:none;width:40px;height:40px;padding:0;border-radius:50%;background:transparent;color:var(--mut,#8f99ad);
    border:1px solid var(--line,#252b3a);font-size:20px;line-height:1}
  #riApp .ri-x:hover{color:var(--err,#ff6b6b);border-color:var(--err,#ff6b6b)}
  #riApp button:focus-visible{outline:2px solid var(--cyan,#3ad7ff);outline-offset:2px}
  #riApp .ri-gone{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin:10px 0 0;padding:10px 12px;border-radius:12px;
    border:1px dashed var(--acc,#ffd23f);background:var(--panel2,#161a25)}
  #riApp .ri-gone q{overflow-wrap:anywhere}
  #riApp .ri-gone .ri-hint{flex:1 1 100%;min-height:0;margin:0}
  #riApp .ri-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(240px,100%),1fr));gap:14px;margin-top:10px}
  #riApp .ri-sc{display:flex;flex-direction:column;border:1px solid var(--line,#252b3a);border-radius:14px;overflow:hidden;
    background:var(--panel2,#161a25);min-width:0}
  #riApp .ri-th{position:relative;aspect-ratio:16/9;background:var(--nd0,#05070b)}
  #riApp .ri-th img{display:block;width:100%;height:100%;object-fit:cover}
  #riApp .ri-badge{position:absolute;inset-inline-end:10px;top:10px;font-size:11px;font-weight:900;letter-spacing:.08em;
    background:var(--tx,#fff);color:var(--nd0,#111);padding:4px 10px;border-radius:999px}
  #riApp .ri-sb{display:flex;flex-direction:column;gap:6px;padding:12px 14px;flex:1}
  #riApp .ri-sb span{color:var(--mut,#8f99ad);font-size:13px;overflow-wrap:anywhere}
  #riApp .ri-sb button{margin-top:auto;align-self:flex-start}
  @media (max-width:560px){#riApp .ri-card{padding:16px}#riApp .ri-row button{flex:1 1 100%}#riApp .ri-steps{grid-template-columns:1fr}}`;
  const H = {"Content-Type": "application/json", "X-Studio": "1"};
  const S = {data: null, styles: [], niche: "", more: "", edited: false};   // (edited: the member typed here and has not continued)
  const $ = q => document.querySelector(q);
  const nicheOk = w => /[a-z0-9]/i.test(w || "");   // the same test as HOME's summary(): niche words a niche key can hold

  const yl = v => { try { return (typeof ytLink === "function" && ytLink(String(v || ""))) || ""; } catch (e) { return ""; } };   // HOME's ytLink(): a full YouTube link, or ""
  const looksLink = v => { const s = String(v || "").trim();   // a link, not words (text with a space is words: "@home workouts")
    return !/\s/.test(s) && /^[^\s\/]+\.[a-z]{2,}\/|^[a-z][a-z0-9+.\-]*:\/{2}|^(www|m)\.|^@|^UC[A-Za-z0-9_-]{22}$/i.test(s); };
  const toks = v => String(v || "").split(/[\s,]+/).filter(Boolean);   // the links of a box: split on spaces, commas and new lines
  function lk(u) {   // one key per channel or video - studio/chananalyze.py link_key's rule (@x and youtube.com/@x/videos: one key)
    const s = String(u || "").trim();
    const c = /youtube\.com\/(?:channel\/(UC[A-Za-z0-9_-]{22})|(@[^\/?#]+)|(c\/[^\/?#]+|user\/[^\/?#]+))/i.exec(s);
    if (c) return "c:" + (c[1] || (c[2] || c[3]).toLowerCase());
    const v = /(?:v=|youtu\.be\/|shorts\/|live\/|embed\/)([A-Za-z0-9_-]{11})/.exec(s);
    return v ? "v:" + v[1] : s.toLowerCase().replace(/^[a-z][a-z0-9+.\-]*:\/{2}/, "").replace(/^(www|m)\./, "").replace(/[?#].*$/, "").replace(/\/+$/, "");
  }
  function moreLinks() {   // the channels to learn from (#riMore): full links, one per channel or video, in their order
    const out = [], seen = new Set();
    for (const x of toks(S.more)) {
      const u = yl(x), k = u && lk(u);
      if (k && !seen.has(k)) { seen.add(k); out.push(u); }
    }
    return out;
  }

  function css() {
    if (document.getElementById("ri-css")) return;
    const s = document.createElement("style"); s.id = "ri-css"; s.textContent = CSS; document.head.appendChild(s);
  }

  // ---- 1. Let the Reaper build my style
  function buildCard(d) {
    const an = (Array.isArray(d.analyzed) ? d.analyzed : []).filter(a => a && a.link), me = d.mine && d.mine.link ? d.mine : null;
    const refs = an.length
      ? `<div class="ri-chips"><span class="ri-sub">${E(t("ri.build.analyzed"))}</span>${an.map(a => `<button type="button" class="ri-chip" data-act="ref" data-url="${E(a.link)}" aria-pressed="false" title="${E(a.niche)}"><bdi>${E(a.name || a.link)}</bdi></button>`).join("")}</div>`
      : `<p class="ri-sub">${E(t("ri.build.refs_none"))}</p>`;
    return `<section class="ri-card ri-hl">
      <h3>${E(t("ri.build.title"))}</h3>
      <p>${E(t("ri.build.text"))}</p>
      <label for="riNiche">${E(t("ri.build.niche_label"))}</label>
      <div class="ri-row"><input type="text" id="riNiche" maxlength="300" autocomplete="off" spellcheck="false" dir="auto" placeholder="${E(t("ri.build.niche_ph"))}" value="${E(S.niche)}"></div>
      ${me ? `<div class="ri-chips"><button type="button" class="ri-chip" data-act="mine">${E(t("ri.build.mine", {name: me.name || me.link}))}</button></div>` : ""}
      <label for="riMore">${E(t("idx.cat.reap_refs_label"))}</label>
      <textarea id="riMore" rows="2" spellcheck="false" dir="auto" placeholder="${E(t("idx.cat.reap_refs_ph"))}">${E(S.more)}</textarea>
      ${refs}
      <div class="ri-row ri-go"><button type="button" class="primary" id="riGo" data-act="build">${E(t("ri.build.go"))}</button></div>
      <div class="ri-hint" id="riHint" aria-live="polite"></div>
      <p class="ri-sub">${E(t("ri.build.next"))}</p></section>`;
  }
  function sync() {
    const go = $("#riGo"), hint = $("#riHint");
    if (!go) return;
    const v = (S.niche || "").trim(), link = yl(v), bad = !!v && !link && looksLink(v), more = moreLinks();
    const ok = !bad;                   // (2026-11-27, the owner's "just a script": nothing typed is enough - the Reaper reads the script)
    go.disabled = !ok;
    if (hint) hint.textContent = bad ? t("ri.build.bad_link") : more.length > 3 ? t("ri.build.max") : "";
    const on = new Set(more.map(lk));   // the analyzed chips follow the box, in place (the focus stays where it is)
    document.querySelectorAll("#riApp [data-act=ref]").forEach(b => {
      const p = on.has(lk(b.dataset.url));
      b.setAttribute("aria-pressed", p ? "true" : "false");
      b.disabled = !p && more.length >= 3;
    });
  }
  function build() {
    const v = (S.niche || "").trim(), link = yl(v);
    if (v && !link && looksLink(v)) return sync();                    // another site's link: the hint says so
    const w0 = link ? "" : v.replace(/\s+/g, " ").slice(0, 80).trim(), more = moreLinks().slice(0, 3);
    const words = nicheOk(w0) ? w0 : "";                               // (nothing usable typed: the Reaper reads the niche from the script)
    S.edited = false;                                                 // (sent on to HOME: next time this card reads HOME again)
    if (typeof page === "function") page("cat");                       // HOME, the first tab
    setHome("#sfNiche", words);                                       // HOME's own niche box (smartfinder.js)
    setHome("#myChan", link);                                         // HOME's "Or your channel link" (#reapBox)
    setHome("#reapRefs", more.join("\n"));                            // HOME's "Channels to learn from" (#reapBox), one per line
    if (typeof pick === "function") pick(null);                       // NO style picked: no style + a niche or a channel = the Reaper builds it
  }
  function useNiche(words) {
    S.edited = true;
    S.niche = String(words || "").slice(0, 80);
    const n = $("#riNiche");
    if (n) { n.value = S.niche; n.scrollIntoView({behavior: "smooth", block: "center"}); n.focus(); }
    sync();
  }
  function setHome(q, v) {   // one field of HOME's form + the input event its own code listens to
    const n = $(q);
    if (n) { n.value = v; n.dispatchEvent(new Event("input", {bubbles: true})); }
  }
  function useMine() {   // "Use my channel: <name>" -> the member's own channel link in the field
    S.edited = true;
    const m = S.data && S.data.mine;
    if (!m || !m.link) return;
    S.niche = String(m.link).slice(0, 300);
    const n = $("#riNiche");
    if (n) { n.value = S.niche; n.focus(); }
    sync();
  }
  function toggleRef(url) {   // an analyzed channel's chip: its link into the box, or out of it (3 at most)
    S.edited = true;
    const k = lk(yl(url) || url), all = toks(S.more);
    if (!url || !k) return;
    const keep = all.filter(x => lk(yl(x) || x) !== k);
    if (keep.length === all.length) {
      if (moreLinks().length >= 3) return sync();
      keep.push(url);
    }
    S.more = keep.join("\n");
    const m = $("#riMore");
    if (m) m.value = S.more;
    sync();
  }

  // ---- 2. AI assistant (BETA): its 3 steps open the /assistant page at that step
  function assistCard() {
    const step = (s, n, c, name, sub) => `<button type="button" class="ri-step" data-act="assist" data-step="${E(s)}" style="--c:${E(c)}"><b class="ri-n" aria-hidden="true">${E(n)}</b><span class="ri-st">${E(name)}<span>${E(sub)}</span></span></button>`;
    return `<section class="ri-card"><h3>${E(t("nav.assistant"))} <span class="ri-pill">BETA</span></h3><p class="ri-sub">${E(t("ri.assist.sub"))}</p><div class="ri-steps">`
      + step("channel", 1, "var(--acc,#ffd23f)", t("assist.step.channel"), t("assist.step.channel_sub"))
      + step("autopilot", 2, "var(--ok,#2ee59d)", t("assist.step.autopilot"), t("assist.step.autopilot_sub"))
      + step("posting", 3, "var(--pink,#ff4f9a)", t("assist.step.posting"), t("assist.step.posting_sub")) + `</div></section>`;
  }
  function openAssist(s) {   // one of the 3 steps only: HOME's goAssist() opens /assistant#<step> (through StudioUpdate when it is there)
    if (!["channel", "autopilot", "posting"].includes(s)) return;
    if (typeof goAssist === "function") goAssist("#" + s); else location.href = "/assistant#" + s;
  }

  // ---- 3. What it remembers
  function line(it) {
    const where = it.all ? t("ri.reach.all") : t("ri.reach.niche", {niche: it.label});
    return `<li class="ri-line"><div class="ri-lt"><bdi>${E(it.text)}</bdi>
      <div class="ri-meta"><span class="ri-pill">${E(t(`ri.area_${it.area}`))}</span>${it.never ? `<span class="ri-pill">${E(t("ri.mem.never", {name: it.never}))}</span>` : ""}<span>${E(where)}</span>${it.made ? `<span>${E(I18N.date(it.made))}</span>` : ""}</div></div>
      <button type="button" class="ri-x" data-act="forget" data-id="${E(it.id)}" aria-label="${E(t("ri.mem.forget"))}" title="${E(t("ri.mem.forget"))}">×</button></li>`;
  }
  function memCard(tt) {
    let b;
    if (!tt.on) b = `<p class="ri-empty">${E(t("ri.mem.off"))}</p>`;
    else {
      const gone = (tt.undo || []).length
        ? `<div class="ri-gone" role="status"><span>${E(t("ri.mem.forgot"))}</span>${tt.undo.map(it => `<q><bdi>${E(it.text)}</bdi></q>`).join("")}<button type="button" class="ghost" data-act="undo">${E(t("ri.mem.undo"))}</button><div class="ri-hint">${E(t("ri.mem.planned"))}</div></div>`
        : "";
      const rows = (tt.items || []).map(line).join("");
      b = `<p class="ri-sub">${E(t("ri.mem.sub"))}</p>${gone}` + (rows ? `<ul class="ri-lines">${rows}</ul>` : `<p class="ri-empty">${E(t("ri.mem.empty"))}</p>`);
    }
    return `<section class="ri-card"><h3>${E(t("ri.mem.title"))}</h3>${b}</section>`;
  }

  // ---- 4. Niche studies
  function studyRow(s, days) {
    const name = s.words || s.label || t("ri.study.unnamed");
    const bits = [];
    if (Number.isFinite(s.videos) && Number.isFinite(s.channels)) bits.push(t("ri.study.measured", {videos: s.videos, channels: s.channels}));
    if (Number.isFinite(s.shot) && s.shot > 0) bits.push(t("ri.study.pace", {time: I18N.unit(s.shot, "second")}));
    if (Number.isFinite(s.share)) bits.push(t("ri.study.gfx", {share: I18N.pct(s.share)}));
    if (s.made) bits.push(t("ri.study.age", {when: I18N.ago(s.made)}));
    return `<li class="ri-line"><div class="ri-lt"><b><bdi>${E(name)}</bdi></b>
      <div class="ri-meta">${s.state === "running" ? `<span class="ri-pill ri-live">${E(t("ri.study.running"))}</span>` : ""}${bits.map(x => `<span>${E(x)}</span>`).join("")}</div>
      ${s.stale ? `<div class="ri-meta ri-stale">${E(t("ri.study.stale", {days}))}</div>` : ""}</div>
      ${s.words ? `<button type="button" class="ghost" data-act="use-niche" data-words="${E(s.words)}">${E(t("ri.study.use"))}</button>` : ""}</li>`;
  }
  function studyCard(d) {
    const rows = (d.studies || []).map(s => studyRow(s, d.fresh_days || 30)).join("");
    return `<section class="ri-card"><h3>${E(t("ri.study.title"))}</h3><p class="ri-sub">${E(t("ri.study.sub", {days: d.fresh_days || 30}))}</p>`
      + (rows ? `<ul class="ri-lines">${rows}</ul>` : `<p class="ri-empty">${E(t("ri.study.empty"))}</p>`) + `</section>`;
  }

  // ---- 5. Styles the Reaper built
  function styleCard() {
    const cards = S.styles.map(s => `<div class="ri-sc"><div class="ri-th">${s.poster ? `<img src="${E(s.poster)}" alt="" loading="lazy">` : ""}<span class="ri-badge">${E(t("idx.cat.compose_badge"))}</span></div>
      <div class="ri-sb"><b><bdi>${E(s.name)}</bdi></b><span><bdi>${E(s.niche || "")}</bdi></span><button type="button" class="primary" data-act="use-style" data-id="${E(s.id)}">${E(t("idx.modal.use_this_style"))}</button></div></div>`).join("");
    return `<section class="ri-card"><h3>${E(t("ri.styles.title"))}</h3><p class="ri-sub">${E(t("ri.styles.sub"))}</p>`
      + (cards ? `<div class="ri-grid">${cards}</div>` : `<p class="ri-empty">${E(t("ri.styles.empty"))}</p>`) + `</section>`;
  }

  // ---- the page
  function draw() {
    const box = $("#riApp"), d = S.data;
    if (!box || !d) return;
    const fl = d.flags || {};
    if (!S.niche) { const m = $("#myChan"), n = $("#sfNiche"); S.niche = ((m && m.value.trim()) || (n && n.value) || "").slice(0, 300); }
    if (!S.more) { const r = $("#reapRefs"); if (r) S.more = r.value || ""; }   // (what HOME holds already: its channel link, else its niche; its channels)
    const intro = (fl.assistant ? `<span>${E(t("ri.intro_assist"))}</span> ` : "")
      + (fl.taste ? `<span>${E(t("ri.intro"))}</span> ` : "") + (fl.reaper_style ? `<span>${E(t("ri.intro_style"))}</span>` : "")
      + (!fl.taste && !fl.reaper_style ? E(t("ri.all_off")) : "");
    box.innerHTML = `<p class="ri-intro">${intro}</p>`
      + (fl.reaper_style ? buildCard(d) : "") + (fl.assistant ? assistCard() : "") + memCard(d.taste || {}) + (fl.reaper_style ? studyCard(d) + styleCard() : "")
      + (fl.scenes ? `<p class="ri-foot">${E(t("ri.scenes"))}</p>` : "") + `<p class="ri-foot">${E(t("ri.private"))}</p>`;
    sync();
  }
  let started = false;                                                   // (a read began: init() never reads a second time)
  async function load() {
    const box = $("#riApp");
    if (!box) return;
    started = true;
    css();
    if (!S.data) box.innerHTML = `<p class="ri-sub">${E(t("common.loading"))}</p>`;
    let d = null, st = [];
    try {
      const rs = await Promise.all([fetch("/api/ri"), fetch("/api/styles")]);
      if (rs[0].ok) d = await rs[0].json();
      if (rs[1].ok) { const j = await rs[1].json(); st = j && Array.isArray(j.styles) ? j.styles : []; }
    } catch (e) { d = null; }
    if (!d || !d.flags) {
      if (!S.data) box.innerHTML = `<section class="ri-card"><p>${E(t("ri.load_failed"))}</p><button type="button" class="ghost" data-act="reload">${E(t("common.try_again"))}</button></section>`;
      return;
    }
    if (!S.edited) { S.niche = ""; S.more = ""; }                    // (nothing typed here: HOME's current fields, read again)
    S.data = d; S.styles = st.filter(s => s && s.composed); draw();
  }

  // ---- the x and the undo
  function oops(code) {
    const k = code === "off" || code === "gone" ? code : "failed";
    if (typeof say === "function") say(t(`ri.err.${k}`));
  }
  async function post(path, body) {
    let r = null, j = {};
    try { r = await fetch(path, {method: "POST", headers: H, body: JSON.stringify(body || {})}); j = await r.json(); } catch (e) { j = {code: "failed"}; }
    if (!r || !r.ok || j.error) { oops(j.code); return null; }
    return j;
  }
  async function change(path, body) {
    const j = await post(path, body);
    if (j) { S.data = j; draw(); } else load();                       // (a line that is gone: the list is read again)
  }

  document.addEventListener("click", e => {
    const b = e.target && e.target.closest ? e.target.closest("#riApp [data-act]") : null;
    if (!b || b.disabled) return;
    const a = b.dataset.act;
    if (a === "build") build();
    else if (a === "mine") useMine();
    else if (a === "ref") toggleRef(b.dataset.url);
    else if (a === "assist") openAssist(b.dataset.step);
    else if (a === "forget") change("/api/ri/taste/forget", {id: b.dataset.id});
    else if (a === "undo") change("/api/ri/taste/undo", {});
    else if (a === "use-niche") useNiche(b.dataset.words);
    else if (a === "use-style") { if (typeof styleRoute === "function") styleRoute(encodeURIComponent(b.dataset.id)); }   // HOME with that style picked
    else if (a === "reload") load();
  });
  document.addEventListener("input", e => {
    const id = e.target && e.target.id;
    if (id === "riNiche") { S.niche = e.target.value; S.edited = true; sync(); }
    else if (id === "riMore") { S.more = e.target.value; S.edited = true; sync(); }   // the channels to learn from: the chips follow
  });
  document.addEventListener("keydown", e => { if (e.key === "Enter" && e.target && e.target.id === "riNiche") { e.preventDefault(); build(); } });

  function init() {
    css();
    const p = $("#pRi");
    if (p && !p.hidden && !started) load();                               // (opened on /#ri and not read yet; every later open:
    //                                                                       page('ri') -> RI.open(), one read per open)
  }
  window.RI = {open: load, load, build};
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
