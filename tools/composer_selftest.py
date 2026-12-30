"""The composer (Reaper Intelligence 2b, studio/composer.py) - selftest. No network (socket connect patched to raise), no render (the
reel job is stubbed), no member data: every file goes to a temp folder (YTA_ANIMBUILDER_DIR / _PROJ / _PUBLIC, YTA_USER_STYLES,
YTA_NICHESTUDY_DIR, YTA_TASTE_DIR, YTA_AUTOPILOT_DIR; the modules' projects folder pointed there too); every video, study, channel
and title in the fixtures is MADE UP (zz_* / "ZZ ..."); the shipped catalog styles' functions are only read. The real user_styles
listing and the real niche index are compared before / after.

  .venv\\Scripts\\python.exe tools\\composer_selftest.py        -> "ALL OK (N checks)" as the last line   (CP_STOP=1: stop at the first)

  (1) the flag off: every verb refuses, ensure / compose change nothing, nothing written
  (2) guard: not a catalog style, a desk, commentary, a GTA 6 video outside the packs, rules "no animations", no niche, a drawn niche
  (3) needs (a voice-over's sentences + a pasted script's quotes), weights, expected counts; counts follow the script
  (4) weights follow the study (maps on 16 of 24 place spans vs 2 of 24)
  (5) picks: the same on every run, every needed kind covered, 8-14, the full-screen share, never a hidden / never-line / console-only
      / builder / locked key, a GTA niche = the GTA packs, no pick for a kind the script never says, the scenes' kinds when unlocked
  (6) originality: the label, the studied titles / channels outside the markers, a pick named after a studied channel, colours
  (7) saving: a new style + COMPOSE.md + the index + the switch; the same niche again = the same id, version + 1, add-only; a no-op
      skipped; in use = add-only with its counts kept; a counts-only Edit keeps its reel; busy / bad_key / hidden
  (8) the switch: options.niche, niche_of, apply_to, ensure (never writes job.json), a Resume, skip
  (9) the pace words; (10) the graphics quota: measured with a study, catalog without; (11) the planner header; (12) the CLI
"""
import contextlib, io, json, os, shutil, socket, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="composertest_")
PROJ = os.path.join(TMP, "projects")
for k, v in {"YTA_ANIMBUILDER_DIR": os.path.join(TMP, "ab"), "YTA_ANIMBUILDER_PROJ": PROJ,
             "YTA_ANIMBUILDER_PUBLIC": os.path.join(TMP, "public.json"), "YTA_AUTOPILOT_DIR": os.path.join(TMP, "autopilot"),
             "YTA_USER_STYLES": os.path.join(TMP, "user_styles"), "YTA_NICHESTUDY_DIR": os.path.join(TMP, "ns"),
             "YTA_TASTE_DIR": os.path.join(TMP, "taste"), "YTA_NO_AUTOPILOT": "1", "PYTHONDONTWRITEBYTECODE": "1",
             "YTA_REAPER_STYLE": "1"}.items():
    os.environ[k] = v
for k in ("YTA_REAPER_SCENES_UNLOCK", "YTA_REAPER_SCENES_STYLES", "YTA_AB_NOSCOPE", "YTA_TASTE"):
    os.environ.pop(k, None)
for d in ("ab", "projects", "autopilot", "user_styles", "ns", "taste"):
    os.makedirs(os.path.join(TMP, d), exist_ok=True)
REAL_US, REAL_NS = os.path.join(ROOT, "user_styles"), os.path.join(ROOT, "library", "nichestudy", "index.json")


def snap():
    out = set()
    for d, ds, fs in os.walk(REAL_US):
        for x in ds + fs:
            out.add(os.path.relpath(os.path.join(d, x), REAL_US))
    return out


BEFORE = snap() if os.path.isdir(REAL_US) else set()
NS_BEFORE = open(REAL_NS, "rb").read() if os.path.isfile(REAL_NS) else None


def _no_net(*a, **k):
    raise OSError("composer selftest: no network")


socket.socket.connect = _no_net
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net

N = {"ok": 0, "bad": 0}
FAILS = []
STOP = os.environ.get("CP_STOP") == "1"


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    if not cond:
        FAILS.append(what)
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond and STOP:
        raise SystemExit(f"FAILED: {what}")


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def w(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(obj if isinstance(obj, str) else json.dumps(obj, indent=1))


def jread(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


with contextlib.redirect_stdout(io.StringIO()):
    from studio import motion as M, styles as S                            # noqa: E402
from studio import animbuilder as AB, animindex as AI, animtext as AT, animkinds as K   # noqa: E402
from studio import composer as C, nichestudy as NS, taste as T, smartlib as SL           # noqa: E402
from studio import user_styles as U, linekinds as LK                                    # noqa: E402

C.PROJ = NS.PROJ = T.PROJ = PROJ                     # (the modules' projects folder: the temp one)
NS._sections = lambda: SECTIONS                       # (My feeds: made-up sections only)
SECTIONS = []
print(f"temp folder {TMP}")
from studio import scenes as SCN_REL                   # noqa: E402 - (RI3 release 2026-11-25: the beats ship ON; the checks below
SHIPPED_BEATS = (SCN_REL.LIST_ON, SCN_REL.TIMELINE_ON, SCN_REL.VERSUS_ON, SCN_REL.EXPLAIN_ON)   # were written with them off:
SCN_REL.LIST_ON = SCN_REL.TIMELINE_ON = SCN_REL.VERSUS_ON = SCN_REL.EXPLAIN_ON = False         # forced off here - a tester's
ENV_REL = {k: os.environ.pop(k, None) for k in ("YTA_REAPER_LIST", "YTA_REAPER_TIMELINE", "YTA_REAPER_VERSUS", "YTA_REAPER_EXPLAIN")}
#                                                        switches too; one compose as shipped after (6), back as shipped at the end
ok(os.path.normcase(U.DIR) == os.path.normcase(os.path.join(TMP, "user_styles")) and os.path.normcase(AB.DIR) == os.path.normcase(
    os.path.join(TMP, "ab")) and os.path.normcase(NS._dir()) == os.path.normcase(os.path.join(TMP, "ns")), "every folder is the temp one")

st_dir = os.path.join(TMP, "ab", "stock")              # the sample footage for the builder's draft check (quick ffmpeg clips)
os.makedirs(st_dir, exist_ok=True)
for n, c in (("clip_a", "0x1d3557"), ("clip_b", "0x3a2a1c")):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={c}:s=1920x1080:d=8:r=30", "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", "-g", "30", os.path.join(st_dir, n + ".mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", os.path.join(st_dir, n + ".mp4"), "-frames:v", "1",
                    os.path.join(st_dir, n.replace("clip", "still") + ".jpg")], check=True)


def rec(style, fn, **extra):
    """an index record (animindex's A shape) of a real catalog function"""
    f = getattr(M, fn)
    ent = AB._style_entry(style)
    theme = (ent or {}).get("theme") or style
    A = {"key": f"{style}:{fn}", "fn": fn, "style": style, "style_name": (ent or {}).get("name") or style, "mod": K.mod_of(f),
         "bundle": K.bundle(theme, f), "inline": K.inline(theme, f), "src": "catalog", "from": [], "name": K.name(f, style),
         "desc": K.desc(f), "kind": K.kind(f), "layout": K.layout(f), "tags": list(K.tags(f) or []), "params": K.params(f),
         "pics": False, "keep_name": fn in K.KEEP_NAME, "wraps": None, "uses": 0, "videos": {}, "variants": {}, "examples": [],
         "win": None, "sample": None, "args": None, "ok": True, "why": None}
    A.update(extra)
    return A


FIX = [("flighttest", "ft_bignum"), ("flighttest", "ft_quote"), ("flighttest", "ft_timeline"), ("flighttest", "ft_chapter"),
       ("flighttest", "ft_kicker"), ("flighttest", "ft_credit"), ("flighttest", "ft_map"), ("flighttest", "ft_paper"),
       ("flighttest", "ft_punch"), ("documentary", "callout_label"), ("documentary", "name_lower"), ("documentary", "quote_type"),
       ("carinvest", "spec_tag"), ("carinvest", "price_type"), ("carinvest", "compare_bars"), ("carinvest", "split_compare"),
       ("deep_wild", "deep_wild_globe"), ("deep_wild", "deep_wild_versus"), ("gta_doc", "gta_doc_bars"),
       ("gta_countdown", "gta_countdown_count"), ("documentary", "serif_title"), ("documentary", "top_tag")]   # (+ 2 on-footage
#                                                                     fillers: the scenes draw numbers + quotes, fewer shipped picks)
ANIMS = [rec(s, f) for s, f in FIX]
ANIMS.append(rec("flighttest", "ft_note", name="ZZ Famous Channel note"))          # (a pick named after a studied channel)
for A in ANIMS:
    if A["key"] == "gta_doc:gta_doc_bars" or A["key"] == "gta_countdown:gta_countdown_count":
        A["src"] = "pack"
HIDDEN, NEVER, PICS, ABK = "documentary:name_lower", "ft_punch", "flighttest:ft_map", "ab_zz_old:ft_bignum"
PICS_A = dict(rec("flighttest", "ft_map"), key="zz_pics:ft_map", style="zz_pics", pics=True)
AB_A = dict(rec("flighttest", "ft_bignum"), key=ABK, style="ab_zz_old")
INDEX = {"v": 1, "probe_v": 1, "built": time.time(), "fingerprint": "zz", "parts": {}, "progress": {"running": False},
         "animations": {A["key"]: A for A in ANIMS + [PICS_A, AB_A]}, "videos": {},
         "styles": {"flighttest": {"name": "Flight Test", "src": "catalog", "user": False,
                                   "palette": {"accent": "#E6D82E", "accent2": None, "light": "#FFFFFF", "dark": "#0B0F14"}},
                    "documentary": {"name": "Documentary", "src": "catalog", "user": False,
                                    "palette": {"accent": "#E9B44C", "accent2": "#6B2BD9", "light": "#FFFFFF", "dark": "#000000"}}}}
w(os.path.join(TMP, "ab", "index.json"), INDEX)
ok(AI.entry("flighttest:ft_bignum") is not None, "the index fixture reads back")

SPAWNS = []
AB._spawn_reel = lambda: SPAWNS.append(time.time()) or True      # (the reel job is never started for real here)
C._gpu = lambda: False                                            # (this PC's card: none - the hours words)


def study(**o):
    """a made-up niche study (2a's shape)"""
    s = {"v": 1, "id": NS.ns_id("niche:zz yachts"), "key": "niche:zz yachts", "label": "zz yachts", "made": time.time(), "effort": "full",
         "source": "my_feeds", "from": "your My feeds",
         "videos": [{"n": 1, "id": "zzvid00001", "title": "ZZ Secret Title One", "channel": "ZZ Famous Channel", "x": 9.1, "dur": 900},
                    {"n": 2, "id": "zzvid00002", "title": "ZZ Secret Title Two", "channel": "ZZ Other Creator", "x": 5.0, "dur": 800}],
         "measured": {"videos": 2, "channels": 2, "seconds": 600, "device": "cpu"},
         "pace": {"shot_median": 3.6, "shot_p25": 2.8, "shot_p75": 4.8, "opening_shot_median": 3.0},
         "graphics": {"share": 0.2, "full_per_min": 2.0, "over_per_min": 3.0, "hold_median": 4.0, "opening_per_min": 4.0},
         "kinds": {"maps": {"per_min": 0.8, "n": 8, "labels": {"route map": 8}}, "numbers": {"per_min": 0.5, "n": 5,
                                                                                            "labels": {"big number": 5}},
                   "titles": {"per_min": 0.6, "n": 6, "labels": {"text on black": 6}}, "callouts": {"per_min": 0.3, "n": 3,
                                                                                                "labels": {"diagram": 3}}},
         "lines": {"numbers": {"lines": 20, "with": 8, "kinds": {"numbers": 6, "labels": 2}},
                   "places": {"lines": 24, "with": 16, "kinds": {"maps": 16}}, "dates": {"lines": 6, "with": 2, "kinds": {"titles": 2}},
                   "quotes": {"lines": 4, "with": 2, "kinds": {"quotes": 2}}, "comparisons": {"lines": 4, "with": 1, "kinds": {}},
                   "documents": {"lines": 0, "with": 0, "kinds": {}}, "lists": {"lines": 0, "with": 0, "kinds": {}},
                   "none": {"lines": 100, "with": 10, "kinds": {"titles": 6, "callouts": 4}}, "unit": "span", "span_s": 3.0},
         "transitions": {"cut": 80, "dissolve": 20, "dip": 0, "shots": 100}, "camera": {"motion_median": 10},
         "look": {"verdict": "footage", "card_bg": [], "card_bg_channels": 0, "shared": [], "accent": []}, "missing": [], "warnings": []}
    for k, v in o.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict):
            s[k] = dict(s[k], **v)
        else:
            s[k] = v
    return s


SENT = {"numbers": "The yacht costs 3 million dollars.", "places": "She sailed from Lisbon to Miami in Florida.",
        "dates": "In 1998 the yard closed for good.", "comparisons": "The new hull is bigger than the old hull.",
        "documents": "The report from the coast guard was clear.", "none": "Nobody saw it coming that night."}


def make(slug, mix, style="documentary", minutes=None, **opts):
    """projects/<slug>: job.json + words.json from {line kind: n sentences}"""
    words, t = [], 0.0
    for kind, n in mix.items():
        for _ in range(n):
            for x in SENT[kind].split():
                words.append({"w": x, "s": round(t, 2), "e": round(t + 0.3, 2)})
                t += 0.35
    if minutes:                                          # (the voice-over's length, as transcribe writes it)
        words[-1]["e"] = minutes * 60.0
    j = {"slug": slug, "title": f"ZZ video {slug}", "status": "pending", "options": dict({"style": style}, **opts)}
    w(os.path.join(PROJ, slug, "job.json"), j)
    w(os.path.join(PROJ, slug, "words.json"), {"words": words})
    return j


# ======================================================================= (1) the flag off
print("\n(1) the flag off")
make("zz_off", {"numbers": 3, "places": 2, "none": 4})
os.environ["YTA_REAPER_STYLE"] = "0"
for cmd in (["plan", "zz_off"], ["build", "zz_off"], ["ensure", "zz_off"], ["show", "ab_zz"], ["skip", "zz_off"]):
    r, out = quiet(C.main, cmd)
    ok(r == 1 and "off on this PC" in out, f"off: `{' '.join(cmd)}` refuses")
ok(C.ensure("zz_off", dict(jread(os.path.join(PROJ, "zz_off", "job.json")), options={"style": "documentary", "compose": True})) is None,
   "off: ensure changes nothing")
ok(C.compose("zz_off").get("code") == "off", "off: compose says so")
ok(not [d for d in os.listdir(U.DIR) if d.startswith("ab_")] and not os.path.isfile(os.path.join(TMP, "ns", "index.json")),
   "off: no style, no index written")
os.environ["YTA_REAPER_STYLE"] = "1"

# ======================================================================= (2) guard
print("\n(2) guard")
S1 = study()
j = make("zz_g1", {"numbers": 3, "none": 2})
ok(C.guard("zz_g1", j, study=S1) is None, "a catalog style with a study: it may compose")
for sty, why in (("ab_zz_mine", "a builder style"), ("stickman_zz", "a stickman look"), ("zz_nope", "an unknown style")):
    ok((C.guard("zz_g1", dict(j, options={"style": sty}), study=S1) or {}).get("code") == "not_catalog", f"guard: {why} -> not_catalog")
ok((C.guard("zz_g1", dict(j, kind="podcast"), study=S1) or {}).get("code") == "desk", "guard: a podcast request -> desk")
from studio import commentary as CM, gta6 as G6       # noqa: E402
_dec, _isr = CM.decided, G6.is_request
CM.decided = lambda slug=None, plan=None: (True, "zz")
ok((C.guard("zz_g1", j, study=S1) or {}).get("code") == "commentary", "guard: a commentary video -> commentary")
CM.decided = _dec
G6.is_request = lambda slug, title="", text="": True
ok((C.guard("zz_g1", j, study=S1) or {}).get("code") == "gta", "guard: a GTA 6 video in Documentary -> gta")
ok(C.guard("zz_g1", dict(j, options={"style": "gta_doc"}), study=S1) is None, "guard: a GTA 6 video in a GTA pack may compose")
G6.is_request = _isr
w(os.path.join(PROJ, "zz_g1", "rules.txt"), "No animations please, only footage.")
ok((C.guard("zz_g1", j, study=S1) or {}).get("code") == "no_animations", "guard: rules 'no animations' -> no_animations")
os.remove(os.path.join(PROJ, "zz_g1", "rules.txt"))
ok((C.guard("zz_g1", j, study=None) or {}).get("code") == "no_niche", "guard: no niche named, no study -> no_niche (named from the script)")
ok(C.guard("zz_g1", dict(j, options={"style": "documentary", "niche": "zz yachts"}), study=None) is None,
   "guard: a niche named, no study: it may compose (paced like the home style)")
ok((C.guard("zz_g1", j, study=study(look={"verdict": "drawn"})) or {}).get("code") == "drawn", "guard: a drawn niche -> drawn")
nsx = NS.ns_id("niche:zz started here")
w(os.path.join(U.DIR, nsx, "request.json"), {"id": nsx, "status": "study", "niche_study": {"slug": "zz_g1", "started": time.time(),
                                                                                         "state": "running", "key": "niche:zz started here"}})
ok(C.guard("zz_g1", j, study=None) is None, "guard: a study this video started counts as its niche (never a 2nd niche question)")
shutil.rmtree(os.path.join(U.DIR, nsx), ignore_errors=True)
G6.is_request = lambda slug, title="", text="": True
ok("keeps its style - no Reaper style" in ((C.guard("zz_g1", j, study=S1) or {}).get("line") or ""), "guard: the GTA line advises no pack")
G6.is_request = _isr
r, out = quiet(C.main, ["plan", "zz_g1"])
ok(r == 2 and "no niche known: name it yourself from the script" in out and "never a question" in out
   and 'composer build zz_g1 --niche "<those words>"' in out,
   f"plan with no niche: exit 2 + Claude names the niche from the script, never a question ({out.strip()[-120:]!r})")

# ======================================================================= (3) needs, weights, counts
print("\n(3) needs, weights, counts")
j = make("zz_n1", {"numbers": 4, "places": 2, "dates": 1, "comparisons": 1, "none": 3}, script='He said "we will never sink."')
nd = C.needs("zz_n1", j)
ok(nd["lines"]["numbers"] == 4 and nd["lines"]["places"] == 2 and nd["lines"]["dates"] == 1 and nd["lines"]["comparisons"] == 1,
   f"needs: the voice-over's line kinds ({nd['lines']})")
ok(nd["lines"]["quotes"] == 1 and nd["from"] == "voice", "needs: + the pasted script's quote")
ok(nd["sentences"] == 11 and nd["minutes"] > 0, f"needs: {nd['sentences']} sentences, {nd['minutes']} min")
j2 = dict(j, options={"style": "documentary", "script": "The yacht costs 3 million dollars. " * 30})
os.remove(os.path.join(PROJ, "zz_n1", "words.json"))
nd2 = C.needs("zz_n1", j2)
ok(nd2["from"] == "script" and nd2["lines"]["numbers"] == 30 and abs(nd2["minutes"] - round(180 / C.WPM, 2)) < 0.02,
   "needs: no voice-over yet - the pasted script, minutes at 150 words a minute")
wt = C.weights(nd, S1)
ok(abs(wt["numbers"] - 4 * 9 / 22) < 1e-3 and abs(wt["places"] - 2 * 17 / 26) < 1e-3, "weights: lines x (with + 1) / (lines + 2)")
wt0 = C.weights(nd, None)
ok(wt0["numbers"] == 2.0 and wt0["places"] == 1.0 and abs(wt0["quotes"] - 0.3) < 1e-9, "weights with no study: 0.5 / 0.3")
nd15 = dict(nd, minutes=15.0, lines=dict(nd["lines"], places=2))
E = C.expected(nd15, S1)
niche_maps = 0.8 * 15
ok(niche_maps >= 12 and E["places"] <= 2, f"counts follow the script: 2 place lines never get the niche's {niche_maps:g} maps "
   f"(expected {E['places']})")

# ======================================================================= (4) weights follow the study
print("\n(4) weights follow the study")
make("zz_w1", {"numbers": 6, "places": 8, "dates": 2, "none": 20}, minutes=10, niche="zz yachts")
SA = study(lines={"places": {"lines": 24, "with": 16, "kinds": {"maps": 16}}})
SB = study(lines={"places": {"lines": 24, "with": 2, "kinds": {"maps": 2}}})
ca, _ = quiet(C.compose, "zz_w1", study=SA)
cb, _ = quiet(C.compose, "zz_w1", study=SB)
pa = next((i for i, p in enumerate(ca["picks"]) if p["line_kind"] == "places"), 99)
pb = next((i for i, p in enumerate(cb["picks"]) if p["line_kind"] == "places"), 99)
ok(ca["weights"]["places"] > cb["weights"]["places"] and ca["expected"]["places"] > cb["expected"]["places"],
   "maps on 16 of 24 place spans weigh more than 2 of 24")
ok(pa <= pb, f"... and its map pick ranks no lower ({pa} vs {pb}; the numbers pick is a scene kind now)")

# ======================================================================= (5) picks
print("\n(5) picks")
w(os.path.join(TMP, "ab", "mine.json"), {"added": {}, "hidden": {HIDDEN: time.time()}})
w(os.path.join(TMP, "taste", "taste.json"), {"v": 1, "items": [
    {"id": "zzt1", "text": f"never use {NEVER}", "area": "graphics", "never": NEVER, "niche": "*", "made": time.time()},
    {"id": "zzt2", "text": "I like the price type counters", "area": "graphics", "niche": "*", "made": time.time()}]})
make("zz_p1", {"numbers": 12, "places": 6, "dates": 3, "comparisons": 2, "none": 30}, minutes=12, niche="zz yachts")
c1, _ = quiet(C.compose, "zz_p1", study=S1)
c2, _ = quiet(C.compose, "zz_p1", study=S1)
keys = [p["key"] for p in c1["picks"]]
ok(c1["ok"] and keys == [p["key"] for p in c2["picks"]], f"the same picks on every run ({len(keys)})")
ok(C.PICKS_MIN <= len(keys) <= C.PICKS_MAX, f"8-14 picks ({len(keys)})")
need = [k for k, e in c1["expected"].items() if e >= 0.5]
ok(all(any(p["line_kind"] == k for p in c1["picks"]) for k in need), f"every needed kind covered ({need})")
full = sum(1 for p in c1["picks"] if p["layout"] == "full")
share = 2.0 / 5.0 + 0.10
ok(full <= int(share * len(keys) + 1e-9), f"full-screen picks {full} of {len(keys)} <= the niche's share + 10 % ({share:.2f})")
ok(HIDDEN not in keys and all(p["fn"] != NEVER for p in c1["picks"]) and "zz_pics:ft_map" not in keys and ABK not in keys,
   "never a hidden / never-line / console-only / builder pick")
rk1 = C.ranker(C.pool(), S1, ["I like the price type counters"], ["zz", "yachts"])
rk0 = C.ranker(C.pool(), S1, [], ["zz", "yachts"])
s1_ = next((r for r in rk1("numbers", "numbers") if r[1] == "carinvest:price_type"), None)
s0_ = next((r for r in rk0("numbers", "numbers") if r[1] == "carinvest:price_type"), None)
ok(s1_ and s0_ and "your taste" in s1_[3] and s1_[0] > s0_[0], "a taste like ranks its animation up (x1.2)")
ok(not any(p["style"] in C.GTA_PACKS for p in c1["picks"]), "a niche that is not GTA: never a GTA pack")
ok(c1["rhythm"]["plan"].get("cut_mix") == {"cut": 0.8, "dissolve": 0.2}, "grammar: 20 % dissolves -> cut_mix (a Full study)")
ok(c1["rhythm"]["shot_len"] == "2.8-4.8" and c1["rhythm"]["gap_s"] == 12, "rhythm: the study's p25-p75 and 60 / 5 a minute")
from studio import reapkit as RK_REL                   # noqa: E402 - (2026-11-27, the kit's release: the whole Reaper kit ships
KIT_REL, KSW_REL = RK_REL.UNLOCKED, RK_REL._switch     #  UNLOCKED - the pool checks below were written with it locked: locked for
RK_REL.UNLOCKED, RK_REL._switch = False, (lambda name: False)   # them, a tester's switch too; then once as shipped)
POOL_REL = {"zz_kit:line_chart": dict(ANIMS[0], key="zz_kit:line_chart", fn="line_chart", style="zz_kit"),
            "zz_ok:ft_bignum": dict(ANIMS[0], key="zz_ok:ft_bignum", style="zz_ok"),
            "zz_x:reaper_scene": dict(ANIMS[0], key="zz_x:reaper_scene", fn="reaper_scene", style="zz_x")}
try:
    pl = C.pool(animations=POOL_REL)
finally:
    RK_REL.UNLOCKED, RK_REL._switch = KIT_REL, KSW_REL
ok([A["key"] for A in pl] == ["zz_ok:ft_bignum"], "the pool: never the locked Reaper Kit, never the scenes' interpreter")
ok(KIT_REL is True and [A["key"] for A in C.pool(animations=POOL_REL)] == ["zz_ok:ft_bignum"]
   and not set(C._locked_fns()) & set(RK_REL.DEVICES) and C._never_fns() == set(RK_REL.DEVICES) - set(RK_REL.FOLLOWERS),
   "(the kit's release, 2026-11-27) as shipped the whole Reaper kit is ON - none of its devices a locked function - and (its "
   "review) a layout device still never joins a composed pool, open or locked: it stands on its own style's stage")
ok("carinvest:split_compare" not in [A["key"] for A in C.pool()] and "flighttest:ft_bignum" in [A["key"] for A in C.pool()],
   "the pool: never a hand-only animation (pictures no planner gives - the builder's own test)")
w(os.path.join(U.DIR, "zz_famous_style", "channel.json"), {"channel": {"id": "UCzzfamous00000000000000", "name": "ZZ Famous Channel"}})
MY = {"zz_famous_style:zz_famous_style_quote": dict(ANIMS[1], key="zz_famous_style:zz_famous_style_quote", fn="zz_famous_style_quote",
                                                   style="zz_famous_style", style_name="ZZ Mine", name="Quote card", src="mystyle"),
      "zz_other:ft_bignum": dict(ANIMS[0], key="zz_other:ft_bignum", style="zz_other", src="mystyle"),
      "zz_named:ft_kicker": dict(ANIMS[4], key="zz_named:ft_kicker", style="zz_named", desc="a kicker as ZZ Famous Channel shows it")}
ok([A["key"] for A in C.pool(animations=MY, cids={"UCzzfamous00000000000000"})] == ["zz_named:ft_kicker", "zz_other:ft_bignum"],
   "the pool: never a member's style reaped from a studied channel (its channel id)")
ok([A["key"] for A in C.pool(animations=MY, bad={"zz famous channel"})] == ["zz_other:ft_bignum"],
   "the pool: never a record that names a studied channel, nor a style reaped from it (its channel's name - no channel id)")
ok(C._names_in(C._record_text({"sample": {"text": "Subscribe to" + chr(10) + "ZZ Famous Channel"}}), ["zz famous channel"]),
   "a name after an escaped newline in a sample text is still found")
ok(not C._names_in("carinvest spec tag", ["car"]) and C._names_in("the car show", ["car"]) and C._names_in("zz_famous_channel x",
   ["zz famous channel"]), "names match whole words only ('Car' is no carinvest)")
ok("flighttest:ft_note" not in [A["key"] for A in C.pool(bad=C._studied_names(S1))], "... (the catalog's too: ZZ Famous Channel note)")


def _fake(**attrs):
    def f(ctx, t0, dur):
        return None
    for k, v in attrs.items():
        setattr(f, k, v)
    return f


from studio import reapdesign as RD_REL                # noqa: E402 - (2026-11-27: the Designer ships UNLOCKED; the check below
P3_REL, SW_REL = RD_REL.UNLOCKED, RD_REL._switch       #  was written with it locked: locked for it - a tester's switch too)
RD_REL.UNLOCKED, RD_REL._switch = False, (lambda name: False)
RK_REL.UNLOCKED, RK_REL._switch = False, (lambda name: False)   # (2026-11-27, the kit's release: the whole kit locked for it too)
try:
    dz_rel = C._locked_src(_fake(_reap_designed="diagram"))
    lk_rel = (C._locked_src(_fake(_reap_kit="line_chart")), C._locked_src(_fake(_reap_kit="track_ring")))
finally:
    RD_REL.UNLOCKED, RD_REL._switch = P3_REL, SW_REL
    RK_REL.UNLOCKED, RK_REL._switch = KIT_REL, KSW_REL
ok(lk_rel == (True, False)
   and dz_rel and not C._locked_src(_fake()),
   "the pool: a locked Reaper Kit / Diagram Designer wrapper never joins (an unlocked follower does)")
ok(P3_REL is True and not C._locked_src(_fake(_reap_designed="diagram")),
   "(the Designer's release, 2026-11-27) as shipped the Diagram Designer is ON: a reaped style's designed wrapper is no locked one")
ok(C._never_composed(_fake(_reap_designed="diagram")) and C._never_composed(_fake(_reap_designed="stage"))
   and not C._never_composed(_fake(_reap_kit="track_ring")) and not C._never_composed(_fake()),
   "(the Designer's release review) ... and still never a composed pick, open or locked: a Diagram Designer / 3D grid stage "
   "wrapper's scene schema is far longer than a composed pick's one planner line - a follower's wrapper and a plain template join")
ok(KIT_REL is True and not C._locked_src(_fake(_reap_kit="line_chart")) and not C._locked_src(_fake(_reap_kit="gantt"))
   and C._never_composed(_fake(_reap_kit="line_chart")) and C._never_composed(_fake(_reap_kit="icon_tiles"))
   and not C._never_composed(_fake(_reap_kit="park")) and not C._never_composed(_fake(_reap_kit="track_spot")),
   "(the kit's release, 2026-11-27) as shipped the whole Reaper kit is ON: a reaped style's line chart / Gantt wrapper is no locked "
   "one - and (its review) a layout device's wrapper is still never a composed pick; a follower's or a park's joins as before")
c0, _ = quiet(C.compose, "zz_p1", study=None)
f0 = sum(1 for p in c0["picks"] if p["layout"] == "full")
ok(c0["ok"] and f0 <= int(0.4 * len(c0["picks"]) + 1e-9) and not c0["measured"].get("count"),
   f"no study: full-screen {f0} of {len(c0['picks'])} <= 40 %, no counts")
make("zz_p2", {"numbers": 8, "none": 10}, minutes=8, niche="zz yachts")
c3, _ = quiet(C.compose, "zz_p2", study=S1)
ok(not any(p["line_kind"] in ("places", "dates", "comparisons") for p in c3["picks"]), "no pick for a kind the script never says")
make("zz_gta", {"numbers": 6, "comparisons": 2, "none": 6}, style="gta_doc", minutes=6, niche="zz gta")
cg, _ = quiet(C.compose, "zz_gta", study=study(key="niche:zz gta", label="zz gta"))
ok(cg["ok"] and cg["picks"] and all(p["style"] in C.GTA_PACKS for p in cg["picks"]) and cg["colors"] == {"preset": "gta6"}
   and cg["fonts"] == "gta6", "a GTA niche: the GTA packs only + the gta6 colours")
from studio import scenes as SCN0                      # noqa: E402
cs, _ = quiet(C.compose, "zz_p1", study=S1)
sk = [p for p in cs["picks"] if p["line_kind"] in ("numbers", "quotes")]
ok(SCN0.UNLOCKED is True and cs["scenes"] == ["numbers", "quotes"] and sum(p["line_kind"] == "numbers" for p in sk) <= 1
   and sum(p["line_kind"] == "quotes" for p in sk) <= 1 and all(p["count"] == 0 and "fits better than a Reaper scene" in p["when"]
                                                                for p in sk),
   "scenes ON: numbers and quotes are the scenes' - one shipped pick each at most, never a quota count, 'only where it fits better'")
SCN0.UNLOCKED = False
cl_, _ = quiet(C.compose, "zz_p1", study=S1)
SCN0.UNLOCKED = True
ok(not cl_["scenes"] and sum(p["line_kind"] == "numbers" for p in cl_["picks"]) >= 2, "scenes locked again: numbers get their picks back")
from studio import plan_agents as PA0                  # noqa: E402
keep_r2e = (SCN0.LIST_ON, SCN0.TIMELINE_ON, SCN0.VERSUS_ON, SCN0.EXPLAIN_ON)
env_r2e = {k: os.environ.pop(k, None) for k in ("YTA_REAPER_LIST", "YTA_REAPER_TIMELINE", "YTA_REAPER_VERSUS", "YTA_REAPER_EXPLAIN")}
try:
    off_r2e = (C._scene_kinds(), PA0._scn_rule())
    SCN0.LIST_ON = SCN0.TIMELINE_ON = True
    on_r2e = (C._scene_kinds(), PA0._scn_rule())
    SCN0.VERSUS_ON = SCN0.EXPLAIN_ON = True
    all_r2e = (C._scene_kinds(), PA0._scn_rule())
finally:
    SCN0.LIST_ON, SCN0.TIMELINE_ON, SCN0.VERSUS_ON, SCN0.EXPLAIN_ON = keep_r2e
    for k_, v_ in env_r2e.items():
        if v_ is not None:
            os.environ[k_] = v_
ok(off_r2e == (("numbers", "quotes"), PA0.SCN_RULE) and on_r2e[0] == ("numbers", "quotes", "lists", "dates")
   and "[number] / [quote] / [list] / [timeline] before them" in on_r2e[1] and all_r2e[0] == on_r2e[0]
   and "[list] / [timeline] / [versus] / [explain] before them" in all_r2e[1],
   f"(RI3 R2e) the beats' flags off: the scene kinds and the planners' rule as before (byte-identical); the list / timeline beats "
   f"on: 'lists' / 'dates' are the scenes' too, their tags named; versus / explain: tags only, no line kind ({on_r2e[0]})")
SCN0.LIST_ON, SCN0.TIMELINE_ON, SCN0.VERSUS_ON, SCN0.EXPLAIN_ON = SHIPPED_BEATS   # (RI3 release: as shipped, this compose only)
try:
    cs_rel, _ = quiet(C.compose, "zz_p1", study=S1)
finally:
    SCN0.LIST_ON = SCN0.TIMELINE_ON = SCN0.VERSUS_ON = SCN0.EXPLAIN_ON = False
ok(SHIPPED_BEATS == (True,) * 4 and cs_rel["ok"] and cs_rel["scenes"] == ["numbers", "quotes", "lists", "dates"]
   and all(sum(p["line_kind"] == k_ for p in cs_rel["picks"]) <= 1 for k_ in cs_rel["scenes"])
   and all(p["count"] == 0 for p in cs_rel["picks"] if p["line_kind"] in cs_rel["scenes"]),
   f"(RI3 release) as shipped - the list, timeline, versus and explain beats ON: a composed style's scene kinds are numbers, quotes, "
   f"lists and dates, one shipped pick each at most, never a quota count ({SHIPPED_BEATS}, {cs_rel['scenes']})")

# ======================================================================= (6) originality
print("\n(6) originality")
ok(c1["name"] == "Reaper · zz yachts" and len(c1["name"]) <= 40, "the name: 'Reaper · <the niche label>'")
SECTIONS[:] = [{"id": "zzsec1", "name": "ZZ Seed Channel", "channel": "ZZ Seed Channel", "words": ["catamarans", "sailing"]}]
k = C._niche("zz_p1", {"title": "ZZ catamarans sailing video", "options": {"style": "documentary"}})
ok(k["key"] == "feed:zzsec1" and k["label"] == "catamarans sailing" and "seed" not in k["label"].lower(),
   "a section named after its seed channel gives its words, never the channel's name")
SECTIONS[:] = []
bad = ("zz famous channel", "zz other creator", "zz secret title")
lines_ = " ".join(c1["measured"].get("lines") or []) + " " + C.built_line(c1, c1["name"]) + " " + c1["name"]
ok(not any(b in lines_.lower() for b in bad), "no studied title / channel in the name, the header lines, the build line")
note = next((p for p in c1["picks"] + c3["picks"] if p["key"] == "flighttest:ft_note"), None)
md = C.compose_md(c1, "ab_zz", c1["name"], S1)
from studio import untrusted as UD                     # noqa: E402
outside = md.split(UD.BEGIN)[0] + (md.split(UD.END)[1] if UD.END in md else "")
ok(UD.BEGIN in md and UD.END in md and not any(b in outside.lower() for b in bad), "COMPOSE.md: the studied videos only between the markers")
ok(note is None and C._safe_name({"name": "ZZ Famous Channel note", "kind": "titles", "fn": "ft_note", "style": "flighttest"},
                                   C._studied_names(S1)) == "Title", "a pick named after a studied channel: a plain kind word")
ok(C._key_shown("style:zz_famous_style") == "style:..." and C._key_shown("channel:ZZ Famous") == "channel:..."
   and C._key_shown("feed:zz1234") == "feed:zz1234" and C._key_shown("niche:zz yachts") == "niche:zz yachts",
   "COMPOSE.md / plan: only niche and feed keys whole")
cf, _ = quiet(C.compose, "zz_p1", study=study(label="zz famous channel boats"))
ok(cf["ok"] and cf["label"] == "" and cf["name"] == "Reaper \u00b7 my niche", "a niche label naming a studied channel: never a style name")
mdf = C.compose_md(cf, "ab_zz", cf["name"], cf["_study"])
outf = mdf.split(UD.BEGIN)[0] + (mdf.split(UD.END)[1] if UD.END in mdf else "")
ok("famous" not in outf.lower() and "niche:..." in outf and "famous" not in " ".join(cf["rhythm"]["src"].values()).lower(),
   "... nor in COMPOSE.md outside the markers (its key hidden, the rhythm and study lines say 'your niche')")
cy, _ = quiet(C.compose, "zz_p1", study=study(label="zz yachts", videos=[{"n": 1, "id": "zzv1", "title": "Why Luxury ZZ Yachts Sink",
                                                                         "channel": "ZZ Famous Channel", "cid": "UCzz1"}]))
ok(cy["ok"] and cy["label"] == "zz yachts" and cy["name"] == "Reaper \u00b7 zz yachts", "a studied TITLE holding the niche words never "
   "clears them ('yachts' in 'Why Luxury Yachts Sink' is the niche itself)")
cc, _, src = C.colours(study(look={"accent": [{"hex": "#FF5500", "channels": 1}], "card_bg": ["#101010"], "card_bg_channels": 1}),
                       [], "flighttest")
ok(cc == {"preset": "like:flighttest"}, "colours from one channel = none (like:<home>)")
cc, _, src = C.colours(study(look={"accent": [{"hex": "#FF5500", "channels": 2}], "card_bg": ["#101010"], "card_bg_channels": 2}),
                       [], "flighttest")
ok(cc == {"preset": "custom", "accent": "#FF5500", "dark": "#101010"} and "2 channels" in src, "colours 2 channels share = the niche's")
cc, _, src = C.colours(S1, ["I love #22AA88 and a white #F4F4F4 card", "never #FF0000"], "flighttest")
ok(cc == {"preset": "custom", "accent": "#22AA88", "light": "#F4F4F4"} and src == "your taste", "colours: the taste's first")

# ======================================================================= (7) saving
print("\n(7) saving")
j = make("zz_s1", {"numbers": 6, "places": 3, "dates": 2, "none": 12}, minutes=6, niche="zz yachts")
(ch, line, res), out = quiet(C.run, "zz_s1", j, study=S1, write_job=True)
sid = (res or {}).get("id")
ok(ch and res.get("ok") and sid and sid.startswith("ab_reaper"), f"a new composed style: {sid} ({line}; {res}; {out[-600:]})")
rq = jread(os.path.join(U.DIR, sid, "request.json")) if sid else {}
rb = rq.get("anim_builder") or {}
ok(rb.get("composed") is True and (rb.get("measured") or {}).get("shot_len") == "2.8-4.8" and rq.get("name") == "Reaper · zz yachts",
   "request.json: composed, measured, its name")
ok(all(p.get("when") for p in rb.get("picks") or []), "every pick carries its 'when' line")
mdp = os.path.join(U.DIR, sid, "research", "COMPOSE.md")
ok(os.path.isfile(mdp) and UD.BEGIN in open(mdp, encoding="utf-8").read(), "research/COMPOSE.md written")
ix = jread(os.path.join(TMP, "ns", "index.json"))
ok((ix.get("niche:zz yachts") or {}).get("style") == sid, "the niche index names the style (one per niche key)")
o = jread(os.path.join(PROJ, "zz_s1", "job.json"))["options"]
ok(o.get("style") == sid and o.get("composed_style") == sid and o.get("base_style") == "documentary" and o.get("composed_study") == S1["id"]
   and o.get("style_name") == rq.get("name"), "the switch: style, style_name, composed_style, composed_study, base_style")
ok(line.startswith(f"Built '{rq.get('name')}' for this script: 6 numbers, 3 places, 2 dates -> ") and "paced like your niche (2 videos" in line,
   "the build line")
v1 = rb.get("version")
j = make("zz_s2", {"numbers": 6, "places": 3, "dates": 2, "comparisons": 3, "documents": 2, "none": 12}, minutes=9, niche="zz yachts")
(ch2, line2, res2), out = quiet(C.run, "zz_s2", j, study=S1, write_job=False)
rb2 = jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]
k1 = [p["key"] for p in rb.get("picks") or []]
k2 = [p["key"] for p in rb2.get("picks") or []]
ok(res2.get("id") == sid and rb2.get("version") == v1 + 1 and k2[:len(k1)] == k1 and len(k2) >= len(k1),
   f"the same niche again: the same id, version {v1} -> {rb2.get('version')}, its picks kept + added")
ok(jread(os.path.join(PROJ, "zz_s2", "job.json"))["options"].get("style") == "documentary" and ch2.get("style") == sid,
   "run without write_job: job.json untouched, the change returned")
comp2, _ = quiet(C.compose, "zz_s2", study=S1)
r3, _ = quiet(C.save, comp2)
ok(r3.get("skipped") is True and jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]["version"] == v1 + 1,
   "a save that changes nothing is skipped")
js1 = jread(os.path.join(PROJ, "zz_s1", "job.json"))
ok(AB._users(sid) == [js1["title"]], "the switched video (still in the making) uses the style")
w(os.path.join(PROJ, "zz_s1", "job.json"), dict(js1, status="done"))
rq = jread(os.path.join(U.DIR, sid, "request.json"))
rq["anim_reel"] = {"state": "done", "detail": "", "pid": None, "t": time.time(), "tries": 0}
w(os.path.join(U.DIR, sid, "request.json"), rq)
n_sp = len(SPAWNS)
comp3, _ = quiet(C.compose, "zz_s2", study=study(pace={"shot_p25": 3.1, "shot_p75": 5.2}))
r4, _ = quiet(C.save, comp3)
rq4 = jread(os.path.join(U.DIR, sid, "request.json"))
ok(r4.get("ok") and not r4.get("skipped") and rq4["anim_builder"]["version"] == v1 + 2 and rq4["anim_reel"]["state"] == "done"
   and len(SPAWNS) == n_sp and rq4["anim_builder"]["measured"].get("shot_len") == "3.1-5.2",
   f"a counts / rhythm-only Edit: version + 1, its reel kept (no new render) [{r4.get('skipped')} {r4.get('reel')} "
   f"v{rq4['anim_builder']['version']} reel {rq4['anim_reel'].get('state')} shot {rq4['anim_builder']['measured'].get('shot_len')}]")
k4 = [p["key"] for p in rq4["anim_builder"]["picks"]]
r4k, _ = quiet(AB.save, {"update": sid, "keys": k4, "keep": {k4[0]: True}}, composed=True, measured=None)
rq4k = jread(os.path.join(U.DIR, sid, "request.json"))
ok(r4k.get("ok") and rq4k["anim_reel"]["state"] == "waiting" and rq4k["anim_builder"]["picks"][0].get("keep") is True,
   "a real change (a pick keeps its own colours): a new reel")
quiet(AB.save, {"update": sid, "keys": k4, "keep": {}}, composed=True, measured=None)
w(os.path.join(PROJ, "zz_busy_user", "job.json"), {"slug": "zz_busy_user", "status": "running", "title": "ZZ in use",
                                                   "options": {"style": sid}})
meas_before = rq4["anim_builder"]["measured"]
j = make("zz_s3", {"numbers": 4, "quotes": 0, "none": 6}, minutes=4, niche="zz yachts", script='He said "we will never sink." ' * 3)
comp4, _ = quiet(C.compose, "zz_s3", study=study(pace={"shot_p25": 2.0, "shot_p75": 3.0}))
r5, _ = quiet(C.save, comp4)
rq5 = jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]
k5 = [p["key"] for p in rq5["picks"]]
ok((r5.get("skipped") or r5.get("ok")) and k5[:len(k2)] == k2 and rq5["measured"] == meas_before,
   "in use: add-only, its counts and rhythm kept")
os.remove(os.path.join(PROJ, "zz_busy_user", "job.json"))
_save, calls = AB.save, []
AB.save = lambda *a, **k: calls.append(1) or {"ok": False, "code": "busy", "why": []}
_sleep, C.time.sleep = C.time.sleep, (lambda s: None)
j = make("zz_s4", {"numbers": 5, "none": 5}, minutes=5, niche="zz busy niche")
(chb, lineb, resb), _ = quiet(C.run, "zz_s4", j, study=study(key="niche:zz busy niche", label="zz busy niche"))
ok(chb is None and len(calls) == 3 and "is kept" in lineb, "busy: 3 tries, then the chosen style is kept")
first = []


def refuse_once(body, composed=False, measured=None, whens=None):
    if not first:
        first.append(body["keys"][0])
        return {"ok": False, "code": "bad_key", "why": [body["keys"][0]]}
    return _save(body, composed=composed, measured=measured, whens=whens)


AB.save = refuse_once
(chk, linek, resk), _ = quiet(C.run, "zz_s4", j, study=study(key="niche:zz busy niche", label="zz busy niche"))
AB.save, C.time.sleep = _save, _sleep
ok(chk and resk.get("ok") and first and first[0] not in [p["key"] for p in jread(os.path.join(U.DIR, resk["id"], "request.json"))
                                                         ["anim_builder"]["picks"]], "bad_key: saved again without that key")
rqh = jread(os.path.join(U.DIR, resk["id"], "request.json"))
rqh["hidden"] = True
w(os.path.join(U.DIR, resk["id"], "request.json"), rqh)
(chh, lineh, resh), _ = quiet(C.run, "zz_s4", j, study=study(key="niche:zz busy niche", label="zz busy niche"))
ok(chh is None and "hidden" in lineh and jread(os.path.join(U.DIR, resk["id"], "request.json")).get("hidden") is True,
   "a hidden composed style: never shown again by the composer, the chosen style kept")

# ======================================================================= (8) the switch
print("\n(8) the switch")
j = make("zz_e1", {"numbers": 5, "places": 2, "none": 6}, minutes=5, compose=True)
w(os.path.join(TMP, "ns", "index.json"), dict(jread(os.path.join(TMP, "ns", "index.json")),
                                               **{"niche:zz yachts": {"id": S1["id"], "made": time.time(), "label": "zz yachts",
                                                                      "effort": "full", "style": sid, "slugs": ["zz_e1"]}}))
w(os.path.join(U.DIR, S1["id"], "research", "niche_study.json"), S1)
raw = open(os.path.join(PROJ, "zz_e1", "job.json"), "rb").read()
che, eout = quiet(C.ensure, "zz_e1", j)
ok(che and che["style"] == sid and che["niche"] == "zz yachts" and che["composed_study"] == S1["id"],
   f"ensure: the study this video's index entry names -> the change ({che}; {eout.strip()[-300:]})")
ok(open(os.path.join(PROJ, "zz_e1", "job.json"), "rb").read() == raw, "ensure never writes job.json (s_plan applies the change)")
jj = json.loads(raw)
C.apply_to(jj["options"], che)
ok(jj["options"]["style"] == sid and jj["options"]["base_style"] == "documentary" and SL.niche_of("zz_e1", jj)[0] == "niche:zz yachts",
   "apply_to: options.niche written - niche_of stays 'niche:<words>'")
ok(C.ensure("zz_e1", jj) is None, "a Resume (already on its composed style): ensure keeps it")
ok(C.ensure("zz_e1", dict(j, options={"style": "documentary"})) is None, "ensure: no page tick (options.compose) -> nothing")
jj2 = {"options": {"style": "dispatch", "base_style": "documentary", "niche": "zz mine"}}
ch2b = C.change(jj2, {"name": "N", "study": None, "label": "zz yachts"}, {"id": sid, "name": "N"})
C.apply_to(jj2["options"], ch2b)
ok(jj2["options"]["base_style"] == "dispatch" and jj2["options"]["niche"] == "zz mine",
   "the switch: base_style = the member's catalog choice now (a skip, then another style); the member's niche kept")
ch3b = C.change({"options": {"niche": "ZZ  Mine"}}, {"name": "N", "study": None, "label": "zz yachts"}, {"id": sid, "name": "N"},
                niche="zz mine")
ch3c = C.change({"options": {"niche": "zz mine"}}, {"name": "N", "study": None, "label": "zz yachts"}, {"id": sid, "name": "N"},
                niche="يخوت")
ch3d = C.change({"options": {"niche": "zz first"}}, {"name": "N", "study": None, "label": "zz yachts"}, {"id": sid, "name": "N"},
                niche=" zz  second ")
ok("niche" not in ch3b and "niche" not in ch3c and ch3d.get("niche") == "zz second"
   and C.apply_to({"niche": "zz first"}, ch3d)["niche"] == "zz second",
   "build --niche: another niche replaces the request's niche (2026-11-27 review); the same niche keeps the member's own words, "
   "and words no key holds never replace it")
r, out = quiet(C.main, ["skip", "zz_s1"])
o = jread(os.path.join(PROJ, "zz_s1", "job.json"))["options"]
ok(r == 0 and o.get("style") == "documentary" and o.get("compose") is False and "composed_style" not in o, "skip: back to the catalog style")

# ======================================================================= (9) the pace words
print("\n(9) the pace words")
cp = dict(c1, shots={"new": 300, "old": 200})
ok("~300 shots instead of ~200 - about 5 h on this PC" in C.built_line(cp, "N"), "the pace adds 50 % shots: the shots + this PC's hours")
C._gpu = lambda: True
ok("~300 shots instead of ~200." in C.built_line(cp, "N") and " h on this PC" not in C.built_line(cp, "N"), "an NVIDIA PC: no hours")
C._gpu = lambda: False
ok("shots instead" not in C.built_line(dict(c1, shots={"new": 220, "old": 200}), "N"), "10 % more shots: no shots words")
ok(C.built_line(c0, "N").endswith("paced like the Flight Test style - your niche is not studied yet.") or
   "your niche is not studied yet" in C.built_line(c0, "N"), "no study: 'your niche is not studied yet'")
ok("paced like the channel you analysed" in C.built_line(dict(c1, study_source="measured"), "N"), "one channel analysed: its words")

# ======================================================================= (10) the graphics quota
print("\n(10) the graphics quota")
from studio import plan_agents as PA                   # noqa: E402
dv = jread(os.path.join(U.DIR, sid, "research", "devices.json"))
ok(dv.get("minutes") and any(isinstance(d.get("count"), int) for d in dv.get("devices") or []), "devices.json: count + minutes")
q = PA.gquota(S.get(sid))
ok(q and q.get("source") == "measured", f"gquota says measured ({(q or {}).get('source')})")
j = make("zz_q0", {"numbers": 5, "places": 2, "none": 6}, minutes=5, niche="zz no study niche")
(chq, lineq, resq), _ = quiet(C.run, "zz_q0", j, study=None)
q0 = PA.gquota(S.get(resq["id"])) if resq and resq.get("ok") else None
ok(resq.get("ok") and (q0 is None or q0.get("source") == "catalog") and "not studied yet" in lineq, "no study: catalog (no counts)")

from studio import plan_gemini as PGX                   # noqa: E402
ok(PGX.scenes_on(S.get(sid)) and not PGX.scenes_on(S.get("documentary")), "scenes ON: in the composed style, never in a shipped one")
rmine, _ = quiet(AB.save, {"name": "ZZ hand made", "keys": ["flighttest:ft_kicker", "documentary:callout_label"]})
ok(rmine.get("ok") and not PGX.scenes_on(S.get(rmine["id"])), "... nor in a member's own hand-made builder style")

# ======================================================================= (11) the planner header
print("\n(11) the planner header")
rq = jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]
hdr = (rq.get("info") or {}).get("header") or []
ok(any("first minute" in x for x in hdr) and all(AT._no_forbidden(x) == x for x in hdr), "the header carries the niche lines, no forbidden phrase")
ok(len(AT.planner_text(rq.get("info"), rq.get("picks")).encode("utf-8")) <= C.PLANNER_MAX, "the planner text <= 12 KB")

# ======================================================================= (12) the CLI
print("\n(12) the CLI")
r, out = quiet(C.main, ["plan", "zz_p1", "--niche", "zz yachts"])
ok(r == 0 and "would say: Built" in out, "plan: the dry run (exit 0), nothing saved")
r, out = quiet(C.main, ["show", sid])
ok(r == 0 and "COMPOSE.md" in out, "show")
kk = [p["key"] for p in jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]["picks"]]
r, out = quiet(C.main, ["drop", sid, kk[-1]])
ok(r == 0 and kk[-1] not in [p["key"] for p in jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]["picks"]], "drop")
spare = next(A["key"] for A in ANIMS if A["key"] not in kk and not A["key"].startswith(("gta_", "zz")) and A["key"] != HIDDEN
             and A["fn"] != NEVER)
r, out = quiet(C.main, ["swap", sid, kk[0], spare])
k_now = [p["key"] for p in jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]["picks"]]
ok(r == 0 and k_now[0] == spare, f"swap {kk[0]} -> {spare}")
r, out = quiet(C.main, ["show", "ab_zz_nothing"])
ok(r == 1, "show: an unknown style refuses")
w(os.path.join(PROJ, "zz_s1", "job.json"), dict(jread(os.path.join(PROJ, "zz_s1", "job.json")), status="done"))
for jf in os.listdir(PROJ):                             # (nothing in the making uses the style now: a full Edit may run)
    pj = os.path.join(PROJ, jf, "job.json")
    if os.path.isfile(pj) and (jread(pj).get("options") or {}).get("style") == sid:
        w(pj, dict(jread(pj), status="done"))
compR, _ = quiet(C.compose, "zz_s2", study=S1)
rR, _ = quiet(C.save, compR)
k_after = [p["key"] for p in jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]["picks"]]
ok(rR.get("ok") and kk[-1] not in k_after and kk[0] not in k_after, "a pick the member dropped / swapped out is never quietly back")
ok(kk[0] not in [p["key"] for p in compR["picks"]] and kk[-1] not in [p["key"] for p in compR["picks"]],
   "... and never picked again: the next best fills its kind")
kb, mb, nb = C._merge({"picks": [{"key": "zz:new"}], "existing": "ab_zz", "measured": {"gap_s": 9}, "bad_old": {"zz:o1": "Map"}},
                      {"anim_builder": {"picks": [{"key": "zz:o0"}, {"key": "zz:o1"}], "retired": []}}, [], log=lambda m: None)
ok(kb == ["zz:o0", "zz:new"], "an old pick the copying rule refuses now: it goes when nothing uses the style")
kb, mb, nb = C._merge({"picks": [{"key": "zz:new"}], "existing": "ab_zz", "measured": {"gap_s": 9}, "bad_old": {"zz:o1": "Map"}},
                      {"anim_builder": {"picks": [{"key": "zz:o0"}, {"key": "zz:o1"}], "retired": []}}, ["ZZ in the making"],
                      log=lambda m: None)
ok(kb == ["zz:o0", "zz:o1", "zz:new"] and mb is None, "... kept while a video uses the style (its label: a kind word)")
cpk = dict(c1, picks=[dict(p) for p in c1["picks"]])
ok(C.built_line(cpk, "N", skipped=True).startswith("'N' already fits this script") and
   C.built_line(cpk, "N", "add_only").startswith("Added to 'N' for this script") and "pace and counts stay" in C.built_line(cpk, "N", "add_only"),
   "the build line says when nothing was added / the style stays add-only")
ok(not [x for x in AB.check(sid) if "planner line changed" in x], "check: a composed pick's own line is no 'changed' nag")
quiet(AB.refresh, sid)
ok(all(p.get("when") and p.get("when") in p.get("line", "") for p in jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]["picks"]),
   "refresh keeps every composed pick's 'when' line")

print("\n(12b) the builder's composed details (members lens)")
pk = [{"key": f"zz:k{i}", "w": f"ab_zz_k{i}", "label": f"K{i}"} for i in range(3)]
dv2 = AT.devices([{"w": "ab_zz_k0", "t0": 1.0}], pk, counts={"zz:k0": 2, "zz:k1": 3, "zz:k2": 1}, minutes=5)
ok([d.get("count") for d in dv2["devices"]] == [2, 3, 1] and dv2["minutes"] == 5, "devices.json: a count for every composed pick, "
   "not only the reel's 12")
ents = {"flighttest": AB._style_entry("flighttest")}
inf_a = AT.info("ZZ", "zz", [dict(pk[0], style="flighttest")], ents, measured={"shot_len": "2.8-4.8", "gap_s": 12}, composed=True)
inf_f = AT.info("ZZ", "zz", [dict(pk[0], style="flighttest")], ents, pace="fast", density="busy",
                measured={"shot_len": "2.8-4.8", "gap_s": 12}, composed=True)
ok(inf_a["shot_len"] == "2.8-4.8" and inf_a["gap_s"] == 12 and inf_f["shot_len"] == "2-4" and inf_f["gap_s"] == 8,
   "the page's Rhythm choice wins over the measured one ('auto' = the niche's)")
ok(AT.rename_info(inf_a, "ZZ New")["header"][0].startswith("STYLE: ZZ NEW (built by the Reaper"), "Rename: a composed header follows")
_sv = C.save
C.save = lambda comp, log=print: {"ok": True, "id": sid, "name": "Reaper \u00b7 zz yachts", "skipped": True, "note": "cap_in_use"}
(chc, linec, _r), _ = quiet(C.run, "zz_s2", None, study=S1)
C.save = _sv
ok(chc and linec.startswith("Using 'Reaper \u00b7 zz yachts' as it is") and "Built" not in linec, "full (24) and in use: says it is used as it is")
old24 = [{"key": f"zz:o{i}"} for i in range(24)]
cm = {"picks": [{"key": "zz:new"}], "existing": "ab_zz", "measured": {"gap_s": 9}}
km, mm, nm = C._merge(cm, {"anim_builder": {"picks": old24, "retired": []}}, ["ZZ in the making"], log=lambda m: None)
ok(km == [p["key"] for p in old24] and mm is None and nm == "cap_in_use", "the 24-pick cap: a style in use stays as it is")
km, mm, nm = C._merge(cm, {"anim_builder": {"picks": old24, "retired": []}}, [], log=lambda m: None)
ok(len(km) == 24 and "zz:new" in km and "zz:o0" not in km and "zz:o23" in km and mm == {"gap_s": 9} and nm == "",
   "the 24-pick cap, nothing uses it: the oldest least-used pick goes")
ok(C.rhythm("zz_none", None, ["Never cut every 1-2 seconds, it is too fast"])["shot_len"] is None
   and C.rhythm("zz_none", None, ["I like shots of 2-3 seconds"])["shot_len"] == "2-3", "taste pace: a negative line is no shot range")
inf_d = AT.info("ZZ", "zz", [dict(pk[0], style="flighttest")], ents, measured={"plan": {"cut_mix": {"cut": 0.8, "dissolve": 0.2}}},
                composed=True)
ok("hard cuts with about 20 % dissolves" in inf_d["header"][1], "a composed header says its measured dissolves")
for jf in os.listdir(PROJ):
    pj = os.path.join(PROJ, jf, "job.json")
    if os.path.isfile(pj) and (jread(pj).get("options") or {}).get("style") == sid and jread(pj).get("status") != "done":
        w(pj, dict(jread(pj), status="done"))
make("zz_self", {"numbers": 5, "places": 2, "none": 5}, minutes=5, niche="zz yachts")
js = jread(os.path.join(PROJ, "zz_self", "job.json"))
js["options"].update(style=sid, composed_style=sid, base_style="documentary")
w(os.path.join(PROJ, "zz_self", "job.json"), dict(js, status="running"))
ok(AB._users(sid) == [js["title"]] and AB._users(sid, skip="zz_self") == [], "animbuilder._users(skip=): the video itself is no user")
(chs, lines_, ress), _ = quiet(C.run, "zz_self", None, study=study(pace={"shot_p25": 2.2, "shot_p75": 3.3}))
ok(ress.get("ok") and jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]["measured"].get("shot_len") == "2.2-3.3",
   "a video's own rebuild (after its study) updates its style - never add-only against itself")
w(os.path.join(PROJ, "zz_busy2", "job.json"), {"slug": "zz_busy2", "status": "running", "title": "ZZ busy two", "options": {"style": sid}})
(chs, lines_, ress), _ = quiet(C.run, "zz_self", None, study=study(pace={"shot_p25": 4.0, "shot_p75": 6.0}))
md_ = open(os.path.join(U.DIR, sid, "research", "COMPOSE.md"), encoding="utf-8").read()
ok(jread(os.path.join(U.DIR, sid, "request.json"))["anim_builder"]["measured"].get("shot_len") == "2.2-3.3" and "kept as they were" in md_
   and "4-6" not in md_ and "kept from when this style was first built" in md_, "COMPOSE.md describes the SAVED style (add-only: "
   "its rhythm kept; an Edit: its colours kept)")
os.remove(os.path.join(PROJ, "zz_busy2", "job.json"))
_start, started = NS.start, []


def _no_start(*a, **k):
    started.append(k.get("links"))
    raise NS.NSError("blocked", "zz: no study in the selftest")


NS.start = _no_start
make("zz_links", {"numbers": 3, "none": 3}, minutes=3)
r, out = quiet(C.main, ["build", "zz_links", "--links", "https://www.youtube.com/watch?v=zzzzzzzzzzz"])
NS.start = _start
ok(started == [["https://www.youtube.com/watch?v=zzzzzzzzzzz"]], "build --links with no niche named: the links' study starts (no niche "
   "question first)")

# ======================================================================= (13) the wiring (2b-5)
print("\n(13) the wiring: app.status, app.reqopts, app.jobs")
with contextlib.redirect_stdout(io.StringIO()):
    from app import status as ST, reqopts as RQ, jobs as JB   # noqa: E402
JB.PROJ = ST.PROJ = PROJ                               # (their projects folder: the temp one)
jw = make("zz_wire", {"numbers": 4, "places": 2, "none": 4}, minutes=4)
os.environ["YTA_REAPER_STYLE"] = "0"
off_nb = ST.niche_block("zz_wire", jw)
off_links = ST.niche_block("zz_wire", dict(jw, options={"style": "documentary", "niche_refs": ["https://www.youtube.com/@zzniche"]}))
os.environ["YTA_REAPER_STYLE"] = "1"
on_nb = ST.niche_block("zz_wire", jw)
ok(off_nb.startswith("NICHE CHECK:") and "REAPER STYLE" not in off_nb and "Faster instead" not in off_links,
   "flag off: the niche check as before (no REAPER STYLE, no faster line)")
ok(on_nb.startswith(off_nb.split("\n")[0]) and "REAPER STYLE (BETA): the niche check's answers, the Reaper first" in on_nb
   and f"python -m studio.composer build zz_wire" in on_nb and "composer skip zz_wire" in on_nb,
   "flag on: the REAPER STYLE block inside the niche check (the Reaper answer first, build, skip)")
tick = ST.niche_block("zz_wire", dict(jw, options={"style": "documentary", "compose": True, "niche": "zz yachts"}))
ok("already answered on the page" in tick, "a ticked page request: the block with the answer already given")
on_links = ST.niche_block("zz_wire", dict(jw, options={"style": "documentary", "niche_refs": ["https://www.youtube.com/@zzniche"]}))
ok(on_links.startswith("NICHE MATCH") and "Faster instead" in on_links and '--links "https://www.youtube.com/@zzniche"' in on_links,
   "links: NICHE MATCH + the faster line (the links quoted)")
tk = ST.niche_block("zz_wire", dict(jw, options={"style": "documentary", "compose": True, "niche": "zz yachts"}))
ok(tk.startswith("REAPER STYLE (BETA): the member already answered on the page") and "NICHE CHECK" not in tk and "Ask the member" not in tk
   and "nichestudy run zz_wire --find" in tk and "composer build zz_wire" in tk, "a ticked page request: ONE block, never a 2nd question")
tl = ST.niche_block("zz_wire", dict(jw, options={"style": "documentary", "compose": True, "niche": "zz yachts",
                                                  "niche_refs": ["https://www.youtube.com/watch?v=zzzzzzzzzzz&t=10s"]}))
ok(tl.startswith("REAPER STYLE (BETA)") and 'build zz_wire --links "https://www.youtube.com/watch?v=zzzzzzzzzzz&t=10s"' in tl
   and "NICHE MATCH" not in tl, "a ticked request with links: the composer is the step (its links quoted)")
ok("python -m studio.composer build zz_wire --niche" in on_nb and "SAME question" in on_nb, "no niche named: the niche asked in the same "
   "question, --niche on every step")
CM.decided = lambda slug=None, plan=None: (True, "zz")
rf = ST.niche_block("zz_wire", dict(jw, options={"style": "documentary", "niche": "zz yachts"}))
CM.decided = _dec
ok("REAPER STYLE (BETA): not for this video - a commentary video" in rf and "NICHE STUDY" not in rf and "the Reaper first" not in rf,
   "a video the composer refuses: one 'not for this video' line, no study offer")
sk = ST.niche_block("zz_wire", dict(jw, options={"style": "documentary", "niche": "zz yachts", "compose": False}))
ok("REAPER STYLE" not in sk and "NICHE STUDY" not in sk, "after `composer skip`: nothing offered again")
jc = dict(jw, options={"style": sid, "composed_style": sid, "base_style": "documentary", "composed_study": S1["id"]})
cl = ST.niche_block("zz_wire", jc)
ok(cl.startswith("REAPER STYLE (BETA): this video uses Reaper · zz yachts") and "composer skip zz_wire" in cl,
   "a composed request: its one line, before the member's-own-style return")
ok(ST.composed_done_line(jc) == "STYLE: Reaper · zz yachts (built from 2 of your niche's videos + this script)", "done: the STYLE line")
os.environ["YTA_REAPER_STYLE"] = "0"
ok(ST.niche_block("zz_wire", jc) == "" and ST.composed_done_line(jc) == "", "flag off: a composed request prints nothing new")
os.environ["YTA_REAPER_STYLE"] = "1"
form = {"style": "documentary", "format": "long", "compose": "on", "niche": "zz yachts", "title": "ZZ"}   # (an audio request)
ok(RQ.catalog(form.get)["opts"].get("compose") is True, "the page's tick: options.compose (a catalog style, a niche named)")
ok("compose" not in RQ.catalog(dict(form, niche="").get)["opts"], "the tick with no niche named: nothing")
os.environ["YTA_REAPER_STYLE"] = "0"
ok("compose" not in RQ.catalog(form.get)["opts"], "the tick while the flag is off: nothing")
os.environ["YTA_REAPER_STYLE"] = "1"
ok("compose" not in RQ.catalog(dict(form, style="movie").get)["opts"], "the tick on a commentary style: nothing (the composer refuses it)")
ok("compose" not in RQ.catalog(dict(form, niche="يخوت").get)["opts"], "the tick with niche words no key can hold: nothing")
pv = {d["id"]: d for d in S.public_view()["styles"]}
os.environ["YTA_REAPER_STYLE"] = "0"
pv0 = {d["id"]: d for d in S.public_view()["styles"]}
os.environ["YTA_REAPER_STYLE"] = "1"
ok(pv.get("movie", {}).get("no_compose") is True and "no_compose" not in pv.get("documentary", {}) and
   not any("no_compose" in d for d in pv0.values()), "the page hides the tick for a style the composer refuses (only while it is on)")
saved, logs = [], []
_js, _jst, _jl = JB.save, JB.stage, JB.log
JB.save, JB.stage, JB.log = (lambda j: saved.append(1) or True), (lambda j, k, **kw: None), (lambda j, m: logs.append(m))
jp = dict(make("zz_pipe", {"numbers": 5, "places": 2, "none": 5}, minutes=5, niche="zz yachts", compose=True), stages={})
JB.compose_style(jp)
ok(jp["options"].get("style") == sid and jp["options"].get("composed_style") == sid and saved, "the pipeline's plan step: the change "
   "applied in memory, saved through jobs.save")
jn = dict(make("zz_pipe2", {"numbers": 5, "none": 5}, minutes=5, niche="zz yachts"), stages={})
JB.compose_style(jn)
ok(jn["options"].get("style") == "documentary", "no tick: the pipeline changes nothing")
starts = []
_nst = NS.start
NS.start = lambda slug, *a, **k: starts.append((slug, k.get("find"))) or "ns_zz"
jq = dict(make("zz_pipe3", {"numbers": 5, "none": 5}, minutes=5, niche="zz yachts", compose=True), stages={})
JB.study_start(jq)
w(os.path.join(PROJ, "zz_pipe3", "plan.json"), {"shots": []})
JB.study_start(jq)
CM.decided = lambda slug=None, plan=None: (True, "zz")
JB.study_start(dict(jq, slug="zz_pipe2"))
CM.decided = _dec
NS.start = _nst
ok(starts == [("zz_pipe3", True)], "the pipeline's study: --find (the tick names the niche); never once plan.json exists, never for a "
   "video the composer refuses")
stg, can = [], dict(make("zz_pipe4", {"numbers": 5, "none": 5}, minutes=5, niche="zz yachts", compose=True), stages={}, cancel=True)
JB.stage = lambda j, k, **kw: stg.append(kw.get("detail"))
_ns = NS.state
NS.state = lambda x, job=None: {"state": "running", "eta_min": 3, "line": "zz", "id": "ns_zz"}
try:
    JB.compose_style(can)
    cancelled = False
except JB.Cancelled:
    cancelled = True
NS.state = _ns
ok(cancelled and can["options"].get("style") == "documentary", "a cancel never builds a style")
JB.save, JB.stage, JB.log = _js, _jst, _jl
logs0 = []                                             # (2026-11-27 review: the app's own pipeline with no niche known - plain lines)
_jl0, _nst0 = JB.log, NS.start
JB.log = lambda j, m: logs0.append(m)


def _ns_nothing(*a, **k):
    raise NS.NSError("nothing", 'which niche is this video for? --find needs its words: --niche "<2-3 words>"')


NS.start = _ns_nothing
jp0 = make("zz_pipe0", {"numbers": 5, "none": 5}, style="", minutes=5, compose=True)
jp0["options"]["style"] = None
w(os.path.join(PROJ, "zz_pipe0", "job.json"), jp0)
JB.study_start(dict(jp0, stages={}))
che0 = C.ensure("zz_pipe0", jp0, log=logs0.append)
JB.log, NS.start = _jl0, _nst0
ok(che0 is None and any(m.startswith("[study] no niche known") for m in logs0)
   and "[composer] no niche known - no Reaper style: the video is planned with no style" in logs0
   and not any("python -m" in m or "--niche" in m or "which niche" in m for m in logs0),
   f"the app's own pipeline with no niche known: one plain line for the study and one for the style - never the console's "
   f"question or steps ({logs0})")

# ======================================================================= (14) RI 3f - no style
print("\n(14) RI 3f: no style - the Reaper builds it by default")
jz = make("zz_nostyle", {"numbers": 5, "places": 2, "none": 6}, style="", minutes=5, niche="zz yachts", compose=True)
jz["options"]["style"] = None
w(os.path.join(PROJ, "zz_nostyle", "job.json"), jz)
form0 = {"format": "long", "niche": "zz yachts", "title": "ZZ"}            # (an audio request, no style)
os.environ["YTA_REAPER_STYLE"] = "0"
ok("compose" not in RQ.catalog(form0.get)["opts"] and not ST._reaper_default() and ST.niche_block("zz_nostyle", jz) == "",
   "flag off: no style = today's request (no compose, `new` refuses, no niche check)")
os.environ["YTA_REAPER_STYLE"] = "1"
ok(RQ.catalog(form0.get)["opts"].get("compose") is True and RQ.catalog(form0.get)["opts"].get("style") is None and ST._reaper_default(),
   "flag on: no style = the Reaper builds it (compose), `new` takes it")
ok(C.guard("zz_nostyle", jz, study=S1) is None, "guard: a request with NO style may be composed")
G6.is_request = lambda slug, title="", text="": True
ok("needs one of the GTA packs" in ((C.guard("zz_nostyle", jz, study=S1) or {}).get("line") or ""), "guard: a GTA 6 video with no style "
   "needs a GTA pack")
G6.is_request = _isr
cz, _ = quiet(C.compose, "zz_nostyle", study=S1)
ok(cz["ok"] and cz["chosen"] == "" and cz["look"] is None and cz["chosen_name"] == "no style" and cz["picks"],
   "compose with no style: the home style's picks, a natural footage look")
ok("natural (no style picked)" in C.compose_md(cz, "ab_zz", cz["name"], S1), "COMPOSE.md: the footage look is natural")
nbz = ST.niche_block("zz_nostyle", jz)
ok(nbz.startswith("REAPER STYLE (BETA): no style picked - the Reaper builds one") and "composer build zz_nostyle" in nbz
   and "--no-study" in nbz and "60-second sample" in nbz, "show: the no-style block - the default, no question, skip the study")
jq0 = dict(jz, options=dict(jz["options"], niche=None))
nbq = ST.niche_block("zz_nostyle", jq0)
ok("name its niche yourself" in nbq and "never ask the niche" in nbq and "Ask ONE question" not in nbq and "nichestudy find zz_nostyle" in nbq
   and "skip the study" in nbq and '--niche "<those words>"' in nbq and "say another niche to change it" in nbq,
   "no niche known: Claude names it from the script (never a question), said with the cost before anything downloads")
ok("If the member said 'skip the study' first: python -m studio.composer build zz_nostyle --niche \"<their words>\" --no-study "
   "instead (no study)." in nbq,
   "no niche known: another niche said after 'skip the study' = that build with --no-study again (never the study they skipped)")
ok(ST.niche_block("zz_nostyle", dict(jz, options=dict(jz["options"], compose=False))).startswith(
   "REAPER STYLE (BETA): no style picked and the member kept none"), "after skip: planned with no style")
(chz, linez, resz), _ = quiet(C.run, "zz_nostyle", jz, study=S1, write_job=True)
oz = jread(os.path.join(PROJ, "zz_nostyle", "job.json"))["options"]
ok(chz and resz.get("ok") and oz.get("style") == resz["id"] and not oz.get("base_style"), "the switch: the composed style, no base style")
r, out = quiet(C.main, ["skip", "zz_nostyle"])
oz = jread(os.path.join(PROJ, "zz_nostyle", "job.json"))["options"]
ok(r == 0 and oz.get("style") is None and oz.get("compose") is False and "composed_style" not in oz,
   "skip on a no-style request: back to no style (the plain planner), never stuck on the composed one")
ns_calls = []
_nst2 = NS.start
NS.start = lambda *a, **k: ns_calls.append(1) or "ns_zz"
jz2 = make("zz_nostyle2", {"numbers": 5, "none": 6}, style="", minutes=5, niche="zz other niche", compose=True)
jz2["options"]["style"] = None
w(os.path.join(PROJ, "zz_nostyle2", "job.json"), jz2)
r, out = quiet(C.main, ["build", "zz_nostyle2", "--no-study"])
NS.start = _nst2
ok(not ns_calls and r == 0 and "your niche is not studied yet" in out, "build --no-study ('skip the study'): from the script alone")
jrn = make("zz_renich", {"numbers": 5, "none": 6}, style="", minutes=5, compose=True)   # (2026-11-27 review: another niche said
jrn["options"]["style"] = None                                                           #  after 'skip the study' and a first build)
w(os.path.join(PROJ, "zz_renich", "job.json"), jrn)
NS.start = lambda *a, **k: ns_calls.append(1) or "ns_zz"
r1_, _ = quiet(C.main, ["build", "zz_renich", "--niche", "zz first niche", "--no-study"])
r2_, _ = quiet(C.main, ["build", "zz_renich", "--niche", "zz second niche", "--no-study"])
NS.start = _nst2
orn_ = jread(os.path.join(PROJ, "zz_renich", "job.json"))["options"]
ok(not ns_calls and r1_ == 0 and r2_ == 0 and orn_.get("niche") == "zz second niche"
   and SL.niche_of("zz_renich", {"options": orn_})[0] == "niche:zz second niche",
   "another niche after 'skip the study': build --niche B --no-study saves B as the request's niche - never the first one left "
   f"behind (Smart finder counts the video under it) ({orn_.get('niche')!r})")
ok(RQ.catalog(dict(form0, style="null").get)["opts"].get("style") is None and RQ.catalog(dict(form0, style="null").get)["opts"].get("compose") is True,
   "the page's Send with no style ('null' as a word): no style, the Reaper builds it - never 'Unknown style'")
lk_ = "https://www.youtube.com/watch?v=zzzzzzzzzzz"
ok(RQ.catalog(dict(form0, niche_refs=lk_).get)["opts"].get("niche_refs") == [lk_], "niche links with no style are kept")
jl_ = dict(jz2, options=dict(jz2["options"], niche_refs=[lk_]))
ok('composer build zz_nostyle2 --links "' + lk_ + '"' in ST.niche_block("zz_nostyle2", jl_), "no style + links: the composer measures them")
jc_ = dict(jz2, options={"style": None, "compose": True, "channel": "ZZ My Channel"})
ok("name its niche yourself" in ST.niche_block("zz_nostyle2", jc_), "a channel badge name is no niche: named from the script")
nsr = NS.ns_id("niche:zz badge running")
w(os.path.join(U.DIR, nsr, "request.json"), {"id": nsr, "status": "study", "niche_study": {"slug": "zz_nostyle2", "started": time.time(),
                                                                                         "state": "running", "key": "niche:zz badge running"}})
ok("name its niche yourself" not in ST.niche_block("zz_nostyle2", jc_), "... never named again while the study of its niche runs")
shutil.rmtree(os.path.join(U.DIR, nsr), ignore_errors=True)
nbl = ST.niche_block("zz_nostyle2", jl_)
ok("up to ~150 MB" in nbl and 'composer build zz_nostyle2 --niche "zz other niche" --no-study (their own niche' in nbl
   and "name the niche yourself" not in nbl and "names another niche" not in nbl and "nichestudy run zz_nostyle2" not in nbl,
   "links + the niche the member typed: 'skip the study' builds THEIR niche - never one Claude names over it (2026-11-27 review)")
nbl0 = ST.niche_block("zz_nostyle2", dict(jl_, options=dict(jl_["options"], niche=None)))
ok("up to ~150 MB" in nbl0 and '--niche "<those words>" --no-study' in nbl0
   and "name the niche yourself from the voice-over's words (projects/zz_nostyle2/words.json)" in nbl0
   and 'composer build zz_nostyle2 --niche "<their words>" --no-study again' in nbl0 and "nichestudy run zz_nostyle2" not in nbl0,
   "links, no niche typed: the honest cost; skip names the niche from the voice-over's words (never a question); another niche "
   "after it = that build with --no-study again (never a study they skipped)")
ok(C._chosen({"style": "ab_zz", "composed_style": "ab_zz"}) == "" and C._chosen({"style": "ab_zz", "composed_style": "ab_zz",
   "base_style": "documentary"}) == "documentary", "a composed no-style video can be built again (no base style = no catalog choice)")
from studio import reapchannel as RC14                 # noqa: E402 - (2026-11-25: no direction needed - the member's own channel)
mc_ = "https://www.youtube.com/@zzme"
om_ = RQ.catalog(dict(form0, my_channel="@zzme").get)["opts"]
ok(om_.get("my_channel") == mc_ and om_.get("compose") is True and om_.get("style") is None,
   f"no style + the member's own channel (a bare @handle): options.my_channel, its full link ({om_.get('my_channel')})")
ok("my_channel" not in RQ.catalog(dict(form0, style="documentary", my_channel="@zzme").get)["opts"], "a style picked: no my_channel kept")
os.environ["YTA_REAPER_STYLE"] = "0"
try:
    off_ = [RQ.catalog(dict(form0, my_channel=x).get)["opts"] for x in ("@zzme", "https://example.com/x")]
except RQ.Refused as ex_:
    off_ = [ex_.msg]
os.environ["YTA_REAPER_STYLE"] = "1"
ok(all(isinstance(x, dict) and "my_channel" not in x for x in off_), "the Reaper's style off: no my_channel kept and never a refusal for it")
try:
    RQ.catalog(dict(form0, my_channel="https://example.com/x").get)
    bad_ = None
except RQ.Refused as ex_:
    bad_ = ex_.msg
ok(bad_ is not None and bad_ == RC14.ref_check("https://example.com/x")[1],
   f"another site's link as the member's channel: refused in ref_check's words ({bad_!r})")
od_ = RQ.catalog(dict(form0, my_channel="@zzme", niche_refs="https://www.youtube.com/@ZZme/videos").get)["opts"]
ok(od_.get("my_channel") == mc_ and "niche_refs" not in od_,
   "a channel to learn from that is the member's own channel is dropped (none left: no niche_refs)")
jm_ = dict(jz2, options={"style": None, "compose": True, "my_channel": mc_})
nbm = ST.niche_block("zz_nostyle2", jm_)
ok("gave their own channel" in nbm and f'nichefinder channel "{mc_}" --videos' in nbm and "nichestudy find zz_nostyle2 --niche" in nbm
   and "Ask ONE question: which niche" not in nbm
   and "name the niche from the voice-over's words (projects/zz_nostyle2/words.json) instead" in nbm
   and "say another niche to change it" in nbm and "The member names another niche" in nbm,
   "no niche, the member's own channel: Claude reads it once and names its niche - no question first, the cost before any download; "
   "another niche has its step")
import inspect as _ins14                               # noqa: E402 - (2026-11-27, "just a script": HOME sends with nothing typed)
_hx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
ok("const nn=!style&&!!window.REAPER_STYLE;" in _hx,
   "HOME: Send to Claude works with a script alone (no style, no niche, no link) while the Reaper's style is on")
_cs14 = _ins14.getsource(C)
ok("never a question" in _cs14 and "Which niche is this video for" not in _cs14,
   "the composer's guard: the niche named from the script, never a question")
pz_ = os.path.join(PROJ, "zz_nostyle")                # (the review: where the niche is read - a script, the words, or transcribe first)
for f_ in ("script.txt", "words.json"):
    if os.path.exists(os.path.join(pz_, f_)):
        os.remove(os.path.join(pz_, f_))
nba = ST.niche_block("zz_nostyle", jq0)
ok("transcribe it FIRST" in nba and "transcribe meanwhile" not in nba and "The member names another niche" in nba,
   "a voice-over with no niche and no words yet: transcribe FIRST, then read its words (no 'transcribe meanwhile'); another niche has its step")
open(os.path.join(pz_, "script.txt"), "w", encoding="utf-8").write("A script about ships.")
nbs = ST.niche_block("zz_nostyle", jq0)
ok("Read the script (projects/zz_nostyle/script.txt)" in nbs and "transcribe meanwhile" in nbs,
   "a pasted script: read it there (and the voice-over is transcribed meanwhile)")
os.remove(os.path.join(pz_, "script.txt"))
_ri = open(os.path.join(ROOT, "app", "static", "ri.js"), encoding="utf-8").read()
ok("const ok = !bad;" in _ri and "need_niche" not in _ri.split("function sync()")[1].split("function build()")[0],
   "the Reaper Intelligence card: Let the Reaper build my style works with nothing typed")
_en14 = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
ok("badLink?t(\"idx.cat.bad_chan\")" in _hx and "leave the channel link box empty" in _en14.get("idx.cat.bad_chan", "")
   and "type your niche" not in _en14.get("idx.cat.bad_chan", "") and "ri.build.need_niche" not in _en14,
   "HOME: another site's channel link keeps Send off with HOME's own words (paste a channel link, or leave that box empty - the "
   "niche has its own box); the card's old 'type your niche first' words are gone with their last use")
nbn = ST.niche_block("zz_nostyle2", dict(jm_, options=dict(jm_["options"], niche="zz yachts")))
ok(nbn.startswith("REAPER STYLE (BETA)") and "nichefinder channel" not in nbn,
   "a niche typed too: today's niche path (the channel is not read)")
nbr = ST.niche_block("zz_nostyle2", dict(jm_, options=dict(jm_["options"], niche_refs=[lk_])))
ok('composer build zz_nostyle2 --links "' + lk_ + '"' in nbr and "nichefinder channel" not in nbr,
   "channels to learn from given too: the composer measures them (the links path)")
nsm = NS.ns_id("niche:zz own running")
st_run = {"slug": "zz_nostyle2", "started": time.time(), "state": "running", "key": "niche:zz own running"}
w(os.path.join(U.DIR, nsm, "request.json"), {"id": nsm, "status": "study", "niche_study": st_run})
ok("nichefinder channel" not in ST.niche_block("zz_nostyle2", jm_), "... never read again once the study this video started runs")
shutil.rmtree(os.path.join(U.DIR, nsm), ignore_errors=True)

SCN_REL.LIST_ON, SCN_REL.TIMELINE_ON, SCN_REL.VERSUS_ON, SCN_REL.EXPLAIN_ON = SHIPPED_BEATS   # (RI3 release: back as shipped)
for k_, v_ in ENV_REL.items():
    if v_ is not None:
        os.environ[k_] = v_

# ======================================================================= the member's real files
ok((snap() if os.path.isdir(REAL_US) else set()) == BEFORE, "the real user_styles listing is unchanged")
ok((open(REAL_NS, "rb").read() if os.path.isfile(REAL_NS) else None) == NS_BEFORE, "the real niche index is unchanged")
shutil.rmtree(TMP, ignore_errors=True)
print()
if N["bad"]:
    print(f"FAILED {N['bad']} of {N['ok'] + N['bad']}:")
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print(f"ALL OK ({N['ok']} checks)")
