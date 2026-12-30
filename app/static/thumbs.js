// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* The "Thumbnail" area of a finished video (My videos card, Autopilot ready card) - app/thumbnail_api.py -> studio/thumbnail.py.
   An AI thumbnail for free on Arena: the prompt (from the script's THUMBNAIL line / the Autopilot kit) + Copy + Open Arena + the 3 steps
   (the member logs in and agrees to Arena's terms there - the studio never does), then a drop zone: the downloaded picture becomes a
   1920x1080 JPG under 2 MB. Or "Use a frame of my video instead" (the sharpest striking frame + the words in quotes in the prompt box;
   "Try another frame" = the next candidate). Files: projects/<slug>/out/thumbnail/.
   Usage: put ThumbBox.slot(videoPath) in the card's HTML (a stable placeholder - repainting the card does not change it), then call
   ThumbBox.mountAll() after the card is in the page. The state lives in ThumbBox's own map, so a repaint keeps what the member did.
   A page that rewrites the card's HTML now and then: const back=ThumbBox.hold(container); <rewrite>; back();  - the live areas (the
   box being typed in, its focus and cursor) are put back in place of the new placeholders.
   Page text: whole sentences, keys thumbs.* in app/static/i18n/en.json (t(), the interface languages), never put together from pieces.
   The Arena prompt itself stays English (it is written for an English-speaking image model); the words on the picture are the member's. */
(function(){
  "use strict";
  const S={};                                         /* video -> {open, data, prompt (the member's edits), msg, err, busy, pick} */
  /* the AI assistant (BETA - GET /api/flags "assistant": ON for every member since the owner's release, 2026-11-25; the builder PC
     owner's direction 2026-11-20: "GPT is really good at thumbnails and has a free quota"): while it is on, ChatGPT comes first and
     Arena second (a PC that turned it off keeps Arena first) */
  let GPT=false;
  try{fetch("/api/flags").then(r=>r.ok?r.json():{}).then(f=>{if(f&&f.assistant&&!GPT){GPT=true;Object.keys(S).forEach(v=>{if(S[v].data)paint(v);});}}).catch(()=>{});}catch(e){}
  const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const st=v=>S[v]||(S[v]={open:false});
  const css=`.thx{margin-top:12px;border:1px solid var(--line,#252b3a);border-radius:12px;background:rgba(255,255,255,.015)}
  .thx>summary{cursor:pointer;padding:10px 14px;font-weight:700;list-style:none}.thx>summary::-webkit-details-marker{display:none}
  .thx>summary:before{content:"▸";display:inline-block;width:16px;color:var(--mut,#8f99ad)}.thx[open]>summary:before{content:"▾"}
  [dir=rtl] .thx:not([open])>summary:before{content:"◂"}[dir=rtl] .thx-in textarea.thx-p{direction:ltr;font-family:Consolas,monospace}   /* Arabic: the closed marker points the reading way; the English prompt reads left to right, in its own font */
  .thx>summary .thx-s{font-weight:400;color:var(--mut,#8f99ad);font-size:13px;margin-inline-start:6px}
  .thx-in{padding:2px 14px 14px;font-size:13.5px}
  .thx-in ol{margin:4px 0 10px;padding-inline-start:20px;color:var(--nl3,#c4cbda)}.thx-in li{margin:2px 0}
  .thx-in textarea{width:100%;min-height:122px;resize:vertical;background:var(--nd0,#05070b);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);border-radius:10px;padding:9px 11px;font:13px/1.45 Consolas,monospace;box-sizing:border-box}
  .thx-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:8px}
  .thx-b{display:inline-block;background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);border-radius:9px;padding:6px 12px;font:600 13px system-ui,sans-serif;cursor:pointer;text-decoration:none}
  .thx-b:hover{border-color:var(--mut,#8f99ad)}.thx-b:disabled{opacity:.5;cursor:default}
  .thx-n{font-size:12.5px;color:var(--mut,#8f99ad);margin-top:6px}
  .thx-drop{display:block;margin-top:10px;border:2px dashed var(--line,#252b3a);border-radius:12px;padding:16px 12px;text-align:center;color:var(--mut,#8f99ad);cursor:pointer}
  .thx-drop:focus-visible{outline:2px solid var(--acc,#ffd23f);outline-offset:2px}
  .thx-drop b{display:block;color:var(--tx,#f2f4f9);font-size:14px;margin-bottom:2px}.thx-drop.over{border-color:var(--acc,#ffd23f);color:var(--tx,#f2f4f9)}
  .thx-msg{margin-top:8px;font-size:13px}.thx-msg.err{color:var(--err,#ff6b6b)}.thx-msg.ok{color:var(--ok,#2ee59d)}.thx-msg.warn{color:var(--warn,#ffd23f)}
  .thx-files{display:flex;gap:10px;flex-wrap:wrap;margin-top:8px}.thx-f{width:200px;font-size:12px;color:var(--mut,#8f99ad)}
  .thx-f img{display:block;width:200px;aspect-ratio:16/9;object-fit:cover;border-radius:8px;background:#000;margin-bottom:4px}
  .thx-f .thx-row{margin-top:4px}
  .thx-w{display:block;width:100%;max-width:720px;border-radius:8px;background:#000;margin:6px 0 10px}   /* the niche winners / the feed check: one wide picture */
  .thx-h{font-weight:700;font-size:14.5px;margin:6px 0 2px}.thx-sep{border-top:1px solid var(--line,#252b3a);margin:16px 0 10px}
  .thx-b.thx-go{background:var(--acc,#ffd23f);color:#111;border-color:var(--acc,#ffd23f)}.thx-b.thx-go:hover{filter:brightness(1.06)}
  .thx-warn{color:var(--warn,#ffd23f)}.thx-rgrid .thx-f{width:228px}.thx-rgrid .thx-f img{width:228px}
  .vgrid>div:has(>.thx-slot details.thx[open]){grid-column:1/-1}.vgrid>div:has(>.thx-slot details.thx[open])>video{max-width:480px}`;   /* My videos' clips grid: an open area takes the whole row */
  function addCss(){if(document.getElementById("thx-css"))return;const s=document.createElement("style");s.id="thx-css";s.textContent=css;document.head.appendChild(s);}
  function els(v){return [...document.querySelectorAll("[data-thv]")].filter(e=>e.getAttribute("data-thv")===v);}

  function body(v){const s=st(v),d=s.data;
    if(s.err&&!d)return `<div class="thx-msg err">${esc(s.err)}</div>`;
    if(!d)return `<div class="thx-n">${esc(t("common.loading"))}</div>`;
    const files=(d.files||[]).length?`<div class="thx-n" style="margin-top:12px">${esc(t("thumbs.made"))}</div><div class="thx-files">${d.files.map(f=>
      `<div class="thx-f"><a href="${esc(f.url)}" target="_blank" rel="noopener"><img loading="lazy" src="${esc(f.url)}" alt=""></a>${esc(t("thumbs.file",{name:f.name,kb:f.kb}))}
       <div class="thx-row"><a class="thx-b" href="${esc(f.url)}" download="${esc(d.slug+"-"+f.name)}">${esc(t("thumbs.download"))}</a></div></div>`).join("")}</div>`:"";
    const msg=s.msg?`<div class="thx-msg ${s.msgKind||""}" role="status">${esc(s.msg)}</div>`:"";
    if(d.vertical)return `<div class="thx-n">${esc(t("thumbs.vertical"))}</div>${files}`;
    /* the niche winners first (python -m studio.thumbnail winners): the prompt follows their pattern once Claude saved it */
    const win=d.winners?`<div class="thx-n">${esc(d.pattern?t("thumbs.winners_on"):t("thumbs.winners"))}</div><a href="${esc(d.winners)}" target="_blank" rel="noopener"><img class="thx-w" loading="lazy" src="${esc(d.winners)}" alt=""></a>`:"";
    const fd=d.feed?`<div class="thx-n" style="margin-top:12px">${esc(t("thumbs.feed"))}</div><a href="${esc(d.feed)}" target="_blank" rel="noopener"><img class="thx-w" loading="lazy" src="${esc(d.feed)}" alt=""></a>`:"";
    /* the AI assistant tab on (BETA): ChatGPT first (its own steps, the main button), Arena second - else Arena first as always */
    const arena=`<a class="thx-b" href="${esc(d.arena)}" target="_blank" rel="noopener noreferrer">${esc(t("thumbs.open"))} ↗</a>`,
      gpt=`<a class="thx-b${GPT?" thx-go":""}" href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">${esc(t("thumbs.open_gpt"))} ↗</a>`,
      steps=GPT?[t("thumbs.gpt_step1"),t("thumbs.gpt_step2"),t("thumbs.gpt_step3")]:[t("thumbs.step1"),t("thumbs.step2"),t("thumbs.step3")];
    return `${reaper(v,d,s)}<div class="thx-sep"></div><div class="thx-h">${esc(GPT?t("thumbs.gpt_title"):t("thumbs.ai_title"))}</div>
      ${win}<ol>${steps.map(x=>`<li>${esc(x)}</li>`).join("")}</ol>
      <textarea class="thx-p" spellcheck="false" oninput="ThumbBox.edit(this)">${esc(s.prompt??d.prompt)}</textarea>
      ${d.derived?`<div class="thx-n">${esc(t("thumbs.derived"))}</div>`:""}
      <div class="thx-row"><button type="button" class="thx-b" onclick="ThumbBox.copy(this)">${esc(t("thumbs.copy"))}</button>
        ${GPT?gpt+arena:arena+gpt}</div>
      <div class="thx-n">${esc(GPT?t("thumbs.arena_note"):t("thumbs.gpt_note"))}</div>
      <div class="thx-n">${esc(GPT?t("thumbs.gpt_privacy"):t("thumbs.privacy"))}</div>
      <label class="thx-drop" tabindex="0" role="button" onkeydown="ThumbBox.key(event,this)" ondragenter="ThumbBox.over(event,this,1)" ondragover="ThumbBox.over(event,this,1)" ondragleave="ThumbBox.over(event,this,0)" ondrop="ThumbBox.drop(event,this)">
        <b>${esc(t("thumbs.drop"))}</b>${esc(t("thumbs.drop_small"))}<input type="file" accept="image/jpeg,image/png,image/webp" hidden onchange="ThumbBox.pick(this)"></label>
      <div class="thx-row"><button type="button" class="thx-b" onclick="ThumbBox.frame(this)" ${s.busy?"disabled":""}>${esc(s.pick===undefined?t("thumbs.frame"):t("thumbs.frame_next"))}</button></div>
      ${msg}${files}${fd}<div class="thx-n" style="margin-top:10px">${esc(t("thumbs.notes"))}</div>`;}

  /* The Reaper's own thumbnails (studio/thumbmaker.py): up to 10 finished ones from the video's own pictures, words and details, made on
     this PC in about a minute - the button, the grid (Use this one = it joins Your thumbnails), the feed-size check */
  function reaper(v,d,s){const rp=d.reaper,items=(rp&&rp.items)||[];
    const msg=s.rmsg?`<div class="thx-msg ${s.rmsgKind||""}" role="status">${esc(s.rmsg)}</div>`:"";
    const grid=items.length?`<div class="thx-files thx-rgrid">${items.map(it=>`<div class="thx-f"><a href="${esc(it.url)}" target="_blank" rel="noopener"><img loading="lazy" src="${esc(it.url)}" alt=""></a>
        ${esc(t("thumbs.reaper_n",{n:it.n,look:t(`thumbs.look.${it.layout}`)}))}${it.reads?"":` · <span class="thx-warn">${esc(t("thumbs.reaper_small"))}</span>`}
        <div class="thx-row"><button type="button" class="thx-b" onclick="ThumbBox.use(this,${Number(it.n)||0})">${esc(t("thumbs.reaper_use"))}</button>
        <a class="thx-b" href="${esc(it.url)}" download="${esc(d.slug+"-"+it.n+".jpg")}">${esc(t("thumbs.download"))}</a></div></div>`).join("")}</div>`:"";
    const feed=rp&&rp.feed&&items.length?`<div class="thx-n" style="margin-top:10px">${esc(t("thumbs.reaper_feed"))}</div><a href="${esc(rp.feed)}" target="_blank" rel="noopener"><img class="thx-w" loading="lazy" src="${esc(rp.feed)}" alt=""></a>
        <div class="thx-n">${esc(t("thumbs.reaper_change"))}</div>`:"";
    return `<div class="thx-h">${esc(t("thumbs.reaper_title"))}</div><div class="thx-n" style="margin-top:0">${esc(t("thumbs.reaper_sub"))}</div>
      <div class="thx-row"><button type="button" class="thx-b thx-go" onclick="ThumbBox.reaper(this)" ${s.rbusy?"disabled":""}>${esc(items.length?t("thumbs.reaper_again"):t("thumbs.reaper_make"))}</button></div>
      ${msg}${grid}${feed}`;}

  /* the box being typed in is never replaced: the new HTML is built aside and the live textarea (its text, cursor, undo) moves into it */
  function paint(v){const s=st(v);els(v).forEach(e=>{
    let det=e.querySelector("details.thx");
    if(!det){e.innerHTML=`<details class="thx"><summary>${esc(t("thumbs.summary"))}<span class="thx-s">${esc(t("thumbs.sub"))}</span></summary><div class="thx-in"></div></details>`;
      det=e.querySelector("details.thx");det.open=s.open;det.addEventListener("toggle",()=>{st(v).open=det.open;if(det.open&&!st(v).data)load(v);});}
    if(det.open!==s.open)det.open=s.open;
    const box=det.querySelector(".thx-in"),h=body(v);
    if(box._h===h)return;
    const ta=box.querySelector(".thx-p"),act=ta&&document.activeElement===ta;
    if(!act){box.innerHTML=h;box._h=h;return;}
    const sel=[ta.selectionStart,ta.selectionEnd,ta.scrollTop],tmp=document.createElement("div");tmp.innerHTML=h;
    const nt=tmp.querySelector(".thx-p");
    if(nt)nt.replaceWith(ta);
    box.replaceChildren(...tmp.childNodes);box._h=h;
    if(nt&&document.activeElement!==ta){ta.focus({preventScroll:true});try{ta.setSelectionRange(sel[0],sel[1]);}catch(x){}ta.scrollTop=sel[2];}});}

  async function load(v){const s=st(v);if(s.loading)return;s.loading=true;
    try{const r=await fetch("/api/thumbnail?video="+encodeURIComponent(v)),j=await r.json();
      if(!r.ok||j.error){s.err=j.error||t("thumbs.no_studio");}else{s.data=j;s.err=null;}}
    catch(e){s.err=t("thumbs.no_studio");}
    s.loading=false;paint(v);}

  function vOf(el){const h=el.closest("[data-thv]");return h?h.getAttribute("data-thv"):null;}
  /* the words that go on the picture: the 1st quoted text of the prompt box = the title, the 1st quoted text after a "yellow" that comes
     AFTER the title = the hook (a winners' pattern may say "yellow" before the title: "the key word in yellow", "yellow sunlight") */
  function words(v){const s=st(v),txt=String(s.prompt??(s.data||{}).prompt??""),Q=/["“”]([^"“”\n]{1,80})["“”]/;
    const q=Q.exec(txt),from=q?q.index+q[0].length:0,yi=txt.slice(from).search(/yellow/i),l=yi>=0?Q.exec(txt.slice(from+yi)):null;
    return {title:q?q[1].trim():"",line:l?l[1].trim():""};}
  async function send(v,file){const s=st(v);
    if(!file)return;
    if(!/^image\/(jpeg|png|webp)$/.test(file.type||"")&&!/\.(jpe?g|png|webp)$/i.test(file.name||"")){s.msg=t("thumbs.not_image");s.msgKind="err";paint(v);return;}
    s.msg=t("thumbs.sending");s.msgKind="";paint(v);
    const fd=new FormData();fd.append("video",v);fd.append("file",file);
    try{const r=await fetch("/api/thumbnail/upload",{method:"POST",body:fd}),j=await r.json();
      if(!r.ok||j.error){s.msg=j.error||t("thumbs.no_studio");s.msgKind="err";}
      else{const f=j.file||{};
        if(f.fit==="trim"||f.fit==="blur"){s.msg=f.fit==="blur"?t("thumbs.blur_fit"):f.axis==="width"?t("thumbs.trim_lr"):t("thumbs.trim_tb");s.msgKind="warn";}
        else{s.msg=t("thumbs.ready_up");s.msgKind="ok";}
        if(s.data){s.data.files=j.files;s.data.feed=j.feed||null;}}}
    catch(e){s.msg=t("thumbs.no_studio");s.msgKind="err";}
    paint(v);}

  window.ThumbBox={
    slot(v){return `<div class="thx-slot" data-thv="${esc(v)}"></div>`;},
    mountAll(){addCss();const seen=new Set();document.querySelectorAll("[data-thv]").forEach(e=>{const v=e.getAttribute("data-thv");
      if(seen.has(v))return;seen.add(v);paint(v);if(st(v).open&&!st(v).data)load(v);});},
    hold(root){const a=document.activeElement,live=root?[...root.querySelectorAll("[data-thv]")].filter(e=>e.firstChild):[];
      const keep=a&&a.classList&&a.classList.contains("thx-p")&&live.some(e=>e.contains(a))?[a,a.selectionStart,a.selectionEnd,a.scrollTop]:null;
      return()=>{if(root)root.querySelectorAll("[data-thv]").forEach(n=>{if(n.firstChild)return;
          const i=live.findIndex(e=>e.getAttribute("data-thv")===n.getAttribute("data-thv"));if(i>=0){n.replaceWith(live[i]);live.splice(i,1);}});
        if(keep&&keep[0].isConnected&&document.activeElement!==keep[0]){keep[0].focus({preventScroll:true});try{keep[0].setSelectionRange(keep[1],keep[2]);}catch(x){}keep[0].scrollTop=keep[3];}
        window.ThumbBox.mountAll();};},
    edit(ta){const v=vOf(ta);if(v)st(v).prompt=ta.value;},
    copy(b){const v=vOf(b),ta=b.closest(".thx-in").querySelector(".thx-p"),txt=ta?ta.value:(st(v).data||{}).prompt||"";
      if(typeof copyText==="function")return copyText(txt,{btn:b,title:t("thumbs.copy"),where:GPT?"ChatGPT":"Arena"});
      try{navigator.clipboard.writeText(txt);}catch(e){}},
    over(e,el,on){e.preventDefault();el.classList.toggle("over",!!on);},
    key(e,el){if(e.target!==el||(e.key!=="Enter"&&e.key!==" "))return;e.preventDefault();const i=el.querySelector("input[type=file]");if(i)i.click();},
    drop(e,el){e.preventDefault();el.classList.remove("over");const f=(e.dataTransfer&&e.dataTransfer.files||[])[0];send(vOf(el),f);},
    pick(inp){const v=vOf(inp),f=inp.files&&inp.files[0];inp.value="";send(v,f);},
    async frame(b){const v=vOf(b),s=st(v);if(s.busy)return;
      const pick=s.pick===undefined?0:s.pick+1,w=words(v),body={video:v,pick};
      if(w.title)body.title=w.title;
      if(s.prompt!==undefined)body.line=w.line;       /* the member edited the box: their hook (or none); else the kit's */
      s.busy=true;s.msg=t("thumbs.framing");s.msgKind="";paint(v);
      try{const r=await fetch("/api/thumbnail/frame",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}),j=await r.json();
        if(!r.ok||j.error){s.msg=j.error||t("thumbs.no_studio");s.msgKind="err";}
        else{s.pick=j.pick||0;s.msg=j.captions?t("thumbs.ready_frame_caps"):t("thumbs.ready_frame");s.msgKind="ok";if(s.data){s.data.files=j.files;s.data.feed=j.feed||null;}}}
      catch(e){s.msg=t("thumbs.no_studio");s.msgKind="err";}
      s.busy=false;paint(v);},
    async reaper(b){const v=vOf(b),s=st(v);if(s.rbusy)return;
      s.rbusy=true;s.rmsg=t("thumbs.reaper_making");s.rmsgKind="";paint(v);
      try{const r=await fetch("/api/thumbnail/reaper",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({video:v})}),j=await r.json();
        if(!r.ok||j.error){s.rmsg=j.error||t("thumbs.no_studio");s.rmsgKind="err";}
        else{if(s.data)s.data.reaper=j.reaper;s.rmsg=j.checked===false?t("thumbs.reaper_ready_nocheck"):t("thumbs.reaper_ready");s.rmsgKind=j.checked===false?"warn":"ok";}}
      catch(e){s.rmsg=t("thumbs.no_studio");s.rmsgKind="err";}
      s.rbusy=false;paint(v);},
    async use(b,n){const v=vOf(b),s=st(v);
      try{const r=await fetch("/api/thumbnail/reaper/use",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({video:v,n})}),j=await r.json();
        if(!r.ok||j.error){s.rmsg=j.error||t("thumbs.no_studio");s.rmsgKind="err";}
        else{s.rmsg=t("thumbs.reaper_used",{n});s.rmsgKind="ok";if(s.data){s.data.files=j.files;s.data.feed=j.feed||null;}}}
      catch(e){s.rmsg=t("thumbs.no_studio");s.rmsgKind="err";}
      paint(v);}
  };
})();
