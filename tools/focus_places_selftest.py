"""focus_places_selftest.py - python tools/focus_places_selftest.py   (chat-first plan, lane A: the page shows the exact spot)
No studio, no network, no browser; it writes only into a temp folder and never calls app.open's main() (that would start a studio).
It checks that app/places.py, app/static/focus.js and the pages agree:
  1. every page that loads i18n.js loads /static/focus.js right after it
  2. focus.js's own split() / NAME under node on a table of hashes (no node on this PC: said, those checks skipped)
  3. every place: pane_url() ends the hash with "&focus=<name>" and round-trips through split(); its focus name is a [data-focus] /
     [data-focus-alt] in the page file that holds it; its route is one the page's router knows; its page is served;
     every tab of HOME's top bar has a place (3d: the chat opens any of them); link-channel / smart-finder never ring a yes
  4. resolve() / verify() errors are plain and exact
  5. the --places and --at outputs (the functions)
  6. every "--at <name>" in CLAUDE.md, AGENTS.md and the skills names a place"""
import contextlib, glob, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "app", "static")
FAILS = []


def ck(ok, what):
    print(("ok    " if ok else "FAIL  ") + what)
    if not ok:
        FAILS.append(what)


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8", errors="replace") as f:
        return f.read()


def load(name, *rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


PL = load("yta_places_selftest", "app", "places.py")
SAMPLE = {"style": "caprae", "video": "my_video_01", "post": "my_video_01", "reap": "abc123"}


def spec_of(key):
    return key if "<" not in key else key.partition(":")[0] + ":" + SAMPLE[key.partition(":")[0]]


def raises(fn):
    try:
        fn()
    except PL.PlaceError as e:
        return str(e)
    return None


# ---- 1. every page: focus.js right after i18n.js ------------------------------------------------------------------------------
I18N = r'<script[^>]*src="/static/i18n\.js[^"]*"[^>]*></script>'
FOCUS = r'<script[^>]*src="/static/focus\.js[^"]*"[^>]*></script>'
for f in sorted(glob.glob(os.path.join(STATIC, "*.html"))):
    t = open(f, encoding="utf-8", errors="replace").read()
    nm = os.path.basename(f)
    if not re.search(I18N, t):
        print("skip  %s has no i18n.js" % nm)
        continue
    ck(bool(re.search(I18N + r"(?:\s*<!--.*?-->)*\s*" + FOCUS, t)), "%s loads /static/focus.js right after i18n.js" % nm)   # (a
    #                                                                                comment on i18n.js's line is no script)


# ---- 3a. the table's own facts (no node needed) -----------------------------------------------------------------------------
rows = []                                                   # (key, spec, url, expected hash, expected name)
for key, p in PL.PLACES.items():
    spec = spec_of(key)
    r = PL.resolve(spec)
    url = PL.pane_url(spec)
    frag = urlsplit(url).fragment
    rows.append((key, spec, url, ("#" + r["hash"]) if r["hash"] else "", r["focus"]))
    ck(url.startswith("http://localhost:8765" + r["path"]), "%s: pane_url starts at %s on port 8765" % (key, r["path"]))
    if r["focus"]:
        ck(frag.endswith("&focus=" + r["focus"]) or frag == "focus=" + r["focus"],
           "%s: the hash ends with focus=%s (%s)" % (key, r["focus"], frag))
        ck("&" not in r["hash"] and "?" not in url, "%s: no & inside the route, never ?focus=" % key)
    else:
        ck("focus" not in frag, "%s: no focus part (opens the place only)" % key)
    ck(bool(r["what"]) and "{}" not in r["what"], "%s: has its words" % key)
ck(PL.pane_url("send", 9000) == "http://localhost:9000/#cat&focus=send", "pane_url('send', 9000) is exactly http://localhost:9000/#cat&focus=send")
ck(PL.pane_url("addons") == "http://localhost:8765/addons#focus=addons-market", "a place without a route: #focus=<name>")
ck(PL.pane_url("style:caprae") == "http://localhost:8765/#style:caprae&focus=style:caprae", "style:<id> -> /#style:<id>&focus=style:<id>")
ck(PL.pane_url("video:my_slug") == "http://localhost:8765/#vids:my_slug&focus=video:my_slug", "video:<slug> -> /#vids:<slug>&focus=video:<slug>")
ck(PL.pane_url("home") == "http://localhost:8765/#cat", "home -> /#cat (no ring)")
ck(raises(lambda: PL.pane_url("send", "x")) is not None and raises(lambda: PL.pane_url("send", 0)) is not None, "a bad port is a plain error")


# ---- 2 + 3b. focus.js under node: a table of hashes, NAME, and every pane_url round-tripped ---------------------------------
SPLIT = [
    ("#cat&focus=send", "#cat", "send", True),
    ("#focus=x", "", "x", True),
    ("#reap:abc", "#reap:abc", None, False),
    ("#sat=k&focus=y", "#sat=k", "y", True),
    ("#style:caprae&focus=style:caprae", "#style:caprae", "style:caprae", True),
    ("#vids:my_slug&focus=video:my_slug", "#vids:my_slug", "video:my_slug", True),
    ("#cat&focus=a%3Ab", "#cat", "a:b", True),
    ("#cat&focus=bad%20name", "#cat", None, True),
    ("#cat&focus=%E0%A4%A", "#cat", None, True),
    ("#cat&focus=", "#cat", None, True),
    ("#cat&focus=" + "x" * 81, "#cat", None, True),
    ("#cat&focus=send&focus=other", "#cat&focus=send", "other", True),
    ("#focus=x&y", "#focus=x&y", None, False),
    ("#xfocus=send", "#xfocus=send", None, False),
    ("cat&focus=send", "#cat", "send", True),
    ("#", "#", None, False),
    ("", "", None, False),
]
NAMES = [("send", True), ("style:caprae", True), ("a.b_c-d:e", True), ("x" * 80, True), ("x" * 81, False), ("", False),
         ("a b", False), ("a&b", False), ("a/b", False), ("a\"b", False)]
node = shutil.which("node")
hashes = [h for h, _, _, _ in SPLIT] + [urlsplit(u).fragment and "#" + urlsplit(u).fragment for _, _, u, _, _ in rows]
out = None
if not node:                                                 # (no node here: focus.js's own regexes, read out of it, in Python)
    print("NOTE  node was not found on this PC: focus.js's split() / NAME run here in Python, from the regexes read out of focus.js")
    fsrc = read("app", "static", "focus.js")
    mN, mP = re.search(r"const NAME = /(.+?)/;", fsrc), re.search(r"const PART = /(.+?)/;", fsrc)
    ck(bool(mN and mP), "focus.js's NAME and PART regexes are read out of it")
    if mN and mP:
        from urllib.parse import unquote
        RN, RP = re.compile(mN.group(1)), re.compile(mP.group(1))

        def py_split(h):
            body = h[1:] if h.startswith("#") else h
            m = RP.search(body)
            if not m:
                return {"hash": h, "name": None, "had": False}
            raw, name = m.group(1), None
            if not re.search(r"%(?![0-9A-Fa-f]{2})", raw):  # (decodeURIComponent: a broken %-sequence throws -> no name)
                try:
                    name = unquote(raw, errors="strict")
                except UnicodeDecodeError:
                    name = None
            if name is not None and not RN.fullmatch(name):
                name = None
            rest = body[:m.start()]
            return {"hash": "#" + rest if rest else "", "name": name, "had": True}
        out = {"split": [py_split(h) for h in hashes], "names": [bool(RN.fullmatch(n)) for n, _ in NAMES]}
else:
    fjs = os.path.join(STATIC, "focus.js")
    chk = subprocess.run([node, "--check", fjs], capture_output=True, text=True, timeout=60)
    ck(chk.returncode == 0, "node --check app/static/focus.js" + ("" if chk.returncode == 0 else ": " + (chk.stderr or "")[-200:]))
    code = ("let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const m=require(process.argv[1]);const q=JSON.parse(s);"
            "process.stdout.write(JSON.stringify({split:q.hashes.map(h=>m.split(h)),names:q.names.map(n=>m.NAME.test(n))}));});")
    rr = subprocess.run([node, "-e", code, fjs], input=json.dumps({"hashes": hashes, "names": [n for n, _ in NAMES]}),
                        capture_output=True, text=True, encoding="utf-8", timeout=60)
    try:
        out = json.loads(rr.stdout) if rr.returncode == 0 else None
    except ValueError:
        pass
    ck(out is not None, "node loads focus.js's module export" + ("" if out else ": " + (rr.stderr or "")[-200:]))
if out:
    for (h, eh, en, ehad), got in zip(SPLIT, out["split"]):
        ck(got == {"hash": eh, "name": en, "had": ehad}, "split(%r) -> %r + %r" % (h, eh, en))
    for (n, ok), got in zip(NAMES, out["names"]):
        ck(got == ok and bool(PL.NAME.match(n)) == ok, "NAME %r is %s (focus.js and places.py agree)" % (n[:20], "good" if ok else "bad"))
    for (key, spec, url, eh, en), got in zip(rows, out["split"][len(SPLIT):]):
        ck(got["hash"] == eh and got["name"] == en and got["had"] == bool(en), "%s: pane_url round-trips through split() (%s + %s)" % (key, eh or "-", en))


# ---- 3c. anchors, routers, routes ---------------------------------------------------------------------------------------------
def anchors(text):
    prim = set(re.findall(r'data-focus="([^"]*)"', text)) | set(re.findall(r'setAttribute\(\s*"data-focus"\s*,\s*"([^"]*)"', text))
    alt = {w for v in re.findall(r'data-focus-alt="([^"]*)"', text) for w in v.split()}
    return prim, alt


INDEX = read("app", "static", "index.html")
PAGES = set(re.findall(r'(\w+):"', (re.search(r"const PAGES=\{([^}]*)\}", INDEX) or ["", ""])[1] if re.search(r"const PAGES=\{([^}]*)\}", INDEX) else ""))
IDX_ROUTES = {"proxies", "gemini", "cloudkeys", "style", "vids", "reap", "post"}
STEPS = dict(re.findall(r'(\w+):\{path:"(/[a-z0-9]+)"', read("app", "static", "ideation.html")))
m_tabs = re.search(r"const TABS=\[([^\]]*)\]", read("app", "static", "gta6.html"))
TABS = set(re.findall(r'"(\w+)"', m_tabs.group(1))) if m_tabs else set()
PYSRC = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in glob.glob(os.path.join(ROOT, "app", "*.py")))

for key, p in PL.PLACES.items():
    src = os.path.join(STATIC, p["src"])
    if not ck(os.path.isfile(src), "%s: its page file app/static/%s exists" % (key, p["src"])) and os.path.isfile(src):
        pass
    if os.path.isfile(src) and p["focus"]:
        prim, alt = anchors(read("app", "static", p["src"]))
        if "{}" in p["focus"]:
            pre = p["focus"].split("{}")[0]
            ok = any(a.startswith(pre) for a in prim)
        else:
            ok = p["focus"] in prim or p["focus"] in alt
        ck(ok, "%s: data-focus=\"%s\" is in %s" % (key, p["focus"], p["src"]))
    base = p["hash"].partition(":")[0]
    if p["path"] == "/":
        ck(base in PAGES or base in IDX_ROUTES, "%s: index.html knows the route '%s'" % (key, base))
    elif p["path"] == "/ideation":
        ck(base in STEPS and STEPS[base] == "/" + p["src"][:-5], "%s: Ideation's step '%s' is the page %s" % (key, base, p["src"]))
    elif p["path"] == "/gta6":
        ck(base in TABS, "%s: the GTA 6 Farm has a tab '%s'" % (key, base))
    elif p["path"] == "/addons":
        ck(base == "", "%s: Add-ons has no route" % key)
    if p["path"] != "/":
        ck(bool(re.search(r"\.(?:get|route)\(\s*[\"']%s[\"']" % re.escape(p["path"]), PYSRC)), "%s: %s is served by an app route" % (key, p["path"]))
for pre in ("style:", "vids:", "post:", "reap:"):                # the hashchange router AND the first-load block
    ck(INDEX.count('startsWith("%s")' % pre) >= 2, "index.html: the router and the first-load block both handle %s" % pre)
IDEA, VP, FJS = read("app", "static", "ideation.html"), read("app", "static", "videopost.js"), read("app", "static", "focus.js")
ck("function styleRoute(" in INDEX and "function vidsRoute(" in INDEX and "STIN=0" in INDEX and "STIN=1;" in INDEX,
   "index.html: styleRoute and vidsRoute exist, STIN is set once the styles are in (the re-read of a newer style can run)")
ck("FocusRing.handoff(" in IDEA and "function give(" in IDEA and "FocusRing.took()" in IDEA and "took: () =>" in FJS,
   "Ideation hands a focus to its step's page (handoff / give) and keeps the step shown on a focus-only change (FocusRing.took())")
m_send = re.search(r'<[^<>]*data-focus="send"[^<>]*>', INDEX)
ck(bool(m_send) and 'id="go"' in m_send.group(0), "send's anchor is on the Send button itself (#go)")
ck('<div class="pbx-slot" data-pbv=' in VP and 'setAttribute("data-focus","post")' in VP,
   "the post anchor is set only on the revealed video's box (reveal) - never on every video's slot")
ck(raises(lambda: PL.resolve("video:..")) is not None and raises(lambda: PL.resolve("post:.x")) is not None,
   "a name after the colon never starts with a dot ('..')")


# ---- 3d. the tabs and cards a member asks the chat to open (the owner, 2026-11-26) --------------------------------------------
def url_of(spec):
    try:
        return PL.pane_url(spec)
    except PL.PlaceError:
        return None


def body_of(src, fn):                                       # a JS function's text, up to the next function at its indent
    i = src.find("function %s(" % fn)
    return src[i:src.find("\n  function ", i + 1)] if i >= 0 else ""


def tag_with(src, attr):                                    # the first tag that carries attr ("" = none)
    m = re.search(r"<[a-z]+[^<>]*%s[^<>]*>" % re.escape(attr), src)
    return m.group(0) if m else ""


m_nav = re.search(r'<nav id="nav">(.*?)</nav>', INDEX, re.S)
NAV = re.findall(r"page[(]'(\w+)'[)]", m_nav.group(1)) if m_nav else []
ROUTED = {p["hash"].partition(":")[0] for p in PL.PLACES.values() if p["path"] == "/"}
miss = [r for r in NAV if r not in ROUTED]
ck(len(NAV) >= 10 and not miss, "every HOME tab of the top bar has a place - a member asks the chat to open any of them (%d tabs%s)"
   % (len(NAV), "; no place yet: " + " ".join(miss) if miss else ""))
ck(bool(m_nav) and "location.href='/gta6'" in m_nav.group(1) and 'onclick="goIdea()"' in m_nav.group(1)
   and {"/gta6", "/ideation"} <= {p["path"] for p in PL.PLACES.values()},
   "... and the bar's GTA 6 Farm and Ideation buttons have places on their pages")
for key, route in (("animation-builder", "anim"), ("trending-styles", "trend"), ("instagram-styles", "ig"), ("stickman", "stick"),
                   ("3d-doc", "doc3d"), ("reaper-intelligence", "ri")):
    ck(url_of(key) == "http://localhost:8765/#" + route and "(opens the tab only: nothing is ringed)" in PL.PLACES[key]["what"],
       "%s -> /#%s: opens that tab only, nothing is ringed" % (key, route))
ck("if(PAGES[h])page(h);});" in INDEX and 'else if(PAGES[h]&&h!=="cat")page(h);}' in INDEX
   and 0 < INDEX.find('src="/static/animbuilder.js"') < INDEX.find("const PAGES={")
   and 'STIN=1;if(!$("#pTrend").hidden)trend();' in INDEX,
   "index.html: the hashchange router and the first-load block both open any PAGES tab from the hash (#anim, #trend ...): a cold "
   "/#anim finds AnimBuilder loaded, a cold /#trend is drawn again once the styles are in")
LC, SFJ = read("app", "static", "linkchannel.js"), read("app", "static", "smartfinder.js")
ck(url_of("link-channel") == "http://localhost:8765/#cat&focus=link-channel"
   and PL.PLACES["link-channel"]["src"] == "linkchannel.js" and 'data-focus="link-channel"' in tag_with(LC, 'id="lnkUrl"'),
   "link-channel -> /#cat&focus=link-channel: the Link your channel card's own channel-link box (#lnkUrl, drawn by linkchannel.js)")
ck("link-channel" in anchors(tag_with(body_of(LC, "laterHtml"), 'data-a="open"'))[1]
   and "link-channel" in anchors(tag_with(body_of(LC, "linkedHtml"), 'data-a="change"'))[1],
   "link-channel: a card without the box (set up for later / linked) rings the button that shows it (Link it / Change)")
ck(len(re.findall(r'data-focus(?:-alt)?="', LC)) == 3 and "data-focus" not in SFJ,
   "never on a yes: those 3 are the card's only anchors (never Link my channel, the posting switch or Studio reading), and the "
   "Smart finder box has none inside (never its sharing switch, Keep sharing or Turn off)")
m_sf = re.search(r'<details id="sfD"><summary([^<>]*)>', INDEX)
ck(url_of("smart-finder") == "http://localhost:8765/#cat&focus=smart-finder"
   and bool(m_sf) and 'data-focus="smart-finder"' in m_sf.group(1),
   "smart-finder -> /#cat&focus=smart-finder: the Smart finder box's own summary (its title line)")
ck("if (!(s && s.contains(el))) ds.push(p);" in FJS,
   "... and focus.js never opens a <details> whose own summary holds the anchor: opening the box is the member's")
w_sf = PL.PLACES.get("smart-finder", {}).get("what", "")
ck("sharing" in w_sf and "themselves" in w_sf, "smart-finder's words: the member chooses the sharing there themselves (%s)" % w_sf)


# ---- 4. errors and the checks that need this PC (fixtures) -------------------------------------------------------------------
ck(PL.resolve("SEND")["name"] == "send", "names are not case sensitive (SEND = send)")
ck(PL.resolve("Style:Caprae")["arg"] == "Caprae", "what follows the colon keeps its case")
for bad, word in (("nope", "home"), ("style", "style:<id>"), ("style:", "style:<id>"), ("style:a&b", "not a name"),
                  ("video:" + "x" * 73, "72"), ("", "--places"), ("style:<id>", "not a name")):
    e = raises(lambda b=bad: PL.resolve(b))
    ck(bool(e) and word in e, "resolve(%r) says why (%s)" % (bad[:20], word))
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "vid1"))
    open(os.path.join(tmp, "vid1", "job.json"), "w").write("{}")
    sg = lambda i: {"id": i} if i == "caprae" else None
    ck(raises(lambda: PL.verify("style:caprae", style_get=sg)) is None, "verify: a style the studio has")
    ck("no style called" in (raises(lambda: PL.verify("style:nope", style_get=sg)) or ""), "verify: a style it does not have")
    ck(raises(lambda: PL.verify("video:vid1", root=tmp)) is None and raises(lambda: PL.verify("post:vid1", root=tmp)) is None, "verify: a video with a job.json")
    ck("no video" in (raises(lambda: PL.verify("video:nope", root=tmp)) or "") and "no video" in (raises(lambda: PL.verify("post:nope", root=tmp)) or ""),
       "verify: a video without one")
    ck(raises(lambda: PL.verify("send", root=tmp)) is None and raises(lambda: PL.verify("reap:anything", root=tmp)) is None, "verify: nothing to check for send / reap:<id>")

    # ---- 5. the outputs -----------------------------------------------------------------------------------------------------
    tt = PL.table_text()
    ck(all(k in tt for k in PL.PLACES) and "--at <place>" in tt, "--places lists every name")
    ck(all(any(l.strip().startswith(k) for l in tt.splitlines()) for k in PL.PLACES), "--places has one line per place")
    ck("{}" not in tt and "style:<id>  " in tt.replace("style:<id> ", "style:<id>  "), "--places never shows a raw placeholder")
    ck(PL.at_text("video:vid1", 8123, root=tmp) == 'PANE: http://localhost:8123/#vids:vid1&focus=video:vid1\nPLACE: My videos - the card of the video "vid1"',
       "--at video:vid1 prints exactly PANE and PLACE")
    ck(PL.at_text("gemini-keys").splitlines()[0] == "PANE: http://localhost:8765/#gemini&focus=gemini-key", "--at gemini-keys -> /#gemini&focus=gemini-key")
    ck("no video" in (raises(lambda: PL.at_text("video:nope", root=tmp)) or ""), "--at video:nope is a plain error (exit 2 in open.py)")

# app/open.py's own wrapper (only the argv parsing - never main()); a licence stop at import = skipped, said
old_argv = sys.argv[:]
try:
    O = load("yta_open_selftest", "app", "open.py")
except BaseException as e:                                  # (SystemExit from the licence check, a missing module ...)
    O = None
    print("SKIP  app/open.py did not import here (%s): its --at wrapper is not checked" % (type(e).__name__,))
if O is not None:
    try:
        sys.argv = ["open.py"]
        ck(O._at_request() is None, "open.py: no --at = None (the old behaviour)")
        sys.argv = ["open.py", "--pane", "--at", "send"]
        ck(O._at_request() == (PL.pane_url("send", O.PORT), PL.resolve("send")["what"]), "open.py: --at send gives the pane url and its words")
        ck(" --at send" in O._still_restarting(8765), "open.py: the 'still restarting' hint keeps --at send")
        sys.argv = ["open.py", "--at=send"]
        ck(O._at_request() == (PL.pane_url("send", O.PORT), PL.resolve("send")["what"]), "open.py: --at=send works too")
        for argv in (["open.py", "--at", "nope"], ["open.py", "--at"], ["open.py", "--at", "--pane"]):
            sys.argv = argv
            buf, code = io.StringIO(), None
            try:
                with contextlib.redirect_stdout(buf):
                    O._at_request()
            except SystemExit as e:
                code = e.code
            ck(code == 2 and buf.getvalue().strip() != "", "open.py: %s exits 2 with a plain line" % " ".join(argv[1:]))
    finally:
        sys.argv = old_argv


# ---- 6. every --at <name> in the docs names a place ---------------------------------------------------------------------------
docs = [os.path.join(ROOT, n) for n in ("CLAUDE.md", "AGENTS.md")] + sorted(glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md")))
seen = 0
for f in docs:
    if not os.path.isfile(f):
        continue
    for m in re.finditer(r"app\.open\b[^\n`]*?--at[\s=]+`?([^\s`)\"',;\]]+)", open(f, encoding="utf-8", errors="replace").read()):
        tok = m.group(1).rstrip(".")
        if tok.startswith("<") or tok.upper() == "PLACE" or tok.startswith("--"):
            continue                                        # ("--at <place>" / "--at PLACE" is the syntax, not a name)
        seen += 1
        ok = tok in PL.PLACES or raises(lambda t=tok: PL.resolve(re.sub(r"<[^>]*>", "x1", t))) is None
        ck(ok, "%s: --at %s names a place" % (os.path.relpath(f, ROOT), tok))
if not seen:
    print("skip  no '--at <name>' in the docs yet (lane B writes them)")

print("\nALL OK" if not FAILS else "\n%d FAILED" % len(FAILS))
sys.exit(1 if FAILS else 0)
