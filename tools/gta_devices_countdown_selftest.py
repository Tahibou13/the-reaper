"""Sunset Countdown's and Neon Atlas's new devices (2026-11-08, from the study of 6 winning GTA 6 videos - research/gta_anim_study_1108
REPORT.md #5, #10 and #7 on the owner's PC): gta_countdown_deck (the whole list in one shot: the hook's deck flip / the recap grid / an
icon line), gta_countdown_cta (a wordless like / subscribe click, held up to 6 s) and gta_atlas_radar (the police search area on our
drawn radar or our Leonida map, recoloured from an older game's palette, docking into the minimap corner). The checks: the params
(exactly the spec's; a bad / missing optional value falls back; a bad required one draws nothing and says why), the planner texts (each
listed once in its pack, str.format() survives), the old templates of both packs unchanged (the same page code as the version before
the devices, 9b167b3 - never HEAD, which already holds them), and real small pages built by hf_build in a scratch project
(projects/_gta_dev_countdown_test, removed at the end): the steps on their words, the deck's pictures from the entry shots (also from a
render part; in the first 7 s only moments with no violence), the CTA's hold and language, the radar's dock and its game tag frame.
   python tools/gta_devices_countdown_selftest.py"""
import contextlib, importlib.util, inspect, io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import styles as S, plan_gemini as PG                  # noqa: E402
from studio import motion as M, gtakit as K, hf_build                # noqa: E402

CD = sys.modules[M.gta_countdown_deck.__module__]
AT = sys.modules[M.gta_atlas_radar.__module__]
SLUG = "_gta_dev_countdown_test"
HD = os.path.join(ROOT, "projects", SLUG)
TMP = tempfile.mkdtemp(prefix="gta_dev_cd_")


def sig(fn):
    return [(k, None if p.default is p.empty else p.default) for k, p in inspect.signature(fn).parameters.items()]


def quiet(fn, *a, **kw):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **kw)
    return r, out.getvalue()


def jsok(page):
    """the page's timeline script compiles (node), as app.reaper preview checks it"""
    scripts = re.findall(r"<script>([\s\S]*?)</script>", page)
    r = subprocess.run(["node", "-e", "const s=JSON.parse(require('fs').readFileSync(0,'utf8'));for(const x of s){new Function(x)}"],
                       input=json.dumps(scripts), capture_output=True, text=True)
    return bool(scripts) and r.returncode == 0


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def base_rev():
    """the commit the 2026-11-08 devices were built on (the code before them - never HEAD: once they are committed HEAD IS them):
    9b167b3, else the branch's merge-base with origin/main"""
    if subprocess.run(["git", "cat-file", "-e", "9b167b3^{commit}"], cwd=ROOT, capture_output=True).returncode == 0:
        return "9b167b3"
    mb = subprocess.run(["git", "merge-base", "HEAD", "origin/main"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return mb[:12] or "HEAD"


_n = [0]


def ctx_for(theme, words=None, lang=None, job=None):
    """a throwaway page (its own folder; words.json beside it when given: the template reads the voice-over from there; job = the
    request's job.json options)"""
    _n[0] += 1
    d = os.path.join(TMP, f"p{_n[0]}")
    os.makedirs(d)
    if words is not None:
        json.dump({"duration": 30, **({"language": lang} if lang else {}), "words": [{"w": w, "s": s, "e": s + 0.3} for w, s in words]},
                  open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    if job is not None:
        json.dump({"status": "running", "options": job}, open(os.path.join(d, "job.json"), "w", encoding="utf-8"))
    return M.Ctx(os.path.join(d, "hf"), theme=theme)


def build(ctx, fn, *a, **kw):
    """call a template on a throwaway page -> (page html, what it printed, the frame it declared)"""
    K.begin(ctx)
    n0 = len(ctx.els)
    _r, out = quiet(fn, ctx, *a, **kw)
    return M.page(ctx, 12.0), out, getattr(ctx, "_gk_frame", None), len(ctx.els) - n0


def times_of(page, sel):
    """the start times of the timeline tweens on sel (a class string as written in the template)"""
    return [float(x) for x in re.findall(re.escape(sel) + r'[^;]*?\},(\d+\.\d+)\);', page)]


try:
    # ---- test footage (no network): coloured test clips + a still
    MED = os.path.join(TMP, "media")
    os.makedirs(MED)
    for i in range(1, 4):
        ff("-f", "lavfi", "-t", "4", "-i", "testsrc2=s=1920x1080:r=30", "-vf", f"hue=h={i * 70}", "-c:v", "libx264", "-preset", "ultrafast",
           "-pix_fmt", "yuv420p", os.path.join(MED, f"c{i}.mp4"))
    from PIL import Image
    Image.new("RGB", (1920, 1080), (30, 90, 160)).save(os.path.join(MED, "still.jpg"), quality=90)
    C1, C2, C3, STILL = (os.path.join(MED, f) for f in ("c1.mp4", "c2.mp4", "c3.mp4", "still.jpg"))

    # ================================================================================================ 1. PARAMS + PLANNER TEXTS
    print("the three templates, their params, the planner texts:")
    ok(sig(M.gta_countdown_deck) == [("ctx", None), ("t0", None), ("dur", None), ("items", None), ("mode", "deck"), ("n", None), ("title", ""),
                                     ("top", 3), ("stamp", ""), ("icons", ()), ("imgs", "entries"), ("bg", None)],
       "gta_countdown_deck(ctx, t0, dur, items, mode='deck', n=None, title='', top=3, stamp='', icons=(), imgs='entries', bg=None) - "
       "items required (the spec)")
    ok(sig(M.gta_countdown_cta) == [("ctx", None), ("t0", None), ("dur", None), ("kind", "micro"), ("pos", "bottom"), ("at_word", ""),
                                    ("hold", True)] and getattr(M.gta_countdown_cta, "hold_max", None) == 6.0,
       "gta_countdown_cta(ctx, t0, dur, kind='micro', pos='bottom', at_word='', hold=True), hold_max 6 s (the spec)")
    ok(sig(M.gta_atlas_radar) == [("ctx", None), ("t0", None), ("dur", None), ("mode", "radar"), ("cops", ()), ("zone", None), ("escape", ()),
                                  ("pins", ()), ("steps", ()), ("dock", True), ("view", "vice_city"),
                                  ("label", "RECREATION · NOT REAL GAMEPLAY"), ("bg", None)],
       "gta_atlas_radar(ctx, t0, dur, mode='radar', cops=(), zone=None, escape=(), pins=(), steps=(), dock=True, view='vice_city', "
       "label='RECREATION · NOT REAL GAMEPLAY', bg=None) (the spec)")
    for sid, mod, names in (("gta_countdown", CD, ("gta_countdown_deck", "gta_countdown_cta")), ("gta_atlas", AT, ("gta_atlas_radar",))):
        own = mod.STYLE["planner"]
        st = S.get(sid)
        try:
            own.format(); st["planner"].format()
            fmt = True
        except (KeyError, IndexError, ValueError):
            fmt = False
        ok(fmt, f"{sid}: its planner text (and the catalog's, with the borrowed devices) survives str.format()")
        for n in names:
            ok(own.count(n) == 1 and st["planner"].count(n) >= 1, f"{sid}: {n} is listed once in its own planner text")
            ok(re.search(r'\{\{"type":"' + n + r'"', own) is not None, f"  {n}: its line gives the JSON (doubled braces)")
            ok(getattr(M, n) in mod.TEMPLATES and PG._style_tpl(st, n), f"  {n}: in TEMPLATES, a real template of the style for the planner")
        ok(len(mod.STYLE["templates"]) >= len(mod.TEMPLATES) - 1, f"{sid}: the catalog card lists the new devices too")
    ok(K.frame_of("gta_countdown_deck")["kind"] == K.CARD and K.frame_of("gta_countdown_cta")["kind"] == K.OVER
       and K.frame_of("gta_atlas_radar")["kind"] == K.CARD, "the game-tag table already knew them (deck card, cta overlay, radar card)")

    print("gta_countdown_deck - bad / missing values never break a render:")
    ITEMS = ["two leads, not three", "the state of leonida", "the leonida keys", "the grassrivers", "ambrosia on the signs"]
    for bad in ([], None, "", [None, "", "  "], 7, {"a": 1}):
        page, out, fr, n_el = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, bad, bg=C1)
        ok(n_el == 0 and "nothing drawn" in out and "gcdk" not in page.split("</style>")[1], f"items {bad!r}: nothing drawn, it says why")
    page, out, fr, n_el = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, "first | second | third", bg=C1)
    ok(page.count('class="gcdkc ') == 3 and jsok(page), "items as one string with | between them: 3 cards")
    page, out, fr, n_el = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, ITEMS + [None, 5], mode="warp", n="abc", top="x",
                                stamp=123, icons="car", imgs=12, bg="nope.mp4")
    ok(page.count('class="gcdkc ') == 6 and "NUMBER 06" in page and jsok(page) and fr["kind"] == K.CARD,
       "mode / n / top / stamp / icons / imgs / bg nonsense: a deck of 6 (n = the item count), the stage without footage, a card")
    ok(page.count(' dg c') == 3, "  top falls back to 3 (the last 3 in red)")
    page, *_ = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, ITEMS, n=15, top=False)
    ok("NUMBER 15" in page and "NUMBER 11" in page and " dg " not in page, "n=15 with 5 titles: the cards count down from 15 (a teaser); top false: none red")
    page, *_ = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, [f"item {k}" for k in range(30)], mode="grid", stamp="gone in gta 6")
    ok(page.count('class="gcdkgi"') == 20 and "GONE IN GTA 6" in page and jsok(page), "30 titles: capped at 20 (a 5 x 4 grid), the stamp on every card")
    page, *_ = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, ITEMS, mode="grid", stamp="confirmed")
    ok('gcdks ok' in page, "  a proof word as the stamp takes its proof colour (CONFIRMED = mint)")
    page, out, fr, n_el = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, ["only one"], mode="line", icons=["bogus"])
    ok(page.count('class="gcdli') == 1 and jsok(page) and fr["kind"] == K.OVER, "line mode with 1 item and an unknown glyph: its number, an overlay (tag stays)")
    page, *_ = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 8.0, 4.0, ITEMS, mode="deck", imgs=[C1, STILL, "missing.jpg", None])
    ok(page.count('class="gcdkp"') == 2 and re.search(r'src="media/gcst\d+_c1\.jpg"', page) is not None,
       "imgs as a list: a still of each video, the picture itself, nothing for a missing file")
    page, out, *_ = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, ITEMS, mode="deck", imgs=[C1, STILL])
    ok(page.count('class="gcdkp"') == 0 and "first 7 s" in out and "not a shot of this video" in out,
       "  the same list in the first 7 s: no picture whose violence nobody read (the cards keep their titles), and it says why")
    # (2026-11-17, review fixes) a file gtakit.pack_vf framed for an official moment (out=: a demo() reel's own cut, gtakit.pack_cut) is
    # read by that moment like a shot of the video: the preview's hook deck had lost all 15 pictures ("not a shot of this video")
    _pc = {K._cut_key(C2): {"gta6": "trailer2:13.7"}, K._cut_key(C3): {"gta6": "trailer2:108.0"}}   # no violence / a pistol aimed
    K.PACK_CUTS.update(_pc)
    try:
        page, out, *_ = build(ctx_for("gta_countdown"), M.gta_countdown_deck, 1.0, 4.0, ITEMS, mode="deck", imgs=[C1, C2, C3])
    finally:
        for _k in _pc:
            K.PACK_CUTS.pop(_k, None)
    ok(page.count('class="gcdkp"') == 1 and "a violent moment" in out and "not a shot of this video" in out,
       "  ...a clip pack_vf framed for an official moment (a demo reel's own cut): its picture when that moment has no violence, none "
       "for a violent one")

    print("gta_countdown_deck - on the words:")
    WD = [("these", 3.0), ("are", 3.2), ("the", 3.4), ("fifteen", 3.6), ("things", 3.9), ("first", 4.4), ("two", 5.0), ("leads", 5.2),
          ("then", 5.6), ("the", 6.1), ("leonida", 6.4), ("keys", 6.7)]
    page, *_ = build(ctx_for("gta_countdown", WD), M.gta_countdown_deck, 3.0, 4.0, ITEMS, n=15, title="15 things")
    tb = times_of(page, ' .gcdkbig b",{opacity:0')
    ok(tb and abs(tb[0] - (3.6 - 0.08)) < 0.011, f"deck: the list size lands on its spoken number ('fifteen' at 3.6 s: {tb})")
    page, *_ = build(ctx_for("gta_countdown", WD), M.gta_countdown_deck, 4.6, 3.0, ["two leads", "the keys", "the coast"], mode="line",
                     icons=["heart", "boat", "map"])
    ti = [times_of(page, f' .gcdli.i{k}"')[0] for k in range(3)]
    ok(abs(ti[0] - 5.0) < 0.011 and abs(ti[1] - 6.7) < 0.011 and 5.0 < ti[2] <= 4.6 + 3.0 - 0.45,
       f"line: each icon pops on its entry's words ('two' 5.0, 'keys' 6.7), one not said comes after ({ti})")

    print("gta_countdown_cta - values, words, language:")
    page, out, fr, n_el = build(ctx_for("gta_countdown"), M.gta_countdown_cta, 1.0, 2.05, kind="warp", pos="sideways", at_word=123, hold="maybe")
    ok(n_el == 1 and 'class="gcxp lk"' in page and 'class="gcxp sb"' not in page and "top:842px" in page and jsok(page),
       "kind / pos / at_word / hold nonsense: the micro like at the bottom")
    page, *_ = build(ctx_for("gta_countdown"), M.gta_countdown_cta, 1.0, 4.05, kind="full", pos="top")
    ok('class="gcxp sb"' in page and 'class="gcxbl"' in page and "top:46px" in page and ">SUBSCRIBE<" in page and ">LIKE<" in page and jsok(page),
       "full at the top: like + subscribe + bell (English without a voice-over)")
    page, *_ = build(ctx_for("gta_countdown", [("abonne", 2.0)], lang="fr"), M.gta_countdown_cta, 1.0, 4.05, kind="full")
    ok("J&#x27;AIME" in page and "S&#x27;ABONNER" in page and "ABONNÉ" in page, "a French voice-over (words.json language fr): J'AIME / S'ABONNER / ABONNÉ")
    page, *_ = build(ctx_for("gta_countdown", [("x", 2.0)], lang="xx"), M.gta_countdown_cta, 1.0, 2.05)
    ok(">LIKE<" in page, "  an unknown language: English")
    page, *_ = build(ctx_for("gta_countdown", [("x", 2.0)], job={"language": "Spanish", "voice": "clone:me"}), M.gta_countdown_cta, 1.0, 4.05,
                     kind="full")
    ok(">ME GUSTA<" in page and ">SUSCRIBIRSE<" in page, "  a voice-over made in the studio (no language in words.json): the request's own "
                                                         "language (job.json Spanish)")
    W2 = [("smash", 1.6), ("that", 1.9), ("like", 2.3), ("button", 2.6)]
    page, *_ = build(ctx_for("gta_countdown", W2), M.gta_countdown_cta, 1.0, 3.05, at_word="like")
    tc = times_of(page, ' .gcxp.lk .gcxd .gcxf"')
    tp = times_of(page, ' .gcxp,#')
    ok(tc and abs(tc[0] - 2.3) < 0.011 and tp and abs(tp[0] - 1.9) < 0.011,
       f"at_word 'like': the click lands on the word (2.3 s: {tc}), the pill pops 0.4 s before ({tp})")
    page, *_ = build(ctx_for("gta_countdown", W2), M.gta_countdown_cta, 1.0, 1.0, kind="full")
    outs = [float(x) for x in re.findall(r'tl\.to\("#gcx\d+ \.gcxp,#gcx\d+ \.gcxbl",\{opacity:0[^;]*\},(\d+\.\d+)\);', page)]
    ok(outs and outs[0] <= 1.0 + 1.0 - 0.2 + 1e-6 and jsok(page), f"a 1 s window (not held): the full click sequence squeezed in, out before the cut ({outs})")

    print("gta_atlas_radar - values, steps, dock:")
    page, out, fr, n_el = build(ctx_for("gta_atlas"), M.gta_atlas_radar, 1.0, 6.0, mode="warp", cops="x", zone="big", escape=7, pins="p",
                                steps=5, dock="false", view="atlantis", label="", bg="missing.mp4")
    ok(n_el == 2 and "RECREATION · NOT REAL GAMEPLAY" in page and "atl-space" in page and jsok(page) and fr == {"kind": "card", "until": None,
       "corner": None, "top": None}, "everything nonsense: an empty radar on the night-ocean stage, the honesty chip, no dock ('false'), a card")
    page, out, fr, n_el = build(ctx_for("gta_atlas"), M.gta_atlas_radar, 1.0, 6.0, cops=[[.2, .3], [None, 1], ["a", "b"], [.5], [.7, .7, 90]],
                                zone={"x": .4, "y": .4, "r": .2}, escape=[[.1, .1]], pins=[["A", "x", .5], ["LOST THEM", .5, .5]],
                                steps=["cones", ["warp", "x"], {"step": "zone", "word": ""}], label=None, bg=C1)
    ok(page.count('class="atl-rdc c') == 2 and page.count('class="atl-pin p') == 1 and 'class="atl-rde"' in page and jsok(page),
       "bad rows skipped: 2 cops (one looking right), 1 pin, the escape from the player to its point")
    ok("atl-rdz" in page and "atl-bst" in page and fr["kind"] == K.CARD and fr["until"] is not None and fr["until"] > 1.0,
       "  the zone, the shot's blurred footage, a card until it docks (dock=True: at the end even without a step)")
    page, *_ = build(ctx_for("gta_atlas"), M.gta_atlas_radar, 1.0, 6.0, cops=[[.3, .3]], steps=[["recolour", ""]], label="DRAWN BY US", bg=C1)
    ok("DRAWN BY US" in page and 'class="atl-rdf old"' in page and ">GTA 5<" in page and ">GTA 6<" in page,
       "recolour: it starts in the older game's colours with its GTA 5 chip, the GTA 6 chip comes with the wipe; label = the chip's text")
    page, *_ = build(ctx_for("gta_atlas"), M.gta_atlas_radar, 1.0, 6.0, cops=[[.3, .3]], bg=C1)
    ok('class="atl-rdf old"' not in page and ">GTA 5<" not in page, "  no recolour step: GTA 6's colours from the start")
    page, out, fr, n_el = build(ctx_for("gta_atlas"), M.gta_atlas_radar, 1.0, 5.0, mode="map", view="vice_city", zone=[.93, .76, .03],
                                escape=[[.93, .76], [.86, .66]], pins=[["FAR AWAY", .1, .1]], steps=[["recolour"], ["zone"]], dock=False, bg=C1)
    pin = re.search(r'class="atl-pin p0" style="left:(\d+)px;top:(\d+)px"', page)
    import math
    ok("atl-map" in page and 'class="atl-rdf old"' in page and "GTA 5" not in page and jsok(page),
       "map mode: our Leonida map (a blueprint -> colour for recolour), no game chip")
    ok(pin and math.hypot(int(pin.group(1)) - AT.RD / 2, int(pin.group(2)) - AT.RD / 2) <= AT.RD / 2 - 29,
       "  a pin outside the shown part stays on the radar's edge (never in the air)")
    page, out, fr, n_el = build(ctx_for("gta_atlas"), M.gta_atlas_radar, 1.0, 5.0, mode="map", view=["a", "b", "c", "d"], zone=[.9, .7], bg=C1)
    ok(n_el == 2 and "atl-map" in page and jsok(page), "  a view of four non-numbers: the default view (no crash); a zone without r: its default size")
    WR = [("the", 2.0), ("cops", 2.4), ("see", 2.7), ("you", 2.9), ("now", 3.6), ("a", 3.8), ("search", 4.1), ("area", 4.4), ("gone", 5.2)]
    page, out, fr, n_el = build(ctx_for("gta_atlas", WR), M.gta_atlas_radar, 1.0, 6.4, cops=[[.3, .3], [.7, .4]], zone=[.5, .5, .3],
                                steps=[["cones", "cops"], ["zone", "search"], ["dock", "gone"]], bg=C1)
    tcn = times_of(page, ' .atl-rdc.c0",{scale:0')
    tz = times_of(page, ' .atl-rdz",{scale:.2')
    td = times_of(page, ' .atl-rdw",{x:')
    ok(tcn and abs(tcn[0] - 2.4) < 0.011 and tz and abs(tz[0] - 4.1) < 0.011, f"steps on their words: cones on 'cops' ({tcn}), zone on 'search' ({tz})")
    ok(td and abs(td[0] - 5.1) < 0.011 and abs(fr["until"] - (td[0] + 0.45)) < 1e-6,
       f"  the dock on 'gone' (5.2 s - 0.1: {td}); the shot's own footage (and its game tag) from the end of the dock ({fr['until']:.2f})")

    # ================================================================================================ 2. OLD TEMPLATES UNCHANGED
    BASE = base_rev()
    print(f"the packs' old templates draw exactly what they drew before (theme.py at {BASE}, before the devices, vs this one):")
    def head_module(rel, name):
        src = subprocess.run(["git", "show", f"{BASE}:{rel}"], capture_output=True, text=True, encoding="utf-8", cwd=ROOT).stdout
        p = os.path.join(TMP, name + ".py")
        open(p, "w", encoding="utf-8").write(src.replace('HERE = os.path.dirname(os.path.abspath(__file__))',
                                                         f'HERE = {os.path.dirname(os.path.join(ROOT, rel))!r}'))
        spec = importlib.util.spec_from_file_location(name, p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    CALLS = {
        "gta_countdown": {"gta_countdown_caption": ((), dict(hl="police", tag="GTA 5 · test", text="the police came fast")),
                          "gta_countdown_count": ((15,), dict(word="changes", line="from a to b", hl="b", bg=C1)),
                          "gta_countdown_entry": ((3, "the police remember"), dict(of=10, sub="a line", bg=C1)),
                          "gta_countdown_list": (("a title", [["row one", "check"], ["row two", "x"]]), dict(tag="GTA 5", bg=C1)),
                          "gta_countdown_versus": ((C1,), dict(other=C2, tags=["GTA 5", "GTA 6"], line="then and now")),
                          "gta_countdown_zoom": ((STILL,), dict(x=100, y=700, w=300, h=200, tag="minimap")),
                          "gta_countdown_ring": ((STILL, [[900, 500, 90, "SIGN", "sun"]]), {}),
                          "gta_countdown_tracker": ((), dict(cells=20, crossed=8, bg=C1)),
                          "gta_countdown_quote": (("the exact words",), dict(who="A dev", tag="NAME", bg=C1))},
        "gta_atlas": {"gta_atlas_card": (("LEONIDA",), dict(sub="the state", tags=["GTA VI"], pins=["vice_city"])),
                      "gta_atlas_zones": ((["vice_city:here", "grassrivers"],), dict(header="h", stat="s", value=2)),
                      "gta_atlas_zoom": ((.96, .79, "VICE CITY"), dict(status="CONFIRMED", bg=C1)),
                      "gta_atlas_callouts": (([["VICE CITY", "MIAMI"]],), dict(bg=C1)),
                      "gta_atlas_bars": (([["GTA V", 2013], ["GTA VI", 2026]],), dict(mode="timeline", bg=C1)),
                      "gta_atlas_scan": ((), dict(label="x", what="footage", bg=C1)),
                      "gta_atlas_gamecard": ((C1, "Grand Theft Auto VI"), dict(date="d", place="p")),
                      "gta_atlas_headline": ((C1, "LEONIDA"), dict(top="next", number=2026)),
                      "gta_atlas_region": ((C1, "VICE CITY"), dict(pct=[0, 12]))}}
    for sid, mod in (("gta_countdown", CD), ("gta_atlas", AT)):
        old = head_module(f"library/style_pack/{sid}/theme.py", f"_head_{sid}")
        names = [fn.__name__ for fn in old.TEMPLATES]                   # (the base's own list: the devices came after it)
        ok(all(n in CALLS[sid] for n in names), f"{sid}: every old template has a test call ({[n for n in names if n not in CALLS[sid]]})")
        same = []
        for n, (a, kw) in CALLS[sid].items():
            if n not in names:
                continue
            c_old, c_new = ctx_for(sid), ctx_for(sid)
            quiet(getattr(old, n), c_old, 2.0, 3.05, *a, **kw)
            quiet(getattr(mod, n), c_new, 2.0, 3.05, *a, **kw)
            norm = lambda c: re.sub(r"p\d+[\\/]hf", "", "\n".join(c.els + c.js))
            o_, n_ = norm(c_old), norm(c_new)
            if n == "gta_countdown_entry":                      # (2026-11-17, review fixes) its push on the shot's own footage:
                o_ = o_.replace(' .gcfoot > *",{scale:1.0},{scale:1.07,', ' .gcfoot > *",{scale:1.0},{scale:1.06,')   # 1.07 -> 1.06
            same.append(o_ == n_)
        ok(all(same) and len(same) == len(names), f"{sid}: all {len(same)} old templates: the same elements + timeline")
        ok(mod.THEME["css"].startswith(old.THEME["css"]), f"{sid}: its old CSS is untouched (the new rules only come after it)")
        ok([f.__name__ for f in mod.TEMPLATES[:len(old.TEMPLATES)]] == [f.__name__ for f in old.TEMPLATES],
           f"{sid}: TEMPLATES = the old list + the new device(s)")

    # ================================================================================================ 3. REAL PAGES (hf_build)
    print("a real Sunset Countdown page (hf_build): the deck's pictures, the CTA's hold + word, game tags:")
    shutil.rmtree(HD, ignore_errors=True)
    os.makedirs(os.path.join(HD, "media"))
    ff("-f", "lavfi", "-t", "26", "-i", "anullsrc=r=48000:cl=mono", os.path.join(HD, "voice.wav"))
    for i in range(1, 10):
        ff("-f", "lavfi", "-t", "5", "-i", "testsrc2=s=1920x1080:r=30", "-vf", f"hue=h={i * 40}", "-c:v", "libx264", "-preset", "ultrafast",
           "-pix_fmt", "yuv420p", os.path.join(HD, "media", f"shot_{i}.mp4"))
    ROCK = {"channel": "Rockstar Games", "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
    base = lambda i, **kw: {"platform": "youtube", "file": f"media/shot_{i}.mp4", "kind": "video", "from": 0, "to": 5, **kw}
    TITLES = ["the police remember", "a sixth star", "the game forgets"]

    def plan(shots_, theme="gta_countdown", total=25.6, words=None):
        json.dump({"subject": "GTA 6", "motion": True, "theme": theme, "style": theme, "cuts_only": True, "burns": 0, "wipes": 0, "glitch": False,
                   "icons": False, "money_rain": False, "captions": False,
                   "shots": [dict(s, queries=["x"], must_show="x", overlays=[]) for s in shots_]},
                  open(os.path.join(HD, "plan.json"), "w", encoding="utf-8"))
        json.dump({"duration": total - 0.4, "audio": os.path.join(HD, "voice.wav"),
                   "words": [{"w": w, "s": s, "e": s + 0.3} for w, s in (words or [])]}, open(os.path.join(HD, "words.json"), "w", encoding="utf-8"))

    def built(slug=SLUG):
        pr = os.path.join(ROOT, "projects", slug)
        shutil.rmtree(os.path.join(pr, "hf"), ignore_errors=True)
        _r, log = quiet(hf_build.build, slug)
        return open(os.path.join(pr, "hf", "index.html"), encoding="utf-8").read(), log

    SH = [{"id": 1, "start": 0.0, "kind": "video", "template": {"type": "gta_countdown_deck", "items": TITLES, "title": "three changes"}},
          {"id": 2, "start": 3.5, "kind": "video", "template": {"type": "gta_countdown_cta", "at_word": "like"}},
          {"id": 3, "start": 7.0, "kind": "video"}, {"id": 4, "start": 8.2, "kind": "video"},
          {"id": 5, "start": 10.0, "kind": "video", "template": {"type": "gta_countdown_entry", "n": 3, "title": TITLES[0], "of": 3}},
          {"id": 6, "start": 13.0, "kind": "video", "template": {"type": "gta_countdown_entry", "n": 2, "title": TITLES[1], "of": 3}},
          {"id": 7, "start": 16.0, "kind": "video", "template": {"type": "gta_countdown_entry", "n": 1, "title": TITLES[2], "of": 3}},
          {"id": 8, "start": 19.0, "kind": "video"},
          {"id": 9, "start": 21.5, "kind": "video", "template": {"type": "gta_countdown_deck", "items": TITLES, "mode": "grid", "stamp": "gone in gta 6",
                                                                  "title": "the recap"}}]
    WORDS = [("so", 0.3), ("here", 0.6), ("we", 0.9), ("go", 1.2), ("hit", 4.5), ("that", 4.7), ("like", 4.9), ("button", 5.2),
             ("number", 10.2), ("three", 10.5), ("number", 13.2), ("two", 13.5), ("number", 16.2), ("one", 16.5), ("that", 21.7), ("was", 21.9),
             ("everything", 22.2)]
    SRC = {str(i): base(i, **ROCK) for i in range(1, 10)}
    # the entries' footage: number 3 = an official pack moment with no violence, number 2 = a violent one (a gun aimed: violence 1),
    # number 1 = fetched footage (no violence reading) - the hook's deck shows only the first; the recap grid at the end all three
    SJ = json.load(open(os.path.join(ROOT, "library", "gta6", "pack", "shots.json"), encoding="utf-8"))["videos"]
    CALM = next(f"{v}:{float(s['a']):.2f}" for v, d in SJ.items() for s in d["shots"] if not s.get("violence"))
    VIOL = next(f"{v}:{float(s['a']):.2f}" for v, d in SJ.items() for s in d["shots"] if s.get("violence"))
    SIX = {"channel": "Rockstar Games", "title": "Grand Theft Auto VI Trailer 1", "query": "gta6 pack: a moment"}
    SRC["5"], SRC["6"] = base(5, gta6=CALM, **SIX), base(6, gta6=VIOL, **SIX)
    plan(SH, words=WORDS)
    json.dump(SRC, open(os.path.join(HD, "sources.json"), "w", encoding="utf-8"))
    page, log = built()
    ok(jsok(page), "the page's timeline compiles")
    decks = re.findall(r'<div id="(gcdk\d+)" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
    ok(len(decks) == 2 and float(decks[0][1]) == 0.0 and abs(float(decks[0][2]) - 3.55) < 0.002, f"the hook's deck on its shot (0 s, 3.55 s): {decks[:1]}")
    d0 = page[page.index(f'id="{decks[0][0]}"'):page.index(f'id="{decks[1][0]}"')]
    pics = re.findall(r'<div class="gcdkc[^"]* c(\d)"[^>]*><img class="gcdkp" src="media/gcst\d+_shot_(\d)\.jpg"', d0)
    ok(pics == [("0", "5")] and d0.count('class="gcdkc ') == 3,
       f"imgs 'entries' in the hook (first 7 s): only the entry whose moment has no violence shows its footage ({pics}); the violent "
       f"one and the fetched one keep their title cards")
    ok("no picture on cards 2 (a violent moment), 1 (no violence reading)" in log, "  and the build says which and why")
    ok(all(os.path.getsize(os.path.join(HD, "hf", "media", f)) > 0 for f in os.listdir(os.path.join(HD, "hf", "media")) if f.startswith("gcst")),
       "  (the stills are on the page's media)")
    cta = re.search(r'<div id="(gcx\d+)" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
    tcl = times_of(page, f'#{cta.group(1)} .gcxp.lk .gcxd .gcxf"')
    ok(cta and abs(float(cta.group(2)) - 4.65) < 0.002 and tcl and abs(tcl[0] - 4.9) < 0.011,
       f"the CTA starts 0.25 s before 'like' (tplsync, at_word) and its click lands ON it (4.9 s): {cta and cta.group(2)}, {tcl}")
    ok("stays on through 2 cuts (over shots 3, 4)" in log and abs(float(cta.group(3)) - (8.2 + 0.55 - 4.65)) < 0.002,
       f"  it stays on through the next 2 plain shots (held, max 6 s): dur {cta.group(3)}")
    exits = re.findall(r'tl\.to\("#' + cta.group(1) + r' \.gcxp,#' + cta.group(1) + r' \.gcxbl",\{opacity:0[^;]*\},(\d+\.\d+)\);', page)
    ok(exits and float(exits[0]) < 8.2 + 0.4, f"  its own exit ends the micro like ~1 s after the click ({exits})")
    tags = re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt', page)
    starts = sorted(round(float(a), 2) for a, _d in tags)
    ok(0.0 not in starts and 21.5 not in starts and 3.5 in starts, f"game tags: none on the deck / grid (cards), on the CTA's GTA 5 shot ({starts})")
    grid = page[page.index(f'id="{decks[1][0]}"'):]
    ok(grid.count('class="gcdkgi"') == 3 and "GONE IN GTA 6" in grid
       and all(re.search(rf'src="media/gcst\d+_shot_{i}\.jpg"', grid) for i in (5, 6, 7)),
       "the recap grid (21.5 s, after the first 7 s): 3 stamped cards, every one with its entry picture")

    print("  a render part: the hook's deck still finds the entries of the later part:")
    from studio import slice as SL                                  # noqa: E402
    for k in (1, 2):
        pp = os.path.join(ROOT, "projects", f"{SLUG}_p{k}")
        if os.path.isdir(pp):
            SL._remove_part(pp)
    quiet(SL.slice_project, SLUG, 2, cuts=[0.0, 10.0, 25.6])
    p1, log1 = built(f"{SLUG}_p1")
    pics1 = re.findall(r'<img class="gcdkp" src="media/gcst\d+_shot_(\d)\.jpg"', p1)
    ok(pics1 == ["5"] and jsok(p1), f"part 1 (0-10 s, no entry in it): the deck's cards still find shots 5, 6, 7 - and show only the "
                                    f"calm one in the hook ({pics1})")
    for k in (1, 2):
        SL._remove_part(os.path.join(ROOT, "projects", f"{SLUG}_p{k}"))
    quiet(SL.slice_project, SLUG, 2, cuts=[0.0, 16.0, 25.6])
    p2, log2 = built(f"{SLUG}_p2")
    g2 = re.search(r'<div id="gcdk\d+" class="clip tpl[^"]*" data-start="([\d.]+)"', p2)
    pics2 = re.findall(r'<img class="gcdkp" src="media/gcst\d+_shot_(\d)\.jpg"', p2)
    ok(g2 and float(g2.group(1)) < 7.2 and sorted(pics2) == ["5", "6", "7"],
       f"part 2 (from 16 s): its grid starts {g2 and g2.group(1)} s into the part but 21.5 s into the video - every picture ({pics2})")
    for k in (1, 2):
        SL._remove_part(os.path.join(ROOT, "projects", f"{SLUG}_p{k}"))

    print("a real Neon Atlas page (hf_build): the radar's steps, its dock, the game tag after it:")
    SHA = [{"id": 1, "start": 0.0, "kind": "video", "template": {"type": "gta_atlas_radar", "cops": [[.3, .3], [.7, .4]], "zone": [.5, .5, .3],
                                                                 "escape": [[.3, .7], [.15, .9]], "steps": [["cones", "cops"], ["escape", "drive"],
                                                                 ["recolour", "now"], ["zone", "search"], ["dock", "gone"]]}},
           {"id": 2, "start": 8.0, "kind": "video"}]
    WA = [("the", 0.2), ("cops", 1.4), ("saw", 1.7), ("you", 1.9), ("so", 2.4), ("drive", 2.8), ("away", 3.1), ("now", 4.0),
          ("they", 4.3), ("search", 4.9), ("an", 5.2), ("area", 5.4), ("until", 6.0), ("gone", 6.6)]
    plan(SHA, theme="gta_atlas", total=10.6, words=WA)
    json.dump({"1": base(1, **ROCK), "2": base(2, **ROCK)}, open(os.path.join(HD, "sources.json"), "w", encoding="utf-8"))
    page, log = built()
    ok(jsok(page) and "RECREATION · NOT REAL GAMEPLAY" in page and ">GTA 5<" in page, "the page compiles; the honesty chip; the GTA 5 chip (recolour)")
    got = {k: times_of(page, s) for k, s in (("cones", ' .atl-rdc.c0",{scale:0'), ("escape", ' .atl-rde,#'), ("recolour", ' .atl-rdf.old",{clipPath'),
                                             ("zone", ' .atl-rdz",{scale:.2'), ("dock", ' .atl-rdw",{x:'))}
    want = {"cones": 1.4, "escape": 2.8, "recolour": 4.0, "zone": 4.9, "dock": 6.5}
    ok(all(got[k] and abs(got[k][0] - v) < 0.011 for k, v in want.items()), f"every step ON its word: {({k: v[:1] for k, v in got.items()})}")
    tags = [(round(float(a), 2), round(float(d), 2)) for a, d in re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt', page)]
    ok((round(6.5 + 0.45, 2), round(8.0 - 6.95, 2)) in tags and (8.0, 2.6) in tags,
       f"game tags: on the radar shot only once it has docked onto the footage (6.95 s), then the next shot from its first frame ({tags})")
    ok("WARNING" not in log, "no hf_build warning")
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest ran through: {type(e).__name__}: {e}")
finally:
    try:
        from studio import slice as SL                              # noqa: E402
        for k in (1, 2):
            pp = os.path.join(ROOT, "projects", f"{SLUG}_p{k}")
            if os.path.isdir(pp):
                SL._remove_part(pp)
    except Exception:                                                # noqa: BLE001
        pass
    shutil.rmtree(HD, ignore_errors=True)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed" + ("  -> ALL OK" if not N["bad"] else ""))
sys.exit(1 if N["bad"] else 0)
