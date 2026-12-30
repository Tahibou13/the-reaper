"""Selftest: Link your channel (BETA) - the first card on HOME (handoff 2026-11-20-autopilot-full-loop, part 2; studio/aplink.py,
app/aplink_api.py, app/static/linkchannel.js). No network, no browser, no YouTube: fakes in a temp folder (this PC's own feeds,
projects and Autopilot are never read or written).

    .venv\\Scripts\\python.exe tools\\aplink_selftest.py      -> "ALL OK (N checks)"

  STAGE     the card's 3 states: offer (never linked, never skipped) / later ("Set it up later": one small line) / linked; OFFER_TO
            "new" = members who made a video get the small line; the same channel by link, id or @handle (no YouTube read)
  LINK      one code path with the Autopilot page: a new channel = Autopilot's own "Track my channel only" setup (mode tracker, off,
            views check on); posting ON needs YouTube's three answers, posting or reading needs where the channel is signed in;
            analytics only = posting off; the same channel again changes nothing of Autopilot; Full Autopilot on ANOTHER channel is
            refused (never switched from HOME); a channel YouTube cannot read turns nothing on; posting / reading NOT said (the console,
            the API): posting is never on by itself - a NEW link is refused (no_post: nothing read, nothing set up), a re-link and a
            link after Unlink keep the member's choice (Unlink's off stays off); reading = their saved choice (off until they turn it
            on) - the release check's A7, 2026-11-23
  LATER     "Set it up later" / linking again / Unlink: posting + Studio reading off, a views check linking started stops, a Full
            Autopilot member's Autopilot untouched; after an Unlink the card's form shows the saved off (relink - A7)
  LOOK      the one-time style + voice for the member's picks: the Autopilot page's checks, Full Autopilot stays off, Shorts refused
  RELOOK    a new look reaches the video in the making (no render request yet: its run file, the render step's to_video; its voice
            while no voice-over is made or being spoken - the member's uploaded recording stays, one that failed or died with the
            studio switches, its tries reset); one past its render request keeps its look; the console, the API and the card say which
            (handoff 2026-11-22-channel-workflow-test item 5). The 22:58 lows: `look` and the voice step share ONE "made" rule (a
            recording uploaded on the Script Reaper page too) and ONE "being spoken" rule (scripter.VOICE_FRESH_S); Who renders: the
            member's choice survives a console-only style; the card names a failed video as failed
  VIEW      the linked card: 1. your channel (subs, uploads, the best x the median), 2. your niche (My feeds: winners 2x+, busy /
            error), 3. the first video = Autopilot's next pick with ITS reason + 3 others; the member's pick first; a state read that
            met a rewrite -> None (the page keeps what it shows)
  API       GET / POST /api/link, later, unlink, look: codes for the page's own words, the first step after a link; a post / read
            sent as anything but true / false = 400 bad_answer, a new link with no post = 400 no_post (A7)
  CLI       python -m studio.aplink show / link / later / unlink (the member's Claude: "link my channel")
  PAGE      HOME: the card right under the hero; the same three questions as every Post on YouTube box (PostBox.qs), the posting
            switch = the Autopilot page's (apSwitch); Set it up later; never the browser's dialogs; never repainted under typing; the
            posting words say Claude fills in everything; every link.* word in the 7 languages
  DOCS      the autopilot-link skill's "Link your channel" section (moved out of the autopilot skill's core, 2026-11-22); the skills
            tables know "link my channel"
  NOPOST    the new code drives no browser, logs in nowhere, uploads nothing
  SWITCH    released by the owner (2026-11-25): ON for every member (LINK_DEFAULT), with the AI assistant tab on or off;
            YTA_LINK=0 turns it off on one PC (no card: every /api/link* route answers 404, the console says it is not on); its
            What's new entry and the skills say it is on
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, sys, tempfile, time  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="yta_aplink_")
os.environ.update(YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"), YTA_VIDEOPOST_DIR=os.path.join(TMP, "videopost"), YTA_NO_AUTOPILOT="1",
                  YTA_NO_YT_LOCK="1", YTA_LINK="1")      # BETA, ON since 2026-11-25 (studio/flags.py link()): on for these checks; off in SWITCH
os.makedirs(os.environ["YTA_AUTOPILOT_DIR"], exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import autopilot as AP, videopost as VP, aplink as LK, nichefeed as NFD  # noqa: E402

N = [0]
DAY = 86400.0
NOW = time.time()
CID_A, CID_B = "UC" + "a" * 22, "UC" + "b" * 22


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        shutil.rmtree(TMP, ignore_errors=True)
        sys.exit(1)


def section(name):
    print(f"[{name}]")


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


def raises(fn, kind, code=None):
    try:
        fn()
    except kind as e:
        return code is None or str(e) == code
    except Exception:                                  # noqa: BLE001
        return False
    return False


# ------------------------------------------------------------------ fakes (no YouTube, nothing of this PC)
PROJ = os.path.join(TMP, "projects")
os.makedirs(PROJ)
AP.PROJ = PROJ
CHANNELS = {
    CID_A: {"id": CID_A, "name": "Mega Stories", "subs": 12000, "handle": "@megastories", "fetched": NOW,
            "videos": [{"id": "v1", "title": "The Rise and Fall of the Concorde", "views": 90000, "dur": 840, "ts": NOW - 30 * DAY},
                       {"id": "v2", "title": "Why Zeppelins Vanished", "views": 20000, "dur": 760, "ts": NOW - 25 * DAY},
                       {"id": "v3", "title": "The Lost City Under the Lake", "views": 25000, "dur": 900, "ts": NOW - 20 * DAY},
                       {"id": "v4", "title": "How the Hoover Dam Was Built", "views": 30000, "dur": 880, "ts": NOW - 15 * DAY},
                       {"id": "v5", "title": "The Ghost Ship of the Arctic", "views": 18000, "dur": 800, "ts": NOW - 10 * DAY}],
            "shorts": []},
    CID_B: {"id": CID_B, "name": "Second Channel", "subs": 300, "handle": "@secondchannel", "fetched": NOW, "videos": [], "shorts": []}}
READS, FEEDS_ADDED, STEPS = [], [], []


def fake_channel_now(link, cb=None):
    READS.append(link)
    low = link.lower()
    if "unreadable" in low:
        raise SystemExit("Could not find that channel on YouTube - check the link (youtube.com/@yourchannel)")
    c = CHANNELS[CID_B] if ("secondchannel" in low or CID_B.lower() in low) else CHANNELS[CID_A]
    return dict(c), c["id"], True


def fake_ensure_feed(link, cid, own=False):
    FEEDS_ADDED.append(cid)
    return "Your channel was added to My feeds so Autopilot can watch your niche."


def no_full_setup(*a, **k):
    raise AssertionError("AP.setup (Full Autopilot) must never run from Link your channel")


AP._channel_now = fake_channel_now
AP._ensure_feed = fake_ensure_feed
AP.setup = no_full_setup
SECS = [{"id": "s1", "name": "My channel's niche", "refreshed": NOW - 3600}]
NFD.sections = lambda strict=False: [dict(s) for s in SECS]
NFD._RUN.clear()
WINNERS = [{"id": "w1", "title": "The Airship That Burned in 37 Seconds", "channel": "Megaprojects", "cid": "UC" + "m" * 22, "xn": 9.0,
            "vph": 400, "age_days": 12, "short": False},
           {"id": "w2", "title": "How the Titanic's Sister Ship Survived", "channel": "Ocean Docs", "cid": "UC" + "o" * 22, "xn": 5.2,
            "vph": 150, "age_days": 20, "short": False},
           {"id": "w3", "title": "The Bridge That Danced in the Wind", "channel": "Megaprojects", "cid": "UC" + "m" * 22, "xn": 2.4,
            "vph": 90, "age_days": 30, "short": False},
           {"id": "w4", "title": "Inside the Abandoned Soviet Space Shuttle", "channel": "Lost Places", "cid": "UC" + "l" * 22, "xn": 1.6,
            "vph": 300, "age_days": 9, "short": False},
           {"id": "w5", "title": "The Dam That Was Never Finished", "channel": "Lost Places", "cid": "UC" + "l" * 22, "xn": 1.3,
            "vph": 40, "age_days": 40, "short": False}]
WS = {"list": list(WINNERS)}
AP.niche_winners = lambda exclude_cid=None, n=60, short=False, hide=True, rep=None: [dict(w) for w in WS["list"]] if not short else []
AP.styles = lambda: [{"id": "doc", "name": "Documentary", "page": True}, {"id": "drawn", "name": "Drawn look", "page": False}]
AP.my_voices = lambda: [{"id": "clone:v1", "name": "My voice", "language": "en"}]
AP.kick = lambda why="", wait=20.0: {"lines": []}
AP.kick_words = lambda k: []


def reset():
    """a member who never linked: no Autopilot, no answers, no link.json"""
    shutil.rmtree(os.environ["YTA_AUTOPILOT_DIR"], ignore_errors=True)
    shutil.rmtree(os.environ["YTA_VIDEOPOST_DIR"], ignore_errors=True)
    os.makedirs(os.environ["YTA_AUTOPILOT_DIR"], exist_ok=True)
    for x in os.listdir(PROJ):
        shutil.rmtree(os.path.join(PROJ, x), ignore_errors=True)
    READS.clear(); FEEDS_ADDED.clear(); STEPS.clear(); NFD._RUN.clear()
    WS["list"] = list(WINNERS)
    LK.OFFER_TO = "all"


def answers3(**k):
    return dict({"kids": "no", "altered": "no", "paid": "no", "browser": "chrome"}, **k)


# ================================================================== STAGE
def test_stage():
    section("STAGE")
    reset()
    ok(LK.stage() == "offer", "a member who never linked and never skipped: the whole card (offer)")
    LK.later()
    ok(LK.stage() == "later" and LK.data().get("later"), "Set it up later: one small line (later), remembered in link.json")
    reset()
    LK.OFFER_TO = "new"
    ok(LK.stage() == "offer", "OFFER_TO new: a member with no video yet still gets the whole card")
    os.makedirs(os.path.join(PROJ, "my-first-video"))
    ok(LK.stage() == "later", "OFFER_TO new: a member who made a video gets the small line at once (the owner's question 1)")
    LK.OFFER_TO = "all"
    ok(LK.stage() == "offer", "OFFER_TO all (today): every member who has not linked or skipped sees the card")
    ch = {"link": "https://www.youtube.com/@MegaStories", "cid": CID_A, "handle": "@megastories"}
    ok(all(LK.same_channel(x, ch) for x in ("https://youtube.com/@megastories/videos", "youtube.com/@MegaStories/", "@megastories",
                                             f"https://www.youtube.com/channel/{CID_A}", "http://m.youtube.com/@megastories?si=x")),
       "the same channel by its link, its @handle or its channel id - no YouTube read")
    ok(not any(LK.same_channel(x, ch) for x in ("https://youtube.com/@secondchannel", f"youtube.com/channel/{CID_B}", "", "@mega")),
       "another channel (or nothing) is never taken for it")


# ================================================================== LINK
def test_link():
    section("LINK")
    reset()
    ok(raises(lambda: LK.link("not a channel", **answers3()), ValueError, "bad_link"), "not a YouTube link: bad_link")
    ok(raises(lambda: LK.link("https://youtube.com/@megastories", browser="chrome", post=True), ValueError, "no_answers"),
       "posting ON without YouTube's three answers: no_answers (only the member answers them)")
    ok(raises(lambda: LK.link("https://youtube.com/@megastories", kids="no", altered="no", paid="no", post=True, read=False), ValueError,
              "no_browser"), "posting ON without where the channel is signed in: no_browser")
    ok(raises(lambda: LK.link("https://youtube.com/@megastories", post=False, read=True), ValueError, "no_browser"),
       "reading Studio numbers without where the channel is signed in: no_browser")
    ok(raises(lambda: LK.link("https://youtube.com/@megastories", **answers3(kids="maybe")), ValueError, "bad_answer"), "a third answer: bad_answer")
    ok(raises(lambda: LK.link("https://youtube.com/@megastories", **answers3(browser="netscape")), ValueError, "bad_browser"),
       "an unknown browser: bad_browser")
    ok(not AP.state().get("channel") and not VP.answers()["auto"] and not READS, "a refused form reads nothing and turns nothing on")
    ok(raises(lambda: LK.link("https://youtube.com/@unreadable", post=True, read=True, **answers3()), SystemExit),
       "a channel YouTube cannot read: plain words")
    ok(not AP.state().get("channel") and not VP.answers()["auto"] and not VP.answers()["read"] and LK.stage() == "offer",
       "... and nothing is turned on (no channel, posting and reading off though the member said on, the card as it was)")
    READS.clear()
    r = LK.link("https://youtube.com/@megastories", profile=None, post=True, read=True, **answers3())
    st, a = AP.state(), VP.answers()
    ok(r["cid"] == CID_A and st["channel"]["cid"] == CID_A and st["channel"]["name"] == "Mega Stories" and len(READS) == 1,
       "a new channel: ONE read, Autopilot's own setup (the Autopilot page's Track my channel only)")
    ok(AP.mode(st) == "tracker" and not st.get("on") and AP.tracking(st), "linked = the tracker: no video made by itself, the views check on")
    ok(FEEDS_ADDED == [CID_A, CID_A] and "My feeds" in r["note"],
       "the niche: the channel becomes a My feeds feed (setup_tracker's own step, then link's own-feed check: 2026-11-22)")
    ok(a["auto"] and a["read"] and a["browser"] == "chrome" and (a["kids"], a["altered"], a["paid"]) == ("no", "no", "no"),
       "posting + Studio reading ON with the member's own answers (studio/videopost.py answers - one file for every switch)")
    d = LK.data()
    ok(d.get("linked") and d.get("cid") == CID_A and d.get("made_tracker") and not d.get("analytics_only") and LK.stage() == "linked",
       "link.json: linked, its channel, linking started the tracker; the card shows the channel")
    tr = AP.track_data()
    ok(len(tr["videos"]) == 5, "the channel's uploads are the tracker's first snapshot (the read at setup, no second read)")
    READS.clear(); FEEDS_ADDED.clear()
    LK.link("youtube.com/@MegaStories/videos", browser="edge", post=False, read=False)
    st, a = AP.state(), VP.answers()
    ok(not READS and FEEDS_ADDED == [CID_A] and st["channel"]["cid"] == CID_A,
       "the same channel again (another way of writing it): no read, Autopilot unchanged - its own feed made sure of every time "
       "(_ensure_feed, a no-op when it exists: 2026-11-22)")
    ok(not a["auto"] and not a["read"] and a["browser"] == "edge" and a["kids"] == "no" and LK.data()["analytics_only"],
       "Link for analytics only: posting off (the saved answers kept), reading off, the browser changed")
    with AP._state_edit() as s:                        # the member turns on Full Autopilot (the Autopilot page)
        s.update(mode="autopilot", on=True, style="doc", style_name="Documentary", voice="clone:v1", voice_name="My voice")
    ok(raises(lambda: LK.link("https://youtube.com/@secondchannel", **answers3()), ValueError, "other_channel"),
       "Full Autopilot on another channel: refused (other_channel) - HOME never switches it")
    st = AP.state()
    ok(st["channel"]["cid"] == CID_A and st["on"] and AP.mode(st) == "autopilot" and not VP.answers()["auto"],
       "... and nothing changed: the channel, Full Autopilot on, posting still off")
    READS.clear()
    LK.link(f"https://www.youtube.com/channel/{CID_A}", post=True, read=True, **answers3())
    st = AP.state()
    ok(not READS and AP.mode(st) == "autopilot" and st["on"] and st["style"] == "doc", "the Full Autopilot channel itself: linked, Autopilot untouched")
    with AP._state_edit() as s:                        # back to the tracker alone
        s.update(mode="tracker", on=False)
    READS.clear()
    r = LK.link("https://youtube.com/@secondchannel", post=False, read=False)
    st = AP.state()
    ok(r["cid"] == CID_B and st["channel"]["cid"] == CID_B and len(READS) == 2 and AP.mode(st) == "tracker",
       "the tracker on another channel: switched by the same setup (the old one archived by Autopilot)")
    ok(LK.data().get("made_tracker") and LK.data()["cid"] == CID_B,
       "... the tracker is still the one linking started (Unlink stops its views check), now on that channel")
    reset()
    with AP._state_edit() as s:                        # a member who set up the tracker on the Autopilot page, then links another channel
        s.update(channel={"link": "https://youtube.com/@megastories", "cid": CID_A, "name": "Mega Stories"}, mode="tracker", on=False,
                 tracking=True)
    LK.link("https://youtube.com/@secondchannel", post=False, read=False)
    ok(AP.state()["channel"]["cid"] == CID_B and not LK.data().get("made_tracker"),
       "a tracker the member set up themselves: linking another channel never marks it as linking's own")
    # (2026-11-22 review) posting / reading NOT said (the console, the API): both were ON by default outside the card, so a re-link
    # quietly turned posting back on. The release check (2026-11-23, A7): a new link with posting not said still turned it ON, and a
    # link after Unlink too. Now posting is never on by itself: a NEW link is refused (no_post) before anything is read or set up - the
    # member's own words first; a re-link and a link after Unlink keep the member's choice; Studio reading = their saved choice
    reset()
    VP.save_answers(**answers3())                      # (YouTube's three answers + a browser saved: a member who never linked)
    READS.clear()
    ok(raises(lambda: LK.link("https://youtube.com/@megastories"), ValueError, "no_post"),
       "a NEW link, posting not said: refused (no_post) - the member's own words first, never ON by itself (A7, 2026-11-23)")
    ok(not READS and not AP.state().get("channel") and not VP.answers()["auto"] and LK.stage() == "offer" and not LK.data(),
       "... nothing read, nothing set up, posting still off, the card as it was")
    VP.save_answers(auto=True)                         # (posting turned on on the Autopilot page - the channel never linked)
    ok(raises(lambda: LK.link("https://youtube.com/@megastories"), ValueError, "no_post") and not LK.data(),
       "... never linked, posting on from the Autopilot page: refused too - a new link always asks")
    VP.save_answers(auto=False)
    LK.later()
    ok(raises(lambda: LK.link("https://youtube.com/@megastories"), ValueError, "no_post") and not LK.data().get("linked"),
       "... after \"Set it up later\": refused too")
    r = LK.link("https://youtube.com/@megastories", post=True)
    a = VP.answers()
    ok(r["post"] and not r["post_default"] and a["auto"] and not a["read"] and LK.stage() == "linked",
       "the member's own \"on\": linked with posting ON - Studio reading stays off (never a default)")
    VP.save_answers(auto=False)                        # the member turns posting off (the Autopilot page / the card)
    r = LK.link("https://youtube.com/@megastories")
    ok(not r["post"] and r["post_default"] and not VP.answers()["auto"] and LK.data()["analytics_only"],
       "re-linked / \"change my link\" with posting not said: posting stays OFF as the member left it")
    LK.link("https://youtube.com/@megastories", post=True)
    LK.unlink()                                        # (posting was on: Unlink turns it off)
    r = LK.link("https://youtube.com/@megastories")
    ok(not r["post"] and r["post_default"] and not VP.answers()["auto"] and LK.stage() == "linked" and LK.data()["analytics_only"],
       "a link after Unlink with posting not said: Unlink's saved OFF stays off (it turned posting back ON - A7, 2026-11-23)")
    VP.save_answers(read=True)
    LK.link("https://youtube.com/@megastories")
    ok(VP.answers()["read"] and not VP.answers()["auto"], "reading not said on a re-link: the member's own choice stays (on here)")
    LK.link("https://youtube.com/@megastories", read=False)
    ok(not VP.answers()["read"], "... and said: their words win")
    ok("Claude will upload and schedule your videos to this channel." in LK.post_line() and "You can turn this off any time." in LK.post_line()
       and "--post off" in LK.post_line(), "the plain line the console / the API give (the card's own English words + how to turn it off)")


# ================================================================== LATER / UNLINK
def test_later():
    section("LATER")
    reset()
    LK.later()
    ok(LK.stage() == "later" and LK.view().get("relink") is False, "Set it up later (never linked: the card's form shows posting ON - "
                                                                   "the owner's design for a new link)")
    LK.link("https://youtube.com/@megastories", post=True, read=True, **answers3())
    ok(LK.stage() == "linked" and not LK.data().get("later"), "linking any time after: the same flow, the small line gone")
    LK.unlink()
    st, a, d = AP.state(), VP.answers(), LK.data()
    ok(not a["auto"] and not a["read"], "Unlink: posting off and Studio reading off (the member's two switches)")
    ok(LK.view().get("relink") is True, "... and the card's form shows that saved OFF when they link again - never posting pre-ticked "
                                        "ON after an Unlink (relink: link()'s keep-the-saved-choice rule - A7, 2026-11-23)")
    ok(not AP.tracking(st) and st["channel"]["cid"] == CID_A, "a views check linking itself started stops (the channel's history kept)")
    ok(LK.stage() == "later" and not d.get("linked") and d.get("unlinked"), "the card goes back to the small line")
    READS.clear()
    LK.link("https://youtube.com/@megastories", post=True, read=True, **answers3())
    st = AP.state()
    ok(not READS and AP.tracking(st) and LK.data().get("made_tracker") and LK.stage() == "linked",
       "linking the same channel again: its views check back on (no YouTube read) - Claude reads the channel again")
    LK.unlink()
    ok(not AP.tracking(AP.state()), "... and a second Unlink stops it again")
    LK.link("https://youtube.com/@megastories", post=True, read=True, **answers3())
    with AP._state_edit() as s:
        s.update(mode="autopilot", on=True, style="doc", style_name="Documentary", voice="clone:v1", voice_name="My voice", tracking=True)
    LK.unlink()
    st = AP.state()
    ok(AP.mode(st) == "autopilot" and st["on"] and AP.tracking(st), "a Full Autopilot member's Unlink leaves Autopilot as it is (its own page)")


# ================================================================== LOOK
def test_look():
    section("LOOK")
    reset()
    LK.link("https://youtube.com/@megastories", post=False, read=False)
    ok(not AP.can_make(), "linked, no style or voice yet: Make this video needs them")
    ok(raises(lambda: LK.set_look("nope", "clone:v1"), SystemExit), "an unknown style: refused")
    ok(raises(lambda: LK.set_look("doc", "clone:someone"), SystemExit), "a voice that is not the member's: refused (Autopilot speaks in YOUR voice)")
    st = LK.set_look("drawn", "clone:v1")
    ok(st["style"] == "drawn" and st["voice"] == "clone:v1" and st["render"] == "claude",
       "a style the studio cannot plan by itself: made in the Claude console (the Autopilot page's own rule)")
    st = LK.set_look("doc", AP.OWN)
    ok(st["render"] == "page" and st["voice_name"] == AP.OWN_NAME and AP.can_make(st), "the member's own voice-over is a voice too")
    ok(AP.mode(st) == "tracker" and not st.get("on"), "Full Autopilot stays off: only the videos the member picks are made")
    with AP._state_edit() as s:
        s["kind"] = "shorts"
    ok(raises(lambda: LK.set_look("doc", "clone:v1"), SystemExit), "a Shorts Autopilot: the Shorts format on the Autopilot page (refused here)")


# ================================================================== RELOOK
def test_relook():
    section("RELOOK")
    reset()
    import subprocess
    from studio import scripter as SC
    keep_lab, keep_styles = SC.LAB, AP.styles
    SC.LAB = os.path.join(TMP, "script_lab_relook")             # (the runs' voice-overs: a lab of this test, never this PC's)
    AP.styles = lambda: keep_styles() + [{"id": "doc2", "name": "Documentary Two", "page": True}]
    try:
        LK.link("https://youtube.com/@megastories", post=False, read=False)
        LK.set_look("drawn", "clone:v1")
        cid = (AP.state().get("channel") or {}).get("cid")
        os.makedirs(SC.D("scripts", "s_made"), exist_ok=True)   # its voice-over made (in a clone deleted since)
        open(SC.D("scripts", "s_made", "voice.mp3"), "wb").write(b"\0" * 64)
        json.dump({"voice_pick": "clone:gone"}, open(SC.D("scripts", "s_made", "meta.json"), "w"))
        os.makedirs(SC.D("scripts", "s_busy"), exist_ok=True)   # being spoken right now (a fresh voice_status)
        json.dump({"voice_status": "speaking 40%"}, open(SC.D("scripts", "s_busy", "meta.json"), "w"))
        os.makedirs(SC.D("scripts", "s_t"), exist_ok=True)      # tried once, then it died with the studio (a 20-minute-old voice_status)
        with open(SC.D("scripts", "s_t", "meta.json"), "w") as f:
            json.dump({"voice_status": "speaking 40%"}, f)
        os.utime(SC.D("scripts", "s_t", "meta.json"), (NOW - 1200, NOW - 1200))
        base = {"kind": "long", "style": "drawn", "voice": "clone:v1", "render": "claude", "cid": cid, "created": NOW}
        for rid, extra in (("r_voice", {"stage": "voice", "sid": "s_none", "kit": {"title": "The Yacht That Rolled in the Night"}}),
                           ("r_script", {"stage": "script", "idea": {"subject": "A storm off the cape"}}),
                           ("r_render", {"stage": "render", "sid": "s_r", "kit": {"title": "Not sent yet"}}),
                           ("r_made", {"stage": "render", "sid": "s_made", "voice": "clone:gone", "kit": {"title": "Its clone was deleted"}}),
                           ("r_busy", {"stage": "voice", "sid": "s_busy", "kit": {"title": "Being spoken"}}),
                           ("r_tried", {"stage": "voice", "sid": "s_t", "voice_tries": 1, "kit": {"title": "Tried once"}}),
                           ("r_err", {"stage": "error", "error": "the script failed", "idea": {"subject": "A failed one"}}),
                           ("r_sent", {"stage": "render", "sid": "s_s", "slug": "proj-sent", "kit": {"title": "Already in the editor"}}),
                           ("r_sound", {"stage": "sound", "sid": "s_snd", "slug": "proj-sound", "style": "doc", "render": "page",
                                        "kit": {"title": "At its sound pass"}}),
                           ("r_other", {"stage": "voice", "sid": "s_o", "cid": "UC" + "z" * 22, "kit": {"title": "Another channel's"}}),
                           ("r_short", {"stage": "voice", "sid": "s_sh", "kind": "shorts", "kit": {"title": "A Short"}}),
                           ("r_done", {"stage": "ready", "sid": "s_d", "kit": {"title": "Finished"}})):
            AP.run_put(dict(base, id=rid, **extra))
        st = LK.set_look("doc", AP.OWN)
        rl = {x["run"]: x for x in st["relook"]}
        g = {k: AP.run_get(k) for k in ("r_voice", "r_script", "r_render", "r_made", "r_busy", "r_tried", "r_err", "r_sent", "r_sound",
                                        "r_other", "r_short", "r_done")}
        ok(g["r_voice"]["style"] == "doc" and g["r_voice"]["render"] == "page" and g["r_voice"]["voice"] == AP.OWN
           and rl["r_voice"]["style"] and rl["r_voice"]["voice"],
           "at its voice stage with nothing of its voice-over made or being made: the new style, its renderer AND the new voice")
        ok(g["r_script"]["style"] == "doc" and g["r_script"]["voice"] == AP.OWN and rl["r_script"]["voice"],
           "a video still at its script: the new style and the new voice")
        ok(g["r_render"]["style"] == "doc" and g["r_render"]["voice"] == "clone:v1" and rl["r_render"]["voice_why"] == "made",
           "at render with no project yet: the new style; its voice stays - its voice-over is made (to_video uses it)")
        ok(g["r_made"]["voice"] == "clone:gone" and rl["r_made"]["voice_kept"] and rl["r_made"]["voice_why"] == "made",
           "at render, its clone deleted since: it keeps its voice and says why (the video ships in it - never a line saying otherwise)")
        ok(g["r_busy"]["voice"] == "clone:v1" and rl["r_busy"]["voice_why"] == "busy",
           "a voice-over being spoken now (a fresh voice_status): it keeps its voice and says so")
        ok(g["r_tried"]["voice"] == AP.OWN and g["r_tried"].get("voice_tries") == 0 and rl["r_tried"]["voice"]
           and not rl["r_tried"]["voice_kept"],
           "a voice-over tried once that nothing speaks now (it died with the studio: a 20-minute-old voice_status): it switches and "
           f"its tries start again - never 'being spoken now' ({rl['r_tried']})")
        ok(g["r_err"]["style"] == "doc" and g["r_err"]["voice"] == AP.OWN and rl["r_err"]["failed"],
           "a failed video (no project): it switches too - its Try again makes it in the new look")
        ok(g["r_sent"]["style"] == "drawn" and rl["r_sent"]["kept"] and not rl["r_sent"]["switched"]
           and g["r_sound"]["voice"] == "clone:v1" and rl["r_sound"]["kept"],
           "its render request made (a project, or its sound pass): keeps its look and voice, and says so")
        ok(all(g[k]["style"] == "drawn" and g[k]["voice"] == "clone:v1" for k in ("r_other", "r_short", "r_done"))
           and not {"r_other", "r_short", "r_done"} & set(rl), "another channel's video, a Short and a finished video: untouched")
        ok(any("new look" in m for _, m in g["r_voice"].get("log") or []), "the run's log says it")
        # Who renders: the member's own choice stays - through a look to a console-only style and back to a page style too (the
        # 22:58 review, low 3: the "Claude console" choice was lost there)
        for choice in ("page", "claude"):
            with AP._state_edit() as s_:
                s_.update(style="doc", render=choice)            # (the member's choice for doc, a page-capable style)
                s_.pop("render_pick", None)
            AP.run_put(dict(base, id="r_choice", stage="script", style="doc", render=choice, idea={"subject": "Their own choice"}))
            mid = LK.set_look("drawn", AP.OWN)                    # a console-only style: the console anyway
            AP.run_put(dict(base, id="r_forced", stage="script", style="drawn", render="claude", idea={"subject": "Forced console"}))
            st2 = LK.set_look("doc2", AP.OWN)                     # ...and back to a page style
            ok(mid["render"] == "claude" and st2["render"] == choice and AP.run_get("r_choice")["render"] == choice
               and AP.run_get("r_forced")["render"] == choice,
               f"Who renders: the member's choice ({choice}) survives a console-only style and back to a page style - the state and "
               f"the videos in the making, the console-only style's own one too ({mid['render']} -> {st2['render']}, "
               f"{AP.run_get('r_choice')['render']}, {AP.run_get('r_forced')['render']})")
        # an own voice-over not uploaded yet + a clone: it switches - and add_voice refuses then
        AP.run_put(dict(base, id="r_own", stage="voice", sid="s_own", voice=AP.OWN, style="doc2", render="page",
                        kit={"title": "Waiting for your recording"}))
        os.makedirs(SC.D("scripts", "s_own"), exist_ok=True)
        json.dump({}, open(SC.D("scripts", "s_own", "meta.json"), "w"))
        st3 = LK.set_look("doc2", "clone:v1")
        ok(AP.run_get("r_own")["voice"] == "clone:v1" and {x["run"]: x for x in st3["relook"]}["r_own"]["voice"],
           "your own voice-over not uploaded yet + a cloned voice: it switches (Autopilot speaks it)")
        snd = os.path.join(TMP, "own_upload.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "21", snd],
                       capture_output=True, timeout=120)
        ok(os.path.isfile(snd) and raises(lambda: AP.add_voice("r_own", snd), SystemExit)
           and not os.path.exists(SC.D("scripts", "s_own", "voice.mp3")),
           "add_voice refuses an upload once the video's voice is a clone (no voice.mp3 written over Autopilot's)")
        # the busy lock: refused before anything changes
        class NoLock:
            ok = False

            def __init__(self, *a, **k):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        keep_lock = AP._Lock
        AP._Lock = NoLock
        try:
            busy = raises(lambda: LK.set_look("doc", AP.OWN), SystemExit)
        finally:
            AP._Lock = keep_lock
        ok(busy and AP.state()["style"] == "doc2", "Autopilot busy with a step past 30 s: `look` refuses (Try again) - nothing changed")
        # the render step makes it in the NEW look
        calls, keep = [], (SC.to_video, AP.heavy_jobs, AP._drawn_why)

        def fake_to_video(sid, style, title=None):
            calls.append(style)
            raise SystemExit("stop here (selftest)")
        SC.to_video, AP.heavy_jobs, AP._drawn_why = fake_to_video, (lambda: 0), (lambda s: "")
        try:
            r = AP.run_get("r_render")
            AP._step(r, auto=False, in_server=False)
        finally:
            SC.to_video, AP.heavy_jobs, AP._drawn_why = keep
        ok(calls == ["doc2"], f"the render step sends it to the editor in the NEW look ({calls})")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            LK.main(["look", "--style", "drawn", "--voice", AP.OWN])
        txt = out.getvalue()
        ok('the video in the making - "A storm off the cape" - switches to Drawn look' in txt
           and '"Already in the editor" is already in the editor: it keeps its look' in txt
           and "its voice-over is being spoken now" in txt and "its voice-over is already made" in txt,
           f"look (console): the video that switches, the one that keeps its look, and why a voice stays ({txt.strip()[:400]})")
        from flask import Flask
        from app import aplink_api as LA
        fa = Flask("aplink_relook")
        fa.register_blueprint(LA.bp)
        j = fa.test_client().post("/api/link/look", json={"style": "doc", "voice": AP.OWN}).get_json()
        rj = j.get("relook") or []
        ok(j.get("stage") and {x["run"] for x in rj if x["kept"]} == {"r_sent", "r_sound"}
           and any(x["run"] == "r_busy" and x["voice_why"] == "busy" for x in rj),
           f"POST /api/link/look: the card + relook (switched / kept / why a voice stays) ({[x['run'] for x in rj]})")
        js = open(os.path.join(ROOT, "app", "static", "linkchannel.js"), encoding="utf-8").read()
        keys = ("link.look_switched", "link.look_kept", "link.look_switched_voice", "link.look_switched_both", "link.look_voice_made",
                "link.look_voice_busy", "link.look_failed", "link.look_failed_voice", "link.look_failed_both")
        langs = {}
        for lang in ("en", "fr", "de", "es", "nl", "pt-BR", "ar"):
            d = json.load(open(os.path.join(ROOT, "app", "static", "i18n", lang + ".json"), encoding="utf-8"))
            langs[lang] = all("{title}" in (d.get(k) or "") for k in keys)
        ok("relookNote(r.relook)" in js and all(f't("{k}"' in js for k in keys) and all(langs.values()),
           f"the card says it after Make it - a voice-only switch, both, a kept voice and why (7 languages: {langs})")
        en_ = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
        ok("else if (x.switched && x.failed)" in js and js.index("x.switched && x.failed") < js.index('t("link.look_switched_both"')
           and all("failed video" in en_[k] and "in the making" not in en_[k] for k in keys[-3:])
           and "only while no voice-over is made or being" in js,
           "the card never calls a failed video 'the video in the making' (its Try again takes the new look), and its comment "
           "says 'made or being spoken' (the 22:58 review, low 4)")
        src = open(os.path.join(ROOT, "studio", "autopilot.py"), encoding="utf-8").read()
        ok('_log(r, f"voice-over started in {vn}")' in src, "the voice step's log names the RUN's own voice (not the state's)")
        # review of fix/look-switches-run (N1, P1b, N2): the member's uploaded recording stays; a failed voice-over switches
        spoken, keep_v = [], (SC.voice, AP.heavy_jobs)

        def fake_voice(sid, v=None):                   # what SC.voice leaves at its end (no voice engine): voice.mp3 + meta voice_pick
            spoken.append((sid, v))
            with open(SC.D("scripts", sid, "voice.mp3"), "wb") as f:
                f.write(("CLONE-" + str(v)).encode())
            with SC._edit(SC.D("scripts", sid, "meta.json")) as m:
                m["voice_pick"] = v; m.pop("voice_status", None); m.pop("voice_error", None)

        def script(sid, meta, voice=None):
            os.makedirs(SC.D("scripts", sid), exist_ok=True)
            with open(SC.D("scripts", sid, "script.md"), "w", encoding="utf-8") as f:
                f.write("# A title\n\nSome narration here.\n")
            with open(SC.D("scripts", sid, "meta.json"), "w") as f:
                json.dump(meta, f)
            if voice is not None:
                with open(SC.D("scripts", sid, "voice.mp3"), "wb") as f:
                    f.write(voice)

        def step(rid):                                 # one making step in the studio (in_server: it starts a voice-over)
            AP._step(AP.run_get(rid), auto=False, in_server=True)
            t = AP._THREADS.get(rid)
            if t:
                t.join(10)
            return AP.run_get(rid)
        SC.voice, AP.heavy_jobs = fake_voice, (lambda: 0)
        try:
            rec = b"MEMBER-RECORDING"
            script("s_up", {"voice_pick": AP.OWN, "voice_label": AP.OWN_NAME}, rec)    # (a) uploaded, then the send to the editor failed
            AP.run_put(dict(base, id="r_up", stage="error", sid="s_up", voice=AP.OWN, style="doc",
                            error="could not send it to the editor: stop here", kit={"title": "Your recording, send failed"}))
            script("s_up2", {"voice_pick": AP.OWN, "voice_label": AP.OWN_NAME}, rec)   # (b) the same, at its voice stage after a Try again
            AP.run_put(dict(base, id="r_up2", stage="error", sid="s_up2", voice=AP.OWN, style="doc2",
                            error="could not send it to the editor: stop here", kit={"title": "Your recording, tried again"}))
            AP.retry("r_up2")
            script("s_gone", {"voice_error": "voice clone:gone2 not found"})           # (c) its clone was deleted while it spoke
            AP.run_put(dict(base, id="r_gone", stage="error", sid="s_gone", voice="clone:gone2", style="doc", voice_tries=1,
                            error="the voice-over failed: voice clone:gone2 not found", kit={"title": "Its clone went away"}))
            script("s_dead", {"voice_error": "the voice engine stopped"})               # (d) failed, its step has not failed the video yet
            AP.run_put(dict(base, id="r_dead", stage="voice", sid="s_dead", voice="clone:gone2", style="doc2", voice_tries=1,
                            kit={"title": "Its voice-over failed"}))
            st4 = LK.set_look("doc2", "clone:v1")
            rl4 = {x["run"]: x for x in st4["relook"]}
            up, up2, gone, dead = (rl4.get(k) or {} for k in ("r_up", "r_up2", "r_gone", "r_dead"))
            ok(AP.run_get("r_up")["voice"] == AP.OWN and up.get("voice_kept") and up.get("voice_why") == "made"
               and "it keeps its voice (its voice-over is already made)" in (LK.relook_line(up, st4) if up else ""),
               f"(a) your recording is in, the send to the editor failed + a cloned voice: it keeps your recording and says so ({up})")
            ok(AP.run_get("r_up2")["stage"] == "voice" and AP.run_get("r_up2")["voice"] == AP.OWN and up2.get("voice_kept")
               and up2.get("voice_why") == "made", f"(b) the same at its voice stage right after a Try again: it keeps it ('made') ({up2})")
            AP.retry("r_up")
            ra, rb = step("r_up"), step("r_up2")
            ok(ra["stage"] == "render" and rb["stage"] == "render" and not spoken
               and all(open(SC.D("scripts", s, "voice.mp3"), "rb").read() == rec for s in ("s_up", "s_up2")),
               f"(a) + (b) the Try again and one voice step: at render, your recording untouched - never spoken over ({spoken})")
            ok(AP.run_get("r_gone")["voice"] == "clone:v1" and AP.run_get("r_gone").get("voice_tries") == 0 and gone.get("voice")
               and gone.get("failed") and "My voice" in (LK.relook_line(gone, st4) if gone else ""),
               f"(c) a failed clone voice-over, its clone deleted since + a new clone: it switches, its tries reset ({gone})")
            AP.retry("r_gone")
            rc = step("r_gone")
            ok(rc["stage"] == "voice" and rc["voice"] == "clone:v1" and ("s_gone", "clone:v1") in spoken,
               f"(c) the Try again and one voice step: the NEW clone speaks it ({spoken})")
            rd = step("r_dead")
            ok(dead.get("voice") and rd["stage"] == "voice" and ("s_dead", "clone:v1") in spoken,
               "(d) a failed voice-over its step has not failed yet + a new clone: it switches and its next voice step speaks it - "
               f"never a fail on the old voice's error ({rd.get('stage')}: {rd.get('error') or rd.get('detail')})")
            # the 22:58 review, lows 1-2: `look` and the voice step share ONE rule for "made" and ONE for "being spoken"
            keep_mv = AP.my_voices
            AP.my_voices = lambda: keep_mv() + [{"id": "clone:v2", "name": "Second voice", "language": "en"}]
            try:
                script("s_page", {"voice": "uploaded"}, rec)     # (e) the member's recording uploaded on the Script Reaper PAGE
                AP.run_put(dict(base, id="r_page", stage="voice", sid="s_page", voice=AP.OWN, style="doc2",
                                kit={"title": "Uploaded on the Script Reaper page"}))
                script("s_slow", {"voice_status": "40% speaking"})   # (f) its progress moved 5 min ago (the step's old rule: 120 s)
                os.utime(SC.D("scripts", "s_slow", "meta.json"), (time.time() - 300, time.time() - 300))
                AP.run_put(dict(base, id="r_slow", stage="voice", sid="s_slow", voice="clone:v2", style="doc2", voice_tries=1,
                                kit={"title": "Spoken slowly"}))
                st5 = LK.set_look("doc2", "clone:v1")
                rl5 = {x["run"]: x for x in st5["relook"]}
                pg, sl = rl5.get("r_page") or {}, rl5.get("r_slow") or {}
                spoken.clear()
                re_, rs_ = step("r_page"), step("r_slow")
                ok(AP.run_get("r_page")["voice"] == AP.OWN and pg.get("voice_kept") and pg.get("voice_why") == "made"
                   and re_["stage"] == "render" and open(SC.D("scripts", "s_page", "voice.mp3"), "rb").read() == rec
                   and ("s_page", "clone:v1") not in spoken,
                   f"(e) a recording uploaded on the Script Reaper page (meta voice 'uploaded'): `look --voice` keeps it ('made') and "
                   f"the voice step sends it to render - never spoken over ({pg}, {re_.get('stage')}: {re_.get('detail')})")
                ok(sl.get("voice_why") == "busy" and AP.run_get("r_slow")["voice"] == "clone:v2" and rs_["stage"] == "voice"
                   and rs_.get("voice_tries") == 1 and not spoken and "40% speaking" in (rs_.get("detail") or ""),
                   f"(f) a voice-over whose progress moved 5 min ago: `look` says 'being spoken now' AND the step waits for it - "
                   f"never the OLD voice started again ({sl}, {rs_.get('detail')}, {spoken})")
            finally:
                AP.my_voices = keep_mv
        finally:
            SC.voice, AP.heavy_jobs = keep_v
    finally:
        SC.LAB, AP.styles = keep_lab, keep_styles


# ================================================================== VIEW
def test_view():
    section("VIEW")
    reset()
    v = LK.view()
    ok(v["stage"] == "offer" and v["link"] == "" and v["missing"] == ["kids", "altered", "paid"] and v["posting_time"] == "17:00",
       "offer: an empty form, YouTube's questions unanswered, the posting time")
    LK.link("https://youtube.com/@megastories", post=True, read=True, **answers3())
    v = LK.view()
    y, n, m = v["you"], v["niche"], v["make"]
    ok(v["stage"] == "linked" and y["name"] == "Mega Stories" and y["subs"] == 12000 and y["uploads"] == 5 and y["read"],
       "1. your channel: name, subscribers, the uploads tracked")
    _tr0 = LK.AP.track_data()
    LK.AP._w(LK.AP._cf("track.json"), dict(_tr0, subs=12500))
    ok(LK.view()["you"]["subs"] == 12500, "... the subscribers of the tracker's newest read, not the count read at setup (2026-11-21)")
    LK.AP._w(LK.AP._cf("track.json"), _tr0)
    ok(y["best"] and y["best"]["id"] == "v1" and y["best"]["x"] == 3.6, f"... your best: the Concorde video at {y['best']['x']}x your median")
    ok(n["feeds"] == 1 and n["read"] and not n["busy"] and n["outliers"] == 3 and n["channels"] == 2 and (n["lo"], n["hi"]) == (2.4, 9.0)
       and [w["id"] for w in n["top"]] == ["w1", "w2", "w3"], "2. your niche: 3 winners at 2.4-9x on 2 channels (My feeds), the top 3")
    f = v["first"]
    ok(f["key"] == "w1" and f["why"] == {"kind": "niche", "x": 9.0, "channel": "Megaprojects"} and not f["picked"]
       and f["ref"] == "https://youtu.be/w1", "3. your first video: Autopilot's next pick with ITS reason in real numbers (9x in the niche)")
    ok([o["key"] for o in v["others"]] == [i["key"] for i in AP.ideas(200, AP.report(), WINNERS)][1:4] == ["w2", "w4", "w3"]
       and all(o["subject"] and o["channel"] for o in v["others"]), "3 other ideas in Autopilot's own ranking (views / hour first), each with its channel")
    ok(not m["can"] and [s["id"] for s in m["styles"]] == ["doc", "drawn"] and m["voices"][0]["id"] == "clone:v1",
       "no style / voice yet: the card's one-time pick lists the styles and the member's voices")
    LK.set_look("doc", "clone:v1")
    AP.make_idea("w2")
    v = LK.view()
    ok(v["make"]["can"] and "styles" not in v["make"] and v["make"]["queued"] == ["w2"] and v["first"]["key"] == "w2" and v["first"]["picked"],
       "Make this video on another idea: the member's pick is the first video (Autopilot's own queue)")
    ok(v["make"]["style"] == "Documentary" and v["make"]["voice"] == "My voice" and not v["make"]["own"], "the style + voice it is made with")
    keep_tab = os.environ.get("YTA_ASSISTANT")
    os.environ["YTA_ASSISTANT"] = "1"                  # Claude's own pick is the AI assistant tab's (BETA)
    try:
        k = AP.add_idea("The Lighthouse Ferry That Vanished in the Fog", why="the channel's hits are ships lost in fog (an invented 8x, 5x)",
                        ref="https://www.example.org/ferry-inquiry-report")
        v = LK.view()
        f = v["first"]
        ok(f["key"] == k and f["kind"] == "claude" and f["claude_why"].startswith("the channel's hits are ships lost in fog")
           and f["ref"].startswith("https://www.example.org/") and [o["kind"] for o in v["others"]][:1] == [""],
           "Claude's own pick as the first video: marked as Claude's, with Claude's own reason and its source - the niche's ideas below "
           "keep theirs (2026-11-21: the card showed no reason and called the source \"the video it comes from\")")
        ok(not f["picked"], "... never badged \"your pick\" (it is queued too - 2026-11-22 review)")
        WS["list"] = []
        v = LK.view()
        ok(v["first"] and v["first"]["key"] == k, "the niche has no winners yet: Claude's own pick still shows (ideas() reads an empty list)")
        WS["list"] = list(WINNERS)
        AP.drop_idea(k)
    finally:
        if keep_tab is None:
            os.environ.pop("YTA_ASSISTANT", None)
        else:
            os.environ["YTA_ASSISTANT"] = keep_tab
    ok(LK.view()["first"]["key"] == "w2", "... taken off again: the member's pick is first again")
    NFD._RUN["s1"] = {"pct": 30, "detail": "watching"}
    ok(LK.view()["niche"]["busy"], "the niche being read (My feeds' refresh): step 2 works")
    NFD._RUN["s1"] = {"error": "YouTube is blocking this PC for about an hour"}
    ok(LK.view()["niche"]["error"].startswith("YouTube is blocking"), "a refresh that failed: its reason")
    NFD._RUN.clear()
    WS["list"] = []
    v = LK.view()
    ok(v["first"] is None and v["others"] == [] and v["niche"]["outliers"] == 0, "no winner yet: no first video (never a made-up one)")
    WS["list"] = list(WINNERS)
    real = AP.state
    AP.state = lambda strict=False: AP._Unread()
    try:
        ok(LK.view() is None, "Autopilot's settings met a rewrite: None (the page keeps what it shows and asks again)")
    finally:
        AP.state = real


# ================================================================== API
def test_api():
    section("API")
    reset()
    from flask import Flask
    from app import aplink_api as LA
    LA._first_step = lambda: STEPS.append(1)
    fa = Flask("aplink_selftest")
    fa.register_blueprint(LA.bp)
    c = fa.test_client()
    r = c.get("/api/link")
    ok(r.status_code == 200 and r.get_json()["stage"] == "offer", "GET /api/link: the card")
    r = c.post("/api/link", json={"link": "hello"})
    ok(r.status_code == 400 and r.get_json()["code"] == "bad_link", "a bad link: 400 bad_link (the page has its own words)")
    r = c.post("/api/link", json={"link": "https://youtube.com/@megastories", "browser": "chrome", "post": True})
    ok(r.status_code == 400 and r.get_json()["code"] == "no_answers", "posting without the answers: 400 no_answers")
    r = c.post("/api/link", json={"link": "https://youtube.com/@unreadable", "post": False, "read": False})
    ok(r.status_code == 400 and r.get_json()["code"] == "read" and "Could not find" in r.get_json()["error"], "an unreadable channel: 400 read + why")
    # (A7, the release check 2026-11-23) a post / read that is not true / false was read as "not said" - and a new link then turned
    # posting ON
    for bad in ({"post": "yes"}, {"post": 1}, {"post": None}, {"read": "true"}, {"read": 0}):
        r = c.post("/api/link", json=dict(answers3(), link="https://youtube.com/@megastories", **bad))
        ok(r.status_code == 400 and r.get_json()["code"] == "bad_answer",
           f"POST /api/link {bad}: 400 bad_answer - anything but true / false is no answer, never \"not said\" (A7)")
    ok(not VP.answers()["auto"] and not VP.answers()["read"] and not AP.state().get("channel") and LK.stage() == "offer",
       "... nothing linked, posting and reading still off")
    r = c.post("/api/link", json=dict(answers3(), link="https://youtube.com/@megastories"))
    ok(r.status_code == 400 and r.get_json()["code"] == "no_post" and not VP.answers()["auto"] and not AP.state().get("channel"),
       "POST /api/link with no post on a NEW link: 400 no_post - nothing linked, posting off (the card always sends its switch)")
    r = c.post("/api/link/later")
    ok(r.status_code == 200 and r.get_json()["stage"] == "later", "POST /api/link/later: the small line")
    r = c.post("/api/link", json=dict(answers3(), link="https://youtube.com/@megastories", post=True, read=True))
    j = r.get_json()
    ok(r.status_code == 200 and j["stage"] == "linked" and j["first"]["key"] == "w1" and "My feeds" in j["note"] and STEPS == [1],
       "POST /api/link: linked, the card with the first video, the tracker's first step started")
    ok(j["post_line"].startswith("Claude will upload and schedule your videos to this channel."), "posting on: the card's plain line goes with it")
    VP.save_answers(auto=False, read=False)            # the member turned both off since
    j = c.post("/api/link", json={"link": "https://youtube.com/@megastories"}).get_json()
    ok(j["stage"] == "linked" and not VP.answers()["auto"] and not VP.answers()["read"] and j["post_line"] == "",
       "POST /api/link with no post / read (a missing field counted as yes - 2026-11-22 review): a re-link keeps both off")
    VP.save_answers(auto=True)
    r = c.post("/api/link/look", json={"style": "nope", "voice": "own"})
    ok(r.status_code == 400 and r.get_json()["code"] == "look", "a bad style: 400 look + why")
    r = c.post("/api/link/look", json={"style": "doc", "voice": "own"})
    ok(r.status_code == 200 and r.get_json()["make"]["can"] and r.get_json()["make"]["own"], "POST /api/link/look: the member's picks can be made")
    r = c.post("/api/link/unlink")
    ok(r.status_code == 200 and r.get_json()["stage"] == "later" and not r.get_json()["answers"]["auto"], "POST /api/link/unlink: off, the small line")
    real = AP.state
    AP.state = lambda strict=False: AP._Unread()
    try:
        ok(c.get("/api/link").get_json() == {"retry": True}, "a state read that met a rewrite: {retry: true}")
    finally:
        AP.state = real


# ================================================================== CLI
def test_cli():
    section("CLI")
    reset()

    def run(*a):
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            LK.main(list(a))
        return b.getvalue()
    out = run("show")
    ok("not linked yet" in out and "aplink link" in out, "show: not linked yet + how to link with the member's own words")
    out = run("link", "https://youtube.com/@megastories", "--post", "on")
    ok("three answers" in out and not AP.state().get("channel"), "link --post on without the answers: says what is missing, nothing set up")
    three = ("--browser", "chrome", "--kids", "no", "--altered", "no", "--paid", "no")
    out = run("link", "https://youtube.com/@megastories", *three)
    ok("nothing linked: posting is the member's own choice - ask them first" in out and "--post on" in out and "--post off" in out
       and not AP.state().get("channel") and not VP.answers()["auto"] and LK.stage() == "offer",
       "a new link with --post not said: refused - ask the member first (both answers named), nothing linked, posting off (A7, "
       "2026-11-23: it turned posting ON and only then said \"tell them\")")
    out = run("link", "https://youtube.com/@megastories", *three, "--post", "on")
    ok("LINKED - Mega Stories" in out and "posting: ON" in out and "3.6x" in out and "aplink make w1" in out and "9.0x its channel" in out,
       "link --post on (the member's word): the card in words - posting on, your best at 3.6x, the first video with its reason, how to make it")
    ok("Posting: ON. Claude will upload and schedule your videos to this channel. You can turn this off any time." in out
       and "--post off" in out, "posting on: the card's own plain line, with how to turn it off")
    ok("Studio numbers: not read" in out and not VP.answers()["read"], "--read not said: Studio reading stays off (the member turns it on)")
    out = run("link", "https://youtube.com/@megastories")
    ok("Posting: ON - the member's saved choice, kept (--post not said)." in out and VP.answers()["auto"],
       "a re-link with --post not said and posting on: kept, and said as the member's saved choice - never \"the member did not say\"")
    VP.save_answers(auto=False)
    out = run("link", "https://youtube.com/@megastories")
    ok("posting: off" in out and not VP.answers()["auto"] and "Claude will upload" not in out,
       "a re-link with --post not said: posting stays as the member left it (off), no posting line")
    run("link", "https://youtube.com/@megastories", "--post", "on")
    ok("look --style" in out, "no style / voice yet: says how to pick them")
    out = run("later")
    ok("Set it up later" in out, "later")
    out = run("unlink")
    ok("Unlinked" in out and LK.stage() == "later" and not VP.answers()["auto"], "unlink")


# ================================================================== PAGE
def test_page():
    section("PAGE")
    idx = read("app", "static", "index.html")
    js = read("app", "static", "linkchannel.js")
    vp = read("app", "static", "videopost.js")
    aph = read("app", "static", "autopilot.html")
    i_hero, i_card, i_setup = idx.find('class="hero heroTop"'), idx.find('id="linkCard"'), idx.find('id="setupTop"')
    ok(0 < i_hero < i_card < i_setup, "HOME: the card right under the hero, above the setup panels (no new tab)")
    ok(idx.find('src="/static/videopost.js"') < idx.find('src="/static/linkchannel.js"') > 0, "HOME loads linkchannel.js after videopost.js")
    ok("qsQ(a,u)" in vp and "qsB(a)" in vp and "function qsForm(a,u){return qsQ(a,u)+qsB(a);}" in vp and "qs(a,u,part)" in vp
       and "qsValues(root,u)" in vp, "videopost.js: ONE question form, its two parts exported (PostBox.qs / qsValues)")
    ok('pb.qs(a, U, "q")' in js and 'pb.qs(a, U, "browser")' in js and "pb.qsValues(box, U)" in js,
       "the card asks YouTube's three questions with the same form as every Post on YouTube box")
    ok("PostBox.apSwitch(el, v.answers" in js, "linked: the posting switch is the Autopilot page's own (one switch, one file)")
    ok('data-a="later"' in js and "/api/link/later" in js and "laterHtml" in js, "Set it up later -> one small line")
    ok('data-f="post"' in js and 'data-a="nopost"' in js and "f.post ? \" checked\"" in js
       and "post: v.stage === \"linked\" || v.relink ? !!a.auto : true" in js,
       "the posting switch is shown ON in the form for a new link, Link for analytics only turns it off")
    ok("/api/autopilot/idea/" in js and "/make" in js, "Make this video = Autopilot's own route (one code path)")
    ok('goIdea("#start")' in js and "ideation.start_title" in js, "no channel yet: Don't know where to start? (Ideation step 0)")
    ok(not re.search(r"\b(alert|confirm|prompt)\s*\(", js), "never the browser's own dialogs")
    ok("function typing()" in js and "if (!force && typing()) return;" in js and "ns.replaceWith(sw)" in js,
       "never repainted under a field being typed in; the switch keeps its questions across repaints")
    ok("const sw = box.querySelector(\"[data-f=post]\"); if (sw) sw.checked = S.f.post;" in js,
       "Link for analytics only really turns the switch off (the repaint reads the form back first - found by eye 2026-11-20)")
    ok('a === "readon" && !((S.v || {}).answers || {}).browser' in js, "Studio reading turned on with no browser saved: the form asks where first")
    ok('const CL = o => o && o.kind === "claude";' in js and 'CL(f) ? [t("autopilot.ideas.from_claude"), f.claude_why || ""]' in js
       and "host(f.ref)" in js and 'CL(o) ? t("autopilot.ideas.from_claude")' in js,
       "Claude's own pick on the card: its own reason (Claude's numbers), its source shown by the site's name - never \"the video it "
       "comes from\" or \"?x its channel's usual views\" (2026-11-21)")
    ok("TR&&!(V.link_on&&V.can_make)&&!(V.post&&V.post.auto)" in aph and "ps.hidden=other||" in aph,
       "the Autopilot page: the posting switch shows for a tracker whose picks can be made only once Link is released (link_on), never "
       "on the 2nd tracked channel's dashboard (2026-11-22 review)")
    ok("if (ASSIST || !v || v.stage !== \"linked\" || S.edit) return 60000;" in js and "!n.error && (n.busy || (fresh &&" in js
       and "v.now - v.linked_at < FAST_S" in js and '"linked_at": d.get("linked") if sg == "linked" else None' in read("studio", "aplink.py"),
       "the card asks every 6 s only in its first minutes or while the niche is read - never in the AI tab's one line, never after a "
       "failed read (it polled every 6 s for good - 2026-11-22 review)")
    ok('paid: a.paid || "", post: v.stage === "linked" || v.relink ? !!a.auto : true, read: !!a.read}' in js
       and '"relink": bool(d.get("linked") or d.get("unlinked"))' in read("studio", "aplink.py"),
       "the form: posting shown ON for a new link (the owner's design), the saved choice once the member linked before (after an "
       "Unlink: off - A7, 2026-11-23); Studio reading ticked only once the member ticked it")
    en = json.loads(read("app", "static", "i18n", "en.json"))
    pa = en["link.post_all"]
    ok(all(w in pa for w in ("title", "description", "chapters", "tags", "thumbnail", "end screen", "schedules", "your answers")),
       "the posting words say Claude even posts and fills in everything (title, description, chapters, tags, thumbnail, end screen)")
    ok(en["link.later"] == "Set it up later" and "Nothing here is required" in en["link.sub"], "Set it up later; nothing is required")
    # (2026-11-22 review G2) a stopped copy - the 48-hour update rule's 423 on Link my channel / Make this video: the card shows the
    # rule's own words, never "Could not read your channel:" / "That did not work:" in front (as HOME's Team card, tmErr); any other
    # refusal keeps the card's own words. The card's own post() run in node, its fetch answering as app/server.py's gate does
    i = js.index("const CODES = ")
    part = js[i:js.index("async function make(", i)]
    ok('stopped = j.update && j.update.state === "stopped" && typeof j.error === "string"' in part and "S.msg = stopped ? j.error :" in part,
       "a stopped copy: the card's message is the update rule's own words (the source)")
    node = shutil.which("node")
    if node:
        import subprocess
        gate = en["update.stop"].replace("{date}", "2026-11-20")
        stop = {"error": gate, "update": {"state": "stopped", "since": 1, "reason": "conflict", "files": [], "clock": False},
                "state": {"state": "error", "error": gate, "refused": True}}
        cases = [[423, stop], [400, {"error": "boom", "code": "read"}], [400, {"error": "x", "code": "bad_link", "update": {"state": "paused"}}]]
        tjs = os.path.join(TMP, "linkchannel_post_test.js")
        with open(tjs, "w", encoding="utf-8") as f:
            f.write("const S = {busy: false, msg: '', kind: '', v: {channel: 'Mega'}}, J = {};\n"
                    "const t = (k, p) => k + (p ? JSON.stringify(p) : ''), paint = () => {}, schedule = () => {};\n" + part +
                    "(async () => {\n  const out = [];\n"
                    "  for (const [status, body] of " + json.dumps(cases) + ") {\n"
                    "    globalThis.fetch = async () => ({ok: false, status, json: async () => body});\n"
                    "    out.push([await post('/api/link', {}, 'ok'), S.msg, S.kind]);\n"
                    "    out.push([await post('/api/autopilot/idea/k/make', {}, 'queued', true), S.msg, S.kind]);\n"
                    "  }\n  console.log(JSON.stringify(out));\n})();\n")
        pr = subprocess.run([node, tjs], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        try:
            got = json.loads(pr.stdout)
        except ValueError:
            got = None
        want = [[None, gate, "err"], [None, gate, "err"], [None, 'link.err.read{"error":"boom"}', "err"],
                [None, 'link.err.failed{"error":"boom"}', "err"], [None, "link.err.bad_link", "err"], [None, 'link.err.failed{"error":"x"}', "err"]]
        ok(got == want, "a stopped copy: Link my channel and Make this video show the update rule's own words, nothing in front; a "
           "channel that cannot be read, a bad link, a failed Make as before (the card's own post() in node)"
           + ("" if got == want else f" - got {got or pr.stderr.strip()[-160:]}"))
    else:
        print("  (no node on this PC: the card's own post() was not run - the source check above was)")
    keys = set(re.findall(r'\bt\("((?:link|autopilot|ideation|post|common)\.[\w.]+)"', js))
    built = {"link.err." + c for c in ("bad_link", "bad_answer", "bad_browser", "no_answers", "no_browser")} | \
            {"autopilot.next.why_" + k for k in ("ret", "ctr", "views", "niche")}
    for code in ("en", "fr", "es", "de", "nl", "pt-BR", "ar"):
        d = json.loads(read("app", "static", "i18n", f"{code}.json"))
        miss = sorted(k for k in keys | built if k not in d)
        ok(not miss, f"{code}.json has every word of the card ({len(keys | built)} keys)" + (f" - missing {miss[:4]}" if miss else ""))


# ================================================================== DOCS
def test_docs():
    section("DOCS")
    sk = read(".claude", "skills", "autopilot-link", "SKILL.md")      # (2026-11-22, H: moved out of the autopilot skill's core)
    i = sk.find("## Link your channel")
    ok(i > 0 and "## Link your channel" not in read(".claude", "skills", "autopilot", "SKILL.md"),
       "the autopilot-link skill has the Link your channel section (moved, not copied)")
    part = sk[i:i + 6000]
    ok("python -m studio.aplink show" in part and "python -m studio.aplink link" in part and "studio --latest" in part,
       "... the member's Claude: show, link with the member's own words, the Studio numbers (Part 1's import)")
    ok("Channels like" in part and "nichefeed add" in part, "... maps the niche: the Niche Finder's Channels like <yours> -> My feeds")
    ok(re.search(r"never .{0,40}(password|sign in)", part, re.I) and "later" in part.lower(), "... the sign-in stays the member's; later is fine")
    for f in ("CLAUDE.md", "AGENTS.md"):
        ok('"link my channel"' in read(f), f"{f}: the skills table knows \"link my channel\"")


# ================================================================== NOPOST
def test_nopost():
    section("NOPOST")
    for p in (("studio", "aplink.py"), ("app", "aplink_api.py"), ("app", "static", "linkchannel.js")):
        s = read(*p)
        ok(not re.search(r"\b(webbrowser|selenium|playwright|pyautogui|subprocess|googleapiclient|requests\.post|urllib\.request)\b", s),
           f"{'/'.join(p)}: no browser driving, no uploads, no web calls")
        ok("youtube.com/upload" not in s and "studio.youtube.com" not in s, f"{'/'.join(p)}: never opens YouTube Studio or its upload page")


# ================================================================== SWITCH (released by the owner 2026-11-25; YTA_LINK=0 = off on one PC)
def test_off():
    section("SWITCH")
    from studio import flags as FL
    keep = {k: os.environ.get(k) for k in ("YTA_LINK", "YTA_ASSISTANT")}
    try:
        os.environ.pop("YTA_ASSISTANT", None)
        os.environ.pop("YTA_LINK", None)
        ok(FL.LINK_DEFAULT is True and FL.link() is True, "released (the owner, 2026-11-25): LINK_DEFAULT True - every member sees the card")
        os.environ["YTA_ASSISTANT"] = "0"
        ok(FL.link() is True, "the AI assistant tab off on this PC (YTA_ASSISTANT=0): the link stays on - it no longer needs the tab")
        os.environ["YTA_ASSISTANT"] = "1"
        ok(FL.link() is True, "the AI assistant tab on (YTA_ASSISTANT=1): on too")
        os.environ["YTA_LINK"] = "0"
        ok(FL.link() is False, "YTA_LINK=0 turns it off on this PC - it wins over the tab (the checks below run under it)")
        reset()
        from flask import Flask
        from app import aplink_api as LA
        fa = Flask("aplink_off")
        fa.register_blueprint(LA.bp)
        c = fa.test_client()
        ok(c.get("/api/link").status_code == 404 and c.get("/api/link?brief=1").status_code == 404,
           "off: GET /api/link answers 404, so HOME never draws the card (linkchannel.js keeps it hidden)")
        ok(all(c.post(u, json={}).status_code == 404 for u in ("/api/link", "/api/link/later", "/api/link/unlink", "/api/link/look")),
           "off: every POST /api/link* answers 404")
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            LK.main(["link", "https://youtube.com/@megastories", "--post", "off", "--read", "off"])
        ok("not on for this studio" in b.getvalue() and not AP.state().get("channel"), "off: the console says it is not on and links nothing")
        wn = json.loads(read("library", "whatsnew.json"))
        wn = wn if isinstance(wn, list) else wn.get("entries", wn.get("items", []))
        ids = [e.get("id") for e in wn]
        ent = next((e for e in wn if e.get("id") == "2026-11-25-link-your-channel"), {})
        tx = json.dumps(ent, ensure_ascii=False)
        fix = next((j for j, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn))
        ok(ent and ent.get("items") and ent.get("try") and ids.count(ent["id"]) == 1 and ids.index(ent["id"]) < fix
           and "2026-11-20-link-your-channel" not in ids and not any(x in tx for x in (".py", "studio.", "/api/", "--")),
           "What's new: the release entry (2026-11-25-link-your-channel) with its items and a try line, a feature above every Fix "
           "entry, in plain words - never under the build day's id")
        sk = read(".claude", "skills", "autopilot-link", "SKILL.md")
        i = sk.find("## Link your channel")
        core = read(".claude", "skills", "autopilot", "SKILL.md")
        ok("ON for every member (BETA - released by the owner)" in sk[i:i + 900] and "ON (BETA - released by the owner)" in core[:2500],
           "the skill tells the member's Claude it is on for every member - and the autopilot skill's guard rules say it first")
        srv = read("app", "server.py")
        ok("link=link()" in srv, "GET /api/flags says link too")
        js = read("app", "static", "linkchannel.js")
        i = js.find("async function load()")
        ok(i > 0 and "r.status === 404" in js[i:i + 500] and "return;" in js[i:i + 500],
           "HOME's card: a 404 (off) stops it - no card and no polling every minute on every member's HOME")
    finally:
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def main():
    t0 = time.time()
    try:
        for fn in (test_stage, test_link, test_later, test_look, test_relook, test_view, test_api, test_cli, test_page, test_docs, test_nopost, test_off):
            fn()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks, {time.time() - t0:.1f} s)")


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    main()
