// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* My voices: the voice pickers list the member's cloned voices ("clone:<id>") + "+ Add my voice", which opens the dialog
   (upload a file, record in the browser, or "From my own YouTube video": link + optional start, "Check it" = a dry run that
   saves nothing and plays the chosen sample; then name, language, the REQUIRED consent choice: "This is my own voice" or "I
   have written permission from <speaker>") -> app/voices_api.py -> studio/voices.py. A new file / recording / link resets
   the consent: it never carries over to the next voice.
   Used by the Style catalog script tab, Shorts Studio (index.html: the shorts engines read clone:<id> through
   studio.voices.shorts_voice) and the Script Reaper (scripts.html).
   Fish Audio (online, only when FISH_API_KEY is in .env): the pickers get a "Fish Audio (online, fast)" group (fish:<model
   id>); each saved voice gets "Also use Fish Audio" = an explicit opt-in (Fish's terms listed + THAT voice's exact sentence
   ticked: own voice, or the written permission naming the speaker) that uploads its sample as a PRIVATE voice of the
   member's Fish account (POST /api/voices/<id>/fish). Voices made on fish.audio itself are listed under "Voices in your Fish
   account" and become usable only after the member confirms whose voice it is (POST /api/voices/fish/account/<model id>).
   MyVoices.fishHTML / fishWire / fishAccountHTML / fishAccountWire draw the same boxes on the My voices page (voices.html). */
(function () {
  const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  /* the two consent sentences come from the server (GET /api/voices/library: consent_own / consent_permission = studio/voices.py
     CONSENT_OWN / CONSENT_PERMISSION) and are stored WORD FOR WORD with the voice: the page shows exactly that sentence, never a
     translation of its own (the server decides its language). These are only the fallbacks for an answer without them. */
  const OWN_EN = "This is my own voice", PERM_EN = "I have written permission from {speaker} to clone their voice";
  /* a voice language {code, name} by its name in the member's language (English: the server's own name, as before) */
  const LN = l => (I18N.lang === "en" || !l || !l.code ? (l && l.name) || "" : I18N.langName(l.code));
  const CSS = `
  .mvd{position:fixed;inset:0;background:rgba(0,0,0,.78);display:flex;align-items:center;justify-content:center;z-index:200;padding:16px}
  .mvbox{width:min(680px,100%);max-height:92vh;overflow:auto;background:var(--panel,#10131b);border:1px solid var(--nd4,#2b3245);border-radius:18px;padding:22px;color:var(--tx,#f2f4f9);font:15px/1.5 "Segoe UI",system-ui,sans-serif}
  .mvbox h3{margin:0;font-size:20px}.mvbox h4{margin:18px 0 6px;font-size:16px}
  .mvhd{display:flex;align-items:center;justify-content:space-between;gap:10px}
  .mvx{background:transparent;border:1px solid var(--nd4,#2b3245);color:var(--tx,#f2f4f9);border-radius:10px;padding:4px 12px;cursor:pointer;font-size:18px}
  .mvm{color:var(--mut,#8f99ad);font-size:13px}.mvbox p{margin:6px 0}
  .mvbox input[type=text],.mvbox select{width:100%;padding:10px 12px;border-radius:11px;border:1px solid var(--line,#252b3a);background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);font:inherit;box-sizing:border-box}
  .mvbox label.mvl{display:block;font-size:12.5px;color:var(--mut,#8f99ad);margin:12px 0 5px}
  .mvb{font:inherit;cursor:pointer;border:0;border-radius:12px;padding:10px 16px;font-weight:700;background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a)}
  .mvb.p{background:var(--acc,#ffd23f);color:#1b1400;border-color:var(--acc,#ffd23f)}.mvb:disabled{opacity:.4;cursor:default}.mvb.s{padding:5px 11px;font-size:13px}
  .mvb.rec{background:#ff3b5c;border-color:#ff3b5c;color:#fff}
  .mvtabs{display:flex;gap:6px;margin:6px 0 10px}.mvtabs .mvb{padding:7px 13px}.mvtabs .mvb.on{background:var(--tx,#f2f4f9);color:#111}
  .mvrow{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
  .mvv{display:flex;gap:10px;align-items:center;padding:9px 12px;border:1px solid var(--line,#252b3a);border-radius:12px;background:var(--panel2,#161a25);margin:6px 0;flex-wrap:wrap}
  .mvv b{flex:1;min-width:140px}.mvv .mvcons{flex-basis:100%;font-size:12px;color:var(--mut,#8f99ad)}
  .mvread{background:var(--nd1,#0b0d13);border-inline-start:3px solid var(--acc,#ffd23f);border-radius:8px;padding:10px 12px;font-size:14px;color:var(--nl4,#dfe4ee);margin:8px 0}
  .mvc{border:2px solid #ffd23f55;border-radius:12px;background:#1a1708;margin-top:14px;padding:12px}
  .mvc .mvh{font-weight:700;margin-bottom:4px}.mvc .mvsub{display:block;font-size:12.5px;color:#b9b08a;margin:2px 0 8px}
  .mvopt{display:flex;gap:10px;align-items:flex-start;padding:7px 4px;cursor:pointer}
  .mvopt input{width:20px;height:20px;margin-top:2px;accent-color:var(--acc,#ffd23f);flex-shrink:0}
  .mvopt:has(input:disabled){opacity:.45;cursor:default}
  .mvc input[type=text]{margin-top:6px}
  .mvnote{font-size:13px;background:var(--panel2,#161a25);border:1px solid var(--line,#252b3a);border-radius:12px;padding:11px 13px;color:var(--nl3,#cdd4e2);margin-top:10px}
  .mvlog{white-space:pre-wrap;font:12px/1.45 Consolas,monospace;background:var(--nd0,#05070b);border:1px solid var(--line,#252b3a);border-radius:10px;padding:8px 10px;max-height:170px;overflow:auto;color:#9fb0c8;margin-top:8px}
  .mvbar{height:8px;border-radius:6px;background:var(--line,#252b3a);overflow:hidden;margin-top:8px}.mvbar i{display:block;height:100%;background:var(--acc,#ffd23f);width:0;transition:width .4s}
  .mverr{color:var(--err,#ff6b6b)}.mvok{color:var(--ok,#2ee59d)}
  .mvbox audio{width:100%;margin-top:8px}
  .mvtabs{flex-wrap:wrap}
  .mvbox input.mvstart{width:96px;flex:0 0 auto}
  .mvwarn{font-size:13px;border:1px solid #ff6b6b66;background:#1d1012;color:#ffd0d0;border-radius:10px;padding:8px 11px;margin-top:8px}
  .mvyt{border:1px solid var(--line,#252b3a);border-radius:12px;background:var(--panel2,#161a25);padding:11px 13px;margin-top:10px}
  .mvyt.ok{border-color:#2ee59d77}.mvyt.bad{border-color:#ff6b6b88}
  .mvyt .mvvt{font-weight:700;font-size:15px}.mvyt .mvverd{font-weight:700;margin:6px 0 2px}
  .mvyt ul{margin:4px 0 0;padding-inline-start:18px;font-size:13px;color:var(--nl3,#cdd4e2)}
  .mvfish{flex-basis:100%;font-size:13px;color:var(--nl3,#cdd4e2);margin-top:2px}
  .mvfish .mvfp{border:1px solid #3b82f655;background:var(--nd1,#0d1524);border-radius:12px;padding:10px 12px;margin-top:6px}
  .mvfish ul{margin:4px 0 6px;padding-inline-start:18px;font-size:12.5px;color:#b8c4da}.mvfish .mvopt span{font-size:13px}
  .mvfish .mvok{font-weight:600}`;
  function style() { if (document.getElementById("mvcss")) return; const s = document.createElement("style"); s.id = "mvcss"; s.textContent = CSS; document.head.appendChild(s); }
  async function J(u, o) {
    const r = await fetch(u, o); let j = {};
    try { j = await r.json(); } catch (e) {}
    if (!r.ok || j.error) throw new Error(j.error || t("voices.err.status", {status: String(r.status)}));
    return j;
  }
  const post = (u, b) => J(u, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(b || {})});
  async function poll(tid, on) {
    for (;;) {
      const tk = await J("/api/voices/task/" + tid); if (on) on(tk);
      if (tk.status === "error") throw new Error(tk.error || t("voices.err.failed"));
      if (tk.status !== "running") return tk;
      await new Promise(r => setTimeout(r, 1200));
    }
  }

  const MV = {
    /* fill a <select> from GET /api/voices. opts: skip [ids], none "label of an empty default option", select value,
       preferMine true = pick the first cloned voice when nothing else is chosen, mine false = no My voices group, onChange fn
       (also after "+ Add my voice..." saved and selected a new voice). "+ Add my voice..." is an action, never the selected value. */
    async fill(sel, opts) {
      opts = opts || {}; if (!sel) return;
      let v = [];
      try { v = await J("/api/voices"); } catch (e) {}
      const skip = new Set(opts.skip || []); v = v.filter(x => !skip.has(x.id));
      const mineOk = opts.mine !== false;
      // the server's "auto" entry is English: the member's language reads the same label as the page's own first option
      const nm = x => (x.id === "auto" && I18N.lang !== "en" ? t("idx.common.clone_voice_choose_built") : x.name);
      const o = x => x.disabled ? `<option disabled>${E(x.name)}</option>` : `<option value="${E(x.id)}">${E(nm(x))}</option>`;
      let h = opts.none != null ? `<option value="">${E(opts.none)}</option>` : "";
      h += v.filter(x => !x.group).map(o).join("");
      const mine = mineOk ? v.filter(x => x.group === "My voices") : [];
      if (mineOk) h += `<optgroup label="${E(t("myvoices.group.mine"))}">${mine.map(o).join("")}<option value="__add__">${th("myvoices.add_option")}</option></optgroup>`;
      // the server's group names (matched as they are) -> their label in the member's language
      const GL = {"Fish Audio (online, fast)": t("myvoices.group.fish"), "Voicebox": "Voicebox", "Free neural voices": t("myvoices.group.free")};
      Object.keys(GL).forEach(g => { const it = v.filter(x => x.group === g); if (it.length) h += `<optgroup label="${E(GL[g])}">${it.map(o).join("")}</optgroup>`; });
      const keep = opts.select || (sel.value && sel.value !== "__add__" ? sel.value : "");
      sel.innerHTML = h;
      const real = [...sel.options].filter(x => !x.disabled && x.value !== "__add__" && (x.value !== "" || opts.none != null));
      const has = val => real.some(x => x.value === val);
      if (keep && has(keep)) sel.value = keep;
      else if (opts.preferMine && mine.length) sel.value = mine[0].id;
      else if (opts.none != null) sel.value = "";
      else if (has("en-US-AndrewNeural")) sel.value = "en-US-AndrewNeural";
      else if (real.length) sel.value = real[0].value;
      if (sel.value === "__add__") sel.value = real.length ? real[0].value : "";
      sel._prev = sel.value; sel._mvopts = opts;
      if (!sel._mv) {
        sel._mv = 1;
        sel.addEventListener("change", () => {
          if (sel.value === "__add__") {
            sel.value = sel._prev || "";
            MV.open(id => MV.fill(sel, Object.assign({}, sel._mvopts, {select: "clone:" + id}))
              .then(() => { sel._prev = sel.value; if (sel._mvopts && sel._mvopts.onChange) sel._mvopts.onChange(sel.value); }));
          }
          else { sel._prev = sel.value; if (sel._mvopts && sel._mvopts.onChange) sel._mvopts.onChange(sel.value); }
        });
      }
    },

    /* Fish Audio (only when FISH_API_KEY is in .env): one line of status (model, parts at once, measured speed) */
    fishLine(fish) {
      if (!fish || !fish.enabled) return "";
      if (fish.account_error || fish.model_error) return `<b>Fish Audio:</b> ${E(fish.account_error || fish.model_error)}`;
      const m = fish.model === fish.free_model ? th("myvoices.fish.free_model", {until: fish.free_until ?? ""}) : th("myvoices.fish.model", {model: fish.model});
      const sp = fish.per_1000_words_min ? th("myvoices.fish.speed", {min: fish.per_1000_words_min}) : th("myvoices.fish.speed_unknown");
      const terms = fish.paid === true ? ""
        : fish.paid === false ? " " + th("myvoices.fish.terms_unpaid")
        : " " + th("myvoices.fish.terms_free");
      return th("myvoices.fish.line", {model: I18N.raw(m), parallel: fish.parallel ?? "", speed: I18N.raw(sp)}) + terms;
    },
    /* the Fish box of one saved voice: "on Fish" (+ remove) or the opt-in button -> Fish's terms + THIS voice's sentence to
       tick (own voice / written permission naming the speaker); a voice saved before the consent choice: why not */
    fishHTML(v, fish) {
      if (!fish || !fish.enabled) return "";
      if (v.fish) return `<div class="mvfish" data-fishv="${E(v.id)}"><span class="mvok">${th("myvoices.fish.on")}</span> ${th("myvoices.fish.on_pick", {since: String(v.fish_at || "").slice(0, 10), name: v.name})}
        <button class="mvb s" type="button" data-fishrm="${E(v.id)}">${th("myvoices.fish.remove")}</button><div class="mvm" data-fishmsg></div></div>`;
      if (!v.fish_optin) return v.fish_refused ? `<div class="mvfish mvm">Fish Audio: ${E(v.fish_refused)}</div>` : "";
      const who = v.consent_kind === "permission" ? th("myvoices.fish.who_perm", {name: v.speaker || t("myvoices.fish.this_person")}) : th("myvoices.fish.who_own");
      return `<div class="mvfish" data-fishv="${E(v.id)}"><button class="mvb s" type="button" data-fishgo="${E(v.id)}">${th("myvoices.fish.optin", {who: I18N.raw(who)})}</button>
        <div data-fishp hidden></div><div class="mvm" data-fishmsg></div></div>`;
    },
    /* the voices of the member's Fish account that were made on fish.audio (not one of My voices): usable only once the
       member confirms whose voice it is - the same choice as My voices, once per model */
    fishAccountHTML(fish) {
      const ms = (fish && fish.enabled && fish.account_models) || [];
      if (!ms.length) return "";
      const own = fish.consent_own || OWN_EN;
      const row = m => {
        const head = `<b>${E(m.title)}</b> <span class="mvm">${E(m.state || "")}${m.private ? " · " + th("myvoices.acct.private") : " · " + (m.visibility ? E(m.visibility) : th("myvoices.acct.visibility_unknown"))}</span>`;
        if (!m.private) return `<div class="mvv"><span style="flex:1">${head}</span><span class="mvcons">${th("myvoices.acct.not_private")}</span></div>`;
        if (m.confirmed) return `<div class="mvv" data-fam="${E(m.id)}"><span style="flex:1">${head}</span><button class="mvb s" type="button" data-famforget="${E(m.id)}">${th("myvoices.acct.forget")}</button>
          <span class="mvcons">${m.consent_by ? th("myvoices.acct.confirmed_by", {text: m.consent_text ?? "", who: m.consent_by, date: String(m.consent_at || "").slice(0, 10), title: m.title})
            : th("myvoices.acct.confirmed", {text: m.consent_text ?? "", date: String(m.consent_at || "").slice(0, 10), title: m.title})}</span><div class="mvm" data-fammsg></div></div>`;
        return `<div class="mvv" data-fam="${E(m.id)}"><span style="flex:1">${head}</span>
          <span class="mvcons">${th("myvoices.acct.unknown_whose")}</span>
          <label class="mvopt"><input type="radio" name="fam_${E(m.id)}" value="own"><span>${E(own)}</span></label>
          <label class="mvopt"><input type="radio" name="fam_${E(m.id)}" value="permission"><span>${th("myvoices.consent.perm_label")}</span></label>
          <input type="text" data-famspk maxlength="80" placeholder="${E(t("myvoices.acct.their_name"))}" hidden style="width:100%">
          <div class="mvrow"><button class="mvb p s" type="button" data-famok disabled>${th("myvoices.acct.confirm")}</button><span class="mvm" data-famsent></span></div><div class="mvm" data-fammsg></div></div>`;
      };
      return `<div class="mvfish" data-fishacct><h4 style="margin:14px 0 4px">${th("myvoices.acct.title")}</h4>${ms.map(row).join("")}</div>`;
    },
    fishAccountWire(root, fish, onDone) {
      if (!root || !fish || !fish.enabled) return;
      style();
      const perm = fish.consent_permission || PERM_EN;
      root.querySelectorAll("[data-fam]").forEach(box => {
        const mid = box.dataset.fam, msg = box.querySelector("[data-fammsg]"), ok = box.querySelector("[data-famok]");
        const fg = box.querySelector("[data-famforget]");
        if (fg) fg.onclick = async () => {
          fg.disabled = true;
          try { await J(`/api/voices/fish/account/${encodeURIComponent(mid)}`, {method: "DELETE"}); if (onDone) onDone(); }
          catch (e) { msg.className = "mverr"; msg.textContent = e.message; fg.disabled = false; }
        };
        if (!ok) return;
        const spk = box.querySelector("[data-famspk]"), sent = box.querySelector("[data-famsent]");
        const pick = () => { const r = box.querySelector("input[type=radio]:checked"); return r ? r.value : ""; };
        const upd = () => {
          const c = pick(), name = spk.value.trim().replace(/\s+/g, " ");
          spk.hidden = c !== "permission";
          ok.disabled = !(c === "own" || (c === "permission" && name.replace(/[^\p{L}\p{N}]/gu, "").length >= 2));
          sent.innerHTML = c ? th("myvoices.consent.you_confirm", {sentence: c === "own" ? (fish.consent_own || OWN_EN) : perm.replace("{speaker}", name || "<" + t("myvoices.consent.their_name") + ">")}) : "";
        };
        box.querySelectorAll("input[type=radio]").forEach(r => r.onchange = upd); spk.oninput = upd;
        ok.onclick = async () => {
          ok.disabled = true; msg.className = "mvm"; msg.textContent = t("myvoices.saving");
          try { await post(`/api/voices/fish/account/${encodeURIComponent(mid)}`, {consent: pick(), speaker: pick() === "permission" ? spk.value.trim() : ""}); if (onDone) onDone(); }
          catch (e) { msg.className = "mverr"; msg.textContent = e.message; upd(); }
        };
      });
    },
    fishWire(root, voices, fish, onDone) {
      if (!root || !fish || !fish.enabled) return;
      style();
      root.querySelectorAll("[data-fishgo]").forEach(b => b.onclick = () => {
        const box = b.closest("[data-fishv]"), p = box.querySelector("[data-fishp]"), msg = box.querySelector("[data-fishmsg]");
        const v = voices.find(x => x.id === b.dataset.fishgo); if (!v || !v.fish_optin) return;
        b.hidden = true; p.hidden = false;
        p.innerHTML = `<div class="mvfp"><b>${th("myvoices.fish.before", {name: v.name})}</b><ul>${(fish.terms || []).map(x => `<li>${E(x)}</li>`).join("")}</ul>
          <label class="mvopt"><input type="checkbox" data-fishok><span>${E(v.fish_optin)}</span></label>
          <div class="mvrow"><button class="mvb p s" type="button" data-fishup disabled>${th("myvoices.fish.upload")}</button><button class="mvb s" type="button" data-fishno>${th("common.cancel")}</button></div></div>`;
        const ok = p.querySelector("[data-fishok]"), up = p.querySelector("[data-fishup]");
        ok.onchange = () => { up.disabled = !ok.checked; };
        p.querySelector("[data-fishno]").onclick = () => { p.hidden = true; p.innerHTML = ""; b.hidden = false; msg.textContent = ""; };
        up.onclick = async () => {
          if (!ok.checked) return;
          up.disabled = ok.disabled = true; msg.className = "mvm"; msg.textContent = t("myvoices.fish.uploading");
          try {
            const tk = await post(`/api/voices/${encodeURIComponent(v.id)}/fish`, {agree: v.fish_optin});
            await poll(tk.task, x => { if (x.msg) msg.textContent = x.msg; });
            msg.className = "mvok"; msg.textContent = t("myvoices.fish.done", {name: v.name});
            if (onDone) onDone();
          } catch (e) { msg.className = "mverr"; msg.textContent = e.message; ok.disabled = false; up.disabled = !ok.checked; }
        };
      });
      root.querySelectorAll("[data-fishrm]").forEach(b => b.onclick = async () => {
        const v = voices.find(x => x.id === b.dataset.fishrm); if (!v) return;
        if (!await ask(t("myvoices.fish.ask_remove", {name: v.name}), {ok: t("common.delete"), danger: true})) return;
        const msg = b.closest("[data-fishv]").querySelector("[data-fishmsg]"); b.disabled = true;
        try {
          const r = await J(`/api/voices/${encodeURIComponent(v.id)}/fish`, {method: "DELETE"});
          msg.className = "mvm"; msg.textContent = r.pending ? t("myvoices.fish.removed_pending") : t("myvoices.fish.removed");
          if (onDone) onDone();
        } catch (e) { msg.className = "mverr"; msg.textContent = e.message; b.disabled = false; }
      });
    },

    /* the dialog: my saved voices (play / delete) + add a new one; onSaved(id) after a voice was saved */
    async open(onSaved) {
      style();
      const d = document.createElement("div"); d.className = "mvd";
      d.innerHTML = `<div class="mvbox"><div class="mvhd"><h3>My voices</h3><button class="mvx" title="${E(t("common.close"))}">&times;</button></div>
        <p class="mvm">${th("myvoices.dlg.lead")}</p>
        <div data-k="setup"></div><div data-k="fishst"></div><div data-k="list"></div><div data-k="fishacct"></div>
        <h4>${th("myvoices.dlg.add")}</h4>
        <div class="mvtabs"><button class="mvb on" data-t="file">${th("myvoices.dlg.tab_file")}</button><button class="mvb" data-t="rec">${th("myvoices.dlg.tab_rec")}</button><button class="mvb" data-t="yt">${th("myvoices.dlg.tab_yt")}</button></div>
        <div data-k="file"><input type="file" data-focus="voice-upload" accept="audio/*,video/*,.mp3,.wav,.m4a,.ogg,.webm,.flac" style="color:var(--mut,#8f99ad)"><div class="mvm" style="margin-top:4px">${th("myvoices.dlg.file_hint")}</div></div>
        <div data-k="rec" hidden><div class="mvm">${th("myvoices.dlg.read_aloud")}</div>
          <div class="mvread" data-k="readme"></div>
          <div class="mvrow"><button class="mvb rec" data-k="recbtn">${th("myvoices.rec.record")}</button><span class="mvm" data-k="rectime"></span></div>
          <audio data-k="recplay" controls hidden></audio></div>
        <div data-k="yt" hidden><label class="mvl" style="margin-top:2px">${th("myvoices.yt.link_label")}</label>
          <input type="text" data-k="ytlink" maxlength="300" placeholder="${E(t("myvoices.yt.link_ph"))}" autocomplete="off" spellcheck="false">
          <div class="mvwarn">${th("myvoices.yt.warn")}</div>
          <label class="mvl">${th("myvoices.yt.start_label")}</label>
          <div class="mvrow"><input type="text" class="mvstart" data-k="ytstart" maxlength="9" placeholder="${E(t("myvoices.yt.start_ph"))}" autocomplete="off"><span class="mvm" style="flex:1;min-width:200px">${th("myvoices.yt.start_hint")}</span></div>
          <div class="mvm" style="margin-top:6px">${th("myvoices.yt.sound_only")}</div>
          <div class="mvrow" style="margin-top:10px"><button class="mvb" data-k="ytcheck">${th("myvoices.yt.check")}</button><span class="mvm" data-k="ytwhy">${th("myvoices.yt.check_why")}</span></div>
          <div class="mvbar" data-k="ytbar" hidden><i></i></div><div class="mvm" data-k="ytmsg" style="margin-top:6px"></div>
          <div data-k="ytres"></div></div>
        <label class="mvl">${th("myvoices.dlg.name_label")}</label><input type="text" data-k="name" maxlength="60" placeholder="${E(t("myvoices.dlg.name_ph"))}">
        <label class="mvl">${th("myvoices.dlg.lang_label")}</label><select data-k="lang"></select>
        <div data-k="langnote"></div>
        <div class="mvc"><div class="mvh" data-k="chead">${th("myvoices.consent.head_rec")}</div>
          <span class="mvsub" data-k="csub">${th("myvoices.consent.sub_rec")}</span>
          <label class="mvopt"><input type="radio" name="mvconsent" value="own" data-k="cown"><span data-k="town">${E(OWN_EN)}</span></label>
          <label class="mvopt"><input type="radio" name="mvconsent" value="permission" data-k="cperm"><span>${th("myvoices.consent.perm_label")}</span></label>
          <input type="text" data-k="speaker" maxlength="80" placeholder="${E(t("myvoices.consent.speaker_ph"))}" hidden>
          <div class="mvm" data-k="csent" style="margin-top:6px"></div></div>
        <div class="mvnote">${th("myvoices.dlg.tips")}</div>
        <div class="mvrow" style="margin-top:14px"><button class="mvb p" data-k="save" disabled>${th("myvoices.save")}</button><span class="mvm" data-k="why">${th("myvoices.why.start")}</span></div>
        <div class="mvbar" data-k="bar" hidden><i></i></div><div data-k="msg" class="mvm" style="margin-top:6px"></div>
        <audio data-k="prev" controls hidden></audio></div>`;
      document.body.appendChild(d);
      const q = k => d.querySelector(`[data-k="${k}"]`);
      let lib = null, blob = null, mode = "file", rec = null, timer = null, closed = false, setupTimer = null;
      let yt = null, ytBusy = false, saving = false;     // yt = the last check {key, link, start, check} (Save needs an OK one)
      const close = () => { closed = true; clearInterval(setupTimer); try { rec && rec.state !== "inactive" && rec.stop(); } catch (e) {} d.remove(); };
      d.querySelector(".mvx").onclick = close;
      d.addEventListener("click", e => { if (e.target === d) close(); });
      const fileIn = q("file").querySelector("input");
      const consent = () => q("cown").checked ? "own" : q("cperm").checked ? "permission" : "";
      const ytKey = () => [q("ytlink").value.trim(), q("ytstart").value.trim(), q("lang").value].join("|");   // the save = exactly what was checked
      const ytOk = () => !!(yt && yt.key === ytKey() && yt.check && yt.check.ok);
      const resetConsent = () => { q("cown").checked = false; q("cperm").checked = false; q("speaker").value = ""; q("speaker").hidden = true; sentence(); };
      // the exact sentence the member confirms (stored with the voice word for word)
      function sentence() {
        const c = consent(), spk = q("speaker").value.trim().replace(/\s+/g, " ");
        const own = (lib && lib.consent_own) || OWN_EN;
        const perm = ((lib && lib.consent_permission) || PERM_EN).replace("{speaker}", spk || "<" + t("myvoices.consent.their_name") + ">");
        q("csent").innerHTML = c ? th("myvoices.consent.you_confirm", {sentence: c === "own" ? own : perm}) : "";
      }
      function consentHead() {
        const y = mode === "yt";
        q("chead").textContent = y ? t("myvoices.consent.head_yt") : t("myvoices.consent.head_rec");
        q("csub").textContent = y ? t("myvoices.consent.sub_yt") : t("myvoices.consent.sub_rec");
      }
      const ready = () => {
        // YouTube: the member says whose voice it is only AFTER the check showed the video's title + channel
        const lockC = mode === "yt" && !ytOk();
        if (lockC && consent()) resetConsent();
        q("cown").disabled = q("cperm").disabled = lockC;
        if (lockC) q("csent").textContent = t("myvoices.consent.check_first");
        else sentence();
        const has = mode === "file" ? !!(fileIn.files && fileIn.files[0]) : mode === "rec" ? !!blob : ytOk();
        const c = consent(), spk = q("speaker").value.trim();
        const cOk = c === "own" || (c === "permission" && spk.replace(/[^\p{L}\p{N}]/gu, "").length >= 2);
        const ok = has && !saving && !ytBusy && q("name").value.trim() && cOk && lib && (lib.engine.ready || lib.voicebox.clone);
        q("save").disabled = !ok;
        const ytNeed = () => ytBusy ? t("myvoices.why.yt_wait") : !q("ytlink").value.trim() ? t("myvoices.why.yt_paste")
          : yt && yt.key === ytKey() && yt.check && !yt.check.ok ? t("myvoices.why.yt_problem")
          : t("myvoices.why.yt_check");
        q("why").textContent = saving ? "" : ok ? t("myvoices.why.ready") : !lib ? "" : !(lib.engine.ready || lib.voicebox.clone) ? t("myvoices.why.setup")
          : !has ? (mode === "file" ? t("myvoices.why.file") : mode === "rec" ? t("myvoices.why.rec") : ytNeed()) : !q("name").value.trim() ? t("myvoices.why.name")
          : !c ? t("myvoices.why.whose") : t("myvoices.why.speaker");
        q("ytcheck").disabled = ytBusy || saving || !q("ytlink").value.trim();
      };
      d.querySelectorAll(".mvtabs .mvb").forEach(b => b.onclick = () => {
        mode = b.dataset.t; d.querySelectorAll(".mvtabs .mvb").forEach(x => x.classList.toggle("on", x === b));
        q("file").hidden = mode !== "file"; q("rec").hidden = mode !== "rec"; q("yt").hidden = mode !== "yt";
        consentHead(); resetConsent(); ready();
      });
      // a new file / a new recording / a new link = a new voice: the consent of the previous one never carries over
      fileIn.onchange = () => { const f = fileIn.files[0]; resetConsent(); if (f && !q("name").value) q("name").value = t("myvoices.default_name"); ready(); };
      const ytChanged = () => {
        if (yt && yt.key !== ytKey()) { yt = null; q("ytres").innerHTML = ""; q("ytmsg").textContent = ""; resetConsent(); }
        ready();
      };
      ["ytlink", "ytstart"].forEach(k => q(k).addEventListener("input", ytChanged));
      q("lang").addEventListener("change", ytChanged);
      q("ytlink").addEventListener("keydown", e => { if (e.key === "Enter" && !q("ytcheck").disabled) q("ytcheck").click(); });
      ["name", "speaker"].forEach(k => q(k).addEventListener("input", () => { sentence(); ready(); }));
      [q("cown"), q("cperm")].forEach(r => r.addEventListener("change", () => { q("speaker").hidden = !q("cperm").checked; if (q("cperm").checked) q("speaker").focus(); sentence(); ready(); }));
      // "Check it": a dry run in a background job (sound only, nothing saved) -> title + channel, the part it picked, verdict
      const hms = s => I18N.clock(+s || 0);        // 83 -> "1:23", 3725 -> "1:02:05"
      function ytCard(c) {
        const v = c.video || {}, ok = !!c.ok;
        const ud = String(v.upload_date || ""), day = /^\d{8}$/.test(ud) ? `${ud.slice(0, 4)}-${ud.slice(4, 6)}-${ud.slice(6)}` : /^\d{4}-\d{2}-\d{2}$/.test(ud) ? ud : "";
        const by = [v.channel ? th("myvoices.yt.by", {channel: v.channel}) : "", v.handle ? `(${E(v.handle)})` : ""].filter(Boolean).join(" ");
        const meta = [by, c.duration_hms ? E(c.duration_hms) : "", day ? th("myvoices.yt.posted", {date: day}) : ""].filter(Boolean).join(" · ");
        const rows = [], secs = x => Math.round(x * 10) / 10;
        if (c.sample) { const from = hms(c.sample[0]), to = hms(c.sample[1]);
          rows.push(c.speech_s != null ? th("myvoices.yt.part_speech", {from, to, speech: secs(c.speech_s)}) : th("myvoices.yt.part", {from, to})); }
        if (c.windows && c.windows.length) {
          const ws = I18N.raw(c.windows.map((w, i) => (c.windows_cached || [])[i] ? th("myvoices.yt.window_cached", {from: hms(w[0]), to: hms(w[1])}) : E(hms(w[0]) + "-" + hms(w[1]))).join(", "));
          rows.push(c.audio_used_s != null ? th("myvoices.yt.listened_total", {windows: ws, total: c.audio_used_s}) : th("myvoices.yt.listened", {windows: ws}));
        }
        if (c.music_db != null) rows.push(th("myvoices.yt.music_db", {db: Math.round(c.music_db)}));
        if (c.second_speaker != null) rows.push(c.second_speaker ? th("myvoices.yt.second_yes") : th("myvoices.yt.second_no"));
        return `<div class="mvyt ${ok ? "ok" : "bad"}"><div class="mvvt">${v.title ? E(v.title) : th("myvoices.yt.your_video")}</div>${meta ? `<div class="mvm">${meta}</div>` : ""}
          ${rows.length ? `<ul>${rows.map(r => `<li>${r}</li>`).join("")}</ul>` : ""}
          <div class="mvverd ${ok ? "mvok" : "mverr"}">${ok ? th("myvoices.yt.ok") : th("myvoices.yt.problem", {problem: c.problem || c.verdict || t("myvoices.yt.cannot")})}</div>
          ${c.advice ? `<div class="mvm">${E(c.advice)}</div>` : ""}
          ${c.sample_url ? `<audio controls preload="none" src="${E(c.sample_url)}"></audio><div class="mvm">${th("myvoices.yt.listen")}</div>` : ""}
          ${ok ? `<div class="mvm" style="margin-top:6px">${th("myvoices.yt.is_yours")}</div>` : ""}</div>`;
      }
      q("ytcheck").onclick = async () => {
        const link = q("ytlink").value.trim(), start = q("ytstart").value.trim(), key = ytKey();
        if (!link || ytBusy) return;
        ytBusy = true; yt = null; resetConsent(); q("ytres").innerHTML = ""; q("ytlink").disabled = q("ytstart").disabled = q("lang").disabled = true;
        q("ytbar").hidden = false; const bar = q("ytbar").querySelector("i"); bar.style.width = "0%";
        q("ytmsg").className = "mvm"; q("ytmsg").textContent = t("myvoices.yt.starting"); ready();
        try {
          const tk = await post("/api/voices/youtube/check", {link, start, language: q("lang").value, name: q("name").value.trim()});
          const r = await poll(tk.task, x => { bar.style.width = (x.pct || 0) + "%"; q("ytmsg").textContent = x.msg || ""; });
          const c = r.check || {};
          yt = {key, link, start, check: c};
          q("ytres").innerHTML = ytCard(c); q("ytmsg").textContent = "";
          if (c.ok && !q("name").value.trim()) q("name").value = t("myvoices.default_name");
        } catch (e) {
          q("ytmsg").textContent = ""; q("ytres").innerHTML = `<div class="mvyt bad"><div class="mvverd mverr">${E(e.message)}</div></div>`;
        }
        ytBusy = false; q("ytbar").hidden = true; q("ytlink").disabled = q("ytstart").disabled = q("lang").disabled = false; ready();
      };
      q("lang").onchange = () => langNote();
      function langNote() {
        if (!lib) return; const c = q("lang").value, L = lib.languages.find(x => x.code === c);
        q("langnote").innerHTML = lib.engine.ready && L && !L.ready
          ? `<div class="mvnote">${th("myvoices.lang_needs", {lang: LN(L), gb: lib.engine.multilingual_gb ?? ""})} <button class="mvb s" data-k="mtl">${th("myvoices.lang_add")}</button></div>` : "";
        const b = q("mtl"); if (b) b.onclick = () => startSetup(true);
      }
      // recording in the browser (MediaRecorder; http://localhost counts as a secure page)
      q("recbtn").onclick = async () => {
        if (rec && rec.state === "recording") { rec.stop(); return; }
        let st;
        try { st = await navigator.mediaDevices.getUserMedia({audio: {echoCancellation: false, noiseSuppression: false, autoGainControl: true}}); }
        catch (e) { q("rectime").innerHTML = `<span class="mverr">${th("myvoices.rec.no_mic", {error: e.message})}</span>`; return; }
        const mt = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg"].find(x => window.MediaRecorder && MediaRecorder.isTypeSupported(x)) || "";
        const parts = []; rec = new MediaRecorder(st, mt ? {mimeType: mt} : undefined);
        rec.ondataavailable = e => { if (e.data && e.data.size) parts.push(e.data); };
        rec.onstop = () => {
          st.getTracks().forEach(x => x.stop()); clearInterval(timer);
          blob = new Blob(parts, {type: rec.mimeType || mt || "audio/webm"});
          q("recplay").src = URL.createObjectURL(blob); q("recplay").hidden = false;
          q("recbtn").innerHTML = th("myvoices.rec.again"); q("recbtn").classList.add("rec");
          resetConsent(); if (!q("name").value) q("name").value = t("myvoices.default_name"); ready();
        };
        blob = null; resetConsent(); ready(); rec.start(250); const t0 = Date.now();
        q("recbtn").innerHTML = th("myvoices.rec.stop"); q("recplay").hidden = true;
        timer = setInterval(() => { const s = Math.round((Date.now() - t0) / 1000);
          q("rectime").textContent = s < 12 ? t("myvoices.rec.time_short", {s: s}) : s > 60 ? t("myvoices.rec.time_long", {s: s}) : t("myvoices.rec.time", {s: s});
          if (s >= 90) rec.stop(); }, 300);
      };
      async function startSetup(multi) {
        try { await post("/api/voices/setup", {multilingual: !!multi}); } catch (e) { say(e.message); }
        load();
      }
      function setupBox() {
        const s = lib.engine, vb = lib.voicebox, el = q("setup");
        if (s.ready && !s.running) {
          el.innerHTML = `<div class="mvnote">${lib.per_1000_words_min ? th("myvoices.setup.ready_speed", {device: s.device || "", min: lib.per_1000_words_min}) : th("myvoices.setup.ready", {device: s.device || ""})}${vb.clone ? " " + th("voices.eng.vb_too") : ""}</div>`;
          clearInterval(setupTimer); setupTimer = null; return;
        }
        if (s.running) {
          el.innerHTML = `<div class="mvnote">${th("myvoices.setup.running")}<div class="mvlog">${E((s.log || []).join("\n"))}</div></div>`;
          if (!setupTimer) setupTimer = setInterval(async () => { if (closed) return; try { const st = await J("/api/voices/setup"); lib.engine = Object.assign(lib.engine, st); if (st.ready && !st.running) { load(); } else setupBox(); } catch (e) {} }, 3000);
          return;
        }
        if (s.mac_intel) { el.innerHTML = `<div class="mvnote">${th("myvoices.setup.mac_intel")}</div>`; return; }
        el.innerHTML = `<div class="mvnote">${vb.clone ? th("myvoices.setup.vb_now") + " " : ""}${th("myvoices.setup.needed", {gb: s.download_gb ?? ""})}
          ${s.gpu ? th("myvoices.setup.nvidia", {gpu: s.gpu}) : th("myvoices.setup.no_nvidia")}
          <div class="mvrow" style="margin-top:8px"><button class="mvb p s" data-k="setupbtn">${th("voices.setup_btn")}</button><span class="mvm">${th("myvoices.setup.or_claude")}</span></div>
          ${(s.log || []).length ? `<div class="mvlog">${E(s.log.join("\n"))}</div>` : ""}</div>`;
        q("setupbtn").onclick = () => startSetup(false);
      }
      function consentLine(v) {
        const when = (v.consent_at || "").replace("T", " ").replace("Z", "");
        const y = v.youtube || {};
        const title = y.title || y.url || "";
        const src = v.source === "youtube" ? (y.channel ? th("myvoices.cons.src_yt_by", {title, channel: y.channel}) : th("myvoices.cons.src_yt", {title}))
                                             + (y.handle ? " (" + E(y.handle) + ")" : "")
          : v.source === "recording" ? th("myvoices.cons.src_rec") : th("myvoices.cons.src_upload");
        return th("myvoices.cons.line", {text: v.consent_text ?? "", who: v.consent_by || t("myvoices.cons.the_member"), when, src: I18N.raw(src)});
      }
      function listBox() {
        const vs = lib.voices;
        q("list").innerHTML = vs.length ? `<h4>${th("voices.saved")}</h4>` + vs.map(v => `<div class="mvv"><b>${E(v.name)}</b><span class="mvm">${th("myvoices.list.lang_added", {lang: LN({code: v.language, name: v.language_name}), date: (v.created || "").slice(0, 10)})}</span>
          <button class="mvb s" data-play="${E(v.id)}">${th("voices.hear")}</button><button class="mvb s" data-del="${E(v.id)}">${th("common.delete")}</button>
          <span class="mvcons">${consentLine(v)}</span>${MV.fishHTML(v, lib.fish)}</div>`).join("") : "";
        MV.fishWire(q("list"), vs, lib.fish, load);
        q("list").querySelectorAll("[data-play]").forEach(b => b.onclick = () => hear(b.dataset.play, b));
        q("list").querySelectorAll("[data-del]").forEach(b => b.onclick = async () => {
          const v = vs.find(x => x.id === b.dataset.del);
          if (!await ask(t("myvoices.del.ask", {name: v.name}), {ok: t("common.delete"), danger: true})) return;
          try {
            const r = await J("/api/voices/" + encodeURIComponent(v.id), {method: "DELETE"});
            if (r.voicebox_pending) say(t("myvoices.del.done_vb", {name: v.name}));
            if (r.fish_pending) say(t("myvoices.del.done_fish", {name: v.name}));
          } catch (e) { say(e.message); }
          load();
        });
      }
      async function hear(id, btn) {
        const old = btn.innerHTML; btn.disabled = true; btn.textContent = t("voices.speaking");
        try {
          const tk = await post(`/api/voices/${encodeURIComponent(id)}/preview`, {});
          /* waiting for the other voice job: x.waiting (a newer studio) or its English message (the server's text is not translated yet) */
          const r = await poll(tk.task, x => { if (x.msg && (x.waiting || /^Waiting/.test(x.msg))) { btn.textContent = t("voices.waiting"); btn.title = x.msg; } });
          const a = new Audio(r.url); a.play();
        }
        catch (e) { say(e.message); }
        btn.disabled = false; btn.innerHTML = old; btn.title = "";
      }
      async function load() {
        try { lib = await J("/api/voices/library"); } catch (e) { q("setup").innerHTML = `<div class="mverr">${E(e.message)}</div>`; return; }
        if (closed) return;
        q("readme").textContent = lib.read_me; q("town").textContent = lib.consent_own || OWN_EN;
        const cur = q("lang").value || "en";
        q("lang").innerHTML = lib.languages.map(l => `<option value="${l.code}">${E(LN(l))}</option>`).join(""); q("lang").value = cur;
        setupBox(); listBox(); langNote(); sentence(); ready();
        const fl = MV.fishLine(lib.fish); q("fishst").innerHTML = fl ? `<div class="mvnote">${fl}</div>` : "";
        q("fishacct").innerHTML = MV.fishAccountHTML(lib.fish); MV.fishAccountWire(q("fishacct"), lib.fish, load);
      }
      q("save").onclick = async () => {
        const fd = new FormData(), y = mode === "yt";
        if (y) { if (!ytOk()) { ready(); return; } fd.append("link", yt.link); fd.append("start", yt.start); }
        else if (mode === "file") fd.append("audio", fileIn.files[0]);
        else { const ext = (blob.type.includes("mp4") ? ".m4a" : blob.type.includes("ogg") ? ".ogg" : ".webm"); fd.append("audio", blob, "recording" + ext); }
        fd.append("name", q("name").value.trim()); fd.append("language", q("lang").value);
        fd.append("consent", consent()); fd.append("speaker", consent() === "permission" ? q("speaker").value.trim() : "");
        if (!y) fd.append("source", mode === "rec" ? "recording" : "upload");
        saving = true; ready(); q("bar").hidden = false; q("msg").className = "mvm"; q("msg").textContent = y ? t("voices.starting") : t("myvoices.uploading");
        const bar = q("bar").querySelector("i"); bar.style.width = "0%";
        try {
          const tk = await J("/api/voices/add", {method: "POST", body: fd});
          const r = await poll(tk.task, x => { bar.style.width = (x.pct || 0) + "%"; q("msg").textContent = x.msg || ""; });
          // saved: the next voice needs its own file / recording / link, name and consent - nothing carries over
          saving = false;
          resetConsent(); fileIn.value = ""; blob = null; q("recplay").hidden = true; q("name").value = "";
          yt = null; q("ytlink").value = ""; q("ytstart").value = ""; q("ytres").innerHTML = ""; q("ytmsg").textContent = "";
          q("msg").className = "mvok"; q("msg").textContent = t("myvoices.saved_playing", {name: r.voice.name});
          if (onSaved) onSaved(r.voice.id);
          load();
          try { const p = await post(`/api/voices/${encodeURIComponent(r.voice.id)}/preview`, {}); const pr = await poll(p.task); q("prev").src = pr.url; q("prev").hidden = false; q("prev").play().catch(() => {}); q("msg").textContent = t("myvoices.saved_listen", {name: r.voice.name}); }
          catch (e) { q("msg").textContent += " " + t("myvoices.test_failed", {error: e.message}); }
        } catch (e) { saving = false; q("msg").className = "mverr"; q("msg").textContent = e.message; ready(); }
        saving = false; q("bar").hidden = true; ready();
      };
      load();
    }
  };
  // "Hear this voice" next to a voice picker (HOME's script tab - the Editor window has its own): one click plays the picked
  // voice's sample (GET /api/voices/sample: a free voice is made once and kept, a cloned voice = its saved preview), a second stops it
  MV.hearButton = function (sel, btn, msg) {
    if (!sel || !btn || btn.dataset.hear) return;
    btn.dataset.hear = "1";
    let cur = null;
    const end = (x, m) => { if (x && x !== cur) return; cur = null; btn.textContent = t("ed.new.hear"); if (msg) msg.textContent = m || ""; };
    btn.addEventListener("click", () => {
      if (cur) { try { cur.pause(); } catch (e) {} return end(null, ""); }
      if (!sel.value) return;
      const x = new Audio();
      x.src = "/api/voices/sample?voice=" + encodeURIComponent(sel.value);
      cur = x;
      btn.textContent = t("ed.new.hear_wait"); if (msg) msg.textContent = "";
      x.addEventListener("playing", () => { if (cur === x) btn.textContent = t("ed.new.hear_stop"); });
      x.addEventListener("ended", () => end(x, ""));
      x.addEventListener("error", () => end(x, t("ed.new.hear_none")));
      const pr = x.play();
      if (pr && pr.catch) pr.catch(() => end(x, t("ed.new.hear_none")));
    });
    sel.addEventListener("change", () => { if (cur) { try { cur.pause(); } catch (e) {} } end(null, ""); });
  };
  window.MyVoices = MV;
})();
