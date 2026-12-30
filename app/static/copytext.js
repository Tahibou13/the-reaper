// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* copyText(text, opts) - the studio's one copy routine (Niche Finder, Script Reaper, Style catalog). It has to work in a normal tab,
   inside the Ideation frame (/ideation hosts /niche, /scripts, /voices in an <iframe allow="clipboard-write">) and in the Claude desktop
   Browser pane, where navigator.clipboard is often refused ("Document is not focused" / NotAllowedError):
     1. navigator.clipboard.writeText when the page is allowed to,
     2. else a hidden textarea + document.execCommand("copy") (allowed right after a click, also in frames and embedded browsers),
     3. else a small box with the text already selected and "press Ctrl+C" - never only a toast.
   opts: {btn: the clicked button (shows "Copied ✓" for 1.5 s), done(how): runs after 1, 2 or a Ctrl+C in the box, title: the box's title,
   where: where the member pastes it (default "your Claude Code tab"; e.g. "YouTube Studio" for a title / description / tags),
   nobox: never step 3 - a text that must not be shown on the page (Team mode's join code): "none" when 1 and 2 were refused}.
   Resolves to "api" | "exec" | "box" | "none". */
(function(){
  "use strict";
  const MAC=/Mac|iPhone|iPad/i.test(navigator.platform||navigator.userAgent||""), KEY=MAC?"Cmd+C":"Ctrl+C";

  function viaApi(text){
    if(!navigator.clipboard||typeof navigator.clipboard.writeText!=="function"||window.isSecureContext===false)return Promise.resolve(false);
    let p;try{p=navigator.clipboard.writeText(text)}catch(e){return Promise.resolve(false)}
    /* a refused write rejects; some embedded browsers never answer - give up after 1.2 s (the click still counts for step 2) */
    return Promise.race([Promise.resolve(p).then(()=>true,()=>false),new Promise(r=>setTimeout(()=>r(false),1200))]);
  }

  function viaExec(text){
    const d=document,ta=d.createElement("textarea"),prev=d.activeElement,sel=d.getSelection&&d.getSelection(),
      rng=sel&&sel.rangeCount?sel.getRangeAt(0):null;
    ta.value=text;ta.setAttribute("readonly","");ta.setAttribute("aria-hidden","true");ta.tabIndex=-1;
    ta.style.cssText="position:fixed;top:0;left:0;width:2em;height:2em;margin:0;padding:0;border:0;outline:0;box-shadow:none;background:transparent;opacity:0;pointer-events:none";
    (d.body||d.documentElement).appendChild(ta);
    let ok=false;
    try{ta.focus({preventScroll:true});ta.select();ta.setSelectionRange(0,text.length);ok=d.execCommand("copy")===true}catch(e){ok=false}
    ta.remove();
    try{if(rng&&sel){sel.removeAllRanges();sel.addRange(rng)}if(prev&&prev.focus&&prev!==d.body)prev.focus({preventScroll:true})}catch(e){}
    return ok;
  }

  function box(text,o){
    const d=document,old=d.getElementById("copybox");if(old)old.remove();
    const w=d.createElement("div");w.id="copybox";w.setAttribute("role","dialog");w.setAttribute("aria-modal","true");
    w.style.cssText="position:fixed;inset:0;z-index:2147483000;background:rgba(0,0,0,.62);display:flex;align-items:center;justify-content:center;padding:16px";
    w.innerHTML='<div style="width:min(560px,100%);background:var(--panel,#10131b);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);border-radius:16px;padding:18px 18px 14px;'+
      'font:14px/1.5 \'Segoe UI\',system-ui,sans-serif;box-shadow:0 20px 60px rgba(0,0,0,.5)">'+
      '<b class="cb-t" style="font-size:16px;display:block"></b>'+
      '<p class="cb-p" style="margin:6px 0 10px;color:var(--nl3,#c9d1e3)"></p>'+
      '<textarea class="cb-x" readonly spellcheck="false" style="box-sizing:border-box;width:100%;min-height:96px;resize:vertical;font:13px/1.5 Consolas,monospace;'+
      'color:var(--tx,#f2f4f9);background:var(--nd1,#0b0d13);border:1px solid var(--acc,#ffd23f);border-radius:10px;padding:10px 12px"></textarea>'+
      '<div style="display:flex;gap:10px;align-items:center;margin-top:10px"><span class="cb-ok" style="color:var(--ok,#2ee59d);font-weight:700" aria-live="polite"></span>'+
      '<button type="button" class="cb-c" style="margin-inline-start:auto;font:inherit;font-weight:700;cursor:pointer;border:1px solid var(--line,#252b3a);border-radius:10px;padding:8px 16px;'+
      'background:var(--panel2,#161a25);color:var(--tx,#f2f4f9)"></button></div></div>';
    const q=s=>w.querySelector(s),ta=q(".cb-x");
    q(".cb-c").textContent=t("common.close");
    w.setAttribute("aria-label",o.title||t("copytext.title"));
    q(".cb-t").textContent=o.title||t("copytext.title");
    const where=o.where||t("copytext.where_default");
    q(".cb-p").textContent=t("copytext.blocked",{key:KEY,where:where});
    ta.value=text;
    let shut=false;
    const close=()=>{shut=true;w.remove();d.removeEventListener("keydown",esc,true);d.removeEventListener("copy",onCopy,true)},
      esc=e=>{if(e.key==="Escape"){e.stopPropagation();e.preventDefault();close()}},   /* only this box: not the window behind it */
      pick=()=>{ta.focus({preventScroll:true});ta.select()},
      onCopy=()=>{if(shut||d.activeElement!==ta)return;q(".cb-ok").textContent=t("copytext.copied_where",{where:where});setTimeout(close,1400);
        if(o.done)try{o.done("box")}catch(e){}};
    q(".cb-c").onclick=close;w.addEventListener("click",e=>{if(e.target===w)close()});d.addEventListener("keydown",esc,true);d.addEventListener("copy",onCopy,true);
    ta.addEventListener("focus",()=>ta.select());ta.addEventListener("mouseup",e=>{e.preventDefault();ta.select()});
    (d.body||d.documentElement).appendChild(w);pick();setTimeout(pick,30);
  }

  function copied(how,o){
    const b=o.btn;
    if(b&&b.nodeType===1){if(b.dataset.copyLabel===undefined)b.dataset.copyLabel=b.textContent;b.textContent=t("common.copied");
      clearTimeout(b._copyT);b._copyT=setTimeout(()=>{b.textContent=b.dataset.copyLabel;delete b.dataset.copyLabel},1500)}
    if(o.done)try{o.done(how)}catch(e){}
  }

  window.copyText=async function(text,o){
    o=o||{};text=String(text==null?"":text);
    if(await viaApi(text)){copied("api",o);return "api"}
    if(viaExec(text)){copied("exec",o);return "exec"}
    if(o.nobox)return "none";
    box(text,o);return "box";
  };
})();
