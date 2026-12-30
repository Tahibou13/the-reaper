// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* "Effort" choice on the Style catalog form (HOME, the first tab) and the Video Reaper form (2026-11-12, Papa Tahibou TALL: "it should ask the user fast and recommand
   the one we used"): how much Claude checks before it delivers.
   Full effort (recommended) = today's process - pre-selected at EVERY page load; Faster = fewer checking agents, a bit quicker and
   lighter on the member's Claude plan - its button says what it gives up (a video: a few shots may show the right subject at a
   slightly different moment; a reap: 2 of the videos studied instead of 3 and one compare, an animation may come out close instead
   of exact). No minute numbers on the page yet (studio/effort.py's ledger measures them first).
   The choice is posted as effort=full|fast and saved as options.effort (app/server.py _effort). A VIDEO box posts it only once the
   member clicked a choice (2026-12-01 review): left as it was (Full shown, never clicked) it sends nothing = no choice saved, and
   the video's effort is decided by itself (studio/brain.py: Full, lighter only when its footage step runs slow or is blocked); a
   click on either choice - Full too - saves it as the member's own. A REAP box always posts (a reap has no brain: Full shown = Full).
   A page from before the box sends nothing either.
   Markup: <div class="effbox" data-k="<form key>" data-kind="video|reap"></div>, mounted by EffortPick.init() (runs on load; call it
   again after drawing a new box). EffortPick.value(k) -> "full" | "fast"; EffortPick.add(formData, k); EffortPick.pick(k, "full" |
   "fast"). Every load starts on Full: a "Faster" is never carried over to a later visit (no browser storage); a box drawn again on
   the same page keeps the choice made in it. The reap box also says how the effort differs from the slider above it (how many videos
   to learn from). EffortPick.chip(options) -> the "Faster" chip for a request saved with Faster ("" otherwise). */
(function () {
  const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const CSS = `
  .effp{margin-top:16px;border:1px solid var(--line,#252b3a);border-inline-start:3px solid var(--acc,#ffd23f);border-radius:12px;padding:12px 13px;background:var(--panel,#10131b)}
  .effp .effh{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 10px}
  .effp .effh b{font-size:14.5px}.effp .effh span{font-size:12px;color:var(--mut,#8f99ad)}
  .effp .effo{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:8px}
  @media(max-width:480px){.effp .effo{grid-template-columns:1fr}}
  .effp .effo button{display:block;width:100%;min-width:0;text-align:start;background:var(--panel2,#161a25);border:2px solid var(--line,#252b3a);color:var(--tx,#f2f4f9);
    border-radius:11px;padding:9px 11px;margin:0;font:inherit;font-weight:400;cursor:pointer;line-height:1.3}
  .effp .effo button:hover{border-color:var(--mut,#8f99ad)}
  .effp .effo button b{display:block;font-size:13.5px;font-weight:700}
  .effp .effo button b em{font-style:normal;font-size:10px;font-weight:900;letter-spacing:.06em;text-transform:uppercase;color:var(--nd0,#1b1400);background:var(--acc,#ffd23f);border-radius:999px;padding:1px 7px;margin-inline-start:6px;vertical-align:1px}
  .effp .effo button span{display:block;font-size:12px;color:var(--mut,#8f99ad);margin-top:3px;line-height:1.35}
  .effp .effo button.on{border-color:var(--acc,#ffd23f);box-shadow:0 0 0 3px rgba(255,210,63,.18)}
  .effp .effn{font-size:12.5px;color:var(--nl3,#c4cbda);margin-top:8px;line-height:1.45}
  .effchip{display:inline-block;margin-inline-start:6px;font-size:10.5px;font-weight:800;letter-spacing:.04em;color:var(--acc,#ffd23f);border:1px solid var(--acc,#ffd23f);border-radius:999px;padding:0 7px;vertical-align:1px;white-space:nowrap}`;
  const B = {};                                       // form key -> {el, k, kind, v}
  function css() {
    if (document.getElementById("effortpick-css")) return;
    const s = document.createElement("style"); s.id = "effortpick-css"; s.textContent = CSS; document.head.appendChild(s);
  }
  // LITERAL keys only (tools/i18n_selftest.py finds the keys a page uses): one set per form
  function words(kind) {
    return kind === "reap"
      ? {full: th("effpick.reap.full"), fullSub: th("effpick.reap.full_sub"), fast: th("effpick.reap.fast"), fastSub: th("effpick.reap.fast_sub"),
         note: th("effpick.reap.note")}
      : {full: th("effpick.video.full"), fullSub: th("effpick.video.full_sub"), fast: th("effpick.video.fast"), fastSub: th("effpick.video.fast_sub"),
         note: ""};
  }
  function mount(el, o) {
    css(); o = o || {};
    const k = o.k || el.dataset.k || "form", prev = B[k];
    const b = B[k] = {el, k, kind: o.kind || el.dataset.kind || (prev && prev.kind) || "video", v: prev ? prev.v : "full", set: !!(prev && prev.set)};
    const w = words(b.kind);
    el.dataset.mounted = "1";
    el.innerHTML = `<div class="effp"><div class="effh"><b>${th("effpick.title")}</b><span>${th("effpick.hint")}</span></div>
      <div class="effo" role="radiogroup" aria-label="${E(t("effpick.title"))}">
        <button type="button" role="radio" data-v="full"><b>${w.full}<em>${th("effpick.recommended")}</em></b><span>${w.fullSub}</span></button>
        <button type="button" role="radio" data-v="fast"><b>${w.fast}</b><span>${w.fastSub}</span></button></div>
      ${w.note ? `<div class="effn">${w.note}</div>` : ""}</div>`;
    el.querySelectorAll(".effo button").forEach(x => x.onclick = () => { b.v = x.dataset.v === "fast" ? "fast" : "full"; b.set = true; paint(b); });
    paint(b);
    return b;
  }
  function paint(b) {
    b.el.querySelectorAll(".effo button").forEach(x => { const on = x.dataset.v === b.v; x.classList.toggle("on", on); x.setAttribute("aria-checked", on); });
  }
  function init() { css(); document.querySelectorAll(".effbox[data-k]").forEach(el => { if (!el.dataset.mounted) mount(el); }); }
  window.EffortPick = {
    mount, init,
    value: k => (B[k] && B[k].v === "fast") ? "fast" : "full",
    add: (fd, k) => { const b = B[k]; if (b && b.kind === "video" && !b.set) return; fd.append("effort", (b && b.v === "fast") ? "fast" : "full"); },
    pick: (k, v) => { const b = B[k]; if (b) { b.v = v === "fast" ? "fast" : "full"; b.set = true; paint(b); } },
    chip: o => (o && o.effort === "fast") ? `<span class="effchip">${th("effpick.chip")}</span>` : "",
  };
  init();                                             // boxes already in the page (the script sits after them), the rest on load
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
})();
