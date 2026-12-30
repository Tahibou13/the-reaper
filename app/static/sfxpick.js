// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* "Sound effects" choice on every request form (Style catalog, Clipping Farm podcast + stream, Shorts Studio, Stickman Studio,
   3D Doc Studio, Head Cast Studio, the Script Reaper's "Make the video", Channel Autopilot's setup).
   With sound effects (default, recommended) = today's pass: a real AI sound-design agent (Claude) goes through the video shot by shot
   and word by word and places every sound by hand. Without = voice + the style's music only, still mastered to -14 LUFS, faster.
   The choice is posted as sfx=on|off (form) / "sfx": true|false (JSON) and saved as options.sfx; a page from before it sends nothing
   = with (app/server.py _sfx). Under the choice: the honest extra time from GET /api/sound/estimate (studio.sounddesign.estimate:
   short videos timed on real agent runs, long ones a rough guess and worded so), updated when the length is known (an upload's
   duration, a script's words, the slider).
   Markup: <div class="sfxbox" data-k="<form key>" data-kind="long|short|clip|page" [data-bare="1"]></div>, mounted by SfxPick.init()
   (runs on load; call it again after drawing a new box). SfxPick.set(k, {kind, seconds (number | [numbers] | null), count, parallel,
   guess (true = the page only assumes that length: "a typical N-second clip"), noagent (true = no sound-design agent either way, e.g.
   an intro-only podcast request), note}) updates the estimate; SfxPick.value(k) -> true|false; SfxPick.add(formData, k);
   SfxPick.pick(k, bool) sets it (Autopilot's saved choice); SfxPick.duration(file) -> Promise<seconds | null>. Every page load starts
   on With (the default): a "Without" is never carried over to a later request by itself; a box drawn again on the same page keeps
   the choice made in it. */
(function () {
  const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const CSS = `
  .sfxp{margin-top:16px;border:1px solid var(--line,#252b3a);border-inline-start:3px solid var(--cyan,#3ad7ff);border-radius:12px;padding:12px 13px;background:var(--panel,#10131b)}
  .sfxp.bare{margin-top:0;border:0;padding:0;background:none}
  .sfxp .sfxh{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 10px}
  .sfxp .sfxh b{font-size:14.5px}.sfxp .sfxh span{font-size:12px;color:var(--mut,#8f99ad)}
  .sfxp .sfxo{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:8px}.sfxp.bare .sfxo{margin-top:0}
  @media(max-width:480px){.sfxp .sfxo{grid-template-columns:1fr}}
  .sfxp .sfxo button{display:block;width:100%;min-width:0;text-align:start;background:var(--panel2,#161a25);border:2px solid var(--line,#252b3a);color:var(--tx,#f2f4f9);
    border-radius:11px;padding:9px 11px;margin:0;font:inherit;font-weight:400;cursor:pointer;line-height:1.3}
  .sfxp .sfxo button:hover{border-color:var(--mut,#8f99ad)}
  .sfxp .sfxo button b{display:block;font-size:13.5px;font-weight:700}
  .sfxp .sfxo button b em{font-style:normal;font-size:10px;font-weight:900;letter-spacing:.06em;text-transform:uppercase;color:#04121f;background:var(--cyan,#3ad7ff);border-radius:999px;padding:1px 7px;margin-inline-start:6px;vertical-align:1px}
  .sfxp .sfxo button span{display:block;font-size:12px;color:var(--mut,#8f99ad);margin-top:3px;line-height:1.35}
  .sfxp .sfxo button.on{border-color:var(--cyan,#3ad7ff);box-shadow:0 0 0 3px rgba(58,215,255,.18)}
  .sfxp .sfxe{font-size:12.5px;color:var(--nl3,#c4cbda);margin-top:8px;line-height:1.45}
  .sfxp .sfxe b{color:var(--tx,#f2f4f9)}`;
  const B = {}, PEND = {};                            // form key -> {el, kind, seconds, count, parallel, note, on}; set() before its mount
  const CACHE = {};
  try { Object.keys(localStorage).filter(x => x.startsWith("yta_sfx_")).forEach(x => localStorage.removeItem(x)); } catch (e) { }   // an older page remembered "Without"
  const flat = b => b.kind === "page" || !!b.noagent;   // no sound-design agent either way (the studio's own rules / nothing to design)
  function css() {
    if (document.getElementById("sfxpick-css")) return;
    const s = document.createElement("style"); s.id = "sfxpick-css"; s.textContent = CSS; document.head.appendChild(s);
  }
  function mount(el, o) {
    css(); o = o || {};
    const k = o.k || el.dataset.k || "form", bare = o.bare || el.dataset.bare === "1";
    const prev = B[k];
    const b = B[k] = {el, k, kind: o.kind || el.dataset.kind || (prev && prev.kind) || "long", seconds: prev ? prev.seconds : null,
                      count: prev ? prev.count : 1, parallel: prev ? prev.parallel : 1, guess: prev ? prev.guess : false,
                      noagent: prev ? prev.noagent : false, note: prev ? prev.note : "", on: prev ? prev.on : true};
    if (PEND[k]) { Object.assign(b, PEND[k]); delete PEND[k]; }
    el.dataset.mounted = "1";
    el.innerHTML = `<div class="sfxp${bare ? " bare" : ""}">${bare ? "" : `<div class="sfxh"><b>${th("sfxpick.title")}</b><span class="sfxw"></span></div>`}
      <div class="sfxo" role="radiogroup" aria-label="${E(t("sfxpick.title"))}">
        <button type="button" role="radio" data-v="on"><b>${th("sfxpick.with")}<em>${th("sfxpick.recommended")}</em></b><span class="sfxs"></span></button>
        <button type="button" role="radio" data-v="off"><b>${th("sfxpick.without")}</b><span class="sfxs"></span></button></div>
      <div class="sfxe" aria-live="polite"></div></div>`;
    el.querySelectorAll(".sfxo button").forEach(x => x.onclick = () => { b.on = x.dataset.v === "on"; paint(b); });
    paint(b);
    return b;
  }
  function q(b) {
    const s = Array.isArray(b.seconds) ? b.seconds.filter(x => x > 0).map(x => Math.round(x)).join(",") : b.seconds > 0 ? Math.round(b.seconds) : "";
    return `kind=${encodeURIComponent(b.kind)}&seconds=${s}&count=${b.count || 1}&parallel=${b.parallel || 1}${b.guess ? "&guess=1" : ""}${b.single ? "&single=1" : ""}`;
  }
  function paint(b) {
    b.el.querySelectorAll(".sfxo button").forEach(x => { const on = (x.dataset.v === "on") === b.on; x.classList.toggle("on", on); x.setAttribute("aria-checked", on); });
    const f = flat(b), sub = b.el.querySelectorAll(".sfxs"), w = b.el.querySelector(".sfxw");
    if (w) w.textContent = f ? t("sfxpick.w_rules") : t("sfxpick.w_agent");
    sub[0].textContent = f ? t("sfxpick.with_sub_rules") : t("sfxpick.with_sub_agent");
    sub[1].textContent = f ? t("sfxpick.without_sub_rules") : t("sfxpick.without_sub_agent");
    const box = b.el.querySelector(".sfxe");
    if (b.note) { box.innerHTML = E(b.note); return; }
    const key = q(b), show = e => {
      if (!e) { box.innerHTML = f ? (b.on ? th("sfxpick.est.rules_with") : th("sfxpick.est.rules_without"))
                                  : b.on ? th("sfxpick.est.agent_with") : th("sfxpick.est.agent_without"); return; }
      box.innerHTML = b.on ? E(e.text) : E(e.without) + (e.agent && e.about ? ` <b>${th("sfxpick.est.skipped", {min: e.about})}</b>` : "");
    };
    if (CACHE[key]) { b.last = CACHE[key]; return show(CACHE[key]); }
    show(b.last);                                       // the right choice at once (the last numbers) while the new ones load
    clearTimeout(b.t);
    b.t = setTimeout(async () => {
      let e = null;
      try { const r = await fetch("/api/sound/estimate?" + key); if (r.ok) e = await r.json(); } catch (x) { }
      if (e) CACHE[key] = e;
      if (q(b) === key) { if (e) b.last = e; show(e || b.last); }
    }, 200);
  }
  function set(k, patch) {
    const b = B[k]; if (!b) { PEND[k] = Object.assign(PEND[k] || {}, patch); return; }
    let ch = false;
    for (const x in patch) { const v = patch[x]; if (JSON.stringify(b[x]) !== JSON.stringify(v)) { b[x] = v; ch = true; } }
    if (ch) paint(b);
  }
  function init() { document.querySelectorAll(".sfxbox[data-k]").forEach(el => { if (!el.dataset.mounted) mount(el); }); }
  function duration(f) {
    return new Promise(res => {
      if (!f) return res(null);
      let url = null, fin = false; const m = document.createElement(/^video\//.test(f.type) ? "video" : "audio");
      const done = v => { if (fin) return; fin = true; m.onloadedmetadata = m.onerror = null; m.removeAttribute("src"); try { m.load(); } catch (e) { }
                          if (url) setTimeout(() => URL.revokeObjectURL(url), 1000); res(v); };   // stop the element first, then free the file
      m.preload = "metadata"; m.onloadedmetadata = () => done(isFinite(m.duration) && m.duration > 0 ? m.duration : null); m.onerror = () => done(null);
      setTimeout(() => done(null), 8000);
      try { url = URL.createObjectURL(f); m.src = url; } catch (e) { done(null); }
    });
  }
  window.SfxPick = {
    mount, set, init, duration,
    value: k => !B[k] || B[k].on !== false,
    add: (fd, k) => fd.append("sfx", !B[k] || B[k].on !== false ? "on" : "off"),
    pick: (k, on) => { const b = B[k]; if (b) { b.on = on !== false; paint(b); } },
  };
  init();                                             // boxes already in the page (the script sits after them), the rest on load
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
})();
