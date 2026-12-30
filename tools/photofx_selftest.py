"""Photo treatments ("photo fx", studio/photofx.py + studio/photofx_draw.py, 2026-12-03): the switch (YTA_PHOTOFX, default ON), the
plan record plan_gemini.finish writes, the chooser (the PLAIN rules, the video gate, the budget, the spacing, the caps, never the
same treatment twice running, the fit of each type, text that is never invented), render parts (frozen and fixed picks), the
geometry (40 px from every side, nothing under y 860, never above 1.15x), the drawing of the five types on both profiles (lite /
full), Fast export's reading of it, hf_build's page (the base still untouched, the roll-back, the page with the switch off byte for
byte, the subtitles above a treatment, the pop), the Premiere window "photo fx", the Fast export estimate and slice.

   .venv\\Scripts\\python.exe tools\\photofx_selftest.py     -> "ALL OK (N checks)" or every failed check
   (no network, no render; small projects in a temp folder, never in projects/; pictures made with PIL, picture infos injected)"""
import contextlib, hashlib, io, json, math, os, random, re, shutil, struct, sys, tempfile, time, types, wave

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
ENV0 = {k_: os.environ.pop(k_, None) for k_ in ("YTA_PHOTOFX", "YTA_NO_AUTO_SFX")}     # (the test sets the switch itself)
with contextlib.redirect_stdout(io.StringIO()):
    from studio import flags as FL, stillmotion as SM, stylekeys as SK, styles as ST, motion as M               # noqa: E402
    from studio import photofx as PX, photofx_draw as PD, hf_build as HB, premiere as PR, plan_gemini as PG     # noqa: E402
    from studio import fastx as FX, fastexport as FE, slice as SL, scenes as SCN                                # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what)


@contextlib.contextmanager
def env(**kv):
    """environment values for a block (None = not set), put back after it"""
    old = {k: os.environ.get(k) for k in kv}
    try:
        for k, v in kv.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        yield
    finally:
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


@contextlib.contextmanager
def patched(obj, name, value):
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


def quiet(fn, *a, **kw):
    """fn(...) with its prints kept -> (result, the log)"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        out = fn(*a, **kw)
    return out, buf.getvalue()


def seed_of(slug):
    return hashlib.sha256(("phx1|" + slug).encode("utf-8")).hexdigest()[:16]


def info(w, h, **kw):
    """a picture_info as stillmotion.picture_info gives it (injected: no picture is read by the chooser's checks)"""
    d = {"v": 1, "w": w, "h": h, "aspect": round(w / h, 3), "faces": [], "face_share": 0.0, "subject": [w // 4, h // 4, w // 2, h // 2],
         "subject_by": "energy", "kind": "photo"}
    d.update(kw)
    return d


LAND, SQUARE, DULL, SMALL = info(2400, 1600), info(1600, 1600), info(3840, 1920), info(1200, 800)
FACE = info(2400, 3200, faces=[[800, 600, 800, 800]], face_share=0.1975, subject=[560, 360, 1280, 1280], subject_by="face")
FILL = ["so", "we", "go", "on", "it", "is", "as", "to"]         # filler words: no capital, no digit - never a name, a number or a caption
TPL = {"type": "pill_label", "text": "Port"}


def words_for(dur, said=()):
    """a filler word every 0.5 s; said = [(start, "the words")]: those words, 0.4 s apart, instead of the fillers there"""
    out = [{"w": w, "s": round(t0 + 0.4 * j, 2), "e": round(t0 + 0.4 * j + 0.3, 2)} for t0, text in said for j, w in enumerate(text.split())]
    busy = [(w["s"] - 0.45, w["e"] + 0.15) for w in out]
    t, i = 0.2, 0
    while t < dur - 0.3:
        if not any(a < t < b for a, b in busy):
            out.append({"w": FILL[i % len(FILL)], "s": round(t, 2), "e": round(t + 0.3, 2)})
        t += 0.5
        i += 1
    return sorted(out, key=lambda w: w["s"])


class Vid:
    """a video for the chooser: n photo shots (beat detail; a 2400x1600 picture, then a square one, in turn - a frame fits the one, a
    print the other), `step` s apart, a style plan with the record"""

    def __init__(self, n, step=4.0, slug="phx_fix", profile="lite", **plan):
        self.step, self.said, self.w = step, [], None
        self.shots = [{"id": i + 1, "start": round(step * i, 3), "kind": "image", "overlays": [], "beat": "detail", "must_show": "x",
                       "queries": [f"topic{chr(97 + i % 26)}{chr(97 + i // 26)} view"]} for i in range(n)]
        self.reg = {str(i + 1): {"kind": "image", "file": f"media/{i + 1}.jpg"} for i in range(n)}
        self.infos = {f"media/{i + 1}.jpg": (SQUARE if i % 2 else LAND) for i in range(n)}
        self.plan = {"motion": True, "theme": "documentary", "cuts_only": True, "ms_marked": True,
                     "photofx": {"v": 1, "seed": seed_of(slug), "profile": profile}, **plan}

    def r(self, i):
        return self.reg[str(self.shots[i]["id"])]

    def pic(self, i, inf):
        self.infos[self.r(i)["file"]] = inf

    def clip(self, i):
        self.shots[i].update(kind="video")
        self.shots[i].pop("beat", None)
        self.reg[str(self.shots[i]["id"])] = {"kind": "video", "file": f"media/{self.shots[i]['id']}.mp4"}

    def say(self, i, text, at=0.8):
        self.said.append((self.shots[i]["start"] + at, text))

    def words(self):
        if self.w is None:
            self.w = words_for(self.shots[-1]["start"] + self.step, self.said)
        return self.w

    def run(self, **kw):
        return PX.assign(self.shots, self.reg, self.plan, os.path.join("projects", "_none"), words=self.words(),
                         info_of=lambda r: self.infos.get(r.get("file")), **kw)

    def copy(self):
        v = Vid.__new__(Vid)
        v.step, v.said, v.w, v.infos = self.step, list(self.said), None, dict(self.infos)
        v.shots, v.reg, v.plan = (json.loads(json.dumps(x)) for x in (self.shots, self.reg, self.plan))
        return v

    def fx(self):
        return {i: s["photofx"] for i, s in enumerate(self.shots) if isinstance(s.get("photofx"), dict)}

    def dump(self):
        return json.dumps(self.shots, sort_keys=True)

    def stretch(self, i, length):
        """shot i lasts `length` s (every later shot moves with it)"""
        d = length - (self.shots[i + 1]["start"] - self.shots[i]["start"])
        for s in self.shots[i + 1:]:
            s["start"] = round(s["start"] + d, 3)


def photo(v, i):
    """the fixture's own count of its photos (not the chooser's test): a picture file of its own, drawn full frame"""
    s, r = v.shots[i], v.r(i) if str(v.shots[i]["id"]) in v.reg else {}
    return bool(s["kind"] == "image" and r.get("file") and r.get("kind") != "video" and r.get("platform") != "web"
                and not r.get("portrait") and not r.get("ai") and not s.get("layout") and not s.get("hud"))


def limits(v):
    """(P, N, share, total) by spec 3.6, from the fixture itself"""
    n = len(v.shots)
    P = sum(photo(v, i) for i in range(n))
    total = max([v.shots[-1]["start"]] + [w["e"] for w in v.words()])
    share = 0.18 + 0.14 * max(0.0, min(1.0, (P / n - 0.35) / 0.40))
    return P, min(int(math.floor(share * P + 0.5)), int(math.floor(3.0 * total / 60.0))), share, total


def texty(p):
    return p["type"] in ("bignum", "nametag") or bool(p.get("text"))


def broken(v):
    """the pacing rules of spec 3.6 the video's picks break ([] = every one holds)"""
    P, Nb, _share, _total = limits(v)
    fx = v.fx()
    idx = sorted(fx)
    st, ty = [v.shots[i]["start"] for i in idx], [fx[i]["type"] for i in idx]
    c = lambda *t: sum(x in t for x in ty)
    g = max(2, -(-4 * Nb // 10))
    tx = [v.shots[i]["start"] for i in idx if texty(fx[i])]
    nm = [str(fx[i]["text"]["name"]).casefold() for i in idx if fx[i]["type"] == "nametag"]
    bad = []
    if len(idx) > Nb:
        bad.append(f"budget {len(idx)} > {Nb}")
    if any(idx[k + 1] - idx[k] < 3 or st[k + 1] - st[k] < 8.0 - 1e-9 for k in range(len(idx) - 1)):
        bad.append("spacing")
    if any(st[k + 3] - st[k] < 60.0 for k in range(len(st) - 3)):
        bad.append("4 in 60 s")
    if sum(t < 60.0 for t in st) > 1:
        bad.append("2 in the first minute")
    if any(t < 12.0 for t in st):
        bad.append("before 12 s")
    if any(a == b for a, b in zip(ty, ty[1:])):
        bad.append("twice running")
    if (c("bignum") > max(2, P // 25) or c("twoup") > max(1, P // 20) or c("nametag") > max(1, P // 15) or c("frame") > g
            or c("print") > g or c("frame", "print") > max(2, -(-6 * Nb // 10))):
        bad.append(f"caps {[(t, c(t)) for t in PX.TYPES]} of P {P} N {Nb}")
    if any(b - a < 20.0 - 1e-9 for a, b in zip(tx, tx[1:])):
        bad.append("texts under 20 s apart")
    if len(nm) != len(set(nm)):
        bad.append("a name tagged twice")
    return bad


NAMES = ("Maria Lopez", "Captain Okafor", "Henrik Dahl")


def rnd(seed, n=None):
    """a random plan of 8-160 shots: clips, photos of every shape and beat, graphics rows, spoken numbers / names / captions, pairs"""
    R = random.Random(seed)
    v = Vid(n or R.randint(8, 160), slug=f"phx_r{seed}")
    t = 0.0
    for i, s in enumerate(v.shots):
        s["start"] = round(t, 2)
        t += R.choice((2.5, 3.5, 4.0, 4.0, 4.0, 5.0, 6.5, 9.5))
    v.step = 4.0
    for i, s in enumerate(v.shots):
        u = R.random()
        if u < 0.22:
            v.clip(i)
            continue
        v.pic(i, R.choice((LAND, LAND, SQUARE, SQUARE, DULL, SMALL, FACE, info(900, 1800))))
        s["beat"] = R.choice(("detail", "detail", "reveal", "place", "calm", "quote", "name", "compare", None))
        if s["beat"] is None:
            del s["beat"]
        if u < 0.27:
            s["template"] = dict(TPL)
        elif u < 0.32:
            s["overlays"] = [{"type": "lower_third", "text": "Capt. X"}]
        elif u < 0.35:
            s["kind"] = "screenshot"
        elif u < 0.38:
            s["kind"] = "card"
            v.reg.pop(str(s["id"]))
        elif u < 0.52:
            v.say(i, R.choice(("40 feet", "$11.2 million", "300", "85% of them", "1998 and 12 knots")))
        elif u < 0.62:
            nm = R.choice(NAMES)
            s.update(beat="name", must_show=nm + " portrait")
            v.pic(i, FACE)
            v.say(i, "then " + nm + " spoke")
        elif u < 0.78:
            s["must_show"] = R.choice(("Rusty harbour crane", "The old lighthouse photo", "Engine room 2"))
            v.say(i, s["must_show"].lower().replace(" photo", ""))
        elif u < 0.90 and i:
            s["beat"] = "compare"
            s["queries"] = [v.shots[i - 1]["queries"][0]]
    return v


def spoken(v, i, lo=0.0, hi=0.5):
    """the words said over shot i (and the one after them: a number's unit), one casefolded text"""
    a = v.shots[i]["start"]
    b = v.shots[i + 1]["start"] if i + 1 < len(v.shots) else 1e9
    ws = v.words()
    k = [j for j, w in enumerate(ws) if a - lo <= w["s"] < b + hi]
    return " ".join(w["w"] for w in ws[k[0]:k[-1] + 2]).casefold() if k else ""


def invented(v):
    """every text of a pick that is not a piece of its shot's own must_show / spoken words (spec 3.7: never invented)"""
    bad = []
    for i, p in v.fx().items():
        for key, val in (p.get("text") or {}).items():
            if key == "at" or val == "":
                continue
            j = i - 1 if key == "l" else i
            own = str(v.shots[j].get("must_show") or "").casefold() if key in ("cap", "l", "r") else spoken(v, i)
            if str(val).casefold() not in own:
                bad.append((v.shots[i]["id"], key, val))
    return bad


# ------------------------------------------------------------------ 1. the switch
print("the switch (studio/flags.py):")
with env(YTA_PHOTOFX=None):
    ok(FL.photofx() is True and FL.PHOTOFX_DEFAULT is True and PX.on() is True, "YTA_PHOTOFX not set: photo treatments are ON")
off = []
for val in ("0", "off", "false", "no", " OFF "):
    with env(YTA_PHOTOFX=val):
        off.append(FL.photofx() or PX.on())
with env(YTA_PHOTOFX="1"):
    on1 = FL.photofx()
with env(YTA_PHOTOFX="on"):
    on1 = on1 and FL.photofx()
ok(not any(off) and on1 is True, "YTA_PHOTOFX=0 / off / false / no turns them off, 1 / on turns them on")

# ------------------------------------------------------------------ 2. the plan record
print("the plan record (photofx.record):")
DOC = ST.get("documentary")


def style_plan(**kw):
    """a catalog style's plan keys as plan_gemini.finish sets them"""
    return {"subject": "the harbour", **ST.BASE_PLAN, **DOC.get("plan", {}), "theme": DOC["theme"], "style": DOC["id"], "commentary": False, **kw}


rec = PX.record("phx_rec", style_plan())
ok(isinstance(rec, dict) and set(rec) == {"v", "seed", "profile"} and rec["v"] == 1 and rec["profile"] in ("lite", "full"),
   f'a catalog style plan gets {{"v": 1, "seed", "profile"}} ({rec})')
ok(bool(rec) and rec["seed"] == seed_of("phx_rec") and PX.record("phx_other", style_plan())["seed"] == seed_of("phx_other") != rec["seed"]
   and re.fullmatch(r"[0-9a-f]{16}", rec["seed"]) is not None, 'the seed = sha256("phx1|" + slug)[:16] - the same on every PC')
with patched(SCN, "_lite", lambda *a, **k: True):
    lite_rec = PX.record("phx_rec", style_plan())
with patched(SCN, "_lite", lambda *a, **k: False):
    full_rec = PX.record("phx_rec", style_plan())
ok(bool(lite_rec) and bool(full_rec) and lite_rec["profile"] == "lite" and full_rec["profile"] == "full",
   "the profile is frozen from scenes._lite(): lite on a small PC, else full")
with env(YTA_PHOTOFX="0"):
    rec_off = PX.record("phx_rec", style_plan())
none = {"switch off": rec_off, "no motion": PX.record("phx_rec", style_plan(motion=False)),
        "cuts_only false": PX.record("phx_rec", style_plan(cuts_only=False)), "commentary": PX.record("phx_rec", style_plan(commentary=True)),
        "a GTA style": PX.record("phx_rec", style_plan(style=ST.GTA_STYLES[0])), "icons": PX.record("phx_rec", style_plan(icons=True)),
        "word_captions": PX.record("phx_rec", style_plan(word_captions=True)),
        "still_moves cycle": PX.record("phx_rec", style_plan(still_moves="cycle")),
        "photofx false": PX.record("phx_rec", style_plan(photofx=False)), "no theme": PX.record("phx_rec", style_plan(theme=None))}
ok(all(x is None for x in none.values()), f"no record for: {', '.join(none)} ({[k for k, x in none.items() if x is not None]})")

# ------------------------------------------------------------------ 6-8. off = untouched; the same picks every time
print("the chooser (photofx.assign): off paths, determinism:")
base = Vid(40)
n0 = base.run()
fx0 = base.fx()
ok(n0 == len(fx0) > 0 and all(PX.picked(p) and p["type"] in PX.TYPES and isinstance(p["fit"], int) and p["fit"] >= 55
                              and re.fullmatch(r"\w+ beat, still \d+ of a run of \d+, fit \d+", p["by"]) for p in fx0.values()),
   f'40 photos: {n0} get a treatment, each pick says why ("by") and its fit ({sorted(fx0)})')
was = base.dump()
offs = {}
with env(YTA_PHOTOFX="0"):
    v = base.copy()
    offs["the switch off"] = (v.run(), v.dump())
for label, val in (("no record", None), ('"photofx": false', False), ('{"v": 2}', {"v": 2}), ('{"v": true}', {"v": True})):
    v = base.copy()
    if val is None:
        v.plan.pop("photofx")
    else:
        v.plan["photofx"] = val
    offs[label] = (v.run(), v.dump())
ok(all(x == (0, was) for x in offs.values()),
   f"{', '.join(offs)}: assign returns 0 and the shots are byte-identical, the picks already there included "
   f"({[k for k, x in offs.items() if x != (0, was)]})")
for label, key, val in (("no motion", "motion", False), ("cuts_only false", "cuts_only", False), ("the old still cycle", "still_moves", "cycle")):
    v = base.copy()
    v.plan[key] = val
    offs[label] = (v.run(), v.dump())
ok(all(offs[k] == (0, was) for k in ("no motion", "cuts_only false", "the old still cycle")), "  ... and with no motion / no clean cuts / the cycle")
a, b = Vid(40), Vid(40)
a.run(), b.run()
again = a.copy()
again.run()
ok(a.dump() == b.dump() == was and again.dump() == was, "the same plan + pictures + words: the same picks; assign on its own output changes nothing")
other = Vid(40, slug="phx_other_video")
other.run()
ok(other.fx() and {i: p["type"] for i, p in other.fx().items()} != {i: p["type"] for i, p in fx0.items()},
   f"another video's seed: other picks on the same shots ({sorted(other.fx())} / {sorted(fx0)})")
hand = Vid(40)
hand.plan["photofx"] = {"v": 1}
nh, nh2 = hand.run(), hand.copy().run()
ok(nh > 0 and nh == nh2, 'a hand record {"v": 1} alone works (its seed from the project\'s name)')
nv = Vid(40)
nv.plan["photofx"]["never"] = ["frame"]
nv.run()
ok(nv.fx() and "frame" not in {p["type"] for p in nv.fx().values()} and "frame" in {p["type"] for p in fx0.values()},
   'the record "never": ["frame"] - no frame is offered in this video')

# ------------------------------------------------------------------ 9. the PLAIN rules, one fixture each
print("the PLAIN rules (spec 3.3) - a shot the chooser treats, then the same shot with one thing changed:")
T = next(i for i in sorted(fx0) if 6 <= i <= 33)       # a treated shot with room around it
sh = lambda v, i: v.shots[i]
RULES = [
    ("a template", lambda v: sh(v, T).update(template=dict(TPL))),
    ("a text overlay", lambda v: sh(v, T).update(overlays=[{"type": "lower_third", "text": "Capt. X"}])),
    ("an icon overlay (a sticker)", lambda v: sh(v, T).update(overlays=[{"type": "icon", "file": "anchor.png"}])),
    ("a card of its own", lambda v: sh(v, T).update(card={"text": "The port"})),
    ("a layout of its own", lambda v: sh(v, T).update(layout="inset")),
    ("a url", lambda v: sh(v, T).update(url="https://example.com/page")),
    ("a burn", lambda v: sh(v, T).update(burn=True)),
    ('a transition "whip"', lambda v: sh(v, T).update(transition="whip")),
    ("a movement of its own", lambda v: sh(v, T).update(movement="zoom_in")),
    ("kind screenshot", lambda v: sh(v, T).update(kind="screenshot")),
    ("a web source", lambda v: v.r(T).update(platform="web")),
    ("a flagged portrait", lambda v: v.r(T).update(portrait=True)),
    ("an AI picture", lambda v: v.r(T).update(ai=True)),
    ("a HUD shot", lambda v: sh(v, T).update(hud=True)),
    ("a document picture", lambda v: v.pic(T, info(2400, 1600, kind="document"))),
    ("beat document", lambda v: sh(v, T).update(beat="document")),
    ("an unreadable picture", lambda v: v.pic(T, None)),
    ("a text held over it from an earlier shot", lambda v: sh(v, T - 2).update(
        overlays=[{"type": "lower_third", "text": "Capt. X", "span": True, "at": 0.5, "dur": 9.0}])),
    ("a template on the shot before", lambda v: sh(v, T - 1).update(template=dict(TPL))),
    ("a template on the next shot", lambda v: sh(v, T + 1).update(template=dict(TPL))),
    ("a template that started 8 s before it", lambda v: sh(v, T - 2).update(template=dict(TPL))),
    ("a card before it", lambda v: (sh(v, T - 1).update(kind="card"), v.reg.pop(str(sh(v, T - 1)["id"])))),
    ("a neighbour without a file", lambda v: v.r(T + 1).pop("file")),
    ("a length under 3 s", lambda v: v.stretch(T, 2.5)),
    ("a length over 9 s", lambda v: v.stretch(T, 9.5)),
    ("a soft cut into the next shot", lambda v: sh(v, T + 1).update(transition="fade")),
    ("a burn into the next shot", lambda v: sh(v, T + 1).update(burn=True)),
    ("a clip as its source", lambda v: v.clip(T)),
]
for label, change in RULES:
    v = Vid(40)
    change(v)
    v.run()
    ok(T in fx0 and T not in v.fx(), f"{label}: shot {T + 1} stays plain")
ok(0 not in fx0 and 39 not in fx0 and all(base.shots[i]["start"] >= 12.0 for i in fx0), "never the first shot, the last shot or a shot before 12 s")
early = Vid(40)
for i in range(3, 40):                                 # (only the first three shots could fit: they are the ones never treated)
    early.pic(i, DULL)
    early.shots[i].pop("beat")
early.run()
late = early.copy()
for i in range(3):
    late.pic(i, DULL)
late.pic(8, LAND)
late.shots[8]["beat"] = "detail"
late.run()
ok(early.fx() == {} and list(late.fx()) == [8], "  ... (a video whose only fitting photos start before 12 s gets none; the same photo at 32 s is treated)")
mixv = Vid(40, cut_mix="dissolves")
mixv.run()
m10 = Vid(40, cut_mix={"cut": 0.9, "dissolve": 0.1})
g10 = SK.cut_grammar(m10.plan, m10.shots, log=None)
soft = {i for i, s in enumerate(m10.shots) if (g10.get(s["id"]) or ("cut",))[0] == "dissolve"}
m10.run()
ok(mixv.fx() == {} and soft and m10.fx() and not set(m10.fx()) & (soft | {i - 1 for i in soft}),
   f"a style's dissolves (cut_mix): no treatment on a shot a dissolve leads into or out of - all dissolves: none; 1 in 10 "
   f"(into shots {sorted(i + 1 for i in soft)}): treated {sorted(i + 1 for i in m10.fx())}")

# ------------------------------------------------------------------ 10. graphic rows are never touched
print("a mixed 160-shot plan:")
big = rnd(1000, n=160)
was_all = [json.dumps(s, sort_keys=True) for s in big.shots]
rows = [i for i, s in enumerate(big.shots) if s.get("template") or s.get("overlays") or s["kind"] in ("screenshot", "card", "video")]
kinds = {k: sum(1 for i in rows if (big.shots[i].get(k) if k in ("template", "overlays") else big.shots[i]["kind"] == k))
         for k in ("template", "overlays", "screenshot", "card", "video")}
big.run()
ok(all(kinds.values()) and big.fx() and all(json.dumps(big.shots[i], sort_keys=True) == was_all[i] for i in rows),
   f"every template / overlay / screenshot / card / clip row is byte-identical after assign ({kinds}; {len(big.fx())} photos treated)")
ok(all(json.dumps({k: x for k, x in s.items() if k != "photofx"}, sort_keys=True) == w for s, w in zip(big.shots, was_all))
   and all(set(p) <= {"type", "by", "fit", "v", "text", "pair"} for p in big.fx().values()),
   'a pick is its own key "photofx" (type, by, fit, v, text, pair): no movement, beat, layout or template is written or changed')

# ------------------------------------------------------------------ 11. the video gate
print("the video gate:")


def few(photos, urls=0):
    """24 shots: `photos` photos from shot 4 on, the rest clips; `urls` of the photos carry a url (never a candidate)"""
    v = Vid(24)
    for i in list(range(3)) + list(range(3 + photos, 24)):
        v.clip(i)
    for i in range(4, 4 + urls):
        v.shots[i]["url"] = "https://example.com"
    v.run()
    return len(v.fx())


ok(few(9) == 0 and few(10) > 0, f"9 photos in the video: none treated; 10: {few(10)}")
ok(few(13, urls=8) == 0 and few(13, urls=7) > 0, f"5 candidates left after the PLAIN rules: none treated; 6: {few(13, urls=7)}")

# ------------------------------------------------------------------ 12-17. the budget, the spacing, the caps
print("pacing (spec 3.6):")
ab = Vid(158, slug="phx_ab")                           # the A/B video's shape: 119 photos of 158 shots
for i in range(3, 158, 4):
    ab.clip(i)
for i in range(5, 158, 9):
    if ab.shots[i]["kind"] == "image":
        ab.say(i, "40 feet")
ab.run()
P_, N_, share_, total_ = limits(ab)
ok(P_ == 119 and abs(share_ - 0.32) < 1e-9 and N_ == min(38, int(3 * total_ // 60)) and 0 < len(ab.fx()) <= N_
   and (P_ - len(ab.fx())) / P_ >= 0.68,
   f"158 shots / 119 photos: {len(ab.fx())} treated <= min(round(0.32 x 119) = 38, 3 a minute = {int(3 * total_ // 60)}); "
   f"{(P_ - len(ab.fx())) / P_:.0%} of the photos stay plain")
ok(not broken(ab), f"  ... 3 shots and 8 s apart, 3 in 60 s, 1 in the first minute, none before 12 s, the caps, texts 20 s apart {broken(ab)}")
plans = [rnd(k) for k in range(60)]
for v in plans:
    v.run()
bad = {k: broken(v) for k, v in enumerate(plans) if broken(v)}
seen = {}
for v in plans + [big, ab]:
    for p in v.fx().values():
        seen[p["type"]] = seen.get(p["type"], 0) + 1
ok(set(seen) == set(PX.TYPES), f"60 random plans of 8-160 shots: all five treatments are used ({seen})")
ok(not [b for b in bad.values() if "spacing" in b], "  ... no two treated photos under 3 shots or 8 s apart")
ok(not [b for b in bad.values() if set(b) & {"4 in 60 s", "2 in the first minute", "before 12 s"}],
   "  ... at most 3 in every 60 s, 1 in the first minute, none before 12 s")
ok(not [b for b in bad.values() if "twice running" in b] and "twice running" not in broken(big), "  ... never the same treatment twice running")
ok(not bad and not broken(big), f"  ... the budget, the caps of every type, texts 20 s apart, one name tag a name {dict(list(bad.items())[:3])}")
ok(sum(len(v.fx()) for v in plans) >= 60 and all(len(v.fx()) <= limits(v)[1] for v in plans),
   f"  ... ({sum(len(v.fx()) for v in plans)} treated photos in all: the rules are really tested)")
gen = Vid(120, slug="phx_generic")
gen.run()
_, Ng, _, _ = limits(gen)
ok(Ng >= 20 and 2 <= len(gen.fx()) <= max(2, -(-6 * Ng // 10)) < Ng and {p["type"] for p in gen.fx().values()} <= {"frame", "print"},
   f"only frames and prints fit: {len(gen.fx())} treated <= ceil(0.6 x {Ng}) - the budget is not filled with generic cards")

# ------------------------------------------------------------------ 18. the fit of each type
print("the fit of each type (a matching picture, then a near miss):")


def probe(inf, beat=None, say=None, at=1.0, T=8, pre=None, **shot):
    """16 dull photos (nothing fits them; shot 7 a clip, so shot 9 is the 2nd photo of its run), 5 s each; shot 9 gets this picture /
    beat / these keys / spoken words -> its pick"""
    v = Vid(16, step=5.0, slug="phx_probe")
    for i in range(16):
        v.pic(i, DULL)
        v.shots[i].pop("beat")
    v.clip(T - 2)
    v.pic(T, inf)
    v.shots[T].update(shot)
    if beat:
        v.shots[T]["beat"] = beat
    if say:
        v.say(T, say, at)
    if pre:
        pre(v)
    v.run()
    return v.shots[T].get("photofx") or {}


typ = lambda p: p.get("type")
ok(probe(DULL) == {} and probe(DULL, "detail") == {}, "a sharp wide photo with nothing said about it: plain")
ok(typ(probe(LAND, "detail")) == "frame" and typ(probe(info(1760, 1600), "detail")) != "frame"
   and typ(probe(info(1056, 704), "detail")) != "frame" and typ(probe(info(1080, 720), "detail")) == "frame",
   "frame: aspect 1.2-2.1 and 1080 px wide or more (1.1 and 1056 px: no frame)")
ok(typ(probe(SQUARE, "detail")) == "print" and probe(info(900, 1800), "detail") == {} and typ(probe(info(1100, 1800), "detail")) == "print",
   "print: aspect 0.6-1.9 (0.5: no print)")
ok(typ(probe(info(2704, 1600), "detail")) == "frame" and probe(info(2736, 1600), "detail") == {},
   "a sharp 16:9 photo stays full frame (aspect 1.69: a frame; 1.71: plain)")
ok(typ(probe(SMALL, "calm")) == "print" and probe(LAND, "calm") == {}, "a low-resolution photo is helped onto a card (1200x800: a print; 2400x1600: plain)")
PAIR = lambda v: v.shots[7].update(queries=["harbour crane lifting"])
two = probe(DULL, "compare", pre=PAIR, queries=["harbour crane container"])
ok(typ(two) == "twoup" and two.get("pair") == {"id": 8, "file": "media/8.jpg"} and two["fit"] == 76,
   f"twoup: a compare beat beside the photo before it of the same subject - its pair is that shot ({two.get('pair')})")
ok(probe(DULL, "compare", pre=lambda v: (PAIR(v), v.r(8).update(file="media/8.jpg")), queries=["harbour crane container"]) == {}
   and probe(DULL, "compare", pre=PAIR, queries=["old lighthouse keeper"]) == {}
   and probe(DULL, "compare", pre=lambda v: (PAIR(v), v.shots[7].update(url="https://example.com")), queries=["harbour crane container"]) == {}
   and probe(DULL, "detail", pre=PAIR, queries=["harbour crane container"]) == {}
   and probe(DULL, "compare", pre=lambda v: (PAIR(v), v.pic(7, info(700, 500))), queries=["harbour crane container"]) == {},
   "  ... never with the same file, another subject, a previous shot that is not a bare photo, no compare beat or a small picture")
NAME = dict(must_show="Maria Lopez at the old harbour office door", say="then Maria Lopez spoke up", at=1.2)
tag = probe(FACE, "name", **NAME)
ok(typ(tag) == "nametag" and tag.get("text") == {"name": "Maria Lopez", "at": 1.6} and tag["fit"] == 82,
   f"nametag: a name beat, one face, the name the narrator says and the plan names ({tag.get('text')})")
ok(typ(probe(info(1200, 1600), "name", **NAME)) != "nametag"
   and typ(probe(info(1200, 1600, faces=[[100, 300, 300, 300], [500, 300, 300, 300]], face_share=0.11,
                      subject_by="face"), "name", **NAME)) != "nametag"
   and typ(probe(FACE, "name", must_show=NAME["must_show"])) != "nametag"
   and typ(probe(FACE, "name", must_show="the harbour office", say="then Maria Lopez spoke up", at=1.2)) != "nametag"
   and typ(probe(FACE, "quote", **NAME)) != "nametag",
   "  ... never without a face, with 3 faces, with a name nobody says, a name the plan does not name, or no name beat")
num = probe(DULL, "detail", say="40 feet")
ok(typ(num) == "bignum" and num.get("text") == {"num": "40", "unit": "feet", "at": 1.0} and num["fit"] == 82,
   f"bignum: the one number said over the shot, with its unit ({num.get('text')})")
ok(probe(DULL, "detail", say="40 feet and 12 knots") == {} and probe(DULL, "detail", say="1998") == {}
   and probe(DULL, "detail", say="40 feet", at=3.6) == {} and probe(DULL, "detail", say="forty feet") == {}
   and probe(DULL, "quote", say="40 feet") == {} and (probe(DULL, "detail", say="in 1998 $11.2 million").get("text") or {}).get("num") == "$11.2",
   "  ... never with two numbers, a year alone, a number in the last 1.6 s, a spelled-out number or a quote beat (a year beside it is not counted)")

# ------------------------------------------------------------------ 19-20. the text: never invented, never cut
print("the text:")
CAPW = [{"w": w, "s": 40.5 + 0.4 * j, "e": 40.8 + 0.4 * j} for j, w in enumerate("the rusty harbour crane 57 lifts".split())]
cap = lambda must, plan=None, **row: PX.caption({"must_show": must, **row}, CAPW, 40.0, 45.0, {"ms_marked": True} if plan is None else plan, 5, 34)
ok(cap("Rusty harbour crane") == "Rusty harbour crane" and cap("Rusty harbour crane photo") == "Rusty harbour crane"
   and cap("Harbour crane 57") == "Harbour crane 57", "a caption = the planner's own must_show, said by the narrator (a trailing 'photo' dropped)")
nocap = {"an ms_search row": cap("Rusty harbour crane", ms_search=True), "an ms_parent row": cap("Rusty harbour crane", ms_parent=3),
         "a plan without ms_marked": cap("Rusty harbour crane", plan={}), "under 60 % spoken": cap("Rusty lighthouse keeper"),
         "an unsaid digit": cap("Harbour crane 58"), "a search word (footage)": cap("Harbour crane footage"),
         "a 6-word must_show (never cut)": cap("The rusty harbour crane lifts containers"), "a <": cap("Rusty <b>harbour crane"),
         "35 characters (never cut)": cap("Rusty harbour crane harbourcraneharb"), "one word": cap("Harbour")}
ok(all(x is None for x in nocap.values()), f"no caption from: {', '.join(nocap)} ({[k for k, x in nocap.items() if x is not None]})")
CAP = dict(must_show="Rusty harbour crane", say="the rusty harbour crane")
capd = probe(LAND, "detail", **CAP)
ok(typ(capd) == "frame" and capd.get("text") == {"cap": "Rusty harbour crane"} and capd["fit"] == 67
   and "text" not in probe(LAND, "detail", must_show="Rusty harbour crane"),
   "a frame takes the caption when the narrator says it (+10), and goes without it when he does not")
capw = probe(LAND, "detail", pre=lambda v: v.plan.update(caption_words=6), **CAP)
ok(typ(capw) == "frame" and "text" not in capw, 'a plan with "caption_words" (long subtitle lines): the frame has no caption')
labels = probe(DULL, "compare", pre=lambda v: (PAIR(v), v.shots[7].update(must_show="Old wooden crane"), v.say(7, "an old wooden crane")),
               queries=["harbour crane container"], must_show="New steel crane", say="a new steel crane")
ok(typ(labels) == "twoup" and labels.get("text") == {"l": "Old wooden crane", "r": "New steel crane"} and labels["fit"] == 84 and "text" not in two,
   f"a two-up's labels: each shot's own caption, both or none ({labels.get('text')})")
loose = [x for v in plans + [big, ab] for x in invented(v)]
texts = sum(1 for v in plans + [big, ab] for p in v.fx().values() if p.get("text"))
ok(texts >= 20 and not loose, f"{texts} picks with text in the random plans: every caption / label / name / number / unit is a piece of its own "
                              f"shot's must_show or spoken words {loose[:3]}")
ok(PX.spoken_name({"must_show": "Maria Lopez"}, words_for(50, [(41.2, "then Maria Lopez spoke up")]), 40.0, 45.0)
   == ("Maria Lopez", 1.6) and PX.spoken_number(words_for(50, [(41.0, "about 85% of them")]), 40.0, 45.0) == ("85%", "", 1.4)
   and PX.same_subject({"queries": ["harbour crane lifting"]}, {"queries": ["harbour crane container"]}, [], ((35.0, 40.0), (40.0, 45.0))) is True
   and PX.same_subject({"queries": ["harbour crane lifting"]}, {"queries": ["old lighthouse keeper"]}, [], ((35.0, 40.0), (40.0, 45.0))) is False,
   "spoken_name / spoken_number / same_subject answer for one shot's span (the public helpers)")

W2 = lambda text: [{"w": w, "s": 40.5 + 0.4 * j, "e": 40.8 + 0.4 * j} for j, w in enumerate(text.split())]
cap2 = lambda must, said: PX.caption({"must_show": must}, W2(said), 40.0, 45.0, {"ms_marked": True}, 5, 34)
RUN2 = [{"name": "Dirona", "s": 41.0, "words": ["Dirona"]}, {"name": "James Hamilton", "s": 42.0, "words": ["James", "Hamilton"]}]
ok(cap2("The winning shot", "the winning shot was his") == "The winning shot"
   and cap2("Rusty harbour crane photo", "the rusty harbour crane lifts") == "Rusty harbour crane"
   and PX.spoken_number(PX._clean(W2("only .5 percent left")), 40.0, 45.0) is None
   and PX.spoken_number(PX._clean(W2("only 40 percent left")), 40.0, 45.0) == ("40", "percent", 0.9)
   and PX._name({"must_show": "James Hamilton aboard Dirona"}, RUN2, 40.0, 45.0) is None
   and PX._name({"must_show": "James Hamilton"}, RUN2, 40.0, 45.0) == ("James Hamilton", 2.0),
   "a spoken last word of a caption stays (\"The winning shot\"), an unspoken media label goes; \".5 percent\" is never shown as 5; two "
   "different matching names over one face: no name tag")

# ------------------------------------------------------------------ 21. render parts: frozen picks, hand picks, fixed shots
print("render parts (frozen picks, hand picks, fixed shots):")
part = ab.copy()
frozen = part.dump()
n_part = part.run(repick=False)
bare = ab.copy()
for s in bare.shots:
    s.pop("photofx", None)
ok(n_part == len(ab.fx()) and part.dump() == frozen and bare.run(repick=False) == 0 and bare.fx() == {},
   "repick=False (a render part): the frozen picks are kept as written and none is added")
gone = ab.copy()
g_i = sorted(gone.fx())[1]
gone.shots[g_i]["template"] = dict(TPL)
gone.run(repick=False)
ok(g_i not in gone.fx() and len(gone.fx()) == len(ab.fx()) - 1, "  ... but a frozen pick on a shot that got a template since is dropped")
HAND = {"type": "print", "v": {"tilt": 2.5}}
hv = Vid(40)
hv.shots[T + 1]["photofx"] = dict(HAND)
n_h = hv.run()
ok(hv.shots[T + 1]["photofx"] == HAND and n_h == len(hv.fx()) >= 2 and T not in hv.fx() and not broken(hv)
   and all(abs(i - (T + 1)) >= 3 for i in hv.fx() if i != T + 1),
   f"a hand pick (no \"by\") is kept as written and counted as a neighbour: shot {T + 1}, treated before, now stays plain beside it")
src = ab.copy()
src.plan["photofx"]["seed"] = seed_of("phx_another_seed")
for s in src.shots:
    s.pop("photofx", None)
src.run()                                              # (another pass's picks: the built parts' pages)
third = len(ab.shots) // 3
fixed = {s["id"] for s in src.shots[:third]}
fv = ab.copy()
for i, s in enumerate(fv.shots):
    s.pop("photofx", None)
    if i < third and i in src.fx():
        s["photofx"] = json.loads(json.dumps(src.fx()[i]))
keep = {i: json.dumps(p, sort_keys=True) for i, p in fv.fx().items()}
fv.run(fixed=fixed)
ok(len(keep) >= 3 and all(json.dumps(fv.shots[i].get("photofx"), sort_keys=True) == p for i, p in keep.items())
   and not [i for i in fv.fx() if i < third and i not in keep] and len(fv.fx()) > len(keep) and not broken(fv),
   f"a third of the shots fixed (built parts): their {len(keep)} picks are unchanged, none is added there, and every rule holds across "
   f"fixed + new picks ({len(fv.fx())} in all) {broken(fv)}")

# ------------------------------------------------------------------ 22. the still moves do not see the picks
with_fx, without = ab.copy(), ab.copy()
for s in without.shots:
    s.pop("photofx", None)
for v in (with_fx, without):
    SM.assign(v.shots, v.reg, v.plan, os.path.join("projects", "_none"), info_of=lambda r, v=v: v.infos.get(r.get("file")))
mv = lambda v: [json.dumps(s.get("movement"), sort_keys=True) for s in v.shots]
after = with_fx.copy()
for s in after.shots:
    s.pop("photofx", None)
after.run()
ok(mv(with_fx) == mv(without) and sum(1 for s in without.shots if s.get("movement")) >= 100,
   "stillmotion.assign gives the same movements with and without photo treatments on the shots")
ok({i: p["type"] for i, p in after.fx().items()} == {i: p["type"] for i, p in ab.fx().items()},
   "  ... and the picker's own movements on the shots do not change the treatments")

# ------------------------------------------------------------------ 40. cost
cost = rnd(1000, n=160)
cost.words()
cost.run()
t_0 = time.perf_counter()
cost.run()
took = time.perf_counter() - t_0
ok(took < 0.5, f"assign on 160 shots with cached picture infos: {took:.3f} s (under 0.5 s)")

# ------------------------------------------------------------------ 23. the geometry
print("the geometry (photofx_draw.layout): 1920x1080, 40 px from every side, nothing under y 860, never above 1.15x:")
LONG = "ABCDEFGHIJ ABCDEFGHIJ ABCDEFGHIJ AB"            # 34 characters: the longest frame caption


def lay(type_, inf, info_b=None, **pick):
    return PD.layout({"type": type_, "v": pick.pop("v", {}), **pick}, inf, info_b)


def inside(L):
    """every box (at rest, and at its largest: tilt + hold) and text line in the frame, above the subtitles; no picture above 1.15x"""
    rects = list(L["bounds"].values()) + [[t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"]] for t in L["texts"].values()]
    rects += [[b[0], b[1], b[0] + b[2], b[1] + b[3]] for tag, b in L["boxes"].items() if tag != "z"]     # (z = the full-frame scrim)
    return (bool(rects) and all(r[0] >= 39.5 and r[1] >= 39.5 and r[2] <= 1880.5 and r[3] <= 860.5 for r in rects)
            and all(0 < q["up"] <= SM.MAX_UP + 1e-6 for q in L["pics"].values()))


PAIRF = {"id": 3, "file": "media/b.jpg"}
LAYS = {"frame": [lay("frame", inf, v={"tilt": tilt, "enter": "left"}, **({"text": {"cap": cap_}} if cap_ else {}))
                  for inf in (info(1300, 1080), LAND, info(1920, 1080), info(2520, 1200), info(4000, 1000)) for tilt in (1.2, -1.2)
                  for cap_ in (None, LONG)],
        "print": [lay("print", inf, v={"tilt": tilt}, **({"text": {"cap": cap_}} if cap_ else {}))
                  for inf in (info(1200, 1600), SQUARE, LAND, info(1100, 1800)) for tilt in (2.5, -2.5) for cap_ in (None, "The old pier")],
        "twoup": [lay("twoup", a_, b_, pair=PAIRF, **t_) for a_, b_ in ((LAND, SQUARE), (DULL, info(1200, 1600)))
                  for t_ in ({}, {"text": {"l": "ABCDEFGHIJ ABCDEFGHIJ A", "r": "New steel crane"}})],
        "nametag": [lay("nametag", FACE, text={"name": nm_, "at": 1.2}) for nm_ in ("Maria Lopez", "ABCDEFGHIJ ABCDEFGHIJ ABCDE")]
        + [lay("nametag", info(3000, 2000, faces=[[100, 100, 300, 300]], subject_by="face", face_share=0.02), text={"name": "Jo", "at": 0})],
        "bignum": [lay("bignum", DULL, text={"num": n_, "unit": u_, "at": 1.0})
                   for n_, u_ in (("40", "feet"), ("$11.2", "million"), ("1,250,000", "horsepower"), ("85%", ""))]}
for type_, Ls in LAYS.items():
    ok(all(inside(L) and L["type"] == type_ for L in Ls), f"{type_}: {len(Ls)} layouts stay inside the frame above y 860 "
                                                         f"(lowest edge {max(L['bottom'] for L in Ls):.0f}), no picture above 1.15x")
centre = lambda L, tag: (L["boxes"][tag][0] + L["boxes"][tag][2] / 2, L["boxes"][tag][1] + L["boxes"][tag][3] / 2)
f_cap, f_bare = lay("frame", LAND, text={"cap": "Rusty harbour crane"}), lay("frame", LAND)
ok(centre(f_cap, "c") == (960, 440) and centre(f_bare, "c") == (960, 500) and f_cap["texts"]["t"]["text"] == "RUSTY HARBOUR CRANE"
   and f_cap["texts"]["t"]["y"] == 812 and f_cap["texts"]["t"]["size"] == 44 and "t" not in f_bare["texts"]
   and f_cap["boxes"]["c"][2] <= 1240 and f_cap["boxes"]["c"][3] <= 698 and abs(f_cap["boxes"]["c"][2] / f_cap["boxes"]["c"][3] - 1.5) < 0.01,
   "frame: a card of the picture's aspect inside 1240x698, centre (960, 440) over its caption (y 812, UPPERCASE) / (960, 500) without")
t_l, n_l = LAYS["twoup"][1], LAYS["nametag"][0]
ok(centre(LAYS["print"][2], "c") == (960, 452) and t_l["boxes"]["l"] == [90, 184, 820, 512] and t_l["boxes"]["r"] == [1010, 184, 820, 512]
   and t_l["boxes"]["d"] == [959, 230, 2, 420] and t_l["texts"]["t"]["y"] == 730 and "t" not in LAYS["twoup"][0]["texts"]
   and n_l["boxes"]["c"] == [680, 100, 560, 640] and n_l["boxes"]["t"][1] == 740 and n_l["texts"]["u"]["text"] == "MARIA LOPEZ"
   and [L["size"] for L in LAYS["bignum"]] == [300, 240, 190, 300] and LAYS["bignum"][0]["texts"]["u"]["text"] == "FEET"
   and "u" not in LAYS["bignum"][3]["texts"],
   "print centre (960, 452); two 820x512 cards + the divider at x 959, labels at y 730; the name frame 560x640 + its tag at y 740; "
   "the number 300 / 240 / 190 px by its length")
small = {}
for label, call in (("frame", lambda: lay("frame", info(600, 400))), ("print", lambda: lay("print", info(300, 300))),
                    ("twoup", lambda: lay("twoup", LAND, info(400, 300), pair=PAIRF)),
                    ("nametag", lambda: lay("nametag", info(300, 400, faces=[[100, 100, 100, 100]], subject_by="face"), text={"name": "Jo"})),
                    ("an unknown type", lambda: lay("spot", LAND)), ("a twoup without its pair", lambda: lay("twoup", LAND, SQUARE)),
                    ("a twoup without the second picture's info", lambda: lay("twoup", LAND, None, pair=PAIRF)),
                    ("a nametag without a name", lambda: lay("nametag", FACE)), ("a bignum without a number", lambda: lay("bignum", DULL)),
                    ("a frame without picture info", lambda: lay("frame", None))):
    try:
        call()
        small[label] = "no refusal"
    except PD.PhotoFxSkip as e:
        small[label] = None if isinstance(e, ValueError) and isinstance(e.plain, str) and e.plain.strip() and "\n" not in e.plain else "no .plain"
    except Exception as e:                             # noqa: BLE001 - any other error is the failure this check looks for
        small[label] = type(e).__name__
ok(not any(small.values()), f"a picture too small for its card (frame, print, twoup, nametag) and {', '.join(list(small)[4:])}: PhotoFxSkip "
                            f"with .plain, one plain sentence ({ {k: x for k, x in small.items() if x} })")

# ------------------------------------------------------------------ 24-30. the drawing
print("the drawing (photofx_draw.draw), lite and full:")
TMP = tempfile.mkdtemp(prefix="photofx_")
HERE = os.getcwd()
parts_made = []
try:
    from PIL import Image, ImageDraw

    def picture(path, size, seed):
        """a photo-like picture: big coloured blocks (no page, no face)"""
        R = random.Random(seed)
        im = Image.new("RGB", size, (40 + seed * 37 % 120, 90, 130))
        dr = ImageDraw.Draw(im)
        for _ in range(16):
            x, y = R.randrange(size[0]), R.randrange(size[1])
            dr.rectangle([x, y, x + R.randrange(size[0] // 8, size[0] // 2), y + R.randrange(size[1] // 8, size[1] // 2)],
                         fill=(R.randrange(30, 220), R.randrange(30, 220), R.randrange(30, 220)))
        im.save(path, quality=88)

    DROOT = os.path.join(TMP, "draw")
    os.makedirs(os.path.join(DROOT, "media"))
    for name_, size_, k_ in (("a.jpg", (2400, 1600), 1), ("b.jpg", (1600, 1600), 2), ("f.jpg", (2400, 3200), 3), ("doc.jpg", (2400, 1600), 4)):
        picture(os.path.join(DROOT, "media", name_), size_, k_)
    with open(os.path.join(DROOT, "media", "bad.jpg"), "wb") as fh:
        fh.write(b"not a picture at all" * 40)
    INFOS = {"media/a.jpg": LAND, "media/b.jpg": SQUARE, "media/f.jpg": FACE, "media/bad.jpg": LAND, "media/doc.jpg": info(2400, 1600, kind="document")}
    info_stub = lambda root, rel: INFOS.get(str(rel).replace(os.sep, "/")) if os.path.isfile(os.path.join(root, rel)) else None
    PICKS = {"frame": ({"type": "frame", "by": "test", "fit": 67, "v": {"tilt": -1.2, "enter": "left"}, "text": {"cap": "Rusty harbour crane"}}, "media/a.jpg"),
             "print": ({"type": "print", "by": "test", "fit": 70, "v": {"tilt": 2.5}, "text": {"cap": "The old pier"}}, "media/b.jpg"),
             "twoup": ({"type": "twoup", "by": "test", "fit": 84, "v": {}, "text": {"l": "Old crane", "r": "New crane"}, "pair": dict(PAIRF)}, "media/a.jpg"),
             "nametag": ({"type": "nametag", "by": "test", "fit": 82, "v": {}, "text": {"name": "Maria Lopez", "at": 1.2}}, "media/f.jpg"),
             "bignum": ({"type": "bignum", "by": "test", "fit": 82, "v": {}, "text": {"num": "40", "unit": "feet", "at": 1.0}}, "media/a.jpg")}
    T0, DUR = 20.0, 5.05

    def draw(type_, profile="lite", pick=None, file=None):
        """PD.draw of one treatment on a throwaway motion.Ctx -> (ctx, the type drawn | the PhotoFxSkip | another error)"""
        hf = tempfile.mkdtemp(prefix="hf_", dir=TMP)
        ctx = M.Ctx(hf, theme="documentary")
        p, f = PICKS.get(type_, PICKS["frame"])
        shot = {"id": 7, "start": T0, "kind": "image", "photofx": json.loads(json.dumps(pick or p))}
        plan = {"da": {"accent": "#E8B04B", "background": "#0B1220", "text": "#FFFFFF"}, "photofx": {"v": 1, "seed": "0" * 16, "profile": profile}}
        try:
            with patched(SM, "info_for", info_stub):
                return ctx, PD.draw(ctx, T0, DUR, shot, {"kind": "image", "file": file or f}, DROOT, plan)
        except Exception as e:                         # noqa: BLE001 - the checks look at what was raised
            return ctx, e

    SHADOW = re.compile(r"(?:box|text)-shadow:\s*(-?[\d.]+(?:px)?)\s+(-?[\d.]+(?:px)?)\s+(-?[\d.]+(?:px)?)")
    blurred = lambda text: [m.group(0) for m in SHADOW.finditer(text) if m.group(3) not in ("0", "0px")]
    page_ok, calls_ok, lite_ok, full_ok, pages = {}, {}, {}, {}, {}
    for type_ in PX.TYPES:
        for profile in ("lite", "full"):
            ctx, out = draw(type_, profile)
            html, js = "\n".join(ctx.els), "\n".join(ctx.js)
            pages[type_, profile] = (html, js)
            ids = re.findall(r'\bid="([^"]*)"', html)
            cls = [c for m in re.findall(r'\bclass="([^"]*)"', html) for c in m.split()]
            made = sorted(os.listdir(os.path.join(ctx.hf, "media")))
            used = re.findall(r"media/[\w.-]+", html)
            late = [(sel, a) for kind, sel, a, b, good in FX._tl_calls(js) if a > T0 + 1e-6 and kind == "fromTo"]
            page_ok[type_, profile] = (
                out == type_ and len(ctx.els) == 1 and len(ctx.js) == 1 and len(ids) == len(set(ids)) >= 2 and ids[0] == "phx7"
                and all(re.fullmatch(r"phx7[a-z]", i) for i in ids[1:]) and "pfx" not in cls
                and html.startswith(f'<div id="phx7" class="clip tpl phx phx-{type_}" data-start="20.000" data-duration="5.050" data-track-index="12"')
                and set(re.findall(r"\btl\.(\w+)\(", js)) <= {"set", "to", "fromTo"} and "tl." in js
                and not re.search(r"stagger|repeat|delay|Math\.random|Date|onUpdate|yoyo", html + js)
                and all(re.fullmatch(r"#phx7[a-z]", s) for s in re.findall(r'\btl\.\w+\("([^"]*)"', js))
                and len(re.findall(r",\d+\.\d{3}\);", js)) == js.count("tl.")
                and all(m.startswith("phx7") and m.endswith(".jpg") for m in made) and sorted(u[6:] for u in used) == made
                and all(re.search(r'<\w+ id="%s"[^>]*style="[^"]*opacity:0' % sel[1:], html) for sel, a in late)
                and 'dir="auto"' in html)
            calls = FX._tl_calls(js)
            calls_ok[type_, profile] = len(calls) == js.count("tl.") > 0 and all(c[4] for c in calls)
            end = max(c[3] for c in calls)
            if profile == "lite":
                lim = {"frame": 0.7, "print": 0.7, "twoup": 1.1, "nametag": 1.2 + 0.5, "bignum": 9.9}[type_]
                lite_ok[type_] = "tl.to(" not in js and end <= T0 + lim + 1e-6 and not blurred(html)
            elif type_ in PX.CARD:
                full_ok[type_] = js.count("tl.to(") >= 1 and abs(end - (T0 + DUR)) <= 0.01
    ok(all(page_ok.values()), f"each of the 5 types, lite and full: ONE wrapper #phx<id> on track 12 for the shot's length, unique phx ids, no "
                              f"\"pfx\" class, its own small pictures media/phx<id>*.jpg, only tl.to / tl.fromTo by id with literal numbers, no "
                              f"stagger / repeat / delay / random / Date ({[k for k, x in page_ok.items() if not x]})")
    ok(all(calls_ok.values()), f"Fast export reads every drawn call (fastx._tl_calls: ok True) ({[k for k, x in calls_ok.items() if not x]})")
    css = PD.THEME["css"]
    rules = FX.footage_rules("<html><head><style>" + css + "</style></head><body></body></html>")
    ok(rules["blend"] == set() and rules["backdrop"] == set() and rules["grade"] == [] and rules["moving"] is False
       and len(FX._css_rules("<style>" + css + "</style>")) >= 15 and PD.THEME["faces"] == []
       and not re.search(r"filter|animation|transition|@keyframes|mix-blend-mode|pfx", css),
       "the sheet (THEME): no blend, backdrop, grade or CSS motion for Fast export (no filter / animation / transition / @keyframes)")
    ok(all(lite_ok.values()) and len(lite_ok) == 5 and not blurred(css),
       f"lite: no hold tween, the frame is still after the entrance (frame / print by +0.7 s, a two-up's own entrance by +1.1 s, a name "
       f"tag 0.5 s after its word), flat shadows only ({[k for k, x in lite_ok.items() if not x]})")
    ok(all(full_ok.values()) and len(full_ok) == 4 and all(blurred(pages[t_, "full"][0]) for t_ in ("frame", "print", "twoup")),
       f"full: a slow hold tween that ends on the cut (within 0.01 s), soft shadows ({[k for k, x in full_ok.items() if not x]})")
    bn_l, bn_f = pages["bignum", "lite"], pages["bignum", "full"]
    wrap = bn_l[0][:bn_l[0].index(">") + 1]
    bg_rules = [sel for sel, body in FX._css_rules("<style>" + css + "</style>")
                if re.search(r"\.phx-bignum\b|\.phx\s*(,|$)", sel) and re.search(r"background", body)]
    ok(bn_l == bn_f and "background" not in wrap and not bg_rules and "phx-scrim" in bn_l[0] and "media/" not in bn_l[0]
       and ">40<" in bn_l[0] and ">FEET<" in bn_l[0] and num["text"]["num"] == "40" and "tl.to(" not in bn_f[1],
       "bignum: a see-through wrapper (no background, no picture of its own), the same tweens in lite and full, the number as the "
       "narrator said it")
    ctx, out = draw("frame", pick={"type": "frame", "v": {"tilt": 1.2, "enter": "rise"}, "text": {"cap": 'A <b> & "c"'}})
    ok(out == "frame" and "A &lt;B&gt; &amp; &quot;C&quot;" in ctx.els[0] and "<B>" not in ctx.els[0] and "<b> &" not in ctx.els[0],
       'a caption with < > & " is escaped on the page')

    def refused(what, type_="frame", **kw):
        ctx, out = draw(type_, **kw)
        left = os.listdir(os.path.join(ctx.hf, "media"))
        return None if (isinstance(out, PD.PhotoFxSkip) and out.plain and ctx.els == [] and ctx.js == [] and not left) else f"{what}: {out!r} {left}"

    with env(YTA_PHOTOFX="0"):
        no = [refused("the switch off")]
    no += [refused("a missing companion file", "twoup", pick={**PICKS["twoup"][0], "pair": {"id": 3, "file": "media/nope.jpg"}}),
           refused("a missing picture", file="media/nope.jpg"), refused("an unreadable picture", file="media/bad.jpg"),
           refused("an unreadable picture under a print", "print", file="media/bad.jpg"), refused("a document picture", file="media/doc.jpg"),
           refused("an unknown type", pick={"type": "spot", "v": {}}), refused("no pick", pick={"nothing": 1})]

    def boom(*a, **k):
        raise RuntimeError("a patched error inside")

    with patched(PD, "_pic", boom):
        ctx, out = draw("nametag")
    no.append(None if isinstance(out, PD.PhotoFxSkip) and "RuntimeError" in out.plain and ctx.els == [] and ctx.js == []
              and not os.listdir(os.path.join(ctx.hf, "media")) else f"a patched internal error: {out!r}")
    ok(not any(no), f"draw refuses with PhotoFxSkip - the switch off, a missing companion / picture, an unreadable picture, a document, an "
                    f"unknown type, any error inside - and leaves nothing behind (no element, no call, no picture) {[x for x in no if x]}")

    # ------------------------------------------------------------------ 3-5. plan_gemini.finish writes the record
    print("plan_gemini.finish (the record of a new style plan):")
    os.chdir(TMP)
    wav = os.path.join(TMP, "voice.wav")
    with wave.open(wav, "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000)
        w_.writeframes(struct.pack("<h", 0) * 16000 * 60)

    def put(path, obj):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh)

    def get(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    def raw(path):
        with open(path, "rb") as fh:
            return fh.read()

    PSLUG = "phx_plan"
    pp = os.path.join("projects", PSLUG)
    os.makedirs(pp)
    pw, t = [], 0.0
    for k_ in range(14):
        for w in f"The crane number {k_} lifts a box over the old harbour of Bergen in the morning.".split():
            pw.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)})
            t += 0.3
        t += 0.4
    put(os.path.join(pp, "words.json"), {"duration": pw[-1]["e"] + 0.5, "words": pw, "audio": wav})
    put(os.path.join(pp, "job.json"), {"slug": PSLUG, "status": "waiting", "options": {}})

    def finish(style):
        """plan_gemini.prepare + finish of the same planned shots -> plan.json's bytes"""
        with contextlib.redirect_stdout(io.StringIO()):
            P = PG.prepare(PSLUG, style, "the old harbour", log=lambda *a: None)
            rows = [{"start": s0, "kind": "video" if i in (0, len(P["starts"]) - 1) else "image", "queries": ["old harbour crane"],
                     "must_show": "the crane", "overlays": [], "beat": "place"} for i, s0 in enumerate(P["starts"])]
            PG.finish(PSLUG, P, rows, log=lambda *a: None)
        return raw(os.path.join(pp, "plan.json"))

    with env(YTA_PHOTOFX="0"):
        off_b = finish("documentary")
    with patched(PX, "record", lambda *a, **k: None):
        none_b = finish("documentary")
    on_b = finish("documentary")
    ok(off_b == none_b and b'"photofx"' not in off_b and json.loads(off_b).get("style") == "documentary",
       "a style plan with YTA_PHOTOFX=0: plan.json byte for byte as without the record (no key at all)")
    on_p, off_p = json.loads(on_b), json.loads(off_b)
    rec_p = on_p.pop("photofx", None)
    ok(isinstance(rec_p, dict) and rec_p == {"v": 1, "seed": seed_of(PSLUG), "profile": rec_p.get("profile")} and rec_p["profile"] in ("lite", "full")
       and on_p == off_p and len(on_p["shots"]) >= 5 and not any("photofx" in s for s in on_p["shots"]),
       f'the switch on: the only difference is the top-level "photofx" record - no shot differs ({rec_p})')
    with env(YTA_PHOTOFX="0"):
        plain_off = finish(None)
    plain_on = finish(None)
    ok(plain_on == plain_off and b'"photofx"' not in plain_on and "style" not in json.loads(plain_on),
       "a plan without a style: identical on and off, no record (nothing is treated without it)")

    # ------------------------------------------------------------------ 31-38. hf_build's page and the exports
    print("hf_build's page (a small project in the temp folder):")
    STEP, NSH = 4.0, 14
    start = lambda sid: STEP * (sid - 1)

    def project(slug, picks=None):
        """projects/<slug>: 14 photo shots of 4 s (a 2400x1600 picture, then a square one, in turn; beat detail), a style plan with the
        record (profile lite), no captions -> (its folder, its plan)"""
        pdir = os.path.join("projects", slug)
        os.makedirs(os.path.join(pdir, "media"))
        shots, reg = [], {}
        for i in range(1, NSH + 1):
            f = f"media/p{i}.jpg"
            picture(os.path.join(pdir, f), (1600, 1600) if i % 2 == 0 else (2400, 1600), i)
            shots.append({"id": i, "start": start(i), "kind": "image", "overlays": [], "queries": [f"topic{chr(96 + i)} view"], "must_show": "x",
                          "beat": "detail"})
            if i in (picks or {}):
                shots[-1]["photofx"] = json.loads(json.dumps(picks[i]))
            reg[str(i)] = {"kind": "image", "file": f}
        dur = STEP * NSH - 0.4
        plan = {"subject": "", "da": {"accent": "#E8B04B", "background": "#0B1220", "text": "#FFFFFF"}, "captions": False, "motion": True,
                "theme": "documentary", "style": "documentary", "cuts_only": True, "wipes": 0, "glitch": False, "burns": 0, "icons": False,
                "money_rain": False, "photofx": {"v": 1, "seed": seed_of(slug), "profile": "lite"}, "shots": shots}
        put(os.path.join(pdir, "plan.json"), plan)
        put(os.path.join(pdir, "sources.json"), reg)
        put(os.path.join(pdir, "words.json"), {"words": words_for(dur), "duration": dur, "audio": wav})
        return os.path.abspath(pdir), plan

    def build(slug, plan=None, **env_):
        """hf_build.build of the project, its hf folder made new (plan = written first) -> (the page, the log, hf/photofx.json | None)"""
        pdir = os.path.join("projects", slug)
        if plan is not None:
            put(os.path.join(pdir, "plan.json"), plan)
        shutil.rmtree(os.path.join(pdir, "hf"), ignore_errors=True)
        with env(**env_):
            _, log = quiet(HB.build, slug)
        with open(os.path.join(pdir, "hf", "index.html"), encoding="utf-8") as fh:
            page = fh.read()
        note = os.path.join(pdir, "hf", "photofx.json")
        return page, log, (get(note) if os.path.isfile(note) else None)

    def longform(slug, pdir, dur):
        """premiere.pic_longform -> (V1's full-frame stills by shot id, the "photo fx" windows of V2)"""
        job = types.SimpleNamespace(slug=slug, P=lambda *a: os.path.join(pdir, *a))
        with patched(PR, "_lf_extras", lambda *a, **k: []):         # (the page's other V2 pieces are not what is checked here)
            (v1, v2), _ = quiet(PR.pic_longform, types.SimpleNamespace(
                job=job, words=[], dur=dur, notes=[], plain=[], fps=30, w=1920, h=1080,
                slice=lambda a, b, n: {"name": n, "rendered": True, "t0": a, "t1": b, "src": "", "a": a}, S=types.SimpleNamespace(_txt=lambda o: "")))
        return ({int(c["name"].split()[1]): c for c in v1 if c.get("still")}, sorted((a, b) for a, b, lab in v2 if lab == "photo fx"))

    def analyse(slug, pdir, plan, dur):
        p = FX.PartInfo.__new__(FX.PartInfo)
        p.slug, p.k, p.dir, p.hf, p.dur, p.nf, p.plan = slug, 1, pdir, os.path.join(pdir, "hf"), dur, FX.nframes(dur), plan
        return FX.analyse(p)

    HANDS = {5: {"type": "frame", "v": {"tilt": 1.2, "enter": "left"}}, 8: {"type": "print", "v": {"tilt": -2.5}},
             11: {"type": "bignum", "v": {}, "text": {"num": "40", "unit": "feet", "at": 1.0}},
             13: {"type": "twoup", "v": {}, "pair": {"id": 12, "file": "media/p12.jpg"}}}       # (hand picks: kept as written)
    WANT = {str(sid): p["type"] for sid, p in HANDS.items()}
    TOTAL = STEP * NSH
    pdir, PLAN = project("phx_page", HANDS)
    plan_was = raw(os.path.join(pdir, "plan.json"))
    page, log, note = build("phx_page")
    base_of = lambda pg, sid: (re.findall(r'<img id="s%d" class="clip media"[^>]*>' % sid, pg), re.findall(r'tl\.\w+\("#s%d",[^;]*;' % sid, pg))
    ok(all(len(base_of(page, sid)[0]) == 1 and re.search(r'tl\.(?:fromTo|set)\("#s%d",\{scale' % sid, page)
           and f'<div id="phx{sid}" class="clip tpl phx phx-{p["type"]}" data-start="{start(sid):.3f}" data-duration="{STEP + (0.0 if p["type"] == "bignum" else 0.05):.3f}" '
               f'data-track-index="12"' in page for sid, p in HANDS.items()),
       "a treated shot keeps its own <img id=\"s<id>\" class=\"clip media\"> with its move AND has #phx<id> from the shot's start for the shot + 0.05 s (a big number: to its cut)")
    media = os.listdir(os.path.join(pdir, "hf", "media"))
    ok(note == {"v": 1, "drawn": WANT, "skipped": {}} and page.count(".phx-grid{") == 1 and PD.THEME["css"].strip() in page
       and {"phx5c.jpg", "phx8c.jpg", "phx8z.jpg", "phx13l.jpg", "phx13r.jpg"} <= set(media) and not [m for m in media if m.startswith("phx11")]
       and raw(os.path.join(pdir, "plan.json")) == plan_was and "skipped" not in log,
       f"the sheet is on the page once, hf/photofx.json lists the four under \"drawn\" ({note and note.get('drawn')}), plan.json is not written")
    pops = lambda pg: [float(a) for a, f in re.findall(r'<audio id="fx\d+"[^>]*data-start="([\d.]+)"[^>]*src="audio/([^"]+)"', pg) if f.startswith("pop-")]
    if os.path.isdir(HB.SFX_DIR) and any(f.startswith("pop-") for f in os.listdir(HB.SFX_DIR)):
        ok(pops(page) == [16.05, 48.05], f"sound: a card's entrance pops at its start + 0.05 s, at most once in 20 s (the frame at 16 s and the "
                                         f"two-up at 48 s; not the print at 28 s) and the big number is silent ({pops(page)})")
    else:
        print("  skip no pop sound in library/sfx on this PC: the cards' pop was not checked")
    stills, wins = longform("phx_page", pdir, TOTAL)
    ok(all(sid in stills and callable(stills[sid].get("cam")) and stills[sid].get("cam_still") for sid in HANDS)
       and len(wins) == 4 and all(abs(a - start(sid)) < 1e-6 and abs(b - (start(sid) + STEP + 0.05)) < 1e-6 for (a, b), sid in zip(wins, sorted(HANDS))),
       f"Premiere / CapCut (pic_longform): a treated shot is the clean photo on V1 with its camera keys, and a V2 window \"photo fx\" for its "
       f"length ({wins})")
    A = analyse("phx_page", pdir, PLAN, TOTAL)
    js_a = "\n".join(re.findall(r"<script>(.*?)</script>", page, re.S))
    foot = {e.id for e in A["foot"]}
    held = lambda a, b: any(h0 <= FX.first_frame(a) and FX.first_frame(b) <= h1 for h0, h1 in A["holds"])

    real_draw = PD.draw

    def flaky(ctx, t0, dur, shot, entry, root, plan):
        """draw that fails (for shot 8, or for every shot) AFTER it appended things: hf_build must roll them back"""
        if shot["id"] == 8 or flaky.every:
            ctx.els.append('<div id="phx_junk"></div>')
            ctx.js.append("/*phx_junk*/")
            ctx.libs.append("phx_junk")
            raise RuntimeError("no room on this page")
        return real_draw(ctx, t0, dur, shot, entry, root, plan)

    flaky.every = False
    with patched(PD, "draw", flaky):
        page_c, log_c, note_c = build("phx_page")
    stills_c, wins_c = longform("phx_page", pdir, TOTAL)
    ok('id="phx8"' not in page_c and "phx_junk" not in page_c and all(f'id="phx{sid}"' in page_c for sid in (5, 11, 13))
       and note_c == {"v": 1, "drawn": {k: x for k, x in WANT.items() if k != "8"}, "skipped": {"8": "RuntimeError: no room on this page"}}
       and "shot 8: photo fx print skipped - RuntimeError: no room on this page (the plain photo with its move stays)" in log_c
       and base_of(page_c, 8) == base_of(page, 8),
       "a treatment that fails while it is drawn: the page builds, what it appended is rolled back, the shot is its plain photo with its "
       "move, hf/photofx.json says why under \"skipped\"")
    ok([round(a, 3) for a, b in wins_c] == [16.0, 40.0, 48.0] and 8 in stills_c, f"  ... and the export gives the skipped shot no window ({wins_c})")
    flaky.every = True
    with patched(PD, "draw", flaky):
        page_d, log_d, note_d = build("phx_page")
    page_e, log_e, note_e = build("phx_page", YTA_PHOTOFX="0")
    A_off = analyse("phx_page", pdir, PLAN, TOTAL)
    ok('id="phx' not in page_d and ".phx-" not in page_d and "phx_junk" not in page_d and note_d == {"v": 1, "drawn": {}, "skipped": dict.fromkeys(
        WANT, "RuntimeError: no room on this page")} and page_d == page_e,
       "every treatment failing: no element, the sheet is NOT on the page - the page is byte for byte the switched-off page")
    bare = {k: x for k, x in PLAN.items() if k != "photofx"}
    no_rec = dict(bare)                                    # (the picks on the shots, no record)
    bare = {**bare, "shots": [{k: x for k, x in s.items() if k != "photofx"} for s in PLAN["shots"]]}
    page_f, log_f, note_f = build("phx_page", plan=bare)
    page_g, log_g, note_g = build("phx_page", plan=no_rec)
    ok(page_e == page_f and note_e is None and note_f is None and "photofx" not in log_e + log_f and '.phx' not in page_e
       and pops(page_e) == [],
       "YTA_PHOTOFX=0: index.html byte-identical to a build of the plan without any \"photofx\" key, no hf/photofx.json")
    ok(page_g == page_f and note_g is None, "  ... and the same without the plan record (picks left on the shots are not drawn)")
    ok({f"s{sid}" for sid in HANDS} <= foot and not [i for i in list(foot) + list(A["removed"]) + list(A["blend"]) if str(i).startswith("phx")]
       and all(c[4] for c in FX._tl_calls(js_a)) and A["bwins"] == A_off["bwins"] and A["rules"]["moving"] is False
       and held(17.0, 19.5) and held(29.0, 31.5) and held(41.6, 43.5) and held(49.5, 51.5),
       f"Fast export (fastx.analyse): the treated shots' s<id> are footage, #phx<id> stays a graphic, every call is read, no baked window "
       f"comes from a treatment, and in lite each card is held as one picture after its entrance ({len(A['holds'])} holds)")
    page_h, log_h, note_h = build("phx_page", plan={**PLAN, "captions": True})
    caps = re.findall(r'<div id="cp\d+" class="clip cap" data-start="([\d.]+)" data-duration="[\d.]+" data-track-index="7"( style="z-index:100")?>', page_h)
    caps = [(t_, z, float(d_)) for t_, d_, z in re.findall(r'<div id="cp\d+" class="clip cap" data-start="([\d.]+)" data-duration="([\d.]+)" '
                                                          r'data-track-index="7"( style="z-index:100")?>', page_h)]
    over = lambda t_, d_: any(start(sid) < t_ + d_ and t_ < start(sid) + STEP for sid in HANDS)     # (also a line on screen at its cut)
    ok(len(caps) >= 20 and all(bool(z) == over(float(t_), d_) for t_, z, d_ in caps) and sum(1 for _, z, _d in caps if z) >= 4 and note_h and note_h["drawn"] == WANT
       and 'class="clip cap"' not in page,
       f"subtitles on: the lines over a drawn treatment are lifted above it (z-index:100, {sum(1 for _, z, _d in caps if z)} of {len(caps)}), the "
       f"lines over plain shots are not; subtitles off: no caption element")
    wd_a = get(os.path.join(pdir, "words.json"))
    one = json.loads(json.dumps({**bare, "photofx": PLAN["photofx"]}))
    for s_ in one["shots"]:                              # all four picks: one alone stays under the estimate's 0.25 floor
        if s_["id"] in HANDS:
            s_["photofx"] = json.loads(json.dumps(HANDS[s_["id"]]))
    sh_bare, sh_rec, sh_one = FE._share(bare, wd_a), FE._share({**bare, "photofx": PLAN["photofx"]}, wd_a), FE._share(one, wd_a)
    ok(sh_one > sh_bare == sh_rec, f"Fast export's estimate (fastexport._share) grows with the picks on the shots ({sh_bare:.3f} -> {sh_one:.3f}) "
                                   f"and is unchanged without one")

    # ------------------------------------------------------------------ 39. the chooser inside hf_build, and slice
    print("the chooser in hf_build, and slice (render parts):")
    pdir_b, plan_b = project("phx_auto")
    page_b, log_b, note_b = build("phx_auto")
    ok("[photofx] " in log_b and bool(note_b) and len(note_b["drawn"]) >= 1 and not note_b["skipped"]
       and all(f'id="phx{sid}" class="clip tpl phx phx-{type_}"' in page_b for sid, type_ in note_b["drawn"].items())
       and get(os.path.join(pdir_b, "plan.json")) == plan_b,
       f"hf_build picks beside the still moves and draws its picks ({note_b and note_b['drawn']}) - in memory: plan.json is not written")
    quiet(SL.slice_project, "phx_auto", 2)
    parts_made += [os.path.join("projects", "phx_auto_p1"), os.path.join("projects", "phx_auto_p2")]
    main_b = raw(os.path.join(pdir_b, "plan.json"))
    main_p = json.loads(main_b)
    picks = {s["id"]: s["photofx"] for s in main_p["shots"] if s.get("photofx")}
    quiet(SL.slice_project, "phx_auto", 2)
    p1, p2 = get(os.path.join("projects", "phx_auto_p1", "plan.json")), get(os.path.join("projects", "phx_auto_p2", "plan.json"))
    ok(picks and all(PX.picked(p) for p in picks.values()) and {str(k): p["type"] for k, p in picks.items()} == note_b["drawn"]
       and raw(os.path.join(pdir_b, "plan.json")) == main_b,
       f"slice writes the picks into plan.json once (shots {sorted(picks)}: the ones hf_build drew) - a 2nd slice leaves it byte-identical")
    ok(p1.get("photofx") == p2.get("photofx") == main_p["photofx"] == plan_b["photofx"] and len(p1["shots"]) + len(p2["shots"]) == NSH
       and all(s.get("photofx") == picks.get(s["id"]) for s in p1["shots"] + p2["shots"]),
       "  ... and every part's plan carries the record and its shots' picks")
finally:
    os.chdir(TMP)
    for p_ in parts_made:
        with contextlib.suppress(Exception):
            SL._remove_part(p_)
    os.chdir(HERE)
    for k_, v_ in ENV0.items():
        os.environ.pop(k_, None) if v_ is None else os.environ.__setitem__(k_, v_)
    shutil.rmtree(TMP, ignore_errors=True)

# ------------------------------------------------------------------ What's new and the make-video skill
print("What's new and the make-video skill:")
with open(os.path.join(ROOT, "library", "whatsnew.json"), "rb") as fh:
    wraw = fh.read().decode("utf-8")
wn = json.loads(wraw)
wids = [e.get("id") for e in wn]
fix0 = next((k for k, e in enumerate(wn) if str(e.get("title", "")).lower().startswith("fix")), len(wn))
we = next((e for e in wn if e.get("id") == "2026-12-03-photo-treatments"), {})
wt = json.dumps(we, ensure_ascii=False)
ok(bool(we) and wids.count(we["id"]) == 1 and len(set(wids)) == len(wids) and wids.index(we["id"]) < fix0
   and list(we) == ["id", "date", "title", "items", "try"] and len(we["items"]) >= 3 and all(isinstance(x, str) and x for x in we["items"])
   and bool(we["try"]) and all(w in wt for w in ("grid", "print", "side by side", "name tag", "big number")) and "never made up" in wt
   and not any(x in wt for x in (".py", "studio.", "YTA_", "photofx", "--"))
   and not any(ch in wt for ch in "—–‘’“”")
   and wraw.replace("\r\n", "\n") == json.dumps(wn, indent=1, ensure_ascii=False) + "\n",
   "What's new: 2026-12-03-photo-treatments once, among the features (above every Fix), the five treatments in plain words - no file, "
   "no switch name - and the file written as it always is (json indent 1)")
with open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8") as fh:
    mv = fh.read()
ok(mv.count("- **Photo treatments (2026-12-03):**") == 1 and "YTA_PHOTOFX=0" in mv and '"photofx": false' in mv and "hf/photofx.json" in mv,
   "the make-video skill: one bullet - what a treatment is, the two ways to turn it off, where a page says what it drew and skipped")

print(f"\n{'ALL OK' if not BAD else f'{len(BAD)} FAILED'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
