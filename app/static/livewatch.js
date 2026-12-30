// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* livewatch.js - the Live Clip Watcher on the page (V5.1, 2026-11-17): the live panel of Clipping Farm -> Stream -> Watch live and
   (ctx "gta6") the GTA 6 Stream Farm card in the GTA 6 Farm's Footage tab (under Get gameplay from a link).

     LiveWatch.mount(el, {ctx: "clip" | "gta6"})   draws the watches of that context into el and keeps them fresh: GET /api/live
                                                   every 3 s while a watch is live and the tab is visible, else every 30 s
     LiveWatch.refresh()                           an update now (after a Start)
     LiveWatch.mountHunt(el, {ctx, max, onPick})   Live now: the livestream hunter's ranked live rows of the member's list (below)
   Per watch: a red dot + the channel + its state line (recording / reconnecting / offline / finishing / ended / stopped [Resume]),
   [Stop] (ask.js: what was recorded becomes the stream request), the moments newest first in an aria-live list - when, why (chips),
   a playable 9:16 clip + Download, or why there is none (an ad break, the stream dropped) with [Cut it].
   Every text goes through t() / th() / tn() (keys live.*); numbers, sizes and times through I18N; colours are tokens with the classic
   value as fallback; logical CSS only (Arabic mirrors by itself); never the browser's own dialogs - ask() / say() from ask.js. */
(function (G) {
  "use strict";
  const STYLE_TXT = `
  .lw{margin-top:4px}
  .lw-w{border:1px solid var(--line,#252b3a);border-radius:14px;background:var(--panel,var(--card,#10131b));padding:12px 14px;margin-top:12px}
  .lw-h{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
  .lw-dot{width:10px;height:10px;border-radius:50%;background:var(--mut,#8f99ad);flex:none}
  .lw-dot.on{background:var(--err,#ff6b6b);box-shadow:0 0 0 0 rgba(255,107,107,.6);animation:lwp 1.6s infinite}
  @keyframes lwp{70%{box-shadow:0 0 0 8px rgba(255,107,107,0)}100%{box-shadow:0 0 0 0 rgba(255,107,107,0)}}
  .lw-ch{font-weight:700;overflow-wrap:anywhere}
  .lw-st{color:var(--mut,#8f99ad);font-size:13px;flex:1 1 220px;min-width:0}
  .lw-b{display:flex;gap:6px;flex-wrap:wrap;margin-inline-start:auto}
  .lw-b button{padding:6px 12px;font-size:13px}
  .lw-n{color:var(--mut,#8f99ad);font-size:12.5px;margin-top:6px}
  .lw-warn{color:var(--acc,#ffd23f);font-size:12.5px;margin-top:6px}
  .lw-ms{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,190px));gap:10px}
  .lw-m{border:1px solid var(--line,#252b3a);border-radius:12px;background:var(--panel2,var(--card2,#161a25));padding:8px;min-width:0}
  .lw-m video,.lw-m .lw-ph{display:block;width:100%;aspect-ratio:9/16;border-radius:8px;background:var(--nd0,#05070b);object-fit:cover}
  .lw-m .lw-ph{display:grid;place-items:center;text-align:center;color:var(--mut,#8f99ad);font-size:12px;padding:8px;aspect-ratio:auto;min-height:64px}
  .lw-t{font-size:12px;color:var(--mut,#8f99ad);margin-top:6px}
  .lw-cs{display:flex;flex-wrap:wrap;gap:4px;margin-top:4px}
  .lw-c{font-size:11px;padding:1px 7px;border-radius:999px;border:1px solid var(--line,#252b3a);color:var(--tx,#f2f4f9)}
  .lw-m .lw-a{display:flex;gap:6px;margin-top:6px;flex-wrap:wrap}
  .lw-m .lw-a a,.lw-m .lw-a button{font-size:12px;padding:4px 10px}
  .lw-off{opacity:.55}
  .lw-say{font-size:12px;color:var(--mut,#8f99ad);margin-top:4px;overflow-wrap:anywhere}`;
  let style = null;
  const inst = [];
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const LIVE = ["live", "waiting", "finishing"];

  function css() {
    if (style) return;
    style = document.createElement("style");
    style.textContent = STYLE_TXT;
    document.head.appendChild(style);
  }

  function errText(j) {   // a server error in the member's language (live.err.<code>), else the server's words
    if (j && j.code && ytOn && I18N.has(`live.err.${j.code + "_yt"}`)) return t(`live.err.${j.code + "_yt"}`);   // (YouTube Live on: words that name YouTube too)
    if (j && j.code && I18N.has(`live.err.${j.code}`)) return t(`live.err.${j.code}`);
    return (j && j.error) || t("live.err.bad");
  }

  function stateLine(w) {
    const rec = I18N.clock(w.rec_s || 0);
    if (w.code === "live" && w.state === "reconnecting") return t("live.st.reconnecting", { rec });
    if (w.code === "live") {
      const bits = [t("live.st.recording", { rec, q: w.q_got && w.q_got !== "test" ? w.q_got : (w.quality || "") }),
        tn("live.chat_n", (w.chat || {}).n || 0), tn("live.moments_n", w.moments_n || 0)];
      if (w.ad) bits.push(t("live.st.ad_now"));
      return bits.join(" · ");
    }
    if (w.code === "waiting") return t("live.st.waiting", { time: w.offline_until ? I18N.time(w.offline_until) : "?" });
    if (w.code === "finishing") return t("live.st.finishing");
    if (w.code === "stopped") return t("live.st.stopped", { rec });
    if (w.code === "error") return t("live.st.error", { rec });
    const why = String(w.why || "");
    const k = why === "disk" ? "disk" : why === "max_hours" ? "max" : why === "offline" ? "offline" : why.startsWith("error") ? (w.site === "youtube" ? "refused_yt" : "refused") : "stop";
    if (w.request) return t(`live.st.ended_${k}_req`, { rec, cmd: "reap my stream " + w.slug });
    return t(`live.st.ended_${k}`, { rec });
  }

  function chip(c) {
    if (c.k === "chat") return t("live.chip.chat", { x: I18N.num(c.x, { maximumFractionDigits: 1 }) });
    if (c.k === "emote") return t("live.chip.emote", { p: I18N.pct(c.p) });
    if (c.k === "call") return t("live.chip.call", { n: c.n });
    if (c.k === "loud") return t("live.chip.loud", { db: c.db });
    if (c.k === "manual") return t("live.chip.manual");
    if (c.k === "said") return t("live.chip.said");
    if (c.k === "pic") return t("live.chip.pic");
    return "";
  }

  function moment(w, m) {
    const base = `/api/live/${encodeURIComponent(w.slug)}/m/`;
    const when = m.wall ? t("live.m.when", { clock: I18N.time(m.wall), pos: I18N.clock(m.t || 0) }) : t("live.m.pos", { pos: I18N.clock(m.t || 0) });
    let media;
    if (m.clip) {
      media = `<video controls preload="none" playsinline${m.poster ? ` poster="${base}${esc(m.poster.split("/").pop())}"` : ""} src="${base}${esc(m.clip.split("/").pop())}"></video>`;
    } else {
      const k = m.state === "cutting" ? "cutting" : m.state === "ad" ? "ad" : m.state === "gap" ? "gap" : m.state === "failed" ? "failed" : m.state === "waiting" ? "waiting" : "skipped";
      media = `<div class="lw-ph">${esc(t(`live.m.${k}`))}</div>`;
    }
    const chips = (m.chips || []).map(c => { const s = chip(c); return s ? `<span class="lw-c">${esc(s)}</span>` : ""; }).join("");
    let acts = "";
    if (m.clip) acts = `<a href="${base}${esc(m.clip.split("/").pop())}?dl=1" download><button type="button" class="ghost">${th("live.btn.download")}</button></a>`;
    else if (["skipped", "failed"].includes(m.state) && !w.removed) acts = `<button type="button" class="ghost" data-lw-cut="${esc(m.id)}" data-lw-slug="${esc(w.slug)}">${th("live.btn.cut")}</button>`;
    const said = m.said ? `<div class="lw-say">“${esc(m.said.slice(0, 140))}”</div>` : "";
    return `<li class="lw-m${["ad", "gap"].includes(m.state) ? " lw-off" : ""}" data-mid="${esc(m.id)}">${media}<div class="lw-t">${esc(when)}</div><div class="lw-cs">${chips}</div>${said}<div class="lw-a">${acts}</div></li>`;
  }

  function row(w) {
    const on = LIVE.includes(w.code);
    let btns = "";
    if (on && w.code !== "finishing") btns += `<button type="button" class="ghost" data-lw-stop="${esc(w.slug)}" data-lw-ch="${esc(w.display)}">${th("live.btn.stop")}</button>`;
    if (w.code === "stopped") btns += `<button type="button" class="primary" data-lw-resume="${esc(w.slug)}">${th("live.btn.resume")}</button>`;
    if (w.code === "ended" && !w.removed && (!w.request || w.request_status === "done")) btns += `<button type="button" class="ghost" data-lw-remove="${esc(w.slug)}" data-lw-ch="${esc(w.display)}">${th("live.btn.remove")}</button>`;
    const c = w.chat || {};
    const notes = [];
    if (on && c.state === "down") notes.push(`<div class="lw-warn">${th("live.chat_down")}</div>`);
    if (on && w.title) notes.push(`<div class="lw-n">${esc(w.title)}${w.category ? " · " + esc(w.category) : ""}</div>`);
    if (w.gaps && w.gaps.length) {
      const ads = w.gaps.filter(g => g[2] === "ad"), drops = w.gaps.filter(g => g[2] === "drop");
      const bits = [];
      if (ads.length) bits.push(tn("live.gaps_ad", ads.length, { len: I18N.clock(ads.reduce((a, g) => a + g[1], 0)) }));
      if (drops.length) bits.push(tn("live.gaps_drop", drops.length, { len: I18N.clock(drops.reduce((a, g) => a + g[1], 0)) }));
      notes.push(`<div class="lw-n">${esc(t("live.not_recorded", { what: I18N.list(bits) }))}</div>`);
    }
    const ms = (w.moments || []).map(m => moment(w, m)).join("");
    return `<div class="lw-w" data-slug="${esc(w.slug)}"><div class="lw-h"><span class="lw-dot${on ? " on" : ""}"></span><span class="lw-ch">${esc(w.display || w.login)}</span><span class="lw-st">${esc(stateLine(w))}</span><span class="lw-b">${btns}</span></div>${notes.join("")}${ms ? `<ul class="lw-ms" aria-live="polite">${ms}</ul>` : (on ? `<div class="lw-n">${th("live.no_moments")}</div>` : "")}</div>`;
  }

  async function post(url, body, method) {
    let j;
    try {
      const r = await fetch(url, { method: method || "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
      j = await r.json();
      if (!r.ok && !j.error) j.error = String(r.status);
    } catch (e) { j = { error: String(e) }; }
    return j;
  }

  async function onClick(ev) {
    const b = ev.target.closest("button[data-lw-stop],button[data-lw-resume],button[data-lw-remove],button[data-lw-cut]");
    if (!b) return;
    if (b.dataset.lwStop) {
      if (!await ask(t("live.ask.stop", { channel: b.dataset.lwCh }), { ok: t("live.ask.stop_ok"), danger: true })) return;
      b.disabled = true;
      const j = await post(`/api/live/${encodeURIComponent(b.dataset.lwStop)}/stop`);
      if (j.error) say(errText(j));
    } else if (b.dataset.lwResume) {
      b.disabled = true;
      const j = await post(`/api/live/${encodeURIComponent(b.dataset.lwResume)}/resume`);
      if (j.error) say(errText(j));
    } else if (b.dataset.lwRemove) {
      if (!await ask(t("live.ask.remove", { channel: b.dataset.lwCh }), { ok: t("live.ask.remove_ok"), danger: true })) return;
      b.disabled = true;
      const j = await post(`/api/live/${encodeURIComponent(b.dataset.lwRemove)}`, {}, "DELETE");
      if (j.error) say(errText(j));
    } else if (b.dataset.lwCut) {
      b.disabled = true;
      b.textContent = t("live.m.cutting");
      const j = await post(`/api/live/${encodeURIComponent(b.dataset.lwSlug)}/cut`, { mid: b.dataset.lwCut });
      if (j.error) say(errText(j));
    }
    refresh();
  }

  function onData(x, d) {
    if (x.opts.onData) try { x.opts.onData(d); } catch (e) { /* the page's own extra (the GTA card) never stops the list */ }
  }

  function paint(x, d) {
    x.data = d;
    const ws = (d.watches || []).filter(w => !(w.code === "ended" && w.removed));
    const host = x.list;
    if (!ws.length) {
      host.innerHTML = x.opts.empty ? `<div class="lw-n">${x.opts.empty()}</div>` : "";
      x.el.hidden = !!x.opts.hideEmpty;
      x.rows = {};
      onData(x, d);
      return;
    }
    x.el.hidden = false;
    const want = ws.slice(0, x.opts.max || 8);
    const keep = {};
    want.forEach((w, i) => {
      const h = row(w);
      let node = host.querySelector(`.lw-w[data-slug="${CSS.escape(w.slug)}"]`);
      if (!node) {
        const tmp = document.createElement("div");
        tmp.innerHTML = h;
        node = tmp.firstElementChild;
        host.insertBefore(node, host.children[i] || null);
      } else if (x.rows[w.slug] !== h) {
        const playing = [...node.querySelectorAll("video")].some(v => !v.paused);
        if (playing) {   // a clip that plays is never restarted: only the head line changes
          const tmp = document.createElement("div");
          tmp.innerHTML = h;
          node.querySelector(".lw-h").replaceWith(tmp.firstElementChild.querySelector(".lw-h"));
        } else {
          node.outerHTML = h;
          node = host.querySelector(`.lw-w[data-slug="${CSS.escape(w.slug)}"]`);
        }
      }
      if (host.children[i] !== node) host.insertBefore(node, host.children[i] || null);
      x.rows[w.slug] = h;
      keep[w.slug] = 1;
    });
    [...host.querySelectorAll(".lw-w")].forEach(n => { if (!keep[n.dataset.slug]) { n.remove(); delete x.rows[n.dataset.slug]; } });
    onData(x, d);
  }

  async function load(x) {
    try {
      const r = await fetch(`/api/live?ctx=${encodeURIComponent(x.opts.ctx || "clip")}&m=${x.opts.moments || 12}`);
      const d = await r.json();
      if (d && typeof d.yt === "boolean") setYt(d.yt);
      paint(x, d);
      return d;
    } catch (e) { return null; }
  }

  function schedule(x) {
    clearTimeout(x.timer);
    const live = ((x.data || {}).watches || []).some(w => LIVE.includes(w.code));
    x.timer = setTimeout(async () => { if (document.visibilityState !== "hidden" || !live) await load(x); schedule(x); }, live && document.visibilityState !== "hidden" ? 3000 : 30000);
  }

  function mount(el, opts) {
    if (typeof el === "string") el = document.querySelector(el);
    if (!el) return null;
    css();
    el.classList.add("lw");
    el.innerHTML = `<div class="lw-list"></div>`;
    const x = { el, opts: opts || {}, list: el.querySelector(".lw-list"), rows: {}, data: null, timer: null };
    el.addEventListener("click", onClick);
    inst.push(x);
    load(x).then(() => schedule(x));
    return x;
  }


  /* ---------------------------------------------------------------- the GTA 6 Stream Farm card (ctx "gta6", the GTA 6 Farm's Footage tab):
     the start row (channel, whose stream, GTA 6 | GTA 5 rehearsal, keep the whole stream?), the watch rows (shared), the idea folders
     (rank order: clips, streamers, the best clip, Show clips / Keep this idea / Remove / Open the folder) and the member's number of
     ideas with the disk it means. POST /api/live/start, /api/live/memory, /api/live/idea/<key>/(pin|show), DELETE /api/live/idea/<key> */
  const GTA_CSS = `
  .lwg-add{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:10px;margin-top:10px}
  @media(max-width:700px){.lwg-add{grid-template-columns:1fr}}
  .lwg-add input[type=text],.lwg-add select,.lwg-st input[type=number]{width:100%;padding:9px 11px;border-radius:11px;border:1px solid var(--line,#252b3a);background:var(--panel2,var(--card2,#161a25));color:var(--tx,#f2f4f9);font:inherit}
  .lwg-r{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
  .lwg-r button{padding:6px 11px;font-size:12.5px}
  .lwg-r button[aria-checked="true"]{border-color:var(--pink,#ff4f9a);box-shadow:0 0 0 2px rgba(255,79,154,.25)}
  .lwg-go{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:10px}
  .lwg-k{display:flex;gap:8px;align-items:flex-start;font-size:12.5px;color:var(--mut,#8f99ad);margin-top:8px}
  .lwg-ideas{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px;margin-top:10px}
  .lwg-i{border:1px solid var(--line,#252b3a);border-radius:14px;background:var(--panel2,var(--card2,#161a25));padding:10px;min-width:0}
  .lwg-i img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:9px;background:var(--nd0,#05070b)}
  .lwg-i b{display:block;margin-top:6px;overflow-wrap:anywhere}
  .lwg-i .lw-n{margin-top:2px}
  .lwg-i .lwg-r button{font-size:12px;padding:4px 9px}
  .lwg-cl{margin-top:8px;display:grid;gap:8px}
  .lwg-cl video{display:block;width:100%;aspect-ratio:16/9;border-radius:9px;background:var(--nd0,#05070b)}
  .lwg-st{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:12px;font-size:13px}
  .lwg-st input[type=number]{width:84px}
  .lwg-foot{font-size:12px;color:var(--mut,#8f99ad);margin-top:12px}`;
  let gstyle = null;

  function gtaCss() {
    if (gstyle) return;
    gstyle = document.createElement("style");
    gstyle.textContent = GTA_CSS;
    document.head.appendChild(gstyle);
  }

  function ideaCard(r) {
    const img = r.best ? `<img loading="lazy" alt="" src="/api/live/idea/${encodeURIComponent(r.key)}/c/${encodeURIComponent(r.best)}.jpg">` : "";
    return `<div class="lwg-i" data-key="${esc(r.key)}">${img}<b>${esc(r.title || r.key)}</b>`
      + `<div class="lw-n">${esc(I18N.list([tn("gta6.live.clips_n", r.clips_n), tn("gta6.live.streamers_n", r.streamers)]))}${r.game === "gta5" ? " · GTA 5" : ""}</div>`
      + `<div class="lwg-r"><button type="button" class="ghost" data-lwg-show="${esc(r.key)}">${th("gta6.live.show_clips")}</button>`
      + `<button type="button" class="ghost" data-lwg-pin="${esc(r.key)}" data-on="${r.pinned ? "0" : "1"}">${r.pinned ? th("gta6.live.unpin") : th("gta6.live.pin")}</button>`
      + `<button type="button" class="ghost" data-lwg-folder="${esc(r.key)}">${th("gta6.live.folder")}</button>`
      + `<button type="button" class="ghost" data-lwg-rm="${esc(r.key)}" data-title="${esc(r.title || r.key)}">${th("gta6.live.remove")}</button></div>`
      + `<div class="lwg-cl" hidden></div></div>`;
  }

  async function showClips(card, key) {
    const box = card.querySelector(".lwg-cl");
    if (!box.hidden) { box.hidden = true; return; }
    let v;
    try { v = await (await fetch(`/api/live/idea/${encodeURIComponent(key)}`)).json(); } catch (e) { v = null; }
    if (!v || !v.clips) { say(t("live.err.bad")); return; }
    const base = `/api/live/idea/${encodeURIComponent(key)}/c/`;
    box.innerHTML = v.clips.map(c => `<div><video controls preload="none" poster="${base}${esc(c.cid)}.jpg" src="${base}${esc(c.cid)}.mp4"></video>`
      + `<div class="lw-n">${esc(c.credit || "")}${c.wall ? " · " + esc(I18N.dateTime(Date.parse(c.wall))) : ""}${c.cue ? " · " + esc(t("gta6.live.for_shot", { cue: c.cue })) : ""}</div>`
      + (c.said ? `<div class="lw-say">“${esc(String(c.said).slice(0, 140))}”</div>` : "")
      + `<a href="${base}${esc(c.cid)}.mp4?dl=1" download><button type="button" class="ghost">${th("live.btn.download")}</button></a></div>`).join("")
      || `<div class="lw-n">${th("gta6.live.no_clips")}</div>`;
    box.hidden = false;
  }

  function paintGta(g, d) {
    const L = d.launch || {};
    const six = g.el.querySelector('[data-g="gta6"]');
    if (six) {
      six.disabled = !L.launched;
      six.title = L.launched ? "" : t("gta6.live.not_out", { date: L.date ? I18N.date(Date.parse(L.date + "T12:00:00")) : "?" });
      if (!L.launched && g.game === "gta6") { g.game = "gta5"; }
      g.el.querySelectorAll("[data-g]").forEach(b => b.setAttribute("aria-checked", b.dataset.g === g.game ? "true" : "false"));
    }
    // launched = the GTA 6 tools' gates (open since 2026-11-17 14:45 UTC, before the game is out), out = the release itself:
    // closed -> the GTA 5 rehearsal line; open before the release -> the open-now line with the release day; out -> no line
    const day = { date: L.date ? I18N.date(Date.parse(L.date + "T12:00:00")) : "?" };
    g.el.querySelector(".lwg-launch").textContent = !L.launched ? t("gta6.live.rehearse", day) : L.out ? "" : t("gta6.live.open_now", day);
    const gb = ((d.gb_hour || {})["1080p60"] || 3.2) * 1e9;
    g.el.querySelector(".lwg-keepl").textContent = t("gta6.live.keep_all", { size: I18N.bytes(gb) });
    const m = d.memory || { ideas: [], usage: {} };
    const ih = (m.ideas || []).map(ideaCard).join("");
    const host = g.el.querySelector(".lwg-ideas");
    if (host.dataset.h !== ih) {
      const open = [...host.querySelectorAll(".lwg-cl:not([hidden])")].length;
      if (!open) { host.innerHTML = ih || `<div class="lw-n">${th("gta6.live.no_ideas")}</div>`; host.dataset.h = ih; }
    }
    const u = m.usage || {};
    const cap = g.el.querySelector(".lwg-cap"), per = g.el.querySelector(".lwg-per");
    if (document.activeElement !== cap) cap.value = m.cap_ideas || 12;
    if (document.activeElement !== per) per.value = m.clips_per_idea || 10;
    g.el.querySelector(".lwg-gb").textContent = t("gta6.live.cap_gb", { size: I18N.bytes((u.gb_cap || 0) * 1e9) });
    g.el.querySelector(".lwg-free").textContent = t("gta6.live.free", { free: I18N.bytes((d.free_gb || 0) * 1e9), floor: I18N.bytes((d.floor_gb || 6) * 1e9) });
    const full = g.el.querySelector(".lwg-full");   // under the memory's floor no new clip is filed - and nothing saved is deleted for it
    full.hidden = !m.full;
    full.textContent = m.full ? t("gta6.live.mem_full", { size: I18N.bytes((m.floor_gb || 8) * 1e9) }) : "";
    const recs = (d.watches || []).reduce((a, w) => a + (w.code !== "ended" || !w.removed ? (w.mb || 0) : 0), 0);
    g.el.querySelector(".lwg-recs").textContent = t("gta6.live.recordings", { size: I18N.bytes(recs * 1e6) });
    // the GTA line under each watch row: the game check + whether Claude listens
    (d.watches || []).forEach(w => {
      const row = g.el.querySelector(`.lw-w[data-slug="${CSS.escape(w.slug)}"]`);
      if (!row || !LIVE.includes(w.code)) return;
      let x = row.querySelector(".lwg-line");
      if (!x) { x = document.createElement("div"); x.classList.add("lw-n", "lwg-line"); row.querySelector(".lw-h").after(x); }
      const n = w.ideas_note;   // the brain's game check: a code (+ the Twitch category, a game's own name - shown as Twitch writes it)
      let game = "";
      if (n && n.code === "ok") game = t("gta6.live.game_ok", { game: n.cat || "" });
      else if (n && n.code === "ok_unconfirmed") game = t("gta6.live.game_unconfirmed");
      else if (n && n.code === "category") game = t("gta6.live.not_gta", { category: n.cat || "?" });
      else if (n && n.code === "prelaunch") game = t("gta6.live.rehearse", { date: L.date ? I18N.date(Date.parse(L.date + "T12:00:00")) : "?" });
      else if (n) game = t("gta6.live.title_no");
      const br = (w.brain || {}).mode;
      const listen = br === "full" ? t("gta6.live.listen_yes") : br === "light" ? t("gta6.live.listen_partly") : t("gta6.live.listen_no");
      x.textContent = [game, listen].filter(Boolean).join(" · ");
    });
  }

  async function gtaClick(g, ev) {
    const b = ev.target.closest("button");
    if (!b || !g.el.contains(b)) return;
    if (b.dataset.r) { g.rights = b.dataset.r; g.el.querySelectorAll("[data-r]").forEach(x => x.setAttribute("aria-checked", x === b ? "true" : "false")); return; }
    if (b.dataset.g) { if (!b.disabled) { g.game = b.dataset.g; g.el.querySelectorAll("[data-g]").forEach(x => x.setAttribute("aria-checked", x === b ? "true" : "false")); } return; }
    if (b.classList.contains("lwg-start")) {
      const ch = g.el.querySelector(".lwg-ch").value.trim();
      if (!ch) { say((ytOn ? t("live.err.empty_yt") : t("live.err.empty"))); return; }
      if (!g.rights) { say(t("live.err.need_rights")); return; }
      b.disabled = true;
      const j = await post("/api/live/start", { channel: ch, rights: g.rights, game: g.game, keep_all: g.el.querySelector(".lwg-keep").checked });
      b.disabled = false;
      if (j.error) { say(errText(j)); return; }
      g.el.querySelector(".lwg-ch").value = "";
      refresh();
      return;
    }
    const key = b.dataset.lwgShow || b.dataset.lwgPin || b.dataset.lwgFolder || b.dataset.lwgRm;
    if (!key) return;
    if (b.dataset.lwgShow) { showClips(b.closest(".lwg-i"), key); return; }
    if (b.dataset.lwgPin) { const j = await post(`/api/live/idea/${encodeURIComponent(key)}/pin`, { on: b.dataset.on === "1" }); if (j.error) say(errText(j)); }
    if (b.dataset.lwgFolder) { const j = await post(`/api/live/idea/${encodeURIComponent(key)}/show`); if (j.error) say(errText(j)); }
    if (b.dataset.lwgRm) {
      if (!await ask(t("gta6.live.ask_remove", { title: b.dataset.title }), { ok: t("gta6.live.remove"), danger: true })) return;
      const j = await post(`/api/live/idea/${encodeURIComponent(key)}`, {}, "DELETE");
      if (j.error) say(errText(j));
    }
    g.el.querySelector(".lwg-ideas").dataset.h = "";
    refresh();
  }

  async function setCap(g) {
    const cap = parseInt(g.el.querySelector(".lwg-cap").value, 10), per = parseInt(g.el.querySelector(".lwg-per").value, 10);
    if (!(cap >= 3 && cap <= 100) || !(per >= 3 && per <= 30)) { say(t("gta6.live.cap_range")); return; }
    let j = await post("/api/live/memory", { cap_ideas: cap, clips_per_idea: per });
    if (j.ask && j.ask.length) {
      if (!await ask(tn("gta6.live.ask_cap", j.ask.length, { ideas: I18N.list(j.ask.slice(0, 5)) }), { ok: t("gta6.live.ask_cap_ok"), danger: true })) { refresh(); return; }
      j = await post("/api/live/memory", { cap_ideas: cap, clips_per_idea: per, confirm: true });
    }
    if (j.error) say(errText(j));
    g.el.querySelector(".lwg-ideas").dataset.h = "";
    refresh();
  }

  function mountGta(el) {
    if (typeof el === "string") el = document.querySelector(el);
    if (!el) return null;
    css(); gtaCss();
    el.innerHTML = `<section class="lwh"></section>`   // (Live now - the livestream hunter - first: mountHunt below)
      + `<div class="lwg-add"><div><label class="lw-n lw-ytlab" for="lwgCh">${(ytOn ? th("lw.yt.channel_label") : th("gta6.live.channel"))}</label><input type="text" id="lwgCh" class="lwg-ch lw-ytph" maxlength="120" placeholder="${esc(ytOn ? t("lw.yt.channel_ph") : t("idx.live.channel_ph"))}"><div class="lw-n lw-ytsoon"${ytOn ? " hidden" : ""}>${th("lw.yt.soon")}</div></div>`
      + `<div><div class="lw-n">${th("gta6.live.game")}</div><div class="lwg-r" role="radiogroup" aria-label="${esc(t("gta6.live.game"))}"><button type="button" class="ghost" role="radio" aria-checked="false" data-g="gta6">GTA 6</button><button type="button" class="ghost" role="radio" aria-checked="false" data-g="gta5">${th("gta6.live.gta5")}</button></div><div class="lw-n lwg-launch"></div></div></div>`
      + `<div class="lw-n" style="margin-top:8px">${th("idx.live.whose")}</div><div class="lwg-r" role="radiogroup" aria-label="${esc(t("idx.live.whose"))}"><button type="button" class="ghost" role="radio" aria-checked="false" data-r="own">${th("idx.live.r_own")}</button><button type="button" class="ghost" role="radio" aria-checked="false" data-r="client">${th("idx.live.r_client")}</button><button type="button" class="ghost" role="radio" aria-checked="false" data-r="program">${th("idx.live.r_program")}</button></div>`
      + `<label class="lwg-k"><input type="checkbox" class="lwg-keep"><span class="lwg-keepl"></span></label>`
      + `<div class="lwg-go"><button type="button" class="go primary lwg-start">${th("gta6.live.start")}</button><span class="lw-n lw-ytro">${(ytOn ? th("idx.live.ro_yt") : th("idx.live.ro"))}</span></div>`
      + `<div class="lwg-rows"></div>`
      + `<h5 style="margin:18px 0 0">${th("gta6.live.ideas_title")}</h5><div class="lw-n">${th("gta6.live.ideas_sub")}</div><div class="lwg-ideas"></div>`
      + `<div class="lwg-st"><label>${th("gta6.live.keep_n")} <input type="number" min="3" max="100" class="lwg-cap"></label><span class="lwg-gb"></span>`
      + `<details><summary class="lw-n">${th("gta6.live.per_title")}</summary><label class="lw-n">${th("gta6.live.per")} <input type="number" min="3" max="30" class="lwg-per"></label></details>`
      + `<button type="button" class="ghost lwg-save">${th("gta6.live.save")}</button></div>`
      + `<div class="lw-n lwg-recs"></div><div class="lw-n lwg-free"></div><div class="lw-warn lwg-full" role="status" hidden></div>`
      + `<div class="lwg-foot">${th("gta6.live.rights")} ${th("gta6.live.credits")}</div>`;
    const g = { el, game: "gta6", rights: "" };
    el.addEventListener("click", ev => { if (ev.target.closest(".lwg-save")) { setCap(g); return; } gtaClick(g, ev); });
    const x = mount(el.querySelector(".lwg-rows"), { ctx: "gta6", moments: 6, onData: d => paintGta(g, d), empty: () => th("gta6.live.no_watch") });
    mountHunt(el.querySelector("section.lwh"), { ctx: "gta6", game: () => g.game, keepAll: () => !!(el.querySelector(".lwg-keep") || {}).checked,
                                                onFarm: () => { el.querySelector(".lwg-ideas").dataset.h = ""; } });
    return x;
  }

  /* ---------------------------------------------------------------- Live now = the livestream hunter (studio/livehunt.py): which
     streamers of the member's list are live right now, ranked by chat speed, growth, fit with their video ideas, a fresh start and
     the language. No Twitch app and no login: no viewer counts, only the streamers on the list (the shared GTA 6 list + their own
     additions + the ones they farmed). It runs ONLY while this block is displayed (getClientRects - its tab / pane shown): GET
     /api/livehunt every 30 s with the page visible (5 s during the first round), every 60 s hidden; POST /api/livehunt/on every 60 s;
     list=1 only while the list editor is open; nothing at all while the block is not on screen (the hunter idles 150 s later).
       LiveWatch.mountHunt(el, {ctx: "gta6" | "clip", max, onPick(login, rights), game(), keepAll(), onFarm()})
     GTA card: Farm it = POST /api/live/start {via: "hunt"} (Not sure: "Whose stream is it?" first, saved as the member's mark);
     the Stream tab: "Watch it live" -> onPick fills the Watch live form. Its own data-lwh-* attributes and .lwh-* classes only
     (mountGta's click handler acts on data-r / data-g / .lwg-start / data-lwg-* buttons and paintGta on .lw-w rows). */
  const HUNT_CSS = `
  .lwh{border:1px solid var(--line,#252b3a);border-radius:14px;background:var(--panel,var(--card,#10131b));padding:12px 14px;margin-bottom:14px}
  .lwh-h{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
  .lwh-h h5{margin:0;font-size:15px}
  .lwh-st{color:var(--mut,#8f99ad);font-size:12.5px;flex:1 1 240px;min-width:0}
  .lwh-h .lwh-check{margin-inline-start:auto;padding:5px 11px;font-size:12.5px}
  .lwh-n{color:var(--mut,#8f99ad);font-size:12.5px;margin-top:4px}
  .lwh-warn{color:var(--acc,#ffd23f);font-size:12.5px;margin-top:4px}
  .lwh-f{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin-top:10px;font-size:12.5px;color:var(--mut,#8f99ad)}
  .lwh-f label{display:inline-flex;gap:6px;align-items:center}
  .lwh-f select,.lwh-act select,.lwh-li select,.lwh-add input{padding:5px 8px;border-radius:9px;border:1px solid var(--line,#252b3a);background:var(--panel2,var(--card2,#161a25));color:var(--tx,#f2f4f9);font:inherit;font-size:12.5px}
  .lwh-rows{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:10px}
  .lwh-row{display:grid;grid-template-columns:160px minmax(0,1fr) auto;gap:12px;align-items:start;border:1px solid var(--line,#252b3a);background:var(--panel2,var(--card2,#161a25));border-radius:12px;padding:10px;text-align:start}
  @media(max-width:700px){.lwh-row{grid-template-columns:120px minmax(0,1fr)}.lwh-act{grid-column:1/-1}}
  .lwh-row>div{min-width:0}
  .lwh-pic{position:relative;display:block;aspect-ratio:16/9;border-radius:8px;background:var(--nd0,#05070b);overflow:hidden}
  .lwh-pic img{display:block;width:100%;height:100%;object-fit:cover}
  .lwh-pic .lw-dot{position:absolute;inset-inline-start:6px;inset-block-start:6px}
  .lwh-l1{display:flex;gap:6px;flex-wrap:wrap;align-items:baseline}
  .lwh-l1 a{font-weight:700;color:var(--tx,#f2f4f9);text-decoration:none;overflow-wrap:anywhere}
  .lwh-badge{font-size:10.5px;padding:0 6px;border-radius:6px;border:1px solid var(--line,#252b3a);color:var(--mut,#8f99ad)}
  .lwh-cat{font-size:12px;color:var(--mut,#8f99ad)}
  .lwh-title{font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:3px;color:var(--tx,#f2f4f9)}
  .lwh-stats{font-size:12px;color:var(--mut,#8f99ad);margin-top:3px}
  .lwh-up{color:var(--ok,#2ee59d)}.lwh-down,.lwh-flat{color:var(--mut,#8f99ad)}
  .lwh-chips{display:flex;flex-wrap:wrap;gap:4px;margin-top:5px}
  .lwh-chip{font-size:11px;padding:1px 7px;border-radius:999px;border:1px solid var(--line,#252b3a);color:var(--tx,#f2f4f9)}
  .lwh-act{display:flex;flex-direction:column;gap:6px;align-items:stretch;min-width:150px}
  .lwh-act button{padding:6px 12px;font-size:13px}
  .lwh-pill{display:inline-block;text-align:center;font-size:12.5px;padding:5px 10px;border-radius:999px;border:1px solid var(--err,#ff6b6b);color:var(--tx,#f2f4f9)}
  .lwh-act select.lwh-s-allows{border-color:var(--ok,#2ee59d)}.lwh-act select.lwh-s-no{border-color:var(--err,#ff6b6b)}
  .lwh-why{font-size:11.5px;color:var(--mut,#8f99ad)}
  .lwh-ask{grid-column:1/-1;border-block-start:1px solid var(--line,#252b3a);padding-block-start:8px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
  .lwh-ask button{padding:5px 10px;font-size:12.5px}
  .lwh-ask button[aria-checked="true"]{border-color:var(--pink,#ff4f9a);box-shadow:0 0 0 2px rgba(255,79,154,.25)}
  .lwh-grey{opacity:.55}
  .lwh-more{margin-top:8px;padding:5px 11px;font-size:12.5px}
  .lwh-fold summary,.lwh-ls summary{cursor:pointer;font-size:12.5px;color:var(--mut,#8f99ad);margin-top:8px}
  .lwh-ls summary{font-size:13px;color:var(--tx,#f2f4f9)}
  .lwh-add{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
  .lwh-add input{flex:1 1 220px;min-width:0;padding:8px 10px}
  .lwh-li{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:6px 0;border-block-end:1px solid var(--line,#252b3a);font-size:12.5px}
  .lwh-li a{color:var(--tx,#f2f4f9);font-weight:600}
  .lwh-li button{padding:3px 9px;font-size:12px;margin-inline-start:auto}
  .lwh-sr{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}`;
  let hstyle = null;
  const hInst = [];
  const HLANGS = ["en", "es", "pt", "fr", "de", "it", "ru", "ja", "ko", "ar", "tr", "pl", "nl", "other"];
  let ytOn = false;   // YouTube Live unlocked (studio.livesrc.yt_unlocked: the owner's switch after the real live test, or a tester's) - the server's answers say it

  function setYt(on) {   // every live card of the page: locked = the "YouTube - coming soon" lines; unlocked = the channel labels / placeholders name YouTube too
    ytOn = !!on;
    document.querySelectorAll(".lw-ytsoon").forEach(e => { e.hidden = ytOn; });
    if (!ytOn) return;
    document.querySelectorAll("input.lw-ytph").forEach(i => { i.placeholder = t("lw.yt.channel_ph"); });
    document.querySelectorAll(".lw-ytlab").forEach(e => { e.textContent = t("lw.yt.channel_label"); });
    document.querySelectorAll(".lw-ytro").forEach(e => {   // the logged-out viewer line names YouTube + Google too (a re-translation keeps it)
      e.textContent = t("idx.live.ro_yt");
      if (e.hasAttribute("data-i18n")) e.setAttribute("data-i18n", "idx.live.ro_yt");
    });
  }

  function huntCss() {
    if (hstyle) return;
    hstyle = document.createElement("style");
    hstyle.textContent = HUNT_CSS;
    document.head.appendChild(hstyle);
  }

  function langLabel(c) {
    if (c === "other") return t("lw.hunt.lang_other");
    if (!c || c === "unknown") return t("lw.hunt.lang_unknown");
    return I18N.langName(c);
  }

  function huntErr(j) {   // the hunter's own codes in the member's language, else the watcher's live.err.<code>
    const c = j && j.code;
    if (c === "full") return t("lw.hunt.list.full", { max: j.max || 60 });
    if (c === "already") return t("lw.hunt.err.already", { name: j.name || "" });
    if (c === "too_soon") return t("lw.hunt.err.too_soon");
    if (c === "hunt_no") return t("lw.hunt.off.no");
    return errText(j);
  }

  function hChip(c) {
    if (c.k === "idea") return t("lw.hunt.why.idea", { idea: c.idea || "" });
    if (c.k === "angle") return t("lw.hunt.why.angle", { words: I18N.list(c.words || []) });
    if (c.k === "rising") return t("lw.hunt.why.rising", { x: I18N.num(c.x, { maximumFractionDigits: 1 }) });
    if (c.k === "fresh") return t("lw.hunt.row.started", { ago: I18N.ago(c.since) });
    if (c.k === "chat") return t("lw.hunt.why.chat");
    if (c.k === "crowd") return t("lw.hunt.why.crowd");
    if (c.k === "lang") return t("lw.hunt.why.lang", { lang: langLabel(c.lang) });
    if (c.k === "farmed") return t("lw.hunt.why.farmed");
    if (c.k === "allows") return t("lw.hunt.why.allows");
    return "";
  }

  function hStats(r) {   // whole phrases joined with " · " (HTML: the trend arrow + its visually hidden word)
    const bits = [];
    if (r.since) bits.push(esc(r.start_seen ? t("lw.hunt.row.started", { ago: I18N.ago(r.since) }) : t("lw.hunt.row.since", { time: I18N.time(r.since) })));
    if ((r.chat === "ok" || r.chat === "farming") && r.cpm != null) {
      let arrow = "";
      if (r.chat === "ok" && r.trend === "up") arrow = ` <span class="lwh-up" aria-hidden="true">↑</span><span class="lwh-sr">${th("lw.hunt.row.trend_up")}</span>`;
      else if (r.chat === "ok" && r.trend === "down") arrow = ` <span class="lwh-down" aria-hidden="true">↓</span><span class="lwh-sr">${th("lw.hunt.row.trend_down")}</span>`;
      else if (r.chat === "ok" && r.trend === "flat") arrow = ` <span class="lwh-flat" aria-hidden="true">→</span><span class="lwh-sr">${th("lw.hunt.row.trend_flat")}</span>`;
      bits.push(esc(tn("lw.hunt.row.cpm", Math.round(r.cpm))) + arrow);
      if (r.chatters != null) bits.push(esc(tn("lw.hunt.row.chatters", r.chatters)));
    } else if (r.chat === "off") bits.push(th("lw.hunt.row.chat_off"));
    else if (r.chat === "measuring") bits.push(th("lw.hunt.row.measuring"));
    return bits.join(" · ");
  }

  function stanceSel(login, stance, extra) {
    const s = stance === "allows" || stance === "no" ? stance : "unknown";
    return `<select data-lwh-stance="${esc(login)}" class="lwh-s-${s}" title="${esc(t("lw.hunt.stance.hint"))}" aria-label="${esc(t("lw.hunt.stance.label"))}"${extra || ""}>`
      + `<option value="allows"${s === "allows" ? " selected" : ""}>${th("lw.hunt.stance.allows")}</option>`
      + `<option value="no"${s === "no" ? " selected" : ""}>${th("lw.hunt.stance.no")}</option>`
      + `<option value="unknown"${s === "unknown" ? " selected" : ""}>${th("lw.hunt.stance.unknown")}</option></select>`;
  }

  function hAct(x, r) {
    const d = x.d || {};
    if (r.farming) return `<span class="lwh-pill">${th("lw.hunt.btn.farming")}</span>`;
    const src = r.stance_src && String(r.stance_src).startsWith("https://") ? `<a class="lwh-why" href="${esc(r.stance_src)}" target="_blank" rel="noopener noreferrer">${th("lw.hunt.stance.src")}</a>` : "";
    let why = "";
    if (x.opts.ctx !== "clip") {   // the GTA card starts the watch itself: the watcher's limits, said before the click
      if (!(d.ready || {}).ok) why = t("live.err.setup");
      else if ((d.live_watches || 0) >= (d.max || 6)) why = t("live.err.max_watches");
      else if (d.free_gb != null && d.free_gb < (d.start_gb || 10)) why = t("live.err.disk");
    }
    if (r.stance === "no") why = t("lw.hunt.off.no");
    const label = x.opts.ctx === "clip" ? th("lw.hunt.btn.watch") : th("lw.hunt.btn.farm");
    return `<span class="lwh-why">${th("lw.hunt.stance.label")}</span>${stanceSel(r.login, r.stance)}${src}`
      + `<button type="button" class="primary" data-lwh-farm="${esc(r.login)}"${why ? " disabled" : ""}>${label}</button>`
      + (why ? `<div class="lwh-why">${esc(why)}</div>` : "");
  }

  function hAsk(x, r) {   // "Whose stream is it?" before the first Farm it of a streamer the member has not marked
    const rb = (v, label) => `<button type="button" class="ghost" role="radio" aria-checked="${x.askR === v ? "true" : "false"}" data-lwh-r="${v}">${label}</button>`;
    return `<div class="lwh-ask" role="radiogroup" aria-label="${esc(t("idx.live.whose"))}"><span class="lwh-why">${th("idx.live.whose")}</span>`
      + rb("own", th("idx.live.r_own")) + rb("client", th("idx.live.r_client")) + rb("program", th("idx.live.r_program"))
      + `<button type="button" class="ghost" data-lwh-no="${esc(r.login)}">${th("lw.hunt.ask.no")}</button>`
      + `<button type="button" class="primary" data-lwh-go="${esc(r.login)}">${th("lw.hunt.ask.go")}</button></div>`;
  }

  function hRow(x, r) {
    const d = x.d || {};   // greyed: the hunter idle, the picture host backing off, the last round failed (its last known state), a row from before this run (stale), a row waiting for its stream id
    const grey = !d.running || (d.status || {}).cdn === "backoff" || !!d.fail || !!r.stale || !!r.wait;
    const name = r.display || r.login;
    const pic = r.preview ? `<img src="${esc(r.preview)}" width="160" height="90" alt="" loading="lazy">` : "";
    const l1 = `<div class="lwh-l1"><a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(name)}</a>`
      + (r.site === "youtube" ? `<span class="lwh-badge">${th("lw.hunt.site.youtube")}</span>` : "")
      + (r.lang && r.lang !== "unknown" ? `<span class="lwh-badge">${esc(String(r.lang).toUpperCase())}</span>` : "")
      + (r.category ? `<span class="lwh-cat">${esc(r.category)}</span>` : "") + `</div>`;
    const l2 = `<div class="lwh-title"${r.title ? ` title="${esc(r.title)}"` : ""}>${r.title ? esc(r.title) : th("lw.hunt.row.no_title")}</div>`;
    const chips = (r.chips || []).map(c => { const s = hChip(c); return s ? `<span class="lwh-chip">${esc(s)}</span>` : ""; }).join("");
    return `<li class="lwh-row${grey ? " lwh-grey" : ""}" data-lwh-login="${esc(r.login)}">`
      + `<a class="lwh-pic" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer" aria-label="${esc((r.site === "youtube" ? t("lw.hunt.row.open_yt", { name }) : t("lw.hunt.row.open", { name })))}">${pic}<span class="lw-dot on"></span></a>`
      + `<div>${l1}${l2}<div class="lwh-stats">${hStats(r)}</div>${chips ? `<div class="lwh-chips">${chips}</div>` : ""}</div>`
      + `<div class="lwh-act">${hAct(x, r)}</div>${x.ask === r.login ? hAsk(x, r) : ""}</li>`;
  }

  function hListLines(x) {
    const L = ((x.d || {}).list) || [];
    return L.map(s => {
      const src = s.source === "seed" ? th("lw.hunt.list.src_seed") : s.source === "mine" ? th("lw.hunt.list.src_mine") : th("lw.hunt.list.src_farmed");
      const codes = HLANGS.includes(s.lang) || !s.lang || s.lang === "unknown" ? HLANGS : [s.lang, ...HLANGS];
      const opts = (s.lang && s.lang !== "unknown" ? "" : `<option value="unknown" selected>${esc(langLabel("unknown"))}</option>`)
        + codes.map(c => `<option value="${esc(c)}"${c === s.lang ? " selected" : ""}>${esc(langLabel(c))}</option>`).join("");
      const btn = s.hidden ? `<button type="button" class="ghost" data-lwh-show="${esc(s.login)}">${th("lw.hunt.list.show")}</button>`
        : `<button type="button" class="ghost" data-lwh-rm="${esc(s.login)}">${s.source === "mine" ? th("lw.hunt.list.remove") : th("lw.hunt.list.hide")}</button>`;
      return `<div class="lwh-li${s.hidden ? " lwh-grey" : ""}"><a href="${esc(s.url || "https://www.twitch.tv/" + encodeURIComponent(s.login))}" target="_blank" rel="noopener noreferrer">${esc(s.display || s.login)}</a>`
        + (s.site === "youtube" ? `<span class="lwh-badge">${th("lw.hunt.site.youtube")}</span>` : "")
        + `<span class="lwh-badge">${src}</span>${s.seen_live ? "" : `<span class="lwh-why">${th("lw.hunt.row.not_seen")}</span>`}`
        + `<select data-lwh-lang="${esc(s.login)}" aria-label="${esc(t("lw.hunt.list.lang"))}">${opts}</select>${stanceSel(s.login, s.stance)}${btn}</div>`;
    }).join("");
  }

  function hStatus(x, d) {   // the status line: the 48-hour rule's own words, the back-off, the last round failed, reopened (the last rows greyed until the first fresh result), checking, checked
    if (x.refused) return x.refused;
    if (!d.list_n) return "";
    const s = d.status || {}, rows = d.rows || [], last = d.round_end || d.round_at;
    if (s.cdn === "backoff") return t("lw.hunt.st.backoff", { time: I18N.time(s.cdn_until) });
    if (d.fail) {   // the last round could not check (an error, or every check of it failed): never "live now: 0 of N" - when it tries again
      const at = d.running ? (d.next_at || 0) : 0;
      return at * 1000 > Date.now() ? t("lw.hunt.st.failed", { time: I18N.time(at) }) : t("lw.hunt.st.failed_now");
    }
    if (d.running && last && rows.some(r => r.stale) && !rows.some(r => !r.stale && !r.farming)) return t("lw.hunt.st.paused", { time: I18N.time(last) });
    if (d.running && (d.first_round || !d.round_at || d.wait_n || (d.yt || {}).pending)) return tn("lw.hunt.st.checking", d.list_n);   // (wait_n: rows wait for their stream id; yt.pending: YouTube rows not read yet)
    if (!d.running && last) return t("lw.hunt.st.paused", { time: I18N.time(last) });
    if (d.round_at) return t("lw.hunt.st.checked", { time: I18N.time(d.round_at), live: d.live_n || 0, n: d.list_n });
    return tn("lw.hunt.st.checking", d.list_n);
  }

  function hEmpty(d, rows, nF) {   // the line under an empty list (HTML): the list is empty / hidden by the filters / the last check failed (never "nobody is live" then) / nobody is live
    if (!d.list_n) return (ytOn ? th("lw.hunt.empty.list_yt") : th("lw.hunt.empty.list"));
    if (!rows.length && nF.length) return esc(tn("lw.hunt.empty.filtered", nF.length));
    if (!rows.length && d.fail) return th("lw.hunt.empty.failed");
    if (!rows.length && d.round_at) return th("lw.hunt.empty.none");
    return "";
  }

  function hFold(other, nRows) {   // the folded live rows: another game (its category - or its title: RP, a mod, a leak), not allowing clipping, the filters
    const nGame = other.filter(o => o.gate === "game"), nNo = other.filter(o => o.gate === "stance"), nF = other.filter(o => o.gate === "lang" || o.gate === "allows");
    let fh = "";
    if (nGame.length) fh += `<details class="lwh-fold"><summary>${esc(tn("lw.hunt.other.game", nGame.length))}</summary>`
      + nGame.map(o => `<div class="lwh-n">${esc(o.display || o.login)} · ${esc(o.game_by === "category" && o.category ? t("lw.hunt.row.other_game", { category: o.category }) : t("gta6.live.title_no"))}</div>`).join("") + `</details>`;
    if (nNo.length) fh += `<div class="lwh-n">${esc(tn("lw.hunt.other.no", nNo.length))}</div>`;
    if (nF.length && nRows) fh += `<div class="lwh-n">${esc(tn("lw.hunt.empty.filtered", nF.length))}</div>`;
    return fh;
  }

  function hOnAnswer(x, j) {   // the heartbeat's answer: refused (the 48-hour rule) -> its own words in the status line, no fast polling
    const was = x.refused;
    x.refused = j && j.error && (j.state || {}).refused ? huntErr(j) : null;
    if (x.refused) { if (x.d) hPaint(x); else hLoad(x); return; }
    if (was && x.d) hPaint(x);
    if (!x.d || !x.d.running) setTimeout(() => hLoad(x), 1500);
  }

  function hPaint(x, force) {
    const d = x.d;
    if (!d) return;
    const el = x.el, s = d.status || {};
    const stEl = el.querySelector(".lwh-st");
    stEl.textContent = hStatus(x, d);
    stEl.title = d.fail && !x.refused ? String(d.fail.why || "") : "";   // (the failed check's own reason, as the hunter's log has it)
    const warns = [];
    if (s.meta === "paused") warns.push(t("lw.hunt.st.no_titles"));
    else if (s.meta === "setup") warns.push(t("live.err.setup"));
    if (s.chat === "down") warns.push(t("lw.hunt.st.chat_down"));
    if (s.yt === "busy") warns.push(t("lw.hunt.st.yt_busy", { time: I18N.time(s.yt_until) }));
    else if (s.yt === "backoff") warns.push(t("lw.hunt.st.yt_backoff", { time: I18N.time(s.yt_until) }));
    else if (s.yt === "setup" && s.meta !== "setup") warns.push(t("live.err.setup"));
    const yon = !!(d.yt || {}).on, ys = el.querySelector(".lwh-site"), lim = el.querySelector(".lwh-lim");
    if (ys) ys.hidden = !yon;
    if (lim) lim.textContent = (yon ? t("lw.hunt.limits_yt") : t("lw.hunt.limits"));
    const wh = warns.map(w => `<div class="lwh-warn">${esc(w)}</div>`).join("");
    const wEl = el.querySelector(".lwh-warns");
    if (wEl.dataset.h !== wh) { wEl.innerHTML = wh; wEl.dataset.h = wh; }
    const pre = el.querySelector(".lwh-pre"), L = d.launch || {};
    pre.hidden = x.opts.ctx === "clip" || !!L.launched || !L.date;
    if (!pre.hidden) pre.textContent = t("lw.hunt.st.prelaunch", { date: I18N.date(Date.parse(L.date + "T12:00:00")) });
    const set = d.settings || {};
    el.querySelectorAll("input[data-lwh-f]").forEach(i => { if (document.activeElement !== i) i.checked = !!set[i.dataset.lwhF]; });
    const ml = el.querySelector("select[data-lwh-mylang]");
    if (ml && document.activeElement !== ml && set.lang) ml.value = HLANGS.includes(set.lang) ? set.lang : "other";
    // the rows (in place: an open "Whose stream is it?" or a focused select is never redrawn)
    const rows = d.rows || [], max = x.opts.max || (x.opts.ctx === "clip" ? 5 : 6);
    const shown = x.more ? rows : rows.slice(0, max);
    const host = el.querySelector(".lwh-rows"), keep = {};
    shown.forEach((r, i) => {
      const h = hRow(x, r);
      let node = host.querySelector(`li[data-lwh-login="${CSS.escape(r.login)}"]`);
      const busy = node && force !== r.login && (x.ask === r.login || (document.activeElement && document.activeElement.tagName === "SELECT" && node.contains(document.activeElement)));
      if (!node) {
        const tmp = document.createElement("ul");
        tmp.innerHTML = h;
        node = tmp.firstElementChild;
        host.insertBefore(node, host.children[i] || null);
      } else if ((x.rowsH[r.login] !== h || force === r.login) && !busy) {
        node.outerHTML = h;
        node = host.querySelector(`li[data-lwh-login="${CSS.escape(r.login)}"]`);
      }
      if (host.children[i] !== node) host.insertBefore(node, host.children[i] || null);
      x.rowsH[r.login] = h;
      keep[r.login] = 1;
    });
    [...host.querySelectorAll("li[data-lwh-login]")].forEach(n => { if (!keep[n.dataset.lwhLogin]) { n.remove(); delete x.rowsH[n.dataset.lwhLogin]; } });
    const other = d.other || [];
    const nF = other.filter(o => o.gate === "lang" || o.gate === "allows");
    el.querySelector(".lwh-empty").innerHTML = hEmpty(d, rows, nF);
    const mw = el.querySelector(".lwh-morew");
    const mh = rows.length > max ? `<button type="button" class="ghost lwh-more" data-lwh-more="1">${x.more ? th("lw.hunt.btn.less") : esc(tn("lw.hunt.btn.more", rows.length - max))}</button>` : "";
    if (mw.dataset.h !== mh) { mw.innerHTML = mh; mw.dataset.h = mh; }
    const fh = hFold(other, rows.length);
    const fEl = el.querySelector(".lwh-fold-w");
    if (fEl.dataset.h !== fh && !fEl.querySelector("details[open]")) { fEl.innerHTML = fh; fEl.dataset.h = fh; }
    el.querySelector(".lwh-ls summary").textContent = t("lw.hunt.list.title", { n: d.list_n || 0 });
    if (x.listOpen && d.list) {
      const lines = el.querySelector(".lwh-lines"), lh = hListLines(x);
      if (lines.dataset.h !== lh && !lines.contains(document.activeElement)) { lines.innerHTML = lh; lines.dataset.h = lh; }
    }
  }

  async function hLoad(x, force) {   // force: that row is drawn again even while busy (its inline choice just closed)
    try {
      const r = await fetch(`/api/livehunt?ctx=${encodeURIComponent(x.opts.ctx || "gta6")}${x.listOpen ? "&list=1" : ""}`);
      const d = await r.json();
      if (d && d.ok) { if (d.yt) setYt(!!d.yt.on); x.d = d; hPaint(x, force); }
      return d;
    } catch (e) { return null; }   // (the last rows stay)
  }

  function hTick(x) {
    clearTimeout(x.timer);
    const shown = x.el.getClientRects().length > 0, now = Date.now();
    if (shown) {
      if (now - x.onAt >= 60000) {
        x.onAt = now;
        post("/api/livehunt/on", { ctx: x.opts.ctx || "gta6" }).then(j => hOnAnswer(x, j));
      }
      const fast = !x.refused && x.d && x.d.running && (x.d.first_round || !x.d.round_at || !!(x.d.yt || {}).pending);
      const every = document.visibilityState === "hidden" ? 60000 : fast ? 5000 : 30000;
      if (now - x.getAt >= every) { x.getAt = now; hLoad(x); }
    } else {
      x.onAt = 0;
      x.getAt = 0;
    }
    x.timer = setTimeout(() => hTick(x), 5000);
  }

  function hChan(x, login) {   // what Farm it / Watch it live sends: a YouTube row's channel link (its /live page - the watcher records the YouTube source), else the Twitch login
    const r = (((x.d || {}).rows) || []).find(v => v.login === login);
    return (r && r.site === "youtube" && r.channel) || login;
  }

  async function hStart(x, login, rights) {
    const o = x.opts;
    const j = await post("/api/live/start", { channel: hChan(x, login), rights, game: o.game ? o.game() : "gta6", keep_all: o.keepAll ? !!o.keepAll() : false, via: "hunt" });
    if (j.error) { say(huntErr(j)); hLoad(x, login); return; }
    if (o.onFarm) try { o.onFarm(j); } catch (e) { /* the card's own extra never stops the hunter */ }
    refresh();
    hLoad(x, login);
  }

  async function hClick(x, ev) {
    const b = ev.target.closest("button");
    if (!b || !x.el.contains(b) || b.disabled) return;
    const ds = b.dataset, rows = (x.d || {}).rows || [];
    if (ds.lwhCheck) {
      b.disabled = true;
      const j = await post("/api/livehunt/check", { ctx: x.opts.ctx || "gta6" });
      b.disabled = false;
      if (j.error) say(huntErr(j));
      x.getAt = 0;
      setTimeout(() => hLoad(x), 1500);
    } else if (ds.lwhFarm) {
      const r = rows.find(v => v.login === ds.lwhFarm);
      if (!r) return;
      if (x.opts.ctx === "clip") { if (x.opts.onPick) x.opts.onPick(hChan(x, r.login), r.stance === "allows" && r.stance_src === "member" ? r.rights : null); return; }
      if (r.stance === "allows" && r.stance_src === "member") { b.disabled = true; await hStart(x, r.login, r.rights || "program"); return; }
      x.ask = r.login;
      x.askR = r.stance === "allows" ? "program" : null;   // (a cited "allows" preselects the clipping program)
      hPaint(x, r.login);
    } else if (ds.lwhR) {
      x.askR = ds.lwhR;
      b.closest(".lwh-ask").querySelectorAll("[data-lwh-r]").forEach(k => k.setAttribute("aria-checked", k === b ? "true" : "false"));
    } else if (ds.lwhNo) {
      const login = ds.lwhNo;
      x.ask = x.askR = null;
      const j = await post(`/api/livehunt/s/${encodeURIComponent(login)}/mark`, { stance: "no" });
      if (j.error) say(huntErr(j));
      hLoad(x, login);
    } else if (ds.lwhGo) {
      if (!x.askR) { say(t("live.err.need_rights")); return; }
      const login = ds.lwhGo, rights = x.askR;
      b.disabled = true;
      const j = await post(`/api/livehunt/s/${encodeURIComponent(login)}/mark`, { stance: "allows", rights });
      if (j.error) { b.disabled = false; say(huntErr(j)); return; }
      x.ask = x.askR = null;
      await hStart(x, login, rights);
    } else if (ds.lwhMore) {
      x.more = !x.more;
      hPaint(x);
    } else if (ds.lwhAdd) {
      hAdd(x);
    } else if (ds.lwhRm || ds.lwhShow) {
      const login = ds.lwhRm || ds.lwhShow;
      b.disabled = true;
      const j = ds.lwhRm ? await post(`/api/livehunt/s/${encodeURIComponent(login)}`, {}, "DELETE") : await post(`/api/livehunt/s/${encodeURIComponent(login)}/show`);
      if (j.error) say(huntErr(j));
      hLoad(x);
    }
  }

  async function hAdd(x) {
    const i = x.el.querySelector(".lwh-add input"), v = i.value.trim();
    if (!v) { say(t("live.err.empty")); return; }
    const ys = x.el.querySelector(".lwh-site");   // (YouTube picked: a bare name is a YouTube @handle - a link says its own site)
    const j = await post("/api/livehunt/add", { channel: v, lang: ((x.d || {}).settings || {}).lang, site: ys && !ys.hidden ? ys.value : undefined });
    if (j.error) { say(huntErr(j)); return; }
    i.value = "";
    say(t("lw.hunt.list.added", { name: j.login }));
    hLoad(x);
  }

  async function hChange(x, ev) {
    const e = ev.target;
    let j = null;
    if (e.matches("select[data-lwh-stance]")) j = await post(`/api/livehunt/s/${encodeURIComponent(e.dataset.lwhStance)}/mark`, { stance: e.value });
    else if (e.matches("select[data-lwh-lang]")) { if (e.value === "unknown") return; j = await post(`/api/livehunt/s/${encodeURIComponent(e.dataset.lwhLang)}/mark`, { lang: e.value }); }
    else if (e.matches("input[data-lwh-f]")) j = await post("/api/livehunt/settings", { [e.dataset.lwhF]: e.checked });
    else if (e.matches("select[data-lwh-mylang]")) j = await post("/api/livehunt/settings", { lang: e.value });
    else return;
    if (j && j.error) say(huntErr(j));
    e.blur();
    hLoad(x);
  }

  function mountHunt(el, opts) {
    if (typeof el === "string") el = document.querySelector(el);
    if (!el) return null;
    css(); huntCss();
    el.classList.add("lwh");
    const o = opts || {}, gta = o.ctx !== "clip";
    el.innerHTML = `<div class="lwh-h"><h5>${th("lw.hunt.title")}</h5><span class="lwh-st" role="status" aria-live="polite"></span>`
      + `<button type="button" class="ghost lwh-check" data-lwh-check="1">${th("lw.hunt.btn.check")}</button></div>`
      + `<div class="lwh-n">${gta ? th("lw.hunt.sub_gta") : th("lw.hunt.sub_clip")} <span class="lwh-lim">${th("lw.hunt.limits")}</span></div>`
      + `<div class="lwh-warns"></div><div class="lwh-n lwh-pre" hidden></div>`
      + `<div class="lwh-f" role="group" aria-label="${esc(t("lw.hunt.f.group"))}">`
      + (gta ? `<label><input type="checkbox" data-lwh-f="gta_only"> ${th("lw.hunt.f.gta")}</label>` : "")
      + `<label>${th("lw.hunt.f.lang")} <select data-lwh-mylang="1">${HLANGS.map(c => `<option value="${c}">${esc(langLabel(c))}</option>`).join("")}</select></label>`
      + `<label><input type="checkbox" data-lwh-f="my_lang_only"> ${th("lw.hunt.f.lang_only")}</label>`
      + `<label><input type="checkbox" data-lwh-f="allows_only"> ${th("lw.hunt.f.allows")}</label></div>`
      + `<ul class="lwh-rows" aria-live="polite"></ul><div class="lwh-n lwh-empty"></div><div class="lwh-morew"></div><div class="lwh-fold-w"></div>`
      + `<details class="lwh-ls"><summary></summary><div class="lwh-add"><select class="lwh-site" aria-label="${esc(t("lw.hunt.site.label"))}" hidden>`
      + `<option value="twitch">${th("lw.hunt.site.twitch")}</option><option value="youtube">${th("lw.hunt.site.youtube")}</option></select>`
      + `<input type="text" class="lw-ytph" maxlength="120" placeholder="${esc(ytOn ? t("lw.yt.channel_ph") : t("idx.live.channel_ph"))}" aria-label="${esc(t("idx.live.channel_ph"))}">`
      + `<button type="button" class="ghost" data-lwh-add="1">${th("lw.hunt.list.add")}</button></div><div class="lwh-n lw-ytsoon"${ytOn ? " hidden" : ""}>${th("lw.yt.soon")}</div><div class="lwh-lines"></div></details>`
      + (gta ? `<div class="lwh-n">${th("gta6.live.rights")} ${th("gta6.live.credits")}</div>` : "");
    const x = { el, opts: o, d: null, rowsH: {}, more: false, ask: null, askR: null, listOpen: false, onAt: 0, getAt: 0, timer: null, refused: null };
    el.addEventListener("click", ev => hClick(x, ev));
    el.addEventListener("change", ev => hChange(x, ev));
    el.addEventListener("keydown", ev => { if (ev.key === "Enter" && ev.target.matches(".lwh-add input")) { ev.preventDefault(); hAdd(x); } });
    el.querySelector(".lwh-ls").addEventListener("toggle", ev => { x.listOpen = ev.target.open; if (x.listOpen) hLoad(x); });
    hInst.push(x);
    hTick(x);
    return x;
  }

  async function refresh() {
    for (const x of inst) { await load(x); schedule(x); }
  }

  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") refresh(); });
  G.LiveWatch = { mount, mountGta, mountHunt, refresh, stateLine, errText, post, ytOn: () => ytOn };
})(window);
