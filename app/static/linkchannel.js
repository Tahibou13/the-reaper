// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* Link your channel (BETA) - the first card on HOME, right under the hero (handoff 2026-11-20-autopilot-full-loop, part 2):
   app/aplink_api.py -> studio/aplink.py. Three states (GET /api/link "stage"):
   - "offer": the member gives 3 things - 1. the channel link, 2. where the channel is signed in, 3. posting: YouTube's three
     questions (only the member answers them - the SAME form as every Post on YouTube box: PostBox.qs) + the posting switch shown ON
     ("Link for analytics only" turns it off) + "Let Claude read my YouTube Studio numbers". Link my channel / Set it up later.
     A member with no channel yet: "Don't know where to start?" (Ideation -> step 0).
   - "later": one small line ("Link it" opens the same form) - never a popup, never a reminder.
   - "linked": "Your channel: <name>" - 1. your channel, 2. your niche right now (My feeds), 3. your first video with ITS reason in
     real numbers (Autopilot's next pick), "Make this video" (Autopilot's own POST /api/autopilot/idea/<key>/make; a member with no
     style or voice saved picks them once here) and 3 other ideas; posting = the Autopilot page's own switch (PostBox.apSwitch);
     Change / Unlink.
   It asks again every 6 s while the card is being set up (its first 5 minutes) or the niche is being read, every 30 s while a video
   is queued or being made, else once a minute (the AI tab's one line: once a minute); it never repaints under a field being typed in. Every word through t() / th() / tn() (link.*, 7 languages). The studio never posts by itself: the member's
   own Claude does, in the member's own browser, only with the switch on.
   Claude shows the card with python -m app.open --pane --at link-channel (app/places.py): focus.js rings the channel-link box, or
   the Link it / Change button that shows it - never Link my channel, the posting switch or Studio reading (the member's yes). */
(function () {
  "use strict";
  const box = document.getElementById("linkCard");
  if (!box) return;
  const ASSIST = box.dataset.mode === "assist";             // the AI assistant tab's Your channel page (BETA): linked = one line - that
                                                            // page shows the channel, its numbers and the next video itself
  const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const J = {"Content-Type": "application/json"};
  const U = "lnk";                                          // the radios' id of PostBox.qs on this card
  const OWN = "own";                                        // studio/autopilot.py OWN: the member uploads their own voice-over
  const S = {v: null, f: null, edit: false, open: false, busy: false, msg: "", kind: "", more: false, look: null, lk: {}, poll: 0, sig: ""};
  const CSS = `
  .lnkc{margin:22px 0 0;border:1.5px solid var(--acc,#ffd23f);border-radius:16px;padding:18px 20px;background:var(--panel,#10131b);
    text-align:start;font-size:13.5px;box-shadow:0 0 0 4px rgba(255,210,63,.06)}
  .lnkc.lnk-line{border:1px dashed var(--line,#252b3a);box-shadow:none;padding:10px 16px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
  .lnk-hd{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.lnk-hd b{font-size:18px}
  .lnk-beta{font-size:11px;font-weight:900;letter-spacing:.06em;border:1px solid var(--line,#252b3a);border-radius:6px;padding:1px 6px;color:var(--mut,#8f99ad)}
  .lnk-sub,.lnk-n{color:var(--mut,#8f99ad);font-size:12.5px;line-height:1.5;margin:4px 0 0}
  .lnk-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px 18px;margin-top:14px}
  .lnk-grid label.lnk-l,.lnk-l{display:block;font-weight:700;margin:0 0 6px}
  .lnkc input[type=text],.lnkc select{width:100%;box-sizing:border-box;background:var(--nd0,#05070b);color:var(--tx,#f2f4f9);
    border:1px solid var(--line,#252b3a);border-radius:10px;padding:9px 11px;font:13.5px system-ui,sans-serif}
  .lnkc .pbx-row select{width:auto}.lnkc .pbx-row label{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
  .lnk-br .pbx-row{margin-top:0}.lnk-br .pbx-row label{font-size:0;gap:0;flex:1 1 220px}.lnk-br .pbx-row select{width:100%;font-size:13.5px}
  .lnk-br .pbx-row input.pbx-prof{flex:1 1 180px;font-size:13.5px}
  .lnk-q{margin-top:14px}
  .lnk-post{display:flex;gap:12px;align-items:flex-start;margin-top:14px;border:1px solid var(--line,#252b3a);border-radius:12px;
    padding:11px 14px;background:rgba(46,229,157,.05)}.lnk-post.off{background:transparent}
  .lnk-post p{margin:0;line-height:1.5}.lnk-post p+p{margin-top:5px}
  .lnk-sw{position:relative;flex:none;width:42px;height:24px;margin-top:1px;cursor:pointer}.lnk-sw input{position:absolute;opacity:0;inset:0;margin:0;cursor:pointer}
  .lnk-sw span{position:absolute;inset:0;border-radius:999px;background:var(--line,#252b3a);transition:background .15s}
  .lnk-sw span:after{content:"";position:absolute;top:3px;inset-inline-start:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:inset-inline-start .15s}
  .lnk-sw input:checked+span{background:var(--ok,#2ee59d)}.lnk-sw input:checked+span:after{inset-inline-start:21px}
  .lnk-sw input:focus-visible+span{outline:2px solid var(--acc,#ffd23f);outline-offset:2px}
  .lnk-tick{display:flex;gap:8px;align-items:flex-start;margin-top:12px;cursor:pointer;line-height:1.45}.lnk-tick input{margin-top:3px}
  .lnk-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:14px}
  .lnk-go,.lnk-b,.lnk-mk{border-radius:10px;padding:10px 18px;font:800 14px system-ui,sans-serif;cursor:pointer;border:1px solid var(--line,#252b3a);
    background:var(--panel2,#161a25);color:var(--tx,#f2f4f9)}
  .lnk-go{background:var(--acc,#ffd23f);border-color:var(--acc,#ffd23f);color:#111}.lnk-mk{background:var(--pink,#ff4f9a);border-color:var(--pink,#ff4f9a);color:#fff}
  .lnk-go:disabled,.lnk-b:disabled,.lnk-mk:disabled{opacity:.55;cursor:default}
  .lnk-a{background:none;border:0;padding:0;color:var(--cyan,#3ad7ff);text-decoration:underline;cursor:pointer;font:inherit}
  .lnk-steps{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:14px}
  .lnk-st{border:1px solid var(--line,#252b3a);border-radius:12px;padding:10px 12px;line-height:1.45}
  .lnk-st b{display:block;margin-bottom:3px}.lnk-st.done{border-color:rgba(46,229,157,.55)}.lnk-st.work{border-color:var(--run,#5ab8ff)}
  .lnk-st.work b:after{content:"";display:inline-block;width:9px;height:9px;margin-inline-start:7px;border-radius:50%;border:2px solid var(--run,#5ab8ff);
    border-inline-end-color:transparent;animation:lnkspin .9s linear infinite;vertical-align:-1px}
  @keyframes lnkspin{to{transform:rotate(360deg)}}@media (prefers-reduced-motion:reduce){.lnk-st.work b:after{animation:none}}
  .lnk-first{margin-top:14px;border:1px solid var(--line,#252b3a);border-radius:12px;padding:14px 16px;background:rgba(255,255,255,.015)}
  .lnk-subj{font-size:16px;font-weight:800;line-height:1.35;unicode-bidi:plaintext}
  .lnk-pick{font-size:11px;font-weight:800;color:#111;background:var(--acc,#ffd23f);border-radius:999px;padding:1px 8px;margin-inline-start:8px;vertical-align:2px}
  .lnk-why{margin:8px 0 0;padding-inline-start:18px;line-height:1.5}.lnk-why li{margin:3px 0}
  .lnk-oth{margin-top:12px;border-top:1px solid var(--line,#252b3a);padding-top:6px}
  .lnk-o{display:flex;gap:12px;align-items:center;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--line,#252b3a)}.lnk-o:last-child{border-bottom:0}
  .lnk-o b{display:block;font-size:13.5px;unicode-bidi:plaintext}.lnk-o .lnk-b{padding:7px 12px;font-size:12.5px;flex:none}
  .lnk-look{margin-top:12px;display:grid;grid-template-columns:1fr 1fr;gap:10px 14px}.lnk-look .lnk-n,.lnk-look .lnk-row{grid-column:1/-1;margin-top:0}
  .lnk-ok{color:var(--ok,#2ee59d);margin-top:10px}.lnk-msg{margin-top:10px;font-size:13px}.lnk-msg.err{color:var(--err,#ff6b6b)}.lnk-msg.ok{color:var(--ok,#2ee59d)}
  .lnk-foot{margin-top:12px;font-size:12.5px;color:var(--mut,#8f99ad)}.lnk-foot .lnk-a{font-size:12.5px}
  #lnkSw{margin-top:8px}
  @media(max-width:760px){.lnk-grid,.lnk-steps,.lnk-look{grid-template-columns:1fr}.lnkc{padding:14px}}`;

  function css() {
    if (document.getElementById("linkchannel-css")) return;
    const s = document.createElement("style"); s.id = "linkchannel-css"; s.textContent = CSS; document.head.appendChild(s);
  }
  const PB = () => window.PostBox && PostBox.qs ? PostBox : null;
  /* .lnk-br: the "2. Where your channel is signed in" heading names the picker, so the picker's own label text is kept at size 0
     (still read by screen readers) */

  /* the form's values: what the member has picked so far (kept across repaints) */
  /* posting: shown ON for a new link (the owner: "Linked = the posting workflow is on"), the member's saved choice once they linked
     before (v.relink - after an Unlink it stays off: 2026-11-23, A7); Studio reading: ticked only once the member ticked it (off
     until they turn it on - his words never made it a default; 2026-11-22 review) */
  function fromView(v) {
    const a = v.answers || {};
    return {link: v.link || "", browser: a.browser || "", profile: a.profile || "", kids: a.kids || "", altered: a.altered || "",
            paid: a.paid || "", post: v.stage === "linked" || v.relink ? !!a.auto : true, read: !!a.read};
  }
  function readForm() {
    if (!S.f || !box.querySelector("[data-f=link]")) return;
    const g = k => box.querySelector(`[data-f=${k}]`);
    S.f.link = g("link").value.trim();
    if (g("post")) S.f.post = g("post").checked;
    if (g("read")) S.f.read = g("read").checked;
    const pb = PB();
    if (pb) {
      const q = pb.qsValues(box, U);
      for (const k of ["kids", "altered", "paid"]) if (box.querySelector(`input[name="pb${k[0]}${U}"]`)) S.f[k] = q[k];
      if (box.querySelector(".pbx-br")) { S.f.browser = q.browser; S.f.profile = q.profile; }
    }
  }

  /* the posting time ("17:00", the same for every video) the member's way: "5:00 PM" in English, "17:00" in French */
  function hm(s) {
    const m = /^(\d{1,2}):(\d{2})$/.exec(String(s || "17:00"));
    if (!m) return String(s || "");
    const d = new Date(); d.setHours(+m[1], +m[2], 0, 0);
    try { return I18N.time(d); } catch (e) { return String(s); }
  }

  function formHtml(v) {
    const f = S.f, pb = PB(), a = {kids: f.kids, altered: f.altered, paid: f.paid, browser: f.browser, profile: f.profile};
    const time = hm(v.posting_time);
    let h = `<div class="lnk-hd"><b>${E(t("link.title"))}</b><span class="lnk-beta">BETA</span></div>
      <p class="lnk-sub">${E(t("link.sub"))}</p>
      <div class="lnk-grid"><div><label class="lnk-l" for="lnkUrl">${E(t("link.q_channel"))}</label>
        <input type="text" id="lnkUrl" data-f="link" data-focus="link-channel" dir="ltr" autocomplete="off" spellcheck="false" placeholder="https://youtube.com/@yourchannel" value="${E(f.link)}"></div>
        <div><span class="lnk-l">${E(t("link.q_where"))}</span><div class="lnk-br">${pb ? pb.qs(a, U, "browser") : ""}</div><p class="lnk-n">${E(t("link.where_note"))}</p></div></div>`;
    h += `<div class="lnk-post${f.post ? "" : " off"}"><label class="lnk-sw"><input type="checkbox" data-f="post"${f.post ? " checked" : ""} aria-label="${E(t("link.post_title"))}"><span></span></label><div>` +
      (f.post ? `<p><b>${E(t("link.post_title"))}</b> ${E(t("link.post_any"))}</p><p>${E(t("link.post_all", {time}))}</p>
        <p><button type="button" class="lnk-a" data-a="nopost">${E(t("link.post_only"))}</button></p>`
        : `<p><b>${E(t("link.post_off_title"))}</b> ${E(t("link.post_off"))}</p><p><button type="button" class="lnk-a" data-a="post">${E(t("link.post_turn_on"))}</button></p>`) +
      `</div></div>`;
    if (f.post && pb) h += `<div class="lnk-q"><span class="lnk-l">${E(t("link.q_post"))}</span>${pb.qs(a, U, "q")}</div>`;
    h += `<label class="lnk-tick"><input type="checkbox" data-f="read"${f.read ? " checked" : ""}><span>${E(t("link.read"))}</span></label>
      <div class="lnk-row"><button type="button" class="lnk-go" data-a="go"${S.busy ? " disabled" : ""}>${E(S.busy ? t("link.linking") : S.edit ? t("common.save") : t("link.go"))}</button>` +
      (S.edit ? `<button type="button" class="lnk-b" data-a="cancel">${E(t("common.cancel"))}</button>`
              : `<button type="button" class="lnk-b" data-a="later"${S.busy ? " disabled" : ""}>${E(t("link.later"))}</button>
                 <span class="lnk-n" style="margin:0">${E(t("link.no_channel"))} <button type="button" class="lnk-a" data-a="start">${E(t("ideation.start_title"))}</button> ${E(t("link.start_why"))}</span>`) +
      `</div>`;
    return h + msgHtml();
  }

  function laterHtml() {
    return `<span aria-hidden="true">🔗</span><b>${E(t("link.title"))}</b><span class="lnk-beta">BETA</span>
      <span class="lnk-n" style="margin:0;flex:1;min-width:200px">${E(t("link.later_line"))}</span>
      <button type="button" class="lnk-b" data-a="open" data-focus-alt="link-channel">${E(t("link.link_it"))}</button>`;
  }

  function msgHtml() { return S.msg ? `<div class="lnk-msg ${S.kind}" role="status">${E(S.msg)}</div>` : ""; }

  function assistHtml(v) {                                  /* the AI assistant tab: linked (or tracked by Autopilot) = this one line */
    const linked = v.stage === "linked";
    return `<span aria-hidden="true">🔗</span><b>${E(t("link.your", {name: v.channel}))}</b><span class="lnk-beta">BETA</span>
      <span class="lnk-n" style="margin:0;flex:1;min-width:200px">${E(linked ? t("assist.linked_line") : t("assist.tracked_line"))}</span>
      ${linked ? `<button type="button" class="lnk-a" data-a="change">${E(t("link.change"))}</button> ·
      <button type="button" class="lnk-a" data-a="unlink">${E(t("link.unlink"))}</button>` :
      `<button type="button" class="lnk-b" data-a="open">${E(t("link.link_it"))}</button>`}${msgHtml()}`;
  }

  function whyLine(w) {
    if (!w || !["ret", "ctr", "views", "niche"].includes(w.kind)) return "";
    return t(`autopilot.next.why_${w.kind}`, {n: w.n, family: w.family || "", x: w.x, channel: w.channel || t("link.a_niche_channel")});
  }

  function stepsHtml(v) {
    const y = v.you || {}, n = v.niche || {}, m = v.make || {};
    const s1 = y.read ? [t("link.s1_subs", {subs: I18N.compact(y.subs)}), t("link.s1_uploads", {n: y.uploads || 0}),
                         y.best ? t("link.s1_best", {title: y.best.title, x: y.best.x}) : "",
                         y.studio ? t("link.s1_studio") : ""].filter(Boolean).join(" · ")
                      : t("link.linking");
    const rng = n.lo === n.hi ? I18N.num(n.lo) : I18N.num(n.lo) + "-" + I18N.num(n.hi);
    let s2, c2 = "done";
    /* (Link's rules left nothing to make: the real reason + the way out, never "add 1-4 channels" - the re-review 2026-11-22) */
    if (n.wait) { s2 = t(`link.wait_${n.wait.why}`, {name: n.wait.name || ""}); c2 = ["gate", "missing", "reading", "unread"].includes(n.wait.why) ? "work" : ""; }
    else if (n.busy) { s2 = t("link.s2_busy"); c2 = "work"; }
    else if (n.outliers) s2 = t("link.s2_line", {n: n.channels, x: rng}) + (n.own ? " " + t("link.s2_own", {name: n.own}) : "");
    else if (n.link && n.read) s2 = t("link.s2_none_niche");   /* (the niche has no 2x winner yet: its own feed's best still lead) */
    else if (!n.feeds || !n.read) { s2 = n.feeds ? t("link.s2_wait") : t("link.s2_none"); c2 = n.feeds ? "work" : ""; }
    else { s2 = t("link.s2_none"); c2 = ""; }
    const s3 = m.making ? t("link.s3_making", {subject: m.making.subject}) : v.first ? t("link.s3_ready") : t("link.s3_wait");
    const c3 = m.making ? "work" : v.first ? "done" : (c2 === "work" ? "work" : "");
    const feeds = n.wait || (!n.busy && !n.outliers && n.read !== undefined && (!n.feeds || n.read))
      ? ` <button type="button" class="lnk-a" data-a="feeds">${E(t("link.s2_feeds"))}</button>` : "";
    return `<div class="lnk-steps"><div class="lnk-st ${y.read ? "done" : "work"}"><b>${E(t("link.q_channel"))}</b>${E(s1)}</div>
      <div class="lnk-st ${c2}"><b>${E(t("link.s2"))}</b>${E(s2)}${feeds}</div>
      <div class="lnk-st ${c3}"><b>${E(t("link.s3"))}</b>${E(s3)}</div></div>`;
  }

  function lookHtml(v, key) {
    const m = v.make || {}, st = m.styles || [], vo = m.voices || [];
    const so = st.map(s => `<option value="${E(s.id)}"${S.lk.style === s.id ? " selected" : ""}>${E(s.name)}</option>`).join("");
    const vv = vo.map(x => `<option value="${E(x.id)}"${S.lk.voice === x.id ? " selected" : ""}>${E(x.name)}</option>`).join("") +
      `<option value="${OWN}"${S.lk.voice === OWN ? " selected" : ""}>${E(t("autopilot.setup.voice_own"))}</option>`;
    return `<div class="lnk-look"><p class="lnk-n">${E(t("link.look_first"))}</p>
      <label><span class="lnk-l">${E(t("link.look_style"))}</span><select data-l="style"><option value="">${E(t("post.up.br_pick"))}</option>${so}</select></label>
      <label><span class="lnk-l">${E(t("link.look_voice"))}</span><select data-l="voice"><option value="">${E(t("post.up.br_pick"))}</option>${vv}</select></label>
      ${vo.length ? "" : `<p class="lnk-n">${E(t("link.look_no_voice"))}</p>`}
      <div class="lnk-row"><button type="button" class="lnk-mk" data-a="lookgo" data-k="${E(key)}"${S.busy ? " disabled" : ""}>▶ ${E(t("link.look_go"))}</button>
        <button type="button" class="lnk-b" data-a="lookno">${E(t("common.cancel"))}</button></div></div>`;
  }

  function makeBtn(v, key, big) {
    const q = (v.make || {}).queued || [];
    if (q.includes(key)) return `<span class="lnk-ok">✓ ${E(t("link.queued_short"))}</span>`;
    return `<button type="button" class="${big ? "lnk-mk" : "lnk-b"}" data-a="make" data-k="${E(key)}"${S.busy ? " disabled" : ""}>${E(t("autopilot.ideas.make"))}</button>`;
  }

  /* Claude's own researched pick (the AI assistant, kind "claude"): no winner video behind it - its reason is the numbers Claude gave
     and its link is a source, shown by its site's name (2026-11-21: the card said nothing and called the source "the video it comes from") */
  const CL = o => o && o.kind === "claude";
  function host(u) { try { return new URL(u).hostname.replace(/^www\./, ""); } catch (e) { return ""; } }
  function firstHtml(v) {
    const f = v.first, m = v.make || {};
    if (!f) return "";
    const why = CL(f) ? [t("autopilot.ideas.from_claude"), f.claude_why || ""] : [whyLine(f.why)];
    if (!CL(f) && f.xn && (!f.why || f.why.kind !== "niche")) why.push(t("link.why_niche", {x: f.xn, channel: f.channel || t("link.a_niche_channel")}));
    if (f.angle) why.push(t("autopilot.next.angle", {angle: f.angle}));
    const ref = f.ref && CL(f) ? (host(f.ref) ? `<li><a href="${E(f.ref)}" target="_blank" rel="noopener noreferrer">${E(host(f.ref))} ↗</a></li>` : "")
      : f.ref ? `<li><a href="${E(f.ref)}" target="_blank" rel="noopener noreferrer">${E(t("link.see_winner"))} ↗</a></li>` : "";
    const vo = m.own ? t("link.own_voice") : m.voice;
    const made = m.can ? (m.kind === "shorts" ? t("link.made_shorts", {voice: vo}) : t("link.made_with", {style: m.style, voice: vo})) : "";
    let h = `<div class="lnk-first"><div class="lnk-subj" dir="auto">${E(f.subject)}${f.picked ? `<span class="lnk-pick">${E(t("autopilot.next.picked"))}</span>` : ""}</div>
      ${made ? `<p class="lnk-n">${E(made)}</p>` : ""}
      <ul class="lnk-why">${why.filter(Boolean).map(x => `<li>${E(x)}</li>`).join("")}${ref}</ul>`;
    if (S.look === f.key) h += lookHtml(v, f.key);
    else h += `<div class="lnk-row">${makeBtn(v, f.key, true)}` +
      ((v.others || []).length ? `<button type="button" class="lnk-b" data-a="more">${E(S.more ? t("link.less") : t("link.more", {n: v.others.length}))}</button>` : "") + `</div>`;
    if (S.more && (v.others || []).length) h += `<div class="lnk-oth">` + v.others.map(o => `<div class="lnk-o"><div><b dir="auto">${E(o.subject)}</b>
        <span class="lnk-n">${E(CL(o) ? t("autopilot.ideas.from_claude") : t("link.why_niche", {x: o.xn || "?", channel: o.channel || t("link.a_niche_channel")}))}</span></div>
        ${S.look === o.key ? "" : makeBtn(v, o.key, false)}</div>${S.look === o.key ? lookHtml(v, o.key) : ""}`).join("") + `</div>`;
    return h + `</div>`;
  }

  function linkedHtml(v) {
    const a = v.answers || {}, y = v.you || {};
    return `<div class="lnk-hd"><b>${E(t("link.your", {name: y.name || v.channel}))}</b><span class="lnk-beta">BETA</span></div>
      <p class="lnk-sub">${E(t("link.linked_sub"))}</p>${stepsHtml(v)}${firstHtml(v)}
      <div class="lnk-post${a.auto ? "" : " off"}"><div style="flex:1;min-width:0"><p><b>${E(t("link.posting_title"))}</b> ${E(t("link.post_how", {time: hm(v.posting_time)}))}</p>
        <div id="lnkSw"></div></div></div>
      <div class="lnk-foot">${E(a.read ? t("link.foot_read_on") : t("link.foot_read_off"))}
        <button type="button" class="lnk-a" data-a="${a.read ? "readoff" : "readon"}">${E(a.read ? t("link.read_stop") : t("link.read_start"))}</button> ·
        <button type="button" class="lnk-a" data-a="ap">${E(t("link.open_ap"))}</button> ·
        <button type="button" class="lnk-a" data-a="change" data-focus-alt="link-channel">${E(t("link.change"))}</button> ·
        <button type="button" class="lnk-a" data-a="unlink">${E(t("link.unlink"))}</button></div>
      <p class="lnk-n">${E(t("link.tell_claude"))}</p>${msgHtml()}`;
  }

  function typing() {
    const a = document.activeElement;
    return !!(a && box.contains(a) && /^(INPUT|SELECT|TEXTAREA)$/.test(a.tagName) && a.type !== "checkbox" && a.type !== "radio");
  }

  function paint(force) {
    const v = S.v;
    if (!v || !v.stage) return;
    if (!force && typing()) return;                        /* never under a field being typed in: the next poll paints */
    if (S.f && box.querySelector("[data-f=link]")) readForm();
    let h, cls = "lnkc";
    if (ASSIST && !S.edit && !S.open && (v.stage === "linked" || v.has_channel)) { h = assistHtml(v); cls += " lnk-line"; }   /* a channel
       Autopilot already tracks (set up before this card existed - the real test, 2026-11-20): one line too, never the whole form */
    else if (v.stage === "linked" && !S.edit) h = linkedHtml(v);
    else if (v.stage === "later" && !S.open) { h = laterHtml(); cls += " lnk-line"; }
    else { if (!S.f) S.f = fromView(v); h = formHtml(v); }
    box.className = cls;
    box.hidden = false;
    if (h !== S.sig || !box.firstChild) {
      const sw = box.querySelector("#lnkSw");               /* the posting switch keeps its own state (questions being answered) */
      box.innerHTML = h; S.sig = h;
      const ns = box.querySelector("#lnkSw");
      if (sw && ns && sw.firstChild) ns.replaceWith(sw);
    }
    const el = box.querySelector("#lnkSw");
    if (el && window.PostBox && PostBox.apSwitch) PostBox.apSwitch(el, v.answers, () => load());
  }

  /* how soon to ask again: 6 s while the card is being set up (the first FAST_S after linking, while the channel / the niche are
     still unread) or while My feeds reads the niche - never after a read that failed (n.error) -, 30 s while a video is queued or
     being made (that takes hours: HOME is often left open all day), else once a minute. The AI tab's one line (brief: no channel /
     niche parts) once a minute too (2026-11-22 review: both polled every 6 s for good) */
  const FAST_S = 300;
  function nextPoll(v) {
    if (ASSIST || !v || v.stage !== "linked" || S.edit) return 60000;
    const n = v.niche || {}, y = v.you || {}, m = v.make || {};
    const fresh = v.linked_at && v.now && v.now - v.linked_at < FAST_S;
    if (!n.error && (n.busy || (fresh && (!y.read || (n.feeds && !n.read))))) return 6000;
    return m.making || (m.queued || []).length ? 30000 : 60000;
  }
  function schedule() {
    clearTimeout(S.poll);
    const ms = nextPoll(S.v);
    S.poll = setTimeout(() => { if (document.hidden) schedule(); else load(); }, ms);
  }

  async function load() {
    try {
      const r = await fetch(ASSIST ? "/api/link?brief=1" : "/api/link", {cache: "no-store"});
      if (r.status === 404) { clearTimeout(S.poll); return; }   /* BETA, not on for this studio (studio/flags.py link()): no card, no polling */
      const j = await r.json();
      if (r.ok && j && !j.retry && j.stage) { S.v = j; paint(); }
    } catch (e) { /* the studio restarting: the next poll tries again */ }
    schedule();
  }

  const CODES = ["bad_link", "bad_answer", "bad_browser", "no_answers", "no_browser"];
  async function post(url, body, okMsg, own) {             /* own: the answer is not the card's (Autopilot, the answers file) */
    if (S.busy) return null;
    S.busy = true; S.msg = ""; paint(true);
    let j = null;
    try {
      const r = await fetch(url, {method: "POST", headers: J, body: JSON.stringify(body || {})});
      j = await r.json();
      if (!r.ok || j.error) {
        const c = j.code || "", stopped = j.update && j.update.state === "stopped" && typeof j.error === "string";
        S.msg = stopped ? j.error :                         /* (423: the 48-hour update rule - its own words, as HOME's tmErr) */
                own ? t("link.err.failed", {error: j.error || ""}) :
                CODES.includes(c) ? t(`link.err.${c}`) :
                c === "other_channel" ? t("link.err.other_channel", {name: (S.v && S.v.channel) || ""}) :
                c === "look" ? t("link.err.look", {error: j.error || ""}) : t("link.err.read", {error: j.error || ""});
        S.kind = "err"; j = null;
      } else {
        if (j.stage) S.v = j;
        S.msg = okMsg || ""; S.kind = "ok";
      }
    } catch (e) { S.msg = t("post.no_studio"); S.kind = "err"; j = null; }
    S.busy = false; paint(true); schedule();
    return j;
  }

  async function make(key) {
    const r = await post(`/api/autopilot/idea/${encodeURIComponent(key)}/make`, {}, t("link.queued"), true);
    if (r) { S.look = null; await load(); }
  }

  function relookNote(rl) {   /* the new look: the video in the making takes it (its voice only while no voice-over is made or being
                                 spoken), or keeps its own past its render request; a failed one takes it for its Try again */
    const ls = [];
    for (const x of rl || []) {
      const o = {title: x.title || ""};
      if (x.kept) ls.push(t("link.look_kept", o));
      else if (x.switched && x.failed) ls.push(x.style && x.voice ? t("link.look_failed_both", o) : x.voice ? t("link.look_failed_voice", o) : t("link.look_failed", o));
      else if (x.switched) ls.push(x.style && x.voice ? t("link.look_switched_both", o) : x.voice ? t("link.look_switched_voice", o) : t("link.look_switched", o));
      if (x.voice_kept) ls.push(x.voice_why === "busy" ? t("link.look_voice_busy", o) : t("link.look_voice_made", o));
    }
    if (ls.length) { S.msg = [S.msg].concat(ls).filter(Boolean).join(" "); paint(true); }
  }

  box.addEventListener("change", e => {
    const f = e.target.getAttribute && e.target.getAttribute("data-f");
    if (f === "post") { readForm(); paint(true); return; }    /* posting on / off: the questions show / hide */
    const l = e.target.getAttribute && e.target.getAttribute("data-l");
    if (l) S.lk[l] = e.target.value;
  });
  box.addEventListener("input", e => { if (S.f && e.target.getAttribute && e.target.getAttribute("data-f") === "link") S.f.link = e.target.value; });

  box.addEventListener("click", async e => {
    const b = e.target.closest && e.target.closest("[data-a]");
    if (!b || !box.contains(b)) return;
    const a = b.getAttribute("data-a"), key = b.getAttribute("data-k");
    if (a === "go") {
      readForm();
      const f = S.f;
      const r = await post("/api/link", {link: f.link, browser: f.browser, profile: f.profile, kids: f.kids, altered: f.altered,
                                          paid: f.paid, post: !!f.post, read: !!f.read}, t("link.linked_ok"));
      if (r) { S.edit = false; S.open = false; S.f = null; }
      paint(true);
    } else if (a === "later") { if (await post("/api/link/later", {})) { S.open = false; S.f = null; S.msg = ""; paint(true); } }
    else if (a === "open") { S.open = true; S.f = fromView(S.v); S.msg = ""; paint(true); const i = box.querySelector("#lnkUrl"); if (i) i.focus(); }
    else if (a === "cancel") { S.edit = false; S.open = false; S.f = null; S.msg = ""; paint(true); }
    else if (a === "nopost" || a === "post") {             /* the switch itself too: paint() reads the form back first */
      readForm(); S.f.post = a === "post";
      const sw = box.querySelector("[data-f=post]"); if (sw) sw.checked = S.f.post;
      paint(true);
    }
    else if (a === "start") { if (typeof goIdea === "function") goIdea("#start"); else location.href = "/ideation#start"; }
    else if (a === "feeds") { if (typeof goIdea === "function") goIdea("#feeds"); else location.href = "/ideation#feeds"; }
    else if (a === "ap") { if (typeof goIdea === "function") goIdea("#autopilot"); else location.href = "/ideation#autopilot"; }
    else if (a === "change") { S.edit = true; S.f = fromView(Object.assign({}, S.v, {stage: "linked"})); S.msg = ""; paint(true); }
    else if (a === "unlink") { if (await post("/api/link/unlink", {}, t("link.unlinked"))) { S.f = null; paint(true); } }
    else if (a === "more") { S.more = !S.more; paint(true); }
    else if (a === "make") {
      if (S.v && S.v.make && S.v.make.can) make(key);
      else { S.look = key; S.lk = {}; S.msg = ""; paint(true); }
    } else if (a === "lookno") { S.look = null; S.msg = ""; paint(true); }
    else if (a === "lookgo") {
      if (!S.lk.style || !S.lk.voice) { S.msg = t("link.err.look_pick"); S.kind = "err"; paint(true); return; }
      const r = await post("/api/link/look", {style: S.lk.style, voice: S.lk.voice});
      if (r) { await make(key); relookNote(r.relook); }
    } else if (a === "readon" && !((S.v || {}).answers || {}).browser) {   /* reading needs where the channel is signed in: the form */
      S.edit = true; S.f = fromView(Object.assign({}, S.v, {stage: "linked"})); S.f.read = true;
      S.msg = t("link.err.no_browser"); S.kind = "err"; paint(true);
    } else if (a === "readon" || a === "readoff") {
      if (await post("/api/videopost/answers", {read: a === "readon"}, "", true)) load();
    }
  });

  css();
  load();
  document.addEventListener("visibilitychange", () => { if (!document.hidden && S.v) load(); });
})();
