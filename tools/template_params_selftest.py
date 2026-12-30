"""A template picture that is no file never stops a render part (2026-11-15, bugs mwgbt1te parts 1-2 + mwfjey50 part 1): the built-in
pack Parallax Archive, whose planner wrote 'park_still.jpg' / 'medical exam room photo' where a picture goes (FileNotFoundError,
"Composition failed for part 4"), and a member's reaped style whose cards take src2 / src3 = "media:<shot id>" (FileNotFoundError:
'media:46' - 14 of that member's 47 refs pointed at shots that became cards).
  1. BUILD (studio/hf_build.py): "media:<id>" resolved in EVERY key a template takes (+ flat lists of them); a picture that is no file
     (a missing path, a description, a "<placeholder>", a card shot's id) is left out - or the shot's own picture (bg / src / b /
     into) / the shot before's (a / under, also across a render part) instead - and the build log says so; Parallax Archive's scene
     dicts (a / b: bg, layers[].src, fg) and layers lists the same way; ft_stat's a / b and a member's text a / b stay words; a
     required picture left with nothing skips the template; _resolve_paths leaves out a top-level file found nowhere (its WARNING
     says so); a template that still raises OSError / ValueError is skipped, its elements rolled back, and the part builds.
  2. PLAN (studio/plan_gemini.check_template, the member / pack branch): a picture that is no file is left out with a 'tparams'
     note; a member's "media:<id>" is kept only for a shot whose footage is on disk, as this shot's own copy (mapping._media_ok, any
     picture key now - src2 too) - a pack's own "media:<id>" stays as written (bed / other / pops / drop, Teal Dossier's stage cards:
     2026-11-15 review); the style catalog shows a member template's docstring without its "media:<shot id>" ask - only those
     words go: a member style's notes keep every template line (a NICHE MATCH copy of Teal Dossier, 2nd review); the Parallax
     Archive / Deep Wild / Apex Tier planner texts carry no picture placeholders.
  4. PARALLAX ARCHIVE'S SCENE GRAMMAR (2026-11-15 review): a transition runs from the scene the shot before ends on (still, cut-out,
     title, camera move) into the scene of the shot after it, the occluder's src is never filled, the push-in dives from the prop's
     document into the shot after it, a prop on a clip is not drawn (fn.pic_fill / fn.pic_scene, hf_build._pic_rule).
No network, no render (hf_build writes the page only), temp projects under projects/ (removed after).
  .venv\\Scripts\\python.exe tools\\template_params_selftest.py   -> "ALL OK (N checks)" or the failed checks (exit 1)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, functools, io, json, os, re, shutil, subprocess, sys, wave  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from PIL import Image                                                 # noqa: E402
from studio import hf_build as HB, motion as M, plan_gemini as PG, plan_agents as PA, mapping as MP, styles as S   # noqa: E402
from studio import user_styles as US                                  # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


SLUG = "zz_template_params_test"
PD = os.path.join("projects", SLUG)
PART = PD + "_p2"
PA_SLUG = "zz_template_params_pa"                                    # (4. Parallax Archive's scene grammar)
PA_D = os.path.join("projects", PA_SLUG)
PA_PART = PA_D + "_p2"
GOT, REC = [], []
# a member's reaped style (its theme.py lives in user_styles/<id>/: compiled on that path, the way user_styles loads it)
MEMBER = '''
def zzp_cards(ctx, t0, dur, title="", src=None, src2=None, src3=None):
    """Three framed pictures over the shot. src2 / src3 = "media:<shot id>" of the shots before."""
    GOT.append(("cards", src, src2, src3))
    for p in (src, src2, src3):
        if p:
            ctx.media(p)
    ctx.clip('<div class="zzpc">CARDS</div>', t0, dur, 12)


def zzp_boom(ctx, t0, dur, title=""):
    """draws, then stops on a file it needs"""
    ctx.clip('<div class="zzboom">HALF</div>', t0, dur, 12)
    ctx.js.append("/*zzboom*/")
    raise FileNotFoundError(2, "No such file or directory", "missing_texture.png")


def zzp_val(ctx, t0, dur, value="1"):
    """stops on a value"""
    ctx.clip('<div class="zzval">x</div>', t0, dur, 12)
    raise ValueError("could not convert string to float: 'about 3,000'")


def zzp_snd(ctx, t0, dur, title="", sound=None):
    """a reaped style's clip sound (a project file)"""
    GOT.append(("snd", sound))
    if sound:
        ctx.media(sound)
    ctx.clip('<div class="zzsnd">S</div>', t0, dur, 12)


def zzp_need(ctx, t0, dur, img, title=""):
    """a required picture"""
    GOT.append(("need", img))
    ctx.clip('<div class="zzneed">N</div>', t0, dur, 12)


def zzp_jump(ctx, t0, dur, text="", a="", b=""):
    """a time jump: a / b are words here"""
    GOT.append(("jump", a, b))
    ctx.clip('<div class="zzjump">J</div>', t0, dur, 12)


def zzp_colour(ctx, t0, dur, title="", bg="#000000"):
    """a colour card"""
    GOT.append(("colour", bg))


def zzp_row(ctx, t0, dur, items=None):
    """a card row that reads each item's picture straight from it (a member's gta_dinamico_cards, bug mwux6b5c)"""
    GOT.append(("row", [it["i"]["src"] for it in (items or [])]))
    for it in items or []:
        ctx.media(it["i"]["src"])
    ctx.clip('<div class="zzrow">ROW</div>', t0, dur, 12)


def zzp_rowl(ctx, t0, dur, cards=None):
    """a card row of [picture, label] rows"""
    GOT.append(("rowl", [tuple(c) for c in (cards or [])]))
    for c in cards or []:
        ctx.media(c[0])
    ctx.clip('<div class="zzrowl">ROWL</div>', t0, dur, 12)


def zzp_div(ctx, t0, dur, items=None):
    """an average over its items - none: ZeroDivisionError"""
    ctx.clip(f'<div class="zzdiv">{sum(len(str(x)) for x in items or []) / len(items or [])}</div>', t0, dur, 12)
'''
UNS = {"GOT": GOT, "__name__": "user_style_zzp"}
exec(compile(MEMBER, os.path.join(ROOT, "user_styles", "zzp", "theme.py"), "exec"), UNS)
MINE = ("zzp_cards", "zzp_boom", "zzp_val", "zzp_snd", "zzp_need", "zzp_jump", "zzp_colour", "zzp_row", "zzp_rowl", "zzp_div")
PACKS = ("parallax_archive_prop", "parallax_archive_dolly", "parallax_archive_layers", "parallax_archive_occluder", "ft_stat",
         "parallax_archive_title", "parallax_archive_statement", "parallax_archive_pushin")
REAL = {n: getattr(M, n) for n in PACKS}


def recorder(name, fn):
    @functools.wraps(fn)
    def w(*a, **k):
        REC.append((name, dict(k)))
        return fn(*a, **k)
    return w


def pic(path, colour, png=False):
    Image.new("RGB", (640, 360), colour).save(path, "PNG" if png else "JPEG")


def page_and_log():
    shutil.rmtree(os.path.join(PD, "hf"), ignore_errors=True)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            HB.build(SLUG)
        except Exception as e:                                     # noqa: BLE001 - before the fix: FileNotFoundError, the part stopped
            print(f"BUILD STOPPED {type(e).__name__}: {e}")
    p = os.path.join(PD, "hf", "index.html")
    return (open(p, encoding="utf-8").read() if os.path.exists(p) else ""), out.getvalue()


def rec(name, n=0):
    """the n-th call of a recorded pack template: its keyword arguments ({} when it was not called)"""
    got = [k for x, k in REC if x == name]
    return got[n] if len(got) > n else {}


def json_examples(text):
    """each {...} a planner text's lines carry (braces single, the examples' ",..." filler out) -> [(the object, parses as JSON)]"""
    out = []
    for ln in text.replace("{{", "{").replace("}}", "}").split("\n"):
        depth, at = 0, 0
        for i, ch in enumerate(ln):
            if ch == "{":
                at = i if not depth else at
                depth += 1
            elif ch == "}" and depth:
                depth -= 1
                if not depth:
                    o = re.sub(r",\s*\.\.\.\s*(?=[\]}])", "", ln[at:i + 1])
                    try:
                        json.loads(o); out.append((o, True))
                    except ValueError:
                        out.append((o, False))
    return out


def fragments(text):
    """lines a cut left in pieces: starting with '..' / a closing bracket / a comma, or with an empty JSON slot ('{,' ',}' ',,')"""
    return [ln for ln in text.split("\n") if re.match(r"\s*(\.\.(?!\.)|[\]},])", ln)
            or re.search(r"[\[{,]\s*,|,\s*[\]}]", re.sub(r",\s*\.\.\.\s*(?=[\]}])", "", ln))]


absf = lambda i, ext="jpg": os.path.abspath(os.path.join(PD, "media", f"shot_{i}.{ext}"))
same = lambda a, b: isinstance(a, str) and isinstance(b, str) and os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))
try:
    for d in (PD, PART):
        shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(PD, "media")); os.makedirs(os.path.join(PD, "pool")); os.makedirs(PART)
    for n in MINE:
        setattr(M, n, UNS[n])
    for n in PACKS:
        setattr(M, n, recorder(n, REAL[n]))
    with wave.open(os.path.join(PD, "voice.wav"), "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000); w_.writeframes(b"\0\0" * 16000 * 46)
    files = {}
    for i in range(1, 19):
        if i == 4:
            continue                                                 # shot 4 found nothing: a card
        ext = "png" if i == 2 else "jpg"
        pic(os.path.join(PD, "media", f"shot_{i}.{ext}"), ((i * 37) % 255, (i * 71) % 255, (i * 13) % 255), png=ext == "png")
        files[i] = f"media/shot_{i}.{ext}"
    T = lambda tp: dict(tp, on_cut=True)
    PLAN = [(1, 0, None),
            (2, 3, T({"type": "parallax_archive_prop", "src": "park_still.jpg"})),
            (3, 6, T({"type": "parallax_archive_dolly", "a": "park_still.jpg", "b": "medical exam room photo"})),
            (4, 9.5, T({"type": "zzp_need", "img": "a photo of the ship"})),
            (5, 12, T({"type": "zzp_cards", "title": "Three", "src2": "media:1", "src3": "media:4"})),
            (6, 15, T({"type": "zzp_boom", "title": "Boom"})),
            (7, 18, T({"type": "parallax_archive_dolly", "a": {"bg": "missing_scene.jpg", "layers": [{"src": "nope.png", "depth": 1.2}],
                                                              "fg": "nope_fg.png"}, "b": {"bg": "media:3", "fg": "smoke"}})),
            (8, 21.5, T({"type": "parallax_archive_layers", "bg": "<still>", "layers": [{"src": "gone.png"}, "media:2"], "fg": "fog photo",
                         "split": False})),
            (9, 24, T({"type": "zzp_snd", "title": "Call", "sound": "pool/missing_call.mp3"})),
            (10, 27, T({"type": "zzp_val", "value": "about 3,000"})),
            (11, 30, T({"type": "parallax_archive_occluder", "a": "media:999", "b": "media:11"})),
            (12, 33, T({"type": "ft_stat", "a": "1,200", "b": "2,400", "unit": "km"})),
            (13, 36, T({"type": "zzp_jump", "text": "Later", "a": "BEFORE", "b": "AFTER"})),
            (14, 39, T({"type": "zzp_colour", "title": "x", "bg": "#123456"})),
            (15, 40, T({"type": "zzp_row", "items": [{"i": {"src": "media:1"}, "label": "A", "sub": None},
                                                     {"i": {"src": "media:4"}, "label": "B"},
                                                     {"i": {"src": "media:3"}, "label": "C"}]})),   # (bug mwux6b5c)
            (16, 41.5, T({"type": "zzp_row", "items": [{"i": {"label": "A"}}, {"i": {"label": "B"}}]})),
            (17, 43, T({"type": "zzp_rowl", "cards": [["media:1", "A"], ["media:4", "B"]]})),
            (18, 44.5, T({"type": "zzp_div", "items": []}))]
    shots = []
    for i, st_, tp in PLAN:
        s_ = {"id": i, "start": float(st_), "kind": "image" if i != 4 else "video", "queries": ["x"], "must_show": "x", "overlays": []}
        if tp:
            s_["template"] = tp
        shots.append(s_)
    json.dump({"subject": "Parallax test", "motion": True, "theme": "parallax_archive", "style": "parallax_archive", "cuts_only": True,
               "burns": 0, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": shots},
              open(os.path.join(PD, "plan.json"), "w", encoding="utf-8"))
    reg = {str(i): {"platform": "web-image", "file": f, "kind": "image", "title": f"still {i}"} for i, f in files.items()}
    reg["4"] = {"platform": "none", "file": None, "kind": "card"}
    json.dump(reg, open(os.path.join(PD, "sources.json"), "w", encoding="utf-8"))
    json.dump({"duration": 46.0, "audio": os.path.join(PD, "voice.wav"),
               "words": [{"w": w, "s": s, "e": s + 0.3} for w, s in (("the", 0.5), ("park", 3.4), ("then", 6.4), ("ship", 9.9),
                                                                      ("three", 12.4), ("boom", 15.4), ("later", 36.4))]},
              open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))

    print("1. the build: every template picture a real file, or left out / the shot's own / the shot before's")
    page, log = page_and_log()
    stop = (re.findall(r"BUILD STOPPED.*", log) or ["built"])[0][:160]
    ok("BUILD STOPPED" not in log and page, f"the page builds ({stop})")
    ok(same(rec("parallax_archive_prop").get("src"), absf(2, "png"))
       and "shot 2: its src 'park_still.jpg' not found - the shot's own footage instead" in log,
       "Parallax Archive's prop with src 'park_still.jpg' (found nowhere): the shot's own still, said in the build log")
    d3 = rec("parallax_archive_dolly")
    ok(same(d3.get("a"), absf(2, "png")) and same(d3.get("b"), absf(3))
       and "shot 3: its a 'park_still.jpg' not found - the shot before's picture instead" in log
       and "shot 3: its b 'medical exam room photo' not found - the shot's own footage instead" in log,
       "its dolly: a 'park_still.jpg' -> the shot before's still, b 'medical exam room photo' (search words) -> its own")
    c5 = [g for g in GOT if g[0] == "cards"]
    ok(len(c5) == 1 and same(c5[0][1], absf(5)) and same(c5[0][2], absf(1)) and c5[0][3] is None
       and "shot 5: its src3 'media:4' not found - left out" in log,
       f"a member's card: src2 'media:1' is shot 1's file, src3 'media:4' (a card shot: no file) left out, said ({c5})")
    ok("WARNING shot 6: zzp_boom skipped - FileNotFoundError" in log and "zzboom" not in page and "/*zzboom*/" not in page
       and "zzpc" in page, "a template that still raises OSError is skipped (what it drew rolled back), the part builds on")
    ok("WARNING shot 10: zzp_val skipped - ValueError" in log and "zzval" not in page, "...a ValueError the same way")
    d7 = rec("parallax_archive_dolly", 1)
    a7, b7 = d7.get("a") or {}, d7.get("b") or {}
    ok(isinstance(a7, dict) and same(a7.get("bg"), absf(6)) and not a7.get("layers") and "fg" not in a7
       and isinstance(b7, dict) and same(b7.get("bg"), absf(3)) and b7.get("fg") == "smoke",
       f"scene dicts: a's bg found nowhere -> the shot before's still, its missing layer / fg PNG out; b's bg 'media:3' resolved, "
       f"its fg 'smoke' kept ({a7}, {b7})")
    l8 = rec("parallax_archive_layers")
    ok(same(l8.get("bg"), absf(8)) and len(l8.get("layers") or []) == 1 and same((l8.get("layers") or [""])[0], absf(2, "png"))
       and "fg" not in l8 and "shot 8: its layers 'gone.png' not found - left out" in log and "shot 8: its fg 'fog photo' not found" in log,
       f"a '<still>' bg -> its own still; a layer found nowhere out, a 'media:2' layer resolved; fg 'fog photo' out ({l8})")
    ok(("snd", None) in GOT and "WARNING shot 9: zzp_snd sound='pool/missing_call.mp3'" in log and "left out" in
       (re.findall(r"WARNING shot 9: zzp_snd sound=[^\n]*", log) or [""])[0],
       "_resolve_paths: a top-level file found nowhere is left out before the call - its WARNING now says so (it said 'shows without "
       "it' while the value went through)")
    o11 = rec("parallax_archive_occluder")
    ok(same(o11.get("a"), absf(10)) and same(o11.get("b"), absf(11)) and "shot 11: its a 'media:999' not found - the shot before's picture instead"
       in log, "a 'media:999' (no such shot) on a scene a: the shot before's still")
    f12 = rec("ft_stat")
    ok(f12.get("a") == "1,200" and f12.get("b") == "2,400" and getattr(REAL["ft_stat"], "text_params", ()) == ("a", "b") and "1,200" in page,
       f"ft_stat's a / b are its numbers (fn.text_params): never taken for pictures ({f12})")
    ok(("jump", "BEFORE", "AFTER") in GOT, "a member template's text a / b stay words")
    ok("shot 4: zzp_need skipped - no img" in log and not any(g[0] == "need" for g in GOT),
       "a required picture left with nothing (a card shot, a description): the template is skipped, the shot keeps what it has")
    ok("'media:999' not found" in log and "Composition" not in log, "(every change is said in the build log)")
    r15 = [g for g in GOT if g[0] == "row"]
    ok(len(r15) == 1 and len(r15[0][1]) == 2 and same(r15[0][1][0], absf(1)) and same(r15[0][1][1], absf(3))
       and "shot 15: its items item(s) with 'media:4' - no file now: left out" in log,
       f"(bug mwux6b5c) a member's card row: items[].i.src 'media:1' / 'media:3' are those shots' files (the item with a null field "
       f"kept), the item with 'media:4' (a card shot: no file) left out, said ({r15})")
    ok("WARNING shot 16: zzp_row skipped - KeyError" in log and "BUILD STOPPED" not in log and "zzrow" in page,
       "(bug mwux6b5c) a card row whose items have no picture (KeyError 'src') is skipped - the render builds on")
    r17 = [g for g in GOT if g[0] == "rowl"]
    ok(len(r17) == 1 and len(r17[0][1]) == 1 and same(r17[0][1][0][0], absf(1)) and r17[0][1][0][1] == "A"
       and "shot 17: its cards item(s) with 'media:4' - no file now: left out" in log,
       f"(bug mwux6b5c) a [picture, label] row whose picture has no file goes as a whole - never a label taken for a picture ({r17})")
    ok("WARNING shot 18: zzp_div skipped - ZeroDivisionError" in log and "BUILD STOPPED" not in log,
       "(bug mwux6b5c) a member template that raises anything else (ZeroDivisionError) is skipped too")

    print("   a render part: the shot before is in the main project")
    json.dump({"shots": [dict(x, start=float(x["start"]) - 18.0) for x in shots[6:9]]}, open(os.path.join(PART, "plan.json"), "w", encoding="utf-8"))
    json.dump({k: v for k, v in reg.items() if k in ("7", "8", "9")}, open(os.path.join(PART, "sources.json"), "w", encoding="utf-8"))
    sb = getattr(HB, "_shot_before", None)
    pshots = json.load(open(os.path.join(PART, "plan.json"), encoding="utf-8"))["shots"]
    got_sb = sb(PART, pshots, 7) if sb else None
    ok(sb is not None and same(got_sb, os.path.join(PD, "media", "shot_6.jpg")) and sb(PD, shots, 1) is None and sb(PD, shots, 5) is None,
       f"the shot before a part's first shot comes from the main project; the video's first shot / a card before: none ({got_sb})")

    print("2. plan time: check_template's member / pack branch")
    st_pa = S.get("parallax_archive")
    utpl = set(US.template_names()) | set(MINE)
    notes = []
    note = lambda kind, msg: notes.append((kind, msg))
    tp, need = PG.check_template({"type": "parallax_archive_prop", "src": "park_still.jpg", "under": "<previous still>",
                                  "place": [330, 70, 1260, -1.2]}, st_pa, 12.0, note, None, utpl)
    ok(tp == {"type": "parallax_archive_prop", "place": [330, 70, 1260, -1.2]} and sum(1 for k, m in notes if k == "tparams" and "left out" in m) >= 2,
       f"a pack template's 'park_still.jpg' / '<previous still>' (no file) left out with a 'tparams' note ({tp}; {notes})")
    notes.clear()
    tp, need = PG.check_template({"type": "parallax_archive_dolly", "a": "medical exam room photo", "b": "pool/nope.jpg", "fg": "smoke"},
                                 st_pa, 6.0, note, None, utpl)
    ok(tp == {"type": "parallax_archive_dolly", "fg": "smoke"} and len([m for k, m in notes if k == "tparams"]) == 2,
       f"...its a / b (search words, a name found nowhere) too - its fg 'smoke' stays ({tp})")
    notes.clear()
    tp, need = PG.check_template({"type": "deep_wild_specimen", "src": "<drawing on white / cut-out PNG / photo of the animal>",
                                  "label": "GIANT SQUID"}, S.get("deep_wild"), 3.0, note, None, utpl)
    ok(tp == {"type": "deep_wild_specimen", "label": "GIANT SQUID"} and notes and notes[0][0] == "tparams",
       "Deep Wild's '<drawing ...>' src placeholder left out (the shot's own footage fills it)")
    notes.clear()
    own1 = os.path.join(PD, "media", "shot_1.jpg").replace(os.sep, "/")
    st_u = {"id": "zzp", "user": True, "planner": "zzp_cards zzp_colour zzp_jump"}
    tp, need = PG.check_template({"type": "zzp_cards", "src": own1, "src2": "media:1", "title": "media:2"}, st_u, 12.0, note, None, utpl)
    ok(tp == {"type": "zzp_cards", "src": own1} and len(notes) == 2 and all(k == "tparams" for k, m in notes),
       f"a member template's 'media:<id>' while the plan is made (no footage known yet) left out, said; a real file stays ({tp}; {notes})")
    notes.clear()
    try:
        tp, need = PG.check_template({"type": "zzp_cards", "src2": "media:1", "src3": "media:4"}, st_u, 12.0, note, None, utpl,
                                     project={"root": PD, "src": reg, "sid": 5})
    except TypeError as e:                                           # (before the fix: no project argument)
        tp, need = {"error": str(e)}, None
    cp2 = os.path.join(PD, "media", "shot_5_src2.jpg")
    ok(tp.get("src2") == cp2.replace(os.sep, "/") and os.path.isfile(cp2) and "src3" not in tp
       and any("src3 'media:4' left out (that shot has no footage on disk)" in m for k, m in notes),
       f"...in the graphics merge (footage on disk): src2 'media:1' becomes this shot's OWN copy, src3 of a card shot left out ({tp})")
    notes.clear()
    cards = [["media:5", "LUCIA · THEN", "then"], ["media:6", "LUCIA · NOW", "now"]]
    tp, need = PG.check_template({"type": "gta_reveal_cards", "cards": cards, "hold": "auto"}, S.get("gta_reveal"), 4.0, note, None, utpl,
                                 hand_ok=True, project={"root": PD, "src": reg, "sid": 3})
    ok(tp == {"type": "gta_reveal_cards", "cards": cards, "hold": "auto"} and not notes,
       "a hand plan's gta_reveal_cards keeps its cards as written (a media ref deeper than a flat list is the template's own)")
    # 2026-11-15 review: the own-copy rule (mapping._media_ok) is for a MEMBER's template - it dropped every key that is no picture key,
    # so a pack's own "media:<shot id>" in a key the pack resolves itself (bed / other / pops / drop) went on every graphics merge, its
    # footage on disk or not (a hand-planned GTA 5 | GTA 6 split fell back to the clip of the shot before), and Teal Dossier's stage
    # cards lost the photos its planner asks for while the plan was made. A pack keeps them as written (the renderer resolves them)
    notes.clear()
    packs5 = [("gta_countdown", {"type": "gta_countdown_versus", "other": "media:12", "tags": ["GTA 5 · 2013", "GTA 6 · 2026"]}),
              ("gta_reveal", {"type": "gta_reveal_cards", "cards": [["media:5", "THEN · 2013", "then"], ["media:6", "NOW · 2026", "now"]],
                              "layout": "pair", "bed": "media:12"}),
              ("gta_briefing", {"type": "gta_briefing_source", "credit": "ROCKSTAR GAMES · TRAILER 2", "bed": "media:12"}),
              ("teal_dossier", {"type": "teal_dossier_stage_cutout", "imgs": ["media:6"], "pops": ["media:12"], "drop": "media:13"})]
    lost5 = {}
    for sty5, tpl5 in packs5:
        out5, _ = PG.check_template(json.loads(json.dumps(tpl5)), S.get(sty5), 30.0, note, None, utpl, hand_ok=True,
                                    project={"root": PD, "src": reg, "sid": 14})
        if out5 != tpl5:
            lost5[tpl5["type"]] = sorted(k for k in tpl5 if (out5 or {}).get(k) != tpl5[k])
    ok(not lost5 and not notes, f"the graphics merge keeps a pack template's own \"media:<id>\" values as written - bed / other / pops / "
                                f"drop too, its footage on disk ({lost5}; {[m[:90] for k, m in notes][:2]})")
    notes.clear()
    td5 = {"type": "teal_dossier_stage_cards", "imgs": ["media:6", "media:12"], "names": ["ANNA", "BEN"], "titles": ["MAYOR", "RIVAL"]}
    out5, _ = PG.check_template(json.loads(json.dumps(td5)), S.get("teal_dossier"), 10.0, note, None, utpl,
                                project={"root": PD})          # (as finish() calls it: an automatic plan, no sources yet)
    ok(out5 == td5 and not notes, f"...and while the plan is made (no footage yet) Teal Dossier's stage cards keep the photos its planner "
                                  f"asks for ({out5}; {[m[:90] for k, m in notes][:2]})")
    notes.clear()
    tp, need = PG.check_template({"type": "zzp_colour", "bg": "#112233"}, st_u, 1.0, note, None, utpl)
    tp2, _ = PG.check_template({"type": "zzp_jump", "a": "BEFORE", "b": "6 MONTHS LATER"}, st_u, 1.0, note, None, utpl)
    ok(tp == {"type": "zzp_colour", "bg": "#112233"} and tp2 == {"type": "zzp_jump", "a": "BEFORE", "b": "6 MONTHS LATER"} and not notes,
       "a colour bg stays a colour; a member's text a / b stay words")
    tp_r, _ = PG.check_template({"type": "zzp_row", "items": [{"i": {"label": "A"}}, {"i": {"label": "B"}}]}, st_u, 41.0, note, None, utpl)
    ok(tp_r is None and any(k == "template" and "zzp_row dropped" in m and "KeyError" in m for k, m in notes),
       f"(bug mwux6b5c) plan time / the graphics merge: a member's card row whose items have no picture goes, named ({notes[-1:]})")
    notes.clear()
    tp_h, _ = PG.check_template({"type": "zzp_row", "items": [{"i": {"label": "A"}}]}, st_u, 41.0, note, None, utpl, hand_ok=True)
    ok(tp_h == {"type": "zzp_row", "items": [{"i": {"label": "A"}}]} and not notes,
       "...a hand edit is never dropped by that build (it stays as written)")
    rw = {"type": "zzp_row", "items": [{"i": {"src": "media:1"}, "label": "A"}]}
    tp_r2, _ = PG.check_template(json.loads(json.dumps(rw)), st_u, 41.0, note, None, utpl)
    tp_b, _ = PG.check_template({"type": "zzp_div", "items": []}, st_u, 15.0, note, None, utpl)
    ok(tp_r2 == rw and tp_b == {"type": "zzp_div", "items": []} and not notes,
       f"...kept as written: a row whose items' pictures are shots' media ids while the plan is made (the renderer resolves them), a "
       f"template that raises another error (the renderer skips it) ({tp_r2}; {tp_b}; {notes})")
    notes.clear()
    rm = {"type": "zzp_row", "items": [{"i": {"src": "media:1"}, "label": "A", "sub": None}, {"i": {"src": "media:4"}, "label": "B"}]}
    tp_m, _ = PG.check_template(json.loads(json.dumps(rm)), st_u, 41.0, note, None, utpl, project={"root": PD, "src": reg, "sid": 15})
    cpm = os.path.join(PD, "media", "shot_15_items1.jpg")
    ok(isinstance(tp_m, dict) and len(tp_m.get("items") or []) == 1 and tp_m["items"][0]["i"]["src"] == cpm.replace(os.sep, "/")
       and tp_m["items"][0].get("sub", 0) is None and os.path.isfile(cpm)
       and any("media:4" in m and "no footage on disk" in m for k, m in notes),
       f"(bug mwux6b5c) the graphics merge, its project known: items[].i.src 'media:1' is shot 1's file as THIS shot's copy, the item "
       f"with 'media:4' (no footage) left out, named; a null field kept ({tp_m}; {notes})")
    notes.clear()
    t_m, n_m = MP._media_ok(json.loads(json.dumps(rm)), reg, PD, 16, utpl={"zzp_row"})
    ok(len(t_m.get("items") or []) == 1 and str(t_m["items"][0]["i"]["src"]).endswith("shot_16_items1.jpg") and len(n_m) == 1,
       f"mapping._media_ok (the mapping step): the same - the item without footage left out, never the whole items key ({t_m}; {n_m})")
    t_, n_ = MP._media_ok({"type": "zzp_cards", "src2": "media:1", "title": "media:2"}, reg, PD, 7, utpl={"zzp_cards"})
    ok(t_.get("src2") == os.path.join(PD, "media", "shot_7_src2.jpg").replace(os.sep, "/") and "title" not in t_ and len(n_) == 1,
       f"mapping._media_ok: a picture key like src2 keeps its media picture as an own copy now; a text key still loses it ({t_})")
    import inspect
    ok("project" in inspect.signature(PG.check_template).parameters and "project=" in inspect.getsource(PA._gfx_row),
       "the graphics merge hands its project (sources, the shot) to check_template")
    print("   the planners' texts")
    st_cat = {"id": "zzp", "user": True, "plan": {}, "planner": "STYLE: ZZP\n- {\"type\":\"zzp_cards\",\"title\":\"<3 WORDS>\"} three pictures\n"}
    cat = PG._style_catalog(st_cat)
    ok("- zzp_cards(" in cat and "Three framed pictures over the shot" in cat and "media:<" not in cat,
       "_style_catalog: a member template's docstring without its \"media:<shot id>\" ask (no planner knows which shot finds footage)")
    try:
        cat_m = PG._style_catalog(st_cat, media=True)
    except TypeError:                                                # (before the fix: no media argument)
        cat_m = ""
    ok("media:<shot id>" in cat_m, "...the counter mapping (media=True: its merge checks every ref) keeps it")
    ok(PG.no_media_note('Cards. src2 = "media:<id>" of a shot before. Done.') == "Cards. Done.",
       "no_media_note: any \"media:<...>\" ask goes, not only \"<shot id>\"")
    # 2026-11-15, 2nd review: that rule cut from the sentence's start to its end - a docstring lost another parameter's words in the
    # same sentence and a "2.5 s" was cut at its '.', and a NICHE MATCH copy of Teal Dossier (a member style: its notes go through it
    # too) lost 5 of its 13 template lines while JSON tails stayed in the prompts. Now only the "media:<...>" words go: a JSON
    # example's "key": value pair (with its comma), or the sentence fragment that asks for one
    d1 = PG.no_media_note('Chapter card. src2 = "media:<id>" of the shot before, faded in over 2.5 s. kicker = the label.')
    d2 = PG.no_media_note('A card: src2 = "media:<id>" (the shot before), kicker = a 2-word label shown 1.2 s.')
    ok("media:<" not in d1 + d2 and d1.startswith("Chapter card. ") and d1.endswith("over 2.5 s. kicker = the label.")
       and d2 == "A card: kicker = a 2-word label shown 1.2 s.",
       f"no_media_note: a docstring keeps the other parameters' words and its decimals ({d1!r}; {d2!r})")
    td_ = (S.get("teal_dossier") or {}).get("planner") or ""
    nm_ = td_
    for n_ in dict.fromkeys(re.findall(r'"type"\s*:\s*"([A-Za-z0-9_]+)"', td_)):    # (app.reaper seed_theme's renaming)
        nm_ = re.sub(r'("type"\s*:\s*")' + re.escape(n_) + r'"', r"\g<1>teal_dossier_my_niche_" + n_ + '"', nm_)
    pr_ = PG._braces(PG.no_media_note(nm_)).format(k=1, n=1, lines="", subject="x")   # (the Gemini planner's prompt, prepare())
    types_ = lambda t: sorted(re.findall(r'"type"\s*:\s*"([A-Za-z0-9_]+)"', t))
    bad_ = [o[:60] for o, good in json_examples(pr_) if '"type"' in o and not good] + [x.strip()[:60] for x in fragments(pr_)]
    ok("media:<" in nm_ and len(types_(nm_)) >= 10 and types_(pr_) == types_(nm_) and "media:<" not in pr_ and not bad_,
       f"no_media_note on a NICHE MATCH copy of Teal Dossier: every template line kept without its \"media:<...>\" pairs, no JSON "
       f"fragment in the planner's prompt ({len(types_(pr_))} of {len(types_(nm_))} template lines; {bad_[:3]})")
    bad = {}
    for sid in ("parallax_archive", "deep_wild", "apex_tier"):
        pl = (S.get(sid) or {}).get("planner") or ""
        hits = re.findall(r'"(?:src|bg|a|b|under|into|img_a|img_b)"\s*:\s*"<[^"]*>"', pl)
        if hits or not pl:
            bad[sid] = hits or ["no planner"]
    pa = (S.get("parallax_archive") or {}).get("planner") or ""
    ok(not bad and "shot before" in pa and "default to the shot's own picture" not in pa,
       f"Parallax Archive / Deep Wild / Apex Tier: no picture placeholders in the planner texts - the renderer fills them ({bad})")

    print("3. _resolve_paths directly")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        tpr = HB._resolve_paths({"sound": "pool/gone.mp3", "items": [{"img": "pool/gone2.jpg", "label": "x"}], "title": "t"}, PD, 3, "zzp_x")
    ok("sound" not in tpr and tpr["items"][0]["img"] == "pool/gone2.jpg" and tpr["title"] == "t" and out.getvalue().count("WARNING") == 2
       and "left out" in out.getvalue() and "passed as written" in out.getvalue(),
       "a top-level file found nowhere is left out; one inside a list stays as written - each WARNING says which")

    # 2026-11-15 review: R1's fill gave every picture the shot's own still (bg / src / b / into) or the shot before's (a / under) - not
    # Parallax Archive's scene grammar: a transition landed on its OWN still and the next shot hard-cut to another one (the fetch never
    # gives two shots one picture), the occluder swept a copy of the shot's still instead of its stone pillar, the push-in dove into its
    # own still, and a transition's a was a bare picture (its cut-out subject and its smoke jumped). Now the style's own grammar
    # (fn.pic_fill / fn.pic_scene in its theme.py) fills them from the shots around it, as its preview reel does
    print("4. Parallax Archive's scene grammar: a plan written the way its planner text says (no pictures)")
    REC.clear()
    G = REAL["parallax_archive_layers"].__globals__                     # (the pack's own cut-out helpers: no rembg in a test)
    G_SPLIT, G_CUT = G.get("_split"), G.get("_cutout")
    G["_split"], G["_cutout"] = (lambda src: (src, src)), (lambda src: src)
    shutil.rmtree(PA_D, ignore_errors=True)
    os.makedirs(os.path.join(PA_D, "media"))
    with wave.open(os.path.join(PA_D, "voice.wav"), "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000); w_.writeframes(b"\0\0" * 16000 * 31)
    for i in range(1, 11):
        if i == 9:                                                   # shot 9 found a clip: a prop has no document to hold there
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-t", "3", "-i", "testsrc2=s=640x360:r=30", "-c:v",
                            "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", os.path.join(PA_D, "media", "shot_9.mp4")], check=True)
        else:
            pic(os.path.join(PA_D, "media", f"shot_{i}.jpg"), ((i * 41) % 255, (i * 67) % 255, (i * 19) % 255))
    PAPLAN = [{"type": "parallax_archive_title", "text": "Crossing", "date": "Dawn, June 1944.", "split": True},
              {"type": "parallax_archive_dolly", "fg": "smoke"},
              {"type": "parallax_archive_layers", "split": True, "fg": "debris", "push": 1.1, "drift": -150},
              {"type": "parallax_archive_occluder", "shape": "pillar"},
              {"type": "parallax_archive_statement", "text": "Nobody doubts | their courage.", "red": "courage"},
              {"type": "parallax_archive_prop"},
              {"type": "parallax_archive_pushin", "rect": [70, 120, 320, 180], "place": [330, 70, 1260, -1.2]},
              {"type": "parallax_archive_layers", "split": False},
              {"type": "parallax_archive_prop"},
              {"type": "parallax_archive_layers", "split": False}]
    json.dump({"subject": "Parallax grammar", "motion": True, "theme": "parallax_archive", "style": "parallax_archive", "cuts_only": True,
               "burns": 0, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False,
               "shots": [{"id": i, "start": 3.0 * (i - 1), "kind": "video" if i == 9 else "image", "queries": ["x"], "must_show": "x",
                          "overlays": [], "template": dict(tp, on_cut=True)} for i, tp in enumerate(PAPLAN, 1)]},
              open(os.path.join(PA_D, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): ({"platform": "youtube", "file": "media/shot_9.mp4", "kind": "video", "from": 0, "to": 3} if i == 9 else
                        {"platform": "web-image", "file": f"media/shot_{i}.jpg", "kind": "image", "title": f"still {i}"}) for i in range(1, 11)},
              open(os.path.join(PA_D, "sources.json"), "w", encoding="utf-8"))
    json.dump({"duration": 30.0, "audio": os.path.join(PA_D, "voice.wav"),
               "words": [{"w": w, "s": s, "e": s + 0.3} for w, s in (("in", 0.4), ("smoke", 3.4), ("beach", 6.4), ("later", 9.4),
                                                                      ("nobody", 12.4), ("paper", 15.4), ("inside", 18.4), ("room", 21.4))]},
              open(os.path.join(PA_D, "words.json"), "w", encoding="utf-8"))
    shutil.rmtree(os.path.join(PA_D, "hf"), ignore_errors=True)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            HB.build(PA_SLUG)
        except Exception as e:                                     # noqa: BLE001
            print(f"BUILD STOPPED {type(e).__name__}: {e}")
    plog = out.getvalue()
    pp_ = os.path.join(PA_D, "hf", "index.html")
    ppage = open(pp_, encoding="utf-8").read() if os.path.exists(pp_) else ""
    fa = lambda i, ext="jpg": os.path.abspath(os.path.join(PA_D, "media", f"shot_{i}.{ext}"))
    bg_of = lambda v: v.get("bg") if isinstance(v, dict) else v
    ok("BUILD STOPPED" not in plog and ppage, f"the page builds ({(re.findall(r'BUILD STOPPED.*', plog) or ['built'])[0][:160]})")
    d2 = rec("parallax_archive_dolly")
    a2, b2 = d2.get("a") if isinstance(d2.get("a"), dict) else {}, d2.get("b") if isinstance(d2.get("b"), dict) else {}
    ok(same(a2.get("bg"), fa(1)) and a2.get("split") is True and a2.get("title") == ["Crossing", "Dawn, June 1944.", 640, 330]
       and a2.get("cont") == {"push": 1.07, "drift": -120, "dur": 3.0},
       f"the dolly runs FROM the scene the title shot ends on: its still, cut-out, title and camera move (cont) ({d2.get('a')})")
    ok(same(b2.get("bg"), fa(3)) and b2.get("split") is True and b2.get("fg") == "debris",
       f"...INTO the scene of the shot after it (its still, cut-out and debris) - not onto its own still, then a hard cut ({d2.get('b')})")
    o4 = rec("parallax_archive_occluder")
    a4 = o4.get("a") if isinstance(o4.get("a"), dict) else {}
    ok(same(a4.get("bg"), fa(3)) and a4.get("fg") == "debris" and a4.get("cont") == {"push": 1.1, "drift": -150, "dur": 3.0}
       and same(bg_of(o4.get("b")), fa(5)), f"the occluder: from the layers shot's scene (its debris, its move) into the statement's still ({o4})")
    occ = re.findall(r'<img class="oc\w*o" src="([^"]+)"', ppage)
    ok("src" not in o4 and occ and not any("shot_4" in x for x in occ),
       f"...and it sweeps its own stone pillar (shape) - never a copy of the shot's still (its src is never filled) ({occ[:1]})")
    p6, i7 = rec("parallax_archive_prop"), rec("parallax_archive_pushin")
    ok(same(p6.get("src"), fa(6)) and same(p6.get("under"), fa(5)),
       f"the prop holds its own still (the document) over the shot before's ({p6.get('src')}, {p6.get('under')})")
    ok(same(i7.get("src"), fa(6)) and same(i7.get("under"), fa(5)) and same(i7.get("into"), fa(8)),
       f"the push-in dives from the prop's document (over the prop's backdrop) into the shot after it - not into its own still ({i7})")
    p9 = rec("parallax_archive_prop", 1)
    ok(same(p9.get("src"), fa(9, "mp4")) and not re.search(r'class="pa-prop[^"]*" src="[^"]*\.mp4"', ppage),
       "a prop on a shot that found a clip: no document to hold - not drawn (never a clip in a picture element), the shot keeps it")
    os.makedirs(PA_PART, exist_ok=True)                              # a render part whose first shot is the dolly: its neighbours are
    pmain = json.load(open(os.path.join(PA_D, "plan.json"), encoding="utf-8"))["shots"]   # in the main project (plan + sources)
    json.dump({"shots": [dict(x, start=float(x["start"]) - 3.0) for x in pmain[1:4]]}, open(os.path.join(PA_PART, "plan.json"), "w",
                                                                                          encoding="utf-8"))
    json.dump({k: v for k, v in json.load(open(os.path.join(PA_D, "sources.json"), encoding="utf-8")).items() if k in ("2", "3", "4")},
              open(os.path.join(PA_PART, "sources.json"), "w", encoding="utf-8"))
    nr = HB._Near(PA_PART, json.load(open(os.path.join(PA_PART, "plan.json"), encoding="utf-8"))["shots"], 2)
    sa_, sb_ = HB._pic_rule(nr, nr.i, "scene_before"), HB._pic_rule(nr, nr.i, "scene_after")
    ok(isinstance(sa_, dict) and same(sa_.get("bg"), fa(1)) and sa_.get("cont") == {"push": 1.07, "drift": -120, "dur": 3.0}
       and isinstance(sb_, dict) and same(sb_.get("bg"), fa(3)),
       f"a render part's first shot: its scene before comes from the main project (the part before's last shot) ({sa_})")

    # 2026-11-15, R1 follow-up: no_media_note took every "media:<...>" ask out of a member style's notes - so a NICHE MATCH copy of
    # Teal Dossier (a member style) no longer asked for its stage cards' photos, although the plan keeps a copy's refs as written (a
    # template the tool ships, through its _catalog_fn: gtakit.shipped, _utpl_pics) and the build resolves them. Now the asks stay for
    # the templates whose refs resolve and go only where they never do (a member's own template)
    print("5. a NICHE MATCH copy of a pack keeps its photo asks, a member's own template loses them - and the build resolves the copy's")
    COPY = '''
def _m():
    from studio import motion as M
    return M


def zztd_teal_dossier_stage_cards(ctx, t0, dur, imgs=None, names=None, titles=None, bg=None, emblem="", dip=False):
    """catalog teal_dossier_stage_cards: portrait cards (app.reaper seed_theme's NICHE MATCH wrapper)"""
    return _m().teal_dossier_stage_cards(ctx, t0, dur, imgs=imgs, names=names, titles=titles, bg=bg, emblem=emblem, dip=dip)
'''
    CNS = {"__name__": "user_style_zztd"}
    exec(compile(COPY, os.path.join(ROOT, "user_styles", "zztd", "theme.py"), "exec"), CNS)
    cfn = CNS["zztd_teal_dossier_stage_cards"]
    setattr(M, cfn.__name__, cfn)

    class _Copy:                                                     # (the module user_styles.register links: its ID + TEMPLATES)
        ID, TEMPLATES = "zztd", [cfn]
    US._link_catalog(M, _Copy)
    TN_REAL = US.template_names
    US.template_names = lambda: TN_REAL() + [cfn.__name__] + list(MINE)   # (the copy and the member's own, as if on disk)
    td_ln = next((ln for ln in ((S.get("teal_dossier") or {}).get("planner") or "").split("\n")
                  if '"type":"teal_dossier_stage_cards"' in ln), "")
    GEN = '- Templates (bg = the shot\'s own footage, "media:<shot id>" = another shot\'s photo; imgs only hold what you list):\n'
    OWN = '  {{"type":"zzp_cards","title":"<3 WORDS>","src2":"media:<shot id>"}} three framed pictures (src2 = "media:<id>" of the shot before)\n'
    st_td = {"id": "zztd", "name": "zztd", "user": True, "plan": {}, "theme": "teal_dossier",
             "planner": "STYLE: ZZTD\n" + GEN + td_ln.replace('"type":"teal_dossier_stage_cards"', f'"type":"{cfn.__name__}"') + "\n" + OWN}
    st_own = {"id": "zzp", "name": "zzp", "user": True, "plan": {}, "theme": "teal_dossier", "planner": "STYLE: ZZP\n" + GEN + OWN}
    sn = getattr(PG, "style_notes", None) or (lambda st: PG.no_media_note(st["planner"]))   # (before: the same rule for every template)
    flat = lambda t: t.replace("{{", "{").replace("}}", "}")
    ask = f'"type":"{cfn.__name__}","imgs":["media:<photo id>"'
    for what, t in (("the Gemini planner's notes (prepare)", flat(sn(st_td))), ("the graphics agents' notes", flat(PA._style_block(st_td, "x", 1, 1)))):
        ok(td_ln and ask in t and '"media:<shot id>" = another shot\'s photo' in t and '"type":"zzp_cards"' in t
           and '"src2":"media:<' not in t and 'src2 = "media:' not in t,
           f"{what}: the copy's stage cards still ask for their photos (imgs \"media:<photo id>\", and the line saying what a media ref "
           f"is), the member's own template in the same notes loses its src2 ask ({[ln[:80] for ln in t.split(chr(10)) if 'media:' in ln][:3]})")
    t_own = flat(sn(st_own))
    ok("media:<" not in t_own and '"type":"zzp_cards"' in t_own,
       f"a member style whose templates are all its own: every media ask goes, its template lines stay ({t_own.strip()[:120]!r})")
    utd = set(US.template_names())
    notes.clear()
    tpl_td = {"type": cfn.__name__, "imgs": ["media:1", "media:2"], "names": ["ANNA", "BEN"], "titles": ["MAYOR", "RIVAL"], "on_cut": True}
    out_td, _ = PG.check_template(json.loads(json.dumps(tpl_td)), st_td, 6.0, note, None, utd, project={"root": PD})
    ok(out_td == tpl_td and not notes, f"...the plan keeps them as written (the copy is a template the tool ships) ({out_td}; {notes[:1]})")
    TD_D = os.path.join("projects", "zz_template_params_td")
    shutil.rmtree(TD_D, ignore_errors=True)
    os.makedirs(os.path.join(TD_D, "media"))
    for i in (1, 2, 3):
        pic(os.path.join(TD_D, "media", f"shot_{i}.jpg"), ((i * 50) % 255, (i * 90) % 255, (i * 30) % 255))
    with wave.open(os.path.join(TD_D, "voice.wav"), "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000); w_.writeframes(b"\0\0" * 16000 * 12)
    json.dump({"subject": "copy", "motion": True, "theme": "teal_dossier", "style": "teal_dossier", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False,
               "shots": [{"id": i, "start": 3.0 * (i - 1), "kind": "image", "queries": ["x"], "must_show": "x", "overlays": [],
                          **({"template": tpl_td} if i == 3 else {})} for i in (1, 2, 3)]},
              open(os.path.join(TD_D, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "web-image", "file": f"media/shot_{i}.jpg", "kind": "image", "title": f"still {i}"} for i in (1, 2, 3)},
              open(os.path.join(TD_D, "sources.json"), "w", encoding="utf-8"))
    json.dump({"duration": 11.0, "audio": os.path.join(TD_D, "voice.wav"), "words": [{"w": "anna", "s": 6.4, "e": 6.7}]},
              open(os.path.join(TD_D, "words.json"), "w", encoding="utf-8"))
    TD_REAL = M.teal_dossier_stage_cards
    M.teal_dossier_stage_cards = recorder("teal_dossier_stage_cards", TD_REAL)   # (the copy calls the catalog's own, by its name)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            HB.build("zz_template_params_td")
        except Exception as e:                                     # noqa: BLE001
            print(f"BUILD STOPPED {type(e).__name__}: {e}")
    tdk = rec("teal_dossier_stage_cards")
    tdi = tdk.get("imgs") or []
    ok(len(tdi) == 2 and same(tdi[0], os.path.join(TD_D, "media", "shot_1.jpg")) and same(tdi[1], os.path.join(TD_D, "media", "shot_2.jpg"))
       and "BUILD STOPPED" not in out.getvalue(),
       f"...and the build resolves them: the copy's stage cards get shots 1 and 2's photos ({tdi}; "
       f"{(re.findall(r'BUILD STOPPED.*', out.getvalue()) or [''])[0][:120]})")
finally:
    for n in MINE:
        if hasattr(M, n):
            delattr(M, n)
    for n, f in REAL.items():
        setattr(M, n, f)
    if "G" in globals() and G_SPLIT is not None:
        G["_split"], G["_cutout"] = G_SPLIT, G_CUT
    if "TN_REAL" in globals():
        US.template_names = TN_REAL
    if "TD_REAL" in globals():
        M.teal_dossier_stage_cards = TD_REAL
    if hasattr(M, "zztd_teal_dossier_stage_cards"):
        delattr(M, "zztd_teal_dossier_stage_cards")
    for d in (PD, PART, PA_D, PA_PART, os.path.join("projects", "zz_template_params_td")):
        shutil.rmtree(d, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else 'FAILED ' + str(N['bad']) + ' of'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
