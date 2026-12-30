# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Still-image moves - the motion library's shared pieces + the DOC-CALM set (handoff item 8; spec: the image study's
MOTION_LIBRARY_SPEC.md, section 6 steps 1-2). Photos are a first-class shot in every style, not a fallback: each still gets ONE
measured move, picked per shot by a deterministic picker (never the same move twice in a row), and the render (studio/hf_build.py)
and the Premiere / CapCut / Fast export (studio/premiere.py _lf_motion / _lf_cam) play the SAME move with the SAME ease.

UNITS (as the spec): zoom = first -> last scale over the move (+10 % = 1.10 -> 1.21); drift / pan = the ON-SCREEN shift of the
content at the frame centre in % of the frame width (%W) - GSAP's xPercent / yPercent on the full-frame picture (%W / %H).

THE MOVES (a shot's "movement" = one of these names or a dict {"move": <name>, <params>}; the picker writes the dict):
  still_push_drift  the house Ken Burns (ref7: 61 sightings): scale 1.10 -> 1.21 (+10 %) while the picture drifts 9.3 %W sideways /
                    9.3 %H up-down / both on a diagonal ("dir": R L D U UR UL DR DL = where the CAMERA goes), ease "kb", origin centre.
                    "entrance": "settle" = ref7's hard-cut settle first (x1.04 -> the push start in 8 f, power1.out; 4 of 29)
  still_push        the same push with no drift: 1.00 -> 1.10, ease "kb", origin on the subject ("origin": [x, y] of the frame)
  still_creep       text-safe: "variant" "in" = 1.00 -> 1.028 linear (origin on the subject); "drift" = scale 1.02, 0.33 %W/s, linear
  still_hold        locked (scale 1): the overlay carries the motion (ref7: 50 % of stills; text on the still = hold)
  still_settle      the callout pull-back: holds 30 f at 1.04, then -> 1.0015 (-3.7 %) with power4.out until the cut, origin centre
  still_pull        the reverse Ken Burns: 1.10 -> 1.00 (-9.1 %), ease "kb", origin centre
  still_tilt        Papa Tahibou TALL's basic Ken Burns for a PORTRAIT (measured 2026-11-14 on DrZ2miNkC5M + mgn0fiqjoUw: 3 of the tutorial's 6
                    photos): the whole picture at its cover size pans up / down ~6 %W a second ("speed", %W/s) across its own spare
                    pixels, no zoom ("dir": D = the camera goes down the picture, U = up), ease "kb"; "toward": 0-1 = the point of
                    the picture (its height) the move ends on as near the frame centre as it can (the face; 0 = from the top of a page)
  still_pan         the same sideways (~4 %W a second, "dir" R / L, "toward" along its width): across a wide picture's spare pixels,
                    or a landscape scaled up just enough for its travel (never past the guard)
  Params any dict may carry: "zoom", "drift", "ease", "origin", "amp" (the resolution guard's share of the move, 0-1), "by" (why
  the picker chose it - plan.json shows it; a dict with "by" is the picker's and is picked again), "lowres" (a creep that plays
  whole past the guard - see the guard). Not built here (spec 6.3-6.6): name_card / split_build / card_board, the VOX set
  (push_in_fast, pull_out_reveal, recut ...), layered 2.5D and the ONCE moves; the advanced set (the callout settle's entrance on
  its own, a rotating pull-out, bold +35 % / -45 % moves, the deep-crop montage).
  A tilt / pan draws the picture WHOLE (resolve's "box": its cover size, centred - the page sizes its <img> so, origin_css), so its
  spare pixels show; the exports place the whole source anyway (premiere._lf_cam: the same numbers, in %W / %H of the frame).

NAMED EASES - registered on every page that may play them (hf_build's page, motion.page) and known to premiere._ease, so a still's
move never exports as the cubic-out fallback:
  kb                 ref7's blend 0.55 linear + 0.45 sine.inOut (best fit on 28 of 29 re-measured ref7 pushes and both slow pulls)
  stepN_<ease>       N = 2..12 holds: <ease> on time quantised to N steps (stop motion), <ease> = none, kb, power1-4 / sine / expo /
                     circ + in / out / inout, written without the dot (step4_power2out, step7_power1in, step3_none)

THE PICKER (assign; spec section 4, DOC-CALM profile, for EVERY style's photos): text on the still wins (an overlay or on-footage
template -> hold; a callout / label -> settle on 1 in 5; a name lower third / quote -> creep in), then the picture's shape (Papa Tahibou TALL's
basic Ken Burns, 2026-11-14): a portrait (aspect < 1.2) sharp enough for it -> a tilt (to the face / down a page / alternating);
a portrait flagged by the web search (sources "portrait": a comic cover, a poster) tilts the same instead of its inset card, else
stays that card; a wide picture (aspect >= 1.9) -> a sideways pan; then low resolution (the guard leaves under half the push) ->
creep or hold, the line ("beat": document -> push_drift down the page), a face >= 3 % of the frame -> push_drift toward it, or a
push anchored on it; every other photo (a landscape) takes THE MIX: push / pull / pan / gentle zoom (creep in) = MIX's 42 / 25 /
25 / 8 % of the bare stills - each one the move furthest behind its share so far (a lottery on those shortfalls, its rng per shot),
never the move of the still before, so pushes alternate with pulls / pans (no cap on pulls any more); every bare still counts,
also a forced one (a portrait's tilt is a pan-tilt, a face's push a push). Then the sequence, against the still before AND the
still after (its own move, or the hold its text will get): never the same move twice in a row - only hold -> hold when both carry
text, and a tilt / pan right after one going the OTHER way -, never a still photo next to a still
one without text on it (a move the guard scales to nothing counts as still), push_drift never the same direction twice in a row
(a pick right before a kept push_drift - a shot's own, a built part's - takes another direction only when it would repeat it, so an
unchanged plan picked again for one part gives exactly the full pick), weights R 44 / L 19 / D 17 / U 12 / diagonals 8; the
hard-cut entrance settle on 1 in 7 pushes of a cuts-only style. Text on a still never moves under a push: a repeat there takes a
creep that fits whole, else it holds. "Text on a still" = its own overlay / template AND the text of an earlier shot that stays on
over it (held_text: a template's `hold` - teal_dossier lower third / date, GTA phones, checklists, captions -, gta_countdown_caption's
run-on, an overlay with "span": true).
A shot's own "movement" (a hand plan, a style: no "by") is kept exactly as written - also a repeat. The picker's picks carry "by"
and are picked AGAIN on every pass (slice, render_parts --only, hf_build, the exports): an edit gets a fresh pick, an unchanged plan
the same one; a render part (projects/<slug>_pK) plays the whole video's picks that slice / --only wrote into its plan.json.
plan "still_moves": "cycle" = the old zoom / pan cycle for that style (a style that sets its own still movement keeps it).
plan "still_ease": "linear" = a style whose references move linearly: the picker's pushes / pulls / tilts / pans ease "none"
(default: the soft "kb" - ref7 eases 28 of 29 moves; the two Ken Burns references move linearly).

RESOLUTION GUARD: a picture is never upscaled more than 1.15x by its move: end scale x cover factor <= 1.15 (a 16:9 source: end
scale x 1920 <= width x 1.15 - push_drift's 1.21 is 1:1 from 2320 px and fits from ~2020 px). Below that the move is scaled down
("amp"); under half the move the picker takes creep or a hold instead. One exception: a picture the guard leaves no move (narrower
than ~1716 px: cover already upscales it past 1.15x) that would sit still right after / before another still photo without text
gets the creep whole ("lowres": +2.8 % on an upscale it already has) - a single small photo between clips still holds (spec 4).
A tilt / pan travels speed x its length over the picture's SPARE pixels along its axis (a portrait's height past the frame at
cover, a panorama's width), scaled up only as far as that travel needs and the guard allows - what is left is its "amp" (a slower
move); a picture cover already upscales past 1.15x never tilts or pans (a flagged portrait keeps its inset card, any other one
falls back to the moves above, as before). The picker judges a tilt / pan on a NOMINAL 4 s (3-5 s a still).

  python -m studio.stillmotion <slug>     the move each still of a project gets (nothing is written)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import hashlib, json, math, os, random, re, sys

W, H = 1920, 1080
MAX_UP = 1.15                     # never upscale a picture more than this (ref8's 1.5x push cost a 3x sharpness drop)
STILL_MOVES = ("still_push_drift", "still_push", "still_creep", "still_hold", "still_settle", "still_pull", "still_tilt", "still_pan")
PANS = ("still_tilt", "still_pan")
TILT_SPEED, PAN_SPEED = 6.0, 4.0  # %W a second (measured 2026-11-14: the tutorial's portraits tilt ~6 %W/s, wide pictures pan ~4)
NOMINAL = 4.0                     # s: the length the picker judges a tilt / pan on (3-5 s a still)
TALL = 1.2                        # aspect under this: a portrait - it tilts (fetch's own "portrait" line)
# THE MIX of the bare landscapes (Papa Tahibou TALL's basic Ken Burns, measured on the two references 2026-11-14): push / pull / pan-tilt /
# gentle zoom - the share of every bare still (a forced tilt / pan / face push counts too)
MIX = (("push", 0.42), ("pull", 0.25), ("pan", 0.25), ("creep", 0.08))
FAMILY = {"still_push_drift": "push", "still_push": "push", "still_pull": "pull", "still_tilt": "pan", "still_pan": "pan",
          "still_creep": "creep"}
PUSH_DRIFT = {"s0": 1.10, "zoom": 0.10, "drift": 9.3}      # measured: +10.0 % per clip, 9.3 %W / 9.3 %H on-screen drift
PUSH = {"zoom": 0.10}
CREEP_IN, CREEP_SCALE, CREEP_SPEED, CREEP_MAX = 0.028, 1.02, 0.33, 1.9
# the callout settle: a 30 f hold, then -3.7 % with power4.out running TO THE CUT ("dur": None; a number = that many seconds).
# Re-measured on all 5 ref7 callout settles (critic_track, MATCH.md 2026-11-13): each holds 28-33 f, then eases out until its
# cut - power4.out to the cut fits @84.6 / @1142.6 / @430.6 / @594.4 (a 72 f clip) at RMSE 0.013 / 0.014 / 0.019 / 0.008 (@528.6:
# its label box takes the tracker over), 58 % done ~16 f in on a 132-138 f clip (the spec's "58 % done 18 f in"); the spec
# sketch's power2.out in 48 f fitted none (0.034-0.069). A short clip holds at most 45 % of its length first (@594.4: 29 of 72 f).
SETTLE = {"from": 1.04, "to": 1.0015, "hold": 1.0, "hold_share": 0.45, "dur": None, "ease": "power4.out"}
# the hard-cut entrance: x1.04 -> the push start in 8 f, power1.out (re-measured: @13.2 -4.1 % / @75.2 -4.3 % in 8 f, power1.out
# from the cut at RMSE 0.008 / 0.005; @880.8 -2.8 % in 6 f, @1205.6 -3.6 % in 4 f; median -3.85 %) - the sketch's power2.out in
# 6 f fitted none of the 4 (0.08-0.13)
ENTRANCE = {"over": 1.04, "dur": 8 / 30, "ease": "power1.out"}
PULL = {"s0": 1.10}
DIRS = {"R": (1, 0), "L": (-1, 0), "D": (0, 1), "U": (0, -1), "UR": (1, -1), "UL": (-1, -1), "DR": (1, 1), "DL": (-1, 1)}
DIR_W = (("R", 44), ("L", 19), ("D", 17), ("U", 12), ("UR", 2), ("UL", 2), ("DR", 2), ("DL", 2))   # ref7: 23 / 10 / 9 / 6 / 4
FACE_SHARE = 0.03                 # a face box this share of the frame or more = the picture's subject
WIDE = 1.9                        # aspect: a panorama / skyline / lineup
SETTLE_EVERY = 5                  # 1 callout in 5 settles (ref7: 5 of 25)
ENTRANCE_EVERY = 7                # 1 hard-cut push in 7 opens with the entrance settle (ref7: 4 of 29)
LOW_RES = 0.5                     # the guard leaves less than this share of push_drift: creep / hold instead
CALLOUT = re.compile(r"callout|label|pin|marker|arrow", re.I)
NAMEQ = re.compile(r"lower|name|quote|kicker", re.I)
CALLOUT_OV = {"point", "tag", "subject"}
NAME_OV = {"lower_third", "lower"}


# ------------------------------------------------------------------ named eases
def kb(u):
    """ref7's Ken Burns ease: 0.55 linear + 0.45 sine.inOut (the middle runs 1.26x the mean speed, the ends 0.55x)"""
    return 0.55 * u + 0.45 * (0.5 - 0.5 * math.cos(math.pi * u))


STEP_EASES = {"none": "none", "kb": "kb"}
for _f in ("power1", "power2", "power3", "power4", "sine", "expo", "circ"):
    STEP_EASES.update({f"{_f}in": f"{_f}.in", f"{_f}out": f"{_f}.out", f"{_f}inout": f"{_f}.inOut"})
STEP_MAX = 12
STEP_RE = re.compile(r"step(\d{1,2})_([a-z0-9]+)", re.I)

# registered once in a page script, right after GSAP loads (gsap.registerEase needs no plugin in GSAP 3.14.2)
EASES_JS = ("(function(){if(typeof gsap==='undefined'||!gsap.registerEase||!gsap.parseEase)return;"
            "var K=function(u){return .55*u+.45*(.5-.5*Math.cos(Math.PI*u));};gsap.registerEase('kb',K);"
            "var E=" + json.dumps(STEP_EASES, separators=(",", ":")) + ";"
            "Object.keys(E).forEach(function(k){var f=k==='kb'?K:gsap.parseEase(E[k]);"
            f"for(var n=2;n<={STEP_MAX};n++)(function(n){{gsap.registerEase('step'+n+'_'+k,function(u){{return f(Math.floor(u*n)/n);}});}})(n);}});"
            "})();")


def named_ease(name, base):
    """kb / stepN_<ease> -> a Python function (base = the caller's GSAP ease parser for the inner ease); None = not one of ours"""
    n = str(name or "").strip()
    if n.lower() == "kb":
        return kb
    m = STEP_RE.fullmatch(n)
    if m and 2 <= int(m.group(1)) <= STEP_MAX and m.group(2).lower() in STEP_EASES:
        k, inner = int(m.group(1)), STEP_EASES[m.group(2).lower()]
        f = kb if inner == "kb" else base(inner)
        return lambda p: f(math.floor(p * k) / k)
    return None


def py_ease(name):
    """the eases the still moves use, in Python (premiere passes its own full parser instead; both agree on these)"""
    f = named_ease(name, py_ease)
    if f:
        return f
    n = str(name or "none").replace(" ", "")
    base, _, kind = n.partition(".")
    base, kind = base.lower(), (kind or "out").lower()
    if base in ("none", "linear", "power0"):
        return lambda p: p
    pw = {"power1": 2, "quad": 2, "power2": 3, "cubic": 3, "power3": 4, "quart": 4, "power4": 5, "quint": 5}.get(base)
    if pw:
        return {"in": lambda p: p ** pw, "inout": lambda p: (2 * p) ** pw / 2 if p < 0.5 else 1 - (2 * (1 - p)) ** pw / 2
                }.get(kind, lambda p: 1 - (1 - p) ** pw)
    if base == "sine":
        return {"in": lambda p: 1 - math.cos(p * math.pi / 2), "inout": lambda p: -(math.cos(math.pi * p) - 1) / 2
                }.get(kind, lambda p: math.sin(p * math.pi / 2))
    if base == "expo":                                 # GSAP 3.14.2's own Expo
        ei = lambda p: 2 ** (10 * (p - 1)) * p + p ** 6 * (1 - p)
        return {"in": ei, "inout": lambda p: ei(2 * p) / 2 if p < 0.5 else 1 - ei(2 * (1 - p)) / 2}.get(kind, lambda p: 1 - ei(1 - p))
    if base == "circ":
        return {"in": lambda p: 1 - math.sqrt(max(0.0, 1 - p * p)),
                "inout": lambda p: (1 - math.sqrt(max(0.0, 1 - (2 * p) ** 2))) / 2 if p < 0.5 else (math.sqrt(max(0.0, 1 - (-2 * p + 2) ** 2)) + 1) / 2
                }.get(kind, lambda p: math.sqrt(max(0.0, 1 - (p - 1) ** 2)))
    return lambda p: 1 - (1 - p) ** 3


# ------------------------------------------------------------------ the movement dict
def norm(m):
    """a shot's movement -> the still move dict, or None (no movement / one of the old cycle moves: zoom_in, pan_left ...)"""
    if isinstance(m, str) and m in STILL_MOVES:
        return {"move": m}
    if isinstance(m, dict) and m.get("move") in STILL_MOVES:
        return m
    return None


def is_still(m):
    return norm(m) is not None


def name(m):
    """the move's name (a dict's "move", a string itself)"""
    return m.get("move") if isinstance(m, dict) else m


def layout_of(s, r):
    """how hf_build draws a picture shot (and the exports read it): "inset" = a card on its blurred copy (the shot's own "layout",
    a web page, a portrait picture the web search flagged - a comic cover / page, never cropped to a 16:9 strip) or "full" = the
    frame; a flagged portrait whose move is a tilt is drawn full: it tilts over its whole height instead of its card"""
    r = r or {}
    if s.get("layout"):
        return s["layout"]
    if r.get("platform") == "web" or (r.get("portrait") and name(s.get("movement")) != "still_tilt"):
        return "inset"
    return "full"


def full_still(s, r):
    """hf_build's full-frame picture: a photo / screenshot / video shot whose SOURCE is a picture, not an inset (a web page, a
    portrait picture or layout "inset" = a card on its blurred copy: no move - layout_of)"""
    kind = "image" if s.get("kind") == "screenshot" else s.get("kind")
    if kind not in ("video", "image") or not (r or {}).get("file") or r.get("kind") == "video":
        return False
    return layout_of(s, r) != "inset"


def portrait_card(s, r):
    """a picture hf_build draws as an inset card ONLY because the web search flagged it portrait (no "layout" of its own, not a web
    page): the picker may give it a tilt instead (assign)"""
    kind = "image" if s.get("kind") == "screenshot" else s.get("kind")
    r = r or {}
    return (kind in ("video", "image") and bool(r.get("file")) and r.get("kind") != "video" and bool(r.get("portrait"))
            and not s.get("layout") and r.get("platform") != "web")


def _gameplay(s, r, pack_cam=True):
    """gtakit.hud_whole (My gameplay; 2026-11-16: an official pack moment tagged HUD) + the shot's own "hud": its HUD stays whole
    (hf_build's 1.2 % drift), never a still move. pack_cam=False (a page rendered before 2026-11-16 - premiere's export of it, as
    assign): that page's own rule, gtakit.gameplay - a pack moment's own "hud" (place --recut writes it) never counted (review)"""
    from studio import gtakit as GK
    return (GK.hud_whole(r) if pack_cam else GK.gameplay(r)) or bool(s.get("hud"))


# ------------------------------------------------------------------ the resolution guard
def cover(size):
    """the factor object-fit:cover scales a source by to fill the 1920x1080 frame"""
    sw, sh = size
    return max(W / sw, H / sh)


def max_scale(size):
    """the largest CSS scale this picture takes without being upscaled more than MAX_UP (None = size unknown)"""
    if not size or not size[0] or not size[1]:
        return None
    return MAX_UP / cover(size)


def top_scale(mv):
    """the largest scale a move reaches (what the guard checks)"""
    mv = norm(mv) or {}
    n = mv.get("move")
    if n == "still_push_drift":
        s0 = float(mv.get("s0", PUSH_DRIFT["s0"]))
        return max(s0 * (1 + float(mv.get("zoom", PUSH_DRIFT["zoom"]))), s0 * (ENTRANCE["over"] if mv.get("entrance") else 1))
    if n == "still_push":
        z = 1 + float(mv.get("zoom", PUSH["zoom"]))
        return z
    if n == "still_creep":
        return CREEP_SCALE if mv.get("variant") == "drift" else 1 + float(mv.get("zoom", CREEP_IN))
    if n == "still_settle":
        return float(mv.get("from", SETTLE["from"]))
    if n == "still_pull":
        return float(mv.get("s0", PULL["s0"]))
    return 1.0


def _axis(mv):
    """(vertical, sign) of a tilt / pan: a tilt runs along the picture's height, a pan along its width; sign +1 = the camera goes
    down / right (the picture's centre moves up / left: its offset falls), -1 = up / left"""
    mv = norm(mv) or {}
    tilt = mv.get("move") == "still_tilt"
    d = str(mv.get("dir") or ("D" if tilt else "R")).upper()
    return (True, -1 if d.startswith("U") else 1) if tilt else (False, -1 if d.startswith("L") else 1)


def pan_fit(mv, size, dur):
    """a tilt / pan on this picture over dur s -> {"scale", "want" (the travel its speed asks, px on screen), "travel" (what the
    picture allows), "amp" (travel / want), "box" (w, h): the picture at its cover size on the frame, "m": how far its centre may sit
    off the frame centre along the axis at that scale (px)}. The picture is shown WHOLE at its cover size, scaled up only as far as
    the travel needs spare pixels along the axis and the guard allows (scale x cover <= 1.15); cover already past 1.15x = no move.
    size None = unknown: a 16:9 picture filling the frame, no guard (amp_of's rule)"""
    mv = norm(mv) or {}
    vert, _ = _axis(mv)
    speed = mv.get("speed", TILT_SPEED if mv.get("move") == "still_tilt" else PAN_SPEED)
    speed = float(speed) if isinstance(speed, (int, float)) and not isinstance(speed, bool) else (TILT_SPEED if vert else PAN_SPEED)
    want = max(0.0, speed) / 100 * W * max(float(dur), 0.0)
    if size and size[0] and size[1]:
        f = cover(size)
        bw, bh, top = size[0] * f, size[1] * f, MAX_UP / f
    else:
        bw, bh, top = float(W), float(H), None
    L, Lc = (H, bh) if vert else (W, bw)
    if top is not None and top < 1.0 - 1e-9:              # cover already upscales it past 1.15x: the guard leaves it no move
        return {"scale": 1.0, "want": want, "travel": 0.0, "amp": 0.0, "box": (bw, bh), "m": max(0.0, Lc - L) / 2}
    s = max(1.0, (L + want) / Lc)
    if top is not None:
        s = max(1.0, min(s, top))
    room = max(0.0, s * Lc - L)
    travel = min(want, room)
    return {"scale": s, "want": want, "travel": travel, "amp": 1.0 if want <= 1e-9 else travel / want, "box": (bw, bh), "m": room / 2}


def guard_amp(mv, size):
    """the share of the move this picture allows (1 = all of it, 0 = none: a hold); a tilt / pan: the share of its travel over a
    NOMINAL still (resolve fits it to the shot's own length)"""
    if name(norm(mv) or {}) in PANS:
        return 1.0 if not size or not size[0] or not size[1] else max(0.0, min(1.0, pan_fit(mv, size, NOMINAL)["amp"]))
    m, top = max_scale(size), top_scale(mv)
    if m is None or top <= 1.0 + 1e-9 or m >= top - 1e-9:
        return 1.0
    return max(0.0, min(1.0, (m - 1.0) / (top - 1.0)))


def amp_of(mv, size):
    """the share of the move this picture plays: the guard on the file (size None = unknown: all of it), lowered by the dict's own
    "amp"; a creep with "lowres": true (the picker's: a small picture that must not sit still twice in a row) plays whole"""
    mv = norm(mv) or {}
    a = 1.0 if (mv.get("lowres") or not size) else guard_amp(mv, size)
    if isinstance(mv.get("amp"), (int, float)) and not isinstance(mv.get("amp"), bool):
        a = min(a, float(mv["amp"]))
    return max(0.0, min(1.0, float(a)))


def static(mv, size=None):
    """the move leaves the picture still on screen: a hold, or a move this picture's guard scales to nothing (an old cycle move -
    zoom_in, pan_left ... - moves)"""
    m = norm(mv)
    if m is None:
        return False
    return m["move"] == "still_hold" or amp_of(m, size) <= 1e-6


# ------------------------------------------------------------------ picture_info + the anchor
def picture_info(path):
    """what the picker needs to know about a picture (spec 3c.2) -> {"w", "h", "aspect", "faces": [[x, y, w, h] source px],
    "face_share" (the biggest face / the 1920x1080 frame, after cover), "subject": [x, y, w, h] (the biggest face, else the centre of
    the picture's detail energy), "subject_by": face | energy | centre, "kind": photo | document, "cutout": one face whose person
    fills 8-60 % of the frame (an estimate - the rembg mask comes with the layered moves)}; None = not a readable picture.
    OpenCV's Haar cascades as clipper / apthumbs (cvsafe: a tool folder with non-English letters loads them too)."""
    try:
        from PIL import Image, ImageOps
        import numpy as np
        im = Image.open(path)
        im = ImageOps.exif_transpose(im)
        sw, sh = im.size
        small = im.convert("RGB")
        small.thumbnail((640, 640))
        a = np.asarray(small)
    except Exception:                                  # noqa: BLE001 - not a picture this PC can read: no info (the picker's defaults)
        return None
    info = {"v": 1, "w": int(sw), "h": int(sh), "aspect": round(sw / max(sh, 1), 3), "faces": [], "face_share": 0.0,
            "subject": [0, 0, int(sw), int(sh)], "subject_by": "centre", "kind": "photo", "cutout": False}
    try:
        import cv2
        k = sw / a.shape[1]
        gray = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
        f = cover((sw, sh))
        faces = []
        try:
            from studio import cvsafe
            casc = cvsafe.cascade(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_alt2.xml"), warn=False)
            if casc is not None:
                mn = max(24, int(0.04 * min(gray.shape)))
                faces = [[int(x * k), int(y * k), int(w * k), int(h * k)]
                         for x, y, w, h in casc.detectMultiScale(cv2.equalizeHist(gray), 1.1, 5, minSize=(mn, mn))]
        except Exception:                              # noqa: BLE001 - no face models: no faces (never a stop)
            faces = []
        faces.sort(key=lambda b: -b[2] * b[3])
        info["faces"] = faces[:6]
        if faces:
            x, y, w, h = faces[0]
            info["face_share"] = round(w * h * f * f / (W * H), 4)
            cx, cy = x + w / 2, y + h / 2
            bw, bh = w * 1.6, h * 1.6
            info["subject"] = [int(max(0, cx - bw / 2)), int(max(0, cy - bh / 2)), int(min(sw, bw)), int(min(sh, bh))]
            info["subject_by"] = "face"
            person = (w * 3.2) * (h * 6.0) * f * f / (W * H)
            info["cutout"] = len(faces) == 1 and 0.08 <= person <= 0.60
        else:
            lap = np.abs(cv2.Laplacian(cv2.GaussianBlur(gray, (3, 3), 0), cv2.CV_32F))
            lap = cv2.GaussianBlur(lap, (0, 0), max(2.0, gray.shape[1] / 40))
            tot = float(lap.sum())
            if tot > 1e-6:
                ys, xs = np.mgrid[0:lap.shape[0], 0:lap.shape[1]]
                mx, my = float((lap * xs).sum() / tot), float((lap * ys).sum() / tot)
                sx = math.sqrt(max(0.0, float((lap * (xs - mx) ** 2).sum() / tot)))
                sy = math.sqrt(max(0.0, float((lap * (ys - my) ** 2).sum() / tot)))
                info["subject"] = [int(max(0, (mx - sx) * k)), int(max(0, (my - sy) * k)), int(2 * sx * k), int(2 * sy * k)]
                info["subject_by"] = "energy"
        hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
        sat = float(hsv[..., 1].mean()) / 255
        white, dark = float((gray > 215).mean()), float((gray < 90).mean())
        edges = float((cv2.Canny(gray, 80, 160) > 0).mean())
        if white > 0.45 and sat < 0.12 and 0.01 < dark < 0.40 and edges > 0.03:
            info["kind"] = "document"               # a page / screenshot / record: mostly white, grey, dense type
        info["doc"] = {"white": round(white, 3), "sat": round(sat, 3), "dark": round(dark, 3), "edges": round(edges, 3)}
    except Exception:                                  # noqa: BLE001 - no OpenCV: size and aspect only
        pass
    return info


def _main_root(root):
    return re.sub(r"_p\d+$", "", root.rstrip("/\\"))


def info_for(root, rel):
    """picture_info of a project's file, cached in projects/<slug>/pic_info.json (by size + time, shared by the render parts: the
    picker's pick never changes between the render and an export made later)"""
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        return None
    try:
        st = os.stat(path)
        sig = f"{st.st_size}:{int(st.st_mtime)}"
    except OSError:
        return None
    cf = os.path.join(_main_root(root), "pic_info.json")
    try:
        cache = json.load(open(cf, encoding="utf-8"))
        cache = cache if isinstance(cache, dict) else {}
    except (OSError, ValueError):
        cache = {}
    key = rel.replace("\\", "/")
    hit = cache.get(key)
    if isinstance(hit, dict) and hit.get("sig") == sig and hit.get("v") == 1:
        return hit
    info = picture_info(path)
    if info is None:
        return None
    info["sig"] = sig
    cache[key] = info
    try:
        import threading                               # (the assembly line's renders pick in threads: one temp file each)
        tmp = cf + f".{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cache, f, separators=(",", ":"))
        os.replace(tmp, cf)
    except OSError:                                    # a read-only project: the info is used, not kept
        pass
    return info


def size_of(path):
    """(w, h) a page shows the picture at (EXIF orientation applied, as the browser does), or None"""
    try:
        from PIL import Image, ImageOps
        im = Image.open(path)
        w, h = im.size
        o = (im.getexif() or {}).get(274)
        return (h, w) if o in (5, 6, 7, 8) else (w, h)
    except Exception:                                  # noqa: BLE001
        return None


def anchor(info):
    """the subject's centre as a transform-origin on the 1920x1080 frame (fractions, kept 0.2-0.8 so a push never runs off a corner),
    or None (no subject found)"""
    if not info or info.get("subject_by") not in ("face", "energy"):
        return None
    sw, sh = info["w"], info["h"]
    x, y, w, h = info["subject"]
    f = cover((sw, sh))
    fx = ((x + w / 2) - sw / 2) * f + W / 2
    fy = ((y + h / 2) - sh / 2) * f + H / 2
    return [round(min(0.8, max(0.2, fx / W)), 3), round(min(0.8, max(0.2, fy / H)), 3)]


# ------------------------------------------------------------------ the templates: a move -> segments -> GSAP / a camera
def resolve(mv, t0, dur, size=None):
    """a still move over [t0, t0 + dur] -> {"move", "origin": (x, y) fractions of the frame, "amp", "segs": [(start, length,
    (scale0, scale1), (xPercent0, xPercent1), (yPercent0, yPercent1), ease)]} - the ONE description the page (move_js) and the
    editor exports (premiere._lf_cam) both play. size = the picture's (w, h): the guard holds for the file on disk now (a picture
    replaced by a smaller one after the pick never gets upscaled past 1.15x); the dict's "amp" can only lower it (amp_of). A tilt /
    pan also gives "box": (w, h) of the whole picture at its cover size on the frame (pan_fit) - the page's <img> is that box
    (origin_css, move_js); its offsets stay %W / %H of the frame like every move's, so the exports place the source the same way."""
    mv = dict(norm(mv) or {"move": "still_hold"})
    n = mv["move"]
    amp = amp_of(mv, size)
    A = lambda s: 1.0 + (float(s) - 1.0) * amp
    org = mv.get("origin") if isinstance(mv.get("origin"), (list, tuple)) and len(mv.get("origin")) == 2 else None
    dur = max(float(dur), 1e-3)
    segs, box = [], None
    if n in PANS:                                      # a tilt / pan: the WHOLE picture at its cover size (box), offsets along its axis
        fit = pan_fit(mv, size, dur)
        own = mv.get("amp")
        own = max(0.0, min(1.0, float(own))) if isinstance(own, (int, float)) and not isinstance(own, bool) else 1.0
        T = min(fit["travel"], fit["want"] * own)          # px on screen (the dict's own "amp" only lowers it)
        amp = 1.0 if fit["want"] <= 1e-9 else T / fit["want"]
        vert, sign = _axis(mv)
        s, m = fit["scale"], fit["m"]
        L, Lc = (H, fit["box"][1]) if vert else (W, fit["box"][0])
        tw = mv.get("toward")
        if isinstance(tw, (int, float)) and not isinstance(tw, bool):
            end = s * Lc * (0.5 - max(0.0, min(1.0, float(tw))))   # that point of the picture at the frame centre at the end ...
        else:
            end = -sign * T / 2                            # ... else a move centred on the picture
        lo, hi = (-m, m - T) if sign > 0 else (-m + T, m)  # (both ends inside the spare pixels: no edge ever shows)
        end = min(max(end, lo), hi) if lo <= hi else 0.0
        a, b = (end + sign * T) / L * 100, end / L * 100   # the picture centre's offset, %W / %H of the frame
        segs.append((t0, dur, (s, s), (0.0, 0.0) if vert else (a, b), (a, b) if vert else (0.0, 0.0), str(mv.get("ease", "kb"))))
        org = [0.5, 0.5]
        box = fit["box"] if size else None
    elif n == "still_push_drift" or n == "still_push":
        if n == "still_push_drift":
            s0 = A(float(mv.get("s0", PUSH_DRIFT["s0"])))
            s1 = A(float(mv.get("s0", PUSH_DRIFT["s0"])) * (1 + float(mv.get("zoom", PUSH_DRIFT["zoom"]))))
            d = float(mv.get("drift", PUSH_DRIFT["drift"])) * amp
            dx, dy = DIRS.get(str(mv.get("dir", "R")).upper(), (1, 0))
            # the measured drift is how far the content at the frame centre moves on screen (the study's tracker): with the push
            # around the centre that is h + h x s1/s0 for xPercent +h -> -h (9.3 %W = xPercent +-4.43, not +-4.65: 9.77 %W measured)
            h = d / (1 + s1 / s0)
            x0, x1, y0, y1 = dx * h, -dx * h, dy * h, -dy * h
            org = org or [0.5, 0.5]
        else:
            s0, s1 = A(1.0), A(1.0 + float(mv.get("zoom", PUSH["zoom"])))
            x0 = x1 = y0 = y1 = 0.0
            org = org or [0.5, 0.5]
        e = str(mv.get("ease", "kb"))
        if mv.get("entrance") == "settle" and dur > ENTRANCE["dur"] * 3:
            ed = ENTRANCE["dur"]
            over = 1 + (ENTRANCE["over"] - 1) * amp       # (a small picture: a smaller settle, so the guard holds)
            segs.append((t0, ed, (s0 * over, s0), (x0, x0), (y0, y0), ENTRANCE["ease"]))
            segs.append((t0 + ed, dur - ed, (s0, s1), (x0, x1), (y0, y1), e))
        else:
            segs.append((t0, dur, (s0, s1), (x0, x1), (y0, y1), e))
    elif n == "still_creep":
        if mv.get("variant") == "drift":
            s = A(CREEP_SCALE)
            tot = min(float(mv.get("speed", CREEP_SPEED)) * dur, CREEP_MAX) * amp
            dx = DIRS.get(str(mv.get("dir", "R")).upper(), (1, 0))[0] or 1
            segs.append((t0, dur, (s, s), (dx * tot / 2, -dx * tot / 2), (0.0, 0.0), str(mv.get("ease", "none"))))
            org = [0.5, 0.5]
        else:
            segs.append((t0, dur, (1.0, A(1 + float(mv.get("zoom", CREEP_IN)))), (0.0, 0.0), (0.0, 0.0), str(mv.get("ease", "none"))))
            org = org or [0.5, 0.5]
    elif n == "still_settle":
        a, b = A(mv.get("from", SETTLE["from"])), A(mv.get("to", SETTLE["to"]))
        sd = mv.get("dur", SETTLE["dur"])
        if isinstance(sd, (int, float)) and not isinstance(sd, bool) and sd > 0:     # a settle of its own length (seconds)
            hold = min(float(mv.get("hold", SETTLE["hold"])), max(0.0, dur - float(sd)))
            d = min(float(sd), dur - hold)
        else:                                          # the default: eases out until the cut (ref7's 5 callout settles)
            hold = min(float(mv.get("hold", SETTLE["hold"])), dur * SETTLE["hold_share"])
            d = dur - hold
        if hold > 0:
            segs.append((t0, hold, (a, a), (0.0, 0.0), (0.0, 0.0), "none"))
        segs.append((t0 + hold, d, (a, b), (0.0, 0.0), (0.0, 0.0), str(mv.get("ease", SETTLE["ease"]))))
        org = [0.5, 0.5]
    elif n == "still_pull":
        segs.append((t0, dur, (A(mv.get("s0", PULL["s0"])), 1.0), (0.0, 0.0), (0.0, 0.0), str(mv.get("ease", "kb"))))
        org = org or [0.5, 0.5]
    else:                                              # still_hold
        segs.append((t0, 0.0, (1.0, 1.0), (0.0, 0.0), (0.0, 0.0), "none"))
        org = [0.5, 0.5]
    segs = [(round(a, 4), round(d, 4), (round(s0, 5), round(s1, 5)), (round(x0, 4), round(x1, 4)), (round(y0, 4), round(y1, 4)), e)
            for a, d, (s0, s1), (x0, x1), (y0, y1), e in segs]
    out = {"move": n, "origin": (float(org[0]), float(org[1])), "amp": round(amp, 3), "segs": segs}
    if box:                                            # (a tilt / pan: the page's <img> box - every other move fills the frame)
        out["box"] = (round(float(box[0]), 2), round(float(box[1]), 2))
    return out


def _g(v):
    return f"{v:.5g}" if abs(v) >= 1e-4 else "0"


def move_js(sel, R):
    """the GSAP lines of a resolved move on the page's picture element (named eases only - never a JS function). The offsets are %W /
    %H of the FRAME; a tilt / pan's picture is its own box (R["box"]): GSAP's xPercent / yPercent are of the element, so they are
    turned into the box's own (the same pixels on screen)"""
    out = []
    bw, bh = R.get("box") or (W, H)
    kx, ky = W / float(bw), H / float(bh)
    for a, d, (s0, s1), (x0, x1), (y0, y1), e in R["segs"]:
        x0, x1, y0, y1 = x0 * kx, x1 * kx, y0 * ky, y1 * ky
        if d <= 0 or (abs(s1 - s0) < 1e-6 and abs(x1 - x0) < 1e-6 and abs(y1 - y0) < 1e-6):
            out.append(f'tl.set("{sel}",{{scale:{_g(s0)},xPercent:{_g(x0)},yPercent:{_g(y0)}}},{a:.3f});')
        else:
            out.append(f'tl.fromTo("{sel}",{{scale:{_g(s0)},xPercent:{_g(x0)},yPercent:{_g(y0)}}},'
                       f'{{scale:{_g(s1)},xPercent:{_g(x1)},yPercent:{_g(y1)},duration:{d:.3f},ease:"{e}"}},{a:.3f});')
    return "".join(out)


def origin_css(R):
    """the inline style of the picture element: its transform-origin (the anchor, a point of the frame) - and for a tilt / pan its
    box, the whole picture at its cover size centred on the frame (the frame's own overflow cuts it; .media fills the frame)"""
    ox, oy = R["origin"]
    if not R.get("box"):
        return f"transform-origin:{ox * 100:.2f}% {oy * 100:.2f}%"
    bw, bh = R["box"]
    l, t = (W - bw) / 2, (H - bh) / 2
    return (f"transform-origin:{(ox * W - l) / bw * 100:.2f}% {(oy * H - t) / bh * 100:.2f}%;"
            f"left:{l:.2f}px;top:{t:.2f}px;width:{bw:.2f}px;height:{bh:.2f}px")


def sample(R, t, ease_of=py_ease):
    """the resolved move at time t -> (scale, xPercent, yPercent): before the first segment its start, after the last its end"""
    segs = R["segs"]
    cur = segs[0]
    for sg in segs:
        if sg[0] <= t + 1e-6:
            cur = sg
    a, d, (s0, s1), (x0, x1), (y0, y1), e = cur
    p = 1.0 if d <= 0 else max(0.0, min(1.0, (t - a) / d))
    q = ease_of(e)(p) if 0.0 < p < 1.0 else p
    return s0 + (s1 - s0) * q, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q


# ------------------------------------------------------------------ the picker (spec section 4, DOC-CALM)
RUN_ON = ("gta_countdown_caption",)   # templates with no `hold` that run on over the footage after their shot (gtakit.run_on)


def has_text(s):
    """text sits on this still: an overlay (not a sticker) or an on-footage template - its OWN (held_text: an earlier shot's)"""
    return bool(s.get("template")) or any(isinstance(o, dict) and o.get("type") != "icon" for o in (s.get("overlays") or []))


def _motion():
    """studio.motion (its templates + the style packs' - quietly, once), or None"""
    try:
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            from studio import motion as M
        return M
    except Exception:                                  # noqa: BLE001 - no templates on this PC: nothing held
        return None


def held_text(shots, reg, plan):
    """{index in shots: "name" | "text"} - the shots a text of an EARLIER shot stays on over, as hf_build draws it (2nd review
    2026-11-13: those stills looked bare to the picker - a +10 % push_drift under a teal_dossier name lower third, pushes under a held
    GTA phone): a template's `hold` (the plan's value, else the template's default "auto": gtakit.span over the next PLAIN shots,
    hold N = the next N, fn.hold_max / hold_after; teal_dossier lower third / date, the GTA phones, checklists, flows, captions ...),
    gta_countdown_caption's run-on (gtakit.run_on: the footage after it until a card / a template, no `hold` parameter) - templates
    only with plan "motion" (hf_build draws none without it) - and an overlay with "span": true (its "dur" from its "at", 0.4 s exit;
    an "at_word" one counted from its shot's end). From the shots' starts only (slice / --only / the exports have no "end"): the span
    counts from the template's shot start (gtakit.span's own default) and a render part's page never carries a hold into the next
    part - the whole video's pick may give the first still of a part a calmer move than its page needed, never a push under text.
    "name" = a name lower third / quote (it creeps under it), "text" = any other (it holds)."""
    out = {}

    def mark(j, kind):
        out[j] = "text" if "text" in (out.get(j), kind) else "name"
    starts = [float(s.get("start") or 0) for s in shots]
    M = _motion() if (plan or {}).get("motion") and any(isinstance(s.get("template"), dict) and s["template"].get("type") for s in shots) else None
    from studio import gtakit as GK
    import inspect
    for k, s in enumerate(shots):
        tp = s.get("template") if isinstance(s.get("template"), dict) else None
        fn = getattr(M, str(tp.get("type")), None) if M is not None and tp and tp.get("type") else None
        if callable(fn):
            kind = "name" if text_kind({"template": tp}) == "name" else "text"
            try:
                params = inspect.signature(fn).parameters
            except (TypeError, ValueError):
                params = {}
            base = getattr(getattr(fn, "_catalog_fn", None), "__name__", "")
            if "hold" in params and GK.takes_hold(fn):        # (2026-11-15: the templates hf_build holds - a member's own numeric
                #                                                `hold` is its seconds on screen, nothing stays on after its shot)
                mode = GK.parse(GK.asked(fn, tp, params))      # (2026-11-16: as hf_build - the call's own hold, fn.hold_of)
                after, most = float(getattr(fn, "hold_after", GK.AFTER)), getattr(fn, "hold_max", None)
                n = 0
                for j in range(k + 1, len(shots) if mode is not None else 0):
                    if mode != "auto" and n >= mode:
                        break
                    if not GK.plain(shots[j], reg.get(str(shots[j].get("id")))):
                        break
                    if most is not None and starts[j] + after + GK.FADE - starts[k] > float(most) + 1e-6:
                        break
                    mark(j, kind)
                    n += 1
            elif tp.get("type") in RUN_ON or base in RUN_ON:
                for j in range(k + 1, len(shots)):
                    if not GK.plain(shots[j], reg.get(str(shots[j].get("id"))), strict=False):
                        break
                    mark(j, kind)
        for ov in s.get("overlays") or []:
            if not (isinstance(ov, dict) and ov.get("span") and ov.get("type") != "icon"):
                continue
            nxt = starts[k + 1] if k + 1 < len(starts) else starts[k]
            try:
                t0 = nxt if ov.get("at_word") else starts[k] + float(ov.get("at", 0.8))
                end = max(t0, starts[k] + 0.2) + float(ov.get("dur", 3.2)) + 0.4
            except (TypeError, ValueError):
                continue
            kind = "name" if text_kind({"overlays": [ov]}) == "name" else "text"
            for j in range(k + 1, len(shots)):
                if starts[j] >= end - 1e-6:
                    break
                mark(j, kind)
    return out


def text_kind(s):
    """callout (a callout / label box) | name (a name lower third / quote panel) | text (any other overlay / template) | None"""
    tt = str((s.get("template") or {}).get("type") or "") if isinstance(s.get("template"), dict) else ""
    ovs = [str(o.get("type")) for o in (s.get("overlays") or []) if isinstance(o, dict) and o.get("type") != "icon"]
    if (tt and CALLOUT.search(tt)) or any(o in CALLOUT_OV for o in ovs):
        return "callout"
    if (tt and NAMEQ.search(tt)) or any(o in NAME_OV or "quote" in o for o in ovs):
        return "name"
    return "text" if (tt or ovs) else None


BEATS = ("name", "quote", "reveal", "detail", "compare", "place", "document", "calm")


def beat_of(s, r, info):
    """the line's beat: the planner's "beat" tag, else from the picture / its source (a web page or a document picture = document)"""
    b = str(s.get("beat") or "").strip().lower()
    if b in BEATS:
        return b
    if s.get("kind") == "screenshot" or (info or {}).get("kind") == "document":
        return "document"
    return "calm"


def _rng(s, r, k):
    h = hashlib.md5(f"{s.get('id')}|{os.path.basename(str(r.get('file') or ''))}|{k}".encode("utf-8")).hexdigest()
    return random.Random(int(h[:12], 16))


def _avoid(avoid):
    return {avoid} if isinstance(avoid, str) else set(avoid or ())


def pick_dir(rng, avoid=None, allowed=None):
    """a push_drift direction by ref7's weights, never one of `avoid` (the push_drifts' before and after this one)"""
    av = _avoid(avoid)
    opts = [(d, w) for d, w in DIR_W if d not in av and (allowed is None or d in allowed)] or [(d, w) for d, w in DIR_W if d not in av]
    x = rng.random() * sum(w for _, w in opts)
    for d, w in opts:
        x -= w
        if x <= 0:
            return d
    return opts[-1][0]


def _down(rng, avoid):
    """a document's push_drift: down the page (D), else a diagonal down (DR / DL) that is not in `avoid`"""
    av = _avoid(avoid)
    if "D" not in av:
        return "D"
    d = "DR" if rng.random() < 0.5 else "DL"
    return d if d not in av else ("DL" if d == "DR" else "DR")


def _toward(org, avoid):
    """the push_drift direction toward a subject off centre (a face on the right -> the camera drifts right)"""
    if not org:
        return None
    av = _avoid(avoid)
    h = "R" if org[0] > 0.55 else "L" if org[0] < 0.45 else ""
    v = "D" if org[1] > 0.6 else "U" if org[1] < 0.4 else ""
    for d in ([h] if h else []) + ([v + h] if v and h else []) + ([v] if v else []):
        if d and d not in av:
            return d
    return None


def picked(m):
    """a move the picker wrote (it carries "by": why it was picked) - picked AGAIN on every pass, so an edit after a render (an
    overlay or label added, a picture swapped, a shot added or removed, a My-gameplay frame placed) gets a fresh pick; a movement
    without "by" (a hand plan's, a style's) is the shot's own and kept as written"""
    return isinstance(m, dict) and "by" in m


def is_part(root):
    """a render part's folder (projects/<slug>_pK next to its project): it plays the whole video's picks as slice / render_parts
    --only wrote them into its plan.json (a part never picks its stills again on its own: a repeat at the part join)"""
    r = str(root or "").rstrip("/\\")
    return bool(re.search(r"_p\d+$", r)) and os.path.isfile(os.path.join(_main_root(r), "plan.json"))


def assign(shots, reg, plan, root, info_of=None, log=None, repick=True, fixed=(), pack_cam=True):
    """the move picker: fill "movement" on every full-frame still that has none -> how many it filled. A shot's own movement (a hand
    plan's, a style's: no "by") is kept as written; the picker's own picks ("by") are dropped and picked again (repick=False: kept - a
    render part plays the whole video's picks; a pick left on a still that is no longer a full-frame still, or is now My gameplay,
    is dropped either way). fixed = shot ids never picked (the stills of render parts that are not built again: their moves are on
    their pages), counted as neighbours as they are. Deterministic: the same plan + pictures give the same moves (hf_build, the
    editor exports, slice and render_parts --only all call it; slice keeps the result in plan.json, --only in the parts' plan.json),
    and one part picked again with the others fixed gives an unchanged plan exactly the full pick (still_moves_selftest).
    plan "still_moves": "cycle" = none filled (the old zoom / pan cycle); plan "still_ease": "linear" = its moves ease "none".
    pack_cam (2026-11-16, bug mwjmxkk5): an official GTA 6 pack still is never picked (hf_build plays its one push to 1.06; a pick left
    on it is dropped, its neighbours see a break in the run) - False = a page rendered before that (premiere's export of it: that
    page's picker, a pack moment's own "hud" counting for nothing - _gameplay, 2026-11-16 review)"""
    from studio import gtakit as GK
    mode = str((plan or {}).get("still_moves") or "doc_calm").lower()
    calm = mode in ("doc_calm", "auto")
    fixed = set(fixed or ())
    hard = bool((plan or {}).get("cuts_only"))
    ease0 = "none" if str((plan or {}).get("still_ease") or "").strip().lower() in ("linear", "none") else "kb"
    info_of = info_of or (lambda r: info_for(root, r["file"]))
    cand = lambda s_, r_: full_still(s_, r_) and not _gameplay(s_, r_, pack_cam) and not (pack_cam and GK.pack_moment(r_))
    for s in shots:                                        # the picker's own picks: picked again (a render part: kept)
        if picked(s.get("movement")) and s.get("id") not in fixed:
            r = reg.get(str(s.get("id"))) or {}
            if repick or not calm or not cand(s, r):
                s.pop("movement")
    if not calm:
        return 0
    infos = {}

    def info_r(r):
        f = r.get("file")
        if not f:
            return None
        if f not in infos:
            infos[f] = info_of(r)
        return infos[f]

    def size_r(r):
        i_ = info_r(r)
        return (i_["w"], i_["h"]) if i_ else None

    def shape(r):
        """"tall" (a portrait the guard leaves at least half a tilt) | "wide" (a panorama it leaves half a pan) | None"""
        i_ = info_r(r)
        if not i_:
            return None
        a_ = i_.get("aspect", 1.0)
        if a_ < TALL and guard_amp({"move": "still_tilt"}, (i_["w"], i_["h"])) >= LOW_RES:
            return "tall"
        if a_ >= WIDE and guard_amp({"move": "still_pan"}, (i_["w"], i_["h"])) >= LOW_RES:
            return "wide"
        return None

    def ptd(j):
        """the tilt / pan direction of still j's move (U / D, L / R), or None"""
        m = shots[j].get("movement") if j is not None else None
        if name(m) not in PANS:
            return None
        vert, sign = _axis(m)
        return ("U" if sign < 0 else "D") if vert else ("L" if sign < 0 else "R")

    regs = [reg.get(str(s.get("id"))) or {} for s in shots]
    held = held_text(shots, reg, plan)                     # text of an earlier shot held / run on / spanned over this one
    txt = lambda j: has_text(shots[j]) or j in held
    tkind = lambda j: text_kind(shots[j]) or held.get(j)
    # a portrait the web search flagged (a comic cover, a poster: its inset card) that is tall + sharp enough and carries no text:
    # it tilts over its whole height instead (layout_of draws it full once its move is a tilt); else it stays that card
    def squeezed(j):
        """between two KEPT tilts going opposite ways: any tilt repeats one of them (a flagged cover keeps its card then)"""
        ds = set()
        for i in (j - 1, j + 1):
            if not (0 <= i < len(shots) and name(shots[i].get("movement")) == "still_tilt" and cand(shots[i], regs[i])):
                return False
            ds.add(ptd(i))
        return len(ds) == 2

    # (a render part - repick=False - plays the whole video's picks: its cover tilts only when that pick says so - a part built before
    # the tilts keeps the card its page shows, also in a later Premiere / CapCut export)
    tiltc = {j for j, (s, r) in enumerate(zip(shots, regs)) if repick and not s.get("movement") and s.get("id") not in fixed
             and portrait_card(s, r) and not _gameplay(s, r, pack_cam) and not txt(j) and shape(r) == "tall" and not squeezed(j)}

    def kept(j):
        """(name, text on it, sits still, push_drift dir) of a still that keeps its move - None: it gets a pick"""
        s, r = shots[j], regs[j]
        m = s.get("movement")
        if not m:
            return ("cycle", txt(j), False, None) if s.get("id") in fixed else None   # (a built part's old cycle move)
        nm = name(m)
        st = nm == "still_hold" or (bool(norm(m)) and static(m, size_r(r)))
        return (nm, txt(j), st, str((m.get("dir") if isinstance(m, dict) else None) or "R").upper() if nm == "still_push_drift" else None)

    ok_ = [cand(s, r) or j in tiltc for j, (s, r) in enumerate(zip(shots, regs))]
    kv_ = [kept(j) if c else None for j, c in enumerate(ok_)]   # (a still is never picked before its own turn)
    pds = []                                               # every push_drift in order: [index, kept, dir, (rule, origin), dir before]
    prev, prev_j, last_dir = None, None, None              # prev = (name, text, still, dir) of the still before (None: a clip / card)
    fam_n = {f: 0 for f, _ in MIX}                         # the bare stills so far by the mix's families (kept moves too)
    n_call = n_push = filled = 0
    mine = []                                              # the stills picked here (in order)
    for k, s in enumerate(shots):
        r = regs[k]
        if not ok_[k]:
            prev, prev_j = None, None                      # a clip / card / inset breaks the run of stills
            continue
        text, tk = txt(k), tkind(k)
        kv = kv_[k]
        if kv:                                             # a kept move counts as the picks do (quotas, directions, the mix)
            n_call += tk == "callout"
            n_push += kv[0] in ("still_push_drift", "still_push")
            if not kv[1] and FAMILY.get(kv[0]):
                fam_n[FAMILY[kv[0]]] += 1
            if kv[3]:
                pds.append([k, True, kv[3], None, last_dir])
            last_dir = kv[3] or last_dir
            prev, prev_j = kv, k
            continue
        nxt = None                                         # look-ahead: the next still's kept move, or (soft) the hold its text gets
        if k + 1 < len(shots) and ok_[k + 1]:
            nxt = kv_[k + 1] or (("", True, True, None, "soft") if tkind(k + 1) in ("text", "callout") else None)
        # (the direction avoids the push_drift before it only - as the full pick, where nothing is kept yet: the kept push_drift
        # after it is checked once every still is picked, and only a real repeat takes another direction (below))
        avoid = {last_dir} if last_dir else set()
        pn = (prev or ("",))[0]
        pt_prev = ptd(prev_j) if prev else None            # (the still before: its tilt / pan direction)
        info = info_r(r)
        size = (info["w"], info["h"]) if info else None
        rng = _rng(s, r, k)
        org = anchor(info)
        face = bool(info) and info.get("subject_by") == "face" and info.get("face_share", 0) >= FACE_SHARE
        pd_amp = guard_amp({"move": "still_push_drift"}, size) if size else 1.0
        beat = beat_of(s, r, info)
        form = "tall" if k in tiltc else shape(r)
        subj = None                                        # the subject's centre as fractions of the picture (x, y)
        if info and info.get("subject_by") in ("face", "energy"):
            x_, y_, w_, h_ = info["subject"]
            subj = ((x_ + w_ / 2) / max(info["w"], 1), (y_ + h_ / 2) / max(info["h"], 1))
        aim = lambda i_: subj is not None and (info.get("subject_by") == "face" or abs(subj[i_] - 0.5) > 0.1)   # (a face always)

        def drift(d, by, rule="any", **kw):
            return dict({"move": "still_push_drift", "dir": d, "ease": ease0, "by": by, "_rule": rule}, **kw)

        def push(by):
            return {"move": "still_push", "ease": ease0, "origin": org or [0.5, 0.5], "by": by}

        def tilt(by):
            """a portrait: up / down to its subject (a face: always; a page: from its top down), else either way - never the way of
            a tilt right before it"""
            if beat == "document":
                d, tw = "D", 0.0
            elif aim(1):
                d, tw = ("U" if subj[1] < 0.5 else "D"), round(subj[1], 3)
            else:
                d, tw = ("D" if rng.random() < 0.5 else "U"), None
            if pn == "still_tilt" and d == pt_prev:
                d = "U" if d == "D" else "D"
            return dict({"move": "still_tilt", "dir": d, "ease": ease0, "by": by}, **({"toward": tw} if tw is not None else {}))

        def pan(by, wide=True):
            """sideways: a wide picture toward its subject (else ref7's R / L weights), a landscape's either way - never the way of
            a pan right before it"""
            tw = None
            if wide and aim(0):
                d, tw = ("R" if subj[0] > 0.5 else "L"), round(subj[0], 3)
            else:
                d = pick_dir(rng, {pt_prev} if pn == "still_pan" and pt_prev else None, ("R", "L"))
            if pn == "still_pan" and d == pt_prev:
                d = "L" if d == "R" else "R"
            return dict({"move": "still_pan", "dir": d, "ease": ease0, "by": by}, **({"toward": tw} if tw is not None else {}))

        def mixed(by):
            """a landscape: THE MIX - the family furthest behind its share of the bare stills so far (a lottery on the shortfalls,
            this shot's rng), never the family of the still before (pushes alternate with pulls / pans), only what the guard
            leaves at least half of"""
            n_ = sum(fam_n.values())
            fits = {"push": pd_amp >= LOW_RES, "pull": guard_amp({"move": "still_pull"}, size) >= LOW_RES if size else True,
                    "pan": guard_amp({"move": "still_pan"}, size) >= LOW_RES if size else True,
                    "creep": guard_amp({"move": "still_creep"}, size) >= LOW_RES if size else True}
            opts = [(f, sh) for f, sh in MIX if fits[f] and f != FAMILY.get(pn)] or [("push", 1.0)]
            short = [(f, max(0.0, sh * (n_ + 1) - fam_n[f])) for f, sh in opts]
            if sum(w for _, w in short) <= 1e-9:           # (each one at or past its share: by the shares)
                short = opts
            x = rng.random() * sum(w for _, w in short)
            f = short[-1][0]
            for f_, w in short:
                x -= w
                if x <= 0:
                    f = f_
                    break
            if f == "pull":
                return {"move": "still_pull", "ease": ease0, "by": by + " (pull)"}
            if f == "pan":
                return pan(by + " (pan)", wide=False)
            if f == "creep":
                return creep(by + " (gentle zoom)")
            return drift(pick_dir(rng, avoid), by + " (push)")

        def creep(by, lowres=False):
            return dict({"move": "still_creep", "variant": "in", "origin": org or [0.5, 0.5], "by": by}, **({"lowres": True} if lowres else {}))

        def creep_or_hold(by):
            c = creep(by)
            return c if guard_amp(c, size) >= 1.0 else {"move": "still_hold", "by": by + " (too small for a creep)"}

        if tk:                                             # step 1 - text on the still wins
            if tk == "callout":
                n_call += 1
                mv = {"move": "still_settle", "variant": "callout", "by": "callout"} if (n_call - 1) % SETTLE_EVERY == 0 \
                    else {"move": "still_hold", "by": "callout"}
            elif tk == "name":
                mv = creep("name / quote")
            else:
                mv = {"move": "still_hold", "by": "text on the still"}
        elif form == "tall":                               # step 2 - the picture's shape (Papa Tahibou TALL's basic Ken Burns): a portrait
            mv = tilt("portrait" + (" (instead of its card)" if k in tiltc else ""))   # tilts over its height
        elif form == "wide":                               # ... a panorama pans across its width
            mv = pan("wide picture")
        elif pd_amp < LOW_RES:                             # step 3 - a small picture: never upscaled more than 1.15x
            mv = creep_or_hold("low resolution")
        elif beat == "document":                           # step 4 - a page: down the page
            mv = drift(_down(rng, avoid), "document", "document")
        elif face:                                         # step 5 - a face: drift toward it (or a push anchored on it)
            d = _toward(org, avoid) or pick_dir(rng, avoid)
            mv = drift(d, "face", "face") if pn != "still_push_drift" else push("face")
        else:                                              # step 6 - a landscape: the mix (push / pull / pan / gentle zoom)
            mv = mixed(beat + ": the mix")
        # step 4 - against the still before AND the one after (its own move, or the hold its text gets): never the same move twice
        # in a row (a hold next to a hold only when both carry text), and never a still photo next to a still one when no text is
        # on it (a move the guard scales to nothing sits still too: it is not "another move"). Text on this one and nothing
        # text-safe fits (a callout's pointer, a small picture): it holds - text never moves under a push
        # (the next still's predicted hold is soft: that still picks after this one and may still creep under its text)
        # (a tilt / pan right after one going the other way is another move on screen; a portrait's tilt / a panorama's pan never
        # leaves its shape: it only takes the other direction - below, right before a kept one)
        nb = [(v, j) for v, j in ((prev, prev_j), (nxt, k + 1)) if v]

        def bad(c, hard=False):
            for v, j in nb:
                nm_, tx_, st_ = v[:3]
                if hard and len(v) > 4:
                    continue
                other_way = nm_ in PANS and len(v) <= 4 and ptd(j) is not None and c.get("dir") and c["dir"] != ptd(j)
                if name(c) == nm_ and not (nm_ == "still_hold" and text and tx_) and not other_way:
                    return True
                if st_ and not text and static(c, size):
                    return True
            return False

        keep = name(mv) in PANS and form and (k in tiltc or not (bad(mv) and bad(dict(mv, dir={"U": "D", "D": "U", "L": "R", "R": "L"}.get(
            mv.get("dir"), mv.get("dir"))))))             # (squeezed between a tilt each way: a plain portrait takes another move)
        if not keep and bad(mv):
            why = (mv.get("by") or "calm") + ", not twice in a row"
            hold_ = lambda: {"move": "still_hold", "by": why}
            if text:                                       # text on it: a creep that fits whole (never under a callout's pointer), or it holds
                order = ([] if tk == "callout" else [lambda: (lambda c: c if guard_amp(c, size) >= 1.0 else None)(creep(why + " (text-safe)"))]) + [hold_]
            else:
                D = lambda: drift(pick_dir(rng, avoid), why) if pd_amp >= LOW_RES else None
                P = lambda: push(why) if guard_amp({"move": "still_push"}, size) >= LOW_RES else None
                C = lambda: creep(why) if guard_amp({"move": "still_creep"}, size) >= LOW_RES else None
                # a picture the guard leaves (almost) no move: the creep plays whole past the guard (+2.8 % on an upscale it already
                # has) - never a still photo after a still one without text
                L = lambda: creep(why + " - a small picture: the creep plays whole", lowres=True)
                order = {"still_push_drift": [P, C, hold_, L], "still_push": [D, C, hold_, L], "still_creep": [hold_, D, P, L],
                         "still_pull": [D, P, C, hold_, L], "still_settle": [hold_, D, P, C, L],
                         "still_hold": [D, C, P, L]}.get(name(mv), [D, P, C, hold_, L])   # (a landscape's pan: D P C ...)
            cands = [c for c in (f() for f in order) if c is not None]
            # (none fits both neighbours: the one that fits the still before and a kept one after; squeezed between a still photo and
            # a kept move of the same name - a small picture with nothing else that moves -: it moves, never a 2nd still photo)
            mv = (next((c for c in cands if not bad(c)), None) or next((c for c in [mv] + cands if not bad(c, True)), None)
                  or (hold_() if text else next((c for c in cands if not static(c, size)), None) or hold_()))
        if name(mv) in ("still_push_drift", "still_push"):
            n_push += 1
            if hard and n_push % ENTRANCE_EVERY == 4 and pd_amp >= 1.0:
                mv["entrance"] = "settle"                  # the hard cut's entrance settle (ref7: 4 of 29 pushes)
        if size and not mv.get("lowres") and name(mv) not in PANS:   # (a tilt / pan: fitted to the shot's own length by resolve)
            a = guard_amp(mv, size)
            if a < 1.0:
                mv["amp"] = round(a, 3)
        rule = mv.pop("_rule", "any")
        if name(mv) == "still_push_drift":
            pds.append([k, False, mv["dir"], (rule, org), last_dir])
            last_dir = mv["dir"]
        if not text and FAMILY.get(name(mv)):
            fam_n[FAMILY[name(mv)]] += 1
        s["movement"] = mv
        prev, prev_j = (name(mv), text, static(mv, size), mv.get("dir") if name(mv) == "still_push_drift" else None), k
        mine.append(k)
        filled += 1
    # push_drift never the same direction twice in a row - also into a KEPT one after it (a shot's own, a built part's): a pick right
    # before it that drew its direction takes another one. Only on that real repeat (2nd review 2026-11-13: avoiding every far-away
    # kept push_drift up front gave an unchanged plan other directions on --only / the assembly line / the render doctor than in the
    # full pick; now one part picked again with the others fixed gives exactly the full pick). (The push_drift before that pick keeps
    # its direction: a pick's neighbours in the sequence are only ever changed here, right before a kept one.)
    for a, b in zip(pds, pds[1:]):
        if b[1] and not a[1] and a[2] == b[2]:
            k, (rule, org) = a[0], a[3]
            av = {d for d in (a[4], b[2]) if d}
            rng = _rng(shots[k], regs[k], f"{k}|next")
            d = (_down(rng, av) if rule == "document" else (_toward(org, av) or pick_dir(rng, av)) if rule == "face"
                 else pick_dir(rng, av, ("R", "L")) if rule == "wide" else pick_dir(rng, av))
            shots[k]["movement"]["dir"] = a[2] = d
    # a tilt / pan never right before a KEPT one of its kind going the same way (a shot's own, a built part's): it takes the other
    # direction - unless the still before it already goes that way (the same rule as the push_drifts: only on that real repeat)
    flip = {"U": "D", "D": "U", "L": "R", "R": "L"}
    for j in mine:
        mj = shots[j].get("movement")
        if (name(mj) in PANS and j + 1 < len(shots) and ok_[j + 1] and kv_[j + 1] and name(shots[j + 1].get("movement")) == name(mj)
                and ptd(j) == ptd(j + 1)):
            o = flip[ptd(j)]
            if not (j > 0 and ok_[j - 1] and name(shots[j - 1].get("movement")) == name(mj) and ptd(j - 1) == o):
                mj["dir"] = o
    if log and filled:
        log(f"[stills] {filled} still{'s' if filled > 1 else ''} got a move (DOC-CALM picker): " + ", ".join(
            f"{m.replace('still_', '')} x{c}" for m, c in sorted(_count(shots).items())))
    return filled


def _count(shots):
    out = {}
    for s in shots:
        nm = name(s.get("movement")) if is_still(s.get("movement")) else None
        if nm:
            out[nm] = out.get(nm, 0) + 1
    return out


def show(slug):
    root = os.path.join("projects", slug)
    plan = json.load(open(os.path.join(root, "plan.json"), encoding="utf-8"))
    reg = json.load(open(os.path.join(root, "sources.json"), encoding="utf-8"))
    shots = json.loads(json.dumps(plan.get("shots") or []))
    own = {s.get("id") for s in shots if s.get("movement") and not picked(s.get("movement"))}   # (a pick slice kept is not "own")
    assign(shots, reg, plan, root)
    for s in shots:
        m = s.get("movement")
        if m:
            print(f"shot {s.get('id')}: {json.dumps(m, ensure_ascii=False)}" + ("  (the plan's own)" if s.get("id") in own else ""))
    if str(plan.get("still_moves") or "").lower() == "cycle":
        print("plan still_moves = cycle: the old zoom / pan cycle")


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()                                    # 2026-11-16 (bug mwjt1kab): a title / name with an emoji prints as "?" on a cp1252 console, never a crash
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    show(sys.argv[1])
