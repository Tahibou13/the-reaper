"""Sharing an add-on keeps the studied creator's work private (2026-11-11: 4 of the 7 styles members shared carried it - a preview
cut from the channel they copied, its music, the channel's saved details, a full-size copy of the preview, their private Reaper notes
as the card's text). No network, no render (ffmpeg makes the test clips), the antivirus and the gh login patched out.

  .venv\\Scripts\\python.exe tools\\addons_share_selftest.py

 1. a style whose demo clips were cut from the studied video (app.reaper clips): the package has no preview.mp4 / poster.jpg and no
    reel.mp4 / channel.json / request notes / ref/ / refs/ / research/ / demo_src/ / hf/; the card's text is the member's own words
    with the links taken out (never the private notes); the scan passes and says why the preview stayed on the PC
 2. the same style with demo clips of other footage: the preview + poster are kept ("kept: none of its demo clips ...")
 3. a stray picture cut from the studied video (a zoom frame at the top level) is left out; a picture of other footage stays
 4. a demo() that opens ref/ itself: the preview is left out (a docstring or CSS text that only mentions research/ is no path)
 5. the studied video gone from this PC: the preview is kept, the check says "not checked", the scan warns (Papa Tahibou TALL checks by hand)
 6. a style named after the channel it was studied from does not export; name="..." exports it under that name (manifest + its
    request.json); a name that only shares a word with the channel exports with a warning
 7. the scan: reel.mp4 / channel.json / private request notes in a hand-made style package block; a description with a YouTube link
    or an @handle blocks; music warns; an export from an older tool (no preview_check) warns; a guide's link only warns
 8. descriptions: a preset's long notes end on a sentence or a whole word, never mid-word (2026-11-11: the first approved preset's
    market card stopped in the middle of "previous")
 9. the studied creator's name never ships: theme.py's catalog strings, comments, the description, the niche, a one-video request's
    uploader, a channel link's @handle, Arabic and 3-letter names; whole words only (TED-Ed is not in "Animated Education"); a
    niche-word channel (HISTORY) only warns; an id that carries the name gets a fresh one in the package
10. a file theme.py needs that shows the studied video stops the export; keep= ships it (and keep=preview the preview) for Papa Tahibou TALL's
    hand check; a package picture from the studied video takes the preview out too; the preview itself is compared
11. the studied video gone: the pictures and clips are "not checked" and the scan says Papa Tahibou TALL checks them by hand
12. the card's text and the scan agree (a bare youtube.com passes, a channel link blocks), hf/ blocks, a huge description blocks fast
13. the frame check (studio/refmatch.py, 2026-11-12; the 2026-11-11 review: 1 in 3 real cuts missed, flat graphics flagged): clips
    cut off the sampling grid from moving footage, their stills, a stray still, an HEVC and a 4:3 reference are found; flags, an
    arrow, a paper texture and a slow push-in never match a reference that ends on a white card; unrelated footage is not flagged
14. the studied videos' indexes are kept in research/.frame_index (never packed): a 2nd export reads no studied video again, a
    changed (touched) one is read again and its old entry goes, a damaged entry is rebuilt, two checks at once leave one good entry
15. a package file the frame check cannot read is left out as "could not be checked" (its own line in the manifest and the scan),
    keep= ships it for Papa Tahibou TALL's hand check; theme.py needing one stops the export; an unreadable preview takes the poster with it
The 2026-11-12 review of the frame check's port (Build A) - each of these failed on the round-1 code (6f0a686 + its port):
16. FAIL CLOSED: a studied video that cannot be read, or only in part, stops the export with what to do (nothing is written); a
    demo clip that cannot be read takes the preview with it
17. ffmpeg / ffprobe are found like everywhere in the studio (PATH, else the WinGet folder): with PATH missing ffmpeg the check runs
18. no FFmpeg at all, or a frame check that cannot run (numpy / OpenCV broken): the export stops
19. a clip with 2 video tracks or a cover picture (also as preview.mp4) is left out as "could not be checked"
20. pictures inside text files (data: URIs - base64, %-encoded, nested in an SVG - in theme.py, an SVG, a .css, a .md; base64 in a
    JSON value): a hit or an unreadable one stops the export naming the file, keep=<file> ships it for Papa Tahibou TALL; icons < 2 KB and SVG
    vectors ship; the scan warns (data: URIs count as "long encoded-looking strings")
21. EXIF orientation 5-8 and a JPEG density that made ffmpeg's pixels 2:1: checked upright with square pixels, as a browser shows it
22. animated WebP / APNG with a clean first frame, an MJPEG AVI named .webp (the scan wants 'WEBP' at byte 8), a multi-page TIFF:
    every frame / page is checked
23. a (nearly) see-through picture is checked on its colours too
24. cache/, __pycache__/, demo_pack/ (+ its check frames), hidden folders / files and "Research/" never ship, the scan blocks them;
    demo_pack/CREDITS.md ships as CREDITS.md
25. Preview.mp4 / Poster.jpg are the preview (cross-checked, shipped as preview.mp4); names differing only in case stop / block
26. a preview older than its demo clips stops the export (the render's note research/preview_src.json, else the file times)
27. the scan names the pictures and clips with a "not checked" preview; keep=preview never claims the poster was found; indexes keyed
    inside the style (a moved style reads nothing again) and pruned; free_space lists research/.frame_index; the package goes
    through a temp file (two exports at once); SKILL.md matches the export's own words
Round 2 of the frame check (m_ship-2.0, 2026-11-13) - fixtures from the repo's own library/stock clips and a creator template
drawn here. On main (83a9754: no studio/refmatch.py, no frame check at all) the test cannot import the check, and main's export
ships preview.mp4 / poster.jpg whatever its demo clips show (32 fails there); on the round-1 matcher (m_ship-1.0,
887b818) 25 of 30 fail - the 5 that pass there are the clip on its 'blur' copy (round 1's 9:16 centre view finds it) and 4
regression guards of 31 (the member's own media must STAY clean now that the mirrored, border and crop passes run):
28. crops / zooms of the studied video: a 1.2x zoom, a 7 % punch-in, a 1.45x zoom into a corner, the left quarter cut off, the
    2.39:1 band of a letterboxed video scaled to 16:9, a 1:1 square cut off-centre, a 1.6x centred zoom, a 9:16 cut off-centre
    that follows the subject - all found
29. inside a border: letterboxed in 9:16, over its own blurred copy (fit_vf 'blur'), a ~1:1 cut in a box on its blurred copy
    (fit_vf 'box'), in a white frame, under a meme caption - found
30. mirrored: a clip, a still, mirrored + zoomed 1.1x - found
31. the member's OWN render in the creator's layout is clean: the creator's grid card with other words (picture, clip, zoomed),
    the creator's lower third over the member's footage, the member's footage zoomed / mirrored / on its blurred copy, a library
    style's whole preview (these are held by the static-copy gate, not by Z_BF / Z_TEX / _region_fine); the member's ONE-box
    title card on the creator's graph-paper template and its photo frame with the member's own photo (2026-11-13 review: flagged
    1.40-1.70 by the "copy under one box" exception, and - the card right after the creator's grid card - by the card-to-card
    switch read as motion: _gate's held rule); the creator's TV set with the member's own footage on its screen (only the moving-block
    gate keeps it clean: with DYN_BF ~0 it is a hit)
32. the real export: a demo clip that is a mirrored 1.2x zoom of the studied video takes the preview out; the member's own card in
    the creator's grid ships
33. the index: METHOD_VERSION m_ship-2.0 with the moving-block map (footage moves, the card does not); a round-1 entry or one
    without the map is indexed again
The 2026-11-13 review of round 2 - each of these failed on the round-2 code before its fix (proved with the pre-fix refmatch.py /
addons.py loaded under their real names):
34. what a file IS decides, not its name: the studied video's frame / clip saved as .txt / .json / .css / .md, an MP4 named .mp3,
    a font that is 'wOF2' + 12 zero bytes + a JPEG, a real font / an mp3 with a frame after its data, an mp3 with the frame as its
    cover - none ships (8 found, the cover one "could not be checked"), the scan blocks each in a hand-made package (a file starts
    with its signature; text is UTF-8 text; a font's tables / header length cover the whole file; no picture inside sound / a
    font; no ID3 cover), keep= turns the block into a warning; a plain mp3 and a real font still ship
35. a variable-rate GIF / APNG / animated WebP (another picture 5 s, 10 x 40 ms of the studied clip, 5 s more) is found: it is
    decoded at its finest rate, not its 1.2 fps average
36. a clip carried in the ALPHA plane (white colours) as an APNG, an animated WebP and a VP9 WebM with alpha is found (composited
    through its transparency); the member's own see-through overlay stays clean
37. several studied frames in ONE picture: the Reaper's own research sheet (tile=6x9), a 3x3 sprite sheet, a film strip, a still at
    0.4x on a plain card are found cell by cell at the picture's own size; a contact sheet of the member's own footage is clean;
    the real export leaves the sprites and the strip out
38. a 20-min reel of other footage with a 1.5 s exact cut of the studied video in it is never clean (over 300 s: "could not be
    checked"; up to 300 s every decoded frame is searched)
39. a link to the studied video's thumbnail (i.ytimg.com/vi/<id>/...) in a CSS url(), an SVG xlink:href, a JSON value stops the
    export and blocks in the scan; @media, a bare "youtube.com" and a CREDITS.md crediting a clip's video page pass (that one warns)
40. (2026-11-15, Video Reaper borrow + member slots) a style that borrows a catalog template (app.reaper borrow) and holds the
    member's own slot files: theme.py ships with its BORROWED block, the scan passes it, the copy installed elsewhere draws the
    borrowed gauge in the style's colours; slots/ never ships (the export says so) and the scan blocks it in a hand-made package
41. (2026-11-15 review; fails on af9aab9) only the TOP-level slots/ is the member's own: a style's own assets/slots/ folder ships, the
    installed copy draws it, the scan passes it (any case); a top-level slots/ still never ships and still blocks
42. (2026-11-15, the check of d1498e0; fails there) catalog_build/ and drawn_build/ at the top of a style (what `app.reaper drawn` set
    aside) never ship and block in a hand-made package; a style's own assets/drawn_build/ deeper in ships
43. (2026-11-22, security report 1, H-02; fails on efd684d) a package with '../escape.json' and a drive-letter name (both pointing
    inside this test's temp folder) is BLOCKED with both "unsafe path" lines and neither file exists afterwards (main wrote both,
    then blocked); a link, a NUL / a backslash / a line break in a raw name block too - for all of these the scan writes nothing
    at all (every open() of studio/addons.py watched); a name of other characters (a comma, brackets) blocks and that file is never
    unpacked (the rest of the scan goes on); a good package still passes, unpacked inside the scan's temp folder only; a package
    without manifest.json says ok False (main: no "ok" - _print_report crashed)
"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, time, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N, BAD = [0], []
try:                                       # (a check's line can name an Arabic channel: a Windows console / redirect in cp1252
    sys.stdout.reconfigure(errors="backslashreplace")    # crashed case 9 on the builder PC, 2026-11-13 - the text, never the check)
except (AttributeError, ValueError):
    pass


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


from studio import addons as A, refmatch as R, user_styles as U    # noqa: E402

TMP = tempfile.mkdtemp(prefix="addons_share_")
A.OUT = os.path.join(TMP, "addons_out")
A._author = lambda: "member"
A.antivirus = lambda path: (False, True, "skipped in the selftest")
SID = "zz_share_selftest"
D = os.path.join(U.DIR, SID)


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def clip(src_args, out, secs, extra=()):
    ff(*src_args, "-t", str(secs), *extra, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out)


def cut(src, out, a, d):                       # exactly what app.reaper clips does
    ff("-ss", str(a), "-t", str(d), "-i", src, "-an", "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
       "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", out)
    ff("-ss", f"{d / 2:.2f}", "-i", out, "-frames:v", "1", "-q:v", "3", out[:-4] + ".jpg")


def build(name="Night Desk Motion", channel=True, demo_from_ref=True, theme=None):
    shutil.rmtree(D, ignore_errors=True)
    for sub in ("ref", "refs", "research", "demo_src", "hf"):
        os.makedirs(os.path.join(D, sub))
    shutil.copy(REF, os.path.join(D, "ref", "ref.mp4"))
    open(os.path.join(D, "theme.py"), "w", encoding="utf-8").write(theme or THEME)
    json.dump({"id": SID, "name": name, "niche": "true-crime documentaries",
               "notes": "Reap this style deeply, everything must look the same: https://www.youtube.com/@ZzSelftestCreator (the video "
                        "'How they did it' by Zz Selftest Creator) - Google image search allowed",
               "files": ["ref/ref.mp4"], "status": "ready"}, open(os.path.join(D, "request.json"), "w", encoding="utf-8"))
    json.dump({"note": "moved"}, open(os.path.join(D, "request.moved_to_pack.json"), "w"))
    if channel:
        json.dump({"id": SID, "channel": {"name": "Zz Selftest Creator", "url": "https://www.youtube.com/@ZzSelftestCreator"}},
                  open(os.path.join(D, "channel.json"), "w", encoding="utf-8"))
    open(os.path.join(D, "research", "BREAKDOWN.md"), "w").write("the study")
    open(os.path.join(D, "hf", "index.html"), "w").write("<html></html>")
    if demo_from_ref:
        cut(REF, os.path.join(D, "demo_src", "a.mp4"), 6, 3)
        cut(REF, os.path.join(D, "demo_src", "b.mp4"), 14, 2.5)
    else:
        cut(OTHER, os.path.join(D, "demo_src", "a.mp4"), 1, 3)
    for f in ("preview.mp4", "reel.mp4"):                 # (rendered AFTER its demo clips, like app.reaper preview)
        shutil.copy(OTHER, os.path.join(D, f))
    shutil.copy(OTHER_JPG, os.path.join(D, "poster.jpg"))


def rendered():                                     # the preview was rendered again just now (after a demo clip changed)
    for f in ("preview.mp4", "poster.jpg"):
        p = os.path.join(D, f)
        if os.path.exists(p):
            b = open(p, "rb").read()                # (read first: open(p, "wb") empties it)
            open(p, "wb").write(b)


def no_pkg(sid=SID):                                # no package of that style left in A.OUT (an export that stops writes none)
    p = os.path.join(A.OUT, f"{sid}-1.0.ybaddon")
    if os.path.exists(p):
        os.remove(p)
    return p


def stops(sid=SID, **kw):                           # the export stops: (its message, no package written) - "" when it did not stop
    p = no_pkg(sid)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            A.export_style(sid, **kw)
    except SystemExit as e:
        return str(e), not os.path.exists(p)
    return "", not os.path.exists(p)


def frame(t, out, vf=None):                          # a frame of the studied video at t s
    ff("-ss", str(t), "-i", REF, "-frames:v", "1", *(("-vf", vf) if vf else ()), "-q:v", "3", out)
    return out


def found(path, idx):                         # the frame check: the file comes from the studied video(s)
    return R.match(path, idx)["why"] == "hit"


def clean(path, idx):                         # ... it does not (a file the check cannot read is never clean)
    return R.match(path, idx)["why"] in ("clean", "flat")


def export(sid=SID, **kw):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        p = A.export_style(sid, **kw)
    with zipfile.ZipFile(p) as z:                  # (closed at once: Windows locks an open zip)
        return p, set(z.namelist()), json.loads(z.read("manifest.json")), out.getvalue(), json.loads(z.read("request.json"))


THEME = ('"""A test style (numbers: research/BREAKDOWN.md)."""\nimport os\nHERE = os.path.dirname(os.path.abspath(__file__))\n'
         'THEME = {"css": "/* research/BREAKDOWN.md: the measured sizes */ .t{color:#fff}"}\nSTYLE = {}\n\n\ndef demo(hf):\n'
         '    """python -m app.reaper preview: every device once at research/devices.json\'s times"""\n'
         '    S = lambda f: os.path.join(HERE, "demo_src", f)\n    return [S("a.mp4"), S("b.mp4")]\n')
try:
    REF, OTHER = os.path.join(TMP, "ref.mp4"), os.path.join(TMP, "other.mp4")
    clip(["-f", "lavfi", "-i", "mandelbrot=s=640x360:rate=25"], REF, 24)              # the studied video
    clip(["-f", "lavfi", "-i", "testsrc2=s=1280x720:rate=25"], OTHER, 8)                # footage the member may share
    OTHER_JPG = os.path.join(TMP, "other.jpg"); ff("-ss", "2", "-i", OTHER, "-frames:v", "1", "-q:v", "3", OTHER_JPG)

    print("1. demo clips cut from the studied video")
    try:
        build()
        p, names, man, out, z = export(description="A calm true-crime look: case-file cards and red string - see "
                                                   "https://www.youtube.com/@ZzSelftestCreator")
        ok("theme.py" in names and "request.json" in names, "the style itself is packed (theme.py + a fresh request.json)")
        ok(not names & {"preview.mp4", "poster.jpg"}, f"preview.mp4 + poster.jpg left out: {man.get('preview_check')}")
        ok(str(man.get("preview_check")).startswith("left out: it shows clips of the video you studied")
           and "demo_src/a.mp4" in man["preview_check"] and "demo_src/b.mp4" in man["preview_check"],
           "the check names the demo clips that come from the studied video")
        ok(not names & {"reel.mp4", "channel.json", "request.moved_to_pack.json"}, "no reel.mp4, channel.json or old request notes")
        ok(not any(n.split("/")[0] in ("ref", "refs", "research", "demo_src", "hf") for n in names), "no ref/ refs/ research/ demo_src/ hf/")
        rq = z
        ok("notes" not in rq and "youtube" not in json.dumps(rq).lower(), "the packed request.json carries no private notes or links")
        ok(man["description"] == "A calm true-crime look: case-file cards and red string - see", f"the card text = the member's words, link "
           f"taken out: {man['description']!r}")
        ok("youtube" not in json.dumps(man).lower() and "zz selftest creator" not in json.dumps(man).lower(),
           "the manifest names no channel and no link")
        rep = A.scan(p)
        ok(rep["ok"], f"the scan passes: {rep['block']}")
        ok(any(w.startswith("preview.mp4 / poster.jpg left out") and "app.reaper preview" in w for w in rep["warn"]),
           "the scan report (shown on the page) says why the preview stayed home and how to make one to share")
        p2, _, man2, out2, _ = export()
        ok(man2["description"] == "A video style for true-crime documentaries, made with the Video Reaper."
           and "Reap this style" not in json.dumps(man2), f"no description: a plain one, never the private notes ({man2['description']!r})")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 1 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("2. demo clips of other footage")
    try:
        build(demo_from_ref=False)
        p, names, man, out, z = export(description="Case-file cards.")
        ok({"preview.mp4", "poster.jpg"} <= names, f"preview + poster kept: {man.get('preview_check')}")
        ok(man.get("preview_check") == "kept: neither the preview nor any of its clips comes from the video you studied", "the check says why")
        ok(not names & {"reel.mp4", "channel.json"}, "reel.mp4 + channel.json still left out")
        rep = A.scan(p)
        ok(rep["ok"] and any("no CREDITS.md" in w for w in rep["warn"]), "the scan passes and asks for a CREDITS.md for the preview")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 2 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("3. stray pictures")
    try:
        ff("-ss", "18", "-i", REF, "-frames:v", "1", "-q:v", "3", os.path.join(D, "z1.jpg"))
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        shutil.copy(OTHER_JPG, os.path.join(D, "assets", "badge.jpg"))
        open(os.path.join(D, "CREDITS.md"), "w").write("demo footage: ffmpeg testsrc2 (generated)")
        p, names, man, out, z = export(description="Case-file cards.")
        ok("z1.jpg" not in names and man.get("left_out") == ["z1.jpg"], f"a frame of the studied video is left out ({man.get('left_out')})")
        ok("assets/badge.jpg" in names and "CREDITS.md" in names, "a picture of other footage and CREDITS.md stay")
        rep = A.scan(p)
        ok(rep["ok"] and any(w.startswith("left out (they show the video you studied): z1.jpg") for w in rep["warn"])
           and not any("no CREDITS.md" in w for w in rep["warn"]), "the scan lists it; with CREDITS.md no credits warning")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 3 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("4. a demo() that opens the studied video itself")
    try:
        build(demo_from_ref=False, theme=THEME.replace('return [S("a.mp4"), S("b.mp4")]', 'return [os.path.join(HERE, "ref", "ref.mp4")]'))
        p, names, man, out, z = export(description="x.")
        ok(not names & {"preview.mp4", "poster.jpg"} and "opens the video you studied" in man.get("preview_check", ""),
           f"preview left out: {man.get('preview_check')}")
        ok(not A._demo_reads_ref(THEME) and A._demo_reads_ref('X = "refs/v1_w1.mp4"') and A._demo_reads_ref('x = "research/f_12.jpg"'),
           "a docstring / CSS text naming research/BREAKDOWN.md is no path; a refs/ or research/ path string is")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 4 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("5. the studied video is not on this PC any more")
    try:
        build()
        shutil.rmtree(os.path.join(D, "ref"))
        p, names, man, out, z = export(description="x.")
        ok({"preview.mp4", "poster.jpg"} <= names and man.get("preview_check", "").startswith("not checked"),
           f"preview kept, not checked: {man.get('preview_check')}")
        rep = A.scan(p)
        ok(rep["ok"] and any("Papa Tahibou TALL checks it by hand" in w for w in rep["warn"]), "the scan says Papa Tahibou TALL checks it by hand")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 5 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("6. named after the studied channel")
    try:
        build(name="Zz Selftest Creator Motion Fast", demo_from_ref=False)
        old = os.path.join(A.OUT, f"{SID}-1.0.ybaddon")
        if os.path.exists(old):
            os.remove(old)
        try:
            export()
            ok(False, "a style named after its channel does not export")
        except SystemExit as e:
            ok("carries the name of the channel" in str(e) and 'name="' in str(e) and not os.path.exists(old),
               f"refused with the way out: {str(e)[:120]}")
        p, names, man, out, z = export(name="Night Desk Motion", description="Case-file cards.")
        ok(man["name"] == "Night Desk Motion" and z["name"] == "Night Desk Motion",
           "name=... exports it under that name (manifest + request.json)")
        build(name="Selftest Night Look", demo_from_ref=False)
        p, names, man, out, z = export(description="Case-file cards.")
        ok('shares "selftest"' in out and man.get("name_note") and any("give the style a name of its own" in w for w in A.scan(p)["warn"]),
           "a name sharing a word with the channel exports, with a warning")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 6 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("7. the scan of hand-made packages")
    try:
        th = {"theme.py": b"THEME = {}\nSTYLE = {}\n"}
        base = {"name": "Hand Made", "kind": "style", "version": "1.0", "author": "member", "description": "A look.", "preview_check": "no preview"}

        def pk(i, files, **m):                          # (its own theme: case 14's threads re-use the name th)
            with contextlib.redirect_stdout(io.StringIO()):
                return A.scan(A._pack(dict(base, id=f"zz_hand_{i}", **m), dict({"theme.py": b"THEME = {}\nSTYLE = {}\n"}, **files)))
        r = pk(1, {"reel.mp4": open(OTHER, "rb").read()})
        ok(not r["ok"] and any(b.startswith("reel.mp4") for b in r["block"]), "reel.mp4 blocks")
        r = pk(2, {"channel.json": b'{"channel": {"name": "x"}}', "request.moved_to_pack.json": b"{}"})
        ok(not r["ok"] and any(b.startswith("channel.json") for b in r["block"]) and any(b.startswith("request.moved") for b in r["block"]),
           "channel.json and old request notes block")
        r = pk(3, {}, description="Clone of https://www.youtube.com/watch?v=abc")
        ok(not r["ok"] and any("links a channel or a video" in b for b in r["block"]), "a YouTube link in the description blocks")
        r = pk(4, {}, description="Inspired by @SomeCreator")
        ok(not r["ok"] and any("@handle" in b for b in r["block"]), "an @handle in the description blocks")
        r = pk(5, {"music/bed.mp3": b"ID3" + b"\x00" * 64})
        ok(r["ok"] and any(w.startswith("music/bed.mp3") for w in r["warn"]), "music inside a style warns")
        r = pk(6, {"preview.mp4": open(OTHER, "rb").read()}, preview_check=None)
        ok(r["ok"] and any("older version of the tool" in w for w in r["warn"]), "an export from an older tool (no preview_check) warns")
        r = pk(7, {"preview.mp4": open(OTHER, "rb").read()}, preview_check="left out: it shows clips of the video you studied (a.mp4)")
        ok(not r["ok"] and any("although the export left them out" in b for b in r["block"]), "a preview put back after the export blocks")
        with contextlib.redirect_stdout(io.StringIO()):
            g = A.scan(A._pack({"id": "gde_zz_hand", "name": "Cloud", "kind": "guide", "version": "1.0", "author": "member",
                                "description": "Set up as in https://www.youtube.com/watch?v=abc"}, {"guide.md": b"# Steps\n" * 20}))
        ok(g["ok"] and any("links a channel or a video" in w for w in g["warn"]), "a guide's video link only warns")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 7 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("8. descriptions never stop mid-word")
    try:
        notes = ("Frame-by-frame breakdown of an official game trailer, 12-18 min, every line shows the exact detail being talked about. "
                 "FOOTAGE: download the official trailers WHOLE with studio.rushes (the new trailer first, earlier trailers for 'we already "
                 "saw this'), crop letterbox bars, cut only clean single camera shots (slow a short take up to 2x, never run across a trailer "
                 "cut). For comparisons use the previous games' OFFICIAL gameplay/trailers (e.g. GTA V, RDR2), and for real-world proof one "
                 "short real clip.")
        with contextlib.redirect_stdout(io.StringIO()):
            pz = A.export_preset("Zz Trailer Breakdown", "gamehype", niche="gaming", notes=notes)
        with zipfile.ZipFile(pz) as zz:
            dsc = json.loads(zz.read("manifest.json"))["description"]
        ok(len(dsc) <= 400 and dsc.endswith(".") and notes.startswith(dsc), f"a preset's card ends on a sentence: ...{dsc[-40:]!r}")
        w = A._short("trailer " * 80, 400)
        ok(len(w) <= 400 and w.endswith("trailer…"), f"no sentence end: cut on a whole word + … ({w[-20:]!r})")
        ok(A._short("short text", 400) == "short text", "a short text stays as it is")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 8 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("9. the studied creator's name never ships")
    try:
        th9 = THEME.replace('STYLE = {}', 'STYLE = {"name": "Zz Selftest Creator Motion", "tagline": "Zz Selftest Creator Motion look", '
                            '"planner": "STYLE: Zz Selftest Creator Motion"}')
        build(name="Zz Selftest Creator Motion", demo_from_ref=False, theme=th9)
        try:
            export()
            ok(False, "theme.py's STYLE name carrying the channel does not export")
        except SystemExit as e:
            ok("carries the name of the channel" in str(e), f"refused: {str(e)[:100]}")
        p, names, man, out, z = export(name="Night Desk Motion", description="Case-file cards.")
        with zipfile.ZipFile(p) as zz:
            packed = {n: zz.read(n).decode("utf-8", "replace") for n in zz.namelist() if n.endswith((".py", ".json", ".css", ".md"))}
        st = A._display_names(packed["theme.py"])
        ok(st.get("name") == "Night Desk Motion" and st.get("tagline") == "Night Desk Motion look" and "STYLE: Night Desk Motion" in packed["theme.py"],
           f"name= renames the packed theme.py's catalog strings too ({st})")
        ok(not any("zz selftest creator" in t.lower() or "zzselftestcreator" in t.lower() for t in packed.values()),
           "no file of the package names the channel")
        ok(A._display_names(open(os.path.join(D, "theme.py"), encoding="utf-8").read()).get("name") == "Zz Selftest Creator Motion",
           "the member's own theme.py is untouched")
        build(name="Night Desk", demo_from_ref=False, theme=THEME.replace("import os", "import os  # rebuilt from Zz Selftest Creator's video"))
        try:
            export(description="x.")
            ok(False, "a comment naming the channel stops the export")
        except SystemExit as e:
            ok("still names the channel" in str(e) and "theme.py line 2" in str(e), f"refused with the line: {str(e)[:110]}")
        build(name="Night Desk", demo_from_ref=False)
        try:
            export(description="The Zz Selftest Creator look, case-file cards.")
            ok(False, "a description naming the channel does not export")
        except SystemExit as e:
            ok("description names the channel" in str(e), f"refused: {str(e)[:90]}")
        rq = json.load(open(os.path.join(D, "request.json"), encoding="utf-8"))
        rq["niche"] = "true crime like Zz Selftest Creator, https://youtube.com/@x"
        json.dump(rq, open(os.path.join(D, "request.json"), "w", encoding="utf-8"))
        p, names, man, out, z = export(description="x.")
        ok(man["niche"] == "" and z["niche"] == "", f"a niche naming the channel stays off the card ({man['niche']!r})")
        for label, chan, nm, refused in [("a one-video request's uploader", None, "Zz Uploader Kid Motion", True),
                                         ("the @handle of the request's channel link", "handle", "ZzHandleX Motion", True),
                                         ("an Arabic channel name", "الدحيح", "الدحيح", True),
                                         ("a 3-letter channel name", "Vox", "Vox Night", True),
                                         ("letters inside other words (TED-Ed vs Animated Education)", "TED-Ed", "Animated Education", False),
                                         ("a channel named with a niche word only (HISTORY)", "HISTORY", "Dark History Docs", False)]:
            build(name=nm, channel=chan not in (None, "handle"), demo_from_ref=False)
            rq = json.load(open(os.path.join(D, "request.json"), encoding="utf-8"))
            if chan is None:
                rq["source"] = {"uploader": "Zz Uploader Kid", "url": "https://www.youtube.com/watch?v=abc"}
            elif chan == "handle":
                rq["channel"] = {"url": "https://www.youtube.com/@ZzHandleX"}
            else:
                json.dump({"id": SID, "channel": {"name": chan, "url": "https://www.youtube.com/channel/UCzz"}},
                          open(os.path.join(D, "channel.json"), "w", encoding="utf-8"))
            json.dump(rq, open(os.path.join(D, "request.json"), "w", encoding="utf-8"))
            try:
                p, names, man, out, z = export(description="x.")
                ok(not refused and (chan != "HISTORY" or bool(man.get("name_note"))),
                   f"{label}: exports" + (" with a name note" if chan == "HISTORY" else ""))
            except SystemExit as e:
                ok(refused and "carries the name of the channel" in str(e), f"{label}: refused ({str(e)[:70]})")
        SID2 = "zz_selftest_creator_motion"                   # an id that carries the channel: the add-on gets its own
        D2 = os.path.join(U.DIR, SID2)
        shutil.rmtree(D2, ignore_errors=True)
        os.makedirs(D2)
        open(os.path.join(D2, "theme.py"), "w", encoding="utf-8").write(
            '"""Night - user_styles/zz_selftest_creator_motion/theme.py"""\nID = "zz_selftest_creator_motion"\n'
            'CSS = ".zz_selftest_creator_motion-cap{color:#fff}"\n\n\ndef zz_selftest_creator_motion_title(ctx, t0, dur, **p):\n    return ID\n\n\n'
            'TEMPLATES = [zz_selftest_creator_motion_title]\n'
            'STYLE = {"name": "Night Desk Motion", "planner": \'{"type":"zz_selftest_creator_motion_title"}\'}\n')
        json.dump({"id": SID2, "name": "Night Desk Motion", "niche": "crime", "files": [], "status": "ready"},
                  open(os.path.join(D2, "request.json"), "w", encoding="utf-8"))
        json.dump({"id": SID2, "channel": {"name": "Zz Selftest Creator"}}, open(os.path.join(D2, "channel.json"), "w", encoding="utf-8"))
        try:
            p, names, man, out, z = export(SID2, description="x.")
            with zipfile.ZipFile(p) as zz:
                t2 = zz.read("theme.py").decode()
            ok(man["id"] != SID2 and "selftest_creator" not in man["id"] and z["id"] == man["id"] and man["id"] in os.path.basename(p)
               and f'ID = "{man["id"]}"' in t2 and f"def {man['id']}_title" in t2 and "zz_selftest_creator" not in t2,
               f"the add-on gets an id of its own ({man['id']}): ID, templates, CSS, request.json and the file name")
            compile(t2, "theme.py", "exec")
            ok(open(os.path.join(D2, "theme.py"), encoding="utf-8").read().count("zz_selftest_creator_motion") >= 5, "the member's style keeps its id")
        finally:
            shutil.rmtree(D2, ignore_errors=True)
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 9 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("10. a file theme.py needs / the member's word (keep=)")
    try:
        build(demo_from_ref=False, theme=THEME.replace('return [S("a.mp4"), S("b.mp4")]', 'return [os.path.join(HERE, "assets", "z1.jpg")]'))
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        ff("-ss", "18", "-i", REF, "-frames:v", "1", "-q:v", "3", os.path.join(D, "assets", "z1.jpg"))
        open(os.path.join(D, "CREDITS.md"), "w").write("demo footage: ffmpeg testsrc2 (generated)")
        try:
            export(description="x.")
            ok(False, "theme.py using a picture of the studied video stops the export")
        except SystemExit as e:
            ok("theme.py uses assets/z1.jpg" in str(e) and "keep=assets/z1.jpg" in str(e), f"refused with the way out: {str(e)[:100]}")
        p, names, man, out, z = export(description="x.", keep="assets/z1.jpg")
        rep = A.scan(p)
        ok("assets/z1.jpg" in names and "assets/z1.jpg" in (man.get("member_kept") or [])
           and rep["ok"] and any("Papa Tahibou TALL checks them by hand" in w and "assets/z1.jpg" in w for w in rep["warn"]),
           f"keep= packs it, marked for Papa Tahibou TALL's hand check ({man.get('member_kept')})")
        ok({"preview.mp4", "poster.jpg"} <= names and man.get("preview_check") == "kept: the preview itself does not show the video you studied",
           f"the preview (not flagged itself) stays: {man.get('preview_check')}")
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        ff("-ss", "18", "-i", REF, "-frames:v", "1", "-q:v", "3", os.path.join(D, "assets", "zoom.jpg"))
        p, names, man, out, z = export(description="x.")
        ok("assets/zoom.jpg" not in names and not names & {"preview.mp4", "poster.jpg"}
           and "it uses pictures / clips of the video you studied (assets/zoom.jpg)" in man.get("preview_check", ""),
           f"a package picture from the studied video takes the preview out too: {man.get('preview_check')}")
        build(demo_from_ref=False)
        cut(REF, os.path.join(D, "prev_src.mp4"), 3, 6)       # a preview cut from the studied video, its demo clips the member's own
        shutil.move(os.path.join(D, "prev_src.mp4"), os.path.join(D, "preview.mp4"))
        os.remove(os.path.join(D, "prev_src.jpg"))
        p, names, man, out, z = export(description="x.")
        ok(not names & {"preview.mp4", "poster.jpg"} and "preview.mp4 itself shows the video you studied" in man.get("preview_check", ""),
           f"the preview itself is compared: {man.get('preview_check')}")
        p, names, man, out, z = export(description="x.", keep="preview")
        rep = A.scan(p)
        ok({"preview.mp4", "poster.jpg"} <= names and str(man.get("preview_check")).startswith("kept by the member although")
           and "preview.mp4" in (man.get("member_kept") or []) and rep["ok"] and any("Papa Tahibou TALL checks" in w for w in rep["warn"]),
           f"keep=preview: it stays on the member's word, for Papa Tahibou TALL's hand check ({man.get('preview_check')[:60]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 10 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("11. the studied video gone: the other files are not checked either")
    try:
        build(demo_from_ref=False)
        os.remove(os.path.join(D, "preview.mp4"))
        os.remove(os.path.join(D, "poster.jpg"))
        ff("-ss", "18", "-i", REF, "-frames:v", "1", "-q:v", "3", os.path.join(D, "z1.jpg"))
        shutil.rmtree(os.path.join(D, "ref"))
        p, names, man, out, z = export(description="x.")
        rep = A.scan(p)
        ok(man.get("preview_check") == "no preview" and str(man.get("media_check")).startswith("not checked")
           and any("Papa Tahibou TALL checks them by hand" in w for w in rep["warn"]), f"the scan says so ({man.get('media_check')})")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 11 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("12. the card's text and the scan agree")
    try:
        r = pk(8, {}, description="Long-form explainers made for youtube.com and x.com")
        ok(r["ok"], f"a bare platform name passes ({r['block']})")
        r = pk(9, {}, description="Clips like youtube.com/@zzcreator")
        ok(not r["ok"], "a channel link without https:// blocks")
        r = pk(10, {}, niche="crime like https://www.youtube.com/@zz")
        ok(not r["ok"], "a link in the niche blocks")
        r = pk(11, {"hf/media/mm0.mp4": open(OTHER, "rb").read()})
        ok(not r["ok"] and any(b.startswith("hf/media/mm0.mp4") for b in r["block"]), "hf/ (copies of the demo clips) blocks")
        t0 = time.time()
        r = pk(12, {}, description="a-" * 40000)
        ok(not r["ok"] and any("too long" in b for b in r["block"]) and time.time() - t0 < 20, f"a huge description blocks fast ({time.time() - t0:.1f} s)")
        ok(A._clean_desc("Inspired by linktr.ee/ZzCreator, zzcreator.com and beacons.ai/zz.") == "Inspired by, and.", "creator links are taken out")
        g = os.path.join(TMP, "g.md")
        open(g, "w").write("# Steps\n" * 20)
        with contextlib.redirect_stdout(io.StringIO()):
            pg = A.export_guide("Zz Lambda", g, description="Render on AWS Lambda with @remotion/lambda - 4 min per video")
        with zipfile.ZipFile(pg) as zz:
            ok(json.loads(zz.read("manifest.json"))["description"] == "Render on AWS Lambda with @remotion/lambda - 4 min per video",
               "a guide's description stays as typed")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 12 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("13. the frame check: real cuts found (moving footage, off-grid, HEVC, 4:3, a stray still), flat graphics never flagged")
    try:
        from PIL import Image, ImageDraw
        F = os.path.join(TMP, "fc")
        os.makedirs(F, exist_ok=True)
        tex = [os.path.join(ROOT, "library", "3d", "env", n) for n in ("grass_rock.jpg", "cobble.jpg", "sand_rocks.jpg")]
        parts = []
        for i, t in enumerate(tex):                        # a moving "documentary": 3 pans of 8 s over real photos, hard cuts between
            o = os.path.join(F, f"pan{i}.mp4")
            ff("-loop", "1", "-i", t, "-t", "8", "-vf", f"scale=3840:-2,crop=1920:1080:x='min(t*{140 + 60 * i}\\,1800)':y='{120 * i}',fps=30",
               "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", o)
            parts.append(o)
        lst = os.path.join(F, "parts.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        MOV = os.path.join(F, "moving.mp4")
        ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", MOV)
        idx = [R.index(MOV)]
        hits = []
        for a, d in ((3.37, 2.5), (11.63, 2.0), (17.91, 3.1)):            # off the 0.5 s / 0.1 s grid, inside the pans
            c = os.path.join(F, f"cut_{a}.mp4")
            cut(MOV, c, a, d)
            hits.append((found(c, idx), found(c[:-4] + ".jpg", idx)))
        ok(all(h[0] for h in hits), f"clips cut at off-grid times from moving footage are found ({hits})")
        ok(all(h[1] for h in hits), f"their .jpg stills are found too ({[h[1] for h in hits]})")
        g = os.path.join(F, "grab.png")
        ff("-ss", "20.03", "-i", MOV, "-frames:v", "1", "-vf", "scale=1280:-2", g)
        ok(found(g, idx), "a stray still grabbed at 20.03 s (scaled to 1280 px) is found")
        if b"libx265" in subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True).stdout:
            HEV = os.path.join(F, "moving_hevc.mp4")
            ff("-i", MOV, "-c:v", "libx265", "-preset", "fast", "-x265-params", "log-level=error", "-an", HEV)
            c = os.path.join(F, "cut_hevc.mp4")
            cut(HEV, c, 9.47, 2.4)
            ok(found(c, [R.index(HEV)]), "a clip cut from an HEVC reference is found")
        else:
            ok(True, "HEVC: no libx265 in this FFmpeg - skipped")
        R43 = os.path.join(F, "moving_43.mp4")
        ff("-i", MOV, "-vf", "crop=1440:1080", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", R43)
        c = os.path.join(F, "cut_43.mp4")
        cut(R43, c, 14.27, 2.6)                           # the clips command scales 4:3 to cover 16:9 and centre-crops it
        ok(found(c, [R.index(R43)]), "a clip cut from a 4:3 reference (scale-to-cover crop) is found")
        # flat graphics and a slow push-in against a reference that ends on a white card with a dark box (the old false flag)
        card = os.path.join(F, "card.png")
        im = Image.new("RGB", (1920, 1080), (250, 250, 250))
        ImageDraw.Draw(im).rectangle((760, 420, 1160, 660), fill=(30, 30, 30))
        im.save(card)
        endc = os.path.join(F, "endcard.mp4")
        ff("-loop", "1", "-i", card, "-t", "4", "-vf", "fps=30", "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", endc)
        lst2 = os.path.join(F, "parts2.txt")
        open(lst2, "w").write(f"file '{parts[0]}'\nfile '{endc}'\n")
        TRAP = os.path.join(F, "trap.mp4")
        ff("-f", "concat", "-safe", "0", "-i", lst2, "-c", "copy", TRAP)
        tidx = [R.index(TRAP)]
        flats = []
        for k, (cols, horiz) in enumerate([(((0, 85, 164), (255, 255, 255), (239, 65, 53)), False), (((0, 0, 0), (221, 0, 0), (255, 206, 0)), True),
                                           (((255, 255, 255), (220, 20, 60), (255, 255, 255)), True)]):
            im = Image.new("RGB", (1200, 800), cols[0])
            dr = ImageDraw.Draw(im)
            for j, col in enumerate(cols):
                dr.rectangle((0, j * 267, 1200, (j + 1) * 267) if horiz else (j * 400, 0, (j + 1) * 400, 800), fill=col)
            p = os.path.join(F, f"flag{k}.png"); im.save(p); flats.append(p)
        im = Image.new("RGBA", (800, 400), (0, 0, 0, 0))
        ImageDraw.Draw(im).polygon([(40, 160), (560, 160), (560, 60), (760, 200), (560, 340), (560, 240), (40, 240)], fill=(255, 255, 255, 255))
        p = os.path.join(F, "arrow.png"); im.save(p); flats.append(p)
        flats.append(os.path.join(ROOT, "library", "style_pack", "collage_paper", "tex", "bg_cream.jpg"))
        push = os.path.join(F, "push.mp4")                # a member's own slow push-in on a flag
        ff("-loop", "1", "-i", flats[0], "-t", "3", "-vf", "scale=2400:-2,zoompan=z='1+0.0015*on':d=90:s=1920x1080:fps=30", "-an",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", push)
        flats.append(push)
        flagged = [os.path.basename(f) for f in flats if os.path.exists(f) and not clean(f, tidx)]
        ok(not flagged, f"flat graphics, a paper texture and a slow push-in are never flagged against a white end card ({flagged})")
        other = os.path.join(F, "other_cut.mp4")
        cut(OTHER, other, 2.13, 2.5)
        ok(clean(other, idx + tidx) and clean(other[:-4] + ".jpg", idx + tidx), "unrelated footage (and its still) is not flagged")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 13 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("14. the studied videos' indexes are kept (research/.frame_index): read once, again only when changed or damaged")
    try:
        import threading
        import numpy as np
        calls, real_index = [], R.index

        def counting(path):
            calls.append(os.path.basename(path))
            return real_index(path)

        def entries(c):
            return sorted(os.listdir(c)) if os.path.isdir(c) else []

        def loads(f):
            with np.load(f, allow_pickle=False) as zz:
                return R.from_arrays(zz) is not None
        R.index = counting
        try:
            build()
            CACHE = os.path.join(D, "research", ".frame_index")
            p, names, man, out, z = export(description="x.")
            first, e1 = list(calls), entries(CACHE)
            ok(first == ["ref.mp4"] and len(e1) == 1 and e1[0].endswith(".npz") and "the first time" in out and "3 s a minute" in out
               and not any(".frame_index" in n or n.startswith("research/") for n in names),
               f"the 1st export reads the studied video once and keeps its index in research/.frame_index - never packed ({first}, {e1})")
            calls.clear()
            p, names, man2, out, z = export(description="x.")
            ok(not calls and entries(CACHE) == e1 and man2.get("preview_check") == man.get("preview_check") and "already read once" in out,
               f"a 2nd export reads no studied video again, same verdict ({calls}; {man2.get('preview_check')[:60]})")
            RF = os.path.join(D, "ref", "ref.mp4")
            t = time.time() + 10
            os.utime(RF, (t, t))
            calls.clear()
            p, names, man3, out, z = export(description="x.")
            e3 = entries(CACHE)
            ok(calls == ["ref.mp4"] and len(e3) == 1 and e3 != e1 and man3.get("preview_check") == man.get("preview_check"),
               f"a touched studied video is read again and its old entry is deleted ({calls}: {e1} -> {e3})")
            ent = os.path.join(CACHE, e3[0])
            open(ent, "wb").write(open(ent, "rb").read()[:5000])                  # an entry cut short
            calls.clear()
            p, names, man4, out, z = export(description="x.")
            ok(calls == ["ref.mp4"] and entries(CACHE) == e3 and loads(ent) and man4.get("preview_check") == man.get("preview_check"),
               f"a damaged entry is ignored and rebuilt ({calls})")
            open(ent, "wb").write(b"not an index at all")
            calls.clear()
            ix = R.cached_index(RF, CACHE, base=D) if "base" in R.cached_index.__code__.co_varnames else R.cached_index(RF, CACHE)
            ok(calls == ["ref.mp4"] and ix is not None and ix["complete"] and loads(ent), "an entry of garbage: the video is read again")
            C2, got = os.path.join(TMP, "cache2"), []
            ths = [threading.Thread(target=lambda: got.append(R.cached_index(RF, C2))) for _ in range(2)]
            for th in ths:
                th.start()
            for th in ths:
                th.join()
            e2 = entries(C2)
            ok(len(got) == 2 and all(g is not None and g["complete"] for g in got) and len(e2) == 1 and e2[0].endswith(".npz")
               and loads(os.path.join(C2, e2[0])), f"two checks at once: both get the index, one good entry, no temp file left ({e2})")
        finally:
            R.index = real_index
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 14 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("15. a package file the frame check cannot read is left out as 'could not be checked'")
    try:
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        head = open(OTHER, "rb").read()[:3000]                 # an .mp4 cut short: its header says mp4 (the scan's check), the rest is gone
        open(os.path.join(D, "assets", "broken.mp4"), "wb").write(head)
        open(os.path.join(D, "CREDITS.md"), "w").write("demo footage: ffmpeg testsrc2 (generated)")
        p, names, man, out, z = export(description="x.")
        rep = A.scan(p)
        ok("assets/broken.mp4" not in names and man.get("left_out_unchecked") == ["assets/broken.mp4"] and not man.get("left_out")
           and "assets/broken.mp4 left out - it could not be checked" in out, f"it is left out, with its own reason ({man.get('left_out_unchecked')})")
        ok({"preview.mp4", "poster.jpg"} <= names and man.get("preview_check") == "kept: neither the preview nor any of its clips comes from the "
           "video you studied", f"a file that cannot be read proves nothing about the preview: it stays ({man.get('preview_check')})")
        ok(rep["ok"] and any(w.startswith("left out (the frame check could not read them") and "assets/broken.mp4" in w for w in rep["warn"])
           and not any(w.startswith("left out (they show the video you studied)") for w in rep["warn"]), "the scan says why, in its own words")
        p, names, man, out, z = export(description="x.", keep="assets/broken.mp4")
        rep = A.scan(p)
        ok("assets/broken.mp4" in names and man.get("member_kept") == ["assets/broken.mp4"]
           and man.get("member_kept_unchecked") == ["assets/broken.mp4"] and rep["ok"]
           and any("could not read them" in w and "Papa Tahibou TALL checks them by hand" in w and "assets/broken.mp4" in w for w in rep["warn"])
           and not any("found them in it" in w for w in rep["warn"]), f"keep= ships it, marked 'not checked' for Papa Tahibou TALL ({man.get('member_kept')})")
        build(demo_from_ref=False, theme=THEME.replace('return [S("a.mp4"), S("b.mp4")]', 'return [os.path.join(HERE, "assets", "broken.mp4")]'))
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        open(os.path.join(D, "assets", "broken.mp4"), "wb").write(head)
        try:
            export(description="x.")
            ok(False, "theme.py using a file the check cannot read stops the export")
        except SystemExit as e:
            ok("theme.py uses assets/broken.mp4" in str(e) and "could not be checked" in str(e) and "keep=assets/broken.mp4" in str(e)
               and "shows the video you studied" not in str(e), f"theme.py needing it stops the export, with the way out: {str(e)[:100]}")
        ff("-ss", "18", "-i", REF, "-frames:v", "1", "-q:v", "3", os.path.join(D, "assets", "z1.jpg"))
        open(os.path.join(D, "theme.py"), "w", encoding="utf-8").write(THEME.replace(
            'return [S("a.mp4"), S("b.mp4")]', 'return [os.path.join(HERE, "assets", "broken.mp4"), os.path.join(HERE, "assets", "z1.jpg")]'))
        try:
            export(description="x.")
            ok(False, "theme.py using a frame of the studied video and a file the check cannot read stops the export")
        except SystemExit as e:
            ok("assets/z1.jpg shows the video you studied" in str(e) and "could not read assets/broken.mp4" in str(e)
               and "keep=" in str(e) and "assets/z1.jpg" in str(e).split("keep=")[1] and "assets/broken.mp4" in str(e).split("keep=")[1],
               f"both at once: each with its own reason, one way out ({str(e)[:90]})")
        build(demo_from_ref=False)
        open(os.path.join(D, "preview.mp4"), "wb").write(head)                  # a preview cut short (a render that stopped)
        p, names, man, out, z = export(description="x.")
        rep = A.scan(p)
        ok(not names & {"preview.mp4", "poster.jpg"} and man.get("preview_check") == f"left out: preview.mp4 {A.UNCHECKED}"
           and any(w.startswith("preview.mp4 / poster.jpg left out: preview.mp4 could not be checked") and "never ships" in w for w in rep["warn"])
           and not any("belongs to its creator" in w for w in rep["warn"]), f"a preview the check cannot read goes, with the poster "
                                                                             f"({man.get('preview_check')})")
        p, names, man, out, z = export(description="x.", keep="preview")
        ok({"preview.mp4", "poster.jpg"} <= names and str(man.get("preview_check")).startswith("kept by the member although preview.mp4 could "
           "not be checked") and "preview.mp4" in (man.get("member_kept_unchecked") or []), f"keep=preview keeps it for Papa Tahibou TALL's hand check "
                                                                                           f"({man.get('member_kept_unchecked')})")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 15 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("16. FAIL CLOSED (2026-11-12 review): a studied video that cannot be read, or only in part, stops the export; a demo clip that "
          "cannot be read takes the preview with it")
    try:
        build(demo_from_ref=False)
        frame(18, os.path.join(D, "z1.jpg"))                       # a frame of the readable one
        R2 = os.path.join(TMP, "ref2_full.mp4")                # a 2nd studied video, cut short on this PC (its index at the front)
        ff("-loop", "1", "-i", tex[1], "-t", "10", "-vf", "scale=2560:-2,crop=1280:720:x='min(t*90\\,1200)':y=40,fps=25", "-an",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", R2)
        open(os.path.join(D, "refs", "v3_w1.mp4"), "wb").write(open(R2, "rb").read()[: os.path.getsize(R2) * 6 // 10])
        msg, none = stops(description="x.")
        ok("refs/v3_w1.mp4 could be read only in part" in msg and "export stops" in msg and none,
           f"a studied video read only in part stops the export, no package ({msg[:150]})")
        open(os.path.join(D, "refs", "v3_w1.mp4"), "wb").write(head)                               # nothing readable
        msg, none = stops(description="x.")
        ok("refs/v3_w1.mp4 could not be read" in msg and "studio.reapchannel fetch" in msg and "studio.preflight" in msg and none,
           f"a studied video that cannot be read stops it, with what to do ({msg[:150]})")
        os.remove(os.path.join(D, "refs", "v3_w1.mp4"))
        open(os.path.join(D, "ref", "Zz Selftest Creator - the case.mp4"), "wb").write(os.urandom(4000))   # an upload's own name
        msg, none = stops(description="x.")
        ok("ref/Zz Selftest Creator - the case.mp4 could not be read" in msg and none,
           f"... an upload too (named only on this PC: nothing ships) ({msg[:120]})")
        os.remove(os.path.join(D, "ref", "Zz Selftest Creator - the case.mp4"))
        p, names, man, out, z = export(description="x.")
        ok("z1.jpg" not in names and man.get("left_out") == ["z1.jpg"] and not man.get("media_check"),
           f"the broken file gone: the export runs again ({man.get('left_out')})")
        build(demo_from_ref=False)
        open(os.path.join(D, "demo_src", "c.mp4"), "wb").write(head)
        rendered()
        p, names, man, out, z = export(description="x.")
        rep = A.scan(p)
        pc = str(man.get("preview_check"))
        ok(not names & {"preview.mp4", "poster.jpg"} and pc == f"left out: the demo clip demo_src/c.mp4 {A.UNCHECKED}"
           and "could not be read by the frame check" in out and rep["ok"]
           and any("Cut that demo clip again" in w for w in rep["warn"]),
           f"a demo clip that cannot be read: the preview cannot be checked against it, so it goes ({pc})")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 16 crashed: {type(e).__name__}: {str(e)[:300]}")


    print("17. ffmpeg / ffprobe are found like everywhere in the studio (studio.enc.ffmpeg_exe: PATH, else the WinGet folder) - a studio "
          "server may not see PATH's ffmpeg (2026-11-12 review: the check was skipped and the creator's frames shipped)")
    try:
        from studio import enc as ENC
        build(demo_from_ref=False)
        frame(18, os.path.join(D, "z1.jpg"))
        OLD_PATH = os.environ.get("PATH", "")
        bins = {os.path.normcase(os.path.dirname(x)) for x in (shutil.which("ffmpeg"), shutil.which("ffprobe")) if x}
        NO_FF = os.pathsep.join(x for x in OLD_PATH.split(os.pathsep) if x and os.path.normcase(x.rstrip("\\/")) not in bins)
        os.environ["PATH"] = NO_FF
        try:
            off = shutil.which("ffprobe") is None
            if os.path.isfile(ENC.ffmpeg_exe("ffprobe")):
                p, names, man, out, z = export(description="x.")
                ok(off and "z1.jpg" not in names and man.get("left_out") == ["z1.jpg"] and not man.get("media_check"),
                   f"ffmpeg off PATH: the check still runs and leaves the frame out ({man.get('left_out')}, {man.get('media_check')})")
                ok(found(os.path.join(D, "z1.jpg"), [R.index(os.path.join(D, "ref", "ref.mp4"))]), "... refmatch itself finds it there too")
            else:                                     # (a PC whose only ffmpeg is on PATH: nothing to find - the export must stop)
                msg, none = stops(description="x.")
                ok("FFmpeg" in msg and none, f"ffmpeg only on PATH, PATH without it: the export stops ({msg[:100]})")
                ok(True, "(no WinGet folder on this PC: the stop above is the right answer)")
        finally:
            os.environ["PATH"] = OLD_PATH
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 17 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("18. FAIL CLOSED: no FFmpeg on this PC at all, or a frame check that cannot run (numpy / OpenCV broken), stops the export with "
          "what to do - files never ship 'not checked' because the check could not run")
    try:
        import studio
        build(demo_from_ref=False)
        frame(18, os.path.join(D, "z1.jpg"))
        OLD_PATH, OLD_LAD = os.environ.get("PATH", ""), os.environ.get("LOCALAPPDATA")
        bins = {os.path.normcase(os.path.dirname(x)) for x in (shutil.which("ffmpeg"), shutil.which("ffprobe")) if x}
        os.environ["PATH"] = os.pathsep.join(x for x in OLD_PATH.split(os.pathsep) if x and os.path.normcase(x.rstrip("\\/")) not in bins)
        os.environ["LOCALAPPDATA"] = os.path.join(TMP, "no_winget")
        try:
            msg, none = stops(description="x.")
        finally:
            os.environ["PATH"] = OLD_PATH
            if OLD_LAD is None:
                os.environ.pop("LOCALAPPDATA", None)
            else:
                os.environ["LOCALAPPDATA"] = OLD_LAD
        ok("FFmpeg" in msg and "studio.preflight" in msg and "export stops" in msg and none,
           f"no FFmpeg anywhere: the export stops and says how to fix it, no package ({msg[:130]})")
        saved = sys.modules.get("studio.refmatch"), getattr(studio, "refmatch", None)
        sys.modules["studio.refmatch"] = None                 # (import studio.refmatch now fails, as with a broken numpy / OpenCV)
        if saved[1] is not None:
            delattr(studio, "refmatch")
        try:
            msg, none = stops(description="x.")
        finally:
            sys.modules["studio.refmatch"] = saved[0]
            if saved[1] is not None:
                studio.refmatch = saved[1]
        ok("the frame check cannot run on this PC" in msg and "studio.preflight" in msg and none,
           f"a frame check that cannot run stops it too ({msg[:110]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 18 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("19. a clip with 2 video tracks, or with a cover picture, is left out as 'could not be checked' (a player may show the track the "
          "check did not read: the creator's track flagged default behind the member's own one)")
    try:
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        CR, OWN = os.path.join(TMP, "cr_cut.mp4"), os.path.join(TMP, "own_cut.mp4")
        cut(REF, CR, 4, 3)
        cut(OTHER, OWN, 1, 3)
        ff("-i", OWN, "-i", CR, "-map", "0:v", "-map", "1:v", "-c", "copy", "-disposition:v:0", "0", "-disposition:v:1", "default",
           os.path.join(D, "assets", "two.mp4"))
        ff("-i", OWN, "-i", CR[:-4] + ".jpg", "-map", "0", "-map", "1", "-c", "copy", "-disposition:v:1", "attached_pic",
           os.path.join(D, "assets", "cover.mp4"))
        open(os.path.join(D, "CREDITS.md"), "w").write("demo footage: ffmpeg testsrc2 (generated)")
        p, names, man, out, z = export(description="x.")
        luc = sorted(man.get("left_out_unchecked") or [])
        ok(luc == ["assets/cover.mp4", "assets/two.mp4"] and not names & {"assets/two.mp4", "assets/cover.mp4"}
           and "2 video tracks" in out and "cover picture" in out, f"both left out as 'could not be checked', with why ({luc})")
        ff("-i", OWN, "-i", CR, "-map", "0:v", "-map", "1:v", "-c", "copy", "-disposition:v:0", "0", "-disposition:v:1", "default",
           os.path.join(D, "prev2.mp4"))
        shutil.move(os.path.join(D, "prev2.mp4"), os.path.join(D, "preview.mp4"))
        p, names, man, out, z = export(description="x.")
        ok(not names & {"preview.mp4", "poster.jpg"} and f"preview.mp4 {A.UNCHECKED}" in str(man.get("preview_check")),
           f"a 2-track preview goes, with its poster ({man.get('preview_check')})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 19 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("20. pictures inside text files are checked: data: URIs (base64 or %-encoded, nested in an SVG) in theme.py's CSS, an SVG, a "
          ".css, a .md, and base64 with no label in a JSON value; one that shows the studied video, or cannot be read, stops the export "
          "naming the file (keep=<file> for Papa Tahibou TALL); icons < 2 KB and SVG vectors are fine; the scan warns")
    try:
        import base64 as B64
        import urllib.parse as UP
        from PIL import Image
        FJ, FP = frame(15, os.path.join(TMP, "fr15.jpg")), os.path.join(TMP, "fr15.png")
        ff("-ss", "15", "-i", REF, "-frames:v", "1", FP)
        U_J = "data:image/jpeg;base64," + B64.b64encode(open(FJ, "rb").read()).decode()
        TINY = os.path.join(TMP, "tiny.png")
        Image.new("RGB", (16, 16), (200, 30, 30)).save(TINY)
        u_tiny = "data:image/png;base64," + B64.b64encode(open(TINY, "rb").read()).decode()
        u_vec = "data:image/svg+xml," + UP.quote("<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10'><rect width='10' "
                                                 "height='10' fill='red'/></svg>")
        build(demo_from_ref=False, theme=THEME.replace(".t{color:#fff}", f".t{{color:#fff}} .i{{background:url({u_tiny})}} "
                                                                         f".v{{background:url({u_vec})}}"))
        p, names, man, out, z = export(description="x.")
        ok("theme.py" in names, "a tiny icon and an SVG vector inside theme.py's CSS ship")
        TH_BAD = THEME.replace(".t{color:#fff}", f".t{{color:#fff}} .card{{background:url({U_J})}}")
        build(demo_from_ref=False, theme=TH_BAD)
        msg, none = stops(description="x.")
        ok("theme.py holds a picture that shows the video you studied" in msg and "data: URI" in msg and "keep=theme.py" in msg and none,
           f"a frame of the studied video as a data: URI in theme.py stops the export ({msg[:120]})")
        p, names, man, out, z = export(description="x.", keep="theme.py")
        ok("theme.py" in names and "theme.py" in (man.get("member_kept") or []), "keep=theme.py ships it for Papa Tahibou TALL's hand check")
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        open(os.path.join(D, "assets", "card.svg"), "w").write(
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="640" height="360"><image '
            'width="640" height="360" xlink:href="data:image/png;base64,' + B64.b64encode(open(FP, "rb").read()).decode() + '"/></svg>')
        msg, none = stops(description="x.")
        ok("assets/card.svg holds a picture that shows the video you studied" in msg and none, f"... in an SVG asset ({msg[:90]})")
        os.remove(os.path.join(D, "assets", "card.svg"))
        inner = f"<svg xmlns='http://www.w3.org/2000/svg'><image href='{U_J}'/></svg>"
        open(os.path.join(D, "assets", "look.css"), "w").write('.bg{background:url("data:image/svg+xml,' + UP.quote(inner) + '")}')
        msg, none = stops(description="x.")
        ok("assets/look.css holds a picture that shows the video you studied" in msg and none,
           f"... %-encoded inside an SVG inside a .css ({msg[:90]})")
        os.remove(os.path.join(D, "assets", "look.css"))
        json.dump({"bg": B64.b64encode(open(FJ, "rb").read()).decode()}, open(os.path.join(D, "assets", "look.json"), "w"))
        msg, none = stops(description="x.")
        ok("assets/look.json holds a picture that shows the video you studied" in msg and "base64" in msg and none,
           f"... as plain base64 in a JSON value ({msg[:90]})")
        os.remove(os.path.join(D, "assets", "look.json"))
        open(os.path.join(D, "GUIDE.md"), "w").write("![x](data:image/jpeg;base64," + B64.b64encode(b"\xff\xd8\xff\xe0" + bytes(6000))
                                                     .decode() + ")\n")              # (a JPEG header, then nothing a decoder can read)
        msg, none = stops(description="x.")
        ok("GUIDE.md holds a picture the frame check could not read" in msg and none, f"one that cannot be read stops it too ({msg[:90]})")
        r = pk(13, {"theme.py": TH_BAD.encode()})
        ok(any("holds an encoded picture" in w and "theme.py" in w for w in r["warn"])
           and any("long encoded-looking string (a data: URI)" in w for w in r["warn"]),
           f"the scan warns about it (data: URIs count as encoded strings now) ({[w[:60] for w in r['warn']]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 20 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("21. a picture is checked upright as a browser shows it: EXIF orientation 5-8 (ffmpeg turned it when decoding, not in its "
          "probe: it was squeezed) and a JPEG density that made ffmpeg's pixels 2:1 (browsers ignore it)")
    try:
        from PIL import Image
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        up = Image.open(frame(12, os.path.join(TMP, "fr12.jpg"))).convert("RGB")
        for o, how in ((6, Image.Transpose.ROTATE_90), (8, Image.Transpose.ROTATE_270), (5, Image.Transpose.TRANSPOSE),
                       (7, Image.Transpose.TRANSVERSE)):
            ex = Image.Exif()
            ex[0x0112] = o
            up.transpose(how).save(os.path.join(D, "assets", f"rot{o}.jpg"), exif=ex.tobytes(), quality=92)
        up.save(os.path.join(D, "assets", "dens.jpg"), dpi=(144, 72), quality=92)
        p, names, man, out, z = export(description="x.")
        lo = sorted(man.get("left_out") or [])
        ok(lo == ["assets/dens.jpg", "assets/rot5.jpg", "assets/rot6.jpg", "assets/rot7.jpg", "assets/rot8.jpg"],
           f"all five are found and left out ({lo}; {man.get('left_out_unchecked')})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 21 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("22. animated WebP / APNG with a clean first frame, an AVI under a .webp name, a multi-page TIFF: every frame / page is "
          "checked; the scan wants 'WEBP' at byte 8 of a .webp")
    try:
        from PIL import Image
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        first = Image.open(OTHER_JPG).convert("RGB").resize((640, 360))
        seq = [Image.open(frame(10 + k * 0.5, os.path.join(TMP, f"an{k}.jpg"))).convert("RGB") for k in range(8)]
        first.save(os.path.join(D, "assets", "anim.webp"), save_all=True, append_images=seq, duration=[2000] + [200] * 8, loop=0,
                   quality=90)
        first.save(os.path.join(D, "assets", "anim.png"), save_all=True, append_images=seq, duration=[2000] + [200] * 8, loop=0)
        AVI = os.path.join(TMP, "clip.avi")                # the member's card for 1 s, then 3 s of the studied video
        ff("-i", OTHER, "-i", REF, "-filter_complex", "[0:v]trim=0:1,setpts=PTS-STARTPTS,scale=640:360,fps=25[a];"
           "[1:v]trim=10:13,setpts=PTS-STARTPTS,scale=640:360,fps=25[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", "-c:v", "mjpeg",
           "-q:v", "3", AVI)
        shutil.copy(AVI, os.path.join(D, "assets", "avi.webp"))
        p, names, man, out, z = export(description="x.")
        lo = sorted(man.get("left_out") or [])
        ok(lo == ["assets/anim.png", "assets/anim.webp", "assets/avi.webp"], f"all three are found ({lo}; {man.get('left_out_unchecked')})")
        r = pk(14, {"assets/avi.webp": open(AVI, "rb").read()})
        ok(not r["ok"] and any(b.startswith("assets/avi.webp is not really a .webp file") for b in r["block"]),
           f"the scan blocks an AVI named .webp ({r['block'][:2]})")
        TIF = os.path.join(TMP, "pages.tif")
        first.save(TIF, save_all=True, append_images=[seq[3]])
        ok(found(TIF, [R.index(REF)]), "every page of a multi-page TIFF is checked (its 2nd page shows the studied video)")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 22 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("23. a (nearly) see-through picture is checked on its colours too (a creator frame behind alpha 0 ships invisible but whole)")
    try:
        from PIL import Image
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        for nm, a in (("hidden", 0), ("faint", 6)):
            im = Image.open(frame(16, os.path.join(TMP, "fr16.jpg"))).convert("RGBA")
            im.putalpha(a)
            im.save(os.path.join(D, "assets", f"{nm}.png"))
        p, names, man, out, z = export(description="x.")
        lo = sorted(man.get("left_out") or [])
        ok(lo == ["assets/faint.png", "assets/hidden.png"], f"both are found ({lo}; {man.get('left_out_unchecked')})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 23 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("24. never packed: the style's cache/ (theme.py rebuilds it - teal_dossier's held cut-outs of the studied video's frames), "
          "__pycache__/, demo_pack/ (and its check frames), hidden files / folders (a render's transaction copies), a private folder in "
          "another case (Research/); the scan blocks them; demo_pack/CREDITS.md ships as CREDITS.md")
    try:
        build(demo_from_ref=False)
        for sub, f, src in (("cache", "cut_1.png", OTHER_JPG), ("__pycache__", "theme.cpython-312.pyc", OTHER_JPG),
                            ("demo_pack/_look", "old_a.jpg", OTHER_JPG), ("demo_pack", "clip.mp4", OTHER),
                            (".reel.hf-transaction-x/media", "mm0_a.mp4", OTHER), ("assets", ".hidden.jpg", OTHER_JPG)):
            os.makedirs(os.path.join(D, sub), exist_ok=True)
            shutil.copy(src, os.path.join(D, sub, f))
        open(os.path.join(D, "demo_pack", "CREDITS.md"), "w").write("clip.mp4 - ffmpeg testsrc2 (generated), CC0")
        os.rename(os.path.join(D, "research"), os.path.join(D, "Research"))
        rendered()
        p, names, man, out, z = export(description="x.")
        bad = sorted(n for n in names if n.split("/")[0].lower() in ("cache", "__pycache__", "demo_pack", "research")
                     or "/." in "/" + n)
        ok(not bad, f"none of them is packed ({bad})")
        with zipfile.ZipFile(p) as zz:
            cr = zz.read("CREDITS.md").decode() if "CREDITS.md" in zz.namelist() else ""
        ok("testsrc2" in cr, "demo_pack/CREDITS.md (the preview's sources) ships as CREDITS.md")
        jpg = open(OTHER_JPG, "rb").read()
        r = pk(15, {"cache/a.jpg": jpg, "demo_pack/a.mp4": open(OTHER, "rb").read(),
                    ".reel.hf-transaction-1/media/a.mp4": open(OTHER, "rb").read(), "Research/x.md": b"x", "assets/.h.jpg": jpg})
        blocked = sorted(b.split(":")[0] for b in r["block"])
        ok(not r["ok"] and all(any(b.startswith(n + ":") for b in r["block"]) for n in
                               ("cache/a.jpg", "demo_pack/a.mp4", ".reel.hf-transaction-1/media/a.mp4", "Research/x.md", "assets/.h.jpg")),
           f"the scan blocks each of them ({blocked})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 24 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("25. preview / poster names in any case: Preview.mp4 IS the preview (the demo cross-check; it ships as preview.mp4); two names "
          "that differ only in case stop the export and block the scan")
    try:
        build()                                       # demo clips cut from the studied video
        os.rename(os.path.join(D, "preview.mp4"), os.path.join(D, "Preview.mp4"))
        os.rename(os.path.join(D, "poster.jpg"), os.path.join(D, "Poster.jpg"))
        p, names, man, out, z = export(description="x.")
        ok(not {n.lower() for n in names} & {"preview.mp4", "poster.jpg"}
           and str(man.get("preview_check")).startswith("left out: it shows clips of the video you studied"),
           f"Preview.mp4 made from the studied video's clips is left out ({man.get('preview_check')})")
        build(demo_from_ref=False)
        os.rename(os.path.join(D, "preview.mp4"), os.path.join(D, "Preview.mp4"))
        os.rename(os.path.join(D, "poster.jpg"), os.path.join(D, "Poster.jpg"))
        p, names, man, out, z = export(description="x.")
        ok({"preview.mp4", "poster.jpg"} <= names and not names & {"Preview.mp4", "Poster.jpg"},
           f"a clean one ships under the market's name preview.mp4 ({sorted(n for n in names if n.lower().startswith(('pre', 'pos')))})")
        tinyb = open(OTHER_JPG, "rb").read()
        r = pk(16, {"assets/a.jpg": tinyb, "assets/A.jpg": tinyb})
        ok(not r["ok"] and any("differ only in upper / lower case" in b for b in r["block"]), "the scan blocks two names differing in case")
        try:
            A._canonical(SID, {"assets/a.jpg": b"", "assets/A.jpg": b""})
            ok(False, "two package files differing only in case stop the export")
        except SystemExit as e:
            ok("differ only in upper / lower case" in str(e), f"two package files differing only in case stop the export ({str(e)[:80]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 25 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("26. a preview older than its demo clips (the member swapped them and skipped the render) stops the export: render it again - "
          "by the render's own note of what it read (a copy over a clip keeps its old times), else by the file times")
    try:
        build(demo_from_ref=False)
        p, names, man, out, z = export(description="x.")
        ok({"preview.mp4", "poster.jpg"} <= names, "a preview rendered after its demo clips ships")
        cut(OTHER, os.path.join(D, "demo_src", "b.mp4"), 3, 2)         # a demo clip added after the render
        t = time.time() + 10
        os.utime(os.path.join(D, "demo_src", "b.mp4"), (t, t))
        msg, none = stops(description="x.")
        ok("older than the demo clips" in msg and f"python -m app.reaper preview {SID}" in msg and "demo_src/b.mp4" in msg and none,
           f"a demo clip newer than the preview stops it ({msg[:120]})")
        for f in ("b.mp4", "b.jpg"):
            os.remove(os.path.join(D, "demo_src", f))
        A.note_preview_sources(D, A.demo_fingerprint(D))                # (what app.reaper preview writes after a render)
        p, names, man, out, z = export(description="x.")
        ok({"preview.mp4", "poster.jpg"} <= names, "with the render's own note: an unchanged demo folder ships")
        a_mp4 = os.path.join(D, "demo_src", "a.mp4")
        st = os.stat(a_mp4)
        cut(OTHER, os.path.join(TMP, "a2.mp4"), 4, 3)
        open(a_mp4, "wb").write(open(os.path.join(TMP, "a2.mp4"), "rb").read())
        os.utime(a_mp4, ns=(st.st_atime_ns, st.st_mtime_ns))            # its old modification time, as a copy over it keeps
        msg, none = stops(description="x.")
        ok("since it was rendered demo_src/a.mp4 changed" in msg and none, f"... a clip replaced in place under its old times too ({msg[:110]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 26 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("27. what Papa Tahibou TALL reads + the housekeeping: one 'not checked' line names the pictures and clips too; keep=preview never claims "
          "the poster was found; the indexes are keyed inside the style (a moved style reads nothing again) and pruned; free_space "
          "knows research/.frame_index; a package is written through a temp file; SKILL.md says what the export prints")
    try:
        import importlib.util
        import threading
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        shutil.copy(OTHER_JPG, os.path.join(D, "assets", "badge.jpg"))
        shutil.rmtree(os.path.join(D, "ref"))
        p, names, man, out, z = export(description="x.")
        rep = A.scan(p)
        ok(any(w.startswith("the preview, pictures and clips were not checked") and "assets/badge.jpg" in w for w in rep["warn"]),
           f"one line, the pictures and clips named ({[w[:70] for w in rep['warn']]})")
        build(demo_from_ref=False)
        cut(REF, os.path.join(D, "prev_src.mp4"), 3, 6)
        shutil.move(os.path.join(D, "prev_src.mp4"), os.path.join(D, "preview.mp4"))
        os.remove(os.path.join(D, "prev_src.jpg"))
        p, names, man, out, z = export(description="x.", keep="preview")
        rep = A.scan(p)
        ok(man.get("member_kept") == ["preview.mp4"] and not any("found them in it" in w and "poster.jpg" in w for w in rep["warn"]),
           f"keep=preview: only the flagged preview is 'found in it', not the poster ({man.get('member_kept')})")
        build()
        CACHE = os.path.join(D, "research", ".frame_index")
        calls, real_index = [], R.index

        def counting(path):
            calls.append(os.path.basename(path))
            return real_index(path)
        R.index = counting
        try:
            export(description="x.")
            D3 = os.path.join(U.DIR, SID + "_moved")
            shutil.rmtree(D3, ignore_errors=True)
            os.rename(D, D3)
            calls.clear()
            try:
                export(SID + "_moved", description="x.")
            finally:
                os.rename(D3, D)
            ok(not calls, f"a moved / renamed style reads no studied video again ({calls})")
            cut(OTHER, os.path.join(D, "refs", "v1_w1.mp4"), 0, 4)        # a 2nd studied video ...
            export(description="x.")
            e2 = sorted(os.listdir(CACHE))
            os.remove(os.path.join(D, "refs", "v1_w1.mp4"))                 # ... deleted again
            export(description="x.")
            e1 = sorted(os.listdir(CACHE))
            ok(len(e2) == 2 and len(e1) == 1 and e1[0] in e2, f"the entry of a studied video that is gone is pruned ({len(e2)} -> {len(e1)})")
        finally:
            R.index = real_index
        try:
            spec = importlib.util.spec_from_file_location("free_space_selftest", os.path.join(ROOT, "tools", "free_space.py"))
            FS = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(FS)
            mine = lambda now: [x for x in FS.frame_indexes(now) if os.path.normcase(D) in os.path.normcase(x)]   # noqa: E731
            ok(mine(time.time() + 40 * 3600) and all(x.endswith(".npz") for x in mine(time.time() + 40 * 3600))
               and not mine(time.time()), "free_space lists research/.frame_index entries older than 36 h (rebuilt on the next share)")
        except Exception as e:  # noqa: BLE001 - (the checks below still run)
            ok(False, f"free_space lists research/.frame_index entries older than 36 h ({type(e).__name__}: {e})")
        seen, real_replace = [], os.replace

        def rec(a, b):
            seen.append((a, b))
            return real_replace(a, b)
        hm = {"id": "zz_hand_17", "name": "Hand Made", "kind": "style", "version": "1.0", "author": "member", "description": "A look.",
              "preview_check": "no preview"}
        os.replace = rec
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                q = A._pack(dict(hm), {"theme.py": b"THEME = {}\nSTYLE = {}\n"})
        finally:
            os.replace = real_replace
        ok(any(b == q and a != q and os.path.dirname(a) == os.path.dirname(q) for a, b in seen),
           "the package is written to a temp file next to it, then moved into place")
        errs = []

        def many():
            for k in range(3):
                try:
                    out_p = A._pack(dict(hm), {"theme.py": b"THEME = {}\nSTYLE = {}\n", "notes.md": (b"x" * 50000) + bytes([k])})
                    for i in range(40):            # (Windows: opening the package while the other export's os.replace swaps it
                        try:                       #  in is a sharing violation for a moment - a reader waits; what must never
                            with zipfile.ZipFile(out_p) as zz:         # happen is a half-written package, 2026-11-13 builder PC)
                                if zz.testzip() is not None:
                                    errs.append("bad member")
                            break
                        except PermissionError:
                            if i == 39:
                                raise
                            time.sleep(0.05)
                except Exception as e:  # noqa: BLE001
                    errs.append(f"{type(e).__name__}: {e}")
        A.print = lambda *a, **k: None                       # (threads: no stdout redirect)
        try:
            workers = [threading.Thread(target=many) for _ in range(2)]
            for w_ in workers:
                w_.start()
            for w_ in workers:
                w_.join()
        finally:
            del A.print
        left = [n for n in os.listdir(A.OUT) if n.endswith(".tmp")]
        ok(not errs and not left and zipfile.is_zipfile(q), f"two exports at once: every read-back is a whole package, no temp left ({errs[:2]}, {left})")
        sk = open(os.path.join(ROOT, ".claude", "skills", "addons", "SKILL.md"), encoding="utf-8").read()
        ok("take seconds" not in sk and "stops the export" in sk, "SKILL.md: no 'the next ones take seconds'; it says what stops the export")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 27 crashed: {type(e).__name__}: {str(e)[:300]}")

    # ------------------------------------------------------------------ round 2 of the frame check (m_ship-2.0, 2026-11-13)
    # Fixtures: the repo's OWN library media only (library/stock clips as the "studied video", a synthetic creator template drawn
    # here) - never a member's style or a creator's video. Each check below failed on the round-1 matcher (m_ship-1.0, branch
    # 887b818) and on main (no frame check at all).
    from PIL import Image, ImageDraw, ImageFont
    F2 = os.path.join(TMP, "r2")
    os.makedirs(F2, exist_ok=True)
    STOCK = lambda n: os.path.join(ROOT, "library", "stock", n)
    FONT = os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf")
    ENC = ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30"]
    COVER = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1"

    def grid_card(path, title, labels):                # the creator's template card: a 2x2 grid, a title, a word in each box
        im = Image.new("RGB", (1920, 1080), (14, 22, 44))
        dr = ImageDraw.Draw(im)
        dr.text((120, 70), title, font=ImageFont.truetype(FONT, 96), fill=(255, 255, 255))
        for i, lab in enumerate(labels):
            x, y = 120 + (i % 2) * 860, 260 + (i // 2) * 390
            dr.rectangle([x, y, x + 800, y + 340], outline=(200, 24, 40), width=8)
            dr.text((x + 40, y + 120), lab, font=ImageFont.truetype(FONT, 80), fill=(235, 235, 235))
        im.save(path)
        return path

    def lower_third(path, text):                     # the creator's lower third (a transparent overlay)
        im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rectangle([90, 820, 1100, 930], fill=(200, 24, 40, 235))
        dr.text((120, 830), text, font=ImageFont.truetype(FONT, 64), fill=(255, 255, 255, 255))
        im.save(path)
        return path

    def att(src, out, vf, t, still=False, d=3):      # one attacked copy: a clip (d s) or a still, from t s of src
        ff("-ss", str(t), "-i", src, "-vf", vf, *(["-frames:v", "1", "-q:v", "3"] if still else ["-t", str(d), *ENC]), out)
        return out

    def paper(dr):                                   # the creator's textured template: graph paper (drawn here - no creator pixels)
        for x in range(0, 1920, 48):
            dr.line([x, 0, x, 1080], fill=(70, 90, 120), width=2)
        for y in range(0, 1080, 48):
            dr.line([0, y, 1920, y], fill=(70, 90, 120), width=2)
        for i in range(0, 1920, 192):
            for j in range(0, 1080, 192):
                dr.ellipse([i - 6, j - 6, i + 6, j + 6], outline=(150, 170, 200), width=2)

    def title_card(path, words, sub):                # a ONE-box card on it: a title / chapter card
        im = Image.new("RGB", (1920, 1080), (18, 26, 40))
        dr = ImageDraw.Draw(im)
        paper(dr)
        dr.rectangle([460, 330, 1460, 750], fill=(10, 12, 18), outline=(220, 40, 50), width=10)
        dr.text((520, 380), words, font=ImageFont.truetype(FONT, 120), fill=(255, 255, 255))
        dr.text((520, 600), sub, font=ImageFont.truetype(FONT, 60), fill=(220, 40, 50))
        im.save(path)
        return path

    def photo_card(path, photo_src, t):              # a ONE-box card: a polaroid frame on the graph paper, a still photo inside
        fr = path[:-4] + "_src.png"
        ff("-ss", str(t), "-i", photo_src, "-frames:v", "1", "-vf", "scale=760:520:force_original_aspect_ratio=increase,crop=760:520", fr)
        im = Image.new("RGB", (1920, 1080), (18, 26, 40))
        dr = ImageDraw.Draw(im)
        paper(dr)
        dr.rectangle([560, 200, 1360, 880], fill=(240, 236, 226))
        im.paste(Image.open(fr).convert("RGB"), (580, 220))
        dr.text((600, 770), "EXHIBIT A", font=ImageFont.truetype(FONT, 70), fill=(30, 30, 30))
        im.save(path)
        return path

    def built_r2():
        """SV = the studied video: 3 stock shots (5 s each, the 2nd under the creator's lower third) + the creator's grid card (3 s)
        + the creator's one-box title card on its graph-paper template (3 s) + its polaroid photo card (3 s, a stock photo in it);
        LB = a 2.39:1 band of another stock shot inside a 16:9 frame (a cinematic channel's letterbox)"""
        parts = []
        lt = lower_third(os.path.join(F2, "lt.png"), "THE HARBOUR FILE")
        for i, (n, a) in enumerate((("land-broll-business-real.mp4", 1.0), ("reading-books-business-real.mp4", 2.0),
                                    ("group-cheering-each-other.mp4", 0.5))):
            p = os.path.join(F2, f"sv{i}.mp4")
            if i == 1:
                ff("-ss", str(a), "-t", "5", "-i", STOCK(n), "-i", lt, "-filter_complex", f"[0:v]{COVER}[b];[b][1:v]overlay=0:0", *ENC, p)
            else:
                ff("-ss", str(a), "-t", "5", "-i", STOCK(n), "-vf", COVER, *ENC, p)
            parts.append(p)
        card = grid_card(os.path.join(F2, "card.png"), "FOUR SUSPECTS", ["THE PILOT", "THE BROKER", "THE CLERK", "THE COUSIN"])
        p = os.path.join(F2, "sv_card.mp4")
        ff("-loop", "1", "-t", "3", "-i", card, "-vf", "scale=1920:1080,setsar=1", *ENC, p)
        parts.append(p)
        for nm, png in (("title", title_card(os.path.join(F2, "c_title.png"), "THE HARBOUR FILE", "PART TWO: THE NIGHT CROSSING")),
                        ("photo", photo_card(os.path.join(F2, "c_photo.png"), STOCK("hiring-business-real-estate.mp4"), 2.0))):
            p = os.path.join(F2, f"sv_{nm}.mp4")
            ff("-loop", "1", "-t", "3", "-i", png, "-vf", "scale=1920:1080,setsar=1", *ENC, p)
            parts.append(p)
        lst = os.path.join(F2, "sv.txt")
        open(lst, "w").write("".join(f"file '{q}'\n" for q in parts))
        sv = os.path.join(F2, "studied.mp4")
        ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", sv)
        lb = os.path.join(F2, "letterbox.mp4")
        ff("-ss", "1", "-t", "6", "-i", STOCK("time-landscape-social-media.mp4"), "-vf",
           "scale=1920:804:force_original_aspect_ratio=increase,crop=1920:804,pad=1920:1080:0:138:black,setsar=1", *ENC, lb)
        return sv, lb

    SV, LB = built_r2()
    I2 = [R.index(SV), R.index(LB)]
    BG = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3,eq=brightness=-0.13:saturation=0.9")

    print("28. crops and zooms of the studied video (round 1 found 0 of 39 demo clips cropped / zoomed on two real styles)")
    try:
        z = lambda zz, ax, ay: f"crop=iw/{zz}:ih/{zz}:(iw-iw/{zz})*{ax}:(ih-ih/{zz})*{ay},scale=1920:1080,setsar=1"
        got = {
            "a 1.2x centred zoom (clip)": found(att(SV, os.path.join(F2, "z12.mp4"), z(1.2, 0.5, 0.5), 1.3), I2),
            "a 7 % punch-in (clip)": found(att(SV, os.path.join(F2, "z107.mp4"), z(1.07, 0.5, 0.5), 11.2), I2),
            "a 1.45x zoom into the top left (still)": found(att(SV, os.path.join(F2, "z145.jpg"), z(1.45, 0, 0), 11.6, True), I2),
            "the left 25 % cut off, scaled up (clip)": found(att(SV, os.path.join(F2, "left.mp4"), z(1.33, 1, 0.5), 6.4), I2),
            "the 2.39:1 band of the letterboxed video, scaled to 16:9 (clip)":
                found(att(LB, os.path.join(F2, "band.mp4"), "crop=iw:iw/2.39:0:(ih-iw/2.39)/2,scale=-2:1080,crop=1920:1080,setsar=1", 1.5), I2),
            "a 1:1 square cut off-centre (still - round 1: 'no reference view with its aspect', never decoded)":
                found(att(SV, os.path.join(F2, "square.jpg"), "crop=ih:ih:(iw-ih)*0.6:0,scale=1080:1080,setsar=1", 2.2, True), I2),
            # (these two need the block grid aligned to the region (_align): on the view's fixed 8 x 6 px grid a centred 1.6x zoom kept
            #  8 whole blocks - never compared -, a 9:16 cut 2-3 blocks wide. The scale climb (Z_CLIMB rounds) is measured on the
            #  benchmark only (+3 dev files): one round already finds both here, at 1.58x - this check does not hold the climb)
            "a 1.6x centred zoom (still)": found(att(SV, os.path.join(F2, "z16c.jpg"), z(1.6, 0.5, 0.5), 6.7, True), I2),
            "a 9:16 cut off-centre that follows the subject (clip)":
                found(att(SV, os.path.join(F2, "track.mp4"), "crop=ih*9/16:ih:(iw-ih*9/16)*0.22:0,scale=1080:1920,setsar=1", 6.4), I2),
        }
        for what, hit in got.items():
            ok(hit, f"found: {what}")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a case that crashes is a FAIL; the next one still runs
        ok(False, f"case 28 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("29. the studied video inside a border: bars, a white frame, a meme caption, its own blurred copy")
    try:
        meme = (f"scale=1498:842,pad=1920:1080:(ow-iw)/2:216:white,drawtext=fontfile='{FONT.replace(chr(92), '/').replace(':', chr(92) + ':')}'"
                f":text='WHEN THE PLAN WORKS':fontsize=110:x=(w-tw)/2:y=50:fontcolor=black,setsar=1")
        got = {
            "a 16:9 clip letterboxed in 9:16 (black bars)":
                found(att(SV, os.path.join(F2, "lb916.mp4"), "scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1", 6.0), I2),
            "the clip over its own blurred copy in 9:16 (studio/shorts.py fit_vf 'blur')":
                found(att(SV, os.path.join(F2, "blur916.mp4"), f"split[a][b];[a]{BG}[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1",
                          10.6), I2),
            # (the 'blur' layout above is also found by round 1 through its 9:16 centre view; 'box' - a ~1:1 cut of the frame in a
            #  box on its blurred copy - needs the border AND the crop pass: round 1 missed it, 2026-11-13 builder PC)
            "a ~1:1 cut of it in a box on its own blurred copy, 9:16 (fit_vf 'box')":
                found(att(SV, os.path.join(F2, "box916.mp4"), f"split[a][b];[a]{BG}[bg];[b]scale=1080:1080:force_original_aspect_ratio="
                                                              f"increase,crop=1080:1080[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1", 11.0), I2),
            "a white frame around it (still)":
                found(att(SV, os.path.join(F2, "white.jpg"), "scale=iw*0.88:ih*0.88,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:white,setsar=1", 1.8, True), I2),
            "a meme caption strip over it (still)": found(att(SV, os.path.join(F2, "meme.jpg"), meme, 12.1, True), I2),
        }
        for what, hit in got.items():
            ok(hit, f"found: {what}")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 29 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("30. mirrored (the classic Content ID dodge)")
    try:
        got = {"a mirrored clip": found(att(SV, os.path.join(F2, "flip.mp4"), "hflip,setsar=1", 1.6), I2),
               "a mirrored still": found(att(SV, os.path.join(F2, "flip.jpg"), "hflip,setsar=1", 12.4, True), I2),
               "mirrored and zoomed 1.1x (clip)": found(att(SV, os.path.join(F2, "flipz.mp4"),
                                                           "hflip,crop=iw/1.1:ih/1.1,scale=1920:1080,setsar=1", 11.0), I2)}
        for what, hit in got.items():
            ok(hit, f"found: {what}")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 30 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("31. the member's OWN render in the creator's layout comes back clean (round 1 flagged a member's card in the creator's "
          "grid with its own words: 40 of 44 blocks)")
    try:
        mine = grid_card(os.path.join(F2, "mine.png"), "THREE WITNESSES", ["THE DRIVER", "THE NURSE", "THE GUARD", "THE PRIEST"])
        mine2 = grid_card(os.path.join(F2, "mine2.png"), "FOUR SUSPECTS", ["THE BAKER", "THE MAYOR", "THE SINGER", "THE TWIN"])
        mine_clip = os.path.join(F2, "mine.mp4")
        ff("-loop", "1", "-t", "3", "-i", mine2, "-vf", "scale=1920:1080,setsar=1", *ENC, mine_clip)
        own_lt = os.path.join(F2, "own_lt.mp4")                  # the creator's lower third over the member's OWN footage
        ff("-ss", "1", "-t", "3", "-i", STOCK("car-gold-business-real.mp4"), "-i", os.path.join(F2, "lt.png"), "-filter_complex",
           f"[0:v]{COVER}[b];[b][1:v]overlay=0:0", *ENC, own_lt)
        own = STOCK("technology-broll-social-media.mp4")
        # the member's ONE-box cards on the creator's template (2026-11-13 review: round 2's "copy under one box" exception flagged
        # them 1.40-1.70 - the member's own words in the creator's one box disagree in ONE rectangle too - and with them a member's
        # whole preview that showed one for 2.5 s; in SV the title card follows the grid card, and that card-to-card switch read as
        # footage moving flagged it too - now a picture held still for STILL_RUN passes the moving rule only with no block that
        # disagrees outright, and the member's own words / photo do). The creator's own cards in SV are found (the same drawing)
        m_title = title_card(os.path.join(F2, "m_title.png"), "MY OWN CASE", "PART ONE: A QUIET MORNING")
        m_title_clip = os.path.join(F2, "m_title.mp4")
        ff("-loop", "1", "-t", "3", "-i", m_title, "-vf", "scale=1920:1080,setsar=1", *ENC, m_title_clip)
        m_photo = photo_card(os.path.join(F2, "m_photo.png"), STOCK("planning-business-real-estate.mp4"), 2.0)
        # round 1's CRT-TV false flag: the creator's TV set (drawn: wall, set, see-through screen) with OTHER footage on its screen.
        # Only the moving-block gate (DYN_BF of the moving blocks must match) keeps it clean: with DYN_BF ~0 it is a hit (74-77 %)
        tvp = os.path.join(F2, "tv.png")
        im = Image.new("RGBA", (1920, 1080), (30, 24, 20, 255))
        dr = ImageDraw.Draw(im)
        for x in range(0, 1920, 40):
            dr.line([x, 0, x, 1080], fill=(60, 44, 30, 255), width=3)
        for y in range(0, 1080, 120):
            dr.line([0, y, 1920, y], fill=(80, 60, 40, 255), width=2)
        dr.rounded_rectangle([420, 170, 1500, 900], radius=60, fill=(50, 50, 55, 255), outline=(150, 150, 160, 255), width=12)
        for i in range(8):
            dr.ellipse([1540, 260 + i * 70, 1590, 310 + i * 70], outline=(200, 200, 200, 255), width=4)
        dr.text((560, 920), "CHANNEL 7  -  ARCHIVE", font=ImageFont.truetype(FONT, 60), fill=(230, 200, 120, 255))
        dr.rectangle([520, 240, 1400, 830], fill=(0, 0, 0, 0))
        im.save(tvp)

        def on_tv(n, t, out, d=4):
            ff("-ss", str(t), "-t", str(d), "-i", STOCK(n), "-i", tvp, "-filter_complex",
               f"[0:v]scale=880:590:force_original_aspect_ratio=increase,crop=880:590[s];color=black:s=1920x1080:d={d}[bg];"
               "[bg][s]overlay=520:240[b];[b][1:v]overlay=0:0,setsar=1", *ENC, "-t", str(d), out)
            return out
        tvs = [on_tv(n, t, os.path.join(F2, f"tv{i}.mp4")) for i, (n, t) in enumerate(
            (("cameramen-social-media.mp4", 1), ("discussion-fight-emotion.mp4", 2), ("confused-emotion.mp4", 1)))]
        open(os.path.join(F2, "tv.txt"), "w").write("".join(f"file '{q}'\n" for q in tvs))
        TVSV = os.path.join(F2, "studied_tv.mp4")
        ff("-f", "concat", "-safe", "0", "-i", os.path.join(F2, "tv.txt"), "-c", "copy", TVSV)
        ITV = [R.index(TVSV)]
        got = {
            "the member's one-box title card on the creator's template, its own words (picture; the creator's own card is found)":
                clean(m_title, I2) and found(os.path.join(F2, "c_title.png"), I2),
            "... as a clip": clean(m_title_clip, I2),
            "the creator's photo frame with the member's own stock photo in it (the creator's own photo card is found)":
                clean(m_photo, I2) and found(os.path.join(F2, "c_photo.png"), I2),
            "the creator's TV set with the member's own footage on its screen (clip; a cut of the studied TV video is found)":
                clean(on_tv("circle-friends-emotion.mp4", 1, os.path.join(F2, "tv_mine.mp4"), 3), ITV) and found(tvs[1], ITV),
            "the creator's grid card with the member's own words (picture)": clean(mine, I2),
            "the same title, the member's own names in the boxes (picture)": clean(mine2, I2),
            "... as a clip": clean(mine_clip, I2),
            "a 1.1x zoom of the member's card": clean(att(mine2, os.path.join(F2, "minez.jpg"), "crop=iw/1.1:ih/1.1,scale=1920:1080", 0, True), I2),
            "the creator's lower third over the member's own footage": clean(own_lt, I2),
            "the member's own footage zoomed 1.33x / mirrored / on its blurred copy":
                clean(att(own, os.path.join(F2, "own_z.mp4"), "crop=iw/1.33:ih/1.33,scale=1920:1080,setsar=1", 2.0), I2)
                and clean(att(own, os.path.join(F2, "own_f.jpg"), "hflip,setsar=1", 5.0, True), I2)
                and clean(att(own, os.path.join(F2, "own_b.mp4"), f"split[a][b];[a]{BG}[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1",
                              7.0), I2),
            "a library style's whole preview (another look, other footage)":
                clean(att(os.path.join(ROOT, "library", "style_pack", "gta_atlas", "preview.mp4"), os.path.join(F2, "atlas.mp4"),
                          "setsar=1", 2.0, d=12), I2),
        }
        for what, cl in got.items():
            ok(cl, f"clean: {what}")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 31 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("32. through the real export: a demo clip zoomed and mirrored from the studied video takes the preview out; the member's own "
          "card in the creator's grid ships")
    try:
        build(demo_from_ref=False)
        shutil.copy(SV, os.path.join(D, "ref", "ref.mp4"))
        for f in os.listdir(os.path.join(D, "demo_src")):
            os.remove(os.path.join(D, "demo_src", f))
        att(SV, os.path.join(D, "demo_src", "a.mp4"), "hflip,crop=iw/1.2:ih/1.2,scale=1920:1080,setsar=1", 1.2)
        rendered()
        p, names, man, out, z = export(description="Case-file cards.")
        ok(not names & {"preview.mp4", "poster.jpg"} and "demo_src/a.mp4" in str(man.get("preview_check")),
           f"the preview is left out: its demo clip is a mirrored 1.2x zoom of the studied video ({str(man.get('preview_check'))[:90]})")
        build(demo_from_ref=False)
        shutil.copy(SV, os.path.join(D, "ref", "ref.mp4"))
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        shutil.copy(mine2, os.path.join(D, "assets", "card.png"))
        rendered()
        p, names, man, out, z = export(description="Case-file cards.")
        ok("assets/card.png" in names and {"preview.mp4", "poster.jpg"} <= names,
           f"the member's card in the creator's grid ships, the preview too ({str(man.get('preview_check'))[:80]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 32 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("33. the round-2 index: a new METHOD_VERSION (round-1 cache entries are read again, never misread), the moving-block map kept")
    try:
        import numpy as np
        ix = I2[0]
        ok(R.METHOD_VERSION == "m_ship-2.0" and all("dyn" in v and v["dyn"].shape == (len(v["t0"]), (v["nblocks"] + 7) // 8)
                                                     for v in ix["views"]),
           f"m_ship-2.0: every view keeps which blocks move ({[v['dyn'].shape for v in ix['views']]})")
        back = R.from_arrays(R.to_arrays(ix))
        ok(back is not None and all(np.array_equal(a["dyn"], b["dyn"]) for a, b in zip(ix["views"], back["views"])),
           "the map round-trips through the cache's arrays")
        old = R.to_arrays(ix)
        old["version"] = "m_ship-1.0"
        for i in range(old["n_views"]):
            old.pop(f"v{i}_dyn")
        ok(R.from_arrays(old) is None, "a round-1 entry (m_ship-1.0, no map) is not used: the video is indexed again")
        v = next(v for v in ix["views"] if v["name"] == "169")
        nd = R._dyn(v, np.arange(len(v["t0"]))).sum(1)
        foot, card_ = nd[v["t0"] < 14.8], nd[(v["t0"] >= 14.99) & (v["t0"] < 17.99)]   # (the grid card: 15.0-18.0 s, after footage.
        #                                                    The cards after it change into each other: _gate's held rule, case 31)
        ok((foot >= R.DYN_MIN).mean() > 0.5 and card_.size and (card_ < R.DYN_MIN).all(),
           f"the footage moves ({(foot >= R.DYN_MIN).mean():.0%} of its entries), the grid card does not ({card_.tolist()})")
        nodyn = R.to_arrays(ix)
        nodyn.pop("v0_dyn")
        ok(R.from_arrays(nodyn) is None, "an entry without the map is not used either (damaged: indexed again)")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 33 crashed: {type(e).__name__}: {str(e)[:300]}")

    # ------------------------------------------------------------------ the 2026-11-13 review of round 2 (each failed before its fix)
    print("34. what a file IS decides, not its name: the studied video's frame / clip as .txt / .json / .css / .md, an MP4 named .mp3, "
          "a font that is 'wOF2' + 12 zero bytes + a JPEG, a real font / an mp3 with a frame after it, an mp3 with the frame as its "
          "cover - none ships, the scan blocks each; a plain mp3 and a real font still ship")
    try:
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets", "fonts"), exist_ok=True)
        FJ, FP, CL = frame(9, os.path.join(TMP, "c34.jpg")), os.path.join(TMP, "c34.png"), os.path.join(TMP, "c34.mp4")
        ff("-ss", "9", "-i", REF, "-frames:v", "1", FP)
        clip(["-ss", "8", "-i", REF], CL, 4)
        jb, pb, cb = (open(x, "rb").read() for x in (FJ, FP, CL))
        i_ = cb.find(b"ftyp")
        SINE, COV = os.path.join(TMP, "sine.mp3"), os.path.join(TMP, "cover.mp3")
        ff("-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-c:a", "libmp3lame", SINE)
        ff("-i", SINE, "-i", FJ, "-map", "0:a", "-map", "1:v", "-c", "copy", "-disposition:v", "attached_pic", "-id3v2_version", "3", COV)
        sb, fb = open(SINE, "rb").read(), open(os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf"), "rb").read()
        bad = {"assets/clip.json": cb, "assets/frame.txt": jb, "assets/look.css": jb, "assets/frame.md": pb,
               "assets/whoosh.mp3": cb[:i_ + 4] + b"ID3 " + cb[i_ + 8:],              # the MP4 with the major brand 'ID3 '
               "assets/fonts/Title.woff2": b"wOF2" + bytes(12) + jb, "assets/sting.mp3": open(COV, "rb").read(),
               "assets/fonts/Tail.ttf": fb + jb, "assets/tail.mp3": sb + jb}
        good = {"assets/music.mp3": sb, "assets/fonts/Anton.ttf": fb}
        for k, v in {**bad, **good}.items():
            open(os.path.join(D, *k.split("/")), "wb").write(v)
        open(os.path.join(D, "CREDITS.md"), "w").write("music: a generated sine tone; font: Anton (OFL)")
        p, names, man, out, z = export(description="x.")
        lo, lu = set(man.get("left_out") or []), set(man.get("left_out_unchecked") or [])
        ok(not names & set(bad) and set(bad) <= lo | lu, f"none of the 9 ships ({sorted(names & set(bad))}; left out {sorted(lo | lu)})")
        ok({"assets/clip.json", "assets/frame.txt", "assets/look.css", "assets/frame.md", "assets/whoosh.mp3", "assets/fonts/Title.woff2",
            "assets/fonts/Tail.ttf", "assets/tail.mp3"} <= lo, f"8 of them are FOUND in the studied video ({sorted(lo)})")
        ok("assets/sting.mp3" in lu and "cover picture" in out, f"the mp3 with the frame as its cover: 'could not be checked' ({sorted(lu)})")
        ok(set(good) <= names, "a plain mp3 and a real font still ship")
        rep = A.scan(p)
        ok(rep["ok"], f"the exported package passes the scan ({rep['block'][:2]})")
        r = pk(34, {**bad, **good})
        blk = " | ".join(r["block"])
        ok(all(k in blk for k in bad) and not any(k in blk for k in good),
           f"the scan blocks each of the 9 in a hand-made package, never the plain ones ({[k for k in bad if k not in blk]})")
        r = pk(35, {"assets/sting.mp3": bad["assets/sting.mp3"]}, member_kept=["assets/sting.mp3"])
        ok(r["ok"] and any(w.startswith("assets/sting.mp3 holds a cover picture") for w in r["warn"]),
           "kept by the member (keep=): the scan warns for Papa Tahibou TALL instead")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 34 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("35. a variable-rate file is read at its finest rate, not its average: a GIF / APNG / WebP holding another picture 5 s, 10 x "
          "40 ms of the studied clip, then 5 s more (1.2 fps on average: the burst fell between two decoded frames)")
    try:
        ff("-ss", "2", "-i", STOCK("car-gold-business-real.mp4"), "-frames:v", "1", "-vf", "scale=640:360", os.path.join(F2, "u35.png"))
        ff("-ss", "1", "-i", SV, "-frames:v", "10", "-vf", "fps=25,scale=640:360", os.path.join(F2, "b35_%02d.png"))
        u35 = Image.open(os.path.join(F2, "u35.png")).convert("RGB")
        seq = [u35] + [Image.open(os.path.join(F2, f"b35_{i:02d}.png")).convert("RGB") for i in range(1, 11)] + [u35.copy()]
        dur = [5000] + [40] * 10 + [5000]
        got = {}
        for ext, kw in ((".gif", {}), (".png", {}), (".webp", {"quality": 85})):
            q = os.path.join(F2, "vfr35" + ext)
            seq[0].save(q, save_all=True, append_images=seq[1:], duration=dur, loop=0, **kw)
            got[ext] = R.match(q, I2)["why"]
        ok(all(v == "hit" for v in got.values()), f"found as a GIF, an APNG and an animated WebP ({got})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 35 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("36. a clip carried in the ALPHA plane (plain white colours) - an animated PNG, an animated WebP, a VP9 WebM with alpha - is "
          "checked composited through its transparency; the member's own see-through overlay stays clean")
    try:
        AL = "[0:v]scale=640:360,format=gray,split[a][x];[x]geq=lum=255,format=gray[w];[w][a]alphamerge"
        a_png, a_webp, a_webm = (os.path.join(F2, "alpha36" + x) for x in (".png", ".webp", ".webm"))
        ff("-ss", "1", "-t", "0.8", "-i", SV, "-filter_complex", AL + ",format=rgba", "-f", "apng", "-plays", "0", a_png)
        ff("-ss", "1", "-t", "0.8", "-i", SV, "-filter_complex", AL + ",format=yuva420p", "-c:v", "libwebp_anim", "-loop", "0", a_webp)
        ff("-ss", "1", "-t", "0.8", "-i", SV, "-filter_complex", AL + ",format=yuva420p", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
           "-b:v", "2M", a_webm)
        own36 = os.path.join(F2, "own_overlay36.webm")       # the member's own stock footage in a soft round see-through window
        ff("-ss", "1", "-t", "2", "-i", STOCK("technology-broll-social-media.mp4"), "-filter_complex",
           "[0:v]scale=640:360,format=yuva420p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*gt(1-hypot((X-320)/300,(Y-180)/170),0)'",
           "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "2M", own36)
        got = {os.path.basename(q): R.match(q, I2)["why"] for q in (a_png, a_webp, a_webm)}
        ok(all(v == "hit" for v in got.values()), f"all three found ({got})")
        ok(clean(own36, I2), "the member's own see-through overlay (VP9 + alpha) stays clean")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 36 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("37. several studied frames shrunk into ONE picture: the Reaper's own research sheet (tile=6x9), a 3x3 sprite sheet, a film "
          "strip, a still at 0.4x on a plain card - found, at the picture's own size cell by cell; a contact sheet of the member's own "
          "footage stays clean; through the real export the sheets are left out")
    try:
        sheet = os.path.join(F2, "sheet_01.jpg")
        ff("-i", SV, "-vf", "fps=2.25,scale=320:-2,tile=6x9", "-frames:v", "1", "-q:v", "3", sheet)       # (app.reaper's own format)
        sprites = os.path.join(F2, "sprites.png")
        ff("-ss", "0.5", "-i", SV, "-vf", "fps=1.5,scale=640:360,tile=3x3", "-frames:v", "1", sprites)
        im = Image.new("RGB", (1760, 400), (8, 8, 8))
        dr = ImageDraw.Draw(im)
        for x in range(10, 1760, 44):
            dr.rounded_rectangle([x, 20, x + 26, 52], 5, fill=(235, 235, 235))
            dr.rounded_rectangle([x, 348, x + 26, 380], 5, fill=(235, 235, 235))
        for i in range(4):
            q = os.path.join(F2, f"strip{i}.png")
            ff("-ss", str(2 + i * 2.7), "-i", SV, "-frames:v", "1", "-vf", "scale=400:225", q)
            im.paste(Image.open(q), (24 + i * 432, 88))
        strip = os.path.join(F2, "strip.png")
        im.save(strip)
        small = os.path.join(F2, "small04.png")
        ff("-ss", "12.4", "-i", SV, "-frames:v", "1", "-vf", "scale=768:432,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x2a3140,setsar=1",
           small)
        cells = []
        for i, n in enumerate(("technology-broll-social-media.mp4", "circle-friends-emotion.mp4", "car-gold-business-real.mp4")):
            ff("-ss", "1", "-t", "6", "-i", STOCK(n), "-vf", "fps=1.5,scale=320:180", os.path.join(F2, f"own37_{i}_%02d.png"))
            cells += [os.path.join(F2, f"own37_{i}_{k:02d}.png") for k in range(1, 9)]
        osheet = Image.new("RGB", (6 * 320, 4 * 180))
        for k, q in enumerate(cells[:24]):
            osheet.paste(Image.open(q), ((k % 6) * 320, (k // 6) * 180))
        own_sheet = os.path.join(F2, "own_sheet.jpg")
        osheet.save(own_sheet, quality=88)
        got = {os.path.basename(q): R.match(q, I2)["why"] for q in (sheet, sprites, strip, small)}
        ok(all(v == "hit" for v in got.values()), f"the sheet, the sprites, the strip and the small still are found ({got})")
        ok(clean(own_sheet, I2), "a contact sheet of the member's own footage stays clean")
        build(demo_from_ref=False)
        shutil.copy(SV, os.path.join(D, "ref", "ref.mp4"))
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        for q in (sprites, strip, own_sheet):
            shutil.copy(q, os.path.join(D, "assets", os.path.basename(q)))
        rendered()
        p, names, man, out, z = export(description="x.")
        ok({"assets/sprites.png", "assets/strip.png"} <= set(man.get("left_out") or []) and "assets/own_sheet.jpg" in names,
           f"the export leaves the sprites and the strip out, the member's own sheet ships ({man.get('left_out')})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 37 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("38. a long clip is never 'clean' on a sparse sample: a 20-min reel of other footage with a 1.5 s exact cut of the studied "
          "video in it (round 2 searched 400 of its frames: 1 every 3 s) - over 300 s it is 'could not be checked'")
    try:
        lp = os.path.join(F2, "loop38.mp4")
        ff("-ss", "1", "-t", "10", "-i", STOCK("car-gold-business-real.mp4"), "-vf", "scale=320:180,fps=10,setsar=1", "-an", "-c:v",
           "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", lp)
        reel = os.path.join(F2, "reel38.mp4")                    # 599.2 s + the cut (1.5 s) + 599.3 s: the cut between round 2's samples
        ff("-stream_loop", "-1", "-t", "599.2", "-i", lp, "-ss", "1.0", "-t", "1.5", "-i", SV, "-stream_loop", "-1", "-t", "599.3", "-i", lp,
           "-filter_complex", "[1:v]scale=320:180,fps=10,setsar=1[c];[0:v][c][2:v]concat=n=3:v=1[v]", "-map", "[v]", "-an",
           "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", reel)
        r = R.match(reel, I2)
        ok(r["why"] in ("hit", "unreadable") and R.N_SEARCH_MAX == R.Q_MAX_FRAMES,
           f"never clean ({r['why']}: {r['detail'][:90]}); a clip up to 300 s is searched frame by frame")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 38 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("39. a link into a video site / its thumbnails in a style's CSS / SVG / JSON (i.ytimg.com/vi/<id>/...: an installed style would "
          "fetch the studied video's picture, and the link names the video) stops the export and blocks in the scan; @media and a "
          "bare 'youtube.com' pass; a CREDITS.md crediting a clip's video page only warns")
    try:
        THUMB = "https://i.ytimg.com/vi/zzStudied01/maxresdefault.jpg"
        each = {"assets/look.css": f".bg{{background-image:url('{THUMB}')}}",
                "assets/frame.svg": f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><image '
                                    f'xlink:href="{THUMB}" width="640" height="360"/></svg>',
                "assets/cfg.json": json.dumps({"bg": THUMB})}
        res = {}
        for k, v in each.items():
            build(demo_from_ref=False)
            os.makedirs(os.path.join(D, "assets"), exist_ok=True)
            open(os.path.join(D, *k.split("/")), "w").write(v)
            msg, none = stops(description="x.")
            res[k] = k in msg and "links a video site" in msg and none
        ok(all(res.values()), f"each stops the export, naming the file ({res})")
        build(demo_from_ref=False)
        os.makedirs(os.path.join(D, "assets"), exist_ok=True)
        open(os.path.join(D, "assets", "look.css"), "w").write("@media (max-width: 600px) { .t { font-size: 20px } } "
                                                             "/* made for youtube.com */ @font-face { font-family: x }")
        open(os.path.join(D, "CREDITS.md"), "w").write("b-roll: 'Harbour at dusk' by a creator, CC BY - https://www.youtube.com/watch?v=zzCcBy001\n")
        p, names, man, out, z = export(description="x.")
        rep = A.scan(p)
        ok("assets/look.css" in names and rep["ok"] and any("CREDITS.md line 1" in w for w in rep["warn"]),
           f"@media, a bare youtube.com and a credited video page export; the scan warns about the credit only ({rep['block'][:2]})")
        r = pk(36, {k: v.encode() for k, v in each.items()})
        ok(all(any(b.startswith(k) and "links a video site" in b for b in r["block"]) for k in each),
           f"the scan blocks each in a hand-made package ({[b[:60] for b in r['block']]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 39 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("40. a style that borrows a catalog template (python -m app.reaper borrow, 2026-11-15) and holds the member's own slot files "
          "(slots/: their logos / photos / map): theme.py ships with its BORROWED block and draws the borrowed template where it is "
          "installed; slots/ never ships (the export says so) and the scan blocks it in a hand-made package")
    try:
        build(demo_from_ref=False)
        open(os.path.join(D, "theme.py"), "w", encoding="utf-8").write(
            f'"""A test style that borrows (numbers: research/BREAKDOWN.md)."""\nimport os\nID = "{SID}"\nHERE = os.path.dirname(os.path.abspath(__file__))\n'
            f'SLOTS = {{"logo": {{"kind": "logo", "what": "the game logo over the cards"}}}}\n\n\n'
            f'def {SID}_title(ctx, t0, dur, text):\n    """a title"""\n    ctx.clip(f\'<div class="tt">{{text}}</div>\', t0, dur, 14)\n\n\n'
            f'TEMPLATES = [{SID}_title]\nTHEME = {{"accent": "#19D3F5", "background": "#061018", "css": ".tt{{color:#19D3F5;font-family:\'Mont\';'
            f'font-weight:900;font-size:90px}} .tt2{{color:#8A5CFF}} .tt3{{border:2px solid #19D3F5}}"}}\n'
            f'STYLE = {{"name": "Night Desk Motion", "niche": "true-crime documentaries", "tagline": "t", "description": "d", "templates": ["Title"], '
            f'"formats": ["long"], "plan": {{}}, "shot_len": "3-5", "planner": "STYLE: x\\n"}}\n\n\n'
            f'def demo(hf):\n    """python -m app.reaper preview: every device once"""\n    S = lambda f: os.path.join(HERE, "demo_src", f)\n'
            f'    return [S("a.mp4")]\n')
        from app import reaper as RP
        code = 0
        with contextlib.redirect_stdout(io.StringIO()) as bo:
            try:
                RP.main(["borrow", SID, "gta_guide:gta_guide_meter", "--as", f"{SID}_meter", "--name", "gauge", "--no-frame"])
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 1
            except Exception as e:                       # noqa: BLE001 - (a tool without `borrow`: the checks below say what is missing)
                code = f"{type(e).__name__}: {e}"
        os.makedirs(os.path.join(D, "slots"), exist_ok=True)
        shutil.copy(OTHER_JPG, os.path.join(D, "slots", "logo-gta-6.jpg"))
        json.dump({"v": 1, "slots": {"logo": [{"name": "GTA 6", "aka": [], "file": "logo-gta-6.jpg", "credit": ""}]}},
                  open(os.path.join(D, "slots", "slots.json"), "w"))
        rendered()
        p, names, man, out, z = export(description="x.")
        with zipfile.ZipFile(p) as zz:
            th40 = zz.read("theme.py").decode("utf-8")
        ok(code == 0 and "BORROWED" in th40 and f"{SID}_meter" in th40 and "_RB.template(" in th40,
           f"the packed theme.py keeps its BORROWED block (borrow exit {code})")
        ok("theme.py" in names and not any(n.split("/")[0].lower() == "slots" for n in names),
           f"slots/ never ships ({sorted(n for n in names if 'slot' in n.lower())})")
        ok("slot files" in out and "stay on this PC" in out, "the export says the member's slot files stay on this PC")
        rep = A.scan(p)
        ok("BORROWED" in th40 and rep["ok"] and not any(b.startswith("theme.py") for b in rep["block"]),
           f"the scan passes the borrow block (studio.reapborrow: no blocked import or call) - {rep['block'][:2]}")
        aid, old_dir = man["id"], U.DIR
        U.DIR = os.path.join(TMP, "installed_user_styles")      # where an installer's copy loads (never the real folders)
        try:
            os.makedirs(os.path.join(U.DIR, aid), exist_ok=True)
            with zipfile.ZipFile(p) as zz:                # every file of the package, as an install unpacks it
                for n in zz.namelist():
                    if n != "manifest.json" and not n.endswith("/"):
                        dst = os.path.join(U.DIR, aid, *n.split("/"))
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        open(dst, "wb").write(zz.read(n))
            json.dump(dict(z, status="ready"), open(os.path.join(U.DIR, aid, "request.json"), "w"))
            U._LOADED.pop(aid, None)
            mod40 = U._load(aid)
            from studio import motion as M40
            hf40 = tempfile.mkdtemp(prefix="inst40_", dir=TMP)
            cx = M40.Ctx(hf40)
            cx.theme, cx.accent = mod40.THEME, mod40.THEME["accent"]
            meter40 = getattr(mod40, f"{aid}_meter", None)
            if meter40 is not None:
                meter40(cx, 0.2, 3.0, title="Rep", kind="gauge", value=0.5, pos="centre", hold=False)
            css40 = str(mod40.THEME["css"]).upper()
            ok(meter40 is not None and cx.els and "gym" in "".join(cx.els) and "#19D3F5" in css40 and "#FF6289" not in css40,
               "installed elsewhere, the borrowed gauge draws in the style's colours (the shipped gta_guide pack is its source)")
            ok(os.path.isfile(os.path.join(U.DIR, aid, "theme.py")) and not os.path.isdir(os.path.join(U.DIR, aid, "slots")),
               "...and the installed copy has no slot files of the sharer's (it fills its own)")
        finally:
            U.DIR = old_dir
            U._LOADED.pop(aid, None)
        r = pk(40, {"slots/logo-gta-6.jpg": open(OTHER_JPG, "rb").read(), "slots/slots.json": b"{}"})
        ok(not r["ok"] and any(b.startswith("slots/logo-gta-6.jpg") and "own files" in b for b in r["block"]),
           f"the scan blocks slots/ in a hand-made package ({[b[:70] for b in r['block']][:3]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 40 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("41. (2026-11-15 review) only the TOP-level slots/ is the member's own: a style's own assets/slots/ (a casino style's reels, "
          "inventory slots) ships, the installed copy draws it and the scan passes it; slots/ at the top still never ships")
    try:
        build(demo_from_ref=False)
        for sub in ("slots", "tex"):
            os.makedirs(os.path.join(D, "assets", sub), exist_ok=True)
        shutil.copy(OTHER_JPG, os.path.join(D, "assets", "slots", "cherry.jpg"))
        shutil.copy(OTHER_JPG, os.path.join(D, "assets", "tex", "felt.jpg"))
        open(os.path.join(D, "theme.py"), "w", encoding="utf-8").write(
            f'"""A slot-machine look (numbers: research/BREAKDOWN.md)."""\nimport os\nID = "{SID}"\nHERE = os.path.dirname(os.path.abspath(__file__))\n\n\n'
            f'def {SID}_reels(ctx, t0, dur):\n    """the three reels"""\n    rel = ctx.media(os.path.join(HERE, "assets", "slots", "cherry.jpg"))\n'
            f'    ctx.clip(f\'<img class="rl" src="{{rel}}"/>\', t0, dur, 14)\n\n\n'
            f'TEMPLATES = [{SID}_reels]\nTHEME = {{"accent": "#19D3F5", "css": ".rl{{width:300px}}"}}\n'
            f'STYLE = {{"name": "Night Desk Motion", "niche": "casino", "tagline": "t", "description": "d", "templates": ["Reels"], '
            f'"formats": ["long"], "plan": {{}}, "shot_len": "3-5", "planner": "STYLE: x\\n"}}\n\n\n'
            f'def demo(hf):\n    """python -m app.reaper preview: every device once"""\n    return None\n')
        os.makedirs(os.path.join(D, "slots"), exist_ok=True)          # (and the member's own slot files, at the top: never shipped)
        shutil.copy(OTHER_JPG, os.path.join(D, "slots", "logo-x.jpg"))
        json.dump({"v": 1, "slots": {"logo": [{"name": "X", "aka": [], "file": "logo-x.jpg", "credit": ""}]}},
                  open(os.path.join(D, "slots", "slots.json"), "w"))
        rendered()
        p, names, man, out, z = export(description="x.")
        ok("assets/slots/cherry.jpg" in names and "assets/tex/felt.jpg" in names,
           f"the style's own assets/slots/ ships like assets/tex/ ({sorted(n for n in names if n.startswith('assets'))})")
        ok(not any(n.split("/")[0].lower() == "slots" for n in names), "...while the top-level slots/ (the member's own files) still never ships")
        rep = A.scan(p)
        ok(rep["ok"] and not any("assets/slots" in b for b in rep["block"]),
           f"the scan passes the style's own assets/slots/ ({[b[:80] for b in rep['block']][:2]})")
        aid, old_dir = man["id"], U.DIR
        U.DIR = os.path.join(TMP, "installed_user_styles_41")
        try:
            os.makedirs(os.path.join(U.DIR, aid), exist_ok=True)
            with zipfile.ZipFile(p) as zz:
                for n in zz.namelist():
                    if n != "manifest.json" and not n.endswith("/"):
                        dst = os.path.join(U.DIR, aid, *n.split("/"))
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        open(dst, "wb").write(zz.read(n))
            U._LOADED.pop(aid, None)
            mod41 = U._load(aid)
            from studio import motion as M41
            cx = M41.Ctx(tempfile.mkdtemp(prefix="inst41_", dir=TMP))
            err41 = None
            try:
                getattr(mod41, f"{aid}_reels")(cx, 0.0, 2.0)
            except Exception as e:                       # noqa: BLE001 - (before the fix: FileNotFoundError on assets/slots/cherry.jpg)
                err41 = f"{type(e).__name__}: {str(e)[:120]}"
            ok(err41 is None and cx.els and "cherry.jpg" in "".join(cx.els), f"installed elsewhere, its template draws its own reels ({err41})")
        finally:
            U.DIR = old_dir
            U._LOADED.pop(aid, None)
        r = pk(41, {"assets/slots/cherry.jpg": open(OTHER_JPG, "rb").read(), "Assets/Slots/seven.jpg": open(OTHER_JPG, "rb").read()})
        ok(r["ok"] and not any("slots" in b.lower() for b in r["block"]),
           f"a hand-made package with a nested slots/ folder (any case) passes the scan ({[b[:70] for b in r['block']][:3]})")
        r = pk(42, {"Slots/logo.jpg": open(OTHER_JPG, "rb").read()})
        ok(not r["ok"] and any(b.startswith("Slots/logo.jpg") and "own files" in b for b in r["block"]),
           "...a top-level Slots/ (any case) still blocks")
        ok(A._private("assets/slots/x.png") is None and A._private("hud/inventory/SLOTS/a.png") is None and A._private("slots/x.png"),
           "_private: slots/ is private only at the top of the package")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 41 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("42. (2026-11-15, the check of d1498e0) what `app.reaper drawn` set aside at the top of a style - catalog_build/ (the catalog "
          "build while the request is a drawn look) and drawn_build/ (the drawn look's own theme.json / preview after --undo) - never "
          "ships, the scan blocks both in a hand-made package (any case); a style's own folder of that name deeper in ships")
    try:
        build(demo_from_ref=False)
        for sub in ("catalog_build", "drawn_build", os.path.join("assets", "drawn_build")):
            os.makedirs(os.path.join(D, sub), exist_ok=True)
        shutil.copy(os.path.join(D, "theme.py"), os.path.join(D, "catalog_build", "theme.py"))
        shutil.copy(OTHER, os.path.join(D, "catalog_build", "preview.mp4"))
        json.dump({"STICKMAN": {"scene": {"bg": "#222222"}}}, open(os.path.join(D, "drawn_build", "theme.json"), "w"))
        shutil.copy(OTHER, os.path.join(D, "drawn_build", "preview.mp4"))
        shutil.copy(OTHER_JPG, os.path.join(D, "drawn_build", "poster.jpg"))
        shutil.copy(OTHER_JPG, os.path.join(D, "assets", "drawn_build", "frame.jpg"))
        rendered()
        p, names, man, out, z = export(description="x.")
        ok("theme.py" in names and not any(n.split("/")[0].lower() in ("catalog_build", "drawn_build") for n in names),
           f"catalog_build/ and drawn_build/ never ship ({sorted(n for n in names if 'build' in n.lower())})")
        ok("assets/drawn_build/frame.jpg" in names, "...a style's own assets/drawn_build/ deeper in ships (a control)")
        r = pk(43, {"catalog_build/theme.py": b"THEME = {}\nSTYLE = {}\n", "drawn_build/theme.json": b"{}",
                    "Drawn_Build/preview.mp4": open(OTHER, "rb").read()})
        ok(not r["ok"] and all(any(b.startswith(k) and "app.reaper drawn" in b for b in r["block"])
                               for k in ("catalog_build/theme.py", "drawn_build/theme.json", "Drawn_Build/preview.mp4")),
           f"the scan blocks both in a hand-made package, any case ({[b[:70] for b in r['block']][:3]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 42 crashed: {type(e).__name__}: {str(e)[:300]}")

    print("43. (2026-11-22, security report 1, H-02) a package whose names leave the scan's temp folder or trick it - '../escape.json', "
          "a drive-letter path, a link, a NUL / a backslash / a line break - is BLOCKED before anything is unpacked: the scan writes "
          "nothing, inside or outside that folder (main wrote both files of the first package, then blocked it); a name of other "
          "characters blocks and that file is never unpacked")
    root43 = os.path.join(TMP, "scan_temp_43")             # the scan's temp folders go here: '../' from <root43>/ybaddon_x lands in it
    old_tempdir, writes, real_open = tempfile.tempdir, [], open

    def watched_open(file, mode="r", *a, **k):            # every open() of studio/addons.py (a module global wins over the builtin)
        if any(c in mode for c in "wax+"):
            writes.append(os.path.abspath(str(file)))
        return real_open(file, mode, *a, **k)

    def scan43(p):                                        # (the scan's writes only: the packages are made before)
        del writes[:]
        tempfile.tempdir, A.open = root43, watched_open
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                return A.scan(p)
        finally:
            tempfile.tempdir = old_tempdir
            A.__dict__.pop("open", None)

    def raw_name(p, fake, real):                          # the raw name in the zip's own bytes (zipfile writes no NUL / no \ on Windows)
        b = real_open(p, "rb").read()
        real_open(p, "wb").write(b.replace(fake, real))

    try:
        os.makedirs(root43)
        th43 = b"THEME = {}\nSTYLE = {}\n"
        m43 = {"name": "Hand Made", "kind": "style", "version": "1.0", "author": "member", "description": "A look.",
               "preview_check": "no preview"}
        esc = os.path.join(root43, "escape.json")          # where '../escape.json' lands from <root43>/ybaddon_x
        drv = os.path.join(TMP, "drive_43", "drive.json")  # a drive-letter name (on a Mac: an absolute one) inside this test's temp folder
        drv_n = drv.replace("\\", "/")
        with contextlib.redirect_stdout(io.StringIO()):
            pa = A._pack(dict(m43, id="zz_hand_43a"), {"theme.py": th43, "../escape.json": b'{"x": 1}', drv_n: b'{"x": 2}'})
            pb = A._pack(dict(m43, id="zz_hand_43b"), {"theme.py": th43})
            pc = A._pack(dict(m43, id="zz_hand_43c"), {"theme.py": th43})
            pe = A._pack(dict(m43, id="zz_hand_43e"), {"theme.py": th43, "fonts/a,b (1).json": b"{}"})
            pf = A._pack(dict(m43, id="zz_hand_43f"), {"theme.py": th43, "notes\r.json": b"{}"})
            pd = A._pack(dict(m43, id="zz_hand_43d"), {"theme.py": th43, "assets/notes.json": b"{}"})
        zi = zipfile.ZipInfo("link.json")
        zi.create_system, zi.external_attr = 3, 0o120777 << 16           # a symlink entry (its data: the link's target)
        with zipfile.ZipFile(pb, "a") as zz:
            zz.writestr(zi, "../../escape_link.json")
        with zipfile.ZipFile(pc, "a") as zz:                              # (added after the manifest: the bytes swapped below are
            zz.writestr("notes.jsonQ.exe", b"{}")                         #  only in the entries' own headers)
            zz.writestr("dirQname.json", b"{}")
        raw_name(pc, b"notes.jsonQ.exe", b"notes.json\x00.exe")          # zipfile reads it as "notes.json"
        raw_name(pc, b"dirQname.json", b"dir\\name.json")                 # Windows: zipfile reads it as "dir/name.json"
        ra = scan43(pa)
        ok(not ra["ok"] and any(b == "unsafe path in package: ../escape.json" for b in ra["block"])
           and any(b == f"unsafe path in package: {drv_n}" for b in ra["block"]),
           f"'../escape.json' + a drive-letter name: BLOCKED with both 'unsafe path' lines ({[b[:70] for b in ra['block']][:4]})")
        ok(not os.path.exists(esc) and not os.path.exists(drv),
           f"...and neither file exists afterwards (escape.json: {os.path.exists(esc)}, the drive-letter one: {os.path.exists(drv)})")
        ok(not writes, f"...the scan wrote nothing at all ({writes[:3]})")
        rb = scan43(pb)
        ok(not rb["ok"] and "symlink in package: link.json" in rb["block"] and not writes,
           f"a link entry: BLOCKED and nothing written ({[b[:60] for b in rb['block']][:3]}, writes {writes[:3]})")
        rc = scan43(pc)
        ok(not rc["ok"] and "unsafe path in package: 'notes.json\\x00.exe' (a NUL in its name)" in rc["block"]
           and any(b.startswith("unsafe path in package: dir") and "a backslash" in b for b in rc["block"]) and not writes,
           f"a NUL / a backslash in the raw name: BLOCKED, nothing written ({[b[:60] for b in rc['block']][:4]}, writes {writes[:3]})")
        ok(all(r.get("antivirus", "").startswith("not run") for r in (ra, rb, rc)), "...the report says the antivirus never ran on them")
        re_ = scan43(pe)
        ok(not re_["ok"] and any(b.startswith("file name not allowed in package: fonts/a,b (1).json (letters, digits") and "rename" in b
                                 for b in re_["block"])
           and [os.path.basename(w) for w in writes] == ["theme.py"],
           f"a name of other characters (a comma, brackets): BLOCKED and never unpacked, the rest of the scan goes on "
           f"({[b[:70] for b in re_['block']][:3]}, written: {[os.path.basename(w) for w in writes]})")
        rd = scan43(pd)
        tmp43 = os.path.realpath(root43)
        ok(rd["ok"] and len(writes) == 2 and all(os.path.realpath(w).startswith(tmp43 + os.sep + "ybaddon_") for w in writes),
           f"a good package still passes, unpacked inside the scan's temp folder only ({rd['block'][:2]}, {len(writes)} files written)")
        ok(os.listdir(root43) == [], f"every scan removed its temp folder ({os.listdir(root43)[:4]})")
        pn = os.path.join(TMP, "no_manifest_43.ybaddon")
        with zipfile.ZipFile(pn, "w") as zz:
            zz.writestr("theme.py", th43)
        rn = scan43(pn)
        ok(rn.get("ok") is False and "no manifest.json" in rn["block"], "a package without manifest.json: ok False (never a KeyError)")
        ok(A._stays_in(root43, os.path.join(root43, "a", "b.json")) and not A._stays_in(root43, root43)
           and not A._stays_in(root43, os.path.join(root43, "..", "x.json")) and not A._stays_in(root43, drv)
           and not A._stays_in(root43, ("Z:" if os.path.splitdrive(root43)[0].upper() != "Z:" else "Y:") + "/x.json"),
           "the check before each write: inside the folder only (never the folder itself, '..', another folder or drive)")
        rf = scan43(pf)                                   # (last: main tried to write it - Windows refuses a line break in a name)
        ok(not rf["ok"] and "unsafe path in package: 'notes\\r.json' (an invisible / control character in its name)" in rf["block"]
           and not writes, f"a line break in a name (it would fake the report's lines): BLOCKED, nothing written ({rf['block'][:2]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        ok(False, f"case 43 crashed: {type(e).__name__}: {str(e)[:300]}")
    finally:
        tempfile.tempdir = old_tempdir
        A.__dict__.pop("open", None)

finally:
    shutil.rmtree(D, ignore_errors=True)
    shutil.rmtree(os.path.join(U.DIR, SID + "_moved"), ignore_errors=True)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not BAD else 'FAILED'} ({N[0]} checks)" + ("".join(f"\n  - {b}" for b in BAD) if BAD else ""))
sys.exit(1 if BAD else 0)
