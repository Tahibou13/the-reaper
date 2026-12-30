# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""The Style catalog request's options and checks - ONE builder for HOME's Send (POST /api/upload, app/server.py) and the chat
(python -m app.status new - chat first, handoffs/2026-11-23-chat-first.md lane B): the same fields give the same options, the same
refusals in the same words. The fields come through get(name) -> str | None: Flask's request.form.get, or the console's own dict.
Never imports app.server (its import loads every request and registers every page)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import re


class Refused(ValueError):
    """a request the form refuses: .msg = the page's JSON error (the console's exit line), .status = its HTTP code"""

    def __init__(self, msg, status=400):
        super().__init__(msg)
        self.msg, self.status = msg, status


def _g(get, name, default=None):
    """Flask's form.get(name, default): the default only when the field is not sent at all"""
    v = get(name)
    return default if v is None else v


def rules(get):
    """the member's "Your rules" box (every request form): options.rules; they beat the style defaults (CLAUDE.md "Member rules")"""
    return (get("rules") or "").replace("\r\n", "\n").strip()[:3000]


def sfx(get):
    """the "Sound effects" choice on every request form -> options.sfx: False only for "Without sound effects" (sfx=off); a page from
    before the choice sends no field = True (today's sound pass, the AI sound-design agent)"""
    from studio.sounddesign import sfx_value
    v = sfx_value(get("sfx"))
    return True if v is None else v


def effort(get):
    """the "Effort" choice on the Style catalog and Video Reaper forms -> options.effort: "full" | "fast" (studio.effort.value: junk =
    full). A form without the box (another desk, a page from before the choice) - or HOME's video box never clicked (Full shown,
    nothing chosen: app/static/effortpick.js) - sends no field -> None: nothing saved - a video's effort is then decided by itself
    (studio/brain.py, never asked; the EFFORT block says which), a reap's is asked once"""
    v = get("effort")
    if v is None or not str(v).strip():
        return None
    from studio.effort import value
    return value(v)


def ai_broll(get):
    """"AI images in some B-roll (beta)" on the Style catalog form -> options.ai_broll: 0 | "few" | "some" (no field = off)"""
    from studio.aibroll import level_of
    return level_of(get("ai_broll"))


def links(get, name):
    """the http(s) links in a text field - at most 20, each once ("link: https://x.com/a," -> no comma)"""
    urls = [u.rstrip(").,;:!?'\"]>") for u in re.findall(r"https?://\S+", get(name) or "")]
    return list(dict.fromkeys(u for u in urls if len(u) > 10))[:20]


def niche_refs(get, st):
    """the Style catalog's "Make it match your niche" box -> up to 3 YouTube links (videos or a channel) of the member's niche, only
    for a catalog style (a member's own reaped style already IS their niche); app.status show then prints NICHE MATCH and
    python -m app.reaper from-style <slug> tunes the catalog style to them before the edit"""
    if not st or st.get("user"):
        return []
    from studio.reapchannel import ref_check                 # a YouTube channel / @handle / video link (the Video Reaper's rule)
    return [r for r in (ref_check(u)[0] for u in links(get, "niche_refs")) if r][:3]


def my_channel(get):
    """(RI 3f, BETA - no direction needed, the owner 2026-11-25) the member's OWN channel instead of niche words: HOME's "Or your
    channel link", the Reaper Intelligence tab's "Let the Reaper build my style", python -m app.status new --my-channel. NEVER a
    reference - the Reaper studies its competitors, never its videos. -> its full YouTube link (a bare @handle / channel id made
    whole, as HOME's ytLink does) or None (nothing given); anything else raises Refused in the Video Reaper's words
    (studio.reapchannel.ref_check)"""
    v = " ".join(str(get("my_channel") or "").split())[:300].rstrip(").,;:!?'\"]> ")
    if not v:
        return None
    if re.fullmatch(r"@[\w.\-]{2,100}", v):                  # a bare @handle / channel id -> its full link
        v = "https://www.youtube.com/" + v
    elif re.fullmatch(r"UC[A-Za-z0-9_-]{22}", v):
        v = "https://www.youtube.com/channel/" + v
    elif re.search(r"[\s\"'`$\\]", v):                       # (no space, quote, ` or $ in a link: the console's lines quote it)
        v = ""                                               #  -> ref_check's own words below
    from studio.reapchannel import ref_check
    ok, msg = ref_check(v)
    if msg:
        raise Refused(msg)
    return ok


def footage_licence(get):
    """the footage licence THIS request asks for (the chat's --footage cc | any, the page's Footage box) -> "cc" | "any" | None
    (options.license, read by studio.footage.licence; no value = the member's saved choice decides - 2026-11-30, the owner: "the
    user should have the option about the Creative Commons")"""
    v = str(get("license") or "").strip().lower()
    return v if v in ("cc", "any") else None


def footage_match(get):
    """the request's own matching choice (--match exact | fast, the page's Footage box) -> "exact" | "fast" | None (options.match,
    read by studio.footage.matching; no value = the member's saved choice)"""
    v = str(get("match") or "").strip().lower()
    return v if v in ("exact", "fast") else None


def _channel_voice(channel):
    """no voice picked: the channel's own default (only "Tout sur GTA" -> AI33 Adrian Laurent), else "" (unchanged)"""
    from studio import voices as V
    return V.channel_voice(channel) or ""


def voice_check(v):
    """the voice a script request is read with: one of My voices (clone:), a Fish Audio voice (fish:), a free edge-tts voice, or a
    Voicebox profile while Voicebox runs -> None, or raises Refused with the page's own words"""
    from studio import voices as V
    if v in ("", "__add__", "auto", "own"):                  # nothing real picked (e.g. the "+ Add my voice..." entry)
        raise Refused("Pick a voice for the script (one of My voices, a free voice or a Voicebox voice)")
    if v.startswith("clone:"):                               # the member's own cloned voice (My voices)
        try:
            V.get(v)
        except V.VoiceError as e:
            raise Refused(str(e))
    elif v.startswith("ai33:"):                              # AI33 (studio/voice_ai33.py): needs AI33_KEY, never a whispery voice
        from studio import voice_ai33 as AI33
        bad = AI33.problem(v)
        if bad:
            raise Refused(bad)
    elif v.startswith("fish:"):                              # Fish Audio: a voice of the member's own Fish account (studio/voice_fish.py)
        from studio import voice_fish as FISH
        bad = FISH.problem(v)
        if bad:
            raise Refused(bad)
    elif not V.EDGE_RE.match(v):                             # free neural voices need nothing
        from app import jobs
        if jobs.voicebox_profiles() is None:
            raise Refused("Voicebox is not running. Open the Voicebox app, pick one of My voices / a free voice, or upload an audio "
                          "file instead.")


def catalog(get):
    """the HOME form's fields -> {"opts", "title", "script"} ("script" "" = an audio request: its file comes separately - "No audio
    file" is the caller's), or raises Refused. The checks and the words POST /api/upload always had (moved here 2026-11-23).
    opts.my_channel (my_channel(): the member's own channel, 2026-11-25) only with no style while studio.flags.reaper_style() is
    on - never with a style or the switch off; a niche link equal to it (studio.chananalyze.link_key) is dropped."""
    from studio import styles as S
    style = get("style") or None
    if isinstance(style, str) and style.strip().lower() in ("null", "undefined", "none"):
        style = None                                         # (RI 3f review: a page that sent no style as a word)
    st = S.get(style) if style else None
    if style and not st:
        raise Refused("Unknown style")
    opts = {"accent": _g(get, "accent", "#F5A524"), "captions": get("captions") == "on",
            "auto_approve": get("auto") == "on", "style": style, "style_name": st["name"] if st else None,
            "format": _g(get, "format", "long"), "channel": _g(get, "channel", "").strip()[:40],
            "voice": _g(get, "voice", "") or _channel_voice(_g(get, "channel", "")), "rules": rules(get), "sfx": sfx(get), "ai_broll": ai_broll(get)}
    eff = effort(get)
    if eff:                                                  # "Full effort (recommended)" / "Faster" (no field: no choice - the brain decides)
        opts["effort"] = eff
    refs = niche_refs(get, st)
    if not refs and not style:                               # (RI 3f, BETA: no style - the Reaper builds it from these links too)
        from studio import flags as FL
        if FL.reaper_style():
            from studio.reapchannel import ref_check
            refs = [r for r in (ref_check(u)[0] for u in links(get, "niche_refs")) if r][:3]
    if refs:                                                 # "Make it match your niche": Claude tunes the catalog style to these first
        opts["niche_refs"] = refs
    niche = " ".join(str(get("niche") or "").split())[:80]
    if niche:                                                # "Your niche" (Smart finder): its videos count toward "X/10 in this niche"
        opts["niche"] = niche
    if not style:                                            # (RI 3f, BETA) NO style: the Reaper builds it - the default answer
        from studio import flags as FL                       #  (while it is on; off: today's request, no "compose")
        if FL.reaper_style():
            opts["compose"] = True
            mine = my_channel(get)                           # (no direction needed, 2026-11-25) the member's OWN channel instead
            if mine:                                         #  of niche words: its competitors are studied, never its videos -
                opts["my_channel"] = mine                    #  never kept with a style or while the switch is off
            if mine and opts.get("niche_refs"):              # (a channel to learn from that IS their own channel: dropped)
                from studio.chananalyze import link_key
                mk = link_key(mine)
                opts["niche_refs"] = [u for u in opts["niche_refs"] if link_key(u) != mk]
                if not opts["niche_refs"]:
                    opts.pop("niche_refs")
    if get("compose") == "on" and niche and st and not st.get("user"):   # (RI 2b, BETA) "Let the Reaper build the style from your
        from studio import flags as FL, commentary as CM     #  niche": the tick IS the member's answer to the niche check - only for a
        from studio import smartlib as SL                    #  (and niche words its key can hold: a niche in another script has none)
        if FL.reaper_style() and style not in CM.STYLES and SL._norm(niche):   #  catalog style with a niche named, while the feature is on - never a
            opts["compose"] = True                           #  commentary style (built on the real work: the composer refuses it)
    if get("image_first") == "on" and S.image_first_ok(style):
        opts["image_first"] = True                           # the image-first tick (an image-first style only: caprae first)
    lic = footage_licence(get)
    if lic:                                                  # this request's own footage licence (--footage cc | any)
        opts["license"] = lic
    mt = footage_match(get)
    if mt:                                                   # ...and its own matching (--match exact | fast)
        opts["match"] = mt
    title = _g(get, "title", "").strip()
    script = _g(get, "script", "").strip()
    if script:
        voice_check(opts["voice"])
    return {"opts": opts, "title": title, "script": script}
