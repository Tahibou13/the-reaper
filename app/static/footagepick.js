// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* "Footage" on the Style catalog form (HOME): the member's two LASTING footage choices (studio/footage.py, 2026-11-30 - the owner:
   "the user should have the option about the Creative Commons ... it is their setting"; a member: "the search is too literal").
   Licence: Automatic (recommended) / Creative Commons only / Every licence - Matching: Exact (recommended) / Faster.
   Saved at once for EVERY next video (GET / POST /api/footage -> library/footage/settings.json on this PC); nothing is added to the
   request itself. Folded by default: its title line says what is set. "Every licence" shows its one risk line while it is chosen.
   Markup: <div class="ftgbox"></div>, mounted by FootagePick.init() (runs on load). */
(function () {
  const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const CSS = `
  .ftgp{margin-top:16px;border:1px solid var(--line,#252b3a);border-inline-start:3px solid var(--acc,#ffd23f);border-radius:12px;padding:10px 13px;background:var(--panel,#10131b)}
  .ftgp>summary{cursor:pointer;list-style:none;display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 10px}
  .ftgp>summary::-webkit-details-marker{display:none}
  .ftgp>summary b{font-size:14.5px}.ftgp>summary span{font-size:12px;color:var(--mut,#8f99ad)}
  .ftgp .ftgl{font-size:12.5px;font-weight:700;color:var(--nl3,#c4cbda);margin-top:12px}
  .ftgp .ftgo{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin-top:6px}
  .ftgp .ftgo button{display:block;width:100%;min-width:0;text-align:start;background:var(--panel2,#161a25);border:2px solid var(--line,#252b3a);color:var(--tx,#f2f4f9);
    border-radius:11px;padding:9px 11px;margin:0;font:inherit;font-weight:400;cursor:pointer;line-height:1.3}
  .ftgp .ftgo button:hover{border-color:var(--mut,#8f99ad)}
  .ftgp .ftgo button b{display:flex;flex-wrap:wrap;align-items:center;gap:4px 6px;font-size:13.5px;font-weight:700}
  .ftgp .ftgo button b em{font-style:normal;font-size:10px;font-weight:900;letter-spacing:.06em;text-transform:uppercase;color:var(--nd0,#1b1400);background:var(--acc,#ffd23f);border-radius:999px;padding:1px 7px;white-space:nowrap}
  .ftgp .ftgo button span{display:block;font-size:12px;color:var(--mut,#8f99ad);margin-top:3px;line-height:1.35}
  .ftgp .ftgo button.on{border-color:var(--acc,#ffd23f);box-shadow:0 0 0 3px rgba(255,210,63,.18)}
  .ftgp .ftgw{font-size:12.5px;color:var(--orange,#ffb86b);margin-top:8px;line-height:1.45}
  .ftgp .ftgn{font-size:12px;color:var(--mut,#8f99ad);margin-top:8px;line-height:1.45}`;
  const S = {licence: "auto", match: "exact", fast_tries: 4, fast_minutes: 2, busy: false, err: false};
  const boxes = [];
  function css() {
    if (document.getElementById("footagepick-css")) return;
    const s = document.createElement("style"); s.id = "footagepick-css"; s.textContent = CSS; document.head.appendChild(s);
  }
  // LITERAL keys only (tools/i18n_selftest.py finds the keys a page uses)
  function licWord(v) { return v === "cc" ? t("ftg.lic.cc") : v === "any" ? t("ftg.lic.any") : t("ftg.lic.auto"); }
  function matchWord(v) { return v === "fast" ? t("ftg.match.fast") : t("ftg.match.exact"); }
  function draw(el) {
    const open = el.querySelector("details") ? el.querySelector("details").open : false;
    const p = {n: S.fast_tries, m: S.fast_minutes};
    el.innerHTML = `<details class="ftgp"${open ? " open" : ""}><summary><b>${th("ftg.title")}</b><span>${E(licWord(S.licence))} · ${E(matchWord(S.match))}</span></summary>
      <div class="ftgl">${th("ftg.lic.label")}</div>
      <div class="ftgo" role="radiogroup" aria-label="${E(t("ftg.lic.label"))}">
        <button type="button" role="radio" data-k="licence" data-v="auto"><b>${th("ftg.lic.auto")}<em>${th("ftg.recommended")}</em></b><span>${th("ftg.lic.auto_sub")}</span></button>
        <button type="button" role="radio" data-k="licence" data-v="cc"><b>${th("ftg.lic.cc")}</b><span>${th("ftg.lic.cc_sub")}</span></button>
        <button type="button" role="radio" data-k="licence" data-v="any"><b>${th("ftg.lic.any")}</b><span>${th("ftg.lic.any_sub")}</span></button></div>
      ${S.licence === "any" ? `<div class="ftgw">${th("ftg.lic.any_warn")}</div>` : ""}
      <div class="ftgl">${th("ftg.match.label")}</div>
      <div class="ftgo" role="radiogroup" aria-label="${E(t("ftg.match.label"))}">
        <button type="button" role="radio" data-k="match" data-v="exact"><b>${th("ftg.match.exact")}<em>${th("ftg.recommended")}</em></b><span>${th("ftg.match.exact_sub")}</span></button>
        <button type="button" role="radio" data-k="match" data-v="fast"><b>${th("ftg.match.fast")}</b><span>${th("ftg.match.fast_sub", p)}</span></button></div>
      <div class="ftgn">${S.err ? th("ftg.err") : th("ftg.note")}</div>
      <div class="ftgn">${th("ftg.rights")}</div></details>`;
    el.querySelectorAll(".ftgo button").forEach(x => {
      const on = S[x.dataset.k] === x.dataset.v;
      x.classList.toggle("on", on); x.setAttribute("aria-checked", on);
      x.onclick = () => pick(x.dataset.k, x.dataset.v);
    });
  }
  function paint() { boxes.forEach(draw); }
  async function load() {
    try {
      const r = await fetch("/api/footage");
      if (r.ok) { Object.assign(S, await r.json()); S.err = false; }
    } catch (e) { /* the studio is restarting: the defaults show, a choice is saved at the next click */ }
    paint();
  }
  async function pick(k, v) {
    if (S.busy || S[k] === v) return;
    S.busy = true;
    const before = S[k];
    S[k] = v; paint();                                // (shown at once; put back if the studio did not save it)
    try {
      const r = await fetch("/api/footage", {method: "POST", headers: {"Content-Type": "application/json", "X-Studio": "1"}, body: JSON.stringify({[k]: v})});
      if (!r.ok) throw new Error("not saved");
      Object.assign(S, await r.json()); S.err = false;
    } catch (e) { S[k] = before; S.err = true; }
    S.busy = false; paint();
  }
  function init() {
    css();
    document.querySelectorAll(".ftgbox").forEach(el => { if (!el.dataset.mounted) { el.dataset.mounted = "1"; boxes.push(el); draw(el); } });
    load();
  }
  window.FootagePick = {init, value: k => S[k]};
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
