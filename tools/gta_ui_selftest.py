"""GTA UI devices, item 0 of handoffs/2026-11-22-gta-components.md (on the owner's PC): the notice, the home module, the fonts - no
network, no render.
  1. the package auto-import (studio/motion_gtaui.py + studio/gtaui/): every device module loaded (none failed, nothing left out),
     each gta_ui_* template a plain function on studio.motion, ONE shared sheet (each module's THEME is motion_gtaui.THEME, no look of
     its own), studio.motion imports it next to Game Hype; and in a subprocess, probe modules added to the package's path: a new file
     is picked up with no other edit (its template on studio.motion, its CSS in the sheet once, its planner line once in every GTA
     planner it is for - inside the BORROWED DEVICES list, str.format() surviving), a broken one and one importing studio.motion at
     its top are not loaded and say why, a clash / a bad planner line / a non-template are left out and said, a _helper file is never
     loaded, hf_build borrows the sheet ONCE for two devices (the host's accent, before the host's own CSS), demo() reels a module's
     turn with its word on the page's timeline (and the timeline parses);
  2. the kit (studio/gtaui/__init__.py): the header line, text widths and fits (an accented and an Arabic line too), rtl, the honesty
     chip, the seeded values, js() / script() (a value / a timeline safe inside the page's inline <script>: no "</", no "<!--", no
     raw U+2028 / U+2029 - the same value back in node);
  3. THIRD_PARTY_NOTICES.md: the gta-components section (source, commit, read through the API only, its parts, their LICENSE verbatim
     = the blob GitHub holds at 81181fd, the NOASSERTION line), the house precedent and every notice file it lists, every ported
     template's header line and its row in "What we ported" (and no row for a template that is not there);
  4. the LICENSE sentence (the owner's yes, 2026-11-22): once, in the opening paragraph;
  5. the fonts: the upstream files byte for byte (Barlow Condensed 600 / 800 / 900 from Google Fonts, Archivo Expanded 700 / 900 from
     the Archivo project at the commit Google Fonts names), their OFL.txt, their library/fonts/LICENSES.md lines (+ the plain Archivo
     files'), the sheet's faces on them;
  6. the integration of batch 1 (objective, result, endscreen, tier, reply, dive - 2026-11-23): each one's planner line once in every
     GTA planner it is for (none for the reply: hand plans only; the end screen's in all but Glass Briefing's); the end screen ON
     since its rebuild (studio/gtaui/endscreen.py ENDSCREEN_ON = True, 2026-11-26): its PLANNER / EVERY lines offered
     (studio/styles.py _gta_ui, plan_gemini.house_devices() = [its EVERY line] - both read the switch at call time: forced off
     in-process, neither offers it; set back on, both again), every other style's notes end with it once (plan_gemini style_notes:
     the EVERY STYLE ALSO HAS block after a catalog style's notes as written, str.format() surviving, War Tech's single braces
     single), check_template keeps it (a catalog, a GTA and a member style, a hand edit too); a style whose own rule is no end
     card - plan_gemini.own_no_end: Glass Briefing, left out of the end screen's BORROW_FOR, Teal Dossier's "end_screen": False,
     a member style saying so - never gets it (not offered, check_template drops it with one plain line); forced off,
     check_template refuses it on any shot (a hand edit's too) with one plain line; the Shorts devices registered (objective,
     result, tier, reply - wrapped like every device, the reply's hand_only kept, none for the end screen or the dive) with their
     studio/shortstyles.py docstring lines (GTA / game Shorts only), the dive's NASA / USGS credit (CREDITS.md,
     library/fonts/LICENSES.md), the What's new entries (the GTA UI one under V5, above the first Fix, without the end screen;
     the end screen's own, 2026-11-26-end-screen, there too), the gta6-farm skill bullet and youtube-post's step 12 naming the
     end screen.
   python tools/gta_ui_selftest.py"""
import contextlib, glob, hashlib, io, json, math, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def blob(data):
    """git's blob sha of these bytes (what GitHub's tree lists)"""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def read(rel):
    try:
        return open(os.path.join(ROOT, rel), encoding="utf-8").read().replace("\r\n", "\n")
    except OSError:
        return ""


from studio import motion as M, motion_gtaui as GU, styles as S, plan_gemini as PG   # noqa: E402
from studio import gtaui as U                                                         # noqa: E402

UP_LICENSE = "2153f29b5fb151debdacd731a3a7757b631c992a"     # their LICENSE at 81181fd (git/trees/81181fd...: LICENSE, 1194 bytes)
FONTS = {"BarlowCondensed-SemiBold.ttf": "9df66576492bee4bd0559066825472808fa98adc",   # google/fonts ofl/barlowcondensed
         "BarlowCondensed-ExtraBold.ttf": "d5a6c7505459f142b20d65d3579e1b840462b75f",
         "BarlowCondensed-Black.ttf": "9afd142246dc003dd340653580df49a454aeb172",
         "OFL-BarlowCondensed.txt": "2f22ba6ca4dbc12145ae40b14c3368f387cba0e2",          # (its OFL.txt)
         "ArchivoExpanded-Bold.ttf": "9d6dc5aadece305fbc0e71b8a6fc8a5a8b2da92e",         # Omnibus-Type/Archivo fonts/ttf @ b5d6398
         "ArchivoExpanded-Black.ttf": "1c9771b2259187c37366d5309165282498a65615",
         "OFL-Archivo.txt": "8597481ebc941863ab228e79ea4305507cd73cc6"}                  # (its OFL.txt = google/fonts ofl/archivo's)
SENTENCE = "Third-party parts keep their own licences: see THIRD_PARTY_NOTICES.md"

# ====================================================================================== 1. the package auto-import
print("1. the package auto-import:")
here = sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, "studio", "gtaui")) if f.endswith(".py") and not f.startswith("_"))
ok(GU.FAILED == {} and GU.WARN == [], f"every device module of studio/gtaui loaded, nothing left out ({len(here)} module(s); "
                                       f"failed {GU.FAILED or 'none'}, left out {GU.WARN or 'nothing'})")
ok(sorted(m.__name__.rsplit(".", 1)[-1] for m in GU.MODULES) == here, f"  the modules loaded = the files there ({here or 'none yet'})")
for m in GU.MODULES:
    own = [f for f in GU.TEMPLATES if f.__module__ == m.__name__]
    ok(m.THEME is GU.THEME and all(getattr(M, f.__name__, None) is f for f in own),
       f"  {m.__name__}: its {len(own)} template(s) are plain functions on studio.motion, its THEME is the shared sheet")
ok(all(callable(getattr(M, f.__name__, None)) for f in GU.TEMPLATES) and len({f.__name__ for f in GU.TEMPLATES}) == len(GU.TEMPLATES),
   f"every gta_ui_* template on studio.motion, once ({len(GU.TEMPLATES)})")
ok(GU.THEME not in M.THEMES.values() and "gtaui" not in M.THEMES,
   "no look of its own: the sheet is no studio.motion THEMES entry (the 8 GTA styles borrow the devices)")
th = GU.THEME
ok(isinstance(th.get("css"), str) and "__A__" in th["css"] and ".gtu-hon{" in th["css"] and th["css"].startswith("/* Ported from gta-components ")
   and isinstance(th.get("accent"), str) and th.get("hl_h") == "100%",
   "THEME = {accent, css with __A__ (the host accent), faces}: the kit's chip CSS, the header line as its first comment")
ok(set(U.FACES) <= set(th["faces"]) and all(os.path.isfile(os.path.join(ROOT, "library", "fonts", f)) for _n, f, _w in th["faces"]),
   f"  its faces = the shared ones (+ the modules'), every file in library/fonts ({len(th['faces'])})")
src_m = read("studio/motion.py")
i_gh, i_gu, i_mv = (src_m.find("from studio import motion_gamehype as _gh"), src_m.find("from studio import motion_gtaui as _gu"),
                    src_m.find("# ---- MOVIE EXPLAINER"))
ok(0 <= i_gh < i_gu < i_mv and "for _f in _gu.TEMPLATES:" in src_m, "studio/motion.py imports it right after Game Hype")
# the lines offered now (styles._gta_ui): one switched off is gathered but offered to none (section 6 forces the end screen off)
for n, ln in S._gta_ui()[0]:
    for sid in GU.BORROW_FOR.get(n, S.GTA_STYLES):
        st = S.get(sid)
        ok(st is not None and PG._style_tpl(st, n), f"  {n}: offered to {sid}'s planner")
for sid in S.GTA_STYLES:
    pl = (S.get(sid) or {}).get("planner") or ""
    try:
        PG._braces(pl).format()
        fine = True
    except (KeyError, IndexError, ValueError):
        fine = False
    ok(fine and pl.count("BORROWED DEVICES") == 1, f"{sid}: its planner text survives str.format(), one BORROWED DEVICES block")
if not [m for m in GU.MODULES if callable(getattr(m, "demo", None))]:
    ok(GU.demo() is None and not os.path.isdir(os.path.join(ROOT, "projects", "_motion_demo", "gtaui", "hf", "src")),
       "demo() with no device turn yet: says so, builds nothing")
r = subprocess.run([sys.executable, "-m", "studio.motion_gtaui", "list"], capture_output=True, text=True, encoding="utf-8",
                   errors="replace", cwd=ROOT, timeout=300)
ok(r.returncode == 0 and "template(s) from" in r.stdout and "NOT LOADED" not in r.stdout,
   f"python -m studio.motion_gtaui list works on the one loaded copy ({(r.stdout.strip().splitlines() or [r.stderr.strip()[-200:]])[0]})")

print("  probe modules added to the package (a subprocess):")
TMP = tempfile.mkdtemp(prefix="gtaui_selftest_")
PROBE_A = '''"""Ported from gta-components shorts/00-probe/index.html (https://github.com/echris6/gta-components, commit 81181fd, MIT, Copyright
(c) 2026 Chris (everestchris) - full notice in THIRD_PARTY_NOTICES.md). Changes: a selftest probe (tools/gta_ui_selftest.py)."""
from studio import gtaui as U

CSS = ".gtu-zzpa{color:__A__;font-family:'GTUH';font-weight:800;position:absolute;left:120px;top:120px;font-size:60px}"
PLANNER = '  {{"type":"gta_ui_zzprobe_a","text":"<the words>"}} the selftest probe - at most one a video'
CLIP = %r


def gta_ui_zzprobe_a(ctx, t0, dur, text="GO", hold="auto"):
    """Ported from gta-components shorts/00-probe/index.html (https://github.com/echris6/gta-components, commit 81181fd, MIT,
    Copyright (c) 2026 Chris (everestchris) - full notice in THIRD_PARTY_NOTICES.md). Changes: a selftest probe."""
    from studio import gtakit as K
    at = K.when(ctx, "marina", t0, dur)
    eid = ctx.clip('<div class="gtu-zzpa">' + U.esc(text) + '</div>' + U.chip(style="left:96px;bottom:80px"), t0, dur, 20)
    ctx.js.append('tl.fromTo("#%%s .gtu-zzpa",{opacity:0},{opacity:1,duration:0.2,ease:"power2.out"},%%.3f);' %% (eid, t0 if at is None else at))


def demo(D):
    a = D.foot(CLIP, 3.0)
    D.say("Go to the marina now", a + 0.2, 0.4)
    D.call(gta_ui_zzprobe_a, a, 3.0, text="Go to the marina")
'''
PROBES = {
    "zz_probe_b.py": 'CSS = ".gtu-zzpb{color:__A__}"\nBORROW_FOR = ("gta_guide",)\n'
                     'PLANNER = \'  {{"type":"gta_ui_zzprobe_b"}} only in Sunset Syllabus - at most one a video\'\n\n\n'
                     'def _m():\n    from studio import motion as M   # (inside a function: the way to do it)\n    return M\n\n\n'
                     'def gta_ui_zzprobe_b(ctx, t0, dur):\n    ctx.clip(\'<div class="gtu-zzpb">B</div>\', t0, dur, 20)\n',
    "zz_probe_bad.py": 'raise RuntimeError("a probe that breaks on purpose")\n',
    "zz_probe_top.py": 'try:\n    from studio import motion as M   # (at its top, even in a try: never allowed)\nexcept ImportError:\n    M = None\n\n\n'
                       'def gta_ui_zzprobe_top(ctx, t0, dur):\n    pass\n',
    "zz_probe_clash.py": 'PLANNER = \'  {{"type":"gta_ui_zzprobe_a"}} a second line for a name another module took\'\n\n\n'
                         'def gta_ui_zzprobe_a(ctx, t0, dur):\n    pass\n',
    "zz_probe_badline.py": 'PLANNER = \'  {{"type":"gta_ui_zzprobe_badline","x":1}} a line with a single brace {here\'\n\n\n'
                           'def gta_ui_zzprobe_badline(ctx, t0, dur):\n    pass\n\n\ndef gta_ui_zzprobe_sig(a, b):\n    pass\n',
    "_zz_probe_helper.py": 'raise RuntimeError("a _helper file is never loaded by the package import")\n',
}
CHILD = r'''
import json, os, re, subprocess, sys
ROOT, TMP = sys.argv[1], sys.argv[2]
sys.path.insert(0, ROOT)
import studio.gtaui as P
P.__path__.append(os.path.join(TMP, "pkg"))
from studio import motion as M, motion_gtaui as GU, styles as S, plan_gemini as PG, hf_build as HB, gtaui as U
R = {"templates": [f.__name__ for f in GU.TEMPLATES], "failed": {k.rsplit(".", 1)[-1]: v for k, v in GU.FAILED.items()},
     "warn": list(GU.WARN), "on_motion": {n: getattr(M, n, None) is getattr(GU, n, 0) for n in ("gta_ui_zzprobe_a", "gta_ui_zzprobe_b")},
     "top_on_motion": hasattr(M, "gta_ui_zzprobe_top"), "top_ran": "studio.gtaui.zz_probe_top" in sys.modules,
     "helper_ran": any("_zz_probe_helper" in k for k in sys.modules),
     "theme_is": {n: sys.modules["studio.gtaui." + n].THEME is GU.THEME for n in ("zz_probe_a", "zz_probe_b")},
     "a_is_first": getattr(M, "gta_ui_zzprobe_a").__module__, "ported": U.ported(M.gta_ui_zzprobe_a)}
css = GU.THEME["css"]
R["css_count"] = {k: css.count(k) for k in (".gtu-zzpa{", ".gtu-zzpb{", ".gtu-hon{")}
R["planner"] = {}
for sid in S.GTA_STYLES:
    st = S.get(sid); pl = st["planner"]
    try:
        txt = PG._braces(pl).format(); fmt = True
    except Exception as e:
        txt, fmt = "", type(e).__name__ + ": " + str(e)
    blk = pl[pl.find("BORROWED DEVICES"):]
    R["planner"][sid] = {"a": pl.count('"type":"gta_ui_zzprobe_a"'), "b": pl.count('"type":"gta_ui_zzprobe_b"'),
                         "badline": pl.count("gta_ui_zzprobe_badline"), "fmt": fmt, "single": txt.count('{"type":"gta_ui_zzprobe_a"'),
                         "in_list": 0 <= blk.find("gta_ui_zzprobe_a") < blk.find("- HELD OVERLAYS"), "tpl": PG._style_tpl(st, "gta_ui_zzprobe_a")}
R["deepdive"] = (S.get("deepdive") or {}).get("planner", "").count("gta_ui_")
ctx = M.Ctx(os.path.join(TMP, "borrow", "hf"), theme="gta_guide")
HB.borrow_theme(ctx, M.gta_ui_zzprobe_a); HB.borrow_theme(ctx, M.gta_ui_zzprobe_b)
pc = HB._motion_css(ctx)
host = ctx.theme["css"].replace("__A__", ctx.accent)
R["accent"] = ctx.accent
R["borrow"] = {"n": len(getattr(ctx, "borrowed", {})), "pa": pc.count(".gtu-zzpa{color:" + ctx.accent),
               "faces": pc.count("@font-face{font-family:'GTUH'"), "host_last": pc.endswith(host),
               "ours_first": 0 <= pc.find(".gtu-zzpa{") < len(pc) - len(host)}
GU.MODULES[:] = [m for m in GU.MODULES if "zz_probe" in m.__name__]   # (the reel = the probe's turn only: every real device's turn is
#                                                                        checked by its own selftest, and needs the official pack)
hf = GU.demo("gta_guide", out=os.path.join(TMP, "demo", "hf"))
page = open(os.path.join(hf, "index.html"), encoding="utf-8").read() if hf and os.path.isfile(os.path.join(hf, "index.html")) else ""
try:
    words = [w["w"] for w in json.load(open(os.path.join(TMP, "demo", "words.json"), encoding="utf-8"))["words"]]
except Exception:
    words = []
scr = page.rsplit("<script>", 1)[-1].split("</script>")[0] if page else ""
try:
    parsed = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0,'utf8'))"], input=scr, capture_output=True,
                            text=True, timeout=60).returncode == 0
except (OSError, subprocess.TimeoutExpired):
    parsed = None
R["demo"] = {"page": bool(page), "el": 'class="gtu-zzpa"' in page, "chip": "RECREATION · NOT REAL GAMEPLAY" in page,
             "css_once": page.count(".gtu-zzpa{") == 1, "accent": (".gtu-zzpa{color:" + ctx.accent) in page, "word": "marina" in words,
             "on_word": re.search(r'\.gtu-zzpa",\{opacity:0\},\{opacity:1,duration:0\.2,ease:"power2\.out"\},1\.400\);', page) is not None,
             "faces": page.count("@font-face{font-family:'GTUH'"), "parsed": parsed,
             "reset": 0 <= page.find("*{margin:0;padding:0;box-sizing:border-box}") < page.find(".gtu-zzpa{")}
print("RESULT " + json.dumps(R))
'''
try:
    clip = os.path.join(TMP, "clip.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-t", "3.2", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264",
                    "-preset", "ultrafast", "-pix_fmt", "yuv420p", clip], check=True, timeout=120)
    os.makedirs(os.path.join(TMP, "pkg"))
    open(os.path.join(TMP, "pkg", "zz_probe_a.py"), "w", encoding="utf-8").write(PROBE_A % clip)
    for name, body in PROBES.items():
        open(os.path.join(TMP, "pkg", name), "w", encoding="utf-8").write(body)
    r = subprocess.run([sys.executable, "-c", CHILD, ROOT, TMP], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=ROOT, timeout=900, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    line = next((x for x in r.stdout.splitlines() if x.startswith("RESULT ")), None)
    if not line:
        ok(False, f"the probe run gave no result (exit {r.returncode}): {(r.stderr or r.stdout).strip()[-900:]}")
        R = None
    else:
        R = json.loads(line[7:])
    if R:
        probes = [t for t in R["templates"] if "zzprobe" in t]
        ok(probes == ["gta_ui_zzprobe_a", "gta_ui_zzprobe_b", "gta_ui_zzprobe_badline"] and all(R["on_motion"].values())
           and [t for t in R["templates"] if "zzprobe" not in t] == [f.__name__ for f in GU.TEMPLATES],
           f"a new file in the package is picked up with no other edit: its template is a plain function on studio.motion ({probes}; "
           f"the shipped ones beside them, unchanged)")
        ok(all(R["theme_is"].values()) and R["css_count"] == {".gtu-zzpa{": 1, ".gtu-zzpb{": 1, ".gtu-hon{": 1},
           f"  its THEME is the shared sheet, its CSS joins it once ({R['css_count']})")
        ok(R["ported"] == "shorts/00-probe/index.html", f"  the header line names its source path ({R['ported']})")
        f_ = R["failed"]
        ok(set(f_) == {"zz_probe_bad", "zz_probe_top"} and "RuntimeError: a probe that breaks on purpose" in f_.get("zz_probe_bad", "")
           and "studio.motion at its top" in f_.get("zz_probe_top", ""),
           f"  a broken module and one importing studio.motion at its top are not loaded, and say why ({sorted(f_)})")
        ok(not R["top_on_motion"] and not R["top_ran"] and not R["helper_ran"],
           "  (the one importing studio.motion never runs; a _helper file is never loaded)")
        w_ = R["warn"]
        ok(len(w_) == 4 and any("is already studio.gtaui.zz_probe_a's" in x for x in w_) and any("single brace" in x for x in w_)
           and any("one of its own templates" in x for x in w_) and any("gta_ui_zzprobe_sig: not a template" in x for x in w_)
           and R["a_is_first"] == "studio.gtaui.zz_probe_a",
           f"  a name clash, a single-brace line, a line for another's template, a non-template: left out and said ({len(w_)})")
        pl = R["planner"]
        ok(all(v["a"] == 1 and v["single"] == 1 and v["fmt"] is True and v["in_list"] and v["tpl"] for v in pl.values()),
           "  its planner line: once in each of the 8 GTA planners, in the BORROWED DEVICES list, single braces after str.format(), "
           "usable (plan_gemini._style_tpl)")
        ok(all(v["b"] == (1 if sid == "gta_guide" else 0) for sid, v in pl.items()) and all(v["badline"] == 0 for v in pl.values())
           and R["deepdive"] == 0,
           "  BORROW_FOR keeps a line to the styles it names (gta_guide only); a bad line reaches no planner; a non-GTA style gets none")
        b_ = R["borrow"]
        ok(b_ == {"n": 1, "pa": 1, "faces": 4, "host_last": True, "ours_first": True},
           f"hf_build borrows the sheet ONCE for two devices: in the host's accent ({R['accent']}), our fonts once, before the host's "
           f"own CSS ({b_})")
        d_ = R["demo"]
        ok(d_["page"] and d_["el"] and d_["chip"] and d_["css_once"] and d_["accent"] and d_["faces"] == 4,
           "demo() reels a module's turn on the host's page: its element + the honesty chip, the sheet once in the host's accent")
        ok(d_["word"] and d_["on_word"], "  the turn's words go to the reel's words.json and its step lands ON its word (1.400 s)")
        ok(d_["reset"], "  the reel's sheet starts with the page reset a member's page has (box-sizing: border-box - 2026-11-23 review: "
                        "without it the objective's chip sat inside its panel on the demo only)")
        ok(d_["parsed"] is not False, f"  the reel's timeline parses (node){' - no node on this PC' if d_['parsed'] is None else ''}")
except Exception as e:                                                # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the probe run: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

# ====================================================================================== 2. the kit
print("2. the kit (studio/gtaui/__init__.py):")
ok((U.ported(GU) or "").startswith("components/ + shorts/") and U.ported(ok) is None,
   f"the header line: the home module starts with it ({U.ported(GU)!r}); a docstring without it -> None")
ok(U.HEADER.format(path="x/y", changes="z").startswith("Ported from gta-components x/y (https://github.com/echris6/gta-components, "
                                                        "commit 81181fd, MIT, Copyright (c) 2026 Chris (everestchris) - full notice in "
                                                        "THIRD_PARTY_NOTICES.md). Changes: z."),
   "  the header line's text = the spec's")
ok(U.font_file(U.HUD, 600) == "BarlowCondensed-SemiBold.ttf" and U.font_file(U.HUD, 700) == "BarlowCondensed-Bold.ttf"
   and U.font_file(U.HUD, 750) == "BarlowCondensed-ExtraBold.ttf" and U.font_file(U.HUD, 900) == "BarlowCondensed-Black.ttf"
   and U.font_file(U.BANNER, 800) == "ArchivoExpanded-Black.ttf" and U.font_file(U.BANNER, 700) == "ArchivoExpanded-Bold.ttf"
   and U.font_file(U.BODY, 300) == "Inter.ttf" and U.font_file(U.HUD, "x") == "BarlowCondensed-ExtraBold.ttf",
   "the faces: Barlow Condensed 600-900 (HUD), Archivo Expanded 700 / 900 (banners), Inter (body); the nearest weight, heavier on a tie")
try:
    from PIL import ImageFont
    ref = ImageFont.truetype(os.path.join(ROOT, "library", "fonts", "ArchivoExpanded-Black.ttf"), 200).getlength("WASTED") / 2
except Exception:                                                     # noqa: BLE001
    ref = None
w_banner = U.text_w("WASTED", 100, U.BANNER, 900)
ok(ref is not None and abs(w_banner - ref) < 0.6 and abs(U.text_w("AB", 100, U.HUD, 800, ls=0.1) - U.text_w("AB", 100, U.HUD, 800) - 20) < 0.01,
   f"text_w: PIL's own width ({w_banner:.1f} px for WASTED at 100 px), letter-spacing after every letter (Chrome's way)")
ok(U.text_w("WASTED", 100, U.BODY, 800) > U.text_w("WASTED", 100, U.BODY, 400) > 0,
   "  Inter (a variable font) is measured at its weight (800 wider than 400)")
acc, plain = U.text_w("Misión cumplida", 60, U.HUD, 800), U.text_w("Mision cumplida", 60, U.HUD, 800)
ar = U.text_w("المهمة اكتملت", 60, U.HUD, 800)
ok(acc > 0 and abs(acc - plain) / plain < 0.05 and math.isfinite(ar) and ar > 0,
   f"  an accented line ({acc:.0f} px) and an Arabic one ({ar:.0f} px: the face has no Arabic - each letter counted "
   f"{U.MISSING_EM} em, Chrome draws it in a fallback font)")
ok(U.text_w(None, 50) == 0.0 and U.text_w("A", float("nan")) > 0 and U.text_w("A", "x") > 0, "  a bad value never raises (an estimate)")
f1 = U.fit("MISSION PASSED", 1600, 200, face=U.BANNER, weight=900)
f2 = U.fit("MISSION PASSED - THE WHOLE HEIST, START TO END", 1600, 200, face=U.BANNER, weight=900)
ok(0 < f1 <= 200 and U.text_w("MISSION PASSED", f1, U.BANNER, 900) <= 1600 and (f1 == 200 or U.text_w("MISSION PASSED", f1 + 1, U.BANNER, 900) > 1600)
   and f2 < f1 and U.fit("X" * 200, 100, 100, min_px=40) == 40 and U.fit("GO", 1600, 90) == 90
   and U.fit("A", "x", 10) == 0 and U.fit("A", 100, float("nan")) == 0 and U.fit("A", float("inf"), 10) == 0,
   f"fit: the largest whole size that fits the box ({f1} px; a longer line {f2} px), never below its floor, never above px")
ok(U.rtl("المهمة") and U.rtl("2026 مهمة") and U.rtl("משימה") and not U.rtl("Misión") and not U.rtl("") and not U.rtl("123"),
   "rtl: Arabic / Hebrew (its first strong letter) read right to left, a Latin / accented line and digits do not")
c0, c1, c2 = U.chip(), U.chip("<b>x</b>", cls="mid", style="left:96px"), U.chip("ليست لعبة حقيقية")
ok(U.HONEST == "RECREATION · NOT REAL GAMEPLAY" and U.HONEST in c0 and 'class="gtu-hon"' in c0 and "&lt;B&gt;X&lt;/B&gt;" in c1
   and 'class="gtu-hon mid" style="left:96px"' in c1 and 'dir="rtl"' in c2 and 'dir="rtl"' not in c0,
   "the honesty chip: RECREATION · NOT REAL GAMEPLAY by default, the planner's words escaped, a right-to-left label dir=rtl")
ok(U.rand("eid", 3) == U.rand("eid", 3) and 0 <= U.rand("eid", 3) < 1 and U.rand("eid", 3) != U.rand("eid", 4),
   "rand: seeded (the same on every render), in [0, 1), another key another value")
PAY = "1 a</script><!--<script>\u2028\u2029 « À » \"q\" \\ </SCRIPT >"
lit = U.js(PAY)
ok(not re.search(r"</|<!--", lit) and "\u2028" not in lit and "\u2029" not in lit and json.loads(lit) == PAY
   and U.js({"k": [PAY, 1.5]}) == U.script(json.dumps({"k": [PAY, 1.5]})) and U.js("#gtut1 .gtu-tier-scrim") == '"#gtut1 .gtu-tier-scrim"',
   "js(): json.dumps made safe inside the page's inline <script> - no '</', no '<!--', no raw U+2028 / U+2029, the same value back "
   "(JSON); a plain selector unchanged")
TLX = 'tl.set("#e1",{a:"x</script>y",b:"<!--"},1.000);tl.to("#e1",{c:"\u2028"},2.000);'
safe = U.script(TLX)
ok(not re.search(r"</|<!--", safe) and "\u2028" not in safe and U.script('tl.set("#e1",{opacity:0},1.000);') == 'tl.set("#e1",{opacity:0},1.000);',
   "script(): a timeline text with '</' / '<!--' / U+2028 inside its strings made safe the same way; an ordinary one unchanged")
try:
    ev = subprocess.run(["node", "-e", "const s=require('fs').readFileSync(0,'utf8');const v=[];const tl={set:(q,o)=>v.push(o),to:(q,o)=>v.push(o)};"
                         "eval(s.split('@@')[1]);process.stdout.write(JSON.stringify([eval(s.split('@@')[0]),v]))"],
                        input=lit + "@@" + safe, capture_output=True, text=True, encoding="utf-8", timeout=60)
    back = json.loads(ev.stdout) if ev.returncode == 0 else None
except (OSError, subprocess.TimeoutExpired, ValueError):
    back = None
ok(back is not None and back[0] == PAY and back[1] == [{"a": "x</script>y", "b": "<!--"}, {"c": "\u2028"}],
   "  in JavaScript (node): the js() literal is the very text, and script()'s timeline sets the very values"
   + ("" if back is not None else " - node not found or it failed"))

# ====================================================================================== 3. THIRD_PARTY_NOTICES.md
print("3. THIRD_PARTY_NOTICES.md:")
T = read("THIRD_PARTY_NOTICES.md")
a = T.find("## echris6/gta-components (MIT)")
sec = T[a:T.find("\n## ", a + 5)] if a >= 0 else ""
ok(bool(sec) and "https://github.com/echris6/gta-components" in sec and "81181fd" in sec and "GitHub API only" in sec
   and "never cloned, downloaded or run" in sec, "it has the section ## echris6/gta-components (MIT): the source, the commit, read "
                                                 "through the GitHub API only")
ok(all(p in sec for p in ("What we ported", "What we changed", "What we did NOT take")) and all(
   x in sec for x in ("media/", "motion.js", "transitions.dev", "look.js", "showcase/", "shared/fonts", "Three.js")),
   "  what we ported / changed / did NOT take (media/, motion.js and its tokens, the look kit, showcase/, their fonts, Three.js)")
sec1 = " ".join(sec.split())
ok("What we kept: many of the source's CSS values and GSAP eases and timings" in sec1
   and "`gta_ui_tier` keeps the tier list's tween timings and eases one for one" in sec1 and "our own eases" not in sec1,
   "  what we KEPT, said exactly (2026-11-23 review): many of the source's CSS values, eases and timings - the tier list's tween "
   "timings one for one - never 'our own eases and timings'")
ok(all("our own CSS" not in read(p) for p in ("studio/motion_gtaui.py", "studio/gtaui/result.py", "studio/gtaui/reply.py"))
   and "adapted from gta-components' CSS" in GU.THEME["css"].split("*/")[0],
   "  the CSS comments on the pages say it is adapted from gta-components' CSS (never 'our own CSS')")
m = re.search(r"Their LICENSE, verbatim[^\n]*\n\n```\n(.*?)```\n", sec, re.S)
ok(m is not None and blob(m.group(1).encode("utf-8")) == UP_LICENSE,
   f"  their LICENSE verbatim: the very blob GitHub holds at 81181fd ({UP_LICENSE[:7]})")
ok("NOASSERTION" in sec and "shared/fonts are SIL OFL 1.1" in sec, "  the line saying why GitHub shows NOASSERTION (the fonts sentence)")
listed = re.findall(r"`([^`\s]+/[^`\s]+)`", T[T.find("## Other third-party parts"):])
globbed = [x for x in listed if "*" in x]
ok("studio/talkfx/LICENSES-third-party.md" in listed and all(os.path.exists(os.path.join(ROOT, x)) for x in listed if x not in globbed)
   and all(glob.glob(os.path.join(ROOT, x)) for x in globbed),
   f"the house precedent (studio/talkfx/LICENSES-third-party.md) and every notice file it lists exist ({len(listed)})")
blk = sec[sec.find("- What we ported"):sec.find("- What we changed")]
rows = re.findall(r"^  - `?(gta_ui_[a-z0-9_]+)`? *<-", blk, re.M)
have = {f.__name__ for f in GU.TEMPLATES}
ok(set(rows) == have, f"  'What we ported' lists every template that shipped, and only those (listed {sorted(rows) or 'none yet'}, "
                      f"shipped {sorted(have) or 'none yet'})")
for f in GU.TEMPLATES:
    ok(U.ported(f) is not None, f"  {f.__name__}: its docstring starts with the header line ({U.ported(f)})")

# ====================================================================================== 4. the LICENSE sentence
print("4. the LICENSE sentence:")
L = read("LICENSE")
ok(L.count(SENTENCE) == 1 and 0 <= L.find(SENTENCE) < L.find("1. WHO MAY USE IT") and os.path.isfile(os.path.join(ROOT, "THIRD_PARTY_NOTICES.md")),
   "LICENSE says it once, in its opening paragraph: \"Third-party parts keep their own licences: see THIRD_PARTY_NOTICES.md\"")

# ====================================================================================== 5. the fonts
print("5. the fonts:")
for f, sha in FONTS.items():
    p = os.path.join(ROOT, "library", "fonts", f)
    data = open(p, "rb").read() if os.path.isfile(p) else b""
    if f.endswith(".txt"):
        data = data.replace(b"\r\n", b"\n")                          # (a Windows checkout's line ends)
    ok(blob(data) == sha, f"library/fonts/{f}: the upstream file byte for byte ({sha[:7]})")
lic = read("library/fonts/LICENSES.md")
ok(all(x in lic for x in ("BarlowCondensed-SemiBold.ttf", "BarlowCondensed-ExtraBold.ttf", "BarlowCondensed-Black.ttf", "OFL-BarlowCondensed.txt",
                          "ArchivoExpanded-Bold.ttf", "ArchivoExpanded-Black.ttf", "OFL-Archivo.txt", "Omnibus-Type/Archivo")),
   "library/fonts/LICENSES.md: a line for Barlow Condensed 600 / 800 / 900 and one for Archivo Expanded (their OFL.txt, the source)")
ok(any("Archivo-400.ttf" in x and "Archivo-900i.ttf" in x and "Open Font License" in x for x in lic.splitlines()),
   "  and one for the plain Archivo files we already ship (the register named only Archivo Black)")
ok({f for _n, f, _w in U.FACES} == {"BarlowCondensed-SemiBold.ttf", "BarlowCondensed-Bold.ttf", "BarlowCondensed-ExtraBold.ttf",
                                    "BarlowCondensed-Black.ttf", "ArchivoExpanded-Bold.ttf", "ArchivoExpanded-Black.ttf", "Inter.ttf"},
   "the shared faces sit on those files (+ our Barlow Condensed Bold and Inter)")

# ====================================================================================== 6. the integration of batch 1
print("6. the integration of batch 1:")
from studio import plan_agents as PA, shortstyles as SS                              # noqa: E402
SHIPPED = {"gta_ui_objective", "gta_ui_result", "gta_ui_endscreen", "gta_ui_tier", "gta_ui_reply", "gta_ui_dive"}
ok({f.__name__ for f in GU.TEMPLATES} == SHIPPED, f"the six templates of batch 1 are loaded ({sorted(f.__name__ for f in GU.TEMPLATES)})")
gathered = dict(GU.PLANNER)
OFF = set()                                                          # (every device on: the end screen since 2026-11-26)
offered = dict(S._gta_ui()[0])
ok(sorted(gathered) == sorted(SHIPPED - {"gta_ui_reply"}) and len(GU.PLANNER) == len(gathered)
   and GU.BORROW_FOR == {"gta_ui_endscreen": tuple(x for x in S.GTA_STYLES if x != "gta_briefing")}
   and sorted(offered) == sorted(set(gathered) - OFF) and all(offered[n] == gathered[n] for n in offered),
   f"a planner line gathered for each one but the reply (hand plans only), for all 8 GTA styles ({sorted(gathered)}) - the end "
   f"screen's for 7 (its BORROW_FOR: not Glass Briefing, whose own rule is no end card) - each one offered, the end screen too "
   f"(on since its rebuild: {sorted(offered)})")
ok(getattr(M.gta_ui_reply, "hand_only", False) and not getattr(M.gta_ui_reply, "PLANNER", None),
   "  the reply: hand plans only (a real comment the member gives - never a planner's words)")
for sid in S.GTA_STYLES:
    st = S.get(sid)
    pl = (st or {}).get("planner") or ""
    blk = pl[pl.find("BORROWED DEVICES"):]
    try:
        txt = PG._braces(pl).format()
    except (KeyError, IndexError, ValueError):
        txt = ""
    its = [n for n in offered if sid in GU.BORROW_FOR.get(n, S.GTA_STYLES)]   # (the end screen: not Glass Briefing - its own rule)
    ok(all(pl.count(f'"type":"{n}"') == 1 and 0 <= blk.find(f'"type":"{n}"') < blk.find("- HELD OVERLAYS") for n in its)
       and all(txt.count('{"type":"%s"' % n) == 1 and '{{"type":"%s"' % n not in txt and PG._style_tpl(st, n) for n in its)
       and "gta_ui_reply" not in pl and ("gta_ui_endscreen" in its) == (sid != "gta_briefing")
       and ("gta_ui_endscreen" in its or ("gta_ui_endscreen" not in pl and not PG._style_tpl(st, "gta_ui_endscreen"))),
       f"  {sid}: each line once, inside BORROWED DEVICES, single braces after str.format(), usable; no reply line"
       + ("; the end screen's too" if "gta_ui_endscreen" in its else "; no end screen (its own rule: no end card)"))
from studio.gtaui import endscreen as ES                                             # noqa: E402
# its EVERY line, as studio/motion_gtaui.py gathers it
ES_EVERY = [("gta_ui_endscreen", "  " + ES.EVERY_LINE.strip())]
ok(ES.ENDSCREEN_ON is True and ES.PLANNER == ES.PLANNER_LINE and ES.EVERY == ES.EVERY_LINE and "gta_ui_endscreen" in gathered
   and offered.get("gta_ui_endscreen") == gathered["gta_ui_endscreen"] and list(GU.EVERY) == ES_EVERY
   and PG.house_devices() == ES_EVERY and ES.off() is None and M.gta_ui_endscreen.off is ES.off
   and PG.switched_off("gta_ui_endscreen") is None,
   "the end screen is ON (studio/gtaui/endscreen.py ENDSCREEN_ON = True since its rebuild, 2026-11-26): its PLANNER line offered "
   "to the GTA planners (styles._gta_ui), plan_gemini.house_devices() = [its EVERY line] for every other style, its template "
   "not marked off")
ok(not [n for n in SHIPPED - OFF if PG.switched_off(n)] and PG.switched_off("gh_stamp") is None and PG.switched_off(None) is None,
   "  every device is on, the end screen too (plan_gemini.switched_off: None)")
# the switch is read at call time: forced off in-process, the planners offer it no more at once - set back on, at once again
try:
    ES.ENDSCREEN_ON = False
    hd_off, gh_off = PG.house_devices(), (S.get("gamehype") or {}).get("planner") or ""
    dc_off, why_off = PG.style_notes(S.get("documentary")), ES.off()
finally:
    ES.ENDSCREEN_ON = True
hd_on, gh_on, dc_on = PG.house_devices(), (S.get("gamehype") or {}).get("planner") or "", PG.style_notes(S.get("documentary"))
b_on = gh_on[gh_on.find("BORROWED DEVICES"):]
ok(hd_off == [] and "gta_ui_endscreen" not in gh_off and "gta_ui_endscreen" not in dc_off and why_off == ES.OFF_WHY,
   "  forced off in-process (ENDSCREEN_ON = False): plan_gemini.house_devices() = [], gone from Game Hype's planner and "
   "Documentary's notes at once - the planners read the switch at call time")
ok([n for n, _l in hd_on] == ["gta_ui_endscreen"] and gh_on.count('"type":"gta_ui_endscreen"') == 1
   and 0 <= b_on.find('"type":"gta_ui_endscreen"') < b_on.find("- HELD OVERLAYS") and dc_on.count('"type":"gta_ui_endscreen"') == 1
   and ES.off() is None,
   "  set back on: plan_gemini.house_devices() holds it, Game Hype's planner has its line once inside BORROWED DEVICES, "
   "Documentary's notes end with it again")
bad, n_all, with_es = [], 0, []
EVERY_HEAD = "\n- EVERY STYLE ALSO HAS"   # (plan_gemini._house_note's block)
for st in S.available():
    n_all += 1
    notes, own = PG.style_notes(st), st.get("planner") or ""
    try:
        txt = PG._braces(notes).format()
    except (KeyError, IndexError, ValueError) as e:
        bad.append(f"{st['id']} ({type(e).__name__})")
        continue
    gta, no_end = st["id"] in S.GTA_STYLES, PG.own_no_end(st)
    others = [n for n in SHIPPED - {"gta_ui_endscreen"} if n in notes] if not gta else []
    want = bool(own.strip()) and not gta and not no_end and "gta_ui_endscreen" not in own
    blk_ = notes[notes.rfind(EVERY_HEAD):] if EVERY_HEAD in notes else ""
    if want:   # (the block once, after its notes as written)
        with_es.append(st["id"])
        if not (notes.count(EVERY_HEAD) == own.count(EVERY_HEAD) + 1 and blk_.count('"type":"gta_ui_endscreen"') == 1
                and notes.count('"type":"gta_ui_endscreen"') == 1 and txt.count('{"type":"gta_ui_endscreen"') == 1
                and '{{"type":"gta_ui_endscreen"' not in txt and PG._style_tpl(st, "gta_ui_endscreen")
                and (st.get("user") or notes == own.rstrip("\n") + blk_)):
            bad.append(st["id"])
    elif (notes.count(EVERY_HEAD) != own.count(EVERY_HEAD) or (not st.get("user") and notes != own)
          or (no_end and ("gta_ui_endscreen" in notes or PG._style_tpl(st, "gta_ui_endscreen")))):
        bad.append(st["id"])
    if others:
        bad.append(f"{st['id']} ({', '.join(others)} outside GTA)")
if len(with_es) < 10:
    bad.append(f"only {len(with_es)} styles with the end screen")
ok(n_all >= 20 and not bad, f"every other style's notes (as the planners get them: plan_gemini.style_notes) end with the end "
                            f"screen once (EVERY STYLE ALSO HAS, after a catalog style's notes as written; str.format() survives), "
                            f"none in Teal Dossier ({n_all} styles, {len(with_es)} with it{': ' + ', '.join(bad) if bad else ''})")
dd = S.get("deepdive") or {}
wt = S.get("wartech") or {}
ok("gta_ui_" not in (dd.get("planner") or "") and "gta_ui_endscreen" not in PA.style_templates(dd) and "gta_ui_endscreen" not in PA.style_templates(wt),
   "  a non-GTA style's own planner text stays as written; the end screen is never one of its own counted templates (the graphics "
   "quotas, the no-template warning: plan_agents.style_templates)")
wtx = PG._braces(PG.style_notes(wt)).format() if wt else ""
ok(bool(wt) and re.search(r"[{}]", re.sub(r"\{\{|\}\}", "", wt.get("planner") or ""))
   and wtx.count('{"type":"gta_ui_endscreen"') == 1 and PG.style_notes(wt).count('{"type":"gta_ui_endscreen"') == 1
   and '{{"type":"gta_ui_endscreen"' not in PG.style_notes(wt) + wtx,
   "  a README style in single braces (War Tech): its notes end with the end screen in single braces too, and survive str.format()")
# the styles' own no-end-card rule (plan_gemini.own_no_end): Glass Briefing's notes ("no end card"), Teal Dossier's "end_screen":
# False, a member style whose notes say so - the end screen is never offered there and never kept, switched on too
ES_FOR = tuple(x for x in S.GTA_STYLES if x != "gta_briefing")
ne_td = S.get("teal_dossier") or {}
ok(GU.BORROW_FOR.get("gta_ui_endscreen") == ES_FOR and set(ES_FOR) == {x for x in S.GTA_STYLES if not PG.own_no_end(S.get(x))}
   and PG.END_SCREEN == "gta_ui_endscreen" and PG.own_no_end(ne_td) and ne_td.get("end_screen") is False
   and not PG.NO_END.search(ne_td.get("planner") or "") and not PG.own_no_end(S.get("documentary")) and not PG.own_no_end(None),
   f"the end screen's BORROW_FOR = the {len(ES_FOR)} GTA styles plan_gemini.own_no_end lets have it (the list cannot drift): not "
   f"Glass Briefing, whose own notes say 'no end card'; Teal Dossier's own rule is its \"end_screen\": False (its planner text as "
   f"written), Documentary has none")
NE_MEM = {"id": "zz_member_noend", "name": "ZZ No End", "user": True, "theme": "documentary", "plan": {},
          "planner": "STYLE: ZZ NO END\n- Shots 4-8 s of exactly what each line names. The end: the last line's footage, "
                     "no end screen.\n"}
ne_said, ne_got = {}, {}
try:
    ES.ENDSCREEN_ON = True                                           # (as shipped - and on again below, whatever happens)
    ne_st = {"td": S.get("teal_dossier") or {}, "gb": S.get("gta_briefing") or {}, "mem": NE_MEM,
             "dc": S.get("documentary") or {}, "gh": S.get("gamehype") or {}}
    ne_notes = {nk: PG.style_notes(nst) for nk, nst in ne_st.items()}
    ne_tpl = {nk: PG._style_tpl(nst, "gta_ui_endscreen") for nk, nst in ne_st.items()}
    with contextlib.redirect_stdout(io.StringIO()):
        for nk, nst in ne_st.items():
            for hand in (False, True):
                ne_said[(nk, hand)] = nsaid = []
                ne_got[(nk, hand)] = PG.check_template({"type": "gta_ui_endscreen", "on_cut": True}, nst, 600.0,
                                                       lambda kind, m, nsaid=nsaid: nsaid.append((kind, m)), hand_ok=hand)
finally:
    ES.ENDSCREEN_ON = True
ne_dcx = PG._braces(ne_notes["dc"]).format() if ne_notes["dc"] else ""
ok(bool(ne_st["td"]) and bool(ne_st["gb"]) and all("gta_ui_endscreen" not in ne_notes[nk] for nk in ("td", "gb", "mem"))
   and "gta_ui_endscreen" not in (ne_st["gb"].get("planner") or "") and not any(ne_tpl[nk] for nk in ("td", "gb", "mem")),
   "  on (as shipped): Teal Dossier's notes, Glass Briefing's planner (nothing in its BORROWED DEVICES) and notes, a member "
   "style whose notes say 'no end screen' - no end-screen line in any of them, plan_gemini._style_tpl takes it in none")
ok(ne_notes["dc"].count("EVERY STYLE ALSO HAS") == 1 and ne_notes["dc"].count('"type":"gta_ui_endscreen"') == 1
   and ne_dcx.count('{"type":"gta_ui_endscreen"') == 1 and '{{"type":"gta_ui_endscreen"' not in ne_dcx and ne_tpl["dc"]
   and (ne_st["gh"].get("planner") or "").count('"type":"gta_ui_endscreen"') == 1
   and ne_notes["gh"].count('"type":"gta_ui_endscreen"') == 1 and ne_tpl["gh"],
   "  ...while Documentary's notes end with the EVERY STYLE ALSO HAS block once (str.format() surviving) and Game Hype's planner "
   "has its line once (BORROWED DEVICES) - both take it")
ne_plain = "shot at 600.0 s: gta_ui_endscreen dropped - this style ends without an end card (its own rule)"
ne_drop = [x for x in ne_got if x[0] in ("td", "gb", "mem")]
ne_keep = [x for x in ne_got if x[0] in ("dc", "gh")]
ok(len(ne_drop) == 6 and all(ne_got[x] == (None, None) and ne_said[x] == [("endscreen", ne_plain)] for x in ne_drop),
   f"  plan_gemini.check_template drops it on Teal Dossier, Glass Briefing and that member style - an automatic plan and a hand "
   f"edit (hand_ok) alike - each with one plain line ({ne_plain[17:]})")
ok(len(ne_keep) == 4 and all((ne_got[x][0] or {}).get("type") == "gta_ui_endscreen"
                             and not [m for kd, m in ne_said[x] if kd == "endscreen"] for x in ne_keep),
   "  ...and keeps it on Documentary and Game Hype (no rule of their own against an end card)")
ok(ES.ENDSCREEN_ON is True and [n for n, _l in PG.house_devices()] == ["gta_ui_endscreen"]
   and "gta_ui_endscreen" in PG.style_notes(S.get("documentary"))
   and "gta_ui_endscreen" in ((S.get("gamehype") or {}).get("planner") or ""),
   "  still on, as shipped: offered to Documentary and Game Hype")
got, msgs = {}, []
mem = {"id": "zz_member_probe", "name": "ZZ Member", "user": True, "theme": "documentary", "plan": {},
       "planner": "STYLE: ZZ MEMBER\n- Shots 4-8 s of exactly what each line names. A gta_ui_endscreen on the last shot.\n"}
# on, as shipped: kept on every one of them (below: refused on every one, forced off)
CT_ = (("catalog", S.get("documentary")), ("GTA", S.get("gamehype")), ("member naming it", mem))
note_, kept_on = (lambda kind, m: msgs.append((kind, m))), {}
with contextlib.redirect_stdout(io.StringIO()):
    for k, st_ in CT_:
        for hand in (False, True):
            kept_on[(k, hand)] = PG.check_template({"type": "gta_ui_endscreen", "on_cut": True}, st_, 600.0, note_, hand_ok=hand)[0]
ok(len(kept_on) == 6 and all((v or {}).get("type") == "gta_ui_endscreen" for v in kept_on.values())
   and not [m for kd, m in msgs if kd in ("off", "endscreen", "template")],
   "plan_gemini.check_template keeps it - a catalog, a GTA and a member style that names it, an automatic plan and a hand edit "
   "(hand_ok) alike")
msgs.clear()
# forced off in-process (on again below, as shipped)
ES.ENDSCREEN_ON = False
with contextlib.redirect_stdout(io.StringIO()):
    for k, st_ in CT_:
        for hand in (False, True):
            got[(k, hand)] = PG.check_template({"type": "gta_ui_endscreen", "on_cut": True}, st_, 600.0,
                                               lambda kind, m: msgs.append((kind, m)), hand_ok=hand)
    got[("at_word", False)] = PG.check_template({"type": "gta_ui_endscreen", "at_word": "subscribe"}, S.get("documentary"), 600.0,
                                                lambda kind, m: msgs.append((kind, m)))
# on again, as shipped
ES.ENDSCREEN_ON = True
plain = f"shot at 600.0 s: gta_ui_endscreen dropped - {ES.OFF_WHY}"
ok(all(v == (None, None) for v in got.values()) and len(msgs) == len(got) and all(m == ("off", plain) for m in msgs),
   f"  forced off (ENDSCREEN_ON = False): plan_gemini.check_template refuses it on any plan shot - a catalog, a GTA and a member "
   f"style that names it, an automatic plan and a hand edit (hand_ok) alike, its at_word form too - each with one plain line "
   f"({len(msgs)} of {len(got)}: {plain[:70]}...)")
want = {"objective": "studio.gtaui.objective", "result": "studio.gtaui.result", "tier": "studio.gtaui.tier", "reply": "studio.gtaui.reply"}
reg = {k: SS.DEVICES.get(k) for k in want}
ok(all(callable(v) and getattr(v, "_sd_wrapped", False) and v.__name__ == sys.modules[want[k]].SHORTS[k].__name__ for k, v in reg.items())
   and getattr(reg["reply"], "hand_only", False) and not any(re.search(r"end.?screen|dive|globe|earth", k_, re.I) for k_ in SS.DEVICES),
   f"the Shorts devices objective, result, tier, reply are registered (wrapped with the hard kills like every device, the reply's "
   f"hand_only kept) - none for the end screen or the dive (16:9 only)")
ok(all(re.search(r'\{"type": "%s"' % k, SS.__doc__ or "") for k in want) and "HAND PLANS ONLY" in (SS.__doc__ or ""),
   "  their keys and a shorts.json example each in the studio/shortstyles.py docstring (the reply: hand plans only)")
from app import jobs as J                                                          # noqa: E402
from studio.gtaui import dive as DV                                                # noqa: E402
TMPJ = tempfile.mkdtemp(prefix="gtaui_credits_")
was = J.PROJ
try:
    J.PROJ = TMPJ
    for slug, shots in (("dive", [{"id": 1, "template": {"type": "gta_ui_dive", "game_name": "VICE CITY"}}, {"id": 2}]),
                        ("plain", [{"id": 1, "template": {"type": "gta_ui_objective", "text": "Go"}}])):
        os.makedirs(os.path.join(TMPJ, slug))
        json.dump({"shots": shots}, open(os.path.join(TMPJ, slug, "plan.json"), "w", encoding="utf-8"))
        json.dump({}, open(os.path.join(TMPJ, slug, "sources.json"), "w", encoding="utf-8"))
        J.credits({"slug": slug, "id": "x"})
    c1 = open(os.path.join(TMPJ, "dive", "CREDITS.md"), encoding="utf-8").read()
    c2 = open(os.path.join(TMPJ, "plain", "CREDITS.md"), encoding="utf-8").read()
    ok(f"- {DV.CREDIT}" in c1 and "satellite imagery" in c1 and "NASA" not in c2,
       "the dive's NASA / USGS imagery credit goes in the CREDITS.md of a video that uses it (and only there)")
finally:
    J.PROJ = was
    shutil.rmtree(TMPJ, ignore_errors=True)
lic = read("library/fonts/LICENSES.md")
mp = lic[lic.find("# Maps"):].split("\n\n")[0]
ok("gta_ui_dive" in mp and "Landsat WELD" in mp and "public domain" in mp, "  and its line in library/fonts/LICENSES.md (Maps)")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
ids = [x["id"] for x in wn]
e_ = [x for x in wn if "gta-ui" in x["id"]]
ffix = next((i for i, x in enumerate(wn) if str(x.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn))
tx = json.dumps(e_, ensure_ascii=False)
ok(len(e_) == 1 and ids[0] == "2026-11-16-v5" and 1 <= ids.index(e_[0]["id"]) < ffix and e_[0]["items"] and e_[0].get("try")
   and not any(x in tx for x in (".py", "gta_ui", "HyperFrames", "GSAP", "Three.js", "Chris", "everestchris", "echris6", "gta-components",
                                 "plan_gemini", "selftest")),
   "What's new: ONE entry below V5 and above the first Fix (newer releases sit above it), in plain words, no author name, a try line")
ok(not re.search(r"end.?screen|1 video, 1 subscribe|every style", tx, re.I),
   "  and no end screen in it (the end screen has its own entry, below)")
es_w = [x for x in wn if x["id"] == "2026-11-26-end-screen"]
etx = json.dumps(es_w, ensure_ascii=False)
ok(len(es_w) == 1 and 1 <= ids.index(es_w[0]["id"]) < ffix and es_w[0].get("date") == "2026-11-26"
   and not str(es_w[0].get("title", "")).startswith(("Fix:", "Fixes:", "V5")) and len(es_w[0].get("items") or []) >= 3
   and es_w[0].get("try") and all(w in etx for w in ("1 video, 1 subscribe", "WATCH THIS NEXT", "Glass Briefing", "Teal Dossier"))
   and not any(x in etx for x in (".py", "studio.", "/api/", "--", "gta_ui", "gta-components", "Chris", "everestchris", "echris6")),
   "What's new: the end screen's own entry (2026-11-26-end-screen, no gta-ui in its id) below V5 and above the first Fix, in plain "
   "words - YouTube's 1 video, 1 subscribe spots, WATCH THIS NEXT, every long-form style but Glass Briefing / Teal Dossier - and a "
   "try line")
sk = read(".claude/skills/gta6-farm/SKILL.md")
a_, b_ = sk.find("- **New GTA devices (2026-11-08)**"), sk.find("- **GTA UI devices (2026-11-22)**")
bul = sk[b_:sk.find("\n", b_)] if b_ >= 0 else ""
ok(0 <= a_ < b_ and sk.count("- **GTA UI devices (2026-11-22)**") == 1 and all(f"`{n}`" in bul for n in SHIPPED - OFF)
   and sk.count("gta_ui_endscreen") == 1 and "Glass Briefing / Teal Dossier" in bul and "GTA / game Shorts only" in bul,
   "the gta6-farm skill: one GTA UI devices bullet after its New GTA devices (2026-11-08) one, naming every device - the end "
   "screen too (not in Glass Briefing / Teal Dossier: their own no end card); its Shorts devices for GTA / game Shorts only")
yp = read(".claude/skills/youtube-post/SKILL.md")
s12 = next((ln for ln in yp.splitlines() if ln.lstrip().startswith("12. ")), "")
ok(s12 and '"1 video, 1 subscribe"' in s12 and "`gta_ui_endscreen`" in s12 and yp.count("gta_ui_endscreen") == 1
   and "no element moved or resized" in s12 and len(yp) < 19_900,
   f"the youtube-post skill's step 12 names the end screen: a plan with `gta_ui_endscreen` gets exactly the '1 video, 1 subscribe' "
   f"template, no element moved or resized ({len(yp):,} characters, under 19,900)")
ss = " ".join((SS.__doc__ or "").split())
ok("for GTA / game Shorts ONLY" in ss and "never tier" in ss and "RECREATION · NOT REAL GAMEPLAY by themselves" in ss,
   "the studio/shortstyles.py docstring: objective / result / tier / reply are for GTA / game Shorts only (the RECREATION chip), a "
   "ranking about anything else uses the other devices, never tier")

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
