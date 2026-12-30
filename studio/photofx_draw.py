# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Photo treatments ("photo fx", 2026-12-03): the geometry, the stylesheet and the drawing (the chooser is studio/photofx.py).

A treatment is a designed way of showing ONE photo for the length of its shot instead of the plain full-frame picture with its
move: frame (a framed card on a dark grid, a short caption under it), print (a paper print over the photo's own blurred copy),
twoup (this photo beside the previous shot's on a tinted grid, a label each), nametag (a portrait in a rounded frame with the
spoken name on a tag) and bignum (one huge spoken number over the dimmed, still moving photo). Everything else stays PLAIN.

WHAT IS READ (nothing is written to plan.json here):
  plan["photofx"] = {"v": 1, "seed", "profile": "lite" | "full"}   the record plan_gemini.finish writes; no profile = lite
  shot["photofx"] = {"type", "by", "fit", "v": {"tilt", "enter"}, "text": {...}, "pair": {"id", "file"}}   the chooser's pick
      text: frame / print {"cap"}; twoup {"l", "r"}; nametag {"name", "at"}; bignum {"num", "unit", "at"} (at = seconds from
      the shot's start). Text is shown UPPERCASE through html.escape with dir="auto" - never made up, never cut here.
  plan["da"] accent / background / text (# + 3 / 6 / 8 hex, else #F5A524 / #0B1220 / #FFFFFF) -> --pa / --pb / --pt.

  layout(pick, info, info_b=None, text_ok=True) -> the boxes, sizes and crop positions (pure numbers; the chooser's dry draw)
  draw(ctx, t0, dur, shot, entry, root, plan)   -> the type drawn: ONE wrapper <div id="phx<id>" class="clip tpl phx phx-<type>">
      on track 12 over the untouched base still, its timeline calls, its own small pictures hf/media/phx<id><tag>.jpg
  THEME = {"css", "faces"}                       the sheet hf_build puts on a page once (mctx.borrowed), only when one was drawn

THE NUMBERS (1920x1080; no text or box edge below y 860: the subtitles; 40 px from every side):
  frame    card of the picture's aspect (1.2-2.1) inside 1240x698, centre (960, 440) with a caption / (960, 500) without, border
           3 px, radius 6, tilt +-1.2; in 0.5 s power3.out from the left / right / below; caption at y 812 (44 px) 0.35 s later
  print    paper #f4f1ea, 16 px margin (64 px under a caption), the picture WHOLE in 560x700 / 720x640 / 980x620 by its aspect,
           centre (960, 452), tilt +-2.5, falls in 0.6 s back.out(1.4); the caption (34 px) is part of the paper
  twoup    two 820x512 cards, centres (500, 440) and (1420, 440), -1 / +1 degree, a 2x420 accent divider at x 959, labels at y 730
  nametag  frame 560x640, radius 24, centre (960, 420), the biggest face 243 px high with its centre at (280, 280); the name on an
           accent tag at y 740-812 that opens 0.2 s before the name is said
  bignum   scrim rgba(5,8,15,.62), the number at y 430 (300 / 240 / 190 px by its length), the unit at y 610 (64 px), 0.25 s
           before the number is said; no card, no picture of its own, the same on both profiles
  A picture is never drawn above stillmotion.MAX_UP (1.15 x its own pixels) at its largest scale, the hold included.
  A card is made a little smaller than its box when its tilt and its hold would carry a corner past y 860 or the 40 px margin.

THE TYPE: the family every motion page already declares - 'Mont' (motion.font_css(): the bundled Montserrat files, weights
500-900), first in both stacks, so a treatment looks the same on every PC and on a cloud box; no face of its own is declared
(THEME["faces"] is empty: a family named 'Montserrat' would also change the base subtitle font on the pages that drew one).

PROFILES: lite (8 GB PC, no NVIDIA) = no hold tween at all and flat shadows - after its entrance the frame is still, so Fast
export stores one picture; full = soft shadows and a slow linear hold to the cut (card x1.035, print x1.03 + 0.8 degree,
two-up x1.025, name frame x1.03, the print's backdrop x1.08). The geometry is the same on both.

SEEK-SAFE: only tl.to / tl.fromTo with literal numbers, selectors by id; no stagger, repeat, delay, onUpdate, CSS animation,
blur or blend rule, no clock, no random. The blurred backdrop is a small pre-made JPEG. No exit: it holds to its cut.

THE SWITCH: YTA_PHOTOFX (studio/flags.py photofx(), default ON); off = draw refuses and the page is today's.
FALLBACK: layout and draw raise PhotoFxSkip (.plain = one plain sentence); draw turns every other error into it, appends nothing
and removes the pictures it made. hf_build then leaves the plain photo with its move, and notes the skip in hf/photofx.json."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import html, math, os, re

W, H = 1920, 1080
SAFE_Y = 860                      # no treatment text or box edge under this line (the subtitles: .cap bottom 92 px, 78 px type)
MARGIN = 40                       # px kept free on every side
TYPES = ("frame", "print", "twoup", "nametag", "bignum")
ACCENT, BACK, TEXT = "#F5A524", "#0B1220", "#FFFFFF"       # when plan["da"] has no valid colour
HOLD = {"frame": 1.035, "print": 1.03, "twoup": 1.025, "nametag": 1.03, "bignum": 1.0}   # the largest drawn scale (full profile)
PRINT_TURN = 0.8                  # degrees the print turns on during its hold (full profile)
ADV_DISPLAY, ADV_TEXT = 0.80, 0.80   # a capital's advance / its size (Montserrat 600-900 as the page declares it: 'Mont' - on the wide side)
_HEX = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")
_SID = re.compile(r"[A-Za-z0-9_-]+")
_DISPLAY = "font-family:'Mont','Montserrat','Arial Black',sans-serif"   # 'Mont' = the family motion.font_css() declares on every page
_TEXT = "font-family:'Mont','Inter','Segoe UI',Arial,sans-serif"        # (weight 600 = Montserrat-SemiBold)

CSS = (
    ".phx{overflow:hidden}"
    ".phx div,.phx img,.phx span,.phx i,.phx b{box-sizing:border-box}"
    ".phx-frame,.phx-print,.phx-twoup,.phx-nametag{background:var(--pb)}"
    ".phx-grid{position:absolute;inset:0;background-color:var(--pb);"
    "background-image:radial-gradient(ellipse at 50% 45%,transparent 40%,rgba(0,0,0,.55) 100%),"
    "linear-gradient(rgba(255,255,255,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.07) 2px,transparent 2px);"
    "background-size:100% 100%,96px 96px,96px 96px;background-position:0 0,-1px 11px,-1px 11px}"
    ".phx-tint{position:absolute;inset:0;background:var(--pa);opacity:.08}"
    ".phx-bed{position:absolute;inset:-5%;background-color:var(--pb);background-size:100% 100%,cover;"
    "background-position:50% 50%;background-repeat:no-repeat;transform-origin:50% 50%}"
    ".phx-card{position:absolute;overflow:hidden;border:3px solid rgba(255,255,255,.9);border-radius:6px;background:#0a0d14;"
    "transform-origin:50% 50%}"
    ".phx-card img,.phx-face img{display:block;width:100%;height:100%;object-fit:cover}"
    ".phx-cap{position:absolute;left:0;top:812px;width:1920px;height:44px;display:flex;justify-content:center;align-items:center;"
    "gap:18px;" + _DISPLAY + ";font-weight:800;font-size:44px;line-height:44px;letter-spacing:.04em;color:var(--pt);"
    "white-space:nowrap}"
    ".phx-cap i{display:block;flex:none;width:6px;height:44px;background:var(--pa)}"
    ".phx-paper{position:absolute;padding:16px;background:#f4f1ea;border-radius:2px;transform-origin:50% 50%}"
    ".phx-paper img{display:block;object-fit:contain;background:#e7e3d9}"
    ".phx-pcap{position:absolute;left:16px;right:16px;bottom:0;height:64px;display:flex;justify-content:center;align-items:center;"
    + _TEXT + ";font-weight:600;font-size:34px;line-height:34px;letter-spacing:.02em;color:#222;white-space:nowrap}"
    ".phx-grp{position:absolute;inset:0;transform-origin:960px 440px}"
    ".phx-div{position:absolute;left:959px;top:230px;width:2px;height:420px;background:var(--pa);transform-origin:50% 0}"
    ".phx-lab{position:absolute;top:730px;width:820px;height:36px;display:flex;justify-content:center;align-items:center;"
    + _DISPLAY + ";font-weight:800;font-size:36px;line-height:36px;letter-spacing:.04em;color:var(--pt);white-space:nowrap}"
    ".phx-face{position:absolute;overflow:hidden;border-radius:24px;background:#0a0d14;box-shadow:8px 8px 0 var(--pa);"
    "transform-origin:50% 50%}"
    ".phx-face b{position:absolute;inset:0;border:4px solid rgba(255,255,255,.9);border-radius:24px}"
    ".phx-row{position:absolute;left:0;width:1920px;display:flex;justify-content:center;align-items:center}"
    ".phx-tag{flex:none;height:72px;padding:0 34px;border-radius:12px;background:var(--pa);display:flex;align-items:center;"
    "transform-origin:0 50%}"
    ".phx-tag span{" + _DISPLAY + ";font-weight:900;font-size:46px;line-height:46px;letter-spacing:.02em;white-space:nowrap}"
    ".phx-scrim{position:absolute;inset:0;background:rgba(5,8,15,.62)}"
    ".phx-num{flex:none;" + _DISPLAY + ";font-weight:900;line-height:1;letter-spacing:-.01em;color:var(--pt);white-space:nowrap;"
    "text-shadow:0 6px 0 rgba(0,0,0,.35);transform-origin:50% 50%}"
    ".phx-unit{flex:none;" + _DISPLAY + ";font-weight:800;font-size:64px;line-height:64px;letter-spacing:.06em;color:var(--pa);"
    "white-space:nowrap;text-shadow:0 3px 0 rgba(0,0,0,.35)}\n"
)
THEME = {"css": CSS, "faces": []}


class PhotoFxSkip(ValueError):
    """this treatment is not drawn (the plain photo with its move stays); .plain = why, one plain sentence"""

    def __init__(self, plain="the photo treatment could not be drawn"):
        self.plain = " ".join(str(plain).split()) or "the photo treatment could not be drawn"
        super().__init__(self.plain)


# ------------------------------------------------------------------ small helpers
def _num(v, d=None):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else d


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _size(info, what="the picture"):
    w, h = (_num(info.get("w"), 0.0), _num(info.get("h"), 0.0)) if isinstance(info, dict) else (0.0, 0.0)
    if w < 1 or h < 1:
        raise PhotoFxSkip(f"{what} could not be read")
    return w, h


def _max_up():
    from studio import stillmotion as SM
    return float(SM.MAX_UP)


def _pos(info):
    """the crop position: stillmotion.anchor as object-position percentages, else the centre"""
    from studio import stillmotion as SM
    try:
        a = SM.anchor(info)
    except Exception:                                  # noqa: BLE001 - an info without a subject box: the centre
        a = None
    if not a or _num(a[0]) is None or _num(a[1]) is None:
        return [50.0, 50.0]
    return [round(_clamp(a[0], 0.0, 1.0) * 100, 1), round(_clamp(a[1], 0.0, 1.0) * 100, 1)]


def _half(w, h, deg, scale=1.0):
    """half the width / height a w x h box covers when it is turned deg degrees and scaled"""
    a = math.radians(abs(deg))
    return (w * math.cos(a) + h * math.sin(a)) / 2 * scale, (h * math.cos(a) + w * math.sin(a)) / 2 * scale


def _bounds(cx, cy, w, h, deg=0.0, scale=1.0, about=None, gscale=1.0):
    """[x0, y0, x1, y1] of a box at its largest: turned, scaled, then scaled with its group about a point"""
    hw, hh = _half(w, h, deg, scale)
    b = [cx - hw, cy - hh, cx + hw, cy + hh]
    if about:
        b = [about[0] + (b[0] - about[0]) * gscale, about[1] + (b[1] - about[1]) * gscale,
             about[0] + (b[2] - about[0]) * gscale, about[1] + (b[3] - about[1]) * gscale]
    return [round(v, 1) for v in b]


def _line(text, cx, top, size, adv, extra=0.0):
    """a one-line text box (its width is an estimate on the wide side: the page centres the real line)"""
    w = len(text) * size * adv + extra
    return {"text": text, "x": round(cx - w / 2, 1), "y": top, "w": round(w, 1), "h": size, "size": size}


def _words(pick, key, text_ok=True):
    """the pick's own text, as shown: one line, UPPERCASE ('' = none)"""
    t = pick.get("text") if isinstance(pick.get("text"), dict) else {}
    v = t.get(key)
    if not text_ok or not isinstance(v, str):
        return ""
    return " ".join(v.split()).upper()


def _at(pick):
    t = pick.get("text") if isinstance(pick.get("text"), dict) else {}
    return max(0.0, _num(t.get("at"), 0.0))


def _up_check(up, what):
    if up > _max_up() + 1e-6:
        raise PhotoFxSkip(f"{what} is too small for this treatment (it would be enlarged {up:.2f}x, past {_max_up():.2f}x)")
    return round(up, 4)


def _wide_check(line, room, what):
    if line["w"] > room + 1e-6:
        raise PhotoFxSkip(f"{what} is too long for its line (about {line['w']:.0f} px of {room:.0f})")
    return line


def _finish(out):
    """the lowest drawn edge, and the two frame rules every type keeps: nothing under y 860, 40 px from every side"""
    rects = list(out["bounds"].values()) + [[t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"]] for t in out["texts"].values()]
    out["bottom"] = round(max([r[3] for r in rects] or [0.0]), 1)
    for r in rects:
        if r[0] < MARGIN - 0.5 or r[1] < MARGIN - 0.5 or r[2] > W - MARGIN + 0.5 or r[3] > SAFE_Y + 0.5:
            raise PhotoFxSkip("the treatment would not stay inside the frame above the subtitles")
    return out


# ------------------------------------------------------------------ layout: pure geometry
def layout(pick, info, info_b=None, text_ok=True):
    """the geometry of a pick on the 1920x1080 frame (no file is read, nothing is written):
      {"type", "boxes": {tag: [x, y, w, h] at rest, not turned}, "bounds": {tag: [x0, y0, x1, y1] at its largest - tilt, hold and
       group scale included}, "texts": {tag: {"text" (as shown), "x", "y", "w", "h", "size"}}, "pics": {tag: {"w", "h" (the box
       the picture fills, px), "k" (its largest drawn scale), "up" (drawn px per source px at that scale), "pos": [x %, y %],
       "fit": cover | contain | crop, "crop": [x, y, w, h] source px (nametag)}}, "bottom" (the lowest edge), + the type's own
       values (tilt, enter, sign, foot, at, scale, size)}
    tag = the element id's last letter (phx<id>c ...). info = picture_info of the shot's own picture; info_b = of the PREVIOUS
    shot's picture (twoup's left card). text_ok=False = no text may be shown: a frame / print is laid out without its caption, a
    twoup without labels, and a nametag / bignum - nothing without their text - refuse.
    Raises PhotoFxSkip: unknown type, missing info / text / pair, a picture that would be drawn above stillmotion.MAX_UP at its
    largest scale (hold included, on both profiles: a pick is the same on every PC), a line too long for its place."""
    if not isinstance(pick, dict):
        raise PhotoFxSkip("the shot has no photo treatment")
    typ = pick.get("type")
    fn = {"frame": _lay_frame, "print": _lay_print, "twoup": _lay_twoup, "nametag": _lay_nametag, "bignum": _lay_bignum}.get(
        typ if isinstance(typ, str) else None)
    if fn is None:
        raise PhotoFxSkip(f"unknown photo treatment {str(typ)[:40]!r}")
    out = fn(pick, info, info_b, text_ok)
    out["type"] = typ
    return _finish(out)


def _lay_frame(pick, info, info_b, text_ok):
    sw, sh = _size(info)
    v = pick.get("v") if isinstance(pick.get("v"), dict) else {}
    tilt = _clamp(_num(v.get("tilt"), 1.2), -4.0, 4.0)
    enter = v.get("enter") if v.get("enter") in ("left", "right", "rise") else "rise"
    cap = _words(pick, "cap", text_ok)
    a = _clamp(sw / sh, 1.2, 2.1)
    cw = min(1240.0, 698.0 * a)
    ch = cw / a
    room = 360.0                                       # half the height the card may cover: (440 + 360 = 800 over the caption,
    hh = _half(cw, ch, tilt, HOLD["frame"])[1]         #  500 + 360 = 860 without one) - tilt and hold included
    if hh > room:
        cw, ch = cw * room / hh, ch * room / hh
    cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
    cx, cy = 960, (440 if cap else 500)
    up = _up_check(max(cw / sw, ch / sh) * HOLD["frame"], "the picture")
    out = {"tilt": tilt, "enter": enter, "boxes": {"c": [cx - cw // 2, cy - ch // 2, cw, ch]},
           "bounds": {"c": _bounds(cx, cy, cw, ch, tilt, HOLD["frame"])}, "texts": {},
           "pics": {"c": {"w": cw, "h": ch, "k": HOLD["frame"], "up": up, "pos": _pos(info), "fit": "cover"}}}
    if cap:
        out["texts"]["t"] = _wide_check(_line(cap, 960, 812, 44, ADV_DISPLAY, 24.0), W - 2 * MARGIN, "the caption")
    return out


def _lay_print(pick, info, info_b, text_ok):
    sw, sh = _size(info)
    v = pick.get("v") if isinstance(pick.get("v"), dict) else {}
    tilt = _clamp(_num(v.get("tilt"), 2.5), -6.0, 6.0)
    sign = -1.0 if tilt < 0 else 1.0
    cap = _words(pick, "cap", text_ok)
    a = sw / sh
    bw, bh = (560.0, 700.0) if a < 1.0 else ((720.0, 640.0) if a <= 1.3 else (980.0, 620.0))
    pw = min(bw, bh * a)
    ph = pw / a
    foot = 64 if cap else 16
    cx, cy = 960, 452
    room = min(SAFE_Y - cy, cy - MARGIN)               # 408: the paper's half height at its largest (tilt + turn, hold)
    for _ in range(8):                                 # (the margins do not shrink with the picture: a few rounds settle it)
        hh = _half(pw + 32, ph + 16 + foot, abs(tilt) + PRINT_TURN, HOLD["print"])[1]
        if hh <= room:
            break
        f = room / hh * 0.999
        pw, ph = pw * f, ph * f
    pw, ph = max(2, int(pw) // 2 * 2), max(2, int(ph) // 2 * 2)
    qw, qh = pw + 32, ph + 16 + foot
    up = _up_check(max(pw / sw, ph / sh) * HOLD["print"], "the picture")
    out = {"tilt": tilt, "sign": sign, "foot": foot, "boxes": {"c": [cx - qw // 2, cy - qh // 2, qw, qh]},
           "bounds": {"c": _bounds(cx, cy, qw, qh, abs(tilt) + PRINT_TURN, HOLD["print"])}, "texts": {},
           "pics": {"c": {"w": pw, "h": ph, "k": HOLD["print"], "up": up, "pos": [50.0, 50.0], "fit": "contain"}}}
    if cap:
        out["texts"]["t"] = _wide_check(_line(cap, 960, cy - qh // 2 + qh - 64 + 15, 34, ADV_TEXT), pw, "the caption")
    return out


def _lay_twoup(pick, info, info_b, text_ok):
    pair = pick.get("pair")
    if not isinstance(pair, dict) or not isinstance(pair.get("file"), str) or not pair["file"].strip():
        raise PhotoFxSkip("the two-up has no second picture")
    rw, rh = _size(info)
    lw, lh = _size(info_b, "the second picture")
    cw, ch, cy, g = 820, 512, 440, HOLD["twoup"]
    left, right = _words(pick, "l", text_ok), _words(pick, "r", text_ok)
    if not (left and right):                           # both labels or none
        left = right = ""
    about = (960.0, 440.0)
    out = {"boxes": {"l": [500 - cw // 2, cy - ch // 2, cw, ch], "r": [1420 - cw // 2, cy - ch // 2, cw, ch], "d": [959, 230, 2, 420]},
           "bounds": {"l": _bounds(500, cy, cw, ch, 1.0, 1.0, about, g), "r": _bounds(1420, cy, cw, ch, 1.0, 1.0, about, g),
                      "d": _bounds(960, 440, 2, 420, 0.0, 1.0, about, g)}, "texts": {},
           "pics": {"l": {"w": cw, "h": ch, "k": g, "up": _up_check(max(cw / lw, ch / lh) * g, "the second picture"),
                          "pos": _pos(info_b), "fit": "cover"},
                    "r": {"w": cw, "h": ch, "k": g, "up": _up_check(max(cw / rw, ch / rh) * g, "the picture"),
                          "pos": _pos(info), "fit": "cover"}}}
    if left:
        out["texts"]["t"] = _wide_check(_line(left, 500, 730, 36, ADV_DISPLAY), cw, "the left label")
        out["texts"]["u"] = _wide_check(_line(right, 1420, 730, 36, ADV_DISPLAY), cw, "the right label")
    return out


def _lay_nametag(pick, info, info_b, text_ok):
    sw, sh = _size(info)
    name = _words(pick, "name", text_ok)
    if not name:
        raise PhotoFxSkip("the name tag has no name")
    faces = [f for f in (info.get("faces") or []) if isinstance(f, (list, tuple)) and len(f) == 4
             and all(_num(x) is not None for x in f) and f[2] > 0 and f[3] > 0]
    if not faces:
        raise PhotoFxSkip("the name tag needs a face in the picture")
    fx, fy, fw, fh = max(faces, key=lambda f: f[2] * f[3])
    fw_, fh_, g = 560, 640, HOLD["nametag"]
    cov = max(fw_ / sw, fh_ / sh)                      # the factor that just covers the frame
    top = _max_up() / g                                # the picture's own pixels x 1.15 at the end of the hold
    if cov > top + 1e-6:
        raise PhotoFxSkip(f"the picture is too small for a name tag (it would be enlarged {cov * g:.2f}x, past {_max_up():.2f}x)")
    k = _clamp(243.0 / fh, cov, max(cov, top))
    left = _clamp(280.0 - (fx + fw / 2) * k, fw_ - sw * k, 0.0)      # the face's centre at (280, 280), the frame kept covered
    upper = _clamp(280.0 - (fy + fh / 2) * k, fh_ - sh * k, 0.0)
    crop = [round(-left / k, 2), round(-upper / k, 2), round(fw_ / k, 2), round(fh_ / k, 2)]
    cx, cy = 960, 420
    tag = _line(name, 960, 740, 72, ADV_DISPLAY * 46 / 72, 68.0)     # the pill: its text (46 px) + 34 px each side, 72 px high
    out = {"at": _at(pick), "scale": round(k, 4),
           "boxes": {"c": [cx - fw_ // 2, cy - fh_ // 2, fw_, fh_], "t": [tag["x"], 740, tag["w"], 72]},
           "bounds": {"c": [round(cx - fw_ / 2 * g, 1), round(cy - fh_ / 2 * g, 1), round(cx + fw_ / 2 * g + 8, 1), round(cy + fh_ / 2 * g + 8, 1)]},
           "texts": {"u": _wide_check(tag, W - 2 * MARGIN, "the name")},
           "pics": {"c": {"w": fw_, "h": fh_, "k": g, "up": _up_check(k * g, "the picture"), "pos": [50.0, 50.0], "fit": "crop",
                          "crop": crop}}}
    return out


def _lay_bignum(pick, info, info_b, text_ok):
    num, unit = _words(pick, "num", text_ok), _words(pick, "unit", text_ok)
    if not num:
        raise PhotoFxSkip("the big number has no number")
    if len(num) > 9:
        raise PhotoFxSkip("the number is too long for a big number")
    size = 300 if len(num) <= 4 else (240 if len(num) <= 6 else 190)
    out = {"at": _at(pick), "size": size, "boxes": {"z": [0, 0, W, H]}, "bounds": {}, "pics": {},
           "texts": {"t": _wide_check(_line(num, 960, 430 - size // 2, size, ADV_DISPLAY), W - 2 * MARGIN, "the number")}}
    if unit:
        out["texts"]["u"] = _wide_check(_line(unit, 960, 610 - 32, 64, ADV_DISPLAY + 0.06), W - 2 * MARGIN, "the unit")
    return out


# ------------------------------------------------------------------ the pictures a treatment shows (its own small copies)
def _load(path, need, crop=None):
    """the picture as the page shows it (EXIF turned, RGB), decoded no bigger than it is drawn: need(w, h) -> the share of its
    size the drawing uses (a JPEG is opened reduced - one small decode a treated shot, the 8 GB PC); crop = [x, y, w, h] source
    px, cut out first -> (the picture, the share still to resize by)"""
    from PIL import Image, ImageOps
    src = Image.open(path)
    try:
        w0, h0 = src.size
        turned = (src.getexif() or {}).get(274) in (5, 6, 7, 8)
        ow, oh = (h0, w0) if turned else (w0, h0)
        if ow < 1 or oh < 1:
            raise PhotoFxSkip("the picture could not be read")
        cw, ch = (max(1.0, float(crop[2])), max(1.0, float(crop[3]))) if crop else (ow, oh)
        f = min(1.0, max(1e-4, float(need(cw, ch))))
        if f < 1.0 and (src.format or "").upper() in ("JPEG", "MPO"):
            src.draft("RGB", (max(1, math.ceil(w0 * f)), max(1, math.ceil(h0 * f))))
        im = ImageOps.exif_transpose(src).convert("RGB")
    finally:
        src.close()
    r = im.width / ow                                  # (a reduced decode: the crop box and the factor follow it)
    if crop:
        x0, y0 = _clamp(int(round(crop[0] * r)), 0, im.width - 1), _clamp(int(round(crop[1] * r)), 0, im.height - 1)
        x1 = _clamp(int(round((crop[0] + crop[2]) * r)), x0 + 1, im.width)
        y1 = _clamp(int(round((crop[1] + crop[3]) * r)), y0 + 1, im.height)
        im = im.crop((x0, y0, x1, y1))
    return im, f / r


def _save(ctx, im, name, quality):
    d = os.path.join(ctx.hf, "media")
    os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, name), "JPEG", quality=quality)
    return "media/" + name


def _pic(ctx, sid, tag, path, bw, bh, k, crop=None):
    """the treatment's own copy of a picture: resized DOWN (LANCZOS, never up) so it just covers bw*k x bh*k (k = the largest
    drawn scale), saved as hf/media/phx<id><tag>.jpg quality 90 -> "media/phx<id><tag>.jpg" (never a ctx.media copy)"""
    from PIL import Image
    tw, th = max(1.0, bw * k), max(1.0, bh * k)
    im, g = _load(path, lambda w, h: max(tw / w, th / h), crop)
    if g < 1.0 - 1e-6:
        size = (max(1, min(im.width, int(math.ceil(im.width * g - 1e-6)))), max(1, min(im.height, int(math.ceil(im.height * g - 1e-6)))))
        if size != im.size:
            im = im.resize(size, getattr(Image, "Resampling", Image).LANCZOS)
    return _save(ctx, im, f"phx{sid}{tag}.jpg", 90)


def _bed(ctx, sid, path):
    """the blurred backdrop, made once as a small picture (no blur rule on the page): fitted to 480x270, GaussianBlur(10),
    brightness x0.34, colour x0.8 -> "media/phx<id>z.jpg" (quality 85), shown as a background-size:cover div"""
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    im, _g = _load(path, lambda w, h: max(480.0 / w, 270.0 / h))
    im = ImageOps.fit(im, (480, 270), getattr(Image, "Resampling", Image).LANCZOS)
    im = im.filter(ImageFilter.GaussianBlur(10))
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(0.34)).enhance(0.8)
    return _save(ctx, im, f"phx{sid}z.jpg", 85)


# ------------------------------------------------------------------ the timeline (literal numbers, 3 decimals, ids only)
def _f(v):
    s = f"{float(v):.3f}"
    return "0.000" if s == "-0.000" else s


def _vars(d):
    return "{" + ",".join(f'{k}:"{v}"' if isinstance(v, str) else f"{k}:{_f(v)}" for k, v in d.items()) + "}"


def _from_to(eid, a, b, d, ease, at):
    return f'tl.fromTo("#{eid}",{_vars(a)},{_vars({**b, "duration": d, "ease": ease})},{_f(at)});'


def _to(eid, b, d, ease, at):
    return f'tl.to("#{eid}",{_vars({**b, "duration": d, "ease": ease})},{_f(at)});'


def _colour(v, d):
    return v if isinstance(v, str) and _HEX.fullmatch(v) else d


def _luminance(hexc):
    """the relative luminance (0-1) of a # + 3 / 6 / 8 hex colour"""
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def _esc(s):
    return html.escape(str(s), quote=True)


def _px(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def _box(b):
    return f"left:{_px(b[0])}px;top:{_px(b[1])}px;width:{_px(b[2])}px;height:{_px(b[3])}px"


def _bed_div(eid, rel):
    return (f'<div id="{eid}" class="phx-bed" style="background-image:radial-gradient(ellipse at 50% 45%,transparent 35%,'
            f"rgba(0,0,0,.5) 100%),url('{rel}')\"></div>")


# ------------------------------------------------------------------ draw
def draw(ctx, t0, dur, shot, entry, root, plan):
    """draw the shot's treatment over [t0, t0 + dur] -> its type. ONE ctx.clip wrapper (id phx<id>, track 12, class "phx
    phx-<type>") and one ctx.js entry are appended, at the very end: a refusal leaves ctx as it was. Raises PhotoFxSkip (.plain)
    for the switch off, an unknown type, an unreadable picture, a missing companion file, a document picture, a layout refusal -
    and for any other error inside (the pictures it had made are removed)."""
    made = []
    try:
        return _draw(ctx, float(t0), float(dur), shot, entry, root, plan, made)
    except Exception as e:                             # noqa: BLE001 - never a stop: the plain photo with its move stays
        for p in made:
            try:
                os.remove(p)
            except OSError:
                pass
        if isinstance(e, PhotoFxSkip):
            raise
        raise PhotoFxSkip(f"the photo treatment could not be drawn ({type(e).__name__}: {str(e)[:120]})") from e


def _draw(ctx, t0, dur, shot, entry, root, plan, made):
    from studio import flags, stillmotion as SM
    if not flags.photofx():
        raise PhotoFxSkip("photo treatments are switched off (YTA_PHOTOFX=0)")
    pick = shot.get("photofx") if isinstance(shot, dict) else None
    if not isinstance(pick, dict):
        raise PhotoFxSkip("the shot has no photo treatment")
    typ = pick.get("type")
    if typ not in TYPES:
        raise PhotoFxSkip(f"unknown photo treatment {str(typ)[:40]!r}")
    sid = str(shot.get("id"))
    if not _SID.fullmatch(sid):
        raise PhotoFxSkip("the shot's id cannot name an element")
    rel = entry.get("file") if isinstance(entry, dict) else None
    if not isinstance(rel, str) or not rel or not os.path.isfile(os.path.join(root, rel)):
        raise PhotoFxSkip("the picture file is missing")
    path = os.path.join(root, rel)
    info = SM.info_for(root, rel)
    if not isinstance(info, dict):
        raise PhotoFxSkip("the picture could not be read")
    if info.get("kind") == "document":
        raise PhotoFxSkip("the picture is a document (it keeps its own move)")
    info_b = path_b = None
    if typ == "twoup":
        pair = pick.get("pair") if isinstance(pick.get("pair"), dict) else {}
        rel_b = pair.get("file")
        home = next((d for d in (root, SM._main_root(root)) if isinstance(rel_b, str) and rel_b.strip()
                     and os.path.isfile(os.path.join(d, rel_b))), None)
        if home is None:
            raise PhotoFxSkip("the two-up's second picture is missing")
        path_b = os.path.join(home, rel_b)
        info_b = SM.info_for(home, rel_b)
        if not isinstance(info_b, dict):
            raise PhotoFxSkip("the two-up's second picture could not be read")
        if info_b.get("kind") == "document":
            raise PhotoFxSkip("the two-up's second picture is a document")
    L = layout(pick, info, info_b)
    rec = plan.get("photofx") if isinstance(plan, dict) else None
    full = isinstance(rec, dict) and rec.get("profile") == "full"
    da = plan.get("da") if isinstance(plan, dict) and isinstance(plan.get("da"), dict) else {}
    pa, pb, pt = _colour(da.get("accent"), ACCENT), _colour(da.get("background"), BACK), _colour(da.get("text"), TEXT)
    e = f"phx{sid}"

    def pic(tag, p, crop=None):
        q = L["pics"][tag]
        made.append(os.path.join(ctx.hf, "media", f"{e}{tag}.jpg"))
        return _pic(ctx, sid, tag, p, q["w"], q["h"], q["k"], crop)

    def bed():
        made.append(os.path.join(ctx.hf, "media", f"{e}z.jpg"))
        return _bed(ctx, sid, path)

    def hold(eid, to, after):                          # full profile only: slow and linear, ending on the cut
        return _to(eid, to, dur - after, "none", t0 + after) if full and dur - after > 0.1 else ""

    T = L["texts"]
    if typ == "frame":
        tilt, q = L["tilt"], L["pics"]["c"]
        shadow = "0 30px 60px rgba(0,0,0,.45)" if full else "0 14px 0 rgba(0,0,0,.35)"
        inner = ('<div class="phx-grid"></div>'
                 f'<div id="{e}c" class="phx-card" style="{_box(L["boxes"]["c"])};box-shadow:{shadow}">'
                 f'<img src="{pic("c", path)}" alt="" style="object-position:{q["pos"][0]:.1f}% {q["pos"][1]:.1f}%"></div>')
        rest = {"x": 0, "y": 0, "scale": 1, "opacity": 1, "rotation": tilt}
        frm = {"left": {"x": -140, "y": 0, "scale": 1, "opacity": 0, "rotation": tilt + 2},
               "right": {"x": 140, "y": 0, "scale": 1, "opacity": 0, "rotation": tilt - 2},
               "rise": {"x": 0, "y": 70, "scale": 0.94, "opacity": 0, "rotation": tilt}}[L["enter"]]
        js = _from_to(e + "c", frm, rest, 0.5, "power3.out", t0)
        if "t" in T:
            inner += f'<div id="{e}t" class="phx-cap" style="opacity:0"><i></i><span dir="auto">{_esc(T["t"]["text"])}</span></div>'
            js += _from_to(e + "t", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0}, 0.35, "power2.out", t0 + 0.35)
        js += hold(e + "c", {"scale": HOLD["frame"]}, 0.55)
    elif typ == "print":
        tilt, sign, q = L["tilt"], L["sign"], L["pics"]["c"]
        shadow = "0 34px 70px rgba(0,0,0,.6)" if full else "0 14px 0 rgba(0,0,0,.4)"
        cap = f'<div class="phx-pcap" dir="auto">{_esc(T["t"]["text"])}</div>' if "t" in T else ""
        inner = (_bed_div(e + "z", bed())
                 + f'<div id="{e}c" class="phx-paper" style="{_box(L["boxes"]["c"])};padding-bottom:{L["foot"]}px;box-shadow:{shadow}">'
                 f'<img src="{pic("c", path)}" alt="" style="width:{q["w"]}px;height:{q["h"]}px">{cap}</div>')
        js = ""
        if full and dur > 0.1:
            js += _from_to(e + "z", {"scale": 1}, {"scale": 1.08}, dur, "none", t0)
        js += _from_to(e + "c", {"y": -120, "scale": 1, "rotation": tilt - 6 * sign, "opacity": 0},
                       {"y": 0, "scale": 1, "rotation": tilt, "opacity": 1}, 0.6, "back.out(1.4)", t0)
        js += hold(e + "c", {"scale": HOLD["print"], "rotation": tilt + PRINT_TURN * sign}, 0.65)
    elif typ == "twoup":
        shadow = "0 30px 60px rgba(0,0,0,.45)" if full else "0 14px 0 rgba(0,0,0,.35)"
        ql, qr = L["pics"]["l"], L["pics"]["r"]
        inner = ('<div class="phx-grid"></div><div class="phx-tint"></div>'
                 f'<div id="{e}g" class="phx-grp">'
                 f'<div id="{e}l" class="phx-card" style="{_box(L["boxes"]["l"])};box-shadow:{shadow}">'
                 f'<img src="{pic("l", path_b)}" alt="" style="object-position:{ql["pos"][0]:.1f}% {ql["pos"][1]:.1f}%"></div>'
                 f'<div id="{e}r" class="phx-card" style="{_box(L["boxes"]["r"])};box-shadow:{shadow};opacity:0">'
                 f'<img src="{pic("r", path)}" alt="" style="object-position:{qr["pos"][0]:.1f}% {qr["pos"][1]:.1f}%"></div>'
                 f'<div id="{e}d" class="phx-div" style="opacity:0"></div></div>')
        js = (_from_to(e + "l", {"x": -60, "opacity": 0, "rotation": -1}, {"x": 0, "opacity": 1, "rotation": -1}, 0.4, "power2.out", t0)
              + _from_to(e + "d", {"scaleY": 0, "opacity": 1}, {"scaleY": 1, "opacity": 1}, 0.4, "power2.out", t0 + 0.2)
              + _from_to(e + "r", {"x": 140, "opacity": 0, "rotation": 1}, {"x": 0, "opacity": 1, "rotation": 1}, 0.45, "power3.out", t0 + 0.35))
        if "t" in T:
            inner += (f'<div id="{e}t" class="phx-lab" dir="auto" style="left:{L["boxes"]["l"][0]}px;opacity:0">{_esc(T["t"]["text"])}</div>'
                      f'<div id="{e}u" class="phx-lab" dir="auto" style="left:{L["boxes"]["r"][0]}px;opacity:0">{_esc(T["u"]["text"])}</div>')
            js += (_from_to(e + "t", {"opacity": 0}, {"opacity": 1}, 0.3, "power2.out", t0 + 0.6)
                   + _from_to(e + "u", {"opacity": 0}, {"opacity": 1}, 0.3, "power2.out", t0 + 0.8))
        js += hold(e + "g", {"scale": HOLD["twoup"]}, 0.9)
    elif typ == "nametag":
        ink = "#0b0f16" if _luminance(pa) > 0.45 else "#fff"
        t_tag = max(t0, min(max(t0 + 0.4, t0 + L["at"] - 0.2), t0 + dur - 1.5))
        inner = (_bed_div(e + "z", bed())
                 + f'<div id="{e}c" class="phx-face" style="{_box(L["boxes"]["c"])}">'
                 f'<img src="{pic("c", path, L["pics"]["c"]["crop"])}" alt=""><b></b></div>'
                 f'<div class="phx-row" style="top:740px;height:72px"><div id="{e}t" class="phx-tag" style="opacity:0">'
                 f'<span id="{e}u" dir="auto" style="opacity:0;color:{ink}">{_esc(T["u"]["text"])}</span></div></div>')
        js = (_from_to(e + "c", {"scale": 0.9, "opacity": 0}, {"scale": 1, "opacity": 1}, 0.45, "back.out(1.5)", t0)
              + _from_to(e + "t", {"scaleX": 0, "opacity": 1}, {"scaleX": 1, "opacity": 1}, 0.3, "power3.out", t_tag)
              + _from_to(e + "u", {"opacity": 0}, {"opacity": 1}, 0.2, "power2.out", t_tag + 0.2)
              + hold(e + "c", {"scale": HOLD["nametag"]}, 0.5))
    else:                                              # bignum: the one see-through treatment - the base photo moves on under it
        size = L["size"]
        t_num = max(t0 + 0.15, min(max(t0 + 0.25, t0 + L["at"] - 0.25), t0 + dur - 1.6))
        inner = (f'<div id="{e}z" class="phx-scrim" style="opacity:0"></div>'
                 f'<div class="phx-row" style="top:{430 - size // 2}px;height:{size}px">'
                 f'<div id="{e}t" class="phx-num" dir="auto" style="font-size:{size}px;opacity:0">{_esc(T["t"]["text"])}</div></div>')
        js = (_from_to(e + "z", {"opacity": 0}, {"opacity": 1}, 0.3, "power2.out", t_num - 0.15)
              + _from_to(e + "t", {"scale": 1.25, "opacity": 0}, {"scale": 1, "opacity": 1}, 0.35, "expo.out", t_num))
        if "u" in T:
            inner += (f'<div class="phx-row" style="top:578px;height:64px">'
                      f'<div id="{e}u" class="phx-unit" dir="auto" style="opacity:0">{_esc(T["u"]["text"])}</div></div>')
            js += _from_to(e + "u", {"opacity": 0, "y": 12}, {"opacity": 1, "y": 0}, 0.25, "power2.out", t_num + 0.2)
    ctx.clip(inner, t0, dur, 12, cls=f"phx phx-{typ}", style=f"--pa:{pa};--pb:{pb};--pt:{pt}", eid=e)
    ctx.js.append(js)
    return typ
