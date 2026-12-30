"""Selftest: Channel Autopilot's full loop (handoff 2026-11-20-autopilot-full-loop) - read the channel, pick the next video with ONE reason
in its own numbers, make it, post it - only with the member's own switches. No network, no browser, no YouTube: fakes in a temp folder.

    .venv\\Scripts\\python.exe tools\\autopilot_loop_selftest.py      -> "ALL OK (N checks)"

  NEXT      next_pick: the queue's first pick (the member's; Claude's own shown as Claude's, never "your pick"; "queued"), else the
            idea the making step itself takes (_choose: never an unchecked / "unclear" one while a checked one is there; nothing
            checked yet = the one read next, never an "unclear" one - none left: no card); ONE reason in this channel's numbers -
            Studio retention, then CTR (2+ videos each side, 1.15x+), then views here (2+, 1.2x+), then the winner's lift in the
            niche (2x+), else none; ideas carry their title family
  STUDIO    latest_export: the newest Studio export in the Downloads folder (last 2 h); a CSV that is no Studio export skipped, an old
            one ignored, none -> what to do; a 21 MB ZIP never opened, a CRC error or any other error skipped (the scan goes on); the
            console's `studio --latest`
  SWITCHES  the posting switch needs YouTube's three answers; Claude reading the Studio numbers is its own switch; status prints both
            (posting on / off; the numbers DUE a week after the last import) and so does the Studio box (studio_due); the page's data
            carries the answers
  PAGE      the dashboard's Post on YouTube switch (videopost.js apSwitch, one question form for every box, never rebuilt under a click;
            the Autopilot channel's only, tracker-only while posting is on or once Link is released), the Next video card (tracker
            only: a queued pick a step can make, nothing else), the Studio box's switch + Due line, Open ChatGPT next to Open Arena;
            every new word in the 7 languages
  DOCS      the autopilot skill: its guard rules first, the full-loop section (read-only Studio, a Google Sheet only after a yes,
            posting only the videos ready after the switch), thumbnails + ai-images: ChatGPT; the skills tables
  PICKS     Claude's own picks are per channel (never in the 2nd channel's ideas, stashed and back with their channel on a switch) and
            an idea only while on that channel's queue (an older pick with no channel named, off it: never listed); the page's Cancel
            (DELETE /api/autopilot/idea/<key>/make) drops one - the making step never takes it; can_make is never true on the 2nd
            channel's view
  NEXT LINE `autopilot ideas`: "makes next" only for Full Autopilot on or a queued pick a step can make; tracker only, a paused
            Autopilot, a pick with no voice saved and the 2nd tracked channel: "no video is made now", why, the best idea
  BELL      the bell's My feeds refresh: a section whose read failed rests nichefeed.ERR_RETRY_S - the next oldest one is read
            meanwhile, never the failed one every step
  NOPOST    the studio's code drives no browser and logs in nowhere
  NIGHT     (2026-11-22 + the release review C1-C18) the start rule (a window from the member's time, "idle" = no keyboard or mouse
            for 15 min), the night shift (only the studio's own rules, the update / pip / login rules refused, no .env key, the pid's
            identity, stop on off / pause / `night stop`, the watchdog, 2 starts a window, the test prompt), the swap test (the
            release switch, the member's yes per video, the verdict against the normal curve, revert), the page and the docs
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, sys, tempfile, time, zipfile  # noqa: E402

TMP = tempfile.mkdtemp(prefix="yta_aploop_")
os.environ.update(YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"), YTA_VIDEOPOST_DIR=os.path.join(TMP, "videopost"), YTA_NO_AUTOPILOT="1",
                  YTA_NO_YT_LOCK="1")
os.makedirs(os.environ["YTA_AUTOPILOT_DIR"], exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import autopilot as AP, videopost as VP  # noqa: E402

N = [0]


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


# ================================================================== NEXT
def test_next():
    section("NEXT")
    ok(AP.family("The Rise and Fall of the Zeppelin") == "rise and fall" and AP.family("Why Ships Sink in Calm Water") == "why ...",
       "title families as the Niche Finder names them (rise and fall / why ...)")
    long_why = ("x" * 40 + " ") * 12 + "THE-STORY-FACTS-AT-THE-END"
    tp = AP._topic({"kind": "claude", "subject": "A river ferry hit a hidden sandbar", "why": [long_why], "ref": "https://example.org/owners-blog"})
    ok("THE-STORY-FACTS-AT-THE-END" in tp and "read it first: https://example.org/owners-blog" in tp,
       "Claude's own pick: its whole reason and the source it found reach the script request (2026-11-22: cut at 300 characters, "
       "the story's facts and the owners' blog never reached the researchers)")
    rows = [{"id": "r1", "title": "The Rise and Fall of the Concorde"}, {"id": "r2", "title": "The Rise and Fall of Blockbuster"},
            {"id": "w1", "title": "Why Nobody Builds Airships"}, {"id": "w2", "title": "Why Ships Sink in Calm Water"},
            {"id": "w3", "title": "Why Trains Stopped Running"}]
    rep = {"rows": rows}
    idea = {"key": "k1", "subject": "The Rise and Fall of the Zeppelin Empire", "family": "rise and fall", "xn": 3.1,
            "ref_channel": "Megaprojects", "angle": None, "short": False}
    other = {"key": "k2", "subject": "Why Bridges Fall", "family": "why ...", "xn": 1.2, "ref_channel": "Mega", "angle": None, "short": False}
    st = {"queue": []}
    sd = {"videos": {"r1": {"pct": 50.0, "ctr": 8.2}, "r2": {"pct": 44.0, "ctr": 6.0}, "w1": {"pct": 22.0, "ctr": 5.0},
                     "w2": {"pct": 30.0, "ctr": 6.0}, "w3": {"pct": 31.0, "ctr": 5.5}}}
    p = AP.next_pick(st, [idea, other], rep, sd, {})
    ok(p["key"] == "k1" and not p["picked"] and p["why"]["kind"] == "ret" and p["why"]["n"] == 2 and p["why"]["family"] == "rise and fall"
       and p["why"]["x"] == round(47.0 / 30.0, 1), f"Studio retention by title family: 2 rise-and-fall videos kept viewers {p['why']['x']}x longer")
    sd2 = {"videos": {k: {"ctr": v["ctr"]} for k, v in sd["videos"].items()}}
    p = AP.next_pick(st, [idea, other], rep, sd2, {})
    ok(p["why"]["kind"] == "ctr" and p["why"]["x"] == round(7.1 / 5.5, 1), f"no retention column: the CTR by family ({p['why']['x']}x)")
    flat = {"videos": {k: {"pct": 40.0, "ctr": 5.0} for k in sd["videos"]}}
    p = AP.next_pick(st, [idea, other], rep, flat, {"families": [["rise and fall", 2.4, 2]]})
    ok(p["why"] == {"kind": "views", "n": 2, "family": "rise and fall", "x": 2.4},
       "Studio numbers that do not differ: the views here (notes' families, 2+ videos, 1.2x+)")
    p = AP.next_pick(st, [idea, other], rep, None, {"families": [["rise and fall", 1.1, 5]]})
    ok(p["why"] == {"kind": "niche", "x": 3.1, "channel": "Megaprojects"}, "nothing here says it: the winner's own lift in the niche (2x+)")
    p = AP.next_pick(st, [dict(idea, xn=1.4)], rep, None, {})
    ok(p["why"] is None, "no number says it: no reason shown (never a made-up one)")
    p = AP.next_pick({"queue": ["k2"]}, [idea, other], rep, sd, {})
    ok(p["key"] == "k2" and p["picked"], "the member's own pick (Make this video) is next, whatever the ranking")
    p = AP.next_pick({"queue": ["gone"]}, [idea, other], rep, sd, {})
    ok(p["key"] == "k1" and not p["picked"], "a pick that is no idea any more: the best idea")
    ok(AP.next_pick(st, [], rep, sd, {}) is None, "no idea: nothing to show")
    # (2026-11-22 review) the card names the idea the making step itself takes (_choose over the same ideas): an unchecked or an
    # "unclear" idea on top sat on the card while Autopilot made another one
    unclear = dict(idea, key="u1", checked=False, kind="unclear")
    checked = dict(other, key="c1", checked=True, kind="faceless")
    p = AP.next_pick({"queue": []}, [unclear, checked], rep, None, {}, fd={})
    ok(p["key"] == "c1" and not p["picked"] and AP._choose([unclear, checked], {})[0]["key"] == "c1",
       "an \"unclear\" idea on top: the card names the checked one - the very idea _choose (the making step) takes")
    p = AP.next_pick({"queue": []}, [dict(idea, kind=None), dict(other, kind=None)], rep, None, {}, fd={})
    ok(p["key"] == "k1", "nothing checked yet (the step reads their scripts first): the best idea, as a suggestion")
    cl = {"key": "cl-0123456789", "subject": "A Story Claude Researched", "kind": "claude", "checked": True, "family": None, "xn": None,
          "short": False, "ref_channel": "Claude"}
    p = AP.next_pick({"queue": [cl["key"]]}, [checked, cl], rep, None, {}, fd={})
    ok(p["key"] == cl["key"] and not p["picked"] and p["claude"], "Claude's own pick on the queue: next, shown as Claude's - never "
                                                                  "as \"your pick\"")
    p = AP.next_pick({"queue": ["k2"]}, [idea, other], rep, None, {}, fd={})
    ok(p["picked"] and not p["claude"], "the member's own pick: \"your pick\"")
    ok(p.get("queued") is True and AP.next_pick({"queue": [cl["key"]]}, [checked, cl], rep, None, {}, fd={}).get("queued") is True
       and AP.next_pick({"queue": []}, [unclear, checked], rep, None, {}, fd={}).get("queued") is False,
       "\"queued\": the queue's pick (the member's or Claude's) - the only kind tracker-only ever makes (2026-11-23)")
    # (2026-11-23 release blockers, the A3 residual) with nothing checked yet the card named ids[0] - an "unclear" idea, which Autopilot
    # never makes, sat on the Next video card: now the idea whose script the step reads next, never an "unclear" one, else none
    measured = dict(idea, key="u2", checked=False, kind="unclear")             # read, no verdict (no error: never read again)
    fresh = dict(other, key="n1", checked=False, kind=None)                    # never read yet
    p = AP.next_pick({"queue": []}, [measured, fresh], rep, None, {}, fd={})
    ok(p is not None and p["key"] == "n1", "nothing checked yet, an \"unclear\" idea on top: the card names the idea read next - "
                                           "never the unclear one")
    ok(AP.next_pick({"queue": []}, [measured], rep, None, {}, fd={}) is None,
       "only an \"unclear\" idea left: no next video named (Autopilot makes none - the loop line says why)")
    again = {"u3": {"kind": "unclear", "error": "Sign in to confirm you're not a bot", "at": time.time() - 2 * AP.SCRIPT_RECHECK}}
    retry = dict(idea, key="u3", checked=False, kind="unclear", nfit="own")   # (Link: its own feed's idea, its failed read due again)
    p = AP.next_pick({"queue": []}, [retry], rep, None, {}, fd=again)
    ok(p is None and [i["key"] for i in AP._choose([retry], again)[1]] == ["u3"],
       "Link: an \"unclear\" idea whose failed read is tried again: read next, never named before its script says faceless")
    src = read("studio", "autopilot.py")
    ok('"family": f})' in src and '"next": next_pick(st, _ids, rep, sd, notes())' in src and "_ids = ideas(200, rep, ws)" in src,
       "every idea carries its family; the page gets next from ALL ideas (a pick below the top 5 counts)")


# ================================================================== STUDIO
HDR = ("Content,Video title,Video publish time,Duration,Views,Watch time (hours),Subscribers,Impressions,"
       "Impressions click-through rate (%),Average view duration,Average percentage viewed (%)")


def export_zip(path, n=3):
    rows = "\n".join(f'vid0000000{i},"Video {i}","Sep 14, 2026",600,{1000 * i},{70 * i},2,{10000 * i},5.{i},0:04:0{i},4{i}.0'
                     for i in range(1, n + 1))
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("Table data.csv", HDR + "\n" + rows)
        z.writestr("Chart data.csv", "Date,Views\n2026-10-01,10\n")


def test_studio():
    section("STUDIO")
    dl = os.path.join(TMP, "Downloads")
    os.makedirs(dl)
    try:
        AP.latest_export(dl)
        ok(False, "an empty Downloads folder must say what to do")
    except SystemExit as e:
        ok("Export current view" in str(e) and "Comma-separated values" in str(e), "nothing exported yet: it says how to export, in Studio's words")
    old = os.path.join(dl, "Content 2025.zip")
    export_zip(old)
    os.utime(old, (time.time() - 3 * 3600, time.time() - 3 * 3600))
    try:
        AP.latest_export(dl)
        ok(False, "an export 3 h old is not the one just saved")
    except SystemExit:
        ok(True, "an export older than 2 h is not taken for the one Claude just saved")
    good = os.path.join(dl, "Content 2026-10-01_2026-11-20 Mega Stories.zip")
    export_zip(good)
    time.sleep(0.05)
    junk = os.path.join(dl, "bank statement.csv")
    open(junk, "w").write("Date,Amount\n2026-11-01,12.50\n")
    ok(AP.latest_export(dl) == good, "the newest file is not a Studio export (a bank CSV): skipped, the Studio ZIP taken")
    # (2026-11-22 review) one unrelated download in Downloads ended the scan with a traceback or filled the memory: the parsers read
    # a whole multi-GB ZIP before the 20 MB check, and only SystemExit was skipped
    from studio import studiocsv
    time.sleep(0.05)
    big = os.path.join(dl, "Footage pack 4K.zip")
    with open(big, "wb") as f:
        f.write(b"PK\x03\x04")
        f.truncate(studiocsv.MAX_BYTES + 1024 * 1024)  # (sparse: 21 MB on disk in no time)
    crc = os.path.join(dl, "Content broken.zip")
    with zipfile.ZipFile(crc, "w", zipfile.ZIP_STORED) as z:
        z.writestr("Table data.csv", HDR + "\nvid00000001,\"Video 1\",\"Sep 14, 2026\",600,1000,70,2,10000,5.1,0:04:01,41.0")
    b = bytearray(open(crc, "rb").read())
    i = b.find(b"Video 1")
    b[i] ^= 0x20                                       # one byte changed inside the stored CSV: its CRC no longer holds
    open(crc, "wb").write(bytes(b))
    locked = os.path.join(dl, "Locked.csv")
    open(locked, "w").write(HDR + "\n")
    opened = []
    studiocsv.open = lambda p, *a, **k: (opened.append(os.path.basename(p)), open(p, *a, **k))[1]   # (the module's own open: a spy)
    real_parse = studiocsv.parse

    def parse(data, name=""):
        if name == "Locked.csv":
            raise RuntimeError("password required for extraction")     # (what an encrypted ZIP member raises)
        return real_parse(data, name)
    studiocsv.parse = parse
    try:
        ok(AP.latest_export(dl) == good and "Footage pack 4K.zip" not in opened,
           "a 21 MB ZIP (a footage pack), a ZIP with a CRC error and a file that raises RuntimeError are newer: each skipped, the scan goes "
           "on to the Studio export - the big one never even opened")
        ok(big not in AP.latest_files(dl) and good in AP.latest_files(dl), "latest_files: only files small enough to be an export")
    finally:
        studiocsv.parse = real_parse
        del studiocsv.open
    for bad, what in ((big, "too big"), (crc, "could not be read")):
        try:
            studiocsv.parse(bad, os.path.basename(bad))
            ok(False, f"{bad} must be refused")
        except SystemExit as e:
            ok(what in str(e), f"{os.path.basename(bad)} on its own: refused in plain words ({str(e)[:60]}...)")
    for p_ in (big, crc, locked):
        os.remove(p_)
    src = read("studio", "autopilot.py")
    ok('cmd == "studio" and "--latest" in a' in src and src.index('"--latest" in a') < src.index('cmd == "studio" and len(a) > 1'),
       "`python -m studio.autopilot studio --latest` = the same import as a dropped file (before the file-path branch)")


# ================================================================== SWITCHES
def test_switches():
    section("SWITCHES")
    a = VP.answers()
    ok(a["auto"] is False and a["read"] is False, "both switches start off")
    try:
        VP.save_answers(auto=True)
        ok(False, "posting on with no answers must be refused")
    except ValueError as e:
        ok(str(e) == "no_answers", "posting cannot be switched on before YouTube's three questions are answered")
    VP.save_answers(kids="no", altered="no", paid="no", browser="chrome")
    ok(VP.save_answers(auto=True)["auto"] is True, "answered: posting on in one call")
    st = {"channel": {"cid": "UCx", "name": "Mega Stories"}, "mode": "autopilot", "on": True}
    L = AP.loop_lines(st)
    ok(any(x.startswith("post on YouTube: ON") and "videopost queue" in x for x in L), "status: posting ON + the queue command")
    ok(any("YouTube Studio numbers: never read" in x and "--read on" in x for x in L), "status: Studio numbers never read, Claude only once the member turns it on")
    VP.save_answers(read=True)
    L = AP.loop_lines(st)
    ok(any("Claude reads them" in x and "DUE" in x and "studio --latest" in x for x in L), "reading on, never read: DUE + the steps")
    json.dump({"videos": {"v1": {"ctr": 5}}, "imported": time.time() - 2 * 86400}, open(os.path.join(AP.D, "studio.json"), "w"))
    L = AP.loop_lines(st)
    ok(any("last read 2 day(s) ago" in x and "DUE" not in x for x in L), "read 2 days ago: not due")
    json.dump({"videos": {"v1": {"ctr": 5}}, "imported": time.time() - 8 * 86400}, open(os.path.join(AP.D, "studio.json"), "w"))
    ok(any("DUE" in x for x in AP.loop_lines(st)), "a week since the last read: DUE again")
    a_on = VP.answers()
    ok(AP.studio_due({}, a_on) is True and AP.studio_due({"imported": time.time() - 2 * 86400}, a_on) is False
       and AP.studio_due({"imported": time.time() - 8 * 86400}, a_on) is True and AP.studio_due({}, dict(a_on, read=False)) is False,
       "the Studio box's Due line (the weekly reminder What's new promised, 2026-11-22 review): reading on + never read or a week old; "
       "never with reading off")
    ok('"studio_due": bool(st.get("channel")) and not _ctx_rec() and studio_due(sd)' in read("studio", "autopilot.py"),
       "the page's data carries it (the Autopilot channel's box only)")
    VP.save_answers(auto=False)
    ok(any(x.startswith("post on YouTube: off") for x in AP.loop_lines(st)), "posting off: status says the ready videos wait")
    ok(not any(x.startswith("post on YouTube") for x in AP.loop_lines(dict(st, mode="tracker"))), "tracker only: no posting line")
    from app import autopilot_api as API
    p = API._post()
    ok(p and p["auto"] is False and p["read"] is True and p["missing"] == [] and p["browser"] == "chrome",
       "GET /api/autopilot carries the answers (post) for the page's switches")
    ok("status_lines" in read("studio", "autopilot.py") and "return L + loop_lines(st)" in read("studio", "autopilot.py"),
       "`python -m studio.autopilot status` prints both switches")


# ================================================================== PAGE
NEW_KEYS = ["post.ap.title", "post.ap.is_on", "post.ap.is_off", "post.ap.turn_on", "post.ap.turn_off", "post.ap.aria", "post.ap.on",
            "post.ap.off", "post.ap.need", "post.ap.save_on", "post.ap.saved_on", "post.ap.saved_off", "autopilot.studio.claude_read",
            "autopilot.studio.claude_read_how", "autopilot.next.title", "autopilot.next.picked", "autopilot.next.angle",
            "autopilot.next.why_ret", "autopilot.next.why_ctr", "autopilot.next.why_views", "autopilot.next.why_niche",
            "autopilot.next.change", "thumbs.open_gpt", "thumbs.gpt_note", "autopilot.studio.due"]


def test_page():
    section("PAGE")
    js, ap, th = read("app", "static", "videopost.js"), read("app", "static", "autopilot.html"), read("app", "static", "thumbs.js")
    ok("function qsForm(a,u)" in js and "qsForm(a,u)+" in js and "qsForm(a,AP.uid" in js,
       "ONE form for YouTube's three questions: every Post box and the dashboard's switch")
    ok("apSwitch(el,a,done)" in js and "PostBox.apToggle()" in js and 'fetch("/api/videopost/answers"' in js,
       "the dashboard's switch posts the same answers file (answers.auto)")
    ok("el.dataset.pbxSig===h" in js, "the switch is never rebuilt under a click while the page polls (same HTML = untouched)")
    ok('id="postsw"' in ap and "PostBox.apSwitch(ps,V.post,load)" in ap
       and "const other=V.selected&&V.autopilot_cid&&V.selected!==V.autopilot_cid;" in ap
       and 'ps.hidden=other||(TR&&!(V.link_on&&V.can_make)&&!(V.post&&V.post.auto))||!V.post' in ap,
       "the Autopilot dashboard shows the switch for the Autopilot channel only (never a 2nd tracked channel's dashboard); tracker only: "
       "while posting is on, or - once Link your channel is released (link_on) - once its picks can be made (2026-11-22 review)")
    api = read("app", "autopilot_api.py")
    ok('"link_on": _link_on()' in api and "from studio.flags import link" in api, "GET /api/autopilot says whether Link is released")
    ok("function nextCard()" in ap and "nextCard()+(V.ideas.map(" in ap, "the Next video card tops the Next ideas")
    ok("nx.claude?` <span class=\"pill\">Claude</span>`" in ap and 'nx.claude?th("autopilot.ideas.from_claude")' in ap,
       "Claude's own pick on the card: Claude's (also in tracker mode), never \"your pick\"")
    ok('V.mode==="tracker"&&!(nx.queued&&V.can_make)' in ap and "!nx.picked&&!nx.claude" not in ap,
       "tracker only: the card shows a queued pick a step can make (a style + a voice saved) - never an unqueued Claude pick or "
       "Autopilot's own choice, which tracker-only never makes (2026-11-23 release blockers)")
    ok('id="claudeRead"' in ap and 'JSON.stringify({read:on})' in ap, "the Studio box's 'Let Claude read them for me' = answers.read")
    ok('V.studio_due?`<div class="warn" role="status">${th("autopilot.studio.due")}</div>`' in ap,
       "the Studio box's Due line (reading on, the numbers a week old)")
    ok("https://chatgpt.com/" in th and 't("thumbs.open_gpt")' in th and 't("thumbs.gpt_note")' in th, "Open ChatGPT next to Open Arena")
    langs = {}
    for f in os.listdir(os.path.join(ROOT, "app", "static", "i18n")):
        if f.endswith(".json"):
            langs[f[:-5]] = json.load(open(os.path.join(ROOT, "app", "static", "i18n", f), encoding="utf-8"))
    ok(len(langs) == 7 and all(k in d and d[k].strip() for d in langs.values() for k in NEW_KEYS),
       f"{len(NEW_KEYS)} new words in all {len(langs)} languages")
    ok(all("{family}" in langs[c]["autopilot.next.why_ret"] and "{x}" in langs[c]["autopilot.next.why_ret"] for c in langs),
       "every language keeps the reason's numbers ({n} {family} {x})")


# ================================================================== DOCS
def test_docs():
    section("DOCS")
    sk = read(".claude", "skills", "autopilot", "SKILL.md")
    sec = sk[sk.index("## The full loop"):]
    ok(all(x in sec for x in ("studio --latest", "READ-ONLY", "answers --read on", "next_pick", "Make this video", "videopost queue")),
       "the autopilot skill: Read my Studio numbers (read-only), the next pick, posting")
    body = sk.split("\n---\n", 1)[1]
    g = body.find("- **Guard rules first")
    ok(0 < g < 400 and "**Never**: post without the switch on or the member's yes for that video" in body[g:g + 1200]
       and "ON (BETA - released by the owner)" in body[g:g + 1200] and "**Never**: post" not in sec,
       "(2026-11-22 review, H) the guard rules come first: the Never line moved to the top of the skill; Link (2026-11-25, then the "
       "AI tab) released by the owner")
    ok("ask the member ONCE first" in sec and "never without that yes" in sec and "never Move to trash" in sec
       and "then File -> Move to trash" not in sk, "Studio's download never came: a Google Sheet in the member's Drive only after their "
                                                   "yes, never trashed by Claude (2026-11-22 review)")
    ok("gets ready AFTER the switch went on" in sec and "older ones wait for the member's yes" in sec,
       "posting: only the videos ready after the switch went on, the older ones wait for a yes")
    ok("The studio itself never uploads, never logs in to YouTube, never drives a browser" in sk,
       "the skill still says what the studio never does (only the member's own Claude, with their switch)")
    ok("**ChatGPT (GPT image) instead of Arena**" in read(".claude", "skills", "thumbnails", "SKILL.md")
       and "ChatGPT (GPT image) works the same way" in read(".claude", "skills", "ai-images", "SKILL.md"),
       "thumbnails + AI B-roll: ChatGPT with the member's own account, the same rules")
    ok("the Autopilot page's Post on YouTube switch" in read(".claude", "skills", "youtube-post", "SKILL.md"),
       "the youtube-post skill names the dashboard switch")
    cm, ag = read("CLAUDE.md"), read("AGENTS.md")
    ok(all('"read my Studio numbers", "what\'s my next video?"' in x and "winners, Arena, ChatGPT |" in x for x in (cm, ag)),
       "CLAUDE.md + AGENTS.md: the new phrases in the autopilot and thumbnails rows")


# ================================================================== PICKS (Claude's own picks are per channel - 2026-11-22 review)
def test_picks():
    """Claude's own picks (add_idea) were one global list: the 2nd tracked channel listed them, and after a channel switch Full
    Autopilot made channel A's researched story on channel B. Now: in _CH_KEYS (never in the 2nd channel's view) and STASH_KEYS (they
    go and come back with their channel), and each pick names its channel. Also: can_make is never true on the 2nd channel's view."""
    section("PICKS")
    from studio import aptrack as APT
    a_, b_ = "UC" + "p" * 22, "UC" + "r" * 22
    st0 = {"channel": {"link": "https://youtube.com/@megastories", "cid": a_, "name": "Mega Stories"}, "mode": "tracker", "on": False,
           "tracking": True, "style": "doc", "style_name": "Documentary", "voice": AP.OWN, "voice_name": AP.OWN_NAME,
           "channels": [{"cid": a_, "dir": "", "name": "Mega Stories", "link": "https://youtube.com/@megastories"},
                        {"cid": b_, "dir": f"channels/{b_}", "name": "Second Stories", "link": "https://youtube.com/@secondstories",
                         "tracking": True, "lane": 1}]}
    AP._w(AP.STATE, st0)
    AP._CHC.clear()
    keep = os.environ.get("YTA_ASSISTANT")
    os.environ["YTA_ASSISTANT"] = "1"                  # (Claude's own pick is the AI assistant tab's, BETA)
    try:
        k = AP.add_idea("The Lighthouse Keeper Who Vanished in 1900", why="this channel's hits are vanishings at sea (an invented test)")
    finally:
        if keep is None:
            os.environ.pop("YTA_ASSISTANT", None)
        else:
            os.environ["YTA_ASSISTANT"] = keep
    rep = {"rows": []}
    st = AP.state()
    ok(st["claude_ideas"][0]["cid"] == a_ and AP.ideas(10, rep, [])[0]["key"] == k, "Claude's pick names its channel and leads its ideas")
    with AP.on_channel(b_):
        ok("claude_ideas" not in AP.state() and all(i["key"] != k for i in AP.ideas(10, rep, [])),
           "the 2nd tracked channel's view: no trace of the other channel's pick")
        ok(AP.can_make() is False, "the 2nd channel's view: can_make false (it carries the other channel's style + voice; Autopilot makes "
                                   "videos for one channel - its dashboard showed the posting switch)")
    ok(AP.can_make() is True, "the Autopilot channel itself: can_make (style + voice saved)")
    APT.use_channel(b_)
    st = AP.state()
    ok(st["channel"]["cid"] == b_ and not st.get("claude_ideas") and all(i["key"] != k for i in AP.ideas(10, rep, [])),
       "Autopilot switched to the other channel: the pick stays with its own channel - never made on this one")
    APT.use_channel(a_)
    st = AP.state()
    ok(st["channel"]["cid"] == a_ and [c["key"] for c in st.get("claude_ideas") or []] == [k] and AP.ideas(10, rep, [])[0]["key"] == k,
       "switched back: the pick comes back with its channel")
    with AP._state_edit() as s:                        # a pick saved for another channel (a stash that went wrong): never listed here
        s["claude_ideas"] = [dict(s["claude_ideas"][0], cid=b_)]
    ok(all(i["key"] != k for i in AP.ideas(10, rep, [])), "a pick that names another channel: not in this channel's ideas")
    with AP._state_edit() as s:                        # an older pick with no channel in it: listed while on this channel's queue
        s["claude_ideas"] = [{x: y for x, y in s["claude_ideas"][0].items() if x != "cid"}]
    ok(AP.ideas(10, rep, [])[0]["key"] == k, "an older pick with no channel named: listed while it is on this channel's queue")
    with AP._state_edit() as s:                        # ... off this channel's queue: a switch made before the update (the picks were
        s["queue"] = []                                # one global list then) left it in the list - never this channel's (2026-11-23)
    ok(all(i["key"] != k for i in AP.ideas(10, rep, [])),
       "an older pick with no channel named, off this channel's queue (a switch made before the update): never listed, never made here")
    ok("claude_ideas" in AP._CH_KEYS and "claude_ideas" in AP.STASH_KEYS, "claude_ideas: a per-channel key (_CH_KEYS, STASH_KEYS)")
    # Cancel on Claude's own pick (2026-11-23 release blockers): it only left the queue - the pick stayed first in the ideas, checked,
    # at score 99, and _choose took it: Full Autopilot made the very video the member had cancelled
    with AP._state_edit() as s:
        s["claude_ideas"] = [dict(s["claude_ideas"][0], cid=a_)]
        s["queue"] = [k]
    ok(AP.ideas(10, rep, [])[0]["key"] == k, "(Claude's pick queued again)")
    from flask import Flask
    from app import autopilot_api as API
    fa = Flask("autopilot_loop_selftest")
    fa.register_blueprint(API.bp)
    real_view = API._view
    API._view = lambda: {"view": True}                 # (the dashboard's whole view is not what this checks)
    try:
        r = fa.test_client().delete(f"/api/autopilot/idea/{k}/make")
    finally:
        API._view = real_view
    st = AP.state()
    ok(r.status_code == 200 and k not in (st.get("queue") or []) and not any(c.get("key") == k for c in st.get("claude_ideas") or []),
       "the page's Cancel on Claude's pick (DELETE /api/autopilot/idea/<key>/make): off the queue AND dropped from Claude's picks")
    ids_ = AP.ideas(AP.IDEA_POOL, rep, [])
    ok(all(i["key"] != k for i in ids_) and AP._choose(ids_, {})[0] is None,
       "... no idea any more: the making step never takes it (Full Autopilot made the cancelled video)")
    with AP._state_edit() as s:                        # an older Cancel (before this fix) left a pick of this channel's off its queue
        s["claude_ideas"] = [{"key": k, "subject": "The Lighthouse Keeper Who Vanished in 1900", "why": "an invented test", "cid": a_,
                              "added": time.time()}]
        s["queue"] = []
    ids_ = AP.ideas(AP.IDEA_POOL, rep, [])
    ok(all(i["key"] != k for i in ids_) and AP._choose(ids_, {})[0] is None,
       "a pick of this channel's that an older Cancel left off the queue: no idea, never made, never on the Next video card")
    os.remove(AP.STATE)
    AP._CHC.clear()


# ================================================================== NEXT LINE (`autopilot ideas` - 2026-11-23 release blockers)
def test_next_line():
    """the console's NEXT line said "the video Autopilot makes next" in tracker-only mode and on the 2nd tracked channel, where
    nothing is made: "makes next" only for Full Autopilot on or a queued pick a step can make; else "no video is made now", why, and
    the best idea as a suggestion (the Next video card's rule)"""
    section("NEXT LINE")
    import contextlib
    import io
    a_, b_ = "UC" + "n" * 22, "UC" + "m" * 22
    W = {"id": "nextline001", "title": "The Ferry That Crossed the Storm", "xn": 3.0, "vph": 50.0, "cid": "UC" + "w" * 22,
         "channel": "Ferry Docs", "short": False, "secs": 600}
    base = {"channel": {"link": "https://youtube.com/@ferrystories", "cid": a_, "name": "Ferry Stories"}, "mode": "tracker",
            "on": False, "tracking": True, "style": "doc", "style_name": "Documentary", "voice": AP.OWN, "voice_name": AP.OWN_NAME,
            "queue": [], "channels": [{"cid": a_, "dir": "", "name": "Ferry Stories", "link": "https://youtube.com/@ferrystories"},
                                      {"cid": b_, "dir": f"channels/{b_}", "name": "Second Ferries",
                                       "link": "https://youtube.com/@secondferries", "tracking": True, "lane": 1}]}
    real_nw = AP.niche_winners
    AP.niche_winners = lambda *a, **k: [dict(W)]       # (one niche winner, its script not read yet: no YouTube)

    def line(st, *extra):
        AP._w(AP.STATE, st)
        AP._CHC.clear()
        b = io.StringIO()
        try:
            with contextlib.redirect_stdout(b):
                AP.main(["ideas", "--n", "1", *extra])
        finally:
            AP._CTX.cid = None                         # (--channel set this console run's channel)
        return next((x for x in b.getvalue().splitlines() if x.startswith("NEXT")), "")
    try:
        L = line(base)
        ok(L.startswith("NEXT: no video is made now (tracker only") and "The Ferry That Crossed the Storm" in L and "makes next" not in L,
           f"tracker only, nothing picked: no video is made - the best idea named as a suggestion ({L[:60]}...)")
        L = line(dict(base, queue=[W["id"]]))
        ok(L.startswith("NEXT (the video Autopilot makes next): The Ferry That Crossed the Storm") and "the member's pick" in L,
           "tracker only, the member's pick queued (a style + a voice saved): that one is made next")
        L = line(dict(base, queue=[W["id"]], voice=None))
        ok(L.startswith("NEXT: no video is made now (") and "a style and a voice" in L and "- queued: The Ferry" in L
           and "makes next" not in L, "... no voice saved: queued, but nothing is made - the line says what is missing")
        L = line(dict(base, mode="autopilot", on=True))
        ok(L.startswith("NEXT (the video Autopilot makes next): The Ferry That Crossed the Storm"), "Full Autopilot on: the video it makes next")
        L = line(dict(base, mode="autopilot", on=False))
        ok(L.startswith("NEXT: no video is made now (Autopilot is paused"), "Full Autopilot paused, nothing picked: no video now, said so")
        L = line(base, "--channel", b_)
        ok(L.startswith("NEXT: no video is made now (Autopilot makes the videos for Ferry Stories") and "makes next" not in L,
           "the 2nd tracked channel: never \"makes next\" - Autopilot makes the videos for the other channel")
    finally:
        AP.niche_winners = real_nw
        AP._CTX.cid = None
        if os.path.exists(AP.STATE):
            os.remove(AP.STATE)
        AP._CHC.clear()


# ================================================================== BELL
def test_bell():
    """the bell's My feeds refresh (refresh_feeds_due: the oldest section, one a step) after a read that failed (2026-11-23, the Link
    'later' list): a failed read never updates "refreshed", so that section stayed the oldest - read again every step (2 min), the
    other feeds never. It rests nichefeed.ERR_RETRY_S now; the next oldest one is read meanwhile"""
    section("BELL")
    from studio import nichefeed as NFD
    now = time.time()
    secs = [{"id": "gone", "name": "A deleted channel", "refreshed": 0}, {"id": "old", "name": "Old feed", "refreshed": now - 30 * 3600},
            {"id": "fresh", "name": "Fresh feed", "refreshed": now - 600}]
    ran = []
    keep = (NFD.sections, NFD.refresh, AP.proxy_lanes)
    NFD.sections = lambda strict=False: [dict(s) for s in secs]
    NFD.refresh = lambda sid, force=False, cb=None: ran.append(sid)
    AP.proxy_lanes = lambda: 0
    NFD._RUN.clear()
    try:
        ok(AP._feeds_due() and AP.refresh_feeds_due() == "A deleted channel" and ran == ["gone"], "the oldest section first (as before)")
        NFD._RUN["gone"] = {"error": "Could not find that channel - check the link (deleted, renamed or mistyped)", "at": now}
        ran.clear()
        ok(AP._feeds_due() and AP.refresh_feeds_due() == "Old feed" and ran == ["old"],
           f"its read failed: it rests - the next oldest feed is read, never the failed one again every step ({ran})")
        secs[1]["refreshed"] = now
        ran.clear()
        ok(not AP._feeds_due() and AP.refresh_feeds_due() is None and not ran,
           "nothing else due: no read this step (the step's one YouTube read is not taken for nothing)")
        NFD._RUN["gone"]["at"] = now - NFD.ERR_RETRY_S - 1
        ran.clear()
        ok(AP._feeds_due() and AP.refresh_feeds_due() == "A deleted channel" and ran == ["gone"],
           f"after {NFD.ERR_RETRY_S // 60} min the bell reads it again by itself (the member's Refresh: at once)")
    finally:
        NFD.sections, NFD.refresh, AP.proxy_lanes = keep
        NFD._RUN.clear()


# ================================================================== NOPOST
def test_nopost():
    section("NOPOST")
    bad = re.compile(r"^\s*(import|from)\s+(selenium|playwright|pyautogui|pywinauto|webbrowser)\b", re.M)
    for f in (("studio", "autopilot.py"), ("studio", "videopost.py"), ("app", "autopilot_api.py"), ("app", "videopost_api.py")):
        ok(not bad.search(read(*f)), f"{'/'.join(f)}: no browser driver, no login")


def test_loop_start():
    """(2026-11-21) livewatch_selftest's Flask test client imported app.server: its blueprint started the loop, and the 2-minute
    'a server started some other way' start ran the builder PC's REAL Full Autopilot inside the test (a tracker read, the day's new
    video run, a niche-feed read). Only the studio server itself may start without mark_serving()"""
    section("LOOP START")
    ok(AP._studio_process() is False, "a selftest process is not the studio server")
    main_mod = sys.modules["__main__"]
    spec0 = getattr(main_mod, "__spec__", None)
    try:
        main_mod.__spec__ = type("S", (), {"name": "app.server"})()
        ok(AP._studio_process() is True, "python -m app.server is")
    finally:
        main_mod.__spec__ = spec0
    real_time, clock = AP.time, [time.time()]

    class _T:                                          # the loop's own clock: 121 s go by while it waits for the studio to serve
        @staticmethod
        def time():
            clock[0] += 121
            return clock[0]

        def __getattr__(self, k):
            return getattr(real_time, k)
    AP._LOOP["serving"].clear()
    AP._LOOP["stop"].clear()
    AP.time = _T()
    try:
        started = AP.start_loop()
        t = AP._LOOP["t"]
        t.join(10)
    finally:
        AP.time = real_time
    ok(started and not t.is_alive() and not os.path.exists(AP.LOOP_J) and AP._LOOP.get("tick") is None,
       "never told it serves, in a process that only imported the studio: no loop - no heartbeat, no step, no tick thread")


def test_night_shift():
    """(2026-11-22) the builder PC's owner: start the video at the member's time / when the PC is free, Claude working by itself
    (the night shift), and a new title / thumbnail for an upload that runs far under its normal (the swap test) - all off / "now"
    until the member chooses. The release review's FIX FIRST (C1-C18) on top"""
    import subprocess
    from studio import headless as HL
    with AP._state_edit() as s:                        # (test_picks removed state.json: a one-channel Full Autopilot, on)
        s.update({"channel": {"cid": "UC" + "n" * 22, "name": "Night Channel", "link": "https://youtube.com/@nightchannel"},
                  "mode": "autopilot", "on": True})
        s.pop("start", None)
    AP._CHC.clear()
    section("START RULE")
    r = AP.start_rule()
    ok(r == {"when": "now", "at": "00:00", "until": "08:00", "claude": False, "swap": False} and AP.start_ok()[0],
       "nothing chosen: videos start as soon as the day allows, no night shift, no swap test (as before)")
    r = AP.set_start("at", "0:30")
    ok(r["when"] == "at" and r["at"] == "00:30" and r["until"] == "08:30", "start at 0:30 -> 00:30, a window until 08:30 (8 h)")
    try:
        AP.set_start("at", "25:00"); bad = False
    except SystemExit as e:
        bad = "24-hour" in str(e)
    ok(bad, "an impossible time is refused in plain words")
    lt = time.localtime()
    at = lambda h, m: time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, h, m, 0, 0, 0, -1))   # noqa: E731
    ok(not AP.start_ok(now=at(0, 10))[0] and "00:30" in AP.start_ok(now=at(0, 10))[1] and AP.start_ok(now=at(0, 45))[0],
       "start at 00:30: not at 00:10 (it says when), yes at 00:45")
    AP.set_start("at", "00:00")
    a14 = AP.start_ok(now=at(14, 0))
    AP.set_start("at", "23:00", until="07:00")
    w = AP.start_rule()
    ok(not a14[0] and "08:00" in a14[1] and AP.start_ok(now=at(2, 0))[0] and AP.start_ok(now=at(23, 30))[0]
       and not AP.start_ok(now=at(12, 0))[0] and AP.window_key(w, at(2, 0)) == AP.window_key(w, at(23, 30) - 86400)
       and AP.window_key(w, at(23, 30)) != AP.window_key(w, at(2, 0)),
       "C2: 'at 00:00' is a WINDOW (00:00-08:00: 14:00 is outside); a 23:00-07:00 window allows 02:00 and 23:30, never noon - and "
       "02:00 belongs to the window that opened the evening before")
    AP.set_start("idle")
    idle0, heavy0 = AP.user_idle_s, AP.heavy_jobs
    try:
        AP.user_idle_s, AP.heavy_jobs = (lambda: 60.0), (lambda: 0)
        a1 = AP.start_ok()
        AP.user_idle_s = lambda: AP.IDLE_MIN + 5.0
        a2 = AP.start_ok()
        AP.heavy_jobs = lambda: 1
        a3 = AP.start_ok()
    finally:
        AP.user_idle_s, AP.heavy_jobs = idle0, heavy0
    ok(not a1[0] and "no keyboard or mouse for 15 min" in a1[1] and a2[0] and not a3[0] and "being made" in a3[1]
       and "no keyboard or mouse for 15 min" in AP.start_words(),
       "start idle: someone typed a minute ago - waits; 15 min with no keyboard or mouse - starts; a video being made - waits (C18: "
       "the exact words)")
    src = read("studio", "autopilot.py")
    ok("elif not picked and not start_ok(st)[0]:" in src, "the making step asks the start rule before a NEW video (a member's pick never waits)")
    ok(isinstance(AP.user_idle_s(), (float, type(None))), "this PC's idle time reads (or None, never an error)")
    ok('_keep_awake((bool(active_run()) and start_rule()["when"] in ("at", "idle")) or _waits_window(), "step")' in src
       and '_keep_awake(True, ("night", p.pid))' in src,
       "C18 + the review: the PC is kept awake while a video started at the member's time is made, until the window's video starts, "
       "and while a night run works (its watchdog) - a Mac's hold named by its caller")

    section("NIGHT SHIFT")
    AP.set_start("now", claude=False)
    todo0, thumbs0 = AP.todo, AP._thumbs_waiting
    vid = [{"run": "r1", "kind": "long", "slug": "s", "title": "t", "how": "h"}]
    try:
        AP.todo = lambda: vid
        n_off = AP.night_due()
        AP.set_start("at", time.strftime("%H:%M", time.localtime(time.time() - 60)), claude=True)   # (a window holding NOW, at any hour)
        n_on = AP.night_due()
        with AP._state_edit() as s:
            s["on"] = False
        n_paused = AP.night_due()
        with AP._state_edit() as s:
            s["on"] = True
        AP.todo = lambda: []
        AP._thumbs_waiting = lambda: True
        n_th = AP.night_due()
        AP._thumbs_waiting = thumbs0
        with AP._state_edit() as s:
            s["last"] = {"at": time.time(), "msg": "night shift: Claude started by itself - \"check my thumbnails\" (...)"}
        n_line = AP.night_due()
    finally:
        AP.todo, AP._thumbs_waiting = todo0, thumbs0
    ok(n_off[0] is None and n_on[0] == "make my autopilot videos", "night shift off: nothing starts; on: a video for the console -> "
                                                                   "\"make my autopilot videos\"")
    ok(n_paused[0] is None and "paused" in n_paused[1], "C5: Autopilot paused / off - the night shift starts nothing")
    ok(n_th[0] == "check my thumbnails" and n_line[0] is None,
       "C4: the thumbnail check starts only when a batch waits for Claude (apthumbs) - never because the status line's text names it")
    fake = os.path.join(TMP, "fakeclaude.cmd" if os.name == "nt" else "fakeclaude.sh")
    args_f = os.path.join(TMP, "night_args.txt")
    if os.name == "nt":
        open(fake, "w").write(f'@echo %* >> "{args_f}"\r\n@echo OK\r\n')
    else:
        open(fake, "w").write(f'#!/bin/sh\necho "$@" >> "{args_f}"\necho OK\n'); os.chmod(fake, 0o755)
    from studio import netproxy as NP
    env0, exe0 = NP.ENV_FILE, HL.exe
    NP.ENV_FILE = os.path.join(TMP, "night.env")
    open(NP.ENV_FILE, "w").write("ELEVENLABS_API_KEY=not-a-real-key\nYTA_PROXIES=http://proxy.invalid:8080\n")
    os.environ["ELEVENLABS_API_KEY"] = "not-a-real-key"
    todo1 = AP.todo
    try:
        HL.exe = lambda: fake
        AP.todo = lambda: vid
        env_ = AP._night_env()
        line = AP.night_start("make my autopilot videos", "a video waits for the Claude console")
        for _ in range(150):
            if os.path.exists(args_f) and "make my autopilot videos" in open(args_f, errors="replace").read() and AP.night_running() is None:
                break
            time.sleep(.1)
    finally:
        HL.exe, NP.ENV_FILE, AP.todo = exe0, env0, todo1
        os.environ.pop("ELEVENLABS_API_KEY", None)
    got = open(args_f, encoding="utf-8", errors="replace").read() if os.path.exists(args_f) else ""
    nj = json.load(open(AP.NIGHT_J, encoding="utf-8"))
    ok("make my autopilot videos" in got and "--allowedTools" in got and "Bash(.venv/Scripts/python.exe -m studio.:*)" in got
       and "Write(projects/**)" in got and "--disallowedTools" in got and "Edit(studio/autoupdate.py)" in got
       and "acceptEdits" not in got and "autoupdate.py:*" not in got.split("--disallowedTools")[0]
       and "started by itself" in line and nj["jobs"]["make my autopilot videos"]["tries"] == 1 and nj.get("runs") == ["r1"],
       "C16: the night run gets only the studio's own scoped rules (its python commands, writes in projects / scripts / styles / "
       "library), the protected files refused, no acceptEdits; its job counted, the video ids it took recorded (C12)")
    ok("ELEVENLABS_API_KEY" not in env_ and "YTA_PROXIES" not in env_ and "ANTHROPIC_API_KEY" not in env_ and "PATH" in {k.upper() for k in env_},
       "C16: none of the studio's .env keys (nor an API key) reach the unattended run")
    deny_ = got.split("--disallowedTools")[-1]
    cmdline = subprocess.list2cmdline([r"C:\Users\someone\AppData\Roaming\npm\claude.cmd", "-p", "make my autopilot videos", "--allowedTools",
                                       *AP.night_allow(), "--disallowedTools", *AP.night_deny(), "--append-system-prompt", AP.NIGHT_SYS])
    ok("Bash(git pull:*)" in deny_ and "Bash(python -m pip:*)" in deny_ and "Bash(python studio/autoupdate.py:*)" in deny_
       and "Bash(gh auth login:*)" in deny_ and not any(w in x for x in AP.night_allow() for w in AP.NIGHT_REVOKE) and len(cmdline) < 8000,
       f"C16: the member's standing rules for an update, git pull, pip, a login are REFUSED by name (Claude Code loads settings.json "
       f"itself - leaving them out was not enough); the whole command {len(cmdline)} chars (npm's claude.cmd: cmd.exe stops at 8191)")
    ok(nj.get("pid") is None and nj.get("exit") == 0 and "night shift" in open(AP.NIGHT_LOG, encoding="utf-8").read(),
       "C1: the run's end is written at once (pid cleared, its exit code) - the dead pid never stays in night.json")
    keep_pid = os.getpid()                             # (alive, but it started a minute before the record says: another program's)
    json.dump(dict(nj, pid=keep_pid, at=(AP._proc_started(keep_pid) or time.time() - 3600) + 60, prompt="make my autopilot videos"),
              open(AP.NIGHT_J, "w"))
    ok(AP.night_running() is None and json.load(open(AP.NIGHT_J, encoding="utf-8")).get("pid") is None
       and AP.night_stop() == "night shift: no Claude run is going",
       "C1: a pid the PC gave to ANOTHER process (started long before the record) is never the night run - cleared, never killed")
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    try:
        AP._NIGHT_P[sleeper.pid] = sleeper
        json.dump(dict(json.load(open(AP.NIGHT_J, encoding="utf-8")), pid=sleeper.pid, at=time.time(), prompt="make my autopilot videos",
                       runs=["r1"]), open(AP.NIGHT_J, "w"))
        running = AP.night_running()
        mk, mk2, card = AP.night_making("r1"), AP.night_making("r2"), AP.night_card()
        AP.set_start(claude=False)
        sleeper.wait(20)
        stopped = sleeper.poll() is not None
    finally:
        if sleeper.poll() is None:
            sleeper.kill()
    nj = json.load(open(AP.NIGHT_J, encoding="utf-8"))
    ok(mk and mk2 is None and card and card["prompt"] == "make my autopilot videos",
       "C12: while the night run works, the video ids it took say \"Claude's night shift is making it\" (night_making) and the page "
       "gets its card - another video never does")
    ok(running and stopped and nj.get("pid") is None and nj.get("killed") and "turned the night shift off" in str(nj.get("stop_why")),
       "C5 / C12: turning the night shift off stops the run that is going (its verified process tree) and logs why")
    AP.set_start(claude=True)
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    try:
        AP._NIGHT_P[sleeper.pid] = sleeper
        json.dump(dict(nj, pid=sleeper.pid, at=time.time(), prompt="make my autopilot videos"), open(AP.NIGHT_J, "w"))
        with AP._state_edit() as s:
            s["on"] = True
        AP.set_on(False)
        sleeper.wait(20)
        off_stops = sleeper.poll() is not None
    finally:
        if sleeper.poll() is None:
            sleeper.kill()
        with AP._state_edit() as s:
            s["on"] = True
    ok(off_stops, "C5: turning Autopilot off stops the night run too")
    max0 = AP.NIGHT_MAX
    AP.NIGHT_MAX = 2
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    try:
        AP._NIGHT_P[sleeper.pid] = sleeper
        json.dump(dict(nj, pid=sleeper.pid, at=time.time(), prompt="check my thumbnails"), open(AP.NIGHT_J, "w"))
        import threading
        threading.Thread(target=AP._night_watch, args=(sleeper,), daemon=True).start()
        sleeper.wait(30)
        time.sleep(.5)
        dog = sleeper.poll() is not None
    finally:
        AP.NIGHT_MAX = max0
        if sleeper.poll() is None:
            sleeper.kill()
    nj = json.load(open(AP.NIGHT_J, encoding="utf-8"))
    ok(dog and nj.get("killed") and nj["jobs"].get("check my thumbnails", {}).get("killed"),
       "C12: the watchdog thread stops a run past NIGHT_MAX by itself (no tick needed) and marks its job stopped")
    todo2 = AP.todo
    try:
        AP.todo = lambda: vid
        nj = json.load(open(AP.NIGHT_J, encoding="utf-8"))
        wk = AP.window_key(AP.start_rule())
        nj["jobs"] = {"make my autopilot videos": {"window": wk, "tries": AP.NIGHT_TRIES, "exit": 1}}
        json.dump(nj, open(AP.NIGHT_J, "w"))
        c3 = AP.night_due()
        nj["jobs"] = {"make my autopilot videos": {"window": wk, "tries": 1, "killed": True}}
        json.dump(nj, open(AP.NIGHT_J, "w"))
        c3b = AP.night_due()
        nj["jobs"] = {"make my autopilot videos": {"window": "2000-01-01", "tries": 9, "killed": True}}
        json.dump(nj, open(AP.NIGHT_J, "w"))
        c3c = AP.night_due()
        nj["probe"] = {"at": time.time(), "ok": False, "why": "not logged in"}
        json.dump(nj, open(AP.NIGHT_J, "w"))
        c6 = AP.night_due()
        steps = AP.night_step(AP.state())
    finally:
        AP.todo = todo2
    ok(c3[0] is None and "ran 2 time(s) in this window" in c3[1] and c3b[0] is None and "was stopped" in c3b[1]
       and c3c[0] == "make my autopilot videos",
       "C3: a job that ran twice in this window - or was stopped - waits for the next window (a new window: it may start again)")
    ok(c6[0] is None and "log in once" in c6[1] and steps and steps[0].startswith("night shift:") and "log in once" in steps[0],
       "C6: Claude Code that did not answer its test prompt: no start for 6 h, ONE plain line on the status line")
    bad = os.path.join(TMP, "deadclaude.cmd" if os.name == "nt" else "deadclaude.sh")
    open(bad, "w").write("@exit /b 1\r\n" if os.name == "nt" else "#!/bin/sh\nexit 1\n")
    if os.name != "nt":
        os.chmod(bad, 0o755)
    exe1 = HL.exe
    try:
        HL.exe = lambda: bad
        ln = AP.night_start("make my autopilot videos", "x")
    finally:
        HL.exe = exe1
    ok("did not answer" in ln and json.load(open(AP.NIGHT_J, encoding="utf-8"))["probe"]["ok"] is False and AP.night_running() is None,
       "C6: a fresh test prompt of that very command before each start - it fails: nothing started, the probe recorded")
    nj = json.load(open(AP.NIGHT_J, encoding="utf-8"))
    nj.pop("probe", None)
    nj["jobs"] = {}
    json.dump(nj, open(AP.NIGHT_J, "w"))

    section("SWAP TEST")
    t0 = time.time()
    rows = [{"id": "vLow", "title": "Old Title", "short": False, "ts": t0 - 2 * 86400, "age_d": 0.3, "x24": None, "vs_normal": 0.4},
            {"id": "vRec", "title": "Recovered", "short": False, "ts": t0 - 3 * 86400, "age_d": 3.0, "x24": 0.4, "vs_normal": 1.4},
            {"id": "vNew", "title": "Too new", "short": False, "ts": t0 - 0.4 * 86400, "age_d": 0.4, "x24": None, "vs_normal": 0.1},
            {"id": "vShort", "title": "A Short", "short": True, "ts": t0 - 2 * 86400, "age_d": 2.0, "x24": None, "vs_normal": 0.2}]
    tr = {"fetched": t0, "videos": {"vLow": {"id": "vLow"}, "vRec": {"id": "vRec"}}}
    AP.set_start(swap=True)
    os.environ["YTA_SWAP"] = "0"
    ok(AP.swap_due({"rows": rows}, tr) == [] and "not released yet" in AP.start_words(),
       "C14: the member's setting alone changes nothing while the release switch is off (YTA_SWAP=0 on this PC)")
    from studio import flags as FL_REL
    ok(FL_REL.SWAP_DEFAULT is True, "the release (2026-11-27): the swap test's switch ships ON - the member's setting and a yes per video decide")
    os.environ.pop("YTA_SWAP", None)
    ok("not released yet" not in AP.start_words() and AP.swap_on(), "  ...so the member's own setting turns it on")
    os.environ["YTA_SWAP"] = "1"
    try:
        AP.set_start(swap=False)
        ok(AP.swap_due({"rows": rows}, tr) == [], "swap test off: nothing is ever changed")
        AP.set_start(swap=True)
        due = AP.swap_due({"rows": rows}, tr)
        ok([d["id"] for d in due] == ["vLow"] and due[0]["x"] == 0.4 and due[0]["age_d"] == 2.0 and not due[0]["yes"],
           "on: only the long-form upload 1-4 days old BY THE CLOCK (C8: its stale age_d said 0.3) under 0.6x its normal - the "
           "recovered one (x24 0.4 but 1.4x its normal now) never (C9)")
        ok(AP.swap_due({"rows": rows}, dict(tr, fetched=t0 - 3 * AP.track_every())) == [],
           "C8: the tracker's last read older than 2x its rhythm - no swap")
        json.dump({"fetched": time.time(), "videos": {"vLow": {"id": "vLow", "title": "Old Title", "snaps": [[t0 - 26 * 3600, 100],
                   [t0 - 2 * 3600, 160], [t0 - 60, 172]]}}}, open(AP._cf("track.json"), "w"))
        rep0, sd0 = AP.report, AP.swap_due
        AP.report = lambda *a, **k: {"rows": rows}
        AP.swap_due = lambda *a, **k: [{"id": "vLow", "title": "Old Title", "x": 0.4, "age_d": 2.0, "run": None, "alt_titles": ["Variant B"],
                                        "yes": False}]
        try:
            sw = AP.swaps()
            t_ = AP.todo()
            AP.swap_yes("vLow")
            AP.swap_due = lambda *a, **k: [{"id": "vLow", "title": "Old Title", "x": 0.4, "age_d": 2.0, "run": None, "alt_titles": ["Variant B"],
                                            "yes": True}]
            sw2 = AP.swaps()
            todo3 = AP.todo
            AP.todo = lambda: []
            n_sw = AP.night_due()
            AP.todo = todo3
            s = AP.swap_done("vLow", "A Better Title", True, os.path.join(TMP, "first_thumb.jpg"))
        finally:
            AP.report, AP.swap_due = rep0, sd0
        v = AP.track_data()["videos"]["vLow"]
        ok(sw and "ASK THE MEMBER FIRST" in sw[0]["how"] and "swap vLow yes" in sw[0]["how"] and not any(x.get("kind") == "swap" for x in t_)
           and sw2 and "Variant B" in sw2[0]["how"] and "swap vLow done" in sw2[0]["how"] and v.get("swap_yes"),
           "C14 / C7: the swap is on its own list (never in todo()) and asks the member for THAT video first; their yes -> the steps")
        ok(n_sw[0] is None, "C7: a due swap never starts a night run (no browser path is approved for it)")
        ok(s["new_title"] == "A Better Title" and s["views"] == 172 and s["views_t"] == t0 - 60 and s["x_before"] == 0.4
           and s["old_thumb"].endswith("first_thumb.jpg") and v["title"] == "A Better Title",
           "C10 / C15: swap_done keeps the snapshot's OWN time, the lift over normal before it and the first thumbnail's file")
        H = 3600.0
        cv = [{"h": 24.0, "med": 100}, {"h": 48.0, "med": 150}, {"h": 72.0, "med": 180}, {"h": 96.0, "med": 200}]
        curve0 = AP.curve
        AP.curve = lambda tr=None, short=False: cv
        try:
            def judged(after_views):
                tr2 = AP.track_data()
                v2 = tr2["videos"]["vLow"]
                v2["swaps"][0].update(at=t0 - 24 * H, views_t=t0 - 24 * H, views=110, age_h=48.0)
                v2["snaps"] = [[t0 - 48 * H, 60], [t0 - 24 * H, 110], [t0 - 60, after_views]]
                return AP.swap_results(tr2)[0]
            good, bad_, flat = judged(150), judged(115), None
            tr3 = AP.track_data()
            tr3["videos"]["vLow"]["swaps"][0].update(at=t0 - 24 * H, views_t=t0 - 24 * H, views=60, age_h=48.0)
            tr3["videos"]["vLow"]["snaps"] = [[t0 - 48 * H, 60], [t0 - 24 * H, 60], [t0 - 60, 90]]
            flat = AP.swap_results(tr3)[0]
        finally:
            AP.curve = curve0
        ok(good["verdict"].startswith("better") and bad_["verdict"].startswith("no better") and "swap vLow revert" in bad_["verdict"]
           and "too few views" in flat["verdict"] and "next variant" not in bad_["verdict"],
           f"C15 / C10: judged against the channel's normal curve at the same ages (before {good['before']:.2f}x vs after "
           f"{good['after']:.2f}x of normal), 'no better' = `swap <id> revert`, nothing before = 'too few views to compare'")
        rv = AP.swap_revert("vLow")
        ok("Old Title" in rv["steps"] and "first_thumb.jpg" in rv["steps"] and AP.track_data()["videos"]["vLow"]["title"] == "Old Title",
           "C15: `swap <id> revert` - the steps put the first title + thumbnail back")
    finally:
        os.environ.pop("YTA_SWAP", None)
    AP.set_start("now", claude=False, swap=False)

    section("NIGHT DOCS / PAGE")
    st_src = read("studio", "autopilot.py")
    html = read("app", "static", "autopilot.html")
    langs = {f[:-5]: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f), encoding="utf-8"))
             for f in os.listdir(os.path.join(ROOT, "app", "static", "i18n")) if f.endswith(".json")}
    ok('"todo": len([x for x in todo() if not x.get("night")]), "swaps": len(swaps()), "night": night_card(),' in st_src
       and 'tn("autopilot.alert.swap",V.swaps)' in html and 't("autopilot.alert.night"' in html
       and all(all(k in d for k in ("autopilot.alert.night", "autopilot.alert.swap.one", "autopilot.alert.swap.other")) for d in langs.values())
       and len(langs) == 7,
       "C13 / C12: the page counts videos only, the swaps on their own line, the night shift's run says it is working (7 languages)")
    sk = read(".claude", "skills", "autopilot-night", "SKILL.md")
    yp = read(".claude", "skills", "youtube-post", "SKILL.md")
    cm = read("CLAUDE.md")
    ok('"start my videos at midnight" (start time), "work on my videos while I sleep" (night shift)' in cm
       and "a start time alone never turns on the night shift" in sk and "night stop" in sk and "swap <id> yes" in sk
       and "refused by name: the updater, git pull" in sk
       and "Change a title / thumbnail" in yp and "never in a night-shift run" in yp and "local.adspower.net" not in yp,
       "C17 / C11 / C16: CLAUDE.md names the start time and the night shift apart; the autopilot-night skill (a start time alone never "
       "turns it on, `night stop`, the per-video yes); youtube-post's swap step - never in a night run, no AdsPower API call (held)")


def test_review_1127():
    """the stack review of the replay (2026-11-27): the licence rules, the run's token, the window, the end time, the skills' sizes"""
    section("THE REVIEW (2026-11-27)")
    import inspect
    deny = AP.night_deny()
    probe = ["python yta_license.py check", ".venv\\Scripts\\python.exe yta_license.py check", ".venv/Scripts/python.exe yta_license.py check",
             "python yta_license.py checkin", "python3 yta_license.py device"]

    def denies(rule, cmd):
        m = re.fullmatch(r"(?:Bash|PowerShell)\((.*):\*\)", rule)
        return bool(m) and cmd.startswith(m.group(1))
    ok(not any(denies(r, c) for r in deny for c in probe) and any("yta_license.py install:*)" in r for r in deny),
       "N1: the night run may run `yta_license.py check` (CLAUDE.md's gate) - only installing a licence is refused")
    ok(all(x in deny for x in ("Read(.env)", "Read(yta-license.key)", "Edit(studio/__init__.py)", "Edit(CLAUDE.md)", "Write(licenses/**)")),
       "N7 / N10: its own reads stay off the keys; the protected files CLAUDE.md names are refused by name")
    ok("Read(yta-license.root)" in deny, "  ...and the licence root file too (the member's original licence codes)")
    n0 = AP._night()
    os.environ["YTA_NIGHT_RUN"] = "t1"
    try:
        own = AP._own_night_run({"tok": "t1"}), AP._own_night_run({"tok": "t2"})
    finally:
        os.environ.pop("YTA_NIGHT_RUN", None)
    ok(own == (True, False) and not AP._own_night_run({"tok": "t1"}) and "not _own_night_run(n)" in inspect.getsource(AP.night_making)
       and "YTA_NIGHT_RUN=tok" in inspect.getsource(AP.night_start) and "--append-system-prompt" in inspect.getsource(AP.night_start),
       "N2: the night run carries its own token + system prompt; in that run its videos are never 'taken by the night shift'")
    ok("_own_night_run()" in inspect.getsource(AP.swaps) and "not _own_night_run()" in inspect.getsource(AP.swap_results),
       "  ...and it never lists a swap nor marks a verdict told")
    AP.set_start("now", claude=False)
    r = AP.set_start(claude=True)
    ok(r["when"] == "at" and r["at"] == "00:00" and r["claude"], f"N6: 'while I sleep' with no start time sets the window (midnight) ({r})")
    AP.set_start("at", "14:00")
    AP.set_start("now", claude=False)
    r3 = AP.set_start(claude=True)
    AP.set_start("now", claude=False)
    r4 = AP.set_start(claude=True, until="06:00")
    ok((r3["at"], r3["until"]) == ("00:00", "08:00") and (r4["at"], r4["until"]) == ("00:00", "06:00"),
       f"N6: 'start at 14:00', then 'start now', then 'while I sleep': midnight to 08:00 - the old start time never comes back "
       f"({r3['at']}-{r3['until']}); an --until said with it is kept ({r4['at']}-{r4['until']})")
    AP.set_start("at", "23:00", until="07:00")
    r2 = AP.set_start("at", "07:00")
    ok(r2["until"] != "07:00", f"N8: a new start time without --until resets the end (never a 24-hour window) ({r2.get('at')}-{r2.get('until')})")
    try:
        AP.set_start("at", "05:00", until="05:00")
        same = False
    except SystemExit:
        same = True
    ok(same, "  the end time equal to the start time is refused")
    AP.set_start("at", "07:00")
    try:
        AP.set_start(until="07:00")
        later = False
    except SystemExit:
        later = True
    w7 = AP.start_rule()
    ok(later and (w7["at"], w7["until"]) == ("07:00", "15:00"),
       f"  ...and so is an --until said on its own that equals the start time already set - nothing saved ({w7['at']}-{w7['until']})")
    AP.set_start("now", claude=False)
    ok('_night().get("prompt") != "process my script requests"' in inspect.getsource(AP.set_on), "N9: a pause lets the video's own script run finish")
    ok('"unverified"' in inspect.getsource(AP._night_proc) and "stop_req" in inspect.getsource(AP.night_stop)
       and "stop_req" in inspect.getsource(AP.night_step), "N3: a live run whose start is unknown is never cleared; the studio stops it")
    ok("darwin" in inspect.getsource(AP._proc_started) and "caffeinate" in inspect.getsource(AP._keep_awake),
       "  a Mac reads a process's start time and keeps the PC awake")
    import threading
    import types

    class _Caff:   # (caffeinate's stand-in: no process is ever started here)
        stopped = False

        def poll(self):
            return 0 if self.stopped else None

        def terminate(self):
            self.stopped = True
    os0, sys0, hold0, caff0 = AP.os, AP.sys, set(AP._CAFF_HOLD), dict(AP._CAFF)
    c1, c2, held, gate = _Caff(), _Caff(), threading.Event(), threading.Event()

    def step_holds():   # a step keeps the PC awake - its thread is still alive when the next step, in another thread, lets go
        AP._keep_awake(True, "step")
        held.set()
        gate.wait(10)
    try:
        AP.os, AP.sys = types.SimpleNamespace(name="posix"), types.SimpleNamespace(platform="darwin")   # (a Mac, on any PC)
        AP._CAFF_HOLD.clear()
        AP._CAFF["p"] = c1
        t1 = threading.Thread(target=step_holds, daemon=True)
        t1.start()
        held.wait(10)
        t2 = threading.Thread(target=AP._keep_awake, args=(False, "step"))
        t2.start()
        t2.join(10)
        gate.set()
        t1.join(10)
        step_freed = c1.stopped and "p" not in AP._CAFF and not AP._CAFF_HOLD
        AP._CAFF["p"] = c2
        AP._keep_awake(True, ("night", 1))
        AP._keep_awake(True, "step")
        AP._keep_awake(False, "step")
        night_holds = not c2.stopped and AP._CAFF_HOLD == {("night", 1)}
        AP._keep_awake(False, ("night", 1))
        night_freed = c2.stopped and not AP._CAFF_HOLD
    finally:
        gate.set()
        AP.os, AP.sys = os0, sys0
        AP._CAFF_HOLD.clear()
        AP._CAFF_HOLD.update(hold0)
        AP._CAFF.clear()
        AP._CAFF.update(caff0)
    ok(step_freed and night_holds and night_freed,
       "  ...held per caller, never per thread: the next step, in another thread, lets go of a step's hold (every step runs in a "
       "new thread - caffeinate never stopped); a night run's watchdog keeps its own hold")
    ok("window_key(sr" in inspect.getsource(AP._quota) and "_waits_window()" in inspect.getsource(AP.loop if hasattr(AP, "loop") else AP),
       "N5 / N4: a window across midnight counts per window; the PC stays awake until the window's video starts")
    AP.set_start("at", "00:00")
    q0, w0 = AP._quota, AP.in_window
    try:
        AP._quota = lambda st: (0, None)   # (the night's video started: a 00:00-08:00 window counts by calendar day)
        AP.in_window = lambda r, now=None: False
        out_w = AP._waits_window()
        AP.in_window = lambda r, now=None: True
        in_done = AP._waits_window()
        AP._quota = lambda st: (1, None)
        in_wait = AP._waits_window()
    finally:
        AP._quota, AP.in_window = q0, w0
    AP.set_start("now", claude=False)
    ok(out_w and not in_done and in_wait,
       "N4: outside the window the PC is kept awake for the next one (a midnight start's day count stayed 0 all evening: it slept "
       "through every other night); inside it until the window's video starts, then it may sleep")
    yp = read(".claude", "skills", "youtube-post", "SKILL.md")
    sk = read(".claude", "skills", "autopilot-night", "SKILL.md")
    ok(len(yp) < 19_900 and "the autopilot-night skill's steps" in yp and "Studio -> Content -> the video -> Details" in sk
       and "installing a licence" in sk and "web search" in sk and "can still read them" in sk and "except .env" not in sk,
       f"N0: youtube-post under the compaction cut ({len(yp):,}); the swap steps live in the autopilot-night skill; its honest words")
    ok("does not print LICENSE OK" in AP.NIGHT_SYS and "licence step is the member's" not in AP.NIGHT_SYS,
       "the night run's own prompt: an update is the member's (it carries on); a licence check without LICENSE OK stops it - "
       "CLAUDE.md's gate, never 'carry on'")
    wn = next(e for e in json.loads(read("library", "whatsnew.json")) if e["id"] == "2026-11-27-autopilot-at-your-time")
    ok("web search and web pages" in wn["items"][1] and "never updates" not in wn["items"][1]
       and "a pause still lets it write the script" in wn["items"][1],
       "What's new says what the night run does: web pages too, no 'never updates' (its licence check may start the update), a "
       "pause still lets it write the script of the video being made")
    with open(AP.NIGHT_J, "w", encoding="utf-8") as fh:
        json.dump(n0, fh)


def main():
    try:
        test_next()
        test_studio()
        test_switches()
        test_page()
        test_docs()
        test_picks()
        test_next_line()
        test_bell()
        test_nopost()
        test_loop_start()
        test_night_shift()
        test_review_1127()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
