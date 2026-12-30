"""GET GAMEPLAY FROM A LINK - the Footage tab's first card (2026-11-17, Papa Tahibou TALL: "where is the option to add the link should be easy
to see, i only see the drop your own recording - the name shots to record should be get gameplay from link - also the footage
section should be in the gta6 FARM before the today plan"): a link with NO shot, with or without a GTA 6 script (studio/gtalink.py,
studio/gtacue.py own_*, studio/gta6.py, app/gta6_api.py, app/static/gta6.html):
  1. the API (Flask's test client): no cue = a clip for no shot - a GTA 6 link before its release day ACCEPTED (2026-11-17, Papa Tahibou TALL:
     "open it fully ... no restriction": its upload from before the release day only a note for Claude's look) and another game (the
     GTA 5 rehearsal) too; the member's OK first (409 "consent", nothing recorded), then their OK kept ON the clip - the notice as the
     page showed it, in its language (F4) - an earlier OK on record counts for the next one; a playlist / a window over
     60 s refused the same way; the same video twice at once = busy, two videos at once fine; a link WITH a cue still needs the
     page's script (unchanged); no script is ever read, chosen or recorded for it
  2. the clip lands in My gameplay like a dropped recording: only its window, no cue (a creator's title "cue 7 ... gen 2" never
     makes it a shot of the list), no script, its creator + the member's OK on it, waiting for Claude's look; the capture list
     (the page's checklist) never ticks a shot with it
  3. place uses it - after `gameplay ok` - in a GTA video with no choice (opt_state "own") and in one whose script chose other
     creators' clips ("script"), credited, "own_ok" on its sources.json entry; the GTA 6 VIDEO block lists it for Claude's look
     first; a console clip without the member's OK never goes in; an explicit off wins (optin <slug> off, the script's Turn off:
     taken out again); a clip removed from My gameplay later never makes a video that already uses it a refused one; in "own"
     mode ONLY those clips may stay - any other creator clip (its script's consent gone), a template copy of one or a render part
     holding one is still refused (creator_problem / stale_parts - 2026-11-17 verify F2)
  4. the page: Footage is the first tab and the one the page opens on (deep links kept); in it the link card first (always there),
     then My gameplay, then the official pack with its new videos first; the row's own code in node (before launch a GTA 6 link
     goes like any other - the notice once, OK sends consent; the one plain line shows only for GTA 6 before launch; the OK on
     record: no notice; Cancel: nothing sent; "Downloading only those seconds" goes once the clip is in - F5)
    .venv\\Scripts\\python.exe tools\\gta6_glink_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
No network (the download is faked; a connection out fails the run); temp folders only."""
import contextlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="g6glink_")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "lab")
os.environ.pop("YTA_GTA6_TODAY", None)
from studio import gta6 as G, gtacue as GC, gtalink as GL, linkdl, scripter as SC   # noqa: E402

NET = []


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost", "", None):
        NET.append(str(host)); raise OSError(f"gta6_glink_selftest: no network ({host})")
    return _real(self, addr)


socket.socket.connect = _no_net
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)
    else:
        print("  ok ", what[:150])


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def attempt(fn, *a, **k):
    """-> (result, its output) - a SystemExit (place with nothing left to place) keeps the output, its text added"""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            return fn(*a, **k), buf.getvalue()
    except SystemExit as e:
        return None, buf.getvalue() + str(e.code if e.code is not None else "")


def day(d):
    os.environ["YTA_GTA6_TODAY"] = d


def link_threads():
    return [t_ for t_ in threading.enumerate() if t_.name.startswith("gta6-link-")]


def tags(gid, rows):
    json.dump({"shots": rows}, open(os.path.join(G.GP_D, gid, "tags.json"), "w"))


def meta(gid):
    return G._j(os.path.join(G.GP_D, str(gid), "meta.json"), {}) or {}


YT, YT2, YT3 = "dQw4w9WgXcQ", "aBcDeFgHiJk", "ZyXwVuTsRqP"
DE_NOTICE = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "de.json"), encoding="utf-8"))["gta6.glink.notice"]   # (what the German page showed: kept as shown, F4)
keep = dict(groot=G.ROOT, gp=G.GP_D, state=G.STATE_P, croot=GC.ROOT, find=GC.FIND_D, ldl=GL._download, pack=G.pack,
            tag=G.gameplay_tag, blk=G._yt_blocked, shots=G.SHOTS_P, media=G.MEDIA_D)
try:
    src = os.path.join(TMP, "src.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=10:d=30", "-f", "lavfi", "-i",
                        "sine=f=440:d=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", src], capture_output=True)
    if r.returncode != 0 or not os.path.exists(src):
        raise SystemExit("gta6_glink_selftest needs ffmpeg (the clip is cut for real)")
    G.ROOT, G.GP_D, G.STATE_P = TMP, os.path.join(TMP, "library", "gta6", "gameplay"), os.path.join(TMP, "library", "gta6", "state.json")
    G.SHOTS_P, G.MEDIA_D = os.path.join(TMP, "library", "gta6", "pack", "shots.json"), os.path.join(TMP, "library", "gta6", "pack", "media")
    GC.ROOT, GC.FIND_D = TMP, os.path.join(TMP, "research", "gta_cues", "finds")
    G.gameplay_tag = lambda gid, say=print: None         # (SigLIP never loads here; tags.json is written by hand below)
    G._yt_blocked = lambda: ""
    G.pack = lambda: []
    G._CAPV.update(key=None, val=None)
    calls = {"dl": [], "info": {}, "hold": None}

    def fake_dl(p, out, a, b, vet, progress=None):        # the tool's window download: the page read -> vet -> only the window
        info = dict({"id": p.get("vid") or "x1", "title": "GTA 5 - the old pier at sunset, full gameplay", "channel": "Chan L",
                     "duration": 600, "upload_date": "20250101", "availability": "public", "webpage_url": p["url"]}, **calls["info"])
        a2, b2 = vet(info)
        if calls["hold"] is not None:
            calls["hold"].wait(30)
        calls["dl"].append((p["url"], a2, b2))
        shutil.copy(src, out)
        return {"window": [a2, b2], "title": info["title"], "uploader": info["channel"], "id": info["id"]}
    GL._download = fake_dl
    SIDQ, SIDR = "1117-aaaaaa", "1117-bbbbbb"
    MD = ("# T\n## SCRIPT\nIn GTA 5 there is a UFO over Mount Chiliad. It only shows up at night. Then the old pier at sunset.\n## SHOTS\n"
          "1 | the UFO over Mount Chiliad at night | capture cue01\n2 | the UFO at night, close | capture cue01\n"
          "3 | the old pier at sunset, wide | capture cue02\n## BEATS\n0|a|b|c\n")
    for k, sid in enumerate((SIDQ, SIDR)):
        os.makedirs(SC.D("scripts", sid), exist_ok=True)
        json.dump({"title": f"GTA secrets {k}", "catalog": "gta6:secrets", "created": time.time() - k * 100, "cues": {"captures": 2}},
                  open(SC.D("scripts", sid, "meta.json"), "w"))
        open(SC.D("scripts", sid, "script.md"), "w", encoding="utf-8").write(MD)

    from flask import Flask
    from app import gta6_api as GA
    keep_api = (GA._view, linkdl._block_check)
    GA._view, linkdl._block_check = (lambda: {"ok": True}), (lambda: None)
    fa = Flask("g6glink"); fa.register_blueprint(GA.bp)
    cl = fa.test_client()
    post = lambda **b: cl.post("/api/gta6/gameplay/link", json=b)

    def wait(jid):
        s_ = {}
        for _i in range(300):
            s_ = cl.get(f"/api/gta6/gameplay/link/{jid}").get_json() or {}
            if s_.get("status") != "running":
                break
            time.sleep(0.1)
        for t_ in link_threads():
            t_.join(30)
        return cl.get(f"/api/gta6/gameplay/link/{jid}").get_json() or {}

    try:
        # ---- 1. before launch: a GTA 6 link goes now (2026-11-17, Papa Tahibou TALL: "open it fully ... no restriction"), the GTA 5 rehearsal
        #         too; the member's OK first
        day("2026-11-17")
        a2 = post(url=f"https://youtu.be/{YT}?t=30", cue=None, game="gta5")
        a2b = post(url=f"https://youtu.be/{YT}?t=30", cue=None, game="gta6")
        ok(a2.status_code == 409 and (a2.get_json() or {}).get("code") == "consent" and a2b.status_code == 409
           and (a2b.get_json() or {}).get("code") == "consent" and not calls["dl"] and not G.gameplay_list()
           and not GC.own_clips() and not G.cap_state(SIDQ) and not G.cap_state(SIDR),
           "no shot, GTA 5 (the rehearsal) or GTA 6 before launch, no OK yet: 409 consent (the page shows the notice) - nothing "
           "downloaded or recorded")
        calls["info"] = {"title": "GTA 6 - Vice Beach at sunset, free roam gameplay", "upload_date": "20261116"}
        a1 = post(url=f"https://youtu.be/{YT}?t=30", cue=None, game="gta6", consent=True, lang="de")
        j1 = a1.get_json() or {}
        s1 = wait(j1.get("id"))
        m0 = meta(s1.get("gid"))
        cr0 = m0.get("creator") or {}
        ok(a1.status_code == 200 and s1.get("status") == "done" and s1.get("gid") and "game" not in m0 and "cue" not in m0
           and cr0.get("checked") is False and cr0.get("uploaded") == "2026-11-16" and "before GTA 6 came out" in str(cr0.get("note"))
           and "LOOK extra carefully" in str(cr0.get("note")) and calls["dl"][-1][1:] == (28.0, 50.0),
           f"no shot, GTA 6 BEFORE launch: accepted now - only its window downloads, a GTA 6 clip waiting for Claude's look, its "
           f"upload from before the release day kept as a note for that look, never a stop ({s1.get('status')}, {cr0.get('note')})")
        sb_ = "; ".join(f"{u['gid']} {u.get('note', '')}" for u in G.unlooked())
        ok(s1.get("gid") in sb_ and "before GTA 6 came out" in sb_, "...and the clips waiting for Claude's look carry that note")
        G.gameplay_remove(s1.get("gid"))                  # (the rest of this part starts with no clip on record)
        calls["info"] = {}
        calls["info"] = {"title": "GTA 5 cue 7 gen 2 - the old pier at sunset"}   # (a title with a cue number and a filler name in it)
        a3 = post(url=f"https://youtu.be/{YT}", cue=None, game="gta5", consent=True, lang="de", script=SIDQ, **{"from": "0:10", "to": "0:18"})
        j3 = a3.get_json() or {}
        jb = j3.get("job") or {}
        ok(a3.status_code == 200 and j3.get("id") and jb.get("status") == "running" and jb.get("shotless") is True and jb.get("cue") is None
           and jb.get("script") is None, f"...with the member's OK: accepted, the download in the background - no shot, no script ({jb})")
        s3 = wait(j3.get("id"))
        gid1 = s3.get("gid")
        m1 = meta(gid1)
        cr1 = m1.get("creator") or {}
        ok(s3.get("status") == "done" and gid1 and s3.get("cue") is None and calls["dl"][-1] == (f"https://www.youtube.com/watch?v={YT}", 10.0, 18.0),
           f"the clip is in: only its window (0:10-0:18) was asked of the window download ({s3.get('status')}, {calls['dl'][-1:]})")
        ok("cue" not in m1 and "script" not in m1 and m1.get("game") == "gta5" and cr1.get("via") == "link" and cr1.get("checked") is False
           and cr1.get("channel") == "Chan L" and (cr1.get("ok") or {}).get("via") == "page" and (cr1.get("ok") or {}).get("lang") == "de"
           and (cr1.get("ok") or {}).get("notice") == DE_NOTICE and (cr1.get("ok") or {}).get("notice_key") == "gta6.glink.notice"
           and (cr1.get("ok") or {}).get("notice_lang") == "de" and (cr1.get("ok") or {}).get("t"),
           f"in My gameplay like a dropped recording: no cue (its title's 'cue 7 / gen 2' ignored), no script, GTA 5, its creator, "
           f"waiting for Claude's look, the member's OK kept on it (when, the notice exactly as the page showed it - the German "
           f"text -, the page's language) ({m1})")
        ok(not G.cap_state(SIDQ) and not G.cap_state(SIDR) and not GC.script_consent(SIDQ),
           "...and no script's choice was read, made or recorded for it (the script the page sent is ignored)")
        ok(GA._own_ok() is True and [g["id"] for g in GC.own_clips()] == [gid1], "GET /api/gta6 own_ok: the OK is on record (no notice next time)")
        calls["info"] = {}
        a4 = post(url=f"https://youtu.be/{YT2}?t=40", cue="", game="gta5", lang="fr")   # (no OK sent: the one on record)
        s4 = wait((a4.get_json() or {}).get("id"))
        cr4 = meta(s4.get("gid")).get("creator") or {}
        ok(a4.status_code == 200 and s4.get("status") == "done" and (cr4.get("ok") or {}).get("again") == round((cr1.get("ok") or {}).get("t"), 3)
           and "notice" not in (cr4.get("ok") or {}) and calls["dl"][-1][1:] == (38.0, 60.0),
           f"the next link with no shot: the OK on record counts (kept on the clip as 'again' = when it was given) ({cr4.get('ok')})")
        # the same video twice at once = busy; two different videos at once are fine
        import threading as _th
        calls["hold"] = _th.Event()
        b1 = post(url=f"https://youtu.be/{YT3}", cue=None, game="gta5")
        b2 = post(url=f"https://www.youtube.com/watch?v={YT3}&t=5", cue=None, game="gta5")
        b3 = post(url=f"https://youtu.be/{YT2}?t=100", cue=None, game="gta5")
        calls["hold"].set()
        for t_ in link_threads():
            t_.join(30)
        calls["hold"] = None
        ok(b1.status_code == 200 and b2.status_code == 409 and (b2.get_json() or {}).get("code") == "busy" and b3.status_code == 200,
           f"the same video twice at once: busy (409) - another video meanwhile is fine ({b1.status_code}, {b2.status_code}, {b3.status_code})")
        for j_ in (b1, b3):
            g_ = (GL.job((j_.get_json() or {}).get("id")) or {}).get("gid")
            if g_:
                G.gameplay_remove(g_)
        c1 = post(url="https://www.youtube.com/playlist?list=PLabcdefghij", cue=None, game="gta5", consent=True)
        c2 = post(url=f"https://youtu.be/{YT}", cue=None, game="gta5", consent=True, **{"from": "0", "to": "2:00"})
        c3 = post(url=f"https://youtu.be/{YT}", cue="cue02", game="gta5", consent=True)
        ok(c1.status_code == 400 and (c1.get_json() or {}).get("code") == "playlist" and (c2.get_json() or {}).get("code") == "too_long"
           and c3.status_code == 400 and (c3.get_json() or {}).get("code") == "script",
           "a playlist and a window over 60 s are refused the same way; a link FOR A SHOT still needs the page's script (unchanged)")

        # ---- 2. the capture list (the page's checklist): a clip with no shot never ticks a shot
        G._CAPV.update(key=None, val=None)
        cv5 = G.capture_view("gta5") or {}
        rows5 = (cv5.get("cues") or []) + (cv5.get("generic") or [])
        cap = G.capture(SIDQ, "gta5", write_files=False)
        ok(cv5.get("script") and rows5 and not any(c_.get("recorded") for c_ in rows5)
           and not any(gid1 in (i.get("recorded") or []) + (i.get("unused") or []) for i in cap["cues"] + cap["generic"]),
           f"the checklist: no shot is ticked by a clip with no shot - not cue07, not the filler gen02 ({[c_['cue'] for c_ in rows5]})")

        # ---- 3. place: after Claude's look, in a video with no choice ("own") and one whose script chose them ("script")
        def project(slug, sid=None):
            PJ = lambda *p: os.path.join(TMP, "projects", slug, *p)
            os.makedirs(PJ("media"), exist_ok=True)
            S = ["In GTA 5 there is a UFO over Mount Chiliad.", "It only shows up at night.", "Then the old pier at sunset."]
            wl, t, shots = [], 0.0, []
            for i, s in enumerate(S):
                shots.append({"id": i + 1, "start": round(t, 2), "kind": "video", "queries": ["old pier sunset" if i == 2 else "ufo night"],
                              "must_show": "the old pier at sunset" if i == 2 else "a UFO", "overlays": []})
                for x in s.split():
                    wl.append({"w": x, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.4
                t += 0.6
            json.dump({"duration": round(t, 2), "words": wl}, open(PJ("words.json"), "w"))
            json.dump({"style": "gta_countdown", "gta6": True, "shots": shots}, open(PJ("plan.json"), "w"))
            json.dump({"title": "GTA 6 vs GTA 5: the pier", "options": dict({"script_id": sid} if sid else {})}, open(PJ("job.json"), "w"))
            return PJ
        tags(gid1, [{"a": 0, "b": 8.0, "d": "the old pier at sunset, wide", "tags": ["pier", "sunset", "sea"], "violence": 0}])
        G.gameplay_remove(s4.get("gid"))                  # (one clip with no shot from here on)
        PQ = project("glq", SIDQ)
        ok(GC.opt_state("glq") == ("own", SIDQ) and GC.opted_in("glq") and GC.creator_allowed("own", SIDQ, dict(cr1, checked=True), None)
           and not GC.creator_allowed("own", SIDQ, {"checked": True, "channel": "x"}, None)
           and not GC.creator_allowed("own", SIDQ, {"checked": True, "channel": "x", "via": "link"}, SIDQ)
           and GC.creator_allowed("own", SIDQ, dict(cr1, checked=True), SIDQ),
           "a video with no choice: opt_state 'own' - only a clip with the member's own OK ON it (pasted with no shot - or, V5.1, a "
           "shot's link pasted with that OK), never a console clip without it or a clip added for a script without it (F2)")
        sb0 = G.show_block("glq")
        ok("0d. OTHER CREATORS' CLIPS NOBODY HAS LOOKED AT YET" in sb0 and gid1 in sb0 and "no shot" in sb0,
           "the GTA 6 VIDEO block lists it for Claude's look first (no shot)")
        p0, o0 = attempt(G.place, "glq", dry=True, game="gta5")
        ok(not any(str(v[3].get("v")) == f"gp_{gid1}" for v in (p0 or {}).values()) and "nobody has looked at yet" in o0 and gid1 in o0,
           f"place leaves it out until Claude looked at it, and says so ({o0[-160:]})")
        quiet(G.gameplay_ok, gid1)
        p1, o1 = quiet(G.place, "glq", game="gta5")
        e1 = (G._j(PQ("sources.json"), {}) or {}).get("3") or {}
        ok(str((p1 or {}).get("3", "")).startswith(f"gp_{gid1}:") and e1.get("creator") is True and e1.get("own_ok") is True
           and e1.get("credit") == "Gameplay: Chan L (YouTube)" and "credited" in e1.get("license", "") and GC.creator_problem("glq") is None
           and "Gameplay: Chan L (YouTube)" in o1,
           f"...then place puts it on the pier line by its tags like a dropped recording - credited, own_ok on the entry, the guard "
           f"passes ({(p1 or {}).get('3')}, {e1.get('credit')})")
        PR = project("glr", SIDR)
        quiet(GC.consent, SIDR, True, "page")
        p2, _o = quiet(G.place, "glr", game="gta5")
        e2 = (G._j(PR("sources.json"), {}) or {}).get("3") or {}
        ok(GC.opt_state("glr") == ("script", SIDR) and str((p2 or {}).get("3", "")).startswith(f"gp_{gid1}:") and e2.get("own_ok") is True,
           "a video whose script chose other creators' clips takes it too (the member's own OK covers any of their videos)")
        # an explicit off wins - also over the member's OK on the clip
        _r, ooff = quiet(GC.optin, "glq", False)
        reg_q = G._j(PQ("sources.json"), {}) or {}
        p3, o3 = attempt(G.place, "glq", game="gta5")
        ok(GC.opt_state("glq")[0] is None and not any(GC.is_creator_entry(e) for e in reg_q.values())
           and not any(str(v).startswith(f"gp_{gid1}:") for v in (p3 or {}).values()) and "left out" in o3,
           f"optin <slug> off wins: the clip is taken out of that video and place leaves it out ({ooff[-120:]})")
        quiet(GC.consent, SIDR, False, "page")
        ok(GC.opt_state("glr")[0] is None and not any(GC.is_creator_entry(e) for e in (G._j(PR("sources.json"), {}) or {}).values()),
           "the script's Turn off wins too: its videos lose the clip (the later, explicit choice)")
        PS = project("gls")
        quiet(G.place, "gls", game="gta5")
        G.gameplay_remove(gid1)
        ok(not GC.own_clips() and GC.opt_state("gls") == ("own", None) and GC.creator_problem("gls") is None
           and (G._j(PS("sources.json"), {}).get("3") or {}).get("own_ok") is True,
           "a clip removed from My gameplay later: the video that already uses it keeps its choice (never a refused build)")
        project("glt")
        ok(GC.opt_state("glt") == (None, None), "...while a new video with no such clip anywhere allows none (as before)")
        # "own" allows ONLY the clips pasted with no shot: another creator clip whose script's consent is gone, a template copy of
        # one, a render part holding one - still refused (2026-11-17 verify F2: "own" passed them as a full opt-in)
        reg_s = G._j(PS("sources.json"), {}) or {}
        own_file = (reg_s.get("3") or {}).get("file")
        reg_s["1"] = {"file": "media/shot_1.mp4", "kind": "video", "creator": True, "channel": "Chan X", "credit": "Gameplay: Chan X (YouTube)"}
        json.dump(reg_s, open(PS("sources.json"), "w"))
        why_s = GC.creator_problem("gls")
        ok(GC.opt_state("gls")[0] == "own" and why_s and "shot(s) 1" in why_s and "allows only the clips the member pasted with no shot" in why_s
           and "3" not in why_s.split("shot(s) ", 1)[-1].split(" ", 1)[0],
           f"'own' mode: a creator clip without the member's own OK on it (its script's consent gone) is refused - the own clip is not "
           f"named ({why_s})")
        reg_s.pop("1"); json.dump(reg_s, open(PS("sources.json"), "w"))
        open(PS("media", "shot_9_pic.jpg"), "wb").write(b"x")
        json.dump({"media/shot_9_pic.jpg": {"from": own_file, "shot": "9", "key": "pic"}}, open(PS("creator_copies.json"), "w"))
        ok(own_file and GC.creator_problem("gls") is None, "...a template copy of the member's own pasted clip stays")
        json.dump({"media/shot_9_pic.jpg": {"from": "media/shot_2.mp4", "shot": "9", "key": "pic"}}, open(PS("creator_copies.json"), "w"))
        why_c = GC.creator_problem("gls")
        ok(why_c and "media/shot_9_pic.jpg" in why_c, f"...a copy of any other creator's shot does not ({why_c})")
        os.remove(PS("creator_copies.json"))
        json.dump({"parts": 1}, open(PS("parts.json"), "w"))
        os.makedirs(os.path.join(TMP, "projects", "gls_p1"), exist_ok=True)
        json.dump({"2": dict(reg_s["3"])}, open(os.path.join(TMP, "projects", "gls_p1", "sources.json"), "w"))
        st_own = GC.stale_parts("gls")
        json.dump({"2": dict(reg_s["3"], own_ok=False)}, open(os.path.join(TMP, "projects", "gls_p1", "sources.json"), "w"))
        st_bad = GC.stale_parts("gls")
        ok(st_own == [] and st_bad == [1] and GC.join_problem("gls"),
           f"...and a render part holding another creator's clip is stale in 'own' mode (its join refused), one holding only the "
           f"member's own pasted clip is not ({st_own}, {st_bad})")
    finally:
        for t_ in link_threads():
            t_.join(60)
        GA._view, linkdl._block_check = keep_api

    # ---- 4. the page
    pg = open(os.path.join(ROOT, "app", "static", "gta6.html"), encoding="utf-8").read()
    tabs = re.findall(r'<button role="tab" type="button" data-t="(\w+)"', pg)
    TABS = re.search(r'const TABS=\[([^\]]+)\]', pg)
    ok(tabs[:2] == ["footage", "today"] and len(tabs) == 8 and TABS and [x.strip('"') for x in TABS.group(1).split(",")] == tabs,
       f"Footage is the first tab, Today right after it - the bar and TABS agree ({tabs})")
    ok("tab(location.hash.slice(1)||firstTab(),false)" in pg and "if(!TABS.includes(name))name=firstTab();" in pg
       and 'addEventListener("hashchange",()=>tab(location.hash.slice(1),false))' in pg
       and re.search(r'<section class="pane" id="p_footage" role="tabpanel">', pg) and re.search(r'id="p_today" role="tabpanel" hidden>', pg),
       "the page opens on Footage (no hash: the first tab not hidden); #today / #news ... deep links still open their tab")
    fo = pg.split('id="p_footage"', 1)[1].split("</section>", 1)[0]
    i_ptr, i_card, i_url, i_cap, i_drop, i_pack = (fo.find(x) for x in ('id="footPtr"', 'id="glCard"', 'id="glUrl"', 'id="capBox"', 'id="gpDrop"', 'id="packRows"'))
    ok(0 <= i_ptr < i_card < i_url < i_cap < i_drop < i_pack and 'class="card glink" id="glCard">' in fo and 'data-i18n="gta6.cap.title"' in fo,
       "in Footage: the pointer line, then Get gameplay from a link (always there - the script's shots under its own row), then the "
       "drop zone, then the official pack")
    body = pg.split("async function glAdd(", 1)[-1][:2200]
    ok("cue:null" in body and "script:null" in body and "game:rowGame()" in body and "/api/gta6/gameplay/link" in body
       and "rowPre" not in pg and "linkPre" not in pg and "prelaunch" not in pg and "gta6.glink.notice" in body and "if(!V.own_ok)" in body,
       "the row sends a link with no shot and no script, as its own Game; nothing refuses GTA 6 before launch on the page any more")
    gd = pg.split("function glDraw(", 1)[-1][:900]
    ok('th("gta6.glink.pre",{date:dayShort(V.dates.launch)})' in gd and "const sixSoon=()=>rowGame()===\"gta6\"&&V.status.days>0;" in pg
       and "GLR.sent=r.id" in body and "GLR.sent=null" in body and 'GLR.sent&&!(V.links||[]).some(j=>j.id===GLR.sent&&j.status==="running")' in gd,
       "the one plain line before launch (GTA 6 only, its short date); 'Downloading only those seconds' goes once its clip is in")
    row = pg.split("const row=(c,what)=>", 1)[-1][:1400]
    ok(0 <= row.find('data-act="link"') < row.find('data-act="rec"') < row.find('data-act="find"'),
       "each shot of the script: Paste a link, then Record it, then Let Claude find it")
    ok("[...P].sort((a,b)=>(b.new?1:0)-(a.new?1:0))" in pg and "gta6.foot.ptr_new" in pg and "gta6.foot.ptr_today" in pg,
       "the pack's new videos first; the pointer names them (else this week's plan, one click to Today)")
    i18n = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8"))
            for lg in ("en", "de", "es", "fr", "nl", "pt-BR", "ar")}
    ok(all(d_["gta6.glink.pre"] != i18n["en"]["gta6.glink.pre"] or lg == "en" for lg, d_ in i18n.items())
       and i18n["en"]["gta6.glink.pre"] == "GTA 6 isn't out yet - most 'gameplay' videos before {date} are trailers, mods or fakes: check your clip"
       and not any(k in d_ for d_ in i18n.values() for k in ("gta6.cap.prelaunch", "gta6.link.e.prelaunch", "gta6.link.e.early", "gta6.link.e.no_date")),
       "the one plain line in Papa Tahibou TALL's words, translated in the 6 others; the refusals' texts are gone (nothing refuses for the date)")
    NEWK = ("gta6.cap.shots", "gta6.glink.sub", "gta6.glink.pre", "gta6.glink.add", "gta6.glink.notice", "gta6.glink.sent", "gta6.glink.done",
            "gta6.glink.own_on", "gta6.glink.e.consent", "gta6.glink.e.busy", "gta6.foot.ptr_new", "gta6.foot.ptr_pack", "gta6.foot.ptr_week",
            "gta6.foot.ptr_today")
    ok(all(k in d_ and d_[k] for d_ in i18n.values() for k in NEWK) and all("{date}" in d_["gta6.glink.pre"] and "{channel}" in d_["gta6.glink.done"]
                                                                       and "{list}" in d_["gta6.foot.ptr_new"] for d_ in i18n.values())
       and i18n["en"]["gta6.cap.title"] == "Get gameplay from a link" and all(i18n[lg]["gta6.cap.title"] != i18n["en"]["gta6.cap.title"] for lg in i18n if lg != "en"),
       "the card's texts in all 7 languages (same {params}); its title is Get gameplay from a link, translated")
    NODE = shutil.which("node")
    if not NODE:
        print("(no node here: the row's own code is not run)")
    else:
        hj = os.path.join(TMP, "glrow.js")
        open(hj, "w", encoding="utf-8").write(r"""
"use strict";
const fs = require("fs"), vm = require("vm"), html = fs.readFileSync(process.argv[2], "utf8"), out = [];
function grab(name) { const i = html.indexOf("async function " + name + "(");
  for (let k = html.indexOf("{", i), d = 0; i >= 0 && k < html.length; k++) { if (html[k] === "{") d++; else if (html[k] === "}" && --d === 0) return html.slice(i, k + 1); }
  return ""; }
const line = re => (html.match(re) || [""])[0];
async function run(game, days, ownOk, answer) {
  const r = {sent: [], asked: [], native: [], draws: 0}, els = {};
  const el = s => els[s] || (els[s] = {value: "", hidden: false, innerHTML: "", disabled: false, focus() {}, setAttribute() {}, removeAttribute() {}});
  el("#glUrl").value = "https://youtu.be/dQw4w9WgXcQ?t=30"; el("#glGame").value = game;
  const sb = {console, $: el, V: {status: {days}, dates: {launch: "2026-11-19"}, own_ok: ownOk, links: []},
    t: (k, p) => k, th: (k, p) => k, esc: s => String(s), day: s => s, I18N: {lang: "en", has: () => false},
    confirm() { r.native.push("confirm"); return false; }, prompt() { r.native.push("prompt"); return null; }, alert() { r.native.push("alert"); },
    ask: async (q, o) => { r.asked.push(q); return answer; },
    api: async (u, b) => { r.sent.push([u, b]); return {id: "j1", job: {id: "j1", status: "running", shotless: true}}; },
    glDraw() { r.draws++; }, linkPoll() {}, glErr: j => (j && j.error) || "", linkErr: j => (j && j.error) || ""};
  sb.window = sb;
  try { vm.createContext(sb);
    vm.runInContext("var GLR={busy:false,msg:\"\",x:{},sent:null};" + line(/const rowGame=\(\)=>[^\n]*?;/) + line(/const sixSoon=\(\)=>[^\n]*?;/) + grab("glAdd"), sb);
    await vm.runInContext("glAdd()", sb); r.msg = vm.runInContext("GLR.msg", sb); r.own = vm.runInContext("V.own_ok", sb);
    r.sentId = vm.runInContext("GLR.sent", sb); r.soon = vm.runInContext("sixSoon()", sb); }
  catch (e) { r.error = String((e && e.message) || e); }
  return r;
}
(async () => {
  let r = await run("gta6", 2, false, true);
  const b6 = (r.sent[0] || [])[1] || {};
  out.push([!r.error && r.asked.length === 1 && r.asked[0] === "gta6.glink.notice" && r.sent.length === 1 && b6.game === "gta6" && b6.consent === true
            && b6.cue === null && r.soon === true && r.sentId === "j1" && r.msg === "gta6.glink.sent",
            "before launch, Game GTA 6: the link goes like any other (the notice once, OK sends it) - the one plain line is on (sixSoon), never a stop", JSON.stringify(r)]);
  r = await run("gta5", 2, false, true);
  const b = (r.sent[0] || [])[1] || {};
  out.push([!r.error && r.asked.length === 1 && r.asked[0] === "gta6.glink.notice" && r.sent.length === 1 && b.cue === null && b.script === null && b.game === "gta5" && b.consent === true && r.own === true && r.soon === false,
            "before launch, Game GTA 5: the notice once, OK sends the link with no shot, no script, consent true (no GTA 6 line)", JSON.stringify(r)]);
  r = await run("gta6", 0, true, true);
  out.push([!r.error && !r.asked.length && r.sent.length === 1 && r.sent[0][1].consent === false && r.sent[0][1].game === "gta6" && r.soon === false,
            "launch day, the OK on record: no notice, the link goes (the server keeps the earlier OK); no pre-launch line", JSON.stringify(r)]);
  r = await run("gta6", 0, false, false);
  out.push([!r.error && r.asked.length === 1 && !r.sent.length && !r.native.length, "Cancel on the notice: nothing sent, never the browser's own dialog", JSON.stringify(r)]);
  console.log(JSON.stringify(out));
})();
""")
        rn = subprocess.run([NODE, hj, os.path.join(ROOT, "app", "static", "gta6.html")], capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=120)
        try:
            rows_ = json.loads((rn.stdout.strip().splitlines() or ["[]"])[-1])
        except ValueError:
            rows_ = [[False, "node ran the row's code", (rn.stderr or rn.stdout)[-400:]]]
        for good, what, det in rows_:
            ok(good, f"the row's own code (node): {what}" + ("" if good else f" - {det[:300]}"))
    ok(not NET, f"no connection out of this PC ({NET[:3]})")
finally:
    alive = []
    for _i in range(600):
        alive = link_threads()
        if not alive:
            break
        time.sleep(0.1)
    if alive:
        BAD.append("gta6-link threads still running")
        print(f"FAIL {len(alive)} gta6-link thread(s) still running - the temp folders ({TMP}) are kept")
    else:
        G.ROOT, G.GP_D, G.STATE_P, G.pack, G.gameplay_tag, G._yt_blocked = keep["groot"], keep["gp"], keep["state"], keep["pack"], keep["tag"], keep["blk"]
        G.SHOTS_P, G.MEDIA_D = keep["shots"], keep["media"]
        GC.ROOT, GC.FIND_D = keep["croot"], keep["find"]
        GL._download = keep["ldl"]
        G._CAPV.update(key=None, val=None)
        shutil.rmtree(TMP, ignore_errors=True)
    os.environ.pop("YTA_GTA6_TODAY", None)
print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.stdout.flush()
sys.exit(1 if BAD else 0)
