"""Two clean takes from one clip (2026-12-01: studio/fetch.py _two_take / _two_pieces + studio/twotake.py) and the shorter take's
shown tail - fully offline: the footage fetch runs for real with fake searches / downloads / picture checks in a temp project
folder (the member's projects are never touched); the cut detector, the cuts and the face check run for real on synthetic clips
made here with ffmpeg.

    .venv\\Scripts\\python.exe tools\\twotake_selftest.py      -> "ALL OK (N checks)" or every failed check

1. _cut_pattern's clean runs ("runs": [[a, b], ...]); the reject memory's row keeps its scan and never the runs
2. _two_take: the two longest runs, the split on a word's start inside [start + gap, end - gap], each piece = its part + the
   clip lead + 0.4 + 0.3 s (1.33x slow-down at most), a phrase's first word, the window's own order; the minima (a short shot,
   no word inside, short runs, one run)
3. the gate (_two_ctx): commentary, GTA 6, a template shot, a photo shot, a short shot, YTA_NO_TWO_TAKE=1 - off; a 2-4 s
   style's shorter gap (plan_gemini.limits); the build's clip lead (a dissolve style's longer one)
4. the raw window (_precheck): a window with two clean takes is cut whole (0.0) - without the gate it is refused with its runs
5. a real window with two clean takes: two clean pieces (has_cut), the entry's "two", one claim; the fetch's end splits the plan
   (twotake.apply): 2 shots, int ids in start order, the overlays split by time, the new shot's sources.json row
6. a piece that fails its check (the picture): the window stays refused for its cut - no "two", no piece left on disk; the take
   right after its cut is the next try (the clip's own scan)
7. the refused clip's own scan: a montage leaves the video, one cut -> the take right after it; the rejected.jsonl rows keep
   long / have / ev / after / mont and no "runs"
8. the shorter take's tail: a cut in the part the build shows -> the clip ends at the clean take; past it -> untouched; a long
   dissolve's lead counts
9. twotake.apply: the template stays on its shot, idempotent, a cut-short write finished (never split twice), never while
   another process holds the project, a changed shot keeps its 1st take; review.fill shares split_shot; the call sites
(the fixer's round, 2026-12-01 - two reviewers' findings:)
10. a redo shot never two-takes (review redo's check, put-back and 2nd look know only their own shots): a redo fetch on a
    two-take window refuses it for its cut, as before - no "two", the plan unchanged
11. the 2nd piece gets the clip check's overlay check (a burnt-in caption / logo) and SigLIP's slide / 3D render: either one
    leaves the VIDEO for the run, as for one clip (its own rejected.jsonl row - a later redo avoids it)
12. a template the graphics merge writes into plan.json WHILE the fetch runs: the split reads the plan as it is then - the
    template goes to the shot that says its word; one said before the split stays; the style's own footage shot on both
13. the overlays at the split: each on the shot where the build puts it (an at_word's word after the split: the new shot), one
    still on screen at the split runs on across it ("span") - hf_build's seconds on screen are the same before and after;
    the fetch's choice of the split word ranks a word where an overlay lands last
14. a graphics merge AFTER the split: the shot's row goes onto both shots (the template on the one that says its word, the
    overlays where they land), never "left out"
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: never the real index)
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
try:
    sys.stdout.reconfigure(errors="backslashreplace")
except Exception:                                           # noqa: BLE001
    pass
TMP = tempfile.mkdtemp(prefix="twotake_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_NO_GATE", "YTA_NO_PHOTO_FALLBACK", "YTA_FETCH_INBOX", "YTA_SMARTLIB_UNLOCK",
          "YTA_NO_TWO_TAKE", "YTA_GATE_EXP", "YTA_ADAPT"):
    os.environ.pop(k, None)
os.environ.update(NO_PROXY="", no_proxy="", YTA_SOURCING_QUEUE="0", YTA_NO_POOL="1", YTA_FETCH_NO_SHEETS="1", YTA_NO_GATE_CACHE="1",
                  YTA_NO_SMARTLIB="1", YTA_NO_NVENC="1", YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"))
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(f"  {'ok' if cond else 'FAILED'}  {what}", flush=True)


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)


def jr(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


from studio import fetch as F, gate as G, netproxy, progress, twotake as TT   # noqa: E402

PJ = os.path.join(TMP, "projects")
os.makedirs(PJ)
netproxy.ENV_FILE = os.path.join(TMP, ".env")
netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
os.makedirs(netproxy.LANE_DIR, exist_ok=True)
open(netproxy.ENV_FILE, "w").write("")
progress.ROOT = TMP
F.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
open(F.COOKIES_TXT, "w").write("# Netscape HTTP Cookie File\n")

# ------------------------------------------------------------------ synthetic windows: flat scenes, a moving white box, hard cuts
CLIPS = os.path.join(TMP, "clips")
os.makedirs(CLIPS)
COLORS = ("0x2050B0", "0xE0C040", "0x30A050", "0xB03070")


def make_window(name, cuts_at, total):
    """a 1280x720 30 fps window of `total` s with a hard cut (another colour) at every time in cuts_at"""
    path = os.path.join(CLIPS, name)
    segs = [0.0] + list(cuts_at) + [total]
    inputs, fc = [], []
    for i in range(len(segs) - 1):
        d = segs[i + 1] - segs[i]
        inputs += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", f"color=c={COLORS[i % len(COLORS)]}:s=1280x720:r=30",
                   "-f", "lavfi", "-t", f"{d:.3f}", "-i", "color=c=white:s=160x160:r=30"]
        fc.append(f"[{2 * i}:v][{2 * i + 1}:v]overlay=x='40+mod(t*60,900)':y={150 + 80 * i}:shortest=1,setsar=1[v{i}]")
    n = len(segs) - 1
    fcs = ";".join(fc) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fcs, "-map", "[out]", "-c:v", "libx264", "-preset",
                    "ultrafast", "-crf", "23", "-pix_fmt", "yuv420p", "-g", "30", path], check=True, capture_output=True)
    return path


def dur_of(p):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                    capture_output=True, text=True).stdout.strip() or 0)
    except ValueError:
        return 0.0


# ------------------------------------------------------------------ the stand-ins (photo_fallback_selftest's set) + real clips
REC = []                     # ("search", q) / ("dl", vid, start, length) / ("trim", file, off, dur, out) in order
HITS = {}                    # a search's words -> [video ids]
WIN = {}                     # video id -> a real window file its download copies (else a dummy file)
CO = []                      # a dummy clip's scripted cut checks: (clean_offset's answer, every bad time)
SCORE = {"clip": 0.5, "two": None}   # the picture check: a clip, a 2nd piece (None = as a clip)
DUMMY, LEN = set(), {}       # dummy clip files (normalised paths) and the length each one "lasts"
REAL = {"probe": F._probe, "clean_offset": F.clean_offset, "trim": F.trim, "head": F.has_talking_head, "qr": F.has_qr}


def nrm(p):
    return os.path.normcase(os.path.abspath(p))


def fake_search(q, limit=8, cc=True, own_login=None):
    REC.append(("search", q))
    return [{"id": v, "title": f"{q} footage {i}", "duration": 300, "channel": "Some Channel"}
            for i, v in enumerate(HITS.get(q, []))]


HOOK = {}                    # video id -> a function its first download runs (another step writing plan.json while the fetch runs)


def fake_dl(vid, dest, start, dur, total=0, tell=None):
    REC.append(("dl", vid, round(start, 2), round(dur, 2)))
    fn = HOOK.pop(vid, None)
    if fn:
        fn()
    if vid in WIN:
        shutil.copyfile(WIN[vid], dest)
        DUMMY.discard(nrm(dest))
    else:
        open(dest, "wb").write(b"\0" * 6000)
        DUMMY.add(nrm(dest))
        LEN[nrm(dest)] = round(dur, 3)
    return {"title": f"{vid} title", "uploader": "Some Channel", "license": "Creative Commons Attribution license (reuse allowed)"}


def fake_probe(p):
    return (1920, 1080, LEN.get(nrm(p), 60.0)) if nrm(p) in DUMMY else REAL["probe"](p)


def fake_clean_offset(path, need, have):
    if nrm(path) not in DUMMY:
        return REAL["clean_offset"](path, need, have)
    off, bad = CO.pop(0) if CO else (0.0, [])
    F._SEEN_T.bad = list(bad)                              # (a dummy's flagged times are its sure cuts too)
    F._SEEN_T.allbad = list(bad)
    return off


def fake_trim(path, off, dur, out=None):
    REC.append(("trim", os.path.basename(path), round(off, 3), round(dur, 3), os.path.basename(out) if out else None))
    if nrm(path) not in DUMMY:
        return REAL["trim"](path, off, dur, out=out)
    if out:
        open(out, "wb").write(b"\0" * 6000)
        DUMMY.add(nrm(out))
        LEN[nrm(out)] = round(dur, 3)
    else:
        LEN[nrm(path)] = round(dur, 3)


def fake_score(path, texts):
    if "_two" in os.path.basename(str(path)) and SCORE["two"] is not None:
        return SCORE["two"]
    return SCORE["clip"]


F._yt_search, F.yt_download, F._probe = fake_search, fake_dl, fake_probe
F.clean_offset, F.trim = fake_clean_offset, fake_trim
F.has_talking_head = lambda p: False if nrm(p) in DUMMY else REAL["head"](p)
F.has_qr = lambda p: False if nrm(p) in DUMMY else REAL["qr"](p)
F._lookup = lambda vid: (_ for _ in ()).throw(RuntimeError("no YouTube lookup in this selftest"))
F.wiki_image = F.openverse_image = lambda *a, **k: None
F.web_image = F.web_screenshot = lambda *a, **k: None
F.sheets = lambda slug: None
F._Ahead.start = lambda *a, **k: None
F._net_ok = lambda timeout=5.0: True
F.SEARCH_GAP_S = 0.0
F.subject_films = lambda slug, say=None: None
G.score, G.warm = fake_score, (lambda: None)
G.clip_emb, G.score_emb = (lambda path: None), (lambda emb, texts: 0.5)
for nm in ("overlay_reason", "slide_reason", "graphic_reason", "file_reason"):
    setattr(G, nm, lambda *a, **k: None)
G.slide_prob, G.prefetch, G.slide_ban = (lambda path, ws=None, lt="": None), (lambda path, extra=None: None), (lambda *a, **k: None)
F.STOCK_DIR = os.path.join(TMP, "nostock")
os.makedirs(F.STOCK_DIR)

# the voice: a word every 0.4 s - "ice," ends a phrase, so "captain" (3.6 s) starts one
TEXT = ("The Hanse Explorer sails north into the polar ice, captain Lars checks the charts while the crew waits on deck "
        "for the light")
WORDS = [{"w": w, "s": round(i * 0.4, 2), "e": round(i * 0.4 + 0.32, 2)} for i, w in enumerate(TEXT.split())]


def project(slug, shots, plan_extra=None, words=None):
    """shots = [(id, start, extra keys)] - a video shot each, its own search"""
    d = os.path.join(PJ, slug)
    os.makedirs(os.path.join(d, "media"), exist_ok=True)
    ws = words or WORDS
    jw(os.path.join(d, "words.json"), {"duration": ws[-1]["e"] + 0.5, "words": ws})
    S = [dict({"id": i, "start": st, "kind": "video", "must_show": f"shot {i} picture", "queries": [f"query shot {i} {slug}"]},
              **(ex or {})) for i, st, ex in shots]
    jw(os.path.join(d, "plan.json"), dict({"subject": "Hanse Explorer", "shots": S, "photo_every": 0, "pool": False, "gta6": False},
                                          **(plan_extra or {})))
    jw(os.path.join(d, "sources.json"), {})
    jw(os.path.join(d, "job.json"), {"id": slug.replace("-", ""), "slug": slug, "status": "running",
                                     "options": {"style": "documentary", "runner": "claude"}})
    return d


def run(slug, redo=None):
    REC.clear()
    out, err = io.StringIO(), None
    with contextlib.redirect_stdout(out):
        try:
            F.fetch(slug, redo=redo)
        except BaseException as e:                       # noqa: BLE001
            err = e
    return out.getvalue(), err


def rows(slug):
    p = os.path.join(PJ, slug, "rejected.jsonl")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def two_ctx(start=0.0, end=8.0, gap=2.4, lead=0.42, words=None, punct_at=(3.6,), ov=None):
    ws = words if words is not None else [w["s"] for w in WORDS]
    return {"start": start, "end": end, "gap": gap, "lead": lead,
            "words": [(t, "w", any(abs(t - p) < 1e-6 for p in punct_at), (ov or {}).get(round(t, 2), 0)) for t in ws]}


def shown(ov, s0, se):
    """hf_build's overlay on screen for a shot s0 .. se (ov_on + its d): (when it shows, its seconds) - None = never drawn"""
    t = None
    if ov.get("at_word"):
        term = ov["at_word"].lower().strip(".,!?'\"")
        t = next((w["s"] for w in WORDS if s0 - 0.01 <= w["s"] < se and w["w"].lower().strip(".,!?'\"").startswith(term)), None)
    t0 = max((t if t is not None else s0 + ov.get("at", 0.8) + 0.12) - 0.12, s0 + 0.2)
    d = ov.get("dur", 3.2) if ov.get("span") else min(ov.get("dur", 3.2), se - t0 - 0.05)
    return (round(t0, 2), round(d, 2)) if d >= 0.8 else None


os.chdir(TMP)
sleeper = None
try:
    # ================================================================ 1. the clean runs of a cut window
    print("1. _cut_pattern: the clean runs of a cut window - the reject memory keeps its scan, never the runs")
    pat = F._cut_pattern([3.0, 3.033, 3.066, 7.5], 11.5)
    ok(pat == {"events": 2, "longest": 4.43, "after": 7.5, "have": 11.5, "runs": [[0.0, 3.0], [3.066, 7.5], [7.5, 11.5]]},
       f"a dissolve's frames are ONE cut; the runs between the cuts and the window's edges ({pat})")
    ok(F._cut_pattern([], 9.0)["runs"] == [[0.0, 9.0]] and F._cut_pattern([], 9.0)["events"] == 0, "no cut: one run, the window")
    w1 = F._seen_row(F._seen_rec(100.0, 9.5, "cut", [103.0], **F._pat_rec(pat, 9.5, "4")))["window"]
    ok("runs" not in w1 and w1.get("long") == 4.43 and w1.get("have") == 11.5 and w1.get("ev") == 2 and w1.get("after") == 7.5
       and w1.get("mont") == "4" and w1.get("ver", "").startswith(f"{F.SEEN_V}/"),
       f"its rejected.jsonl window keeps long / have / ev / after / mont (2 cuts, 4.4 s < 0.6 x 9.5 s) at SEEN_V {F.SEEN_V} - no runs ({w1})")
    ok(F._pat_rec(None, 9.5, "4") == {} and F._pat_rec({"events": 1, "longest": 8.0, "after": 3.0, "have": 12.0}, 9.5, "4")
       == {"long": 8.0, "have": 12.0, "ev": 1, "after": 3.0, "mont": None}, "no scan: no keys; one cut with a long run: no montage")

    # ================================================================ 2. _two_take
    print("2. _two_take: the two longest runs, a word's start, each piece its part + lead + 0.4 + 0.3 s (1.33x at most)")
    one_cut = F._cut_pattern([5.2], 11.0)
    tw = F._two_take(two_ctx(), one_cut)
    ok(tw == (3.6, [0.0, 5.1], [5.3, 11.0]),
       f"a cut at 5.2 s of 11 s, an 8 s shot: the split on 'captain' (3.6 s, after 'ice,'), pieces 0-5.1 / 5.3-11 s - 0.1 s off "
       f"the cut's own frame, the window's own end kept ({tw})")
    tw = F._two_take(two_ctx(punct_at=()), one_cut)
    ok(tw is not None and tw[0] == 4.0, f"no phrase start: the middle of the shot among the splits that need no slow-down ({tw})")
    ok(all(tw_ is None or any(abs(tw_[0] - w["s"]) < 1e-9 for w in WORDS) for tw_ in (F._two_take(two_ctx(punct_at=()), one_cut),
                                                                                    F._two_take(two_ctx(), one_cut))),
       "the split is always a word's start (words.json)")
    tw = F._two_take(two_ctx(punct_at=()), F._cut_pattern([2.0, 6.0], 12.0))
    ok(tw == (3.2, [2.1, 5.9], [6.1, 12.0]),
       f"three runs (2 / 4 / 6 s): the two longest, the least slow-down, the window's order, then the middle ({tw})")
    tw = F._two_take(two_ctx(words=[0.0, 1.0, 5.6, 7.0], punct_at=()), F._cut_pattern([3.0], 11.0))
    ok(tw == (5.6, [3.1, 11.0], [0.0, 2.9]),
       f"only the other order fits (a split late in the shot): the 1st part takes the window's 2nd run ({tw})")
    tw = F._two_take(two_ctx(punct_at=()), F._cut_pattern([4.0], 8.4))
    sl = None if tw is None else max(((tw[0] - 0.0) + 0.42 + 0.4) / (tw[1][1] - tw[1][0]), ((8.0 - tw[0]) + 0.42 + 0.4) / (tw[2][1] - tw[2][0]))
    ok(tw == (4.0, [0.0, 3.9], [4.1, 8.4]) and sl is not None and sl <= 1 / F.SHORT_TAKE,
       f"runs just long enough: kept, hf_build slows a piece {sl and round(sl, 2)}x (at most {1 / F.SHORT_TAKE:.2f}x) ({tw})")
    tw15 = F._two_take(two_ctx(lead=1.5, punct_at=()), one_cut)
    ok(tw15 is not None and all((p[1] - p[0]) >= F.SHORT_TAKE * (part + 1.5 + 0.4 + 0.3) - 1e-6
                                for p, part in ((tw15[1], tw15[0]), (tw15[2], 8.0 - tw15[0]))),
       f"a dissolve style's 1.5 s lead: each piece holds 0.75 x (its part + 1.5 + 0.4 + 0.3 s) ({tw15})")
    ok(F._two_take(two_ctx(end=4.7), one_cut) is None and F._two_take(two_ctx(words=[0.0, 1.0, 6.0, 7.0]), one_cut) is None,
       "never: a shot under 2 x 2.4 s, no word inside [start + 2.4, end - 2.4]")
    ok(F._two_take(two_ctx(), F._cut_pattern([2.0, 4.0, 6.0, 8.0], 11.0)) is None
       and F._two_take(two_ctx(), F._cut_pattern([3.6], 7.6)) is None,
       "never: runs too short for a piece (2 s runs; 3.5 + 3.9 s for an 8 s shot - over 1.33x slow-down)")
    ok(F._two_take(two_ctx(), F._cut_pattern([], 11.0)) is None and F._two_take(two_ctx(), {"events": 1, "have": 9.0}) is None
       and F._two_take(None, one_cut) is None, "never: one run only, a scan without runs (a remembered row), no gate")
    # (fixer, finding 4) the shot's overlays: never a cut right where one lands when another word fits, then under one on screen
    tw = F._two_take(two_ctx(punct_at=(), ov={4.0: 2}), one_cut)
    ok(tw is not None and tw[0] == 3.6, f"an overlay lands on 4.0 s: the next best word with no slow-down (3.6 s) ({tw})")
    tw = F._two_take(two_ctx(punct_at=(), ov={3.2: 2, 3.6: 2, 4.0: 2}), one_cut)
    ok(tw == (4.4, [5.3, 11.0], [0.0, 5.1]),
       f"overlays land on 3.2-4.0 s: the next word where none lands (4.4 s - its pieces in the other order need no slow-down) ({tw})")
    tw = F._two_take(two_ctx(punct_at=(), ov={3.6: 1, 4.0: 1}), one_cut)
    ok(tw is not None and tw[0] == 3.2, f"under an overlay on screen: a free word of the same slow-down goes first ({tw})")
    tw = F._two_take(two_ctx(ov={3.6: 1}), one_cut)
    ok(tw is not None and tw[0] == 3.6, f"... but a phrase's first word under one still beats the others (it runs on: span) ({tw})")
    tw = F._two_take(two_ctx(punct_at=(), ov={round(w["s"], 2): 2 for w in WORDS}), one_cut)
    ok(tw is not None and tw[0] == 4.0, f"an overlay on every word: still the two-take - ranked, never left out ({tw})")
    # (fixer, finding 5) after a two-take refused for one piece: the take right after the window's last cut only when that piece is
    # not the one it would start on
    three = F._cut_pattern([2.0, 6.0], 12.0)
    ok(F._two_after_ok(one_cut, {"at": [5.3, 11.0]}) is False and F._two_after_ok(one_cut, {"at": [0.0, 5.1]}) is True
       and F._two_after_ok(three, {"at": [6.1, 12.0]}) is False and F._two_after_ok(three, {"at": [2.1, 5.9]}) is True
       and F._two_after_ok(one_cut, {"at": None}) is True and F._two_after_ok(one_cut, None) is True
       and F._two_after_ok(None, {"at": [5.3, 11.0]}) is True,
       "the take after the last cut: never when the piece just refused starts there (its frames again) - yes when the other "
       "piece failed, the pieces were not cut, no two-take")

    # ================================================================ 3. the gate
    print("3. the gate: footage only - never commentary / GTA 6 / a template / a photo / a short shot; the off switch; the style")
    CXW = [(w["s"], w["w"]) for w in WORDS]
    mk = lambda **kw: types.SimpleNamespace(**dict({"com": False, "plan": {"gta6": False}, "voice_words": CXW, "root": TMP,
                                                    "_gta": False, "words": [{"w": "pool", "s": 0.0}]},
                                                   **kw))
    vs = {"id": 1, "kind": "video", "start": 0.0, "end": 8.0}
    c0 = F._two_ctx(mk(), vs, 0.42)
    ok(c0 is not None and c0["gap"] == 2.4 and c0["lead"] == 0.42 and [w[0] for w in c0["words"]] == [w["s"] for w in WORDS
                                                                                                         if 2.4 <= w["s"] <= 5.6]
       and dict((w[0], w[2]) for w in c0["words"])[3.6] is True and dict((w[0], w[2]) for w in c0["words"])[4.0] is False,
       "a plain video shot: its words inside [start + 2.4, end - 2.4], each marked when it starts a phrase")
    ok(F._two_ctx(mk(com=True), vs, 0.42) is None and F._two_ctx(mk(_gta=True), vs, 0.42) is None,
       "a commentary video, a GTA 6 video: never")
    ok(F._two_ctx(mk(), dict(vs, template={"type": "serif_title"}), 0.42) is None and F._two_ctx(mk(), dict(vs, kind="image"), 0.42)
       is None and F._two_ctx(mk(), dict(vs, kind="screenshot"), 0.42) is None, "a shot with a template, a photo / screenshot shot: never")
    ok(F._two_ctx(mk(), dict(vs, end=4.7), 0.42) is None and F._two_ctx(mk(), dict(vs, end=4.8), 0.42) is not None,
       "a shot under 2 x 2.4 s: never (4.7 s no, 4.8 s yes)")
    os.environ["YTA_NO_TWO_TAKE"] = "1"
    try:
        ok(F._two_ctx(mk(), vs, 0.42) is None, "YTA_NO_TWO_TAKE=1: off")
    finally:
        os.environ.pop("YTA_NO_TWO_TAKE", None)
    # (fixer, finding 1) a redo shot: review redo's check, its put-back, redone.json and the 2nd look know only the shots asked for
    ok(F._two_ctx(mk(redo=[1]), vs, 0.42) is None and F._two_ctx(mk(prev={"1": ({}, "", None)}), vs, 0.42) is None
       and F._two_ctx(mk(inj={1}), vs, 0.42) is None and F._two_ctx(mk(prev={"2": ({}, "", None)}, inj={2}), vs, 0.42) is not None,
       "a redo shot (a redo fetch, its old clip kept aside, one the assembly line handed over): never - another shot: as always")
    # (fixer, finding 4) the overlays the plan holds: where one lands (0.5 s before - 0.9 s after) = 2, on screen = 1
    vo = dict(vs, overlays=[{"type": "tag", "at": 1.0, "dur": 3.2, "text": "A"},
                            {"type": "tag", "at": 0.5, "at_word": "checks", "text": "B"}])
    c5 = F._two_ctx(mk(), vo, 0.42)
    fl = {round(w[0], 2): w[3] for w in (c5 or {}).get("words") or []}
    ok(fl == {2.4: 1, 2.8: 1, 3.2: 1, 3.6: 1, 4.0: 2, 4.4: 2, 4.8: 2, 5.2: 2, 5.6: 1} and F._two_take(c5, one_cut)[0] == 3.6,
       f"A on screen 1.0-4.2 s, B on 'checks' (4.4 s) to 7.6 s: each word marked - 'captain' (3.6 s) chosen, not 'Lars' ({fl})")
    cs = mk(plan={"gta6": False, "style": "consumer"})
    c4 = F._two_ctx(cs, dict(vs, end=4.0), 0.42)
    ok(F._two_gap(cs) == 1.8 and c4 is not None and c4["gap"] == 1.8,
       f"a 2-4 s style (consumer): plan_gemini.limits' min_gap 1.8 s - a 4 s shot may be split ({F._two_gap(cs)})")
    ok(F._two_gap(mk(plan={"gta6": False, "style": "documentary"})) == 2.4, "a 6-10 s style: 2.4 s (TWO_MIN)")
    ok(F._clip_lead(mk()) == 0.42 and F._clip_lead(mk(plan={"cut_mix": "dissolves", "dissolve_len": 1.2})) == 1.2
       and F._clip_lead(mk(plan={"cut_mix": "cuts", "dissolve_len": 1.2})) == 0.42
       and F._clip_lead(mk(plan={"cut_mix": {"cut": 0.7, "dissolve": 0.3}, "dissolve_len": 0.3})) == 0.42,
       "the build's clip lead: 0.42 s; a dissolve style's own dissolve when longer; a cuts-only style 0.42 s")
    ok(F._two_name({}, 4) == "media/shot_4_two.mp4"
       and F._two_name({"9": {"file": "media/shot_4_two.mp4"}, "4": {"file": "a", "two": {"file": "media/shot_4_two2.mp4"}}}, 4)
       == "media/shot_4_two3.mp4", "the 2nd piece's name: never one another entry (or a waiting split) plays")
    cl = F.Claims({"1": {"platform": "youtube", "id": "vidAAAAAAAA", "from": 100.0, "to": 105.1,
                         "two": {"from": 105.3, "to": 111.0, "file": "media/shot_1_two.mp4", "at": 3.6}}}, {"1": 0.0})
    ok(cl.used.get("vidAAAAAAAA") == [(100.0, 111.0)], f"a split still waiting: its whole window stays taken ({cl.used})")

    # ================================================================ 4. the raw window (_precheck)
    print("4. the raw window before its re-encode: two clean takes -> cut whole; without the gate -> refused with its runs")
    win1 = make_window("win_cut52.mp4", [5.2], 11.0)
    from studio import clean_cuts as CC
    b1 = CC.bad_times(CC.scores(win1))
    ok(b1 and all(abs(t - 5.2) < 0.05 for t in b1), f"the synthetic window: one hard cut, at 5.2 s ({b1})")
    F._PRE.lic, F._PRE.two = True, two_ctx()
    try:
        at = F._precheck(win1, {"license": None}, 0.0, 11.0, 9.5, 11.0)
    finally:
        F._PRE.two = None
    ok(at == 0.0, f"the gate on: no clean 9.5 s, two clean takes -> 0.0 (the window cut whole, the clip check splits it) ({at!r})")
    ref = None
    try:
        F._precheck(win1, {"license": None}, 0.0, 11.0, 9.5, 11.0)
    except F.Refused as e:
        ref = e
    finally:
        F._PRE.lic = None
    ok(ref is not None and ref.kind == "cut" and ref.cuts and ref.cuts.get("runs") == [[0.0, 5.2], [5.2, 11.0]],
       f"no gate: Refused('cut') with its runs ({getattr(ref, 'cuts', None)})")

    # ================================================================ 5. a real two-take through the fetch
    print("5. a real window with two clean takes: two clean pieces, the entry's 'two', the plan split at the fetch's end")
    win_clean = make_window("win_clean.mp4", [], 11.0)
    WIN.update({"vidTWOTAKE1": win1, "vidDECKLIT1": win_clean})
    project("tt-real", [(1, 0.0, {"queries": ["hanse explorer polar ice"], "must_show": "Hanse Explorer in polar ice",
                                  "overlays": [{"type": "tag", "at": 1.0, "text": "A"}, {"type": "tag", "at": 5.0, "text": "B"}]}),
                        (2, 8.0, {"queries": ["deck evening light"], "must_show": "a deck in the evening light"})])
    HITS.update({"hanse explorer polar ice": ["vidTWOTAKE1"], "deck evening light": ["vidDECKLIT1"]})
    log, err = run("tt-real")
    d5 = os.path.join(PJ, "tt-real")
    reg, plan = jr(os.path.join(d5, "sources.json")), jr(os.path.join(d5, "plan.json"))
    ok(err is None, f"the fetch ran to its end ({err!r})")
    ok("two clean takes from one clip (a cut at " in log and "split at the word 'captain'" in log,
       "its log: " + next((ln for ln in log.splitlines() if "two clean takes" in ln), "-")[:160])
    ok([s["id"] for s in plan["shots"]] == [1, 3, 2] and all(type(s["id"]) is int for s in plan["shots"])
       and [s["start"] for s in plan["shots"]] == [0.0, 3.6, 8.0],
       f"the plan: shot 1 split at 3.6 s - the new shot 3 (max + 1, an int) in start order ({[(s['id'], s['start']) for s in plan['shots']]})")
    s1, s3 = plan["shots"][0], plan["shots"][1]
    ok([o["text"] for o in s1.get("overlays") or []] == ["A"]
       and [(o["text"], round(o["at"], 3)) for o in s3.get("overlays") or []] == [("B", 1.4)]
       and s3.get("two_of") == 1 and s3.get("queries") == s1.get("queries") and s3.get("must_show") == s1.get("must_show")
       and s3.get("kind") == "video" and "template" not in s3,
       f"the overlays split by time (B at 5.0 s -> 1.4 s into shot 3), its searches / must_show, two_of 1 ({s3})")
    e1, e3 = reg.get("1") or {}, reg.get("3") or {}
    ok("two" not in e1 and e1.get("file") == "media/shot_1.mp4" and e3.get("file") == "media/shot_1_two.mp4"
       and e3.get("id") == e1.get("id") == "vidTWOTAKE1" and e3.get("url") == e1.get("url") and e3.get("platform") == "youtube"
       and e3.get("license") == e1.get("license") and e3.get("title") == e1.get("title") and e3.get("two_of") == 1
       and e3.get("match") == 0.5 and e3.get("kind") == "video",
       f"sources.json: shot 1 plays its 1st piece (no 'two' left), shot 3 the 2nd - the same video, licence, url ({e3})")
    s0 = (e1.get("from") or 0.0) - 0.0
    ok(abs(e1.get("to", 0) - e1.get("from", 0) - 5.1) < 0.01 and abs(e3.get("from", 0) - (s0 + 5.3)) < 0.01
       and abs(e3.get("to", 0) - (s0 + 11.0)) < 0.01,
       f"from / to: the pieces' own seconds of the video ({e1.get('from')}-{e1.get('to')} / {e3.get('from')}-{e3.get('to')})")
    pa, pb = os.path.join(d5, "media", "shot_1.mp4"), os.path.join(d5, "media", "shot_1_two.mp4")
    da, db = dur_of(pa), dur_of(pb)
    ok(abs(da - 5.1) < 0.12 and abs(db - 5.7) < 0.12, f"the pieces: {da:.2f} s and {db:.2f} s (5.1 / 5.7)")
    ok(not F.has_cut(pa, da - 0.3) and not F.has_cut(pb, db - 0.3) and not CC.bad_times(CC.scores(pa))
       and not CC.bad_times(CC.scores(pb)), "both pieces are clean end to end (has_cut, the cut detector) - no stray frame")
    ok(sum(1 for r in REC if r[0] == "dl" and r[1] == "vidTWOTAKE1") == 1 and not any("source cut" in str(r.get("reason"))
                                                                                     for r in rows("tt-real")),
       "ONE download for both shots, no cut refusal in rejected.jsonl")
    ok("[two-take] shot 1: split at 3.60 s (the word 'captain') - its 2nd clean take is shot 3" in log,
       "the fetch's end says the split: " + next((ln for ln in log.splitlines() if "[two-take]" in ln), "-")[:140])
    ok(TT.apply("tt-real") == 0 and len(jr(os.path.join(d5, "plan.json"))["shots"]) == 3, "applied again: nothing to do")

    # ================================================================ 6. a piece that fails its check
    print("6. a piece that fails the picture check: the window stays refused for its cut - nothing left of it")
    WIN["vidTWOFAIL1"] = win1
    project("tt-fail", [(1, 0.0, {"queries": ["hanse explorer fail"]}), (2, 8.0, {"queries": ["deck light two"]})])  # (its own 2nd hit)
    HITS.update({"hanse explorer fail": ["vidTWOFAIL1"], "deck light two": ["vidDECKLIT1"]})
    SCORE["two"] = 0.0001
    try:
        log, err = run("tt-fail")
    finally:
        SCORE["two"] = None
    d6 = os.path.join(PJ, "tt-fail")
    reg6, plan6 = jr(os.path.join(d6, "sources.json")), jr(os.path.join(d6, "plan.json"))
    ok(err is None and "(two clean takes, but its 2nd take does not show" in log,
       "the refusal says why: " + next((ln for ln in log.splitlines() if "two clean takes, but" in ln), "-")[:170])
    ok(not any(isinstance(v, dict) and v.get("two") for v in reg6.values()) and len(plan6["shots"]) == 2
       and not [f for f in os.listdir(os.path.join(d6, "media")) if "_two" in f],
       f"no 'two', the plan unchanged, no 2nd piece left on disk ({sorted(os.listdir(os.path.join(d6, 'media')))})")
    st6 = [r[2] for r in REC if r[0] == "dl" and r[1] == "vidTWOFAIL1"]
    # (fixer, finding 5 - this check changed on purpose: it asserted the old next try) the refused 2nd take IS the window's last
    # clean run, where the take right after its cut would start: never that download again - the next planned moment instead
    ok(len(st6) >= 2 and all(abs(s_ - (st6[0] + 5.3)) > 0.5 for s_ in st6[1:])
       and "the take right after its cut starts on the piece just refused" in log
       and "the take that starts right after its cut at" not in log,
       f"its 2nd take (the run after the cut) was refused: the next tries are other moments, never the frames just refused ({st6})")
    r6 = [r for r in rows("tt-fail") if r.get("reason") == "source cut / black flash inside"]
    ok(r6 and all("runs" not in r["window"] and r["window"].get("ev") == 1 and r["window"].get("have") for r in r6),
       f"its rejected.jsonl rows keep the clip's scan, no runs ({[r['window'] for r in r6][:1]})")

    # ================================================================ 7. the refused clip's own scan (dummy clips)
    print("7. a clip refused for a cut: a montage leaves the video, one cut -> the take right after it (the clip's own scan)")
    MONT = [float(t) for t in range(1, 13)]
    project("tt-mont", [(1, 0.0, {"queries": ["hanse explorer montage"]}), (2, 8.0, {"queries": ["deck nothing"]})])
    HITS["hanse explorer montage"] = ["vidMONTAGE1", "vidCLEANAA1"]
    CO[:] = [(None, MONT), (0.0, [])]
    log, err = run("tt-mont")
    reg7 = jr(os.path.join(PJ, "tt-mont", "sources.json"))
    dl7 = [r[1] for r in REC if r[0] == "dl"]
    ok(err is None and dl7 == ["vidMONTAGE1", "vidCLEANAA1"] and "next video: a montage (12 cuts in 12 s" in log
       and (reg7.get("1") or {}).get("id") == "vidCLEANAA1",
       f"a montage after ONE download: its other moments are never tried ({dl7})")
    r7 = [r for r in rows("tt-mont") if r.get("reason") == "source cut / black flash inside"]
    w7 = (r7[0].get("window") or {}) if r7 else {}
    ok(w7.get("mont") == "1" and w7.get("ev") == 12 and w7.get("long") == 1.0 and w7.get("have") == 12.5 and "runs" not in w7,
       f"its row: the montage verdict for shot 1 (a later run's montage memory reads it) ({w7})")
    os.environ["YTA_NO_TWO_TAKE"] = "1"                   # (one cut at 4 s: two clean takes would fill it - the after-cut rule here)
    try:
        project("tt-after", [(1, 0.0, {"queries": ["hanse explorer after cut"]}), (2, 8.0, {"queries": ["deck nothing"]})])
        HITS["hanse explorer after cut"] = ["vidAFTERCUT"]
        CO[:] = [(None, [4.0]), (0.0, [])]
        log, err = run("tt-after")
    finally:
        os.environ.pop("YTA_NO_TWO_TAKE", None)
    st7 = [r[2] for r in REC if r[0] == "dl"]
    reg7b = jr(os.path.join(PJ, "tt-after", "sources.json"))
    ok(err is None and len(st7) == 2 and abs(st7[1] - (st7[0] + 4.1)) < 0.01 and "the take that starts right after its cut at" in log
       and abs((reg7b.get("1") or {}).get("from", 0) - st7[1]) < 0.01,
       f"one cut at 4 s: the next try starts 0.1 s past it and is the shot's clip ({st7})")
    r7b = [r for r in rows("tt-after") if r.get("reason") == "source cut / black flash inside"]
    w7b = (r7b[0].get("window") or {}) if r7b else {}
    ok(w7b.get("ev") == 1 and w7b.get("after") == 4.0 and w7b.get("long") == 8.5 and "mont" not in w7b and "runs" not in w7b,
       f"its row: one cut, where it ends, its longest clean run - no montage ({w7b})")

    # ================================================================ 8. the shorter take's shown tail
    print("8. the shorter take's tail: a cut in the part the build shows -> the clip ends at the clean take")
    project("tt-tail", [(1, 0.0, {"queries": ["hanse explorer tail"]}), (2, 8.0, {"queries": ["deck nothing"]})])
    HITS["hanse explorer tail"] = ["vidTAILAAA1", "vidTAILBBB1", "vidTAILCCC1"]
    CO[:] = [(None, MONT), (None, MONT), (0.0, [8.0])]
    log, err = run("tt-tail")
    reg8 = jr(os.path.join(PJ, "tt-tail", "sources.json"))
    e8 = reg8.get("1") or {}
    dl8 = [r for r in REC if r[0] == "dl"]
    tr8 = [r for r in REC if r[0] == "trim"]
    take8 = round(9.5 * F.SHORT_TAKE, 2)
    ok(err is None and len(dl8) == 3 and abs(dl8[-1][3] - (take8 + F.EXTRA)) < 0.01 and e8.get("id") == "vidTAILCCC1",
       f"2 cut refusals -> the shorter take ({take8} s + {F.EXTRA:.0f} s downloaded) ({[r[1:] for r in dl8]})")
    ok(tr8 == [("trim", "shot_1.mp4", 0.0, take8, None)] and "the clip ends at the clean take" in log
       and abs(e8.get("to", 0) - e8.get("from", 0) - take8) < 0.01,
       f"a cut at 8 s - inside what the build shows (8 + 0.42 + 0.7 = 9.12 s), past the checked {take8} s: cut to the take "
       f"({tr8}; " + next((ln for ln in log.splitlines() if "clean take" in ln), "-")[-90:] + ")")
    project("tt-tail2", [(1, 0.0, {"queries": ["hanse explorer tail two"]}), (2, 8.0, {"queries": ["deck nothing"]})])
    HITS["hanse explorer tail two"] = ["vidTAILDDD1"]
    CO[:] = [(0.0, [11.0])]
    log, err = run("tt-tail2")
    ok(err is None and not [r for r in REC if r[0] == "trim"] and "the clip ends at the clean take" not in log,
       "the full take (9.5 s checked, 9.12 s shown): a cut past both - untouched")
    project("tt-tail3", [(1, 0.0, {"queries": ["hanse explorer tail three"]}), (2, 8.0, {"queries": ["deck nothing"]})],
            plan_extra={"cut_mix": "dissolves", "dissolve_len": 1.5})
    HITS["hanse explorer tail three"] = ["vidTAILEEE1"]
    CO[:] = [(0.0, [9.9])]
    log, err = run("tt-tail3")
    ok(err is None and [r for r in REC if r[0] == "trim"] == [("trim", "shot_1.mp4", 0.0, 9.5, None)]
       and "the clip ends at the clean take" in log,
       "a dissolve style's 1.5 s lead shows 10.2 s of the full take: a cut at 9.9 s -> the clip ends at the checked 9.5 s")

    # ================================================================ 9. twotake.apply
    print("9. twotake.apply: idempotent, the template stays on its shot, never twice, never beside another process")
    d9 = os.path.join(PJ, "tt-apply")
    os.makedirs(os.path.join(d9, "media"), exist_ok=True)
    jw(os.path.join(d9, "words.json"), {"duration": 20.0, "words": WORDS})
    p9 = {"subject": "x", "shots": [
        {"id": 1, "start": 0.0, "kind": "video", "queries": ["q1", "q1b"], "must_show": "m1", "must_show_en": "m1 en", "entry": 2,
         "template": {"type": "serif_title", "title": "T"}, "transition": "smash",
         "overlays": [{"type": "tag", "at": 1.0, "text": "A"}, {"type": "tag", "at": 5.0, "text": "B"}]},
        {"id": 2, "start": 8.0, "kind": "video", "queries": ["q2"], "must_show": "m2"},
        {"id": 4, "start": 14.0, "kind": "video", "queries": ["q4"], "must_show": "m4"}]}
    vid9 = {"platform": "youtube", "id": "vidAPPLY001", "title": "T9", "channel": "C9", "url": "https://www.youtube.com/watch?v=vidAPPLY001",
            "license": "Creative Commons", "query": "q1"}
    r9 = {"1": dict(vid9, file="media/shot_1.mp4", **{"from": 100.0, "to": 105.1}, kind="video", match=0.4, slide_p=0.0,
                    two={"at": 3.6, "file": "media/shot_1_two.mp4", "from": 105.3, "to": 111.0, "match": 0.3, "pics": ["00ff00ff00ff00ff"]}),
          "2": dict(vid9, id="vidOTHER0002", file="media/shot_2.mp4", **{"from": 5.0, "to": 12.0}, kind="video"),
          "4": dict(vid9, id="vidOTHER0004", file="media/shot_4.mp4", **{"from": 5.0, "to": 12.0}, kind="video")}
    jw(os.path.join(d9, "plan.json"), p9)
    jw(os.path.join(d9, "sources.json"), r9)
    for f_ in ("shot_1.mp4", "shot_1_two.mp4", "shot_2.mp4", "shot_4.mp4"):
        open(os.path.join(d9, "media", f_), "wb").write(b"\0" * 100)
    said = []
    n9 = TT.apply("tt-apply", say=said.append)
    pl9, rg9 = jr(os.path.join(d9, "plan.json")), jr(os.path.join(d9, "sources.json"))
    S9 = pl9["shots"]
    ok(n9 == 1 and [s["id"] for s in S9] == [1, 5, 2, 4] and [s["start"] for s in S9] == [0.0, 3.6, 8.0, 14.0],
       f"one split: the new shot 5 = the highest id + 1 (ids with a gap), in start order ({[(s['id'], s['start']) for s in S9]})")
    ok(S9[0].get("template") == {"type": "serif_title", "title": "T"} and S9[0].get("transition") == "smash" and "template" not in S9[1]
       and [o["text"] for o in S9[0]["overlays"]] == ["A"] and [(o["text"], round(o["at"], 3)) for o in S9[1]["overlays"]] == [("B", 1.4)],
       "the template (and its own transition) stay on the shot; the overlays split by time")
    ok({k: v for k, v in S9[1].items() if k != "overlays"} == {"id": 5, "start": 3.6, "kind": "video", "queries": ["q1", "q1b"],
                                                               "must_show": "m1", "must_show_en": "m1 en", "entry": 2, "two_of": 1},
       f"the new shot: the line's searches / must_show (+ English) / list entry, two_of ({S9[1]})")
    ok(list(rg9) == ["1", "5", "2", "4"] and "two" not in rg9["1"] and rg9["1"] == {k: v for k, v in r9["1"].items() if k != "two"}
       and rg9["5"] == dict(vid9, file="media/shot_1_two.mp4", **{"from": 105.3, "to": 111.0}, kind="video", match=0.3,
                            pics=["00ff00ff00ff00ff"], two_of=1),
       f"sources.json in plan order: the shot's row without 'two', the new row = the video + the 2nd piece ({rg9['5']})")
    ok(said and "shot 1: split at 3.60 s (the word 'captain') - its 2nd clean take is shot 5" in said[0], f"it says so ({said})")
    b_plan, b_src = open(os.path.join(d9, "plan.json"), "rb").read(), open(os.path.join(d9, "sources.json"), "rb").read()
    ok(TT.apply("tt-apply", say=said.append) == 0 and open(os.path.join(d9, "plan.json"), "rb").read() == b_plan
       and open(os.path.join(d9, "sources.json"), "rb").read() == b_src, "applied again: 0, both files byte for byte")
    jw(os.path.join(d9, "sources.json"), r9)              # (a write cut short: the plan split, sources.json still waiting)
    n9b = TT.apply("tt-apply", say=said.append)
    pl9b, rg9b = jr(os.path.join(d9, "plan.json")), jr(os.path.join(d9, "sources.json"))
    ok(n9b == 1 and [s["id"] for s in pl9b["shots"]] == [1, 5, 2, 4] and "two" not in rg9b["1"] and rg9b.get("5", {}).get("two_of") == 1
       and "6" not in rg9b, "a write cut short (plan.json split, sources.json not): finished by the next call - never a 2nd split")
    # never while ANOTHER process holds the project
    jw(os.path.join(d9, "plan.json"), p9)
    jw(os.path.join(d9, "sources.json"), r9)
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    jw(os.path.join(d9, ".fetch.lock"), {"pid": sleeper.pid, "what": "footage fetch (studio.fetch)", "started": __import__("time").time()})
    b_plan = open(os.path.join(d9, "plan.json"), "rb").read()
    n9c = TT.apply("tt-apply", say=said.append)
    ok(n9c is None and open(os.path.join(d9, "plan.json"), "rb").read() == b_plan,
       "a fetch running in ANOTHER process holds the project: nothing written (None)")
    jw(os.path.join(d9, ".fetch.lock"), {"pid": os.getpid(), "what": "footage fetch (studio.fetch)", "started": __import__("time").time()})
    ok(TT.apply("tt-apply", say=said.append) == 1, "the fetch's own process (its end, inside its lock) goes through")
    os.remove(os.path.join(d9, ".fetch.lock"))
    # a shot that changed since: its 1st take stays, the record goes
    for why_, mod in (("is gone", lambda p, r: os.remove(os.path.join(d9, "media", "shot_1_two.mp4"))),
                      ("a card shot now", lambda p, r: p["shots"][0].update(kind="card")),
                      ("no longer falls inside", lambda p, r: r["1"]["two"].update(at=8.5))):
        p_, r_ = json.loads(json.dumps(p9)), json.loads(json.dumps(r9))
        if not os.path.exists(os.path.join(d9, "media", "shot_1_two.mp4")):
            open(os.path.join(d9, "media", "shot_1_two.mp4"), "wb").write(b"\0" * 100)
        mod(p_, r_)
        jw(os.path.join(d9, "plan.json"), p_)
        jw(os.path.join(d9, "sources.json"), r_)
        said.clear()
        n_ = TT.apply("tt-apply", say=said.append)
        rgx, plx = jr(os.path.join(d9, "sources.json")), jr(os.path.join(d9, "plan.json"))
        ok(n_ == 0 and "two" not in rgx["1"] and len(plx["shots"]) == 3 and said and why_ in said[0],
           f"not split - {why_}: it keeps its 1st take, the record goes ({said[:1]})")
    # review.fill's split: the SAME function, byte for byte what fill wrote before
    s_ = {"id": 7, "start": 10.0, "kind": "video", "queries": ["a"], "must_show": "m", "must_show_en": "me", "entry": 3,
          "ms_search": True, "template": {"type": "x"}, "overlays": [{"at": 1.0, "text": "A"}, {"at": 6.5, "text": "B"}, {"text": "C"}]}
    d_ = 12.0
    ov = s_["overlays"]
    old = {"id": 9, "start": round(s_["start"] + d_ / 2, 2), "kind": "video", "queries": s_["queries"], "must_show": s_.get("must_show"),
           **({"must_show_en": s_["must_show_en"]} if s_.get("must_show_en") else {}), **({"entry": s_["entry"]} if s_.get("entry") else {}),
           **({"ms_search": True} if s_.get("ms_search") else {}),
           "overlays": [dict(o, at=max(0.3, o["at"] - d_ / 2)) for o in ov if o.get("at", 0) >= d_ / 2]}
    old_parent = [o for o in ov if o.get("at", 0) < d_ / 2]
    new = TT.split_shot(s_, d_ / 2, 9)
    ok(json.dumps(new) == json.dumps(old) and s_["overlays"] == old_parent and s_.get("template") == {"type": "x"},
       "split_shot(s, d / 2, max + 1) = review.fill's own split, key for key (the 2nd half, the overlays, the template stays)")
    rsrc = open(os.path.join(ROOT, "studio", "review.py"), encoding="utf-8").read()
    ssrc = open(os.path.join(ROOT, "studio", "slice.py"), encoding="utf-8").read()
    fsrc = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    asrc = open(os.path.join(ROOT, "studio", "assembly.py"), encoding="utf-8").read()
    fill_ = rsrc[rsrc.index("def fill(slug, targets):"):]
    split_ = rsrc[rsrc.index("def split(slug, ids=None"):rsrc.index("def split(slug, ids=None") + 4000]
    ok("_TT.split_shot(s, d / 2, nxt)" in fill_[:fill_.index("plan[\"shots\"] = sorted(S + new")]
       and '"overlays": [dict(o, at=max(0.3, o["at"] - d / 2))' not in rsrc,
       "review.fill splits a long shot with split_shot (its old inline copy is gone)")
    ok("_TT.apply(slug)" in split_ and split_.index("_OWN.apply(slug)") < split_.index("_TT.apply(slug)")
       and "twotake.apply(slug" in ssrc and ssrc.index("ownshot.apply(slug)") < ssrc.index("twotake.apply(slug"),
       "studio.review (before every look) and studio.slice (before every render) split the waiting shots, after the own files")
    fin_ = fsrc[fsrc.index("def _finish(cx):"):fsrc.index("def _finish(cx):") + 4000]
    ok("_two_apply(cx)" in fin_ and fin_.index("_two_apply(cx)") < fin_.index("sheets(cx.slug)"),
       "the fetch's end (inside its lock) splits them - before its contact sheets")
    ok('YTA_NO_TWO_TAKE="1"' in asrc[asrc.index("_ENV = dict("):asrc.index("_ENV = dict(") + 400],
       "the assembly line's fetches: no two-take (its parts render while its fetch runs)")

    # ================================================================ 10. a redo shot never two-takes (fixer, finding 1)
    print("10. a redo shot: a window with two clean takes stays refused for its cut - review redo knows only the shots it asked for")
    WIN["vidTWOREDO1"] = win1
    d10 = project("tt-redo", [(1, 0.0, {"queries": ["hanse explorer redo"], "miss": "soft"}),
                              (2, 8.0, {"queries": ["deck light redo"]})])
    for f_ in ("shot_1.mp4", "shot_2.mp4"):
        shutil.copyfile(win_clean, os.path.join(d10, "media", f_))
    old10 = {"platform": "youtube", "id": "vidOLDCLIP1", "title": "old clip", "channel": "Old Channel",
             "url": "https://www.youtube.com/watch?v=vidOLDCLIP1", "license": "Creative Commons Attribution license (reuse allowed)",
             "file": "media/shot_1.mp4", "from": 10.0, "to": 19.5, "kind": "video", "query": "old", "match": 0.2}
    jw(os.path.join(d10, "sources.json"), {"1": old10, "2": dict(old10, id="vidOLDCLIP2", file="media/shot_2.mp4",
                                                                 url="https://www.youtube.com/watch?v=vidOLDCLIP2")})
    HITS["hanse explorer redo"] = ["vidTWOREDO1"]
    log, err = run("tt-redo", redo=[1])
    reg10, plan10 = jr(os.path.join(d10, "sources.json")), jr(os.path.join(d10, "plan.json"))
    ok(err is None and any(r[0] == "dl" and r[1] == "vidTWOREDO1" for r in REC) and "two clean takes from one clip" not in log
       and "cut / black flash inside the clip" in log and "two clean takes, but" not in log,
       "the redo fetch downloaded the window and refused it for its cut, as before: "
       + next((ln for ln in log.splitlines() if "cut / black flash" in ln), "-")[:150] + f" ({err!r})")
    ok([s["id"] for s in plan10["shots"]] == [1, 2] and not any(isinstance(v, dict) and (v.get("two") or v.get("two_of"))
                                                              for v in reg10.values())
       and not [f for f in os.listdir(os.path.join(d10, "media")) if "_two" in f],
       f"no 'two', no new shot, no 2nd piece on disk: its check, put-back and 2nd look see every shot it changed "
       f"({[s['id'] for s in plan10['shots']]}, shot 1 = {(reg10.get('1') or {}).get('id')})")

    # ================================================================ 11. the 2nd piece's overlay / SigLIP checks (fixer, finding 2)
    print("11. the 2nd take gets the clip check's overlay check and SigLIP's slide / 3D render - either leaves the video")
    WIN.update({"vidTWOOVL01": win1, "vidCLEANOV1": win_clean, "vidTWOSLD01": win1, "vidCLEANSL1": win_clean})
    from studio import review as RV
    for nm_, vid_, ok_vid, fake, why_ in (
            ("overlay", "vidTWOOVL01", "vidCLEANOV1", "overlay_reason", "burnt-in captions / text bar (3 of 5 frames)"),
            ("slide", "vidTWOSLD01", "vidCLEANSL1", "slide_prob",
             "a 3D render / architectural visualisation, not real footage (picture check: render 0.310 vs wanted 0.500)")):
        slug_ = f"tt-{nm_}"
        d_ = project(slug_, [(1, 0.0, {"queries": [f"hanse explorer {nm_}"]}), (2, 8.0, {"queries": [f"deck light {nm_}"]})])
        HITS.update({f"hanse explorer {nm_}": [vid_, ok_vid], f"deck light {nm_}": ["vidDECKLIT1"]})
        old_fn = getattr(G, fake)
        if fake == "overlay_reason":                     # (only the 2nd piece's file carries it: the 1st and every other clip pass)
            G.overlay_reason = lambda p, lt="", why_=why_, **k: why_ if "_two" in os.path.basename(str(p)) else None
        else:
            G.slide_prob = lambda p, ws=None, lt="", why_=why_: (0.05, why_) if "_two" in os.path.basename(str(p)) else (0.01, None)
        try:
            log, err = run(slug_)
        finally:
            setattr(G, fake, old_fn)
        reg_, plan_ = jr(os.path.join(d_, "sources.json")), jr(os.path.join(d_, "plan.json"))
        dl_ = [r for r in REC if r[0] == "dl" and r[1] == vid_]
        r_ = [r for r in rows(slug_) if str(r.get("source", "")).startswith(vid_ + "@") and str(r.get("reason", "")) == why_]
        ok(err is None and len(dl_) == 1 and f"(two clean takes, but its 2nd take: {why_})" in log
           and "-> next video (left for this run)" in log and (reg_.get("1") or {}).get("id") == ok_vid
           and len(plan_["shots"]) == 2 and not any(isinstance(v, dict) and v.get("two") for v in reg_.values())
           and not [f for f in os.listdir(os.path.join(d_, "media")) if "_two" in f],
           f"{nm_} in the 2nd take only: no two-take, the video left after ONE download (none of its other moments), the shot takes "
           f"the next video ({[r[1:] for r in REC if r[0] == 'dl']}; {err!r})")
        ok(len(r_) == 1 and dl_ and r_[0]["source"] == f"{vid_}@{dl_[0][2] + 5.3:.0f}" and RV._rejected_videos(d_).get(vid_) == {nm_},
           f"its own rejected.jsonl row at the 2nd take, as the clip check writes it - a later redo avoids the video "
           f"({[(r['source'], r['reason'][:40]) for r in r_]}; {RV._rejected_videos(d_)})")

    # ================================================================ 12. a template written while the fetch runs (fixer, finding 3)
    print("12. a template the graphics merge writes WHILE the fetch runs: the split reads the plan as it is then")
    WIN["vidTWOTPL01"] = win1
    d12 = project("tt-tplmid", [(1, 0.0, {"queries": ["hanse explorer graphics"]}), (2, 8.0, {"queries": ["deck light graphics"]})])
    HITS.update({"hanse explorer graphics": ["vidTWOTPL01"], "deck light graphics": ["vidDECKLIT1"]})
    TPL12 = {"type": "corner_tag", "text": "CREW", "at_word": "crew"}

    def merge12():                                       # (graphics-merge writes the LATEST plan.json beside the running fetch)
        p_ = jr(os.path.join(d12, "plan.json"))
        p_["shots"][0]["template"] = dict(TPL12)
        jw(os.path.join(d12, "plan.json"), p_)
    HOOK["vidTWOTPL01"] = merge12
    log, err = run("tt-tplmid")
    pl12 = jr(os.path.join(d12, "plan.json"))
    S12 = {s["id"]: s for s in pl12["shots"]}
    ok(err is None and [s["id"] for s in pl12["shots"]] == [1, 3, 2] and "template" not in S12[1]
       and S12.get(3, {}).get("template") == TPL12,
       f"its plan at the fetch's start had no template, so the fetch two-took shot 1; the template written meanwhile is said on "
       f"'crew' (6.4 s): it went to shot 3 ({[(s['id'], (s.get('template') or {}).get('type')) for s in pl12['shots']]}; {err!r})")
    from studio import tplsync as TSY
    w12 = TSY.word_at(dict(S12.get(3, {"start": 3.6}), end=8.0), WORDS, TPL12)
    t12 = TSY.start(dict(S12.get(3, {"start": 3.6}), end=8.0), WORDS, TPL12, True)[0]
    ok(w12 and w12[0] == 6.4 and t12 > 3.6 + 0.8 and "its template corner_tag goes with its word to shot 3" in log,
       f"on shot 3 it lands on its word ({w12}, on screen at {t12:.2f} s) - never on shot 1's cut, seconds before it is said")
    d12b = os.path.join(PJ, "tt-tplapply")              # its word before the split / the style's own footage shot / on the cut
    os.makedirs(os.path.join(d12b, "media"), exist_ok=True)
    jw(os.path.join(d12b, "words.json"), {"duration": 20.0, "words": WORDS})
    for f_ in ("shot_1.mp4", "shot_1_two.mp4", "shot_2.mp4"):
        open(os.path.join(d12b, "media", f_), "wb").write(b"\0" * 100)
    r12 = {"1": dict(vid9, file="media/shot_1.mp4", **{"from": 100.0, "to": 105.1}, kind="video",
                     two={"at": 3.6, "file": "media/shot_1_two.mp4", "from": 105.3, "to": 111.0}),
           "2": dict(vid9, id="vidOTHER0002", file="media/shot_2.mp4", **{"from": 5.0, "to": 12.0}, kind="video")}
    base_real = TT.base_templates
    for tp_, want_ in (({"type": "corner_tag", "text": "POLAR", "at_word": "polar"}, (True, False)),
                       ({"type": "tt_footage_shot"}, (True, True)),
                       ({"type": "serif_title", "title": "T"}, (True, False))):
        jw(os.path.join(d12b, "plan.json"), {"style": "tt_member_style", "shots": [
            {"id": 1, "start": 0.0, "kind": "video", "queries": ["q1"], "must_show": "m1", "template": dict(tp_)},
            {"id": 2, "start": 8.0, "kind": "video", "queries": ["q2"], "must_show": "m2"}]})
        jw(os.path.join(d12b, "sources.json"), r12)
        TT.base_templates = lambda plan: {"tt_footage_shot"}
        try:
            said = []
            TT.apply("tt-tplapply", say=said.append)
        finally:
            TT.base_templates = base_real
        S_ = {s["id"]: s for s in jr(os.path.join(d12b, "plan.json"))["shots"]}
        got_ = (S_.get(1, {}).get("template") == tp_, S_.get(3, {}).get("template") == tp_)
        ok(got_ == want_ and 3 in S_, f"{tp_['type']}: on shot 1 / on its new shot 3 = {got_} (want {want_}: its word before the "
                                      f"split stays, the style's own footage shot on both, on the cut stays) - "
                                      + (said[0][-80:] if said else "-"))

    # ================================================================ 13. the overlays at the split (fixer, finding 4)
    print("13. the overlays at the split: each on the shot where the build puts it, one on screen at the split runs on across it")
    d13 = os.path.join(PJ, "tt-ovsplit")
    os.makedirs(os.path.join(d13, "media"), exist_ok=True)
    jw(os.path.join(d13, "words.json"), {"duration": 20.0, "words": WORDS})
    for f_ in ("shot_1.mp4", "shot_1_two.mp4", "shot_2.mp4"):
        open(os.path.join(d13, "media", f_), "wb").write(b"\0" * 100)
    OV13 = [{"type": "lower_third", "at": 0.8, "dur": 3.2, "kicker": "K", "text": "A"},
            {"type": "tag", "at": 1.0, "at_word": "crew", "text": "B"},
            {"type": "tag", "at": 5.0, "text": "C"},
            {"type": "stat", "at": 3.0, "dur": 3.2, "value": 45, "label": "D", "text": "D"},
            {"type": "tag", "at": 0.5, "dur": 1.0, "text": "E"},
            {"type": "tag", "at": 2.0, "dur": 7.0, "text": "G"}]
    jw(os.path.join(d13, "plan.json"), {"shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["q1"], "must_show": "m1",
                                                   "overlays": json.loads(json.dumps(OV13))},
                                                  {"id": 2, "start": 8.0, "kind": "video", "queries": ["q2"], "must_show": "m2"}]})
    jw(os.path.join(d13, "sources.json"), r12)
    said = []
    TT.apply("tt-ovsplit", say=said.append)
    S13 = {s["id"]: s for s in jr(os.path.join(d13, "plan.json"))["shots"]}
    o1, o3 = S13.get(1, {}).get("overlays") or [], S13.get(3, {}).get("overlays") or []
    before = {o["text"]: shown(o, 0.0, 8.0) for o in OV13}
    after = dict([(o["text"], shown(o, 0.0, 3.6)) for o in o1] + [(o["text"], shown(o, 3.6, 8.0)) for o in o3])
    ok(sorted(o["text"] for o in o1) == ["A", "D", "E", "G"] and sorted(o["text"] for o in o3) == ["B", "C"]
       and next((o["at"] for o in o3 if o["text"] == "B"), None) == 0.3,
       f"B ('crew', 6.4 s) and C (at 5 s) on the new shot, the rest on shot 1 ({[o['text'] for o in o1]} / {[o['text'] for o in o3]})")
    ok(after == before, f"hf_build's moment and seconds on screen, overlay by overlay, the same before and after the split - never "
                        f"cut short, dropped or shown before its word ({before} / {after})")
    ok(sorted(o["text"] for o in o1 if o.get("span")) == ["A", "D", "G"]
       and next(o for o in o1 if o["text"] == "G").get("dur") == 5.95 and "3 overlay(s) run on across the split (span)" in
       (said[0] if said else ""), "A, D and G run on across the split (\"span\") - G no further than the shot's old end (5.95 s): "
                                  + (said[0][-70:] if said else "-"))

    # ================================================================ 14. a graphics merge after the split (fixer, finding 3)
    print("14. a graphics merge AFTER the split: the shot's row goes onto both shots - never left out")
    from studio import plan_agents as PA, styles as STY
    st14 = STY.get("documentary")
    plan14 = {"style": "documentary", "shots": [
        {"id": 1, "start": 0.0, "kind": "video", "queries": ["q1"], "must_show": "m1", "overlays": [{"type": "tag", "at": 1.0, "text": "OLD"}]},
        {"id": 3, "start": 3.6, "kind": "video", "queries": ["q1"], "must_show": "m1", "two_of": 1, "overlays": [],
         "template": {"type": "corner_tag", "text": "OLD", "at_word": "lars"}},
        {"id": 2, "start": 8.0, "kind": "video", "queries": ["q2"], "must_show": "m2"}]}
    gm14 = {"parts": [{"k": 1, "ids": [1, 2]}], "shots": {"1": [0.0, 8.0], "2": [8.0, 10.3]},
            "kinds": {"1": "video", "2": "video"}}
    got14 = {1: [{"id": 1, "template": {"type": "corner_tag", "text": "CREW", "at_word": "crew"},
                  "overlays": [{"type": "tag", "at": 1.0, "text": "A"}, {"type": "tag", "at": 0.5, "at_word": "checks", "text": "B"}]}]}
    lines14 = PA._gapply(plan14, gm14, got14, st14, set(), WORDS, 9.3)
    S14 = {s["id"]: s for s in plan14["shots"]}
    ok(not any("its row left out" in ln for ln in lines14) and any("its row goes onto shot 1 and shot 3" in ln for ln in lines14),
       "the merge: " + next((ln for ln in lines14 if "row" in ln), "-")[:150])
    ok("template" not in S14[1] and (S14[3].get("template") or {}).get("text") == "CREW",
       f"the row's template is said on 'crew' (6.4 s): on shot 3, replacing the one the split put there; none on shot 1 "
       f"({S14[1].get('template')} / {S14[3].get('template')})")
    ok([(o["text"], bool(o.get("span"))) for o in S14[1].get("overlays") or []] == [("A", True)]
       and [(o["text"], round(o["at"], 2)) for o in S14[3].get("overlays") or []] == [("B", 0.3)],
       f"its overlays where they land: A on shot 1 (on screen past the split: span), B on 'checks' (4.4 s) on shot 3 "
       f"({S14[1].get('overlays')} / {S14[3].get('overlays')})")
    plan14b = json.loads(json.dumps(plan14))
    plan14b["shots"][0]["template"] = {"type": "corner_tag", "text": "X", "at_word": "polar"}
    PA._gapply(plan14b, gm14, {1: [{"id": 1, "template": None}]}, st14, set(), WORDS, 9.3)
    ok(not any(s.get("template") for s in plan14b["shots"]), "a row's \"template\": null takes the template off both shots")
finally:
    if sleeper is not None:
        with contextlib.suppress(Exception):
            sleeper.kill()
            sleeper.wait(timeout=10)
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
