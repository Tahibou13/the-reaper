"""NICHE STUDY selftest (studio/nichestudy.py, Reaper Intelligence 2a - BETA behind studio.flags.reaper_style, off): offline - no
YouTube call, no download, temp folders only (YTA_NICHESTUDY_DIR, user_styles in a temp folder); this PC's feeds, studies and
channels replaced by fixtures.
  1. off: every verb refuses in one line, start() raises NSError("off"), nothing written; app.status's NICHE STUDY line is ""
  2. the key and the label: --niche gives "niche:<words>" and the member's words; a matched My feeds section gives "feed:<id>" and
     its top 2 niche words - never the section's name when it is its seed channel's, never a word of a channel's name
  3. the picks: never the member's own channels, a Short, a host / facecam video; 3 channels = one each, 2 = 2 + 1 (never 2 parts of
     one series), 1 = its top 3
  4. where the videos come from, in order: a study, a measured style, the member's links, the video's channel's section, the
     matched section, a Niche Finder search, nothing (--find: one demand search) - each first one that has something wins
  5. the summary line: the numbers + the member's niche words only, never a channel or a title
  6. a study a video STARTED is found by that video (wait / show <slug>) - its first real run
  7. a step Windows refused a file for is tried once more; a second refusal stops with a plain line
  8. a Full study after a Faster one fetches its own windows (its Full run on this PC)
  9. user_styles.requests() never lists a study folder (studies=True does)
  11. the member's own channel (options.my_channel): never a link, a measured style or a pick of theirs; a linked channel's
      My feeds section never overrides the niche words they typed
Run: python tools/nichestudy_selftest.py"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILED.append(what)


TMP = tempfile.mkdtemp(prefix="ns_selftest_")
os.environ["YTA_NICHESTUDY_DIR"] = os.path.join(TMP, "nichestudy")
os.environ["YTA_REAPER_STYLE"] = "0"              # released ON 2026-11-24: section 1 tests the PC switch off
from studio import nichestudy as NS, user_styles as U   # noqa: E402
from studio import flags as FL                          # noqa: E402
U_DIR0 = U.DIR
saved = {k: getattr(NS, k) for k in ("_sections", "_feed_cands", "_own_cids", "_video_kind", "_nf_runs", "_nf_match", "_measured", "_nf_cands",
                                    "_fresh_study", "_job", "_words", "_target_dur", "_ap_cid", "_linked_cid", "_skip_ids", "_read",
                                     "_my_cid", "_upd")}
try:
    print("1. off: nothing runs, nothing is written")
    U.DIR = os.path.join(TMP, "user_styles")
    os.makedirs(U.DIR, exist_ok=True)
    ok(not FL.reaper_style(), "the flag is off by default (YTA_REAPER_STYLE=0)")
    outs = []
    for argv in (["list"], ["run", "_vid"], ["find", "_vid"], ["wait", "_vid"], ["show", "_vid"]):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                NS.main(argv)
            except SystemExit:
                pass
        outs.append(buf.getvalue().strip())
    ok(all("is off on this PC" in o and o.count("\n") == 0 for o in outs), f"every verb refuses in one line ({outs[0]!r})")
    try:
        NS.start("_vid", job={"options": {"compose": True}})
        ok(False, "start() refuses while off")
    except NS.NSError as e:
        ok(getattr(e, "code", None) == "off", f"start() raises NSError('off') ({e})")
    ok(not os.listdir(U.DIR) and not os.path.exists(os.environ["YTA_NICHESTUDY_DIR"]), "nothing written while off")
    from app import status as ST
    ok(ST.niche_study_line("_vid", {"options": {}}) == "", "app.status: no NICHE STUDY line while off (the niche check as before)")

    print("2. the key and the label")
    SECS = [{"id": "s1", "name": "Barndo Central", "channel": "Barndo Central", "words": ["barndo", "yachts", "trawlers", "nordhavn"]},
            {"id": "s2", "name": "My cooking", "channel": "Chef Zed", "words": ["recipes", "cooking", "chef"]}]
    k1 = NS._niche("_vid", {"options": {}}, niche="Trawler  yachts", secs=SECS)
    ok(k1["key"].startswith("niche:") and k1["label"] == "Trawler yachts" and k1["member"],
       f"--niche: the key niche:<its words>, the member's own words as the label ({k1['key']}, {k1['label']!r})")
    NS._words = lambda slug: [{"w": w} for w in "yachts trawlers cross oceans yachts trawlers nordhavn".split()]
    k2 = NS._niche("_vid", {"title": "Why trawlers cross oceans", "options": {}}, secs=SECS)
    lab2 = NS._section_label(k2["sec"]) if k2["sec"] else ""
    ok(k2["key"] == "feed:s1" and k2["sec"] and k2["sec"]["id"] == "s1" and "barndo" not in lab2.lower() and "central" not in lab2.lower()
       and lab2.split() == ["yachts", "trawlers"],
       f"no niche named: the matched section's key; its label = its top 2 niche words, never its seed channel's name ({lab2!r})")
    lz = NS._section_label({"name": "Chef Zed", "channel": "Chef Zed", "words": ["chef", "zed", "recipes", "baking"]})
    ok(lz == "recipes baking",
       f"a section named after its seed channel: no word of that channel's name in the label ({lz!r})")

    print("3. the picks")
    NS._video_kind = lambda it: it.get("vk")
    now = time.time()
    C = lambda i, cid, x=3.0, dur=1200, age=30, **kw: dict({"id": i, "cid": cid, "title": f"video {i}", "views": 50000, "x": x, "xn": x,
                                                           "dur": dur, "age_days": age, "vph": 100.0 - len(str(i))}, **kw)
    own = {"OWN"}
    ok(NS._usable(C("a", "OWN"), own, now) is None and NS._usable(C("b", "c1", short=True), own, now) is None
       and NS._usable(C("c", "c1", dur=40), own, now) is None and NS._usable(C("d", "c1", vk="facecam"), own, now) is None
       and NS._usable(C("e", "c1"), own, now) is not None,
       "never the member's own channel, a Short, a clip under a minute, a host / facecam video; a long-form winner is usable")
    three = NS._choose([C("a1", "c1", 9), C("a2", "c1", 8), C("b1", "c2", 3), C("c1v", "c3", 2.5)], dur=1200)
    ok(sorted(v["cid"] for v in three["videos"]) == ["c1", "c2", "c3"] and three["channels"] == 3,
       f"3 channels known: one video each ({[v['id'] for v in three['videos']]})")
    two = NS._choose([C("a1", "c1", 9, title="Ocean crossings part 1"), C("a2", "c1", 8, title="Ocean crossings part 2"),
                      C("a3", "c1", 5, title="Why hulls crack"), C("b1", "c2", 3)], dur=1200)
    ids2 = [v["id"] for v in two["videos"]]
    ok(len(ids2) == 3 and "b1" in ids2 and not ("a1" in ids2 and "a2" in ids2),
       f"2 channels: 2 + 1, never two parts of one series ({ids2})")
    one = NS._choose([C("a1", "c1", 9), C("a2", "c1", 8), C("a3", "c1", 5), C("a4", "c1", 4)], dur=1200)
    ok([v["id"] for v in one["videos"]] == ["a1", "a2", "a3"] and one["channels"] == 1 and one["one_channel"] == "c1",
       "1 channel: its top 3")

    print("4. where the videos come from, in order")
    NS._own_cids = lambda: set()
    NS._target_dur = lambda slug, job: 1200
    NS._skip_ids = lambda key: set()
    NS._sections = lambda: SECS
    NS._ap_cid = lambda job: None
    NS._linked_cid = lambda: None
    NS._nf_match = lambda words, member: None
    NS._measured = lambda k, o, own: None
    NS._fresh_study = lambda key, eff: None
    NS._feed_cands = lambda sec, own_, now_, skip=(): [C("f1", "c7", 4), C("f2", "c8", 3), C("f3", "c9", 2.2)] if sec["id"] == "s1" else []
    J = {"title": "Why trawlers cross oceans", "options": {}}
    r5 = NS.refs("_vid", job=J)
    ok(r5["source"] == "my_feeds" and len(r5["videos"]) == 3, f"the matched My feeds section ({r5['source']})")
    NS._ap_cid = lambda job: "CHAN"
    SECS.append({"id": "s3", "name": "Mine", "channel": "Mine", "cid": "CHAN", "words": ["yachts"]})
    NS._feed_cands = lambda sec, own_, now_, skip=(): ([C("g1", "c4", 4), C("g2", "c5", 3), C("g3", "c6", 2.2)] if sec["id"] == "s3" else
                                                     [C("f1", "c7", 4)])
    r4 = NS.refs("_vid", job=J)
    ok(r4["source"] == "channel_feed" and [v["id"] for v in r4["videos"]] == ["g1", "g2", "g3"],
       f"the video's channel's own section comes first ({r4['source']})")
    r3 = NS.refs("_vid", job=J, links=["https://www.youtube.com/watch?v=abcdefghijk"])
    ok(r3["source"] == "links" and r3["videos"] and r3["videos"][0]["id"] == "abcdefghijk", "the member's links come before both")
    NS._measured = lambda k, o, own: {"id": "style_x", "videos": [{"id": "m1"}]}
    r2 = NS.refs("_vid", job=J)
    ok(r2["source"] == "measured", "a style this PC measured for the niche comes before the video's channel and the sections (the "
                                   "member's own --links come before it: section 10)")
    NS._fresh_study = lambda key, eff: {"id": "ns_0123456789", "label": "trawlers", "videos": [{"id": "s1v", "cid": "c1"}]}
    r1 = NS.refs("_vid", job=J, niche="trawlers")
    ok(r1["source"] == "study" and r1["study"] == "ns_0123456789", "a fresh study of the niche comes first (no download)")
    r1b = NS.refs("_vid", job=J, niche="trawlers", again=True)
    ok(r1b["source"] != "study", "--again: never the study already made")
    NS._fresh_study = lambda key, eff: None
    NS._measured = lambda k, o, own: None
    NS._ap_cid = lambda job: None
    NS._feed_cands = lambda sec, own_, now_, skip=(): []
    NS._sections = lambda: []
    r7 = NS.refs("_vid", job={"title": "x", "options": {}}, niche="deep sea fish")
    r7f = NS.refs("_vid", job={"title": "x", "options": {}}, niche="deep sea fish", find=True)
    ok(r7["source"] is None and "nothing on this PC" in r7["why"] and r7f["source"] == "demand" and r7f["find"] == "deep sea fish",
       "nothing known: said (the console asks for links once); --find: one demand search of the member's words")

    print("5. the summary line")
    st = {"label": "trawlers", "measured": {"videos": 3, "channels": 2}, "pace": {"shot_median": 4.4}, "graphics": {"share": 0.3},
          "lines": {"numbers": {"lines": 17, "with": 4, "kinds": {"labels": 1}}},
          "videos": [{"id": "v1", "channel": "ZZChannel Name", "title": "ZZ A Title"}]}
    ln = NS.line(st)
    ok(ln.startswith("your trawlers niche (3 videos, 2 channels measured)") and "4.4 s" in ln and "30 %" in ln
       and "ZZ" not in ln and ln.count(".") >= 1,
       f"one plain sentence: numbers + the member's niche words, never a channel or a title ({ln!r})")

    print("6. a study a video STARTED is found by that video")
    os.makedirs(os.path.join(U.DIR, "ns_0a1b2c3d4e"), exist_ok=True)
    NS._read = lambda nm: {"niche_study": {"slug": "_vid", "started": 5.0}} if nm == "ns_0a1b2c3d4e" else None
    ok(NS._resolve("_vid", job={"options": {}}) == "ns_0a1b2c3d4e" and NS._resolve("_other", job={"options": {}}) != "ns_0a1b2c3d4e",
       "wait / show <slug>: the study that video started (its request's slug), never another video's")

    print("7. Windows refusing a file")
    calls = []

    def flaky(ns, again):
        calls.append(1)
        if len(calls) == 1:
            raise ImportError("DLL load failed while importing _utils: (blocked)")
    ok(NS._dll_refused(ImportError("DLL load failed while importing _x")) and not NS._dll_refused(ValueError("x")),
       "a 'DLL load failed' error is a refused file")
    NS._read = lambda nm: {"niche_study": {"plan": ["summary"], "label": "trawlers"}}
    upd0, fn0 = NS._upd, NS.STEP_FN.get("summary")
    seen = []
    NS._upd = lambda ns, detail=None, **kv: seen.append(kv)
    try:
        NS.STEP_FN["summary"] = flaky
        with contextlib.redirect_stdout(io.StringIO()) as o7:
            done7 = NS._steps("ns_0a1b2c3d4e", False, ["x"])
        calls.clear()
        NS.STEP_FN["summary"] = lambda ns, again: (_ for _ in ()).throw(ImportError("DLL load failed while importing _y: bloqué"))
        with contextlib.redirect_stdout(io.StringIO()) as o8:
            done8 = NS._steps("ns_0a1b2c3d4e", False, ["x"])
    finally:
        NS._upd, NS.STEP_FN["summary"] = upd0, fn0
    stop8 = next((kv for kv in seen if kv.get("state") == "stopped"), {})
    ok(done7 is True and "trying the step once more" in o7.getvalue() and done8 is False
       and "run the study again" in str(stop8.get("error")) and "bloqu" not in str(stop8.get("error")),
       f"refused once: the step runs again and the study goes on; twice: it stops with a plain line, never the OS text "
       f"({str(stop8.get('error'))[:80]!r})")
    NS._read = saved["_read"]

    print("8. a Full study after a Faster one fetches its own windows")
    from studio import chananalyze as CA9, reapchannel as RC9
    h0, have0 = CA9._has_files, RC9._have
    asked = []
    try:
        CA9._has_files = lambda ns, p: bool(p.get("files_here"))
        RC9._have = lambda ns, p, want, wins, reuse=False: (asked.append((want, reuse)) or (p.get("full_here") and ["x"]) or None)
        ch9 = {"picks": [{"n": 1}, {"n": 2}, {"n": 3}], "n": 3}
        P_ = lambda **kw: dict({"n": 1, "dur": 1200}, **kw)
        ok(NS._windows_fit("ns_0a1b2c3d4e", P_(files_here=True), ch9, True)
           and not NS._windows_fit("ns_0a1b2c3d4e", P_(files_here=True), ch9, False)
           and NS._windows_fit("ns_0a1b2c3d4e", P_(files_here=True, full_here=True), ch9, False)
           and not NS._windows_fit("ns_0a1b2c3d4e", P_(), ch9, True)
           and asked and all(r for _w, r in asked),
           "Faster: any windows there serve it; Full: only windows that fit the Full plan (reapchannel's own rule, a bigger plan "
           "kept) - a Faster study's windows are fetched again at the Full plan (its Full run on this PC)")
    finally:
        CA9._has_files, RC9._have = h0, have0

    print("10. its lenses: never a link as a label, the newest study, an empty study, the member's links, plain stop lines")
    ok(NS._seed_words({"seed": "https://www.youtube.com/@SomeCreator"}) == "" and NS._seed_words({"seed": "@somecreator"}) == ""
       and NS._seed_words({"seed": "deep sea creatures", "ref": "UCxyz"}) == "" and NS._seed_words({"seed": "deep sea creatures"})
       == "deep sea creatures", "a Niche Finder search typed as a link (or with a channel ref) gives no words for a label / key")
    NS._sections = lambda: []
    NS._ap_cid = lambda job: None
    NS._measured = lambda k, o, own: None
    NS._fresh_study = lambda key, eff: None
    NS._feed_cands = lambda sec, own_, now_, skip=(): []
    NS._nf_match = lambda words, member: {"seed": "https://www.youtube.com/@SomeCreator", "query": "SomeCreator titles"}
    NS._nf_cands = lambda rep, own_, now_, skip=(): [C("n1", "c1", 4), C("n2", "c2", 3), C("n3", "c3", 2.2)]
    NS._words = lambda slug: [{"w": w} for w in "abyssal fish glow abyssal fish".split()]
    r10 = NS.refs("_vid10", job={"title": "Glowing fish of the abyss", "options": {}})
    ok(r10["source"] == "niche_finder" and "http" not in r10["label"] and "@" not in r10["label"] and "somecreator" not in
       r10["label"].lower() and "somecreator" not in r10["key"].lower(),
       f"a link-seeded Niche Finder source: the label + key from the video's own words, never the link ({r10['label']!r}, {r10['key']})")
    NS._nf_cands = saved.get("_nf_cands", NS._nf_cands)
    NS._nf_match = lambda words, member: None
    ok(NS._section_label({"name": "Fish things", "channel": "Ocean Pro", "words": ["deepdive", "fish", "abyss"]}, ["Deepdive Studios"])
       == "fish abyss", "a section's label leaves out every channel name of its feed (avoid)")
    ok(NS.label_words("your niche") == "" and NS.label_words("yachts") == "yachts"
       and "your your" not in NS.line({"label": "your niche", "measured": {"videos": 1, "channels": 1}}),
       "the fallback label never writes 'your your niche niche'")
    NS._measured = lambda k, o, own: {"id": "style_x", "videos": [{"id": "m1"}]}
    r10b = NS.refs("_vid10", job={"title": "x", "options": {}}, links=["https://www.youtube.com/watch?v=abcdefghijk"])
    ok(r10b["source"] == "links", "the member's explicit --links come before a style this PC measured")
    NS._measured = lambda k, o, own: None
    import studio.nichestudy as NSm
    ix0, st0_ = NSm._index, NSm._started
    try:
        NSm._index = lambda: {"niche:old": {"id": "ns_aaaaaaaaaa", "made": 10.0, "slugs": ["_vid10"]}}
        NSm._started = lambda slug: {"_ns": "ns_bbbbbbbbbb", "started": 20.0, "key": "niche:new"} if slug == "_vid10" else {}
        ok(NS._resolve("_vid10", job={"options": {}}) == "ns_bbbbbbbbbb", "a video's NEWEST study (started after the indexed one) wins")
    finally:
        NSm._index, NSm._started = ix0, st0_
    from studio import chananalyze as CA10
    sm0, put0, rd0 = NS.summary, NS._index_put, NS._read
    puts = []
    try:
        NS._read = lambda ns: {"niche_study": {"key": "niche:x", "slug": "_vid10", "source": "my_feeds"}}
        NS.summary = lambda src, out=None: {"measured": {"videos": 0, "channels": 0}, "videos": [{"id": "t1", "left_out": True}]}
        NS._index_put = lambda key, entry: puts.append((key, entry)) or entry
        try:
            NS._s_summary("ns_cccccccccc", False)
            stopped = None
        except CA10._Stop as e:
            stopped = e.code
    finally:
        NS.summary, NS._index_put, NS._read = sm0, put0, rd0
    ok(stopped == "no_videos" and puts and "skip" in puts[0][1] and "made" not in puts[0][1],
       "a study that measured nothing stops (no_videos), its picks skipped next time - never indexed as fresh")
    upd1, seen1 = NS._upd, []
    try:
        NS._upd = lambda ns, detail=None, **kv: seen1.append(kv)
        with contextlib.redirect_stdout(io.StringIO()):
            NS._stop("ns_cccccccccc", "pick", ValueError("ERROR: https://www.youtube.com/@SomeCreator/videos: HTTP 404"))
    finally:
        NS._upd = upd1
    ok(seen1 and "youtube" not in str(seen1[0].get("error")).lower() and "run it again" in str(seen1[0].get("error")),
       f"a stop line a member reads: one plain sentence, never the raw error's link ({str(seen1[0].get('error'))[:70]!r})")
    os.environ["YTA_REAPER_STYLE"] = "1"
    fv0, st1 = NS.for_video, NS.state
    try:
        NS.state = lambda x, job=None: {"state": "done", "line": "-"}
        NS.for_video = lambda slug, job=None: {"label": "yachts", "made": time.time(), "measured": {"videos": 3, "channels": 1}}
        l10 = ST.niche_study_line("_vid10", {"options": {}})
    finally:
        NS.for_video, NS.state = fv0, st1
        os.environ["YTA_REAPER_STYLE"] = "0"
    ok(l10.startswith("NICHE STUDY: your yachts niche") and "costs nothing" in l10,
       f"the niche check sees a study the video started (--niche): its line, never a 2nd study ({l10[:60]!r})")
    from studio import reapchannel as RC10
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            RC10.main(["pick", "ns_cccccccccc", "--videos", "abcdefghijk"])
        pv = None
    except SystemExit as e:
        pv = str(e.code)
    ok(pv is not None and "off on this PC" in pv, f"reapchannel pick --videos refuses while the niche study is off ({pv!r})")

    print("9. a study folder is never a style")
    os.makedirs(os.path.join(U.DIR, "plain_style"), exist_ok=True)
    json.dump({"id": "plain_style", "status": "waiting"}, open(os.path.join(U.DIR, "plain_style", "request.json"), "w", encoding="utf-8"))
    json.dump({"id": "ns_0a1b2c3d4e", "status": "study", "niche_study": {"state": "done"}},
              open(os.path.join(U.DIR, "ns_0a1b2c3d4e", "request.json"), "w", encoding="utf-8"))
    ids0 = [r.get("id") for r in U.requests()]
    ids1 = [r.get("id") for r in U.requests(studies=True)]
    ok("ns_0a1b2c3d4e" not in ids0 and "plain_style" in ids0 and "ns_0a1b2c3d4e" in ids1,
       "user_styles.requests() leaves the study out; studies=True lists it")

    print("11. the member's own channel (options.my_channel): never studied, never over the niche words they typed")
    OWN11, MC11 = "UC" + "m" * 22, "https://www.youtube.com/@zzme"
    NS._my_cid = lambda link: OWN11 if link else None      # (never nichefinder.resolve here: no YouTube call)
    NS._sections = lambda: []
    NS._ap_cid = lambda job: None
    NS._linked_cid = lambda: None
    NS._measured = lambda k, o, own: None
    NS._fresh_study = lambda key, eff: None
    NS._feed_cands = lambda sec, own_, now_, skip=(): []
    NS._nf_match = lambda words, member: None
    o11 = {"compose": True, "niche_refs": ["https://www.youtube.com/@ZZme/videos"], "my_channel": MC11}
    r11 = NS.refs("_vid11", job={"title": "x", "options": o11})
    r11b = NS.refs("_vid11", job={"title": "x", "options": dict(o11, niche_refs=o11["niche_refs"] + ["https://www.youtube.com/@zzcomp"])})
    ok(r11["source"] != "links" and r11b["source"] == "links" and r11b["links"] == ["https://www.youtube.com/@zzcomp"],
       f"a channel to learn from that is the member's own is dropped - none left: the next sources ({r11['source']}, {r11b['links']})")
    NS._sections = lambda: SECS
    NS._linked_cid = lambda: "CHAN"
    NS._feed_cands = lambda sec, own_, now_, skip=(): [C("g1", "c4", 4), C("g2", "c5", 3), C("g3", "c6", 2.2)] if sec["id"] == "s3" else []
    JT = {"title": "Why trawlers cross oceans", "options": {}}
    s4a = NS.refs("_vid11", job=JT)["source"]
    s4b = NS.refs("_vid11", job=JT, niche="yachts")["source"]
    NS._ap_cid = lambda job: "CHAN"
    s4c = NS.refs("_vid11", job=JT, niche="yachts")["source"]
    NS._ap_cid, NS._linked_cid = (lambda job: None), (lambda: None)
    ok(s4a == "channel_feed" and s4b != "channel_feed" and s4c == "channel_feed",
       f"the linked channel's section only when the member named no niche words; an Autopilot video's channel always ({s4a}, {s4b}, {s4c})")
    sid11 = "zz_deep_me"
    files11 = {"request.json": {"id": sid11, "name": "ZZ Deep", "niche": "deep sea yachts", "status": "waiting", "created": time.time()},
               "channel.json": {"channel": {"id": "UC" + "z" * 22, "name": "ZZ Me", "url": "@zzme"},
                                "picks": [{"n": 1, "id": "zzvid000001", "title": "ZZ a title", "dur": 900, "x": 3.0}]},
               "research/channel_style.json": {"analysed": 1.0}, "research/.frames/frames.json": {}}
    for rel, obj in files11.items():
        p11 = os.path.join(U.DIR, sid11, *rel.split("/"))
        os.makedirs(os.path.dirname(p11), exist_ok=True)
        with open(p11, "w", encoding="utf-8") as fh:
            json.dump(obj, fh)
    k11 = {"words": ["deep", "sea", "yachts"], "member": True, "sec": None}
    m_own, m_any = saved["_measured"](k11, {"my_channel": "@zzme"}, set()), saved["_measured"](k11, {}, set())
    ok(m_own is None and (m_any or {}).get("id") == sid11,
       f"a style this PC measured on the member's own channel never stands for their niche ({(m_own or {}).get('id')}, "
       f"{(m_any or {}).get('id')})")
    from studio import reapchannel as RC11, chananalyze as CA11
    keep11 = (RC11.pick, RC11._cj, RC11.pick_videos)
    ST11, calls11 = {}, []
    try:
        NS._read = lambda ns: {"niche_study": dict(ST11)}
        NS._job = lambda slug: {"options": {"my_channel": MC11}} if slug == "_vid11" else {}
        NS._upd = lambda ns, detail=None, **kv: None
        RC11._cj = lambda sid: {"channel": {"id": OWN11, "name": "ZZ Me"}, "picks": []}
        RC11.pick = lambda *a, **kw: calls11.append(("pick", a, kw))
        RC11.pick_videos = lambda *a, **kw: calls11.append(("pick_videos", a, kw))
        ST11.update(slug="_vid11", source="links", label="yachts", key="niche:yachts", refs={"links": [MC11], "videos": []})
        try:
            NS._s_pick("ns_dddddddddd", True)
            e11 = None
        except CA11._Stop as ex:
            e11 = ex
        ok(e11 is not None and e11.code == "no_videos" and "your own channel" in str(e11),
           f"a lone channel link that turns out to be the member's own channel stops in one plain line ({e11})")
        ST11.clear()
        ST11.update(slug="_vid11", source="my_feeds", label="yachts", key="feed:s1",
                    refs={"videos": [{"id": "o1", "cid": OWN11}, {"id": "f2", "cid": "c8"}, {"id": "f3", "cid": "c9"}],
                          "bench": [{"id": "o4", "cid": OWN11}, {"id": "f5", "cid": "c10"}], "one_channel": None})
        calls11.clear()
        NS._s_pick("ns_dddddddddd", True)
        pv11 = [(a, kw) for n, a, kw in calls11 if n == "pick_videos"]
        a0, kw0 = pv11[0] if pv11 else ((), {})
        ids11 = [v.get("id") for v in (a0[1] if len(a0) > 1 else kw0.get("videos") or [])]
        bench11 = [v.get("id") for v in kw0.get("bench") or []]
        ok(ids11 == ["f2", "f3"] and bench11 == ["f5"],
           f"a My feeds pick: the member's own channel's videos are left out before they are picked ({ids11}, bench {bench11})")
    finally:
        RC11.pick, RC11._cj, RC11.pick_videos = keep11
        NS._read, NS._job, NS._upd = saved["_read"], saved["_job"], saved["_upd"]
except Exception as e:                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    for k, v in saved.items():
        setattr(NS, k, v)
    U.DIR = U_DIR0
    os.environ.pop("YTA_NICHESTUDY_DIR", None)
    shutil.rmtree(TMP, ignore_errors=True)

print("12. the member's own channel from this PC's caches only (_my_cid_cached: a UC link, the handle map, a known video)")
_NF_TMP = tempfile.mkdtemp(prefix="yta_ns_mine_")
try:
    from studio import nichefinder as _NF
    _cache0 = _NF.CACHE
    _NF.CACHE = _NF_TMP
    _own_id = "UC" + "m" * 22
    os.makedirs(os.path.join(_NF_TMP, "videos"), exist_ok=True)
    json.dump({"https://www.youtube.com/@zzme": _own_id}, open(os.path.join(_NF_TMP, "handles.json"), "w", encoding="utf-8"))
    json.dump({"cid": _own_id}, open(os.path.join(_NF_TMP, "videos", "zzvid000001.json"), "w", encoding="utf-8"))
    ok(NS._my_cid_cached("https://www.youtube.com/channel/" + _own_id) == _own_id, "a /channel/UC link gives its id")
    ok(NS._my_cid_cached("@zzme") == _own_id and NS._my_cid_cached("https://www.youtube.com/@ZZme/") == _own_id,
       "an @handle (any case, a trailing slash) gives the id the handle map holds")
    ok(NS._my_cid_cached("https://youtu.be/zzvid000001") == _own_id, "a video the caches know gives its channel")
    ok(NS._my_cid_cached("@zzsomeoneelse") is None and NS._my_cid_cached("") is None and NS._my_cid_cached("https://example.com/x") is None,
       "unknown / empty / not YouTube: None - and never a YouTube call")
finally:
    _NF.CACHE = _cache0
    shutil.rmtree(_NF_TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not FAILED else 'FAILED: ' + str(len(FAILED)) + ' of ' + str(N[0])} ({N[0]} checks)")
sys.exit(1 if FAILED else 0)
