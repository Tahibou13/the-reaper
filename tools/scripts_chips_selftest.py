"""Script Reaper: an idea chip opens the write box with THAT idea, whatever its title says (security report 1, H-04, 2026-11-22).

app/static/scripts.html drew each format card's idea chips as <span class="chip" onclick='writeFrom("<id>",<the title as JSON>)'>.
JSON escapes neither ' nor &, and the attribute was single-quoted: a plain apostrophe ("Why nobody's talking about it") cut the
handler - the chip did nothing -, a title holding &quot; broke it the same way (the attribute decodes it before the handler runs),
and a crafted title - from a competitor video the model read, or a shared format add-on - gave the chip its own attribute
('onmouseover=...') or, after a '>, its own element (<img src=x onerror=...>) that ran inside the studio's page. Now a chip holds
only data-c / data-i and one click listener on #cats looks its title up in DATA; the page's esc() escapes ' too; every other onclick
that carries a value writes it with js() (niche.html's: a JS literal, escaped for the attribute); the beat bar's width is a number
(an add-on's share_pct went into its style="..." as it was) and the voice-over's src is escaped.

  .venv\\Scripts\\python.exe tools\\scripts_chips_selftest.py     -> "ALL OK (N checks)" or the first failed check
  CHIPS_ALL=1 ...                                               report every failed check instead of stopping at the first

No browser, no studio, no network, nothing written outside a temp folder: node runs the page's own two scripts against a stand-in
window (document, a fetch that answers a made-up overview, i18n.js's own translator with en.json) - once with plain data, once with
hostile titles, names and ids - and Python's html.parser reads what they draw, the way a browser splits the attributes and decodes
&quot; / &#39;.
  1. what the page draws - the format cards, the requests, the scripts, a format's sheet, a script's sheet, the write box - has the
     same elements and attributes with the hostile data as with the plain data: nothing a title, a name or an id holds becomes markup
  2. the idea chips: 6 at most per card, each <span class="chip"> keeps only its class and data-* attributes, its text = the title
  3. a click on a chip (its own onclick, then the #cats listeners - as a browser bubbles it) hands writeFrom exactly that card's id
     and that title, once; the write box it opens has that idea ticked (one radio checked: the idea's place, its label holds the
     title); a click on the card's name opens nothing
  4. every onclick the page draws runs, and each one that carries a value passes exactly that value: a format's id (write / counter
     / open / remove / more ideas / translate), a script's id (open / remove / save / tweak / similar / translate / the publish kit /
     upload / voice / add a style / send), a request's id (cancel); no hover / error handler is drawn and none ran the payload
Needs node (skipped without it, like tools/i18n_selftest.py's CORE)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, subprocess, sys, tempfile, time
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "app", "static")
KEEP_GOING = os.environ.get("CHIPS_ALL") == "1"
N, FAILED = [0], []
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
BLOCKS = ("reqs", "cats", "scrs", "sheet_cat", "sheet_scr", "dlg")    # what the page draws (the element it fills: #reqs, #cats ...)
ROOT_OF = {"reqs": "reqs", "cats": "cats", "scrs": "scrs", "sheet_cat": "sheet", "sheet_scr": "sheet", "dlg": "dlg"}
CAT_FNS = ("writeFrom", "counter", "openCat", "removeCat", "moreIdeas")                       # first argument: a format's id
SCR_FNS = ("openScr", "removeScr", "saveScr", "uploadScr", "voiceScr", "addStyle", "videoScr")  # first argument: a script's id
REQ_FNS = ("cancelReq",)                                                                      # first argument: a request's id


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


# ---------------------------------------------------------------------------------------- the data the page is given
HOSTILE_TITLES = [
    "Why nobody's talking about it",                        # an apostrophe: the old handler ended there (a dead chip)
    'The "Real" story behind it',                           # a double quote
    "Ships &quot;sink&quot; here",                          # an entity: an attribute decodes it before its handler runs
    "</span><img src=x onerror=globalThis.__pwned=1>",      # markup in a title
    "Top 5'onmouseover='globalThis.__pwned=1//",            # the report's attribute injection
    "x'></span><img src=x onerror=globalThis.__pwned=1>",   # an apostrophe + markup: the old chip drew a live <img>
    "The 7th idea: no chip (6 per card)",
]
PAYLOAD = "globalThis.__pwned=1"


def fixture(hostile):
    """the overview + the routes the page fetches; the same shapes plain and hostile (only the words differ)"""
    H = hostile
    w = (lambda plain, bad: bad if H else plain)
    A, B = w("11220930-plain-format-a", "a'1\"<b>&quot;x"), w("11220931-plain-format-b", "b'2\"</span>&#39;y")
    S, R1, R2 = w("11220932-plain-script", "s'3\"<i>&amp;z"), w("req-plain-1", "r'4\"&quot;"), w("req-plain-2", "r'5\"'onclick='x")
    titles = HOSTILE_TITLES if H else [f"Plain idea {k}" for k in range(1, 8)]
    ideas = [{"title": tt, "why": w(f"plain why {k}", f"It's \"why\" {k} <b>&amp;</b>"), "batch": "b1" if k < 4 else "b2"}
             for k, tt in enumerate(titles)]
    ideas[1]["angle"] = w("plain angle", "an 'angle' <i>\"x\"</i>")              # (an idea from "more ideas": the NEW tag)
    word = lambda k: w(f"plain {k}", f"{k}'s \"{k}\" <b>&lt;</b>")
    cat_a = {"id": A, "name": w("Plain format A", "Format \"A\" <b>it's</b>"), "niche": word("niche"), "sub_niche": word("sub"),
             "length_min": 10, "promise": word("promise"),
             "hook": {"type": word("hook"), "mechanics": word("mechanics"), "template": word("template")},
             "structure": [{"beat": word("beat"), "share_pct": w(10, '10%" onmouseover="' + PAYLOAD), "what_happens": word("what")},
                           {"beat": word("turn"), "share_pct": 90, "what_happens": word("then")}],
             "topic_ideas": ideas, "future_script_sound": word("sound"),
             "formats_to_explore": [{"name": word("explore"), "angle": word("angle")}],
             "channel_formats": [{"name": word("cf"), "share_of_uploads": word("share"), "performance": word("perf"),
                                  "example_titles": [word("ex1"), word("ex2")]}],
             "weak_spots": [word("weak1"), word("weak2")], "source": {"title": word("src title"), "channel": word("src channel")}}
    cat_b = {"id": B, "name": w("Plain format B", "B's <i>\"format\"</i>"), "niche": word("niche b"), "length_min": 8,
             "promise": word("promise b"), "hook": {"type": word("hook b")}, "structure": [],
             "topic_ideas": [{"title": w("Plain B one", "B's first idea"), "batch": "b1"},
                             {"title": w("Plain B two", "B \"second\" <idea>"), "batch": "b1"}]}
    now = time.time()
    reqs = [{"id": R1, "kind": "ideas", "status": "done", "created": now, "updated": now, "args": {"topic": word("topic")},
             "detail": word("detail"), "result": {"catalog": B, "scripts": [S]}},
            {"id": R2, "kind": "write", "status": "waiting", "created": now, "args": {"topic": word("topic 2")}, "detail": word("waits")}]
    scr = {"id": S, "title": w("Plain script", "A script's \"title\" <b>x</b>"), "kind": "write", "words": 300, "ab": word("ab"),
           "recommended": True, "lang": word("lang"), "has_voice": True}
    head = w("Plain script", "A script's <b>title</b>")
    text = f"# {head}\nTITLES: {word('t1')} | {word('t2')}\nTHUMBNAIL: {word('thumb')}\n## SCRIPT\nWords.\n"   # (no DESCRIPTION / TAGS: the kit's button)
    meta = {"title": scr["title"], "words": 300, "kind": "write", "voice": "edge-tts", "voice_label": word("voice label"),
            "has_voice": True, "ab": word("ab"), "recommended": True, "why": word("pick why"), "short": False}
    overview = {"catalogs": [cat_a, cat_b], "scripts": [scr], "requests": reqs, "auto": True, "auto_checked": True, "root": "C:/x"}
    routes = {"/api/scripts": overview, "/api/jobs": [], "/api/styles": {"styles": []}, "/api/scripts/catalog/" + A: cat_a,
              "/api/scripts/catalog/" + B: cat_b, "/api/scripts/script/" + S: {"meta": meta, "text": text}}
    return {"routes": routes, "cat": A, "script": S, "topic": ideas[2]["title"],
            "ids": {"A": A, "B": B, "S": S, "R1": R1, "R2": R2}, "cats": {A: cat_a, B: cat_b}}


# ---------------------------------------------------------------------------------------- node: the page's own scripts
HARNESS = r"""
const fs = require("fs"), vm = require("vm");
const IN = JSON.parse(fs.readFileSync(INPATH, "utf8"));
const I = require(IN.i18n).create("en", IN.en, null);
const settle = async () => { for (let k = 0; k < 8; k++) await new Promise(r => setImmediate(r)); };
const quiet = { log() {}, info() {}, warn() {}, error() {}, debug() {} };
const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

function stand(id) {                       // one element of the page: what its own code reads and writes
  const on = {};
  return { id, innerHTML: "", textContent: "", hidden: false, className: "", value: "", style: {}, dataset: {}, _on: on,
    classList: { add() {}, remove() {}, toggle() {}, contains: () => false },
    addEventListener(type, fn) { (on[type] = on[type] || []).push(fn); }, removeEventListener() {},
    querySelector: () => stand(""), querySelectorAll: () => [], closest: () => null, focus() {}, blur() {}, scrollIntoView() {},
    setAttribute() {}, getAttribute: () => null, removeAttribute() {}, appendChild() {}, pause() {}, load() {},
    options: [{ text: "" }], selectedIndex: 0, files: [] };
}

function page(routes) {                    // the page's two scripts in a fresh stand-in window; fetch answers from routes
  const els = {};
  const document = { getElementById: id => els[id] || (els[id] = stand(id)), querySelector: () => stand(""),
    querySelectorAll: () => [], createElement: () => stand(""), documentElement: stand("html"), body: stand("body"), head: stand("head") };
  const fetch = u => { u = String(u); const has = own(routes, u);
    return Promise.resolve({ ok: has, status: has ? 200 : 404, json: () => Promise.resolve(has ? JSON.parse(JSON.stringify(routes[u])) : {}) }); };
  const sb = { document, fetch, console: quiet, URLSearchParams, location: { search: "", hash: "", pathname: "/scripts", href: "/scripts" },
    localStorage: { getItem: () => null, setItem() {}, removeItem() {} }, setTimeout: () => 0, clearTimeout() {},
    setInterval: () => 0, clearInterval() {}, I18N: I, t: I.t, th: I.th, tn: I.tn,
    MyVoices: { fill() {}, open() {} }, SfxPick: { init() {}, set() {}, value: () => "" }, copyText: () => Promise.resolve(true),
    ask: () => Promise.resolve(false), say() {}, askInput: () => Promise.resolve(null), FormData: class { append() {} } };
  sb.window = sb.self = sb.parent = sb;
  vm.createContext(sb);
  for (const [name, code] of IN.scripts) vm.runInContext(code, sb, { filename: name });
  return { sb, els };
}

async function draw(F) {                   // the overview, a format's sheet, a script's sheet, the write box -> their HTML
  const { sb } = page(F.routes), $ = id => sb.document.getElementById(id);
  await settle();
  const o = { reqs: $("reqs").innerHTML, cats: $("cats").innerHTML, scrs: $("scrs").innerHTML };
  await vm.runInContext(`openCat(${JSON.stringify(F.cat)})`, sb); await settle(); o.sheet_cat = $("sheet").innerHTML;
  await vm.runInContext(`openScr(${JSON.stringify(F.script)})`, sb); await settle(); o.sheet_scr = $("sheet").innerHTML;
  await vm.runInContext(`writeFrom(${JSON.stringify(F.cat)},${JSON.stringify(F.topic)})`, sb); await settle(); o.dlg = $("dlg").innerHTML;
  return o;
}

function matches(n, sel) {                 // simple selectors only: tag, .class, #id, [attr], [attr=value], compounds, a, b
  return sel.split(",").some(part => {
    part = part.trim();
    if (!part || /[\s>+~:]/.test(part)) throw new Error("the selftest's selector reader does not know " + JSON.stringify(sel));
    const cls = (own(n.attrs, "class") ? n.attrs["class"] : "").split(/\s+/);
    const re = /^([a-zA-Z][\w-]*)|\.([\w-]+)|#([\w-]+)|\[([\w-]+)(?:=(?:"([^"]*)"|'([^']*)'|([^\]]*)))?\]/g;
    let pos = 0, m;
    while (pos < part.length && (m = re.exec(part)) && m.index === pos) {
      pos = re.lastIndex;
      if (m[1] && m[1].toLowerCase() !== n.tag) return false;
      if (m[2] && !cls.includes(m[2])) return false;
      if (m[3] && n.attrs.id !== m[3]) return false;
      if (m[4]) { if (!own(n.attrs, m[4])) return false; const v = m[5] ?? m[6] ?? m[7]; if (v !== undefined && n.attrs[m[4]] !== v) return false; }
    }
    return pos === part.length;
  });
}

function node(n, parent) {                 // a stand-in for one element Python read from the HTML (its attributes as decoded)
  const ds = {};
  for (const [k, v] of Object.entries(n.attrs)) if (k.startsWith("data-")) ds[k.slice(5).replace(/-([a-z])/g, (_, c) => c.toUpperCase())] = v;
  return { _el: true, tagName: n.tag.toUpperCase(), parentElement: parent, dataset: ds, textContent: n.text || "", hidden: false,
    getAttribute: k => (own(n.attrs, k) ? n.attrs[k] : null), hasAttribute: k => own(n.attrs, k), matches: sel => matches(n, sel),
    closest(sel) { for (let x = this; x; x = x.parentElement) if (x.matches(sel)) return x; return null; } };
}

const NAMES = [...CALLS];
function spy(sb, through) {                // every page function a handler calls -> [name, args...] (askLine answers "ANSWER")
  const calls = [], plain = a => (typeof a === "function" ? "<function>" : a && a._el ? "<this>" : a);
  for (const n of NAMES) {
    const f = sb[n];
    if (typeof f !== "function") continue;
    sb[n] = function (...a) {
      calls.push([n, ...a.map(plain)]);
      if (n === "askLine" && typeof a[3] === "function") a[3]("ANSWER");
      if (through.has(n)) return f.apply(this, a);
    };
  }
  sb.MyVoices.open = (...a) => { calls.push(["MyVoices.open", ...a.map(plain)]); };
  return calls;
}

async function act(F, A) {
  const { sb } = page(F.routes), $ = id => sb.document.getElementById(id);
  await settle();
  const through = new Set(["writeFrom"]), calls = spy(sb, through), res = { clicks: [], handlers: [], events: [] };
  for (const c of A.clicks) {              // a click: the element's own onclick='...', its ancestors', then the listeners of #<root>
    let up = null; const chain = [];
    for (let k = c.chain.length - 1; k >= 0; k--) { up = node(c.chain[k], up); chain.unshift(up); }
    const ev = { type: "click", target: chain[0], stop: false, stopPropagation() { this.stop = true; }, preventDefault() {} }, errs = [];
    $("dlg").innerHTML = "";
    for (const e of chain) {
      const code = e.getAttribute("onclick");
      if (code !== null) { try { vm.runInContext(`(function(event){${code}\n})`, sb).call(e, ev); } catch (x) { errs.push(String(x)); } }
      if (ev.stop) break;
    }
    const root = $(c.root);
    if (!ev.stop) for (const fn of root._on.click || []) { try { ev.currentTarget = root; fn.call(root, ev); } catch (x) { errs.push(String(x)); } }
    await settle();
    res.clicks.push({ calls: calls.splice(0), errs, dlg: $("dlg").innerHTML });
  }
  through.clear();
  for (const h of A.handlers) {            // every onclick='...' the page drew, run as a browser runs it (this = its element)
    const e = node({ tag: h.tag, attrs: h.attrs, text: "" }, null), errs = [], texts = [];
    for (let k = 0; k < (h.times || 1); k++) {
      try { vm.runInContext(`(function(event){${h.code}\n})`, sb).call(e, { type: "click", target: e }); } catch (x) { errs.push(String(x)); }
      texts.push(e.textContent);
    }
    res.handlers.push({ calls: calls.splice(0), errs, texts });
  }
  for (const h of A.events) {              // a hover / error handler the page should never draw: what it would run
    const e = node({ tag: h.tag, attrs: h.attrs, text: "" }, null);
    try { vm.runInContext(`(function(event){${h.code}\n})`, sb).call(e, { type: h.name.slice(2), target: e }); } catch (x) {}
  }
  res.pwned = vm.runInContext("typeof __pwned === 'undefined' ? null : __pwned", sb);
  return res;
}

(async () => {
  const out = {};
  if (IN.mode === "draw") { for (const k of Object.keys(IN.fixtures)) out[k] = await draw(IN.fixtures[k]); }
  else out.act = await act(IN.fixtures[IN.act.fixture], IN.act);
  process.stdout.write(JSON.stringify(out));
})().catch(e => { process.stdout.write(JSON.stringify({ error: String((e && e.stack) || e) })); });
"""


def run_node(payload, tmp):
    path = os.path.join(tmp, f"in_{payload['mode']}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f)
    js = os.path.join(tmp, "harness.js")
    with open(js, "w", encoding="utf-8") as f:
        f.write(HARNESS.replace("INPATH", json.dumps(path)).replace("[...CALLS]", json.dumps(
            list(CAT_FNS + SCR_FNS + REQ_FNS) + ["closeM", "req", "copyBox", "askLine", "goTop"])))
    r = subprocess.run([shutil.which("node"), js], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    try:
        out = json.loads(r.stdout or "{}")
    except ValueError:
        out = {"error": f"node printed no JSON (exit {r.returncode}): {(r.stdout or '')[-300:]} {(r.stderr or '')[-600:]}"}
    if r.returncode and "error" not in out:
        out["error"] = f"node exit {r.returncode}: {(r.stderr or '')[-600:]}"
    return out


# ---------------------------------------------------------------------------------------- Python: the HTML as a browser reads it
class Tree(HTMLParser):
    """every element of an HTML text: its tag, attributes (decoded, in order), parent and text (textContent)"""
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.nodes, self.open = [], []
        self.feed(html); self.close()

    def handle_starttag(self, tag, attrs):
        self.nodes.append({"tag": tag, "attrs": [(k, "" if v is None else v) for k, v in attrs],
                           "parent": self.open[-1] if self.open else -1, "text": ""})
        if tag not in VOID:
            self.open.append(len(self.nodes) - 1)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.open.pop()

    def handle_endtag(self, tag):
        for k in range(len(self.open) - 1, -1, -1):            # (tolerant: a stray end tag closes nothing)
            if self.nodes[self.open[k]]["tag"] == tag:
                del self.open[k:]
                break

    def handle_data(self, d):
        for k in self.open:
            self.nodes[k]["text"] += d


def attrs(n):
    d = {}
    for k, v in n["attrs"]:
        d.setdefault(k, v)                                     # (a browser keeps the first of two same-name attributes)
    return d


def skeleton(tree):
    return [(n["tag"], tuple(k for k, _ in n["attrs"])) for n in tree.nodes]


def chain(tree, i):
    out = []
    while i != -1:
        n = tree.nodes[i]
        out.append({"tag": n["tag"], "attrs": attrs(n), "text": n["text"]})
        i = n["parent"]
    return out


def up(tree, i, cls):
    """the nearest element around node i (i itself first) whose class holds cls, or -1"""
    while i != -1:
        if cls in attrs(tree.nodes[i]).get("class", "").split():
            return i
        i = tree.nodes[i]["parent"]
    return -1


def calls_of(res):
    return [c for h in res for c in h["calls"]]


def value(call):
    """(what, id) of one recorded call - ("writeFrom", <format id>), ("req:translate", <id>) ... - or None (no id in it)"""
    n, a = call[0], call[1:]
    if n in CAT_FNS + SCR_FNS + REQ_FNS:
        return (n, a[0] if a else None)
    if n == "req" and len(a) >= 2 and isinstance(a[1], dict):
        return ("req:" + str(a[0]), a[1].get("catalog", a[1].get("script")))
    return None


def checked_radio(html):
    """the write box: [(value, its label's text)] of every checked radio name=dT"""
    tr = Tree(html)
    out = []
    for i, n in enumerate(tr.nodes):
        a = attrs(n)
        if n["tag"] == "input" and a.get("type") == "radio" and a.get("name") == "dT" and "checked" in a:
            lab = n["parent"]
            while lab != -1 and tr.nodes[lab]["tag"] != "label":
                lab = tr.nodes[lab]["parent"]
            out.append((a.get("value"), tr.nodes[lab]["text"] if lab != -1 else ""))
    return out


def main():
    if not shutil.which("node"):
        print("  skip: node is not installed (the page side is checked in a browser instead)")
        print("ALL OK (0 checks) - skipped, no node")
        return
    page_src = open(os.path.join(STATIC, "scripts.html"), encoding="utf-8").read()
    scripts = [(f"scripts.html#{k + 1}", m.group(1)) for k, m in
               enumerate(re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", page_src, re.S))]
    en = json.load(open(os.path.join(STATIC, "i18n", "en.json"), encoding="utf-8"))
    FX = {"plain": fixture(False), "hostile": fixture(True)}
    HI = FX["hostile"]["ids"]
    tmp = tempfile.mkdtemp(prefix="yta_scripts_chips_selftest_")
    try:
        base = {"i18n": os.path.join(STATIC, "i18n.js"), "en": en, "scripts": scripts,
                "fixtures": {k: {x: v[x] for x in ("routes", "cat", "script", "topic")} for k, v in FX.items()}}
        print("1. what the page draws: the same elements and attributes with hostile words as with plain ones")
        drawn = run_node(dict(base, mode="draw"), tmp)
        ok("error" not in drawn, f"node ran the page's scripts and drew every part ({drawn.get('error', 'ok')[:900]})")
        if "error" in drawn:
            return
        trees = {k: {b: Tree(drawn[k][b]) for b in BLOCKS} for k in ("plain", "hostile")}
        for b in BLOCKS:
            sp, sh = skeleton(trees["plain"][b]), skeleton(trees["hostile"][b])
            diff = next((f"element {k + 1}: {x} vs {y}" for k, (x, y) in enumerate(zip(sp, sh)) if x != y),
                        f"{len(sp)} vs {len(sh)} elements" if len(sp) != len(sh) else "")
            ok(len(sp) > 0 and not diff, f"#{ROOT_OF[b]} ({b}): {len(sh)} elements, the same with the hostile data"
               + (f" - FIRST DIFFERENCE (plain vs hostile) {diff}" if diff else ""))
        evs = [(b, n["tag"], k) for b in BLOCKS for n in trees["hostile"][b].nodes for k, _ in n["attrs"]
               if k.startswith("on") and k != "onclick"]
        ok(not evs, "no element the page draws has a hover / error / other handler of its own (only its onclick buttons)"
           + (f" - found: {evs[:6]}" if evs else ""))
        imgs = [(b, n["tag"]) for b in BLOCKS for n in trees["hostile"][b].nodes if n["tag"] in ("img", "script", "iframe", "svg")]
        ok(not imgs, "no <img> / <script> / <iframe> / <svg> came out of a title" + (f" - found: {imgs[:6]}" if imgs else ""))

        print("2. the idea chips")
        cats = trees["hostile"]["cats"]
        chips = [i for i, n in enumerate(cats.nodes) if n["tag"] == "span" and "chip" in attrs(n).get("class", "").split()]
        cards = {}
        for i in chips:
            card = up(cats, i, "card")
            h4 = next((j for j, n in enumerate(cats.nodes) if n["tag"] == "h4" and up(cats, j, "card") == card), -1)
            cards.setdefault(cats.nodes[h4]["text"] if h4 != -1 else "?", []).append(i)
        by_name = {c["name"]: c for c in FX["hostile"]["cats"].values()}
        label = {HI["A"]: "format A", HI["B"]: "format B"}
        ok(set(cards) == set(by_name), f"each format card has its chips ({len(chips)} chips on {len(cards)} cards)")
        want_click = []
        for name, idx in cards.items():
            c = by_name.get(name) or {"topic_ideas": [], "id": None}
            ideas, lb = c["topic_ideas"], label.get(c["id"], "?")
            ok(len(idx) == min(6, len(ideas)), f"{lb}: {len(idx)} chips for {len(ideas)} ideas (6 at most)")
            for k, i in enumerate(idx):
                a, title = attrs(cats.nodes[i]), ideas[k]["title"] if k < len(ideas) else None
                extra = [x for x in a if x != "class" and not x.startswith("data-")]
                ok(a.get("class") == "chip" and not extra, f"{lb}, chip {k + 1}: only its class and data-* attributes"
                   + (f" - it also has {extra}" if extra else ""))
                ok(cats.nodes[i]["text"] == title, f"{lb}, chip {k + 1}: its text is the title {title!r}"
                   + ("" if cats.nodes[i]["text"] == title else f" (it shows {cats.nodes[i]['text']!r})"))
                want_click.append((c["id"], title, k, i))

        print("3. a click on a chip hands writeFrom that card's id and that title; the write box has that idea ticked")
        h4a = next(j for j, n in enumerate(cats.nodes) if n["tag"] == "h4" and n["text"] == FX["hostile"]["cats"][HI["A"]]["name"])
        handlers, hmeta = [], []
        for b in BLOCKS:
            for n in trees["hostile"][b].nodes:
                a = attrs(n)
                if "onclick" in a:
                    handlers.append({"tag": n["tag"], "attrs": a, "code": a["onclick"], "times": 2 if a.get("id") == "eBtn" else 1})
                    hmeta.append((b, n))
        events = [{"tag": n["tag"], "attrs": attrs(n), "name": k, "code": v} for b in BLOCKS for n in trees["hostile"][b].nodes
                  for k, v in n["attrs"] if k.startswith("on") and k != "onclick"]
        clicks = [{"root": "cats", "chain": chain(cats, i)} for _, _, _, i in want_click] + [{"root": "cats", "chain": chain(cats, h4a)}]
        done = run_node(dict(base, mode="act", act={"fixture": "hostile", "clicks": clicks, "handlers": handlers, "events": events}), tmp)
        ok("error" not in done, f"node ran the clicks and the handlers ({done.get('error', 'ok')[:900]})")
        if "error" in done:
            return
        res = done["act"]
        for (cid, title, k, _), got in zip(want_click, res["clicks"]):
            wf = [c for c in got["calls"] if c[0] == "writeFrom"]
            good = not got["errs"] and wf == [["writeFrom", cid, title]]
            ok(good, f"click on the chip {title!r}: writeFrom({cid!r}, that title), once" + ("" if good else f" - got {wf} {got['errs'][:2]}"))
            rad = checked_radio(got["dlg"])
            good = len(rad) == 1 and rad[0][0] == str(k) and title in rad[0][1]
            ok(good, f"...the write box opens with that idea ticked (radio {k}, its label holds the title)" + ("" if good else f" - checked: {rad}"))
        last = res["clicks"][-1]
        ok(not last["calls"] and not last["errs"], "a click on the card's name (not a chip) opens nothing"
           + (f" - got {last['calls']} {last['errs'][:2]}" if last["calls"] or last["errs"] else ""))

        print("4. every onclick the page draws runs and passes exactly its id")
        bad = [(b, n["tag"], attrs(n).get("onclick", "")[:70], h["errs"][:1]) for (b, n), h in zip(hmeta, res["handlers"]) if h["errs"]]
        ok(not bad, f"all {len(handlers)} onclick handlers run without an error" + (f" - {bad[:4]}" if bad else ""))
        want = {"reqs": {("writeFrom", HI["B"]), ("openScr", HI["S"]), ("cancelReq", HI["R2"])},
                "cats": {(f, c) for c in (HI["A"], HI["B"]) for f in ("writeFrom", "counter", "openCat", "removeCat")},
                "scrs": {("openScr", HI["S"]), ("removeScr", HI["S"])},
                "sheet_cat": {("writeFrom", HI["A"]), ("counter", HI["A"]), ("req:translate", HI["A"])},
                "sheet_scr": {("req:publish", HI["S"]), ("saveScr", HI["S"]), ("req:tweak", HI["S"]), ("req:similar", HI["S"]),
                              ("req:translate", HI["S"]), ("uploadScr", HI["S"]), ("voiceScr", HI["S"]), ("addStyle", HI["S"]),
                              ("videoScr", HI["S"])},
                "dlg": {("moreIdeas", HI["A"])}}
        for b in BLOCKS:
            got = [h for (bb, _), h in zip(hmeta, res["handlers"]) if bb == b]
            seen = {v for v in map(value, calls_of(got)) if v}
            ok(seen == want[b], f"#{ROOT_OF[b]} ({b}): its buttons pass exactly their ids - {', '.join(sorted(x for x, _ in want[b]))}"
               + ("" if seen == want[b] else f" - missing {sorted(want[b] - seen, key=str)[:4]}, wrong {sorted(seen - want[b], key=str)[:4]}"))
        reqc = [c for c in calls_of(res["handlers"]) if c[0] == "req"]
        exact = {("translate", "catalog"): {"catalog": HI["A"], "lang": "ANSWER"}, ("translate", "script"): {"script": HI["S"], "lang": "ANSWER"},
                 ("tweak", "script"): {"script": HI["S"], "notes": "ANSWER"}, ("similar", "script"): {"script": HI["S"], "notes": "ANSWER"},
                 ("publish", "script"): {"script": HI["S"]}}
        wrong = [c for c in reqc if exact.get((c[1], "catalog" if "catalog" in c[2] else "script")) != c[2]]
        ok(len(reqc) == 5 and not wrong, f"the requests a sheet sends carry the id and what the member typed, nothing else ({len(reqc)} requests)"
           + (f" - {wrong[:3]}" if wrong else ""))
        wfs = [c for c in calls_of(res["handlers"]) if c[0] == "writeFrom"]
        ok(wfs and all(c in (["writeFrom", c[1], ""], ["writeFrom", c[1]]) for c in wfs),
           "a New script / See the ideas button opens the write box with no idea picked (writeFrom(id, \"\") / writeFrom(id))")
        eb = [(n, h) for (b, n), h in zip(hmeta, res["handlers"]) if attrs(n).get("id") == "eBtn"]
        good = len(eb) == 1 and eb[0][1]["texts"] == [en["scripts.write.hide_earlier"], eb[0][0]["text"]]
        ok(good, "the write box's Show earlier ideas button: hide, then its own label (with the count) again"
           + ("" if good else f" - {eb[0][1]['texts']} vs {eb[0][0]['text']!r}" if len(eb) == 1 else f" - {len(eb)} buttons"))
        ok(res.get("pwned") is None, "nothing the hostile words hold ran in the page (globalThis.__pwned is not set)"
           + ("" if res.get("pwned") is None else f" - it was set to {res.get('pwned')!r}"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


main()
if FAILED:
    raise SystemExit(f"{len(FAILED)} FAILED:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
