# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Photo treatments ("photo fx", 2026-12-03): the chooser. A video made mostly of photos is not a slideshow - roughly 1 photo in
5-10 (at most 1 in 3) gets a TREATMENT for its one shot, the rest stay plain full-frame photos with their camera move (studio/stillmotion.py):

  frame     the photo as a framed card on a dark grid, a short caption under it
  print     a white-border print, tilted, over a blurred dark copy of itself
  twoup     two framed photos side by side (this shot's and the shot before's), a small label each
  nametag   a portrait in a rounded frame with the name the narrator says
  bignum    the photo dimmed, the one number the narrator says over it (the only see-through one)

This module decides WHERE (the switch, the plan record, the chooser, the text rules); studio/photofx_draw.py draws (geometry, CSS,
the timeline). A treatment is NOT a shot["template"]: it is its own key, drawn by hf_build OVER the untouched base still, so a
treatment that cannot be drawn leaves the plain photo with its move (the fallback), and no "movement", "beat", "layout" or
"template" is ever written or changed here.

THE SWITCH: flags.photofx() - YTA_PHOTOFX, default ON. Off (YTA_PHOTOFX=0 on one PC): record() gives None, assign() returns 0
before it reads a shot (picks already in a plan are left where they are, and not drawn), plan.json / pages / exports as before.

THE RECORD plan["photofx"] = {"v": 1, "seed": <16 hex>, "profile": "lite" | "full"} - written by plan_gemini.finish only
(record()), for a style plan (motion + theme + cuts_only) that is not a commentary, not a GTA style, has no icons / word captions
and keeps the picked still moves. Nothing is treated without it: every older project, hand plan and fixture is untouched.
  seed      sha256("phx1|" + slug)[:16] - the same on every PC
  profile   "lite" on a small PC (scenes._lite(), frozen at finish like the scenes): no hold tween, flat shadows
  never     (by hand) ["print", ...]: types never offered in this video
A hand plan may carry {"v": 1} alone (seed from the main slug, profile lite); a style's "photofx": false = none in its videos.

THE PICK shot["photofx"] = {"type", "by": why in words, "fit": score, "v": {...}, "text": {...}, "pair": {"id", "file"}}
  by        marks it as the chooser's own: dropped and picked again on every pass (stillmotion.picked's contract); a hand pick
            without "by" is kept as written and counted as a neighbour
  v         frame {"tilt": 1.2 | -1.2, "enter": left | right | rise}; print {"tilt": 2.5 | -2.5}; the others {}
  text      (left out when empty) frame / print {"cap"}; twoup {"l", "r"}; nametag {"name", "at"}; bignum {"num", "unit", "at"}
            ("at" = the word's start in seconds from the shot's start)
  pair      twoup only: the shot before (its id + its picture, project-relative) - the left card

THE RULES (assign), in numbers. A photo stays PLAIN when: it is not a full-frame photo file of its own (a screenshot, a web page,
a flagged portrait, an AI picture, a HUD shot, a clip); it has a template, an overlay, a card, a layout, a url, a burn, a
transition or a movement of its own; its picture is unreadable or a document (or its beat is "document"); a text of an earlier
shot is held over it; a neighbour is a graphic (a template, a card, a text, an inset) or a template started in the 8 s before it;
a neighbour has no file; it is the first or last shot or starts before 12 s; it is shorter than 3 s or longer than 9 s; it or the
next shot does not come in on a hard cut (a treatment is opaque until its cut); no type reaches FIT_MIN = 55; the pacing says no.
No video with fewer than 10 photos or fewer than 6 candidates gets any.
PACING: at most N = min(round(share x photos), floor(3 x minutes)), share 0.18-0.32 (rising with the share of photos in the
video); two treated photos at least 3 shots and 8 s apart; at most 3 in any 60 s, 1 in the first minute; never the same type
twice running; caps a type (bignum max(2, P // 25), twoup max(1, P // 20), nametag max(1, P // 15), frame and print
max(2, ceil(0.4 N)) each and max(2, ceil(0.6 N)) together); texts 20 s apart; one name tag a name.
THE PASS, in rounds until one adds nothing: the photos by priority (the best fit first) under every rule but "twice running";
then, in video order, a pick of the round with the type of the treated photo before or after it takes another of its options or
is dropped. Fixed and hand picks are never dropped; every rule holds across fixed + new picks in the result.
TEXT is never invented and never cut: a caption is the shot's own planner-written must_show (2-5 words, mostly SPOKEN over the
shot, every digit of it spoken), a name is a name the narrator says over the shot that the plan also names, a number is the
one number said over the shot. Deterministic: no clock, no random state - the same plan + pictures + words give the same picks.

FALLBACK: at pick time every option is drawn dry (photofx_draw.layout with the real picture's numbers) - one that refuses is
replaced by the next option, then PLAIN; at build time a failing draw is rolled back by hf_build and the photo plays plain.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import bisect, hashlib, json, math, os, re

TYPES = ("frame", "print", "twoup", "nametag", "bignum")
CARD = ("frame", "print", "twoup", "nametag")      # opaque full-frame stages (bignum is the one see-through treatment)
FIT_MIN = 55                      # no option of a photo reaches this score: it stays plain
START_MIN = 12.0                  # s: nothing is treated before it
LEN_MIN, LEN_MAX = 3.0, 9.0       # s: a treated shot's length
REACH = 8.0                       # s: a template that started this long before (tplsync.REACH) may still hold an item over the shot
MIN_STILLS, MIN_CANDS = 10, 6     # the video gate: fewer photos / fewer candidates than this = no treatment at all
PER_MIN = 3.0                     # at most this many treated photos a minute of video (the budget's second limit)
GAP_SHOTS, GAP_S = 3, 8.0         # two treated photos: at least this index gap (two shots between) and this far apart
WIN_S, WIN_MAX = 60.0, 3          # at most WIN_MAX treated starts in any WIN_S window
HOOK_S = 60.0                     # brain.HOOK_S: at most one treated photo starts before it
TEXT_GAP = 20.0                   # s between two treatments that carry text
CAP_LIMITS = {"frame": (5, 34), "print": (5, 30), "twoup": (3, 22)}     # a caption's most words / characters
_EXT = (".jpg", ".jpeg", ".png", ".webp")
_NOCAP = re.compile("footage|b-?roll|stock|videos?|clips?|4k|hd|cinematic|establishing|time-?lapse|slow motion|drone|aerial|"
                    "close-?up|wide shot", re.I)                        # a search phrase, not a caption
_TRAIL = re.compile(r"\s+(?:photo|photograph|picture|image|portrait|shot)\s*$", re.I)
_TOK = re.compile(r"\d+(?:[.,]\d+)*|[^\W\d_]+")
_DIGIT = re.compile(r"\d")
_YEAR = re.compile(r"^(?:19|20)\d\d$")
_CUR = "$" + chr(0x20AC) + chr(0xA3)                                    # a leading dollar / euro / pound sign stays on a number
_NUM = re.compile("^[" + _CUR + r"]?\d[\d,.]*%?[kKmMbB]?$")
_EDGE = '.,;:!?"()[]{}' + "'" + "".join(chr(c) for c in (0x201C, 0x201D, 0x2018, 0x2019, 0x2026))   # a word's edge punctuation
_SENT = ".,;:!?"
UNITS = frozenset("""percent million billion thousand feet foot meters metres miles knots tons tonnes years days hours dollars
euros gallons liters litres horsepower mph kg km""".split())
_STOP = frozenset("""the and for with from that this these those into over under than then just only also more most very what
when where which who whom whose why how all any each every some such their there here they them his her its our your you are
was were been being has have had not but out off one two new old about after before between during through while will would
can could should""".split())


class _Words(list):
    """a transcript already cleaned by _clean (the chooser cleans the whole one once)"""


def _f(v, d=0.0):
    try:
        return float(v) if not isinstance(v, bool) and v is not None else d
    except (TypeError, ValueError):
        return d


def _clean(words):
    """words.json's words -> [{"w", "s", "e"}] with numbers for s / e (an entry without a start is left out)"""
    if isinstance(words, _Words):
        return words
    out = _Words()
    for w in words or []:
        if not isinstance(w, dict) or isinstance(w.get("s"), bool) or not isinstance(w.get("s"), (int, float)):
            continue
        s = float(w["s"])
        out.append({"w": str(w.get("w") or ""), "s": s, "e": _f(w.get("e"), s)})
    return out


def _toks(text):
    """a text's tokens, casefolded: words of letters, numbers whole ("11.2", "1,200" -> "1200")"""
    return [t.replace(",", "") if t[0].isdigit() else t for t in _TOK.findall(str(text or "").casefold())]


def _content(toks):
    return [t for t in toks if not t[0].isdigit() and len(t) >= 3 and t not in _STOP]


def _beat(s):
    """the shot's EXPLICIT beat (the planner's / the Balance's tag), "" when it has none"""
    return str((s or {}).get("beat") or "").strip().lower()


def _seed(slug):
    return hashlib.sha256(("phx1|" + str(slug)).encode("utf-8")).hexdigest()[:16]


def _idkey(v):
    return (0, v, "") if isinstance(v, (int, float)) and not isinstance(v, bool) else (1, 0, str(v))


# ------------------------------------------------------------------ the switch + the plan record
def on():
    """photo treatments are on (flags.photofx(): YTA_PHOTOFX, default ON)"""
    from studio import flags
    return flags.photofx()


def record(slug, plan):
    """the plan record plan_gemini.finish writes for a NEW style plan -> {"v": 1, "seed", "profile"} or None (no key is written:
    the switch is off, or the plan is not a plain style plan - no motion / theme / clean cuts, a commentary, a GTA style or game
    tags, icons, word captions, the old still cycle, or the style's own "photofx": false). A style's own list "never" is kept."""
    if not on() or not isinstance(plan, dict):
        return None
    if not plan.get("motion") or not plan.get("theme") or plan.get("cuts_only") is not True:
        return None
    if plan.get("photofx") is False or plan.get("commentary") or plan.get("icons") or plan.get("word_captions"):
        return None
    if str(plan.get("still_moves") or "doc_calm").lower() not in ("doc_calm", "auto"):
        return None
    from studio import gtakit, styles
    if plan.get("style") in styles.GTA_STYLES or gtakit.tags_cfg(plan) is not None:
        return None
    try:
        from studio import scenes
        lite = bool(scenes._lite())
    except Exception:                                  # noqa: BLE001 - cannot tell: the light one
        lite = True
    rec = {"v": 1, "seed": _seed(slug), "profile": "lite" if lite else "full"}
    own = plan.get("photofx")
    if isinstance(own, dict) and isinstance(own.get("never"), list):
        rec["never"] = [str(t) for t in own["never"]]
    return rec


def picked(p):
    """a pick the chooser wrote (it carries "by"): picked again on every pass; a pick without it is the plan's own, kept"""
    return isinstance(p, dict) and "by" in p


def _still(s, r):
    """a shot a treatment may sit on: a photo shot (never a screenshot) drawn full frame from its own picture file - not a web
    page, a flagged portrait, an AI picture or a HUD shot"""
    from studio import stillmotion as SM
    r = r if isinstance(r, dict) else {}
    return bool(s.get("kind") == "image" and SM.full_still(s, r) and str(r.get("file") or "").lower().endswith(_EXT)
                and r.get("platform") != "web" and not r.get("portrait") and not r.get("ai") and not s.get("hud"))


# ------------------------------------------------------------------ the text: never invented, never cut
def _within(words, lo, hi):
    return [w for w in _clean(words) if lo <= w["s"] < hi]


def caption(shot, words, start, end, plan, max_words, max_chars):
    """the shot's caption, or None: its must_show as the planner wrote it (plan "ms_marked", no "ms_search" / "ms_parent" copy),
    one trailing "photo" / "picture" ... word removed, 2..max_words words and at most max_chars characters, no "<", no search
    word (_NOCAP), at least 60 % of its content words spoken within 0.5 s of the shot and every number in it spoken. Never cut."""
    if not isinstance(shot, dict) or (plan or {}).get("ms_marked") is not True:
        return None
    if shot.get("ms_search") or shot.get("ms_parent") or not isinstance(shot.get("must_show"), str):
        return None
    text = shot["must_show"].strip()
    tail = _TRAIL.search(text)
    if tail and not any(tail.group().strip().casefold() in _toks(w["w"]) for w in _within(words, start - 0.5, end + 0.5)):
        text = text[:tail.start()]                     # (a media label the narrator does not say; a spoken last word stays)
    text = text.rstrip(" ,;:-")
    n = len(text.split())
    if n < 2 or n > int(max_words) or len(text) > int(max_chars) or "<" in text or any(ord(c) < 32 for c in text):
        return None
    if _NOCAP.search(text):
        return None
    toks = _toks(text)
    content, digits = _content(toks), [t for t in toks if t[0].isdigit()]
    if not content and not digits:
        return None                                    # (nothing in it the narrator could be checked against)
    said = set()
    for w in _within(words, start - 0.5, end + 0.5):
        said.update(_toks(w["w"]))
    if any(d not in said for d in digits):
        return None
    if content and 10 * sum(1 for c in content if c in said) < 6 * len(content):
        return None
    return text


def _runs(words):
    """the names the narrator says, whole (subjectpool.name_runs), [] when they cannot be read"""
    try:
        from studio import subjectpool as SP
        return SP.name_runs(_clean(words))
    except Exception:                                  # noqa: BLE001 - no names: no name tag, never a stop
        return []


def _name(shot, runs, start, end):
    hay = [str(shot.get("must_show") or "")]
    qs = shot.get("queries")
    if isinstance(qs, (list, tuple)) and qs:
        hay.append(str(qs[0] or ""))
    hay = [h.casefold() for h in hay if h.strip()]
    hits = []
    for r in runs:
        nm = str(r.get("name") or "")
        if not (start <= _f(r.get("s"), -1.0) < end) or not nm or not 1 <= len(r.get("words") or []) <= 4 or len(nm) > 26:
            continue
        if any(nm.casefold() in h for h in hay):
            hits.append((nm, round(_f(r.get("s")) - start, 2)))
    return hits[0] if len({x[0].casefold() for x in hits}) == 1 else None     # (two different names over one face: no tag)


def spoken_name(shot, words, start, end):
    """(name, at) or None: the first name the narrator starts saying over the shot (1-4 words, at most 26 characters) that the
    shot's must_show or first search also names; at = its first word's start, seconds from the shot's start"""
    return _name(shot, _runs(words), start, end)


def spoken_number(words, start, end):
    """(num, unit, at) or None: the ONE number said over the shot - a token with a digit, its edge punctuation removed (a
    leading currency sign and a trailing % stay), bare years 1900-2099 not counted; it must read like a number, be at most 9
    characters and be said at least 0.3 s after the start and 1.6 s before the end. unit = the next spoken word when it is a
    unit (UNITS), else "". Never a spelled-out number."""
    ws = _clean(words)
    found = []
    for k, w in enumerate(ws):
        if not (start <= w["s"] < end) or not _DIGIT.search(w["w"]):
            continue
        t = w["w"].strip().lstrip(_EDGE.replace(".", "").replace(",", "")).rstrip(_EDGE + "-" + chr(0x2013) + chr(0x2014))
        if _YEAR.match(t):
            continue
        found.append((k, t))
    if len(found) != 1:
        return None
    k, t = found[0]
    s = ws[k]["s"]
    if not _NUM.match(t) or len(t) > 9 or s - start < 0.3 or end - s < 1.6:
        return None
    unit = ""
    if k + 1 < len(ws) and ws[k]["w"].strip().rstrip('"' + "')]")[-1:] not in _SENT:   # ("40. Feet ...": no unit)
        u = ws[k + 1]["w"].strip().strip(_EDGE)
        unit = u if u.lower() in UNITS else ""
    return t, unit, round(s - start, 2)


def _same(a, b, runs, spans):
    if _beat(a) == "compare":
        return True
    try:
        (a0, a1), (b0, b1) = spans
        na = {str(r.get("name") or "").casefold() for r in runs if a0 <= _f(r.get("s"), -1.0) < a1}
        nb = {str(r.get("name") or "").casefold() for r in runs if b0 <= _f(r.get("s"), -1.0) < b1}
    except (TypeError, ValueError):
        na = nb = set()
    if (na & nb) - {""}:
        return True
    q = lambda s: set(_content(_toks(s["queries"][0]))) if isinstance(s.get("queries"), (list, tuple)) and s["queries"] else set()
    qa, qb = q(a), q(b)
    return bool(qa | qb) and len(qa & qb) / len(qa | qb) >= 0.34


def same_subject(a, b, words, spans):
    """two neighbouring photos show one subject (a two-up may pair them): a = the EARLIER shot, b = the later one, spans =
    ((a start, a end), (b start, b end)). True when a's own beat is "compare", or a name the narrator says starts in both
    spans, or the content words of their first searches overlap (Jaccard >= 0.34)"""
    return _same(a, b, _runs(words), spans)


# ------------------------------------------------------------------ the chooser
def _texty(p):
    """a pick that puts text on the frame (a number, a name, labels, a caption)"""
    return p.get("type") in ("bignum", "nametag") or bool(p.get("text"))


def _tagname(p):
    t = p.get("text")
    return str(t.get("name") or "").casefold() if p.get("type") == "nametag" and isinstance(t, dict) else ""


def assign(shots, reg, plan, root, words=None, info_of=None, repick=True, fixed=(), log=None):
    """the treatment chooser: write "photofx" on the photos that get one -> how many shots carry a treatment after the pass. It
    runs AFTER the fetch (the picture must exist), beside the still-move picker (slice, render_parts, hf_build). The chooser's
    own picks ("by") are dropped and picked again (repick=False: kept as frozen unless the shot is no longer a bare photo, none
    added - a render part plays the whole video's picks); a hand pick (no "by") and the picks of `fixed` shot ids (parts not
    built again) are kept and counted as neighbours, so every rule holds across fixed + new picks. words = words.json's words
    (None: read from the main project); info_of(sources entry) -> stillmotion.picture_info (default: info_for on the file).
    Returns 0 and touches nothing when the switch is off, the plan has no record {"v": 1}, no motion, no clean cuts, or the old
    still cycle. Deterministic."""
    plan = plan if isinstance(plan, dict) else {}
    if not on():
        return 0
    rec = plan.get("photofx")
    if not isinstance(rec, dict) or rec.get("v") != 1 or isinstance(rec.get("v"), bool):
        return 0
    if not plan.get("motion") or plan.get("cuts_only") is not True:
        return 0
    if str(plan.get("still_moves") or "doc_calm").lower() == "cycle":
        return 0
    from studio import stillmotion as SM
    reg = reg if isinstance(reg, dict) else {}
    fixed = set(fixed or ())
    regs = [reg.get(str(s.get("id"))) for s in shots]
    regs = [r if isinstance(r, dict) else {} for r in regs]
    for s, r in zip(shots, regs):                          # the chooser's own picks: picked again (a render part: kept)
        if picked(s.get("photofx")) and s.get("id") not in fixed:
            if repick or not (_still(s, r) and not s.get("template") and not s.get("overlays")):
                s.pop("photofx")
    count = lambda: sum(1 for s in shots if isinstance(s.get("photofx"), dict))
    if not repick:
        return count()
    n = len(shots)
    stills = [_still(s, r) for s, r in zip(shots, regs)]
    P = sum(stills)
    if n < 3 or P < MIN_STILLS:                            # the video gate (1): too few photos
        return count()
    if words is None:
        try:
            with open(os.path.join(SM._main_root(str(root or "")), "words.json"), encoding="utf-8") as f:
                words = json.load(f)["words"]
        except Exception:                                  # noqa: BLE001 - no transcript: no text, the treatments without it
            words = []
    ws = _clean(words)
    wst = [w["s"] for w in ws]
    in_order = all(wst[k] <= wst[k + 1] for k in range(len(wst) - 1))

    def near(lo, hi):
        """the words around a span (0.5 s each side + the word after it, for a number's unit)"""
        if not in_order:
            return ws
        return _Words(ws[bisect.bisect_left(wst, lo - 0.5):bisect.bisect_left(wst, hi + 0.5) + 2])

    info_of = info_of or (lambda r_: SM.info_for(root, r_["file"]))
    infos = {}

    def info_i(i):
        f = regs[i].get("file")
        if not f:
            return None
        if f not in infos:
            try:
                v = info_of(regs[i])
            except Exception:                              # noqa: BLE001 - not a picture this PC can read: plain
                v = None
            infos[f] = v if isinstance(v, dict) and _f(v.get("w")) > 0 and _f(v.get("h")) > 0 else None
        return infos[f]

    starts = [_f(s.get("start")) for s in shots]
    total = max([starts[-1]] + [w["e"] for w in ws])
    ends = starts[1:] + [total]                            # a shot ends where the next one starts
    length = lambda i: ends[i] - starts[i]
    exb = [_beat(s) for s in shots]
    held = SM.held_text(shots, reg, plan)
    from studio import stylekeys as SK
    cutg = SK.cut_grammar(plan, shots, log=None)
    tpls = [j for j, s in enumerate(shots) if s.get("template")]
    p14 = {}

    def own_gfx(s):
        if s.get("template") or s.get("overlays") or s.get("card") or s.get("layout") or s.get("url") or s.get("burn"):
            return True
        if s.get("transition") and s.get("transition") != "cut":
            return True
        return bool(s.get("movement")) and not SM.picked(s.get("movement"))

    def plain14(i):
        """PLAIN rules 1-4: not a bare photo / a graphic of its own / no or a document picture / a held text over it"""
        if i not in p14:
            info = info_i(i) if stills[i] else None
            p14[i] = bool(not stills[i] or own_gfx(shots[i]) or info is None or info.get("kind") == "document"
                          or exb[i] == "document" or i in held)
        return p14[i]

    def graphic(j):
        s, r = shots[j], regs[j]
        if s.get("template") or s.get("kind") == "card" or SM.has_text(s):
            return True
        return bool(s.get("kind") in ("video", "image", "screenshot") and r.get("file") and r.get("kind") != "video"
                    and SM.layout_of(s, r) == "inset")

    def soft_in(s):
        return bool((s.get("transition") and s.get("transition") != "cut") or s.get("burn"))

    def plain59(i):
        """PLAIN rules 5-9: graphic neighbours / a neighbour without a file / the edges / the length / the cuts"""
        if i == 0 or i >= n - 1 or starts[i] < START_MIN:
            return True
        if graphic(i - 1) or graphic(i + 1) or any(j < i and starts[i] - starts[j] <= REACH for j in tpls):
            return True
        if not regs[i - 1].get("file") or not regs[i + 1].get("file"):
            return True
        if not LEN_MIN <= length(i) <= LEN_MAX:
            return True
        if not SK.entry(plan, cutg, shots[i], i)[0] or not SK.entry(plan, cutg, shots[i + 1], i + 1)[0]:
            return True
        return soft_in(shots[i + 1])

    surv = [i for i in range(n) if not plain14(i) and not plain59(i)]
    if len(surv) < MIN_CANDS:                              # the video gate (2): too few candidates
        return count()
    cands = [i for i in surv if shots[i].get("id") not in fixed and shots[i].get("photofx") is None]
    run_pos, run_len = [0] * n, [0] * n                    # 1-based place in / length of the run of photos in a row
    i = 0
    while i < n:
        j = i
        while j < n and stills[j]:
            j += 1
        for k in range(i, j):
            run_pos[k], run_len[k] = k - i + 1, j - i
        i = max(j, i + 1)
    from studio import photofx_draw as PD
    from studio.gtaui import rand
    seed = rec.get("seed") if isinstance(rec.get("seed"), str) and rec.get("seed") else None
    seed = seed or _seed(os.path.basename(SM._main_root(str(root or ""))))     # (a hand record {"v": 1}: from the main slug)
    never = {str(t) for t in rec["never"]} if isinstance(rec.get("never"), (list, tuple)) else set()
    runs = _runs(ws)
    nocap = plan.get("caption_words") is not None          # long subtitle lines: no caption under a frame / print
    pair_ok = lambda q: q["w"] >= 760 and q["h"] >= 480 and 0.7 <= q["w"] / q["h"] <= 2.4
    fname = lambda r_: str(r_.get("file") or "").replace(chr(92), "/").lower()

    def options(i):
        """the fitting treatments of candidate i, best first - each already drawn dry with the real picture's numbers"""
        s, r, info = shots[i], regs[i], info_i(i)
        sid = s.get("id")
        w, h = float(info["w"]), float(info["h"])
        asp = w / h
        beat = SM.beat_of(s, r, info)
        lowres = SM.guard_amp({"move": "still_push_drift"}, (w, h)) < SM.LOW_RES
        face = _f(info.get("face_share")) >= 0.10
        t0, t1, ln = starts[i], ends[i], length(i)
        by = near(t0, t1)
        deep = run_pos[i] >= 3
        sharp = asp >= 1.7 and not lowres                  # a sharp 16:9 photo stays full frame
        why = f"{beat} beat, still {run_pos[i]} of a run of {run_len[i]}, fit "
        sign = -1.0 if rand(seed, sid, "tilt") < 0.5 else 1.0
        out = []

        def offer(typ, score, v, text=None, pair=None, info_b=None):
            if typ in never or score < FIT_MIN:
                return
            pick = {"type": typ, "by": why + str(score), "fit": score, "v": v}
            if text:
                pick["text"] = text
            if pair:
                pick["pair"] = pair
            try:
                PD.layout(pick, info, info_b)
            except Exception:                              # noqa: BLE001 - PhotoFxSkip (too small, no room ...): not offered
                return
            out.append(pick)

        if 1.2 <= asp <= 2.1 and w >= 1080:
            sc = (45 + 12 * (beat in ("detail", "reveal", "place")) + 12 * lowres + 8 * deep - 15 * face
                  - 10 * (beat == "calm") - 12 * sharp)
            u = rand(seed, sid, "enter")
            v = {"tilt": 1.2 * sign, "enter": "left" if u < 1 / 3 else "right" if u < 2 / 3 else "rise"}
            cap = None if nocap else caption(s, by, t0, t1, plan, *CAP_LIMITS["frame"])
            if cap:
                offer("frame", sc + 10, dict(v), {"cap": cap})
            offer("frame", sc, dict(v))
        if 0.6 <= asp <= 1.9 and min(w, h) >= 600:
            sc = 38 + 24 * (asp < 1.2) + 16 * lowres + 10 * (beat in ("name", "quote", "calm")) + 8 * deep - 12 * sharp
            cap = None if nocap else caption(s, by, t0, t1, plan, *CAP_LIMITS["print"])
            if cap:
                offer("print", sc + 8, {"tilt": 2.5 * sign}, {"cap": cap})
            offer("print", sc, {"tilt": 2.5 * sign})
        if exb[i] == "compare" and ln >= 4.0 and not plain14(i - 1) and length(i - 1) >= 2.0:
            a, ra, ia = shots[i - 1], regs[i - 1], info_i(i - 1)
            a0, a1 = starts[i - 1], ends[i - 1]
            if fname(ra) != fname(r) and pair_ok(info) and pair_ok(ia) and _same(a, s, runs, ((a0, a1), (t0, t1))):
                lab = (caption(a, near(a0, a1), a0, a1, plan, *CAP_LIMITS["twoup"]),
                       caption(s, by, t0, t1, plan, *CAP_LIMITS["twoup"]))
                text = {"l": lab[0], "r": lab[1]} if lab[0] and lab[1] else None       # both labels or none
                offer("twoup", 76 + (8 if text else 0), {}, text, {"id": a.get("id"), "file": ra.get("file")}, ia)
        if (exb[i] == "name" and ln >= 3.5 and info.get("subject_by") == "face"
                and len(info.get("faces") or []) == 1 and _f(info.get("face_share")) >= 0.02):
            nm = _name(s, runs, t0, t1)
            if nm:
                offer("nametag", 82, {}, {"name": nm[0], "at": nm[1]})
        if ln >= 3.5 and beat not in ("name", "quote"):
            num = spoken_number(by, t0, t1)
            if num:
                offer("bignum", 66 + 10 * (beat in ("detail", "reveal")) + (6 if num[1] else 0) - 15 * face, {},
                      {"num": num[0], "unit": num[1], "at": num[2]})
        out.sort(key=lambda p: -(p["fit"] + 6 * rand(seed, sid, "t", p["type"])))
        return out

    opts = {i: options(i) for i in cands}
    opts = {i: o for i, o in opts.items() if o}            # (no option reaches FIT_MIN: plain)
    share = 0.18 + 0.14 * max(0.0, min(1.0, (P / n - 0.35) / 0.40))
    N = min(int(math.floor(share * P + 0.5)), int(math.floor(PER_MIN * total / 60.0)))
    acc = {i: s["photofx"] for i, s in enumerate(shots) if isinstance(s.get("photofx"), dict)}   # fixed + hand picks, as they are
    cap_of = {"bignum": max(2, P // 25), "twoup": max(1, P // 20), "nametag": max(1, P // 15),
              "frame": max(2, -(-4 * N // 10)), "print": max(2, -(-4 * N // 10))}
    generic = max(2, -(-6 * N // 10))                      # frame + print together: never the whole budget in generic cards

    def fits(i, pick, c8=True):
        typ, t = pick["type"], starts[i]
        if len(acc) + 1 > N:                                                                  # C1 the budget
            return False
        if any(abs(i - j) < GAP_SHOTS or abs(t - starts[j]) < GAP_S for j in acc):            # C2 spacing
            return False
        ts = sorted([starts[j] for j in acc] + [t])
        if any(ts[k + WIN_MAX] - ts[k] <= WIN_S for k in range(len(ts) - WIN_MAX)):           # C3 a 60 s window
            return False
        if t < HOOK_S and any(starts[j] < HOOK_S for j in acc):                               # C4 the hook
            return False
        if sum(1 for p in acc.values() if p.get("type") == typ) + 1 > cap_of.get(typ, 0):     # C5 the caps
            return False
        if typ in ("frame", "print") and sum(1 for p in acc.values() if p.get("type") in ("frame", "print")) + 1 > generic:
            return False
        if _texty(pick) and any(abs(t - starts[j]) < TEXT_GAP for j, p in acc.items() if _texty(p)):   # C6 texts apart
            return False
        if typ == "nametag" and _tagname(pick) in {_tagname(p) for p in acc.values()} - {""}:           # C7 one tag a name
            return False
        if not c8:
            return True
        before = max((j for j in acc if j < i), default=None)                                 # C8 never the same twice running
        after = min((j for j in acc if j > i), default=None)
        return not any(j is not None and acc[j].get("type") == typ for j in (before, after))

    prio = {i: max(p["fit"] for p in o) + 8 * (run_pos[i] >= 3) + 6 * bool(stills[i - 1] and stills[i + 1])
            + 10 * rand(seed, shots[i].get("id"), "prio") for i, o in opts.items()}
    order = sorted(opts, key=lambda i_: (-prio[i_], _idkey(shots[i_].get("id")), i_))
    new, dead = set(), set()                               # this pass's own picks / the candidates the last rounds refused

    def take(i, c8):
        for pick in opts[i]:                               # its FIRST option the rules allow; none: plain
            if fits(i, pick, c8):
                acc[i] = pick
                return True
        return False

    def repeats(i):
        around = (max((j for j in acc if j < i), default=None), min((j for j in acc if j > i), default=None))
        return any(j is not None and acc[j].get("type") == acc[i]["type"] for j in around)

    while True:                                            # rounds, until one adds nothing (C8 inside ONE priority pass starves
        kept = set()                                       # it: nothing can ever land between two different neighbours)
        for i in order:                                    # 1) by priority, every rule but C8
            if i not in acc and i not in dead and take(i, False):
                kept.add(i)
        if not kept:
            break
        again = True
        while again:                                       # 2) in video order: a pick of this round that repeats a neighbour's
            again = False                                  #    type takes another of its options, or goes
            for i in sorted(kept):
                if repeats(i):
                    del acc[i]
                    if not take(i, True):
                        kept.discard(i)
                        dead.add(i)
                    again = True
        new |= kept
        if kept:                                           # (the picture changed: the refused ones may fit now)
            dead.clear()
    for i in new:
        shots[i]["photofx"] = acc[i]
    done = count()
    if done and log:
        by_type = [(t, sum(1 for p in acc.values() if p.get("type") == t)) for t in TYPES]
        log(f"[photofx] {done} of {P} photos get a treatment ({', '.join(f'{t} {c}' for t, c in by_type if c)}) - the rest stay "
            f"plain; YTA_PHOTOFX=0 turns them off")
    return done
