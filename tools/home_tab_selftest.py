"""HOME - the studio's first tab (Papa Tahibou TALL 2026-11-13: the "Styles" tab is now HOME; the effort choice is on HOME, where a video starts).
No browser, no network: it reads the pages, the 7 language files, the docs and What's new, runs app/static/effortpick.js in node with
a tiny stand-in page, and posts the field it writes through Flask's test client into a temp projects/ folder (never the real one).

  .venv\\Scripts\\python.exe tools\\home_tab_selftest.py     -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

  1. the tab bar: every page with the studio's tab bar (index.html, gta6.html, ideation.html, assistant.html - the AI assistant tab,
     BETA, 2026-11-20) starts with data-f="cat" labelled HOME
     (idx.nav.home / nav.home), the back links of the other pages (niche, scripts, voices, addons) say HOME (nav.back_home), the
     logo link's label too; no page calls the first tab "Styles" any more - the GTA 6 Farm's own Styles sub-tab (gta6.tab.styles) stays
  2. the old ways in still work: data-f="cat" (saved ⚙ Tabs choices + "Show all"), /#cat (the logo, the GTA 6 / Ideation tab bars,
     bookmarks), page('cat'), #pCat shown at load, the hash router, HOME can never be hidden (tabs.js KEEP)
  3. the 7 language files: HOME in all 7 (a feature name: KEEP_EN, the studio-page-dev skill's list), the old keys gone, the texts that
     named the tab ("Pick your style in Styles", "in your Styles") say HOME
  4. the effort box on HOME: ONE box for the HOME form (data-k="cat"), inside #pCat, in the request form above Send to Claude, under no
     hidden element (not in a sub-page or a folded part); Send posts it (EffortPick.add(fd,"cat")); effortpick.js writes the field
     "effort" once the member clicked a choice (Full, or Faster) and /api/upload saves exactly that as options.effort; left as it
     was (Full shown, never clicked) it sends no field - no choice saved, the brain decides (2026-12-01 review; a reap box always
     sends its choice)
  5. the docs + What's new: CLAUDE.md / the skills name the first tab HOME (the clean tab bar order in the ideation skill), no doc
     line calls it "Styles"; What's new: a plain-words feature entry on top, and it says what Faster gives up (the popup shows only
     the top entry, so the effort entry under it is never read by a member who pulls both)
  6. one name for the place: every text, doc and console message that sends the member to the first tab says HOME (My voices'
     link to /#cat, own audio on HOME, Download proxies at the top of HOME, the browser title) in all 7 language files;
     "Style catalog" stays only as the name of the catalog list (the style pickers' group label + hint)
  7. the setup panels at the top of HOME (2026-11-17, Papa Tahibou TALL: "THIS COULD Be on top of the home page under the reaper V3 ON TOP OF
     THE NEW TO THIS"): Download proxies, Gemini keys, Cloud render keys, Team mode and Smart finder sit right under the hero
     title (.orbiHero), above "Video taking hours?" (#slowCard) and "New to this? Just talk to Claude" (#askBox) - never under
     the style list again; their ids and openers unchanged, the hero's own p / h2 rules never reach them, every direction (the
     7 language files, autopilot.html, the skills, studio.aptrack / netproxy / linkdl / autopilot, app/server.py) says "at the
     top of HOME" and none says "under the styles" any more
  8. the Prompt guide (2026-11-27, the owner's 11-26 request): HOME's 'New to this?' card links /static/guide/index.html in a new
     tab (idx.ask.guide in the 7 language files); the page is there, self-contained (no outside script, font or link but '/'),
     every section's screenshot is in img/, no private data patterns in its text (an @handle, a youtube.com / web / e-mail
     address, a key's start); What's new: one entry for it under the title motions' and above the first Fix
  9. the tool's own words (2026-11-27, found by the guide's research): Add-ons never says a submission is private (it is a
     post on the members' GitHub under the member's GitHub name) in the 7 language files, addons.html or the addons skill;
     Download proxies = needed when YouTube blocks, two or more also faster, one alone only replaces the home connection
     (7 languages, the fallback, the pc-setup skill); app/places.py puts the proxies box at the top of HOME and the bug
     button in the top bar; no 'Generate with Voicebox' button; chat-first answers in the member's language; the Smart
     finder's old entry has no 'never shared'; What's new: the Fix entry on top of the Fix block
  10. My videos (2026-11-28): a video waiting for the member's approval of its footage - the page pipeline
     (YTA_APP_RUNS_PIPELINE=1) on a request with auto approve off, as the Script Reaper's Send to the editor makes for a long
     script - shows an Approve button and one plain line on its card (index.html render(j) at status review; the 7 language
     files); the button posts the existing POST /api/jobs/<id>/approve (Flask's test client): app/jobs.py s_review ends its wait
     and the video goes on; the review's line asks nothing the page cannot do (no Replace: the page has no clip picker); an
     auto-approved request (HOME's Send, the chat's, Autopilot's) never stops there"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, socket, subprocess, sys, tempfile
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
STATIC = os.path.join(ROOT, "app", "static")
LANGS = ("en", "de", "es", "pt-BR", "fr", "nl", "ar")
N, FAILED = [0], []
TMP = tempfile.mkdtemp(prefix="home_tab_selftest_")


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what); print(f"  FAIL {what}"); return False
    print(f"  ok  {what}")
    return True


def read(*p):
    try:
        with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = no_net        # nothing here may reach the network


def nav_of(src):
    m = re.search(r'<nav id="nav"[^>]*>(.*?)</nav>', src, re.S)
    return m.group(1) if m else ""


IDX, G6, IDE = read("app", "static", "index.html"), read("app", "static", "gta6.html"), read("app", "static", "ideation.html")
LANG = {}
for lg in LANGS:
    try:
        LANG[lg] = json.loads(read("app", "static", "i18n", f"{lg}.json") or "{}")
    except ValueError:
        LANG[lg] = {}
EN = LANG["en"]

try:
    # ================================================================== 1. the tab bar
    print("1. the tab bar: HOME first on every page that has it")
    bars = sorted(f for f in os.listdir(STATIC) if f.endswith(".html") and '<nav id="nav"' in read("app", "static", f))
    ok(bars == ["assistant.html", "gta6.html", "ideation.html", "index.html"],
       f"the studio's tab bar is on index.html, gta6.html, ideation.html and assistant.html ({bars})")
    nv = nav_of(IDX)
    ok(re.findall(r'data-f="(\w+)"', nv)[:1] == ["cat"]
       and nv.startswith('<button data-f="cat" id="tCat" class="on" onclick="page(\'cat\')"><span data-i18n="idx.nav.home">HOME</span></button>'),
       "index.html: the first tab is data-f=\"cat\" #tCat -> page('cat'), on at load, labelled HOME (idx.nav.home)")
    for name, src in (("gta6.html", G6), ("ideation.html", IDE), ("assistant.html", read("app", "static", "assistant.html"))):
        nv = nav_of(src)
        ok(re.findall(r'data-f="(\w+)"', nv)[:1] == ["cat"] and nv.startswith('<a data-f="cat" href="/#cat" data-i18n="nav.home">HOME</a>'),
           f"{name}: the first tab is data-f=\"cat\" -> /#cat, labelled HOME (nav.home)")
        ok('<a class="home" href="/#cat" aria-label="Auto B-Roll Studio - HOME" data-i18n-aria-label="ideation.home_aria">' in src,
           f"{name}: the logo link opens /#cat and its label names HOME")
    for name in bars:
        ok(not re.search(r">\s*Styles\s*<", nav_of(read("app", "static", name))), f"{name}: no tab in the bar is labelled Styles")
    back = {"niche.html": "<button class=\"ghost\" onclick=\"location.href='/'\" data-i18n=\"nav.back_home\">← HOME</button>",
            "scripts.html": "<button class=\"ghost\" onclick=\"location.href='/'\" data-i18n=\"nav.back_home\">← HOME</button>",
            "addons.html": "<button class=\"ghost\" onclick=\"location.href='/'\" data-i18n=\"nav.back_home\">← HOME</button>",
            "voices.html": '<a class="hbtn" href="/" data-i18n="nav.back_home">&larr; HOME</a>'}
    for name, want in back.items():
        src = read("app", "static", name)
        ok(want in src and "Style catalog</" not in src, f"{name}: its link back to the first tab says HOME (nav.back_home), no '← Style catalog' left")
    every = "".join(read("app", "static", f) for f in os.listdir(STATIC) if f.endswith((".html", ".js")))
    ok(not re.search(r"\b(idx\.nav\.styles|nav\.styles|nav\.back_catalog|niche\.header\.style_catalog)\b", every),
       "no page or script uses the old keys (idx.nav.styles, nav.styles, nav.back_catalog, niche.header.style_catalog)")
    ok('<span data-i18n="gta6.tab.styles">Styles</span>' in G6 and '<h3 data-i18n="gta6.tab.styles">Styles</h3>' in G6
       and EN.get("gta6.tab.styles") == "Styles",
       "gta6.html: the GTA 6 Farm's own Styles sub-tab is untouched (gta6.tab.styles - a different thing)")
    ok('data-i18n="idx.reap.pick_style_home_add">Pick your style on HOME, add your voice-over, done.</i>' in IDX
       and "Pick your style in Styles" not in IDX,
       "index.html: the Video Reaper's step 4 says 'Pick your style on HOME'")

    # ================================================================== 2. the old ways in
    print("2. data-f=\"cat\", /#cat and page('cat') still open it")
    ok('const PAGES={cat:"Cat",' in IDX and '<div id="pCat">' in IDX and '<div id="pCat" hidden' not in IDX,
       "index.html: PAGES cat -> #pCat / #tCat, and #pCat is the page shown at load (/ and /#cat land on HOME)")
    ok('if(PAGES[h])page(h);});' in IDX and 'else if(PAGES[h]&&h!=="cat")page(h);}' in IDX,
       "index.html: the hash router opens /#cat from another tab (hashchange) and leaves HOME as it is at load")
    ok('if(location.hash!=="#"+p&&(p!=="cat"||location.hash))try{history.replaceState(null,"","#"+p);}catch(e){}}' in IDX,
       "index.html: page('cat') keeps #cat in the address (a reload / Back stays on HOME)")
    ok(IDX.count("page('cat')") >= 2 and IDX.count('page("cat")') >= 3, "index.html: the buttons and links that open HOME still call page('cat')")
    tabs = read("app", "static", "tabs.js")
    ok('KEEP = ["cat", "vids"]' in tabs and 'th("tabs.show_all")' in tabs and 'data-f]' in tabs,
       "tabs.js: ⚙ Tabs keys on data-f (saved choices still match), HOME (cat) and My videos can never be hidden, Show all stays")

    # ================================================================== 3. the 7 language files
    print("3. HOME in the 7 language files (a feature name: it stays as Papa Tahibou TALL wrote it)")
    from app import i18n as I                                       # noqa: E402
    ok("HOME" in I.KEEP_EN, "app/i18n.py: KEEP_EN has \"HOME\" (tools/i18n_selftest.py then keeps it in every translation)")
    ok("HOME - the first tab" in read(".claude", "skills", "studio-page-dev", "SKILL.md"),
       "the studio-page-dev skill lists HOME with the feature names that stay English")
    for lg in LANGS:
        d = LANG[lg]
        ok(d.get("idx.nav.home") == "HOME" and d.get("nav.home") == "HOME", f"{lg}.json: idx.nav.home = nav.home = \"HOME\"")
        ok(not any(k in d for k in ("idx.nav.styles", "nav.styles", "nav.back_catalog", "niche.header.style_catalog", "idx.reap.pick_style_styles_add")),
           f"{lg}.json: the old keys are gone")
        arrow = "→" if lg == "ar" else "←"
        ok(d.get("nav.back_home") == f"{arrow} HOME" and str(d.get("ideation.home_aria", "")).endswith("HOME"),
           f"{lg}.json: the back link says {arrow} HOME, the logo link's label ends in HOME")
        ok(all("HOME" in str(d.get(k, "")) and "Styles" not in str(d.get(k, "")) for k in ("idx.reap.pick_style_home_add", "idx.anim.saved")),
           f"{lg}.json: 'pick your style on HOME' and 'saved - it is on HOME' (no Styles tab named)")
    named = [k for k, v in EN.items() if not k.startswith("gta6.") and re.search(r"\b(in|your|the) Styles\b|\bStyles tab\b", v)]
    ok(not named, f"en.json: no text sends the member to a 'Styles' tab any more (the GTA 6 Farm's own sub-tab aside) {named[:4]}")
    caps = [k for k, v in EN.items() if re.search(r"(?<![\w-])HOME(?![\w-])", v) and not all("HOME" in str(LANG[lg].get(k, "HOME")) for lg in LANGS)]
    ok(not caps, f"every text with HOME keeps it in all 7 languages (the proxy row's 'your HOME login' is plain words now) {caps[:4]}")

    # ================================================================== 4. the effort box on HOME
    print("4. the effort choice on HOME: one box, in the form where a video starts, the same field")
    boxes = re.findall(r'<div class="effbox"[^>]*data-k="cat"[^>]*></div>', IDX)
    ok(len(boxes) == 1 and boxes[0] == '<div class="effbox" data-k="cat" data-kind="video" data-focus="effort"></div>',   # (data-focus:
    #                                                                     the place 'effort' - focus.js rings this box)
       "index.html: ONE effort box for the HOME form (data-k=\"cat\", a video box) - never two that can disagree")
    i_cat, i_reap = IDX.find('<div id="pCat">'), IDX.find('<div id="pReap"')
    i_box, i_go, i_req = IDX.find(boxes[0]) if boxes else -1, IDX.find('<button class="go" id="go"'), IDX.find('id="reqTop"')
    ok(0 < i_cat < i_req < i_box < i_go < i_reap, "...inside #pCat (HOME), in the request form, above the Send to Claude button")

    class Anc(HTMLParser):                                          # the open elements around the box: none may be hidden
        VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

        def __init__(self):
            super().__init__(); self.stack, self.found = [], None

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if self.found is None and a.get("class") == "effbox" and a.get("data-k") == "cat":
                self.found = list(self.stack)
            if tag not in self.VOID:
                self.stack.append((tag, a))

        def handle_endtag(self, tag):
            for j in range(len(self.stack) - 1, -1, -1):
                if self.stack[j][0] == tag:
                    del self.stack[j:]; break

    pa = Anc()
    if 0 < i_cat < i_reap:
        pa.feed(IDX[i_cat:i_reap])
    anc = pa.found or []
    ok(bool(anc) and anc[0][1].get("id") == "pCat" and not any("hidden" in a for _, a in anc)
       and not any(a.get("id") in ("vbUp", "vbGen", "nicheBox") for _, a in anc) and not any(t_ == "details" for t_, _ in anc),
       "...under no hidden element, no voice sub-tab, nothing folded: the member sees it on HOME without opening anything"
       + (f" (around it: {[(t_, a.get('id') or a.get('class')) for t_, a in anc]})" if anc else ""))
    send = IDX[IDX.find('$("#go").onclick=async()=>{'):]
    send = send[:send.find('fetch("/api/upload"') + 1]
    ok('if(window.EffortPick)EffortPick.add(fd,"cat");' in send and '<script src="/static/effortpick.js"></script>' in IDX,
       "...HOME's Send to Claude posts the box's choice with the request (/api/upload); effortpick.js is loaded")
    js = read("app", "static", "effortpick.js")
    ok('fd.append("effort", (b && b.v === "fast") ? "fast" : "full")' in js and 'v: prev ? prev.v : "full"' in js
       and 'if (b && b.kind === "video" && !b.set) return;' in js,
       "effortpick.js: the field is \"effort\" (full | fast), Full shown at every load - a video box sends it only once clicked "
       "(2026-12-01 review: an untouched box = no choice, the brain decides)")
    node = shutil.which("node")
    if ok(bool(node), "node is installed (the box runs in node)") and js:
        harness = os.path.join(TMP, "eff.js")
        with open(harness, "w", encoding="utf-8") as f:
            f.write("""
const fs = require("fs");
const mk = (k, kind) => { const btn = v => ({dataset: {v}, classList: {toggle() {}}, setAttribute() {}}), bs = [btn("full"), btn("fast")];
  return {dataset: {k, kind}, innerHTML: "", bs, querySelectorAll: s => (s === ".effo button" ? bs : [])}; };
const box = mk("cat", "video"), rbox = mk("reaper", "reap");
global.t = k => k; global.th = k => k; global.window = global;
global.document = {readyState: "complete", head: {appendChild() {}}, getElementById: () => null, createElement: () => ({}),
                   querySelectorAll: s => (s === ".effbox[data-k]" ? [box, rbox] : []), addEventListener() {}};
eval(fs.readFileSync(process.argv[2], "utf8"));
const sent = k => { const got = []; EffortPick.add({append: (f, v) => got.push([f, v])}, k); return got; };
const a = sent("cat"), r0 = sent("reaper");
box.bs[0].onclick(); const c = sent("cat");                 // the member clicks Full (already shown): now their own choice
EffortPick.pick("cat", "fast"); const b = sent("cat");
console.log(JSON.stringify({mounted: box.dataset.mounted === "1", a, b, c, r0, html: /role="radiogroup"/.test(box.innerHTML)}));
""")
        r = subprocess.run([node, harness, os.path.join(STATIC, "effortpick.js")], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        try:
            R = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            R = {}
        ok(R.get("mounted") and R.get("html") and R.get("a") == [] and R.get("c") == [["effort", "full"]]
           and R.get("b") == [["effort", "fast"]] and R.get("r0") == [["effort", "full"]],
           "effortpick.js in node: the HOME box mounts; Send adds NO effort field while the box is untouched (Full shown, no choice: "
           "the brain decides), effort=full once Full is clicked, effort=fast once Faster is picked; the Video Reaper's box sends "
           "its Full at load (a reap has no brain)"
           + (f" ({r.stdout.strip()[-200:] or r.stderr.strip()[-300:]})" if not R.get("mounted") or R.get("a") != [] else ""))
        FIELD = (R.get("b") or [["?", "?"]])[0]
    else:
        FIELD = ["effort", "fast"]
    srv, rqo = read("app", "server.py"), read("app", "reqopts.py")
    ok(re.search(r'def effort\(get\):.*?v = get\("effort"\)', rqo, re.S) is not None
       and re.search(r'def catalog\(get\):.*?eff = effort\(get\)\s*\n\s*if eff:[^\n]*\n\s*opts\["effort"\] = eff', rqo, re.S) is not None
       and re.search(r'def upload\(\):.*?RQ\.catalog\(request\.form\.get\)', srv, re.S) is not None
       and re.search(r'def _effort\(\):.*?return effort\(request\.form\.get\)', srv, re.S) is not None,
       "app/server.py: /api/upload reads that same field (app/reqopts.py effort, shared with app.status new) into options.effort - "
       "the one store studio/effort.py reads")
    from app import server, jobs                                    # noqa: E402
    jobs.PROJ = os.path.join(TMP, "projects")
    c = server.app.test_client()
    H = {"Origin": "http://localhost"}
    for fld in (FIELD, ["effort", "full"], None):
        d = {"style": "documentary", "title": f"home {fld}", "script": "A short test script about the deep sea. " * 6, "voice": "en-US-GuyNeural"}
        if fld:
            d[fld[0]] = fld[1]
        res = c.post("/api/upload", data=d, headers=H, content_type="multipart/form-data")
        jj = res.get_json() or {}
        jf = os.path.join(jobs.PROJ, jj.get("slug") or "-", "job.json")
        got = json.load(open(jf, encoding="utf-8"))["options"].get("effort", "-") if os.path.isfile(jf) else "?"
        want = fld[1] if fld else "-"
        ok(res.status_code == 200 and got == want, f"POST /api/upload as HOME's Send does ({fld or 'no field: the box never clicked, or a page from before'}) -> "
                                                   f"options.effort {want!r} (got {got!r}, {res.status_code})")
    page = c.get("/").get_data(as_text=True)
    ok('<span data-i18n="idx.nav.home">HOME</span>' in page and boxes and boxes[0] in page,
       "the studio serves the page with HOME first and its effort box")
    ok(all('data-i18n="nav.home">HOME</a>' in c.get(u).get_data(as_text=True) for u in ("/gta6", "/ideation")),
       "the studio serves /gta6 and /ideation with HOME first in their tab bar")

    # ================================================================== 5. the docs + What's new
    print("5. the docs and What's new")
    core = read("CLAUDE.md")
    ok("its first tab **HOME**, `/#cat`" in core, "CLAUDE.md: the line on the web page names its first tab HOME (/#cat)")
    ide = read(".claude", "skills", "ideation", "SKILL.md")
    ok("(HOME and My videos always stay;" in ide and re.search(r'easy to use"\): HOME \(the first tab[^)]*`/#cat`\), GTA 6 Farm, Reaper Intelligence \([^)]*\), Animation Builder, '
                                                                 r'Ideation, Video Reaper', ide) is not None,
       "ideation skill: the clean tab bar order starts HOME (its links stay /#cat), HOME and My videos always stay")
    ok("(HOME = the catalog with previews" in read(".claude", "skills", "pc-setup", "SKILL.md"), "pc-setup skill: what a new member sees - HOME")
    ok("it is on HOME (the first tab) with YOUR STYLE" in read(".claude", "skills", "animation-builder", "SKILL.md"),
       "animation-builder skill: a saved style is on HOME")
    ok("on the Style catalog form on HOME, the first tab" in read(".claude", "skills", "make-video", "SKILL.md"),
       "make-video skill: the effort choice is on HOME's form")
    docs = {"CLAUDE.md": core}
    sk = os.path.join(ROOT, ".claude", "skills")
    for dn in sorted(os.listdir(sk)):
        docs[f"skill {dn}"] = read(".claude", "skills", dn, "SKILL.md")
    bad = [n for n, s in docs.items() if re.search(r"\(Styles and My videos|\(Styles = the catalog|in their Styles\b|use\"\): Styles, GTA 6 Farm|"
                                                     r"easy to use\"\): Styles\b", s)]
    ok(not bad, f"no doc calls the first tab 'Styles' any more (the GTA 6 Farm's Styles sub-tab aside) {bad}")
    ab = read("studio", "animbuilder.py")
    ok("it is in the Styles" not in ab and "it is on HOME" in ab, "studio.animbuilder save / restore say the style is on HOME")
    try:
        wn = json.loads(read("library", "whatsnew.json") or "[]")
    except ValueError:
        wn = []
    # a major release goes on top (CLAUDE.md "After every update"): Cloud render's unlock (2026-11-14, Papa Tahibou TALL: "on top") sits above
    # HOME, which stays the first entry below it - right under the top major feature, above every older entry
    ids = [e.get("id") for e in wn]
    top = next((e for e in wn if e.get("id") == "2026-11-13-home-tab"), {})
    tx = json.dumps(top, ensure_ascii=False)
    ok("cloud-render-unlocked" in ids and ids.index("2026-11-13-home-tab") == ids.index("cloud-render-unlocked") + 1   # (V5: a newer major
       and all(not str(e.get("title", "")).startswith(("Fix:", "Fixes:")) for e in wn[:ids.index("cloud-render-unlocked")])   # release on top)
       and not str(top.get("title", "")).startswith(("Fix:", "Fixes:"))
       and "HOME" in top.get("title", "") and "Full effort (recommended)" in tx and "Faster" in tx and top.get("try")
       and len(top.get("items", [])) >= 2 and not any(x in tx for x in (".py", "studio.", "/api/", "options.", "#cat", "data-f", "page(")),
       f"What's new: the HOME entry right under the Cloud render unlock on top (a feature), plain words, the effort choice on HOME, its "
       f"try line {ids[:2]}")
    ok(len({e.get("id") for e in wn}) == len(wn), "What's new: no duplicate id")
    # SHOW = 1: a member who pulls effort modes + HOME at once sees only the newest entry (and closing it marks the others seen), so
    # the HOME entry itself says what Faster gives up - on a video and on the Video Reaper - and that Claude asks once on older requests
    ok("slightly different moment" in tx and "less of your Claude plan" in tx and "2 of the videos" in tx and "close instead of exact" in tx
       and "asks you once" in tx,
       "What's new: the HOME entry says what Faster gives up (a shot at a slightly different moment; the Video Reaper studies 2 of the "
       "videos, an animation close instead of exact) and that Claude asks once on an older request")

    # ================================================================== 6. one name for the place: HOME
    print("6. every text that sends the member to the first tab calls it HOME (\"Style catalog\" is only the catalog list's name)")
    OLD_PLACE = re.compile(r"Style [Cc]atalog|Stilkatalog|catálogo de estilos|catalogue de styles|stijlcatalogus|كتالوج الأنماط")
    PLACE_KEYS = ("idx.page.title", "voices.use_catalog", "scripts.sent.next", "scripts.lead", "myvoices.dlg.lead",
                  "autopilot.setup.proxy_box", "autopilot.add.proxy_broken")
    for lg in LANGS:
        d = LANG[lg]
        ok(d.get("idx.page.title") == "Auto B-Roll Studio · HOME" and d.get("voices.use_catalog") == "HOME",
           f"{lg}.json: the browser title says HOME, My voices' link to /#cat says HOME (like its ← HOME back link)")
        bad = [k for k in PLACE_KEYS if OLD_PLACE.search(str(d.get(k, "")))]
        ok(not bad, f"{lg}.json: no text sends the member to a 'Style catalog' place any more {bad}")
        ok(all("HOME" in str(d.get(k, "")) for k in ("scripts.lead", "myvoices.dlg.lead", "autopilot.setup.proxy_box", "autopilot.add.proxy_broken"))
           and "My videos" in str(d.get("scripts.sent.next", "")),
           f"{lg}.json: own audio 'on HOME', the voice pickers list HOME, Download proxies 'at the top of HOME'; "
           f"a sent script shows under My videos")
    KEEP_NAME = {"autopilot.setup.style_catalog", "scripts.style.catalog", "autopilot.setup.style_why", "autopilot.setup.style_why_short"}
    left = sorted(k for k, v in EN.items() if "style catalog" in v.lower() and k not in KEEP_NAME)
    ok(not left, f"en.json: 'Style catalog' is left only as the catalog list's name (the style pickers' group label + hint) {left[:5]}")
    ok('<title data-i18n="idx.page.title">Auto B-Roll Studio · HOME</title>' in IDX, "index.html: the browser tab's title says HOME")
    SCR, APH = read("app", "static", "scripts.html"), read("app", "static", "autopilot.html")
    ok("Your own audio upload still works on HOME.</p>" in SCR and "Style catalog</p>" not in SCR,
       "scripts.html: 'Your own audio upload still works on HOME'")
    ok("(at the top of the studio's HOME:" in APH and "Style Catalog, under" not in APH and "under the styles" not in APH,
       "autopilot.html: the proxy box points to Download proxies at the top of HOME")
    pc, px = read(".claude", "skills", "pc-setup", "SKILL.md"), read(".claude", "skills", "proxies-youtube", "SKILL.md")
    ok("**Download proxies** (at the top of HOME, right under the Reaper" in pc and "under Download proxies (at the top of HOME, right under the Reaper)" in px
       and "studio page -> the top of HOME -> Download proxies" in read(".claude", "skills", "make-video", "SKILL.md"),
       "pc-setup + proxies-youtube + make-video skills: Download proxies is 'at the top of HOME' (what Claude tells the member)")
    ok("upload their own audio on HOME" in read(".claude", "skills", "script-reaper", "SKILL.md"),
       "script-reaper skill: members upload their own audio on HOME")
    dirs = [n for n, s in docs.items() if re.search(r"Style Catalog, (right )?under the styles|the Style catalog or in Shorts Studio", s)]
    ok(not dirs, f"no doc sends the member to 'the Style Catalog' as a place {dirs}")
    msgs = []
    for sub in ("app", "studio"):
        for fn in sorted(os.listdir(os.path.join(ROOT, sub))):
            if fn.endswith(".py") and re.search(r"Style Catalog,? under the styles", read(sub, fn)):
                msgs.append(f"{sub}/{fn}")
    ok(not msgs, f"no console / server message says 'Download proxies ... (Style Catalog, under the styles)' {msgs}")
    from studio import aptrack, netproxy                             # noqa: E402
    from studio import autopilot as _AP                               # noqa: E402
    ok(all("(at the top of HOME)" in s for s in (aptrack.NEED_PROXY_2ND, aptrack.PROXY_DOWN_2ND, netproxy.FIX, netproxy.GUIDE))
       and "the top of HOME -> Download proxies" in _AP.NEED_PROXY,
       "studio.aptrack / studio.netproxy / studio.autopilot: their Download proxies directions say 'at the top of HOME'")
    old_dir = []
    for sub_ in ("app", "studio"):
        for fn in sorted(os.listdir(os.path.join(ROOT, sub_))):
            if fn.endswith((".py", ".html", ".js")) and re.search(r"under the styles|bottom -> Download proxies|footer: Download proxies|"
                                                                  r"Download proxies at the bottom", read(sub_, fn)):   # (the last: aptrack, 2026-11-17 verify)
                old_dir.append(f"{sub_}/{fn}")
    for fn in sorted(os.listdir(STATIC)):
        if fn.endswith((".html", ".js")) and re.search(r"under the styles", read("app", "static", fn)):
            old_dir.append(f"app/static/{fn}")
    for lg in LANGS:
        if any(re.search(r"under the styles|unter den Stilen|debajo de los estilos|abaixo dos estilos|sous les styles|onder de stijlen|أسفل الأنماط", v)
               for v in LANG[lg].values()):
            old_dir.append(f"{lg}.json")
    for n_, s_ in docs.items():
        if re.search(r"under the styles|bottom -> Download proxies|Download proxies at the bottom", s_):
            old_dir.append(n_)
    ok(not old_dir, f"no page, language file, doc or console / server message says Download proxies is 'under the styles' (or at the "
                    f"bottom) any more {old_dir}")

    # ================================================================== 7. the setup panels at the top of HOME
    print("7. the setup panels (Download proxies, Gemini keys, Cloud render keys, Team mode, Smart finder) at the top of HOME")
    pc_ = IDX.split('<div id="pCat">', 1)[-1].split('<div id="pReap"', 1)[0]
    at = {k: pc_.find(v) for k, v in (("orbi", '<div class="orbiHero">'), ("title", 'data-i18n-html="idx.hero.title_html"'),
                                      ("top", '<div class="setupTop" id="setupTop">'), ("pxy", '<footer class="pxy">'),
                                      ("gem", '<footer class="gem" id="gemini">'), ("ck", '<footer class="gem" id="cloudkeys" hidden>'),
                                      ("team", '<footer class="gem" id="team">'), ("sf", '<footer class="gem sfcard" id="smartf">'),
                                      ("slow", '<div class="slowc" id="slowCard"'), ("ask", '<details class="askc" id="askBox"'),
                                      ("styles", '<div class="styles" id="styles"></div>'), ("req", '<div class="sect" id="reqTop">'))}
    ok(all(v >= 0 for v in at.values()) and at["orbi"] < at["title"] < at["top"] < at["pxy"] < at["gem"] < at["ck"] < at["team"] < at["sf"]
       < at["slow"] < at["ask"] < at["styles"] < at["req"],
       f"index.html: the hero title, then the 5 panels in their order (proxies, Gemini, cloud keys, team, Smart finder), then 'Video "
       f"taking hours?' and 'New to this?', and only then the style list and the request form ({at})")
    ok(pc_.count('<footer class="pxy">') == 1 and all(pc_.count(f'id="{i}"') == 1 for i in ("gemini", "cloudkeys", "team", "smartf", "setupTop")),
       "index.html: each panel once (moved, not copied)")
    top_ = pc_[at["top"]:at["slow"]]
    ok('<section class="hero heroTop">' in pc_[:at["top"]] and "</section>" in pc_[at["title"]:at["top"]] and top_.count("</section>") == 0
       and '<section class="hero heroRest">' in top_,
       "index.html: the hero is cut in two around the panels (.heroTop ends before them, .heroRest starts after them) - the hero's own "
       "'.hero p' (18 px, 720 px wide) never reaches the panels' text")
    ok(".hero.heroTop{padding-bottom:0}.hero.heroRest{padding-top:0}.setupTop{text-align:start}" in IDX,
       "index.html: no gap opens where the hero is cut, the panels' text starts at the line start (Arabic: the right)")
    ok('function openProxies(){const d=document.querySelector("footer.pxy details")' in IDX and 'function openGemini(){const d=$("#gemD")' in IDX
       and 'onclick="openProxies()"' in pc_[at["slow"]:at["ask"]],
       "index.html: the openers find the panels where they are now ('Video taking hours?' opens Download proxies, right above it)")

    print("8. the Prompt guide (HOME's link, the page, its screenshots, What's new)")
    a_ = '<p class="askg"><a href="/static/guide/index.html" target="_blank" rel="noopener" data-i18n="idx.ask.guide">Prompt guide</a></p>'
    ask_ = IDX[IDX.find('<details class="askc" id="askBox"'):]
    ask_ = ask_[:ask_.find("</details>")]
    ok(IDX.count(a_) == 1 and a_ in ask_ and ask_.find('data-i18n="idx.ask.tip"') < ask_.find(a_),
       "index.html: the 'Prompt guide' link once, in 'New to this? Just talk to Claude' under its tip, opening the guide in a new tab")
    ok(all((LANG.get(lg) or {}).get("idx.ask.guide", "").strip() for lg in LANGS) and EN.get("idx.ask.guide") == "Prompt guide",
       f"the link's text in the 7 language files ({[(LANG.get(lg) or {}).get('idx.ask.guide') for lg in LANGS]})")
    gp_ = read("app", "static", "guide", "index.html") or ""
    imgs_ = re.findall(r'<img src="img/([a-z0-9-]+)\.jpg"', gp_)
    ok(gp_.startswith("<!doctype html>") and "<title>Prompt guide" in gp_ and gp_.count('<h2 id="') >= 8
       and gp_.count('class="copy"') >= 60 and 'onclick="window.print()"' in gp_,
       f"app/static/guide/index.html: the guide ({gp_.count('<h2 id=')} parts, {gp_.count('class=' + chr(34) + 'copy' + chr(34))} "
       f"prompts with a Copy button, Print / Save as PDF)")
    ok(len(imgs_) >= 6 and all(os.path.isfile(os.path.join(ROOT, "app", "static", "guide", "img", f"{i}.jpg")) for i in imgs_),
       f"its screenshots are in app/static/guide/img ({imgs_})")
    ext_ = re.findall(r'(?:src|href)="((?:https?:)?//[^"]+)"', gp_)
    ok(not ext_ and "@import" not in gp_ and "fonts.googleapis" not in gp_,
       f"the page is self-contained: no outside script, font, picture or link ({ext_[:3]})")
    txt_ = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", gp_, flags=re.S | re.I)      # (its CSS has @media / @page)
    bad_ = [p for p in (r"youtube\.com/", r"(?<![\w.])@[A-Za-z0-9_.-]{3,}", r"[\w.+-]+@[\w-]+\.[\w.]+", r"\bAIza[0-9A-Za-z_-]{6,}",
                        r"\bAQ\.[A-Za-z0-9_-]{6,}", r"ghp_[A-Za-z0-9]{10,}", r"https?://(?!localhost)") if re.search(p, txt_, re.I)]
    ok(not bad_, f"no private data patterns in the page's text: no @handle, YouTube / web / e-mail address or key start ({bad_})")
    wn8 = json.loads(read("library", "whatsnew.json") or "[]")
    ids8 = [e_.get("id") for e_ in wn8]
    fx8 = next((i_ for i_, e_ in enumerate(wn8) if str(e_.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn8))
    e8 = next((e_ for e_ in wn8 if e_.get("id") == "2026-11-27-prompt-guide"), {})
    ok(e8 and ids8.count(e8["id"]) == 1 and "2026-11-27-title-motions" in ids8
       and ids8.index("2026-11-27-title-motions") < ids8.index(e8["id"]) < fx8 and e8.get("try") and len(e8.get("items") or []) >= 2
       and "Prompt guide" in json.dumps(e8, ensure_ascii=False),
       "What's new: one entry for the Prompt guide, under the title motions' and above the first Fix, with its items and a try line")
    print("9. the tool's own words")
    L9 = {lg_: json.loads(read("app", "static", "i18n", lg_ + ".json") or "{}") for lg_ in LANGS}
    PRIV9 = ("privately", "privat", "privé", "en privado", "em particular", "بشكل خاص")
    k9 = ("addons.step.3", "addons.submit", "addons.ph.note")
    bad9 = [f"{lg_}:{k_}" for lg_ in LANGS for k_ in k9 if not L9[lg_].get(k_) or any(p_ in L9[lg_][k_].lower() for p_ in PRIV9)]
    ok(not bad9 and "members can see it" in L9["en"]["addons.step.3"] and "can read it" in L9["en"]["addons.ph.note"],
       f"Add-ons: no language says a submission goes privately to Papa Tahibou TALL - it is posted where members can see it, the note too ({bad9})")
    ah9 = read("app", "static", "addons.html")
    ok(all(f'data-i18n="{k_}">{L9["en"][k_]}<' in ah9 for k_ in ("addons.step.3", "addons.submit"))
       and f'placeholder="{L9["en"]["addons.ph.note"]}"' in ah9 and "privately" not in ah9,
       "addons.html: its fallbacks are the new English words")
    sk9 = read(".claude", "skills", "addons", "SKILL.md")
    ok("**Submit to Papa Tahibou TALL**" not in sk9 and "every member can read it" in sk9 and "under your GitHub name, where members can see it" in sk9,
       "the addons skill: what submit really does, and the share question says it before the yes")
    OLD9 = ("Only if", "Nur wenn", "Solo si", "Seulement si", "Alleen als", "Só se", "فقط إذا")
    px9 = {lg_: L9[lg_].get("idx.pxy.only_if_youtube_blocks", "") for lg_ in LANGS}
    ok(all(v_ and not v_.startswith(OLD9) and "Remove all" in v_ for v_ in px9.values())
       and px9["en"].startswith("Needed when YouTube blocks") and "Two or more also make footage faster" in px9["en"]
       and "one alone only replaces your own internet" in px9["en"] and px9["en"].endswith("press Remove all when you no longer want them.")
       and "useful any time" not in px9["en"] and "once your own internet works again" not in px9["en"]
       and f'data-i18n="idx.pxy.only_if_youtube_blocks">{px9["en"]}<' in read("app", "static", "index.html")
       and "two or more also speed footage up" in read(".claude", "skills", "pc-setup", "SKILL.md"),
       f"Download proxies: needed when YouTube blocks; two or more also faster, one alone only replaces the home connection - one "
       f"message in the 7 languages, the fallback and the pc-setup skill ({[lg_ for lg_, v_ in px9.items() if v_.startswith(OLD9)]})")
    pl9 = read("app", "places.py")
    ok("page foot" not in pl9 and "bottom corner" not in pl9 and "Download proxies box (at the top of HOME)" in pl9
       and "bug report button (in the top bar)" in pl9, "app/places.py: the proxies box at the top of HOME, the bug button in the top bar")
    ok("Generate with Voicebox" not in read(".claude", "skills", "make-video", "SKILL.md")
       and "- Reply in the member's language (buttons too)" in read(".claude", "skills", "chat-first", "SKILL.md"),
       "the skills: no 'Generate with Voicebox' button; chat-first answers in the member's language")
    wn9 = json.loads(read("library", "whatsnew.json") or "[]")
    sf9 = next((e_ for e_ in wn9 if e_.get("id") == "2026-11-17-smart-finder"), {})
    isfx9 = lambda e_: str(e_.get("title", "")).startswith(("Fix:", "Fixes:"))   # noqa: E731
    f09 = next((i_ for i_, e_ in enumerate(wn9) if isfx9(e_)), None)
    k9 = next((i_ for i_, e_ in enumerate(wn9) if e_.get("id") == "2026-11-27-fix-tool-words"), None)
    fx9 = wn9[k9] if k9 is not None else {}       # (2026-12-01: newer fixes go on top of the Fix block - this one stays inside it)
    ok(sf9 and "never shared" not in json.dumps(sf9) and f09 is not None and k9 is not None and all(isfx9(e_) for e_ in wn9[f09:k9 + 1])
       and fx9.get("try") and len(fx9.get("items") or []) == 3 and [e_.get("id") for e_ in wn9].count("2026-11-27-fix-tool-words") == 1
       and "help any time" not in json.dumps(fx9),
       "What's new: the Smart finder's old entry has no 'never shared'; the words' Fix entry is in the Fix block (only Fix entries "
       "above it there), with a try line")
    print("10. My videos: a video waiting for the member's OK on its footage has its Approve button (the page pipeline)")
    import threading, time                                          # noqa: E402
    rnd10 = IDX.split("function render(j){", 1)[-1].split("\nlet paint=", 1)[0] if "function render(j){" in IDX else ""
    blk10 = next((l_ for l_ in rnd10.splitlines() if 'if(j.status==="review")' in l_), "")
    ok(rnd10.count('if(j.status==="review")') == 1 and 'onclick="vidApprove(${js(j.id)},this)"' in blk10
       and 'th("idx.vids.review_approve")' in blk10 and 'th("idx.vids.review_hint")' in blk10,
       "index.html: the My videos card of a video at status review shows the Approve button (its id through js()) and one line "
       "saying what it does - before, the page had no way on from the footage review")
    fn10 = re.search(r"async function vidApprove\(id,b\)\{(.*?)refresh\(\);\}", IDX, re.S)
    fb10 = fn10.group(1) if fn10 else ""
    ok(IDX.count("async function vidApprove(") == 1
       and 'fetch(`/api/jobs/${encodeURIComponent(id)}/approve`,{method:"POST"})' in fb10
       and "b.disabled=true" in fb10 and "say(r.error)" in fb10 and "/replace" not in fb10,
       "...the button posts the existing POST /api/jobs/<id>/approve once (disabled while it goes) and says a refusal (the "
       "48-hour update rule, no answer); never Replace, whose clip ids the page cannot pick")
    K10 = ("idx.vids.review_approve", "idx.vids.review_hint")
    bad10 = [f"{lg}:{k_}" for lg in LANGS for k_ in K10 if not str(LANG[lg].get(k_) or "").strip()
             or re.search(r"/api/|\.py\b|POST|approve route|auto.approve|s_review|YTA_", str(LANG[lg].get(k_) or ""))
             or (lg != "en" and LANG[lg].get(k_) == EN.get(k_))]
    ok(not bad10 and EN.get("idx.vids.review_approve") == "Approve the footage",
       f"the button and its line in the 7 language files, translated, in plain words - no route, file or switch name {bad10}")
    jid10 = "rv10a7c3"
    j10 = {"id": jid10, "slug": "zz-review-approve-rv10", "title": "Review approve", "created": time.time(), "status": "running",
           "stage": "review", "options": {"auto_approve": False},
           "stages": {k_: {"label": l_, "status": "done" if k_ in ("upload", "transcribe", "plan", "fetch") else "pending",
                           "pct": 0, "detail": ""} for k_, l_ in jobs.STAGES}}
    os.makedirs(jobs.pdir(j10), exist_ok=True)                      # (its folder first: GET /api/jobs drops a request without one)
    jobs.JOBS[jid10], jobs.RT[jid10] = j10, {"review": threading.Event()}
    back10 = []
    t10 = threading.Thread(target=lambda: back10.append(jobs.s_review(j10) or "returned"), daemon=True)
    t10.start()
    try:
        t0_10 = time.time()
        while not (j10.get("status") == "review" and j10["stages"]["review"].get("detail")) and time.time() - t0_10 < 10:
            time.sleep(0.05)
        v10 = c.get(f"/api/jobs/{jid10}").get_json() or {}
        d10 = ((v10.get("stages") or {}).get("review") or {}).get("detail")
        ok(v10.get("status") == "review" and d10 == "Waiting for you: approve the footage" and t10.is_alive(),
           "a request with auto approve off (the Script Reaper's Send to the editor) waits at the footage review: GET "
           f"/api/jobs/<id> gives its card status review and a line that asks only what the page can do ({v10.get('status')}, {d10!r})")
        r10 = c.post(f"/api/jobs/{jid10}/approve", headers=H)
        t10.join(10)
        ok(r10.status_code == 200 and (r10.get_json() or {}).get("ok") is True and back10 == ["returned"]
           and j10.get("status") == "running" and jobs.RT[jid10].get("action") == {"type": "approve"},
           "the button's POST /api/jobs/<id>/approve (the page's own) ends the wait: the review step returns, the video goes on "
           f"to its build and render ({r10.status_code}, {back10}, {j10.get('status')})")
    finally:
        jobs.RT[jid10]["review"].set()                              # (a failed check never leaves the review step waiting)
        t10.join(5)
    ok(jobs.s_review({"id": "rv10auto", "options": {"auto_approve": True}}) is None,
       "an auto-approved request (HOME's Send, the chat's, Autopilot's) never stops at the footage review")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    print(f"FAILED: {len(FAILED)} of {N[0]} checks")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
