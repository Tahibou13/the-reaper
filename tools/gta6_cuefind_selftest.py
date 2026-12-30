"""CUE FINDER (studio/gtacue.py, the GTA 6 gameplay section step 4, 2026-11-11): the second a cue is named in another creator's video
(captions / chapters / replay peaks), its window downloaded as STUDY material with a frame sheet, `take` -> a recording in My
gameplay that keeps its creator, and `place` uses such a clip ONLY in a video whose member opted in - credited.
    .venv\\Scripts\\python.exe tools\\gta6_cuefind_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
No network (YouTube search, captions and downloads are faked; a connection out fails the run); temp folders only."""
import contextlib, io, json, os, shutil, socket, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="g6find_")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "lab")
from studio import gta6 as G, gtacue as GC

NET = []


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost", "", None):
        NET.append(str(host)); raise OSError(f"gta6_cuefind_selftest: no network ({host})")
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
        r = fn(*a, **k, say=print) if "say" in fn.__code__.co_varnames else fn(*a, **k)
    return r, buf.getvalue()


def words_of(text, t0, step=0.4):
    return [(round(t0 + i * step, 2), w) for i, w in enumerate(text.split())]


keep = dict(groot=G.ROOT, gp=G.GP_D, croot=GC.ROOT, find=GC.FIND_D, search=GC._search, sources=GC._sources, dl=GC._download)
try:
    # ---- locate: their words / chapters / replay peaks -> the second the cue is named
    w = words_of("welcome back today we look at secrets and the first one is the hidden UFO on Mount Chiliad at night", 30.0)
    h = GC.locate("the UFO on Mount Chiliad", w)
    ok(h and abs(h[0][1] - (30.0 + 0.4 * 12)) < 2.5 and h[0][0] >= 0.99 and "their words" in h[0][2],
       f"locate: the caption window that says the cue's words, near the second it is named ({h[:1]})")
    hc = GC.locate("the UFO on Mount Chiliad", [], chapters=[{"t": 0, "title": "Intro"}, {"t": 312.0, "title": "The UFO on Chiliad"}])
    ok(hc and hc[0][1] == 314.0 and "chapter" in hc[0][2], f"...a chapter titled with the cue's words: its start + 2 s ({hc[:1]})")
    hh = GC.locate("the UFO on Mount Chiliad", w, heat={"step": 10.0, "v": [0.1, 0.2, 0.3, 0.9, 0.2]})
    ok(hh and hh[0][0] > h[0][0] and "replay peak" in hh[0][2], "...a replay peak near it adds a little")
    ok(GC.locate("a pink dolphin in a hat", w) == [] and GC.locate("GTA 5 game", w) == [],
       "...a cue never named gives nothing (GTA / game words alone are no cue)")
    th_ = GC.title_hit("the UFO on Mount Chiliad", "GTA 5 - UFO On Top of Mount Chiliad", 120)
    ok(th_ and th_[0][1] == 36.0 and "title names it" in th_[0][2], f"a short clip whose title names the cue: ~30 % in ({th_})")
    ok(GC.title_hit("the UFO on Mount Chiliad", "GTA 5 - UFO", 120) == [] and GC.title_hit("the UFO on Mount Chiliad",
       "UFO On Mount Chiliad", 900) == [], "...not when the title names too little of it, nor for a long video")
    tp = GC.title_hit("the UFO on Mount Chiliad", "UFO On Mount Chiliad", 100, heat={"step": 10.0, "v": [0.1, 0.2, 0.9, 0.3]})
    ok(tp and tp[0][1] == 25.0, f"...its most-replayed second when YouTube has the curve ({tp})")
    ti = GC.title_hit("the UFO on Mount Chiliad", "UFO On Mount Chiliad", 100, heat={"step": 2.0, "v": [1.0, 0.9] + [0.1] * 20 + [0.5] + [0.1] * 27})
    ok(ti and ti[0][1] == 45.0, f"...the replay peak past its first 5 % (the intro everyone watches is no moment of it) ({ti})")
    qt = GC.title_hit("UFO Fort Zancudo", "GTA 5: Fort Zancudo UFO Gameplay Clip", 278, words=[])
    ok(qt and "nobody talks" in qt[0][2], f"a SILENT clip of 4-7 min whose title names all of the cue counts too (IGN's 278-s UFO clip) ({qt})")
    sparse = [{"w": "x", "t": float(i)} for i in range(150)]            # 150 words in 408 s = 22 a minute: music + a few lines
    ok(GC.title_hit("Mount Chiliad mural", "Mount Chiliad Mural Explained (GTA 5 Mystery Solved)", 408, words=sparse),
       "...also with only a few caption words (under 60 a minute)")
    talk = [{"w": "x", "t": i * 0.4} for i in range(700)]                # 150 a minute: a narrated video
    ok(GC.title_hit("UFO Fort Zancudo", "GTA 5: Fort Zancudo UFO Gameplay Clip", 278, words=talk) == [] and
       GC.title_hit("UFO Fort Zancudo", "GTA 5 UFO", 278, words=[]) == [] and
       GC.title_hit("UFO Fort Zancudo", "GTA 5: Fort Zancudo UFO Gameplay Clip", 700, words=[]) == [],
       "...never a narrated one (its captions say where), a title naming only part of it, nor one over 10 min")
    two = GC.locate("hidden UFO", words_of("the hidden UFO", 10.0) + words_of("another hidden UFO", 200.0))
    ok(len(two) == 2 and abs(two[1][1] - two[0][1]) > 30, "...one hit per 30 s of their video")

    # ---- cuefind with a faked YouTube: study finds + a sheet each, nothing twice
    clip = os.path.join(TMP, "src.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=10:d=12", "-c:v", "libx264", "-pix_fmt",
                        "yuv420p", clip], capture_output=True)
    have_ff = r.returncode == 0 and os.path.exists(clip)
    GC.ROOT, GC.FIND_D = TMP, os.path.join(TMP, "research", "gta_cues", "finds")
    G.ROOT, G.GP_D = TMP, os.path.join(TMP, "library", "gta6", "gameplay")
    calls = {"search": 0, "dl": []}
    GC._search = lambda q, n: (calls.__setitem__("search", calls["search"] + 1) or
                               [{"vid": "AAAAAAAAAAA", "title": "37 things", "channel": "Chan A", "duration": 900, "views": 1},
                                {"vid": "BBBBBBBBBBB", "title": "The UFO on Mount Chiliad explained", "channel": "Chan B", "duration": 600,
                                 "views": 2}])
    GC._sources = lambda vid: ((w, {"title": "UFO video", "channel": "Chan B", "duration": 600, "chapters": [], "heatmap": None})
                               if vid == "BBBBBBBBBBB" else ([], {"title": "37 things", "channel": "Chan A", "duration": 900}))
    def fake_dl(vid, a, b, out):
        calls["dl"].append((vid, a, b)); shutil.copy(clip, out); return {"window": [a, b]}
    GC._download = fake_dl
    if not have_ff:
        print("(no ffmpeg here: the cuefind / take / place checks are skipped)")
    else:
        fs, out = quiet(GC.cuefind, "the UFO on Mount Chiliad", "gta5", 2)
        f0 = fs[0] if fs else {}
        ok(len(fs) == 1 and f0.get("vid") == "BBBBBBBBBBB" and f0.get("study") is True and f0.get("credit") == "Chan B (YouTube)"
           and f0.get("game") == "gta5" and f0.get("query") == "GTA 5 the UFO on Mount Chiliad",
           f"cuefind: the video that names it is kept as a STUDY find, credited ({f0})")
        ok(calls["dl"] and calls["dl"][0][0] == "BBBBBBBBBBB" and calls["dl"][0][1] == max(0.0, f0["named_at"] - GC.PAD)
           and calls["dl"][0][2] - calls["dl"][0][1] <= 2 * GC.PAD + GC.WIN + 0.01,
           f"...only its window (+-{GC.PAD:g} s) is downloaded ({calls['dl']})")
        ok(f0.get("sheets") and all(os.path.exists(os.path.join(TMP, s)) for s in f0["sheets"]) and "never named" in out
           and "STUDY material" in out and "optin" in out, "...a frame sheet per find; the video that never names it is said")
        fs2, _ = quiet(GC.cuefind, "the UFO on Mount Chiliad", "gta5", 2)
        ok(len(fs2) == 1 and len(calls["dl"]) == 1, "...a second run keeps the find and downloads nothing again")
        try:
            GC.cuefind("gta 5", "gta5"); code = 0
        except SystemExit as e:
            code = e.code
        ok(code and "say what is on screen" in str(code), "cuefind refuses a cue with nothing to look for")

        # ---- take: the clean seconds -> My gameplay, its creator kept
        gid, _ = quiet(GC.take, f0["id"], "4", 1.0, 6.0, "sid-x", None, False)
        m = G._j(os.path.join(G.GP_D, gid, "meta.json"), {})
        ok(m.get("cue") == "cue04" and m.get("game") == "gta5" and m.get("script") == "sid-x" and (m.get("creator") or {}).get("channel") == "Chan B"
           and (m.get("creator") or {}).get("url", "").endswith("BBBBBBBBBBB") and abs(m["creator"]["t"] - (f0["window"][0] + 1.0)) < 0.01,
           f"take: a recording for cue04, its game, its creator (channel, link, the second it starts) ({m})")
        ok(4.0 <= float(m.get("seconds") or 0) <= 6.5, f"...only the seconds asked ({m.get('seconds')} s)")
        try:
            GC.take(f0["id"], None, tag=False); code = 0
        except SystemExit as e:
            code = e.code
        ok(code and "--cue" in str(code), "take refuses without a cue")

        # ---- place: a creator clip only with the member's opt-in, then credited
        json.dump({"shots": [{"a": 0, "b": 5.0, "d": "a UFO hovering over a mountain at night", "tags": ["ufo"], "violence": 0}]},
                  open(os.path.join(G.GP_D, gid, "tags.json"), "w"))
        PJ = lambda *p: os.path.join(TMP, "projects", "p", *p)
        os.makedirs(PJ("media"), exist_ok=True)
        S = ["In GTA 5 there is a UFO on Mount Chiliad.", "It only shows up at night."]
        wl, t, shots = [], 0.0, []
        for i, s in enumerate(S):
            shots.append({"id": i + 1, "start": round(t, 2), "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []})
            for x in s.split():
                wl.append({"w": x, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.4
            t += 0.6
        json.dump({"duration": round(t, 2), "words": wl}, open(PJ("words.json"), "w"))
        json.dump({"style": "gta_countdown", "shots": shots}, open(PJ("plan.json"), "w"))
        json.dump({"options": {"script_id": "sid-x"}}, open(PJ("job.json"), "w"))
        open(PJ("script.md"), "w", encoding="utf-8").write("# T\n## SCRIPT\n" + " ".join(S) + "\n## SHOTS\n1 | the UFO over Mount Chiliad at "
                                                           "night | capture cue04\n2 | the UFO at night, close | capture cue04\n## BEATS\n0|a|b|c\n")
        keep_pack = G.pack
        G.pack = lambda: []
        try:
            try:
                p0, o0 = quiet(G.place, "p", dry=True, game="gta5"); code = 0
            except SystemExit as e:
                p0, o0, code = {}, "", e.code
            ok(not p0 and code and "did not opt in" in str(code) and "optin p" in str(code),
               f"place without the opt-in: the creator's clip is left out, and the stop says why ({code or o0[-160:]})")
            _, oo = quiet(GC.optin, "p", True)
            ok(GC.opted_in("p") and "Content ID" in oo and "fair use is your call" in oo, "optin: the member's choice, the notice said once")
            p1, o1 = quiet(G.place, "p", game="gta5")
            src = G._j(PJ("sources.json"), {})
            e1 = src.get("1") or {}
            ok(p1.get("1", "").startswith(f"gp_{gid}:") and e1.get("channel") == "Chan B" and e1.get("creator") is True
               and "credited" in e1.get("license", "") and "BBBBBBBBBBB" in e1.get("url", "") and "&t=" in e1.get("url", ""),
               f"place with the opt-in: the creator's clip on its cue's line, THEIR channel and link in sources.json ({e1})")
            ok("Gameplay: Chan B (YouTube)" in o1 and "Content ID" in o1, "...the description credit and the notice printed")
            quiet(GC.optin, "p", False)
            ok(not GC.opted_in("p"), "optin off: the choice is taken back")
        finally:
            G.pack = keep_pack
    ok(not NET, f"no connection out of this PC ({NET[:3]})")
finally:
    G.ROOT, G.GP_D = keep["groot"], keep["gp"]
    GC.ROOT, GC.FIND_D, GC._search, GC._sources, GC._download = keep["croot"], keep["find"], keep["search"], keep["sources"], keep["dl"]
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.exit(1 if BAD else 0)
