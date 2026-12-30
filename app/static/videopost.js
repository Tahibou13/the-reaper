// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* The "Post on YouTube" area of a finished video (My videos card, Autopilot ready card) - app/videopost_api.py -> studio/videopost.py.
   The publish kit checked against YouTube's own limits (the dry run - nothing is sent anywhere), the next upload slot (one posting time
   a day for every video, changed here), then two ways to post it:
   - "Let Claude upload it": the member's own answers to YouTube's three questions (made for kids, altered content, paid promotion) +
     where the channel is signed in, then "Upload it for me" = their yes for THIS video: it goes on the queue that their own Claude
     posts from in their own browser (the youtube-post skill; "post my videos"). "Don't upload it" takes it off.
   - by hand: the Studio steps in order with a copy button on each field, then "It is scheduled" / the video's link.
   Remembered in projects/<slug>/out/post.json. The studio itself never uploads, never logs in to YouTube, never drives a browser.
   Usage: put PostBox.slot(videoPath, noLink) in the card's HTML (noLink = the card has its own link field: the Autopilot ready card ties
   the link to its tracker there), then call PostBox.mountAll() once the card is in the page. A page that rewrites the card's HTML now
   and then: const back=PostBox.hold(container); <rewrite>; back();  - the open areas (a field being typed in) are put back in place.
   Page text: whole sentences, keys post.* in app/static/i18n/en.json (t()), never put together from pieces. */
(function(){
  "use strict";
  const S={};                                         /* video -> {open, data, err, msg, msgKind, busy, set, ans, uid, link, noLink} */
  let UID=0;
  const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])), js=v=>esc(JSON.stringify(v??""));   // (H-04: js() for handler values)
  const st=v=>S[v]||(S[v]={open:false});
  const AI_RULE="https://support.google.com/youtube/answer/14328491", VERIFY="https://www.youtube.com/verify";
  const NUMS=new Set(["n","max","chars","kb","mb"]);   /* check params shown as numbers in the member's language (w x h stay as they are) */
  const QS=["kids","altered","paid"], BROWSERS=["chrome","edge","adspower","other"];
  const css=`.pbx{margin-top:12px;border:1px solid var(--line,#252b3a);border-radius:12px;background:rgba(255,255,255,.015)}
  .pbx>summary{cursor:pointer;padding:10px 14px;font-weight:700;list-style:none}.pbx>summary::-webkit-details-marker{display:none}
  .pbx>summary:before{content:"▸";display:inline-block;width:16px;color:var(--mut,#8f99ad)}.pbx[open]>summary:before{content:"▾"}
  [dir=rtl] .pbx:not([open])>summary:before{content:"◂"}
  .pbx>summary .pbx-s{font-weight:400;color:var(--mut,#8f99ad);font-size:13px;margin-inline-start:6px}
  .pbx-in{padding:2px 14px 14px;font-size:13.5px}
  .pbx-h{font-weight:700;font-size:14.5px;margin:12px 0 2px}.pbx-n{font-size:12.5px;color:var(--mut,#8f99ad);margin-top:4px}
  .pbx-chk{list-style:none;margin:6px 0 0;padding:0}.pbx-chk li{display:flex;gap:8px;margin:3px 0;align-items:baseline}
  .pbx-i{flex:0 0 16px;font-weight:700;text-align:center}.pbx-ok .pbx-i{color:var(--ok,#2ee59d)}.pbx-warn .pbx-i{color:var(--warn,#ffd23f)}.pbx-bad .pbx-i{color:var(--err,#ff6b6b)}
  .pbx-steps{margin:6px 0 0;padding-inline-start:22px;color:var(--nl3,#c4cbda)}.pbx-steps>li{margin:7px 0}
  .pbx-v{display:flex;gap:8px;align-items:flex-start;margin-top:5px}
  .pbx-val{flex:1;min-width:0;background:var(--nd0,#05070b);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);border-radius:9px;padding:6px 9px;font:13px/1.45 system-ui,sans-serif;white-space:pre-wrap;overflow-wrap:anywhere;unicode-bidi:plaintext;text-align:start}
  .pbx-val.pbx-long{max-height:180px;overflow:auto}
  .pbx-b{display:inline-block;background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);border-radius:9px;padding:6px 12px;font:600 13px system-ui,sans-serif;cursor:pointer;text-decoration:none;white-space:nowrap}
  .pbx-b:hover{border-color:var(--mut,#8f99ad)}.pbx-b:disabled{opacity:.5;cursor:default}
  .pbx-b.pbx-go{background:var(--acc,#ffd23f);color:#111;border-color:var(--acc,#ffd23f)}.pbx-b.pbx-go:hover{filter:brightness(1.06)}
  .pbx-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:10px}
  .pbx-row input,.pbx-row select{background:var(--nd0,#05070b);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);border-radius:9px;padding:6px 9px;font:13px system-ui,sans-serif}
  .pbx-row input.pbx-link{flex:1;min-width:200px}.pbx-row select{max-width:260px}.pbx-row input[type=checkbox]{padding:0}
  .pbx-q{margin-top:9px}.pbx-q>div{display:flex;gap:16px;margin-top:3px}.pbx-r{display:inline-flex;gap:5px;align-items:center;cursor:pointer}
  .pbx-ans{margin:6px 0 0;padding-inline-start:20px}.pbx-ans li{margin:2px 0}
  .pbx-th{display:block;width:200px;aspect-ratio:16/9;object-fit:cover;border-radius:8px;background:#000;margin-top:5px}
  .pbx-msg{margin-top:8px;font-size:13px}.pbx-msg.err{color:var(--err,#ff6b6b)}.pbx-msg.ok{color:var(--ok,#2ee59d)}
  .pbx-done{margin-top:10px;color:var(--ok,#2ee59d)}.pbx-sep{border-top:1px solid var(--line,#252b3a);margin:14px 0 4px}
  .pbx-ap{border:1px solid var(--line,#252b3a);border-radius:12px;padding:10px 14px;background:rgba(255,255,255,.015)}
  .pbx-beta{font-size:11px;font-weight:900;letter-spacing:.06em;border:1px solid var(--line,#252b3a);border-radius:6px;padding:1px 6px;color:var(--mut,#8f99ad)}
  .pbx-on{color:var(--ok,#2ee59d);font-weight:700}.pbx-off{color:var(--mut,#8f99ad);font-weight:700}`;
  function addCss(){if(document.getElementById("pbx-css"))return;const s=document.createElement("style");s.id="pbx-css";s.textContent=css;document.head.appendChild(s);}
  function els(v){return [...document.querySelectorAll("[data-pbv]")].filter(e=>e.getAttribute("data-pbv")===v);}
  function vOf(el){const h=el.closest("[data-pbv]");return h?h.getAttribute("data-pbv"):null;}

  /* a slot -> "Thu 20 Nov, 17:00 GMT-6" in the member's language, in the posting time zone (this PC's when none is set) */
  function when(ts,d){const o={weekday:"short",day:"numeric",month:"short",hour:"numeric",minute:"2-digit",timeZoneName:"short"};
    const tz=d&&d.settings&&d.settings.tz&&!(d.slot&&d.slot.zone_ok===false)?d.settings.tz:"";
    try{return I18N.dateTime(ts,tz?{...o,timeZone:tz}:o);}catch(e){return I18N.dateTime(ts,o);}}
  function chk(c){const p={};for(const [k,x] of Object.entries(c.p||{}))p[k]=NUMS.has(k)&&typeof x==="number"?I18N.num(x):x;
    return `<li class="pbx-${esc(c.level)}"><span class="pbx-i">${c.level==="ok"?"✓":c.level==="warn"?"!":"✕"}</span><span>${esc(t(`post.chk.${c.id}`,p))}</span></li>`;}
  /* the member's own words (any language): each line reads its own way - an English description in the Arabic page keeps 0:00 first */
  function val(text,what,long){return text?`<div class="pbx-v"><div class="pbx-val${long?" pbx-long":""}" dir="auto">${esc(text)}</div><button type="button" class="pbx-b" onclick="PostBox.copy(this,${js(what)})">${esc(t("common.copy"))}</button></div>`:"";}
  function zones(cur){let z=[];try{z=Intl.supportedValuesOf("timeZone");}catch(e){}
    if(cur&&!z.includes(cur))z=[cur,...z];
    return `<option value="">${esc(t("post.set_local"))}</option>`+z.map(x=>`<option value="${esc(x)}"${x===cur?" selected":""}>${esc(x)}</option>`).join("");}

  /* "Let Claude upload it": YouTube's three questions (only the member answers them) + where the channel is signed in */
  function yn(name,cur){return ["no","yes"].map(x=>`<label class="pbx-r"><input type="radio" name="${name}" value="${x}"${cur===x?" checked":""}> ${esc(t(`common.${x}`))}</label>`).join("");}
  /* the three questions + where the channel is signed in: ONE form for every box, the Autopilot dashboard's switch and HOME's Link your
     channel card (u = its radios' id; PostBox.qs gives each part on its own) */
  function qsQ(a,u){return `<div class="pbx-q">${esc(t("post.up.q_kids"))}<div>${yn("pbk"+u,a.kids)}</div></div>
      <div class="pbx-q">${esc(t("post.up.q_altered"))} <a href="${AI_RULE}" target="_blank" rel="noopener noreferrer">${esc(t("post.step.ai_link"))} ↗</a><div>${yn("pba"+u,a.altered)}</div></div>
      <div class="pbx-q">${esc(t("post.up.q_paid"))}<div>${yn("pbp"+u,a.paid)}</div></div>`;}
  function qsB(a){const br=BROWSERS.map(x=>`<option value="${x}"${a.browser===x?" selected":""}>${esc(t(`post.up.br_${x}`))}</option>`).join("");
    return `<div class="pbx-row"><label>${esc(t("post.up.browser"))} <select class="pbx-br" onchange="PostBox.br(this)"><option value="">${esc(t("post.up.br_pick"))}</option>${br}</select></label>
        <input class="pbx-prof" dir="auto" maxlength="80" placeholder="${esc(t("post.up.profile"))}" value="${esc(a.profile||"")}"${a.browser==="adspower"?"":" hidden"}></div>`;}
  function qsForm(a,u){return qsQ(a,u)+qsB(a);}
  /* the form's values (root = the element around it) */
  function qsRead(root,u){const pick=n=>{const r=root.querySelector(`input[name="${n}${u}"]:checked`);return r?r.value:"";};
    const br=root.querySelector(".pbx-br"),pr=root.querySelector(".pbx-prof");
    return {kids:pick("pbk"),altered:pick("pba"),paid:pick("pbp"),browser:br?br.value:"",profile:pr?pr.value.trim():""};}
  function upForm(a,s){const u=s.uid||(s.uid=++UID);
    return qsForm(a,u)+(autoHere()?`<label class="pbx-row"><input type="checkbox" class="pbx-auto"${a.auto?" checked":""}><span>${esc(t("post.up.auto"))}</span></label>`:"")+
      `<div class="pbx-row"><button type="button" class="pbx-b pbx-go" onclick="PostBox.answers(this)" ${s.busy?"disabled":""}>${esc(t("common.save"))}</button></div>`;}

  /* The Autopilot dashboard's "Post on YouTube" switch (handoff 2026-11-20-autopilot-full-loop): the SAME answers file as every box
     (answers.auto) - on = each Autopilot video of the Autopilot channel that gets ready AFTER it went on (answers.auto_at) goes on
     the upload queue by itself (an older one waits for the member's yes - studio/videopost.py queue()), and the member's own Claude posts it from
     there ("post my videos", the youtube-post skill); off = Autopilot stops at Ready. One click once YouTube's three questions have the
     member's answers; else the questions come first (the server refuses "on" without them too). */
  const AP={el:null,a:null,done:null,form:false,busy:false,msg:"",kind:"",uid:0};
  /* the box's own tick of that switch (pbx-auto, the same answers.auto) only where the page shows the switch with these boxes: the
     Autopilot page's #postsw (data-pbx-auto) while it shows - never on the 2nd tracked channel's ready cards, a tracker-only page
     whose switch is hidden, My videos or another page's boxes (2026-11-22 review A6); a box without it never sends auto */
  function autoHere(){const el=AP.el;return !!(el&&el.isConnected&&!el.hidden&&el.hasAttribute("data-pbx-auto"));}
  function apPaint(){const el=AP.el;if(!el)return;const a=AP.a||{},on=!!a.auto;
    let h=`<div class="pbx-row" style="margin-top:0"><b>${esc(t("post.ap.title"))}</b><span class="pbx-beta">BETA</span>
      <span class="${on?"pbx-on":"pbx-off"}">${esc(on?t("post.ap.is_on"):t("post.ap.is_off"))}</span>
      <button type="button" class="pbx-b${on?"":" pbx-go"}" onclick="PostBox.apToggle()" aria-label="${esc(t("post.ap.aria"))}" ${AP.busy||AP.form?"disabled":""}>${esc(on?t("post.ap.turn_off"):t("post.ap.turn_on"))}</button></div>
      <div class="pbx-n">${esc(on?t("post.ap.on"):t("post.ap.off"))}</div>`;
    /* the saved sign-in is another channel's (after "Make videos for this channel instead"): this channel's videos wait for it */
    if(a.other)h+=`<div class="pbx-msg err" role="status">${esc(t("post.ap.other_channel",a.other))}</div>`;
    if(AP.form)h+=`<div class="pbx-n" style="color:inherit">${esc(t("post.ap.need"))}</div>`+qsForm(a,AP.uid||(AP.uid=++UID))+
      `<div class="pbx-row"><button type="button" class="pbx-b pbx-go" onclick="PostBox.apSave()" ${AP.busy?"disabled":""}>${esc(t("post.ap.save_on"))}</button>
        <button type="button" class="pbx-b" onclick="PostBox.apCancel()">${esc(t("common.cancel"))}</button></div>`;
    else if(on)h+=`<ul class="pbx-ans">${answerLines(a).filter(x=>x!==t("post.up.auto_on")).map(x=>`<li>${esc(x)}</li>`).join("")}</ul>`;
    if(AP.msg)h+=`<div class="pbx-msg ${AP.kind}">${esc(AP.msg)}</div>`;
    h=`<div class="pbx-in pbx-ap">${h}</div>`;
    if(el.dataset.pbxSig===h&&el.firstChild)return;     /* the page polls every few seconds: the same switch is never rebuilt under a click */
    el.dataset.pbxSig=h;el.innerHTML=h;}
  async function apSend(payload){if(AP.busy)return false;AP.busy=true;AP.msg="";apPaint();let ok=false;
    try{const r=await fetch("/api/videopost/answers",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)}),j=await r.json();
      if(!r.ok||j.error){AP.msg=t(`post.err.${j.code||"gone"}`);AP.kind="err";}
      else{AP.a=Object.assign({},j.answers||AP.a);AP.msg=AP.a.auto?t("post.ap.saved_on"):t("post.ap.saved_off");AP.kind="ok";ok=true;}}
    catch(e){AP.msg=t("post.no_studio");AP.kind="err";}
    AP.busy=false;apPaint();if(ok){others("");if(AP.done)AP.done();}return ok;}
  function answerLines(a){const L=[a.kids==="yes"?t("post.up.kids_yes"):t("post.up.kids_no"),a.altered==="yes"?t("post.up.altered_yes"):t("post.up.altered_no"),
      a.paid==="yes"?t("post.up.paid_yes"):t("post.up.paid_no")];
    if(a.browser)L.push(a.browser==="adspower"&&a.profile?t("post.up.in_adspower",{profile:a.profile}):t(`post.up.in_${a.browser}`));
    if(a.auto)L.push(t("post.up.auto_on"));
    return L;}
  function upPart(d,s){const a=d.answers||{},m=d.mark||{},w=m.want,miss=QS.filter(x=>!a[x]);
    let h=`<div class="pbx-h">${esc(t("post.up.title"))}</div><div class="pbx-n" style="margin-top:0">${esc(t("post.up.sub"))}</div>`;
    if(m.link||m.slot)return h+(m.up?`<div class="pbx-done">✓ ${esc(t("post.up.done"))}</div>`:"");
    if(d.post_other)h+=`<div class="pbx-msg err" role="status">${esc(t("post.ap.other_channel",d.post_other))}</div>`;   /* another channel's sign-in */
    if(w)return h+`<div class="pbx-done">✓ ${esc(t("post.up.waiting",{when:when(w.slot||(d.slot&&d.slot.at),d)}))}</div>`+val(t("post.up.say"),"say")+
      `<div class="pbx-row"><button type="button" class="pbx-b" onclick="PostBox.nup(this)" ${s.busy?"disabled":""}>${esc(t("post.up.cancel"))}</button></div>`;
    h+=s.ans||miss.length?upForm(a,s):`<ul class="pbx-ans">${answerLines(a).map(x=>`<li>${esc(x)}</li>`).join("")}</ul>
      <div class="pbx-row"><button type="button" class="pbx-b" onclick="PostBox.ans(this)">${esc(t("post.change"))}</button></div>`;
    const why=d.level==="bad"?t("post.up.fix"):miss.length?t("post.up.need"):"";
    return h+`<div class="pbx-row"><button type="button" class="pbx-b pbx-go" onclick="PostBox.up(this)" ${s.busy||why||s.ans?"disabled":""}>${esc(t("post.up.btn"))}</button></div>`+
      (why?`<div class="pbx-n">${esc(why)}</div>`:"")+`<div class="pbx-n">${esc(t("post.up.how"))}</div>`;}

  function body(v){const s=st(v),d=s.data;
    if(s.err&&!d)return `<div class="pbx-msg err">${esc(s.err)}</div>`;
    if(!d)return `<div class="pbx-n">${esc(t("common.loading"))}</div>`;
    const k=d.kit||{},m=d.mark||{},cfg=d.settings||{},slot=d.slot,at=m.slot||(m.want&&m.want.slot)||(slot&&slot.at);
    const msg=s.msg?`<div class="pbx-msg ${s.msgKind||""}" role="status">${esc(s.msg)}</div>`:"";
    if(!d.name)return `<ul class="pbx-chk">${(d.checks||[]).map(chk).join("")}</ul>${msg}`;
    const src=d.source==="autopilot"?t("post.kit_autopilot"):d.source==="script"?t("post.kit_script"):t("post.kit_none");
    /* the dry run: every check against YouTube's limits */
    let h=`<div class="pbx-n">${esc(src)}</div><div class="pbx-h">${esc(t("post.dry_title"))}</div><div class="pbx-n" style="margin-top:0">${esc(t("post.dry_sub"))}</div>
      <ul class="pbx-chk">${(d.checks||[]).map(chk).join("")}</ul>`;
    /* the slot + the posting time */
    const zn=cfg.tz&&!(slot&&slot.zone_ok===false)?cfg.tz:t("post.zone_local");
    h+=`<div class="pbx-h">${esc(t("post.slot_title"))}</div>`+(slot?`<div>${esc(t("post.slot_next",{when:when(slot.at,d)}))}</div>`:"")+
      `<div class="pbx-n">${esc(t("post.slot_rule",{time:cfg.time||"17:00",zone:zn}))}</div>`+
      (s.set?`<div class="pbx-row"><label>${esc(t("post.set_time"))} <input type="time" class="pbx-time" value="${esc(cfg.time||"17:00")}"></label>
        <label>${esc(t("post.set_zone"))} <select class="pbx-tz">${zones(cfg.tz||"")}</select></label>
        <button type="button" class="pbx-b pbx-go" onclick="PostBox.save(this)" ${s.busy?"disabled":""}>${esc(t("common.save"))}</button></div>`:
        `<div class="pbx-row"><button type="button" class="pbx-b" onclick="PostBox.set(this)">${esc(t("post.change"))}</button></div>`);
    /* Claude uploads it (the member's yes for this video) */
    h+=upPart(d,s)+`<div class="pbx-sep"></div>`;
    /* or by hand: the steps in YouTube Studio, a copy button on each field */
    const steps=[];
    if(!d.short)steps.push(`${esc(t("post.step.verify"))} <a href="${VERIFY}" target="_blank" rel="noopener noreferrer">${esc(VERIFY.replace("https://www.",""))} ↗</a>`);
    steps.push(esc(t("post.step.open")));
    steps.push(esc(t("post.step.title"))+val(k.title,"title"));
    steps.push(esc(t("post.step.desc"))+val(k.description,"desc",1));
    if(d.short)steps.push(esc(t("post.step.cover")));
    else steps.push(esc(t("post.step.thumb"))+(d.thumb?`<a href="${esc(d.thumb.url)}" target="_blank" rel="noopener"><img class="pbx-th" loading="lazy" src="${esc(d.thumb.url)}" alt=""></a>
      <div class="pbx-row" style="margin-top:6px"><a class="pbx-b" href="${esc(d.thumb.url)}" download="${esc(d.video.split("/")[0]+"-"+d.thumb.name)}">${esc(t("post.thumb_dl"))}</a></div>`:""));
    if((k.variants||[]).length)steps.push(esc(t("post.step.ab"))+k.variants.map((x,i)=>val(x,"v"+i)).join(""));
    steps.push(esc(t("post.step.kids")));
    steps.push(esc(t("post.step.tags"))+val(k.tags_text,"tags"));
    steps.push(esc(t("post.step.paid")));
    steps.push(`${esc(t("post.step.ai"))} <a href="${AI_RULE}" target="_blank" rel="noopener noreferrer">${esc(t("post.step.ai_link"))} ↗</a>`);
    if(!d.short)steps.push(esc(t("post.step.end")));
    if(at)steps.push(esc(t("post.step.sched",{when:when(at,d)})));
    steps.push(esc(t("post.step.mark")));
    h+=`<div class="pbx-h">${esc(t("post.steps_title"))}</div><ol class="pbx-steps">${steps.map(x=>`<li>${x}</li>`).join("")}</ol><div class="pbx-sep"></div>`;
    /* scheduled / posted */
    if(m.slot)h+=`<div class="pbx-done">✓ ${esc(t("post.sched_on",{when:when(m.slot,d)}))}</div>`+(m.link?"":`<div class="pbx-row"><button type="button" class="pbx-b" onclick="PostBox.unmark(this)" ${s.busy?"disabled":""}>${esc(t("post.btn_unsched"))}</button></div>`);
    else if(slot&&!m.want)h+=`<div class="pbx-row"><button type="button" class="pbx-b pbx-go" onclick="PostBox.sched(this)" ${s.busy?"disabled":""}>${esc(t("post.btn_sched",{when:when(slot.at,d)}))}</button></div>`;
    if(m.link)h+=`<div class="pbx-done">✓ ${esc(t("post.posted"))} <a href="${esc(m.link)}" target="_blank" rel="noopener noreferrer">${esc(m.link)}</a></div>`;
    else if(!s.noLink)h+=`<div class="pbx-row"><input class="pbx-link" dir="ltr" placeholder="https://youtu.be/..." value="${esc(s.link||"")}" oninput="PostBox.typed(this)">
      <button type="button" class="pbx-b" onclick="PostBox.link(this)" ${s.busy?"disabled":""}>${esc(t("post.btn_link"))}</button></div>`;
    return h+msg;}

  function paint(v){const s=st(v);els(v).forEach(e=>{
    if(e.hasAttribute("data-pbnl"))s.noLink=true;
    let det=e.querySelector("details.pbx");
    if(!det){e.innerHTML=`<details class="pbx"><summary>${esc(t("post.summary"))}<span class="pbx-s">${esc(t("post.sub"))}</span></summary><div class="pbx-in"></div></details>`;
      det=e.querySelector("details.pbx");det.open=s.open;det.addEventListener("toggle",()=>{st(v).open=det.open;if(det.open&&!st(v).data)load(v);});}
    if(det.open!==s.open)det.open=s.open;
    const box=det.querySelector(".pbx-in"),h=body(v);
    if(box._h!==h){box.innerHTML=h;box._h=h;}});}

  async function load(v){const s=st(v);if(s.loading)return;s.loading=true;
    try{const r=await fetch("/api/videopost?video="+encodeURIComponent(v)),j=await r.json();
      if(!r.ok||j.error){s.err=t(`post.err.${j.code||"gone"}`);}else{s.data=j;s.err=null;}}
    catch(e){s.err=t("post.no_studio");}
    s.loading=false;paint(v);}

  async function send(v,url,payload,okMsg){const s=st(v);if(s.busy)return false;
    s.busy=true;s.msg="";paint(v);let done=false;
    try{const r=await fetch(url,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({video:v,...payload})}),j=await r.json();
      if(!r.ok||j.error){s.msg=t(`post.err.${j.code||"gone"}`);s.msgKind="err";}
      else{if(j.video)s.data=j;s.msg=okMsg||"";s.msgKind="ok";done=true;}}
    catch(e){s.msg=t("post.no_studio");s.msgKind="err";}
    s.busy=false;paint(v);return done;}
  /* a setting every video shares changed: the other open boxes load again */
  function others(v){Object.keys(S).forEach(o=>{if(o!==v&&S[o].data){S[o].data=null;if(S[o].open)load(o);else paint(o);}});}

  window.PostBox={
    slot(v,noLink){return `<div class="pbx-slot" data-pbv="${esc(v)}"${noLink?" data-pbnl":""}></div>`;},
    /* the guide's link (index.html vidPost, /#post:<video>): that video's box open and in view once its card is drawn (10 s at most) */
    reveal(v,n){n=n||0;const w=String(v||""),e=[...document.querySelectorAll("[data-pbv]")].find(x=>{const p=x.getAttribute("data-pbv")||"";
        return p===w||(w.indexOf("/")<0&&p.startsWith(w+"/"));});   // (a slug alone - app/places.py post:<slug>: that video's box)
      if(!e){if(n<40)setTimeout(()=>window.PostBox.reveal(v,n+1),250);return false;}
      v=e.getAttribute("data-pbv");document.querySelectorAll('[data-focus="post"]').forEach(x=>{if(x!==e)x.removeAttribute("data-focus");});
      e.setAttribute("data-focus","post");   // (focus.js rings THIS video's Post box - never another video's: it holds the posting button)
      addCss();const s=st(v);s.open=true;paint(v);if(!s.data)load(v);
      setTimeout(()=>(e.querySelector("details.pbx")||e).scrollIntoView({behavior:"smooth",block:"start"}),80);return true;},
    mountAll(){addCss();const seen=new Set();document.querySelectorAll("[data-pbv]").forEach(e=>{const v=e.getAttribute("data-pbv");
      if(seen.has(v))return;seen.add(v);paint(v);if(st(v).open&&!st(v).data)load(v);});},
    hold(root){const live=root?[...root.querySelectorAll("[data-pbv]")].filter(e=>e.firstChild):[],a=document.activeElement;
      const keep=a&&live.some(e=>e.contains(a))?a:null;
      return()=>{if(root)root.querySelectorAll("[data-pbv]").forEach(n=>{if(n.firstChild)return;
          const i=live.findIndex(e=>e.getAttribute("data-pbv")===n.getAttribute("data-pbv"));if(i>=0){n.replaceWith(live[i]);live.splice(i,1);}});
        if(keep&&keep.isConnected&&document.activeElement!==keep)keep.focus({preventScroll:true});
        window.PostBox.mountAll();};},
    copy(b,what){const d=st(vOf(b)).data||{},k=d.kit||{};
      const txt=what==="title"?k.title:what==="desc"?k.description:what==="tags"?k.tags_text:what==="say"?t("post.up.say"):/^v\d+$/.test(what)?(k.variants||[])[+what.slice(1)]:"";
      if(typeof copyText==="function")return copyText(txt||"",{btn:b,where:what==="say"?"Claude":"YouTube Studio"});
      try{navigator.clipboard.writeText(txt||"");}catch(e){}},
    set(b){const v=vOf(b);st(v).set=true;paint(v);},
    async save(b){const v=vOf(b),box=b.closest(".pbx-in"),tm=box.querySelector(".pbx-time"),tz=box.querySelector(".pbx-tz");
      if(await send(v,"/api/videopost/settings",{time:tm?tm.value:"",tz:tz?tz.value:""},t("post.saved"))){st(v).set=false;paint(v);others(v);}},   /* every video's slot moved */
    sched(b){send(vOf(b),"/api/videopost/mark",{slot:true});},
    unmark(b){send(vOf(b),"/api/videopost/mark",{clear:true});},
    typed(el){st(vOf(el)).link=el.value;},
    async link(b){const v=vOf(b),s=st(v),l=String(s.link||"").trim();
      if(!l){s.msg=t("post.err.no_link");s.msgKind="err";paint(v);return;}
      if(await send(v,"/api/videopost/mark",{link:l}))s.link="";},
    /* "Let Claude upload it" */
    ans(b){const v=vOf(b);st(v).ans=true;paint(v);},
    br(sel){const p=sel.closest(".pbx-row").querySelector(".pbx-prof");if(p)p.hidden=sel.value!=="adspower";},
    async answers(b){const v=vOf(b),s=st(v),box=b.closest(".pbx-in"),au=box.querySelector(".pbx-auto");
      const a=qsRead(box,s.uid);if(au)a.auto=au.checked;   /* (no tick in this box: the saved setting stays as it is) */
      if(!a.kids||!a.altered||!a.paid){s.msg=t("post.err.no_answers");s.msgKind="err";paint(v);return;}
      if(await send(v,"/api/videopost/answers",a,t("post.up.saved"))){s.ans=false;paint(v);others(v);}},   /* every video's answers */
    up(b){send(vOf(b),"/api/videopost/want",{});},
    nup(b){send(vOf(b),"/api/videopost/want",{cancel:true});},
    /* the Autopilot dashboard's switch: apSwitch(container, the page's answers (GET /api/autopilot "post"), the page's reload) */
    apSwitch(el,a,done){if(!el)return;addCss();AP.done=done||null;
      if(AP.form&&AP.el===el&&el.firstChild)return;        /* the questions are being answered: never rewritten under the member */
      AP.el=el;if(!AP.busy)AP.a=Object.assign({},a||{});apPaint();},
    apToggle(){const a=AP.a||{};if(AP.busy)return;
      if(!a.auto&&QS.some(x=>!a[x])){AP.form=true;AP.msg="";apPaint();return;}   /* YouTube's three questions first */
      apSend({auto:!a.auto});},
    async apSave(){const a={...qsRead(AP.el,AP.uid),auto:true};
      if(!a.kids||!a.altered||!a.paid){AP.msg=t("post.err.no_answers");AP.kind="err";apPaint();return;}
      AP.form=false;if(!await apSend(a)){AP.form=true;apPaint();}},
    apCancel(){AP.form=false;AP.msg="";apPaint();},
    /* the same questions on another card (HOME's Link your channel, app/static/linkchannel.js): part "q" = YouTube's three questions,
       "browser" = where the channel is signed in, none = both; qsValues(root, u) reads them back */
    qs(a,u,part){addCss();return part==="q"?qsQ(a||{},u):part==="browser"?qsB(a||{}):qsForm(a||{},u);},
    qsValues(root,u){return qsRead(root,u);}
  };
})();
