# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Feature flags for updates that are built but not released yet.

V35 (stickman, V3.5): the stickman engine (studio/stickman) is finished for 9:16 shorts and 16:9 long-form, but members do not see it
until the release: no Shorts Studio card, no Style catalog "Stickman" styles, Script Reaper refuses format=stickman. Turn it on for
tests on this PC only with the environment variable YTA_V35=1 (set it before starting the studio: `$env:YTA_V35 = "1"` in PowerShell,
`export YTA_V35=1` on a Mac), or flip V35_DEFAULT below at release time.

DOC3D (3D Doc Studio, BETA 2026-10-25): the page's "3D Doc Studio" tab (3D documentaries in a built-in or reaped look + "Clone a 3D
channel's style"). On by default with a BETA badge; YTA_DOC3D=0 hides the tab and makes /api/doc3d* refuse (old requests still load).

ASSISTANT (the "AI assistant" tab, BETA, built 2026-11-20 - ON for every member since the owner's release, 2026-11-25): one place for
everything the member's Claude does for the channel (Your channel: the numbers summed up, what Claude proposes, the lessons of every
upload, the extra YouTube Studio tables; Autopilot; Posting: the switch, the upload queue, each ready video's thumbnail - ChatGPT first -
and its Post on YouTube box). It has no tab button: the AI assistant card of the Reaper Intelligence tab opens it (/assistant#<step>).
YTA_ASSISTANT=0 turns it off on one PC: /assistant and /api/assistant* answer 404, no lesson is written, Claude's own pick (autopilot
idea) is refused, no AI assistant card on Reaper Intelligence, and the Thumbnail area puts Arena first again. YTA_ASSISTANT=1 forces
it on (`$env:YTA_ASSISTANT = "1"` in PowerShell before starting the studio).

LINK ("Link your channel", BETA, built 2026-11-20 - ON for every member since the owner's release, 2026-11-25): the first card on HOME.
YTA_LINK=0 turns it off on one PC (no card: GET /api/link answers 404, so app/static/linkchannel.js keeps it hidden; every /api/link*
route answers 404; `python -m studio.aplink` says it is not on); with LINK_DEFAULT False the AI assistant (assistant()) brings it too.

TASTE (Reaper Intelligence Phase 1, "Say it once", BETA since 2026-11-23): the member's lasting edit preferences in their own words
(studio/taste.py, library/taste/taste.json) go into every later long video's plan prompts (Gemini, the planner and graphics agents)
and its sound brief; `app.status show` prints them, `done` says what was applied. On by default, the 3D Doc Studio pattern;
YTA_TASTE=0 turns it off on one PC (no taste file read or written; the taste adds nothing to any prompt - 1a's rules block for
Gemini and 1b's rate line are fixes and stay); TASTE_DEFAULT = False turns it off for everyone.

REAPER_STYLE ("the Reaper builds the style from your niche", Reaper Intelligence phase 2, BETA - built 2026-11-23 dark, like LINK): the
niche study (studio/nichestudy.py: how 3 of the niche's best videos are edited, measured once per niche) and the composer that builds
the style from it + the member's script. While off a member sees and gets nothing of it: no NICHE STUDY line in `app.status show`,
`python -m studio.nichestudy run` refuses, nothing is downloaded or written. YTA_REAPER_STYLE=1 turns it on for tests on this PC;
unlike LINK its release needs no owner step - the main PC's release commit flips REAPER_STYLE_DEFAULT once the composer's samples are
checked (a verified build of the feature the owner asked for); after that YTA_REAPER_STYLE=0 turns it off on one PC.

REVERSE (the niche blueprint, "reverse-engineer my niche" - Builder 3, built 2026-11-22, its real runs 11-23): ON for every member
since 2026-11-27 (the owner: "push everything that is done and switch it on"). YTA_REVERSE=0 turns it off on one PC
(`python -m studio.nichereverse ...` then says it is not on, and every /api/niche/blueprint route answers 404).
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os

V35_DEFAULT = True                      # released 2026-10-23: every member sees Stickman Studio (YTA_V35=0 hides it)


def v35():
    """stickman (V3.5) visible: YTA_V35=1 / true / on in the environment, or V35_DEFAULT"""
    v = os.environ.get("YTA_V35")
    if v is None:
        return V35_DEFAULT
    return v.strip().lower() in ("1", "true", "on", "yes")


DOC3D_DEFAULT = True                    # BETA since 2026-10-25: every member sees 3D Doc Studio (YTA_DOC3D=0 hides it)


def doc3d():
    """3D Doc Studio (BETA) visible: YTA_DOC3D=1 / true / on in the environment, or DOC3D_DEFAULT"""
    v = os.environ.get("YTA_DOC3D")
    if v is None:
        return DOC3D_DEFAULT
    return v.strip().lower() in ("1", "true", "on", "yes")


TASTE_DEFAULT = True                    # BETA since 2026-11-23: every member's taste is remembered (YTA_TASTE=0 turns it off)


def taste():
    """the member's remembered edit taste (BETA, studio/taste.py) on: YTA_TASTE=1 / true / on in the environment, or TASTE_DEFAULT"""
    v = os.environ.get("YTA_TASTE")
    if v is None:
        return TASTE_DEFAULT
    return v.strip().lower() in ("1", "true", "on", "yes")


SCENEMEM_DEFAULT = True                 # (RI3 M1, the owner's decision 1: on for everyone, with an off switch) the local scene memory


def scenemem():
    """the local scene memory (RI3 M1, studio/scenemem.py) on: YTA_SCENEMEM=1 / true / on in the environment (0 / false / off: off),
    else SCENEMEM_DEFAULT - the member's own switch is `python -m studio.scenemem off` (scenemem.on() reads both)"""
    v = os.environ.get("YTA_SCENEMEM")
    if v is None:
        return SCENEMEM_DEFAULT
    return v.strip().lower() in ("1", "true", "on", "yes")


ASSISTANT_DEFAULT = True                # released 2026-11-25 (the owner): every member has the AI assistant, opened from Reaper Intelligence; YTA_ASSISTANT=0 turns it off on one PC


def assistant():
    """the AI assistant tab visible (+ its routes and the lessons): YTA_ASSISTANT=1 / true / on in the environment, or ASSISTANT_DEFAULT"""
    v = os.environ.get("YTA_ASSISTANT")
    if v is None:
        return ASSISTANT_DEFAULT
    return v.strip().lower() in ("1", "true", "on", "yes")


SWAP_DEFAULT = True                     # Autopilot's title / thumbnail swap test (BETA): released 2026-11-27 (the owner: "push everything
#                                         that is done and switch it on") - still the member's own setting, OFF until they turn it on, and
#                                         even on Claude asks for each video before a published one changes (the release review C14);
#                                         YTA_SWAP=0 turns it off on one PC


def swap():
    """the swap test may run (the member's own setting decides then): YTA_SWAP=1 / true / on in the environment, else SWAP_DEFAULT"""
    v = os.environ.get("YTA_SWAP")
    if v is not None:
        return v.strip().lower() in ("1", "true", "on", "yes")
    return SWAP_DEFAULT


LINK_DEFAULT = True                     # released 2026-11-25 (the owner: SWITCH EVERYTHING ON): every member sees HOME's Link your channel card; YTA_LINK=0 turns it off on one PC


def link():
    """Link your channel (BETA, ON for every member since 2026-11-25) on: YTA_LINK=1 / true / on in the environment = on, any other
    value = off on this PC (YTA_LINK=0); not set = LINK_DEFAULT or the AI assistant (it shows the card's line)"""
    v = os.environ.get("YTA_LINK")
    if v is not None:
        return v.strip().lower() in ("1", "true", "on", "yes")
    return LINK_DEFAULT or assistant()


REAPER_STYLE_DEFAULT = True             # the niche study + composer (BETA): ON for every member since 2026-11-24 (owner: "turn it on"); YTA_REAPER_STYLE=0 turns it off on one PC


def reaper_style():
    """the Reaper builds the style from the niche (niche study + composer, BETA) on: YTA_REAPER_STYLE=1 / true / on in the environment,
    else REAPER_STYLE_DEFAULT (YTA_REAPER_STYLE=0 turns it off on one PC once it is released)"""
    v = os.environ.get("YTA_REAPER_STYLE")
    if v is None:
        return REAPER_STYLE_DEFAULT
    return v.strip().lower() in ("1", "true", "on", "yes")


REVERSE_DEFAULT = True                  # the niche blueprint ("reverse-engineer my niche", BETA): ON since 2026-11-27; YTA_REVERSE=0 turns it off on one PC


def reverse():
    """the niche blueprint on: YTA_REVERSE=1 / true / on in the environment, or REVERSE_DEFAULT"""
    v = os.environ.get("YTA_REVERSE")
    if v is None:
        return REVERSE_DEFAULT
    return v.strip().lower() in ("1", "true", "on", "yes")


PHOTOFX_DEFAULT = True                  # photo treatments (2026-12-03): ON for every member; YTA_PHOTOFX=0 turns them off on one PC


def photofx():
    """photo treatments (studio/photofx.py: some of a video's photos become a framed card on a grid, a print, a two-up, a name tag
    or a big number - the rest stay plain) on: YTA_PHOTOFX=1 / true / on in the environment, or PHOTOFX_DEFAULT (YTA_PHOTOFX=0
    turns them off on one PC: no pick is made and none is drawn - the plan, the pages and the exports are as before)"""
    v = os.environ.get("YTA_PHOTOFX")
    if v is None:
        return PHOTOFX_DEFAULT
    return v.strip().lower() in ("1", "true", "on", "yes")
