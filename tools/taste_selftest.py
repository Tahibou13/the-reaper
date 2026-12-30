"""Reaper Intelligence Phase 1, "Say it once" (studio/taste.py): the member's remembered edit taste - offline, invented fixtures, a
temp YTA_TASTE_DIR, temp projects and a temp Smart finder folder (all removed after); never this PC's own taste, no network.

  .venv\\Scripts\\python.exe tools\\taste_selftest.py        -> "ALL OK (N checks)" or the failed checks (exit 1)

1. add / forget / undo / --all: the one line Claude says ("Remembered for your History videos: ..."; "*" = "all your long
   videos"), forget last / an id / all, --undo brings back the last forget, the same words again = one line; 200 characters a line
2. the 60-line cap: the oldest goes first (gta6.add_note's rule)
3. the niche and "*" filters: a video gets its niche's lines + the "*" ones (smartlib.niche_of's key: options.niche = --niche
   "<words>"), a video with no niche only the "*" ones
4. the blocks: the header exactly, the order (never-lines, this niche, "*"; newest first), what each reader gets (plan / graphics /
   sound / show), the caps cut at a whole line (the first line always stays), braces in the member's words stay data
5. the reaped-style guard: on the member's own reaped style a "*" graphics / pace line said for another style ends with
   "(general - this style's measured devices and pacing win)"; never on its own style's lines, a niche line, a never-line, an
   Animation Builder style or a catalog style
6. a base footage template refused (a real style pack's: plan_agents.base_templates), another template of it taken
7. snapshot + refresh: the first plan / graphics / sound call writes projects/<slug>/taste_applied.json, every later one reads
   it (a line said later waits for refresh), show never writes it, never() follows it; only into a project folder that exists
8. two processes adding lines at once lose nothing (jsonio.locked, a strict read: the jsonio_selftest pattern)
9. the flag off (YTA_TASTE=0): no file read or written, every reader "" / empty, add refuses with its plain line
10. a broken taste.json: the readers get nothing (never a stop); add moves it aside (taste.broken-*.json), never writes over it
11. the console: python -m studio.taste add / list / block / refresh / forget (a temp projects/zz-taste-* request), told, likes
12. (the judge's fixes, 2026-11-23) add --never refuses an overlay type, with --video a name its plan.json has no shot template
   of (a typo), a base footage template of ANY style with --all / --niche too (exit 2, one line); add sets told; forget --all,
   the same words again, --undo = one live line; the snapshot notes what each reader got ("read": the plan block's cap cut, a look
   and show note nothing, never()'s base / unknown names, refresh keeps it)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import glob, json, os, shutil, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="taste_selftest_")
TDIR = os.path.join(TMP, "taste")
os.environ["YTA_TASTE_DIR"] = TDIR                     # never this PC's own taste
os.environ["YTA_SMARTLIB_DIR"] = os.path.join(TMP, "smart")   # (niche_of reads the Smart finder's niches.json: never this PC's)
os.environ["YTA_SCENEMEM_DIR"] = os.path.join(TMP, "scenemem")   # (RI3 M1-1d) the scene memory: never this PC's
os.environ.pop("YTA_TASTE", None)
from studio import taste as TS, smartlib as SL, jsonio as JIO   # noqa: E402

N, BAD = [0], []
PJ = os.path.join(TMP, "projects")
CLI_SLUGS = ("zz-taste-cli",)                          # real projects/ folders of section 11 (removed after)
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
PY = sys.executable


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        BAD.append(what)


def no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = no_net


def job(slug, **opts):
    d = os.path.join(PJ, slug)
    os.makedirs(d, exist_ok=True)
    json.dump({"slug": slug, "title": slug, "status": "waiting", "options": dict(opts)}, open(os.path.join(d, "job.json"), "w",
                                                                                            encoding="utf-8"))
    return d


def root(slug):
    return os.path.join(PJ, slug)


def fresh():
    """an empty store (and no snapshot in any temp project)"""
    shutil.rmtree(TDIR, ignore_errors=True)
    for p in glob.glob(os.path.join(PJ, "*", TS.SNAP)):
        os.remove(p)


def raises(fn, *a, **k):
    try:
        fn(*a, **k)
    except TS.TasteError as e:
        return str(e)
    return None


def cli(*a, env=None):
    r = subprocess.run([PY, "-B", "-m", "studio.taste", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=dict(os.environ, **(env or {})), creationflags=NOWIN, timeout=180)
    return r.returncode, (r.stdout + r.stderr).strip()


job("zt_hist", niche="History", style="documentary")
job("zt_cars", niche="Cars")
job("zt_none")
job("zt_reap", style="my_reap")
job("zt_ab", style="ab_built")
job("zt_teal", style="teal_dossier")
own0 = SL._own_style
SL._own_style = lambda sid: ({"id": "my_reap", "name": "My reap", "niche": "Warships"} if sid == "my_reap" else
                             {"id": "ab_built", "anim_builder": {"picks": []}} if sid == "ab_built" else None)
try:
    # ---------------------------------------------------------------- 1
    print("1. add / forget / undo / --all")
    fresh()
    a1, l1 = TS.add("calm piano music under my voice", "sound")
    ok(l1 == "Remembered for all your long videos: calm piano music under my voice (say 'forget that' to undo)"
       and a1["niche"] == TS.ALL and a1["by"] == "member" and a1["src"] == "chat" and a1["hidden"] is False,
       f"no target = all their long videos, the one line Claude says ({l1})")
    time.sleep(0.01)
    a2, l2 = TS.add("fewer animations, let the footage breathe", "graphics", slug="zt_hist", root=root("zt_hist"))
    ok(l2 == "Remembered for your History videos: fewer animations, let the footage breathe (say 'forget that' to undo)"
       and a2["niche"] == "niche:history" and a2["slug"] == "zt_hist" and a2["style"] == "documentary",
       f"--video: that video's niche (its words in the line), the video and its style kept ({l2})")
    st0 = json.load(open(os.path.join(TDIR, "taste.json"), encoding="utf-8"))
    ok(st0.get("v") == 1 and [x["id"] for x in st0["items"]] == [a1["id"], a2["id"]] and st0.get("told") == time.strftime("%Y-%m-%d")
       and set(st0["items"][0]) == {"id", "text", "area", "never", "niche", "label", "style", "by", "src", "slug", "made", "hidden"},
       "library/taste/taste.json (YTA_TASTE_DIR here): v 1, the items with every field of the handoff, told = today (add sets it: "
       "the member used the taste)")
    f1 = TS.forget("last")
    ok([x["id"] for x in f1] == [a2["id"]] and [x["id"] for x in TS.items()] == [a1["id"]],
       "forget last = the newest line (\"forget that\"): only it goes")
    b1 = TS.forget(undo=True)
    ok([x["id"] for x in b1] == [a2["id"]] and {x["id"] for x in TS.items()} == {a1["id"], a2["id"]}, "--undo brings it back")
    fa = TS.forget("all")
    ok(len(fa) == 2 and TS.items() == [] and len(TS.items(hidden=True)) == 2, "forget --all: every line hidden (kept for undo)")
    ok(len(TS.forget(undo=True)) == 2 and len(TS.items()) == 2, "...and one --undo brings all of them back")
    fi = TS.forget(a1["id"])
    ok([x["id"] for x in fi] == [a1["id"]] and [x["id"] for x in TS.items()] == [a2["id"]] and TS.forget("nope") == [],
       "forget <id>: that line only; an unknown id forgets nothing")
    TS.forget(undo=True)
    a3, _ = TS.add("Fewer animations, let the footage breathe", "graphics", niche="history")
    ok(a3["id"] == a2["id"] and len(TS.items()) == 2, "the same words for the same niche again: one line (made newer), never two")
    long_ = "always\n" + "slow wide shots of the sea " * 15
    a4, _ = TS.add(long_, "pace")
    full_ = " ".join(long_.split())
    ok(len(a4["text"]) <= TS.TEXT_MAX and full_.startswith(a4["text"]) and full_[len(a4["text"])] == " " and "\n" not in a4["text"],
       f"a line is ONE line of at most {TS.TEXT_MAX} characters, cut at a word ({len(a4['text'])}: ...{a4['text'][-20:]!r})")
    ok(raises(TS.add, "   ", "sound") and raises(TS.add, "x", "colour") and raises(TS.add, "x", "graphics", slug="zz_no_such_video")
       and raises(TS.add, "x", "graphics", niche="!!!") and raises(TS.add, "x", never="Not A Name"),
       "refused with a plain line: no words, an unknown area, a video that does not exist, a niche with no letter, a bad template")
    a5, _ = TS.add("never the spinning globe", never="globe_spin")
    ok(a5["area"] == "graphics" and a5["never"] == "globe_spin", "--never without --area: a graphics line")

    # ---------------------------------------------------------------- 2
    print("2. the 60-line cap")
    fresh()
    for i in range(65):
        TS.add(f"line number {i}", "other")
    live = TS.items()
    texts = {x["text"] for x in live}
    ok(len(live) == TS.LIVE_MAX == 60 and "line number 0" not in texts and "line number 4" not in texts
       and "line number 5" in texts and "line number 64" in texts, f"65 lines -> the newest 60 stay, the 5 oldest go ({len(live)})")

    # ---------------------------------------------------------------- 3
    print("3. the niche and '*' filters")
    fresh()
    s1, _ = TS.add("calm piano music", "sound", all_=True)
    time.sleep(0.01)
    s2, _ = TS.add("more maps for every battle", "graphics", slug="zt_hist", root=root("zt_hist"))
    time.sleep(0.01)
    s3, l3 = TS.add("show the dashboard close up", "footage", niche="Cars")
    ids = lambda xs: [x["id"] for x in xs]    # noqa: E731
    ok(ids(TS.items("zt_hist", root("zt_hist"))) == [s2["id"], s1["id"]] and ids(TS.items("zt_cars", root("zt_cars"))) == [s3["id"], s1["id"]]
       and ids(TS.items("zt_none", root("zt_none"))) == [s1["id"]],
       "a video gets its niche's lines, then the '*' ones; a video with no niche only the '*' ones")
    ok(s3["niche"] == "niche:cars" and l3.startswith("Remembered for your Cars videos:") and SL.niche_of("zt_cars", job=TS._job("zt_cars", root("zt_cars")))[0] == "niche:cars",
       "--niche \"Cars\" = the key smartlib.niche_of gives a video whose niche is Cars (one key for the page and the chat)")
    ok("calm piano music" not in TS.block("zt_none", "plan", root("zt_none")) and "more maps" not in TS.block("zt_none", "plan", root("zt_none"))
       and "more maps" in TS.block("zt_hist", "plan", root("zt_hist")), "a niche line never reaches another niche's video")

    # ---------------------------------------------------------------- 4
    print("4. the blocks")
    fresh()
    b_all, _ = TS.add("big bold numbers on every stat {k} {lines} {0}", "graphics", all_=True)
    time.sleep(0.01)
    b_snd, _ = TS.add("no music in my videos", "sound", all_=True)
    time.sleep(0.01)
    b_pace, _ = TS.add("slower cuts, 6 seconds a shot", "pace", slug="zt_hist", root=root("zt_hist"))
    time.sleep(0.01)
    b_never, _ = TS.add("I hate that quote wall", never="quote_wall", slug="zt_hist", root=root("zt_hist"))
    time.sleep(0.01)
    b_oth, _ = TS.add("British spelling on screen", "other", all_=True)
    bp, bg, bs, bw = (TS.block("zt_hist", k, root("zt_hist")) for k in ("plan", "graphics", "sound", "show"))
    ok(bp.split("\n")[0] == TS.HEAD == ("THE MEMBER'S TASTE (remembered from earlier edits - this request's rules win where they differ; "
                                        "the house rules always win):"), "the header, exactly")
    ok(bp.split("\n")[1:] == ['- never the template quote_wall',
                              '- pace: "slower cuts, 6 seconds a shot"', '- other: "British spelling on screen"',
                              '- graphics: "big bold numbers on every stat {k} {lines} {0}"'],
       f"plan: the never-lines (the template's name only - the code drops it anyway), then this niche's, then the '*' ones (newest "
       f"first) - never the sound lines ({bp.splitlines()[1:]})")
    ok(bg.split("\n")[1:] == ['- never the template quote_wall', '- other: "British spelling on screen"',
                              '- graphics: "big bold numbers on every stat {k} {lines} {0}"'],
       "graphics: the never-lines + graphics / other (no pace, footage or sound)")
    ok(bs.split("\n")[1:] == ['- sound: "no music in my videos"'], "sound: only the sound lines (no never-line)")
    ok(len(bw.split("\n")) == 6 and '- sound: "no music in my videos"' in bw
       and '- never the template quote_wall (the member: "I hate that quote wall")' in bw, "show: every line (a never-line with their words)")
    ok("{k} {lines} {0}" in bp, "braces in the member's words stay as they are (data: never a format string)")
    fresh()
    for i in range(12):
        TS.add(f"line {i:02d} " + "x" * 60, "graphics", all_=True)
        time.sleep(0.002)
    bp, bg = TS.block("zt_none", "plan", root("zt_none")), TS.block("zt_none", "graphics", root("zt_none"))
    rp, rg = bp.split("\n")[1:], bg.split("\n")[1:]
    ok(len("\n".join(rp)) <= TS.CAPS["plan"] < len("\n".join(rp + ['- graphics: "' + "x" * 72 + '"']))
       and all(r.endswith('"') for r in rp) and len("\n".join(rg)) <= TS.CAPS["graphics"] and len(rg) < len(rp),
       f"caps: plan <= 600, graphics <= 450 characters of lines, each line whole ({len(chr(10).join(rp))}, {len(chr(10).join(rg))})")
    fresh()
    TS.add("y" * 200, "sound", all_=True)
    bs = TS.block("zt_none", "sound", root("zt_none"))
    ok(bs.count("\n") == 1 and len(bs.split("\n")[1]) > TS.CAPS["sound"], "a first line longer than the cap still goes (whole) - never an empty block")

    # ---------------------------------------------------------------- 5
    print("5. the reaped-style guard")
    fresh()
    g1, _ = TS.add("fewer animations", "graphics", all_=True)                        # said with no style
    time.sleep(0.01)
    g2, _ = TS.add("quick cuts", "pace", all_=True, style="my_reap")                  # said for THIS reaped style
    time.sleep(0.01)
    g3, _ = TS.add("archive photos over stock", "footage", all_=True)                 # not graphics / pace
    time.sleep(0.01)
    g4, _ = TS.add("never the ticker", never="news_ticker", all_=True)
    time.sleep(0.01)
    g5, _ = TS.add("more maps", "graphics", slug="zt_reap", root=root("zt_reap"))     # this video's niche (its own style)
    br = TS.block("zt_reap", "show", root("zt_reap"))
    gl = {ln.split(": ", 1)[-1] for ln in br.split("\n")[1:]}
    ok('"fewer animations" ' + TS.GENERAL in gl and TS.GENERAL == "(general - this style's measured devices and pacing win)",
       "a '*' graphics line said for another style ends with the guard's words on the member's own reaped style")
    ok('"quick cuts"' in gl and '"archive photos over stock"' in gl and '"more maps"' in gl
       and any(x.startswith('"never the ticker"') for x in gl) and br.count(TS.GENERAL) == 1,
       "...never on a line said for that style, a footage line, its own niche's line or a never-line")
    ok(g5["niche"] == "style:my_reap" and TS.snapshot("zt_reap", root("zt_reap"), write=False)["guard"] == "my_reap",
       "the reaped style's video: its niche key is its own style (niche_of), the guard is on")
    ok(TS.GENERAL not in TS.block("zt_ab", "show", root("zt_ab")) and TS.GENERAL not in TS.block("zt_hist", "show", root("zt_hist"))
       and TS.snapshot("zt_ab", root("zt_ab"), write=False)["guard"] is None,
       "no guard on an Animation Builder style (\"anim_builder\" in its request) nor on a catalog style")

    # ---------------------------------------------------------------- 6
    print("6. a base footage template refused")
    fresh()
    from studio import plan_agents as PA, styles as S
    tb_ = PA.base_templates(S.get("teal_dossier"))
    e6 = raises(TS.add, "never that plain shot", never=(tb_ or ["teal_dossier_footage"])[0], slug="zt_teal", root=root("zt_teal"))
    ok(bool(tb_) and e6 and e6.startswith("Not remembered:") and "base footage shot" in e6 and "\n" not in e6 and TS.items() == [],
       f"--never the style's base footage template ({tb_[:1]}): refused in one plain line, nothing stored ({e6})")
    e6b = raises(TS.add, "never that plain shot", never=(tb_ or ["teal_dossier_footage"])[0], style="teal_dossier")
    ok(bool(e6b) and TS.items() == [], "...also with --style (no video)")
    e6c = raises(TS.add, "never that grey archive frame", never=(tb_ or ["teal_dossier_footage"])[0], all_=True)
    e6d = raises(TS.add, "no plain footage frame", never="deep_wild_footage", niche="Wildlife")
    ok(bool(e6c) and "of the teal_dossier style" in e6c and bool(e6d) and "of the deep_wild style" in e6d and TS.items() == [],
       f"(judge fix 3) ...and with --all or --niche: a base footage template of ANY style is refused, whatever the reach ({e6d})")
    a6, _ = TS.add("never the stamp card", never="teal_dossier_stamp", slug="zt_teal", root=root("zt_teal"))
    ok(a6["never"] == "teal_dossier_stamp" and len(TS.items()) == 1, "another template of the same style is taken")

    # ---------------------------------------------------------------- 7
    print("7. snapshot + refresh")
    fresh()
    TS.add("never the quote wall", never="quote_wall", all_=True)
    sp = os.path.join(root("zt_hist"), TS.SNAP)
    w0 = TS.block("zt_hist", "show", root("zt_hist"))
    ok(w0 and not os.path.exists(sp), "show never writes the snapshot (a line said in the chat after show still reaches the plan)")
    p0 = TS.block("zt_hist", "plan", root("zt_hist"))
    sn = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    ok(p0 and sn.get("v") == 1 and sn.get("slug") == "zt_hist" and sn.get("niche") == "niche:history" and len(sn.get("items") or []) == 1,
       "the first plan block writes projects/<slug>/taste_applied.json (its niche, its lines)")
    TS.add("calm strings", "sound", all_=True)
    ok(TS.block("zt_hist", "sound", root("zt_hist")) == "" and TS.block("zt_hist", "plan", root("zt_hist")) == p0
       and TS.never("zt_hist", root("zt_hist")) == {"quote_wall"},
       "a line said later: this video keeps its snapshot (plan, graphics and sound follow ONE taste)")
    TS.add("never the flag badge", never="flag_badge", all_=True)
    ok(TS.never("zt_hist", root("zt_hist")) == {"quote_wall"}, "never() follows the snapshot too")
    r7 = TS.refresh("zt_hist", root("zt_hist"))
    ok(len(r7["items"]) == 3 and "calm strings" in TS.block("zt_hist", "sound", root("zt_hist"))
       and TS.never("zt_hist", root("zt_hist")) == {"quote_wall", "flag_badge"}, "refresh: the video follows the taste of now")
    gone = os.path.join(PJ, "zt_gone")
    ok(TS.block("zt_gone", "plan", gone) and not os.path.exists(gone), "no project folder: the lines, nothing written (no folder made)")
    ok(raises(TS.refresh, "zt_gone", gone) and TS.snapshot("../x", root("zt_none")) is None and TS.block("a b", "plan") == "",
       "refresh of a video that does not exist: a plain line; a slug that is no project name: no snapshot")

    # ---------------------------------------------------------------- 8
    print("8. two processes adding lines at once")
    fresh()
    CHILD = ("import os, sys\nsys.path.insert(0, sys.argv[1])\nfrom studio import taste as TS\nprint('ready', flush=True)\n"
             "sys.stdin.readline()\nfor i in range(int(sys.argv[2])):\n    TS.add(f'child line {i}', 'other')\nprint('done', flush=True)\n")
    ch = subprocess.Popen([PY, "-B", "-c", CHILD, ROOT, "25"], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", creationflags=NOWIN)
    got_ready, errs = False, ""
    try:
        got_ready = ch.stdout.readline().strip() == "ready"
        if got_ready:
            ch.stdin.write("go\n")
            ch.stdin.flush()
            for i in range(25):
                TS.add(f"parent line {i}", "other")
        out_, errs = ch.communicate(timeout=180)
    except subprocess.TimeoutExpired:
        ch.kill()
        out_ = ""
    texts = [x["text"] for x in TS.items()]
    ok(got_ready and "done" in out_ and len(texts) == 50 and len(set(texts)) == 50
       and all(f"child line {i}" in texts and f"parent line {i}" in texts for i in range(25)),
       f"this process + another one, 25 lines each at the same moment: all 50 kept, none lost ({len(texts)}; {errs.strip()[-160:]})")
    ok(len({x["id"] for x in TS.items()}) == 50, "...each with its own id")

    # ---------------------------------------------------------------- 9
    print("9. the flag off (YTA_TASTE=0)")
    fresh()
    TS.add("never the quote wall", never="quote_wall", all_=True)
    TS.add("calm piano music", "sound", all_=True)
    tp_ = os.path.join(TDIR, "taste.json")
    raw0, m0 = open(tp_, "rb").read(), os.path.getmtime(tp_)
    os.environ["YTA_TASTE"] = "0"
    try:
        sp9 = os.path.join(root("zt_cars"), TS.SNAP)
        ok(TS.on() is False and TS.block("zt_cars", "plan", root("zt_cars")) == "" and TS.block("zt_cars", "show", root("zt_cars")) == ""
           and TS.never("zt_cars", root("zt_cars")) == set() and TS.items() == [] and TS.likes(TS.ALL) == [] and TS.told(True) == ""
           and TS.snapshot("zt_cars", root("zt_cars")) is None and not os.path.exists(sp9),
           "off: every reader is empty, no snapshot written")
        e9 = raises(TS.add, "always more maps", "graphics")
        ok(e9 == TS.OFF_LINE == "The memory is off on this PC (YTA_TASTE=0): nothing was remembered." and raises(TS.forget, "last"),
           "off: add says the memory is off (and nothing is forgotten either)")
        ok(open(tp_, "rb").read() == raw0 and os.path.getmtime(tp_) == m0, "off: taste.json not touched (same bytes, same time)")
        alt = os.path.join(TMP, "taste_never_made")
        os.environ["YTA_TASTE_DIR"] = alt
        TS.block("zt_cars", "plan", root("zt_cars")), TS.items(), TS.told(True)
        ok(not os.path.exists(alt), "off: not even the taste folder is made")
    finally:
        os.environ["YTA_TASTE_DIR"] = TDIR
        os.environ.pop("YTA_TASTE", None)
    ok(TS.on() is True and len(TS.items()) == 2, "on again: the lines are all there")

    # ---------------------------------------------------------------- 10
    print("10. a broken taste.json")
    fresh()
    os.makedirs(TDIR, exist_ok=True)
    open(os.path.join(TDIR, "taste.json"), "w", encoding="utf-8").write('{"items": [{"id": "a", "text": "half writ')
    ok(TS.block("zt_none", "plan", root("zt_none")) == "" and TS.items() == [] and TS.told() == "" and TS.likes("x") == [],
       "the readers get nothing - never a stop")
    os.remove(os.path.join(root("zt_none"), TS.SNAP))
    a10, _ = TS.add("calm piano music", "sound", all_=True)
    aside = glob.glob(os.path.join(TDIR, "taste.broken-*.json"))
    ok(len(aside) == 1 and open(aside[0], encoding="utf-8").read().startswith('{"items": [{"id": "a"') and [x["id"] for x in TS.items()] == [a10["id"]],
       "add moves the broken file aside (taste.broken-*.json, its bytes kept) and starts a new one - never written over")
    json.dump(["not", "a", "store"], open(os.path.join(TDIR, "taste.json"), "w"))
    TS.add("more maps", "graphics", all_=True)
    ok(len(glob.glob(os.path.join(TDIR, "taste.broken-*.json"))) == 2 and len(TS.items()) == 1, "a file that is JSON but no store: aside too")
    snp = os.path.join(root("zt_none"), TS.SNAP)
    open(snp, "w").write("{oops")
    ok(TS.block("zt_none", "plan", root("zt_none")).endswith('"more maps"'), "a broken snapshot: taken again from the store")

    # ---------------------------------------------------------------- 11
    print("11. the console + told + likes")
    fresh()
    for s_ in CLI_SLUGS:
        shutil.rmtree(os.path.join(ROOT, "projects", s_), ignore_errors=True)
    cp = os.path.join(ROOT, "projects", "zz-taste-cli")
    os.makedirs(cp)
    json.dump({"slug": "zz-taste-cli", "status": "waiting", "options": {"niche": "Warships", "style": "documentary"}},
              open(os.path.join(cp, "job.json"), "w", encoding="utf-8"))
    rc, out = cli("add", "always the ship's name on screen", "--area", "graphics", "--video", "zz-taste-cli")
    ok(rc == 0 and out == "Remembered for your Warships videos: always the ship's name on screen (say 'forget that' to undo)",
       f"add --video: the one line ({out[-140:]})")
    rc, out = cli("add", "no music in my videos", "--area", "sound", "--all")
    ok(rc == 0 and out.startswith("Remembered for all your long videos: no music in my videos"), "add --all")
    rc, out = cli("add", "never that plain shot", "--never", (tb_ or ["teal_dossier_footage"])[0], "--style", "teal_dossier")
    ok(rc == 2 and out.startswith("Not remembered:") and out.count("\n") == 0, f"a base template: exit 2, one plain line ({out[:90]})")
    rc, out = cli("list")
    ok(rc == 0 and "2 line(s) remembered" in out and "always the ship's name on screen" in out and "your Warships videos" in out,
       "list: every line with where it reaches")
    rc, out = cli("list", "--video", "zz-taste-cli")
    ok(rc == 0 and "no snapshot yet" in out and "niche: Warships" in out, "list --video: what the video will follow")
    rc, out = cli("block", "zz-taste-cli", "plan")
    ok(rc == 0 and out.startswith(TS.HEAD) and "ship's name" in out and "no music" not in out
       and os.path.exists(os.path.join(cp, TS.SNAP)), "block <slug> plan: the block (and the snapshot written)")
    cli("add", "calm strings please", "--area", "sound", "--all")
    rc, out = cli("list", "--video", "zz-taste-cli")
    ok(rc == 0 and "1 newer line(s) not in it" in out and "refresh zz-taste-cli" in out, "list --video: a newer line not in the snapshot is said")
    rc, out = cli("refresh", "zz-taste-cli")
    ok(rc == 0 and "now follows 3 remembered line(s)" in out, f"refresh ({out})")
    rc, out = cli("forget", "last")
    ok(rc == 0 and out.startswith("Forgotten: calm strings please") and "keeps it until python -m studio.taste refresh <slug>" in out
       and out.endswith("zz-taste-cli still follows it"),
       f"forget last - its line says a video already planned keeps it until refresh, and names that video ({out[-150:]})")
    rc, out = cli("forget", "--undo")
    ok(rc == 0 and out.startswith("Brought back 1 line(s): calm strings please"), "forget --undo")
    rc, out = cli("add", "x", "--area", "sound", "--all", env={"YTA_TASTE": "0"})
    ok(rc == 3 and out == TS.OFF_LINE, "off: add prints that the memory is off (exit 3)")
    ok(TS.told() == time.strftime("%Y-%m-%d") and TS.told(mark=True) == TS.told(),
       "told: add set it (the member used the taste - done's one-time BETA line is never said to them), written once")
    lk = TS.likes("niche:warships")
    ok([x["text"] for x in lk] == ["calm strings please", "no music in my videos", "always the ship's name on screen"]
       and TS.likes("niche:other") and all(x["niche"] == TS.ALL for x in TS.likes("niche:other")),
       "likes(key): that niche's + the '*' lines, never-lines left out (Phase 2b reads it)")

    # ---------------------------------------------------------------- 12
    print("12. (judge fixes 4, 5, 7) --never checks, told, undo, the readers' notes in the snapshot")
    json.dump({"style": "documentary", "shots": [{"id": 1, "start": 0.0, "kind": "video", "template": {"type": "glass_stat", "value": 3},
                                                  "overlays": [{"type": "lower_third", "text": "USS Missouri", "at": 0.5}]},
                                                 {"id": 2, "start": 4.0, "kind": "video"}]},
              open(os.path.join(cp, "plan.json"), "w", encoding="utf-8"))
    rc, out = cli("add", "I hate the lower thirds", "--never", "lower_third", "--video", "zz-taste-cli")
    rc2, out2 = cli("add", "never that stat card again", "--never", "glass_sta", "--video", "zz-taste-cli")
    ok(rc == 2 and out.startswith("Not remembered: lower_third is an overlay") and "graphics line" in out and "\n" not in out
       and rc2 == 2 and out2.startswith("Not remembered: no shot of zz-taste-cli has the template glass_sta") and "glass_stat" in out2
       and "\n" not in out2,
       f"--never an overlay type: exit 2 (remember a graphics line instead); --never a name the video's plan.json does not use (a "
       f"typo): exit 2, the plan's own names said ({out2[:120]})")
    rc, out = cli("add", "never that grey archive frame", "--never", (tb_ or ["teal_dossier_footage"])[0], "--all")
    rc2, out2 = cli("add", "no plain footage frame in my wildlife videos", "--never", "deep_wild_footage", "--niche", "Wildlife")
    ok(rc == 2 and rc2 == 2 and out.startswith("Not remembered:") and "base footage shot" in out and out2.startswith("Not remembered:")
       and "\n" not in out + out2, f"--never a style's base footage template with --all / --niche: exit 2 ({out2[:100]})")
    fresh()
    e12 = raises(TS.add, "never the stat", never="stat", all_=True)
    ok(e12 and "is an overlay" in e12 and TS.told() == "", "the API refuses an overlay type too - and a fresh store was never told")
    TS.add("calm piano music", "sound", all_=True)
    ok(TS.told() == time.strftime("%Y-%m-%d"), "add sets told: the member used the taste (done never pitches it to them)")
    TS.forget("all")
    TS.add("calm piano music", "sound", all_=True)
    bk = TS.forget(undo=True)
    ok(bk == [] and [x["text"] for x in TS.items()] == ["calm piano music"] and len(TS.items(hidden=True)) == 1,
       "forget --all, the same words again, --undo: ONE live line (the forgotten twin stays hidden)")
    fresh()
    job("zt_read", niche="History")
    for i in range(6):
        TS.add(f"line {i} " + "y" * 100, "pace", all_=True)
        time.sleep(0.002)
    n12, _ = TS.add("never the quote wall", never="quote_wall", all_=True)
    s12, _ = TS.add("calm piano music", "sound", all_=True)
    bp12 = TS.block("zt_read", "plan", root("zt_read"))
    sp12 = os.path.join(root("zt_read"), TS.SNAP)
    rd12 = json.load(open(sp12, encoding="utf-8")).get("read") or {}
    pl12 = [it["id"] for it in TS.snapshot("zt_read", root("zt_read"), write=False)["items"] if it["area"] != "sound"]
    g12, c12 = (rd12.get("plan") or {}).get("got") or [], (rd12.get("plan") or {}).get("cut") or []
    ok(set(rd12) == {"plan"} and g12 + c12 == pl12 and g12[0] == n12["id"] and c12 and s12["id"] not in g12 + c12
       and bp12.count("\n- ") == len(g12),
       f"a plan block notes in the snapshot what it got (inside its cap: {len(g12)}) and what its cap cut ({len(c12)})")
    TS.block("zt_read", "graphics", root("zt_read"), record=False)
    TS.block("zt_read", "show", root("zt_read"))
    rd12 = json.load(open(sp12, encoding="utf-8")).get("read") or {}
    ok(set(rd12) == {"plan"}, "a look (record=False, the console's `block`) and show note nothing")
    nv12 = TS.never("zt_read", root("zt_read"), base={"quote_wall"})
    nv12b = TS.never("zt_read", root("zt_read"), known=lambda n: False)
    rd12 = json.load(open(sp12, encoding="utf-8")).get("read") or {}
    ok(nv12 == set() and nv12b == {"quote_wall"} and rd12["never"] == {"got": [n12["id"]], "base": [], "unknown": [n12["id"]]},
       "never(): the style's base templates stay out of the set; a name no template has is noted unknown (done never says applied)")
    TS.refresh("zt_read", root("zt_read"))
    ok(set(json.load(open(sp12, encoding="utf-8")).get("read") or {}) == {"plan", "never"},
       "refresh keeps what the readers got (a line planned before is still in its plan.json)")
finally:
    SL._own_style = own0
    for s_ in CLI_SLUGS:
        shutil.rmtree(os.path.join(ROOT, "projects", s_), ignore_errors=True)
    shutil.rmtree(TMP, ignore_errors=True)

print(("ALL OK" if not BAD else f"FAILED {len(BAD)} of") + f" ({N[0]} checks)")
for b in BAD:
    print("  -", b)
sys.exit(1 if BAD else 0)
