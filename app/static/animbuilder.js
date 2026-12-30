// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
/* animbuilder.js - the Animation Builder tab of the home page (#anim; research/animation_builder/DESIGN.md section 3).
   Every animation the member has - from their own videos (each shot template of projects/*, videos still being made too), their
   own reaped styles and the public catalog / style packs - each with a still at once and a short moving preview. They tick the ones
   they like (1 to 24), pick colours or a theme, watch it live, name it and Save: a style of their own (YOUR STYLE on HOME).

   window.AnimBuilder = {load(), poll()}: index.html's page("anim") calls load(scope) (the first call builds the tab and loads the data,
   later calls load it again when it is older than 30 s); index.html's shared 3 s interval calls poll() while the tab is visible -
   it asks GET /api/animbuilder/status only while the index job or a preview reel runs.
   load("gta") = the GTA 6 Farm's shortcut (/#anim:gta6, 2026-11-09): only the GTA animations (the 7 GTA style packs + Game Hype),
   the catalog grouped by style, and the GTA 6 colours when nothing is ticked yet - a chip "GTA 6 animations x" shows it and clears
   it; load("") (the tab itself) shows everything again. The scope lives in this page only (never saved).
   The API (app/animbuilder_api.py, DESIGN section 4): GET /api/animbuilder (+ /status), POST /mine /draft /live /save,
   GET /style/<id>, POST /style/<id>/rename, POST /style/<id>/reel, DELETE /style/<id>; media /thumb/<name>.jpg, /vwin/<eid>
   (Range: the finished render's window, read in <= 2 MiB slices), /clip/<eid>.mp4, /live/<h>/index.html | play.html, /player.js.
   Refusals come back as codes ({ok: false, code, why: [names]}) -> idx.anim.why.<code>.

   Previews follow the page's own policy (index.html lazyVids / pvHover / PLAYV, "Moving previews"): ONE <video data-src poster
   preload="none"> per card, the hovered card plays; a reel window "#t=a,b" loops inside its window (a timeupdate guard - "#t="
   alone loops back to 0); a card that leaves the screen gives its video back (Chrome caps live media players); the real posters
   are asked for only for cards on screen, 3 at a time (the server makes a missing one on demand, a neutral still on failure).
   Ticking toggles classes only (re-rendering a card list restarts every preview); a group's HTML is replaced only when its text
   changed. Ticks + the build panel live in this browser (localStorage, every access in try/catch) and as the server draft
   (POST /draft, 1 s after a change: Claude reads it - "save what I ticked as GTA Mix").
   Texts: t() / th() / tn() with keys idx.anim.* (app/static/i18n/*.json, 7 languages); animation / style names are English data.
   AnimBuilder._test = the pure helpers (tools/animbuilder_page_selftest.py runs them in node). */
(function(){
"use strict";
const G=typeof window!=="undefined"?window:globalThis;
const API="/api/animbuilder", NEUTRAL=API+"/thumb/neutral.jpg";
const KINDS=["titles","labels","numbers","maps","charts","timelines","quotes","photos","compare","documents","callouts","other"];
const CHECK=["titles","labels","numbers","maps","quotes"];          // the plan check's kinds
const ROLES=["accent","accent2","light","dark"];
const NAMED=["original","gta6","neon","gold","red","teal"];        // the preset cards before the "Like <style>" ones
const BASE=[                                                     // = studio/animbuilder_rt.PRESETS, when the API sends none
  {id:"original",accent:null,accent2:null,light:null,dark:null},
  {id:"gta6",accent:"#FF4D6D",accent2:"#3DF2C4",light:"#FFF3D6",dark:"#081036",fonts:"gta6"},
  {id:"neon",accent:"#FF2E93",accent2:"#2EE6D6",light:null,dark:"#0B0618"},
  {id:"gold",accent:"#E9B44C",accent2:null,light:"#F7F4EE",dark:"#0E0C0A"},
  {id:"red",accent:"#E5383B",accent2:null,light:null,dark:"#0D0D0F"},
  {id:"teal",accent:"#2EC4B6",accent2:null,light:null,dark:"#071A1F"}];
const PACES=["auto","calm","normal","fast"], DENS=["auto","calm","normal","busy"];
const FOLD=12, MINIS=8, LIKE_MAX=8, HEX=/^#[0-9a-f]{6}$/i, LSK="yta_ab_";

/* ------------------------------------------------------------------ small helpers */
const q1=(s,r)=>(r||document).querySelector(s), qa=(s,r)=>[...(r||document).querySelectorAll(s)];
const E=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function lsGet(k,d){try{const v=G.localStorage.getItem(LSK+k);return v==null?d:JSON.parse(v);}catch(e){return d;}}
function lsSet(k,v){try{G.localStorage.setItem(LSK+k,JSON.stringify(v));}catch(e){}}
/* one API call -> {status, ok, j}. A GET (and the idempotent POST /live) is tried up to 3 times when the answer never arrives or
   arrives cut: an antivirus web shield on a member's PC cuts large localhost answers now and then (seen here: 1 in 6 of a 145 KB one). */
async function call(method,url,body,again){
  const tries=method==="GET"||again?3:1;let res={status:0,ok:false,j:{}};
  for(let i=0;i<tries;i++){
    if(i)await new Promise(ok=>setTimeout(ok,250*i));
    let r;
    try{r=await fetch(url,{method,cache:"no-store",headers:body===undefined?{}:{"Content-Type":"application/json"},
      body:body===undefined?undefined:JSON.stringify(body)});}catch(e){continue;}
    let j=null;try{j=await r.json();}catch(e){j=null;}
    res={status:r.status,ok:r.ok&&!!j&&j.ok!==false,j:j||{}};
    if(j||!r.ok)return res;}
  return res;}
const cleanName=s=>String(s||"").replace(/\s+/g," ").trim().slice(0,40);
const up=v=>typeof v==="string"&&HEX.test(v)?v.toUpperCase():null;
function lum(hex){                                                 // HLS lightness 0..1 of #RRGGBB (null: not a colour)
  if(typeof hex!=="string"||!HEX.test(hex))return null;
  const c=[1,3,5].map(i=>parseInt(hex.substr(i,2),16)/255);return (Math.max(...c)+Math.min(...c))/2;}
const keysOf=o=>Array.isArray(o)?o.map(String):o&&typeof o==="object"?Object.keys(o):[];
const fromOf=a=>Array.isArray(a.from)?a.from:a.from?[a.from]:[];
const kindOf=a=>KINDS.includes(a.kind)?a.kind:"other";
const kindName=k=>KINDS.includes(k)&&k!=="other"?t(`idx.anim.kind.${k}`):t("idx.anim.kind.misc");   // "other" is a plural form name: never a key's last part
const layName=l=>["any","over","full"].includes(l)?t(`idx.anim.layout.${l}`):"";
const visible=()=>{const p=document.getElementById("pAnim");return !!p&&!p.hidden;};
const fx2=v=>Math.round((+v||0)*100)/100;

/* ------------------------------------------------------------------ state */
let D=null, AM=new Map(), VM=new Map(), SM=new Map(), HID=new Set(), ADDED=new Set(), LAST=0, LOADING=null, BOOTED=false;
let TOPEN=!!lsGet("tagsOpen",false);                             // the Tags box (kind + place chips): folded until opened
let VIEW="pick", PICK_Y=0, MODAL=null, RENAMING=null, CHIP_RN=null, SAVING=false, SAVED=null, DRAFT_T=0, QT=0, GK=new Map(), MSG_T=0;
const TK=new Map();                                              // key -> {label, keep}: the ticks, in tick order
const F=Object.assign({tab:"",kind:"",layout:"",q:"",gm:"video",gc:"style"},lsGet("filters",{})||{});
if(F.tv!==2){F.tab="";F.tv=2;}                                  // (2026-11-09: the Catalog opens first - once for everyone, then each
                                                                 //  member's own choice of tab is remembered again)
const OPEN=new Set();                                            // groups unfolded with "Show all"
let SCOPE="", SCOPE_F=null;                                      // "gta" = opened from the GTA 6 Farm: only its animations; SCOPE_F =
                                                                 // the member's own tab / grouping / filters meanwhile (restored after)
const P={name:"",niche:"",preset:"original",custom:{accent:"#FF2D55",accent2:null,light:null,dark:null},fonts:"keep",look:null,
  pace:"auto",density:"auto",update:null};
(function restore(){
  const tk=lsGet("ticks",null);
  if(Array.isArray(tk))for(const x of tk)if(Array.isArray(x)&&typeof x[0]==="string")TK.set(x[0],{label:String((x[1]||{}).label||""),keep:!!(x[1]||{}).keep});
  P._local=Array.isArray(tk);                                    // false: no ticks saved in this browser -> the server draft may fill them
  const p=lsGet("panel",null);if(p&&typeof p==="object")panelFrom(p);})();
function panelFrom(p){
  if(typeof p.name==="string")P.name=p.name.slice(0,40);
  if(typeof p.niche==="string")P.niche=p.niche.slice(0,80);
  if(typeof p.preset==="string")P.preset=p.preset;
  const c=p.custom||(p.colors&&p.colors.preset==="custom"?p.colors:null);
  if(c&&typeof c==="object")for(const r of ROLES)P.custom[r]=up(c[r])||(r==="accent"?P.custom.accent:null);
  if(p.fonts==="gta6"||p.fonts==="keep")P.fonts=p.fonts;
  P.look=typeof p.look==="string"&&p.look?p.look:null;
  if(PACES.includes(p.pace))P.pace=p.pace;
  if(DENS.includes(p.density))P.density=p.density;
  P.update=typeof p.update==="string"&&/^ab_[a-z0-9_]{1,24}$/.test(p.update)?p.update:null;}
function persist(){lsSet("ticks",[...TK]);lsSet("panel",{name:P.name,niche:P.niche,preset:P.preset,custom:P.custom,fonts:P.fonts,look:P.look,
  pace:P.pace,density:P.density,update:P.update});}
const saveFilters=()=>lsSet("filters",SCOPE_F?Object.assign({},F,SCOPE_F):F);   // the GTA scope's overrides are never saved

/* ------------------------------------------------------------------ the data (GET /api/animbuilder) */
function ingest(j){
  D=j;D.limits=Object.assign({min:1,max:24},j.limits||{});
  AM=new Map();(j.animations||[]).forEach((a,i)=>{if(a&&typeof a.key==="string"){a._i=i;AM.set(a.key,a);}});
  VM=new Map((j.videos||[]).filter(v=>v&&v.slug).map(v=>[v.slug,v]));
  SM=new Map((j.styles||[]).filter(s=>s&&s.id).map(s=>[s.id,s]));
  HID=new Set(keysOf(j.mine&&j.mine.hidden).concat([...AM.values()].filter(a=>a.hidden).map(a=>a.key)));
  ADDED=new Set(keysOf(j.mine&&j.mine.added));
  LAST=Date.now();}
const isMine=a=>fromOf(a).length>0||ADDED.has(a.key);
const isPublic=a=>a.src!=="mystyle";
const inTab=(a,tab)=>tab==="mine"?isMine(a)&&!HID.has(a.key):isPublic(a);
const mineCount=()=>{let n=0;for(const a of AM.values())if(inTab(a,"mine"))n++;return n;};
const curTab=()=>F.tab==="mine"||F.tab==="catalog"?F.tab:"catalog";   // the Catalog first: a style is built from it
const isGta=a=>/^gta_/.test(String(a&&a.style||""))||!!a&&a.style==="gamehype";   // the 7 GTA style packs + Game Hype (the gh_* devices)
const inScope=a=>SCOPE!=="gta"||isGta(a);
function setScope(s){
  s=s==="gta"?"gta":"";if(s===SCOPE)return;SCOPE=s;
  const qi=q1("#abQ");
  if(s==="gta"){
    SCOPE_F={tab:F.tab,gc:F.gc,kind:F.kind,layout:F.layout,q:F.q};          // put aside, never saved over (saveFilters)
    F.tab="catalog";F.gc="style";F.kind="";F.layout="";F.q="";if(qi)qi.value="";
    if(!TK.size&&P.preset==="original")P.preset="gta6";                      // a fresh start shows the GTA 6 colours - in memory
    return;}                                                                 // only (no ticks saved: a server draft still loads)
  if(SCOPE_F){Object.assign(F,SCOPE_F);SCOPE_F=null;if(qi)qi.value=F.q||"";}}  // everything again: the member's own filters back
const building=()=>!!(D&&(D.building||(D.progress&&D.progress.running)));
const reelBusy=()=>!!(D&&(D.built||[]).some(b=>b.reel==="waiting"||b.reel==="rendering"));

async function fetchAll(){
  if(LOADING)return LOADING;
  LOADING=(async()=>{
    const r=await call("GET",API);
    if(r.status===404&&!r.j.animations){restartNeeded();return;}
    if(!r.status||!Array.isArray(r.j.animations)){if(!D)loadFailed();return;}
    const first=!D;ingest(r.j);
    if(first)firstData();
    render();
  })().finally(()=>{LOADING=null;});
  return LOADING;}
function firstData(){
  const dr=D.draft;
  if(!P._local&&dr&&Array.isArray(dr.keys)&&dr.keys.length){      // a new browser: the server draft (C7)
    for(const k of dr.keys.slice(0,D.limits.max))TK.set(k,{label:String((dr.labels||{})[k]||""),keep:(dr.keep||[]).includes(k)});
    panelFrom(Object.assign({},dr,{custom:dr.colors&&dr.colors.preset==="custom"?dr.colors:null,preset:dr.colors&&dr.colors.preset||"original"}));
    persist();}}
function restartNeeded(n){                                       // a studio started before this tab's API: the restart bar
  const box=q1("#abGroups");if(box&&!n)box.innerHTML=`<div class="abempty">${th("restart.opens_after",{what:t("restart.page.anim")})}</div>`;
  /* no target: restart.js checks a target with HEAD and "/" always answers (it would hide the bar at once); after the restart it
     reloads this page, and its #anim opens the tab again */
  if(G.StudioUpdate&&StudioUpdate.need)StudioUpdate.need(t("restart.page.anim"));
  else if((n||0)<20)setTimeout(()=>restartNeeded((n||0)+1),500);}   // restart.js loads after this file
function loadFailed(){
  const box=q1("#abGroups");if(box)box.innerHTML=`<div class="abempty">${th("idx.anim.load_failed")}<div><button type="button" class="ghost" data-act="retry">${th("common.try_again")}</button></div></div>`;}

/* ------------------------------------------------------------------ the tab's frame (built once) */
const CSS=`
#pAnim .abhero{padding:34px 0 14px}#pAnim .abhero h2{font-size:clamp(30px,4.6vw,56px)}#pAnim .abhero p{font-size:16px;margin-top:12px}
#pAnim .abhero .how{margin-top:18px}
.abwrap{position:relative}
.abbar{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin:6px 0 10px}
.abbar .tabs{margin:0}.abbar .tabs button{display:inline-flex;align-items:center;gap:8px}
.abbar .tabs .abn{font-size:11.5px;font-weight:800;border-radius:999px;padding:1px 8px;background:rgba(127,127,127,.22)}
.abbar input[type=search]{flex:1 1 240px;min-width:0;width:auto;padding:10px 13px;border-radius:11px;border:1px solid var(--line,#252b3a);background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);font:inherit}
.abgl{display:flex;align-items:center;gap:8px;flex:none}.abgl label{margin:0;white-space:nowrap}.abgl select{width:auto;padding:8px 10px}
.abchips{display:flex;flex-wrap:wrap;gap:7px;margin:6px 0}.abchips .chip{padding:6px 13px;font-size:13px}
.abtagb{display:inline-flex;align-items:center;gap:7px;flex:none;padding:9px 13px;border-radius:11px;border:1px solid var(--line,#252b3a);background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);font:inherit;font-weight:700;cursor:pointer}
.abtagb:hover{border-color:var(--mut,#8f99ad)}.abtagb.on{border-color:var(--acc,#ffd23f)}
.abtagb .abtagon{font-weight:600;color:var(--acc,#ffd23f);max-width:260px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.abtagb .abtagon:empty{display:none}
.abtagb .abcar{font-size:11px;transition:transform .15s}.abtagb[aria-expanded=true] .abcar{transform:rotate(180deg)}
.abtags{border:1px solid var(--line,#252b3a);border-radius:12px;padding:4px 12px;margin:0 0 10px;background:var(--panel2,#161a25)}
.abbar .abscopes{margin:0}.abbar .abscopes:empty{display:none}
.abstat{min-height:4px;margin:8px 0}.abidx{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--mut,#8f99ad)}.abidx .pbar{height:5px;max-width:520px}
.abempty{padding:34px 16px;text-align:center;color:var(--mut,#8f99ad);font-size:14.5px}.abempty div{margin-top:12px}
.abg{margin-top:22px}.abg .gh{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px;margin-bottom:10px}
.abg .gh b{font-size:16.5px}.abg .gh .vt{font-weight:700;color:var(--tx,#f2f4f9)}.abg .gh .sub{font-size:12.5px;color:var(--mut,#8f99ad)}
.abg .gh .mine{font-size:10px;font-weight:900;letter-spacing:.06em;background:#fff;color:#111;border-radius:999px;padding:2px 8px}
.abg .gh .tka{margin-inline-start:auto;padding:5px 12px;font-size:12.5px}
.abgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(196px,1fr));gap:12px}
.abc{position:relative;min-width:0;border:2px solid var(--line,#252b3a);border-radius:14px;background:var(--panel2,#161a25);overflow:hidden;cursor:pointer;transition:border-color .15s,box-shadow .15s;text-align:start}
.abc:hover{border-color:#ff6b8a}.abc:focus-visible{outline:2px solid var(--acc,#ffd23f);outline-offset:2px}
.abc.on{border-color:#ff4f6a;box-shadow:0 0 0 4px rgba(255,79,106,.25)}.abc.off .th{opacity:.55}
.abc .th{position:relative;aspect-ratio:16/9;background:var(--nd0,#05070b);overflow:hidden}
.abc .th video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.abc .tk{position:absolute;inset-inline-end:7px;top:7px;z-index:2;width:28px;height:28px;border-radius:50%;border:2px solid #fff;background:rgba(0,0,0,.5);display:grid;place-items:center;color:#fff;font-size:14px;font-weight:900;box-shadow:0 1px 6px rgba(0,0,0,.5)}
.abc .tk:hover{background:rgba(255,79,106,.6)}.abc.on .tk{background:#ff4f6a;border-color:#ff4f6a}.abc.on .tk:after{content:"\\2713"}
.abc .bdg{position:absolute;inset-inline-start:6px;top:6px;z-index:2;display:flex;flex-wrap:wrap;gap:4px;max-width:calc(100% - 46px)}
.abc .bdg i{font-style:normal;font-size:10px;font-weight:900;letter-spacing:.04em;border-radius:999px;padding:2px 8px;background:rgba(0,0,0,.74);color:#fff;white-space:nowrap}
.abc .bdg i.mine{background:#fff;color:#111}.abc .bdg i.con{background:#3a2a07;color:#ffd27a}.abc .bdg i.gone{background:var(--err,#ff6b6b);color:#2b0000}
.abc .bd{padding:8px 10px 10px}.abc .nm{display:block;font-size:13.5px;font-weight:800;line-height:1.3;overflow-wrap:anywhere}
.abc .src{display:block;font-size:11.5px;color:var(--mut,#8f99ad);margin-top:2px;overflow-wrap:anywhere}
.abc .ch{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}.abc .ch span{font-size:11px;color:var(--nl3,#cdd4e2);background:var(--panel,#10131b);border:1px solid var(--line,#252b3a);border-radius:7px;padding:1px 7px}
.abc .abadd{margin-top:7px;padding:3px 9px;font-size:12px;font-weight:700;border-radius:8px;background:transparent;color:var(--cyan,#3ad7ff);border:1px solid var(--line,#252b3a)}
.abc .abadd:hover{border-color:var(--cyan,#3ad7ff)}.abc .abin{display:inline-block;margin-top:7px;font-size:12px;color:var(--ok,#2ee59d);font-weight:700}
.abc.sk{cursor:default}.abc.sk .th{background:linear-gradient(90deg,var(--panel,#10131b),var(--nd2,#1b2030),var(--panel,#10131b));background-size:200% 100%;animation:abShine 1.4s linear infinite}
.abc.sk .bd b,.abc.sk .bd span{display:block;height:10px;border-radius:5px;background:var(--nd2,#1b2030);margin:4px 0}.abc.sk .bd span{width:60%}
@keyframes abShine{to{background-position:-200% 0}}
.abshk{animation:abShake .42s}@keyframes abShake{20%,60%{transform:translateX(-6px)}40%,80%{transform:translateX(6px)}}
.abmore{margin-top:10px}
.abs{margin:10px 0 6px;padding:14px;border:1px solid var(--line,#252b3a);border-radius:16px;background:var(--panel,#10131b)}
.abs .gh{margin-bottom:10px}.abs .gh b{font-size:15px}
.absg{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,350px),1fr));gap:12px}
.absc{display:flex;gap:12px;min-width:0;padding:10px;border:1px solid var(--line,#252b3a);border-radius:12px;background:var(--panel2,#161a25)}
.absc .pv{position:relative;flex:none;align-self:flex-start;width:136px;aspect-ratio:16/9;border-radius:8px;overflow:hidden;background:var(--nd0,#05070b)}
.absc .pv img,.absc .pv video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.absc .bd{min-width:0;flex:1;display:flex;flex-direction:column;gap:3px}.absc .nm{font-weight:800;font-size:14.5px;overflow-wrap:anywhere}
.absc .mt{font-size:12px;color:var(--mut,#8f99ad)}.absc .rl{font-size:12px;color:var(--nl3,#cdd4e2)}.absc .rl.err{color:#ffb3b3}.absc .gn{font-size:12px;color:#ffb3b3}
.absc .act{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.absc .act button{padding:5px 10px;font-size:12px;border-radius:9px}
.absc .act input{flex:1 1 100%;min-width:0;padding:6px 8px;font-size:13px}
.abst{align-self:flex-start;font-size:11px;font-weight:800;color:var(--ok,#2ee59d);border:1px solid rgba(46,229,157,.35);border-radius:999px;padding:1px 8px}
.absw{display:inline-flex;gap:3px;vertical-align:middle}.absw i{width:14px;height:14px;border-radius:4px;border:1px solid rgba(255,255,255,.25);display:block}
.absw i.keep{background:repeating-linear-gradient(135deg,var(--nd4,#2a3042) 0 3px,var(--nd2,#151925) 3px 6px)}
.abt{position:sticky;bottom:0;z-index:8;margin:22px -28px 0;padding:10px 28px;display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;
  background:rgba(var(--bg-rgb,7,8,12),.94);backdrop-filter:blur(8px);border-top:1px solid var(--line,#252b3a)}
.abt .cnt{font-weight:800;white-space:nowrap}.abt .mins{display:flex;gap:6px;flex-wrap:wrap;min-width:0}
.abt .mini{position:relative;width:64px;aspect-ratio:16/9;border-radius:7px;overflow:hidden;background:var(--nd0,#05070b);border:1px solid var(--line,#252b3a)}
.abt .mini img{width:100%;height:100%;object-fit:cover;display:block}
.abt .mini button{position:absolute;inset-inline-end:2px;top:2px;width:18px;height:18px;padding:0;border-radius:50%;font-size:11px;line-height:1;background:rgba(0,0,0,.75);color:#fff}
.abt .more{font-size:12.5px;color:var(--mut,#8f99ad)}.abt .why{flex:1 1 160px;min-width:0;font-size:12.5px;color:#ffb3b3}.abt .why:empty{flex:1 1 0}
.abt .go{margin-inline-start:auto;width:auto;margin-top:0;padding:11px 18px;font-size:15px}
.abt .go:after{content:" \\2192"}[dir=rtl] .abt .go:after{content:" \\2190"}
.abp{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:22px;align-items:start;margin-top:8px}
.abph{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px}
.abph h3{margin:0;font-size:22px}
.abl,.abr{min-width:0}.abr{background:var(--panel,#10131b);border:1px solid var(--line,#252b3a);border-radius:18px;padding:18px}
.ablt{display:flex;align-items:center;gap:10px;margin-bottom:8px}.ablt b{font-size:15px}
.abupd{font-size:11.5px;font-weight:800;color:var(--run,#5ab8ff);border:1px solid rgba(90,184,255,.4);border-radius:999px;padding:1px 9px}
.abpv{position:relative;aspect-ratio:16/9;background:#000;border-radius:12px;overflow:hidden;border:1px solid var(--line,#252b3a)}
.abpv hyperframes-player{display:block;width:100%;height:100%}.abpv hyperframes-player,.abd .dv hyperframes-player{direction:ltr}   /* the player's own time line reads left to right */
.abpv .msg{position:absolute;inset:0;display:grid;place-items:center;padding:18px;text-align:center;color:var(--nl3,#cdd4e2);font-size:14px;background:var(--nd0,#05070b)}
.abnav{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:10px}.abnav b{min-width:0;overflow-wrap:anywhere}
.abnav button,.abnav a{padding:7px 12px;font-size:13px;border-radius:10px}.abnav .ar{width:34px;padding:6px 0;font-size:18px;line-height:1}
.abnav a{display:inline-block;background:var(--panel2,#161a25);color:var(--tx,#f2f4f9);border:1px solid var(--line,#252b3a);text-decoration:none;font-weight:700}
.abnav .of{font-size:12.5px;color:var(--mut,#8f99ad);white-space:nowrap}[dir=rtl] .abnav .ar{direction:ltr;unicode-bidi:bidi-override;transform:scaleX(-1)}
.ablm{margin-top:8px;font-size:13px;color:#ffb3b3}
.abcps{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.abchip{position:relative;display:flex;flex-direction:column;gap:4px;width:150px;padding:6px;border:1px solid var(--line,#252b3a);border-radius:11px;background:var(--panel2,#161a25)}
.abchip.cur{border-color:var(--acc,#ffd23f)}.abchip.gone{border-color:var(--err,#ff6b6b)}
.abchip .pv{position:relative;padding:0;border-radius:7px;overflow:hidden;aspect-ratio:16/9;background:var(--nd0,#05070b)}.abchip .pv img{width:100%;height:100%;object-fit:cover;display:block}
.abchip .warn{position:absolute;inset-inline-start:4px;top:4px;width:18px;height:18px;border-radius:50%;background:#ffb020;color:#111;font-style:normal;font-weight:900;font-size:12px;display:grid;place-items:center}
.abchip .nmb{padding:2px 4px;background:transparent;color:var(--tx,#f2f4f9);font-size:12.5px;font-weight:700;text-align:start;border-radius:6px;overflow-wrap:anywhere}
.abchip .nmb:hover{background:var(--panel,#10131b)}.abchip input.rn{padding:4px 6px;font-size:12.5px}
.abchip .kp{display:flex;align-items:center;gap:5px;margin:0;font-size:11.5px;color:var(--mut,#8f99ad);cursor:pointer}.abchip .kp input{margin:0}
.abchip .x{position:absolute;inset-inline-end:2px;top:2px;width:22px;height:22px;padding:0;border-radius:50%;background:rgba(0,0,0,.72);color:#fff;font-size:13px;line-height:1}
.abck{margin-top:14px;padding:12px 14px;border:1px solid var(--line,#252b3a);border-radius:12px;background:var(--panel,#10131b);font-size:13px}
.abck b{display:block;margin-bottom:6px}.abck .cov{display:flex;flex-wrap:wrap;gap:6px 12px}.abck .cov .y{color:var(--ok,#2ee59d)}.abck .cov .n{color:var(--mut,#8f99ad)}
.abck .tip{margin-top:8px;color:#ffd27a}
.abr label{margin-top:12px}.abr label:first-child{margin-top:0}.abr input[type=text]{padding:10px 12px}
.abr h4{margin:18px 0 8px;font-size:15px}
.abpre{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.abr .abpc{display:flex;flex-direction:column;gap:6px;margin:0;padding:9px 10px;border:2px solid var(--line,#252b3a);border-radius:12px;background:var(--panel2,#161a25);cursor:pointer;color:var(--tx,#f2f4f9);font-size:13px;font-weight:700}
.abpc:hover{border-color:#ff6b8a}.abpc.on{border-color:#ff4f6a;box-shadow:0 0 0 3px rgba(255,79,106,.22)}
.abpc input{position:absolute;opacity:0;pointer-events:none}.abpc:focus-within{outline:2px solid var(--acc,#ffd23f);outline-offset:2px}
.abcus{display:grid;gap:10px;margin-top:12px;padding:12px;border:1px solid var(--line,#252b3a);border-radius:12px;background:var(--panel2,#161a25)}
.abcr{display:flex;flex-wrap:wrap;align-items:center;gap:8px}.abcr label{flex:1 1 100%;margin:0;color:var(--tx,#f2f4f9);font-weight:700;font-size:13px}
.abcr input[type=color]{width:46px;height:34px;padding:2px;border-radius:9px;border:1px solid var(--line,#252b3a);background:var(--panel,#10131b);cursor:pointer}
.abcr input.hex{width:110px;padding:7px 9px;font:13px Consolas,monospace}.abcr .kpb{padding:6px 11px;font-size:12.5px;border-radius:9px}
.abcr .kpb[aria-pressed=true]{background:var(--tx,#f2f4f9);color:#111;border-color:var(--tx,#f2f4f9)}
.abcr.keep input[type=color],.abcr.keep input.hex{opacity:.45}
.abnote{margin-top:10px;font-size:12.5px}.abgd{margin-top:8px;font-size:13px;color:#ffb3b3}.abgd.soft{color:#ffd27a}
.abopt{margin-top:14px}.abopt b{display:block;font-size:14px;margin-bottom:6px}
.abopt label{display:flex;align-items:center;gap:8px;margin:4px 0;color:var(--tx,#f2f4f9);font-size:13.5px;cursor:pointer}.abopt input{margin:0;accent-color:#ff4f6a}
.abrh{margin-top:14px;border:1px solid var(--line,#252b3a);border-radius:12px;padding:10px 12px;background:var(--panel2,#161a25)}
.abrh summary{cursor:pointer;font-weight:700}.abrh .row2{margin-top:6px}
.abr .go{margin-top:18px}.abwhy{margin-top:8px;font-size:13px;color:#ffb3b3;min-height:1em}
.abdone{display:flex;flex-direction:column;gap:10px}.abdone>b{font-size:17px;color:var(--ok,#2ee59d)}.abdone .act{display:flex;flex-wrap:wrap;gap:8px}
.abdone .rl{font-size:13px;color:var(--nl3,#cdd4e2)}
.abd .box{width:min(980px,100%);max-height:92vh;overflow:auto;background:var(--panel,#10131b);border:1px solid var(--line,#252b3a);border-radius:18px;padding:16px}
.abd .dv{position:relative;aspect-ratio:16/9;width:min(100%,calc(54vh*16/9));margin-inline:auto;background:#000;border-radius:12px;overflow:hidden}
.abd .dv video,.abd .dv hyperframes-player{display:block;width:100%;height:100%;object-fit:contain}
.abd .dv .msg{position:absolute;inset:0;display:grid;place-items:center;padding:16px;text-align:center;color:var(--nl3,#cdd4e2)}
.abd .dl{position:absolute;inset-inline-start:10px;top:10px;font-size:11px;font-weight:800;background:rgba(0,0,0,.7);color:#fff;border-radius:999px;padding:3px 9px}
.abd h3{margin:14px 0 4px;font-size:22px}.abd p{margin:0 0 8px;color:var(--nl3,#c4cbda)}
.abd .meta{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;font-size:13px;color:var(--mut,#8f99ad)}
.abd .meta span.ck{color:var(--nl3,#cdd4e2);background:var(--panel2,#161a25);border:1px solid var(--line,#252b3a);border-radius:7px;padding:1px 8px}
.abd .mine{font-size:10px;font-weight:900;letter-spacing:.06em;background:#fff;color:#111;border-radius:999px;padding:2px 8px}
.abd .sec{margin-top:12px}.abd .sec>b{display:block;font-size:13px;margin-bottom:5px}
.abd .sec code{font-size:12px;background:var(--nd0,#05070b);border:1px solid var(--line,#252b3a);border-radius:6px;padding:1px 6px;margin:2px 4px 2px 0;display:inline-block}
.abd .sec code.req{border-color:var(--acc,#ffd23f);color:var(--acc,#ffd23f)}
.abd .exs{display:flex;flex-wrap:wrap;gap:6px}.abd .exs button{padding:5px 10px;font-size:12.5px;border-radius:9px}.abd .exs button.on{border-color:var(--acc,#ffd23f)}
.abd .act{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
@media(max-width:900px){.abp{grid-template-columns:minmax(0,1fr)}}
@media(max-width:640px){.abgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.abchips{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px;scrollbar-width:thin}.abchips .chip{flex:none}.abt{margin-inline:-16px;padding:9px 16px}.abt .mins,.abt .more{display:none}
  .abt .go{padding:10px 14px;font-size:14px}.absc{flex-direction:column}.absc .pv{width:100%}.abgl{flex:1 1 100%}.abchip{width:calc(50% - 4px)}}
`;
function frame(){
  if(BOOTED)return true;
  const root=document.getElementById("abApp");if(!root)return false;BOOTED=true;
  const st=document.createElement("style");st.id="abCss";st.textContent=CSS;document.head.appendChild(st);
  root.innerHTML=`<div class="abwrap">
  <div id="abPick">
    <div class="abbar"><div class="tabs" role="tablist">
      <button type="button" role="tab" id="abTabCat" data-tab="catalog">${th("idx.anim.tab_catalog")}<span class="abn"></span></button>
      <button type="button" role="tab" id="abTabMine" data-tab="mine">${th("idx.anim.tab_mine")}<span class="abn"></span></button></div>
      <input type="search" id="abQ" placeholder="${E(t("idx.anim.search_ph"))}" aria-label="${E(t("idx.anim.search_ph"))}" autocomplete="off">
      <button type="button" class="abtagb" id="abTagsBtn" aria-expanded="false" aria-controls="abTags"><span>${th("idx.anim.tags")}</span><b class="abtagon"></b><span class="abcar" aria-hidden="true">&#9662;</span></button>
      <span class="abgl"><label for="abGroup">${th("idx.anim.group_label")}</label><select id="abGroup"></select></span><span class="abchips abscopes" id="abScope"></span></div>
    <div class="abtags" id="abTags" hidden><div class="abchips" id="abKinds"></div><div class="abchips" id="abLays"></div></div>
    <div class="abstat" id="abStat" aria-live="polite"></div>
    <div id="abBuilt"></div>
    <div id="abGroups"><div class="abgrid">${'<div class="abc sk"><div class="th"></div><div class="bd"><b></b><span></span></div></div>'.repeat(8)}</div><div class="abempty">${th("idx.anim.loading")}</div></div>
  </div>
  <div id="abPanel" hidden></div>
  <div class="abt" id="abTray" hidden><span class="cnt" id="abCnt" aria-live="polite"></span><span class="mins" id="abMins"></span>
    <button type="button" class="ghost" id="abClear">${th("idx.anim.tray_clear")}</button><span class="why" id="abTWhy" aria-live="polite"></span>
    <button type="button" class="go" id="abNext">${th("idx.anim.tray_next")}</button></div>
</div>`;
  const m=document.createElement("div");m.classList.add("modal","abd");m.id="abModal";m.setAttribute("role","dialog");m.setAttribute("aria-modal","true");m.setAttribute("aria-labelledby","abMT");
  m.innerHTML=`<div class="box" id="abMBox"></div>`;document.body.appendChild(m);
  m.addEventListener("click",e=>{if(e.target===m)closeDetail();else onModalClick(e);});
  root.addEventListener("click",onClick);
  root.addEventListener("keydown",onKey);
  root.addEventListener("change",onChange);
  root.addEventListener("input",onInput);
  q1("#abQ").value=F.q||"";
  document.addEventListener("keydown",e=>{if(e.key==="Escape"&&MODAL!==null)closeDetail();},true);
  document.addEventListener("timeupdate",winGuard,true);        // media events do not bubble: caught on the way down
  document.addEventListener("pause",winEnd,true);
  document.addEventListener("visibilitychange",()=>{if(document.hidden){pausePlayers();return;}
    if(visible()&&D&&Date.now()-LAST>30000)fetchAll();});
  const pa=document.getElementById("pAnim");
  if(pa&&G.MutationObserver)new MutationObserver(()=>{if(pa.hidden){pausePlayers();closeDetail();}}).observe(pa,{attributes:true,attributeFilter:["hidden"]});
  return true;}

/* ------------------------------------------------------------------ previews: windows, posters, unloading */
function winOf(w){if(!w||!w.url)return null;const a=fx2(w.a),b=fx2(w.b);return b>a?{src:`${w.url}#t=${a},${b}`,a,b}:{src:w.url};}
function previewOf(a){                                           // hover order on a card: clip > the render's window > the reel window
  if(a.clip)return {src:a.clip};
  return winOf(a.vwin)||winOf(a.win);}
function winGuard(e){const v=e.target;if(!v||v.tagName!=="VIDEO"||!v.dataset.wb)return;
  const a=+v.dataset.wa,b=+v.dataset.wb;if(!(b>a))return;
  if(v.currentTime>=b-0.3||v.currentTime<a-0.5)v.currentTime=a;}
function winEnd(e){const v=e.target;if(!v||v.tagName!=="VIDEO"||!v.dataset.wb||document.hidden)return;  // "#t=a,b" pauses at b
  const a=+v.dataset.wa,b=+v.dataset.wb;if(!(b>a)||v.currentTime<b-0.35)return;
  let on=v.closest("#abModal")!==null;
  try{on=on||(typeof PLAYV!=="undefined"&&PLAYV)||(typeof HV!=="undefined"&&HV===v);}catch(err){}
  if(on){v.currentTime=a;v.play().catch(()=>{});}}
let IO=null;const PQ=[];let PN=0;
function io(){
  if(IO||!G.IntersectionObserver)return IO;
  IO=new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;
    if(e.isIntersecting){if(v.dataset.poster)PQ.push(v),pumpPosters();return;}
    if(v.getAttribute("src")){v.pause();v.removeAttribute("src");try{v.load();}catch(err){}}}),{rootMargin:"200px"});
  return IO;}
function pumpPosters(){
  while(PN<3&&PQ.length){const v=PQ.shift(),u=v.dataset.poster;if(!u||!v.isConnected)continue;delete v.dataset.poster;PN++;
    const im=new Image();const done=ok=>{PN--;if(ok)v.poster=u;pumpPosters();};
    im.onload=()=>done(true);im.onerror=()=>done(false);im.src=u;}}
function watch(root){
  const o=io();qa("video",root).forEach(v=>{if(o)o.observe(v);else if(v.dataset.poster){v.poster=v.dataset.poster;delete v.dataset.poster;}});
  if(typeof lazyVids==="function")lazyVids(root);}

/* ------------------------------------------------------------------ rendering: bar, status, built styles, groups, tray */
function render(){if(!D)return;renderBar();renderStatus();renderBuilt();if(VIEW==="pick")renderGroups();renderTray();if(VIEW==="build")picksChanged();}
function renderBar(){
  const tab=curTab(),list=[...AM.values()].filter(a=>inTab(a,tab)&&inScope(a));
  const nm=SCOPE?[...AM.values()].filter(a=>inTab(a,"mine")&&inScope(a)).length:mineCount(),nc=[...AM.values()].filter(a=>isPublic(a)&&inScope(a)).length;
  [["#abTabMine","mine",nm],["#abTabCat","catalog",nc]].forEach(([s,k,n])=>{const b=q1(s);if(!b)return;b.classList.toggle("on",tab===k);
    b.setAttribute("aria-selected",tab===k?"true":"false");b.querySelector(".abn").textContent=I18N.num(n);});
  const ks=KINDS.filter(k=>list.some(a=>kindOf(a)===k));
  if(F.kind&&!ks.includes(F.kind))F.kind="";
  const kh=`<button type="button" class="chip${F.kind?"":" on"}" data-kind="" aria-pressed="${F.kind?"false":"true"}">${th("idx.anim.kind.all")}</button>`+
    ks.map(k=>`<button type="button" class="chip${F.kind===k?" on":""}" data-kind="${k}" aria-pressed="${F.kind===k}">${E(kindName(k))}</button>`).join("");
  const lh=["any","over","full"].map(l=>{const on=(F.layout||"any")===l;
    return `<button type="button" class="chip${on?" on":""}" data-lay="${l}" aria-pressed="${on}">${E(layName(l))}</button>`;}).join("");
  const sc=SCOPE==="gta"?`<button type="button" class="chip on abscope" data-scope="" title="${E(t("idx.anim.scope_clear"))}" aria-label="${E(t("idx.anim.scope_gta"))} - ${E(t("idx.anim.scope_clear"))}">${th("idx.anim.scope_gta")} <span aria-hidden="true">&#10005;</span></button>`:"";
  setHtml(q1("#abKinds"),kh);setHtml(q1("#abLays"),lh);setHtml(q1("#abScope"),sc);
  const tagOn=[F.kind?kindName(F.kind):"",F.layout?layName(F.layout):""].filter(Boolean),tb=q1("#abTagsBtn"),bx=q1("#abTags");
  if(tb){tb.classList.toggle("on",tagOn.length>0);tb.setAttribute("aria-expanded",TOPEN?"true":"false");   // (folded: the chosen
    const o=tb.querySelector(".abtagon");if(o)o.textContent=tagOn.length?"· "+tagOn.join(" · "):"";}      //  tags show on the button)
  if(bx)bx.hidden=!TOPEN;
  const gs=tab==="mine"?["video","style","kind"]:["style","kind"],cur=gOf(tab);
  setHtml(q1("#abGroup"),gs.map(g=>`<option value="${g}"${g===cur?" selected":""}>${th(`idx.anim.group.${g}`)}</option>`).join(""));
  q1("#abGroup").value=cur;}
const gOf=tab=>tab==="mine"?(["video","style","kind"].includes(F.gm)?F.gm:"video"):(["style","kind"].includes(F.gc)?F.gc:"style");
function setHtml(el,h){if(el&&el._h!==h){el._h=h;el.innerHTML=h;}}
function renderStatus(){
  const el=q1("#abStat");if(!el)return;let h="";
  if(building()){const p=D.progress||{},tot=Math.max(0,+p.total||0),dn=Math.min(Math.max(0,+p.done||0),tot);
    const txt=!tot?th("idx.anim.loading"):p.phase==="clips"?th("idx.anim.previews_making",{done:dn,total:tot}):th("idx.anim.indexing",{done:dn,total:tot});
    h=`<div class="abidx"><span>${txt}</span><div class="pbar"><i style="width:${tot?Math.max(4,Math.round(100*dn/tot)):6}%"></i></div></div>`;}
  setHtml(el,h);}
function swatches(c,pal){                                         // 4 colours; "keep theirs" = the source's own (pal) or a striped tile
  return `<span class="absw" aria-hidden="true">${ROLES.map(r=>{const v=up(c&&c[r])||up(pal&&pal[r]);return v?`<i style="background:${v}"></i>`:`<i class="keep"></i>`;}).join("")}</span>`;}
function reelMin(b){return Math.max(1,Math.round((30+Math.min(+b.n||1,12)*15)/60));}   // DESIGN 5.7: 12 slots of ~4 s + the start
function reelLine(b){
  const st=["waiting","rendering","done","error"].includes(b.reel)?b.reel:"";
  return st?`<span class="rl${st==="error"?" err":""}">${th(`idx.anim.reel.${st}`,{min:+b.minutes||reelMin(b)})}</span>`:"";}
function renderBuilt(){
  const el=q1("#abBuilt");if(!el)return;const bs=(D.built||[]).filter(b=>b&&b.id);
  let h="";
  if(bs.length&&curTab()==="mine")h=`<div class="abs"><div class="gh"><b>${th("idx.anim.built_title")}</b></div><div class="absg">${bs.map(builtCard).join("")}</div></div>`;
  if(el._h!==h){const back=keepFocus(el);el._h=h;el.innerHTML=h;watch(el);back();}
  if(SAVED){const b=bs.find(x=>x.id===SAVED.id),rl=q1("#abDoneReel");if(b&&rl)setHtml(rl,reelLine(b));}}
function builtCard(b){
  const id=E(b.id),pv=b.reel==="done"&&b.preview_url?`<video data-src="${E(b.preview_url)}" poster="${E(b.poster_url||NEUTRAL)}" muted loop playsinline preload="none"></video>`
    :`<img src="${E(b.poster_url||NEUTRAL)}" alt="" loading="lazy">`;
  const act=RENAMING===b.id?`<input type="text" maxlength="40" id="abRen" value="${E(b.name)}" aria-label="${E(t("idx.anim.rename"))}"><button type="button" class="primary" data-rsave="${id}">${th("common.save")}</button><button type="button" class="ghost" data-rcancel="1">${th("common.cancel")}</button>`
    :`<button type="button" class="primary" data-use="${id}">${th("idx.modal.use_this_style")}</button><button type="button" class="ghost" data-edit="${id}">${th("idx.anim.edit")}</button><button type="button" class="ghost" data-ren="${id}">${th("idx.anim.rename")}</button><button type="button" class="ghost" data-del="${id}">${th("common.delete")}</button>${b.reel==="error"?`<button type="button" class="ghost" data-reel="${id}">${th("idx.anim.reel_again")}</button>`:""}`;
  return `<div class="absc" data-b="${id}"><div class="pv">${pv}</div><div class="bd"><span class="nm">${E(b.name)}</span>
    <span class="mt">${th("idx.anim.count",{n:+b.n||0})} ${swatches(b.colors)}</span><span class="abst">${th("idx.anim.status_ready")}</span>${reelLine(b)}
    ${+b.gone>0?`<span class="gn">${th("idx.anim.gone",{n:+b.gone})}</span>`:""}<div class="act">${act}</div></div></div>`;}
function keepFocus(el){const a=document.activeElement;if(!a||!el.contains(a)||!a.id)return ()=>{};const id=a.id,v=a.value,s=a.selectionStart;
  return ()=>{const n=document.getElementById(id);if(n){if(v!=null&&"value" in n)n.value=v;n.focus();try{n.setSelectionRange(s,s);}catch(e){}}};}

/* the groups of one collection (filters applied); each = {id, title..., cards, keys} */
function hay(a){return a._h||(a._h=[a.name,a.desc,a.style_name,(a.tags||[]).join(" "),a.fn,a.key,kindName(kindOf(a)),layName(a.layout)].join(" ").toLowerCase());}
function passes(a,f){
  if(f.kind&&kindOf(a)!==f.kind)return false;
  if(f.layout&&f.layout!=="any"&&a.layout!==f.layout)return false;
  const q=String(f.q||"").trim().toLowerCase();
  if(q){const h=hay(a);for(const w of q.split(/\s+/))if(!h.includes(w))return false;}
  return true;}
const byName=(x,y)=>String(x.name||"").localeCompare(String(y.name||""));
const most=(x,y)=>(+y.uses||0)-(+x.uses||0)||byName(x,y);
const usedIn=(a,slug)=>{const v=(a.videos||[]).find(x=>x&&x.slug===slug);return v?+v.n||0:0;};
function rankOf(sid){const s=SM.get(sid);if(s&&+s.rank>0)return +s.rank;
  try{const x=(typeof ST!=="undefined"&&ST&&ST.styles||[]).find(z=>z.id===sid);return x&&+x.rank>0?+x.rank:0;}catch(e){return 0;}}
function groups(tab){
  const all=[...AM.values()].filter(a=>inTab(a,tab)&&inScope(a)),list=all.filter(a=>passes(a,F)),out=[],by=gOf(tab);
  const push=(id,head,cards)=>{if(cards.length)out.push(Object.assign({id,cards,keys:cards.map(a=>a.key)},head));};
  if(by==="video"){
    const vids=[...VM.values()].sort((x,y)=>(+y.date||0)-(+x.date||0)),seen=new Set(vids.map(v=>v.slug));
    const vc=slug=>list.filter(a=>usedIn(a,slug)>0).sort((x,y)=>usedIn(y,slug)-usedIn(x,slug)||byName(x,y));
    for(const v of vids.filter(v=>v.status!=="making"))push("v:"+v.slug,{title:v.title||v.slug,date:v.date},vc(v.slug));
    for(const v of vids.filter(v=>v.status==="making"))push("m:"+v.slug,{making:true,title:v.title||v.slug},vc(v.slug));
    const lost=new Set();for(const a of list)for(const x of a.videos||[])if(x&&x.slug&&!seen.has(x.slug))lost.add(x.slug);
    for(const slug of lost)push("v:"+slug,{title:slug},vc(slug));
    const st=new Map();for(const a of list)if(fromOf(a).includes("style")){if(!st.has(a.style))st.set(a.style,[]);st.get(a.style).push(a);}
    for(const [sid,cs] of [...st].sort((x,y)=>String(x[1][0].style_name).localeCompare(String(y[1][0].style_name))))
      push("s:"+sid,{style:cs[0].style_name||sid,mine:true},cs.sort(most));
    push("added",{added:true},list.filter(a=>fromOf(a).includes("added")||ADDED.has(a.key)).sort(most));
  }else if(by==="style"){
    const st=new Map();for(const a of list){if(!st.has(a.style))st.set(a.style,[]);st.get(a.style).push(a);}
    const gta=sid=>/^gta_/.test(sid)?"GTA 6":null;
    const key=([sid,cs])=>{const r=rankOf(sid);return [r?0:1,r,(gta(sid)||cs[0].style_name||sid).toLowerCase(),String(cs[0].style_name||sid).toLowerCase()];};
    const cmp=(x,y)=>{const a=key(x),b=key(y);for(let i=0;i<a.length;i++){if(a[i]<b[i])return -1;if(a[i]>b[i])return 1;}return 0;};
    for(const [sid,cs] of [...st].sort(cmp))push("s:"+sid,{style:cs[0].style_name||sid,mine:cs[0].src==="mystyle",plain:true},
      tab==="mine"?cs.sort(most):cs.sort((x,y)=>x._i-y._i));
  }else{
    for(const k of KINDS)push("k:"+k,{kind:k},list.filter(a=>kindOf(a)===k).sort(tab==="mine"?most:(x,y)=>x._i-y._i));
  }
  if(tab==="mine"){const hd=[...AM.values()].filter(a=>(fromOf(a).length||ADDED.has(a.key))&&HID.has(a.key)&&inScope(a)&&passes(a,F)).sort(byName);
    push("hidden",{hidden:true},hd);}
  return out;}
function headHtml(g){
  let b,sub=[];
  if(g.making){b=th("idx.anim.grp_making");}
  else if(g.style&&g.plain)b=E(g.style);
  else if(g.style)b=th("idx.anim.grp_style",{name:g.style});
  else if(g.added)b=th("idx.anim.grp_added");
  else if(g.hidden)b=th("idx.anim.grp_hidden");
  else if(g.kind)b=E(kindName(g.kind));
  else b=E(g.title);
  if(g.date)sub.push(E(I18N.date(g.date)));
  sub.push(th("idx.anim.count",{n:g.cards.length}));
  return `<div class="gh"><b>${b}</b>${g.making?`<span class="vt">${E(g.title)}</span>`:""}${g.mine?`<span class="mine">${th("idx.common.your_style_badge")}</span>`:""}<span class="sub">${sub.join(" · ")}</span>${g.hidden?"":`<button type="button" class="ghost tka" data-tka="${E(g.id)}"></button>`}</div>`;}
function cardHtml(a,tab){
  const pv=previewOf(a),bd=[];
  if(a.src==="mystyle")bd.push(`<i class="mine">${th("idx.common.your_style_badge")}</i>`);
  if(a.pics)bd.push(`<i class="con" title="${E(t("idx.anim.badge_console_title"))}">${th("idx.anim.badge_console")}</i>`);
  if(a.ok===false)bd.push(`<i class="gone">${th("idx.anim.badge_gone")}</i>`);
  if(a.older_look===true||((a.examples||[])[0]||{}).older_look===true)bd.push(`<i>${th("idx.anim.badge_older")}</i>`);
  const ph=a.poster_ph||NEUTRAL,po=a.poster&&a.poster!==ph?` data-poster="${E(a.poster)}"`:"";
  const vid=`<video${pv?` data-src="${E(pv.src)}"`:""}${pv&&pv.b?` data-wa="${pv.a}" data-wb="${pv.b}"`:""} poster="${E(ph)}"${po} muted loop playsinline preload="none"></video>`;
  const ch=[];if(+a.uses>0)ch.push(`<span>${th("idx.anim.uses",{n:+a.uses})}</span>`);
  if((a.videos||[]).length)ch.push(`<span>${th("idx.anim.videos",{n:a.videos.length})}</span>`);
  const add=tab!=="catalog"?"":isMine(a)?`<span class="abin">${th("idx.anim.in_mine")}</span>`:`<button type="button" class="abadd" data-add="${E(a.key)}">${th("idx.anim.add_mine")}</button>`;
  return `<div class="abc${a.ok===false?" off":""}" data-k="${E(a.key)}" tabindex="0" role="group" aria-label="${E(a.name)}"><div class="th">${vid}<span class="bdg">${bd.join("")}</span><span class="tk" role="checkbox" aria-checked="false" aria-label="${E(t("idx.anim.tick_aria",{name:a.name}))}"></span></div><div class="bd"><span class="nm">${E(a.name)}</span><span class="src">${E(a.style_name||a.style)}</span>${ch.length?`<span class="ch">${ch.join("")}</span>`:""}${add}</div></div>`;}
function groupHtml(g,tab){
  const open=OPEN.has(g.id),show=g.hidden?(open?g.cards:[]):open?g.cards:g.cards.slice(0,FOLD);
  const more=show.length<g.cards.length?`<button type="button" class="smore abmore" data-more="${E(g.id)}">${th("idx.anim.show_all",{n:g.cards.length})}</button>`:"";
  return headHtml(g)+(show.length?`<div class="abgrid">${show.map(a=>cardHtml(a,tab)).join("")}</div>`:"")+more;}
function renderGroups(){
  const box=q1("#abGroups");if(!box||!D)return;
  const tab=curTab(),gs=groups(tab);GK=new Map(gs.map(g=>[g.id,g.keys]));
  if(!gs.length){let h;
    if(tab==="mine"&&!mineCount())h=building()?`<div class="abempty">${th("idx.anim.indexing",{done:+(D.progress||{}).done||0,total:+(D.progress||{}).total||0})}</div>`
      :`<div class="abempty">${th("idx.anim.empty_mine")}<div><button type="button" class="primary" data-act="catalog">${th("idx.anim.empty_mine_btn")}</button></div></div>`;
    else h=`<div class="abempty">${th("idx.anim.empty_filter")}<div><button type="button" class="ghost" data-act="clear">${th("idx.anim.clear_filters")}</button></div></div>`;
    if(box._h!==h){box._h=h;box.innerHTML=h;}return;}
  box._h=null;
  const old=new Map([...box.children].filter(el=>el.classList.contains("abg")).map(el=>[el.dataset.g,el]));
  const els=gs.map(g=>{const h=groupHtml(g,tab),el=old.get(g.id);if(el&&el._h===h)return el;
    const n=document.createElement("div");n.className="abg";n.dataset.g=g.id;n._h=h;n.innerHTML=h;n._new=true;return n;});
  const cur=[...box.children];
  if(cur.length!==els.length||cur.some((el,i)=>el!==els[i]))box.replaceChildren(...els);
  els.forEach(el=>{if(el._new){delete el._new;watch(el);}});
  markTicks(box);}
function markTicks(root){
  qa(".abc[data-k]",root).forEach(c=>{const on=TK.has(c.dataset.k);c.classList.toggle("on",on);const tk=c.querySelector(".tk");if(tk)tk.setAttribute("aria-checked",on?"true":"false");});
  qa("[data-tka]",root).forEach(b=>{const ks=tickable(b.dataset.tka),all=ks.length>0&&ks.every(k=>TK.has(k));
    b.textContent=all?t("idx.anim.untick_all"):t("idx.anim.tick_all");});}
function renderTray(){
  const tr=q1("#abTray");if(!tr)return;tr.hidden=!TK.size;if(!TK.size)return;
  q1("#abCnt").textContent=tn("idx.anim.tray",TK.size);
  const ks=[...TK.keys()];
  setHtml(q1("#abMins"),ks.slice(0,MINIS).map(k=>{const a=AM.get(k)||{},nm=(TK.get(k)||{}).label||a.name||k;
    return `<span class="mini" title="${E(nm)}"><img src="${E(a.poster||a.poster_ph||NEUTRAL)}" alt="" loading="lazy"><button type="button" data-untick="${E(k)}" aria-label="${E(t("idx.anim.remove_one"))}">&times;</button></span>`;}).join("")
    +(ks.length>MINIS?`<span class="more">+${I18N.num(ks.length-MINIS)}</span>`:""));
  q1("#abNext").hidden=VIEW==="build";}
function trayWhy(msg){const w=q1("#abTWhy");if(!w)return;w.textContent=msg;clearTimeout(MSG_T);MSG_T=setTimeout(()=>{w.textContent="";},5000);}
function shake(el){if(!el)return;el.classList.remove("abshk");void el.offsetWidth;el.classList.add("abshk");}

/* ------------------------------------------------------------------ ticks */
function tickBlock(a,ticked,max){                                // why a NEW tick is refused: "" | bad_key | source_gone | too_many | twice
  if(!a)return "bad_key";
  if(a.ok===false)return "source_gone";
  if(ticked.length>=max)return "too_many";
  if(a.keep_name&&ticked.some(b=>b&&b.keep_name&&b.fn===a.fn&&b.key!==a.key))return "twice";   // item_card / teaser_strip: one per function
  return "";}
const tickedAs=()=>[...TK.keys()].map(k=>AM.get(k)||{key:k});
function canTick(a){return tickBlock(a,tickedAs(),D.limits.max);}
function tickWhy(code,a){return code==="twice"?t("idx.anim.ticked_twice",{name:a.name}):whyText(code,a?[a.key]:[]);}
function toggle(key,el){
  if(TK.has(key))TK.delete(key);
  else{const a=AM.get(key),why=canTick(a);if(why){shake(el);trayWhy(tickWhy(why,a));return;}TK.set(key,{label:"",keep:false});}
  ticksChanged();}
const tickable=gid=>(GK.get(gid)||[]).filter(k=>{const a=AM.get(k);return a&&a.ok!==false;});   // a gone one never counts for "all"
function tickAll(gid,btn){
  const ks=tickable(gid);
  if(ks.length&&ks.every(k=>TK.has(k))){ks.forEach(k=>TK.delete(k));ticksChanged();return;}
  let stop="";for(const k of ks){if(TK.has(k))continue;const why=canTick(AM.get(k));if(why==="too_many"){stop=why;break;}if(!why)TK.set(k,{label:"",keep:false});}
  ticksChanged();if(stop){shake(btn);trayWhy(whyText("too_many"));}}
function ticksChanged(){persist();markTicks(document);renderTray();if(VIEW==="build")picksChanged();scheduleDraft();}
const labels=()=>{const o={};for(const [k,v] of TK)if(v.label)o[k]=v.label;return o;};
const keepKeys=()=>[...TK].filter(([,v])=>v.keep).map(([k])=>k);
function nameOf(x){if(x&&typeof x==="object")return String(x.label||x.name||x.title||x.key||"");x=String(x==null?"":x);
  const v=TK.get(x),a=AM.get(x);return v&&v.label||a&&a.name||(VM.get(x)||{}).title||x;}
function whyText(code,why){
  const names=I18N.list((Array.isArray(why)?why:why?[why]:[]).map(nameOf).filter(Boolean));
  if(code==="bad_light")return t("idx.anim.color_bad_light");
  if(code==="bad_dark")return t("idx.anim.color_bad_dark");
  const c=/^[a-z_]{2,30}$/.test(String(code||""))?code:"error";
  return I18N.has(`idx.anim.why.${c}`)?t(`idx.anim.why.${c}`,{max:D&&D.limits?D.limits.max:24,names}):t("idx.anim.why.error");}
function scheduleDraft(){clearTimeout(DRAFT_T);DRAFT_T=setTimeout(()=>{if(D)call("POST",API+"/draft",draftBody());},1000);}
function draftBody(){const c=colorsBody();
  return {keys:[...TK.keys()],labels:labels(),keep:keepKeys(),colors:c.bad?Object.assign({},c.colors,...ROLES.map(r=>({[r]:up(c.colors[r])}))):c.colors,
    fonts:P.fonts,look:P.look,pace:P.pace,density:P.density,name:P.name,niche:P.niche,update:P.update};}

/* ------------------------------------------------------------------ colours (DESIGN 5.4) */
function presets(){
  const srv=Array.isArray(D&&D.presets)?D.presets:[],out=[];
  for(const id of NAMED){const p=srv.find(x=>x&&x.id===id)||BASE.find(x=>x.id===id);if(p)out.push(Object.assign({},p,{label:t(`idx.anim.preset.${id}`)}));}
  const want=[];for(const k of TK.keys()){const a=AM.get(k);if(a&&!want.includes(a.style))want.push(a.style);}
  for(const s of SM.values())if((s.user||s.src==="mystyle")&&!want.includes(s.id))want.push(s.id);
  if(/^like:/.test(P.preset)&&!want.includes(P.preset.slice(5)))want.unshift(P.preset.slice(5));
  for(const sid of want){if(out.filter(p=>/^like:/.test(p.id)).length>=LIKE_MAX&&P.preset!=="like:"+sid)continue;
    const sp=srv.find(x=>x&&x.id==="like:"+sid),s=SM.get(sid),pal=sp||(s&&s.palette);if(!pal||!up(pal.accent))continue;
    const nm=(s&&s.name)||(sp&&sp.style&&(SM.get(sp.style)||{}).name)||(sp&&sp.style)||sid;
    out.push({id:"like:"+sid,label:t("idx.anim.preset.like",{style:nm}),accent:up(pal.accent),accent2:up(pal.accent2),light:up(pal.light),dark:up(pal.dark)});}
  out.push({id:"custom",label:t("idx.anim.preset.custom")});
  return out;}
const presetOf=id=>presets().find(p=>p.id===id);
function colorGuard(c){                                          // the custom colours -> "" | bad_color | bad_light | bad_dark
  if(!c||!c.accent||!HEX.test(c.accent))return "bad_color";
  for(const r of ROLES)if(c[r]!=null&&c[r]!==""&&!HEX.test(String(c[r])))return "bad_color";
  if(c.light&&lum(c.light)<0.6)return "bad_light";
  if(c.dark&&lum(c.dark)>0.35)return "bad_dark";
  return "";}
const softColor=c=>{const l=lum(c);return l!=null&&(l<0.2||l>0.9);};
function colorsBody(){
  if(P.preset==="custom"){const c=P.custom;
    return {colors:{preset:"custom",accent:c.accent||null,accent2:c.accent2||null,light:c.light||null,dark:c.dark||null},bad:colorGuard(c)};}
  const p=presetOf(P.preset)||presetOf("original")||{id:"original"};
  return {colors:{preset:p.id,accent:up(p.accent),accent2:up(p.accent2),light:up(p.light),dark:up(p.dark)},bad:""};}
function dominant(){                                             // the source style with most picks (ties: the slower shots)
  const n=new Map();for(const k of TK.keys()){const a=AM.get(k);if(a)n.set(a.style,(n.get(a.style)||0)+1);}
  const slow=sid=>{const m=String((SM.get(sid)||{}).shot_len||"").match(/(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)/);return m?+m[1]+(+m[2]):0;};
  let best=null,bn=-1,bs=-1;for(const [sid,c] of n){const s=slow(sid);if(c>bn||(c===bn&&s>bs)){best=sid;bn=c;bs=s;}}
  return best;}
function lookStyles(){const out=[];for(const k of TK.keys()){const a=AM.get(k),s=a&&SM.get(a.style);if(s&&s.look&&!out.includes(s.id))out.push(s.id);}return out;}
function planCheck(as){                                          // the kinds the picks cover + ONE tip for the most useful gap
  const has=k=>as.some(a=>kindOf(a)===k);
  let tip="";
  if(as.length){if(!has("labels"))tip="labels";else if(!has("numbers"))tip="numbers";else if(!as.some(a=>a.layout==="full"))tip="full";
    else if(!as.some(a=>a.layout==="over"))tip="over";else if(as.filter(a=>a.pics).length*2>=as.length)tip="console";}
  return {cover:CHECK.map(k=>[k,has(k)]),tip};}
function twiceKeys(as){const by=new Map();for(const a of as)if(a&&a.keep_name){if(!by.has(a.fn))by.set(a.fn,[]);by.get(a.fn).push(a.key);}
  return [...by.values()].filter(v=>v.length>1).flat();}
const twice=()=>twiceKeys(tickedAs());
function saveWhy(){
  if(!TK.size)return ["none_ticked"];
  if(TK.size>D.limits.max)return ["too_many"];
  const tw=twice();if(tw.length)return ["twice",tw];
  const gone=[...TK.keys()].filter(k=>{const a=AM.get(k);return !a||a.ok===false;});if(gone.length)return ["source_gone",gone];
  if(!cleanName(P.name))return ["no_name"];
  const c=colorsBody();if(c.bad)return [c.bad];
  return null;}

/* ------------------------------------------------------------------ the build panel (DESIGN 3.6) */
function openBuild(){
  if(!D||!TK.size)return;closeDetail();
  if(VIEW!=="build")PICK_Y=G.scrollY||0;
  VIEW="build";SAVED=null;q1("#abPick").hidden=true;const pn=q1("#abPanel");pn.hidden=false;
  if(!pn._built)buildPanel(pn);
  fillPanel();picksChanged();renderTray();
  const y=pn.getBoundingClientRect().top+(G.scrollY||0)-90;G.scrollTo(0,Math.max(0,y));}
function backToPick(){
  pausePlayers();if(SAVED){TK.clear();P.update=null;P.name="";P.niche="";SAVED=null;persist();scheduleDraft();}
  VIEW="pick";q1("#abPanel").hidden=true;q1("#abPick").hidden=false;render();G.scrollTo(0,PICK_Y);}
function buildPanel(pn){
  pn._built=true;
  const ro=r=>`<div class="abcr${r==="accent"?"":" keep"}" data-role="${r}"><label for="abC_${r}">${th(`idx.anim.color.${r}`)}</label>${r==="accent"?"":`<button type="button" class="ghost kpb" data-kp="${r}" aria-pressed="true">${th("idx.anim.color.keep")}</button>`}<input type="color" id="abC_${r}" data-cr="${r}" value="#ff2d55"><input type="text" class="ltr hex" id="abH_${r}" data-hr="${r}" maxlength="7" spellcheck="false" aria-label="${E(t(`idx.anim.color.${r}`))}"></div>`;
  pn.innerHTML=`<div class="abp">
  <div class="abph"><h3 id="abPT"></h3><button type="button" class="ghost" data-act="back">${th("idx.anim.back")}</button></div>
  <div class="abl">
    <div class="ablt"><b>${th("idx.anim.live_title")}</b><span class="abupd" id="abUpd" hidden>${th("idx.anim.live_updating")}</span></div>
    <div class="abpv" id="abPv"></div>
    <div class="abnav"><button type="button" class="ghost ar" data-slot="-1" aria-label="${E(t("common.back"))}">&#8249;</button><span class="of" id="abOf"></span><b id="abSN"></b>
      <button type="button" class="ghost ar" data-slot="1" aria-label="${E(t("common.next"))}">&#8250;</button>
      <button type="button" class="ghost" data-act="replay">${th("idx.anim.live_replay")}</button><a id="abOpen" target="_blank" rel="noopener" hidden>${th("idx.anim.live_open")}</a></div>
    <div class="ablm" id="abLM" aria-live="polite"></div>
    <div class="abcps" id="abChips"></div>
    <div class="abck" id="abCheck"></div>
  </div>
  <div class="abr">
    <div id="abForm">
      <label for="abName">${th("idx.anim.name_label")}</label><input type="text" id="abName" maxlength="40" placeholder="${E(t("idx.anim.name_ph"))}">
      <label for="abNiche">${th("idx.anim.niche_label")}</label><input type="text" id="abNiche" maxlength="80" placeholder="${E(t("idx.anim.niche_ph"))}">
      <h4>${th("idx.anim.colors_title")}</h4>
      <div class="abpre" id="abPresets" role="radiogroup" aria-label="${E(t("idx.anim.colors_title"))}"></div>
      <div class="abcus" id="abCustom" hidden>${ROLES.map(ro).join("")}</div>
      <div class="note abnote">${th("idx.anim.color_note")}</div>
      <div class="abgd" id="abGuard" aria-live="polite"></div>
      <div id="abFonts"></div><div id="abLook"></div>
      <details class="abrh" id="abRhythm"><summary>${th("idx.anim.rhythm_title")}</summary><div class="row2">
        <div><label for="abPace">${th("idx.anim.pace_label")}</label><select id="abPace"></select></div>
        <div><label for="abDens">${th("idx.anim.density_label")}</label><select id="abDens">${DENS.map(v=>`<option value="${v}">${th(`idx.anim.density.${v}`)}</option>`).join("")}</select></div></div></details>
      <button type="button" class="go" id="abSave" disabled></button>
      <div class="abwhy" id="abWhy" aria-live="polite"></div>
    </div>
    <div id="abDone" hidden></div>
  </div></div>`;}
function fillPanel(){
  q1("#abPT").textContent=P.update?t("idx.anim.edit")+" · "+(builtName(P.update)||P.name):t("idx.anim.panel_title");
  q1("#abName").value=P.name;q1("#abNiche").value=P.niche;q1("#abDens").value=P.density;
  q1("#abForm").hidden=false;q1("#abDone").hidden=true;q1("#abDone").innerHTML="";
  ROLES.forEach(r=>setRole(r,P.custom[r]));}
const builtName=id=>((D&&D.built||[]).find(b=>b.id===id)||{}).name||"";
function setRole(r,v){                                           // one custom colour row from P.custom
  const row=q1(`.abcr[data-role="${r}"]`);if(!row)return;const hex=up(v);
  row.classList.toggle("keep",r!=="accent"&&!v);
  const kb=row.querySelector("[data-kp]");if(kb)kb.setAttribute("aria-pressed",v?"false":"true");
  const ci=q1("#abC_"+r),hi=q1("#abH_"+r);
  if(hex)ci.value=hex.toLowerCase();
  if(document.activeElement!==hi)hi.value=v||"";}
function picksChanged(){                                         // the ticks changed while the panel is open (or it just opened)
  if(VIEW!=="build"||!D)return;
  renderChips();renderCheck();renderPresets();renderFonts();renderLook();renderPace();saveState();scheduleLive();}
function renderChips(){
  const h=[...TK].map(([k,v])=>{const a=AM.get(k),nm=v.label||(a&&a.name)||k,si=LV.slots.findIndex(s=>s.key===k),fl=LV.failed.find(f=>f.key===k);
    const pic=E((a&&(a.poster||a.poster_ph))||NEUTRAL);
    const name=CHIP_RN===k?`<input type="text" class="rn" id="abChipRn" maxlength="40" value="${E(nm)}" aria-label="${E(t("idx.anim.rename_one"))}">`
      :`<button type="button" class="nmb" data-rn="${E(k)}" title="${E(t("idx.anim.rename_one"))}">${E(nm)}</button>`;
    return `<div class="abchip${si>=0&&si===LV.cur?" cur":""}${!a||a.ok===false?" gone":""}" data-ck="${E(k)}"><button type="button" class="pv" data-seek="${E(k)}" aria-label="${E(nm)}"><img src="${pic}" alt="" loading="lazy">${fl?`<i class="warn" title="${E(t("idx.anim.live_slot_failed",{name:nm}))}">!</i>`:""}</button>${name}<label class="kp"><input type="checkbox" data-keep="${E(k)}"${v.keep?" checked":""}><span>${th("idx.anim.keep_own")}</span></label><button type="button" class="x" data-rm="${E(k)}" aria-label="${E(t("idx.anim.remove_one"))}">&times;</button></div>`;}).join("");
  const el=q1("#abChips");if(el._h!==h){const back=keepFocus(el);el._h=h;el.innerHTML=h;back();}}
function renderCheck(){
  const as=[...TK.keys()].map(k=>AM.get(k)).filter(Boolean),pc=planCheck(as);
  setHtml(q1("#abCheck"),`<b>${th("idx.anim.check_title")}</b><div class="cov">${pc.cover.map(([k,y])=>`<span class="${y?"y":"n"}">${E(kindName(k))} ${y?"&#10003;":"&ndash;"}</span>`).join("")}</div>${pc.tip?`<div class="tip">${th(`idx.anim.tip.${pc.tip}`)}</div>`:""}`);}
function renderPresets(){
  const ps=presets();if(!ps.some(p=>p.id===P.preset))P.preset="original";
  const dom=SM.get(dominant()),pal=dom&&dom.palette;
  setHtml(q1("#abPresets"),ps.map(p=>`<label class="abpc${p.id===P.preset?" on":""}"><input type="radio" name="abPreset" value="${E(p.id)}"${p.id===P.preset?" checked":""}>${p.id==="custom"?swatches(P.custom):swatches(p,p.id==="original"?pal:null)}<span>${E(p.label)}</span></label>`).join(""));
  q1("#abCustom").hidden=P.preset!=="custom";guardMsg();}
function renderFonts(){
  const p=presetOf(P.preset)||{},offer=p.fonts==="gta6";if(!offer)P.fonts="keep";
  setHtml(q1("#abFonts"),offer?`<div class="abopt"><b>${th("idx.anim.fonts_title")}</b>${["keep","gta6"].map(f=>`<label><input type="radio" name="abFonts" value="${f}"${P.fonts===f?" checked":""}><span>${th(`idx.anim.fonts.${f}`)}</span></label>`).join("")}</div>`:"");}
function renderLook(){
  const ls=lookStyles();if(P.look&&!ls.includes(P.look))P.look=null;
  setHtml(q1("#abLook"),ls.length?`<div class="abopt"><b>${th("idx.anim.look_title")}</b><label><input type="radio" name="abLook" value=""${P.look?"":" checked"}><span>${th("idx.anim.look.natural")}</span></label>${ls.map(sid=>`<label><input type="radio" name="abLook" value="${E(sid)}"${P.look===sid?" checked":""}><span>${th("idx.anim.look.from",{style:(SM.get(sid)||{}).name||sid})}</span></label>`).join("")}</div>`:"");}
function renderPace(){
  const sl=String((SM.get(dominant())||{}).shot_len||"");
  setHtml(q1("#abPace"),PACES.map(v=>`<option value="${v}">${v==="auto"?(/^\d+(\.\d+)?-\d+(\.\d+)?$/.test(sl)?th("idx.anim.pace.auto",{v:sl}):th("idx.anim.pace.auto_plain")):th(`idx.anim.pace.${v}`)}</option>`).join(""));
  q1("#abPace").value=P.pace;}
function guardMsg(){
  const el=q1("#abGuard");if(!el)return;let msg="",soft=false;
  if(P.preset==="custom"){const g=colorGuard(P.custom);
    if(g)msg=whyText(g);else if(softColor(P.custom.accent)){msg=t("idx.anim.color_soft");soft=true;}}
  el.textContent=msg;el.classList.toggle("soft",soft);}
function saveState(){
  const btn=q1("#abSave");if(!btn)return;const w=saveWhy();
  btn.disabled=!!w||SAVING;btn.textContent=SAVING?t("idx.anim.saving"):P.update?t("idx.anim.save_changes"):t("idx.anim.save");
  q1("#abWhy").textContent=w?whyText(w[0],w[1]):"";}
function colorsChanged(){persist();renderPresets();guardMsg();saveState();scheduleLive();scheduleDraft();}
async function save(){
  if(SAVING||saveWhy())return;SAVING=true;saveState();
  const c=colorsBody(),body={name:cleanName(P.name),niche:P.niche.replace(/\s+/g," ").trim().slice(0,80),keys:[...TK.keys()],labels:labels(),
    keep:keepKeys(),colors:c.colors,fonts:P.fonts,look:P.look,pace:P.pace,density:P.density};
  if(P.update)body.update=P.update;
  const r=await call("POST",API+"/save",body);SAVING=false;
  if(r.status===404&&!r.j.code){saveState();restartNeeded();return;}
  if(!r.ok){saveState();q1("#abWhy").textContent=whyText(r.j.code||"error",r.j.why);return;}
  SAVED={id:r.j.id,name:r.j.name||body.name};
  lsSet("ticks",[]);lsSet("panel",{});call("POST",API+"/draft",{keys:[],labels:{},keep:[],colors:{preset:"original"},name:"",niche:"",update:null});
  const dn=q1("#abDone");q1("#abForm").hidden=true;dn.hidden=false;
  dn.innerHTML=`<div class="abdone"><b>${th("idx.anim.saved",{name:SAVED.name})}</b>
    <div class="act"><button type="button" class="primary" data-use="${E(SAVED.id)}">${th("idx.modal.use_this_style")}</button><button type="button" class="ghost" data-edit="${E(SAVED.id)}">${th("idx.anim.edit")}</button></div>
    <div id="abDoneReel"><span class="rl">${th("idx.anim.reel.waiting")}</span></div>
    <div class="muted">${th("idx.anim.cmd_hint")}</div><div class="cmd"><code id="abCmd">make my video</code><button type="button" class="ghost" data-copy="abCmd">${th("common.copy")}</button></div></div>`;
  await fetchAll();refreshStyles();}
function refreshStyles(){                                        // the Style catalog's list (index.html ST / draw()) shows the change at once
  try{if(typeof draw!=="function")return;fetch("/api/styles",{cache:"no-store"}).then(r=>r.json()).then(j=>{if(j&&Array.isArray(j.styles)){ST=j;draw();}}).catch(()=>{});}catch(e){}}
async function edit(id){
  const r=await call("GET",`${API}/style/${encodeURIComponent(id)}`);
  if(!r.ok||!r.j.recipe){say(whyText(r.j.code||(r.status===404?"not_found":"error"),r.j.why));return;}
  const rc=r.j.recipe;TK.clear();
  for(const p of rc.picks||[])if(p&&p.key&&!TK.has(p.key))TK.set(p.key,{label:String(p.label&&p.label!==(AM.get(p.key)||{}).name?p.label:""),keep:!!p.keep});
  const c=rc.colors||{},known=NAMED.includes(c.preset)||/^like:/.test(c.preset||"");
  P.preset=known?c.preset:"custom";if(!known||c.preset==="custom")ROLES.forEach(rr=>{P.custom[rr]=up(c[rr])||(rr==="accent"?P.custom.accent:null);});
  P.fonts=rc.fonts==="gta6"?"gta6":"keep";P.look=rc.look||null;P.pace=PACES.includes(rc.pace)?rc.pace:"auto";P.density=DENS.includes(rc.density)?rc.density:"auto";
  P.name=r.j.name||"";P.niche=r.j.niche||rc.niche||"";P.update=id;CHIP_RN=null;
  persist();markTicks(document);renderTray();scheduleDraft();SAVED=null;
  if(VIEW==="build"){fillPanel();picksChanged();}else openBuild();}

/* ------------------------------------------------------------------ the live preview (DESIGN 3.7): the real composition in the HyperFrames player */
const LV={timer:0,seq:0,sig:"",id:"",url:"",slots:[],failed:[],cur:0,ready:false,dead:false,el:null,tmo:0,loadP:null,mp:null};
function playerJs(){
  if(LV.loadP)return LV.loadP;
  LV.loadP=new Promise(res=>{
    if(G.customElements&&customElements.get("hyperframes-player"))return res(true);
    if(!G.customElements)return res(false);
    let done=false;const fin=ok=>{if(!done){done=true;res(ok);}};
    const s=document.createElement("script");s.src=API+"/player.js";s.async=true;
    s.onload=()=>{customElements.whenDefined("hyperframes-player").then(()=>fin(true));setTimeout(()=>fin(!!customElements.get("hyperframes-player")),4000);};
    s.onerror=()=>fin(false);document.head.appendChild(s);setTimeout(()=>fin(false),10000);
  }).then(ok=>{if(!ok)LV.dead=true;return ok;});
  return LV.loadP;}
function newPlayer(id,onReady,onFail){
  const p=document.createElement("hyperframes-player");p.id=id;["muted","controls","loop"].forEach(a=>p.setAttribute(a,""));
  p.addEventListener("ready",onReady);p.addEventListener("error",onFail);return p;}
function scheduleLive(){clearTimeout(LV.timer);LV.timer=setTimeout(runLive,400);}
function liveMsg(msg){const el=q1("#abLM");if(el)el.textContent=msg||"";}
function liveFailed(){
  clearTimeout(LV.tmo);const pv=q1("#abPv");if(!pv)return;
  if(!pv.querySelector(".msg"))pv.insertAdjacentHTML("beforeend",`<div class="msg">${th("idx.anim.live_failed")}</div>`);}
function liveOk(){const m=q1("#abPv .msg");if(m)m.remove();}
async function runLive(){
  if(VIEW!=="build"||!D)return;
  const keys=[...TK.keys()];
  if(!keys.length){liveMsg(whyText("none_ticked"));return;}
  const c=colorsBody();if(c.bad){liveMsg(whyText(c.bad));return;}
  const body={keys,labels:labels(),keep:keepKeys(),colors:c.colors,fonts:P.fonts,look:P.look},sig=JSON.stringify(body);
  if(sig===LV.sig&&LV.url&&!LV.dead){liveMsg("");return;}
  LV.sig=sig;const seq=++LV.seq;q1("#abUpd").hidden=false;
  const r=await call("POST",API+"/live",body,true);
  if(seq!==LV.seq)return;                                        // a newer change is on its way
  q1("#abUpd").hidden=true;
  if(!r.ok){LV.sig="";if(r.j.code){liveMsg(whyText(r.j.code,r.j.why));return;}liveMsg("");liveFailed();return;}
  liveMsg("");
  const prev=(LV.slots[LV.cur]||{}).key;
  LV.id=String(r.j.id||"");LV.slots=Array.isArray(r.j.slots)?r.j.slots:[];LV.failed=Array.isArray(r.j.failed)?r.j.failed:[];
  LV.cur=Math.max(0,LV.slots.findIndex(s=>s.key===prev));
  const op=q1("#abOpen");if(op){op.hidden=!/^[0-9a-f]{12}$/.test(LV.id);op.href=`${API}/live/${LV.id}/play.html`;}
  renderChips();slotText();
  if(!await playerJs()){liveFailed();return;}
  const pv=q1("#abPv");
  if(!LV.el){LV.el=newPlayer("abP",()=>{LV.ready=true;clearTimeout(LV.tmo);liveOk();seekSlot(LV.cur);},()=>playerFail());}
  if(LV.el.parentNode!==pv)pv.prepend(LV.el);
  if(r.j.url&&r.j.url!==LV.url){LV.url=r.j.url;LV.retried=false;liveOk();playerSrc(LV.url);}
  else seekSlot(LV.cur);}
function playerSrc(u){LV.ready=false;LV.el.setAttribute("src",u);clearTimeout(LV.tmo);LV.tmo=setTimeout(playerFail,10000);}
function playerFail(){                                           // no "ready" in 10 s / an error: once more (a page cut on its way), then the message
  if(LV.ready)return;
  if(LV.url&&!LV.retried){LV.retried=true;playerSrc(LV.url+(LV.url.includes("?")?"&":"?")+"r="+Date.now());return;}
  liveFailed();}
function slotText(){
  const n=LV.slots.length,s=LV.slots[LV.cur];
  q1("#abOf").textContent=n?t("idx.anim.live_of",{i:LV.cur+1,n}):"";
  q1("#abSN").textContent=s?nameOf(s.key)||s.name||"":"";
  qa(".abchip",q1("#abChips")).forEach(c=>c.classList.toggle("cur",!!s&&c.dataset.ck===s.key));}
function seekSlot(i){
  if(!LV.slots.length)return;LV.cur=(i+LV.slots.length)%LV.slots.length;slotText();
  const s=LV.slots[LV.cur];if(!LV.el||!LV.ready||!s)return;
  try{LV.el.seek(+s.t0||0);LV.el.play();}catch(e){}}
function pausePlayers(){[LV.el,LV.mp].forEach(p=>{try{if(p&&p.pause)p.pause();}catch(e){}});}

/* ------------------------------------------------------------------ the detail view (#abModal, DESIGN 3.8) */
let DEX=-1;
function openDetail(key){
  const a=AM.get(key);if(!a||!frame())return;MODAL=key;DEX=-1;pausePlayers();
  const ex=(a.examples||[]).slice(0,6),hid=HID.has(key),fr=fromOf(a);
  const ps=(a.params||[]).slice().sort((x,y)=>(y.req?1:0)-(x.req?1:0));
  const dv=v=>{try{const s=JSON.stringify(v);return s.length>32?s.slice(0,30)+"…":s;}catch(e){return "";}};
  const vars=Object.entries(a.variants||{}).filter(([,v])=>Array.isArray(v)&&v.length);
  const mineBtn=hid?`<button type="button" class="ghost" data-mop="unhide">${th("idx.anim.d_unhide")}</button>`
    :!isMine(a)?`<button type="button" class="ghost" data-mop="add">${th("idx.anim.add_mine")}</button>`
    :(fr.includes("added")||ADDED.has(key))&&!fr.some(f=>f==="video"||f==="style")?`<button type="button" class="ghost" data-mop="remove">${th("idx.anim.d_remove")}</button>`
    :`<button type="button" class="ghost" data-mop="hide">${th("idx.anim.d_hide")}</button>`;
  q1("#abMBox").innerHTML=`<div class="dv" id="abDV"></div>
    <h3 id="abMT">${E(a.name)}</h3>${a.desc?`<p>${E(a.desc)}</p>`:""}
    <div class="meta"><span>${th("idx.anim.d_from")}</span><b>${E(a.style_name||a.style)}</b>${a.src==="mystyle"?`<span class="mine">${th("idx.common.your_style_badge")}</span>`:""}
      ${a.wraps?`<span>${th("idx.anim.d_based",{name:a.wraps})}</span>`:""}<span class="ck">${E(kindName(kindOf(a)))}</span>${a.layout?`<span class="ck">${E(layName(a.layout))}</span>`:""}
      ${+a.uses>0?`<span class="ck">${th("idx.anim.uses",{n:+a.uses})}</span>`:""}${(a.videos||[]).length?`<span class="ck">${th("idx.anim.videos",{n:a.videos.length})}</span>`:""}
      ${a.pics?`<span class="ck" title="${E(t("idx.anim.badge_console_title"))}">${th("idx.anim.badge_console")}</span>`:""}${a.ok===false?`<span class="ck">${th("idx.anim.badge_gone")}</span>`:""}</div>
    ${ps.length?`<div class="sec"><b>${th("idx.anim.d_fill")}</b>${ps.map(p=>`<code class="${p.req?"req":""}">${E(p.n)}${!p.req&&"d" in p?" = "+E(dv(p.d)):""}</code>`).join("")}</div>`:""}
    ${vars.length?`<div class="sec"><b>${th("idx.anim.d_variants")}</b>${vars.map(([k,v])=>`<code>${E(k)}: ${E(v.slice(0,6).map(x=>typeof x==="string"?x:JSON.stringify(x)).join(", "))}</code>`).join("")}</div>`:""}
    ${ex.length?`<div class="sec"><b>${th("idx.anim.d_examples")}</b><div class="exs">${ex.map((x,i)=>`<button type="button" class="ghost" data-ex="${i}">${th("idx.anim.d_at",{video:x.title||(VM.get(x.slug)||{}).title||x.slug||"",time:I18N.clock(+x.a||0)})}</button>`).join("")}
      <button type="button" class="ghost" data-open="1" id="abOpenV" hidden>${th("idx.anim.d_open_video")}</button></div></div>`:""}
    <div class="act"><button type="button" class="primary" data-mtick="1"></button>${mineBtn}<button type="button" class="ghost" data-mclose="1">${th("common.close")}</button></div>`;
  markDetail();detailPreview(a,ex.some(x=>x&&(x.clip||(x.vwin&&x.vwin.url)))?ex.findIndex(x=>x&&(x.clip||(x.vwin&&x.vwin.url))):-1);
  const m=q1("#abModal");m.classList.add("on");const b=m.querySelector("[data-mtick]");if(b)b.focus({preventScroll:true});}
function markDetail(){const b=q1("#abModal [data-mtick]");if(b&&MODAL!==null)b.textContent=TK.has(MODAL)?t("idx.anim.d_untick"):t("idx.anim.d_tick");}
function detailPreview(a,i,whole){                               // the big preview: an example, else the card's clip / window, else a live sample
  const dv=q1("#abDV");if(!dv)return;DEX=i;const x=i>=0?(a.examples||[])[i]:null;
  qa("[data-ex]",q1("#abMBox")).forEach(b=>b.classList.toggle("on",+b.dataset.ex===i));
  const ov=q1("#abOpenV");if(ov)ov.hidden=!(x&&x.vwin&&x.vwin.url);
  let pv=x?(whole&&x.vwin&&x.vwin.url?{src:`${x.vwin.url}#t=${fx2(x.vwin.a)}`}:x.clip?{src:x.clip}:winOf(x.vwin)):previewOf(a);
  if(pv){dv.innerHTML=`<video controls autoplay muted${whole?"":" loop"} playsinline${pv.b&&!whole?` data-wa="${pv.a}" data-wb="${pv.b}"`:""} poster="${E((x&&x.poster)||a.poster||a.poster_ph||NEUTRAL)}" src="${E(pv.src)}"></video>`;
    const v=dv.querySelector("video");if(v)v.play().catch(()=>{});return;}
  dv.innerHTML=`<span class="dl">${th("idx.anim.d_live")}</span>`;liveSample(a);}
async function liveSample(a){
  const key=a.key,r=await call("POST",API+"/live",{keys:[key],colors:{preset:"original",accent:null,accent2:null,light:null,dark:null}},true);
  const dv=q1("#abDV");if(MODAL!==key||!dv)return;
  const fail=()=>{if(MODAL===key&&!dv.querySelector(".msg"))dv.insertAdjacentHTML("beforeend",`<div class="msg">${th("idx.anim.live_failed")}</div>`);};
  if(!r.ok||!r.j.url||!await playerJs()){fail();return;}
  if(MODAL!==key)return;
  let ok=false;const p=newPlayer("abMP",()=>{ok=true;try{p.play();}catch(e){}},fail);LV.mp=p;
  dv.prepend(p);p.setAttribute("src",r.j.url);setTimeout(()=>{if(!ok)fail();},10000);}
function closeDetail(){
  if(MODAL===null)return;MODAL=null;const m=q1("#abModal");if(!m)return;m.classList.remove("on");
  try{if(LV.mp&&LV.mp.pause)LV.mp.pause();}catch(e){}LV.mp=null;
  const box=q1("#abMBox");if(box)box.innerHTML="";}
function onModalClick(e){
  const el=e.target,key=MODAL;if(key===null)return;
  if(el.closest("[data-mclose]")){closeDetail();return;}
  if(el.closest("[data-mtick]")){toggle(key,el.closest("[data-mtick]"));markDetail();return;}
  const op=el.closest("[data-mop]");if(op){mineOp(op.dataset.mop,key);return;}
  const ex=el.closest("[data-ex]");if(ex){detailPreview(AM.get(key),+ex.dataset.ex);return;}
  if(el.closest("[data-open]")&&DEX>=0)detailPreview(AM.get(key),DEX,true);}
async function mineOp(op,key){
  const r=await call("POST",API+"/mine",{[op]:[key]});
  if(!r.ok){say(whyText(r.j.code||"error",r.j.why));return;}
  if(r.j.mine&&D){D.mine=r.j.mine;HID=new Set(keysOf(r.j.mine.hidden));ADDED=new Set(keysOf(r.j.mine.added));   // shown at once, the GET follows
    render();if(MODAL===key)openDetail(key);}
  await fetchAll();if(MODAL===key)openDetail(key);}

/* ------------------------------------------------------------------ events (delegated on #abApp) */
function onClick(e){
  const el=e.target;if(!el.closest)return;
  const act=el.closest("[data-act]");
  if(act){const a=act.dataset.act;
    if(a==="catalog"){F.tab="catalog";saveFilters();render();}
    else if(a==="clear"){setScope("");F.kind="";F.layout="";F.q="";q1("#abQ").value="";saveFilters();render();}
    else if(a==="retry")fetchAll();
    else if(a==="back")backToPick();
    else if(a==="replay")seekSlot(LV.cur);
    return;}
  if(el.closest("#abTagsBtn")){TOPEN=!TOPEN;lsSet("tagsOpen",TOPEN);renderBar();return;}
  const tb=el.closest("[data-tab]");if(tb){F.tab=tb.dataset.tab;saveFilters();render();return;}
  if(el.closest("[data-scope]")){setScope("");render();return;}  // the "GTA 6 animations x" chip: everything again
  const kc=el.closest("[data-kind]");if(kc){F.kind=kc.dataset.kind;saveFilters();renderBar();renderGroups();return;}
  const lc=el.closest("[data-lay]");if(lc){F.layout=lc.dataset.lay==="any"?"":lc.dataset.lay;saveFilters();renderBar();renderGroups();return;}
  const mo=el.closest("[data-more]");if(mo){OPEN.add(mo.dataset.more);renderGroups();return;}
  const ta=el.closest("[data-tka]");if(ta){tickAll(ta.dataset.tka,ta);return;}
  const ad=el.closest("[data-add]");if(ad){mineOp("add",ad.dataset.add);return;}
  if(el.closest("#abClear")){TK.clear();CHIP_RN=null;ticksChanged();return;}
  if(el.closest("#abNext")){openBuild();return;}
  const ut=el.closest("[data-untick]");if(ut){TK.delete(ut.dataset.untick);ticksChanged();return;}
  const us=el.closest("[data-use]");if(us){if(typeof useMine==="function")useMine(us.dataset.use,"");return;}
  const ed=el.closest("[data-edit]");if(ed){edit(ed.dataset.edit);return;}
  const rn=el.closest("[data-ren]");if(rn){RENAMING=rn.dataset.ren;renderBuilt();const i=q1("#abRen");if(i){i.focus();i.select();}return;}
  const rs=el.closest("[data-rsave]");if(rs){renameBuilt(rs.dataset.rsave);return;}
  if(el.closest("[data-rcancel]")){RENAMING=null;renderBuilt();return;}
  const dl=el.closest("[data-del]");if(dl){delBuilt(dl.dataset.del);return;}
  const rl=el.closest("[data-reel]");if(rl){reelAgain(rl.dataset.reel);return;}
  const cp=el.closest("[data-copy]");if(cp){if(typeof copyCmd==="function")copyCmd(cp.dataset.copy,cp);return;}
  if(el.closest("#abSave")){save();return;}
  const kp=el.closest("[data-kp]");if(kp){const r=kp.dataset.kp;P.custom[r]=P.custom[r]?null:(q1("#abC_"+r).value||"#ffffff").toUpperCase();setRole(r,P.custom[r]);colorsChanged();return;}
  const sl=el.closest("[data-slot]");if(sl){seekSlot(LV.cur+(+sl.dataset.slot||0));return;}
  const sk=el.closest("[data-seek]");if(sk){const i=LV.slots.findIndex(s=>s.key===sk.dataset.seek);if(i>=0)seekSlot(i);return;}
  const cr=el.closest("[data-rn]");if(cr){CHIP_RN=cr.dataset.rn;renderChips();const i=q1("#abChipRn");if(i){i.focus();i.select();}return;}
  const rm=el.closest("[data-rm]");if(rm){TK.delete(rm.dataset.rm);if(CHIP_RN===rm.dataset.rm)CHIP_RN=null;ticksChanged();return;}
  const card=el.closest(".abc[data-k]");
  if(card&&!card.classList.contains("sk")){if(el.closest(".tk"))toggle(card.dataset.k,card);else openDetail(card.dataset.k);}}
function onKey(e){
  const el=e.target;
  if(el.id==="abRen"){if(e.key==="Enter"){e.preventDefault();renameBuilt(RENAMING);}else if(e.key==="Escape"){e.preventDefault();e.stopPropagation();RENAMING=null;renderBuilt();}return;}
  if(el.id==="abChipRn"){if(e.key==="Enter"){e.preventDefault();chipRename(el.value);}else if(e.key==="Escape"){e.preventDefault();e.stopPropagation();CHIP_RN=null;renderChips();}return;}
  if(el.classList&&el.classList.contains("abc")&&el.dataset.k){
    if(e.key===" "){e.preventDefault();toggle(el.dataset.k,el);}
    else if(e.key==="Enter"){e.preventDefault();openDetail(el.dataset.k);}}}
function onInput(e){
  const el=e.target;
  if(el.id==="abQ"){F.q=el.value;clearTimeout(QT);QT=setTimeout(()=>{saveFilters();renderGroups();},160);return;}
  if(el.id==="abName"){P.name=el.value;persist();saveState();scheduleDraft();return;}
  if(el.id==="abNiche"){P.niche=el.value;persist();scheduleDraft();return;}
  if(el.dataset&&el.dataset.cr){const r=el.dataset.cr;P.custom[r]=el.value.toUpperCase();setRole(r,P.custom[r]);colorsChanged();return;}
  if(el.dataset&&el.dataset.hr){const r=el.dataset.hr,v=el.value.trim();P.custom[r]=v?(/^[0-9a-f]{6}$/i.test(v)?"#"+v:v).toUpperCase():(r==="accent"?"":null);
    if(HEX.test(P.custom[r]||""))q1("#abC_"+r).value=P.custom[r].toLowerCase();setRole(r,P.custom[r]);colorsChanged();}}
function onChange(e){
  const el=e.target;
  if(el.id==="abGroup"){if(curTab()==="mine")F.gm=el.value;else F.gc=el.value;saveFilters();renderGroups();return;}
  if(el.name==="abPreset"){const was=presetOf(P.preset);P.preset=el.value;
    if(el.value==="custom"&&was&&up(was.accent))ROLES.forEach(r=>{P.custom[r]=up(was[r]);});
    if(el.value==="custom")ROLES.forEach(r=>setRole(r,P.custom[r]));
    renderFonts();colorsChanged();return;}
  if(el.name==="abFonts"){P.fonts=el.value==="gta6"?"gta6":"keep";persist();scheduleLive();scheduleDraft();return;}
  if(el.name==="abLook"){P.look=el.value||null;persist();scheduleLive();scheduleDraft();return;}
  if(el.id==="abPace"){P.pace=PACES.includes(el.value)?el.value:"auto";persist();scheduleDraft();return;}
  if(el.id==="abDens"){P.density=DENS.includes(el.value)?el.value:"auto";persist();scheduleDraft();return;}
  if(el.dataset&&el.dataset.keep){const v=TK.get(el.dataset.keep);if(v){v.keep=el.checked;persist();scheduleLive();scheduleDraft();}return;}
  if(el.id==="abChipRn")chipRename(el.value);}
function chipRename(v){const k=CHIP_RN,x=k&&TK.get(k);CHIP_RN=null;if(x){const a=AM.get(k)||{};const nv=cleanName(v);x.label=nv&&nv!==a.name?nv:"";persist();scheduleDraft();scheduleLive();}renderChips();slotText();}

/* ------------------------------------------------------------------ "Your Animation Builder styles" actions (DESIGN 3.9) */
async function renameBuilt(id){
  const i=q1("#abRen"),nm=cleanName(i&&i.value);if(!id)return;
  if(!nm){say(whyText("no_name"));return;}
  const r=await call("POST",`${API}/style/${encodeURIComponent(id)}/rename`,{name:nm});
  if(!r.ok){say(whyText(r.j.code||"error",r.j.why));return;}
  RENAMING=null;await fetchAll();refreshStyles();}
async function delBuilt(id){
  const b=(D.built||[]).find(x=>x.id===id);if(!b)return;
  if(!await ask(t("idx.anim.delete_ask",{name:b.name}),{ok:t("common.delete"),danger:true}))return;
  const r=await call("DELETE",`${API}/style/${encodeURIComponent(id)}`);
  if(!r.ok){say(whyText(r.j.code||(r.status===404?"not_builder":"error"),r.j.why));return;}
  if(P.update===id){P.update=null;persist();}
  await fetchAll();refreshStyles();}
async function reelAgain(id){
  const r=await call("POST",`${API}/style/${encodeURIComponent(id)}/reel`);
  if(!r.ok){say(whyText(r.j.code||"error",r.j.why));return;}
  await fetchAll();}

/* ------------------------------------------------------------------ the public face */
async function load(scope){
  if(!frame())return;
  if(typeof scope==="string")setScope(scope);
  if(!D||Date.now()-LAST>30000)await fetchAll();else render();}
let POLLING=false;
async function poll(){                                           // index.html's 3 s interval, while the tab is visible
  if(!D||POLLING||!visible()||document.hidden||!(building()||reelBusy()))return;
  POLLING=true;
  try{const was=building(),ph=(D.progress||{}).phase,r=await call("GET",API+"/status");
    if(!r.ok||!r.j)return;
    D.building=!!r.j.building;if(r.j.progress)D.progress=r.j.progress;if(Array.isArray(r.j.built))D.built=r.j.built;
    if((was&&!building())||(D.progress||{}).phase!==ph)await fetchAll();else{renderStatus();renderBuilt();}}
  finally{POLLING=false;}}
G.AnimBuilder={load,poll,_test:{lum,colorGuard,planCheck,passes,winOf,previewOf,keysOf,cleanName,reelMin,tickBlock,twiceKeys,isGta}};
})();
