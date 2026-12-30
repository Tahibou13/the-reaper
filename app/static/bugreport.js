// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* Report a bug (the bug button in the top bar of the home page, Ideation and GTA 6 Farm - loaded after bell.js): the member's
   words, the area, which video, an optional screenshot (choose one or paste it) and the technical details -> Papa Tahibou TALL's PRIVATE bug
   inbox (studio/bugreport.py -> his check-in service; never GitHub, where every member would read it). "See exactly what is
   sent" shows the whole report first (keys, passwords, cookies, proxy logins already hidden); Send sends that same report.
   "Your reports" lists what this PC sent and Papa Tahibou TALL's answer (seen / fixed / needs more details + his note).
   "Also send the fix" (shown only when Claude changed the tool's own files on this PC, unticked): the report carries that fix
   (its whole diff is in the preview) for Papa Tahibou TALL to review - a good one comes back in an update for everyone. With the box
   ticked, Send first opens the preview (every changed line - "read your fix, then press Send again"), then asks once more in
   the page's own box (ask() from ask.js - every page with this button loads ask.js; without it, or without the fix's file
   list, a fix never goes).
   Every class here starts with bq- (a page's own .go / .row / .tip rules must never reach this window).
   API: GET /api/bug/projects, GET /api/bug/fix, POST /api/bug/preview, POST /api/bug/send, GET /api/bug/mine (app/bugreport_api.py). */
(function () {
  const head = document.querySelector("header");
  if (!head || document.getElementById("bugBtn")) return;
  const AREAS = ["video", "footage", "render", "sound", "shorts", "stickman3d", "ideation", "autopilot", "proxies", "setup", "page", "misc"];
  const css = `#bugBtn{margin-inline-start:8px;background:none;border:1px solid var(--line,#2a2f3a);border-radius:10px;color:inherit;width:38px;height:34px;
    cursor:pointer;font-size:16px;line-height:1;flex:0 0 auto;padding:0}
  #bugBtn:hover{border-color:#4b5263}
  #bugM{position:fixed;inset:0;z-index:80;background:rgba(5,7,10,.66);display:flex;align-items:flex-start;justify-content:center;padding:5vh 16px;overflow:auto}
  #bugM[hidden]{display:none}
  #bugM .bq-pn{width:min(620px,100%);background:var(--nd1,#14161c);border:1px solid var(--nd4,#2c313a);border-radius:16px;box-shadow:0 24px 60px rgba(0,0,0,.55);
    padding:18px 18px 16px;font:14px/1.45 system-ui,sans-serif;color:var(--nl4,#eceff4);position:relative;box-sizing:border-box;text-align:start}
  #bugM h3{margin:0 0 4px;font-size:18px} #bugM .bq-sub{color:var(--nl1,#9aa3b2);font-size:13px;margin:0 0 14px}
  #bugM .bq-x{position:absolute;top:12px;inset-inline-end:12px;background:none;border:0;color:var(--nl1,#9aa3b2);font-size:20px;cursor:pointer;line-height:1;padding:4px;width:auto}
  #bugM label{display:block;font-weight:600;font-size:13px;margin:12px 0 5px}
  #bugM select,#bugM textarea,#bugM input[type=text]{width:100%;box-sizing:border-box;background:var(--nd1,#0f1116);border:1px solid var(--nd4,#2c313a);border-radius:10px;
    color:var(--nl4,#eceff4);padding:9px 10px;font:14px/1.4 system-ui,sans-serif;margin:0}
  #bugM textarea{min-height:96px;resize:vertical}
  #bugM .bq-shot{display:flex;align-items:center;gap:10px;flex-wrap:wrap;color:var(--nl1,#9aa3b2);font-size:12.5px}
  #bugM .bq-shot img{max-height:64px;border-radius:8px;border:1px solid var(--nd4,#2c313a)}
  #bugM .bq-rm{background:none;border:1px solid var(--nd4,#2c313a);border-radius:8px;color:var(--nl1,#9aa3b2);cursor:pointer;padding:3px 8px;width:auto;font-size:12px}
  #bugM .bq-ck{display:flex;gap:8px;align-items:flex-start;font-weight:400;color:var(--nl3,#c3cad6);font-size:12.5px}
  #bugM .bq-ck input{margin-top:3px;width:auto}
  #bugM .bq-row{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
  #bugM .bq-row button{border-radius:999px;padding:9px 16px;font:600 13.5px system-ui,sans-serif;cursor:pointer;border:1px solid var(--nd4,#2c313a);background:var(--nd2,#1b1f28);
    color:var(--nl4,#eceff4);width:auto;margin:0}
  #bugM .bq-row button.bq-go{background:var(--err,#ff6b6b);border-color:var(--err,#ff6b6b);color:#1a0b0b}
  #bugM .bq-row button:disabled{opacity:.55;cursor:default}
  #bugM .bq-msg{margin-top:10px;font-size:13px;min-height:1em} #bugM .bq-msg.bq-ok{color:var(--ok,#2ee59d)} #bugM .bq-msg.bq-wait{color:#ffcf5a}
  #bugM .bq-msg.bq-bad{color:#ff8a8a}
  #bugM .bq-pv{display:none;margin-top:12px} #bugM .bq-pv.bq-on{display:block}
  #bugM .bq-nt{color:var(--nl1,#9aa3b2);font-size:12px;margin-bottom:6px}
  #bugM pre{max-height:280px;overflow:auto;background:var(--nd1,#0f1116);border:1px solid var(--nd4,#2c313a);border-radius:10px;padding:10px;font:12px/1.45 ui-monospace,Consolas,monospace;
    white-space:pre-wrap;word-break:break-word;margin:0;text-align:start;direction:ltr}
  #bugM h4{margin:18px 0 6px;font-size:14px}
  #bugM .bq-it{padding:8px 10px;border:1px solid var(--nd4,#2c313a);border-radius:10px;margin-bottom:6px}
  #bugM .bq-t{font-weight:600} #bugM .bq-m{color:var(--nl1,#9aa3b2);font-size:12px;margin-top:2px}
  #bugM .bq-st{display:inline-block;font:700 11px system-ui;border-radius:6px;padding:1px 6px;margin-inline-end:6px;background:var(--nd3,#26303f);color:#a9c4ff}
  #bugM .bq-st.bq-s-fixed{background:#1e3a2b;color:var(--ok,#2ee59d)} #bugM .bq-st.bq-s-need-info{background:#3a2f12;color:#ffcf5a}
  #bugM .bq-st.bq-s-waiting{background:var(--nd3,#2a2a2a);color:var(--nl3,#c9c9c9)}
  #bugM .bq-st.bq-s-refused{background:#3a1f1f;color:var(--err,#ff8a8a)}
  #bugM .bq-fixrow{margin-top:8px}
  #bugM .bq-fixf{margin-inline-start:26px;margin-top:4px;font:12px/1.45 ui-monospace,Consolas,monospace;color:var(--nl1,#9aa3b2);word-break:break-word}
  #bugM .bq-note{margin-top:5px;font-size:12.5px;color:var(--nl4,#dfe5ee)} #bugM .bq-tip{color:var(--nl0,#7f8899);font-size:12px;margin-top:14px}`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);
  const btn = document.createElement("button");
  btn.id = "bugBtn"; btn.type = "button"; btn.setAttribute("data-focus", "bug");   /* focus.js rings it: "Claude: here" */ btn.title = t("bug.button"); btn.setAttribute("aria-label", t("bug.button"));
  btn.textContent = "🐞";
  head.appendChild(btn);

  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));   // (security report 1, H-04: ' too)
  let shot = "", pv = null, busy = false;                        // pv = {id, key, fix, withFix, shown}: the previewed report, the form it was made of, its fix, the panel shown

  function form(w) {
    return {area: w.querySelector("#bugArea").value, what: w.querySelector("#bugWhat").value.trim(), expected: w.querySelector("#bugExp").value.trim(),
            project: w.querySelector("#bugProj").value, details: w.querySelector("#bugDet").checked, shot,
            with_fix: !!(w.querySelector("#bugFix") || {}).checked};
  }
  const keyOf = f => JSON.stringify([f.area, f.what, f.expected, f.project, f.details, f.shot.length, f.shot.slice(-64), f.with_fix]);
  const fixFiles = fs => fs.map(f => `\u2068${f.path} (+${I18N.num(f.add)} -${I18N.num(f.del)})\u2069`);   // (isolated: an Arabic line keeps each name as written)
  function say(w, text, cls) { const e = w.querySelector(".bq-msg"); e.textContent = text; e.className = "bq-msg" + (cls ? " bq-" + cls : ""); }

  function setShot(w, data) {
    shot = data || "";
    const box = w.querySelector(".bq-pic");
    box.innerHTML = shot ? `<img alt="" src="${esc(shot)}"> <button type="button" class="bq-rm">${th("bug.shot_remove")}</button>` : "";
    const rm = box.querySelector(".bq-rm");
    if (rm) rm.addEventListener("click", () => { setShot(w, ""); w.querySelector("#bugFile").value = ""; });
  }
  function readImg(w, file) {
    if (!file || !/^image\//.test(file.type)) return;
    if (file.size > 15e6) { say(w, t("bug.shot_big"), "bad"); return; }
    const r = new FileReader(); r.onload = () => setShot(w, String(r.result)); r.readAsDataURL(file);
  }

  async function projects(w) {
    try {
      const r = await fetch("/api/bug/projects"); if (!r.ok) return;
      const sel = w.querySelector("#bugProj");
      for (const p of await r.json()) {
        const o = document.createElement("option"); o.value = p.slug; o.textContent = p.title && p.title !== p.slug ? `${p.title} (${p.slug})` : p.slug;
        sel.appendChild(o);
      }
    } catch (e) {}
  }
  function when(s) {
    const d = new Date(String(s || "").replace(" ", "T"));
    return isNaN(d) ? esc(s || "") : esc(I18N.dateTime(d));
  }
  async function mine(w) {
    const box = w.querySelector(".bq-mine");
    try {
      const r = await fetch("/api/bug/mine"); if (!r.ok) return;
      const rows = await r.json();
      w.querySelector(".bq-mineH").hidden = !rows.length;
      box.innerHTML = rows.map(x => {
        const s = x.state === "sent" ? (x.status || "new") : (x.state === "refused" ? "refused" : "waiting");
        return `<div class="bq-it"><div class="bq-t"><span class="bq-st bq-s-${esc(s)}">${th(`bug.st.${s}`)}</span>${esc(x.title)}</div>
          <div class="bq-m">${th(`bug.area.${x.area || "misc"}`)} · ${when(x.sent_at || x.at)}</div>
          ${x.note ? `<div class="bq-note">${th("bug.note")} ${esc(x.note)}</div>` : ""}</div>`;
      }).join("");
    } catch (e) {}
  }
  async function fixInfo(w) {                                     // the box only when this PC changed the tool's own files (not sent yet)
    const row = w.querySelector(".bq-fixrow"), box = w.querySelector("#bugFix");
    let fs = [];
    try {
      const r = await fetch("/api/bug/fix");
      if (r.ok) fs = ((await r.json()).files || []).filter(f => !f.sent);
    } catch (e) {}
    row.hidden = !fs.length;
    if (!fs.length) box.checked = false;
    w.querySelector(".bq-fixf").textContent = fixFiles(fs).join(" · ");
  }

  async function preview(w) {
    const f = form(w);
    if (!f.what) { say(w, t("bug.need_what"), "bad"); w.querySelector("#bugWhat").focus(); return null; }
    if (pv && pv.key === keyOf(f)) return pv;
    say(w, t("bug.preparing"));
    const r = await fetch("/api/bug/preview", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(f)});
    const d = await r.json().catch(() => ({}));
    if (r.status === 409 && d.error === "fix") {                  // the fix cannot go (nothing saved): why, the box unticked
      say(w, t("bug.fix_refused", {why: t(`bug.fix_why.${d.why}`, {where: d.where || ""})}), "bad");
      w.querySelector("#bugFix").checked = false;
      return null;
    }
    if (!r.ok || !d.id) { say(w, t("bug.error"), "bad"); return null; }
    pv = {id: d.id, key: keyOf(f), fix: d.fix || null, withFix: f.with_fix, shown: false};
    w.querySelector(".bq-pv pre").textContent = d.text;
    say(w, "");
    return pv;
  }
  function showPreview(w, p) {                                     // the whole report on the page (a fix: every changed line)
    const pane = w.querySelector(".bq-pv");
    pane.classList.add("bq-on"); p.shown = true;
    return pane;
  }

  async function send(w) {
    if (busy) return;
    busy = true;
    const go = w.querySelector(".bq-go"); go.disabled = true;
    try {
      const p = await preview(w);
      if (!p) return;
      // the box ticked = a fix goes: never without its file list (no list = no send), the member first READS every changed line
      // (the preview opens - Send again goes on), then the page's own box asks once more (the local say() above hides
      // window.say - window.ask by name; no ask.js = no fix)
      if (p.withFix) {
        if (!p.fix || !p.fix.files || !p.fix.files.length) { say(w, t("bug.error"), "bad"); return; }
        const pane = w.querySelector(".bq-pv");
        if (!p.shown || !pane.classList.contains("bq-on")) {
          showPreview(w, p).scrollIntoView({block: "nearest"});
          say(w, t("bug.fix_read"), "wait");
          return;
        }
        if (!(typeof window.ask === "function" && await window.ask(t("bug.fix_ask", {files: fixFiles(p.fix.files).join(", ")}), {ok: t("bug.fix_ok")}))) { say(w, ""); return; }
      }
      say(w, t("bug.sending"));
      const r = await fetch("/api/bug/send", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({id: p.id})});
      const d = await r.json().catch(() => ({}));
      if (d.result === "sent" || d.result === "waiting") {
        say(w, d.result !== "sent" ? t("bug.waiting") : p.withFix ? t("bug.fix_sent") : t("bug.sent"), d.result === "sent" ? "ok" : "wait");
        w.querySelector("#bugWhat").value = ""; w.querySelector("#bugExp").value = ""; setShot(w, ""); w.querySelector("#bugFile").value = "";
        w.querySelector(".bq-pv").classList.remove("bq-on"); pv = null;
        w.querySelector("#bugFix").checked = false;
        mine(w); fixInfo(w);
      } else {
        say(w, t("bug.error"), "bad");
      }
    } catch (e) {
      say(w, t("bug.error"), "bad");
    } finally {
      busy = false; go.disabled = false;
    }
  }

  function open() {
    let w = document.getElementById("bugM");
    if (w) { w.hidden = false; mine(w); fixInfo(w); w.querySelector("#bugWhat").focus(); return; }
    w = document.createElement("div"); w.id = "bugM";
    w.innerHTML = `<div class="bq-pn" role="dialog" aria-modal="true" aria-labelledby="bugT">
      <button type="button" class="bq-x" aria-label="${esc(t("bug.close"))}" title="${esc(t("bug.close"))}">×</button>
      <h3 id="bugT">${th("bug.title")}</h3><p class="bq-sub">${th("bug.sub")}</p>
      <label for="bugArea">${th("bug.where")}</label>
      <select id="bugArea">${AREAS.map(a => `<option value="${a}">${th(`bug.area.${a}`)}</option>`).join("")}</select>
      <label for="bugWhat">${th("bug.what")}</label>
      <textarea id="bugWhat" maxlength="6000" placeholder="${esc(t("bug.what_ph"))}"></textarea>
      <label for="bugExp">${th("bug.expected")}</label>
      <input type="text" id="bugExp" maxlength="1000">
      <label for="bugProj">${th("bug.project")}</label>
      <select id="bugProj"><option value="">${th("bug.project_none")}</option></select>
      <label for="bugFile">${th("bug.shot")}</label>
      <div class="bq-shot"><input type="file" accept="image/*" id="bugFile"><span>${th("bug.shot_hint")}</span><span class="bq-pic"></span></div>
      <label class="bq-ck"><input type="checkbox" id="bugDet" checked><span>${th("bug.details")}</span></label>
      <div class="bq-fixrow" hidden><label class="bq-ck"><input type="checkbox" id="bugFix"><span>${th("bug.fix_box")}</span></label><div class="bq-fixf"></div></div>
      <div class="bq-row"><button type="button" class="bq-see">${th("bug.preview")}</button><button type="button" class="bq-go">${th("bug.send")}</button></div>
      <div class="bq-msg" role="status" aria-live="polite"></div>
      <div class="bq-pv"><div class="bq-nt">${th("bug.preview_note")}</div><pre></pre></div>
      <h4 class="bq-mineH" hidden>${th("bug.mine")}</h4><div class="bq-mine"></div>
      <div class="bq-tip">${th("bug.console_tip")}</div></div>`;
    document.body.appendChild(w);
    const close = () => { w.hidden = true; };
    w.querySelector(".bq-x").addEventListener("click", close);
    w.addEventListener("click", e => { if (e.target === w) close(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !w.hidden) close(); });
    w.querySelector("#bugFile").addEventListener("change", e => readImg(w, e.target.files[0]));
    w.addEventListener("paste", e => {
      const it = [...((e.clipboardData || {}).items || [])].find(i => i.type && i.type.startsWith("image/"));
      if (it) { e.preventDefault(); readImg(w, it.getAsFile()); }
    });
    w.querySelector(".bq-see").addEventListener("click", async () => {
      const p = await preview(w);
      if (p) showPreview(w, p);
    });
    w.querySelector(".bq-go").addEventListener("click", () => send(w));
    projects(w); mine(w); fixInfo(w);
    w.querySelector("#bugWhat").focus();
  }
  btn.addEventListener("click", e => { e.stopPropagation(); open(); });
  window.openBugReport = open;                                    // a "report it to Papa Tahibou TALL" link elsewhere can open it
})();
