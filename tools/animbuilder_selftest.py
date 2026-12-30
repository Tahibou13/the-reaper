"""Animation Builder - saved style + console selftest (WP4 of research/animation_builder/DESIGN.md 9.3: studio/animbuilder.py and the
three guards in app/reaper.py, app/addons_api.py, studio/addons.py). No network (socket connect patched to raise), no render (the
reel job's `python -m app.reaper preview` is a stub), no member data: every file goes to a temp folder (YTA_ANIMBUILDER_DIR,
YTA_ANIMBUILDER_PROJ, YTA_ANIMBUILDER_PUBLIC, YTA_AUTOPILOT_DIR, user_styles.DIR); the member style, the videos and every name in
the fixtures are MADE UP (zz_abtest_* / "ZZ ..."); the shipped catalog / pack styles are only read. The real user_styles/ listing is
compared before / after (the worktree's user_styles is a junction to the owner's real styles).

  .venv\\Scripts\\python.exe tools\\animbuilder_selftest.py        -> "ALL OK (N checks)" as the last line   (AB_STOP=1: stop at the first)

  (1) save with ONE key -> request.json ready + anim_builder + anim_reel waiting, theme.py loads, TEMPLATES prefixed and registered
  (2) save with 4 keys from 3 sources (a catalog style, a GTA pack, a made-up member style) -> STYLE keys, the planner names every
      wrapper, braces consistent, no forbidden phrase; plan_gemini._style_tpl / _style_catalog; styles.available() / public_view()
      list it (user + mine); autopilot.styles() -> page; reaper.check() empty after a fake preview.mp4
  (3) codes: no_name, name_taken, none_ticked, too_many, twice, source_gone, bad_color, busy (+ bad_key, not_found, not_builder)
  (4) edit drops a pick -> RETIRED (still on studio.motion, callable), gone from the planner; rename keeps id + wrapper names; a
      broken edit (a pick that draws in its own style but not in the builder) leaves the old theme.py working
  (5) delete refused while a waiting / interrupted / pending job.json, Autopilot or an Autopilot run in the making uses it (in_use,
      review AB-DEL-2), allowed after; moved to removed/; restore; a non-builder style -> not_builder, folder kept
  (+) a hand pick (ft_polaroids: pictures no planner can give) saves, stays out of the planner (AB-RT-1); a builder style as the source
      of another -> bad_key; a lock / "rendering" pid a newer process got is no holder (ab-locks-pid-reuse)
  (6) refresh after the member style renamed a parameter: check reported it, the wrapper signature already follows on load, the
      planner line is updated, check is clean after
  (7) the reel job (procprio.run stubbed): waiting -> rendering -> done, the collage put back; an error keeps the log's last line; a
      "rendering" with a dead pid -> reel_requeue() starts the job (spawn patched); a live reel lock -> no second job
  (8) the guards: app.reaper show / done exit with the pointer, preview / check pass; the add-ons overview's mine.styles lacks it;
      addons.export_style raises SystemExit
  (9) live(), presets(), styles(), get_style() shapes; the console (main)
"""
import contextlib, glob, io, json, os, re, shutil, socket, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True                         # never a .pyc next to a real member style (user_styles is a junction)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="abtest_")
for k, v in {"YTA_ANIMBUILDER_DIR": os.path.join(TMP, "ab"), "YTA_ANIMBUILDER_PROJ": os.path.join(TMP, "projects"),
             "YTA_ANIMBUILDER_PUBLIC": os.path.join(TMP, "public.json"), "YTA_AUTOPILOT_DIR": os.path.join(TMP, "autopilot"),
             "YTA_NO_AUTOPILOT": "1", "PYTHONDONTWRITEBYTECODE": "1"}.items():
    os.environ[k] = v
os.environ.pop("YTA_AB_NOSCOPE", None)
for d in ("ab", "projects", "autopilot", "user_styles"):
    os.makedirs(os.path.join(TMP, d))
REAL_US = os.path.join(ROOT, "user_styles")


def snap():
    """the real user_styles listing (paths only: the owner's studio may touch a file's time while this runs)"""
    out = set()
    for d, ds, fs in os.walk(REAL_US):
        for x in ds + fs:
            out.add(os.path.relpath(os.path.join(d, x), REAL_US))
    return out


BEFORE = snap() if os.path.isdir(REAL_US) else set()


def _no_net(*a, **k):
    raise OSError("animbuilder selftest: no network")


socket.socket.connect = _no_net
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net

N = {"ok": 0, "bad": 0}
FAILS = []
STOP = os.environ.get("AB_STOP") == "1"


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    if not cond:
        FAILS.append(what)
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond and STOP:
        raise SystemExit(f"FAILED: {what}")


def quiet(fn, *a, **k):
    """(result, stdout) of a call"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def w(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text if isinstance(text, str) else json.dumps(text, indent=1))


def jread(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


# ================================================================================================ fixtures (made up)
from studio import user_styles as U                    # noqa: E402
U.DIR = os.path.join(TMP, "user_styles")

MEMBER = '''"""ZZ Abtest Member - a MADE-UP member style for tools/animbuilder_selftest.py (temp folder only)."""
ZZ_ACC = "#3366FF"


def zz_abtest_m_label(ctx, t0, dur, __P__, sub=""):
    """a made-up label on the footage: the words in a bar, a detail under them"""
    ctx.clip(f'<div class="zzml"><b style="color:{ZZ_ACC}">{__P__}</b><i>{sub}</i></div>', t0, dur, 12)
    ctx.js.append(f'tl.fromTo(".zzml",{{opacity:0}},{{opacity:1,duration:0.3}},{t0:.3f});')


def zz_abtest_m_card(ctx, t0, dur, title, n=3):
    """a made-up full-screen card with a number"""
    ctx.clip(f'<div class="zzmc" style="background:#0A0A14"><h1 style="color:{ZZ_ACC}">{title}</h1><b>{n}</b></div>', t0, dur, 10)


def zz_abtest_m_needs(ctx, t0, dur, text):
    """a made-up card that reads its own theme's zz_only key (it draws in its own style, never inside a builder style)"""
    ctx.clip(f'<div class="zzmn" style="color:{ctx.theme["zz_only"]}">{text}</div>', t0, dur, 10)


def zz_abtest_m_picky(ctx, t0, dur, zz_pairs):
    """a made-up chart that needs [[label, value], ...] (a neutral sample text cannot draw it - in its own style either)"""
    rows = "".join(f"<i>{a}: {b}</i>" for a, b in zz_pairs)
    ctx.clip(f'<div class="zzmp">{rows}</div>', t0, dur, 10)


def zz_abtest_m_js(ctx, t0, dur, zz_expr):
    """a made-up mover whose zz_expr goes into its timeline code as a number"""
    ctx.clip('<div class="zzmj">x</div>', t0, dur, 10)
    ctx.js.append(f'tl.to(".zzmj",{{x:{zz_expr}}},{t0:.3f});')


THEME = {"accent": ZZ_ACC, "hl_h": "100%", "zz_only": "#22DD99",
         "css": ".zzml{position:absolute;left:80px;bottom:90px;color:#FFFFFF;background:rgba(10,10,20,.8)}.zzml b{color:#3366FF}"
                ".zzmc{position:absolute;inset:0;color:#FFFFFF}.zzmc h1{color:#3366FF}.zzmn{position:absolute;inset:0}"
                ".zzmp,.zzmj{position:absolute;inset:0}",
         "faces": []}
TEMPLATES = [zz_abtest_m_label, zz_abtest_m_card, zz_abtest_m_needs, zz_abtest_m_picky, zz_abtest_m_js]
STYLE = {"name": "ZZ Abtest Member", "niche": "Made-up tests", "tagline": "A made-up member style", "description": "Made up.",
         "templates": ["Label", "Card"], "formats": ["long"], "plan": {"cuts_only": True, "wipes": 0, "commentary": True},
         "shot_len": "4-6",
         "planner": ("STYLE: ZZ ABTEST MEMBER (made up)\\n"
                     '- Labels: {{"type":"zz_abtest_m_label","__P__":"<2-4 words>","sub":"<a detail>"}} on the footage when a place is named\\n'
                     '- Cards: {{"type":"zz_abtest_m_card","title":"<3-5 words>","n":<number>}} for a big number\\n')}


def demo(hf):
    raise SystemExit("no demo in the selftest")
'''
w(os.path.join(U.DIR, "zz_abtest_m", "theme.py"), MEMBER.replace("__P__", "text"))
w(os.path.join(U.DIR, "zz_abtest_m", "request.json"), {"id": "zz_abtest_m", "name": "ZZ Abtest Member", "niche": "Made-up tests",
                                                        "notes": "", "files": [], "status": "ready", "stage": "done", "pct": 100,
                                                        "created": time.time()})
_reg = io.StringIO()
with contextlib.redirect_stdout(_reg):
    from studio import motion as M, styles as S       # noqa: E402  (registers the built-ins, the packs and the temp member style)
from studio import animbuilder as AB, animindex as AI, animtext as AT, animbuilder_rt as RT, animkinds as K   # noqa: E402
from studio import plan_gemini as PG                   # noqa: E402
print(f"temp folder {TMP}")
ok(os.path.normcase(AB.DIR) == os.path.normcase(os.path.join(TMP, "ab")) and os.path.normcase(AI.PROJ) == os.path.normcase(
    os.path.join(TMP, "projects")) and os.path.normcase(AB.AP_DIR) == os.path.normcase(os.path.join(TMP, "autopilot")),
   "the module follows YTA_ANIMBUILDER_DIR / _PROJ / YTA_AUTOPILOT_DIR")
ok("zz_abtest_m_label" in vars(M) and "zz_abtest_m" in M.THEMES, "the made-up member style is registered (temp user_styles)")

# the sample footage, made quickly once (the runtime normalises the shipped stock clips the first time: ~1 min)
st_dir = os.path.join(TMP, "ab", "stock")
os.makedirs(st_dir)
for n, c in (("clip_a", "0x1d3557"), ("clip_b", "0x3a2a1c")):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={c}:s=1920x1080:d=8:r=30", "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", "-g", "30", os.path.join(st_dir, n + ".mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", os.path.join(st_dir, n + ".mp4"), "-frames:v", "1",
                    os.path.join(st_dir, n.replace("clip", "still") + ".jpg")], check=True)
ok(all(os.path.getsize(p) > 1000 for p in RT.stock().values()), "sample footage ready (temp stock/)")


def rec(style, fn, frm=(), **extra):
    """an index record (animindex's A shape) of a real function, as the index job would write it"""
    f = getattr(M, fn)
    ent = AB._style_entry(style)
    theme = (ent or {}).get("theme") or style
    A = {"key": f"{style}:{fn}", "fn": fn, "style": style, "style_name": (ent or {}).get("name") or style, "mod": K.mod_of(f),
         "bundle": K.bundle(theme, f), "inline": K.inline(theme, f), "src": "catalog", "from": list(frm), "name": K.name(f, style),
         "desc": K.desc(f), "kind": K.kind(f), "layout": K.layout(f), "tags": [], "params": K.params(f), "pics": False,
         "keep_name": fn in K.KEEP_NAME, "wraps": None, "uses": 0, "videos": {}, "variants": {}, "examples": [], "win": None,
         "sample": None, "args": None, "ok": True, "why": None}
    A.update(extra)
    return A


ANIMS = [rec("flighttest", "ft_bignum", args={"value": 20000, "text": "FT/MIN DESCENT"}),
         rec("flighttest", "ft_kicker", args={"text": "MAY 17 · ZZ FIELD"}),
         rec("gta_countdown", "gta_countdown_count", args={"n": 12, "word": "changes"}),
         rec("insolite", "item_card", args={"caption": "ZZ thing", "rank": 3}),
         rec("zz_abtest_m", "zz_abtest_m_label", frm=["style"], sample={"text": "ZZ HELLO", "sub": "zz world"}),
         rec("zz_abtest_m", "zz_abtest_m_card", frm=["style"], sample={"title": "ZZ big card", "n": 7}),
         rec("zz_abtest_m", "zz_abtest_m_needs", frm=["style"], sample={"text": "ZZ needs"}),
         rec("zz_abtest_m", "zz_abtest_m_picky", frm=["style"], name="ZZ Picky"),
         rec("zz_abtest_m", "zz_abtest_m_js", frm=["style"], name="ZZ Js")]
TWO = dict(ANIMS[3], key="zz_abtest_two:item_card", style="zz_abtest_two", style_name="ZZ Abtest Two")   # another style's item_card
GONE = {"key": "zz_abtest_gone:zz_abtest_gone_tag", "fn": "zz_abtest_gone_tag", "style": "zz_abtest_gone", "style_name": "ZZ Gone",
        "mod": "user:zz_abtest_gone", "bundle": ["zz_abtest_gone"], "inline": "zz_abtest_gone", "name": "ZZ gone tag", "kind": "labels",
        "layout": "over", "from": ["video"], "params": [{"n": "text", "req": True}], "sample": {"text": "ZZ"}, "keep_name": False, "ok": True}
GONE2 = dict(GONE, key="zz_abtest_gone:zz_abtest_gone_two", fn="zz_abtest_gone_two", name="ZZ gone two", ok=False, why="source_gone")
PAL_FT = {"accent": "#E6D82E", "accent2": None, "light": "#FFFFFF", "dark": "#0B0F14"}
INDEX = {"v": 1, "probe_v": 1, "built": time.time(), "fingerprint": "zz", "parts": {}, "progress": {"running": False},
         "animations": {A["key"]: A for A in ANIMS + [TWO, GONE, GONE2]}, "videos": {},
         "styles": {"flighttest": {"name": "Flight Test", "src": "catalog", "user": False, "palette": PAL_FT, "look": True,
                                   "poster": "app/static/styles/flighttest.jpg"},
                    "gta_countdown": {"name": "Sunset Countdown", "src": "pack", "user": False, "palette": {"accent": "#FF7A45"},
                                      "poster": "library/style_pack/gta_countdown/poster.jpg"},
                    "zz_abtest_m": {"name": "ZZ Abtest Member", "src": "mystyle", "user": True, "palette": {"accent": "#3366FF"}}}}
w(os.path.join(TMP, "ab", "index.json"), INDEX)
ok(AI.entry("flighttest:ft_bignum") and AI.entry("zz_abtest_m:zz_abtest_m_label")["from"] == ["style"], "the index fixture reads back")

SPAWNS = []
_real_spawn = AB._spawn_reel
AB._spawn_reel = lambda: SPAWNS.append(time.time()) or True      # the detached reel job is never started for real here
KEY_FT, KEY_FK, KEY_GC, KEY_IC = "flighttest:ft_bignum", "flighttest:ft_kicker", "gta_countdown:gta_countdown_count", "insolite:item_card"
KEY_ML, KEY_MC, KEY_MN = "zz_abtest_m:zz_abtest_m_label", "zz_abtest_m:zz_abtest_m_card", "zz_abtest_m:zz_abtest_m_needs"
GTA6 = {"preset": "gta6", "accent": "#FF4D6D", "accent2": "#3DF2C4", "light": "#FFF3D6", "dark": "#081036"}


def styles_of():
    with contextlib.redirect_stdout(io.StringIO()):
        return {s["id"]: s for s in S.available()}


# ================================================================================================ (1) one key
print("(1) save with ONE key")
t = time.time()
r1, log1 = quiet(AB.save, {"name": "ZZ Abtest One", "keys": [KEY_FT]})
dt1 = time.time() - t
ok(r1.get("ok") and r1.get("id") == "ab_zz_abtest_one" and r1.get("status") == "ready" and r1.get("reel") == "waiting",
   f"saved in {dt1:.1f} s: {json.dumps(r1)[:160]}")
ID1 = r1.get("id") or "ab_zz_abtest_one"
q1 = U.read(ID1) if os.path.isfile(U.path(ID1, "request.json")) else {}
ok(q1.get("status") == "ready" and q1.get("stage") == "done" and q1.get("pct") == 100 and "format" not in q1,
   "request.json: status ready, stage done, no format key (a long-form catalog style)")
ok(isinstance(q1.get("anim_builder"), dict) and len(q1["anim_builder"]["picks"]) == 1 and q1["anim_builder"]["version"] == 1,
   "request.json anim_builder = the recipe (1 pick, version 1)")
ok((q1.get("anim_reel") or {}).get("state") == "waiting" and SPAWNS, "anim_reel waiting + the reel job started (spawn patched)")
mod1 = U._load(ID1)
tn1 = [f.__name__ for f in getattr(mod1, "TEMPLATES", [])]
ok(mod1 is not None and tn1 == [ID1 + "_ft_bignum"], f"theme.py loads, TEMPLATES prefixed: {tn1}")
ok(all(getattr(M, n, None) is f for n, f in zip(tn1, mod1.TEMPLATES)) and M.THEMES.get(ID1) is mod1.THEME,
   "its THEME and TEMPLATES are registered on the running studio.motion (force-register)")
ok(all(os.path.isfile(U.path(ID1, *p)) for p in (("poster.jpg",), ("research", "collage.jpg"), ("research", "devices.json"),
                                                  ("research", "BUILDER.md"))), "poster.jpg (collage), research/collage.jpg, devices.json, BUILDER.md")
ok(not os.path.exists(U.path(ID1, "theme.next.py")) and not glob.glob(os.path.join(U.DIR, ID1, "__pycache__", "*")),
   "the draft (theme.next.py) is gone, no bytecode left")
dv = jread(U.path(ID1, "research", "devices.json"))
ok(dv["devices"] and dv["devices"][0]["template"] == ID1 + "_ft_bignum" and dv["devices"][0]["ours"] == 0.6, f"devices.json: {dv}")
ok(not any(k.endswith("__next") for k in RT._SPECS) and "user_style_ab_zz_abtest_one__next" not in sys.modules, "no draft left in the registry / sys.modules")
ok(KEY_FT in AI.mine()["added"], "the ticked catalog animation is added to My animations (mine.json)")

# ================================================================================================ (2) four keys, three sources
print("(2) save with 4 keys from 3 sources (catalog, GTA pack, member style)")
SPAWNS.clear()
t = time.time()
r2, log2 = quiet(AB.save, {"name": "ZZ Abtest Mix", "niche": "ZZ made-up niche", "keys": [KEY_FT, KEY_FK, KEY_GC, KEY_ML], "colors": GTA6,
                           "labels": {KEY_GC: "ZZ big count"}, "keep": [KEY_FK]})
ok(r2.get("ok") and r2.get("n") == 4, f"saved in {time.time() - t:.1f} s: {json.dumps(r2)[:200]}")
ID2 = r2.get("id") or "ab_zz_abtest_mix"
mod2 = U._load(ID2)
st2 = dict(mod2.STYLE)
ok(all(k in st2 for k in ("name", "niche", "tagline", "description", "templates", "plan", "shot_len", "planner")) and st2["formats"] == ["long"],
   "STYLE has the 8 keys + formats ['long']")
ok(not st2.get("builder") and not st2.get("engine") and set(st2["plan"]) <= set(AT.VISUAL) and "commentary" not in st2["plan"],
   f"no builder / engine key, plan keys visual only: {st2['plan']}")
W2 = [p["w"] for p in mod2.PICKS]
ok(all(re.search(r"\b" + re.escape(x) + r"\b", st2["planner"]) for x in W2), f"the planner names every wrapper: {W2}")
ok(PG._braces(st2["planner"]) == st2["planner"], "_braces(planner) == planner")
ok(not any(ph.lower() in st2["planner"].lower() for ph, _ in AT.FORBIDDEN), "no forbidden phrase (timed scene list / NOT the automatic planner)")
ok(st2["niche"] == "ZZ made-up niche" and U.read(ID2)["niche"] == "ZZ made-up niche", "the member's niche")
pk = {p["key"]: p for p in mod2.PICKS}
ok(pk[KEY_GC]["label"] == "ZZ big count" and pk[KEY_FK]["keep"] is True and pk[KEY_FT]["keep"] is False, "labels + keep its own colours")
stA = styles_of().get(ID2)
ok(stA and stA.get("user") is True, "styles.available() lists it (user)")
ok(all(PG._style_tpl(stA, x) for x in W2), "plan_gemini._style_tpl is True for every wrapper")
cat2 = PG._style_catalog(stA)
ok(all(f"- {x}(" in cat2 for x in W2), "plan_gemini._style_catalog has a row for each")
with contextlib.redirect_stdout(io.StringIO()):
    pv = {d["id"]: d for d in S.public_view()["styles"]}
ok(pv.get(ID2, {}).get("user") is True and pv.get(ID2, {}).get("mine") is True and pv[ID2].get("poster"),
   "public_view(): user + mine + the collage poster")
from studio import autopilot as AP                     # noqa: E402
aps = {s["id"]: s for s in AP.styles()}
ok(aps.get(ID2, {}).get("page") is True and aps.get(ID2, {}).get("mine") is True, "autopilot.styles(): page True (the automatic planner can make it), mine")
from app import reaper as RP                           # noqa: E402
w(U.path(ID2, "preview.mp4"), "fake")
ok(RP.check(U.read(ID2)) == [], f"reaper.check() finds nothing missing after a fake preview.mp4: {RP.check(U.read(ID2))}")
css2 = mod2.THEME["css"]
ok("#FF4D6D" in css2.upper() and re.search(r"\.ab\d+ ", css2) and css2.count("{") == css2.count("}"),
   "the joined CSS: scoped (.abN), recoloured (#FF4D6D), balanced")
ok(AB.check(ID2) == [], f"check({ID2}) is clean: {AB.check(ID2)}")
# review AB-RT-1: an animation whose pictures only a "media:<shot id>" could give (Flight Test's polaroids) is saved for HAND plans:
# never in the planner text (a planner's media:<id> of a shot without footage fails the whole render in hf_build), said at Save
r2h, out2h = quiet(AB.save, {"name": "ZZ Handpol", "keys": [KEY_FT, "flighttest:ft_polaroids"], "colors": {"preset": "original"}})
if r2h.get("ok"):
    IDH = r2h["id"]
    modh = sys.modules.get(f"user_style_{IDH}")
    ph = next((p for p in getattr(modh, "PICKS", []) if p.get("fn") == "ft_polaroids"), {})
    pft = next((p for p in getattr(modh, "PICKS", []) if p.get("key") == KEY_FT), {})
    plh = (getattr(modh, "STYLE", None) or {}).get("planner") or ""
    md = open(U.path(IDH, "research", "BUILDER.md"), encoding="utf-8").read() if os.path.isfile(U.path(IDH, "research", "BUILDER.md")) else ""
    ok(ph.get("hand") == ["imgs"] and ph.get("w") and ph["w"] not in plh and "media:" not in plh and pft.get("w", "?") in plh
       and any("used only when Claude plans a video by hand" in x for x in r2h.get("warnings") or []) and "Hand plans only" in md
       and ph["w"] in md and "media:" not in (getattr(M, ph["w"]).__doc__ or ""),
       f"a hand pick: saved (wrapper {ph.get('w')}), not in the planner, no media: anywhere the planners read, said at Save + BUILDER.md")
    quiet(AB.delete, IDH)
else:
    ok(False, f"a style with a hand pick saves: {r2h}")

# ================================================================================================ (3) the refusal codes
print("(3) refusal codes")
c = lambda body: quiet(AB.save, body)[0]                # noqa: E731
r = c({"name": "   ", "keys": [KEY_FT]})
ok(r.get("code") == "no_name" and r.get("ok") is False and isinstance(r.get("why"), list), f"no_name: {r}")
r = c({"name": "zz abtest MIX", "keys": [KEY_FT]})
ok(r.get("code") == "name_taken" and r["why"] == ["ZZ Abtest Mix"], f"name_taken (case-insensitive): {r}")
ok(c({"name": "ZZ Abtest None", "keys": []}).get("code") == "none_ticked", "none_ticked")
r = c({"name": "ZZ Abtest Many", "keys": [f"zz_s{i}:zz_fn{i}" for i in range(25)]})
ok(r.get("code") == "too_many" and r.get("max") == 24, f"too_many (25 > 24): {r}")
r = c({"name": "ZZ Abtest Twice", "keys": [KEY_IC, "zz_abtest_two:item_card"]})
ok(r.get("code") == "twice" and r["why"] == ["List entry card (Top List)", "List entry card (ZZ Abtest Two)"], f"twice (two item_card picks): {r}")
r = c({"name": "ZZ Abtest Gone", "keys": [KEY_FT, GONE["key"]]})
ok(r.get("code") == "source_gone" and r["why"] == ["ZZ gone tag"], f"source_gone (its style is not on this PC): {r}")
r = c({"name": "ZZ Abtest Gone", "keys": [GONE2["key"]]})
ok(r.get("code") == "source_gone" and r["why"] == ["ZZ gone two"], f"source_gone (the index says so): {r}")
for colors, field in (({"preset": "custom", "accent": "red"}, "accent"), ({"preset": "custom", "accent": "#12345"}, "accent"),
                      ({"preset": "custom", "accent": "#FF2D55", "light": "#222222"}, "light"),
                      ({"preset": "custom", "accent": "#FF2D55", "dark": "#EEEEEE"}, "dark"),
                      ({"preset": "custom"}, "accent"), ({"preset": "zz_nope"}, "preset")):
    r = c({"name": "ZZ Abtest Color", "keys": [KEY_FT], "colors": colors})
    ok(r.get("code") == "bad_color" and field in r["why"], f"bad_color {colors} -> {r.get('why')}")
r = c({"name": "ZZ Abtest Key", "keys": ["not a key"]})
ok(r.get("code") == "bad_key" and r["why"] == ["not a key"], "bad_key (not key-shaped)")
r = c({"name": "ZZ Abtest Key", "keys": ["flighttest:zz_no_such_function"]})
ok(r.get("code") == "bad_key", f"bad_key (no such animation): {r}")
KEY_AB = f"{ID1}:lower_third"                         # review ab-index-builder-as-source: an older index's "<ab id>:lower_third"
idx3 = jread(os.path.join(TMP, "ab", "index.json"))
idx3["animations"][KEY_AB] = dict(rec("classic", "lower_third"), key=KEY_AB, style=ID1, style_name="ZZ Abtest One", bundle=[ID1], inline=ID1)
w(os.path.join(TMP, "ab", "index.json"), idx3)
r = c({"name": "ZZ Abtest Nest", "keys": [KEY_AB]})
ok(r.get("code") == "bad_key" and r["why"] == [KEY_AB] and not os.path.isdir(U.path("ab_zz_abtest_nest")),
   f"bad_key: a builder style is never the SOURCE of another (no nested scoping): {r.get('code')}")
del idx3["animations"][KEY_AB]
w(os.path.join(TMP, "ab", "index.json"), idx3)
ok(c({"name": "ZZ Abtest Upd", "keys": [KEY_FT], "update": "ab_zz_nope"}).get("code") == "not_found", "update of a missing style: not_found")
ok(c({"name": "ZZ Abtest Upd", "keys": [KEY_FT], "update": "zz_abtest_m"}).get("code") == "not_found", "update of a non-ab id: not_found")
os.makedirs(U.path("ab_zz_plain"), exist_ok=True)
w(U.path("ab_zz_plain", "request.json"), {"id": "ab_zz_plain", "name": "ZZ Plain", "status": "ready"})
ok(c({"name": "ZZ Abtest Upd", "keys": [KEY_FT], "update": "ab_zz_plain"}).get("code") == "not_builder", "update of a non-builder style: not_builder")
sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
w(os.path.join(TMP, "ab", ".save.lock"), {"pid": sleeper.pid, "started": time.time()})
ok(c({"name": "ZZ Abtest Busy", "keys": [KEY_FT]}).get("code") == "busy", "busy while another live process holds .save.lock")
sleeper.kill()
sleeper.wait()
r = c({"name": "ZZ Abtest Busy", "keys": [KEY_FT]})
ok(r.get("ok") and r["id"] == "ab_zz_abtest_2", f"a dead holder's .save.lock is taken over (16 chars + a name prefix taken -> _2): {r.get('id')}")
ok(not os.path.exists(os.path.join(TMP, "ab", ".save.lock")), "the lock is released after a save")
left = sorted(d for d in os.listdir(U.DIR) if d.startswith("ab_") and d not in (ID1, ID2, r.get("id"), "ab_zz_plain"))
ok(not left, f"refused saves leave no style folder behind {left}")
ok(AB.HTTP["busy"] == 409 and AB.HTTP["not_builder"] == 404 and AB.HTTP["no_name"] == 400 and AB.say(r) == "", "HTTP map + say()")

# ================================================================================================ (4) edit, rename, broken edit
print("(4) edit / rename / a broken edit")
SPAWNS.clear()
old_w = {p["key"]: p["w"] for p in mod2.PICKS}
AB._SPAWNED[0] = 0
r4, _ = quiet(AB.save, {"update": ID2, "name": "ZZ Abtest Mix", "keys": [KEY_FT, KEY_GC, KEY_ML, KEY_MC], "colors": GTA6})
ok(r4.get("ok") and r4.get("id") == ID2 and r4.get("version") == 2 and r4.get("update") is True, f"an Edit: same id, version 2: {r4}")
mod4 = U._load(ID2)
rec4 = U.read(ID2)["anim_builder"]
ret_w = old_w[KEY_FK]
ok([p["w"] for p in rec4["retired"]] == [ret_w], f"the dropped pick is RETIRED: {[p['w'] for p in rec4['retired']]}")
ok(callable(getattr(M, ret_w, None)) and ret_w in [f.__name__ for f in mod4.TEMPLATES], "the retired wrapper is still on studio.motion + in TEMPLATES")
ctx = M.Ctx(os.path.join(TMP, "hf_ret"), theme=ID2)
n0 = len(ctx.els)
res_ret, _ = quiet(getattr(M, ret_w), ctx, 0.5, 2.5, text="ZZ MAY 17")
ok(len(ctx.els) > n0, "... and callable: it still draws for a video planned before the Edit")
ok(not re.search(r"\b" + re.escape(ret_w) + r"\b", mod4.STYLE["planner"]), "... and gone from the planner")
ok(all(old_w[k] == p["w"] for p in mod4.PICKS for k in [p["key"]] if k in old_w), "kept picks keep their wrapper names")
ok(any(p["key"] == KEY_MC for p in mod4.PICKS) and SPAWNS, "the added pick is in, the reel queued again")
ok(U.read(ID2)["anim_reel"]["state"] == "waiting", "anim_reel waiting again")
r4b, _ = quiet(AB.save, {"update": ID2, "name": "ZZ Abtest Mix", "keys": [KEY_FT, KEY_GC, KEY_ML, KEY_MC, KEY_FK], "colors": GTA6})
mod4b = U._load(ID2)
ok(r4b.get("ok") and [p["w"] for p in mod4b.PICKS if p["key"] == KEY_FK] == [ret_w] and not U.read(ID2)["anim_builder"]["retired"],
   "re-adding the retired pick gives its old wrapper name back (and it leaves RETIRED)")
names_before = [f.__name__ for f in mod4b.TEMPLATES]
mt_before = os.path.getmtime(U.path(ID2, "theme.py"))
rr, _ = quiet(AB.rename, ID2, "ZZ Abtest Max")   # same length as before: a stale .pyc would be the risk
mod_r = U._load(ID2)
ok(rr.get("ok") and rr["id"] == ID2 and mod_r.STYLE["name"] == "ZZ Abtest Max" and U.read(ID2)["name"] == "ZZ Abtest Max",
   f"rename: STYLE + request.json name changed: {rr}")
ok([f.__name__ for f in mod_r.TEMPLATES] == names_before and "STYLE: ZZ ABTEST MAX" in mod_r.STYLE["planner"],
   "rename keeps the id + every wrapper name; the planner header follows")
ok(int(os.path.getmtime(U.path(ID2, "theme.py"))) > int(mt_before), "the regenerated theme.py's whole-second mtime moved on (never a stale .pyc)")
ok(quiet(AB.rename, ID2, "  ")[0].get("code") == "no_name" and quiet(AB.rename, ID2, "zz abtest one")[0].get("code") == "name_taken"
   and quiet(AB.rename, "zz_abtest_m", "ZZ X")[0].get("code") == "not_builder", "rename codes: no_name, name_taken, not_builder")
before_txt = open(U.path(ID2, "theme.py"), encoding="utf-8").read()
before_ver = U.read(ID2)["anim_builder"]["version"]
rb, logb = quiet(AB.save, {"update": ID2, "name": "ZZ Abtest Max", "keys": [KEY_FT, KEY_MN], "colors": GTA6})
ok(rb.get("code") == "broken" and rb["why"] == [AI.entry(KEY_MN)["name"]] and "draws in its own style but not in this one" in json.dumps(rb),
   f"a broken edit is refused: {json.dumps(rb)[:220]}")
ok(open(U.path(ID2, "theme.py"), encoding="utf-8").read() == before_txt and U.read(ID2)["anim_builder"]["version"] == before_ver,
   "... and the old theme.py + recipe stay as they were")
U._LOADED.pop(ID2, None)
mod_ok = U._load(ID2)
ok(mod_ok is not None and [f.__name__ for f in mod_ok.TEMPLATES] == names_before and not os.path.exists(U.path(ID2, "theme.next.py")),
   "... the old theme.py still loads and works; no theme.next.py left")
rw, _ = quiet(AB.save, {"name": "ZZ Abtest Warn", "keys": [KEY_FT, "zz_abtest_m:zz_abtest_m_picky", "zz_abtest_m:zz_abtest_m_js"]})
ww = rw.get("warnings") or []
ok(rw.get("ok") and rw.get("n") == 3, f"picks the sample values cannot draw - the same in their own style - are saved: {json.dumps(rw)[:160]}")
ok(any(x.startswith("ZZ Picky: not drawn on the sample footage") and "same way in its own style" in x for x in ww),
   "... a warning: not drawn on the sample (its own style fails the same way)")
ok(any(x.startswith("ZZ Js: its timeline code does not parse with the sample values") for x in ww),
   f"... a warning: its timeline code does not parse with the sample values (the same in its own style): {ww}")
from studio import hf_build as HB                       # noqa: E402
_nv = HB.norm_video
stc = RT.stock()["clip_a"]
t = time.time()
with AB._fast_stock():
    HB.norm_video(stc, os.path.join(TMP, "nv_copy.mp4"), 4.0)
ok(os.path.getsize(os.path.join(TMP, "nv_copy.mp4")) == os.path.getsize(stc) and time.time() - t < 3 and HB.norm_video is _nv,
   "previews: a template normalising the stock clip itself gets it linked / copied (no re-encode); norm_video restored after")

# ================================================================================================ (5) delete / restore
print("(5) delete / restore")
job = os.path.join(TMP, "projects", "zz_abtest_video", "job.json")
w(job, {"id": "zz", "slug": "zz_abtest_video", "title": "ZZ Abtest Video", "status": "waiting", "options": {"style": ID2}})
r5 = quiet(AB.delete, ID2)[0]
ok(r5.get("code") == "in_use" and r5["why"] == ["ZZ Abtest Video"] and os.path.isdir(U.path(ID2)), f"in_use while a waiting video uses it: {r5}")
j = jread(job)
for stt in ("interrupted", "pending"):                 # review AB-DEL-2: a render a studio restart cut off resumes - still in the making
    j["status"] = stt
    w(job, j)
    r5 = quiet(AB.delete, ID2)[0]
    ok(r5.get("code") == "in_use" and r5["why"] == ["ZZ Abtest Video"] and os.path.isdir(U.path(ID2)),
       f"in_use while a video using it is '{stt}' (only done / error / cancelled are finished): {r5.get('code')}")
j["status"] = "done"
w(job, j)
w(os.path.join(TMP, "autopilot", "state.json"), {"style": ID2, "channel": {"cid": "UCzz"}})
r5 = quiet(AB.delete, ID2)[0]
ok(r5.get("code") == "in_use" and r5["why"] == ["Channel Autopilot"], f"in_use while Channel Autopilot uses it: {r5}")
w(os.path.join(TMP, "autopilot", "state.json"), {"style": "documentary", "channel": {"cid": "UCzz"}})   # Autopilot switched its style
run_f = os.path.join(TMP, "autopilot", "runs", "1108zz-abtest.json")
w(run_f, {"id": "1108zz-abtest", "stage": "voice", "style": ID2})
r5 = quiet(AB.delete, ID2)[0]
ok(r5.get("code") == "in_use" and r5["why"] == ["Channel Autopilot"] and os.path.isdir(U.path(ID2)),
   f"in_use while an Autopilot video in the making (runs/<id>.json at 'voice') still carries it: {r5.get('code')}")
w(run_f, {"id": "1108zz-abtest", "stage": "ready", "style": ID2})
ok(AB._users(ID2) == [], "an Autopilot video that is ready (or a run in another style) uses it no more")
os.remove(run_f)
os.remove(os.path.join(TMP, "autopilot", "state.json"))
r5 = quiet(AB.delete, ID2)[0]
moved = glob.glob(os.path.join(TMP, "ab", "removed", ID2 + "-*"))
ok(r5.get("ok") and r5.get("moved") is True and not os.path.exists(os.path.join(U.DIR, ID2)) and len(moved) == 1
   and os.path.isfile(os.path.join(moved[0], "request.json")), f"deleted = moved to removed/: {r5.get('to')}")
ok(ID2 not in styles_of() and ID2 not in [b["id"] for b in AB.styles()], "gone from the styles on HOME and from the builder row")
r5 = quiet(AB.restore, ID2)[0]
ok(r5.get("ok") and os.path.isfile(U.path(ID2, "theme.py")) and ID2 in styles_of() and not glob.glob(os.path.join(TMP, "ab", "removed", ID2 + "-*")),
   f"restore brings it back: {r5}")
ok(quiet(AB.restore, ID2)[0].get("code") == "not_found", "restore with nothing removed: not_found")
os.makedirs(os.path.join(TMP, "ab", "removed", ID2 + "-20261108-000000"))
w(os.path.join(TMP, "ab", "removed", ID2 + "-20261108-000000", "request.json"), {"id": ID2})
ok(quiet(AB.restore, ID2)[0].get("code") == "exists", "restore while the id is on this PC again: exists")
shutil.rmtree(os.path.join(TMP, "ab", "removed", ID2 + "-20261108-000000"))
r5 = quiet(AB.delete, "zz_abtest_m")[0]
ok(r5.get("code") == "not_builder" and os.path.isfile(U.path("zz_abtest_m", "theme.py")), "a non-builder style: not_builder, its folder kept")
ok(quiet(AB.delete, "ab_zz_nothing")[0].get("code") == "not_found" and quiet(AB.delete, "../x")[0].get("code") == "not_found", "unknown / bad ids: not_found")

# ================================================================================================ (6) refresh after a source changed
print("(6) refresh after the member style renamed a parameter")
ok(AB.check(ID2) == [], "check is clean before the source changes")
mf = U.path("zz_abtest_m", "theme.py")
w(mf, MEMBER.replace("__P__", "words"))
t2 = os.path.getmtime(mf) + 2
os.utime(mf, (t2, t2))
probs6 = AB.check(ID2)
ok(any("changed its parameters" in x and "refresh" in x for x in probs6), f"check reports it: {probs6}")
U._LOADED.pop(ID2, None)                               # = the next load (a render, a studio start)
mod6 = U._load(ID2)
w_ml = [p["w"] for p in mod6.PICKS if p["key"] == KEY_ML][0]
import inspect                                         # noqa: E402
sig6 = inspect.signature(getattr(mod6, "TEMPLATES")[[f.__name__ for f in mod6.TEMPLATES].index(w_ml)])
ok("words" in sig6.parameters and "text" not in sig6.parameters, f"the wrapper's signature already follows the source on load: {sig6}")
line_before = [p["line"] for p in mod6.PICKS if p["key"] == KEY_ML][0]
ok('"text"' in line_before.replace("{{", "{"), "the frozen planner line still says text")
out6 = AB.refresh(ID2)
mod6b = U._load(ID2)
p6 = [p for p in mod6b.PICKS if p["key"] == KEY_ML][0]
ok(out6 and "refreshed" in out6[0] and '"words"' in p6["line"] and ["words", 0] in p6["sig"] and p6["w"] == w_ml,
   f"refresh: the planner line + sig updated, the wrapper name kept: {out6}")
ok('"words"' in mod6b.STYLE["planner"] and AB.check(ID2) == [], "the planner says words now; check is clean")
ok(AB.refresh(ID2)[0].endswith("up to date (4 animations)") or "up to date" in AB.refresh(ID2)[0], "a second refresh: up to date")
ok(any(ID2 in x for x in AB.refresh()), "refresh --all walks every builder style")

# ================================================================================================ (7) the reel job
print("(7) the reel job (app.reaper preview stubbed)")
from studio import procprio                            # noqa: E402
AB._wait_resources = lambda **k: (True, "")
SEEN = []
_real_run = procprio.run


def fake_run(cmd, low=None, **kw):
    sid = cmd[-1]
    SEEN.append((cmd[-3:], (U.read(sid).get("anim_reel") or {}).get("state"), bool(low and low())))
    w(U.path(sid, "preview.mp4"), "zz fake reel")
    with open(U.path(sid, "poster.jpg"), "wb") as fh:
        fh.write(b"zz a frame of the reel, not the collage")
    kw["stdout"].write("preview ready: zz\n")
    return 0


procprio.run = fake_run
for sid in AB._builder_ids():                          # only the Mix waits for its reel in this part
    if sid != ID2:
        AB._set_reel(sid, state="done", detail="", pid=None)
AB._set_reel(ID2, state="waiting", detail="", pid=None, t=time.time(), tries=0)
rc, out7 = quiet(AB.run_reel)
q7 = U.read(ID2)
ok(rc == 0 and SEEN and SEEN[0][0] == ["app.reaper", "preview", ID2] and SEEN[0][1] == "rendering" and SEEN[0][2] is True,
   f"waiting -> rendering (low priority) -> app.reaper preview {ID2}: {SEEN}")
ok(q7["anim_reel"]["state"] == "done" and q7["anim_reel"].get("pid") is None and q7["anim_reel"].get("tries") == 0, f"-> done: {q7['anim_reel']}")
ok(open(U.path(ID2, "poster.jpg"), "rb").read() == open(U.path(ID2, "research", "collage.jpg"), "rb").read(), "the collage is put back over poster.jpg")
ok(not os.path.exists(os.path.join(TMP, "ab", ".reel.lock")), "the job released .reel.lock")
ok([b for b in AB.styles() if b["id"] == ID2][0]["preview_url"].startswith(f"/user_styles/{ID2}/preview.mp4"), "styles(): its preview_url now")


def fail_run(cmd, low=None, **kw):
    kw["stdout"].write("zz rendering ...\nzz: the render failed at frame 12\n")
    return 1


procprio.run = fail_run
AB._set_reel(ID2, state="waiting", t=time.time(), tries=0)
quiet(AB.run_reel)
q7 = U.read(ID2)
ok(q7["anim_reel"]["state"] == "error" and q7["anim_reel"]["detail"] == "zz: the render failed at frame 12",
   f"a failed render -> error + the log's last line: {q7['anim_reel']}")
ok(any("preview reel could not be made" in x for x in AB.check(ID2)), "check names the failed reel")
procprio.run = fake_run
dead = subprocess.Popen([sys.executable, "-c", "pass"])
dead.wait()
AB._set_reel(ID2, state="rendering", pid=dead.pid, t=time.time(), tries=1)
SPAWNS.clear()
AB._SPAWNED[0] = 0
ok([b for b in AB.styles() if b["id"] == ID2][0]["reel"] == "waiting", "a 'rendering' whose job is gone shows as waiting")
n7 = AB.reel_requeue()
ok(n7 >= 1 and len(SPAWNS) == 1, f"reel_requeue(): a 'rendering' with a dead pid -> the job is started ({n7} waiting, {len(SPAWNS)} spawn)")
SPAWNS.clear()
AB._SPAWNED[0] = 0
sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
w(os.path.join(TMP, "ab", ".reel.lock"), {"pid": sleeper.pid, "started": time.time()})
ok(AB.reel_requeue() == 0 and not SPAWNS, "a live reel job (its lock) -> no second job")
SEEN.clear()
rc, out7 = quiet(AB.run_reel)
ok(rc == 0 and not SEEN and "another preview reel job runs" in out7, "a second reel job exits at once on the live lock")
# review ab-locks-pid-reuse: the lock's pid now belongs to a process that started AFTER the lock was written (a reboot gave the old
# job's pid to another program) - no holder: the queue moves on (before, the style waited for its reel forever)
w(os.path.join(TMP, "ab", ".reel.lock"), {"pid": sleeper.pid, "started": time.time() - 3600})
ok(AB._holder(os.path.join(TMP, "ab", ".reel.lock")) is None and AB.reel_requeue() >= 1 and len(SPAWNS) == 1,
   "a reel lock whose pid a NEWER process got is no holder: reel_requeue() starts the job")
SPAWNS.clear()
AB._SPAWNED[0] = 0
AB._set_reel(ID2, state="rendering", pid=sleeper.pid, started=time.time() - 3600, t=time.time(), tries=1)
ok(AB._needs_reel(U.read(ID2)) and [b for b in AB.styles() if b["id"] == ID2][0]["reel"] == "waiting",
   "  a 'rendering' whose pid a newer process got: waiting again (it is made again)")
AB._set_reel(ID2, state="rendering", pid=sleeper.pid, started=time.time(), t=time.time(), tries=1)
ok(not AB._needs_reel(U.read(ID2)), "  a 'rendering' by the live job itself (it started before) stays rendering")
w(os.path.join(TMP, "ab", ".save.lock"), {"pid": sleeper.pid, "started": time.time() - 3600})
lk = AB._pidlock(os.path.join(TMP, "ab", ".save.lock"))
ok(lk and jread(os.path.join(TMP, "ab", ".save.lock"))["pid"] == os.getpid(), "  .save.lock of a reused pid is taken over (Save never 'busy' forever)")
AB._unlock(lk)
AB._set_reel(ID2, state="rendering", pid=dead.pid, t=time.time(), tries=1)        # (back to the dead job's "rendering" for below)
SPAWNS.clear()
AB._SPAWNED[0] = 0
w(os.path.join(TMP, "ab", ".reel.lock"), {"pid": sleeper.pid, "started": time.time()})
sleeper.kill()
sleeper.wait()
os.remove(os.path.join(TMP, "ab", ".reel.lock"))
quiet(AB.run_reel)
ok(U.read(ID2)["anim_reel"]["state"] == "done", "the job takes over a 'rendering' left by a dead job")
AB._set_reel(ID2, state="waiting", t=time.time(), tries=AB.REEL_TRIES)
SEEN.clear()
quiet(AB.run_reel)
ok(U.read(ID2)["anim_reel"]["state"] == "error" and not SEEN, "after 3 tries it waits for 'Make it again' (no crash loop)")
SPAWNS.clear()
AB._SPAWNED[0] = 0
rq = AB.reel_queue(ID2)
ok(rq == {"ok": True, "id": ID2, "reel": "waiting"} and U.read(ID2)["anim_reel"]["tries"] == 0 and SPAWNS, "reel_queue(): Make it again")
ok(AB.reel_queue("zz_abtest_m").get("code") == "not_builder" and AB.reel_queue("ab_zz_no").get("code") == "not_found", "reel_queue codes")
procprio.run = _real_run

# ================================================================================================ (8) the guards
print("(8) the three guards")
for cmd in ("show", "done", "start", "study"):
    try:
        quiet(RP.main, [cmd, ID2])
        ok(False, f"app.reaper {cmd} exits for a builder style")
    except SystemExit as e:
        ok("Animation Builder style" in str(e) and f"python -m studio.animbuilder edit {ID2}" in str(e), f"app.reaper {cmd} -> the pointer")
_prev = RP.preview
CALLED = []
RP.preview = lambda r: CALLED.append(r["id"])
quiet(RP.main, ["preview", ID2])
RP.preview = _prev
ok(CALLED == [ID2], "app.reaper preview passes the guard (the reel job's path)")
_, outc = quiet(RP.main, ["check", ID2])
ok("precision protocol: not needed (an Animation Builder style)" in outc, f"app.reaper check: {outc.strip()[:120]}")
try:
    quiet(RP.main, ["show", "zz_abtest_m"])
    ok(True, "app.reaper show of a normal member style still works")
except SystemExit as e:
    ok(False, f"app.reaper show of a normal member style still works ({e})")
from flask import Flask                                # noqa: E402
from app import addons_api as AA                       # noqa: E402
from studio import addons as ADD, scripter as SC       # noqa: E402
_mk, _cats = ADD.market, SC.catalogs
ADD.market, SC.catalogs = (lambda: []), (lambda: [])
fa = Flask("abtest")
fa.register_blueprint(AA.bp)
got = fa.test_client().get("/api/addons").get_json()
ADD.market, SC.catalogs = _mk, _cats
mine = [s["id"] for s in got["mine"]["styles"]]
ok("zz_abtest_m" in mine and not [x for x in mine if x.startswith("ab_")], f"the add-ons overview's mine.styles lacks the builder styles: {mine}")
try:
    ADD.export_style(ID2)
    ok(False, "addons.export_style refuses a builder style")
except SystemExit as e:
    ok("Animation Builder" in str(e) and not glob.glob(os.path.join(ADD.OUT, ID2 + "-*")), f"addons.export_style raises SystemExit: {e}")

# ================================================================================================ (9) live / presets / styles / get_style / console
print("(9) live, presets, styles, get_style, the console")
lv, _ = quiet(AB.live, {"keys": [KEY_FT, KEY_GC, KEY_ML, KEY_IC], "colors": {"preset": "gta6"}, "keep": [KEY_ML]})
ok(lv.get("ok") and re.fullmatch(r"[0-9a-f]{12}", lv.get("id") or "") and lv["url"] == f"/api/animbuilder/live/{lv['id']}/index.html",
   f"live(): an id + its url: {json.dumps(lv)[:160]}")
ok(len(lv["slots"]) == 4 and all({"key", "name", "t0", "dur"} <= set(s) for s in lv["slots"]) and not lv["failed"], f"a slot per pick, none failed: {lv['failed']}")
page = open(os.path.join(TMP, "ab", "live", lv["id"], "index.html"), encoding="utf-8").read()
ok('src="vendor/hfrt.js"' in page and "cdn.jsdelivr" not in page and os.path.isfile(os.path.join(TMP, "ab", "live", lv["id"], "play.html")),
   "its page uses the vendor runtime (no CDN) + play.html beside it")
lv2, _ = quiet(AB.live, {"keys": [KEY_FT, GONE["key"]], "colors": {}})
ok(lv2.get("ok") and [f["key"] for f in lv2["failed"]] == [GONE["key"]], f"a gone source comes back in failed: {lv2.get('failed')}")
ok(quiet(AB.live, {"keys": []})[0].get("code") == "none_ticked" and quiet(AB.live, {"keys": ["x:y_z"], "colors": {}})[0].get("code") == "bad_key"
   and quiet(AB.live, {"keys": [KEY_FT], "colors": {"preset": "custom", "accent": "nope"}})[0].get("code") == "bad_color", "live codes")
pr = {p["id"]: p for p in AB.presets()}
ok({"original", "gta6", "neon", "gold", "red", "teal", "custom"} <= set(pr) and pr["gta6"]["accent"] == "#FF4D6D" and pr["gta6"].get("fonts") == "gta6",
   "presets(): the fixed presets")
ok(pr.get("like:flighttest", {}).get("accent") == "#E6D82E" and pr["like:flighttest"].get("style") == "Flight Test"
   and pr.get("like:zz_abtest_m", {}).get("user") is True, "presets(): like:<style> from the index palettes (user flag)")
rl, _ = quiet(AB.save, {"name": "ZZ Abtest Like", "keys": [KEY_GC], "colors": {"preset": "like:flighttest"}})
ok(rl.get("ok") and U.read(rl["id"])["anim_builder"]["colors"]["accent"] == "#E6D82E", "a like:<style> preset saves that style's colours")
ro, _ = quiet(AB.save, {"name": "ZZ Abtest Own", "keys": [KEY_GC]})
co = U.read(ro["id"])["anim_builder"]["colors"]
ok(ro.get("ok") and co["preset"] == "original" and co["accent"] == "#FF7A45" and not co["dark"],
   f"'Their own colours': the dominant source's accent, nothing mapped: {co}")
B = {b["id"]: b for b in AB.styles()}
b2 = B.get(ID2) or {}
ok(set(b2) >= {"id", "name", "n", "status", "reel", "detail", "gone", "poster_url", "preview_url", "colors", "updated"} and b2["n"] == 5
   and b2["colors"].get("accent") == "#FF4D6D", f"styles(): the B shape: {json.dumps(b2)[:200]}")
ok(list(B)[0] == ro["id"], "styles(): newest first")
g = AB.get_style(ID2)
ok(g and g["recipe"]["picks"] and g["keys"][0] == KEY_FT and g["reel"] in ("waiting", "done", "rendering", "error") and g["poster_url"],
   "get_style(): the recipe + keys for Edit")
ok(AB.get_style("zz_abtest_m") is None and AB.get_style("../x") is None, "get_style(): None for a non-builder style / a bad id")
for argv, want in ((["styles"], ID2), (["show", ID2], "an Animation Builder style"), (["check", ID2], ""), (["presets"], "gta6"),
                   (["show", KEY_FT], "flighttest:ft_bignum"), (["list", "--all"], KEY_GC)):
    rc, out = quiet(AB.main, argv)
    ok(want in out, f"python -m studio.animbuilder {' '.join(argv)}: {out.strip().splitlines()[0][:110] if out.strip() else '(nothing)'}")
rc, out = quiet(AB.main, ["save", "ZZ Abtest Cli", KEY_FT, KEY_GC, "--preset", "neon", "--keep", KEY_GC])
cl = [x for x in AB.styles() if x["name"] == "ZZ Abtest Cli"]
ok(rc == 0 and cl and U.read(cl[0]["id"])["anim_builder"]["colors"]["preset"] == "neon"
   and [p["keep"] for p in U.read(cl[0]["id"])["anim_builder"]["picks"]] == [False, True], f"console save: {out.strip()[:120]}")
rc, out = quiet(AB.main, ["edit", cl[0]["id"], "--drop", KEY_GC, "--add", KEY_ML, "--accent", "#FF2D55"])
rcl = U.read(cl[0]["id"])["anim_builder"]
ok(rc == 0 and [p["key"] for p in rcl["picks"]] == [KEY_FT, KEY_ML] and rcl["colors"]["accent"] == "#FF2D55" and rcl["retired"],
   f"console edit --drop / --add / --accent: {out.strip()[:120]}")
rc, out = quiet(AB.main, ["save", KEY_FT])
ok(rc == 1 and "the name first" in out, "console save without a name says so")
rc, out = quiet(AB.main, ["live", KEY_FT, "--preset", "gta6"])
ok(rc == 0 and re.search(r"http://localhost:8765/api/animbuilder/live/[0-9a-f]{12}/play\.html", out), f"console live: {out.strip()[:100]}")
AI.set_draft({"keys": [KEY_FT, KEY_ML], "name": "ZZ Abtest Draft", "colors": {"preset": "red"}, "labels": {KEY_FT: "ZZ huge"}})
rc, out = quiet(AB.main, ["save", "--from-draft"])
dr = [x for x in AB.styles() if x["name"] == "ZZ Abtest Draft"]
ok(rc == 0 and dr and U.read(dr[0]["id"])["anim_builder"]["picks"][0]["label"] == "ZZ huge", f"console save --from-draft: {out.strip()[:100]}")
ok("__next" not in "".join(RT._SPECS) and not glob.glob(os.path.join(U.DIR, "*", "theme.next.py")), "no draft registry entry / theme.next.py left anywhere")

# ================================================================================================ the end
AFTER = snap() if os.path.isdir(REAL_US) else set()
ok(AFTER == BEFORE, "the real user_styles listing is unchanged" + ("" if AFTER == BEFORE else f" - new {sorted(AFTER - BEFORE)[:5]} gone {sorted(BEFORE - AFTER)[:5]}"))
AB._spawn_reel = _real_spawn
shutil.rmtree(TMP, ignore_errors=True)
if FAILS:
    print("\nFAILED:\n  " + "\n  ".join(FAILS))
print(f"\n{'ALL OK' if not N['bad'] else 'FAILED'} ({N['ok']} checks" + (f", {N['bad']} failed)" if N["bad"] else ")"))
sys.exit(1 if N["bad"] else 0)
