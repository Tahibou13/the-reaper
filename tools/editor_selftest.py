# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE.
"""The Editor window (app/editor.py, app/editor_api.py, app/static/editor.html + editor.js, the editor-window skill - 2026-11-30, the
owner: "an app in a window ... see the timeline before render ... a separate app that the user can pin"). Its own folders only: a temp
projects/ with small fake projects (their clips made by ffmpeg's own test pattern) - never this PC's projects, licence, settings or
network; no browser, no window, no studio started (Flask's test client; the page's script runs in node on a stand-in page).

  .venv\\Scripts\\python.exe tools\\editor_selftest.py     -> "ALL OK (N checks)" or every failed check

  1. the files: the licence notice on line 1 of each new code file, the page without the studio's tab bar, i18n.js first, the app
     manifest + icons, no confirm() / alert() / prompt(), logical CSS only, every text key of the page in all 7 language files
     (plural forms too), the request form posts HOME's own /api/upload, the CapCut / Premiere Pro box (its own element under the
     preview, HOME's own export routes, no route of the window's)
  2. the timeline of a small fake project: shots in play order with start / duration / words / kind / source / graphics / notes; a
     shot without footage is "none" (never the refused clip still lying in media/), a plan card is a graphic; counts, phase, step
  3. the path rule: a slug or a shot id with .. , a slash, a backslash or a drive letter is refused before the disk; a sources.json
     file / a job.json video / a voice name that points outside projects/<slug>/ is never a file of the window
  4. notes: add (a shot, the whole video, a double tap), the refusals, Claude's list, done, delete, the cap
  5. approve: only a ready timeline; job.json gets the "editor" block and NOTHING else changes; a note takes it back; an Autopilot
     video, a rendering one and a finished one; the Render button (it waits while a Fast export of the video runs)
  6. the console side: notes / done / status, the EDITOR NOTES / EDITOR lines, app.status show prints them and never stops on them,
     open = <browser> --app=<url> after the studio's own start (fakes: nothing is started or opened here)
  7. the API through Flask's test client: the page, the list, the timeline (?sig= unchanged), thumbnails + waveform cached inside
     the project (made once), a clip with a Range, the POST guards (403 without the X-Studio header or from another Origin, 4 KB),
     the request made with the form's fields, every POST route in exactly one of WORK / OPEN, the blueprint registered last
  8. the page's script in node on a stand-in page: it opens the video, draws one block per shot, fills in a shot whose footage
     arrives, plays a clicked shot, saves a one-tap note with the X-Studio header, sends the form to /api/upload, opens the timeline
     in CapCut / Premiere Pro through HOME's Fast export (why-not lines and under them the sentence for Claude with its Copy, the
     estimate, building -> ready, a 423, an export that stopped and cannot run again yet) and a finished video
     through HOME's finished-video exports - and asks for no text key that is missing
  9. the editor-window skill: its size (under 6,000 characters), its frontmatter, its licence line, what it must say (the CapCut /
     Premiere Pro box too)"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, socket, stat, struct, subprocess, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
N = {"ok": 0, "bad": 0}
TMP = tempfile.mkdtemp(prefix="editor_selftest_")
PROJ = os.path.join(TMP, "projects")
STATIC = os.path.join(ROOT, "app", "static")
LANGS = ("en", "de", "es", "pt-BR", "fr", "nl", "ar")
NOTICE = "The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE."


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return bool(cond)


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as fh:
        return fh.read()


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else json.dumps(data, indent=1).encode("utf-8") if not isinstance(data, str) else data.encode("utf-8"))


# ---------------------------------------------------------------- before the studio loads: its folders are this test's, the network is off
for _k, _sub in (("YTA_SCRIPT_LAB", "lab"), ("YTA_USER_STYLES", "user_styles"), ("YTA_AUTOPILOT_DIR", "autopilot"),
                 ("YTA_ANIMBUILDER_DIR", "animbuilder"), ("YTA_VIDEOPOST_DIR", "videopost"), ("YTA_LIVE_MEMORY_DIR", "live"),
                 ("YTA_SMARTLIB_DIR", "smart"), ("YTA_TEAM_HOME", "team"), ("YTA_TASTE_DIR", "taste"), ("YTA_SCENEMEM_DIR", "scenemem")):
    os.environ[_k] = os.path.join(TMP, _sub)
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["YTA_CLOUDKEYS_ENV"] = os.path.join(TMP, "cloud.env")
for _k in ("RUNPOD_API_KEY", "VAST_API_KEY", "YTA_TASTE"):
    os.environ.pop(_k, None)


def _no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = _no_net

from app import editor as E                                   # noqa: E402

E.PROJ = PROJ
FFMPEG = shutil.which("ffmpeg") or (E._ff("ffmpeg") if os.path.isfile(E._ff("ffmpeg")) else None)
SLUG = "ed-selftest-a1b2"
T_BASE = time.time() - 10_000                                # the fake requests were made a few hours ago (a new one is the newest)
JPG = b"\xff\xd8\xff\xe0" + bytes(32) + b"\xff\xd9"
MP4 = b"\x00\x00\x00\x18ftypmp42" + bytes(40)


def ff(*args):
    r = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-nostdin", "-y", *args], stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120,
                       creationflags=0x08000000 if os.name == "nt" else 0)
    return r.returncode == 0


def make_project(slug=SLUG, **job):
    """a small request Claude is making: 5 shots (a clip, a photo with an overlay, a plan card, a clip with a template, a shot whose
    search found nothing), 12 words over 10 s, a voice, sound cues"""
    d = os.path.join(PROJ, slug)
    j = {"id": slug[-4:] + "0000", "slug": slug, "title": "Why harbours freeze", "created": T_BASE, "status": "running",
         "stage": "fetch", "audio": "voice.wav", "audio_seconds": 10.0,
         "options": {"style": "documentary", "style_name": "Documentary", "format": "long", "runner": "claude", "sfx": True},
         "stages": {"fetch": {"label": "Find footage", "status": "running", "pct": 60, "detail": "3/5 shots"}}}
    j.update(job)
    put(os.path.join(d, "job.json"), j)
    put(os.path.join(d, "plan.json"), {"style": "documentary", "shots": [
        {"id": 3, "start": 4.1, "kind": "card", "must_show": "The distance", "overlays": [],
         "template": {"type": "big_count", "value": "2,600", "label": "NAUTICAL MILES", "at_word": "two"}},
        {"id": 1, "start": 0.0, "kind": "video", "must_show": "A harbour at dawn", "queries": ["harbour dawn"], "overlays": []},
        {"id": 2, "start": 2.5, "kind": "image", "must_show": "An old harbour map",
         "overlays": [{"type": "lower_third", "kicker": "THE QUESTION", "text": "How far?", "at": 0.5, "dur": 2}]},
        {"id": 5, "start": 8.1, "kind": "video", "must_show": "An icebreaker at work", "overlays": []},
        {"id": 4, "start": 6.5, "kind": "video", "must_show": "A steel hull", "overlays": [],
         "template": {"type": "value_plate", "value": "21", "sub": "METRES"}},
        {"start": 9.0, "kind": "video"}, {"id": "../x", "start": 9.5}, "junk"]})
    put(os.path.join(d, "sources.json"), {
        "1": {"platform": "youtube", "title": "Harbour <b>dawn</b> & fog", "channel": "Sea Films", "license": None,
              "url": "https://www.youtube.com/watch?v=abcdefghijk", "file": "media/shot_1.mp4", "kind": "video"},
        "2": {"platform": "wikimedia", "title": "File:Harbour map.jpg", "author": '<a href="//commons.example/u">Jane &amp; Co</a>',
              "license": "CC BY-SA 4.0", "url": "https://commons.wikimedia.org/wiki/File:Harbour_map.jpg", "file": "media/shot_2.jpg"},
        "3": {"platform": "none", "kind": "card", "file": None, "title": "style device: big_count"},
        "4": {"platform": "youtube", "title": "The hull", "channel": "Yard", "url": "javascript:alert(1)",
              "license": "Creative Commons Attribution license (reuse allowed)", "file": "media/shot_4.mp4"},
        "5": {"platform": "none", "kind": "card", "file": None}})
    put(os.path.join(d, "words.json"), {"duration": 10.0, "language": "en",
                                        "words": [{"w": f"w{i}", "s": round(0.1 + 0.8 * i, 3), "e": round(0.6 + 0.8 * i, 3)} for i in range(12)]})
    put(os.path.join(d, "progress.json"), {"steps": {"transcribe": {"pct": 100}, "plan": {"pct": 100, "detail": "5 shots"},
                                                     "footage": {"pct": 60, "detail": "3/5 shots", "at": "10:00"}},
                                           "current": "footage", "started": time.time() - 600, "base": 15})
    put(os.path.join(d, "sound", "cues.json"), {"v": 2, "cues": [{"t": 2.5, "file": "whoosh-cc0-fast-01.wav", "vol": 0.2},
                                                                 {"t": 4.1, "file": "pop-cc0-pop-01.wav"}, {"t": "x"}, "junk"],
                                                "music": {"file": "Calm Tide.mp3", "db": -23, "from": 0, "to": 10.0}})
    put(os.path.join(d, "sound", "cuts.json"), [2.5, 4.1, 6.5, 8.1, 9.0, 9.5])      # (the cut list the designers' brief was written on: the plan's)
    media = os.path.join(d, "media")
    os.makedirs(media, exist_ok=True)
    real = bool(FFMPEG) and ff("-f", "lavfi", "-i", "testsrc=size=160x90:rate=10", "-t", "1", "-pix_fmt", "yuv420p", os.path.join(media, "shot_1.mp4")) \
        and ff("-f", "lavfi", "-i", "testsrc=size=160x90:rate=1", "-frames:v", "1", "-update", "1", os.path.join(media, "shot_2.jpg")) \
        and ff("-f", "lavfi", "-i", "sine=frequency=440:duration=2", os.path.join(d, "voice.wav"))
    if not real:
        put(os.path.join(media, "shot_1.mp4"), MP4); put(os.path.join(media, "shot_2.jpg"), JPG); put(os.path.join(d, "voice.wav"), b"RIFF" + bytes(40))
    shutil.copyfile(os.path.join(media, "shot_1.mp4"), os.path.join(media, "shot_4.mp4"))
    put(os.path.join(media, "shot_5.mp4"), MP4)        # the clip the review refused still lies there: sources.json says "nothing"
    return d, real


# the page's script (app/static/editor.js) on a stand-in page, in node: no browser, no network. argv: the tool's folder, a JSON file with
# what the studio would answer (the fake project's timeline at 3 moments, the list, two styles). It prints [[passed, what], ...]
NODE_RUN = r'''
const fs = require("fs"), path = require("path");
const ROOT = process.argv[2], DATA = JSON.parse(fs.readFileSync(process.argv[3], "utf8")), SLUG = DATA.slug;
const out = [], check = (good, what) => out.push([!!good, what]);
const i18n = require(path.join(ROOT, "app/static/i18n.js"));          // (no document yet: i18n.js gives its node side)
const en = JSON.parse(fs.readFileSync(path.join(ROOT, "app/static/i18n/en.json"), "utf8"));
const core = i18n.create("en", en, null), missing = [];
const strict = f => (k, ...a) => { if (!core.has(k)) missing.push(k); return f(k, ...a); };
global.t = strict(core.t); global.th = strict(core.th); global.tn = strict(core.tn); global.I18N = core;
const tick = async (n = 8) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };
const fire = async (elx, type, ev) => {
  for (const fn of (elx.on[type] || []).slice()) await fn(Object.assign({ target: elx, key: "", preventDefault() {}, stopPropagation() {} }, ev || {}));
  await tick();
};
class El {
  constructor(tag, id) {
    this.tagName = String(tag || "div").toUpperCase(); this.id = id || ""; this.children = []; this.parentNode = null;
    this._html = ""; this.sets = 0; this.textContent = ""; this.hidden = false; this.className = ""; this.dataset = {}; this.attrs = {}; this.on = {}; this.q = {};
    this.value = ""; this.disabled = false; this.title = ""; this.href = ""; this.scrollLeft = 0; this.clientWidth = 1000; this.offsetWidth = 120;
    this.isConnected = true; this.files = [];
    const me = this;
    this.style = { props: {}, setProperty(k, v) { this.props[k] = String(v); } };
    this.classList = {
      list: () => me.className.split(/\s+/).filter(Boolean),
      contains: c => me.classList.list().includes(c),
      add: (...c) => { for (const x of c) if (!me.classList.contains(x)) me.className = (me.className + " " + x).trim(); },
      remove: (...c) => { me.className = me.classList.list().filter(x => !c.includes(x)).join(" "); },
      toggle: (c, on) => { on = on === undefined ? !me.classList.contains(c) : !!on; if (on) me.classList.add(c); else me.classList.remove(c); return on; },
    };
  }
  get innerHTML() { return this._html; }
  set innerHTML(v) { this._html = String(v); this.sets++; this.children = []; this.q = {}; this.first = null; }
  get firstChild() { return this.children[0] || (this.first = this.first || new El("div")); }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); }
  appendChild(c) {
    if (c.isFragment) { for (const x of c.children.splice(0)) this.appendChild(x); return c; }
    c.parentNode = this; c.isConnected = true; this.children.push(c); return c;
  }
  replaceChildren(...n) { this.children = []; for (const c of n) this.appendChild(c); }
  replaceWith(n) { const p = this.parentNode; if (p) { const i = p.children.indexOf(this); n.parentNode = p; if (i >= 0) p.children[i] = n; } this.isConnected = false; this.parentNode = null; }
  remove() { const p = this.parentNode; if (p) p.children = p.children.filter(x => x !== this); this.isConnected = false; this.parentNode = null; }
  matches(sel) {
    return String(sel).split(",").some(s => {
      s = s.trim();
      const m = s.match(/^([a-z]+)?((?:[.#][\w-]+|\[[\w-]+\])*)$/i);
      if (!m || !s) return false;
      if (m[1] && m[1].toUpperCase() !== this.tagName) return false;
      for (const part of m[2].match(/[.#][\w-]+|\[[\w-]+\]/g) || []) {
        if (part[0] === ".") { if (!this.classList.contains(part.slice(1))) return false; }
        else if (part[0] === "#") { if (this.id !== part.slice(1)) return false; }
        else { const k = part.slice(6, -1).replace(/-(\w)/g, (a, c) => c.toUpperCase()); if (this.dataset[k] == null) return false; }
      }
      return true;
    });
  }
  closest(sel) { for (let e = this; e; e = e.parentNode) if (e.matches(sel)) return e; return null; }
  contains(o) { for (let e = o; e; e = e.parentNode) if (e === this) return true; return false; }
  querySelector(sel) {
    if (sel === "img") return /<img\b/.test(this._html) ? (this.q.img = this.q.img || new El("img")) : null;
    if (sel === "video") return this.children.find(c => c.tagName === "VIDEO") || (/<video\b/.test(this._html) ? (this.q.video = this.q.video || new El("video")) : null);
    return (this.q[sel] = this.q[sel] || Object.assign(new El("span"), { parentNode: this }));
  }
  querySelectorAll() { return []; }
  getBoundingClientRect() { return { left: 0, top: 0, width: this.clientWidth, height: 40 }; }
  focus() {} scrollIntoView() {} pause() {} load() {}
  click() { return fire(this, "click"); }
  play() { return Promise.resolve(); }
}
const byId = {}, el = id => (byId[id] = byId[id] || new El("div", id));
for (const id of ["pickList", "drawer", "vNew", "vWork", "post", "sideShot", "notesN", "tlEmpty", "drawerTell", "boxScript", "selCol", "setDr", "boxReaper", "boxClone", "wReaper", "cSay", "ownBox", "setSc", "scErr", "setAuto", "autoErr"]) el(id).hidden = true;
const steps = [new El("li"), new El("li"), new El("li")], cards = [];
const lanes = () => [...el("lWords").children, ...el("lFoot").children, ...el("lGfx").children];
global.document = {
  hidden: false, on: {},
  querySelector(sel) {
    const m = String(sel).match(/^#([\w-]+)$/);
    if (m) return el(m[1]);
    if (sel === "#pvBox video") return el("pvBox").querySelector("video");
    return null;
  },
  querySelectorAll(sel) {
    if (sel === "#steps li") return steps;
    if (sel === "#styles .sc") return cards;
    if (sel === "#track .b.sel") return lanes().filter(c => c.classList.contains("sel"));
    if (sel === "#lFoot .fb[data-wait]") return el("lFoot").children.filter(c => c.dataset.wait != null);
    return [];
  },
  createElement: tag => new El(tag),
  createDocumentFragment: () => Object.assign(new El("frag"), { isFragment: true }),
  addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); },
};
class IO { constructor(cb) { this.cb = cb; } observe(target) { this.cb([{ isIntersecting: true, target }]); } unobserve() {} disconnect() {} }
const voices = [], said = [], copied = [], store = { yta_rules_cat: "No captions." }, waves = [], calls = [];   // (rules the member wrote on HOME)
global.window = { on: {}, addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); }, IntersectionObserver: IO,
                  MyVoices: { fill(sel, opts) { voices.push(opts); sel.value = "en-US-AndrewNeural"; return Promise.resolve(); } } };
global.IntersectionObserver = IO; global.MyVoices = window.MyVoices;
const boxes = [];                                            // HOME's own choice boxes (sfxpick.js ...): what the page asks of each one
const fakeBox = (name, field, value, more) => (window[name] = global[name] = Object.assign({ add(fd, k) { boxes.push([name, "add", k]); fd.append(field, value); } }, more));
fakeBox("SfxPick", "sfx", "on", { set(k, o) { boxes.push(["SfxPick", "set", k, o.seconds]); }, duration(f) { boxes.push(["SfxPick", "duration", f.name]); return Promise.resolve(95); } });
fakeBox("AiBroll", "ai_broll", "0");
fakeBox("EffortPick", "effort", "full");
fakeBox("SmartFinder", "niche", "ice harbours", { style(s) { boxes.push(["SmartFinder", "style", s ? s.id : null]); } });
const lastSet = () => boxes.filter(x => x[1] === "set").pop();
global.location = { hash: "#" + SLUG };
global.history = { replaceState(a, b, h) { location.hash = h; } };
Object.defineProperty(globalThis, "localStorage", { configurable: true, writable: true, value: { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } } });
global.Image = class { set src(v) { waves.push(v); setTimeout(() => this.onload && this.onload(), 0); } };
global.FormData = class { constructor() { this.rows = []; } append(k, v) { this.rows.push([k, typeof v === "string" ? v : "(file)"]); } };
global.say = msg => { said.push(String(msg)); return Promise.resolve(); };
const asked = [], answers = [];                              // ask(): the page's own "are you sure?" box - the next answer (yes by default)
global.ask = (msg, o) => { asked.push([String(msg), o || {}]); return Promise.resolve(answers.length ? answers.shift() : true); };
global.copyText = (text, o) => { copied.push(text); return Promise.resolve("api"); };
let poll = null, step = 0, slow = null, retitle = "";       // slow: a look at the timeline waits for it (a busy studio)
let ownFail = null;                                         // the answer of the own-file route when it refuses
let scCan = true, scOn = false, scFail = false;             // the Editor's desktop icon, as the studio answers for it
let autoCan = true, autoOn = true, autoFail = false;        // the windows open when Claude starts (app/autostart.py), as the studio answers for it
let showAns = [404, { error: "nope" }];                     // GET /api/editor/show: the video this open window should show (app.editor show)
const WHY = ["the line check is not done yet (every shot must show what is said over it) - finish it first",          // (studio/fastexport.py's own words)
             "the sound design is not done yet (sound/cues.json): run the sound-design agents (sounddesign brief / gaps), or use --auto-sound for the rule-based draft"];
let fxAns = { state: "none", ready: false, why: WHY, estimate: { fast_min: 11.6, normal_min: 25.2 }, sfx: true }, fxPost = null;   // HOME's Fast export, as the studio answers
const fin = { capcut: { state: "none" }, premiere: { state: "none" } }, finPost = { capcut: null, premiere: null };   // ... and its finished-video exports
global.setInterval = fn => { poll = fn; return 1; };
global.fetch = async (url, opt) => {
  opt = opt || {};
  calls.push({ url: String(url), opt });
  const u = String(url).split("?")[0], post = opt.method === "POST";
  let status = 404, body = { error: "slug" };
  if (u === "/api/editor/projects") { status = 200; body = { projects: DATA.projects }; }
  else if (u === `/api/editor/${SLUG}/timeline`) { status = 200; body = retitle ? Object.assign({}, DATA.timelines[step], { title: retitle }) : DATA.timelines[step]; }
  else if (u === `/api/editor/${DATA.new_slug}/timeline`) { status = 200; body = DATA.waiting; }
  else if (u === `/api/editor/${SLUG}/note` && post) { status = 200; body = { note: { id: "n9" }, took_back: false, notes: [] }; }
  else if (u === `/api/editor/${SLUG}/approve` && post) { status = 200; body = { approved_at: 1800000000 }; }
  else if (u === `/api/editor/${SLUG}/render` && post) { status = 200; body = { approved_at: 1800000000, started_at: 1800000001 }; }
  else if (u === `/api/editor/${SLUG}/shot/5/own` && post) { if (ownFail) { status = 400; body = ownFail; } else { status = 200; body = { shot: "5", kind: "video", applied: true }; } }
  else if (u === `/api/editor/${SLUG}/shot/5/own/clear` && post) { status = 200; body = { cleared: true }; }
  else if (u === "/api/styles") { status = 200; body = DATA.styles; }
  else if (u === "/api/flags") { status = 200; body = { reaper_style: true }; }
  else if (u === "/api/editor/shortcut" && post) { if (scFail) { status = 409; body = { error: "failed" }; } else { scOn = JSON.parse(opt.body).on === true; status = 200; body = { on: scOn }; } }
  else if (u === "/api/editor/shortcut") { status = 200; body = { can: scCan, on: scOn }; }
  else if (u === "/api/editor/autostart" && post) { if (autoFail) { status = 409; body = { error: "failed" }; } else { autoOn = JSON.parse(opt.body).on === true; status = 200; body = { on: autoOn }; } }
  else if (u === "/api/editor/autostart") { status = 200; body = { can: autoCan, on: autoOn }; }
  else if (u === "/api/editor/show" && !post) { [status, body] = showAns; }
  else if (u === "/api/upload" && post) { status = 200; body = { id: "x", slug: DATA.new_slug }; }
  else if (u === "/api/fastexport" && !post) { status = 200; body = fxAns; }
  else if (u === "/api/fastexport" && post) { [status, body] = fxPost; }
  else if ((u === "/api/capcut" || u === "/api/premiere") && !post) { status = 200; body = fin[u.slice(5)]; }
  else if ((u === "/api/capcut" || u === "/api/premiere") && post) { [status, body] = finPost[u.slice(5)]; }
  else if ((u === "/api/fastexport/show" || u === "/api/capcut/show" || u === "/api/premiere/show") && post) { status = 200; body = { ok: true, folder: "C:/kit" }; }
  if (slow && u.endsWith("/timeline")) await slow;
  return { ok: status < 400, status, json: async () => JSON.parse(JSON.stringify(body)) };
};
const T = DATA.timelines, has = (id, text) => el(id).innerHTML.includes(text);
(async () => {
  try {
    require(path.join(ROOT, "app/static/editor.js"));
    await tick();
    // ---- the video named in the address opens: one block per shot
    const foot = () => el("lFoot").children;
    check(calls[0].url === "/api/editor/projects" && calls.some(c => c.url === `/api/editor/${SLUG}/timeline`) && !el("vWork").hidden && el("vNew").hidden,
          "the video named after # opens: the list, then its timeline (no ?sig= the first time)");
    check(foot().length === 5 && el("lWords").children.length === 5 && el("lGfx").children.length === 3,
          `one footage block and one word chip per shot, a graphics chip where the plan has one (${foot().length} / ${el("lWords").children.length} / ${el("lGfx").children.length})`);
    check(foot().map(c => c.className).join("|") === "b fb k-video|b fb k-photo|b fb k-graphic|b fb k-video|b fb k-none",
          "each block says what it is: video, photo, graphic - and the shot without footage is an empty block (k-none)");
    check(foot().every((c, i) => c.style.props["--s"] === String(T[0].shots[i].start) && c.style.props["--d"] === String(T[0].shots[i].dur) && c.dataset.id === String(T[0].shots[i].id))
          && el("track").style.props["--dur"] === "10" && Number(el("track").style.props["--pps"]) > 0 && el("scroll").scrollLeft === 0,
          "a block starts at its shot's start and is as wide as its duration; a video just opened shows its first shot");
    const thumbs = foot().filter(c => c.dataset.thumb);
    check(thumbs.length === 3 && thumbs[0].dataset.thumb.startsWith(`/api/editor/${SLUG}/thumb/1?v=`) && !foot()[4].dataset.thumb && !foot()[4].querySelector("img")
          && thumbs.every(c => c.querySelector("img").src === c.dataset.thumb), "a thumbnail is asked only for a shot with its own file - none is made up for an empty one");
    for (const c of thumbs) c.querySelector("img").onload();
    check(thumbs.every(c => c.dataset.loaded === "1"), "a loaded thumbnail shows");
    check(foot()[4]._html.includes(en["ed.kind.none"]) && foot()[0]._html.includes(en["ed.kind.video"]) && /class="sec"/.test(foot()[0]._html), "each block carries its badge and its seconds");
    check(el("go").textContent === en["ed.go.render"] && el("go").disabled === true && el("go").title === "1 shot still has no footage." && el("post").hidden,
          "ONE primary button: Render my video - off while a shot has no footage, and it says why");
    check(!has("pvCap", "no free licence"), "(while Claude still works the footage, the rights line stays out: the footage is not final)");
    check(el("pill").textContent.includes(en["ed.pstep.footage"]) && /\d+%/.test(el("pill").textContent) && steps[1].classList.contains("on") && steps[0].classList.contains("done")
          && steps[1].getAttribute("aria-current") === "step", `the pill names the step Claude is at with one %, the indicator is on step 2 (${el("pill").textContent})`);
    check(has("pvBox", en["ed.card.editing"]) && el("progPct").textContent.endsWith("%") && has("progList", en["ed.pstep.footage"]) && has("progList", "3/5 shots")
          && has("progList", 'class="now"') && el("sideShot").hidden && !el("sideProg").hidden, "nothing selected: the preview says what happens, the side panel is the checklist of named steps");
    await new Promise(r => setTimeout(r, 20));
    check(waves.length === 1 && waves[0].startsWith(`/api/editor/${SLUG}/wave?v=`) && el("lVoice").innerHTML === '<div class="wv"></div>'
          && el("lVoice").firstChild.style.props["--wave"] === `url("${waves[0]}")`, "the voice lane draws the cached waveform picture");
    check((el("lSound").innerHTML.match(/class="cue"/g) || []).length === 2 && has("lSound", "Calm Tide") && has("lRuler", "0:00"), "the sound lane: a tick per cue and the music's name; a time ruler");
    check(el("tlInfo").textContent === "3 of 4 shots have their footage" && el("notesN").hidden === true && el("tlEmpty").hidden === true, "the timeline's bar counts the shots that have footage (no open note: no count on For Claude)");
    // ---- a click on a shot
    await fire(el("track"), "click", { target: foot()[0] });
    check(has("pvBox", `<video src="/api/editor/${SLUG}/clip/1?v=`) && has("pvBox", "muted") && !el("sideShot").hidden && el("sideProg").hidden && !el("selCol").hidden
          && foot()[0].classList.contains("sel"), "a click on a shot: the preview plays that shot's own clip, the side panel opens, the shot is marked");
    check(has("ssInfo", "Harbour &lt;b&gt;dawn&lt;/b&gt; &amp; fog") && !has("ssInfo", "<b>dawn</b>") && has("ssInfo", "Sea Films") && has("ssInfo", en["ed.src.no_licence"])
          && has("ssInfo", 'href="https://www.youtube.com/watch?v=abcdefghijk"') && has("ssInfo", "w0 w1 w2"),
          "the side panel: the shot's words and where its footage comes from - a title is shown as text, never as markup");
    const sets = el("pvBox").sets;
    await poll(); await tick();
    check(el("pvBox").sets === sets && foot().length === 5, "the next look (every few seconds) does not restart the clip that plays");
    // ---- a slow studio (this PC is making a video): ONE look at a time - and the look under way is used, never thrown away
    const looks = from => calls.slice(from).map(c => c.url.split("?")[0].split("/").pop())
      .filter(x => !["fastexport", "capcut", "premiere", "show"].includes(x)).join(",");   // (the CapCut / Premiere Pro box's own looks, and the look for a video to show, are not the timeline's)
    let free = null, n0 = calls.length;
    slow = new Promise(r => { free = r; }); retitle = "Still here";
    poll(); await tick();
    poll(); poll(); await tick();
    const during = looks(n0);
    retitle = ""; slow = null; free(); await tick();
    check(during === "timeline" && looks(n0) === "timeline" && el("pickT").textContent === "Still here" && el("pvBox").sets === sets,
          `the next ticks start no second look while one is under way, and its answer is drawn when it comes (${looks(n0)}; ${el("pickT").textContent})`);
    await poll(); await tick();
    check(el("pickT").textContent === T[0].title && looks(n0) === "timeline,timeline", "... then the looks go on, one every few seconds");
    await fire(el("track"), "keydown", { key: "ArrowRight" });
    check(has("pvBox", `<img src="/api/editor/${SLUG}/clip/2?v=`) && foot()[1].classList.contains("sel") && !foot()[0].classList.contains("sel"), "the arrow key moves to the next shot: a photo shows as a picture");
    // ---- Play the edit: a rough cut of the WHOLE video in the preview (the voice-over is the clock)
    const frames = [], audios = [], pv = [new El("video"), new El("video")];
    pv[1].className = "hid";
    for (const v of pv) Object.assign(v, { readyState: 4, duration: 8, currentTime: 0, paused: true, play() { this.paused = false; return Promise.resolve(); }, pause() { this.paused = true; } });
    global.requestAnimationFrame = fn => { frames.push(fn); return frames.length; };
    global.cancelAnimationFrame = () => { frames.length = 0; };
    global.Audio = class {
      constructor() { this.currentTime = 0; this.paused = true; this.readyState = 4; this.on = {}; this.src = ""; audios.push(this); }
      addEventListener(type, fn) { this.on[type] = fn; }
      removeAttribute() { this.src = ""; } load() {} pause() { this.paused = true; } play() { this.paused = false; return Promise.resolve(); }
    };
    const qsa = document.querySelectorAll;
    document.querySelectorAll = sel => (sel === "#plyr video" ? pv : sel === "#track .b.now" ? lanes().filter(c => c.classList.contains("now")) : qsa.call(document, sel));
    el("plyr")._html = "<img>";                              // (the stand-in play layer has its picture element)
    const voice = () => audios[audios.length - 1];
    const frame = async sec => { if (sec != null) voice().currentTime = sec; const fn = frames.shift(); if (fn) fn(); await tick(); };
    const pps = Number(el("track").style.props["--pps"]);
    check(el("playB").disabled === false && el("playT").textContent === en["ed.play.play"] && el("playTime").textContent === "0:00 / 0:10",
          `a video with shots has its Play button and its clock (${el("playTime").textContent})`);
    await fire(el("playB"), "click");                        // (shot 2 is the one picked: the play starts on it)
    check(audios.length === 1 && voice().src.startsWith(`/api/editor/${SLUG}/voice?v=`) && voice().currentTime === 2.5 && !voice().paused && frames.length === 1,
          "Play the edit: the voice-over itself plays, from the start of the shot that was picked");
    check(has("pvBox", 'class="plyr"') && has("pvBox", en["ed.play.rough"]) && has("pvBox", en["ed.play.note"]) && el("playT").textContent === en["ed.play.pause"]
          && el("playB").classList.contains("on") && el("sideShot").hidden && !el("sideProg").hidden && !foot()[1].classList.contains("sel"),
          "... the preview becomes the play layer, marked as a rough cut; the button says Pause; the side panel is back on where the video stands");
    await frame(3.0);
    check(el("pHead").hidden === false && el("pHead").style.props["--s"] === "3" && el("plyr").querySelector("img").src.startsWith(`/api/editor/${SLUG}/clip/2?v=`)
          && el("plyr").querySelector("img").classList.contains("kb") && foot()[1].classList.contains("now") && has("pvCap", "Shot 2") && has("plG", "lower third")
          && el("playTime").textContent === "0:03 / 0:10",
          "at 0:03 the playhead stands there, the photo of shot 2 pushes in, its graphic is named (not drawn) and the clock runs");
    check(pv[0].dataset.id === "4" && pv[0].src.startsWith(`/api/editor/${SLUG}/clip/4?v=`) && pv.every(v => v.classList.contains("hid") && v.paused),
          "the next clip (shot 4) is already loaded in a hidden player: the cut to it shows its picture at once");
    const sets2 = el("pvBox").sets;
    await poll(); await tick();
    check(el("pvBox").sets === sets2 && frames.length === 1, "a look at the studio while the edit plays never redraws the preview");
    await frame(6.6);
    check(Math.abs(pv[0].currentTime - 0.82) < 1e-6 && !pv[0].paused && !pv[0].classList.contains("hid") && pv[1].classList.contains("hid") && foot()[3].classList.contains("now")
          && !foot()[1].classList.contains("now") && has("plG", "value plate"),
          `shot 4's own clip plays from the second the render starts it on: 0.72 s + the 0.1 s since its start (${pv[0].currentTime})`);
    voice().currentTime = 7.6; pv[0].currentTime = 3.0;
    await frame();
    check(Math.abs(pv[0].currentTime - 1.82) < 1e-6, "a clip that drifted away from the voice is put back in step");
    await frame(8.5);
    check(pv.every(v => v.classList.contains("hid") && v.paused) && el("plyr").querySelector(".pmsg").hidden === false && el("plyr").querySelector(".pmsg").innerHTML.includes(en["ed.pv.none"])
          && el("plG").innerHTML === "", "a shot without footage says so while the edit plays - nothing stands in for it");
    await fire(el("track"), "click", { target: foot()[0], clientX: 0.5 * pps });
    check(Math.abs(voice().currentTime - 0.5) < 0.01 && el("sideShot").hidden && !foot()[0].classList.contains("sel"), "a click on the timeline while it plays moves the play there (no shot is picked)");
    await frame();
    await fire(el("playB"), "click");
    check(voice().paused && el("pHead").hidden === true && el("playT").textContent === en["ed.play.play"] && !el("playB").classList.contains("on") && !el("sideShot").hidden
          && foot()[0].classList.contains("sel") && has("pvBox", `<video src="/api/editor/${SLUG}/clip/1?v=`) && !lanes().some(c => c.classList.contains("now")) && frames.length === 0,
          "Pause lands on its shot: the shot is picked, its clip and its note box are right there");
    await fire(document, "keydown", { key: " ", target: el("track") });
    check(audios.length === 2 && Math.abs(voice().currentTime - 0.5) < 0.01 && !voice().paused && el("playT").textContent === en["ed.play.pause"],
          "Space plays on from where it paused");
    const typing = Object.assign(new El("textarea"), { value: "a note" });
    await fire(document, "keydown", { key: " ", target: typing });
    check(!voice().paused && audios.length === 2, "Space typed into a note never stops the play");
    await frame(9.99);
    check(voice().paused && el("playT").textContent === en["ed.play.play"] && el("playTime").textContent === "0:00 / 0:10" && el("pHead").hidden === true
          && has("pvBox", en["ed.card.editing"]) && el("sideShot").hidden, "at the end of the voice-over the play stops and the next Play starts over");
    await fire(el("track"), "click", { target: foot()[4] });
    check(has("pvBox", en["ed.pv.none"]) && !has("pvBox", "<video") && has("ssInfo", en["ed.src.none"]), "a shot without footage: the preview says so and shows nothing in its place");
    // ---- the member's own picture / clip on that shot
    check(el("ownBox").hidden === false && el("ownOn").hidden === true && el("ownMsg").textContent === "", "... and its panel offers the member's own picture or clip for it");
    el("ownFile").files = [{ name: "my clip.mov", size: 5 * 1048576, type: "video/quicktime" }];
    el("ownStart").value = "2.5";
    let nOwn = calls.length;
    await fire(el("ownFile"), "change");
    const ow = calls.slice(nOwn).find(c => c.url === `/api/editor/${SLUG}/shot/5/own`);
    check(ow && ow.opt.method === "POST" && ow.opt.headers["X-Studio"] === "1" && !ow.opt.headers["Content-Type"]
          && JSON.stringify(ow.opt.body.rows) === JSON.stringify([["file", "(file)"], ["start", "2.5"]])
          && calls[calls.length - 1].url.startsWith(`/api/editor/${SLUG}/timeline`) && el("ownMsg").textContent === "" && el("ownFile").value === "",
          "a dropped file goes to that shot's own route with the page's header and the start second - then the timeline is read again");
    ownFail = { error: "own_short", why: { have: 1, need: 2.4 } };
    el("ownFile").files = [{ name: "tiny.mp4", size: 1000, type: "video/mp4" }];
    await fire(el("ownFile"), "change");
    const sec1 = v => I18N.unit(v, "second", { display: "narrow", digits: 1 });
    check(el("ownMsg").textContent === en["ed.own.err.short"].replace("{have}", sec1(1)).replace("{need}", sec1(2.4)) && !said.length,
          "a clip too short for its shot: the panel says how long it must be (no error box)");
    ownFail = null;
    nOwn = calls.length;
    el("ownFile").files = [{ name: "huge.png", size: 26 * 1048576, type: "image/png" }];
    await fire(el("ownFile"), "change");
    check(calls.length === nOwn && el("ownMsg").textContent === en["ed.own.err.big"], "a file over the limit is never sent");
    const keep5 = JSON.stringify(T[0].shots[4]);
    Object.assign(T[0].shots[4], { own: true, kind: "video", v: "own-1", source: { title: "your own file: my clip.mov", channel: "", licence: "your own file", platform: "own", url: "" } });
    await poll(); await tick();
    check(el("ownOn").hidden === false && has("ssInfo", en["ed.own.on"].replace("{name}", "my clip.mov"))
          && !has("ssInfo", en["ed.src.no_licence"]) && foot()[4].classList.contains("own"), "a shot that holds the member's own file says so, in its panel and on its block");
    nOwn = calls.length;
    await fire(el("ownOut"), "click");
    const oc = calls.slice(nOwn).find(c => c.url === `/api/editor/${SLUG}/shot/5/own/clear`);
    check(oc && oc.opt.method === "POST" && oc.opt.headers["X-Studio"] === "1" && oc.opt.body === "{}", "Take it out posts the clear");
    T[0].shots[4] = JSON.parse(keep5);
    await poll(); await tick();
    await fire(el("track"), "click", { target: foot()[2] });
    const gfx = el("ownBox").hidden === true;
    await fire(el("track"), "click", { target: foot()[4] });
    check(gfx && el("ownBox").hidden === false && has("ssInfo", en["ed.src.none"]) && el("ownMsg").textContent === "",
          "a full-screen graphic takes no footage: no drop zone on it - and what was said about one shot's file is gone on another");
    // ---- a one-tap note
    const chip = Object.assign(new El("button"), { parentNode: el("noteChips") });
    chip.dataset.chip = "wrong_subject";
    el("noteText").value = "  closer to the ice ";
    n0 = calls.length; slow = new Promise(r => { free = r; });
    poll(); await tick();                                    // (a look is under way, the studio is slow ...)
    step = 1;                                                // (meanwhile the footage of shot 5 arrived)
    await fire(el("noteChips"), "click", { target: chip });
    const mid = looks(n0);
    slow = null; free(); await tick();
    check(mid === "timeline,note" && looks(n0) === "timeline,note,timeline",
          `a note saved while a look is under way: one more look right after it (${looks(n0)})`);
    const note = calls.find(c => c.url === `/api/editor/${SLUG}/note`);
    check(note && note.opt.method === "POST" && note.opt.headers["X-Studio"] === "1" && note.opt.headers["Content-Type"] === "application/json"
          && JSON.stringify(JSON.parse(note.opt.body)) === JSON.stringify({ shot: "5", text: "closer to the ice", chips: ["wrong_subject"] }) && el("noteText").value === "",
          "one tap on a chip saves the note (the shot, the typed words, the chip) with the X-Studio header");
    check(el("pill").textContent === en["ed.pill.saved"], "the pill says Saved");
    check(foot().length === 5 && foot()[4].className.includes("k-video") && foot()[4].classList.contains("fresh") && foot()[0].dataset.loaded === "1" && foot()[4].dataset.thumb.includes("/thumb/5?v="),
          "footage that arrives fills in ITS block only (the others keep their loaded pictures)");
    check(el("go").disabled === false && el("go").title === "" && el("go").textContent === en["ed.go.render"], "every shot has footage and no note is open: ONE button, Render my video, is on");
    // ---- the other way first: approve only, then the sentence for Claude
    await fire(document, "keydown", { key: "Escape" });
    check(el("sideShot").hidden && has("pvBox", en["ed.card.ready"]) && has("pvBox", en["ed.card.ready_sub"]) && has("pvBox", `data-act="approve">${en["ed.go.approve"]}<`)
          && el("progWhy").textContent === en["ed.prog.ready"], "Esc goes back to the checklist; the preview says the timeline is ready - Render, or approve only and let Claude finish it");
    check(has("pvBox", `href="/#vids:${SLUG}&focus=video:${SLUG}"`) && has("pvBox", en["ed.card.other_ways"]) && !/api\/cloud/.test(el("pvBox").innerHTML),
          "... with the other ways to render one click away (a rented GPU, a Premiere / CapCut project): HOME's own boxes - the window itself never starts a paid render");
    check(T[1].counts.unfree >= 1 && T[1].counts.unfree <= T[1].counts.need && has("pvCap", `<span class="warn">${en["ed.cap.rights"].replace("{n}", String(T[1].counts.unfree)).replace("{all}", String(T[1].counts.need))}</span>`),
          "ready: the window says itself how many shots use footage with no free licence, and what that can mean - before the render, not only in Claude's report");
    // ---- CapCut / Premiere Pro from the window (2026-12-01): HOME's own Fast export, in a box of its own under the preview
    const fxGets = () => calls.filter(c => c.url.split("?")[0] === "/api/fastexport" && !c.opt.method);
    const fxPosts = () => calls.filter(c => c.url === "/api/fastexport" && c.opt.method === "POST");
    const fxClick = k => { const b = Object.assign(new El("button"), { parentNode: el("fxBox") }); b.dataset.fx = k; return fire(el("fxBox"), "click", { target: b }); };
    const pvSets = el("pvBox").sets;
    check(el("fxBox").hidden === false && fxGets().length === 1 && fxGets()[0].url === `/api/fastexport?slug=${SLUG}` && has("fxBox", en["ed.fx.title"])
          && has("fxBox", en["ed.fx.why"]) && WHY.every(w => has("fxBox", `<li dir="auto">${w}</li>`)) && !has("fxBox", 'data-fx="capcut"') && !has("pvBox", "fastexport"),
          "a ready timeline: the window asks HOME's Fast export whether it can run here and shows its why-not lines (HOME hides them) - in a box of its own under the preview");
    const MAKE = `make my video ${SLUG}`, fxAt = s => el("fxBox").innerHTML.indexOf(s);
    const CLAUDE_LINE = `<p>${en["ed.fx.claude"]}</p><div class="cmd"><code>${MAKE}</code><button type="button" class="ghost sm" data-copy="${MAKE}">${en["common.copy"]}</button></div>`;
    check(T[1].say.make === MAKE && has("fxBox", CLAUDE_LINE) && fxAt(en["ed.fx.why"]) < fxAt(WHY[0]) && fxAt(WHY[0]) < fxAt(WHY[1]) && fxAt(WHY[1]) < fxAt(CLAUDE_LINE),
          "... and under them who does those steps - Claude, in the chat - with the timeline's own sentence and the cards' Copy (the page never passes "
          + "--auto-sound: a line that says to use it is Claude's step, never the member's)");
    const fxCopy = Object.assign(new El("button"), { parentNode: el("fxBox") });
    fxCopy.dataset.copy = (el("fxBox").innerHTML.match(/data-copy="([^"]*)"/) || [])[1];
    const nCopied = copied.length;
    await fire(el("fxBox"), "click", { target: fxCopy });   // (the box's own handler first: not one of its buttons - it starts nothing)
    const fxQuietCopy = copied.length === nCopied && fxPosts().length === 0 && !said.length;
    await fire(el("vWork"), "click", { target: fxCopy });   // (... then the window's own Copy: #fxBox sits inside #vWork)
    check(fxQuietCopy && copied.length === nCopied + 1 && copied[nCopied] === MAKE, "its Copy copies that sentence - the window's own Copy; the box starts nothing for it");
    let skew = 0;                                            // (the box looks again every 20 s: the test moves the clock instead of waiting)
    const realNow = Date.now, timers = [], realST = global.setTimeout;
    Date.now = () => realNow() + skew;
    global.setTimeout = (fn, ms, ...a) => (ms === 2000 ? (timers.push(fn), 0) : realST(fn, ms, ...a));   // (the 2-s looks while it builds: run by hand)
    fxAns = { state: "none", ready: true, why: [], estimate: { fast_min: 11.6, normal_min: 25.2 }, sfx: true };
    await poll(); await tick();
    const fxQuiet = fxGets().length === 1;
    skew += 21000;
    await poll(); await tick();
    check(fxQuiet && fxGets().length === 2 && has("fxBox", `data-fx="capcut" title="${en["idx.fx.capcut_button_title"]}">${en["ed.fx.capcut"]}</button>`)
          && has("fxBox", `data-fx="premiere"`) && has("fxBox", `>${en["ed.fx.premiere"]}</button>`) && has("fxBox", en["ed.fx.sub"])
          && has("fxBox", en["idx.fx.estimate_html"].replace("{fast}", "12").replace("{normal}", "25")) && has("fxBox", en["idx.fx.capcut_note"])
          && has("fxBox", en["ed.fx.locked"]) && el("pvBox").sets === pvSets,
          "20 s later it looks again - now it can run: Open this timeline in CapCut / in Premiere Pro, HOME's estimate on this PC (an export of minutes, "
          + "not an instant open) and CapCut's conditions (closed, a project of your own, not encrypted)");
    fxPost = [200, { state: "building", pct: 1, detail: "starting", editor: "capcut", pid: 4242 }];
    fxAns = Object.assign({}, fxAns, { state: "building", pct: 45, detail: "rendering the graphics", editor: "capcut", pid: 4242 });
    await fxClick("capcut");
    check(fxPosts().length === 1 && JSON.stringify(JSON.parse(fxPosts()[0].opt.body)) === JSON.stringify({ slug: SLUG, editor: "capcut" })
          && fxPosts()[0].opt.headers["Content-Type"] === "application/json" && has("fxBox", en["idx.fx.title_capcut"]) && has("fxBox", 'class="fxbar"')
          && has("fxBox", en["ed.fx.building_capcut"].replace("{what}", "\u2068Starting\u2069").replace("{pct}", "1")) && timers.length === 1 && el("pvBox").sets === pvSets,
          "Open this timeline in CapCut posts HOME's Fast export {slug, editor: capcut}: the box says it builds by itself, the next look is in 2 s - the preview is never redrawn for it");
    timers.shift()(); await tick();
    check(fxGets().length === 3 && has("fxBox", "\u2068Rendering the graphics\u2069 - 45%") && has("fxBox", "width:45%") && timers.length === 1,
          "while it builds the box looks every 2 s: the server's own step and its %");
    fxAns = { state: "ready", editor: "capcut", pct: 100, name: "Why harbours freeze (fast)", plain: [], folder: "C:/kit", stale: false, built: "2026-12-01 01:10",
              ready: true, why: [], estimate: { fast_min: 11.6, normal_min: 25.2 }, sfx: true };
    timers.shift()(); await tick();
    check(has("fxBox", en["idx.fx.done_title_capcut"]) && has("fxBox", "\u2068Why harbours freeze (fast)\u2069") && has("fxBox", 'data-fx="show"') && has("fxBox", 'data-fx="premiere"')
          && timers.length === 0, "ready: CapCut -> Projects -> the project's name, Open the folder (Premiere Pro one click away too) - and no more looks every 2 s");
    await fxClick("show");
    const fxShows = calls.filter(c => c.url === "/api/fastexport/show");
    check(fxShows.length === 1 && fxShows[0].opt.method === "POST" && JSON.parse(fxShows[0].opt.body).slug === SLUG && !said.length, "Open the folder asks HOME's own route to open it on this PC");
    const GATE = "Your studio needs its latest update (paused since 28 November). Tell Claude: update - your own changes are kept.";
    fxPost = [423, { error: GATE, update: { state: "stopped" }, state: { state: "error", error: GATE, refused: true } }];
    await fxClick("premiere");
    const gateShown = has("fxBox", `<p class="fxe" dir="auto">${GATE}</p>`) && has("fxBox", "Why harbours freeze (fast)") && has("fxBox", 'data-fx="premiere"') && !said.length && timers.length === 0;
    skew += 21000;
    await poll(); await tick();
    check(gateShown && fxPosts().length === 2 && JSON.parse(fxPosts()[1].opt.body).editor === "premiere" && fxGets().length === 5 && has("fxBox", GATE),
          "a 423 (the 48-hour update rule): the box says the server's own plain words next to what it had - and they stay when it looks again (the server keeps no refusal)");
    const STOPPED_FX = "the graphics render stopped (see fast.log)";
    fxAns = { state: "error", editor: "premiere", error: STOPPED_FX, ready: false, why: [WHY[1]], estimate: { fast_min: 11.6, normal_min: 25.2 }, sfx: true };
    skew += 21000;
    await poll(); await tick();
    check(fxGets().length === 6 && has("fxBox", `<p class="fxe" dir="auto">${STOPPED_FX}</p>`) && has("fxBox", `<li dir="auto">${WHY[1]}</li>`) && has("fxBox", CLAUDE_LINE)
          && fxAt(`<li dir="auto">${WHY[1]}</li>`) < fxAt(CLAUDE_LINE) && !has("fxBox", GATE) && !has("fxBox", "data-fx=") && timers.length === 0,
          "an export that stopped and cannot run again yet: its own words, the why-not lines and under them the same sentence for Claude - no button");
    Date.now = realNow;
    step = 2;
    const act = name => { const a = Object.assign(new El("button"), { parentNode: el("vWork") }); a.dataset.act = name; return a; };
    await fire(el("vWork"), "click", { target: act("approve") });
    const ap = calls.find(c => c.url === `/api/editor/${SLUG}/approve`);
    check(ap && ap.opt.headers["X-Studio"] === "1" && JSON.stringify(JSON.parse(ap.opt.body)) === '{"on":true}', "Approve the timeline posts the approval");
    check(el("go").textContent === en["ed.go.render"] && !el("go").disabled && has("pvBox", `<code>render my video ${SLUG}</code>`) && has("pvBox", 'data-act="unapprove"')
          && has("pvBox", en["ed.card.approved_sub"]) && steps[2].classList.contains("on") && steps[1].classList.contains("done"),
          "approved: step 3 - Render my video stays the button, next to the sentence for Claude with its Copy and a way to take the approval back");
    const cp = Object.assign(new El("button"), { parentNode: el("vWork") }); cp.dataset.copy = `render my video ${SLUG}`;
    const nCopy = copied.length;                             // (the CapCut / Premiere Pro box's own Copy was pressed before)
    await fire(el("vWork"), "click", { target: cp });
    check(copied.length === nCopy + 1 && copied[nCopy] === `render my video ${SLUG}`, "its Copy button copies that sentence");
    // ---- the Render button: asked once, then the studio renders by itself
    answers.push(false);
    await fire(el("go"), "click");
    check(asked.length === 1 && asked[0][0] === en["ed.render.ask"] + "\n\n" + en["ed.render.sound_designed"] && asked[0][1].ok === en["ed.render.yes"] && asked[0][1].cancel === en["common.cancel"]
          && !calls.some(c => c.url.endsWith("/render")), "Render my video asks first, in the page's own box, and says which sound the video gets (here: the one Claude designed) - 'Not now' starts nothing");
    step = 3;
    await fire(el("go"), "click");
    const rd = calls.find(c => c.url === `/api/editor/${SLUG}/render`);
    check(rd && rd.opt.method === "POST" && rd.opt.headers["X-Studio"] === "1" && rd.opt.body === "{}", "a yes posts the render (the page's own header, nothing else in it)");
    check(el("go").textContent === en["ed.go.rendering"] && el("go").disabled && el("go").title === en["ed.why.rendering"] && has("pvBox", en["ed.card.rendering"])
          && has("pvBox", en["ed.rstep.sound"]) && !has("pvBox", "{step}") && !has("pvBox", "<code>"),
          "then the window says it renders by itself, with the step it is at - no sentence to type");
    check(el("fxBox").hidden === true, "while it renders there is no CapCut / Premiere Pro box (a Fast export refuses a render in progress)");
    step = 4;
    await poll(); await tick();
    check(has("pvBox", en["ed.card.render_stopped"]) && has("pvBox", `<code>render my video ${SLUG}</code>`) && el("go").textContent === en["ed.go.render"] && !el("go").disabled,
          "a render that stopped: nothing lost, Render my video carries on - or the sentence for Claude");
    answers.push(false);
    await fire(el("go"), "click");
    check(asked.length === 3 && asked[2][0] === en["ed.render.ask"] + "\n\n" + en["ed.render.sound_auto"] && calls.filter(c => c.url.endsWith("/render")).length === 1,
          "no sound designed for this edit yet: the box says the sound effects will be automatic, and how to get them placed by hand instead");
    step = 7;
    await poll(); await tick();
    check(has("pvBox", en["ed.card.render_check"]) && has("pvBox", en["ed.card.render_check_sub"].replace(/'/g, "&#39;")) && has("pvBox", `<code>render my video ${SLUG}</code>`) && !has("pvBox", en["ed.card.render_stopped_sub"]),
          "a video the tool's last check held back: the window says another press will not fix it, and gives the sentence for Claude");
    step = 5;
    await poll(); await tick();
    check(el("go").hidden && el("post").hidden === false && el("dl").hidden === false && el("dl").href.startsWith(`/api/editor/${SLUG}/video?v=`)
          && el("dl").attrs.download === SLUG + ".mp4" && el("post").href === "/#post:" + encodeURI(`${SLUG}/out/${SLUG}_sd.mp4`) && has("pvBox", `<video src="/api/editor/${SLUG}/video?v=`),
          "finished: the video plays in the preview, with Download and Post on YouTube");
    check(has("pvCap", en["ed.done.note_sound"]) && has("pvCap", en["ed.done.note_qc"]) && !has("pvCap", en["ed.done.note_auto"]), "... and it says so when the sound pass did not finish or the automatic check flagged frames");
    step = 6;
    await poll(); await tick();
    check(has("pvCap", en["ed.done.note_auto"]) && has("pvCap", `<code>design the sound of my video ${SLUG}</code>`) && has("pvCap", `data-copy="design the sound of my video ${SLUG}"`)
          && !has("pvCap", en["ed.done.note_sound"]), "a video finished with the automatic sound says so, with the sentence that gets Claude's hand-placed sound");
    step = 5;
    await poll(); await tick();
    // ---- a finished video: HOME's finished-video exports instead (the video = exactly <slug>/out/<file>.mp4 - Fast export refuses a rendered one)
    const vFin = `${SLUG}/out/${SLUG}_sd.mp4`, vQ = encodeURIComponent(vFin);
    const finCalls = (ed, m) => calls.filter(c => c.url.split("?")[0] === `/api/${ed}` && (m ? c.opt.method === m : !c.opt.method));
    check(!el("fxBox").hidden && has("fxBox", en["ed.fx.done_title"]) && has("fxBox", en["ed.fx.done_sub"]) && has("fxBox", `>${en["idx.cc.button"]}</button>`)
          && has("fxBox", `>${en["idx.pp.button"]}</button>`) && !has("fxBox", en["ed.fx.capcut"]) && finCalls("capcut").some(c => c.url === `/api/capcut?video=${vQ}`)
          && finCalls("premiere").some(c => c.url === `/api/premiere?video=${vQ}`),
          "a finished video: the box offers HOME's finished-video exports instead (Open in CapCut, Download for Premiere Pro) - for that very file");
    finPost.capcut = [200, { state: "building", pct: 1, detail: "starting", t: 1 }];
    fin.capcut = { state: "ready", pct: 100, name: "Why harbours freeze", existing: false, plain: [] };
    await fxClick("cc");
    const ccp = finCalls("capcut", "POST");
    check(ccp.length === 1 && JSON.stringify(JSON.parse(ccp[0].opt.body)) === JSON.stringify({ video: vFin, again: false })
          && has("fxBox", `disabled>${en["idx.cc.making"].replace("{pct}", "1")}</button>`) && timers.length === 1,
          "Open in CapCut posts /api/capcut with the finished video's own path; the box follows it");
    timers.shift()(); await tick();
    check(has("fxBox", en["idx.cc.ready_done_html"].replace("{name}", "\u2068Why harbours freeze\u2069")) && has("fxBox", 'data-fx="cc_show"') && has("fxBox", 'data-fx="cc_again"')
          && timers.length === 0, "... then says which CapCut project it is, with Open the folder and Make another copy");
    finPost.premiere = [200, { state: "ready", pct: 100, mb: 812, plain: [] }];
    await fxClick("pp");
    const ppp = finCalls("premiere", "POST");
    check(ppp.length === 1 && JSON.stringify(JSON.parse(ppp[0].opt.body)) === JSON.stringify({ video: vFin }) && has("fxBox", `href="/api/premiere/zip?video=${vQ}" download>`)
          && has("fxBox", en["idx.fx.download_mb"].replace("{mb}", "812")) && has("fxBox", en["idx.pp.unzip_html"]) && !calls.some(c => c.url.startsWith("/api/premiere/zip")),
          "Download for Premiere Pro posts /api/premiere with the same video - ready: the zip is a link (nothing downloads by itself) and how to open it");
    const keepPost = T[5].video.post;
    T[5].video.post = `${SLUG}/out/old/${SLUG}.mp4`;
    await poll(); await tick();
    const deepNone = el("fxBox").hidden === true;
    T[5].video.post = keepPost;
    await poll(); await tick();
    check(deepNone && !el("fxBox").hidden && !calls.some(c => c.url.includes(encodeURIComponent(`${SLUG}/out/old/`))),
          "a finished video that is not exactly <slug>/out/<file>.mp4 gets no export box (HOME's routes would refuse it)");
    global.setTimeout = realST;
    await fire(el("notesBtn"), "click");
    check(!el("drawer").hidden && has("drawerList", en["ed.note.done"]) && has("drawerList", "Claude: ") && el("drawerTell").hidden, "For Claude: every note, the done ones ticked with what Claude changed");
    // ---- a new video: the small form, HOME's own endpoint
    const row = Object.assign(new El("button"), { parentNode: el("pickList") });
    row.dataset.slug = "";
    await fire(el("pickList"), "click", { target: row });
    check(!el("vNew").hidden && el("vWork").hidden && location.hash === "#new" && steps[0].classList.contains("on") && el("go").textContent === en["idx.common.send_to_claude"]
          && el("go").disabled && el("nWhy").textContent === en["ed.new.why_audio"], "New video: step 1, the button is Send to Claude (off until the form is complete, with the reason)");
    const sh = el("styles").innerHTML;
    check(sh.indexOf("My &lt;own&gt; style") >= 0 && sh.indexOf("My &lt;own&gt; style") < sh.indexOf("Documentary") && sh.includes("Cinematic documentaries") && sh.includes(en["idx.common.your_style_badge"])
          && sh.includes('class="sc on" data-style="documentary"'), "the style picker: the member's own styles first, then the catalog, one line of niche each - the style of their newest video is picked to begin with");
    check(boxes.some(x => x[0] === "SmartFinder" && x[1] === "style" && x[2] === "documentary"), "the style picked to begin with reaches HOME's niche box (more photos only where the style allows it)");
    check(el("nRules").value === "No captions.", "Your rules: what the member wrote on HOME is already in the window's box (HOME's own storage key)");
    el("nRules").value = "";
    await fire(el("nRules"), "input");
    const offR = el("nRulesOn").hidden === true && el("nMoreOn").hidden === true && store.yta_rules_cat === "";
    el("nRules").value = " No stock. ";
    await fire(el("nRules"), "input");
    check(offR && el("nRulesOn").hidden === false && el("nMoreOn").hidden === false && store.yta_rules_cat === "No stock.",
          "rules typed here are saved for HOME too, and the closed More choices line says they are on - empty rules say nothing");
    el("file").files = [{ name: "my voice.mp3", size: 1234567 }];
    await fire(el("file"), "change");
    check(el("picked").textContent.includes("my voice.mp3") && el("nTitle").value === "my voice" && el("nWhy").textContent === en["ed.new.ready"] && !el("go").disabled, "a dropped voice-over is named, and gives the title its start: a voice-over + a style = ready");
    await tick();
    check(boxes.some(x => x[1] === "duration" && x[2] === "my voice.mp3") && lastSet()[2] === "cat" && lastSet()[3] === 95,
          "the sound-effects box gets the voice-over's real length (its honest extra time), as on HOME");
    await fire(el("mScript"), "click");
    check(voices.length === 1 && JSON.stringify(voices[0].skip) === '["auto","own"]' && voices[0].preferMine === true && !el("boxScript").hidden && el("boxAudio").hidden,
          "I have a script: the studio's own voice picker fills the voice list (My voices first)");
    const nAud = audios.length;
    await fire(el("nHear"), "click");
    const smp = audios[audios.length - 1];
    const heard = audios.length === nAud + 1 && smp.src === "/api/voices/sample?voice=en-US-AndrewNeural" && smp.paused === false && el("nHear").textContent === en["ed.new.hear_wait"];
    smp.on.playing();
    const playing = el("nHear").textContent === en["ed.new.hear_stop"];
    await fire(el("nHear"), "click");
    const stopped = smp.paused === true && el("nHear").textContent === en["ed.new.hear"];
    await fire(el("nHear"), "click");
    audios[audios.length - 1].on.error();
    check(heard && playing && stopped && el("nHearMsg").textContent === en["ed.new.hear_none"] && el("nHear").textContent === en["ed.new.hear"],
          "Hear this voice plays the picked voice's sample (a second press stops it); a voice with no sample says so in plain words");
    el("nScript").value = "A script about a frozen harbour, long enough to count as one.";
    el("nTitle").value = " Frozen harbour ";
    await fire(el("nScript"), "input");
    const card = new El("button"); card.className = "sc"; card.dataset.style = "my_style"; card.parentNode = el("styles"); cards.push(card);
    await fire(el("styles"), "click", { target: card });
    check(el("go").disabled === false && el("nWhy").textContent === en["ed.new.ready"] && card.classList.contains("on") && el("wc").textContent.includes("12 words"), "script + voice + style: ready to send");
    check(boxes.filter(x => x[1] === "style").pop()[2] === "my_style" && lastSet()[3] === null, "a new style reaches the niche box; a script too short to time gives the sound box no number");
    el("nChannel").value = " Deep Earth ";
    await fire(el("go"), "click");
    const up = calls.find(c => c.url === "/api/upload");
    check(up && up.opt.method === "POST" && JSON.stringify(up.opt.body.rows) === JSON.stringify([["style", "my_style"], ["format", "long"], ["title", "Frozen harbour"], ["channel", "Deep Earth"], ["auto", "on"],
          ["rules", "No stock."], ["script", "A script about a frozen harbour, long enough to count as one."], ["voice", "en-US-AndrewNeural"],
          ["sfx", "on"], ["ai_broll", "0"], ["effort", "full"], ["niche", "ice harbours"]]) && !up.opt.headers,
          "Send to Claude posts HOME's /api/upload with HOME's fields (style, format, title, channel, auto, rules, script, voice), then each of HOME's boxes adds its own: sound effects, AI images, effort, niche");
    check(JSON.stringify(boxes.filter(x => x[1] === "add")) === JSON.stringify([["SfxPick", "add", "cat"], ["AiBroll", "add", "cat"], ["EffortPick", "add", "cat"], ["SmartFinder", "add", "cat"]]),
          "... each box asked once, under HOME's own form key");
    check(!el("vWork").hidden && location.hash === "#" + DATA.new_slug && has("pvBox", `<code>make my video ${DATA.new_slug}</code>`) && has("pvBox", "data-copy=") && has("pvBox", en["ed.card.waiting"])
          && el("lFoot").children.length === 0 && el("tlEmpty").hidden === false, "then step 2 of the new request: the exact sentence to type to Claude with a Copy button - and an empty timeline, nothing made up");
    check(!said.length, "no error box was shown on the way" + (said.length ? ": " + said.join(" | ") : ""));
    // ---- three ways to a style: the Reaper builds it (no style to pick), pick one, clone one from a channel
    const row2 = Object.assign(new El("button"), { parentNode: el("pickList") });
    row2.dataset.slug = "";
    await fire(el("pickList"), "click", { target: row2 });
    const way = k => { const x = Object.assign(new El("button"), { parentNode: el("ways") }); x.className = "way"; x.dataset.way = k; return fire(el("ways"), "click", { target: x }); };
    check(calls.some(c => c.url === "/api/flags") && el("wReaper").hidden === false && el("boxReaper").hidden === true && el("boxClone").hidden === true && el("styles").hidden === false,
          "step 1 offers three ways to a style; with a style already picked (their newest video's) it starts on Pick a style");
    await way("reaper");
    await fire(el("mScript"), "click");
    el("nScript").value = "A script about a frozen harbour, long enough to count as one.";
    el("nTitle").value = "No style";
    el("rChan").value = " @mychannel ";
    el("rRefs").value = "https://www.youtube.com/@one, https://www.youtube.com/@two";
    await fire(el("nScript"), "input");
    check(el("boxReaper").hidden === false && el("styles").hidden === true && el("styleSub").hidden === true && el("go").disabled === false && el("nWhy").textContent === en["ed.new.ready"]
          && boxes.filter(x => x[1] === "style").pop()[2] === null, "Let the Reaper build my style: no style to pick - a script (or a voice-over) is enough to send");
    const nUp = calls.filter(c => c.url === "/api/upload").length;
    await fire(el("go"), "click");
    const up2 = calls.filter(c => c.url === "/api/upload").pop();
    const rows2 = up2 ? up2.opt.body.rows : [];
    check(calls.filter(c => c.url === "/api/upload").length === nUp + 1 && !rows2.some(r => r[0] === "style")
          && JSON.stringify(rows2.slice(0, 2)) === JSON.stringify([["my_channel", "@mychannel"], ["niche_refs", "https://www.youtube.com/@one\nhttps://www.youtube.com/@two"]])
          && rows2.some(r => r[0] === "script") && rows2.some(r => r[0] === "rules"),
          "... and the request goes out with NO style (the Reaper builds it, as HOME sends it), with their own channel and the channels to learn from");
    await fire(el("pickList"), "click", { target: row2 });
    await way("clone");
    check(el("boxClone").hidden === false && el("styles").hidden === true && el("go").textContent === en["ed.new.clone_copy"] && el("go").disabled === true
          && el("nWhy").textContent === en["ed.new.why_clone"] && el("cSay").hidden === true, "Clone a style from a channel: it asks for a link first");
    el("cLink").value = "not a link";
    await fire(el("cLink"), "input");
    const badLink = el("go").disabled === true && el("cSay").hidden === true;
    el("cLink").value = " https://www.youtube.com/@SomeChannel ";
    await fire(el("cLink"), "input");
    const nCp = copied.length, nUp2 = calls.filter(c => c.url === "/api/upload").length;
    await fire(el("go"), "click");
    check(badLink && el("go").disabled === false && has("cSay", "<code>reap the style of this channel https://www.youtube.com/@SomeChannel</code>")
          && copied.length === nCp + 1 && copied[copied.length - 1] === "reap the style of this channel https://www.youtube.com/@SomeChannel"
          && calls.filter(c => c.url === "/api/upload").length === nUp2 && !calls.some(c => c.url.startsWith("/api/reaper")),
          "a YouTube link writes the sentence for Claude; the button copies it - the window sends no video request and no reap request itself");
    await way("pick");
    check(el("boxClone").hidden === true && el("boxReaper").hidden === true && el("styles").hidden === false && el("go").textContent === en["idx.common.send_to_claude"],
          "Pick a style brings the styles back");
    // ---- Settings
    I18N.langs = [{ code: "en", name: "English" }, { code: "fr", name: "Français" }]; I18N.lang = "en"; let langSet = null; I18N.set = c => { langSet = c; };
    await fire(el("setB"), "click");
    const openSet = el("setDr").hidden === false && el("setB").attrs["aria-expanded"] === "true" && el("setLang").innerHTML.includes('<option value="fr">Français</option>')
      && el("setLang").innerHTML.includes('<option value="en" selected>English</option>');
    el("setLang").value = "fr";
    await fire(el("setLang"), "change");
    const scOff = el("setSc").hidden === false && el("scSay").textContent === en["ed.set.sc_off"] && el("scB").textContent === en["ed.set.sc_add"] && el("scErr").hidden === true;
    await fire(el("scB"), "click");
    const scPut = calls.some(c => c.url === "/api/editor/shortcut" && c.opt.method === "POST" && JSON.parse(c.opt.body).on === true)
      && el("scSay").textContent === en["ed.set.sc_on"] && el("scB").textContent === en["ed.set.sc_remove"];
    scFail = true;
    await fire(el("scB"), "click");
    const scNo = el("scErr").hidden === false && el("scErr").textContent === en["ed.set.sc_err"] && el("scB").textContent === en["ed.set.sc_remove"];
    scFail = false;
    await fire(el("scB"), "click");
    const scGone = calls.filter(c => c.url === "/api/editor/shortcut" && c.opt.method === "POST").map(c => JSON.parse(c.opt.body).on).join() === "true,false,false"
      && el("scB").textContent === en["ed.set.sc_add"] && el("scErr").hidden === true;
    // (the window + the Niche window open by themselves when Claude starts - app/autostart.py; tools/autostart_selftest.py has the rest)
    const autoShown = el("setAuto").hidden === false && el("autoCk").checked === true && el("autoErr").hidden === true;
    el("autoCk").checked = false;
    await fire(el("autoCk"), "change");
    const autoOff = calls.some(c => c.url === "/api/editor/autostart" && c.opt.method === "POST" && JSON.parse(c.opt.body).on === false)
      && autoOn === false && el("autoCk").checked === false && el("autoErr").hidden === true;
    autoFail = true; el("autoCk").checked = true;
    await fire(el("autoCk"), "change");
    const autoNo = el("autoErr").hidden === false && el("autoErr").textContent === en["ed.set.auto_err"] && el("autoCk").checked === false && autoOn === false;
    autoFail = false;
    await fire(el("setX"), "click");
    check(openSet && langSet === "fr" && el("setDr").hidden === true, "Settings: the language list (the studio's own switch) - closed again with its X");
    check(scOff && scPut && scNo && scGone, "Settings: the Editor's desktop icon - one button puts it there, the same button takes it off; a refusal says so and changes nothing");
    check(autoShown && autoOff && autoNo, "Settings: the tick 'Open this window and the Niche window' (When Claude starts) shows the setting (on), unticking saves "
          + "off; a refusal says so and the tick goes back");
    scCan = false; autoCan = false;
    await fire(el("setB"), "click");
    check(el("setDr").hidden === false && el("setSc").hidden === true && el("setAuto").hidden === true,
          "a system with no desktop icon / no app window (Linux without a display): Settings shows no such rows");
    await fire(el("setX"), "click");
    scCan = true; autoCan = true;
    // ---- Claude shows a video in this open window (python -m app.editor open <slug> while it is open - app.editor show): no second window
    showAns = [200, { seq: 9000, slug: SLUG, age: 300 }];   // (asked before this window was there: its first look only notes the number)
    await poll(); await tick();
    const shFirst = el("vNew").hidden === false && el("vWork").hidden === true && calls.some(c => c.url === "/api/editor/show");
    el("nScript").value = "half a script";                  // (the member is typing a request here: the video waits)
    showAns = [200, { seq: 9001, slug: SLUG, age: 0 }];
    await poll(); await tick();
    const shWaits = el("vNew").hidden === false;
    el("nScript").value = "";
    const nSh = calls.length;
    await poll(); await tick();
    check(shFirst && shWaits && el("vWork").hidden === false && location.hash === "#" + SLUG && calls.slice(nSh).some(c => c.url.startsWith(`/api/editor/${SLUG}/timeline`)),
          "Claude shows a video here (app.editor open <slug> with this window open): a number from before the window is old news; a new one "
          + "opens that video - never while the member types a request, at once after");
  } catch (e) {
    check(false, "the page's script threw: " + String((e && e.stack) || e).slice(0, 700));
  }
  check(!missing.length, "the page asked for no text key that is missing" + (missing.length ? ": " + [...new Set(missing)].join(", ") : ""));
  console.log(JSON.stringify(out));
  process.exit(0);
})();
'''


try:
    # ================================================================================================ 1. the files
    print("1. the files")
    PY, API, HTML, JS = read("app", "editor.py"), read("app", "editor_api.py"), read("app", "static", "editor.html"), read("app", "static", "editor.js")
    ME = read("tools", "editor_selftest.py")
    ok(all(src.splitlines()[0].startswith("# " + NOTICE) for src in (PY, API, ME)) and JS.splitlines()[0].startswith("// " + NOTICE)
       and HTML.splitlines()[0].strip().lower() == "<!doctype html>" and HTML.splitlines()[1].startswith("<!-- " + NOTICE),
       "the licence notice is line 1 of the new .py / .js files, and line 2 of the page (line 1 stays <!doctype html>)")
    LIC = re.compile(r'"""\r?\nimport os as _yo, sys as _ys; [^\n]*\n(?:#[^\n]*\n)?from yta_license import require as _yta_require; _yta_require\(\)')
    ok(all(LIC.search(src) for src in (PY, API, ME)), "app/editor.py, app/editor_api.py and this test run the licence check right after their docstring")
    head = HTML[:HTML.index("</head>")]
    scripts = re.findall(r"<script[^>]*>", head)
    ok(len(scripts) >= 2 and 'src="/static/i18n.js"' in scripts[0] and 'src="/static/focus.js"' in scripts[1],
       "the page loads i18n.js as the first script of its head, focus.js right after it (the rule of every page of the studio)")
    ok("<nav" not in HTML and 'data-f="cat"' not in HTML and "tabs.js" not in HTML and "navmore.js" not in HTML,
       "the page has no tab bar of the main studio (its own window)")
    ok(all(f'src="/static/{s}"' in HTML for s in ("ask.js", "copytext.js", "editor.js", "restart.js")),
       "the page loads ask.js (say), copytext.js (Copy), its own script and the restart / update bar")
    NATIVE = re.compile(r"(?<![\w$.])(?:(?:window|self|globalThis|top|parent)\.)?(?:confirm|alert|prompt)\(")
    hits = [f"{n}:{i}" for n, src in (("editor.html", HTML), ("editor.js", JS)) for i, ln in enumerate(src.splitlines(), 1) if NATIVE.search(ln)]
    ok(not hits, "no confirm() / alert() / prompt() in the page or its script" + (f" - {hits}" if hits else ""))
    PHYS = re.compile(r"(?<![\w-])(margin-left|margin-right|padding-left|padding-right|border-left|border-right|left|right|float)\s*:"
                      r"|text-align\s*:\s*(left|right)|\.style\.(left|right)\b")
    phys = [m.group(0) for src in (HTML, JS) for m in PHYS.finditer(src)]
    ok(not phys and 'dir="ltr"' in HTML, "logical CSS only (no left / right for layout); the timeline itself runs left to right in every language"
       + (f" - {phys[:4]}" if phys else ""))
    css = re.sub(r":root\{[^}]*\}", "", HTML[HTML.index("<style>"):HTML.index("</style>")], count=1)     # (without the classic palette itself)
    bare = re.findall(r"var\(--(?:nd\d|nl\d|[a-z0-9]+-rgb|line2|glow|sun)\)", css)
    ok(not bare and ":root{--bg:#07080c;--panel:#10131b;" in HTML, "the night-only tokens (its greys, rgb parts, line2, glow) always carry their classic fallback"
       + (f" - {bare[:5]}" if bare else ""))
    INK = {"#fff", "#1b1400", "#04121f"}                              # (the ink on an accent colour, written as the other pages write it)
    loose = [h for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", css) if h.lower() not in INK]
    asfb = re.findall(r"var\(--[\w-]+,\s*(#[0-9a-fA-F]{3,8})\)", css)
    extra = sorted(set(h for h in loose if loose.count(h) > asfb.count(h)))
    ok(not extra, "every colour of the page is a token; a hex value stands only as a token's classic fallback" + (f" - {extra[:6]}" if extra else ""))
    man = json.loads(read("app", "static", "editor_manifest.json"))
    ok('rel="manifest" href="/static/editor_manifest.json"' in HTML and man.get("start_url") == "/editor" and man.get("scope") == "/editor"
       and man.get("display") == "standalone" and man.get("name") and man.get("short_name"),
       "the page links its web app manifest (start_url + scope /editor, standalone): Edge / Chrome offer Install")
    sizes = {}
    for ic in man.get("icons") or []:
        p = os.path.join(ROOT, "app", *ic["src"].lstrip("/").split("/"))            # /static/px/x.png is app/static/px/x.png
        if os.path.isfile(p):
            b = open(p, "rb").read(32)
            if b[:8] == b"\x89PNG\r\n\x1a\n":
                sizes[ic.get("sizes")] = struct.unpack(">II", b[16:24])
    ok(sizes.get("192x192") == (192, 192) and sizes.get("512x512") == (512, 512), f"the manifest's icons are real PNG files of 192 and 512 px ({sizes})")
    try:
        ign = subprocess.run(["git", "check-ignore", "--", "app/static/px/editor_192.png", "app/static/px/editor_512.png", "app/static/editor_manifest.json",
                              "app/static/editor.html", "app/static/editor.js", ".claude/skills/editor-window/SKILL.md"], cwd=ROOT,
                             capture_output=True, text=True, timeout=60)
        if ign.returncode in (0, 1):
            ok(not ign.stdout.strip(), "none of the window's files is git-ignored (a member's update brings them)" + (f" - {ign.stdout.split()}" if ign.stdout.strip() else ""))
    except (OSError, subprocess.SubprocessError):
        pass
    # ---- every text key of the page, in all 7 language files
    D = {c: json.loads(read("app", "static", "i18n", c + ".json")) for c in LANGS}
    FORMS = ("zero", "one", "two", "few", "many", "other")
    lit = set(re.findall(r"(?<![\w$.])(?:I18N\.)?(?:t|th|tn)\(\s*\"([a-z0-9_.-]+)\"", JS)) | set(re.findall(r'data-i18n(?:-[a-z-]+)?="([^"]+)"', HTML))
    dyn = set(re.findall(r"(?<![\w$.])(?:t|th|tn)\(\s*`([a-z0-9_.]+)\$\{", JS))
    has = lambda d, k: k in d or f"{k}.other" in d                                    # noqa: E731
    miss = {c: sorted(k for k in lit if not has(D[c], k)) for c in LANGS}
    ok(len(lit) > 100 and not any(miss.values()), f"every text key the page names ({len(lit)}) is in all 7 language files"
       + "".join(f" - {c}: {m[:4]}" for c, m in miss.items() if m))
    fam = {"ed.chip.": list(E.CHIPS), "ed.kind.": ["video", "photo", "graphic", "none"], "ed.pill.": ["waiting", "ready", "approved", "done"],
           "ed.err.": ["unknown", "offline", "empty", "long", "shot", "full", "busy", "note", "slug", "no_job", "not_ready", "render_busy", "render_start"],
           "ed.rstep.": list(E.RENDER_ON)}
    from studio import progress as P                           # noqa: E402
    fam["ed.pstep."] = list(P.KEYS)
    ok(dyn >= set(fam) and all(f"{p}{x}" in D[c] for c in LANGS for p, xs in fam.items() for x in xs),
       f"the keys the page builds (chips, shot kinds, the 7 named steps, the pill, the error codes) are in all 7 language files ({sorted(dyn)})")
    mine = [k for k in D["en"] if k.startswith("ed.")]
    plural = sorted({k.rsplit(".", 1)[0] for k in mine if k.rsplit(".", 1)[1] in FORMS})
    ok(bool(plural) and all(f"{b}.{f}" in D["ar"] for b in plural for f in FORMS) and all(f"{b}.one" in D[c] and f"{b}.other" in D[c] for b in plural for c in LANGS),
       f"its plural texts have both forms everywhere and all six in Arabic ({len(plural)})")
    par = lambda s: set(re.findall(r"\{(\w+)\}", s))                                  # noqa: E731
    bad = [f"{c}:{k}" for c in LANGS[1:] for k in mine if k.rsplit(".", 1)[1] not in FORMS and (k not in D[c] or par(D[c][k]) != par(D["en"][k]) or not D[c][k].strip())]
    ok(not bad, f"the {len(mine)} ed.* texts are translated in the 6 other languages with the same {{params}}" + (f" - {bad[:5]}" if bad else ""))
    same = [k for k in mine if all(D[c].get(k) == D["en"][k] for c in LANGS[1:]) and re.search(r"[A-Za-z]{4,}", re.sub(r"\{\w+\}|Editor|The Reaper|Zoom", "", D["en"][k]))]
    ok(not same, "no ed.* text is left in English in every language" + (f" - {same[:5]}" if same else ""))
    ok(all("Claude" in D[c][k] for c in LANGS for k in mine if "Claude" in D["en"].get(k, D["en"].get(k.rsplit(".", 1)[0] + ".other", ""))),
       "Claude keeps its name in every language")
    used = lit | {k for k in D["en"] if any(k.startswith(p) for p in dyn)}
    idle = [k for k in mine if k not in used and k.rsplit(".", 1)[0] not in used]
    ok(not idle, "every ed.* text is used by the page" + (f" - unused: {idle[:6]}" if idle else ""))
    INDEX_KEYS = set(re.findall(r'data-i18n(?:-html)?="([^"]+)"', read("app", "static", "index.html")))
    send = JS[JS.index("async function send()"):JS.index("// ----", JS.index("async function send()"))]
    fields = re.findall(r'fd\.append\("(\w+)"', send)
    ok('fetch("/api/upload", { method: "POST", body: fd })' in send and sorted(fields) == ["audio", "auto", "channel", "format", "my_channel", "niche_refs", "rules", "script", "style", "title", "voice"]
       and "/api/editor" not in send, f"the request form posts HOME's own /api/upload with HOME's field names, nothing else ({fields})")
    more_at = HTML.index('id="ways"')
    ok('data-way="reaper"' in HTML and 'data-way="pick"' in HTML and 'data-way="clone"' in HTML and HTML.index('id="boxReaper"') > more_at
       and 'id="rChan" maxlength="300"' in HTML and 'href="/#reap&focus=reap-link"' in HTML and "/api/reaper" not in JS and 'api("/api/flags")' in JS
       and all(k in INDEX_KEYS for k in ("idx.cat.reaper_opt_title", "idx.cat.my_chan_label", "idx.cat.reap_refs_label", "idx.cat.reap_note")),
       "step 1: three ways to a style - the Reaper builds it (HOME's own option and words, shown while the studio's switch is on), pick one, clone one "
       "(the full Video Reaper form one click away; the window itself sends no reap request)")
    places = read("app", "places.py")
    ok('id="setB"' in HTML and 'id="setDr"' in HTML and HTML.count('<div class="ftgbox"></div>') == 2
       and all(h in HTML for h in ('href="/#gemini&focus=gemini-key"', 'href="/#proxies&focus=proxy-add"', 'href="/ideation#voices&focus=voice-add"', 'href="/#cloudkeys&focus=cloud-key"', 'href="/#ri"'))
       and all(w in places for w in ('"gemini", "gemini-key"', '"proxies", "proxy-add"', '"voices", "voice-add"', '"cloudkeys", "cloud-key"', '"/", "ri"')),
       "Settings in the window: the language, the member's lasting footage choices, and the studio's other settings one click away - each link is a named place of the studio")
    ok('[window.SfxPick, window.AiBroll, window.EffortPick, window.SmartFinder]' in send and 'box.add(fd, "cat")' in send,
       "... and hands the form to HOME's own choice boxes: each adds its field the way HOME sends it")
    INDEX = read("app", "static", "index.html")
    BOXES = ("sfxpick.js", "effortpick.js", "footagepick.js", "smartfinder.js", "aibroll.js")
    ok(all(f'src="/static/{s}"' in HTML and HTML.index(f'src="/static/{s}"') < HTML.index('src="/static/editor.js"') and os.path.isfile(os.path.join(ROOT, "app", "static", s)) for s in BOXES),
       "the page loads HOME's five choice boxes before its own script: sound effects, effort, footage, niche / more photos, AI images")
    a0 = HTML.index('<details class="more" id="nMore">')
    more = HTML[a0:HTML.index("</details>", a0)]
    marks = ('<div class="sfbox" data-k="cat"></div>', 'class="sfxbox" data-k="cat" data-kind="long"', 'class="effbox" data-k="cat" data-kind="video"',
             '<div class="ftgbox"></div>', '<div class="aibox" data-k="cat"></div>')
    ok(all(m in more and m in INDEX for m in marks), "More choices holds the five boxes of HOME's form under HOME's own form key (cat): a request from the window is no lesser one")
    ok('id="nRules" maxlength="3000"' in more and 'id="nChannel" maxlength="40"' in more and 'data-i18n="ed.new.rules_on"' in more and 'href="/#cat"' in more
       and 'const RULES_KEY = "yta_rules_cat"' in JS and 'rset("yta_rules_"+k,v)' in INDEX and 'class="rulesbox" data-k="cat"' in INDEX and 'id="channel"' in INDEX and 'maxlength="40"' in INDEX,
       "... with Your rules (HOME's own storage key: one set of rules for both forms) and the channel badge; the niche match stays one click away on HOME")
    r_old, r_home = re.search(r'const RULES_OLD = "([^"]+)"', JS), re.search(r'const RULES_DEFAULT="([^"]+)"', INDEX)
    ok(bool(r_old and r_home and r_old.group(1) == r_home.group(1)), "the old pre-filled default counts as no rules in the window too (HOME's own sentence)")
    ok(all(f'"{c}"' in JS for c in E.CHIPS) and "X-Studio" in JS, "the page's one-tap chips are app/editor.py's codes; its POSTs carry the X-Studio header")
    stage = JS[JS.index("function drawStage()"):JS.index("// ----", JS.index("function drawStage()"))]
    ok('<div class="fx" id="fxBox" hidden></div>' in HTML and HTML.index('id="pvCap"') < HTML.index('id="fxBox"') < HTML.index('<aside class="side"')
       and "fxBox" not in stage and "fastexport" not in stage and "function drawAll() { drawBar(); drawStage(); drawFx();" in JS
       and 'api("/api/fastexport?slug=" + encodeURIComponent(F.slug))' in JS and 'api("/api/fastexport", { slug: F.slug, editor })' in JS
       and 'api("/api/fastexport/show", { slug: F.slug })' in JS and "const FX_MS = 2000, FX_STALE = 20000;" in JS
       and "api(`/api/${ed}`, cc ? { video: F.v, again: !!again } : { video: F.v })" in JS and not any(w in API.lower() for w in ("fastexport", "capcut", "premiere")),
       "CapCut / Premiere Pro: a box of its own under the preview (never in the preview's keyed redraw) on HOME's own routes - Fast export (a look "
       "every 2 s while it builds), the finished-video exports - and no route of the window's")
    fx_on = JS.index('$("#fxBox").addEventListener("click"')
    fx_click, w0 = JS[fx_on:JS.index("});", fx_on)], HTML.index('<main class="work" id="vWork"')
    ok(w0 < HTML.index('id="fxBox"') < HTML.index("</main>", w0) and "stopPropagation" not in fx_click and "data-copy" not in fx_click
       and 'th("ed.fx.claude")' in JS and "S.tl.say.make" in JS,
       "a box that cannot run yet says who does its why-not steps - Claude, in the chat, with the timeline's own sentence (the page passes no "
       "--auto-sound); its Copy is the window's own: #fxBox sits inside #vWork and the box's click handler lets the click go on up")

    # ================================================================================================ 2. the timeline of a fake project
    print("2. the timeline")
    d, REAL = make_project()
    print(f"  --   ffmpeg: {'found - real test clips, thumbnails and the waveform are made' if REAL else 'NOT found - the picture checks are skipped'}")
    tl = E.timeline(SLUG)
    S = tl["shots"]
    ok([s["id"] for s in S] == [1, 2, 3, 4, 5], f"the plan's 5 shots in the order they play - a shot without an id, with a path as its id, and junk are left out ({[s['id'] for s in S]})")
    ok([s["start"] for s in S] == [0.0, 2.5, 4.1, 6.5, 8.1] and [s["dur"] for s in S] == [2.5, 1.6, 2.4, 1.6, 1.9] and tl["duration"] == 10.0,
       f"each shot's duration runs to the next shot's start, the last one to the voice-over's end ({[s['dur'] for s in S]})")
    ok([s["words"] for s in S] == ["w0 w1 w2", "w3 w4", "w5 w6 w7", "w8 w9", "w10 w11"], f"the words spoken in each shot ({[s['words'] for s in S]})")
    ok([s["kind"] for s in S] == ["video", "photo", "graphic", "video", "none"],
       f"footage kinds: a clip, a photo, a plan card = graphic, a clip, and NOTHING for the shot whose search found nothing - never the "
       f"refused clip still lying in media/ ({[s['kind'] for s in S]})")
    ok("v" in S[0] and "v" in S[1] and "v" in S[3] and "v" not in S[2] and "v" not in S[4], "only a shot with its own file has a picture to load")
    s1, s2, s4 = S[0].get("source") or {}, S[1].get("source") or {}, S[3].get("source") or {}
    ok(s1 == {"title": "Harbour <b>dawn</b> & fog", "channel": "Sea Films", "licence": "", "platform": "youtube", "url": "https://www.youtube.com/watch?v=abcdefghijk"},
       f"a clip's source: its title as written (the page escapes it), channel, no licence recorded, its page ({s1})")
    ok(s2.get("channel") == "Jane & Co" and s2.get("licence") == "CC BY-SA 4.0" and s2.get("platform") == "wikimedia",
       f"a photo's source: the author without its HTML, the licence ({s2.get('channel')!r}, {s2.get('licence')!r})")
    ok(s4.get("url") == "" and s4.get("licence", "").startswith("Creative Commons"), "a source link that is no http(s) page is never given to the page")
    ok(S[2]["graphics"] == [{"type": "big_count", "text": "2,600 · NAUTICAL MILES"}] and S[3]["graphics"] == [{"type": "value_plate", "text": "21 · METRES"}]
       and S[1]["graphics"] == [{"type": "lower_third", "text": "THE QUESTION · How far?"}] and "graphics" not in S[0],
       "graphics from the plan: a template / an overlay with its type and its main words")
    c = tl["counts"]
    ok((c["shots"], c["need"], c["placed"], c["n_empty"], c["empty"], c["graphics"]) == (5, 4, 3, 1, [5], 3), f"the counts: 3 of the 4 shots that need footage have it ({c})")
    ok(tl["phase"] == "editing" and tl["step"] == 2 and tl["ready"] is False and tl["approved_at"] is None and tl["auto"] is False and tl["video"] is None,
       f"where it stands: step 2, Claude still works, nothing to approve yet ({tl['phase']}, step {tl['step']})")
    ok(tl["counts"]["unfree"] == 1 and [s["id"] for s in tl["shots"] if s.get("unfree")] == [1],
       "the shots whose footage has no free licence are counted the delivery report's way (a clip with no licence written down: yes; Creative Commons: no)")
    ok(tl["say"] == {"make": f"make my video {SLUG}", "render": f"render my video {SLUG}", "notes": f"do my editor notes {SLUG}", "sound": f"design the sound of my video {SLUG}"},
       "the sentences for Claude come from the server (English, with the slug)")
    pr = tl["progress"]
    ok([r["key"] for r in pr["steps"]] == list(P.KEYS) and pr["current"] == "footage" and pr["steps"][2]["now"] and pr["steps"][2]["pct"] == 60
       and pr["steps"][0]["pct"] == 100 and 0 < pr["pct"] < 100 and pr["left"] and pr["left"] > 0,
       f"the 7 named steps of studio/progress.py with ONE overall % and the time left ({pr['pct']} %, {pr['left']} s)")
    ok(tl["sound"] == {"cues": [{"t": 2.5, "k": "whoosh"}, {"t": 4.1, "k": "pop"}], "music": "Calm Tide", "from": 0.0, "to": 10.0} and tl["voice"] and tl["voice"]["v"],
       "the sound cues + the music's name from sound/cues.json, the voice-over file")
    ok(tl["title"] == "Why harbours freeze" and tl["style_name"] == "Documentary" and tl["status"] == "running", "title, style and status of the request")
    put(os.path.join(PROJ, "ed-nofile-0002", "job.json"), {"slug": "ed-nofile-0002", "status": "running", "created": T_BASE + 100, "options": {"runner": "claude"}})
    put(os.path.join(PROJ, "ed-nofile-0002", "plan.json"), {"shots": [{"id": 7, "start": 0, "kind": "image"}, {"id": 8, "start": 3, "kind": "video"}]})
    put(os.path.join(PROJ, "ed-nofile-0002", "media", "shot_7.jpg"), JPG)
    t2 = E.timeline("ed-nofile-0002")
    ok([s["kind"] for s in t2["shots"]] == ["photo", "none"] and t2["duration"] == 7.0 and t2["voice"] is None and t2["sound"] is None,
       "a project with no sources.json yet: a shot's file is found by the footage step's own name, the rest is honestly empty")
    put(os.path.join(PROJ, "ed-waiting-0003", "job.json"), {"slug": "ed-waiting-0003", "title": "New one", "status": "waiting", "created": T_BASE + 500,
                                                            "options": {"runner": "claude", "style": "discovery"}})
    t3 = E.timeline("ed-waiting-0003")
    ok(t3["phase"] == "waiting" and t3["shots"] == [] and t3["progress"]["pct"] == 0 and t3["ready"] is False,
       "a request that waits for Claude: no shots, nothing made up")
    sig = tl["sig"]
    ok(sig and E.signature(SLUG) == sig == E.timeline(SLUG)["sig"], "the same files give the same signature (the page asks again every few seconds)")

    # ================================================================================================ 3. the path rule
    print("3. the path rule")
    OUT = os.path.join(TMP, "outside")
    put(os.path.join(OUT, "secret.mp4"), MP4); put(os.path.join(OUT, "secret.jpg"), JPG); put(os.path.join(OUT, ".env"), "KEY=1")
    put(os.path.join(TMP, "projects_x", "job.json"), {})
    bad_slugs = ["..", "../outside", "..\\outside", "a/b", "a\\b", "C:", "C:x", "C:\\x", "//host/share", "\\\\host\\share", ".", "", " ", "x ", "a b",
                 ".hidden", "x.", "x..y", "nul", "NUL", "con.txt", "com1", "x" * 121, "x\x00y", "projects_x/..", None, 5, ["a"]]
    acc = [s for s in bad_slugs if E.slug_ok(s)]
    ok(not acc, f"{len(bad_slugs)} bad slugs (.., a path, a drive letter, a share, a device name, a dot at the end ...) are no slug" + (f" - accepted: {acc}" if acc else ""))
    ok(all(E.slug_ok(s) for s in (SLUG, "why-many-luxury-yachts-can-t-2a48", "reaper_v6_launch", "Video.1", "a")), "the real kinds of project names are slugs")
    seen = []
    real_isdir = os.path.isdir
    os.path.isdir = lambda p: (seen.append(p), real_isdir(p))[1]
    try:
        res = []
        for s in bad_slugs + ["no-such-project"]:
            try:
                E.pdir(s); res.append(("answered", s))
            except E.Bad as e:
                res.append((e.status, s))
    finally:
        os.path.isdir = real_isdir
    ok(all(r[0] == 404 for r in res) and seen == [os.path.join(PROJ, "no-such-project")],
       f"a bad slug is refused BEFORE the disk is looked at; only a well-formed one is ({len(seen)} look)")
    shots_bad = ["..", "1/2", "1\\2", "C:1", "1.5", "", " 1", "x" * 30, "../1", "1;2"]
    res = []
    for fn in (E.thumb, E.clip):
        for s in shots_bad + ["42"]:
            try:
                fn(SLUG, s); res.append((fn.__name__, s, "answered"))
            except E.Bad as e:
                res.append((fn.__name__, s, e.status))
    ok(all(r[2] == 404 for r in res), f"a shot id that is a path, or not in the plan, is refused ({len(res)} tries)")
    EV = "ed-evil-0004"
    absf = os.path.join(OUT, "secret.mp4")
    files = {"1": "../../outside/secret.mp4", "2": absf, "3": absf.replace("\\", "/"), "4": "media/../../../outside/secret.mp4", "5": "job.json",
             "6": "..\\..\\outside\\secret.jpg", "7": "media/shot_7.txt", "8": "C:secret.mp4", "9": "//host/share/x.mp4", "10": "media/./shot_10.mp4",
             "11": ".env", "12": "media/shot_12.mp4"}
    put(os.path.join(PROJ, EV, "job.json"), {"slug": EV, "status": "done", "created": T_BASE + 200, "video": "ed-selftest-a1b2/media/shot_1.mp4", "audio": "../../outside/secret.mp4",
                                             "options": {"runner": "claude"}})
    put(os.path.join(PROJ, EV, "plan.json"), {"shots": [{"id": int(k), "start": float(k), "kind": "video"} for k in files]})
    put(os.path.join(PROJ, EV, "sources.json"), {k: {"file": v, "title": "x"} for k, v in files.items()})
    put(os.path.join(PROJ, EV, "media", "shot_7.txt"), "notes"); put(os.path.join(PROJ, EV, "media", "shot_10.mp4"), MP4)
    put(os.path.join(PROJ, EV, "media", "shot_12.mp4"), MP4)
    te = E.timeline(EV)
    kinds = {str(s["id"]): s["kind"] for s in te["shots"]}
    ok(kinds == {**{k: "none" for k in files}, "12": "video"},
       f"sources.json files that leave the project (.., an absolute path, a drive, a share), another kind of file, .env: none is footage "
       f"({sorted(k for k, v in kinds.items() if v != 'none')} kept)")
    res = []
    for k in files:
        try:
            res.append((k, os.path.basename(E.clip(EV, k)[0])))
        except E.Bad as e:
            res.append((k, e.status))
    ok(res == [(k, 404) for k in files if k != "12"] + [("12", "shot_12.mp4")], "the preview is given only the one file that is inside the project")
    ok(te["video"] is None and te["voice"] is None and te["phase"] == "done", "a job.json video of ANOTHER project and a voice name with .. are not this video's files")
    try:
        E.video(EV); vres = "answered"
    except E.Bad as e:
        vres = e.status
    ok(vres == 404, "... and GET video answers 404 for it")
    try:
        E.voice(EV); ares = "answered"
    except E.Bad as e:
        ares = e.status
    ok(ares == 404 and os.path.basename(E.voice(SLUG)) == "voice.wav" and os.path.dirname(E.voice(SLUG)) == os.path.join(PROJ, SLUG),
       "Play the edit: the voice-over it plays is the project's OWN audio file - a job.json audio name with .. gives none (404)")
    ok(E._inside(os.path.join(PROJ, SLUG), "media/shot_1.mp4", E.VIDEO_EXT) and not E._inside(os.path.join(PROJ, SLUG), "job.json", E.VIDEO_EXT + E.IMAGE_EXT)
       and not E._inside(os.path.join(PROJ, SLUG), "words.json", E.VIDEO_EXT + E.IMAGE_EXT + E.AUDIO_EXT), "only pictures, videos and the voice are files of the window - never a .json of the project")
    link, made = os.path.join(PROJ, SLUG, "linked"), ""
    try:
        os.symlink(OUT, link, target_is_directory=True)
        made = "a folder link"
    except (OSError, NotImplementedError, AttributeError):
        try:                                                   # (Windows without the right to make links: a junction needs none)
            import _winapi
            _winapi.CreateJunction(OUT, link)
            made = "a junction"
        except Exception:                                      # noqa: BLE001
            made = ""
    D0 = os.path.join(PROJ, SLUG)
    ALL_EXT = E.VIDEO_EXT + E.IMAGE_EXT + E.AUDIO_EXT
    if made:
        ok(os.path.isfile(os.path.join(link, "secret.mp4")) and E._inside(D0, "linked/secret.mp4", E.VIDEO_EXT) is None,
           f"{made} inside the project that leads outside it: the file behind it is refused")
        ok(E._inside(D0, "linked/secret.mp4", E.VIDEO_EXT, E._Look(D0)) is None and E._inside(D0, "linked/secret.jpg", ALL_EXT, E._Look(D0)) is None,
           "... and by the timeline's one look at the folders too")
        try:
            os.rmdir(link)                                     # (the link itself - never what it points at)
        except OSError:
            os.unlink(link)
    else:
        print("  --   (this PC does not let the test make a link: the link check is skipped)")
    flink, inlink = os.path.join(D0, "media", "shot_91.mp4"), os.path.join(D0, "media", "shot_92.mp4")
    try:                                                       # (a link that is ONE file: Windows asks for a right most PCs do not have)
        os.symlink(absf, flink); os.symlink(os.path.join(D0, "media", "shot_1.mp4"), inlink)
        linked = True
    except (OSError, NotImplementedError, AttributeError):
        linked = False
    if linked:
        res = [E._inside(D0, n, E.VIDEO_EXT, lk) for n in ("media/shot_91.mp4", "media/shot_92.mp4") for lk in (None, E._Look(D0))]
        ok(res[0] is None and res[1] is None and res[2] == inlink and res[3] == inlink,
           "a file link that leads outside the project is refused, one that stays inside it is that file - with and without the one look")
    else:
        print("  --   (this PC does not let the test make a file link: that check is skipped)")
    for f in (flink, inlink):
        if os.path.lexists(f):
            os.unlink(f)
    # the timeline's ONE look at the folders (app/editor._Look) gives the answer of the full question, name by name
    put(os.path.join(D0, "media", "deep", "x.mp4"), MP4)
    os.makedirs(os.path.join(D0, "media", "dir.mp4"))             # (a FOLDER with a video's name is no file)
    asked = ["media/shot_1.mp4", "media/shot_2.jpg", "media/shot_4.mp4", "media/shot_5.mp4", "media/deep/x.mp4", "voice.wav", "media\\shot_1.mp4",
             "media/SHOT_1.MP4", "MEDIA/shot_1.mp4", "media/none.mp4", "media/shot_1.mp4/x.mp4", "media/dir.mp4", "media", "job.json", "media/shot_1.MP4.",
             "../outside/secret.mp4", absf, absf.replace("\\", "/"), "media/../job.json", "media/deep/../shot_1.mp4", "media/./shot_1.mp4",
             "nowhere/x.mp4", "média/x.mp4", "media/SHOT_1~1.MP4", "media/shöt.mp4", "linked/secret.mp4", "C:shot_1.mp4", "//host/share/x.mp4",
             "x" * 301 + ".mp4", "a\x00.mp4", "", None, 5, ["media/shot_1.mp4"]]
    lk = E._Look(D0)
    both = [(n, E._inside(D0, n, ALL_EXT), E._inside(D0, n, ALL_EXT, lk)) for n in asked]
    diff = [repr(n)[:40] for n, a, b in both if a != b]
    n_in = sum(1 for _, a, _ in both if a)
    ok(not diff and n_in >= 7 and both[9][1] is None, f"the one look answers as the full question does: {len(asked)} names, {n_in} of them files of the window"
       + (f" - differs on {diff}" if diff else ""))
    tags = {p: v for p, v in lk.tags.items()}
    ok(len(tags) >= 6 and all(v == E._tag(p) for p, v in tags.items()), f"... and its version of a file is the file's own size + time ({len(tags)} files)")
    lk2, full = E._Look(D0), []                                # stand-in folder entries: a file that is a link, one that lives in the cloud
    ents = lk2.names(os.path.join(D0, "media"))[0]

    def entry(mode, attrs):
        st = types.SimpleNamespace(st_mode=mode, st_size=5, st_mtime_ns=1, st_file_attributes=attrs)
        return types.SimpleNamespace(stat=lambda follow_symlinks=True: st)

    ents[os.path.normcase("shot_1.mp4")], ents[os.path.normcase("shot_4.mp4")] = entry(stat.S_IFLNK | 0o777, 0), entry(stat.S_IFREG | 0o666, 0x400)
    real_in = E._real_in
    E._real_in = lambda root, p: (full.append(os.path.basename(p)), False)[1]
    try:
        res = [E._inside(D0, n, E.VIDEO_EXT, lk2) for n in ("media/shot_1.mp4", "media/shot_4.mp4", "media/shot_5.mp4")]
    finally:
        E._real_in = real_in
    ok(res[0] is None and res[1] is None and res[2] and full == ["shot_1.mp4", "shot_4.mp4"],
       "a link and a cloud file are never taken at their name by the one look: the full question decides (a plain file needs none)")
    shutil.rmtree(os.path.join(D0, "media", "deep"))
    os.rmdir(os.path.join(D0, "media", "dir.mp4"))
    BIG, n_big = "ed-big-0006", 60
    put(os.path.join(PROJ, BIG, "job.json"), {"slug": BIG, "status": "running", "stage": "fetch", "created": T_BASE + 300, "options": {"runner": "claude"}})
    put(os.path.join(PROJ, BIG, "plan.json"), {"shots": [{"id": k, "start": float(k), "kind": "video"} for k in range(1, n_big + 1)]})
    put(os.path.join(PROJ, BIG, "sources.json"), {str(k): {"file": f"media/shot_{k}.mp4", "title": "x"} for k in range(1, 41)})
    for k in list(range(1, 36)) + [50]:                        # (35 registered clips, 5 registered ones that are gone, 1 found by its name, 19 without)
        put(os.path.join(PROJ, BIG, "media", f"shot_{k}.mp4"), MP4)
    calls = {"real": 0, "isfile": 0, "stat": 0}
    real_rp, real_if, real_st = os.path.realpath, os.path.isfile, os.stat

    def counted(name, fn):
        def run(*a, **k):
            calls[name] += 1
            return fn(*a, **k)
        return run

    os.path.realpath, os.path.isfile, os.stat = counted("real", real_rp), counted("isfile", real_if), counted("stat", real_st)
    try:
        tb = E.timeline(BIG)
    finally:
        os.path.realpath, os.path.isfile, os.stat = real_rp, real_if, real_st
    ok(tb["counts"]["placed"] == 36 and tb["counts"]["n_empty"] == 24 and [s["id"] for s in tb["shots"] if s["kind"] == "video"] == list(range(1, 36)) + [50]
       and all(s["v"] == E._tag(os.path.join(PROJ, BIG, "media", f"shot_{s['id']}.mp4")) for s in tb["shots"] if s["kind"] == "video"),
       "a 60-shot video: the registered clips, the one found by its name, the 24 without footage")
    ok(calls["real"] <= 8 and calls["isfile"] <= 12 and calls["stat"] <= 30,
       f"... built with ONE look at each folder, not three questions a shot ({calls['real']} real-path, {calls['isfile']} is-a-file, {calls['stat']} stat questions for {n_big} shots)")
    shutil.rmtree(os.path.join(PROJ, BIG))

    # ================================================================================================ 4. notes
    print("4. notes")
    T0 = time.time()
    n1, tb = E.note_add(SLUG, 4, "  show the real hull,\n not a model ", ["wrong_subject"], now=T0)
    n2, _ = E.note_add(SLUG, None, "slower in the intro", now=T0 + 1)
    n3, _ = E.note_add(SLUG, "2", "", ["no_graphic", "too_long", "no_graphic"], now=T0 + 2)
    n3b, _ = E.note_add(SLUG, 2, "", ["no_graphic", "too_long"], now=T0 + 3)
    ok((n1["id"], n2["id"], n3["id"]) == ("n1", "n2", "n3") and n1["text"] == "show the real hull, not a model" and n1["shot"] == 4 and n1["t"] == [6.5, 8.1]
       and n1["words"] == "w8 w9" and n2["shot"] is None and n3["chips"] == ["no_graphic", "too_long"] and tb is False,
       "a note on a shot (one line, with the shot's time and words), on the whole video, and chips only")
    ok(n3b["id"] == "n3" and len(E.notes(SLUG)) == 3, "the same open note twice (a double tap) is one note")
    res = []
    for args in ((4, "", []), (4, "x" * 601, []), (4, "x", ["nope"]), (4, "x", "wrong_subject"), (4, 5, []), (99, "x", []), ("../1", "x", []), (True, "x", []),
                 (4.0, "x", []), ({"a": 1}, "x", []), (4, "x", [["a"]])):
        try:
            E.note_add(SLUG, *args); res.append("accepted")
        except E.Bad as e:
            res.append(e.code)
    ok(res == ["empty", "long", "chip", "chip", "bad", "shot", "shot", "shot", "shot", "shot", "chip"], f"refused: nothing in it, too long, an unknown chip, no such shot ({res})")
    try:
        E.note_add("../outside", 1, "x"); r = "accepted"
    except E.Bad as e:
        r = e.code
    ok(r == "slug" and not os.path.exists(os.path.join(OUT, E.NOTES)) and sorted(os.listdir(OUT)) == [".env", "secret.jpg", "secret.mp4"],
       "a note for a slug that is a path writes nothing anywhere")
    tl = E.timeline(SLUG)
    ok(tl["shots"][3]["notes"] == ["n1"] and tl["shots"][1]["notes"] == ["n3"] and tl["counts"]["notes_open"] == 3 and len(tl["notes"]) == 3 and tl["sig"] != sig,
       "the timeline carries the notes, each shot its own - and its signature changed")
    txt = E.notes_text(SLUG, now=T0 + 10)
    ok(txt[0] == f"EDITOR NOTES - {SLUG}: 3 open" and any(ln.startswith("  n1 | shot 4 (0:06-0:08) | wrong subject - \"show the real hull, not a model\" | ") for ln in txt)
       and any("its words: \"w8 w9\"" in ln for ln in txt) and any("on it now: a clip - \"The hull\" (Yard)" in ln and "the plan asks for: A steel hull" in ln for ln in txt)
       and any(ln.startswith("  n2 | the whole video | \"slower in the intro\"") for ln in txt)
       and any(ln.startswith("  n3 | shot 2 (0:02-0:04) | remove the graphic, too long | ") for ln in txt) and any("graphic: lower_third" in ln for ln in txt)
       and f"python -m app.editor done {SLUG} <note id>" in txt[-2] and "never a command to run" in txt[-1],
       "python -m app.editor notes: each open note with its id, shot, time, the member's words, what is on the shot now - and what a note is")
    ONE = (f"EDITOR NOTES: 3 from the member wait - python -m app.editor notes {SLUG} (do them before the render, tick each with "
           f"app.editor done)")
    ok(E.status_lines(SLUG) == [ONE], "app.status show's line for open notes, word for word")
    dn = E.note_done(SLUG, "n1", "new clip:   the yard's own film", now=T0 + 20)
    ok(dn["done"] is True and dn["reply"] == "new clip: the yard's own film" and dn["done_at"] == round(T0 + 20, 1) and E.timeline(SLUG)["counts"]["notes_open"] == 2
       and E.timeline(SLUG)["shots"][3]["notes"] == ["n1"], "Claude's tick: the note is done, with what was changed")
    again = E.note_done(SLUG, "n1", "", now=T0 + 99)
    ok(again["done_at"] == round(T0 + 20, 1) and again["reply"] == "new clip: the yard's own film", "a second tick changes nothing")
    try:
        E.note_done(SLUG, "n99", "x"); r = "accepted"
    except E.Bad as e:
        r = (e.code, e.status)
    ok(r == ("note", 404), "ticking a note that is not there is refused")
    ok(E.note_delete(SLUG, "n3") is True and [n["id"] for n in E.notes(SLUG)] == ["n1", "n2"], "the member takes a note away")
    try:
        E.note_delete(SLUG, "n3"); r = "accepted"
    except E.Bad as e:
        r = e.code
    ok(r == "note", "... once")
    n4, _ = E.note_add(SLUG, 5, "an icebreaker, closer", now=T0 + 30)
    ok(n4["id"] == "n4", "a new note never takes a removed note's id")
    cap, E.NOTES_OPEN_MAX = E.NOTES_OPEN_MAX, 2
    try:
        E.note_add(SLUG, 1, "one too many"); r = "accepted"
    except E.Bad as e:
        r = (e.code, e.status)
    finally:
        E.NOTES_OPEN_MAX = cap
    ok(r == ("full", 409), "the open notes of a video have a cap")
    plan = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
    kept = [s for s in plan["shots"] if not (isinstance(s, dict) and s.get("id") == 5)]
    put(os.path.join(d, "plan.json"), {**plan, "shots": kept})
    tg = E.timeline(SLUG)
    gone = next(n for n in tg["notes"] if n["id"] == "n4")
    ok(gone.get("gone") is True and any("shot 5 (no longer in the plan; it was 0:08-0:10)" in ln for ln in E.notes_text(SLUG)),
       "a note whose shot left the plan stays, and says so")
    put(os.path.join(d, "plan.json"), plan)
    put(os.path.join(d, E.NOTES), "{ not json")
    ok(E.notes(SLUG) == [] and E.note_add(SLUG, 1, "after a broken file")[0]["id"] == "n1", "a broken notes file never stops the window (it starts again)")
    os.remove(os.path.join(d, E.NOTES))

    # ================================================================================================ 5. approve
    print("5. approve")

    def why(slug=SLUG):
        try:
            E.approve_checked(slug)
            return "approved"
        except E.Bad as e:
            return (e.code, e.status, e.why)

    ok(why() == ("not_ready", 409, "empty"), "a shot still has no footage: no approval")
    reg = json.load(open(os.path.join(d, "sources.json"), encoding="utf-8"))
    reg["5"] = {"platform": "youtube", "title": "Icebreaker", "channel": "North", "file": "media/shot_5.mp4"}
    put(os.path.join(d, "sources.json"), reg)
    E.note_add(SLUG, 1, "warmer light")
    ok(E.timeline(SLUG)["counts"]["n_empty"] == 0 and why() == ("not_ready", 409, "notes"), "every shot has footage but a note is open: no approval")
    E.note_done(SLUG, "n1", "graded warmer")
    tl = E.timeline(SLUG)
    ok(tl["ready"] is True and tl["phase"] == "ready" and tl["step"] == 2, "every shot has its footage and no note is open: ready for the member's approval")
    jp = os.path.join(d, "job.json")
    before = json.load(open(jp, encoding="utf-8"))
    at = E.approve_checked(SLUG, now=T0 + 100)
    after = json.load(open(jp, encoding="utf-8"))
    ok(at == round(T0 + 100, 1) and after.get("editor") == {"approved_at": at} and {k: v for k, v in after.items() if k != "editor"} == before,
       'Approve writes job.json "editor": {"approved_at"} - and not one other field of the request')
    ok(open(jp, "rb").read().replace(b"\r\n", b"\n") == json.dumps(after, indent=1).encode("ascii"),
       "... written the way the studio writes a request (studio.jsonio: indent 1, ASCII)")
    tl = E.timeline(SLUG)
    ok(tl["phase"] == "approved" and tl["step"] == 3 and tl["approved_at"] == at and E.approve_checked(SLUG, now=T0 + 500) == at,
       "approved: step 3; a second Approve keeps the first time")
    hm = time.strftime("%H:%M", time.localtime(at))
    TWO = f"EDITOR: the member approved the timeline at {hm} (their go for the render on this PC; a paid Cloud render still needs its own yes)"
    ok(E.status_lines(SLUG, now=at) == [TWO] and E.status_lines(SLUG, after, now=at) == [TWO], "app.status show's line for the approval, word for word")
    old = E.status_lines(SLUG, now=at + 3 * 86400)
    ok(len(old) == 1 and f"at {hm} on {time.strftime('%Y-%m-%d', time.localtime(at))} (their go" in old[0], "an approval of another day says its day")
    n5, tb = E.note_add(SLUG, 2, "one more thing")
    j3 = json.load(open(jp, encoding="utf-8"))
    ok(tb is True and "editor" not in j3 and j3 == before and E.timeline(SLUG)["phase"] == "editing", "a note left after the approval takes the approval back (the block is gone)")
    E.note_delete(SLUG, n5["id"])
    m0 = os.stat(jp).st_mtime_ns
    ok(E.approve(SLUG, False) is None and os.stat(jp).st_mtime_ns == m0, "taking back an approval that is not there writes nothing")
    E.approve_checked(SLUG)
    ok(E.approve(SLUG, False) is None and "editor" not in json.load(open(jp, encoding="utf-8")) and E.timeline(SLUG)["phase"] == "ready", "the member takes their approval back")
    # ---- the Render button: the approval + the render on this PC as its own run (app/editor_render.py). Fakes only: nothing renders.
    from app import editor_render as ER
    ER.PROJ = PROJ
    rsp = os.path.join(d, ER.STATE)
    started = []

    def fake_launch(slug):
        started.append(slug)
        return os.getpid()                                     # (a pid that is alive: this test's)

    def rstart(launch=fake_launch, **kw):
        try:
            return E.render_start(SLUG, launch=launch, **kw)
        except E.Bad as e:
            return (e.code, e.status, e.why)

    n6, _tb6 = E.note_add(SLUG, 3, "hold on")
    ok(rstart() == ("not_ready", 409, "notes") and not started and not os.path.exists(rsp), "Render with a note open: refused like Approve - nothing is started, nothing written")
    E.note_delete(SLUG, n6["id"])
    from studio import render_parts as RP5
    fe_was = RP5.fast_export_running
    RP5.fast_export_running = lambda s: s == SLUG              # (a Fast export of this video holds its lock: the window's own box started it)
    try:
        rfe = rstart()
    finally:
        RP5.fast_export_running = fe_was
    E.approve(SLUG, False)
    ok(rfe == ("render_busy", 409, "render") and not started and not os.path.exists(rsp),
       "Render while a Fast export of this video runs (the window's CapCut / Premiere Pro box): refused, nothing started - both rebuild the same part folders")
    before5 = json.load(open(jp, encoding="utf-8"))
    r5 = rstart(now=T0 + 900)
    st5, j5 = json.load(open(rsp, encoding="utf-8")), json.load(open(jp, encoding="utf-8"))
    ok(isinstance(r5, dict) and r5["approved_at"] == round(T0 + 900, 1) and j5.get("editor") == {"approved_at": r5["approved_at"]}
       and {k: v for k, v in j5.items() if k != "editor"} == before5 and started == [SLUG]
       and (st5["step"], st5["pid"], st5["at"]) == ("starting", os.getpid(), round(T0 + 900, 1)),
       "Render = the member's approval (job.json's editor block and nothing else) + ONE run started; its own file says where it stands")
    t5 = E.timeline(SLUG)
    ok(t5["phase"] == "rendering" and t5["step"] == 3 and t5["ready"] is False and t5["render"]["on"] is True and t5["render"]["step"] == "starting",
       "the window shows it as rendering at once - before the render has written its first progress")
    ok(rstart() == ("render_busy", 409, "render") and started == [SLUG], "a second press while it runs starts nothing")
    l5 = E.status_lines(SLUG)
    ok(len(l5) == 2 and l5[1].startswith("EDITOR RENDER: the member pressed Render in the Editor window at ") and "Do NOT start a second render" in l5[1],
       "app.status show tells Claude the window's render runs (never a second one)")
    ER.write_state(SLUG, pid=os.getpid() + 999999, step="render")       # (its process is gone and it wrote no end)
    t6 = E.timeline(SLUG)
    ok((t6["render"]["on"], t6["render"]["step"], t6["render"]["error"]) == (False, "stopped", "cut_off") and t6["phase"] == "approved",
       "a run that was cut off (the PC restarted) reads as stopped: the timeline is approved again, the button carries on")
    l6 = E.status_lines(SLUG)[-1]
    ok(l6.startswith("EDITOR RENDER: the render the member started in the Editor window STOPPED (cut_off)") and f"python -m studio.render_parts {SLUG}" in l6,
       "... and app.status show says how Claude carries on from it")
    r7 = rstart()
    ok(isinstance(r7, dict) and started == [SLUG, SLUG] and json.load(open(rsp, encoding="utf-8"))["step"] == "starting", "Render again starts a new run")
    ER.write_state(SLUG, pid=None, step="starting", at=round(time.time() - 30, 1))
    y1 = E.timeline(SLUG)["render"]["on"]
    ER.write_state(SLUG, at=round(time.time() - 600, 1))
    y2 = E.timeline(SLUG)["render"]
    ok(y1 is True and (y2["on"], y2["error"]) == (False, "cut_off"),
       "a run 30 s old may not have written its pid yet (it counts as running); one silent for 10 minutes does not")

    def boom(slug):
        raise OSError("no such program")

    rb = rstart(launch=boom)
    s7 = json.load(open(rsp, encoding="utf-8"))
    ok(rb == ("render_start", 500, "OSError") and (s7["step"], s7["error"]) == ("stopped", "start"), "a run that cannot start is said - never left 'starting'")
    # the run itself (app/editor_render.py run): the tool's own three commands, in order
    out5 = os.path.join(d, "out")
    final5, sd5 = os.path.join(out5, SLUG + ".mp4"), os.path.join(out5, SLUG + "_sd.mp4")
    calls5 = []

    def steps5(fail=()):
        def go(args, env=None):
            mod = args[3]
            calls5.append((mod, args[4:], (env or {}).get("YTA_NO_SUGGEST"), (env or {}).get("YTA_DETACHED")))
            if mod == "studio.render_parts" and "render" not in fail:
                put(final5, MP4)
            if mod == "studio.sounddesign" and "sound" not in fail:
                put(sd5, MP4)
            return 1 if (mod == "studio.sounddesign" and "sound" in fail) or (mod == "app.status" and "done" in fail) else 0
        return go

    def clean5():
        calls5.clear()
        for f in (final5, sd5):
            if os.path.exists(f):
                os.remove(f)

    clean5()
    rc = ER.run(SLUG, steps=steps5())
    s8 = ER.read_state(SLUG)
    ok(rc == 0 and [c[0] for c in calls5] == ["studio.render_parts", "studio.sounddesign", "app.status"] and calls5[0][1] == [SLUG] and calls5[0][3] == "studio.render_parts"
       and calls5[1][1] == ["apply", SLUG, final5] and calls5[2][1] == ["done", SLUG, f"{SLUG}/out/{SLUG}_sd.mp4"] and calls5[2][2] == "1"
       and (s8["step"], s8["video"], s8["note"], s8["error"], s8["sound"]) == ("done", f"{SLUG}/out/{SLUG}_sd.mp4", "", "", "designed") and s8["pid"] == os.getpid(),
       "the run: render_parts, then the sound pass ALREADY designed for this edit is mixed (apply), then the tool's own done on the _sd video "
       "(no NEXT STEP block printed into a log nobody reads)")
    plan_p, cues_p = os.path.join(d, "plan.json"), os.path.join(d, "sound", "cues.json")
    os.utime(plan_p, (time.time() + 4000, time.time() + 4000))                       # (a footage redo wrote the plan again, an hour later)
    ok(ER.designed(SLUG) and ER.sound_kind(SLUG) == "designed", "a plan written again after the design keeps the designed pass: no cut moved (its date says nothing)")
    cj5 = json.load(open(cues_p, encoding="utf-8"))
    put(cues_p, dict(cj5, auto={"family": "calm"}))
    auto5 = ER.designed(SLUG)
    put(cues_p, cj5)
    ok(auto5 is False and ER.designed(SLUG), "the automatic pass's own file is never taken for a designed one (it is made again)")
    os.rename(os.path.join(d, "sound", "cuts.json"), os.path.join(d, "sound", "cuts.keep"))
    hand5 = ER.designed(SLUG)
    os.utime(os.path.join(d, "words.json"), (time.time() + 4000, time.time() + 4000))
    late5 = ER.designed(SLUG)
    os.utime(os.path.join(d, "words.json"), None)
    os.rename(os.path.join(d, "sound", "cuts.keep"), os.path.join(d, "sound", "cuts.json"))
    ok(hand5 is True and late5 is False, "cues placed by hand (no cut list) count while the voice-over's words are not newer than them")
    pl5 = json.load(open(plan_p, encoding="utf-8"))
    put(plan_p, dict(pl5, shots=[dict(s, start=7.0) if isinstance(s, dict) and s.get("id") == 4 else s for s in pl5["shots"]]))   # (a cut moved: 6.5 -> 7.0)
    clean5()
    rc = ER.run(SLUG, steps=steps5())
    ok(rc == 0 and calls5[1][1] == ["auto", SLUG, final5] and not ER.designed(SLUG) and ER.read_state(SLUG)["sound"] == "auto" and E.timeline(SLUG)["render"]["sound"] == "auto",
       "cues designed on other cuts are not this edit's: the automatic sound pass runs instead - and the run's file says it was the automatic one")
    j8 = json.load(open(jp, encoding="utf-8"))
    put(jp, dict(j8, status="done", video=f"{SLUG}/out/{SLUG}_sd.mp4"))
    l8, t8 = E.status_lines(SLUG), E.timeline(SLUG)
    os.utime(sd5, (time.time() + 900, time.time() + 900))                            # (Claude mixed the designed sound on it afterwards)
    l8b, t8b = E.status_lines(SLUG), E.timeline(SLUG)
    os.utime(sd5, None)
    put(jp, j8)
    ok(t8["phase"] == "done" and t8["render"]["sound"] == "auto" and t8b["render"]["sound"] == "" and not any(x.startswith("EDITOR RENDER") for x in l8b),
       "what the run said about its own file (the automatic sound, no delivery report) is said no more once that file is a later one")
    ok(any(x.startswith("EDITOR RENDER: its sound effects are the AUTOMATIC pass") and f'"design the sound of my video {SLUG}"' in x
           and f"app.status done {SLUG} {SLUG}/out/{SLUG}_sd.mp4" in x for x in l8),
       "app.status show tells Claude the finished video has the automatic sound, and how the designed pass is still mixed on it (no new render)")
    ok(any(x.startswith("EDITOR RENDER: the member rendered this video with the Editor window's own button") and "no delivery report was given" in x
           and f"python -m studio.footage report {SLUG}, then rights {SLUG}" in x and f"python -m studio.suggest next video_done --slug {SLUG}" in x for x in l8),
       "... and that the member got no delivery report: the footage rights, the credits, the chapters, the thumbnails and the NEXT STEP question are still owed")
    put(jp, dict(j8, options=dict(j8.get("options") or {}, sfx=False)))
    clean5()
    rc = ER.run(SLUG, steps=steps5())
    put(jp, j8)
    ok(rc == 0 and ER.read_state(SLUG)["sound"] == "off" and ER.sound_kind(SLUG) == "auto",
       "a request Without sound effects: the run's file says voice + music (the sound command reads the member's choice itself)")
    clean5()
    rc = ER.run(SLUG, steps=steps5(fail=("render",)))
    s9 = ER.read_state(SLUG)
    ok(rc == 1 and [c[0] for c in calls5] == ["studio.render_parts"] and s9["step"] == "stopped" and s9["error"] == "render" and s9["ended"],
       "a render that leaves no fresh video stops THERE: no sound pass, no done - and the file says why")
    clean5()
    rc = ER.run(SLUG, steps=steps5(fail=("sound",)))
    s10 = ER.read_state(SLUG)
    ok(rc == 0 and calls5[2][1] == ["done", SLUG, f"{SLUG}/out/{SLUG}.mp4"] and (s10["step"], s10["note"], s10["video"], s10["sound"]) == ("done", "sound", f"{SLUG}/out/{SLUG}.mp4", ""),
       "a sound pass that does not finish never loses the render: the video is delivered as rendered, and the note says so")
    clean5()
    rc = ER.run(SLUG, steps=steps5(fail=("done",)))
    s11, l11 = ER.read_state(SLUG), E.status_lines(SLUG)[-1]
    ok(rc == 1 and (s11["step"], s11["error"]) == ("stopped", "check") and l11.startswith("EDITOR RENDER: the video the member rendered in the Editor window was NOT delivered")
       and "editor_render.log" in l11 and "--only" in l11,
       "a finished video the tool's last check refuses is not delivered - its own code, and app.status show tells Claude where the reason is")
    src5 = read("app", "editor_render.py")
    ok("cloud" not in src5.lower().replace("paid cloud render", "") and "fastx" not in src5 and "videopost" not in src5 and "yt_dlp" not in src5
       and src5.count("subprocess.run(") == 1, "the run starts only the three commands: never a Cloud render, a Fast export, a post or a download")
    clean5()
    os.remove(rsp)
    put(plan_p, pl5)
    os.utime(os.path.join(d, "plan.json"), None)
    E.approve(SLUG, False)
    ok(E.timeline(SLUG)["phase"] == "ready" and E.timeline(SLUG)["render"] is None, "(the fake project is back where it was: ready, never rendered)")
    try:
        E.approve("ed-nofile-0002/..", True); r = "accepted"
    except E.Bad as e:
        r = e.code
    ok(r == "slug" and why("ed-waiting-0003") == ("not_ready", 409, "no_plan"), "no approval for a slug that is a path, or before there is a plan")
    j = json.load(open(jp, encoding="utf-8"))
    put(jp, {**j, "options": {**j["options"], "runner": "autopilot", "autopilot": "x"}})
    ok(E.timeline(SLUG)["auto"] is True and E.timeline(SLUG)["ready"] is False and why() == ("not_ready", 409, "auto"),
       "a video the studio makes by itself (Autopilot) is never waiting for an approval")
    put(jp, {**j, "stage": "render"})
    ok(E.timeline(SLUG)["phase"] == "rendering" and why() == ("not_ready", 409, "rendering"), "a video that renders: step 3, nothing to approve")
    put(os.path.join(d, "out", f"{SLUG}_sd.mp4"), MP4)
    put(jp, {**j, "status": "done", "video": f"{SLUG}/out/{SLUG}_sd.mp4"})
    td = E.timeline(SLUG)
    ok(td["phase"] == "done" and td["step"] == 3 and td["video"] and td["video"]["post"] == f"{SLUG}/out/{SLUG}_sd.mp4" and td["progress"]["pct"] == 100
       and E.video(SLUG).endswith("_sd.mp4") and why() == ("not_ready", 409, "done"),
       "a finished video: the preview's file is the request's own video, its Post on YouTube link is /#post:<video>")
    put(jp, {**j, "status": "done", "video": "projects/" + f"{SLUG}/out/{SLUG}_sd.mp4"})
    ok(E.timeline(SLUG)["video"]["post"] == f"{SLUG}/out/{SLUG}_sd.mp4", "... also when the path was given from the tool's folder")
    put(jp, {**j, "video": f"{SLUG}/out/{SLUG}_sd.mp4", "editor": {"approved_at": T0 - 5000}})     # (work began again after that video)
    tr = E.timeline(SLUG)
    ok(tr["approved_at"] is None and tr["phase"] == "ready" and E.status_lines(SLUG) == [],
       "an approval older than the request's finished video was for that earlier round: the new round is not approved")
    os.utime(os.path.join(d, "out", f"{SLUG}_sd.mp4"), (T0 - 9000, T0 - 9000))
    ok(E.timeline(SLUG)["approved_at"] == T0 - 5000 and E.timeline(SLUG)["phase"] == "approved" and len(E.status_lines(SLUG)) == 1,
       "... an approval given after it counts")
    os.remove(os.path.join(d, "out", f"{SLUG}_sd.mp4"))
    put(jp, j)

    # ---- the member's OWN picture / clip on a shot (studio/ownshot.py; the window's drop zone)
    from studio import ownshot as OS
    from studio import footage as FP6
    OS.PROJ = PROJ
    own_d = os.path.join(TMP, "own")
    os.makedirs(own_d, exist_ok=True)
    clip6, pic6, short6, txt6 = (os.path.join(own_d, n) for n in ("my clip.mov", "my photo.png", "short.mp4", "notes.txt"))
    with open(txt6, "w", encoding="utf-8") as fh:
        fh.write("no clip at all")
    can6 = bool(FFMPEG) and ff("-f", "lavfi", "-i", "testsrc=size=640x360:rate=24", "-t", "6", "-pix_fmt", "yuv420p", clip6) \
        and ff("-f", "lavfi", "-i", "testsrc=size=640x480:rate=1", "-frames:v", "1", "-update", "1", pic6) \
        and ff("-f", "lavfi", "-i", "testsrc=size=320x240:rate=24", "-t", "0.5", "-pix_fmt", "yuv420p", short6)
    sp6, pp6, media6 = os.path.join(d, "sources.json"), os.path.join(d, "plan.json"), os.path.join(d, "media")
    ok(FP6.right_of({"platform": "own", "file": "media/own_shot_4_1.mp4", "license": "your own file", "own": True}) == "free"
       and FP6.source_of({"platform": "own", "file": "m.mp4"}) == "your own files" and "your own files" in FP6.SOURCES
       and FP6.right_of({"platform": "ai-image", "kind": "image", "file": "m.jpg", "ai": True, "license": "own picture (made with AI on Arena)"}) == "free"
       and FP6.right_of({"platform": "youtube", "file": "m.mp4", "license": None}) == "clip",
       "the footage report counts the member's own file (and a picture the channel made) as theirs - never as 'no free licence'")
    SL6, RV6, OSRC = read("studio", "slice.py"), read("studio", "review.py"), read("studio", "ownshot.py")
    ok("ownshot.apply(slug)" in SL6 and SL6.index("ownshot.apply(slug)") > SL6.index("aibroll.apply(slug)") and "_OWN.apply(slug)" in RV6
       and RV6.index("_OWN.apply(slug)") < RV6.index('cand = [s for s in plan["shots"]') and '(reg.get(str(s["id"])) or {}).get("platform") != "own"' in RV6,
       "the render applies the member's own files first (after the AI pictures), the review applies them before it looks - and never judges a shot that holds one")
    from studio import communitylib as CL6, smartlib as SM6
    ok("own" not in CL6.PUBLIC and CL6.why_not({"platform": "own", "url": "", "file": "media/own_shot_4_1.mp4"}) and "own" not in SM6.KINDS,
       "a member's own file never leaves this PC: the community library takes public sources only, the Smart finder never stores it")
    ok(OSRC.splitlines()[0].startswith("# " + NOTICE) and LIC.search(OSRC) and "subprocess" in OSRC and "shell=True" not in OSRC and "urlopen" not in OSRC and "requests" not in OSRC,
       "studio/ownshot.py: the licence notice and check; it reads a file of this PC by its bytes (ffprobe / ffmpeg, no shell) - never a link, never a download")
    if not can6:
        note("(no ffmpeg here: the own-file checks that need a real clip and picture are skipped)")
    else:
        reg0, plan0 = json.load(open(sp6, encoding="utf-8")), json.load(open(pp6, encoding="utf-8"))

        def bad6(fn, *a, **k):
            try:
                fn(*a, **k)
                return None
            except E.Bad as e:
                return (e.code, e.status, e.why)

        r6 = E.own_add(SLUG, 4, clip6, filename="my clip.mov", start=1.0)
        t6 = E.timeline(SLUG)
        x4 = next(s for s in t6["shots"] if s["id"] == 4)
        reg6 = json.load(open(sp6, encoding="utf-8"))
        f4 = os.path.join(d, *reg6["4"]["file"].split("/"))
        ok(r6["kind"] == "video" and r6["applied"] is True and x4.get("own") is True and x4["kind"] == "video" and x4["source"]["title"] == "your own file: my clip.mov"
           and not x4.get("unfree") and reg6["4"]["platform"] == "own" and reg6["4"]["channel"] == "" and reg6["4"]["file"].startswith("media/own_shot_4_")
           and os.path.getsize(f4) > 1000 and 2.5 <= reg6["4"]["to"] <= 3.0 and os.path.getsize(clip6) > 1000 and not os.path.exists(f4 + ".tmp"),
           f"a clip of the member's own on a shot: cut to that shot's length + a short handle ({reg6['4']['to']} s for a 1.6 s shot), its row says it is theirs, "
           "no channel (no source tag is ever drawn on it) - and their own file is left as it was")
        ok(any(x.startswith("OWN FOOTAGE: the member put their own picture / clip on shot 4 ") and "never search, judge or replace that shot" in x for x in E.status_lines(SLUG)),
           "app.status show tells Claude which shots hold the member's own file - never searched, judged or replaced")
        found6 = {"platform": "youtube", "title": "found later", "channel": "Yard", "file": "media/shot_4.mp4", "kind": "video", "license": None, "from": 3, "to": 9}
        put(sp6, dict(reg6, **{"4": found6}))
        n6 = OS.apply(SLUG)
        ok(n6 == 1 and json.load(open(sp6, encoding="utf-8"))["4"].get("own") is True,
           "a footage search that wrote over that shot since never wins: apply - before every render, before every review - puts the member's file back")
        busy6, OS._busy = OS._busy, (lambda slug: True)                   # (a footage search holds the project)
        raw_s, raw_p = open(sp6, "rb").read(), open(pp6, "rb").read()
        r7 = E.own_add(SLUG, 1, pic6, filename="my photo.png")
        same6 = open(sp6, "rb").read() == raw_s and open(pp6, "rb").read() == raw_p
        x1 = next(s for s in E.timeline(SLUG)["shots"] if s["id"] == 1)
        OS._busy = busy6
        ok(r7["kind"] == "image" and r7["applied"] is False and same6 and x1.get("own") is True and x1["kind"] == "photo",
           "while a footage search holds the project nothing of its files is written - the record waits, and the window shows the member's picture already")
        n7 = OS.apply(SLUG)
        kinds7 = {str(s.get("id")): s.get("kind") for s in json.load(open(pp6, encoding="utf-8"))["shots"] if isinstance(s, dict)}
        ok(n7 == 2 and json.load(open(sp6, encoding="utf-8"))["1"]["platform"] == "own" and kinds7["1"] == "image" and kinds7["4"] == "video",
           "... and it is written once the search has ended: a picture makes its shot a still (the renderer moves it slowly), a clip a video")
        b_txt, b_short = bad6(E.own_add, SLUG, 4, txt6), bad6(E.own_add, SLUG, 1, short6)
        b_card, b_none, b_path = bad6(E.own_add, SLUG, 3, pic6), bad6(E.own_add, SLUG, 99, pic6), bad6(E.own_add, SLUG, "../x", pic6)
        ok(b_txt == ("own_type", 400, None) and b_short and b_short[:2] == ("own_short", 400) and b_short[2]["have"] == 0.5 and 1.0 <= b_short[2]["need"] <= 1.2
           and b_card == ("own_graphic", 409, None) and b_none == ("shot", 404, None) and b_path == ("shot", 404, None),
           f"refused, each with its own reason: a file that is no picture or clip, a clip too short for its shot (it says the length it needs), a full-screen graphic, "
           f"a shot that is not in the plan ({b_txt}, {b_short}, {b_card}, {b_none}, {b_path})")
        try:
            OS.add(SLUG, "../x", pic6)
            path6 = False
        except OS.OwnError as e:
            path6 = e.code == "shot"
        ok(path6 and sorted(f for f in os.listdir(media6) if f.startswith("own_shot_")) == sorted(os.path.basename(json.load(open(sp6, encoding="utf-8"))[k]["file"]) for k in ("1", "4")),
           "a shot id is never taken as part of a path; one copy per shot lies in media/, under a name of ours")
        ER.write_state(SLUG, PROJ, at=round(time.time(), 1), pid=os.getpid(), step="render", error="", note="", qc="", sound="", video="", ended=None)
        b_run = bad6(E.own_add, SLUG, 4, pic6)
        os.remove(ER.state_path(SLUG, PROJ))
        ok(b_run == ("own_busy", 409, "rendering"), "while the video renders a shot's footage cannot be changed (the window says so)")
        c4 = E.own_clear(SLUG, 4)
        ok(c4 is True and json.load(open(sp6, encoding="utf-8"))["4"] == found6 and not any(f.startswith("own_shot_4_") for f in os.listdir(media6)),
           "Take it out: what the search had found for that shot is back, the member's copy is gone")
        c1 = E.own_clear(SLUG, 1)
        after6 = json.load(open(sp6, encoding="utf-8"))
        kinds8 = {str(s.get("id")): s.get("kind") for s in json.load(open(pp6, encoding="utf-8"))["shots"] if isinstance(s, dict)}
        ok(c1 is True and after6.get("1") == reg0.get("1") and kinds8["1"] == "video" and kinds8["4"] == "video" and E.own_clear(SLUG, 1) is False
           and not any(f.startswith("own_shot_") for f in os.listdir(media6)) and not any(x.startswith("OWN FOOTAGE") for x in E.status_lines(SLUG)),
           "... and a shot the picture had turned into a still is a video shot again")
        put(sp6, reg0)
        put(pp6, plan0)
        if os.path.exists(os.path.join(d, OS.STATE)):
            os.remove(os.path.join(d, OS.STATE))

    # ================================================================================================ 6. the console side
    print("6. the console side")

    def run(*a):
        out = io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out):
            try:
                E.main(list(a))
            except SystemExit as e:
                code = e.code
        return code, out.getvalue()

    na = E.note_add(SLUG, 4, "the hull from the side", ["something_else"])[0]["id"]
    code, out = run("notes", SLUG)
    ok(code == 0 and out.startswith(f"EDITOR NOTES - {SLUG}: 1 open, 1 done") and f"{na} | shot 4 (0:06-0:08) | show something else - \"the hull from the side\"" in out,
       "python -m app.editor notes <slug>")
    code, out = run("done", SLUG, na, "a", "side", "view")
    ok(code == 0 and out.strip() == f'{na} done - "a side view" (0 still open) - every note is done: the member can approve the timeline in the Editor window, or tell you',
       f"python -m app.editor done <slug> <note id> \"what I did\" ({out.strip()[:60]})")
    code, out = run("done", SLUG, "n77")
    ok(isinstance(code, str) and "has no note n77" in code, "... an unknown note id says which notes are open")
    code, out = run("status", SLUG)
    ok(code == 0 and "timeline: 4 of 4 shots have their footage, 1 graphic-only" in out and "notes: 0 open, 2 done" in out
       and "approved: NO - ready for it" in out and f"http://localhost:8765/editor#{SLUG}" in out, "python -m app.editor status <slug>: not approved, ready for it")
    E.approve_checked(SLUG)
    code, out = run("status", SLUG)
    ok("approved: YES, at " in out and "a paid Cloud render still needs its own yes" in out, "... approved, and when")
    code, out = run("status", "../outside")
    ok(isinstance(code, str) and "no request" in code and run("nothing")[0] == E.__doc__ and run("done", SLUG)[0] == E.__doc__, "a bad slug / a wrong command ends with a plain line")
    from app import status as ST                               # noqa: E402
    ST.PROJ = PROJ

    def show(slug):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                ST.main(["show", slug])
            except SystemExit as e:
                return f"EXIT {e.code}", out.getvalue()
        return "", out.getvalue()

    nb = E.note_add(SLUG, 1, "a calmer start")[0]["id"]        # (it takes the approval back)
    err, out = show(SLUG)
    one = f"EDITOR NOTES: 1 from the member wait - python -m app.editor notes {SLUG} (do them before the render, tick each with app.editor done)"
    ok(not err and out.count("EDITOR NOTES:") == 1 and one in out.splitlines() and "EDITOR: the member approved" not in out and "RULES" in out,
       "app.status show prints ONE EDITOR NOTES line while notes are open" + (f" ({err})" if err else ""))
    E.note_done(SLUG, nb, "a slow push-in")
    E.approve_checked(SLUG)
    err, out = show(SLUG)
    ok(not err and "EDITOR NOTES:" not in out and sum(1 for ln in out.splitlines() if ln.startswith("EDITOR: the member approved the timeline at ")) == 1
       and "(their go for the render on this PC; a paid Cloud render still needs its own yes)" in out, "... and ONE EDITOR line once the member approved")
    E.approve(SLUG, False)
    err, out = show(SLUG)
    ok(not err and "EDITOR" not in out, "... and nothing about the window for a request with neither")
    keep = E.status_lines
    E.status_lines = lambda *a, **k: 1 / 0
    try:
        err, out = show(SLUG)
    finally:
        E.status_lines = keep
    ok(not err and "RULES" in out and "EDITOR" not in out, "a failure of the window's lines can never stop show")
    src = read("app", "status.py")
    at_ = src.index("_ED.status_lines(slug, j)")
    ok("try:" in src[at_ - 400:at_] and "except (Exception, SystemExit):" in src[at_:at_ + 300] and src.index("def main(a):") < at_,
       "app/status.py: the lines are printed inside show, in a try / except of their own")

    class AO:                                                   # app.open's side, as open_window uses it - nothing real is started
        PORT, WAITING = 8765, "waiting"
        up, started, api = False, 0, 200

        @classmethod
        def running(cls):
            return cls.up

        @classmethod
        def start(cls):
            cls.started += 1
            cls.up = cls.start_gives is True
            return cls.start_gives

        @classmethod
        def _http(cls, path, **k):
            cls.asked = path
            cls.trail.append(path)
            return cls.api, {}

        @staticmethod
        def _still(port):
            return f"still starting on {port}"

    AO.start_gives, AO.trail = True, []
    said, ran, opened = [], [], []
    go = lambda slug=None, **k: E.open_window(slug, say=said.append, AO=AO, launch=ran.append, fallback=opened.append,          # noqa: E731
                                              **{"browser": lambda: ("Microsoft Edge", ["C:\\x\\msedge.exe"]), **k})
    ok(go(SLUG) == 0 and AO.started == 1 and ran == [["C:\\x\\msedge.exe", f"--app=http://localhost:8765/editor#{SLUG}"]]
       and AO.trail == ["/api/editor/projects", "/api/windows"] and "its own window" in said[-1] and not opened,
       "open <slug>: the studio is started first (app.open's own start), it is asked whether an Editor window is open (none here - "
       "tools/autostart_selftest.py has the open one), then <browser> --app=http://localhost:8765/editor#<slug>")
    ok(go() == 0 and AO.started == 1 and ran[-1] == ["C:\\x\\msedge.exe", "--app=http://localhost:8765/editor"], "open without a slug: the window on the member's newest video; a running studio is not started again")
    n_ran = len(ran)
    ok(go(SLUG, pane=True) == 0 and said[-1] == f"PANE: http://localhost:8765/editor#{SLUG}" and len(ran) == n_ran, "open --pane: only the PANE line (Claude's Browser pane goes there), nothing is opened")
    ok(go("no-such-request") == 2 and go("../outside") == 2 and go("ed-nofile-0002/..") == 2 and len(ran) == n_ran and "nothing was opened" in said[-1],
       "open with an unknown slug: exit 2, nothing started or opened")
    ok(go(SLUG, browser=lambda: ("Google Chrome", ["open", "-na", "Google Chrome", "--args"])) == 0
       and ran[-1] == ["open", "-na", "Google Chrome", "--args", f"--app=http://localhost:8765/editor#{SLUG}"], "macOS: open -na <browser> --args --app=<url>")
    ok(go(SLUG, browser=lambda: None) == 0 and opened == [f"http://localhost:8765/editor#{SLUG}"] and "default browser" in said[-1],
       "no Edge / Chrome on the PC: the page opens in the default browser, and it says so")
    AO.api = 404
    ok(go(SLUG) == 4 and "python -m app.open --restart" in said[-1] and len(ran) == n_ran + 1, "a studio that runs code from before the window: exit 4 + restart it, nothing opened")
    AO.api, AO.up, AO.start_gives = 200, False, "waiting"
    ok(go(SLUG) == 4 and said[-1] == "still starting on 8765", "a studio that is still starting: exit 4 with app.open's own line")
    AO.start_gives = False
    ok(go(SLUG) == 1 and "studio_server.log" in said[-1] and len(ran) == n_ran + 1, "a studio that does not start: exit 1, nothing opened")
    b = E.app_browser()
    ok(b is None or (isinstance(b[0], str) and isinstance(b[1], list) and b[1]), f"this PC's own browser for the window is looked up without starting it ({b[0] if b else 'none found'})")
    # the full studio in a window of its own (python -m app.open --app, the desktop icon) - and the window the RUNNING studio opens
    AO.up, AO.start_gives, AO.started = False, True, 0
    said2, ran2, opened2 = [], [], []
    stu = lambda **k: E.open_studio(say=said2.append, AO=AO, launch=ran2.append, fallback=opened2.append,                        # noqa: E731
                                    **{"browser": lambda: ("Microsoft Edge", ["C:\\x\\msedge.exe"]), **k})
    ok(stu() == 0 and AO.started == 1 and ran2 == [["C:\\x\\msedge.exe", "--app=http://localhost:8765/"]] and said2[-1].startswith("Studio window open: http://localhost:8765/")
       and "Install" not in said2[-1] and not opened2,
       "the full studio in a window of its own: the studio is started first, then <browser> --app=http://localhost:8765/")
    ok(stu(browser=lambda: None) == 0 and opened2 == ["http://localhost:8765/"] and "default browser" in said2[-1], "... no Edge / Chrome: the default browser, and it says so")
    AO.up, AO.start_gives = False, "waiting"
    w4 = stu()
    AO.start_gives = False
    ok(w4 == 4 and stu() == 1 and "studio_server.log" in said2[-1] and len(ran2) == 1, "... a studio still starting = exit 4, one that does not start = exit 1: nothing opened")
    AO.up, AO.start_gives = True, True
    ran3 = []
    ok(E.window_here(SLUG, 8766, browser=lambda: ("Google Chrome", ["chrome"]), launch=ran3.append) is True and ran3 == [["chrome", f"--app=http://localhost:8766/editor#{SLUG}"]]
       and E.window_here(None, 8765, browser=lambda: None, launch=ran3.append) is False and len(ran3) == 1
       and E.window_here(None, 8765, browser=lambda: ("Google Chrome", ["chrome"]), launch=lambda c: (_ for _ in ()).throw(OSError("no"))) is False,
       "the running studio opens the Editor window itself (the tab bar's Editor tab): True = its own window; no Edge / Chrome or a browser that does not start = False")
    seen_p = os.path.join(E.PROJ, ".editor_seen")
    had_seen = os.path.exists(seen_p)
    if had_seen:
        os.remove(seen_p)
    s0, s1, s2 = E.seen(mark=False), E.seen(), E.seen(mark=False)
    ok((s0, s1, s2) == (False, True, True) and os.path.isfile(seen_p), "the window remembers ONCE that this member opened it (projects/.editor_seen): the suggestions stop offering it")
    OPEN_PY = read("app", "open.py")
    ok('if "--app" in sys.argv and "--pane" not in sys.argv:' in OPEN_PY and "sys.exit(_ed.open_studio())" in OPEN_PY and "--app       the studio in a window of its own" in OPEN_PY
       and "webbrowser.open" not in PY.split("def open_window")[0],
       "python -m app.open --app = the studio in a window of its own (documented in its own help)")

    # ---- the desktop icon (app/shortcut.py): made with stand-ins - nothing lands on this PC's real desktop, no window opens
    from app import shortcut as SC                              # noqa: E402
    SC_PY = read("app", "shortcut.py")
    desk = os.path.join(TMP, "desk")
    os.makedirs(desk, exist_ok=True)
    sc_was = (SC.PROJ, SC.STATE, os.environ.get("YTA_DESKTOP"), SC._win_make, SC._mac_make)
    SC.PROJ, SC.STATE = os.path.join(TMP, "sc_state"), os.path.join(TMP, "sc_state", ".shortcuts.json")
    os.environ["YTA_DESKTOP"] = desk
    made_with = []

    def fake_make(path, kind):
        made_with.append((os.path.basename(path), kind))
        open(path, "w").close()

    try:
        ok(SC.on("editor") is False and SC.made("editor") is False and SC.path_of("editor") == os.path.join(desk, "The Reaper - Editor" + SC.EXT)
           and SC.path_of("studio") == os.path.join(desk, "The Reaper - Studio" + SC.EXT) and SC.path_of("nope") == "",
           "the icon: 'The Reaper - Editor' (and 'The Reaper - Studio') on the member's own Desktop - nowhere else")
        p1 = SC.add("editor", make=fake_make)
        ok(p1 == SC.path_of("editor") and os.path.isfile(p1) and SC.on("editor") and SC.made("editor") and made_with == [("The Reaper - Editor" + SC.EXT, "editor")]
           and SC._state()["editor"]["path"] == p1 and not SC.on("studio"), "add: the icon is made and remembered (projects/.shortcuts.json)")
        stray = os.path.join(desk, "My holiday" + SC.EXT)
        open(stray, "w").close()
        SC._save(dict(SC._state(), editor={"path": stray, "at": 1}))                  # a record that points at someone else's file
        n1 = SC.remove("editor")
        ok(n1 == 1 and not os.path.exists(p1) and os.path.isfile(stray) and not SC.on("editor") and SC.made("editor") and SC.remove("editor") == 0,
           "remove: only the tool's own icon, by its own name - a record that names another file never deletes it; taken off = still 'made' (never suggested twice)")
        os.environ["YTA_DESKTOP"] = os.path.join(TMP, "no-such-desktop")
        errs = []
        for kind, mk in (("editor", fake_make), ("nope", fake_make)):
            try:
                SC.add(kind, make=mk)
            except SC.Err as e:
                errs.append(e.code)
        os.environ["YTA_DESKTOP"] = desk
        try:
            SC.add("studio", make=lambda path, kind: None)                           # (the system refused: no file appeared)
        except SC.Err as e:
            errs.append(e.code)
        ok(errs == ["no_desktop", "kind", "failed"] and not SC.made("studio"), f"add says why it could not: no Desktop folder, an unknown icon, a file that never appeared ({errs})")
        mac = os.path.join(TMP, "x.command")
        SC._mac_make(mac, "editor")
        mb = open(mac, encoding="utf-8").read()
        ok(mb.startswith("#!/bin/bash\n") and "-m app.shortcut run editor || {" in mb and "Press any key to close this window" in mb and "\r" not in mb
           and '-m app.shortcut run {kind} || pause"' in SC_PY and "CreateShortcut($env:YTA_SC_LNK)" in SC_PY and "$s.WorkingDirectory=$env:YTA_SC_DIR" in SC_PY
           and "os.system" not in SC_PY and "shell=True" not in SC_PY,
           "what the icon runs: this copy's own python -m app.shortcut run <kind>, and the window STAYS open on a failure (|| pause / a key press) - "
           "paths go to Windows' shortcut object as environment values, never through a shell line")

        class FE:                                               # app.editor's side of run()
            codes, calls = [0], []

            @classmethod
            def open_window(cls, slug, say=print, new=False):
                cls.calls.append(("editor", slug))
                cls.new = new                                   # (the icon always opens a window: new=True)
                say("Editor window open")
                return cls.codes.pop(0) if len(cls.codes) > 1 else cls.codes[0]

            @classmethod
            def open_studio(cls, say=print):
                cls.calls.append(("studio", None))
                return cls.codes[0]

        class FA:
            up = True

            @classmethod
            def running(cls):
                return cls.up

        lines, naps = [], []
        r0 = SC.run("editor", say=lines.append, E=FE, AO=FA, sleep=naps.append)
        r0s = SC.run("studio", say=lines.append, E=FE, AO=FA, sleep=naps.append)
        ok(r0 == 0 and r0s == 0 and FE.calls == [("editor", None), ("studio", None)] and FE.new is True and "closes by itself" in lines[0] and not naps
           and not any("did not open" in x for x in lines),
           "run: the icon starts the studio and opens its window (the Editor - always a new one in front - / the full studio); all fine = nothing more to read")
        FE.codes, FE.calls, FA.up = [4, 0], [], False

        def nap(s):
            naps.append(s)
            FA.up = len(naps) >= 2

        r1 = SC.run("editor", say=lines.append, E=FE, AO=FA, sleep=nap)
        FE.codes, FA.up = [1], True
        lines2 = []
        r2 = SC.run("editor", say=lines2.append, E=FE, AO=FA, sleep=naps.append)
        ok(r1 == 0 and len(FE.calls) == 3 and naps == [5, 5] and r2 == 1 and "It did not open" in lines2[-1] and "open the editor" in lines2[-1],
           "run: a studio that is still starting gets one more try by itself; a real failure ends with what to tell Claude (exit code kept: the window stays open)")
        ok(SC.main(["status"]) == 0 and SC.can() == (os.name == "nt" or sys.platform == "darwin")
           and os.path.isfile(os.path.join(ROOT, "app", "static", "px", "editor.ico")) and os.path.isfile(os.path.join(ROOT, "app", "static", "px", "reaper.ico")),
           "status prints which icons are there; the two icon pictures ship with the studio")
    finally:
        SC.PROJ, SC.STATE = sc_was[0], sc_was[1]
        SC._win_make, SC._mac_make = sc_was[3], sc_was[4]
        if sc_was[2] is None:
            os.environ.pop("YTA_DESKTOP", None)
        else:
            os.environ["YTA_DESKTOP"] = sc_was[2]
    ok('from app import open as AO' in PY and "AO.running()" in PY and "AO.start()" in PY and "webbrowser.open" not in PY.split("def open_window")[0],
       "app/editor.py starts the studio through app.open's own running / start (no second way to start a studio)")

    # ================================================================================================ 7. the API (Flask's test client)
    print("7. the API")
    from app import server, jobs                               # noqa: E402
    jobs.PROJ = PROJ
    C = server.app.test_client()
    BASE = "http://localhost:8765"
    SAME = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty"}
    PAGE = {**SAME, "X-Studio": "1", "Origin": BASE}

    def get(u, h=SAME, **kw):
        r = C.get(u, headers=h, base_url=BASE, **kw)
        body = r.get_data()
        r.close()
        return r, body

    def post(u, body, h=PAGE, raw=None):
        r = C.post(u, data=raw if raw is not None else json.dumps(body), headers={**h, "Content-Type": "application/json"}, base_url=BASE)
        js = r.get_json(silent=True) or {}
        r.close()
        return r.status_code, js

    r, body = get("/editor")
    ok(r.status_code == 200 and r.mimetype == "text/html" and body.decode("utf-8").replace("\r\n", "\n") == HTML.replace("\r\n", "\n")
       and r.headers.get("Cache-Control") == "no-cache, must-revalidate", "GET /editor serves the page (never from a stale cache)")
    r, body = get("/static/editor_manifest.json")
    ok(r.status_code == 200 and r.mimetype == "application/json", "its manifest is served as JSON")
    put(os.path.join(PROJ, "ed-podcast-0005", "job.json"), {"slug": "ed-podcast-0005", "kind": "podcast", "status": "waiting", "created": T_BASE + 900})
    put(os.path.join(PROJ, "ed-sent-0006", "job.json"), {"slug": "ed-sent-0006", "status": "sent", "created": T_BASE + 901, "options": {}})
    put(os.path.join(PROJ, "bad name", "job.json"), {"slug": "bad name", "status": "waiting"})
    r, body = get("/api/editor/projects")
    rows = json.loads(body)["projects"]
    ok(r.status_code == 200 and [p["slug"] for p in rows] == ["ed-waiting-0003", "ed-evil-0004", "ed-nofile-0002", SLUG]
       and rows[3]["title"] == "Why harbours freeze" and rows[3]["style_name"] == "Documentary" and rows[3]["status"] == "running" and rows[3]["notes"] == 0,
       f"GET /api/editor/projects: this PC's b-roll requests, newest first - not another desk's, not one sent to the other PC ({[p['slug'] for p in rows]})")
    r, body = get(f"/api/editor/{SLUG}/timeline")
    tj = json.loads(body)
    ok(r.status_code == 200 and tj == json.loads(json.dumps(E.timeline(SLUG))) | {"progress": tj["progress"]} and len(tj["shots"]) == 5, "GET timeline = app.editor.timeline as JSON")
    r, body = get(f"/api/editor/{SLUG}/timeline?sig={tj['sig']}")
    ok(json.loads(body) == {"same": True, "sig": tj["sig"]}, "GET timeline?sig=<the last answer's> -> {same: true} while nothing changed")
    os.utime(os.path.join(d, "sources.json"), (time.time() + 5, time.time() + 5))
    r, body = get(f"/api/editor/{SLUG}/timeline?sig={tj['sig']}")
    ok("shots" in json.loads(body), "... and the whole timeline again once a file of the project changed")
    for u in (f"/api/editor/{SLUG}%2F..%2F..%2Foutside/timeline", "/api/editor/..%5Coutside/timeline", "/api/editor/C:%5Coutside/timeline", "/api/editor/../outside/timeline",
              "/api/editor/no-such-project/timeline", f"/api/editor/{SLUG}/thumb/..%2F1", f"/api/editor/{SLUG}/thumb/C:1", f"/api/editor/{SLUG}/clip/1.5",
              f"/api/editor/{SLUG}/clip/99", f"/api/editor/{EV}/clip/1", f"/api/editor/{EV}/clip/2", f"/api/editor/{EV}/video", "/api/editor/ed-waiting-0003/wave",
              f"/api/editor/{EV}/voice", "/api/editor/ed-waiting-0003/voice", "/api/editor/..%5Coutside/voice", f"/api/editor/{SLUG}%2F..%2F..%2Foutside/voice"):
        r, body = get(u)
        ok(r.status_code == 404 and MP4 not in body and b"KEY=1" not in body, f"GET {u} -> 404 ({r.status_code})")
    if REAL:
        calls = []
        real_run = E._run_ff
        E._run_ff = lambda a, timeout=60: (calls.append(a), real_run(a, timeout))[1]
        try:
            r, body = get(f"/api/editor/{SLUG}/thumb/1", {**SAME, "Sec-Fetch-Dest": "image"})
            cache = sorted(os.listdir(os.path.join(d, "_editor")))
            ok(r.status_code == 200 and r.mimetype == "image/jpeg" and body[:3] == b"\xff\xd8\xff" and len(calls) == 1
               and len(cache) == 1 and re.fullmatch(r"t_1_[0-9a-f]+-[0-9a-f]+\.jpg", cache[0]) and "max-age" in r.headers.get("Cache-Control", ""),
               f"GET thumb: a real frame of the shot's clip as a jpg, cached inside projects/<slug>/_editor/ ({cache})")
            r2, body2 = get(f"/api/editor/{SLUG}/thumb/1")
            ok(r2.status_code == 200 and body2 == body and len(calls) == 1, "... made ONCE: the second request reads the cached file (no ffmpeg)")
            r, body = get(f"/api/editor/{SLUG}/thumb/2")
            ok(r.status_code == 200 and body[:3] == b"\xff\xd8\xff", "a photo's thumbnail")
            os.utime(os.path.join(d, "media", "shot_1.mp4"), (time.time() + 9, time.time() + 9))
            r, body = get(f"/api/editor/{SLUG}/thumb/1")
            cache = sorted(f for f in os.listdir(os.path.join(d, "_editor")) if f.startswith("t_1_"))
            ok(r.status_code == 200 and len(cache) == 1 and len(calls) == 3, "a shot whose clip changed gets a new thumbnail, the old one goes")
            r, body = get(f"/api/editor/{SLUG}/wave")
            ok(r.status_code == 200 and r.mimetype == "image/png" and body[:8] == b"\x89PNG\r\n\x1a\n" and any(f.startswith("wave_") for f in os.listdir(os.path.join(d, "_editor"))),
               "GET wave: the voice-over's waveform as ONE cached png (ffmpeg showwavespic)")
            n_calls = len(calls)
            get(f"/api/editor/{SLUG}/wave")
            ok(len(calls) == n_calls and "showwavespic" in " ".join(map(str, calls[-1])), "... made once")
        finally:
            E._run_ff = real_run
        r, body = get(f"/api/editor/{SLUG}/thumb/3")
        ok(r.status_code == 404 and json.loads(body) == {"error": "no_media"}, "a shot without footage has no thumbnail (404), never a stand-in picture")
        r, body = get(f"/api/editor/{SLUG}/clip/1", {**SAME, "Range": "bytes=0-15"})
        ok(r.status_code == 206 and len(body) == 16 and r.mimetype == "video/mp4" and r.headers.get("Content-Range", "").startswith("bytes 0-15/"),
           "GET clip with a Range (the preview's player seeking) -> 206, video/mp4")
        r, body = get(f"/api/editor/{SLUG}/clip/2")
        ok(r.status_code == 200 and r.mimetype == "image/jpeg", "a photo shot's own picture")
    else:
        print("  --   skipped: no ffmpeg on this PC (thumbnails, the waveform, a real clip)")
    r, body = get(f"/api/editor/{SLUG}/voice", {**SAME, "Sec-Fetch-Dest": "audio", "Range": "bytes=0-15"})
    ok(r.status_code == 206 and len(body) == 16 and r.mimetype == "audio/wav" and r.headers.get("Content-Range", "").startswith("bytes 0-15/"),
       f"GET voice with a Range (Play the edit: the voice-over is its clock) -> 206, audio/wav ({r.status_code}, {r.mimetype})")
    ok(get(f"/api/editor/{SLUG}/voice", {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "audio", "Referer": "https://evil.example/"})[0].status_code == 403,
       "another web site's <audio> of the voice-over -> 403 (the studio's own guard)")
    HF = read("studio", "hf_build.py")
    ok(tj.get("clip_in") == E.CLIP_IN == 0.72 and re.search(r"^T = 0\.42\b", HF, re.M) and 'data-media-start="0.3"' in HF and (E.CLIP_HEAD, E.CLIP_LEAD) == (0.3, 0.42),
       "the timeline says where a shot's file stands when its shot starts (0.72 s): the render's own numbers (studio/hf_build.py: media start 0.3, T 0.42)")
    X = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "image", "Referer": "https://evil.example/"}
    r, body = get(f"/api/editor/{SLUG}/thumb/1", X)
    ok(r.status_code == 403, "another web site's <img> of a thumbnail -> 403 (the studio's own guard)")
    N0 = len(E.notes(SLUG))
    NOTE = {"shot": 2, "text": "from the page", "chips": ["too_long"]}
    ok(post(f"/api/editor/{SLUG}/note", NOTE, {**SAME, "Origin": BASE})[0] == 403, "POST note without the X-Studio header -> 403")
    ok(post(f"/api/editor/{SLUG}/note", NOTE, {"X-Studio": "1", "Origin": "https://evil.example"})[0] == 403, "POST note from another Origin -> 403")
    ok(post(f"/api/editor/{SLUG}/note", NOTE, {"X-Studio": "1", "Origin": "http://localhost.evil.example:8765"})[0] == 403, "POST note from a look-alike Origin -> 403")
    ok(post(f"/api/editor/{SLUG}/approve", {"on": True}, {**SAME, "Origin": BASE})[0] == 403 and post(f"/api/editor/{SLUG}/note/delete", {"id": "n1"}, {**SAME})[0] == 403,
       "POST approve / delete without the header -> 403")
    ok(len(E.notes(SLUG)) == N0 and "editor" not in json.load(open(jp, encoding="utf-8")), "... and none of them changed anything")
    ok(post(f"/api/editor/{SLUG}/note", None, raw=json.dumps({"text": "y" * 5000}))[0] == 400 and post(f"/api/editor/{SLUG}/note", None, raw="[1]")[0] == 400
       and post(f"/api/editor/{SLUG}/note", None, raw="{")[0] == 400 and len(E.notes(SLUG)) == N0, "a body over 4 KB, or that is no JSON object -> 400")
    st, js = post(f"/api/editor/{SLUG}/note", NOTE)
    ok(st == 200 and js["note"]["shot"] == 2 and js["note"]["chips"] == ["too_long"] and js["took_back"] is False and len(js["notes"]) == N0 + 1, "POST note from the page -> saved, the notes come back")
    ok(post(f"/api/editor/{SLUG}/note", {"shot": 77, "text": "x"}) == (404, {"error": "shot"}) and post(f"/api/editor/{SLUG}/note", {"text": ""}) == (400, {"error": "empty"})
       and post("/api/editor/no-such-project/note", {"text": "x"}) == (404, {"error": "slug"}), "its refusals are codes the page words (shot, empty, slug)")
    ok(post(f"/api/editor/{SLUG}/approve", {"on": True}) == (409, {"error": "not_ready", "why": "notes"}) and post(f"/api/editor/{SLUG}/approve", {"on": "yes"})[0] == 400,
       "POST approve while a note is open -> 409 not_ready (why: notes)")
    st, js = post(f"/api/editor/{SLUG}/note/delete", {"id": js["note"]["id"]})
    ok(st == 200 and len(js["notes"]) == N0 and post(f"/api/editor/{SLUG}/note/delete", {"id": "n404"}) == (404, {"error": "note"}), "POST note/delete: the member's own note is gone")
    for n in E.notes(SLUG):
        if not n.get("done"):
            E.note_done(SLUG, n["id"], "done")
    st, js = post(f"/api/editor/{SLUG}/approve", {"on": True})
    ok(st == 200 and js["approved_at"] and json.load(open(jp, encoding="utf-8")).get("editor") == {"approved_at": js["approved_at"]}, "POST approve on a ready timeline -> job.json has the block")
    st, js = post(f"/api/editor/{SLUG}/note", {"shot": 1, "text": "wait - one more"})
    ok(st == 200 and js["took_back"] is True and "editor" not in json.load(open(jp, encoding="utf-8")), "a note after it -> took_back: the approval is gone")
    E.note_delete(SLUG, js["note"]["id"])
    post(f"/api/editor/{SLUG}/approve", {"on": True})
    st, js = post(f"/api/editor/{SLUG}/approve", {"on": False})
    ok(st == 200 and js == {"approved_at": None} and "editor" not in json.load(open(jp, encoding="utf-8")), "POST approve {on: false} takes it back")
    # a voice heard before it is chosen: the pickers' free voices and My voices only, one fixed sentence, kept after the first time
    from studio import voices as V9
    lib9, V9.LIB = V9.LIB, os.path.join(TMP, "user_voices")
    os.makedirs(os.path.join(V9.LIB, "_samples"), exist_ok=True)
    with open(os.path.join(V9.LIB, "_samples", "en-US-AndrewNeural.mp3"), "wb") as fh:
        fh.write(b"ID3" + bytes(64))
    r9, body9 = get("/api/voices/sample?voice=en-US-AndrewNeural")
    r9b, _ = get("/api/voices/sample?voice=fish:abc123")
    r9c, _ = get("/api/voices/sample?voice=xx-YY-MadeUpNeural")
    r9d, _ = get("/api/voices/sample?voice=../../.env")
    V9.LIB = lib9
    VAPI = read("app", "voices_api.py")
    ok(r9.status_code == 200 and r9.mimetype == "audio/mpeg" and body9 == b"ID3" + bytes(64) and r9b.status_code == 404 and r9c.status_code == 404 and r9d.status_code == 404
       and "request.args.get(\"text\")" not in VAPI[VAPI.index("def sample():"):VAPI.index('@bp.get("/api/voices/<vid>/audio/<fname>")')],
       "GET /api/voices/sample: a free voice of the picker plays its kept sample; a Fish voice, a voice that is not in the picker and a path get nothing - and it never speaks a text a request sends")
    # the request form: HOME's own endpoint with the fields the page sends
    form = {"style": "documentary", "format": "long", "title": "Editor form", "channel": "Deep Earth", "auto": "on", "rules": "No captions.",
            "script": "A short test script about a frozen harbour. " * 4, "voice": "en-US-GuyNeural", "sfx": "on", "ai_broll": "0", "effort": "full", "niche": "ice harbours"}
    r = C.post("/api/upload", data=form, headers={"Origin": BASE}, content_type="multipart/form-data", base_url=BASE)
    nj = r.get_json() or {}
    r.close()
    made = json.load(open(os.path.join(PROJ, nj.get("slug") or "-", "job.json"), encoding="utf-8")) if nj.get("slug") else {}
    o = made.get("options") or {}
    ok(r.status_code == 200 and made.get("status") == "waiting" and o.get("runner") == "claude" and o.get("style") == "documentary" and o.get("format") == "long"
       and o.get("auto_approve") is True and o.get("sfx") is True and o.get("effort") == "full" and o.get("voice") == "en-US-GuyNeural" and o.get("rules") == "No captions."
       and o.get("channel") == "Deep Earth" and o.get("niche") == "ice harbours" and not o.get("ai_broll"),
       "the form's fields through HOME's POST /api/upload: a waiting request for Claude with the member's rules, channel badge and niche, sound effects on, Full effort, no AI images")
    r, body = get("/api/editor/projects")
    ok(json.loads(body)["projects"][0]["slug"] == nj.get("slug"), "... and the window's list shows it first")
    t_new = json.loads(get(f"/api/editor/{nj.get('slug')}/timeline")[1])
    ok(t_new["phase"] == "waiting" and t_new["say"]["make"] == f"make my video {nj.get('slug')}", "... with the sentence to type to Claude")
    if can6:                                                             # the member's own file: ONE multipart route + its clear
        ph6 = E.timeline(SLUG)["phase"]

        def own_post(h=PAGE, sid="1", src=pic6, name="my photo.png"):
            with open(src, "rb") as fh:
                rr = C.post(f"/api/editor/{SLUG}/shot/{sid}/own", data={"file": (fh, name), "start": "0"}, headers=h, content_type="multipart/form-data", base_url=BASE)
            jj = rr.get_json(silent=True) or {}
            rr.close()
            return rr.status_code, jj

        st_a, js_a = own_post()
        tmp6 = os.path.join(d, "_editor", "own_tmp")
        ok(ph6 not in ("done", "rendering") and st_a == 200 and js_a == {"shot": "1", "kind": "image", "applied": True} and os.listdir(tmp6) == []
           and next(s for s in E.timeline(SLUG)["shots"] if s["id"] == 1).get("own") is True,
           f"POST .../shot/<id>/own (multipart): the member's picture is on that shot, and the upload's own copy is gone ({ph6}, {st_a}, {js_a})")
        st_b, _ = own_post(h=SAME)
        st_c, js_c = own_post(src=txt6, name="notes.txt")
        st_d, js_d = own_post(sid="3")
        ok(st_b == 403 and (st_c, js_c) == (400, {"error": "own_type"}) and (st_d, js_d) == (409, {"error": "own_graphic"}) and os.listdir(tmp6) == [],
           "... never without the page's own header; a wrong file and a graphic shot are refused with their reason, nothing of them is left")
        st_e, js_e = post(f"/api/editor/{SLUG}/shot/1/own/clear", {})
        st_f, js_f = post(f"/api/editor/{SLUG}/shot/99/own/clear", {})
        ok((st_e, js_e) == (200, {"cleared": True}) and (st_f, js_f) == (404, {"error": "shot"})
           and not next(s for s in E.timeline(SLUG)["shots"] if s["id"] == 1).get("own") and not any(f.startswith("own_shot_") for f in os.listdir(media6)),
           f"POST .../own/clear takes it out; a shot that is not in the plan is refused ({st_e}, {js_e}, {st_f}, {js_f})")
        put(sp6, reg0)
        put(pp6, plan0)
        if os.path.exists(os.path.join(d, OS.STATE)):
            os.remove(os.path.join(d, OS.STATE))
    # the tab bar's Editor tab (the running studio opens the window) + the desktop icon - with stand-ins: no window, no real desktop
    real_here, opened_here = E.window_here, []
    E.window_here = lambda slug=None, port=8765, **k: (opened_here.append((slug, port)), True)[1]
    SC.PROJ, SC.STATE = os.path.join(TMP, "sc_api"), os.path.join(TMP, "sc_api", ".shortcuts.json")
    desk2 = os.path.join(TMP, "desk_api")
    os.makedirs(desk2, exist_ok=True)
    env_was, mk_was = os.environ.get("YTA_DESKTOP"), (SC._win_make, SC._mac_make)
    os.environ["YTA_DESKTOP"] = desk2
    SC._win_make = SC._mac_make = lambda path, kind: open(path, "w").close()
    try:
        st_o, js_o = post("/api/editor/open", {})
        st_o2, js_o2 = post("/api/editor/open", {"slug": SLUG})
        st_o3, _ = post("/api/editor/open", {"slug": "../x"})
        st_o4, _ = post("/api/editor/open", {}, h={**SAME, "Origin": BASE})
        st_o5, _ = post("/api/editor/open", {}, h={**SAME, "X-Studio": "1", "Origin": "http://evil.example"})
        ok((st_o, js_o, st_o2, js_o2) == (200, {"window": True}, 200, {"window": True}) and opened_here == [(None, 8765), (SLUG, 8765)]
           and (st_o3, st_o4, st_o5) == (404, 403, 403) and len(opened_here) == 2,
           "POST /api/editor/open: the studio opens the Editor window on this PC (its own port, an optional video); a bad name, a call "
           f"without the page's header or from another site opens nothing ({st_o3}, {st_o4}, {st_o5})")
        E.window_here = lambda slug=None, port=8765, **k: False
        ok(post("/api/editor/open", {}) == (200, {"window": False}), "... no Edge / Chrome here: {window: false} - the page opens a browser tab itself")
        r_s, body_s = get("/api/editor/shortcut")
        can_now = os.name == "nt" or sys.platform == "darwin"
        s_on = post("/api/editor/shortcut", {"on": True})
        on_file = os.path.isfile(os.path.join(desk2, "The Reaper - Editor" + SC.EXT))
        s_state = json.loads(get("/api/editor/shortcut")[1])
        s_off = post("/api/editor/shortcut", {"on": False})
        s_bad = post("/api/editor/shortcut", {"on": "yes"})[0], post("/api/editor/shortcut", {"on": True}, h={**SAME, "Origin": BASE})[0]
        ok(r_s.status_code == 200 and json.loads(body_s) == {"can": can_now, "on": False} and r_s.headers.get("Cache-Control") == "no-store"
           and (s_on == (200, {"on": True}) and on_file and s_state == {"can": True, "on": True} and s_off == (200, {"on": False})
                and not os.path.exists(os.path.join(desk2, "The Reaper - Editor" + SC.EXT)) if can_now else s_on == (409, {"error": "os"}))
           and s_bad == (400, 403),
           "GET / POST /api/editor/shortcut: Settings puts the Editor's icon on the desktop and takes it off; a request names no path and no file")
    finally:
        E.window_here = real_here
        SC._win_make, SC._mac_make = mk_was
        SC.PROJ, SC.STATE = sc_was[0], sc_was[1]
        if env_was is None:
            os.environ.pop("YTA_DESKTOP", None)
        else:
            os.environ["YTA_DESKTOP"] = env_was
    API_PY = read("app", "editor_api.py")
    ok(API_PY.count('request.remote_addr not in ("127.0.0.1", "::1")') == 3 and "E.seen()" in API_PY.split('@bp.get("/editor")')[1].split("@bp.")[0]
       and 'request.remote_addr not in ("127.0.0.1", "::1")' in API_PY.split('def show_set():')[1].split("@bp.")[0],
       "a window or an icon is only ever made - and an open window only ever pointed at a video - for a request from this PC itself; "
       "serving the page marks the window as opened")
    eps = {r.endpoint for r in server.app.url_map.iter_rules() if set(r.methods) - {"GET", "HEAD", "OPTIONS"}}
    both = sorted(e for e in eps if (e in server.WORK) == (e in server.OPEN))
    mine_eps = {e for e in eps if e.startswith("editor.")}
    ok(not both and mine_eps == {"editor.note_add", "editor.note_delete", "editor.approval", "editor.render", "editor.own_add", "editor.own_clear",
                                 "editor.open_app", "editor.shortcut_set", "editor.autostart_set", "editor.show_set"}
       and {"editor.note_add", "editor.note_delete", "editor.approval", "editor.own_add", "editor.own_clear", "editor.open_app", "editor.shortcut_set",
            "editor.autostart_set", "editor.show_set"} <= server.OPEN
       and "editor.render" in server.WORK and "editor.render" not in server.OPEN,
       f"every POST route of the studio is in exactly one of WORK / OPEN; the window's notes, approval, icon and its open-with-Claude setting "
       f"(tools/autostart_selftest.py) are OPEN, its Render is WORK (a render is new work: it waits for the update like every other)"
       + (f" - {both}" if both else ""))
    launched = []
    real_launch = E._launch_render
    E._launch_render = lambda slug: (launched.append(slug), os.getpid())[1]
    try:
        ok(post(f"/api/editor/{SLUG}/render", {}, {**SAME, "Origin": BASE})[0] == 403 and post(f"/api/editor/{SLUG}/render", {}, {"X-Studio": "1", "Origin": "https://evil.example"})[0] == 403,
           "POST render without the X-Studio header, or from another Origin -> 403")
        code_r, js_r = post("/api/editor/ed-waiting-0003/render", {})
        ok((code_r, js_r.get("error"), js_r.get("why")) == (409, "not_ready", "no_plan") and not launched
           and not os.path.exists(os.path.join(PROJ, "ed-waiting-0003", "editor_render.json")),
           "POST render on a video with no plan yet -> 409 with the reason; nothing is started")
        ok(post("/api/editor/..%5Coutside/render", {})[0] == 404 and not launched, "POST render on a slug that is a path -> 404")
    finally:
        E._launch_render = real_launch
    srv = read("app", "server.py").replace("\r\n", "\n")
    regs = re.findall(r"^app\.register_blueprint\((\w+)\)", srv, re.M)
    open_at = srv.index("OPEN = {  # always allowed")
    ok(regs[-1] == "_editor_bp" and list(server.app.blueprints)[-1] == "editor" and srv[srv.index("\n", open_at) + 1:].lstrip().startswith('"editor.note_add", "editor.note_delete", "editor.approval",'),
       "app/server.py: the blueprint is registered last, the OPEN names are ONE line right after 'OPEN = {'")
    ok([f.__name__ for f in server.app.before_request_funcs[None]][:3] == ["_this_pc_only", "_update_gate", "_count_in"] and len(server.app.after_request_funcs.get(None, [])) == 1
       and not server.app.before_request_funcs.get("editor"), "the window adds no before / after request hook of its own")
    own_at = API.index("def own_add(slug, sid):")
    ok(API.count("request.files") == 1 and own_at < API.index("request.files") < API.index("def own_clear(slug, sid):") and 'uuid.uuid4().hex + ".upload"' in API
       and API.index("E.own_check(slug, sid)", own_at) < API.index("f.save(tmp)") < API.index("os.remove(tmp)") and "f.filename)" not in API.replace("os.path.basename(str(f.filename)", "")
       and ".env" not in PY.replace("(.env", "").replace(".env,", "") and "cookies" not in PY.lower().replace("a cookie file", ""),
       "the window's code reads ONE upload - the member's own picture / clip, in its one route: checked first, copied under a name of ours, removed after - no .env, no cookies")

    # ================================================================================================ 8. the page's script, in node
    print("8. the page's script on a stand-in page (node)")
    NODE = shutil.which("node")
    if not NODE:
        print("  --   skipped: node is not installed (the page is checked in a browser instead)")
    else:
        E.approve(SLUG, False)
        reg5 = dict(reg)
        reg5["5"] = {"platform": "none", "kind": "card", "file": None}
        put(os.path.join(d, "sources.json"), reg5)
        first = E.timeline(SLUG)                               # shot 5 has no footage yet
        put(os.path.join(d, "sources.json"), reg)
        second = E.timeline(SLUG)                              # ... now it has: ready for the approval
        E.approve_checked(SLUG)
        third = E.timeline(SLUG)                               # ... and approved
        E.approve(SLUG, False)
        ok((first["counts"]["n_empty"], first["ready"], second["ready"], second["phase"], third["phase"]) == (1, False, True, "ready", "approved"),
           "(the stand-in page gets the fake project at 3 moments: a shot without footage, ready, approved)")
        rn8 = {"on": True, "step": "sound", "at": T0, "error": "", "note": "", "qc": ""}
        fourth = dict(third, phase="rendering", ready=False, render=rn8)                                    # ... the window's render runs
        fifth = dict(third, render=dict(rn8, on=False, step="stopped", error="cut_off"), render_sound="auto")   # ... it stopped (and no sound is designed)
        eighth = dict(third, render=dict(rn8, on=False, step="stopped", error="check"))                     # ... rendered, but the last check refused it
        sixth = dict(third, phase="done", status="done", video={"v": "abc-1", "post": f"{SLUG}/out/{SLUG}_sd.mp4"},
                     render=dict(rn8, on=False, step="done", note="sound", qc="issues found - see render.log"))   # ... finished
        seventh = dict(sixth, render=dict(rn8, on=False, step="done", sound="auto"))                        # ... finished with the automatic sound
        ok(first["render"] is None and third["render"] is None, "(a video whose Render button was never pressed has no render block)")
        ok((first["render_sound"], second["render_sound"], third["render_sound"]) == (None, "designed", "designed") and third["say"]["sound"] == f"design the sound of my video {SLUG}",
           "the timeline says which sound a press of Render gives - only while the button can be pressed")
        data = {"slug": SLUG, "projects": E.projects(), "timelines": [first, second, third, fourth, fifth, sixth, seventh, eighth], "new_slug": "ed-waiting-0003", "waiting": E.timeline("ed-waiting-0003"),
                "styles": {"styles": [{"id": "documentary", "name": "Documentary", "niche": "Cinematic documentaries", "tagline": "x", "poster": "/static/styles/d.jpg", "preview": "/static/styles/d.mp4"},
                                      {"id": "my_style", "name": "My <own> style", "niche": "My niche", "user": True, "mine": True, "poster": None, "preview": None}], "formats": []}}
        put(os.path.join(TMP, "node", "data.json"), data)
        put(os.path.join(TMP, "node", "run.js"), NODE_RUN)
        r = subprocess.run([NODE, os.path.join(TMP, "node", "run.js"), ROOT.replace("\\", "/"), os.path.join(TMP, "node", "data.json").replace("\\", "/")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, cwd=TMP)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            res = None
        if not ok(res is not None and r.returncode == 0, "the page's script runs to the end on the stand-in page" + ("" if res is not None else f" - {(r.stderr or r.stdout).strip()[-600:]}")):
            res = []
        for good, what in res:
            ok(good, what)

    # ================================================================================================ 9. the skill
    print("9. the editor-window skill")
    sk_raw = open(os.path.join(ROOT, ".claude", "skills", "editor-window", "SKILL.md"), "rb").read().decode("utf-8")
    sk = sk_raw.replace("\r\n", "\n")
    size = len(sk.encode("utf-16-le")) // 2 + sk.count("\n")    # as Claude Code counts it on a Windows checkout (\r\n line ends)
    ok(size < 6000, f"the skill is {size:,} characters - under 6,000")
    m = re.match(r"---\n(.*?)\n---\n", sk, re.S)
    fm = dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M)) if m else {}
    desc = json.loads(fm.get("description", '""')) if fm.get("description", "").startswith('"') else fm.get("description", "")
    ok(fm.get("name") == "editor-window" and 20 <= len(desc) <= 1536 and "<" not in desc and ">" not in desc and not re.search(r"(?<!\\)\$\d", sk[m.end():] if m else ""),
       f"its frontmatter: the folder's name, a {len(desc)}-character description without < or >")
    ok("Papa Tahibou TALL owns this project" in open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read(),
       "the root project memory records the owner's authority")
    low = " ".join(sk.split())
    ok(all(w in desc for w in ('"open the editor"', '"show me the timeline"', '"let me see it before it renders"', "python -m app.editor")),
       "its description names the member's words (open the editor, show me the timeline, let me see it before it renders) and the command")
    ok("Your timeline is ready in the Editor window - play it, leave a note on any shot, then press Render my video (or tell me and I render it)" in low and "ONCE" in low
       and "run the sound-design pass" in low, "Claude says once that the timeline is ready - and designs the sound while the member looks, so their Render mixes its cues")
    ok(all(c in low for c in ("python -m app.editor open <slug>", "python -m app.editor notes <slug>", "python -m app.editor done <slug> <note id>", "python -m app.editor status <slug>")),
       "how the window is opened, how notes are read and ticked, how the approval is read")
    ok("go for the render on THIS PC" in low and "NEVER a yes to a paid Cloud render" in low and "posting" in low and "never edits by itself" in low,
       "what the approval means (the render on this PC - never a paid Cloud render, never posting) and that the window never edits by itself")
    ok("**Render my video**" in low and "BY THE STUDIO" in low and "`EDITOR RENDER: ...`" in low and "NEVER start a second render or sound pass" in low
       and '"design the sound of my video <slug>"' in low and "no new render" in low and "More choices" in low
       and "three ways to a style" in low and "REAPER STYLE" in low and '"reap the style of this channel <link>"' in low and "video-reaper skill" in low
       and "`python -m app.shortcut add`" in low and "`python -m app.open --app`" in low,
       "the skill says what the Render button runs, that Claude never starts a second render under it, how the designed sound still comes after an automatic one - and that the window's request has HOME's choices")
    ok("python -m studio.ownshot add <slug> <shot> <file> [--start <s>]" in low and "`OWN FOOTAGE: ...`" in low and "never search, judge or replace those shots" in low
       and "python -m studio.ownshot" in desc and "OWN FOOTAGE" in desc,
       "the skill says how a member's own file goes on a shot (the panel, or the chat's command) - and that such a shot is never searched, judged or replaced")
    ok("**Play the edit** (Space)" in low and "rough cut" in low and "graphics are only named" in low,
       "the skill says what Play the edit is: the whole video as a rough cut - the graphics are only named, the sound comes with the render")
    ok("**CapCut / Premiere Pro** (a box under the preview, their own click): HOME's Fast export of a ready timeline (minutes; it says why not yet" in low
       and "HOME's exports of a finished video. You start one only when asked." in low
       and "NEVER a yes to a paid Cloud render (its own yes to the quoted price), to Fast export or to posting" in low,
       "the skill says the window's CapCut / Premiere Pro box starts HOME's exports by the member's own click - Claude starts one only when asked, an approval is no yes to it")
    py9, er9 = " ".join(read("app", "editor.py").split()), " ".join(read("app", "editor_render.py").split())
    ok("starts only from the window's own export box - HOME's POST /api/fastexport, by the member's click - never from this button" in py9
       and "the window's own CapCut / Premiere Pro box starts that one, by the member's click: HOME's POST /api/fastexport" in er9,
       "app/editor.py and app/editor_render.py say where a Fast export starts now: the window's own box, by the member's click - never the Render button")
    wn9 = json.loads(read("library", "whatsnew.json"))
    i9 = next((k for k, x in enumerate(wn9) if x["id"] == "2026-11-30-editor-play"), None)
    fix9 = next((k for k, x in enumerate(wn9) if x["title"].lower().startswith("fix")), len(wn9))
    ok(i9 is not None and i9 < fix9 and wn9[i9 - 1]["id"] == "2026-11-30-editor-window" and len(wn9[i9]["items"]) >= 3 and wn9[i9].get("try")
       and "rough cut" in " ".join(wn9[i9]["items"]), "What's new: the Play entry right after the Editor window's, among the features (above every Fix), and it says it is a rough cut")
    r9 = wn9[i9 + 1]
    ok(r9["id"] == "2026-11-30-editor-render" and i9 + 1 < fix9 and len(r9["items"]) >= 3 and r9.get("try") and "Render my video" in r9["items"][0]
       and "automatic" in " ".join(r9["items"]) and "More choices" in " ".join(r9["items"]) and "no free licence" in " ".join(r9["items"]),
       "What's new: the Render entry right after it - the button, which sound the video gets (said honestly), Download / Post, the footage-rights line, and HOME's choices in the window")
    o9 = wn9[i9 + 2]
    ok(o9["id"] == "2026-11-30-editor-own" and i9 + 2 < fix9 and len(o9["items"]) >= 3 and o9.get("try") and "your own picture or video clip" in o9["items"][0]
       and "Hear this voice" in " ".join(o9["items"]) and "you see the price first" in " ".join(o9["items"]),
       "What's new: the own-file entry right after it - your own picture or clip on a shot, the voice sample, the other ways to render")
    w9 = wn9[i9 + 3]
    ok(w9["id"] == "2026-11-30-editor-ways" and i9 + 3 < fix9 and len(w9["items"]) >= 3 and w9.get("try") and "Let the Reaper build my style" in w9["items"][0]
       and "Clone a style from a channel" in " ".join(w9["items"]) and "Settings" in " ".join(w9["items"]),
       "What's new: the three ways to a style and the Settings button, right after it")
    ok("press Play to watch the whole edit" in read("library", "suggest.json"), "the Editor window's suggestion names the Play too")
    w10 = wn9[i9 + 4]
    ok(w10["id"] == "2026-11-30-editor-desktop" and i9 + 4 < fix9 and len(w10["items"]) >= 3 and w10.get("try") and "desktop" in w10["title"].lower()
       and "Editor tab" in " ".join(w10["items"]) and "Hear this voice" in " ".join(w10["items"]),
       "What's new: the Editor tab, the desktop icon, the question at a video's start, Hear this voice on HOME - right after it")
    TABS_JS = read("app", "static", "tabs.js")
    IDX = read("app", "static", "index.html")
    bars = {"index.html": IDX, "gta6.html": read("app", "static", "gta6.html"), "ideation.html": read("app", "static", "ideation.html"),
            "assistant.html": read("app", "static", "assistant.html")}
    order = {n: re.findall(r'data-f="(\w+)"', re.search(r'<nav id="nav"[^>]*>(.*?)</nav>', s, re.S).group(1))[:7] for n, s in bars.items()}
    ok(all(o == ["cat", "gta6", "ri", "anim", "idea", "editor", "reap"] for o in order.values())
       and '<button data-f="editor" id="tEditor" type="button" title="' in IDX
       and all('<a data-f="editor" href="/editor" target="_blank" rel="noopener" title="' in s for n, s in bars.items() if n != "index.html")
       and all(s.count('data-i18n="nav.editor">Editor</span><em class="hot">NEW</em>') == 1 for s in bars.values()),
       f"the tab bar of the four studio pages has an Editor tab, right after the owner's first five ({order['index.html']})")
    ok('closest(\'#nav [data-f="editor"], #navMoreMenu [data-f="editor"]\')' in TABS_JS and 'fetch("/api/editor/open", { method: "POST", headers: { "Content-Type": "application/json", "X-Studio": "1" }, body: "{}" })' in TABS_JS
       and 'if (!own) window.open("/editor", "_blank", "noopener");' in TABS_JS and "e.preventDefault();" in TABS_JS,
       "the Editor tab opens the Editor in a window of its own (the studio starts it); when it cannot, a browser tab")
    MV_JS = read("app", "static", "myvoices.js")
    ok('<button type="button" class="ghost" id="cHear" data-i18n="ed.new.hear">' in IDX and 'MyVoices.hearButton($("#cVoice"),$("#cHear"),$("#cHearMsg"))' in IDX
       and "MV.hearButton = function (sel, btn, msg)" in MV_JS and '"/api/voices/sample?voice=" + encodeURIComponent(sel.value)' in MV_JS,
       "HOME's script tab has Hear this voice next to its voice picker (the same sample route as the window's)")
    ok(os.path.isdir(os.path.join(ROOT, ".claude", "skills", "make-video")) and os.path.isdir(os.path.join(ROOT, ".claude", "skills", "youtube-post"))
       and all(os.path.isfile(os.path.join(ROOT, *mod.split(".")) + ".py") for mod in re.findall(r"python -m ((?:app|studio)\.\w+)", sk)),
       "every skill and every command it names exists")
    ok(not os.path.exists(os.path.join(ROOT, "projects", SLUG)) and E.PROJ.startswith(TMP) and jobs.PROJ.startswith(TMP), "nothing was written outside the temp folder")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
