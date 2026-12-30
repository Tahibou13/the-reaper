"""Selftest: the first video and the ideas come from the LINKED channel's niche (handoffs/2026-11-22-channel-workflow-test.md item 1,
HIGH - the owner's real test: a PC's older feeds of another niche (aviation) gave a yacht channel "New Learjet Crash Evidence Raises
Important Questions" as its first video). The review's FIX FIRST (answers-from-main 19:40), on the owner's real data shape: a MIXED feed
sharing many niche words with the channel's own, the Learjet videos at 47k views / hour against yacht winners under 600, the channel's
one aviation upload a flop. studio/autopilot.py _ensure_feed / setup_tracker / niche_winners / ideas / next_pick / _choose + studio/
aplink.py's card, on fakes in a temp folder: no YouTube, no network, this PC's own feeds, Autopilot and projects never read or written.

    .venv\\Scripts\\python.exe tools\\niche_fit_selftest.py      -> "ALL OK (N checks)"

  FEED     _ensure_feed / setup_tracker(own=True) (Link): the channel's own feed, named after it, also beside a feed of another niche;
           never twice; My feeds full -> a plain note; the Autopilot page's own setup keeps "My channel's niche"
  GATE     Link off, a channel never linked, an unlinked one: exactly the old ranking (by views / hour - the aviation outliers first),
           no "nfit", no new reason - no niche-fit rule reaches a member who never linked
  VOCAB    the channel's own niche words: its READ own feed's winners + its uploads that did not flop ("florida" of the aviation flop
           never counts), never the words every niche shares ("crash", "evidence" - those are the other feeds' words); an item fits on
           more of the channel's words than of theirs, a lone shared word ("atlantic" on a plane crash) never does
  RANK     the NORMAL path (13 on-topic winners, the filter on): the channel's own feed + the mixed feed's yacht videos first; the
           Learjet videos (47k views / hour) after ALL of them - kept, never thrown out; the top ideas, next_pick (the card's first
           video) and the making step's choice are yacht; each idea says why; a same-niche competitor feed's winners fit too
  FALLBACK under 5 on-topic winners: the filter is off - the channel's niche still first, the next video and the making step yacht
  THIN     a new channel (3 uploads, a 2-video own feed) and titles words() cannot read (Japanese): its own feed's winners first,
           the 47k views / hour video it cannot judge after them; right after linking (its own feed not read yet) the others wait:
           never picked or made
  SHORTS   competitors' Shorts (shorts_winners.json - no topic filter): judged by the channel's LONG-form niche words; one that fits
           stays "unknown" (never made) unless its channel is one of the own feed's niche channels; Link off = main
  FORMAT   a new channel's script format: an own-niche winner's, never another niche's; none = no request + the real reason; a
           Shorts channel: the built-in format when only other niches' Shorts are known, a wait while its own feed is to be read;
           a young one (its read own feed of long-form videos, no Shorts upload yet): the built-in format and a Short of its own
           niche - never a wait for good saying "found no videos"; all its ideas "unclear": that reason
  CARD     the card's niche line: only the channel's niche counted, its own feed named; the page's words in the 7 languages
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, sys, tempfile, time  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="yta_nichefit_")
os.environ.update(YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"), YTA_VIDEOPOST_DIR=os.path.join(TMP, "videopost"), YTA_NO_AUTOPILOT="1",
                  YTA_NO_YT_LOCK="1", YTA_LINK="1")
os.makedirs(os.environ["YTA_AUTOPILOT_DIR"], exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import autopilot as AP, aplink as LK, nichefeed as NFD, aptrack  # noqa: E402

N = [0, 0]
NOW, DAY = time.time(), 86400


def ok(cond, what):
    N[0 if cond else 1] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def section(name):
    print(f"\n[{name}]", flush=True)


def it(i, title, ch, xn, vph, age=10):
    return {"id": i, "title": title, "cid": "UC" + (ch[:2] + "x" * 22)[:22], "channel": ch, "xn": xn, "vph": vph, "age_days": age,
            "short": False}


# ------------------------------------------------------------------ the owner's real shape: a yacht channel, its own feed, an older
# aviation feed and a MIXED seed feed (yacht + Learjet videos, many niche words shared with the channel's own feed)
CID = "UC" + "y" * 22
OWN_SEC = {"id": "me", "name": "Ocean Proof", "cid": CID, "refreshed": NOW - 1800, "created": NOW - DAY,
           "words": ["nordhavn", "yacht", "ocean", "trawler", "atlantic", "crossing", "storm", "sank", "rescue", "pacific", "crash", "owner"]}
AV_SEC = {"id": "av", "name": "Plane crash stories", "cid": "UC" + "a" * 22, "refreshed": NOW - 3600,
          "words": ["learjet", "crash", "pilot", "plane", "flight", "evidence", "cockpit", "ntsb", "storm", "jet", "sky", "florida"]}
MIX_SEC = {"id": "mx", "name": "Sea & sky disasters", "cid": "UC" + "m" * 22, "refreshed": NOW - 2400,
           "words": ["storm", "crash", "rescue", "ocean", "atlantic", "pacific", "sank", "evidence", "yacht", "nordhavn", "flight", "crossing"]}
COMP_SEC = {"id": "cp", "name": "Trawler rivals", "cid": "UC" + "c" * 22, "refreshed": NOW - 1200,
            "words": ["trawler", "yacht", "nordhavn", "crossing", "ocean", "owner", "storm"]}
ITEMS = {
    "me": [it("y1", "The Nordhavn That Crossed the Pacific Alone", "Trawler Life", 6.0, 600),
           it("y2", "This Yacht Sank in a Storm Off Bermuda", "Sea Stories", 4.5, 420),
           it("y3", "Crossing the Atlantic in a Trawler Yacht", "Trawler Life", 3.8, 300),
           it("y4", "The Nordhavn Owners Who Lost Everything", "Ocean Docs", 2.6, 210),
           it("y5", "Inside a Superyacht Built for the Ocean", "Ocean Docs", 2.4, 180),
           it("y6", "The Yacht Crash That Closed a Marina", "Sea Stories", 2.2, 150)],
    "av": [it("a1", "New Learjet Crash Evidence Raises Important Questions", "Air Disasters", 13.7, 47000, 2),
           it("a2", "The Pilot's Last Words Before the Crash", "Cockpit Files", 9.0, 15000),
           it("a3", "Why This Jet Fell Out of the Sky", "Air Disasters", 7.2, 12000),
           it("a4", "The Storm That Brought Down Flight 447", "Flight Logs", 6.1, 9000),
           it("a5", "NTSB Evidence Shows the Crash Was Avoidable", "Cockpit Files", 5.5, 8000),
           it("a6", "The Florida Learjet Crash Nobody Explained", "Air Disasters", 5.0, 7000)],
    "mx": [it("m1", "Learjet Crash Evidence: The Full Timeline", "Disaster Desk", 8.0, 30000),
           it("m2", "The Yacht That Vanished in a Storm", "Disaster Desk", 3.0, 250),
           it("m3", "Crash Evidence From the Atlantic Flight", "Disaster Desk", 6.0, 20000),
           it("m4", "The Nordhavn Rescue in the Pacific", "Disaster Desk", 2.5, 200)],
    "cp": [it("c1", "Our Nordhavn Trawler Crossing to Hawaii", "Trawler Rivals", 3.5, 380),
           it("c2", "Trawler Yacht Owners Explain the Real Costs", "Trawler Rivals", 2.8, 260)],
}
UPLOADS = [("The Brand-New Superyacht That Sank in a Storm", 42000), ("Nordhavn 68 Crosses the Atlantic", 9000),
           ("Inside the Trawler That Survived a Hurricane", 7600), ("The Abandoned Nordhavn 96", 25000),
           ("Why This Yacht Lost Half Its Value", 3200), ("Learjet 60 Crash in Florida", 94),           # (the aviation flop)
           ("The Superyacht Crash: What the Evidence Shows", 6800), ("Evidence the Nordhavn Was Overloaded", 5200),
           ("The Yacht Owners Who Crossed an Ocean Twice", 8000), ("A Trawler Yacht in a Pacific Storm", 6000),
           ("The Ocean Crossing Nobody Believed", 2900), ("Florida's Biggest Yacht Show Sinking", 5000)]
SECS, ADDED, HIDDEN = [], [], []
W = {}                                                  # the world the fakes read: ST, TRACK, REP, LINK


def world(cid, name, link, uploads, secs, items=None):
    track = {"videos": {f"v{i}": {"id": f"v{i}", "title": t, "views": v} for i, (t, v) in enumerate(uploads)}}
    med = sorted(v for _, v in uploads)[len(uploads) // 2] if uploads else 1
    rows = []
    for k, v in track["videos"].items():
        x = round(v["views"] / med, 2)
        rows.append({"id": k, "title": v["title"], "views": v["views"], "x": x, "short": False, "settled": True,
                     "verdict": "flopped" if x < AP.FLOP_X else "outlier" if x >= AP.OUTLIER_X else "worked" if x >= AP.WIN_X else "normal"})
    W.update(ST={"channel": {"cid": cid, "name": name, "link": link}, "kind": "long"}, TRACK=track, REP={"rows": rows, "median": med},
             LINK={"linked": NOW, "cid": cid})
    SECS[:] = [dict(s) for s in secs]
    if items is not None:
        ITEMS.update(items)
    HIDDEN.clear()


NFD.sections = lambda strict=False: [dict(s) for s in SECS]
NFD.feed = lambda sid, strict=False: {"items": [dict(x) for x in ITEMS.get(sid, [])]}
NFD.add = lambda link, name=None, kind="both", cb=None: (ADDED.append((link, name)), dict(OWN_SEC, name=name or OWN_SEC["name"]))[1]
NFD.refresh_bg = lambda sids, force=False: None
NFD._RUN.clear()
aptrack.gate = lambda *a, **k: False
AP.track_data = lambda *a, **k: W["TRACK"]
AP.state = lambda strict=False: dict(W["ST"])
AP._raw_state = lambda *a, **k: dict(W["ST"])
AP.own_cids = lambda st=None: {W["ST"]["channel"]["cid"]}
AP.report = lambda *a, **k: W["REP"]
AP.notes = lambda: {}
AP.runs = lambda: []
AP.faceless_data = lambda: {}
REAL_VK = AP.video_kind                                # (PICK / WAIT read real verdicts - the re-review: this stub hid the bug)
FACELESS = lambda w, fd=None: "faceless"               # noqa: E731 - every other section: every idea checked faceless
AP.video_kind = FACELESS
AP._other_topics = lambda: []
AP._hide_off_topic = lambda nfd, sid, it_: HIDDEN.append(it_["id"])
LK.data = lambda strict=False: dict(W["LINK"])


def yacht(secs=(AV_SEC, MIX_SEC, OWN_SEC)):
    world(CID, "Ocean Proof", "https://www.youtube.com/@oceanproof", UPLOADS, secs)


def ids_of(ws):
    return [w["id"] if "id" in w else w["key"] for w in ws]


def old_choose(cands, fd):
    """main's _choose (60bbf91): the first checked idea of the top 12, else one further down, else the unread ones"""
    cands = [i for i in cands if AP.nfit_ok(i)]
    top = cands[:AP.IDEA_TOP]
    unread = [i for i in top if AP._to_check(i, fd)]
    best = next((i for i in top if i.get("checked")), None)
    if not best and not unread:
        best = next((i for i in cands if i.get("checked")), None)
        if not best:
            unread = [i for i in cands if AP._to_check(i, fd)]
    return best, unread


def thin_world():
    """a new channel: 3 uploads and a 2-video own feed (too few own niche words), beside the aviation feed"""
    cid2 = "UC" + "n" * 22
    own2 = dict(OWN_SEC, id="me2", name="Small Trawler Life", cid=cid2)
    new_items = {"me2": [it("t1", "Trawler Life Day One", "Small Boats", 3.0, 110), it("t2", "Living Aboard a Small Trawler", "Small Boats", 2.4, 90)]}
    world(cid2, "Small Trawler Life", "https://www.youtube.com/@smalltrawler",
          [("My First Trawler Trip", 300), ("Docking a Trawler", 250), ("Engine Room Tour", 200)], (AV_SEC, own2), new_items)
    return cid2, own2


def view_now():
    """aplink.view() itself on the world the fakes read (its card: the niche line, the first video, the wait reason)"""
    from studio import videopost as VP
    keep = (VP.answers, VP.missing_answers, VP.settings, AP.studio_data, LK._you, LK._make_state)
    VP.answers, VP.missing_answers, VP.settings = (lambda: {}), (lambda a: []), (lambda: {"time": "17:00"})
    AP.studio_data, LK._you, LK._make_state = (lambda *a, **k: {}), (lambda st, rep, sd: {}), (lambda st, cid: {})
    try:
        return LK.view()
    finally:
        VP.answers, VP.missing_answers, VP.settings, AP.studio_data, LK._you, LK._make_state = keep


def old_order():
    """the ranking as it was before Link's rules (main): the on-topic winners by outlier, views / hour, x"""
    tw = AP.topic_words()
    pool = [x for s in SECS for x in ITEMS.get(s["id"], []) if AP.on_topic(x["title"], tw)]
    pool.sort(key=lambda x: (-(1 if (x.get("xn") or 0) >= AP.OUTLIER_X else 0), -(x.get("vph") or 0), -(x.get("xn") or 0)))
    return [x["id"] for x in pool]


def test_feed():
    section("FEED")
    yacht((AV_SEC,))
    ADDED.clear()
    note = AP._ensure_feed("https://www.youtube.com/@oceanproof", CID, own=True)
    ok(ADDED == [("https://www.youtube.com/@oceanproof", None)] and "own feed" in note,
       f"a PC with a feed of another niche: the channel's own feed is added too, named after the channel ({note})")
    SECS[:] = [dict(AV_SEC), dict(OWN_SEC)]
    ADDED.clear()
    note = AP._ensure_feed("https://www.youtube.com/@oceanproof", CID, own=True)
    ok(not ADDED and "own feed first" in note, f"its own feed there already: nothing added ({note})")
    SECS[:] = [dict(AV_SEC, id=f"s{i}", cid=f"UC{i}" + "z" * 21) for i in range(5)]
    note = AP._ensure_feed("https://www.youtube.com/@oceanproof", CID, own=True)
    ok(not ADDED and "full" in note and "remove one" in note, f"My feeds full (5): a plain note, nothing added ({note})")
    keep = AP._channel_now
    AP._channel_now = lambda link, cb=None: ({"name": "Ocean Proof", "subs": 1200, "handle": "@oceanproof"}, CID, False)
    try:
        for own, want in ((True, None), (False, "My channel's niche")):
            SECS[:] = []
            ADDED.clear()
            AP.setup_tracker("https://www.youtube.com/@oceanproof", own=own)
            ok(ADDED == [("https://www.youtube.com/@oceanproof", want)],
               f"setup_tracker(own={own}): the feed is {'named after the channel (Link)' if own else 'My channel' + chr(39) + 's niche (the Autopilot page)'} ({ADDED})")
    finally:
        AP._channel_now = keep
    src = open(os.path.join(ROOT, "studio", "aplink.py"), encoding="utf-8").read()
    ok("AP.setup_tracker(link, cb, own=True)" in src, "Link your channel sets the tracker up with own=True (its feed named after it)")


def test_gate():
    section("GATE")
    yacht()
    for label, env, linkd in (("Link off", "0", {"linked": NOW, "cid": CID}), ("a channel never linked", "1", {}),
                              ("another channel linked", "1", {"linked": NOW, "cid": "UC" + "q" * 22}),
                              ("unlinked", "1", {"later": NOW, "unlinked": NOW, "cid": CID})):
        os.environ["YTA_LINK"] = env
        W["LINK"] = dict(linkd)
        try:
            ws = AP.niche_winners(CID)
            ids = AP.ideas(10, W["REP"])
            pick = AP.next_pick(W["ST"], ids, W["REP"])
            ok(ids_of(ws) == old_order() and not any("nfit" in w for w in ws) and all(i.get("nfit") is None for i in ids)
               and not any(r.startswith(("like your best", "another niche", "from a feed beside", "waits until")) for i in ids for r in i["why"])
               and pick and pick["key"] == "a1",
               f"{label}: exactly the old ranking (the 47k views / hour Learjet first), no niche-fit mark or reason ({ids_of(ws)[:5]})")
            pool = AP.ideas(AP.IDEA_POOL, W["REP"])
            half = [dict(i, kind=None, checked=False) if n_ % 2 == 0 else i for n_, i in enumerate(pool)]   # (some unread)
            ok(all(AP._choose(c, {}) == old_choose(c, {}) for c in (pool, half, half[3:], []))
               and AP.link_reason(CID, pool) is None,
               f"{label}: the making step's choice (_choose) is main's on every pool, and no Link reason is ever given")
        finally:
            os.environ["YTA_LINK"] = "1"
            W["LINK"] = {"linked": NOW, "cid": CID}


def test_vocab():
    section("VOCAB")
    yacht()
    own_t = [x["title"] for x in ITEMS["me"]] + [r["title"] for r in W["REP"]["rows"] if r["verdict"] != "flopped"]
    other_t = [x["title"] for k in ("av", "mx") for x in ITEMS[k]]
    v, th = AP._niche_vocab(own_t, other_t)
    ok(v.get("nordhavn") == 2 and v.get("yacht") == 2 and "trawler" in v and len(v) >= AP.FIT_VOCAB_MIN,
       f"the channel's own niche words: nordhavn, yacht (distinctive), trawler ({v})")
    ok("crash" not in v and "evidence" not in v and {"crash", "evidence"} <= th,
       f"never the words every niche shares: crash, evidence are the other feeds' words ({sorted(th)})")
    with_flop, _t = AP._niche_vocab(own_t + ["Learjet 60 Crash in Florida"], other_t)
    ok("florida" not in v and "florida" in with_flop,
       "the aviation flop's words never count: 'florida' would be a niche word with it (2 titles), it is not without it")
    f = {t_: AP._item_fit(t_, v, th) for t_ in ("Crash Evidence From the Atlantic Flight", "The Nordhavn Rescue in the Pacific",
                                                 "Trawler Yacht Owners Explain the Real Costs", "The Florida Learjet Crash Nobody Explained")}
    ok(list(f.values()) == ["unknown", "fit", "fit", "unknown"],
       f"fit = more of the channel's words than of theirs: a lone 'atlantic' on a plane crash never does - kept, after ({f})")


def test_rank():
    section("RANK")
    yacht()
    ok(len(AP.topic_words()) >= 5, f"the channel's subjects are known (topic_words: {sorted(AP.topic_words())[:8]}) - the filter is on")
    ws = AP.niche_winners(CID)
    k = ids_of(ws)
    yachts = ["y1", "y2", "y3", "m2", "y4", "m4", "y5", "y6"]
    ok(k[:8] == yachts and set(k[8:]) == {"a1", "m1", "m3", "a5", "a6"} and len(k) >= AP.TOPIC_MIN_WINNERS,
       f"the NORMAL path (13 on-topic winners): the channel's niche by views / hour first - its own feed + the mixed feed's yacht "
       f"videos ({k})")
    nf = {w["id"]: w["nfit"] for w in ws}
    ok(nf["y1"] == "own" and nf["m2"] == "fit" and nf["m4"] == "fit" and nf["a1"] == "other" and nf["m1"] == "other"
       and all(nf[x] in ("unknown", "other") for x in k[8:]),
       f"each judged by itself: the mixed feed's yacht videos fit; a Learjet video sharing no word of the niche nor of the best "
       f"uploads is another niche's ('other'), the rest 'unknown' - all after the niche, kept in the list ({[(x, nf[x]) for x in k[8:]]})")
    ids = AP.ideas(10, W["REP"])
    top = [i["key"] for i in ids]
    ok(top[:8] and set(top[:8]) == set(yachts) and all(i.get("nfit") in ("unknown", "other") for i in ids[8:]) and not any("fit" in i for i in ids),
       f"the top ideas: the 8 yacht ideas first (the owner's test had 8 of 10 aviation) - 'nfit', never 'fit' ({top})")
    ok(any(r.startswith("like your best uploads") for i in ids for r in i["why"]), "the fit with the best uploads adds its reason (Link only)")
    pick = AP.next_pick(W["ST"], ids, W["REP"])
    best, _u = AP._choose(AP.ideas(AP.IDEA_POOL, W["REP"]), {})
    ok(pick and pick["key"][0] in "ym" and best and best["key"][0] in "ym",
       f"next_pick (the card's first video) and the making step's choice: yacht ({pick and pick['subject']} / {best and best['subject']})")
    yacht((AV_SEC, MIX_SEC, OWN_SEC, COMP_SEC))
    k = ids_of(AP.niche_winners(CID))
    ok("c1" in k and "c2" in k and k.index("c1") < k.index("y3") < k.index("a1"),
       f"a same-niche competitor feed's winners fit, ranked by their numbers - before every Learjet video ({k})")


def test_fallback():
    section("FALLBACK")
    yacht()
    keep = ITEMS["me"]
    ITEMS["me"] = keep[:1]                              # 1 own winner + the aviation feed's 3 on-topic = 4 (< 5): the filter is off
    SECS[:] = [dict(AV_SEC), dict(OWN_SEC)]
    try:
        ws = AP.niche_winners(CID)
        k = ids_of(ws)
        ok(k[0] == "y1" and {"a2", "a3", "a4"} <= set(k) and all(w["nfit"] in ("unknown", "other") for w in ws[1:]),
           f"under 5 on-topic winners: every winner comes back (the filter off) - the channel's own first, the rest after ({k})")
        ids = AP.ideas(10, W["REP"])
        best, _u = AP._choose(AP.ideas(AP.IDEA_POOL, W["REP"]), {})
        pick = AP.next_pick(W["ST"], ids, W["REP"])
        ok(bool(pick and pick["key"] == "y1" and best and best["key"] == "y1" and ids[0]["key"] == "y1"),
           f"... the next video and the making step: its own feed's (never the 47k views / hour Learjet) ({[i['key'] for i in ids][:5]})")
    finally:
        ITEMS["me"] = keep


def test_thin():
    section("THIN")
    cid2, own2 = thin_world()
    ws = AP.niche_winners(cid2)
    k = ids_of(ws)
    ok(k[:2] == ["t1", "t2"] and {w["nfit"] for w in ws[2:]} == {"other"},
       f"a new channel (3 uploads, a 2-video own feed - too few own words): its own feed first; the aviation feed shares no word of "
       f"it ('other' - listed, never made) ({k})")
    ids = AP.ideas(10, W["REP"])
    pick = AP.next_pick(W["ST"], ids, W["REP"])
    ok(set([i["key"] for i in ids][:2]) == {"t1", "t2"} and pick and pick["key"] in ("t1", "t2")
       and any(r.startswith("another niche's video") for r in ids[-1]["why"]),
       f"... the ideas and the first video: its own (110 views / hour) before the 47k one it cannot judge yet ({[i['key'] for i in ids]})")
    ITEMS["me2"] = []                                   # right after linking: its own feed is there, not read yet
    SECS[:] = [dict(AV_SEC), dict(own2, refreshed=0, created=NOW)]
    ids = AP.ideas(10, W["REP"])
    best, _u = AP._choose(AP.ideas(AP.IDEA_POOL, W["REP"]), {})
    ok(ids and all(i["nfit"] == "later" for i in ids) and AP.next_pick(W["ST"], ids, W["REP"]) is None and best is None
       and any(r.startswith("waits until your channel") for r in ids[0]["why"]),
       "right after linking (its own feed not read yet): the others wait - listed, never the next video, never made")
    jp = {"me3": [it("j1", "ノルトハウンで太平洋を横断", "海の旅", 4.0, 120), it("j2", "トローラーで暮らす一日", "海の旅", 2.5, 80)]}
    own3 = dict(OWN_SEC, id="me3", name="海の旅", cid=cid2)
    world(cid2, "海の旅", "https://www.youtube.com/@uminotabi",
          [("ヨットで大西洋へ", 500), ("嵐の中のトローラー", 400), ("ノルトハウン68の内部", 300), ("海の上の暮らし", 200)], (AV_SEC, own3), jp)
    ws = AP.niche_winners(cid2)
    ok(ids_of(ws)[:2] == ["j1", "j2"] and all(w["nfit"] == "later" for w in ws[2:]) and not AP._niche_vocab(["ノルトハウン", "トローラー"], [])[0],
       f"titles words() cannot read (Japanese): nothing to judge the niche by - its own feed's winners first, the others wait ({ids_of(ws)})")


def test_pick():
    section("PICK (the re-review's must-fix 1, with real verdicts)")
    keep_fd = AP.faceless_data
    AP.video_kind = REAL_VK
    try:
        for wname, mk in (("RANK", lambda: (yacht(), CID)[1]), ("THIN", lambda: thin_world()[0])):
            cid = mk()
            mine = [x["id"] for s in SECS if s.get("cid") == cid for x in ITEMS.get(s["id"], [])]
            niche = set(mine) | {w["id"] for w in AP.niche_winners(cid) if w.get("nfit") == "fit"}   # (the channel's own niche)
            others = [x["id"] for s in SECS if s.get("cid") != cid for x in ITEMS.get(s["id"], []) if x["id"] not in niche]
            FD = {x: {"kind": "faceless", "at": NOW} for x in others}     # (the Learjet ideas were checked earlier - the owner's state)
            AP.faceless_data = lambda: dict(FD)
            ids = AP.ideas(AP.IDEA_POOL, W["REP"])
            best, unread = AP._choose(ids, FD)
            pick = AP.next_pick(W["ST"], ids, W["REP"], fd=FD)
            first = (view_now() or {}).get("first") or {}
            ok(best is None and unread and {i["key"] for i in unread} <= niche and pick and pick["key"] in niche
               and first.get("key") in niche and AP.link_reason(cid, ids, fd=FD) is None,
               f"{wname}: right after the own feed's first read (its ideas unchecked, the other feeds' checked): the step reads the "
               f"channel's own ideas first; next_pick and the card's first video are one of them - never a checked Learjet "
               f"({pick and pick['key']}, the card: {first.get('key')}, reads {[i['key'] for i in unread][:4]})")
            FD.update({x: {"kind": "unclear", "at": NOW} for x in niche})   # (read, no error: never read again)
            ids = AP.ideas(AP.IDEA_POOL, W["REP"])
            best, unread = AP._choose(ids, FD)
            pick = AP.next_pick(W["ST"], ids, W["REP"], fd=FD)
            lr = AP.link_reason(cid, ids, fd=FD)
            first = view_now() or {}
            ok(best is None and not unread and pick is None and first.get("first") is None and lr and lr["why"] == "unclear"
               and (first.get("niche") or {}).get("wait") == lr,
               f"{wname}: every own-niche idea 'unclear': never another niche's video (an 'unknown' one neither) - the step waits and "
               f"the card says why ({lr})")
    finally:
        AP.video_kind, AP.faceless_data = FACELESS, keep_fd


def test_wait():
    section("WAIT (the re-review's must-fix 2: never stop silently)")
    keep_fd, keep_me = AP.faceless_data, ITEMS["me"]
    AP.video_kind = REAL_VK

    def now_(own=None, items=None, run=None, gate=False, secs=None, uploads=None):
        yacht()
        if uploads is not None:
            world(CID, "Ocean Proof", "https://www.youtube.com/@oceanproof", uploads, (AV_SEC, MIX_SEC, OWN_SEC))
        if secs is not None:
            SECS[:] = [dict(s) for s in secs]
        if own:
            SECS[:] = [dict(s, **own) if s["id"] == "me" else s for s in SECS]
        ITEMS["me"] = keep_me if items is None else items
        NFD._RUN.clear()
        if run:
            NFD._RUN["me"] = dict(run)
        aptrack.gate = lambda *a, **k: gate
        FD = {x["id"]: {"kind": "faceless", "at": NOW} for s in ITEMS.values() for x in s}   # (every idea checked faceless)
        AP.faceless_data = lambda: dict(FD)
        ids = AP.ideas(AP.IDEA_POOL, W["REP"])
        ws = AP.niche_winners(CID)
        return {w["id"]: w.get("nfit") for w in ws}, AP.next_pick(W["ST"], ids, W["REP"], fd=FD), AP.link_reason(CID, ids, fd=FD)
    try:
        nf, pick, lr = now_({"refreshed": 0, "created": NOW}, [])
        ok(pick is None and lr == {"why": "unread", "name": "Ocean Proof"} and all(v == "later" for v in nf.values()),
           f"its own feed never read yet: the others wait, and the reason says so ({lr})")
        nf, pick, lr = now_({"refreshed": 0, "created": NOW}, [], run={"pct": 40, "detail": "reading"})
        ok(pick is None and (lr or {}).get("why") == "reading", f"its own feed being read now: the others wait ({lr})")
        dead = {"pct": 5, "detail": "reading the niche channel", "started": time.time() - AP.OWN_READ_S - 60}
        nf, pick, lr = now_({"refreshed": 0, "created": NOW}, [], run=dead)
        ok(pick is None and (lr or {}).get("why") == "unread",
           f"a read that died (the bell's NFD.refresh raised: its entry stays) is no longer 'being read now' ({lr})")
        nf, pick, lr = now_({"refreshed": 0, "created": NOW - AP.OWN_WAIT_S - 60}, [], run=dead)
        nf2, pick2, lr2 = now_({"refreshed": 0, "created": NOW}, [], run={"error": "blocked", "pct": 5, "detail": "reading"})
        ok(pick and nf.get(pick["key"]) == "fit" and pick2 and nf2.get(pick2["key"]) == "fit",
           f"...after {AP.OWN_WAIT_S // 3600} h, or a failed read then a bell read that raised too: judged by the uploads - a "
           f"winner of its niche ({pick and pick['key']}, {pick2 and pick2['key']})")
        yacht((AV_SEC, MIX_SEC, dict(OWN_SEC, refreshed=0, created=NOW)))
        ITEMS["me"] = []
        NFD._RUN.clear()
        keep_seeds = NFD._seeds
        NFD._seeds = lambda sec, prev: (_ for _ in ()).throw(RuntimeError("the proxy lane is dead"))
        try:
            AP.refresh_feeds_due()
        except RuntimeError:
            pass
        finally:
            NFD._seeds = keep_seeds
        e1, st1 = dict(NFD._RUN.get("me") or {}), AP._own_feed_state(NFD, SECS[-1])
        rest = getattr(NFD, "resting", lambda *a: False)("me")
        NFD._RUN.clear()
        ok(st1 == "failed" and e1.get("error") == "the proxy lane is dead" and "pct" not in e1 and rest,
           f"the loop's bell read of the never-read own feed raised: its words stay - 'failed' at once (judged by the uploads), never "
           f"a stuck 'reading 5%' entry; the bell lets it rest {getattr(NFD, 'ERR_RETRY_S', 0) // 60} min ({st1}, {e1})")
        nf, pick, lr = now_({"refreshed": NOW - 60}, [])
        ok(nf.get("a1") == "other" and any(v == "fit" for v in nf.values()) and pick and nf.get(pick["key"]) == "fit" and lr is None,
           f"its own feed READ with 0 usable videos: the others are judged by the channel's uploads - a winner of its niche is made, "
           f"never a Learjet (main made a video here; before this fix nothing, forever) ({pick and pick['key']}, {nf})")
        nf, pick, lr = now_({"refreshed": NOW - 60}, [], secs=[AV_SEC, OWN_SEC])
        ok(pick is None and lr == {"why": "empty", "name": "Ocean Proof"},
           f"...and with no winner of its niche anywhere: nothing is made, the reason is the empty read + the way out ({lr})")
        nf, pick, lr = now_({"refreshed": 0, "created": NOW}, [], run={"error": "the proxy lane is dead"})
        nf2, pick2, lr2 = now_({"refreshed": 0, "created": NOW}, [], run={"error": "the proxy lane is dead"}, secs=[AV_SEC, OWN_SEC])
        ok(pick and nf.get(pick["key"]) == "fit" and pick2 is None and (lr2 or {}).get("why") == "failed",
           f"its own feed's read FAILED: judged like an empty read (a niche winner made; none = 'failed' + the way out) ({lr2})")
        nf, pick, lr = now_({"refreshed": 0, "created": NOW - AP.OWN_WAIT_S - 60}, [])
        ok(pick and nf.get(pick["key"]) == "fit", f"never read for {AP.OWN_WAIT_S // 3600} h: it stops waiting ({pick and pick['key']})")
        nf, pick, lr = now_({"refreshed": NOW - 60}, [], uploads=[])
        ok(pick is None and (lr or {}).get("why") == "nowords" and all(v == "later" for k, v in nf.items() if not k.startswith("y")),
           f"an empty own feed and no uploads: nothing to judge the niche by - every other winner waits, the reason says so ({lr})")
        nf, pick, lr = now_(secs=[AV_SEC, MIX_SEC], gate=True)
        ok(pick is None and (lr or {}).get("why") == "gate" and all(v == "later" for v in nf.values()),
           f"linked while clips were being downloaded (no own feed yet): the others wait - never main's ranking (it gave a1) ({lr})")
        ADDED.clear()
        aptrack.gate = lambda *a, **k: False
        due = AP._link_own_needed(W["ST"])
        AP._ensure_feed(W["ST"]["channel"]["link"], CID, own=True)
        src = open(os.path.join(ROOT, "studio", "autopilot.py"), encoding="utf-8").read()
        ok(due and ADDED == [("https://www.youtube.com/@oceanproof", None)] and "if _link_own_needed(st) and yt.take():" in src,
           "...the first step after the gate clears adds its own feed (tick), then waits for its read")
        nf, pick, lr = now_(secs=[AV_SEC, MIX_SEC] + [dict(AV_SEC, id=f"x{k}", cid="UC" + str(k) * 22) for k in range(3)])
        ok(pick and nf.get(pick["key"]) == "fit" and nf.get("a1") == "other",
           f"My feeds full (no room for its own feed): judged by the uploads - a winner of its niche is made, never a Learjet "
           f"({pick and pick['key']})")
        nf, pick, lr = now_(secs=[AV_SEC] + [dict(AV_SEC, id=f"x{k}", cid="UC" + str(k) * 22) for k in range(4)])
        ok(pick is None and (lr or {}).get("why") == "full", f"...and none of its niche there: the reason says remove one ({lr})")
        words_ = AP.link_words({"why": "empty", "name": "Ocean Proof"})
        ok("Ocean Proof" in words_ and "My feeds" in words_ and "add 1-4" not in words_ and "already covered" not in words_,
           f"the loop line's words (link_words): the feed's name + the way out ({words_})")
        yacht()                                        # Shorts: 3 competitor Shorts of another niche never stop the long-form
        W["ST"]["kind"] = "shorts"                     # fallback (only the Shorts that can be made count)
        AP._w(AP.SHORTS_WIN, {"at": NOW, "items": [dict(it(f"s{k}", t + " #shorts", "Air Shorts", 6.0 - k, 9000 - 1000 * k), short=True,
                                                            secs=40) for k, t in enumerate(("Why This Jet Fell Out of the Sky",
                                                                                            "The Pilot's Last Words in the Cockpit",
                                                                                            "NTSB Pilot Flight Report"))]})
        FD = {x["id"]: {"kind": "faceless", "at": NOW} for s in ITEMS.values() for x in s}
        FD.update({f"s{k}": {"kind": "faceless", "at": NOW} for k in range(3)})
        AP.faceless_data = lambda: dict(FD)
        try:
            ids = AP.ideas(AP.IDEA_POOL, W["REP"])
            pick = AP.next_pick(W["ST"], ids, W["REP"], fd=FD)
            lr = AP.link_reason(CID, ids, short=True, fd=FD)
            sn = {i["key"]: i.get("nfit") for i in ids if i["key"].startswith("s")}
        finally:
            AP._w(AP.SHORTS_WIN, {})
        ok(pick and not pick["key"].startswith(("s", "a")) and lr is None and set(sn.values()) <= {"other", "unknown"},
           f"Shorts: 3 Shorts of another niche ({sn}): the long-form fallback still brings the niche's winners - "
           f"{pick and pick['key']}, never a false 'found no videos' ({lr})")
        os.environ["YTA_LINK"] = "0"
        try:
            nf, pick, lr = now_({"refreshed": NOW - 60}, [])
        finally:
            os.environ["YTA_LINK"] = "1"
        ok(pick is not None and lr is None and not any(nf.values()), f"Link off, an empty own feed: a video as on main ({pick and pick['key']})")
    finally:
        ITEMS["me"] = keep_me
        NFD._RUN.clear()
        aptrack.gate = lambda *a, **k: False
        AP.video_kind, AP.faceless_data = FACELESS, keep_fd


def shorts_world(uploads, secs, sw):
    """a SHORTS channel: its uploads are Shorts (the report's rows), the competitors' Shorts outliers in shorts_winners.json"""
    world(CID, "Ocean Proof", "https://www.youtube.com/@oceanproof", uploads, secs)
    for r in W["REP"]["rows"]:
        r["short"] = True
    W["ST"]["kind"] = "shorts"
    AP._w(AP.SHORTS_WIN, {"at": NOW, "items": [dict(x) for x in sw]})


TL = "UC" + ("Tr" + "x" * 22)[:22]                     # the channel id it() gives "Trawler Life": one of the own feed's niche channels
# the channel's Shorts, none flopped: their own words (ocean, yacht, trawler, nordhavn) are enough to call a competitor's Short "fit" -
# main then made the science channel's ocean Short (9x, 20k views / hour) its first Short
SHORT_UPS = [("This Yacht Crossed the Ocean in a Storm", 20000), ("The Ocean Trawler Nobody Wanted", 15000),
             ("A Nordhavn Yacht in the Open Ocean", 14000), ("Inside a Tiny Ocean Trawler", 13000),
             ("Nordhavn Owners and the Ocean Crossing", 12000), ("The Superyacht That Sank at the Dock", 11000)]
SW = [dict(it("s_sci", "What If the Ocean Disappeared Overnight? #shorts", "Science Shorts", 9.0, 20000), short=True, secs=45),
      dict(it("s_own", "This Nordhavn Survived a Rogue Wave #shorts", "Trawler Life", 4.0, 3000), short=True, secs=50),
      dict(it("s_av", "Why This Jet Fell Out of the Sky #shorts", "Air Shorts", 7.0, 15000), short=True, secs=40)]


def test_shorts():
    section("SHORTS (the 03:10 'later' list: competitor Shorts skipped the topic filter)")
    own_ch = dict(OWN_SEC, channels=[CID, TL])
    try:
        shorts_world(SHORT_UPS, (AV_SEC, MIX_SEC, own_ch), SW)
        ws = AP.niche_winners(CID, short=True)
        by = {w["id"]: w for w in ws}
        ok(by["s_sci"]["nfit"] == "unknown" and by["s_sci"].get("nfit_cap") and by["s_own"]["nfit"] == "fit"
           and by["s_av"]["nfit"] == "other",
           "competitors' Shorts judged by the channel's LONG-form niche words: 'What if the ocean...' (a science channel, 'ocean' "
           "shared) stays 'unknown' - never made; a Short of one of the own feed's niche channels fits; a plane Short is another "
           f"niche's ({ {k: (w['nfit'], w.get('nfit_cap')) for k, w in by.items()} })")
        ids = AP.ideas(AP.IDEA_POOL, W["REP"])
        best, _u = AP._choose(ids, {})
        pick = AP.next_pick(W["ST"], ids, W["REP"], fd={})
        sci = next((i for i in ids if i["key"] == "s_sci"), {})
        ok(best and pick and "s_sci" not in (best["key"], pick["key"]) and best["key"] not in ("s_av",)
           and any(r.startswith("a Short of a channel outside your niche") for r in sci.get("why") or []),
           f"the first Short and the making step: never the science channel's ocean Short (main made it: 9x, 20k views / hour) - its "
           f"idea says why ({pick and pick['key']} / {best and best['key']})")
        os.environ["YTA_LINK"] = "0"
        try:
            ws0 = AP.niche_winners(CID, short=True)
        finally:
            os.environ["YTA_LINK"] = "1"
        ok([w["id"] for w in ws0] == ["s_sci", "s_av", "s_own"] and not any("nfit" in w for w in ws0),
           f"Link off: the competitors' Shorts exactly as on main (by views / hour, no 'nfit') ({[w['id'] for w in ws0]})")
    finally:
        AP._w(AP.SHORTS_WIN, {})


def test_format():
    section("FORMAT (the 03:10 'later' list: a new channel's script format came from another niche's video)")
    from studio import scripter as SC
    asked = []
    keep = (SC.new, AP._tag_request, AP._run_script_request, AP.video_kind)
    SC.new = lambda kind, **k: (asked.append(k.get("url")), {"id": f"rq{len(asked)}"})[1]
    AP._tag_request = lambda rq, tag: rq
    AP._run_script_request = lambda *a, **k: None
    fcam = {x["id"] for x in ITEMS["me"]} | {"m2", "m4"}   # the channel's niche: facecam creators; the Learjet videos narrated
    AP.video_kind = lambda w, fd=None: "facecam" if w.get("id") in fcam else "faceless"
    two = UPLOADS[:2]                                   # a new channel: 2 uploads (fewer than 3 = the niche's best winner's format)

    def fmt(short=False):
        asked.clear()
        st = {"channel": dict(W["ST"]["channel"]), "kind": "shorts" if short else "long"}
        ws = AP.niche_winners(CID, short=short)
        return AP._catalog(st, W["REP"], ws, auto=False, in_server=False), list(asked), ws

    made = []

    def make_line():                                   # the making step's own line (_make_locked) when the format waits
        k = (AP._ctx_rec, AP._loop_mode, AP.active_run, AP.voice_ok, AP._scripts_auto, AP._quota, AP._next_queued, AP._expect,
             AP._new_run, AP.advance)
        AP._ctx_rec, AP._loop_mode, AP.active_run, AP.voice_ok = (lambda *a: None), (lambda st: True), (lambda: None), (lambda v: True)
        AP._scripts_auto, AP._quota = (lambda st, ask=False: False), (lambda st: (1, None))
        AP._next_queued, AP._expect = (lambda rep, ws: None), (lambda *a, **k_: None)
        AP._new_run = lambda st, best, rep, ws: (made.append(best["key"]), {"id": "r-made", "stage": "script", "idea": best})[1]
        AP.advance = lambda r, auto, in_server: r      # (a run the step starts: recorded, never made - no script request, no files)
        made.clear()
        try:
            return AP._make_locked(False, False)
        finally:
            (AP._ctx_rec, AP._loop_mode, AP.active_run, AP.voice_ok, AP._scripts_auto, AP._quota, AP._next_queued, AP._expect,
             AP._new_run, AP.advance) = k
    keep_me = ITEMS["me"]
    try:
        world(CID, "Ocean Proof", "https://www.youtube.com/@oceanproof", two, (AV_SEC, MIX_SEC, OWN_SEC))
        cat, urls, ws = fmt()
        niche = {w["id"] for w in ws if w.get("nfit") in ("own", "fit")}
        ok(cat is None and len(urls) == 1 and urls[0].rsplit("/", 1)[-1] in niche,
           f"Link: the format of an own-niche winner (its facecam creator's, told faceless) - never the narrated Learjet video main "
           f"took ({urls})")
        os.environ["YTA_LINK"] = "0"
        try:
            cat0, urls0, ws0 = fmt()
        finally:
            os.environ["YTA_LINK"] = "1"
        src0 = next(w for w in ws0[:AP.IDEA_TOP] if AP.video_kind(w) != "facecam")
        ok(urls0 == [f"https://youtu.be/{src0['id']}"], f"Link off: main's choice exactly ({urls0})")
        ITEMS["me"] = []                                # its own feed read with no usable video, 2 uploads with no word in common
        cat, urls, ws = fmt()
        line = make_line()
        ok(cat is None and not urls and all(w.get("nfit") == "later" for w in ws)
           and any("Ocean Proof" in m and "found no videos" in m for m in line) and not any("add competitor" in m for m in line),
           f"nothing of its niche to learn the format from: no format request (main took a Learjet video), the step says the real "
           f"reason + the way out ({line})")
        ITEMS["me"] = keep_me
        shorts_world(SHORT_UPS[:2], (AV_SEC, MIX_SEC, dict(OWN_SEC, channels=[CID])), [SW[0], SW[2]])
        cat, urls, ws = fmt(short=True)
        ok(cat and cat.startswith("builtin:") and not urls,
           f"a Shorts channel whose competitors' Shorts are another niche's: the built-in Shorts format - never one of theirs ({cat}, {urls})")
        shorts_world(SHORT_UPS[:2], (AV_SEC, MIX_SEC, dict(OWN_SEC, refreshed=0, created=NOW)), [SW[0], SW[2]])
        ITEMS["me"] = []
        cat, urls, ws = fmt(short=True)
        ok(cat is None and not urls, f"...while its own feed is still to be read: it waits - nothing locked in yet ({cat}, {urls})")
        # (2026-11-23 review) a YOUNG Shorts channel: its own feed READ, of long-form videos only (no Short in it), no Shorts upload
        # yet - its Shorts judge has nothing to judge the niche by, and the format waited for good ("found no videos": no Short was
        # ever made, so the uploads that end the wait never came). main took the built-in Shorts format and made a yacht Short
        ITEMS["me"] = keep_me
        for ups, what in (([], "no upload yet"), ([("Engine Room Tour", 300), ("Docking Day", 250)], "2 uploads, no word in common")):
            for sw_, what2 in (([SW[0], SW[2]], "other niches' Shorts known"), ([], "no competitor Shorts")):
                shorts_world(ups, (AV_SEC, MIX_SEC, dict(OWN_SEC, channels=[CID])), sw_)
                cat, urls, ws = fmt(short=True)
                line = make_line()
                ok(cat and cat.startswith("builtin:") and not urls and not any("found no videos" in m for m in line)
                   and made and made[0] in {x["id"] for x in ITEMS["me"]},
                   f"a young Shorts channel ({what}, {what2}; its read own feed holds long-form videos only): the built-in Shorts "
                   f"format, never a wait for good - the step makes a Short of its own niche ({cat}, {line}, {made})")
        keep_vk = AP.video_kind
        AP.video_kind = lambda w, fd=None: "unclear"    # (every idea read: none can become a faceless video)
        try:
            shorts_world([], (AV_SEC, MIX_SEC, dict(OWN_SEC, channels=[CID])), [])
            line = make_line()
        finally:
            AP.video_kind = keep_vk
        ok(not made and any("none can become a faceless video" in m for m in line) and not any("found no videos" in m for m in line),
           f"...and when every one of its niche's ideas is 'unclear': the real reason (unclear), never 'found no videos' ({line})")
        shorts_world([], (AV_SEC, MIX_SEC, dict(OWN_SEC, channels=[CID], refreshed=0, created=NOW)), [])
        ITEMS["me"] = []
        cat, urls, ws = fmt(short=True)
        line = make_line()
        ok(cat is None and not urls and not made and any("Waiting for the first read" in m for m in line),
           f"...its own feed still to be read: the format waits for it, and the step says so ({cat}, {line})")
    finally:
        ITEMS["me"] = keep_me
        AP._w(AP.SHORTS_WIN, {})
        SC.new, AP._tag_request, AP._run_script_request, AP.video_kind = keep


def test_card():
    section("CARD")
    yacht()
    ws, n = LK._niche(CID, False)
    ok(n["own"] == "Ocean Proof" and [w["id"] for w in n["top"]] == ["y1", "y2", "y3"] and n["outliers"] == 8 and n["channels"] == 4,
       f"the niche line: only the channel's niche (8 winners on 4 channels), its own feed named ({n['top']}, {n['outliers']}, {n['channels']})")
    js = open(os.path.join(ROOT, "app", "static", "linkchannel.js"), encoding="utf-8").read()
    ok('t("link.s2_own", {name: n.own})' in js, "the page names the channel's own feed on the niche line (link.s2_own)")
    langs = {f[:-5]: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f), encoding="utf-8"))
             for f in os.listdir(os.path.join(ROOT, "app", "static", "i18n")) if f.endswith(".json")}
    ok(len(langs) == 7 and all(re.findall(r"\{(\w+)\}", d.get("link.s2_own") or "") == ["name"] for d in langs.values()),
       "link.s2_own in the 7 languages with {name}")
    keep_me, keep_mx = ITEMS["me"], ITEMS["mx"]
    ITEMS["me"] = [dict(x, xn=1.6) for x in keep_me]           # (the niche's own videos all under 2x - the Learjet ones 5-14x)
    ITEMS["mx"] = [dict(x, xn=1.6) if x["id"] in ("m2", "m4") else x for x in keep_mx]
    try:
        _, n2 = LK._niche(CID, False)
    finally:
        ITEMS["me"], ITEMS["mx"] = keep_me, keep_mx
    ok(n2["outliers"] == 0 and n2["link"] and not n2["top"] and 'n.link && n.read) s2 = t("link.s2_none_niche")' in js,
       "S2: the niche line counts only the channel's own niche (own + fit): no Learjet outliers beside 'your own feed comes first' - "
       "the card says the niche has no 2x winner yet")
    yacht((AV_SEC, MIX_SEC, dict(OWN_SEC, refreshed=0, created=NOW)))
    keep_me = ITEMS["me"]
    ITEMS["me"] = []
    try:
        v = view_now()
    finally:
        ITEMS["me"] = keep_me
    html = open(os.path.join(ROOT, "app", "static", "autopilot.html"), encoding="utf-8").read()
    en = langs.get("en") or {}
    keys = ["link.s2_none_niche"] + [f"link.wait_{w}" for w in AP.LINK_WAIT_WHY]
    ph = {k: sorted(re.findall(r"\{(\w+)\}", en.get(k) or "")) for k in keys}
    ok(v and v.get("first") is None and (v.get("niche") or {}).get("wait") == {"why": "unread", "name": "Ocean Proof"}
       and "t(`link.wait_${n.wait.why}`, {name: n.wait.name" in js and 'th(`link.wait_${lw.why}`' in html
       and all(k in d and sorted(re.findall(r"\{(\w+)\}", d[k])) == ph[k] for d in langs.values() for k in keys)
       and not any("add 1-4" in (en.get(f"link.wait_{w}") or "") or "already covered" in (en.get(f"link.wait_{w}") or "")
                   for w in ("unread", "reading", "failed", "empty", "unclear")),
       f"must-fix 2: while Link's rules leave nothing to make, the card's step 2 and the Autopilot page give the real reason (the "
       f"feed's name + the way out, 7 languages) - never 'add 1-4 channels' / 'already covered' ({(v or {}).get('niche', {}).get('wait')})")


def main():
    try:
        for fn in (test_feed, test_gate, test_vocab, test_rank, test_fallback, test_thin, test_pick, test_wait, test_shorts, test_format,
                   test_card):
            try:
                fn()
            except Exception as e:                     # noqa: BLE001
                import traceback
                traceback.print_exc()
                ok(False, f"{fn.__name__} crashed: {type(e).__name__}: {e}")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{'ALL OK' if not N[1] else 'FAILED'} ({N[0]} checks{'' if not N[1] else f', {N[1]} failed'})")
    return 1 if N[1] else 0


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    sys.exit(main())
