"""Video Reaper PHASE 3 (2026-11-16, the reaper style-match gap's phase 3 - ON since 2026-11-27): about half of a GTA 6 channel's
graphics were a NEW animated diagram per sentence (maps with pins, gauges, phone screens, 3D street diagrams, figures, charts) and a
dark grid floor with labelled objects under a slowly orbiting camera - no reap could rebuild either. Now:
  - THE DIAGRAM DESIGNER (studio/diagram.py): a planner / graphics agent writes a small SCENE for a sentence (a few elements - pin,
    zone, road, street, building, figure, arrow, label, gauge, phone, chart, stat, card - their places, each on its word) and ONE
    generic template draws any such scene in the style's colours and fonts: the elements build in on their words under a light camera
    move; an element it does not know becomes a label (or is left out, said), a scene with nothing it can draw is skipped cleanly;
  - THE 3D GRID STAGE (studio/gridstage.py): a dark perspective grid floor with labelled pins / buildings / rings / routes / figures
    standing on it in the style's accent glow and a camera that orbits / dollies slowly - a plain canvas (the renderer's own browser,
    no download, no three.js) driven frame by frame from the timeline;
  - wired into a reaped style (studio/reapdesign.py): `python -m studio.reapdesign add <id> diagram|stage --as <id>_<what>` writes
    theme.py's DESIGNED block (a wrapper in the style's own palette + fonts, TEMPLATES, STYLE's planner lines with the scene schema and
    its examples) and the devices.json device; the planners and the graphics agents place it on a sentence like any template of the
    style; hf_build draws it, each element on its word (tplsync line_times); `app.reaper borrow --find` names it.
  ONE switch: studio/reapdesign.py UNLOCKED (shipped True since 2026-11-27, the owner's "switch everything on") or, while it is
  False, a tester's YTA_REAPER_P3_UNLOCK=1 (.env first, then the environment, as studio/cloud.py's lock). Off: `add` refuses, a
  DESIGNED block draws nothing and no planner is offered it, and everything else is byte for byte what it was. This run locks it at
  its top - every section was written with it locked and opens it where it tests it, a fresh process that tests the lock locks
  itself - and 1 pins the shipped True.

  .venv\\Scripts\\python.exe tools\\reaper_design_selftest.py                -> "ALL OK (N checks)" or "FAILED: x of N" + each failed check
  .venv\\Scripts\\python.exe tools\\reaper_design_selftest.py --write-golden -> writes the golden copies that are MISSING into
                                                                             tools/reaper_design_golden/ (never one that exists)
  RDS_KEEP=1  keeps the scratch projects (projects/_rds_*) and the temp folder
  RDS_BASE=<ref>  the code 10.0 compares the Reaper scenes' drawing with (default 72ee6b92: main when the 10.x fixes were designed)
  RDS_QUICK=1     10.0 draws the scenes' pairwise number / quote set, not every fixture x form (every other QA case either way)

Runs in a temp user_styles folder (YTA_USER_STYLES) with a MADE-UP reaped style (zz_design_test: a plum stage, pink + cyan neon, an
Anton display face) and ffmpeg test clips; the frames are HyperFrames snapshots with GSAP from library/vendor - no network.
 1. THE SWITCH: the shipped module is UNLOCKED (UNLOCKED = True, 2026-11-27); a fresh process with no tester switch is unlocked;
    one whose module is locked (UNLOCKED False - a future lock) stays locked: the tester's YTA_REAPER_P3_UNLOCK=1 (environment or
    .env) unlocks it, 0 does not; the module flag alone unlocks it
 2. SWITCH OFF = BYTE FOR BYTE - the golden copies were written with --write-golden from 8498f6c (main: V5 + R4, the code before
    phase 3), before any edit: `borrow --find`'s text, the planners' style block + template catalog, a real hf_build page of the
    reaped style and `app.reaper check` - each the same with the switch off; nothing of phase 3 is on studio.motion; a style that HAS a
    DESIGNED block (written while unlocked) with the switch off: its devices draw nothing (said), no planner is offered them, its
    old plan's page is the golden one and a plan naming one still builds
 3. the Diagram Designer: the scene's checks (unknown kinds, places off the frame, bad numbers, missing ends), every kind drawn in the
    style's colours + fonts, each element on its time (or its own pace), the camera's tweens fixed (fromTo only), the map backdrop with
    the member's map slot (+ credit) or a drawn one, an overlay on footage; REAL frames: the stage at first, the scene built at the end
 4. the 3D grid stage: its scene's checks, the canvas + labels on the page, its camera moves; REAL frames: the floor first, the objects
    rise in the accent, the camera moves the floor, the same time twice is the same frame
 5. wired (switch on): add / list / drop and every refusal; the wrapper (signature, palette, fonts, slot); STYLE's planner lines (the
    schema + examples, braces a planner prompt keeps); the planners' catalog, the graphics agents' block, check_template, the device
    class; a REAL hf_build of a plan with both devices (each item on its word); app.reaper check accepts the devices; `borrow --find`
    names the commands; switched off again: locked, as 2 says
 6. the docs: every kind and example documented, `python -m studio.reapdesign schema` / `status` (UNLOCKED as shipped; locked:
    LOCKED + the tester's switch), ONE What's new entry since the unlock (under the chat-first and Text FX ones, above the first Fix)
 7. the 2026-11-16 review, group 1 of 2 (each of its checks failed on caa264d): 7.1 the switch on - the live test's .env line, the
    unlock commit's UNLOCKED = True - keeps borrow --find's sheet its LAST line (tools/reaper_borrow_selftest.py reads it there);
    7.2 a locked borrow --find imports no drawing module and no netproxy (the switch's own .env reader = netproxy._get's rule);
    7.3 a scene that leaves an item out keeps every other element on its own word, and the build log says the times it used;
    7.4 the phone's title on one line below its notch, its rows inside their boxes in 2 lines at most - in a wide reaped face,
    measured in the renderer's own headless Chrome (puppeteer-core, `hyperframes browser path`); 7.5 texts cut at a whole word,
    pills / stats / gauges inside the frame under the camera, a pin's label never over its pin; 7.6 a plum reap's ground (grid
    floor, drawn map, buildings) in its own stage rule's plum + its accent's tint, never its peach; 7.7 a light reap draws light
    with every text readable, and a style's own second colour is kept (only a style with none gets one)
 8. the 2026-11-16 review, group 2 of 2 (each of its checks failed on 78cb5e1): 8.1 the graphics merge's "said in that shot" check
    reads a designed device's items (a stat, a gauge, a chart, a number in a label) - plan_gemini.unsaid_numbers through the
    template's _reap_shown, nothing while locked; 8.2 the 3D stage paints its floor's rings / routes before the objects standing on
    it (its own draw code run in node on a recording canvas); 8.3 a chart's values in the video's language (studio/vlang.py num);
    8.4 `add` keeps a TEXT one-off's sighting ('(v1_w2 63.8)', read as app.reaper check reads it) or says it named none; 8.5 a
    string where a list goes (rows, lines, labels) is split at its commas, a dict row gives its words, a chart whose values are no
    list is left out; 8.6 every label pill on one top layer after the elements, off the other elements (measured in headless Chrome)
 9. the branch's final check (2026-11-16; its gauge / chart checks failed on 05b2d58): a gauge's "text" (its reading) and a chart's
    "title" are never copied into its label - a gauge with only its reading shows it ONCE (headless Chrome), shown() and the
    graphics merge name it once, a chart's title once; a gauge WITH a label keeps it; every other kind takes its text / title as before
10. the Diagram Designer + 3D grid stage's release fixes (2026-11-26). 10.0 the guard: studio/diagram.py is shared - the Reaper
    scenes (ON for members) draw through its draw_layer -, so every scenes QA case (studio/scenes.py qa_build: number / quote in
    every form, place, list, timeline, versus, explain, timing) is drawn by this checkout's diagram.py and by the base's (RDS_BASE,
    default 72ee6b92: its source from git, this checkout's path as its __file__) and must be byte for byte the same - html, script,
    times, refusals, pictures; the helpers scenes.py calls (finish_look, ctx_look, box, text_px, pill_w, _num_parts, _fmt_end, esc,
    rgba, face_file, _num) answer the same; no git or no such ref is a FAIL. Bump RDS_BASE's default ONLY in a commit that changes
    draw_layer on purpose. Neither run draws a Text FX case or the font hook scene (the stack review, 2026-11-26): Text FX (ON since
    2026-11-27) draws through draw_layer's title_fx, which the base has not (scenes.reaper_scene: only with a hook)
    10.1a the style's own stage (fix 1 a): studio/reapdesign.py own_stage names how a reaped style draws its stage - the template
    devices.json's "helpers" names, else one of its TEMPLATES (its <what> a stage name, drawn by (ctx, t0, dur) alone), else its
    stage rule + one empty child per layer its CSS lays in it, else None; the designed device's wrapper draws it first, under the
    device (track 11 or lower), and the diagram lays a clear stage on it (no grid, no vignette); map / grid / footage keep their
    own ground; a stage that raises is rolled back and said; a REAL frame: the nebula's plum-magenta where the studio's ground has
    none
    10.1b the 3D grid stage on it (fix 1 b): grid_stage's own_stage (its wrapper passes it once the style's own stage is drawn under
    it): its wrap clear, no vignette, its canvas cleared each frame with only the floor's glow at half strength - the grid, objects,
    labels and title as before (its own draw code in node: the same paint calls); a style with no stage of its own keeps the studio's
    ground; a REAL frame: the nebula above the floor's far edge where the studio's gradient has none
    10.2a the Designer's arrows join elements BY NAME (an element's label / title / text, its whole words or its item number; one
    that names nothing drawn - nothing, itself, another arrow, one past MAX_ITEMS - is left out, said): the 11-17 case (a phone and
    two cards) draws each end 10-20 px outside its element's box on the side facing the other, the head's tip 20 px or less from its
    target, each label pill 10 px or more off every arrow's line and (headless Chrome, still + push) over no element; a place end
    inside a box snaps to it (an arrow inside a zone stays as placed); two elements too close leave the arrow out (said, hf_build
    told); every example is valid (the third joins MESSAGES -> BANK by name)
    10.2b a dotted PIPE {from, to, label} ('flow' / 'tube' read as one) joins two elements by name, or two places, as an arrow
    does (an end that names nothing drawn, itself or another pipe, or no "to" leaves it out, said); its tube - the panel colour on
    the line colour's edge - runs edge to edge, 6 px or more off every element, its label beside it; its accent2 dots ('2 22')
    start to flow when its tube is in and run linearly to the template's end (a loop: ctx._built_at stays before it); REAL frames
    0.25 s apart differ along it and nowhere else, the same time twice is the same frame; the planners and the schema name it
    10.3a the Designer's push ENDS framed (diagram._cam_fit): the 11-17 case's end scale and last camera key put the box of all it
    drew (the phone, the cards, the arrows, their pills) inside the frame under its title, left / right and top / bottom margins
    within 24 px of each other, and (headless Chrome) every element and pill inside 1920 x 1080 from its last element + 1.1 s to its
    end; a scene packed to one side moves only as far as its ground covers the frame (the studio's stage: 90 px past it; footage:
    its dim, none); the drift keys before the last stay; still / pan / tilt and a push with no fit as before, byte for byte
    10.3b the release fixes, 3 (b) (each check failed on 72ee6b92): every grid-stage camera, the dolly included, ends with every
    object and label in the frame, centred - its page holds the end framing (S.fit, never nearer than its own move's end), whose
    pose projects every point an object paints and every label's pill inside 64..1856 x (84 | 190 under a title)..1016, centred
    within 24 px; the stage's own draw code (node, fake labels) paints every point there at its end, the whole centred, each label
    on its anchor (never clamped); a page built before (no S.fit) draws as before
    10.4a the release fixes, 4 (a) (its checks failed on 72ee6b92; the examples' is a guard): a grid-stage pin standing over a
    building from where the camera ends steps aside on the floor along the camera's right vector (said) and clears every
    building's box by 16 px; each label's pill takes the first free place round its anchor - over no other object's building, off
    every other label, inside the frame; the stage's own draw code (node, fake labels) paints no label over another object's
    building face and no pin stroke inside one, each label where the stage placed it; the planners' examples move no pin
    10.4b the release fixes, 4 (b) (each check failed on 72ee6b92): a grid-stage building / tower carries windows on each face it
    shows - a row per floor, 2 or more a row, about 62 % lit in the look's light mixed with its second colour (an integer hash: the
    same calls twice), the others faint; the camera front (pitch .1, a long lens) faces the buildings' fronts flat over a street
    band painted across the frame before them, everything it paints inside the frame
    10.4c the release fixes, 4 (c) (each check failed on 72ee6b92): the grid stage draws what its labels name - car, tape (police
    tape) and lamp (a street light); a label, a bare text or an unknown kind naming one is drawn as it, else left out (nothing
    under it, said); a ring whose label names tape is taped, a route whose label names a car carries it at its head; shown()
    names only what it draws; its own draw code (node, its new DRAW table) paints them at the end - the tape and the light's pool
    with the floor's flat marks, the route's car on its last point
    10.5a the Designer's drawn objects (each failed on 72ee6b92: no such kind - a keypad / a sign with words drew a plain label, a
    'note' a glass card): a keypad (its code typed key by key - dots in its display, never the digits), a sticky note (its lines as
    written, in the text face) and a warning sign (a '!' triangle, its words on a plate) - scene() keeps each and fixes or leaves out
    what it cannot draw (said); each in the style's own colours and faces, inside the frame under the push with its texts inside it
    (headless Chrome); shown() and the graphics merge read their words, never the code; a REAL frame: the keypad in the style's pink
    10.5b the Designer's door, game console and phone looks (each failed on 72ee6b92: no such kind - a door / a console with words
    drew a plain label pill; a phone had one look): a door swings open on its hinge with light spilling out ("open": false keeps it
    shut), a console's light strip is drawn on with its controller in front - each inside the frame under the push (headless
    Chrome); a phone's "look": chat (bubbles one side then the other, none over the next, inside its screen, larger when few) and
    app (its tiles and rows cover 55 % of its screen or more); no look: the base's phone, byte for byte; a REAL frame: the doorway
    lights up; a door's box holds its light on the floor and its sill (the review's NIT: its frame alone): one with no label
    low in the frame, under a pin near the top, ends the push with its light inside the frame, 28 px in
    10.6 a map backdrop without the member's map file (fix 6): a GTA style's designed diagram (its niche / name - the test
    style's 'GTA 6 news') lays the studio's own painted Leonida map - copied to the page's media, no CSS filter, no drawn map, no
    credit chip, a REAL frame shows its sea - a 'history' reap keeps the drawn map, a member's map file still wins with its
    credit; no label pill sits on a zone's circle (the 11-17 case: LAST SEEN near the top, a pin inside it), a zone's own pill
    keeps 22 px or more off it, a pin's label fully inside a big zone stays where it is
    10.7a a designed template says when its last element is in (ctx._built_at, for app.reaper's compare): the end of every tween
    that builds an element, a stat's count too - never the camera's move, the clip's fade or a loop that runs on to the end (the
    zone's slow turn) - at most 0.05 s before the template's end: DIA_ITEMS on [1.2, 2.95, 4.35] at 5.35, a zone alone at 1.5 at
    2.2, a stat at its count's end, a grid stage at its last object's rise (+ 0.7 s); a draw_layer page sets none
    10.7b compare takes "ours" only after the last element is in: research/preview.json's row of a call that says it keeps
    "built" (_preview_build reads each top-level call's ctx._built_at, never an earlier call's; PREVIEW_V stays 3) and compare
    takes an earlier "ours" at built + 0.1 (never in its call's last 0.05 s; the right call of a template) with a NOTE naming
    that time and compare.json "moved"; a row without "built" changes nothing; `reapdesign add`'s next line says it
11. (RI3 R2f-2, 2026-11-26) a page library: a template that asks for one (ctx.libs - a Text FX preset, studio/textfx.py) gets ONE
    <script data-lib> right before the timeline script (+ the presets' CSS in the head): the presets once, never in the timeline
    code Fast export reads (its analysis: every call read, still stretches held); a template that fails takes its library back with
    what it drew; none asked for = no library, studio.textfx never imported - the page byte for byte (2's golden page)
  .venv\\Scripts\\python.exe tools\\reaper_design_selftest.py 7.4   -> only that section (+ the fixture): a quick look at a case
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import colorsys, contextlib, glob, inspect, io, json, os, re, shutil, struct, subprocess, sys, tempfile, time, traceback, wave

sys.dont_write_bytecode = True                                 # (loading the styles must not write into user_styles/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)                                                 # hf_build reads projects/<slug> from the repo root
WRITE = "--write-golden" in sys.argv
KEEP = os.environ.get("RDS_KEEP") == "1"
TMP = tempfile.mkdtemp(prefix="reaper_design_")
GOLD = os.path.join(ROOT, "tools", "reaper_design_golden")
US = os.path.join(TMP, "user_styles")
os.environ["YTA_USER_STYLES"] = US                             # (before any studio import: user_styles.DIR + studio.motion's register)
os.environ["YTA_ANIMBUILDER_DIR"] = os.path.join(TMP, "ab")
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ.pop("YTA_TPL_ON_CUT", None)
os.environ.pop("YTA_REAPER_P3_UNLOCK", None)                   # the tester's switch is never inherited here ...
ENV0 = os.path.join(TMP, "empty.env")
open(ENV0, "w").close()
os.environ["YTA_NETPROXY_ENV"] = ENV0                          # ... nor read from this PC's .env (netproxy._get: this file instead)
try:                                                           # (a check's line may hold '≈' / '·': never a cp1252 crash of the print)
    sys.stdout.reconfigure(errors="backslashreplace")
except (AttributeError, ValueError):
    pass
N, FAILED, MADE = [0], [], []
SID = "zz_design_test"
SD = os.path.join(US, SID)
PLUM, PINK, CYAN, MOON = "#170A2B", "#FF3DA8", "#35E0F2", "#F5EEFF"


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return bool(cond)


def section(title, fn):
    print(title, flush=True)
    try:
        fn()
    except Exception as e:                                     # noqa: BLE001 - the old code: the section's checks fail, said once
        ok(False, f"{title.split(' ', 1)[-1][:70]}: stopped - {type(e).__name__}: {str(e)[:300]}")
        traceback.print_exc(limit=4)


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


THEME_PY = '''"""Design Test - a made-up Video Reaper style (tools/reaper_design_selftest.py, a temp folder only)."""
import html
import os

ID = "zz_design_test"
PLUM, PINK, CYAN, MOON = "#170A2B", "#FF3DA8", "#35E0F2", "#F5EEFF"
ACCENT = PINK
E = lambda s: html.escape(str(s), quote=True)


def zz_design_test_title(ctx, t0, dur, text):
    """the big neon title on the plum stage"""
    eid = ctx.clip(f'<div class="zzd-stage"><div class="zzd-title">{E(text)}</div></div>', t0, dur, 14)
    ctx.js.append(f'tl.fromTo("#{eid} .zzd-title",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.35,ease:"power3.out"}},{t0:.3f});')


def zz_design_test_tag(ctx, t0, dur, text):
    """a cyan pill on the footage"""
    eid = ctx.clip(f'<div class="zzd-tag">{E(text)}</div>', t0, dur, 15)
    ctx.js.append(f'tl.fromTo("#{eid} .zzd-tag",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.3,ease:"power3.out"}},{t0:.3f});')


TEMPLATES = [zz_design_test_title, zz_design_test_tag]
CSS = """
.zzd-stage{position:absolute;inset:0;background:radial-gradient(circle at 50% 40%,#2A1250,#170A2B 70%)}
.zzd-title{position:absolute;left:0;width:1920px;top:420px;text-align:center;font-family:'ZZD Display';font-weight:400;font-size:150px;
  color:#FF3DA8;text-shadow:0 0 40px #FF3DA8}
.zzd-tag{position:absolute;left:90px;top:90px;padding:12px 26px;border-radius:40px;background:#170A2Bdd;border:3px solid #35E0F2;
  color:#F5EEFF;font-family:'Mont';font-weight:600;font-size:34px}
"""
THEME = {"accent": ACCENT, "background": PLUM, "hl_h": "100%", "faces": [("ZZD Display", "Anton-Regular.ttf", "400")], "css": CSS}
STYLE = {"name": "Design Test", "niche": "GTA 6 news", "tagline": "a made-up test style", "description": "neon titles on a plum stage",
         "templates": ["Title", "Tag"], "formats": ["long"], "plan": {"cuts_only": True}, "shot_len": "3-5",
         "planner": """STYLE: Design Test
- Templates:
  {{"type":"zz_design_test_title","text":"<2-4 words>"}} a new section
  {{"type":"zz_design_test_tag","text":"<1-3 words>"}} a place or a name on the footage
"""}


def demo(hf):
    import shutil
    from studio import motion as M
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(hf)
    ctx = M.Ctx(hf, theme=ID)
    zz_design_test_title(ctx, 0.0, 2.0, "DESIGN TEST")
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 2.0))
'''

# ------------------------------------------------------------------------------------------------ the fixture (before any import)
os.makedirs(os.path.join(SD, "ref"), exist_ok=True)
os.makedirs(os.path.join(SD, "research"), exist_ok=True)
REF = os.path.join(SD, "ref", "ref.mp4")
ff("-f", "lavfi", "-i", "mandelbrot=s=640x360:rate=25", "-t", "6", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
   "-pix_fmt", "yuv420p", REF)                                 # the studied video (made up)
json.dump({"id": SID, "name": "Design Test", "niche": "GTA 6 news", "notes": "", "files": ["ref/ref.mp4"], "status": "running",
           "stage": "build", "pct": 60, "detail": "", "created": 1763300000.0}, open(os.path.join(SD, "request.json"), "w"))
open(os.path.join(SD, "theme.py"), "w", encoding="utf-8").write(THEME_PY)
DEVICES0 = {"devices": [{"name": "title", "template": f"{SID}_title", "ref": "ref@1.0", "seen": ["ref@1.0", "ref@4.0"], "ours": 1.0,
                         "dur": 0.4},
                        {"name": "tag", "template": f"{SID}_tag", "ref": "ref@2.0", "seen": ["ref@2.0", "ref@5.0"], "ours": 2.0,
                         "dur": 0.3}],
            "one_offs": [], "helpers": {}}
json.dump(DEVICES0, open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
THEME0 = open(os.path.join(SD, "theme.py"), encoding="utf-8").read()
CLIP = os.path.join(TMP, "clip.mp4")
ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", "6", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
   CLIP)

with contextlib.redirect_stdout(io.StringIO()):
    from studio import user_styles as U, motion as M, hf_build as HB, plan_gemini as PG, plan_agents as PA, tplsync as TS  # noqa: E402
    from studio import reapborrow as RB, gtakit as GK                                                                       # noqa: E402
    from app import reaper as R                                                                                             # noqa: E402
try:
    from studio import reapdesign as RD                        # the new modules (absent on the code before phase 3)
except Exception:                                              # noqa: BLE001
    RD = None
SHIPPED_UNLOCKED = getattr(RD, "UNLOCKED", None)               # (2026-11-27, the release: the Designer ships UNLOCKED - every
if RD is not None:                                             #  section below was written with it locked and opens it itself
    RD.UNLOCKED = False                                        #  (set_lock): locked here first, as written; 1 pins it True)
try:
    from studio import diagram as DG
except Exception:                                              # noqa: BLE001
    DG = None
try:
    from studio import gridstage as GS
except Exception:                                              # noqa: BLE001
    GS = None
from PIL import Image, ImageChops, ImageStat                   # noqa: E402


def set_lock(locked):
    """this process: the module flag (shipped UNLOCKED since 2026-11-27 - this file locks it at its top, as written) - the tester's
    switch is never set in this test"""
    if RD is not None:
        RD.UNLOCKED = not locked
    os.environ.pop("YTA_REAPER_P3_UNLOCK", None)


def load():
    """theme.py as it is now, registered on studio.motion (as the preview / a render does)"""
    U._LOADED.pop(SID, None)
    with contextlib.redirect_stdout(io.StringIO()):
        mod = U._load(SID)
    M.THEMES[SID] = mod.THEME
    for f in getattr(mod, "TEMPLATES", []) or []:
        setattr(M, f.__name__, f)
    return mod


def st_of(mod):
    """the style as the planners get it (user_styles.entries' shape)"""
    return dict(getattr(mod, "STYLE", {}) or {}, id=SID, theme=SID, user=True)


def norm(text):
    """a console text without this run's temp folder (golden copies are compared byte for byte)"""
    for p, tag in ((TMP, "<TMP>"), (TMP.replace("\\", "/"), "<TMP>"), (json.dumps(TMP)[1:-1], "<TMP>"),
                   (ROOT, "<ROOT>"), (ROOT.replace("\\", "/"), "<ROOT>"), (json.dumps(ROOT)[1:-1], "<ROOT>")):
        text = text.replace(p, tag)
    return text


def gold(name, text=None):
    """--write-golden: write tools/reaper_design_golden/<name> when it is missing (never over one); else -> the golden text"""
    p = os.path.join(GOLD, name)
    if WRITE:
        if os.path.exists(p):
            print(f"  --  {name} exists - kept as it is (golden copies are never rewritten)")
        elif text is not None:
            os.makedirs(GOLD, exist_ok=True)
            open(p, "w", encoding="utf-8", newline="\n").write(text)
            print(f"  ++  {name} written")
    try:
        return open(p, encoding="utf-8").read()
    except OSError:
        return None


def same(g, t):
    """a golden text and today's, path separators aside (the copies were written on Windows; a Mac prints its paths with /)"""
    return g is not None and t is not None and g.replace("\\", "/") == t.replace("\\", "/")


def first_diff(a, b):
    if a is None or b is None:
        return "no golden copy" if a is None else "nothing built"
    i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return f"first difference at char {i}: golden {a[max(0, i - 80):i + 80]!r} / now {b[max(0, i - 80):i + 80]!r}"


# ------------------------------------------------------------------------------------------------ what the goldens hold
ROWS = [{"key": "gta_atlas:gta_atlas_card", "fn": "gta_atlas_card", "style": "gta_atlas", "style_name": "Neon Atlas", "name": "Map card",
         "kind": "map", "tags": ["map"], "layout": "full", "desc": "a map card with pins and dashed routes", "score": 9.1,
         "why": ["map: name", "pins: doc"], "params": ["title"], "frame": None},
        {"key": "gta_guide:gta_guide_meter", "fn": "gta_guide_meter", "style": "gta_guide", "style_name": "Sunset Syllabus",
         "name": "Meter", "kind": "gauge", "tags": ["gauge"], "layout": "over", "desc": "a gauge whose needle sweeps to its value",
         "score": 4.2, "why": ["map: doc"], "params": ["value"], "frame": None}]


def find_text():
    """`app.reaper borrow <id> --find "map with pins"`'s console text (its search answer fixed: the rows above - never this PC's
    Animation Builder index - and no picture sheet drawn)"""
    old = RB.find, RB.sheet
    RB.find = lambda sid, what, n=8, frames=True: [dict(x) for x in ROWS]
    RB.sheet = lambda rows, out, title="": out
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            RB._cli_find(SID, "map with pins", 3)
    finally:
        RB.find, RB.sheet = old
    return norm(buf.getvalue())


def planner_text():
    """the graphics agents' style block (plan_agents._style_block) + the planners' template catalog (plan_gemini._style_catalog) -
    without the house devices every style's notes end with since 2026-11-22 (plan_gemini.house_devices: the GTA UI end screen, the
    owner's yes - not phase 3's, so the golden copy stays the one written from 8498f6c)"""
    st = st_of(load())
    keep = PG.house_devices
    PG.house_devices = lambda: []
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            blk, cat = PA._style_block(st, "GTA 6", 1, 3), PG._style_catalog(st)
    finally:
        PG.house_devices = keep
    return blk + "\n===== catalog =====\n" + cat


def check_text():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            R.main(["check", SID])
        except SystemExit as e:
            if e.code not in (None, 0):
                print(e.code)
    return norm(buf.getvalue())


FILL = ["so", "we", "go", "on", "it", "is", "as", "to"]         # filler words: never a template's word


def words_for(dur, anchors=()):
    out, t, i = [], 0.2, 0
    while t < dur - 0.3:
        out.append({"w": FILL[i % len(FILL)], "s": round(t, 3), "e": round(t + 0.3, 3)})
        t += 0.45
        i += 1
    for w, s in anchors:
        out = [x for x in out if x.get("anchor") or abs(x["s"] - s) >= 0.3 - 1e-9]
        out.append({"w": w, "s": float(s), "e": round(float(s) + 0.3, 3), "anchor": True})
    return [{k: v for k, v in x.items() if k != "anchor"} for x in sorted(out, key=lambda x: x["s"])]


def project(slug, plan, shots, words, dur):
    hd = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    MADE.append(hd)
    wav = os.path.join(hd, "voice.wav")
    with wave.open(wav, "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000)
        w_.writeframes(struct.pack("<h", 0) * int(16000 * (dur + 0.5)))
    reg, out = {}, []
    for s in shots:
        s = json.loads(json.dumps(s))
        src = s.pop("_src", "clip")
        if src == "clip":
            f = f"media/shot_{s['id']}.mp4"
            shutil.copy(CLIP, os.path.join(hd, f))
            reg[str(s["id"])] = {"platform": "youtube", "id": f"x{s['id']}", "title": "t", "channel": "Test channel", "file": f,
                                 "from": 0, "to": 6, "kind": "video"}
        s.setdefault("kind", "video")
        s.setdefault("queries", ["x"])
        s.setdefault("must_show", "x")
        s.setdefault("overlays", [])
        out.append(s)
    json.dump({**plan, "shots": out}, open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"), indent=1)
    json.dump(reg, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"), indent=1)
    json.dump({"words": words, "duration": dur, "audio": wav}, open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    return hd


def build(slug):
    """hf_build.build -> (page, its log)"""
    hd = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
    buf = io.StringIO()
    os.chdir(ROOT)
    with contextlib.redirect_stdout(buf):
        HB.build(slug)
    return open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read(), buf.getvalue()


DA = {"accent": PINK, "background": PLUM, "text": "#FFFFFF"}
PLAN = {"subject": "GTA 6", "da": DA, "motion": True, "theme": SID, "style": SID, "cuts_only": True, "burns": 0, "wipes": 0,
        "glitch": False, "icons": False, "money_rain": False, "captions": False}


def off_page():
    """the reaped style's own templates through a real build: a title on a card shot, a tag on its word over footage, plain footage"""
    shots = [{"id": 1, "start": 0.0, "_src": None, "template": {"type": f"{SID}_title", "text": "Vice City"}},
             {"id": 2, "start": 4.0, "template": {"type": f"{SID}_tag", "text": "Leonida", "at_word": "leonida"}},
             {"id": 3, "start": 8.0}]
    project("_rds_off", PLAN, shots, words_for(11.2, [("vice", 0.6), ("city", 0.9), ("leonida", 5.6)]), 11.2)
    return build("_rds_off")


DIA_ITEMS = [{"kind": "pin", "x": 0.3, "y": 0.55, "label": "VICE CITY", "at_word": "vice"},
             {"kind": "arrow", "from": [0.3, 0.55], "to": [0.68, 0.4], "label": "40 MIN", "at_word": "drive"},
             {"kind": "building", "x": 0.7, "y": 0.62, "w": 0.1, "floors": 12, "label": "BANK", "at_word": "bank"}]
STAGE_ITEMS = [{"kind": "pin", "x": 0.3, "y": 0.4, "label": "AIRPORT", "at_word": "airport"},
               {"kind": "building", "x": 0.65, "y": 0.55, "h": 0.45, "label": "BANK", "at_word": "bank"},
               {"kind": "route", "points": [[0.3, 0.4], [0.5, 0.62], [0.65, 0.55]], "label": "ESCAPE", "at_word": "escape"}]


def on_plan():
    """a diagram on a card shot, a tag over footage, a grid stage on a card shot - every item on its word"""
    shots = [{"id": 1, "start": 0.0, "_src": None, "template": {"type": f"{SID}_diagram", "title": "THE HEIST", "items": DIA_ITEMS,
                                                                  "at_word": "vice"}},
             {"id": 2, "start": 6.0, "template": {"type": f"{SID}_tag", "text": "Leonida", "at_word": "leonida"}},
             {"id": 3, "start": 9.0, "_src": None, "template": {"type": f"{SID}_grid3d", "items": STAGE_ITEMS, "at_word": "airport"}}]
    words = words_for(15.2, [("vice", 0.5), ("drive", 2.2), ("bank", 3.6), ("leonida", 7.2), ("airport", 9.4), ("bank", 11.0),
                             ("escape", 12.6)])
    project("_rds_on", PLAN, shots, words, 15.2)
    return words


# ------------------------------------------------------------------------------------------------ real frames
def hf_cmd():
    js = os.path.join(ROOT, "node_modules", "hyperframes", "bin", "hyperframes.mjs")
    return ["node", js] if os.path.exists(js) and shutil.which("node") else ["npx.cmd" if os.name == "nt" else "npx", "hyperframes"]


def snap(hf, t):
    """a REAL frame of the page at t s (HyperFrames snapshot: headless Chrome, the renderer's browser) -> PIL image | None"""
    from studio import vendor
    vendor.localize(hf)
    out = os.path.join(hf, f"snaps_{int(t * 1000)}_{time.time_ns() % 100000}")
    r = subprocess.run(hf_cmd() + ["snapshot", hf, "--at", f"{t:.3f}", "--no-end", "-o", out, "--describe", "false"], cwd=ROOT,
                       capture_output=True, text=True, errors="replace", timeout=300)
    fs = sorted(glob.glob(os.path.join(out, "frame-*.png")))
    if not fs:
        print((r.stdout or "")[-600:], (r.stderr or "")[-600:])
        return None
    return Image.open(fs[0]).convert("RGB")


def hue_px(img, lo, hi, smin=0.45, lmin=0.22, lmax=0.9):
    """pixels of a saturated mid-tone hue between lo and hi degrees (a 480x270 copy)"""
    raw, n = img.convert("RGB").resize((480, 270)).tobytes(), 0
    for k in range(0, len(raw), 3):
        h, l, s = colorsys.rgb_to_hls(raw[k] / 255, raw[k + 1] / 255, raw[k + 2] / 255)
        if s >= smin and lmin <= l <= lmax and lo <= h * 360 <= hi:
            n += 1
    return n


def pink(img):
    return hue_px(img, 310, 345)


def diff(a, b, box=None):
    """mean absolute difference of two frames (0-255), on a box (x0, y0, x1, y1) of the 1920x1080 frame or all of it"""
    if a is None or b is None:
        return None
    if box:
        a, b = a.crop(box), b.crop(box)
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def page_of(call, total, theme=SID):
    """(hf folder, its html, its ctx) of template calls on a fresh page in the test style's theme - or another style's (theme: its
    THEME registered on studio.motion, its own sheet on the page)"""
    hf = tempfile.mkdtemp(prefix="pg_", dir=TMP)
    ctx = M.Ctx(hf, theme=theme)
    call(ctx)
    html = M.page(ctx, total)
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(html)
    return hf, html, ctx


def starts(js):
    """every tween position of a page script (the number before the closing ')' of tl.fromTo / tl.to / tl.set)"""
    return [float(x) for x in re.findall(r"tl\.(?:fromTo|to|set)\([^;]*?,\s*(-?[\d.]+)\);", js)]


# ------------------------------------------------------------------------------------------------ DOM boxes (2026-11-16 review)
# the real layout: the page opened in the renderer's own headless Chrome (hyperframes browser path - never a download) through the
# repo's puppeteer-core, its timeline seeked to each time, each element's box and its text's line boxes read (getClientRects)
MEASURE_JS = r"""const path = require("path"), fs = require("fs"), url = require("url");
const [, , root, exe, page, spec, out] = process.argv;
const pp = require(path.join(root, "node_modules", "puppeteer-core"));
(async () => {
  const b = await pp.launch({executablePath: exe, headless: "shell", args: ["--allow-file-access-from-files", "--no-sandbox"]});
  try {
    const p = await b.newPage();
    await p.setViewport({width: 1920, height: 1080, deviceScaleFactor: 1});
    await p.goto(url.pathToFileURL(page).href, {waitUntil: "load", timeout: 60000});
    const S = JSON.parse(fs.readFileSync(spec, "utf8"));
    const res = await p.evaluate(async (S) => {
      await document.fonts.ready;
      const tl = window.__timelines && window.__timelines.main;
      const o = {fonts: [...document.fonts].filter(f => f.status === "loaded").map(f => f.family + " " + f.weight), at: {}};
      for (const t of S.times) {
        if (tl) tl.seek(t, false);
        const rows = [];
        for (const sel of S.sels) {
          for (const e of document.querySelectorAll(sel)) {
            const r = e.getBoundingClientRect(), tr = [];
            const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
            for (let n = w.nextNode(); n; n = w.nextNode()) {
              if (!n.textContent.trim()) continue;
              const rg = document.createRange();
              rg.selectNodeContents(n);
              for (const q of rg.getClientRects()) if (q.width > 0.5 && q.height > 0.5) tr.push(q);
            }
            const ts = tr.map(q => q.top).sort((a, c) => a - c);
            let lines = ts.length ? 1 : 0;
            for (let i = 1; i < ts.length; i++) if (ts[i] - ts[i - 1] > 8) lines++;
            const u = tr.length ? {tx0: Math.min(...tr.map(q => q.left)), ty0: Math.min(...tr.map(q => q.top)),
                                   tx1: Math.max(...tr.map(q => q.right)), ty1: Math.max(...tr.map(q => q.bottom))} : {};
            rows.push(Object.assign({sel, text: (e.textContent || "").trim().slice(0, 80), x0: r.left, y0: r.top, x1: r.right,
                                     y1: r.bottom, lines, fs: parseFloat(getComputedStyle(e).fontSize)}, u));
          }
        }
        o.at[String(t)] = rows;
      }
      return o;
    }, S);
    fs.writeFileSync(out, JSON.stringify(res));
  } finally {
    await b.close();
  }
})().catch(e => { console.error(String((e && e.stack) || e)); process.exit(1); });
"""
_CH = {}


def chrome():
    """the renderer's own headless Chrome (`hyperframes browser path`) | None"""
    if "exe" not in _CH:
        try:
            r = subprocess.run(hf_cmd() + ["browser", "path"], cwd=ROOT, capture_output=True, text=True, errors="replace", timeout=120)
            p = ((r.stdout or "").strip().splitlines() or [""])[-1].strip()
        except Exception:                                      # noqa: BLE001
            p = ""
        _CH["exe"] = p if p and os.path.isfile(p) else None
    return _CH["exe"]


def boxes(hf, times, sels):
    """{time: [{sel, text, x0, y0, x1, y1 (the element), tx0, ty0, tx1, ty1 (its text's line boxes), lines, fs}]} of a page, its
    timeline seeked to each time, in the renderer's own headless Chrome - None when it cannot be measured (said)"""
    exe = chrome()
    if not exe:
        print("  (no headless Chrome: hyperframes browser path printed none)")
        return None
    from studio import vendor
    vendor.localize(hf)
    js = os.path.join(TMP, "measure.cjs")
    if not os.path.exists(js):
        open(js, "w", encoding="utf-8").write(MEASURE_JS)
    tag = time.time_ns()
    spec, out = os.path.join(hf, f"_spec_{tag}.json"), os.path.join(hf, f"_boxes_{tag}.json")
    json.dump({"times": [round(float(t), 3) for t in times], "sels": list(sels)}, open(spec, "w", encoding="utf-8"))
    r = subprocess.run(["node", js, ROOT, exe, os.path.join(hf, "index.html"), spec, out], cwd=ROOT, capture_output=True, text=True,
                       errors="replace", timeout=300)
    if r.returncode or not os.path.isfile(out):
        print((r.stdout or "")[-400:], (r.stderr or "")[-800:])
        return None
    d = json.load(open(out, encoding="utf-8"))
    return {round(float(k), 3): v for k, v in (d.get("at") or {}).items()}


def inside(b, box, tol=1.0, text=True):
    """a measured row's text (or its element) box lies inside box (x0, y0, x1, y1)"""
    if text and "tx0" not in b:
        return True
    a = (b["tx0"], b["ty0"], b["tx1"], b["ty1"]) if text else (b["x0"], b["y0"], b["x1"], b["y1"])
    return a[0] >= box[0] - tol and a[1] >= box[1] - tol and a[2] <= box[2] + tol and a[3] <= box[3] + tol


def hit(a, b):
    """two (x0, y0, x1, y1) boxes overlap"""
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def hue_of(c):
    """a colour's hue in degrees, its HLS saturation and lightness"""
    c = str(c).lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s, l


def orange(c):
    """a warm orange / peach / brown hue (the 2026-11-16 review's 'orange-on-brown')"""
    h, s, _l = hue_of(c)
    return 12 <= h <= 55 and s >= 0.2


def contrast(a, b):
    la, lb = DG.lum(a), DG.lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# ================================================================================================ 1. the switch
def sec_switch():
    src = open(os.path.join(ROOT, "studio", "reapdesign.py"), encoding="utf-8").read() if os.path.exists(
        os.path.join(ROOT, "studio", "reapdesign.py")) else ""
    ok(re.search(r"^UNLOCKED = True\b", src, re.M) is not None and re.search(r"^UNLOCKED = False\b", src, re.M) is None
       and SHIPPED_UNLOCKED is True,
       "the shipped studio/reapdesign.py is UNLOCKED (UNLOCKED = True - ON since 2026-11-27, the owner's 'switch everything on'; "
       f"this run imported {SHIPPED_UNLOCKED}) - every section below starts from it locked, as written")
    probe = ("import os\nfrom studio import reapdesign as D\nif os.environ.get('RDS_PROBE_LOCKED') == '1':\n    D.UNLOCKED = False\n"
             "print(D.UNLOCKED, D.unlocked())")

    def child(env_extra=None, env_file=ENV0, locked=True):
        """a fresh process -> its 'UNLOCKED unlocked()' line; locked: its module locked first (UNLOCKED False - a future lock)"""
        env = {k: v for k, v in os.environ.items() if k != "YTA_REAPER_P3_UNLOCK"}
        env.update({"YTA_NETPROXY_ENV": env_file, "PYTHONIOENCODING": "utf-8", "RDS_PROBE_LOCKED": "1" if locked else ""}, **(env_extra or {}))
        p = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=env, capture_output=True, text=True, errors="replace",
                           timeout=120)
        return (p.stdout.strip().splitlines() or [""])[-1] + ("" if p.returncode == 0 else f" (exit {p.returncode}: {p.stderr[-200:]})")
    ls = child(locked=False)
    ok(ls == "True True", f"as shipped - a fresh process, no tester switch anywhere (a member's PC): unlocked ({ls!r})")
    l0 = child()
    ok(l0 == "False False", f"locked (UNLOCKED False in it - a future lock), no tester switch anywhere: locked ({l0!r})")
    l1 = child({"YTA_REAPER_P3_UNLOCK": "1"})
    ok(l1 == "False True", f"the tester's YTA_REAPER_P3_UNLOCK=1 in the environment unlocks it ({l1!r})")
    l2 = child({"YTA_REAPER_P3_UNLOCK": "0"})
    ok(l2 == "False False", f"... =0 does not ({l2!r})")
    envf = os.path.join(TMP, "tester.env")
    open(envf, "w").write("# a tester's PC\nYTA_REAPER_P3_UNLOCK=1\n")
    l3 = child(env_file=envf)
    ok(l3 == "False True", f"... nor only in the environment: the .env line (netproxy._get, as cloud's lock) unlocks it too ({l3!r})")
    if RD is not None:
        old = RD.UNLOCKED
        try:
            RD.UNLOCKED = True
            ok(RD.unlocked() is True, "the module flag alone unlocks it (UNLOCKED = True - the unlock commit)")
            RD.UNLOCKED = False
            ok(RD.unlocked() is False, "UNLOCKED = False + no tester switch: locked in this process")
        finally:
            RD.UNLOCKED = old
    else:
        ok(False, "studio/reapdesign.py: the switch (UNLOCKED, unlocked())")
    ok(RD is not None and "locked" in str(getattr(RD, "LOCKED_MSG", "")).lower() and "YTA_REAPER_P3_UNLOCK" in (RD.__doc__ or ""),
       "LOCKED_MSG says it is locked; the module docstring names the tester's switch")


# ================================================================================================ 2. switch off = byte for byte
def sec_off():
    set_lock(True)
    if RD is not None:
        ok(RD.unlocked() is False, "this section runs LOCKED")
    t = find_text()
    g = gold("find.txt", t)
    ok(same(g, t), "borrow --find's text = its golden copy (8498f6c), byte for byte" + ("" if same(g, t) else " - " + first_diff(g, t)))
    p = planner_text()
    g = gold("planner.txt", p)
    ok(g is not None and g == p, "the graphics agents' style block + the planners' template catalog = the golden copy"
       + ("" if g == p else " - " + first_diff(g, p)))
    page, log = off_page()
    g = gold("page.html", page)
    ok(g is not None and g == page, "a real hf_build page of the reaped style (a title on a card, a tag on its word, footage) = the golden "
       "copy" + ("" if g == page else " - " + first_diff(g, page)))
    c = check_text()
    g = gold("check.txt", c)
    ok(same(g, c), "app.reaper check's text = the golden copy" + ("" if same(g, c) else " - " + first_diff(g, c)))
    mods = ("studio.reapdesign", "studio.diagram", "studio.gridstage")
    on_m = sorted(n for n in dir(M) if callable(getattr(M, n, None)) and getattr(getattr(M, n), "__module__", "") in mods)
    ok(RD is not None and not on_m, "nothing of phase 3 is on studio.motion (no template, no theme) while locked" + (f": {on_m}" if on_m else ""))
    if RD is None:
        ok(False, "a style with a DESIGNED block, the switch off: (no studio/reapdesign.py)")
        return
    # a style that HAS a DESIGNED block (written while it was unlocked), the switch off now
    w, ws = f"{SID}_diagram", f"{SID}_grid3d"
    data = {"picks": [{"w": w, "device": "diagram", "name": "per-sentence diagram"}, {"w": ws, "device": "stage", "name": "3D grid stage"}]}
    txt = RD.write_block(SID, THEME0, data)
    open(os.path.join(SD, "theme.py"), "w", encoding="utf-8").write(txt)
    try:
        mod = load()
        names = [f.__name__ for f in getattr(mod, "TEMPLATES", [])]
        ok(w in names and ws in names, "its devices stay in TEMPLATES (a plan made while unlocked never stops a build)")
        fn = getattr(mod, w)
        hf = tempfile.mkdtemp(prefix="pg_", dir=TMP)
        ctx = M.Ctx(hf, theme=SID)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn(ctx, 0.0, 4.0, items=DIA_ITEMS)
        ok(not ctx.els and not ctx.js and "locked" in buf.getvalue().lower(), f"... but draw nothing, and say it is locked ({buf.getvalue().strip()[:120]!r})")
        p2 = planner_text()
        ok(p2 == gold("planner.txt"), "... no planner is offered them: the style block + catalog = the golden copy" + (
            "" if p2 == gold("planner.txt") else " - " + first_diff(gold("planner.txt"), p2)))
        page2, _ = off_page()
        ok(page2 == gold("page.html"), "... its old plan's page = the golden copy" + ("" if page2 == gold("page.html") else " - " + first_diff(gold("page.html"), page2)))
        on_plan()
        page3, log3 = build("_rds_on")
        ok("rdz-" not in page3 and "rdg-" not in page3 and "zzd-tag" in page3, "a plan naming them (made while unlocked) still builds: "
           "no diagram, no stage on its page, the rest as planned")
        ok("locked" in log3.lower(), "... and the build log says why they drew nothing (locked)")
    finally:
        open(os.path.join(SD, "theme.py"), "w", encoding="utf-8").write(THEME0)
        load()


# ================================================================================================ 3. the Diagram Designer
def sec_diagram():
    ok(DG is not None and RD is not None, "studio/diagram.py: the Diagram Designer (+ studio/reapdesign.py)")
    if DG is None or RD is None:
        return
    load()
    LK = RD.look(SID)
    ok(LK.get("accent", "").upper() == PINK and LK.get("stage", "").upper() == PLUM and LK.get("accent2", "").upper() == CYAN,
       f"the style's look: its accent {PINK}, its stage {PLUM}, its second colour {CYAN} ({ {k: LK.get(k) for k in ('accent', 'accent2', 'stage', 'light')} })")
    ok(str(LK.get("display", "")).startswith("RBD") and LK.get("text") == "Mont" and any("Anton-Regular.ttf" in str(f) for f in LK.get("faces") or []),
       f"... its fonts: the display face of its big type (Anton, as reapborrow.font_target gives it) and its text face ({LK.get('display')} / {LK.get('text')})")
    sc = DG.scene([{"kind": "pin", "x": 0.3, "y": 0.5, "label": "VICE CITY", "at_word": "vice"},
                   {"kind": "helicopter", "x": 0.5, "y": 0.5, "label": "CHOPPER"},
                   {"kind": "blimp", "x": 0.2, "y": 0.2},
                   {"kind": "gauge", "x": 2, "y": -1, "value": "87%", "text": "87%", "label": "RISK"},
                   {"kind": "arrow", "from": [0.1, 0.1], "to": "the bank"},
                   "just words",
                   {"kind": "chart", "x": 0.5, "y": 0.5, "values": [3, "x", 7], "labels": ["A", "B", "C"]}],
                  title="T" * 120, backdrop="moon", camera="spin")
    its = sc["items"]
    kinds = [x["kind"] for x in its]
    notes = " | ".join(sc["notes"])
    ok(kinds[:1] == ["pin"] and its[0]["label"] == "VICE CITY" and its[0].get("at_word") == "vice", "a known element stays as written (its at_word kept)")
    ok("label" in kinds and any(x.get("text") == "CHOPPER" for x in its) and "helicopter" in notes,
       "an element of a kind it does not know but with words becomes a label (said)")
    ok(not any(x.get("kind") == "blimp" for x in its) and "blimp" in notes, "... one with no words is left out (said)")
    g = next((x for x in its if x["kind"] == "gauge"), {})
    ok(g and 0.03 <= g["x"] <= 0.97 and 0.03 <= g["y"] <= 0.97 and g.get("value") == 87, f"a place off the frame is brought in, \"87%\" is the "
       f"gauge's 87 ({ {k: g.get(k) for k in ('x', 'y', 'value')} })")
    ok(not any(x.get("kind") == "arrow" for x in its) and "arrow" in notes, "an arrow with no end it can place is left out (said)")
    ok(any(x.get("text") == "just words" for x in its), "a bare text item becomes a label")
    ch = next((x for x in its if x["kind"] == "chart"), {})
    ok(ch and ch.get("values") == [3, 0, 7] and "chart" in notes, f"a chart's value that is no number reads 0 (said) ({ch.get('values')})")
    ok(len(sc["title"]) <= 60 and sc["backdrop"] == "stage" and sc["camera"] == "push" and "moon" in notes and "spin" in notes,
       "a title is cut to fit, an unknown backdrop / camera falls back to the stage / the push (said)")
    big = DG.scene([{"kind": "label", "x": 0.1 + 0.05 * k, "y": 0.5, "text": f"L{k}"} for k in range(20)])
    ok(len(big["items"]) == DG.MAX_ITEMS and str(DG.MAX_ITEMS) in " ".join(big["notes"]), f"at most {DG.MAX_ITEMS} elements (the rest said)")
    try:
        DG.scene([{"kind": "blimp"}, 5, None])
        ok(False, "a scene with nothing it can draw raises ValueError (hf_build rolls the card back, the shot keeps its picture)")
    except ValueError as e:
        ok("nothing" in str(e).lower(), f"a scene with nothing it can draw raises ValueError - hf_build rolls it back cleanly ({e})")
    ok(set(DG.KINDS) >= {"pin", "zone", "road", "street", "building", "figure", "arrow", "label", "gauge", "phone", "chart", "stat", "card"},
       f"the kinds: {', '.join(DG.KINDS)}")
    every = [{"kind": "pin", "x": 0.2, "y": 0.3, "label": "PIN"}, {"kind": "zone", "x": 0.35, "y": 0.55, "r": 0.12, "label": "ZONE"},
             {"kind": "road", "points": [[0.05, 0.9], [0.3, 0.7], [0.5, 0.75]], "label": "ROAD"},
             {"kind": "street", "from": [0.05, 0.62], "to": [0.6, 0.62], "label": "OCEAN DRIVE"},
             {"kind": "building", "x": 0.7, "y": 0.62, "w": 0.08, "floors": 9, "label": "HOTEL"},
             {"kind": "figure", "x": 0.15, "y": 0.8, "count": 3, "label": "CREW"}, {"kind": "arrow", "from": [0.2, 0.3], "to": [0.45, 0.2], "label": "GO"},
             {"kind": "label", "x": 0.5, "y": 0.12, "text": "LABEL"}, {"kind": "gauge", "x": 0.85, "y": 0.3, "value": 70, "text": "70%", "label": "HEAT"},
             {"kind": "phone", "x": 0.88, "y": 0.62, "title": "BANK APP", "rows": ["$1,200", "TRANSFER", "SENT"]},
             {"kind": "chart", "x": 0.55, "y": 0.4, "w": 0.2, "h": 0.2, "type": "bar", "values": [2, 5, 9], "labels": ["A", "B", "C"]},
             {"kind": "stat", "x": 0.6, "y": 0.85, "value": 250, "prefix": "$", "suffix": "M", "label": "BUDGET"},
             {"kind": "card", "x": 0.3, "y": 0.2, "title": "CARD", "lines": ["one", "two"]}]
    hf, html, ctx = page_of(lambda c: (DG.diagram_scene(c, 0.0, 4.0, items=every[:7], title="EVERY KIND", look=LK),
                                       DG.diagram_scene(c, 4.0, 4.0, items=every[7:], title="EVERY KIND 2", look=LK)), 8.0)
    js = "\n".join(ctx.js)
    miss = [x["kind"] for x in every if f"rdz-{x['kind']}" not in html]
    ok(not miss, "every kind is drawn (its rdz-<kind> element)" + (f" - missing: {miss}" if miss else ""))
    own = ("".join(ctx.els) + js).upper()                      # (its own markup + tweens: never the page's base sheet)
    ok(PINK in own and CYAN in own and PLUM in own and MOON in own, "in the style's own colours (accent, second colour, stage, light)")
    ok(LK["display"] in html and f"font-family:'{LK['display']}'" in html.replace('"', "'") and "@font-face{font-family:'" + LK["display"] in html,
       "in its own display face (declared on the page) and its text face")
    ok(all(c not in own for c in ("#F5A524", "#E8B04B", "#FFC94A", "#F5C518")), "no other style's colour (the studio's yellows, Atlas gold)")
    cam = [l for l in ctx.js if ".rdz-cam" in l]
    ok(bool(cam) and all("tl.to(" not in l.replace("tl.to(o", "") for l in cam) and "scale:1.0" in "".join(cam).replace("scale:1,", "scale:1.0,"),
       "the camera's move is fromTo tweens with fixed start values only (the same frame in every capture worker), a slow push in")
    import re as _re
    cxy = {}                                                     # (each scene's own camera element: its x / y drift tweens, in
    for c in ["tl.fromTo(" + c for c in js.split("tl.fromTo(")[1:]]:   #  order - one js entry may hold several calls)
        m = _re.match(r'tl\.fromTo\("([^"]+)"', c)
        if m and m.group(1).endswith(".rdz-cam") and "x:" in c.split("},")[0] and "rotationX" not in c:
            cxy.setdefault(m.group(1), []).append(c.split(");")[0])
    ok(cxy and any(len(v) >= 2 for v in cxy.values()) and all("immediateRender" not in v[0] for v in cxy.values())
       and all("immediateRender:false" in l for v in cxy.values() for l in v[1:]),
       f"the push camera's drift: every x / y tween after the first with immediateRender:false - GSAP writes a fromTo's start at once: "
       f"the camera sat on the last drift's start until the first began, then a snap (RI3 S0) "
       f"({[(k[-40:], [('IR' if 'immediateRender' in l else '-') for l in v]) for k, v in cxy.items()]})")
    from types import SimpleNamespace as _NS
    dz = _NS(js=[], q=lambda s: s)
    DG._count_js(dz, "#c1", ("$", 5.0, 0, False, " </script><img src=x>"), 1.0)
    ok(len(dz.js) == 1 and "</script>" not in dz.js[0] and "<\\/script>" in dz.js[0],
       "a counter's prefix / suffix are script-safe (gtaui.js): a value's '</script>' never ends the page's one inline script (RI3 S0)")
    from studio import gtaui as _GU, vlang as _VL
    lit = _GU.js("a toLocaleString() b NumberFormat(undefined c")
    ok(_VL.page_numbers("n.toLocaleString()", "fr") != "n.toLocaleString()" and _VL.page_numbers(lit, "fr") == lit
       and "toLocaleString(" not in lit and _GU.js("a(b)") == '"a(b)"',
       f"gtaui.js: vlang's locale rewrite never reaches inside a string literal (a SyntaxError on fr pages), any other '(' stays as it "
       f"was (RI3 S0 round 2) ({lit})")
    ok(DG._num(10 ** 400) is None and DG._num("9" * 400) is None and DG._num("1,200") == 1200,
       "a number past a float (10**400, 400 digits) is no number - never an OverflowError (RI3 S0 round 2)")
    dz2 = _NS(js=[], q=lambda s: s)
    DG._count_js(dz2, "#c2", ("", 1234567, 0, True, ""), 1.0)
    ok("v:1234567," in dz2.js[0], f"a counter counts to its exact number - never 6 significant digits (RI3 S0 round 2) ({dz2.js[0][60:120]})")
    dz3 = DG._Draw.__new__(DG._Draw)
    dz3.js, dz3.t0, dz3.dur, dz3.q = [], 0.0, 6.0, (lambda s: s)
    DG._camera(dz3, {"camera": "push"}, [(200, 300), (900, 500), (1500, 400), (600, 800)], [2.0, 4.0, 1.0, 1.5])
    ats = [float(re.search(r",([0-9.]+)\);$", l).group(1)) for l in dz3.js if "x:" in l]
    ok(ats == sorted(ats) and len(ats) >= 3, f"the push drift is chained in time order - never back to an earlier spot (RI3 S0 round 2) ({ats})")
    sc_inf = DG.scene([{"kind": "chart", "type": "line", "values": [1e308, -1e308, 5]}], "", "stage", "push")
    vals_inf = [v for it in sc_inf.get("items") or [] for v in (it.get("values") or [])]
    ok(all(abs(float(v if not isinstance(v, dict) else v.get("value", 0))) <= 1e12 for v in vals_inf),
       f"chart values are kept within +-1e12 - 1e308 made NaN tweens that froze the part (RI3 S0 round 2) ({vals_inf[:3]})")
    pos = starts(js)
    ok(pos and min(pos) >= 0.0 - 1e-6 and max(pos) <= 8.0 + 1e-6, f"every tween inside the template's own window (0-8 s: {min(pos or [0]):.2f}-{max(pos or [0]):.2f})")
    ok(GK.declared(ctx, f"{SID}_diagram", {}).get("kind") == "card", "a full-screen diagram is a card for the game tag layer (gtakit.frame)")
    # its times: each element on its time (hf_build's line_times) - or its own pace
    _, h2, c2 = page_of(lambda c: DG.diagram_scene(c, 1.0, 6.0, items=DIA_ITEMS, times=[1.2, 2.95, 4.35], look=LK), 7.0)
    j2 = "\n".join(c2.js)
    ok(all(re.search(r"rdz-e%d\b[^;]*?,%s\);" % (k, re.escape(f"{t:.3f}")), j2) for k, t in enumerate([1.2, 2.95, 4.35])),
       "times given: element k builds at times[k] (its word, from hf_build)")
    _, h3, c3 = page_of(lambda c: DG.diagram_scene(c, 1.0, 6.0, items=DIA_ITEMS, look=LK), 7.0)
    first = []
    for k in range(3):
        m = re.search(r"rdz-e%d\b[^;]*?,(-?[\d.]+)\);" % k, "\n".join(c3.js))
        first.append(float(m.group(1)) if m else None)
    ok(None not in first and first == sorted(first) and first[0] > 1.0 and first[-1] < 1.0 + 6.0 * 0.8,
       f"no times: its own pace, one after the other inside the first 80 % ({first})")
    ok(getattr(DG.diagram_scene, "line_times", None) is True, "line_times = True: hf_build fills its items' times, each on its word")
    # backdrops
    _, hm, cm = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=DIA_ITEMS, backdrop="map", look=LK), 4.0)
    ok("rdz-map" in hm and "<svg" in hm, "the map backdrop with no map of the member's: a drawn map")
    mp = os.path.join(TMP, "member_map.jpg")
    Image.new("RGB", (1600, 1000), (30, 90, 60)).save(mp, quality=90)
    _, hm2, cm2 = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=DIA_ITEMS, backdrop="map", look=LK, map_img=mp,
                                                     credit="MAP: A FAN PROJECT"), 4.0)
    ok("member_map" in hm2 and "MAP: A FAN PROJECT" in hm2, "... with the member's map file (the map slot): that picture + its credit chip")
    _, hf_, cf = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=DIA_ITEMS, backdrop="footage", look=LK), 4.0)
    ok('class="rdz-stage"' not in hf_ and 'class="rdz-dim"' in hf_ and GK.declared(cf, f"{SID}_diagram", {}).get("kind") == "overlay",
       "the footage backdrop: no stage, a dim layer over the shot's own footage (an overlay for the game tag)")
    for i, ex in enumerate(DG.EXAMPLES):
        s_ = DG.scene(ex["items"], ex.get("title", ""), ex.get("backdrop", "stage"), ex.get("camera", "push"))
        ok(not s_["notes"], f"example {i + 1} ({ex.get('title') or ex['items'][0]['kind']}) is a valid scene" + (f" - {s_['notes']}" if s_["notes"] else ""))
    # REAL frames
    hfr, _, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 6.0, items=DIA_ITEMS, title="THE HEIST", look=LK), 6.0)
    a, b = snap(hfr, 0.15), snap(hfr, 5.8)
    ok(a is not None and b is not None, "REAL frames of the diagram (HyperFrames snapshot)")
    if a is not None and b is not None:
        pa, pb = pink(a), pink(b)
        ok(pb >= 600 and pb > 3 * pa, f"the elements build in: the style's pink at the start {pa} px -> at the end {pb} px")
        mean = ImageStat.Stat(b).mean
        ok(mean[2] > mean[1] and sum(mean) / 3 < 90, f"on the style's dark plum stage (mean colour {[round(x) for x in mean]})")
        a.save(os.path.join(TMP, "diagram_start.png")); b.save(os.path.join(TMP, "diagram_end.png"))


# ================================================================================================ 4. the 3D grid stage
def sec_stage():
    ok(GS is not None and RD is not None, "studio/gridstage.py: the 3D grid stage (+ studio/reapdesign.py)")
    if GS is None or RD is None:
        return
    load()
    LK = RD.look(SID)
    sc = GS.scene([{"kind": "pin", "x": 0.2, "y": 0.3, "label": "AIRPORT", "at_word": "airport"},
                   {"kind": "ufo", "x": 0.5, "y": 0.5, "label": "UFO"}, {"kind": "ufo", "x": 0.5, "y": 0.5},
                   {"kind": "building", "x": -3, "y": 9, "h": 7, "label": "TOWER"},
                   {"kind": "route", "points": [[0.1, 0.1]], "label": "ROUTE"},
                   {"kind": "ring", "x": 0.6, "y": 0.6, "r": 0.2, "label": "ZONE"}], title="WHERE", camera="drone")
    its, notes = sc["items"], " | ".join(sc["notes"])
    kinds = [x["kind"] for x in its]
    ok(kinds[:1] == ["pin"] and its[0].get("at_word") == "airport", "a known object stays as written")
    ok("label" not in kinds and notes.count("'ufo'") == 2 and "nothing under" in notes,
       "an unknown object is left out, with words too: nothing it draws stands under them (2026-11-26, the release fixes 4 (c) - "
       "it was a floating label) - both said")
    b = next((x for x in its if x["kind"] == "building"), {})
    ok(b and 0.0 <= b["x"] <= 1.0 and 0.0 <= b["y"] <= 1.0 and 0.05 <= b["h"] <= 1.0, f"a place off the floor / a height out of range "
       f"is brought in ({ {k: b.get(k) for k in ('x', 'y', 'h')} })")
    ok("route" not in kinds and "route" in notes, "a route with fewer than 2 points is left out (said)")
    ok(sc["camera"] == "orbit" and "drone" in notes, "an unknown camera is the orbit (said)")
    ok(set(GS.KINDS) >= {"pin", "building", "tower", "ring", "route", "figure", "label"} and set(GS.CAMERAS) >= {"orbit", "dolly", "sweep", "top"},
       f"its objects: {', '.join(GS.KINDS)}; its cameras: {', '.join(GS.CAMERAS)}")
    hf, html, ctx = page_of(lambda c: GS.grid_stage(c, 0.0, 6.0, items=STAGE_ITEMS, title="THE ESCAPE", look=LK), 6.0)
    js = "\n".join(ctx.js)
    ok('<canvas class="rdg-cv' in html and 'width="1920"' in html and 'height="1080"' in html, "a 1920x1080 canvas on the page (no three.js, "
       "no download)")
    ok(html.count("window.RDGS=window.RDGS||") == 1 or js.count("window.RDGS=window.RDGS||") == 1, "its draw code once per page")
    ok(all(f"rdg-lab" in html and x["label"] in html for x in STAGE_ITEMS), "each object's label as page text (the style's text face)")
    ok("cdn" not in js.lower() and "three" not in js.lower() and "import(" not in js, "no module, no CDN: the renderer's own browser only")
    ok(re.search(r"tl\.fromTo\(o,\{t:0\},\{t:6\.000,duration:6\.000,ease:\"none\"", js) is not None, "one timeline tween drives every frame "
       "(the same frame for the same time, any capture order)")
    up = html.upper()
    ok(PINK in up and PLUM in up, "the style's accent glow on its own dark stage colour")
    ok(GK.declared(ctx, f"{SID}_grid3d", {}).get("kind") == "card", "a full-screen stage is a card for the game tag layer")
    for cam in GS.CAMERAS:
        _, h_, c_ = page_of(lambda c, cam=cam: GS.grid_stage(c, 0.0, 4.0, items=STAGE_ITEMS[:1], camera=cam, look=LK), 4.0)
        ok(f'"camera":"{cam}"' in h_ or f'"camera": "{cam}"' in h_, f"camera {cam!r} is drawn as asked")
    _, h4, c4 = page_of(lambda c: GS.grid_stage(c, 0.0, 6.0, items=STAGE_ITEMS, times=[0.6, 2.0, 3.4], look=LK), 6.0)
    ok('"t":0.6' in h4.replace(" ", "") and '"t":3.4' in h4.replace(" ", ""), "times given: each object rises at its time")
    ok(getattr(GS.grid_stage, "line_times", None) is True, "line_times = True: hf_build fills its items' times, each on its word")
    for i, ex in enumerate(GS.EXAMPLES):
        s_ = GS.scene(ex["items"], ex.get("title", ""), ex.get("camera", "orbit"))
        ok(not s_["notes"], f"example {i + 1} is a valid stage" + (f" - {s_['notes']}" if s_["notes"] else ""))
    # REAL frames
    f0, f1, f2, f2b = snap(hf, 0.2), snap(hf, 2.6), snap(hf, 5.4), snap(hf, 5.4)
    ok(None not in (f0, f1, f2, f2b), "REAL frames of the stage (HyperFrames snapshot)")
    if None not in (f0, f1, f2, f2b):
        p0, p2 = pink(f0), pink(f2)
        ok(p2 >= 400 and p2 > 2 * max(p0, 1), f"the objects rise in the style's accent: {p0} px at first -> {p2} px at the end")
        d = diff(f1, f2, (0, 560, 1920, 1080))
        ok(d is not None and d > 1.5, f"the camera moves: the floor between 2.6 s and 5.4 s differs (mean {d:.2f} of 255)")
        same = diff(f2, f2b)
        ok(same is not None and same < 0.5, f"the same time twice is the same frame (mean difference {same:.3f})")
        mean = ImageStat.Stat(f0).mean
        ok(sum(mean) / 3 < 80, f"a dark stage at first (mean colour {[round(x) for x in mean]})")
        for n_, im in (("stage_start", f0), ("stage_mid", f1), ("stage_end", f2)):
            im.save(os.path.join(TMP, n_ + ".png"))


# ================================================================================================ 5. wired into a reaped style (switch on)
def sec_wired():
    ok(RD is not None, "studio/reapdesign.py: add / list / drop")
    if RD is None:
        return
    w, ws = f"{SID}_diagram", f"{SID}_grid3d"
    tp = os.path.join(SD, "theme.py")
    open(tp, "w", encoding="utf-8").write(THEME0)
    json.dump(DEVICES0, open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    load()

    def cli(*a):
        buf, code = io.StringIO(), 0
        with contextlib.redirect_stdout(buf):
            try:
                code = RD.cli(list(a)) or 0
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 1
                if not isinstance(e.code, int) and e.code:
                    print(e.code)
        return code, buf.getvalue()
    set_lock(True)
    c, out = cli("add", SID, "diagram", "--as", w, "--no-frame")
    ok(c != 0 and "locked" in out.lower() and open(tp, encoding="utf-8").read() == THEME0, "locked: add refuses (said) and theme.py stays as it was")
    set_lock(False)
    c, out = cli("add", SID, "diagram", "--as", w, "--name", "per-sentence diagram", "--no-frame")
    txt = open(tp, encoding="utf-8").read()
    ok(c == 0 and RD.BLOCK_START in txt and RD.BLOCK_END in txt, f"unlocked: add writes theme.py's DESIGNED block ({out.strip()[:160]!r})")
    data, span = RD.read_block(txt)
    ok(isinstance(data, dict) and [p["w"] for p in data.get("picks") or []] == [w], "... a plain DESIGNED dict (the picks) it reads back")
    mod = load()
    fn = getattr(mod, w, None)
    ok(callable(fn) and fn in mod.TEMPLATES and fn.__name__ == w, f"{w} is a template of the style (TEMPLATES)")
    ps = list(inspect.signature(fn).parameters) if fn else []
    ok(ps == ["ctx", "t0", "dur", "items", "title", "backdrop", "camera", "times"], f"its parameters a planner sees: {ps} (never the look, "
       f"the map file or its credit)")
    ok(fn is not None and getattr(fn, "line_times", None) is True and TS.fills_times(inspect.signature(fn).parameters, fn),
       "hf_build fills its items' times (tplsync.fills_times)")
    ok(fn is not None and getattr(fn, "_reap_designed", None) == "diagram" and not getattr(fn, "_reap_borrowed", None)
       and getattr(fn, "_reap_feeds", None) == {"map_img": "map"}, "a designed device (never a borrowed one); its map backdrop takes the "
       "member's map slot")
    D = json.load(open(os.path.join(SD, "research", "devices.json"), encoding="utf-8"))
    dev = next((d for d in D["devices"] if d.get("template") == w), None)
    ok(dev is not None and dev.get("name") == "per-sentence diagram" and dev.get("designed") == "diagram" and "borrowed" not in dev,
       f"devices.json: the device \"per-sentence diagram\" with its template ({dev})")
    st = st_of(mod)
    pl = st.get("planner") or ""
    ok(w in pl and pl.count('{{"type":"%s"' % w) >= 3 and all(k in pl for k in ("pin", "gauge", "phone", "building", "figure", "arrow", "chart")),
       "STYLE's planner lines: the scene schema (every kind) + at least 3 examples")
    ok(PG._braces(pl) == pl, "... its braces as a planner prompt keeps them (plan_gemini._braces: every JSON brace doubled)")
    fmt = pl.format(k=1, n=3, lines="", subject="GTA 6")
    exs = [m for m in _json_objects(fmt) if m.get("type") == w]
    ok(len(exs) >= 3 and all(isinstance(e.get("items"), list) and e["items"] for e in exs), f"... and each example a JSON scene ({len(exs)})")
    ok(all(not DG.scene(e["items"], e.get("title", ""), e.get("backdrop", "stage"), e.get("camera", "push"))["notes"] for e in exs),
       "... each a valid scene")
    c, out = cli("add", SID, "stage", "--as", ws, "--name", "3D grid stage", "--no-frame")
    mod = load()
    ok(c == 0 and callable(getattr(mod, ws, None)) and getattr(getattr(mod, ws), "_reap_designed", None) == "stage",
       "the 3D grid stage: add writes it too")
    st = st_of(mod)
    ok('{{"type":"%s"' % ws in st["planner"] and "orbit" in st["planner"], "... and its planner line (objects, cameras, an example)")
    ok("Diagram designer" in st.get("templates", []) and "3D grid stage" in st.get("templates", []), "the catalog card names both devices")
    # refusals
    before = open(tp, encoding="utf-8").read()
    for args, why in ((("add", SID, "diagram", "--as", "zz_other_diagram"), "a name that is not <id>_<what>"),
                      (("add", SID, "diagram", "--as", SID + "_" + "x" * 40), "a name over 41 characters"),
                      (("add", SID, "diagram", "--as", f"{SID}_title"), "the name of one of its own templates"),
                      (("add", SID, "hologram", "--as", f"{SID}_holo"), "a device that does not exist"),
                      (("add", SID, "stage", "--as", w), "a name already used by another device (without --replace)"),
                      (("add", "gta_atlas", "diagram", "--as", "gta_atlas_diagram"), "a built-in pack style (its files ship with updates)")):
        c, out = cli(*args)
        ok(c != 0 and open(tp, encoding="utf-8").read() == before, f"refused: {why} ({out.strip()[:110]!r})")
    pack = os.path.join(ROOT, "library", "style_pack", "gta_atlas", "theme.py")
    ok(RD.BLOCK_START not in open(pack, encoding="utf-8").read(), "... the pack's theme.py untouched")
    c, out = cli("list", SID)
    ok(c == 0 and w in out and ws in out, "list names both devices")
    c, out = cli("drop", SID, ws)
    mod = load()
    ok(c == 0 and not hasattr(mod, ws) and callable(getattr(mod, w, None)), "drop removes one (the other stays)")
    c, out = cli("add", SID, "stage", "--as", ws, "--name", "3D grid stage", "--no-frame")
    mod = load()
    st = st_of(mod)
    # the planners + the graphics agents
    with contextlib.redirect_stdout(io.StringIO()):
        cat = PG._style_catalog(st)
        blk = PA._style_block(st, "GTA 6", 1, 3)
        tpls = PA.style_templates(st)
    row = next((l for l in cat.splitlines() if l.startswith(f"- {w}(")), "")
    ok(row.startswith(f"- {w}(items, title='', backdrop='stage', camera='push', times=None) [pure graphic]"), f"the planners' catalog: {row[:120]!r}")
    ok(w in blk and '"kind":"pin"' in blk and ws in blk, "the graphics agents' style block holds the schema and the examples (single braces)")
    ok(w in tpls and ws in tpls, f"the style's templates for its agents name both ({tpls})")
    ok(PA.device_class(w, st) == "sig" and PA.device_class(ws, st) == "sig", "both are signature devices (a diagram / a stage)")
    notes = []
    tp_, need = PG.check_template({"type": w, "title": "THE HEIST", "items": DIA_ITEMS, "at_word": "vice"}, st, 4.0,
                                  lambda *a: notes.append(a), utpl=U.template_names())
    ok(tp_ is not None and tp_.get("items") == DIA_ITEMS and tp_.get("at_word") == "vice", f"a planner's scene is kept as written ({notes})")
    # a REAL build: each item on its word
    words = on_plan()
    page, log = build("_rds_on")
    ok("rdz-" in page and "rdg-" in page, "hf_build draws the diagram and the stage on the page")
    ok(re.search(r"%s - its 3 items each on its word" % w, log) is not None and re.search(r"%s - its 3 items each on its word" % ws, log) is not None,
       "the build log: each of their 3 items on its word")
    want = [round(s - TS.LEAD, 3) for s in (0.5, 2.2, 3.6)]
    ok(all(re.search(r"rdz-e%d\b[^;]*?,%s\);" % (k, re.escape(f"{t:.3f}")), page) for k, t in enumerate(want) if k), f"the diagram's arrow "
       f"and building build on 'drive' / 'bank' ({want[1:]} s)")
    ok('"t":%s' % f"{11.0 - TS.LEAD:g}" in page.replace(" ", "") and '"t":%s' % f"{12.6 - TS.LEAD:g}" in page.replace(" ", ""),
       "the stage's building and route rise on 'bank' / 'escape'")
    ok("#FF3DA8" in page.upper() and "RBD" in page, "in the style's own colours and display face")
    # app.reaper check: the designed devices are devices like any other
    D = json.load(open(os.path.join(SD, "research", "devices.json"), encoding="utf-8"))
    for d in D["devices"]:
        if d.get("template") in (w, ws):
            d.update(ref="ref@3.0", seen=["ref@3.0", "ref@5.0"], ours=3.0, dur=1.0)
    json.dump(D, open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    c = check_text()
    bad = [l for l in c.splitlines() if (w in l or ws in l) and ("not in theme.py" in l or "no device" in l or "not on this PC" in l)]
    ok(not bad, "app.reaper check takes them as the style's devices" + (f": {bad}" if bad else ""))
    # borrow --find names the commands (only while unlocked) - one line right BEFORE its LOOK at line (2026-11-16 review: the sheet
    # stays the last line, where tools/reaper_borrow_selftest.py reads it)
    t = find_text()
    g = gold("find.txt")
    tl_ = t.rstrip("\n").splitlines()
    hi = next((i for i, l in enumerate(tl_) if "python -m studio.reapdesign add" in l), None)
    ok(g is not None and hi is not None and hi == len(tl_) - 2 and tl_[-1].lstrip().startswith("LOOK at ")
       and same("\n".join(tl_[:hi] + tl_[hi + 1:]) + "\n", g),
       "borrow --find: the golden text + one line naming the Diagram Designer / 3D grid stage, right before its LOOK at <sheet> line")
    # switched off again: locked, the planners never see them
    set_lock(True)
    mod = load()
    p2 = planner_text()
    ok(p2 == gold("planner.txt"), "switched off again: the planners' text is the golden one" + ("" if p2 == gold("planner.txt") else " - " + first_diff(gold("planner.txt"), p2)))
    ok(same(gold("find.txt"), find_text()), "... borrow --find's text the golden one")
    set_lock(False)


def _json_objects(text):
    """every {...} of a text that parses as JSON (outermost ones)"""
    out, i = [], 0
    while True:
        a = text.find("{", i)
        if a < 0:
            return out
        depth, q, k = 0, False, a
        while k < len(text):
            ch = text[k]
            if q:
                if ch == "\\":
                    k += 2
                    continue
                if ch == '"':
                    q = False
            elif ch == '"':
                q = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        try:
            v = json.loads(text[a:k + 1])
            if isinstance(v, dict):
                out.append(v)
            i = k + 1
        except ValueError:
            i = a + 1


# ================================================================================================ 6. the docs
def sec_docs():
    ok(DG is not None and GS is not None and RD is not None, "the three modules are there")
    if None in (DG, GS, RD):
        return
    d = DG.__doc__ or ""
    ok(all(k in d for k in DG.KINDS) and len(DG.EXAMPLES) >= 3, f"studio/diagram.py documents every kind and {len(DG.EXAMPLES)} example scenes")
    g = GS.__doc__ or ""
    ok(all(k in g for k in GS.KINDS) and all(c in g for c in GS.CAMERAS) and len(GS.EXAMPLES) >= 2,
       f"studio/gridstage.py documents every object, every camera and {len(GS.EXAMPLES)} example stages")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-m", "studio.reapdesign", "schema"], cwd=ROOT, env=env, capture_output=True, text=True,
                       errors="replace", timeout=120)
    exs = _json_objects(p.stdout)
    ok(p.returncode == 0 and len([e for e in exs if isinstance(e.get("items"), list)]) >= 5 and "kind" in p.stdout,
       f"python -m studio.reapdesign schema prints both schemas and their examples as JSON ({len(exs)} objects)")
    p = subprocess.run([sys.executable, "-m", "studio.reapdesign", "status"], cwd=ROOT, env={k: v for k, v in env.items() if k != "YTA_REAPER_P3_UNLOCK"},
                       capture_output=True, text=True, errors="replace", timeout=120)
    ok(p.returncode == 0 and "UNLOCKED - the Diagram Designer and the 3D grid stage work in every reaped style" in p.stdout,
       f"status as shipped (a fresh process, no tester's switch): UNLOCKED in every reaped style ({p.stdout.strip()[:120]!r})")
    keep_ = RD.UNLOCKED
    set_lock(True)                                             # (a future lock: UNLOCKED False, no tester's switch)
    try:
        c_, out_ = rd_cli("status")
    finally:
        RD.UNLOCKED = keep_
    ok(c_ == 0 and out_.lstrip().startswith("LOCKED") and "YTA_REAPER_P3_UNLOCK" in out_,
       f"status locked: LOCKED + how a tester unlocks it ({out_.strip()[:120]!r})")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e_.get("id") for e_ in wn]
    en = next((e_ for e_ in wn if e_.get("id") == "2026-11-27-diagram-designer"), {})
    fix = next((i_ for i_, e_ in enumerate(wn) if str(e_.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn))
    tx = json.dumps(en, ensure_ascii=False)
    ok(ids.count("2026-11-27-diagram-designer") == 1 and "2026-11-26-chat-first" in ids
       and all(ids.index(a_) < ids.index("2026-11-27-diagram-designer") < fix
               for a_ in ("2026-11-26-chat-first", "2026-11-27-text-fx") if a_ in ids)
       and len(en.get("items") or []) >= 3 and bool(en.get("try")) and "Diagram designer" in tx and "3D grid stage" in tx
       and not any(x_ in tx for x_ in (".py", "studio.", "/api/", "--", "python", "reapdesign", "YTA_", "UNLOCK", "theme.py")),
       "What's new: ONE entry for the Diagram designer + 3D grid stage (the unlock, 2026-11-27) under the chat-first and Text FX "
       "entries and above the first Fix, with its items and a try line, in plain words - no file, command or switch name")
    rd = RD.__doc__ or ""
    ok("UNLOCKED" in rd and "YTA_REAPER_P3_UNLOCK" in rd and "studio.reapdesign add" in rd, "studio/reapdesign.py's docstring: the switch, "
       "the tester's switch and the commands")
    ok("reaper_borrow_selftest" in rd and "False False" in rd and "What's new" in rd,
       "(2026-11-16 review) the docstring's unlock checklist names the checks that flip in the unlock commit and the borrow suite to run "
       "with the switch on")


# ================================================================================================ 7. the 2026-11-16 review (group 1 of 2)
# every check of 7.x failed on caa264d (the phase-3 follow-up) before its fix
GLOW_SID, LIGHT_SID = "zz_design_glow", "zz_design_light"
GLOW_PY = '''"""Design Glow - a made-up reap of a plum GTA channel (tools/reaper_design_selftest.py, a temp folder only): its stage rule is
a plum gradient with purple nebulae, its cards near-black glass, its titles a pink -> peach gradient (the second colour: peach)."""
ID = "zz_design_glow"
INK = "#18121C"
RIM = "#FFE8FC"
PINK, PEACH = "#FF8AE8", "#FAB772"
LILAC = "#D1A9CF"


def zz_design_glow_stage(ctx, t0, dur):
    """the plum nebula stage"""
    ctx.clip('<div class="zg-stage"><div class="neb a"></div><div class="neb b"></div></div>', t0, dur, 10)


def zz_design_glow_card(ctx, t0, dur, text):
    """a glass card on the stage"""
    ctx.clip(f'<div class="zg-stage"></div><div class="zg-card"><div class="zg-glass"></div><b class="zg-t">{text}</b></div>', t0, dur, 11)


def zz_design_glow_title(ctx, t0, dur, text):
    """a pink -> peach title on the stage"""
    ctx.clip(f'<div class="zg-stage"></div><div class="zg-title">{text}</div><i class="zg-pill">{text}</i>', t0, dur, 12)


TEMPLATES = [zz_design_glow_stage, zz_design_glow_card, zz_design_glow_title]
CSS = """
.zg-stage{position:absolute;inset:0;overflow:hidden;background:linear-gradient(160deg,#1A1222 0%,#150F1D 50%,#0B0811 100%)}
.zg-stage .neb{position:absolute;border-radius:50%;filter:blur(30px)}
.zg-stage .neb.a{left:2%;top:-12%;width:68%;height:82%;background:radial-gradient(closest-side,rgba(106,52,104,.95),rgba(78,38,82,.55) 55%,rgba(40,20,48,0))}
.zg-stage .neb.b{left:22%;top:38%;width:62%;height:80%;background:radial-gradient(closest-side,rgba(86,46,112,.9),rgba(58,32,82,.5) 55%,rgba(24,14,34,0))}
.zg-card{position:absolute;left:460px;top:240px;width:1000px;height:600px}
.zg-glass{position:absolute;inset:0;border-radius:18px;background:rgba(24,18,28,.94);border:3px solid #FFE8FC}
.zg-t{position:absolute;left:40px;top:40px;font-family:'Mont';font-weight:800;font-size:40px;color:#FFE8FC}
.zg-title{position:absolute;left:0;width:1920px;top:420px;text-align:center;font-family:'Mont';font-weight:900;font-size:130px;
  background:linear-gradient(90deg,#FF8AE8,#FAB772);-webkit-background-clip:text;color:transparent}
.zg-pill{position:absolute;left:90px;top:90px;background:#18121C;color:#FAB772;border:2px solid #FAB772;font-family:'Mont';font-weight:800}
.zg-kick{color:#D1A9CF;border-bottom:2px solid #FAB772}
.zg-bar{background:linear-gradient(90deg,#FE8CDD,#FEB16D)}
"""
THEME = {"accent": PINK, "hl_h": "100%", "faces": [], "css": CSS}
STYLE = {"name": "Design Glow", "niche": "GTA 6 news", "templates": ["Stage", "Card", "Title"], "formats": ["long"], "planner": ""}
'''
LIGHT_PY = '''"""Design Light - a made-up reap of a light paper channel (tools/reaper_design_selftest.py, a temp folder only): a cream page, near-black
ink, one red accent - no second colour of its own."""
ID = "zz_design_light"
PAGE, INK, RED = "#F3EBDD", "#1E1E1E", "#E4572E"


def zz_design_light_page(ctx, t0, dur, text):
    """the cream page with a heading"""
    ctx.clip(f'<div class="zl-page"><h1 class="zl-h">{text}</h1></div>', t0, dur, 10)


def zz_design_light_note(ctx, t0, dur, text):
    """a note on the page"""
    ctx.clip(f'<div class="zl-page"></div><div class="zl-note">{text}</div>', t0, dur, 11)


TEMPLATES = [zz_design_light_page, zz_design_light_note]
CSS = """
.zl-page{position:absolute;inset:0;background-color:#F3EBDD;background-image:repeating-linear-gradient(0deg,#C6D0DC 0 2px,transparent 2px 48px)}
.zl-h{position:absolute;left:120px;top:120px;font-family:'Mont';font-weight:900;font-size:110px;color:#1E1E1E}
.zl-note{position:absolute;left:120px;top:400px;padding:20px 30px;border-left:8px solid #E4572E;font-family:'Mont';font-weight:600;
  font-size:40px;color:#1E1E1E;background:#FFFFFF}
.zl-flash{position:absolute;inset:0;background:#FFFFFF}
"""
THEME = {"accent": RED, "hl_h": "100%", "faces": [], "css": CSS}
STYLE = {"name": "Design Light", "niche": "history", "templates": ["Page", "Note"], "formats": ["long"], "planner": ""}
'''
# the reaped GTA look's faces (the review's real reap: its display face Montserrat ExtraBold, its text face Mont) - never SAMPLE_LOOK
WIDE = {"accent": PINK, "accent2": "#FAB772", "stage": "#18121C", "light": "#FFE8FC", "display": "RBDzzwide", "text": "Mont",
        "faces": [("RBDzzwide", "Montserrat-ExtraBold.ttf", "100 900")]}


def fixture_style(sid, py):
    d = os.path.join(US, sid)
    os.makedirs(os.path.join(d, "research"), exist_ok=True)
    json.dump({"id": sid, "name": sid, "niche": "test", "notes": "", "files": [], "status": "running", "stage": "build", "pct": 60,
               "detail": "", "created": 1763300000.0}, open(os.path.join(d, "request.json"), "w"))
    open(os.path.join(d, "theme.py"), "w", encoding="utf-8").write(py)
    U._LOADED.pop(sid, None)


def first_at(js, k):
    """the first tween position of diagram element k (its build time)"""
    m = re.search(r"rdz-e%d\b[^;]*?,(-?[\d.]+)\);" % k, js)
    return float(m.group(1)) if m else None


def stage_objs(page):
    """the 3D grid stage's objects + look as the page holds them (RDGS's JSON)"""
    m = re.search(r"RDGS\(cv,(\{.*?\})\),o=", page)
    return json.loads(m.group(1)) if m else {}


CHILD_FIND = ("import json, sys\n"
              "from studio import reapborrow as RB\n"
              "if sys.argv[2:] == ['locked']:                   # (2026-11-27: the Designer ships unlocked - a future lock)\n"
              "    from studio import reapdesign as RD\n"
              "    RD.UNLOCKED = False\n"
              "rows = json.loads(sys.argv[1])\n"
              "RB.find = lambda sid, what, n=8, frames=True: [dict(x) for x in rows]\n"
              "RB.sheet = lambda rows, out, title='': out\n"
              "RB._cli_find('zz_design_test', 'map with pins', 3)\n")


def child_run(code, env_file, extra=None, *args):
    env = {k: v for k, v in os.environ.items() if k != "YTA_REAPER_P3_UNLOCK"}
    env.update({"YTA_NETPROXY_ENV": env_file, "PYTHONIOENCODING": "utf-8"}, **(extra or {}))
    return subprocess.run([sys.executable, "-c", code, *args], cwd=ROOT, env=env, capture_output=True, text=True, errors="replace",
                          timeout=180)


def sec_r1_find():
    """F1: the switch on (the live test's .env line, the unlock commit's UNLOCKED = True) kept tools/reaper_borrow_selftest.py green:
    `borrow --find` ends with its LOOK at <sheet>.jpg line (that suite reads the sheet off the LAST line)"""
    if RD is None:
        ok(False, "studio/reapdesign.py")
        return
    rx = r"(\S+\.jpg)\s*$"                                     # (tools/reaper_borrow_selftest.py s1's own regex, on the last line)
    set_lock(False)                                            # the unlock commit: UNLOCKED = True
    try:
        t = find_text()
    finally:
        set_lock(True)
    ls = t.rstrip("\n").splitlines()
    ok(bool(ls) and re.search(rx, ls[-1]) is not None and "python -m studio.reapdesign add" in t,
       f"UNLOCKED = True (the unlock commit): borrow --find names the designed devices and still ENDS with its LOOK at <sheet>.jpg line "
       f"(last line {ls[-1][-60:] if ls else ''!r})")
    envf = os.path.join(TMP, "live_test.env")
    open(envf, "w").write("# the GTA re-reap's live test\nYTA_REAPER_P3_UNLOCK=1\n")
    p = child_run(CHILD_FIND, envf, None, json.dumps(ROWS), "locked")
    ls = (p.stdout or "").rstrip("\n").splitlines()
    ok(p.returncode == 0 and "python -m studio.reapdesign add" in p.stdout and bool(ls) and re.search(rx, ls[-1]) is not None,
       f"the live test's .env line YTA_REAPER_P3_UNLOCK=1 (a fresh process, its module locked - a future lock): the same - the "
       f"sheet is the last line "
       f"({(ls[-1][-60:] if ls else (p.stderr or '')[-160:])!r})")
    g = gold("find.txt") or ""
    ok(p.returncode == 0 and same(norm(p.stdout).replace(next((l + "\n" for l in ls if "reapdesign add" in l), ""), ""), g),
       "... and without its one hint line it is the golden text byte for byte")
    p2 = child_run(CHILD_FIND, ENV0, None, json.dumps(ROWS))
    ls2 = (p2.stdout or "").rstrip("\n").splitlines()
    ok(p2.returncode == 0 and p2.stdout == p.stdout and bool(ls2) and re.search(rx, ls2[-1]) is not None,
       f"as shipped (a fresh process, no tester's switch - a member's PC since 2026-11-27): the same text, the sheet its last "
       f"line ({(ls2[-1][-60:] if ls2 else (p2.stderr or '')[-160:])!r})")


W4 = ("studio.reapdesign", "studio.diagram", "studio.gridstage", "studio.netproxy")
CHILD_IMPORTS = ("import sys\n"
                 "from studio import reapborrow as RB\n"
                 f"W = {W4!r}\n"
                 "a = [m for m in W if m in sys.modules]\n"
                 "if sys.argv[1:] == ['locked']:                  # (2026-11-27: the Designer ships unlocked - a future lock)\n"
                 "    from studio import reapdesign as RD\n"
                 "    RD.UNLOCKED = False\n"
                 "RB._design_hint('zz_design_test')\n"
                 "print('MODS', a, [m for m in W if m in sys.modules])\n")


def sec_r2_imports():
    """F2: a LOCKED borrow --find imported reapdesign + diagram + gridstage + netproxy (~15 ms a call) only to print nothing"""
    import ast
    envf = os.path.join(TMP, "live_test.env")
    open(envf, "w").write("YTA_REAPER_P3_UNLOCK=1\n")
    for label, ef, lk in (("as shipped (a member's PC: unlocked since 2026-11-27)", ENV0, ()),
                          ("locked (UNLOCKED False - a future lock), no tester's switch", ENV0, ("locked",)),
                          ("locked, switched on by the tester's .env line", envf, ("locked",))):
        p = child_run(CHILD_IMPORTS, ef, None, *lk)
        m = re.search(r"MODS (\[.*?\]) (\[.*?\])", p.stdout or "")
        a, b = (ast.literal_eval(m.group(1)), ast.literal_eval(m.group(2))) if m else (None, None)
        ok(a == [] and b is not None and set(b) <= {"studio.reapdesign"},
           f"{label}: borrow --find's hint reads the switch without importing the drawing modules or netproxy ({b if m else (p.stderr or '')[-200:]})")
    if RD is None:
        return
    # the switch's .env reader gives what netproxy._get gives (the PC switches' rule), for every way a .env line is written
    from studio import netproxy as NP
    old_f, old_e, old_v = NP.ENV_FILE, os.environ.get("YTA_NETPROXY_ENV"), os.environ.get(RD.ENV)
    cases = [("YTA_REAPER_P3_UNLOCK=1\n", None), ("export YTA_REAPER_P3_UNLOCK = yes # tester\n", None), ("YTA_REAPER_P3_UNLOCK='on'\n", None),
             ('YTA_REAPER_P3_UNLOCK="1" # quoted\n', None), ("YTA_REAPER_P3_UNLOCK=1\nYTA_REAPER_P3_UNLOCK=0\n", None),
             ("YTA_REAPER_P3_UNLOCK=0\nYTA_REAPER_P3_UNLOCK=true\n", None), ("YTA_REAPER_P3_UNLOCK=\n", "1"), ("# YTA_REAPER_P3_UNLOCK=1\n", None),
             ("# YTA_REAPER_P3_UNLOCK=1\n", "1"), ("YTA_REAPER_P3_UNLOCKED=1\n", None), ("  YTA_REAPER_P3_UNLOCK  =  ON  \n", None), ("", "yes"),
             ("", None), ("YTA_REAPER_P3_UNLOCK=2\n", None)]
    bad = []
    try:
        for i, (txt, ev) in enumerate(cases):
            f = os.path.join(TMP, f"switch_{i}.env")
            open(f, "wb").write(txt.encode("utf-8"))
            NP.ENV_FILE = f
            os.environ["YTA_NETPROXY_ENV"] = f
            if ev is None:
                os.environ.pop(RD.ENV, None)
            else:
                os.environ[RD.ENV] = ev
            want = NP._get(RD.ENV).strip().lower() in ("1", "true", "yes", "on")
            got = RD._switch(RD.ENV)
            if got is not want:
                bad.append((txt.strip(), ev, want, got))
    finally:
        NP.ENV_FILE = old_f
        if old_e is None:
            os.environ.pop("YTA_NETPROXY_ENV", None)
        else:
            os.environ["YTA_NETPROXY_ENV"] = old_e
        if old_v is None:
            os.environ.pop(RD.ENV, None)
        else:
            os.environ[RD.ENV] = old_v
    ok(not bad, f"its .env reader = netproxy._get's rule for {len(cases)} ways a line is written (the last line wins, quotes, export, "
                f"comments, an empty value beats the environment)" + (f": {bad}" if bad else ""))


DROP_ITEMS = [{"kind": "pin", "x": 0.2, "y": 0.55, "label": "AIRPORT", "at_word": "airport"},
              {"kind": "line", "from": [0.2, 0.55], "to": [0.5, 0.4], "label": "40 MIN", "at_word": "minutes"},   # (no points: left out)
              {"kind": "pin", "x": 0.5, "y": 0.4, "label": "OLD TOWN", "at_word": "old"},
              {"kind": "zone", "x": 0.8, "y": 0.62, "r": 0.1, "label": "DOWNTOWN", "at_word": "downtown"}]


def sec_r3_times():
    """F3: a scene that left an item out dropped the word timing of EVERY element (times = one per PLAN item, hf_build's), and the
    build log still said they were on their words"""
    if DG is None or GS is None or RD is None:
        ok(False, "the modules")
        return
    LK = DG.finish_look(WIDE)
    _, _, c = page_of(lambda c: DG.diagram_scene(c, 0.0, 7.0, items=DROP_ITEMS, times=[0.35, 2.15, 3.95, 5.95], look=LK), 7.0)
    js = "\n".join(c.js)
    got = [first_at(js, k) for k in range(3)]
    ok(got == [0.35, 3.95, 5.95], f"the diagram: plan item 2 left out, the others still on their words: 0.35 / 3.95 / 5.95 s ({got})")
    used = getattr(c, "_times_used", None)
    ok(isinstance(used, dict) and used.get("times") == [0.35, 3.95, 5.95] and used.get("left") == [2] and used.get("of") == 4,
       f"... and it tells hf_build what it drew on them (ctx._times_used: {used})")
    st = [{"kind": "pin", "x": 0.3, "y": 0.4, "label": "AIRPORT"}, {"kind": "route", "points": [[0.3, 0.4]], "label": "ESCAPE"},
          {"kind": "building", "x": 0.65, "y": 0.55, "h": 0.45, "label": "BANK"}]
    _, h2, c2 = page_of(lambda c: GS.grid_stage(c, 0.0, 4.0, items=st, times=[0.6, 1.5, 2.4], look=LK), 4.0)
    objs = stage_objs(h2).get("objs") or []
    ok([o.get("t") for o in objs] == [0.6, 2.4], f"the grid stage: a route left out, the building still rises on its word ({[o.get('t') for o in objs]})")
    many = [{"kind": "blimp"}] + [{"kind": "label", "x": 0.1 + 0.08 * k, "y": 0.5, "text": f"L{k}"} for k in range(9)]
    _, _, c3 = page_of(lambda c: DG.diagram_scene(c, 0.0, 9.0, items=many, times=[1.0 + 0.5 * k for k in range(10)], look=LK), 9.0)
    j3 = "\n".join(c3.js)
    got3 = [first_at(j3, k) for k in range(DG.MAX_ITEMS)]
    ok(got3 == [1.5 + 0.5 * k for k in range(DG.MAX_ITEMS)], f"the first 8 drawn of 10 plan items, each on its own plan word ({got3})")
    # a REAL build: the review's card shot (words airport 0.6 / minutes 2.4 / old 4.2 / downtown 6.2, item 2 a 'line' with from / to)
    tp = os.path.join(SD, "theme.py")
    keep = open(tp, encoding="utf-8").read()
    w = f"{SID}_diagram"
    try:
        open(tp, "w", encoding="utf-8").write(RD.write_block(SID, THEME0, {"picks": [{"w": w, "device": "diagram", "name": "diagram"}]}))
        set_lock(False)
        load()
        shots = [{"id": 1, "start": 0.0, "_src": None, "template": {"type": w, "title": "THE ROUTE", "items": DROP_ITEMS, "at_word": "airport"}},
                 {"id": 2, "start": 7.6}]
        project("_rds_drop", PLAN, shots, words_for(10.2, [("airport", 0.6), ("minutes", 2.4), ("old", 4.2), ("downtown", 6.2)]), 10.2)
        page, log = build("_rds_drop")
        want = [round(s - TS.LEAD, 3) for s in (0.6, 4.2, 6.2)]
        line = next((l for l in log.splitlines() if w in l and "each on its word" in l), "")
        ok(all(f"{x:.2f}" in line for x in want) and f"{2.4 - TS.LEAD:.2f}" not in line and "item 2" in line and "left out" in line,
           f"the build log names the times the diagram USED ({want}) and the item it left out ({line.strip()[:170]!r})")
        pj = page
        ok([first_at(pj, k) for k in (1, 2)] == want[1:], f"... and its page starts OLD TOWN / DOWNTOWN on 'old' / 'downtown' "
           f"({[first_at(pj, k) for k in (1, 2)]} - want {want[1:]})")
    finally:
        set_lock(True)
        open(tp, "w", encoding="utf-8").write(keep)
        load()


PHONE = {"kind": "phone", "x": 0.3, "y": 0.5, "title": "POLICE SCANNER", "rows": ["BANK VAN TONIGHT", "NO PHONES AFTER MIDNIGHT", "MEET AT THE DOCKS"]}
PHONE2 = {"kind": "phone", "x": 0.7, "y": 0.5, "title": "SURVEILLANCE", "rows": ["INTERNATIONALLY WANTED", "UNDERCOVER", "SURVEILLANCE TEAM",
                                                                                  "CONFIDENTIALITY", "HELICOPTERS"]}


def sec_r4_phone():
    """F4: in the reaped GTA look (wide faces) a 14-character title went under the notch on 2 lines and 4-word rows overprinted"""
    if DG is None:
        ok(False, "studio/diagram.py")
        return
    LK = DG.finish_look(WIDE)
    ids = []
    hf, _, _ = page_of(lambda c: ids.extend([DG.diagram_scene(c, 0.0, 3.0, items=[PHONE], camera="still", look=LK),
                                             DG.diagram_scene(c, 3.0, 3.0, items=[PHONE2], camera="still", look=LK)]), 6.0)
    B = boxes(hf, [2.9, 5.9], [f"#{e} {s}" for e in ids for s in (".rdz-phonebox", ".rdz-phonebox .notch", ".rdz-phonebox .bar",
                                                                    ".rdz-phonebox .row")])
    ok(B is not None, "the phones measured in the renderer's own headless Chrome (their faces loaded)")
    if B is None:
        return
    for (e, t, ph) in ((ids[0], 2.9, PHONE), (ids[1], 5.9, PHONE2)):
        rs = B.get(round(t, 3)) or []
        box = next((r for r in rs if r["sel"] == f"#{e} .rdz-phonebox"), None)
        notch = next((r for r in rs if r["sel"] == f"#{e} .rdz-phonebox .notch"), None)
        bar = next((r for r in rs if r["sel"] == f"#{e} .rdz-phonebox .bar"), None)
        rows = [r for r in rs if r["sel"] == f"#{e} .rdz-phonebox .row"]
        if not (box and notch and bar and len(rows) == len(ph["rows"])):
            ok(False, f"{ph['title']}: its boxes ({len(rs)} measured)")
            continue
        ok(bar.get("lines") == 1 and bar.get("ty0", 0) >= notch["y1"] - 0.5 and inside(bar, (bar["x0"], bar["y0"], bar["x1"], bar["y1"])),
           f"{ph['title']!r}: its title on ONE line, below the notch, inside its bar ({bar.get('lines')} line(s), font {bar.get('fs')} px, "
           f"top {bar.get('ty0', 0):.0f} / notch bottom {notch['y1']:.0f})")
        bad = [r["text"] for r in rows if r.get("lines", 9) > 2 or not inside(r, (r["x0"], r["y0"], r["x1"], r["y1"]))
               or not inside(r, (box["x0"], box["y0"], box["x1"], box["y1"]))]
        ok(not bad, f"{ph['title']!r}: every row inside its own box and the phone, 2 lines at most (a long word broken or made smaller)"
           + (f" - {bad}" if bad else ""))
        lap = [(a["text"], b_["text"]) for a, b_ in zip(rows, rows[1:]) if "ty1" in a and "ty0" in b_ and a["ty1"] > b_["ty0"] + 0.5]
        ok(not lap, f"{ph['title']!r}: no row prints over the next" + (f" - {lap}" if lap else ""))


def sec_r5_labels():
    """F5: labels were cut mid-word and placed with a 21 px/char guess - long pills ran off the frame or over their own pin; a stat's or
    a gauge's number was never kept in the frame"""
    if DG is None or GS is None:
        ok(False, "the modules")
        return
    sc = DG.scene([{"kind": "label", "x": 0.5, "y": 0.5, "text": "INTERNATIONAL AIRPORT TERMINAL"},
                   {"kind": "pin", "x": 0.4, "y": 0.4, "label": "MAXIMUM SECURITY PENITENTIARY"}])
    got = [x.get("text") or x.get("label") for x in sc["items"]]
    ok(got == ["INTERNATIONAL AIRPORT", "MAXIMUM SECURITY"] and "cut" in " ".join(sc["notes"]),
       f"a text over {DG.TEXT_MAX} characters is cut at its last whole word, said in the build log ({got}; {sc['notes']})")
    gs = GS.scene([{"kind": "pin", "x": 0.4, "y": 0.4, "label": "VICE CITY INTERNATIONAL AIRPORT"}])
    ok(gs["items"][0].get("label") == "VICE CITY INTERNATIONAL" and "cut" in " ".join(gs["notes"]),
       f"... on the grid stage too ({gs['items'][0].get('label')!r})")
    LK = DG.finish_look(WIDE)
    items = [{"kind": "pin", "x": 0.72, "y": 0.3, "label": "VICE CITY INTERNATIONAL"},
             {"kind": "label", "x": 0.95, "y": 0.86, "text": "MAXIMUM SECURITY PENITENTIARY"},
             {"kind": "pin", "x": 0.06, "y": 0.62, "label": "PORT GELLHORN DOCKS"}]
    nums = [{"kind": "stat", "x": 0.93, "y": 0.5, "value": 1200000, "suffix": " FANS", "label": "WATCHING THE TRAILER"},
            {"kind": "gauge", "x": 0.04, "y": 0.3, "value": 87, "text": "87%", "label": "MAXIMUM SECURITY LEVEL"}]
    for cam in ("still", "push"):
        ids = []
        hf, _, _ = page_of(lambda c, cam=cam: ids.extend([DG.diagram_scene(c, 0.0, 4.0, items=items, camera=cam, look=LK),
                                                          DG.diagram_scene(c, 4.0, 4.0, items=nums, camera=cam, look=LK)]), 8.0)
        ts = [1.6, 2.6, 3.95, 5.4, 7.95]
        sels = [f"#{ids[0]} .rdz-pill", f"#{ids[0]} .rdz-pb0", f"#{ids[0]} .rdz-pb2", f"#{ids[1]} .rdz-statv", f"#{ids[1]} .rdz-statl",
                f"#{ids[1]} .rdz-gtext", f"#{ids[1]} .rdz-gauge svg"]
        B = boxes(hf, ts, sels)
        if B is None:
            ok(False, f"camera {cam}: the labels measured")
            continue
        out, cover = [], []
        for t in ts:
            rs = B.get(round(t, 3)) or []
            mine = [r for r in rs if (t < 4.0) == (r["sel"].startswith(f"#{ids[0]}"))]
            for r in mine:
                if r["sel"].endswith((".rdz-pb0", ".rdz-pb2")):             # (a pin stands where the planner put it)
                    continue
                if r["sel"].endswith("svg"):
                    a = (r["x0"], r["y0"], r["x1"], r["y1"])
                else:
                    a = (r.get("tx0", r["x0"]), r.get("ty0", r["y0"]), r.get("tx1", r["x1"]), r.get("ty1", r["y1"]))
                if a[0] < -0.5 or a[1] < -0.5 or a[2] > W_ + 0.5 or a[3] > H_ + 0.5:
                    out.append((t, r["text"][:24] or r["sel"].split()[-1], [round(v) for v in a]))
            if t < 4.0:
                pills = [r for r in mine if r["sel"].endswith(".rdz-pill")]
                for k_, pin in ((0, ".rdz-pb0"), (2, ".rdz-pb2")):
                    head = next((r for r in mine if r["sel"].endswith(pin)), None)
                    pl = next((r for r in pills if r["text"] == items[k_]["label"]), None)
                    if head and pl and hit((pl["x0"], pl["y0"], pl["x1"], pl["y1"]), (head["x0"] + 8, head["y0"], head["x1"] - 8, head["y1"])):
                        cover.append((t, items[k_]["label"]))
        ok(not out, f"camera {cam}: every label, pill, stat and gauge stays inside the 1920x1080 frame at every time measured"
           + (f" - out: {out[:4]}" if out else ""))
        ok(not cover, f"camera {cam}: a pin's label never covers its own pin (it takes the other side)" + (f" - {cover[:3]}" if cover else ""))


W_, H_ = 1920, 1080


def sec_r6_stage():
    """F6: the real reap of the reference GTA channel got an orange grid on a brown floor and a brown map with orange coasts - its
    second colour (peach) drew the ground, and its own plum stage rule was never read"""
    if RD is None or DG is None or GS is None:
        ok(False, "the modules")
        return
    fixture_style(GLOW_SID, GLOW_PY)
    lk = RD.look(GLOW_SID)
    ok(str(lk.get("stage", "")).upper() in ("#1A1222", "#150F1D", "#0B0811"),
       f"the stage comes from the style's own stage rule (.zg-stage's plum gradient), never its glass-card ink ({lk.get('stage')})")
    tone = lk.get("tone") or ""
    ok(bool(tone) and 255 <= hue_of(tone)[0] <= 335 and hue_of(tone)[1] >= 0.2,
       f"... and its glow the stage's own plum nebula ({tone or '-'})")
    ok(str(lk.get("accent2", "")).upper() == "#FAB772", f"its second colour stays its own peach - for highlights ({lk.get('accent2')})")
    ways = {".zx-page{position:absolute;left:0;top:0;right:0;bottom:0;background:#101820}": "#101820",
            ".zx-bg{position:absolute;width:100%;height:100%;background:#F0E6D2}": "#F0E6D2",
            ".zx-stage{position:absolute;inset:0;background:#202020}.zx-flash{position:absolute;inset:0;background:#FFFFFF}": "#202020",
            ".zx-glass{position:absolute;inset:0;background:#000000}.zx-stage-dim{position:absolute;inset:0;background:#111111}": ""}
    got = {css: RD.stage_of({"css": css})[0] for css in ways}
    ok(got == ways, f"a stage rule written any full-frame way is read; a flash / glass / dim layer never is ({list(got.values())})")
    _, h, c = page_of(lambda c: GS.grid_stage(c, 0.0, 6.0, items=STAGE_ITEMS, title="THE ESCAPE", look=lk), 6.0)
    L = (stage_objs(h).get("look") or {})
    hexs = {k: "#%02X%02X%02X" % tuple(L[k]) for k in ("grid", "low") if isinstance(L.get(k), list)}
    ok(hexs.get("grid") and not orange(hexs["grid"]) and 270 <= hue_of(hexs["grid"])[0] <= 350,
       f"the grid stage: its grid lines in the accent's light pink-lavender tint, never the peach ({hexs})")
    ok(hexs.get("low") and not orange(hexs["low"]), f"... its floor's low tone not brown ({hexs.get('low')})")
    _, hm, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=DIA_ITEMS, backdrop="map", look=lk), 4.0)
    mp = hm[hm.find("rdz-map"):]
    fills = re.findall(r'<path d="M[^"]*Z" fill="(#[0-9A-F]{6})" stroke="rgba\((\d+),(\d+),(\d+),', mp)
    land = [f for f, *_ in fills]
    coast = ["#%02X%02X%02X" % tuple(int(x) for x in rgb) for _f, *rgb in fills]
    ok(land and not any(orange(x) for x in land + coast), f"the drawn map: its land and coasts in the stage's plum + the accent's tint, "
       f"never brown / orange ({sorted(set(land))[:2]} / {sorted(set(coast))[:2]})")
    hf, _, _ = page_of(lambda c: GS.grid_stage(c, 0.0, 6.0, items=STAGE_ITEMS[:1], camera="top", look=lk), 6.0)
    f = snap(hf, 5.6)
    ok(f is not None, "a REAL frame of the grid stage in that look")
    if f is not None:
        fl = f.crop((0, 600, 1920, 1080))
        pk, org = hue_px(fl, 270, 345, 0.25, 0.08, 0.95), hue_px(fl, 12, 55, 0.25, 0.08, 0.95)
        ok(pk > 2 * max(org, 1) and pk >= 300, f"... its floor reads pink / lavender on plum, not orange: {pk} pink-purple px, {org} orange px")
        f.save(os.path.join(TMP, "glow_stage_end.png"))


def sec_r7_light():
    """F7: a light-look reaped style got a near-black diagram + stage (the light mode could never trigger) and an invented second colour"""
    if RD is None or DG is None:
        ok(False, "the modules")
        return
    fixture_style(LIGHT_SID, LIGHT_PY)
    lk = RD.look(LIGHT_SID)
    ok(lk.get("mode") == "light" and str(lk.get("stage", "")).upper() == "#F3EBDD" and DG.lum(lk.get("ink", "#FFFFFF")) < 0.1,
       f"a cream-page style draws on its own page (its base colour, never its ruled lines): light mode, stage #F3EBDD, dark ink "
       f"({ {k: lk.get(k) for k in ('mode', 'stage', 'ink')} })")
    ex = DG.EXAMPLES[1]
    hf, html, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=ex["items"] + [dict(PHONE, x=0.5, y=0.5)], title=ex["title"],
                                                     camera="still", look=lk), 4.0)
    pb = re.search(r"\.rdz-phonebox\{[^}]*?background:(#[0-9A-F]{6})", html)
    pr = re.search(r"\.rdz-phonebox \.row\{[^}]*?color:(#[0-9A-F]{6})", html)
    pairs = {"ink on the stage": (lk["ink"], lk["stage"]), "a pill's text on its ground": (lk["ink"], lk["panel"]),
             "the phone's rows": (pr.group(1) if pr else "#000000", pb.group(1) if pb else "#000000")}
    low = {k: round(contrast(*v), 2) for k, v in pairs.items() if contrast(*v) < 4.5}
    ok(not low, f"every text reads in the light look (contrast 4.5 or more)" + (f" - low: {low}" if low else ""))
    f = snap(hf, 3.8)
    if f is not None:
        m = ImageStat.Stat(f).mean
        ok(sum(m) / 3 > 150, f"a REAL frame: the SOLD OUT example on the style's light page (mean colour {[round(x) for x in m]})")
        f.save(os.path.join(TMP, "light_end.png"))
    else:
        ok(False, "a REAL frame of the light look")
    # its second colour: a style that HAS one keeps it (lighter / darker until it stands off the stage); only a style with none gets one
    own = DG.finish_look({"accent": "#FF3DA8", "accent2": "#3A1F6B", "stage": "#0B0D14"})
    ok(abs(hue_of(own["accent2"])[0] - hue_of("#3A1F6B")[0]) <= 12 and abs(DG.lum(own["accent2"]) - DG.lum("#0B0D14")) >= 0.08,
       f"a deep purple second colour on a dark stage stays purple, lifted off the stage ({own['accent2']}) - never another hue")
    none = DG.finish_look({"accent": "#FF3DA8", "stage": "#0B0D14"})
    ok(none["accent2"] != none["accent"], f"... a style with no second colour still gets one ({none['accent2']})")


# ================================================================================================ 8. the 2026-11-16 review (group 2 of 2)
# every check of 8.x failed on 78cb5e1 (group 1's fixes) before its fix
def rd_cli(*a):
    """python -m studio.reapdesign <a> in this process -> (exit code, its console text)"""
    buf, code = io.StringIO(), 0
    with contextlib.redirect_stdout(buf):
        try:
            code = RD.cli(list(a)) or 0
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
    return code, buf.getvalue()


def designed_on(picks):
    """theme.py with a DESIGNED block of these picks [(w, device)], the switch on, the style loaded -> its STYLE (st_of)"""
    open(os.path.join(SD, "theme.py"), "w", encoding="utf-8").write(
        RD.write_block(SID, THEME0, {"picks": [{"w": w, "device": d, "name": d} for w, d in picks]}))
    set_lock(False)
    return st_of(load())


def spoken_words(text, t0, step=0.32):
    """a sentence as words.json's words from t0 on, one every step s"""
    return [{"w": x, "s": round(t0 + i * step, 3), "e": round(t0 + i * step + 0.28, 3)} for i, x in enumerate(text.split())]


NUM_ITEMS = [{"kind": "stat", "x": 0.25, "y": 0.5, "value": 45, "suffix": " SEC", "label": "TO SELL OUT", "at_word": "sold"},
             {"kind": "gauge", "x": 0.52, "y": 0.6, "value": 80, "text": "80%", "label": "DEMAND", "at_word": "demand"},
             {"kind": "chart", "x": 0.78, "y": 0.5, "w": 0.3, "h": 0.4, "values": [60, 70], "labels": ["FIRST", "NEW"],
              "at_word": "tickets"}]


def sec_r8_numbers():
    """G1: a diagram's numbers live in its items - the graphics merge's 'said in that shot' check (plan_gemini.unsaid_numbers) read
    only a flat template's value / number / count / pct / end_year / specs: the review's probe kept a stat 45 " SEC", a gauge 80 %
    and a chart 60 / 70 that nobody said, where a flat stat 45 was left out"""
    if RD is None or DG is None or GS is None:
        ok(False, "the modules")
        return
    tp = os.path.join(SD, "theme.py")
    keep = open(tp, encoding="utf-8").read()
    w, ws = f"{SID}_diagram", f"{SID}_grid3d"
    try:
        st = designed_on([(w, "diagram"), (ws, "stage")])
        pl = st.get("planner") or ""
        ok(pl.count("as the narrator says it in THAT shot") == 2 and "leaves the whole scene out" in pl,
           "the planners are told: every number a scene / stage shows (one in a label too) as the narrator says it in THAT shot")
        sc = {"type": w, "title": "SOLD OUT", "items": NUM_ITEMS}
        bad = PG.unsaid_numbers(sc, lambda: set())
        said = " | ".join(bad)
        ok(all(re.search(r"\b%s\b" % n, said) for n in ("45", "80", "60", "70")),
           f"a diagram's stat 45, gauge 80 % and chart 60 / 70 that nobody says: each named ({bad})")
        ok(PG.unsaid_numbers(sc, lambda: {45, 80, 60, 70}) == [], "... the same numbers said in that shot: nothing to say")
        k_ = dict(sc, items=[dict(NUM_ITEMS[0], suffix="K FANS")])
        ok(PG.unsaid_numbers(k_, lambda: {45000}) == [] and PG.unsaid_numbers(k_, lambda: {450}) != [],
           "a stat's own 'K' reads thousands, as a flat stat's suffix does (45 + 'K FANS' over 45,000)")
        road = {"type": w, "items": [{"kind": "pin", "x": 0.3, "y": 0.6, "label": "AIRPORT"},
                                     {"kind": "road", "points": [[0.3, 0.6], [0.7, 0.4]], "label": "40 MIN"}]}
        ok(PG.unsaid_numbers(road, lambda: set()) != [] and PG.unsaid_numbers(road, lambda: {40}) == [],
           "a number in a label (a road's '40 MIN') is shown too: said, or named - the planner line's 'numbers only as the narrator "
           "says them'")
        stg = {"type": ws, "items": [{"kind": "pin", "x": 0.3, "y": 0.4, "label": "PIER 39"},
                                     {"kind": "building", "x": 0.6, "y": 0.5, "h": 0.4, "label": "BANK"}]}
        ok(PG.unsaid_numbers(stg, lambda: set()) != [] and PG.unsaid_numbers(stg, lambda: {39}) == [],
           "the 3D grid stage's labels the same way")
        gone = {"type": w, "items": [{"kind": "blimp", "x": 0.5, "y": 0.5, "value": 99}, {"kind": "pin", "x": 0.3, "y": 0.5,
                                                                                         "label": "AIRPORT"}]}
        ok(PG.unsaid_numbers(gone, lambda: set()) == [], "an element the scene leaves out shows nothing (no number to say)")
        ok(PG.unsaid_numbers({"type": f"{SID}_tag", "text": "TOP 45"}, lambda: set()) == [],
           "every other template reads as before (a flat template's text is no number it shows)")
        # the graphics merge itself (plan_agents._gfx_row) - the review's probe: one shot says no number, the next says them all
        words = (spoken_words("Demand was huge and the tickets sold out almost at once.", 0.2)
                 + spoken_words("Demand sits at 80 percent: the first game sold for 60, the new one for 70, and the tickets sold out "
                                "in 45 seconds.", 4.2))
        msgs = []
        s1 = {"id": 1, "start": 0.0, "kind": "card", "template": {"type": f"{SID}_title", "text": "SOLD OUT"}}
        c1 = PA._gfx_row(s1, {"template": dict(sc, at_word="demand")}, st, U.template_names(), None, words, 4.0, msgs.append)
        line = next((m for m in msgs if w in m and "left out" in m), "")
        ok(c1[2] == 1 and s1["template"]["type"] == f"{SID}_title" and "45" in line and "80" in line,
           f"the merge: a diagram whose numbers its shot never says is left out, said - its shot keeps what it had ({line[:170]!r})")
        s2, msgs2 = {"id": 2, "start": 4.0, "kind": "card"}, []
        c2 = PA._gfx_row(s2, {"template": dict(sc, at_word="demand")}, st, U.template_names(), None, words, 12.0, msgs2.append)
        ok(c2[0] == 1 and (s2.get("template") or {}).get("type") == w, f"... the shot that says them keeps it ({msgs2})")
        set_lock(True)
        ok(PG.unsaid_numbers(sc, lambda: set()) == [], "locked: the device draws nothing, so it shows no number - the merge as before")
    finally:
        set_lock(True)
        open(tp, "w", encoding="utf-8").write(keep)
        load()


# the 3D grid stage's draw code (gridstage.DEF) run in node on a canvas that records every fill / stroke: the object that paints it
# (its DRAW table wrapped by name) and its screen paths, frame by frame - no browser, the same code the page runs
# - a run's "labs" ([width, height] px | None per object): its page labels (.rdg-l<i>), each one's transform / opacity recorded
# - each call's "style" (the fillStyle / strokeStyle it was painted in) and "at" (how many object calls came before it); the front
#   view's street (DEF's GROUND table, wrapped by name as well) in its frame's "ground", apart from the objects' calls
PAINT_JS = r"""const fs = require("fs");
const [, , defPath, specPath, out] = process.argv;
global.window = {devicePixelRatio: 1};
const TABLE = "var DRAW={ring:ring,route:route,pin:pin,building:boxf,tower:boxf,figure:figure,label:flab," +
  "car:car,tape:tape,lamp:lamp,pool:pool};";
let src = fs.readFileSync(defPath, "utf8");
if (src.indexOf(TABLE) < 0) { console.error("the stage's DRAW table is not in its code"); process.exit(2); }
src = src.replace(TABLE, "var DRAW=window.__wrap(" + TABLE.slice(9, -1) + ");");
src = src.replace("var GROUND={street:street};", "var GROUND=window.__wrap({street:street});");
let cur = null;
window.__wrap = (D) => { const o = {}; for (const k of Object.keys(D)) o[k] = function (ob) { const was = cur; cur = {kind: k, ob};
  try { return D[k].apply(this, arguments); } finally { cur = was; } }; return o; };
eval(src);
const spec = JSON.parse(fs.readFileSync(specPath, "utf8")), res = [];
for (const run of spec.runs) {
  const S = run.S, calls = [], ground = [];
  let path = [], sub = null;
  const rec = (op, style) => { if (cur) (cur.kind === "street" ? ground : calls).push({op, i: S.objs.indexOf(cur.ob), kind: cur.kind,
    path: path.map(p => p.slice()), style, at: calls.length}); };
  const g = {lineCap: "", lineJoin: "", strokeStyle: "", fillStyle: "", lineWidth: 1, setTransform() {}, fillRect() {},
    clearRect() { calls.push({op: "clear", i: -1, kind: "", path: []}); },
    createLinearGradient() { return {addColorStop() {}}; }, createRadialGradient() { return {addColorStop() {}}; },
    beginPath() { path = []; sub = null; }, moveTo(x, y) { sub = [[x, y]]; path.push(sub); },
    lineTo(x, y) { if (!sub) { sub = [[x, y]]; path.push(sub); } else sub.push([x, y]); }, closePath() {},
    arc(x, y, r) { sub = null; const c = []; for (let k = 0; k < 16; k++) c.push([x + r * Math.cos(k * Math.PI / 8), y + r * Math.sin(k * Math.PI / 8)]); path.push(c); },
    stroke() { rec("stroke", this.strokeStyle); }, fill() { rec("fill", this.fillStyle); }};
  const labs = (S.objs || []).map((o, i) => (run.labs && run.labs[i]) ?
    {offsetWidth: run.labs[i][0], offsetHeight: run.labs[i][1], style: {}} : null);
  const cv = {getContext: () => g, width: 0, height: 0, style: {},
    parentNode: {querySelector: (q) => q.indexOf(".rdg-l") === 0 ? labs[+q.slice(6)] || null : null}};
  const draw = window.RDGS(cv, S), frames = [];
  const seen = () => labs.map(l => l && {transform: l.style.transform, opacity: l.style.opacity});
  for (const t of run.times) { calls.length = 0; draw(t); frames.push({t, calls: calls.slice(), labs: seen(), ground: ground.splice(0)}); }
  res.push(frames);
}
fs.writeFileSync(out, JSON.stringify(res));
"""


def stage_paint(runs):
    """[{"S": the stage's objects + look (stage_objs), "times": [its own time, ...], "labs": its page labels' [width, height] px
    | None per object (optional)}] -> per run, per time {"t", "calls": [{op, i (the object), kind, path, style: the fillStyle /
    strokeStyle it was painted in, at: its place}] in the order they are painted, "ground": [the front view's street - its calls
    the same, "at" = how many object calls came before it], "labs": [{"transform", "opacity"} each label was left with | None]} -
    None when node cannot run it (said)"""
    js, dp = os.path.join(TMP, "paint.cjs"), os.path.join(TMP, "gridstage_def.js")
    open(js, "w", encoding="utf-8").write(PAINT_JS)
    open(dp, "w", encoding="utf-8").write(GS.DEF)
    tag = time.time_ns()
    spec, out = os.path.join(TMP, f"paint_{tag}.json"), os.path.join(TMP, f"painted_{tag}.json")
    json.dump({"runs": runs}, open(spec, "w", encoding="utf-8"))
    r = subprocess.run(["node", js, dp, spec, out], cwd=ROOT, capture_output=True, text=True, errors="replace", timeout=120)
    if r.returncode or not os.path.isfile(out):
        print((r.stdout or "")[-300:], (r.stderr or "")[-600:])
        return None
    return json.load(open(out, encoding="utf-8"))


def in_poly(q, poly, inset=0.0):
    """q lies inside the convex polygon poly, at least inset px from each of its edges"""
    sgn = 0
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        ln = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 or 1.0
        d = ((x2 - x1) * (q[1] - y1) - (y2 - y1) * (q[0] - x1)) / ln
        if abs(d) < inset:
            return False
        s = 1 if d > 0 else -1
        if sgn and s != sgn:
            return False
        sgn = s
    return True


def overpaint(calls):
    """the floor's marks (a ring's, a route's) painted AFTER a building / tower face that covers them -> {(floor object, box object)}:
    the camera is above the floor, so a floor point inside a box's outline is behind that box"""
    faces, bad = [], set()
    for n, c in enumerate(calls):
        if c["kind"] in ("building", "tower") and c["op"] == "fill":
            faces += [(n, c["i"], p) for p in c["path"] if len(p) == 4]
        elif c["kind"] in ("ring", "route"):
            for p in c["path"]:
                for a, b in zip(p, p[1:]):
                    for u in (0.1, 0.3, 0.5, 0.7, 0.9):
                        q = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
                        bad |= {(c["i"], fi) for fn_, fi, fp in faces if fn_ < n and in_poly(q, fp, 3.0)}
    return bad


def sec_r8_stage_order():
    """G2: the 3D stage painted its objects in the order of their floor centre's depth - a route or ring whose middle is nearer the
    camera than a building was painted over the building's faces (the planners' own examples: ESCAPE across the BANK's front, the
    POLICE ZONE's far arc across the RADIO TOWER standing inside it)"""
    if GS is None or RD is None:
        ok(False, "the modules")
        return
    if not shutil.which("node"):
        ok(False, "node (the stage's draw code is run in it)")
        return
    lk = DG.finish_look(RD.SAMPLE_LOOK)
    runs = []
    for ex in GS.EXAMPLES:                                     # (the builder's sample: each example 5 s, frames up to its end)
        _, h, _ = page_of(lambda c, ex=ex: GS.grid_stage(c, 0.0, 5.0, items=ex["items"], title=ex.get("title", ""),
                                                         camera=ex.get("camera", "orbit"), look=lk), 5.0)
        runs.append({"S": stage_objs(h), "times": [2.6, 3.4, 4.2, 4.8]})
    res = stage_paint(runs)
    ok(res is not None and len(res) == len(runs), "the stage's own draw code run on a recording canvas (node)")
    if res is None:
        return
    for i, (ex, frames) in enumerate(zip(GS.EXAMPLES, res)):
        labels = [o.get("label") or o.get("text") or o["kind"] for o in ex["items"]]
        n_floor = sum(1 for f in frames for c in f["calls"] if c["kind"] in ("ring", "route"))
        n_box = sum(1 for f in frames for c in f["calls"] if c["kind"] in ("building", "tower") and c["op"] == "fill")
        bad = sorted({(f["t"], labels[a], labels[b]) for f in frames for a, b in overpaint(f["calls"])})
        ok(n_floor > 0 and n_box > 0 and not bad, f"example {i + 1}: no ring / route is painted over a building or tower standing on it "
           f"({n_floor} floor marks, {n_box} box faces)" + (f" - over it: {bad[:4]}" if bad else ""))


def sec_r8_chart_lang():
    """G3: a chart's values were written in English (Python's '12,000' / '2.5') on every page, while the stat counter beside them
    reads '12.000' / '2,5' on a German one (hf_build's VL.page_numbers rewrites only the counters)"""
    if DG is None:
        ok(False, "studio/diagram.py")
        return
    from studio import vlang as VL
    LK = DG.finish_look(WIDE)
    items = [{"kind": "chart", "x": 0.3, "y": 0.5, "values": [12000, 15000], "labels": ["2013", "2026"]},
             {"kind": "chart", "x": 0.72, "y": 0.5, "values": [2.5, 4.1], "labels": ["A", "B"]},
             {"kind": "stat", "x": 0.5, "y": 0.86, "value": 12000, "label": "FANS"}]
    import html as _html
    for lang in ("en", "de", "fr", "es", "pt"):
        VL.use(lang)                                            # (hf_build's @VL.for_page: the page's language while it builds)
        try:
            _, page, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=items, camera="still", look=LK), 4.0)
        finally:
            VL.use("en")
        got = {(int(a), int(b)): _html.unescape(v) for a, b, v in re.findall(r'class="rdz-txt rdz-cv(\d+)_(\d+)"[^>]*>([^<]*)<', page)}
        have = [got.get(k) for k in ((0, 0), (0, 1), (1, 0), (1, 1))]
        want = [VL.num(12000, 0, lang), VL.num(15000, 0, lang), VL.num(2.5, 1, lang), VL.num(4.1, 1, lang)]
        ok(have == want, f"{lang}: the chart's values in the video's language, the way its stat counter writes them ({have} - want {want})")
    _, page, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=[{"kind": "chart", "x": 0.5, "y": 0.5, "values": [2026, 60]}],
                                                    camera="still", look=LK), 4.0)
    got = re.findall(r'class="rdz-txt rdz-cv0_\d+"[^>]*>([^<]*)<', page)
    ok(got == ["2026", "60"], f"a number under 10,000 (a year) keeps its digits as written ({got})")


ONE_OFFS = ["isometric 3D city (v1_w2 63.8): the drawn city scene the channel builds once",
            "G-BUFFER layered-cards fan (v3_w2 29.6-42.1)",
            "line chart (v1 12:48, 13:50)",
            "neon room (v1 + v3: drawn scenes, not overlays)",
            {"name": "police grid", "seen": ["v2_w1@7.2"], "why": "the police video's own map"}]


def sec_r8_oneoff():
    """G4: `add` turned a TEXT one-off - the '<name> (<ref> <s>): <why>' form app.reaper check reads and asks for - into a device with
    no sighting (ref '', seen []) while it printed '(its sighting kept)'"""
    if RD is None:
        ok(False, "studio/reapdesign.py")
        return
    tp, dj = os.path.join(SD, "theme.py"), os.path.join(SD, "research", "devices.json")
    keep_t, keep_d = open(tp, encoding="utf-8").read(), open(dj, encoding="utf-8").read()
    try:
        open(tp, "w", encoding="utf-8").write(THEME0)
        json.dump(dict(DEVICES0, one_offs=ONE_OFFS), open(dj, "w", encoding="utf-8"), indent=1)
        set_lock(False)
        load()
        for name, device, what, want in (("isometric 3D city", "stage", "city", ["v1_w2@63.8"]),
                                         ("G-BUFFER layered-cards fan", "diagram", "gbuf", ["v3_w2@29.6"]),
                                         ("line chart", "diagram", "lines", ["v1@768", "v1@830"]),
                                         ("police grid", "stage", "police", ["v2_w1@7.2"])):
            c, out = rd_cli("add", SID, device, "--as", f"{SID}_{what}", "--name", name, "--no-frame")
            dev = next((d for d in json.load(open(dj, encoding="utf-8"))["devices"] if d.get("name") == name), {})
            line = next((x for x in out.splitlines() if "devices.json" in x), "")
            ok(c == 0 and dev.get("seen") == want and dev.get("ref") == want[0] and "kept" in line and want[0] in line,
               f"the one-off {name!r} becomes the device with its sighting(s) {want} - its ref the first ({dev.get('ref')!r}, "
               f"{dev.get('seen')}; {line.strip()[:150]!r})")
        c, out = rd_cli("add", SID, "diagram", "--as", f"{SID}_room", "--name", "neon room", "--no-frame")
        dev = next((d for d in json.load(open(dj, encoding="utf-8"))["devices"] if d.get("name") == "neon room"), {})
        line = next((x for x in out.splitlines() if "devices.json" in x), "")
        ok(c == 0 and dev.get("seen") == [] and "kept" not in line and "no moment" in line,
           f"a one-off that names no moment (only its videos) becomes the device without one - and add never says it was kept "
           f"({line.strip()[:150]!r})")
        left = json.load(open(dj, encoding="utf-8")).get("one_offs")
        ok(left == [], f"... each of them left the one-offs ({left})")
    finally:
        set_lock(True)
        open(tp, "w", encoding="utf-8").write(keep_t)
        open(dj, "w", encoding="utf-8").write(keep_d)
        load()


def sec_r8_lists():
    """G5: a string where a list goes was split into its letters (a phone's rows N / E / W, a chart's bars 6 / 0 / 0 / 0 / 7 / 0 labelled
    F / I / R / S / T) and a dict row drew its Python repr"""
    if DG is None:
        ok(False, "studio/diagram.py")
        return

    def one(it):
        try:
            sc = DG.scene([it, {"kind": "pin", "x": 0.2, "y": 0.2, "label": "PIN"}])
        except Exception as e:                                 # noqa: BLE001 - (the code before: a TypeError on a bare number)
            return None, f"raised {type(e).__name__}"
        return next((x for x in sc["items"] if x["kind"] == it["kind"]), None), " | ".join(sc["notes"])
    ph, n = one({"kind": "phone", "x": 0.5, "y": 0.5, "title": "TIPS", "rows": "NEW TIP, BANK VAN"})
    ok(ph is not None and ph["rows"] == ["NEW TIP", "BANK VAN"] and "comma" in n,
       f"a phone's rows written as one text: its parts at its commas, said ({ph and ph['rows']}; {n})")
    ph, n = one({"kind": "phone", "x": 0.5, "y": 0.5, "title": "TIPS", "rows": [{"text": "NEW TIP"}, {"label": "BANK VAN"}, "TONIGHT"]})
    ok(ph is not None and ph["rows"] == ["NEW TIP", "BANK VAN", "TONIGHT"],
       f"a row written as {{\"text\": ...}}: its words, never its Python repr ({ph and ph['rows']})")
    ph, n = one({"kind": "phone", "x": 0.5, "y": 0.5, "title": "BANK", "rows": "$1,200, SENT"})
    ok(ph is not None and ph["rows"] == ["$1,200", "SENT"], f"... a number's own comma never splits it ({ph and ph['rows']})")
    for v in ("60, 70", "1200", 1200, {"a": 60}):
        ch, n = one({"kind": "chart", "x": 0.5, "y": 0.5, "values": v, "labels": "FIRST"})
        ok(ch is None and "values" in n and "list" in n, f"a chart whose values {v!r} are no list of numbers is left out, said - never "
           f"bars of its letters ({(ch or {}).get('values')}; {n})")
    ch, n = one({"kind": "chart", "x": 0.5, "y": 0.5, "values": [60, 70], "labels": "FIRST, NEW"})
    ok(ch is not None and ch["labels"] == ["FIRST", "NEW"], f"its labels written as one text: at its commas ({ch and ch['labels']})")
    ch, n = one({"kind": "chart", "x": 0.5, "y": 0.5, "values": [{"value": 60, "label": "2013"}, {"value": 70, "label": "2026"}]})
    ok(ch is not None and ch["values"] == [60, 70] and ch["labels"] == ["2013", "2026"],
       f"values written as {{\"value\", \"label\"}}: each its value and its label - never a number read off its repr "
       f"({ch and ch['values']} / {ch and ch['labels']})")
    cd, n = one({"kind": "card", "x": 0.5, "y": 0.5, "title": "THE PLAN", "lines": "BANK VAN, 2 GUARDS"})
    ok(cd is not None and cd["lines"] == ["BANK VAN", "2 GUARDS"], f"a card's lines the same way ({cd and cd['lines']})")


TOP_JS = r"""const path = require("path"), fs = require("fs"), url = require("url");
const [, , root, exe, page, spec, out] = process.argv;
const pp = require(path.join(root, "node_modules", "puppeteer-core"));
(async () => {
  const b = await pp.launch({executablePath: exe, headless: "shell", args: ["--allow-file-access-from-files", "--no-sandbox"]});
  try {
    const p = await b.newPage();
    await p.setViewport({width: 1920, height: 1080, deviceScaleFactor: 1});
    await p.goto(url.pathToFileURL(page).href, {waitUntil: "load", timeout: 60000});
    const S = JSON.parse(fs.readFileSync(spec, "utf8"));
    const res = await p.evaluate(async (S) => {
      await document.fonts.ready;
      const tl = window.__timelines && window.__timelines.main;
      if (tl) tl.seek(S.t, false);
      const skip = (q) => S.ignore.some(s => q.closest && q.closest(s));
      const o = [];
      for (const e of document.querySelectorAll(S.sel)) {
        const r = e.getBoundingClientRect();
        let top = 0, n = 0;
        for (let i = 1; i <= 5; i++) for (let j = 1; j <= 3; j++) {
          const st = document.elementsFromPoint(r.left + r.width * i / 6, r.top + r.height * j / 4).filter(q => !skip(q));
          n++;
          if (st.length && (st[0] === e || e.contains(st[0]))) top++;
        }
        o.push({text: (e.textContent || "").trim().slice(0, 40), top, n});
      }
      return o;
    }, S);
    fs.writeFileSync(out, JSON.stringify(res));
  } finally {
    await b.close();
  }
})().catch(e => { console.error(String((e && e.stack) || e)); process.exit(1); });
"""


def on_top(hf, t, sel, ignore):
    """[{text, top, n}] - each element of sel: at how many of n points inside it IT is what the page shows on top (the renderer's own
    headless Chrome, elementsFromPoint at time t; the layers in ignore - a vignette over everything - aside) | None"""
    exe = chrome()
    if not exe:
        print("  (no headless Chrome: hyperframes browser path printed none)")
        return None
    from studio import vendor
    vendor.localize(hf)
    js = os.path.join(TMP, "top.cjs")
    open(js, "w", encoding="utf-8").write(TOP_JS)
    tag = time.time_ns()
    spec, out = os.path.join(hf, f"_top_{tag}.json"), os.path.join(hf, f"_topout_{tag}.json")
    json.dump({"t": round(float(t), 3), "sel": sel, "ignore": list(ignore)}, open(spec, "w", encoding="utf-8"))
    r = subprocess.run(["node", js, ROOT, exe, os.path.join(hf, "index.html"), spec, out], cwd=ROOT, capture_output=True, text=True,
                       errors="replace", timeout=300)
    if r.returncode or not os.path.isfile(out):
        print((r.stdout or "")[-300:], (r.stderr or "")[-600:])
        return None
    return json.load(open(out, encoding="utf-8"))


def sec_r8_label_layer():
    """G6: each label pill sat in its own element's layer and the diagram placed no label off another element - a later element hid
    it (a HOTEL on Ocean Drive covered the street's name: only '| O' was left)"""
    if DG is None:
        ok(False, "studio/diagram.py")
        return
    LK = DG.finish_look(WIDE)
    items = [{"kind": "street", "from": [0.45, 0.75], "to": [0.95, 0.7], "label": "OCEAN DRIVE"},
             {"kind": "building", "x": 0.7, "y": 0.73, "w": 0.1, "floors": 8, "label": "HOTEL"},
             {"kind": "pin", "x": 0.3, "y": 0.42, "label": "AIRPORT"},
             {"kind": "phone", "x": 0.42, "y": 0.4, "title": "TIPS", "rows": ["BANK VAN", "TONIGHT"]}]
    for cam in ("still", "push"):
        ids = []
        hf, _, _ = page_of(lambda c, cam=cam: ids.append(DG.diagram_scene(c, 0.0, 4.0, items=items, camera=cam, look=LK)), 4.0)
        e = ids[0]
        T = on_top(hf, 3.9, f"#{e} .rdz-pill", [f"#{e} .rdz-vig", f"#{e} .rdz-title"])
        B = boxes(hf, [3.9], [f"#{e} .rdz-pill", f"#{e} .rdz-bd1 rect", f"#{e} .rdz-bd1 polygon", f"#{e} .rdz-phonebox",
                              f"#{e} .rdz-pb2", f"#{e} .rdz-cam"])
        if T is None or B is None:
            ok(False, f"camera {cam}: the labels measured in the renderer's own headless Chrome")
            continue
        hidden = [(x["text"], f"{x['top']}/{x['n']}") for x in T if x["top"] < x["n"]]
        ok(len(T) == 3 and not hidden, f"camera {cam}: every label pill is on top of every element (a later one never hides it)"
           + (f" - hidden: {hidden}" if hidden else ""))
        rs = B.get(3.9) or []
        pills = {r["text"]: (r["x0"], r["y0"], r["x1"], r["y1"]) for r in rs if r["sel"].endswith(".rdz-pill")}
        solid = [("HOTEL", (r["x0"], r["y0"], r["x1"], r["y1"])) for r in rs if ".rdz-bd1" in r["sel"]]
        solid += [("the phone", (r["x0"], r["y0"], r["x1"], r["y1"])) for r in rs if r["sel"].endswith(".rdz-phonebox")]
        solid += [("the AIRPORT pin", (r["x0"], r["y0"], r["x1"], r["y1"])) for r in rs if r["sel"].endswith(".rdz-pb2")]
        over = sorted({(t, what) for t, pb in pills.items() for what, sb in solid if hit(pb, sb)
                       and not (t == "HOTEL" and what == "HOTEL") and not (t == "AIRPORT" and what == "the AIRPORT pin")})
        ok(len(pills) == 3 and not over, f"camera {cam}: no label covers another element (Ocean Drive's name off the hotel, the "
           f"airport's off the phone)"
           + (f" - over: {over}" if over else ""))
        od = pills.get("OCEAN DRIVE")
        cv = next(((r["x0"], r["y0"], (r["x1"] - r["x0"]) / W_) for r in rs if r["sel"].endswith(".rdz-cam")), None)
        if od is not None and cv is not None and cv[2] > 0:     # (2026-11-26, Fix 3a: the push ENDS centred, the whole scene moved
            od = tuple((v - cv[i % 2]) / cv[2] for i, v in enumerate(od))   # with it - where the pill stands IN the scene)
        near = od is not None and 0.45 * W_ - 40 <= (od[0] + od[2]) / 2 <= 0.95 * W_ + 40 and 0.62 * H_ <= (od[1] + od[3]) / 2 <= 0.84 * H_
        ok(near, f"camera {cam}: ... and it stays by its street ({[round(v) for v in od] if od else None})")


# ================================================================================================ 9. the branch's final check
# (2026-11-16) its gauge / chart checks failed on 05b2d58 (group 2's fixes) before the fix
GAUGE80 = {"kind": "gauge", "x": 0.5, "y": 0.45, "value": 80, "text": "80%"}


def sec_final_labels():
    """scene() gave a gauge / a chart with no "label" its "text" / "title" as its label too: a gauge with only its reading drew "80%"
    on the dial AND again under it as its label, and shown() listed a chart's title twice (the graphics merge's message said it
    twice). Only an explicit "label" is theirs now; every other kind as before"""
    if DG is None or RD is None:
        ok(False, "the modules")
        return
    named, chart = dict(GAUGE80, label="DEMAND"), {"kind": "chart", "x": 0.5, "y": 0.5, "values": [60, 70], "title": "TOP 45"}
    shows = lambda it: [s["value"] for _, s in DG.shown({"items": [it]})]
    g, n, ce = (DG.scene([it])["items"][0] for it in (GAUGE80, named, chart))
    ok(g.get("text") == "80%" and not g.get("label") and shows(GAUGE80).count("80%") == 1,
       f"a gauge with only its reading: its reading, never its label too - shown() lists it once ({g.get('label')!r}; {shows(GAUGE80)})")
    ok(ce.get("title") == "TOP 45" and not ce.get("label") and shows(chart).count("TOP 45") == 1,
       f"a chart with only a title: its title, never its label too - shown() lists it once ({ce.get('label')!r}; {shows(chart)})")
    ok(n.get("label") == "DEMAND" and n.get("text") == "80%" and shows(named).count("DEMAND") == 1 and shows(named).count("80%") == 1,
       f"a gauge WITH a label keeps it: its reading and its label, each listed once ({shows(named)})")
    oth = DG.scene([{"kind": "pin", "x": 0.2, "y": 0.3, "text": "AIRPORT"}, {"kind": "building", "x": 0.6, "y": 0.8, "title": "BANK"},
                    {"kind": "stat", "x": 0.5, "y": 0.5, "value": 45, "text": "FANS"}])["items"]
    ok([x.get("label") for x in oth] == ["AIRPORT", "BANK", "FANS"],
       f"every other kind as before: its text / title is its label when it has none ({[x.get('label') for x in oth]})")
    LK, ids = DG.finish_look(WIDE), []
    hf, _, _ = page_of(lambda c: ids.extend([DG.diagram_scene(c, 0.0, 4.0, items=[GAUGE80], camera="still", look=LK),
                                             DG.diagram_scene(c, 4.0, 4.0, items=[named], camera="still", look=LK)]), 8.0)
    B = boxes(hf, [3.9, 7.9], [f"#{e} .rdz-cam" for e in ids]) or {}      # (every text the scene draws, under its camera)
    t1 = next((r["text"] for r in B.get(3.9, []) if r["sel"] == f"#{ids[0]} .rdz-cam"), None)
    t2 = next((r["text"] for r in B.get(7.9, []) if r["sel"] == f"#{ids[1]} .rdz-cam"), None)
    ok(t1 is not None and t1.count("80%") == 1, f"its page at its end (the renderer's own headless Chrome): the dial reads 80% ONCE - "
       f"no label under it repeating it ({t1!r})")
    ok(t2 is not None and t2.count("80%") == 1 and t2.count("DEMAND") == 1,
       f"... a gauge WITH a label shows its reading and its label ({t2!r})")
    tp = os.path.join(SD, "theme.py")
    keep = open(tp, encoding="utf-8").read()
    try:
        designed_on([(f"{SID}_diagram", "diagram")])
        said = PG.unsaid_numbers({"type": f"{SID}_diagram", "items": [GAUGE80, chart]}, lambda: {60, 70})
        ok(sum("'80%'" in x for x in said) == 1 and sum("TOP 45" in x for x in said) == 1,
           f"the graphics merge names the gauge's 80% and the chart title's 45 nobody says ONCE each ({said})")
    finally:
        set_lock(True)
        open(tp, "w", encoding="utf-8").write(keep)
        load()


# ================================================================================================ 10.0 guard: the scenes' drawing
# (2026-11-26, the Designer + grid stage release fixes, part 1 - it lands first) studio/diagram.py is SHARED: draw_layer and its
# drawers (pin, stat, gauge, chart, _appear, _css, _Draw, labels) draw the Reaper scenes, ON for members (studio/scenes.py:
# UNLOCKED = True), and every later diagram.py part must leave them byte for byte. The scenes' QA set (scenes.qa_build) is drawn
# twice in this process: by this checkout's diagram.py and by the base's (its source from git, this checkout's path as its
# __file__ - the same fonts, library and modules around it)
RDS_BASE = "72ee6b92"           # (main when these fixes were designed; RDS_BASE=<ref> picks another. Bump this default ONLY in a
#                                 commit that changes draw_layer on purpose. Text FX's title_fx did - but scenes.reaper_scene
#                                 passes it only with a hook, and neither run draws Text FX (qa_drawn): the base stays)


def base_diagram(base):
    """studio/diagram.py as `base` has it -> (its module | None, why): `git -C ROOT show <base>:studio/diagram.py` exec'd into a
    fresh module studio._diagram_base whose __file__ is this checkout's studio/diagram.py (every path it computes - FONTS - is this
    one's; its code named <base:studio/diagram.py>: a traceback never shows this checkout's lines for it). No git, no such ref or
    a source that does not load: None + why - a FAIL, never a silent pass"""
    import types
    try:
        r = subprocess.run(["git", "-C", ROOT, "show", f"{base}:studio/diagram.py"], capture_output=True, encoding="utf-8",
                           timeout=120, env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        return None, f"git could not run here ({type(e).__name__}: {str(e)[:160]})"
    if r.returncode or not (r.stdout or "").strip():
        return None, (f"`git show {base}:studio/diagram.py` gave nothing - no git checkout here, or no such ref (exit "
                      f"{r.returncode}: {(r.stderr or '').strip()[-200:]})")
    mod = types.ModuleType("studio._diagram_base")
    mod.__file__, mod.__package__ = os.path.join(ROOT, "studio", "diagram.py"), "studio"
    try:
        exec(compile(r.stdout, f"<{base}:studio/diagram.py>", "exec"), mod.__dict__)
    except Exception as e:                                     # noqa: BLE001 - said: the base's source does not load here
        return None, f"{base}:studio/diagram.py does not load here ({type(e).__name__}: {str(e)[:200]})"
    return mod, f"{base}:studio/diagram.py"


def qa_drawn(d, full, mod=None):
    """studio.scenes.qa_build(d, full) -> (cases, refused, its log lines, {picture: bytes} of d/media, seconds) - drawn by this
    checkout's studio/diagram.py, or by mod: sys.modules['studio.diagram'] and the studio package's .diagram are mod meanwhile
    (scenes imports diagram inside its functions: each `from studio import diagram` of the call reads the package's attribute),
    both put back in finally. (the stack review, 2026-11-26) Both runs without the Text FX cases (scenes.qa_tfx_cases) and the
    font hook scene (scenes._qa_hook) - put back in finally too: Text FX (ON since 2026-11-27: scenes.TFX_ON) draws through
    draw_layer's title_fx, which the base has not (its own checks: tools/scenes_selftest.py)"""
    import studio
    from studio import scenes as SC
    keep, log, t = (sys.modules["studio.diagram"], studio.diagram), [], time.time()
    keep_fx = (SC.qa_tfx_cases, SC._qa_hook)
    try:
        SC.qa_tfx_cases, SC._qa_hook = (lambda full=False: []), (lambda *a, **k: None)
        if mod is not None:
            sys.modules["studio.diagram"] = studio.diagram = mod
        with contextlib.redirect_stdout(io.StringIO()):
            cases, refused = SC.qa_build(d, full=full, log=log.append)
    finally:
        sys.modules["studio.diagram"], studio.diagram = keep
        SC.qa_tfx_cases, SC._qa_hook = keep_fx
    md, media = os.path.join(d, "media"), {}
    for f in (sorted(os.listdir(md)) if os.path.isdir(md) else []):
        with open(os.path.join(md, f), "rb") as fh:
            media[f] = fh.read()
    return cases, refused, log, media, time.time() - t


def helper_calls(base):
    """the helpers studio/scenes.py calls directly, each with fixed inputs -> [(the call, fn(module) -> its answer)]: finish_look,
    ctx_look, box for every camera of the base (+ an unknown one), text_px in Mont, an Anton face, a text face's files and an
    unknown face, pill_w, _num_parts, _fmt_end, esc, rgba, face_file, _num and W / H / OVERSCAN / FOOT_FADE / FONTS"""
    from types import SimpleNamespace as _NS
    anton, body = [("ZZD Display", "Anton-Regular.ttf", "400")], [("Body", "Montserrat-Medium.ttf", "500 700")]
    looks = [None, {}, {"accent": PINK, "accent2": CYAN, "stage": PLUM, "light": MOON, "display": "ZZD Display", "faces": anton},
             {"accent": "#C2410C", "stage": "#F4EBDD", "dark": "#1A1410"}, {"accent": CYAN, "accent2": CYAN, "stage": "#0B0D14"},
             {"accent": PINK, "accent2": "#1E1030", "stage": PLUM, "light": "#556070", "text": "Body", "files": body}]
    ctxs = [_NS(theme={"accent": PINK, "background": PLUM}, accent=None), _NS(theme={"accent": "#F5C518"}, accent=CYAN), _NS()]
    faces = [({}, "Mont"), ({"faces": anton}, "ZZD Display"), ({"files": body}, "Body"), ({}, "No Such Face")]
    texts = ["THE PRICE DROP", "Montréal's harbour pilot", "$410,000,000", "", "W" * 28]
    sizes = [(30, 800, 0.05, True), (66, 900, 0.02, True), (118, 400, 0.0, False), (24, 700, 0.12, True)]
    nums = [("11.2", "$", "M"), ("45,000", "", " TONS"), ("410,000,000", "$", ""), ("2024", "", ""), ("12500", "", ""),
            ("-3.5", "", "%"), ("800", "", " HP"), ("NOTHING", "", "")]
    calls = [(f"finish_look({lk!r})", lambda m, lk=lk: m.finish_look(lk)) for lk in looks]
    calls += [(f"ctx_look({vars(c)!r})", lambda m, c=c: m.ctx_look(c)) for c in ctxs]
    calls += [(f"box({c!r})", lambda m, c=c: m.box(c)) for c in tuple(getattr(base, "CAMERAS", ())) + ("no such camera",)]
    calls += [(f"text_px({fam}, {t!r}, {s})", lambda m, lk=lk, fam=fam, t=t, s=s: m.text_px(lk, t, s[0], fam, *s[1:]))
              for lk, fam in faces for t in texts for s in sizes]
    calls += [(f"pill_w({lk.get('text', 'Mont')}, {t!r}, {sub!r})", lambda m, lk=lk, t=t, sub=sub: m.pill_w(lk, t, sub))
              for lk in ({}, {"text": "ZZD Display", "faces": anton}) for t, sub in (("AIRPORT", ""), ("OCEAN DRIVE", "2 MIN"))]
    calls += [(f"_num_parts{v!r}", lambda m, v=v: m._num_parts(*v)) for v in nums]
    calls += [(f"_fmt_end(_num_parts{v!r})", lambda m, v=v: m._fmt_end(m._num_parts(*v))) for v in nums[:-1]]
    calls += [(f"esc({s!r})", lambda m, s=s: m.esc(s)) for s in ('<b class="x">Tom & Jerry</b>', "it's", 123)]
    calls += [(f"rgba{a!r}", lambda m, a=a: m.rgba(*a)) for a in (("#FF3DA8", 0.45), ("#abc", 2), ("no colour", -1))]
    calls += [(f"face_file({fam}, {w})", lambda m, lk=lk, fam=fam, w=w: m.face_file(lk, fam, w))
              for lk, fam in faces for w in (400, 900)]
    calls += [(f"_num({str(v)[:16]!r})", lambda m, v=v: m._num(v))
              for v in (87, "87%", "1,200", True, None, "x", 10 ** 400, "9" * 400, 2.5)]
    calls += [(n, lambda m, n=n: getattr(m, n)) for n in ("W", "H", "OVERSCAN", "FOOT_FADE")]
    calls.append(("FONTS", lambda m: os.path.normcase(os.path.normpath(m.FONTS))))   # (the base's __file__ is this checkout's)
    return calls


def answer_of(fn, m):
    """fn(m) - or the error it raised, as text: an error is an answer too (the same one in both modules is the same answer)"""
    try:
        return fn(m)
    except Exception as e:                                     # noqa: BLE001
        return f"raised {type(e).__name__}: {e}"


def first_apart(a, b):
    """the first place two lists differ -> (a's item | None, b's item | None) - None when they are the same"""
    if a == b:
        return None
    i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return (a[i] if i < len(a) else None, b[i] if i < len(b) else None)


def sec_guard_scenes():
    """(2026-11-26) the Reaper scenes' drawing - every QA case of studio/scenes.py, drawn through diagram.draw_layer - byte for byte
    as the base's diagram.py draws it, and the helpers scenes.py calls answer the same: a later diagram.py part that changes the
    scenes' drawing fails here, naming the first case it changed"""
    if DG is None:
        ok(False, "studio/diagram.py: the scenes' drawing")
        return
    import studio
    from studio import scenes as SC
    base = os.environ.get("RDS_BASE") or RDS_BASE
    mod, why = base_diagram(base)
    ok(mod is not None, f"the base's studio/diagram.py, from git as this checkout's file ({why}; RDS_BASE=<ref> picks another)")
    if mod is None:
        return
    full = os.environ.get("RDS_QUICK") != "1"
    what = "every fixture x form" if full else "the pairwise set: RDS_QUICK=1"
    print(f"  --  the scenes' QA ({what}) drawn by this checkout's diagram.py, then by {base}'s", flush=True)
    fx0 = (SC.qa_tfx_cases, SC._qa_hook)
    cn, rn, ln, mn, tn = qa_drawn(os.path.join(TMP, "now"), full)
    cb, rb, _, mb, tb = qa_drawn(os.path.join(TMP, "base"), full, mod)
    ok(sys.modules.get("studio.diagram") is DG and getattr(studio, "diagram", None) is DG,
       "after the base's run this checkout's studio/diagram.py is back: sys.modules['studio.diagram'] and studio.diagram")
    tfx = ([c["id"] for c in cn + cb if "#" in c["id"]]
           + [x for x in rn + rb if x.startswith("hook:") or "#" in x.split(": ", 1)[0]])
    ok(not tfx and (SC.qa_tfx_cases, SC._qa_hook) == fx0,
       "(the stack review, 2026-11-26) neither run draws a Text FX case or the font hook scene - Text FX (ON for members) "
       "draws through draw_layer's title_fx, which the base has not; scenes.qa_tfx_cases / _qa_hook are back after both runs"
       + (f" - here: {tfx[:2]}" if tfx else ""))
    ids_n, ids_b = [c["id"] for c in cn], [c["id"] for c in cb]
    nomap, need = any("no map module" in x for x in ln), set()
    for name in ("QA_FIX", "QA_LIST", "QA_TIMELINE", "QA_VERSUS", "QA_EXPLAIN") + (() if nomap else ("QA_PLACE",)):
        need |= set(getattr(SC, name, None) or {})
    miss = sorted(need - {i.split(":")[1] for i in ids_n})
    ok(bool(need) and not miss, f"every scenes QA fixture is drawn ({len(need)}: number, quote, list, timeline, versus, explain"
       + (" - no map module here: the place cases are left out" if nomap else ", place") + ")"
       + (f" - never drawn: {miss}" if miss else ""))
    old, here = {c["id"]: c for c in cb}, set(ids_n)
    only = (next((f"{i} is drawn here, never by the base" for i in ids_n if i not in old), None)
            or next((f"{i} is drawn by the base, never here" for i in ids_b if i not in here), None))
    fr = first_apart(rb, rn)
    first = next((c for c in cn if c["id"] in old and json.dumps(c) != json.dumps(old[c["id"]])), None)
    where = ""
    if only:
        where = f" - {only}"
    elif fr:
        where = f" - the first refusal that differs: base {fr[0]!r} / now {fr[1]!r}"
    elif first is not None:
        o = old[first["id"]]
        k = next((k for k in ("html", "js") if o.get(k) != first.get(k)), None)
        where = (f" - case {first['id']} ({k or 'its times'}; golden = the base's): "
                 + (first_diff(o[k], first[k]) if k else first_diff(json.dumps(o), json.dumps(first))))
    ok(not where, f"every scenes QA case ({what}: {len(cn)} drawn, {len(rn)} refused) byte for byte as the base's diagram.py "
       f"({base}) draws it - json.dumps((cases, refused)) the same: html, script, times, refusals (here {tn:.0f} s, the base "
       f"{tb:.0f} s). A later diagram.py part leaves the scenes' drawing as it is - bump RDS_BASE's default ONLY in a commit that "
       f"changes draw_layer on purpose" + where)
    fm = first_apart(sorted(mb), sorted(mn))
    fb = next((f for f in sorted(mn) if f in mb and mb[f] != mn[f]), None)
    ok(fm is None and fb is None, f"the pictures beside the QA page: the same {len(mn)} file names and bytes as the base's"
       + (f" - first name that differs: base {fm[0]!r} / now {fm[1]!r}" if fm else "") + (f" - {fb}: other bytes" if fb else ""))
    calls = helper_calls(mod)
    bad = [(n, b, a) for n, fn in calls for b, a in [(answer_of(fn, mod), answer_of(fn, DG))] if a != b]
    ok(not bad, f"the helpers scenes.py calls directly answer the same for fixed inputs ({len(calls)} calls: finish_look, ctx_look, "
       f"box for every camera, text_px in Mont and an Anton face, pill_w, _num_parts, _fmt_end, esc, rgba, face_file, _num, W / H "
       f"/ OVERSCAN / FOOT_FADE / FONTS)"
       + (f" - differ (base / now): {[(n[:60], str(b)[:90], str(a)[:90]) for n, b, a in bad[:3]]}" if bad else ""))


# ================================================================================================ 10.3b the stage's end framing
# the release fixes, 3 (b) - each check failed on 72ee6b92 (studio/gridstage.py had no END_POSE / end_cam, its page no S.fit)
FRAME_ITEMS = [{"kind": "tower", "x": 0.6, "y": 0.05, "h": 1.0, "label": "RADIO TOWER", "at_word": "radio"},
               {"kind": "pin", "x": 0.18, "y": 0.4, "label": "AIRPORT", "at_word": "airport"},
               {"kind": "building", "x": 0.82, "y": 0.5, "h": 0.4, "label": "BANK", "at_word": "bank"},
               {"kind": "route", "points": [[0.5, 0.45], [0.38, 0.72], [0.52, 0.95]], "label": "ESCAPE", "at_word": "escape"}]
LAB_H = 54                                                     # (a .rdg-lab pill's height: a 28 px line + padding + border)


def lab_at(tr):
    """a grid-stage label's transform 'translate(Xpx,Ypx) translate(-50%,-100%)' -> (x, y) px, its pill's bottom centre | None"""
    try:
        x, y = tr.split("translate(", 1)[1].split(")", 1)[0].split(",")[:2]
        return float(x.replace("px", "")), float(y.replace("px", ""))
    except (AttributeError, IndexError, ValueError):
        return None


def sec_stage_framing():
    """F3 (b): a grid-stage camera ended where its own move took it, whatever stood on the floor - the dolly 2.75 from its aim:
    a route to the near edge ran out under the frame, a tall tower's label at the far edge was clamped over the tower, the whole
    sat off centre"""
    if GS is None or DG is None:
        ok(False, "the modules")
        return
    ok("the camera ends with everything framed" in (GS.__doc__ or "") and set(getattr(GS, "END_POSE", {})) == set(GS.CAMERAS),
       "studio/gridstage.py: the camera ends with everything framed (its doc), every camera has its end pose (END_POSE)")
    lk, texts, runs, meta = DG.finish_look(WIDE), [o["label"] for o in FRAME_ITEMS], [], []
    for cam in GS.CAMERAS:
        title = "THE ESCAPE" if cam == "orbit" else ""         # (under a title its box starts at 190 px)

        def call(c, cam=cam, title=title):
            GS.grid_stage(c, 0.0, 6.0, items=FRAME_ITEMS, title=title, camera=cam, times=[0.6, 1.8, 3.0, 4.2], look=lk)
        _, h, _ = page_of(call, 6.0)
        S, top = stage_objs(h), 190 if title else 84
        fit = S.get("fit") or {}
        if not ok(set(fit) == {"tx", "ty", "tz", "dd"} and fit["dd"] >= 0 and len(S.get("objs") or []) == len(FRAME_ITEMS),
                  f"camera {cam}: the page holds its end framing (S.fit: its aim + how much farther than its own end, never "
                  f"nearer - {fit})"):
            continue
        c, bx = GS.end_cam(S), []                              # (the pose it ends on: the module's port of DEF's camera)
        for o, t in zip(S["objs"], texts):
            for x, y, z, r in GS._points(o):
                q = GS._pj(c, x, y, z)
                rr = r * c[11] / q[2] if q else 0
                bx.append((q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr) if q else None)
            q, w = GS._pj(c, o.get("lx", o["cx"]), o["ly"], o.get("lz", o["cz"])), GS.lab_w(lk, t)
            bx.append((q[0] - w / 2, q[1] - GS.LAB_ROOM, q[0] + w / 2, q[1]) if q else None)
        u = None if None in bx else (min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx))
        ok(u is not None and u[0] >= 63 and u[2] <= W_ - 63 and u[1] >= top - 1 and u[3] <= H_ - 63
           and abs((u[0] - 64) - (W_ - 64 - u[2])) <= 24 and abs((u[1] - top) - (H_ - 64 - u[3])) <= 24,
           f"camera {cam}: its fit's pose projects every point and label pill inside 64..1856 x {top}..1016, centred within "
           f"24 px ({[round(v) for v in u] if u else 'a point behind the camera'})")
        runs.append({"S": S, "times": [S["dur"]], "labs": [[round(GS.lab_w(lk, t), 1), LAB_H] for t in texts]})
        meta.append((cam, top, c))
    if not runs:
        return
    if not shutil.which("node"):
        ok(False, "node (the stage's draw code is run in it)")
        return
    plain = {k: v for k, v in runs[0]["S"].items() if k != "fit"}  # (a page built before: no S.fit - its own move, as before)
    res = stage_paint(runs + [{"S": plain, "times": [plain["dur"]]}])
    ok(res is not None and len(res) == len(runs) + 1, "the stage's own draw code run on a recording canvas, its labels too (node)")
    if res is None:
        return
    ok(any(x["kind"] == "tower" for x in res[-1][0]["calls"]), "... a page with no end framing (built before) draws as before")
    for (cam, top, c), run, frames in zip(meta, runs, res):
        fr = frames[-1]
        pts = [p for x in fr["calls"] for sub in x["path"] for p in sub]
        out = [[round(v) for v in p] for p in pts if not (63 <= p[0] <= W_ - 63 and top - 1 <= p[1] <= H_ - 63)]
        drawn = {x["i"] for x in fr["calls"]}
        ok(pts and drawn == set(range(len(FRAME_ITEMS))) and not out,
           f"camera {cam}: every point it paints at its end ({len(pts)}, {len(drawn)} objects) inside 64..1856 x {top}..1016"
           + (f" - out: {out[:4]}" if out else ""))
        bad, lb = [], []
        for o, t, (w, lh), L in zip(run["S"]["objs"], texts, run["labs"], fr.get("labs") or []):
            at, q = lab_at((L or {}).get("transform")), GS._pj(c, o.get("lx", o["cx"]), o["ly"], o.get("lz", o["cz"]))
            if not at or not q:
                bad.append((t, "not shown"))
                continue
            b = (at[0] - w / 2, at[1] - lh, at[0] + w / 2, at[1])
            lb.append(b)
            clamped = not (w / 2 + 28 <= q[0] <= W_ - w / 2 - 28 and 84 <= q[1] <= H_ - 24)
            if clamped or abs(at[0] - q[0]) > 1.5 or abs(at[1] - q[1]) > 1.5 or b[0] < 0 or b[1] < 0 or b[2] > W_ or b[3] > H_:
                bad.append((t, [round(v) for v in b], "its anchor at", [round(v) for v in q[:2]]))
        ok(len(lb) == len(FRAME_ITEMS) and not bad, f"camera {cam}: every label's pill ends inside the frame on its anchor (its "
           f"projection inside - never clamped)" + (f" - {bad}" if bad else ""))
        xs = [p[0] for p in pts] + [v for b in lb for v in (b[0], b[2])]
        lft, rgt = (min(xs), W_ - max(xs)) if xs else (0.0, 999.0)
        ok(abs(lft - rgt) <= 30, f"camera {cam}: ... the whole centred: {lft:.0f} px free on its left, {rgt:.0f} px on its right")


# ================================================================================================ 10.7a built
# (2026-11-26, the Designer + grid stage release fixes, fix 7 (a)) the reel compare took a designed device's "ours" frame while
# its last element was still building in. Now a designed template SAYS when its last element is in: _Draw.built keeps the end of
# every tween that builds an element (a stat's count too) - never the camera's move (.rdz-cam), the clip's own fade ('') or a
# loop=True tween that runs on to the template's end (the zone's slow turn) - and diagram_scene / grid_stage put it on
# ctx._built_at (reel time, at most 0.05 s before the template's end) for app.reaper's compare (fix 7 (b)). draw_layer (the
# Reaper scenes) sets none
def sec_built():
    """when a designed template's last element is in (ctx._built_at): DIA_ITEMS on [1.2, 2.95, 4.35] at 5.35 (the BANK's pill,
    4.35 + 0.6 + 0.4), a zone alone at 1.5 at 2.2 (never its slow turn's end), a stat at its count's end, a grid stage at its
    last object's rise (+ 0.7 s), never past 0.05 s before the end; a draw_layer page sets none; the page's script as it was"""
    if DG is None or GS is None or RD is None:
        ok(False, "studio/diagram.py + studio/gridstage.py: when a designed template's last element is in")
        return
    from types import SimpleNamespace as _NS
    load()
    LK = RD.look(SID)

    def built(call, total):
        """(ctx._built_at after the call on a fresh page - None: never set, the page's script)"""
        _, _, c = page_of(call, total)
        return getattr(c, "_built_at", None), "\n".join(c.js)

    def eq(v, want):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and abs(float(v) - want) < 1e-6

    b, _ = built(lambda c: DG.diagram_scene(c, 1.0, 6.0, items=DIA_ITEMS, times=[1.2, 2.95, 4.35], look=LK), 7.0)
    ok(eq(b, 5.35), f"DIA_ITEMS (t0 1, dur 6) on [1.2, 2.95, 4.35]: ctx._built_at 5.35 - the BANK's label pill is in last "
       f"(4.35 + 0.6 + 0.4), never the push camera's end ({b})")
    zone = {"kind": "zone", "x": 0.5, "y": 0.55, "r": 0.15, "label": "LAST SEEN"}
    b, jz = built(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=[zone], times=[1.5], look=LK), 4.0)
    turn = re.search(r'\.rdz-zd0",\{rotation:0\},\{[^}]*duration:1\.800,ease:"none",immediateRender:false\},2\.200\);', jz)
    ok(eq(b, 2.2) and turn is not None, f"a zone alone at 1.5 (t0 0, dur 4): 2.2, its ring and label in - never the "
       f"template's end: its slow turn still runs 2.2 -> 4.0 s in the page's script ({'there' if turn else 'MISSING'}), "
       f"left out as a loop ({b})")
    stat = {"kind": "stat", "x": 0.5, "y": 0.5, "value": 45, "suffix": " SEC", "label": "TO SELL OUT"}
    b, _ = built(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=[stat], times=[1.0], look=LK), 4.0)
    ok(eq(b, 2.05), f"a stat at 1.0: 2.05, when its count ends (1.0 + 0.05 + 1.0 - its label is in at 1.75) ({b})")
    b, _ = built(lambda c: DG.diagram_scene(c, 0.0, 3.0, items=DIA_ITEMS, times=[0.2, 1.0, 2.6], look=LK), 3.0)
    ok(eq(b, 2.95), f"never past 0.05 s before the template's end: DIA_ITEMS (t0 0, dur 3), the BANK on 2.6 - 2.95, not "
       f"3.35 ({b})")
    b, _ = built(lambda c: GS.grid_stage(c, 0.0, 6.0, items=STAGE_ITEMS, times=[0.6, 2.0, 3.4], look=LK), 6.0)
    ok(eq(b, 4.1), f"a grid stage (dur 6) on [0.6, 2.0, 3.4]: 4.1, when its last object has risen (3.4 + 0.7) ({b})")
    b, _ = built(lambda c: GS.grid_stage(c, 0.0, 2.0, items=STAGE_ITEMS[:2], times=[0.2, 1.9], look=LK), 2.0)
    ok(eq(b, 1.95), f"... never past 0.05 s before its end: dur 2, its last object on 1.6 (element_times) - 1.95, not 2.3 "
       f"({b})")
    ok("function prog(o,T){return cl((T-o.t)/0.7,0,1);}" in GS.DEF, "... its draw code raises an object over 0.7 s (DEF "
       "prog: the 0.7 its built time adds; a label is in 0.3 + 0.35 s after its time, before that)")
    els = DG.scene([stat, {"kind": "pin", "x": 0.3, "y": 0.5, "label": "VICE CITY"}])["items"]
    _, _, cl_ = page_of(lambda c: DG.draw_layer(c, 0.0, 4.0, els, backdrop="stage", camera="push", look=LK), 4.0)
    ok(bool(cl_.els) and not hasattr(cl_, "_built_at"), "a draw_layer page (the Reaper scenes' drawing) sets no _built_at - "
       "its page stays the base's byte for byte (10.0)")
    d = DG._Draw(None, "zzb", LK, 1.0, 4.0)
    b0 = d.built
    d.tw(".rdz-cam", {"scale": 1.0}, {"scale": 1.07}, 1.0, 4.0, "none")
    d.tw("", {"opacity": 1}, {"opacity": 0}, 4.7, 0.3, "power2.in")
    d.tw(".rdz-zd0", {"rotation": 0}, {"rotation": 18}, 2.0, 3.0, "none", ir=False, loop=True)
    b1 = d.built
    d.tw(".rdz-e0", {"opacity": 0}, {"opacity": 1}, 1.2, 0.5)
    b2 = d.built
    d.tw(".rdz-p0", {"opacity": 0}, {"opacity": 1}, 9.0, 0.4)
    ok(eq(b0, 1.0) and eq(b1, 1.0) and eq(b2, 1.7) and eq(d.built, 5.35), f"_Draw.built starts at t0 and keeps each element "
       f"tween's end from its clamped start (one asked at 9.0 starts at 4.95: 5.35) - never the camera's (.rdz-cam), the "
       f"clip's fade ('') or a loop's ({[b0, b1, b2, round(d.built, 3)]})")
    da, db = DG._Draw(None, "zzb", LK, 1.0, 4.0), DG._Draw(None, "zzb", LK, 1.0, 4.0)
    da.tw(".rdz-zd0", {"rotation": 0}, {"rotation": 18}, 2.0, 3.0, "none", ir=False)
    db.tw(".rdz-zd0", {"rotation": 0}, {"rotation": 18}, 2.0, 3.0, "none", ir=False, loop=True)
    ok(len(da.js) == 1 and da.js == db.js and eq(da.built, 5.0) and eq(db.built, 1.0),
       f"loop=True changes nothing in the page's script, only the built time ({db.js[:1]})")
    parts = ("", 45.0, 0, False, " SEC")
    cz, cs = _NS(js=[], q=lambda s: s, built=1.0), _NS(js=[], q=lambda s: s)
    DG._count_js(cz, "#c", parts, 2.0, 1.0)
    DG._count_js(cs, "#c", parts, 2.0, 1.0)
    ok(eq(getattr(cz, "built", None), 3.0) and len(cs.js) == 1 and cz.js == cs.js and not hasattr(cs, "built"),
       f"_count_js keeps its count's end (2.0 + 1.0) in a D with a built time; a stand-in D with none (3's counter checks, "
       f"Fast export's) gets the same script and no built time ({getattr(cz, 'built', None)})")


# ================================================================================================ 10.1a the style's own stage
# (2026-11-26, the Designer + grid stage release fixes, part 4 - fix 1 a) a reaped channel's graphics stand on ITS stage - the
# GTA channel's plum glow, its nebulae and star dust - while a designed diagram drew the studio's ground over the whole frame (its
# stage colour's radial + a faint grid). studio/reapdesign.py own_stage names how a style draws its stage, the wrapper draws it
# first, under the device (stage_under: track 11 or lower), and the diagram lays a clear stage on it (diagram_scene's own_stage)
GLOW_W, BARE_SID = f"{GLOW_SID}_diagram", "zz_design_bare"
BARE_PY = '''"""Design Bare - a made-up reap with no stage of its own: no stage template, no stage rule (tools/reaper_design_selftest.py,
a temp folder only)."""
ID = "zz_design_bare"


def zz_design_bare_tag(ctx, t0, dur, text="TAG"):
    """a pill on the footage (drawn by (ctx, t0, dur) alone - but no stage)"""
    ctx.clip(f'<div class="zb-tag">{text}</div>', t0, dur, 12)


TEMPLATES = [zz_design_bare_tag]
CSS = """
.zb-tag{position:absolute;left:90px;top:90px;padding:10px 24px;background:#101820;color:#F4F6F8;font-family:'Mont'}
"""
THEME = {"accent": "#FF3DA8", "hl_h": "100%", "faces": [], "css": CSS}
STYLE = {"name": "Design Bare", "niche": "test", "templates": ["Tag"], "formats": ["long"], "planner": ""}
'''


def glow_designed(helpers=True, py=None, picks=((GLOW_W, "diagram"),)):
    """the GLOW style (7.6's plum reap: zz_design_glow_stage draws its nebula stage on track 10) with designed devices - picks
    [(w, device)], its DESIGNED block written by RD.write_block - and research/devices.json naming that stage template as a
    helper (or none), loaded and registered on studio.motion (its pages carry its own sheet) -> its module"""
    data = {"picks": [{"w": w, "device": d, "name": d} for w, d in picks]}
    fixture_style(GLOW_SID, RD.write_block(GLOW_SID, py or GLOW_PY, data))
    hp = {"zz_design_glow_stage": "the stage under every graphic"} if helpers else {}
    dj = os.path.join(US, GLOW_SID, "research", "devices.json")
    json.dump({"devices": [], "one_offs": [], "helpers": hp}, open(dj, "w", encoding="utf-8"), indent=1)
    RD._STAGES.clear()                                         # (a file written twice inside its clock's tick keeps its mtime)
    with contextlib.redirect_stdout(io.StringIO()):
        mod = U._load(GLOW_SID)
    M.THEMES[GLOW_SID] = mod.THEME
    return mod


def track_of(el):
    """a page element's data-track-index (99 when it names none)"""
    m = re.search(r'data-track-index="(\d+)"', el)
    return int(m.group(1)) if m else 99


def sec_own_stage():
    """F1 (a): a designed diagram drew the studio's own ground over the frame where the channel's graphics stand on its nebula
    stage. own_stage names how the style draws its stage (a helper template, else one of its templates, else its stage rule + the
    layers its CSS lays in it, else none); the wrapper draws it first, under the device; the diagram lays a clear stage on it"""
    if RD is None or DG is None or not all(hasattr(RD, n) for n in ("own_stage", "stage_rule", "stage_under")):
        ok(False, "studio/reapdesign.py: own_stage / stage_rule / stage_under (the style's own stage under a designed device)")
        return
    try:
        glow_designed(True)
        st = RD.own_stage(GLOW_SID)
        ok(st == {"how": "helper", "name": "zz_design_glow_stage"}, f"own_stage: the template devices.json's 'helpers' names - its "
           f"<what> a stage name, drawn by (ctx, t0, dur) alone ({st})")
        try:
            names = json.loads(json.dumps(list(RD._STAGES.values()))) == list(RD._STAGES.values())
        except (TypeError, ValueError):
            names = False
        ok(bool(RD._STAGES) and names, "... cached as names, never a function (a theme.py loaded again has new ones)")
        glow_designed(False)
        st = RD.own_stage(GLOW_SID)
        ok(st == {"how": "template", "name": "zz_design_glow_stage"}, f"... no helpers: the stage template among its own TEMPLATES, "
           f"by its name - never its card / title or its designed device ({st})")
        rule_py = GLOW_PY.replace("def zz_design_glow_stage(ctx, t0, dur):", "def zz_design_glow_stage(ctx, t0, dur, text):")
        rm = glow_designed(True, rule_py)
        st = RD.own_stage(GLOW_SID)
        ok(rule_py != GLOW_PY and st == {"how": "rule", "name": "zg-stage", "kids": ["neb a", "neb b"]},
           f"a stage template that (ctx, t0, dur) alone cannot draw is never called: its stage RULE + one child per '.zg-stage "
           f".neb.a / .neb.b' rule that lays a background - its nebulae; never one for .neb's blur alone ({st})")
        set_lock(False)
        with contextlib.redirect_stdout(io.StringIO()):
            cr = page_of(lambda c: getattr(rm, GLOW_W)(c, 0.0, 4.0, items=DIA_ITEMS), 4.0, theme=GLOW_SID)[2]
        want = '<div class="zg-stage" style="position:absolute;inset:0"><div class="neb a"></div><div class="neb b"></div></div>'
        rs = next((e for e in cr.els if 'class="zg-stage"' in e), "")
        ok(bool(rs) and cr.els[:1] == [rs] and track_of(rs) <= 11 and want in rs, f"... drawn first as a full-frame div of that "
           f"class with its two nebula layers, on track {track_of(rs)} (11 or lower)")
        st = RD.own_stage(SID)
        ok(st == {"how": "rule", "name": "zzd-stage", "kids": []}, f"the test style (no stage template - its .zzd-stage only inside "
           f"its title, which needs a text): its .zzd-stage rule ({st})")
        fixture_style(LIGHT_SID, LIGHT_PY)
        st = RD.own_stage(LIGHT_SID)
        ok(st == {"how": "rule", "name": "zl-page", "kids": []}, f"the light reap: its .zl-page rule, never its .zl-flash ({st})")
        fixture_style(BARE_SID, BARE_PY)
        st = RD.own_stage(BARE_SID)
        ok(st is None, f"a style with neither (a tag template drawn by (ctx, t0, dur) alone, a tag rule): None - the studio's "
           f"ground, as before ({st})")
        dflt_ws = lambda ctx, t0, dur, value="12": None        # noqa: E731 - (a content template drawn by (ctx, t0, dur) alone)
        took_ws = [w_ for w_ in ("wallet", "dashboard", "keyboard", "scoreboard", "homepage", "newspaper", "worldwide", "desktop")
                   if RD._stage_tpl(GLOW_SID, f"{GLOW_SID}_{w_}", dflt_ws)]
        miss_ws = [w_ for w_ in ("stage", "glow_stage", "night_bg", "paper", "backdrop_loop", "stage2", "stages")
                   if not RD._stage_tpl(GLOW_SID, f"{GLOW_SID}_{w_}", dflt_ws)]
        ok(not took_ws and not miss_ws,
           f"(2026-11-27, the release review) a stage template's <what> holds a stage word as a WHOLE word: a defaulted wallet, "
           f"dashboard, keyboard, scoreboard, homepage, newspaper, worldwide or desktop template is never the style's stage; stage, "
           f"glow_stage, night_bg, paper, backdrop_loop, stage2 and stages are (taken {took_ws}, missed {miss_ws})")
        ways = [(".zx-page{left:0;top:0;right:0;bottom:0;background:#101820}", "zx-page"),
                (".zx-bg{width:100%;height:100%;background:#F0E6D2}", "zx-bg"),
                (".zx-stage{inset:0;background:#202020}.zx-flash{inset:0;background:#FFFFFF}", "zx-stage"),
                (".zx-glass{inset:0;background:#000000}.zx-stage-dim{inset:0;background:#111111}", "")]
        got = [RD.stage_rule({"css": c})[0] for c, _w in ways]
        ok(got == [w_ for _c, w_ in ways], f"stage_rule: the rule stage_of reads (7.6's ways: any full-frame way, never a flash / "
           f"glass / dim) ({got})")
        # the wrapper's page (theme GLOW): its stage template drawn first, under the diagram
        gm = glow_designed(True)
        fn = getattr(gm, GLOW_W)
        ps = list(inspect.signature(fn).parameters)
        ok(ps == ["ctx", "t0", "dur", "items", "title", "backdrop", "camera", "times"] and "own_stage" in RD._HIDDEN
           and "own_stage" in inspect.signature(DG.diagram_scene).parameters, f"the wrapper's parameters as 5 reads them - "
           f"own_stage is the wrapper's own (_HIDDEN), its base takes it ({ps})")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            hf_on, _, c_on = page_of(lambda c: fn(c, 0.0, 6.0, items=DIA_ITEMS), 6.0, theme=GLOW_SID)
        ts = [track_of(e) for e in c_on.els]
        ks = [i for i, e in enumerate(c_on.els) if 'class="zg-stage"' in e]
        kd = [i for i, e in enumerate(c_on.els) if "rdz-stage" in e]
        ok(len(ks) == 1 and len(kd) == 1 and ks[0] < kd[0] and ts[ks[0]] == 10 < ts[kd[0]] == DG.TRACK
           and "could not be drawn" not in buf.getvalue(), f"its page: the style's own stage clip (zg-stage + its nebulae) first, "
           f"on track 10 - under the diagram's on {DG.TRACK} ({list(enumerate(ts))})")
        dz = c_on.els[kd[0]] if kd else ""
        ok('<div class="rdz-stage rdz-own"></div>' in dz and ".rdz-own{background:none}" in dz and 'class="rdz-grid' not in dz
           and 'class="rdz-vig"' not in dz, "... the diagram on a clear stage over it (rdz-own: no background, its rule after the "
           "diagram's sheet) - no grid, no vignette")
        keep, calls = gm.zz_design_glow_stage, []

        def counted(ctx, t0, dur):
            calls.append(round(t0, 3))
            return keep(ctx, t0, dur)

        def high(ctx, t0, dur):
            ctx.clip('<div class="zg-stage"></div>', t0, dur, 14)

        def boom(ctx, t0, dur):
            ctx.clip('<div class="zg-stage zzboom"></div>', t0, dur, 10)
            ctx.js.append("/* zzboom */")
            raise RuntimeError("no nebula today")
        pages, buf = {}, io.StringIO()
        try:
            gm.zz_design_glow_stage = counted
            with contextlib.redirect_stdout(io.StringIO()):
                for bd in ("plain", "grid", "map", "footage"):
                    n_ = len(calls)
                    c_ = page_of(lambda c, bd=bd: fn(c, 0.0, 4.0, items=DIA_ITEMS, backdrop=bd), 4.0, theme=GLOW_SID)[2]
                    pages[bd] = (c_, len(calls) - n_)
            gm.zz_design_glow_stage = high
            with contextlib.redirect_stdout(io.StringIO()):
                c_hi = page_of(lambda c: fn(c, 0.0, 4.0, items=DIA_ITEMS), 4.0, theme=GLOW_SID)[2]
            gm.zz_design_glow_stage = boom
            with contextlib.redirect_stdout(buf):
                c_bm = page_of(lambda c: fn(c, 0.0, 4.0, items=DIA_ITEMS), 4.0, theme=GLOW_SID)[2]
        finally:
            gm.zz_design_glow_stage = keep
        c_pl, n_pl = pages["plain"]
        ok(n_pl == 1 and any("rdz-own" in e for e in c_pl.els),
           f"a plain backdrop stands on it too ({n_pl} call of its stage template)")
        for bd in ("grid", "map", "footage"):
            c_b, n_b = pages[bd]
            ok(n_b == 0 and bool(c_b.els) and not any('class="zg-stage"' in e or "rdz-own" in e for e in c_b.els),
               f"backdrop {bd}: its stage template is never called - it lays its own ground, as before ({n_b} call(s))")
        ok([track_of(e) for e in c_hi.els] == [11, DG.TRACK], f"a stage template that draws on track 14 is lowered to 11, under "
           f"the device ({[track_of(e) for e in c_hi.els]})")
        log, bm = buf.getvalue(), "".join(c_bm.els) + "".join(c_bm.js)
        ok("zzboom" not in bm and len(c_bm.els) == 1 and '<div class="rdz-grid"></div>' in bm and 'class="rdz-vig"' in bm
           and "rdz-own" not in bm and "the style's own stage zz_design_glow_stage could not be drawn (RuntimeError" in log
           and "the studio's ground" in log, f"a stage template that raises: rolled back (nothing of it on the page), said in the "
           f"build log, the diagram on the studio's ground ({log.strip()[:200]!r})")
        # REAL frames: the same scene on its own stage, and with own_stage off (the base, on the studio's ground)
        lk_g = RD.look(GLOW_SID)
        with contextlib.redirect_stdout(io.StringIO()):
            hf_off = page_of(lambda c: DG.diagram_scene(c, 0.0, 6.0, items=DIA_ITEMS, look=lk_g), 6.0, theme=GLOW_SID)[0]
        a, b = snap(hf_on, 5.8), snap(hf_off, 5.8)
        ok(a is not None and b is not None, "REAL frames of the scene on the style's own stage and with own_stage off")
        if a is not None and b is not None:
            qa, qb = (hue_px(f.crop((0, 0, 960, 540)), 280, 330, 0.2, 0.08, 0.9) for f in (a, b))
            ok(qa >= 3 * max(qb, 1) and qa >= 3000,
               f"... its top-left quarter shows the nebula's plum-magenta (hue 280-330): {qa} px on its own stage, {qb} px with "
               f"own_stage off")
            a.save(os.path.join(TMP, "own_stage_end.png"))
            b.save(os.path.join(TMP, "own_stage_off_end.png"))
    finally:
        set_lock(True)
        fixture_style(GLOW_SID, GLOW_PY)
        with contextlib.suppress(OSError):
            os.remove(os.path.join(US, GLOW_SID, "research", "devices.json"))
        RD._STAGES.clear()


# ================================================================================================ 10.2a arrows join elements by name
# (2026-11-26, the Designer + grid stage release fixes, part 6) the 11-17 case - a phone MESSAGES, two cards, an arrow from the phone
# to each: a planner could only guess two places for an arrow's ends, so they started in mid-air and ran into a card, their labels
# on the line. An end may NAME an element now (diagram.scene joins it: from_k / to_k) and the arrow runs edge to edge, 14 px off
# each box (studio/scenes.py _ex_clip's rule), its label pill beside the line - the Designer only: draw_layer draws as before (10.0)
AR_PHONE = {"kind": "phone", "x": 0.24, "y": 0.5, "title": "MESSAGES", "rows": ["NEW TIP", "BANK VAN", "TONIGHT"]}
AR_CODE = {"kind": "card", "x": 0.62, "y": 0.32, "title": "CODE", "lines": ["FRONT DOOR"]}
AR_BACK = {"kind": "card", "x": 0.62, "y": 0.72, "title": "BACK ROOM", "lines": ["THE SAFE"]}
AR_ITEMS = [AR_PHONE, AR_CODE, AR_BACK, {"kind": "arrow", "from": "MESSAGES", "to": "CODE", "label": "SENDS"},
            {"kind": "arrow", "from": "MESSAGES", "to": "BACK ROOM", "label": "KEYS"}]


def ar_geo(html, k):
    """diagram element k's arrow as its page draws it -> {"from": its start, "to": its head's point, "tip": 12 px past that along
    the head, "path": 61 points of its curve} | None - read off its path's d (M start Q control end) and its head's transform"""
    import math
    m = re.search(r'class="rdz-pl%d" d="M([-\d.]+),([-\d.]+) Q([-\d.]+),([-\d.]+) ([-\d.]+),([-\d.]+)"' % k, html)
    h = re.search(r'class="rdz-ah%d"[^>]*><polygon[^>]*?transform="translate\(([-\d.]+),([-\d.]+)\) rotate\(([-\d.]+)\)' % k,
                  html)
    if not m or not h:
        return None
    x0, y0, cx, cy, x1, y1 = (float(v) for v in m.groups())
    tx, ty, ang = (float(v) for v in h.groups())
    path = [((1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y1)
            for u in (i / 60 for i in range(61))]
    a = math.radians(ang)
    return {"from": (x0, y0), "to": (tx, ty), "tip": (tx + 12 * math.cos(a), ty + 12 * math.sin(a)), "path": path}


def ar_box(html, k, lines=None):
    """diagram element k's box (x0, y0, x1, y1) as its inline style places it - a phone's left / top / width / height (lines None),
    a card's left / top / width and the height diagram.py marks it with (110 + 46 a line) | None"""
    if lines is None:
        m = re.search(r'rdz-e%d rdz-phone"><div class="rdz-phonebox" style="left:([-\d.]+)px;top:([-\d.]+)px;width:([-\d.]+)px;'
                      r'height:([-\d.]+)px' % k, html)
        return (float(m[1]), float(m[2]), float(m[1]) + float(m[3]), float(m[2]) + float(m[4])) if m else None
    m = re.search(r'rdz-e%d rdz-card"><div class="rdz-cardbox" style="left:([-\d.]+)px;top:([-\d.]+)px;width:([-\d.]+)px"' % k, html)
    return (float(m[1]), float(m[2]), float(m[1]) + float(m[3]), float(m[2]) + 110 + 46 * lines) if m else None


def ar_pill(html, k, text, lk):
    """diagram element k's label pill (x0, y0, x1, y1): its inline left / top, its measured width (DG.pill_w), 52 px tall | None"""
    m = re.search(r'class="rdz-pill rdz-p%d" style="left:([-\d.]+)px;top:([-\d.]+)px"' % k, html)
    return (float(m[1]), float(m[2]), float(m[1]) + DG.pill_w(lk, text), float(m[2]) + 52) if m else None


def ar_off(p, b):
    """how far a point lies outside a box (x0, y0, x1, y1), px - 0 inside it"""
    dx, dy = max(b[0] - p[0], 0.0, p[0] - b[2]), max(b[1] - p[1], 0.0, p[1] - b[3])
    return (dx * dx + dy * dy) ** 0.5


def ar_faces(p, b, other):
    """the point p lies on the side of box b that faces the box other (b's middle -> other's middle)"""
    mx, my, ox, oy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, (other[0] + other[2]) / 2, (other[1] + other[3]) / 2
    return (p[0] - mx) * (ox - mx) + (p[1] - my) * (oy - my) > 0


def sec_arrows():
    """(2026-11-26) the Designer's arrows ran between two places a planner guessed - from mid-air into a card, the label on the line:
    an end may NAME an element now (its label / title / text, its whole words, a plan item's number), the arrow runs edge to edge
    and its label sits beside the line; an end that names nothing drawn leaves the arrow out, said"""
    if DG is None:
        ok(False, "studio/diagram.py")
        return
    sc = DG.scene([AR_PHONE, {"kind": "arrow", "from": [0.1, 0.1], "to": "NOWHERE"},
                   {"kind": "building", "x": 0.72, "y": 0.8, "w": 0.12, "floors": 10, "label": "BANK"},
                   {"kind": "label", "x": 0.5, "y": 0.15, "text": "OLD TOWN"},
                   {"kind": "arrow", "from": "messages", "to": "Bank", "label": "CASH"},
                   {"kind": "arrow", "from": "old   town", "to": 3}, {"kind": "arrow", "from": "the bank", "to": "MESSAGES APP"}])
    kinds, got = [x["kind"] for x in sc["items"]], [(x.get("from_k"), x.get("to_k")) for x in sc["items"] if x["kind"] == "arrow"]
    ok(kinds == ["phone", "building", "label", "arrow", "arrow", "arrow"] and sc["index"] == [0, 2, 3, 4, 5, 6]
       and got == [(0, 1), (2, 1), (1, 0)],
       f"scene(): an arrow's end names an element by its title / label / text (any case, spaces collapsed), by its whole words ('the "
       f"bank' holds BANK, 'MESSAGES APP' holds MESSAGES) or by its plan number (3: the building) - from_k / to_k its place among "
       f"the elements DRAWN, an arrow left out before them counted out ({got}; index {sc['index']})")
    ok("element 2: its \"to\" names no element of the scene ('NOWHERE') - left out" in sc["notes"],
       f"... an end that names nothing of the scene leaves its arrow out, said ({sc['notes']})")
    s2 = DG.scene([AR_PHONE, {"kind": "arrow", "from": "MESSAGES", "to": "LOOP", "label": "LOOP"},
                   {"kind": "arrow", "from": "MESSAGES", "to": 2, "label": "NEXT"},
                   {"kind": "arrow", "from": "MESSAGES", "to": "DOCKS"}]
                  + [{"kind": "label", "x": 0.15 + 0.2 * i, "y": 0.9, "text": f"NOTE {i + 1}"} for i in range(4)]
                  + [{"kind": "pin", "x": 0.8, "y": 0.3, "label": "DOCKS"}])
    n2 = " | ".join(s2["notes"])
    ok(not any(x["kind"] == "arrow" for x in s2["items"]) and "element 2: its \"to\" names the arrow itself" in n2
       and "element 3: its \"to\" names an arrow (element 2)" in n2
       and f"element 4: its \"to\" names element 9, past the first {DG.MAX_ITEMS} drawn" in n2,
       f"... and so does an end that names the arrow itself, another arrow (plan number 2) or an element past the first "
       f"{DG.MAX_ITEMS} drawn (the 9th, DOCKS) ({s2['notes']})")
    s3 = DG.scene(AR_ITEMS)
    ok(not s3["notes"] and [(x.get("from_k"), x.get("to_k")) for x in s3["items"][3:]] == [(0, 1), (0, 2)],
       f"the 11-17 case: MESSAGES -> CODE and MESSAGES -> BACK ROOM join the phone and the two cards, nothing said ({s3['notes']})")
    bad = [(i + 1, s_["notes"]) for i, ex in enumerate(DG.EXAMPLES)
           for s_ in [DG.scene(ex["items"], ex.get("title", ""), ex.get("backdrop", "stage"), ex.get("camera", "push"))] if s_["notes"]]
    src = next((x for x in DG.EXAMPLES[2]["items"] if x.get("kind") == "arrow"), {})
    a3 = next((x for x in DG.scene(DG.EXAMPLES[2]["items"])["items"] if x["kind"] == "arrow"), {})
    ok(not bad and (src.get("from"), src.get("to")) == ("MESSAGES", "BANK") and (a3.get("from_k"), a3.get("to_k")) == (0, 1),
       f"every example is a valid scene - the third's arrow joins MESSAGES -> BANK by name: the phone and the building "
       f"({bad or (src.get('from'), src.get('to'), a3.get('from_k'), a3.get('to_k'))})")
    LK, pages = DG.finish_look(WIDE), {}
    for cam in ("still", "push"):
        ids = []
        hf, html, _ = page_of(lambda c, cam=cam: ids.append(DG.diagram_scene(c, 0.0, 5.0, items=AR_ITEMS, camera=cam, look=LK)), 5.0)
        pages[cam] = html
        bx = {0: ar_box(html, 0), 1: ar_box(html, 1, 1), 2: ar_box(html, 2, 1)}
        geo = {3: ar_geo(html, 3), 4: ar_geo(html, 4)}
        if None in bx.values() or None in geo.values():
            ok(False, f"camera {cam}: its page holds the phone, the two cards and both arrows ({bx}; {[k for k, g in geo.items() if g]})")
            continue
        far, tips = [], []
        for k, (fk, tk) in ((3, (0, 1)), (4, (0, 2))):
            for end, own, other in (("from", fk, tk), ("to", tk, fk)):
                d_ = ar_off(geo[k][end], bx[own])
                if not (10 <= d_ <= 20 and ar_faces(geo[k][end], bx[own], bx[other])):
                    far.append((k, end, round(d_, 1)))
            if ar_off(geo[k]["tip"], bx[tk]) > 20:
                tips.append((k, round(ar_off(geo[k]["tip"], bx[tk]), 1)))
        ok(not far and not tips, f"camera {cam}: each arrow's end lies 10-20 px outside its element's box (its inline style), on the "
           f"side facing the other; the head's tip 20 px or less from its target" + (f" - ends: {far}" if far else "")
           + (f" - tips: {tips}" if tips else ""))
        pills = {k: ar_pill(html, k, t, LK) for k, t in ((3, "SENDS"), (4, "KEYS"))}
        near = [(k, j, round(g_, 1)) for k, pb in pills.items() if pb for j in geo
                for g_ in [min(ar_off(p, pb) for p in geo[j]["path"])] if g_ < 10]
        cover = [(k, j) for k, pb in pills.items() if pb for j, b in bx.items() if hit(pb, b)]
        where = {k: [round(v) for v in pb] for k, pb in pills.items() if pb}
        ok(None not in pills.values() and not near and not cover,
           f"camera {cam}: each arrow's label pill (its inline place, DG.pill_w wide, 52 px tall) stays 10 px or more off the "
           f"sampled line of every arrow and off the phone and the cards ({where})" + (f" - near a line: {near}" if near else "")
           + (f" - over an element: {cover}" if cover else ""))
        B = boxes(hf, [4.95], [f"#{ids[0]} .rdz-pill", f"#{ids[0]} .rdz-phonebox", f"#{ids[0]} .rdz-cardbox"])
        if B is None:
            ok(False, f"camera {cam}: the label pills measured in the renderer's own headless Chrome")
            continue
        rs = B.get(4.95) or []
        pl = [(r["text"], (r["x0"], r["y0"], r["x1"], r["y1"])) for r in rs if r["sel"].endswith(".rdz-pill")]
        solid = [(r["text"][:16], (r["x0"], r["y0"], r["x1"], r["y1"])) for r in rs if not r["sel"].endswith(".rdz-pill")]
        over = ([(a, b_) for a, pa in pl for b_, pb in solid if hit(pa, pb)]
                + [(a[0], b_[0]) for n_, a in enumerate(pl) for b_ in pl[n_ + 1:] if hit(a[1], b_[1])])
        ok(len(pl) == 2 and len(solid) == 3 and not over, f"camera {cam}: at its end (the renderer's own headless Chrome) no label "
           f"pill covers the phone, a card or the other pill" + (f" - over: {over}" if over else ""))
    snapped = [AR_PHONE, AR_CODE, AR_BACK, {"kind": "arrow", "from": [0.24, 0.5], "to": [0.62, 0.32], "label": "SENDS"}]
    _, hs, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 5.0, items=snapped, camera="still", look=LK), 5.0)
    gs, gn = ar_geo(hs, 3), ar_geo(pages.get("still") or "", 3)
    ok(gs is not None and gn is not None and all(abs(a - b) <= 1.0 for e_ in ("from", "to") for a, b in zip(gs[e_], gn[e_])),
       f"a place end inside an element's box snaps to it: the arrow from the phone's middle to the CODE card's starts and ends where "
       f"the named one does ({gs and (gs['from'], gs['to'])} / {gn and (gn['from'], gn['to'])})")
    zoned = [{"kind": "zone", "x": 0.5, "y": 0.5, "r": 0.3, "label": "SEARCH AREA"},
             {"kind": "arrow", "from": [0.45, 0.52], "to": [0.58, 0.44], "label": "ROUTE"}]
    _, hz, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=zoned, camera="still", look=LK), 4.0)
    gz = ar_geo(hz, 1)
    ok(gz is not None and max(abs(gz["from"][0] - 864.0), abs(gz["from"][1] - 561.6), abs(gz["to"][0] - 1113.6),
                              abs(gz["to"][1] - 475.2)) < 0.11,
       f"... never to an element that holds both its ends: an arrow inside a search zone stays as placed "
       f"({gz and (gz['from'], gz['to'])})")
    close = [{"kind": "card", "x": 0.3, "y": 0.5, "title": "LEFT"}, {"kind": "card", "x": 0.42, "y": 0.5, "title": "RIGHT"},
             {"kind": "arrow", "from": "LEFT", "to": "RIGHT", "label": "GO"}]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        _, hc, cc = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=close, times=[0.5, 1.0, 1.5], camera="still", look=LK),
                            4.0)
    used, said = getattr(cc, "_times_used", None) or {}, buf.getvalue()
    ok("rdz-arrow" not in hc and "element 3:" in said and "too close" in said and used.get("times") == [0.5, 1.0]
       and used.get("left") == [3],
       f"two elements too close for an arrow (under {DG.LINK_MIN} px between their boxes): it is left out, said, and hf_build is "
       f"told it drew it on no word ({said.strip()[-150:]!r}; {used})")


# ================================================================================================ 10.4a pins and labels off the buildings
# the release fixes, 4 (a) - its checks failed on 72ee6b92 (studio/gridstage.py stood a pin where the plan put it, a label on its
# anchor, whatever stood there from the camera). The pin LIGHT stands straight in front of the APARTMENTS (x 0.5, as the
# building): it steps 9 x PIN_STEP to the left, and its label, on its anchor, would overlap the building's box by some 21 px
# (29 with LAB_AIR's 8) - the review's NIT: at x 0.57 it overlapped it by 4 px (12), a margin a small refit change could undo
CLEAR_ITEMS = [{"kind": "building", "x": 0.5, "y": 0.35, "h": 0.6, "label": "APARTMENTS", "at_word": "apartments"},
               {"kind": "pin", "x": 0.5, "y": 0.46, "label": "LIGHT", "at_word": "light"},
               {"kind": "ring", "x": 0.22, "y": 0.62, "r": 0.1, "label": "ZONE", "at_word": "zone"},
               {"kind": "route", "points": [[0.7, 0.95], [0.85, 0.75], [0.8, 0.55]], "label": "ESCAPE", "at_word": "escape"}]


def box_gap(a, b):
    """how far apart two (x0, y0, x1, y1) boxes stand (px) - below 0 when they overlap"""
    return max(b[0] - a[2], a[0] - b[2], b[1] - a[3], a[1] - b[3])


def poly_box(poly, b):
    """a convex polygon [[x, y], ...] and a (x0, y0, x1, y1) box overlap: one of its edges runs through the box (Liang-Barsky), or
    the box lies inside it"""
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        t0, t1 = 0.0, 1.0
        for p, q in ((x1 - x2, x1 - b[0]), (x2 - x1, b[2] - x1), (y1 - y2, y1 - b[1]), (y2 - y1, b[3] - y1)):
            if p == 0:
                t1 = t1 if q >= 0 else -1.0
            elif p < 0:
                t0 = max(t0, q / p)
            else:
                t1 = min(t1, q / p)
        if t0 <= t1:
            return True
    return in_poly(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), poly)


def sec_stage_clear():
    """F4 (a): the grid stage stood a pin where the plan put it, whatever stood behind it from the camera, and a label on its
    anchor, whatever it covered - the 11-17 case's pin LIGHT just in front of the APARTMENTS: its stick and head over the
    building's faces, its label over them too"""
    if GS is None or DG is None or RD is None:
        ok(False, "the modules")
        return
    lk, buf = DG.finish_look(WIDE), io.StringIO()
    with contextlib.redirect_stdout(buf):
        _, h, _ = page_of(lambda c: GS.grid_stage(c, 0.0, 6.0, items=CLEAR_ITEMS, times=[0.6, 1.8, 3.0, 4.2], look=lk), 6.0)
    said = [x.strip() for x in buf.getvalue().splitlines() if x.startswith("[grid stage]")]
    ok(any("object 2: the pin LIGHT moved off the building APARTMENTS - it stood over it from the camera" in x for x in said),
       f"the pin standing in front of the building from where the camera ends is moved off it, said ({said})")
    lk2 = DG.finish_look(RD.SAMPLE_LOOK)                       # (the builder's sample, as 8.2: each example 5 s)
    for i, ex in enumerate(GS.EXAMPLES):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            page_of(lambda c, ex=ex: GS.grid_stage(c, 0.0, 5.0, items=ex["items"], title=ex.get("title", ""),
                                                   camera=ex.get("camera", "orbit"), look=lk2), 5.0)
        notes = [x.strip() for x in buf.getvalue().splitlines() if x.startswith("[grid stage]")]
        ok(not notes, f"example {i + 1} builds as the planners wrote it: no pin moved, nothing said"
           + (f" - {notes}" if notes else ""))
    S, texts = stage_objs(h), [x["label"] for x in CLEAR_ITEMS]
    objs = S.get("objs") or []
    if not ok(len(objs) == len(texts) and set(S.get("fit") or {}) == {"tx", "ty", "tz", "dd"},
              f"its page holds its {len(objs)} objects and its end framing (S.fit: {S.get('fit')})"):
        return
    c, pin = GS.end_cam(S), objs[1]
    dx, dz = pin["cx"], pin["cz"] + 0.096                      # (where the plan stood it: x 0.5, y 0.46 - world 0, -0.096)
    along, across = dx * c[3] + dz * c[4], abs(dx * c[4] - dz * c[3])
    ok(0.019 <= abs(along) <= 0.601 and across < 0.002,
       f"... on the floor along the camera's right vector, 0.6 at most ({along:+.3f} along it, {across:.4f} across)")

    def box_of(pts):
        q = [GS._pj(c, x, y, z) for x, y, z, _r in pts]
        return None if None in q else (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q))
    blds = {i: box_of(GS._points(o)) for i, o in enumerate(objs) if o["kind"] in ("building", "tower")}   # (its 8 corners)
    foot, hd = box_of(GS._circle(pin["cx"], pin["cz"], .07, 32)), GS._pj(c, pin["cx"], pin["h"], pin["cz"])
    r = .058 * c[11] / hd[2] if hd else 0                      # (DEF pin: the ring at its foot, its stick, its head .058 round)
    pb = (min(foot[0], hd[0] - r), min(foot[1], hd[1] - r), max(foot[2], hd[0] + r), max(foot[3], hd[1] + r)) if foot and hd else None
    gaps = {texts[j]: round(box_gap(pb, b), 1) for j, b in blds.items() if pb and b}
    ok(pb and blds and len(gaps) == len(blds) and min(gaps.values()) >= 16,
       f"at the end pose the pin's box (its foot ring, stick, head) clears every building's box by 16 px or more ({gaps} px)")
    lb = {}
    for i, (o, t) in enumerate(zip(objs, texts)):
        q = GS._pj(c, o.get("lx", o["cx"]), o["ly"], o.get("lz", o["cz"]))
        if q:
            x, y, w = q[0] + o.get("ox", 0), q[1] + o.get("oy", 0), GS.lab_w(lk, t)
            lb[i] = (x - w / 2, y - LAB_H, x + w / 2, y)
    over = [(texts[i], texts[j]) for i, b in lb.items() for j, bb in blds.items() if j != i and bb and hit(b, bb)]
    over += [(texts[i], texts[j]) for i in lb for j in lb if i < j and hit(lb[i], lb[j])]
    out = [texts[i] for i, b in lb.items() if b[0] < 0 or b[1] < 0 or b[2] > W_ or b[3] > H_]
    ok(len(lb) == len(texts) and not over and not out, "every label's pill clears every other object's building and every other "
       "label, inside the frame" + (f" - over: {over}" if over else "") + (f" - out: {out}" if out else ""))
    ok(bool(pin.get("ox") or pin.get("oy")), f"... the moved pin's label, over the building's box on its anchor, takes another "
       f"place round it ({ {k: pin.get(k) for k in ('ox', 'oy')} })")
    if not shutil.which("node"):
        ok(False, "node (the stage's draw code is run in it)")
        return
    labs = [[round(GS.lab_w(lk, t), 1), LAB_H] for t in texts]
    res = stage_paint([{"S": S, "times": [S["dur"]], "labs": labs}])
    ok(res is not None and len(res) == 1, "the stage's own draw code run on a recording canvas, its labels too (node)")
    if res is None:
        return
    fr = res[0][-1]
    faces = [(x["i"], p) for x in fr["calls"] if x["kind"] in ("building", "tower") and x["op"] == "fill" for p in x["path"]
             if len(p) == 4]
    bad, off = [], []
    for i, (t, (w, lh), L) in enumerate(zip(texts, labs, fr.get("labs") or [])):
        at = lab_at((L or {}).get("transform"))
        if at is None:
            bad.append((t, "not shown"))
            continue
        bad += [(t, texts[fi]) for fi, fp in faces if fi != i and poly_box(fp, (at[0] - w / 2, at[1] - lh, at[0] + w / 2, at[1]))]
        if i in lb and (abs(at[0] - (lb[i][0] + lb[i][2]) / 2) > 1.5 or abs(at[1] - lb[i][3]) > 1.5):
            off.append((t, [round(v) for v in at], "placed at", [round((lb[i][0] + lb[i][2]) / 2), round(lb[i][3])]))
    ok(faces and not bad, f"its end frame: no label's pill over another object's building face ({len(faces)} faces painted)"
       + (f" - {sorted(set(map(str, bad)))}" if bad else ""))
    ok(len(fr.get("labs") or []) == len(texts) and not off, "... each label where the stage placed it - its anchor + its place round "
       "it (ox / oy, added before the clamp)" + (f" - {off}" if off else ""))
    strokes = [x for x in fr["calls"] if x["kind"] == "pin" and x["op"] == "stroke"]
    inn = sorted({texts[fi] for x in strokes for sub in x["path"] for a, b in zip(sub, sub[1:]) for u in (0, .25, .5, .75, 1)
                  for fi, fp in faces if in_poly((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), fp, 1.0)})
    ok(strokes and not inn, f"... no pin stroke inside a building's face ({len(strokes)} pin strokes)"
       + (f" - inside: {inn}" if inn else ""))


# ================================================================================================ 10.4b lit windows, front view
# the release fixes, 4 (b) - each check failed on 72ee6b92 (a box had a faint line per floor; no camera front, no street)
WIN_ITEMS = [{"kind": "building", "x": 0.22, "y": 0.32, "w": 0.14, "d": 0.1, "h": 0.6, "label": "APARTMENTS"},
             {"kind": "tower", "x": 0.48, "y": 0.22, "h": 0.95, "label": "RADIO TOWER"},
             {"kind": "building", "x": 0.76, "y": 0.36, "w": 0.12, "h": 0.45, "label": "HOTEL"},
             {"kind": "building", "x": 0.3, "y": 0.72, "w": 0.1, "h": 0.3, "label": "BANK"},
             {"kind": "tower", "x": 0.7, "y": 0.7, "h": 0.7, "label": "OFFICES"},
             {"kind": "pin", "x": 0.52, "y": 0.55, "label": "SAFE HOUSE"}]
STREET_ITEMS = [{"kind": "building", "x": 0.2, "y": 0.45, "w": 0.12, "d": 0.08, "h": 0.4, "label": "APARTMENTS"},
                {"kind": "tower", "x": 0.42, "y": 0.42, "h": 0.8, "label": "OFFICES"},
                {"kind": "building", "x": 0.62, "y": 0.45, "w": 0.1, "d": 0.08, "h": 0.3, "label": "BAR"},
                {"kind": "building", "x": 0.82, "y": 0.45, "w": 0.1, "d": 0.08, "h": 0.5, "label": "HOTEL"}]


def rgba_of(s):
    """a canvas style 'rgba(r,g,b,a)' (the stage's C()) -> ((r, g, b), a) | (None, None)"""
    m = re.fullmatch(r"rgba\((\d+),(\d+),(\d+),([\d.]+)\)", str(s or ""))
    return ((int(m.group(1)), int(m.group(2)), int(m.group(3))), float(m.group(4))) if m else (None, None)


def box_faces(o, c):
    """the side faces the stage's boxf paints for a risen building / tower o (its objs row) seen from camera c (GS.end_cam) ->
    [(its first corner in boxf's F table - 0 its back, 1 its right, 2 its front, 3 its left -, its 4 corners on the screen in
    boxf's order | None)]: a face is painted when it faces the eye"""
    x, z, w, d, h = o["cx"], o["cz"], o["w"], o["d"], o["h"]
    cs = [(x - w, z - d), (x + w, z - d), (x + w, z + d), (x - w, z + d)]
    out = []
    for a, b, nx, nz in ((0, 1, 0, -1), (1, 2, 1, 0), (2, 3, 0, 1), (3, 0, -1, 0)):
        if nx * (c[0] - (cs[a][0] + cs[b][0]) / 2) + nz * (c[2] - (cs[a][1] + cs[b][1]) / 2) > 0:
            q = [GS._pj(c, px, y, pz) for (px, pz), y in ((cs[a], 0.0), (cs[b], 0.0), (cs[b], h), (cs[a], h))]
            out.append((a, None if None in q else [(p[0], p[1]) for p in q]))
    return out


def sec_stage_windows():
    """F4 (b): the grid stage's buildings were dark boxes with a faint line per floor, and every camera looked down at the floor in
    perspective - the channel's LIGHTS scene is a flat front view of a lit street (lit windows, a street in front of them)"""
    if GS is None or DG is None:
        ok(False, "the modules")
        return
    pose = (getattr(GS, "END_POSE", None) or {}).get("front")
    ok("front" in GS.CAMERAS and pose is not None and abs(pose[1] - 0.1) <= 0.02 and "| front (" in (GS.__doc__ or "")
       and "| front (" in GS.planner_line(f"{SID}_grid3d"),
       f"camera front: a camera of the stage, its end pose at pitch .1 ({pose}), in the doc's camera line and the planners' line")
    lk, pages = DG.finish_look(WIDE), {}
    for cam, items in (("orbit", WIN_ITEMS), ("front", STREET_ITEMS)):
        _, h, _ = page_of(lambda c, cam=cam, items=items: GS.grid_stage(c, 0.0, 6.0, items=items, camera=cam, look=lk,
                                                                        times=[0.5 + 0.6 * k for k in range(len(items))]), 6.0)
        pages[cam] = stage_objs(h)
    S, F = pages["orbit"], pages["front"]
    win, light = [tuple((S.get("look") or {}).get(k) or ()) for k in ("win", "light")]
    a2 = DG._rgb(lk["accent2"])
    ok(len(win) == 3 and win != light and all(min(x, y) <= v <= max(x, y) for v, x, y in zip(win, light, a2)),
       f"a lit window's colour (L.win {win}): the look's light {light} mixed with its second colour {a2}")
    st = F.get("street") or []
    ok(F.get("camera") == "front" and len(st) == 2 and st[0] < st[1]
       and all(st[0] > o["cz"] + (o.get("d") or 0) for o in F.get("objs") or []),
       f"camera front: its page holds its street - a band across the floor in front of the nearest objects (S.street {st})")
    ok("street" not in S, "... the other cameras draw no street")
    if not shutil.which("node"):
        ok(False, "node (the stage's draw code is run in it)")
        return
    res = stage_paint([{"S": P_, "times": [P_["dur"]]} for P_ in (S, S, F, F)])
    ok(res is not None and len(res) == 4, "the stage's own draw code on a recording canvas, each call's style recorded (node)")
    if res is None:
        return
    ok(res[0] == res[1] and res[2] == res[3], "the same time twice paints the same calls, its windows too (an integer hash - never "
       "Math.random, never Math.sin)")
    lit = unlit = 0
    for cam, P_, items, fr in (("orbit", S, WIN_ITEMS, res[0][0]), ("front", F, STREET_ITEMS, res[2][0])):
        c, bad, n_box = GS.end_cam(P_), [], 0
        for i, o in enumerate(P_["objs"]):
            ws, glow = [], 0
            for x in fr["calls"]:
                if x["i"] != i or x["op"] != "fill" or len(x["path"]) != 1 or len(x["path"][0]) != 4:
                    continue
                rgb, al = rgba_of(x.get("style"))
                if rgb == win and abs(al - 0.85) < 1e-3:
                    ws.append((True, x["path"][0]))
                elif rgb == light and abs(al - 0.1) < 1e-3:
                    ws.append((False, x["path"][0]))
                elif rgb == win and abs(al - 0.16) < 1e-3:
                    glow += 1
            if o["kind"] not in ("building", "tower"):
                if ws or glow:
                    bad.append((items[i]["label"], f"windows on a {o['kind']}"))
                continue
            n_box += 1
            floors, faces = int(o["h"] / 0.07 + 0.5), box_faces(o, c)
            mid = [(sum(v[0] for v in p) / 4, sum(v[1] for v in p) / 4) for _, p in ws]       # (each window's middle)
            per = [sum(1 for m in mid if q and in_poly(m, q)) for _, q in faces]
            n_lit = sum(1 for on, _ in ws if on)
            lit, unlit = lit + n_lit, unlit + len(ws) - n_lit
            if not faces or min(per) < 2 * floors or sum(per) != len(ws) or glow != n_lit:
                bad.append((items[i]["label"], f"{floors} floors", f"faces {[f_ for f_, _ in faces]} hold {per} windows",
                            f"{len(ws)} in all, {n_lit} lit, {glow} glows"))
        ok(n_box >= 4 and not bad, f"camera {cam}: each building / tower ({n_box}) has windows on every face it shows - a row per "
           f"floor, 2 or more a row - each lit one with its glow, and nothing else has any" + (f" - {bad}" if bad else ""))
    share = lit / max(1, lit + unlit)
    ok(lit + unlit >= 250 and 0.55 <= share <= 0.70,
       f"... {lit} of {lit + unlit} windows lit in L.win ({share:.0%}, about 62 %), the others in the look's light at .1")
    fr, c = res[2][0], GS.end_cam(F)
    road, gd = tuple((F.get("look") or {}).get("road") or ()), fr.get("ground") or []
    band = [x for x in gd if x["op"] == "fill" and rgba_of(x.get("style"))[0] == road]
    dash = [x for x in gd if x["op"] == "stroke" and rgba_of(x.get("style"))[0] == light]
    xs = [p[0] for x in band for sub in x["path"] for p in sub]
    first = next((n for n, x in enumerate(fr["calls"]) if x["kind"] in ("building", "tower")), None)
    ok(len(band) == 1 and len(dash) >= 10 and bool(xs) and min(xs) <= 0 and max(xs) >= W_ and first is not None
       and all(x["at"] <= first for x in gd),
       f"camera front: its street across the whole frame (a dark band, {len(dash)} light dashes on its centre line), painted after the "
       f"grid and before every building - flat on the floor")
    xm = sum(o["cx"] for o in F["objs"]) / max(1, len(F["objs"]))
    q = GS._pj(c, xm, 0.003, sum(st) / 2) if len(st) == 2 else None
    ok(q is not None and 0 <= q[1] <= H_, f"... in the frame at its end: its middle {round(q[1]) if q else '-'} px down")
    miss, lean = [], []
    for i, o in enumerate(F["objs"]):
        front = next((qq for f_, qq in box_faces(o, c) if f_ == 2), None)          # (its front: the face toward the camera)
        got = [x["path"][0] for x in fr["calls"]
               if x["i"] == i and x["op"] == "fill" and len(x["path"]) == 1 and len(x["path"][0]) == 4]
        near = [max(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a, b in zip(front, p)) for p in got] if front else []
        if not near or min(near) > 2.0:
            miss.append(STREET_ITEMS[i]["label"])
            continue
        lean.append(max(abs(front[3][0] - front[0][0]) / max(1e-6, abs(front[3][1] - front[0][1])),
                        abs(front[2][0] - front[1][0]) / max(1e-6, abs(front[2][1] - front[1][1]))))
    ok(not miss and len(lean) == len(F["objs"]) and max(lean or [9]) <= 0.06,
       f"camera front: at its end each building's front faces the camera, painted where its pose puts it (pitch .1, the long lens - "
       f"Python's projection the same), flat: its upright edges lean {max(lean or [0]):.1%} at most"
       + (f" - not shown: {miss}" if miss else ""))
    pts = [p for x in fr["calls"] for sub in x["path"] for p in sub]
    out = [[round(v) for v in p] for p in pts if not (63 <= p[0] <= W_ - 63 and 83 <= p[1] <= H_ - 63)]
    ok(bool(pts) and not out, "camera front: everything it paints ends inside 64..1856 x 84..1016 (the end framing - 10.3b frames "
       "every camera, front too)" + (f" - out: {out[:4]}" if out else ""))


# ================================================================================================ 10.4c what the labels name
# the release fixes, 4 (c) - each check failed on 72ee6b92 (studio/gridstage.py had no car / tape / lamp: a label naming one
# floated on a thin leader over nothing - POLICE TAPE was a plain ring, a CAR route's label floated on an empty line)
THINGS = [{"kind": "label", "x": 0.3, "y": 0.66, "text": "POLICE CAR", "at_word": "police"},
          {"kind": "label", "x": 0.72, "y": 0.3, "text": "TAPE", "at_word": "tape"},
          {"kind": "label", "x": 0.84, "y": 0.62, "text": "STREET LIGHT", "at_word": "light"},
          {"kind": "label", "x": 0.2, "y": 0.3, "text": "VICE BEACH", "at_word": "beach"},
          {"kind": "ring", "x": 0.45, "y": 0.42, "r": 0.12, "label": "POLICE TAPE", "at_word": "cordon"},
          {"kind": "route", "points": [[0.12, 0.88], [0.4, 0.8], [0.64, 0.9]], "label": "GETAWAY CAR", "at_word": "getaway"}]


def sec_stage_things():
    """F4 (c): the grid stage drew pins / boxes / rings / routes / figures only - a label naming a car, police tape or a street
    light floated on a thin leader over nothing (POLICE TAPE on a plain ring, the CAR label on an empty line)"""
    if GS is None or DG is None:
        ok(False, "the modules")
        return
    syn = (("vehicle", "car"), ("van", "car"), ("truck", "car"), ("cordon", "tape"), ("barrier", "tape"), ("light", "lamp"),
           ("streetlight", "lamp"))
    ok({"car", "tape", "lamp"} <= set(GS.KINDS) and all(GS.SYN.get(k) == v for k, v in syn),
       f"its objects: car, tape, lamp - a vehicle / van / truck, cordon / barrier, light / streetlight drawn as them ({GS.KINDS})")
    sc = GS.scene(THINGS, "CRIME SCENE", "orbit")
    its, notes = sc["items"], " | ".join(sc["notes"])
    got = [(o["kind"], o.get("label")) for o in its]
    ok(got == [("car", "POLICE CAR"), ("tape", "TAPE"), ("lamp", "STREET LIGHT"), ("ring", "POLICE TAPE"), ("route", "GETAWAY CAR")]
       and sc["index"] == [0, 1, 2, 4, 5] and all(f"'{t}' - drawn as the" in notes for t in ("POLICE CAR", "TAPE", "STREET LIGHT")),
       f"a label naming a car / tape / a street light is drawn as that thing, with its label - each said ({got})")
    ok("'VICE BEACH'" in notes and "nothing under it" in notes, "a floating label naming none of them ('VICE BEACH') is left out - "
       "said: nothing under it")
    ok(its[3].get("tape") is True and its[4].get("car") is True and "taped ring" in notes and "at its head" in notes,
       "a ring whose label names tape is a taped ring, a route whose label names a car has that car at its head - both said")
    odd = GS.scene(["VICE BEACH", "COP CAR", {"kind": "ufo", "x": 0.5, "y": 0.5, "label": "UFO"},
                    {"kind": "drone_shot", "x": 0.4, "y": 0.4, "label": "STREETLAMP"}, {"kind": "van", "x": 0.3, "y": 0.5},
                    {"kind": "cordon", "points": [[0.1, 0.5], [0.4, 0.55]], "label": "CORDON"},
                    {"kind": "light", "x": 0.6, "y": 0.4, "h": 5},
                    {"kind": "car", "x": 0.5, "y": 0.7, "count": 9, "label": "POLICE CARS"}])
    k2, n2 = [(o["kind"], o.get("label")) for o in odd["items"]], " | ".join(odd["notes"])
    ok(k2 == [("car", "COP CAR"), ("lamp", "STREETLAMP"), ("car", None), ("tape", "CORDON"), ("lamp", None), ("car", "POLICE CARS")]
       and n2.count("nothing under") == 2, f"a bare text / an unknown kind: the thing its words or kind name, else left out - nothing "
       f"under it, said ({k2})")
    car, tape, lamp = odd["items"][5], odd["items"][3], odd["items"][4]
    ok(car.get("count") == 4 and lamp.get("h") == 0.6 and tape.get("points") == [[0.1, 0.5], [0.4, 0.55]] and "r" not in tape,
       f"... brought into range: cars 1-4, a street light 0.15-0.6 high; tape along its points ({car.get('count')} / "
       f"{lamp.get('h')} / {tape.get('points')})")
    few = GS.scene([{"kind": "tape", "points": [[0.2, 0.2]], "label": "TAPE"},
                    {"kind": "label", "x": 0.5, "y": 0.5, "text": "COPS"}, {"kind": "car", "x": 0.5, "y": 0.5, "label": "TWO CARS"}])
    ok([(o["kind"], o.get("count")) for o in few["items"]] == [("car", 2)]
       and "tape needs 2 or more points" in " ".join(few["notes"]),
       f"tape with one point is left out, said; a label naming cars draws two ({few['notes']})")
    pl, doc = GS.planner_line(f"{SID}_grid3d"), GS.__doc__ or ""
    want = ("car {{x,y,count,label}}", "tape {{x,y,r,label}}", "lamp {{x,y,h,label}}")
    ok(all(x in pl for x in want) and "label {{x,y,text}}" not in pl
       and all(x in doc for x in ("car       {x, y, count, label}", "tape      {x, y, r, label}", "lamp      {x, y, h, label}")),
       "the planners' line offers car / tape / lamp and no floating label; the module doc documents them")
    sh = [v["value"] for _w, v in GS.shown({"items": THINGS, "title": "CRIME SCENE"})]
    ok(sh == ["CRIME SCENE", "POLICE CAR", "TAPE", "STREET LIGHT", "POLICE TAPE", "GETAWAY CAR"],
       f"shown() (the graphics merge's 'said in that shot' check) names what it draws, never the label it leaves out ({sh})")
    lk = DG.finish_look(WIDE)
    _, h, _ = page_of(lambda c: GS.grid_stage(c, 0.0, 6.0, items=THINGS, title="CRIME SCENE", times=[0.4, 1.2, 2.0, 2.4, 2.8, 3.6],
                                              look=lk), 6.0)
    S = stage_objs(h)
    O = S.get("objs") or []
    ok([o.get("kind") for o in O] == ["car", "tape", "lamp", "ring", "route"] and O[3].get("tape") == 1 and O[4].get("car") == 1
       and "VICE BEACH" not in h and all(f"<i></i>{t}</div>" in h for t in ("POLICE CAR", "TAPE", "STREET LIGHT", "GETAWAY CAR")),
       f"its page: a car, tape, a street light, a taped ring and a route with its car, each with its label - no 'VICE BEACH' "
       f"({[o.get('kind') for o in O]})")
    if not shutil.which("node"):
        ok(False, "node (the stage's draw code is run in it)")
        return
    bare = dict(S, objs=[dict(o, tape=0) if o.get("kind") == "ring" else o for o in O])    # (the same ring without its tape)
    res = stage_paint([{"S": S, "times": [S["dur"], S["dur"]]}, {"S": bare, "times": [S["dur"]]}])
    ok(res is not None and len(res) == 2, "the stage's own draw code run on a recording canvas, its new DRAW table wrapped (node)")
    if res is None:
        return
    calls = res[0][0]["calls"]

    def of(kind, i, cs=calls):
        return [c for c in cs if c["kind"] == kind and c["i"] == i]
    n_car, n_tape, n_lamp, n_pool = len(of("car", 0)), len(of("tape", 1)), len(of("lamp", 2)), len(of("pool", 2))
    ok(n_car >= 8 and n_tape >= 20 and n_lamp >= 4 and n_pool >= 2, f"at its end the car, the tape (posts + a striped band), the "
       f"street light and its pool of light are painted ({n_car} / {n_tape} / {n_lamp} + {n_pool} calls)")
    taped, plain = len(of("ring", 3)), len(of("ring", 3, res[1][0]["calls"]))
    ok(taped >= plain + 20, f"the taped ring paints its tape with it ({taped} calls, {plain} without its tape)")
    flat = [n for n, c in enumerate(calls) if c["kind"] in ("pool", "ring", "route", "tape")]
    up = [n for n, c in enumerate(calls) if c["kind"] in ("car", "lamp")]
    ok(flat and up and max(flat) < min(up), "the tape and the light's pool are painted with the floor's flat marks, before what "
       "stands on it")
    ok(calls == res[0][1]["calls"], "the same time twice paints the same (nothing random)")
    end, rc = O[4]["pts"][-1], of("car", 4)
    q = GS._pj(GS.end_cam(S), end[0], 0.03, end[1])
    pts = [p for c in rc for sub in c["path"] for p in sub]
    bx = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)) if pts else None
    ok(q is not None and bx is not None and bx[0] <= q[0] <= bx[2] and bx[1] <= q[1] <= bx[3]
       and abs((bx[0] + bx[2]) / 2 - q[0]) <= 40 and abs((bx[1] + bx[3]) / 2 - q[1]) <= 40,
       f"the route's car sits on its last point at its end ({[round(v) for v in bx] if bx else 'not painted'} round "
       f"{[round(v) for v in q[:2]] if q else '-'})")


# ================================================================================================ 10.5a the drawn objects
# (2026-11-26, the Designer + grid stage release fixes, part 13) the channel's diagrams drew a door keypad, a sticky note and a warning
# sign - no kind of the Designer's: a keypad / a sign with words became a plain label pill, a "note" a glass card. Each is a kind of
# its own now, in the style's own colours and faces, inside the camera's box, marked for the label layer (each check failed on
# 72ee6b92)
OBJ_KEYPAD = {"kind": "keypad", "x": 0.2, "y": 0.48, "code": "1984", "label": "BACK DOOR", "at_word": "door"}
OBJ_NOTE = {"kind": "note", "x": 0.5, "y": 0.46, "lines": ["Bank van tonight", "Meet at the docks"], "label": "THE TIP",
            "at_word": "tip"}
OBJ_SIGN = {"kind": "sign", "x": 0.8, "y": 0.48, "text": "NO ENTRY", "label": "THE VAULT", "at_word": "vault"}
OBJ_SELS = (("keypad", ".rdz-kp"), ("note", ".rdz-nb"), ("sign", ".rdz-sg"))     # (each one's own box: element k is the k-th)


def obj_clip(ctx, eid):
    """the markup of a page's clip eid (motion.Ctx.clip: <div id="eid" ...>...</div>)"""
    return next((x for x in ctx.els if x.startswith(f'<div id="{eid}"')), "")


def obj_layer(html, k):
    """diagram element k's own layer: <div class="rdz-el rdz-e<k> ...">, up to the next element's or the label layer"""
    a = html.find(f'<div class="rdz-el rdz-e{k} ')
    if a < 0:
        return ""
    ends = [x for x in (html.find('<div class="rdz-el rdz-e', a + 10), html.find('<div class="rdz-labs"', a)) if x > a]
    return html[a:min(ends)] if ends else html[a:]


def obj_colour(text, c):
    """a colour (#RRGGBB) in a markup: as written, or as diagram.rgba() of it"""
    r, g, b = (int(str(c).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    return str(c).upper() in text.upper() or f"rgba({r},{g},{b}," in text


def obj_box(html, cls):
    """(x0, y0, x1, y1) px of the element of class cls whose inline style starts position:absolute;left;top;width;height | None"""
    m = re.search(r'class="%s" style="position:absolute;left:(-?[\d.]+)px;top:(-?[\d.]+)px;width:([\d.]+)px;height:([\d.]+)px'
                  % re.escape(cls), html)
    if not m:
        return None
    x, y, w, h = (float(v) for v in m.groups())
    return x, y, x + w, y + h


def obj_tweens(js, sel):
    """every tl.fromTo of a page script on exactly sel, each its call's text (its position last), in order"""
    return ["tl.fromTo(" + c.split(");")[0] for c in js.split("tl.fromTo(")[1:] if c.startswith(f'"{sel}"')]


def obj_at(call):
    """a tween call's position (s) | None"""
    m = re.search(r",(-?[\d.]+)$", call)
    return float(m.group(1)) if m else None


def sec_objects_a():
    """(2026-11-26) the Designer's drawn objects: a keypad (its code typed key by key - dots in its display, never the digits), a
    sticky note (its own lines as written) and a warning sign (a '!' triangle over a plate with its words)"""
    if DG is None or RD is None:
        ok(False, "the modules")
        return
    load()
    LK = RD.look(SID)
    ok(set(DG.KINDS) >= {"keypad", "note", "sign"} and all(callable(DG.DRAW.get(x)) for x in ("keypad", "note", "sign")),
       f"keypad, note and sign are kinds the Designer draws ({', '.join(DG.KINDS)})")
    doc, pl, sch = DG.__doc__ or "", DG.planner_line(f"{SID}_diagram"), DG.schema_text()
    rows = {kd: re.search(r"^  %s +\{[^\n]*\} +\S" % kd, doc, re.M) is not None for kd in ("keypad", "note", "sign")}
    ok(all(rows.values()) and all(f"{kd} {{{{" in pl for kd in rows) and all(f"\n  {kd}  " in sch for kd in rows),
       f"the docs: each its own schema line in studio/diagram.py (python -m studio.reapdesign schema prints it) and its place in the "
       f"planners' line ({rows})")
    sc = DG.scene([OBJ_KEYPAD, OBJ_NOTE, OBJ_SIGN])
    got = {x["kind"]: x for x in sc["items"]}
    kp, nt, sg = got.get("keypad") or {}, got.get("note") or {}, got.get("sign") or {}
    view = [(x["kind"], x.get("code"), x.get("lines"), x.get("text"), x.get("label")) for x in sc["items"]]
    ok(not sc["notes"] and (kp.get("code"), kp.get("label")) == ("1984", "BACK DOOR") and nt.get("lines") == OBJ_NOTE["lines"]
       and nt.get("label") == "THE TIP" and (sg.get("text"), sg.get("label")) == ("NO ENTRY", "THE VAULT"),
       f"scene() keeps each as written: a keypad's code, a note's lines in their own case (a 'note' is no glass card any more), a "
       f"sign's words, each one's label ({view}; {sc['notes']})")
    syn, seen = {"pin pad": "keypad", "code": "keypad", "sticky": "note", "post-it": "note", "warning": "sign"}, {}
    for w_, want in syn.items():
        s_ = DG.scene([{"kind": w_, "x": 0.5, "y": 0.5, "code": "12", "lines": ["Back at nine"], "text": "WATCH OUT", "label": "HERE"}])
        seen[w_] = (s_["items"][0]["kind"], " | ".join(s_["notes"]))
    ok(all(seen[w_][0] == want and f"drawn as {want!r}" in seen[w_][1] for w_, want in syn.items()),
       f"their other names: code / pin pad -> keypad, sticky / post-it -> note, warning -> sign - each said ({seen})")

    def one(it):
        s_ = DG.scene([it, {"kind": "pin", "x": 0.2, "y": 0.2, "label": "PIN"}])
        return next((x for x in s_["items"] if x["kind"] == it["kind"]), None), " | ".join(s_["notes"])
    (k1, m1), (k2, m2), (k3, m3), (k4, m4) = (one(dict(OBJ_KEYPAD, code=c_)) for c_ in ("19-84 x", "123456789012", 1984, "ABCD"))
    ok(k1 is not None and k1["code"] == "1984" and "its code" in m1 and "digits only" in m1 and k2 is not None
       and k2["code"] == "12345678" and "first 8 digits" in m2 and k3 is not None and k3["code"] == "1984" and "code" not in m3
       and k4 is not None and k4["code"] == "" and "no key lights" in m4,
       f"a keypad's code: its digits only (said), 8 at most (said), a number as its digits, none: no key lights (said) "
       f"({[(x or {}).get('code') for x in (k1, k2, k3, k4)]}; {m1} / {m2} / {m4})")
    nb, sb = {"kind": "note", "x": 0.5, "y": 0.5}, {"kind": "sign", "x": 0.5, "y": 0.5}
    (n1, q1), (n2, q2), (n3, q3), (n4, q4) = (one(dict(nb, **x)) for x in (
        {"lines": ["one", "two", "three", "four", "five", "six"]}, {"text": "Bank van, tonight"}, {}, {"label": "THE PLAN"}))
    ok(n1 is not None and n1["lines"] == ["one", "two", "three", "four"] and "first 4 lines" in q1 and n2 is not None
       and n2["lines"] == ["Bank van", "tonight"] and not n2.get("label") and n3 is None and "a note with no words" in q3
       and n4 is not None and n4["lines"] == ["THE PLAN"] and not n4.get("label") and "label written on it" in q4,
       f"a note: its first 4 lines (said), one text at its commas and never its label too, no words: left out (said), only a "
       f"label: written on it (said) ({q1} / {(n2 or {}).get('lines')} / {q3} / {q4})")
    (s1, r1), (s2, r2), (s3, r3) = (one(dict(sb, **x)) for x in (
        {}, {"label": "DANGER"}, {"text": "AUTHORISED PERSONNEL ONLY BEYOND THIS POINT"}))
    ok(s1 is None and "a sign with no words" in r1 and s2 is not None and s2["text"] == "DANGER" and not s2.get("label")
       and "on its plate" in r2 and s3 is not None and s3["text"] == "AUTHORISED PERSONNEL" and "cut" in r3 and not s3.get("label"),
       f"a sign: no words: left out (said), only a label: on its plate (said), a long text: its first whole words (said) - never "
       f"its label too ({r1} / {(s2 or {}).get('text')} / {(s3 or {}).get('text')!r})")
    bx, D_ = DG.box("push"), DG._Draw(None, "zz", LK, 0.0, 6.0, "push")
    for k_, it in enumerate(sc["items"]):
        DG.DRAW[it["kind"]](D_, k_, it, 0.5 + 0.4 * k_)
    ok(sorted(k_ for k_, _b in D_.solid) == [0, 1, 2] and [p["k"] for p in D_.pills] == [0, 1, 2]
       and all(bx[0] - 1 <= b_[0] and bx[1] - 1 <= b_[1] and b_[2] <= bx[2] + 1 and b_[3] <= bx[3] + 1 for _k, b_ in D_.solid),
       f"each is marked for the label layer inside the push camera's box (diagram.box) and has its label pill "
       f"({[(k_, [round(v) for v in b_]) for k_, b_ in D_.solid]})")
    vals = [s["value"] for _, s in DG.shown({"items": [OBJ_KEYPAD, OBJ_NOTE, OBJ_SIGN]})]
    ok(all(x in vals for x in OBJ_NOTE["lines"] + ["NO ENTRY", "BACK DOOR", "THE TIP", "THE VAULT"])
       and not any("1984" in str(v) for v in vals),
       f"shown() lists the note's lines, the sign's words and each label - never the keypad's code (no number the scene shows) ({vals})")
    tp, w = os.path.join(SD, "theme.py"), f"{SID}_diagram"
    keep = open(tp, encoding="utf-8").read()
    try:
        designed_on([(w, "diagram")])
        a_ = PG.unsaid_numbers({"type": w, "items": [OBJ_KEYPAD]}, lambda: set())
        b_ = PG.unsaid_numbers({"type": w, "items": [dict(OBJ_NOTE, lines=["2 guards at the door"]), dict(OBJ_SIGN, text="ROUTE 66")]},
                               lambda: set())
        ok(a_ == [] and any("2 guards" in x for x in b_) and any("ROUTE 66" in x for x in b_),
           f"the graphics merge's 'said in that shot' check: a keypad's code is no number it names, a number on a note or a sign "
           f"nobody says is named ({a_} / {b_})")
    finally:
        set_lock(True)
        open(tp, "w", encoding="utf-8").write(keep)
        load()
    ids = []
    corner = [dict(OBJ_KEYPAD, x=0.99, y=0.01), dict(OBJ_NOTE, x=0.01, y=0.99),
              dict(OBJ_SIGN, x=0.99, y=0.99, text="AUTHORISED STAFF ONLY")]
    hf, _, ctx = page_of(lambda c: ids.extend([
        DG.diagram_scene(c, 0.0, 6.0, items=[OBJ_KEYPAD, OBJ_NOTE, OBJ_SIGN], title="THE PLAN", camera="push", times=[0.4, 0.9, 1.4],
                         look=LK),
        DG.diagram_scene(c, 6.0, 6.0, items=corner, camera="push", times=[6.4, 6.9, 7.4], look=LK)]), 12.0)
    js, (e0, e1) = "\n".join(ctx.js), ids
    mk = {kd: obj_layer(obj_clip(ctx, e0), i) for i, (kd, _c) in enumerate(OBJ_SELS)}
    miss = [kd for i, (kd, _c) in enumerate(OBJ_SELS) if f'rdz-e{i} rdz-{kd}"' not in mk[kd]]
    ok(not miss, "each is drawn on the page: its own rdz-keypad / rdz-note / rdz-sign layer" + (f" - missing: {miss}" if miss else ""))
    want = (("accent", LK["accent"]), ("second colour", LK["accent2"]), ("light", LK["light"]))
    lack = {kd: [n_ for n_, c_ in want if not obj_colour(m_, c_)] for kd, m_ in mk.items()}
    lack = {kd: v for kd, v in lack.items() if v}
    ok(not miss and not lack, f"each in the style's own colours: its accent, its second colour and its light in its own markup "
       f"({ {n_: c_ for n_, c_ in want} })" + (f" - missing: {lack}" if lack else ""))
    ok('<b class="rdz-disp"' in mk["keypad"] and '<b class="rdz-disp"' in mk["sign"] and 'class="rdz-txt rdz-nl1_0"' in mk["note"]
       and '<span class="rdz-txt"' in mk["sign"] and "Bank van tonight" in mk["note"] and "uppercase" not in mk["note"],
       "... and its faces: the keys' digits and the sign's '!' in the display face, the note's lines (as written, never in capitals) "
       "and the sign's words in the text face")
    kpm, keys_, on_key = mk["keypad"], "123456789*0#", []
    for j, d in enumerate("1984"):
        a_ = kpm.find(f'class="rdz-kk0_{keys_.index(d)}"')
        on_key.append(a_ >= 0 and f'class="rdz-kh0_{j}"' in kpm[a_:kpm.find("</div>", a_)])
    press = [obj_tweens(js, f"#{e0} .rdz-kh0_{j}") for j in range(4)]
    t_on = [obj_at(p[0]) if p else None for p in press]
    pops = [x for i in range(12) for x in (obj_at(c) for c in obj_tweens(js, f"#{e0} .rdz-kk0_{i}")) if x is not None]
    ok(all(on_key) and None not in t_on and t_on == sorted(t_on) and len(set(t_on)) == 4 and len(pops) == 12
       and min(t_on) >= max(pops)
       and all(len(p) == 2 and "immediateRender" not in p[0] and "immediateRender:false" in p[1] for p in press),
       f"the keypad types its code: each digit lights ITS key, one after the other, once its 12 keys are in - each light's later "
       f"tween immediateRender:false ({on_key}; lights at {t_on}, keys in by {max(pops or [0]):.2f} s)")
    dots = re.findall(r'class="rdz-kd0_(\d+)"', kpm)
    ok(sorted(dots) == ["0", "1", "2", "3"] and "1984" not in kpm,
       f"... and fills one dot of its display per digit - dots, never the digits ('1984' nowhere in its markup; {len(dots)} dots)")
    sgc = obj_tweens(js, f"#{e0} .rdz-sg2")
    ok(len(sgc) == 5 and "immediateRender" not in sgc[0] and "scale" in sgc[0]
       and all("immediateRender:false" in c and "scale" not in c and "opacity" in c for c in sgc[1:]),
       f"the sign pops in, then blinks twice - every opacity tween after its first immediateRender:false (the same frame at every "
       f"seek; {len(sgc)} tweens on it)")
    cm = {kd: obj_layer(obj_clip(ctx, e1), i) for i, (kd, _c) in enumerate(OBJ_SELS)}
    at = {"keypad": obj_box(cm["keypad"], "rdz-kp0"), "note": obj_box(cm["note"], "rdz-nb1"), "sign": obj_box(cm["sign"], "rdz-sg2"),
          "its plate": obj_box(cm["sign"], "rdz-sp2")}
    bad = {n_: b_ for n_, b_ in at.items()
           if b_ is None or b_[0] < bx[0] - 1 or b_[1] < bx[1] - 1 or b_[2] > bx[2] + 1 or b_[3] > bx[3] + 1}
    ok(not bad, f"each pushed into a corner stays inside the push camera's box (diagram.box: {[round(v) for v in bx]})"
       + (f" - outside: {bad}" if bad else ""))
    ts = [4.4, 5.9, 10.4, 11.9]
    sels = [f"#{e} {c_}{i}" for e in ids for i, (_kd, c_) in enumerate(OBJ_SELS)]
    B = boxes(hf, ts, sels + [f"#{e} {s_}" for e in ids for s_ in (".rdz-sp2", ".rdz-pill")])
    if B is None:
        ok(False, "the objects measured in the renderer's own headless Chrome")
    else:
        out, spill, n_ = [], [], 0
        for t in ts:
            e = ids[0] if t < 6.0 else ids[1]
            for r in [x for x in (B.get(round(t, 3)) or []) if x["sel"].startswith(f"#{e} ")]:
                n_ += 1
                if not inside(r, (0, 0, W_, H_), text=False):
                    out.append((t, r["sel"].split()[-1], [round(r[x]) for x in ("x0", "y0", "x1", "y1")]))
                if not inside(r, (r["x0"], r["y0"], r["x1"], r["y1"])):
                    spill.append((t, r["sel"].split()[-1], r["text"][:24]))
        ok(n_ == 7 * len(ts) and not out, f"under the push camera every object, the sign's plate and every label pill stay inside the "
           f"1920x1080 frame - each also pushed into a corner ({n_} boxes at {ts})" + (f" - out: {out[:4]}" if out else ""))
        ok(n_ == 7 * len(ts) and not spill, "... and every text inside its own object: the keys' digits in the keypad, the note's lines "
           "on the note, the '!' in its triangle, the words on the plate" + (f" - spilling: {spill[:4]}" if spill else ""))
    a, b = snap(hf, 0.15), snap(hf, 5.8)
    ok(a is not None and b is not None, "REAL frames of the objects (HyperFrames snapshot)")
    if a is not None and b is not None:
        reg = (100, 220, 640, 860)                  # (around the keypad - x 0.2, y 0.48 - under the push)
        pa, pb = pink(a.crop(reg)), pink(b.crop(reg))
        ok(pb >= 1500 and pb > 3 * max(pa, 1), f"a REAL frame: the keypad builds in the style's pink (its edge, its keys) - {pa} px "
           f"around it at the start -> {pb} px at the end")
        b.save(os.path.join(TMP, "objects_end.png"))


# ================================================================================================ 10.7b compare timing
# (2026-11-26, the Designer + grid stage release fixes, fix 7 (b)) app.reaper compare took a designed device's "ours" frame
# while its last element was still building in. Now the preview keeps what each top-level call said of it (ctx._built_at, fix
# 7 (a)) as its row's "built" in research/preview.json (PREVIEW_V stays 3: an older record has none) and compare takes that
# device's frame no earlier - _ours_at: built + 0.1, never in its call's last 0.05 s - with a NOTE naming the time used;
# compare.json "moved" lists them
def sec_compare_built():
    """compare takes a designed device's "ours" only after its last element is in: _ours_at's and _reel_built's units; a REAL
    _preview_build's row "built" = what that call said (ctx._built_at, reel time - never an earlier call's); compare's NOTE and
    compare.json "moved" on a made-up preview.json (none for a row without "built"), its frame the moved one; add's next line"""
    if RD is None or DG is None:
        ok(False, "studio/reapdesign.py + studio/diagram.py: compare takes \"ours\" after the last element is in")
        return
    import functools
    T, TT = f"{SID}_diagram", f"{SID}_title"
    oa, rb = getattr(R, "_ours_at", None), getattr(R, "_reel_built", None)

    def num(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool)

    def near(v, want):
        return num(v) and abs(float(v) - want) < 1e-6

    def at(ot, rows, d=None):
        """R._ours_at for the diagram's device (or d) on these rows of the diagram -> (time, note); none: (None, None)"""
        return oa(d or {"name": "per-sentence diagram", "template": T}, ot, {T: rows}) if oa else (None, None)
    t1, n1 = at(1.2, [(1.0, 4.0, None)])                       # (a) the units
    t2, n2 = at(3.0, [(1.0, 4.0, 2.6)])
    t3, n3 = at(1.2, [(1.0, 4.0, 2.6)], {"name": "title", "template": TT})
    ok(near(t1, 1.2) and n1 is None and near(t2, 3.0) and n2 is None and near(t3, 1.2) and n3 is None,
       f"_ours_at: no \"built\" in its row (any other template, an older preview), built before its \"ours\", another "
       f"template's device - its \"ours\" as it is, no note ({[t1, n1, t2, n2, t3, n3]})")
    t, n = at(1.2, [(1.0, 4.0, 2.6)])
    ok(near(t, 2.7) and isinstance(n, str) and "(1.2 s)" in n and "2.60 s in the reel" in n and "taken at 2.70 s" in n
       and 'set its "ours" to 2.70 in devices.json' in n, f"... built after its \"ours\": built + 0.1, said ({t}: {n})")
    t, n = at(1.2, [(1.0, 4.0, 5.0)])
    ok(near(t, 3.95) and isinstance(n, str) and "taken at 3.95 s" in n,
       f"... built past its call's end: its end - 0.05 ({t}: {n})")
    t, n = at(1.2, [(1.0, 6.655, 6.605)])
    t_, n_ = at(6.605, [(1.0, 6.655, 6.605)])
    ok(near(t, 6.605) and isinstance(n, str) and "taken at 6.605 s" in n and near(t_, 6.605) and n_ is None,
       f"... a call whose last element is in at its very end: 6.605, never rounded before it - set there, nothing moves again "
       f"({t}: {n}; {t_}, {n_})")
    two = [(1.0, 3.0, 2.5), (5.0, 8.0, 7.0)]
    (t5, _), (t6, _), (t7, n7) = at(5.5, two), at(1.5, two), at(4.2, two)
    ok(near(t5, 7.1) and near(t6, 2.6) and near(t7, 4.2) and n7 is None,
       f"... two calls of one template: the row of the call whose span holds its \"ours\" (5.5 -> 7.1, 1.5 -> 2.6); one in "
       f"neither keeps it - _reel_miss says that ({[t5, t6, t7]})")
    pvx = {"templates": [{"type": T, "shot": 1, "demo": 1.0, "demo_end": 4.0, "reel": 1.0, "end": 4.0, "built": 2.6},
                         {"type": TT, "shot": 2, "demo": 4.0, "demo_end": 6.0, "reel": 4.0, "end": 6.0}, "junk", {"type": T}]}
    rbx = rb(pvx) if rb else None
    ok(rbx == {T: [(1.0, 4.0, 2.6)], TT: [(4.0, 6.0, None)]}
       and R._reel_spans(pvx)[0] == {T: [(1.0, 4.0, 1.0, 4.0)], TT: [(4.0, 6.0, 4.0, 6.0)]},
       f"_reel_built: each drawn call's (reel, end, built), None without one; _reel_spans keeps its 4-tuples (_reel_miss "
       f"unpacks them) ({rbx})")
    # (b) a REAL preview of the test style: its demo() calls the diagram at 1.0 s between two titles (THEME0 + a DESIGNED block)
    tp, res = os.path.join(SD, "theme.py"), os.path.join(SD, "research")
    dj = os.path.join(res, "devices.json")
    keep_tp, keep_dj = open(tp, encoding="utf-8").read(), open(dj, encoding="utf-8").read()
    outs = [os.path.join(SD, "reel.mp4"), os.path.join(SD, "hf"), os.path.join(res, "preview.json"),
            os.path.join(res, "compare.json")]
    had, cmp0 = {p: os.path.exists(p) for p in outs}, set(glob.glob(os.path.join(res, "compare_*.jpg")))
    real, seen = DG.diagram_scene, []

    @functools.wraps(real)
    def spy(ctx, *a, **k):                                     # (what each call said once it returned: ctx._built_at)
        out = real(ctx, *a, **k)
        seen.append((str(getattr(ctx, "hf", "")).replace("\\", "/"), a[0] if a else k.get("t0"),
                     getattr(ctx, "_built_at", None)))
        return out
    try:
        txt = THEME0.replace('    zz_design_test_title(ctx, 0.0, 2.0, "DESIGN TEST")\n',
                             '    zz_design_test_title(ctx, 0.0, 1.0, "DESIGN TEST")\n'
                             f'    zz_design_test_diagram(ctx, 1.0, 6.0, title="THE HEIST", items={DIA_ITEMS!r})\n'
                             '    zz_design_test_title(ctx, 7.0, 1.0, "THE END")\n')
        txt = txt.replace("M.page(ctx, 2.0)", "M.page(ctx, 8.0)")
        open(tp, "w", encoding="utf-8").write(txt)
        json.dump(DEVICES0, open(dj, "w", encoding="utf-8"), indent=1)
        set_lock(False)
        c, out = rd_cli("add", SID, "diagram", "--as", T, "--name", "per-sentence diagram", "--no-frame")
        nx = next((ln for ln in out.splitlines() if ln.strip().startswith("next:")), "")
        ok(txt.count(T) == 1 and "M.page(ctx, 8.0)" in txt and c == 0, f"(fixture) demo() calls {T} at 1.0 s between two "
           f"titles; add files it ({c}: {out.strip()[-160:]!r})")
        ok('its "ours" after its last element is in (compare takes it no earlier)' in nx,
           f"`python -m studio.reapdesign add`'s next line: its \"ours\" after its last element is in - compare takes it no "
           f"earlier ({nx.strip()[-170:]!r})")
        MADE.append(os.path.join(ROOT, "projects", R.PREV + SID))
        DG.diagram_scene = spy                                 # (the wrapper takes its base when theme.py loads: load())
        buf = io.StringIO()
        try:
            mod = load()
            with contextlib.redirect_stdout(buf):
                pv = R._preview_build(U.read(SID), mod, U.path(SID, "hf"))[1]
        except Exception as e:                                 # noqa: BLE001
            pv = {"why": f"{type(e).__name__}: {str(e)[:200]}"}
        finally:
            DG.diagram_scene = real
            load()
        rows = [x for x in pv.get("templates") or [] if isinstance(x, dict)]
        row = next((x for x in rows if x.get("type") == T), None) or {}
        tits = [x for x in rows if x.get("type") == TT]
        on = row.get("reel") if num(row.get("reel")) else -9.0
        said = next((s[2] for s in reversed(seen) if (R.PREV + SID) in s[0] and num(s[1]) and abs(s[1] - on) < 0.002), None)
        want = round(min(float(said), float(row["end"]) - 0.05), 3) if num(said) and num(row.get("end")) else None
        ok(pv.get("through") == "hf_build" and want is not None and num(row.get("built")) and abs(row["built"] - want) <= 0.001
           and row["built"] > on + 1.0,
           f"a REAL preview (demo() through hf_build): the row of {T} keeps \"built\" = what that call said (ctx._built_at "
           f"{said}, reel time), later than \"reel\" + 1 s ({row or pv.get('why') or buf.getvalue()[-300:]})")
        ok(len(tits) == 2 and not [x for x in tits if "built" in x],
           f"... the style's own titles (they say nothing of it) have none - the one right after the diagram too: each call's "
           f"own, never an earlier one's ({tits})")
        ok(R.PREVIEW_V == 3 and pv.get("v") == 3,
           f"... PREVIEW_V stays 3: an older record simply has no \"built\" - a new version would refuse every member's "
           f"reap in progress ({pv.get('v')})")
        # (c) compare on a made-up preview.json, the fixture's own video as the stand-in reel
        reel = os.path.join(SD, "reel.mp4")
        shutil.copy(REF, reel)
        json.dump({"through": "hf_build", "v": R.PREVIEW_V, "at": time.time(), "project": f"projects/{R.PREV}{SID}", "shots": 2,
                   "templates": pvx["templates"][:2], "left_out": [], "keys": [], "notes": []},
                  open(os.path.join(res, "preview.json"), "w", encoding="utf-8"))
        json.dump({"devices": [{"name": "per-sentence diagram", "template": T, "ref": "ref@1.0", "seen": ["ref@1.0", "ref@4.0"],
                                "ours": 1.2, "dur": 0.4},
                               {"name": "title", "template": TT, "ref": "ref@4.5", "seen": ["ref@4.5", "ref@2.0"], "ours": 4.5,
                                "dur": 0.4}], "one_offs": [], "helpers": {}}, open(dj, "w", encoding="utf-8"), indent=1)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                R.compare(U.read(SID))
            cerr = None
        except (Exception, SystemExit) as e:                   # noqa: BLE001 - (compare's own sys.exit too)
            cerr = f"{type(e).__name__}: {e}"
        notes = [ln for ln in buf.getvalue().splitlines() if ln.startswith("NOTE ")]
        mv = [ln for ln in notes if ln.startswith("NOTE per-sentence diagram:")]
        try:
            cj = json.load(open(os.path.join(res, "compare.json"), encoding="utf-8"))
        except (OSError, ValueError):
            cj = {}
        ok(cerr is None and len(mv) == 1 and "(1.2 s)" in mv[0] and "taken at 2.70 s" in mv[0]
           and 'set its "ours" to 2.70 in devices.json' in mv[0],
           f"compare (its own reel): a device whose \"ours\" 1.2 comes before its row's \"built\" 2.6 - a NOTE naming 2.70, "
           f"the time its frame is taken ({cerr or mv})")
        mvd = cj.get("moved") if isinstance(cj, dict) else cj
        ok(mvd == {"per-sentence diagram": [1.2, 2.7]},
           f"... compare.json \"moved\": {{name: [its \"ours\", the time used]}} ({mvd})")
        ok(cerr is None and not [ln for ln in notes if ln.startswith("NOTE title:")],
           f"... a row without \"built\" (the title): no NOTE, its \"ours\" as it is ({notes})")
        img = None
        with contextlib.suppress(OSError):
            with Image.open(os.path.join(res, "compare_01.jpg")) as im_:
                img = im_.convert("RGB").crop((670, 74, 1310, 434))   # (row 1's frame of ours: x W + 30, y 40 + 34)
        f27, f12 = R._frame(reel, 2.7, 640), R._frame(reel, 1.2, 640)
        d27 = diff(img, f27.resize((640, 360))) if img is not None and f27 is not None else None
        d12 = diff(img, f12.resize((640, 360))) if img is not None and f12 is not None else None
        ok(d27 is not None and d12 is not None and d27 < d12,
           f"... compare_01.jpg's frame of ours IS the reel at 2.70 s, never at its \"ours\" 1.2 (mean difference "
           f"{None if d27 is None else round(d27, 1)} / {None if d12 is None else round(d12, 1)})")
    finally:
        DG.diagram_scene = real
        set_lock(True)
        open(tp, "w", encoding="utf-8").write(keep_tp)
        open(dj, "w", encoding="utf-8").write(keep_dj)
        for p in outs + sorted(set(glob.glob(os.path.join(res, "compare_*.jpg"))) - cmp0):
            if had.get(p):
                continue
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
            else:
                with contextlib.suppress(OSError):
                    os.remove(p)
        load()


# ================================================================================================ 10.1b the 3D grid stage on it
# (2026-11-26, the Designer + grid stage release fixes, part 5 - fix 1 b) the 3D grid stage laid the studio's gradient and a vignette
# over the whole frame where the channel's grid floor stands on ITS stage (its plum glow, its nebulae). gridstage.grid_stage's
# own_stage (its wrapper passes it once the style's own stage is drawn under it - 10.1a): the wrap clear, no vignette, back() clears
# its canvas and lays only the floor's glow at half strength; the grid, the objects, their labels and the title exactly as before.
# The recording canvas (PAINT_JS) records a clear as {"op": "clear", "i": -1} - only a stage on a style's own stage clears its canvas
GLOW_WS = f"{GLOW_SID}_grid3d"


def sec_own_floor():
    """F1 (b): the 3D grid stage's canvas laid the studio's gradient (+ a vignette) over the frame where the channel's floor stands on
    its nebula stage. On the style's own stage - its wrapper draws it first, under the device (10.1a) - the stage is a clear floor on
    it: its wrap transparent, no vignette, its canvas cleared each frame and only the floor's glow laid, at half strength"""
    if (RD is None or GS is None or not hasattr(RD, "stage_under")
            or "own_stage" not in inspect.signature(GS.grid_stage).parameters):
        ok(False, "studio/gridstage.py: grid_stage(..., own_stage) - the 3D grid stage's floor on the style's own stage (studio/"
           "reapdesign.py stage_under draws it under the device)")
        return
    try:
        gm = glow_designed(True, picks=((GLOW_WS, "stage"),))
        set_lock(False)
        fn = getattr(gm, GLOW_WS)
        ps = list(inspect.signature(fn).parameters)
        ok(ps == ["ctx", "t0", "dur", "items", "title", "camera", "times"] and "own_stage" in RD._HIDDEN,
           f"the stage's wrapper: its parameters as a planner sees them - own_stage is the wrapper's own (_HIDDEN) ({ps})")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            hf_on, h_on, c_on = page_of(lambda c: fn(c, 0.0, 6.0, items=STAGE_ITEMS), 6.0, theme=GLOW_SID)
        ts = [track_of(e) for e in c_on.els]
        ks = [i for i, e in enumerate(c_on.els) if 'class="zg-stage"' in e]
        kg = [i for i, e in enumerate(c_on.els) if 'class="rdg-wrap"' in e]
        ok(len(ks) == 1 and len(kg) == 1 and ks[0] < kg[0] and ts[ks[0]] == 10 < ts[kg[0]] == GS.TRACK
           and "could not be drawn" not in buf.getvalue(), f"its page: the style's own stage clip (its helper zz_design_glow_stage - "
           f"zg-stage + its nebulae) first, on track 10 - under the grid stage's on {GS.TRACK} ({list(enumerate(ts))})")
        so, el = stage_objs(h_on), (c_on.els[kg[0]] if kg else "")
        ok(so.get("own") == 1 and re.search(r"\.rdg-wrap\{[^}]*background:transparent[;}]", el) is not None and "rdg-vig" not in el,
           f'... the stage on it clear: "own":1 in its draw data ({so.get("own")!r}), its wrap transparent, no vignette')
        # the same stage called directly: own_stage off (every call but its wrapper's on a style's own stage) and on
        lk_g = RD.look(GLOW_SID)
        with contextlib.redirect_stdout(io.StringIO()):
            hf_off, h_off, c_off = page_of(lambda c: GS.grid_stage(c, 0.0, 6.0, items=STAGE_ITEMS, look=lk_g), 6.0, theme=GLOW_SID)
            _, h_on2, c_on2 = page_of(lambda c: GS.grid_stage(c, 0.0, 6.0, items=STAGE_ITEMS, look=lk_g, own_stage=True), 6.0,
                                      theme=GLOW_SID)
        s_off, s_on = stage_objs(h_off), stage_objs(h_on2)
        e_off, e_on = (c_off.els or [""])[0], (c_on2.els or [""])[0]
        ok(bool(s_off) and "own" not in s_off and e_off.count("rdg-vig") == 2
           and re.search(r"\.rdg-wrap\{[^}]*background:%s[;}]" % re.escape(lk_g["stage"]), e_off) is not None,
           f"own_stage off: its draw data, its stage colour ({lk_g['stage']}) and its vignette as before")
        undo = re.sub(r"(\.rdg-wrap\{[^}]*background:)transparent", lambda m: m.group(1) + lk_g["stage"], e_on)
        bare = re.sub(r"#rdg\d+ \.rdg-vig\{[^}]*\}", "", e_off).replace('<div class="rdg-vig"></div>', "")
        ok(s_on.get("own") == 1 and dict(s_on, own=None) == dict(s_off, own=None) and so == s_on and undo == bare
           and [x.replace(',"own":1', "") for x in c_on2.js] == c_off.js, "... on: only those differ - the same objects, look and "
           "camera in its draw data (the wrapper's too), the same canvas, labels, title and timeline")
        # a style with no stage of its own: nothing drawn under it - the studio's ground
        bw = f"{BARE_SID}_grid3d"
        fixture_style(BARE_SID, RD.write_block(BARE_SID, BARE_PY, {"picks": [{"w": bw, "device": "stage", "name": "stage"}]}))
        RD._STAGES.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            bm = U._load(BARE_SID)
            M.THEMES[BARE_SID] = bm.THEME
            cb = page_of(lambda c: getattr(bm, bw)(c, 0.0, 4.0, items=STAGE_ITEMS), 4.0, theme=BARE_SID)[2]
        hb = "".join(cb.els) + "".join(cb.js)
        ok(len(cb.els) == 1 and "rdg-wrap" in hb and '"own":1' not in hb and hb.count("rdg-vig") == 2
           and "background:transparent" not in hb, "a style with no stage of its own: nothing drawn under its grid stage, which keeps "
           "the studio's ground (its stage colour, its vignette) as before")
        # its own draw code on the recording canvas: own 0 and own 1
        if not shutil.which("node"):
            ok(False, "node (the stage's draw code is run in it)")
        else:
            res = stage_paint([{"S": dict(s_off, own=k), "times": [2.6, 4.2, 5.8]} for k in (0, 1)])
            ok(res is not None and len(res) == 2, "its own draw code on the recording canvas (node: its fake canvas has clearRect) with "
               "own 0 and own 1")
            if res is not None and len(res) == 2:
                f0, f1 = res
                c0 = [sum(c["op"] == "clear" for c in f["calls"]) for f in f0]
                c1 = [sum(c["op"] == "clear" for c in f["calls"]) for f in f1]
                first = all(f["calls"] and f["calls"][0]["op"] == "clear" for f in f1)
                strip_ = lambda cs: [{k_: v_ for k_, v_ in c.items() if k_ != "at"} for c in cs if c["op"] != "clear"]   # (P11 counts "at" over every call;
                same_ = all(strip_(y["calls"]) == strip_(x["calls"]) for x, y in zip(f0, f1))   #  own 1's clear shifts it by one)
                n0 = sum(len(f["calls"]) for f in f0)
                ok(c0 == [0, 0, 0] and c1 == [1, 1, 1] and first and same_ and n0 > 0, f"own 1: its canvas cleared first in each frame "
                   f"(clears {c1}; own 0: {c0}), then every object painted exactly as with own 0 ({n0} paint calls)")
        # REAL frames: on its own stage (the wrapper's page) and with own_stage off (the studio's gradient)
        a, b = snap(hf_on, 5.8), snap(hf_off, 5.8)
        ok(a is not None and b is not None, "REAL frames of the grid stage on the style's own stage and with own_stage off")
        if a is not None and b is not None:
            qa, qb = (hue_px(f.crop((0, 0, 1920, 110)), 280, 330, 0.2, 0.15, 0.9) for f in (a, b))
            ok(qa >= 3 * max(qb, 1) and qa >= 2000, f"... above the floor's far edge (the top 110 px, past its last grid line) the "
               f"nebula's plum-magenta shows (hue 280-330): {qa} px on its own stage, {qb} px on the studio's gradient")
            a.save(os.path.join(TMP, "own_floor_end.png"))
            b.save(os.path.join(TMP, "own_floor_off_end.png"))
    finally:
        set_lock(True)
        fixture_style(GLOW_SID, GLOW_PY)
        fixture_style(BARE_SID, BARE_PY)
        with contextlib.suppress(OSError):
            os.remove(os.path.join(US, GLOW_SID, "research", "devices.json"))
        RD._STAGES.clear()


# ================================================================================================ 10.2b a dotted pipe
# (2026-11-26, the Designer + grid stage release fixes, part 7) a flow diagram joins two things with a dotted PIPE whose dots run
# along it (the tip to the code, the keys to the back room) - the Designer drew only arrows. A pipe {from, to, label} joins two
# elements by name, or two places, as an arrow does (diagram.LINKS: drawn after every other element, edge to edge, its label beside
# it): its tube drawn on, then accent2 dots flowing along it to the template's end - one fromTo of fixed values, a loop the built
# time (ctx._built_at) never waits for - the same frame at every seek
PP_ITEMS = [AR_PHONE, AR_CODE, AR_BACK, {"kind": "pipe", "from": "MESSAGES", "to": "CODE", "label": "SENDS"},
            {"kind": "pipe", "from": "MESSAGES", "to": "BACK ROOM", "label": "KEYS"}]


def pp_geo(html, k):
    """diagram element k's pipe as its page draws it -> {"edge" / "body" / "dots": each path's {"d", "a" / "b" (its ends), "stroke",
    "w", "style"}, "d", "a" / "b": its path, "tip_a" / "tip_b": its tube's ends (its round caps reach DG.PIPE_R px past its path)}
    | None"""
    import math
    out = {}
    for part, cls in (("edge", "rdz-pe"), ("body", "rdz-pt"), ("dots", "rdz-pd")):
        m = re.search(r'<path class="%s%d" d="(M([-\d.]+),([-\d.]+) L([-\d.]+),([-\d.]+))" fill="none" stroke="(#[0-9A-Fa-f]{6})" '
                      r'stroke-width="([\d.]+)" stroke-linecap="round" style="([^"]*)"' % (cls, k), html)
        if not m:
            return None
        out[part] = {"d": m[1], "a": (float(m[2]), float(m[3])), "b": (float(m[4]), float(m[5])), "stroke": m[6].upper(),
                     "w": float(m[7]), "style": m[8]}
    a, b, r = out["edge"]["a"], out["edge"]["b"], float(getattr(DG, "PIPE_R", 0))
    ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    return dict(out, d=out["edge"]["d"], a=a, b=b, tip_a=(a[0] - ux * r, a[1] - uy * r), tip_b=(b[0] + ux * r, b[1] + uy * r))


def pp_line(a, b, n=121):
    """n points along the segment a -> b (px)"""
    return [(a[0] + (b[0] - a[0]) * i / (n - 1), a[1] + (b[1] - a[1]) * i / (n - 1)) for i in range(n)]


def pp_tw(js, sel, prop):
    """a page script's tween of prop on sel (its selector's end, '.rdz-pd3') -> (from, to, start, duration, ease, immediateRender)
    | None - the first one"""
    m = re.search(r'tl\.fromTo\("[^"]*%s",\{%s:([-\d.]+)\},\{%s:([-\d.]+),duration:([\d.]+),ease:"([^"]+)"'
                  r'(,immediateRender:false)?\},([\d.]+)\);' % (re.escape(sel), prop, prop), js)
    return (float(m[1]), float(m[2]), float(m[6]), float(m[3]), m[4], not m[5]) if m else None


def sec_pipe():
    """(2026-11-26) a dotted pipe {from, to, label}: scene() takes one by names or between two places, as an arrow (a bad end
    leaves it out, said); its page draws its tube and its dots edge to edge, its label beside it; its dots start to flow when its
    tube is in and run to the template's end - a loop: ctx._built_at stays before it; REAL frames show them move, the same time
    twice the same frame"""
    if DG is None:
        ok(False, "studio/diagram.py")
        return
    pl, doc, row = DG.planner_line(f"{SID}_diagram"), DG.__doc__ or "", "\n  pipe      {from, to, label}"
    ok("pipe" in DG.KINDS and "pipe" in getattr(DG, "LINKS", ()) and "pipe" in DG.DRAW and DG.SYN.get("flow") == "pipe"
       and DG.SYN.get("tube") == "pipe", f"a kind of its own: pipe - a joining kind (LINKS: drawn after every other element), "
       f"'flow' / 'tube' read as one ({getattr(DG, 'LINKS', None)})")
    ok("pipe {{from,to,label}}" in pl and PG._braces(pl) == pl and row in doc and row in DG.schema_text(),
       "the planners are told of it (planner_line: pipe {from,to,label}, its braces doubled) and the scene's schema documents it "
       "(6: every kind)")
    sc = DG.scene([AR_PHONE, AR_CODE, {"kind": "pipe", "from": "messages", "to": 2, "label": "DATA"},
                   {"kind": "flow", "from": [0.1, 0.9], "to": [0.5, 0.9]}, {"kind": "tube", "from": "MESSAGES", "to": "NOWHERE"},
                   {"kind": "pipe", "from": [0.2, 0.2]}, {"kind": "pipe", "from": "MESSAGES", "to": "DATA"},
                   {"kind": "pipe", "from": "LOOP", "to": "CODE", "label": "LOOP"}])
    got = [(x["kind"], x.get("from_k"), x.get("to_k"), x.get("from"), x.get("to"), x.get("label")) for x in sc["items"]]
    ok(len(got) == 4 and sc["index"] == [0, 1, 2, 3]
       and got[2:] == [("pipe", 0, 1, None, None, "DATA"), ("pipe", None, None, [0.1, 0.9], [0.5, 0.9], None)],
       f"scene(): a pipe joins two elements by name (any case) or plan number as an arrow does, or runs between two places - a "
       f"'flow' is one ({got[2:]}; index {sc['index']})")
    n_ = " | ".join(sc["notes"])
    want = ["element 4: kind 'flow' drawn as 'pipe'",
            "element 5: its \"to\" names no element of the scene ('NOWHERE') - left out",
            "element 6: a pipe needs \"from\" and \"to\"",
            "element 7: its \"to\" names a pipe (element 3) - a pipe joins two elements - left out",
            "element 8: its \"from\" names the pipe itself ('LOOP') - left out"]
    miss = [w_ for w_ in want if w_ not in n_]
    ok(not miss, "... a bad end leaves it out, said: a name of nothing, no \"to\", another pipe, the pipe itself"
       + (f" - not said: {miss} ({sc['notes']})" if miss else ""))
    sh = [(w_, s["value"]) for w_, s in DG.shown({"items": [AR_PHONE, AR_CODE, {"kind": "pipe", "from": "MESSAGES", "to": "CODE",
                                                                                "label": "2 GUARDS"}]})]
    ok([x for x in sh if x[0].startswith("item 3")] == [("item 3 (pipe)", "2 GUARDS")],
       f"shown() reads a pipe's label as every label (the graphics merge's numbers check) - never the names its ends call ({sh})")
    LK, pages = DG.finish_look(WIDE), {}
    for cam in ("still", "push"):
        _, html, c = page_of(lambda c, cam=cam: DG.diagram_scene(c, 0.0, 6.0, items=PP_ITEMS, camera=cam, look=LK), 6.0)
        pages[cam] = (html, c)
        bx = {0: ar_box(html, 0), 1: ar_box(html, 1, 1), 2: ar_box(html, 2, 1)}
        geo = {3: pp_geo(html, 3), 4: pp_geo(html, 4)}
        if None in bx.values() or None in geo.values():
            ok(False, f"camera {cam}: its page holds the phone, the two cards and both pipes - each a tube and its dots "
                      f"({[k for k, g in geo.items() if g]})")
            continue
        bad = [k for k, g in geo.items()
               if not (g["edge"]["stroke"] == LK["line"].upper() and g["body"]["stroke"] == LK["panel"].upper()
                       and g["dots"]["stroke"] == LK["accent2"].upper() and g["edge"]["w"] > g["body"]["w"] > g["dots"]["w"] >= 8
                       and g["edge"]["d"] == g["body"]["d"] == g["dots"]["d"] and "stroke-dasharray:2 22" in g["dots"]["style"])]
        ok("rdz-e3 rdz-pipe" in html and "rdz-e4 rdz-pipe" in html and not bad,
           f"camera {cam}: each pipe (rdz-pipe) is a tube - a wide round stroke in the panel colour on the line colour's edge - "
           f"and its dots on it: accent2, a '2 22' dash, round caps" + (f" - not so: {bad}" if bad else ""))
        far, touch = [], []
        for k, (fk, tk) in ((3, (0, 1)), (4, (0, 2))):
            for end, own, other in (("tip_a", fk, tk), ("tip_b", tk, fk)):
                d_ = ar_off(geo[k][end], bx[own])
                if not (10 <= d_ <= 20 and ar_faces(geo[k][end], bx[own], bx[other])):
                    far.append((k, end, round(d_, 1)))
            touch += [(k, j, round(g_, 1)) for j, b in bx.items()
                      for g_ in [min(ar_off(p, b) for p in pp_line(geo[k]["a"], geo[k]["b"])) - DG.PIPE_R] if g_ < 6]
        ok(not far and not touch, f"camera {cam}: each pipe joins its two elements edge to edge - its tube's ends 10-20 px outside "
           f"their boxes, on the sides facing each other - and its tube stays 6 px or more off every element"
           + (f" - ends: {far}" if far else "") + (f" - too close: {touch}" if touch else ""))
        pills = {k: ar_pill(html, k, t_, LK) for k, t_ in ((3, "SENDS"), (4, "KEYS"))}
        near = [(k, j, round(g_, 1)) for k, pb in pills.items() if pb for j in geo
                for g_ in [min(ar_off(p, pb) for p in pp_line(geo[j]["tip_a"], geo[j]["tip_b"])) - DG.PIPE_R] if g_ < 10]
        cover = [(k, j) for k, pb in pills.items() if pb for j, b in bx.items() if hit(pb, b)]
        where = {k: [round(v) for v in pb] for k, pb in pills.items() if pb}
        ok(None not in pills.values() and not near and not cover,
           f"camera {cam}: each pipe's label pill sits beside it - 10 px or more off every pipe's tube - and off the phone and "
           f"the cards ({where})" + (f" - near a tube: {near}" if near else "") + (f" - over an element: {cover}" if cover else ""))
    html, c = pages.get("still", ("", None))
    js = "\n".join(c.js) if c is not None else ""
    fl = float(getattr(DG, "PIPE_FLOW", 0) or 0)
    rows = [(k, pp_tw(js, f".rdz-pe{k}", "strokeDashoffset"), pp_tw(js, f".rdz-pd{k}", "opacity"),
             pp_tw(js, f".rdz-pd{k}", "strokeDashoffset")) for k in (3, 4)]
    good = [k for k, tube, dots, flow in rows if tube and dots and flow and abs(flow[2] - (tube[2] + tube[3])) < 0.002
            and abs(dots[2] - flow[2]) < 0.002 and abs(flow[2] + flow[3] - 6.0) < 0.002 and flow[4] == "none" and flow[0] == 0
            and flow[1] < 0 and fl > 0 and abs(-flow[1] / flow[3] - fl) < 1.0]
    ok(good == [3, 4], f"its dots show and start to flow when its tube is in (its draw-on's end) and run linearly to the template's "
       f"end (6.0 s), {fl:g} px a second from \"from\" to \"to\" - one fromTo of fixed values "
       f"({[(k, f and (f[2], round(f[2] + f[3], 3))) for k, _t, _d, f in rows]})")
    tws = re.findall(r'tl\.fromTo\("[^"]*?(\.rdz-[\w-]+)",\{[^}]*\},\{([^}]*?),duration:([\d.]+),ease:"[^"]+"'
                     r'(?:,immediateRender:false)?\},([\d.]+)\);', js)
    ends = [float(s_) + float(d_) for sel, to, d_, s_ in tws
            if sel != ".rdz-cam" and not (sel.startswith(".rdz-pd") and "strokeDashoffset" in to)]
    flows, b_at = [f for _k, _t, _d, f in rows if f], getattr(c, "_built_at", None)
    ok(bool(flows) and bool(ends) and isinstance(b_at, float) and abs(b_at - min(5.95, max(ends))) < 0.002
       and b_at < min(f[2] + f[3] for f in flows) - 1.0,
       f"ctx._built_at stays before the flows end: when the last element's build is in - its dots shown, its label in ({b_at} s; "
       f"its last build tween ends {max(ends) if ends else None}), the flows end at {[round(f[2] + f[3], 3) for f in flows]} s")
    close = [{"kind": "card", "x": 0.3, "y": 0.5, "title": "LEFT"}, {"kind": "card", "x": 0.42, "y": 0.5, "title": "RIGHT"},
             {"kind": "pipe", "from": "LEFT", "to": "RIGHT", "label": "GO"}, {"kind": "pipe", "from": [0.5, 0.9], "to": [0.51, 0.91]}]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        _, hc, cc = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=close, times=[0.5, 1.0, 1.5, 2.0], camera="still",
                                                       look=LK), 4.0)
    used, said = getattr(cc, "_times_used", None) or {}, buf.getvalue()
    ok("rdz-pipe" not in hc and "element 3: its ends stand too close for a pipe" in said
       and "element 4: its ends stand too close for a pipe" in said and used.get("times") == [0.5, 1.0] and used.get("left") == [3, 4],
       f"two elements too close for a pipe, or two places under {getattr(DG, 'LINK_MIN', 40)} px apart: left out, said, and hf_build "
       f"is told it drew them on no word ({said.strip()[-220:]!r}; {used})")
    snapped = [AR_PHONE, AR_CODE, AR_BACK, {"kind": "pipe", "from": [0.24, 0.5], "to": [0.62, 0.32], "label": "SENDS"}]
    _, hs, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 6.0, items=snapped, camera="still", look=LK), 6.0)
    gs, gn = pp_geo(hs, 3), pp_geo(html, 3)
    ok(gs is not None and gn is not None and gs["d"] == gn["d"], f"a place end inside an element's box snaps to it, as an arrow's: "
       f"the pipe from the phone's middle to the CODE card's runs where the named one does ({gs and gs['d']} / {gn and gn['d']})")
    one = [{"kind": "pipe", "from": [0.2, 0.5], "to": [0.8, 0.5], "label": "CASH"}]
    hfr, _, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 6.0, items=one, times=[1.0], camera="still", look=LK), 6.0)
    f1, f2, f1b = snap(hfr, 5.2), snap(hfr, 5.45), snap(hfr, 5.2)
    ok(None not in (f1, f2, f1b), "REAL frames of a pipe (HyperFrames snapshot)")
    if None not in (f1, f2, f1b):
        dm, da, ds = diff(f1, f2, (400, 520, 1520, 560)), diff(f1, f2, (60, 700, 1860, 1040)), diff(f1, f1b)
        ok(dm > 2.0 and da < 0.5, f"its dots flow: two frames 0.25 s apart late in the shot (a still camera) differ along the pipe "
           f"(mean {dm:.2f} of 255) and nowhere else ({da:.3f})")
        ok(ds < 0.5, f"... the same time twice is the same frame (mean difference {ds:.3f})")
        f1.save(os.path.join(TMP, "pipe_a.png")); f2.save(os.path.join(TMP, "pipe_b.png"))


# ================================================================================================ 10.3a the push ends framed
# (2026-11-26, the Designer + grid stage release fixes, part 8) the 11-17 case - a phone on the left, two cards on the right, an
# arrow to each (10.2a's scene): the push ended where its last element's drift left it (that frame kept 66 px of margin on the
# left, 204 on the right). It ENDS framed now (diagram._cam_fit): its scale ends at what fits (1.07 at most, 0.95 at least) and its
# last drift key moves the box of all it drew to the middle of the frame under the title and holds - never past what its ground
# covers (the studio's stage reaches 90 px past the frame, the footage's dim none)
PFR_TITLE, PFR_TIMES = "THE TIP", [0.4, 1.0, 1.6, 2.2, 2.8]
PFR_AREA = (28.0, 185.3, 1892.0, 1052.0)                # (28 px in, under a one-line title: 66 + 66 * 1.05 + 14 + 8 + 28 px)
PFR_LEFT = [{"kind": "phone", "x": 0.1, "y": 0.5, "title": "MESSAGES", "rows": ["NEW TIP", "TONIGHT"]},
            {"kind": "card", "x": 0.28, "y": 0.3, "title": "CODE", "lines": ["FRONT DOOR"]}]


def pfr_push(js, eid):
    """diagram eid's push as its page script holds it -> {"end": its scale's end, "t0" / "dur": the scale tween's start and length,
    "keys": [(at, duration, x0, y0, x1, y1, immediateRender:false) of each x / y drift tween, in the script's order]} | None"""
    e = re.escape(eid)
    sm = re.search(r'tl\.fromTo\("#%s \.rdz-cam",\{scale:1\.0\},\{scale:([-\d.]+),duration:([\d.]+),ease:"none"\},([\d.]+)\);'
                   % e, js)
    ks = re.findall(r'tl\.fromTo\("#%s \.rdz-cam",\{x:([-\d.]+),y:([-\d.]+)\},\{x:([-\d.]+),y:([-\d.]+),duration:([\d.]+),'
                    r'ease:"power2\.inOut"(,immediateRender:false)?\},([\d.]+)\);' % e, js)
    if not sm or not ks:
        return None
    return {"end": float(sm[1]), "dur": float(sm[2]), "t0": float(sm[3]),
            "keys": [(float(a), float(d), float(x0), float(y0), float(x1), float(y1), bool(ir)) for x0, y0, x1, y1, d, ir, a in ks]}


def pfr_content(html, lk):
    """the 11-17 case's box of all it drew, read off its page (x0, y0, x1, y1): the phone, the two cards, each arrow (its curve, its
    head and the 10 px of its glow, as diagram.py bounds it) and each label pill where labels() put it | None"""
    import math
    bs = [ar_box(html, 0), ar_box(html, 1, 1), ar_box(html, 2, 1), ar_pill(html, 3, "SENDS", lk), ar_pill(html, 4, "KEYS", lk)]
    for k in (3, 4):
        g = ar_geo(html, k)
        if g is None:
            return None
        a = math.atan2(g["tip"][1] - g["to"][1], g["tip"][0] - g["to"][0])
        q = g["path"] + [(g["to"][0] + u * math.cos(a) - v * math.sin(a), g["to"][1] + u * math.sin(a) + v * math.cos(a))
                         for u, v in ((-22, -17), (12, 0), (-22, 17))]
        bs.append((min(p[0] for p in q) - 10, min(p[1] for p in q) - 10, max(p[0] for p in q) + 10, max(p[1] for p in q) + 10))
    if None in bs:
        return None
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))


def pfr_margins(box, area, s, x, y):
    """the margins (left, top, right, bottom px) box keeps inside area once the camera ends: scaled by s from the frame's middle,
    then moved x / y"""
    return (960 + x + s * (box[0] - 960) - area[0], 540 + y + s * (box[1] - 540) - area[1],
            area[2] - 960 - x - s * (box[2] - 960), area[3] - 540 - y - s * (box[3] - 540))


def pfr_stub(cam, anchors, ats, fit=None):
    """diagram._camera's tweens on a bare drawing (t0 0, a 6 s shot) - with no fit called as section 3 calls it"""
    d_ = DG._Draw.__new__(DG._Draw)
    d_.js, d_.t0, d_.dur, d_.q = [], 0.0, 6.0, (lambda s: s)
    if fit is None:
        DG._camera(d_, {"camera": cam}, anchors, ats)
    else:
        DG._camera(d_, {"camera": cam}, anchors, ats, fit=fit)
    return d_.js


def pfr_bare(cam, ground):
    """the drift keys of a push (pfr_push) that leave the frame bare: its ground - moving with the camera, reaching ground px past the
    frame - checked at the lowest scale while each key moves and after it -> [(at, x, y)]"""
    sat = lambda t: 1 + (cam["end"] - 1) * (t - cam["t0"]) / cam["dur"]       # noqa: E731
    out = []
    for at, d, x0, y0, x1, y1, _ir in cam["keys"]:
        s = min(sat(at), sat(at + d), cam["end"])
        if max(abs(x0), abs(x1)) > (960 + ground) * s - 960 + 0.05 or max(abs(y0), abs(y1)) > (540 + ground) * s - 540 + 0.05:
            out.append((round(at, 2), x1, y1))
    return out


def sec_push_frame():
    """(2026-11-26) the Designer's push ended where its last element's drift left it - the 11-17 frame kept 66 px of margin on the
    left and 204 on the right, and nothing kept it clear of the title: the push ENDS with every element and label inside the frame,
    under the title and centred, never past what its ground covers; still / pan / tilt and a push with no fit as before"""
    if DG is None:
        ok(False, "studio/diagram.py")
        return
    A0, LK = (28.0, 28.0, 1892.0, 1052.0), DG.finish_look(WIDE)
    pin = pfr_stub("push", [(200, 300), (1500, 800)], [1.0, 3.0])
    want = ['tl.fromTo(".rdz-cam",{scale:1.0},{scale:1.07,duration:6.000,ease:"none"},0.000);',
            'tl.fromTo(".rdz-cam",{x:0.0,y:0.0},{x:53.2,y:16.8,duration:1.100,ease:"power2.inOut"},1.000);',
            'tl.fromTo(".rdz-cam",{x:53.2,y:16.8},{x:-37.8,y:-18.2,duration:1.100,ease:"power2.inOut",immediateRender:false},3.000);']
    ok(pin == want, "a push with no fit (a direct _camera call, as section 3 makes it): today's tweens, byte for byte"
       + ("" if pin == want else f" - {pin}"))
    ar = (DG._cam_area(LK, PFR_TITLE), DG._cam_area(LK, ""), DG._cam_area(LK, "A TITLE SO VERY LONG THAT IT WRAPS ONTO TWO LINES"))
    ok(max(abs(a - b) for a, b in zip(ar[0], PFR_AREA)) < 0.01 and ar[1] == A0 and abs(ar[2][1] - 254.6) < 0.01,
       f"the area it frames in: 28 px inside the frame, under the title - one line: from 185.3 px, two: from 254.6 px "
       f"(studio/scenes.py _under_title's rule) ({[tuple(round(v, 1) for v in a) for a in ar]})")
    cases = {"fits": ((293.4, 205.2, 1440.0, 874.8), PFR_AREA, 90, 2.8 / 6.0), "wide": ((60.0, 300.0, 1860.0, 800.0), A0, 90, 0.5),
             "left": ((145.3, 205.2, 787.2, 874.8), A0, 90, 0.3), "own": ((145.3, 205.2, 787.2, 874.8), A0, None, 0.3),
             "footage": ((145.3, 205.2, 787.2, 874.8), A0, 0, 0.3), "huge": ((-300.0, 100.0, 2200.0, 1000.0), A0, 90, 0.5)}
    got = {k: DG._cam_fit(*v) for k, v in cases.items()}
    mg = {k: pfr_margins(cases[k][0], cases[k][1], *got[k][:3]) for k in cases}
    low = {k: min(got[k][0], 1 + (got[k][0] - 1) * cases[k][3]) for k in cases}     # (its lowest scale from the last key on)
    mid = {k: abs(mg[k][0] - mg[k][2]) <= 0.2 and abs(mg[k][1] - mg[k][3]) <= 0.2 for k in cases}
    ok(got["fits"][0] == 1.07 and min(mg["fits"]) >= -0.01 and mid["fits"],
       f"_cam_fit: a box that fits ends at the push's 1.07, centred in the area under the title ({got['fits'][:3]}; its margins "
       f"{[round(v, 1) for v in mg['fits']]})")
    ok(0.95 <= got["wide"][0] < 1.07 and min(mg["wide"]) >= -0.01 and mid["wide"],
       f"... one too wide for 1.07 ends at the scale it fits at, inside the area and centred ({got['wide'][:3]}; "
       f"{[round(v, 1) for v in mg['wide']]})")
    lx = (960 + 90) * low["left"] - 960
    ok(got["left"][3] is not None and got["left"][1] == got["left"][3][0] and 60 < got["left"][1] <= lx + 0.01
       and min(mg["left"]) >= -0.01,
       f"... one packed to the left moves right as far as the studio's stage (90 px past the frame) still covers the frame - "
       f"{lx:.1f} px at its lowest scale, further than the old drift's 60 - and ends inside the area ({got['left'][:3]})")
    ok(got["own"][3] is None and mid["own"] and min(mg["own"]) >= -0.01,
       f"... over the style's own stage (reach None: nothing that moves needs covering) all the way to the middle "
       f"({got['own'][:3]})")
    fx, fy = 960 * low["footage"] - 960, 540 * low["footage"] - 540
    ok(got["footage"][0] >= 1.0 and abs(got["footage"][1]) <= fx + 0.01 and abs(got["footage"][2]) <= fy + 0.01
       and min(mg["footage"]) >= -0.01,
       f"... over footage only as far as its dim (inset 0) still covers the frame - {fx:.1f} / {fy:.1f} px - and never under 1.0 "
       f"({got['footage'][:3]})")
    ok(got["huge"][0] == 0.95 and abs(got["huge"][1]) <= 1050 * 0.95 - 960 + 0.01 and abs(got["huge"][2]) <= 630 * 0.95 - 540 + 0.01,
       f"... one larger than the frame: never under 0.95, the stage still covering the frame ({got['huge'][:3]})")
    anch, fit = [(461, 540), (1190, 346), (1190, 778), (784, 453), (784, 645)], ((293.4, 205.2, 1440.0, 874.8), PFR_AREA, 90)
    same = {c: pfr_stub(c, anch, PFR_TIMES, fit) == pfr_stub(c, anch, PFR_TIMES) for c in ("still", "pan", "tilt")}
    ok(all(same.values()), f"still / pan / tilt: the same tweens with a fit as without ({same})")
    rx = re.compile(r'\{x:([-\d.]+),y:([-\d.]+)\},\{x:([-\d.]+),y:([-\d.]+),(duration:[\d.]+,ease:"power2\.inOut".*)$')
    for nm, ft in (("it fits", fit), ("too wide for 1.07", ((60.0, 300.0, 1860.0, 800.0), A0, 90))):
        a_, b_ = pfr_stub("push", anch, PFR_TIMES), pfr_stub("push", anch, PFR_TIMES, ft)
        s_, x_, y_, _l = DG._cam_fit(ft[0], ft[1], 90, 2.8 / 6.0)
        ma, mb = (rx.search(a_[-1]) if a_ else None), (rx.search(b_[-1]) if b_ else None)
        ok(len(a_) == len(b_) == 6 and a_[1:-1] == b_[1:-1] and ma is not None and mb is not None
           and b_[0] == 'tl.fromTo(".rdz-cam",{scale:1.0},{scale:%s,duration:6.000,ease:"none"},0.000);' % s_
           and ma.group(1, 2, 5) == mb.group(1, 2, 5) and (float(mb[3]), float(mb[4])) == (x_, y_),
           f"a push with a fit ({nm}): its scale runs 1.0 -> {s_} over the whole shot, every drift key before the last as "
           f"without one, the last starting where it did and moving to the framed end ({x_}, {y_}), where it holds "
           f"({b_[0][-60:]} / {b_[-1][-90:]})")
    ids = []
    hf, html, ctx = page_of(lambda c: ids.append(DG.diagram_scene(c, 0.0, 6.0, items=AR_ITEMS, title=PFR_TITLE, times=PFR_TIMES,
                                                                   look=LK)), 6.0)
    cam, cb = pfr_push("\n".join(ctx.js), ids[0]), pfr_content(html, LK)
    if cam is None or cb is None:
        ok(False, f"the 11-17 case's page holds its push and its phone, cards, arrows and pills ({cam is not None}; {cb})")
        return
    ks = cam["keys"]
    s_, x_, y_ = cam["end"], ks[-1][4], ks[-1][5]
    m = pfr_margins(cb, PFR_AREA, s_, x_, y_)
    ok(min(m) >= -1 and abs(m[0] - m[2]) <= 24 and abs(m[1] - m[3]) <= 24,
       f"the 11-17 case: its push's end scale and last key ({s_}; x {x_}, y {y_}) put the box of all it drew - the phone, the "
       f"cards, the arrows, their pills {[round(v) for v in cb]} - inside the frame under its title, left / right and top / "
       f"bottom margins within 24 px of each other ({[round(v, 1) for v in m]})")
    ats = [k[0] for k in ks]
    ok(cam["t0"] == 0.0 and cam["dur"] == 6.0 and 0.95 <= s_ <= 1.07 and len(ks) == 5 and ats == sorted(ats) and not ks[0][6]
       and all(k[6] for k in ks[1:]) and ks[-1][0] + ks[-1][1] <= 6.0 + 1e-6,
       f"... its scale runs 1.0 -> {s_} over the whole shot; its drift keys chained in time order ({ats}), each after the first "
       f"with immediateRender:false (section 3's rule); the last one ends inside the shot and holds")
    bare = pfr_bare(cam, 90)
    ok(not bare, "... the studio's stage (90 px past the frame) covers the frame at every key, at the lowest scale while it moves"
       + (f" - bare at {bare}" if bare else ""))
    for bd in ("stage", "footage"):
        i2 = []
        _, h2, c2 = page_of(lambda c, bd=bd: i2.append(DG.diagram_scene(c, 0.0, 5.0, items=PFR_LEFT, backdrop=bd, times=[0.5, 1.5],
                                                                        look=LK)), 5.0)
        p2, b2 = pfr_push("\n".join(c2.js), i2[0]), [ar_box(h2, 0), ar_box(h2, 1, 1)]
        if p2 is None or None in b2:
            ok(False, f"backdrop {bd}: the page holds its push, its phone and its card")
            continue
        bx = (min(b[0] for b in b2), min(b[1] for b in b2), max(b[2] for b in b2), max(b[3] for b in b2))
        at, _d, _x0, _y0, x1, y1, _ir = p2["keys"][-1]
        m2, sa = pfr_margins(bx, A0, p2["end"], x1, y1), 1 + (p2["end"] - 1) * (at - p2["t0"]) / p2["dur"]
        if bd == "stage":
            bare = pfr_bare(p2, 90)
            ok(min(m2) >= -1 and not bare and x1 > 60,
               f"a scene packed to the left (backdrop stage): its push moves right as far as the studio's stage still covers the "
               f"frame - x {x1}, further than the old drift's 60 px - and ends inside the frame ({[round(v) for v in m2]})"
               + (f" - bare at {bare}" if bare else ""))
        else:
            ok(min(m2) >= -1 and p2["end"] >= 1.0 and abs(x1) <= 960 * sa - 960 + 0.05 and abs(y1) <= 540 * sa - 540 + 0.05,
               f"... over footage: its end only as far as its dim (inset 0, no overscan) still covers the frame - x {x1} / y {y1} "
               f"at scale {sa:.4f}, at most {960 * sa - 960:.1f} / {540 * sa - 540:.1f} px - never under 1.0 ({p2['end']}), "
               f"inside the frame ({[round(v) for v in m2]})")
    e, ts = ids[0], [4.3, 4.9, 5.5, 5.95]
    B = boxes(hf, ts, [f"#{e} {s}" for s in (".rdz-phonebox", ".rdz-cardbox", ".rdz-pill", ".rdz-pl3", ".rdz-pl4", ".rdz-ah3",
                                               ".rdz-ah4", ".rdz-title")])
    if B is None:
        ok(False, "the 11-17 case measured in the renderer's own headless Chrome")
        return
    out, cnt, under, top = [], [], None, None
    for t in ts:
        rs = B.get(round(t, 3)) or []
        ti = next((r for r in rs if r["sel"].endswith(".rdz-title")), None)
        els = [r for r in rs if not r["sel"].endswith(".rdz-title")]
        cnt.append(len(els))
        out += [(t, r["sel"].split()[-1], [round(r[k]) for k in ("x0", "y0", "x1", "y1")]) for r in els
                if r["x0"] < -1 or r["y0"] < -1 or r["x1"] > W_ + 1 or r["y1"] > H_ + 1]
        if t == ts[-1] and ti is not None:
            top = round(ti["y1"] + 28, 1)
            under = [(r["sel"].split()[-1], [round(r[k]) for k in ("x0", "y0", "x1", "y1")]) for r in els
                     if r["x0"] < 28 - 1.5 or r["y0"] < top - 1.5 or r["x1"] > W_ - 28 + 1.5 or r["y1"] > H_ - 28 + 1.5]
    ok(cnt == [9] * len(ts) and not out, f"headless Chrome: every element and pill (the phone, the cards, the arrows, their heads, "
       f"the pills) inside 1920 x 1080 at {ts} s - from its last element + 1.1 s to its end" + (f" - out: {out[:4]}" if out else "")
       + ("" if cnt == [9] * len(ts) else f" - measured {cnt}"))
    ok(under == [], f"... and at its end 28 px inside the frame, under its title (from {top} px)"
       + (f" - {under[:4]}" if under else ""))


# ================================================================================================ 10.5b door, console, phone looks
# (2026-11-26, the Designer + grid stage release fixes, part 14) the channel's diagrams drew a door swinging open on a lit room, a game
# console with its controller and phones that showed a chat or an app's home screen - the Designer had no door and no console (one
# with words became a plain label pill) and one phone look, a list (each check failed on 72ee6b92); a phone with no "look" stays the
# base's, byte for byte (that guard holds before the fix too)
OBJ_DOOR = {"kind": "door", "x": 0.22, "y": 0.46, "h": 0.5, "label": "BACK DOOR", "at_word": "door"}
OBJ_CONSOLE = {"kind": "console", "x": 0.56, "y": 0.44, "w": 0.28, "label": "THE CONSOLE", "at_word": "console"}
OBJ_CHAT = {"kind": "phone", "x": 0.3, "y": 0.5, "title": "UNKNOWN", "look": "chat",
            "rows": ["Where is the van", "At the docks, midnight"]}
OBJ_APP = {"kind": "phone", "x": 0.7, "y": 0.5, "title": "BANK APP", "look": "app", "rows": ["TRANSFER", "SENT"]}


def obj_base():
    """studio/diagram.py as the base has it - git show <RDS_BASE, default 72ee6b92>:studio/diagram.py run into a fresh module (the
    rule 10.0 reads it by) -> (the module, '') | (None, why: no git, no such ref - never a silent pass)"""
    import types
    ref = os.environ.get("RDS_BASE") or "72ee6b92"
    try:
        r = subprocess.run(["git", "-C", ROOT, "show", f"{ref}:studio/diagram.py"], capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as e:
        return None, f"no git here ({type(e).__name__})"
    if r.returncode or not r.stdout:
        return None, f"git show {ref}:studio/diagram.py gave nothing ({r.stderr.decode('utf-8', 'replace').strip()[:120]})"
    mod = types.ModuleType("studio._diagram_base_p14")
    mod.__file__ = os.path.join(ROOT, "studio", "diagram.py")
    try:
        exec(compile(r.stdout.decode("utf-8"), mod.__file__, "exec"), mod.__dict__)
    except Exception as e:                                     # noqa: BLE001 - said, never a silent pass
        return None, f"it could not be run ({type(e).__name__}: {str(e)[:120]})"
    return mod, ""


def obj_cover(rows, y0, y1):
    """the share (0-1) of [y0, y1] that measured boxes cover together (the union of their vertical extents)"""
    tot, cur = 0.0, None
    for a, b in sorted((max(y0, r["y0"]), min(y1, r["y1"])) for r in rows if r["y1"] > y0 and r["y0"] < y1):
        if cur is not None and a <= cur[1]:
            cur[1] = max(cur[1], b)
            continue
        if cur is not None:
            tot += cur[1] - cur[0]
        cur = [a, b]
    if cur is not None:
        tot += cur[1] - cur[0]
    return tot / max(1.0, y1 - y0)


def sec_objects_b():
    """(2026-11-26) the Designer's door (it swings open on its hinge, light spills out), game console (a light strip drawn on, a
    controller in front) and the phone's looks - chat (message bubbles, one side then the other) and app (tiles above its rows); a
    phone with no look is the base's, byte for byte"""
    if DG is None or RD is None:
        ok(False, "the modules")
        return
    load()
    LK, LW = RD.look(SID), DG.finish_look(WIDE)
    ok(set(DG.KINDS) >= {"door", "console"} and all(callable(DG.DRAW.get(x)) for x in ("door", "console")),
       f"door and console are kinds the Designer draws ({', '.join(DG.KINDS)})")
    doc, pl, sch = DG.__doc__ or "", DG.planner_line(f"{SID}_diagram"), DG.schema_text()
    rows = {kd: re.search(r"^  %s +\{[^\n]*\} +\S" % kd, doc, re.M) is not None for kd in ("door", "console")}
    look_doc = re.search(r"^  phone +\{[^\n}]*\blook\}", doc, re.M) is not None
    ok(all(rows.values()) and look_doc and all(f"{kd} {{{{" in pl for kd in rows) and all(f"\n  {kd}  " in sch for kd in rows)
       and "look:list|chat|app" in pl,
       f"the docs: door and console each their own schema line in studio/diagram.py (python -m studio.reapdesign schema prints it), "
       f"the phone's line names its look (list | chat | app) and the planners' line has them all ({rows}, its look {look_doc})")
    sc = DG.scene([OBJ_DOOR, OBJ_CONSOLE, dict(OBJ_DOOR, x=0.4, open=False), OBJ_CHAT, OBJ_APP, dict(PHONE, look="list")])
    its = sc["items"]
    view = [(x["kind"], x.get("label"), x.get("open"), x.get("h"), x.get("w"), x.get("look")) for x in its]
    ok(not sc["notes"] and [x["kind"] for x in its] == ["door", "console", "door", "phone", "phone", "phone"]
       and (its[0].get("h"), its[0].get("open"), its[0].get("label"), its[2].get("open")) == (0.5, True, "BACK DOOR", False)
       and (its[1].get("w"), its[1].get("label")) == (0.28, "THE CONSOLE") and its[3].get("look") == "chat"
       and its[3].get("rows") == OBJ_CHAT["rows"] and its[4].get("look") == "app" and "look" not in its[5],
       f"scene() keeps each as written: a door (its height, open unless its open is false, its label), a console (its width, its "
       f"label), a phone's look chat / app - the look 'list' is the phone as before, no look kept ({view}; {sc['notes']})")
    syn, seen = {"doorway": "door", "front door": "door", "game console": "console", "ps5": "console", "gamepad": "console"}, {}
    for w_, want in syn.items():
        s_ = DG.scene([{"kind": w_, "x": 0.5, "y": 0.5, "label": "HERE"}])
        seen[w_] = (s_["items"][0]["kind"], " | ".join(s_["notes"]))
    ok(all(seen[w_][0] == want and f"drawn as {want!r}" in seen[w_][1] for w_, want in syn.items()),
       f"their other names: doorway / front door -> door, game console / ps5 / gamepad -> console - each said ({seen})")

    def one(it):
        s_ = DG.scene([it, {"kind": "pin", "x": 0.2, "y": 0.2, "label": "PIN"}])
        return (s_["items"][0] if s_["items"][0]["kind"] == it["kind"] else None), " | ".join(s_["notes"])
    (d1, _n1), (d2, _n2), (d3, _n3) = (one(dict(OBJ_DOOR, **x)) for x in ({"open": "closed"}, {"open": "No"}, {"h": 3}))
    (p1, m1), (p2, m2), (p3, _m3) = (one(dict(OBJ_APP, **x)) for x in (
        {"rows": ["ONE", "TWO", "THREE", "FOUR", "FIVE"]}, {"look": "Hologram"}, {"look": " CHAT "}))
    ok(d1 is not None and d1["open"] is False and d2 is not None and d2["open"] is False and d3 is not None and d3["h"] == 0.75
       and p1 is not None and p1["rows"] == ["ONE", "TWO", "THREE"] and "first 3 rows" in m1 and p2 is not None
       and "look" not in p2 and "'hologram'" in m2 and "as a list" in m2 and p3 is not None and p3.get("look") == "chat",
       f"... and what it fixes: open written as words (closed / No: shut), a height past 0.75, an app's rows past 3 (its first 3, "
       f"said), a look it does not know (the list, said), a look in capitals ({m1} / {m2})")
    bx, D_ = DG.box("push"), DG._Draw(None, "zz", LK, 0.0, 6.0, "push")
    for k_, it in enumerate(its[:2]):
        DG.DRAW[it["kind"]](D_, k_, it, 0.5 + 0.4 * k_)
    ok(sorted(k_ for k_, _b in D_.solid) == [0, 1] and [p["k"] for p in D_.pills] == [0, 1]
       and all(bx[0] - 1 <= b_[0] and bx[1] - 1 <= b_[1] and b_[2] <= bx[2] + 1 and b_[3] <= bx[3] + 1 for _k, b_ in D_.solid),
       f"each is marked for the label layer inside the push camera's box (diagram.box) and has its label pill "
       f"({[(k_, [round(v) for v in b_]) for k_, b_ in D_.solid]})")
    # (the review's part 14 NIT) a door's box - what the push frames (_cam_box), where an arrow ends - held its frame alone: its
    # light on the floor (0.26 of its height below the sill) and its sill were left out, so one with no label low in the frame,
    # under a pin near the top, ended the push some 75 px lower at 1.07 with its light past the frame (to y ~1088)
    LOW = [{"kind": "door", "x": 0.3, "y": 0.9, "h": 0.5}, {"kind": "pin", "x": 0.7, "y": 0.17}]
    DL = DG._Draw(None, "zzl", LK, 0.0, 6.0, "push")
    hl_, _al = DG._door(DL, 0, DG.scene(LOW)["items"][0], 0.4)
    sm_ = re.search(r'class="rdz-df0"[^>]*></div><div style="position:absolute;left:(-?[\d.]+)px;top:(-?[\d.]+)px;'
                    r'width:([\d.]+)px;height:([\d.]+)px', hl_)
    sv_, bb_ = ([float(v) for v in sm_.groups()] if sm_ else None), DL.boxes.get(0)
    parts = {"its frame": obj_box(hl_, "rdz-df0"), "its light on the floor": obj_box(hl_, "rdz-dw0"),
             "its sill": (sv_[0], sv_[1], sv_[0] + sv_[2], sv_[1] + sv_[3]) if sv_ else None}
    miss_ = [n_ for n_, b_ in parts.items() if b_ is None or bb_ is None or b_[0] < bb_[0] - 0.1 or b_[1] < bb_[1] - 0.1
             or b_[2] > bb_[2] + 0.1 or b_[3] > bb_[3] + 0.1]
    ok(not miss_, f"a door's box (what the push frames, where an arrow ends) holds its frame, its light on the floor, its sill "
       f"({[round(v) for v in bb_ or ()]})" + (f" - outside it: {miss_}" if miss_ else ""))
    lid = []
    _, _, cl_ = page_of(lambda c: lid.append(DG.diagram_scene(c, 0.0, 6.0, items=LOW, camera="push", times=[0.4, 1.0], look=LK)),
                        6.0)
    pl_ = pfr_push("\n".join(cl_.js), lid[0]) if lid else None
    wl_ = obj_box(obj_layer(obj_clip(cl_, lid[0]), 0), "rdz-dw0") if lid else None
    ml_ = pfr_margins(wl_, DG._cam_area(LK, ""), pl_["end"], pl_["keys"][-1][4], pl_["keys"][-1][5]) if pl_ and wl_ else None
    ok(ml_ is not None and min(ml_) >= -1, f"... so the push frames it: that door, low under a pin near the top, ends "
       f"with its light inside the frame, 28 px in (its margins {[round(v) for v in ml_ or ()]} px; the push ends at "
       f"{(pl_['end'], pl_['keys'][-1][4], pl_['keys'][-1][5]) if pl_ else None})")
    base, why = obj_base()
    ok(base is not None, "the base's studio/diagram.py from git (RDS_BASE, default 72ee6b92 - the way 10.0 reads it)"
       + (f": {why}" if why else ""))
    if base is not None:
        off, bare = [], {"kind": "phone", "x": 0.9, "y": 0.1, "rows": "NEW TIP, BANK VAN, TONIGHT"}
        for ph_ in (PHONE, PHONE2, dict(PHONE, look="list"), bare):
            sb, sn = base.scene([ph_]), DG.scene([ph_])
            Db, Dn = base._Draw(None, "zzp", LW, 1.0, 5.0, "push"), DG._Draw(None, "zzp", LW, 1.0, 5.0, "push")
            hb, ab = base._phone(Db, 0, sb["items"][0], 1.5)
            hn, an = DG._phone(Dn, 0, sn["items"][0], 1.5)
            if (sb["items"], sb["notes"], hb, ab, Db.js, Db.solid) != (sn["items"], sn["notes"], hn, an, Dn.js, Dn.solid):
                off.append((ph_.get("title") or "(no title)", first_diff(hb, hn) if hb != hn else "its scene, tweens or box"))
        ok(not off, "a phone with no look (or the look 'list') is the phone as before, byte for byte - its scene, html, tweens and box "
           "the base's" + (f" - {off[:2]}" if off else ""))
    ids = []
    corner = [dict(OBJ_DOOR, x=0.99, y=0.99), dict(OBJ_CONSOLE, x=0.01, y=0.01)]
    hf, _, ctx = page_of(lambda c: ids.extend([
        DG.diagram_scene(c, 0.0, 6.0, items=[OBJ_DOOR, OBJ_CONSOLE, dict(OBJ_DOOR, x=0.86, y=0.6, h=0.3, open=False, label="VAULT")],
                         title="THE HEIST", camera="push", times=[0.4, 0.9, 1.4], look=LK),
        DG.diagram_scene(c, 6.0, 6.0, items=corner, camera="push", times=[6.4, 6.9], look=LK)]), 12.0)
    js, (e0, e1) = "\n".join(ctx.js), ids
    mk = {i: obj_layer(obj_clip(ctx, e0), i) for i in range(3)}
    miss = [kd for i, kd in enumerate(("door", "console", "door")) if f'rdz-e{i} rdz-{kd}"' not in mk[i]]
    ok(not miss, "each is drawn on the page: its own rdz-door / rdz-console layer" + (f" - missing: {miss}" if miss else ""))
    lack = {kd: [n_ for n_, c_ in (("accent", LK["accent"]), ("second colour", LK["accent2"])) if not obj_colour(mk[i], c_)]
            for i, kd in ((0, "door"), (1, "console"))}
    lack = {kd: v for kd, v in lack.items() if v}
    ok(not miss and not lack, "each in the style's own colours: its accent and its second colour in its own markup"
       + (f" - missing: {lack}" if lack else ""))
    pan = obj_tweens(js, f"#{e0} .rdz-dp0")
    lit = [obj_at(c) for s_ in (".rdz-dl0", ".rdz-dh0", ".rdz-dw0") for c in obj_tweens(js, f"#{e0} {s_}")]
    ok(len(pan) == 1 and "{scaleX:1}" in pan[0] and "{scaleX:0.22," in pan[0] and abs((obj_at(pan[0]) or 0) - 0.9) < 1e-6
       and "transform-origin:0 50%" in mk[0] and len(lit) == 3 and None not in lit and min(lit) >= 0.9 - 1e-6,
       f"the door swings open on its word: its panel scaleX 1 -> .22 from its hinge (its left edge) at its time + 0.5 s, the light in "
       f"its gap, around it and on the floor from then on ({pan}; the light at {lit})")
    wash = obj_tweens(js, f"#{e0} .rdz-dw2")
    ok(not obj_tweens(js, f"#{e0} .rdz-dp2") and len(wash) == 1 and "{opacity:0.35," in wash[0] and "rdz-dh2" not in mk[2],
       f"open: false keeps it shut - no swing, only a line of light under it and a faint light on the floor ({wash})")
    strip, body = obj_tweens(js, f"#{e0} .rdz-xs1"), obj_tweens(js, f"#{e0} .rdz-xb1")
    ok(len(strip) == 1 and "{scaleX:0}" in strip[0] and "{scaleX:1," in strip[0] and len(body) == 1
       and (obj_at(strip[0]) or 0) > (obj_at(body[0]) or 9) and 'class="rdz-xc1 rdz-glow"' in mk[1] and DG._PAD in mk[1],
       f"the console: its light strip drawn on across its front (scaleX 0 -> 1 from its left) once its box is in, a controller's "
       f"outline in front of it in the accent glow ({strip})")
    cm = {i: obj_layer(obj_clip(ctx, e1), i) for i in range(2)}
    at = {"the door's frame": obj_box(cm[0], "rdz-df0"), "its light on the floor": obj_box(cm[0], "rdz-dw0"),
          "the console": obj_box(cm[1], "rdz-xb1"), "its controller": obj_box(cm[1], "rdz-xc1 rdz-glow")}
    bad = {n_: b_ for n_, b_ in at.items()
           if b_ is None or b_[0] < bx[0] - 1 or b_[1] < bx[1] - 1 or b_[2] > bx[2] + 1 or b_[3] > bx[3] + 1}
    ok(not bad, f"each pushed into a corner stays inside the push camera's box (diagram.box: {[round(v) for v in bx]})"
       + (f" - outside: {bad}" if bad else ""))
    ts = [4.6, 5.9, 10.6, 11.9]
    sels = ([f"#{e0} {s_}" for s_ in (".rdz-df0", ".rdz-dw0", ".rdz-dp0", ".rdz-xb1", ".rdz-xs1", ".rdz-xc1", ".rdz-df2", ".rdz-pill")]
            + [f"#{e1} {s_}" for s_ in (".rdz-df0", ".rdz-dw0", ".rdz-xb1", ".rdz-xc1", ".rdz-pill")])
    B = boxes(hf, ts, sels)
    if B is None:
        ok(False, "the door and the console measured in the renderer's own headless Chrome")
    else:
        out, n_ = [], 0
        for t in ts:
            e = e0 if t < 6.0 else e1
            for r in [x for x in (B.get(round(t, 3)) or []) if x["sel"].startswith(f"#{e} ")]:
                n_ += 1
                if not inside(r, (0, 0, W_, H_), text=False):
                    out.append((t, r["sel"].split()[-1], [round(r[x]) for x in ("x0", "y0", "x1", "y1")]))
        ok(n_ == 2 * 10 + 2 * 6 and not out, f"under the push camera the doors (frame, panel, light on the floor), the console (box, "
           f"strip, controller) and every label pill stay inside the 1920x1080 frame - each also pushed into a corner ({n_} boxes "
           f"at {ts})" + (f" - out: {out[:4]}" if out else ""))
    pids = []
    hf2, _, ctx2 = page_of(lambda c: pids.extend([
        DG.diagram_scene(c, 0.0, 4.0, items=[OBJ_CHAT], camera="still", look=LW),
        DG.diagram_scene(c, 4.0, 4.0, items=[dict(PHONE2, look="chat")], camera="still", look=LW),
        DG.diagram_scene(c, 8.0, 4.0, items=[OBJ_APP], camera="still", look=LW)]), 12.0)
    sides = re.findall(r'class="rdz-bub rdz-txt rdz-mb0_\d+" style="align-self:flex-(start|end)', obj_clip(ctx2, pids[1]))
    ap, ring = obj_clip(ctx2, pids[2]), obj_tweens("\n".join(ctx2.js), f"#{pids[2]} .rdz-ap0")
    e3 = DG.scene([dict(OBJ_APP, rows=["ONE", "TWO", "THREE"])])["items"][0]
    h3, _a3 = DG._phone(DG._Draw(None, "zz3", LW, 0.0, 4.0, "still"), 0, e3, 0.4)
    nt, nt3 = ap.count('class="rdz-tile '), h3.count('class="rdz-tile ')
    ok(sides == ["start", "end", "start", "end", "start"] and nt == 9 and ap.count('<svg viewBox="0 0 100 100"') == 9
       and len(ring) == 3 and "immediateRender" not in ring[0] and all("immediateRender:false" in c for c in ring[1:])
       and 'class="rdz-ab0"' in ap and nt3 == 6 and h3.count('class="row rdz-txt rdz-ar0_') == 3,
       f"the looks on the page: chat - its rows as message bubbles, one side then the other ({sides}); app - 3 rows of 3 rounded "
       f"tiles with a glyph each over 2 rows ({nt}; 2 rows of them over 3 rows: {nt3}), the first one pulsing twice with a dot on "
       f"it, every later tween on its ring immediateRender:false ({len(ring)} tweens)")
    B2 = boxes(hf2, [3.9, 7.9, 11.9], [f"#{e} {s_}" for e in pids for s_ in (".rdz-phonebox", ".rdz-phonebox .bar", ".rdz-bub",
                                                                               ".rdz-typing", ".rdz-tile", ".rdz-phonebox .row")])
    if B2 is None:
        ok(False, "the phones measured in the renderer's own headless Chrome")
    else:
        got = {}
        for e, t in zip(pids, (3.9, 7.9, 11.9)):
            rs = [r for r in B2.get(round(t, 3)) or [] if r["sel"].startswith(f"#{e} ")]
            box_ = next((r for r in rs if r["sel"].endswith(" .rdz-phonebox")), None)
            bar = next((r for r in rs if r["sel"].endswith(" .bar")), None)
            got[e] = {"scr": (box_["x0"], bar["y1"], box_["x1"], box_["y1"]) if box_ and bar else None,
                      "bub": [r for r in rs if r["sel"].endswith((" .rdz-bub", " .rdz-typing"))],
                      "tile": [r for r in rs if r["sel"].endswith(" .rdz-tile")],
                      "row": [r for r in rs if r["sel"].endswith(" .row")]}
        sides_, laps, outs, cov = {}, [], [], {}
        for e, nb in ((pids[0], 3), (pids[1], 5)):
            g = got[e]
            if g["scr"] is None or len(g["bub"]) != nb:
                outs.append((e, f"{len(g['bub'])} bubbles measured"))
                continue
            scr = g["scr"]
            sides_[e] = ["l" if b["x0"] - scr[0] < scr[2] - b["x1"] else "r" for b in g["bub"]]
            laps += [(a["text"][:20], b["text"][:20]) for a, b in zip(g["bub"], g["bub"][1:]) if a["y1"] > b["y0"] + 0.5]
            outs += [(b["text"][:20], [round(b[x]) for x in ("x0", "y0", "x1", "y1")]) for b in g["bub"]
                     if not inside(b, scr, text=False) or not inside(b, (b["x0"], b["y0"], b["x1"], b["y1"]))]
            cov[e] = obj_cover(g["bub"], scr[1], scr[3])
        ok(len(sides_) == 2 and all(v == ["l" if i % 2 == 0 else "r" for i in range(len(v))] for v in sides_.values()),
           f"chat (headless Chrome): the bubbles alternate sides - its first on the left, then one side, then the other, a typing "
           f"bubble after fewer than 3 on the next side ({list(sides_.values())})")
        ok(len(sides_) == 2 and not laps, "... none prints over the next" + (f" - {laps[:3]}" if laps else ""))
        ok(len(sides_) == 2 and not outs, "... every bubble inside the screen under its title bar, its words inside it"
           + (f" - {outs[:3]}" if outs else ""))
        f2, f5 = ((got[e]["bub"] or [{}])[0].get("fs") or 0 for e in pids[:2])
        ok(f2 >= f5 + 6 and cov.get(pids[0], 0) >= 0.34, f"... larger when there are few: 2 rows in {f2:.0f} px, 5 in {f5:.0f} px - "
           f"its screen never two-thirds empty ({cov.get(pids[0], 0):.0%} of it under its bar)")
        g = got[pids[2]]
        cv = obj_cover(g["tile"] + g["row"], g["scr"][1], g["scr"][3]) if g["scr"] else 0.0
        inn = bool(g["scr"]) and all(inside(r, g["scr"], text=False) for r in g["tile"] + g["row"])
        ok(len(g["tile"]) == 9 and len(g["row"]) == 2 and cv >= 0.55 and inn,
           f"app (headless Chrome): its tiles and its 2 rows cover {cv:.0%} of the screen's height under its bar (55 % or more - "
           f"never two-thirds empty), all inside it ({len(g['tile'])} tiles, {len(g['row'])} rows)")
    rid = []
    hf3, _, ctx3 = page_of(lambda c: rid.append(DG.diagram_scene(
        c, 0.0, 6.0, items=[dict(OBJ_DOOR, x=0.36), dict(OBJ_CONSOLE, x=0.74)], camera="still", times=[0.4, 0.9], look=LK)), 6.0)
    fr = obj_box(obj_layer(obj_clip(ctx3, rid[0]), 0), "rdz-df0") if rid else None
    a, b = (snap(hf3, 0.75), snap(hf3, 5.8)) if fr is not None else (None, None)
    ok(fr is not None and a is not None and b is not None, "REAL frames of the door (HyperFrames snapshot)")
    if fr is not None and a is not None and b is not None:
        m_ = (fr[2] - fr[0]) * 0.18                 # (inside its frame, its right half: where its panel was and its light is)
        reg = (round((fr[0] + fr[2]) / 2), round(fr[1] + m_ * 1.2), round(fr[2] - m_), round(fr[3] - m_))
        la, lb = (sum(ImageStat.Stat(x.crop(reg)).mean) / 3 for x in (a, b))
        ok(lb >= la + 60 and lb >= 120, f"a REAL frame: the door swings open and its doorway lights up - {la:.0f} -> {lb:.0f} "
           f"(0-255) in its right half")
        b.save(os.path.join(TMP, "door_end.png"))


# ================================================================================================ 10.6 the game map + pills off a zone
# (2026-11-26, the Designer + grid stage release fixes, part 15 - fix 6) the 11-17 re-reap: a map backdrop with no map file of the
# member's drew the studio's generic blob map - further from the GTA channel than the studio's own painted Leonida map the 11-14
# reap used - and the LAST SEEN pill sat on its search circle's edge. On a GTA style the designed diagram's wrapper now lays that
# painted map (studio/reapdesign.py game_map: no CSS filter, no credit chip), any other style keeps the drawn map; and no label pill
# sits on a zone's circle (studio/diagram.py D.rings: labels() takes no place on a ring's band, a zone's own pill keeps off it)
GM_ZONE = {"kind": "zone", "x": 0.5, "y": 0.22, "r": 0.16, "style": "ring", "label": "LAST SEEN"}
GM_PIN = {"kind": "pin", "x": 0.5, "y": 0.24, "label": "VICE BEACH PD"}
GM_BIG = {"kind": "zone", "x": 0.5, "y": 0.55, "r": 0.3, "label": "SEARCH AREA"}
GM_BAG = {"kind": "pin", "x": 0.4, "y": 0.55, "label": "BAG"}


def gm_ring_gap(b, g):
    """how far a box (x0, y0, x1, y1) keeps off a circle g = (x, y, r) px - 0 when it crosses it; else from its nearest point
    (the box outside the circle) or its farthest corner (inside it)"""
    x, y, r = g
    near = (max(b[0] - x, 0.0, x - b[2]) ** 2 + max(b[1] - y, 0.0, y - b[3]) ** 2) ** 0.5
    far = (max(abs(b[0] - x), abs(b[2] - x)) ** 2 + max(abs(b[1] - y), abs(b[3] - y)) ** 2) ** 0.5
    return max(near - r, r - far, 0.0)


def sec_game_map():
    """F6 (the 11-17 re-reap): a map backdrop with no map file of the member's drew the studio's generic blob map, and the LAST
    SEEN pill sat on its search circle's edge"""
    if RD is None or DG is None or not hasattr(RD, "game_style") or not hasattr(DG, "RING_BAND"):
        ok(False, "studio/reapdesign.py game_style + studio/diagram.py RING_BAND (the studio's painted game map without a member's "
                  "map file; label pills off a zone's circle)")
        return
    from studio import reapslots as SL
    w, lw = f"{SID}_diagram", f"{LIGHT_SID}_diagram"
    tp, sl = os.path.join(SD, "theme.py"), os.path.join(SD, "slots")
    keep = open(tp, encoding="utf-8").read()
    try:
        set_lock(False)
        open(tp, "w", encoding="utf-8").write(RD.write_block(SID, THEME0, {"picks": [{"w": w, "device": "diagram", "name": "diagram"}]}))
        fn = getattr(load(), w)
        ps = list(inspect.signature(fn).parameters)
        ok(SL.map(SID) == (None, "") and RD.game_style(SID) and "game_map" in RD._HIDDEN
           and "game_map" in inspect.signature(DG.diagram_scene).parameters
           and ps == ["ctx", "t0", "dur", "items", "title", "backdrop", "camera", "times"],
           f"the test style (niche 'GTA 6 news') is a GTA style with no map file of the member's; game_map is the wrapper's own "
           f"(_HIDDEN) - its parameters as 5 reads them ({ps})")
        hf, html, _ = page_of(lambda c: fn(c, 0.0, 4.0, items=DIA_ITEMS, backdrop="map"), 4.0)
        img = re.search(r'<img class="rdz-gmap" src="(media/[^"]+)"[^>]*>', html)
        src = os.path.join(hf, *img.group(1).split("/")) if img else ""
        ok(bool(img) and img.group(1).endswith("leonida_color_2k.jpg") and os.path.isfile(src)
           and open(src, "rb").read() == open(RD.GAME_MAP, "rb").read()
           and RD.GAME_MAP.replace("\\", "/").endswith("library/style_pack/gta_atlas/assets/leonida_color_2k.jpg"),
           f"the wrapper, a map backdrop, no map file: the studio's own painted Leonida map (the Neon Atlas pack's) copied to the "
           f"page's media ({img.group(1) if img else 'no rdz-gmap img'})")
        ok(bool(img) and "filter" not in img.group(0) and "object-fit:cover" in img.group(0)
           and re.search(r"\.rdz-gmap\{[^}]*filter", html) is None,
           f"... filling the stage (object-fit cover) with no CSS filter - Fast export bakes or refuses those "
           f"({img.group(0)[-150:] if img else ''})")
        ok("rdz-svg rdz-map" not in html and '<img class="rdz-mapimg"' not in html and "rsl-chip" not in html
           and re.search(r'class="rdz-gmap"[^>]*/><div class="rdz-tint" style="background:rgba\([^"]+"></div><div class="rdz-grid">',
                         html) is not None,
           "... no drawn rdz-map svg, no member's map, no credit chip - under the stage colour's tint and the faint grid")
        LK = RD.look(SID)
        hf_d, _, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 4.0, items=DIA_ITEMS, backdrop="map", look=LK), 4.0)
        a, b = snap(hf, 3.6), snap(hf_d, 3.6)
        ok(a is not None and b is not None, "REAL frames of the scene on the painted map and on the drawn one")
        if a is not None and b is not None:
            qa, qb = (hue_px(f, 195, 235, 0.4, 0.12, 0.9) for f in (a, b))
            ok(qa >= 6000 and qa >= 4 * max(qb, 1),
               f"... the painted map's sea shows (blue, hue 195-235): {qa} px - on the drawn plum map {qb} px")
            a.save(os.path.join(TMP, "game_map_end.png"))
        # a 'history' reap keeps the drawn map
        fixture_style(LIGHT_SID, RD.write_block(LIGHT_SID, LIGHT_PY, {"picks": [{"w": lw, "device": "diagram", "name": "diagram"}]}))
        with contextlib.redirect_stdout(io.StringIO()):
            lm = U._load(LIGHT_SID)
        M.THEMES[LIGHT_SID] = lm.THEME
        _, hl, _ = page_of(lambda c: getattr(lm, lw)(c, 0.0, 4.0, items=DIA_ITEMS, backdrop="map"), 4.0, theme=LIGHT_SID)
        ok(not RD.game_style(LIGHT_SID) and "rdz-svg rdz-map" in hl and "rdz-gmap" not in hl,
           "the light reap (niche 'history'): a map backdrop with no map file keeps the drawn map, as before")
        # a member's map file still wins: that picture + its credit chip (as 3 checks it)
        os.makedirs(sl, exist_ok=True)
        Image.new("RGB", (1600, 1000), (30, 90, 60)).save(os.path.join(sl, "member_map.jpg"), quality=90)
        json.dump({"v": 1, "slots": {"map": [{"name": "", "aka": [], "file": "member_map.jpg", "credit": "MAP: A FAN PROJECT"}]}},
                  open(os.path.join(sl, "slots.json"), "w", encoding="utf-8"))
        _, hs, _ = page_of(lambda c: fn(c, 0.0, 4.0, items=DIA_ITEMS, backdrop="map"), 4.0)
        ok(SL.map(SID)[0] is not None and "member_map" in hs and "MAP: A FAN PROJECT" in hs and '<img class="rdz-mapimg"' in hs
           and "rdz-gmap" not in hs, "a member's map file (the map slot): that picture + its credit chip, never the studio's map")
        # pills off a zone's circle - the 11-17 case: the search zone near the top (LAST SEEN), a pin inside it
        g, LKf = (GM_ZONE["x"] * 1920, GM_ZONE["y"] * 1080, GM_ZONE["r"] * 1080), DG.finish_look(LK)
        _, hp, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 5.0, items=[GM_ZONE, GM_PIN], backdrop="map", look=LK), 5.0)
        pz, pp = ar_pill(hp, 0, GM_ZONE["label"], LKf), ar_pill(hp, 1, GM_PIN["label"], LKf)
        gaps = [round(gm_ring_gap(b_, g), 1) for b_ in (pz, pp) if b_]
        ok(len(gaps) == 2 and min(gaps) >= DG.RING_BAND,
           f"the 11-17 case (a search zone near the top, LAST SEEN, a pin inside it): no label pill on its circle's edge - each "
           f"{DG.RING_BAND} px or more off it ({gaps} px; at {[round(v) for v in pz or ()]} / {[round(v) for v in pp or ()]})")
        ok(pz is not None and gm_ring_gap(pz, g) >= 22, f"... the zone's own pill keeps 22 px or more off its circle ({gaps[:1]} px)")
        _, hb, _ = page_of(lambda c: DG.diagram_scene(c, 0.0, 5.0, items=[GM_BIG, GM_BAG], look=LK), 5.0)
        g2 = (GM_BIG["x"] * 1920, GM_BIG["y"] * 1080, GM_BIG["r"] * 1080)
        bz, bp = ar_pill(hb, 0, GM_BIG["label"], LKf), ar_pill(hb, 1, GM_BAG["label"], LKf)
        ok(bz is not None and bp is not None and gm_ring_gap(bz, g2) >= 22 and gm_ring_gap(bp, g2) >= DG.RING_BAND
           and (round(bp[0]), round(bp[1])) == (round(GM_BAG["x"] * 1920 + 44), round(GM_BAG["y"] * 1080 - 96)),
           f"a big search zone: its own pill 22 px or more off its circle; a pin's label fully inside it stays at its own place "
           f"({[round(v) for v in bz or ()]} / {[round(v) for v in bp or ()]})")
    finally:
        set_lock(True)
        shutil.rmtree(sl, ignore_errors=True)
        open(tp, "w", encoding="utf-8").write(keep)
        load()
        fixture_style(LIGHT_SID, LIGHT_PY)


# ================================================================================================ 11. RI3 R2f-2: a page library
# (2026-11-26) every check here fails on the code before R2f-2 (no Ctx had a list of page libraries)
def zz_lib_ok(ctx, t0, dur, text="PRICE DROP"):
    """(this test only, on studio.motion while 10 runs) a Text FX title as a Reaper scene draws one: it asks for ks34's library
    (ctx.libs), draws the .ksfx root, queues the preset call (textfx.queue_js) and puts Fast export's marker over its IN"""
    from studio import textfx as TF
    ctx.libs.append("ks34")
    eid = ctx.uid("zzl")
    ctx.clip(TF.split_html(text, eid=eid + "t"), t0, dur, 14, eid=eid)
    ctx.js.append(TF.queue_js(eid + "t", "ks34", t0 + 0.1, 2.0, {}))
    ctx.js.append(TF.marker_js(t0 + 0.1, 0.9 + TF.MARK_PAD))


def zz_lib_bad(ctx, t0, dur, text="PRICE DROP"):
    """(this test only) asks for ks34's library and draws its title as zz_lib_ok does - then fails"""
    zz_lib_ok(ctx, t0, dur, text)
    raise ValueError("zz_lib_bad: a made-up failure after its library was asked for")


def sec_lib():
    """a template asks for a page library (ctx.libs: a list only hf_build's own Ctx has - a Reaper scene's Text FX title appends its
    preset): its page gets ONE <script data-lib> (textfx.page_lib: the presets, ksfxPlay / ksfxReady, the font hook) right before the
    timeline script and the presets' CSS in its head - never in the timeline code Fast export reads; a template that fails takes its
    library back with what it drew; none asked for = no library (2's golden page: byte for byte)"""
    from studio import textfx as TF
    from studio import fastx as FX
    if not ok(all(callable(getattr(HB, n, None)) for n in ("_lib_ids", "_lib_css", "_lib_script"))
              and callable(getattr(TF, "page_lib", None)) and "ks34" in TF.PRESETS,
              "hf_build's page library helpers (_lib_ids / _lib_css / _lib_script), textfx's page_lib and its ks34"):
        return

    class Libs:                                                # (a Ctx as its templates leave it)
        def __init__(self, libs):
            self.libs = libs
    plain = M.Ctx(tempfile.mkdtemp(prefix="lib_", dir=TMP), theme=SID)
    got = HB._lib_ids(Libs(["ks39", "ks34", "ks34", "KS34", "ks99", 34, None, ["ks34"]]))
    ok(got == sorted({"ks34", "ks39"} & set(TF.PRESETS)) and HB._lib_ids(Libs([])) == [] and HB._lib_ids(Libs("ks34")) == []
       and HB._lib_ids(None) == [] and not hasattr(plain, "libs") and HB._lib_ids(plain) == [],
       f"the presets a page loads: those textfx has, sorted, each once - never an unknown or misspelt id or a non-string; a plain "
       f"motion.Ctx has no list (a preview, the QA: no library) ({got})")
    ok(HB._lib_css([]) == "" and HB._lib_script([]) == "" and HB._lib_css(["ks34"]) == TF.css("ksfx")
       and HB._lib_script(["ks34"]) == "<script data-lib>\n" + TF.page_lib(["ks34"]) + "\n</script>\n",
       "no library: no CSS, no script; ks34: textfx's .ksfx CSS and ONE <script data-lib> holding textfx.page_lib(['ks34'])")
    was, buf = TF.PAGE_HOOK, io.StringIO()
    try:
        TF.PAGE_HOOK = was + "/* </script> */"
        with contextlib.redirect_stdout(buf):
            left = HB._lib_script(["ks34"])
    finally:
        TF.PAGE_HOOK = was
    ok(left == "" and "WARNING" in buf.getvalue() and "ValueError" in buf.getvalue(),
       f"a library textfx refuses (one that would end its script) is left out, said - never a failed part "
       f"({buf.getvalue().strip()[:150]!r})")
    probe = ("import sys\nfrom studio import hf_build as HB\nclass C:\n    libs = []\n"
             "print(HB._lib_ids(C()), HB._lib_ids(None), repr(HB._lib_css([]) + HB._lib_script([])), "
             "'studio.textfx' in sys.modules)")
    p = subprocess.run([sys.executable, "-B", "-c", probe], cwd=ROOT, capture_output=True, text=True, errors="replace", timeout=120,
                       env=dict(os.environ, YTA_NETPROXY_ENV=ENV0, PYTHONIOENCODING="utf-8"))
    last = (p.stdout.strip().splitlines() or [""])[-1]
    ok(p.returncode == 0 and last == "[] [] '' False", f"none asked for: no library, and studio.textfx is never imported (a fresh "
       f"process: {last!r}" + ("" if p.returncode == 0 else f" - exit {p.returncode}: {p.stderr[-200:]!r}") + ")")
    # two REAL builds: two titles that ask for ks34 (one library), and a template that asks for it, draws its title and fails
    load()
    M.zz_lib_ok, M.zz_lib_bad = zz_lib_ok, zz_lib_bad
    try:
        words = words_for(7.2, [("price", 1.0), ("high", 4.8)])
        t1 = {"type": "zz_lib_ok", "text": "PRICE DROP", "at_word": "price"}
        t2 = {"type": "zz_lib_ok", "text": "NEW HIGH", "at_word": "high"}
        project("_rds_lib", PLAN, [{"id": 1, "start": 0.0, "template": t1}, {"id": 2, "start": 4.0, "template": t2}], words, 7.2)
        page, log = build("_rds_lib")
        project("_rds_libx", PLAN, [{"id": 1, "start": 0.0, "template": dict(t1, type="zz_lib_bad")}, {"id": 2, "start": 4.0}],
                words, 7.2)
        page2, log2 = build("_rds_libx")
    finally:
        for n in ("zz_lib_ok", "zz_lib_bad"):
            if hasattr(M, n):
                delattr(M, n)
    lib, reg = TF.page_lib(["ks34"]), 'window.__timelines["main"] = tl;'
    m = re.search(r"\n</div>\n<script data-lib>\n(.*?)\n</script>\n<script>\n"
                  r"window\.__timelines = window\.__timelines \|\| \{\};\n", page, re.S)
    inlib = m.group(1) if m else ""
    ok(page.count("<script data-lib>") == 1 and inlib == lib and "zz_lib_ok skipped" not in log,
       "a page whose two titles ask for ks34: ONE <script data-lib> - textfx.page_lib(['ks34']) byte for byte - after its root, "
       "directly before the timeline <script>")
    st = re.search(r"<style>(.*?)</style></head>", page, re.S)
    ok(st is not None and st.group(1).endswith(TF.css("ksfx")) and page.count(TF.css("ksfx")) == 1,
       "... the presets' CSS (textfx.css: the .ksfx lines / words / letters) in its head, once, last in its <style>")
    ok(page.count("function ks_34") == 1 and "function ks_34" in inlib and page.count("function ksfxPlay") == 1
       and page.count("function ksfxReady") == 1 and page.count(reg) == 1 and reg not in inlib,
       "... ks34's code once (ksfxPlay / ksfxReady too), only inside the data-lib; the timeline registers on its own line as written "
       "(the line Fast export swaps for its reel map)")
    bare = "\n".join(re.findall(r"<script>(.*?)</script>", page, re.S))
    calls = FX._tl_calls(bare)
    mark = [c for c in calls if c[1] is None]
    ok(calls and all(c[4] for c in calls) and len(mark) == 2 and "ks_34" not in bare
       and bare.count("(window.__rsTfx=window.__rsTfx||[]).push(function(){ksfxPlay(tl, ") == 2,
       f"... Fast export's read (fastx._tl_calls over its bare <script>s): every call readable ({sum(not c[4] for c in calls)} of "
       f"{len(calls)} not), both titles' markers ({[(round(c[2], 3), round(c[3], 3)) for c in mark]}) and queued preset calls kept - "
       f"the library never read")
    hd = os.path.join(ROOT, "projects", "_rds_lib")
    part = FX.PartInfo.__new__(FX.PartInfo)
    part.slug, part.k, part.dir, part.hf, part.dur, part.nf = "_rds_lib", 1, hd, os.path.join(hd, "hf"), 7.6, FX.nframes(7.6)
    part.plan = json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8"))
    A = FX.analyse(part)
    runs = [(s["f0"], s["f1"]) for s in A["segs"] if s["kind"] == "run"]
    ok(A["why_identity"] is None and not A["identity"] and A["holds"]
       and all(any(a <= FX.first_frame(c[2]) < b for a, b in runs) for c in mark),
       f"... Fast export's analysis of the page: every call read, still stretches held ({len(A['holds'])}), no identity, both markers' "
       f"frames captured ({A['why_identity']!r})")
    wl = next((l.strip() for l in log2.splitlines() if "zz_lib_bad skipped" in l), "")
    ok("data-lib" not in page2 and "ksfx" not in page2 and "__rsTfx" not in page2,
       "a template that asked for the library, drew its title and then failed takes all of it back: no data-lib, no .ksfx CSS or "
       "markup, no queued call")
    ok("WARNING shot 1: zz_lib_bad skipped - ValueError: zz_lib_bad:" in wl and wl.endswith("(it stays its own footage)"),
       f"... its WARNING line ({wl[:170]!r})")
    ok('<video id="s1" class="clip media"' in page2 and 'src="media/s1.mp4"' in page2
       and os.path.isfile(os.path.join(ROOT, "projects", "_rds_libx", "hf", "media", "s1.mp4")),
       "... and its shot keeps its own footage")


# ================================================================================================ run
if __name__ == "__main__":
    t_start = time.time()
    PICK = [a for a in sys.argv[1:] if re.fullmatch(r"\d+(?:\.\d+)?", a)]       # (e.g. `7` or `7.4`: only those sections + the fixture)
    RUN = [("1. the switch", sec_switch), ("2. switch off = byte for byte (golden copies from 8498f6c)", sec_off)]
    if not WRITE:
        RUN += [("3. the Diagram Designer", sec_diagram), ("4. the 3D grid stage", sec_stage),
                ("5. wired into a reaped style (switch on)", sec_wired), ("6. the docs", sec_docs),
                ("7.1 review: the switch on keeps borrow --find's sheet its last line", sec_r1_find),
                ("7.2 review: a locked borrow --find imports nothing of phase 3 but the switch", sec_r2_imports),
                ("7.3 review: a scene that leaves an item out keeps the others on their words", sec_r3_times),
                ("7.4 review: the phone fits its title and rows in a wide reaped face", sec_r4_phone),
                ("7.5 review: labels cut at a word, pills / stats / gauges kept in the frame, a pin's label off its pin", sec_r5_labels),
                ("7.6 review: the ground in the style's own plum stage + its accent's tint, never its peach", sec_r6_stage),
                ("7.7 review: a light reaped style draws light; its own second colour kept", sec_r7_light),
                ("8.1 review: a designed device's numbers are said in its shot (the graphics merge reads its items)", sec_r8_numbers),
                ("8.2 review: the 3D stage paints its floor's rings / routes before what stands on it", sec_r8_stage_order),
                ("8.3 review: a chart's values in the video's own language", sec_r8_chart_lang),
                ("8.4 review: add keeps a TEXT one-off's sighting (or says it named none)", sec_r8_oneoff),
                ("8.5 review: a string where a list goes is never split into letters", sec_r8_lists),
                ("8.6 review: label pills on one top layer, off the other elements", sec_r8_label_layer),
                ("9. final check: a gauge's reading / a chart's title is never its label too", sec_final_labels),
                ("10.0 guard: the scenes' drawing byte for byte as on the base", sec_guard_scenes),
                ("10.1a the style's own stage: a designed diagram stands on its glow and star dust", sec_own_stage),
                ("10.1b the style's own stage: the 3D grid stage's floor stands on it", sec_own_floor),
                ("10.2a arrows: joined by name, edge to edge, the label beside the line", sec_arrows),
                ("10.2b pipe: a dotted pipe, its dots flowing along it to the template's end", sec_pipe),
                ("10.3a the push camera ends with every element and label framed and centred", sec_push_frame),
                ("10.3b release fix 3 (b): every grid-stage camera ends with everything in frame, centred", sec_stage_framing),
                ("10.4a release fix 4 (a): grid-stage pins and labels never over a building", sec_stage_clear),
                ("10.4b release fix 4 (b): grid-stage buildings with lit windows, a flat front view of a street", sec_stage_windows),
                ("10.4c release fix 4 (c): the grid stage draws the car / tape / street light a label names", sec_stage_things),
                ("10.5a the Designer's drawn objects: a keypad, a sticky note, a warning sign", sec_objects_a),
                ("10.5b the Designer's door, game console and the phone's chat / app looks", sec_objects_b),
                ("10.6 map: the studio's painted game map without a member's file; pills off a zone's circle", sec_game_map),
                ("10.7a built: a designed template says when its last element is in", sec_built),
                ("10.7b compare timing: 'ours' only after the last element is in", sec_compare_built),
                ("11. RI3 R2f-2: one page library before the timeline script, rolled back with its template", sec_lib)]
    try:
        for title, fn in RUN:
            if not PICK or any(title.startswith(a + ".") or title.startswith(a + " ") for a in PICK):
                section(title, fn)
    finally:
        set_lock(True)
        if not KEEP:
            for d in MADE:
                shutil.rmtree(d, ignore_errors=True)
            shutil.rmtree(TMP, ignore_errors=True)
        else:
            print(f"kept: {TMP} + {', '.join(MADE)}")
    print(f"({time.time() - t_start:.0f} s)")
    if FAILED:
        print(f"FAILED: {len(FAILED)} of {N[0]}")
        for f in FAILED:
            print("  - " + f)
        sys.exit(1)
    print(f"ALL OK ({N[0]} checks)")
