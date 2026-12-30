"""The stickman engine's build (studio.stickman) on the cases the era + ocean packs' review found (2026-11-23) - real builds of small
scenes in a temp folder (the page, built.json, footage cuts with the studio's own ffmpeg); nothing is rendered, nothing in projects/.

  .venv\\Scripts\\python.exe tools\\stickman_selftest.py        -> "ALL OK (N checks)" or the first failed check

1. a figure's "carry" is a list; ONE thing alone - {"kind": "spear"} or "spear" - is that one-item list (vd_figure.js loops over it: an
   object stopped the frame there, a string drew nothing), on the figure, its cast card (no "changes its cast look" warning for the
   same thing) and the theme's figure; a list stays as it was, "carry": false still takes the theme's off; true / a null in the list
   are left out and an unknown kind warns once; the literal check sees a spear carried as one object. The cast-look compare reads the
   kinds as drawn (carryVD: c.kind || c): a card's "spear" and a beat's [{"kind": "spear"}] - or the other way round - are the same
   look (it warned "changes its cast look"); another kind, or the same kind with other options, still warns.
2. a "kw" key-word overlay without a "y" (vd_props.js: y 940) sits clear above the captions when the scene shows them AND they overlap
   the rows it covers at 940 (16:9: the subtitle line, caption_y 1000) - on footage beats too; a kw with its own "y", a scene without
   captions, a 9:16 caption at 1600 and captions above it (caption_y 700 / 150 / 60: it went to 601 / 51 / -39 - over the subject, off the
   frame) or just under its rows leave it as it was (no "y" written); captions over its *hot* caps (caption_y 900) move it above them;
   with no room above them inside the frame it stays at 940 with ONE WARNING naming the beat. Numbers engine.js takes as numeric strings
   ("size": "90", "caption_size": "46", "caption_y": "1000", a window's "y") build as those numbers (a TypeError stopped the build), a
   word there = the default.
3. a footage "crop" in fullwidth or Arabic-Indic digits is ignored with a WARNING like any bad crop (ffmpeg stopped the build there);
   an ASCII crop is still used.
4. footage: a "from" past the clip's end = a WARNING, the clip from 0 (it was a 0-frame cut, cached); a clip shorter than its beat = a
   WARNING (no stop); a cut without frames stops the build in one line (beat, the clip's length, "from") and is never cached. The
   clip's length is its VIDEO's: a Matroska clip (no stream duration) of 3 s of video and 10 s of sound counts its 90 frames, so "from" 5
   = the WARNING and the clip from 0 (it stopped saying the clip is 10.02 s long); when only the file's length can be read, the stop
   line says that is what it measured.
5. "sound": {"auto": false} without an "sfx" list: python -m studio.stickman check ends normally (it was a KeyError at its last line).
"""
import atexit, contextlib, io, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="stickman_selftest_")
atexit.register(shutil.rmtree, TMP, True)                         # the temp folder goes on a failed check too
os.environ.pop("YTA_NO_AUTO_SFX", None)

from studio import enc as ENC, stickman as ST                     # noqa: E402

N = [0]
WORDS = [("The", .2, .38), ("megalodon", .4, 1.0), ("was", 1.05, 1.22), ("almost", 1.3, 1.7), ("twice", 1.75, 2.1), ("as", 2.15, 2.25),
         ("long", 2.3, 2.62), ("as", 2.66, 2.76), ("a", 2.8, 2.86), ("bus,", 2.9, 3.3), ("and", 3.7, 3.85), ("it", 3.9, 4.0),
         ("ate", 4.05, 4.3), ("whales.", 4.35, 4.95)]
CLIP = os.path.join(TMP, "clip3s.mp4")                             # a 3.0 s test clip (made here: no download)
MKV = os.path.join(TMP, "clip3s_a10.mkv")                          # 3 s of video + 10 s of sound in Matroska (no stream duration)


def ok(cond, what, detail=""):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}" + (f"\n{detail[-2500:]}" if detail else ""))
    print(f"  ok  {what}")


def build(name, sc, words=None, clip=False):
    """a fresh project <TMP>/<name> -> (printed lines, the SystemExit text (any other error: its type + text) or None, built.json's
    scene or None); clip True = CLIP in the project, a path = that file"""
    d = os.path.join(TMP, name)
    os.makedirs(d, exist_ok=True)
    json.dump(sc, open(os.path.join(d, "scene.json"), "w", encoding="utf-8"))
    if words:
        open(os.path.join(d, "voice.mp3"), "wb").write(b"ID3")      # copied, never decoded (no render)
        json.dump([{"w": w, "s": s, "e": e} for w, s, e in words], open(os.path.join(d, "words.json"), "w"))
    if clip:
        shutil.copy(CLIP if clip is True else clip, d)
    bj = os.path.join(d, "hf", "built.json")
    if os.path.exists(bj):
        os.remove(bj)
    out, stop = io.StringIO(), None
    with contextlib.redirect_stdout(out):
        try:
            ST.build(d)
        except SystemExit as e:
            stop = str(e)
        except Exception as e:                                     # noqa: BLE001  (a TypeError stopped the build: a failed check, not a crash)
            stop = f"{type(e).__name__}: {e}"
    B = json.load(open(bj, encoding="utf-8"))["scene"] if os.path.exists(bj) else None
    return out.getvalue(), stop, B


def items(B, beat=0):
    return {p.get("id") or p["type"]: p for p in B["beats"][beat]["items"]}


def fig(i, **k):
    return {"type": "fig", "id": i, "x": 200 + 260 * len(i), "h": 700, **k}


subprocess.run([ENC.ffmpeg_exe(), "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=3", "-c:v", "libx264",
                "-preset", "ultrafast", "-pix_fmt", "yuv420p", CLIP], check=True)
subprocess.run([ENC.ffmpeg_exe(), "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=3", "-f", "lavfi", "-i",
                "sine=frequency=440:duration=10", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", MKV], check=True)
print("1. carry: one thing alone = a one-item list (also in the cast-look compare)")
sc = {"aspect": "16:9", "theme": "history", "era": "rome", "duration": 2, "cast": {"cap": {"carry": {"kind": "sword"}}},
      "beats": [{"t": 0, "set": "forum", "items": [fig("o", carry={"kind": "spear"}), fig("s", carry="shield"),
                                                    fig("l", carry=[{"kind": "katana"}]), fig("ls", carry=["backpack"]),
                                                    fig("cap", carry=[{"kind": "sword"}]), fig("e", carry={}),
                                                    fig("t", carry=True), fig("n", carry=[{"kind": "spaer"}, None]), fig("n2", carry=["spaer"])]}]}
out, stop, B = build("carry", sc)
F = items(B) if B else {}
ok(stop is None and B is not None, "the scene builds", out)
ok(F["o"]["carry"] == [{"kind": "spear"}] and F["s"]["carry"] == ["shield"], "{\"kind\": \"spear\"} -> [{\"kind\": \"spear\"}], \"shield\" -> [\"shield\"]")
ok(F["l"]["carry"] == [{"kind": "katana"}] and F["ls"]["carry"] == ["backpack"], "a list stays as it was (objects or kind names)")
ok(F["cap"]["carry"] == [{"kind": "sword"}] and "changes its cast look 'carry'" not in out,
   "a cast card's one object = the figure's list form: no \"changes its cast look\" warning", out)
ok(F["e"]["carry"] == [] and F["t"]["carry"] == [] and "figure 't': \"carry\" True is not a list - left out" in out,
   "{} -> [] (JS takes {} for true), true -> left out with a WARNING", out)
ok(F["n"]["carry"] == [{"kind": "spaer"}] and out.count("carry kind 'spaer' does not exist") == 1,
   "a null in the list is left out; an unknown kind warns once for two figures", out)
sc = {"aspect": "16:9", "theme": "journey", "duration": 2, "beats": [{"t": 0, "set": "summit", "items": [
    fig("hero"), fig("bare", carry=False), {"type": "crowd", "id": "c", "x": 900, "n": 2, "h": 400}]}]}
out, stop, B = build("carry_theme", sc)
F = items(B) if B else {}
ok(stop is None and F["hero"]["carry"] == [{"kind": "backpack", "color": "#a9763d"}] and F["bare"]["carry"] is False
   and "carry" not in F["c0"], "the theme's figure keeps its backpack list, \"carry\": false takes it off, a crowd gets none", out)
sc = {"aspect": "16:9", "theme": "history", "voice": {"file": "voice.mp3"}, "beats": [{"t": 0, "set": "forum", "items": [
    fig("g", carry={"kind": "spear"})]}]}
out, stop, B = build("carry_literal", sc, words=[("a", .2, .3), ("spear", .4, .9)])
ok(stop is None and "says 'spear'" not in out, "the literal check sees a spear carried as one object (no \"shows no spear\")", out)
sc = {"aspect": "16:9", "theme": "history", "duration": 2,
      "cast": {"a": {"carry": "spear"}, "bb": {"carry": [{"kind": "spear"}]}, "ccc": {"carry": "spear"}, "dddd": {"carry": "shield"}},
      "beats": [{"t": 0, "set": "forum", "items": [fig("a", carry=[{"kind": "spear"}]), fig("bb", carry="spear"),
                                                    fig("ccc", carry=[{"kind": "sword"}]),
                                                    fig("dddd", carry=[{"kind": "shield", "emblem": "star"}])]}]}
out, stop, B = build("carry_cast", sc)
ok(stop is None and "figure 'a' changes its cast look" not in out and "figure 'bb' changes its cast look" not in out
   and items(B)["a"]["carry"] == [{"kind": "spear"}] and items(B)["bb"]["carry"] == ["spear"],
   "a cast card's \"carry\": \"spear\" and a beat's [{\"kind\": \"spear\"}] (and the other way round) draw the same spear: no \"changes its "
   "cast look\" (the beat's own form is kept)", out)
ok("figure 'ccc' changes its cast look 'carry'" in out and "figure 'dddd' changes its cast look 'carry'" in out,
   "...a sword for the card's spear, or a star shield for its plain one, still warns", out)

print("2. kw without a \"y\": clear above the captions when they overlap it (numbers as numeric strings too)")
KW = {"type": "kw", "text": "almost *TWICE* as long", "t": "@almost"}


def kw_scene(**k):
    beats = k.pop("beats", None) or [{"t": 0, "set": {"name": "ocean"}, "items": [dict(KW), dict(KW, id="own", y=700),
                                                                               dict(KW, id="big", size=90)]}]
    return {"aspect": "16:9", "voice": {"file": "voice.mp3"}, "beats": beats, **k}


out, stop, B = build("kw_sub", kw_scene(), words=WORDS)
F = items(B) if B else {}
ok(stop is None and B["caption_style"] == "sub" and B["caption_y"] == 1000 and B["caption_size"] == 46 and B["captions"],
   "16:9: subtitles at y 1000, size 46 (themes.LAND)", out)
ok(F["kw"]["y"] == round(1000 - .75 * 46 - ST.KW_GAP - .66 * 62) == 901 and F["big"]["y"] == round(1000 - .75 * 46 - ST.KW_GAP - .66 * 90),
   f"kw without \"y\" -> y {F['kw'].get('y')} (size 90: {F['big'].get('y')}) - its lowest pixel {ST.KW_GAP} px above the subtitle block")
ok(F["own"]["y"] == 700, "a kw with its own \"y\" keeps it")
for nm, extra in (("kw_none", {"caption_style": "none"}), ("kw_off", {"captions": False})):
    out, stop, B = build(nm, kw_scene(**extra), words=WORDS)
    ok(stop is None and not B["captions"] and "y" not in items(B)["kw"], f"{extra}: no captions, kw keeps 940 (no \"y\" written)", out)
out, stop, B = build("kw_novoice", {"aspect": "16:9", "duration": 3, "beats": [{"t": 0, "set": {"name": "ocean"}, "items": [
    {"type": "kw", "text": "almost *TWICE*"}]}]})
ok(stop is None and "y" not in items(B)["kw"], "no voice (no captions): kw keeps 940", out)
out, stop, B = build("kw_pop169", kw_scene(caption_style="pop"), words=WORDS)
ok(stop is None and items(B)["kw"]["y"] == round(975 - .75 * 80 * 1.03 - ST.KW_GAP - .66 * 62),
   f"16:9 pop captions (y 975, size 80): kw at y {items(B)['kw'].get('y')}", out)
out, stop, B = build("kw_916", dict(kw_scene(), aspect="9:16"), words=WORDS)
ok(stop is None and B["captions"] and "y" not in items(B)["kw"], "9:16, pop captions at 1600: kw keeps 940 (already clear)", out)
out, stop, B = build("kw_916_high", dict(kw_scene(), aspect="9:16", caption_y=1000), words=WORDS)
ok(stop is None and items(B)["kw"]["y"] < 940, f"9:16 with caption_y 1000: kw moves up to y {items(B)['kw'].get('y')}", out)
out, stop, B = build("kw_foot", kw_scene(beats=[{"t": 0, "set": {"name": "ocean"}, "items": [dict(KW)]},
                                                {"t": "@and", "footage": {"src": "clip3s.mp4"}, "items": [dict(KW, t="@it", text="it ate *WHALES*")]}]),
                     words=WORDS, clip=True)
ok(stop is None and items(B, 1)["kw"]["y"] == 901 and B["beats"][1].get("_foot"), "a footage beat's kw moves the same way", out)
for cy, was in ((700, 601), (150, 51), (60, -39)):                 # what 2993687 did with them: over the subject / off the frame
    out, stop, B = build(f"kw_cy{cy}", kw_scene(caption_y=cy), words=WORDS)
    ok(stop is None and "y" not in items(B)["kw"] and "y" not in items(B)["big"] and "WARNING" not in out,
       f"subtitles at caption_y {cy}, above the kw's rows at 940: it stays at 940 (no \"y\" written; it went to y {was})", out)
out, stop, B = build("kw_cy1030", kw_scene(caption_y=1030), words=WORDS)
ok(stop is None and "y" not in items(B)["kw"] and items(B)["big"]["y"] == round(1030 - .75 * 46 - ST.KW_GAP - ST.KW_REACH * 90) == 912,
   "subtitles at caption_y 1030: just under the rows a size-62 kw covers at 940 - it stays (2993687 moved it to 931); a size-90 one "
   "reaches into them - it moves (y 912)", out)
out, stop, B = build("kw_cy900", kw_scene(caption_y=900), words=WORDS)
ok(stop is None and items(B)["kw"]["y"] == round(900 - .75 * 46 - ST.KW_GAP - ST.KW_REACH * 62) == 801,
   f"subtitles at caption_y 900, over the kw's *hot* caps at 940: it moves above them (y {items(B)['kw'].get('y')})", out)
out, stop, B = build("kw_noroom", kw_scene(beats=[{"t": 0, "set": {"name": "ocean"}, "items": [dict(KW, size=800)]},
                                                  {"t": "@and", "set": {"name": "ocean"}, "items": [dict(KW, t="@it", text="it ate *WHALES*")]}]),
                     words=WORDS)
ok(stop is None and "y" not in items(B)["kw"] and out.count("WARNING beat 0: the kw 'almost *TWICE* as long' sits on the captions") == 1
   and out.count("no room above them") == 1 and items(B, 1)["kw"]["y"] == 901,
   "a kw with no room above the subtitles inside the frame (size 800) stays at 940 with ONE WARNING naming its beat; the next beat's moves", out)
out, stop, B = build("kw_strings", kw_scene(caption_size="46", caption_y="1000", beats=[{"t": 0, "set": {"name": "ocean"}, "items": [
    dict(KW, size="90"), dict(KW, id="word", size="big")]}]), words=WORDS)
ok(stop is None and items(B)["kw"]["y"] == 882 and items(B)["word"]["y"] == 901 and B["caption_size"] == "46",
   "numeric strings engine.js reads (\"size\": \"90\", \"caption_size\": \"46\", \"caption_y\": \"1000\") build as those numbers (y 882; "
   "they stopped the build with a TypeError) and stay as typed; \"size\": \"big\" = the default 62 (y 901)", f"{stop}\n{out}")
out, stop, B = build("kw_win", dict(kw_scene(window={"y": "430", "h": 1220}), aspect="9:16"), words=WORDS)
ok(stop is None and "y" not in items(B)["kw"], "9:16 with a window whose \"y\" is a numeric string: builds, the kw keeps 940 (captions at 1760)",
   f"{stop}\n{out}")

print("3. a footage crop in other digits is ignored like any bad crop")


def foot(name, fo, beat_t=1, dur=4, clip=True):
    sc = {"aspect": "16:9", "duration": dur, "caption_style": "none", "beats": [
        {"t": 0, "set": {"name": "ocean"}, "items": [{"type": "creature", "kind": "shark", "x": 540, "y": 950}]},
        {"t": beat_t, "footage": fo, "items": [{"type": "namelabel", "text": "Clip", "x": 150, "y": 190}]}]}
    out, stop, B = build(name, sc, clip=clip)
    cut = os.path.join(TMP, name, "hf", "assets", "foot_001.mp4")
    key = open(cut + ".cachekey", encoding="utf-8").read() if os.path.exists(cut + ".cachekey") else None
    return out, stop, cut, key


for nm, crop in (("fullwidth", "crop=１２８０:７２０"), ("Arabic-Indic", "crop=١٢٨٠:٧٢٠")):
    out, stop, cut, key = foot("crop_" + nm[:4], {"src": "clip3s.mp4", "crop": crop})
    ok(stop is None and "is ignored - only crop=W:H" in out and key and key.split("|")[4] == "", f"crop in {nm} digits: WARNING, cut without it", out)
out, stop, cut, key = foot("crop_ascii", {"src": "clip3s.mp4", "crop": "crop=320:180:160:90"})
ok(stop is None and "is ignored" not in out and key and key.split("|")[4] == "crop=320:180:160:90", "an ASCII crop is used", out)

print("4. footage past the clip's end / shorter than its beat / a cut without frames / a Matroska clip's video length")
frames = lambda p: ST._frames(p) if os.path.exists(p) else None
out, stop, cut, key = foot("foot_past", {"src": "clip3s.mp4", "from": 5})
ok(stop is None and "footage \"from\" 5 s is past the end of clip3s.mp4 (3.00 s long) - the clip starts at 0" in out
   and key and key.split("|")[2] == "0.000" and frames(cut) == 90, "\"from\" 5 on a 3 s clip: WARNING, the clip from 0 (90 frames, cached)", out)
out, stop, cut, key = foot("foot_short", {"src": "clip3s.mp4", "from": 1.5})
ok(stop is None and f"footage clip3s.mp4 has 1.50 s from 1.5 s on, its beat lasts 3.00 s - {ST.FOOT_AFTER} for the last 1.50 s" in out
   and frames(cut) == 45, "1.5 s of clip for a 3 s beat: WARNING, built (45 frames)", out)
out, stop, cut, key = foot("foot_fits", {"src": "clip3s.mp4", "from": .5}, dur=3)
ok(stop is None and "WARNING" not in out and frames(cut) == 75, "a clip that covers its beat: no warning (2 s beat + .5 s cut)", out)
real = ST._clip_len
ST._clip_len = lambda p: None                                      # ffprobe cannot read the length: only the cut's own check is left
try:
    out, stop, cut, key = foot("foot_zero", {"src": "clip3s.mp4", "from": 5})
finally:
    ST._clip_len = real
ok(stop == "[stickman] beat 1: the footage cut of clip3s.mp4 has no frames - the clip is of a length ffprobe cannot read, \"from\" 5 s"
   and not os.path.exists(cut) and key is None, "a 0-frame cut: the build stops in one line, nothing cached", f"{stop}\n{out}")
out, stop, cut, key = foot("foot_zero", {"src": "clip3s.mp4", "from": 5})
ok(stop is None and frames(cut) == 90, "the same scene with the length readable: WARNING, cut from 0", out)
got = ST._clip_len(MKV)
ok(got and abs(got[0] - 3.0) < .01 and got[1] == "its video's 90 frames at 30 fps" and ST._clip_len(CLIP) == (3.0, "its video stream's duration"),
   f"a Matroska clip (no stream duration) of 3 s of video + 10 s of sound: its video's length, {got} - not the file's 10 s", str(got))
out, stop, cut, key = foot("foot_mkv", {"src": "clip3s_a10.mkv", "from": 5}, clip=MKV)
ok(stop is None and "footage \"from\" 5 s is past the end of clip3s_a10.mkv (3.00 s long) - the clip starts at 0" in out and frames(cut) == 90,
   "...so \"from\" 5 on it = the WARNING and the clip from 0 (90 frames; it stopped saying the clip is 10.02 s long)", f"{stop}\n{out}")
real_frames = ST._frames
ST._frames = lambda p: None if p.endswith(".mkv") else real_frames(p)   # its frames uncountable: only the file's length is left
try:
    out, stop, cut, key = foot("foot_mkv_file", {"src": "clip3s_a10.mkv", "from": 5}, clip=MKV)
finally:
    ST._frames = real_frames
ok(str(stop).startswith("[stickman] beat 1: the footage cut of clip3s_a10.mkv has no frames - the clip measured 10.0")
   and str(stop).endswith(" s (the file's duration = its longest stream; ffprobe read no length of the video itself), \"from\" 5 s")
   and not os.path.exists(cut) and key is None, "...with only the file's length readable: the 0-frame stop line names what it measured", f"{stop}\n{out}")

print("5. \"sound\": {\"auto\": false} without an \"sfx\" list")
d = os.path.join(TMP, "noauto")
os.makedirs(d)
json.dump({"duration": 3, "sound": {"auto": False}, "beats": [{"t": 0, "set": "street", "items": [{"type": "fig", "id": "bob", "act": "wave"}]}]},
          open(os.path.join(d, "scene.json"), "w"))
r = subprocess.run([sys.executable, "-m", "studio.stickman", "check", d], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                   errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=600)
ok(r.returncode == 0 and "Traceback" not in r.stderr and "1 beats, 1 items, 0 captions, 0 sfx, 3.0 s" in r.stdout
   and os.path.exists(os.path.join(d, "hf", "built.json")), f"python -m studio.stickman check: exit {r.returncode}, \"0 sfx\"", r.stdout + r.stderr)
json.dump({"duration": 3, "sound": {"auto": False}, "sfx": [{"t": 1, "kind": "pop"}], "beats": [{"t": 0, "items": []}]},
          open(os.path.join(d, "scene.json"), "w"))
r = subprocess.run([sys.executable, "-m", "studio.stickman", "check", d], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                   errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=600)
ok(r.returncode == 0 and "1 sfx" in r.stdout, "...with its own \"sfx\" list: that one sound", r.stdout + r.stderr)
print(f"ALL OK ({N[0]} checks)")
