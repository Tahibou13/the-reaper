"""The Niche window's page (2026-12-01) - app/static/nicheapp.html + nicheapp.js + nicheapp_manifest.json, the niche-app place, its
language lines and the guarded lines that keep framed pages inside it - fully offline: no studio started, no browser, no window, no
network (Flask's test client; the page's script runs in node on a stand-in page with fake answers).

    .venv\\Scripts\\python.exe tools\\nicheapp_page_selftest.py      -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

 1. the files: the licence line, i18n.js first and focus.js right after it, ask.js / copytext.js / membership.js (the #mbBar strip
    under the top bar), nicheboard.js loaded before nicheapp.js (a missing file = its panels stay hidden), ONE frame, the 4 mount
    points hidden, no tab bar, the manifest (its icon px/reaper.png), no confirm / alert / prompt, no inline handler, logical CSS,
    CRLF; the script reads /api/feeds only with ?auto=0, never /api/alerts or /api/autopilot, posts with the X-Studio header
 2. the place niche-app: /nicheapp#focus=niche-steps, its anchor in the page
 3. the language lines: na.bar / na.step / na.set / na.err as whole lines right after "common.ok" in all 7 files (CRLF, each file's
    own indent), the same keys everywhere, every key used by the page, every key the page asks for exists, the sentences for
    Claude stay English (make my shorts / make my short / make my stickman), no step line promises a ranking by views per hour
 4. the studio serves the page (its static route; GET /nicheapp once that route is in) and every page its frame shows
 5. the page's script in node: the router (#find #watch #study #topic #make and Ideation's names), one page at a time (after its
    first load the frame is only ever replaced: nothing goes into the browser's history), the header hidden in the frame, a framed
    page that leaves the 5 steps (a new tab, the step's page back), target=_parent / _top links, the frame's own #part, the pill
    (running work, waiting for your Claude + the sentence to copy, offline, a 423 never asked again, /api/niche only while no Niche
    Finder page is shown - the niche part dropped while one is, a slow answer too, and read again at once after it), the next-step
    button, Open the Editor (window / tab / 423 / offline / a blocked tab) and a Short's sentence by its engine, the niche picker,
    the gear (typed text is asked about before a language reloads the window), the focus hand-off - without the research board,
    with a fake one (mount / show / niche, the panels) and with one whose mount throws
 6. the guarded lines in scripts.html (goTop), voices.html (its _parent links) and niche.html (#run=<rid>) in node / read
"""
import glob, json, os, re, shutil, socket, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="nicheapp_page_selftest_")
STATIC = os.path.join(ROOT, "app", "static")
LANGS = ("en", "de", "es", "pt-BR", "fr", "nl", "ar")
NOTICE = "The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE."
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return bool(cond)


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as fh:
        return fh.read()


def raw(*p):
    with open(os.path.join(ROOT, *p), "rb") as fh:
        return fh.read()


def code_of(src):
    """a script without its // and /* */ comments (strings kept as they are) - what it does, not what its notes say"""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c == "/" and src[i + 1:i + 2] == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and src[i + 1:i + 2] == "*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c in "'\"`":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1])
            i = j + 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


HTML, JS, MAN = read("app", "static", "nicheapp.html"), read("app", "static", "nicheapp.js"), read("app", "static", "nicheapp_manifest.json")

# ================================================================================================ 1. the files
print("1. the files")
ok(HTML.startswith("<!doctype html>") and HTML.split("\n")[1].strip() == read("app", "static", "editor.html").split("\n")[1].strip()
   and NOTICE in HTML.split("\n")[1], "nicheapp.html: the doctype, then the licence comment line (editor.html's line 2)")
ok(JS.split("\n")[0] == read("app", "static", "tabs.js").split("\n")[0], "nicheapp.js: line 1 is tabs.js's licence line")
for name in ("nicheapp.html", "nicheapp.js", "nicheapp_manifest.json"):
    b = raw("app", "static", name)
    ok(b.count(b"\n") == b.count(b"\r\n") > 0 and b.endswith(b"\r\n"), f"{name}: CRLF line ends only (no lone \\n)")
head = HTML[:HTML.index("</head>")]
scripts_head = re.findall(r'<script[^>]*src="([^"]+)"', head)
ok(scripts_head[:2] == ["/static/i18n.js", "/static/focus.js"]
   and re.search(r'<script src="/static/i18n\.js"></script>[^\n]*\n<script src="/static/focus\.js"></script>', head),
   "i18n.js is the first script, focus.js right after it")
body_scripts = re.findall(r'<script src="(/static/[^"]+)"></script>', HTML[HTML.index("</head>"):])
ok(body_scripts == ["/static/ask.js", "/static/copytext.js", "/static/nicheboard.js", "/static/nicheapp.js", "/static/restart.js",
                    "/static/membership.js"],
   "the page loads ask.js, copytext.js, nicheboard.js BEFORE nicheapp.js (the board is there or not when the window starts), "
   "restart.js and membership.js - each once")
ok('id="nav"' not in HTML and "tabs.js" not in HTML and "bell.js" not in HTML, "no tab bar of the main studio (a window of its own)")
bar_at, mb_at = HTML.find('<div class="bar" role="banner">'), HTML.find('<div id="mbBar" data-mb="strip" hidden></div>')
ok(0 < bar_at < mb_at < HTML.find('<main class="stage"') and HTML.count('id="mbBar"') == 1,
   "#mbBar is a strip under the top bar, above the page shown (as in the Editor window)")
ok(HTML.count("<iframe") == 1 and 'id="frame"' in HTML and 'allow="clipboard-write"' in HTML, "ONE frame (one page at a time)")
for mid in ("vBoard", "vSaved", "chCard", "txPanel"):
    ok(re.search(r'<section class="panel" id="%s" hidden></section>' % mid, HTML) is not None, f"the mount point #{mid} is there, empty and hidden")
ok('data-focus="niche-steps"' in HTML and HTML.count("data-focus=") == 1, "the place's anchor: the 5 steps (data-focus=\"niche-steps\")")
steps = re.findall(r'<button type="button" class="step" role="tab" id="st-(\w+)" data-step="(\w+)"', HTML)
ok([s for s, _ in steps] == ["find", "watch", "study", "topic", "make"] and all(a == b for a, b in steps), "5 steps: find, watch, study, topic, make")
ids_js, ids_html = set(re.findall(r'\$\("([\w-]+)"\)', JS)), set(re.findall(r'\bid="([\w-]+)"', HTML))
ok(ids_js and ids_js <= ids_html, f"every element the script looks up is in the page {sorted(ids_js - ids_html)}")
man = json.loads(MAN)
ok(man.get("start_url") == "/nicheapp" and man.get("id") == "/nicheapp" and man.get("display") == "standalone"
   and [i.get("src") for i in man.get("icons", [])] == ["/static/px/reaper.png"] and os.path.isfile(os.path.join(STATIC, "px", "reaper.png"))
   and '<link rel="manifest" href="/static/nicheapp_manifest.json" />' in HTML and 'href="/static/px/reaper.png"' in HTML,
   "the app manifest: /nicheapp, standalone, its icon px/reaper.png (it exists), linked from the page")
NATIVE = re.compile(r"(?<![\w$.])(?:(?:window|self|globalThis|top|parent)\.)?(?:confirm|alert|prompt)\(")
code_only = code_of(JS)
ok(not NATIVE.search(HTML) and not NATIVE.search(code_only), "no confirm() / alert() / prompt(): say() from ask.js")
ok(not re.search(r"""\son[a-z]+=["']""", HTML) and not re.search(r"""\son[a-z]+=\\?["']""", code_only), "no inline handler (addEventListener only)")
PHYS = re.compile(r"(?<![\w-])(margin-left|margin-right|padding-left|padding-right|border-left|border-right|left|right|float)\s*:"
                  r"|text-align\s*:\s*(left|right)|\.style\.(left|right)\b")
ok(not PHYS.search(HTML) and not PHYS.search(JS), "logical CSS only (Arabic mirrors by itself)")
style = HTML[HTML.index("<style>"):HTML.index("</style>")]
bare = [c for c in re.findall(r"#[0-9a-fA-F]{3,8}\b", re.sub(r"var\([^()]*\)", "", re.sub(r":root\{[^}]*\}", "", style)))
        if c.lower() not in ("#1b1400", "#fff")]                 # (the classic tokens on :root; the dark text on the yellow button)
ok(not bare, f"colours are tokens with the classic value as fallback (no bare colour) {bare[:5]}")
calls = re.findall(r'"(/api/[^"]*)"', code_only)
feeds_calls = [c for c in calls if c.startswith("/api/feeds")]
ok(feeds_calls and all(c == "/api/feeds?auto=0" for c in feeds_calls),
   f"every read of /api/feeds carries ?auto=0 (never the call that starts a refresh) {sorted(set(calls))}")
ok(not any(c.startswith("/api/alerts") or re.match(r"/api/autopilot(?!/status)", c) for c in calls),
   "never GET /api/alerts or /api/autopilot (both hide feed items)")
ok(re.search(r'"X-Studio": "1"', code_only) and 'api("/api/editor/open", {})' in code_only, "the window's one POST (Open the Editor) carries the X-Studio header")
ok('querySelector(\'[data-focus="\' + n + \'"]\')' in code_only, "the window's own anchors are ringed here (focus hand-off)")
esc_m = re.search(r"const esc = v => String\(v == null \? \"\" : v\)\.replace\(/\[&<>\"'\]/g", JS)
ok(esc_m is not None, "its esc() escapes & < > \" and ' (security report 1, H-04)")

# ================================================================================================ 2. the place
print("2. the place")
import importlib.util
_spec = importlib.util.spec_from_file_location("yta_places_nicheapp_selftest", os.path.join(ROOT, "app", "places.py"))
PL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PL)
p = PL.resolve("niche-app")
ok(p["path"] == "/nicheapp" and p["src"] == "nicheapp.html" and p["focus"] == "niche-steps" and p["hash"] == "",
   "niche-app: path /nicheapp, src nicheapp.html, anchor niche-steps, no route (the window lands on its own step)")
ok(PL.pane_url("niche-app") == "http://localhost:8765/nicheapp#focus=niche-steps" and PL.at_text("niche-app").splitlines()[0]
   == "PANE: http://localhost:8765/nicheapp#focus=niche-steps", "pane_url / --at niche-app -> http://localhost:8765/nicheapp#focus=niche-steps")
ok("5 steps" in p["what"] and "Niche window" in p["what"] and "{}" not in p["what"], "its words name the Niche window and its 5 steps")

# ================================================================================================ 3. the language lines
print("3. the language lines")
ALL = {}
for code in LANGS:
    b = raw("app", "static", "i18n", code + ".json")
    lines = b.split(b"\r\n")
    ok(b.count(b"\n") == b.count(b"\r\n"), f"{code}.json: still CRLF only")
    try:
        ALL[code] = json.loads(b.decode("utf-8"))
    except ValueError as e:
        ok(False, f"{code}.json is valid JSON ({e})")
        continue
    i = next(k for k, ln in enumerate(lines) if ln.lstrip().startswith(b'"common.ok":'))
    j = i + 1
    while j < len(lines) and re.match(rb'\s*"na\.', lines[j]):
        j += 1
    block = [ln.decode("utf-8") for ln in lines[i + 1:j]]
    ind = "  " if code == "de" else " "
    ok(len(block) >= 50 and all(re.match(r'^%s"na\.(bar|step|set|err)\.[a-z0-9_.]+": ".*",$' % ind, ln) for ln in block)
       and lines[j].lstrip().startswith(b'"ed.page.title"'),
       f"{code}.json: {len(block)} na.bar / na.step / na.set / na.err lines right after \"common.ok\" (indent {len(ind)}), then the ed.* block")
    ALL[code + ":block"] = [json.loads("{" + ln.strip().rstrip(",") + "}") for ln in block]
en_keys = [list(d)[0] for d in ALL.get("en:block", [])]
for code in LANGS[1:]:
    ok([list(d)[0] for d in ALL.get(code + ":block", [])] == en_keys, f"{code}.json: the same keys in the same order as en.json")
used = set(re.findall(r'(?<![\w$.])(?:t|th|tn)\(\s*"(na\.[a-z0-9_.]+)"', JS)) | set(re.findall(r'data-i18n(?:-[a-z-]+)?="(na\.[a-z0-9_.]+)"', HTML))
ok(set(en_keys) == used, f"every na.* key is used by the page and every na.* key it uses is in en.json "
   f"(unused: {sorted(set(en_keys) - used)[:4]}, missing: {sorted(used - set(en_keys))[:4]})")
other = set(re.findall(r'(?<![\w$.])(?:t|th|tn)\(\s*"([a-z0-9_]+(?:\.[a-z0-9_-]+)+)"', JS)) - used
ok(all(k in ALL["en"] for k in other), f"the studio's other keys it reuses exist ({sorted(other)})")
keep = ["The Reaper", "Claude", "Niche Finder", "My feeds", "YouTube"]
bad = [(c, k) for c in LANGS for k in en_keys for n in keep
       if re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", ALL["en"][k]) and n not in ALL[c].get(k, "")]
ok(not bad, f"feature names stay English in every language {bad[:3]}")
CMDS = {"na.bar.cmd_niche": "process my niche requests", "na.bar.cmd_shorts": "make my shorts", "na.bar.cmd_short": "make my short",
        "na.bar.cmd_stickman": "make my stickman"}
ok(all(ALL[c].get(k) == v for c in LANGS for k, v in CMDS.items()),
   "the sentences for Claude stay as Claude reads them (process my niche requests / make my shorts / make my short / make my "
   "stickman) in every language")
ok(all("{cmd}" in ALL[c].get("na.bar.go_shorts", "") and "{send}" in ALL[c].get("na.bar.say_shorts", "") for c in LANGS),
   "a Short's button copies ITS sentence ({cmd}: a Shorts Studio / Stickman Studio request or a shorts-engine project) and its "
   "line says it is for after the Script Reaper's Send ({send})")
ok(all("Short" in ALL[c].get("na.step.hint_make", "") and "Claude" in ALL[c].get("na.step.hint_make", "") for c in LANGS),
   "step 5's line never promises a Short on the Editor's timeline (the Editor lists long videos; a Short is made in the Claude chat)")
RANKED = {"en": "per hour", "de": "pro Stunde", "es": "por hora", "pt-BR": "por hora", "fr": "par heure", "nl": "per uur", "ar": "في الساعة"}
ok(not [(c, k) for c in LANGS for k in en_keys if k.startswith("na.step.hint_") and RANKED[c] in ALL[c].get(k, "")],
   "no step line promises a ranking by views per hour (guessed for a video with no age, Shorts and long videos in one list, not "
   "the research board's own sorts)")

# ================================================================================================ 4. the studio serves it
print("4. the studio serves the page")
for _k, _sub in (("YTA_SCRIPT_LAB", "lab"), ("YTA_USER_STYLES", "user_styles"), ("YTA_AUTOPILOT_DIR", "autopilot"),
                 ("YTA_ANIMBUILDER_DIR", "animbuilder"), ("YTA_VIDEOPOST_DIR", "videopost"), ("YTA_LIVE_MEMORY_DIR", "live"),
                 ("YTA_SMARTLIB_DIR", "smart"), ("YTA_TEAM_HOME", "team"), ("YTA_TASTE_DIR", "taste"), ("YTA_SCENEMEM_DIR", "scenemem")):
    os.environ[_k] = os.path.join(TMP, _sub)
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["YTA_CLOUDKEYS_ENV"] = os.path.join(TMP, "cloud.env")


def _no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = _no_net
try:
    from app import server                                       # noqa: E402
    C = server.app.test_client()
    BASE, SAME = "http://localhost:8765", {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty"}

    def get(u):
        r = C.get(u, headers=SAME, base_url=BASE)
        body = r.get_data()
        r.close()
        return r.status_code, body, r.headers.get("Content-Type", "")

    for name in ("nicheapp.html", "nicheapp.js", "nicheapp_manifest.json", "px/reaper.png"):
        code, body, ct = get("/static/" + name)
        ok(code == 200 and body == raw("app", "static", *name.split("/")), f"GET /static/{name} -> 200, the file itself ({ct})")
    for path in ("/start", "/niche", "/feeds", "/autopilot", "/scripts", "/voices"):
        code, body, ct = get(path)
        ok(code == 200 and "text/html" in ct and b"/static/i18n.js" in body, f"GET {path} -> 200: the frame's page exists")
    rules = {r.rule for r in server.app.url_map.iter_rules()}
    if "/nicheapp" in rules:
        code, body, ct = get("/nicheapp")
        ok(code == 200 and b'data-focus="niche-steps"' in body, "GET /nicheapp -> 200, this page")
    else:
        print("  --   GET /nicheapp is the data builder's route (app/nicheapp_api.py), not in this copy yet: the page is served "
              "through /static/nicheapp.html here")
    ok("/api/alerts" in rules and "/api/editor/open" in rules and "/api/feeds" in rules,
       "the routes the window names exist (it calls /api/feeds?auto=0 and /api/editor/open, never /api/alerts)")
except BaseException as e:                                       # (a licence stop at import, a module this PC lacks ...)
    ok(False, f"the studio's Flask app loads here ({type(e).__name__}: {str(e)[:200]})")

# ================================================================================================ 5. the page's script in node
NODE_RUN = r'''
const fs = require("fs"), path = require("path");
const ROOT = process.argv[2], MODE = process.argv[3];          // MODE: none | board | broken (the research board)
const ORIGIN = "http://localhost:8765", NOW_S = Math.floor(Date.now() / 1000);
const out = [], check = (good, what) => out.push([!!good, MODE + ": " + what]);
const i18n = require(path.join(ROOT, "app/static/i18n.js"));
const en = JSON.parse(fs.readFileSync(path.join(ROOT, "app/static/i18n/en.json"), "utf8"));
const core = i18n.create("en", en, null), missing = [];
const strict = f => (k, ...a) => { if (!core.has(k)) missing.push(k); return f(k, ...a); };
const langSet = [];
let typedNow = false;                                          // (text typed in the window itself: I18N.typed())
global.t = strict(core.t); global.th = strict(core.th); global.tn = strict(core.tn);
global.I18N = Object.assign({}, core, { langs: i18n.LANGS, lang: "en", set: c => langSet.push(c), typed: () => typedNow });
const escH = v => String(v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const tick = async (n = 10) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };
class El {
  constructor(tag, id) {
    this.tagName = String(tag || "div").toUpperCase(); this.id = id || ""; this.children = []; this.parentNode = null; this._html = "";
    this.textContent = ""; this.hidden = false; this.className = ""; this.dataset = {}; this.attrs = {}; this.on = {}; this.value = "";
    this.disabled = false; this.title = ""; this.tabIndex = 0; this.style = {}; this.focused = 0; this.href = "";
    const me = this;
    this.classList = {
      list: () => me.className.split(/\s+/).filter(Boolean),
      contains: c => me.classList.list().includes(c),
      add: (...c) => { for (const x of c) if (!me.classList.contains(x)) me.className = (me.className + " " + x).trim(); },
      remove: (...c) => { me.className = me.classList.list().filter(x => !c.includes(x)).join(" "); },
      toggle: (c, on) => { on = on === undefined ? !me.classList.contains(c) : !!on; if (on) me.classList.add(c); else me.classList.remove(c); return on; },
    };
  }
  get innerHTML() { return this._html; }
  set innerHTML(v) { this._html = String(v); this.children = []; }
  setAttribute(k, v) { this.attrs[k] = String(v); if (k === "href") this.href = new URL(String(v), ORIGIN).href; }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); }
  appendChild(c) { c.parentNode = this; this.children.push(c); return c; }
  contains(o) { for (let e = o; e; e = e.parentNode) if (e === this) return true; return false; }
  matches(sel) {
    return String(sel).split(",").some(s => {
      const m = s.trim().match(/^([a-z]+)?((?:\.[\w-]+|#[\w-]+|\[[\w-]+(?:="[^"]*")?\])*)$/i);
      if (!m || !s.trim()) return false;
      if (m[1] && m[1].toUpperCase() !== this.tagName) return false;
      for (const p of m[2].match(/\.[\w-]+|#[\w-]+|\[[\w-]+(?:="[^"]*")?\]/g) || []) {
        if (p[0] === ".") { if (!this.classList.contains(p.slice(1))) return false; continue; }
        if (p[0] === "#") { if (this.id !== p.slice(1)) return false; continue; }
        const [name, want] = p.slice(1, -1).split("=");
        const v = name.startsWith("data-") ? this.dataset[name.slice(5).replace(/-(\w)/g, (x, c) => c.toUpperCase())] : this.attrs[name];
        if (v == null || (want !== undefined && String(v) !== want.replace(/^"|"$/g, ""))) return false;
      }
      return true;
    });
  }
  closest(sel) { for (let e = this; e; e = e.parentNode) if (e.matches && e.matches(sel)) return e; return null; }
  focus() { this.focused++; }
}
const fire = async (target, type, ev) => {
  const e = Object.assign({ target, key: "", button: 0, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; }, stopPropagation() {} }, ev || {});
  for (const fn of (target.on[type] || []).slice()) await fn(e);
  await tick();
  return e;
};
const byId = {}, el = id => (byId[id] = byId[id] || new El("div", id));
for (const id of ["frame", "loading", "stage", "views", "hint", "pill", "go", "say", "pick", "pickB", "pickT", "pickList", "setB", "setDr",
                  "setX", "setLang", "vBoard", "vSaved", "chCard", "txPanel", "steps"]) el(id);   // (every id of nicheapp.html)
for (const id of ["pickList", "setDr", "say", "views", "vBoard", "vSaved", "chCard", "txPanel"]) el(id).hidden = true;
for (const s of ["find", "watch", "study", "topic", "make"]) { el("st-" + s).dataset.step = s; el("st-" + s).parentNode = el("steps"); }
el("pickList").parentNode = el("pick"); el("pickB").parentNode = el("pick");
el("loading").textContent = "Loading…";
const titleEl = new El("title"); titleEl.setAttribute("data-i18n", "na.bar.title");

// ---- the frame: every page it is sent to is a stand-in document (its URL, head, listeners, history, FocusRing)
const navs = [];                                               // [how, path+search+hash]
let FW = null, notFound = false;                               // the frame's window now (null = about:blank)
const BLANK = { location: { href: "about:blank", pathname: "blank", search: "", hash: "", replace(v) { blankGo(v, "replace"); } },
                document: { URL: "about:blank", documentElement: {} } };
const rel = u => { const x = new URL(u, ORIGIN); return x.pathname + x.search + x.hash; };
function blankGo(v, how) { const s = String(v); navs.push([how, s === "about:blank" ? s : rel(s)]); FW = s === "about:blank" ? null : makeWin(new URL(s, ORIGIN).href); }
function makeWin(url) {
  const u = new URL(url, ORIGIN);
  const w = { on: {}, rung: [], addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); } };
  w.FocusRing = { show: n => w.rung.push(n) };
  const head = new El("head"), html = new El("html");
  const d = { URL: u.href, readyState: "complete", defaultView: w, head, documentElement: html, on: {}, notFound,
              getElementById: id => head.children.find(c => c.id === id) || null, createElement: tag => new El(tag),
              addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); } };
  w.document = d;
  const loc = { href: u.href, pathname: u.pathname, search: u.search, hash: u.hash,
                replace(v) { go(v, "replace"); }, reload() { navs.push(["reload", rel(loc.href)]); FW = makeWin(loc.href); } };
  w.location = loc;
  w.history = { replaceState(s, ti, h) { const x = new URL(h, loc.href); Object.assign(loc, { href: x.href, pathname: x.pathname, search: x.search, hash: x.hash }); d.URL = x.href; },
                pushState(s, ti, h) { this.replaceState(s, ti, h); } };
  function go(v, how) {
    if (String(v) === "about:blank") { navs.push([how, "about:blank"]); if (FW === w) FW = null; return; }   // (the frame emptied)
    const x = new URL(v, loc.href);
    navs.push([how, rel(x.href)]);
    if (FW !== w) return;                                       // (an old document: the frame shows another one already)
    if (x.pathname === loc.pathname && x.search === loc.search && x.hash) { Object.assign(loc, { href: x.href, hash: x.hash }); d.URL = x.href; return; }
    FW = makeWin(x.href);
  }
  return w;
}
const fr = el("frame");
fr.className = "wait";
Object.defineProperty(fr, "src", { get() { return this._src || ""; }, set(v) { this._src = String(v); navs.push(["src", String(v)]); FW = String(v) === "about:blank" ? null : makeWin(String(v)); } });
Object.defineProperty(fr, "contentWindow", { get() { return FW || BLANK; } });
Object.defineProperty(fr, "contentDocument", { get() { return FW ? FW.document : BLANK.document; } });
const frameUrl = () => (FW ? FW.location.pathname + FW.location.search + FW.location.hash : "about:blank");
const timers = new Map(); let tid = 0;
global.setInterval = (fn, ms) => { timers.set(++tid, { fn, ms }); return tid; };
global.clearInterval = id => { timers.delete(id); };
const every = async ms => { for (const [, x] of [...timers]) if (x.ms === ms) await x.fn(); await tick(); };
const settle = async () => { await every(30); await fire(fr, "load"); };

// ---- the window around it
let hashNow = "", tookNow = false, handoffFn = null, blockTabs = false;
global.window = globalThis;
global.location = {
  origin: ORIGIN, pathname: "/nicheapp", search: "",
  get hash() { return hashNow; },
  set hash(v) { const h = v ? (String(v)[0] === "#" ? String(v) : "#" + v) : ""; if (h === hashNow) return; hashNow = h === "#" ? "" : h; setTimeout(() => fireWin("hashchange"), 0); },
  get href() { return ORIGIN + this.pathname + this.search + hashNow; },
};
global.history = { replaceState(s, ti, h) { const x = new URL(h, location.href); hashNow = x.hash === "#" ? "" : x.hash; } };
const winOn = {};
global.addEventListener = (type, fn) => { (winOn[type] = winOn[type] || []).push(fn); };
const fireWin = async type => { for (const fn of (winOn[type] || []).slice()) await fn({}); await tick(); };
const setHash = async h => { location.hash = h; await new Promise(r => setTimeout(r, 0)); await tick(); };
const opened = [];
global.open = (u, target) => { opened.push([String(u), target]); return blockTabs ? null : { opener: 1 }; };
const said = [], copies = [], rungHere = [], needs = [], asks = [];
let askYes = false;
global.say = msg => { said.push(String(msg)); return Promise.resolve(); };
global.ask = (msg, o) => { asks.push([String(msg), o || {}]); return Promise.resolve(askYes); };
global.copyText = (text, o) => { copies.push(String(text)); return Promise.resolve("api"); };
global.FocusRing = { handoff(fn) { handoffFn = fn; }, show(n) { rungHere.push(n); }, took: () => tookNow };
global.StudioUpdate = { isNotFound: d => !!d.notFound, need: (what, url) => needs.push([what, url]) };
const store = {};
Object.defineProperty(globalThis, "localStorage", { configurable: true, writable: true, value: { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } } });
global.document = {
  hidden: false, title: "", on: {}, documentElement: { dir: "" },
  getElementById: id => byId[id] || null,
  querySelector(sel) {
    if (sel === "title") return titleEl;
    const m = /^\[data-focus="([^"]+)"\]$/.exec(sel);
    if (m) return m[1] === "niche-steps" ? el("steps") : null;
    return null;                                                // (no ask / copy box is open)
  },
  createElement: tag => new El(tag),
  addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); },
};
const docFire = async (type, ev) => { const e = Object.assign({ key: "", target: null, preventDefault() {} }, ev || {}); for (const fn of (document.on[type] || []).slice()) await fn(e); await tick(); };
// ---- the research board
const mounts = [], shows = [], nicheSaid = [];
if (MODE === "board") window.NicheBoard = { mount(ctx) { mounts.push(ctx); }, show(v, inner) { shows.push([v, inner]); }, niche(s) { nicheSaid.push(s && s.id); } };
if (MODE === "broken") window.NicheBoard = { mount() { throw new Error("a broken board"); }, show() { shows.push(["called"]); } };
// ---- the studio's answers
const FEEDS = { sections: [{ id: "s1", name: "Deep sea", kind: "long", refreshed: NOW_S - 3600, items: [], run: null },
                           { id: "s2", name: "Space facts", kind: "both", refreshed: 0, items: [], run: null }], saved: [], max: 5, now: NOW_S };
const START = { running: null, last: null, box: [], feeds: { used: 2, max: 5, cids: [] } };
const SCRIPTS = { auto: false, requests: [], scripts: [{ id: "long1", title: "A long one", created: 100, short: false }], root: "C:/tool" };
const NICHE = { auto: false, requests: [], jobs: [], runs: [], root: "C:/tool", saturations: [] };
const calls = [], hold = {};
let offline = false, lock = null, edAns = [200, { window: true }];
const slow = u => { let go; hold[u] = new Promise(r => { go = r; }); return () => { delete hold[u]; go(); }; };   // a slow answer: let it go later
global.fetch = async (url, opt) => {
  opt = opt || {};
  calls.push({ url: String(url), method: opt.method || "GET", headers: opt.headers || {}, body: opt.body });
  if (offline) throw new TypeError("Failed to fetch");
  const u = String(url);
  if (hold[u]) await hold[u];
  let status = 404, body = { error: "nope" };
  if (u === "/api/feeds?auto=0") { status = 200; body = FEEDS; }
  else if (u === "/api/start") { [status, body] = lock || [200, START]; }
  else if (u === "/api/scripts") { status = 200; body = SCRIPTS; }
  else if (u === "/api/niche") { status = 200; body = NICHE; }
  else if (u === "/api/editor/open" && opt.method === "POST") { if (edAns === "throw") throw new TypeError("Failed to fetch"); [status, body] = edAns; }
  return { ok: status < 400, status, json: async () => JSON.parse(JSON.stringify(body)) };
};
const view = () => window.NicheApp.view();
const sel = s => el("st-" + s).getAttribute("aria-selected") === "true";
const polls = from => calls.slice(from).map(c => c.url);

(async () => {
  try {
    require(path.join(ROOT, "app/static/nicheapp.js"));
    await tick(20);
    check(!!window.NicheApp && Object.isFrozen(window.NicheApp) && typeof handoffFn === "function", "window.NicheApp (frozen) and the focus hand-off are there");
    check(calls[0] && calls[0].url === "/api/feeds?auto=0", "the first thing it reads is GET /api/feeds?auto=0 (the niche picker + where to land)");
    if (MODE === "board") {
      check(mounts.length === 1 && mounts[0].app === window.NicheApp && mounts[0].el.videos === el("vBoard") && mounts[0].el.saved === el("vSaved")
            && mounts[0].el.channel === el("chCard") && mounts[0].el.tx === el("txPanel"), "NicheBoard.mount() once, with the app and the 4 mount points");
      check(view().view === "videos" && !el("vBoard").hidden && el("vSaved").hidden && fr.hidden === true && !navs.some(n => n[1] !== "about:blank")
            && shows.length === 1 && shows[0][0] === "videos" && hashNow === "#videos",
            "it lands on Watch it -> All videos (#vBoard shown, the frame hidden and never loaded, NicheBoard.show('videos'))");
      check(el("views").hidden === false && ["videos", "feeds", "saved"].every(v => el("views").innerHTML.includes(`data-view="${v}"`)),
            "the step's row lists its 3 pages: All videos, My feeds, Saved");
      await setHash("#channel:UCabcdefghijklmnopqrstuv");
      check(view().view === "channel" && view().step === "study" && !el("chCard").hidden && el("vBoard").hidden && sel("study")
            && shows[shows.length - 1][0] === "channel" && shows[shows.length - 1][1] === "UCabcdefghijklmnopqrstuv",
            "#channel:<cid> -> the channel card (#chCard), NicheBoard.show('channel', cid), step 3 marked");
      await setHash("#videos");
      window.NicheApp.inner("long");
      check(hashNow === "#videos:long", "NicheApp.inner() writes the panel's own state into the address (#videos:long), no reload");
      await setHash("#feeds"); await settle();
      check(fr.hidden === false && frameUrl() === "/feeds?embed=1" && ["vBoard", "vSaved", "chCard", "txPanel"].every(i => el(i).hidden),
            "a frame page: the frame back, the 4 panels hidden");
      await setHash("#saved");
      check(navs[navs.length - 1][0] === "replace" && navs[navs.length - 1][1] === "about:blank" && fr.hidden && !el("vSaved").hidden,
            "a panel again: the frame is emptied (about:blank, replaced - one page at a time, nothing polls behind it)");
      // All videos -> My feeds -> All videos -> My feeds: after its first load the frame only ever REPLACES its page. An src change would
      // be a push into the browser's history: Back would then show an empty frame under "My feeds", or load a page behind a panel
      const nv0 = navs.length;
      await setHash("#videos"); await setHash("#feeds"); await settle(); await setHash("#videos"); await setHash("#feeds"); await settle();
      const later = navs.slice(nv0);
      check(later.length === 4 && later.every(n => n[0] === "replace") && later[0][1] === "about:blank" && later[1][1] === "/feeds?embed=1"
            && navs.filter(n => n[0] === "src").length === 1 && frameUrl() === "/feeds?embed=1" && !fr.hidden && el("vBoard").hidden,
            "panel -> frame -> panel -> frame: after its first load the frame is only replaced (an emptied frame too - a page still "
            + "loading there is cancelled), never sent through src: nothing goes into the browser's history " + JSON.stringify(later));
      await setHash("#saved");
      const n0 = calls.length; await every(30000);
      check(polls(n0).includes("/api/niche"), "with a panel shown, the pill reads /api/niche too");
      await fire(el("pickB"), "click");
      const row = new El("button"); row.dataset.sid = "s2"; row.parentNode = el("pickList");
      await fire(el("pickList"), "click", { target: row });
      check(nicheSaid[nicheSaid.length - 1] === "s2" && window.NicheApp.niche().id === "s2" && window.NicheApp.niches().length === 2
            && window.NicheApp.feeds() && window.NicheApp.feeds().max === 5, "picking a niche tells the board (NicheBoard.niche) - NicheApp.niche() / niches() / feeds()");
    } else {
      if (MODE === "broken") check(mounts.length === 0 && shows.length === 0, "a board whose mount() throws: never used again (no show())");
      check(view().view === "feeds" && frameUrl() === "/feeds?embed=1" && hashNow === "#feeds" && sel("watch") && !sel("find")
            && el("st-watch").tabIndex === 0 && el("st-find").tabIndex === -1,
            "no address + a niche followed: it lands on Watch it -> My feeds (/feeds?embed=1), step 2 marked");
      check(["vBoard", "vSaved", "chCard", "txPanel"].every(i => el(i).hidden) && el("views").hidden,
            "without the research board its 4 panels stay hidden and the step lists no board page");
      check(document.title === "Watch it · Niche · The Reaper" && fr.title === "My feeds" && el("hint").textContent === en["na.step.hint_watch"]
            && titleEl.getAttribute("data-i18n") === null, "the window's title, the frame's title and the step's line follow the step");
      check(el("go").textContent === en["na.bar.go_study"] && el("go").dataset.go === "study", "the ONE coloured button: the next step (Next: study it)");
      check(el("pickT").textContent === "Deep sea", "the niche picker shows the first niche (none picked yet)");
      check(polls(1).includes("/api/start") && polls(1).includes("/api/scripts") && polls(1).includes("/api/niche"),
            "the pill reads /api/start, /api/scripts and (no Niche Finder page shown) /api/niche");
      await settle();
      const st = FW.document.head.children.find(c => c.id === "nicheapp-embed");
      check(st && st.textContent === "body>header{display:none!important}" && el("loading").hidden && !fr.classList.contains("wait"),
            "the framed page gets the header CSS (as the Ideation tab does) and is shown");
      // ---- the router: the 5 steps and Ideation's names
      const TABLE = [
        ["#find", "start", "find", "/start?embed=1", "#start"], ["#niche", "niche", "find", "/niche?embed=1", "#niche"],
        ["#niche:sat=abc_1", "check", "study", "/niche?embed=1#sat=abc_1", "#check:sat=abc_1"],
        ["#niche:bp=bp-7", "check", "study", "/niche?embed=1#bp=bp-7", "#check:bp=bp-7"],
        ["#niche:board=ideas1", "ideas", "topic", "/niche?embed=1#board=ideas1", "#ideas:board=ideas1"],
        ["#niche:board", "ideas", "topic", "/niche?embed=1#board", "#ideas:board"],
        ["#niche:run=20261201-1200-deep-sea", "niche", "find", "/niche?embed=1#run=20261201-1200-deep-sea", "#niche:run=20261201-1200-deep-sea"],
        ["#sat=k2", "check", "study", "/niche?embed=1#sat=k2", "#check:sat=k2"], ["#board=b2", "ideas", "topic", "/niche?embed=1#board=b2", "#ideas:board=b2"],
        ["#start", "start", "find", "/start?embed=1", "#start"], ["#feeds", "feeds", "watch", "/feeds?embed=1", "#feeds"],
        ["#watch", "feeds", "watch", "/feeds?embed=1", "#feeds"], ["#study", "check", "study", "/niche?embed=1", "#check"],
        ["#topic", "ideas", "topic", "/niche?embed=1#board", "#ideas:board"], ["#autopilot", "autopilot", "topic", "/autopilot?embed=1", "#autopilot"],
        ["#make", "scripts", "make", "/scripts?embed=1", "#scripts"], ["#voices", "voices", "make", "/voices?embed=1", "#voices"],
        ["#scripts", "scripts", "make", "/scripts?embed=1", "#scripts"], ["#videos", "feeds", "watch", "/feeds?embed=1", "#feeds"],
        ["#channel:UCabcdefghijklmnopqrstuv", "check", "study", "/niche?embed=1", "#check"], ["#nonsense", "feeds", "watch", "/feeds?embed=1", "#feeds"],
        ["#check:sat=../x", "check", "study", "/niche?embed=1", "#check"]];
      for (const [h, v, s, u, canon] of TABLE) {
        await setHash(h); await settle();
        check(view().view === v && view().step === s && frameUrl() === u && hashNow === canon && sel(s) && ["vBoard", "vSaved", "chCard", "txPanel"].every(i => el(i).hidden),
              `${h} -> ${s} / ${v}: the frame shows ${u}, the address ${canon} (${view().view} ${frameUrl()} ${hashNow})`);
      }
      // ---- the step's pages, the steps, the next-step button
      await setHash("#find"); await settle();
      check(!el("views").hidden && el("views").innerHTML.includes('data-view="start"') && el("views").innerHTML.includes('data-view="niche"')
            && /data-view="start" aria-pressed="true"/.test(el("views").innerHTML), "Find a niche lists its 2 pages, Where to start? pressed");
      const vb = new El("button"); vb.dataset.view = "niche"; vb.parentNode = el("views");
      await fire(el("views"), "click", { target: vb }); await settle();
      check(view().view === "niche" && frameUrl() === "/niche?embed=1", "a click on Niche Finder in the step's row shows it");
      await fire(el("st-find"), "keydown", { key: "ArrowRight" });
      check(el("st-watch").focused === 1, "the arrow keys move along the 5 steps");
      for (const [s, next, label] of [["find", "watch", "na.bar.go_watch"], ["watch", "study", "na.bar.go_study"], ["study", "topic", "na.bar.go_topic"], ["topic", "make", "na.bar.go_make"]]) {
        await fire(el("st-" + s), "click"); await settle();
        const was = view().step;
        check(was === s && el("go").textContent === en[label], `step ${s}: the button says "${en[label]}"`);
        await fire(el("go"), "click"); await settle();
        check(view().step === next, `... and goes to ${next}`);
      }
      // ---- a framed page that leaves the 5 steps: a new tab, the step's page back in the frame
      await setHash("#feeds"); await settle();
      const o0 = opened.length;
      FW = makeWin(ORIGIN + "/#vids"); await settle(); await settle();
      check(opened.length === o0 + 1 && opened[o0][0] === "/#vids" && opened[o0][1] === "_blank" && frameUrl() === "/feeds?embed=1" && view().view === "feeds" && hashNow === "#feeds",
            "a framed page that leaves the 5 steps (My videos) opens in a new tab; My feeds comes back in the frame");
      FW = makeWin(ORIGIN + "/#cat"); await settle(); await settle();
      check(opened.length === o0 + 1 && frameUrl() === "/feeds?embed=1", "... and twice within a moment: no second tab (never a loop of tabs)");
      // ---- target=_parent / _top links of a framed page
      await setHash("#autopilot"); await settle();
      const link = (target, href, ev) => { const a = new El("a"); a.setAttribute("target", target); a.setAttribute("href", href); const sp = new El("span"); sp.parentNode = a;
        return Object.assign({ target: sp, button: 0, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } }, ev || {}); };
      const clickIn = async e => { for (const fn of (FW.document.on.click || []).slice()) fn(e); await tick(); return e; };
      let e = await clickIn(link("_top", "/#proxies"));
      check(e.defaultPrevented && opened[opened.length - 1][0] === ORIGIN + "/#proxies" && view().view === "autopilot",
            "Autopilot's target=_top link to HOME's proxies box opens in a new tab - never the whole window");
      e = await clickIn(link("_parent", "/ideation#scripts")); await settle();
      check(e.defaultPrevented && view().view === "scripts" && frameUrl() === "/scripts?embed=1", "a target=_parent link to an Ideation step switches the window's step");
      const nOpen = opened.length;
      e = await clickIn(link("", "/#cat"));
      const e2 = await clickIn(link("_top", "/#cat", { ctrlKey: true }));
      check(!e.defaultPrevented && !e2.defaultPrevented && opened.length === nOpen, "a plain link (and a Ctrl+click) is left to the page and the browser");
      // ---- the frame's own #part (the Niche Finder writes #sat=<key>, #board=<name>)
      await setHash("#niche"); await settle();
      FW.history.replaceState(null, "", "#sat=zz9");
      check(view().view === "check" && hashNow === "#check:sat=zz9" && sel("study"), "the Niche Finder opens a check (#sat=<key>): the address and step 3 follow");
      FW.history.replaceState(null, "", "#board=bb");
      check(view().view === "ideas" && hashNow === "#ideas:board=bb" && sel("topic"), "... it opens an idea board (#board=<name>): step 4");
      // ---- the pill
      const run = async () => { await every(30000); };
      await setHash("#niche"); await settle();
      let n0 = calls.length; await run();
      check(!polls(n0).includes("/api/niche") && polls(n0).includes("/api/feeds?auto=0") && polls(n0).includes("/api/start") && polls(n0).includes("/api/scripts"),
            "a Niche Finder page in the frame: the pill reads feeds, start and scripts - not /api/niche (the page reads it itself)");
      await setHash("#feeds"); await settle();
      NICHE.requests = [{ id: "r1", status: "waiting" }];
      n0 = calls.length; await run();
      check(polls(n0).includes("/api/niche"), "no Niche Finder page shown: /api/niche is read");
      check(el("pill").textContent === en["na.bar.pill_wait"] && el("pill").className === "pill go" && !el("say").hidden
            && el("say").innerHTML.includes("process my niche requests - the project folder is C:/tool (read its CLAUDE.md")
            && el("say").innerHTML.includes('data-copy="0"'), "a niche request waits, auto mode off: 'Waiting for your Claude' + the sentence to copy");
      const cp = new El("button"); cp.dataset.copy = "0"; cp.parentNode = el("say");
      await fire(el("say"), "click", { target: cp });
      check(copies[copies.length - 1] === "process my niche requests - the project folder is C:/tool (read its CLAUDE.md, then the ideation skill: .claude/skills/ideation/SKILL.md, section Niche Finder)",
            "Copy gives exactly that sentence");
      SCRIPTS.requests = [{ id: "q1", status: "waiting" }];
      await run();
      check((el("say").innerHTML.match(/class="sayr"/g) || []).length === 2 && el("say").innerHTML.includes("process my script requests - the project folder is C:/tool (read its CLAUDE.md, then the Script Reaper skill"),
            "a script request waits too: its own sentence (process my script requests)");
      const hd = new El("button"); hd.dataset.hide = "0"; hd.parentNode = el("say");
      await fire(el("say"), "click", { target: hd }); await run();
      check((el("say").innerHTML.match(/class="sayr"/g) || []).length === 1 && !el("say").innerHTML.includes("niche requests"), "x hides a sentence while the same requests wait");
      NICHE.requests = [{ id: "r1", status: "waiting" }, { id: "r2", status: "waiting" }]; await run();
      check(el("say").innerHTML.includes("niche requests"), "... a new request brings it back");
      NICHE.auto = true; SCRIPTS.auto = true; await run();
      check(el("pill").textContent === "" && el("say").hidden, "auto mode on: nothing waits for the member's Claude (the pill is empty)");
      FEEDS.sections[0].run = { pct: 10, detail: "waiting" }; NICHE.jobs = [{ id: "j1", kind: "search", status: "running" }]; await run();
      check(el("pill").textContent === "Refreshing the feed Deep sea (+1)" && el("pill").className === "pill run", `running work: a feed refresh + a Niche Finder search (${el("pill").textContent})`);
      NICHE.jobs = [{ id: "j1", kind: "saturation", status: "queued" }]; FEEDS.sections[0].run = { error: "blocked", at: 1 }; await run();
      check(el("pill").textContent === "Niche Finder: saturation check", "a queued Niche Finder job in its own words; a feed refresh that failed is no running work");
      NICHE.auto = false; await run();
      check(el("pill").textContent === "Waiting for your Claude · Niche Finder: saturation check" && el("pill").className === "pill go", "waiting AND running: both in the pill");
      // ---- a Niche Finder page in the frame shows its own jobs and requests: the pill and the strip drop theirs (never an old copy)
      await setHash("#niche"); await settle();
      check(el("pill").textContent === "" && !el("say").innerHTML.includes("niche requests"),
            `a Niche Finder page shown: the pill and the strip drop the niche requests and jobs at once (pill: "${el("pill").textContent}")`);
      NICHE.requests = []; NICHE.jobs = []; await run(); await run();
      check(el("pill").textContent === "" && !el("say").innerHTML.includes("niche requests"), "... and two polls later they still do not come back there");
      NICHE.requests = [{ id: "r3", status: "waiting" }];
      let n1 = calls.length;
      await setHash("#feeds"); await settle();
      check(polls(n1).includes("/api/niche") && el("pill").textContent === en["na.bar.pill_wait"] && el("say").innerHTML.includes("niche requests"),
            "back on My feeds: /api/niche is read at once (no 30 s wait) - the new request in the pill and the strip");
      let letGo = slow("/api/niche"); await run();
      await setHash("#niche"); await settle(); letGo(); await tick(20);
      check(el("pill").textContent === "" && !el("say").innerHTML.includes("niche requests"),
            "a slow /api/niche answer that lands once a Niche Finder page is in the frame is not shown there");
      letGo = slow("/api/scripts"); await run();
      n1 = calls.length;
      await setHash("#feeds"); await settle(); letGo(); await tick(20);
      check(polls(n1).includes("/api/niche") && el("pill").textContent === en["na.bar.pill_wait"],
            "leaving the Niche Finder while a poll still runs: /api/niche is read right after that poll");
      NICHE.jobs = []; NICHE.requests = []; SCRIPTS.requests = [{ id: "q2", status: "running" }]; START.running = { detail: "history", pct: 20 }; await run();
      check(el("pill").textContent === "Finding niches that are breaking out (+1)", "Where to start running + a script being written");
      START.running = null; SCRIPTS.requests = []; offline = true; await run();
      check(el("pill").textContent === en["na.bar.pill_offline"] && el("pill").className === "pill err", "the studio does not answer: the pill says so");
      offline = false; await run();
      check(el("pill").textContent === "", "it answers again: the pill clears");
      // ---- the niche picker, the gear, Escape
      await fire(el("pickB"), "click");
      check(!el("pickList").hidden && el("pickB").getAttribute("aria-expanded") === "true" && el("pickList").innerHTML.includes("Deep sea")
            && el("pickList").innerHTML.includes("long videos · read 1 hour ago") && el("pickList").innerHTML.includes("not read yet")
            && el("pickList").innerHTML.includes(en["na.bar.pick_new"]), "the picker lists the member's niches (My feeds), when each was read, and + New niche");
      const row = new El("button"); row.dataset.sid = "s2"; row.parentNode = el("pickList");
      await fire(el("pickList"), "click", { target: row });
      check(el("pickList").hidden && el("pickT").textContent === "Space facts" && store.yta_na_sid === "s2" && window.NicheApp.niche().id === "s2", "picking a niche: it shows, and this browser remembers it");
      await fire(el("pickB"), "click");
      const nw = new El("button"); nw.dataset.new = "1"; nw.parentNode = el("pickList");
      await fire(el("pickList"), "click", { target: nw }); await settle();
      check(view().step === "find", "+ New niche goes to step 1");
      await fire(el("pickB"), "click"); await docFire("keydown", { key: "Escape" });
      check(el("pickList").hidden && el("pickB").focused >= 1, "Escape closes the picker (the focus back on its button)");
      await fire(el("setB"), "click");
      check(!el("setDr").hidden && (el("setLang").innerHTML.match(/<option /g) || []).length === 7, "the gear: the language picker (7 languages)");
      // a language reloads the whole window: text typed in the frame's page (a request, a search) or in the window is asked about first
      FW.I18N = { typed: () => true };
      el("setLang").value = "de"; await fire(el("setLang"), "change");
      check(asks.length === 1 && asks[0][0] === en["lang.reload_warn"] && asks[0][1].ok === en["lang.reload_ok"] && !langSet.length && el("setLang").value === "en",
            "a language picked while the framed page holds typed text: asked first (as the studio's globe does) - No keeps the language and the picker on it");
      askYes = true; el("setLang").value = "de"; await fire(el("setLang"), "change");
      check(asks.length === 2 && langSet[0] === "de", "... Yes: I18N.set (the whole window switches)");
      FW.I18N = null; typedNow = true; askYes = false; el("setLang").value = "fr"; await fire(el("setLang"), "change");
      check(asks.length === 3 && langSet.length === 1 && el("setLang").value === "en", "text typed in the window itself (a board panel): asked too");
      typedNow = false; el("setLang").value = "nl"; await fire(el("setLang"), "change");
      check(asks.length === 3 && langSet[1] === "nl", "nothing typed: the language switches at once (no question)");
      await docFire("pointerdown", { target: el("stage") });
      check(el("setDr").hidden, "a click elsewhere closes the gear");
      // ---- step 5: Open the Editor / a Short's sentence
      await setHash("#scripts"); await settle(); await run();
      check(el("go").textContent === en["na.bar.go_editor"] && el("go").title === en["na.bar.go_editor_title"] && el("go").dataset.go === "editor",
            "step 5: the button is Open the Editor");
      let c0 = calls.length, o1 = opened.length;
      await fire(el("go"), "click"); await tick();
      const post = calls.slice(c0).filter(c => c.url === "/api/editor/open");
      check(post.length === 1 && post[0].method === "POST" && post[0].headers["X-Studio"] === "1" && post[0].headers["Content-Type"] === "application/json"
            && post[0].body === "{}" && opened.length === o1, "POST /api/editor/open {} with X-Studio: 1 - a window of its own: no tab");
      edAns = [200, { window: true, already: true }];
      const sa0 = said.length;
      await fire(el("go"), "click"); await tick();
      check(said.length === sa0 + 1 && said[sa0] === en["appwin.editor_open"] && opened.length === o1,
            "an Editor window open already (the one Claude's start opened): no second window, no tab - it says the Editor is open in its own window");
      edAns = [200, { window: false }];
      await fire(el("go"), "click"); await tick();
      check(opened.length === o1 + 1 && opened[o1][0] === "/editor" && opened[o1][1] === "_blank", "no window here ({window: false}): /editor in a tab");
      edAns = [423, { error: "Your Reaper could not update for 48 hours - say update in the chat." }];
      c0 = calls.length; const s0 = said.length;
      await fire(el("go"), "click"); await tick(); await run();
      check(said.length === s0 + 1 && said[s0] === "Your Reaper could not update for 48 hours - say update in the chat." && opened.length === o1 + 1
            && calls.slice(c0).filter(c => c.url === "/api/editor/open").length === 1, "a 423: the server's own words, no tab, never asked again");
      edAns = "throw";
      await fire(el("go"), "click"); await tick();
      check(said[said.length - 1] === en["na.err.offline"] && opened.length === o1 + 1, "the studio does not answer: said, no tab to a dead page");
      edAns = [200, { window: false }]; blockTabs = true;
      await fire(el("go"), "click"); await tick();
      check(!el("say").hidden && el("say").innerHTML.includes('href="/editor"') && el("say").innerHTML.includes(en["na.err.tab"]),
            "the browser kept the tab from opening: a link in the strip instead");
      const tl = new El("a"); tl.dataset.tab = "1"; tl.parentNode = el("say");
      await fire(el("say"), "click", { target: tl }); await new Promise(r => setTimeout(r, 5)); await tick();
      check(!el("say").innerHTML.includes('href="/editor"'), "... clicked: the link goes away");
      blockTabs = false;
      // the newest script is a Short: the sentence that makes ITS video (studio/scripter.py _to_short, by the engine in its meta.json) -
      // a Shorts Studio request (3D, commentary), a Stickman Studio request, or a shorts-engine project (fact, story, list, explainer,
      // silent: no request, so "make my shorts" would find nothing) - for after the Script Reaper's Send
      const afterSend = escH(t("na.bar.say_shorts", { send: t("scripts.send") }));
      for (const [engine, cmd] of [["shorts fact", "make my short"], ["threed", "make my shorts"], ["shorts commentary", "make my shorts"],
                                   ["stickman", "make my stickman"], ["shorts textcomm", "make my short"], ["shorts montage", "make my short"],
                                   [undefined, "make my short"]]) {
        SCRIPTS.scripts = [{ id: "sh-" + engine, title: "A Short", created: 200, short: true, engine }, { id: "long1", created: 100 }]; await run();
        check(el("go").textContent === t("na.bar.go_shorts", { cmd }) && el("go").dataset.go === "shorts" && el("say").innerHTML.includes(`<code>${cmd}</code>`)
              && el("say").innerHTML.includes(afterSend) && afterSend.includes(escH(en["scripts.send"])),
              `the newest script is a Short (engine ${engine}): "${cmd}" instead of Open the Editor, its line says it is for after "${en["scripts.send"]}"`);
        c0 = calls.length;
        await fire(el("go"), "click");
        check(copies[copies.length - 1] === cmd && !calls.slice(c0).some(c => c.url === "/api/editor/open"), `... the button copies "${cmd}" (no Editor)`);
      }
      await setHash("#feeds"); await settle();
      check(!el("say").innerHTML.includes("make my short"), "on the other steps the Short's sentence is not shown");
      SCRIPTS.scripts = [{ id: "long1", created: 100 }];
      // ---- "Claude: here": the window's own anchor here, a page's anchor in the frame once it shows
      handoffFn("niche-steps");
      check(rungHere[rungHere.length - 1] === "niche-steps", "the window's own anchor (the 5 steps) is ringed here");
      await setHash("#voices");
      handoffFn("voice-add");
      check(!FW.rung.length, "a page still loading: the name waits");
      await settle();
      check(FW.rung[0] === "voice-add" && !rungHere.includes("voice-add"), "... handed to the page in the frame once it shows");
      const nn = navs.length; tookNow = true;
      await setHash("#voices"); hashNow = "#voices"; await fireWin("hashchange");
      check(navs.length === nn, "a focus-only change of the address never reloads the page shown");
      tookNow = false;
      // ---- a page this studio does not have yet (started before an update): the restart banner, never a blank page
      notFound = true; await setHash("#start"); await settle(); notFound = false;
      check(needs.length === 1 && el("loading").hidden === false && el("loading").textContent === en["ideation.missing"] && fr.classList.contains("wait"),
            "a page that answers Not Found: the restart banner (StudioUpdate.need) and one line - no blank page");
      // ---- the 48-hour update rule on a read: its own words, never asked again
      lock = [423, { error: "Updates stopped 48 hours ago: tell Claude update." }];
      await run();
      check(el("pill").textContent === "Updates stopped 48 hours ago: tell Claude update." && el("pill").className === "pill err", "a 423 answer: the pill shows the server's own words");
      n0 = calls.length; await run(); await run(); document.hidden = false; await docFire("visibilitychange");
      check(calls.length === n0, "... and the window never asks again (no poll, not even when it is shown again)");
    }
    const feedsCalls = calls.filter(c => c.url.startsWith("/api/feeds"));
    check(feedsCalls.length > 0 && feedsCalls.every(c => c.url === "/api/feeds?auto=0"), "every /api/feeds read carried ?auto=0");
    check(!calls.some(c => c.url.startsWith("/api/alerts") || /^\/api\/autopilot(?!\/status)/.test(c.url)), "never /api/alerts or /api/autopilot");
    check(!calls.some(c => c.method !== "GET" && c.url !== "/api/editor/open"), "the window's only POST is Open the Editor (no new job, no YouTube read)");
  } catch (err) { check(false, "the script ran to the end (" + (err && err.stack ? err.stack.split("\n").slice(0, 3).join(" | ") : err) + ")"); }
  check(!missing.length, "the page asked for no text key that is missing " + JSON.stringify([...new Set(missing)]));
  process.stdout.write("\n" + JSON.stringify(out) + "\n");
  process.exit(0);
})();
'''

GUARDS_RUN = r'''
const fs = require("fs"), path = require("path"), ROOT = process.argv[2], out = [], check = (g, w) => out.push([!!g, w]);
const ORIGIN = "http://localhost:8765";
// scripts.html: goTop and its guarded line, as the page defines them (EMBED = ?embed=1)
const sh = fs.readFileSync(path.join(ROOT, "app/static/scripts.html"), "utf8").split(/\r?\n/);
const g1 = sh.findIndex(l => l.startsWith("function goTop(u)")), g2 = sh[g1 + 1] || "";
function runScripts(parentPath) {
  const opened = [], parent = { location: { pathname: parentPath, href: "" } };
  const fn = new Function("window", "EMBED", sh[g1] + "\n" + g2 + "\nreturn u=>goTop(u);");
  const win = { parent, open: (u, tg, f) => opened.push([u, tg, f]), location: { href: "" } };
  fn(win, true)("/#vids");
  return { opened, parentHref: parent.location.href };
}
let r = runScripts("/nicheapp");
check(g2.includes('"/nicheapp"') && r.opened.length === 1 && r.opened[0][0] === "/#vids" && r.opened[0][1] === "_blank" && r.parentHref === "",
      "scripts.html inside the Niche window: My video queue's Watch / Open opens HOME in a new tab, the window stays");
r = runScripts("/ideation");
check(r.opened.length === 0 && r.parentHref === "/#vids", "scripts.html inside Ideation: unchanged (the whole window goes to HOME)");
// voices.html: its guarded click listener (a target=_parent link)
const vh = fs.readFileSync(path.join(ROOT, "app/static/voices.html"), "utf8").split(/\r?\n/);
const vl = vh.find(l => l.startsWith("document.addEventListener(\"click\"") && l.includes('"/nicheapp"')) || "";
function runVoices(parentPath, href, target) {
  const opened = [], listeners = [], parent = { location: { pathname: parentPath, hash: "" } };
  const doc = { addEventListener: (t, f, c) => listeners.push([t, f, c]) };
  const win = { parent, open: (u, tg) => opened.push([u, tg]) };
  new Function("document", "window", "location", "URL", vl)(doc, win, { href: ORIGIN + "/voices?embed=1" }, URL);
  const a = { href: new URL(href, ORIGIN).href, closest: s => (s === 'a[target="_parent"]' && target === "_parent" ? a : null) };
  const e = { target: { closest: s => a.closest(s) }, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };
  for (const [t, f, c] of listeners) if (t === "click") f(e);
  return { opened, hash: parent.location.hash, prevented: e.defaultPrevented, capture: listeners.length === 1 && listeners[0][2] === true };
}
r = runVoices("/nicheapp", "/ideation#scripts", "_parent");
check(vl && r.capture && r.prevented && r.hash === "scripts" && !r.opened.length, "voices.html inside the Niche window: its step link to the Script Reaper switches the window's step");
r = runVoices("/nicheapp", "/#cat", "_parent");
check(r.prevented && r.opened.length === 1 && r.opened[0][0] === ORIGIN + "/#cat" && r.opened[0][1] === "_blank", "... its link to HOME opens in a new tab");
r = runVoices("/ideation", "/ideation#scripts", "_parent");
check(!r.prevented && !r.opened.length && r.hash === "", "voices.html inside Ideation: unchanged (its own target=_parent link works as before)");
process.stdout.write("\n" + JSON.stringify(out) + "\n");
'''


def run_node(code, *args):
    node = shutil.which("node")
    js = os.path.join(TMP, "run_%d.js" % abs(hash(code) % 10 ** 6))
    with open(js, "w", encoding="utf-8") as fh:
        fh.write(code)
    r = subprocess.run([node, js, ROOT.replace("\\", "/"), *args], capture_output=True, text=True, encoding="utf-8", timeout=180)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1]), r
    except (ValueError, IndexError):
        return None, r


try:
    if not shutil.which("node"):
        print("5. the page's script in node: --   skipped: node is not installed (the page is checked in a browser instead)")
    else:
        for mode in ("none", "board", "broken"):
            print(f"5. the page's script in node - research board: {mode}")
            res, r = run_node(NODE_RUN, mode)
            if not ok(res is not None, f"node ran the page's script ({mode})" + ("" if res is not None else f" - {(r.stderr or r.stdout)[-800:]}")):
                continue
            for good, what in res:
                ok(good, what)
        print("6. the guarded lines in the framed pages")
        res, r = run_node(GUARDS_RUN)
        if ok(res is not None, "node ran the guarded lines" + ("" if res is not None else f" - {(r.stderr or r.stdout)[-800:]}")):
            for good, what in res:
                ok(good, what)
    NH = read("app", "static", "niche.html")
    run_at, first_at = NH.find('const rn=location.hash.match(/^#run=([\\w-]+)/);if(rn)return openRun(rn[1]).catch(()=>{});'), NH.find("if(DATA.runs.length&&!REP)openRun(")
    ok(0 < run_at < first_at and NH.count("#run=") == 2, "niche.html: #run=<rid> opens that search - one guarded line, before the newest search opens by itself")
    ok(sum('"/nicheapp"' in ln for ln in read("app", "static", "scripts.html").splitlines()) == 1
       and sum('"/nicheapp"' in ln for ln in read("app", "static", "voices.html").splitlines()) == 1,
       "scripts.html and voices.html: one guarded line each")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\nALL OK ({N['ok']} checks)" if not N["bad"] else f"\nFAILED: {N['bad']} of {N['ok'] + N['bad']}")
sys.exit(1 if N["bad"] else 0)
