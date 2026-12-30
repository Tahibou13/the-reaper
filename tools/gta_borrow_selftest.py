"""GTA 6 videos borrow the other GTA styles' devices (2026-11-07, Papa Tahibou TALL: "we made a lot of cool animations - get a few here and
there"; research/gta6_deeper/REPORT.md): every GTA style's planner text offers the BORROWED DEVICES (so the planner may use them) and
hf_build puts a borrowed template's own CSS + fonts on the page (before, only the plan style's CSS was there: a borrowed template
rendered with undefined classes). 2026-11-08 (research/gta_anim_study_1108): the new devices - the ones borrowed by all in every GTA
planner, the others only in the styles the study names (GTA_BORROW_FOR) - each with its limit, the held-overlay / stamp / older-games
rules, single braces for the planner model everywhere, the automatic planner kept off the hand-plan templates. The last part builds
real Game Hype pages with borrowed templates on them (gta_countdown_ring, gh_pip, the winners' stamp, a "media:" id no shot has).
   python tools/gta_borrow_selftest.py"""
import contextlib, io, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import styles as S, plan_gemini as PG                  # noqa: E402
from studio import motion as M                                      # noqa: E402

print("the planners offer them:")
OLD7 = ("gh_zoom", "gh_stamp", "gta_countdown_ring", "gta_countdown_versus", "gta_guide_card", "gta_reveal_figure", "gta_doc_bars")
# 2026-11-08 (research/gta_anim_study_1108 REPORT.md): the new devices "borrowed by all", and the ones only some styles borrow
ALL_NEW = ("gh_pip", "gta_guide_wanted", "gta_guide_meter", "gta_guide_phone", "gta_reveal_cards", "gta_countdown_cta", "gta_recap_character")
SOME = {"gta_countdown_deck": ("gta_guide", "gta_reveal"), "gta_atlas_radar": ("gta_countdown", "gta_guide"),
        "gta_reveal_recreate": ("gta_guide", "gta_countdown"), "gta_guide_flow": ("gta_countdown",)}
OWN = {"gta_countdown_deck": "gta_countdown", "gta_atlas_radar": "gta_atlas", "gta_reveal_recreate": "gta_reveal", "gta_guide_flow": "gta_guide"}
ok(S.GTA_BORROW_FOR == SOME, "GTA_BORROW_FOR = the study's 'borrowed by X' list")
word = lambda n, pl: re.search(r"\b" + re.escape(n) + r"\b", pl) is not None
for sid in S.GTA_STYLES:
    st = S.get(sid)
    if not st:
        ok(False, f"{sid}: not in the catalog"); continue
    pl = st["planner"]
    names = [n for n in OLD7 if PG._style_tpl(st, n)]
    ok("BORROWED DEVICES" in pl and len(names) == 7 and pl.count("BORROWED DEVICES") == 1, f"{sid}: the 7 borrowed devices, once ({len(names)})")
    want = list(ALL_NEW) + [n for n, who in SOME.items() if sid in who or OWN[n] == sid]
    have = [n for n in want if PG._style_tpl(st, n)]
    ok(len(have) == len(want), f"  + the {len(want)} new devices it borrows (or has itself): {len(have)} offered"
                               + (f" - missing {sorted(set(want) - set(have))}" if len(have) != len(want) else ""))
    never = [n for n, who in SOME.items() if sid not in who and OWN[n] != sid and word(n, pl)]
    ok(not never, f"  none of the devices only other styles borrow ({never or 'none offered'})")
    blk = pl[pl.find("BORROWED DEVICES"):]
    lim = [l for l in blk.splitlines() if re.search(r'"type":"(' + "|".join(ALL_NEW[1:] + tuple(SOME)) + r')"', l)]
    ok(lim and all(re.search(r"at most|max \d|once|first mention", l) for l in lim), f"  each new borrowed line says how often ({len(lim)} lines)")
    ok(all(x in pl for x in ("HELD OVERLAYS", "OLDER GAMES + FAN PROJECTS", "STAMPS (gh_stamp, gta_doc_stamp)", "NOT ROCKSTAR", "~20 %")),
       "  the held-overlay, stamp and older-games / fan-project rules")
    try:
        txt = PG._braces(pl).format()                                 # what the planner model reads
        ok(not re.search(r'\{\{"type"', txt) and txt.count('{"type":"gta_guide_wanted"') == 1,
           f"  str.format() survives and the planner sees single braces everywhere (Reveal Radar writes single ones)")
    except (KeyError, IndexError, ValueError) as e:
        ok(False, f"  the planner text breaks str.format(): {e}")
ok("BORROWED DEVICES" not in (S.get("deepdive") or {}).get("planner", ""), "a non-GTA style (Deep Dive) is unchanged")
try:
    S.get("gamehype")["planner"].format()
    ok(True, "the Game Hype planner text survives str.format() (doubled braces)")
except (KeyError, IndexError, ValueError) as e:
    ok(False, f"the planner text breaks str.format(): {e}")
cat = PG._style_catalog(S.get("gta_guide"))
row = lambda n: next((l for l in cat.splitlines() if l.startswith(f"- {n}(")), "")
ok("do not use" not in row("gta_guide_flow") and "pure graphic" in row("gta_guide_flow"),
   "the automatic planner's catalogue: the flow's nodes are labels, not pictures (it may use it)")
ok("hand plans only" in row("gta_reveal_cards") and "hand plans only" in row("gta_reveal_recreate"),
   "  the picture cards and the recreation: hand plans only")
dv, why = PG._device({"type": "gta_reveal_recreate", "what": "AS DESCRIBED BY IGN", "grade": "reported"}, S.get("gta_guide"))
ok(dv is None and "hand-plan" in str(why), f"  an automatic plan's recreation is dropped ({why})")

print("a real Game Hype page with a borrowed template:")
from studio import hf_build                                         # noqa: E402
SLUG = "_gta_borrow_test"
hd = os.path.join(ROOT, "projects", SLUG)
shutil.rmtree(hd, ignore_errors=True)
try:
    os.makedirs(os.path.join(hd, "media"))
    ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
    wav = os.path.join(hd, "voice.wav")
    ff("-f", "lavfi", "-t", "10", "-i", "anullsrc=r=48000:cl=mono", wav)
    for i in (1, 2):
        ff("-f", "lavfi", "-t", "8", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
           os.path.join(hd, "media", f"shot_{i}.mp4"))
    words = [{"w": w, "s": i * 0.45, "e": i * 0.45 + 0.35} for i, w in enumerate(
        "Look at the left side of this shot the sign by the road gives the town away and the water tower too".split())]
    json.dump({"duration": 9.6, "audio": wav, "words": words}, open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    json.dump({"subject": "GTA 6", "motion": True, "theme": "gamehype", "style": "gamehype", "cuts_only": True, "burns": 0, "wipes": 0,
               "glitch": False, "icons": False, "captions": False,
               "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["x"], "must_show": "x", "overlays": [],
                          "template": {"type": "gta_countdown_ring", "rings": [[900, 500, 90, "SIGN = THE TOWN", "sun"]]}},
                         {"id": 2, "start": 5.0, "kind": "video", "queries": ["y"], "must_show": "y", "overlays": []}]},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "youtube", "id": f"x{i}", "title": "t", "file": f"media/shot_{i}.mp4", "from": 0, "to": 8,
                        "kind": "video"} for i in (1, 2)}, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(SLUG)
    page = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
    mod = sys.modules[M.gta_countdown_ring.__module__]
    css = mod.THEME["css"]
    cls = re.findall(r"\.([a-zA-Z][\w-]{3,})\s*\{", css)
    used = [c for c in cls if f'class="{c}' in page or f' {c}"' in page or f'"{c} ' in page]
    ok(bool(used), f"the ring template's elements are on the page ({used[:3]})")
    ok(all(re.search(r"\." + re.escape(c) + r"\s*\{", page.split("</style>")[0]) for c in used[:5]),
       "  and their CSS is on the page too (the borrowed style's css)")
    head = page.split("</style>")[0]
    gh_only = [c for c in re.findall(r"\.([a-zA-Z][\w-]{3,})\s*\{", M.THEMES["gamehype"]["css"]) if c not in cls]
    pb = min(m.start() for c in used[:5] for m in [re.search(r"\." + re.escape(c) + r"\s*\{", head)] if m)
    pg = min(m.start() for c in gh_only[:5] for m in [re.search(r"\." + re.escape(c) + r"\s*\{", head)] if m)
    ok(pb < pg, "  borrowed CSS goes before the plan style's own (the plan style wins a clash)")
    shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
    json.dump({**json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8")),
               "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["x"], "must_show": "x", "overlays": []},
                         {"id": 2, "start": 5.0, "kind": "video", "queries": ["y"], "must_show": "y", "overlays": []}]},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        hf_build.build(SLUG)
    page2 = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
    ok(not any(re.search(r"\." + re.escape(c) + r"\s*\{", page2) for c in used[:5]), "a video that borrows nothing gets no extra CSS")
    print("gh_pip - an official screenshot as a framed card over the moving footage:")
    shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
    from PIL import Image
    Image.new("RGB", (1920, 1080), (30, 90, 160)).save(os.path.join(hd, "media", "shot_2.jpg"), quality=90)
    json.dump({**json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8")),
               "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["x"], "must_show": "x", "overlays": []},
                         {"id": 2, "start": 3.0, "kind": "image", "queries": ["y"], "must_show": "y", "overlays": [],
                          "template": {"type": "gh_pip", "label": "The motel at night"}}]},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    json.dump({"1": {"platform": "youtube", "id": "x1", "title": "t", "file": "media/shot_1.mp4", "from": 0, "to": 8, "kind": "video"},
               "2": {"platform": "web-image", "title": "p", "file": "media/shot_2.jpg", "from": 0, "to": 0, "kind": "image"}},
              open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        hf_build.build(SLUG)
    page3 = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
    bed_rx = r'<video id="bg\d+"[^>]*data-start="([\d.]+)"[^>]*data-media-start="([\d.]+)"[^>]*src="media/mm\d+_shot_1\.mp4"'
    bed = re.findall(bed_rx, page3)
    ok(bed == [("3.000", "0.3")], "  the bed = the previous shot's clip; its 8 s cannot carry on at 3.3 s under the 7 s card (4.7 s left), so it "
       f"plays from 0.3 s - a start past a clip's end failed the WHOLE render part on members' GTA 6 videos (2026-11-09): {bed}")
    ok('class="ghpip"' in page3 and "THE MOTEL AT NIGHT" in page3 and ".ghpip{" in page3, "  the picture card, its label and its CSS are on the page")
    ok(re.search(r'tl\.fromTo\("#\w+ \.ghpip",\{clipPath:"inset\(0% 100% 0% 0%\)"\}', page3) is not None, "  it wipes in (clip-path) with the streak")
    plan3 = json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8"))
    for case, shots_, clip_s, want in (
            ("a 2 s card on the 8 s clip: carries on from where the shot before ended (0.3 + 3.0 s)",
             plan3["shots"] + [{"id": 3, "start": 5.0, "kind": "video", "queries": ["z"], "must_show": "z", "overlays": []}], 8, [("3.000", "3.3")]),
            ("a 7 s card on a 3 s clip: no bed (it would run out) - the blurred picture instead", plan3["shots"], 3, [])):
        shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
        ff("-f", "lavfi", "-t", str(clip_s), "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
           os.path.join(hd, "media", "shot_1.mp4"))
        json.dump({**plan3, "shots": shots_}, open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
        if len(shots_) > 2:
            json.dump({**json.load(open(os.path.join(hd, "sources.json"), encoding="utf-8")),
                       "3": {"platform": "youtube", "id": "x3", "title": "t", "file": "media/shot_2.mp4", "from": 0, "to": 8, "kind": "video"}},
                      open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            hf_build.build(SLUG)
        pg = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
        got = re.findall(bed_rx, pg)
        ok(got == want and (want or 'class="ghpipb"' in pg), f"  {case}: {got}")
    ff("-f", "lavfi", "-t", "8", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
       os.path.join(hd, "media", "shot_1.mp4"))                       # the 8 s clip again for the checks below
    json.dump(plan3, open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    print("the winners' stamp (2026-11-08) and a hand plan's 'media:' id that no shot has:")
    shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
    json.dump({**json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8")),
               "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["x"], "must_show": "x", "overlays": [],
                          "template": {"type": "gh_stamp", "kind": "gone", "slam": True, "ring": True, "size": "big", "x": 1900, "y": 60}},
                         {"id": 2, "start": 5.0, "kind": "video", "queries": ["y"], "must_show": "y", "overlays": [],
                          "template": {"type": "gta_guide_card", "label": "x", "bg": "media:999"}}]},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "youtube", "id": f"x{i}", "title": "t", "file": f"media/shot_{i}.mp4", "from": 0, "to": 8,
                        "kind": "video"} for i in (1, 2)}, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    out4 = io.StringIO()
    with contextlib.redirect_stdout(out4):
        hf_build.build(SLUG)
    page4, log4 = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read(), out4.getvalue()
    ok("GONE IN GTA 6" in page4 and re.search(r'\.ghstamp",\{scale:1\.25,opacity:1\},\{scale:1,opacity:1,duration:\.1,ease:"power3\.out"\}', page4)
       and re.search(r'\.ghstw",\{y:0\},\{y:2,duration:\.05', page4) and "scale:2.4" not in page4.split("GONE IN GTA 6")[1][:2000],
       "  gh_stamp slam: 125 % -> 100 % in 0.1 s + one 2 px settle (no 240 % + shake), kind gone = GONE IN GTA 6")
    ok('class="ghrip"' in page4 and re.search(r'\.ghrip",\{opacity:\.9,scale:\.8\},\{opacity:0,scale:1\.5,duration:\.5', page4),
       "  ring: the thin ripple grows and fades in 0.5 s")
    from studio import motion_gamehype as MG, gtakit as GK
    m4 = re.search(r'class="ghstw" style="left:(\d+)px;top:(\d+)px;transform:rotate\(-8deg\) scale\(([\d.]+)\)"', page4)
    c_gh = M.Ctx(os.path.join(hd, "hf_m"), theme="gamehype")

    def inside(x, y, k, word, sub="", angle=-8):                     # the stamp's real box (its font measured, turned) in the frame
        w1, h1 = MG.stamp_size(c_gh, word, sub)
        b = GK.rot_box(x, y, w1 * k, h1 * k, angle)
        return b[0] >= 39 and b[1] >= 39 and b[2] <= 1881 and b[3] <= 1041, b
    fit4 = inside(int(m4.group(1)), int(m4.group(2)), float(m4.group(3)), "GONE IN GTA 6") if m4 else (False, None)
    ok(m4 and 1.0 <= float(m4.group(3)) <= 1.6 and fit4[0],
       f"  size big: ~40 % of the frame wide (x1-1.6 by its length, never below the normal stamp), its MEASURED box inside the frame "
       f"({m4 and m4.groups()}, box {fit4[1] and [round(v) for v in fit4[1]]})")
    for kind, sub in (("confirmed", ""), ("confirmed", "ROCKSTAR NEWSWIRE"), ("gone", ""), ("leak", "")):
        c_s = M.Ctx(os.path.join(hd, f"hf_s{kind}{len(sub)}"), theme="gamehype")
        GK.begin(c_s)
        MG.gh_stamp(c_s, 1.0, 3.05, kind, sub=sub, size="big", slam=True)
        ms = re.search(r'left:(\d+)px;top:(\d+)px;transform:rotate\(-8deg\) scale\(([\d.]+)\)', "".join(c_s.els))
        word = MG.STAMPS[kind][0]
        fit = inside(int(ms.group(1)), int(ms.group(2)), float(ms.group(3)), word, sub) if ms else (False, None)
        ok(ms and fit[0] and (getattr(c_s, "_gk_frame", None) or {}).get("corner") == "tl",
           f"  big {word}{' + ' + sub if sub else ''} at the default spot: inside the frame (x{ms and ms.group(3)}, right edge "
           f"{fit[1] and round(fit[1][2])} px - the old 44 px-a-letter guess put CONFIRMED's at ~2040), the game tag goes top-left")
    c_s = M.Ctx(os.path.join(hd, "hf_s_low"), theme="gamehype")
    GK.begin(c_s)
    MG.gh_stamp(c_s, 1.0, 3.05, "rumour", x=500, y=800)
    ok(getattr(c_s, "_gk_frame", None) is None, "  a stamp away from the tag's corner (bottom-left): the tag stays top-right")
    ok("'media:999' not found - the shot's own footage instead" in log4 and 'class="gyd-card"' in page4
       and re.search(r'src="media/mm\d+_shot_2\.mp4"', page4) is not None,
       "  a 'media:<id>' no shot has: the build goes on with the shot's own footage (it used to stop the render) and says so")
    c_old, c_new = M.Ctx(os.path.join(hd, "hf_a")), M.Ctx(os.path.join(hd, "hf_b"))
    MG.gh_stamp(c_old, 1.0, 3.05, "rumour", sub="IGN"); MG.gh_stamp(c_new, 1.0, 3.05, "rumour", sub="IGN", slam=False, ring=False, size="", hold=0)
    ok(c_old.els == c_new.els and c_old.js == c_new.js and "scale:2.4" in "".join(c_old.js), "  without the new params: exactly the old stamp")

    print("one gh_stamp look on a page (2026-11-08): another borrowed pack's restyle of it stays on that pack's own pages:")
    for host, want in (("gta_guide", "'GHK'"), ("gta_reveal", "'GRVDisp'")):
        shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
        json.dump({**json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8")), "theme": host, "style": host,
                   "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["x"], "must_show": "x", "overlays": [],
                              "template": {"type": "gh_stamp", "kind": "confirmed", "sub": "ROCKSTAR NEWSWIRE"}},
                             {"id": 2, "start": 5.0, "kind": "video", "queries": ["y"], "must_show": "y", "overlays": [],
                              "template": {"type": "gta_reveal_figure" if host != "gta_reveal" else "gta_countdown_ring",
                                           **({"value": "90M", "label": "views in a day"} if host != "gta_reveal" else
                                              {"rings": [[900, 500, 90, "SIGN", "sun"]]})}}]},
                  open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            hf_build.build(SLUG)
        head5 = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read().split("</style>")[0]
        rules = re.findall(r"\.ghstamp b\{([^}]*)\}", head5)
        ok(rules and want in rules[-1] and ("GRVDisp" not in "".join(rules) if host == "gta_guide" else "'GCS'" not in "".join(rules)),
           f"  a {host} page with gh_stamp + a template borrowed after it ({'Reveal Radar' if host == 'gta_guide' else 'Sunset Countdown'}): "
           f"the stamp is drawn in {want.strip(chr(39))} ({len(rules)} stamp rule{'s' if len(rules) != 1 else ''} on the page)")
    ok(".grv-fig" in head5 or ".gcrg" in head5 or "gta_countdown" in head5 or len(head5) > 20000,
       "  (the borrowed pack's own CSS is still on the page)")

    print("the automatic planner never keeps a hand-plan template (2026-11-08: utpl lists every pack template - it was kept 'as written'):")
    from studio import user_styles as U
    utpl = set(U.template_names())
    for sid_, tpl in (("gta_guide", {"type": "gta_reveal_recreate", "what": "AS DESCRIBED BY IGN", "grade": "reported"}),
                      ("gamehype", {"type": "gta_reveal_cards", "cards": ["media:3", "media:4"]}),
                      ("gta_reveal", {"type": "gta_reveal_cards", "cards": ["media:3", "media:4"]})):
        said = []
        r = PG.check_template(json.loads(json.dumps(tpl)), S.get(sid_), 12.0, lambda k, m: said.append(m), None, utpl)
        ok(tpl["type"] in utpl and r == (None, None) and any("hand-plan" in m for m in said),
           f"  {tpl['type']} in a {sid_} plan (through check_template, the real path): dropped, and it says why")
    r = PG.check_template({"type": "gta_reveal_cards", "cards": ["media:3", "media:4"]}, S.get("gta_reveal"), 12.0, lambda k, m: None, None,
                          utpl, hand_ok=True)
    ok(r[0] is not None and r[0]["type"] == "gta_reveal_cards", "  a plan's current template re-checked by the graphics merge (a hand edit): kept")
    r = PG.check_template({"type": "gta_countdown_cta", "kind": "micro"}, S.get("gta_guide"), 12.0, lambda k, m: None, None, utpl)
    ok(r[0] is not None, "  an ordinary borrowed pack template: still kept as written")

    print("a member's niche copy of a GTA style ('Make it match your niche' - app.reaper seed_theme):")
    from app import reaper as RP
    NID = "zz_selftest_niche_gta"
    nd_ = os.path.join(U.DIR, NID)
    shutil.rmtree(nd_, ignore_errors=True)
    os.makedirs(nd_)
    try:
        json.dump({"id": NID, "name": "Selftest niche", "niche": "GTA 6 test", "status": "ready", "base_style": "gta_countdown", "created": 0},
                  open(os.path.join(nd_, "request.json"), "w", encoding="utf-8"))
        names = RP.seed_theme({"id": NID, "name": "Selftest niche", "niche": "GTA 6 test", "base_style": "gta_countdown"}, S.get("gta_countdown"))
        U.register(M)
        th_ = open(os.path.join(nd_, "theme.py"), encoding="utf-8").read()
        nt_ = PG.style_notes(S.get(NID) or {})   # (the copy's notes as the planners get them: a member style)
        es_ = '"type":"gta_ui_endscreen"' in ((S.get("gta_countdown") or {}).get("planner") or "")   # (offered: its switch on)
        ok("gta_ui_endscreen" not in names and getattr(M, f"{NID}_gta_ui_endscreen", None) is None
           and f"{NID}_gta_ui_endscreen" not in th_ + nt_
           and (not es_ or (nt_.count('"type":"gta_ui_endscreen"') == 1 and nt_.count("gta_ui_endscreen") == 1)),
           "  the GTA UI end screen is never wrapped (2026-11-26): the copy's planner names gta_ui_endscreen itself - every "
           "end-screen rule keys on that name (a <id>_ copy was snapped, split or drawn mid-video) - one end-screen line in its "
           "notes, never a 2nd one from the house devices")
        wanted, cta = getattr(M, f"{NID}_gta_guide_wanted", None), getattr(M, f"{NID}_gta_countdown_cta", None)
        ok("gta_guide_wanted" in names and wanted is not None and cta is not None and getattr(wanted, "_catalog_fn", None) is M.gta_guide_wanted,
           "  its wrappers are linked to the catalog templates they call (the borrowed gta_guide_wanted too)")
        rc, fl = getattr(M, f"{NID}_gta_reveal_cards", None), getattr(M, f"{NID}_gta_guide_flow", None)
        ok(getattr(cta, "hold_max", None) == 6.0 and getattr(rc, "hand_only", False) is True and getattr(rc, "hold_max", None) == 9.0
           and getattr(fl, "text_params", None) == ("nodes",),
           "  and carry the catalog's own attributes (the CTA's hold_max 6 s, the cards' hand-plan flag + hold, the flow's text params)")
        said = []
        ok(PG.check_template({"type": f"{NID}_gta_reveal_cards", "cards": ["media:3", "media:4"]}, S.get("gta_countdown"), 3.0,
                             lambda k, m: said.append(m), None, set(U.template_names())) == (None, None),
           "  so the automatic planner keeps off the copy's hand-plan templates too")
        ok(GK.tags_cfg({"style": NID, "theme": NID}) == {"corner": "tr", "six": False}, "  its plans get game tags (a GTA style's copy)")
        shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
        for i in range(3, 8):
            ff("-f", "lavfi", "-t", "3", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
               os.path.join(hd, "media", f"shot_{i}.mp4"))
        sh = [{"id": 1, "start": 0.0, "template": {"type": f"{NID}_gta_guide_wanted", "stars": 3, "clues": [["camera", "look"]]}},
              {"id": 2, "start": 2.0, "template": {"type": f"{NID}_gta_countdown_cta"}}] + [{"id": i, "start": 2.0 + (i - 2) * 1.5} for i in range(3, 8)]
        for s_ in sh:
            s_.update(kind="video", queries=["x"], must_show="x", overlays=[])
        json.dump({**json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8")), "theme": NID, "style": NID, "shots": sh},
                  open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
        json.dump({str(i): {"platform": "youtube", "id": f"x{i}", "file": f"media/shot_{i}.mp4", "from": 0, "to": 3, "kind": "video",
                            "channel": "Rockstar Games", "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
                   for i in range(1, 8)}, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
        out6 = io.StringIO()
        with contextlib.redirect_stdout(out6):
            hf_build.build(SLUG)
        page6, log6 = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read(), out6.getvalue()
        head6 = page6.split("</style>")[0]
        ok('class="gyw-st ' in page6 and re.search(r"\.gyw-st\{", head6) is not None,
           "  its borrowed wanted HUD brings its own CSS onto the page (it rendered unstyled: the copy's THEME is Sunset Countdown's)")
        cta_m = re.search(r'<div id="gcx\d+" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page6)
        ok(cta_m and float(cta_m.group(2)) <= 6.0 + 0.01, f"  its like / subscribe click holds 6 s at most like the catalog's (dur {cta_m and cta_m.group(2)} s; "
                                                         f"unlinked it stayed on through every plain cut)")
        ok(page6.count('class="rcp-gt') >= 4, f"  every GTA 5 shot gets its game tag ({page6.count('class=' + chr(34) + 'rcp-gt')})")
    finally:
        shutil.rmtree(nd_, ignore_errors=True)
        U._LOADED.pop(NID, None)
        M.THEMES.pop(NID, None)
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the page build: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(hd, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
