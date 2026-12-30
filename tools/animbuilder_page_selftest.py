"""Animation Builder - the page (WP6 of research/animation_builder/DESIGN.md, section 3): the #anim tab of the home page, its module
app/static/animbuilder.js and its texts in the 7 interface languages. No browser, no studio, no network: it reads the files, runs the
module's pure helpers in node and runs tools/i18n_selftest.py --strict.

  .venv\\Scripts\\python.exe tools\\animbuilder_page_selftest.py      -> "ALL OK (N checks)" or the first failed check
  ABP_ALL=1 ...                                                       report every failed check instead of stopping at the first

  1. wiring: the nav button #tAnim data-f="anim" (the bar: HOME - was Styles -, GTA 6 Farm, Animation Builder, Ideation - Papa Tahibou TALL 2026-11-09 evening; its title through idx.nav.anim_title), #pAnim
     with #abApp in <main>, the GTA 6 Farm shortcut /#anim:gta6 (gta6.html -> index.html -> AnimBuilder.load("gta")),
     PAGES anim:"Anim", the page() hook, <script src="/static/animbuilder.js"> right after ask.js and before the main inline script,
     .abc in pvHover (one preview per card), the shared 3 s interval polls only while #pAnim shows, the /#anim tab in ideation.html +
     gta6.html (the same order), the rtl.css plaintext classes, KEEP_EN "Animation Builder", the "Anim" PAGES suffix in
     tools/i18n_selftest.py; the module itself: an IIFE exporting window.AnimBuilder = {load, poll}, no confirm() / alert(), every
     localStorage access inside its try/catch helpers, card previews lazy (data-src, preload none, a poster always), lazyVids after
     an insert, the restart bar on a 404, "make my video" the only console command
  2. texts: every t() / th() / tn() / data-i18n key animbuilder.js and #pAnim use is in all 7 files with the same {params} and HTML
     tags, KEEP_EN names kept, Arabic plurals in all 6 forms, every key built from a prefix (`idx.anim.kind.${k}`) exists for every
     value the page can build (the kinds = studio/animkinds.KINDS, the section-4 refusal codes ...), no en.json idx.anim.* key unused,
     restart.page.anim present, no key ends in a plural form name
  3. node --check app/static/animbuilder.js, then the module in node (no page): its pure helpers - colour lightness + the colour
     guards (light >= 0.6, dark <= 0.35), the plan check's one tip, the search / kind / layout filter, reel windows "#t=a,b", the hover
     order clip > render window > reel window, the tick rules (1-24, a gone style, item_card / teaser_strip once), the name rule
  4. tools/i18n_selftest.py --strict passes (every page of the studio)
The real user_styles/ (a junction to the owner's styles in the worktree) is listed before and after: unchanged."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "app", "static")
JSF = os.path.join(STATIC, "animbuilder.js")
LANGS = ("en", "de", "es", "pt-BR", "fr", "nl", "ar")
FORMS = ("zero", "one", "two", "few", "many", "other")
KEEP_GOING = os.environ.get("ABP_ALL") == "1"
N, FAILED = [0], []
TMP = tempfile.mkdtemp(prefix="abpage_selftest_")


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = no_net        # nothing here may reach the network
socket.create_connection = no_net
_US = os.path.join(ROOT, "user_styles")
REAL = sorted(os.listdir(_US)) if os.path.isdir(_US) else None   # the owner's styles through the junction: read-only, listed only

try:
    IDX = read("app", "static", "index.html")
    JS = read("app", "static", "animbuilder.js")

    # ================================================================== 1. wiring
    print("1. wiring")
    nav = re.search(r'<button data-f="anim" id="tAnim" onclick="page\(\'anim\'\)" title="([^"]*)" data-i18n-title="idx\.nav\.anim_title">'
                    r'Animation Builder<em class="hot">NEW</em></button>', IDX)
    ok(bool(nav), "index.html: the nav button #tAnim data-f=\"anim\" -> page('anim'), its title through idx.nav.anim_title")
    _nav = re.search(r'<nav id="nav"[^>]*>(.*?)</nav>', IDX, re.S)
    ok(bool(_nav) and re.findall(r'data-f="(\w+)"', _nav.group(1))[:5] == ["cat", "gta6", "ri", "anim", "idea"],
       "index.html: the tab bar starts HOME (data-f cat), GTA 6 Farm, Reaper Intelligence (the owner 2026-11-25: next to GTA 6 Farm), "
       "Animation Builder, Ideation (Papa Tahibou TALL 2026-11-09 evening)")
    ok('data-f="addons"' not in IDX, "index.html: no Add-ons tab any more (Papa Tahibou TALL 2026-11-09: too many tabs)")
    main = IDX[IDX.find("<main>"):IDX.find("</main>")]
    pa = re.search(r'<div id="pAnim" hidden>.*?<div id="abApp"></div>\s*</div>', main, re.S)
    ok(bool(pa), "index.html: #pAnim (hidden) inside <main> holds the #abApp the module fills")
    ok(main.find('id="pIg"') < main.find('id="pAnim"') < main.find('id="pVids"'), "index.html: #pAnim after #pIg, before #pVids")
    PANIM = pa.group(0) if pa else ""
    ok('const PAGES={cat:"Cat",trend:"Trend",ig:"Ig",anim:"Anim",' in IDX, "index.html: PAGES has anim:\"Anim\" (#pAnim + #tAnim both exist)")
    ok('if(p==="anim"){AnimBuilder.load(window._abScope||"");window._abScope=null;}' in IDX,
       "index.html: page('anim') loads the tab (lazy, its first open) with the scope a deep link asked for (none = everything)")
    ok(IDX.count('h==="anim:gta6"){window._abScope="gta";') == 2, "index.html: /#anim:gta6 (start + hashchange) opens it with the GTA scope")
    s_ask, s_ab = IDX.find('<script src="/static/ask.js"></script>'), IDX.find('<script src="/static/animbuilder.js"></script>')
    ok(s_ask > 0 and s_ab == s_ask + len('<script src="/static/ask.js"></script>\n') + (1 if IDX[s_ask:s_ab].count("\r") else 0),
       "index.html: animbuilder.js loads right after ask.js")
    nxt = IDX.find("<script>", s_ab)                   # only other script FILES in between (livewatch.js since ea087f9, 2026-11-17: the
    ok(s_ab > 0 and nxt > s_ab and re.fullmatch(r'(\s*<script src="/static/[\w.-]+\.js"></script>\s*)+', IDX[s_ab:nxt])   # old
       and IDX.find("const PAGES=", nxt) > nxt,        # "< 60 characters" check failed on main from then on)
       "index.html: ... and before the main inline script (whose /#anim start calls page('anim') while it runs)")
    ok('const c=el.closest(".hs,.cs,.rs,.abc");' in IDX, "index.html: pvHover knows .abc cards (the hovered card plays, Moving previews off)")
    ok('if(!$("#pAnim").hidden)AnimBuilder.poll();' in IDX, "index.html: the shared 3 s interval polls the tab only while it shows")
    for page in ("ideation.html", "gta6.html"):
        _src = read("app", "static", page)
        _nv = re.search(r'<nav id="nav"[^>]*>(.*?)</nav>', _src, re.S)
        ok('<a data-f="anim" href="/#anim">Animation Builder<em class="hot">NEW</em></a>' in _src and bool(_nv)
           and re.findall(r'data-f="(\w+)"', _nv.group(1))[:5] == ["cat", "gta6", "ri", "anim", "idea"],
           f"{page}: the /#anim tab in its tab bar, the bar starting HOME (data-f cat), GTA 6 Farm, Reaper Intelligence (the owner "
           f"2026-11-25), Animation Builder, Ideation (Papa Tahibou TALL 2026-11-09 "
           f"evening; same data-f: ⚙ Tabs hides it on every page)")
    G6 = read("app", "static", "gta6.html")
    ok(re.search(r'<a class="ablink" id="gAnim" href="/#anim:gta6"[^>]*data-i18n-title="gta6\.anim\.title">', G6) is not None
       and 'const ga=$("#gAnim");if(ga)ga.hidden=o.has("anim");' in G6 and '.concat("anim")' in G6,
       "gta6.html: the Animation Builder shortcut in the farm's tab row (/#anim:gta6), hidden by ⚙ Customize like a tab")
    rtl = read("app", "static", "rtl.css")
    ok(re.search(r"\[dir=rtl\] :is\([^)]*\.abc \.nm,\.abc \.src,\.abg \.gh b,\.abd h3\)\{unicode-bidi:plaintext\}", rtl) is not None,
       "rtl.css: English names on cards / group heads / the detail title keep their own direction in Arabic")
    sys.path.insert(0, ROOT)
    from app import i18n as I                                       # noqa: E402
    ok("Animation Builder" in I.KEEP_EN, "app/i18n.py: KEEP_EN has \"Animation Builder\" (the name stays English everywhere)")
    st = read("tools", "i18n_selftest.py")
    ok(re.search(r'for p in \([^)]*"Anim"\)\}', st) is not None, "tools/i18n_selftest.py: \"Anim\" is an element-id suffix of the PAGES map")
    ok(re.search(r'"animbuilder\.js": \{"make my video": _CMD\}', st) is not None, "tools/i18n_selftest.py: the module's console command is ALLOWed")

    code = re.sub(r"/\*.*?\*/", "", JS, flags=re.S)
    code = re.sub(r"\A(?:\s*//[^\n]*\n)+", "", code)      # (the licence notice on line 1 is a comment, not code)
    ok(code.lstrip().startswith("(function(){") and code.rstrip().endswith("})();"), "animbuilder.js: one IIFE (nothing leaks but window.AnimBuilder)")
    ok(re.search(r"G\.AnimBuilder=\{load,poll,_test:", JS) is not None, "animbuilder.js: window.AnimBuilder = {load, poll, _test} (the 9.2 contract: load())")
    ok(not re.search(r"(?<![\w.])(confirm|alert)\(", code), "animbuilder.js: never confirm() / alert() (blocked in the Browser pane: ask() / say())")
    ok(code.count("localStorage") == 2 and "function lsGet(k,d){try{" in JS and "function lsSet(k,v){try{" in JS,
       "animbuilder.js: localStorage only through lsGet / lsSet, each in try/catch")
    card = re.search(r"function cardHtml\(a,tab\)\{.*?\n\}?function groupHtml", JS, re.S)
    ch = card.group(0) if card else ""
    ok(ch.count("<video") == 1 and "data-src=" in ch and 'preload="none"' in ch and "poster=" in ch and " src=" not in ch,
       "a card: exactly one <video data-src poster preload=\"none\"> - never an eager src (the 87-previews CPU bug)")
    ok("lazyVids(root)" in JS and "function watch(root)" in JS, "inserted cards go through the page's lazyVids (+ the posters on screen, 3 at a time)")
    ok("removeAttribute(\"src\")" in JS and "PN<3" in JS, "a card that leaves the screen gives its video back; posters: 3 requests in flight")
    ok("StudioUpdate.need(t(\"restart.page.anim\"))" in JS, "a 404 (a studio started before the API) shows the restart bar")
    ok(re.findall(r"<code[^>]*>([^<$]*)</code>", JS) == ["make my video"], "the only console command on the page is \"make my video\"")
    ok("#t=${a},${b}" in JS and "function winGuard" in JS and 'document.addEventListener("timeupdate",winGuard,true)' in JS,
       "a reel window plays as #t=a,b and loops inside it (timeupdate guard, caught on the way down)")

    # ================================================================== 2. texts
    print("2. texts (7 languages)")
    spec = importlib.util.spec_from_file_location("i18n_st", os.path.join(ROOT, "tools", "i18n_selftest.py"))
    ist = importlib.util.module_from_spec(spec); spec.loader.exec_module(ist)       # its scanner (its checks run in step 4)
    D = {c: json.load(open(I.path(c), encoding="utf-8")) for c in LANGS}
    en = D["en"]
    lit, dyn = set(), set()
    for off, blk in ist.scripts_of("animbuilder.js")[1]:
        clean = ist.strip_js_comments(blk)
        for m in ist.KEY_CALL.finditer(clean):
            k = m.group(3)
            (dyn.add(k.split("${")[0]) if "${" in k else lit.add(k))
        for m in ist.ATTR_KEY.finditer(clean):
            lit.add(m.group(3))
    lit |= set(m.group(3) for m in ist.ATTR_KEY.finditer(PANIM))
    lit.add("idx.nav.anim_title")
    ok(len(lit) > 100 and all(re.fullmatch(r"[a-z0-9_]+(\.[a-z0-9_-]+)+", k) for k in lit), f"{len(lit)} keys used literally, all well formed")
    # every value the page can build behind a prefix (and nothing more in en.json under it)
    from studio import animkinds as AK                              # noqa: E402  (light: nothing heavy at import time)
    kinds_js = re.search(r'const KINDS=\[([^\]]*)\]', JS).group(1).replace('"', "").split(",")
    ok(kinds_js == list(AK.KINDS) or sorted(kinds_js) == sorted(AK.KINDS), "the page's kinds = studio/animkinds.KINDS (every kind the index gives has a chip)")
    CODES = ["no_name", "name_taken", "none_ticked", "too_many", "twice", "source_gone", "broken", "busy", "in_use", "not_builder",
             "not_found", "bad_color", "bad_key", "error"]                  # DESIGN section 4 refusals + the page's own fallback
    BUILT = {"idx.anim.kind.": [k for k in AK.KINDS if k != "other"], "idx.anim.layout.": ["any", "over", "full"],
             "idx.anim.group.": ["video", "style", "kind"], "idx.anim.preset.": ["original", "gta6", "neon", "gold", "red", "teal"],
             "idx.anim.color.": ["accent", "accent2", "light", "dark"], "idx.anim.fonts.": ["keep", "gta6"],
             "idx.anim.pace.": ["calm", "normal", "fast"], "idx.anim.density.": ["auto", "calm", "normal", "busy"],
             "idx.anim.tip.": ["labels", "numbers", "full", "over", "console"], "idx.anim.reel.": ["waiting", "rendering", "done", "error"],
             "idx.anim.why.": CODES}
    ok(dyn == set(BUILT), f"the keys built from a prefix are exactly {sorted(BUILT)}" + (f" (page: {sorted(dyn)})" if dyn != set(BUILT) else ""))
    built = {p + v for p, vs in BUILT.items() for v in vs}
    used = lit | built
    ok("idx.anim.kind.misc" in lit and "idx.anim.kind.other" not in en, "kind \"other\" shows idx.anim.kind.misc (a key never ends in a plural form name)")
    bad_last = [k for k in en if k.startswith("idx.anim.") and k.rsplit(".", 1)[1] in FORMS and f"{k.rsplit('.', 1)[0]}.one" not in en]
    ok(not bad_last, "no idx.anim.* key ends in zero / one / two / few / many / other unless it is a real plural" + (f": {bad_last}" if bad_last else ""))
    base = lambda k: k[:-6] if k.endswith(".other") else k[:-4] if k.endswith(".one") else k   # noqa: E731
    mine_en = {k for k in en if k.startswith(("idx.anim.", "idx.nav.anim_title", "restart.page.anim"))}
    unused = sorted(k for k in mine_en if base(k) not in used and k not in used)
    ok(not unused, "no en.json idx.anim.* key unused" + (f": {unused[:8]}" if unused else ""))
    own = {k for k in used if k.startswith(("idx.anim.", "idx.nav.anim", "restart.page.anim"))}
    plural = {k for k in used if f"{k}.other" in en}
    ok({"idx.anim.count", "idx.anim.uses", "idx.anim.videos", "idx.anim.tray", "idx.anim.gone"} <= plural,
       "counts are plurals (animations, uses, videos, ticked, gone) - never a hand-made plural s")
    ok("restart.page.anim" in en and en["restart.page.anim"] == "The Animation Builder", "restart.page.anim (the restart bar's page name)")
    missing, badp, badt, keep = [], [], [], []
    for k in sorted(used):
        if k in plural:
            src = en[f"{k}.other"]
            for c in LANGS:
                forms = [f for f in FORMS if f"{k}.{f}" in D[c]]
                if "other" not in forms or (c == "ar" and len(forms) != 6):
                    missing.append(f"{c}:{k}.*")
                for f in forms:
                    v = D[c][f"{k}.{f}"]
                    if not ist.params(v) <= ist.params(src) | {"n"}:
                        badp.append(f"{c}:{k}.{f}")
                    if ist.tags(v) != ist.tags(src):
                        badt.append(f"{c}:{k}.{f}")
            continue
        if k not in en:
            missing.append(f"en:{k}"); continue
        src = en[k]
        for c in LANGS[1:]:
            v = D[c].get(k)
            if not v or not v.strip():
                missing.append(f"{c}:{k}"); continue
            if ist.params(v) != ist.params(src):
                badp.append(f"{c}:{k}")
            if ist.tags(v) != ist.tags(src):
                badt.append(f"{c}:{k}")
            for name in I.KEEP_EN:
                if re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", src) and name not in v:
                    keep.append(f"{c}:{k} ({name})")
    ok(not missing, f"every key the page uses ({len(own)} of its own + shared common.* / idx.common.*) is in all 7 files" + (f" - missing: {missing[:8]}" if missing else ""))
    ok(not badp, "the same {params} in every language" + (f" - differ: {badp[:8]}" if badp else ""))
    ok(not badt, "the same HTML tags in every language" + (f" - differ: {badt[:8]}" if badt else ""))
    ok(not keep, "feature names (KEEP_EN: Animation Builder, Claude ...) stay English in every translation" + (f" - {keep[:6]}" if keep else ""))
    ar_pl = [b for b in plural if b.startswith("idx.anim.")]
    ok(ar_pl and all(all(f"{b}.{f}" in D["ar"] for f in FORMS) for b in ar_pl), f"Arabic: the {len(ar_pl)} plurals have all six forms")
    ok(all(D[c].get("idx.anim.title", "").startswith("Animation Builder.<br><span class=\"g\">") for c in LANGS),
       "the tab's title keeps \"Animation Builder.\" + its gradient line in every language")
    html_keys = set(m.group(3) for m in ist.ATTR_KEY.finditer(PANIM))
    tx = {m.group(1): re.sub(r"<[^>]+>", "", m.group(2)) for m in re.finditer(r'data-i18n(?:-html)?="([^"]+)">(.*?)</(?:span|p|h2)>', PANIM, re.S)}
    ok(html_keys == {"idx.anim.title", "idx.anim.sub", "idx.anim.step1", "idx.anim.step2", "idx.anim.step3"}
       and all(" ".join(tx[k].split()) == " ".join(re.sub(r"<[^>]+>", "", en[k]).split()) for k in html_keys),
       "#pAnim's markup texts (title, intro, 3 steps) = en.json")

    # ================================================================== 3. node: syntax + the pure helpers
    print("3. node")
    nodeexe = shutil.which("node")
    ok(bool(nodeexe), "node is installed")
    r = subprocess.run([nodeexe, "--check", JSF], capture_output=True, text=True)
    ok(r.returncode == 0, "node --check app/static/animbuilder.js" + (f": {r.stderr.strip()[:300]}" if r.returncode else ""))
    harness = r"""
const vm = require("vm"), fs = require("fs");
globalThis.window = globalThis;
globalThis.t = (k, p) => k + (p ? JSON.stringify(p) : ""); globalThis.th = globalThis.t; globalThis.tn = (k, n) => k + ":" + n;
globalThis.I18N = {num: String, list: a => a.join(", "), has: () => true, date: String, clock: String};
vm.runInThisContext(fs.readFileSync(process.argv[2], "utf8"), {filename: "animbuilder.js"});
const T = AnimBuilder._test, out = [];
const eq = (a, b, what) => out.push([JSON.stringify(a) === JSON.stringify(b), what + " -> " + JSON.stringify(a)]);
eq(typeof AnimBuilder.load + typeof AnimBuilder.poll, "functionfunction", "AnimBuilder.load / poll exist (loading the file touches no page)");
eq([T.lum("#000000"), T.lum("#FFFFFF"), Math.round(T.lum("#FF2D55") * 100) / 100, T.lum("#12"), T.lum(null)], [0, 1, 0.59, null, null], "lightness");
eq(T.colorGuard({accent: "#FF2D55"}), "", "custom colours: a main colour alone is fine");
eq([T.colorGuard({}), T.colorGuard({accent: "#12"}), T.colorGuard({accent: "#FF2D55", accent2: "red"})], ["bad_color", "bad_color", "bad_color"], "a missing / short / named colour = bad_color");
eq(T.colorGuard({accent: "#FF2D55", light: "#333333"}), "bad_light", "the light parts need L >= 0.6");
eq(T.colorGuard({accent: "#FF2D55", dark: "#EEEEEE"}), "bad_dark", "the dark parts need L <= 0.35");
eq(T.colorGuard({accent: "#FF2D55", accent2: "#3DF2C4", light: "#FFF3D6", dark: "#081036"}), "", "the GTA 6 colours pass");
const A = (kind, layout, pics) => ({kind, layout, pics: !!pics});
eq(T.planCheck([]).tip, "", "plan check: nothing ticked, no tip");
eq(T.planCheck([A("numbers", "full")]).tip, "labels", "no label -> the label tip first");
eq(T.planCheck([A("labels", "over")]).tip, "numbers", "then the number tip");
eq(T.planCheck([A("labels", "over"), A("numbers", "over")]).tip, "full", "then one full-screen animation");
eq(T.planCheck([A("labels", "full"), A("numbers", "full")]).tip, "over", "then one on the footage");
eq(T.planCheck([A("labels", "over", 1), A("numbers", "full", 1)]).tip, "console", "most picks console only -> its tip");
eq(T.planCheck([A("labels", "over"), A("numbers", "full", 1)]).tip, "console", "half console only counts too");
eq(T.planCheck([A("labels", "over"), A("numbers", "full"), A("maps", "full")]).tip, "", "a balanced set: no tip");
eq(T.planCheck([A("maps", "full")]).cover.filter(x => x[1]).map(x => x[0]), ["maps"], "the coverage line ticks the kinds it has");
const a = () => ({key: "flight_probe:fp_routemap", fn: "fp_routemap", name: "Route map", desc: "A line draws between two places",
                  style_name: "Flight Probe", tags: ["map"], kind: "maps", layout: "full"});
eq([T.passes(a(), {q: "route probe"}), T.passes(a(), {q: "ROUTE  map "}), T.passes(a(), {q: "route zebra"})], [true, true, false], "search: every word, any field (name, style, fn ...)");
eq([T.passes(a(), {kind: "maps"}), T.passes(a(), {kind: "labels"}), T.passes(a(), {layout: "full"}), T.passes(a(), {layout: "over"}), T.passes(a(), {layout: "any"})],
   [true, false, true, false, true], "kind and layout chips");
eq(T.winOf({url: "/static/styles/flighttest.mp4", a: 28.456, b: 32.5}), {src: "/static/styles/flighttest.mp4#t=28.46,32.5", a: 28.46, b: 32.5}, "a reel window = #t=a,b (+ its loop bounds)");
eq([T.winOf(null), T.winOf({url: "/x.mp4", a: 3, b: 3})], [null, {src: "/x.mp4"}], "no window / an empty one");
const w = {url: "/w.mp4", a: 1, b: 2}, v = {url: "/api/animbuilder/vwin/e_0123456789ab", a: 5, b: 7};
eq([T.previewOf({clip: "/c.mp4", vwin: v, win: w}).src, T.previewOf({vwin: v, win: w}).src, T.previewOf({win: w}).src, T.previewOf({})],
   ["/c.mp4", "/api/animbuilder/vwin/e_0123456789ab#t=5,7", "/w.mp4#t=1,2", null], "hover order: clip > the render's window > the reel window > none");
const k = (key, fn, kn, okk) => ({key, fn, keep_name: !!kn, ok: okk !== false});
const many = Array.from({length: 24}, (_, i) => k("s:f" + i, "f" + i));
eq([T.tickBlock(null, [], 24), T.tickBlock(k("s:x", "x", 0, false), [], 24), T.tickBlock(k("s:x", "x"), many, 24), T.tickBlock(k("s:x", "x"), many.slice(1), 24)],
   ["bad_key", "source_gone", "too_many", ""], "ticks: unknown / its style gone / the 25th refused / the 24th fine");
eq([T.tickBlock(k("topten:item_card", "item_card", 1), [k("insolite:item_card", "item_card", 1)], 24), T.tickBlock(k("a:ft_x", "ft_x"), [k("b:ft_x", "ft_x")], 24)],
   ["twice", ""], "item_card / teaser_strip once (their own names), any other function from two styles is fine");
eq(T.twiceKeys([k("a:item_card", "item_card", 1), k("b:item_card", "item_card", 1), k("c:teaser_strip", "teaser_strip", 1)]), ["a:item_card", "b:item_card"], "the twice refusal names both");
eq([T.cleanName("  My   GTA \n mix "), T.cleanName("x".repeat(50)).length, T.cleanName(null)], ["My GTA mix", 40, ""], "a style name: spaces collapsed, 40 at most");
eq([T.keysOf({a: 1, b: 2}), T.keysOf(["x"]), T.keysOf(null)], [["a", "b"], ["x"], []], "mine.json added / hidden as an object or a list");
eq([T.reelMin({n: 12}), T.reelMin({n: 30}), T.reelMin({n: 1})], [4, 4, 1], "the reel line's minutes (12 slots at most)");
eq([T.isGta({style: "gta_guide"}), T.isGta({style: "gamehype"}), T.isGta({style: "gta_countdown"}), T.isGta({style: "flight_probe"}), T.isGta({}), T.isGta(null)],
   [true, true, true, false, false, false], "the GTA scope: the 7 GTA style packs + Game Hype, nothing else");
console.log(JSON.stringify(out));
"""
    hf = os.path.join(TMP, "harness.js")
    with open(hf, "w", encoding="utf-8") as f:
        f.write(harness)
    r = subprocess.run([nodeexe, hf, JSF], capture_output=True, text=True, encoding="utf-8")
    ok(r.returncode == 0 and r.stdout.strip().startswith("["), "the module runs in node without a page" + (f": {r.stderr.strip()[-400:]}" if r.returncode else ""))
    for good, what in json.loads(r.stdout.strip() or "[]"):
        ok(good, what)

    # ================================================================== 4. the studio-wide i18n selftest
    print("4. tools/i18n_selftest.py --strict")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "i18n_selftest.py"), "--strict"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=900)
    last = (r.stdout.strip().splitlines() or [""])[-1]
    ok(r.returncode == 0 and last.startswith("ALL OK") and last.endswith("--strict"), f"i18n_selftest --strict: {last or r.stderr.strip()[-300:]}")
    ok("[SCOPE] skip" not in r.stdout and "skip: node" not in r.stdout, "its SCOPE check ran (node + esbuild: no local t / th / tn hides the helpers)")
finally:
    if REAL is not None:
        ok(sorted(os.listdir(_US)) == REAL, "the real user_styles/ listing is unchanged")
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    raise SystemExit(f"FAILED: {len(FAILED)} of {N[0]} checks")
print(f"ALL OK ({N[0]} checks)")
