// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* Smart finder (studio/smartlib.py, app/smartlib_api.py - 2026-11-16): the member's own clip library on this PC.
   1. On the HOME request form (.sfbox[data-k="cat"]): the optional "Your niche" field (options.niche - its videos count toward
      "X/10 videos in this niche", Papa Tahibou TALL's rule: only reusing earlier clips waits for 10 videos in one niche), started with the niche
      of the member's newest request, and its live line (GET /api/smartlib/lock - what this request would count toward: the niche,
      else the channel name, else the member's own style). The image-first tick ("more photos, fewer clips": options.image_first)
      shows for every style the server marks image_first (studio.styles.image_first_ok: all but GTA 6, Viet Documentary and the
      commentary styles - Papa Tahibou TALL 11-16; off until the member ticks it; never locked).
   2. The Smart finder box under Team mode (#smartf): the library's size against its cap, reuse on / off, the days a clip is not
      reused in the same channel, the cap; every niche's X/10; the finished videos that name no niche, named in one go. On for every
      member since the unlock (2026-11-17): the live box. Only in a future lock (the server's "unlocked": false) is the box greyed
      and says "coming soon" (the chip starts hidden in index.html) - then only the niche names work.
   3. THE OPEN LIBRARY (the server's "open": true - studio/smartlib.py open_lib, 2026-12-01): no niche lock - the form's line and
      the box say reuse starts from the first video (a clip that clearly shows the line first, the rest looks further first: the
      community library, then a fresh search), the niches list their videos, never an X/10. The form's line never says reuse is
      on for a request that will not reuse (the server's "never": a GTA 6 / commentary style - sf.line_never; "reuse": false,
      the member turned it off - sf.line_off).
   SmartFinder.add(formData, "cat") puts niche / image_first on the request; SmartFinder.style(styleEntry) after a style is picked;
   SmartFinder.refresh() redraws both. Never the browser's own dialogs (ask.js's rule); every word through t() / th() (7 languages). */
(function () {
  const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const CSS = `
  .sfx{margin-top:14px}
  .sfx label.sfl{display:block;margin:0 0 6px;font-weight:600}
  .sfx input[type=text]{width:100%;box-sizing:border-box}
  .sfx .sfline{font-size:12.5px;color:var(--mut,#8f99ad);margin-top:6px;line-height:1.45}
  .sfx .sfline b{color:var(--tx,#f2f4f9)}
  .sfx .sftick{display:flex;gap:8px;align-items:flex-start;margin-top:12px;font-size:13.5px;cursor:pointer}
  .sfx .sftick input{flex:none;width:auto;margin:3px 0 0}
  .sfx .sftick span{line-height:1.4}.sfx .sftick em{display:block;font-style:normal;font-size:12px;color:var(--mut,#8f99ad)}
  .sfsoon{display:inline-block;font-size:10.5px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:var(--nd0,#1b1400);
    background:var(--acc,#ffd23f);border-radius:999px;padding:1px 8px;margin-inline-start:6px;vertical-align:1px}
  .sfcard.off .sfbody{opacity:.55}
  .sfcard .sfrow{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:10px 0}
  .sfcard .sfrow label{display:flex;gap:6px;align-items:center}
  .sfcard .sfrow input[type=number]{width:84px;padding:7px 9px;border-radius:9px;border:1px solid var(--line,#252b3a);
    background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);font:inherit}
  .sfcard .sfbar{height:8px;border-radius:999px;background:var(--panel2,#161a25);overflow:hidden;margin:6px 0 2px}
  .sfcard .sfbar i{display:block;height:100%;background:var(--acc,#ffd23f)}
  .sfcard ul{margin:6px 0;padding-inline-start:18px}.sfcard li{margin:2px 0}
  .sfcard .sfmsg{font-size:12.5px;color:var(--mut,#8f99ad);min-height:1em}
  .sfcard .sfnote{border:1px solid var(--line,#252b3a);border-radius:10px;padding:10px 12px;margin:10px 0}
  .sfcard .sfnote p{margin:0 0 8px}
  .sfcard .sfnote button{margin-right:8px}`;
  const S = {data: null, style: null, timer: 0, mounted: false};
  const H = {"Content-Type": "application/json", "X-Studio": "1"};
  function css() {
    if (document.getElementById("smartfinder-css")) return;
    const s = document.createElement("style"); s.id = "smartfinder-css"; s.textContent = CSS; document.head.appendChild(s);
  }
  const $ = q => document.querySelector(q);

  // ---- 1. the request form: the niche field + its X/10 line + the image-first tick
  function mountForm() {
    const el = document.querySelector('.sfbox[data-k="cat"]');
    if (!el || el.dataset.mounted) return;
    el.dataset.mounted = "1";
    el.innerHTML = `<div class="sfx">
      <label class="sfl" for="sfNiche">${th("sf.niche_label")}</label>
      <input type="text" id="sfNiche" maxlength="80" autocomplete="off" placeholder="${E(t("sf.niche_ph"))}">
      <div class="sfline" id="sfLine" aria-live="polite"></div>
      <label class="sftick" id="sfImg" hidden><input type="checkbox" id="sfImgOn"><span>${th("sf.img_tick")}<em>${th("sf.img_note")}</em></span></label>
    </div>`;
    $("#sfNiche").addEventListener("input", later);
    const ch = $("#channel");
    if (ch) ch.addEventListener("input", later);
    S.mounted = true;
  }
  function later() { clearTimeout(S.timer); S.timer = setTimeout(line, 350); }
  async function line() {
    const box = $("#sfLine");
    if (!box) return;
    const q = new URLSearchParams({niche: ($("#sfNiche") || {}).value || "", channel: ($("#channel") || {}).value || "",
                                   style: S.style ? S.style.id : ""});
    let j;
    try { j = await (await fetch("/api/smartlib/lock?" + q)).json(); } catch (e) { box.textContent = ""; return; }
    const soon = j.released ? "" : " " + th("sf.line_soon");
    if (j.released && j.never) { box.innerHTML = th("sf.line_never"); return; }   /* a GTA 6 / commentary style never reuses */
    if (j.released && j.open) { box.innerHTML = j.reuse === false ? th("sf.line_off") : th("sf.line_free"); return; }   /* the open library: no niche lock, never an X/10 */
    if (!j.niche) { box.innerHTML = th("sf.line_none") + soon; return; }
    box.innerHTML = th("sf.line_count", {n: Math.min(j.count, j.need), need: j.need, niche: j.label}) +
      (j.released ? " " + (j.unlocked ? (j.reuse === false ? th("sf.line_off") : th("sf.line_open")) : th("sf.line_wait", {need: j.need})) : soon);
  }
  function style(st) {
    S.style = st || null;
    const box = $("#sfImg");
    if (box) { box.hidden = !(st && st.image_first); if (box.hidden) $("#sfImgOn").checked = false; }
    later();
  }
  function add(fd, k) {
    if (k !== "cat") return;
    const n = $("#sfNiche");
    if (n && n.value.trim()) fd.append("niche", n.value.trim().slice(0, 80));
    const b = $("#sfImg");
    if (b && !b.hidden && $("#sfImgOn").checked) fd.append("image_first", "on");
  }

  // ---- 2. the Smart finder box (#smartf)
  function card() {
    const box = $("#sfBody"), d = S.data;
    if (!box || !d) return;
    const root = $("#smartf");
    root.classList.toggle("off", !d.unlocked);
    $("#sfSoon").hidden = !!d.unlocked;
    const st = d.settings || {}, pct = d.cap ? Math.min(100, Math.round(d.bytes / d.cap * 100)) : 0, dis = d.unlocked ? "" : " disabled";
    const cm = d.community || {};     /* the community library (OFF until the owner's OK): its words + its switch only while on (D4 / D13) */
    const niches = (d.niches || []).map(x => `<li>${d.open ? th("sf.card_niche_open", {niche: x.label, n: x.count}) :
      th("sf.card_niche", {niche: x.label, n: Math.min(x.count, x.need), need: x.need})}</li>`).join("");
    const un = (d.unnamed || []).length;
    /* the open library (d.open - studio/smartlib.py open_lib): from the first video, a clip that clearly shows the line first */
    box.innerHTML = `${d.unlocked ? "" : `<p class="muted">${th("sf.card_soon")}</p>`}
      <div class="sfbody"><p class="muted">${d.open ? (cm.on && cm.share ? th("sf.card_intro_open_shared") : th("sf.card_intro_open")) :
        cm.on && cm.share ? th("sf.card_intro_shared") : th("sf.card_intro")}</p>
      ${cm.on && cm.share && !cm.told ? `<div class="sfnote" role="group" aria-label="${E(t("sf.card_share"))}"><p>${th("sf.card_consent")}</p>
        <button type="button" id="sfKeep"${dis}>${th("sf.card_consent_keep")}</button><button type="button" id="sfOff"${dis}>${th("sf.card_consent_off")}</button></div>` : ""}
      <div>${th("sf.card_size", {size: I18N.bytes(d.bytes), cap: I18N.bytes(d.cap), items: d.items})}</div>
      <div class="sfbar" role="img" aria-label="${E(t("sf.card_size_aria", {pct}))}"><i style="width:${pct}%"></i></div>
      <div class="sfrow">
        <label><input type="checkbox" id="sfReuse"${st.smart_reuse !== false ? " checked" : ""}${dis}> ${th("sf.card_reuse")}</label>
        <label>${th("sf.card_days")} <input type="number" id="sfDays" min="0" max="365" step="1" value="${E(st.reuse_days)}"${dis}></label>
        <label>${th("sf.card_cap")} <input type="number" id="sfCap" min="0" max="20" step="1" placeholder="${E(t("sf.card_cap_auto"))}" value="${st.cap_gb == null ? "" : E(st.cap_gb)}"${dis}></label>
        ${cm.on ? `<label><input type="checkbox" id="sfShare"${cm.share ? " checked" : ""}${dis}> ${th("sf.card_share")}</label>` : ""}
        <button type="button" id="sfSave"${dis}>${th("common.save")}</button></div>
      ${niches ? `<div class="lb">${th("sf.card_niches")}</div><ul>${niches}</ul>` : ""}</div>
      ${un ? `<div class="lb">${E(tn("sf.card_unnamed", un))}</div>
        <div class="row"><input type="text" id="sfName" maxlength="80" placeholder="${E(t("sf.niche_ph"))}"><button type="button" id="sfNameGo">${th("sf.card_name")}</button></div>` : ""}
      <div class="sfmsg" id="sfMsg" aria-live="polite"></div>`;
    const save = $("#sfSave");
    if (save) save.onclick = async () => {
      // the server's own ranges (cap 0-20 GB, days 0-365): a number outside them gets the browser's own message, never a bare
      // "check the numbers" (the 11-16 review)
      for (const el of [$("#sfCap"), $("#sfDays")]) {
        const v = el && el.validity;
        if (v && (v.rangeOverflow || v.rangeUnderflow || v.badInput)) { el.reportValidity(); return; }
      }
      const cap = $("#sfCap").value.trim(), days = parseInt($("#sfDays").value, 10);
      const body = {smart_reuse: $("#sfReuse").checked, reuse_days: isFinite(days) ? days : 30, cap_gb: cap ? Number(cap) : "auto"};
      if ($("#sfShare")) body.share = $("#sfShare").checked;   /* (the community library's switch: only while it is on - D13) */
      await post("/api/smartlib/settings", body);
    };
    const keep = $("#sfKeep"), off = $("#sfOff");   /* the community library's one-time choice: nothing is sent before it (re-review 4) */
    if (keep) keep.onclick = () => post("/api/smartlib/settings", {consent: "keep"});
    if (off) off.onclick = () => post("/api/smartlib/settings", {consent: "off"});
    const go = $("#sfNameGo");
    if (go) go.onclick = async () => {
      const v = $("#sfName").value.trim();
      if (!v) { $("#sfMsg").textContent = t("sf.card_name_empty"); return; }
      await post("/api/smartlib/niche", {niche: v, unnamed: true});
    };
  }
  async function post(url, body) {
    const msg = $("#sfMsg");
    let r, j;
    try { r = await fetch(url, {method: "POST", headers: H, body: JSON.stringify(body)}); j = await r.json(); } catch (e) { j = {error: "net"}; }
    if (!r || !r.ok || j.error) { if (msg) msg.textContent = j && j.error === "busy" ? t("sf.err_busy") : t("sf.err_bad"); return; }
    S.data = j; card(); later();
    const m2 = $("#sfMsg");
    if (m2) m2.textContent = t("sf.saved");
  }
  async function refresh() {
    css(); mountForm();
    try { S.data = await (await fetch("/api/smartlib")).json(); } catch (e) { return; }
    const n = $("#sfNiche");
    if (n && !n.value && S.data.last_niche) n.value = S.data.last_niche;
    card(); line();
  }
  window.SmartFinder = {refresh, style, add};
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", refresh); else refresh();
})();
