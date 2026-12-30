"""Channel Autopilot - FACECAM WINNERS (Papa Tahibou TALL 2026-11-10: "facecam channels are cooking ... if it works for them we can rematch in
faceless style"). A facecam creator's commentary / news / breakdown video is an idea (its subject remade faceless) and a yardstick;
only a creator's OWN LIFE ("I bought my dream house", "my wife and kids") is a "host" and dropped. No network (every socket connect
raises), no YouTube (Script Reaper's fetch raises unless a check replaces it), every file in a temp folder.

  .venv\\Scripts\\python.exe tools\\autopilot_facecam_selftest.py     -> "ALL OK (N checks)" or the first failed check
  AF_ALL=1 ... report every failed check instead of stopping at the first (e.g. to see what the code before this change fails)

1. script_kind on synthetic transcripts (our own words): a news commentary in a host's voice -> facecam (before: host); a dream
   house / wife-and-kids vlog -> host; a narrated text -> faceless; a narrated doc quoting "my family" twice -> faceless; ONE stray
   "my home" + one "I tried" in a short card ranking -> facecam (2 hits at least); "in my life" / "my whole life", "our friends at
   <sponsor>" and "we got a new trailer" never count as a creator's own life.
2. the real transcripts cached on this PC (script_lab/sources/<id>/transcript.txt, skipped when absent): TGG kqGKEVdC5k4, Hollow
   hO_LmY3lgng, GrandGecko hqJTNzRkVms -> facecam; GTAbites j2YjKjf_re4 -> faceless.
3. faceless.json: check_scripts stores facecam with the personal stats + the "v" mark; a first-person title is a host without a
   read; an OLD "host" entry is re-kinded from its cached transcript ONCE (no YouTube: fetch raises), a cached vlog stays host, no
   cached transcript = the old verdict stays (re-kinded once the transcript is there and the file changes); a channel is a host only
   from 2+ PERSONAL host videos (2 facecam ones or 2 unmarked old verdicts never).
4. every call site: niche_winners, ideas (checked, the why line, the topic tells the writer to make it faceless and never use the
   creator's opinions as facts), the making step's choice, the bell and the page's winners keep a facecam winner and drop the vlog;
   the THUMBNAIL yardsticks skip both (Autopilot's thumbnail check, studio.thumbnail's ranking and winners - also the run's own
   facecam idea); a new channel's format comes from a narrated winner first, a facecam-only niche from its best facecam winner with
   the faceless note."""
import os, sys, shutil, socket, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="ap_facecam_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")     # before studio.autopilot is imported: its files live here
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "script_lab")        # the Script Reaper's cache (sources/<id>/transcript.txt) too
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["YTA_NO_YT_LOCK"] = "1"


def _no_net(*a, **k):
    raise RuntimeError("a network call in the facecam selftest")


socket.socket.connect = _no_net                                        # nothing here may reach YouTube (or anything else)
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net
socket.getaddrinfo = _no_net

from studio import autopilot as AP, nichefeed as NFD, scripter as SC, apthumbs as APT, netproxy as NP, thumbnail as TH   # noqa: E402

N, FAILS = [0], []
ALL = bool(os.environ.get("AF_ALL"))
FV = getattr(AP, "FACELESS_V", 2)                      # (getattr: AF_ALL=1 also runs against the code before this change)
WHY = getattr(AP, "FACECAM_WHY", "a facecam creator's video: its subject remade faceless (narration + footage, no host)")


def ok(cond, what):
    N[0] += 1
    if not cond:
        if not ALL:
            raise SystemExit(f"FAILED: {what}")
        FAILS.append(what)
        print(f"  FAILED  {what}")
        return
    print(f"  ok  {what}")


def no_fetch(url, with_channel=True):
    raise AssertionError(f"a YouTube read in the facecam selftest: {url}")


SC.fetch = no_fetch
NP.lanes = lambda every=False: []                                       # no download proxies (the bell's proxy notice stays quiet)
NP.proxy_rows = lambda *a, **k: []
AP.my_voices, AP.styles, AP.short_styles, AP.heavy_jobs = (lambda: []), (lambda: []), (lambda: []), (lambda: 0)
TH.PROJ, TH.LAB = os.path.join(TMP, "projects"), SC.LAB

# ------------------------------------------------------------------ the transcripts (our own words, nobody's real script)
COMMENTARY = ("hey guys welcome back to the channel. so rockstar just dropped a brand new trailer and there is a lot to talk about "
              "today. i went through it frame by frame and i think this is the biggest look at the map we have had so far. we got a "
              "new look at the beach area, and honestly i did not expect it. let's talk about the cars first, because i counted at "
              "least twelve new models. now, we don't know yet if these are all drivable, but i think most of them will be. we also "
              "got a short clip of the police chase, and i love how the camera follows the helicopter. rockstar confirmed the release "
              "date again, so that is locked in. i made a short about the weather last week, and this trailer shows the storm system "
              "again. if you look at the left side of the screen you can see the radio tower. what do you guys think? let me know in "
              "the comments. i will be covering the soundtrack in the next video, so make sure you are subscribed. ") * 3
VLOG = ("hey guys welcome back. so we finally did it, we bought our dream house. my wife and i have been looking for two years, and "
        "our kids could not believe it when we told them. this is my kitchen, and this is where my wife wants the big table. we moved "
        "in last weekend and my dad helped us carry everything. my kids already picked their rooms. honestly i never thought i would "
        "own a house like this. i quit my job last year to do youtube full time, so this means everything to my family. our dog loves "
        "the garden already. we spent the whole first night in the living room on mattresses because the beds had not arrived yet. "
        "thank you so much for watching and supporting my family. ") * 3
NARRATED = ("in 1931 the empire state building opened in new york after only four hundred and ten days of work. the crews worked in "
            "shifts of thousands, and the steel frame rose by more than four floors a week. the builders used a railway on each floor "
            "to carry materials, and every beam was numbered before it arrived. the depression had emptied the offices, and for years "
            "the tower was known as the empty state building. it still became the tallest building in the world for almost forty "
            "years. ") * 4
QUOTED = ("the manager arrived in manchester in november 1986 with a club in decline and a squad that drank too much. the first "
          "seasons were hard, the crowds were thin and the trophies did not come. years later he told an interviewer that my family "
          "did not want to move north at all. the board kept faith with him, and in 1990 a cup final replay changed everything. the "
          "youth team he built in those years would carry the club for a decade, and five of its players became internationals. by "
          "1999 the club had won the treble, a record no english side had reached before, and the city threw a parade for a whole "
          "day. he said in another interview that my family always came first, even in the worst months of that first winter. the "
          "stadium was rebuilt twice during his time, and the club became the richest in the world for a while. when he retired in "
          "2013 he had won thirty eight trophies, more than any other manager in the history of the english game. the training "
          "ground at carrington was built on his insistence, with pitches heated from below so the youth sides could play through "
          "the frost. scouts were sent to portugal, to norway and to south america, and the club signed players nobody else had "
          "watched. the dressing room feared his temper, and the newspapers called it the hairdryer. rivals came and went: arsenal "
          "built an unbeaten side, chelsea arrived with a new owner and a new fortune, and the city across town was bought by a "
          "royal family from abu dhabi. each time the club rebuilt the team around one or two young players and won again. the "
          "final title came in his last season, with a striker signed from arsenal scoring twenty six league goals. the statue "
          "outside the stadium was unveiled the year before he left, and the stand behind it already carried his name. ")
CARDS = ("okay so this is the one credit card i would never get. i see people recommend it all the time and i think it is a trap. "
         "the store card gives you ten percent off one purchase and then the interest rate is almost thirty percent. i tried to "
         "find one good reason to keep it and i could not. if you want a card for my home office or for anything else, pick a "
         "cashback card with no annual fee. i rank this one at the very bottom of the list, an f tier. the airline card is a b "
         "tier if you fly twice a year. the hotel card is a c tier for most people. i think the best one for beginners is the "
         "flat two percent card, because you never have to think about categories. let me know which card you use in the "
         "comments, and i will rank more of them in the next video. honestly i get asked about this every single day. ")
HYPE = ("what is going on everybody. this video is sponsored by our friends at nordvpn, more on them later. i have never seen anything "
        "like this in my life, the new trailer is insane. we got a new look at the city, we got new cars, and we got the first real "
        "look at the swamp. i have waited my whole life for a map like this. i think the police system is the biggest change, because "
        "the wanted level now remembers what you did. we just got confirmation that the game runs at thirty frames on base consoles. "
        "again, thanks to our friends over at nordvpn for sponsoring this video. honestly, the best trailer of my life. i will break "
        "down every single shot in the next video, so make sure you hit subscribe. what was your favourite moment? tell me below. ") * 2


def cache(vid, text):
    """a transcript in the (temp) Script Reaper cache, where fetch leaves it: script_lab/sources/<id>/transcript.txt"""
    os.makedirs(SC.D("sources", vid), exist_ok=True)
    open(SC.D("sources", vid, "transcript.txt"), "w", encoding="utf-8").write(text)


try:
    # -------------------------------------------------------------- 1. the detector
    print("1. script_kind: a creator's own life vs commentary on camera")
    k, m = AP.script_kind(COMMENTARY)
    ok(k == "facecam" and m.get("i", 0) >= 1.0 and m.get("personal") == 0 and m.get("pverbs") == 0,
       f"a news commentary in a host's voice (I {m.get('i')} / we {m.get('we')} per 100 words, no personal wording) is facecam "
       "(before: host)")
    k, m = AP.script_kind(VLOG)
    ok(k == "host" and m.get("personal", 0) >= 1.5 and m.get("pverbs", 0) >= 3,
       f"\"we bought our dream house / my wife / my kids\" is a creator's own life: host ({m.get('personal')} life nouns per 1,000)")
    ok(AP.script_kind(NARRATED)[0] == "faceless", "a narrated text is faceless")
    k, m = AP.script_kind(QUOTED)
    ok(k == "faceless" and m.get("personal", 0) >= 1.5,
       "a narrated doc quoting a manager's \"my family\" twice stays faceless (narration whatever it quotes)")
    k, m = AP.script_kind(CARDS)
    ok(k == "facecam" and 0 < m.get("personal", 0) and 0 < m.get("pverbs", 0),
       "ONE stray \"my home\" + one \"I tried\" in a 169-word card ranking is no personal video (2 hits at least - measured: 3.4 "
       "per 1,000 in a real credit-card Short)")
    k, m = AP.script_kind(HYPE)
    ok(k == "facecam" and m.get("personal") == 0 and m.get("pverbs") == 0,
       "\"in my life\", \"my whole life\", \"our friends at <sponsor>\" and \"we got ...\" never count as a creator's own life")
    ok(AP.script_kind("i bought my house " * 20)[0] == "unclear", "under 150 words: unclear, as before")

    # -------------------------------------------------------------- 2. the real transcripts on this PC
    print("2. the real transcripts measured 2026-11-10 (skipped when not cached on this PC)")
    REAL = {"kqGKEVdC5k4": ("facecam", "TGG's datamine video"), "hO_LmY3lgng": ("facecam", "Hollow's PS5 Pro video"),
            "hqJTNzRkVms": ("facecam", "GrandGecko's 2M-view guide (host-voiced: \"I'll get to that later\")"),
            "j2YjKjf_re4": ("faceless", "GTAbites' narrated video")}
    for vid, (want, what) in REAL.items():
        p = os.path.join(ROOT, "script_lab", "sources", vid, "transcript.txt")
        if not os.path.isfile(p):
            print(f"  skip  {vid} ({what}): no cached transcript on this PC")
            continue
        k, m = AP.script_kind(open(p, encoding="utf-8").read())
        ok(k == want, f"{what} {vid} -> {want} (I {m.get('i')} / we {m.get('we')} per 100 words, life nouns {m.get('personal')} / "
                      f"verbs {m.get('pverbs')} per 1,000)")

    # -------------------------------------------------------------- 3. faceless.json
    print("3. faceless.json: stored verdicts, the one-time re-kind, the channel rule")
    ok(AP.video_kind({"id": "zzfirst0001", "title": "I Bought The Cheapest Mansion In Miami"}, {}) == "host",
       "a first-person title (I bought) is a host without a read (unchanged)")
    real_fetch = SC.fetch

    def fake_fetch(url, with_channel=True):
        vid = url.rsplit("/", 1)[-1]
        cache(vid, {"newcam00001": COMMENTARY, "newvlog0001": VLOG}.get(vid, NARRATED))
        return SC.D("sources", vid)

    SC.fetch = fake_fetch
    try:
        AP.check_scripts([{"id": "newcam00001", "title": "GTA 6 Trailer Breakdown", "cid": "UC" + "c" * 22},
                          {"id": "newvlog0001", "title": "This Changed Everything", "cid": "UC" + "v" * 22}])
    finally:
        SC.fetch = real_fetch
    fd = AP.faceless_data()
    e = fd.get("newcam00001") or {}
    ok(e.get("kind") == "facecam" and e.get("v") == FV and "personal" in e and "pverbs" in e and e.get("i", 0) >= 1,
       "check_scripts stores a host-voiced commentary as facecam, with the personal stats and the version mark")
    ok((fd.get("newvlog0001") or {}).get("kind") == "host", "...and the vlog as host")

    CAM, CAM2, VLC = "UC" + "1" * 22, "UC" + "2" * 22, "UC" + "3" * 22

    def before(cid, title, i, we, words, kind="host"):    # an entry written by the code before 2026-11-10 (no personal stats, no "v")
        return {"kind": kind, "cid": cid, "title": title, "at": time.time() - 9 * 86400, "i": i, "we": we, "words": words}

    old = {"oldcam00001": before(CAM, "GTA 6 News", 2.3, 2.0, 555), "oldcam00002": before(CAM, "GTA 6 Map", 2.1, 1.9, 555),
           "oldvlog0001": before(VLC, "Our New Life", 9.2, 6.9, 393), "oldvlog0002": before(VLC, "Moving Day", 9.2, 6.9, 393),
           "nocache0001": before(CAM2, "GTA 6 Cars", 2.0, 2.0, 600), "nocache0002": before(CAM2, "GTA 6 Guns", 2.0, 2.0, 600),
           "oldnarr0001": before("UC" + "4" * 22, "The Tallest Tower", 0.1, 0.1, 900, kind="faceless")}
    AP._w(AP.FACELESS_J, old)
    for vid in ("oldcam00001", "oldcam00002"):
        cache(vid, COMMENTARY)
    for vid in ("oldvlog0001", "oldvlog0002"):
        cache(vid, VLOG)
    fd = AP.faceless_data()                            # fetch raises here: the re-kind reads the cache only
    on_disk = AP._j(AP.FACELESS_J, {})
    ok(on_disk["oldcam00001"]["kind"] == "facecam" and on_disk["oldcam00001"].get("v") == FV
       and on_disk["oldcam00001"].get("was") == "host" and on_disk["oldcam00001"]["title"] == "GTA 6 News",
       "an OLD host entry with a cached commentary transcript is re-kinded facecam on disk (no YouTube), its title and time kept")
    ok(on_disk["oldvlog0001"]["kind"] == "host" and on_disk["oldvlog0001"].get("v") == FV and "was" not in on_disk["oldvlog0001"],
       "...a cached personal vlog stays host (now measured: marked)")
    ok(on_disk["nocache0001"]["kind"] == "host" and "v" not in on_disk["nocache0001"] and on_disk["oldnarr0001"] == old["oldnarr0001"],
       "...no cached transcript: the old verdict stays, unmarked; a faceless entry is never touched")
    t1 = os.stat(AP.FACELESS_J).st_mtime_ns
    time.sleep(0.05)
    AP.faceless_data(); AP.faceless_data()
    ok(os.stat(AP.FACELESS_J).st_mtime_ns == t1, "the re-kind runs once: later reads never write the file again")
    ok(AP.video_kind({"id": "unread00001", "cid": CAM, "title": "GTA 6 Weather"}, fd) is None,
       "2 facecam videos never make their channel a host (an unread video of it is still to be checked)")
    ok(AP.video_kind({"id": "unread00002", "cid": CAM2, "title": "GTA 6 Boats"}, fd) is None,
       "2 OLD unmarked host verdicts (no transcript to re-read) never make their channel a host either")
    ok(AP.video_kind({"id": "unread00003", "cid": VLC, "title": "Tour Of The Garden"}, fd) == "host",
       "2 PERSONAL host videos make their channel a host (its unread videos are dropped without a read)")
    cache("nocache0001", COMMENTARY)                     # the transcript arrives later (the Script Reaper read it for a script)
    AP._w(AP.FACELESS_J, dict(AP._j(AP.FACELESS_J, {}), extra000001={"kind": "faceless", "cid": "UC" + "5" * 22, "v": FV}))
    ok(AP.faceless_data()["nocache0001"]["kind"] == "facecam",
       "...and is re-kinded once its transcript is on this PC and the file changed")

    # -------------------------------------------------------------- 4. every call site
    print("4. the call sites: ideas + yardsticks keep facecam, the thumbnail yardsticks skip it")
    CID, COMP = "UC" + "a" * 22, "UC" + "b" * 22
    AP._save_state({"channel": {"cid": CID, "name": "Vice Facts", "link": "https://www.youtube.com/@vicefacts",
                                "handle": "@vicefacts"}, "mode": "tracker", "tracking": False, "created": time.time()})
    NFD.D = os.path.join(TMP, "nichefeed")
    NFD.FEEDS, NFD.SAVED = os.path.join(NFD.D, "feeds.json"), os.path.join(NFD.D, "saved.json")
    NFD._w(NFD.FEEDS, [{"id": "sec1", "name": "GTA 6", "cid": COMP, "channels": [COMP], "words": [], "kind": "both",
                        "refreshed": time.time()}])
    WIN = [("camwin00001", "GTA 6 Game Files Datamined: Every Online Hint", 4.0, 900, COMP),
           ("vlogwin0001", "Moving Into Our Dream Apartment", 3.5, 800, "UC" + "d" * 22),
           ("narrwin0001", "The Biggest Map Rockstar Ever Built", 3.2, 700, "UC" + "e" * 22),
           ("unchk000001", "Why Vice City Looks So Real", 2.5, 500, "UC" + "e" * 22)]
    NFD._w(os.path.join(NFD.D, "feed_sec1.json"), {"items": [
        dict(id=i, title=t, xn=x, vph=v, secs=780, cid=c, channel="Rival", prox="close", score=x, age_days=1, short=False)
        for i, t, x, v, c in WIN]})
    for vid, text in (("camwin00001", COMMENTARY), ("vlogwin0001", VLOG), ("narrwin0001", NARRATED)):
        cache(vid, text)
    fd0 = AP._j(AP.FACELESS_J, {})                     # their verdicts, as check_scripts measured them
    fd0.update({vid: {"kind": AP.script_kind(t)[0], "cid": c, "title": ti, "at": time.time(), "v": FV}
                for (vid, ti, _x, _v, c), t in zip(WIN[:3], (COMMENTARY, VLOG, NARRATED))})
    AP._w(AP.FACELESS_J, fd0)
    ok([fd0[v]["kind"] for v in ("camwin00001", "vlogwin0001", "narrwin0001")] == ["facecam", "host", "faceless"],
       "the feed's winners: one facecam commentary, one vlog, one narrated video (+ one not read yet)")
    ws = AP.niche_winners(CID, hide=False)
    ids_ = [w["id"] for w in ws]
    ok("camwin00001" in ids_ and "narrwin0001" in ids_ and "unchk000001" in ids_ and "vlogwin0001" not in ids_,
       "niche_winners keeps the facecam winner (a yardstick) and drops the creator's own-life vlog")
    idl = AP.ideas(10, {"rows": []}, ws)
    cam = next((i for i in idl if i["key"] == "camwin00001"), None)
    ok(cam is not None and cam["checked"] and cam["kind"] == "facecam" and WHY in cam["why"]
       and WHY == "a facecam creator's video: its subject remade faceless (narration + footage, no host)",
       "a facecam winner is a checked idea with its why line (before: dropped as a host)")
    ok(not any(i["key"] == "vlogwin0001" for i in idl), "the vlog is never an idea")
    nar = next(i for i in idl if i["key"] == "narrwin0001")
    tp, tn_ = (AP._topic(cam) if cam else ""), AP._topic(nar)
    ok("FACELESS" in tp and "no host on camera" in tp and "never their face, their words or their opinions as facts" in tp
       and "rumour" in tp and "FACECAM" not in tn_ and "FACELESS" not in tn_ and tn_.startswith("the subject of this proven winner"),
       "the facecam idea's topic tells the writer: make it faceless, never the creator's opinions as facts (a narrated idea's topic "
       "is unchanged)")
    best, unread = AP._choose(idl, AP.faceless_data())
    ok(best and best["key"] == "camwin00001" and [i["key"] for i in unread] == ["unchk000001"],
       "the making step can start a video on the facecam idea (the best checked one); only the unread idea is still to be read")
    al = AP.alerts()["items"]
    ok(any(i["id"] == "camwin00001" and i["kind"] == "niche" for i in al) and not any(i["id"] == "vlogwin0001" for i in al),
       "the bell rings for a facecam winner at 3x+, never for the vlog")
    pw = [w["id"] for w in AP.view()["winners"]]
    ok("camwin00001" in pw and "vlogwin0001" not in pw, "the page's niche winners show the facecam winner, never the vlog")
    got = []
    real_maybe = APT.maybe
    APT.maybe = lambda ups, wins, auto, force=False, bg=True: got.append([w["id"] for w in wins]) or "thumbnail check started"
    try:
        AP._thumbs({"rows": [{"id": "own00000001", "title": "Our video"}]}, ws, False)
    finally:
        APT.maybe = real_maybe
    ok(got and "camwin00001" not in got[0] and "vlogwin0001" not in got[0] and "narrwin0001" in got[0],
       "Autopilot's thumbnail check never measures against a facecam winner's thumbnail (a face is no model for a faceless one)")
    rk = [x["id"] for x in TH._rank([dict(id=i, title=t, xn=x, vph=v, cid=c) for i, t, x, v, c in WIN], set())]
    ok(rk == ["narrwin0001", "unchk000001"], "studio.thumbnail ranks no creator on camera: neither the facecam winner nor the vlog")
    real_run = TH._run_for
    TH._run_for = lambda slug: {"id": "run1", "cid": CID, "idea": {"key": "camwin00001", "subject": WIN[0][1], "kind": "facecam",
                                                                 "ref_channel": "Rival", "xn": 4.0, "vph": 900}}
    try:
        pool, why_ = TH.winner_candidates("facecam-selftest-video")
    finally:
        TH._run_for = real_run
    pids = [x["id"] for x in pool]
    ok("camwin00001" not in pids and "vlogwin0001" not in pids and "narrwin0001" in pids
       and "the winner this video was made from" not in why_,
       "studio.thumbnail winners: a video Autopilot made FROM a facecam winner never gets that face thumbnail as its model")
    made = []
    real_new = SC.new
    SC.new = lambda kind, **a: made.append(a) or {"id": f"rq{len(made)}", "kind": kind, "args": a}
    try:
        st = AP.state()
        AP._catalog(st, {"rows": []}, ws, False, False)
        ok(made and made[-1]["url"].endswith("narrwin0001") and "FACECAM" not in made[-1]["notes"],
           "a new channel's script format comes from the best NARRATED winner first (a facecam creator's own talk is no "
           "narration format)")
        st = AP.state(); st.pop("catalog_rid", None); st.pop("catalog_from", None); AP._save_state(st)
        AP._catalog(AP.state(), {"rows": []}, [w for w in ws if w["id"] == "camwin00001"], False, False)
        ok(len(made) == 2 and made[-1]["url"].endswith("camwin00001") and "FACECAM" in made[-1]["notes"]
           and "FACELESS" in made[-1]["notes"],
           "...a niche with only facecam winners: its best facecam winner, told to the format writer as a faceless narration")
    finally:
        SC.new = real_new
    if FAILS:
        raise SystemExit(f"{len(FAILS)} of {N[0]} checks FAILED")
    print(f"ALL OK ({N[0]} checks)")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
