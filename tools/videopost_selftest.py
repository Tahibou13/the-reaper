"""Post on YouTube self-test (studio/videopost.py, app/videopost_api.py, app/static/videopost.js + the two pages that show it, the
youtube-post skill). No network, no YouTube, no browser, no real account, nothing in the member's projects: fake projects in a temp folder,
a fake Autopilot run, autopilot.posted() replaced by a recorder.

  .venv\\Scripts\\python.exe tools\\videopost_selftest.py        -> "ALL OK (N checks)", else the failed checks (exit 1)

Sections:
  RULES    YouTube's limits: title 100 characters / no < >, description 5,000 BYTES / no < >, chapters (0:00 first, >= 3, going up,
           >= 10 s each, inside the video), tags 500 characters (commas + the quotes of a tag with a space count), link -> video id
  SLOT     the posting time (saved, bad time / bad zone refused), today vs the next day (30 minutes ahead), a day already marked is
           skipped (not for the same video), a named time zone across summer time, this PC's own zone, an unreadable saved zone
  ANSWERS  YouTube's three questions (only the member's answers: yes / no, refused otherwise), where the channel is signed in, the
           Autopilot upload setting (off by default; WHEN it went on: auto_at; its switch-on count: auto_n, kept while off), what
           is still missing (a video's own altered answer
           counts); each save one read-modify-write under the file's lock, its read strict (a refused read never wipes the answers;
           two threads saving at once lose nothing)
  DRYRUN   a long video from its script (chapters, verify warning, tags, thumbnail missing / ok / small / not 16:9 / over 2 MB),
           CHAPTERS.txt added, an Autopilot Short (its kit, hashtags in the description, no thumbnail check), a vertical video over
           3 minutes, no kit (the request's title), a missing file, the real ffprobe on a tiny clip (skipped without FFmpeg)
  MARK     scheduled -> post.json, a link -> the id (an Autopilot video's link goes to its tracker too), a bad link refused, clear
  QUEUE    "Upload it for me" = the member's yes: refused before the answers / on a FIX line / on a missing or posted video; the day kept
           for it (the next video skips it), a yes again keeps the day, cancel ("nope"), done --link after the upload ("uploaded by
           Claude", off the queue), a hand mark takes it off too; the Autopilot setting: off = nothing queued by itself, on = a video
           of the Autopilot channel that got ready AFTER it went on is queued (one ready before waits for the member's yes: "ask";
           another channel's never; a setting from before auto_at counts from the first queue()), held when a question is not
           answered, never put back after cancel, never when its tracker knows it
  PLAN     no yes = do not upload; the files to paste / pick (description.txt with its chapters, tags.txt, the thumbnail under a short
           clean name, one copy only); GO with the answers and the kept slot; Studio's date / time words; --offset (GMT-6, +5:30, ...);
           a kept day that passed gets the next free slot; the Autopilot setting turned off, a question cleared, a FIX line, posted,
           a missing file: do not upload
  API      GET / POST through Flask's test client: the answers, the refusals with their codes, a path outside projects refused
  PAGES    server.py registers the blueprint, its POST routes are in OPEN (the 48-hour rule never blocks them), both pages load
           videopost.js after thumbs.js and place / hold the box, no confirm / alert / prompt, every key the box and the module use
           is in the 7 dictionaries
  SKILL    the youtube-post skill: its frontmatter, the rules it gives Claude (the plan first, the member's yes, the sign-in is the
           member's, the extension's 10 MB limit, Escape, keep the tab open, Studio's time zone), its row in CLAUDE.md + AGENTS.md
  CONSOLE  check / slot / answers / want / plan / queue / cancel / done / done --clear
  GUIDE    the 6 posting steps in order (the guide next to the chat): done / now / wait, the member's ones, the page of each
           (/#post:<video>; the Autopilot page or none when My videos has no box), the look remembered per file (a remade
           video needs a new look), the yes ONLY from the chat (never the page's Upload it for me or the Autopilot setting; each
           not-done why; a done yes = plan() accepts it), scheduled or posted by hand (an Autopilot ready card's link too) = done,
           the console (guide, --looked, --json), the page link (no refresh race) + the skill's one yes rule
  CHANNEL  (2026-11-22, Part 0 of the member suggestions' item 1) the saved sign-in belongs to ONE channel (answers cid): 2 fake
           channels, posting on with A's AdsPower profile, "Make videos for this channel instead" -> B: upload.json untouched (still
           A's), the switch's note (console + page), B's ready video ASK (sign_in) - never queued; plan() of B's video refuses
           other_channel and names B, of A's names A and its profile; the guide, the box and the dashboard say it; the member's words
           (answers --channel) move it to B; a page form never moves an unchanged sign-in; an older answers file without cid reads as
           the Autopilot channel's and a switch pins it there (Autopilot's state, post_cid); a plain project plans as before; the
           skill's step 6.1, the 7 languages, What's new
  AUTOYES  (2026-11-22 re-review of aaba335) a yes the Autopilot setting gave is re-checked when it is used (queue's waiting list,
           plan: auto_old, and the AI tab's Posting list - aiassist._waiting, 2026-11-23): queued, setting off = not on the Posting
           list, off -> on again = not waiting, ask, a chat yes plans GO; queued for channel A, Autopilot on B = not waiting, plan
           refuses, B's own video queued + GO, back on A = A's counts again, B's not; a yes from before the update (no auto_at) = not
           waiting, plan refuses, the Posting list writes nothing; a page yes never re-checked; the console's and the skill's words
  CLOCK    (2026-11-23, the release check) auto_at = max(now, the newest ready time of a ready run, every channel's) - when it is
           turned on and when an older file's first queue() writes it: a video ready then waits for a yes even with a ready time
           ahead of the clock; a ready time over a minute ahead of this PC's clock = ask (clock), under a minute = as before. (The
           release review) the setting's yes counts under its own switch-on only (auto_n): one stamped while the clock ran ahead
           never comes back after off -> the clock put right -> on; an auto_at ahead of the clock never asks about the yes queue()
           just gave; a video ready before the setting went on, remade + finished again (`autopilot done`), still waits for a yes
  WORDS    (2026-11-23 release check) the posting words in all 7 languages - every box, the dashboard switch, Link your channel, the
           AI tab - never promise that every ready video goes up by itself: only the ones ready after posting went on, an older one
           waits for the member's yes, Claude posts at most two in one go; the skill's step 1 (the setting is the yes only for a
           video `queue` put on the queue) and What's new's two live posting items
  NOPOST  nothing in the module, the API or the box can reach YouTube: no HTTP client, no browser driver, the box only calls
           /api/videopost (Claude does the upload in the member's own browser, the studio never does)"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import ast, contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time
import datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="vpost_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")          # Autopilot's files (if anything touched them): temp only
os.environ["YTA_VIDEOPOST_DIR"] = os.path.join(TMP, "videopost")
os.environ.setdefault("YTA_NO_AUTOPILOT", "1")
sys.path.insert(0, ROOT)
from studio import autopilot as AP, premiere as PR, thumbnail as TH, videopost as VP  # noqa: E402

PROJ = os.path.join(TMP, "projects")
os.makedirs(PROJ)
VP.PROJ = TH.PROJ = PR.PROJ = PROJ
VP.D = os.environ["YTA_VIDEOPOST_DIR"]
RUNS, PROBE, POSTED = [], {}, []
VP._runs = lambda: [dict(r) for r in RUNS]
_real_probe = VP.probe
VP.probe = lambda p: PROBE.get(os.path.basename(p), (0.0, 0, 0))
AP.posted = lambda rid, link: POSTED.append((rid, link))
N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what)
        print(f"  FAIL {what}")
    return bool(cond)


def section(name):
    print(f"[{name}]")


def ids(d):
    return [c["id"] for c in d.get("checks") or []]


def project(slug, name, probe, script=None, chapters_txt=None, job=None):
    out = os.path.join(PROJ, slug, "out")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name), "wb") as f:
        f.write(b"\0" * 2048)
    PROBE[name] = probe
    if script is not None:
        open(os.path.join(PROJ, slug, "script.md"), "w", encoding="utf-8").write(script)
    if chapters_txt is not None:
        open(os.path.join(out, "CHAPTERS.txt"), "w", encoding="utf-8").write(chapters_txt)
    if job is not None:
        json.dump(job, open(os.path.join(PROJ, slug, "job.json"), "w", encoding="utf-8"))
    return f"{slug}/out/{name}"


def thumb(slug, size, name="ai_1.jpg", noise=False):
    from PIL import Image
    d = TH.folder(slug)
    os.makedirs(d, exist_ok=True)
    im = Image.frombytes("RGB", size, os.urandom(size[0] * size[1] * 3)) if noise else Image.new("RGB", size, (30, 60, 90))
    p = os.path.join(d, name)
    im.save(p, quality=100 if noise else 85)
    return p


SCRIPT = """# The Boat That Crossed Twice
TITLES: The Boat That Crossed Twice | Why This Boat Crossed The Atlantic Twice | 2 Crossings, 1 Boat
THUMBNAIL: "TWICE" | the same boat, twice | a trawler in a storm | circle: the bow
LENGTH: 20 min, 3000 words
## SCRIPT
Narration line one. Narration line two.
## BEATS
0 | Hook | open loop | the boat
## SOURCES TO CHECK
- the dates of both crossings
## DESCRIPTION
A trawler crosses the Atlantic two times in one year.

0:00 The first crossing
1:30 The storm
3:10 The second crossing

#trawler #atlantic #nordhavn
## TAGS
trawler, atlantic crossing, nordhavn, boat, ocean
"""                                                            # (studio/scripter.py SCRIPT_FORMAT's layout: ## TAGS comes last)


# ================================================================== RULES
def test_rules():
    section("RULES")
    ch = VP.chapters("Intro text\n0:00 Start\n(1:05) - The middle\n1:02:03 | The end\n12 apples\n")
    ok([c[0] for c in ch] == [0, 65, 3723] and ch[1][2] == "The middle" and ch[2][2] == "The end",
       f"chapters: times read from 0:00 / (1:05) - / 1:02:03 |, other lines ignored ({ch})")
    for desc, dur, want in [("0:00 A\n1:00 B\n2:00 C", 200, "chap_ok"), ("0:05 A\n1:00 B\n2:00 C", 200, "chap_first"),
                            ("0:00 A\n1:00 B", 200, "chap_few"), ("0:00 A\n2:00 B\n1:00 C", 300, "chap_order"),
                            ("0:00 A\n0:05 B\n2:00 C", 200, "chap_short"), ("0:00 A\n1:00 B\n2:00 C", 110, "chap_past"),
                            ("0:00 A\n1:00 B\n2:00 C", 125, "chap_short")]:
        out = []
        VP._check_chapters(VP.chapters(desc), dur, out)
        ok(want in [c["id"] for c in out], f"chapters {desc!r} in {dur} s -> {want} ({[c['id'] for c in out]})")
    ok(VP.tag_chars(["a b", "cd"]) == 8, "tags: \"a b\" counts 5 (its quotes), cd 2, the comma 1 = 8")
    tags, left = VP.fit_tags(["one, two", "<x>", "Same", "same", "#hash"] + [f"tag number {i:03d}" for i in range(60)])
    ok(tags[:4] == ["one two", "x", "Same", "hash"] and VP.tag_chars(tags) <= 500 and left > 0,
       f"tags: commas / < > / # cleaned, a repeat once, fitted under 500 ({VP.tag_chars(tags)}), {left} left out")
    for link, want in [("https://youtu.be/abcDEF12345", "abcDEF12345"), ("https://www.youtube.com/watch?v=abcDEF12345&t=3", "abcDEF12345"),
                       ("https://youtube.com/shorts/abcDEF12345?feature=x", "abcDEF12345"),
                       ("https://studio.youtube.com/video/abcDEF12345/edit", "abcDEF12345"), ("abcDEF12345", "abcDEF12345"),
                       ("https://example.com/watch?v=abcDEF12345", None), ("hello", None), ("", None)]:
        ok(VP.video_id(link) == want, f"video_id({link!r}) = {want}")


# ================================================================== SLOT
def at_local(y, m, d, h, mi, tz):
    from zoneinfo import ZoneInfo
    return dt.datetime(y, m, d, h, mi, tzinfo=ZoneInfo(tz)).timestamp()


def test_slot():
    section("SLOT")
    try:
        VP.save_settings("25:00")
        ok(False, "a time like 25:00 is refused")
    except ValueError as e:
        ok(str(e) == "bad_time", "a time like 25:00 is refused (bad_time)")
    try:
        VP.save_settings(tz="Mars/Olympus")
        ok(False, "an unknown time zone is refused")
    except ValueError as e:
        ok(str(e) == "bad_zone", "an unknown time zone is refused (bad_zone)")
    s = VP.save_settings("7:05", "local")
    ok(s == {"time": "07:05", "tz": ""} and VP.settings() == s, f"saved: 7:05 -> 07:05, local -> this PC's zone ({s})")
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo("America/Chicago")
        zones = True
    except Exception:  # noqa: BLE001
        zones = False
        print("  (no time zone data on this PC: the named-zone checks are skipped)")
    if zones:
        cfg = {"time": "17:00", "tz": "America/Chicago"}
        now = at_local(2026, 11, 19, 12, 0, "America/Chicago")
        s = VP.next_slot(now, cfg)
        ok(s["day"] == "2026-11-19" and s["at"] == at_local(2026, 11, 19, 17, 0, "America/Chicago") and s["today"],
           "noon in Chicago -> today 17:00 there")
        s = VP.next_slot(at_local(2026, 11, 19, 16, 40, "America/Chicago"), cfg)
        ok(s["day"] == "2026-11-20", "20 minutes before the slot -> the next day (needs 30 minutes)")
        s = VP.next_slot(at_local(2026, 10, 31, 18, 0, "America/Chicago"), cfg)
        ok(s["day"] == "2026-11-01" and s["at"] == at_local(2026, 11, 1, 17, 0, "America/Chicago")
           and dt.datetime.fromtimestamp(s["at"], dt.timezone.utc).hour == 23,
           "the day summer time ends: still 17:00 local (23:00 UTC, not 22:00)")
        rel = project("taken", "taken.mp4", (60.0, 1920, 1080))
        VP.mark(rel, slot=at_local(2026, 11, 20, 17, 0, "America/Chicago"))
        s = VP.next_slot(at_local(2026, 11, 19, 18, 0, "America/Chicago"), cfg)
        ok(s["day"] == "2026-11-21", "a day another video was marked for is skipped")
        s = VP.next_slot(at_local(2026, 11, 19, 18, 0, "America/Chicago"), cfg, skip=rel)
        ok(s["day"] == "2026-11-20", "... but not for that same video (its own day stays offered)")
        VP.mark(rel, clear=True)
    s = VP.next_slot(time.mktime((2026, 6, 10, 9, 0, 0, 0, 0, -1)), {"time": "17:00", "tz": ""})
    ok(time.localtime(s["at"])[3:5] == (17, 0) and s["day"] == "2026-06-10", "this PC's own zone: 17:00 local the same day")
    os.makedirs(VP.D, exist_ok=True)
    json.dump({"time": "17:00", "tz": "Gone/Zone"}, open(os.path.join(VP.D, "settings.json"), "w"))
    s = VP.next_slot()
    ok(s and s["zone_ok"] is False and s["tz"] == "", "a saved zone this PC cannot read: this PC's own zone, said so (zone_ok false)")
    VP.save_settings("17:00", "")



# ================================================================== ANSWERS
def test_answers():
    section("ANSWERS")
    a = VP.answers()
    ok(a == {"kids": "", "altered": "", "paid": "", "auto": False, "read": False, "browser": "", "profile": "", "cid": ""},
       f"nothing answered yet: YouTube's three questions empty, Autopilot's upload setting + Studio reading off, no channel ({a})")
    try:
        VP.save_answers(auto="on")
        ok(False, "Autopilot's upload switch on with no answers: refused")
    except ValueError as e:
        ok(str(e) == "no_answers" and VP.answers()["auto"] is False,
           "Autopilot's upload switch (its page, 2026-11-20) cannot turn on before YouTube's three questions are answered")
    for bad in ({"kids": "maybe"}, {"altered": "sometimes"}, {"paid": 7}, {"browser": "firefox"}):
        try:
            VP.save_answers(**bad)
            ok(False, f"{bad}: refused")
        except ValueError as e:
            ok(str(e) in ("bad_answer", "bad_browser"), f"{bad}: refused ({e})")
    t_on = time.time()
    a = VP.save_answers(kids="no", altered=False, paid="NO", auto="on", browser="AdsPower", profile="  trawler   one ")
    at = a.pop("auto_at", None)
    n_on = a.pop("auto_n", None)
    ok(a == {"kids": "no", "altered": "no", "paid": "no", "auto": True, "read": False, "browser": "adspower", "profile": "trawler one",
             "cid": ""}
       and VP.answers() == dict(a, auto_at=at, auto_n=n_on),
       f"saved: no / False / NO -> no, auto on, AdsPower -> adspower, the profile's spaces tidied ({a})")
    ok(isinstance(at, float) and t_on - 1 <= at <= time.time() + 1, "the upload setting turned on: WHEN is kept (auto_at - only the "
                                                                    "videos ready after it go up by themselves, 2026-11-22 review)")
    ok(isinstance(n_on, int) and n_on >= 1, f"... and its switch-on count (auto_n: the setting's own count, never the clock - "
                                            f"2026-11-23 review; a new file starts at a random number) ({n_on})")
    ok(VP.save_answers(read="on")["read"] is True and VP.answers()["auto"] is True and VP.save_answers(read=False)["read"] is False,
       "Claude reading the Studio numbers: its own switch (on / off), the rest kept")
    ok(VP.answers().get("auto_at") == at and VP.save_answers(auto=True).get("auto_at") == at and VP.answers().get("auto_n") == n_on,
       "another answer saved, or the setting turned on again while on: auto_at and auto_n stay as they were")
    # (2026-11-22 review) one read-modify-write under the file's lock, its read strict: a read Windows refused for a moment answered
    # {} and the write after it wiped the member's answers - the file behind 4 switches
    before = open(VP._up_file(), encoding="utf-8").read()
    real_read = VP.JIO.read_json

    def refused(p, d=None, strict=False):
        if strict and os.path.abspath(p) == os.path.abspath(VP._up_file()):
            raise PermissionError(13, "refused for a moment (a replace under way)", p)
        return real_read(p, d, strict)
    VP.JIO.read_json = refused
    try:
        VP.save_answers(read=True)
        ok(False, "a refused read must not save")
    except PermissionError:
        ok(open(VP._up_file(), encoding="utf-8").read() == before, "a read Windows refused: save_answers raises, the member's answers "
                                                                   "untouched (before: {} + one key written over them)")
    finally:
        VP.JIO.read_json = real_read
    import threading
    errs = []

    def flip(k, vals):
        try:
            for i in range(24):
                VP.save_answers(**{k: vals[i % 2]})
        except Exception as e:                         # noqa: BLE001
            errs.append(repr(e))
    ts = [threading.Thread(target=flip, args=("kids", ("no", "yes"))), threading.Thread(target=flip, args=("browser", ("chrome", "edge")))]
    for t_ in ts:
        t_.start()
    for t_ in ts:
        t_.join(60)
    a2 = VP.answers()
    ok(not errs and a2["kids"] == "yes" and a2["browser"] == "edge" and a2["paid"] == "no" and a2["auto"] is True,
       f"two threads saving different answers at once: both last values kept, nothing else lost ({a2}, {errs[:1]})")
    VP.save_answers(kids="no", browser="adspower")
    VP.save_answers(auto=False)
    ok("auto_at" not in VP.answers() and "auto_at" not in json.load(open(VP._up_file(), encoding="utf-8")), "turned off: auto_at gone")
    ok(VP.answers().get("auto_n") == n_on and json.load(open(VP._up_file(), encoding="utf-8")).get("auto_n") == n_on,
       "... its switch-on count kept while off (the next on is a new one)")
    VP.save_answers(auto=True)
    ok(VP.answers()["auto_at"] > at and VP.answers().get("auto_n") == n_on + 1, "off -> on again: auto_at is the new moment, auto_n + 1")
    ok(VP.missing_answers() == [] and VP.missing_answers({"kids": "", "altered": "", "paid": "no"}, {"altered": "yes"}) == ["kids"],
       "missing: none now; a video's own altered answer counts for that video")
    VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="")
    ok(VP.missing_answers() == ["kids", "altered", "paid"] and VP.answers()["auto"] is False, "cleared again: all three missing, auto off")

# ================================================================== DRYRUN
def test_dry():
    section("DRYRUN")
    rel = project("boat", "boat.mp4", (20 * 60 + 5.0, 1920, 1080), script=SCRIPT)
    d = VP.dry_run(rel)
    k = d["kit"]
    ok(d["source"] == "script" and k["title"] == "The Boat That Crossed Twice" and len(k["variants"]) == 2,
       f"the kit from the project's script: title + 2 A/B titles ({d['source']}, {k['title']!r}, {k['variants']})")
    ok({"video_ok", "long_verify", "title_ok", "desc_ok", "chap_ok", "tags_ok", "thumb_missing"} <= set(ids(d)),
       f"a 20-minute video: verify warning, chapters ok, tags ok, no thumbnail yet ({ids(d)})")
    ok(k["tags"] == ["trawler", "atlantic crossing", "nordhavn", "boat", "ocean"] and k["tags_text"].startswith("trawler, atlantic"),
       "the tags as Studio takes them (comma separated)")
    w = d["would_post"]
    ok(w["made_for_kids"] is None and w["altered"] is None and w["publish_at"] == d["slot"]["at"] and w["title"] == k["title"]
       and w["thumbnail"] is None, "would_post: YouTube's questions not answered yet (None), the next slot, the title, no thumbnail yet")
    thumb("boat", (1920, 1080))
    d = VP.dry_run(rel)
    ok("thumb_ok" in ids(d) and d["thumb"]["w"] == 1920 and d["would_post"]["thumbnail"].endswith("/out/thumbnail/ai_1.jpg"),
       "a 1920x1080 thumbnail: ok, and it is the one to upload")
    thumb("boat", (600, 338), name="ai_2.jpg")
    os.utime(os.path.join(TH.folder("boat"), "ai_2.jpg"), (time.time() + 5, time.time() + 5))
    ok("thumb_small" in ids(VP.dry_run(rel)), "the newest thumbnail is 600 px wide: under YouTube's 640")
    thumb("boat", (1000, 1000), name="ai_3.jpg")
    os.utime(os.path.join(TH.folder("boat"), "ai_3.jpg"), (time.time() + 10, time.time() + 10))
    ok("thumb_ratio" in ids(VP.dry_run(rel)), "a square thumbnail: not 16:9")
    thumb("boat", (1600, 900), name="ai_4.jpg", noise=True)
    os.utime(os.path.join(TH.folder("boat"), "ai_4.jpg"), (time.time() + 15, time.time() + 15))
    big = os.path.getsize(os.path.join(TH.folder("boat"), "ai_4.jpg"))
    ok(big <= VP.THUMB_PHONE or "thumb_big" in ids(VP.dry_run(rel)), f"a thumbnail over 2 MB ({big // 1024} KB): from a computer only")
    # the description / title limits
    long_title = "# " + "W" * 101 + "\n## DESCRIPTION\n" + ("é" * 2600) + "\n## TAGS\nx\n"
    rel2 = project("limits", "limits.mp4", (300.0, 1920, 1080), script=long_title)
    d = VP.dry_run(rel2)
    ok("title_long" in ids(d) and "desc_long" in ids(d) and "title_ok" not in ids(d) and d["level"] == "bad",
       f"a 101-character title and 2,600 é (5,200 bytes, under 5,000 characters): both refused ({ids(d)})")
    rel3 = project("brackets", "brackets.mp4", (300.0, 1920, 1080), script="# Big <b> deal\n## DESCRIPTION\nUse <html> here.\n")
    d = VP.dry_run(rel3)
    ok("title_brackets" in ids(d) and "desc_brackets" in ids(d), "< > in the title and the description: refused")
    # CHAPTERS.txt added
    rel4 = project("chap", "chap.mp4", (400.0, 1920, 1080), script="# Chaptered\n## DESCRIPTION\nNo times here.\n",
                   chapters_txt="0:00 Start\n1:10 Middle\n2:40 End\n")
    d = VP.dry_run(rel4)
    ok("chap_added" in ids(d) and "0:00 Start" in d["kit"]["description"] and d["kit"]["description"].startswith("No times here."),
       "no times in the description: out/CHAPTERS.txt (the real voice-over) is added under it")
    rel9 = project("est", "est.mp4", (400.0, 1920, 1080), script=SCRIPT,
                   chapters_txt="0:00 The first crossing\n1:42 The storm\n3:25 The second crossing\n")
    d = VP.dry_run(rel9)
    desc = d["kit"]["description"]
    ok("chap_added" in ids(d) and "1:42 The storm" in desc and "1:30 The storm" not in desc and desc.endswith("#trawler #atlantic #nordhavn"),
       "the script's estimated chapter times (its beat minutes) are replaced by the real ones, the hashtags stay")
    with open(os.path.join(PROJ, "est", "DESCRIPTION.txt"), "w", encoding="utf-8") as f:
        f.write("The project's own words.\n\n0:00 The first crossing\n1:42 The storm\n3:25 The second crossing\n")
    d = VP.dry_run(rel9)
    ok(d["kit"]["description"].startswith("The project's own words.") and "chap_added" not in ids(d) and "chap_ok" in ids(d),
       "the project's own DESCRIPTION.txt (already on the real times) comes before the script's description")
    # an Autopilot Short
    rel5 = project("short1", "short_sd.mp4", (45.0, 1080, 1920))
    RUNS.append({"id": "r_short", "stage": "ready", "video": rel5, "kit": {
        "title": "Ice Grabbed The Boat", "variants": ["The Ice Won"], "description": "A boat in the ice.", "hashtags": ["#shorts", "#ice"],
        "tags": ["ice", "boat"], "vertical": True, "cover": "pick a cover frame in the YouTube app"}})
    d = VP.dry_run(rel5)
    ok(d["short"] and d["source"] == "autopilot" and d["run"] == "r_short" and "short_ok" in ids(d), "an Autopilot Short: its run's kit")
    ok(d["kit"]["description"].endswith("#shorts #ice") and not any(i.startswith("thumb_") for i in ids(d)) and d["kit"]["cover"],
       "a Short: hashtags at the end of the description, no thumbnail check, the cover frame note")
    rel6 = project("tall", "tall.mp4", (200.0, 1080, 1920))
    ok("short_long" in ids(VP.dry_run(rel6)), "vertical and 200 s: posted as a normal video (Shorts are up to 3 minutes)")
    rel7 = project("nokit", "nokit.mp4", (90.0, 1920, 1080), job={"title": "My Own Title"})
    d = VP.dry_run(rel7)
    ok(d["source"] == "none" and d["kit"]["title"] == "My Own Title" and "desc_missing" in ids(d) and "tags_none" in ids(d),
       "no script, no kit: the request's title, no description / tags (warnings)")
    d = VP.dry_run("gone/out/gone.mp4")
    ok(ids(d) == ["video_missing"] and d["level"] == "bad", "a missing file: one bad line, nothing else")
    ok(VP.dry_run("../boat/out/boat.mp4")["level"] == "bad" and VP.rel_ok("boat/../boat/out/boat.mp4") is None,
       "a path that climbs out of projects/: refused")
    PROBE["unread.mp4"] = (0.0, 0, 0)
    rel8 = project("unread", "unread.mp4", (0.0, 0, 0))
    ok(ids(VP.dry_run(rel8))[0] == "video_unread", "FFmpeg cannot read it: said so, the length checks skipped")
    ff = shutil.which("ffmpeg")
    try:
        from studio import enc
        ff = enc.ffmpeg_exe("ffmpeg")
    except Exception:  # noqa: BLE001
        pass
    clip = os.path.join(TMP, "tiny.mp4")
    try:
        subprocess.run([ff, "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=blue:s=320x240:d=1", "-pix_fmt", "yuv420p", clip],
                       capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        pass
    if os.path.isfile(clip):
        s, w, h = _real_probe(clip)
        ok(0.9 <= s <= 1.2 and (w, h) == (320, 240), f"the real ffprobe: a 1 s 320x240 clip reads {s:.2f} s {w}x{h}")
    else:
        print("  (no FFmpeg on this PC: the real ffprobe check is skipped)")


# ================================================================== MARK
def test_mark():
    section("MARK")
    rel = "boat/out/boat.mp4"
    e = VP.mark(rel, slot=1900000000)
    pj = json.load(open(os.path.join(PROJ, "boat", "out", "post.json"), encoding="utf-8"))
    ok(e["slot"] == 1900000000 and pj["boat.mp4"]["slot"] == 1900000000 and VP.mark_of(rel)["slot"] == 1900000000,
       "scheduled: remembered in out/post.json")
    try:
        VP.mark(rel, link="https://example.com/x")
        ok(False, "not a YouTube link: refused")
    except ValueError as ex:
        ok(str(ex) == "no_link", "not a YouTube link: refused (no_link)")
    e = VP.mark(rel, link="https://www.youtube.com/watch?v=abcDEF12345")
    ok(e["link"] == "https://youtu.be/abcDEF12345" and e["vid"] == "abcDEF12345" and e["slot"] == 1900000000 and not POSTED,
       "a link: kept as youtu.be/<id> next to the slot; a My videos video has no tracker to tell")
    VP.mark("short1/out/short_sd.mp4", link="https://youtu.be/zyxWVU98765")
    ok(POSTED == [("r_short", "https://youtu.be/zyxWVU98765")], f"an Autopilot video's link goes to its tracker too ({POSTED})")
    VP.mark(rel, clear=True)
    ok(VP.mark_of(rel) == {} and not os.path.exists(os.path.join(PROJ, "boat", "out", "post.json")), "clear: forgotten, the empty file removed")



# ================================================================== QUEUE
def test_queue():
    section("QUEUE")
    rel = "boat/out/boat.mp4"
    VP.mark(rel, clear=True)
    try:
        VP.want(rel)
        ok(False, "Upload it for me before the answers: refused")
    except ValueError as e:
        ok(str(e) == "no_answers", "Upload it for me before YouTube's three questions are answered: refused (no_answers)")
    VP.save_answers(kids="no", altered="no", paid="no")
    for bad_rel, code in (("limits/out/limits.mp4", "not_ready"), ("gone/out/gone.mp4", "gone")):
        try:
            VP.want(bad_rel)
            ok(False, f"want {bad_rel}: refused")
        except ValueError as e:
            ok(str(e) == code, f"want {bad_rel}: refused ({code})")
    e = VP.want(rel)
    w = e.get("want") or {}
    ok(w.get("by") == "page" and w.get("slot") == VP.next_slot(skip=rel)["at"] and not e.get("slot"),
       "on the queue: by the page, the next free slot kept for it (not marked as scheduled)")
    s2 = VP.next_slot()
    ok(s2 and VP._day(s2["at"], None) != VP._day(w["slot"], None), "the next video's slot skips the day kept for the queued one")
    q = VP.queue()
    ok([x["video"] for x in q["waiting"]] == [rel] and q["waiting"][0]["by"] == "page" and q["held"] == [] and q["waiting"][0]["there"],
       f"queue: the video, by the page ({q})")
    e = VP.want(rel, by="chat", altered="yes")
    ok(e["want"]["by"] == "chat" and e["want"]["slot"] == w["slot"] and e["want"]["altered"] == "yes",
       "a yes again (in chat, altered yes for this video): the same day kept")
    try:
        VP.want(rel, by="robot")
        ok(False, "an unknown source of the yes: refused")
    except ValueError as e2:
        ok(str(e2) == "bad_answer", "an unknown source of the yes: refused (bad_answer)")
    VP.cancel(rel)
    m = VP.mark_of(rel)
    ok("want" not in m and m.get("nope") and VP.queue()["waiting"] == [], "cancel: off the queue (nope)")
    VP.want(rel)
    kept = VP.mark_of(rel)["want"]["slot"]
    with contextlib.redirect_stdout(io.StringIO()):
        VP.main(["done", rel, "--link", "https://youtu.be/abcDEF12345"])
    m = VP.mark_of(rel)
    ok(m.get("slot") == kept and m.get("link") == "https://youtu.be/abcDEF12345" and (m.get("up") or {}).get("by") == "page"
       and "want" not in m and "nope" not in m, "done --link after Claude's upload: the kept slot, the link, uploaded by Claude, off the queue")
    try:
        VP.want(rel)
        ok(False, "a posted video: refused")
    except ValueError as e3:
        ok(str(e3) == "posted", "a posted video: Upload it for me refused (posted)")
    VP.mark(rel, clear=True)
    VP.want(rel)
    VP.mark(rel, slot=1900000000)
    m = VP.mark_of(rel)
    ok("want" not in m and not m.get("up") and m["slot"] == 1900000000, "scheduled by hand while queued: off the queue, not uploaded by Claude")
    VP.mark(rel, clear=True)
    # the member's own Autopilot upload setting
    r5 = "short1/out/short_sd.mp4"
    VP.mark(r5, clear=True)
    ok(VP.queue()["waiting"] == [], "the Autopilot setting off: a ready Autopilot video is not queued by itself")
    ap_dir = os.environ["YTA_AUTOPILOT_DIR"]
    os.makedirs(ap_dir, exist_ok=True)
    cid_q, cid_other = "UC" + "q" * 22, "UC" + "z" * 22
    json.dump({"channel": {"cid": cid_q, "name": "Mega Stories", "link": "https://youtube.com/@megastories"}, "mode": "autopilot", "on": True},
              open(os.path.join(ap_dir, "state.json"), "w"))
    RUNS[-1].update(cid=cid_q, ready_at=time.time() - 3600)       # ready an hour BEFORE the member turns the setting on
    VP.save_answers(auto=True)
    q = VP.queue()
    ok(q["waiting"] == [] and [(x["video"], x["run"]) for x in q["ask"]] == [(r5, "r_short")] and not VP.mark_of(r5).get("want"),
       f"turned on: a video that was ready BEFORE never goes on the queue by itself - it waits for the member's yes for it "
       f"(2026-11-22 review: turning it on queued every old ready run) ({q})")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        VP._print_queue(q)
    ok(f"WAITS FOR THE MEMBER'S YES {r5}" in out.getvalue() and f"want {r5}" in out.getvalue(),
       "`queue` says so, with the command for the member's yes")
    RUNS[-1]["ready_at"] = time.time() + 1                        # ... a video that gets ready after it
    q = VP.queue()
    ok([x["video"] for x in q["waiting"]] == [r5] and q["waiting"][0]["by"] == "autopilot" and q["waiting"][0]["run"] == "r_short"
       and q["ask"] == [], f"the setting on: a video of the Autopilot channel that gets ready after it goes on the queue by itself ({q['waiting']})")
    VP.mark(r5, clear=True)
    RUNS[-1]["cid"] = cid_other
    q = VP.queue()
    ok(q["waiting"] == [] and q["ask"] == [] and not VP.mark_of(r5), "a video made for another channel of the member's: never put on "
                                                                     "the queue by the setting (not even asked)")
    RUNS[-1]["cid"] = cid_q
    os.replace(os.path.join(ap_dir, "state.json"), os.path.join(ap_dir, "state.json.off"))
    ok(VP.queue()["waiting"] == [] and not VP.mark_of(r5), "Autopilot not set up (or its settings unreadable this instant): nothing by itself")
    os.replace(os.path.join(ap_dir, "state.json.off"), os.path.join(ap_dir, "state.json"))
    up = json.load(open(VP._up_file(), encoding="utf-8"))
    up.pop("auto_at", None)
    json.dump(up, open(VP._up_file(), "w"))                        # a setting turned on before this update (no auto_at)
    RUNS[-1]["ready_at"] = time.time() - 60
    q = VP.queue()
    a_ = VP.answers()
    ok(q["waiting"] == [] and [x["video"] for x in q["ask"]] == [r5] and a_.get("auto_at") and a_["auto_at"] > RUNS[-1]["ready_at"],
       "a setting on from before this update: counted from the first queue() after it (written once) - the older video waits for a yes")
    RUNS[-1]["ready_at"] = time.time() + 1
    q = VP.queue()
    ok([x["video"] for x in q["waiting"]] == [r5], "... and the next one ready after it goes on the queue by itself")
    VP.cancel(r5)
    ok(VP.queue()["waiting"] == [], "taken off: the setting does not put it back (nope)")
    VP.mark(r5, clear=True)
    VP.save_answers(paid="")
    q = VP.queue()
    ok(q["waiting"] == [] and q["held"] == [{"video": r5, "code": "no_answers"}], f"a question not answered: held, with the reason ({q})")
    VP.save_answers(paid="no")
    RUNS[-1]["posted"] = {"vid": "zyxWVU98765"}
    ok(VP.queue()["waiting"] == [], "a run its tracker already knows as posted: not queued")
    RUNS[-1].pop("posted")
    VP.save_answers(auto=False)
    VP.mark(r5, clear=True)
    # a yes, then the member posted it by hand (the ready card's link): held "posted" with the sync line - never waiting
    from studio import aiassist as AA
    VP.want(r5, by="chat")
    RUNS[-1]["posted"] = {"vid": "zyxWVU98765"}
    q = VP.queue()
    bq, bp = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(bq):
        VP.main(["queue"])
    with contextlib.redirect_stdout(bp):
        VP.main(["plan", r5])
    line = f"python -m studio.videopost done {r5} --link https://youtu.be/zyxWVU98765"
    ok(q["waiting"] == [] and q["held"] == [{"video": r5, "code": "posted", "vid": "zyxWVU98765"}] and f"HELD {r5}" in bq.getvalue()
       and line in bq.getvalue(), f"a yes whose Autopilot run is posted: HELD posted, its reason = done <video> --link ({q})")
    ok(VP.plan(r5)["ap_vid"] == "zyxWVU98765" and line in bp.getvalue(), "plan refuses it with the same line (posted)")
    ok(all(x["video"] != r5 for x in AA._waiting()), "the Posting page's waiting list leaves it out too (it is under posted)")
    with contextlib.redirect_stdout(io.StringIO()):
        VP.main(["done", r5, "--link", "https://youtu.be/zyxWVU98765"])
    m, q = VP.mark_of(r5), VP.queue()
    ok("want" not in m and m.get("vid") == "zyxWVU98765" and all(x["video"] != r5 for x in q["waiting"] + q["held"]),
       f"done --link: post.json has the link, the yes is dropped, nothing held ({q})")
    RUNS[-1].pop("posted")
    RUNS[-1]["ready_at"] = time.time() - 3600                     # (back behind the clock: no later switch-on counts from its ready
    VP.mark(r5, clear=True)                                       #  time - the 2026-11-23 review's timing-dependent CHANNEL checks)


# ================================================================== PLAN
def test_plan():
    section("PLAN")
    rel = "boat/out/boat.mp4"
    VP.mark(rel, clear=True)
    VP.save_answers(kids="no", altered="no", paid="no", browser="adspower", profile="trawler")
    p = VP.plan(rel)
    ok(not p["ok"] and p["why"] == ["no_yes"], f"no yes yet: do not upload ({p['why']})")
    ok(open(p["files"]["description"], encoding="utf-8").read() == p["description"] and "0:00 The first crossing" in p["description"],
       "description.txt = the text to paste, with its chapters")
    ok(open(p["files"]["tags"], encoding="utf-8").read() == "trawler, atlantic crossing, nordhavn, boat, ocean"
       and open(p["files"]["title"], encoding="utf-8").read() == "The Boat That Crossed Twice", "tags.txt + title.txt as Studio takes them")
    th = p["thumbnail"]
    ok(th and re.fullmatch(r"[0-9a-f]{6}\.jpg", os.path.basename(th)) is not None
       and os.path.getsize(th) == os.path.getsize(os.path.join(TH.folder("boat"), "ai_4.jpg")),
       f"the newest thumbnail copied under a short clean name ({os.path.basename(th or '')})")
    p2 = VP.plan(rel)
    ok(p2["thumbnail"] == th and len([f for f in os.listdir(os.path.dirname(th)) if f.endswith(".jpg")]) == 1, "planned again: the same copy, never two")
    VP.want(rel)
    p = VP.plan(rel)
    ok(p["ok"] and p["by"] == "page" and (p["kids"], p["altered"], p["paid"]) == ("no", "no", "no") and p["slot"] == VP.mark_of(rel)["want"]["slot"]
       and p["browser"] == "adspower" and p["profile"] == "trawler", "the yes on the queue: GO, with the member's answers, the kept slot, the browser")
    s = p["studio"]
    ok(re.fullmatch(r"[A-Z][a-z]{2} \d{1,2}, \d{4}", s["date"]) is not None and s["time"] == "5:00 PM" and s["time24"] == "17:00",
       f"Studio's words for the slot: {s['date']}, {s['time']}")
    p = VP.plan(rel, offset="-6")
    o, want_dt = p["studio_offset"], dt.datetime.fromtimestamp(p["slot"], dt.timezone(dt.timedelta(hours=-6)))
    ok(o["gmt"] == "GMT-6" and o["time24"] == f"{want_dt.hour:02d}:{want_dt.minute:02d}" and o["iso"] == want_dt.date().isoformat(),
       f"--offset -6: the slot in Studio's GMT-6 too ({o['date']}, {o['time']})")
    for s_, mins in (("+5:30", 330), ("GMT+1", 60), ("UTC", 0), ("-03:30", -210), ("GMT\u22126", -360)):
        ok(VP.offset_zone(s_).utcoffset(None) == dt.timedelta(minutes=mins), f"offset {s_!r} = {mins} minutes")
    for bad in ("Chicago", "+15", "-6:75"):
        try:
            VP.offset_zone(bad)
            ok(False, f"offset {bad!r}: refused")
        except ValueError as e:
            ok(str(e) == "bad_zone", f"offset {bad!r}: refused (bad_zone)")
    VP._edit(rel, lambda e: (e["want"].update(slot=time.time() - 3600), e)[1])
    p = VP.plan(rel)
    ok(p["ok"] and p["slot"] >= time.time() + VP.LEAD - 5 and VP.mark_of(rel)["want"]["slot"] == p["slot"],
       "the day kept for it has passed: the next free slot, kept again")
    VP.save_answers(kids="")
    ok("no_answers" in VP.plan(rel)["why"], "a question cleared after the yes: do not upload")
    VP.save_answers(kids="no")
    VP.mark(rel, clear=True)
    VP.save_answers(auto=True)
    VP.want(rel, by="autopilot")
    VP.save_answers(auto=False)
    ok(VP.plan(rel)["why"] == ["auto_off"], "queued by the Autopilot setting, the setting since turned off: do not upload")
    VP.mark(rel, clear=True)
    VP.mark(rel, slot=1900000000)
    ok("posted" in VP.plan(rel)["why"], "already scheduled: do not upload")
    VP.mark(rel, clear=True)
    ok("not_ready" in VP.plan("limits/out/limits.mp4")["why"], "a FIX line: do not upload")
    ok(VP.plan("gone/out/gone.mp4")["why"] == ["gone"], "a missing file: do not upload")
    VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="")

# ================================================================== API
def test_api():
    section("API")
    from flask import Flask
    from app import videopost_api as API
    app = Flask("vpost_selftest")
    app.register_blueprint(API.bp)
    c = app.test_client()
    r = c.get("/api/videopost?video=boat/out/boat.mp4")
    j = r.get_json()
    ok(r.status_code == 200 and j["kit"]["title"] == "The Boat That Crossed Twice" and j["checks"], "GET: the dry run of a finished video")
    for bad in ("../boat/out/boat.mp4", "boat/boat.mp4", "boat/out/none.mp4", "C:/Windows/notepad.mp4"):
        r = c.get("/api/videopost?video=" + bad)
        ok(r.status_code == 400 and r.get_json()["code"] == "gone", f"GET {bad}: refused (gone)")
    r = c.post("/api/videopost/settings", json={"time": "18:30", "tz": "", "video": "boat/out/boat.mp4"})
    ok(r.status_code == 200 and r.get_json()["settings"]["time"] == "18:30" and VP.settings()["time"] == "18:30",
       "POST settings: saved for every video, the video's dry run back")
    r = c.post("/api/videopost/settings", json={"time": "99:00"})
    ok(r.status_code == 400 and r.get_json()["code"] == "bad_time", "POST settings 99:00: bad_time")
    r = c.post("/api/videopost/settings", json={"tz": "Mars/Base"})
    ok(r.status_code == 400 and r.get_json()["code"] == "bad_zone", "POST settings Mars/Base: bad_zone")
    r = c.post("/api/videopost/mark", json={"video": "boat/out/boat.mp4", "slot": True})
    j = r.get_json()
    ok(r.status_code == 200 and j["mark"].get("slot") and j["mark"]["slot"] == VP.next_slot(skip="boat/out/boat.mp4")["at"],
       "POST mark slot:true -> the next free slot")
    r = c.post("/api/videopost/mark", json={"video": "boat/out/boat.mp4"})
    ok(r.status_code == 400 and r.get_json()["code"] == "no_link", "POST mark with nothing to mark: refused")
    r = c.post("/api/videopost/mark", json={"video": "boat/out/boat.mp4", "link": "not a link"})
    ok(r.status_code == 400 and r.get_json()["code"] == "no_link", "POST mark with a bad link: no_link")
    r = c.post("/api/videopost/mark", json={"video": "boat/out/boat.mp4", "link": "https://youtu.be/abcDEF12345"})
    ok(r.status_code == 200 and r.get_json()["mark"]["vid"] == "abcDEF12345", "POST mark link: kept")
    r = c.post("/api/videopost/mark", json={"video": "boat/out/boat.mp4", "clear": True})
    ok(r.status_code == 200 and r.get_json()["mark"] == {}, "POST mark clear: forgotten")
    r = c.post("/api/videopost/mark", json={"video": "../x/out/x.mp4", "slot": True})
    ok(r.status_code == 400 and r.get_json()["code"] == "gone", "POST mark outside projects/: refused")
    VP.save_answers(kids="no", altered="no", paid="no")
    r = c.post("/api/videopost/answers", json={"kids": "no", "altered": "no", "paid": "no", "browser": "chrome", "auto": False,
                                               "video": "boat/out/boat.mp4"})
    j = r.get_json()
    ok(r.status_code == 200 and j["answers"]["browser"] == "chrome" and j["kit"]["title"], "POST answers: saved, the video's dry run back")
    r = c.post("/api/videopost/answers", json={"kids": "perhaps"})
    ok(r.status_code == 400 and r.get_json()["code"] == "bad_answer", "POST answers kids=perhaps: bad_answer")
    r = c.post("/api/videopost/answers", json={"browser": "netscape"})
    ok(r.status_code == 400 and r.get_json()["code"] == "bad_browser", "POST answers browser=netscape: bad_browser")
    r = c.post("/api/videopost/want", json={"video": "boat/out/boat.mp4"})
    j = r.get_json()
    ok(r.status_code == 200 and j["mark"]["want"]["by"] == "page", "POST want: on the queue (the member's yes on the page)")
    r = c.post("/api/videopost/want", json={"video": "boat/out/boat.mp4", "cancel": True})
    ok(r.status_code == 200 and "want" not in r.get_json()["mark"], "POST want cancel: off the queue")
    r = c.post("/api/videopost/want", json={"video": "limits/out/limits.mp4"})
    ok(r.status_code == 400 and r.get_json()["code"] == "not_ready", "POST want on a video with a FIX line: not_ready")
    r = c.post("/api/videopost/want", json={"video": "../x/out/x.mp4"})
    ok(r.status_code == 400 and r.get_json()["code"] == "gone", "POST want outside projects/: refused")
    VP.mark("boat/out/boat.mp4", clear=True)
    VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="")
    VP.save_settings("17:00", "")


# ================================================================== PAGES
def test_pages():
    section("PAGES")
    S = os.path.join(ROOT, "app", "static")
    srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    ok("from app.videopost_api import bp as _vpost_bp" in srv and "app.register_blueprint(_vpost_bp)" in srv, "server.py registers the blueprint")
    sets = {}
    for node in ast.walk(ast.parse(srv)):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in ("WORK", "OPEN"):
            sets[node.targets[0].id] = {e.value for e in node.value.elts if isinstance(e, ast.Constant)}
    api = open(os.path.join(ROOT, "app", "videopost_api.py"), encoding="utf-8").read()
    posts = [f"videopost.{n}" for n in re.findall(r"@bp\.post\([^)]*\)\s*\ndef (\w+)", api)]
    ok(posts and all((p in sets.get("OPEN", set())) != (p in sets.get("WORK", set())) and p in sets.get("OPEN", set()) for p in posts),
       f"every POST route ({posts}) is in OPEN, not WORK: the 48-hour update rule never blocks marking a video")
    for page, slot in (("index.html", "PostBox.slot(j.video)"), ("autopilot.html", "PostBox.slot(r.video,1)")):
        src = open(os.path.join(S, page), encoding="utf-8").read()
        i, j = src.find('src="/static/thumbs.js"'), src.find('src="/static/videopost.js"')
        ok(0 <= i < j, f"{page}: loads videopost.js after thumbs.js")
        ok(slot in src and "PostBox.hold(" in src and "back2()" in src, f"{page}: places the box ({slot}) and keeps it over repaints")
    js = open(os.path.join(S, "videopost.js"), encoding="utf-8").read()
    code = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
    ok(not re.search(r"\b(confirm|alert|prompt)\s*\(", code), "videopost.js: no confirm / alert / prompt")
    # (2026-11-22 review A6, the release check 2026-11-23) the box's posting tick (pbx-auto) is the SAME global switch: it showed on
    # the 2nd tracked channel's ready cards, a tracker-only page and My videos - now only where the page's own switch shows with
    # the boxes (the Autopilot page's #postsw, data-pbx-auto), and a box without the tick never sends auto
    aph = open(os.path.join(S, "autopilot.html"), encoding="utf-8").read()
    ok("(autoHere()?`<label class=\"pbx-row\"><input type=\"checkbox\" class=\"pbx-auto\"" in js and js.count('class="pbx-auto"') == 1
       and 'el.hasAttribute("data-pbx-auto")' in js and "if(au)a.auto=au.checked;" in js and "auto:!!(au&&au.checked)" not in js,
       "videopost.js: the tick is drawn only where autoHere() says (a shown switch with data-pbx-auto); no tick = no auto sent")
    ok('<div id="postsw" data-pbx-auto ' in aph and all("data-pbx-auto" not in open(os.path.join(S, p_), encoding="utf-8").read()
                                                        for p_ in ("index.html", "aipost.html", "aichannel.html", "linkchannel.js")),
       "only the Autopilot page's #postsw carries data-pbx-auto (never My videos, HOME's Link card or the AI tab)")
    node = shutil.which("node")
    if not node:
        print("  (node is not installed here: the box's tick is checked in its source only)")
    else:
        harness = os.path.join(TMP, "pbx_auto.js")
        with open(harness, "w", encoding="utf-8") as f:
            f.write(r"""
const fs = require("fs");
global.window = global; global.t = k => k; global.I18N = {dateTime: () => "", num: x => String(x)};
const els = [], SENT = [];
function inner() {                                   // the box's .pbx-in: what the form reads back
  return {h: "", _h: "", set innerHTML(x) { this.h = x; }, get innerHTML() { return this.h; },
    querySelector(s) { if (s === ".pbx-auto") { const m = /class="pbx-auto"( checked)?/.exec(this.h); return m ? {checked: !!m[1]} : null; }
      if (s.startsWith("input[name=")) return {value: "no"};
      if (s === ".pbx-br") return {value: "chrome"}; if (s === ".pbx-prof") return {value: ""}; return null; }};
}
function holder(v) {                                 // a card's [data-pbv] slot
  const e = {v, h: "", det: null, attrs: {"data-pbv": v}, getAttribute(n) { return n in this.attrs ? this.attrs[n] : null; },
    setAttribute(n, x) { this.attrs[n] = String(x); }, removeAttribute(n) { delete this.attrs[n]; },   // (reveal(): data-focus="post")
    hasAttribute(n) { return n in this.attrs; }, set innerHTML(x) { this.h = x;
      if (x.includes('<details class="pbx">')) this.det = {open: false, box: inner(), addEventListener() {}, scrollIntoView() {},
                                                        querySelector(s) { return s === ".pbx-in" ? this.box : null; }}; },
    get innerHTML() { return this.h; }, get firstChild() { return this.h ? {} : null; },
    querySelector(s) { return s === "details.pbx" ? this.det : null; }, contains() { return false; }, scrollIntoView() {}};
  els.push(e); return e;
}
const sw = (pbxAuto) => ({hidden: false, isConnected: true, dataset: {}, innerHTML: "", firstChild: null,
                          attrs: pbxAuto ? {"data-pbx-auto": ""} : {}, hasAttribute(n) { return n in this.attrs; }});
global.document = {head: {appendChild() {}}, getElementById: () => null, createElement: () => ({}), activeElement: null,
                   querySelectorAll: s => (s === "[data-pbv]" ? els.slice() : [])};
const DATA = v => ({name: "x.mp4", video: v, kit: {title: "T"}, checks: [], level: "ok", settings: {time: "17:00", tz: ""}, slot: null,
                    answers: {kids: "", altered: "", paid: "", auto: true, browser: "", profile: ""}, mark: {}});
global.fetch = async (url, o) => { if (o && o.method === "POST") SENT.push(JSON.parse(o.body));
  const v = decodeURIComponent(url.split("video=")[1] || "a/out/a.mp4"); return {ok: true, json: async () => DATA(v)}; };
eval(fs.readFileSync(process.argv[2], "utf8"));
const settle = async () => { for (let i = 0; i < 4; i++) await new Promise(r => setTimeout(r, 0)); };
const tick = e => /class="pbx-auto"/.test(e.det ? e.det.box.innerHTML : "");
const btn = e => ({closest: s => (s === ".pbx-in" ? e.det.box : s === "[data-pbv]" ? e : null)});
(async () => {
  const R = {};
  const mv = holder("mv/out/mv.mp4");                // My videos: no switch on the page
  PostBox.reveal(mv.v); await settle(); R.myvideos = tick(mv);
  await PostBox.answers(btn(mv)); R.sent_none = SENT.length ? ("auto" in SENT[SENT.length - 1]) : "none";
  const ps = sw(true); PostBox.apSwitch(ps, {auto: true, kids: "no", altered: "no", paid: "no"}, null);   // the Autopilot page's #postsw
  const ap = holder("ap/out/ap.mp4"); PostBox.reveal(ap.v); await settle(); R.shown = tick(ap);
  await PostBox.answers(btn(ap)); R.sent_tick = SENT[SENT.length - 1].auto;
  ps.hidden = true; PostBox.mountAll(); await settle(); R.hidden = tick(ap);    // the 2nd channel's / a tracker-only dashboard
  PostBox.apSwitch(sw(false), {auto: true}, null); PostBox.mountAll(); await settle(); R.other_page = tick(ap);   // AI tab / HOME card
  console.log(JSON.stringify(R));
})().catch(e => console.log(JSON.stringify({error: String(e && e.stack || e)})));
""")
        r = subprocess.run([node, harness, os.path.join(S, "videopost.js")], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        try:
            R = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            R = {"error": (r.stdout + r.stderr).strip()[-400:]}
        ok(R.get("myvideos") is False and R.get("sent_none") is False and R.get("shown") is True and R.get("sent_tick") is True
           and R.get("hidden") is False and R.get("other_page") is False,
           f"videopost.js in node: the tick only while the Autopilot page's switch shows (My videos / hidden / another page's "
           f"switch: none), and a box without it saves its answers with no auto ({R})")
    en = json.load(open(os.path.join(S, "i18n", "en.json"), encoding="utf-8"))
    used = set(re.findall(r"\bt\(\"((?:post|common)\.[\w.]+)\"", js))
    ok(used and all(k in en for k in used), f"every key the box uses is in en.json ({len(used)}): {sorted(k for k in used if k not in en)}")
    vsrc = open(os.path.join(ROOT, "studio", "videopost.py"), encoding="utf-8").read()
    chk = set(re.findall(r'_c\("(\w+)"', vsrc))
    ok(chk and all(f"post.chk.{c}" in en for c in chk), f"every check the module can give has its words ({len(chk)}): "
       f"{sorted(c for c in chk if f'post.chk.{c}' not in en)}")
    from app import videopost_api as API
    ok(all(f"post.err.{c}" in en for c in API.ERR), "every error code of the API has its words")
    keys = [k for k in en if k.startswith("post.")]
    for code_ in ("de", "es", "pt-BR", "fr", "nl", "ar"):
        tr = json.load(open(os.path.join(S, "i18n", f"{code_}.json"), encoding="utf-8"))
        miss = [k for k in keys if not tr.get(k)]
        ok(not miss, f"{code_}.json has all {len(keys)} post.* texts" + (f" - missing {miss[:4]}" if miss else ""))
    es = json.load(open(os.path.join(S, "i18n", "es.json"), encoding="utf-8"))
    ok(not any("vídeo" in v for k, v in es.items() if k.startswith("post.")), "es: \"video\" without an accent (the repo's Spanish)")
    fr = json.load(open(os.path.join(S, "i18n", "fr.json"), encoding="utf-8"))
    ok(not any(re.search(r"\w:(?!\d)", v.replace("youtu.be/", "").replace("https:", "")) for k, v in fr.items() if k.startswith("post.")),
       "fr: a space before every colon (\" :\"), times like 0:00 apart")



# ================================================================== SKILL
def test_skill():
    section("SKILL")
    sk = open(os.path.join(ROOT, ".claude", "skills", "youtube-post", "SKILL.md"), encoding="utf-8").read()
    ok(sk.startswith("---\nname: youtube-post\n"), "the youtube-post skill: its frontmatter")
    for must, what in (("studio.videopost plan", "the plan first"), ("Upload it for me", "the box's yes"),
                       ("Never type a password", "the sign-in is the member's"), ("only with their own words", "the answers are the member's"),
                       ("file_upload takes files under 10 MB", "the extension's 10 MB limit (the member drops the video in)"),
                       ("Never press Escape", "Escape closes the upload dialog"), ("refreshing or closing it cancels the upload", "keep the tab open"),
                       ("--offset", "Studio's time zone"), ("never a second copy", "no duplicate upload"),
                       ("1 video, 1 subscribe", "the end screen once the video is processed (the real upload, 2026-11-20)"),
                       ("Set as Premiere", "a scheduled upload, not a Premiere"),
                       ("never click, move or close that app", "Computer use leaves another app's window alone")):
        ok(must in sk, f"the skill says it: {what}")
    ok("tick" not in VP._PAID["yes"] + VP._PAID["no"], "paid promotion in Studio's words: a Yes / No choice, not a box")
    ok("got ready AFTER the member turned the setting on" in sk and "WAITS FOR THE MEMBER'S YES" in sk and "another channel's videos never go on it"
       in sk and "at most two in one session" in sk, "step 8 (Autopilot): only the videos ready after the setting went on, an older one "
                                                     "waits for a yes, never another channel's, at most two a session (2026-11-22 review)")
    look = next((x for x in sk.splitlines() if "**Look at the video before it goes up**" in x), "")
    ok("`fps=1`, one sheet per 48 s" in look and "`-ss 48`" in look and "`-ss 96`" in look and "until it ends" in look,
       "a Short's final look: a picture every second, one sheet per 48 s until it ends - never only its first 48 s (2026-11-22 review "
       "A9, in the guide's own words, e01fc44)")
    cm = open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read()
    ag = open(os.path.join(ROOT, "AGENTS.md"), encoding="utf-8").read()
    ok("| youtube-post |" in cm and "| youtube-post |" in ag, "CLAUDE.md + AGENTS.md: its row in the skills table")
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    ok(all(f"post.up.br_{b}" in en and f"post.up.in_{b}" in en for b in VP.BROWSERS), "every browser choice has its words (br_ / in_)")

# ================================================================== CONSOLE
def test_console():
    section("CONSOLE")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = VP.main(["check", "boat/out/boat.mp4"])
    out = buf.getvalue()
    ok(rc == 0 and "WHAT GOES INTO YOUTUBE STUDIO" in out and "The Boat That Crossed Twice" in out and "0:00 The first crossing" in out,
       "check: the dry run in words, the description with its chapters (exit 0)")
    with contextlib.redirect_stdout(io.StringIO()):
        rc = VP.main(["check", "limits"])
    ok(rc == 1, "check <slug> of a video with a refused field: exit 1")
    with contextlib.redirect_stdout(io.StringIO()):
        VP.main(["slot", "--time", "16:45", "--tz", "local"])
    ok(VP.settings() == {"time": "16:45", "tz": ""}, "slot --time 16:45 --tz local: saved")
    with contextlib.redirect_stdout(io.StringIO()):
        VP.main(["done", "boat/out/boat.mp4"])
    ok(VP.mark_of("boat/out/boat.mp4").get("slot"), "done: scheduled at the next free slot")
    with contextlib.redirect_stdout(io.StringIO()):
        VP.main(["done", "boat/out/boat.mp4", "--clear"])
    ok(VP.mark_of("boat/out/boat.mp4") == {}, "done --clear: forgotten")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            VP.main(["done", "nothing-here"])
        ok(False, "done <unknown>: refused")
    except SystemExit as e:
        ok("no finished video" in str(e), "done <unknown>: refused with the reason")
    VP.save_answers(kids="no", altered="no", paid="no")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = VP.main(["plan", "boat/out/boat.mp4"])
    ok(rc == 1 and "DO NOT UPLOAD" in buf.getvalue() and "has not said yes" in buf.getvalue(), "plan without a yes: exit 1, says why")
    with contextlib.redirect_stdout(io.StringIO()):
        VP.main(["want", "boat/out/boat.mp4"])
    ok(VP.mark_of("boat/out/boat.mp4")["want"]["by"] == "chat", "want (the member's yes in chat): on the queue, by chat")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = VP.main(["plan", "boat/out/boat.mp4", "--offset", "-6"])
    out = buf.getvalue()
    ok(rc == 0 and "GO - the member's yes: their yes in chat" in out and "IN STUDIO'S GMT-6" in out and "description.txt" in out,
       "plan with the yes: exit 0, GO, the files, Studio's GMT-6")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        VP.main(["queue"])
    ok("UPLOAD QUEUE - 1 waiting" in buf.getvalue(), "queue: 1 waiting")
    with contextlib.redirect_stdout(io.StringIO()):
        VP.main(["cancel", "boat/out/boat.mp4"])
    ok("want" not in VP.mark_of("boat/out/boat.mp4"), "cancel: off the queue")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        VP.main(["answers", "--browser", "edge"])
    ok(VP.answers()["browser"] == "edge" and "Edge with the Claude extension" in buf.getvalue(), "answers --browser edge: saved and shown")
    VP.mark("boat/out/boat.mp4", clear=True)
    VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="")
    VP.save_settings("17:00", "")


# ================================================================== NOPOST
# ================================================================== GUIDE
def test_guide():
    section("GUIDE")
    rel = project("guide1", "guide1.mp4", (600.0, 1920, 1080), script=SCRIPT,
                  job={"id": "jg1", "slug": "guide1", "video": "guide1/out/guide1.mp4"})
    thumb("guide1", (1920, 1080))
    VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="")
    pj = os.path.join(PROJ, "guide1", "out", "post.json")
    states = lambda g: [s["state"] for s in g["steps"]]                           # noqa: E731
    yes_of = lambda g: g["steps"][4]                                              # noqa: E731
    g = VP.guide(rel)
    ok([s["id"] for s in g["steps"]] == ["check", "answers", "browser", "look", "yes", "upload"] and not g["done"],
       "the 6 posting steps in order: check, answers, where it is signed in, the final look, the yes, the upload")
    ok(states(g) == ["done", "now", "wait", "wait", "wait", "wait"] and g["next"] == "answers"
       and g["steps"][1]["why"] == "kids, altered, paid" and g["steps"][1]["yours"],
       f"no answers yet: the check done, the answers the step now (the member's), the rest locked ({states(g)})")
    ok(g["steps"][1]["page"] == "http://localhost:8765/#post:guide1/out/guide1.mp4" and g["steps"][2]["page"] == "",
       "each step names the studio page to show next to the chat (My videos at that video's Post on YouTube box; none for the browser)")
    ok(not os.path.exists(pj), "the guide changes nothing (no post.json written)")
    VP.save_answers(kids="no", altered="no", paid="no")
    g = VP.guide(rel)
    ok(states(g)[:3] == ["done", "done", "now"] and g["steps"][2]["why"] == "not said yet", "the 3 answers in: where the channel is signed in")
    VP.save_answers(browser="adspower")
    ok(VP.guide(rel)["steps"][2]["why"] == "the AdsPower profile", "AdsPower without its profile: still that step")
    VP.save_answers(profile="trawler")
    g = VP.guide(rel)
    ok(g["next"] == "look" and not g["steps"][3]["yours"], "then the final look (Claude's)")
    VP.looked(rel)
    g = VP.guide(rel)
    ok(g["next"] == "yes" and yes_of(g)["yours"] and yes_of(g)["why"] == "not said yet" and states(g)[5] == "wait",
       "looked at: the member's yes (not said yet), the upload still locked")
    with open(os.path.join(PROJ, "guide1", "out", "guide1.mp4"), "ab") as f:
        f.write(b"\0" * 10)
    ok(VP.guide(rel)["next"] == "look", "the video was made again (another file): a new look")
    VP.looked(rel)
    VP.want(rel)                                                                  # (by "page": the box's Upload it for me)
    g = VP.guide(rel)
    ok(g["next"] == "yes" and yes_of(g)["state"] == "now" and "on the page" in yes_of(g)["why"] and "ask in the chat" in yes_of(g)["why"],
       f"a press of Upload it for me on the page is not the yes: the step stays, its why names the page ({yes_of(g)['why']!r})")
    VP.want(rel, by="chat")
    g = VP.guide(rel)
    ok(g["next"] == "upload" and states(g) == ["done"] * 5 + ["now"], "the yes said in the chat: the upload is the step now")
    p = VP.plan(rel)
    ok("no_yes" not in p["why"] and "auto_off" not in p["why"], "a done yes in the guide = a yes plan() accepts")
    VP.mark(rel, link="https://youtu.be/abcDEF12345", uploaded=True)
    g = VP.guide(rel)
    ok(g["done"] and g["next"] is None and states(g) == ["done"] * 6, "uploaded: every step done")
    rel2 = project("guide2", "guide2.mp4", (600.0, 1920, 1080), script=SCRIPT)
    VP.save_answers(kids="", altered="", paid="", browser="", profile="")
    VP.mark(rel2, slot=1900000000)
    ok(VP.guide(rel2)["done"], "scheduled by hand: done, nothing asked")
    VP.save_answers(kids="no", altered="no", paid="no", auto="on", browser="chrome")
    rel3 = project("guide3", "guide3.mp4", (600.0, 1920, 1080), script=SCRIPT,
                   job={"id": "jg3", "slug": "guide3", "video": "guide3/out/guide3.mp4"})
    VP.looked(rel3)
    g = VP.guide(rel3)
    ok(g["next"] == "yes" and yes_of(g)["why"] == "not said yet",
       "the member's own Autopilot upload setting on, nobody said yes: the yes is still the step now (the setting is never the yes)")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        VP.main(["guide", rel3])
    out = buf.getvalue()
    ok("  5. [now ] Your yes - said in the chat (typed or a reply button) - not said yet\n" in out.replace("\r\n", "\n")
       and "or the box's Upload it for me" not in out, "console: the yes step says why in plain words (no 'missing:', no page press)")
    VP.cancel(rel3)
    g = VP.guide(rel3)
    ok(yes_of(g)["state"] == "now" and yes_of(g)["why"] == "taken off (Don't upload it)",
       "Don't upload it (nope) with the setting on: the yes is the step now, taken off")
    VP.want(rel3, by="autopilot")
    g = VP.guide(rel3)
    ok(yes_of(g)["state"] == "now" and yes_of(g)["why"] == "Autopilot's setting queued it - ask in the chat",
       "queued by the Autopilot setting: not the yes - ask in the chat")
    VP.save_answers(auto="off")
    g = VP.guide(rel3)
    p = VP.plan(rel3)
    ok(yes_of(g)["state"] == "now" and yes_of(g)["why"].endswith("; the setting is off now") and "auto_off" in p["why"],
       "queued by the setting, then the setting turned off: still the step now, the why says it is off (plan: auto_off)")
    VP.want(rel3, by="chat")
    g = VP.guide("gone/out/gone.mp4")
    ok(g["next"] == "check" and "video_missing" in g["steps"][0]["why"], "no finished video: the check is the step now (video_missing)")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = VP.main(["guide", rel3])
    out = buf.getvalue()
    ok(rc == 0 and "POSTING STEPS" in out and "[now ] Upload + schedule" in out and "page: http://localhost:8765/#post:guide3/out/guide3.mp4" in out
       and "next: upload" in out, "console: guide <video> lists the steps, the page of the step now and what is next (after the chat yes)")
    buf = io.StringIO()
    with open(os.path.join(PROJ, "guide3", "out", "guide3.mp4"), "ab") as f:
        f.write(b"\0")
    with contextlib.redirect_stdout(buf):
        rc = VP.main(["guide", rel3, "--looked", "--json"])
    j = json.loads(buf.getvalue())
    ok(rc == 0 and j["next"] == "upload" and j["video"] == rel3, "console: --looked remembers the look of this file, --json for Claude")
    rel4 = project("guide4", "guide4.mp4", (40.0, 1080, 1920), script=SCRIPT)          # an Autopilot Short: a plain project, no job.json
    ok(VP.guide(rel4)["steps"][0]["page"] == "", "a plain project (no box in My videos): no page to show")
    RUNS.append({"id": "r_guide4", "stage": "ready", "video": rel4})
    ok(VP.guide(rel4)["steps"][0]["page"] == "http://localhost:8765/autopilot",
       "an Autopilot video with no box in My videos: the Autopilot page (its ready card's box)")
    RUNS[-1]["stage"] = "render"
    ok(VP.guide(rel4)["steps"][0]["page"] == "", "an Autopilot video not ready yet: no page (the Autopilot page draws ready cards only)")
    RUNS[-1]["stage"] = "ready"
    real_state, newer = AP.state, []
    try:
        RUNS[-1]["cid"], RUNS[-1]["created"] = "UCmine", 1000
        AP.state = lambda *a, **k: {"channel": {"cid": "UCother"}}
        ok(VP.guide(rel4)["steps"][0]["page"] == "", "a ready video of another channel (not the Autopilot channel's): no page")
        AP.state = lambda *a, **k: {"channel": {"cid": "UCmine"}}
        ok(VP.guide(rel4)["steps"][0]["page"] == VP.GUIDE_AP_PAGE, "the Autopilot channel's ready video: the Autopilot page")
        newer = [{"id": f"r_new{i}", "stage": "ready", "video": f"x{i}/out/x.mp4", "cid": "UCmine", "created": 2000 + i}
                 for i in range(VP.AP_CARDS)]
        RUNS[:0] = newer
        ok(VP.guide(rel4)["steps"][0]["page"] == "",
           f"older than the channel's {VP.AP_CARDS} newest videos (the only cards the page draws): no page")
    finally:
        AP.state = real_state
        del RUNS[:len(newer)]
        RUNS[-1].pop("cid", None)
        RUNS[-1].pop("created", None)
    RUNS[-1]["posted"] = {"vid": "zyxWVU98765"}
    g = VP.guide(rel4)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        VP.main(["guide", rel4])
    p = VP.plan(rel4)
    RUNS.pop()
    ok(g["done"] and states(g) == ["done"] * 6 and "next: nothing" in buf.getvalue() and "posted" in p["why"],
       "an Autopilot video posted by hand (its ready card's link / the tracker): every step done, next: nothing, plan refuses (posted)")
    S = os.path.join(ROOT, "app", "static")
    idx = open(os.path.join(S, "index.html"), encoding="utf-8").read()
    vpj = open(os.path.join(S, "videopost.js"), encoding="utf-8").read()
    ok(idx.count('h.startsWith("post:")') == 2 and "async function vidPost(v)" in idx and "PostBox.reveal(v)" in idx
       and "reveal(v,n)" in vpj and 'getAttribute("data-pbv")===v' in vpj,
       "the page: /#post:<video> (on load and on a hash change) opens My videos at that project, its Post on YouTube box open")
    vp = idx[idx.index("async function vidPost(v)"):]
    vp = vp[:vp.index("PostBox.reveal(v)")]
    ok("refresh()" not in vp and vp.index("cur=j.id") < vp.index('page("vids")'),
       "vidPost picks the project BEFORE page(\"vids\") starts its refresh (no second refresh racing it)")
    sk = open(os.path.join(ROOT, ".claude", "skills", "youtube-post", "SKILL.md"), encoding="utf-8").read()
    for must, what in (("studio.videopost guide", "the steps come from `guide`"), ("task list", "the steps in the chat's task list"),
                       ("#post:<video>", "the page next to the chat"), ("AskUserQuestion", "the yes with reply buttons"),
                       ("only that chat yes finishes the step", "in the guide only the chat yes finishes the yes step"),
                       ("never press upload it for me", "Claude never presses the page's buttons for them"),
                       ("never click it for them", "showing where = pointing, never clicking"), ("--looked", "the final look remembered"),
                       ("never do it for them", "the member's steps stay theirs"), ("(guide, check,", "`guide` in the skill's Commands")):
        ok(must.lower() in sk.lower(), f"the skill's guide: {what}")
    ok("is their yes too" not in sk and "A click on the page is never the yes" not in sk,
       "the skill's guide has one yes rule (no 'the box's Upload it for me is their yes too')")
    VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="")


# ================================================================== CHANNEL
def _cli(args, fn=None):
    """a console command's printed words (VP.main, or fn) -> (its return value, the text)"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = (fn or VP.main)(args)
    return rc, buf.getvalue().replace("\r\n", "\n")


def test_channel():
    """(2026-11-22, Part 0 of the member suggestions' item 1) a member tracking 2 of their own channels with Post on YouTube on pressed
    "Make videos for this channel instead": the new channel's ready videos were queued and planned with the OLD channel's browser
    profile - they went up on the wrong one of their channels, and no check caught it (invented channels and videos only)"""
    section("CHANNEL")
    from flask import Flask
    from studio import aptrack as APT
    from app import autopilot_api as APA, videopost_api as VAPI
    ap_dir = os.environ["YTA_AUTOPILOT_DIR"]
    os.makedirs(ap_dir, exist_ok=True)
    st_keep = open(AP.STATE, encoding="utf-8").read() if os.path.isfile(AP.STATE) else None
    runs_keep = [dict(r) for r in RUNS]
    A, B = "UC" + "a" * 22, "UC" + "b" * 22
    wa, wb = "Alpha Stories (@alphastories)", "Beta Stories (@betastories)"
    ra = {"cid": A, "link": "https://youtube.com/@alphastories", "name": "Alpha Stories", "handle": "@alphastories"}
    rb = {"cid": B, "link": "https://youtube.com/@betastories", "name": "Beta Stories", "handle": "@betastories"}
    AP._w(AP.STATE, {"channel": dict(ra), "mode": "autopilot", "on": True, "tracking": True, "kind": "long",
                     "channels": [dict(ra, dir=""), dict(rb, dir=f"channels/{B}", tracking=True, lane=1)]})
    AP._CHC.clear()
    kit = lambda t: {"title": t, "variants": [], "description": "A story told in plain words.", "tags": ["story", "boat"]}  # noqa: E731
    rel_a = project("chan_a", "chan_a.mp4", (600.0, 1920, 1080))
    rel_b = project("chan_b", "chan_b.mp4", (600.0, 1920, 1080))
    rel_p = "boat/out/boat.mp4"                                       # a plain My videos project: no run, no channel id
    mine = lambda q, k: [x["video"] for x in q[k] if x["video"] in (rel_a, rel_b, rel_p)]   # noqa: E731
    other_words = f"Post on YouTube is set up for {wa} - tell Claude where {wb} is signed in"
    for r_ in (rel_a, rel_b, rel_p):
        VP.mark(r_, clear=True)
    try:
        # A is the Autopilot channel: the member says where it is signed in (their own words) and turns posting on
        VP.save_answers(kids="no", altered="no", paid="no", browser="adspower", profile="Alpha profile")
        VP.save_answers(auto=True)
        ok(VP.answers()["cid"] == A and json.load(open(VP._up_file(), encoding="utf-8")).get("cid") == A and VP.switch_words(A) is None,
           "the sign-in said while Autopilot makes videos for A: recorded as A's (upload.json cid), nothing to say on A")
        RUNS[:] = [{"id": "r_chan_a", "stage": "ready", "video": rel_a, "cid": A, "ready_at": time.time() + 1, "created": 1,
                    "kit": kit("The Alpha Story")}]
        q = VP.queue()
        ok(mine(q, "waiting") == [rel_a] and q["waiting"][-1]["by"] == "autopilot" and not mine(q, "ask"),
           "one channel: its ready video goes on the queue by itself, as before")
        VP.mark(rel_a, clear=True)
        # "Make videos for this channel instead" (A -> B): the sign-in stays A's, the switch's note says so
        before = open(VP._up_file(), "rb").read()
        _, out = _cli(["channel", "use", "@betastories"], APT.cli)
        st = json.load(open(AP.STATE, encoding="utf-8"))
        ok(st["channel"]["cid"] == B and open(VP._up_file(), "rb").read() == before and VP.answers()["cid"] == A
           and "post_cid" not in st, "the switch A -> B: upload.json untouched, the saved sign-in still A's - never moved to B")
        ok(f"Post on YouTube stays with {wa} until you tell Claude where {wb} is signed in." in out,
           f"the switch's note (console): posting stays with A until the member says where B is signed in ({out.strip()[-130:]!r})")
        ok(APA._stays(B) == {"old": wa, "name": wb} and APA._post()["other"] == {"old": wa, "name": wb} and APA._stays(A) is None,
           "the page: the switch's / a setup's answer carries post_stays, the dashboard's switch the same words (other)")
        RUNS.append({"id": "r_chan_b", "stage": "ready", "video": rel_b, "cid": B, "ready_at": time.time() + 1, "created": 2,
                     "kit": kit("The Beta Story")})
        q = VP.queue()
        x = next((x for x in q["ask"] if x["video"] == rel_b), {})
        ok(rel_b not in mine(q, "waiting") and x.get("why") == "sign_in" and (x.get("channel") or {}).get("cid") == B
           and (x.get("post_for") or {}).get("cid") == A and not VP.mark_of(rel_b).get("want") and rel_a not in mine(q, "ask"),
           f"B's ready video (ready after the setting went on): ASK, never queued - the saved sign-in is A's ({x})")
        _, out = _cli(["queue"])
        ok(f"WAITS FOR THE SIGN-IN {rel_b}" in out and other_words in out and f"answers --channel {B} --browser" in out,
           "`queue`: WAITS FOR THE SIGN-IN, the member's sentence (Post on YouTube is set up for A - tell Claude where B is signed in) "
           "+ the command for their answer")
        VP.want(rel_b, by="chat")                                      # the member's yes in chat: still never through A's sign-in
        p = VP.plan(rel_b)
        rc, out = _cli(["plan", rel_b])
        ok(not p["ok"] and p["why"] == ["other_channel"] and p["channel"]["cid"] == B and p["post_for"]["cid"] == A,
           f"plan() of B's video: refused other_channel, names B (and the channel the sign-in is for) ({p['why']})")
        ok(rc == 1 and f"UPLOAD PLAN - {rel_b} for channel {wb}" in out and "DO NOT UPLOAD" in out and other_words in out
           and f"answers --channel {B}" in out and f"CHANNEL:         for channel {wb} - its sign-in is not saved yet" in out,
           "`plan` of B's video: for channel Beta Stories (@betastories), DO NOT UPLOAD in the member's words + their command (exit 1)")
        g = VP.guide(rel_b)["steps"][2]
        d = VP.dry_run(rel_b)
        ok(g["state"] == "now" and g["why"] == f"the sign-in of {wb} (Post on YouTube is set up for {wa})"
           and d["post_other"] == {"old": wa, "name": wb} and d["channel"]["cid"] == B,
           f"the guide's 'where it is signed in' step is not done for B, the box's dry run carries the words ({g['why']!r})")
        _, out = _cli(["check", rel_b])
        ok(f"Channel:     for channel {wb} - {other_words}" in out, "`check` of B's video names its channel and says it")
        p = VP.plan(rel_a)
        _, out = _cli(["plan", rel_a])
        ok("other_channel" not in p["why"] and p["channel"]["cid"] == A and (p["browser"], p["profile"]) == ("adspower", "Alpha profile")
           and f"UPLOAD PLAN - {rel_a} for channel {wa}" in out
           and f"CHANNEL:         for channel {wa} - signed in to an AdsPower profile \"Alpha profile\"" in out,
           "plan() of A's video: names A and its profile (A's own sign-in)")
        VP.want(rel_p, by="chat")
        p = VP.plan(rel_p)
        _, out = _cli(["plan", rel_p])
        ok(p["ok"] and p["channel"] is None and p["post_for"] is None and "for channel" not in out
           and "CHANNEL:         signed in to an AdsPower profile \"Alpha profile\"" in out,
           f"a plain My videos project (no channel id): plans as before - no channel named, nothing refused ({p['why']})")
        VP.mark(rel_p, clear=True)
        # (2026-11-22 review) B's raw render from before Autopilot's sound pass: job.json names it, so My videos shows ITS box - the
        # same run (video_raw), the same channel check (it was planned as a plain project, past the check)
        raw = project("chan_r", "chan_r.mp4", (600.0, 1920, 1080),
                      job={"id": "jr", "slug": "chan_r", "title": "The Raw Story", "status": "done", "video": "chan_r/out/chan_r.mp4",
                           "options": {"autopilot": "r_chan_r", "runner": "autopilot", "sound_pass": True}})
        sd = project("chan_r", "chan_r_sd.mp4", (600.0, 1920, 1080))
        RUNS.append({"id": "r_chan_r", "stage": "ready", "video": sd, "video_raw": raw, "cid": B, "ready_at": time.time() - 7200,
                     "created": 3, "kit": kit("The Raw Story")})
        VP.want(raw, by="page")                                        # (Upload it for me in My videos, on the raw file's box)
        p = VP.plan(raw)
        _, out = _cli(["plan", raw])
        ok((VP.run_of(raw) or {}).get("id") == (VP.run_of(sd) or {}).get("id") == "r_chan_r" and p["why"] == ["other_channel"]
           and (p.get("channel") or {}).get("cid") == B
           and f"UPLOAD PLAN - {raw} for channel {wb}" in out and other_words in out,
           f"the raw render (My videos' box): its own run (video_raw) - for channel Beta, refused other_channel with A's sign-in "
           f"({p['why']})")
        VP.save_answers(browser="adspower", profile="Beta profile", cid=B)
        ok(VP.plan(raw)["ok"], "... GO once B's own sign-in is saved")
        VP.mark(sd, link="https://youtu.be/zyxWVU98761")              # the ready card's file went up first
        RUNS[-1]["posted"] = {"vid": "zyxWVU98761"}
        ok("posted" in VP.plan(raw)["why"] and POSTED[-1][0] == "r_chan_r",
           "... and once its run is posted: the raw file is refused (posted) - never a 2nd copy")
        VP.save_answers(browser="adspower", profile="Alpha profile", cid=A)   # (A's sign-in again for what follows)
        for r_ in (raw, sd):
            VP.mark(r_, clear=True)
        RUNS.pop()
        # the member tells Claude where B is signed in (their words): B's sign-in now
        for args, what in ((["answers", "--channel", "@betastories"], "--channel names"),
                           (["answers", "--channel", "@nosuchchannel", "--browser", "chrome"], "no channel")):
            try:
                _cli(args)
                ok(False, f"{' '.join(args)}: refused")
            except SystemExit as e:
                ok(what in str(e) and VP.answers()["cid"] == A, f"{' '.join(args)}: refused, nothing saved ({str(e)[:60]}...)")
        _cli(["answers", "--channel", "@betastories", "--browser", "adspower"])
        a = VP.answers()
        ok(a["cid"] == B and a["profile"] == "" and VP.guide(rel_b)["steps"][2]["why"] == "the AdsPower profile",
           "the sign-in moved to B with no profile said: A's AdsPower profile is dropped (never B's) - the guide asks for B's")
        _, out = _cli(["answers", "--channel", "@betastories", "--browser", "adspower", "--profile", "Beta profile"])
        a = VP.answers()
        ok(a["cid"] == B and a["profile"] == "Beta profile" and f"for channel {wb}" in out and VP.switch_words(B) is None,
           "answers --channel @betastories --browser adspower --profile ... (the member's words in chat): B's sign-in, shown with B")
        p = VP.plan(rel_b)
        ok(p["ok"] and "other_channel" not in p["why"], f"... B's video plans now (GO) ({p['why']})")
        VP.save_answers(browser="", profile="", cid=B)
        _, out = _cli(["plan", rel_b])
        ok(f"not said yet - ask the member once (answers --channel {B} --browser chrome|edge|adspower|other [--profile \"<name or "
           "number>\"])" in out, "a plan that names its channel asks for THAT channel's sign-in (answers --channel <it>)")
        VP.save_answers(browser="adspower", profile="Beta profile", cid=B)
        p = VP.plan(rel_a)
        ok("other_channel" in p["why"] and p["post_for"]["cid"] == B, "... and A's video is the other channel's now: refused, never "
                                                                    "through B's sign-in")
        VP.mark(rel_b, clear=True)
        q = VP.queue()
        ok(mine(q, "waiting") == [rel_b] and q["waiting"][-1]["by"] == "autopilot", "... and the setting puts B's ready video on the "
                                                                                    "queue by itself")
        VP.mark(rel_b, clear=True)
        # the page's forms: a sign-in sent back unchanged never moves to another channel; a new one is its box's channel's
        fa = Flask("vpost_channel")
        fa.register_blueprint(VAPI.bp)
        c = fa.test_client()
        same = {"kids": "no", "altered": "no", "paid": "no", "browser": "adspower", "profile": "Beta profile", "auto": True}
        r = c.post("/api/videopost/answers", json=dict(same, video=rel_a))
        ok(r.status_code == 200 and VP.answers()["cid"] == B, "A's video's box saved with the sign-in it shows (unchanged): still B's - "
                                                              "a page form never moves a sign-in to another channel")
        r = c.post("/api/videopost/answers", json=dict(same, profile="Alpha profile", video=rel_a))
        ok(r.status_code == 200 and VP.answers()["cid"] == A and r.get_json()["post_other"] is None,
           "... a NEW sign-in typed in A's video's box: A's (the box's video's channel)")
        r = c.post("/api/videopost/answers", json=dict(same, profile="Beta profile", video=rel_p))
        ok(r.status_code == 200 and VP.answers()["cid"] == B, "... a new one in a plain project's box (no channel): the channel "
                                                              "Autopilot makes videos for (B)")
        c.post("/api/videopost/answers", json={"auto": True})
        c.post("/api/videopost/answers", json={"read": False})
        ok(VP.answers()["cid"] == B, "the dashboard's switch and the Studio box's tick (no sign-in in them): never move it")
        # an answers file from before this update (no cid): the Autopilot channel's - and a switch pins it there
        up = json.load(open(VP._up_file(), encoding="utf-8"))
        up.pop("cid", None)
        json.dump(up, open(VP._up_file(), "w", encoding="utf-8"))
        ok(VP.answers()["cid"] == B, "an older answers file without cid: read as the Autopilot channel's (B)")
        before = open(VP._up_file(), "rb").read()
        _, out = _cli(["channel", "use", "@alphastories"], APT.cli)
        st = json.load(open(AP.STATE, encoding="utf-8"))
        ok(st["channel"]["cid"] == A and st.get("post_cid") == B and open(VP._up_file(), "rb").read() == before
           and VP.answers()["cid"] == B and f"Post on YouTube stays with {wb} until you tell Claude where {wa} is signed in." in out,
           "... the switch B -> A pins it to B in Autopilot's own state (post_cid) - upload.json untouched, never moved to A; the "
           "note says so")
        q = VP.queue()
        ok(any(x["video"] == rel_a and x.get("why") == "sign_in" for x in q["ask"]) and rel_a not in mine(q, "waiting"),
           "... A's ready video: ASK (the sign-in is B's), never queued")
        VP.save_answers(read=False)
        ok(json.load(open(VP._up_file(), encoding="utf-8")).get("cid") == B, "... the next save of the answers writes B down in "
                                                                            "upload.json")
        r = c.post("/api/videopost/answers", json={"auto": True})          # the dashboard's switch (A's dashboard now)
        ok(r.get_json()["answers"].get("other") == {"old": wb, "name": wa} and VP.answers()["cid"] == B,
           "the dashboard switch's own answer carries the same words (the line never drops after a click), the sign-in still B's")
        up = json.load(open(VP._up_file(), encoding="utf-8"))           # setup() / setup_tracker() with a brand-new channel:
        up.pop("cid", None)                                             # _new_channel -> switch_in (a copy of the state, not saved)
        json.dump(up, open(VP._up_file(), "w", encoding="utf-8"))
        s_ = {k: v for k, v in AP.state().items() if k != "post_cid"}
        NEW = "UC" + "n" * 22
        AP._new_channel(s_, NEW)
        ok(s_["channels"][0]["cid"] == NEW and s_.get("post_cid") == A and "cid" not in json.load(open(VP._up_file(), encoding="utf-8")),
           "setup() on another channel: the same switch - an older answers file is pinned to the channel before it (A), never moved")
        src = open(os.path.join(ROOT, "studio", "autopilot.py"), encoding="utf-8").read()
        ok(src.count('print("\\n".join(x for x in (fn, aptrack.post_note(st["channel"].get("cid"))) if x))') == 2,
           "the console's setup / setup --tracker-only print the switch's posting note after their own")
        real_read = VP.JIO.read_json

        def refused(p_, d_=None, strict=False):
            if strict and os.path.abspath(p_) == os.path.abspath(VP._up_file()):
                raise PermissionError(13, "refused for a moment (a replace under way)", p_)
            return real_read(p_, d_, strict)
        s_ = {"channel": dict(ra)}
        VP.JIO.read_json = refused
        try:
            VP.keep_for_switch(s_, A)
            ok(False, "a refused read of the answers must stop the switch")
        except SystemExit as e:
            ok("nothing was switched" in str(e) and "post_cid" not in s_, "a read of upload.json Windows refused: the switch stops "
                                                                          "(SystemExit, nothing pinned) - never a sign-in moved by it")
        finally:
            VP.JIO.read_json = real_read
    finally:
        RUNS[:] = runs_keep
        for r_ in (rel_a, rel_b, rel_p):
            VP.mark(r_, clear=True)
        if st_keep is None:
            os.remove(AP.STATE)
        else:
            with open(AP.STATE, "w", encoding="utf-8") as f:
                f.write(st_keep)
        AP._CHC.clear()
        VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="", read=False)
    # the skill, the page, the 7 languages, What's new
    sk = open(os.path.join(ROOT, ".claude", "skills", "youtube-post", "SKILL.md"), encoding="utf-8").read()
    step = next((x for x in sk.splitlines() if "Check the avatar / channel name is" in x), "")
    ok("the channel `plan` names" in step and "Another channel = stop and tell the member" in step
       and "never switch account or channel" in step,
       "the skill's step 6.1: the avatar / channel name must be the channel plan names; another channel = stop, tell the member")
    ok("WAITS FOR THE SIGN-IN" in sk and "`--channel <cid|@handle>`" in sk and "plan's `other_channel`" in sk,
       "the skill: WAITS FOR THE SIGN-IN (step 8), `answers --channel` and plan's other_channel (step 5)")
    s5 = next((x for x in sk.splitlines() if x.startswith("5. **Which browser**")), "")
    ok("REPLACES the saved one" in s5 and "tell the member that before you save it" in s5,
       "the skill's step 5: one sign-in at a time - saving another channel's REPLACES it, say so before saving")
    S = os.path.join(ROOT, "app", "static")
    ap = open(os.path.join(S, "autopilot.html"), encoding="utf-8").read()
    js = open(os.path.join(S, "videopost.js"), encoding="utf-8").read()
    ok('t("post.ch.stays",v.post_stays)' in ap and ap.count("const nt=noteOf(V);if(nt)say(nt);") == 2
       and 'if(a.other)h+=' in js and 't("post.ap.other_channel",a.other)' in js and 't("post.ap.other_channel",d.post_other)' in js,
       "the page: a setup's / a switch's note adds post.ch.stays; the dashboard's switch and the box say post.ap.other_channel")
    api = open(os.path.join(ROOT, "app", "autopilot_api.py"), encoding="utf-8").read()
    ok(api.count('"post_stays": _stays((st.get("channel") or {}).get("cid"))') == 2,
       "setup and the switch's API answer carry post_stays")
    for code_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar"):
        tr = json.load(open(os.path.join(S, "i18n", f"{code_}.json"), encoding="utf-8"))
        ok(all("{old}" in tr.get(k, "") and "{name}" in tr.get(k, "") and "YouTube" in tr.get(k, "") and "Claude" in tr.get(k, "")
               for k in ("post.ch.stays", "post.ap.other_channel")),
           f"{code_}.json: post.ch.stays + post.ap.other_channel with {{old}} {{name}}")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids_ = [e["id"] for e in wn]
    i = ids_.index("2026-11-22-posting-channel-guard") if "2026-11-22-posting-channel-guard" in ids_ else -1
    ff = next((j for j, x in enumerate(wn) if str(x.get("title", "")).startswith(("Fix:", "Fixes:"))), -1)
    tx = json.dumps(wn[i], ensure_ascii=False) if i >= 0 else ""
    ok(i >= 0 and 0 <= ff <= i and all(str(x.get("title", "")).startswith(("Fix:", "Fixes:")) for x in wn[ff:i + 1])
       and not any(w_ in tx for w_ in (".py", "studio.", "/api/", "--", ".json")) and wn[i].get("try"),
       "What's new: a Fix: entry in the Fix block's head run (newer Fix entries may sit above it), plain words, no file names")
    ok(i >= 0 and "ONE saved sign-in at a time" in tx and "one channel at a time for now" in wn[i]["try"]
       and "Switched channels before this update? Tell Claude once where your Autopilot channel is signed in." in wn[i]["items"],
       "What's new says posting keeps ONE sign-in at a time, and what a member who switched before this update does")


# ================================================================== AUTOYES
def test_autoyes():
    """(2026-11-22 re-review of aaba335) a yes the Autopilot setting gave is re-checked when it is USED (queue's waiting list, plan),
    not only when queue() gives it: one queued for channel A went up on channel B after a switch; one queued before off -> on came
    back with no yes; one from before the update (no auto_at) went up as before. It only ever asks more, never posts more"""
    section("AUTOYES")
    st_keep = open(AP.STATE, encoding="utf-8").read() if os.path.isfile(AP.STATE) else None
    runs_keep = [dict(r) for r in RUNS]
    A, B = "UC" + "c" * 22, "UC" + "d" * 22
    wa, wb = "Gamma Stories (@gammastories)", "Delta Stories (@deltastories)"
    ra = {"cid": A, "link": "https://youtube.com/@gammastories", "name": "Gamma Stories", "handle": "@gammastories"}
    rb = {"cid": B, "link": "https://youtube.com/@deltastories", "name": "Delta Stories", "handle": "@deltastories"}

    def on_channel(rec):                                              # Autopilot makes the videos for that channel now
        AP._w(AP.STATE, {"channel": dict(rec), "mode": "autopilot", "on": True, "tracking": True, "kind": "long",
                         "channels": [dict(rec, dir=""), dict(rb if rec is ra else ra, dir=f"channels/{(rb if rec is ra else ra)['cid']}",
                                                               tracking=True, lane=1)]})
        AP._CHC.clear()

    def run(rid, slug, cid, ready_at):
        rel_ = project(slug, slug + ".mp4", (600.0, 1920, 1080))
        RUNS.append({"id": rid, "stage": "ready", "video": rel_, "cid": cid, "ready_at": ready_at, "created": len(RUNS) + 1,
                     "kit": {"title": "The Story Of " + rid, "variants": [], "description": "A story told in plain words.",
                             "tags": ["story", "sea"]}})
        VP.mark(rel_, clear=True)
        return rel_
    mine = lambda q, k: [x["video"] for x in q[k] if x["video"].startswith("ay_")]   # noqa: E731
    ask_of = lambda q, rel_: next((x for x in q["ask"] if x["video"] == rel_), {})   # noqa: E731
    from studio import aiassist as AA
    page = lambda: [x["video"] for x in AA._waiting() if x["video"].startswith("ay_")]   # noqa: E731 - the AI tab's Posting list
    try:
        RUNS[:] = []
        on_channel(ra)
        VP.save_answers(kids="no", altered="no", paid="no", browser="chrome", auto=False)   # (signed in for A: Autopilot's channel)
        # (a) on -> queued by the setting -> off -> on again: that old yes no longer counts
        a = VP.save_answers(auto=True)
        x = run("ayx", "ay_x", A, a["auto_at"] + 0.001)
        q = VP.queue()
        ok(mine(q, "waiting") == [x] and q["waiting"][-1]["by"] == "autopilot" and VP.plan(x)["ok"] and page() == [x],
           "(a) the setting on: a video ready after it goes on the queue by itself and plans GO - the Posting page lists it (control)")
        VP.save_answers(auto=False)
        ok(VP.plan(x)["why"] == ["auto_off"], "(a) the setting off: plan refuses it (auto_off), as before")
        ok(page() == [], "(a) the setting off: the AI tab's Posting list never shows its yes as waiting (plan refuses it - 2026-11-23)")
        time.sleep(0.02)
        VP.save_answers(auto=True)                                    # on again: a new auto_at, after that yes
        q = VP.queue()
        k = ask_of(q, x)
        p = VP.plan(x)
        ok(x not in mine(q, "waiting") and k.get("why") == "before" and k.get("by") == "autopilot" and p["why"] == ["auto_old"],
           f"(a) on again: that yes is no more - not waiting, in ask, plan why == ['auto_old'] ({p['why']}, {k})")
        ok(page() == [], "(a) ... and not on the AI tab's Posting list either (aiassist._waiting re-checks it: _auto_yes - 2026-11-23)")
        _, out = _cli(["queue"])
        ok(f"WAITS FOR THE MEMBER'S YES {x}" in out and "queued it before the member last turned that setting on" in out
           and f"their no = python -m studio.videopost cancel {x}" in out, "(a) `queue` says why, with the member's yes and no")
        _, out = _cli(["plan", x])
        ok("queued it for another channel, or before the member last turned that setting on" in out and f"want {x}" in out,
           "(a) `plan` says it (auto_old) with the command for the member's yes")
        VP.want(x, by="chat")
        ok(VP.plan(x)["ok"], "(a) the member's yes in chat for that video: plan GO")
        VP.mark(x, clear=True)
        # (b) queued for channel A, then Autopilot makes the videos for B
        VP.save_answers(auto=False)
        VP.save_answers(auto=True)
        y = run("ayy", "ay_y", A, time.time() + 1)
        q = VP.queue()
        ok(mine(q, "waiting") == [y], "(b) channel A: its video queued by the setting (control)")
        on_channel(rb)
        VP.save_answers(browser="chrome", cid=B)                      # (the member's words: B is signed in there too - Part 0's rule)
        q, p = VP.queue(), VP.plan(y)
        k = ask_of(q, y)
        ok(y not in mine(q, "waiting") and k.get("why") == "other_channel" and (k.get("channel") or {}).get("cid") == A
           and (k.get("ap") or {}).get("cid") == B and not p["ok"] and "auto_old" in p["why"],
           f"(b) Autopilot on B now: A's video is not waiting (ask, other_channel) and plan refuses it ({p['why']})")
        ok(y not in page(), "(b) ... and not on the AI tab's Posting list (2026-11-23)")
        _, out = _cli(["queue"])
        ok(f"Autopilot's upload setting queued it for {wa}, and Autopilot makes the videos for {wb} now" in out,
           "(b) `queue` names both channels")
        z = run("ayz", "ay_z", B, time.time() + 1)
        q = VP.queue()
        ok(z in mine(q, "waiting") and VP.plan(z)["ok"], f"(b) B's own new video: queued by the setting + plan GO ({VP.plan(z)['why']})")
        on_channel(ra)
        q = VP.queue()
        ok(y in mine(q, "waiting") and z not in mine(q, "waiting") and ask_of(q, z).get("why") == "other_channel"
           and "other_channel" in VP.plan(y)["why"],
           "(b) back on A: A's video counts again, B's does not (and A's still never goes through B's sign-in: other_channel)")
        ok(y in page() and z not in page(), "(b) the Posting list the same: A's counts again, B's not (2026-11-23)")
        for r_ in (y, z):
            VP.mark(r_, clear=True)
        # (c) a yes the setting gave before this update (no auto_at in the answers): not waiting, plan refuses
        VP.save_answers(browser="chrome", cid=A)
        w_ = run("ayw", "ay_w", A, time.time() + 1)
        VP.want(w_, by="autopilot")                                   # (main's queue() put it there)
        up = json.load(open(VP._up_file(), encoding="utf-8"))
        up.pop("auto_at", None)
        json.dump(up, open(VP._up_file(), "w", encoding="utf-8"))
        time.sleep(0.02)
        ok(w_ not in page() and "auto_at" not in json.load(open(VP._up_file(), encoding="utf-8")),
           "(c) the Posting list: a yes the setting gave before this update is not waiting - and the page writes nothing (read only)")
        q, p = VP.queue(), VP.plan(w_)
        ok(w_ not in mine(q, "waiting") and ask_of(q, w_).get("why") == "before" and not p["ok"] and "auto_old" in p["why"],
           f"(c) a yes the setting gave before this update: not waiting, plan refuses ({p['why']})")
        VP.mark(w_, clear=True)
        VP.want(w_, by="page")
        ok(w_ in mine(VP.queue(), "waiting") and w_ in page(),
           "a yes on the page (Upload it for me) is the member's own: never re-checked, waiting (the Posting list too)")
        _, out = _cli(["queue"])
        ok("post at most two this session, then tell the member what went up and ask before more" in out,
           "`queue`'s header: at most two this session, then tell the member and ask")
        _, out = _cli(["answers"])
        ok("Autopilot uploads the videos that get ready after it went on: on" in out, "`answers` says what the setting uploads")
    finally:
        for r_ in [r["video"] for r in RUNS]:
            VP.mark(r_, clear=True)
        RUNS[:] = runs_keep
        if st_keep is None:
            os.remove(AP.STATE)
        else:
            with open(AP.STATE, "w", encoding="utf-8") as f:
                f.write(st_keep)
        AP._CHC.clear()
        VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="", read=False)
    sk = open(os.path.join(ROOT, ".claude", "skills", "youtube-post", "SKILL.md"), encoding="utf-8").read()
    s8 = next((x for x in sk.splitlines() if x.startswith("8. **Autopilot**")), "")
    ok("their no = python -m studio.videopost cancel <video>" in s8 and "queued by the setting before it last went on" in s8,
       "the skill's step 8: a video the setting queued before it last went on (or for another channel) waits too; their no = cancel")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    e = next((x for x in wn if x["id"] == "2026-11-22-autopilot-loop-fixes"), {})
    ok("Videos the switch had already put on your upload queue before this update wait for your yes too." in (e.get("items") or []),
       "What's new: the switch's older queued videos wait for a yes too")


def test_clock():
    """(2026-11-23, the release check's clock hardening) the setting counts from max(now, the newest ready time of a ready run) and
    a ready time over a minute ahead of this PC's clock waits for the member's yes: a video that got ready while the clock ran ahead
    (set right since) never passes for one that got ready after the setting went on. It only ever asks more, never posts more"""
    section("CLOCK")
    st_keep = open(AP.STATE, encoding="utf-8").read() if os.path.isfile(AP.STATE) else None
    runs_keep = [dict(r) for r in RUNS]
    A, B = "UC" + "e" * 22, "UC" + "f" * 22
    ra = {"cid": A, "link": "https://youtube.com/@epsilonstories", "name": "Epsilon Stories", "handle": "@epsilonstories"}
    rb = {"cid": B, "link": "https://youtube.com/@zetastories", "name": "Zeta Stories", "handle": "@zetastories"}
    AP._w(AP.STATE, {"channel": dict(ra), "mode": "autopilot", "on": True, "tracking": True, "kind": "long",
                     "channels": [dict(ra, dir=""), dict(rb, dir=f"channels/{B}", tracking=True, lane=1)]})
    AP._CHC.clear()

    def run(rid, slug, cid, ready_at):
        rel_ = project(slug, slug + ".mp4", (600.0, 1920, 1080))
        RUNS.append({"id": rid, "stage": "ready", "video": rel_, "cid": cid, "ready_at": ready_at, "created": len(RUNS) + 1,
                     "kit": {"title": "The Story Of " + rid, "variants": [], "description": "A story told in plain words.",
                             "tags": ["story", "sea"]}})
        VP.mark(rel_, clear=True)
        return rel_
    mine = lambda q, k: [x["video"] for x in q[k] if x["video"].startswith("ck_")]   # noqa: E731
    ask_of = lambda q, rel_: next((x for x in q["ask"] if x["video"] == rel_), {})   # noqa: E731
    try:
        RUNS[:] = []
        VP.save_answers(kids="no", altered="no", paid="no", browser="chrome", auto=False)
        ahead = time.time() + 600                                     # it got ready while the PC's clock ran 10 minutes ahead
        x = run("ckx", "ck_x", A, ahead)
        a = VP.save_answers(auto=True)
        ok(a["auto_at"] >= ahead, f"turned on: auto_at = max(now, the newest ready time) - never before a ready video's ready time "
                                  f"({a['auto_at'] - ahead:+.1f} s)")
        q = VP.queue()
        ok(x not in mine(q, "waiting") and ask_of(q, x).get("why") == "before" and not VP.mark_of(x).get("want"),
           f"... that video (ready before the setting went on, its ready time ahead of the clock) waits for the member's yes - never "
           f"queued by itself ({ask_of(q, x)})")
        VP.save_answers(auto=False)
        run("ckb", "ck_b", B, time.time() + 900)                      # another channel's ready video, its ready time even later
        a = VP.save_answers(auto=True)
        ok(a["auto_at"] >= RUNS[-1]["ready_at"], "every channel's ready videos count (a channel switch later never makes one look new)")
        VP.save_answers(auto=False)
        RUNS[:] = []
        VP.save_answers(auto=True)                                    # (no ready video: auto_at = now)
        y = run("cky", "ck_y", A, time.time() + 600)                  # ready AFTER it went on, its ready time 10 min ahead of the clock
        q = VP.queue()
        ok(y not in mine(q, "waiting") and ask_of(q, y).get("why") == "clock" and not VP.mark_of(y).get("want"),
           f"a ready time over a minute ahead of this PC's clock: in ask (clock) - nothing shows when it got ready ({ask_of(q, y)})")
        _, out = _cli(["queue"])
        ok(f"WAITS FOR THE MEMBER'S YES {y}" in out and "later than this PC's clock" in out and f"want {y}" in out,
           "`queue` says why, with the member's yes and no")
        z = run("ckz", "ck_z", A, time.time() + 20)                   # a small difference (under a minute): as before
        q = VP.queue()
        ok(z in mine(q, "waiting") and y not in mine(q, "waiting"), "a ready time under a minute ahead: queued by itself as before (control)")
        VP.mark(z, clear=True)
        up = json.load(open(VP._up_file(), encoding="utf-8"))       # an older answers file: the setting on, no auto_at
        up.pop("auto_at", None)
        json.dump(up, open(VP._up_file(), "w", encoding="utf-8"))
        RUNS[:] = [r for r in RUNS if r["id"] != "cky"]
        w_ = run("ckw", "ck_w", A, time.time() + 300)
        q = VP.queue()
        ok(VP.answers()["auto_at"] >= RUNS[-1]["ready_at"] and w_ not in mine(q, "waiting") and ask_of(q, w_).get("why") == "before",
           "an older answers file: its first queue() writes max(now, the newest ready time) too - that video waits for a yes")
        # (2026-11-23 review) a yes the setting gave while the PC's clock ran 2 h ahead: off -> the clock put right -> on made it newer
        # than the new auto_at (its video's own ready time) - it was waiting again and plan said GO, with no yes for it
        from studio import aiassist as AA
        VP.save_answers(auto=False)
        RUNS[:] = []
        VP.save_answers(auto=True)
        v = run("ckv", "ck_v", A, time.time() + 5)
        q = VP.queue()
        ok(v in mine(q, "waiting") and VP.mark_of(v)["want"].get("n") == VP.answers()["auto_n"],
           "(control) a video ready after the setting went on: queued by itself, under this switch-on (its n = auto_n)")
        VP._edit(v, lambda e: (e["want"].update(at=time.time() + 7320), e)[1])   # (that yes stamped while the clock ran 2 h ahead,
        RUNS[-1]["ready_at"] = time.time() + 7260                               #  and so was its ready time)
        VP.save_answers(auto=False)
        VP.save_answers(auto=True)                                    # (the clock put right: auto_at = that ready time, before the yes)
        q, p = VP.queue(), VP.plan(v)
        ok(VP.answers()["auto_at"] < VP.mark_of(v)["want"]["at"] and v not in mine(q, "waiting") and ask_of(q, v).get("why") == "before"
           and p["why"] == ["auto_old"] and v not in [x["video"] for x in AA._waiting()],
           f"a changed PC clock: the setting's yes from the switch-on before never counts again - not waiting, ask, plan auto_old, not on "
           f"the AI tab's list (the setting's own count, never the clock) ({p['why']}, {ask_of(q, v)})")
        VP.mark(v, clear=True)
        RUNS[:] = []
        for _ in range(2):                                            # a fresh answers file, then deleted by hand and made again
            os.remove(VP._up_file())
            VP.save_answers(kids="no", altered="no", paid="no", browser="chrome", cid=A)
            VP.save_answers(auto=True)
            if not RUNS:
                u = run("cku", "ck_u", A, time.time() + 1)
                ok(u in mine(VP.queue(), "waiting"), "(control) a fresh answers file, the setting on: a video ready after it is queued")
        q, p = VP.queue(), VP.plan(u)
        ok(u not in mine(q, "waiting") and ask_of(q, u).get("why") == "before" and p["why"] == ["auto_old"],
           f"an answers file deleted and made again: its switch-on count starts anew (a random number) - the old file's yes never "
           f"counts ({p['why']})")
        VP.mark(u, clear=True)
        # (2026-11-23 review) auto_at ahead of the clock (an older ready run 20 s ahead): the yes queue() had just given a new video
        # was asked about in the same call ("queued it before the member last turned that setting on" - false), plan refused it
        VP.save_answers(auto=False)
        RUNS[:] = []
        run("cko", "ck_o", A, time.time() + 20)
        a = VP.save_answers(auto=True)
        n_ = run("ckn", "ck_n", A, time.time() + 25)
        q, p = VP.queue(), VP.plan(n_)
        ok(a["auto_at"] > time.time() and n_ in mine(q, "waiting") and not ask_of(q, n_)
           and next(x for x in q["waiting"] if x["video"] == n_)["by"] == "autopilot" and p["ok"],
           f"auto_at ahead of the clock (a ready time 20 s ahead): a video ready after it is queued by itself and stays waiting - plan "
           f"GO, never asked about in the same call ({ask_of(q, n_)}, {p['why']})")
        for r_ in [r["video"] for r in RUNS]:
            VP.mark(r_, clear=True)
        # (2026-11-23 review) a video ready BEFORE the setting went on, remade and finished again with `autopilot done`: queued by the
        # setting and plan said GO - with no yes for it. Its first ready time (Autopilot's ready_first) counts
        from app import jobs
        keep_proj = jobs.PROJ
        jobs.PROJ = PROJ
        try:
            VP.save_answers(auto=False)
            RUNS[:] = []
            b_ = run("ckr", "ck_r", A, time.time() - 600)
            AP.run_put(dict(RUNS[-1]))
            VP.save_answers(auto=True)
            q = VP.queue()
            ok(ask_of(q, b_).get("why") == "before" and not VP.mark_of(b_).get("want"),
               "(control) ready before the setting went on: it waits for the member's yes")
            time.sleep(0.02)
            AP.done("ckr", os.path.join(PROJ, b_))                    # (the console remade it: autopilot done <run> <mp4>)
            RUNS[-1] = AP.run_get("ckr")
            q, p = VP.queue(), VP.plan(b_)
            since_ = VP.answers()["auto_at"]
            ok(RUNS[-1]["ready_at"] > since_ and RUNS[-1].get("ready_first", since_) < since_ and b_ not in mine(q, "waiting")
               and ask_of(q, b_).get("why") == "before" and not VP.mark_of(b_).get("want") and p["why"] == ["no_yes"],
               f"... remade and finished again with `autopilot done` (ready again after it): it still waits for the member's yes - its "
               f"first ready time counts (ready_first), plan no_yes ({ask_of(q, b_)}, {p['why']})")
            c_ = run("ckc", "ck_c", A, time.time() + 1)
            AP.run_put(dict(RUNS[-1]))
            ok(c_ in mine(VP.queue(), "waiting"), "(control) a video first ready after the setting went on: queued by itself")
            time.sleep(0.02)
            AP.done("ckc", os.path.join(PROJ, c_))
            RUNS[-1] = AP.run_get("ckc")
            ok(c_ in mine(VP.queue(), "waiting") and VP.plan(c_)["ok"], "... remade and finished again: still the setting's (GO)")
        finally:
            jobs.PROJ = keep_proj
            for rid in ("ckr", "ckc"):
                with contextlib.suppress(OSError):
                    os.remove(os.path.join(AP.RUNS, rid + ".json"))
    finally:
        for r_ in [r["video"] for r in RUNS]:
            VP.mark(r_, clear=True)
        RUNS[:] = runs_keep
        if st_keep is None:
            os.remove(AP.STATE)
        else:
            with open(AP.STATE, "w", encoding="utf-8") as f:
                f.write(st_keep)
        AP._CHC.clear()
        VP.save_answers(kids="", altered="", paid="", auto=False, browser="", profile="", read=False)


# ================================================================== WORDS
# (2026-11-23, the Link / AI tab release check: "the texts over-promise in 7 languages" - "upload each ready video by itself") the
# posting words say what the setting really does, in every language and wherever they show (every box, the dashboard switch, Link
# your channel, the AI tab's Posting page): only the videos that get ready AFTER it went on go on the upload queue by themselves, an
# older one waits for the member's yes, and Claude posts at most two in one go (`queue`'s "post at most two this session")
POSTING_WORDS = ("post.up.auto", "post.up.auto_on", "post.ap.on", "link.post_all", "link.post_how", "assist.post.auto_next")
EACH_READY = {"en": "each ready video", "fr": "chaque vidéo prête", "es": "cada video listo", "de": "jedes fertige video",
              "nl": "elke klare video", "pt-BR": "cada vídeo pronto", "ar": "كل فيديو جاهز"}         # the old promise
WHEN_READY = {"en": ("from now on", "after you turned", "after posting went on", "while posting is on", "ready before"),
              "fr": ("à partir de maintenant", "après que vous", "après l'activation", "pendant que la publication", "prête avant"),
              "es": ("desde ahora", "después de activar", "mientras la publicación", "listo antes"),
              "de": ("ab jetzt", "nachdem", "solange posten an ist", "vorher fertig"),
              "nl": ("vanaf nu", "nadat", "terwijl plaatsen aan staat", "eerder klaar"),
              "pt-BR": ("a partir de agora", "depois que", "enquanto a publicação", "pronto antes"),
              "ar": ("من الآن", "بعد أن", "بعد تفعيل", "من قبل", "قبل تفعيل")}
THEIR_YES = {"en": ("your yes",), "fr": ("votre oui", "ton oui"), "es": ("tu sí",), "de": ("dein ja",), "nl": ("jouw ja",),
             "pt-BR": ("seu sim",), "ar": ("موافقتك",)}
UP_TO_TWO = {"en": ("up to two",), "fr": ("jusqu'à deux",), "es": ("hasta dos",), "de": ("bis zu zwei",), "nl": ("maximaal twee",),
             "pt-BR": ("até dois",), "ar": ("حتى فيديوهين",)}


def test_words():
    section("WORDS")
    S = os.path.join(ROOT, "app", "static", "i18n")
    for code_ in ("en", "fr", "es", "de", "nl", "pt-BR", "ar"):
        tr = json.load(open(os.path.join(S, f"{code_}.json"), encoding="utf-8"))
        low = {k: str(tr.get(k) or "").casefold() for k in POSTING_WORDS}
        over = [k for k in POSTING_WORDS if EACH_READY[code_] in low[k]]
        ok(all(low.values()) and not over, f"{code_}.json: no posting text promises that every ready video goes up by itself"
                                           + (f" - still: {over}" if over else ""))
        vague = [k for k in POSTING_WORDS if not (any(w in low[k] for w in WHEN_READY[code_]) and any(w in low[k] for w in THEIR_YES[code_]))]
        ok(not vague, f"{code_}.json: each one says which videos - only the ones ready after posting went on, an older one waits for "
                      f"the member's yes" + (f" - not: {vague}" if vague else ""))
        two = [k for k in ("post.ap.on", "link.post_all") if not any(w in low[k] for w in UP_TO_TWO[code_])]
        ok(not two, f"{code_}.json: the switch's and Link's posting words say Claude posts at most two in one go, then asks"
                    + (f" - not: {two}" if two else ""))
        ok(all("{time}" in tr.get(k, "") for k in ("link.post_all", "link.post_how")), f"{code_}.json: Link's posting words keep {{time}}")
    en = json.load(open(os.path.join(S, "en.json"), encoding="utf-8"))
    ok("Tell Claude \"post my videos\": it uploads up to two in one go in your own browser, tells you what went up and asks before it "
       "posts more." in en["post.ap.on"] and "one that was ready before waits for your yes" in en["post.ap.on"],
       "the dashboard switch: an older video waits for a yes; \"post my videos\" = up to two in one go, then Claude asks")
    sk = open(os.path.join(ROOT, ".claude", "skills", "youtube-post", "SKILL.md"), encoding="utf-8").read()
    s1 = next((x for x in sk.splitlines() if x.startswith("1. **The yes - one video at a time.**")), "")
    ok("only for a video `queue` put on the queue itself" in s1 and "is no yes for any other video" in s1,
       "the skill's step 1: the Autopilot setting is the yes only for the videos `queue` put on the queue - auto on is no yes for "
       "any other video")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    e = next((x for x in wn if x.get("id") == "2026-11-20-autopilot-full-loop"), {})
    it = next((x for x in e.get("items") or [] if x.startswith("Post on YouTube (BETA)")), "")
    ok("one that was ready before waits for your yes" in it and "up to two in one go" in it and "asks before it posts more" in it,
       "What's new (the live posting item): only the videos ready from then on, an older one waits for a yes, at most two in one go")
    e = next((x for x in wn if x.get("id") == "2026-11-19-post-on-youtube"), {})
    it = next((x for x in e.get("items") or [] if x.startswith("Nothing goes up without your yes")), "")
    ok("each ready Autopilot video goes up" not in it and "gets ready after you turned it on goes on your upload queue" in it
       and "one that was ready before waits for your yes" in it and "up to two in one go" in it,
       "What's new (Post on YouTube's live item, 2026-11-23 review): the Autopilot switch puts only the videos ready after it went on "
       "on the queue - never 'each ready Autopilot video goes up'; an older one waits for a yes; at most two in one go")


def test_nopost():
    section("NOPOST")
    for f in ("studio/videopost.py", "app/videopost_api.py"):
        src = open(os.path.join(ROOT, f), encoding="utf-8").read()
        code = "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))
        imp = re.findall(r"^\s*(?:import|from)\s+([\w.]+)", code, re.M)
        ok(not [m for m in imp if m.split(".")[0] in ("requests", "urllib3", "httpx", "http", "googleapiclient", "google", "selenium",
                                                        "playwright", "socket", "aiohttp")] and "urllib.request" not in code,
           f"{f}: no HTTP client, no Google API, no browser driver ({imp})")
    js = open(os.path.join(ROOT, "app", "static", "videopost.js"), encoding="utf-8").read()
    urls = re.findall(r"fetch\(\s*([\"'`][^\"'`]*)", js)
    ok(urls and all(u[1:].startswith("/api/videopost") for u in urls), f"videopost.js only calls the studio's own /api/videopost ({urls})")


def main():
    try:
        for fn in (test_rules, test_slot, test_answers, test_dry, test_mark, test_queue, test_plan, test_api, test_pages, test_skill,
                   test_console, test_guide, test_channel, test_autoyes, test_clock, test_words, test_nopost):
            fn()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    if FAILED:
        print(f"FAILED {len(FAILED)} of {N[0]} checks")
        return 1
    print(f"ALL OK ({N[0]} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
