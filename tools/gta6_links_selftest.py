"""GAMEPLAY FROM A LINK + "find my GTA shots" (studio/gtalink.py, studio/gtacue.py, app/gta6_api.py - 2026-11-12, Papa Tahibou TALL: "there are
public gta6 gameplay - just add an option to add the link, or let claude browse and search for you"): every link form and its time,
the refusals (a playlist / channel / profile / search page, another site, a window over 60 s, members-only), a link -> a My gameplay
recording of ONLY its window with its creator + a 1-s sheet + the credit, waiting for Claude's look (gameplay ok), the member's choice
recorded on the script's capture data ONLY on their own yes (the page's OK, --member-said-yes, a find request they made) and `place`
/ `pool` honouring it (the member's own recordings first; an explicit `optin <slug> off` wins - also after place, without --force -,
the build / export guard), Claude's find requests saved / cleared / listed by findshots (each with its game; merged with what the page
saved meanwhile), the game rules (GTA 6: no leak / mod / trailer / other-game / comparison title, the newest first - its DATE never refuses it since
2026-11-17, Papa Tahibou TALL: "open it fully ... no restriction": before the release day a link / find runs like any other, and an upload from
before the first unlock - a launch-morning upload in Asia / Oceania is fine - is only a note for Claude's look; an older game: no
leak, no GTA 6 title), the checklist following the Game picker, the GTA 6 VIDEO block (the
links to look at, the credits), the API routes (Flask's test client) and linkdl's vet hook (one page read, refused before any media).
2026-11-12 review fixes: only the bool "creator": true is another creator's GTA clip (a Short's own source with its uploader's name
is never refused or touched), a GTA 6 Short's pool clips follow the opt-out (guard, Shorts build, exports, credits, no leftovers),
the later choice wins (Turn off after a video's own yes), the member's own recording takes a creator clip's lines back without
--force, a render made before the opt-out is refused (sound pass, app.status done, exports), the stricter game rules, the
checklist after Turn off (2026-11-17: a GTA 6 link before launch goes like any other). Verify round 2's rest (2026-11-12, the builder): the
creator in the recording's one meta write, the shot list's "unused" creator clips after Turn off, only GTA 5 as a rehearsal list,
the member's own take on every line of its cue and an own fitting clip strictly ahead (place / pool), a template copy of a creator
clip taken out with it, a <slug>_p2 that is no render part keeps its own choice, the page build's log keeps the guard's [gta6]
reason, a bare optin only says the choice, a failed download said in the page's language, the page's smaller fixes. Verify round 2's
last ones (the builder): render parts built before an opt-out never joined (render_parts + the page's s_join, before and after the
join) and a final joined from them stale, a Short's build cleared with its pool clips, app.shorts_req add / done refusing a stale
Short, the page's Premiere Pro / CapCut buttons never handing out an export older than the opt-out, Turn off's script read before
its box and a busy video named, linkdl's live / disk / too-long refusals translated, YouTube's embed placeholders refused as
playlists, a script-less creator clip on no script's shot list, and the guard call sites themselves (source checks).
    .venv\\Scripts\\python.exe tools\\gta6_links_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
No network (YouTube search, captions, metadata and downloads are faked; a connection out fails the run); temp folders only - the
real GTA 6 folders are only put back once every background link download of the test has ended."""
import contextlib, datetime, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="g6links_")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "lab")
os.environ.pop("YTA_GTA6_TODAY", None)
from studio import gta6 as G, gtacue as GC, gtalink as GL, linkdl, scripter as SC   # noqa: E402

NET = []


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost", "", None):
        NET.append(str(host)); raise OSError(f"gta6_links_selftest: no network ({host})")
    return _real(self, addr)


socket.socket.connect = _no_net
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def refused(fn, *a, **k):
    """-> (the Refused / SystemExit / LinkError text, its code) - ("", None) when it did not refuse"""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            fn(*a, **k)
    except GL.Refused as e:
        return str(e), e.why
    except (SystemExit, linkdl.LinkError) as e:
        return str(e), None
    return "", None


def day(d):
    os.environ["YTA_GTA6_TODAY"] = d


def utc(*a):
    return datetime.datetime(*a, tzinfo=datetime.timezone.utc).timestamp()


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "json", p],
                       capture_output=True, text=True)
    try:
        j = json.loads(r.stdout or "{}")
    except ValueError:
        j = {}
    return {"dur": float((j.get("format") or {}).get("duration") or 0), "kinds": [s.get("codec_type") for s in j.get("streams") or []]}


def attempt(fn, *a, **k):
    """-> (result, its output, the SystemExit text or "") - the output is kept when it stops"""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            return fn(*a, **k), buf.getvalue(), ""
    except SystemExit as e:
        return None, buf.getvalue(), str(e.code if e.code is not None else "")


def link_threads():
    return [t_ for t_ in threading.enumerate() if t_.name.startswith("gta6-link-")]


def tags(gid, rows):
    json.dump({"shots": rows}, open(os.path.join(G.GP_D, gid, "tags.json"), "w"))


YT = "dQw4w9WgXcQ"
keep = dict(groot=G.ROOT, gp=G.GP_D, state=G.STATE_P, croot=GC.ROOT, find=GC.FIND_D, search=GC._search, sources=GC._sources,
            cdl=GC._download, ldl=GL._download, pack=G.pack, tag=G.gameplay_tag, blk=G._yt_blocked, shots=G.SHOTS_P, media=G.MEDIA_D)
try:
    # ---- 1. every link form + its own time (no network)
    P = GL.parse
    p1 = P(f"https://www.youtube.com/watch?v={YT}&t=83&list=PLabcdefghij")
    ok(p1["site"] == "youtube" and p1["vid"] == YT and p1["t"] == 83 and p1["url"] == f"https://www.youtube.com/watch?v={YT}",
       f"watch?v= with t=83: ONE video (its list= never followed), its second, the canonical link ({p1})")
    forms = {f"youtu.be/{YT}?t=1m23s": 83, f"https://youtube.com/shorts/{YT}?feature=share": None,
             f"https://www.youtube.com/live/{YT}?si=x&t=120": 120, f"https://www.youtube-nocookie.com/embed/{YT}?start=30": 30,
             f"https://m.youtube.com/watch?v={YT}#t=1:23": 83, f"https://music.youtube.com/watch?v={YT}&list=RDx": None,
             f"https://www.youtube.com/watch?app=desktop&v={YT}&t=1h2m3s": 3723, f"https://www.youtube.com/embed/{YT}?start=0:45": 45,
             f"https://www.youtube.com/watch?v={YT}&time_continue=12": 12}
    got = {u: (P(u)["vid"], P(u)["t"]) for u in forms}
    ok(all(v == (YT, forms[u]) for u, v in got.items()),
       f"youtu.be / shorts / live / embed / nocookie / m. / music. / app=desktop, t= / start= / time_continue= / #t= in 83, 1m23s, 1:23, 1h2m3s ({got})")
    ok(P(f"https://youtube.com/shorts/{YT}")["kind"] == "short" and P(f"https://www.youtube.com/live/{YT}")["kind"] == "live",
       "...a Short / a live video is said as one")
    px, pt = P("https://x.com/rockstargames/status/1234567890123/video/1"), P("https://twitter.com/i/status/98765432101")
    ok(px["site"] == "x" and px["url"] == "https://x.com/rockstargames/status/1234567890123" and pt["url"] == "https://x.com/i/status/98765432101",
       f"an X post (x.com / twitter.com, /video/1 dropped) ({px['url']}, {pt['url']})")
    tk, tv = P("https://www.tiktok.com/@some.user/video/7300000000000000001"), P("https://vm.tiktok.com/ZMabcdEF/")
    tw, twv = P("https://clips.twitch.tv/FunnyClip-abc123"), P("https://www.twitch.tv/videos/123456789?t=1h2m3s")
    kc = P("https://kick.com/someone/clips/clip_01ABCDEF")
    ok(tk["site"] == tv["site"] == "tiktok" and tw["kind"] == "clip" and twv["kind"] == "vod" and twv["t"] == 3723 and kc["site"] == "kick",
       "a TikTok video (and its vm. short link), a Twitch clip / past broadcast with its t=, a Kick clip")
    ok([GL.secs(v) for v in ("83", "83s", "1m23s", "1:23", "01:02:03", "2m", 83.5, "")] == [83, 83, 83, 83, 3723, 120, 83.5, None]
       and refused(GL.secs, "soon")[1] == "time", "times: 83 / 83s / 1m23s / 1:23 / 1:02:03 / 2m / 83.5 - junk refused")
    ok(GL.window(83) == (81, 103) and GL.window() == (0, 20) and GL.window(None, "1:00", "1:12") == (60, 72)
       and GL.window(None, 10) == (10, 30) and GL.window(None, None, 15) == (0, 15) and GL.window(5, 30, 45) == (30, 45),
       "the window: t-2 .. t+20 with the link's time, 0 .. 20 without, --from / --to win over it")

    # ---- 2. refusals in plain words
    bad = {"https://www.youtube.com/playlist?list=PLabcdefghij": "playlist", "https://www.youtube.com/watch?list=PLabcdefghij": "playlist",
           "https://www.youtube.com/@SomeChannel": "playlist", "https://www.youtube.com/channel/UCabcdefghijklmnopqrstuv": "playlist",
           "https://www.youtube.com/c/Some": "playlist", "https://www.youtube.com/results?search_query=gta+5": "url",
           "https://www.youtube.com/": "url", "https://www.youtube.com/watch?v=short": "url", "https://vimeo.com/123456": "site",
           "https://x.com/rockstargames": "playlist", "https://www.tiktok.com/@someone": "playlist", "https://www.twitch.tv/somechannel": "playlist",
           "hello there": "url", "http://192.168.1.20/watch?v=" + YT: "site", "https://www.google.com/search?q=gta": "site"}
    res = {u: refused(P, u)[1] for u in bad}
    ok(res == bad, f"refused: a playlist, a channel, a search / home page, a bad id, another site, an X / TikTok profile, a Twitch "
                   f"channel (its live stream), not a link, a home-network address ({ {u: c for u, c in res.items() if c != bad[u]} })")
    emb = {u: refused(P, u)[1] for u in ("https://www.youtube.com/embed/videoseries?list=PLabcdefghij",
                                         "https://www.youtube-nocookie.com/embed/videoseries?list=PLabcdefghij",
                                         "https://www.youtube.com/embed/live_stream?channel=UCabcdefghijklmnopqrstuv")}
    ok(set(emb.values()) == {"playlist"}, f"an embedded playlist / a channel's embedded live stream is refused as a playlist - its "
                                          f"11-letter placeholder is no video id (2026-11-12 verify) ({emb})")
    msg, code = refused(GL.window, None, 0, 90)
    ok(code == "too_long" and "at most 60" in msg, f"a window over 60 s is refused, said plainly ({msg[:80]})")
    ok(refused(GL.window, None, 30, 29)[1] == "order", "...an end before the start too")

    # ---- the fakes: a 30-s clip (with sound) for every download, scripts with a shot list, a temp library
    src = os.path.join(TMP, "src.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=10:d=30", "-f", "lavfi", "-i",
                        "sine=f=440:d=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", src], capture_output=True)
    have_ff = r.returncode == 0 and os.path.exists(src)
    G.ROOT, G.GP_D, G.STATE_P = TMP, os.path.join(TMP, "library", "gta6", "gameplay"), os.path.join(TMP, "library", "gta6", "state.json")
    # (2026-11-16) this PC's official pack stays out: with the trailers / the Extended Look downloaded, their night moments filled the
    # Short's pool before its opt-in (the pool checks below expect the member's own and other creators' clips only)
    G.SHOTS_P, G.MEDIA_D = os.path.join(TMP, "library", "gta6", "pack", "shots.json"), os.path.join(TMP, "library", "gta6", "pack", "media")
    GC.ROOT, GC.FIND_D = TMP, os.path.join(TMP, "research", "gta_cues", "finds")
    G.gameplay_tag = lambda gid, say=print: None         # (SigLIP never loads here; tags.json is written by hand below)
    G._yt_blocked = lambda: ""
    G._CAPV.update(key=None, val=None)
    calls = {"dl": [], "info": {}}

    def fake_dl(p, out, a, b, vet, progress=None):        # the tool's window download: the page read -> vet -> only the window
        info = dict({"id": p.get("vid") or "x1", "title": "GTA 5 UFO on Mount Chiliad - full gameplay", "channel": "Chan L",
                     "duration": 600, "upload_date": "20250101", "availability": "public", "webpage_url": p["url"]}, **calls["info"])
        a2, b2 = vet(info)
        calls["dl"].append((p["url"], a2, b2))
        shutil.copy(src, out)
        return {"window": [a2, b2], "title": info["title"], "uploader": info["channel"], "id": info["id"]}
    GL._download = fake_dl
    SID, SID2, SID5 = "1112-aaaaaa", "1112-bbbbbb", "1112-eeeeee"
    MD = ("# T\n## SCRIPT\nIn GTA 5 there is a UFO over Mount Chiliad. It only shows up at night. Then the old pier at sunset.\n## SHOTS\n"
          "1 | the UFO over Mount Chiliad at night | capture cue01\n2 | the UFO at night, close | capture cue01\n"
          "3 | the old pier at sunset, wide | capture cue02\n## BEATS\n0|a|b|c\n")
    for k, sid in enumerate((SID, SID2, SID5)):
        os.makedirs(SC.D("scripts", sid), exist_ok=True)
        json.dump({"title": f"GTA secrets {k}", "catalog": "gta6:secrets", "created": time.time() + k * (-100), "cues": {"captures": 2}},
                  open(SC.D("scripts", sid, "meta.json"), "w"))
        open(SC.D("scripts", sid, "script.md"), "w", encoding="utf-8").write(MD)

    # ---- 3. GTA 6 before its release day: OPEN (2026-11-17, Papa Tahibou TALL: "open it fully ... no restriction") - its date never refuses it
    day("2026-11-12")
    msg, code = refused(GL.link, f"https://youtu.be/{YT}?t=50", 1, game="gta6", script=SID)
    ok(code == "consent" and "ASK the member" in msg and "comes out" not in msg and not calls["dl"],
       f"before launch a GTA 6 link is no longer refused for its date - a console link for a script nobody chose it for still asks the "
       f"member first, nothing downloaded ({code}: {msg[:80]})")
    nt = GC.prelaunch_note()
    ok(GC.gta6_check("GTA 6 - Vice Beach at sunset, free roam", "20261110") is None and GC.gta6_check("GTA 6 - Lucia at night", None, None, need_date=True) is None
       and (GC.gta6_check("GTA 6 Trailer 3 breakdown", "20261110") or [None])[0] == "not_real" and "isn't out yet" in nt and "2026-11-19" in nt
       and "trailers, mods or fakes" in nt,
       f"...its date never refuses a GTA 6 video (before launch, or no upload day at all), its title still does (a trailer); the one plain "
       f"note names the release day ({nt[:80]})")
    ok("before GTA 6 came out" in str(GC.gta6_date_note("20261110")) and "LOOK extra carefully" in str(GC.gta6_date_note("2026-11-10"))
       and GC.gta6_date_note("20261120") is None and GC.gta6_date_note(None) is None and GC._sp_since_launch() is None,
       "...an upload from before the release day is only a note for Claude's look; before launch a GTA 6 search has no upload-date filter")
    ok(not G.cap_state(SID), "...and no choice was recorded for a link that never went")
    ok(GC.game_check("gta5", "GTA 6 LEAKED gameplay - Vice City")[0] == "leak" and GC.game_check("gta5", "Leonida map in GTA 5")[0] == "six_name"
       and GC.game_check("gta5", "GTA 6 gameplay")[0] == "six_name" and GC.game_check("gta5", "GTA 5 UFO on Mount Chiliad") is None,
       "an older game: never a leak, never a title naming GTA 6 / Leonida / Vice City (a GTA 6 link sent as GTA 5)")
    pre_bad = ("#gta6leaks part 2 - full footage", "GTA6LEAKED 2022 footage (90 clips)", "gta6gameplay first look", "Jason and Lucia free roam - 4K",
               "Port Gellhorn at night - first look", "Rockstar's next game - 2022 test build footage", "GTA 6 data-mined beta map",
               "Jason free roam at night - 4K", "Vice City at night - first look", "the next GTA - first gameplay")   # (GTA6_RE's names alone)
    pre_why = {t_: (GC.game_check("gta5", t_) or [None])[0] for t_ in pre_bad}
    ok(all(pre_why.values()) and GC.game_check("gta5", "GTA 5 early game money guide") is None
       and GC.game_check("gta5", "GTA V - Del Perro pier at night 4K") is None and GC.game_check("gta5", "GTA 5 bleak ending explained") is None,
       f"...nor a glued leak (#gta6leaks, GTA6LEAKED), a glued gta6, GTA 6's people / places (Lucia, Jason, Port Gellhorn), a 'test build' "
       f"before launch - real GTA 5 titles pass ({pre_why})")

    if not have_ff:
        print("(no ffmpeg here: the link / place / findshots / API checks are skipped)")
    else:
        # ---- 4. a link -> ONLY its window -> a recording of that cue, its creator kept - the member's choice only on their own yes
        msg, code = refused(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, game="gta5", tag=False)
        ok(code == "consent" and "ASK the member" in msg and "--member-said-yes" in msg and not calls["dl"] and not G.cap_state(SID),
           f"a console link for a script nobody chose it for: refused, ask the member first - nothing downloaded or recorded ({msg[:90]})")
        r1, out1 = quiet(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, game="gta5", tag=False, member_yes=True)
        m1 = G._j(os.path.join(G.GP_D, r1["gid"], "meta.json"), {})
        cr = m1.get("creator") or {}
        ok(calls["dl"][-1] == (f"https://www.youtube.com/watch?v={YT}", 48.0, 70.0),
           f"only the window t-2 .. t+20 is asked of the tool's window download ({calls['dl'][-1]})")
        ok(m1.get("cue") == "cue01" and m1.get("game") == "gta5" and m1.get("script") == SID and cr.get("channel") == "Chan L"
           and cr.get("url") == f"https://www.youtube.com/watch?v={YT}" and cr.get("vid") == YT and cr.get("t") == 48.0
           and cr.get("via") == "link" and cr.get("site") == "youtube" and "youtu.be" in cr.get("link", "") and cr.get("checked") is False,
           f"the recording: cue01, its game, its script, the creator (channel, link, id, the second it starts, via link, not looked at yet) ({m1})")
        pr = probe(os.path.join(G.GP_D, r1["gid"], m1.get("file", "clip.mp4")))
        ok(abs(pr["dur"] - 22.0) < 0.6 and pr["kinds"] == ["video"],
           f"...exactly the window's 22 s (the keyframe slack in front cut off), the game's sound dropped ({pr})")
        ok(r1["sheets"] and all(os.path.exists(os.path.join(TMP, s)) for s in r1["sheets"]) and "LOOK at its sheet" in out1
           and "no facecam" in out1 and "really GTA 5 gameplay" in out1 and f"gameplay ok {r1['gid']}" in out1
           and "Gameplay: Chan L (YouTube)" in out1,
           "...a 1-s frame sheet to LOOK at (the right game, no facecam / logo / captions), `gameplay ok <gid>` and the credit line said")
        st = G.cap_state(SID)
        ok(st.get("creator_gameplay") is True and (st.get("consent") or {}).get("via") == "console"
           and (st.get("consent") or {}).get("notice") == GC.OPT_NOTICE and GC.OPT_NOTICE in out1 and GC.script_consent(SID),
           "with --member-said-yes (their yes in chat): the choice recorded on the script's capture data (when, the notice), the notice said")
        # the creator is in the recording's ONE meta.json write: a full disk there leaves no recording at all - never another creator's
        # clip in My gameplay as the member's own (2026-11-12 review: the creator was a second write after gameplay_add)
        real_w, n_gp = G._w, {g["id"] for g in G.gameplay_list()}

        def full_disk(p_, obj):
            if str(p_).endswith("meta.json") and isinstance(obj, dict) and obj.get("creator"):
                raise OSError(28, "No space left on device")
            return real_w(p_, obj)
        e_fd = ""
        G._w = full_disk
        try:
            quiet(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, game="gta5", tag=False)
        except OSError as e:
            e_fd = str(e)
        finally:
            G._w = real_w
        new_gp = [(g["id"], bool(g.get("creator"))) for g in G.gameplay_list() if g["id"] not in n_gp]
        left_d = [d_ for d_ in os.listdir(G.GP_D) if d_ not in n_gp]
        ok("No space left" in e_fd and not new_gp and not left_d,
           f"a full disk on the recording's one meta.json write: the link fails and nothing is left in My gameplay - never another "
           f"creator's clip as the member's own ({e_fd[:40]}, {new_gp}, {left_d})")
        calls["info"] = {"duration": 15}
        r2, out2 = quiet(GL.link, f"https://www.youtube.com/watch?v={YT}", "cue02", script=SID, game="gta5", tag=False)
        ok(calls["dl"][-1][1:] == (0.0, 15.0) and GC.OPT_NOTICE not in out2,
           f"no time: 0 .. 20 s clamped to a 15-s video; the script's choice stands, the notice is said once only ({calls['dl'][-1]})")
        G.gameplay_remove(r2["gid"])
        calls["info"] = {"duration": 15}
        msg, code = refused(GL.link, f"https://www.youtube.com/watch?v={YT}&t=40", 2, script=SID, game="gta5", tag=False)
        ok(code == "after_end", f"a window that starts after the video's end is refused ({msg[:70]})")
        calls["info"] = {"availability": "subscriber_only"}
        ok(refused(GL.link, f"https://www.youtube.com/watch?v={YT}", 2, script=SID, game="gta5", tag=False)[1] == "members",
           "a members-only / private video is refused (on the page the session read - nothing downloaded)")
        calls["info"] = {"title": "GTA 6 LEAKED gameplay - Vice City", "upload_date": "20261110"}
        n0 = len(G.gameplay_list())
        c15 = refused(GL.link, f"https://www.youtube.com/watch?v={YT}", 2, script=SID, game="gta5", tag=False)[1]
        calls["info"] = {"title": "GTA 6 gameplay - Vice City at night", "upload_date": "20261110"}
        c15b = refused(GL.link, f"https://www.youtube.com/watch?v={YT}", 2, script=SID, game="gta5", tag=False)[1]
        ok(c15 == "leak" and c15b == "six_name" and len(G.gameplay_list()) == n0,
           f"before launch, Game = GTA 5 is no way round the GTA 6 rule: a leak and a GTA 6 title are refused as GTA 5 too ({c15}, {c15b})")
        calls["info"] = {}
        gp_x = quiet(GL.link, "https://x.com/someone/status/1234567890123", "cue02", script=SID, game="gta5", tag=False)[0]
        mx = (G._j(os.path.join(G.GP_D, gp_x["gid"], "meta.json"), {}) or {}).get("creator") or {}
        ok(mx.get("site") == "x" and GC.credit_line(mx) == "Gameplay: Chan L (X)" and GC.credit_url(mx) == "https://x.com/someone/status/1234567890123"
           and GC.credit_url(cr) == f"https://www.youtube.com/watch?v={YT}&t=48s",
           f"an X clip the same way, credited as X (its link as it is; a YouTube one opens on its second) ({GC.credit_url(mx)})")
        G.gameplay_remove(gp_x["gid"])
        G.capture(SID)                                    # the console's capture list written again
        cj = G._j(SC.D("scripts", SID, "capture.json"), {})
        ok(cj.get("creator_gameplay") is True and cj.get("consent") and cj.get("cues"),
           "capture <sid> writes the list again and keeps the member's choice on it")
        msg, code = refused(GL.link, f"https://youtu.be/{YT}?t=5", "cue02", game="gta5", tag=False)
        ok(code == "script" and "--script" in msg and SID in msg,
           f"a console link without --script when several GTA scripts have that shot: it asks which one ({msg[:90]})")
        # the checklist follows the Game picker: the GTA 5 rehearsal's link ticks its row on the GTA 5 list, not on the GTA 6 one
        G._CAPV.update(key=None, val=None)
        c5 = next((c for c in (G.capture_view("gta5") or {}).get("cues", []) if c["cue"] == "cue01"), {})
        c6 = next((c for c in (G.capture_view() or {}).get("cues", []) if c["cue"] == "cue01"), {})
        ok(c5.get("recorded") and c5.get("src") == "link" and c5.get("checked") is False and c5.get("gid") == r1["gid"]
           and (G.capture_view("gta5") or {}).get("game_name") == "GTA 5" and not c6.get("recorded"),
           f"the checklist follows the Game picker: Game = GTA 5 ticks the rehearsal's link (chip: from a link - Claude checks it), "
           f"the GTA 6 list stays as it is ({c5}, {c6.get('recorded')})")
        G._CAPV.update(key=None, val=None)
        cvr, cvo_ = G.capture_view("rdr2") or {}, G.capture_view("online") or {}
        G._CAPV.update(key=None, val=None)
        ok(cvr.get("game") == "gta6" and cvo_.get("game") == "gta6" and cvr.get("game_name") == "GTA 6",
           f"...only GTA 5 is a rehearsal list: RDR2 / GTA Online in the Game picker keep the GTA 6 list (2026-11-12 review: a 'Red "
           f"Dead Redemption 2 rehearsal' with GTA 6 filler shots) ({cvr.get('game')}, {cvo_.get('game')})")

        # ---- 5. place: a pasted link waits for Claude's look; the script's consent is enough; own recordings first; opt-out wins
        tags(r1["gid"], [{"a": 0, "b": 10.0, "d": "a UFO hovering over a mountain at night", "tags": ["ufo"], "violence": 0},
                         {"a": 10.0, "b": 21.0, "d": "a UFO close at night", "tags": ["ufo"], "violence": 0}])
        PJ = lambda *p: os.path.join(TMP, "projects", "p", *p)
        os.makedirs(PJ("media"), exist_ok=True)
        S = ["In GTA 5 there is a UFO over Mount Chiliad.", "It only shows up at night.", "Then the old pier at sunset."]
        wl, t, shots = [], 0.0, []
        for i, s in enumerate(S):
            shots.append({"id": i + 1, "start": round(t, 2), "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []})
            for x in s.split():
                wl.append({"w": x, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.4
            t += 0.6
        json.dump({"duration": round(t, 2), "words": wl}, open(PJ("words.json"), "w"))
        json.dump({"style": "gta_countdown", "gta6": True, "shots": shots}, open(PJ("plan.json"), "w"))   # (a GTA video: its GTA 6 VIDEO block)
        json.dump({"title": "GTA 6 vs GTA 5: the UFO", "options": {"script_id": SID}}, open(PJ("job.json"), "w"))
        open(PJ("script.md"), "w", encoding="utf-8").write(MD)
        G.pack = lambda: []
        ok(GC.opted_in("p") and GC.opt_state("p") == ("script", SID),
           "a video made from that script: other creators' clips allowed by the script's consent (no optin needed)")
        _r, olk = quiet(GC.findshots)
        ok(f"a pasted link waits for your look - {r1['gid']}" in olk and f"gameplay ok {r1['gid']}" in olk,
           "\"find my GTA shots\" (findshots) lists the pasted links waiting for Claude's look, with their sheets and ok / remove")
        sb0 = G.show_block("p")
        ok("0d. OTHER CREATORS' CLIPS NOBODY HAS LOOKED AT YET" in sb0 and r1["gid"] in sb0 and "gameplay ok <gid>" in sb0
           and "really that game's gameplay" in sb0 and (r1["sheets"] or ["?"])[0] in sb0,
           "the GTA 6 VIDEO block lists the pasted link nobody looked at yet, with its sheet and the ok / remove commands, before place")
        p0_, o0_, code = attempt(G.place, "p", dry=True, game="gta5")
        ok(not p0_ and "nobody has looked at yet" in o0_ and r1["gid"] in o0_ and "gameplay ok <gid>" in o0_,
           f"place leaves a link nobody looked at out, and says how to look at it ({(o0_ + code)[:160]})")
        _r, ook = quiet(G.gameplay_ok, r1["gid"])
        ok(_r is True and (G._j(os.path.join(G.GP_D, r1["gid"], "meta.json"), {}).get("creator") or {}).get("checked") is True
           and "looked at and clean" in ook, "gameplay ok <gid>: Claude looked at its sheet - the clip may be used now")
        p1_, o1_ = quiet(G.place, "p", game="gta5")
        e1 = (G._j(PJ("sources.json"), {}) or {}).get("1") or {}
        ok(str(p1_.get("1", "")).startswith(f"gp_{r1['gid']}:") and e1.get("channel") == "Chan L" and e1.get("creator") is True
           and e1.get("platform") == "youtube" and "credited" in e1.get("license", "") and e1.get("url", "").endswith("&t=48s")
           and e1.get("credit") == "Gameplay: Chan L (YouTube)" and e1.get("kind_was") == "video" and "Gameplay: Chan L (YouTube)" in o1_,
           f"place: the link's clip on its cue's line, THEIR channel + link + credit in sources.json (CREDITS), the description credit ({e1})")
        sb1 = G.show_block("p")
        ok("Gameplay: <channel>" in sb1 and "this video's: Gameplay: Chan L (YouTube)" in sb1 and "0d." not in sb1,
           "the GTA 6 VIDEO block's step 4 names the creator credits of this video (and no link waits for a look any more)")
        from app import jobs as _JOBS
        keep_proj = _JOBS.PROJ
        try:
            _JOBS.PROJ = os.path.join(TMP, "projects")
            _JOBS.credits({"slug": "p", "id": "x"})
            cmd = open(PJ("CREDITS.md"), encoding="utf-8").read()
        finally:
            _JOBS.PROJ = keep_proj
        ok("For the video description" in cmd and "- Gameplay: Chan L (YouTube) - https://www.youtube.com/watch?v=" in cmd,
           "CREDITS.md (the page pipeline) carries the description credit of every other creator's clip")
        # a Shorts commentary source (studio.shorts `source`) keeps its uploader's NAME under "creator": never another creator's GTA
        # clip - no refusal, nothing taken out, no GTA credit (2026-11-12 review: 2 finished Shorts were refused, the advice deleted src/)
        from studio import premiere as _PR
        SH = lambda *p: os.path.join(TMP, "projects", "sh_1", *p)
        os.makedirs(SH("src"), exist_ok=True)
        open(SH("src", "c1.mp4"), "wb").write(b"clip")
        shreg = {"c1": {"file": "src/c1.mp4", "url": "https://www.tiktok.com/@u/video/7300000000000000001", "platform": "TikTok",
                        "creator": "Some Uploader", "handle": "@someuploader", "credit": "Original clip: Some Uploader (@someuploader) on TikTok"}}
        json.dump(shreg, open(SH("sources.json"), "w"))
        try:
            _PR._creator_guard("sh_1"); pe_sh = ""
        except _PR.ExportError as e:
            pe_sh = str(e)
        _r, o_sh = quiet(GC.optin, "sh_1", False)
        LF = lambda *p: os.path.join(TMP, "projects", "lfsrc", *p)
        os.makedirs(LF(), exist_ok=True)
        json.dump({"1": dict(shreg["c1"], title="a clip")}, open(LF("sources.json"), "w"))
        try:
            _JOBS.PROJ = os.path.join(TMP, "projects")
            _JOBS.credits({"slug": "lfsrc", "id": "y"})
            cmd_lf = open(LF("CREDITS.md"), encoding="utf-8").read()
        finally:
            _JOBS.PROJ = keep_proj
        ok(GC.creator_problem("sh_1") is None and GC.guard("sh_1") is None and not pe_sh and GC.creator_problem("lfsrc") is None
           and os.path.exists(SH("src", "c1.mp4")) and G._j(SH("sources.json"), {}) == shreg and "taken out" not in o_sh
           and "other creators' gameplay" not in cmd_lf and GC.is_creator_entry({"creator": True}) and not GC.is_creator_entry(shreg["c1"]),
           f"a Short's own source clip (\"creator\": its uploader's name): the guard / Premiere / CapCut pass it, optin off takes nothing "
           f"out of src/, CREDITS.md adds no GTA gameplay credit - only the bool \"creator\": true is another creator's GTA clip ({pe_sh[:80]})")
        # own recordings first: the member records cue01 AFTER the link was added - theirs gets the cue's lines
        own = os.path.join(TMP, "own_cue01.mp4")
        shutil.copy(src, own)
        gid_own = G.gameplay_add(own, name="cue01 my own UFO", game="gta5", cue="cue01", script=SID)
        tags(gid_own, [{"a": 0, "b": 10.0, "d": "a UFO hovering over a mountain at night", "tags": ["ufo"], "violence": 0},
                       {"a": 10.0, "b": 21.0, "d": "a UFO close at night", "tags": ["ufo"], "violence": 0}])
        cr1 = G.cue_recordings("gta5", SID).get("cue01") or []
        ok(len(cr1) == 4 and cr1[0]["v"] == f"gp_{gid_own}" and cr1[1]["v"] == f"gp_{gid_own}" and cr1[2].get("creator"),
           f"cue_recordings: the member's own recording of a cue first, whenever it was added ({[m['v'] for m in cr1]})")
        po, _o = quiet(G.place, "p", dry=True, game="gta5", force=True)
        ok(str((po.get("1") or [None] * 4)[3]["v"]) == f"gp_{gid_own}" and str((po.get("2") or [None] * 4)[3]["v"]) == f"gp_{gid_own}",
           f"place: the cue's lines get the member's own recording, not the earlier link ({ {k: v[3]['v'] for k, v in po.items()} })")
        sm = {"src": "gameplay", "d": "a UFO close at night", "tags": ["ufo"]}
        ok(G._score(["ufo", "night"], dict(sm), True) > G._score(["ufo", "night"], dict(sm, creator={"channel": "x"}), True),
           "...and by word match the member's own moment scores above another creator's")
        # ...also WITHOUT --force: a line that plays another creator's clip is taken back by the member's own recording (2026-11-12
        # review: place - and the page pipeline - skipped every line with footage, so an own recording made after place never went in)
        pn, o_pn = quiet(G.place, "p", game="gta5")
        regn = G._j(PJ("sources.json"), {}) or {}
        ok(str(pn.get("1", "")).startswith(f"gp_{gid_own}:") and str(pn.get("2", "")).startswith(f"gp_{gid_own}:")
           and not GC.is_creator_entry(regn.get("1")) and not GC.is_creator_entry(regn.get("2")) and os.path.exists(PJ(regn["1"]["file"]))
           and "the member's own recording instead of another creator's clip" in o_pn,
           f"place WITHOUT --force: the member's own recording takes back the lines that played the link's clip, and says so "
           f"({ {k: str(v)[:22] for k, v in pn.items()} })")
        G.gameplay_remove(gid_own)
        quiet(G.place, "p", game="gta5", force=True)      # (the link's clip back on its lines for the opt-out checks below)
        own1 = os.path.join(TMP, "own1_cue01.mp4")
        shutil.copy(src, own1)
        gid_own1 = G.gameplay_add(own1, name="cue01 one take", game="gta5", cue="cue01", script=SID)
        tags(gid_own1, [{"a": 0, "b": 10.0, "d": "a UFO hovering over a mountain at night", "tags": ["ufo"], "violence": 0}])
        pf1, _o = quiet(G.place, "p", dry=True, game="gta5", force=True)
        ok({k: str(v[3]["v"]) for k, v in pf1.items() if k in ("1", "2")} == {"1": f"gp_{gid_own1}", "2": f"gp_{gid_own1}"} and pf1["2"][5] == 1,
           f"a cue the member recorded once, with two lines: both get THEIR take (the 2nd a still of another frame) before the creator's "
           f"clip of that cue (2026-11-12 review: the cue's spare line got the creator's clip) "
           f"({ {k: (str(v[3]['v']), v[5]) for k, v in pf1.items()} })")
        p1o, _o = quiet(G.place, "p", game="gta5")
        reg1o = G._j(PJ("sources.json"), {}) or {}
        ok(str(p1o.get("1", "")).startswith(f"gp_{gid_own1}:") and str(p1o.get("2", "")).startswith(f"gp_{gid_own1}:")
           and not GC.is_creator_entry(reg1o.get("2")) and (reg1o.get("2") or {}).get("kind") == "image",
           f"...and so WITHOUT --force on the lines that played the creator's clip: their own take on both (the 2nd as a still) ({p1o})")
        G.gameplay_remove(gid_own1)
        quiet(G.place, "p", game="gta5", force=True)
        ok(GC.is_creator_entry((G._j(PJ("sources.json"), {}) or {}).get("1")), "...(the link's clip placed again for the next checks)")
        # a template picture copied from that shot (a "media:1" of shot 3: studio.srcjson.own_copy) is the creator's footage too
        # (2026-11-12 review: it survived the opt-out and the guard never saw it)
        from studio import srcjson as _SJ
        tpl_v = _SJ.own_copy(PJ(), 3, "img", (G._j(PJ("sources.json"), {}) or {})["1"]["file"])
        plan_t = G._j(PJ("plan.json"), {}) or {}
        plan_t["shots"][2]["template"] = {"type": "mine", "img": tpl_v, "title": "the pier"}
        json.dump(plan_t, open(PJ("plan.json"), "w"))
        jt = G._j(PJ("job.json"), {}) or {}
        jt.setdefault("options", {})["creator_gameplay"] = False; json.dump(jt, open(PJ("job.json"), "w"))   # (an opt-out whose drop never ran)
        why_t = GC.creator_problem("p") or ""
        ok(list(GC.creator_copies("p")) == ["media/shot_3_img.mp4"] and "the template picture(s) media/shot_3_img.mp4" in why_t,
           f"a template picture copied from a creator clip's shot is noted as theirs, and the guard names it ({why_t[:120]})")
        # an explicit opt-out after place wins - without --force: the placed clip goes, the shot is as it was, the guard knows
        media1 = PJ(((G._j(PJ("sources.json"), {}) or {}).get("1") or {}).get("file") or e1.get("file") or "media/shot_1.mp4")
        now_ = time.time()
        os.utime(media1, (now_ - 10, now_ - 10))            # (the clip was cut in 10 s ago ...)
        os.makedirs(PJ("out"), exist_ok=True)
        shutil.copy(src, PJ("out", "p.mp4")); os.utime(PJ("out", "p.mp4"), (now_ - 5, now_ - 5))   # (... and the video rendered 5 s ago)
        _r, ooff = quiet(GC.optin, "p", False)
        reg_off = G._j(PJ("sources.json"), {}) or {}
        ok(not GC.opted_in("p") and "1" not in reg_off and not os.path.exists(media1) and "taken out of shot(s) 1" in ooff
           and GC.creator_problem("p") is None,
           f"optin p off: the placed creator clip is taken out at once (sources.json entry + its file) - fetch fills the shot again ({ooff[-160:]})")
        tp3 = ((G._j(PJ("plan.json"), {}) or {}).get("shots") or [{}, {}, {}])[2].get("template") or {}
        ok(not os.path.exists(PJ("media", "shot_3_img.mp4")) and "img" not in tp3 and tp3.get("title") == "the pier"
           and not GC.creator_copies("p") and "template picture(s) copied from other creators' clips taken out" in ooff,
           f"...and the template picture copied from it goes too (the file, the template's value - its other values stay) ({tp3})")
        # ...and the render made before the opt-out still shows it: named, refused by the sound pass, app.status done and the exports
        shutil.copy(src, PJ("out", "p_sd.mp4"))           # (a sound pass run on that old render afterwards)
        shutil.copy(src, PJ("out", "p_new.mp4")); os.utime(PJ("out", "p_new.mp4"), (time.time() + 5, time.time() + 5))   # (a new render)
        st_old, st_sd = GC.stale_render("p", PJ("out", "p.mp4")), GC.stale_render("p", PJ("out", "p_sd.mp4"))
        pe_st = pe_new = ""
        try:
            _PR._creator_guard("p", PJ("out", "p_sd.mp4"))
        except _PR.ExportError as e:
            pe_st = str(e)
        try:
            _PR._creator_guard("p", PJ("out", "p_new.mp4"))
        except _PR.ExportError as e:
            pe_new = str(e)
        from studio import sounddesign as _SD
        sd_msg = refused(_SD._creator_ok, "p", PJ("out", "p_sd.mp4"))[0]
        from app import status as _AS
        keep_as = _AS.PROJ
        try:
            _AS.PROJ = os.path.join(TMP, "projects")
            done_msg = refused(_AS.main, ["done", "p", "p/out/p_sd.mp4"])[0]
        finally:
            _AS.PROJ = keep_as
        ok(st_old and "render the video again" in st_old and st_sd and "render the video again" in pe_st and not pe_new
           and GC.stale_render("p", PJ("out", "p_new.mp4")) is None and "render the video again" in sd_msg and "is not delivered" in done_msg
           and "a render made before this still shows them" in ooff and (G._j(PJ("job.json"), {}) or {}).get("status") != "done",
           f"a render made before the opt-out (and its _sd copy) is named, and the sound pass, app.status done and the Premiere Pro / "
           f"CapCut exports refuse it - a new render passes ({(st_sd or '')[:90]} | {done_msg[:60]})")
        for f_ in ("p.mp4", "p_sd.mp4", "p_new.mp4"):
            os.remove(PJ("out", f_))
        p2_, o2_, code = attempt(G.place, "p", game="gta5")
        reg2 = G._j(PJ("sources.json"), {}) or {}
        ok(not any((e or {}).get("creator") for e in reg2.values()) and "did not opt in" in o2_ + code,
           f"...place again WITHOUT --force: no creator clip comes back, and it says why ({(o2_ + code)[:120]})")
        reg2["3"] = {"file": "media/shot_3.mp4", "creator": True, "channel": "Chan L", "url": "u", "platform": "youtube"}
        json.dump(reg2, open(PJ("sources.json"), "w"))
        os.makedirs(os.path.join(TMP, "projects", "p_p1"), exist_ok=True)              # (a render part: its own copy of the sources)
        json.dump({"3": reg2["3"]}, open(os.path.join(TMP, "projects", "p_p1", "sources.json"), "w"))
        json.dump({"parts": 1}, open(PJ("parts.json"), "w"))                          # (studio.slice: the video counts its parts)
        why = GC.creator_problem("p")
        msg, _c = refused(GC.guard, "p")
        msg_p, _c = refused(GC.guard, "p_p1")
        ok(why and "optin p off" in why and "optin p off" in msg and "optin p off" in msg_p and GC.guard("q-none") is None,
           f"a build / render (its parts too) / export of a video that still holds a creator clip it may not use stops, and says "
           f"how ({msg[:100]})")
        shutil.rmtree(os.path.join(TMP, "projects", "p_p1"), ignore_errors=True)
        os.remove(PJ("parts.json"))
        # ...but a project of its own that only LOOKS like a part (trip_p2 made by hand next to a video "trip", no job.json, no
        # parts.json, its own media folder) keeps its own choice - it never inherits trip's consent (2026-11-12 review)
        TR = lambda *p: os.path.join(TMP, "projects", *p)
        os.makedirs(TR("trip", "media"), exist_ok=True); os.makedirs(TR("trip_p2", "media"), exist_ok=True)
        json.dump({"options": {"creator_gameplay": True, "creator_gameplay_t": time.time()}}, open(TR("trip", "job.json"), "w"))
        json.dump({"1": {"file": "media/shot_1.mp4", "creator": True, "channel": "Chan L"}}, open(TR("trip_p2", "sources.json"), "w"))
        st_tp, why_tp = GC.opt_state("trip_p2"), GC.creator_problem("trip_p2") or ""
        jn = ""
        if os.name == "nt":                               # (a real part's media/ is slice's junction to the video's media: it counts)
            shutil.rmtree(TR("trip_p2", "media"))
            if subprocess.run(["cmd", "/c", "mklink", "/J", TR("trip_p2", "media"), TR("trip", "media")], capture_output=True).returncode == 0:
                jn = GC.opt_state("trip_p2")[0]
                os.rmdir(TR("trip_p2", "media"))          # (the junction only - never through it)
        ok(st_tp == (None, None) and "optin trip_p2 off" in why_tp and "optin trip off" not in why_tp and jn in ("", "video"),
           f"a project named <video>_p2 that is no render part of it keeps its own choice (and the advice names it); a part whose "
           f"media/ is the video's (slice's junction) takes the video's ({st_tp}, {jn!r}, {why_tp[:70]})")
        shutil.rmtree(TR("trip"), ignore_errors=True); shutil.rmtree(TR("trip_p2"), ignore_errors=True)
        # the page pipeline's build shows the guard's reason (s_build's log filter keeps hf_build's "[gta6] ..." stop - 2026-11-12
        # review: the job only said "Composition failed for part 1")
        seen_f, keep_jb = [], (_JOBS.run_proc, _JOBS.stage, _JOBS.clean_parts, _JOBS.n_shots, _JOBS.PROJ)
        try:
            _JOBS.run_proc = lambda j_, args, **k: (seen_f.append((list(args), k.get("filt"))), 0)[1]
            _JOBS.stage, _JOBS.clean_parts, _JOBS.n_shots = (lambda *a, **k: None), (lambda j_: None), (lambda j_: 3)
            _JOBS.PROJ = os.path.join(TMP, "projects")
            os.makedirs(PJ("..", "p_p1", "hf"), exist_ok=True)
            _JOBS.s_build({"slug": "p", "id": "x"})
        finally:
            _JOBS.run_proc, _JOBS.stage, _JOBS.clean_parts, _JOBS.n_shots, _JOBS.PROJ = keep_jb
            shutil.rmtree(os.path.join(TMP, "projects", "p_p1"), ignore_errors=True)
        fb = next((f for a, f in seen_f if "studio.hf_build" in a), None)
        ok(fb is not None and fb("[gta6] shot(s) 1 hold other creators' gameplay, but this video does not allow it") and fb("[hf_build] p_p1")
           and not fb("a plain line"), "the page's build log keeps hf_build's [gta6] stop (why it stopped), not only 'Composition failed'")
        from studio import premiere as _PR
        try:
            _PR._creator_guard("p"); pe = ""
        except _PR.ExportError as e:
            pe = str(e)
        ok("optin p off" in pe, "...the Premiere Pro / CapCut export refuses it too (ExportError, plain words)")
        reg2.pop("3"); json.dump(reg2, open(PJ("sources.json"), "w"))
        # an opt-out that lands while the video renders (2026-11-12 verify): its parts were cut with the clip (their own sources.json
        # lists it, their hf/ re-encoded it) - both joins refuse them, before AND after joining (an opt-out that landed meanwhile: the
        # new final goes), the page's Resume builds them again, and a final joined from them anyway is a stale render
        PP = lambda k_, *p: os.path.join(TMP, "projects", f"p_p{k_}", *p)
        cr_e = {"file": "media/shot_1.mp4", "creator": True, "channel": "Chan L", "url": "u", "platform": "youtube"}
        for k_ in (1, 2):
            os.makedirs(PP(k_, "out"), exist_ok=True); shutil.copy(src, PP(k_, "out", "part.mp4"))
        json.dump({"1": cr_e}, open(PP(1, "sources.json"), "w"))
        json.dump({"2": {"file": "media/shot_2.mp4", "kind": "video"}}, open(PP(2, "sources.json"), "w"))
        json.dump({"parts": 2}, open(PJ("parts.json"), "w"))
        shutil.copy(src, PJ("out", "p.mp4"))              # (a final joined NOW - after the opt-out - from those parts)
        st_j, jp_, sp_ = GC.stale_render("p", PJ("out", "p.mp4")), GC.join_problem("p") or "", GC.stale_parts("p")
        os.remove(PJ("out", "p.mp4"))
        from studio import render_parts as _RP, progress as _PG
        joined, keep_rp = [], (_RP.ROOT, _RP.join_parts, _PG.set)
        try:
            _RP.ROOT, _PG.set = TMP, (lambda *a, **k: None)
            _RP.join_parts = lambda lst, final, *a, **k: (joined.append(final), shutil.copy(src, final))
            rp1 = quiet(_RP.join_and_qc, "p", 2, {"shots": []}, False)[0]
            json.dump({}, open(PP(1, "sources.json"), "w"))   # (clean before the join; the opt-out lands WHILE it runs)
            _RP.join_parts = lambda lst, final, *a, **k: (joined.append(final), shutil.copy(src, final),
                                                          json.dump({"1": cr_e}, open(PP(1, "sources.json"), "w")))
            rp2 = quiet(_RP.join_and_qc, "p", 2, {"shots": []}, False)[0]
        finally:
            _RP.ROOT, _RP.join_parts, _PG.set = keep_rp
        rp_log = open(PJ("render.log"), encoding="utf-8").read() if os.path.exists(PJ("render.log")) else ""
        ok(sp_ == [1] and "render part(s) 1" in jp_ and "render_parts p" in jp_ and st_j and "joined from render part(s) 1" in st_j
           and rp1 is False and rp2 is False and len(joined) == 1 and not os.path.exists(PJ("out", "p.mp4")) and "STOPPED: [gta6]" in rp_log
           and GC.stale_parts("q-none") == [],
           f"an opt-out while the video renders: the part built with the clip is named, render_parts refuses to join it (before - and "
           f"after a join the opt-out landed in: that final goes), a final joined from it anyway is a stale render ({jp_[:90]} | "
           f"{(st_j or '')[:70]})")
        sj, sj_joins = {}, []

        def fake_rp(j_, args, **k):
            if "--join" in args:                          # (the join writes the final; the opt-out lands meanwhile)
                sj_joins.append(len(sj))
                shutil.copy(src, args[-1]); json.dump({"1": cr_e}, open(PP(1, "sources.json"), "w"))
            return 0
        keep_jb2 = (_JOBS.run_proc, _JOBS.PROJ)
        try:
            _JOBS.PROJ, _JOBS.run_proc = os.path.join(TMP, "projects"), fake_rp
            for case in ("before", "after"):
                if case == "after":
                    json.dump({}, open(PP(1, "sources.json"), "w"))
                jj_ = {"slug": "p", "id": "x", "parts": 2,
                       "stages": {k_: {"status": "done", "pct": 100} for k_ in ("fetch", "build", "render", "join")}}
                try:
                    _JOBS.s_join(jj_); sj[case] = ("", jj_)
                except RuntimeError as e:
                    sj[case] = (str(e), jj_)
        finally:
            _JOBS.run_proc, _JOBS.PROJ = keep_jb2
        ok(all(m_.startswith("[gta6] render part(s) 1") and j_["stages"]["build"]["status"] == "pending"
               and j_["stages"]["render"]["status"] == "pending" and j_["stages"]["fetch"]["status"] == "done" for m_, j_ in sj.values())
           and len(sj) == 2 and sj_joins == [1] and not os.path.exists(PJ("out", "p.mp4")),
           f"...the page's join (s_join) refuses them too - before, and after a join the opt-out landed in (its final goes) - and its "
           f"build + render go back to pending: Resume cuts the parts again from the cleaned plan ({sj.get('after', ('',))[0][:80]})")
        for k_ in (1, 2):
            shutil.rmtree(PP(k_), ignore_errors=True)
        for f_ in ("parts.json", "render.log", "job.log"):
            if os.path.exists(PJ(f_)):
                os.remove(PJ(f_))
        # the page's Premiere Pro / CapCut buttons never hand out an export made before the opt-out (2026-11-12 verify: the manifest
        # still matched the unchanged render, so the old zip with the clip stayed "ready")
        from flask import Flask as _Flask
        from app import premiere_api as _PA, capcut_api as _CA
        from studio import capcut as _CC
        shutil.copy(src, PJ("out", "p_old.mp4")); os.utime(PJ("out", "p_old.mp4"), (now_ - 5, now_ - 5))   # (rendered with the clip)
        shutil.copy(src, PJ("out", "p_new.mp4")); os.utime(PJ("out", "p_new.mp4"), (time.time() + 5, time.time() + 5))
        keep_pa = (_PR.PROJ, _PR.status_of, _CC.latest)
        try:
            _PR.PROJ = os.path.join(TMP, "projects")
            _PR.status_of = lambda rel, out=None: {"bytes": 1, "video": rel}
            _CC.latest = lambda rel: {"name": "p", "kit": TMP}
            fpa = _Flask("g6pa"); fpa.register_blueprint(_PA.bp); fpa.register_blueprint(_CA.bp)
            cpa = fpa.test_client()
            pa_old = cpa.get("/api/premiere?video=p/out/p_old.mp4").get_json() or {}   # (GET: a POST would start a real build)
            pa_zip = cpa.get("/api/premiere/zip?video=p/out/p_old.mp4").status_code
            pa_show = cpa.post("/api/premiere/show", json={"video": "p/out/p_old.mp4"}).status_code
            cc_old = cpa.get("/api/capcut?video=p/out/p_old.mp4").get_json() or {}
            cc_show = cpa.post("/api/capcut/show", json={"video": "p/out/p_old.mp4"}).status_code
            pa_new = cpa.get("/api/premiere?video=p/out/p_new.mp4").get_json() or {}
            cc_new = cpa.get("/api/capcut?video=p/out/p_new.mp4").get_json() or {}
        finally:
            _PR.PROJ, _PR.status_of, _CC.latest = keep_pa
            with _PA._LOCK:
                _PA._STATE.clear()
            for f_ in ("p_old.mp4", "p_new.mp4"):
                os.remove(PJ("out", f_))
        ok(pa_old.get("state") == "error" and "render the video again" in pa_old.get("error", "") and pa_zip == 404 and pa_show == 404
           and cc_old.get("state") == "error" and "render the video again" in cc_old.get("error", "") and cc_show == 404
           and pa_new.get("state") == "ready" and cc_new.get("state") == "ready",
           f"the page's Download for Premiere Pro / Open in CapCut: an export made from a render older than the opt-out is not 'ready', "
           f"not streamed, not opened - one of the new render is ({pa_old.get('error', '')[:80]})")
        quiet(GC.optin, "p", True)
        ok(GC.opted_in("p") and GC.opt_state("p")[0] == "video", "...`optin p on` brings them back (this video's own choice)")
        json.dump({"options": {"script_id": SID2}}, open(PJ("job.json"), "w"))
        ok(not GC.opted_in("p"), "a video of a script nobody chose it for: not allowed")
        json.dump({"options": {"script_id": SID}}, open(PJ("job.json"), "w"))
        _r, o_ns = quiet(GC.consent, "no-such-script", True)
        ok(_r is False and "not recorded" in o_ns, "a choice for a script that does not exist is not recorded (said)")
        # a bare `optin <x>` only SAYS the choice - it records nothing (2026-11-12 review: it turned other creators' clips ON with no
        # confirmation, and the tool's own advice printed that bare form)
        jb0 = open(PJ("job.json"), encoding="utf-8").read()
        _r, o_b1 = quiet(G.main, ["optin", SID5])
        _r, o_b2 = quiet(G.main, ["optin", "p"])
        ok(not G.cap_state(SID5).get("consent") and not GC.script_consent(SID5) and "not chosen" in o_b1 and f"optin {SID5} on | off" in o_b1
           and open(PJ("job.json"), encoding="utf-8").read() == jb0 and f"script {SID}" in o_b2 and "ALLOWED" in o_b2
           and refused(G.main, ["optin", "p", "maybe"])[0].startswith("usage"),
           f"a bare optin says the choice as it is (a script / a video) and records nothing; on / off must be said ({o_b1.strip()[:90]})")
        # the page's Turn off AFTER a video's own yes (optin <slug> on): the later choice wins - its clips go too (2026-11-12 review: the
        # page said "only your own recordings" while that video kept them and its build / exports passed)
        SID6 = "1112-ffffff"
        os.makedirs(SC.D("scripts", SID6), exist_ok=True)            # (no meta.json: never the page's newest checklist)
        quiet(GC.consent, SID6, True)
        PV = lambda *p: os.path.join(TMP, "projects", "pv", *p)
        os.makedirs(PV("media"), exist_ok=True)
        json.dump({"options": {"script_id": SID6}}, open(PV("job.json"), "w"))
        json.dump({"shots": [{"id": 1, "start": 0, "kind": "image"}]}, open(PV("plan.json"), "w"))
        shutil.copy(src, PV("media", "shot_1.mp4"))
        json.dump({"1": {"file": "media/shot_1.mp4", "kind": "video", "creator": True, "channel": "Chan L", "kind_was": "image",
                         "credit": "Gameplay: Chan L (YouTube)"}}, open(PV("sources.json"), "w"))
        os.makedirs(PV("out"), exist_ok=True)
        now_ = time.time()
        os.utime(PV("media", "shot_1.mp4"), (now_ - 10, now_ - 10))
        shutil.copy(src, PV("out", "pv.mp4")); os.utime(PV("out", "pv.mp4"), (now_ - 5, now_ - 5))   # (rendered with the clip)
        quiet(GC.optin, "pv", True)
        time.sleep(0.02)
        _r, o_off6 = quiet(GC.consent, SID6, False, via="page")
        ok(GC.opt_state("pv")[0] is None and not (G._j(PV("sources.json"), {}) or {}) and not os.path.exists(PV("media", "shot_1.mp4"))
           and (G._j(PV("plan.json"), {}) or {}).get("shots", [{}])[0].get("kind") == "image" and GC.creator_problem("pv") is None
           and "taken out of shot(s) 1" in o_off6 and GC.stale_renders_of(SID6) == [{"slug": "pv", "title": "pv"}],
           f"Turn off for a script after one of its videos opted in itself: the later choice wins - that video's clips go too, and its "
           f"render made with them is named ({o_off6[-120:]})")
        quiet(GC.optin, "pv", True)
        ok(GC.opt_state("pv")[0] == "video", "...and a yes for that one video AFTER the Turn off wins again (the later choice)")

        # ---- 6. Claude's find requests: saved (with their game), listed, run by findshots, cleared; take only on the member's yes
        req = GC.find_request(SID2, ["2"], by="page")
        ok(list(req) == ["cue02"] and req["cue02"]["by"] == "page" and "game" not in req["cue02"] and GC.find_requests(SID2)["cue02"]["done"] is False,
           "Let Claude find it: a request on the script's capture data")
        req = GC.find_request(SID2, missing=True)
        ok(set(req) == {"cue01", "cue02"}, f"Find all my missing shots: every shot not recorded yet ({sorted(req)})")
        msg, _c = refused(GC.find_request, SID2, ["cue09"])
        ok("no shot" in msg, "a shot that is not on the list is refused")
        n_s = [0]

        def fake_search(q, n, sp=None):
            n_s[0] += 1
            calls["sp"] = sp
            if calls.get("during"):                      # the page saves / clears requests while findshots runs (another process)
                calls.pop("during")()
            return calls.get("ents", [{"vid": "BBBBBBBBBBB", "title": "The old pier at sunset - GTA 5", "channel": "Chan F", "duration": 600, "views": 9}])
        GC._search = fake_search
        GC._sources = lambda vid: (([(30.0 + i * 0.4, w) for i, w in enumerate("now look at the old pier at sunset here".split())]),
                                   dict({"title": f"video {vid}", "channel": "Chan F", "duration": 600, "chapters": [], "heatmap": None},
                                        **calls.get("meta", {}).get(vid, {})))

        def fake_cdl(vid, a, b, out):
            calls.setdefault("cdl", []).append(vid); shutil.copy(src, out); return {"window": [a, b]}
        GC._download = fake_cdl
        fs0, of0 = quiet(GC.findshots, SID2)
        rq0 = GC.find_requests(SID2)
        ok(n_s[0] >= 2 and calls.get("sp") is None and "isn't out yet" in of0 and "left out" in of0 and set(rq0) == {"cue01", "cue02"}
           and all(v.get("looked") for v in rq0.values()) and not any(v.get("done") for v in rq0.values()),
           f"findshots for GTA 6 BEFORE launch runs now (2026-11-17): one plain note, no upload-date filter, the title checks still "
           f"leave a GTA 5 video out; both requests marked looked, none done ({n_s[0]} searches)")
        GC.find_request(SID2, ["2"], by="page", game="gta5")          # (the page's list on Game = GTA 5: the rehearsal's request)
        ok(GC.find_requests(SID2)["cue02"].get("game") == "gta5" and set(GC.find_requests(SID2, "gta5")) == {"cue02"},
           "a request made on the GTA 5 list carries its game")
        fs1, of1 = quiet(GC.findshots, SID2)
        f2 = ((fs1.get(SID2) or {}).get("cue02") or [{}])[0]
        ok(n_s[0] >= 3 and f2.get("vid") == "BBBBBBBBBBB" and "FIND " in of1 and "sheet:" in of1 and "isn't out yet" in of1
           and f"cuefind take {f2.get('id')} --cue cue02 --from 9 --to 17 --script {SID2} --game gta5" in of1
           and GC.OPT_NOTICE in of1 and "ASK the member" in of1 and "--member-said-yes" in of1 and "LOOK at every sheet" in of1
           and "--member-said-yes" not in of1.split("take: ")[-1].split("\n")[0],
           f"findshots runs each request on its own game's list: the GTA 5 one today (each find with its sheet and the exact take command - "
           f"never with the yes flag), the GTA 6 one runs too (before launch: its plain note); ask the member before a find goes in "
           f"({of1[-400:]})")
        rq = GC.find_requests(SID2, "gta5")
        ok(rq["cue02"].get("looked") and rq["cue02"].get("finds") == [f2.get("id")] and not rq["cue02"]["done"] and "cue01" in GC.find_requests(SID2),
           "...the request is marked looked, with its finds (the GTA 6 one kept as it was)")
        msg, _c = refused(GC.take, f2["id"], "cue02", 9.0, 17.0, SID2, "gta6", False)
        ok("never taken as GTA 6" in msg, f"take never relabels a find: a GTA 5 find is no GTA 6 footage ({msg[:80]})")
        msg, _c = refused(GC.take, f2["id"], "cue01", 9.0, 17.0, SID5, "gta5", False)
        ok("ASK the member" in msg and not GC.script_consent(SID5),
           f"take for a script the member did not choose it for (no consent, no find request of theirs): refused - ask first ({msg[:80]})")
        gid_f, _o = quiet(GC.take, f2["id"], "cue02", 9.0, 17.0, SID2, "gta5", False)
        mf = (G._j(os.path.join(G.GP_D, gid_f, "meta.json"), {}) or {}).get("creator") or {}
        ok(mf.get("via") == "find" and mf.get("checked") is True and GC.script_consent(SID2)
           and (G.cap_state(SID2).get("consent") or {}).get("via") == "find request" and GC.find_requests(SID2, "gta5")["cue02"]["done"],
           "a find Claude takes for a shot the member asked about on the page: a recording via find (looked at), their choice recorded "
           "from that request, the request done")
        _r, of2 = quiet(GC.findshots, SID2, game="gta5", cue="cue02")
        ok("FIND " in of2 and "already found" in of2, "findshots --cue N looks at that one shot again on demand (its finds kept, none twice)")
        # the page saves / clears requests while findshots runs: the end result keeps them (2026-11-12: the reviewers' race)
        GC.find_request(SID2, ["cue02"], on=False)
        GC.find_request(SID2, ["cue01"], by="page", game="gta5")
        calls["during"] = lambda: (GC.find_request(SID2, ["cue02"], by="page", game="gta5"), GC.find_request(SID2, ["cue01"], on=False))
        quiet(GC.findshots, SID2, game="gta5")
        rr = GC.find_requests(SID2, "gta5")
        ok("cue01" not in rr and "cue02" in rr and not rr["cue02"].get("looked"),
           f"...a request the member cleared meanwhile stays cleared, one they made meanwhile stays (not marked looked) ({sorted(rr)})")
        GC.find_request(SID2, ["cue01", "cue02"], on=False)
        ok(not GC.find_requests(SID2, "gta5"), "the requests cleared (the page's Don't look)")
        GC.find_request(SID2, ["cue01", "cue02"], on=False)
        _r, of3 = quiet(GC.findshots)
        ok("no shots to find" in of3, "findshots with no request: says where to ask for one")
        ok(GC.cue_query({"what": "the UFO over Mount Chiliad at night, wide (HOOK)", "where": "TBD - found on launch day"}) == "UFO Mount Chiliad night",
           "a shot's words for the search: its subject (framing, the line kind and small words out, a TBD place left out)")
        # the member turns it off for a script: link / take never turn it on again by themselves
        GC.find_request(SID, ["cue02"], by="page")
        _r, oo = quiet(GC.optin, SID, False)
        msg, code = refused(GL.link, f"https://youtu.be/{YT}?t=5", "cue02", script=SID, game="gta5", tag=False)
        ok(GC.consent_off(SID) and not GC.script_consent(SID) and not GC.find_requests(SID) and code == "consent" and "turned OFF" in msg,
           f"optin <script id> off: their choice off for its videos, its find requests cleared, a link refused until they say yes ({msg[:70]})")
        # ...the shot list itself (CAPTURE.md, find_request --missing, findshots --all, a request's "done") too: their clip is "unused",
        # not recorded (2026-11-12 review: only the page's chip knew)
        cap_o = G.capture(SID, "gta5")
        c1o = next((i for i in cap_o["cues"] if i["cue"] == "cue01"), {})
        cmd_o = open(SC.D("scripts", SID, "CAPTURE.md"), encoding="utf-8").read()
        ok(c1o.get("recorded") == [] and c1o.get("unused") == [r1["gid"]] and "## [ ] cue01" in cmd_o and f"not used: {r1['gid']}" in cmd_o
           and cap_o["done"] == sum(1 for i in cap_o["cues"] if i["recorded"]),
           f"after Turn off the shot list counts a shot with only another creator's clip as not recorded (CAPTURE.md: [ ], 'not used') "
           f"({ {k: c1o.get(k) for k in ('recorded', 'unused')} })")
        # ...the checklist then counts another creator's clip as NOT recorded ("Not used"), and findshots never asks to look at one
        G._CAPV.update(key=None, val=None)
        cvo = G.capture_view("gta5") or {}
        co1 = next((c for c in cvo.get("cues", []) if c["cue"] == "cue01"), {})
        mp1 = os.path.join(G.GP_D, r1["gid"], "meta.json")
        m_r1 = G._j(mp1, {}) or {}
        m_r1["creator"]["checked"] = False; json.dump(m_r1, open(mp1, "w"))        # (as if its look were still pending)
        _r, olk2 = quiet(GC.findshots)
        m_r1["creator"]["checked"] = True; json.dump(m_r1, open(mp1, "w"))
        G._CAPV.update(key=None, val=None)
        ok(cvo.get("consent_off") and co1.get("src") == "off" and co1.get("recorded") is False and co1.get("channel") == "Chan L"
           and cvo.get("done") == sum(1 for c in cvo.get("cues", []) if c.get("recorded")) and r1["gid"] not in olk2,
           f"after Turn off the checklist's row with only another creator's clip is not recorded (chip: not used), the count follows, "
           f"and findshots never asks to look at that script's links ({co1}, done {cvo.get('done')})")
        _r, oo2 = quiet(GL.link, f"https://youtu.be/{YT}?t=5", "cue02", script=SID, game="gta5", tag=False, member_yes=True)
        ok(GC.script_consent(SID) and (G.cap_state(SID).get("consent") or {}).get("via") == "console",
           "...their yes in chat (--member-said-yes) turns it on again")
        G.gameplay_remove(_r["gid"])
        # another creator's clip taken with NO script (for one video that opted in itself - cuefind's take without --script) counts on
        # no script's shot list: it never ticks a consenting script's cue (no video of that script may show it), nor shows "not used"
        # on a script nobody turned off (2026-11-12 verify)
        cap_b = {i["cue"]: (list(i["recorded"]), list(i.get("unused", []))) for i in G.capture(SID, "gta5", write_files=False)["cues"]}
        cap_b5 = {i["cue"]: (list(i["recorded"]), list(i.get("unused", []))) for i in G.capture(SID5, "gta5", write_files=False)["cues"]}
        nos = os.path.join(TMP, "noscript_cue02.mp4")
        shutil.copy(src, nos)
        gid_ns = G.gameplay_add(nos, name="cue02 from a find", game="gta5", cue="cue02",
                                creator={"channel": "Chan N", "url": "u", "title": "t", "vid": "NNNNNNNNNNN", "t": 1.0, "via": "find", "checked": True})
        cap_a = {i["cue"]: (list(i["recorded"]), list(i.get("unused", []))) for i in G.capture(SID, "gta5", write_files=False)["cues"]}
        cap_a5 = {i["cue"]: (list(i["recorded"]), list(i.get("unused", []))) for i in G.capture(SID5, "gta5", write_files=False)["cues"]}
        G.gameplay_remove(gid_ns)
        ok(GC.script_consent(SID) and not GC.script_consent(SID5) and cap_a == cap_b and cap_a5 == cap_b5 and "cue02" in cap_a,
           f"another creator's clip with no script ticks no script's shot (a consenting one: no video of it may show it) and shows "
           f"no 'not used' on a script nobody turned off ({cap_a.get('cue02')}, {cap_a5.get('cue02')})")

        # ---- 7. after the release day: GTA 6 real gameplay only, the newest first
        day("2026-11-25")
        ok(GC.launched() and GC.gta6_refusal("GTA 6 - Vice City beach at sunset (4K gameplay)", "20261120") is None,
           "after launch a real upload passes")
        why = {t_: GC.gta6_refusal(t_, "20261121") for t_ in ("GTA 6 LEAKED gameplay", "GTA 6 map in GTA 5", "GTA 6 graphics mod",
                                                               "Fan-made GTA 6 trailer", "GTA 6 concept", "GTA 6 remake in Unreal Engine 5")}
        ok(all(why.values()), f"...a leak, GTA 6 in GTA 5, a mod, a fan-made / concept / remake video never is ({ {k: bool(v) for k, v in why.items()} })")
        rev = ("GTA 5 Free Roam Gameplay No Commentary", "GTA 6 vs GTA 5 - side by side comparison", "GTA 6 in Roblox is INSANE",
               "GTA 6 map on FiveM", "GTA 6 leaker shows new gameplay", "GTA 6 Trailer 3 breakdown", "Grand Theft Auto V - Vice City drive",
               "GTA 6 PS4 gameplay (emulator)", "GTA 6 RP server first look", "GTA 6 modded money glitch")
        why2 = {t_: GC.gta6_check(t_, "20261121") for t_ in rev}
        ok(all(why2.values()) and GC.gta6_check("GTA VI: 20 minutes of free roam in Leonida", "20261121") is None
           and GC.gta6_check("GTA 6: Lucia vs the police (5 star chase)", "20261121") is None,
           f"...nor GTA 5 footage, a comparison, Roblox / FiveM / RP, a leaker, a trailer breakdown, an emulator - real ones pass "
           f"(an in-game 'Lucia vs the police' too) "
           f"({ {k: (v or [None])[0] for k, v in why2.items()} })")
        rev2 = ("GTA Vice City Definitive Edition - Ocean Beach at sunset", "GTA: Vice City Stories - free roam", "GTA 2 - full playthrough",
                "GTA 6 vs GTA Vice City - the same beach", "GTA 6 vs Cyberpunk 2077 - graphics", "GTA 6 vs Watch Dogs Legion",
                "Mafia: The Old Country - free roam 4K", "GTA 6 gameplay #gta6leaks", "GTA6LEAKED footage", "GTA 6 data-mined beta map",
                "GTA 6 filtración - gameplay", "GTA 6 PC gameplay ultra settings")
        why3 = {t_: (GC.gta6_check(t_, "20261121") or [None])[0] for t_ in rev2}
        fine = ("GTA 6 - taking down the mafia boss", "GTA: 1 hour of Leonida free roam", "Vice City at night - GTA 6 gameplay 4K",
                "GTA 6 bleak ending - no commentary", "Lucia escapes the cops - GTA 6 free roam")
        ok(all(why3.values()) and all(GC.gta6_check(t_, "20261121") is None for t_ in fine),
           f"...nor the 2002 Vice City (Definitive Edition, Stories), GTA 2, 'vs' another game, Mafia, a glued / data-mined / Spanish "
           f"leak, PC footage (GTA 6 is console-only) - while a real title that says 'mafia', 'Vice City' or 'bleak' passes ({why3})")
        ok(GC.gta6_check("GTA 6 gameplay", None, None, need_date=True) is None and GC.gta6_check("GTA 6 gameplay", None, None) is None,
           "...a video page whose upload day cannot be read is no longer refused (2026-11-17: its title decides; Claude looks at it)")
        ok(GC.gta6_refusal("GTA 6 Vice City", "20261001") is None and GC.gta6_date_note("20261001")
           and GC.gta6_date_note(None, time.mktime((2026, 11, 10, 12, 0, 0, 0, 0, -1)), 1)
           and not GC.gta6_date_note(None, time.mktime((2026, 11, 18, 12, 0, 0, 0, 0, -1)), 1),
           "...an upload from before the release day is never refused - only a note for Claude's look (a search's approximate date "
           "gets a day of doubt)")
        ts = lambda d_: time.mktime((2026, 11, d_, 12, 0, 0, 0, 0, -1))
        calls["ents"] = [{"vid": "LLLLLLLLLLL", "title": "GTA 6 LEAKED pier", "channel": "L", "duration": 600, "views": 1, "ts": ts(21)},
                         {"vid": "OOOOOOOOOOO", "title": "GTA 6 old pier sunset", "channel": "O", "duration": 600, "views": 1, "ts": ts(5)},
                         {"vid": "AAAAAAAAAAA", "title": "GTA 6 old pier sunset gameplay", "channel": "A", "duration": 600, "views": 1, "ts": ts(20)},
                         {"vid": "NNNNNNNNNNN", "title": "GTA 6 old pier sunset", "channel": "N", "duration": 600, "views": 1, "ts": ts(24)},
                         {"vid": "MMMMMMMMMMM", "title": "GTA 6 old pier sunset", "channel": "M", "duration": 600, "views": 1, "ts": ts(22)},
                         {"vid": "GGGGGGGGGGG", "title": "GTA 5 old pier sunset", "channel": "G", "duration": 600, "views": 1, "ts": ts(23)}]
        calls["meta"] = {"MMMMMMMMMMM": {"upload_date": "20261030"}, "NNNNNNNNNNN": {"upload_date": "20261124"},
                         "AAAAAAAAAAA": {"upload_date": "20261120"}}
        calls["cdl"] = []
        f6, o6 = quiet(GC.cuefind, "the old pier at sunset", "gta6", 3)
        fm = next((f_ for f_ in f6 if f_.get("vid") == "MMMMMMMMMMM"), {})
        ok(calls.get("sp") == GC.SP_WEEK and calls["cdl"][:3] == ["NNNNNNNNNNN", "MMMMMMMMMMM", "AAAAAAAAAAA"]
           and "LLLLLLLLLLL" not in calls["cdl"] and "OOOOOOOOOOO" not in calls["cdl"] and "GGGGGGGGGGG" not in calls["cdl"]
           and o6.count("left out") >= 2 and "before GTA 6 came out" in str(fm.get("note")) and "before GTA 6 came out" in o6
           and not any(f_.get("note") for f_ in f6 if f_.get("vid") != "MMMMMMMMMMM"),
           f"cuefind --game gta6 after launch: this week's filter, no leak / GTA 5 title, the newest first - an upload from before the "
           f"release day (its page's date) is found with a note for Claude's look, never left out ({calls['cdl']}, {calls.get('sp')})")
        calls["info"] = {"upload_date": "20261001", "title": "GTA 6 - the UFO at night"}
        r_early, o_early = quiet(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, tag=False)
        cr_e = (G._j(os.path.join(G.GP_D, r_early["gid"], "meta.json"), {}) or {}).get("creator") or {}
        ok(cr_e.get("checked") is False and cr_e.get("uploaded") == "2026-10-01" and "before GTA 6 came out" in str(cr_e.get("note"))
           and "before GTA 6 came out" in o_early,
           f"a GTA 6 link uploaded before the release day goes (2026-11-17: never refused for its date) - its clip carries the note "
           f"for Claude's look, said ({cr_e.get('note')})")
        G.gameplay_remove(r_early["gid"])
        calls["info"] = {"upload_date": "20261121", "title": "GTA 6 PC mod showcase"}
        ok(refused(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, tag=False)[1] == "not_real", "...a mod / leak / fan-made one too")
        calls["info"] = {"upload_date": "20261121", "title": "GTA 5 free roam gameplay"}
        ok(refused(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, tag=False)[1] == "other_game", "...and GTA 5 footage sent as GTA 6")
        calls["info"] = {"upload_date": None, "title": "GTA 6 - the UFO at night"}
        r_nd = quiet(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, tag=False)[0]
        cr_nd = (G._j(os.path.join(G.GP_D, r_nd["gid"], "meta.json"), {}) or {}).get("creator") or {}
        ok(r_nd.get("gid") and "note" not in cr_nd and "uploaded" not in cr_nd and cr_nd.get("checked") is False,
           "...and a video page whose upload day cannot be read goes too (no note: nothing to say; Claude still looks)")
        G.gameplay_remove(r_nd["gid"])
        # launch day: a creator in Asia / Oceania uploads in the launch morning - the day before in UTC (2026-11-12 review)
        day("2026-11-19")
        calls["info"] = {"upload_date": "20261118", "timestamp": utc(2026, 11, 18, 23, 30), "title": "GTA 6 - first 20 minutes of gameplay"}
        r_eve = quiet(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, tag=False)[0]
        calls["info"] = {"upload_date": "20261118", "title": "GTA 6 - first 20 minutes of gameplay"}
        r_eve2 = quiet(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, tag=False)[0]
        calls["info"] = {"upload_date": "20261118", "timestamp": utc(2026, 11, 18, 5, 0), "title": "GTA 6 - first 20 minutes of gameplay"}
        r_pre = quiet(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, tag=False)[0]
        nt_ = lambda r_: ((G._j(os.path.join(G.GP_D, r_["gid"], "meta.json"), {}) or {}).get("creator") or {}).get("note")
        ok(r_eve.get("gid") and r_eve2.get("gid") and r_pre.get("gid") and not nt_(r_eve) and not nt_(r_eve2)
           and "before GTA 6 came out" in str(nt_(r_pre)),
           f"launch morning in Asia / Oceania (18 Nov 23:30 UTC, or a bare UTC day of 18 Nov) is real gameplay - no note; 18 Nov 05:00 "
           f"UTC - before the first unlock (midnight in UTC+14) - goes too, with the note for Claude's look ({nt_(r_pre)})")
        G.gameplay_remove(r_eve["gid"]); G.gameplay_remove(r_eve2["gid"]); G.gameplay_remove(r_pre["gid"])
        day("2026-11-25")
        calls["info"] = {"upload_date": "20261121", "title": "GTA 6 - the UFO at night"}
        r6 = quiet(GL.link, f"https://youtu.be/{YT}?t=50", 1, script=SID, tag=False)[0]
        m6 = G._j(os.path.join(G.GP_D, r6["gid"], "meta.json"), {}) or {}
        cv = G.capture_view() or {}
        c1 = next((c for c in cv.get("cues", []) if c["cue"] == "cue01"), {})
        ok("game" not in m6 and (m6.get("creator") or {}).get("uploaded") == "2026-11-21" and c1.get("recorded") and c1.get("src") == "link"
           and c1.get("channel") == "Chan L" and c1.get("checked") is False and cv.get("consent") is True,
           f"a real GTA 6 link after launch: a GTA 6 recording; the page's checklist row says 'from a link: Chan L - Claude checks it' ({c1})")
        # the GTA 6 Shorts pool: another creator's clip only when the Short allows it, then credited (2026-11-12 review)
        tags(r6["gid"], [{"a": 0, "b": 6.0, "d": "a UFO hovering at night", "tags": ["ufo"], "violence": 0}])
        G.gameplay_ok(r6["gid"], say=lambda *a, **k: None)
        os.makedirs(os.path.join(TMP, "projects", "short1"), exist_ok=True)
        pl0, opl0 = quiet(G.pool, "short1", "UFO night", 2)
        quiet(GC.optin, "short1", True)
        pl1, opl1 = quiet(G.pool, "short1", "UFO night", 2)
        pj = G._j(os.path.join(TMP, "projects", "short1", "pool", "gta6_pool.json"), []) or []
        ok(not pl0 and "left out of the pool" in opl0 and pl1 and pj and pj[0].get("creator") is True and pj[0].get("channel") == "Chan L"
           and pj[0].get("credit") == "Gameplay: Chan L (YouTube)" and "&t=" in pj[0].get("url", "") and "Gameplay: Chan L (YouTube)" in opl1,
           "the Shorts pool: another creator's clip only in a Short that allows it - then with its channel, link and credit (said)")
        # ...its credit reaches the Shorts engine's list and the exports' CREDITS.txt; an opt-out after pool wins (2026-11-12 review)
        PS = lambda *p: os.path.join(TMP, "projects", "short1", *p)
        cr_rel = [GC.pool_rel(e) for e in pj if e.get("creator") is True]
        json.dump({"format": "fact", "shots": [{"src": cr_rel[0]}, {"src": "clips/x.mp4"}]}, open(PS("shorts.json"), "w"))
        from studio import clipper as _CL, shorts as _SH
        keep_cl = _CL.PROJ
        try:
            _CL.PROJ = os.path.join(TMP, "projects")
            co = _SH.credits_of("short1")
        finally:
            _CL.PROJ = keep_cl
        ok(cr_rel and pj[0].get("file") == "pool/gta6_1.mp4" and co.get(cr_rel[0], "").startswith("Gameplay: Chan L (YouTube) - https://")
           and "Gameplay: Chan L (YouTube)" in _PR.credits(types.SimpleNamespace(       # (the real CREDITS.txt writer of both exports)
               sd=False, S=types.SimpleNamespace(SD=lambda *a: PS("no_sd", *a)),
               job=types.SimpleNamespace(title="UFO night", rel="short1", P=PS, clip=False, sslug="short1"))),
           f"...the pool clip's credit is in the Shorts engine's credit list (its QC) and the Premiere / CapCut CREDITS.txt ({co})")
        jj = G._j(PS("job.json"), {}) or {}
        jj.setdefault("options", {})["creator_gameplay"] = False; json.dump(jj, open(PS("job.json"), "w"))   # (an opt-out whose drop never ran)
        why_s, msg_b, pe_s = GC.creator_problem("short1"), "", ""
        try:
            _CL.PROJ = os.path.join(TMP, "projects")
            _SH.build("short1")
        except SystemExit as e:
            msg_b = str(e)
        finally:
            _CL.PROJ = keep_cl
        try:
            _PR._creator_guard("short1")
        except _PR.ExportError as e:
            pe_s = str(e)
        ok(why_s and cr_rel[0] in why_s and "optin short1 off" in why_s and "optin short1 off" in msg_b and "optin short1 off" in pe_s,
           f"a Short whose pool still holds a creator clip it may not use: the Shorts build and the Premiere / CapCut exports stop, and say "
           f"how ({msg_b[:90]})")
        os.makedirs(PS("hf_short", "media"), exist_ok=True)              # (a build made before the opt-out: its own cut of the pool clip)
        json.dump({"fps": 30, "total": 4.0}, open(PS("hf_short", "short.json"), "w"))
        shutil.copy(src, PS("hf_short", "media", "x1_gta6_1.mp4"))
        _r, o_soff = quiet(GC.optin, "short1", False)
        pj2 = G._j(PS("pool", "gta6_pool.json"), []) or []
        ok(not os.path.exists(PS(*cr_rel[0].split("/"))) and not any(e.get("creator") for e in pj2) and GC.creator_problem("short1") is None
           and "taken out of the Short's pool" in o_soff and "shorts.json shot(s) 0" in o_soff,
           f"optin short1 off: the pool's creator clip goes (its file + its gta6_pool.json entry), the shot that played it is named ({o_soff[-150:]})")
        try:
            _CL.PROJ = os.path.join(TMP, "projects")
            rs_msg = refused(_SH.render, "short1")[0]
        finally:
            _CL.PROJ = keep_cl
        ok(not os.path.exists(PS("hf_short")) and rs_msg == "build first" and "python -m studio.shorts build short1 again" in o_soff,
           f"...and the Short's build made before it goes too (hf_short/media held its own cut of the clip): the render says 'build "
           f"first', never the old build ({rs_msg!r})")
        # ...also when Windows keeps the folder (a render reading it): its build mark short.json goes first, so it never renders as built
        P2 = lambda *p: os.path.join(TMP, "projects", "short2", *p)
        os.makedirs(P2("pool"), exist_ok=True); os.makedirs(P2("hf_short", "media"), exist_ok=True)
        shutil.copy(src, P2("pool", "gta6_1.mp4")); shutil.copy(src, P2("hf_short", "media", "x1_gta6_1.mp4"))
        json.dump([{"file": "pool/gta6_1.mp4", "creator": True, "channel": "Chan L"}], open(P2("pool", "gta6_pool.json"), "w"))
        json.dump({"fps": 30, "total": 4.0}, open(P2("hf_short", "short.json"), "w"))
        json.dump({"options": {"creator_gameplay": False}}, open(P2("job.json"), "w"))
        keep_rt = GC.shutil.rmtree
        try:
            GC.shutil.rmtree = lambda *a, **k: None       # (the locked folder stays)
            quiet(GC.drop_creator_shots, "short2")
        finally:
            GC.shutil.rmtree = keep_rt
        try:
            _CL.PROJ = os.path.join(TMP, "projects")
            rs2 = refused(_SH.render, "short2")[0]
        finally:
            _CL.PROJ = keep_cl
        ok(rs2 == "build first" and not os.path.exists(P2("hf_short", "short.json")),
           f"...a locked hf_short/ (its media still there): its short.json goes first - the render still says 'build first' ({rs2!r})")
        shutil.rmtree(P2(), ignore_errors=True)
        # the Shorts Studio / Head Cast desks deliver with app.shorts_req add / done: a Short rendered before its opt-out is refused there
        # too, nothing saved (2026-11-12 verify: it was delivered), a new render goes out
        from app import reqtool as _RQ
        RQ = lambda *p: os.path.join(TMP, "projects", *p)
        os.makedirs(RQ("rq", "out"), exist_ok=True); os.makedirs(RQ("rq_1", "out"), exist_ok=True)
        jrq = {"slug": "rq", "kind": "shorts", "title": "UFO night", "status": "running", "stage": "make", "created": 1,
               "stages": {"make": {"label": "Make", "status": "running", "pct": 10}}}
        json.dump(jrq, open(RQ("rq", "job.json"), "w"))
        t_rq = time.time()
        json.dump({"events": [{"t": t_rq, "since": t_rq - 100, "what": ["pool/gta6_1.mp4"], "why": "x"}]}, open(RQ("rq_1", GC.OPTOUT_F), "w"))
        shutil.copy(src, RQ("rq_1", "out", "short.mp4")); os.utime(RQ("rq_1", "out", "short.mp4"), (t_rq - 50, t_rq - 50))
        keep_rq = _RQ.PROJ
        try:
            _RQ.PROJ = os.path.join(TMP, "projects")
            fr_ = lambda j_: ""
            rq_done = refused(_RQ.main, "shorts", ["done", "rq"], fr_, "app.shorts_req")[0]
            rq_add = refused(_RQ.main, "shorts", ["add", "rq", "rq_1/out/short.mp4"], fr_, "app.shorts_req")[0]
            jrq_after = G._j(RQ("rq", "job.json"), {}) or {}
            os.utime(RQ("rq_1", "out", "short.mp4"), (t_rq + 5, t_rq + 5))      # (rendered again after the opt-out)
            rq_ok = refused(_RQ.main, "shorts", ["done", "rq"], fr_, "app.shorts_req")[0]
        finally:
            _RQ.PROJ = keep_rq
        ok("is not delivered" in rq_done and "rq_1/out/short.mp4" in rq_done and "render the video again" in rq_done
           and "is not delivered" in rq_add and jrq_after.get("status") == "running" and not jrq_after.get("videos")
           and rq_ok == "" and (G._j(RQ("rq", "job.json"), {}) or {}).get("status") == "done",
           f"app.shorts_req done / add refuse a Short rendered before its opt-out (nothing saved) - a new render is delivered ({rq_done[:110]})")
        shutil.rmtree(RQ("rq"), ignore_errors=True); shutil.rmtree(RQ("rq_1"), ignore_errors=True)
        open(PS("pool", "gta6_7.mp4"), "wb").write(b"x")          # (an earlier, longer pool's leftover)
        pl2, opl2 = quiet(G.pool, "short1", "UFO night", 2)
        ok(not os.path.exists(PS("pool", "gta6_7.mp4")) and not any(e.get("creator") for e in pl2) and "left out of the pool" in opl2,
           "pool again after the opt-out: no creator clip, and no clip of an earlier pool left on disk unlisted and uncredited")
        # the member's own clip that fits comes before a creator's clip of the same thing - strictly, not by a weight (2026-11-12
        # review: x1.35 / x1.15 let a closer-worded creator clip go first in the pool and on a word-matched line)
        quiet(GC.optin, "short1", True)
        tags(r6["gid"], [{"a": 0, "b": 6.0, "d": "a UFO hovering over the beach at night", "tags": ["ufo"], "violence": 0}])
        own6 = os.path.join(TMP, "own_ufo.mp4")
        shutil.copy(src, own6)
        gid6 = G.gameplay_add(own6, name="my UFO over the beach")
        tags(gid6, [{"a": 0, "b": 6.0, "d": "a UFO over the beach", "tags": [], "violence": 0}])
        sc6 = {("own" if r_["v"] == f"gp_{gid6}" else "cr"): r_["score"] for r_ in G.shots("UFO night beach", 6, True, True)
               if r_["v"] in (f"gp_{gid6}", f"gp_{r6['gid']}")}
        pl3, _o = quiet(G.pool, "short1", "UFO night beach", 2)
        oa = G._own_ahead([(1.2, {"src": "gameplay", "creator": {"channel": "x"}}), (0.5, {"src": "gameplay"}), (0.9, {"src": "pack"})])
        ok(sc6.get("cr", 0) > sc6.get("own", 0) >= G.MATCH and [bool(e.get("creator")) for e in pl3] == [False, True]
           and oa[0][0] < 0.5 and oa[2][0] == 0.9 and G._own_ahead([(1.2, {"src": "gameplay", "creator": {}}), (0.3, {"src": "gameplay"})])[0][0] == 1.2,
           f"the member's own clip that fits goes before another creator's - in the pool and on a line (a creator clip scores just "
           f"under it; one that does not fit changes nothing) ({sc6}, {[bool(e.get('creator')) for e in pl3]})")
        G.gameplay_remove(gid6)
        calls["info"] = {"upload_date": "20261121", "title": "GTA 6 - the old pier at sunset"}   # (the API's link: a real one)

        # ---- 8. the API (Flask's test client): Paste a link -> a background download the page polls; Let Claude find it; Turn off
        from flask import Flask
        from app import gta6_api as GA
        keep_api = (GA._view, linkdl._block_check)
        names = []
        real_thread = GL.threading.Thread

        class _T(real_thread):
            def __init__(self, *a, **k):
                names.append(k.get("name")); super().__init__(*a, **k)
        GL.threading.Thread = _T
        try:
            GA._view, linkdl._block_check = (lambda: {"ok": True}), (lambda: None)
            fa = Flask("g6links"); fa.register_blueprint(GA.bp)
            cl = fa.test_client()
            SID3 = "1112-cccccc"
            os.makedirs(SC.D("scripts", SID3), exist_ok=True)
            json.dump({"title": "x", "catalog": "gta6:secrets", "created": 1, "cues": {"captures": 2}}, open(SC.D("scripts", SID3, "meta.json"), "w"))
            open(SC.D("scripts", SID3, "script.md"), "w", encoding="utf-8").write(MD)
            body = {"url": f"https://youtu.be/{YT}?t=30", "cue": "cue02", "script": SID3, "game": "gta6", "lang": "de"}
            a0 = cl.post("/api/gta6/gameplay/link", json=dict(body, script=None, consent=True))
            a0b = cl.post("/api/gta6/gameplay/link", json=dict(body, script="9999-nosuch", consent=True))
            ok(a0.status_code == 400 and (a0.get_json() or {}).get("code") == "script" and a0b.status_code == 400
               and (G.cap_state(SID).get("consent") or {}).get("via") == "console" and not G.cap_state(SID5).get("consent")
               and not os.path.isdir(SC.D("scripts", "9999-nosuch")) and not names,
               "POST /api/gta6/gameplay/link without the page's script (or with one not on this PC): 400 - no clip tied to another "
               "script, no choice recorded that nobody saw")
            a1 = cl.post("/api/gta6/gameplay/link", json=body)
            ok(a1.status_code == 409 and a1.get_json().get("code") == "consent" and not G.cap_state(SID3),
               "POST /api/gta6/gameplay/link: the script's consent first (409 - the page shows the notice), nothing recorded")
            a2 = cl.post("/api/gta6/gameplay/link", json=dict(body, consent=True))
            j2 = a2.get_json() or {}
            ok(a2.status_code == 200 and j2.get("id") and (j2.get("job") or {}).get("status") == "running"
               and (G.cap_state(SID3).get("consent") or {}).get("via") == "page" and (G.cap_state(SID3).get("consent") or {}).get("lang") == "de"
               and any(str(n_).startswith("gta6-link-") for n_ in names),
               f"...with the OK: the choice recorded (via the page, its language), the download started in the background - its thread "
               f"is one a studio restart waits for - and the answer comes at once ({j2})")
            s3 = {}
            for _i in range(300):
                s3 = cl.get(f"/api/gta6/gameplay/link/{j2.get('id')}").get_json() or {}
                if s3.get("status") != "running":
                    break
                time.sleep(0.2)
            for t_ in link_threads():
                t_.join(30)
            ok(s3.get("status") == "done" and s3.get("gid") and s3.get("channel") == "Chan L" and s3.get("cue") == "cue02",
               f"GET /api/gta6/gameplay/link/<id>: the page polls it until the clip is in ({s3})")
            mg = (G._j(os.path.join(G.GP_D, str(s3.get("gid")), "meta.json"), {}) or {}).get("creator") or {}
            ok(mg.get("checked") is False and mg.get("via") == "link",
               "...a page link waits for Claude's look too (checked false: place leaves it out until gameplay ok)")
            lk = cl.get(f"/api/gta6/gameplay/{s3.get('gid')}/look.jpg")
            ok(lk.status_code == 200 and lk.mimetype == "image/jpeg", "GET /api/gta6/gameplay/<gid>/look.jpg: its 1-s sheet (the chip links it)")
            ok(any(x.get("id") == j2.get("id") for x in (cl.get("/api/gta6/gameplay/link").get_json() or {}).get("links", [])),
               "GET /api/gta6/gameplay/link: the newest link jobs")
            b1 = cl.post("/api/gta6/gameplay/link", json=dict(body, url="https://www.youtube.com/playlist?list=PLabcdefghij", consent=True))
            b2 = cl.post("/api/gta6/gameplay/link", json=dict(body, **{"from": "0", "to": "2:00"}, consent=True))
            day("2026-11-12")
            info_real = calls["info"]
            calls["info"] = {"upload_date": "20261110", "title": "GTA 6 - the old pier at sunset, free roam"}
            b3 = cl.post("/api/gta6/gameplay/link", json=dict(body, consent=True))
            s_b3 = {}
            for _i in range(300):
                s_b3 = cl.get(f"/api/gta6/gameplay/link/{(b3.get_json() or {}).get('id')}").get_json() or {}
                if s_b3.get("status") != "running":
                    break
                time.sleep(0.1)
            for t_ in link_threads():
                t_.join(30)
            calls["info"] = info_real
            day("2026-11-25")
            m_b3 = (G._j(os.path.join(G.GP_D, str(s_b3.get("gid")), "meta.json"), {}) or {}).get("creator") or {}
            ok(b1.status_code == 400 and b1.get_json().get("code") == "playlist" and b2.get_json().get("code") == "too_long"
               and b3.status_code == 200 and s_b3.get("status") == "done" and "before GTA 6 came out" in str(m_b3.get("note")),
               "...refusals the page says at once, translated by their code: a playlist, a window over 60 s - and a GTA 6 link BEFORE "
               "launch goes now (2026-11-17: never refused for its date; its pre-launch upload a note for Claude's look)")
            if s_b3.get("gid"):
                G.gameplay_remove(s_b3["gid"])
            f1 = cl.post("/api/gta6/capture/find", json={"script": SID2, "cues": ["cue01"]})
            ok(f1.status_code == 200 and f1.get_json().get("say") == "find my GTA shots" and "cue01" in GC.find_requests(SID2),
               "POST /api/gta6/capture/find: Let Claude find it saved (the script already chose it), the line to tell Claude")
            f1b = cl.post("/api/gta6/capture/find", json={"script": SID2, "cues": ["cue02"], "game": "gta5"})
            ok(f1b.status_code == 200 and GC.find_requests(SID2).get("cue02", {}).get("game") == "gta5",
               "...sent from the GTA 5 list: the request carries its game (the rehearsal runs today)")
            SID4 = "1112-dddddd"
            os.makedirs(SC.D("scripts", SID4), exist_ok=True)
            json.dump({"title": "y", "catalog": "gta6:secrets", "created": 2, "cues": {"captures": 2}}, open(SC.D("scripts", SID4, "meta.json"), "w"))
            open(SC.D("scripts", SID4, "script.md"), "w", encoding="utf-8").write(MD)
            f2_ = cl.post("/api/gta6/capture/find", json={"script": SID4, "all": True})
            f3 = cl.post("/api/gta6/capture/find", json={"script": SID4, "all": True, "consent": True})
            f4 = cl.post("/api/gta6/capture/find", json={"script": SID4, "cues": ["cue01"], "on": False})
            f5 = cl.post("/api/gta6/capture/find", json={"script": SID4, "cues": ["cue07"], "consent": True})
            ok(f2_.status_code == 409 and f3.status_code == 200 and f4.status_code == 200 and list(GC.find_requests(SID4)) == ["cue02"]
               and f5.status_code == 400,
               "...Find all my missing shots needs the choice first (409, then OK), Don't look clears one, an unknown shot is refused")
            off = cl.post("/api/gta6/capture/consent", json={"script": SID4, "on": False})
            again = cl.post("/api/gta6/capture/find", json={"script": SID4, "cues": ["cue01"]})
            ok(off.status_code == 200 and GC.consent_off(SID4) and not GC.find_requests(SID4) and again.status_code == 409,
               "POST /api/gta6/capture/consent on false (the page's Turn off): off for that script's videos, its requests cleared - the "
               "next request asks the notice again (409)")
            quiet(GC.consent, SID6, True)
            off6 = cl.post("/api/gta6/capture/consent", json={"script": SID6, "on": False})
            ok(off6.status_code == 200 and [x.get("slug") for x in (off6.get_json() or {}).get("stale", [])] == ["pv"] and GC.opt_state("pv")[0] is None,
               "...its answer names the script's videos already rendered with those clips (the page says: render again before you post)")
            # a video another job downloads footage for right now: its clips cannot come out yet - the answer names it (the page says
            # so, never "Turned off"), and the next off (Claude's optin <sid> off once the job is done) cleans it (2026-11-12 verify)
            quiet(GC.consent, SID6, True)
            shutil.copy(src, PV("media", "shot_1.mp4"))
            json.dump({"1": {"file": "media/shot_1.mp4", "kind": "video", "creator": True, "channel": "Chan L", "kind_was": "image"}},
                      open(PV("sources.json"), "w"))
            from studio import joblock as _JL
            keep_gp = _JL.guard_plan

            def busy_pv(slug, doing="", allow=()):
                if slug == "pv":
                    raise SystemExit(f"[lock] a footage download is ALREADY RUNNING for {slug}")
            _JL.guard_plan = busy_pv
            try:
                off7 = cl.post("/api/gta6/capture/consent", json={"script": SID6, "on": False})
            finally:
                _JL.guard_plan = keep_gp
            still7 = GC.is_creator_entry((G._j(PV("sources.json"), {}) or {}).get("1"))
            quiet(GC.consent, SID6, False)                # (already off: only the take-out runs again)
            ok(off7.status_code == 200 and (off7.get_json() or {}).get("busy") == [{"slug": "pv", "title": "pv"}] and still7
               and GC.consent_off(SID6) and not (G._j(PV("sources.json"), {}) or {}) and not os.path.exists(PV("media", "shot_1.mp4")),
               f"Turn off while a job downloads footage for one of its videos: the answer names it (busy) instead of saying it worked, "
               f"and an off again later takes its clips out ({(off7.get_json() or {}).get('busy')})")
            with fa.test_request_context("/api/gta6", headers={"X-GTA-Game": "gta5"}):
                G._CAPV.update(key=None, val=None)
                cvg = GA._capture() or {}
            ok(cvg.get("game") == "gta5", "the page's Game picker (X-GTA-Game) picks the checklist's game (the GTA 5 rehearsal)")
        finally:
            for t_ in link_threads():                    # (the background download ends before anything is put back)
                t_.join(60)
            GA._view, linkdl._block_check = keep_api
            GL.threading.Thread = real_thread
        for i in range(25):
            G._job(f"link_{i:010x}", status="done", started=float(i))
        GL._prune()
        ok(len([k for k in G._st() if k.startswith("link_")]) <= GL.JOBS_KEEP, "old link jobs are pruned from state.json")

    # ---- 9. linkdl's vet hook: one page read, the caller's rules BEFORE any media, its window used
    if have_ff:
        made = []

        class YDL:
            def __init__(self, opts):
                self.params = dict(opts); made.append(self)

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def extract_info(self, url, download=False):
                return {"id": "1234567890123", "title": "a post", "duration": 60, "vcodec": "avc1", "webpage_url": url, "uploader": "Up",
                        "extractor_key": "Twitter", "requested_formats": [{"vcodec": "avc1", "filesize": 4000}]}

            def process_ie_result(self, info, download=True):
                self.ranges = self.params.get("download_ranges")
                f = self.params["outtmpl"]["default"].replace("%(ext)s", "mp4")
                shutil.copy(src, f)
                return dict(info, requested_downloads=[{"filepath": f}])
        fake = types.ModuleType("yt_dlp"); fu = types.ModuleType("yt_dlp.utils")
        fu.download_range_func = lambda chapters, ranges: ("ranges", tuple(tuple(r_) for r_ in ranges))
        fake.YoutubeDL, fake.utils = YDL, fu
        real = {k: sys.modules.get(k) for k in ("yt_dlp", "yt_dlp.utils")}
        keep_ph = linkdl._public_host
        sys.modules["yt_dlp"], sys.modules["yt_dlp.utils"] = fake, fu
        linkdl._public_host = lambda url: None
        try:
            seen = []
            info = linkdl.download("https://x.com/u/status/1234567890123", os.path.join(TMP, "v1.mp4"), min_free=0, window=(0, 20),
                                   vet=lambda i: seen.append(i.get("title")) or (2, 9))
            ok(seen == ["a post"] and made and getattr(made[-1], "ranges", None) == ("ranges", ((2.0, 9.0),)) and info.get("window") == [2.0, 9.0],
               f"linkdl vet: called once on the page read, its window is the one downloaded ({getattr(made[-1], 'ranges', None)})")
            made.clear()

            def no(i):
                raise linkdl.LinkError("refused by the caller")
            msg = ""
            try:
                linkdl.download("https://x.com/u/status/1234567890123", os.path.join(TMP, "v2.mp4"), min_free=0, window=(0, 20), vet=no)
            except linkdl.LinkError as e:
                msg = str(e)
            ok(msg == "refused by the caller" and made and not hasattr(made[-1], "ranges") and not os.path.exists(os.path.join(TMP, "v2.mp4")),
               "...a refusal stops it before any media is downloaded")
        finally:
            for k, v in real.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v
            linkdl._public_host = keep_ph
    src_srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    ok('("gta6-link-", "a GTA 6 gameplay link download")' in src_srv, "a studio restart waits for a link download (app/server.py _busy_now)")
    src_hf = open(os.path.join(ROOT, "studio", "hf_build.py"), encoding="utf-8").read()
    ok("_GC.guard(slug)" in src_hf.split("def build(slug):", 1)[-1][:400], "hf_build (render, Fast export) runs the creator-clip guard first")
    # the call sites that wire the guard helpers in (the checks above call _creator_guard / _creator_ok / guard themselves: a later edit
    # that drops one of these lines kept the suite green while shipping the clip - 2026-11-12 verify)
    for f_, def_, call_, n_ in (("studio/premiere.py", "def export(target", "_creator_guard(job.slug, job.video)", 600),
                                ("studio/capcut.py", "def export(target", "PR._creator_guard(job.slug, job.video)", 700),
                                ("studio/fastexport.py", "def readiness(slug", "GC.creator_problem(slug)", 3600),
                                ("studio/sounddesign.py", "def apply(slug, video", "_creator_ok(slug, video)", 1200),
                                ("studio/sounddesign.py", "def auto(slug, video", "_creator_ok(slug, video)", 900),
                                ("studio/shorts.py", "def render(slug", "_GC.guard(slug)", 400),
                                ("app/jobs.py", "def s_join(j):", "_creator_join_stop(j)", 200),
                                ("studio/render_parts.py", "def join_and_qc(", "GC.join_problem(slug)", 1200)):
        s_ = open(os.path.join(ROOT, *f_.split("/")), encoding="utf-8").read()
        ok(def_ in s_ and call_ in s_.split(def_, 1)[1][:n_], f"{f_} {def_[4:]}...) runs the creator-clip guard first ({call_})")
    src_rq = open(os.path.join(ROOT, "app", "reqtool.py"), encoding="utf-8").read()
    ok(src_rq.count("cw = _creator_refusal(vids)") == 2, "app.shorts_req / app.headcast add + done run the creator-clip check before saving")
    pg = open(os.path.join(ROOT, "app", "static", "gta6.html"), encoding="utf-8").read()
    ok(all(x in pg for x in ('data-act="link"', 'data-act="find"', "data-act=\"rec\"", "findall", "/api/gta6/gameplay/link",
                             "/api/gta6/capture/find", "gta6.link.notice", "find my GTA shots", "/api/gta6/capture/consent",
                             'data-act="consent_off"', "X-GTA-Game", "look.jpg", "gta6.chip.link_look", 'role="status"'))
       and not re.search(r"\bconfirm\(", pg),
       "the page: Record it | Paste a link | Let Claude find it per shot, Find all my missing shots, the notice in an ask box (never "
       "confirm()), Turn off, the Game picker sent with every call, the clip's frames on its chip, a failed link's reason in words")
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    ok("Only your own recordings" not in en.get("gta6.gp.r1", "") and "come first" in en.get("gta6.gp.r1", "")
       and "gta6.link.e.prelaunch" not in en and "isn't out yet" in en.get("gta6.glink.pre", "")
       and "no facecam" in en.get("gta6.cap.link_hint", ""),
       "the card's texts: own recordings first (no 'Only your own recordings' next to the link buttons), no pre-launch refusal - one "
       "plain line instead, the seconds to give a link")
    la = pg.split("async function linkAdd(", 1)[-1][:900]
    ok("gta6.chip.cr_off" in pg and "{channel}" in en.get("gta6.chip.cr_off", "") and '!C.consent_off&&c.src==="link"' in pg
       and "gta6.cap.off_stale" in pg and "{list}" in en.get("gta6.cap.off_stale", "")
       and "linkPre" not in pg and "prelaunch" not in pg and 'th("gta6.cap.link_hint")' in pg.split("function boxMsg(", 1)[-1][:400]
       and 0 <= la.find("await consentOk()") and "msg=boxMsg(c)" in pg.split("function linkBox(", 1)[-1][:300],
       "the page: a row with only another creator's clip after Turn off says 'Not used' (no 'tell Claude' for it); before launch a GTA 6 "
       "link goes like any other (the notice, then it is sent) - the link box shows the hint")
    # a download failure is said in the member's language (2026-11-12 review: yt-dlp's raw English showed in the Arabic page) - the
    # raw text stays in the job for the console; a trailer is named as one
    keep_link, dl_jobs = GL.link, {}
    try:
        for jid_, err_ in (("d1c0de01", "ERROR: [youtube] Broken00006: HTTP Error 403: Forbidden"), ("d1c0de02", "ERROR: Private video. Sign in"),
                           ("d1c0de03", "ERROR: something odd"), ("d1c0de04", linkdl.LIVE_MSG)):
            GL.link = lambda *a, _e=err_, **k: (_ for _ in ()).throw(linkdl.LinkError(_e))
            GL._run(jid_, {"link": f"https://youtu.be/{YT}", "cue": "cue01", "a": 0, "b": 10, "game": "gta6"}, None, None)
            dl_jobs[jid_] = (GL.job(jid_) or {})
    finally:
        GL.link = keep_link
    codes = [dl_jobs[k_].get("code") for k_ in sorted(dl_jobs)]
    i18n_all = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8"))
                for lg in ("en", "de", "es", "fr", "nl", "pt-BR", "ar")}
    ok(codes == ["dl_refused", "dl_gone", "dl", "dl_live"] and "403" in dl_jobs["d1c0de01"].get("error", "")
       and all("gta6.link.e.dl_refused" in d_ and "gta6.link.e.dl_gone" in d_ and "gta6.cap.act_aria" in d_ for d_ in i18n_all.values())
       and "trailer" in en.get("gta6.link.e.not_real", "") and "(YouTube" not in en.get("gta6.cap.link_ph", "")
       and "YouTube, X, TikTok, Twitch or Kick" in en.get("gta6.cap.link_hint", ""),
       f"a failed download says why in the page's language (refused / not available; anything else keeps its raw text); a trailer is "
       f"named as one; the short link placeholder, the sites in the hint ({codes})")
    dlc = [GL.dl_code(m_) for m_ in ("Twitch: " + linkdl.LIVE_MSG, "This is a live stream or a premiere that has not finished yet - send "
                                     "the link again once it is a normal video.", "Not enough free disk space: this needs about 2.0 GB "
                                     "and only 0.5 GB are free.", "This stream is 36.1 h long - the most this tool downloads is 12 h "
                                     "(sound only).",   # (2026-11-22: a window of any VOD downloads; a whole one keeps its limit)
                                     "ERROR: Private video. Sign in", "ERROR: [youtube] x: HTTP Error 429: Too Many Requests")]
    ok(dlc == ["dl_live", "dl_live", "dl_disk", "dl_long", "dl_gone", "dl_refused"]
       and all(f"gta6.link.e.{c_}" in d_ and "{e}" not in d_[f"gta6.link.e.{c_}"] for c_ in ("dl_live", "dl_disk", "dl_long") for d_ in i18n_all.values()),
       f"linkdl's own refusals - a stream still live / a premiere not finished, a full disk, a too-long VOD - are said in the page's "
       f"language too, never in raw English (2026-11-12 verify) ({dlc})")
    # the page's Turn off sends the script the member was looking at (read BEFORE the danger box: a poll may switch the checklist to a
    # newer script while it is open), and a video it could not clean (busy) is named instead of "Turned off" (2026-11-12 verify)
    toff = pg.split("button[data-act=consent_off]", 1)[-1][:1400]
    ok(0 <= toff.find("const sid=V.capture.script;") < toff.find("await ask(") and "{script:sid,on:false}" in toff
       and "V.capture.script,on:false" not in pg and 'gta6.cap.off_busy' in toff and "V.busy" in toff
       and all("{list}" in d_.get("gta6.cap.off_busy", "") for d_ in i18n_all.values()),
       "the page's Turn off: the script id read before the box opens and sent as it was; busy videos named (gta6.cap.off_busy x7)")
    # the page's smaller fixes of verify round 2 (2026-11-12)
    la2 = pg.split("async function linkAdd(", 1)[-1][:1500]
    ok("if(!ok)return capture(true);" in la2 and "urlFocus(cue);}}" in la2 and "#capFor .badge{display:inline-block;white-space:nowrap}" in pg
       and 'dir="ltr" data-f="url"' in pg and ".lbox input[data-f=url]{flex-basis:100%}" in pg and "gta6.cap.act_aria" in pg
       and "boxMsg(rowOf(r.dataset.cue))" in pg and "busyWhile(b,findReq(" in pg and "busyWhile(fa,findReq(" in pg and "ob.disabled=true" in pg
       and '(linkFailed(c)?`<span class="cst err">' in pg and "+fc;}" in pg and "--err-rgb:255,107,122" in pg
       and pg.count("game:listGame()") == 2 and "game:capGame()" not in pg and 'const sixSoon=()=>rowGame()==="gta6"&&V.status.days>0;' in pg,
       "the page: Cancel on a re-asked notice redraws the box; the refused link keeps the focus; the rehearsal badge on one line; the "
       "link box LTR, its URL on its own line; the row's buttons name their shot; typing clears an old message; Let Claude find it / "
       "Don't look / Find all / Turn off wait for the answer; a failed link and a find request both shown; --err-rgb defined; a link / "
       "find goes as the list's own game")
    wn = next((e for e in json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
               if e.get("id") == "2026-11-12-gta-links"), {})   # (by id: a newer feature entry may sit above it)
    ok(wn.get("id") == "2026-11-12-gta-links" and "pick Game: GTA 5" in wn.get("try", ""), "What's new's try line says to pick Game: GTA 5")
    ok(not NET, f"no connection out of this PC ({NET[:3]})")
finally:
    alive = []
    for _i in range(1200):                                   # every background link download of the test ends FIRST (up to 2 min):
        alive = link_threads()                               # until then it writes into the temp library - putting this PC's own
        if not alive:                                        # folders back earlier let a late job write into the real
            break                                            # library/gta6 (2026-11-12 review)
        time.sleep(0.1)
    if alive:
        BAD.append("gta6-link threads still running")
        print(f"FAIL {len(alive)} gta6-link thread(s) still running after 2 min - the temp folders ({TMP}) are kept and this PC's GTA 6 "
              f"folders are NOT set back in this process (it ends now)")
    else:
        G.ROOT, G.GP_D, G.STATE_P, G.pack, G.gameplay_tag, G._yt_blocked = keep["groot"], keep["gp"], keep["state"], keep["pack"], keep["tag"], keep["blk"]
        G.SHOTS_P, G.MEDIA_D = keep["shots"], keep["media"]
        GC.ROOT, GC.FIND_D, GC._search, GC._sources, GC._download = keep["croot"], keep["find"], keep["search"], keep["sources"], keep["cdl"]
        GL._download = keep["ldl"]
        G._CAPV.update(key=None, val=None)
        shutil.rmtree(TMP, ignore_errors=True)
    os.environ.pop("YTA_GTA6_TODAY", None)
print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.stdout.flush()
os._exit(1 if BAD else 0) if alive else sys.exit(1 if BAD else 0)
