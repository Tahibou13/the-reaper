"""Animation Builder - the style's TEXT (studio/animtext.py; WP3 of research/animation_builder/DESIGN.md 9.3) dry run: no render,
no network (socket connect patched to raise), every file it writes goes to a temp folder (YTA_ANIMBUILDER_DIR, user_styles.DIR);
fixture names are made up (ZZ ...). The worktree's user_styles is a junction to the owner's real styles: they are only READ (by the
"this PC" part, in a subprocess that writes no bytecode), and the real user_styles listing must be the same after the run.

  .venv\\Scripts\\python.exe tools\\animtext_selftest.py        -> "ALL OK (N checks)" or the failed checks (AT_STOP=1: stop at the first)

  (1) make_id: ON_CUT words dropped (also across words: end_card, cold_open, countdown_list), the ab_ prefix, <= 16 chars, _2 on a
      user_styles / pack / add-on / removed / M.THEMES / styles.STYLES / user_styles._reserved() / name-prefix / taken collision,
      an Arabic or emoji name -> ab_style
  (2) wrapper_name for EVERY pickable function on this PC (the real registry, read-only, in a subprocess): <= 41, regex-clean,
      ON_CUT equal, never an existing name on studio.motion, keep_name -> fn; one style holding them all: every name unique
  (3) planner_line: Comic Lore's cl_panel / cl_tilt renamed, no "img": left, _braces(line) == line, no other template name left;
      a GTA borrow line; a prose pack -> synth_line (no media parameter listed); keep_name lines as they are; single-brace and
      multi-template lines; JSON keys kept; forbidden phrases out; every typed template of every style on this PC (subprocess);
      no line asks for a "media:<shot id>" (review AB-RT-1) - ft_polaroids / split_pair / split_compare / cl_pair / cl_rank /
      map_circle are hand-plan picks (no planner line), deep_wild_versus loses only its picture placeholders
  (4) theme_text compiles, round-trips the recipe literals, has no getattr / sys. / __module__ / exec( even when the recipe's
      strings hold them, the draft text has ID = "<id>__next" (the only difference); with WP1 present it loads from a temp
      user_styles, reaper.check() finds nothing missing but the preview, and the planner works with plan_gemini / plan_agents
  (5)-(10) pick_record (the 1.5 shape, keep_name, frozen / None names, a gone source, sample priority), sig_of, info +
      rename_info, show, planner_text, devices / builder_md / recipe_of / frozen / retire
"""
import ast, importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True                         # never a .pyc next to a real member style (user_styles is a junction)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
REAL = "--real" in sys.argv                            # the subprocess: this PC's real registry, read-only
TMP = os.environ.get("ABTEST_TMP") if REAL else tempfile.mkdtemp(prefix="abtest_")
os.environ["YTA_ANIMBUILDER_DIR"] = os.path.join(TMP, "ab")
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


def _no_net(*a, **k):
    raise OSError("animtext selftest: no network")


socket.socket.connect = _no_net
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net

N = {"ok": 0, "bad": 0}
STOP = os.environ.get("AT_STOP") == "1"


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond and STOP:
        raise SystemExit(f"FAILED: {what}")


SID = "ab_zzselftest_mx"                               # 16 chars: the longest id make_id gives before a _2


def _foreign(line, w, names):
    """template names left in a (doubled) planner line outside JSON keys, other than w"""
    t = line.replace("{{", "{").replace("}}", "}")
    out = set()
    for m in re.finditer(r"(?<![A-Za-z0-9_])[a-z][a-z0-9_]{1,60}(?![A-Za-z0-9_])", t):
        tk = m.group(0)
        if t[m.start() - 1:m.start()] == '"' and re.match(r'"\s*:', t[m.end():m.end() + 4]):
            continue
        if tk in names and tk != w:
            out.add(tk)
    return out


# ================================================================================================ the subprocess (this PC, read-only)
if REAL:
    from studio import motion as M, styles as S, plan_gemini as PG, animtext as AT, tplsync as TS
    if os.environ.get("AT_NO_ANIMKINDS") == "1":
        AT._AKM["m"] = None
    ak = AT._ak()
    names = AT._tpl_names()
    res = {"n": 0, "bad": [], "keep": [], "cum_bad": [], "unique": True, "lines": 0, "line_bad": [], "animkinds": bool(ak)}

    def _pick_ok(f):
        if ak:
            return ak.pickable(f)
        n = f.__name__
        return n in names and n not in AT.EXCLUDE and not any((f.__module__ or "").startswith(p) for p in AT.PRIVATE)

    def _owner(f):
        if ak:
            return ak.owner(f)
        mod = f.__module__ or ""
        return mod[len("user_style_"):] if mod.startswith("user_style_") else mod[len("studio.motion_"):] if mod.startswith("studio.motion_") else "classic"

    fns = [v for k, v in sorted(vars(M).items()) if not k.startswith("_") and callable(v) and getattr(v, "__name__", None) == k and _pick_ok(v)]
    res["n"] = len(fns)
    for f in fns:
        fn, style = f.__name__, _owner(f)
        for sid in (SID, "ab_zz"):
            w = AT.wrapper_name(sid, fn, style, ())
            if fn in AT.keep_names():
                res["keep"].append([fn, w])
                continue
            why = ([] if w else ["none"]) + ([] if not w or len(w) <= 41 else ["long"]) + \
                  ([] if not w or AT.W_RX.fullmatch(w) else ["regex"]) + \
                  ([] if not w or bool(TS.ON_CUT.search(w)) == bool(TS.ON_CUT.search(fn)) else ["on_cut"]) + \
                  ([] if not w or not hasattr(M, w) else ["on_M"])
            if why:
                res["bad"].append([sid, fn, style, w, why])
    taken = set()
    for f in fns:                                      # one style holding every function: names stay unique and clean
        fn = f.__name__
        w = AT.wrapper_name(SID, fn, _owner(f), taken)
        if fn in AT.keep_names():
            continue
        if not w or w in taken or len(w) > 41 or bool(TS.ON_CUT.search(w)) != bool(TS.ON_CUT.search(fn)):
            res["cum_bad"].append([fn, w])
        taken.add(w)
    for e in S.available():                            # every typed template of every style's planner (GTA borrow lines too)
        for fn in dict.fromkeys(o[0] for o in AT._objects(AT._single(e.get("planner") or ""))):
            if fn not in names:
                continue
            w = AT.wrapper_name(SID, fn, e["id"], ())
            line = AT.planner_line(e, fn, w) if w else None
            res["lines"] += 1
            probs = []
            if not line:
                probs.append("no line")
            else:
                single = line.replace("{{", "{").replace("}}", "}")
                if PG._braces(line) != line:
                    probs.append("braces")
                if f'"type":"{w}"' not in single:
                    probs.append("type")
                if line.lstrip().startswith("-"):
                    probs.append("bullet")
                if len(line) > AT.LINE_MAX + 4:
                    probs.append("long")
                for o in AT._objects(single):
                    if o[0] == w and re.search(r'"(img|bg|src)"\s*:', single[o[1]:o[2]]):
                        probs.append("media")
                if AT.MREF.search(single):             # review AB-RT-1: never a "media:<shot id>" (hf_build's KeyError)
                    probs.append("media ref")
                if _foreign(line, w, names):
                    probs.append("names " + ",".join(sorted(_foreign(line, w, names))))
                if any(ph.lower() in line.lower() for ph, _ in AT.FORBIDDEN):
                    probs.append("forbidden")
                try:
                    PG._braces(line).format(k=1, n=1, lines="", subject="")
                except (KeyError, IndexError, ValueError) as ex:
                    probs.append(f"format {ex}")
            if probs:
                res["line_bad"].append([e["id"], fn, probs])
    print("REAL " + json.dumps(res))
    raise SystemExit(0)


# ================================================================================================ the main run (isolated)
REAL_US = os.path.join(ROOT, "user_styles")


def snap():
    """the real user_styles listing (paths only: the owner's studio may touch a file's time while this runs)"""
    out = set()
    for d, ds, fs in os.walk(REAL_US):
        for x in ds + fs:
            out.add(os.path.relpath(os.path.join(d, x), REAL_US))
    return out


BEFORE = snap() if os.path.isdir(REAL_US) else set()
from studio import user_styles as U                   # noqa: E402
U.DIR = os.path.join(TMP, "user_styles")
os.makedirs(U.DIR)
from studio import motion as M, styles as S, plan_gemini as PG, tplsync as TS, animtext as AT   # noqa: E402
if os.environ.get("AT_NO_ANIMKINDS") == "1":           # AT_NO_ANIMKINDS=1: the run without WP2 (hand-made records + our fallbacks)
    AT._AKM["m"] = None
NAMES = AT._tpl_names()
print(f"animkinds {'present' if AT._ak() else 'absent'}; WP1 runtime {'present' if importlib.util.find_spec('studio.animbuilder_rt') else 'absent'}; "
      f"{len(NAMES)} templates on studio.motion")
CAT = {s["id"]: s for s in S.STYLES}


def entry(sid):
    """a style's catalog entry: built-in (styles.STYLES) or a pack (its theme.py STYLE)"""
    if sid in CAT:
        return S._with_borrow(dict(CAT[sid]))
    mod = U._load(sid)
    st = dict(getattr(mod, "STYLE", None) or {})
    st.update(id=sid, theme=sid)
    return S._with_borrow(st)


def single(line):
    return (line or "").replace("{{", "{").replace("}}", "}")


# ------------------------------------------------------------------------------------------------ (1) make_id
print("(1) make_id")
ok(AT.make_id("GTA Mix") == "ab_gta_mix", "'GTA Mix' -> ab_gta_mix")
ok(AT.make_id("ZZ Title Intro Mix") == "ab_zz_mix", "ON_CUT words dropped: 'ZZ Title Intro Mix' -> ab_zz_mix")
ok(AT.make_id("End Card Mix") == "ab_end", "a cross-word end_card: 'End Card Mix' -> ab_end (last words dropped until clean)")
for nm in ("Cold Open Story", "Countdown List", "ZZ Chapter Stage Teaser", "Legend Card", "Discovery Ranks", "Top Entry Pip"):
    i = AT.make_id(nm)
    ok(i.startswith("ab_") and not TS.ON_CUT.search(i) and AT.ID_RX.fullmatch(i) is not None, f"{nm!r} -> {i}: ab_ prefix, no ON_CUT match")
ok(AT.make_id("مزيج الألعاب") == "ab_style", "an Arabic name -> ab_style")
ok(AT.make_id("🔥 🔥") == "ab_style", "an emoji name -> ab_style")
ok(AT.make_id("Café Größe") == "ab_cafe_grosse", "accents folded: 'Café Größe' -> ab_cafe_grosse")
i = AT.make_id("A very long style name for the selftest")
ok(len(i) <= AT.ID_MAX and i == "ab_a_very_long", f"<= 16 chars at a word boundary: {i}")
i = AT.make_id("Supercalifragilisticexpialidocious")
ok(len(i) == AT.ID_MAX and i.startswith("ab_supercalif"), f"one very long word cut: {i}")
os.makedirs(os.path.join(U.DIR, "ab_zzus"))
ok(AT.make_id("ZZus") == "ab_zzus_2", "a user_styles/<id> folder -> _2")
os.makedirs(os.path.join(U.DIR, "ab_zzus_2"))
ok(AT.make_id("ZZus") == "ab_zzus_3", "... and _3 after it")
_pack = U.PACK
U.PACK = os.path.join(TMP, "pack")
os.makedirs(os.path.join(U.PACK, "ab_zzpack"))
ok(AT.make_id("ZZpack") == "ab_zzpack_2", "a library/style_pack/<id> folder -> _2")
U.PACK = _pack
_market = AT.MARKET
AT.MARKET = os.path.join(TMP, "addons")
os.makedirs(os.path.join(AT.MARKET, "ab_zzaddon"))
ok(AT.make_id("ZZaddon") == "ab_zzaddon_2", "an add-on id (library/addons/<id>) -> _2")
AT.MARKET = _market
_ad = U._addon_dirs
U._addon_dirs = lambda: {"ab_zzinst": os.path.join(TMP, "x")}
ok(AT.make_id("ZZinst") == "ab_zzinst_2", "an installed add-on -> _2")
U._addon_dirs = _ad
os.makedirs(os.path.join(TMP, "ab", "removed", "ab_zzgone-20261108-010101"))
ok(AT.make_id("ZZgone") == "ab_zzgone_2", "a library/animbuilder/removed/<id>-<stamp> folder -> _2")
M.THEMES["ab_zztheme"] = {"accent": "#FFFFFF"}
ok(AT.make_id("ZZtheme") == "ab_zztheme_2", "a M.THEMES key -> _2")
del M.THEMES["ab_zztheme"]
S.STYLES.append({"id": "ab_zzcat", "theme": "ab_zzcat"})
ok(AT.make_id("ZZcat") == "ab_zzcat_2", "a styles.STYLES id -> _2")
S.STYLES.pop()
_res = U._reserved
U._reserved = lambda: _res() | {"ab_zzres"}
ok(AT.make_id("ZZres") == "ab_zzres_2", "a user_styles._reserved() id -> _2")
U._reserved = _res
setattr(M, "ab_zzpre_count", lambda ctx, t0, dur: None)
ok(AT.make_id("ZZpre") == "ab_zzpre_2", "the prefix of a name already on studio.motion (ab_zzpre_count) -> _2")
delattr(M, "ab_zzpre_count")
ok(AT.make_id("ZZtk", taken={"ab_zztk"}) == "ab_zztk_2", "an id in `taken` -> _2")
ok(AT.make_id("ZZus") == "ab_zzus_3" and AT.make_id("ZZfree") == "ab_zzfree", "a free id stays as it is")

# ------------------------------------------------------------------------------------------------ (2) wrapper_name
print("(2) wrapper_name")
ok(AT.wrapper_name(SID, "gta_countdown_versus", "gta_countdown", ()) == SID + "_versus", "the style prefix goes: gta_countdown_versus -> <id>_versus")
ok(AT.wrapper_name(SID, "ft_bignum", "flighttest", ()) == SID + "_ft_bignum", "a built-in name is kept whole: <id>_ft_bignum")
w = AT.wrapper_name(SID, "gta_countdown_list", "gta_countdown", ())
ok(w == SID + "_gta_countdown_list", f"ON_CUT kept equal: gta_countdown_list (countdown_list) -> {w}")
w = AT.wrapper_name("ab_legend", "xx_card", "xx", ())
ok(w and not TS.ON_CUT.search(w), f"a junction id + short (ab_legend + card = end_card) avoided: {w}")
w = AT.wrapper_name(SID, "gta_countdown_versus", "gta_countdown", {SID + "_versus"})
ok(w == SID + "_gta_countdown_versus", f"taken short -> <id>_<fn>: {w}")
w2 = AT.wrapper_name(SID, "gta_countdown_versus", "gta_countdown", {SID + "_versus", SID + "_gta_countdown_versus"})
ok(w2 == SID + "_x_versus", f"... then <id>_x_<short>: {w2}")
ok(AT.wrapper_name(SID, "item_card", "insolite", ()) == "item_card" and AT.wrapper_name(SID, "teaser_strip", "insolite", ()) == "teaser_strip",
   "keep_name -> its own name")
ok(AT.wrapper_name(SID, "Bad_Name", "zz", ()) is None, "no clean name possible -> None (Save refuses it: broken)")
w = AT.wrapper_name(SID, "zz_style_a_very_long_template_name_with_many_words", "zz_style", ())
ok(w and len(w) <= 41 and w.endswith("_words"), f"a long name is shortened from the left, its last words kept: {w}")
tk = set()
for st in ["s%d" % k for k in range(24)]:
    tk.add(AT.wrapper_name(SID, "ft_bignum", st, tk))
ok(None not in tk and len(tk) == 24, "the same function from 24 styles in one style: 24 different names")
TMPR = dict(os.environ, ABTEST_TMP=TMP)
r = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--real"], capture_output=True, text=True, env=TMPR, cwd=ROOT,
                   timeout=600)
line = next((ln for ln in (r.stdout or "").splitlines() if ln.startswith("REAL ")), None)
RES = json.loads(line[5:]) if line else None
ok(RES is not None, "the real-registry run answered" + ("" if RES else f" (rc {r.returncode}: {(r.stderr or '')[-600:]})"))
RES = RES or {"n": 0, "bad": ["no answer"], "keep": [], "cum_bad": ["no answer"], "lines": 0, "line_bad": ["no answer"]}
print(f"       this PC: {RES['n']} pickable functions (animkinds {'used' if RES.get('animkinds') else 'absent: fallback list'})")
ok(RES["n"] >= 200, f"every pickable function on this PC was checked ({RES['n']})")
ok(not RES["bad"], "every one: <= 41 chars, regex-clean, ON_CUT equal, not on studio.motion (2 ids)" + (f" - {RES['bad'][:5]}" if RES["bad"] else ""))
ok(RES["keep"] and all(fn == w for fn, w in RES["keep"]), f"keep_name functions keep their names: {sorted({k[0] for k in RES['keep']})}")
ok(not RES["cum_bad"], "one style with all of them: every name unique and clean" + (f" - {RES['cum_bad'][:5]}" if RES["cum_bad"] else ""))

# ------------------------------------------------------------------------------------------------ (3) planner_line
print("(3) planner_line")
CL = entry("comiclore")
for fn in ("cl_panel", "cl_tilt"):
    w = AT.wrapper_name(SID, fn, "comiclore", ())
    ln = AT.planner_line(CL, fn, w)
    ok(ln and f'"type":"{w}"' in single(ln) and f'"type":"{fn}"' not in single(ln), f"Comic Lore {fn} renamed to {w}")
    ok(ln and '"img":' not in ln and '"src":' not in ln and '"bg":' not in ln, f"{fn}: no media placeholder left: {ln}")
    ok(ln and PG._braces(ln) == ln, f"{fn}: _braces(line) == line")
    ok(ln and not _foreign(ln, w, NAMES), f"{fn}: no other template name left (cl_tear of the same source line is not in it)")
    ok(ln and PG._braces(ln).format(k=1, n=1, lines="", subject="").count("{") == 1, f"{fn}: str.format gives the single-brace JSON back")
w = AT.wrapper_name(SID, "cl_badge", "comiclore", ())
ln = AT.planner_line(CL, "cl_badge", w)
ok(ln and not re.match(r"\s*overlays?\s*:", single(ln), re.I) and '"img":' not in ln, f"an 'overlays:' lead dropped (the agents would drop the passage): {ln}")
GH = entry("gamehype")
for fn in ("gh_pip", "gta_countdown_ring"):
    w = AT.wrapper_name(SID, fn, "gamehype", ())
    ln = AT.planner_line(GH, fn, w)
    ok(ln and f'"type":"{w}"' in single(ln) and PG._braces(ln) == ln and not _foreign(ln, w, NAMES),
       f"a GTA borrow line ({fn} in Game Hype's planner): {ln}")
GC = entry("gta_countdown")
w = AT.wrapper_name(SID, "gta_countdown_caption", "gta_countdown", ())
ln = AT.planner_line(GC, "gta_countdown_caption", w)
ok(ln and '"pos":"mid" for a one-line statement' in single(ln), "indented continuation lines come along (gta_countdown_caption)")
w = AT.wrapper_name(SID, "gh_stamp", "gamehype", ())
ln = AT.planner_line(GH, "gh_stamp", w)
ok(ln and ln.endswith("never two shots in a row"), "a description wrapped at the same indent comes along (Game Hype gh_stamp)")
FT = entry("flighttest")
w = AT.wrapper_name(SID, "ft_chapter", "flighttest", ())
ln = AT.planner_line(FT, "ft_chapter", w)
ok(ln and '"stamp":' in single(ln) and "<Chapter title>" in single(ln), "JSON keys stay (\"stamp\"), template words in values / prose are humanised")
w = AT.wrapper_name(SID, "ft_inset", "flighttest", ())
ln = AT.planner_line(FT, "ft_inset", w)
ok(ln and single(ln).startswith("Every ~3rd shot is a framed clip card: {"), f"a bullet's own lead kept, its '- ' dropped: {ln[:60]}")
INS = entry("insolite")
ln = AT.planner_line(INS, "item_card", "item_card")
ok(ln and "NEW LIST ENTRY" in ln and '"type":"item_card"' in single(ln) and PG._braces(ln) == ln, "keep_name item_card: its source line as it is")
ln = AT.planner_line(INS, "teaser_strip", "teaser_strip")
ok(ln and '"imgs":"items"' in single(ln) and "cold open" in ln, "keep_name teaser_strip: its line with \"imgs\":\"items\"")
SYN = {"id": "zz_readme", "planner": "STYLE: ZZ README (single braces)\n- Templates:\n"
                                     '  {"type": "ft_punch", "text": "<1-4 WORDS>"} for a punch; {"type": "ft_note", "lines": ["<a>"], "img": "<x>"} for notes after a ft_quote or a polaroid\n'
                                     "- Build as a timed scene list: {\"type\": \"ft_question\", \"text\": \"<q>\"} before a reveal (NOT the automatic planner)\n"}
w = AT.wrapper_name(SID, "ft_note", "zz_readme", ())
ln = AT.planner_line(SYN, "ft_note", w)
ok(ln and single(ln).startswith('{"type":"' + w + '", "lines": ["<a>"]}') and '"img"' not in ln and PG._braces(ln) == ln,
   f"a single-brace planner, 2 templates on a line (its own spacing kept, img out): {ln}")
ok(ln and not _foreign(ln, w, NAMES) and "Polaroid" in ln, "prose template words humanised (ft_quote, polaroid)")
w = AT.wrapper_name(SID, "ft_question", "zz_readme", ())
ln = AT.planner_line(SYN, "ft_question", w) or ""
ok(ln and "timed scene list" not in ln.lower() and "automatic planner" not in ln.lower() and "()" not in ln, f"forbidden Autopilot phrases out: {ln}")
ok(AT.planner_line(SYN, "ft_bignum", "x_y") is None and AT.planner_line(None, "ft_note", "x") is None, "no line for a template it never writes")
DP = entry("dispatch")
dmod = U._load("dispatch")
dps = [f.__name__ for f in getattr(dmod, "TEMPLATES", [])]
ok(dps and all(AT.planner_line(DP, fn, SID + "_x") is None for fn in dps), f"a prose pack (Dispatch) has no planner line: {dps}")
for fn in dps:
    A = {"key": f"dispatch:{fn}", "fn": fn, "style": "dispatch", "style_name": "Dispatch", "mod": "user:dispatch", "from": []}
    p = AT.pick_record(A, SID, set(), style_entry=DP)
    if p.get("hand"):                                  # (a required picture no planner can give: a hand-plan pick, no line)
        ok(p["line"] == "" and set(p["hand"]) <= AT._pictures(A), f"{fn}: needs pictures ({p['hand']}) - no planner line (hand plans only)")
        continue
    t = single(p["line"])
    keys = set(re.findall(r'"([a-z_0-9]+)"\s*:', t.split("}", 1)[0]))
    ok(t.startswith('{"type":"' + p["w"] + '"') and PG._braces(p["line"]) == p["line"] and not keys & AT.PICS,
       f"synth_line for {fn}: its params, no media parameter: {t[:110]}")
# review AB-RT-1: a planner's "media:<shot id>" for a shot that found no footage fails the WHOLE render in hf_build (before the wrapper
# runs) - no copied line may ask for one, and a pick whose pictures only a shot reference could give is for hand plans only
for style, fn, need in (("flighttest", "ft_polaroids", ["imgs"]), ("movie", "split_pair", ["left", "right"]),
                        ("carinvest", "split_compare", ["left", "right"]), ("comiclore", "cl_pair", ["img_a", "img_b"]),
                        ("comiclore", "cl_rank", ["cutout"]), ("documentary", "map_circle", ["map_img"])):
    e = entry(style)
    f_ = getattr(M, fn, None)
    if e is None or f_ is None:
        print(f"  note {style}:{fn} is not on this PC - skipped")
        continue
    A = {"key": f"{style}:{fn}", "fn": fn, "style": style, "mod": f_.__module__, "from": []}
    p = AT.pick_record(A, SID, set(), style_entry=e)
    ln = AT.planner_line(e, fn, p["w"] or SID + "_x", AT._pictures(A)) or ""
    ok(p.get("hand") == need and p["line"] == "" and not AT.MREF.search(ln) and '"media:' not in ln,
       f"{style}:{fn}: hand plans only (needs {p.get('hand')}), no planner line; its stripped line asks for no media: {single(ln)[:90]}")
ln, gone = AT._planner_line({"planner": '- x: {{"type":"zz_t","imgs":["media:<shot id>",...],"items":[["<still>","a"]],"text":"<what>",'
                                        '"left":["media:<id>","<cap>"],"cap":"Social media: big"}} for photos (plans: "media:<shot id>")'},
                            "zz_t", SID + "_t", {"items"})
ok(gone == ["imgs", "items", "left"] and '"text":"<what>"' in single(ln) and "Social media: big" in ln and "media:<" not in ln
   and PG._braces(ln) == ln, f"_strip_obj: media lists / sides / picture placeholders out (text placeholders + 'Social media:' text kept): {single(ln)}")
DW = entry("deep_wild")
if DW is not None and getattr(M, "deep_wild_versus", None) is not None:
    A = {"key": "deep_wild:deep_wild_versus", "fn": "deep_wild_versus", "style": "deep_wild", "mod": "user:deep_wild", "from": []}
    p = AT.pick_record(A, SID, set(), style_entry=DW)
    ok(not p.get("hand") and '"img_a"' not in p["line"] and '"left":"<NAME A>"' in single(p["line"]),
       f"deep_wild_versus: its optional pictures out of the line, the pick planned as usual: {single(p['line'])[:90]}")
A = {"fn": "dp_parallax", "style": "dispatch", "mod": "user:dispatch", "args": {"bg": "<still>", "cut": "<still>", "title": "ZZ"}}
t = single(AT.synth_line(A, SID + "_parallax"))
ok('"cut"' not in t and '"title":"ZZ"' in t, f"a parameter the probe shows as a picture (<still>) is never listed: {t[:90]}")
ok(RES["lines"] >= 200 and not RES["line_bad"], f"every typed template of every style on this PC ({RES['lines']} lines): renamed, braces, no media,"
   f" no other names, no forbidden phrase" + (f" - {RES['line_bad'][:5]}" if RES["line_bad"] else ""))

# ------------------------------------------------------------------------------------------------ (5) pick_record (used by (4))
print("(5) pick_record")
A_FT = {"key": "flighttest:ft_bignum", "fn": "ft_bignum", "style": "flighttest", "style_name": "Flight Test", "mod": "studio.motion_flighttest",
        "bundle": ["flighttest"], "inline": "flighttest", "name": "Big number", "desc": "A huge number knocked out of the frame with a label",
        "kind": "numbers", "layout": "full", "from": [], "args": {"value": "20K", "text": "FT/MIN DESCENT"}}
A_GC = {"key": "gta_countdown:gta_countdown_count", "fn": "gta_countdown_count", "style": "gta_countdown", "style_name": "Sunset Countdown",
        "mod": "user:gta_countdown", "bundle": ["gta_countdown"], "inline": "gta_countdown", "name": "Big count", "kind": "numbers",
        "layout": "full", "from": ["added"], "args": {"n": 12, "word": "changes", "bg": "<clip>"}}
A_CL = {"key": "comiclore:cl_panel", "fn": "cl_panel", "style": "comiclore", "style_name": "Comic Lore", "mod": "studio.motion_comiclore",
        "bundle": ["comiclore"], "inline": "comiclore", "name": "Panel card", "kind": "photos", "layout": "full", "from": ["video", "style"],
        "examples": [{"id": "e_000000000001", "params": {"caption": "THE ZZ HERO", "img": "projects/zz/media/a.jpg"}, "score": 3},
                     {"id": "e_000000000002", "params": {"caption": "THE BEST ZZ", "drift": "left"}, "score": 7}]}
A_IC = {"key": "insolite:item_card", "fn": "item_card", "style": "insolite", "style_name": "Top List", "mod": "studio.motion_insolite",
        "bundle": ["insolite"], "inline": "insolite", "name": "Entry card", "kind": "photos", "layout": "full", "keep_name": True, "from": [],
        "args": {"caption": "The first test", "rank": 3}}
A_GONE = {"key": "zz_gone:zz_gone_tag", "fn": "zz_gone_tag", "style": "zz_gone", "style_name": "ZZ Gone", "mod": "user:zz_gone",
          "bundle": ["zz_gone"], "inline": "zz_gone", "name": "Gone tag", "desc": "A small corner tag (its style was removed)",
          "kind": "labels", "layout": "over", "from": ["video"], "params": [{"n": "text", "req": True}, {"n": "pos", "req": False, "d": "bl"}],
          "sample": {"text": "ZZ TAG"}}
TAKEN = set()
P_FT = AT.pick_record(A_FT, SID, TAKEN, style_entry=FT)
ok(tuple(P_FT) == AT.PICK_KEYS, f"the 1.5 keys, in order: {list(P_FT)}")
ok(P_FT["w"] == SID + "_ft_bignum" and P_FT["w"] in TAKEN, "its wrapper name, added to the taken set")
ok(P_FT["sig"] and P_FT["sig"][0] == ["value", 0] and ["text", 0] in P_FT["sig"], f"sig from the source: {P_FT['sig']}")
ok(P_FT["sample"] == {"value": "20K", "text": "FT/MIN DESCENT"}, f"sample = the public args: {P_FT['sample']}")
ok(P_FT["from"] == "catalog" and P_FT["mod"] == "studio.motion_flighttest" and P_FT["layout"] == "full", "from / mod / layout")
ok(P_FT["doc"] and "number" in P_FT["doc"] and P_FT["line"] and f'"type":"{P_FT["w"]}"' in single(P_FT["line"]), "doc + its planner line")
P_GC = AT.pick_record(A_GC, SID, TAKEN, style_entry=GC, label="  Big   count {x}  ", keep=True)
ok(P_GC["w"] == SID + "_count" and P_GC["label"] == "Big count x" and P_GC["keep"] is True, f"label cleaned, keep kept: {P_GC['label']!r}")
ok(P_GC["sample"] == {"n": 12, "word": "changes"}, f"'<clip>' media args dropped from the sample: {P_GC['sample']}")
ok(P_GC["from"] == "catalog", "an added catalog animation -> from catalog")
P_CL = AT.pick_record(A_CL, SID, TAKEN, style_entry=CL)
ok(P_CL["sample"] == {"caption": "THE BEST ZZ", "drift": "left"}, f"own best example first (score), media keys out: {P_CL['sample']}")
ok(P_CL["from"] == "video", "from video (a video example beats the style)")
P_IC = AT.pick_record(A_IC, SID, TAKEN, style_entry=INS)
ok(P_IC["w"] == "item_card" and P_IC["sig"] == [] and P_IC["keep_name"] is True, "keep_name: w == fn, empty sig")
P_GONE = AT.pick_record(A_GONE, SID, TAKEN, style_entry=None)
ok(P_GONE["sig"] == [["text", 0], ["pos", 1, "bl"]], f"a gone source: sig from the index's params: {P_GONE['sig']}")
ok(P_GONE["sample"] == {"text": "ZZ TAG"} and P_GONE["line"].startswith('{{"type":"' + P_GONE["w"] + '","text":"ZZ TAG"}}'),
   f"a gone source: sample from the index, a synthesised line: {P_GONE['line']}")
P_FZ = AT.pick_record(A_FT, SID, set(), style_entry=FT, w=SID + "_frozen_big")
ok(P_FZ["w"] == SID + "_frozen_big" and f'"type":"{SID}_frozen_big"' in single(P_FZ["line"]), "a frozen wrapper name is kept (and in its line)")
P_BAD = AT.pick_record({"fn": "Bad_Name", "style": "zz"}, SID, set())
ok(P_BAD["w"] is None and P_BAD["line"] is None, "no clean name -> w None (Save: broken)")
A_TBL = {"fn": "ft_bignum", "style": "flighttest", "mod": "studio.motion_flighttest", "from": []}
ok(AT.pick_record(A_TBL, SID, set())["sample"] == {"value": 1250, "text": "The first test"}, "no example / args: the SAMPLE table, required params only")
ok(AT.sample_args({"fn": "ft_map", "style": "flighttest"})["span"] == 30, "a map's center gets span 30")
s = AT.sample_args({"fn": "cl_rank", "style": "comiclore", "mod": "studio.motion_comiclore"})
ok(s.get("cutout") == "<still>" and "num" in s and "name" in s, f"a picture parameter outside MEDIA (cl_rank's cutout) -> the '<still>' marker: {s}")
s = AT.sample_args({"fn": "map_circle", "style": "documentary", "mod": "studio.motion_documentary",
                    "examples": [{"params": {"map_img": "projects/zz/media/map.png", "place": "ZZ TOWN", "x": 400, "y": 300, "r": 90}}]})
ok(s.get("map_img") == "<still>" and s.get("place") == "ZZ TOWN" and "projects/" not in json.dumps(s),
   f"a member's file in a picture parameter -> the marker, never the path: {s}")
s = AT.sample_args({"fn": "dp_parallax", "style": "dispatch", "mod": "user:dispatch", "args": {"bg": "<still>", "cut": "<still>", "title": "ZZ"}})
ok(s == {"cut": "<still>", "title": "ZZ"}, f"the probe's '<still>' kept for a non-MEDIA parameter, MEDIA keys out (bg): {s}")
s = AT.sample_args({"fn": "zz_gone", "style": "zz", "params": [{"n": "clip", "req": True}], "args": {"clip": "<clip>"}})
ok(s == {"clip": "<clip>"}, f"a '<clip>' from the probe stays a clip marker: {s}")
ok(json.dumps(P_CL) and json.dumps(P_GONE), "the records are JSON")

# ------------------------------------------------------------------------------------------------ (6) sig_of
print("(6) sig_of")


def _zz(ctx, t0, dur, a, b=1, c=(1, 2), *args, d="x", e=None, f={"k": [1]}, **kw):
    """a made-up template"""


ok(AT.sig_of(_zz) == [["a", 0], ["b", 1, 1], ["c", 2], ["d", 1, "x"], ["e", 1, None], ["f", 1, {"k": [1]}], ["**", 3]],
   f"required / JSON default / non-JSON default / keyword-only / **kw, *args dropped: {AT.sig_of(_zz)}")
ok(AT.sig_of(len) == [] or isinstance(AT.sig_of(len), list), "a builtin without a signature does not raise")

# ------------------------------------------------------------------------------------------------ (7) info
print("(7) info + rename_info")
ENTS = {"flighttest": FT, "gta_countdown": GC, "comiclore": CL, "insolite": INS}
PICKS = [P_GC, P_FT, P_CL, P_IC, P_GONE]
INF = AT.info("ZZ GTA Mix", "", [P_GC, P_FT, P_GC | {"key": "gta_countdown:x", "w": "zzx"}], ENTS)
ok(INF["dominant"] == "gta_countdown" and set(INF["plan"]) <= set(AT.VISUAL), f"the dominant source's plan, visual keys only: {INF['plan']}")
ok("commentary" not in INF["plan"] and "any_license" not in INF["plan"] and "captions" not in INF["plan"], "never commentary / any_license / captions")
ok(INF["niche"] == GC["niche"] and INF["shot_len"] == GC["shot_len"] and INF["gap_s"] == 12, "auto: the dominant source's niche + shot_len (its live entry: the GTA packs were re-timed on 2026-11-08), gap 12 s")
ok(INF["header"][0].startswith("STYLE: ZZ GTA MIX (made with the Animation Builder: 3 animations from Sunset Countdown and Flight Test"),
   f"header line 1: {INF['header'][0][:90]}")
ok(len(INF["header"]) == 3 and not any(re.search(r"[{}]", h) for h in INF["header"]), "3 header lines, no braces")
ok(not any(_foreign(h, None, NAMES) for h in INF["header"]), "no template word in the header")
ok(f"shots {GC['shot_len']} s, hard cuts" in INF["header"][1] and "every 12 s" in INF["header"][2], "rhythm in the header")
ok(re.fullmatch(r"#[0-9A-F]{6}", INF["accent"]) and re.fullmatch(r"#[0-9A-F]{6}", INF["background"]) and INF["hl_h"], "accent / background / hl_h")
INF2 = AT.info("ZZ {Mix}", "  My  niche ", [P_FT], ENTS, pace="fast", density="busy", look="gta_countdown")
ok(INF2["niche"] == "My niche" and INF2["shot_len"] == "2-4" and INF2["gap_s"] == 8, "the member's niche / pace / density win")
LONG = "ZZ " + "niche words " * 10
ok(AT.info("ZZ", LONG, [P_FT], ENTS)["niche"] == " ".join(LONG.split())[:80].strip(), "a niche keeps up to 80 chars")
ok(INF2["plan"] == {k: v for k, v in GC["plan"].items() if k in AT.VISUAL} and "{" not in INF2["header"][0], "the look source's plan; braces out of names")
ok(INF2["tagline"] and INF2["description"] and "1 animation from Flight Test" in INF2["tagline"], f"tagline: {INF2['tagline']}")
CAPE = dict(FT, caption_templates=["ft_bignum"])
ok(AT.info("ZZ", "", [P_FT], {"flighttest": CAPE})["caption_templates"] == [P_FT["w"]], "caption templates renamed to their wrappers")
RN = AT.rename_info(INF, "ZZ New Name")
ok(RN["header"][0].startswith("STYLE: ZZ NEW NAME (made with") and RN["header"][1:] == INF["header"][1:] and INF["header"][0].startswith("STYLE: ZZ GTA"),
   "rename_info: only the name in the header changes (a copy)")
many = AT.info("ZZ", "", [dict(P_FT, style=f"s{k}", style_name=f"Style {k}") for k in range(6)], {})
ok("Style 0, Style 1, Style 2 and 3 more styles" in many["header"][0] and AT._join(["A", "B", "C", "D"]) == "A, B, C and D", "long source lists")

# ------------------------------------------------------------------------------------------------ (8) show
print("(8) show")
SP = [{"w": f"w{k}", "kind": "numbers" if k < 10 else f"k{k}"} for k in range(14)] + [{"w": None, "kind": "zz"}]
SH = AT.show(SP)
ok(len(SH) == 12 and {"w10", "w11", "w12", "w13"} <= set(SH), f"<= 12, every kind before a kind twice: {SH}")
ok(SH == sorted(SH, key=lambda x: int(x[1:])), "in the picks' order")
ok(AT.show(PICKS) == [p["w"] for p in PICKS], "a short list: all of them")

# ------------------------------------------------------------------------------------------------ (9) planner_text
print("(9) planner_text")
PT = AT.planner_text(INF, PICKS)
ok(PG._braces(PT) == PT and PT.startswith(INF["header"][0]), "braces consistent, header first")
ok(all(re.search(r"\b" + re.escape(p["w"]) + r"\b", PT) for p in PICKS), "every pick's template is named")
ok(AT.OVER_HEAD in PT and AT.FULL_HEAD in PT and all(ln.startswith("  ") for ln in PT.splitlines() if '"type"' in ln), "two groups, lines indented")
ok("NOT the automatic planner" not in PT and "timed scene list" not in PT, "no forbidden phrase")
try:
    from studio import plan_agents as PA, review as RV
    full = PA._full_names({"planner": PT})
    ok(full == {p["w"] for p in PICKS if p["layout"] == "full"}, f"plan_agents._full_names reads the full-screen group: {sorted(full)}")
    pl = RV._planner_lines(PT)
    ok(set(pl) == {p["w"] for p in PICKS} and all("Full-screen" in pl[p["w"]][1] for p in PICKS if p["layout"] == "full"),
       "review._planner_lines: every pick's line under its group header")
except ImportError as e:
    ok(False, f"plan_agents / review import: {e}")

# ------------------------------------------------------------------------------------------------ (10) devices / BUILDER.md / recipe
print("(10) devices, BUILDER.md, recipe_of, frozen, retire")
DV = AT.devices([{"w": P_FT["w"], "t0": 0.2}, {"key": P_GC["key"], "t0": 3.9}, {"w": "nope", "t0": 1}], PICKS)
ok(DV == {"devices": [{"name": P_FT["label"], "template": P_FT["w"], "ours": 0.8, "dur": 0.6},
                      {"name": P_GC["label"], "template": P_GC["w"], "ours": 4.5, "dur": 0.6}]}, f"devices.json from the slots: {DV}")
COLORS = {"preset": "gta6", "accent": "#FF4D6D", "accent2": "#3DF2C4", "light": "#FFF3D6", "dark": "#081036"}
REC = AT.recipe_of("ZZ GTA Mix", PICKS, INF, COLORS)
ok(REC["version"] == 1 and REC["name"] == "ZZ GTA Mix" and REC["info"] == INF and REC["shot_len"] == GC["shot_len"] and REC["gap_s"] == 12
   and REC["scope"] is True and REC["picks"] == PICKS, "recipe_of: a new recipe")
REC2 = AT.recipe_of("ZZ GTA Mix", PICKS[:2], INF, COLORS, retired=AT.retire(REC, [p["key"] for p in PICKS[:2]]), old=REC)
ok(REC2["version"] == 2 and REC2["made"] == REC["made"] and [p["w"] for p in REC2["retired"]] == [p["w"] for p in PICKS[2:]],
   "an Edit: version + 1, made kept, dropped picks retired")
FZ = AT.frozen(REC2)
ok(FZ == {p["key"]: p["w"] for p in PICKS}, "frozen(): every pick's and retired pick's wrapper name by key")
ok(AT.retire(REC2, [p["key"] for p in PICKS]) == [], "a re-added retired pick leaves RETIRED")
MD = AT.builder_md(SID, "ZZ GTA Mix", REC2)
ok(all(p["w"] in MD for p in PICKS) and f"python -m studio.animbuilder edit {SID}" in MD and "#FF4D6D" in MD and "Retired" in MD,
   "BUILDER.md: picks, retired, colours, how to edit")

# ------------------------------------------------------------------------------------------------ (4) theme_text
print("(4) theme_text (on the records of 5-7)")
TRICK = dict(P_FT, label='ZZ "big" \\ {x} getattr sys.path __module__ exec(1) · ü 😀', key="flighttest:ft_bignum")
REC3 = AT.recipe_of("ZZ GTA Mix", [P_GC, TRICK, P_CL, P_IC, P_GONE], INF, COLORS, retired=[dict(P_FT, w=SID + "_old_big", key="flighttest:old")])
REC3["info"] = dict(INF, description='a "quote" and getattr( and sys.modules and \\ backslash')
TXT = AT.theme_text(SID, REC3)
try:
    compile(TXT, "theme.py", "exec")
    ok(True, f"compiles ({len(TXT)} chars)")
except SyntaxError as e:
    ok(False, f"compiles: {e}")
TREE = ast.parse(TXT)
VALS = {t.id: ast.literal_eval(n.value) for n in TREE.body if isinstance(n, ast.Assign) for t in n.targets
        if isinstance(t, ast.Name) and t.id in ("ID", "NAME", "COLORS", "FONTS", "LOOK", "SCOPE", "INFO", "PICKS", "RETIRED", "SHOW")}
WANT = {"ID": SID, "NAME": "ZZ GTA Mix", "COLORS": COLORS, "FONTS": "keep", "LOOK": None, "SCOPE": True, "INFO": REC3["info"],
        "PICKS": REC3["picks"], "RETIRED": REC3["retired"], "SHOW": AT.show(REC3["picks"])}
ok(VALS == WANT, "the recipe literals round-trip (ID, NAME, COLORS, FONTS, LOOK, SCOPE, INFO, PICKS, RETIRED, SHOW)"
   + ("" if VALS == WANT else f" - {[k for k in WANT if VALS.get(k) != WANT[k]]}"))
ok(not re.search(r"getattr|sys\.|__module__|exec\(|eval\(", TXT), "no getattr / sys. / __module__ / exec( in the text (the strings say it in escapes)")
ok(all(c in TXT for c in ("THEME = _rt().theme(ID, PICKS + RETIRED, COLORS, LOOK, FONTS, SCOPE)", "TEMPLATES = _rt().templates(ID, PICKS + RETIRED)",
                          "STYLE = _rt().style(ID, NAME, INFO, PICKS)", "return _rt().sample(hf, ID, only)", "_rt().demo(hf, ID, SHOW)")),
   "the 4 runtime calls + sample / demo")
DOC = ast.get_docstring(TREE) or ""
ok(all(any(ln.startswith(p["w"] + "  ") for ln in DOC.splitlines()) for p in REC3["picks"] + REC3["retired"]),
   "the module docstring has a '<name>  <what it draws>' line per template")
DRAFT = AT.theme_text(SID, REC3, draft=True)
ok(f'ID = "{SID}__next"' in DRAFT and DRAFT.replace(f'ID = "{SID}__next"', f'ID = "{SID}"') == TXT, 'the draft text: ID = "<id>__next", nothing else differs')
try:
    AT.theme_text("not_a_builder_id", REC3)
    ok(False, "a non-builder id is refused")
except ValueError:
    ok(True, "a non-builder id is refused")
ok(compile(AT.theme_text(SID, {"picks": [P_FT], "name": "ZZ"}), "t", "exec") is not None, "a recipe without info / colours still gives a valid file")
if importlib.util.find_spec("studio.animbuilder_rt"):
    from app import reaper as RP
    os.makedirs(U.path(SID, "research"), exist_ok=True)
    REC4 = AT.recipe_of("ZZ GTA Mix", PICKS, INF, COLORS)
    open(U.path(SID, "theme.py"), "w", encoding="utf-8").write(AT.theme_text(SID, REC4))
    U.write({"id": SID, "name": "ZZ GTA Mix", "niche": "", "notes": "", "files": [], "status": "ready", "stage": "done", "pct": 100,
             "detail": "Made with the Animation Builder", "created": time.time(), "anim_builder": REC4, "anim_reel": {"state": "waiting"}})
    mod = U._load(SID)
    probs = RP.check(U.read(SID))
    ok(len(probs) == 1 and "preview.mp4 missing" in probs[0], f"WP1 present: it loads, reaper.check() finds only the preview missing: {probs}")
    tn = [f.__name__ for f in getattr(mod, "TEMPLATES", [])]
    ok(tn == [p["w"] for p in PICKS if not p["keep_name"]], f"TEMPLATES = the wrapped picks (the gone one too, no keep_name): {tn}")
    U.register(M)
    st = dict(mod.STYLE, id=SID, theme=SID, user=True)
    live = [p["w"] for p in PICKS if p is not P_GONE]
    ok(PG._braces(st["planner"]) == st["planner"] and all(PG._style_tpl(st, w) or w in PG.BUILTIN_TPL for w in live),
       "plan_gemini: braces consistent, _style_tpl true for every resolvable pick")
    cat = PG._style_catalog(st)
    ok(all(f"- {w}(" in cat for w in live) and P_GONE["w"] not in st["planner"], "_style_catalog has a row for each; the gone one is never offered")
    # 2026-11-23 (Reaper Intelligence 1b): ONE density line - the header's "About one animation every 12 s" and the template list's
    # closing line say the same rate (it said "About one every 15-25 s" on top of the style's own); a pack keeps the catalog's line
    ok(st.get("gap_s") == INF["gap_s"] == 12 and "About one animation every 12 s" in st["planner"]
       and "- About one every 12 s (this style's own rate)" in cat and "15-25 s" not in cat,
       "a builder style: one density line, its own (the header's rate = the template list's)")
    pk_ = S.get("teal_dossier") or S.get("red_protocol")
    ok(pk_ is None or ("gap_s" not in pk_ and "- About one every 15-25 s, where the narrator says" in PG._style_catalog(pk_)),
       "a style pack (no gap_s) keeps the catalog's 15-25 s line")
    spec = importlib.util.spec_from_file_location(f"user_style_{SID}__next", U.path(SID, "theme.py"))
    open(U.path(SID, "theme.next.py"), "w", encoding="utf-8").write(AT.theme_text(SID, REC4, draft=True))
    spec = importlib.util.spec_from_file_location(f"user_style_{SID}__next", U.path(SID, "theme.next.py"))
    dm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dm)
    ok(dm.ID == SID + "__next" and [f.__name__ for f in dm.TEMPLATES] == tn, "the draft module loads with the same wrapper names")
else:
    print("  skip WP1 not present: the load + reaper.check() part runs once studio/animbuilder_rt.py exists")

# ------------------------------------------------------------------------------------------------ the end
AFTER = snap() if os.path.isdir(REAL_US) else set()
ok(AFTER == BEFORE, "the real user_styles listing is unchanged" + ("" if AFTER == BEFORE else f" - new {sorted(AFTER - BEFORE)[:5]} gone {sorted(BEFORE - AFTER)[:5]}"))
shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not N['bad'] else 'FAILED'} ({N['ok']} checks" + (f", {N['bad']} failed)" if N["bad"] else ")"))
sys.exit(1 if N["bad"] else 0)
