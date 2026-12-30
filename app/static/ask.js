// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* ask(text, opts) / say(text) / askInput(text, opts) - the studio's own "are you sure?", message and one-line question boxes, drawn ON
   the page. window.confirm() / alert() / prompt() are blocked in the Claude desktop Browser pane and in some embedded frames: confirm()
   returns false at once without showing anything (every confirm-guarded button looked dead - the GTA 6 Farm's Download the pack,
   2026-11-09), alert() and prompt() never appear. So nothing in the studio calls them (tools/gta6_footage_selftest.py checks every
   page) - use these instead:
     if(!await ask("Remove this niche?",{ok:"Remove",danger:true}))return;     -> resolves true (ok, Enter) / false (cancel, Esc, click outside)
     say("Something went wrong: ...");                                          -> resolves when closed (no need to await)
     const s=await askInput("Stars (1-5):",{value:"5"});if(s===null)return;    -> the typed text (ok, Enter; "" when empty) / null (cancel, Esc, click outside)
   opts: {ok: the confirm button's label (default "OK"), cancel: (default "Cancel"), danger: red confirm button, value: askInput's
   starting text (selected: typing replaces it)}. Like the browser's own box, Enter on a focused Cancel cancels and the second click of
   a double click on the button that opened the box never closes it. */
(function(){
  "use strict";
  let css=false;
  function style(){
    if(css)return;css=true;
    const s=document.createElement("style");
    s.textContent=".askbg{position:fixed;inset:0;z-index:2147483000;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:16px}"+
      ".askbox{max-width:460px;width:100%;background:var(--nd2,#16181d);color:var(--nl4,#eceff4);border:1px solid var(--nd4,#2c313a);border-radius:14px;padding:20px 22px;box-shadow:0 20px 60px rgba(0,0,0,.5);font:15px/1.45 system-ui,-apple-system,Segoe UI,sans-serif}"+
      ".askbox p{margin:0 0 16px;white-space:pre-wrap;word-break:break-word}"+
      ".askbox input.askin{display:block;width:100%;box-sizing:border-box;margin:0 0 16px;padding:8px 10px;font:inherit;border-radius:9px;border:1px solid var(--nd5,#3a404b);background:var(--nd1,#0f1115);color:var(--nl4,#eceff4)}"+
      ".askbtns{display:flex;gap:10px;justify-content:flex-end}"+
      ".askbtns button{font:600 14px system-ui,-apple-system,Segoe UI,sans-serif;border-radius:9px;padding:8px 16px;cursor:pointer;border:1px solid var(--nd5,#3a404b);background:var(--nd3,#23272f);color:var(--nl4,#eceff4)}"+
      ".askbtns button.askok{background:#3b82f6;border-color:#3b82f6;color:#fff}"+
      ".askbtns button.askok.askdanger{background:#e5484d;border-color:#e5484d}";
    (document.head||document.documentElement).appendChild(s);
  }
  function box(text,o,two,field){
    style();
    return new Promise(res=>{
      const bg=document.createElement("div"),prev=document.activeElement;
      bg.className="askbg";bg.setAttribute("role","dialog");bg.setAttribute("aria-modal","true");
      bg.innerHTML='<div class="askbox"><p></p>'+(field?'<input type="text" class="askin">':'')+'<div class="askbtns">'+(two?'<button type="button" class="askno"></button>':'')+
        '<button type="button" class="askok'+(o.danger?' askdanger':'')+'"></button></div></div>';
      const yes=bg.querySelector(".askok"),no=bg.querySelector(".askno"),inp=bg.querySelector(".askin");
      bg.querySelector("p").textContent=String(text==null?"":text);
      yes.textContent=o.ok||t("common.ok");
      if(no)no.textContent=o.cancel||t("common.cancel");
      if(inp){inp.value=o.value==null?"":String(o.value);inp.setAttribute("aria-label",String(text==null?"":text));}
      function done(v){document.removeEventListener("keydown",key,true);bg.remove();try{prev&&prev.focus&&prev.focus({preventScroll:true})}catch(e){}res(inp?(v?inp.value:null):v)}
      function key(e){if(e.isComposing)return;   /* (an Enter that ends a word typed with an input method is no answer) */
        if(e.key==="Escape"){e.preventDefault();e.stopPropagation();done(!two)}
        else if(e.key==="Enter"){e.preventDefault();e.stopPropagation();done(!no||document.activeElement!==no)}}   /* Enter on a focused Cancel cancels */
      bg.addEventListener("click",e=>{if(e.target===bg&&e.detail<2)done(!two)});   /* the 2nd click of a double click on the button that opened the box lands here: no answer */
      yes.onclick=()=>done(true);
      if(no)no.onclick=()=>done(false);
      document.addEventListener("keydown",key,true);
      (document.body||document.documentElement).appendChild(bg);
      if(inp){inp.focus({preventScroll:true});inp.select();}else yes.focus({preventScroll:true});
    });
  }
  window.ask=(text,opts)=>box(text,opts||{},true);
  window.say=(text,opts)=>box(text,opts||{},false);
  window.askInput=(text,opts)=>box(text,opts||{},true,true);
})();
