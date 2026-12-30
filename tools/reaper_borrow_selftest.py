"""Video Reaper BORROW + MEMBER SLOTS (2026-11-15, the reaper style-match investigation's B4 + B8): a reaped style reuses the studio's
own templates - a catalog / style-pack / GTA-pack / studio/motion*.py template - RECOLOURED to its palette and fonts through the
Animation Builder's runtime (studio/animbuilder_rt.py), and declares SLOTS the member fills with their own files (a game / brand logo,
a person's photo, a map picture with its credit chip). Why: two members' reaps of a GTA 6 channel rebuilt nothing the studio already
draws (the Neon Atlas map, the zoom on a detail, the gauge, the phone, the wanted HUD were all in library/style_pack) and typeset every
logo / photo / map because nothing could take the member's own files.

  .venv\\Scripts\\python.exe tools\\reaper_borrow_selftest.py     -> "ALL OK (N checks)" or "FAILED: x of N" + every failed check

Runs in a temp user_styles folder (studio.user_styles.DIR) and a temp Animation Builder folder (YTA_ANIMBUILDER_DIR: posters, stock);
the style, its words and its reference video are MADE UP (zz_borrow_test, an ffmpeg mandelbrot); the real user_styles/ listing is
compared before / after. No network: the frames are HyperFrames snapshots with GSAP from library/vendor (`--describe false`).
 1. find: `python -m app.reaper borrow <id> --find "<what>"` ranks the catalog / pack / studio/motion*.py templates - "map with pins",
    "zoom on a detail", "gauge" find the right ones first, each with a preview frame; never the style's own or a builder style's
 2. add: `borrow <id> <key> --as <id>_<what>` writes theme.py's BORROWED block (the wrapper, TEMPLATES, STYLE's planner line) and the
    devices.json device ("borrowed": "<key>"; a one-off of that name becomes it, its sighting kept); a wrong name / key is refused
    and theme.py stays as it was; a bare template name finds its key (several looks of it: refused, their keys listed); `--list`,
    `--drop`; the wrapper is never an animation of its own in the Animation Builder's index
 3. colours + fonts: the borrowed CSS / HTML in this style's palette and fonts (the source's accent and faces gone); REAL frames: the
    borrowed gauge shows this style's colours, the source's own render its own
 4. check / done: a borrowed template is a device like any other - check passes the theme, precision asks for its sightings, its
    compare and its MATCH / AUDIT line and then accepts it; a device "borrowed" naming another key (its bare name is fine) and a
    borrowed source that is gone are said
 5. slots: SLOTS + the borrowed map's map_img; `slots <id>`; a logo / photo slot file replaces the typeset fallback, its absence
    keeps it; a map slot replaces the atlas map and adds its credit chip; --clear; an undeclared slot is refused
 5b. a real plan through hf_build (the renderer of every video): the borrowed gauge + map zoom on a video's page, the style's CSS and
    the borrowed sheets in its colours (never the sources' originals), the member's map + its chip
 6. nothing from the reference: a slot refuses the studied video, a file of the style's study, a frame of the studied video (the
    frame check) and a non-picture; borrow copies nothing of the reference; the block names no path into it
 7. the docs: the video-reaper skill, app.reaper's docstring and the protocol `show` prints
 8-11 (2026-11-15 review; every check fails on af9aab9): borrow refuses a built-in pack style, a theme.py found outside
    user_styles/<id> and an installed add-on (their files ship with every update: a member's edit stops git pull) and says where
    the template can go instead ("8 also" below); slot names in any script (Arabic, Cyrillic, Japanese) each keep their own file
    and are found by their name, the unnamed file stays, a --clear of a name never filled removes nothing, a name with no letter is refused; the slot guard
    refuses a file of ANOTHER reap's study and of a preview's build (projects/_reapprev_*), says a crop cannot be checked (never
    "not from the studied video") and prints no export lines; a shared add-on leaves out a preview that shows the member's slot
    files (research/preview_src.json records what the preview drew), the export + the scan say `preview --no-slots`, and a preview
    made with --no-slots draws the fallback and ships
 12-14 (2026-11-15 review 2; they fail on 3393dd8): `slot` / `slots` / `slot --clear` / `borrow --name` run as a real child process
    whose output is a cp1252 pipe (Windows, the way a member's Claude runs them): a name in Cyrillic, Polish, Greek, Arabic or
    Japanese is printed and nothing crashes after the fill, an emoji-only name is refused cleanly; a slot file's name (the person /
    brand it shows) never reaches the shared manifest, the scan or the GitHub issue - only the member's own console names them; a
    style with slot files whose demo clip was cut from the studied video: the export says both reasons at once (its demo clips and
    the render itself frame-checked although the preview stays home anyway), and every next step it gives says `preview <id>
    --no-slots` (the export, the scan, the stale-preview stop, a demo clip that cannot be checked) - the preview that advice
    leads to ships. 8 also: borrow's refusal for a built-in pack / a theme.py found elsewhere points to the
    Animation Builder (a style of the member's own from the pack's animations + that one) or to one of their own reaped styles;
    from-style only as the NICHE MATCH reap it is, never "a copy"
 2026-11-15 review 3 (they fail on d983454): 8: the `animbuilder list` the refusal names, run as written, lists every key of the pack
    with and without My animations (--all); a pack the Animation Builder knows no animation of gets `animbuilder index` first, a
    hidden pack the save of that one alone (no list / index / from-style step that cannot work there); 13: a preview made before
    its record noted the slot files - the export's and the scan's next step is exactly `preview <id> --no-slots`, never "that
    footage belongs to its creator ... demo_src/ ... keep=preview"; 14: the same with a demo clip that cannot be read - "make the
    preview again (--no-slots)"; 15: the scan reads the manifest's reasons one by one, never its text split at "; "
  .venv\\Scripts\\python.exe tools\\reaper_borrow_selftest.py 12 14   -> only those sections (+ the fixture): a quick look at a case"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import colorsys, contextlib, glob, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="reaper_borrow_")
os.environ["YTA_ANIMBUILDER_DIR"] = os.path.join(TMP, "ab")
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ.pop("YTA_AB_NOSCOPE", None)
REAL_US = os.path.join(ROOT, "user_styles")
try:                                                        # (a check's line may hold '≈' / '·': never a cp1252 crash of the print)
    sys.stdout.reconfigure(errors="backslashreplace")
except (AttributeError, ValueError):
    pass


def _listing():
    out = []
    if os.path.isdir(REAL_US):
        for d in sorted(os.listdir(REAL_US)):
            row = [d]
            for f in ("theme.py", "request.json", os.path.join("research", "devices.json")):
                p = os.path.join(REAL_US, d, f)
                row.append((os.path.getsize(p), round(os.path.getmtime(p), 3)) if os.path.isfile(p) else None)
            out.append(tuple(row))
    return out


BEFORE = _listing()
N, FAILED = [0], []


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
    except Exception as e:                                  # noqa: BLE001 - the old code: every check of the section fails, said once
        ok(False, f"{title.split(' ', 1)[-1][:60]}: stopped - {type(e).__name__}: {str(e)[:300]}")
        traceback.print_exc(limit=3)


from studio import user_styles as U                                    # noqa: E402
U.DIR = os.path.join(TMP, "user_styles")
from app import reaper as R                                             # noqa: E402

try:
    from studio import reapborrow as RB                                 # the new modules (absent on the old code)
except Exception:                                                       # noqa: BLE001
    RB = None
try:
    from studio import reapslots as SL
except Exception:                                                       # noqa: BLE001
    SL = None

SID = "zz_borrow_test"
SD = os.path.join(U.DIR, SID)
MEMBER = os.path.join(TMP, "member")                       # the member's own files (outside the style folder)
CYAN, VIOLET, ICE, NIGHT = "#19D3F5", "#8A5CFF", "#F4F6F8", "#061018"


def run(*a):
    out = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out):
        try:
            R.main(list(a))
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
        except Exception as e:                              # noqa: BLE001 - an unknown command on the old code, a crash
            code = 99
            print(f"{type(e).__name__}: {e}")
    return code, out.getvalue()


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


THEME_PY = '''"""Borrow Test - a made-up Video Reaper style (tools/reaper_borrow_selftest.py, a temp folder only)."""
import html
import os

ID = "zz_borrow_test"
HERE = os.path.dirname(os.path.abspath(__file__))
CYAN, VIOLET, ICE, NIGHT = "#19D3F5", "#8A5CFF", "#F4F6F8", "#061018"
ACCENT = CYAN
E = lambda s: html.escape(str(s), quote=True)
SLOTS = {"logo": {"kind": "logo", "what": "the game / brand logo over each side of the versus card (one per name)"},
         "photo": {"kind": "photo", "what": "the person's photo on the name card (one per name)"}}


def _m():
    from studio import motion as M
    return M


def _sl():
    from studio import reapslots as SL
    return SL


def zz_borrow_test_title(ctx, t0, dur, text):
    """the big cyan title"""
    eid = ctx.clip(f'<div class="zzb-title">{E(text)}</div>', t0, dur, 14)
    ctx.js.append(f'tl.fromTo("#{eid}",{{opacity:0}},{{opacity:1,duration:0.2}},{t0:.3f});')


def zz_borrow_test_vs(ctx, t0, dur, label_a, label_b):
    """two games side by side: each one's logo (the member's "logo" slot file for that name), else its name in the display type"""
    SL = _sl()
    side = lambda lab: SL.logo(ctx, ID, lab, cls="zzb-logo") or f'<span class="zzb-word">{E(lab)}</span>'
    eid = ctx.clip(f'<div class="zzb-vs"><div class="a">{side(label_a)}</div><b>VS</b><div class="b">{side(label_b)}</div></div>',
                   t0, dur, 12)
    ctx.js.append(f'tl.fromTo("#{eid} .zzb-vs",{{opacity:0}},{{opacity:1,duration:0.2}},{t0:.3f});')


def zz_borrow_test_name(ctx, t0, dur, name, role=""):
    """a person's name card: their photo (the member's "photo" slot file for that name), else their initials on a violet tile"""
    SL = _sl()
    ini = "".join(w[0] for w in str(name).split()[:2]).upper()
    pic = SL.photo(ctx, ID, name, cls="zzb-ph") or f'<i class="zzb-ini">{E(ini)}</i>'
    ctx.clip(f'<div class="zzb-name">{pic}<span>{E(name)}</span><em>{E(role)}</em></div>', t0, dur, 13)


TEMPLATES = [zz_borrow_test_title, zz_borrow_test_vs, zz_borrow_test_name]
CSS = """
.zzb-title{position:absolute;left:0;width:1920px;top:430px;text-align:center;font-family:'Mont';font-weight:900;font-size:120px;color:#19D3F5}
.zzb-vs{position:absolute;inset:0;background:#061018;display:flex;align-items:center;justify-content:space-around;color:#F4F6F8}
.zzb-word{font-family:'Mont';font-weight:900;font-size:96px;color:#19D3F5;text-shadow:0 0 30px #8A5CFF}
.zzb-vs b{font-family:'Mont';font-weight:800;font-size:60px;color:#8A5CFF}
.zzb-logo{width:420px;height:240px;object-fit:contain}
.zzb-name{position:absolute;left:80px;bottom:90px;display:flex;gap:20px;align-items:center;background:#061018;border:3px solid #19D3F5;
  border-radius:18px;padding:16px 28px;color:#F4F6F8;font-family:'Mont';font-weight:700;font-size:40px}
.zzb-name em{font-style:normal;font-size:24px;color:#8A5CFF}
.zzb-ini,.zzb-ph{width:110px;height:110px;border-radius:14px;background:#8A5CFF;display:grid;place-items:center;font-style:normal;object-fit:cover}
.zzb-tag{color:#19D3F5;border:2px solid #19D3F5}.zzb-tag2{color:#8A5CFF;border:2px solid #8A5CFF}.zzb-glow{box-shadow:0 0 24px #19D3F5}
"""
THEME = {"accent": ACCENT, "background": NIGHT, "hl_h": "100%", "faces": [], "css": CSS}
STYLE = {"name": "Borrow Test", "niche": "GTA 6 news", "tagline": "a made-up test style", "description": "cyan titles on a night stage",
         "templates": ["Title", "Versus", "Name card"], "formats": ["long"], "plan": {"cuts_only": True}, "shot_len": "3-5",
         "planner": """STYLE: Borrow Test
- Templates:
  {{"type":"zz_borrow_test_title","text":"<2-4 words>"}} a new section
  {{"type":"zz_borrow_test_vs","label_a":"<game>","label_b":"<game>"}} two games compared
  {{"type":"zz_borrow_test_name","name":"<person>","role":"<their job>"}} a person named
"""}


def demo(hf):
    import shutil
    M = _m()
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(hf)
    ctx = M.Ctx(hf, theme=ID)
    zz_borrow_test_title(ctx, 0.0, 2.0, "BORROW TEST")
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 2.0))
'''

# ------------------------------------------------------------------------------------------------ the fixture
os.makedirs(os.path.join(SD, "ref"), exist_ok=True)
os.makedirs(os.path.join(SD, "research"), exist_ok=True)
os.makedirs(MEMBER, exist_ok=True)
REF = os.path.join(SD, "ref", "ref.mp4")
ff("-f", "lavfi", "-i", "mandelbrot=s=640x360:rate=25", "-t", "10", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
   "-pix_fmt", "yuv420p", REF)                                       # the studied video (made up)
json.dump({"id": SID, "name": "Borrow Test", "niche": "GTA 6 news", "notes": "", "files": ["ref/ref.mp4"], "status": "running",
           "stage": "build", "pct": 60, "detail": "", "created": time.time()}, open(os.path.join(SD, "request.json"), "w"))
open(os.path.join(SD, "theme.py"), "w", encoding="utf-8").write(THEME_PY)
json.dump({"devices": [{"name": "title", "template": f"{SID}_title", "ref": "ref@1.0", "seen": ["ref@1.0", "ref@6.0"], "ours": 1.0,
                        "dur": 0.2}],
           "one_offs": [{"name": "map zoom", "seen": ["ref@8.0"], "why": "a map that zooms on one spot, once in this video"}],
           "helpers": {f"{SID}_vs": "the versus card of the title device", f"{SID}_name": "the name card of the title device"}},
          open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
FRAME_REF = os.path.join(MEMBER, "a_frame.jpg")              # a frame of the studied video, saved OUTSIDE the style folder
ff("-ss", "3", "-i", REF, "-frames:v", "1", "-q:v", "2", FRAME_REF)
STUDY_PIC = os.path.join(SD, "research", "f_3.0.jpg")         # ... and the same picture inside the style's study
shutil.copy(FRAME_REF, STUDY_PIC)
from PIL import Image, ImageDraw                            # noqa: E402  the member's own files: drawn here, nothing of the reference
LOGO = os.path.join(MEMBER, "gta6_logo.png")
im = Image.new("RGBA", (600, 340), (0, 0, 0, 0)); d_ = ImageDraw.Draw(im)
d_.rounded_rectangle([20, 20, 580, 320], 40, fill=(255, 255, 255, 255)); d_.ellipse([180, 60, 420, 280], fill=(25, 211, 245, 255))
im.save(LOGO)
PHOTO = os.path.join(MEMBER, "rob.jpg")
im = Image.new("RGB", (400, 400), (90, 70, 60)); d_ = ImageDraw.Draw(im)
d_.ellipse([110, 60, 290, 260], fill=(225, 190, 160)); d_.rectangle([80, 270, 320, 400], fill=(40, 60, 120)); im.save(PHOTO, quality=92)
MYMAP = os.path.join(MEMBER, "my_map.jpg")
im = Image.new("RGB", (1600, 1500), (20, 60, 40)); d_ = ImageDraw.Draw(im)
for k in range(0, 1600, 80):
    d_.line([(k, 0), (k, 1500)], fill=(200, 200, 160), width=3)
for k in range(0, 1500, 70):
    d_.line([(0, k), (1600, k)], fill=(200, 200, 160), width=3)
im.save(MYMAP, quality=90)
NOTPIC = os.path.join(MEMBER, "notes.txt")
open(NOTPIC, "w").write("not a picture")
MEMBER_SHA = {hashlib.sha256(open(p, "rb").read()).hexdigest() for p in (LOGO, PHOTO, MYMAP)}


def theme_txt():
    return open(os.path.join(SD, "theme.py"), encoding="utf-8").read()


def devices():
    return json.load(open(os.path.join(SD, "research", "devices.json"), encoding="utf-8"))


def load():
    """theme.py as it is now, registered on studio.motion (as the preview does: an older load may hold the names)"""
    from studio import motion as M
    mod = U._load(SID)
    M.THEMES[SID] = mod.THEME
    for f in getattr(mod, "TEMPLATES", []) or []:
        setattr(M, f.__name__, f)
    return mod


def page_of(call, theme=SID, total=4.0):
    """(hf folder, its html) of one template call on a fresh page"""
    from studio import motion as M
    hf = tempfile.mkdtemp(prefix="pg_", dir=TMP)
    ctx = M.Ctx(hf, theme=theme)
    call(ctx)
    html = M.page(ctx, total)
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(html)
    return hf, html, ctx


def hf_cmd():
    js = os.path.join(ROOT, "node_modules", "hyperframes", "bin", "hyperframes.mjs")
    return ["node", js] if os.path.exists(js) and shutil.which("node") else ["npx.cmd" if os.name == "nt" else "npx", "hyperframes"]


def snap(hf, t):
    """a REAL frame of the page at t s (HyperFrames snapshot: headless Chrome, the renderer's browser) -> PIL image | None"""
    from studio import vendor
    vendor.localize(hf)
    out = os.path.join(hf, "snaps")
    r = subprocess.run(hf_cmd() + ["snapshot", hf, "--at", f"{t:.3f}", "--no-end", "-o", out, "--describe", "false"], cwd=ROOT,
                       capture_output=True, text=True, errors="replace", timeout=300)
    fs = sorted(glob.glob(os.path.join(out, "frame-*.png")))
    if not fs:
        print((r.stdout or "")[-600:], (r.stderr or "")[-600:])
        return None
    return Image.open(fs[0]).convert("RGB")


def tally(img):
    """saturated mid-tone pixels by hue family: this style's cyan / violet against the source's pink / orange"""
    c = {"cyan": 0, "violet": 0, "pink": 0, "orange": 0}
    raw = img.convert("RGB").resize((640, 360)).tobytes()
    for k in range(0, len(raw), 3):
        h, l, s = colorsys.rgb_to_hls(raw[k] / 255, raw[k + 1] / 255, raw[k + 2] / 255)
        if s < 0.45 or not 0.25 <= l <= 0.85:
            continue
        hd = h * 360
        if 172 <= hd <= 206:
            c["cyan"] += 1
        elif 244 <= hd <= 278:
            c["violet"] += 1
        elif hd >= 328 or hd <= 12:
            c["pink"] += 1
        elif 24 <= hd <= 52:
            c["orange"] += 1
    return c


def is_map(x):
    hay = " ".join([str(x.get("kind") or ""), " ".join(x.get("tags") or []), str(x.get("name") or ""), str(x.get("fn") or "")]).lower()
    return "map" in hay


S = {}                                                      # what the sections hand on


# ================================================================================================ 0. premises
def s0():
    ok(os.path.isfile(REF) and os.path.getsize(REF) > 10000, "premise: the made-up studied video")
    ok(R.check(U.read(SID), need_preview=False) == [], "premise: the made-up style's theme.py loads and check passes it (before any borrow)")


# ================================================================================================ 1. find
def s1():
    ok(RB is not None, "studio/reapborrow.py: the borrow module")
    for q, want, every in (("map with pins", ("gta_atlas:gta_atlas_card", "gta_atlas:gta_atlas_zones", "gta_atlas:gta_atlas_zoom",
                                              "gta_atlas:gta_atlas_radar"), is_map),
                           ("zoom on a detail", ("gta_countdown:gta_countdown_zoom",), None),
                           ("gauge", ("gta_guide:gta_guide_meter", "carinvest:gauge_share"), None)):
        c, o = run("borrow", SID, "--find", q)
        res = RB.find(SID, q) if RB else []
        top = [x["key"] for x in res[:3]]
        if q == "gauge":
            ok(set(want) <= set(top), f"'{q}': the gauges first - {top}")
        elif every:
            pins = lambda x: "pins" in (x.get("params") or []) or "pin" in str(x.get("desc") or "").lower()
            ok(len(res) >= 3 and all(every(x) and pins(x) for x in res[:3]),
               f"'{q}': the top 3 are all maps that take pins - {[(x['key'], x.get('kind')) for x in res[:3]]}")
            ok(any(x["key"] in want for x in res), f"'{q}': the Neon Atlas map is among them (the investigation's B4) - "
                                                   f"{[x['key'] for x in res]}")
        else:
            ok(any(k in top for k in want), f"'{q}': {' / '.join(want)} in the top 3 - {top}")
        ok(res and all(os.path.isfile(x.get("frame") or "") and os.path.getsize(x["frame"]) > 1000 for x in res),
           f"'{q}': each candidate has a preview frame ({len(res)} candidates)")
        ok(c == 0 and all(k in o for k in top) and ".jpg" in o, f"'{q}': the console lists the keys with their frames (exit {c})")
        sheet = re.search(r"(\S+\.jpg)\s*$", o.strip().splitlines()[-1]) if o.strip() else None
        S.setdefault("sheets", []).append(sheet.group(1) if sheet else None)
    ok(all(s and os.path.isfile(s) for s in S.get("sheets") or [None]), "every search ends with one sheet of all the candidates' frames to LOOK at")
    res = RB.find(SID, "title") if RB else []
    ok(res and not any(x["key"].startswith(SID + ":") or x["key"].startswith("ab_") for x in res),
       "never the style's own templates or an Animation Builder style's as candidates")


# ================================================================================================ 2. add
def s2():
    txt0 = theme_txt()
    files0 = {p for p in glob.glob(os.path.join(SD, "**", "*"), recursive=True) if os.path.isfile(p)}
    c, o = run("borrow", SID, "gta_guide:gta_guide_meter", "--as", f"{SID}_meter", "--name", "gauge")
    ok(c == 0 and "gta_guide:gta_guide_meter" in o and f"{SID}_meter" in o,
       f"borrow gta_guide:gta_guide_meter --as {SID}_meter (exit {c}){'' if c == 0 else ': ' + o[-400:]}")
    txt = theme_txt()
    ok(txt.startswith(txt0.rstrip()) and "BORROWED" in txt and "gta_guide:gta_guide_meter" in txt and f"\n{SID}_meter = " in txt,
       "theme.py keeps every line of its own and gains the BORROWED block (the key, a module-level wrapper)")
    mod = load()
    w = getattr(mod, f"{SID}_meter", None)
    ok(callable(w) and f"{SID}_meter" in [f.__name__ for f in mod.TEMPLATES], "the theme loads: the wrapper is a template of TEMPLATES")
    from studio import motion as M
    ok(w is not None and getattr(M, f"{SID}_meter", None) is w, "...and of studio.motion (a plan's {\"type\": \"<id>_meter\"} finds it)")
    ok(f'"type":"{SID}_meter"' in mod.STYLE.get("planner", "") and f'"type":"{SID}_title"' in mod.STYLE.get("planner", ""),
       "STYLE's planner text gains its line (its own lines kept)")
    D = devices()
    dev = next((d for d in D.get("devices") or [] if d.get("template") == f"{SID}_meter"), None)
    ok(dev and dev.get("borrowed") == "gta_guide:gta_guide_meter" and dev.get("name") == "gauge",
       f"devices.json: the device 'gauge' with \"borrowed\": \"gta_guide:gta_guide_meter\" - {dev}")
    fr = os.path.join(SD, "research", "borrow", f"{SID}_meter.png")
    ok(os.path.isfile(fr) and os.path.getsize(fr) > 5000 and fr.replace("\\", "/").split("/")[-1] in o.replace("\\", "/"),
       "a frame of it in this style's colours (research/borrow/<name>.png), named in the output")
    new = {p for p in glob.glob(os.path.join(SD, "**", "*"), recursive=True) if os.path.isfile(p)} - files0
    ok(new and all(os.path.relpath(p, SD).replace("\\", "/").startswith("research/") for p in new),
       f"it writes nothing but theme.py, devices.json and research/borrow/ ({sorted(os.path.relpath(p, SD) for p in new)[:5]})")
    c, o = run("borrow", SID, "gta_atlas:gta_atlas_zoom", "--as", f"{SID}_mapzoom", "--name", "map zoom", "--no-frame")
    ok(c == 0 and "gta_atlas:gta_atlas_zoom" in o and f"{SID}_mapzoom" in o,
       f"borrow gta_atlas:gta_atlas_zoom --as {SID}_mapzoom - the Neon Atlas zoom (exit {c}){'' if c == 0 else ': ' + o[-300:]}")
    D = devices()
    dev = next((d for d in D.get("devices") or [] if d.get("template") == f"{SID}_mapzoom"), None)
    ok(dev and dev.get("name") == "map zoom" and dev.get("seen") == ["ref@8.0"] and not any(
        (o_.get("name") if isinstance(o_, dict) else str(o_)).startswith("map zoom") for o_ in D.get("one_offs") or []),
       f"the one-off 'map zoom' became the borrowed device, its sighting kept - {dev}")
    mod = load()
    ok({f"{SID}_meter", f"{SID}_mapzoom"} <= {f.__name__ for f in mod.TEMPLATES}, "both borrowed templates in TEMPLATES")
    before = theme_txt()
    for args, why in (((f"gta_guide:gta_guide_wanted", "--as", f"{SID}_title"), "the name of one of its own templates"),
                      (("gta_guide:gta_guide_wanted", "--as", "wanted_hud"), "a name without the style's id"),
                      (("gta_guide:gta_guide_wanted", "--as", f"{SID}_" + "x" * 40), "a name over the planners' 41 characters"),
                      (("nope:nothing_here", "--as", f"{SID}_nope"), "a key no catalog has"),
                      ((f"gta_guide:gta_guide_wanted", "--as", f"{SID}_meter"), "a name already borrowed for another template"),
                      (("gh_stamp", "--as", f"{SID}_stamp"), "a bare template name several styles show in their own looks")):
        c, o = run("borrow", SID, *args, "--no-frame")
        ok(c != 0 and theme_txt() == before, f"refused: {why} (theme.py unchanged) - {o.strip().splitlines()[-1][:110] if o.strip() else ''}")
    ok("gamehype:gh_stamp" in o and "gta_countdown:gh_stamp" in o, "...the looks' keys listed to pick from")
    c, o = run("borrow", SID, "--list")
    ok(c == 0 and "gta_guide:gta_guide_meter" in o and "gta_atlas:gta_atlas_zoom" in o and f"{SID}_mapzoom" in o,
       "borrow <id> --list: each borrowed template with its key")
    c, o = run("borrow", SID, "gta_countdown_zoom", "--as", f"{SID}_inset", "--name", "zoom inset", "--no-frame")
    dev = next((d for d in devices().get("devices") or [] if d.get("template") == f"{SID}_inset"), None)
    ok(c == 0 and dev and dev.get("borrowed") == "gta_countdown:gta_countdown_zoom" and f"{SID}_inset" in theme_txt(),
       "a template's bare name finds its key (gta_countdown_zoom -> gta_countdown:gta_countdown_zoom)")
    c, o = run("borrow", SID, "--drop", f"{SID}_inset")
    names = {f.__name__ for f in load().TEMPLATES}
    ok(c == 0 and dev is not None and f"{SID}_inset" not in names and f"{SID}_inset" not in theme_txt()
       and {f"{SID}_meter", f"{SID}_mapzoom"} <= names, "--drop takes it out of theme.py, the other borrowed templates stay")
    D = devices()                                           # (the reap gives that device another template or removes it)
    D["devices"] = [d for d in D["devices"] if d.get("template") != f"{SID}_inset"]
    json.dump(D, open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    from studio import animkinds as K
    ok(w is not None and not K.pickable(getattr(mod, f"{SID}_meter")), "the wrapper is never an animation of its own in the Animation "
       "Builder's index (the catalog's own key is the animation)")


# ================================================================================================ 3. colours + fonts
def s3():
    mod = load()
    own = mod.CSS
    css = mod.THEME["css"]
    ok(css.startswith(own) and len(css) > len(own) + 2000, "THEME css = its own CSS first, then the borrowed templates' (scoped) sheets")
    b = css[len(own):].upper()
    ok(CYAN in b and VIOLET in b and "#FF6289" not in b and "#FF6B57" not in b,
       "the borrowed sheets in this style's colours: its cyan / violet in, the Sunset Syllabus pink / Neon Atlas coral out")
    fams = set(re.findall(r"FONT-FAMILY:\s*'([^']+)'", b))
    ok(fams and not fams & {"GYD", "GYDS", "GYDU", "ATLD", "ATLU"} and fams & {"MONT"} and any(f.startswith("RBD") for f in fams),
       f"...and in its fonts: the sources' faces (GYD / AtlD ...) replaced by its own display / text families - {sorted(fams)[:6]}")
    faces = [f[0] for f in mod.THEME.get("faces") or []]
    ok(any(f.startswith("RBD") for f in faces), f"its display face is declared on the page ({faces[:6]})")
    args = dict(title="Street rep", kind="gauge", value=0.6, pos="centre", hold=False)
    hf, html, ctx = page_of(lambda ctx: getattr(mod, f"{SID}_meter")(ctx, 0.2, 3.6, **args))
    ok(len(ctx.els) >= 1 and "gym" in html and "#FF6289" not in html.upper(), "the borrowed gauge draws on this style's page (no source accent "
       "inline)")
    from studio import motion as M
    hf2, html2, _ = page_of(lambda ctx: M.gta_guide_meter(ctx, 0.2, 3.6, **args), theme="gta_guide")
    im, im2 = snap(hf, 2.6), snap(hf2, 2.6)
    ok(im is not None and im2 is not None, "two REAL frames rendered (HyperFrames snapshot)")
    if im is not None and im2 is not None:
        a, s = tally(im), tally(im2)
        ours, theirs = a["cyan"] + a["violet"], a["pink"] + a["orange"]
        src_own, src_ours = s["pink"] + s["orange"], s["cyan"] + s["violet"]
        ok(ours >= 400 and ours > 4 * max(theirs, 1), f"the borrowed gauge's frame shows this style's cyan / violet ({ours} px) and hardly "
                                                       f"the source's pink / orange ({theirs} px) - {a}")
        ok(src_own >= 400 and src_own > 4 * max(src_ours, 1), f"...while the source's own render shows its pink / orange ({src_own} px, "
                                                              f"cyan / violet {src_ours}) - the frame check sees the difference - {s}")
        im.save(os.path.join(TMP, "ours.png")); im2.save(os.path.join(TMP, "source.png"))


# ================================================================================================ 4. check / done
def s4():
    r = U.read(SID)
    p = R.check(r, need_preview=False)
    ok(p == [] and "BORROWED" in theme_txt() and any(getattr(f, "_reap_borrowed", None) for f in load().TEMPLATES),
       f"check passes the theme with its borrowed templates: {p}")
    q = R.precision(r)
    txt = "\n".join(q)
    ok("'gauge'" in txt and re.search(r"'gauge'[^\n]*(no ref|seen 0)", txt), "precision asks for the borrowed device's sightings like any "
       "device's")
    ok("'gauge'" in txt and not any("which no device" in x and f"{SID}_meter" in x for x in q),
       "...and never calls its template unused (the device borrow wrote uses it)")
    D = devices()
    for d in D["devices"]:                                  # (2 moments each, none of them another device's: title 1.0 / 6.0)
        if d["template"] == f"{SID}_meter":
            d.update(ref="ref@2.6", seen=["ref@2.6", "ref@9.6"], ours=4.2, dur=0.3)
        if d["template"] == f"{SID}_mapzoom":
            d.update(ref="ref@8.0", seen=["ref@8.0", "ref@4.0"], ours=7.0, dur=0.4)
    json.dump(D, open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    res = os.path.join(SD, "research")
    time.sleep(1.1)
    Image.new("RGB", (64, 36), (9, 9, 9)).save(os.path.join(res, "compare_01.jpg"))
    json.dump({"at": time.time(), "devices": 3, "files": ["compare_01.jpg"]}, open(os.path.join(res, "compare.json"), "w"))
    open(os.path.join(res, "MATCH.md"), "w").write("title: MATCH\nmap zoom: CLOSE - the map is the studio's own Leonida, not theirs\n")
    time.sleep(1.1)
    open(os.path.join(res, "AUDIT.md"), "w").write("title: MATCH - compare_01: same\nmap zoom: CLOSE - compare_01: our map is drawn\n")
    txt = "\n".join(R.precision(U.read(SID)))
    ok("MATCH.md has no verdict for 'gauge'" in txt and "AUDIT.md has no line for 'gauge'" in txt,
       "the borrowed device still needs its MATCH.md + AUDIT.md lines (its compare like any device)")
    open(os.path.join(res, "MATCH.md"), "a").write("gauge: MATCH\n")
    time.sleep(1.1)
    open(os.path.join(res, "AUDIT.md"), "a").write("gauge: MATCH - compare_01: same bar, same knob\n")
    q = R.precision(U.read(SID))
    about = [x for x in q if any(n in x for n in ("gauge", "map zoom", f"{SID}_meter", f"{SID}_mapzoom"))]
    ok(q and not about and sum(1 for d in devices()["devices"] if d.get("borrowed")) == 2,
       f"with them, precision has nothing left to say about the borrowed devices - {about[:3]}")
    D = devices()
    for d in D["devices"]:
        if d["template"] == f"{SID}_meter":
            d["borrowed"] = "gta_atlas:gta_atlas_zoom"
    json.dump(D, open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    txt = "\n".join(R.precision(U.read(SID)))
    ok("'gauge'" in txt and "gta_atlas:gta_atlas_zoom" in txt and "gta_guide:gta_guide_meter" in txt,
       "a device \"borrowed\" naming another key than its template's is refused (both keys said)")
    hit = False
    for d in D["devices"]:
        if d["template"] == f"{SID}_meter":
            d["borrowed"], hit = "gta_guide_meter", True
    json.dump(D, open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    ok(hit and not [x for x in R.precision(U.read(SID)) if "'gauge'" in x], "...its template's bare name there is fine (\"borrowed\": "
                                                                           "\"gta_guide_meter\")")
    for d in D["devices"]:
        if d["template"] == f"{SID}_meter":
            d["borrowed"] = "gta_guide:gta_guide_meter"
    json.dump(D, open(os.path.join(SD, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    good = theme_txt()
    open(os.path.join(SD, "theme.py"), "w", encoding="utf-8").write(good.replace("'fn': 'gta_guide_meter'", "'fn': 'gta_guide_meterzz'"))
    try:
        p = R.check(U.read(SID), need_preview=False)
        ok(any("gta_guide:gta_guide_meter" in x and f"{SID}_meter" in x for x in p),
           f"a borrowed template whose source is not on this PC is said by check: {p}")
    finally:
        open(os.path.join(SD, "theme.py"), "w", encoding="utf-8").write(good)
        U._LOADED.pop(SID, None)                            # (two writes in one clock tick keep one mtime: never the cached broken load)
    ok("BORROWED" in good and R.check(U.read(SID), need_preview=False) == [], "...and check passes again once it is back")


# ================================================================================================ 5. slots
def s5():
    c, o = run("slots", SID)
    ok(c == 0 and all(x in o for x in ("logo", "photo", "map")) and "empty" in o.lower(),
       "slots <id>: the theme's logo + photo slots and the borrowed map's map slot, each empty")
    mod = load()
    _, h, _ = page_of(lambda ctx: mod.zz_borrow_test_vs(ctx, 0, 3, "GTA VI", "GTA V"))
    ok('class="zzb-word">GTA VI<' in h and not re.search(r'<img[^>]*zzb-logo', h), "no logo file: the versus card typesets the names (today's fallback)")
    c, o = run("slot", SID, "logo", LOGO, "--name", "GTA VI|GTA 6")
    ok(c == 0, f"slot <id> logo <file> --name 'GTA VI|GTA 6' (exit {c}){'' if c == 0 else ': ' + o[-300:]}")
    sl = [p for p in glob.glob(os.path.join(SD, "slots", "*")) if not p.endswith(".json")]
    ok(len(sl) == 1 and hashlib.sha256(open(sl[0], "rb").read()).hexdigest() in MEMBER_SHA, "the member's file is kept in user_styles/<id>/slots/")
    _, h, _ = page_of(lambda ctx: mod.zz_borrow_test_vs(ctx, 0, 3, "GTA VI", "GTA V"))
    ok(re.search(r'<img[^>]*zzb-logo', h) and 'class="zzb-word">GTA VI<' not in h and 'class="zzb-word">GTA V<' in h,
       "with the file: GTA VI shows its logo, GTA V (no file) keeps its typeset name")
    _, h6, _ = page_of(lambda ctx: mod.zz_borrow_test_vs(ctx, 0, 3, "gta 6", "GTA V"))
    ok(re.search(r'<img[^>]*zzb-logo', h6), "...its other name ('gta 6') finds it too")
    _, h, _ = page_of(lambda ctx: mod.zz_borrow_test_name(ctx, 0, 3, "Rob Nelson", "studio head"))
    ok('class="zzb-ini">RN<' in h and "<img" not in h, "no photo: the name card's initials (the fallback)")
    c, o = run("slot", SID, "photo", PHOTO, "--name", "Rob Nelson")
    _, h, _ = page_of(lambda ctx: mod.zz_borrow_test_name(ctx, 0, 3, "Rob Nelson", "studio head"))
    ok(c == 0 and re.search(r'<img[^>]*zzb-ph', h) and 'class="zzb-ini"' not in h, "with the photo: the name card shows it")
    mz = getattr(mod, f"{SID}_mapzoom", None)
    _, h, _ = page_of(lambda ctx: mz(ctx, 0.2, 4.0, x=0.62, y=0.55, label="VICE CITY"))
    ok("leonida" in h.lower() and "MY OWN MAP" not in h, "no map file: the borrowed Neon Atlas zoom draws the studio's own map, no credit chip")
    c, o = run("slot", SID, "map", MYMAP, "--credit", "MAP: MY OWN MAP")
    _, h, _ = page_of(lambda ctx: mz(ctx, 0.2, 4.0, x=0.62, y=0.55, label="VICE CITY"))
    mf = [os.path.basename(p) for p in glob.glob(os.path.join(SD, "slots", "map*")) if not p.endswith(".json")]
    ok(c == 0 and "leonida" not in h.lower() and mf and mf[0] in h, f"with the map slot: the zoom lays the member's map ({mf})")
    ok("MAP: MY OWN MAP" in h, "...with its small credit chip")
    c, o = run("slots", SID)
    ok(c == 0 and "GTA VI" in o and "Rob Nelson" in o and "MAP: MY OWN MAP" in o, "slots <id> lists what is filled")
    c, o = run("slot", SID, "logo", "--clear", "--name", "GTA VI")
    _, h, _ = page_of(lambda ctx: mod.zz_borrow_test_vs(ctx, 0, 3, "GTA VI", "GTA V"))
    ok(c == 0 and 'class="zzb-word">GTA VI<' in h and not re.search(r'<img[^>]*zzb-logo', h) and not [
        p for p in glob.glob(os.path.join(SD, "slots", "*")) if os.path.basename(p).startswith("logo")],
       "--clear: the file goes, the typeset name is back")
    c, o = run("slot", SID, "banner", LOGO)
    ok(c != 0 and "logo" in o and "photo" in o, "a slot the theme does not declare is refused (its slots are named)")


# ================================================================================================ 5b. a real plan through hf_build
def s5b():
    from studio import hf_build
    load()
    slug = "zz_borrow_build"
    pd = os.path.join(TMP, "projects", slug)
    os.makedirs(os.path.join(pd, "media"), exist_ok=True)
    wav = os.path.join(pd, "voice.wav")
    ff("-f", "lavfi", "-t", "7", "-i", "anullsrc=r=48000:cl=mono", wav)
    for i in (1, 2):
        Image.new("RGB", (1920, 1080), (40 + 30 * i, 50, 70)).save(os.path.join(pd, "media", f"shot_{i}.jpg"), quality=80)
    words = [{"w": x, "s": round(k * 0.5, 2), "e": round(k * 0.5 + 0.4, 2)} for k, x in enumerate(("street rep vice city " * 3).split())]
    json.dump({"duration": 6.0, "audio": wav, "words": words}, open(os.path.join(pd, "words.json"), "w"))
    tps = [{"type": f"{SID}_meter", "title": "Street rep", "kind": "gauge", "value": 0.6, "pos": "centre"},
           {"type": f"{SID}_mapzoom", "x": 0.62, "y": 0.55, "label": "VICE CITY"}]
    shots = [{"id": i, "start": 3.0 * (i - 1), "kind": "image", "queries": ["x"], "must_show": "x", "overlays": [], "template": tp}
             for i, tp in enumerate(tps, 1)]
    json.dump({"subject": "made up", "motion": True, "theme": SID, "style": SID, "cuts_only": True, "burns": 0, "wipes": 0, "glitch": False,
               "icons": False, "captions": False, "shots": shots}, open(os.path.join(pd, "plan.json"), "w"))
    json.dump({str(i): {"platform": "youtube", "title": "t", "file": os.path.join(pd, "media", f"shot_{i}.jpg"), "kind": "image", "from": 0,
                        "to": 4} for i in (1, 2)}, open(os.path.join(pd, "sources.json"), "w"))
    os.chdir(TMP)
    os.environ["YTA_NO_AUTO_SFX"] = "1"
    try:
        with contextlib.redirect_stdout(io.StringIO()) as bo:
            hf_build.build(slug)
    finally:
        os.chdir(ROOT)
        os.environ.pop("YTA_NO_AUTO_SFX", None)
    page = open(os.path.join(pd, "hf", "index.html"), encoding="utf-8").read()
    head = page.split("</style>")[0].upper()
    ok("</html>" in page and 'class="clip tpl gym' in page and "skipped" not in bo.getvalue(),
       "a plan's shot with the borrowed gauge builds through hf_build (the renderer of every video)")
    ok(".ZZB-TITLE" in head and CYAN in head and "#FF6289" not in head and "#FF6B57" not in head,
       "the video's page carries the style's own CSS and the borrowed sheets in its colours (never the sources' originals)")
    mf = [os.path.basename(p) for p in glob.glob(os.path.join(SD, "slots", "map*")) if not p.endswith(".json")]
    ok(mf and re.search(r'src="media/mm\d+_' + re.escape(mf[0]), page) and "MAP: MY OWN MAP" in page and "leonida" not in page.lower(),
       "the borrowed map zoom lays the member's map slot file + its credit chip in the video too")


# ================================================================================================ 6. nothing from the reference
def s6():
    n0 = sorted(os.listdir(os.path.join(SD, "slots"))) if os.path.isdir(os.path.join(SD, "slots")) else []
    for f, why in ((REF, "the studied video itself"), (STUDY_PIC, "a picture of the style's study (research/)"),
                   (FRAME_REF, "a frame of the studied video saved elsewhere (the frame check finds it)"), (NOTPIC, "a file that is no picture")):
        c, o = run("slot", SID, "logo", f, "--name", "Somebody")
        ok(c != 0, f"slot refuses {why} - {o.strip().splitlines()[-1][:120] if o.strip() else ''}")
    n1 = sorted(os.listdir(os.path.join(SD, "slots"))) if os.path.isdir(os.path.join(SD, "slots")) else []
    ok(n0 and n0 == n1, "...and keeps nothing of them (slots/ as it was)")
    files = [p for p in glob.glob(os.path.join(SD, "slots", "*")) if not p.endswith(".json")]
    sig = hashlib.sha256(open(REF, "rb").read()).hexdigest()
    outside = [p for p in glob.glob(os.path.join(SD, "**", "*"), recursive=True) if os.path.isfile(p)
               and os.path.relpath(p, SD).replace("\\", "/").split("/")[0] not in ("ref", "research")]
    ok(files and all(hashlib.sha256(open(p, "rb").read()).hexdigest() in MEMBER_SHA for p in files)
       and not any(hashlib.sha256(open(p, "rb").read()).hexdigest() == sig for p in outside),
       "slots/ holds only the member's own files, and no copy of the studied video is anywhere outside ref/")
    txt = theme_txt()
    blk = txt[txt.find("BORROWED"):] if "BORROWED" in txt else ""
    ok(blk and not re.search(r"(?:^|[\\/'\"])(?:ref|refs|research|demo_src|demo_pack)[\\/]", blk) and "ref.mp4" not in blk,
       "theme.py's BORROWED block names no path into the reference or the study")


# ================================================================================================ 7. docs
def s7():
    sk = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
    ok(all(x in sk for x in ("app.reaper borrow", "--find", "--as", "app.reaper slot", "slots/")),
       "the video-reaper skill: borrow --find / --as and the member's slots")
    ok(re.search(r"(?i)slot[^\n]*optional|optional[^\n]*slot", sk) and re.search(r"(?i)once", sk),
       "...and how to ask the member for their files: optional, once")
    ok(all(x in (R.__doc__ or "") for x in ("borrow <id> --find", "borrow <id> <key> --as", "slots <id>", "slot <id>")),
       "app.reaper's docstring lists borrow / slots / slot")
    c, o = run("show", SID)
    ok(f"borrow {SID} --find" in o, "the PRECISION PROTOCOL `show` prints names the borrow search")
    ok(re.search(r"SLOTS \(the member's own files[^\n]*logo 0 file\(s\)[^\n]*map 1 file\(s\)", o) is not None,
       "...and `show` says the style's slots and what is filled (the logo cleared, the map given)")


# ================================================================================================ 8. never a built-in / installed style
def s8():
    import studio.user_styles as USM
    pack = os.path.join(TMP, "pack")
    os.makedirs(os.path.join(pack, "gta_briefing"), exist_ok=True)
    for f in ("theme.py", "request.json"):                  # (a COPY of the built-in pack: the real library/style_pack is never written)
        shutil.copy(os.path.join(ROOT, "library", "style_pack", "gta_briefing", f), os.path.join(pack, "gta_briefing", f))
    sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    real = sha(os.path.join(ROOT, "library", "style_pack", "gta_briefing", "theme.py"))
    old_pack, old_dirs = USM.PACK, USM._addon_dirs
    USM.PACK = pack

    def elsewhere(o):                                       # (review 2) where the template goes instead - from-style is a whole NICHE
        return ("python -m studio.animbuilder list --all --style gta_briefing" in o and 'python -m studio.animbuilder save "' in o
                and "gta_guide:gta_guide_meter --preset like:gta_briefing --look gta_briefing" in o                 # MATCH reap, no copy
                and all(f == "--all" for f in re.findall(r"animbuilder list (\S+)", o))    # (2026-11-15 review 3: every list it names
                and "python -m app.reaper borrow <" in o and "gta_guide:gta_guide_meter --as <" in o   # with --all - see below)
                and re.search(r"from-style gta_briefing <1-3 YouTube links of their niche>[^\n]*NICHE MATCH", o) is not None
                and not re.search(r"(?i)\bcop(y|ies)\b", o))
    from studio import animbuilder as ABM, animindex as AI

    def ab(*argv):                                          # the Animation Builder's console on this test's folder (YTA_ANIMBUILDER_DIR)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                ABM.main(list(argv))
            except SystemExit as e:
                print(e.code)
        return buf.getvalue()

    def fixture_pack(sid_, **extra):                        # a pack style the Animation Builder has no keys for (not in public.json)
        os.makedirs(os.path.join(pack, sid_), exist_ok=True)
        open(os.path.join(pack, sid_, "theme.py"), "w", encoding="utf-8").write(f'ID = "{sid_}"\n')
        json.dump(dict({"id": sid_, "name": sid_, "niche": "x", "files": [], "status": "ready", "stage": "done", "pct": 100,
                        "detail": "Built-in style pack", "created": 1.0, "pack": True}, **extra),
                  open(os.path.join(pack, sid_, "request.json"), "w"))
    try:
        h0 = sha(os.path.join(pack, "gta_briefing", "theme.py"))
        c, o = run("borrow", "gta_briefing", "gta_guide:gta_guide_meter", "--as", "gta_briefing_meter", "--no-frame")
        ok(c != 0 and sha(os.path.join(pack, "gta_briefing", "theme.py")) == h0 and "built-in" in o and "from-style" in o,
           f"borrow refuses a built-in pack style (its theme.py ships with every update) and says where the template can go - {o.strip()[-200:]}")
        ok(c != 0 and elsewhere(o), "...the Animation Builder (a style of the member's own from the pack's animations + this one, ready in "
           "seconds) or one of their own reaped styles; from-style only as the NICHE MATCH reap it is (1-3 links, hours), never "
           f"'a copy' (2026-11-15 review 2) - {o.strip()[-330:]}")
        # (2026-11-15 review 3) the list command it names, run as written: `list --style <pack>` showed only My animations once the
        # member had any (any Animation Builder save / add puts some there) - "no animation matches", so the save got no pack keys
        cmds = [x.split() for x in re.findall(r"python -m studio\.animbuilder (list(?: --[a-z]+(?: [a-z0-9_:]+)?)+)", o)]
        keys = sorted(k for k, A_ in AI.animations().items() if A_.get("style") == "gta_briefing")
        mine = lambda: {k for k, A_ in AI.animations().items() if A_.get("from") and not A_.get("hidden")}   # noqa: E731
        listed = lambda cmd_: sorted(re.findall(r"^(gta_briefing:[a-z0-9_]+)\s", ab(*cmd_), re.M))         # noqa: E731
        m0, got = mine(), [listed(x) for x in cmds]
        AI.mine_update(add=["gta_guide:gta_guide_meter"])   # (one animation of another style in My animations)
        try:
            m1 = mine()
            got += [listed(x) for x in cmds]
        finally:
            AI.mine_update(remove=["gta_guide:gta_guide_meter"])
        ok(cmds and len(keys) >= 2 and not m0 and m1 == {"gta_guide:gta_guide_meter"} and all(g == keys for g in got),
           f"...the list command it names lists every one of the pack's {len(keys)} keys - with no My animations, and with one of "
           f"another style in them (2026-11-15 review 3: `list --style <pack>` listed none then) - "
           f"{[' '.join(x) for x in cmds]} -> {[len(g) for g in got]} keys")
        ok(not os.path.exists(os.path.join(U.DIR, "gta_briefing", "research", "devices.json")),
           "...and writes no devices.json for it in user_styles/")
        os.makedirs(os.path.join(U.DIR, "gta_briefing"), exist_ok=True)   # a request of the member's own under that id, no theme.py of its
        json.dump({"id": "gta_briefing", "name": "Mine", "niche": "x", "files": [], "status": "waiting", "created": 1.0},   # own: the
                  open(os.path.join(U.DIR, "gta_briefing", "request.json"), "w"))             # theme.py found is the pack's
        c, o = run("borrow", "gta_briefing", "gta_guide:gta_guide_meter", "--as", "gta_briefing_meter", "--no-frame")
        ok(c != 0 and sha(os.path.join(pack, "gta_briefing", "theme.py")) == h0,
           f"...nor a theme.py found outside user_styles/<id> (the pack's, under a request of the member's) - {o.strip()[-160:]}")
        ok(elsewhere(o), "...that refusal says where the template can go too, never 'a copy' (review 2)")
        shutil.rmtree(os.path.join(U.DIR, "gta_briefing"), ignore_errors=True)
        add = os.path.join(TMP, "market", "zz_addon_style")
        os.makedirs(add, exist_ok=True)
        open(os.path.join(add, "theme.py"), "w", encoding="utf-8").write(THEME_PY.replace("zz_borrow_test", "zz_addon_style"))
        json.dump({"id": "zz_addon_style", "name": "An add-on", "niche": "x", "files": [], "status": "ready", "addon": True, "created": 1.0},
                  open(os.path.join(add, "request.json"), "w"))
        json.dump({"id": "zz_addon_style", "kind": "style", "name": "An add-on"}, open(os.path.join(add, "manifest.json"), "w"))
        USM._addon_dirs = lambda: {"zz_addon_style": add}
        h1 = sha(os.path.join(add, "theme.py"))
        c, o = run("borrow", "zz_addon_style", "gta_guide:gta_guide_meter", "--as", "zz_addon_style_meter", "--no-frame")
        ok(c != 0 and sha(os.path.join(add, "theme.py")) == h1 and "add-on" in o,
           f"...nor an installed add-on (its author's files, replaced when it updates) - {o.strip()[-160:]}")
        # (2026-11-15 review 3) a pack whose animations the Animation Builder does not know: a pack newer than public.json on a PC
        # without its own index (red_protocol, teal_dossier) - `list` finds them only after `index`; a hidden pack (kept out of the
        # catalog: footy_crt ...) - never indexed, and from-style refuses it ("not a style of the catalog")
        fixture_pack("zz_newpack")
        fixture_pack("zz_hiddenpack", hidden=True)
        c, o = run("borrow", "zz_newpack", "gta_guide:gta_guide_meter", "--as", "zz_newpack_meter", "--no-frame")
        at = [o.find(x) for x in ("python -m studio.animbuilder index", "python -m studio.animbuilder list --all --style zz_newpack",
                                  'python -m studio.animbuilder save "<a name of theirs>" <those keys> gta_guide:gta_guide_meter '
                                  '--preset like:zz_newpack --look zz_newpack')]
        ok(c != 0 and -1 not in at and at == sorted(at) and not AI.index_data(),
           f"a pack the Animation Builder knows no animation of yet (no index on this PC, not in public.json): the refusal names "
           f"`animbuilder index` first, then list --all --style, then the save (review 3) - {o.strip()[-460:]}")
        c, o = run("borrow", "zz_hiddenpack", "gta_guide:gta_guide_meter", "--as", "zz_hiddenpack_meter", "--no-frame")
        ok(c != 0 and 'python -m studio.animbuilder save "<a name of theirs>" gta_guide:gta_guide_meter --preset like:zz_hiddenpack '
           '--look zz_hiddenpack' in o and "<those keys>" not in o and "animbuilder list" not in o and "animbuilder index" not in o
           and "from-style" not in o and "python -m app.reaper borrow <their style id> gta_guide:gta_guide_meter --as <" in o,
           f"a hidden pack: the save of that one in its colours + footage look, or borrow into their own style - no list / index / "
           f"from-style step that cannot work there (review 3) - {o.strip()[-460:]}")
    finally:
        USM.PACK, USM._addon_dirs = old_pack, old_dirs
        U._LOADED.pop("gta_briefing", None)
        U._LOADED.pop("zz_addon_style", None)
    ok(sha(os.path.join(ROOT, "library", "style_pack", "gta_briefing", "theme.py")) == real, "the real built-in pack is untouched")


# ================================================================================================ 9. slot names in any script
def s9():
    mod = load()
    pics = {}
    for k, (nm, col) in enumerate((("أحمد", (200, 40, 40)), ("Путин", (40, 160, 60)), ("小島秀夫", (40, 60, 200)))):
        p = os.path.join(MEMBER, f"person_{k}.png")
        Image.new("RGB", (300, 300), col).save(p)
        pics[nm] = p
    unnamed = os.path.join(MEMBER, "nobody.png")
    Image.new("RGB", (300, 300), (120, 120, 30)).save(unnamed)
    c0, o0 = run("slot", SID, "photo", unnamed)
    codes = [run("slot", SID, "photo", p, "--name", nm)[0] for nm, p in pics.items()]
    ents = {nm: (SL.entry(SID, "photo", nm) if SL else None) for nm in pics}
    files = {nm: os.path.basename(e["path"]) if e else None for nm, e in ents.items()}
    ok(c0 == 0 and codes == [0, 0, 0] and all(files.values()) and len(set(files.values())) == 3,
       f"slot names in Arabic, Cyrillic and Japanese: each fill keeps its own file, each name finds it ({files})")
    ok(SL is not None and all(SL.norm(nm) for nm in pics) and SL.norm("Pokémon") == SL.norm("POKEMON") and SL.norm("GTA VI") == "gta 6",
       "...norm() keeps every script's letters (never '' - a name of letters is a name); accents, case and VI = 6 as before")
    un = SL.entry(SID, "photo") if SL else None
    ok(un and os.path.basename(un["path"]) not in files.values() and hashlib.sha256(open(un["path"], "rb").read()).hexdigest()
       == hashlib.sha256(open(unnamed, "rb").read()).hexdigest(), "...and the slot's unnamed photo is still the member's unnamed one")
    _, h, _ = page_of(lambda ctx: mod.zz_borrow_test_name(ctx, 0, 3, "Путин", "role"))
    ok(re.search(r'<img[^>]*zzb-ph', h) is not None, "a name card asking for 'Путин' shows that photo (not the initials)")
    rob = SL.entry(SID, "photo", "Rob Nelson") if SL else None
    ok(rob is not None, "...and a Latin name filled before (Rob Nelson) is still there")
    n_before = sorted(os.listdir(os.path.join(SD, "slots")))
    c, o = run("slot", SID, "photo", "--clear", "--name", "Владимир")
    ok(c != 0 and sorted(os.listdir(os.path.join(SD, "slots"))) == n_before,
       f"--clear of a non-Latin name never filled: refused, nothing removed - {o.strip()[-120:]}")
    c, o = run("slot", SID, "photo", pics["أحمد"], "--name", "🔥")
    ok(c != 0 and "letter" in o and sorted(os.listdir(os.path.join(SD, "slots"))) == n_before,
       f"a name with no letter or digit at all (an emoji) is refused, never the unnamed one's place - {o.strip()[-120:]}")


# ================================================================================================ 10. the slot guard says what it checked
def s10():
    other = os.path.join(U.DIR, "zz_other_reap", "research")
    os.makedirs(other, exist_ok=True)
    fo = os.path.join(other, "f_v1_w1_2.0.jpg")             # a frame of ANOTHER reap's studied video (its zoom frame)
    Image.new("RGB", (640, 360), (70, 20, 90)).save(fo)
    c, o = run("slot", SID, "photo", fo, "--name", "Other Person")
    ok(c != 0 and "zz_other_reap" in o, f"slot refuses a file of another reap's study (user_styles/<other>/research/) - {o.strip()[-160:]}")
    old_root = SL.ROOT if SL else None
    try:
        if SL:
            SL.ROOT = TMP
        pool = os.path.join(TMP, "projects", "_reapprev_zz_any", "pool")
        os.makedirs(pool, exist_ok=True)
        fp = os.path.join(pool, "c1_x.jpg")
        Image.new("RGB", (640, 360), (20, 90, 70)).save(fp)
        c, o = run("slot", SID, "photo", fp, "--name", "Pool Person")
        ok(c != 0 and "_reapprev_" in o, f"...and a file of a preview's build (projects/_reapprev_*: its demo clips) - {o.strip()[-160:]}")
    finally:
        if SL:
            SL.ROOT = old_root
    crop = os.path.join(MEMBER, "crop.png")
    with Image.open(FRAME_REF) as im:                       # a corner (30 %) of a frame of the studied video: no whole frame - the frame
        w, h = im.size                                      # check never looks for one that small (refmatch Z_HMIN 0.6)
        im.crop((0, 0, int(w * 0.3), int(h * 0.3))).save(crop)
    c, o = run("slot", SID, "photo", crop, "--name", "Crop Person")
    ok("not from the studied video" not in o and (c != 0 or re.search(r"(?i)cut out of a frame[^\n]*cannot be checked", o)),
       f"a corner cut out of a studied frame: the check never says the picture is 'not from the studied video(s)' - only that no "
       f"WHOLE frame is, and a part cut out of one cannot be checked ({[x for x in o.splitlines() if 'check' in x][-2:]})")
    ok("[export]" not in o, "...and a slot never prints the export's own lines")
    if c == 0:
        run("slot", SID, "photo", "--clear", "--name", "Crop Person")
    c, o = run("slot", SID, "photo", LOGO, "--name", "Logo Person")
    ok(c == 0 and "not from the studied video" not in o and re.search(r"(?i)cut out of a frame[^\n]*cannot be checked", o),
       f"a member's own picture is taken with the honest note: no whole frame of the studied video(s); a crop cannot be checked "
       f"({[x for x in o.splitlines() if 'check' in x][-2:]})")
    run("slot", SID, "photo", "--clear", "--name", "Logo Person")


# ================================================================================================ 11. the shared preview: never the slots
def s11():
    from studio import addons as A
    sid = "zz_slot_share"
    d = os.path.join(U.DIR, sid)
    os.makedirs(os.path.join(d, "ref"), exist_ok=True)
    shutil.copy(REF, os.path.join(d, "ref", "ref.mp4"))
    th = THEME_PY.replace("zz_borrow_test", sid).replace(
        '    zz_slot_share_title(ctx, 0.0, 2.0, "BORROW TEST")\n    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 2.0))',
        '    zz_slot_share_title(ctx, 0.0, 2.0, "BORROW TEST")\n    zz_slot_share_vs(ctx, 2.0, 2.0, "GTA VI", "GTA V")\n'
        '    zz_slot_share_name(ctx, 4.0, 2.0, "Rob Nelson", "studio head")\n'
        '    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 6.0))')
    open(os.path.join(d, "theme.py"), "w", encoding="utf-8").write(th)
    json.dump({"id": sid, "name": "Slot Share", "niche": "GTA 6 news", "notes": "", "files": ["ref/ref.mp4"], "status": "ready",
               "created": time.time()}, open(os.path.join(d, "request.json"), "w"))
    ok("zz_slot_share_vs(ctx, 2.0" in th, "the fixture: a style whose demo shows the logo + photo devices")
    c1, _ = run("slot", sid, "logo", LOGO, "--name", "GTA VI")
    c2, _ = run("slot", sid, "photo", PHOTO, "--name", "Rob Nelson")
    real_run = subprocess.run

    def fake_run(cmd, *a, **k):                             # the render: a stand-in reel of the page's length (no Chrome in a selftest)
        if isinstance(cmd, (list, tuple)) and "hyperframes" in cmd:
            html_ = open(os.path.join(k.get("cwd") or os.getcwd(), "index.html"), encoding="utf-8").read()
            du = float(re.search(r'data-composition-id="main" data-start="0" data-duration="([\d.]+)"', html_).group(1))
            return real_run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", f"{du:.3f}",
                             "-pix_fmt", "yuv420p", cmd[cmd.index("-o") + 1]], check=True)
        return real_run(cmd, *a, **k)
    old_root, old_out, old_av, old_au = R.ROOT, A.OUT, A.antivirus, A._author
    R.ROOT, A.OUT = os.path.join(TMP, "root"), os.path.join(TMP, "addons_out")
    A.antivirus = lambda path: (False, True, "skipped in the selftest")
    A._author = lambda: "member"                            # (no GitHub call in a selftest)
    os.makedirs(os.path.join(R.ROOT, "projects"), exist_ok=True)
    page = lambda: open(os.path.join(R.ROOT, "projects", f"_reapprev_{sid}", "hf", "index.html"), encoding="utf-8").read()

    def export():
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            p = A.export_style(sid)
        import zipfile
        with zipfile.ZipFile(p) as z:
            return p, set(z.namelist()), json.loads(z.read("manifest.json")), buf.getvalue()
    try:
        subprocess.run = fake_run
        try:
            c3, o3 = run("preview", sid)
        finally:
            subprocess.run = real_run
        logo_f = [x for x in os.listdir(os.path.join(d, "slots")) if x.startswith("logo")]
        ok(c1 == 0 and c2 == 0 and c3 == 0 and logo_f and logo_f[0] in page(),
           f"the member's own preview shows their slot files (the logo on the versus card) - {o3.strip()[-160:]}")
        p, names, man, out = export()
        ok(not names & {"preview.mp4", "poster.jpg"} and "slot" in str(man.get("preview_check")),
           f"the add-on leaves out a preview that shows the member's slot files ({man.get('preview_check')})")
        ok("--no-slots" in out and "slot files" in out, "...and the export says so, with the way to a preview to share (preview --no-slots)")
        rep = A.scan(p)
        ok(rep["ok"] and any("--no-slots" in w for w in rep["warn"]) and not any("belongs to its creator" in w for w in rep["warn"]),
           f"the scan passes it and says the same (never 'that footage belongs to its creator') - {[w[:90] for w in rep['warn']][:3]}")
        subprocess.run = fake_run
        try:
            c4, o4 = run("preview", sid, "--no-slots")
        finally:
            subprocess.run = real_run
        ok(c4 == 0 and logo_f[0] not in page() and "GTA VI" in page(), "preview --no-slots: the reel draws the typeset fallback, no slot file")
        p, names, man, out = export()
        ok({"preview.mp4", "poster.jpg"} <= names, f"...and that preview ships ({man.get('preview_check')})")
    finally:
        subprocess.run = real_run
        R.ROOT, A.OUT, A.antivirus, A._author = old_root, old_out, old_av, old_au


# ================================================================================================ 12. the console on a Windows pipe
def s12():
    """(2026-11-15 review 2) a member's Claude runs app.reaper on Windows through a pipe, which python writes in cp1252: a slot name
    outside it crashed the print AFTER the fill / --clear was done (exit 1, a traceback) and `slots` stopped at it - a real child
    process here, its output that pipe (PYTHONIOENCODING=cp1252: a US / Western Europe PC's, the same on every PC)"""
    sid = "zz_slot_console"
    d = os.path.join(U.DIR, sid)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "theme.py"), "w", encoding="utf-8").write(THEME_PY.replace("zz_borrow_test", sid).replace(
        "SLOTS = {", 'SLOTS = {"map": {"kind": "map", "what": "the map the map devices lay out"},\n         ', 1))
    json.dump({"id": sid, "name": "Slot Console", "niche": "GTA 6 news", "notes": "", "files": [], "status": "running", "stage": "build",
               "pct": 60, "detail": "", "created": time.time()}, open(os.path.join(d, "request.json"), "w"))
    runner = os.path.join(TMP, "run_reaper.py")             # app.reaper's own main() on this test's user_styles/ (never the real one)
    open(runner, "w", encoding="utf-8").write(f"import sys\nsys.path.insert(0, {ROOT!r})\nfrom studio import user_styles as U\n"
                                              f"U.DIR = {U.DIR!r}\nfrom app import reaper as R\nR.main(sys.argv[1:])\n")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
    env["PYTHONIOENCODING"] = "cp1252"

    def cmd(*a):
        p = subprocess.run([sys.executable, "-B", runner, *a], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=ROOT,
                           timeout=600)
        return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

    last = lambda e: e.strip().splitlines()[-1][:100] if e.strip() else ""     # noqa: E731
    names = ("Путин", "Łódź Derby", "Αθήνα", "محمد", "小島秀夫")
    pics = {}
    for k, nm in enumerate(names):
        pics[nm] = os.path.join(MEMBER, f"console_{k}.png")
        Image.new("RGB", (160, 160), (30 + 40 * k, 90, 160)).save(pics[nm])
    res = {nm: cmd("slot", sid, "photo", pics[nm], "--name", nm) for nm in names}
    ok(all(c == 0 and nm in o and "Traceback" not in e for nm, (c, o, e) in res.items()),
       "slot <id> photo <file> --name in Cyrillic / Polish / Greek / Arabic / Japanese through a cp1252 pipe: exit 0 and the name "
       f"printed - never a crash after the fill ({[(c, last(e)) for c, o, e in res.values()]})")
    ok(SL is not None and all(SL.entry(sid, "photo", nm) for nm in names), "...each of them filled")
    c, o, e = cmd("slot", sid, "map", MYMAP, "--credit", "MAP: Карта")
    ok(c == 0 and "MAP: Карта" in o and "Traceback" not in e, f"a map with the credit 'MAP: Карта' (exit {c} {last(e)})")
    c, o, e = cmd("slots", sid)
    ok(c == 0 and all(nm in o for nm in names) and "MAP: Карта" in o and "Traceback" not in e,
       f"slots <id> lists every name and the credit - it stopped at the first one outside cp1252 (exit {c} {last(e)})")
    c, o, e = cmd("slot", sid, "photo", "--clear", "--name", "Путин")
    ok(c == 0 and "Путин" in o and "cleared" in o and "Traceback" not in e and SL is not None and SL.entry(sid, "photo", "Путин") is None,
       f"slot --clear --name 'Путин': cleared and said (exit {c} {last(e)})")
    n0 = sorted(os.listdir(os.path.join(d, "slots")))
    c, o, e = cmd("slot", sid, "photo", pics["محمد"], "--name", "🔥")
    ok(c != 0 and "has no letter or digit" in e and "Traceback" not in e and sorted(os.listdir(os.path.join(d, "slots"))) == n0,
       f"an emoji-only name is refused with its reason - no crash, nothing written ({last(e)})")
    c, o, e = cmd("borrow", sid, "gta_guide:gta_guide_meter", "--as", f"{sid}_meter", "--name", "Счётчик", "--no-frame")
    dp = os.path.join(d, "research", "devices.json")
    dev = next((x for x in json.load(open(dp, encoding="utf-8")).get("devices") or [] if x.get("template") == f"{sid}_meter"),
               None) if os.path.isfile(dp) else None
    ok(c == 0 and "Счётчик" in o and "next:" in o and "Traceback" not in e and dev is not None and dev.get("name") == "Счётчик",
       f"borrow --name 'Счётчик': the device is written, said, and its next step printed (exit {c} {last(e)})")


# ================================================================================================ 13. a slot file's name never ships
def s13():
    """(2026-11-15 review 2) a slot file carries the name of the person / brand it shows (photo-jane-doe.jpg): the export's
    preview_check listed them - the shared manifest, the scan's report and the "[add-on]" GitHub issue named them, while the
    export said the files stay on this PC. Only the member's own console names them."""
    import types
    import zipfile
    from studio import addons as A
    sid = "zz_slot_names"
    d = os.path.join(U.DIR, sid)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "theme.py"), "w", encoding="utf-8").write(THEME_PY.replace("zz_borrow_test", sid))
    json.dump({"id": sid, "name": "Calm Match Desk", "niche": "football news", "notes": "", "files": [], "status": "ready",
               "created": time.time()}, open(os.path.join(d, "request.json"), "w"))
    c1, _ = run("slot", sid, "photo", PHOTO, "--name", "Jane Doe")
    c2, _ = run("slot", sid, "logo", LOGO, "--name", "Acme Studios")
    have = sorted(x for x in os.listdir(os.path.join(d, "slots")) if not x.endswith(".json"))
    ok(c1 == 0 and c2 == 0 and have == ["logo-acme-studios.png", "photo-jane-doe.jpg"], f"the fixture: a person's and a brand's slot file ({have})")
    ff("-f", "lavfi", "-i", "testsrc2=s=640x360:rate=25", "-t", "2", "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
       os.path.join(d, "preview.mp4"))
    ff("-i", os.path.join(d, "preview.mp4"), "-frames:v", "1", "-q:v", "4", os.path.join(d, "poster.jpg"))
    with SL.track() as used:                                # (what app.reaper preview records: the slot files its templates drew)
        SL.file(sid, "photo", "Jane Doe")
        SL.file(sid, "logo", "Acme Studios")
    A.note_preview_sources(d, A.demo_fingerprint(d), slots=sorted(used))
    words = ("jane-doe", "acme-studios", "jane doe", "acme studios")
    leak = lambda s: [w for w in words if w in str(s).lower()]  # noqa: E731
    calls, real_run = [], subprocess.run
    old = (A.OUT, A.antivirus, A._author, tempfile.tempdir)
    A.OUT, A._author = os.path.join(TMP, "addons_out_names"), (lambda: "member")
    A.antivirus = lambda path: (False, True, "skipped in the selftest")
    tempfile.tempdir = os.path.join(TMP, "gh_tmp")          # (submit's base64 copy of the package)
    os.makedirs(tempfile.tempdir, exist_ok=True)

    def fake_gh(cmd_, *a, **k):                             # gh is never run: its calls are recorded
        if isinstance(cmd_, (list, tuple)) and cmd_ and cmd_[0] == "gh":
            calls.append(list(cmd_))
            return types.SimpleNamespace(returncode=0, stderr="", stdout="https://gist.github.com/zz/0\n" if cmd_[1:2] == ["gist"]
                                         else "https://github.com/zz/zz/issues/0\n")
        return real_run(cmd_, *a, **k)
    try:
        for tag in ("with the record of what the preview drew", "a preview made before that record (any slot file keeps it home)",
                    "a record made before it noted the slot files (no 'slots' in it)"):
            if tag.startswith("a preview made"):
                os.remove(os.path.join(d, "research", "preview_src.json"))
            elif tag.startswith("a record made"):           # (2026-11-12 .. f49a75f: the record held no "slots")
                A.note_preview_sources(d, A.demo_fingerprint(d))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                p = A.export_style(sid, description="A calm football news desk.")
            with zipfile.ZipFile(p) as z:
                man, names = json.loads(z.read("manifest.json")), set(z.namelist())
            ok(not names & {"preview.mp4", "poster.jpg"} and "your own slot files" in str(man.get("preview_check")) and not leak(json.dumps(man)),
               f"{tag}: the preview stays home and the shared manifest names no slot file ({man.get('preview_check')})")
            ok("photo-jane-doe.jpg" in buf.getvalue() and "logo-acme-studios.png" in buf.getvalue(),
               "...the member's own console names them (what stays home)")
            rep = A.scan(p)
            ok(rep["ok"] and not leak(rep["block"] + rep["warn"]), f"...nor does the scan's report ({[w[:110] for w in rep['warn']][:2]})")
            # (2026-11-15 review 3) the ADVICE: the slot reason of a preview made before the record held a "; " of its own, and the
            # export + the scan split the reasons at "; " - its second half was read as a studied-video reason: "that footage belongs
            # to its creator ... put clips you may share in demo_src/ ... keep=preview" for a style with no demo clip at all
            say = buf.getvalue() + " | " + " | ".join(rep["warn"])
            nos = f"To share a preview: python -m app.reaper preview {sid} --no-slots"
            wrong = [w for w in ("belongs to its creator", "demo_src/", "keep=preview") if w in say]
            ok(nos in buf.getvalue() and any(nos in w for w in rep["warn"]) and not wrong
               and not re.findall(rf"python -m app\.reaper preview {sid}(?! --no-slots)(?! afterwards)", say),
               f"...the export's and the scan's next step is exactly the --no-slots preview - never a studied video's advice ({wrong})")
            calls.clear()
            subprocess.run = fake_gh
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    A.submit(p)
            finally:
                subprocess.run = real_run
            iss = next((c for c in calls if c[1:3] == ["issue", "create"]), None)
            body = iss[iss.index("--body") + 1] if iss else ""
            ok(iss is not None and "preview_check" in body and not leak(body), f"...nor the GitHub issue submit files ({leak(body)})")
    finally:
        subprocess.run = real_run
        A.OUT, A.antivirus, A._author, tempfile.tempdir = old


# ================================================================================================ 14. the next step leads to a preview that ships
def s14():
    """(2026-11-15 review 2) a style with slot files whose demo clip was cut from the studied video (app.reaper clips: the usual
    case): the export said only the slot reason, then - after `preview --no-slots` - "run python -m app.reaper preview <id>", which
    drew the member's files again, so the next export left the preview out again (a wasted render on a battery PC). Every next step
    now says `--no-slots`, and the export says both reasons at once. (The renders are faked: the demo clip re-encoded, the record
    written the way app.reaper preview writes it.)"""
    import zipfile
    from studio import addons as A
    sid = "zz_slot_loop"
    d = os.path.join(U.DIR, sid)
    for sub in ("ref", "demo_src"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    shutil.copy(REF, os.path.join(d, "ref", "ref.mp4"))
    open(os.path.join(d, "theme.py"), "w", encoding="utf-8").write(THEME_PY.replace("zz_borrow_test", sid))
    json.dump({"id": sid, "name": "Slot Loop", "niche": "GTA 6 news", "notes": "", "files": ["ref/ref.mp4"], "status": "ready",
               "created": time.time()}, open(os.path.join(d, "request.json"), "w"))

    def cut(src, out, a, n):                                # (what app.reaper clips does, smaller)
        ff("-ss", str(a), "-t", str(n), "-i", src, "-an", "-vf", "scale=1280:720", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
           "-pix_fmt", "yuv420p", out)
    cut(REF, os.path.join(d, "demo_src", "a.mp4"), 3, 3)    # the Reaper's demo clip, cut from the studied video
    c0, _ = run("slot", sid, "logo", LOGO, "--name", "GTA 6")

    def made(no_slots):                                     # what python -m app.reaper preview <id> [--no-slots] leaves behind
        fp = A.demo_fingerprint(d)
        with SL.track(off=no_slots) as used:
            SL.file(sid, "logo", "GTA 6")                   # (the versus template's own call during the build)
        ff("-i", os.path.join(d, "demo_src", "a.mp4"), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-pix_fmt", "yuv420p",
           os.path.join(d, "preview.mp4"))
        ff("-ss", "1", "-i", os.path.join(d, "preview.mp4"), "-frames:v", "1", "-q:v", "4", os.path.join(d, "poster.jpg"))
        A.note_preview_sources(d, fp, slots=sorted(used))
        return sorted(used)

    def export():
        buf, man, names, err, rep = io.StringIO(), {}, set(), "", {}
        with contextlib.redirect_stdout(buf):
            try:
                p = A.export_style(sid, description="x.")
            except SystemExit as e:
                p, err = None, str(e)
        if p:
            with zipfile.ZipFile(p) as z:
                man, names = json.loads(z.read("manifest.json")), set(z.namelist())
            rep = A.scan(p)
        return man, names, buf.getvalue(), err, rep
    nos = f"python -m app.reaper preview {sid} --no-slots"
    plain = lambda s: re.findall(rf"python -m app\.reaper preview {sid}(?! --no-slots)(?! afterwards)", s)   # noqa: E731
    warns = lambda rep: " | ".join(rep.get("warn") or [])                                                      # noqa: E731
    old = (A.OUT, A.antivirus, A._author)
    A.OUT, A._author = os.path.join(TMP, "addons_out_loop"), (lambda: "member")
    A.antivirus = lambda path: (False, True, "skipped in the selftest")
    try:
        u1 = made(False)
        man, names, out, err, rep = export()
        pc = str(man.get("preview_check"))
        ok(c0 == 0 and u1 == ["logo:logo-gta-6.png"] and not names & {"preview.mp4", "poster.jpg"} and "your own slot files" in pc
           and "clips of the video you studied (demo_src/a.mp4)" in pc,
           f"export 1 (the preview draws the member's logo; its demo clip is cut from the studied video): BOTH reasons at once ({pc})")
        ok("preview.mp4 itself shows the video you studied" in pc, "...and the render itself is frame-checked too (it is not older than "
           "its demo clips): every reason the next export would find, in this one")
        ok(nos in out and "demo_src/" in out and not plain(out),
           f"...its next step: clips the member may share in demo_src/, then {nos} ({plain(out)})")
        ok(rep.get("ok") and nos in warns(rep) and "demo_src/" in warns(rep) and not plain(warns(rep)), "...the scan says the same")
        u2 = made(True)
        man, names, out, err, rep = export()
        pc = str(man.get("preview_check"))
        ok(u2 == [] and pc.startswith("left out: it shows clips of the video you studied") and "slot" not in pc,
           f"export 2 (after preview --no-slots): left out for the studied video's clip ({pc[:90]})")
        ok(nos in out and not plain(out), f"...and its next step remakes the preview with --no-slots - a plain `preview <id>` draws the "
                                          f"logo again and the next export leaves it out again ({plain(out)})")
        ok(rep.get("ok") and nos in warns(rep) and not plain(warns(rep)), f"...the scan too ({plain(warns(rep))})")
        other = os.path.join(TMP, "other.mp4")              # footage the member may share
        ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:rate=25", "-t", "6", "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt",
           "yuv420p", other)
        os.remove(os.path.join(d, "demo_src", "a.mp4"))
        cut(other, os.path.join(d, "demo_src", "a.mp4"), 1, 3)
        man, names, out, err, rep = export()                # (the clip replaced, the render skipped)
        ok("older than the demo clips" in err and nos in err and not plain(err), f"the stale-preview stop says --no-slots too ({err[-150:]})")
        open(os.path.join(d, "demo_src", "bad.mp4"), "wb").write(open(other, "rb").read()[:3000])   # a demo clip that cannot be read
        made(True)
        man, names, out, err, rep = export()
        ok(A._only_unchecked(str(man.get("preview_check"))) and nos in out and not plain(out) and nos in warns(rep)
           and not plain(warns(rep)), f"a demo clip the frame check cannot read: 'make the preview again' says --no-slots (the export + "
                                      f"the scan) ({man.get('preview_check')})")
        os.remove(os.path.join(d, "research", "preview_src.json"))   # (2026-11-15 review 3) the same preview with no record of what it
        man, names, out, err, rep = export()                # drew: the slot files keep it home ("it may show ...") - and the clip
        pc, say = str(man.get("preview_check")), out + " | " + warns(rep)
        ok(not err and "may show your own slot files" in pc and "demo_src/bad.mp4" in pc and "Cut that demo clip again" in out
           and "Cut that demo clip again" in warns(rep) and nos in out and nos in warns(rep) and "belongs to its creator" not in say
           and not plain(say), f"...the same preview with no record of what it drew: still 'cut that demo clip again, make the preview "
                               f"again ({nos})' in the export and the scan - the slot reason's own '; ' read as a studied-video reason "
                               f"gave 'that footage belongs to its creator' (review 3) ({err or pc[:150]})")
        os.remove(os.path.join(d, "demo_src", "bad.mp4"))
        made(True)
        man, names, out, err, rep = export()
        ok({"preview.mp4", "poster.jpg"} <= names and str(man.get("preview_check")).startswith("kept"),
           f"...and the --no-slots preview of clips the member may share ships ({man.get('preview_check')})")
    finally:
        A.OUT, A.antivirus, A._author = old


# ================================================================================================ 15. the preview's reasons one by one
def s15():
    """(2026-11-15 review 3) the export keeps the preview's reasons one by one in the manifest and the scan reads them as they are -
    never the preview_check text split at "; " (a slot reason's own "; ", a demo clip named with one). Hand-made packages: no frame
    check, no render"""
    from studio import addons as A
    old = (A.OUT, A.antivirus)
    A.OUT, A.antivirus = os.path.join(TMP, "addons_out_hand"), (lambda path: (False, True, "skipped in the selftest"))
    base = {"name": "Hand Made", "kind": "style", "version": "1.0", "author": "member", "description": "A look.", "own_slots": True}

    def warn(i, **m):
        with contextlib.redirect_stdout(io.StringIO()):
            return " | ".join(A.scan(A._pack(dict(base, id=f"zz_hand_{i}", **m), {"theme.py": b"THEME = {}\nSTYLE = {}\n"}))["warn"])
    try:
        unc = f"the demo clip demo_src/take; 2.mp4 {A.UNCHECKED}"
        w = warn(1, preview_check=f"left out: {unc}", preview_why=[unc])
        ok("make the preview again (python -m app.reaper preview zz_hand_1 --no-slots)" in w and "belongs to its creator" not in w,
           f"a demo clip whose name holds '; ' that could not be checked: ONE reason - 'make the preview again', never 'that footage "
           f"belongs to its creator' ({w[:220]})")
        w = warn(2, preview_check="left out: it may show your own slot files (made before the preview noted which ones it draws; 1 in "
                                  "slots/) - they stay on this PC")
        ok("older version of the tool" in w and "belongs to its creator" not in w and "demo_src/" not in w,
           f"a package from the 2026-11-15 export before the reasons were kept one by one (its slot reason holds a '; '): 'update and "
           f"export again' - never a studied video's advice it cannot be sure of ({w[:220]})")
        w = warn(3, preview_check="left out: it shows clips of the video you studied (a.mp4); preview.mp4 itself shows the video you "
                                  "studied")
        ok("belongs to its creator" in w and "demo_src/" in w and "--no-slots" in w,
           f"a package from an export before the slot reason (its reasons joined with '; '): the studied video's advice as before ({w[:160]})")
    finally:
        A.OUT, A.antivirus = old


ONLY = [a for a in sys.argv[1:] if re.fullmatch(r"\d+b?", a)]   # (tools/reaper_borrow_selftest.py 12 14: those sections only)
for t, f in (("0. premises", s0), ("1. find: the catalog searched for what the device does", s1), ("2. add: theme glue + devices.json", s2),
             ("3. colours + fonts: the style's own", s3), ("4. check / done accept a borrowed device", s4),
             ("5. slots: the member's own files", s5), ("5b. a real plan through hf_build", s5b), ("6. nothing from the reference", s6),
             ("7. the docs", s7), ("8. (2026-11-15 review) borrow never edits a built-in style or an installed add-on", s8),
             ("9. (2026-11-15 review) slot names in any script", s9), ("10. (2026-11-15 review) the slot guard says what it checked", s10),
             ("11. (2026-11-15 review) a shared preview never shows the member's slot files", s11),
             ("12. (2026-11-15 review 2) the slot / borrow console on a Windows pipe: any script, never a crash", s12),
             ("13. (2026-11-15 review 2) a slot file's name never ships: the manifest, the scan, the GitHub issue", s13),
             ("14. (2026-11-15 review 2) a style with slot files: the next step leads to a preview that ships", s14),
             ("15. (2026-11-15 review 3) the scan reads the preview's reasons one by one, never a text split at '; '", s15)):
    if ONLY and t.split(".")[0] not in ONLY:
        continue
    section(t, f)

AFTER = _listing()
ok(AFTER == BEFORE, "the real user_styles/ folder is untouched")
shutil.rmtree(TMP, ignore_errors=True)
if FAILED:
    print(f"\nFAILED: {len(FAILED)} of {N[0]}")
    for x in FAILED:
        print("  - " + x)
    raise SystemExit(1)
print(f"ALL OK ({N[0]} checks)")
