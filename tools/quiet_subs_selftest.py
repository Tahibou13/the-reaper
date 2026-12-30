"""Quiet subtitles for a member's style: the word captions read three optional plan keys - a style sets them in its STYLE "plan"
(plan_gemini.finish copies them into plan.json, render parts keep them): "caption_upper": false = the words as written (default
CAPS), "caption_pop" = the spoken word's scale (default 1.14; 1, 0 or false = no pop), "caption_rest" = the colour of the words not
being said (default white; a plan's da "rest" is read too). A plan without them builds the page exactly as before; a wrong value is
a WARNING line and the usual look, never a broken page.
(2026-11-10, a member's bug report: "my reaped Lighthouse style needs quiet subtitles (normal case, no pop, not white)". CAPS, the
1.14 pop and white were written into studio/hf_build.py, so the member's Claude edited that file - and the edit stopped every
automatic update that changes it.)
   python tools/quiet_subs_selftest.py      (no network; builds small pages from two still pictures in a temp folder, never in
                                             projects/; node, when it is on the PC, runs every page's timeline script)"""
import contextlib, io, json, os, re, shutil, stat, struct, subprocess, sys, tempfile, wave

sys.dont_write_bytecode = True                                      # (loading the styles must not write into user_styles/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
with contextlib.redirect_stdout(io.StringIO()):
    from studio import hf_build as HB, motion as M                  # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def _rm(p):
    def force(fn, path, *_):                                        # read-only files on Windows
        try:
            os.chmod(path, stat.S_IWRITE)
            fn(path)
        except OSError:
            pass
    shutil.rmtree(p, **({"onexc": force} if sys.version_info >= (3, 12) else {"onerror": force}))


CL = getattr(HB, "caption_look", None)
ACC = "#C9A227"


def look(plan, da=None):
    """caption_look(plan, da) -> (its answer, the lines it printed); a hf_build without it (before 2026-11-10): (None, [])"""
    if not CL:
        return None, []
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = CL(plan, {"accent": ACC, "background": "#0A0A0A", "text": "#FFFFFF", **(da or {})})
    return r, [x for x in buf.getvalue().splitlines() if x.strip()]


print("the plan keys (caption_look):")
ok(CL is not None, "hf_build has caption_look()")
DEF = {"upper": True, "pop": "1.14", "rest": "#ffffff", "css": "#fff"}
r, out = look({})
ok(r == DEF and not out, f"no key: CAPS, the 1.14 pop, white - the look before, nothing printed ({r})")
r, out = look({"caption_upper": None, "caption_pop": None, "caption_rest": None})
ok(r == DEF and not out, "keys set to null: the look before too")
r, out = look({"caption_upper": False, "caption_pop": 1, "caption_rest": "#E9E4D8"})
ok(r == {"upper": False, "pop": "1", "rest": "#E9E4D8", "css": "#E9E4D8"} and not out,
   f"caption_upper false, caption_pop 1, caption_rest #E9E4D8: the words as written, no pop, that colour ({r})")
r, out = look({}, {"rest": "#E9E4D8"})
ok(r is not None and r["rest"] == r["css"] == "#E9E4D8" and not out, "a plan's da \"rest\" (the member's own key) is read too")
r, out = look({"caption_rest": "#101010"}, {"rest": "#E9E4D8"})
ok(r is not None and r["rest"] == "#101010", "caption_rest beats da \"rest\"")
for v, want in ((False, "1"), (0, "1"), ("0", "1"), (1, "1"), (True, "1.14"), (1.05, "1.05"), ("1.2", "1.2"), (2, "2"), (0.5, "0.5")):
    r, out = look({"caption_pop": v})
    ok(r is not None and r["pop"] == want and not out, f"caption_pop {v!r} -> scale {want}")
for v, want in (("false", False), ("No", False), (" off ", False), ("true", True), (0, False), (1, True), (True, True)):
    r, out = look({"caption_upper": v})
    ok(r is not None and r["upper"] is want and not out, f"caption_upper {v!r} -> {'CAPS' if want else 'the words as written'}")
for v, want in (("#abc", "#abc"), ("#ABCD", "#ABCD"), (" #E9E4D8 ", "#E9E4D8"), ("#e9e4d8cc", "#e9e4d8cc"),
                ("rgb(233, 228, 216)", "rgb(233, 228, 216)"), ("rgba(233,228,216,.9)", "rgba(233,228,216,.9)"),
                ("RGBA(233,228,216,1.0)", "RGBA(233,228,216,1.0)"), ("Ivory", "ivory"), ("whitesmoke", "whitesmoke")):
    r, out = look({"caption_rest": v})
    ok(r is not None and r["rest"] == r["css"] == want and not out, f"caption_rest {v!r} is a colour: {want}")
for v in ("none", "nan", "NaN", "inf", 9, 0.2, -1, [1], {"x": 1}):
    r, out = look({"caption_pop": v})
    ok(r is not None and r["pop"] == "1.14" and len(out) == 1 and "WARNING" in out[0] and "caption_pop" in out[0],
       f"caption_pop {v!r}: the usual 1.14 + a WARNING line" + (f" ({out[0]})" if out and v == "nan" else ""))
for v in ("#12345", "Whte", "white;", '#E9E4D8";alert(1);"', "url(x.png)", "rgb(1,2)", "rgba(1,2,3,1.5)", "var(--x)", 12, ["#fff"]):
    r, out = look({"caption_rest": v})
    ok(r is not None and (r["rest"], r["css"]) == ("#ffffff", "#fff") and len(out) == 1 and "WARNING" in out[0],
       f"caption_rest {v!r}: white + a WARNING line (the browser drops a colour it does not know: black words)")
r, out = look({}, {"rest": "Whte"})
ok(r is not None and r["rest"] == "#ffffff" and len(out) == 1 and 'da "rest"' in out[0], f"a wrong da \"rest\" names that key: {out}")
try:
    from pandas.io.formats._color_data import CSS4_COLORS          # (CSS's own table of named colours, shipped with pandas)
except Exception:                                                   # noqa: BLE001
    CSS4_COLORS = None
if CSS4_COLORS is None:
    print("  skip the named colours were not compared with CSS's table (pandas is not here)")
else:
    have = set(getattr(HB, "CSS_COLOURS", ()))
    ok(have == set(CSS4_COLORS), f"the named colours are exactly CSS's {len(CSS4_COLORS)}"
                                  + (f" - differ: {sorted(have ^ set(CSS4_COLORS))[:6]}" if have != set(CSS4_COLORS) else ""))

print("pages built with them (hf_build in a temp folder):")
WORK = tempfile.mkdtemp(prefix="quiet_subs_")
NODE = shutil.which("node")
WORDS = [("The", .30, .45), ("Lighthouse", .45, 1.0), ("of", 1.0, 1.1), ("Alexandria", 1.1, 1.8), ("stood", 1.9, 2.2),
         ("for", 2.2, 2.35), ("1,600", 2.35, 2.9), ("years.", 2.9, 3.4), ("Then", 3.7, 3.9), ("an", 3.9, 4.0),
         ("earthquake", 4.0, 4.6), ("hit.", 4.6, 5.0)]
SAID = [w for w, _, _ in WORDS]
BASE = {"subject": "", "da": {"accent": ACC, "background": "#0A0A0A", "text": "#FFFFFF"}, "captions": True, "motion": False,
        "cuts_only": True, "wipes": 0, "glitch": False, "burn_style": "leak", "burns": 0, "icons": False, "money_rain": False,
        "shots": [{"id": 1, "start": 0.0, "kind": "image", "overlays": [], "movement": "zoom_in"},
                  {"id": 2, "start": 3.0, "kind": "image", "overlays": [], "movement": "zoom_in"}]}
QUIET = {"caption_upper": False, "caption_pop": 1, "caption_rest": "#E9E4D8"}
TH = {"motion": True, "theme": "_qs_lighthouse"}                     # a reaped style's THEME restyles .cap (font, size, shadow)
CASES = {"q_old": {}, "q_old_theme": TH, "q_defaults": {"caption_upper": True, "caption_pop": 1.14},
         "q_quiet": {**TH, **QUIET},
         "q_member": {**TH, "caption_upper": False, "caption_pop": 1, "da": {**BASE["da"], "rest": "#E9E4D8"}},
         "q_bad": {"caption_upper": False, "caption_pop": "nan", "caption_rest": '#E9E4D8";alert(1);"'},
         "q_typo": {"caption_rest": "#12345", "caption_pop": "none"}, "q_name": {"caption_rest": "ivory", "caption_pop": False},
         "q_nocap": {"captions": False, **QUIET}, "_qs_parts": QUIET}
POP = re.compile(r'tl\.to\("#cp\d+ \.w:nth-child\(\d+\)",\{color:"([^"]*)",scale:([^,]*),duration:0\.1,ease:"back\.out\(3\)"\}')
REST = re.compile(r'tl\.to\("#cp\d+ \.w:nth-child\(\d+\)",\{color:"([^"]*)",scale:1,duration:0\.1\}')
pages, logs = {}, {}
old_env, old_cwd = os.environ.get("YTA_NO_AUTO_SFX"), os.getcwd()
try:
    from PIL import Image
    wav = os.path.join(WORK, "voice.wav")
    with wave.open(wav, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        w.writeframes(struct.pack("<h", 0) * 16000 * 6)
    for slug, extra in CASES.items():
        proj = os.path.join(WORK, "projects", slug)
        os.makedirs(os.path.join(proj, "media"))
        for i, col in ((1, (40, 70, 110)), (2, (110, 80, 40))):
            Image.new("RGB", (1920, 1080), col).save(os.path.join(proj, "media", f"s{i}.png"))
        json.dump({"1": {"kind": "image", "file": "media/s1.png"}, "2": {"kind": "image", "file": "media/s2.png"}},
                  open(os.path.join(proj, "sources.json"), "w", encoding="utf-8"))
        json.dump({"words": [{"w": a, "s": b, "e": c} for a, b, c in WORDS], "duration": 5.6, "audio": wav},
                  open(os.path.join(proj, "words.json"), "w", encoding="utf-8"))
        json.dump({**json.loads(json.dumps(BASE)), **extra}, open(os.path.join(proj, "plan.json"), "w", encoding="utf-8"))
    M.THEMES["_qs_lighthouse"] = {"accent": ACC, "faces": [],      # in memory only (user_styles.register adds a style's the same way)
                                  "css": ".cap{font-family:'Inter',sans-serif;font-weight:500;font-size:50px;letter-spacing:0;"
                                         "-webkit-text-stroke:0;text-shadow:0 2px 6px rgba(0,0,0,.9)}"}
    os.environ["YTA_NO_AUTO_SFX"] = "1"                             # (no sound files copied: the captions are what is checked)
    os.chdir(WORK)                                                  # hf_build reads projects/<slug> from here

    def build(slug):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            HB.build(slug)
        pages[slug] = open(os.path.join("projects", slug, "hf", "index.html"), encoding="utf-8").read()
        logs[slug] = buf.getvalue()
    for slug in CASES:
        build(slug)
    from studio import aibroll, slice as SL
    real_apply, aibroll.apply = aibroll.apply, (lambda slug: 0)    # (never the real projects/ folder's AI pictures)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            SL.slice_project("_qs_parts", 2)                        # what every long render does first: one mini project a part
    finally:
        aibroll.apply = real_apply
    part_plans = [json.load(open(os.path.join("projects", f"_qs_parts_p{k}", "plan.json"), encoding="utf-8")) for k in (1, 2)]
    build("_qs_parts_p1")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the page builds: {type(e).__name__}: {e}")
    part_plans = []
finally:
    os.chdir(old_cwd)
    M.THEMES.pop("_qs_lighthouse", None)
    os.environ.pop("YTA_NO_AUTO_SFX") if old_env is None else os.environ.__setitem__("YTA_NO_AUTO_SFX", old_env)


def said(p):
    return re.findall(r'<span class="w">([^<]*)</span>', p)


def base_colour(p):                                                 # the first .cap rule = hf_build's own (a THEME's comes after)
    m = re.search(r"\.cap\{position:absolute[^}]*?[;{\s]color:([^;}]+)", p)
    return m.group(1) if m else None


if pages.get("q_old"):
    p = pages["q_old"]
    ok(said(p) == [w.upper() for w in SAID], f"a plan from before (no key): the words in CAPS, as always ({' '.join(said(p)[:4])} ...)")
    ok(POP.findall(p) == [(ACC, "1.14")] * 12 and REST.findall(p) == ["#ffffff"] * 12,
       "  each spoken word pops to 1.14 in the accent and goes back to white (12 words)")
    ok(base_colour(p) == "#fff" and "__CAPC__" not in p, f"  the captions' base colour is still #fff ({base_colour(p)})")
    ok(pages.get("q_defaults") == p, "a plan that names the defaults (caption_upper true, caption_pop 1.14): the same page, byte for byte")
    t = pages.get("q_old_theme", "")
    ok(said(t) == [w.upper() for w in SAID] and POP.findall(t) == [(ACC, "1.14")] * 12 and base_colour(t) == "#fff",
       "a style THEME with no key: the look before (its css restyles only the font)")
if pages.get("q_quiet"):
    p = pages["q_quiet"]
    ok(said(p) == SAID, f"quiet keys: the words as written ({' '.join(said(p)[:4])} ...)")
    ok(POP.findall(p) == [(ACC, "1")] * 12, "  no pop: each spoken word keeps scale 1 (it still takes the style's accent)")
    ok(REST.findall(p) == ["#E9E4D8"] * 12, "  and goes back to #E9E4D8, not white")
    ok(base_colour(p) == "#E9E4D8", f"  the words not said yet are #E9E4D8 too ({base_colour(p)})")
    i, j = p.find(".cap{position:absolute"), p.find(".cap{font-family:'Inter'")
    ok(-1 < i < j, "  the style's own .cap rule (font, size, shadow) comes after hf_build's: it still wins")
    ok(pages.get("q_member") == p, "the member's own keys (da \"rest\" for the colour): the same page, byte for byte")
if pages.get("q_bad"):
    p, lg = pages["q_bad"], logs.get("q_bad", "")
    ok(said(p) == SAID and POP.findall(p) == [(ACC, "1.14")] * 12 and REST.findall(p) == ["#ffffff"] * 12 and "alert(" not in p,
       "a pop of \"nan\" and a colour with quotes in it: the usual pop and white (the words keep their own case)")
    ok(lg.count("WARNING") == 2 and "caption_pop" in lg and "caption_rest" in lg,
       "  the build log says which two values it did not use: " + " | ".join(x for x in lg.splitlines() if "WARNING" in x))
    t = pages.get("q_typo", "")
    ok(REST.findall(t) == ["#ffffff"] * 12 and base_colour(t) == "#fff" and logs.get("q_typo", "").count("WARNING") == 2,
       "a colour the browser does not know (#12345): white - never black words - with a WARNING line")
    t = pages.get("q_name", "")
    ok(REST.findall(t) == ["ivory"] * 12 and base_colour(t) == "ivory" and POP.findall(t) == [(ACC, "1")] * 12,
       "a CSS colour name (ivory) and caption_pop false: that colour, no pop")
if pages.get("q_nocap"):
    p = pages["q_nocap"]
    ok('class="clip cap"' not in p and "__CAPC__" not in p, "captions off (\"captions\": false): no caption, nothing left of the keys")
if part_plans:
    ok(all(all(pp.get(k) == v for k, v in QUIET.items()) for pp in part_plans),
       "a long render's parts (studio.slice) keep the keys in their own plan.json")
    p = pages.get("_qs_parts_p1", "")
    ok(said(p) == SAID[:8] and POP.findall(p) == [(ACC, "1")] * 8 and REST.findall(p) == ["#E9E4D8"] * 8,
       f"  and a part's page has the quiet subtitles ({' '.join(said(p)[:4])} ...)")

JS = r"""// runs each page's timeline script against a stand-in gsap: one JSON line per page (ok / the error / the caption tweens)
const fs = require("fs");
for (const f of process.argv.slice(2)) {
  const m = fs.readFileSync(f, "utf8").match(/<script>\s*([\s\S]*?)<\/script>\s*<\/body>/);
  const res = {page: f, ok: false, error: m ? null : "no timeline script", caps: []};
  if (m) {
    const calls = [];
    const tl = new Proxy({}, {get: (_, k) => (...a) => { calls.push(a); return tl; }});
    try {
      new Function("window", "gsap", "document", m[1])({}, {timeline: () => tl}, {querySelector: () => ({textContent: ""})});
      res.ok = true;
      res.caps = calls.filter(a => typeof a[0] === "string" && a[0].includes(" .w:nth-child")).map(a => a[1]);
    } catch (e) { res.error = e.name + ": " + e.message; }
  }
  console.log(JSON.stringify(res));
}
"""
if not NODE:
    print("  skip node is not on this PC: the pages' timeline scripts were not run")
elif pages:
    files = []
    for slug, p in pages.items():
        files.append(os.path.join(WORK, f"{slug}.html"))
        open(files[-1], "w", encoding="utf-8").write(p)
    open(os.path.join(WORK, "jscheck.js"), "w", encoding="utf-8").write(JS)
    r = subprocess.run([NODE, os.path.join(WORK, "jscheck.js"), *files], capture_output=True, text=True, encoding="utf-8")
    res = [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
    bad = [f"{os.path.basename(x['page'])}: {x['error']}" for x in res if not x["ok"]]
    ok(len(res) == len(files) and not bad, f"every page's timeline script runs ({len(res)} pages)" + (f" - {bad}" if bad else ""))

    def colour_ok(c):
        return isinstance(c, str) and (bool(getattr(HB, "CAP_COLOUR", re.compile("#[0-9a-fA-F]{6}")).fullmatch(c))
                                       or c in getattr(HB, "CSS_COLOURS", ()))
    tw = [v for x in res for v in x["caps"]]
    ok(tw and all(isinstance(v.get("scale"), (int, float)) and 0.5 <= v["scale"] <= 2 and colour_ok(v.get("color")) for v in tw),
       f"  every caption word's tween has a real scale and a real colour ({len(tw)} tweens)")
_rm(WORK)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
