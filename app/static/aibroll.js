// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* "AI images in some B-roll (beta)" - app/aibroll_api.py -> studio/aibroll.py.
   1. The choice on the Style catalog request form: Off (default) / A few (~10 % of the shots) / Some (~25 %), posted as
      ai_broll=0|few|some and saved as options.ai_broll (no field = an old page = off). Markup: <div class="aibox" data-k="cat"></div>
      (mounted by AiBroll.init(), runs on load); AiBroll.add(formData, k) adds the field.
   2. The panel on My videos for a request with it on (shown from the plan on, made for the review step): each picked shot with its
      line, its Arena prompt + Copy + Open Arena, a drop zone, "Skip - keep real footage"; a "drop all" zone (matched by the number
      at the start of the file name, 01_..., else in order - the server's match_drop; drawn only while a row has its own drop zone,
      2026-11-23 review). A held picture (r.held + r.file: the plan changed its shot after the
      pick - a graphic, a 4:3 archive framing, "ai": false - so it keeps its real footage; the picture is kept for when that
      changes) has its own badge and line, no prompt and no drop zone, and Remove the picture - never Skip, which would delete it
      (2026-11-22 review). A shot that takes no AI picture now and has none (r.state "off": the same change, or Remove the picture
      on a held one) shows only its badge and line - no prompt, Copy / Open Arena, Skip or drop zone - until the shot may take one
      again (2026-11-23 review). AiBroll.show(container, job) repaints only when something changed; the state lives in this
      file's own map, so the page's 3-second refresh never loses what the member did.
   The member logs in to Arena and agrees to its terms there - the studio never does. The Arena prompts stay English (they are
   written for an English-speaking image model). Page text: whole sentences, keys aibroll.* in app/static/i18n/en.json. */
(function(){
  "use strict";
  const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const CSS=`.aibp{margin-top:16px;border:1px solid var(--line,#252b3a);border-inline-start:3px solid var(--pink,#ff4f9a);border-radius:12px;padding:12px 13px;background:var(--panel,#10131b)}
  .aibp .aibh{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 10px}.aibp .aibh b{font-size:14.5px}
  .aib-beta{font-style:normal;font-size:10px;font-weight:900;letter-spacing:.06em;text-transform:uppercase;color:#1a0610;background:var(--pink,#ff4f9a);border-radius:999px;padding:1px 7px;margin-inline-start:6px;vertical-align:1px}
  .aibp .aibo{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:8px}@media(max-width:520px){.aibp .aibo{grid-template-columns:1fr}}
  .aibp .aibo button{display:block;width:100%;min-width:0;text-align:start;background:var(--panel2,#161a25);border:2px solid var(--line,#252b3a);color:var(--tx,#f2f4f9);border-radius:11px;padding:9px 11px;margin:0;font:inherit;font-weight:400;cursor:pointer;line-height:1.3}
  .aibp .aibo button:hover{border-color:var(--mut,#8f99ad)}.aibp .aibo button.on{border-color:var(--pink,#ff4f9a);box-shadow:0 0 0 3px rgba(255,79,154,.18)}
  .aibp .aibo button b{display:block;font-size:13.5px}.aibp .aibo button span{display:block;font-size:12px;color:var(--mut,#8f99ad);margin-top:3px}
  .aibp .aibe{font-size:12.5px;color:var(--nl3,#c4cbda);margin-top:8px;line-height:1.45}
  .aix{margin-top:18px;border:1px solid var(--line,#252b3a);border-radius:14px;background:var(--panel,#10131b)}
  .aix>summary{cursor:pointer;padding:12px 16px;font-weight:700;list-style:none}.aix>summary::-webkit-details-marker{display:none}
  .aix>summary:before{content:"▸";display:inline-block;width:16px;color:var(--mut,#8f99ad)}.aix[open]>summary:before{content:"▾"}[dir=rtl] .aix:not([open])>summary:before{content:"◂"}
  .aix>summary .aix-s{font-weight:400;color:var(--mut,#8f99ad);font-size:13px;margin-inline-start:6px}
  .aix-in{padding:2px 16px 16px;font-size:13.5px}.aix-in ol{margin:4px 0 10px;padding-inline-start:20px;color:var(--nl3,#c4cbda)}.aix-in li{margin:2px 0}
  .aix-n{font-size:12.5px;color:var(--mut,#8f99ad);margin-top:6px}
  .aix-b{display:inline-block;background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);border-radius:9px;padding:6px 12px;font:600 13px system-ui,sans-serif;cursor:pointer;text-decoration:none}
  .aix-b:hover{border-color:var(--mut,#8f99ad)}.aix-b:disabled{opacity:.5;cursor:default}
  .aix-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:8px}
  .aix-drop{display:block;margin-top:10px;border:2px dashed var(--line,#252b3a);border-radius:12px;padding:14px 12px;text-align:center;color:var(--mut,#8f99ad);cursor:pointer}
  .aix-drop b{display:block;color:var(--tx,#f2f4f9);font-size:14px;margin-bottom:2px}.aix-drop.over{border-color:var(--pink,#ff4f9a);color:var(--tx,#f2f4f9)}
  .aix-drop:focus-visible{outline:2px solid var(--pink,#ff4f9a);outline-offset:2px}.aix-drop.sm{padding:10px;margin-top:8px}
  .aix-shot{display:grid;grid-template-columns:200px minmax(0,1fr);gap:14px;border-top:1px solid var(--line,#252b3a);padding-top:12px;margin-top:12px}
  @media(max-width:700px){.aix-shot{grid-template-columns:1fr}}
  .aix-pic{width:200px;max-width:100%;aspect-ratio:16/9;border-radius:8px;background:var(--nd0,#05070b);display:flex;align-items:center;justify-content:center;color:var(--mut,#8f99ad);font-size:12px;overflow:hidden}
  .aix-pic img{width:100%;height:100%;object-fit:cover}
  .aix-num{font-weight:900;color:var(--pink,#ff4f9a);margin-inline-end:6px}
  .aix-line{color:var(--nl3,#c4cbda);font-style:italic;margin:4px 0}
  .aix-p{width:100%;min-height:74px;resize:vertical;background:var(--nd0,#05070b);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);border-radius:10px;padding:8px 10px;font:12.5px/1.45 Consolas,monospace;box-sizing:border-box;direction:ltr}
  .aix-st{font-size:12px;font-weight:700;border-radius:999px;padding:1px 8px;margin-inline-start:6px}
  .aix-st.picture{color:#04140c;background:var(--ok,#2ee59d)}.aix-st.waiting{color:#1d1600;background:var(--acc,#ffd23f)}.aix-st.skipped{color:var(--tx,#f2f4f9);background:var(--line,#252b3a)}
  .aix-st.held,.aix-st.off{color:var(--tx,#f2f4f9);background:var(--panel2,#161a25);box-shadow:inset 0 0 0 1px var(--mut,#8f99ad)}
  .aix-msg{margin-top:8px;font-size:13px}.aix-msg.err{color:var(--err,#ff6b6b)}.aix-msg.ok{color:var(--ok,#2ee59d)}.aix-msg.warn{color:var(--warn,#ffd23f)}`;
  function css(){if(document.getElementById("aibroll-css"))return;const s=document.createElement("style");s.id="aibroll-css";s.textContent=CSS;document.head.appendChild(s);}

  /* ---------------- 1. the choice on the request form ---------------- */
  const F={};                                          /* form key -> {el, v: 0 | "few" | "some"} */
  function paintForm(b){
    b.el.querySelectorAll(".aibo button").forEach(x=>{const on=x.dataset.v===String(b.v);x.classList.toggle("on",on);x.setAttribute("aria-checked",on);});
    b.el.querySelector(".aibe").textContent=b.v?t("aibroll.form.note_on"):t("aibroll.form.note_off");}
  function mountForm(el){css();const k=el.dataset.k||"form",prev=F[k],b=F[k]={el,v:prev?prev.v:0};el.dataset.mounted="1";
    el.innerHTML=`<div class="aibp"><div class="aibh"><b>${th("aibroll.form.title")}<em class="aib-beta">${th("aibroll.beta")}</em></b></div>
      <div class="aibo" role="radiogroup" aria-label="${esc(t("aibroll.form.title"))}">
        <button type="button" role="radio" data-v="0"><b>${th("aibroll.form.opt_off")}</b><span>${th("aibroll.form.off_sub")}</span></button>
        <button type="button" role="radio" data-v="few"><b>${th("aibroll.form.opt_few")}</b><span>${th("aibroll.form.few_sub")}</span></button>
        <button type="button" role="radio" data-v="some"><b>${th("aibroll.form.opt_some")}</b><span>${th("aibroll.form.some_sub")}</span></button></div>
      <div class="aibe" aria-live="polite"></div></div>`;
    el.querySelectorAll(".aibo button").forEach(x=>x.onclick=()=>{b.v=x.dataset.v==="0"?0:x.dataset.v;paintForm(b);});
    paintForm(b);}
  function init(){document.querySelectorAll(".aibox[data-k]").forEach(el=>{if(!el.dataset.mounted)mountForm(el);});}

  /* ---------------- 2. the panel of a request ---------------- */
  const S={};                                          /* slug -> {open, data, msg, msgKind, busy, err} */
  const st=s=>S[s]||(S[s]={open:true});
  const isHeld=r=>!!(r.held&&r.file);                 /* its picture is kept, its shot keeps its real footage now (status' "held") */
  const isOff=r=>r.state==="off"&&!r.file;            /* no picture, and its shot takes none now (status' "off"): nothing to do here */
  const takesDrop=r=>!isHeld(r)&&(r.state==="waiting"||r.state==="picture");   /* a row with its own drop zone (2026-11-23 review) */
  function rowHtml(slug,r,arena){
    const held=isHeld(r),off=isOff(r);
    const pic=r.url?`<a href="${esc(r.url)}" target="_blank" rel="noopener"><img loading="lazy" src="${esc(r.url)}" alt=""></a>`:off?"":esc(t("aibroll.no_picture"));
    const stl=held?t("aibroll.state.held"):off?t("aibroll.state.off"):r.state==="picture"?t("aibroll.state.picture"):r.state==="skipped"?t("aibroll.state.skipped"):t("aibroll.state.waiting");
    const acts=held||r.state==="picture"?`<button type="button" class="aix-b" data-act="clear">${esc(t("aibroll.remove"))}</button>`
      :r.state==="skipped"?`<button type="button" class="aix-b" data-act="unskip">${esc(t("aibroll.unskip"))}</button>`
      :`<button type="button" class="aix-b" data-act="skip">${esc(t("aibroll.skip"))}</button>`;
    return `<div class="aix-shot" data-shot="${esc(r.id)}"><div><div class="aix-pic">${pic}</div></div><div>
      <div><span class="aix-num">${esc(String(r.n).padStart(2,"0"))}</span>${esc(t("aibroll.shot_at",{id:r.id,at:I18N.clock(r.start||0)}))}<span class="aix-st ${held?"held":esc(r.state)}">${esc(stl)}</span></div>
      ${r.line?`<div class="aix-line">“${esc(r.line)}”</div>`:""}
      ${held?`<div class="aix-n">${esc(t("aibroll.held_note"))}</div><div class="aix-row">${acts}</div>`
      :off?`<div class="aix-n">${esc(t("aibroll.off_note"))}</div>`
      :r.state==="skipped"?`<div class="aix-row">${acts}</div>`:`<textarea class="aix-p" readonly spellcheck="false">${esc(r.prompt)}</textarea>
      <div class="aix-row"><button type="button" class="aix-b" data-act="copy">${esc(t("aibroll.copy"))}</button>
        <a class="aix-b" href="${esc(arena)}" target="_blank" rel="noopener noreferrer">${esc(t("aibroll.open"))} ↗</a>${acts}</div>
      <label class="aix-drop sm" tabindex="0" role="button" data-drop="${esc(r.id)}"><b>${esc(r.state==="picture"?t("aibroll.drop_replace"):t("aibroll.drop_one"))}</b><input type="file" accept="image/jpeg,image/png,image/webp" hidden></label>`}</div></div>`;}
  function body(slug){const s=st(slug),d=s.data;
    if(s.err&&!d)return `<div class="aix-msg err">${esc(s.err)}</div>`;
    if(!d)return `<div class="aix-n">${esc(t("common.loading"))}</div>`;
    const msg=s.msg?`<div class="aix-msg ${s.msgKind||""}" role="status">${esc(s.msg)}</div>`:"";
    if(!d.plan)return `<div class="aix-n">${esc(t("aibroll.no_plan"))}</div>`;
    if(!d.shots)return `<div class="aix-n">${esc(t("aibroll.not_picked"))}</div><div class="aix-row"><button type="button" class="aix-b" data-act="pick" ${s.busy?"disabled":""}>${esc(t("aibroll.pick_now"))}</button></div>${msg}`;
    if(!d.picked.length)return `<div class="aix-n">${esc(t("aibroll.none_suit"))}</div>${msg}`;
    return `<ol><li>${esc(t("aibroll.step1"))}</li><li>${esc(t("aibroll.step2"))}</li><li>${esc(t("aibroll.step3"))}</li></ol>
      <div class="aix-n">${esc(t("aibroll.privacy"))}</div>
      ${d.picked.some(takesDrop)?`<label class="aix-drop" tabindex="0" role="button" data-drop=""><b>${esc(t("aibroll.drop_all"))}</b>${esc(t("aibroll.drop_all_small"))}<input type="file" accept="image/jpeg,image/png,image/webp" multiple hidden></label>`:""}
      ${msg}${d.picked.map(r=>rowHtml(slug,r,d.arena)).join("")}
      <div class="aix-n" style="margin-top:12px">${esc(t("aibroll.notes"))}</div>`;}
  function summary(d){if(!d||!d.picked||!d.picked.length)return "";   /* (a held picture is one the member added: counted) */
    const all=d.picked.filter(r=>!isOff(r)).length;                    /* (a shot that takes none now and has none: not one to add) */
    return all?t("aibroll.count",{done:d.done+d.picked.filter(isHeld).length,all}):"";}
  function paint(box,slug){const s=st(slug);
    let det=box.querySelector("details.aix");
    if(!det||det.dataset.slug!==slug){box.innerHTML=`<details class="aix" data-slug="${esc(slug)}"><summary>${esc(t("aibroll.title"))}<em class="aib-beta">${esc(t("aibroll.beta"))}</em><span class="aix-s"></span></summary><div class="aix-in"></div></details>`;
      det=box.querySelector("details.aix");det.open=s.open;det.addEventListener("toggle",()=>{st(slug).open=det.open;});wire(det,slug);}
    det.querySelector(".aix-s").textContent=summary(s.data);
    const inner=det.querySelector(".aix-in"),h=body(slug);
    if(inner._h!==h){inner.innerHTML=h;inner._h=h;}}
  function wire(det,slug){
    det.addEventListener("click",e=>{const b=e.target.closest("[data-act]");if(!b)return;const shot=(b.closest("[data-shot]")||{}).dataset?.shot;
      const a=b.dataset.act;
      if(a==="copy"){const ta=b.closest("[data-shot]").querySelector(".aix-p");const txt=ta?ta.value:"";
        if(typeof copyText==="function")copyText(txt,{btn:b,title:t("aibroll.copy"),where:"Arena"});else try{navigator.clipboard.writeText(txt);}catch(x){}return;}
      if(a==="pick")return post(slug,"/api/aibroll/pick",{slug});
      if(a==="skip")return post(slug,"/api/aibroll/skip",{slug,shot});
      if(a==="unskip")return post(slug,"/api/aibroll/skip",{slug,shot,undo:true});
      if(a==="clear")return post(slug,"/api/aibroll/clear",{slug,shot});});
    const zone=e=>e.target.closest&&e.target.closest("[data-drop]");
    det.addEventListener("dragover",e=>{const z=zone(e);if(z){e.preventDefault();z.classList.add("over");}});
    det.addEventListener("dragleave",e=>{const z=zone(e);if(z)z.classList.remove("over");});
    det.addEventListener("drop",e=>{const z=zone(e);if(!z)return;e.preventDefault();z.classList.remove("over");send(slug,z.dataset.drop,[...(e.dataTransfer&&e.dataTransfer.files||[])]);});
    det.addEventListener("change",e=>{const i=e.target;if(i.type!=="file")return;const z=i.closest("[data-drop]"),f=[...(i.files||[])];i.value="";if(z)send(slug,z.dataset.drop,f);});
    det.addEventListener("keydown",e=>{const z=zone(e);if(!z||e.target!==z||(e.key!=="Enter"&&e.key!==" "))return;e.preventDefault();const i=z.querySelector("input[type=file]");if(i)i.click();});}
  let BOX=null,SLUG=null;
  function repaint(slug){if(BOX&&SLUG===slug&&BOX.isConnected)paint(BOX,slug);}
  async function load(slug){const s=st(slug);if(s.loading)return;s.loading=true;
    try{const r=await fetch("/api/aibroll?slug="+encodeURIComponent(slug)),j=await r.json();if(!r.ok||j.error)s.err=j.error||t("aibroll.no_studio");else{s.data=j;s.err=null;}}
    catch(e){s.err=t("aibroll.no_studio");}
    s.loading=false;s.at=Date.now();repaint(slug);}
  async function post(slug,url,body){const s=st(slug);if(s.busy)return;s.busy=true;s.msg="";repaint(slug);
    try{const r=await fetch(url,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}),j=await r.json();
      if(!r.ok||j.error){s.msg=j.error||t("aibroll.no_studio");s.msgKind="err";}else s.data=j;}
    catch(e){s.msg=t("aibroll.no_studio");s.msgKind="err";}
    s.busy=false;repaint(slug);}
  async function send(slug,shot,files){const s=st(slug);
    files=files.filter(f=>/^image\/(jpeg|png|webp)$/.test(f.type||"")||/\.(jpe?g|png|webp)$/i.test(f.name||""));
    if(!files.length){s.msg=t("aibroll.not_image");s.msgKind="err";repaint(slug);return;}
    if(shot)files=files.slice(0,1);
    s.msg=t("aibroll.sending");s.msgKind="";repaint(slug);
    const fd=new FormData();fd.append("slug",slug);if(shot)fd.append("shot",shot);files.forEach(f=>fd.append("file",f));
    try{const r=await fetch("/api/aibroll/upload",{method:"POST",body:fd}),j=await r.json();
      if(!r.ok||j.error){s.msg=j.error||t("aibroll.no_studio");s.msgKind="err";}
      else{s.data=j.info;const bad=(j.results||[]).filter(x=>x.error),ok=(j.results||[]).filter(x=>!x.error),fit=ok.some(x=>x.fit==="trim"||x.fit==="blur");
        if(bad.length){s.msg=t("aibroll.some_failed",{n:bad.length,name:bad[0].name,why:bad[0].error});s.msgKind="err";}
        else if(fit){s.msg=t("aibroll.added_fit");s.msgKind="warn";}
        else{s.msg=t("aibroll.added");s.msgKind="ok";}}}
    catch(e){s.msg=t("aibroll.no_studio");s.msgKind="err";}
    repaint(slug);}

  window.AiBroll={
    init,
    value:k=>F[k]?F[k].v:0,
    add:(fd,k)=>fd.append("ai_broll",F[k]&&F[k].v?F[k].v:"0"),
    /* the panel for a request (job from /api/jobs/<id>): nothing for a request without AI images (an old one, Off, another desk) */
    show(box,job){if(!box)return;const lv=job&&job.options&&job.options.ai_broll;
      if(!lv||job.kind||!job.slug){if(box.firstChild)box.innerHTML="";BOX=null;SLUG=null;return;}
      css();BOX=box;SLUG=job.slug;paint(box,job.slug);
      const s=st(job.slug);if(!s.loading&&(!s.data||Date.now()-(s.at||0)>15000))load(job.slug);}   /* the plan / pick can change from the console */
  };
  init();
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);
})();
