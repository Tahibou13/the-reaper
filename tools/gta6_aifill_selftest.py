"""AI-FIRST GTA 6 GAMEPLAY (V5.1, 2026-11-17 - the owner: "yes" to Claude filling every gameplay shot by itself): the member's ONE
switch "Use other creators' clips (credited)" (studio/gtacue.py member_consent / set_member_consent / opt_state "member"), the fill
(studio/gtafill.py: the clip memory first, then the exact moment in other creators' public videos - cuefind -, looked at, credited,
cue-bound), its takes, place's cue upgrade, the page pipeline's wait, the page's API and its strip.
  1. consent: unchosen = today's answers; the page's / the console's on = "member" for every video with no choice of its own (the
     notice kept as shown); a video's own off wins; a script's Turn off newer than the on wins for its videos; an off voids every
     OLDER on (a script's consent, a per-clip OK, a video's own on, a placed own_ok entry without own_t) and keeps a newer one; the
     off sweep takes the clips out of exactly the videos that may not use them (a busy one named, a stale render named); `consent
     on` needs --member-said-yes; a link / a take never records it; the capture list ticks a pick only while the switch allows it;
     consent_for follows the switch; an old suite's temp GC.ROOT never reads this PC's switch
  2. the order: the member's own recording / link never searched; the clip memory first (a clip filed for the shot = strong = no
     YouTube); a weak one + cuefind; nothing = "none"; the creator-clip row numbered past every capture id; pack / device rows and
     gen01-04 never; the console's look (picks --look -> pick --take: cue-bound, credited, the box kept); show_block 0c / 0d
  3. Claude's look (headless faked - never a real claude call): Read agents on COPIES of the sheets outside the repo; ok / pass per
     candidate; a hook shot's violent candidate passed; the box kept (16:9); 2 picks for a 3-line shot; the look's violence merged
     into the take's moments; a broken answer asked once more, both broken = the console's look, and the next run with headless
     Claude takes it; the member's pasted links looked at (clean = gameplay ok, else the reason on the row - never removed)
  4a. the takes: the box math (16:9, >= 75 % of the width), YTA_NO_GATE under 3 GB of free RAM (still tagged)
  4b. retire: the member's own recording after a pick retires it - never creator_optout.json; the capture list ticks their own
  5. no double use (20-s buckets, another second of the video is fine), PER_CHANNEL (soft)
  6. resume after a cut run; cleanup (never a hand find); a dead pid = stopped; the lock (queued); --detach / --status
  7. caps: 40 shots a script by itself (the rest "todo"), the run's / the PC's request budget, a block (the memory part goes on), the
     disk, the busy yield
  8. the two clocks (2026-11-17, the owner: "unlock it now that way we can catch bugs instead of waiting the next day"): before the
     tools' gates (11-17 12:00 UTC) PRE_READ / PRE_WIN, no automatic YouTube part, the clip memory 'prelaunch' - as before; the gates
     open, the game not out (11-17 15:00 UTC) an automatic run on the normal budget, the LOOK note on a pre-release upload, 'later' +
     suggest shots left to the pack (the release clock), no re-fill pass, a memory moment filed WITH before_release (its candidate
     says so); after the release (11-18 12:00 UTC - today still 11-18) the +2 h re-fill from 10:00 UTC (fresh = a number), the
     jitter once, 3 tries a day, a moment filed WITHOUT before_release; the GTA 5 list full on either side
  4. place: the picks only on their cue's lines; the cue upgrade (a place-made pack / gap line of a cue that has a pick now) without
     --force, never a hand-cut line
  9a. the API: POST /api/gta6/consent (consent true only), /api/gta6/fill (409 consent, ONE process, queued while one runs), due()
     (the switch, a fill running, a block, before the tools' gates only the GTA 5 rehearsal - once open the GTA 6 list before the
     game is out), the page's start at most once in 10 min (never
     under the update stop), s_fetch's `fill --wait 30`, show_block 0b + step 1, the waiter (returns at once / when the job pauses)
  9b. GET /api/gta6 "ai"; a shot's link: the switch on = no 409 (the switch's OK on the clip), the per-clip OK (own_ok, "again" after
     the off), a page from before (consent true = the script's consent)
  10. the page (node): the strip only while unchosen and not "Not now" (7 days), its button = consent true + lang, Turn off / Turn on ask
     first (never confirm / alert / prompt), the state line, Fill the other N; every new string through t() / th() / tn()
  11. the review's fixes (2026-11-17): every GTA 6 POST route in server.py's WORK / OPEN (Fill my shots refused under the update
     stop, the switch starts no fill there); the auto cap counts only shots that reached an end state; a caption read's bot check
     stops the YouTube part (and due() waits for next_at); the lock's heartbeat; the waiter's launcher (--spawn-only) and why
     (taskkill /T of a waiter, real processes); one moment once in ONE run; no verdict for an unseen candidate; a take error keeps
     its candidate; the clean 4-10 s; retire without a fill run; the member's own gameplay kept by the cue upgrade; capture_view's
     key; the queued waiter returns (+ section 3: a pasted link judged WHOLE - a box = overlay, a partial run = cut); the verifier's:
     the member's link for a shot beats Claude's pick of it once looked at (Replace with my link - before place and after it)
    .venv\\Scripts\\python.exe tools\\gta6_aifill_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
No network (every YouTube / headless call is faked; a connection out fails the run); temp folders only."""
import contextlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="g6aifill_")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "lab")
os.environ["YTA_LIVE_MEMORY_DIR"] = os.path.join(TMP, "live")
for _k in ("YTA_GTA6_TODAY", "YTA_GTA6_NOW"):
    os.environ.pop(_k, None)
from studio import gta6 as G, gtacue as GC, gtalink as GL, scripter as SC   # noqa: E402

NET = []


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost", "", None):
        NET.append(str(host)); raise OSError(f"gta6_aifill_selftest: no network ({host})")
    return _real(self, addr)


socket.socket.connect = _no_net
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)
    else:
        print("  ok ", what[:150])


def section(t):
    print(f"\n== {t}")


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def refused(fn, *a, **k):
    """-> (the SystemExit's text or "", the output)"""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            fn(*a, **k)
    except SystemExit as e:
        return str(e.code if e.code is not None else ""), buf.getvalue()
    return "", buf.getvalue()


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)


def jr(p, d=None):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return d


PJ = lambda slug, *a: os.path.join(TMP, "projects", slug, *a)
MD = ("# T\n## SCRIPT\nThe Vice Beach pier at sunset is where it starts. A police chase down Ocean Drive comes next. Then the swamp "
      "airboat ride through Grassrivers. Finally the neon nightclub on the strip.\n## SHOTS\n"
      "1 | SAYS: The Vice Beach pier | ON SCREEN: the Vice Beach pier at sunset, wide | SOURCE: capture cue01\n"
      "2 | SAYS: A police chase down | ON SCREEN: a police chase down Ocean Drive | SOURCE: capture cue02\n"
      "3 | SAYS: Then the swamp airboat | ON SCREEN: an airboat in the Grassrivers swamp | SOURCE: capture cue03\n"
      "4 | SAYS: Finally the neon nightclub | ON SCREEN: the neon nightclub on the strip at night | SOURCE: capture cue04\n## BEATS\n0|a|b|c\n")


def script(sid, md=MD, title="GTA 6 secrets", created=None, catalog="gta6:secrets"):
    os.makedirs(SC.D("scripts", sid), exist_ok=True)
    jw(SC.D("scripts", sid, "meta.json"), {"title": title, "catalog": catalog, "created": created or time.time(),
                                           "cues": {"captures": 4}})
    open(SC.D("scripts", sid, "script.md"), "w", encoding="utf-8").write(md)


def project(slug, sid=None, **opts):
    jw(PJ(slug, "job.json"), {"title": f"video {slug}", "options": dict({"script_id": sid} if sid else {}, **opts)})


CLIP = os.path.join(TMP, "clip.mp4")
SPAWNS = []
LAUNCHES = []                                            # (the waiter's short-lived launcher, faked: what it was asked to start)
keep = dict(groot=G.ROOT, gp=G.GP_D, state=G.STATE_P, croot=GC.ROOT, find=GC.FIND_D, tag=G.gameplay_tag, blk=G._yt_blocked,
            shots=G.SHOTS_P, media=G.MEDIA_D, pack=G.pack, ldl=GL._download, cwd=os.getcwd())


def add_clip(cue=None, script_=None, creator=None, game=None):
    tmp = os.path.join(TMP, f"in_{time.time_ns()}.mp4")
    shutil.copy(CLIP, tmp)
    return G.gameplay_add(tmp, name=f"{cue or 'clip'}", move=True, game=game, cue=cue, script=script_, creator=creator)


def meta(gid):
    return jr(os.path.join(G.GP_D, str(gid), "meta.json"), {}) or {}


def cr_of(ch="Chan A", checked=True, **kw):
    return dict({"channel": ch, "url": "https://www.youtube.com/watch?v=AAAAAAAAAAA", "title": f"{ch} GTA 6 gameplay", "vid": "AAAAAAAAAAA",
                 "t": 12.0, "via": "find", "site": "youtube", "checked": checked}, **kw)


# ============================================================================================ 1. the member's ONE switch
def s1():
    section("1. consent: the member's ONE switch (unchosen / on / off, the later choice wins, the off sweep)")
    S1, S2 = "1117-c1aaaa", "1117-c2bbbb"
    script(S1, created=time.time() - 100)
    script(S2, created=time.time() - 200)
    for s, sid in (("v1", S1), ("v2", S2), ("v3", S1)):
        project(s, sid)
    ok(GC.consent_p().startswith(TMP) and not os.path.exists(GC.consent_p()),
       "consent_p() follows GC.ROOT at call time: a suite's temp ROOT never reads this PC's real switch")
    ok(GC.member_consent()["on"] is None and GC.opt_state("v1") == (None, S1) and GC.script_mode(S1) is None,
       "unchosen: no record, a video with no choice of its own allows nothing (today's answer)")
    quiet(GC.consent, S2, True)
    ok(GC.opt_state("v2") == ("script", S2) and GC.script_mode(S2) == "script", "unchosen: a script's old consent still counts (no migration)")
    # ---- on from the page
    before = time.time()
    r, out = quiet(GC.set_member_consent, True, via="page", lang="de")
    rec = jr(GC.consent_p(), {})
    ok(r is True and rec.get("on") is True and rec.get("t", 0) >= before - 1 and rec.get("via") == "page" and rec.get("lang") == "de"
       and rec.get("notice_key") == "gta6.ai.notice" and rec.get("notice") and len(rec.get("events") or []) == 1,
       "the page's on: recorded with its time, its language and the notice as shown (+ its event)")
    de_n = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "de.json"), encoding="utf-8"))["gta6.ai.notice"]
    en_n = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))["gta6.ai.notice"]
    ok(rec.get("notice") == de_n and rec.get("notice_lang") == "de" and GC.page_notice("member", "en")["notice"] == en_n == GC.MEMBER_NOTICE,
       "F4: the record keeps the notice exactly as the German page showed it (de.json's gta6.ai.notice); English = MEMBER_NOTICE")
    ok(GC.opt_state("v1") == ("member", S1) and GC.opt_state("v2") == ("member", S2) and GC.script_mode(S1) == "member",
       "on: every GTA video with no choice of its own -> mode 'member'")
    ok(GC.creator_allowed("member", S1, cr_of(), "other-script") and not GC.creator_allowed("member", S1, cr_of(checked=False), S1)
       and not GC.creator_allowed("member", S1, cr_of(retired=time.time()), S1),
       "'member' = any checked creator clip (never an unlooked one, never a retired pick)")
    # ---- a video's own off wins; a script's Turn off newer than the on wins for its videos
    project("v3", S1, creator_gameplay=False)
    ok(GC.opt_state("v3") == (None, S1), "a video's own explicit off beats the switch")
    time.sleep(0.02)
    quiet(GC.consent, S1, False)
    ok(GC.opt_state("v1") == (None, S1) and GC.opt_state("v2") == ("member", S2) and GC.script_mode(S1) is None,
       "a script's Turn off newer than the switch's on wins for that script's videos only")
    time.sleep(0.02)
    quiet(GC.set_member_consent, True, via="page", lang="en")
    ok(GC.opt_state("v1") == ("member", S1) and len(jr(GC.consent_p(), {}).get("events") or []) == 2,
       "...and a later on of the switch wins again (the later choice wins; the events are kept)")
    # ---- the capture list: a checked pick ticks its shot while the switch allows it
    G._CAPV.update(key=None, val=None)
    gp1 = add_clip("cue01", S1, cr_of("Chan A", fill=True))
    gp2 = add_clip("cue02", S1, cr_of("Chan B", retired=time.time()))
    res = G.capture(S1, write_files=False)
    rec_ = {i["cue"]: i["recorded"] for i in res["cues"]}
    ok(rec_.get("cue01") == [gp1] and not rec_.get("cue02"), "capture(): the switch on ticks a checked pick; a retired pick never counts")
    cv = G.capture_view()
    ok(cv and cv["script"] == S1 and cv["consent"] is True and next(c for c in cv["cues"] if c["cue"] == "cue01")["src"] == "find"
       and all("lines" in c for c in cv["cues"]), "capture_view(): consent true (no per-script notice), the pick's chip 'find', rows carry 'lines'")
    # ---- consent_for (console takes) follows the switch
    ok(GC.consent_for(S1) is True and GC.script_consent(S1) is False, "consent_for: the switch on -> True, nothing recorded on the script")
    # ---- the off: voids every OLDER on, keeps a newer one
    gown = add_clip(None, None, cr_of("Chan O", via="link", ok={"t": time.time(), "via": "page", "notice": "x"}))
    project("v4", None)
    jw(PJ("v4", "sources.json"), {"1": {"file": "media/shot_1.mp4", "kind": "video", "creator": True, "own_ok": True, "channel": "Chan O"}})
    project("v5", S2, creator_gameplay=True, creator_gameplay_t=round(time.time(), 3))
    ok(GC.own_clips() and GC.opt_state("v5")[0] == "video", "(before the off: the per-clip OK and the video's own on count)")
    # the off sweep's videos: v6 holds a creator clip (member mode) + a render made with it; v7 is busy; v8's own newer on keeps it
    for s in ("v6", "v7"):
        project(s, S2)
        os.makedirs(PJ(s, "media"), exist_ok=True)
        shutil.copy(CLIP, PJ(s, "media", "shot_1.mp4"))
        jw(PJ(s, "sources.json"), {"1": {"file": "media/shot_1.mp4", "kind": "video", "creator": True, "channel": "Chan B", "kind_was": "image"}})
    os.makedirs(PJ("v6", "out"), exist_ok=True)
    time.sleep(0.05)
    shutil.copy(CLIP, PJ("v6", "out", "v6.mp4"))
    time.sleep(0.05)
    from studio import joblock as JL
    keep_gp = JL.guard_plan

    def busy_v7(slug, doing="", allow=()):
        if slug == "v7":
            raise SystemExit(f"[lock] a footage download is ALREADY RUNNING for {slug}")
    JL.guard_plan = busy_v7
    busy, stale = [], []
    try:
        r, out = quiet(GC.set_member_consent, False, via="page", lang="en", busy=busy, stale=stale)
    finally:
        JL.guard_plan = keep_gp
    moff = GC.member_off_t()
    ok(r is False and moff and GC.member_consent()["on"] is False and GC.member_consent()["notice"] is None,
       "the off: recorded (no notice needed for an off)")
    ok(GC.opt_state("v2") == (None, S2) and GC.script_mode(S2) is None, "the off voids an OLDER script consent")
    ok(not GC.own_clips() and GC.own_record(False) is None, "...an older per-clip OK (own_clips empty, no 'again' from it)")
    ok(GC.opt_state("v5") == (None, S2), "...an older per-video on (its creator_gameplay_t is older than the off)")
    ok(not GC.own_any("v4") and GC.opt_state("v4") == (None, None), "...and a placed own_ok entry without own_t")
    ok(not any(GC.is_creator_entry(e) for e in (jr(PJ("v6", "sources.json"), {}) or {}).values()) and busy == ["v7"]
       and GC.is_creator_entry((jr(PJ("v7", "sources.json"), {}) or {}).get("1")),
       f"the off sweep: v6's clip taken out, the busy v7 named (its clip comes out once the download is done) ({busy})")
    ok([x["slug"] for x in stale] == ["v6"], f"...the render made with it is named stale ({stale})")
    ok("switch is off" in GC.optin_state("v5") and "switch is off" in GC.optin_state(S2),
       f"optin_state says the switch ({GC.optin_state('v5')[:100]})")
    time.sleep(0.02)
    quiet(GC.optin, "v5", True)
    ok(GC.opt_state("v5")[0] == "video", "a video's own on AFTER the off wins again (the later choice)")
    jw(PJ("v4", "sources.json"), {"1": {"file": "media/shot_1.mp4", "kind": "video", "creator": True, "own_ok": True, "own_t": moff + 5}})
    ok(GC.own_any("v4"), "an own_ok entry whose own_t is newer than the off still counts")
    # consent_for with the switch OFF newer than the script's consent: ask first; --member-said-yes records it anew (it wins)
    quiet(GC.consent, S2, True)                           # (already on before the off: nothing newer recorded? -> anew)
    ok(GC.opt_state("v2") == ("script", S2), "an explicit script consent AFTER the off is recorded anew (newer than the off: it wins)")
    script("1117-c3cccc")
    G.cap_state_set("1117-c3cccc", creator_gameplay=True, consent={"t": moff - 50, "notice": "x", "via": "page"})
    msg, _o = refused(GC.consent_for, "1117-c3cccc")
    ok("turned OFF by the member" in msg and "--member-said-yes" in msg, "consent_for: the switch OFF newer than the script's consent -> ask first")
    r, _o = quiet(GC.consent_for, "1117-c3cccc", True)
    ok(r is True and (GC._on_since("1117-c3cccc") or 0) > moff, "...--member-said-yes records the script's consent anew (newer than the off)")
    # own_record: "again" only from OKs after the last off
    g2 = add_clip(None, None, cr_of("Chan P", via="link", ok={"t": time.time() + 1, "via": "page", "notice": "x"}))
    ok((GC.own_record(False) or {}).get("again") and len(GC.own_clips()) == 1 and GC.own_clips()[0]["id"] == g2,
       "own_record: 'again' only from an OK given after the off")
    # drop_creator_shots(only=): ONE clip out
    project("v9", S1, creator_gameplay=True, creator_gameplay_t=round(time.time(), 3))
    os.makedirs(PJ("v9", "media"), exist_ok=True)
    for k in ("1", "2"):
        shutil.copy(CLIP, PJ("v9", "media", f"shot_{k}.mp4"))
    jw(PJ("v9", "sources.json"), {"1": {"file": "media/shot_1.mp4", "creator": True, "gta6": f"gp_{gp1}:0.15"},
                                   "2": {"file": "media/shot_2.mp4", "creator": True, "gta6": "gp_0101-ffffff:0.15"}})
    got, _o = quiet(GC.drop_creator_shots, "v9", why="x", only=lambda e: str(e.get("gta6") or "").startswith(f"gp_{gp1}:"))
    reg9 = jr(PJ("v9", "sources.json"), {})
    ok(got == ["1"] and list(reg9) == ["2"] and not os.path.exists(PJ("v9", "media", "shot_1.mp4")) and os.path.exists(PJ("v9", "media", "shot_2.mp4")),
       f"drop_creator_shots(only=...): only that clip's shots go ({got})")
    # the CLI: `consent on` only with --member-said-yes; bare = the state, nothing recorded
    mt = os.path.getmtime(GC.consent_p())
    msg, _o = refused(G.main, ["consent", "on"])
    ok("--member-said-yes" in msg and GC.MEMBER_NOTICE[:40] in msg and os.path.getmtime(GC.consent_p()) == mt,
       "consent on without --member-said-yes: refused with the notice, nothing recorded")
    _r, out = quiet(G.main, ["consent"])
    ok("OFF since" in out and os.path.getmtime(GC.consent_p()) == mt, "a bare `consent` only says the state")
    _r, out = quiet(G.main, ["consent", "on", "--member-said-yes"])
    rec = jr(GC.consent_p(), {})
    ok(rec.get("on") is True and rec.get("via") == "console" and rec.get("notice") == GC.MEMBER_NOTICE and GC.MEMBER_NOTICE in out,
       "consent on --member-said-yes: on (via console, MEMBER_NOTICE kept), the notice said once")
    # a link / a take never records the switch
    mt = os.path.getmtime(GC.consent_p())
    rec0 = jr(GC.consent_p(), {})
    calls = {}

    def fake_dl(p, out_, a, b, vet, progress=None):
        info = {"id": p.get("vid") or "x1", "title": "GTA 6 - the pier at sunset", "channel": "Chan L", "duration": 600,
                "upload_date": "20261119", "availability": "public"}
        a2, b2 = vet(info)
        shutil.copy(CLIP, out_)
        calls["dl"] = (a2, b2)
        return {"window": [a2, b2], "title": info["title"], "uploader": info["channel"], "id": info["id"]}
    GL._download = fake_dl
    quiet(GL.link, "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30", "cue03", script=S1, tag=False)
    fd = os.path.join(GC.FIND_D, "pier_gta6")
    os.makedirs(fd, exist_ok=True)
    shutil.copy(CLIP, os.path.join(fd, "AAAAAAAAAAA_0.mp4"))
    jw(os.path.join(fd, "finds.json"), {"cue": "pier", "game": "gta6", "finds": [
        {"id": "pier-AAAAAAAAAAA-0", "cue": "pier", "game": "gta6", "vid": "AAAAAAAAAAA", "url": "https://www.youtube.com/watch?v=AAAAAAAAAAA",
         "title": "GTA 6 pier gameplay", "channel": "Chan F", "window": [0.0, 2.0], "named_at": 1.0, "score": 1.0,
         "file": os.path.relpath(os.path.join(fd, "AAAAAAAAAAA_0.mp4"), TMP).replace(os.sep, "/"), "sheets": []}]})
    gt, _o = quiet(GC.take, "pier-AAAAAAAAAAA-0", "cue01", 0, 1.5, S1, None, tag=False)
    ok(os.path.getmtime(GC.consent_p()) == mt and jr(GC.consent_p(), {}) == rec0 and meta(gt).get("creator", {}).get("checked") is True,
       "a link and a take never record (or change) the switch")
    # show_block 0a
    project("v10", S1)
    open(PJ("v10", "script.md"), "w", encoding="utf-8").write(MD)
    G.pack = lambda: []
    blk = G.show_block("v10")
    ok("0a. OTHER CREATORS' CLIPS" in blk and "ON since" in blk and "ASK the member ONCE" not in blk, "show_block 0a: the switch's state (on)")
    os.remove(GC.consent_p())
    GC._MC.update(k=None, v=None)
    blk = G.show_block("v10")
    ok("NOT CHOSEN" in blk and "ASK the member ONCE" in blk and "consent on --member-said-yes" in blk and GC.MEMBER_NOTICE[:50] in blk,
       "show_block 0a while unchosen: ASK once, the exact commands, never by yourself")


# ============================================================================================ the fill's fakes (YouTube, the memory, the clock)
UNLOCK = GC.unlock_ts()
YT = {"calls": [], "cat": {}, "say": {}, "dl": [], "crash": None, "meta": {}}


class Crash(BaseException):
    """a run cut mid-shot (the PC turned off): nothing in the fill catches it"""


def fake_search(q, n, sp=None, fresh=False):
    YT["calls"].append({"q": q, "n": n, "sp": sp, "fresh": fresh})
    if YT.get("slow"):                                    # (one long YouTube step: the lock's heartbeat test)
        time.sleep(YT["slow"])
    out = []
    for word, ents in YT["cat"].items():
        if word in q.lower():
            out += ents
    return out


def fake_sources(vid):
    words = [(30.0 + i * 0.4, w) for i, w in enumerate(str(YT["say"].get(vid) or "nothing to see").split())]
    ch = next((e["channel"] for es in YT["cat"].values() for e in es if e.get("vid") == vid), f"Chan {vid[:3]}")
    return words, dict({"title": f"GTA 6 {vid}", "channel": ch, "duration": 600, "chapters": [], "heatmap": None,
                        "upload_date": "20261119"}, **YT["meta"].get(vid, {}))


def fake_download(vid, a, b, out):
    if YT["crash"] and YT["crash"](vid):
        raise Crash(vid)
    YT["dl"].append((vid, a, b))
    shutil.copy(CLIP, out)
    return {"window": [a, b]}


def ent(vid, title, ch="Chan A"):
    return {"vid": vid, "title": title, "channel": ch, "duration": 600, "views": 1, "ts": None}


def mdrows(rows):
    """[(sentence, on screen, source)] -> a GTA script with its ## SHOTS block (SAYS = the sentence's first words)"""
    sents = " ".join(s for s, _o, _src in rows)
    shots = "\n".join(f"{k} | SAYS: {' '.join(s.split()[:4])} | ON SCREEN: {o} | SOURCE: {src}" for k, (s, o, src) in enumerate(rows, 1))
    return f"# T\n## SCRIPT\n{sents}\n## SHOTS\n{shots}\n## BEATS\n0|a|b|c\n"


def memclip(key, cid, cue=None, said="", title="GTA 6 day one", rights="client", streamer="LiveChan", game="gta6", watch="w1", rec=(10.0, 40.0)):
    from studio import livememory as LM
    d = LM.mem_d("ideas", key, "clips")
    os.makedirs(d, exist_ok=True)
    shutil.copy(CLIP, os.path.join(d, cid + ".mp4"))
    jw(os.path.join(d, cid + ".json"), {"cid": cid, "idea": key, "streamer": streamer, "login": streamer.lower(), "url": f"https://www.twitch.tv/{streamer.lower()}",
                                        "title": title, "category": "Grand Theft Auto VI" if game == "gta6" else "Grand Theft Auto V",
                                        "wall": "2026-11-18T12:00:00+00:00", "rec": list(rec), "said": said, "tags": [], "cue": cue,
                                        "credit": f"Gameplay: {streamer} (Twitch)", "rights": rights, "game": game, "violence": [],
                                        "watch": watch, "mid": cid.rsplit("_", 1)[-1], "score": 5})
    ij = os.path.join(LM.mem_d("ideas", key), "idea.json")
    if not os.path.exists(ij):
        jw(ij, {"key": key, "title": key.split("-")[0].replace("_", " "), "game": game})


def fill(sid, **kw):
    from studio import gtafill as GF
    return quiet(GF.fill, sid, **kw)


def shots_of(sid, game="gta6"):
    from studio import gtafill as GF
    return GF._g(GF.read(sid), game)["shots"]


def clock(t=None, day=None):
    if t is None:
        os.environ.pop("YTA_GTA6_NOW", None)
    else:
        os.environ["YTA_GTA6_NOW"] = str(t)
    if day is None:
        os.environ.pop("YTA_GTA6_TODAY", None)
    else:
        os.environ["YTA_GTA6_TODAY"] = day


# ============================================================================================ 2. the order per shot
def s2():
    section("2. the order: own recording / own link never searched; the clip memory first (a strong match = no YouTube); cuefind; nothing")
    from studio import gtafill as GF, livememory as LM
    clock(UNLOCK + 30 * 3600)
    quiet(GC.set_member_consent, True, via="page", lang="en")
    SID = "1117-o2aaaa"
    rows = [("The Vice Beach pier glows at sunset.", "the Vice Beach pier at sunset", "capture cue01"),
            ("Police chase a red sports car down Ocean Drive.", "a police chase down Ocean Drive", "capture cue02"),
            ("A flamingo stands in the Leonida swamp.", "a flamingo in the swamp", "capture cue03"),
            ("An airboat races through the Grassrivers swamp at dawn.", "an airboat races through the Grassrivers swamp at dawn", "capture cue04"),
            ("The neon nightclub on the strip opens at midnight.", "the neon nightclub on the strip at midnight", "creator clip (their HUD)"),
            ("Rockstar showed the skyline in the trailer.", "the skyline from the trailer", "pack trailer2:96.13"),
            ("A map shows the whole state.", "a map of Leonida", "device map")]
    script(SID, mdrows(rows), title="Order test", created=time.time() + 50)
    its, res = GF.items(SID, "gta6")
    ok(sorted(its) == ["cue01", "cue02", "cue03", "cue04", "cue05"] and its["cue05"]["what"].startswith("the neon nightclub")
       and not any(c.startswith("gen") for c in its), f"the gameplay shots: the capture rows + the creator-clip row (cue05, numbered past them); "
       f"pack / device rows and gen01-04 never ({sorted(its)})")
    _summ, crow = G.cue_check(mdrows([("The pier at night.", "the pier at night", "capture cue01"),
                                      ("A drone over the bay.", "a drone shot over the bay", "creator clip"),
                                      ("The old lighthouse.", "the old lighthouse on the rocks", "capture")]))
    refs = [(c["n"], c["kind"], c.get("ref"), bool(c.get("creator_hint"))) for c in crow]
    ok(refs == [(1, "capture", "cue01", False), (2, "capture", "cue03", True), (3, "capture", "cue02", False)],
       f"cue_check's second pass: a creator-clip row is numbered PAST every capture id - an old script's bare capture keeps its id ({refs})")
    add_clip("cue01", SID)                                                     # the member's own recording
    add_clip("cue02", SID, cr_of("Chan L", via="link", checked=False))         # a link they pasted (not looked at yet)
    key = "script_" + re.sub(r"[^a-z0-9_]", "", SID.lower())[:40] + "-gta6"
    memclip(key, "w1x_i0001", cue="cue03", said="look at that bird")             # filed for THIS shot by the brain (0.8)
    memclip("swamp_life-gta6", "w2x_i0002", said="the swamp at dawn is wild", watch="w2")   # a weaker word match for cue04
    q4 = GC.cue_query(its["cue04"])
    YT["cat"] = {"airboat": [ent("AIRBOAT0001", "GTA 6 airboat in the Grassrivers swamp at dawn", "Chan A")]}
    YT["say"] = {"AIRBOAT0001": "the airboat races grassrivers swamp dawn right here"}
    YT["calls"].clear()
    mw = LM.match(q4, "gta6", n=3)
    mt = os.path.getmtime(GC.consent_p())
    r, out = fill(SID)
    sh = shots_of(SID)
    qs = [c["q"] for c in YT["calls"]]
    ok(len(qs) == 2 and any("airboat" in q.lower() for q in qs) and any("nightclub" in q.lower() for q in qs),
       f"YouTube searched only for the shots with no own recording / link / strong memory match ({qs})")
    ok("cue01" not in sh and "cue02" not in sh, "the member's own recording and their pasted link: never searched, never touched")
    c3 = [c["id"] for c in sh["cue03"].get("cands") or []]
    ok(c3[:1] == ["m:w1x_i0001"] and sh["cue03"]["state"] == "look_console" and sh["cue03"]["cands"][0]["score"] >= GC.MEM_STRONG,
       f"a clip the brain filed for this shot = a strong memory match: no YouTube search, its candidate waits for the console's look ({c3})")
    c4 = [c["id"] for c in sh["cue04"].get("cands") or []]
    ok(any(x.startswith("y:") for x in c4) and sh["cue04"]["state"] == "look_console"
       and (not mw or mw[0][0] >= GC.MEM_STRONG or any(x == "m:w2x_i0002" for x in c4) or mw[0][0] < GF.MEM_MIN),
       f"a weak memory match + YouTube: both candidates, best first ({c4}, memory {[(round(a, 2), b) for a, b, _n in mw]})")
    ok(sh["cue05"]["state"] == "none" and not sh["cue05"].get("cands"), "nothing clean (after the unlock): 'none'")
    ok(os.path.getmtime(GC.consent_p()) == mt, "a fill never records the switch")
    # the console's look: picks --look -> pick --take (the takes moved up: box + the fill meta in the same write)
    lines = "\n".join(GF.picks_lines(SID, "gta6", look=True))
    y4 = next(x for x in c4 if x.startswith("y:"))
    ok(f"pick {SID} --cue cue04 --take {y4}" in lines and "--pass" in lines and "sheets:" in lines and "OPENS THE VIDEO" in lines,
       "picks --look: every candidate with its sheets + the exact pick / pass commands")
    gid4, _o = quiet(GF.pick, SID, "cue04", take=y4, a=0, b=4, box=[0, 0, 0.8, 1])
    m4 = meta(gid4)
    cr4 = m4.get("creator") or {}
    wh = GC._wh(os.path.join(G.GP_D, gid4, m4.get("file") or "clip.mp4"))
    ok(cr4.get("fill") is True and cr4.get("checked") is True and (cr4.get("look") or {}).get("by") == "console" and m4.get("cue") == "cue04"
       and m4.get("script") == SID and cr4.get("crop") and wh and abs(wh[0] / wh[1] - 16 / 9) < 0.08,
       f"pick --take a find: My gameplay gets it cue-bound (fill true), looked at (console), credited, the box's 16:9 part kept ({cr4.get('crop')}, {wh})")
    sh = shots_of(SID)
    ok(sh["cue04"]["state"] == "pick" and any(k.startswith("yt:AIRBOAT0001:") for k in _gfill_used(SID)),
       "...its shot is a pick, its moment in the used map")
    gid3, _o = quiet(GF.pick, SID, "cue03", take="m:w1x_i0001", a=1, b=5)
    m3 = meta(gid3)
    cr3 = m3.get("creator") or {}
    ok(cr3.get("site") == "twitch" and cr3.get("checked") is True and cr3.get("fill") is True and cr3.get("via") == "live",
       "pick --take a memory clip: livememory.take + gameplay_ok with the fill meta (checked, cue-bound, Twitch credit)")
    for gx in (gid3, gid4):                                                    # (gameplay_tag is faked: its moments by hand)
        jw(os.path.join(G.GP_D, gx, "tags.json"), {"shots": [{"a": 0.15, "b": 3.9, "d": "a moment", "tags": [], "violence": 0}]})
    ids = {s["v"] for s in G.shot_list(True, False)}
    cr_ = G.cue_recordings("gta6", SID)
    ok(f"gp_{gid4}" not in ids and f"gp_{gid3}" not in ids and any(m["v"] == f"gp_{gid4}" for m in cr_.get("cue04", []))
       and any(m["v"] == f"gp_{gid3}" for m in cr_.get("cue03", [])),
       "cue-bound: shot_list (place's free matching, a Short's pool) leaves the picks out, cue_recordings keeps them for their shot")
    res = G.capture(SID, write_files=False)
    ok({i["cue"] for i in res["cues"] if i["recorded"]} >= {"cue01", "cue03", "cue04"}, "the capture list ticks the picks (the switch on)")
    msg, _o = refused(GF.pick, SID, "cue05", take="y:nope", a=0, b=4)
    ok("no candidate" in msg, "pick --take of a candidate the shot does not have: refused")
    # the GTA 6 VIDEO block: 0c lists the picks waiting for the console's look
    project("o2v", SID)
    open(PJ("o2v", "script.md"), "w", encoding="utf-8").write(mdrows(rows))
    G.pack = lambda: []
    _set_state(SID, "cue05", "look_console", cands=[{"id": "y:x", "src": "find"}])
    blk = G.show_block("o2v")
    ok("0c. PICKS WAITING FOR YOUR LOOK" in blk and "picks o2v --look" in blk and "pick o2v --cue N --take" in blk,
       "show_block 0c: the picks waiting for the console's look (picks --look -> pick --take)")
    ok("0d. OTHER CREATORS' CLIPS NOBODY HAS LOOKED AT YET" in blk, "show_block 0d: the pasted links nobody looked at (today's 0b)")
    GLOB["S2"] = SID


GLOB = {}


def _gfill_used(sid, game="gta6"):
    from studio import gtafill as GF
    return GF._g(GF.read(sid), game)["used"]


def _set_state(sid, cue, state, game="gta6", **kv):
    from studio import gtafill as GF
    GF._set(sid, game, cue, state=state, **kv)


# ============================================================================================ 3. Claude's look (headless, faked)
LOOKS = {"calls": [], "verd": {}, "broken": set(), "always_broken": False}


def fake_run_many(jobs, parallel=3, log=print):
    out = {}
    for j in jobs:
        LOOKS.setdefault("prompts", []).append(j["prompt"])
        ids = re.findall(r"^- ((?:y|m|l):\S+?): ", j["prompt"], re.M)
        files = re.findall(r"(\S+\.jpg) \(\d+-\d+ s\)", j["prompt"])
        LOOKS["calls"].append({"name": j["name"], "ids": ids, "files": files, "cwd": j.get("cwd"), "tools": j.get("tools"),
                               "here": all(os.path.isfile(os.path.join(j.get("cwd") or "", f)) for f in files), "par": parallel,
                               "cwd_in_repo": os.path.normcase(os.path.abspath(j.get("cwd") or "")).startswith(os.path.normcase(ROOT))})
        key = tuple(ids)
        if LOOKS["always_broken"] or key in LOOKS["broken"]:
            LOOKS["broken"].discard(key)
            out[j["name"]] = "Sorry - I could not open the pictures."
            continue
        rows = []
        for cid in ids:
            v = next((dict(v) for k, v in LOOKS["verd"].items() if k in cid), {"ok": True, "why": "ok", "from": 0, "to": 4, "box": None, "violence": 0, "fit": 2})
            rows.append(dict(v, id=cid))
        out[j["name"]] = "Here you go:\n```json\n" + json.dumps(rows) + "\n```"
    return out


def s3():
    section("3. Claude's look: ok / pass per candidate, the best by fit, a hook shot with violence passed, the box kept, 2 picks for a "
            "3-line shot, a broken answer asked once more, then the console; the member's pasted links looked at")
    from studio import gtafill as GF, headless as H
    clock(UNLOCK + 30 * 3600)
    quiet(GC.set_member_consent, True, via="page", lang="en")
    keep_h, keep_rm, keep_tag = GF._headless_available, H.run_many, G.gameplay_tag
    GF._headless_available, H.run_many = (lambda: True), fake_run_many

    def tag_fake(gid, say=print):
        jw(os.path.join(G.GP_D, gid, "tags.json"), {"shots": [{"a": 0.15, "b": 3.9, "d": "x", "tags": [], "violence": 0}]})
    G.gameplay_tag = tag_fake
    try:
        SL = "1117-l3aaaa"
        rows = [("The red lighthouse on the bay.", "the red lighthouse on the bay", "capture cue01"),
                ("A seaplane lands on the bay.", "a seaplane landing on the bay", "capture cue02"),
                ("Then the ferris wheel at night.", "the ferris wheel at night", "capture cue03"),
                ("Kids ride the ferris wheel.", "kids on the ferris wheel", "capture cue03"),
                ("The ferris wheel lights up.", "the ferris wheel lights", "capture cue03"),
                ("A street racer drifts downtown.", "a street racer drifting downtown", "capture cue04"),
                ("The old pier at noon.", "the old pier at noon", "capture cue05"),
                ("The arcade at the mall.", "the arcade at the mall", "capture cue06"),
                ("The surf shop on the boardwalk.", "the surf shop on the boardwalk", "capture cue07"),
                ("The volleyball court on the sand.", "the volleyball court on the sand", "capture cue08"),
                ("The radio mast on the ridge.", "the radio mast on the ridge", "capture cue09"),
                ("The car wash downtown.", "the car wash downtown", "capture cue10")]
        script(SL, mdrows(rows))
        YT["cat"] = {"lighthouse": [ent("LIGHTA00001", "GTA 6 red lighthouse bay", "Chan A"), ent("LIGHTB00001", "GTA 6 lighthouse on the bay", "Chan B")],
                     "seaplane": [ent("SEAPLC00001", "GTA 6 seaplane bay", "Chan C"), ent("SEAPLD00001", "GTA 6 seaplane landing", "Chan D")],
                     "ferris": [ent("FERRISE0001", "GTA 6 ferris wheel night", "Chan E"), ent("FERRISH0001", "GTA 6 the ferris wheel at night", "Chan H")],
                     "racer": [ent("RACERF00001", "GTA 6 street racer", "Chan F")],
                     "surf": [ent("SURFG000001", "GTA 6 surf shop boardwalk", "Chan G")]}
        YT["say"] = {"LIGHTA00001": "the red lighthouse on the bay", "LIGHTB00001": "the red lighthouse on the bay",
                     "SEAPLC00001": "a seaplane landing on the bay", "SEAPLD00001": "a seaplane landing on the bay",
                     "FERRISE0001": "the ferris wheel at night", "FERRISH0001": "look the ferris wheel at night",
                     "RACERF00001": "a street racer drifting downtown", "SURFG000001": "the surf shop on the boardwalk"}
        g5 = add_clip("cue05", SL, cr_of("Chan L5", via="link", checked=False))
        g6 = add_clip("cue06", SL, cr_of("Chan L6", via="link", checked=False))
        g8 = add_clip("cue08", SL, cr_of("Chan L8", via="link", checked=False))   # (a streamer's VOD: a facecam in one corner)
        g9 = add_clip("cue09", SL, cr_of("Chan L9", via="link", checked=False))   # (a cut: only a part of it is clean)
        g10 = add_clip("cue10", SL, cr_of("Chan L10", via="link", checked=False))  # (no sheet: nobody can see it)
        for gx in (g5, g6, g8, g9):
            os.makedirs(os.path.join(G.GP_D, gx, "sheets"), exist_ok=True)
            open(os.path.join(G.GP_D, gx, "sheets", "find_1_01.jpg"), "wb").write(bytes([255, 216, 255]))   # (its 1-s sheet: copied for the look)
        LOOKS["verd"] = {"LIGHTA": {"ok": True, "why": "ok", "from": 0, "to": 5, "violence": 1, "fit": 3},
                         "LIGHTB": {"ok": True, "why": "ok", "from": 1, "to": 5, "violence": 0, "fit": 2},
                         "SEAPLC": {"ok": False, "why": "wrong_moment"},
                         "SEAPLD": {"ok": True, "why": "ok", "from": 0, "to": 4, "box": [0, 0, 0.8, 1], "violence": 0, "fit": 3},
                         "RACERF": {"ok": True, "why": "ok", "from": 0, "to": 4, "violence": 1, "fit": 2},
                         "SURFG": {"ok": False, "why": "facecam"}, f"l:{g6}": {"ok": False, "why": "facecam"},
                         f"l:{g5}": {"ok": True, "why": "ok", "from": 0, "to": 5, "box": None, "violence": 0, "fit": 2},   # (all of its 6 s)
                         f"l:{g8}": {"ok": True, "why": "ok", "from": 0, "to": 5, "box": [0, 0, 0.8, 1], "violence": 0, "fit": 2},
                         f"l:{g9}": {"ok": True, "why": "ok", "from": 3, "to": 5, "box": None, "violence": 0, "fit": 2}}
        LOOKS["calls"].clear()
        LOOKS["prompts"] = []
        keep_rm2 = H.run_many
        first = {"done": False}

        def run_many_once_broken(jobs, parallel=3, log=print):
            if not first["done"]:                          # (the batch holding cue04's racer: broken once, asked again)
                first["done"] = True
                for j in jobs:
                    if "RACERF" in j["prompt"]:
                        LOOKS["broken"].add(tuple(re.findall(r"^- ((?:y|m|l):\S+?): ", j["prompt"], re.M)))
            return fake_run_many(jobs, parallel, log)
        H.run_many = run_many_once_broken
        r, out = fill(SL)
        H.run_many = keep_rm2
        sh = shots_of(SL)
        hv = GF.have(SL, "gta6")
        calls = LOOKS["calls"]
        ok(calls and all(c["tools"] == "Read" and c["here"] and not c["cwd_in_repo"] for c in calls) and len(calls[0]["ids"]) >= 1,
           f"the look: headless Read agents on COPIES of the sheets in their own temp folder outside the repo ({len(calls)} agents)")
        ok(any(len(set(c["ids"])) and "RACERF" in " ".join(c["ids"]) for c in calls[1:]) and len([c for c in calls if any("RACERF" in i for i in c["ids"])]) == 2,
           "a broken answer: that batch is asked once more")
        p1 = [_gp_meta_cr(x) for x in hv.get("cue01", {}).get("pick", [])]
        ok(sh["cue01"]["state"] == "pick" and len(p1) == 1 and p1[0].get("channel") == "Chan B"
           and any(r_.get("why") == "violence" for r_ in sh["cue01"].get("rejected") or []),
           f"a hook shot: the candidate with violence is passed (even with the better fit), the clean one taken ({[x.get('channel') for x in p1]})")
        p2 = [x for x in hv.get("cue02", {}).get("pick", [])]
        m2 = meta(p2[0]) if p2 else {}
        ok(sh["cue02"]["state"] == "pick" and (m2.get("creator") or {}).get("channel") == "Chan D" and (m2.get("creator") or {}).get("crop")
           and ((m2.get("creator") or {}).get("look") or {}).get("by") == "headless"
           and any(r_.get("why") == "wrong_moment" for r_ in sh["cue02"].get("rejected") or []),
           "pass / ok per candidate: the wrong moment passed, the clean one taken with its box (its 16:9 part), Claude's look on its meta")
        p3 = hv.get("cue03", {}).get("pick", [])
        ch3 = sorted((meta(x).get("creator") or {}).get("channel") for x in p3)
        ok(len(p3) == 2 and ch3 == ["Chan E", "Chan H"], f"a shot on 3 lines: 2 picks (two clips for its lines instead of stills of one) ({ch3})")
        p4 = hv.get("cue04", {}).get("pick", [])
        tg4 = jr(os.path.join(G.GP_D, p4[0], "tags.json"), {}) if p4 else {}
        ok(p4 and all(int(s_.get("violence") or 0) >= 1 for s_ in tg4.get("shots") or [{}]),
           "the look's violence merged into the take's moments (place keeps it out of the first 7 s)")
        ok(sh["cue07"]["state"] == "none" and (sh["cue07"].get("passed") or {}).get("why") == ["facecam"], "nothing clean: 'none' + why it passed")
        ok((meta(g5).get("creator") or {}).get("checked") is True and (meta(g6).get("creator") or {}).get("checked") is False
           and (sh.get("cue06", {}).get("link_look") or {}).get("why") == "facecam" and os.path.isdir(os.path.join(G.GP_D, g6))
           and ((meta(g5).get("creator") or {}).get("look") or {}).get("whole") is True,
           "the member's pasted links: the clean one looked at (gameplay ok - all of it), the other keeps its reason on the row and is never removed")
        ok((meta(g8).get("creator") or {}).get("checked") is False and (sh.get("cue08", {}).get("link_look") or {}).get("why") == "overlay"
           and (meta(g9).get("creator") or {}).get("checked") is False and (sh.get("cue09", {}).get("link_look") or {}).get("why") == "cut",
           f"a pasted link is used WHOLE: a box (a facecam in a corner) = 'overlay', a clean run shorter than the clip = 'cut' - never "
           f"marked clean, the member decides ({(sh.get('cue08') or {}).get('link_look')}, {(sh.get('cue09') or {}).get('link_look')})")
        ok((meta(g10).get("creator") or {}).get("checked") is False and not (sh.get("cue10") or {}).get("link_look")
           and not any(f"l:{g10}" in c["ids"] for c in calls),
           "a pasted link with no picture: never in a prompt, no verdict - it waits for the console's look (0d)")
        pr = "\n".join(LOOKS.get("prompts") or [])
        ok("used WHOLE (rule 7)" in pr and "7. THE MEMBER'S PASTED LINK" in pr,
           "the look's prompt tells the agent a pasted link is judged whole (rule 7, the link's own line)")
        # every answer broken: asked once more, then those shots wait for the console's look
        SB = "1117-l3bbbb"
        script(SB, mdrows([("The water park slide.", "the water park slide", "capture cue01")]))
        YT["cat"] = {"slide": [ent("SLIDE000001", "GTA 6 water park slide")]}
        YT["say"] = {"SLIDE000001": "the water park slide"}
        LOOKS["always_broken"] = True
        LOOKS["calls"].clear()
        fill(SB)
        LOOKS["always_broken"] = False
        ok(shots_of(SB)["cue01"]["state"] == "look_console" and len(LOOKS["calls"]) == 2, "both answers broken: the console looks (look_console)")
        # headless here now: the shots that waited for the console get the look on the next run
        LOOKS["calls"].clear()
        fill(SB)
        ok(shots_of(SB)["cue01"]["state"] == "pick" and len(LOOKS["calls"]) == 1, "the next run with headless Claude: the waiting shot is looked at and taken")
        GLOB["l3"] = (SL, p2[0] if p2 else None)
    finally:
        GF._headless_available, H.run_many, G.gameplay_tag = keep_h, keep_rm, keep_tag


def _gp_meta_cr(gid):
    return meta(gid).get("creator") or {}


# ============================================================================================ 4b. retire
def s4b():
    section("4b. retire: the member's own recording of a shot after Claude's pick - the pick retired (never drop_creator_shots / "
            "creator_optout.json), the capture list ticks their own")
    from studio import gtafill as GF
    SL, gp = GLOB.get("l3") or (None, None)
    if not SL or not gp:
        ok(False, "section 3's pick is there")
        return
    clock(UNLOCK + 30 * 3600)
    opt0 = sorted(glob_optout())
    own = add_clip("cue02", SL)
    r, out = fill(SL, only=["cue02"])
    cr = _gp_meta_cr(gp)
    ok(cr.get("retired") and sorted(glob_optout()) == opt0, f"the pick is retired, creator_optout.json written nowhere ({cr.get('retired')})")
    res = G.capture(SL, write_files=False)
    rec = {i["cue"]: i["recorded"] for i in res["cues"]}
    ok(rec.get("cue02") == [own] and not any(m.get("v") == f"gp_{gp}" for m in G.cue_recordings("gta6", SL).get("cue02", [])),
       "the capture list ticks the member's own; cue_recordings leaves the retired pick out (place puts their recording on those lines)")


def glob_optout():
    import glob as _g
    return _g.glob(os.path.join(TMP, "projects", "*", GC.OPTOUT_F))


# ============================================================================================ 4a. the takes (box math, the memory path)
def s4a():
    section("4a. the takes: the box (16:9, >= 75 % of the width), fractions -> pixels, the fill meta in the same write; low RAM")
    ok(GC.box_crop([0, 0, 0.8, 1], 1920, 1080) == (0, 108, 1536, 864), f"a box 80 % wide: its 16:9 part, centred ({GC.box_crop([0, 0, 0.8, 1], 1920, 1080)})")
    ok(GC.box_crop([0, 0, 1, 0.8], 1920, 1080) == (192, 0, 1536, 864), "a box 80 % high: its 16:9 part, centred across")
    for bx in ([0, 0, 0.7, 1], [0, 0, 1, 0.5]):
        msg, _o = refused(GC.box_crop, bx, 1920, 1080)
        ok("75 %" in msg, f"a box keeping under 75 % of the width is refused ({bx})")
    # under 3 GB free RAM the fill sets YTA_NO_GATE: the take is still tagged (its cut segments) - cue_recordings can place it
    keep_tag = G.gameplay_tag
    G.gameplay_tag = keep["tag"]
    keep_sig = G._siglip_tags
    os.environ["YTA_NO_GATE"] = "1"
    try:
        g = add_clip("cue09", "1117-ramaaa", cr_of("Chan R", fill=True))
        quiet(G.gameplay_tag, g)
        tg = jr(os.path.join(G.GP_D, g, "tags.json"), {})
        ok(tg.get("shots") and tg.get("by") == "cuts", f"YTA_NO_GATE (low RAM): no model, the take's tags.json still has its moments ({tg.get('by')})")
    finally:
        os.environ.pop("YTA_NO_GATE", None)
        G.gameplay_tag, G._siglip_tags = keep_tag, keep_sig
    from studio import gtafill as GF
    keep_ram = GF._ram_gb
    GF._ram_gb = lambda: 2.0
    try:
        script("1117-ramaaa", mdrows([("A quiet beach in the morning sun.", "a quiet beach in the morning", "capture cue01")]))
        YT["cat"] = {}
        fill("1117-ramaaa")
        ok(os.environ.get("YTA_NO_GATE") == "1", "the fill under 3 GB of free RAM sets YTA_NO_GATE for its own process")
    finally:
        GF._ram_gb = keep_ram
        os.environ.pop("YTA_NO_GATE", None)


# ============================================================================================ 5. no double use
def s5():
    section("5. no double use: one moment once per script (20-s buckets), another second of the video is fine, PER_CHANNEL")
    from studio import gtafill as GF
    clock(UNLOCK + 30 * 3600)
    SID = "1117-d5aaaa"
    rows = [("The lighthouse on the cape at night.", "the lighthouse on the cape at night", "capture cue01"),
            ("Then the lighthouse beam over the cape.", "the lighthouse beam over the cape", "capture cue02")]
    script(SID, mdrows(rows))
    YT["cat"] = {"lighthouse": [ent("LIGHT000001", "GTA 6 lighthouse cape night", "Chan L"), ent("LIGHT000002", "GTA 6 cape lighthouse beam", "Chan M")]}
    YT["say"] = {"LIGHT000001": "the lighthouse on the cape at night beam over the cape", "LIGHT000002": "the lighthouse beam over the cape at night"}
    fill(SID, only=["cue01"])
    c1 = shots_of(SID)["cue01"]["cands"]
    first = next(c for c in c1 if c["id"].startswith("y:"))
    quiet(GF.pick, SID, "cue01", take=first["id"], a=0, b=4)
    fill(SID, only=["cue02"])
    c2 = shots_of(SID)["cue02"].get("cands") or []
    ok(c2 and all(not (c.get("vid") == first.get("vid") and abs(float(c.get("named") or 0) - float(first.get("named") or 0)) < 20) for c in c2),
       f"the 2nd shot wanting the same moment takes its next candidate ({[c['id'] for c in c2]} after {first['id']})")
    g = GF._g(GF.read(SID), "gta6")
    k1 = next(k for k in g["used"] if k.startswith(f"yt:{first['vid']}:"))
    ok(GF._used_by(g, "cue02", k1, float(first["named"])) == "cue01" and GF._used_by(g, "cue02", f"yt:{first['vid']}:99", float(first["named"]) + 45) is None
       and GF._used_by(g, "cue02", f"yt:{first['vid']}:{int(float(first['named']) // 20) + 1}", float(first["named"]) + 12) == "cue01",
       "the used map: the same 20-s bucket (and a neighbouring one within 20 s) is the same moment; >= 20 s away in the video is fine")
    g2 = {"shots": {f"c{k}": {"picks": [{"channel": "Chan A"}]} for k in range(4)}, "used": {}}
    rk = GF._rank([{"id": "y:a", "channel": "Chan A", "score": 1.0}, {"id": "y:b", "channel": "Chan B", "score": 0.6}], g2, SID)
    ok(rk[0]["id"] == "y:b", "the 5th shot from one channel prefers another clean candidate (PER_CHANNEL, soft)")
    rk = GF._rank([{"id": "y:a", "channel": "Chan A", "score": 1.0}], g2, SID)
    ok(rk[0]["id"] == "y:a", "...but takes it when nothing else is there (soft)")


# ============================================================================================ 6. resume
def s6():
    section("6. resume: a run cut in shot 3 -> the next run skips 1-2 and redoes 3; leftovers cleaned; a dead pid = stopped; the lock")
    from studio import gtafill as GF
    clock(UNLOCK + 30 * 3600)
    SID = "1117-r6aaaa"
    rows = [("The red barn on the farm road.", "the red barn on the farm road", "capture cue01"),
            ("A tractor crosses the cornfield.", "a tractor crosses the cornfield", "capture cue02"),
            ("The grain silo towers over the valley.", "the grain silo over the valley", "capture cue03")]
    script(SID, mdrows(rows))
    YT["cat"] = {"barn": [ent("BARN0000001", "GTA 6 red barn farm road")], "tractor": [ent("TRACTOR0001", "GTA 6 tractor cornfield")],
                 "silo": [ent("SILO0000001", "GTA 6 grain silo valley")]}
    YT["say"] = {"BARN0000001": "the red barn on the farm road", "TRACTOR0001": "a tractor crosses the cornfield", "SILO0000001": "the grain silo over the valley"}
    YT["crash"] = lambda vid: vid == "SILO0000001"
    try:
        fill(SID)
        cut = False
    except Crash:
        cut = True
    YT["crash"] = None
    sh = shots_of(SID)
    ok(cut and sh["cue01"]["state"] == "found" and sh["cue02"]["state"] == "found" and sh["cue03"]["state"] == "searching"
       and not os.path.exists(GF.lock_p()), f"a run cut in shot 3: 1-2 found, 3 searching, the lock freed ({[sh[c]['state'] for c in sorted(sh)]})")
    d1 = os.path.join(GC.ROOT, sh["cue01"]["searched"]["dir"])
    stray = os.path.join(d1, "STRAYVIDEO1_5.mp4")
    shutil.copy(CLIP, stray)
    os.utime(stray, (time.time() - 7200, time.time() - 7200))
    hand = os.path.join(GC.FIND_D, "hand_made_gta6")
    os.makedirs(hand, exist_ok=True)
    shutil.copy(CLIP, os.path.join(hand, "HANDHANDHAN_5.mp4"))
    os.utime(os.path.join(hand, "HANDHANDHAN_5.mp4"), (time.time() - 7200, time.time() - 7200))
    YT["calls"].clear()
    fill(SID)
    sh = shots_of(SID)
    qs = [c["q"] for c in YT["calls"]]
    ok(len(qs) == 1 and "silo" in qs[0].lower() and all(sh[c]["state"] == "look_console" for c in ("cue01", "cue02", "cue03")),
       f"the next run: 1-2 go straight to the look (no new search), 3 is searched again ({qs})")
    ok(not os.path.exists(stray) and os.path.exists(os.path.join(hand, "HANDHANDHAN_5.mp4")),
       "cleanup: a window no finds.json names in a fill's cue folder goes; a hand find's folder is never touched")
    # a dead pid: the job reads "stopped"
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    G._job("fill", status="running", pid=p.pid, sid=SID)
    ok(GF.job()["status"] == "stopped", "a 'running' job whose process is gone reads 'stopped'")
    G._job("fill", status="starting", pid=p.pid)
    st = G._st()
    st["fill"]["t"] = time.time() - 120
    G._w(G.STATE_P, st)
    ok(GF.job()["status"] == "stopped", "a 'starting' job older than 60 s whose process is gone reads 'stopped' too")
    # the lock held by another live fill: this one queues its shots and ends
    os.makedirs(os.path.dirname(GF.lock_p()), exist_ok=True)
    open(GF.lock_p(), "w").write(str(os.getpid()))
    try:
        _set_state(SID, "cue03", "none")
        r, out = fill(SID, only=["cue03"])
        ok(r and r[0].get("end") == "queued" and shots_of(SID)["cue03"]["state"] == "queued" and "another fill runs" in out,
           "the lock held by a live fill: the shots are queued for it and this run ends")
        ok(GF.running() == os.getpid(), "running(): the holder's pid")
        os.utime(GF.lock_p(), (time.time() - 3600, time.time() - 3600))
        ok(GF.running() is None, "a lock 10 min without a touch is stale (a reused Windows pid never keeps it)")
    finally:
        try:
            os.remove(GF.lock_p())
        except OSError:
            pass
    # the CLI: --detach = ONE detached process (relaunch's env: utf-8, the module marker; cwd = the repo; its log), --status one line
    SPAWNS.clear()
    _r, out = quiet(G.main, ["fill", SID, "--detach"])
    sp = SPAWNS[-1] if SPAWNS else {}
    a_ = sp.get("args") or []
    ok(a_[1:5] == ["-u", "-m", "studio.gta6", "fill"] and SID in a_ and "--how" in a_ and (sp.get("env") or {}).get("PYTHONIOENCODING") == "utf-8"
       and (sp.get("env") or {}).get("YTA_DETACHED") == "studio.gta6" and sp.get("cwd") == G.ROOT and str(sp.get("log")).endswith("fill.log")
       and GF.job().get("status") == "starting" and "runs on its own now" in out,
       f"fill --detach: one detached run (python -u -m studio.gta6 fill <sid>, utf-8, its marker, cwd = the repo, fill.log) ({a_[1:6]})")
    _r, out = quiet(G.main, ["fill", SID, "--status"])
    ok(out.startswith(f"FILL {SID} (GTA 6): STARTING") and "/3" in out, f"fill --status: one line ({out.strip()[:100]})")


# ============================================================================================ 7. caps + load
def s7():
    section("7. caps + load: 40 shots a script by itself (the rest 'todo'), the request budget, a block, the disk, the busy yield")
    from studio import gtafill as GF, livememory as LM
    clock(UNLOCK + 30 * 3600)
    SID = "1117-c7aaaa"
    rows = [(f"Spot number {k} hides garage {chr(97 + k % 26)}{k}.", f"the hidden garage spot {k} with door {chr(97 + k % 26)}{k}", f"capture cue{k:02d}")
            for k in range(1, 46)]
    script(SID, mdrows(rows))
    YT["cat"] = {}
    YT["calls"].clear()
    _set_state("1117-r6aaaa", "cue03", "none")                       # (section 6's queued shot: the fill would take it next)
    r, out = fill(SID, how="auto")
    sh = shots_of(SID)
    st = [sh.get(f"cue{k:02d}", {}).get("state") for k in range(1, 46)]
    ok(st.count("none") == 40 and st.count("todo") == 5 and GF._g(GF.read(SID), "gta6")["auto"].get("n") == 40,
       f"45 shots by itself: 40 filled (hook first), 5 'todo' past the cap ({st.count('none')} none, {st.count('todo')} todo)")
    ok(len(YT["calls"]) == 40 and GF._budget_shots() == 40, f"...40 searches, the PC's own day count 40 (DAY_SHOTS) ({len(YT['calls'])}, {GF._budget_shots()})")
    # the request budget: a run's REQ_RUN
    SB = "1117-c7bbbb"
    script(SB, mdrows([("The ferris wheel on the boardwalk.", "the ferris wheel on the boardwalk", "capture cue01"),
                       ("The arcade lights flicker.", "the arcade lights on the boardwalk", "capture cue02")]))
    YT["cat"] = {"ferris": [ent("FERRIS00001", "GTA 6 ferris wheel boardwalk")], "arcade": [ent("ARCADE00001", "GTA 6 arcade boardwalk")]}
    YT["say"] = {"FERRIS00001": "the ferris wheel on the boardwalk", "ARCADE00001": "the arcade lights on the boardwalk"}
    keep_r = GF.REQ_RUN
    GF.REQ_RUN = 3
    try:
        r, out = fill(SB)
    finally:
        GF.REQ_RUN = keep_r
    sh = shots_of(SB)
    j = GF.job()
    ok(j.get("status") == "paused" and j.get("code") == "budget" and sh["cue01"]["state"] == "queued" and sh["cue02"]["state"] == "queued",
       f"the run's request budget: the YouTube part stops, the shots stay queued, the job 'paused' 'budget' ({j.get('status')}, {j.get('code')})")
    B = jr(GF.budget_p(), {}) or {}
    now = time.time()
    hour = sum(x["n"] for x in B.get("req") or [] if now - x["t"] < 3600)
    auto = sum(x["n"] for x in B.get("req") or [] if x.get("how") == "auto")
    keep_c = (GF.REQ_HOUR, GF.REQ_HOUR_HOME, GF.DAY_REQ, GF.DAY_CLICK)
    try:
        GF.REQ_HOUR = GF.REQ_HOUR_HOME = hour + 2
        ok(GF._budget_use("page", 2, "read") and not GF._budget_use("page", 1, "search"), "the PC's hour cap (shared by every run: fill_budget.json)")
        GF.REQ_HOUR = GF.REQ_HOUR_HOME = 10 ** 6
        GF.DAY_REQ, GF.DAY_CLICK = auto + 1, 10 ** 5
        ok(not GF._budget_use("auto", 2, "read") and GF._budget_use("page", 2, "read"),
           "DAY_REQ by itself is used up: the background stops, the member's click still has DAY_CLICK")
    finally:
        GF.REQ_HOUR, GF.REQ_HOUR_HOME, GF.DAY_REQ, GF.DAY_CLICK = keep_c
    # a block on the 3rd request: the YouTube part stops, a memory shot is still filled, the job paused 'blocked' with next_at
    SC3 = "1117-c7cccc"
    rows3 = [("The old mill wheel turns slowly.", "the old mill wheel turning", "capture cue01"),
             ("A heron lands on the mill pond.", "a heron on the mill pond", "capture cue02"),
             ("The covered bridge creaks.", "the covered bridge over the creek", "capture cue03")]
    script(SC3, mdrows(rows3))
    k3 = "script_" + re.sub(r"[^a-z0-9_]", "", SC3.lower())[:40] + "-gta6"
    memclip(k3, "w3x_i0003", cue="cue03", said="the bridge", watch="w3")
    YT["cat"] = {"mill": [ent("MILL0000001", "GTA 6 old mill wheel"), ent("MILL0000002", "GTA 6 mill pond heron")]}
    YT["say"] = {"MILL0000001": "the old mill wheel turning", "MILL0000002": "a heron on the mill pond"}
    n_take = [0]
    keep_take = GF._Budget.take

    def take3(self, kind):
        n_take[0] += 1
        if n_take[0] >= 3:
            G._yt_blocked = lambda: "YouTube is blocking this PC"
        return keep_take(self, kind)
    GF._Budget.take = take3
    try:
        r, out = fill(SC3)
    finally:
        GF._Budget.take = keep_take
        G._yt_blocked = lambda: ""
    sh = shots_of(SC3)
    j = GF.job()
    ok(j.get("status") == "paused" and j.get("code") == "blocked" and float(j.get("next_at") or 0) > time.time()
       and sh["cue03"]["state"] == "look_console" and sh["cue02"]["state"] == "queued",
       f"a block on the 3rd request: YouTube stops, the memory shot is still filled, the rest queued, the job 'paused' 'blocked' with next_at "
       f"({j.get('status')}, {j.get('code')}, {[sh[c]['state'] for c in sorted(sh)]})")
    # free disk under FREE_GB: "disk"
    SD = "1117-c7dddd"
    script(SD, mdrows([("The water tower on the hill.", "the water tower on the hill", "capture cue01")]))
    YT["cat"] = {"tower": [ent("TOWER000001", "GTA 6 water tower hill")]}
    YT["say"] = {"TOWER000001": "the water tower on the hill"}
    keep_fg = GF._free_gb
    GF._free_gb = lambda path=None: 3.0
    try:
        fill(SD)
    finally:
        GF._free_gb = keep_fg
    j = GF.job()
    ok(j.get("status") == "paused" and j.get("code") == "disk" and shots_of(SD)["cue01"]["state"] == "queued",
       f"free disk 3 GB (under FREE_GB): no window downloads, the job 'paused' 'disk' ({j.get('code')})")
    # the busy yield: another process downloads (a ytlock mark) -> the YouTube part waits (BUSY_WAIT), then goes on
    SY = "1117-c7eeee"
    script(SY, mdrows([("The drive-in movie screen at dusk.", "the drive-in movie screen at dusk", "capture cue01")]))
    YT["cat"] = {"drive": [ent("DRIVEIN0001", "GTA 6 drive-in movie screen dusk")]}
    YT["say"] = {"DRIVEIN0001": "the drive-in movie screen at dusk"}
    seen = []
    n_b = [0]

    def busy():
        n_b[0] += 1
        seen.append(GF.job().get("code"))
        return "a reference download" if n_b[0] <= 3 else ""
    keep_b, keep_bw, keep_bp = GF._busy, GF.BUSY_WAIT, GF.BUSY_POLL
    GF._busy, GF.BUSY_WAIT, GF.BUSY_POLL = busy, 5, 0.05
    try:
        YT["calls"].clear()
        fill(SY)
    finally:
        GF._busy, GF.BUSY_WAIT, GF.BUSY_POLL = keep_b, keep_bw, keep_bp
    ok("busy" in seen and YT["calls"] and shots_of(SY)["cue01"]["state"] == "look_console",
       f"the busy yield: the job says 'busy' while another download runs, then the YouTube part goes on ({seen[:4]})")


# ============================================================================================ 8. before / after the unlock
def s8():
    section("8. the two clocks: before the tools' gates (2026-11-17 14:45 UTC) a GTA 6 list's small budget, never by itself; once open - "
            "before the release - by itself on the normal budget, no re-fill yet; the RELEASE (11-18 10:00 UTC) keeps 'later', the suggest "
            "shots, the week filter, the LOOK notes and the re-fill passes with fresh searches")
    from studio import gtafill as GF, livememory as LM, nichefinder as NF
    kw_log = []
    keep_cf = GC.cuefind

    def rec_cf(*a, **k):
        kw_log.append(dict(k, n=a[2] if len(a) > 2 else k.get("n"), game=a[1] if len(a) > 1 else k.get("game")))
        return keep_cf(*a, **k)
    GC.cuefind = rec_cf
    keep_mf = G.moments_for
    G.moments_for = lambda q, n=8: [{"id": "trailer2:10.00", "score": 2.0}] if "nightclub" in str(q).lower() else []
    GATES = GC.GATES_TS
    try:
        ok(time.gmtime(GATES)[:5] == (2026, 11, 17, 14, 45) and time.gmtime(UNLOCK)[:5] == (2026, 11, 18, 10, 0),
           f"the two clocks: the tools' gates 2026-11-17 14:45 UTC, the release 2026-11-18 10:00 UTC ({time.gmtime(GATES)[:5]}, "
           f"{time.gmtime(UNLOCK)[:5]})")
        # (3) BEFORE the gates (2026-11-17 12:00 UTC): everything as before them
        clock(GATES - 2.75 * 3600, day="2026-11-17")
        SID = "1117-l8aaaa"
        rows = [("The hidden beach bar serves at noon.", "the hidden beach bar at noon", "capture cue01"),
                ("The neon nightclub on the strip.", "the neon nightclub on the strip", "capture cue02")]
        script(SID, mdrows(rows))
        ok(not GC.gates_open() and not GF.after_unlock() and GF._ctx(SID, "gta6", "auto", None, None, False, print)["yt_ok"] is False,
           "11-17 12:00 UTC (before the gates): closed, the game not out - an automatic run's YouTube part waits (yt_ok false)")
        YT["cat"] = {"beach": [ent("BEACHBAR001", "GTA 6 hidden beach bar")]}
        YT["say"] = {"BEACHBAR001": "nothing about it here at all"}
        kw_log.clear()
        r, out = fill(SID)
        sh = shots_of(SID)
        k6 = [k for k in kw_log if k.get("game") == "gta6"]
        ok(k6 and k6[0]["n"] == GF.PRE_READ and k6[0].get("max_finds") == GF.PRE_WIN and k6[0].get("prelaunch") is True and k6[0].get("sp") is None,
           f"before the gates (GTA 6 list): PRE_READ / PRE_WIN, prelaunch true, no week filter ({k6[:1]})")
        ok(sh["cue01"]["state"] == "later" and sh["cue02"]["state"] == "later" and sh["cue02"].get("why") == "suggest" and "isn't out yet" in out,
           f"...nothing clean = 'later'; a shot an official moment shows is left to the pack ('later', suggest); the plain prelaunch line")
        # the GTA 5 rehearsal: the full fill today
        S5 = "1117-l8bbbb"
        script(S5, mdrows([("The Vinewood sign at sunrise.", "the Vinewood sign at sunrise", "capture cue01")]))
        YT["cat"] = {"vinewood": [ent("VINEWOOD001", "GTA 5 Vinewood sign sunrise")]}
        YT["say"] = {"VINEWOOD001": "the vinewood sign at sunrise"}
        YT["meta"]["VINEWOOD001"] = {"title": "GTA 5 the Vinewood sign at sunrise", "upload_date": "20241001"}
        kw_log.clear()
        fill(S5, game="gta5")
        k5 = kw_log[:1]
        ok(k5 and k5[0]["n"] == GF.N_READ and k5[0].get("max_finds") == GF.N_WIN and shots_of(S5, "gta5")["cue01"]["state"] == "look_console",
           f"the GTA 5 rehearsal list: the full budget (N_READ / N_WIN) before the unlock ({k5})")
        # (1) the GATES OPEN, the game NOT out yet (2026-11-17 15:00 UTC - the owner: "unlock it now that way we can catch bugs")
        clock(GATES + 900, day="2026-11-17")
        SID2 = "1117-l8cccc"
        script(SID2, mdrows(rows + [("The lighthouse beam sweeps the bay.", "the lighthouse beam over the bay at night", "capture cue03")]))
        ok(GC.gates_open() and not GC.unlocked() and not GF.after_unlock() and not GC.launched()
           and GF._ctx(SID2, "gta6", "auto", None, None, False, print)["yt_ok"] is True,
           "11-17 15:00 UTC: the gates open, the game not out (both clocks) - an automatic run's YouTube part runs (yt_ok true)")
        YT["cat"] = {"beach": [ent("BEACHBAR002", "GTA 6 hidden beach bar")]}
        YT["say"] = {"BEACHBAR002": "the hidden beach bar at noon"}
        YT["meta"]["BEACHBAR002"] = {"upload_date": "20261117"}            # (uploaded before the release: the LOOK note)
        kw_log.clear()
        r, out = fill(SID2, how="auto")
        sh2 = shots_of(SID2)
        k6 = [k for k in kw_log if k.get("game") == "gta6"]
        ok(k6 and k6[0]["n"] == GF.N_READ and k6[0].get("max_finds") == GF.N_WIN and k6[0].get("prelaunch") is True and k6[0].get("sp") is None,
           f"the gates open: an automatic GTA 6 run searches on the NORMAL budget (N_READ / N_WIN - never PRE_READ / PRE_WIN); prelaunch "
           f"true and no week filter stay on the release clock ({k6[:1]})")
        c1 = ((sh2.get("cue01") or {}).get("cands") or [{}])[0]
        ok((sh2.get("cue01") or {}).get("state") == "look_console" and "before GTA 6 came out" in str(c1.get("note") or "")
           and "LOOK extra carefully" in str(c1.get("note") or ""),
           f"...a find uploaded before the release keeps its LOOK note ({str(c1.get('note'))[:90]})")
        ok((sh2.get("cue02") or {}).get("state") == "later" and sh2["cue02"].get("why") == "suggest"
           and (sh2.get("cue03") or {}).get("state") == "later",
           f"...the release clock: a shot an official moment shows is left to the pack, nothing clean = 'later' "
           f"({[(c, (sh2.get(c) or {}).get('state')) for c in ('cue01', 'cue02', 'cue03')]})")
        ok(GF.refill_due(GF.read(SID2), "gta6") is None and GF.refill_due(GF.read(SID), "gta6") is None and GF.view().get("out") is False,
           "...no re-fill pass yet (they count from the release, never from the gates); the page's 'out' = the release clock (false)")
        clock(GATES + 3 * 3600, day="2026-11-17")
        ok(GF.refill_due(GF.read(SID), "gta6") is None, "3 h after the gates opened (11-17 17:45 UTC): still no re-fill pass")
        clock(GATES + 900, day="2026-11-17")
        k_pre = "script_" + re.sub(r"[^a-z0-9_]", "", SID2.lower())[:40] + "-gta6"
        memclip(k_pre, "w8pre_i0001", cue="cue01", said="the hidden beach bar", watch="w8")
        np_ = LM.mem_d("ideas", k_pre, "clips", "w8pre_i0001.json")
        jw(np_, dict(jr(np_, {}), before_release=True))                    # (as the brain files it before the release)
        its2, _r2 = GF.items(SID2, "gta6")
        mc = GF.mem_cands(SID2, "gta6", its2["cue01"], {}, GF._g(GF.read(SID2), "gta6"), {"memory"})
        ok(mc and mc[0]["id"] == "m:w8pre_i0001" and mc[0].get("before_release") is True and "LOOK extra carefully" in str(mc[0].get("note"))
           and "LOOK extra carefully" in GF._cand_line(mc[0]),
           f"a clip-memory moment filed before the release: its candidate says before_release + the LOOK note - the look and the review "
           f"list tell it apart ({[(c.get('id'), c.get('before_release')) for c in mc]})")
        shutil.rmtree(LM.mem_d("ideas", k_pre), ignore_errors=True)
        # (2) AFTER the release (2026-11-18 12:00 UTC): the +2 h pass (priority 1-2 only) counted from 10:00 UTC, fresh=REFRESH_S
        # (a number); the jitter drawn once
        G._job("fill_jitter", min=0.0)
        ok(GF._jitter() == 0.0 and GF._jitter() == 0.0, "the jitter: drawn once, kept (state.json fill_jitter)")
        clock(UNLOCK + 2 * 3600 - 60, day="2026-11-18")
        ok(GF.refill_due(GF.read(SID), "gta6") is None, "11-18 11:59 UTC: the +2 h pass is not due yet (it counts from the release, 10:00 UTC)")
        clock(UNLOCK + 2 * 3600, day="2026-11-18")
        ok(not GC.launched() and GF.after_unlock(), "a clock past unlock_ts() while today is still 11-18: launched() False, the fill's clock True")
        ok(GF.refill_due(GF.read(SID), "gta6") == 2, "11-18 12:00 UTC: the +2 h re-fill pass is due")
        YT["calls"].clear()
        kw_log.clear()
        fill(SID)
        k6 = [k for k in kw_log if k.get("game") == "gta6"]
        fr = [c["fresh"] for c in YT["calls"]]
        ok(k6 and k6[0].get("sp") == GC.SP_WEEK and k6[0].get("prelaunch") is False and k6[0]["n"] == GF.REFILL_READ,
           f"after the unlock (today still 11-18): the week filter, prelaunch false, a re-fill reads <= {GF.REFILL_READ} new videos ({k6[:1]})")
        ok(fr and all(isinstance(x, int) and not isinstance(x, bool) and x == GF.REFRESH_S for x in fr),
           f"...each re-fill search is fresh=REFRESH_S - a NUMBER of seconds, never True ({fr})")
        ok(2 in GF._g(GF.read(SID), "gta6")["refill"]["done"] and GF.refill_due(GF.read(SID), "gta6") is None, "...the pass is done once")
        p = os.path.join(TMP, "cache_probe.json")
        jw(p, {"fetched": time.time() - 3600, "entries": [1]})
        ok(NF._cached(p, NF.SEARCH_TTL, GF.REFRESH_S) is None and NF._cached(p, NF.SEARCH_TTL, True) is not None,
           "a 1-h-old search cache is NOT reused with fresh=REFRESH_S (True would reuse it: 'older than 6 h only')")
        # at most 3 tries a day, every 6 h
        now = time.time()
        ok(GF._none_due({"tries": []}) and not GF._none_due({"tries": [now - 3600]}) and GF._none_due({"tries": [now - 7 * 3600]})
           and not GF._none_due({"tries": [now - 20 * 3600, now - 13 * 3600, now - 7 * 3600]}),
           "a shot still 'none': once every 6 h, at most 3 tries a day")
        # the clip memory: GTA 6 moments filed from the GATES (never the member's local date) - before the release tagged
        w = {"game": "gta6", "meta": [{"rec": 0, "title": "GTA 6 day one", "category": "Grand Theft Auto VI"}]}
        ok(LM.game_ok(w, 5, UNLOCK + 600)[0] is True and LM.before_release(UNLOCK + 600) is False,
           "livememory.game_ok: 11-18 12:00 UTC (today still 11-18) a moment after the release = filed, WITHOUT before_release")
        ok(LM.game_ok(w, 5, UNLOCK - 1200)[0] is True and LM.before_release(UNLOCK - 1200) is True and LM.game_ok(w, 5, None)[1] == "early",
           "...a moment from before the release, filed after it = filed WITH before_release; no Twitch time = 'early' (never filed)")
        clock(GATES + 900, day="2026-11-17")
        ok(LM.game_ok(w, 5, GATES + 600)[:2] == (True, "ok") and LM.before_release(GATES + 600) is True
           and LM.before_release(UNLOCK + 600) is True,
           "11-17 15:00 UTC (the gates open, the game not out): a GTA 6 moment is filed - WITH before_release (filed before the release)")
        clock(GATES - 2.75 * 3600, day="2026-11-17")
        ok(LM.game_ok(w, 5, GATES - 3 * 3600)[1] == "prelaunch", "11-17 12:00 UTC (before the gates): 'prelaunch' - nothing filed, as before")
    finally:
        GC.cuefind = keep_cf
        G.moments_for = keep_mf
        clock()


# ============================================================================================ 4. place: the picks on their cue's lines only
def vproject(slug, sid, sents, md):
    """a planned project made from script sid: plan.json (one shot per sentence, ~3 s each), words.json, script.md, job.json"""
    os.makedirs(PJ(slug, "media"), exist_ok=True)
    words, t, shots = [], 0.0, []
    for i, s in enumerate(sents):
        shots.append({"id": i + 1, "start": round(t, 2), "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []})
        for w in s.split():
            words.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)})
            t += 0.4
        t += 0.6
    jw(PJ(slug, "words.json"), {"duration": round(t, 2), "words": words})
    jw(PJ(slug, "plan.json"), {"style": "gta_countdown", "gta6": True, "shots": shots})
    open(PJ(slug, "script.md"), "w", encoding="utf-8").write(md)
    project(slug, sid)


def s4():
    section("4. place: Claude's picks go ONLY on their cue's lines; the cue upgrade replaces a place-made pack / gap entry without --force, "
            "never a hand-cut one")
    clock(UNLOCK + 30 * 3600)
    quiet(GC.set_member_consent, True, via="page", lang="en")
    SU = "1117-p4aaaa"
    sents = ["The Vice Beach pier glows at sunset tonight.", "Look at this hand cut clip right here.",
             "Back to the pier at sunset again.", "A police car sirens past the diner."]
    rows = [(sents[0], "the Vice Beach pier at sunset", "capture cue01"), (sents[1], "the hand cut clip", "capture cue02"),
            (sents[2], "the pier at sunset again", "capture cue01"), (sents[3], "a police car past the diner", "device card")]
    md = mdrows(rows)
    script(SU, md)
    vproject("pu", SU, sents, md)
    for k in ("1", "2", "3"):
        shutil.copy(CLIP, PJ("pu", "media", f"shot_{k}.mp4"))
    jw(PJ("pu", "sources.json"), {
        "1": {"file": "media/shot_1.mp4", "kind": "video", "query": "gta6 pack: the pier at sunset", "gta6": "trailer2:10.00", "platform": "youtube"},
        "2": {"file": "media/shot_2.mp4", "kind": "video", "query": "hand-cut", "platform": "own"},
        "3": {"file": "media/shot_3.mp4", "kind": "video", "query": "gta6 pack: calm", "gta6": "trailer2:20.00", "gap": "calm", "platform": "youtube"}})
    gp1 = add_clip("cue01", SU, cr_of("Chan P", fill=True))
    gp2 = add_clip("cue02", SU, cr_of("Chan Q", fill=True))
    for gx in (gp1, gp2):
        jw(os.path.join(G.GP_D, gx, "tags.json"), {"shots": [{"a": 0.15, "b": 2.9, "d": "a police car past the diner", "tags": ["police", "car", "diner"],
                                                              "violence": 0}, {"a": 3.0, "b": 5.8, "d": "the pier at sunset", "tags": ["pier"], "violence": 0}]})
    G.pack = lambda: []
    picks, out = quiet(G.place, "pu")
    reg = jr(PJ("pu", "sources.json"), {})
    ok(str(reg["1"].get("gta6", "")).startswith(f"gp_{gp1}:") and str(reg["3"].get("gta6", "")).startswith(f"gp_{gp1}:")
       and reg["1"].get("creator") is True and reg["1"].get("credit") == "Gameplay: Chan P (YouTube)" and "their shot's own recording now" in out,
       f"the cue upgrade: the place-made pack / gap lines of cue01 get its pick now - no --force, credited ({reg['1'].get('gta6')}, {reg['3'].get('gta6')})")
    ok(reg["2"].get("query") == "hand-cut" and not reg["2"].get("gta6"), "a hand-cut line is never touched (its cue's pick waits)")
    ok(not str((reg.get("4") or {}).get("gta6") or "").startswith(f"gp_{gp1}") and not str((reg.get("4") or {}).get("gta6") or "").startswith(f"gp_{gp2}"),
       "a pick never goes on another line - even one its tags name (cue-bound: shot_list leaves it out)")
    GLOB["pu"] = (SU, gp1, gp2)


# ============================================================================================ 9a. the API: the switch, Fill my shots, the background start
def s9a():
    section("9a. the API: POST /api/gta6/consent + /api/gta6/fill, the page's background start (due, at most once in 10 min), the waiter")
    from flask import Flask
    from app import gta6_api as GA
    from studio import gtafill as GF
    clock(UNLOCK + 30 * 3600)
    keep_v = GA._view
    GA._view = lambda: {"ok": True}
    fa = Flask("g6aifill")
    fa.register_blueprint(GA.bp)
    cl = fa.test_client()
    try:
        if os.path.exists(GC.consent_p()):
            os.remove(GC.consent_p())
        GC._MC.update(k=None, v=None)
        SN = "1117-a9aaaa"
        script(SN, mdrows([("The marina at golden hour.", "the marina at golden hour", "capture cue01"),
                           ("A jet ski jumps the wake.", "a jet ski jumping the wake", "capture cue02")]), created=time.time() + 5000)
        G._CAPV.update(key=None, val=None)
        for body in ({}, {"on": True}, {"on": True, "consent": "yes"}):
            r = cl.post("/api/gta6/consent", json=body)
            ok(r.status_code == 400 and not os.path.exists(GC.consent_p()), f"POST /api/gta6/consent {body}: 400, nothing recorded")
        SPAWNS.clear()
        r = cl.post("/api/gta6/consent", json={"on": True, "consent": True, "lang": "de"})
        rec = jr(GC.consent_p(), {})
        ok(r.status_code == 200 and rec.get("on") is True and rec.get("via") == "page" and rec.get("lang") == "de"
           and SPAWNS and SN in SPAWNS[-1]["args"] and "page" in SPAWNS[-1]["args"],
           "the strip's button (on + consent true): the switch on, the fill started at once for the page's script")
        G._job("fill", status="done", pid=None, sid=SN)
        from app import jobs as J
        keep_ug = J.UPDATE.get("g")
        J.UPDATE["g"] = {"state": "stopped", "since": time.time() - 3 * 86400, "reason": "conflict"}
        SPAWNS.clear()
        try:
            r = cl.post("/api/gta6/consent", json={"on": True, "consent": True, "lang": "en"})
        finally:
            J.UPDATE["g"] = keep_ug
        ok(r.status_code == 200 and GC.member_consent()["on"] is True and not SPAWNS,
           "under the 48-hour update stop the switch is still recorded (a setting: OPEN) but starts no fill (new YouTube work)")
        # POST /api/gta6/fill: 400 script, 409 consent (the switch off), spawn once; queued when a fill runs
        ok(cl.post("/api/gta6/fill", json={"script": "nope"}).status_code == 400, "POST /api/gta6/fill for no script: 400")
        SPAWNS.clear()
        r = cl.post("/api/gta6/fill", json={"script": SN, "cues": ["cue02"]})
        ok(r.status_code == 200 and len(SPAWNS) == 1 and shots_of(SN)["cue02"]["state"] == "queued", "Fill this shot: queued + ONE detached fill started")
        os.makedirs(os.path.dirname(GF.lock_p()), exist_ok=True)
        open(GF.lock_p(), "w").write(str(os.getpid()))
        try:
            SPAWNS.clear()
            r = cl.post("/api/gta6/fill", json={"script": SN})
            ok(r.status_code == 200 and not SPAWNS and shots_of(SN)["cue01"]["state"] == "queued",
               "Fill my shots while a fill runs: the shots queued for it, no second process")
            ok(GF.due() is None, "due(): never while a fill runs")
        finally:
            os.remove(GF.lock_p())
        busy_s = "a9busy"
        project(busy_s, SN)
        os.makedirs(PJ(busy_s, "media"), exist_ok=True)
        shutil.copy(CLIP, PJ(busy_s, "media", "shot_1.mp4"))
        jw(PJ(busy_s, "sources.json"), {"1": {"file": "media/shot_1.mp4", "creator": True, "channel": "Chan B"}})
        from studio import joblock as JL
        keep_gp = JL.guard_plan

        def busy_g(slug, doing="", allow=()):
            if slug == busy_s:
                raise SystemExit(f"[lock] a footage download is ALREADY RUNNING for {slug}")
        JL.guard_plan = busy_g
        try:
            r = cl.post("/api/gta6/consent", json={"on": False, "lang": "en"})
        finally:
            JL.guard_plan = keep_gp
        b = r.get_json() or {}
        ok(r.status_code == 200 and GC.member_consent()["on"] is False and {"slug": busy_s, "title": f"video {busy_s}"} in (b.get("busy") or [])
           and isinstance(b.get("stale"), list), f"Turn off: recorded; the busy video named ({b.get('busy')})")
        r = cl.post("/api/gta6/fill", json={"script": SN})
        ok(r.status_code == 409 and (r.get_json() or {}).get("code") == "consent", "Fill my shots with the switch off: 409 consent")
        # due(): the switch on, the page's script with open shots, after the unlock -> start; before it: only the GTA 5 rehearsal
        quiet(GC.set_member_consent, True, via="page", lang="en")
        GF._DUE.update(t=0, k=None, v=None)
        G._CAPV.update(key=None, val=None)
        GF._set(SN, "gta6", "cue01", state=None)
        GF._set(SN, "gta6", "cue02", state=None)
        ok(GF.due() is None, "due(): never while a fill is starting (the POST above started one)")
        G._job("fill", status="done", pid=None, sid=SN)
        GF._DUE.update(t=0, k=None, v=None)
        ok(GF.due() == (SN, "gta6"), f"due(): the switch on + the page's script with work now -> start it ({GF.due()})")
        G._job("fill", status="paused", code="blocked", next_at=time.time() + 1800, pid=None, sid=SN)
        GF._DUE.update(t=0, k=None, v=None)
        d_blk = GF.due()
        G._job("fill", status="paused", code="blocked", next_at=time.time() - 60, pid=None, sid=SN)
        GF._DUE.update(t=0, k=None, v=None)
        d_after = GF.due()
        G._job("fill", status="done", code=None, next_at=None, pid=None, sid=SN)
        ok(d_blk is None and d_after == (SN, "gta6"),
           f"due(): never before the next_at of a fill that stopped at a YouTube block (a proxy lane's bot check writes no PC-wide note) "
           f"- after it, again ({d_blk}, {d_after})")
        GF._DUE.update(t=0, k=None, v=None)
        G._yt_blocked = lambda: "YouTube is blocking this PC"
        ok(GF.due() is None, "due(): never while YouTube blocks this PC")
        G._yt_blocked = lambda: ""
        clock(GC.GATES_TS - 2.75 * 3600, day="2026-11-17")
        GF._DUE.update(t=0, k=None, v=None)
        ok(GF.due() is None, "due(): before the tools' gates (11-17 12:00 UTC) a GTA 6 list never starts by itself")
        GF._DUE.update(t=0, k=None, v=None)
        G._CAPV.update(key=None, val=None)
        ok(GF.due("gta5") == (SN, "gta5"), f"due('gta5'): the GTA 5 rehearsal does (the page's Game picker) ({GF.due('gta5')})")
        clock(GC.GATES_TS + 900, day="2026-11-17")
        GF._DUE.update(t=0, k=None, v=None)
        G._CAPV.update(key=None, val=None)
        d_open = GF.due()
        ok(d_open == (SN, "gta6") and not GC.unlocked(),
           f"due(): the gates open, the game not out (11-17 15:00 UTC) - the GTA 6 list starts by itself ({d_open})")
        GF._DUE.update(t=0, k=None, v=None)
        G._CAPV.update(key=None, val=None)
        clock(UNLOCK + 30 * 3600)
        project("a9v", SN)
        open(PJ("a9v", "script.md"), "w", encoding="utf-8").write(open(SC.D("scripts", SN, "script.md"), encoding="utf-8").read()
                                                                  .replace("The marina", "The GTA 6 Vice Beach marina").replace("A jet ski", "A Leonida jet ski"))
        G.pack = lambda: []
        blk = G.show_block("a9v")
        ok("0b. CLAUDE FILLS THE SHOTS" in blk and "fill a9v --detach NOW" in blk and "fill a9v --wait 30, then BEFORE studio.fetch" in blk,
           "the GTA 6 VIDEO block: 0b starts the fill first (--detach), step 1 waits for it (--wait 30) right before place")
        # the page's background start: at most once in 10 min, never under the 48-h update stop
        keep_due, keep_kick = GF.due, GF.kick
        kicks = []
        GF.due, GF.kick = (lambda game=None: (SN, "gta6")), (lambda sid=None, how="page", game=None: kicks.append((sid, how, game)) or {"pid": 1})
        try:
            GA._FILL_BG["t"] = 0
            with fa.test_request_context("/api/gta6"):
                a1, a2 = GA._fill_bg(False), GA._fill_bg(False)
                GA._FILL_BG["t"] = 0
                a3 = GA._fill_bg(True)
            ok(a1 and not a2 and not a3 and kicks == [(SN, "auto", "gta6")],
               "a page view starts the fill by itself (how auto) at most once in 10 min - never under the 48-h update stop")
        finally:
            GF.due, GF.kick = keep_due, keep_kick
        # the page pipeline (app/jobs.py s_fetch): `fill <slug> --wait 30` before place - only with the switch on / the script's own OK
        from app import jobs as J
        keep_j = (J.run_proc, J.stage, J.log)
        calls = []
        J.run_proc = lambda j, args, **kw: calls.append(list(args)) or 0
        J.stage = lambda j, key, status=None, pct=None, detail=None: calls.append(("stage", detail))
        J.log = lambda j, m: calls.append(("log", m))
        try:
            SU = (GLOB.get("pu") or ("1117-p4aaaa",))[0]
            J._gta6_fill({"slug": "pu", "options": {"script_id": SU}}, 0)
            runs = [c for c in calls if isinstance(c, list)]
            ok(bool(runs) and runs[0][2:] == ["-m", "studio.gta6", "fill", "pu", "--wait", "30", "--how", "pipeline"],
               f"s_fetch: the switch on -> python -m studio.gta6 fill <slug> --wait 30 --how pipeline before place ({runs[:1]})")
            ok(any(isinstance(c, tuple) and c[0] == "stage" and "Claude is filling the gameplay shots" in str(c[1]) for c in calls),
               "...its stage detail says so")
            calls.clear()
            quiet(GC.set_member_consent, False, via="page")
            J._gta6_fill({"slug": "pu", "options": {"script_id": SU}}, 0)
            ok(not [c for c in calls if isinstance(c, list)], "...the switch off (and no script OK): no fill step")
            quiet(GC.set_member_consent, True, via="page")
        finally:
            J.run_proc, J.stage, J.log = keep_j
        # the waiter (fill --wait): it never fills in its own process; at once when every shot is in an end state / the job paused
        keep_wp = GF.WAIT_POLL
        GF.WAIT_POLL = 0.05
        try:
            for c in ("cue01", "cue02"):
                GF._set(SN, "gta6", c, state="none")
            SPAWNS.clear()
            t0 = time.time()
            rc, out = quiet(GF.wait, SN, 1, "gta6", "pipeline")
            ok(rc == 0 and not SPAWNS and time.time() - t0 < 5 and "nothing to wait for" in out,
               "fill --wait: every gameplay shot in an end state -> returns at once (no fill started)")
            GF._set(SN, "gta6", "cue02", state="queued")
            G._job("fill", status="paused", code="blocked", sid=SN, pid=None)
            SPAWNS.clear()
            LAUNCHES.clear()

            def paused_soon():
                time.sleep(0.3)
                G._job("fill", status="paused", code="blocked", sid=SN, pid=None)
            th = threading.Thread(target=paused_soon)
            th.start()
            t0 = time.time()
            rc, out = quiet(GF.wait, SN, 1, "gta6", "pipeline")
            th.join()
            ok(rc == 0 and len(SPAWNS) == 1 and "fill" in SPAWNS[0]["args"] and time.time() - t0 < 20,
               f"fill --wait: makes sure a detached fill runs, returns early when the job pauses ({time.time() - t0:.1f} s)")
            ok(LAUNCHES == [(SN, "pipeline", "gta6")],
               f"...on Windows the waiter starts it through the short-lived launcher (--spawn-only): the fill is never the waiter's own "
               f"child, so the page job's cancel (taskkill /T of the waiter) never kills a take ({LAUNCHES})")
        finally:
            GF.WAIT_POLL = keep_wp
    finally:
        GA._view = keep_v


# ============================================================================================ 9b. the page's data + a shot's link through the switch
def s9b():
    section("9b. GET /api/gta6 'ai' (the switch, the job, the counts); a shot's link: the switch on = no 409 (its own OK from the switch), "
            "a per-clip OK, a page from before (consent true = the script's consent)")
    from flask import Flask
    from app import gta6_api as GA
    from studio import gtafill as GF, linkdl
    clock(UNLOCK + 30 * 3600)
    src = open(os.path.join(ROOT, "app", "gta6_api.py"), encoding="utf-8").read()
    ok('"ai": _ai(),' in src and "_fill_bg(stopped)" in src.split("def _view():", 1)[1][:3000], "GET /api/gta6 carries 'ai' and starts the fill by itself (_fill_bg)")
    keep_v, keep_bc = GA._view, linkdl._block_check
    GA._view, linkdl._block_check = (lambda: {"ok": True}), (lambda: None)
    fa = Flask("g6aifill9b")
    fa.register_blueprint(GA.bp)
    cl = fa.test_client()
    try:
        SL = "1117-b9aaaa"
        script(SL, mdrows([("The airport runway at dawn.", "the airport runway at dawn", "capture cue01"),
                           ("A cargo plane lands.", "a cargo plane landing", "capture cue02"),
                           ("The control tower at night.", "the control tower at night", "capture cue03")]), created=time.time() + 9000)
        G._CAPV.update(key=None, val=None)
        quiet(GC.set_member_consent, True, via="page", lang="en")
        GF._VIEW.update(k=None, v=None)
        with fa.test_request_context("/api/gta6"):
            ai = GA._ai() or {}
        ok(ai.get("consent", {}).get("on") is True and ai.get("script") == SL and ai.get("total") == 3 and ai.get("open") == 3
           and ai.get("out") is True and ai.get("allowed") is True and "headless" in ai,
           f"'ai': the switch on, the page's script with its counts (3 shots, 3 open), GTA 6 out (the ONE clock) ({ {k: ai.get(k) for k in ('script', 'done', 'total', 'open')} })")

        def fake_dl(p, out_, a, b, vet, progress=None):
            info = {"id": p.get("vid") or "x1", "title": "GTA 6 - the airport runway at dawn", "channel": "Chan R", "duration": 600,
                    "upload_date": "20261119", "availability": "public"}
            a2, b2 = vet(info)
            shutil.copy(CLIP, out_)
            return {"window": [a2, b2], "title": info["title"], "uploader": info["channel"], "id": info["id"]}
        GL._download = fake_dl

        def wait_job(r):
            jid = (r.get_json() or {}).get("id")
            for _i in range(300):
                s_ = cl.get(f"/api/gta6/gameplay/link/{jid}").get_json() or {}
                if s_.get("status") != "running":
                    break
                time.sleep(0.05)
            for t_ in [t_ for t_ in threading.enumerate() if t_.name.startswith("gta6-link-")]:
                t_.join(30)
            return cl.get(f"/api/gta6/gameplay/link/{jid}").get_json() or {}
        body = {"url": "https://youtu.be/dQw4w9WgXcQ?t=30", "cue": "cue01", "script": SL, "game": "gta6", "lang": "fr"}
        r1 = cl.post("/api/gta6/gameplay/link", json=body)
        s1_ = wait_job(r1)
        okr = (meta(s1_.get("gid")).get("creator") or {}).get("ok") or {}
        ok(r1.status_code == 200 and s1_.get("status") == "done" and okr.get("member") == GC.member_consent()["t"] and not G.cap_state(SL).get("consent"),
           f"the switch on: a shot's link needs no ask (no 409) - its clip carries the switch's OK, no script consent recorded ({okr})")
        quiet(GC.set_member_consent, False, via="page", lang="en")
        r2 = cl.post("/api/gta6/gameplay/link", json=dict(body, cue="cue02", url="https://youtu.be/aBcDeFgHiJk?t=10"))
        ok(r2.status_code == 409 and (r2.get_json() or {}).get("code") == "consent", "the switch off, no OK: 409 consent (the page asks)")
        r3 = cl.post("/api/gta6/gameplay/link", json=dict(body, cue="cue02", url="https://youtu.be/aBcDeFgHiJk?t=10", own_ok=True))
        s3_ = wait_job(r3)
        ok3 = (meta(s3_.get("gid")).get("creator") or {}).get("ok") or {}
        ok(r3.status_code == 200 and s3_.get("status") == "done" and ok3.get("notice_key") == "gta6.glink.notice" and ok3.get("lang") == "fr"
           and not G.cap_state(SL).get("consent"), f"the switch off + the page's OK on the notice (own_ok): the per-clip OK kept on the clip ({ok3.get('notice_key')})")
        r4 = cl.post("/api/gta6/gameplay/link", json=dict(body, cue="cue03", url="https://youtu.be/ZyXwVuTsRqP?t=10"))
        s4_ = wait_job(r4)
        ok4 = (meta(s4_.get("gid")).get("creator") or {}).get("ok") or {}
        ok(r4.status_code == 200 and ok4.get("again"), f"...the next shot's link: the OK on record after the off counts ('again') ({ok4})")
        SO = "1117-b9bbbb"
        script(SO, mdrows([("The old lighthouse.", "the old lighthouse", "capture cue01")]))
        for g_ in [g_ for g_ in G.gameplay_list() if (g_.get("creator") or {}).get("ok")]:
            G.gameplay_remove(g_["id"])                  # (no OK on record now: the old page path below)
        r5 = cl.post("/api/gta6/gameplay/link", json={"url": "https://youtu.be/dQw4w9WgXcQ?t=50", "cue": "cue01", "script": SO, "game": "gta6",
                                                      "consent": True, "lang": "de"})
        wait_job(r5)
        ok(r5.status_code == 200 and (G.cap_state(SO).get("consent") or {}).get("via") == "page",
           "a page from before V5.1 (consent true): the script's consent recorded as before")
    finally:
        GA._view, linkdl._block_check = keep_v, keep_bc
        GL._download = keep["ldl"]


# ============================================================================================ 10. the page's own code (node)
def s10():
    section("10. the page: the strip only while unchosen (its button sends consent true + lang, Not now sends nothing), Turn off asks, "
            "the state line, the pointer, every new string through t() / th() / tn()")
    pg = open(os.path.join(ROOT, "app", "static", "gta6.html"), encoding="utf-8").read()
    fo = pg[pg.find('id="p_footage"'):]
    i_card, i_ask, i_h4, i_cap, i_state, i_list, i_live = (fo.find(x) for x in ('id="glCard"', 'id="aiAsk"', 'data-i18n="gta6.cap.title"',
                                                                                  'id="capBox"', 'id="aiState"', 'id="capList"', 'id="lwGtaCard"'))
    ok(0 <= i_card < i_ask < i_h4 < i_cap < i_state < i_list < i_live, "the strip at the very top of the link card (it keeps its name), the state "
       "line over the list, the Stream Farm card after the card")
    nl_ = pg.split('$("#aiAsk").addEventListener("click"', 1)[-1][:500]
    ok('localStorage.setItem("gta6.ai.later"' in nl_ and "api(" not in nl_.split("aiAsk();});", 1)[0].split('if(b.dataset.ai==="yes")', 1)[-1][60:],
       "Not now: remembered in this browser (7 days), nothing sent")
    new = pg[pg.find("const AI=()=>"):pg.find('$("#capBar").addEventListener("click",async e=>')]
    ok(not re.search(r"(?<![\w$.])(?:confirm|alert|prompt)\(", new) and "await ask(t(\"gta6.ai.off_q\")" in new and "danger:true" in new,
       "never confirm / alert / prompt: Turn off asks with the page's own box (danger)")
    keys = set(re.findall(r"(?:t|th|tn)\(\"(gta6\.(?:ai|foot)\.[a-z_.]+)\"", pg))
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    missing = [k for k in keys if k not in en and f"{k}.other" not in en]
    ok(len(keys) >= 30 and not missing and "prelaunch" not in pg, f"every new string through t() / th() / tn() with its en.json key ({len(keys)} keys, missing {missing})")
    NODE = shutil.which("node")
    if not NODE:
        print("(no node here: the page's own code is not run)")
        return
    hj = os.path.join(TMP, "aipage.js")
    open(hj, "w", encoding="utf-8").write(r"""
"use strict";
const fs = require("fs"), vm = require("vm"), html = fs.readFileSync(process.argv[2], "utf8"), out = [];
function grab(head) { const i = html.indexOf(head);
  for (let k = html.indexOf("{", i + head.length - 1), d = 0; i >= 0 && k < html.length; k++) { if (html[k] === "{") d++; else if (html[k] === "}" && --d === 0) return html.slice(i, k + 1); }
  return ""; }
const line = re => (html.match(re) || [""])[0];
function box(ai, cap, answer, later) {
  const r = {sent: [], asked: [], toasts: [], draws: 0, native: []}, els = {};
  const el = s => els[s] || (els[s] = {value: "", hidden: false, innerHTML: "", dataset: {}, textContent: ""});
  const store = {"gta6.ai.later": later ? String(Date.now()) : "0"};
  const sb = {console, $: el, V: {ai, capture: cap, dates: {launch: "2026-11-19"}},
    t: (k, p) => k, th: (k, p) => k, tn: (k, n) => k + ":" + n, esc: s => String(s), dayShort: s => s,
    I18N: {lang: "de", num: n => String(n), list: a => a.join(", ")},
    localStorage: {getItem: k => store[k] || null, setItem: (k, v) => { store[k] = v; }},
    confirm() { r.native.push("confirm"); return false; }, alert() { r.native.push("alert"); }, prompt() { r.native.push("prompt"); return null; },
    ask: async (q, o) => { r.asked.push([q, o || {}]); return answer; },
    api: async (u, b) => { r.sent.push([u, b]); return {ai, busy: [], stale: []}; },
    toast: m => r.toasts.push(m), draw() { r.draws++; }, listGame: () => "gta6"};
  sb.window = sb; vm.createContext(sb);
  vm.runInContext([line(/const AI=\(\)=>[^\n]*/), line(/const aiOn=\(\)=>[^\n]*/), line(/const aiOff=\(\)=>[^\n]*/), line(/const aiLegacy=\(\)=>[^\n]*/),
    line(/const aiRun=\(\)=>\{[^\n]*/), line(/let AIL=0;[^\n]*/), line(/const AIPZ=\{[^\n]*/), grab("function aiAsk("), grab("function aiState("),
    grab("async function aiSwitch("), grab("async function aiFill(")].join("\n"), sb);
  return {r, sb, el};
}
(async () => {
  const cap = {script: "s1", consent: false};
  let b = box({consent: {on: null}, script: "s1"}, cap, true, false);
  vm.runInContext("aiAsk()", b.sb);
  out.push([b.el("#aiAsk").hidden === false && b.el("#aiAsk").innerHTML.includes('data-ai="yes"') && b.el("#aiAsk").innerHTML.includes("gta6.ai.notice"),
            "unchosen: the strip shows the question, the notice and its button", b.el("#aiAsk").innerHTML.slice(0, 160)]);
  b = box({consent: {on: null}, script: "s1"}, cap, true, true);
  vm.runInContext("aiAsk()", b.sb);
  out.push([b.el("#aiAsk").hidden === true, "Not now in the last 7 days: the strip stays away", ""]);
  b = box({consent: {on: true}, script: "s1"}, cap, true, false);
  vm.runInContext("aiAsk()", b.sb);
  out.push([b.el("#aiAsk").hidden === true, "chosen: no strip any more", ""]);
  b = box({consent: {on: null}, script: "s1"}, cap, true, false);
  await vm.runInContext("aiSwitch(true)", b.sb);
  const s0 = (b.r.sent[0] || [])[1] || {};
  out.push([b.r.sent.length === 1 && b.r.sent[0][0] === "/api/gta6/consent" && s0.on === true && s0.consent === true && s0.lang === "de" && !b.r.asked.length,
            "the strip's button: POST /api/gta6/consent {on, consent: true, lang} - the member's own click, no second box", JSON.stringify(b.r)]);
  b = box({consent: {on: true}, script: "s1"}, cap, false, false);
  await vm.runInContext("aiSwitch(false)", b.sb);
  out.push([b.r.asked.length === 1 && b.r.asked[0][0] === "gta6.ai.off_q" && b.r.asked[0][1].danger === true && !b.r.sent.length && !b.r.native.length,
            "Turn off: the page's own box first (danger) - Cancel sends nothing, never the browser's dialog", JSON.stringify(b.r)]);
  b = box({consent: {on: true}, script: "s1"}, cap, true, false);
  await vm.runInContext("aiSwitch(false)", b.sb);
  out.push([b.r.sent.length === 1 && b.r.sent[0][1].on === false && b.r.sent[0][1].consent === undefined, "...OK: {on: false} sent", JSON.stringify(b.r.sent)]);
  b = box({consent: {on: false}, script: "s1"}, cap, true, false);
  await vm.runInContext("aiSwitch(true,true)", b.sb);
  out.push([b.r.asked.length === 1 && b.r.asked[0][0] === "gta6.ai.notice" && b.r.sent.length === 1 && b.r.sent[0][1].consent === true,
            "Turn on from the off line: the notice first, then consent true", JSON.stringify(b.r)]);
  b = box({consent: {on: true}, script: "s1", total: 31, done: 12, open: 19, left: 2, console: 3, job: {sid: "s1", status: "running", done: 12, total: 31, cue: "cue07", what: "the pier"}},
          cap, true, false);
  vm.runInContext("aiState()", b.sb);
  const st = b.el("#aiState").innerHTML;
  out.push([!b.el("#aiState").hidden && st.includes("gta6.ai.running") && st.includes("gta6.ai.now") && st.includes("gta6.ai.left:2") && st.includes("gta6.ai.console:3")
            && st.includes("make my video"), "the state line: running + now, the shots with nothing clean, the console's look (make my video)", st.slice(0, 200)]);
  b = box({consent: {on: true}, script: "s1", total: 3, done: 1, open: 2, job: {sid: "s1", status: "paused", code: "busy"}}, cap, true, false);
  vm.runInContext("aiState()", b.sb);
  out.push([b.el("#aiState").innerHTML.includes("gta6.ai.paused_busy"), "paused while another video downloads: paused_busy", b.el("#aiState").innerHTML]);
  b = box({consent: {on: true}, script: "s1", total: 2, done: 0, open: 2}, cap, true, false);
  await vm.runInContext("aiFill(true)", b.sb);
  out.push([b.r.sent.length === 1 && b.r.sent[0][0] === "/api/gta6/fill" && b.r.sent[0][1].all === true && b.r.sent[0][1].script === "s1",
            "Fill the other N shots: POST /api/gta6/fill {script, all: true}", JSON.stringify(b.r.sent)]);
  console.log(JSON.stringify(out));
})();
""")
    rn = subprocess.run([NODE, hj, os.path.join(ROOT, "app", "static", "gta6.html")], capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=120)
    try:
        rows = json.loads((rn.stdout.strip().splitlines() or ["[]"])[-1])
    except ValueError:
        rows = []
    ok(rows, f"the node harness ran ({(rn.stderr or rn.stdout)[-300:]})")
    for good, what, detail in rows:
        ok(good, what + ("" if good else f" ({detail[:300]})"))


# ============================================================================================ 11. the review's fixes (2026-11-17)
def tags_of(gid, d="a moment"):
    jw(os.path.join(G.GP_D, gid, "tags.json"), {"shots": [{"a": 0.15, "b": 3.9, "d": d, "tags": [], "violence": 0}]})


def job_reset():
    G._job("fill", status="done", code=None, next_at=None, pid=None, sid=None, cancel=None)


def s11_routes():
    """2: every POST / DELETE route of the GTA 6 page is in exactly one of server.py's WORK / OPEN (the 48-hour update rule lets an
    unknown endpoint through: Fill my shots started new YouTube work in a stopped copy)"""
    import ast
    from flask import Flask
    from app import gta6_api as GA
    src = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    sets = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in ("WORK", "OPEN"):
            sets[node.targets[0].id] = set(ast.literal_eval(node.value))
    fa = Flask("g6aifill11")
    fa.register_blueprint(GA.bp)
    eps = {r.endpoint for r in fa.url_map.iter_rules() if set(r.methods) - {"GET", "HEAD", "OPTIONS"}}
    W, O = sets.get("WORK", set()), sets.get("OPEN", set())
    bad = sorted(e for e in eps if (e in W) == (e in O))
    ok(eps and not bad and "gta6.gta6_fill" in W and "gta6.gta6_consent" in O,
       f"every POST / DELETE route of the GTA 6 page is in exactly ONE of server.py's WORK / OPEN - Fill my shots = WORK (refused "
       f"under the 48-hour update stop), the switch = OPEN ({len(eps)} routes; missing or in both: {bad})")


def s11_auto_cap():
    """3: the day's auto cap counts only the shots this run looked for that reached an end state - never a queued one, never a click"""
    from studio import gtafill as GF
    SA = "1117-x1aaaa"
    script(SA, mdrows([("The pink motel sign flickers.", "the pink motel sign at night", "capture cue01"),
                       ("A seaplane taxis to the dock.", "a seaplane taxiing to the dock", "capture cue02"),
                       ("The golf course at noon.", "the golf course at noon", "capture cue03"),
                       ("The prison yard at dusk.", "the prison yard at dusk", "capture cue04")]))
    key = "script_" + re.sub(r"[^a-z0-9_]", "", SA.lower())[:40] + "-gta6"
    memclip(key, "w5x_i0051", cue="cue01", said="the motel sign", watch="w51")
    memclip(key, "w5x_i0052", cue="cue02", said="the seaplane dock", watch="w52")
    YT["cat"] = {"golf": [ent("GOLF0000001", "GTA 6 golf course noon")], "prison": [ent("PRISON00001", "GTA 6 prison yard dusk")]}
    YT["say"] = {"GOLF0000001": "the golf course at noon", "PRISON00001": "the prison yard at dusk"}
    quiet(GF.request, SA, ["cue01"], False, "gta6", "page")   # (the member's own click on cue01)
    keep_r, keep_h = GF.REQ_RUN, GF._headless_available
    GF.REQ_RUN, GF._headless_available = 1, (lambda: False)   # (one search, then the run's budget is out; the look = the console's)
    n0 = GF._budget_shots()
    try:
        fill(SA, how="auto")
    finally:
        GF.REQ_RUN, GF._headless_available = keep_r, keep_h
    sh = shots_of(SA)
    a = GF._g(GF.read(SA), "gta6")["auto"]
    st = [sh.get(f"cue0{k}", {}).get("state") for k in range(1, 5)]
    ok(st == ["look_console", "look_console", "queued", "queued"] and a.get("n") == 1 and GF._budget_shots() - n0 == 1,
       f"an auto run stopped by the run's budget mid-way: the auto cap counts ONLY the shot that reached an end state - never the "
       f"member's click (cue01), never the 2 shots left queued (states {st}, auto n {a.get('n')}, the PC's count +{GF._budget_shots() - n0})")


def s11_caption_block():
    """4: a caption read that meets the bot check stops the fill's YouTube part for the rest of the run (and notes the block)"""
    from studio import gtafill as GF, nichefinder as NF
    SB = "1117-x1bbbb"
    script(SB, mdrows([("The water tower at dawn.", "the water tower at dawn", "capture cue01"),
                       ("The lumber mill at noon.", "the lumber mill at noon", "capture cue02"),
                       ("The ski lift at dusk.", "the ski lift at dusk", "capture cue03")]))
    YT["cat"] = {"water": [ent("WATERT00001", "GTA 6 water tower dawn")], "lumber": [ent("LUMBER00001", "GTA 6 lumber mill noon")],
                 "ski": [ent("SKILIFT0001", "GTA 6 ski lift dusk")]}
    reads, notes = [], []

    def bot(vid):
        reads.append(vid)
        raise RuntimeError(f"ERROR: [youtube] {vid}: Sign in to confirm you're not a bot. Use --cookies-from-browser")
    keep_src, keep_bl = GC._sources, NF._blocked
    GC._sources = bot
    NF._blocked = lambda why, lane=NF.VIA, kin=True: notes.append(why) or NF.YtBlocked(why)   # (never the real blocked.json)
    YT["calls"].clear()
    try:
        fill(SB)
    finally:
        GC._sources, NF._blocked = keep_src, keep_bl
    j = GF.job()
    sh = shots_of(SB)
    ok(len(reads) == 1 and len(YT["calls"]) == 1 and len(notes) == 1 and "not a bot" in notes[0] and j.get("status") == "paused"
       and j.get("code") == "blocked" and float(j.get("next_at") or 0) > time.time()
       and all(sh[c]["state"] == "queued" for c in ("cue01", "cue02", "cue03")),
       f"a caption read meets the bot check: the YouTube part stops at once (1 search, 1 read - not one more each shot), the block "
       f"noted (blocked.json), the shots queued, the job 'paused' 'blocked' with next_at ({len(YT['calls'])} searches, {len(reads)} reads, "
       f"{len(notes)} note, {j.get('status')} {j.get('code')})")
    job_reset()


def s11_heartbeat():
    """5: the fill lock is touched by a heartbeat thread - one long step never lets it look stale (a second fill would start)"""
    from studio import gtafill as GF
    SH = "1117-x1cccc"
    script(SH, mdrows([("The old observatory dome.", "the old observatory dome", "capture cue01")]))
    YT["cat"] = {"observatory": [ent("OBSERV00001", "GTA 6 observatory dome")]}
    YT["say"] = {"OBSERV00001": "the old observatory dome"}
    keep_ls, keep_lb = GF.LOCK_STALE, getattr(GF, "LOCK_BEAT", 60.0)
    GF.LOCK_STALE, GF.LOCK_BEAT = 1.0, 0.2
    seen = []

    def probe():
        time.sleep(1.5)
        seen.append(GF.running())
    YT["slow"] = 2.4
    th = threading.Thread(target=probe)
    th.start()
    try:
        fill(SH)
    finally:
        YT["slow"] = 0
        th.join()
        GF.LOCK_STALE, GF.LOCK_BEAT = keep_ls, keep_lb
    ok(seen == [os.getpid()] and not os.path.exists(GF.lock_p()),
       f"one YouTube step longer than LOCK_STALE: the lock's heartbeat keeps it held (running() = this fill), freed at the end ({seen})")
    return SH


def s11_launcher(SH):
    """6: the launcher's contract (python -m studio.gta6 fill <sid> --spawn-only: SPAWNED <pid> / QUEUED), and - Windows - why: a
    taskkill /T of the waiter kills its own child, never a process a launcher that has exited started"""
    from studio import gtafill as GF
    from app import jobs as J
    job_reset()
    SPAWNS.clear()
    _r, out = quiet(GF.cli, "fill", [SH, "--how", "pipeline", "--spawn-only"])
    ok(out.strip() == "SPAWNED 424242" and len(SPAWNS) == 1 and GF.job().get("status") == "starting" and GF.job().get("pid") == 424242,
       f"the launcher (--spawn-only): starts the detached fill, says its pid, ends ({out.strip()[:60]})")
    os.makedirs(os.path.dirname(GF.lock_p()), exist_ok=True)
    open(GF.lock_p(), "w").write(str(os.getpid()))
    try:
        SPAWNS.clear()
        _r, out = quiet(GF.cli, "fill", [SH, "--how", "pipeline", "--spawn-only"])
        ok(out.strip() == "QUEUED" and not SPAWNS, "...another fill runs: the launcher queues the shots for it and says so")
    finally:
        os.remove(GF.lock_p())
    job_reset()
    if os.name != "nt":
        return
    # (real processes, stdlib only - never the studio: a waiter starts a sleeper (the fill's stand-in) either as its own child, the
    #  way detach.spawn does - its own process group, out of the job when it may - or through a launcher that exits at once)
    d = os.path.join(TMP, "treekill")
    os.makedirs(d, exist_ok=True)
    spawn_py = ("import subprocess, sys\n"
                "def spawn(path):\n"
                "    kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
                "    try:\n"
                "        return subprocess.Popen([sys.executable, path], creationflags=0x08000000 | 0x00000200 | 0x01000000, **kw)\n"
                "    except OSError:\n"
                "        return subprocess.Popen([sys.executable, path], creationflags=0x08000000 | 0x00000200, **kw)\n")
    files = {"sleeper.py": "import time\ntime.sleep(45)\n",
             "launcher.py": spawn_py + "p = spawn(sys.argv[1])\nprint('SPAWNED', p.pid, flush=True)\n",
             "waiter_launcher.py": ("import subprocess, sys, time\n"
                                    "r = subprocess.run([sys.executable, sys.argv[1], sys.argv[2]], capture_output=True, text=True, "
                                    "stdin=subprocess.DEVNULL, creationflags=0x08000000)\n"
                                    "print(r.stdout.strip(), flush=True)\ntime.sleep(45)\n"),
             "waiter_child.py": spawn_py + "import time\np = spawn(sys.argv[2])\nprint('SPAWNED', p.pid, flush=True)\ntime.sleep(45)\n"}
    for nm, body in files.items():
        open(os.path.join(d, nm), "w", encoding="utf-8").write(body)
    P_ = lambda nm: os.path.join(d, nm)
    alive, pids = {}, {}
    for name in ("launcher", "child"):
        w = subprocess.Popen([sys.executable, P_(f"waiter_{name}.py"), P_("launcher.py"), P_("sleeper.py")], stdout=subprocess.PIPE,
                             stdin=subprocess.DEVNULL, text=True, creationflags=0x08000000)
        pid = None
        try:
            m = re.search(r"SPAWNED (\d+)", w.stdout.readline() or "")
            pid = pids[name] = int(m.group(1)) if m else None
            J.kill_tree(w)                                # (what the page job's cancel does to the waiter: taskkill /F /T)
            w.wait(20)
            time.sleep(0.5)
            alive[name] = bool(pid) and GF._alive(pid)
        finally:
            if pid:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
            if w.poll() is None:
                J.kill_tree(w)
            try:
                w.stdout.close()
            except OSError:
                pass
    ok(all(pids.get(n) for n in ("launcher", "child")) and alive == {"launcher": True, "child": False},
       f"Windows: the page job's cancel (taskkill /F /T of the waiter) kills the waiter's own child - its own process group and a "
       f"job breakaway change nothing - but never what a launcher that has already exited started ({alive}, {pids})")


def s11_clash():
    """7: two shots of ONE run (one look batch) whose candidates show the same moment: the 2nd takes its next candidate"""
    from studio import gtafill as GF
    SC_ = "1117-x1dddd"
    script(SC_, mdrows([("The harbor crane at dawn.", "the harbor crane at dawn", "capture cue01"),
                        ("Then the harbor crane lights up.", "the harbor crane lights", "capture cue02")]))
    YT["cat"] = {"harbor": [ent("HARBORSAME1", "GTA 6 harbor crane dawn lights", "Chan S"), ent("HARBOROTH01", "GTA 6 the harbor crane", "Chan T")]}
    YT["say"] = {"HARBORSAME1": "the harbor crane at dawn lights", "HARBOROTH01": "the harbor crane at dawn lights"}
    LOOKS["verd"] = {"HARBORSAME1": {"ok": True, "why": "ok", "from": 0, "to": 4, "violence": 0, "fit": 3},
                     "HARBOROTH01": {"ok": True, "why": "ok", "from": 0, "to": 4, "violence": 0, "fit": 1}}
    LOOKS["calls"].clear()
    fill(SC_)
    hv = GF.have(SC_, "gta6")
    vids = sorted((meta(x).get("creator") or {}).get("vid") for c in ("cue01", "cue02") for x in hv.get(c, {}).get("pick", []))
    used = GF._g(GF.read(SC_), "gta6")["used"]
    ok(len(LOOKS["calls"]) == 1 and vids == ["HARBOROTH01", "HARBORSAME1"] and len([k for k in used if k.startswith("yt:HARBORSAME1:")]) == 1,
       f"one moment once per script in ONE run: both shots wanted the same second (one look batch) - the used map is read again right "
       f"before each take, the 2nd shot takes its next candidate ({vids}, {len(LOOKS['calls'])} agent)")


def s11_unseen():
    """8: a candidate with no picture is never asked and never taken - it waits for the console"""
    from studio import gtafill as GF
    SN_ = "1117-x1eeee"
    script(SN_, mdrows([("The blimp over the stadium.", "the blimp over the stadium", "capture cue01")]))
    YT["cat"] = {"blimp": [ent("BLIMP000001", "GTA 6 blimp stadium")]}
    YT["say"] = {"BLIMP000001": "the blimp over the stadium"}
    LOOKS["verd"] = {}
    keep_sheet = GC._sheet
    GC._sheet = lambda clip, d, k: []                     # (ffmpeg made no sheet for the window)
    LOOKS["calls"].clear()
    try:
        fill(SN_)
    finally:
        GC._sheet = keep_sheet
    sh = shots_of(SN_)["cue01"]
    ok(not LOOKS["calls"] and sh["state"] == "look_console" and sh.get("cands") and not GF.have(SN_, "gta6").get("cue01", {}).get("pick"),
       f"a candidate with no picture: never in a prompt (no agent), never taken on an answer nobody could give - the console's look "
       f"({sh['state']}, {len(LOOKS['calls'])} agents)")
    return SN_


def s11_take_errors():
    """9: a take that fails for no fault of the candidate keeps it (and its look); its own fault (the box) passes it"""
    from studio import gtafill as GF
    SE = "1117-x1ffff"
    script(SE, mdrows([("The drawbridge opens at noon.", "the drawbridge opening at noon", "capture cue01"),
                       ("The cable car climbs the hill.", "the cable car on the hill", "capture cue02")]))
    YT["cat"] = {"drawbridge": [ent("DRAWBR00001", "GTA 6 drawbridge noon")], "cable": [ent("CABLEC00001", "GTA 6 cable car hill")]}
    YT["say"] = {"DRAWBR00001": "the drawbridge opening at noon", "CABLEC00001": "the cable car on the hill"}
    LOOKS["verd"] = {}
    keep_take = GC.take

    def take_fail(fid, cue, *a, **k):
        if "DRAWBR" in fid:
            raise OSError(28, "No space left on device")
        raise SystemExit(f"--box 0,0,0.8,1: its 16:9 part keeps only 70 % of the frame's width (75 % at least) - not clean")
    GC.take = take_fail
    LOOKS["calls"].clear()
    try:
        fill(SE)
    finally:
        GC.take = keep_take
    sh = shots_of(SE)
    n1 = len(LOOKS["calls"])
    c1 = sh["cue01"]
    ok(c1["state"] == "found" and c1.get("cands") and not c1.get("rejected") and (c1["cands"][0].get("look") or {}).get("ok") is True,
       f"a take that fails for no fault of the candidate (a full disk): kept with its look, the shot 'found' - never passed on as the "
       f"look's 'cut' ({c1['state']}, rejected {c1.get('rejected')})")
    ok(sh["cue02"]["state"] == "none" and [r_.get("why") for r_ in sh["cue02"].get("rejected") or []] == ["overlay"],
       f"...a take refused for the candidate's own box: passed ('overlay') ({sh['cue02'].get('rejected')})")
    fill(SE)
    ok(shots_of(SE)["cue01"]["state"] == "pick" and len(LOOKS["calls"]) == n1,
       f"...the next run takes it with the look it kept (no new agent: {len(LOOKS['calls']) - n1})")
    # the switch turned off while Claude looks: no take; on again -> the next run takes it
    SO = "1117-x1gggg"
    script(SO, mdrows([("The windmill farm at dusk.", "the windmill farm at dusk", "capture cue01")]))
    YT["cat"] = {"windmill": [ent("WINDMILL001", "GTA 6 windmill farm dusk")]}
    YT["say"] = {"WINDMILL001": "the windmill farm at dusk"}
    from studio import headless as H

    def rm_off(jobs, parallel=3, log=print):
        quiet(GC.set_member_consent, False, via="page", lang="en")   # (the member turns the switch off while Claude looks)
        return fake_run_many(jobs, parallel, log)
    H.run_many = rm_off
    try:
        fill(SO)
    finally:
        H.run_many = fake_run_many
    s0 = shots_of(SO)["cue01"]
    ok(s0["state"] == "found" and s0.get("cands") and not s0.get("rejected") and not GF.have(SO, "gta6").get("cue01", {}).get("pick"),
       f"the switch turned off during the look: no take, nothing passed - the candidate kept ({s0['state']}, rejected {s0.get('rejected')})")
    quiet(GC.set_member_consent, True, via="page", lang="en")
    fill(SO)
    ok(shots_of(SO)["cue01"]["state"] == "pick", "...on again: the next run takes it")


def s11_seconds(SN_):
    """10: the clean 4-10 s - the look and the console's pick --take alike"""
    from studio import gtafill as GF
    v = lambda **k: dict({"ok": True, "why": "ok", "violence": 0, "fit": 2}, **k)
    it = {"priority": 2}
    ok(GF._verdict_ok(v(**{"from": 0, "to": 3}), it, {"src": "find"})[:2] == (False, "cut")
       and GF._verdict_ok(v(**{"from": 2, "to": 20}), it, {"src": "find"}) == (True, "ok", 2.0, 12.0, None)
       and GF._verdict_ok(dict(v(**{"from": 2, "to": 20}), _seen=9), it, {"src": "find"})[2:4] == (2.0, 10.0),
       "the look's run: under 4 s = 'cut', over 10 s cut to 10 s, never past the last second its sheets showed")
    cid = (shots_of(SN_)["cue01"].get("cands") or [{}])[0].get("id")
    if not cid:
        ok(False, "section 11's unseen candidate waits for the console's look (pick --take needs it)")
        return
    msg, _o = refused(GF.pick, SN_, "cue01", take=cid, a=0, b=3)
    ok("4-10 s" in msg, f"pick --take of 3 s: refused - the clean 4-10 s ({msg[:80]})")
    gid, out = quiet(GF.pick, SN_, "cue01", take=cid, a=0, b=12)
    lk = (meta(gid).get("creator") or {}).get("look") or {}
    ok(lk.get("from") == 0 and lk.get("to") == 10 and "10 s at most" in out, f"pick --take of 12 s: the take keeps 10 s ({lk.get('from')}-{lk.get('to')})")


def s11_retire_without_run():
    """11: the member's own recording after a pick, every shot already has gameplay (no fill run would come): cue_recordings leaves
    the pick out at once, and fill --wait retires it before its early return"""
    from studio import gtafill as GF
    SR = "1117-x1hhhh"
    script(SR, mdrows([("The ferry terminal at dawn.", "the ferry terminal at dawn", "capture cue01")]))
    gp = add_clip("cue01", SR, cr_of("Chan F1", fill=True))
    tags_of(gp)
    own = add_clip("cue01", SR)
    tags_of(own)
    cr_ = G.cue_recordings("gta6", SR).get("cue01", [])
    ok(cr_ and all(not m.get("creator") for m in cr_), f"cue_recordings: the member recorded the shot - Claude's pick steps back before any "
       f"retire (place never keeps it as the cue's fallback past their takes) ({[m.get('v') for m in cr_]})")
    rc, out = quiet(GF.wait, SR, 1, "gta6", "pipeline")
    ok((meta(gp).get("creator") or {}).get("retired") and "nothing to wait for" in out,
       "fill --wait with every shot already filled: the pick is retired before its early return")


def s11_own_kept():
    """12: place's cue upgrade never swaps the member's own (freely matched) gameplay for another creator's pick without --force"""
    SW = "1117-x1iiii"
    sents = ["The Vice Beach boardwalk at noon today."]
    md = mdrows([(sents[0], "the Vice Beach boardwalk at noon", "capture cue01")])
    script(SW, md)
    vproject("pw", SW, sents, md)
    own = add_clip(None, None)                            # (the member's own recording with no cue: place matched it freely)
    tags_of(own, "the boardwalk at noon")
    shutil.copy(CLIP, PJ("pw", "media", "shot_1.mp4"))
    jw(PJ("pw", "sources.json"), {"1": {"file": "media/shot_1.mp4", "kind": "video", "query": "gta6 pack: the boardwalk at noon",
                                        "gta6": f"gp_{own}:0.15", "platform": "own", "license": "the member's own gameplay"}})
    pk = add_clip("cue01", SW, cr_of("Chan W", fill=True))
    tags_of(pk, "the boardwalk at noon")
    G.pack = lambda: []
    _p, out = quiet(G.place, "pw")
    e1 = (jr(PJ("pw", "sources.json"), {}) or {}).get("1") or {}
    ok(str(e1.get("gta6") or "").startswith(f"gp_{own}:") and not e1.get("creator"),
       f"the cue upgrade: a line playing the member's OWN gameplay keeps it - Claude's pick (another creator's clip) never replaces it "
       f"without --force ({e1.get('gta6')})")


def s11_capture_key():
    """13: capture_view's cache never re-runs capture() for a fill.json write (neither capture() nor its rows read fill.json)"""
    from studio import gtafill as GF
    SK = "1117-x1jjjj"
    script(SK, mdrows([("The racetrack grandstand.", "the racetrack grandstand", "capture cue01")]), created=time.time() + 50000)
    G._CAPV.update(key=None, val=None)
    calls = []
    keep_cap = G.capture
    G.capture = lambda *a, **k: calls.append(a) or keep_cap(*a, **k)
    try:
        cv1 = G.capture_view()
        GF._set(SK, "gta6", "cue01", state="searching")
        time.sleep(0.05)
        GF._set(SK, "gta6", "cue01", state="queued")
        cv2 = G.capture_view()
    finally:
        G.capture = keep_cap
    ok(cv1 and cv1.get("script") == SK and cv2 == cv1 and len(calls) == 1,
       f"capture_view: two fill.json writes in between = no new capture() of the script in the page server ({len(calls)} call(s))")
    return SK


def s11_waiter(SK):
    """14: the waiter whose shots were only QUEUED returns once no fill runs any more, and at once while the fill waits (busy)"""
    from studio import gtafill as GF
    keep_wp = GF.WAIT_POLL
    GF.WAIT_POLL = 0.05
    os.makedirs(os.path.dirname(GF.lock_p()), exist_ok=True)
    try:
        open(GF.lock_p(), "w").write(str(os.getpid()))   # (another fill runs - this PC's lock, a live pid - for another script)
        G._job("fill", status="running", sid="1117-otherx", pid=os.getpid(), code=None, next_at=None)

        def ends():
            time.sleep(0.4)
            G._job("fill", status="paused", code="budget", sid="1117-otherx")
            os.remove(GF.lock_p())
        th = threading.Thread(target=ends)
        th.start()
        SPAWNS.clear()
        LAUNCHES.clear()
        t0 = time.time()
        try:
            rc, out = quiet(GF.wait, SK, 0.25, "gta6", "pipeline")
        finally:
            th.join()
        took = time.time() - t0
        ok(rc == 0 and took < 8 and not SPAWNS and not LAUNCHES and "queued for the fill that runs now" in out,
           f"fill --wait, the shots only queued for a fill of another script that then paused and ended: returns once no fill runs "
           f"(not after the whole wait) ({took:.1f} s)")
        open(GF.lock_p(), "w").write(str(os.getpid()))
        G._job("fill", status="paused", code="busy", sid=SK, pid=os.getpid())
        st = G._st()
        st["fill"]["t"] = time.time() - 300               # (paused 5 min BEFORE the wait began)
        G._w(G.STATE_P, st)
        t0 = time.time()
        rc, out = quiet(GF.wait, SK, 0.25, "gta6", "pipeline")
        took = time.time() - t0
        ok(rc == 0 and took < 3 and not SPAWNS, f"fill --wait while the fill waits for another video's footage (paused busy): returns at once ({took:.1f} s)")
    finally:
        GF.WAIT_POLL = keep_wp
        try:
            os.remove(GF.lock_p())
        except OSError:
            pass
        job_reset()


def s11_link_wins():
    """the verifier (2026-11-17): the member's own link for a shot beats Claude's pick of it - Replace with my link (the row's chip
    already said "Your link"): once Claude looked at it, the pick steps back - place puts their link on the shot's lines, also on a
    line that already played the pick (no --force); while the link waits for the look, the pick stays"""
    SV = "1117-x1kkkk"
    sents = ["The Vice Beach marina glows at dusk tonight.", "Back at the old marina the boats come in."]
    md = mdrows([(sents[0], "the Vice Beach marina at dusk", "capture cue01"), (sents[1], "the old marina boats coming in", "capture cue02")])
    script(SV, md, created=time.time() + 90000)          # (the newest script: the page's list shows it)
    vproject("pk", SV, sents, md)
    vproject("pk2", SV, sents, md)
    p1 = add_clip("cue01", SV, cr_of("Chan Pick1", fill=True))
    p2 = add_clip("cue02", SV, cr_of("Chan Pick2", fill=True))
    for gx in (p1, p2):
        tags_of(gx, "the marina at dusk")
    G.pack = lambda: []
    quiet(G.place, "pk")                                  # (placed before the member's links: both lines play Claude's picks)
    reg0 = jr(PJ("pk", "sources.json"), {}) or {}
    own = {"t": time.time(), "via": "page", "member": GC.member_consent()["t"]}
    l1 = add_clip("cue01", SV, cr_of("Chan Mine1", via="link", checked=False, ok=own))
    l2 = add_clip("cue02", SV, cr_of("Chan Mine2", via="link", checked=False, ok=own))
    for gx in (l1, l2):
        tags_of(gx, "the marina at dusk")
    wait_ = [m["v"] for m in G.cue_recordings("gta6", SV).get("cue01", [])]
    for gx in (l1, l2):
        quiet(G.gameplay_ok, gx)
    now_ = [m["v"] for m in G.cue_recordings("gta6", SV).get("cue01", [])]
    ok(str((reg0.get("1") or {}).get("gta6") or "").startswith(f"gp_{p1}:") and f"gp_{p1}" in wait_ and now_ == [f"gp_{l1}"],
       f"Replace with my link: while the member's link waits for Claude's look the pick stays; once looked at, the pick steps back "
       f"(cue_recordings: {wait_} -> {now_})")
    G._CAPV.update(key=None, val=None)
    cv = G.capture_view() or {}
    chip = {r_["cue"]: (r_.get("src"), r_.get("channel")) for r_ in cv.get("cues") or []}
    quiet(G.place, "pk2")                                 # (the designed flow: the member's link before place)
    _p, out = quiet(G.place, "pk")                        # (after place: the lines that played the picks)
    r2, r1 = jr(PJ("pk2", "sources.json"), {}) or {}, jr(PJ("pk", "sources.json"), {}) or {}
    ok(all(str((r.get(k) or {}).get("gta6") or "").startswith(f"gp_{g}:") for r in (r1, r2) for k, g in (("1", l1), ("2", l2)))
       and (r1.get("1") or {}).get("credit") == "Gameplay: Chan Mine1 (YouTube)" and "render the video again" in out,
       f"...place puts THEIR link on the shot's lines - before place and on a line that already played the pick (no --force), "
       f"credited ({(r2.get('1') or {}).get('gta6')}, {(r1.get('1') or {}).get('gta6')}, {(r1.get('1') or {}).get('credit')})")
    ok(cv.get("script") == SV and chip.get("cue01") == ("link", "Chan Mine1"),
       f"...the review list's chip names their link ({chip.get('cue01')})")
    p3 = add_clip("cue02", SV, cr_of("Chan Pick3", fill=True))   # (a pick that landed after the link - a look already under way)
    tags_of(p3, "the marina at dusk")
    G._CAPV.update(key=None, val=None)
    cv = G.capture_view() or {}
    chip = {r_["cue"]: (r_.get("src"), r_.get("channel")) for r_ in cv.get("cues") or []}
    ok(cv.get("script") == SV and chip.get("cue02") == ("link", "Chan Mine2"),
       f"...and still when a pick of Claude's came in after it (the chip names what the video plays) ({chip.get('cue02')})")


def s11():
    section("11. the review's fixes (2026-11-17): the routes under the update rule, the auto cap, a caption block, the lock's heartbeat, "
            "the waiter's launcher, one moment once in ONE run, no unseen clip, take errors, the clean 4-10 s, retire without a run, own "
            "gameplay kept, capture_view's key, the queued waiter")
    from studio import gtafill as GF, headless as H
    clock(UNLOCK + 30 * 3600)
    quiet(GC.set_member_consent, True, via="page", lang="en")
    job_reset()
    keep_h, keep_rm, keep_tag = GF._headless_available, H.run_many, G.gameplay_tag
    GF._headless_available, H.run_many = (lambda: True), fake_run_many
    G.gameplay_tag = lambda gid, say=print: tags_of(gid)
    got = {}

    def part(fn, *a):                                     # (one part's crash is a failure - the other parts still run)
        try:
            return fn(*a)
        except (Exception, SystemExit) as e:              # noqa: BLE001
            import traceback
            traceback.print_exc()
            ok(False, f"{fn.__name__} crashed: {type(e).__name__}: {str(e)[:200]}")
        finally:
            job_reset()
    try:
        part(s11_routes)
        part(s11_auto_cap)
        part(s11_caption_block)
        got["sh"] = part(s11_heartbeat)
        part(s11_launcher, got["sh"] or "1117-x1cccc")
        part(s11_clash)
        got["sn"] = part(s11_unseen)
        part(s11_seconds, got["sn"] or "1117-x1eeee")
        part(s11_retire_without_run)
        part(s11_own_kept)
        got["sk"] = part(s11_capture_key)
        part(s11_waiter, got["sk"] or "1117-x1jjjj")
        part(s11_link_wins)
        part(s11_take_errors)                             # (last: it turns the switch off and on - every fill.json's queued shots go)
    finally:
        GF._headless_available, H.run_many, G.gameplay_tag = keep_h, keep_rm, keep_tag
        LOOKS["verd"] = {}


# ============================================================================================ main
def main():
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=64x36:r=10:d=6", "-c:v", "libx264", "-pix_fmt",
                        "yuv420p", CLIP], capture_output=True)
    if r.returncode != 0 or not os.path.exists(CLIP):
        raise SystemExit("gta6_aifill_selftest needs ffmpeg (the clips are cut for real)")
    G.ROOT, G.GP_D, G.STATE_P = TMP, os.path.join(TMP, "library", "gta6", "gameplay"), os.path.join(TMP, "library", "gta6", "state.json")
    G.SHOTS_P, G.MEDIA_D = os.path.join(TMP, "library", "gta6", "pack", "shots.json"), os.path.join(TMP, "library", "gta6", "pack", "media")
    GC.ROOT, GC.FIND_D = TMP, os.path.join(TMP, "research", "gta_cues", "finds")
    G.gameplay_tag = lambda gid, say=print: None         # (SigLIP never loads here; tags.json is written by hand where needed)
    G._yt_blocked = lambda: ""
    G._siglip_tags = lambda images: None
    G._CAPV.update(key=None, val=None)
    GC._MC.update(k=None, v=None)
    keep.update(search=GC._search, sources=GC._sources, cdl=GC._download, sig=G._siglip_tags)
    GC._search, GC._sources, GC._download = fake_search, fake_sources, fake_download
    from studio import gtafill as GF
    keep.update(busy=GF._busy, spawn=GF._spawn, fgb=GF._free_gb, ram=GF._ram_gb, caps=(GF.REQ_HOUR, GF.REQ_HOUR_HOME, GF.DAY_REQ, GF.DAY_CLICK),
                hl=GF._headless_available, hok=GF._headless_ok)
    GF._busy, GF._free_gb, GF._ram_gb = (lambda: ""), (lambda path=None: 50.0), (lambda: 16.0)
    GF._headless_available, GF._headless_ok = (lambda: False), (lambda: False)   # (never a real claude call: section 3 fakes the look)
    from studio import headless as H

    def _no_claude(*a, **k):
        raise RuntimeError("gta6_aifill_selftest: never a real claude call")
    keep.update(hrun=H.run, hmany=H.run_many, havail=H.available)
    H.run, H.available = _no_claude, (lambda ask=True: False)
    H.run_many = lambda jobs, parallel=3, log=print: {j["name"]: RuntimeError("no claude here") for j in jobs}
    GF.REQ_HOUR = GF.REQ_HOUR_HOME = GF.DAY_REQ = GF.DAY_CLICK = 10 ** 6    # (the PC caps have their own checks: s7)
    GF._spawn = lambda args, log, env=None, cwd=None: SPAWNS.append({"args": args, "log": log, "env": env, "cwd": cwd}) or type("P", (), {"pid": 424242})()
    # (the waiter's short-lived launcher: never a real python -m studio.gta6 here - the fake does what that launcher process would do)
    keep.update(launch=getattr(GF, "_launch", None), free=getattr(GF, "FREE_SPAWN", False))
    GF._launch = lambda sid, how, game: LAUNCHES.append((sid, how, game)) or GF.kick(sid, how, game)
    GF.FREE_SPAWN = True
    os.chdir(TMP)                                        # (studio.joblock's paths are relative: projects/<slug>/.fetch.lock)
    try:
        for s in (s1, s2, s3, s4a, s4, s4b, s5, s6, s7, s8, s9a, s9b, s10, s11):
            G._CAPV.update(key=None, val=None)
            try:
                s()
            except (Exception, SystemExit) as e:         # noqa: BLE001 - one section's crash is a failure, the others still run
                import traceback
                traceback.print_exc()
                ok(False, f"{s.__name__} crashed: {type(e).__name__}: {str(e)[:200]}")
            clock()
    finally:
        os.chdir(keep["cwd"])
        G.ROOT, G.GP_D, G.STATE_P, G.SHOTS_P, G.MEDIA_D = keep["groot"], keep["gp"], keep["state"], keep["shots"], keep["media"]
        GC.ROOT, GC.FIND_D = keep["croot"], keep["find"]
        G.gameplay_tag, G._yt_blocked, G.pack, GL._download = keep["tag"], keep["blk"], keep["pack"], keep["ldl"]
        GC._search, GC._sources, GC._download, G._siglip_tags = keep["search"], keep["sources"], keep["cdl"], keep["sig"]
        GF._busy, GF._spawn, GF._free_gb, GF._ram_gb = keep["busy"], keep["spawn"], keep["fgb"], keep["ram"]
        GF._launch, GF.FREE_SPAWN = keep["launch"], keep["free"]
        GF.REQ_HOUR, GF.REQ_HOUR_HOME, GF.DAY_REQ, GF.DAY_CLICK = keep["caps"]
        GF._headless_available, GF._headless_ok = keep["hl"], keep["hok"]
        H.run, H.run_many, H.available = keep["hrun"], keep["hmany"], keep["havail"]
        shutil.rmtree(TMP, ignore_errors=True)
    ok(not NET, f"no connection out ({NET[:3]})")
    if BAD:
        print(f"\nFAILED {len(BAD)} of {N[0]} checks:")
        for b in BAD:
            print("  -", b)
        raise SystemExit(1)
    print(f"\nALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
