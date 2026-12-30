"""GTA UI device gta_ui_endscreen (handoffs/2026-11-22-gta-components.md item 3 on the owner's PC; studio/gtaui/endscreen.py) - the
end screen of a long upload, its frames on YouTube's own "1 video, 1 subscribe" spots. ON since its rebuild (2026-11-26:
studio/gtaui/endscreen.py ENDSCREEN_ON = True; switched off 2026-11-23 on the review's FIX FIRST) - part 2 forces it off and checks
that nothing offers or accepts it then; parts 2b-8 run with it on, as shipped (its placement, the graphics merge, its drawing):
  1. registered: a plain function on studio.motion that studio/motion_gtaui.py loaded by itself, the spec's params, the header line
     (its source path); no hold, no chip, no hand-plan flag (it IS the last shot, it is no game UI);
  2. the off path, forced off: shipped ON (not marked off, offered); ENDSCREEN_ON = False in-process: its template marked off;
     its lines gathered but not offered (_gta_ui, house_devices []), none in any GTA planner or any style's notes; check_template
     drops it (a plain line); plan_gemini.finish drops an old answer's
     (mid-video and on the last shot) with a plain line even without detail; the graphics merge's final pass drops an old plan's
     (a catalog and a GTA style) and its graphics quota report counts none; a call draws nothing and says why; its demo turn is
     left out (said);
  2b. placed (switched on - plan_gemini.finish offline): after the snap and the split, on the video's last 6-20 s from
     a sentence start or the silent outro - Documentary asked on a shot after the last word, Game Hype (never a 3.2 s piece),
     a request whose shot the short-shot merge drops, a mid-video one (moved: a new shot cut like the split's pieces), a silent
     outro (no word inside, no sliver of a shot before it); dropped and said: Glass Briefing / Teal Dossier (their own rule), a
     4 s video, the earlier of two requests (once a video), the member's taste; the planner agents' merge (plan_agents.merge)
     hands finish an end screen on an extra shot after the last word - a 2nd shot on the last sentence, one past the part's end
     (switched off: dropped as before); its plan-time dry builds (plan_gemini._dry) say nothing (no "make the last shot" line);
  2c. the graphics merge (switched on - plan_agents._gapply, never a re-cut): an agent's row for the end screen's shot left out
     (nothing else on it), its end screen on shot 2 left out; the final pass keeps it on the last shot - on its cut, no at_word,
     no overlay - and drops it mid-video, on a 3 s last shot, in Glass Briefing (its own rule), against the member's taste and
     switched off (each said); the graphics quota counts it as "other", never a caption (no caption-share WARN); the graphics
     prompt (plan_agents._gprompt) tells the agents its shot takes no row (switched off: not a word of it);
  3. the slots: YouTube's numbers in page px (the video's and the circle's centres level, the same margin left and right), the
     glass and the ring's inner edge drawn exactly there, the frames empty (no picture, no clip inside), and nothing else the device
     draws inside them - the call to action, the arrow, the pill - for an English, an accented, a two-line, an Arabic and no line;
  4. its planner lines, offered since the rebuild (PLANNER_LINE: on the cut, the video's last shot only, 5-20 s, YouTube's template,
     nothing else on it, once a video, never a Short; EVERY_LINE: no placeholder a planner could copy; both: its closing line or
     outro, the plan check sets it on the last 5-20 s by itself, and neither reads as a style's own "no end card" rule);
  5. bad / missing values never crash: no footage, a missing file, an outro under 5 s (nothing drawn, and it says why), over 20 s
     (its last 20 s), junk everywhere; every timeline parses (node) with no NaN, studio.fastx._tl_calls finds every tween (none made
     at runtime), named eases only; nothing emitted holds http / three / Math.random / Date / document.fonts / getBoundingClientRect;
     the video's own language: a language WORDS has no row for (Italian, Japanese from its words.json, one studio/vlang.py cannot
     tell) gets the frames and the arrow only (said once), a planner's English SUBSCRIBE on a French video is S'ABONNER (said), its
     own French line is kept; it asks for no captions while it is on screen (ctx.caps_off - on an outro over 20 s its last 20 s:
     the narration before keeps its subtitles) only when it draws; the planner's dry build of it says nothing;
  6. real pages (hf_build, ffmpeg test clips, a words.json): Game Hype in English - on the cut whatever a planner's at_word says,
     the arrow lands ON "watch", the pill ON "subscribe", the held wanted HUD stops before it, no game tag on it, no caption under
     it (the plan's captions on: the ones before it stay), our sheet once in
     the host accent; Documentary (a style that is not GTA) in Arabic with a 25 s outro - its last 20 s, right to left; Sunset
     Syllabus in French - an accented line, the arrow ON "ensuite"; and, switched off, an old plan that still holds it: its shot's
     own footage, no end screen on the page, the build log says why, the page's timeline parses; and a shot after it (a step after
     the plan cut one there; a render part's last shot while the whole video goes on): none drawn, its own footage, said;
  7. 9:16: none - a Short has no end screen (no Shorts device, the module draws 16:9 only);
  8. none of their media/ files is in the repo; its demo turn (no pack on the PC: left out and said; else the template on its clip).
The scratch projects projects/_gtaui_es_test_* are removed at the end.
   python tools/gta_ui_endscreen_selftest.py"""
import contextlib, hashlib, inspect, io, json, math, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import motion as M, motion_gtaui as GU, styles as S, plan_gemini as PG, gtaui as U, gtakit as K   # noqa: E402
from studio import fastx as FX                                                                                  # noqa: E402
from studio.gtaui import endscreen as E                                                                         # noqa: E402

NAME = "gta_ui_endscreen"
SRC = "components/02-end-screen/shorts/index.html"
SPEC = [("bg", None), ("line", None), ("accent_word", None), ("subscribe", None), ("video_word", ""), ("sub_word", "")]
THEIRS = {"781a3ca83595160acc52af12d8f80f84a0378ca6": "media/avatar.jpg",       # components/02-end-screen/{long-form,shorts}/media
          "1580280e38b812167b535c858eec1543f582bb4c": "media/es3d.js",          # at 81181fd (git/trees, read through the API)
          "c12a55392c9e4b2a41bccdfd1bd4e4bf4d863a8c": "media/glyphs.js"}
BANNED = re.compile(r"http|three|Math\.random|document\.fonts|getBoundingClientRect", re.I)
TMP = tempfile.mkdtemp(prefix="gtaui_es_")
SLUGS = []


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True, timeout=300)


def clip(path, secs, hue=0, size="1280x720"):
    ff("-f", "lavfi", "-t", f"{secs:.2f}", "-i", f"testsrc2=s={size}:r=30", "-vf", f"hue=h={hue}", "-c:v", "libx264", "-preset",
       "ultrafast", "-pix_fmt", "yuv420p", path)
    return path


def js_ok(js):
    """the timeline parses as JavaScript (node); None = no node on this PC"""
    try:
        r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0,'utf8'))"], input=js, capture_output=True,
                           text=True, encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.returncode == 0


def blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


BG = clip(os.path.join(TMP, "bg.mp4"), 2.0, 60, "640x360")
STILL = os.path.join(TMP, "still.jpg")
ff("-i", BG, "-frames:v", "1", STILL)


def call(kw=None, t0=0.0, dur=8.05, theme="gamehype", accent=None, wd=None):
    """one call in a fresh page context (wd: its project's words.json) -> {"r", "el", "js", "log", "err", "frame", "caps_off"}"""
    d = tempfile.mkdtemp(dir=TMP)
    if wd is not None:
        json.dump(wd, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    ctx = M.Ctx(os.path.join(d, "hf"), accent=accent, theme=theme)
    K.begin(ctx)
    out = io.StringIO()
    err = r = None
    with contextlib.redirect_stdout(out):
        try:
            r = M.gta_ui_endscreen(ctx, t0, dur, **dict({"bg": BG}, **(kw or {})))
        except Exception as e:                                       # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
    return {"r": r, "el": "".join(ctx.els), "js": "".join(ctx.js), "log": out.getvalue(), "err": err,
            "frame": getattr(ctx, "_gk_frame", None), "caps_off": ctx.__dict__.get("caps_off")}


def main_el(el):
    """the template's own element (the bed is its own clip before it)"""
    m = re.search(r'<div id="gtues\d+" class="clip tpl gtu-endscreen"[\s\S]*$', el)
    return m.group(0) if m else ""


# ====================================================================================== 1. registered
print("1. registered:")
fn = getattr(M, NAME, None)
ok(fn is E.gta_ui_endscreen and fn in GU.TEMPLATES and E in GU.MODULES and E.THEME is GU.THEME and "studio.gtaui.endscreen" not in GU.FAILED,
   f"{NAME} is a plain function on studio.motion, loaded by studio/motion_gtaui.py from studio/gtaui/endscreen.py (shared sheet)")
ps = list(inspect.signature(E.gta_ui_endscreen).parameters.values())
got = [(p.name, p.default) for p in ps[3:]]
ok([p.name for p in ps[:3]] == ["ctx", "t0", "dur"] and got == SPEC, f"  its params = the spec ({', '.join(n for n, _ in got)})")
ok(U.ported(E.gta_ui_endscreen) == SRC and U.ported(E) == SRC, f"  the header line first in the template's and the module's docstring ({SRC})")
ok("hold" not in dict(got) and not getattr(fn, "hand_only", False) and not getattr(fn, "hold_span", False),
   "  no hold (it is the last shot, on its cut), not hand-plan only (it needs no member input or shot ids)")
ok(GU.THEME["css"].count(".gtu-endscreen-t{") == 1 and "__A__" in E.CSS and not BANNED.search(E.CSS),
   "  its CSS joins the shared sheet once, in the host accent (__A__)")
T = open(os.path.join(ROOT, "THIRD_PARTY_NOTICES.md"), encoding="utf-8").read()
print(f"  note THIRD_PARTY_NOTICES.md 'What we ported': {NAME} "
      + ("is named" if re.search(r"^  - `?" + NAME + r"`? *<-", T, re.M) else "is not named yet (the integrator adds its row: "
                                                                             "tools/gta_ui_selftest.py checks it)"))

# ====================================================================================== 2. the off path, forced off
print("2. the off path, forced off (ENDSCREEN_ON = False in-process - nothing offers or accepts it):")
from studio import plan_agents as PA                                 # noqa: E402
ok(E.ENDSCREEN_ON is True and E.off() is None and PG.switched_off(NAME) is None and NAME in dict(S._gta_ui()[0])
   and [n for n, _l in PG.house_devices()] == [NAME],
   "shipped ON (ENDSCREEN_ON = True since its rebuild): its template not marked off, offered to the GTA planners "
   "(studio/styles.py _gta_ui) and to every other style (plan_gemini.house_devices)")
# forced off for part 2 (in-process): part 2b turns it on again
E.ENDSCREEN_ON = False
ok(E.ENDSCREEN_ON is False and E.off() == E.OFF_WHY and getattr(fn, "off", None) is E.off and PG.switched_off(NAME) == E.OFF_WHY,
   "  forced off (ENDSCREEN_ON = False, the one switch): its template is marked off (plan_gemini.switched_off reads the mark)")
ok(E.PLANNER == E.PLANNER_LINE and E.EVERY == E.EVERY_LINE and NAME in dict(GU.PLANNER) and NAME in dict(GU.EVERY)
   and NAME not in dict(S._gta_ui()[0]) and PG.house_devices() == [],
   "  its PLANNER / EVERY lines gathered, offered to no planner while off (studio/styles.py _gta_ui leaves it out, "
   "plan_gemini.house_devices() = [] - both read the switch at call time)")
ALL = S.available()
named = [st["id"] for st in ALL if NAME in PG.style_notes(st) or NAME in (st.get("planner") or "") or PG._style_tpl(st, NAME)]
ok(not named and all(NAME not in ((S.get(sid) or {}).get("planner") or "") for sid in S.GTA_STYLES),
   f"  no style offers it: not one of the {len(ALL)} styles' notes names it, the 8 GTA planners included" + (f" - {named}" if named else ""))
said_ = []
with contextlib.redirect_stdout(io.StringIO()):
    r_ = [PG.check_template({"type": NAME, "on_cut": True}, S.get(sid), 249.4, lambda k, m: said_.append((k, m)), hand_ok=h_)
          for sid in ("gamehype", "documentary") for h_ in (False, True)]
ok(all(x == (None, None) for x in r_) and len(said_) == 4 and all(k == "off" and m == f"shot at 249.4 s: {NAME} dropped - {E.OFF_WHY}"
                                                                 for k, m in said_),
   "  plan_gemini.check_template drops it on any shot (Game Hype, Documentary; a hand edit's too) - one plain line each")


def _words(n_sent, last_words, step=0.5, gap=0.6):
    """n_sent sentences of 8 words + a last one of last_words words -> (words, the sentences' starts, the last word's end)"""
    out_, t_, starts_ = [], 0.3, []
    for i in range(n_sent + 1):
        k = 8 if i < n_sent else last_words
        starts_.append(round(t_, 2))
        for j in range(k):
            out_.append({"w": f"w{i}x{j}" + ("." if j == k - 1 else ""), "s": round(t_, 2), "e": round(t_ + step * 0.8, 2)})
            t_ += step
        t_ += gap
    return out_, starts_, out_[-1]["e"]


SLUG_F = "_gtaui_es_test_off"
SLUGS.append(SLUG_F)
hd_f = os.path.join(ROOT, "projects", SLUG_F)
shutil.rmtree(hd_f, ignore_errors=True)
os.makedirs(hd_f)
ws_f, starts_f, last_f = _words(6, 8)
dur_f = round(last_f + 8.0, 2)                                       # (an 8 s silent outro after the last sentence)
json.dump({"duration": dur_f, "words": ws_f, "language": "en"}, open(os.path.join(hd_f, "words.json"), "w", encoding="utf-8"))
out = io.StringIO()
plan_f = None
try:
    with contextlib.redirect_stdout(out):                            # (the Gemini path's own merge, offline: prepare + finish)
        P_ = PG.prepare(SLUG_F, style="documentary", subject="the old bridge", log=print)
        shots_f = [{"start": s_, "kind": "video", "queries": [f"old bridge view {i}"], "must_show": f"the old bridge {i}", "overlays": []}
                   for i, s_ in enumerate(starts_f)]
        shots_f[2]["template"] = {"type": NAME, "on_cut": True}                        # an old answer: one mid-video ...
        shots_f[-1]["template"] = {"type": NAME, "on_cut": True, "at_word": "w6x0"}    # ... and one on the last shot
        PG.finish(SLUG_F, P_, shots_f, log=print, detail=False)
    plan_f = json.load(open(os.path.join(hd_f, "plan.json"), encoding="utf-8"))
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    print(f"  (finish raised {type(e).__name__}: {e})")
lg_f = out.getvalue()
n_f = sum((s_.get("template") or {}).get("type") == NAME for s_ in (plan_f or {}).get("shots", []))
ok(plan_f is not None and n_f == 0 and lg_f.count(f"{NAME} dropped - {E.OFF_WHY}") == 2 and "2 switched-off devices dropped" in lg_f,
   "plan_gemini.finish (no detail): an old answer's end screens (mid-video, the last shot) dropped - one plain line each, counted in "
   "its 'repaired' line; plan.json holds none")
gone, glines, qhits = {}, [], []
for sid in ("documentary", "gamehype"):
    old = json.loads(json.dumps(plan_f or {"shots": [{"id": 1, "start": 0.0, "kind": "video"}]}))
    old["style"] = sid
    old["shots"][-1]["template"] = {"type": NAME, "on_cut": True}   # (an old plan.json made while it was on)
    with contextlib.redirect_stdout(io.StringIO()):
        lines_ = PA._gapply(old, {"parts": [], "style": sid, "shots": {}}, {}, S.get(sid), set(), ws_f, dur_f)
    gone[sid] = sum((s_.get("template") or {}).get("type") == NAME for s_ in old["shots"])
    glines += [x for x in lines_ if NAME in x]
    q_ = PA.gquota(S.get(sid))
    if q_:
        with contextlib.redirect_stdout(io.StringIO()):
            rep = PA._gquota_report(old, {"quota": q_, "slug": "x", "parts": [{"k": 1, "ids": [s_["id"] for s_ in old["shots"]],
                                                                               "quota": {"min": 1, "cap": 0.4}, "t0": 0, "t1": dur_f}]}, S.get(sid))
        qhits += [x for x in rep if NAME in x]
ok(gone == {"documentary": 0, "gamehype": 0} and len(glines) == 2 and all("(current template)" in x and E.OFF_WHY in x for x in glines),
   "the graphics merge's final pass (plan_agents._gapply) drops an OLD plan's end screen - a catalog and a GTA style - and says so")
ok(not qhits, "  so its graphics quota report never counts one as a caption (the WARN a re-run could not fix cannot come back)")
shutil.rmtree(hd_f, ignore_errors=True)
d_off = call()
ok(d_off["r"] is None and not d_off["el"] and not d_off["js"] and not d_off["err"] and f"nothing drawn - {E.OFF_WHY}" in d_off["log"]
   and d_off["frame"] is None, "a call while it is off draws nothing (no element, no timeline, no card frame) and says why")


class _PackOff(GU.Reel):
    def clip(self, *a, **k):
        raise AssertionError("no clip is cut for a turn that is switched off")


dh0 = os.path.join(TMP, "demo_off", "hf")
os.makedirs(os.path.join(dh0, "src"))
D0 = _PackOff(M.Ctx(dh0, theme="gamehype"), dh0)
out = io.StringIO()
with contextlib.redirect_stdout(out):
    E.demo(D0)
ok(D0.t == 0 and not D0.shown and f"no demo turn - {E.OFF_WHY}" in out.getvalue(),
   "  its demo turn is left out while it is off (said; no clip cut, nothing drawn)")

# ====================================================================================== 2b. placed
print("2b. placed (switched on - plan_gemini.finish offline: after the snap and the split, on the video's last 6-20 s):")
E.ENDSCREEN_ON = True                                                # (on from here: parts 3-8 keep it on)
END_MIN, END_MAX = E.MIN_S + 1.0, E.MAX_S                            # (YouTube's shortest end screen + 1 s, its longest)
ES_TPL = {"type": NAME, "on_cut": True}


def _es_plan(tag, style, ws_, dur_, shots_):
    """one scratch project planned offline with the end screen switched on (prepare + finish, as part 2: no detail) -> (its
    plan.json or None, the log)"""
    slug_ = f"_gtaui_es_test_p{tag}"
    SLUGS.append(slug_)
    hd_ = os.path.join(ROOT, "projects", slug_)
    shutil.rmtree(hd_, ignore_errors=True)
    os.makedirs(hd_)
    with open(os.path.join(hd_, "words.json"), "w", encoding="utf-8") as fh:
        json.dump({"duration": dur_, "words": ws_, "language": "en"}, fh)
    out_, plan_ = io.StringIO(), None
    try:
        with contextlib.redirect_stdout(out_):
            P_ = PG.prepare(slug_, style=style, subject="the old bridge", log=print)
            PG.finish(slug_, P_, json.loads(json.dumps(shots_)), log=print, detail=False)
        with open(os.path.join(hd_, "plan.json"), encoding="utf-8") as fh:
            plan_ = json.load(fh)
    except Exception as e:                                           # noqa: BLE001
        import traceback
        traceback.print_exc()
        print(f"  ({tag}: finish raised {type(e).__name__}: {e})")
    shutil.rmtree(hd_, ignore_errors=True)
    return plan_, out_.getvalue()


def _es_shots(starts_, every=1):
    """a plan's shots on the sentence starts (every=2: every 2nd one), each searching and showing the bridge"""
    return [{"start": s_, "kind": "video", "queries": [f"stone bridge view {i}", f"bridge river valley {i}"],
             "must_show": f"the stone bridge {i}", "overlays": []} for i, s_ in enumerate(starts_) if i % every == 0]


def _es_on(plan_):
    """(the plan's shots, the indexes of the ones holding the end screen)"""
    sh_ = (plan_ or {}).get("shots") or []
    return sh_, [k for k, s_ in enumerate(sh_) if (s_.get("template") or {}).get("type") == NAME]


# (a) Documentary, no silent outro, asked on a shot after the last word - the short-shot merge drops that shot
ws_a, st_a, last_a = _words(6, 8)
dur_a = round(last_a + 1.0, 2)
sh_a = _es_shots(st_a) + [{"start": round(last_a + 0.5, 2), "kind": "video", "queries": ["bridge skyline at dusk"],
                           "must_show": "the bridge at dusk", "template": dict(ES_TPL, at_word="w6x7"),
                           "overlays": [{"type": "word", "text": "SUBSCRIBE", "at": 0.5, "dur": 2.0}]}]
plan_a, lg_a = _es_plan("a", "documentary", ws_a, dur_a, sh_a)
shs, ix = _es_on(plan_a)
es_ = shs[ix[0]] if len(ix) == 1 else {}
t_, tot_ = float(es_.get("start") or 0), dur_a + 0.4
ok(callable(getattr(PG, "end_limits", None)) and PG.end_limits() == (END_MIN, END_MAX) and len(ix) == 1
   and ix[0] == len(shs) - 1 and t_ in st_a and END_MIN <= tot_ - t_ <= END_MAX and es_["template"].get("on_cut") is True
   and "at_word" not in es_["template"] and es_.get("overlays") == [] and "[plan] the end screen on the video's last" in lg_a,
   f"Documentary, no silent outro, asked on a shot after the last word (the short-shot merge drops that shot): one end "
   f"screen, on the plan's last shot, from a sentence start ({t_:g} s) for the video's last {tot_ - t_:.1f} s (6-20), on the "
   f"cut, no at_word, no overlays - said without detail too")

# (b) Game Hype (2.5-3.5 s shots: the split cuts a shot over 5 s into ~3 s pieces), asked on the last sentence's shot
ws_b, st_b, last_b = _words(4, 16)                                   # (a 16-word last sentence: 8.9 s to the end)
dur_b = round(last_b + 0.6, 2)
sh_b = _es_shots(st_b)
sh_b[-1]["template"] = dict(ES_TPL, at_word="w4x3", line="Watch this next")
plan_b, lg_b = _es_plan("b", "gamehype", ws_b, dur_b, sh_b)
shs, ix = _es_on(plan_b)
es_ = shs[ix[0]] if len(ix) == 1 else {}
t_, tot_ = float(es_.get("start") or 0), dur_b + 0.4
ok(len(ix) == 1 and ix[0] == len(shs) - 1 and tot_ - t_ >= END_MIN and [s_["start"] for s_ in shs[:-1]] == [0.0] + st_b[1:-1]
   and es_["template"].get("line") == "Watch this next" and "at_word" not in es_["template"],
   f"Game Hype (the split cut its last {tot_ - st_b[-1]:.1f} s into ~3 s pieces): the end screen's shot is the last and "
   f"{tot_ - t_:.1f} s long - the later pieces merged into it, never a 3.2 s piece; its line kept, its at_word left out")
ok(not any("nothing drawn - the outro is" in x for x in (lg_a, lg_b)),
   "  its plan-time dry builds (plan_gemini._dry at 4 s, with and without footage) say nothing: no correct plan's log tells "
   "its reader to make the last shot 5-20 s (Documentary, Game Hype)")

# (c) asked on a shot 1 s into the last sentence: it snaps onto the start of the shot before - the short-shot merge drops it
ws_c, st_c, last_c = _words(4, 16)
dur_c = round(last_c + 0.6, 2)
sh_c = _es_shots(st_c) + [{"start": round(st_c[-1] + 1.0, 2), "kind": "video", "queries": ["bridge skyline at dusk"],
                           "must_show": "the bridge at dusk", "template": dict(ES_TPL), "overlays": []}]
plan_c, lg_c = _es_plan("c", "documentary", ws_c, dur_c, sh_c)
shs, ix = _es_on(plan_c)
ok(len(ix) == 1 and ix[0] == len(shs) - 1 and shs[ix[0]]["start"] == st_c[-1] and "the asked shot's own sentence" in lg_c,
   f"a request whose shot snaps onto the start of the shot before ({st_c[-1]:g} s - the short-shot merge drops it): still "
   f"placed, on its own sentence (said)")

# (d) a mid-video request, a shot every 2nd sentence: moved to the end, where no shot starts
ws_d, st_d, last_d = _words(8, 8)
dur_d = round(last_d + 1.0, 2)
sh_d = _es_shots(st_d, every=2)                                      # (shots at 0.3, 9.5, 18.7, 27.9, 37.1 s)
sh_d[1]["template"] = dict(ES_TPL)
sh_d[3].update(queries=["stone bridge aerial", "bridge river valley"], must_show="the stone bridge at dusk",
               overlays=[{"type": "word", "text": "BRIDGE", "at": 1.0, "dur": 2.0},
                         {"type": "word", "text": "RIVER", "at": 6.0, "dur": 2.0}])
sh_d[4].update(template={"type": "serif_title", "title": "THE END", "sub": "today"},
               overlays=[{"type": "word", "text": "LAST", "at": 1.0, "dur": 2.0}])
plan_d, lg_d = _es_plan("d", "documentary", ws_d, dur_d, sh_d)
shs, ix = _es_on(plan_d)
es_ = shs[ix[0]] if len(ix) == 1 else {}
cov = next((s_ for s_ in shs if s_["start"] == st_d[6]), {})
mid_ = next((s_ for s_ in shs if s_["start"] == st_d[2]), {})
qc = list(cov.get("queries") or [])
ok(len(ix) == 1 and ix[0] == len(shs) - 1 and es_.get("start") == st_d[7] and bool(mid_) and not mid_.get("template")
   and "moved to the end" in lg_d,
   f"a mid-video request ({st_d[2]:g} s): moved to the end - the last sentence start that leaves 6 s ({st_d[7]:g} s), "
   f"said; that shot keeps its own footage")
ok(es_.get("kind") == "video" and len(qc) == 2 and es_.get("queries") == qc[1:] + qc[:1]
   and es_.get("must_show") == cov.get("must_show") and es_.get("ms_parent") is True,
   "  no shot started there: a new one is cut like the split's pieces (video, the covering shot's searches rotated, its "
   "caption with ms_parent)")
ok([o_.get("text") for o_ in cov.get("overlays") or []] == ["BRIDGE"] and not any(s_["start"] > st_d[7] for s_ in shs)
   and "serif_title" not in json.dumps(shs) and re.search(r"1 overlay from [\d.]+ s on left out", lg_d) is not None
   and "1 later shot merged into it, template serif_title left out, 1 overlay left out" in lg_d,
   "  the covering shot's overlay from there on left out (its earlier one stays); the shot after it merged into it - its "
   "template and overlay named in one line")

# (e) a silent outro, 8 s after the last word: from the last word's end + 0.3 s
ws_e, st_e, last_e = _words(6, 8)
dur_e = round(last_e + 8.0, 2)
sh_e = _es_shots(st_e)
sh_e[-1]["template"] = dict(ES_TPL)
plan_e, lg_e = _es_plan("e", "documentary", ws_e, dur_e, sh_e)
shs, ix = _es_on(plan_e)
es_ = shs[ix[0]] if len(ix) == 1 else {}
t_, tot_ = float(es_.get("start") or 0), dur_e + 0.4
ok(len(ix) == 1 and ix[0] == len(shs) - 1 and abs(t_ - (last_e + 0.3)) < 0.011 and t_ not in st_e
   and not any(w_["s"] >= t_ for w_ in ws_e) and END_MIN <= tot_ - t_ <= END_MAX and "the silent outro" in lg_e,
   f"a silent outro (8 s after the last word): the end screen from the last word's end + 0.3 s ({t_:g} s - no sentence "
   f"start, no word inside) for the video's last {tot_ - t_:.1f} s, said")
ok(len(ix) == 1 and not any(last_e - 1.0 < s_["start"] < t_ - 0.01 for s_ in shs),
   "  no sliver of a shot before it: the split's last piece (from the last word, 0.7 s before it) moved there, the shot before "
   "runs on")

# (f) the styles whose own rule is no end card: Glass Briefing's notes, Teal Dossier's "end_screen": False
for sid in ("gta_briefing", "teal_dossier"):
    sh_ = _es_shots(st_c)
    sh_[-1]["template"] = dict(ES_TPL)
    plan_, lg_ = _es_plan(f"f{sid}", sid, ws_c, dur_c, sh_)
    sty_ = S.get(sid) or {}
    ok(bool(sty_) and plan_ is not None and not _es_on(plan_)[1]
       and lg_.count(f"{NAME} dropped - this style ends without an end card (its own rule)") == 1,
       f"{sty_.get('name') or sid}: dropped by the style's own rule (no end card) - said once, plan.json holds none")

# (g) a 4 s video; (h) two requests; (i) the member's taste
ws_g, st_g, last_g = _words(0, 6)                                    # (one sentence of 6 words: a 4 s video)
dur_g = round(last_g + 0.4, 2)
sh_g = _es_shots(st_g)
sh_g[0]["template"] = dict(ES_TPL)
plan_g, lg_g = _es_plan("g", "documentary", ws_g, dur_g, sh_g)
ok(plan_g is not None and not _es_on(plan_g)[1] and f"{NAME} dropped - no room for it" in lg_g,
   f"a {dur_g + 0.4:.1f} s video: no room for YouTube's 5 s - dropped (said), plan.json holds none")
sh_h = _es_shots(st_c)
sh_h[1]["template"] = dict(ES_TPL)
sh_h[-1]["template"] = dict(ES_TPL)
plan_h, lg_h = _es_plan("h", "documentary", ws_c, dur_c, sh_h)
shs, ix = _es_on(plan_h)
ok(len(ix) == 1 and ix[0] == len(shs) - 1 and f"shot at {st_c[1]:.1f} s: {NAME} dropped - once a video" in lg_h,
   "two requests: the last one placed, the earlier one dropped - once a video (said)")
from studio import taste as TA                                       # noqa: E402
never_ = TA.never
sh_i = _es_shots(st_c)
sh_i[-1]["template"] = dict(ES_TPL)
try:
    TA.never = lambda *a, **k: {NAME}                                # (the member's taste: never the end screen - in-process)
    plan_i, lg_i = _es_plan("i", "documentary", ws_c, dur_c, sh_i)
finally:
    TA.never = never_
ok(plan_i is not None and not _es_on(plan_i)[1] and f"the member's taste: never {NAME}" in lg_i,
   "the member's taste never wants it: dropped (said), plan.json holds none")


# (j) the planner agents' path (plan_agents.merge on a one-part split of (a)'s words, offline): the last planner puts the end
#     screen on an extra shot after the last word - a 2nd shot on the last sentence, or one past the part's end (t1 = the
#     words' duration): the merge hands it to finish (it dropped both, saying only "dropped"); switched off: as before
def _es_merge(tag, shots_):
    """(a)'s words as a one-part split (its meta.json as plan_agents.split writes it, c1.json = shots_), merged by
    plan_agents.merge with the switch as it is -> (its plan.json or None, the merge's log)"""
    slug_ = f"_gtaui_es_test_m{tag}"
    SLUGS.append(slug_)
    hd_ = os.path.join(ROOT, "projects", slug_)
    shutil.rmtree(hd_, ignore_errors=True)
    os.makedirs(os.path.join(hd_, "plan_parts"))
    with open(os.path.join(hd_, "words.json"), "w", encoding="utf-8") as fh:
        json.dump({"duration": dur_a, "words": ws_a, "language": "en"}, fh)
    lines_, plan_ = [], None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            P_ = PG.prepare(slug_, style="documentary", subject="the old bridge", log=lambda *a: None)
            n_ = len(P_["sents"])
            meta_ = {"slug": slug_, "subject": "the old bridge", "style": "documentary", "captions": False, "channel": None,
                     "com": P_["com"], "com_why": P_["com_why"], "com_by": P_["com_by"], "sentences": n_, "duration": dur_a,
                     "starts_sig": PA._sig(P_["starts"]),
                     "parts": [{"k": 1, "t0": 0.0, "t1": dur_a, "first": 0, "last": n_ - 1, "sentences": n_}]}
            for name_, obj_ in (("meta.json", meta_), ("c1.json", {"shots": shots_})):
                with open(os.path.join(hd_, "plan_parts", name_), "w", encoding="utf-8") as fh:
                    json.dump(obj_, fh)
            plan_ = PA.merge(slug_, log=lines_.append)
    except Exception as e:                                           # noqa: BLE001
        import traceback
        traceback.print_exc()
        print(f"  ({tag}: merge raised {type(e).__name__}: {e})")
    shutil.rmtree(hd_, ignore_errors=True)
    return plan_, "\n".join(map(str, lines_))


X_ES = {"start": round(last_a + 0.5, 2), "kind": "video", "queries": ["bridge skyline at dusk", "bridge river dusk", "old bridge"],
        "must_show": "the bridge at dusk", "template": dict(ES_TPL), "overlays": []}
SH_J1 = _es_shots(st_a) + [dict(X_ES)]                               # (it snaps onto the last sentence, which has its shot)
SH_J2 = _es_shots(st_a)[:-1] + [dict(X_ES, start=round(dur_a + 0.2, 2))]   # (past the part's end: t1 - 0.05 or later)
plan_j1, lg_j1 = _es_merge("j1", SH_J1)
plan_j2, lg_j2 = _es_merge("j2", SH_J2)
for what_, pl_, lg_, said_ in ((f"a 2nd shot on the last sentence ({st_a[-1]:g} s)", plan_j1, lg_j1,
                                f"a 2nd shot on the sentence at {st_a[-1]:.1f} s holds the end screen - handed on"),
                               (f"a shot past the part's end ({dur_a + 0.2:.1f} s)", plan_j2, lg_j2,
                                f"shot at {dur_a + 0.2:.1f} s holds the end screen - after the part's end")):
    shs, ix = _es_on(pl_)
    ok(len(ix) == 1 and ix[0] == len(shs) - 1 and "[plan] the end screen on the video's last" in lg_ and said_ in lg_
       and "dropped - outside its part" not in lg_ and "dropped (one shot per sentence)" not in lg_,
       f"the planner agents' merge: the last planner's end screen on {what_} reaches finish - one end screen, on the plan's "
       f"last shot, said (the merge dropped that shot, saying only 'dropped')")
E.ENDSCREEN_ON = False
try:
    plan_j3, lg_j3 = _es_merge("j3", SH_J1)
    plan_j4, lg_j4 = _es_merge("j4", SH_J2)
finally:
    E.ENDSCREEN_ON = True
ok(plan_j3 is not None and plan_j4 is not None and not _es_on(plan_j3)[1] and not _es_on(plan_j4)[1]
   and f"a 2nd shot on the sentence at {st_a[-1]:.1f} s dropped (one shot per sentence)" in lg_j3
   and "dropped - outside its part" in lg_j4 and "holds the end screen" not in lg_j3 + lg_j4,
   "  switched off: the merge as before - both shots dropped as they were, no end screen in plan.json")

# ====================================================================================== 2c. the graphics merge
print("2c. the graphics merge (switched on - plan_agents._gapply, it never re-cuts a shot; the graphics quota):")
E.ENDSCREEN_ON = True                                                # (on, as part 2b left it: parts 3-8 keep it on)
WS_M, ST_M, LAST_M = _words(4, 16)                                   # (sentences at 0.3, 4.9, 9.5, 14.1, 18.7 s; the last
DUR_M = round(LAST_M + 0.6, 2)                                       #  word ends at 26.6 s: a 27.6 s video, its last shot 8.9 s)
TOT_M = DUR_M + 0.4                                                  # (the video's length as hf_build plays it)
ES_M = {"type": NAME, "on_cut": True}


def _m_plan(style, starts_, tpl=None, ovs=None):
    """a plan.json in that style: shots 1..n on starts_ (the first at 0.0); tpl / ovs = {shot id: its template / overlays}"""
    sh_ = [{"id": i + 1, "start": s_ if i else 0.0, "kind": "video", "queries": [f"stone bridge view {i}"],
            "must_show": f"the stone bridge {i}", "overlays": []} for i, s_ in enumerate(starts_)]
    for k_, tp_ in (tpl or {}).items():
        sh_[k_ - 1]["template"] = dict(tp_)
    for k_, ov_ in (ovs or {}).items():
        sh_[k_ - 1]["overlays"] = json.loads(json.dumps(ov_))
    return {"style": style, "shots": sh_}


def _m_run(plan_, rows_=None, slug_=None):
    """plan_agents._gapply on plan_ (changed in place) -> its lines as one text: rows_ = one graphics part's rows over all its
    shots (the split's starts = the shots' own), slug_ = gmeta's slug (the member's taste reads it)"""
    gm_ = {"parts": [{"k": 1, "ids": [s_["id"] for s_ in plan_["shots"]]}] if rows_ is not None else [], "style": plan_["style"],
           "shots": {str(s_["id"]): s_["start"] for s_ in plan_["shots"]}}
    if slug_:
        gm_["slug"] = slug_
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return "\n".join(PA._gapply(plan_, gm_, {1: rows_} if rows_ is not None else {}, S.get(plan_["style"]), set(), WS_M,
                                        DUR_M))
    except Exception as e:                                           # noqa: BLE001
        import traceback
        traceback.print_exc()
        return f"(_gapply raised {type(e).__name__}: {e})"


def _m_es(plan_):
    """(the plan's shots by id, the ids of the ones holding the end screen)"""
    by_ = {s_["id"]: s_ for s_ in plan_["shots"]}
    return by_, [k_ for k_, s_ in by_.items() if (s_.get("template") or {}).get("type") == NAME]


# (a) Game Hype: an agent's row for the end screen's shot (a caption template, an overlay) and one that puts it on shot 2
mp_a = _m_plan("gamehype", ST_M, tpl={5: ES_M})
ml_a = _m_run(mp_a, [{"id": 5, "template": {"type": "gh_title", "text": "GTA 6", "at_word": "w4x2"},
                      "overlays": [{"type": "word", "text": "NEXT", "at": 0.5, "at_word": "w4x1", "dur": 2.0}]},
                     {"id": 2, "template": dict(ES_M)}])
by_, ix_ = _m_es(mp_a)
ok(ix_ == [5] and by_[5]["template"] == ES_M and by_[5].get("overlays") == []
   and "shot 5: its row left out - the end screen's shot keeps it: nothing else on that shot" in ml_a,
   "an agent's row for the end screen's shot (a caption template, an overlay): left out, said - the end screen stays, alone on "
   "its shot")
ok(not by_[2].get("template")
   and f"shot 2: its template {NAME} left out - the end screen goes on the video's last shot only" in ml_a,
   "  an agent's end screen on shot 2 (not the video's last): that template left out, said")

# (b) Documentary: an agent's end screen on the video's last shot, with an at_word
mp_b = _m_plan("documentary", ST_M)
ml_b = _m_run(mp_b, [{"id": 5, "template": dict(ES_M, at_word="w4x3")}])
by_, ix_ = _m_es(mp_b)
ok(ix_ == [5] and by_[5]["template"] == ES_M and "its at_word 'w4x3' left out" in ml_b
   and f"shot at {ST_M[-1]:.1f} s: {NAME} kept on the video's last {TOT_M - ST_M[-1]:.1f} s - " in ml_b,
   "an agent's end screen on the video's last shot (Documentary): kept on its cut - its at_word left out (said)")

# (c) an old plan (made while it was on, or a hand edit): mid-video and on a 3 s last shot
st6_ = ST_M + [round(TOT_M - 3.0, 2)]
mp_c = _m_plan("gamehype", st6_, tpl={3: ES_M, 6: ES_M})
ml_c = _m_run(mp_c)
ok(not _m_es(mp_c)[1] and f"shot at {st6_[2]:.1f} s: {NAME} dropped - the end screen goes on the video's last shot only" in ml_c
   and f"shot at {st6_[5]:.1f} s: {NAME} dropped - the video's last shot is 3.0 s long" in ml_c,
   "an old plan's end screens mid-video and on a 3 s last shot: both dropped in the final pass, one plain line each (the merge "
   "never re-cuts a shot)")

# (d) an old plan's end screen on the last shot with an overlay, an at_word and on_cut false
mp_d = _m_plan("gamehype", ST_M, tpl={5: {"type": NAME, "on_cut": False, "at_word": "w4x3", "line": "Watch this next"}},
               ovs={5: [{"type": "word", "text": "NEXT", "at": 1.0, "dur": 2.0}]})
ml_d = _m_run(mp_d)
by_, ix_ = _m_es(mp_d)
ok(ix_ == [5] and by_[5]["template"] == {"type": NAME, "on_cut": True, "line": "Watch this next"}
   and by_[5].get("overlays") == [] and 'on its cut ("on_cut": true)' in ml_d
   and "its at_word 'w4x3' left out, 1 overlay left out" in ml_d,
   "an old plan's end screen on the last shot with an overlay, an at_word and on_cut false: kept - on its cut, the at_word and "
   "the overlay left out, its line kept (one line)")

# (e) Glass Briefing (its own rule: no end card), (f) the member's taste, (g) switched off - end_screen_kept itself
mp_e = _m_plan("gta_briefing", ST_M, tpl={5: ES_M})
ml_e = _m_run(mp_e)
ok(S.get("gta_briefing") is not None and not _m_es(mp_e)[1]
   and ml_e.count(f"{NAME} dropped - this style ends without an end card (its own rule)") == 1,
   "Glass Briefing (its own rule: no end card): an old plan's end screen dropped in the final pass, said once")
from studio import taste as TA                                       # noqa: E402
nv_m = TA.never
mp_f = _m_plan("documentary", ST_M, tpl={5: ES_M})
try:
    TA.never = lambda *a, **k: {NAME}                                # (the member's taste: never the end screen - in-process)
    ml_f = _m_run(mp_f, slug_="_gtaui_es_test_gtaste")
finally:
    TA.never = nv_m
ok(not _m_es(mp_f)[1] and f"{NAME} dropped - the member's taste: never {NAME}" in ml_f,
   "the member's taste never wants it: dropped in the final pass (said)")
said_m, sh_m = [], _m_plan("documentary", ST_M, tpl={5: ES_M})["shots"]
E.ENDSCREEN_ON = False
try:
    PG.end_screen_kept(sh_m, TOT_M, S.get("documentary"), lambda k_, m_: said_m.append((k_, m_)))
except Exception as e:                                               # noqa: BLE001
    said_m.append(("raised", f"{type(e).__name__}: {e}"))
finally:
    E.ENDSCREEN_ON = True
ok(not _m_es({"shots": sh_m})[1] and said_m == [("off", f"shot at {ST_M[-1]:.1f} s: {NAME} dropped - {E.OFF_WHY}")],
   "plan_gemini.end_screen_kept honours the switch itself: switched off, it drops it with check_template's own line (kind off)")

# (h) the graphics quota: other - never a caption (its caption-share WARN came back while it was on) or a signature device
stq_ = S.get("gamehype")
with contextlib.redirect_stdout(io.StringIO()):
    mq_ = PA.gquota(stq_) or {}
    mp_q = _m_plan("gamehype", ST_M, tpl={1: {"type": (mq_.get("sig") or ["gh_bars"])[0]}, 5: ES_M})
    mrep_ = PA._gquota_report(mp_q, {"quota": mq_, "slug": "x", "parts": [{"k": 1, "ids": [1, 2, 3, 4, 5], "t0": 0, "t1": DUR_M,
                                                                           "quota": {"min": 1, "cap": 0.4}}]}, stq_)
    mmix_ = PA.gmix(mp_q["shots"], PA._classifier(stq_, mq_))
    mold_ = PA._classifier(stq_, dict(mq_, cap=list(mq_.get("cap") or []) + [NAME]))(NAME)
    mdc_ = PA.device_class(NAME, stq_)
ok(mdc_ == "other" and NAME not in (mq_.get("sig") or []) and NAME not in (mq_.get("cap") or []) and mold_ == "other",
   "the graphics quota: the end screen is other (the video's structure, like a chapter card) - never a signature device or a "
   "caption, also in a split made while it was on (its quota listed it as a caption)")
ok(bool(mq_) and not [x for x in mrep_ if "WARN" in x] and mmix_["other"].get(NAME) == 1 and NAME not in mmix_["cap"]
   and any(f"other ({NAME} 1)" in x for x in mrep_),
   "  a part with one signature device and the end screen: no WARN (counted as a caption it was 50 % of its graphics, over 40 %)")

# (i) the graphics prompt (plan_agents._gprompt): its agent is told the end screen's shot takes no row (the merge leaves one out)
#     - switched off, not a word of it (the merge takes a row there then)
rows_g = [{"id": s_["id"], "t0": s_["start"], "t1": (ST_M[k_ + 1] if k_ + 1 < len(ST_M) else TOT_M), "said": "w", "shot": s_}
          for k_, s_ in enumerate(_m_plan("gamehype", ST_M, tpl={5: ES_M})["shots"])]
gp_ = {}
for on_ in (True, False):
    E.ENDSCREEN_ON = on_
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            gp_[on_] = PA._gprompt("_gtaui_es_test_gp", {"k": 1, "t0": 0.0, "t1": TOT_M}, 1, rows_g, S.get("gamehype"), "", "",
                                   [], [], [])
    except Exception as e:                                           # noqa: BLE001
        gp_[on_] = f"(_gprompt raised {type(e).__name__}: {e})"
    finally:
        E.ENDSCREEN_ON = True
ok("- Shot 5 holds the end screen" in gp_[True] and "write no row for it" in gp_[True]
   and "holds the end screen" not in gp_[False],
   "the graphics prompt tells its agent the end screen's shot (5) takes no row - nothing else goes on it; switched off, not a "
   "word of it (the merge takes a row there then)")

E.ENDSCREEN_ON = True                                                # (on, as shipped: parts 3-8 check its drawing)
# ====================================================================================== 3. the slots
print("3. the slots (YouTube's \"1 video, 1 subscribe\"):")
SL = E.slots()
vx, vy, vw, vh = SL["video"]
cx, cy, r = SL["subscribe"]
want = (43.789, 566.916, 619.789, 348.632, 1728.000, 741.201, 148.211)
ok(all(abs(a - b) < 0.01 for a, b in zip((vx, vy, vw, vh, cx, cy, r), want)),
   f"the measured fractions in page px: video {vx:.2f}, {vy:.2f}, {vw:.2f} x {vh:.2f}; circle ({cx:.2f}, {cy:.2f}) r {r:.2f}")
ok(abs((vy + vh / 2) - cy) < 0.5 and abs(vx - (1920 - (cx + r))) < 0.5 and abs(vh / vw - 9 / 16) < 1e-4,
   f"  their geometry checks out: centres level ({vy + vh / 2:.2f} / {cy:.2f}), the same margin left and right ({vx:.2f} / "
   f"{1920 - cx - r:.2f}), the video 16:9")


def inside_rect(x, y, box, pad=0.0):
    return box[0] + pad < x < box[2] - pad and box[1] + pad < y < box[3] - pad


def box_hits(b, rect, circ):
    """a box (x0, y0, x1, y1) overlaps the video slot or the circle"""
    ov = min(b[2], rect[2]) - max(b[0], rect[0]) > 0.5 and min(b[3], rect[3]) - max(b[1], rect[1]) > 0.5
    nx, ny = max(b[0], min(circ[0], b[2])), max(b[1], min(circ[1], b[3]))
    return ov or math.hypot(nx - circ[0], ny - circ[1]) < circ[2] - 0.5


CASES = [("an English line", "WATCH THIS NEXT", "SUBSCRIBE", "en"), ("an accented line", "À VOIR ENSUITE", "S'ABONNER", "fr"),
         ("a two-line call", "THE ONE VIDEO YOU HAVE TO WATCH RIGHT AFTER THIS ONE IS OVER", "SUBSCRIBE TO THE CHANNEL NOW", "en"),
         ("an Arabic line", "شاهد التالي", "اشتراك", "ar"), ("no line, no pill", "", "", "en")]
for what, line, sub, _lang in CASES:                                 # (_lang: the line's language, for the reader)
    L = E.layout(line, sub)
    rect, circ = L["video"], L["circle"]
    bezel = L["bezel"]
    pts = L["arrow"] + L["head"]
    hits = [n for n, b in (("title", L["title"]), ("pill", L["pill"])) if b and box_hits(b, rect, circ)]
    hits += ["arrow"] if any(inside_rect(x, y, (bezel[0] - 6, bezel[1] - 6, bezel[2] + 6, bezel[3] + 6)) or
                             math.hypot(x - circ[0], y - circ[1]) < circ[2] + E.RING + 6 for x, y in pts) else []
    frame_ok = all(0 <= b[0] and b[2] <= 1920 and 0 <= b[1] and b[3] <= 1080 for b in (L["bezel"], L["ring"]) + tuple(
        x for x in (L["title"], L["pill"]) if x))
    ok(not hits and frame_ok, f"{what}: nothing it draws sits in the slots (or on the frames: the arrow stops 6 px+ short) and "
                              f"everything is inside the picture" + (f" - in a slot: {hits}" if hits else ""))
    if what == "a two-line call":
        ok(len(L["lines"]) == 2 and L["fs"] >= 64 and all(U.text_w(x, L["fs"], U.HUD, 900, L["ls"]) <= E.TITLE_W + 0.5 for x in L["lines"]),
           f"  too long for one line: two balanced lines at {L['fs']} px, each inside {E.TITLE_W} px")
    if what == "an Arabic line":
        ok(L["rtl"] and L.get("pill_rtl") and L["ls"] == 0.0, "  right to left (the title and the pill), no letter-spacing")
d0 = call()
el0, mel0 = d0["el"], main_el(d0["el"])
ok(f'class="gtu-endscreen-vg" style="left:{vx:.2f}px;top:{vy:.2f}px;width:{vw:.2f}px;height:{vh:.2f}px"' in el0
   and f"M{cx - r:.2f} {cy:.2f}A{r:.2f} {r:.2f} 0 1 0 {cx + r:.2f} {cy:.2f}" in el0
   and f'class="gtu-endscreen-cg" style="left:{cx - r:.2f}px;top:{cy - r:.2f}px;width:{2 * r:.2f}px;height:{2 * r:.2f}px"' in el0,
   "drawn exactly there: the video frame's glass = the video element, the ring's inner edge and its glass = the subscribe circle")
PICTURE = re.compile(r"<img|<image|<video|url\((?!#)")           # (url(#...) = its own SVG gradients / mask, no picture)
ok(mel0 and not PICTURE.search(mel0) and "avatar" not in el0 and "RECREATION" not in el0 and "gtu-hon" not in el0,
   "  the frames stay empty (no picture, no clip, no avatar inside: YouTube draws the video and the channel picture), no chip")
ok(d0["frame"] and d0["frame"].get("kind") == K.CARD, "  it declares a \"card\" frame (no game tag on its shot)")

# ====================================================================================== 4. its planner lines
print("4. its planner lines (offered to the planners since the rebuild):")
mine = E.PLANNER_LINE
ok('"on_cut":true' in mine and all(w in mine for w in ("LAST shot", "5-20 s", '"1 video, 1 subscribe"', "nothing else on that",
                                                       "once a video", "never in a Short")) and GU.LINE_RX.match(mine.strip()),
   "PLANNER_LINE: on the cut, the video's last shot only, 5-20 s, YouTube's template, nothing else on it, once a video, never a Short "
   "(GTA_BORROW's format)")
ev_ = E.EVERY_LINE
ok('"on_cut":true' in ev_ and "<" not in ev_.split("}}")[0] and GU.LINE_RX.match(ev_.strip()) and "video's language" in ev_,
   "  EVERY_LINE: on the cut, its words in the video's language by themselves - no placeholder a planner could copy")
# a style's own "no end card" rule (plan_gemini's own regex too, once it has one): neither line may read as one
NO_END_RX = [re.compile(r"\b(?:no|never an?) end[ -]?(?:card|screen)s?\b", re.I)]
NO_END_RX += [x for x in (getattr(PG, "NO_END", None),) if hasattr(x, "search")]
WHERE_ = ("closing line or outro", "the plan check sets it on the video's last 5-20 s by itself, never cut")
ok(all(w in x for w in WHERE_ for x in (mine, ev_))
   and not any(w in x for w in ("a shorter outro gets none", "the outro after the last") for x in (mine, ev_))
   and not any(r_.search(x) for r_ in NO_END_RX for x in (mine, ev_)),
   "  both say where it goes - the video's LAST shot (its closing line or outro), the plan check sets it on the video's last 5-20 s "
   "by itself, never cut (no more 'a shorter outro gets none') - and neither reads as a style's own 'no end card' rule")

# ====================================================================================== 5. bad / missing values
print("5. bad / missing values never crash:")
LONG_SUB = "SUBSCRIBE TO THE CHANNEL RIGHT NOW PLEASE"
CALLS = [   # (what, kwargs, t0, dur, drawn?, a phrase it says, theme, accent)
    ("all defaults", {}, 0.0, 8.05, True, None, "gamehype", None),
    ("an outro of 4 s", {}, 0.0, 4.05, False, "YouTube's end screen needs 5-20 s", "gamehype", None),
    ("an outro of exactly 5 s", {}, 0.0, 5.05, True, None, "gamehype", None),
    ("an outro of 25 s", {}, 3.0, 25.05, True, None, "gamehype", None),
    ("no footage", {"bg": None}, 0.0, 8.05, False, "this shot has none", "gamehype", None),
    ("a file that is not there", {"bg": os.path.join(TMP, "nope.mp4")}, 0.0, 8.05, False, "is not a file", "gamehype", None),
    ("footage as a number", {"bg": 7}, 0.0, 8.05, False, "this shot has none", "gamehype", None),
    ("a still picture", {"bg": STILL}, 0.0, 8.05, True, None, "gamehype", None),
    ("t0 junk", {}, "soon", 8.05, False, "no numbers", "gamehype", None),
    ("dur NaN", {}, 0.0, float("nan"), False, "no numbers", "gamehype", None),
    ("dur None", {}, 0.0, None, False, "no numbers", "gamehype", None),
    ("a line as a list", {"line": ["Watch", "this", 7, None]}, 0.0, 8.05, True, None, "gamehype", None),
    ("a line as a dict", {"line": {"text": "x"}}, 0.0, 8.05, True, None, "gamehype", None),
    ("no line", {"line": ""}, 0.0, 8.05, True, None, "gamehype", None),
    ("an accent word not in it", {"accent_word": "zzz"}, 0.0, 8.05, True, "is not in its line", "gamehype", None),
    ("an accent word as a number", {"accent_word": 5}, 0.0, 8.05, True, None, "gamehype", None),
    ("no pill", {"subscribe": ""}, 0.0, 8.05, True, None, "gamehype", None),
    ("a long pill word", {"subscribe": "ABONNIEREN SIE JETZT"}, 0.0, 8.05, True, None, "gamehype", None),
    ("a pill word far too long", {"subscribe": LONG_SUB}, 0.0, 8.05, True, "too long for the pill", "gamehype", None),
    ("a very long line", {"line": "The one video you have to watch right after this one is over"}, 0.0, 8.05, True, None, "gamehype", None),
    ("a line far too long", {"line": "Watch " + "x" * 160}, 0.0, 8.05, True, "too long to fit", "gamehype", None),
    ("junk step words", {"video_word": ["x", 3], "sub_word": 3.5}, 0.0, 8.05, True, None, "gamehype", None),
    ("an accented line", {"line": "À voir ensuite", "subscribe": "S'abonner"}, 0.0, 8.05, True, None, "gamehype", None),
    ("an Arabic line", {"line": "شاهد التالي", "subscribe": "اشتراك"}, 0.0, 8.05, True, None, "gamehype", None),
    ("a light accent (Briefing Room green)", {}, 0.0, 8.05, True, None, "gta_briefing", None),
    ("an accent that is no colour", {}, 0.0, 8.05, True, None, "gamehype", "var(--x)"),
    ("a style that is not GTA (Deep Dive)", {}, 0.0, 8.05, True, None, "deepdive", None),
]
res = {}
for what, kw, t0, dur, drawn, says, theme, acc in CALLS:
    res[what] = call(kw, t0, dur, theme, acc)
crashed = [f"{w}: {x['err']}" for w, x in res.items() if x["err"]]
ok(not crashed, f"{len(CALLS)} calls with good, odd and junk values: none raised" + (f" ({crashed[:3]})" if crashed else ""))
wrong = [w for w, kw, t0, dur, drawn, says, th, ac in CALLS if bool(res[w]["r"]) != drawn or (drawn and not res[w]["el"])
         or (not drawn and (res[w]["el"] or res[w]["js"]))]
ok(not wrong, "  drawn when it can, nothing at all (no element, no timeline) when it cannot" + (f" - wrong: {wrong}" if wrong else ""))
mute = [w for w, kw, t0, dur, drawn, says, th, ac in CALLS if says and says not in res[w]["log"]]
ok(not mute, "  and it says why (no footage, a file not there, under 5 s, no numbers, an accent word not in its line)"
   + (f" - silent: {mute}" if mute else ""))
x = res["an outro of 25 s"]
ok(re.search(r'class="clip tpl gtu-endscreen" data-start="8\.000" data-duration="20\.050"', x["el"]) is not None
   and 'data-start="8.000" data-duration="20.050" data-track-index="4" data-media-start="5.300"' in x["el"],
   "an outro of 25 s (3-28 s): the end screen takes its last 20 s (from 8.00 s), its bed on the frame the shot shows there")
x = res["an outro of exactly 5 s"]
ok(re.search(r'class="clip tpl gtu-endscreen" data-start="0\.000" data-duration="5\.050"', x["el"]) is not None
   and re.search(r'\.gtu-endscreen-bk",\{opacity:0\},\{opacity:1,duration:0\.42,ease:"power2\.in"\},4\.550\)', x["js"]) is not None,
   "  exactly 5 s: all of it, black in its last 0.45 s")
ok('<img id="gtues1b" class="full"' in res["a still picture"]["el"] and "<video" not in res["a still picture"]["el"],
   "  a still picture as the bed: an <img> (never a clip in a picture element)")
ok("gtu-endscreen-t" not in res["no line"]["el"] and "gtu-endscreen-t" not in res["a line as a dict"]["el"]
   and 'gtu-endscreen-p"' not in res["no pill"]["el"], "  no line: no title; no pill word: no pill")
ok(">WATCH</span>" in res["a line as a list"]["el"] and ">7</span>" in res["a line as a list"]["el"], "  a line as a list: its words")
pm = re.search(r'class="gtu-endscreen-p" style="left:([\d.]+)px;top:[\d.]+px;width:([\d.]+)px[^>]*><i></i><b style="font-size:(\d+)px',
               res["a long pill word"]["el"])
ok(pm is not None and float(pm.group(2)) <= 340.5 and float(pm.group(1)) + float(pm.group(2)) <= 1898 and 22 <= int(pm.group(3)) < 42,
   f"  a long pill word: smaller type, the pill 340 px at most, inside the picture (left, width, size: {pm.groups() if pm else None})")
ok('gtu-endscreen-p"' not in res["a pill word far too long"]["el"] and 'gtu-endscreen-t"' in res["a pill word far too long"]["el"]
   and 'gtu-endscreen-t"' not in res["a line far too long"]["el"] and 'gtu-endscreen-p"' in res["a line far too long"]["el"],
   "  a pill word / a line far too long to fit at its smallest size: left out and said, never drawn cut off (the rest stays)")
ok(res["a very long line"]["el"].count('class="gtu-endscreen-l"') == 2 and 'font-size:116px' in res["a very long line"]["el"],
   "  a very long line (60 letters): two balanced lines (116 px)")
ok(all(f">{w}</span>" in res["an accented line"]["el"] for w in ("À", "VOIR", "ENSUITE")) and "S&#x27;ABONNER" in res["an accented line"]["el"],
   "  an accented line: drawn in capitals as written (À VOIR ENSUITE, S'ABONNER)")
ar = res["an Arabic line"]["el"]
ok('class="gtu-endscreen-t" ' in ar and re.search(r'class="gtu-endscreen-t"[^>]*dir="rtl"', ar) is not None
   and re.search(r'class="gtu-endscreen-p"[^>]*dir="rtl"', ar) is not None and "التالي" in ar and "اشتراك" in ar,
   "  an Arabic line: its words, right to left (the title and the pill)")
ok("color:#0B0D12" in res["a light accent (Briefing Room green)"]["el"] and "color:#FFFFFF" in el0,
   "  the pill's word is dark on a light accent (Briefing Room's green), white on Game Hype's pink")
ok('stop-color="#FF2E93"' in res["an accent that is no colour"]["el"], "  an accent that is no colour: Game Hype's pink, never a crash")
ok('stop-color="#E9B44C"' in res["a style that is not GTA (Deep Dive)"]["el"], "  on a style that is not GTA (Deep Dive): its accent")
alljs = "\n".join(x["js"] for x in res.values())
allel = "\n".join(x["el"] for x in res.values())
ok(not re.search(r"[:,(\[]\s*-?(nan|inf|infinity|undefined|None)\b", alljs, re.I), "no NaN / Infinity / None in any timeline value")
p_ = js_ok(alljs)
ok(p_ is not False, "every call's timeline parses as JavaScript" + (" (node not found: skipped)" if p_ is None else ""))
calls = re.findall(r"\btl\.(\w+)\(", alljs)
tl = FX._tl_calls(alljs)
ok(calls and set(calls) <= {"set", "to", "fromTo", "from"} and len(tl) == len(calls) and all(c[4] for c in tl)
   and not re.search(r"gsap\.|onUpdate|onComplete|onStart|function|=>|\.call\(|\.add\(", alljs),
   f"studio.fastx._tl_calls reads every tween ({len(tl)} literal tl calls, every time and length read; no runtime tween, callback "
   f"or gsap.* call)")
eases = re.findall(r"ease:([^,}]+)", alljs)
ok(eases and all(re.fullmatch(r'"[A-Za-z0-9.()]+"', e_.strip()) for e_ in eases), f"  named eases only ({len(set(eases))} kinds)")
txt = allel + alljs + E.CSS
ok(not BANNED.search(txt) and not re.search(r"\bDate\b", txt),
   "nothing emitted holds http, three, Math.random, Date, document.fonts or getBoundingClientRect")
ids = set(re.findall(r'\bid="([^"]+)"', allel))
ok(all(i.startswith("gtues") for i in ids) and all(s_.startswith("#gtues") for s_ in re.findall(r'tl\.\w+\("([^"]+)"', alljs)),
   f"  every id it writes and every selector it tweens is scoped by its element id ({len(ids)} ids)")
dry_out = io.StringIO()
with contextlib.redirect_stdout(dry_out):
    dry1, dry2 = PG._dry(E.gta_ui_endscreen, "gamehype", {}), PG._dry(E.gta_ui_endscreen, "gamehype", {}, footage=False)
ok(dry1 is None and dry2 is None, "the planner's dry build passes (with and without footage)")
dry_said = dry_out.getvalue().strip()
ok(not dry_said, "  and says nothing (at 4 s it draws nothing: its 'make the last shot 5-20 s' line never reaches a plan's log)"
   + (f" - said: {dry_said[:120]!r}" if dry_said else ""))
from studio import vlang as VL                                       # noqa: E402
try:                                                                 # the video's own language: the page's, else its words.json
    VL.use("it")                                                     # (Italian: studio/vlang.py tells it, WORDS has no row for it)
    it_, it_en = call(), call({"line": "Watch this next!", "subscribe": "SUBSCRIBE"})
    VL.use("fr")
    fr_s, fr_l = call({"subscribe": "SUBSCRIBE"}), call({"line": "À voir ensuite"})
finally:
    VL.use("en")
ja_ = call(wd={"language": "ja"})                                    # (the page says English: its project's words.json, Japanese)
xx_ = call(wd={"words": [{"w": "zzq", "s": round(i * 0.3, 2), "e": round(i * 0.3 + 0.2, 2)} for i in range(30)]})   # (vlang: "")
no_row = {"Italian": it_, "Italian, a planner's English words": it_en, "Japanese (its words.json)": ja_,
          "a language studio/vlang.py cannot tell": xx_}
wrong_l = [k for k, x in no_row.items()
           if not (x["r"] and all(c in x["el"] for c in ('class="gtu-endscreen-vg"', 'class="gtu-endscreen-cg"', "gtu-endscreen-am"))
                   and "gtu-endscreen-t" not in x["el"] and 'gtu-endscreen-p"' not in x["el"]
                   and not re.search(r"WATCH|SUBSCRIBE", x["el"]) and not PICTURE.search(main_el(x["el"]))
                   and x["log"].count("no words of its own in this video's language") == 1)]
ok(not wrong_l, "a video in a language with no words of its own here (Italian, Japanese from its words.json, one studio/vlang.py "
                "cannot tell): the frames and the arrow only - no call to action, no pill, never English words - said once, nothing "
                "in the slots" + (f" - wrong: {wrong_l}" if wrong_l else ""))
ok("language (it):" in it_["log"] and "language (ja):" in ja_["log"]
   and "(not English, one studio/vlang.py has no words for)" in xx_["log"]
   and "its English 'WATCH THIS NEXT!' / 'SUBSCRIBE' left out" in it_en["log"],
   "  it says which language, and the planner's English words it left out (Watch this next! / SUBSCRIBE on an Italian video)")
ok(fr_s["r"] and "S&#x27;ABONNER" in fr_s["el"] and ">SUBSCRIBE<" not in fr_s["el"] and ">ENSUITE</span>" in fr_s["el"]
   and "its subscribe 'SUBSCRIBE' is English and this video is in fr" in fr_s["log"],
   "a French video: a planner's English pill word (SUBSCRIBE) is S'ABONNER instead (said); its line in French by itself")
ok(fr_l["r"] and all(f">{w}</span>" in fr_l["el"] for w in ("À", "VOIR", "ENSUITE")) and "is English" not in fr_l["log"],
   "  a planner's own French line (À voir ensuite): kept, in capitals")
co_win = lambda t0, dur: [(round(max(float(t0), float(t0) + float(dur) - 0.05 - E.MAX_S), 3), round(float(t0) + float(dur), 3))]
co_bad = [w for w, kw, t0, dur, drawn, says, th, ac in CALLS if res[w]["caps_off"] != (co_win(t0, dur) if drawn else None)]
ok(not co_bad, "a drawn call asks for no captions while it is on screen - ctx.caps_off = [(its start, t0 + dur)]: its cut, on an "
               "outro over 20 s its last 20 s (25 s: from 8.00 s - the narration before keeps its subtitles), as gta_ui_reply "
               "does (hf_build draws none there, nor Game Hype's one-word captions); nothing drawn: ctx.caps_off untouched"
   + (f" - wrong: {[(w, res[w]['caps_off']) for w in co_bad[:3]]}" if co_bad else ""))


def _boom(*a, **k):
    raise RuntimeError("a probe")


script_ = U.script
U.script = _boom                                                     # (an error after it asked for no captions: all rolled back)
try:
    boom = call()
finally:
    U.script = script_
ok(boom["r"] is None and not boom["el"] and not boom["js"] and not boom["caps_off"] and boom["frame"] is None
   and "RuntimeError: a probe" in boom["log"],
   "  one that fails after it asked (an error in its timeline): rolled back with what it drew - no captions window left behind")

# ====================================================================================== 6. real pages
print("6. real pages (hf_build):")
from studio import hf_build                                          # noqa: E402
ROCK = {"platform": "youtube", "kind": "video", "from": 0, "to": 5, "channel": "Rockstar Games", "title": "Grand Theft Auto V: The Official Trailer",
        "query": "Grand Theft Auto V official trailer"}


def build(slug, style, shots, words, total, lang=None, captions=False):
    """a scratch project in projects/<slug> built by hf_build (captions: the plan's) -> (its build log, its page)"""
    SLUGS.append(slug)
    hd = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    ff("-f", "lavfi", "-t", f"{total + 0.5:.2f}", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd, "voice.wav"))
    reg = {}
    for i, s_ in enumerate(shots, 1):
        s_.update(id=i, queries=["x"], must_show="x", overlays=[])
        s_.setdefault("kind", "video")
        end_ = shots[i]["start"] if i < len(shots) else total
        clip(os.path.join(hd, "media", f"shot_{i}.mp4"), end_ - s_["start"] + 0.8, hue=i * 47)
        reg[str(i)] = dict(ROCK, file=f"media/shot_{i}.mp4")
    wd = {"duration": round(total - 0.4, 3), "audio": os.path.join(hd, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.25} for w, s in words]}
    if lang:
        wd["language"] = lang
    json.dump(wd, open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    json.dump({"subject": "end screen test", "motion": True, "theme": style, "style": style, "cuts_only": True, "burns": 0, "wipes": 0,
               "glitch": False, "icons": False, "money_rain": False, "captions": captions, "shots": shots},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    json.dump(reg, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(slug)
    return out.getvalue(), open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()


def tags(pg):
    return [float(a) for a, _d in re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt', pg)]


def scripts(pg):
    return "\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg))


try:
    # ---- A. Game Hype (a GTA style), English: a held HUD before it, a planner's at_word that on_cut beats
    W_A = [("In", 0.3), ("GTA", 0.6), ("6", 0.8), ("the", 1.0), ("cops", 1.3), ("remember", 1.8), ("you", 2.3), ("cameras", 3.4),
           ("see", 3.9), ("your", 4.2), ("face", 4.5), ("and", 5.0), ("car", 5.4), ("drive", 6.4), ("away", 7.0), ("fast", 7.6),
           ("watch", 10.6), ("this", 10.85), ("next", 11.1), ("and", 11.9), ("subscribe", 12.2)]
    SH_A = [{"start": 0.0}, {"start": 3.0, "template": {"type": "gta_guide_wanted", "stars": 2, "clues": [["camera", "cameras"], ["face", "face"]]}},
            {"start": 6.0}, {"start": 9.0, "template": {"type": NAME, "on_cut": True, "at_word": "subscribe", "line": "Watch this next"}}]
    lg, pg = build("_gtaui_es_test_a", "gamehype", SH_A, W_A, 17.0, captions=True)   # (the plan's captions on: none under it)
    m = re.search(r'<div id="(gtues\d+)" class="clip tpl gtu-endscreen" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)
    eid = m.group(1) if m else "none"
    ok(m is not None and m.group(2) == "9.000" and m.group(3) == "8.050" and "is not used: \"on_cut\": true keeps it on the cut" in lg,
       f"Game Hype: on the cut (9.00 s) for the whole outro (8.05 s), whatever the planner's at_word said (the build log says so)")
    ok(re.search(r'<video id="' + eid + r'b" class="clip full" data-start="9\.000" data-duration="8\.050" data-track-index="4" '
                 r'data-media-start="0\.300"[^>]*src="media/mm\d+_shot_4\.mp4"', pg) is not None,
       "  its bed is the outro's own footage, on the frame the shot shows (0.3 s in, like the shot's own clip)")
    ok(re.search(r'tl\.set\("#' + eid + r' \.gtu-endscreen-b1",\{opacity:1\},10\.600\);', pg) is not None
       and re.search(r'\.gtu-endscreen-am",\{strokeDashoffset:[\d.]+\},\{strokeDashoffset:0,duration:0\.44,ease:"power2\.inOut"\},10\.160\)', pg)
       is not None, "  the arrow lands ON 'watch' (10.60 s): the frame locks in there, the arrow paints on from 10.16 s")
    ok(re.search(r'#' + eid + r' \.gtu-endscreen-p",\{opacity:0,scale:0\.3\},\{[^}]*\},12\.080\)', pg) is not None
       and re.search(r'\.gtu-endscreen-cp",\{scale:1\},\{scale:1\.05,duration:0\.08,ease:"power2\.out"\},12\.200\)', pg) is not None,
       "  the pill springs ON 'subscribe' (peaks on 12.20 s) and the ring answers it")
    ok("shot 2: gta_guide_wanted stays on through 1 cut (over shot 3)" in lg and "WARNING" not in lg,
       "  the wanted HUD before it stays on over the next plain shot and stops at the end screen (no WARNING)")
    hud = re.search(r'id="gyw\d+" class="clip tpl gyw" data-start="3\.000" data-duration="([\d.]+)"', pg)
    ok(hud is not None and 3.0 + float(hud.group(1)) <= 9.0, f"  (the HUD ends at {3.0 + float(hud.group(1)) if hud else '?'} s, before the end screen)")
    tg = tags(pg)
    ok(0.0 in tg and 6.0 in tg and not any(9.0 <= t_ < 17.0 for t_ in tg), f"  no game tag on it; the plain GTA 5 shots keep theirs ({tg})")
    cp = [float(x) for x in re.findall(r'class="clip cap" data-start="([\d.]+)"', pg)]
    ok(any(t_ < 9.0 for t_ in cp) and not any(9.0 <= t_ < 17.0 for t_ in cp),
       f"  no captions under it (its ctx.caps_off: hf_build draws none from its cut to the end); the ones before it stay ({cp})")
    ok(pg.count(".gtu-endscreen-t{") == 1 and ".gtu-endscreen-w.hot{color:#FF2E93}" in pg and pg.count(">THIS</span>") == 1,
       "  our sheet on the page once, in the host accent (Game Hype's pink); the line as planned, in capitals")
    seg = pg[pg.find(f'<div id="{eid}" class="clip tpl gtu-endscreen"'):].split("\n", 1)[0]
    ok(seg.startswith(f'<div id="{eid}"') and "RECREATION" not in seg and "gtu-hon" not in seg and not PICTURE.search(seg),
       "  no honesty chip on it (no game UI; the wanted HUD before it has its own), nothing inside its frames")
    pa = js_ok(scripts(pg))
    ok(pa is not False, "  the page's timeline parses" + (" (node not found: skipped)" if pa is None else ""))
    mine_tl = [c for c in FX._tl_calls(scripts(pg)) if c[1] and eid in c[1]]
    ok(mine_tl and all(c[4] for c in mine_tl), f"  Fast export reads every one of its {len(mine_tl)} tweens on the page")

    # ---- B. Documentary (not a GTA style), Arabic, a 25 s outro: its last 20 s, right to left, the house pace (nothing said)
    W_B = [("في", 0.4), ("هذه", 0.8), ("القصة", 1.2), ("نرى", 1.8), ("كل", 2.4), ("شيء", 3.0)]
    SH_B = [{"start": 0.0}, {"start": 4.0, "template": {"type": NAME, "on_cut": True}}]
    lg, pg = build("_gtaui_es_test_b", "documentary", SH_B, W_B, 29.0, lang="ar")
    m = re.search(r'<div id="(gtues\d+)" class="clip tpl gtu-endscreen" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)
    eid = m.group(1) if m else "none"
    ok(m is not None and m.group(2) == "9.000" and m.group(3) == "20.050"
       and re.search(r'<video id="' + eid + r'b"[^>]*data-start="9\.000"[^>]*data-media-start="5\.300"', pg) is not None,
       "Documentary (not GTA), a 25 s outro: the end screen is its last 20 s (9.00 s on), its bed on the frame the shot shows there")
    ok(re.search(r'class="gtu-endscreen-t"[^>]*dir="rtl"', pg) is not None and "شاهد" in pg and "التالي" in pg and "اشتراك" in pg
       and re.search(r'class="gtu-endscreen-w w1 hot"[^>]*>التالي<', pg) is not None,
       "  the video's language (Arabic) when the planner gave no words: right to left, its last word in the accent")
    ok(".gtu-endscreen-w.hot{color:#E9B44C}" in pg and 'stop-color="#E9B44C"' in pg and not tags(pg),
       "  in Documentary's own accent; no game tags in a style that is not GTA")
    ok(re.search(r'tl\.set\("#' + eid + r' \.gtu-endscreen-b1",\{opacity:1\},10\.720\);', pg) is not None
       and re.search(r'#' + eid + r' \.gtu-endscreen-p",\{opacity:0,scale:0\.3\},\{[^}]*\},10\.000\)', pg) is not None,
       "  nothing said in the outro: the house pace (the lock-in 1.72 s in, the pill 1.0 s in)")
    pb = js_ok(scripts(pg))
    ok(pb is not False and "WARNING" not in lg, "  the page's timeline parses, no WARNING")

    # ---- C. Sunset Syllabus, French: an accented line, the arrow ON "ensuite"
    W_C = [("Dans", 0.3), ("GTA", 0.6), ("6", 0.8), ("la", 1.0), ("police", 1.3), ("voit", 1.8), ("tout", 2.2), ("ensuite", 4.6)]
    SH_C = [{"start": 0.0}, {"start": 3.0, "template": {"type": NAME, "on_cut": True}}]
    lg, pg = build("_gtaui_es_test_c", "gta_guide", SH_C, W_C, 9.0, lang="fr")
    m = re.search(r'<div id="(gtues\d+)" class="clip tpl gtu-endscreen" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)
    eid = m.group(1) if m else "none"
    ok(m is not None and m.group(2) == "3.000" and ">À</span>" in pg and ">ENSUITE</span>" in pg and "S&#x27;ABONNER" in pg
       and ".gtu-endscreen-w.hot{color:#FF6289}" in pg,
       "Sunset Syllabus in French: the accented line (À VOIR ENSUITE, S'ABONNER) in its accent")
    ok(re.search(r'tl\.set\("#' + eid + r' \.gtu-endscreen-b1",\{opacity:1\},4\.600\);', pg) is not None,
       "  the arrow lands ON 'ensuite' (4.60 s)")
    pc = js_ok(scripts(pg))
    ok(pc is not False and "WARNING" not in lg and 0.0 in tags(pg) and not any(t_ >= 3.0 for t_ in tags(pg)),
       "  the page's timeline parses, no WARNING, the game tag on the plain shot only")

    # ---- D. switched off: an old plan.json that still holds it (made while it was on) - nothing of it reaches the page
    E.ENDSCREEN_ON = False
    try:
        SH_D = [{"start": 0.0}, {"start": 4.0, "template": {"type": NAME, "on_cut": True}}]
        lg, pg = build("_gtaui_es_test_d", "documentary", SH_D, W_B[:3], 12.0)
    finally:
        E.ENDSCREEN_ON = True
    ok("gtu-endscreen" not in pg.split("</style>", 1)[-1] and f"gta_ui_endscreen: nothing drawn - {E.OFF_WHY}" in lg
       and re.search(r'<video id="s2" class="clip media"', pg) is not None and js_ok(scripts(pg)) is not False,
       "switched off, an old plan's end screen: nothing of it on the page (its shot plays its own footage), the build log says why, "
       "the page's timeline parses")

    # ---- E. a shot after it (a step after the plan cut one there: review's fill, rushes place, the counter mapping) - the end
    #      screen is drawn on the video's last shot only: nothing of it on shot 2 of 3, its shot plays its own footage, said
    SH_E = [{"start": 0.0}, {"start": 4.0, "template": {"type": NAME, "on_cut": True}}, {"start": 12.0}]
    lg, pg = build("_gtaui_es_test_e", "documentary", SH_E, W_B[:3], 16.0)
    ok(re.search(r'class="clip tpl gtu-endscreen"|id="gtues', pg) is None
       and "shot 2: gta_ui_endscreen skipped - the end screen is drawn on the video's last shot only (shot 3 comes after it: a step "
           "after the plan cut it) - its own footage instead" in lg
       and re.search(r'<video id="s2" class="clip media"', pg) is not None
       and re.search(r'<video id="s3" class="clip media"', pg) is not None and js_ok(scripts(pg)) is not False,
       "a shot after it (the end screen on shot 2 of 3: a step after the plan cut one there): nothing of it on the page, its "
       "shot plays its own footage, the build log says why, the page's timeline parses")
    SLUGS.append("_gtaui_es_test_f")                                 # (a render part's main project: its plan only)
    hd_m = os.path.join(ROOT, "projects", "_gtaui_es_test_f")
    shutil.rmtree(hd_m, ignore_errors=True)
    os.makedirs(hd_m)
    SH_F = [{"id": 1, "start": 0.0}, {"id": 2, "start": 4.0, "template": {"type": NAME, "on_cut": True}}, {"id": 3, "start": 12.0}]
    json.dump({"shots": SH_F}, open(os.path.join(hd_m, "plan.json"), "w", encoding="utf-8"))
    af = getattr(hf_build, "_next_shot_id", None)
    ok(callable(af) and af(os.path.join("projects", "_gtaui_es_test_f_p1"), SH_F[:2], 1) == 3
       and af(os.path.join("projects", "_gtaui_es_test_f_p2"), SH_F[2:], 0) is None
       and af(os.path.join("projects", "_gtaui_es_test_none_p1"), SH_F[:2], 1) is None,
       "  a render part's last shot: the shot after it is the whole video's next one (its main project's plan) - a part cut right "
       "after the end screen's shot never draws it, the part that ends the video does (no main plan: the page's own last shot)")
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the pages build: {type(e).__name__}: {e}")
finally:
    for s_ in SLUGS:
        shutil.rmtree(os.path.join(ROOT, "projects", s_), ignore_errors=True)

# ====================================================================================== 7. 9:16
print("7. 9:16:")
from studio import shortstyles as SS                                 # noqa: E402
ok(not any(re.search(r"end.?screen|end.?card|outro", k, re.I) for k in SS.DEVICES)
   and not [n for n in vars(E) if callable(getattr(E, n)) and re.search(r"short|vertical|916", n, re.I)],
   "none: a Short has no end screen - no Shorts device, the module draws 16:9 only (YouTube's own long-form spots)")

# ====================================================================================== 8. their media + the demo turn
print("8. their media, the demo turn:")
r1 = subprocess.run(["git", "ls-files", "-s"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
shas = {ln.split()[1] for ln in r1.stdout.splitlines() if len(ln.split()) >= 2}
r2 = subprocess.run(["git", "ls-files", "-o", "--exclude-standard"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
for f in r2.stdout.splitlines():
    p = os.path.join(ROOT, f)
    if os.path.isfile(p) and os.path.getsize(p) < 50 * 1024 * 1024:
        shas.add(blob(open(p, "rb").read()))
ok(r1.returncode == 0 and len(shas) > 100 and not (shas & set(THEIRS)),
   f"none of their media/ files (avatar.jpg, es3d.js, glyphs.js) is in the repo, new files included ({len(shas)} blobs compared)")


class _NoPack(GU.Reel):
    def clip(self, *a, **k):
        raise SystemExit("[gtaui] the demo shows Rockstar's official GTA 6 footage only and trailer2.mp4 is not on this PC")


class _Pack(GU.Reel):
    def clip(self, *a, **k):
        return clip(os.path.join(self.hf, "src", "outro.mp4"), 6.2, 30, "640x360")


dh = os.path.join(TMP, "demo", "hf")
os.makedirs(os.path.join(dh, "src"))
D1 = _NoPack(M.Ctx(dh, theme="gamehype"), dh)
out = io.StringIO()
with contextlib.redirect_stdout(out):
    E.demo(D1)
ok(D1.t == 0 and not D1.shown and "no demo turn" in out.getvalue(), "its demo turn on a PC without the official pack: left out, said")
D2 = _Pack(M.Ctx(dh, theme="gamehype"), dh)
with contextlib.redirect_stdout(io.StringIO()):
    E.demo(D2)
wds = [w["w"] for w in json.load(open(os.path.join(TMP, "demo", "words.json"), encoding="utf-8"))["words"]]
ok(D2.shown == [(NAME, 0.0)] and abs(D2.t - 6.0) < 1e-6 and "watch" in wds and "subscribe" in wds
   and re.search(r'tl\.set\("#gtues\d+ \.gtu-endscreen-b1",\{opacity:1\},1\.550\);', "".join(D2.ctx.js)) is not None,
   "  with it: the template on its 6 s outro clip, the arrow ON the reel's 'watch' (1.55 s)")
E.ENDSCREEN_ON = True                                                # (on: as the studio ships it)

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
