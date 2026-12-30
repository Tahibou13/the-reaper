"""Animation Builder - render runtime selftest (WP1: studio/animcolor.py + studio/animbuilder_rt.py). No network, no render, no
member data: every file goes to a temp folder (YTA_ANIMBUILDER_DIR, user_styles.DIR, projects/); the source styles, the builder style
and every name / word in the fixtures are MADE UP (zz_abtest_*), except the shipped catalog / pack styles the runtime is built on and
a read-only temp COPY of this PC's flight_probe theme.py when it exists (DESIGN 9.3 WP1 check 5). The real user_styles/ listing is
compared before / after (the worktree's user_styles is a junction to the owner's real styles).

  .venv\\Scripts\\python.exe tools\\animbuilder_rt_selftest.py        -> "ALL OK (N checks)" as the last line

Checks (DESIGN.md 9.3 WP1): (1) scope_css fixtures + every registered theme scoped, balanced, gta_atlas .ab0{--atl-bpf:, Fast
export's footage_rules finds each source class and never the scope class (review AB-CSS-5); (2) strip_globals keeps :root{--..}; (3)
tag_roots; (4) recolor; (5) palette roles (gta_countdown, gamehype, flight_probe) + cmap; (6) a hand-written builder theme.py in a temp
user_styles -> wrappers, signatures, cl_panel img / src, docstrings, STYLE; (7) call(): rollback, numeric retry, gauge 0-100, cl_panel
img = src, unknown keys, scope classes, inline colours, a keep pick, "<placeholder>" values (AB-RT-4), a plan_gemini._dry Ctx raises
what would not draw (AB-RT-3), docstrings without media:<shot id>, hand picks / legacy media lines out of the planner, ft_polaroids
without pictures (AB-RT-1); (8) THEME: css after register, a source whose CSS raises, item_card's insolite copy, an alias clash; (9)
hf_build.build on a synthetic project; (10) sample() + live_page() + demo()."""
import contextlib, importlib.util, inspect, io, json, os, pprint, re, shutil, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="abtest_")
os.environ["YTA_ANIMBUILDER_DIR"] = os.path.join(TMP, "ab")
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ.pop("YTA_AB_NOSCOPE", None)
REAL_US = os.path.join(ROOT, "user_styles")


def _listing():
    """the real user_styles/ folder as it is: every style folder + the size / mtime of its theme.py and request.json"""
    out = []
    if os.path.isdir(REAL_US):
        for d in sorted(os.listdir(REAL_US)):
            row = [d]
            for f in ("theme.py", "request.json"):
                p = os.path.join(REAL_US, d, f)
                row.append((os.path.getsize(p), round(os.path.getmtime(p), 3)) if os.path.isfile(p) else None)
            out.append(tuple(row))
    return out


BEFORE = _listing()


def _no_net(self, *a, **k):
    raise OSError("animbuilder_rt_selftest: no network")


socket.socket.connect = _no_net                       # (the licence check of the owner's licence needs none)

N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what)
    print(("  ok   " if cond else "  FAIL ") + what)


def out_of(fn, *a, **k):
    """(result, stdout) of a call"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def w(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text if isinstance(text, str) else json.dumps(text, indent=1))


def roots(html):
    """the start tags at depth 0 of an HTML fragment -> [(name, class attribute)]"""
    tag = re.compile(r"<!--.*?-->|<(/?)([A-Za-z][A-Za-z0-9:_-]*)((?:[^>\"']|\"[^\"]*\"|'[^']*')*?)(/?)>", re.S)
    out, d = [], 0
    for m in tag.finditer(html):
        if m.group(0).startswith("<!--"):
            continue
        if m.group(1):
            d = max(0, d - 1)
            continue
        if d == 0:
            c = re.search(r"""\sclass\s*=\s*["']([^"']*)["']""", m.group(0))
            out.append((m.group(2).lower(), c.group(1) if c else ""))
        if not m.group(4) and m.group(2).lower() not in ("img", "source", "br", "hr", "input", "meta", "link", "track", "wbr", "area",
                                                          "base", "col", "embed", "param"):
            d += 1
    return out


# ================================================================================================ fixtures (made-up styles)
from studio import user_styles as U                    # noqa: E402
U.DIR = os.path.join(TMP, "user_styles")
os.makedirs(U.DIR)

SRC_THEME = '''"""ZZ Abtest Src - a MADE-UP member style for tools/animbuilder_rt_selftest.py (temp folder only)."""
ZZ_ACC = "#3366FF"
ZZ_MINT = "#22DD99"
ZZ_DARK = "#0A0A14"


def zz_abtest_src_label(ctx, t0, dur, text, sub="", pos="bl"):
    """a made-up label on the footage: a bar in the accent, the words, a mint tick"""
    eid = ctx.clip(f'<div class="zzlab" style="border-left:6px solid {ZZ_ACC}"><b style="color:{ZZ_ACC}">{text}</b>'
                   f'<i style="color:{ZZ_MINT}">{sub}</i></div>', t0, dur, 12)
    ctx.js.append(f'tl.fromTo("#{eid} .zzlab",{{opacity:0}},{{opacity:1,duration:0.3,color:"{ZZ_ACC}"}},{t0:.3f});')


def zz_abtest_src_tag(ctx, t0, dur, word, n=3):
    """a made-up tag (kept in its own colours by the test)"""
    ctx.clip(f'<span class="zztag" style="background:{ZZ_ACC}">{word}</span>', t0, dur, 12)


def zz_abtest_src_boom(ctx, t0, dur, text, boom=False):
    """a made-up template that raises when asked to (the rollback test)"""
    ctx.clip(f'<div class="zzboom">{text}</div>', t0, dur, 12)
    ctx.js.append("tl.set('#zzx',{opacity:1},0);")
    if boom:
        raise RuntimeError("asked to fail")


def zz_abtest_src_meter(ctx, t0, dur, value, label=""):
    """a made-up meter: value must be a number ("45%" raises)"""
    v = float(value)
    ctx.clip(f'<div class="zzmeter"><b>{v:g}</b>{label}</div>', t0, dur, 12)


def zz_abtest_src_two(ctx, t0, dur, *rest, title="", **kw):
    """a made-up template with *args and **kw"""
    ctx.clip(f'<div class="zztwo">{title}</div>', t0, dur, 12)


def zz_abtest_src_pic(ctx, t0, dur, cutout, label=""):
    """a made-up cut-out card: cutout must be a real picture (the "<still>" marker test)"""
    import os
    if not os.path.isfile(cutout):
        raise FileNotFoundError(cutout)
    ctx.clip(f'<div class="zzpic"><img src="{ctx.media(cutout)}"/>{label}</div>', t0, dur, 12)


CSS = (":root{--zzv:12px;color:red}.zzlab{position:absolute;left:80px;bottom:90px;color:#FFFFFF;background:rgba(10,10,20,.8);"
       "font-family:'ZZF';padding:var(--zzv)}.zzlab b{color:#3366FF}.zzlab i{color:#22DD99}.zztag{position:absolute;color:#fff;"
       "border:2px solid #3366FF}.zzmeter{position:absolute;color:#3366FF}.zzboom{color:#3366FF}.clip.media{filter:sepia(1)}"
       "html,body{font-family:'ZZF'}@keyframes zzk{0%{opacity:0}100%{opacity:1}}")
THEME = {"accent": ZZ_ACC, "hl_h": "100%", "css": CSS, "faces": [("ZZF", "Inter.ttf", "400")]}
TEMPLATES = [zz_abtest_src_label, zz_abtest_src_tag, zz_abtest_src_boom, zz_abtest_src_meter, zz_abtest_src_two, zz_abtest_src_pic]


def demo(hf):
    raise SystemExit("no demo")
'''

TWO_THEME = '''"""ZZ Abtest Two - a second MADE-UP member style (the font alias clash: ZZF is another file here)."""


def zz_abtest_two_card(ctx, t0, dur, title):
    """a made-up card with an inline font family"""
    ctx.clip(f'<div class="zztwocard" style="font-family:\\'ZZF\\';color:#AA3311">{title}</div>', t0, dur, 12)


THEME = {"accent": "#AA3311", "hl_h": "100%", "css": ".zztwocard{position:absolute;font-family:'ZZF';color:#AA3311}",
         "faces": [("ZZF", "OpenSans.ttf", "400")]}
TEMPLATES = [zz_abtest_two_card]
'''


def pick(key, fn, style, mod, w_, layout="full", sample=None, **extra):
    p = {"key": key, "fn": fn, "style": style, "style_name": style.replace("_", " ").title(), "mod": mod, "bundle": [style], "inline": style,
         "w": w_, "label": extra.pop("label", w_.replace("ab_zztest_", "").replace("_", " ").title()), "keep": False, "keep_name": False,
         "layout": layout, "kind": "labels", "from": "style", "sample": sample or {},
         "line": '{{"type":"%s"}} a made-up line for %s' % (w_, fn), "doc": f"made-up doc of {fn}", "sig": []}
    p.update(extra)
    return p


PICKS = [
    pick("zz_abtest_src:zz_abtest_src_label", "zz_abtest_src_label", "zz_abtest_src", "user:zz_abtest_src", "ab_zztest_label", "over",
         {"text": "Hello", "sub": "world"}, sig=[["text", 0], ["sub", 1, ""], ["pos", 1, "bl"]]),
    pick("zz_abtest_src:zz_abtest_src_tag", "zz_abtest_src_tag", "zz_abtest_src", "user:zz_abtest_src", "ab_zztest_tag", "over",
         {"word": "kept"}, keep=True),
    pick("zz_abtest_src:zz_abtest_src_boom", "zz_abtest_src_boom", "zz_abtest_src", "user:zz_abtest_src", "ab_zztest_boom", "over",
         {"text": "boom", "boom": True}),
    pick("zz_abtest_src:zz_abtest_src_meter", "zz_abtest_src_meter", "zz_abtest_src", "user:zz_abtest_src", "ab_zztest_meter", "over",
         {"value": "45%", "label": "share"}),
    pick("zz_abtest_src:zz_abtest_src_two", "zz_abtest_src_two", "zz_abtest_src", "user:zz_abtest_src", "ab_zztest_two", "over",
         {"title": "Two"}),
    pick("gta_countdown:gta_countdown_count", "gta_countdown_count", "gta_countdown", "user:gta_countdown", "ab_zztest_count", "full",
         {"n": 12, "word": "changes"}),
    pick("flighttest:ft_bignum", "ft_bignum", "flighttest", "studio.motion_flighttest", "ab_zztest_bignum", "full",
         {"value": "1,250", "text": "feet lower"}),
    pick("comiclore:cl_panel", "cl_panel", "comiclore", "studio.motion_comiclore", "ab_zztest_cl_panel", "full", {"caption": "The origin"}),
    pick("carinvest:gauge_share", "gauge_share", "carinvest", "studio.motion_carinvest", "ab_zztest_gauge_share", "full",
         {"title": "Share", "value": 64}),
    pick("insolite:item_card", "item_card", "insolite", "studio.motion_insolite", "item_card", "full", {"caption": "A made-up thing", "rank": 3},
         keep_name=True),
    pick("zz_abtest_gone:zz_abtest_gone_thing", "zz_abtest_gone_thing", "zz_abtest_gone", "user:zz_abtest_gone", "ab_zztest_thing", "over",
         {"text": "gone"}, sig=[["text", 0], ["n", 1, 5], ["opts", 2], ["**", 3]], doc="a made-up thing whose style is gone"),
    pick("zz_abtest_two:zz_abtest_two_card", "zz_abtest_two_card", "zz_abtest_two", "user:zz_abtest_two", "ab_zztest_twocard", "over",
         {"title": "Card"}),
    pick("zz_abtest_src:zz_abtest_src_pic", "zz_abtest_src_pic", "zz_abtest_src", "user:zz_abtest_src", "ab_zztest_pic", "over",
         {"cutout": "<still>", "label": "pic"}),
]
RETIRED = [pick("flighttest:ft_kicker", "ft_kicker", "flighttest", "studio.motion_flighttest", "ab_zztest_kicker", "over",
                {"text": "MAY 17"})]
COLORS = {"preset": "custom", "accent": "#FF2D55", "accent2": None, "light": None, "dark": None}
INFO = {"niche": "Made-up tests", "shot_len": "3-5", "plan": {"burns": 0, "cuts_only": True, "wipes": 0, "glitch": False, "icons": False,
        "money_rain": False}, "tagline": "A made-up test style", "description": "Made-up.",
        "header": ["STYLE: ZZ TEST (made with the Animation Builder: a made-up test style)",
                   "- Footage first: real footage of exactly what each line names; shots 3-5 s, hard cuts."],
        "caption_templates": [], "background": "#0E0E14", "hl_h": "100%"}
SHOW = ["ab_zztest_label", "ab_zztest_count", "item_card"]

AB_THEME = f'''"""ZZ Test - an Animation Builder style (a MADE-UP selftest fixture in a temp user_styles, the DESIGN 5.2 shape).
ab_zztest_label  a made-up label (ZZ Abtest Src)
"""
ID = "ab_zztest"
NAME = "ZZ Test"
COLORS = {pprint.pformat(COLORS, width=130, sort_dicts=False)}
FONTS = "keep"
LOOK = None
SCOPE = True
INFO = {pprint.pformat(INFO, width=130, sort_dicts=False)}
PICKS = {pprint.pformat(PICKS, width=130, sort_dicts=False)}
RETIRED = {pprint.pformat(RETIRED, width=130, sort_dicts=False)}
SHOW = {SHOW!r}


def _rt():
    from studio import animbuilder_rt as RT
    return RT


THEME = _rt().theme(ID, PICKS + RETIRED, COLORS, LOOK, FONTS, SCOPE)
TEMPLATES = _rt().templates(ID, PICKS + RETIRED)
STYLE = _rt().style(ID, NAME, INFO, PICKS)


def sample(hf, only=None):
    """every animation once on the sample footage -> (ctx, total, slots)"""
    return _rt().sample(hf, ID, only)


def demo(hf):
    """the preview reel"""
    _rt().demo(hf, ID, SHOW)
'''

w(os.path.join(U.DIR, "zz_abtest_src", "theme.py"), SRC_THEME)
w(os.path.join(U.DIR, "zz_abtest_two", "theme.py"), TWO_THEME)
w(os.path.join(U.DIR, "ab_zztest", "theme.py"), AB_THEME)
w(os.path.join(U.DIR, "ab_zztest", "request.json"), {"id": "ab_zztest", "name": "ZZ Test", "niche": "Made-up tests", "notes": "", "files": [],
                                                      "status": "ready", "anim_builder": {"v": 1, "picks": PICKS}})
FP_REAL = os.path.join(REAL_US, "flight_probe", "theme.py")
HAVE_FP = os.path.isfile(FP_REAL)
if HAVE_FP:                                            # a read-only COPY (DESIGN WP1 check 5 names flight_probe)
    os.makedirs(os.path.join(U.DIR, "flight_probe"))
    shutil.copy(FP_REAL, os.path.join(U.DIR, "flight_probe", "theme.py"))

_reg = io.StringIO()
with contextlib.redirect_stdout(_reg):
    from studio import motion as M                     # noqa: E402  (registers the built-ins, the packs and the temp styles)
from studio import animcolor as AC, animbuilder_rt as RT  # noqa: E402
print(f"temp folder {TMP}")
ok(os.path.normcase(RT.DIR) == os.path.normcase(os.path.join(TMP, "ab")), "RT.DIR follows YTA_ANIMBUILDER_DIR")


# ================================================================================================ (1) scope_css
print("(1) scope_css:")
css, n = AC.scope_css("html,body{font-family:x}.a{color:red}", "ab1")
ok("html" not in css and "body" not in css and ".ab1 .a" in css and ".a.ab1" in css and n == 2, f"global selectors dropped ({n}), .a scoped twice: {css}")
css, n = AC.scope_css("html,body{font-family:x}.a{color:red}", "ab1", keep_global=True)
ok(css.startswith("html,body{font-family:x}") and n == 0, "kept as they are for the chosen look")
ok(AC.scope_css(":root{--x:1;color:red}", "ab3")[0] == ".ab3{--x:1}", ":root{--x:1;color:red} -> .ab3{--x:1}")
ok(AC.scope_css(":root{--x:1}", "ab3") == (".ab3{--x:1}", 0) and AC.scope_css(":root{--x:1;color:red}", "ab3")[1] == 1,
   "n_dropped counts only rules that lose more than custom properties (no 'look' from :root variables)")
css = AC.scope_css(".x::before{content:''}", "ab3")[0]
ok(".ab3 .x::before" in css and ".x.ab3::before" in css, f"::before -> {css}")
css = AC.scope_css(":is(.a,.b) .c{x:y}", "ab3")[0]
ok(css == ".ab3:is(.a,.b) .c,.ab3 :is(.a,.b) .c{x:y}", f":is(a,b) kept whole: {css}")
css = AC.scope_css("@media (max-width:900px){.a{x:y}}", "ab3")[0]
ok(css == "@media (max-width:900px){.a.ab3,.ab3 .a{x:y}}", f"@media recurses: {css}")
kf = "@keyframes spin{0%{transform:rotate(0)}100%{transform:rotate(360deg)}}"
ok(AC.scope_css(kf + ".a{x:y}", "ab3")[0].startswith(kf), "@keyframes intact")
ok(AC.scope_css("@font-face{font-family:'Q';src:url('fonts/q.ttf')}", "ab3")[0] == "@font-face{font-family:'Q';src:url('fonts/q.ttf')}",
   "@font-face intact")
css = AC.scope_css("body .x{a:b}", "ab3")[0]
ok(css == ".x.ab3,.ab3 .x{a:b}", f"body .x -> .x, scoped: {css}")
from studio import fastx as FX                          # noqa: E402  (review AB-CSS-5: Fast export reads a list's LAST token)
fr = FX.footage_rules("<style>" + AC.scope_css(".g{backdrop-filter:blur(8px);background:rgba(0,0,0,.2)}.b .k::after{mix-blend-mode:screen}"
                                              ".p,.q{backdrop-filter:blur(4px)}", "ab0")[0] + "</style>")
fs = FX.footage_rules("<style>.g{backdrop-filter:blur(8px);background:rgba(0,0,0,.2)}.b .k::after{mix-blend-mode:screen}"
                      ".p,.q{backdrop-filter:blur(4px)}</style>")
ok(fr["backdrop"] == fs["backdrop"] == {"g", "p", "q"} and fr["blend"] == fs["blend"] == {"k"},
   f"Fast export's footage_rules: the scoped CSS gives the source's own blend / backdrop classes, never the scope class "
   f"({sorted(fr['backdrop'])} / {sorted(fr['blend'])})")
bad_fx, n_fx = [], 0
for tid in list(M.THEMES):
    try:
        raw_ = str(M.THEMES[tid]["css"]).replace("__A__", "#FF0000")
    except Exception:                                  # noqa: BLE001
        continue
    sc = AC.scope_css(raw_, "ab7")[0]
    r_, s_ = FX.footage_rules(f"<style>{sc}</style>"), FX.footage_rules(f"<style>{AC.strip_globals(raw_)}</style>")
    n_fx += bool(s_["blend"] | s_["backdrop"])
    if "ab7" in r_["blend"] | r_["backdrop"] or not (s_["blend"] <= r_["blend"] and s_["backdrop"] <= r_["backdrop"]):
        bad_fx.append(tid)
ok(not bad_fx and n_fx >= 1, f"every registered theme ({n_fx} with blend / backdrop rules, Deep Dive's glass among them): Fast export finds "
   f"each of its own classes in the scoped CSS and never the scope class: {bad_fx}")
css = AC.scope_css(".clip.media,.ftcard video{filter:sepia(1)}.vig{a:b}*{margin:0}*::selection{c:d}", "ab0")[0]
ok(".clip.media" not in css and ".vig" not in css and ".ab0 .ftcard video" in css and "*.ab0::selection" in css and "*{" not in css,
   f"global compounds out of a selector list, * -> *.ab0: {css}")
ok(AC.split_top("a,:is(b,c),[d=',']") == ["a", ":is(b,c)", "[d=',']"], "split_top keeps :is(b,c) and quoted commas whole")
bad, errs, nrules, t0 = [], [], 0, time.time()
for tid in list(M.THEMES):
    try:
        th = M.THEMES[tid]
        src = th["css"] if isinstance(th, dict) else ""
        sc, _ = AC.scope_css(src, "ab0")
        nrules += len(AC.rules(src))
        if sc.count("{") != sc.count("}"):
            bad.append(tid)
    except Exception as e:                             # noqa: BLE001
        errs.append(f"{tid}: {type(e).__name__}: {e}")
ok(not bad and not errs, f"every registered theme scoped ({len(M.THEMES)} themes, {nrules} rules, {time.time() - t0:.2f} s): "
   f"unbalanced {bad}, errors {errs[:3]}")
atl = AC.scope_css(M.THEMES["gta_atlas"]["css"], "ab0")[0] if "gta_atlas" in M.THEMES else ""
ok(".ab0{--atl-bpf:" in atl, "gta_atlas output has .ab0{--atl-bpf: (its :root custom property kept on the scope class)")
ro_n, ro_bad = 0, []                                   # read-only extra: the real member styles of this PC (never registered)
if os.path.isdir(REAL_US):
    for sid in sorted(os.listdir(REAL_US)):
        f = os.path.join(REAL_US, sid, "theme.py")
        if sid.startswith("ab_") or not os.path.isfile(f):
            continue
        try:
            spec = importlib.util.spec_from_file_location(f"abtest_ro_{sid}", f)
            mod = importlib.util.module_from_spec(spec)
            with contextlib.redirect_stdout(io.StringIO()):
                spec.loader.exec_module(mod)
            th = getattr(mod, "THEME", None)
            src = th["css"] if isinstance(th, dict) and th.get("css") else ""
        except BaseException:                          # noqa: BLE001  (a style that does not load here is no runtime fault)
            continue
        if not src:
            continue
        ro_n += 1
        try:
            sc, _ = AC.scope_css(src, "ab0")
            if sc.count("{") != sc.count("}"):
                ro_bad.append(sid)
            if ":root{--" in src.replace(" ", "") and ".ab0{--" not in sc:
                ro_bad.append(sid + " (custom properties lost)")
        except Exception as e:                         # noqa: BLE001
            ro_bad.append(f"{sid}: {type(e).__name__}")
ok(not ro_bad, f"this PC's member styles (read only, {ro_n}) scope too, custom properties kept: {ro_bad}")


# ================================================================================================ (2) strip_globals
print("(2) strip_globals:")
ok(AC.strip_globals(":root{--a:1;color:red}html{x:y}.k{z:w}") == ":root{--a:1}.k{z:w}", "globals out, :root{--a:1} kept, the rest as it is")
ok(":root{--atl-bpf:" in AC.strip_globals(M.THEMES["gta_atlas"]["css"]), "gta_atlas keeps :root{--atl-bpf:")
ok(".clip.media" not in AC.strip_globals(M.THEMES["flighttest"]["css"]) and ".ftcard video" in AC.strip_globals(M.THEMES["flighttest"]["css"]),
   "flighttest: the footage grade selector out, its card selectors kept")


# ================================================================================================ (3) tag_roots
print("(3) tag_roots:")
h = AC.tag_roots('<div class="a">x</div><span>y</span>', "ab0 ab1")
ok(roots(h) == [("div", "a ab0 ab1"), ("span", "ab0 ab1")], f"multi-root: {h}")
h = AC.tag_roots('<img src="x.jpg"><div><img src="y.jpg"/></div>', "ab0")
ok(roots(h) == [("img", "ab0"), ("div", "ab0")] and '<img src="y.jpg"/>' in h, f"void + nested untouched: {h}")
h = AC.tag_roots('<svg viewBox="0 0 1 1"/><p>t</p>', "ab0")
ok(roots(h) == [("svg", "ab0"), ("p", "ab0")], f"self-closing: {h}")
h = AC.tag_roots('<!-- <div class="no"> --><p>x</p>', "ab0")
ok(h.startswith('<!-- <div class="no"> -->') and roots(h) == [("p", "ab0")], f"comments skipped: {h}")
h = AC.tag_roots('<div class="clip tpl " id="m1"><span class="s"></span></div>', "ab2")
ok('class="clip tpl ab2"' in h and '<span class="s">' in h, f"existing class extended, children untouched: {h}")
ok(AC.tag_roots(h, "ab2") == h, "idempotent (a class already there is not added twice)")
h = AC.tag_roots("<script>if(a<b){x()}</script><b>t</b>", "ab0")
ok(h == '<script class="ab0">if(a<b){x()}</script><b class="ab0">t</b>', f"raw script text is no tag: {h}")


# ================================================================================================ (4) recolor
print("(4) recolor:")
mp = {"#FF7A45": "#00FF00", "#FF7744": "#0000FF", "#CC1122": "#123456", "#ABCDEF": "#111111"}
r = AC.recolor("a{color:#FF7A45cc;b:#ff7a45}", mp)
ok("#00FF00CC" in r and "#ff7a45" not in r.lower(), f"alpha kept: {r}")
r = AC.recolor("a{color:rgb(255,122,69);b:rgba(255, 122, 69, .5);c:rgb(255 122 69 / 50%)}", mp)
ok("rgb(0,255,0)" in r and "rgba(0,255,0,.5)" in r.replace(", ", ",") and "rgb(0 255 0 / 50%)" in r, f"rgb notation kept: {r}")
ok("#0000FF" in AC.recolor("a{border:1px solid #f74}", mp), "#RGB mapped in CSS")
ok("#f74" in AC.recolor('<i style="border:1px solid #f74"></i>', mp, css=False), "#RGB never in HTML / JS")
r = AC.recolor('<a href="#c12" id="c12"></a><script>tl.to("#cc1122 .x",{y:1});document.querySelector("#cc1122");</script>'
               '<i style="color:#cc1122"></i>', mp, css=False)
ok('href="#c12"' in r and 'tl.to("#cc1122 .x"' in r and 'querySelector("#cc1122")' in r and "color:#123456" in r,
   f"#c12 / an id a selector names untouched, the colour mapped: {r}")
ok("#c12{" in AC.recolor("#c12{color:#cc1122}", mp), "a CSS id selector is never a colour")
r1 = AC.recolor('<path fill="url(#abcdef)" stroke="#abcdef"/>', mp, css=False)
r2 = AC.recolor("a{fill:url(#abcdef);mask:url('x.svg#abcdef')}", mp)
ok("url(#abcdef)" in r1 and 'stroke="#111111"' in r1 and "url(#abcdef)" in r2 and "url('x.svg#abcdef')" in r2, f"url(#id) untouched: {r1} | {r2}")
ok(AC.recolor("a{color:__A__;b:__Y__}", mp) == "a{color:__A__;b:__Y__}", "__A__ / __Y__ untouched")
r = AC.recolor("a{font-family:'GCN'}b{font-family:\"GCN\",x}", {}, fonts={"GCN": "GCN_ab3"})
ok(r == "a{font-family:'GCN_ab3'}b{font-family:\"GCN_ab3\",x}", f"fonts renamed on quoted families: {r}")
ok(AC.recolor("<b style='color:#FF7A45'>", {}, css=False) == "<b style='color:#FF7A45'>", "an empty map changes nothing")
ok(AC.colors(".a{color:#fff}#abc{x:1}.b{background:linear-gradient(#FF0000,#00ff00 50%)}") == {"#FFFFFF": 1, "#FF0000": 1, "#00FF00": 1},
   "colors(): declaration values only (never the #abc selector)")


# ================================================================================================ (5) palette roles + cmap
print("(5) palette roles + cmap:")
P = RT.palette("gta_countdown")
role = lambda pal, hx: next((k for k, v in pal.get("roles", {}).items() if any(h == hx for h, _ in v)), None)   # noqa: E731
ok(P.get("accent") == "#FF7A45" and all(role(P, x) == "main" for x in ("#FF7A45", "#FF4D6D", "#FFB547")),
   f"gta_countdown: SUN / CORAL / AMBER main ({[role(P, x) for x in ('#FF7A45', '#FF4D6D', '#FFB547')]})")
ok(all(role(P, x) == "semantic" for x in ("#3DF2C4", "#FF3B55", "#FFD23F")),
   f"gta_countdown: MINT / RED / YEL semantic ({[role(P, x) for x in ('#3DF2C4', '#FF3B55', '#FFD23F')]})")
ok(P.get("dark") == "#081036" and role(P, "#081036") == "dark", "gta_countdown: the #081036 washes are its dark")
ok(P.get("accent2") and 0.3 <= AC.hls(P["accent2"])[1] <= 0.8, f"gta_countdown: the second colour's centre is a mid-tone ({P.get('accent2')})")
G = RT.palette("gamehype")
ok(G.get("accent") == "#FF2E93" and all(role(G, x) == "semantic" for x in ("#3BE36B", "#3AD7FF", "#FF8A3D", "#FF2B2B")),
   "gamehype: PINK accent, the STAMPS colours semantic")
if HAVE_FP:
    F = RT.palette("flight_probe")
    ok(F.get("accent") == "#EE1B33" and role(F, "#EE1B33") == "main" and "#EE1B33" not in F.get("semantic", []),
       "flight_probe: its RED is its accent (main), never semantic")
    ok(role(F, "#E6D82E") == "second", f"flight_probe: Flight Test's yellow it carries is a second colour ({role(F, '#E6D82E')})")
else:
    print("  note flight_probe is not on this PC - its palette checks are skipped")
mp = AC.cmap(P["roles"], P, {"accent": "#FF2D55", "accent2": None, "light": None, "dark": None})
ok(mp.get("#FF7A45") == "#FF2D55", "cmap maps the accent EXACTLY onto the member's main colour")
ok(mp.get("#FF4D6D") not in (None, "#FF4D6D") and abs(AC.hls(mp["#FF4D6D"])[0] - (AC.hls("#FF2D55")[0] + AC.hls("#FF4D6D")[0]
                                                                                   - AC.hls("#FF7A45")[0]) % 360) < 1.5,
   f"cmap: CORAL keeps its hue offset ({mp.get('#FF4D6D')})")
ok(not any(x in mp for x in ("#3DF2C4", "#FF3B55", "#FFD23F")) and not any(h in mp for h, _ in P["roles"]["grey"]),
   "cmap never maps a semantic or a grey colour")
ok(AC.cmap(P["roles"], P, {"accent": None, "accent2": None, "light": None, "dark": None}) == {}, "original = identity (an empty map)")
mp2 = AC.cmap(P["roles"], P, {"accent": "#FF2D55", "accent2": "#3DF2C4", "light": "#FFF3D6", "dark": "#0E0E14"})
ok(mp2.get("#081036") == "#0E0E14" and mp2.get("#FFFFFF") == "#FFF3D6", "cmap: dark / light land on the member's colours")
ok(all(AC.hls(v)[1] <= 0.35 for k, v in mp2.items() if AC.hls(k)[1] <= 0.25),
   "cmap: dark parts stay dark (L <= .35, the page's dark guard) with a bright second colour")
ok(RT.palette("zz_no_such_theme") == {}, "palette() of a theme that is not here -> {} (never raises)")


# ================================================================================================ (6) the hand-written builder theme.py
print("(6) a hand-written builder theme.py in a temp user_styles:")
with contextlib.redirect_stdout(io.StringIO()):
    U.register(M)
mod = sys.modules.get("user_style_ab_zztest")
ok(mod is not None and M.THEMES.get("ab_zztest") is getattr(mod, "THEME", None), "registered: M.THEMES[ab_zztest] is its THEME")
names = [f.__name__ for f in getattr(mod, "TEMPLATES", [])]
want = [p["w"] for p in PICKS + RETIRED if not p.get("keep_name")]
ok(names == want, f"a wrapper for every pick that is not keep_name, the gone and the retired one too: {names}")
ok("item_card" not in names and M.item_card.__module__ == "studio.motion_insolite", "item_card keeps its own name (never wrapped)")
ok(all(getattr(M, f.__name__, None) is f for f in mod.TEMPLATES), "every wrapper is on studio.motion")
src_of = {p["w"]: RT.source(p) for p in PICKS + RETIRED}
ok(src_of["ab_zztest_thing"] is None and all(src_of[x] is not None for x in want if x != "ab_zztest_thing"),
   "source(): every pick resolves (packs / member styles in any load order) but the gone one")
sig_ok, sig_bad = 0, []
for f in mod.TEMPLATES:
    s = inspect.signature(f)
    src = src_of.get(f.__name__)
    if src is None or f.__name__ == "ab_zztest_cl_panel":
        continue
    sp = [q for q in list(inspect.signature(src).parameters.values())[3:] if q.kind != q.VAR_POSITIONAL]
    wp = list(s.parameters.values())[3:]
    same = ([q.name for q in sp] == [q.name for q in wp] and all(a.default == b.default if a.default is not a.empty else b.default is b.empty
                                                                   for a, b in zip(sp, wp))
            and all(q.kind == (q.VAR_KEYWORD if a.kind == a.VAR_KEYWORD else q.KEYWORD_ONLY) for a, q in zip(sp, wp)))
    sig_ok += same
    if not same:
        sig_bad.append(f"{f.__name__}: {s}")
ok(not sig_bad and sig_ok >= 7, f"signatures = the sources' (names, defaults, keyword-only; *args dropped, **kw kept): {sig_bad}")
two = inspect.signature(getattr(M, "ab_zztest_two"))
ok(str(two) == "(ctx, t0, dur, *, title='', **kw)", f"a source with *args and **kw: {two}")
clp = inspect.signature(getattr(M, "ab_zztest_cl_panel")).parameters
ok(clp["img"].default is None and "src" in clp and clp["src"].default is None and clp["img"].kind == clp["img"].KEYWORD_ONLY,
   f"cl_panel's wrapper: img=None + src=None ({inspect.signature(getattr(M, 'ab_zztest_cl_panel'))})")
gone = inspect.signature(getattr(M, "ab_zztest_thing"))
ok(str(gone) == "(ctx, t0, dur, *, text, n=5, opts=None, **kw)", f"the gone pick's wrapper from its frozen sig: {gone}")
ok(M.cl_panel.__doc__ in getattr(M, "ab_zztest_cl_panel").__doc__ and "Comiclore's cl_panel, in this style's colours" in
   getattr(M, "ab_zztest_cl_panel").__doc__, "docstrings copied (+ where it comes from)")
ok("a made-up thing whose style is gone" in getattr(M, "ab_zztest_thing").__doc__, "the gone one's docstring from the recipe")
ok(getattr(M, "ab_zztest_label").__module__ == "user_style_ab_zztest", "wrapper __module__ = user_style_<id> (nothing borrowed)")
st = mod.STYLE
ok(all(k in st for k in ("name", "niche", "tagline", "description", "templates", "plan", "shot_len", "planner")) and st["formats"] == ["long"],
   "STYLE has the 8 keys + formats long")
# 2026-11-23 (Reaper Intelligence 1b): ONE density line - the style's own rate. style() carries INFO's int gap_s, and the planner's
# template list (plan_gemini._style_catalog) closes with it instead of the catalog's "15-25 s" (its header says the same rate)
from studio import plan_gemini as PG_                  # noqa: E402
st12 = RT.style("ab_zztest", "ZZ Test", dict(INFO, gap_s=12), PICKS)
stb = RT.style("ab_zztest", "ZZ Test", dict(INFO, gap_s=True), PICKS)
cat12 = PG_._style_catalog(dict(st12, id="ab_zztest", theme="ab_zztest", user=True))
cat0 = PG_._style_catalog(dict(st, id="ab_zztest", theme="ab_zztest", user=True))
cat3 = PG_._style_catalog(dict(st12, gap_s=3, id="ab_zztest", theme="ab_zztest", user=True))
ok("gap_s" not in st and st12.get("gap_s") == 12 and "gap_s" not in stb,
   "style(): INFO's int gap_s goes into the STYLE dict (none without one, never a bool)")
ok("- About one every 12 s (this style's own rate), where the narrator says" in cat12 and "15-25 s" not in cat12
   and cat12.count("About one every") == 1,
   "a builder style's template list closes with ITS rate - one density line, never the catalog's 15-25 s on top of it")
ok("- About one every 15-25 s, where the narrator says" in cat0 and "- About one every 15-25 s, where the narrator says" in cat3
   and cat12.replace("About one every 12 s (this style's own rate)", "About one every 15-25 s") == cat0,
   "no gap_s (or one outside 4-60 s): the catalog's line byte for byte as before")
pl = st["planner"]
ok(all(f'"type":"{x}"' in pl for x in want if x not in ("ab_zztest_thing", "ab_zztest_kicker")) and '"type":"item_card"' in pl,
   "the planner names every resolvable pick (item_card by its own name)")
ok("ab_zztest_thing" not in pl and "ab_zztest_kicker" not in pl, "never the gone pick nor a retired one")
ok(not re.search(r"[{}]", re.sub(r"\{\{|\}\}", "", pl)), "planner braces consistent (plan_gemini._braces(planner) == planner)")
ok(pl.index("- On the shot's own footage") < pl.index("ab_zztest_label") < pl.index("- Full-screen beats") < pl.index("ab_zztest_count"),
   "grouped: On the shot's own footage, then Full-screen beats")
if importlib.util.find_spec("studio.animtext"):        # WP3 present: its composer (checks, BUILDER.md) gives the same text
    from studio import animtext as AT
    ok(pl == AT.planner_text(INFO, [p for p in PICKS if src_of.get(p["w"]) is not None or p.get("keep_name")]),
       "the planner text equals animtext.planner_text (WP3)")
ok(M.THEMES["ab_zztest"]["background"] == "#0E0E14" and M.THEMES["ab_zztest"]["accent"] == "#FF2D55",
   "THEME accent = COLORS accent, background = INFO background (COLORS has no dark)")


# ================================================================================================ (7) call()
print("(7) call():")
os.makedirs(os.path.join(TMP, "pics"))
from PIL import Image                                  # noqa: E402
PIC = os.path.join(TMP, "pics", "zz_panel.jpg")
Image.new("RGB", (800, 1000), (40, 90, 160)).save(PIC, quality=85)
ctx = M.Ctx(os.path.join(TMP, "hf7"), theme="ab_zztest")
TH = M.THEMES["ab_zztest"]
rep = RT.report("ab_zztest")
cls_of = rep.get("classes", {})


def drew(fn_name, *a, **k):
    n0, j0 = len(ctx.els), len(ctx.js)
    r, out = out_of(getattr(M, fn_name), ctx, *a, **k)
    return ctx.els[n0:], ctx.js[j0:], out, r


els, js, out, _ = drew("ab_zztest_boom", 0, 3, text="x", boom=True)
ok(els == [] and js == [] and "skipped: RuntimeError: asked to fail - the shot keeps its footage" in out, f"rollback restores els / js: {out.strip()}")
ok(ctx.ab_failed and ctx.ab_failed[-1]["code"] == "error", "the failure is on ctx.ab_failed (code error)")
els, js, out, _ = drew("ab_zztest_meter", 0, 3, value="45%", label="share")
ok(len(els) == 1 and "<b>45</b>" in els[0] and "skipped" not in out, f'"45%" retried as 45: {els[:1]}')
els, js, out, _ = drew("ab_zztest_bignum", 0, 3, value="1,250", text="feet")
ok(len(els) >= 1 and "1,250" in "".join(els) and "skipped" not in out, 'ft_bignum "1,250" retried as 1250')
els, js, out, r = drew("ab_zztest_gauge_share", 0, 3, title="T", value=120)
ok(r is None and els == [] and "is no share of 0-100" in out, f"gauge_share 120 skipped with its print: {out.strip()}")
els, js, out, _ = drew("ab_zztest_gauge_share", 0, 3, title="T", value="45%")
ok(len(els) >= 1 and "skipped" not in out, 'gauge_share "45%" -> 45 draws')
els, js, out, _ = drew("ab_zztest_cl_panel", 0, 3, img="<panel>", src=PIC, caption="The origin")
ok(any("zz_panel.jpg" in e for e in els) and "its img '<panel>' is no file" in out, f"cl_panel img '<panel>' + a real src draws with img = src")
els, js, out, _ = drew("ab_zztest_label", 0, 3, text="Hi", sub="there", zzz_unknown=5)
ok(len(els) == 1 and "Hi" in els[0] and "skipped" not in out, "unknown keys dropped")
lab_cls = cls_of.get("ab_zztest_label", "")
ok(lab_cls and all(set(lab_cls.split()) <= set(c.split()) for _, c in roots("".join(els))), f"scope classes on every root ({lab_cls})")
ok("#FF2D55" in els[0] and "#3366FF" not in els[0].upper() and "#FF2D55" in "".join(js), "inline colours (HTML + GSAP) mapped to the main colour")
ok("#22DD99" in els[0], "a semantic colour (ZZ_MINT) never changes")
els, js, out, _ = drew("ab_zztest_label", 0, 3, "Positional")
ok(len(els) == 1 and "Positional" in els[0], "positional arguments reach the source by name")
els, js, out, _ = drew("ab_zztest_label", 0, 3, text="Dur key", dur=9, t0=4)
ok(len(els) == 1 and 'data-duration="3.000"' in els[0], "a template dict that repeats dur / t0 never raises (the shot's own times)")
els, js, out, _ = drew("ab_zztest_tag", 0, 3, word="kept")
tag_cls = cls_of.get("ab_zztest_tag", "")
ok(len(els) == 1 and "#3366FF" in els[0].upper() and tag_cls and tag_cls != lab_cls and all(set(tag_cls.split()) <= set(c.split())
                                                                                          for _, c in roots(els[0])),
   f"a keep pick unchanged (its own colours, its @own scope class {tag_cls})")
els, js, out, r = drew("ab_zztest_thing", 0, 3, text="x")
ok(r is None and els == [] and "its style is not on this PC any more - the shot keeps its footage" in out, "a gone source skips quietly")
els, js, out, _ = drew("ab_zztest_label", 0, 3, text="No pic", img="media:12", bg="<photo of a ship>")
ok(len(els) == 1, "media placeholders on a template that does not take them: dropped, drawn")
# review AB-RT-4: a planner's copied "<placeholder>" never reaches the screen
els, js, out, _ = drew("ab_zztest_label", 0, 3, text="Real words", sub="<the source, e.g. ROCKSTAR NEWSWIRE>")
ok(len(els) == 1 and "Real words" in els[0] and "ROCKSTAR" not in els[0].upper() and "is a placeholder, not a text - left out" in out,
   f"a placeholder in a parameter with a default: left out, drawn without it ({out.strip()[:90]})")
els, js, out, r = drew("ab_zztest_label", 0, 3, text="<what it is>", sub="ok")
ok(r is None and els == [] and "skipped: no text" in out and ctx.ab_failed[-1]["code"] == "missing",
   f"a placeholder in a required parameter: skipped (missing), the shot keeps its footage ({out.strip()[-70:]})")
els, js, out, _ = drew("ab_zztest_label", 0, 3, text="Fine", sub=["<a label>", "b"])
ok(len(els) == 1 and "&lt;a label" not in els[0] and "<a label>" not in els[0], "a placeholder inside a list value: that parameter left out")
els, js, out, _ = drew("ab_zztest_label", 0, 3, text="5 < 7 and 9 > 3")
ok(len(els) == 1 and "skipped" not in out and "placeholder" not in out, "'5 < 7 and 9 > 3' is no placeholder (drawn)")
# review AB-RT-3: inside plan_gemini._dry's throwaway Ctx (a yta_tpl_* temp folder) a skip raises - the plan checks see it
from studio import plan_gemini as PG                   # noqa: E402
DRY = tempfile.mkdtemp(prefix="yta_tpl_")
try:
    dctx = M.Ctx(os.path.join(DRY, "hf"), theme="ab_zztest")
    try:
        _r, dout = out_of(getattr(M, "ab_zztest_boom"), dctx, 0, 3, text="x", boom=True)
        raised = None
    except RuntimeError as e:
        raised, dout = e, ""
    ok(isinstance(raised, RuntimeError) and "asked to fail" in str(raised) and dctx.els == [] and dctx.js == [],
       "a dry-run Ctx: the source's own error is raised (its els / js rolled back)")
    ok(dctx.theme is M.THEMES["ab_zztest"] and dctx.accent == M.THEMES["ab_zztest"]["accent"], "  ctx.theme / accent restored after a dry raise")
    ok(RT._dry_run(dctx) and not RT._dry_run(ctx) and not RT._dry_run(M.Ctx(os.path.join(TMP, "yta_tpl_zz", "hf"), theme=None)),
       "_dry_run: only a yta_tpl_* folder in the temp folder (a render's projects/<slug>/hf never)")
    w_dry = {}
    for wn, kw_ in (("ab_zztest_boom", {"text": "x", "boom": True}), ("ab_zztest_boom", {"text": "x"}), ("ab_zztest_label", {"text": "<what it is>"}),
                    ("ab_zztest_gauge_share", {"title": "T", "value": 120}), ("ab_zztest_thing", {"text": "x"}),
                    ("ab_zztest_label", {"text": "Hello", "sub": "<copied>"})):
        w_dry[(wn, json.dumps(kw_))] = out_of(PG._dry, getattr(M, wn), "ab_zztest", kw_, footage=False)
    got = [v[0] for v in w_dry.values()]
    ok(got[0] == "RuntimeError: asked to fail" and got[1] is None and got[2] == "ValueError: no text"
       and got[3] == "ValueError: its value 120 is no share of 0-100" and got[4] == "LookupError: its style is not on this PC any more"
       and got[5] is None and not any(v[1] for v in w_dry.values()),
       f"plan_gemini._dry on a wrapper reports what would not draw, as for its source (review._device_row refuses it), quietly: {got}")
finally:
    shutil.rmtree(DRY, ignore_errors=True)
# review AB-RT-1: the copied docstrings lose their "media:<shot id>" notes; a hand pick / a legacy media: line is never in the planner
d1, d2 = RT._no_media_doc(M.ft_polaroids.__doc__), RT._no_media_doc(M.gh_pip.__doc__)
ok("media:" not in d1 and "imgs [img, ...] + captions [text, ...]" in d1 and "media:" not in d2 and '"prev"' in d2 and "or a clip path" in d2,
   f"_no_media_doc: ft_polaroids / gh_pip notes out, the rest kept ({d2[d2.find('bed ='):d2.find('bed =') + 90]!r})")
ok("(library/gta6/pack/media: single takes" in RT._no_media_doc("an atlas card (library/gta6/pack/media: single takes from shots.json)"),
   "  a path that ends in media: is no shot reference (kept)")
PP = pick("flighttest:ft_polaroids", "ft_polaroids", "flighttest", "studio.motion_flighttest", "ab_zzpol_ft_polaroids", "full", {"captions": ["a"]},
          hand=["imgs"], label="Polaroids", style_name="Flight Test")
PL2 = dict(PICKS[0], w="ab_zzpol_label", line='{{"type":"ab_zzpol_label","img_a":"media:<shot id>"}} a legacy line')
PB = dict(PICKS[6], w="ab_zzpol_bignum", line='{{"type":"ab_zzpol_bignum"}} a number')
RT.theme("ab_zzpol", [PP, PL2, PB], COLORS)
wp = {f.__name__: f for f in RT.templates("ab_zzpol", [PP, PL2, PB])}
stp = RT.style("ab_zzpol", "ZZ Pol", INFO, [PP, PL2, PB])
ok("media:" not in (wp["ab_zzpol_ft_polaroids"].__doc__ or "") and "Flight Test's ft_polaroids" in wp["ab_zzpol_ft_polaroids"].__doc__,
   "the wrapper's docstring (what _style_catalog shows the planners) has no media:<shot id> note")
ok("ab_zzpol_ft_polaroids" not in stp["planner"] and "ab_zzpol_label" not in stp["planner"] and "ab_zzpol_bignum" in stp["planner"]
   and "Polaroids" in stp["templates"],
   "a hand pick and a legacy line asking for media:<shot id> are not in the planner (the pick stays in the style's templates)")
if importlib.util.find_spec("studio.animtext"):
    from studio import animtext as AT
    ok(stp["planner"] == AT.planner_text(INFO, [PP, PL2, PB]), "  animtext.planner_text leaves them out the same way")
c7 = M.Ctx(os.path.join(TMP, "hf7p"), theme="ab_zztest")
r, out = out_of(RT.call, "ab_zzpol", "ab_zzpol_ft_polaroids", c7, 0, 3, (), {"captions": ["a"], "items": [["media:7", "x"]]})
ok(r is None and c7.els == [] and "no pictures (items / imgs)" in out and c7.ab_failed[-1]["code"] == "missing",
   f"ft_polaroids with no picture file: skipped, never a lone blurred backdrop ({out.strip()[-80:]})")
r, out = out_of(RT.call, "ab_zzpol", "ab_zzpol_ft_polaroids", c7, 0, 3, (), {"imgs": [PIC, PIC], "captions": ["a", "b"]})
ok(len(c7.els) == 1 and "ftpol" in c7.els[0] and "skipped" not in out, "  with real picture files (a hand plan): drawn")
RT.forget("ab_zzpol")
r = RT.call("ab_zztest", "ab_zztest_nope", ctx, 0, 3, (), {})
ok(r is None, "an unknown wrapper name -> None (never raises)")
r = RT.call("ab_zztest", "ab_zztest_label", object(), 0, 3, (), {"text": "x"})
ok(r is None, "a broken ctx -> None (never raises)")
ok(ctx.theme is TH and ctx.accent == TH["accent"], "ctx.theme / ctx.accent restored after every call")


# ================================================================================================ (8) THEME
print("(8) THEME:")
css = TH["css"]
ok(len(css) > 2000 and css.count("{") == css.count("}") and ".ab0 " in css, f"css computes after register ({len(css) // 1024} KB, balanced)")
ok(not dict.__contains__(TH, "css") and TH._spec.joined() is TH._spec.joined(),
   "with a gone source the join stays lazy (a source registered later is picked up) but is built once")
ok(".clip.media" not in css and "html," not in css and "html{" not in css and ".vig{" not in css, "page-global rules out")
k_src = [s["cls"] for s in rep["sources"] if s["theme"] == "zz_abtest_src" and not s["own"]][0]
ok(f".{k_src}{{--zzv:12px}}" in css, f"a source's :root custom property kept on its scope class (.{k_src}{{--zzv:12px}})")
ins_copy = css[css.find(".ipol{"):] if ".ipol{" in css else ""
ok(bool(ins_copy) and not re.search(r"\.ab\d+ \.ipol\{", css), "item_card's insolite copy present and unscoped")
ok(".ifb{position:absolute;background:#FF2D55" in css and "#FFE14D" not in ins_copy.upper(), "  and recoloured (its yellow -> the main colour)")
ok(css.find(".ipol{") > max(m.start() for m in re.finditer(r"\.ab\d+ ", css)), "  after the scoped blocks (wins over hf_build's borrowed original)")
k_two = [s["cls"] for s in rep["sources"] if s["theme"] == "zz_abtest_two"][0]
ok(f"font-family:'ZZF_{k_two}'" in css and ("ZZF_" + k_two, "OpenSans.ttf", "400") in TH["faces"] and ("ZZF", "Inter.ttf", "400") in TH["faces"],
   f"a synthetic alias clash renamed for the later source (ZZF -> ZZF_{k_two})")
els, js, out, _ = drew("ab_zztest_twocard", 0, 3, title="Card")
ok(len(els) == 1 and f"'ZZF_{k_two}'" in els[0], "  and in what its calls emit")
ok(("GCS", "Figtree-800.ttf", "800") in TH["faces"] and ("GCS", "Figtree-900.ttf", "900") in TH["faces"], "faces: whole tuples (3 GCS weights)")


class _Boom(dict):
    def __getitem__(self, k):
        if k == "css":
            raise RuntimeError("made-up broken style sheet")
        return dict.__getitem__(self, k)


M.THEMES["zz_abtest_raise"] = _Boom(accent="#123456", hl_h="100%", css="x")
try:
    pr = pick("zz_abtest_raise:zz_abtest_src_label", "zz_abtest_src_label", "zz_abtest_raise", "user:zz_abtest_src", "ab_zzraise_label", "over",
              {"text": "x"})
    pl2 = pick("zz_abtest_src:zz_abtest_src_meter", "zz_abtest_src_meter", "zz_abtest_src", "user:zz_abtest_src", "ab_zzraise_meter", "over",
               {"value": 3})
    th2 = RT.theme("ab_zzraise", [pr, pl2], COLORS)
    c2, out = out_of(lambda: th2["css"])
    ok("zz_abtest_raise: its style sheet could not be read - its animations are left out" in out and ".zzmeter" in c2,
       "a source whose CSS raises is skipped (printed), the others joined")
    ok(not dict.__contains__(th2, "css"), "  an incomplete join is not cached as a real key")
    c3 = M.Ctx(os.path.join(TMP, "hf8"), theme=None)
    r, out = out_of(RT.call, "ab_zzraise", "ab_zzraise_label", c3, 0, 3, (), {"text": "x"})
    ok(r is None and c3.els == [] and "its style is not on this PC any more" in out, "  and its pick returns None (never unstyled)")
    r, out = out_of(RT.call, "ab_zzraise", "ab_zzraise_meter", c3, 0, 3, (), {"value": 3})
    ok(len(c3.els) == 1, "  the other pick still draws")
finally:
    M.THEMES.pop("zz_abtest_raise", None)
    RT.forget("ab_zzraise")
os.environ["YTA_AB_NOSCOPE"] = "1"
th3 = RT.theme("ab_zznoscope", [PICKS[0]], COLORS)
c4 = th3["css"]
os.environ.pop("YTA_AB_NOSCOPE", None)
ok(".ab0 " not in c4 and ":root{--zzv:12px}" in c4 and ".clip.media" not in c4 and ".zzlab{" in c4,
   "kill switch YTA_AB_NOSCOPE=1: the plain join, globals out, custom properties kept")
RT.forget("ab_zznoscope")
th4 = RT.theme("ab_zzlook", [PICKS[6]], COLORS, look="flighttest")
ok(".clip.media" in th4["css"] and ".vig{" in th4["css"], "a chosen footage look keeps its page-global rules")
RT.forget("ab_zzlook")
th5 = RT.theme("ab_zzorig", [PICKS[5]], {"preset": "original", "accent": "#FF7A45"})
ok("#FF7A45" in th5["css"] and ".ab0 .gcwash" in th5["css"] and "#FF2D55" not in th5["css"], "preset original: every colour its own")
ok(dict.__contains__(th5, "css") and dict.__contains__(th5, "faces"), "a complete join -> real keys (computed once)")
th7 = RT.theme("ab_zzfonts", [PICKS[6]], COLORS, None, "gta6")
fc = th7["css"]
ok("font-family:'GCN'" in fc and "'FTC'" not in fc and ("GCN", "Unbounded-900.ttf", "900") in th7["faces"]
   and not any(f[0] in ("GCN", "GCS", "GCI") and not f[1].startswith(("Figtree", "Unbounded", "Fraunces")) for f in th7["faces"]),
   "GTA 6 fonts (C1): Flight Test's faces -> GCN / GCS in its CSS, the GTA faces added, never another file under a GTA alias")
RT.forget("ab_zzfonts")
th6 = RT.theme("ab_zzacc", [PICKS[5]], {"preset": "original", "accent": None, "accent2": None, "light": None, "dark": None})
RT.style("ab_zzacc", "ZZ Acc", dict(INFO, accent="#FF7A45"), [PICKS[5]])
ok(th6["accent"] == "#FF7A45", "COLORS without an accent -> INFO's (the dominant source's) accent")
RT.forget("ab_zzacc")
RT.forget("ab_zzorig")


# ================================================================================================ (9) hf_build on a synthetic project
print("(9) hf_build.build on a synthetic project:")
from studio import hf_build                            # noqa: E402
SLUG = "zz_ab_build"
PD = os.path.join(TMP, "projects", SLUG)
os.makedirs(os.path.join(PD, "media"))
ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)   # noqa: E731
SH = [("ab_zztest_label", {"text": "Made-up label", "sub": "made up"}), ("ab_zztest_count", {"n": 12, "word": "changes"}),
      ("ab_zztest_bignum", {"value": 2400, "text": "feet lower"}), ("ab_zztest_cl_panel", {"img": "<panel>", "caption": "Origin"}),
      ("ab_zztest_gauge_share", {"title": "Share", "value": 45}), ("item_card", {"caption": "A made-up thing"}),
      ("ab_zztest_boom", {"text": "boom", "boom": True}), ("ab_zztest_thing", {"text": "gone"}), ("ab_zztest_kicker", {"text": "MAY 17"})]
total = 3.0 * len(SH)
wav = os.path.join(PD, "voice.wav")
try:
    ff("-f", "lavfi", "-t", f"{total + 1:.1f}", "-i", "anullsrc=r=48000:cl=mono", wav)
    ff("-f", "lavfi", "-t", "4", "-i", "testsrc2=s=1280x720:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
       os.path.join(PD, "media", "shot_4.mp4"))
    for i in range(1, len(SH) + 1):
        if i != 4:
            Image.new("RGB", (1920, 1080), (30 + 20 * i, 60, 90)).save(os.path.join(PD, "media", f"shot_{i}.jpg"), quality=80)
    words = [{"w": x, "s": round(k * 0.5, 2), "e": round(k * 0.5 + 0.4, 2)} for k, x in enumerate(("made up words for a made up test " * 6).split())]
    w(os.path.join(PD, "words.json"), {"duration": total, "audio": wav, "words": words})
    shots, srcs = [], {}
    for i, (typ, tp) in enumerate(SH, 1):
        vid = i == 4
        shots.append({"id": i, "start": 3.0 * (i - 1), "kind": "video" if vid else "image", "queries": ["x"], "must_show": "x", "overlays": [],
                      "template": {"type": typ, **tp}})
        srcs[str(i)] = {"platform": "youtube", "title": "t", "file": os.path.join(PD, "media", f"shot_{i}.{'mp4' if vid else 'jpg'}"),
                        "kind": "video" if vid else "image", "from": 0, "to": 4}   # absolute: hf_build resolves template media
        #                                                                          against the repo, the project is in the temp folder
    w(os.path.join(PD, "plan.json"), {"subject": "made up", "motion": True, "theme": "ab_zztest", "style": "ab_zztest", "cuts_only": True,
                                      "burns": 0, "wipes": 0, "glitch": False, "icons": False, "captions": False, "shots": shots})
    w(os.path.join(PD, "sources.json"), srcs)
    os.chdir(TMP)
    os.environ["YTA_NO_AUTO_SFX"] = "1"
    try:
        _, blog = out_of(hf_build.build, SLUG)
    finally:
        os.chdir(ROOT)
        os.environ.pop("YTA_NO_AUTO_SFX", None)
    page = open(os.path.join(PD, "hf", "index.html"), encoding="utf-8").read()
    head = page.split("</style>")[0]
    ok("</html>" in page, "the build completes (a failing shot and a gone source never fail it)")
    for wn, sel in (("ab_zztest_label", ".zzlab"), ("ab_zztest_count", ".gcwash"), ("ab_zztest_bignum", ".ftbig"),
                    ("ab_zztest_cl_panel", ".clcard"), ("ab_zztest_gauge_share", ".cigauge"), ("ab_zztest_kicker", ".ftkick")):
        k = cls_of.get(wn, "").split()[-1] if cls_of.get(wn) else "?"
        ok(re.search(r'class="[^"]*\b' + k + r'\b', page) is not None and f".{k} {sel}" in head, f"{wn}: its class {k} on the page + its scoped CSS ({sel})")
    ok(".clip.media{" not in page and ".clip.media," not in page, "no .clip.media{ rule (Flight Test's footage grade stays out)")
    ok("radial-gradient(ellipse 80% 75% at 50% 48%" not in head, "Flight Test's .vig restyle stays out")
    ok('id="s7" class="clip media"' in page and "[animbuilder] Boom skipped: RuntimeError: asked to fail - the shot keeps its footage" in blog,
       "the failing shot keeps its footage and prints [animbuilder] ... skipped")
    ok('id="s8" class="clip media"' in page and "its style is not on this PC any more" in blog, "the gone source's shot keeps its footage")
    ok('class="ipol"' in page and ".ipol{" in head, "item_card drawn under its own name, its CSS (the copy) on the page")
    ok(re.search(r'class="clcard[^>]*>\s*<video[^>]*src="media/mm\d+_shot_4\.mp4"', page) is not None,
       "cl_panel on a video shot: img '<panel>' dropped, the shot's own clip (src) drawn in the card")
    ok("#3366FF" not in page.upper().split("</STYLE>")[1] and "#FF2D55" in page, "inline colours of the made-up source mapped on the page")
    ok(head.count(".ipol{") >= 2 and head.rfind(".ipol{") > max(m.start() for m in re.finditer(r"\.ab\d+ ", head)),
       "the insolite copy after the scoped blocks, hf_build's borrowed original before them")
except Exception as e:                                 # noqa: BLE001
    ok(False, f"hf_build test: {type(e).__name__}: {e}")


# ================================================================================================ (10) sample() + live_page() + demo()
print("(10) sample() + live_page() + demo():")
st = RT.stock()
ok(all(os.path.isfile(p) and os.path.getsize(p) > 1000 for p in st.values()) and os.path.dirname(st["clip_a"]) == RT.STOCK,
   "stock(): clip_a / clip_b / still_a / still_b in STOCK")
dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "json", st["clip_a"]],
                     capture_output=True, text=True).stdout
try:
    pj = json.loads(dur)
    ok(abs(float(pj["format"]["duration"]) - RT.STOCK_LEN) < 0.3 and pj["streams"][0]["width"] == 1920, f"  8 s 1080p ({pj['format']['duration']})")
except Exception:                                      # noqa: BLE001
    ok(False, f"  ffprobe of clip_a: {dur[:200]}")
m1 = os.path.getmtime(st["clip_a"])
ok(RT.stock() == st and os.path.getmtime(st["clip_a"]) == m1, "  made once (the second call reuses them)")
(ctxs, tot, slots), out = out_of(RT.sample, os.path.join(TMP, "hfs"), "ab_zztest")
active = [p["w"] for p in PICKS]
ok([s["w"] for s in slots] == active and "ab_zztest_kicker" not in [s["w"] for s in slots], "sample(): a slot per active pick (never a retired one)")
ok(abs(tot - sum(4.5 if p["layout"] == "full" else 3.5 for p in PICKS)) < 0.01, f"  slots 3.5 s on the footage / 4.5 s full screen ({tot} s)")
bad = {s["w"]: s["failed"] for s in slots if s["failed"]}
ok(bad == {"ab_zztest_boom": "error", "ab_zztest_thing": "source_gone"}, f"  failed slots carry their code: {bad}")
ok(not os.listdir(os.path.join(TMP, "hfs", "media")) or not any(f.startswith(("clip_", "still_")) for f in os.listdir(os.path.join(TMP, "hfs", "media"))),
   "  the stock files are never copied by sample()")
ok('src="media/clip_a.mp4"' in "".join(ctxs.els), "  the footage is the stock clip (media/clip_a.mp4)")
ok('<div class="zzpic"><img src="media/still_a.jpg"/>pic</div>' in "".join(ctxs.els), '  a "<still>" marker in the sample -> the stock still')
LIVE_DIR = os.path.join(RT.LIVE, "0123456789ab")
lp = [PICKS[0], PICKS[5], PICKS[9], PICKS[2]]
res, out = out_of(RT.live_page, LIVE_DIR, lp, {"preset": "gta6", "accent": "#FF4D6D", "accent2": "#3DF2C4", "light": "#FFF3D6", "dark": "#081036"})
idx = os.path.join(LIVE_DIR, "index.html")
html = open(idx, encoding="utf-8").read() if os.path.isfile(idx) else ""
ok('<script src="vendor/gsap.min.js"></script>' in html and '<script src="vendor/hfrt.js"></script>' in html, "live_page: vendor script tags")
ok("cdn.jsdelivr" not in html and not re.search(r'(src|href)\s*=\s*"https?://', html) and "url(http" not in html, "  no CDN, no outside URL")
ok("url('fonts/" in html and not os.path.isdir(os.path.join(LIVE_DIR, "fonts")), "  fonts referenced (fonts/<file>, served by the API), never copied")
chk = subprocess.run(["node", "-e", "const h=require('fs').readFileSync(0,'utf8');const m=[...h.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)];"
                      "if(!m.length)process.exit(3);for(const s of m){new Function(s[1])}"], input=html, capture_output=True, text=True)
ok(chk.returncode == 0, f"  node new Function() passes over every <script> {chk.stderr[-200:]}")
ok([s["key"] for s in res.get("slots", [])] == [p["key"] for p in lp] and all(set(s) == {"key", "name", "t0", "dur"} for s in res["slots"]),
   f"  a slot per pick {res.get('slots')}")
ok(res.get("failed") == [{"key": PICKS[2]["key"], "code": "error"}], f"  failed for the forced failure: {res.get('failed')}")
ok(abs(res.get("total", 0) - 3.5 - 4.5 - 4.5 - 3.5) < 0.01, f"  total {res.get('total')}")
play = os.path.join(LIVE_DIR, "play.html")
ptxt = open(play, encoding="utf-8").read() if os.path.isfile(play) else ""
ok("/api/animbuilder/player.js" in ptxt and 'src="index.html"' in ptxt and "<hyperframes-player" in ptxt, "  play.html beside it (the full-window player)")
ok(not any(k.startswith("__live__") for k in RT._SPECS), "  its registry entry is dropped again")
ok("#FF4D6D" in html and ".ipol{" in html and 'class="ipol"' in html, "  the GTA 6 colours + item_card in its card look")
for k in range(14):                                    # newest LIVE_KEEP kept
    d = os.path.join(RT.LIVE, f"{k:012x}")
    os.makedirs(d, exist_ok=True)
    os.utime(d, (time.time() - 1000 + k, time.time() - 1000 + k))
out_of(RT.live_page, LIVE_DIR, [PICKS[0]], COLORS)
left = [d for d in os.listdir(RT.LIVE) if re.fullmatch(r"[0-9a-f]{12}", d)]
ok(len(left) == RT.LIVE_KEEP and "0123456789ab" in left, f"  the newest {RT.LIVE_KEEP} live pages kept ({len(left)})")
HFD = os.path.join(TMP, "hfdemo")
_, out = out_of(mod.demo, HFD)
dp = open(os.path.join(HFD, "index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(HFD, "index.html")) else ""
media = sorted(os.listdir(os.path.join(HFD, "media"))) if os.path.isdir(os.path.join(HFD, "media")) else []
ok(bool(dp) and "clip_a.mp4" in media and "still_a.jpg" in media, f"demo(): hf/index.html + the stock files it uses copied ({media})")
ok(dp.count('data-composition-id="main"') == 1 and "ab_zztest_label" not in dp and ".ab0 " in dp and 'class="ipol' in dp,
   "  the SHOW animations on one page with the joined CSS")
chk = subprocess.run(["node", "-e", "const h=require('fs').readFileSync(0,'utf8');const m=[...h.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)];"
                      "for(const s of m){new Function(s[1])}"], input=dp, capture_output=True, text=True)
ok(chk.returncode == 0, "  its timeline JS parses (app.reaper preview's check)")


# ================================================================================================ the end
AFTER = _listing()
ok(AFTER == BEFORE, "the real user_styles/ is unchanged")
os.chdir(ROOT)
shutil.rmtree(TMP, ignore_errors=True)
ok(not os.path.isdir(TMP), "temp folder removed")
if FAILED:
    print(f"\nFAILED {len(FAILED)} of {N[0]} checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
print(f"\nALL OK ({N[0]} checks)")
