# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""A style's own editing grammar: the STYLE "plan" keys a reaped theme.py (or any style) sets so the video follows the reference
instead of the renderer's own defaults (2026-11-14, two members' reaps of a GTA 6 channel: every footage clip got the renderer's push /
punch-ins the channel never uses, every cut a fade where it cuts hard, its titles came in on the cut instead of on their word, and
the style had no say over its UI sounds). plan_gemini copies a STYLE's "plan" keys into plan.json and render parts keep them. A key
that is absent = the renderer's own behaviour, byte for byte; a wrong value = a WARNING line and that default, never a broken page.

  "footage_motion"  the camera on every footage CLIP (video; stills keep their own moves - studio/stillmotion.py):
        absent / "default"  the renderer's own: a push 1.04 -> 1.14 and a punched-in 1.28 -> 1.40, alternating every ~3.4 s
        "none"              no move at all - the clip as filmed (a My-gameplay HUD shot too)
        "push"              one steady push-in 1.04 -> 1.14 over the whole shot, never a punch-in
        "push:<% a second>" a slow creep from 1.0 at the measured rate ("push:1.8" = +1.8 % a second; 0.1-10, at most x1.5)
        "punch"             held framings with a hard punch-in every ~3.4 s (1.04 / 1.28), no push inside
        (2026-11-16) an official GTA 6 pack clip never goes past 1.06 whatever the key says: one push 1.00 -> 1.06 ("none" = no move,
        a creep stops at 1.06 - pack_segments), its stills the same push; a pack HUD moment the 1.2 % drift
  "cut_mix"         how every cut comes in, instead of the renderer's own (its fade / push / zoom-through / whip cycle, or a cuts_only
                    plan's hard cuts): "cuts" | "dissolves" | a measured mix {"cut": 0.7, "dissolve": 0.3} = that share of the video's
                    cuts dissolve, spread evenly over the WHOLE video (render parts follow it); "on": "graphics" = the dissolves go to
                    the cuts into / out of a template shot first (footage runs cut hard, the stage builds dissolve). A shot's own
                    "transition" (whip, smash, wipe, fade, cut) still wins; "transition": "cut" is a hard cut in every plan.
  "dissolve_len"    a dissolve's length in s (0.05-2; default 0.42 = the renderer's fade); a longer one starts its clip that early
  "lands"           when a template comes on: {"<template name, or a part of it>": "word" | "cut" | <s after the cut>, "*": ...}, or one
                    value for every template. "word" = on the word it shows - also a title / chapter / stage the renderer puts on the
                    cut by its name (studio/tplsync.py ON_CUT); "cut" = on the cut (a number too); 0.4 = 0.4 s after the cut. A shot's
                    own "at_word" / "on_cut" still win; a shot with no footage of its own: on the cut (the template IS its picture).
  "sfx_map"         the UI sound of each template's entrance: {"<template name, or a part of it>": "pop" | "click" | "hit" | "whoosh" |
                    "ding" | <any library/sfx family> | "none", "*": ..., "cut": ..., "dissolve": ...} - "none" = silent on purpose,
                    "hit" = impact, "cut" / "dissolve" = the sound on those transitions (the keys "cut" / "dissolve" name only them).
                    The engine's own sounds follow it; the sound pass's brief marks each moment ("the style's sound: click"), its
                    automatic draft places that sound and the gap filler leaves a "none" moment silent.
  "captions_on_cards"  True = the subtitles stay on over a shot whose TEMPLATE is its picture (no footage of its own - an
                    all-graphics style whose reference keeps them on every shot), drawn above the graphics; absent / False = the
                    renderer's own: none there. A text card (it shows its own words) keeps none either way, and a template's own
                    caps_off (it IS the words while it is big) still clears them (2026-11-25, bug mwu5odu3).
A name: a template's full name ("<id>_title") wins, else the longest key inside its name ("title" = every template whose name holds
"title"), else "*". Read by: studio/hf_build.py (the page), studio/tplsync.py (lands), studio/sounddesign.py (sfx_map, lands, the cuts
in the brief), studio/premiere.py (the camera + the transitions: Premiere, CapCut, Fast export), studio/renderdoctor.py (a clip's
lead), studio/fastexport.py (its estimate), app/reaper.py (the preview IS a real build); captions_on_cards: studio/hf_build.py (the
captions - the preview builds with none). Check: python tools/style_keys_selftest.py"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, math, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX_DIR = os.path.join(ROOT, "library", "sfx")
T = 0.42                    # hf_build.T: the renderer's own transition; a clip starts this long before its cut
SEG = 3.4                   # hf_build.motion_js: a jump cut every ~3.4 s inside one clip
KEYS = ("footage_motion", "cut_mix", "dissolve_len", "lands", "sfx_map", "captions_on_cards")
MISSING = object()          # lands_for / sound_for: the style says nothing about it (the renderer's own)
ALIAS = {"hit": "impact", "slam": "impact", "boom": "impact", "tick": "click", "swish": "swoosh", "type": "typing", "money": "cash"}
SILENT = ("none", "off", "silent", "mute", "no", "nothing", "")
TRANSITION_KEYS = ("cut", "dissolve")
_SAID = set()
_FAMS = {}


def _warn(msg, log=print):
    """a WARNING once per process (hf_build asks for every template)"""
    if msg not in _SAID:
        _SAID.add(msg)
        if log:
            log(msg)


# ------------------------------------------------------------------ footage_motion
def footage_motion(plan, log=print):
    """the plan's "footage_motion" -> None (the renderer's own) | "none" | "push" | "push:<% a second>" | "punch" """
    v = (plan or {}).get("footage_motion")
    if v is None:
        return None
    s = v.strip().lower() if isinstance(v, str) else None
    if s in ("default", "jumpcut", "jump cut", "renderer"):
        return None
    if s in ("none", "hold", "still", "static", "off"):
        return "none"
    if s in ("push", "punch"):
        return s
    m = re.fullmatch(r"(?:push|creep)\s*[:=]?\s*(\d+(?:\.\d+)?)\s*%?(?:\s*(?:/|a|per)\s*s(?:ec(?:ond)?)?)?", s or "")
    if m and 0.1 <= float(m.group(1)) <= 10:
        return f"push:{float(m.group(1)):g}"
    _warn(f'[style] WARNING plan "footage_motion" {v!r} is not none / push / push:<% a second, 0.1-10> / punch: the renderer\'s own '
          f"push + punch-ins", log)
    return None


def video_segments(fm, start, dur):
    """[(t, length, scale from, scale to)]: a footage clip's scale over its shot (hf_build.motion_js and premiere._lf_cam play the same
    numbers) - fm from footage_motion(); None = the renderer's own jump-cut rhythm, "none" = []"""
    if fm == "none":
        return []
    if fm == "push":
        return [(start, dur, 1.04, 1.14)]
    if fm and fm.startswith("push:"):
        return [(start, dur, 1.0, round(min(1.0 + float(fm[5:]) / 100 * dur, 1.5), 4))]
    n = max(1, round(dur / SEG))
    seg = dur / n
    if fm == "punch":
        return [(start + i * seg, seg, *(((1.04, 1.04) if i % 2 == 0 else (1.28, 1.28)))) for i in range(n)]
    return [(start + i * seg, seg, *(((1.04, 1.14) if i % 2 == 0 else (1.28, 1.40)))) for i in range(n)]


PACK_MAX = 1.06             # (2026-11-16, bug mwjmxkk5) an official GTA 6 pack shot's one push ends here: its whole picture stays on screen


def pack_segments(fm, start, dur):
    """[(t, length, scale from, scale to)] of an official GTA 6 pack shot (studio.gtakit.pack_moment, clip or still): ONE slow push
    1.00 -> 1.06 over the whole shot, never the jump-cut punch-ins (Trailer 2's bench press lost both women and the weight plates to
    the 1.40 punch-in - bug mwjmxkk5): fm "none" = [] (no move on its clip), "push:<r>" its creep stopped at 1.06, anything else
    (None, "push", "punch") the pack push - hf_build.motion_js and premiere._lf_cam play the same numbers"""
    if fm == "none":
        return []
    if fm and fm.startswith("push:"):
        return [(start, dur, 1.0, round(min(1.0 + float(fm[5:]) / 100 * dur, PACK_MAX), 4))]
    return [(start, dur, 1.0, PACK_MAX)]


# ------------------------------------------------------------------ cut_mix + dissolve_len
def captions_on_cards(plan, log=print):
    """the plan's "captions_on_cards" -> True (the subtitles stay over a shot its template is the picture of, above the graphics) |
    False (the renderer's own: none on a shot with no footage of its own) - 2026-11-25, bug mwu5odu3"""
    v = (plan or {}).get("captions_on_cards")
    if v is None or v is False:
        return False
    if v is True or (isinstance(v, str) and v.strip().lower() in ("true", "on", "yes", "1")) or (type(v) is int and v == 1):
        return True
    if (isinstance(v, str) and v.strip().lower() in ("false", "off", "no", "0", "")) or (type(v) is int and v == 0):
        return False
    _warn(f'[style] WARNING plan "captions_on_cards" {v!r} is not true / false: the renderer\'s own (no subtitles over a graphic '
          f"shot)", log)
    return False


def dissolve_len(plan, log=print):
    """the plan's "dissolve_len" in s (0.05-2), else the renderer's 0.42"""
    v = (plan or {}).get("dissolve_len")
    if v is None:
        return T
    try:
        f = float(str(v).strip().rstrip("s").strip()) if not isinstance(v, bool) else None
    except ValueError:
        f = None
    if f is not None and 0.05 <= f <= 2.0:
        return f
    _warn(f'[style] WARNING plan "dissolve_len" {v!r} is not a length from 0.05 to 2 s: {T} s', log)
    return T


def mix(plan, log=print):
    """the plan's "cut_mix" -> (share of dissolves 0-1, "even" | "graphics"); None = absent (or wrong: a WARNING)"""
    v = (plan or {}).get("cut_mix")
    if v is None:
        return None
    if isinstance(v, str):
        s = v.strip().lower()
        if s in ("cuts", "cut", "hard cuts", "hard"):
            return 0.0, "even"
        if s in ("dissolves", "dissolve", "fades", "fade", "crossfades"):
            return 1.0, "even"
    elif isinstance(v, dict):
        try:
            c = float(v.get("cut", v.get("cuts", 0)) or 0)
            d = float(v.get("dissolve", v.get("dissolves", 0)) or 0)
        except (TypeError, ValueError):
            c = d = -1.0
        on = str(v.get("on") or "even").strip().lower()
        if c >= 0 and d >= 0 and c + d > 0 and on in ("even", "graphics"):
            return d / (c + d), on
    _warn(f'[style] WARNING plan "cut_mix" {v!r} is not "cuts" / "dissolves" / {{"cut": 0.7, "dissolve": 0.3[, "on": "graphics"]}}: '
          f"the renderer's own transitions", log)
    return None


def _spread(items, k):
    """k of the items, spread evenly (the first one after 1 / (2k) of the way, ...)"""
    n = len(items)
    if k <= 0:
        return set()
    if k >= n:
        return set(items)
    return {items[j] for j in range(n) if math.floor((j + 1) * k / n + 0.5) > math.floor(j * k / n + 0.5)}


def _gfx(s):
    return bool((s or {}).get("template"))


def cut_grammar(plan, shots=None, log=print):
    """the style's decision for every cut of the WHOLE video: {shot id: ("cut", 0.0) | ("dissolve", length)} for each shot (not the
    first) without a "transition" of its own; None = the plan has no "cut_mix" (the renderer's own). shots = the whole video's
    (main_shots() for a render part), in order - a part never decides on its own: the same dissolves wherever it is cut"""
    m = mix(plan, log)
    if m is None:
        return None
    share, on = m
    ln = dissolve_len(plan, log)
    ss = list(shots if shots is not None else (plan or {}).get("shots") or [])
    cands = [i for i in range(1, len(ss)) if not ss[i].get("transition")]
    k = int(math.floor(share * len(cands) + 0.5))
    if on == "graphics":
        g = [i for i in cands if _gfx(ss[i]) or _gfx(ss[i - 1])]
        rest = [i for i in cands if i not in set(g)]
        pick = _spread(g, k) if k <= len(g) else set(g) | _spread(rest, k - len(g))
    else:
        pick = _spread(cands, k)
    return {ss[i].get("id", i): (("dissolve", ln) if i in pick else ("cut", 0.0)) for i in cands}


def main_shots(root, shots):
    """the WHOLE video's shots for a build: a render part (projects/<slug>_pN) reads its main project's plan.json; else its own"""
    r = str(root or "").rstrip("/\\")
    if re.search(r"_p\d+$", r):
        try:
            mp = json.load(open(os.path.join(re.sub(r"_p\d+$", "", r), "plan.json"), encoding="utf-8"))
            if isinstance(mp, dict) and isinstance(mp.get("shots"), list) and mp["shots"]:
                return mp["shots"]
        except (OSError, ValueError):
            pass
    return shots


def entry(plan, grammar, shot, k):
    """how shot k (its index in its own build: 0 = the first, no transition) comes in -> (hard, length): a hard cut (True, 0.0), or a
    transition of `length` s up to the cut (the renderer's own 0.42 s fade / push / zoom-through / whip / wipe, the style's
    dissolve). hf_build, premiere / CapCut, the render doctor and the Fast export estimate read the same answer"""
    if not k:
        return True, 0.0
    own = (shot or {}).get("transition")
    g = (grammar or {}).get((shot or {}).get("id")) if not own else None
    if g:
        return (False, float(g[1])) if g[0] == "dissolve" else (True, 0.0)
    if own == "cut" or (plan or {}).get("cuts_only"):
        return True, 0.0
    return False, T


def lead(plan, grammar, shot, k):
    """how long before its cut shot k's clip starts (hf_build's clip start = cut - lead): the renderer's 0.42 s, a style's longer
    dissolve; 0 for a build's first shot"""
    if not k:
        return 0.0
    return max(T, entry(plan, grammar, shot, k)[1])


# ------------------------------------------------------------------ lands + sfx_map: one value per template name
def _pick(table, name, skip=()):
    """table's value for a template name: its full name, else the longest key inside the name, else "*" -> MISSING"""
    if not isinstance(table, dict):
        return MISSING
    n = str(name or "").strip().lower()
    keys = [k for k in table if isinstance(k, str) and k.strip() and k.strip().lower() not in skip]
    for k in keys:
        if k.strip().lower() == n:
            return table[k]
    inside = [k for k in keys if k.strip().lower() not in ("*", "default") and k.strip().lower() in n]
    if inside:
        return table[max(inside, key=lambda k: len(k.strip()))]
    for k in keys:
        if k.strip().lower() in ("*", "default"):
            return table[k]
    return MISSING


def lands_for(lands, name, log=print):
    """the plan's "lands" for one template -> "word" | "cut" | seconds after the cut | MISSING (the renderer's own timing)"""
    if lands is None:
        return MISSING
    v = _pick(lands, name) if isinstance(lands, dict) else lands
    if v is MISSING:
        return MISSING
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        f = float(v)
    else:
        s = str(v).strip().lower().replace("_", " ") if isinstance(v, str) else None
        if s in ("word", "on word", "on its word", "on the word"):
            return "word"
        if s in ("cut", "on cut", "on the cut"):
            return "cut"
        try:
            f = float((s or "x").rstrip("s").strip())
        except ValueError:
            f = None
    if f is not None and 0 <= f <= 5:
        return "cut" if f == 0 else round(f, 3)
    _warn(f'[style] WARNING plan "lands" {v!r} (for {name}) is not "word" / "cut" / seconds after the cut (0-5): its usual timing', log)
    return MISSING


def families():
    """the sound families of library/sfx (a file's first word: click-cc0-soft-01.wav = click) + its INDEX.json categories"""
    if "set" not in _FAMS:
        out = set()
        try:
            for f in os.listdir(SFX_DIR):
                if "-" in f and f.lower().endswith((".wav", ".mp3", ".ogg", ".flac", ".m4a")):
                    out.add(f.split("-")[0].lower())
            out |= {k.lower() for k in (json.load(open(os.path.join(SFX_DIR, "INDEX.json"), encoding="utf-8")) or {})}
        except (OSError, ValueError, AttributeError):
            pass
        _FAMS["set"] = out
    return _FAMS["set"]


def sound_for(plan, name, transition=False, log=print):
    """the plan's "sfx_map" for a template (or, transition=True, for "cut" / "dissolve") -> a library sound family | None (silent on
    purpose) | MISSING (the usual sound)"""
    m = (plan or {}).get("sfx_map")
    if m is None or name is None:
        return MISSING
    if not isinstance(m, dict):
        _warn(f'[style] WARNING plan "sfx_map" must be {{"<template name or a part of it>": "<sound>", ...}}, not {m!r}: the usual sounds', log)
        return MISSING
    if transition:
        v = next((m[k] for k in m if isinstance(k, str) and k.strip().lower() == str(name).lower()), MISSING)
    else:
        v = _pick(m, name, skip=TRANSITION_KEYS)
    if v is MISSING:
        return MISSING
    if v is None or v is False:
        return None
    s = str(v).strip().lower()
    if s in SILENT:
        return None
    s = ALIAS.get(s, s)
    fams = families()
    if fams and s not in fams:
        _warn(f'[style] WARNING plan "sfx_map": {v!r} (for {name}) is no sound family of library/sfx ({", ".join(sorted(fams))}): the '
              f"usual sound there", log)
        return MISSING
    return s


def describe(plan):
    """one short line per style key the plan sets (the preview, the sound brief) - [] = none"""
    p, out = plan or {}, []
    if p.get("footage_motion") is not None:
        out.append(f"footage_motion {p['footage_motion']!r}")
    if p.get("cut_mix") is not None:
        out.append(f"cut_mix {json.dumps(p['cut_mix'])}" + (f", dissolve_len {p.get('dissolve_len')} s" if p.get("dissolve_len") is not None else ""))
    if p.get("lands") is not None:
        out.append(f"lands {json.dumps(p['lands'])}")
    if p.get("sfx_map") is not None:
        out.append(f"sfx_map {json.dumps(p['sfx_map'])}")
    if p.get("captions_on_cards") is not None:
        out.append(f"captions_on_cards {p['captions_on_cards']!r}")
    return out
