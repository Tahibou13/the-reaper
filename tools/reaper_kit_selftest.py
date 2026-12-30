"""THE REAPER KIT (Video Reaper phase 2, 2026-11-16 - studio/reapkit.py + studio/subjtrack.py), ON since 2026-11-27 (the owner's rule):
the devices two members' reaps of a GTA 6 channel could not draw (the 2026-11-14 diagnosis, yta-admin status 2026-11-14-reaper-style-
match-gap): rings / brackets / spotlights that FOLLOW a face, a person or a car through the shot, line charts and Gantt / timeline
bars that draw themselves, paper cards, park-in-corner exits, neon figures and a themed icon set - each a reusable template in the
reaped style's own colours + fonts, filed by the reap as a device (`python -m app.reaper borrow <id> kit:<device> --as <id>_<what>`),
placed by the planners on a sentence (STYLE's planner lines) and drawn by hf_build. ONE switch: studio/reapkit.py UNLOCKED (True),
or - while it is False - a tester's YTA_REAPKIT_UNLOCK=1 (.env first, then the environment, as cloud.unlocked() reads its own).

  .venv\\Scripts\\python.exe tools\\reaper_kit_selftest.py                -> "ALL OK (N checks)" or "FAILED: x of N" + every failed check
  .venv\\Scripts\\python.exe tools\\reaper_kit_selftest.py --write-golden -> writes the golden copies that are MISSING into
                                                                            tools/reaper_kit_golden/ (never one that exists)
  .venv\\Scripts\\python.exe tools\\reaper_kit_selftest.py --write-golden --from <ref> -> REWRITES them from that ref's code, rebuilt
                                                                            in this tree (after a rebase: --from origin/main; FROM)
  .venv\\Scripts\\python.exe tools\\reaper_kit_selftest.py 3 5            -> only those sections (+ the fixture)
  RKT_KEEP=1  keep the scratch projects (projects/_rkt_*) and the temp folder; RKT_BASE=<ref>  section 1's base (default: git
  merge-base HEAD origin/main, then main)
  It reads a copy of this PC's .env without its YTA_REAPKIT_UNLOCK lines (YTA_NETPROXY_ENV): a tester's switch never opens the kit here.

Everything runs in a temp user_styles folder (YTA_USER_STYLES), a temp Animation Builder folder and a temp track cache; the clips and
pictures are SYNTHETIC (ffmpeg / numpy: a drawn face, a textured block for a car), no network, no model download (YuNet ships in
library/talkfx/models). The real user_styles/ listing is compared before / after.
 0. THE SWITCH: shipped UNLOCKED = True since 2026-11-27 (a fresh process with no switch is open); one whose module is locked (a
    future lock) with no YTA_REAPKIT_UNLOCK is locked; the tester's switch (environment or
    .env) opens it; the module flag alone opens it; this selftest itself stays locked on a PC whose .env has the switch; the message
    a locked kit leaves in a build log never names the switch.
 1. SWITCH OFF = IDENTICAL. The views of the code before the kit are rebuilt at test time from this tree's base (git merge-base HEAD
    origin/main) in this tree (see "the code before the kit" below - while that base is 8498f6c they ARE the golden copies, written
    from a real checkout of it before any edit): a made-up reaped style's page built by hf_build (a template of its own that takes a
    `cam` - the renderer never fills it -, a title over footage, a still, a card shot, an info card), the planners' template catalog
    of that style, the catalog search (borrow --find) for every kit device's words, check / precision of the request, `borrow <id>
    kit:...` / --list, `show`, and studio.motion's names. With the switch off every one is byte for byte the same; a style that HAS
    kit picks (made while a tester had it open) gets no planner line, its kit templates draw nothing (hf_build's skip: the page
    equals the same plan without them) and check / done say it is locked; a style whose OWN code calls the kit draws none of it
    either (every drawing entry asks the lock) and check / done say so.
 2. SUBJECT TRACK (studio/subjtrack.py): a drawn face moving left -> right is followed (YuNet), a still face is FIXED (no jitter),
    a face that leaves the frame is LOST there (never a position after it), two faces + at="right" take the right one, a person
    (the face's body), a car crossing a still frame and a car the camera follows (found by its own motion against the frame's), an
    object at a hint, a still picture (fixed), nothing to follow = not found; measured once (the cache).
 3. FOLLOWING OVERLAYS (track_ring / track_bracket / track_spot): on the page, the overlay's keyframes are the track mapped through
    the shot clip's own camera (the renderer's push / punch-ins, footage_motion "none", a still's move), a lost track fades out at
    its loss and never moves after it, a fixed one does not move, nothing found = hf_build's skip (the shot keeps its footage), the
    dry run of the planner check passes on its tiny picture; the style's colours + fonts; one lost DURING its entrance is gone on
    every frame after its fade (played by the vendored GSAP, seeked like the renderer).
 4. CHARTS (line_chart / gantt): a path that draws itself (stroke-dashoffset), dots + values on each point, Gantt bars that grow
    from their start, a "now" cursor; each point / row on its word (times); the style's colours + fonts; on screen (GSAP) the line
    is empty until its first segment and only grows.
 5. PAPER CARD: a paper texture + shadow, drop / slide entrances, its lines on their words, a stamp; the style's ink + accent; on
    screen (GSAP) a slide with a stamp stays off-screen until its entrance.
    5b. (2026-11-26, the layout devices' fixes - Fix 10a, still locked as shipped) layout="portrait": a portrait page on the card's
    paper, centred - its header narrowed beside an ID photo, up to 6 FIELDS (a label above its value, a rule under each: one .rk-ln
    each, typed on its words, a right-to-left one from its right) above the stamp, parked as the page's own box; the card prints a
    [label, value] pair "LABEL: value"; a portrait pick's planner line writes [FIELD, value] items; --set layout=<other> refused;
    in headless Chrome (when the PC has it) 6 long fields stay inside the page and above the stamp, 2 rows at most.
 6. PARK IN A CORNER: exit="park:<corner>" on a kit device and the `park` device around a style's OWN template: the element shrinks to
    the corner at its exit and stays (a Hold through the next plain shots in a real build); its box maps into the corner.
 7. NEON FIGURES + ICON TILES: glowing outline figures (poses, a row of n with one lit, a prop, stat rows on their words), the icon
    set (the studio's own line icons + the kit's) as tiles in the style's look (neon / solid / line), an unknown icon said.
 8. WIRING (unlocked): borrow --find lists kit:<device> rows; `borrow <id> kit:<device> --as <id>_<what>` writes theme.py's KIT
    block + the devices.json device ("kit": "<device>"; a one-off of that name becomes it), --list / --drop; STYLE's planner gets each
    template's example line; the planners' catalog lists them ("needs the shot's own clip" for the followers); check / precision
    accept a kit device like any other; a real hf_build page of a plan that uses every device; the reap's preview plays a follower's
    own src= clip under it, and a template the renderer skipped is left out of research/preview.json (never listed as drawn).
 9. THE DOCS: the module docstrings say what is on and how a lock reopens it; What's new: ONE entry since the release (2026-11-27).
 (2026-11-16 review, group 2) 6b. PARK keeps a template's own backdrop (its dimmed copy of the footage) in its shot: only the card
    parks, the footage ends at its cut (no keep_own WARNING); a footage card (src) is refused. 10. THE STYLE'S OWN LOOK: a light
    style's panels in its own dark, a one-accent style's second colour from its own accent - never the kit's mint / plum. 11. LONG
    TEXT fits its box in headless Chrome (the studio's own, as the reviewer measured): the paper card's title above its lines, its
    lines whole (an Arabic one right to left), axis / row / icon labels never cut or over each other. 12. NUMBERS in the video's
    language (VL.num). 13. PLANNER LINES: no word of a kit line is another style's template ("stamp"), every key they write is a
    parameter, and icon items are timed by the words said for them (never a bare icon name).
 (2026-11-16, the phase 2 landing) 6c. PARK around a template whose own hold default is a number (a borrowed gh_stamp /
    gta_reveal_cards: hold=0) takes the park's own hold "auto" and stays over the next plain shots in a real build. 8d. borrow --find
    with the kit AND phase 3 open, in a fresh process: the kit's rows, then phase 3's design line, then "LOOK at <sheet>" as the last
    line; a kit-only search: the kit's rows + the design line; both switches off: the code before the kit's text byte for byte.
 (2026-11-16, the phase 2 landing review) 6d. PARK around a template of a BORROWED / DESIGNED block written after the KIT block: that
    block goes in before it (the KIT block stays last), the park keeps its template's parameters, docstring and planner line (a real
    build draws the plan's own stamp); an older theme.py the other way round: check says so with the command, filing it again moves
    the KIT block. 6e. a parked designed diagram: its items on their words, its numbers read by the graphics merge. 6f. PARK around a
    template whose own hold is its seconds: no Hold for it, the card drawn. 8e. borrow kit: refuses a name of the DESIGNED block or one
    the style already has. 8f. the preview leaves out a call that drew nothing (phase 3's locked diagram, a park around it, a borrowed
    template the renderer skipped) - precision then says its device is not in the reel; a call that draws is listed as before.
 (2026-11-16, the phase 2 landing review fixes 2) 6g. exit="park:<corner>" given by the PLAN to a kit device filed plain (hold 0)
    stays on over the next plain shots in a real build, a plan's "exit": "fade" on one filed to park gets no Hold, stillmotion's
    held_text agrees, locked = the signature's default as before. 8g. a template the renderer skipped (it raised) is left out of the
    preview's record WITH its error (cause "renderer") - _reel_miss says "skipped", never the one-template-per-shot "gone".
 (2026-11-17, the followers fast-track - the Glooby re-reap's report, section 3 + 5) 0b. THE FOLLOWERS' OWN SWITCH: FOLLOW_UNLOCKED
    (False as shipped) or a tester's YTA_REAPKIT_FOLLOW_UNLOCK opens track_ring / track_bracket / track_spot / park ONLY. 1d. only
    the followers open: find, borrow kit:, --list / --drop, the planners' lines and catalog, a real page, check / check_theme and the
    kit called directly ask the lock per device - never a layout device. 2b. a person in DIM game footage, seen from behind and cut
    by the frame's bottom (the slider 1 room clip; RKT_DIM_ROOM=<a frame or the clip> checks the real one where the builder keeps it -
    a frame of a channel's video is never committed): found, also when very dim (the picture lifted first). 3b. the followers' look
    as settings the reap files with --set (colour, a thin double ring, a round reticle / target, the label's place + colours, rim,
    lit disc, a grey frame, the entrance flash), the bracket's flash shaped like its mark (never a grey box), a person's light on the
    head, a hard stop at their end (the renderer's own lint: no gsap_exit_missing_hard_kill). 3c. a follower that finds nobody in a
    real build says so in one plain build-log line. 6h. park: a margin measured from the reference (--margin x,y). 6i. park on the
    style's own stage: the stage stays in its shot. 14. HONEST MATCH.md: "<name>: OFF - tool limit: <why>" for a kit / Designer
    device - precision / done accept it (done says it for the member's message), never for an own or a borrowed template.
 (2026-11-17, the review of the fast-track) 1. + match.json: a style of only its own templates whose MATCH.md says "OFF - tool
    limit" - precision / show / done the code before the kit's text (14: both off, a tool limit is an OFF like any other, nothing
    named; only the followers open, never the Designer). 2c. a person is one the track HOLDS (a face YuNet sees for a moment in a
    brightened dim clip never pre-empts the people detector; a figure lost at once is none) and never the detector's smallest window
    (RKT_DIM_ROOM3 / RKT_DIM_SHOOT = slider 3's room clip / slider 1's shooting clip where the builder keeps them). 3d. a follower's
    label never leaves the frame (headless Chrome). 3e. a grey spotlight's way out fades the layer that greys. 9. no skill names the
    locked kit / Designer or the tool limit.
 (2026-11-17, round 2 - the audit of the fast-track's re-reap FAILED round 1) 3f. each follower and park is hard-killed AT its cut,
    where its way out ends, built as hf_build calls them (the rest of the shot + 0.05 s, the next shot's clip at the cut) - the
    renderer's own lint on the page; a held park at the end of the last shot it spans. 3g. a grey spotlight greys (and dims) only
    OUTSIDE its disc, the clip's own colours in it. 3h. the spotlight's flash: the whole frame white on its first frame, closed onto
    the subject in ~10 frames, then the settled look (3g / 3h framed by the studio's headless Chrome over a colourful still). 3i. the
    spotlight's size in head widths (--set size=...), the default as before. 8h. demo() calling a LOCKED kit pick never stops the
    preview (origin/main stopped too, both switches off): ONE warning line, the renderer's skip, the rest of the reel drawn.
 (2026-11-17, round 2 review) 3f. the template a park wraps gets its own hard stop on its own selector where the park ends (its exit
    on its own clip, inside the park clip): the renderer's own lint finds nothing on the WHOLE page (unheld, at the 53.30 s cut) nor
    on the held park's real build (its end AT the next shot's title).
 (2026-11-17, the round-2 audit's NEW bug - the false person) 2d. a sign's tall letter is NO person: a tall letter I on two posts that
    the people detector fires on (bright on a plain night sky / on a grainy or wired sunset sky, the VICE sign's look: dark on a sunset
    sky, also under a camera push-in) - not found, the plain "found no person" line, nothing drawn; a drawn WHOLE person is still
    found (RKT_VICE = the real VICE clip where the builder keeps it). Sections 2b / 2c / 3c / 3d draw a FLAT stand-in man the person
    check does not take for a person: they run with that check standing aside (stand_in()).
 (2026-11-18, the verify of the false-person fix FAILED: the real render's spotlight left the man in the dim room for the man in the
    red cap) 2e. ONE crop's misread is no verdict: a drawn whole man walking away in a dim room, cut by the frame's bottom, that the
    person segmenter misreads in one crop is found, the box on him; beside another person with the reap's hint on him, HE is the
    subject (no hint: the biggest, him too); the check's verdict does not move with the detector's box (15 boxes a few pixels apart:
    the man a person in each, a sign's letter in none). RKT_DIM_ROOM_BUILD / RKT_DIM_ROOM3_BUILD / RKT_VICE_BUILD = the BUILD's own
    copies of the room clips / the VICE clip (projects/_reapprev_<id>/pool/, tracked from 0.72 s as hf_build does) where the builder
    keeps them: the man held all shot / nobody.
 (2026-11-17, THE FOLLOWERS' UNLOCK - the GTA channel's re-reap passed its audit: FOLLOW_UNLOCKED = True as shipped, the whole kit's
    UNLOCKED and the Designer stay False) 0 / 0b. a fresh process with no switch: the followers + park OPEN, the whole kit and every
    layout device locked; the followers' tester's switch changes nothing now, the whole kit's still opens every device; this
    selftest's .env copy still drops both switches. 1 / 1b / 1c. SWITCH OFF = BOTH switches off (the selftest's unlocked(False): a
    future lock) - every view the code before the kit's, byte for byte. 1d. AS SHIPPED (the flags as studio/reapkit.py writes them):
    find / borrow / the planners / a real page / check show the followers + park, never a layout device. 8d. borrow --find in a fresh
    process as shipped: both off's text with only the followers' kit rows above its LOOK line. 9. the video-reaper skill names the
    followers + park (borrow --find, their look measured on the reference, a follower that finds nobody says so in the build log) and
    step 6's tool-limit line, no skill the Designer; What's new: ONE entry right under the V5 release, nothing of the locked parts.
 (2026-11-26, Video Reaper phase 2 fix 6 - the line chart) 4b. its points stand where their values are when the labels are numbers or
    times (0 / 10S / 30S / 40S step 1:2:1, years, clocks, mixed units in seconds; words or values out of order evenly, as before);
    a value axis' labels never over each other (the last always shown, the first when it fits); a word unit after ONE space ('3 SQ
    MI', never '3SQ MI'); the counting pill inside its panel, as wide as its final value; no value box crossed by the line or over
    another (a zig-zag) - a point on the baseline under a steep rise keeps its value ABOVE it, on the line (below it are the x
    labels: the chosen behaviour, pinned); a French video's values as s12's.
 (2026-11-26, Video Reaper phase 2 fix 6 looks - the line chart) 4c. mode="bars": a column per point where its value is on the
    axis - no line, area or dot, nor a tween of theirs -, each growing from the baseline on its word (a negative one down from the
    zero line), no value on a column, the counting pill in its panel; panel=False: the panel's element with no background, border
    or shadow, the chart over the frame on the style's own stage, its title in the accent gradient under its kicker, a light
    style's ink its own dark - read off what was drawn: a light style whose stage helper raises, with no stage rule, on the kit's
    dark stage in its light ink; it still parks; a no-panel pick's planner line writes its kicker; --set mode / panel refused
    when the kit cannot draw them; the Gantt's title as before.
 (2026-11-26, Video Reaper phase 2 fix 6 extras - the line chart) 4d. curve="smooth": ONE "M x y C ..." path, every dot a
    segment's end, a MONOTONE curve (each segment between its own two points: a run of 0s never under the baseline, a plateau
    never past its peak), each segment's tween as long as its cubic and ending on its dot's pop, nothing of it before its first
    segment (GSAP), no value on it; --set curve=wavy refused; the straight line as before. marker = [at, "label"]: ONE dashed
    rk-marker + its label in a pill (inside the panel, under the title) at a point's label (any case) or a value on a value axis
    (20S: halfway, timed between its two dots), entering as the line reaches it - at that x in bars mode; one off the axis / a
    value on an axis of words left out in ONE printed line; its planner line offers it only when the line names that moment.
 (2026-11-26, the Reaper kit layout devices' fixes - Fix 7a, still locked as shipped) 4e. GANTT LABELS: a bar's years are
    measured and sit after it, else inside it (in the ink that reads on the bar), else before it - never over the names column,
    never past the panel (too long for all three: smaller, else clamped); the cursor's pill reads its own year (the video's
    decimal mark) or the word the line says for that moment (cursor), never a fixed NOW, and stays inside the panel where the
    cursor stops; the device's own words (borrow --find rows, the borrow line) never say a NOW cursor.
 (2026-11-26, the Reaper kit layout devices' fixes - Fix 7b, still locked as shipped) 4f. GANTT PILLS: bars="pills" (filed with
    --set) - no names column, a thin rail a row with the row's rounded pill on it (one .rk-bar a row: its tweens keep their row),
    its label inside the pill in the ink that reads on it, one size for all, revealed by a clip (never squashed by a scaleX), its
    years following it when both fit; a label too long for its pill even at 18 px beside it (never over a pill, never left of
    the axis); a zero-length row just before the axis' end keeps its pill inside the axis; bars=dots refused; the default bars
    page as before.
 (2026-11-26, the Reaper kit layout devices' fixes - Fix 1, still locked as shipped) 10b. THE STYLE'S OWN STAGE: line_chart / gantt
    / paper_card / neon_figure / icon_tiles stand on the reaped style's own stage in their own shot - its stage helper (a template
    named in devices.json "helpers"), else its stage rule (one empty clip of that class) -, never the shot's dimmed footage;
    backdrop="footage" (a call's keyword or --set) and a style with no stage: exactly as before; a helper that raises is taken back
    (one line); a parked chart's stage ends at its cut in a real build; LAYOUT_LOOKS: --set backdrop / tiles refused when the kit
    cannot draw them, with the values they take.
 (2026-11-26, the Reaper kit layout devices' fixes - Fix 8, still locked as shipped) 7b. NEON FIGURES: limb="leg" / "arm" lights
    ONE limb (its leg_r / arm_r), "legs" / "arms" both, a part by its own name - an unknown limb is said, nothing lit (never both legs
    by a piece of a name); the floor glow on the line of its feet (the svg's meet of its viewBox), its label just under them (a row's
    too); --set stroke=regular | bold | thin and label_at=under | above (over its head; a row: over the row) - borrow refuses any
    other value (a follower's "side" too) and names the values they take.
 (2026-11-26, the Reaper kit layout devices' fixes - Fix 10b, still locked as shipped) 7c. ICON TILES AS A SIDE-PANEL LIST:
    icon_tiles layout="list" (--set layout=list, side=left | right) draws ONE panel on that side in the tile look (neon / solid /
    line), a row per item - its icon tile, drawn on, + its label (one size, 2 rows at most, a right-to-left one from its right) -
    sliding in from its side on its words (an unknown icon left out, the next rows on their own words), parked as the panel, the
    device's backdrop on the frame's other side; --set layout / side refused when the kit cannot draw them; the row as before.
 (2026-11-27, THE DESIGNER'S RELEASE - the owner's "switch everything on": studio/reapdesign.py UNLOCKED = True as shipped; the
    whole kit's UNLOCKED stays False) every check in this process starts with the Designer LOCKED, as written (forced at the top;
    p3_unlocked opens it for a block) - 1's views of the code before the kit stay byte for byte; 8d. borrow --find in a fresh
    process: both off locks the Designer in the child too, AS SHIPPED its design line sits between the followers' rows and the LOOK
    line; 9. the shipped True pinned, the video-reaper skill names the Designer (no other skill does), What's new has its own entry
    (tools/reaper_design_selftest.py 6 checks it) - nothing of the layout devices. The copy of the PC's .env leaves out a
    YTA_REAPER_P3_UNLOCK line too (a tester's switch there would open the Designer in this process). Section 1's base filter
    skips what main added since 2026-11-23 that no kit view reads (the OFL fonts and their licences, cloudbox/, requirements.txt,
    setup.ps1, Stickman Studio's own .js) and its motion view the GTA UI devices motion_gtaui puts on studio.motion.
 (2026-11-27, THE KIT'S RELEASE - the owner's "switch everything on": studio/reapkit.py UNLOCKED = True as shipped, every device for
    every member) every check in this process starts with the whole kit LOCKED, as written (forced at the top; unlocked(),
    followers_only() and as_shipped() set it for a block) - 1's views of the code before the kit stay byte for byte; 0 / 0b. a fresh
    process with no switch opens every device, one that locks its module first keeps the followers + park alone and the testers'
    switches as before; 1d. only the followers open is a future lock now - AS SHIPPED every device: find, borrow kit:, the planners'
    lines, a real page with the line chart and the Gantt, check, --list and check_theme say nothing locked; 8d. both off locks the
    whole kit in the child too, as shipped a line chart's words list kit:line_chart; 9. the shipped True pinned, the video-reaper
    skill names the layout devices (step 3's --find keys, step 4's paragraph, step 6 any kit device), What's new: ONE entry for them.
    THE STAGE (the stack audit's finding, live once the kit and the Designer were both open): a layout device stands on the stage
    the Diagram Designer names (reapdesign's own_stage choice - its helper, else a stage template among its TEMPLATES, else its stage
    rule + its layers, drawn as stage_under draws it) - 10b: no helper named = its stage TEMPLATE (a defaulted <id>_dashboard listed
    before it is none: a stage word only inside its name), one (ctx, t0, dur) alone cannot draw = its stage RULE as one full-frame
    div; borrow names which; the kit and the Designer name the same one.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, io, json, math, os, re, shutil, struct, subprocess, sys, tempfile, time, traceback, wave

sys.dont_write_bytecode = True                                 # (loading the made-up styles must not write .pyc next to them)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="reaper_kit_")
os.environ["YTA_USER_STYLES"] = os.path.join(TMP, "user_styles")
os.environ["YTA_ANIMBUILDER_DIR"] = os.path.join(TMP, "ab")
os.environ["YTA_SUBJTRACK_CACHE"] = os.path.join(TMP, "track_cache")
os.environ["YTA_NO_AUTOPILOT"] = "1"
for _k in ("YTA_REAPKIT_UNLOCK", "YTA_REAPKIT_FOLLOW_UNLOCK", "YTA_TPL_ON_CUT", "YTA_NO_AUTO_SFX", "YTA_AB_NOSCOPE"):
    os.environ.pop(_k, None)                                   # (2026-11-17: the followers' own tester's switch too)
os.makedirs(os.environ["YTA_USER_STYLES"], exist_ok=True)
try:                                                           # (a check's line may hold a non-Latin letter: never a cp1252 crash)
    sys.stdout.reconfigure(errors="backslashreplace")
except (AttributeError, ValueError):
    pass
# 2026-11-16 review: netproxy reads this checkout's .env FIRST, so a tester's line YTA_REAPKIT_UNLOCK=1 there (the report tells the
# tester to put it there) opened the kit inside this selftest - section 1 failed 10 of 18 on the one PC where the kit gets tested.
# This process and every process it starts read a COPY of that .env without its YTA_REAPKIT_UNLOCK lines (YTA_NETPROXY_ENV, set before
# studio.netproxy is imported - as tools/cloud_export_selftest.py does for YTA_CLOUD_UNLOCK); its other lines (the PC's switches) count
PC_ENV = os.environ.get("YTA_NETPROXY_ENV") or os.path.join(ROOT, ".env")
NP_ENV = os.path.join(TMP, "netproxy_pc.env")
_NOT_COPIED = re.compile(rb"\s*(?:export\s+)?YTA_(?:REAPKIT_(?:FOLLOW_)?|REAPER_P3_)UNLOCK\s*=")   # (2026-11-17: the followers'
#                                                         own switch too; 2026-11-27: the Designer's - it ships open, this run locks it)


def pc_env_copy(src, dst):
    """this PC's .env line for line WITHOUT its YTA_REAPKIT_UNLOCK / YTA_REAPER_P3_UNLOCK lines (none: an empty copy)"""
    try:
        lines = open(src, "rb").read().splitlines()
    except OSError:
        lines = []
    with open(dst, "wb") as f:
        f.write(b"".join(ln + b"\n" for ln in lines if not _NOT_COPIED.match(ln)))


pc_env_copy(PC_ENV, NP_ENV)
os.environ["YTA_NETPROXY_ENV"] = NP_ENV
GOLD = os.path.join(ROOT, "tools", "reaper_kit_golden")
WRITE = "--write-golden" in sys.argv
KEEP = os.environ.get("RKT_KEEP") == "1"
_arg = lambda flag: sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv[:-1] else None
FROM_REF, GOLD_OUT = _arg("--from"), _arg("--golden-dir")       # --write-golden --from <ref> [--golden-dir <folder>] (see section 1)
ONLY = {int(a) for a in sys.argv[1:] if a.isdigit() and a not in (FROM_REF, GOLD_OUT)}
REAL_US = os.path.join(ROOT, "user_styles")
N, FAILED, MADE = [0], [], []


# ------------------------------------------------------------------------------------------------ the code before the kit, in THIS tree
# 2026-11-16 review: golden copies written once from 8498f6c went stale as soon as main moved on (main's Ken Burns tilt / pan changed a
# still's page) - merged or rebased, section 1 failed on a renderer change that was never the kit's. Now the views of the code before
# the kit are built at test time from this tree's BASE (where it left main: git merge-base HEAD origin/main, then main; RKT_BASE=<ref>
# picks another) IN THIS TREE: a child of this selftest (--write-golden --from <base> --golden-dir <temp>) runs every module that
# differs from the base as the base has it (its source from git, this checkout's path as its __file__: the same library, licence and
# projects folder) and hides the modules the base does not have. So both views share everything but the kit's own changes. The golden
# copies in tools/reaper_kit_golden stay the answer only where git cannot rebuild it; `--write-golden --from <ref>` rewrites them from
# that ref (FROM names it) - and while the base IS that ref, section 1 checks that the rebuild gives exactly those copies.
def _git(*a):
    """git in this checkout -> its output (None: no git, or an error); GIT_OPTIONAL_LOCKS=0 - it never writes the index"""
    try:
        r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, encoding="utf-8", errors="replace", timeout=120,
                           env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def base_ref():
    """(sha, how) of the code before the kit: RKT_BASE (a ref) when set, else git merge-base HEAD origin/main (then main); (None, why)"""
    want = os.environ.get("RKT_BASE")
    if want:
        sha = (_git("rev-parse", "--verify", "--quiet", want + "^{commit}") or "").strip()
        return (sha, f"RKT_BASE={want}") if sha else (None, f"RKT_BASE={want} is no commit here")
    for other in ("origin/main", "main"):
        mb = (_git("merge-base", "HEAD", other) or "").strip()
        if mb:
            # (2026-11-17 builder: once the kit is ON main - phase 2 landed at d341cea - the merge-base already holds studio/reapkit.py,
            # so "the code before the kit" WAS the kit and the both-on check put the kit's rows in twice: the base is then the parent
            # of the commit that added studio/reapkit.py - the code right before the kit, on main as on a branch)
            if _git("cat-file", "-e", f"{mb}:studio/reapkit.py") is not None:
                add = (_git("log", "--diff-filter=A", "--format=%H", "-1", mb, "--", "studio/reapkit.py") or "").strip()
                par = (_git("rev-parse", "--verify", "--quiet", add + "^") or "").strip() if add else ""
                if par:
                    return par, f"the parent of {add[:7]} (the commit that added the kit; git merge-base HEAD {other} = {mb[:7]} holds it)"
            return mb, f"git merge-base HEAD {other}"
    return None, "no git here, or no main to start from"


def base_overlay(base):
    """what differs between `base` and this working tree (uncommitted / untracked files too) -> ({module: (its path here, the base's
    source | None = the base does not have it)}, [the other files that differ - none of them can be served: the rebuild is not the
    base]); this selftest's own files and tool scripts left out"""
    rows = [ln.split("\t") for ln in (_git("diff", "--name-status", "--no-renames", base) or "").splitlines() if "\t" in ln]
    rows += [["A", p] for p in (_git("ls-files", "--others", "--exclude-standard") or "").splitlines()
             if p.strip().endswith(".py")]                     # (an untracked data file is on disk for both views alike)
    mods, other = {}, []
    for st, p in ((r_[0][:1], r_[-1].strip().replace("\\", "/")) for r_ in rows):
        if p.startswith(("tools/", "projects/", "user_styles/", "app/static/", "licenses/", "library/scenes/", "library/fonts/",
                         "cloudbox/", ".")) \
                or p.endswith(".md") or (p.startswith("studio/stickman/") and p.endswith(".js")) \
                or p in ("library/whatsnew.json", "library/gta6/live_streamers.json", "LICENSE", "yta_license.py", "setup.sh",
                         "requirements.txt", "setup.ps1") \
                or p.lower().endswith((".mp4", ".mov", ".webm", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".wav", ".mp3", ".m4a")) \
                or (p.startswith("library/style_pack/") and p.endswith("/theme.py")):
            # (2026-11-18 builder: a built-in style's theme.py and any picture / clip / sound - the GTA 6 styles' new preview
            #  reels changed 7 theme.py + their preview.mp4 / poster.jpg after the kit's base and this check failed on them: both
            #  views read the SAME file on disk - the rebuild swaps code only -, so they cannot differ by it; a base that could not
            #  read one fails the views' own comparisons below. 2026-11-23, security report 1's integration: licenses/ - main's
            #  renewals since 88bb740 and revoked.txt, read by the licence check only, and section 1 failed on origin/main itself -
            #  and setup.sh - M-03's chmod 600 .env -, which no module reads: on disk for both views alike, they draw nothing.
            #  2026-11-24, RI phase 3: library/scenes/ - the scenes' QA harness, read by scenes.qa() only. 2026-11-27, the Designer's
            #  release - section 1 red since main's 2026-11-23 merges: library/fonts/ (the GTA UI devices' and Raleway's OFL fonts +
            #  their licence texts), cloudbox/ (the cloud box's own program - the studio never imports it), requirements.txt /
            #  setup.ps1 (the yt-dlp updater's pins) and studio/stickman/*.js (Stickman Studio's own engine): no kit view reads them)
            continue                                           # (this selftest + its golden copies, tool scripts, scratch folders, the
            #                                                    page's own files and notes, What's new - 2026-11-16, the phase 2
            #                                                    landing's entry -, the livestream hunter's seed list - 2026-11-17: main
            #                                                    changed it after the kit's base (ca4a45a) and section 1 failed on
            #                                                    origin/main itself: none of the views reads them; 2026-11-21: the
            #                                                    LICENSE text, 1.1 since 9ae4509 - on disk for both views alike - and
            #                                                    yta_license.py (1322f6b, 11-18): every process imports it first, for
            #                                                    the licence check, so it was always 'preloaded'; it draws nothing)
        parts = p[:-3].split("/") if p.endswith(".py") else None
        if not parts or (len(parts) > 1 and parts[0] not in ("studio", "app")):
            other.append(p)
            continue
        src = None if st == "A" else _git("show", f"{base}:{p}")
        if st != "A" and src is None:
            other.append(p)
            continue
        mods[".".join(parts[:-1] if parts[-1] == "__init__" else parts)] = (os.path.join(ROOT, *p.split("/")), src)
    return mods, other


class _BaseCode:
    """a sys.meta_path finder: a module that differs from the base runs as the base has it (its source, this checkout's path as its
    __file__ - every ROOT it computes is this one; tracebacks / inspect read the base's lines), one the base does not have is absent"""
    def __init__(self, mods, base):
        self.mods, self.base = mods, base

    def find_spec(self, name, path=None, target=None):
        if name not in self.mods:
            return None
        p, src = self.mods[name]
        if src is None:
            raise ModuleNotFoundError(f"No module named {name!r} (not in the code before the kit, {self.base[:9]})", name=name)
        import importlib.util
        return importlib.util.spec_from_file_location(name, p, loader=self, submodule_search_locations=(
            [os.path.dirname(p)] if p.endswith("__init__.py") else None))

    def create_module(self, spec):
        return None

    def exec_module(self, mod):
        import linecache
        p, src = self.mods[mod.__name__]
        linecache.cache[p] = (len(src), None, src.splitlines(True), p)
        mod.__rkt_base__ = self.base
        exec(compile(src, p, "exec"), mod.__dict__)


BASE, BASE_MODS, BASE_OTHER, PRELOADED = None, {}, [], []
if FROM_REF:                                                   # (installed before any module of the studio is imported)
    if not WRITE:
        sys.exit("--from <ref> goes with --write-golden (the views of that ref's code); the checks run on this tree's own code")
    BASE = (_git("rev-parse", "--verify", "--quiet", FROM_REF + "^{commit}") or "").strip()
    if not BASE:
        sys.exit(f"--from {FROM_REF}: no such commit in this checkout")
    BASE_MODS, BASE_OTHER = base_overlay(BASE)
    PRELOADED = sorted(n for n in BASE_MODS if n in sys.modules)
    sys.meta_path.insert(0, _BaseCode(BASE_MODS, BASE))


def _listing():
    out = []
    if os.path.isdir(REAL_US):
        for d in sorted(os.listdir(REAL_US)):
            row = [d]
            for f in ("theme.py", "request.json", os.path.join("research", "devices.json")):
                p = os.path.join(REAL_US, d, f)
                row.append((os.path.getsize(p), round(os.path.getmtime(p), 3)) if os.path.isfile(p) else None)
            out.append(tuple(row))
    return out


BEFORE = _listing()


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return bool(cond)


def section(no, title, fn):
    if ONLY and no not in ONLY:
        return
    print(f"{no}. {title}", flush=True)
    try:
        fn()
    except Exception as e:                                     # noqa: BLE001 - the code before the kit: the section fails, said once
        ok(False, f"{title[:60]}: stopped - {type(e).__name__}: {str(e)[:300]}")
        traceback.print_exc(limit=4)


with contextlib.redirect_stdout(io.StringIO()):
    from studio import user_styles as U                        # noqa: E402
    from studio import motion as M, hf_build as HB, plan_gemini as PG, tplsync as TS   # noqa: E402
    from studio import reapborrow as RB                        # noqa: E402
    from app import reaper as R                                # noqa: E402
try:
    from studio import reapkit as RK                           # the new modules (absent on the code before the kit)
except Exception:                                              # noqa: BLE001
    RK = None
try:
    from studio import subjtrack as ST
except Exception:                                              # noqa: BLE001
    ST = None
try:                                                           # (2026-11-27, the Designer's release: studio/reapdesign.py ships
    from studio import reapdesign as RD_REL                    #  UNLOCKED - every check here was written with it locked: locked in
    SHIPPED_P3 = RD_REL.UNLOCKED                               #  this process, as written - p3_unlocked opens it for a block; a
    RD_REL.UNLOCKED = False                                    #  fresh process locks it itself - 8d; 9 pins the shipped True)
except Exception:                                              # noqa: BLE001
    RD_REL, SHIPPED_P3 = None, None
SHIPPED_KIT = getattr(RK, "UNLOCKED", None)                    # (2026-11-27, THE KIT'S RELEASE: studio/reapkit.py ships UNLOCKED -
if RK is not None:                                             #  every check here was written with the whole kit locked: locked in
    RK.UNLOCKED = False                                        #  this process, as written - unlocked() opens it; 0 pins the True)
if "--probe-lock" in sys.argv:                                 # (2026-11-16 review, section 0: a fresh selftest process says whether
    from studio import netproxy as _NP                         # the kit is open in it - a tester's .env switch must not open it)
    print(("OPEN" if RK is not None and RK.unlocked() else "LOCKED"),          # (2026-11-17: + its followers' own switch)
          ("OPEN" if RK is not None and RK.unlocked("track_ring") else "LOCKED"), _NP._get("YTA_SOMETHING_ELSE") or "-", flush=True)
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0)


def run(*a):
    """python -m app.reaper <a...> in this process -> (exit code, its output)"""
    out = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out):
        try:
            R.main(list(a))
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
        except Exception as e:                                 # noqa: BLE001 - an unknown command on the old code, a crash
            code = 99
            print(f"{type(e).__name__}: {e}")
    return code, out.getvalue()


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def norm(text):
    """a view without this run's temp folder"""
    t = str(text)
    for p in (TMP, TMP.replace("\\", "/"), TMP.replace("\\", "\\\\")):
        t = t.replace(p, "<TMP>")
    return t


def gold(name, text=None):
    """--write-golden: write <name> into tools/reaper_kit_golden (or --golden-dir) - one that is missing, or any with --from (the views
    of that ref's code, rebuilt in this tree); else -> the golden text"""
    d = GOLD_OUT or GOLD
    p = os.path.join(d, name)
    if WRITE:
        if os.path.exists(p) and not BASE:
            print(f"  --  {name} exists - kept as it is (golden copies are rewritten only --from <the ref of the code before the kit>)")
        else:
            os.makedirs(d, exist_ok=True)
            open(p, "w", encoding="utf-8", newline="\n").write(text)
            print(f"  ++  {name} written ({len(text)} chars)")
        return text
    try:
        return open(os.path.join(GOLD, name), encoding="utf-8").read()
    except OSError:
        return None


def first_diff(a, b):
    if a is None or b is None:
        return "no golden copy" if a is None else "no view"
    i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
    return f"first difference at char {i}: golden {a[max(0, i - 90):i + 90]!r} / now {b[max(0, i - 90):i + 90]!r}"


# ================================================================================================ test media (synthetic, once)
CLIP = os.path.join(TMP, "clip.mp4")                           # a plain moving test picture (the golden page's footage)
ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", "9", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
   CLIP)
from PIL import Image, ImageDraw, ImageFilter                  # noqa: E402
import numpy as np                                             # noqa: E402

PIC = os.path.join(TMP, "pic.png")
_im = Image.new("RGB", (2400, 1350), (70, 90, 120))
_dr = ImageDraw.Draw(_im)
for _k in range(40):
    x_, y_ = (_k * 397) % 2400, (_k * 211) % 1350
    _dr.rectangle([x_, y_, x_ + 60 + (_k * 37) % 300, y_ + 40 + (_k * 53) % 260], fill=((_k * 71) % 256, (_k * 113) % 256, (_k * 29) % 256))
_im.save(PIC)


def draw_face(img, cx, cy, s):
    """a drawn face YuNet finds (hair, skin, eyes, brows, nose, mouth, neck) - no real person"""
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 0.55 * s, cy - 0.75 * s, cx + 0.55 * s, cy + 0.35 * s], fill=(50, 35, 25))
    d.ellipse([cx - 0.45 * s, cy - 0.6 * s, cx + 0.45 * s, cy + 0.62 * s], fill=(222, 180, 150))
    d.rectangle([cx - 0.18 * s, cy + 0.5 * s, cx + 0.18 * s, cy + 0.95 * s], fill=(205, 160, 130))
    for ex in (-0.18, 0.18):
        d.ellipse([cx + ex * s - 0.1 * s, cy - 0.12 * s, cx + ex * s + 0.1 * s, cy - 0.02 * s], fill=(245, 245, 245))
        d.ellipse([cx + ex * s - 0.045 * s, cy - 0.11 * s, cx + ex * s + 0.045 * s, cy - 0.03 * s], fill=(60, 40, 30))
        d.line([cx + ex * s - 0.12 * s, cy - 0.2 * s, cx + ex * s + 0.12 * s, cy - 0.22 * s], fill=(60, 40, 30),
               width=max(2, int(0.03 * s)))
    d.polygon([(cx, cy - 0.02 * s), (cx - 0.06 * s, cy + 0.18 * s), (cx + 0.06 * s, cy + 0.18 * s)], fill=(190, 140, 115))
    d.ellipse([cx - 0.15 * s, cy + 0.28 * s, cx + 0.15 * s, cy + 0.36 * s], fill=(170, 70, 70))
    return img


def _room(w, h, shift=0.0, seed=3):
    """a textured background (stripes + blocks) that can be shifted sideways (a camera pan)"""
    rnd = np.random.default_rng(seed)
    big = np.zeros((h, w * 3, 3), np.uint8)
    big[:] = (62, 84, 104)
    for k in range(0, w * 3, 36):
        big[:, k:k + 6] = (78, 100, 122)
    for _ in range(90):
        x0, y0 = int(rnd.integers(0, w * 3 - 40)), int(rnd.integers(0, h - 30))
        big[y0:y0 + int(rnd.integers(12, 60)), x0:x0 + int(rnd.integers(12, 90))] = rnd.integers(40, 220, 3)
    x = int(w + shift)
    return big[:, x:x + w].copy()


def make_clip(path, frame_fn, secs=4.0, fps=25, w=640, h=360):
    """a synthetic clip: frame_fn(t) -> RGB uint8 array (h, w, 3), piped to ffmpeg"""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i",
                          "-", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(int(round(secs * fps))):
        p.stdin.write(np.ascontiguousarray(frame_fn(i / fps), np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    return path


def face_frame(xs, ys=(0.45,), size=120, w=640, h=360, blur=1.4, shift=0.0):
    """frame_fn for faces at xs(t) / ys(t) (fractions of the frame; a callable or a constant each)"""
    def f(t):
        img = Image.fromarray(_room(w, h, shift(t) if callable(shift) else shift))
        for x, y in zip(xs, ys if len(ys) == len(xs) else list(ys) * len(xs)):
            xv, yv = (x(t) if callable(x) else x), (y(t) if callable(y) else y)
            if xv is not None:
                draw_face(img, xv * w, yv * h, size)
        return np.array(img.filter(ImageFilter.GaussianBlur(blur)))
    return f


def car_frame(xf, y=0.62, cw=150, ch=70, w=640, h=360, shift=lambda t: 0.0):
    """a textured block (a car) at xf(t) (its centre, a fraction of the frame) on a room the camera may pan over (shift)"""
    rnd = np.random.default_rng(11)
    tex = np.kron(rnd.integers(30, 255, (ch // 10 + 1, cw // 10 + 1, 3)), np.ones((10, 10, 1)))[:ch, :cw].astype(np.uint8)
    tex[:6], tex[-6:], tex[:, :6], tex[:, -6:] = (230, 40, 60), (20, 20, 30), (230, 40, 60), (20, 20, 30)

    def f(t):
        fr = _room(w, h, shift(t))
        x0, y0 = int(xf(t) * w - cw / 2), int(y * h - ch / 2)
        a, b = max(0, x0), min(w, x0 + cw)
        if b > a:
            fr[y0:y0 + ch, a:b] = tex[:, a - x0:b - x0]
        return fr
    return f


# ================================================================================================ the golden fixture (the switch off)
SID_G = "zz_kit_gold"
THEME_GOLD = '''"""Kit Gold - a made-up Video Reaper style (tools/reaper_kit_selftest.py, a temp folder only)."""
import html
import os

ID = "zz_kit_gold"
HERE = os.path.dirname(os.path.abspath(__file__))
PINK, MINT, CREAM, PLUM = "#FF4FA3", "#3DF2C4", "#FFF1E0", "#1A0B2E"
E = lambda s: html.escape(str(s), quote=True)


def _m():
    from studio import motion as M
    return M


def zz_kit_gold_follow(ctx, t0, dur, src, label="", cam=None):
    """a pink ring on the shot's own clip (a template of the style's own that takes a `cam` - the renderer never fills it)"""
    b = ctx.bg(src, t0, dur, move="none")
    eid = ctx.clip(f'<div class="zzg-ring"></div><div class="zzg-lab">{E(label)}</div><i class="zzg-cam">{E(repr(cam))}</i>', t0, dur, 14)
    ctx.js.append(f'tl.fromTo("#{eid} .zzg-ring",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:0.3,ease:"power3.out"}},{t0 + 0.1:.3f});')
    _m().exit_fade(ctx, f"#{eid}", t0 + dur, d=0.3)
    return b


def zz_kit_gold_title(ctx, t0, dur, text, bg=None):
    """a title over the dimmed footage"""
    if bg:
        b = ctx.bg(bg, t0, dur, move="none")
        ctx.js.append(f'tl.set("#{b}",{{filter:"brightness(.5)"}},{t0:.3f});')
    eid = ctx.clip(f'<div class="zzg-title">{E(text)}</div>', t0, dur, 14)
    ctx.js.append(f'tl.fromTo("#{eid} .zzg-title",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{t0 + 0.2:.3f});')


def zz_kit_gold_stat(ctx, t0, dur, value, label=""):
    """a counting number on the plum stage"""
    eid = ctx.clip(f'<div class="zzg-stage"></div><div class="zzg-num">0</div><div class="zzg-lab">{E(label)}</div>', t0, dur, 12)
    ctx.js.append(f'(function(){{const o={{v:0}};tl.to(o,{{v:{float(value)},duration:1.0,ease:"power2.out",onUpdate:function(){{'
                  f'document.querySelector("#{eid} .zzg-num").textContent=Math.round(o.v).toLocaleString("en-US");}}}},{t0 + 0.2:.3f});}})();')


def zz_kit_gold_info(ctx, t0, dur, title, date=""):
    """an info card lower-left: a date tab + a title (the device a park-in-corner exit is filed on)"""
    eid = ctx.clip(f'<div class="zzg-info"><b>{E(date)}</b><span>{E(title)}</span></div>', t0, dur, 13)
    ctx.js.append(f'tl.fromTo("#{eid} .zzg-info",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},{t0 + 0.1:.3f});')
    _m().exit_fade(ctx, f"#{eid}", t0 + dur, d=0.3)


TEMPLATES = [zz_kit_gold_follow, zz_kit_gold_title, zz_kit_gold_stat, zz_kit_gold_info]
CSS = """
.zzg-ring{position:absolute;left:760px;top:300px;width:400px;height:400px;border:6px solid #FF4FA3;border-radius:50%;box-shadow:0 0 24px #FF4FA3}
.zzg-lab{position:absolute;left:0;width:1920px;top:760px;text-align:center;font-family:'ZzDisp';font-size:64px;color:#FFF1E0}
.zzg-cam{position:absolute;left:20px;top:20px;font-size:14px;color:#3DF2C4}
.zzg-title{position:absolute;left:0;width:1920px;top:450px;text-align:center;font-family:'ZzDisp';font-size:140px;color:#FFF1E0}
.zzg-stage{position:absolute;inset:0;background:radial-gradient(circle at 50% 40%,#3a1a5e,#1A0B2E)}
.zzg-num{position:absolute;left:0;width:1920px;top:380px;text-align:center;font-family:'ZzDisp';font-size:220px;color:#3DF2C4}
.zzg-info{position:absolute;left:80px;bottom:110px;background:#1A0B2E;border:2px solid #FF4FA3;border-radius:14px;padding:14px 26px;
  color:#FFF1E0;font-family:'Mont';font-weight:700;font-size:44px}
.zzg-info b{display:block;font-size:22px;color:#FF4FA3;letter-spacing:.12em}
"""
THEME = {"accent": PINK, "background": PLUM, "hl_h": "100%", "faces": [("ZzDisp", "Anton-Regular.ttf", 400)], "css": CSS}
STYLE = {"name": "Kit Gold", "niche": "GTA 6 news", "tagline": "a made-up test style", "description": "pink rings on a plum stage",
         "templates": ["Follow ring", "Title", "Stat", "Info card"], "formats": ["long"],
         "plan": {"burns": 0, "cuts_only": True, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False},
         "shot_len": "3-5",
         "planner": """STYLE: Kit Gold
- Templates (shot "template"; bg/src default to the shot's own footage):
  {{"type":"zz_kit_gold_follow","label":"<the person's name>"}} a person named on their footage
  {{"type":"zz_kit_gold_title","text":"<2-4 words>"}} a new section
  {{"type":"zz_kit_gold_stat","value":250,"label":"<what it counts>"}} a number
  {{"type":"zz_kit_gold_info","title":"<a place>","date":"<a date>"}} a place and a date
"""}


def demo(hf):
    import shutil
    M = _m()
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(hf)
    ctx = M.Ctx(hf, theme=ID)
    S = lambda f: os.path.join(HERE, "demo_src", f)
    zz_kit_gold_follow(ctx, 0.0, 3.0, S("a.mp4"), "LUCIA")
    zz_kit_gold_title(ctx, 3.0, 3.0, "THE HEIST", bg=S("b.mp4"))
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 6.0))
'''


def make_style(sid, theme_py, files=("ref/ref.mp4",), status="running", extra=None):
    """a made-up style in the temp user_styles folder (its demo clips, a reference, request.json)"""
    d = os.path.join(U.DIR, sid)
    for sub in ("demo_src", "ref", "research"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    for n in ("a.mp4", "b.mp4"):
        shutil.copy(CLIP, os.path.join(d, "demo_src", n))
    shutil.copy(CLIP, os.path.join(d, "ref", "ref.mp4"))
    open(os.path.join(d, "theme.py"), "w", encoding="utf-8").write(theme_py)
    json.dump({"id": sid, "name": sid.replace("_", " ").title(), "niche": "GTA 6 news", "notes": "", "files": list(files),
               "status": status, "stage": "build", "pct": 60, "detail": "", "created": 1763300000.0, "options": {"effort": "full"},
               **(extra or {})}, open(os.path.join(d, "request.json"), "w", encoding="utf-8"), indent=1)
    return d


def load(sid):
    """theme.py as it is now, registered on studio.motion (as the preview and the renderer's process do)"""
    U._LOADED.pop(sid, None)
    mod = U._load(sid)
    M.THEMES[sid] = mod.THEME
    for f in getattr(mod, "TEMPLATES", []) or []:
        setattr(M, f.__name__, f)
    return mod


FILL = ["so", "we", "go", "on", "it", "is", "as", "to"]


def words_for(dur, anchors=()):
    """a filler word every 0.45 s + the anchors [(word, s)] (a template's word / number)"""
    out, t, i = [], 0.2, 0
    while t < dur - 0.3:
        out.append({"w": FILL[i % len(FILL)], "s": round(t, 3), "e": round(t + 0.3, 3)})
        t += 0.45
        i += 1
    for w, s in anchors:
        out = [x for x in out if x.get("anchor") or abs(x["s"] - s) >= 0.3 - 1e-9]
        out.append({"w": w, "s": float(s), "e": round(float(s) + 0.3, 3), "anchor": True})
    return [{k: v for k, v in x.items() if k != "anchor"} for x in sorted(out, key=lambda x: x["s"])]


def project(slug, plan, shots, words, dur, clips=None):
    """projects/<slug>: plan.json, sources.json (a clip / a picture per shot - "_src": "clip" (CLIP or clips[<name>]), "pic", None =
    nothing found), words.json and a silent voice-over"""
    hd = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    MADE.append(hd)
    wav = os.path.join(hd, "voice.wav")
    with wave.open(wav, "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000)
        w_.writeframes(struct.pack("<h", 0) * int(16000 * (dur + 0.5)))
    reg, out = {}, []
    for s in shots:
        s = json.loads(json.dumps(s))
        src = s.pop("_src", "clip")
        plat = s.pop("_plat", "photo")
        if src == "pic" or (isinstance(src, str) and src.lower().endswith((".png", ".jpg"))):
            f = f"media/pic_{s['id']}{os.path.splitext(PIC if src == 'pic' else src)[1]}"
            shutil.copy(PIC if src == "pic" else src, os.path.join(hd, f))
            reg[str(s["id"])] = {"platform": plat, "title": "t", "file": f, "kind": "image", "channel": "Test channel"}
            s.setdefault("kind", "image")
        elif src:
            f = f"media/shot_{s['id']}.mp4"
            shutil.copy(CLIP if src == "clip" else (clips or {}).get(src, src), os.path.join(hd, f))
            reg[str(s["id"])] = {"platform": "youtube", "id": f"x{s['id']}", "title": "t", "channel": "Test channel", "file": f,
                                 "from": 0, "to": 9, "kind": "video"}
            s.setdefault("kind", "video")
        s.setdefault("kind", "video")
        s.setdefault("queries", ["x"])
        s.setdefault("must_show", "x")
        s.setdefault("overlays", [])
        out.append(s)
    json.dump({**plan, "shots": out}, open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"), indent=1)
    json.dump(reg, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"), indent=1)
    json.dump({"words": words, "duration": dur, "audio": wav}, open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    return hd


def build(slug):
    """hf_build.build -> (page, its log)"""
    hd = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
    buf = io.StringIO()
    os.chdir(ROOT)
    with contextlib.redirect_stdout(buf):
        HB.build(slug)
    return open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read(), buf.getvalue()


GPLAN = {"subject": "GTA", "da": {"accent": "#FF4FA3", "background": "#1A0B2E", "text": "#FFFFFF"}, "motion": True,
         "theme": SID_G, "style": SID_G, "cuts_only": True, "burns": 0, "wipes": 0, "glitch": False, "icons": False,
         "money_rain": False, "captions": False}


def gold_page():
    shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_G}_follow", "label": "Lucia"}},
             {"id": 2, "start": 4.0, "template": {"type": f"{SID_G}_title", "text": "The heist"}},
             {"id": 3, "start": 8.0, "_src": "pic"},
             # (2026-11-27, section 1's re-baseline part 2: shot 4 has its own clip - main's no-text-cards fixes since the kit's
             #  base (55d2a1f2 / a84a2a80 / 86a8ccb0 / 3856a85b) hold the shot before's picture under a shot with no footage,
             #  a non-kit change the code before the kit cannot draw; its stat still draws its own plum stage: a card shot)
             {"id": 4, "start": 11.0, "template": {"type": f"{SID_G}_stat", "value": 250, "label": "million"}},
             {"id": 5, "start": 14.0, "template": {"type": f"{SID_G}_info", "title": "Vice City", "date": "MAY 26"}},
             {"id": 6, "start": 17.5}]
    project("_rkt_gold", GPLAN, shots, words_for(21.0, [("Lucia", 1.2), ("heist", 4.9), ("250", 11.6), ("Vice", 15.0)]), 21.0)
    page, _log = build("_rkt_gold")
    return norm(page)


FIND_Q = ("ring that follows a face", "brackets around a moving car", "spotlight on a subject", "line chart that draws itself",
          "gantt timeline bars", "paper card with a shadow", "park in the corner", "neon figure", "neon line icons")


def gold_find():
    out = {}
    for q in FIND_Q:
        with contextlib.redirect_stdout(io.StringIO()):
            rows = RB.find(SID_G, q, 8, frames=False)
        out[q] = [[x["key"], x["score"]] for x in rows]
    buf = io.StringIO()
    real = RB.find
    RB.find = lambda sid, what, n=8, frames=True: real(sid, what, n, frames=False)
    try:
        with contextlib.redirect_stdout(buf):
            with contextlib.suppress(SystemExit):
                RB._cli_find(SID_G, "ring that follows a face", 4)
    finally:
        RB.find = real
    out["_cli"] = norm(buf.getvalue())
    return json.dumps(out, indent=1, sort_keys=True, ensure_ascii=False)


def gold_catalog():
    mod = load(SID_G)
    return norm(PG._style_catalog(dict(mod.STYLE, id=SID_G, user=True)))


def gold_check():
    r = U.read(SID_G)
    with contextlib.redirect_stdout(io.StringIO()):
        c, p = R.check(r, need_preview=False), R.precision(r)
    return norm(json.dumps({"check": c, "precision": p}, indent=1, ensure_ascii=False))


def gold_borrow():
    rows = []
    for a in (["borrow", SID_G, "kit:track_ring", "--as", f"{SID_G}_face_ring"], ["borrow", SID_G, "--list"],
              ["borrow", SID_G, "--drop", f"{SID_G}_face_ring"], ["borrow", SID_G, "kit:park", "--as", f"{SID_G}_info_park"]):
        code, out = run(*a)
        rows.append([a[2:], code, norm(out)])
    return json.dumps(rows, indent=1, ensure_ascii=False)


def gold_show():
    code, out = run("show", SID_G)
    return norm(out)


def gold_motion():
    names = sorted(n for n, f in vars(M).items() if callable(f) and not n.startswith("_")
                   and getattr(f, "__module__", "") != "studio.scenes"    # (RI phase 3: the scenes' interpreter, not the kit's;
                   and not str(getattr(f, "__module__", "")).startswith("studio.gtaui."))   # 2026-11-27: nor a GTA UI device)
    return json.dumps({"callables": names, "themes": sorted(M.THEMES)}, indent=1)


SID_O = "zz_kit_own"


def gold_match():
    """(2026-11-17, the review of the fast-track, finding 1) a style of ONLY its own templates whose MATCH.md writes '<name>: OFF - tool
    limit: <why>' (and one without its why): its precision, show and done - both switches off, the text the code before the kit gave
    (a tool limit is an OPEN kit's / Designer's only: locked, neither is ever named). Made here and removed again (the last view)"""
    d = make_style(SID_O, THEME_GOLD.replace(SID_G, SID_O))
    json.dump({"devices": [{"name": "follow ring", "template": f"{SID_O}_follow", "ref": "ref@1.0", "seen": ["ref@1.0", "ref@5.0"],
                            "ours": 1.0, "dur": 0.3},
                           {"name": "title", "template": f"{SID_O}_title", "ref": "ref@3.0", "seen": ["ref@3.0", "ref@7.0"], "ours": 3.2,
                            "dur": 0.4}],
               "helpers": {f"{SID_O}_stat": "the same device as the title", f"{SID_O}_info": "the same device as the title"}},
              open(os.path.join(d, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(d, "research", "MATCH.md"), "w", encoding="utf-8").write(
        "- follow ring: OFF - tool limit: the studio cannot draw their thin double ring yet\n- title: OFF - tool limit\n")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            p = R.precision(U.read(SID_O))
        out = {"precision": p, "show": run("show", SID_O), "done": run("done", SID_O)}
    finally:
        U._LOADED.pop(SID_O, None)
        shutil.rmtree(d, ignore_errors=True)
    return norm(json.dumps(out, indent=1, ensure_ascii=False))


GOLDEN = (("page.html", gold_page), ("catalog.txt", gold_catalog), ("find.json", gold_find), ("check.json", gold_check),
          ("borrow.json", gold_borrow), ("show.txt", gold_show), ("motion.json", gold_motion), ("match.json", gold_match))

make_style(SID_G, THEME_GOLD)
os.makedirs(os.path.join(U.DIR, SID_G, "research"), exist_ok=True)
json.dump({"devices": [{"name": "follow ring", "template": f"{SID_G}_follow", "ref": "ref@1.0", "seen": ["ref@1.0", "ref@5.0"], "ours": 1.0,
                        "dur": 0.3},
                       {"name": "title", "template": f"{SID_G}_title", "ref": "ref@3.0", "seen": ["ref@3.0", "ref@7.0"], "ours": 3.2,
                        "dur": 0.4}],
           "helpers": {f"{SID_G}_stat": "the same device as the title", f"{SID_G}_info": "the same device as the title"}},
          open(os.path.join(U.DIR, SID_G, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
load(SID_G)

if WRITE:
    print(f"--write-golden --from {BASE[:9]}: the views of the code before the kit, rebuilt in this tree" if BASE else
          "--write-golden: the views of the code as it is now (run it on the code BEFORE the kit, before any edit)")
    for name, fn in GOLDEN:
        gold(name, fn())
    if BASE and GOLD_OUT:                                      # (section 1's child: what it ran, for the parent to check)
        with open(os.path.join(GOLD_OUT, "_base.json"), "w", encoding="utf-8") as _f:
            json.dump({"base": BASE, "served": sorted(n for n, v in BASE_MODS.items() if v[1] is not None),
                       "hidden": sorted(n for n, v in BASE_MODS.items() if v[1] is None), "other": BASE_OTHER, "preloaded": PRELOADED,
                       "served_ok": all(getattr(sys.modules[n], "__rkt_base__", None) == BASE for n, v in BASE_MODS.items()
                                        if v[1] is not None and n in sys.modules),
                       "kit_here": RK is not None}, _f, indent=1)
    elif BASE:
        open(os.path.join(GOLD, "FROM"), "w", encoding="utf-8", newline="\n").write(BASE + "\n")
        print(f"  ++  FROM = {BASE}")
    print("done")
    if not KEEP:
        for d in MADE:
            shutil.rmtree(d, ignore_errors=True)
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0)


# ================================================================================================ 1. the switch off = identical
def before_views():
    """(the views {name: text} of the code before the kit rebuilt at test time in this tree from its base, proof {base, how, served,
    hidden, other, preloaded, served_ok, golden_from}) - a child of this selftest; (None, proof with why) when it cannot be"""
    base, how = base_ref()
    if not base:
        return None, {"how": how, "why": "the code before the kit cannot be rebuilt here - the golden copies instead"}
    out = os.path.join(TMP, "before")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "reaper_kit_selftest.py"), "--write-golden", "--from", base,
                        "--golden-dir", out], cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace", timeout=1800,
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    try:
        proof = json.load(open(os.path.join(out, "_base.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None, {"base": base, "how": how, "why": f"its rebuild stopped ({((r.stdout or '') + (r.stderr or ''))[-400:]!r})"}
    proof["how"] = how
    with contextlib.suppress(OSError):
        proof["golden_from"] = open(os.path.join(GOLD, "FROM"), encoding="utf-8").read().strip()
    views = {}
    for name, _fn in GOLDEN:
        try:
            views[name] = open(os.path.join(out, name), encoding="utf-8").read()
        except OSError:
            views[name] = None
    return views, proof


def s1_identical():
    if RK is not None:                                         # (the shipped module: locked, and no tester's switch in this process)
        ok(RK.unlocked() is False, "this run starts with the whole kit locked (UNLOCKED False - forced at the top, it ships True since "
                                   "2026-11-27 -, no YTA_REAPKIT_UNLOCK)")
        try:                                                   # 2026-11-17: the followers' own switch - BOTH off below
            fo = [RK.unlocked(d) for d in ("track_ring", "track_bracket", "track_spot", "park")]
        except TypeError:                                      # (the code before the split: one switch for every device)
            fo = None
        ok(fo == [True] * 4 and getattr(RK, "FOLLOW_UNLOCKED", None) is True,     # (2026-11-17: the followers' unlock - they ship open)
           f"... its followers + park OPEN as shipped (FOLLOW_UNLOCKED True since 2026-11-17): every view below is built with BOTH "
           f"switches off - the selftest's unlocked(False), a future lock ({fo})")
    # 2026-11-16 review: golden copies written once from 8498f6c went stale the moment main moved on (its Ken Burns tilt / pan changed
    # a still's page) - merged or rebased, this check failed on a renderer change that was never the kit's. The code before the kit is
    # now rebuilt at test time IN THIS TREE from its base (where this branch left main): every module that differs from it is run as
    # the base has it, a module the base does not have is hidden - so the two views differ by the kit alone
    bv = globals().get("before_views")
    got, proof = bv() if bv else (None, {"why": "nothing rebuilds the code before the kit at test time (the golden copies only)"})
    ok(got is not None and not proof.get("preloaded") and not proof.get("other") and proof.get("served_ok") is True,
       f"the code before the kit is rebuilt at test time in this tree from its base {proof.get('base', '?')[:9]} ({proof.get('how')}): "
       f"{len(proof.get('served') or [])} module(s) as the base has them {proof.get('served')}, {len(proof.get('hidden') or [])} the base "
       f"does not have hidden {proof.get('hidden')}" + (f" - {proof.get('why')}" if proof.get("why") else "")
       + (f" - NOT rebuilt: {proof.get('other') or proof.get('preloaded')}" if proof.get("other") or proof.get("preloaded") else ""))
    if got is not None and proof.get("golden_from") and proof["golden_from"] == proof.get("base"):
        same = [n for n, _f in GOLDEN if got.get(n) is not None and got.get(n) == gold(n)]
        ok(len(same) == len(GOLDEN), f"... the views it rebuilds from {proof['base'][:9]} ARE the golden copies written from a real checkout "
                                     f"of it ({len(same)} of {len(GOLDEN)}: {[n for n, _f in GOLDEN if n not in same]} differ)")
    for name, fn in GOLDEN:
        want = got.get(name) if got is not None else gold(name)
        with (unlocked(False) if RK is not None else contextlib.nullcontext()):   # (2026-11-17: BOTH off - the followers ship open)
            now = fn()
        ok(want is not None and now == want, f"switch off: {name} is byte for byte the code before the kit's"
           + ("" if now == want else f" - {first_diff(want, now)}"))


# ================================================================================================ the kit fixture (a style that uses it)
SID_K = "zz_kit_test"
PINK, TEAL, CREAM, NIGHT = "#FF2D95", "#2EE6D6", "#FFF3E6", "#140A24"
THEME_KIT = '''"""Kit Test - a made-up Video Reaper style that uses the Reaper kit (tools/reaper_kit_selftest.py, a temp folder only)."""
import html
import os

ID = "zz_kit_test"
HERE = os.path.dirname(os.path.abspath(__file__))
PINK, TEAL, CREAM, NIGHT = "#FF2D95", "#2EE6D6", "#FFF3E6", "#140A24"
ACCENT = PINK
E = lambda s: html.escape(str(s), quote=True)


def _m():
    from studio import motion as M
    return M


def zz_kit_test_title(ctx, t0, dur, text, bg=None):
    """a big cream title over the dimmed footage"""
    if bg:
        b = ctx.bg(bg, t0, dur, move="none")
        ctx.js.append(f'tl.set("#{b}",{{filter:"brightness(.45)"}},{t0:.3f});')
    eid = ctx.clip(f'<div class="zzk-title">{E(text)}</div>', t0, dur, 14)
    ctx.js.append(f'tl.fromTo("#{eid} .zzk-title",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{t0 + 0.15:.3f});')
    _m().exit_fade(ctx, f"#{eid}", t0 + dur, d=0.3)


def zz_kit_test_info(ctx, t0, dur, title, date=""):
    """an info card lower-left: a pink date tab + a cream title on the night card"""
    eid = ctx.clip(f'<div class="zzk-info"><b>{E(date)}</b><span>{E(title)}</span></div>', t0, dur, 13)
    ctx.js.append(f'tl.fromTo("#{eid} .zzk-info",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},{t0 + 0.1:.3f});')
    _m().exit_fade(ctx, f"#{eid}", t0 + dur, d=0.3)


TEMPLATES = [zz_kit_test_title, zz_kit_test_info]
CSS = """
.zzk-title{position:absolute;left:0;width:1920px;top:430px;text-align:center;font-family:'ZzkDisp';font-weight:400;font-size:150px;color:#FFF3E6;
  text-shadow:0 0 30px #FF2D95}
.zzk-info{position:absolute;left:80px;top:830px;width:520px;height:140px;background:#140A24;border:3px solid #FF2D95;border-radius:16px;
  padding:16px 26px;color:#FFF3E6;font-family:'Mont';font-weight:700;font-size:44px}
.zzk-info b{display:block;font-size:22px;color:#2EE6D6;letter-spacing:.12em}
.zzk-chip{color:#2EE6D6;border:2px solid #2EE6D6}.zzk-glow{box-shadow:0 0 22px #FF2D95}
"""
THEME = {"accent": ACCENT, "background": NIGHT, "hl_h": "100%", "faces": [("ZzkDisp", "Anton-Regular.ttf", 400)], "css": CSS}
STYLE = {"name": "Kit Test", "niche": "GTA 6 news", "tagline": "a made-up test style", "description": "pink neon on a night stage",
         "templates": ["Title", "Info card"], "formats": ["long"],
         "plan": {"burns": 0, "cuts_only": True, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False},
         "shot_len": "3-5",
         "planner": """STYLE: Kit Test
- Templates (shot "template"; bg/src default to the shot's own footage):
  {{"type":"zz_kit_test_title","text":"<2-4 words>"}} a new section
  {{"type":"zz_kit_test_info","title":"<a place>","date":"<a date>"}} a place and a date
"""}


def demo(hf):
    import shutil
    M = _m()
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(hf)
    ctx = M.Ctx(hf, theme=ID)
    S = lambda f: os.path.join(HERE, "demo_src", f)
    zz_kit_test_title(ctx, 0.0, 3.0, "KIT TEST", bg=S("a.mp4"))
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 3.0))
'''


@contextlib.contextmanager
def unlocked(on=True):
    """the kit opened (or locked) in this process for a block: the module flag, as a tester's switch would - locked = the tester's
    switch read as off too (2026-11-16 review: a .env line YTA_REAPKIT_UNLOCK=1 beat the flag)"""
    old, old_sw, old_f = RK.UNLOCKED, RK._switch, getattr(RK, "FOLLOW_UNLOCKED", None)
    RK.UNLOCKED = on
    if not on:
        RK._switch = lambda name: False
        if old_f is not None:                                  # (2026-11-17: locked = the followers' own switch off too)
            RK.FOLLOW_UNLOCKED = False
    try:
        yield
    finally:
        RK.UNLOCKED, RK._switch = old, old_sw
        if old_f is not None:
            RK.FOLLOW_UNLOCKED = old_f


def both_off(fn):
    """(2026-11-17, the followers' unlock) a SWITCH OFF section runs with BOTH switches off - the selftest's unlocked(False): the
    followers + park ship open now, so "locked" is a future lock's state, made here"""
    def run_():
        with unlocked(False):
            fn()
    run_.__name__, run_.__doc__ = fn.__name__, fn.__doc__
    return run_


def kit_style(sid=SID_K, devices=None):
    """a fresh made-up style (no KIT block yet) + its devices.json"""
    d = os.path.join(U.DIR, sid)
    shutil.rmtree(d, ignore_errors=True)
    make_style(sid, THEME_KIT.replace("zz_kit_test", sid))
    json.dump(devices or {"devices": [{"name": "title", "template": f"{sid}_title", "ref": "ref@1.0", "seen": ["ref@1.0", "ref@5.0"],
                                      "ours": 1.0, "dur": 0.4},
                                     {"name": "info card", "template": f"{sid}_info", "ref": "ref@2.0", "seen": ["ref@2.0", "ref@6.0"],
                                      "ours": 2.0, "dur": 0.35}],
                         "one_offs": [{"name": "face ring", "seen": ["ref@4.0"], "why": "a ring around a face, once in this video"}]},
              open(os.path.join(d, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    return d


def kit_add(device, what, *more, sid=SID_K):
    return run("borrow", sid, f"kit:{device}", "--as", f"{sid}_{what}", *more)


def theme_txt(sid=SID_K):
    return open(os.path.join(U.DIR, sid, "theme.py"), encoding="utf-8").read()


def devices(sid=SID_K):
    return json.load(open(os.path.join(U.DIR, sid, "research", "devices.json"), encoding="utf-8"))


def page_of(call, theme=SID_K, total=6.0, hf=None):
    """(hf folder, its html, ctx) of one template call on a fresh page"""
    hf = hf or tempfile.mkdtemp(prefix="pg_", dir=TMP)
    ctx = M.Ctx(hf, theme=theme)
    call(ctx)
    html = M.page(ctx, total)
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(html)
    return hf, html, ctx


_TW = re.compile(r'tl\.(fromTo|to|set)\("#([\w-]+)(?:\s[^"]*)?",(\{[^{}]*\})(?:,(\{[^{}]*\}))?,(-?[\d.]+)\)')


def tweens(js, eid):
    """[(kind, start, from, to)] of the tweens on #eid itself (its whole selector "#eid"), in page order; values as floats / strings"""
    out = []
    for m in re.finditer(r'tl\.(fromTo|to|set)\("#' + re.escape(eid) + r'",(\{[^{}]*\})(?:,(\{[^{}]*\}))?,(-?[\d.]+)\)', js):
        kind, a, b, at = m.group(1), m.group(2), m.group(3), float(m.group(4))
        frm, to = (_obj(a), _obj(b)) if kind == "fromTo" else ({}, _obj(a))
        out.append((kind, at, frm, to))
    return out


def _obj(s):
    out = {}
    for k, v in re.findall(r'([\w"-]+)\s*:\s*("[^"]*"|-?[\d.]+)', s or ""):
        k = k.strip('"')
        out[k] = v.strip('"') if v.startswith('"') else float(v)
    return out


def ids_with(html, cls):
    """the ids of the elements whose class list starts with cls (the kit's moving element: the ring, the bracket box, the spot)"""
    return re.findall(r'<\w+ id="([\w-]+)" class="' + re.escape(cls) + r'(?=[\s"])', html)


_CLIPS = {}


def clips():
    """the synthetic tracking clips (made once, on first use)"""
    if _CLIPS:
        return _CLIPS
    D = os.path.join(TMP, "trk")
    os.makedirs(D, exist_ok=True)
    _CLIPS["face"] = make_clip(os.path.join(D, "face.mp4"), face_frame([lambda t: 0.25 + 0.5 * t / 4.0], (0.45,), 120), 4.0)
    _CLIPS["still_face"] = make_clip(os.path.join(D, "still_face.mp4"), face_frame([0.5], (0.45,), 120), 3.0)
    _CLIPS["leave"] = make_clip(os.path.join(D, "leave.mp4"), face_frame([lambda t: 0.6 + 0.175 * t], (0.45,), 120), 4.0)
    _CLIPS["two"] = make_clip(os.path.join(D, "two.mp4"), face_frame([0.28, 0.72], (0.45,), 110), 2.0)
    _CLIPS["car"] = make_clip(os.path.join(D, "car.mp4"), car_frame(lambda t: 0.2 + 0.15 * t), 4.0)
    _CLIPS["pan"] = make_clip(os.path.join(D, "pan.mp4"), car_frame(lambda t: 0.5, shift=lambda t: 120.0 * t), 4.0)
    _CLIPS["static"] = make_clip(os.path.join(D, "static.mp4"), car_frame(lambda t: 0.3), 3.0)
    im = Image.fromarray(_room(1280, 720))
    draw_face(im, 0.4 * 1280, 0.45 * 720, 240)
    im = im.filter(ImageFilter.GaussianBlur(2.0))
    _CLIPS["face_pic"] = os.path.join(D, "face_pic.jpg")
    im.save(_CLIPS["face_pic"], quality=92)
    return _CLIPS


def at_t(tr, t):
    """the track's sample nearest to t (s after its start) -> [t, cx, cy, w, h] | None"""
    ss = tr.get("samples") or []
    return min(ss, key=lambda s: abs(s[0] - t)) if ss else None


def lost_clip(secs):
    """(2026-11-16 review) a drawn face on the clip's first `secs` s only, then the empty room: a subject lost right after its cut"""
    p = os.path.join(TMP, "trk", f"lost_{int(round(secs * 100)):03d}.mp4")
    if not os.path.isfile(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        make_clip(p, face_frame([lambda t: 0.5 if t < secs else None], (0.45,), 120), 4.0)
    return p


# ------------------------------------------------------------------------------------------------ the page's timeline, played by GSAP
# 2026-11-16 review: a page can be right in its HTML and wrong on screen (two fromTo on one property - GSAP renders a fromTo's start
# values the moment it is made, so the LAST one made sat on the element until the first one started). The kit's own timeline played
# in node by the vendored GSAP (library/vendor/gsap-3.14.2), seeked the way the HyperFrames runtime seeks a frame (its gsap adapter:
# pause, t + 1 ms, then t) - every frame in order (a render) and each frame by itself (a render worker that starts there).
GSAP = os.path.join(ROOT, "library", "vendor", "gsap-3.14.2", "gsap.min.js")
GSAP_RUN = r'''
const fs = require("fs");
const {gsap} = require(process.argv[2]);
const spec = JSON.parse(fs.readFileSync(0, "utf8"));
function run(times) {
  const tl = gsap.timeline({paused: true}), objs = {};
  const T = s => typeof s !== "string" ? s : (objs[s] || (objs[s] = Object.assign({opacity: 1, x: 0, y: 0, scale: 1, rotation: 0},
                                                                                  spec.init[s] || {})));
  const P = {fromTo: (s, a, b, p) => tl.fromTo(T(s), a, b, p), to: (s, a, p) => tl.to(T(s), a, p), set: (s, a, p) => tl.set(T(s), a, p)};
  const G = {set: (s, a) => gsap.set(T(s), a)};
  const doc = {querySelector: () => ({textContent: "", style: {}}), querySelectorAll: () => []};
  new Function("tl", "gsap", "document", "window", spec.js)(P, G, doc, {});
  const out = [];
  for (const t of times) {
    tl.pause(); tl.totalTime(t + 0.001, true); tl.totalTime(t, false);
    out.push(spec.probes.map(([s, k]) => { const v = T(s)[k]; return typeof v === "number" ? v : parseFloat(v); }));
  }
  return out;
}
const seq = run(spec.times);
const cold = spec.times.map(t => run([t])[0]);
process.stdout.write(JSON.stringify({seq, cold}));
process.exit(0);
'''


def inline(html, sel):
    """the inline opacity / stroke-dashoffset of the element a selector names ("#id" or "#id .cls": its first .cls) -> {prop: value}"""
    m = re.fullmatch(r"#([\w-]+)(?:\s+\.([\w-]+))?", sel)
    i = html.find(f'id="{m.group(1)}"') if m else -1
    if i < 0:
        return {}
    if m.group(2):
        tag = re.compile(r'<[^<>]*\bclass="' + re.escape(m.group(2)) + r'(?=[\s"])[^<>]*>').search(html, i)
    else:
        tag = re.compile(r"<[^<>]*>").search(html, html.rfind("<", 0, i))
    st = re.search(r'style="([^"]*)"', tag.group(0)) if tag else None
    out = {}
    for prop, key in (("opacity", "opacity"), ("stroke-dashoffset", "strokeDashoffset")):
        v = re.search(r"(?:^|;)\s*" + prop + r"\s*:\s*(-?[\d.]+)", st.group(1)) if st else None
        if v:
            out[key] = float(v.group(1))
    return out


def gsap_play(js, html, probes, times):
    """the page's timeline played by GSAP -> {"seq": [[value per probe] per time], "cold": [...]} (probes: [(selector, property)])"""
    runner = os.path.join(TMP, "gsap_run.js")
    if not os.path.isfile(runner):
        open(runner, "w", encoding="utf-8").write(GSAP_RUN)
    spec = {"js": js, "init": {s: inline(html, s) for s, _k in probes}, "probes": [list(p) for p in probes], "times": list(times)}
    r = subprocess.run(["node", runner, GSAP], input=json.dumps(spec), capture_output=True, encoding="utf-8", errors="replace",
                       timeout=120)
    if r.returncode:
        raise RuntimeError(f"node: {r.stderr[-400:]}")
    return json.loads(r.stdout)


def frames(a, b, fps=30):
    n = max(1, int(round((b - a) * fps)))
    return [round(a + k * (b - a) / n, 4) for k in range(n + 1)]


# ================================================================================================ 0. the switch
def s0_switch():
    ok(RK is not None, "studio/reapkit.py exists (the Reaper kit)")
    src = open(os.path.join(ROOT, "studio", "reapkit.py"), encoding="utf-8").read()
    ok(re.search(r"^UNLOCKED = True\b", src, re.M) is not None and re.search(r"^UNLOCKED = False\b", src, re.M) is None
       and SHIPPED_KIT is True,
       f"the shipped studio/reapkit.py is UNLOCKED (UNLOCKED = True - ON since 2026-11-27, the owner's 'switch everything on'; this "
       f"run imported {SHIPPED_KIT}) - every section below starts from the whole kit locked, as written")
    env = {k: v for k, v in os.environ.items() if k != "YTA_REAPKIT_UNLOCK"}
    dot = os.path.join(TMP, "dot.env")
    open(dot, "w").write("# a test .env\nYTA_SOMETHING=1\n")
    env["YTA_NETPROXY_ENV"] = dot
    ship = "from studio import reapkit as K; print(K.unlocked(), K.UNLOCKED, K.SWITCH)"
    rs = subprocess.run([sys.executable, "-c", ship], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    ok(rs.stdout.strip() == "True True YTA_REAPKIT_UNLOCK", f"as shipped - a fresh process with no switch anywhere (a member's PC): the "
                                                             f"whole kit open ({rs.stdout.strip()!r} {rs.stderr[-200:]!r})")
    probe = "from studio import reapkit as K; K.UNLOCKED = False; print(K.unlocked(), K.UNLOCKED, K.SWITCH)"   # (a future lock)
    r0 = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    ok(r0.stdout.strip() == "False False YTA_REAPKIT_UNLOCK", f"locked (UNLOCKED False in it - a future lock), no switch anywhere: "
                                                               f"locked ({r0.stdout.strip()!r} {r0.stderr[-200:]!r})")
    r1 = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=dict(env, YTA_REAPKIT_UNLOCK="1"), capture_output=True, text=True,
                        timeout=120)
    ok(r1.stdout.strip().startswith("True False"), f"the tester's YTA_REAPKIT_UNLOCK=1 in the environment opens it ({r1.stdout.strip()!r})")
    open(dot, "w").write("YTA_REAPKIT_UNLOCK=yes\n")
    r2 = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    ok(r2.stdout.strip().startswith("True False"), f"... and as a .env line (read now, like cloud.unlocked) ({r2.stdout.strip()!r})")
    open(dot, "w").write("YTA_REAPKIT_UNLOCK=0\n")
    r3 = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=dict(env, YTA_REAPKIT_UNLOCK="1"), capture_output=True, text=True,
                        timeout=120)
    ok(r3.stdout.strip().startswith("False"), f"a .env line 0 wins over the environment (the PC switches' rule) ({r3.stdout.strip()!r})")
    with unlocked(True):
        ok(RK.unlocked() is True, "the module flag alone opens it (UNLOCKED = True: as shipped since the release, 2026-11-27)")
    ok(RK.unlocked() is False, "... and closed again here")
    names = set(RK.DEVICES)
    ok({"track_ring", "track_bracket", "track_spot", "line_chart", "gantt", "paper_card", "park", "neon_figure", "icon_tiles"} <= names,
       f"the kit's devices: {sorted(names)}")
    # 2026-11-16 review: the tester's own .env line YTA_REAPKIT_UNLOCK=1 (the report tells the tester to put it there) opened the kit
    # inside this selftest - it only took the switch out of the environment, and netproxy reads this checkout's .env first
    from studio import netproxy as NPX
    npe = globals().get("NP_ENV")
    body = open(npe, "rb").read() if npe and os.path.isfile(npe) else b""
    ok(bool(npe) and os.environ.get("YTA_NETPROXY_ENV") == npe and NPX.ENV_FILE == npe and os.path.dirname(npe) == TMP
       and b"YTA_REAPKIT_UNLOCK" not in body and b"YTA_REAPER_P3_UNLOCK" not in body,
       f"this selftest reads a COPY of this PC's .env without its YTA_REAPKIT_UNLOCK / YTA_REAPER_P3_UNLOCK lines (YTA_NETPROXY_ENV: "
       f"itself and every process "
       f"it starts) - a tester's switch there never opens the kit in it ({NPX.ENV_FILE})")
    fake = os.path.join(TMP, "pc_switch_on.env")
    open(fake, "w", encoding="utf-8").write("# a tester's .env\nYTA_REAPKIT_UNLOCK=1\nYTA_SOMETHING_ELSE=7\n")
    pr = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "reaper_kit_selftest.py"), "--probe-lock"], cwd=ROOT,
                        env=dict(env, YTA_NETPROXY_ENV=fake, PYTHONIOENCODING="utf-8"), capture_output=True, encoding="utf-8",
                        errors="replace", timeout=300)
    ok(pr.stdout.strip() == "LOCKED OPEN 7", f"a fresh selftest process on a PC whose .env says YTA_REAPKIT_UNLOCK=1 starts with the "
                                             f"whole kit LOCKED (it locks it at its top - the kit ships open since 2026-11-27 - and the "
                                             f".env line never reopens it) - its followers + park open only because they ship open "
                                             f"(2026-11-17) -, "
                                             f"the .env's other lines kept ({pr.stdout.strip()!r} {pr.stderr[-200:]!r})")
    sw = os.path.join(TMP, "switch_on.env")
    open(sw, "w", encoding="utf-8").write("YTA_REAPKIT_UNLOCK=1\n")
    old_env, on_, off_ = NPX.ENV_FILE, None, None
    NPX.ENV_FILE = sw
    try:
        on_ = RK.unlocked()
        with unlocked(False):
            off_ = RK.unlocked()
    finally:
        NPX.ENV_FILE = old_env
    ok(on_ is True and off_ is False, f"unlocked(False) locks the kit even where a .env line says YTA_REAPKIT_UNLOCK=1 ({on_} -> {off_})")
    ok(RK.SWITCH not in RK.LOCKED_MSG and "UNLOCK" not in RK.LOCKED_MSG.upper() and "locked" in RK.LOCKED_MSG.lower(),
       f"LOCKED_MSG (it reaches a member's build log) never names the tester's switch ({RK.LOCKED_MSG!r})")


# ================================================================================================ 1b. a style with kit picks, locked
@both_off                                                      # (2026-11-17: the followers ship open - "locked" = both switches off)
def s1b_locked_style():
    kit_style()
    with unlocked(True):
        c1, o1 = kit_add("track_ring", "face_ring", "--name", "face ring")
        c2, o2 = kit_add("line_chart", "chart")
    ok(c1 == 0 and c2 == 0, f"(fixture) two kit picks filed while a tester had it open ({c1} {o1[-200:]!r} / {c2} {o2[-200:]!r})")
    mod = load(SID_K)
    own = THEME_KIT.split('"planner": """')[1].split('"""')[0]
    ok(mod.STYLE["planner"] == own, "locked: STYLE's planner text is the style's own - no kit line, so no planner ever places one")
    shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_face_ring", "label": "Lucia"}},
             {"id": 2, "start": 3.5, "template": {"type": f"{SID_K}_chart", "points": [["2024", 10], ["2025", 30]]}},
             {"id": 3, "start": 6.5, "template": {"type": f"{SID_K}_title", "text": "The end"}},
             {"id": 4, "start": 9.5}]
    plan = dict(GPLAN, theme=SID_K, style=SID_K)
    words = words_for(12.0, [("Lucia", 1.4), ("2025", 4.4), ("end", 7.2)])
    project("_rkt_locked", plan, shots, words, 12.0, clips={"clip": CLIP})
    p1, log1 = build("_rkt_locked")
    bare = [dict(s, template=None) if s["id"] in (1, 2) else s for s in shots]
    for s in bare:
        if s.get("template") is None:
            s.pop("template", None)
    project("_rkt_locked", plan, bare, words, 12.0, clips={"clip": CLIP})
    p2, log2 = build("_rkt_locked")
    ok(p1 == p2, "locked: a plan that uses kit templates builds the SAME page as that plan without them (hf_build's skip: no element, "
                 "no sound, the shot keeps its footage)" + ("" if p1 == p2 else f" - {first_diff(p2, p1)}"))
    ok(f"{SID_K}_face_ring skipped" in log1 and "locked" in log1, "... and the build log says why (locked)")
    r = U.read(SID_K)
    with contextlib.redirect_stdout(io.StringIO()):
        probs = R.check(r, need_preview=False)
    ok(any(f"{SID_K}_face_ring" in p and "locked" in p for p in probs), f"locked: check (and so done) says the kit picks are locked "
                                                                       f"({[p[:120] for p in probs]})")
    said = [x for x in log1.splitlines() + probs if RK.SWITCH in x or "UNLOCK" in x.upper()]
    ok(not said, f"locked: the build log and check never name the tester's switch (a member's Claude reads them and fixes what they "
                 f"say) ({said[:2]})")
    with contextlib.redirect_stdout(io.StringIO()):
        rows = RB.find(SID_K, "ring that follows a face", 8, frames=False)
    ok(not any(str(x.get("key", "")).startswith("kit:") for x in rows) and RK.find("ring that follows a face") == [],
       "locked: the catalog search has no kit row")
    code, out = run("borrow", SID_K, "--list")
    ok(code == 0 and f"{SID_K}_face_ring" in out and "locked" in out, f"locked: --list still shows the picks, said locked ({out[-300:]!r})")
    code, out = run("borrow", SID_K, "--drop", f"{SID_K}_chart")
    ok(code == 0 and f"{SID_K}_chart" not in theme_txt(), f"locked: --drop still works (never lock the way out) ({out[-200:]!r})")
    code, out = kit_add("gantt", "gantt")
    ok(code != 0 and "no animation 'kit:gantt' on this PC" in out, f"locked: borrow kit:<device> gives the old answer ({out[-200:]!r})")


# ================================================================================================ 1c. the kit called directly, locked
SID_D = "zz_kit_direct"
DIRECT_ADD = '''

from studio import reapkit as _RK  # noqa: E402 - the style's OWN templates call the kit themselves (no KIT block)


def zz_kit_direct_chart(ctx, t0, dur, title="Players"):
    """the style's own chart, drawn with the kit's line_chart"""
    _RK.line_chart(ctx, t0, dur, [["2024", 10], ["2025", 30]], title=title)


def zz_kit_direct_card(ctx, t0, dur, title, date=""):
    """the style's own info card that parks itself in a corner with the kit's park_js"""
    eid = ctx.clip(f'<div class="zzk-info"><b>{E(date)}</b><span>{E(title)}</span></div>', t0, dur, 13, style="transform-origin:0 0")
    _RK.park_js(ctx, f"#{eid}", [80, 830, 520, 140], t0 + max(0.6, dur - 1.0), "tl")


TEMPLATES = TEMPLATES + [zz_kit_direct_chart, zz_kit_direct_card]
'''


@both_off                                                      # (2026-11-17: the followers ship open - "locked" = both switches off)
def s1c_direct():
    """2026-11-16 review: only template()'s wrappers asked the lock - a style's own theme.py that imported the kit and called
    line_chart / park_js itself (the docstrings invited it for park_js) drew them on a locked PC, and check / done said nothing"""
    calls = {"track_ring": lambda c: RK.track_ring(c, 0.0, 2.0, os.path.join(TMP, "nope.mp4")),
             "track_bracket": lambda c: RK.track_bracket(c, 0.0, 2.0, os.path.join(TMP, "nope.mp4")),
             "track_spot": lambda c: RK.track_spot(c, 0.0, 2.0, os.path.join(TMP, "nope.mp4")),
             "line_chart": lambda c: RK.line_chart(c, 0.0, 2.0, [["a", 1], ["b", 2]]),
             "gantt": lambda c: RK.gantt(c, 0.0, 2.0, [["a", 2020, 2021]]),
             "paper_card": lambda c: RK.paper_card(c, 0.0, 2.0, "Memo"),
             "neon_figure": lambda c: RK.neon_figure(c, 0.0, 2.0),
             "icon_tiles": lambda c: RK.icon_tiles(c, 0.0, 2.0, ["car"]),
             "park_js": lambda c: RK.park_js(c, "#x", [0, 0, 400, 200], 1.0),
             "look": lambda c: RK.look(SID_G)}
    drew = []
    with unlocked(False):
        for n_, call in calls.items():
            c = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    call(c)
                drew.append(f"{n_}: no error")
            except ValueError as e:
                if "locked" not in str(e).lower() or c.els or c.js:
                    drew.append(f"{n_}: {str(e)[:70]}")
            except Exception as e:                             # noqa: BLE001
                drew.append(f"{n_}: {type(e).__name__}")
    ok(not drew, f"locked: EVERY drawing entry of the kit asks the lock itself (the devices, park_js, look) - ValueError, nothing drawn "
                 f"({drew})")
    src = open(os.path.join(ROOT, "studio", "reapkit.py"), encoding="utf-8").read()
    ok("park_js() in its own theme.py" not in src and "call it from theme.py" not in src,
       "no docstring invites a style's own theme.py to call the kit itself while it is locked")
    d = os.path.join(U.DIR, SID_D)
    shutil.rmtree(d, ignore_errors=True)
    th = THEME_KIT.replace("zz_kit_test", SID_D)
    make_style(SID_D, th[:th.index("\n\ndef demo(hf):")] + DIRECT_ADD + th[th.index("\n\ndef demo(hf):"):])
    json.dump({"devices": [{"name": "chart", "template": f"{SID_D}_chart", "ref": "ref@1.0", "seen": ["ref@1.0", "ref@5.0"], "ours": 1.0,
                            "dur": 0.4}]}, open(os.path.join(d, "research", "devices.json"), "w", encoding="utf-8"), indent=1)
    load(SID_D)
    shots = [{"id": 1, "start": 0.0, "_src": None, "template": {"type": f"{SID_D}_chart", "title": "Players"}},
             {"id": 2, "start": 3.0, "template": {"type": f"{SID_D}_card", "title": "Vice City", "date": "MAY 26"}},
             {"id": 3, "start": 6.0}]
    project("_rkt_direct", dict(GPLAN, theme=SID_D, style=SID_D), shots, words_for(8.5, [("Players", 0.6), ("Vice", 3.4)]), 8.5)
    page, log = build("_rkt_direct")
    parked = re.search(r'\{scale:1,x:0,y:0\},\{scale:0\.\d+', page)
    ok("rk-line" not in page and not parked and f"{SID_D}_chart skipped" in log and f"{SID_D}_card skipped" in log,
       f"locked: a style's OWN templates that call the kit themselves (line_chart, park_js) draw none of it - hf_build's skip, the shot "
       f"keeps its footage ({[x.strip()[:110] for x in log.splitlines() if 'skipped' in x][:2]})")
    r = U.read(SID_D)
    with contextlib.redirect_stdout(io.StringIO()):
        probs = R.check(r, need_preview=False)
    hit = [p for p in probs if "calls the Reaper kit itself" in p]
    ok(hit and "locked" in hit[0] and SID_D in hit[0] and not any(RK.SWITCH in p for p in probs),
       f"locked: check (and so done) says theme.py calls the kit itself outside its KIT block ({[p[:140] for p in probs]})")
    with unlocked(True):
        with contextlib.redirect_stdout(io.StringIO()):
            probs2 = R.check(r, need_preview=False)
    ok(not any("calls the Reaper kit itself" in p for p in probs2), f"... open, it is not said ({[p[:100] for p in probs2]})")
    said = [x for x in log.splitlines() if RK.SWITCH in x or "UNLOCK" in x.upper()]
    ok(not said, f"... and the build log never names the tester's switch ({said[:1]})")


# ================================================================================================ 2. subject track
def s2_track():
    ok(ST is not None, "studio/subjtrack.py exists")
    C = clips()
    t0 = time.time()
    tr = ST.track(C["face"], 0.0, 4.0, "face")
    dt = time.time() - t0
    ok(tr["found"] and tr["engine"] in ("yunet", "haar") and not tr["fixed"] and tr["lost"] is None,
       f"a face moving left -> right is found and followed ({tr['engine']}, {len(tr['samples'])} samples, {dt:.1f} s)")
    errs = []
    for t in (0.2, 1.0, 2.0, 3.0, 3.6):
        s = at_t(tr, t)
        errs.append(abs(s[1] - (0.25 + 0.5 * s[0] / 4.0)) if s else 9)
    ok(max(errs) < 0.04, f"... its centre stays on the face (worst {max(errs):.3f} of the frame's width)")
    ok(all(abs(s[2] - 0.45) < 0.07 for s in tr["samples"]) and all(0.08 < s[3] < 0.3 for s in tr["samples"]),
       "... at the face's height, the face's size")
    t1 = time.time()
    tr2 = ST.track(C["face"], 0.0, 4.0, "face")
    ok(tr2["samples"] == tr["samples"] and time.time() - t1 < 0.5 * max(dt, 0.2) + 0.05 and glob.glob(os.path.join(TMP, "track_cache", "*")),
       "measured ONCE: the second call reads the cache (YTA_SUBJTRACK_CACHE)")
    st = ST.track(C["still_face"], 0.0, 3.0, "face")
    ok(st["found"] and st["fixed"] and len({tuple(round(v, 4) for v in s[1:]) for s in st["samples"]}) == 1,
       "a face that does not move: FIXED - one position, no jitter")
    lv = ST.track(C["leave"], 0.0, 4.0, "face")
    last = max((s[0] for s in lv["samples"]), default=-1)
    ok(lv["found"] and lv["lost"] is not None and 1.5 <= lv["lost"] <= 2.9 and last <= lv["lost"] + 1e-6,
       f"a face that leaves the frame is LOST there ({lv.get('lost')} s) - no position after it (last {last} s)")
    r_ = ST.track(C["two"], 0.0, 2.0, "face", at="right")
    l_ = ST.track(C["two"], 0.0, 2.0, "face", at="left")
    p_ = ST.track(C["two"], 0.0, 2.0, "face", at=[30, 45])
    ok(r_["found"] and abs(at_t(r_, 1.0)[1] - 0.72) < 0.04 and abs(at_t(l_, 1.0)[1] - 0.28) < 0.04 and abs(at_t(p_, 1.0)[1] - 0.28) < 0.04,
       "two faces: at=\"right\" / \"left\" / [x%, y%] take that one")
    ps = ST.track(C["face"], 0.0, 4.0, "person")
    s, f = at_t(ps, 2.0), at_t(tr, 2.0)
    ok(ps["found"] and s and f and s[4] > 2.0 * f[4] and abs(s[1] - f[1]) < 0.06 and s[2] > f[2],
       f"a person: the whole figure under the face (box {s and [round(v, 3) for v in s]} vs face {f and [round(v, 3) for v in f]})")
    car = ST.track(C["car"], 0.0, 4.0, "car")
    errs = [abs(at_t(car, t)[1] - (0.2 + 0.15 * at_t(car, t)[0])) for t in (0.5, 1.5, 2.5, 3.5)] if car["found"] and car["samples"] else [9]
    ok(car["found"] and max(errs) < 0.07, f"a car crossing a still frame is found by its own motion and followed ({car.get('engine')}, "
                                          f"worst {max(errs):.3f})")
    pan = ST.track(C["pan"], 0.0, 4.0, "car")
    errs = [abs(at_t(pan, t)[1] - 0.5) for t in (0.5, 1.5, 2.5, 3.5)] if pan["found"] and pan["samples"] else [9]
    ok(pan["found"] and max(errs) < 0.07, f"a car the camera follows (the room moving under it) is the subject, not the room "
                                          f"(worst {max(errs):.3f})")
    hint = ST.track(C["static"], 0.0, 3.0, "car", at=[30, 62])
    ok(hint["found"] and abs(at_t(hint, 1.5)[1] - 0.3) < 0.05 and hint["fixed"], "an object at a hint ([x%, y%]) on a still shot: found there, fixed")
    none_ = ST.track(C["static"], 0.0, 3.0, "car")
    ok(not none_["found"] and none_["samples"] == [] and none_.get("why"), f"nothing moves and no hint: NOT FOUND - never a guess "
                                                                           f"({none_.get('why')!r})")
    pic = ST.track(C["face_pic"], 0.0, 3.0, "face")
    s = at_t(pic, 0.0)
    ok(pic["found"] and pic["still"] and pic["fixed"] and s and abs(s[1] - 0.4) < 0.04, "a still picture: its face, fixed")


# ================================================================================================ 3. following overlays
def s3_follow():
    kit_style()
    with unlocked(True):
        for dev, what in (("track_ring", "face_ring"), ("track_bracket", "car_box"), ("track_spot", "spot")):
            code, out = kit_add(dev, what)
            ok(code == 0, f"(fixture) kit:{dev} filed as {SID_K}_{what} ({out[-160:]!r})")
        mod = load(SID_K)
        lk = RK.look(SID_K)
        ok(lk.get("accent", "").upper() == PINK and "ZzkDisp" in str(lk.get("display")), f"the style's own colours + display font ({lk})")
        cam = {"file": clips()["face"], "kind": "video", "at": 0.3, "need": 3.9, "origin": [0.5, 0.35],
               "segs": [[0.0, 4.0, [1.0, 1.2], [0.0, 0.0], [0.0, 0.0], "none"]]}
        X, Y = RK.to_screen(cam, 0.75, 0.5, 2.0)
        ok(abs(X - (960 + (1440 - 960) * 1.1)) < 0.01 and abs(Y - (378 + (540 - 378) * 1.1)) < 0.01,
           f"to_screen: a point of the clip through its camera (scale 1.1 around 50% 35% at 2 s) = ({X:.1f}, {Y:.1f})")
        X2, _ = RK.to_screen(dict(cam, segs=[[0.0, 4.0, [1.2, 1.2], [4.0, 4.0], [0.0, 0.0], "none"]]), 0.5, 0.5, 1.0)
        ok(abs(X2 - (960 + 0.04 * 1920)) < 0.01, f"... a still's xPercent pan moves it too ({X2:.1f})")
        fn = getattr(mod, f"{SID_K}_face_ring")
        ok(getattr(fn, "shot_cam", False) is True and "src" in str(__import__("inspect").signature(fn))
           and "cam" not in str(__import__("inspect").signature(fn)), "the follower asks the renderer for its shot's camera (fn.shot_cam); "
                                                                       "`cam` is never a planner's parameter")
        hf, html, ctx = page_of(lambda c: fn(c, 1.0, 3.0, src=clips()["face"], label="Lucia", cam=dict(cam, at=0.3)), total=4.5)
        rid = (ids_with(html, "rk-ring") or [None])[0]
        tw = [w for w in tweens("\n".join(ctx.js), rid) if w[0] == "fromTo" and "x" in w[2]] if rid else []
        tr = ST.track(clips()["face"], 0.3, 3.0, "face")
        errs = []
        for kind, at, frm, to in tw:
            s = at_t(tr, at - 1.0)
            if s:
                X, Y = RK.to_screen(cam, s[1], s[2], at)
                errs.append(abs(frm["x"] + frm["width"] / 2 - X))
        ok(rid and len(tw) >= 20 and errs and max(errs) < 6, f"track_ring: its keyframes ARE the track through the shot's camera ({len(tw)} "
                                                              f"keyframes, worst {max(errs or [99]):.1f} px)")
        ok(PINK.lower() in html.lower() and "ZzkDisp" in html and "Lucia" in html, "... in the style's pink, its label in the style's display font")
        hf, html, ctx = page_of(lambda c: fn(c, 0.0, 4.0, src=clips()["leave"], label="Jason",
                                             cam={"file": clips()["leave"], "kind": "video", "at": 0.0, "need": 4.0, "origin": [0.5, 0.35],
                                                  "segs": []}), total=4.5)
        rid = (ids_with(html, "rk-ring") or [None])[0]
        tw = tweens("\n".join(ctx.js), rid) if rid else []
        lv = ST.track(clips()["leave"], 0.0, 4.0, "face")
        fade = [w for w in tw if w[3].get("opacity") == 0 and w[1] < 4.0 - 0.4]
        moves_after = [w for w in tw if "x" in w[2] and fade and w[1] > fade[0][1] + 1e-3]
        ok(rid and fade and abs(fade[0][1] - lv["lost"]) < 0.3 and not moves_after,
           f"a lost track FADES OUT at its loss ({fade and fade[0][1]} vs {lv['lost']} s) and never moves after it ({len(moves_after)})")
        hf, html, ctx = page_of(lambda c: fn(c, 0.0, 3.0, src=clips()["still_face"], label="Lucia",
                                             cam={"file": clips()["still_face"], "kind": "video", "at": 0.0, "need": 3.0,
                                                  "origin": [0.5, 0.35], "segs": []}), total=3.5)
        rid = (ids_with(html, "rk-ring") or [None])[0]
        ok(rid and not [w for w in tweens("\n".join(ctx.js), rid) if w[0] == "fromTo" and "x" in w[2]],
           "a subject that does not move: the ring is FIXED (no keyframe)")
        pic_cam = {"file": clips()["face_pic"], "kind": "image", "at": 0.0, "need": 3.0, "origin": [0.5, 0.5],
                   "segs": [[0.0, 3.0, [1.0, 1.1], [0.0, 0.0], [0.0, 0.0], "none"]]}
        hf, html, ctx = page_of(lambda c: fn(c, 0.0, 3.0, src=clips()["face_pic"], label="Lucia", cam=pic_cam), total=3.5)
        rid = (ids_with(html, "rk-ring") or [None])[0]
        tw = [w for w in tweens("\n".join(ctx.js), rid) if w[0] == "fromTo" and "x" in w[2]] if rid else []
        xs = [w[2]["x"] + w[2]["width"] / 2 for w in tw]
        ok(rid and len(tw) >= 5 and xs[-1] < xs[0], f"a still picture: the ring stays on its face THROUGH the still's own move "
                                                    f"(the push carries it {xs and round(xs[0])} -> {xs and round(xs[-1])} px)")
        try:
            page_of(lambda c: fn(c, 0.0, 3.0, src=clips()["static"], subject="car", label="x",
                                 cam={"file": clips()["static"], "kind": "video", "at": 0.0, "need": 3.0, "origin": [0.5, 0.35],
                                      "segs": []}))
            raised = None
        except ValueError as e:
            raised = str(e)
        ok(raised and "not found" in raised.lower(), f"nothing to follow: ValueError -> hf_build's skip, the shot keeps its footage ({raised!r})")
        why = PG._dry(fn, SID_K, {"label": "Lucia"})
        ok(why is None, f"the planner check's dry run (a tiny picture, no camera) passes - it is placed at plan time ({why!r})")
        fb = getattr(mod, f"{SID_K}_car_box")
        hf, html, ctx = page_of(lambda c: fb(c, 0.0, 3.5, src=clips()["car"], subject="car", label="SPEED 140",
                                             cam={"file": clips()["car"], "kind": "video", "at": 0.0, "need": 3.5, "origin": [0.5, 0.35],
                                                  "segs": []}), total=4.0)
        bid = (ids_with(html, "rk-brk") or [None])[0]
        tw = [w for w in tweens("\n".join(ctx.js), bid) if w[0] == "fromTo" and "x" in w[2]] if bid else []
        ok(bid and len(tw) >= 10 and html.count("rk-brk-c") >= 4 and tw[-1][2]["x"] > tw[0][2]["x"] + 400,
           f"track_bracket: 4 corners around the car, carried with it ({len(tw)} keyframes)")
        fs = getattr(mod, f"{SID_K}_spot")
        hf, html, ctx = page_of(lambda c: fs(c, 0.0, 3.5, src=clips()["face"], label="",
                                             cam={"file": clips()["face"], "kind": "video", "at": 0.0, "need": 3.5, "origin": [0.5, 0.35],
                                                  "segs": []}), total=4.0)
        sid_ = (ids_with(html, "rk-spot") or [None])[0]
        js = "\n".join(ctx.js)
        ok(sid_ and "radial-gradient" in html and "--rkx" in html and len(re.findall(r'"--rkx":', js)) >= 10,
           "track_spot: the frame dims around a disc that follows the subject (CSS variables on the timeline)")
        # the renderer's own camera reaches it: a real build (hf_build passes cam = this shot's file, its moment, its camera)
        seen = []
        real = getattr(M, f"{SID_K}_face_ring")

        def spy(*a, **k):
            seen.append(dict(k.get("cam") or {}, _t=a[1] if len(a) > 1 else k.get("t0")))
            return real(*a, **k)
        spy.__signature__ = __import__("inspect").signature(real)
        for at_ in ("shot_cam", "hold_span", "line_times", "_reap_kit"):
            if hasattr(real, at_):
                setattr(spy, at_, getattr(real, at_))
        setattr(M, f"{SID_K}_face_ring", spy)
        try:
            shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_face_ring", "label": "Lucia"}, "_src": "face"},
                     {"id": 2, "start": 3.4},
                     {"id": 3, "start": 6.0, "_src": clips()["face_pic"], "template": {"type": f"{SID_K}_face_ring", "label": "Jason"}},
                     {"id": 4, "start": 9.0}]
            plan = dict(GPLAN, theme=SID_K, style=SID_K)
            project("_rkt_track", plan, shots, words_for(11.5, [("Lucia", 1.5), ("Jason", 7.0)]), 11.5, clips={"face": clips()["face"]})
            page, log = build("_rkt_track")
        finally:
            setattr(M, f"{SID_K}_face_ring", real)
        from studio import stylekeys as SK
        c1 = next((c for c in seen if c.get("kind") == "video"), {})
        want_segs = [[round(a, 3), round(d, 3), [s0, s1], [0.0, 0.0], [0.0, 0.0], "none"] for a, d, s0, s1 in SK.video_segments(None, 0.0, 3.4 + 0.0)]
        ok(c1.get("file", "").replace("\\", "/").endswith("media/shot_1.mp4") and abs(c1.get("at", -1) - (0.3 + c1["_t"])) < 0.002
           and c1.get("segs") == want_segs and c1.get("origin") == [0.5, 0.35],
           f"hf_build hands the follower its shot's own clip, the moment the page plays at its start (0.3 + t - clip start) and the "
           f"clip's camera (the renderer's push / punch-ins) ({ {k: v for k, v in c1.items() if k != 'file'} })")
        c3 = next((c for c in seen if c.get("kind") == "image"), {})
        ok(c3 and c3.get("segs") and c3.get("origin"), f"... a still's own move (studio.stillmotion's resolved segments) ({c3})")
        ok(len(ids_with(page, "rk-ring")) == 2 and "skipped" not in log, "... and both rings are on the page")
        project("_rkt_track", dict(plan, footage_motion="none"), shots, words_for(11.5, [("Lucia", 1.5), ("Jason", 7.0)]), 11.5,
                clips={"face": clips()["face"]})
        seen.clear()
        setattr(M, f"{SID_K}_face_ring", spy)
        try:
            build("_rkt_track")
        finally:
            setattr(M, f"{SID_K}_face_ring", real)
        c1 = next((c for c in seen if c.get("kind") == "video"), {})
        ok(c1 and c1.get("segs") == [], f"footage_motion \"none\": no camera on the clip, none in cam ({c1.get('segs')})")
        # a clip shorter than its shot: the page plays it slower (hf_build.norm_video) - the subject is measured in the FILE's time
        got, real_track = [], ST.track
        ST.track = lambda *a, **k: (got.append(a), real_track(*a, **k))[1]
        try:
            d_ = RK._vdur(clips()["face"])
            page_of(lambda c: fn(c, 0.0, 3.0, src=clips()["face"], label="x",
                                 cam={"file": clips()["face"], "kind": "video", "at": 1.2, "need": d_ * 1.5, "origin": [0.5, 0.35],
                                      "segs": []}), total=3.5)
        finally:
            ST.track = real_track
        ok(got and abs(got[0][1] - 1.2 / 1.5) < 1e-3 and abs(got[0][2] - 3.0 / 1.5) < 1e-3,
           f"a clip slowed to fill its shot (need 1.5 x its length): measured from {got and round(got[0][1], 3)} s for "
           f"{got and round(got[0][2], 3)} s of the file (its own time)")
        c_, ox_, oy_ = RK.fit((1080, 1920), "video")
        X, Y = RK.to_screen({"kind": "video", "segs": [], "origin": [0.5, 0.35]}, 0.5, 0.25, 0.0, (1080, 1920))
        ok(abs(c_ - 0.5625) < 1e-9 and abs(ox_ - (1920 - 1080 * 0.5625) / 2) < 1e-9 and oy_ == 0.0 and abs(X - 960) < 0.01
           and abs(Y - 270) < 0.01, "a vertical clip sits full height in the middle of its blurred copy (the renderer's VFILL)")
        try:
            page_of(lambda c: fn(c, 0.0, 3.0, src=clips()["face_pic"], label="x",
                                 cam={"file": clips()["face_pic"], "kind": "image", "inset": True, "segs": [], "origin": [0.5, 0.35]}))
            raised = None
        except ValueError as e:
            raised = str(e)
        ok(raised and "framed card" in raised, f"a framed card (a web page / a portrait inset) is never followed ({raised!r})")
        # 2026-11-16 review: a subject lost DURING the entrance (YuNet misses a game face for 0.3 s right after the cut) - the loss fade
        # ended before the entrance did, the entrance set the opacity back up and nothing took it off: the overlay stayed on screen,
        # frozen where the subject was. Played by GSAP, seeked like the renderer: after its fade it is gone on every frame
        stuck = []
        for dev, secs in (("track_ring", 0.08), ("track_bracket", 0.08), ("track_spot", 0.08), ("track_spot", 0.28)):
            clip = lost_clip(secs)
            trk = ST.track(clip, 0.0, 3.0, "face")
            cam = {"file": clip, "kind": "video", "at": 0.0, "need": 3.0, "origin": [0.5, 0.35], "segs": []}
            hf, html, ctx = page_of(lambda c: getattr(RK, dev)(c, 1.0, 3.0, clip, subject="face", label="LUCIA", cam=cam), total=4.5)
            js = "\n".join(ctx.js)
            groups = []
            for cl in {"track_ring": ("rk-ring",), "track_bracket": ("rk-brk",), "track_spot": ("rk-spot", "rk-rim")}[dev]:
                eid = (ids_with(html, cl) or ["none"])[0]
                groups.append((f"#{eid}", f"#{eid} .rk-dim" if cl == "rk-spot" else f"#{eid} .rk-in"))
            fades = [(float(m.group(2)), float(m.group(1))) for g in groups
                     for m in re.finditer(r'tl\.to\("' + re.escape(g[0]) + r'",\{opacity:0,duration:([\d.]+)[^}]*\},([\d.]+)\)', js)]
            early = trk.get("found") and trk.get("lost") is not None and trk["lost"] <= secs + 0.12
            if not fades or not early:
                stuck.append(f"{dev} +{secs}: no loss fade / not lost early ({trk.get('lost')}, {fades})")
                continue
            got = gsap_play(js, html, [(s, "opacity") for g in groups for s in g], frames(max(a + d for a, d in fades) + 0.03, 3.95))
            worst = 0.0
            for row in got["seq"] + got["cold"]:
                vals = [1.0 if v is None else v for v in row]
                for k in range(0, len(vals), 2):
                    worst = max(worst, vals[k] * vals[k + 1])
            if worst > 0.02:
                stuck.append(f"{dev} lost at +{trk['lost']} s: opacity {worst:.2f} after its fade")
        ok(not stuck, f"a subject lost DURING the entrance (+0.1 / +0.3 s): ring, brackets and spotlight are gone on every frame after the "
                      f"loss fade - never left on screen where the subject was ({stuck})")
        dim_ = []                                              # (and one never lost is fully on screen: the entrance still brings it in)
        for dev in ("track_ring", "track_bracket", "track_spot"):
            cam = {"file": clips()["face"], "kind": "video", "at": 0.0, "need": 3.0, "origin": [0.5, 0.35], "segs": []}
            hf, html, ctx = page_of(lambda c: getattr(RK, dev)(c, 1.0, 3.0, clips()["face"], subject="face", label="LUCIA", cam=cam),
                                    total=4.5)
            groups = [(f"#{e}", f"#{e} .rk-dim" if cl == "rk-spot" else f"#{e} .rk-in")
                      for cl in {"track_ring": ("rk-ring",), "track_bracket": ("rk-brk",), "track_spot": ("rk-spot", "rk-rim")}[dev]
                      for e in (ids_with(html, cl) or ["none"])[:1]]
            got = gsap_play("\n".join(ctx.js), html, [(s, "opacity") for g in groups for s in g], [1.8, 2.5, 3.2])
            for row in got["seq"] + got["cold"]:
                vals = [1.0 if v is None else v for v in row]
                if min(vals[k] * vals[k + 1] for k in range(0, len(vals), 2)) < 0.95:
                    dim_.append(f"{dev}: {[round(v, 2) for v in vals]}")
                    break
        ok(not dim_, f"... and a subject never lost: ring, brackets, spotlight + its dim fully on screen through the shot ({dim_})")


# ================================================================================================ 4. charts
def s4_charts():
    kit_style()
    with unlocked(True):
        kit_add("line_chart", "line")
        kit_add("gantt", "gantt")
        mod = load(SID_K)
        fl, fg = getattr(mod, f"{SID_K}_line"), getattr(mod, f"{SID_K}_gantt")
        pts = [["2019", 12], ["2020", 30], ["2021", 22], ["2022", 48]]
        hf, html, ctx = page_of(lambda c: fl(c, 0.5, 5.0, points=pts, title="Players", unit="M", times=[1.0, 1.8, 2.6, 3.4]), total=6.0)
        js = "\n".join(ctx.js)
        path = re.search(r'<path[^>]*class="rk-line"[^>]*>', html)
        ok(path and "stroke-dasharray" in html and re.search(r'strokeDashoffset:\s*[\d.]+\},\{strokeDashoffset:0', js),
           "line_chart: a path that draws itself (stroke-dashoffset to 0)")
        dots = re.findall(r'class="rk-dot"', html)
        ok(len(dots) == 4 and all(v in html for v in ("Players", "2019", "2022")) and "48" in js + html, "... a dot + its value on each point, "
                                                                                                       "the title, the labels")
        pops = sorted(float(x) for x in re.findall(r'tl\.fromTo\("#[\w-]+ \.rk-dot:nth-of-type\(\d+\)",\{[^}]*\},\{[^}]*\},([\d.]+)\)', js))
        ok(len(pops) == 4 and all(abs(a - b) < 0.35 for a, b in zip(pops, [1.0, 1.8, 2.6, 3.4])), f"... each point on its word (times) {pops}")
        ok(PINK.lower() in html.lower() and "ZzkDisp" in html, "... in the style's colours + display font")
        # 2026-11-16 review: each segment was its own fromTo on the one dashoffset - GSAP writes a fromTo's start the moment it is made,
        # so until the first segment started the line sat at the LAST one's start (drawn to its last point, no dots), then snapped
        # back and drew. Played by GSAP, seeked like the renderer: empty until its first segment, then it only grows, whole at the end
        lid = re.search(r'tl\.fromTo\("#([\w-]+) \.rk-line"', js)
        sel = f"#{lid.group(1)} .rk-line" if lid else "#none .rk-line"
        L = inline(html, sel).get("strokeDashoffset")
        seg0 = min([float(x) for x in re.findall(r'\.rk-line",\{[^}]*\},\{[^}]*\},([\d.]+)\)', js)] or [0.0])
        ts = frames(0.5, 5.4)
        got = gsap_play(js, html, [(sel, "strokeDashoffset")], ts) if lid and L else {}
        bad = []
        for kind_, rows in got.items():
            vs = [r_[0] for r_ in rows]
            pre = [v for t, v in zip(ts, vs) if t < seg0 - 0.01]
            if any(v is None or abs(v - L) > 0.5 for v in pre):
                lo = [v for v in pre if v is not None]
                bad.append(f"{kind_}: dashoffset {(min(lo) if lo else float('nan')):.1f} of {L:.1f} (drawn) before its first segment "
                           f"({seg0:.2f} s)")
            if kind_ == "seq" and any(b > a + 0.5 for a, b in zip(vs, vs[1:])):
                bad.append("seq: it un-draws on the way")
            if vs and (vs[-1] is None or abs(vs[-1]) > 0.5):
                bad.append(f"{kind_}: {vs[-1]} left at the end")
        ok(bool(got) and not bad, f"line_chart ON SCREEN (GSAP, seeked like the renderer): nothing drawn until its first segment, then it "
                                  f"only grows, whole at the end ({bad or 'L ' + str(L)})")
        ok(getattr(fl, "line_times", None) is True and TS.fills_times(__import__("inspect").signature(fl).parameters, fl),
           "the renderer fills its times (fn.line_times): each point on its word in a real video")
        rows = [["Trailer 1", 2023, 2024], ["Trailer 2", 2024, 2025.5], ["Launch", 2026, 2026.6]]
        hf, html, ctx = page_of(lambda c: fg(c, 0.0, 5.0, rows=rows, title="Road to launch", now=2025.6), total=5.5)
        js = "\n".join(ctx.js)
        bars = re.findall(r'class="rk-bar"', html)
        grow = re.findall(r'\.rk-bar[^"]*",\{scaleX:0\},\{scaleX:1', js)
        ok(len(bars) == 3 and len(grow) >= 3, f"gantt: one bar per row, each grows from its start ({len(bars)} bars, {len(grow)} grows)")
        ok("rk-now" in html and "2026" in html and "Road to launch" in html, "... a time axis and a 'now' cursor")
        lefts = [float(x) for x in re.findall(r'class="rk-bar"[^>]*style="[^"]*left:([\d.]+)px', html)]
        ok(len(lefts) == 3 and lefts[0] < lefts[1] < lefts[2], f"... each bar where its start is on the axis ({lefts})")
        hf, html2, ctx2 = page_of(lambda c: fg(c, 0.0, 5.0, rows=rows, times=[0.8, 2.0, 3.2]), total=5.5)
        g2 = sorted(float(x) for x in re.findall(r'\.rk-bar[^"]*",\{scaleX:0\},\{scaleX:1[^}]*\},([\d.]+)\)', "\n".join(ctx2.js)))
        ok(len(g2) == 3 and all(abs(a - b) < 0.35 for a, b in zip(g2, [0.8, 2.0, 3.2])), f"... each row on its word (times) {g2}")


# ================================================================================================ 4b. a line chart's axis + values
def lc_dots(html):
    """the rk-dot centres (x px) on a line chart's page, in order"""
    return [float(x) + 13 for x in re.findall(r'class="rk-dot" style="position:absolute;left:(-?[0-9.]+)px', html)]


def lc_steps(cs, ratio):
    """the steps between the centres cs are in proportion `ratio` (within 1.5 px each)"""
    if len(cs) != len(ratio) + 1:
        return False
    unit = (cs[-1] - cs[0]) / float(sum(ratio))
    return all(abs((b - a) - r * unit) <= 1.5 for a, b, r in zip(cs, cs[1:], ratio))


def lc_xls(html):
    """the x labels a line chart's page shows -> [(left, width, text)] from their inline style, in order"""
    return [(float(a), float(w), t) for a, w, t in re.findall(
        r'<div class="rk-xl"[^>]*?style="position:absolute;left:(-?[0-9.]+)px;width:(-?[0-9.]+)px;[^"]*">([^<]*)</div>', html)]


def lc_vals(html):
    """a line chart's values -> [(box [left, top, width, height], its text, the counting pill?)] in order: the box from its inline
    style, font-size x 1.25 high (the pill 68 px: 48 px at line-height 1 + its 10 px padding)"""
    out = []
    for st, inner in re.findall(r'<div class="rk-val" style="([^"]*)">(.*?)</div>', html):
        g = {k: float(v) for k, v in re.findall(r"(?:^|;)(left|top|width|font-size):(-?[0-9.]+)px", st)}
        pill = "rk-cnt" in inner
        out.append(([g.get("left", 0.0), g.get("top", 0.0), g.get("width", 0.0), 68.0 if pill else 1.25 * g.get("font-size", 0.0)],
                    re.sub(r"<[^>]*>", "", inner), pill))
    return out


def lc_line(html):
    """the drawn line of a line chart's page (its rk-line path, a polyline) sampled every px -> [(x, y)]"""
    m = re.search(r'<path class="rk-line" d="([^"]+)"', html)
    v = [float(x) for x in re.findall(r"-?[0-9.]+", m.group(1))] if m else []
    pts, out = list(zip(v[0::2], v[1::2])), []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(math.hypot(x1 - x0, y1 - y0))))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    return out


def s4b_line_axis():
    """2026-11-26 (Video Reaper phase 2, fix 6 - a re-reap's line chart): points 0 / 10S / 30S / 40S stood evenly (the 10 s steps as
    wide as the 20 s one), a unit 'SQ MI' read '3SQ MI', the counting pill ran off its panel (a big number at the last point, the
    first point) and a value sat on its own line where the line rose steeply. Now the points stand where their values are when the
    labels are numbers or times, a value axis' labels never run into each other, a word unit gets its space, the pill is measured
    and kept in its panel, every value stays off the line (below its point, else left empty) - but a point on the baseline
    under a steep rise keeps its value above it, on the line (below it are the x labels: the chosen behaviour, pinned)"""
    from studio import vlang as VL
    kit_style()
    with unlocked(True):
        kit_add("line_chart", "line")
        mod = load(SID_K)
        fl = getattr(mod, f"{SID_K}_line")
        lk = RK.look(SID_K)

        def page(pts, **kw):
            _hf, h, c = page_of(lambda c_: fl(c_, 0.0, 4.0, points=pts, **kw), total=4.5)
            return h, c

        def rising(labs):
            return [[lab, 10 + 9 * i] for i, lab in enumerate(labs)]
        av = getattr(RK, "_axis_vals", None)
        want = [(["10S", "20 s", "30 sec", "2 MIN", "1H"], [10, 20, 30, 120, 3600]), (["1:30", "1:02:03"], [90, 3723]),
                (["-3", "2.5", "1,500", "2019"], [-3, 2.5, 1500, 2019]), (["0", "10S"], [0, 10]), (["2 d", "1 yr"], [172800, 31557600]),
                (["5", "10S", "1 MIN"], None), (["10M", "20M"], None), (["", "10S"], None), (["Jan", "Feb"], None),
                (["5", "5"], None), (["2022", "2019", "2021"], None), (["2019"], None)]
        bad = [f"{' / '.join(labs)} -> {(av(labs) if av else 'no _axis_vals')}" for labs, w in want if not av or av(labs) != w]
        ok(not bad, f"_axis_vals: numbers ('2019', '1,500', '-3', '2.5') and times in seconds ('10S', '30 sec', '2 MIN', '1H', '1:30', "
                    f"'1:02:03', days, years); a bare 'm' is no time, a bare number only beside ONE unit (or a 0), words / empty / out "
                    f"of order / one label: None ({bad})")
        bad = []
        for labs, ratio in ((["0", "10S", "30S", "40S"], (1, 2, 1)), (["2010", "2020", "2022"], (5, 1)),
                            (["0:30", "1:00", "2:00"], (1, 2)), (["0", "10S", "1 MIN"], (10, 50)), (["Jan", "Feb", "Mar"], (1, 1)),
                            (["2022", "2019", "2021"], (1, 1))):
            cs = lc_dots(page(rising(labs))[0])
            if not lc_steps(cs, ratio):
                bad.append(f"{' / '.join(labs)}: steps {[round(b - a, 1) for a, b in zip(cs, cs[1:])]}, want {ratio}")
        ok(not bad, f"line_chart: the points stand where their values are when the labels are numbers or times (0 / 10S / 30S / 40S "
                    f"step 1:2:1, years 5:1, clocks 1:2, mixed units in seconds 10:50) - words or values out of order evenly, as "
                    f"before ({bad})")
        bad = []
        for labs, shows in ((["0", "1", "30", "40"], None), (["0 MIN", "1 MIN", "30 MIN", "40 MIN"], ["0 MIN", "30 MIN", "40 MIN"])):
            xl = lc_xls(page(rising(labs))[0])
            ts = [t for _a, _w, t in xl]
            over = [f"{p[2]!r} / {q[2]!r}" for p, q in zip(xl, xl[1:]) if p[0] + p[1] > q[0] + 0.5]
            if over or not ts or ts[-1] != labs[-1] or len(set(ts)) < len(ts) or not set(ts) <= set(labs) or (shows and ts != shows):
                bad.append(f"{' / '.join(labs)}: shown {ts}, over each other {over}")
        ok(not bad, f"... a value axis' labels: each box up to its nearest shown neighbours', never over each other, the last always "
                    f"shown, the first kept, one rk-xl per shown label ('1 MIN', 29 px from '0 MIN', left out) ({bad})")
        un = getattr(RK, "_unit", None)
        units = {"SQ MI": " SQ MI", "K TONS": "K TONS", "MPH": " MPH", "years": " years", "players": " players", "M": "M", "K": "K",
                 "%": "%", "km": "km", "bn": "bn", "x": "x", "C": "C", " M": " M", "": ""}
        bad = [f"{k!r} -> {(un(k) if un else 'no _unit')!r}" for k, w in units.items() if not un or un(k) != w]
        for unit, want_v in (("SQ MI", "3 SQ MI"), ("M", "48M"), ("%", "30%"), ("MPH", "140 MPH"), (" M", "48 M")):
            h, _c = page([["A", 3], ["B", 48], ["C", 30], ["D", 140], ["E", 200]], unit=unit)
            ts = [t for _b, t, pill in lc_vals(h) if not pill]
            if want_v not in ts or "3SQ MI" in h or "140MPH" in h or "48  M" in h:
                bad.append(f"{unit!r}: {ts}")
        ok(not bad, f"... a word unit after ONE space ('3 SQ MI', '140 MPH', ' players' - never '3SQ MI'), a symbol or 1-2 letters on "
                    f"the number ('48M', '30%', 'km'; 'K TONS' too: its first word one letter), one given with its space kept ('48 M') "
                    f"({bad})")
        bad = []
        for hl, final in ((None, "1,234,567 players"), (0, "120,000 players")):
            h, c = page([["2019", 120000], ["2020", 560000], ["2021", 1234567]], unit="players", highlight=hl)
            b = next((b_ for b_, _t, p in lc_vals(h) if p), None)
            need = RK._tw(c, final, 48, lk["display"], lk["dw"])
            if not b or b[0] < 0 or b[0] + b[2] > 1360 or b[1] < 0 or b[1] + 68 > 760 or b[2] < need:
                bad.append(f"highlight {hl}: {b} (its final text {need:.0f} px)")
        ok(not bad, f"... the counting pill stays inside its panel (a big number at the last point, the first point) and is as wide as "
                    f"its final value - the count-up never grows it ({bad})")
        h, _c = page([["A", 10], ["B", 12], ["C", 48], ["D", 14], ["E", 16]])
        vs, line = lc_vals(h), lc_line(h)
        drawn = [(b, t) for b, t, _p in vs if t.strip()]
        crossed = [t for b, t in drawn if any(b[0] < x < b[0] + b[2] and b[1] < y < b[1] + b[3] for x, y in line)]
        rect = lambda b: [b[0], b[1], b[0] + b[2], b[1] + b[3]]   # noqa: E731
        over = [f"{p[1]!r} / {q[1]!r}" for i, p in enumerate(drawn) for q in drawn[i + 1:] if _over(rect(p[0]), rect(q[0]))]
        ok(len(vs) == 5 and line and not crossed and not over,
           f"... a zig-zag 10 / 12 / 48 / 14 / 16: no value box crossed by the line (below its point where the line rises through its "
           f"place above it), none over another, one rk-val per point ({len(vs)} values; crossed {crossed}, over {over})")
        # 2026-11-26 (the kit review's P2 nit - a chosen behaviour, pinned): spec (e) puts a value the line crosses below its
        # point, but a point on the baseline would have it down on the x labels - its value stays ABOVE it, on the line. A first
        # point at 0, then a steep rise; pinned, so the re-test audit never files it as a kit bug again
        h, _c = page([["2015", 0], ["2016", 100], ["2025", 110]])
        vs, line = lc_vals(h), lc_line(h)
        dt = re.search(r'class="rk-dot" style="position:absolute;left:(-?[0-9.]+)px;top:(-?[0-9.]+)px', h)
        b0, v0 = (vs[0][0], vs[0][1]) if len(vs) == 3 and not vs[0][2] else (None, None)
        y0 = float(dt.group(2)) + 13 if dt else None
        ok(b0 and y0 and v0 == "0" and b0[1] + b0[3] < y0
           and any(b0[0] < x < b0[0] + b0[2] and b0[1] < y < b0[1] + b0[3] for x, y in line),
           f"... a first point at 0, then a steep rise (0 / 100 / 110 in 2015 / 2016 / 2025): its value stays ABOVE its "
           f"point, the line through it - below it are the x labels, so spec (e)'s 'below' is not taken there (the chosen "
           f"behaviour, pinned; {b0} {v0!r}, its point at y {y0})")
        was = VL.current()
        try:
            VL.use("fr")
            h, _c = page([["2022", 12.5], ["2023", 1500], ["2024", 2243.5]], unit=" M")
        finally:
            VL.use(was)
        ts = [t for _b, t, p in lc_vals(h) if not p]
        ok(ts == ["12,5 M", VL.num(1500, 0, "fr") + " M"],
           f"... a FRENCH video keeps its values on a value axis (s12's '12,5 M' / '1 500 M': {ts})")


# ================================================================================================ 4c. a line chart: its columns, no panel
def lc_cols(html):
    """a bars-mode line chart's columns -> [(left, top, width, height, its transform-origin)] from their inline style, in order"""
    out = []
    for st in re.findall(r'<div class="rk-col" style="([^"]*)"', html):
        g = {k: float(v) for k, v in re.findall(r"(?:^|;)(left|top|width|height):(-?[0-9.]+)px", st)}
        org = re.search(r"transform-origin:([^;]*)", st)
        out.append((g.get("left", 0.0), g.get("top", 0.0), g.get("width", 0.0), g.get("height", 0.0), org.group(1) if org else ""))
    return out


def s4c_line_bars_bare():
    """2026-11-26 (Video Reaper phase 2, fix 6 looks - a re-reap's charts): the reference showed its numbers as COLUMNS rising
    from a baseline and drew its charts on its own stage with no panel - a big title in its accent gradient under a small kicker
    -; the kit drew only a line on a panel. mode="bars" draws a column per point (no line, area or dot: each grows from the
    baseline on its word, a negative one down from the zero line, its value above it), panel=False drops the panel (the chart
    over the frame on the style's own stage, its kicker + gradient title, its ink the one that reads there), and borrow refuses a
    mode / panel it cannot draw"""
    kit_style()
    rect = lambda b: [b[0], b[1], b[0] + b[2], b[1] + b[3]]   # noqa: E731
    with unlocked(True):
        theme_add(OWN_STAGE_ADD)
        stage_helpers([f"{SID_K}_stage"])
        c1, o1 = kit_add("line_chart", "bars", "--set", "mode=bars")
        c2, o2 = kit_add("line_chart", "bare", "--set", "panel=false")
        kit_add("line_chart", "line")
        kit_add("gantt", "gantt")
        mod = load(SID_K)
        lk = RK.look(SID_K)
        fb, fn, fg = (getattr(mod, f"{SID_K}_{w}") for w in ("bars", "bare", "gantt"))
        times, pts = [1.0, 1.8, 2.6, 3.4], [["0", 12], ["10S", 30], ["30S", 22], ["40S", 48]]
        _hf, h, c = page_of(lambda c_: fb(c_, 0.5, 5.0, points=pts, title="Top speed", unit="MPH", times=times), total=6.0)
        js = "\n".join(c.js)
        cols = lc_cols(h)
        rx = r'\.rk-col:nth-of-type\((\d+)\)",\{scaleY:0\},\{scaleY:1[^}]*\},([\d.]+)\)'
        grow = sorted((int(k), float(t)) for k, t in re.findall(rx, js))
        ok(c1 == 0 and len(cols) == 4 and not any(f'class="{x}"' in h for x in ("rk-line", "rk-area", "rk-dot"))
           and not any(x in js for x in (".rk-line", ".rk-area", ".rk-dot")) and [k for k, _t in grow] == [1, 2, 3, 4]
           and all(abs(t - w) < 0.35 for (_k, t), w in zip(grow, times)) and "    mode: " in o1 and "    panel: " in o1,
           f"line_chart --set mode=bars: one rk-col per point, no line / area / dot nor a tween of theirs, each column growing "
           f"(scaleY 0 -> 1) on its word; borrow lists its looks mode / panel ({len(cols)} columns, grows {grow}; "
           f"{o1.strip()[-100:]!r})")
        mids, feet = [q[0] + q[2] / 2 for q in cols], [q[1] + q[3] for q in cols]
        ok(len(cols) == 4 and lc_steps(mids, (1, 2, 1)) and max(feet) - min(feet) < 0.25
           and all(q[4] == "50% 100%" for q in cols),
           f"... each column where its value is on the axis (0 / 10S / 30S / 40S: 1:2:1), all rising from one baseline, scaled from "
           f"their foot ({[round(x, 1) for x in mids]}; feet {[round(x, 1) for x in feet]})")
        b = next((b_ for b_, _t, p in lc_vals(h) if p), None)
        ok(b and re.search(r'querySelector\("#[\w-]+ \.rk-cnt"\)', js) and b[0] >= 0 and b[0] + b[2] <= 1360 and b[1] >= 0
           and b[1] + 68 <= 760, f"... the highlighted column's value counts up in its pill, inside the panel ({b})")
        _hf, hn, _c = page_of(lambda c_: fb(c_, 0.0, 4.0, points=[["2019", 20], ["2020", -10], ["2021", 30]]), total=4.5)
        cn = lc_cols(hn)
        ok(len(cn) == 3 and cn[1][4] == "50% 0%" and cn[0][4] == cn[2][4] == "50% 100%" and 'class="rk-zero"' in hn
           and all(abs(cn[1][1] - (q[1] + q[3])) < 1.0 for q in (cn[0], cn[2])) and cn[1][3] > 4,
           f"... a NEGATIVE value's column grows DOWN from the zero line - its top on the others' feet, scaled from its top ({cn})")
        hit = [f"{t!r} on column {j + 1}" for hh in (h, hn) for b_, t, _p in lc_vals(hh) if t.strip()
               for j, q in enumerate(lc_cols(hh)) if _over(rect(b_), rect(q))]
        ok(not hit, f"... no value on a column: each above its own, a negative one's above the zero line ({hit})")
        before = theme_txt()
        r1, r2 = kit_add("line_chart", "bad1", "--set", "mode=pie"), kit_add("line_chart", "bad2", "--set", "panel=maybe")
        ok(r1[0] != 0 and r2[0] != 0 and theme_txt() == before and all(x in r1[1] for x in ("mode", '"line"', '"bars"'))
           and all(x in r2[1] for x in ("panel", "true", "false")),
           f"--set mode=pie and --set panel=maybe are refused - the key and the values it takes named, theme.py as it was "
           f"({r1[1].strip()[-120:]!r} / {r2[1].strip()[-120:]!r})")
        _hf, h3, c3 = page_of(lambda c_: fn(c_, 0.0, 4.0, points=pts, title="Fastest lap", kicker="RECORD", bg=CLIP), total=4.5)
        pm = re.search(r'<div class="rk-panel rk-bare" style="([^"]*)">', h3)
        g = {k: float(v) for k, v in re.findall(r"(?:^|;)(left|top|width|height):(-?[0-9.]+)px", pm.group(1))} if pm else {}
        dots = lc_dots(h3)
        ok(c2 == 0 and g == {"left": 120.0, "top": 60.0, "width": 1680.0, "height": 960.0}
           and not any(x in pm.group(1) for x in ("background", "border", "shadow")) and "linear-gradient(160deg" not in h3
           and re.search(r'tl\.fromTo\("#[\w-]+ \.rk-panel",\{opacity:0', "\n".join(c3.js)) and len(dots) == 4
           and abs(dots[0] - 120) < 1.5 and abs(dots[-1] - 1590) < 1.5,
           f"--set panel=false: the panel's element stays (its entrance) with no background, border or shadow, the chart over the "
           f"frame (120, 60, 1680 x 960 - its points from 120 to 1590 px) ({pm and pm.group(1)}; {dots})")
        tm = re.search(r'<div class="rk-title"[^>]*style="[^"]*;top:([0-9.]+)px[^"]*">(.*?)</div>', h3)
        km = re.search(r'<div class="rk-kicker"[^>]*style="[^"]*;top:([0-9.]+)px[^"]*">([^<]*)</div>', h3)
        ok(tm and km and "background-clip:text" in tm.group(2) and "Fastest lap" in tm.group(2)
           and all(x.lower() in tm.group(2).lower() for x in (lk["accent"], lk["accent2"])) and km.group(2) == "RECORD"
           and float(km.group(1)) < float(tm.group(1)),
           f"... its title in the style's accent gradient (background-clip:text, {lk['accent']} -> {lk['accent2']}) under its "
           f"kicker 'RECORD' ({tm and tm.group(2)[:150]!r}; {km and km.groups()})")
        st = _stage_clip(h3)
        tr = re.search(r'<div id="' + re.escape(st[0]) + r'"[^>]*data-track-index="(\d+)"', h3) if st else None
        tc = re.search(r'class="clip tpl rk-park"[^>]*data-track-index="(\d+)"', h3)
        ok(st and tr and tc and int(tr.group(1)) < int(tc.group(1)) and "<video" not in h3,
           f"... it stands on the style's own stage: its stage helper's clip under the chart, never the shot's footage ({st})")
        _hf, h4, c4 = page_of(lambda c_: fn(c_, 0.0, 4.0, points=pts, title="Fastest lap", exit="park:tr"), total=4.5)
        pid = (ids_with(h4, "clip tpl rk-park") or ["none"])[0]
        ok(re.search(r'tl\.fromTo\("#' + re.escape(pid) + r'",\{scale:1,x:0,y:0\},\{scale:0\.\d+', "\n".join(c4.js)),
           f"... and with exit=park:tr it still parks: the park move on the chart's own clip ({pid})")
        pl = str(mod.STYLE.get("planner") or "").splitlines()
        lb = next((ln for ln in pl if f'"type":"{SID_K}_bare"' in ln), "")
        ld = next((ln for ln in pl if f'"type":"{SID_K}_line"' in ln), "")
        keys, ps = set(_top_keys(lb)) - {"type"}, set(__import__("inspect").signature(fn).parameters)
        ok("kicker" in keys and keys <= ps and ld.strip() == RK.DEVICES["line_chart"]["line"].replace("{w}", f"{SID_K}_line"),
           f"a no-panel pick's planner line writes its kicker - every key it writes a parameter -, a plain pick's line as before "
           f"({lb.strip()[:160]!r}; not parameters: {sorted(keys - ps)})")
        _hf, h6, c6 = page_of(lambda c_: fg(c_, 0.0, 4.0, rows=[["Trailer", 2023, 2024]], title="Road to launch"), total=4.5)
        size, rows = RK._title_fit(lk, "Road to launch", ctx=c6)
        want = (f'<div class="rk-title" style="position:absolute;left:64px;top:44px;right:64px;font-family:{RK._ff(lk)};'
                f'font-weight:{lk["dw"]};font-size:{size}px;line-height:1.05;color:{lk["light"]};letter-spacing:.01em">'
                f'Road to launch</div>')
        tg = re.search(r'<div class="rk-title"[^>]*>', h6)
        ok(rows == 1 and want in h6 and "rk-kicker" not in h6 and "background-clip" not in h6,
           f"... the Gantt's title exactly as before - no kicker, no gradient ({tg and tg.group(0)[:150]})")
        shutil.rmtree(os.path.join(U.DIR, "zz_kit_light"), ignore_errors=True)
        make_style("zz_kit_light", THEME_LIGHT)
        c5, o5 = kit_add("line_chart", "bare", "--set", "panel=false", sid="zz_kit_light")
        ml = load("zz_kit_light")
        dk = RK.look("zz_kit_light")["dark"]
        _hf, h5, _c = page_of(lambda c_: ml.zz_kit_light_bare(c_, 0.0, 4.0, points=pts, title="Eras", kicker="RECORD"),
                              theme="zz_kit_light", total=4.5)
        vs = [s_ for s_ in re.findall(r'<div class="rk-val" style="([^"]*)">', h5) if "color:" in s_]
        ok(c5 == 0 and '<div class="zkl-stage" style="position:absolute;inset:0"></div>' in h5 and len(vs) == 3
           and all(f"color:{dk}".lower() in s_.lower() for s_ in vs) and RK._rgba(dk, .72) in h5,
           f"... a LIGHT style's chart with no panel stands on its cream stage in its OWN dark ink ({dk}) - its light (cream) would "
           f"vanish there ({[s_[-44:] for s_ in vs]}; {o5.strip()[-80:]!r})")
        # 2026-11-26 (the kit review's P3 nit): the ink read what the style HAS (a stage helper or rule), not what was drawn - a
        # light style whose stage helper raises, with no stage rule, stood on the kit's DARK stage in its own dark ink
        shutil.rmtree(os.path.join(U.DIR, "zz_kit_light"), ignore_errors=True)
        make_style("zz_kit_light", THEME_LIGHT.replace(".zkl-stage{position:absolute;inset:0;background:#F3EDE2}\n", ""))
        theme_add(BAD_STAGE_ADD, sid="zz_kit_light")
        c7, o7 = kit_add("line_chart", "bare", "--set", "panel=false", sid="zz_kit_light")
        stage_helpers(["zz_kit_light_bad_stage"], sid="zz_kit_light")
        ml = load("zz_kit_light")
        lt = RK.look("zz_kit_light")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            _hf, h7, _c = page_of(lambda c_: ml.zz_kit_light_bare(c_, 0.0, 4.0, points=pts, title="Eras"),
                                  theme="zz_kit_light", total=4.5)
        vs = [s_ for s_ in re.findall(r'<div class="rk-val" style="([^"]*)">', h7) if "color:" in s_]
        ok(c7 == 0 and "zkl-stage" not in theme_txt("zz_kit_light") and GRAD in h7 and "zzk-half" not in h7
           and "zz_kit_light_bad_stage" in buf.getvalue() and len(vs) == 3 and lt["light"].lower() != lt["dark"].lower()
           and all(f"color:{lt['light']}".lower() in s_.lower() for s_ in vs),
           f"... a light style whose stage helper RAISES, with no stage rule: on the kit's dark stage its chart is in its LIGHT "
           f"ink ({lt['light']}) - what was drawn -, never its dark ({lt['dark']}) on that dark gradient "
           f"({[s_[-44:] for s_ in vs]}; {o7.strip()[-80:]!r})")


# ================================================================================================ 4e. Gantt labels (Fix 7a)
# 2026-11-26 (Video Reaper phase 2 fixes, Fix 7a): a Gantt bar's years were placed by a guessed width (16 px a letter) and, with
# no room after the bar, right-aligned BEFORE its start - over the names column for a bar from the axis' start; the cursor's
# pill read a fixed "NOW" wherever the cursor stopped (over 2014 too)
def _gantt_boxes(html, cls):
    """[(left, width, top, height, inline style, text)] of each <div class="<cls>"> of a Gantt page (None: not in px)"""
    out = []
    for m in re.finditer(r'<div class="' + re.escape(cls) + r'" style="([^"]*)">([^<]*)</div>', html):
        g = {k: float(v) for k, v in re.findall(r"(?:^|;)(left|width|top|height):(-?[\d.]+)px", m.group(1))}
        out.append((g.get("left"), g.get("width"), g.get("top"), g.get("height"), m.group(1), m.group(2)))
    return out


def _gantt_pill(html, js):
    """(its text, its box (left, right) in the panel where the cursor stops - None: not found) of a Gantt cursor's pill: the
    cursor's own left + its slide + the pill's offset from it"""
    mn = re.search(r'<div class="rk-now" style="position:absolute;left:(-?[\d.]+)px', html)
    mb = re.search(r'<b class="rk-nowlab"[^>]*style="([^"]*)">([^<]*)</b>', html)
    mx = re.search(r'\.rk-now",\{opacity:0,x:0\},\{opacity:1,x:(-?[\d.]+)', js)
    g = {k: float(v) for k, v in re.findall(r"(?:^|;)(left|width):(-?[\d.]+)px", mb.group(1))} if mb else {}
    if not (mn and mx and "left" in g and "width" in g):
        return (mb.group(2) if mb else None), None
    a = float(mn.group(1)) + float(mx.group(1)) + g["left"]
    return mb.group(2), (round(a, 1), round(a + g["width"], 1))


def s4e_gantt_labels():
    """2026-11-26 (Video Reaper phase 2 fixes, Fix 7a): a bar's years ('2008 - 2026') sat over the names column when the bar
    starts at the axis' start and leaves no room after it, and the cursor's pill read a fixed 'NOW' - over 2014 too. The years
    are measured and sit after the bar, else inside it (in the ink that reads on the bar), else before it - never left of the
    axis' start, never past the panel, smaller (24 down to 16 px) when none of those holds them; the pill reads the cursor's own
    year (the video's decimal mark) or the word the line says for that moment (cursor), inside the panel where it stops"""
    from studio import vlang as VL
    cross = lambda a, b: (min(a[0] + a[1], b[0] + b[1]) - max(a[0], b[0]) > 0.5           # noqa: E731
                          and min(a[2] + a[3], b[2] + b[3]) - max(a[2], b[2]) > 0.5)
    with unlocked(True):
        kit_style()
        c0, o0 = kit_add("gantt", "gantt")
        mod = load(SID_K)
        fg = getattr(mod, f"{SID_K}_gantt")
        lk = RK.look(SID_K)
        rows = [["STUDIO", 2008, 2026], ["TRAILER", 2023, 2024]]
        _hf, h1, c1 = page_of(lambda c: fg(c, 0.0, 5.0, rows=rows, title="Road to launch", now=2014), total=5.5)
        rg, br = _gantt_boxes(h1, "rk-grng"), _gantt_boxes(h1, "rk-bar")
        out_ = [f"{r[5]!r}: {r[0]} + {r[1]}" for r in rg if None in r[:2] or r[0] < 399 or r[0] + r[1] > 1344]
        two = len(rg) == 2 == len(br) and not out_
        ink = f"color:{RK._on(lk['accent'], lk)};"
        inside = (two and br[0][0] - 0.5 <= rg[0][0] and rg[0][0] + rg[0][1] <= br[0][0] + br[0][1] + 0.5
                  and ink in rg[0][4] + ";")
        hits = [f"{rg[i][5]!r} over row {j % 2 + 1}'s {'years' if j < 2 else 'bar'}" for i in range(2) if two
                for j, o in enumerate(rg + br) if j % 2 != i and cross(rg[i], o)]
        ok(c0 == 0 and two and inside and not hits,
           f"gantt: each bar's years sit right of the names column (left >= 399), inside the panel (<= 1344) - '2008 - 2026' "
           f"(a bar from the axis' start, no room after it) inside that bar, right-aligned in the ink that reads on it "
           f"({ink[6:-1]}) -, never over another row's bar or years ({o0.strip()[-80:] if c0 else ''}{out_}; inside {inside}; "
           f"{hits}; {[r[4][:60] for r in rg]})")
        txt, _box = _gantt_pill(h1, "\n".join(c1.js))
        ok(txt == "2014" and "NOW" not in h1,
           f"... the cursor's pill reads its own year (2014), never a fixed NOW ({txt!r}; NOW on the page: {'NOW' in h1})")
        _hf, h2, c2 = page_of(lambda c: fg(c, 0.0, 5.0, rows=rows, now=2014, cursor="TODAY"), total=5.5)
        was = VL.current()
        try:
            VL.use("fr")
            _hf, h3, c3 = page_of(lambda c: fg(c, 0.0, 5.0, rows=[["Trailer", 2023, 2025.5]], now=2025.5), total=5.5)
        finally:
            VL.use(was)
        t2, t3 = _gantt_pill(h2, "\n".join(c2.js))[0], _gantt_pill(h3, "\n".join(c3.js))[0]
        ok(t2 == "TODAY" and t3 == "2025,5",
           f"... or the word the line says for that moment (cursor=\"TODAY\": {t2!r}); a French video's 2025.5 in its own "
           f"decimal mark ({t3!r})")
        ends = {}
        for cur in ("", "THIS WEEK"):
            _hf, h4, c4 = page_of(lambda c, cur=cur: fg(c, 0.0, 5.0, rows=[["Launch window", 2020, 2026]], now=2026.9,
                                                         cursor=cur), total=5.5)
            ends[cur or "its year"] = _gantt_pill(h4, "\n".join(c4.js))
        bad = {k: v for k, v in ends.items() if not v[1] or v[1][0] < 23.5 or v[1][1] > 1336.5}
        ok(not bad and ends["THIS WEEK"][0] == "THIS WEEK",
           f"... where a cursor stops at the axis' end, its pill - its year, a 2-word cursor - stays inside the panel "
           f"(24 - 1336) ({ends})")
        st = dict(mod.STYLE, id=SID_K, user=True)
        line = next((ln for ln in st["planner"].splitlines() if f'"type":"{SID_K}_gantt"' in ln), "")
        keys = set(_top_keys(line)) - {"type"}
        params = set(__import__("inspect").signature(fg).parameters)
        ok({"now", "cursor"} <= keys <= params,
           f"... its planner line offers the cursor's word (\"cursor\": NOW / TODAY, when the line says it); every key it "
           f"writes is a parameter ({sorted(keys)}; not one: {sorted(keys - params)})")
        wt = RK.DEVICES["gantt"]["what"]
        ok("NOW" not in wt and "its year" in wt and "the word the line says" in wt,
           f"... and the device's own words (borrow --find rows, the borrow line) say so - a cursor sliding to now, its year or "
           f"the word the line says, never 'a NOW cursor' (the kit review's P5 nit: {wt!r})")
        _hf, h5, _c5 = page_of(lambda c: fg(c, 0.0, 5.0, rows=[["EARLY", 2008, 2009], ["LATE", 2025, 2026.5]]), total=5.5)
        rg5, br5 = _gantt_boxes(h5, "rk-grng"), _gantt_boxes(h5, "rk-bar")
        late = rg5[1] if len(rg5) == 2 == len(br5) and None not in rg5[1][:2] else None
        big = [["A", 1000000000, 1000000001], ["B", 1000000005, 1000000010], ["C", 1000000013, 1000000014]]
        _hf, h6, _c6 = page_of(lambda c: fg(c, 0.0, 5.0, rows=big), total=5.5)
        rg6 = _gantt_boxes(h6, "rk-grng")
        sz6 = [float((re.search(r"font-size:([\d.]+)px", r[4]) or [0, 0])[1]) for r in rg6]
        bad6 = [f"{r[5]!r}: {r[0]} + {r[1]} at {s_} px" for r, s_ in zip(rg6, sz6)
                if None in r[:2] or r[0] < 399 or r[0] + r[1] > 1344 or not 16 <= s_ <= 24]
        ok(late and abs(late[0] + late[1] - (br5[1][0] - 14)) < 1.0 and late[0] >= 399 and "color:rgba(" in late[4]
           and len(rg6) == 3 and not bad6,
           f"... a short bar at the axis' end has its years BEFORE it (in the dim ink, right of the names column); years "
           f"too long for any place at 24 px (10 digits) still sit right of the names column and inside the panel, 24 down "
           f"to 16 px ({late and late[:2]}; {bad6})")
        names = [["THE STUDIO YEARS BEFORE THE REVEAL", 2008, 2026], ["SECOND TRAILER AND SCREENSHOTS", 2023, 2024]]
        hf7, _h7, _c7 = page_of(lambda c: fg(c, 0.0, 5.0, rows=names, now=2014), total=5.5)
    exe, _pup = chrome()
    if not exe:
        print("  skip  (Gantt labels) the studio's headless Chrome or node_modules/puppeteer-core is not on this PC")
        return
    g7 = measure([(os.path.join(hf7, "index.html"), {"lab": ".rk-glab", "rng": ".rk-grng"})])[0]
    labs7, rngs7 = g7.get("lab") or [], g7.get("rng") or []
    bad7 = [f"{r['text']!r} over {lb['text'][:18]!r}" for r in rngs7 for lb in labs7 if _over(_ink(r), _ink(lb))]
    bad7 += [f"{r['text']!r} at {_ink(r)[0]:.0f}-{_ink(r)[2]:.0f}" for r in rngs7
             if _ink(r)[0] < 280 + 399 or _ink(r)[2] > 280 + 1344]
    ok(len(rngs7) == 2 == len(labs7) and not bad7,
       f"... laid out by the studio's headless Chrome (long names fill the names column): no bar's years over a row's "
       f"name, all of them right of it and inside the panel ({bad7})")


# ================================================================================================ 4d. a line chart: its curve, a marker
def lc_cubic(html):
    """a smooth line chart's rk-line path -> (its start (x, y), [(c1, c2, its end)] per segment) - None: no 'M x y C ...' path"""
    m = re.search(r'<path class="rk-line" d="(M[^"]*C[^"]*)"', html)
    v = [float(x) for x in re.findall(r"-?[0-9.]+", m.group(1))] if m and not re.search(r"[LZ]", m.group(1)) else []
    if len(v) < 8 or (len(v) - 2) % 6:
        return None
    return (v[0], v[1]), [((v[i], v[i + 1]), (v[i + 2], v[i + 3]), (v[i + 4], v[i + 5])) for i in range(2, len(v), 6)]


def lc_cubic_pts(start, segs):
    """a cubic path sampled about every px -> [[(x, y), ...] per segment]"""
    out, p0 = [], start
    for c1, c2, p3 in segs:
        n = max(8, int(math.ceil(abs(p3[0] - p0[0]) + abs(p3[1] - p0[1]))))
        out.append([tuple((1 - u) ** 3 * p0[j] + 3 * (1 - u) ** 2 * u * c1[j] + 3 * (1 - u) * u * u * c2[j] + u ** 3 * p3[j]
                          for j in (0, 1)) for u in (i / float(n) for i in range(n + 1))])
        p0 = p3
    return out


def lc_marks(html):
    """a line chart's markers -> [(its x, its pill's box [left, top, width, height] in the panel - None: no pill, its text)]"""
    out = []
    for st, inner in re.findall(r'<div class="rk-marker" style="([^"]*)">(.*?)</div>', html):
        p = re.search(r'<b class="rk-mlab"[^>]*style="([^"]*)">([^<]*)</b>', inner)
        g = {k: float(v) for k, v in re.findall(r"(?:^|;)(left|top|width|height):(-?[0-9.]+)px", p.group(1))} if p else {}
        x = float(re.search(r"left:(-?[0-9.]+)px", st).group(1))
        out.append((x, [x + g.get("left", 0.0), g.get("top", 0.0), g.get("width", 0.0), g.get("height", 0.0)] if p else None,
                    p.group(2) if p else ""))
    return out


def s4d_line_curve_marker():
    """2026-11-26 (Video Reaper phase 2, fix 6 extras - a re-reap's line chart): the reference drew its trend as a SMOOTH curve
    and marked the moment its narrator names on it with a dashed line + its label ("STARS LOST") - the kit had straight segments
    only. curve="smooth" draws a MONOTONE cubic through the points (each segment between its own two points: never under the
    baseline, never into the title), still drawing itself to each dot on its word; marker = [at, "label"] stands a dashed line +
    its label where a point's label - or a value on a value axis - is, entering as the line reaches it; one with no place there
    is left out, said in one line"""
    kit_style()
    pts, times = [["0", 12], ["10S", 30], ["30S", 22], ["40S", 48]], [1.0, 1.8, 2.6, 3.4]
    rx_pop = r'\.rk-dot:nth-of-type\((\d+)\)",\{[^}]*\},\{[^}]*\},([\d.]+)\)'
    rx_mark = r'\.rk-marker",\{opacity:0,scaleY:0\},\{[^}]*\},([\d.]+)\)'
    rx_col = r'\.rk-col:nth-of-type\((\d+)\)",\{scaleY:0\},\{scaleY:1[^}]*\},([\d.]+)\)'
    with unlocked(True):
        c1, o1 = kit_add("line_chart", "smooth", "--set", "curve=smooth")
        kit_add("line_chart", "line")
        kit_add("line_chart", "bars", "--set", "mode=bars")
        mod = load(SID_K)
        lk = RK.look(SID_K)
        fs, fl, fb = (getattr(mod, f"{SID_K}_{w}") for w in ("smooth", "line", "bars"))
        _hf, h, c = page_of(lambda c_: fs(c_, 0.5, 5.0, points=pts, title="Top speed", times=times), total=6.0)
        js = "\n".join(c.js)
        cv = lc_cubic(h)
        dots = [(float(x) + 13, float(y) + 13) for x, y in re.findall(
            r'class="rk-dot" style="position:absolute;left:(-?[0-9.]+)px;top:(-?[0-9.]+)px', h)]
        ends = [cv[0]] + [s_[2] for s_ in cv[1]] if cv else []
        ok(c1 == 0 and cv and len(dots) == 4 and len(ends) == 4 and "    curve: " in o1
           and all(abs(a[0] - b[0]) <= 0.5 and abs(a[1] - b[1]) <= 0.5 for a, b in zip(dots, ends)),
           f"line_chart --set curve=smooth: ONE 'M x y C ...' path, every dot a segment's end; borrow lists its look curve "
           f"(dots {[(round(x), round(y)) for x, y in dots]}, ends {[(round(x), round(y)) for x, y in ends]}; "
           f"{o1.strip()[-80:]!r})")
        bad = []
        for data in (pts, [["0", 0], ["10S", 0], ["30S", 40], ["40S", 2]], [["2019", 5], ["2020", 48], ["2021", 47], ["2022", 4]]):
            _hf, hh, _c = page_of(lambda c_, d_=data: fs(c_, 0.0, 4.0, points=d_, title="Top speed"), total=4.5)
            cv_ = lc_cubic(hh)
            gy = [float(y) for y in re.findall(r'<line x1="[0-9.]+" x2="[0-9.]+" y1="([0-9.]+)"', hh)]
            if not cv_ or len(gy) != 5:
                bad.append(f"{[d_[0] for d_ in data]}: no curve ({bool(cv_)}) / no plot ({gy})")
                continue
            p0 = cv_[0]
            for (_c1, _c2, p3), smp in zip(cv_[1], lc_cubic_pts(*cv_)):
                ys = [y for _x, y in smp]
                if min(ys) < max(gy[0], min(p0[1], p3[1])) - 1 or max(ys) > min(gy[-1], max(p0[1], p3[1])) + 1:
                    bad.append(f"{[d_[0] for d_ in data]}: {min(ys):.1f}-{max(ys):.1f} px between {p0[1]:.1f} and {p3[1]:.1f} "
                               f"(the plot {gy[0]:.0f}-{gy[-1]:.0f})")
                p0 = p3
        ok(not bad, f"... a MONOTONE curve - each segment between its own two points, so never under the baseline (a run of 0s) "
                    f"nor past its peak into the title (a plateau): sampled every px, inside the plot ({bad})")
        lid = re.search(r'tl\.fromTo\("#([\w-]+) \.rk-line"', js)
        sel = f"#{lid.group(1)} .rk-line" if lid else "#none .rk-line"
        L = inline(h, sel).get("strokeDashoffset")
        da = re.search(r'class="rk-line"[^>]*stroke-dasharray:([0-9.]+) ([0-9.]+);', h)
        straight = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(dots, dots[1:]))
        smp_ = lc_cubic_pts(*cv) if cv else []
        lens = [sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(s_, s_[1:])) for s_ in smp_]
        sch = [tuple(float(x) for x in g_) for g_ in re.findall(
            r'\.rk-line",\{strokeDashoffset:([0-9.]+)\},\{strokeDashoffset:([0-9.]+),duration:([0-9.]+)[^}]*\},([0-9.]+)\)', js)]
        pops = {int(k): float(t) for k, t in re.findall(rx_pop, js)}
        ok(L and da and abs(float(da.group(1)) - L) < 0.11 and float(da.group(2)) > L and L >= straight - 0.5 and len(sch) == 3
           and len(lens) == 3 and all(abs((a - b) - n_) <= 1.0 and abs(t + d - pops.get(i + 2, -9.0)) <= 0.011
                                      for i, ((a, b, d, t), n_) in enumerate(zip(sch, lens))),
           f"... drawn along its cubic's length: dashoffset L = its dash ({da and da.groups()} / {L}; the gap past the whole curve), "
           f"longer than the straight line ({straight:.1f}); each segment's tween as long as its cubic, ending on its dot's pop "
           f"({[(round(a - b, 1), round(t + d, 3)) for a, b, d, t in sch]} / {[round(x, 1) for x in lens]} / {pops})")
        seg0 = min([t for _a, _b, _d, t in sch] or [0.0])
        ts = frames(0.5, 5.4)
        got = gsap_play(js, h, [(sel, "strokeDashoffset")], ts) if lid and L else {}
        bad = []
        for kind_, rows in got.items():
            vs = [r_[0] for r_ in rows]
            if any(v is None or abs(v - L) > 0.5 for t, v in zip(ts, vs) if t < seg0 - 0.01):
                bad.append(f"{kind_}: drawn before its first segment ({seg0:.2f} s)")
            if kind_ == "seq" and any(b > a + 0.5 for a, b in zip(vs, vs[1:])):
                bad.append("seq: it un-draws on the way")
            if vs and (vs[-1] is None or abs(vs[-1]) > 0.5):
                bad.append(f"{kind_}: {vs[-1]} left at the end")
        ok(bool(got) and not bad, f"... ON SCREEN (GSAP, seeked like the renderer): nothing of it before its first segment, then "
                                  f"it only grows, whole at the end ({bad or 'L ' + str(L)})")
        flat = [p for s_ in smp_ for p in s_]
        vals_ = lc_vals(h)
        crossed = [t for b, t, _p in vals_ if any(b[0] < x < b[0] + b[2] and b[1] < y < b[1] + b[3] for x, y in flat)]
        ok(len(vals_) == 4 and flat and all(t.strip() for _b, t, _p in vals_) and not crossed,
           f"... no value on the curve - each value's box clear of it, none left out (the crossing test reads the curve's own "
           f"samples) ({[t for _b, t, _p in vals_]}; crossed {crossed})")
        _hf, h2, _c = page_of(lambda c_: fl(c_, 0.5, 5.0, points=pts, title="Top speed", times=times), total=6.0)
        ok(re.search(r'<path class="rk-line" d="M[0-9. L]+"', h2)
           and re.search(r'class="rk-line"[^>]*stroke-dasharray:[0-9.]+;', h2),
           "... the straight line (the default) keeps its corners ('M ... L ...') and its one-value dasharray, as before")
        before = theme_txt()
        r2 = kit_add("line_chart", "wavy", "--set", "curve=wavy")
        ok(r2[0] != 0 and theme_txt() == before and all(x in r2[1] for x in ("curve", '"straight"', '"smooth"')),
           f"--set curve=wavy is refused - the key and the values it takes named, theme.py as it was ({r2[1].strip()[-140:]!r})")
        _hf, h3, c3 = page_of(lambda c_: fl(c_, 0.5, 5.0, points=pts, title="Top speed", times=times,
                                           marker=["30S", "STARS LOST"]), total=6.0)
        js3, m3, d3 = "\n".join(c3.js), lc_marks(h3), lc_dots(h3)
        pp3, t3 = {int(k): float(t) for k, t in re.findall(rx_pop, js3)}, [float(t) for t in re.findall(rx_mark, js3)]
        top = RK._title_bottom(lk, "Top speed", ctx=c3) + 8
        b3 = m3[0][1] if len(m3) == 1 else None
        ok(len(m3) == 1 and len(d3) == 4 and abs(m3[0][0] - d3[2]) <= 1 and m3[0][2] == "STARS LOST" and b3
           and b3[0] >= 0 and b3[0] + b3[2] <= 1360 and b3[1] >= top - 0.5 and b3[1] + b3[3] <= 760
           and len(t3) == 1 and t3[0] >= pp3.get(3, 99.0) - 0.05,
           f"marker ['30S', 'STARS LOST']: ONE dashed rk-marker at the 30S dot's x, its label in a pill inside the panel under "
           f"the title, entering as the line reaches that dot ({m3}; dots {d3}; at {t3} / the dot's pop {pp3.get(3)})")
        _hf, h4, c4 = page_of(lambda c_: fs(c_, 0.5, 5.0, points=pts, times=times, marker={"at": "20S", "label": "HALFWAY"}),
                              total=6.0)
        js4, m4, d4 = "\n".join(c4.js), lc_marks(h4), lc_dots(h4)
        pp4, t4 = {int(k): float(t) for k, t in re.findall(rx_pop, js4)}, [float(t) for t in re.findall(rx_mark, js4)]
        ok(len(m4) == 1 and len(d4) == 4 and abs(m4[0][0] - (d4[1] + d4[2]) / 2) <= 1 and len(t4) == 1
           and pp4.get(2, 99.0) < t4[0] < pp4.get(3, -1.0),
           f"... a value between two points (20S - a dict marker, on the smooth curve): halfway between the 10S and 30S dots, "
           f"entering between their pops ({m4}; dots {d4}; at {t4} / pops {pp4})")
        words3, buf = [["Jan", 10], ["Feb", 30], ["Mar", 20]], io.StringIO()
        with contextlib.redirect_stdout(buf):
            _hf, h5, _c = page_of(lambda c_: fl(c_, 0.0, 4.0, points=pts, marker=["90S", "LATER"]), total=4.5)
            _hf, h6, _c = page_of(lambda c_: fl(c_, 0.0, 4.0, points=words3, marker=["1.5", "LATER"]), total=4.5)
            _hf, h7, _c = page_of(lambda c_: fl(c_, 0.0, 4.0, points=words3, marker=["feb", "LAUNCH"]), total=4.5)
        said = buf.getvalue().splitlines()
        s5, s6 = [x for x in said if "'90S'" in x], [x for x in said if "'1.5'" in x]
        m7, d7 = lc_marks(h7), lc_dots(h7)
        ok('class="rk-marker"' not in h5 + h6 and len(s5) == 1 and len(s6) == 1 and len(m7) == 1 and len(d7) == 3
           and abs(m7[0][0] - d7[1]) <= 1,
           f"... one with no place is left out, said in ONE line - 90S off its 0 - 40S axis, a value (1.5) on an evenly spaced "
           f"axis of words; a label matches in any case ('feb': Feb's dot) ({s5} {s6}; {m7} / {d7})")
        _hf, h8, c8 = page_of(lambda c_: fb(c_, 0.5, 5.0, points=pts, times=times, curve="smooth",
                                           marker=["30S", "STARS LOST"]), total=6.0)
        js8, m8, cols = "\n".join(c8.js), lc_marks(h8), lc_cols(h8)
        g8, t8 = {int(k): float(t) for k, t in re.findall(rx_col, js8)}, [float(t) for t in re.findall(rx_mark, js8)]
        mid = cols[2][0] + cols[2][2] / 2 if len(cols) == 4 else -99.0
        ok('class="rk-line"' not in h8 and len(cols) == 4 and len(m8) == 1 and abs(m8[0][0] - mid) <= 1 and len(t8) == 1
           and abs(t8[0] - g8.get(3, -9.0)) <= 0.05,
           f"... bars mode ignores curve and stands the marker at that x - the 30S column's middle, rising with it ({m8}; "
           f"columns {[round(q[0] + q[2] / 2, 1) for q in cols]}; at {t8} / {g8})")
        pl = str(mod.STYLE.get("planner") or "").splitlines()
        bad = []
        for w in ("line", "smooth"):
            ln = next((x for x in pl if f'"type":"{SID_K}_{w}"' in x), "")
            keys = set(_top_keys(ln)) - {"type"}
            ps = set(__import__("inspect").signature(getattr(mod, f"{SID_K}_{w}")).parameters)
            if "marker" not in keys or not keys <= ps or "only when the line names that moment" not in ln:
                bad.append(f"{w}: {sorted(keys - ps)} {ln.strip()[:170]!r}")
        ok(not bad, f"its planner line offers the marker - [<a point's label>, <what happened there>], only when the line names "
                    f"that moment - and every key it writes is a parameter ({bad})")


# ================================================================================================ 4f. Gantt pills (Fix 7b)
# 2026-11-26 (Video Reaper phase 2 fixes, Fix 7b): a reference's timeline of rounded pills on thin rails - each row's name INSIDE
# its pill, no names column - had no look of the kit's: its Gantt always drew bars beside a names column (bars="pills" now)
def _pill_boxes(html):
    """[(left, width, top, height, inline style, its label)] of each pill (<div class="rk-bar rk-pill">) of a Gantt page"""
    out = []
    for m in re.finditer(r'<div class="rk-bar rk-pill" style="([^"]*)">(?:<b class="rk-plab"[^>]*>([^<]*)</b>)?</div>', html):
        g = {k: float(v) for k, v in re.findall(r"(?:^|;)(left|width|top|height):(-?[\d.]+)px", m.group(1))}
        out.append((g.get("left"), g.get("width"), g.get("top"), g.get("height"), m.group(1), m.group(2) or ""))
    return out


def s4f_gantt_pills():
    """2026-11-26 (Video Reaper phase 2 fixes, Fix 7b): bars="pills" (filed with --set) - no names column (the axis from x 64), a
    thin rail a row with the row's pill on it (one '.rk-bar' a row: '.rk-bar:nth-of-type(k)' still names row k), its label INSIDE
    the pill in the ink that reads on it, one size for all, revealed with it by a clip (never squashed by a scaleX), its years
    following it when both fit; a label too long for its pill even at 18 px beside it - never over a pill, never left of the
    axis; the default bars page as before"""
    over = lambda a, b: (min(a[0] + a[1], b[0] + b[1]) - max(a[0], b[0]) > 0.5           # noqa: E731
                         and min(a[2] + a[3], b[2] + b[3]) - max(a[2], b[2]) > 0.5)
    panel = lambda c: next((e for e in c.els if "rk-panel" in e), "")                     # noqa: E731
    with unlocked(True):
        kit_style()
        cb, _ob = kit_add("gantt", "gantt")
        cp, op = kit_add("gantt", "pills", "--set", "bars=pills")
        mod = load(SID_K)
        fg, fp = getattr(mod, f"{SID_K}_gantt"), getattr(mod, f"{SID_K}_pills")
        lk = RK.look(SID_K)
        rows, tms = [["STUDIO", 2008, 2016], ["TRAILERS", 2014, 2022], ["LAUNCH", 2020, 2026]], [0.8, 2.0, 3.2]
        kw = dict(rows=rows, title="Road to launch", now=2024, times=tms)
        _hf, _h1, c1 = page_of(lambda c: fp(c, 0.0, 5.0, **kw), total=5.5)
        p1, js1 = panel(c1), "\n".join(c1.js)
        pl, rl = _pill_boxes(p1), _gantt_boxes(p1, "rk-rail")
        rails = re.search(r'<div class="rk-rails" style="[^"]*">((?:<div class="rk-rail" style="[^"]*"></div>)*)</div>', p1)
        labs = re.findall(r'<b class="rk-plab" style="[^"]*;font-size:(\d+)px;color:([^;"]+);', p1)
        on_rail = [r for r, p in zip(rl, pl) if None not in r[:4] and abs(r[0] - 64) < 0.05 and abs(r[1] - 1216) < 0.05
                   and r[3] == 2 and abs(r[2] + 1 - (p[2] + p[3] / 2)) < 0.6]
        inks = [RK._on(lk[a], lk) for a in ("accent", "accent2", "accent")]
        ok(cb == 0 and cp == 0 and "    bars: " in op and "rk-glab" not in p1 and rails and rails.group(1).count("rk-rail") == 3
           and len(pl) == 3 == len(rl) == len(on_rail) and [p[5] for p in pl] == ["STUDIO", "TRAILERS", "LAUNCH"]
           and abs(pl[0][0] - 64) < 0.05 and all(abs(p[3] - 0.7 * 96) < 0.2 for p in pl) and len({s for s, _c in labs}) == 1
           and [c for _s, c in labs] == inks,
           f"gantt bars=\"pills\" (filed with --set): no names column (no rk-glab); one thin rail a row in .rk-rails (the axis' "
           f"width, from x 64) and on it the row's pill ('rk-bar rk-pill', 0.7 x the row's height) holding its label - one size "
           f"for all, in the ink that reads on its pill ({op.strip()[-80:] if cp else ''}; rails {[r[:4] for r in rl]}; pills "
           f"{[(p[0], p[1], p[5]) for p in pl]}; labels {labs})")
        clip_t = {int(n): float(t) for n, t in re.findall(
            r'tl\.fromTo\("#[\w-]+ \.rk-bar:nth-of-type\((\d+)\)",\{clipPath:"inset\(0 100% 0 0\)"\},'
            r'\{clipPath:"inset\(0 0% 0 0\)",duration:0\.6[^}]*\},([\d.]+)\)', js1)}
        _hf, _h0, c0 = page_of(lambda c: fg(c, 0.0, 5.0, **kw), total=5.5)
        p0, js0 = panel(c0), "\n".join(c0.js)
        bar_t = {int(n): float(t) for n, t in
                 re.findall(r'\.rk-bar:nth-of-type\((\d+)\)",\{scaleX:0\},\{scaleX:1[^}]*\},([\d.]+)\)', js0)}
        ok(sorted(clip_t) == [1, 2, 3] and all(abs(clip_t[k + 1] - t) < 0.35 for k, t in enumerate(tms)) and clip_t == bar_t
           and not re.search(r'\.rk-bar[^"]*",\{scaleX', js1)
           and all("clip-path:inset(0 100% 0 0)" in p[4] and "scaleX" not in p[4] for p in pl),
           f"... each pill revealed by a clip on '.rk-bar:nth-of-type(k)' (inset(0 100% 0 0) -> inset(0 0% 0 0)) at its row's "
           f"time - the bars' own selector and time -, never a scaleX that would squash its label (pills {clip_t}, bars {bar_t})")
        rows3 = [["STUDIO", 2008, 2020], ["TRAILERS", 2019, 2023], ["GRAND RELEASE WINDOW", 2025, 2026]]
        _hf, _h3, c3 = page_of(lambda c: fp(c, 0.0, 5.0, rows=rows3, title="Road to launch", times=tms), total=5.5)
        p3, js3 = panel(c3), "\n".join(c3.js)
        pl3, sd, rg3 = _pill_boxes(p3), _gantt_boxes(p3, "rk-pside"), _gantt_boxes(p3, "rk-grng")
        box = sd[0] if len(sd) == 1 and None not in sd[0][:4] else None
        hits = [p[5] or f"pill {i + 1}" for i, p in enumerate(pl3) if box and None not in p[:4] and over(box, p)]
        hits += [f"range {r[5]!r}" for r in rg3 if box and None not in r[:4] and over(box, r)]
        out_ = [r[5] for r in rg3 if None in r[:2] or r[0] < 64 - 0.05 or r[0] + r[1] > 1336 + 0.5]
        tin = re.search(r'\.rk-pside:nth-of-type\(1\)",\{opacity:0\},\{opacity:1[^}]*\},([\d.]+)\)', js3)
        ok(box and box[5] == "GRAND RELEASE WINDOW" and len(pl3) == 3 and pl3[2][5] == "" and box[0] >= 64 - 0.05
           and box[0] + box[1] <= 1336 + 0.5 and abs(box[2] - pl3[2][2]) < 0.05 and f"color:{lk['light']};" in box[4]
           and not hits and not out_ and tin and float(tin.group(1)) >= tms[2] - 0.01,
           f"... a 1-year row too short for 'GRAND RELEASE WINDOW' even at 18 px: its label BESIDE its pill on its row, in the "
           f"light ink - never over a pill or a range, never left of the axis (64) or past the panel - in as its pill opens "
           f"(label {box and box[:4]}; over {hits}; ranges out {out_}; in at {tin and tin.group(1)})")
        rg1 = _gantt_boxes(p1, "rk-grng")
        follow = len(rg1) == 3 == len(pl) and all(None not in r[:4] + p[:4] and p[0] + 18 < r[0] and r[0] + r[1] <= p[0] + p[1] - 17.5
                                                  and abs(r[2] - p[2]) < 0.05 for r, p in zip(rg1, pl))
        r2 = rg3[1] if len(rg3) == 3 == len(pl3) and None not in rg3[1][:2] else None
        ok(follow and f"color:{RK._rgba(inks[0], .8)};" in rg1[0][4] and r2 and r2[0] >= pl3[1][0] + pl3[1][1] + 13.5,
           f"... each row's years follow its label INSIDE its pill when both fit (in the pill's ink), else outside the pill by "
           f"the bars' own rule - after it here ({[r[:2] for r in rg1]}; a short pill's years at {r2 and r2[:2]})")
        before = theme_txt()
        rd = kit_add("gantt", "gantt_dots", "--set", "bars=dots")
        kept = theme_txt() == before
        st = dict(mod.STYLE, id=SID_K, user=True)
        line = next((ln for ln in st["planner"].splitlines() if f'"type":"{SID_K}_pills"' in ln), "")
        keys = set(_top_keys(line)) - {"type"}
        params = set(__import__("inspect").signature(fp).parameters)
        ok(rd[0] != 0 and kept and all(x in rd[1] for x in ("bars='dots'", '"bars"', '"pills"')) and "'bars': 'pills'" in before
           and 'bars "pills"' in line and keys <= params,
           f"... --set bars=dots is refused (the values it takes named, theme.py as it was); bars=pills is filed - its planner "
           f"line says so, every key it writes a parameter ({rd[1].strip()[-140:]!r}; {line[-60:]!r}; not one: "
           f"{sorted(keys - params)})")
        _hf, _h5, c5 = page_of(lambda c: fg(c, 0.0, 5.0, bars="bars", **kw), total=5.5)
        _hf, _h6, c6 = page_of(lambda c: fg(c, 0.0, 5.0, bars=None, **kw), total=5.5)
        b0 = _gantt_boxes(p0, "rk-bar")
        same = [(x.els, x.js) == (c0.els, c0.js) for x in (c5, c6)]
        marks = [x for x in ("rk-pill", "rk-rail", "rk-pside", "rk-plab", "clip-path") if x in p0]
        marks += ["a clip tween"] if re.search(r'\.rk-bar[^"]*",\{clipPath', js0) else []
        ok(all(same) and not marks and p0.count('class="rk-glab"') == 3 and p0.count("transform:scaleX(0)") == 3 and len(b0) == 3
           and abs(b0[0][0] - 400) < 0.05 and all(None not in b[:4] and abs(b[3] - 0.56 * 96) < 0.2 for b in b0)
           and len(bar_t) == 3,
           f"... the default look (bars): the page as before - the names column (rk-glab), the bars from x 400 at 0.56 x the "
           f"row's height growing by their scaleX, no pill, rail or clip; bars=\"bars\" and a planner's null draw the very same "
           f"page (same {same}; {marks}; bars {[b[:4] for b in b0]})")
        # 2026-11-26 (the kit review's P6 nit): a zero-length row just before the axis' end (2026.99: gantt rounds its axis' end
        # UP past every row's end - 2027 -, so a 2026 row stands at 976 px, never at the end) had its pill from 1277 to ~1344 px,
        # past the axis and the panel's 24 px margin; it ends on the axis' end now, as wide as before
        _hf, _h7, c7 = page_of(lambda c: fp(c, 0.0, 5.0, rows=[["TRAILER", 2023, 2024], ["LAUNCH", 2026.99, 2026.99]],
                                            title="Road to launch"), total=5.5)
        pl7 = _pill_boxes(panel(c7))
        end7 = pl7[1] if len(pl7) == 2 and None not in pl7[1][:4] else None
        ok(end7 and abs(end7[0] + end7[1] - 1280) < 0.15 and abs(end7[1] - end7[3]) < 0.15,
           f"... a zero-length row just before the axis' end (2026.99): its pill ENDS on the axis' end (1280 px) - never past "
           f"it, nor past the panel's 24 px margin -, as wide as it is high, as before ({[p[:4] for p in pl7]})")


# ================================================================================================ 5. paper card
def s5_paper():
    kit_style()
    with unlocked(True):
        kit_add("paper_card", "paper")
        mod = load(SID_K)
        fp = getattr(mod, f"{SID_K}_paper")
        hf, html, ctx = page_of(lambda c: fp(c, 0.0, 5.0, title="Police report", lines=["Suspect: unknown", "Car: red coupe"],
                                             kicker="CASE FILE", stamp_text="CLASSIFIED", entry="drop", times=[1.2, 2.0]), total=5.5)
        js = "\n".join(ctx.js)
        ok("feTurbulence" in html and "rk-paper" in html and re.search(r"box-shadow:[^;\"]*rgba\(0,\s*0,\s*0", html),
           "paper_card: a paper texture (an SVG grain) with a soft shadow")
        ok(re.search(r'\.rk-paper",\{[^}]*y:-[\d.]+[^}]*\}', js) and re.search(r'\.rk-paper",\{[^}]*scale:1\.\d+', js),
           "... the 'drop' entrance: from above, slightly bigger, it lands")
        ok("CLASSIFIED" in html and re.search(r'\.rk-stamp",\{[^}]*scale:[2-9]', js), "... a stamp that slams on")
        ln = sorted(float(x) for x in re.findall(r'\.rk-ln:nth-of-type\(\d+\)",\{[^}]*\},\{[^}]*\},([\d.]+)\)', js))
        ok(len(ln) == 2 and abs(ln[0] - 1.2) < 0.3 and abs(ln[1] - 2.0) < 0.3, f"... its lines on their words (times) {ln}")
        hf, html2, ctx2 = page_of(lambda c: fp(c, 0.0, 4.0, title="Memo", lines=["Line one"], entry="slide"), total=4.5)
        ok(re.search(r'\.rk-paper",\{[^}]*x:-?[\d.]{3,}', "\n".join(ctx2.js)), "... the 'slide' entrance: from the side")
        ok(PINK.lower() in html.lower() and NIGHT.lower() in html.lower(), "... the style's accent (stamp) and its dark as the ink")
        # 2026-11-16 review: the stamp's shake was a fromTo {x:0} on the paper - made last, it overwrote the slide's start x:-1400, so
        # the card showed in place, tilted, for the 0.1 s before it jumped off-screen and slid in. Played by GSAP like the renderer
        hf, html3, ctx3 = page_of(lambda c: fp(c, 0.0, 4.0, title="Memo", lines=["Line one"], stamp_text="SEALED", entry="slide"),
                                  total=4.5)
        js3 = "\n".join(ctx3.js)
        m = re.search(r'tl\.fromTo\("#([\w-]+) \.rk-paper",\{opacity:1,x:(-?[\d.]+)[^}]*\},\{[^}]*\},([\d.]+)\)', js3)
        bad = ["no slide entrance"] if not m else []
        if m:
            dx, a_ = float(m.group(2)), float(m.group(3))
            ts = frames(0.0, 3.9)
            got = gsap_play(js3, html3, [(f"#{m.group(1)} .rk-paper", "x")], ts)
            for kind_, rows in got.items():
                early = [r_[0] for t, r_ in zip(ts, rows) if t < a_ - 0.005]
                late = [r_[0] for t, r_ in zip(ts, rows) if t > a_ + 0.62]
                if any(v is None or abs(v - dx) > 1 for v in early):
                    bad.append(f"{kind_}: x {early[0]} before its entrance at {a_:.2f} s (off-screen is {dx:.0f})")
                if any(v is None or not -0.5 <= v <= 6.5 for v in late):
                    bad.append(f"{kind_}: x {[v for v in late if v is None or not -0.5 <= v <= 6.5][:1]} after it landed")
        ok(not bad, f"paper_card 'slide' + a stamp ON SCREEN (GSAP): off-screen until it slides in - never shown in place before its "
                    f"entrance -, the stamp's shake only after it landed ({bad})")


# ================================================================================================ 5b. paper card portrait (Fix 10a)
# 2026-11-26 (Video Reaper phase 2 fixes, Fix 10a): the paper card had ONE look - a landscape card of typed facts - and a [label,
# value] item printed as a Python list ("['NAME', 'JORDAN']"); a reference's ID card / profile / record had no device. Now
# layout="portrait": a portrait document - its header beside an ID photo, up to 6 FIELDS (its label above its value, a rule under
# each) typed on their words, above the stamp
def s5b_paper_portrait():
    """2026-11-26 (Fix 10a): kit:paper_card --set layout=portrait - a portrait page on the card's paper (its grain, its shadow, its
    drop, the stamp's slam), its FIELDS typed on their words (each ONE .rk-ln: the typing tween keeps its field; a right-to-left one
    from its right), an ID photo with the header narrowed beside it, parked as the page's own box; the card prints a pair / a dict
    "LABEL: value"; a portrait pick's planner line writes [FIELD, value] items; --set layout=<anything else> is refused"""
    rows = [["NAME", "JORDAN"], ["BORN", "1990"], "MEMBER SINCE: 2012"]
    kit_style()
    with unlocked(True):
        c0, o0 = kit_add("paper_card", "doc", "--set", "layout=portrait")
        c1, o1 = kit_add("paper_card", "paper")
        ok(c0 == 0 and c1 == 0 and "    layout: " in o0,
           f"(fixture) kit:paper_card filed as a portrait document (--set layout=portrait) and as the card; borrow names its layout "
           f"setting ({o0.strip()[-160:]!r} / {o1.strip()[-80:]!r})")
        mod = load(SID_K)
        fd, fp = getattr(mod, f"{SID_K}_doc"), getattr(mod, f"{SID_K}_paper")
        _h, html, ctx = page_of(lambda c: fd(c, 0.0, 6.0, title="Player profile", lines=rows, kicker="RECORD", stamp_text="VERIFIED",
                                             times=[1.2, 2.0, 2.8]), total=6.5)
        js = "\n".join(ctx.js)
        m = re.search(r'class="rk-paper" style="position:absolute;left:(\d+)px;top:(\d+)px;width:(\d+)px;height:(\d+)px', html)
        box = [int(v) for v in m.groups()] if m else [0, 0, 0, 0]
        ok(box[3] > box[2] > 0 and abs(box[0] + box[2] / 2 - 960) <= 1 and abs(box[1] + box[3] / 2 - 540) <= 1
           and "feTurbulence" in html and 'class="rk-shadow"' in html,
           f"layout=portrait: a PORTRAIT page - taller than it is wide -, centred, on the card's paper (its grain, its shadow) ({box})")
        fields = re.findall(r'<div class="rk-ln"[^>]*>(?:<b class="rk-fk"[^>]*>([^<]*)</b>)?<div class="rk-fv"[^>]*>([^<]*)</div></div>',
                            html)
        _h, h8, _c = page_of(lambda c: fd(c, 0.0, 4.0, title="Memo", lines=[[f"F{k}", f"value {k}"] for k in range(8)]), total=4.5)
        n8 = h8.count('class="rk-ln"')
        ok(fields == [("NAME", "JORDAN"), ("BORN", "1990"), ("MEMBER SINCE", "2012")] and html.count('class="rk-ln"') == 3 and n8 == 6,
           f'... its lines are FIELDS - a [label, value] pair, a "LABEL: value" text -, each ONE .rk-ln: its label above its value, '
           f'6 at most ({fields}; {n8} of 8)')
        typed = {int(k): float(t) for k, t in re.findall(r'\.rk-ln:nth-of-type\((\d+)\)",\{[^}]*\},\{[^}]*\},([\d.]+)\)', js)}
        ok(sorted(typed) == [1, 2, 3] and all(abs(typed[k] - t) < 0.3 for k, t in ((1, 1.2), (2, 2.0), (3, 2.8))),
           f"... each field typed on its words: its .rk-ln:nth-of-type(k) tween at its time ({typed})")
        ok("VERIFIED" in html and re.search(r'\.rk-paper",\{opacity:1,y:-[\d.]+,scale:1\.\d+', js)
           and re.search(r'\.rk-stamp",\{[^}]*scale:[2-9]', js) and re.search(r'\.rk-paper",\{x:0\},\{x:6', js),
           "... it drops in like the card, and its stamp still slams on (the page shakes)")
        ar = [["NAME", "JORDAN"], ["الاسم", "جوردان"]]   # (an Arabic field)
        _h, h2, c2 = page_of(lambda c: fd(c, 0.0, 4.0, title="Memo", lines=ar), total=4.5)
        js2 = "\n".join(c2.js)
        dirs = re.findall(r'<div class="rk-ln"( dir="rtl")?', h2)
        ok(dirs == ["", ' dir="rtl"'] and re.search(r'\.rk-ln:nth-of-type\(1\)",\{opacity:0,clipPath:"inset\(0 100% 0 0\)"\}', js2)
           and re.search(r'\.rk-ln:nth-of-type\(2\)",\{opacity:0,clipPath:"inset\(0 0 0 100%\)"\}', js2),
           f"... a right-to-left field (an Arabic value) is laid out and typed in from its right, the others from their left ({dirs})")
        _h, h3, _c = page_of(lambda c: fd(c, 0.0, 4.0, title="Player profile", lines=rows, kicker="RECORD", img=PIC), total=4.5)
        rx_t = r'class="rk-ptitle"[^>]*? style="position:absolute;left:(\d+)px;top:\d+px;width:(\d+)px'
        t_pic, t_bare = re.search(rx_t, h3), re.search(rx_t, html)
        ph = re.search(r'class="rk-idpic" style="position:absolute;right:(\d+)px;top:\d+px;width:(\d+)px', h3)
        i_ = h3.find('class="rk-paper"')
        ok(ph and t_pic and t_bare and i_ > 0 and '<img src="media/' in h3[i_:] and int(t_pic.group(2)) < int(t_bare.group(2))
           and int(t_pic.group(1)) + int(t_pic.group(2)) <= box[2] - int(ph.group(1)) - int(ph.group(2)) - 8,
           f"... with img: an ID photo top-right ON the page, the header narrowed beside it (its title {t_pic and t_pic.groups()} - "
           f"{t_bare and t_bare.groups()} without -, the photo {ph and ph.groups()})")
        _h, _h4, c4 = page_of(lambda c: fd(c, 0.0, 6.0, title="Memo", lines=rows, stamp_text="SEALED", exit="park:tr"), total=6.5)
        pk = re.search(r'tl\.fromTo\("#[\w-]+",\{scale:1,x:0,y:0\},\{scale:(0\.\d+),x:(-?[\d.]+),y:(-?[\d.]+)', "\n".join(c4.js))
        s_, x_, y_ = [float(v) for v in pk.groups()] if pk else [0.0, 0.0, 0.0]
        ok(pk and abs(s_ * box[0] + x_ - (1920 - 48 - s_ * box[2])) < 2 and abs(s_ * box[1] + y_ - 48) < 2,
           f'... exit="park:tr": the page itself ({box}) parks in the top-right corner (scale {s_:.3f}: its left at '
           f'{s_ * box[0] + x_:.0f}, its top at {s_ * box[1] + y_:.0f})')
        _h, h5, _c = page_of(lambda c: fp(c, 0.0, 4.0, title="Memo", lines=[["NAME", "JORDAN"], {"label": "BORN", "value": 1990},
                                                                            "Car: red coupe"]), total=4.5)
        printed = re.findall(r'<div class="rk-ln"[^>]*>([^<]*)</div>', h5)
        ok(printed == ["NAME: JORDAN", "BORN: 1990", "Car: red coupe"] and "[&#x27;NAME" not in h5 and "['NAME" not in h5
           and 'class="rk-fk"' not in h5,
           f'the landscape card prints a [label, value] pair / a dict as "LABEL: value" - never as a Python list ({printed})')
        before = theme_txt()
        c6, o6 = kit_add("paper_card", "doc_bad", "--set", "layout=scroll")
        ok(c6 != 0 and all(x in o6 for x in ("layout", '"card"', '"portrait"')) and theme_txt() == before,
           f"--set layout=scroll is refused: the values it takes named, theme.py as it was ({o6.strip()[-160:]!r})")
        pl = str(mod.STYLE.get("planner") or "")
        ln_d = next((x for x in pl.splitlines() if f'"type":"{SID_K}_doc"' in x), "")
        ln_p = next((x for x in pl.splitlines() if f'"type":"{SID_K}_paper"' in x), "")
        m = re.search(r'"lines":(\[\[.*?\]\])', ln_d)
        try:
            items = json.loads(m.group(1)) if m else None
        except ValueError:
            items = None
        keys = set(_top_keys(ln_d)) - {"type"}
        params = set(__import__("inspect").signature(fd).parameters)
        listed = set(re.findall(r"^- ([a-z][a-z0-9_]*)\(", PG._style_catalog(dict(mod.STYLE, id=SID_K, user=True)), re.M))
        ok(items and all(isinstance(x, list) and len(x) == 2 and all(isinstance(v, str) for v in x) for x in items)
           and '"stamp_text":"<1 word>"' in ln_d and keys and keys <= params and '"lines":["<a fact said>","<a fact said>"]' in ln_p
           and listed <= {f.__name__ for f in mod.TEMPLATES},
           f"a portrait pick's planner line writes its lines as [FIELD, what the line says] items - its stamp_text kept, every key a "
           f"parameter (not: {sorted(keys - params)}), no word another style's template -; the card's line as before "
           f"({ln_d.strip()[:150]!r})")
        long_ = [["FULL NAME", "Jordan Alexander Montgomery of Leonida County, Vice City, by the old harbour"],
                 ["BORN", "March 3, 1990 in Port Gellhorn, at the old county hospital by the bay"],
                 ["ADDRESS", "Apartment 12B, 4400 Ocean Drive, Vice Beach, Leonida"],
                 ["OCCUPATION", "Getaway driver, part-time mechanic and street racer on the weekends"],
                 {"label": "KNOWN VEHICLES", "value": "A red coupe, a black muscle car and a stolen police cruiser"},
                 "STATUS: Wanted in three counties for armed robbery and reckless driving"]
        hf7, _h7, _c7 = page_of(lambda c: fd(c, 0.0, 5.0, title="Leonida Police Department Investigation Report", lines=long_,
                                             kicker="CASE FILE", stamp_text="CLASSIFIED", img=PIC), total=5.5)
    exe, _pup = chrome()
    if not exe:
        print("  skip  (6 long fields in headless Chrome) the studio's headless Chrome or node_modules/puppeteer-core is not on this PC")
        return
    g = measure([(os.path.join(hf7, "index.html"), {"page": ".rk-paper", "ln": ".rk-ln", "fv": ".rk-fv", "stamp": ".rk-stamp"})])[0]
    pg_ = (g["page"] or [{"box": [0, 0, 0, 0]}])[0]["box"]
    top_s = g["stamp"][0]["box"][1] if g["stamp"] else 1e9
    bad = [f"{e['text'][:22]!r} takes {len(_rows(e))} rows" for e in g["fv"] if len(_rows(e)) > 2]
    bad += [f"{e['text'][:22]!r} leaves the page ({e['box']} / {pg_})" for e in g["ln"]
            if e["box"][0] < pg_[0] - 1 or e["box"][2] > pg_[2] + 1 or e["box"][1] < pg_[1] - 1 or e["box"][3] > pg_[3] + 1]
    bad += [f"{e['text'][:22]!r} runs into the stamp ({e['box'][3]:.0f} > {top_s:.0f})" for e in g["ln"] if e["box"][3] > top_s + 1]
    ok(len(g["ln"]) == 6 and len(g["fv"]) == 6 and not bad,
       f"6 LONG fields + an ID photo + a long title + a stamp, laid out by the studio's headless Chrome: each value in 2 rows at "
       f"most, every field inside the page and above the stamp ({len(g['ln'])} fields; {bad[:4]})")


# ================================================================================================ 6. park in a corner
def s6_park():
    kit_style()
    with unlocked(True):
        kit_add("paper_card", "paper")
        c, o = kit_add("park", "info_park", "--of", f"{SID_K}_info", "--corner", "tl", "--box", "80,830,520,140")
        ok(c == 0, f"kit:park filed around the style's own info card ({o[-200:]!r})")
        c2, o2 = kit_add("park", "nopark")
        ok(c2 != 0 and "--of" in o2, f"park needs --of <one of this style's templates> ({o2[-160:]!r})")
        c3, o3 = kit_add("park", "badpark", "--of", "zz_nope")
        ok(c3 != 0 and "zz_nope" in o3, f"... and refuses a template the style does not have ({o3[-160:]!r})")
        mod = load(SID_K)
        fp, fpk = getattr(mod, f"{SID_K}_paper"), getattr(mod, f"{SID_K}_info_park")
        hf, html, ctx = page_of(lambda c: fp(c, 0.0, 6.0, title="Memo", lines=["Line one"], exit="park:tr"), total=6.5)
        js = "\n".join(ctx.js)
        pk = [m for m in re.finditer(r'tl\.fromTo\("#([\w-]+)",\{scale:1,x:0,y:0\},\{scale:(0\.\d+),x:(-?[\d.]+),y:(-?[\d.]+)[^}]*\},([\d.]+)\)', js)]
        ok(pk and float(pk[0].group(2)) < 0.5 and float(pk[0].group(3)) > 600 and float(pk[0].group(5)) < 6.0,
           "exit=\"park:tr\": instead of leaving, it shrinks to the top-right corner and stays")
        ok(not re.search(r'tl\.to\("#' + (pk[0].group(1) if pk else "x") + r'",\{opacity:0', js[:js.find(pk[0].group(0))] if pk else ""),
           "... no fade before it parks")
        hf, html, ctx = page_of(lambda c: fpk(c, 0.0, 5.0, title="Vice City", date="MAY 26"), total=5.5)
        js = "\n".join(ctx.js)
        m = re.search(r'tl\.fromTo\("#([\w-]+)",\{scale:1,x:0,y:0\},\{scale:(0\.\d+),x:(-?[\d.]+),y:(-?[\d.]+)', js)
        ok("zzk-info" in html and m, "park: the style's OWN info card, wrapped, parks")
        if m:
            s, x, y = float(m.group(2)), float(m.group(3)), float(m.group(4))
            ok(abs(80 * s + x - 48) < 2 and abs(830 * s + y - 48) < 2, f"... its box (80, 830, 520 x 140) lands in the top-left corner "
                                                                        f"(scale {s}, at {80 * s + x:.0f}, {830 * s + y:.0f})")
        ok(getattr(fpk, "hold_span", None) is True and getattr(fp, "hold_span", None) is True,
           "parking templates take a Hold (they stay on through the next cuts)")
        shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_info_park", "title": "Vice City", "date": "MAY 26"}},
                 {"id": 2, "start": 3.0}, {"id": 3, "start": 5.5}, {"id": 4, "start": 8.0, "_src": None,
                                                                    "template": {"type": f"{SID_K}_title", "text": "Next"}},
                 {"id": 5, "start": 10.5}]
        project("_rkt_park", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(13.0, [("Vice", 0.4), ("Next", 8.6)]), 13.0)
        page, log = build("_rkt_park")
        ok("stays on through 2 cuts" in log, f"a real build: the parked card stays over the next plain shots, up to the next template "
                                             f"({[x for x in log.splitlines() if 'info_park' in x][:3]})")
        m = re.search(r'class="clip tpl rk-park" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
        ok(m and abs(float(m.group(1)) + float(m.group(2)) - 8.0) < 0.12,
           f"... to the END of the last plain shot it spans (8.0 s), not 0.4 s after its last cut - a reminder that stays "
           f"({m and round(float(m.group(1)) + float(m.group(2)), 2)} s)")


# ================================================================================================ 7. neon figures + icon tiles
def s7_figures_icons():
    kit_style()
    with unlocked(True):
        kit_add("neon_figure", "figure")
        kit_add("icon_tiles", "icons", "--set", "tiles=neon")
        mod = load(SID_K)
        ff_, fi = getattr(mod, f"{SID_K}_figure"), getattr(mod, f"{SID_K}_icons")
        ok(len(RK.POSES) >= 8 and {"stand", "walk", "run", "point", "cheer", "phone", "think", "sit"} <= set(RK.POSES),
           f"neon figures: pose presets {sorted(RK.POSES)}")
        hf, html, ctx = page_of(lambda c: ff_(c, 0.0, 4.0, pose="point", label="THE DRIVER", prop="phone"), total=4.5)
        js = "\n".join(ctx.js)
        ok("rk-fig" in html and "drop-shadow" in html and PINK.lower() in html.lower() and re.search(r"strokeDashoffset", js),
           "neon_figure: a glowing outline figure in the style's neon, drawn on stroke by stroke")
        ok("rk-prop" in html, "... with its prop")
        hf, html, ctx = page_of(lambda c: ff_(c, 0.0, 4.0, pose="stand", n=5, highlight=2, rows=[["WANTED", 80], ["CASH", 35]],
                                              times=[1.5, 2.5]), total=4.5)
        ok(html.count('class="rk-fig') == 5 and TEAL.lower() in html.lower(), "... a row of 5 with one lit in the style's second colour")
        ok(html.count("rk-stat") >= 2 and "WANTED" in html, "... stat rows that fill on their words")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            page_of(lambda c: ff_(c, 0.0, 3.0, pose="moonwalk"), total=3.5)
        ok("moonwalk" in buf.getvalue(), "an unknown pose is said (the figure stands)")
        names = RK.icon_names()
        ok(len(names) >= 60 and {"car", "pin", "police", "money", "phone", "map", "star", "trophy"} <= set(names),
           f"the icon set: the studio's own line icons + the kit's ({len(names)} icons)")
        hf, html, ctx = page_of(lambda c: fi(c, 0.0, 4.0, items=["car", ["money", "$2M"], "police"], title="The heist",
                                             times=[0.8, 1.6, 2.4]), total=4.5)
        js = "\n".join(ctx.js)
        ok(html.count('class="rk-tile') == 3 and "$2M" in html and PINK.lower() in html.lower() and "drop-shadow" in html,
           "icon_tiles: 3 tiles in the style's neon look (filed with tiles=neon)")
        pops = sorted(float(x) for x in re.findall(r'\.rk-tile:nth-of-type\(\d+\)",\{[^}]*\},\{[^}]*\},([\d.]+)\)', js))
        ok(len(pops) == 3 and all(abs(a - b) < 0.35 for a, b in zip(pops, [0.8, 1.6, 2.4])), f"... each on its word {pops}")
        hf, h_solid, _ = page_of(lambda c: fi(c, 0.0, 3.0, items=["car", "pin"], tiles="solid"), total=3.5)
        hf, h_line, _ = page_of(lambda c: fi(c, 0.0, 3.0, items=["car", "pin"], tiles="line"), total=3.5)
        ok("rk-tile solid" in h_solid and "rk-tile line" in h_line and h_solid != h_line, "... the solid and line looks differ (a style's own)")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            page_of(lambda c: fi(c, 0.0, 3.0, items=["car", "zzz_nope"]), total=3.5)
        ok("zzz_nope" in buf.getvalue(), "an icon the set does not have is said (left out)")


# ================================================================================================ 7b. neon figures: limb, feet, look
# 2026-11-26 (Video Reaper phase 2 fixes, Fix 8): a neon figure's limb="leg" lit BOTH legs (the part's name tested for a piece of it -
# "leg_l" lit none), its floor glow floated ~85 px under its feet with its label under that, and its outline's weight and its label's
# place were the kit's own: a reap could not file the reference's
_FIG_SVG = re.compile(r'<svg class="rk-fig(?: lit)?" viewBox="-10 -10 120 220" width="(\d+)" height="(\d+)" style="position:absolute;'
                      r'left:(-?[\d.]+)px;top:(-?[\d.]+)px;overflow:visible;fill:none;stroke-width:([\d.]+);')
_FIG_LAB = re.compile(r'<div class="rk-flab" style="position:absolute;left:-?[\d.]+px;width:[\d.]+px;top:(-?[\d.]+)px;')


def _fig_lit(html):
    """the parts of the page's figure(s) drawn in the style's second colour (TEAL) - of head / body / arm_l / arm_r / leg_l / leg_r"""
    return {n for n, c in re.findall(r'<(?:path|circle) class="rk-limb (\w+)"[^>]*? style="stroke:(#[0-9A-Fa-f]{6});', html)
            if c.upper() == TEAL}


def _fig_y(html, y):
    """the page y (px) of y in the figure's own 100 x 200 units, in the page's FIRST figure: its svg's "meet" of its -10 -10 120 220
    viewBox in its width x height box (the browser's default) - None: no figure on the page"""
    m = _FIG_SVG.search(html)
    if not m:
        return None
    fw, fh, top = float(m.group(1)), float(m.group(2)), float(m.group(4))
    s = min(fw / 120.0, fh / 220.0)
    return top + (fh - 220.0 * s) / 2.0 + (y + 10.0) * s


def s7b_figure_fixes():
    """2026-11-26 (Video Reaper phase 2 fixes, Fix 8): a neon figure's limb="leg" lit both legs (and "leg_l" none), its floor glow
    floated ~85 px under its feet, its label under that, and its stroke / its label's place could not be filed - ONE limb lit now,
    the glow on the line of its feet, the label just under them or over its head, --set stroke / label_at with values of its own"""
    kit_style()
    with unlocked(True):
        kit_add("neon_figure", "figure")
        mod = load(SID_K)
        ff_ = getattr(mod, f"{SID_K}_figure")
        lit, legs, said = {}, None, []
        for lm in ("leg", "leg_l", "leg_r", "legs", "arm", "arm_r", "arms", "head", "body", "tail"):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                _h, h, _c = page_of(lambda c, lm=lm: ff_(c, 0.0, 4.0, pose="stand", limb=lm), total=4.5)
            lit[lm] = _fig_lit(h)
            if lm == "leg":
                legs = (h.count('class="rk-limb leg_l"'), h.count('class="rk-limb leg_r"'))
            elif lm == "tail":
                said = [ln for ln in buf.getvalue().splitlines() if "'tail'" in ln]
        ok(legs == (2, 2) and lit["leg"] == {"leg_r"},
           f"limb=\"leg\": ONE leg drawn in the style's second colour (its leg_r) - never both ({sorted(lit['leg'])}; paths per leg "
           f"{legs})")
        want = {"leg_l": {"leg_l"}, "leg_r": {"leg_r"}, "legs": {"leg_l", "leg_r"}, "arm": {"arm_r"}, "arm_r": {"arm_r"},
                "arms": {"arm_l", "arm_r"}, "head": {"head"}, "body": {"body"}}
        bad = {k: sorted(lit[k]) for k, v in want.items() if lit[k] != v}
        ok(not bad, f"... leg_l / leg_r light only that leg, legs both, arm ONE arm (its arm_r), arm_r only it, arms both, head the "
                    f"head circle, body the body ({bad})")
        ok(len(said) == 1 and not lit["tail"],
           f"... an unknown limb ('tail') is said in ONE line, and nothing is lit ({said}; {sorted(lit['tail'])})")
        far = []
        for pose, n_ in (("stand", 1), ("sit", 1), ("run", 1), ("stand", 5)):
            _h, h, _c = page_of(lambda c, pose=pose, n_=n_: ff_(c, 0.0, 4.0, pose=pose, n=n_, label="THE DRIVER"), total=4.5)
            P = RK.POSES[pose]
            feet = _fig_y(h, max(P["leg_l"][1][1], P["leg_r"][1][1]))
            g = re.search(r'<div(?: class="rk-floor")? style="position:absolute;left:-?[\d.]+px;top:(-?[\d.]+)px;width:[\d.]+px;'
                          r'height:26px;border-radius:50%', h)
            lab = _FIG_LAB.search(h)
            on_feet = n_ > 1 or bool(g and feet is not None and abs(float(g.group(1)) + 13 - feet) <= 8)
            if not (on_feet and lab and feet is not None and feet <= float(lab.group(1)) <= feet + 60):
                far.append(f"{pose} x{n_}: feet {feet and round(feet)}, glow {g and float(g.group(1)) + 13}, label top "
                           f"{lab and lab.group(1)}")
        ok(not far, f"the floor glow is centred on the line of the figure's feet (stand / sit / run: the svg's meet of its viewBox), its "
                    f"label just under them (a row of 5's too) - never ~85 px under them ({far})")

        def strokes(**kw):
            _h, h, _c = page_of(lambda c: ff_(c, 0.0, 4.0, pose="stand", **kw), total=4.5)
            m = _FIG_SVG.search(h)
            return (float(m.group(5)) if m else None,
                    [float(x) for x in re.findall(r'class="rk-limb \w+"[^>]*? style="stroke:#\w+;stroke-width:([\d.]+)"', h)])
        thick = []
        for n_, was in ((1, 4.2), (4, 5.0)):
            (rs, rl), (bs, bl), (ts, thin_l) = [strokes(n=n_, stroke=k) for k in ("regular", "bold", "thin")]
            ds = strokes(n=n_)[0]
            if None in (rs, bs, ts) or not (ds == rs == was and bs > rs > ts and len(rl) == len(bl) == len(thin_l) > 0
                                             and all(b > r > t for b, r, t in zip(bl, rl, thin_l))):
                thick.append(f"n={n_}: svg {ts} / {rs} / {bs} (none given: {ds}), limbs {thin_l[:2]} / {rl[:2]} / {bl[:2]}")
        ok(not thick, f"stroke=\"bold\": the svg's stroke-width and every limb's above the regular one (the default: today's 4.2, a "
                      f"row's 5), \"thin\" below it ({thick})")
        high = []
        for n_ in (1, 5):
            _h, h, _c = page_of(lambda c, n_=n_: ff_(c, 0.0, 4.0, pose="stand", n=n_, label="THE DRIVER", label_at="above"),
                                total=4.5)
            m, lab = _FIG_SVG.search(h), _FIG_LAB.search(h)
            head = _fig_y(h, RK.POSES["stand"]["head"][1] - 13 - float(m.group(5)) / 2) if m else None
            if not (head is not None and lab and 0 <= float(lab.group(1)) and float(lab.group(1)) + 54 <= head):
                high.append(f"n={n_}: label top {lab and lab.group(1)}, head top {head and round(head)}")
        ok(not high, f"label_at=\"above\": the label's bottom (its top + its 54 px) over the figure's head, inside the frame (a row of "
                     f"5: over the row) ({high})")
        before = theme_txt()
        r1 = kit_add("neon_figure", "fig_bad", "--set", "stroke=huge")
        r2 = kit_add("neon_figure", "fig_bad", "--set", "label_at=side")
        kept = theme_txt() == before
        r3 = kit_add("neon_figure", "fig_look", "--set", "stroke=bold", "--set", "label_at=above")
        txt = theme_txt()
        ok(r1[0] != 0 and r2[0] != 0 and kept and all(x in r1[1] for x in ("stroke", '"regular"', '"bold"', '"thin"'))
           and all(x in r2[1] for x in ("label_at", '"under"', '"above"')) and '"side"' not in r2[1]
           and r3[0] == 0 and "'stroke': 'bold'" in txt and "'label_at': 'above'" in txt
           and "    stroke: " in r3[1] and "    label_at: " in r3[1],
           f"LAYOUT_LOOKS: --set stroke=huge and --set label_at=side (a follower's label place, not a figure's) are refused, the key "
           f"and the values it takes named, theme.py as it was; stroke=bold + label_at=above are filed and borrow names both "
           f"settings ({r1[1].strip()[-140:]!r} / {r2[1].strip()[-140:]!r} / {r3[0]} {r3[1].strip()[-100:]!r})")
        fl = getattr(load(SID_K), f"{SID_K}_fig_look", None)
        h = page_of(lambda c: fl(c, 0.0, 4.0, pose="stand", label="THE DRIVER"), total=4.5)[1] if fl else ""
        m, lab = _FIG_SVG.search(h), _FIG_LAB.search(h)
        head = _fig_y(h, RK.POSES["stand"]["head"][1] - 13 - float(m.group(5)) / 2) if m else None
        ok(m and float(m.group(5)) > 4.2 and head is not None and lab and float(lab.group(1)) + 54 <= head,
           f"... a pick filed that way draws its figure bold, its label over its head - no keyword needed (stroke-width "
           f"{m and m.group(5)}; label top {lab and lab.group(1)}, head top {head and round(head)})")


# ================================================================================================ 7c. icon tiles as a side panel
# 2026-11-26 (Video Reaper phase 2 fixes, Fix 10b): the icon set came only as a row of tiles across the middle of the frame -
# never as a reference's side panel (ONE panel on a side, a row per item: its icon + its label, the footage on its other side).
# a row: (its top, its tile's look + style, its icon's stroke, ' dir="rtl"' or '', its label's style, its label)
_IL_ROW = re.compile(r'<div class="rk-irow" style="[^"]*?top:([\d.]+)px[^"]*"><div class="rk-itile (\w+)" style="([^"]*)">'
                     r'<svg [^>]*?stroke:(#[0-9A-Fa-f]{6});[^>]*>[\s\S]*?</svg></div>'
                     r'(?:<b class="rk-ilab"( dir="rtl")? style="([^"]*)">([^<]*)</b>)?</div>')
# ... and a row's way in: (row k, the x it slides in from, its start)
_IL_IN = re.compile(r'\.rk-irow:nth-of-type\((\d+)\)",\{opacity:0,x:(-?[\d.]+)\},\{[^}]*\},([\d.]+)\)')


def _il_panel(html):
    """(its look, left, top, width, height, its style) of the page's side panel (.rk-ilist) - None: there is none"""
    m = re.search(r'<div class="rk-ilist (\w+)" style="(position:absolute;left:(-?[\d.]+)px;top:(-?[\d.]+)px;width:([\d.]+)px;'
                  r'height:([\d.]+)px;[^"]*)"', html)
    return (m.group(1), float(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(6)), m.group(2)) if m else None


def s7c_icon_list():
    """2026-11-26 (Video Reaper phase 2 fixes, Fix 10b): icon_tiles drew only a row of tiles across the middle of the frame - a
    reference's side panel (ONE panel on a side, a row per item: its icon tile + its label, the footage on the other side) could
    not be filed. layout="list" (--set layout=list, side=left | right) draws it in the tile look, each row on its words, parked as
    the panel; the row of tiles stays exactly as it was"""
    kit_style()
    with unlocked(True):
        filed = [kit_add("icon_tiles", "list", "--set", "layout=list"),
                 kit_add("icon_tiles", "list_r", "--set", "layout=list", "--set", "side=right"), kit_add("icon_tiles", "icons")]
        mod = load(SID_K)
        lk = RK.look(SID_K)
        acc, light, ink = lk["accent"].lower(), lk["light"].lower(), RK._on(lk["accent"], lk).lower()
        fl, fr, fi = (getattr(mod, f"{SID_K}_{w}") for w in ("list", "list_r", "icons"))
        its3 = [["car", "GETAWAY CAR"], ["money", "$2M IN CASH"], ["police", "FIVE STARS"]]
        _h, html, ctx = page_of(lambda c: fl(c, 0.0, 4.0, items=its3, title="The heist", times=[0.8, 1.6, 2.4]), total=4.5)
        _h, hr, cr = page_of(lambda c: fr(c, 0.0, 4.0, items=its3, times=[0.8, 1.6, 2.4]), total=4.5)
        p, pr = _il_panel(html), _il_panel(hr)
        ok(all(c == 0 and "    layout: " in o and "    side: " in o for c, o in filed) and 'layout="list"' in filed[0][1]
           and 'side="right"' in filed[1][1] and html.count('class="rk-ilist') == 1 and p and p[1] >= 0 and p[1] + p[3] <= 960
           and pr and pr[1] >= 960 and pr[1] + pr[3] <= 1920 and "rk-tile" not in html + hr and "rk-iconrow" not in html + hr,
           f"icon_tiles layout=list (filed with --set; borrow names layout and side among its look settings): ONE side panel - "
           f"on the frame's left half, with side=right on its right half -, no row of tiles (left {p and p[1:5]}, right "
           f"{pr and pr[1:5]}; {[o.strip()[-100:] for c, o in filed if c]})")
        js, rows = "\n".join(ctx.js), _IL_ROW.findall(html)
        ins, ins_r = _IL_IN.findall(js), _IL_IN.findall("\n".join(cr.js))
        tops, xs, ts_ = [float(r_[0]) for r_ in rows], [float(x) for _k, x, _t in ins], [float(t) for _k, _x, t in ins]
        ok(len(rows) == 3 and tops == sorted(set(tops)) and [r_[6] for r_ in rows] == [x[1] for x in its3]
           and [int(k) for k, _x, _t in ins] == [1, 2, 3] and all(abs(t - w) < 0.35 for t, w in zip(ts_, [0.8, 1.6, 2.4]))
           and set(xs) == {-40.0} and [float(x) for _k, x, _t in ins_r] == [40.0] * 3
           and len(re.findall(r'\.rk-irow:nth-of-type\(\d\) svg \*",\{strokeDashoffset:1\}', js)) == 3,
           f"... a row per item, in order down the panel (tops {tops}), each its icon (drawn on) + its label "
           f"({[r_[6] for r_ in rows]}), sliding in from its panel's side (x {xs}; on the right {[x for _k, x, _t in ins_r]}) on "
           f"its words ({ts_})")
        unk = [["car", "GETAWAY CAR"], ["zzz_nope", "NOTHING"], ["money", "THE CASH"]]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            _h, hu, cu = page_of(lambda c: fl(c, 0.0, 4.0, items=unk, times=[0.8, 1.6, 2.4]), total=4.5)
        tu = [float(t) for _k, _x, t in _IL_IN.findall("\n".join(cu.js))]
        ok("zzz_nope" in buf.getvalue() and [r_[6] for r_ in _IL_ROW.findall(hu)] == ["GETAWAY CAR", "THE CASH"] and len(tu) == 2
           and abs(tu[0] - 0.8) < 0.35 and abs(tu[1] - 2.4) < 0.35,
           f"... an icon the set does not have is said and left out - the next row keeps its own word's time ({tu})")
        six = [["car", "THE GETAWAY CAR NOBODY EVER SAW COMING"], ["money", "TWO AND A HALF MILLION IN CASH"],
               ["star", "FIVE STARS WANTED LEVEL"], ["ship", "THE VICE CITY PORT AT NIGHT"], ["phone", "A BURNER PHONE"],
               ["key", "THE SAFE KEY"]]
        _h, h6, _c = page_of(lambda c: fl(c, 0.0, 5.0, items=six, title="Everything the crew needed for the heist"), total=5.5)
        p6, r6 = _il_panel(h6), _IL_ROW.findall(h6)
        szs = [float(m_.group(1)) for m_ in (re.search(r"font-size:([\d.]+)px", r_[5]) for r_ in r6) if m_]
        ok(p6 and len(r6) == 6 and len(szs) == 6 and len(set(szs)) == 1 and szs[0] <= 40
           and all("-webkit-line-clamp:2" in r_[5] for r_ in r6) and p6[2] >= 0 and p6[2] + p6[4] <= 1080
           and max(float(r_[0]) for r_ in r6) + 96 <= p6[4],
           f"... 6 long labels: one size for all rows ({sorted(set(szs))} px, at most 40), 2 rows at most (a line clamp), every "
           f"row inside the panel and the panel inside the frame ({p6 and p6[1:5]})")
        _h, ha, _c = page_of(lambda c: fl(c, 0.0, 3.0, items=[["car", "سيارة الهروب"], ["money", "GETAWAY CASH"]]), total=3.5)
        ra = _IL_ROW.findall(ha)
        ok(len(ra) == 2 and ra[0][4] == ' dir="rtl"' and "text-align:start" in ra[0][5] and not ra[1][4],
           "... a right-to-left label is laid out from its right (dir rtl, text-align start), a Latin one as it is")
        looks = {}
        for t_ in ("neon", "solid", "line"):
            _h, h_, _c = page_of(lambda c, t_=t_: fl(c, 0.0, 3.0, items=its3[:2], tiles=t_), total=3.5)
            looks[t_] = (_il_panel(h_), _IL_ROW.findall(h_))
        pan = {t_: (v[0][5].lower() if v[0] else "") for t_, v in looks.items()}
        stk = {t_: {r_[3].lower() for r_ in v[1]} for t_, v in looks.items()}
        ok(all(v[0] and v[0][0] == t_ and {r_[1] for r_ in v[1]} == {t_} for t_, v in looks.items())
           and "border:2px solid rgba(" in pan["neon"] and f"background:{acc}" in pan["solid"]
           and "background:none" in pan["line"] and "border-left:3px solid" in pan["line"] and len(set(pan.values())) == 3
           and stk == {"neon": {acc}, "solid": {ink}, "line": {light}},
           f"... in the tile look: neon = the dark glass with an accent rim, solid = a panel in the style's colour, line = no "
           f"fill and a light rule - its icons' tiles and strokes in the same look (strokes {stk})")
        before = theme_txt()
        r1 = kit_add("icon_tiles", "list_bad", "--set", "layout=grid")
        r2 = kit_add("icon_tiles", "list_bad2", "--set", "side=top")
        ok(r1[0] != 0 and r2[0] != 0 and theme_txt() == before and all(x in r1[1] for x in ("layout", '"row"', '"list"'))
           and all(x in r2[1] for x in ("side", '"left"', '"right"')),
           f"LAYOUT_LOOKS: --set layout=grid and --set side=top are refused, the key and the values it takes named, theme.py as "
           f"it was ({r1[1].strip()[-140:]!r} / {r2[1].strip()[-140:]!r})")
        _h, hp, cp = page_of(lambda c: fl(c, 0.0, 6.0, items=its3, title="The heist", exit="park:tl"), total=6.5)
        pp, at = _il_panel(hp), None
        m = re.search(r'tl\.fromTo\("#([\w-]+)",\{scale:1,x:0,y:0\},\{scale:(0\.\d+),x:(-?[\d.]+),y:(-?[\d.]+)', "\n".join(cp.js))
        if m and pp:
            s_ = float(m.group(2))
            at = (round(pp[1] * s_ + float(m.group(3)), 1), round(pp[2] * s_ + float(m.group(4)), 1))
        ok(at and 'class="rk-ilist' in _el(hp, m.group(1)) and abs(at[0] - 48) < 2 and abs(at[1] - 48) < 2,
           f"... exit=park:tl - instead of leaving, the PANEL's box parks in the top-left corner (it lands at {at})")
        _h, h_row, c_row = page_of(lambda c: fl(c, 0.0, 4.0, items=its3, title="The heist", layout="row"), total=4.5)
        _h, _h0, c_old = page_of(lambda c: fi(c, 0.0, 4.0, items=its3, title="The heist"), total=4.5)
        ok((c_row.els, c_row.js) == (c_old.els, c_old.js) and h_row.count('class="rk-tile') == 3 and "rk-ilist" not in h_row,
           "... layout=row (the default - a call's keyword beats the list filed) draws the row of tiles exactly as before")
        _h, hb, _c = page_of(lambda c: fl(c, 0.0, 4.0, items=its3, bg=CLIP), total=4.5)
        theme_add(OWN_STAGE_ADD)
        stage_helpers([f"{SID_K}_stage"])
        mod = load(SID_K)
        _h, hs, _c = page_of(lambda c: getattr(mod, f"{SID_K}_list")(c, 0.0, 4.0, items=its3, bg=CLIP), total=4.5)
        ok(_il_panel(hb) and "<video" in hb and "brightness(.42)" in hb and _il_panel(hs) and _stage_clip(hs)
           and "<video" not in hs,
           "... the frame's other side shows the device's backdrop: the shot's footage, dimmed - on a style with a stage of "
           "its own (its stage helper), that stage instead")


# ================================================================================================ 8. wiring
def s8_wiring():
    kit_style()
    with unlocked(True):
        code, out = run("borrow", SID_K, "--find", "ring that follows a face")
        ok(code == 0 and "kit:track_ring" in out, f"borrow --find lists the kit's devices too (kit:track_ring) ({out[-300:]!r})")
        code, out = run("borrow", SID_K, "--find", "glowing outline people icons")
        ok("kit:neon_figure" in out and "kit:icon_tiles" in out, "... neon figures and icon tiles by their words")
        code, out = kit_add("track_ring", "face_ring", "--name", "face ring")
        txt = theme_txt()
        ok(code == 0 and RK.KIT_START in txt and RK.KIT_END in txt and f'{SID_K}_face_ring = _RK.template(ID, KIT, "{SID_K}_face_ring")' in txt,
           "borrow kit:track_ring --as <id>_face_ring writes theme.py's KIT block")
        D = devices()
        dev = next((d for d in D["devices"] if d.get("template") == f"{SID_K}_face_ring"), {})
        ok(dev.get("kit") == "track_ring" and dev.get("seen") == ["ref@4.0"] and not any("face ring" in str(o) for o in D.get("one_offs") or []),
           f"... the one-off 'face ring' became the device (\"kit\": \"track_ring\", its sighting kept) ({dev})")
        mod = load(SID_K)
        pl = mod.STYLE["planner"]
        ok(f'"type":"{SID_K}_face_ring"' in pl.replace(" ", "") and "subject" in pl, "STYLE's planner gets its example line (the planners "
                                                                                     "place it on a sentence)")
        cat = PG._style_catalog(dict(mod.STYLE, id=SID_K, user=True))
        ok(f"{SID_K}_face_ring(" in cat and "needs the shot's own clip" in cat.split(f"{SID_K}_face_ring(")[1].split("\n")[0],
           "the planners' catalog lists it: 'needs the shot's own clip'")
        code, out = run("borrow", SID_K, "--list")
        ok(code == 0 and f"{SID_K}_face_ring" in out and "kit:track_ring" in out, "--list shows it")
        r = U.read(SID_K)
        with contextlib.redirect_stdout(io.StringIO()):
            probs = R.check(r, need_preview=False)
            prec = R.precision(r)
        ok(not any("face_ring" in p for p in probs), f"check accepts it (unlocked) ({[p for p in probs if 'face_ring' in p]})")
        ok(not any("face_ring" in p and "is not in theme.py" in p for p in prec), "precision: its device is a device like any other")
        code, out = kit_add("nope_device", "x")
        ok(code != 0 and "track_ring" in out, f"an unknown kit device is refused with the kit's list ({out[-200:]!r})")
        code, out = run("borrow", SID_K, "kit:line_chart", "--as", "wrong_name")
        ok(code != 0 and f"{SID_K}_" in out, "the name must be <id>_<what>")
        code, out = run("borrow", SID_K, "--drop", f"{SID_K}_face_ring")
        ok(code == 0 and RK.KIT_START not in theme_txt(), "--drop takes it out (the block goes with its last pick)")
        for dev, what, extra in (("track_ring", "ring", []), ("track_bracket", "brk", []), ("track_spot", "spot", []),
                                 ("line_chart", "line", []), ("gantt", "gantt", []), ("paper_card", "paper", []),
                                 ("neon_figure", "fig", []), ("icon_tiles", "icons", []),
                                 ("park", "info_park", ["--of", f"{SID_K}_info", "--corner", "tl"])):
            code, out = kit_add(dev, what, *extra)
            ok(code == 0, f"(every device) kit:{dev} -> {SID_K}_{what}")
        mod = load(SID_K)
        lines = mod.STYLE["planner"]
        ok(all(f"{SID_K}_{w}" in lines for w in ("ring", "brk", "spot", "line", "gantt", "paper", "fig", "icons", "info_park")),
           "every kit template has its planner line")
        shots = [{"id": 1, "start": 0.0, "_src": "face", "template": {"type": f"{SID_K}_ring", "label": "Lucia"}},
                 {"id": 2, "start": 3.4, "_src": "car", "template": {"type": f"{SID_K}_brk", "subject": "car", "label": "140 MPH"}},
                 {"id": 3, "start": 6.8, "_src": "face", "template": {"type": f"{SID_K}_spot"}},
                 {"id": 4, "start": 10.2, "_src": None, "template": {"type": f"{SID_K}_line", "points": [["2024", 10], ["2025", 30]],
                                                                    "title": "Players"}},
                 {"id": 5, "start": 13.5, "_src": None, "template": {"type": f"{SID_K}_gantt", "rows": [["Trailer", 2023, 2024],
                                                                                                    ["Launch", 2026, 2026.5]]}},
                 {"id": 6, "start": 17.0, "template": {"type": f"{SID_K}_paper", "title": "Report", "lines": ["One", "Two"]}},
                 {"id": 7, "start": 20.5, "_src": None, "template": {"type": f"{SID_K}_fig", "pose": "run"}},
                 {"id": 8, "start": 24.0, "template": {"type": f"{SID_K}_icons", "items": ["car", "money"]}},
                 {"id": 9, "start": 27.5, "template": {"type": f"{SID_K}_info_park", "title": "Vice City", "date": "MAY 26"}},
                 {"id": 10, "start": 30.5}]
        project("_rkt_all", dict(GPLAN, theme=SID_K, style=SID_K), shots,
                words_for(33.0, [("Lucia", 1.0), ("140", 4.2), ("2025", 11.0), ("Launch", 14.5), ("Report", 17.6), ("money", 25.0),
                                 ("Vice", 28.0)]), 33.0, clips={"face": clips()["face"], "car": clips()["car"]})
        page, log = build("_rkt_all")
        missing = [c for c in ("rk-ring", "rk-brk", "rk-spot", "rk-line", "rk-bar", "rk-paper", "rk-fig", "rk-tile", "zzk-info")
                   if c not in page]
        ok(not missing and "skipped" not in log, f"a real hf_build page with every device (missing {missing}; "
                                                 f"{[x for x in log.splitlines() if 'skipped' in x][:3]})")
        chk = subprocess.run(["node", "-e", "const h=require('fs').readFileSync(0,'utf8');const m=[...h.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)];"
                              "for(const s of m){new Function(s[1])}"], input=page, capture_output=True, encoding="utf-8", errors="replace")
        ok(chk.returncode == 0, f"... its timeline script parses ({chk.stderr[-300:]!r})")


DEMO_KIT = '''

def demo(hf):
    import shutil
    M = _m()
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(hf)
    ctx = M.Ctx(hf, theme=ID)
    S = lambda f: os.path.join(HERE, "demo_src", f)
    ctx.bg(S("face.mp4"), 0.0, 3.5, move="none")
    zz_kit_test_ring(ctx, 0.6, 2.9, src=S("face.mp4"), label="LUCIA")
    zz_kit_test_line(ctx, 3.5, 3.0, points=[["2024", 10], ["2025", 30]], title="Players")
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 6.5))
'''


def s8b_preview():
    """the reap's own preview (app.reaper preview: demo() -> a plan -> hf_build -> the reel) draws a kit device like any template"""
    kit_style()
    shutil.copy(clips()["face"], os.path.join(U.DIR, SID_K, "demo_src", "face.mp4"))
    with unlocked(True):
        kit_add("track_ring", "ring", "--name", "face ring")
        kit_add("line_chart", "line")
        p = os.path.join(U.DIR, SID_K, "theme.py")
        txt = open(p, encoding="utf-8").read()
        txt = txt[:txt.index("def demo(hf):")] + "def _demo_old(hf):" + txt[txt.index("def demo(hf):") + len("def demo(hf):"):]
        open(p, "w", encoding="utf-8").write(txt.rstrip("\n") + "\n" + DEMO_KIT)
        load(SID_K)
        renders, real_run = [], subprocess.run

        def fake_run(cmd, *a, **k):
            if isinstance(cmd, (list, tuple)) and "hyperframes" in cmd:      # the render itself: a stand-in reel of the page's length
                cwd = k.get("cwd") or os.getcwd()
                html = open(os.path.join(cwd, "index.html"), encoding="utf-8").read()
                dur = float(re.search(r'data-composition-id="main" data-start="0" data-duration="([\d.]+)"', html).group(1))
                renders.append(html)
                return real_run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", f"{dur:.3f}",
                                 "-pix_fmt", "yuv420p", cmd[cmd.index("-o") + 1]], check=True)
            return real_run(cmd, *a, **k)
        buf = io.StringIO()
        subprocess.run = fake_run
        MADE.append(os.path.join(ROOT, "projects", f"_reapprev_{SID_K}"))
        try:
            with contextlib.redirect_stdout(buf):
                R.preview(U.read(SID_K))
            err = None
        except BaseException as e:                                       # noqa: BLE001
            err = f"{type(e).__name__}: {str(e)[:300]}"
        finally:
            subprocess.run = real_run
        page = renders[-1] if renders else ""
        try:
            pv = json.load(open(os.path.join(U.DIR, SID_K, "research", "preview.json"), encoding="utf-8"))
        except (OSError, ValueError):
            pv = {}
        kinds = [x.get("type") for x in pv.get("templates") or []]
        ok(err is None and pv.get("through") == "hf_build" and f"{SID_K}_ring" in kinds and f"{SID_K}_line" in kinds,
           f"app.reaper preview: demo() -> a plan -> hf_build draws both kit devices in the reel ({err or kinds}; "
           f"{[x for x in buf.getvalue().splitlines() if 'WARNING' in x][:2]})")
        ok('class="rk-ring"' in page and "rk-line" in page and re.search(r'<video id="s\d+" class="clip media"', page) is not None,
           "... on the renderer's real page (its shot clips, never the demo's raw page)")


DEMO_SRC = '''

def demo(hf):
    import shutil
    M = _m()
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(hf)
    ctx = M.Ctx(hf, theme=ID)
    S = lambda f: os.path.join(HERE, "demo_src", f)
    __UNDER__
    zz_kit_test_ring(ctx, 3.0, 3.0, src=S("face.mp4"), label="LUCIA")
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 6.0))
'''


def s8c_preview_src():
    """2026-11-16 review: cli_add tells the reap to give a follower its clip in demo() (src=...). With no clip laid under it, the
    reel put the first demo clip under the shot (no face: the renderer skipped the ring) - and research/preview.json still listed the
    ring as drawn, because the build's record was written BEFORE the template ran: compare's note and done passed a device that was
    not in the reel"""
    kit_style()
    shutil.copy(clips()["face"], os.path.join(U.DIR, SID_K, "demo_src", "face.mp4"))
    proj = os.path.join(ROOT, "projects", f"_reapprev_{SID_K}")
    MADE.append(proj)
    res = {}
    with unlocked(True):
        kit_add("track_ring", "ring", "--name", "face ring")
        p = os.path.join(U.DIR, SID_K, "theme.py")
        txt = open(p, encoding="utf-8").read()
        txt = txt[:txt.index("def demo(hf):")] + "def _demo_old(hf):" + txt[txt.index("def demo(hf):") + len("def demo(hf):"):]
        for case, under in (("gap", "pass"), ("other", 'ctx.bg(S("a.mp4"), 3.0, 3.0, move="none")')):
            open(p, "w", encoding="utf-8").write(txt.rstrip("\n") + "\n" + DEMO_SRC.replace("__UNDER__", under))
            mod = load(SID_K)
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    page_dir, pv = R._preview_build(U.read(SID_K), mod, U.path(SID_K, "hf"))
            except Exception as e:                             # noqa: BLE001
                page_dir, pv = None, {"why": f"{type(e).__name__}: {str(e)[:200]}"}
            try:
                reg = json.load(open(os.path.join(proj, "sources.json"), encoding="utf-8"))
            except (OSError, ValueError):
                reg = {}
            page = open(os.path.join(page_dir, "index.html"), encoding="utf-8").read() if page_dir else ""
            res[case] = (pv, reg, page, buf.getvalue())
    pv, reg, page, log = res["gap"]
    ring = [x for x in pv.get("templates") or [] if x.get("type") == f"{SID_K}_ring"]
    foot = str((reg.get(str(ring[0]["shot"])) or {}).get("file", "")) if ring else ""
    ok(ring and foot.endswith("face.mp4") and 'class="rk-ring"' in page and "skipped" not in log,
       f"preview: a follower demo() gives only src= (no clip laid under it) gets THAT clip as its shot's footage - the reel's ring "
       f"follows the face the demo's did ({ring or pv.get('why')}; footage {[(k, v.get('file')) for k, v in sorted(reg.items())]}; "
       f"{[x.strip()[:120] for x in log.splitlines() if 'skipped' in x][:1]})")
    pv, reg, page, log = res["other"]
    kinds = [x.get("type") for x in pv.get("templates") or []]
    left = [x.get("type") for x in pv.get("left_out") or []]
    ok(f"{SID_K}_ring" not in kinds and f"{SID_K}_ring" in left and 'class="rk-ring"' not in page and "skipped" in log,
       f"preview: a template the renderer SKIPPED (the ring over a clip with no face) is LEFT OUT in research/preview.json, never "
       f"listed as drawn (drawn {kinds}, left out {left}{'; ' + pv['why'] if pv.get('why') else ''})")


# 2026-11-16 (the phase 2 landing): with the kit AND Video Reaper phase 3 open, borrow --find printed the kit's rows AFTER its "LOOK at
# <sheet>" line - phase 3's rule: that line is the LAST one (tools/reaper_borrow_selftest.py s1 reads the sheet off it) - and a search
# with no catalog row left phase 3's design line out. Checked in a FRESH process with both testers' switches in its own environment
FIND_ROWS = [{"key": "gta_countdown:gta_countdown_ring", "fn": "gta_countdown_ring", "style": "gta_countdown",
              "style_name": "Sunset Countdown", "name": "Ring", "kind": "callouts", "tags": ["ring"], "layout": "over",
              "desc": "ring callouts on the footage", "score": 6.27, "why": ["ring: name", "same niche"], "params": ["rings"],
              "frame": None}]
CHILD_FIND = ("import json, os, sys, types\n"
              "import studio\n"
              "if len(sys.argv) > 4:                                   # the code before the kit's reapborrow.py, as this checkout's file\n"
              "    p = os.path.join(os.getcwd(), 'studio', 'reapborrow.py')\n"
              "    RB = types.ModuleType('studio.reapborrow')\n"
              "    RB.__file__ = p\n"
              "    sys.modules['studio.reapborrow'] = studio.reapborrow = RB\n"
              "    exec(compile(open(sys.argv[4], encoding='utf-8').read(), p, 'exec'), RB.__dict__)\n"
              "else:\n"
              "    from studio import reapborrow as RB\n"
              "rows = json.loads(sys.argv[1])\n"
              "RB.find = lambda sid, what, n=8, frames=True: [dict(x) for x in rows]\n"
              "RB.sheet = lambda rows, out, title='': out\n"
              "if os.environ.get('RKT_KIT_OFF') == '1':               # (2026-11-17: the followers ship open - both off = locked here)\n"
              "    from studio import reapkit as _RK\n"
              "    _RK.UNLOCKED = _RK.FOLLOW_UNLOCKED = False         # (2026-11-27: the whole kit ships open too)\n"
              "    from studio import reapdesign as _RD               # (2026-11-27: the Designer ships open too)\n"
              "    _RD.UNLOCKED = False\n"
              "RB._cli_find(sys.argv[2], sys.argv[3], 4)\n")


def find_child(rows, q, on, base_src=None):
    """`borrow <id> --find q`'s console text in a FRESH process -> (exit code, its text, the end of its stderr): on = both testers'
    switches (YTA_REAPKIT_UNLOCK=1, YTA_REAPER_P3_UNLOCK=1) in ITS environment only, an empty .env (no line of this PC's); on False =
    both off (2026-11-17: the followers ship open, 2026-11-27 the Designer too - the child locks them itself, a future lock); on None
    = AS SHIPPED (no switch, nothing locked); the catalog's answer fixed (rows), no sheet drawn; base_src = the code before the kit's
    reapborrow.py instead"""
    envf = os.path.join(TMP, "find_child.env")
    open(envf, "w").close()
    env = {k: v for k, v in os.environ.items() if k not in ("YTA_REAPKIT_UNLOCK", "YTA_REAPER_P3_UNLOCK", "YTA_REAPKIT_FOLLOW_UNLOCK",
                                                             "RKT_KIT_OFF")}
    env.update(YTA_NETPROXY_ENV=envf, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    if on:
        env.update(YTA_REAPKIT_UNLOCK="1", YTA_REAPER_P3_UNLOCK="1")
    elif on is False:
        env.update(RKT_KIT_OFF="1")
    p = subprocess.run([sys.executable, "-c", CHILD_FIND, json.dumps(rows), SID_K, q] + ([base_src] if base_src else []), cwd=ROOT,
                       env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=180)
    return p.returncode, norm(p.stdout or ""), (p.stderr or "")[-300:]


def _at(lines, pred):
    return next((i for i, ln in enumerate(lines) if pred(ln)), None)


def s8d_find_order():
    q, rx = "ring that follows a face", r"(\S+\.jpg)\s*$"
    c, on, err = find_child(FIND_ROWS, q, True)
    ls = on.rstrip("\n").splitlines()
    bi, ki = _at(ls, lambda l: l.startswith("  borrow one: ")), _at(ls, lambda l: l.startswith("[borrow] the Reaper kit draws these too"))
    fi, hi = _at(ls, lambda l: l.startswith("  file one: ")), _at(ls, lambda l: "python -m studio.reapdesign add" in l)
    ok(c == 0 and None not in (bi, ki, fi, hi) and bi < ki < fi < hi == len(ls) - 2 and "kit:track_ring" in "\n".join(ls[ki:fi])
       and ls[-1].startswith("  LOOK at ") and re.search(rx, ls[-1]) is not None,
       f"both switches on (a fresh process): a search with catalog rows AND a kit device prints the catalog rows, 'borrow one:', the "
       f"kit's rows, phase 3's design line and 'LOOK at <sheet>' as the LAST line ({[l[:34] for l in ls[-5:]] or err!r})")
    c2, kon, err2 = find_child([], q, True)
    kl = kon.rstrip("\n").splitlines()
    ok(c2 == 0 and bool(kl) and kl[0].startswith("[borrow] the Reaper kit draws these too") and "kit:track_ring" in kon
       and _at(kl, lambda l: l.startswith("  file one: ")) == len(kl) - 2 and "python -m studio.reapdesign add" in kl[-1],
       f"... a kit-only search (no catalog row): the kit's rows, then phase 3's design line ({[l[:34] for l in kl] or err2!r})")
    c3, off, err3 = find_child(FIND_ROWS, q, False)
    c4, koff, err4 = find_child([], q, False)
    ol = off.rstrip("\n").splitlines()
    ok(c3 == 0 and c4 == 0 and "kit:" not in off + koff and "reapdesign" not in off + koff and bool(ol) and ol[-1].startswith("  LOOK at ")
       and koff.startswith(f"[borrow] nothing in the catalog matches \"{q}\""),
       f"both switches off (a fresh process): no kit row, no design line - the sheet's line the last one; a kit-only search says "
       f"'nothing in the catalog matches' ({(err3 or err4)[-160:]!r})")
    base, how = base_ref()
    src = _git("show", f"{base}:studio/reapborrow.py") if base else None
    if src is None:
        ok(False, f"the code before the kit's studio/reapborrow.py ({how})")
        return
    bp = os.path.join(TMP, "base_reapborrow.py")
    open(bp, "w", encoding="utf-8").write(src)
    b3, boff, be3 = find_child(FIND_ROWS, q, False, bp)
    b4, bkoff, be4 = find_child([], q, False, bp)
    ok(b3 == 0 and b4 == 0 and off == boff and koff == bkoff,
       f"... both searches byte for byte the text of the code before the kit ({base[:9]}, {how})"
       + ("" if off == boff else " - " + first_diff(boff, off)) + ("" if koff == bkoff else " - " + first_diff(bkoff, koff))
       + (f" ({(be3 or be4)[-160:]!r})" if b3 or b4 else ""))
    b5, bon, be5 = find_child(FIND_ROWS, q, True, bp)
    bl = bon.rstrip("\n").splitlines()
    bh = _at(bl, lambda l: "python -m studio.reapdesign add" in l)
    want = "\n".join(bl[:bh] + ls[ki:fi + 1] + bl[bh:]) + "\n" if bh is not None and None not in (ki, fi) else None
    ok(b5 == 0 and want is not None and on == want,
       f"... both on: the text of the code before the kit (phase 3's design line, then LOOK) with ONLY the kit's rows put in above the "
       f"design line" + ("" if on == want else " - " + first_diff(want, on)) + (f" ({be5[-160:]!r})" if b5 else ""))
    # 2026-11-17 (the followers' unlock): AS SHIPPED - a fresh process with no switch - the kit's rows (the followers' only until the
    # kit's release, 2026-11-27, every device's since: their words here
    # reach no layout device: the same rows as both on), right above its LOOK line; since 2026-11-27 (the Designer's release) phase
    # 3's design line between them, as both on
    c6, sh, err6 = find_child(FIND_ROWS, q, None)
    c7, ksh, err7 = find_child([], q, None)
    want6 = "\n".join(ol[:-1] + ls[ki:fi + 1] + ls[hi:hi + 1] + ol[-1:]) + "\n" if ol and None not in (ki, fi, hi) else None
    want7 = "\n".join(kl) + "\n" if kl else None
    lay = [d for d in LAYOUT_DEVS if f"kit:{d}" in sh + ksh]
    ok(c6 == 0 and c7 == 0 and want6 is not None and sh == want6 and ksh == want7 and "kit:track_ring" in sh and not lay
       and "python -m studio.reapdesign add" in sh and "python -m studio.reapdesign add" in ksh,
       f"AS SHIPPED (a fresh process, no switch): both off's text with ONLY the kit's rows (every device open since 2026-11-27 - "
       f"these words reach the followers alone) and phase 3's design line (the Designer ON since 2026-11-27) put in above its LOOK "
       f"line; a "
       f"kit-only search: the kit's rows, then the design line - never a layout device ({lay})"
       + ("" if sh == want6 else " - " + first_diff(want6, sh)) + ("" if ksh == want7 else " - " + first_diff(want7, ksh))
       + (f" ({(err6 or err7)[-160:]!r})" if c6 or c7 else ""))
    c8, lsh, err8 = find_child([], "line chart that draws itself", None)
    c9, loff, err9 = find_child([], "line chart that draws itself", False)
    ll = lsh.rstrip("\n").splitlines()
    ok(c8 == 0 and c9 == 0 and "kit:line_chart" in lsh and bool(ll) and "python -m studio.reapdesign add" in ll[-1]
       and "kit:" not in loff,
       f"AS SHIPPED (the kit's release, 2026-11-27 - a fresh process, no switch): 'a line chart that draws itself' lists "
       f"kit:line_chart - a layout device - above the design line; both off: no kit row ({[l[:40] for l in ll]} "
       f"{(err8 or err9)[-160:]!r})")


# ================================================================================================ 6b. park: the template's own backdrop
FILM_ADD = '''

def zz_kit_test_film(ctx, t0, dur, src, caption=""):
    """a footage card: the shot's own clip in a frame, a caption under it"""
    rel = ctx.media(src)
    eid = ctx.clip(f'<div class="zzk-film"><video class="clip" data-start="{t0:.3f}" data-duration="{dur:.3f}" data-track-index="12" '
                   f'muted playsinline src="{rel}"></video></div><div class="zzk-cap">{E(caption)}</div>', t0, dur, 12)


TEMPLATES = TEMPLATES + [zz_kit_test_film]
'''


def _el(page, eid):
    """the page's element (one line of the page) whose id is eid"""
    return next((ln for ln in page.splitlines() if f'id="{eid}"' in ln), "")


def s6b_park_backdrop():
    """2026-11-16 review (group 2): kit:park wrapped EVERY element its template drew - the style's title over its dimmed footage (it
    takes bg, filled by hf_build) parked the dimmed copy of the frame with it: a shrinking video frame slid into the corner, keep_own
    cut it at the cut (a WARNING on every build) and left the tiny title alone"""
    kit_style()
    with unlocked(True):
        c, o = kit_add("park", "title_park", "--of", f"{SID_K}_title", "--corner", "tr", "--box", "0,430,1920,200")
        ok(c == 0, f"(fixture) kit:park around the style's title over its dimmed footage (it takes bg) ({o[-160:]!r})")
        load(SID_K)
        shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_title_park", "text": "The heist"}},
                 {"id": 2, "start": 4.0}, {"id": 3, "start": 8.0}]
        project("_rkt_parkbg", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(12.0, [("heist", 0.5)]), 12.0)
        page, log = build("_rkt_parkbg")
        js = page[page.find("<script>"):]
        m = re.search(r'tl\.fromTo\("#([\w-]+)",\{scale:1,x:0,y:0\},\{scale:(0\.\d+)[^}]*\},([\d.]+)\)', js)
        parked = _el(page, m.group(1)) if m else ""
        foot = re.findall(r'<video id="bg\d+"[^>]*src="media/mm\d+_shot_1\.mp4"[^>]*>', page)   # (the title's copy of shot 1's clip)
        ends = [float(re.search(r'data-start="([\d.]+)"', f).group(1)) + float(re.search(r'data-duration="([\d.]+)"', f).group(1))
                for f in foot]
        fade = [f for f in foot if m and re.search(r'tl\.to\("#' + re.escape(re.search(r'id="(bg\d+)"', f).group(1))
                                                   + r'",\{opacity:0[^}]*\},([\d.]+)\)', js)]
        ok(m and "The heist" in parked and "<video" not in parked and "media/mm" not in parked and "kept its own shot's footage" not in log
           and "stays on through 2 cuts" in log and foot and all(e <= 4.0 + 0.011 for e in ends) and fade,
           f"kit:park around a template that takes bg: ONLY its card parks - its dimmed copy of the shot's footage stays in its own shot, "
           f"fades as the card parks and ends at its cut (no keep_own WARNING) (parked: "
           f"{'its footage too' if '<video' in parked or 'media/mm' in parked else 'its card only'}; "
           f"footage ends {ends}, fades {len(fade)}; {[x.strip()[:150] for x in log.splitlines() if 'WARNING' in x or 'title_park' in x][:3]})")
        d = os.path.join(U.DIR, SID_K)
        th = open(os.path.join(d, "theme.py"), encoding="utf-8").read()
        i = th.index("\n\ndef demo(hf):")
        open(os.path.join(d, "theme.py"), "w", encoding="utf-8").write(th[:i] + FILM_ADD + th[i:])
        load(SID_K)
        c2, o2 = kit_add("park", "film_park", "--of", f"{SID_K}_film", "--corner", "tl")
        ok(c2 != 0 and "src" in o2 and f"{SID_K}_film" in o2 and RK.KIT_START in theme_txt() and f"{SID_K}_film_park" not in theme_txt(),
           f"... a footage card (it takes src: the shot's own clip, which ends at its cut) is refused as a park ({o2[-220:]!r})")


def s6c_park_own_hold():
    """2026-11-16 (the phase 2 landing): the park wrapper's signature kept its template's OWN `hold` default - a number for the
    shipped gamehype:gh_stamp / gta_reveal:gta_reveal_cards (hold=0) - so hf_build's span got 0: no Hold, the parked reminder ended
    at its own cut (exit 0, no warning). The park's own hold="auto" wins"""
    import inspect
    from studio import gtakit as GK
    kit_style()
    with unlocked(True):
        got = {}
        for key, what in (("gamehype:gh_stamp", "stamp"), ("gta_reveal:gta_reveal_cards", "cards")):
            c1, o1 = run("borrow", SID_K, key, "--as", f"{SID_K}_{what}", "--no-frame")
            c2, o2 = kit_add("park", f"{what}_park", "--of", f"{SID_K}_{what}", "--corner", "tr")
            mod = load(SID_K)
            src, fpk = getattr(mod, f"{SID_K}_{what}", None), getattr(mod, f"{SID_K}_{what}_park", None)
            sh = inspect.signature(src).parameters.get("hold") if callable(src) else None
            ph = inspect.signature(fpk).parameters.get("hold") if callable(fpk) else None
            got[key] = (c1, c2, None if sh is None else sh.default, None if ph is None else ph.default,
                        bool(callable(fpk) and GK.takes_hold(fpk)))
        ok(all(c1 == 0 and c2 == 0 and sd == 0 and pd == "auto" and GK.parse(pd) == "auto" and th for c1, c2, sd, pd, th in got.values()),
           f"kit:park --of a borrowed template whose own hold is 0 (gh_stamp, gta_reveal_cards): the park's hold is \"auto\" - "
           f"hf_build gives it a Hold (borrow / park exit, its own hold, the park's, takes a Hold: {got})")
        shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_stamp_park", "kind": "confirmed", "sub": "ROCKSTAR NEWSWIRE"}},
                 {"id": 2, "start": 3.0}, {"id": 3, "start": 5.5},
                 {"id": 4, "start": 8.0, "_src": None, "template": {"type": f"{SID_K}_title", "text": "Next"}}, {"id": 5, "start": 10.5}]
        project("_rkt_parkhold", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(13.0, [("confirmed", 0.4), ("Next", 8.6)]),
                13.0)
        page, log = build("_rkt_parkhold")
        m = re.search(r'class="clip tpl rk-park" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
        end = round(float(m.group(1)) + float(m.group(2)), 3) if m else None
        ok(end is not None and end > 3.0 + 0.5 and abs(end - 8.0) < 0.12 and "stays on through 2 cuts" in log,
           f"a real build: the parked stamp stays past its own cut (3.0 s) over the next plain shots, to the end of the last one it "
           f"spans (8.0 s) ({end}; {[x.strip()[:150] for x in log.splitlines() if 'stamp_park' in x or 'WARNING' in x][:3]})")


# ================================================================================================ 6d-8f. the phase 2 landing review
# 2026-11-16 (the phase 2 landing review): a park filed around a template a BORROWED / DESIGNED block written after the KIT block
# defines (6d), a parked designed diagram off its words and its numbers never checked (6e), a park that handed its Hold to a template
# whose hold is its own number (6f), two templates under one name (8e) and a preview that listed a call that drew nothing as drawn (8f)
SECS_ADD = '''

def zz_kit_test_secs(ctx, t0, dur, title, hold=0):
    """an info card that stays `hold` more seconds after its shot (the style's OWN number of seconds - never drawn for a Hold)"""
    on = dur + float(hold or 0)
    eid = ctx.clip(f'<div class="zzk-info"><span>{E(title)}</span></div>', t0, on, 13)
    _m().exit_fade(ctx, f"#{eid}", t0 + on, d=0.3)


def _alias():
    def zz_kit_test_alias(ctx, t0, dur, title):
        """the style's own card, made by a helper (no `def` line of its own name)"""
        ctx.clip(f'<div class="zzk-info"><span>{E(title)}</span></div>', t0, dur, 13)
    return zz_kit_test_alias


zz_kit_test_alias = _alias()
TEMPLATES = TEMPLATES + [zz_kit_test_secs, zz_kit_test_alias]
'''
DGM_ITEMS = [{"kind": "pin", "x": 0.3, "y": 0.4, "label": "Vice City", "at_word": "Vice"},
             {"kind": "pin", "x": 0.7, "y": 0.6, "label": "Port Gellhorn", "at_word": "port"},
             {"kind": "label", "x": 0.5, "y": 0.2, "text": "the map", "at_word": "map"}]


@contextlib.contextmanager
def p3_unlocked(on=True):
    """Video Reaper phase 3 (studio/reapdesign.py: the Diagram Designer) opened - or locked - in this process for a block, the way
    unlocked() opens the kit: its module flag; locked = a tester's switch read as off too"""
    from studio import reapdesign as RD
    old, old_sw = RD.UNLOCKED, RD._switch
    RD.UNLOCKED = on
    if not on:
        RD._switch = lambda name: False
    try:
        yield RD
    finally:
        RD.UNLOCKED, RD._switch = old, old_sw


def design(*a):
    """python -m studio.reapdesign <a...> in this process -> (exit code, its output)"""
    from studio import reapdesign as RD
    out, code = io.StringIO(), 0
    with contextlib.redirect_stdout(out):
        try:
            code = RD.cli(list(a)) or 0
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
        except Exception as e:                                 # noqa: BLE001
            code = 99
            print(f"{type(e).__name__}: {e}")
    return code, out.getvalue()


def theme_add(code, sid=SID_K):
    """theme.py with code of the style's own put in before its demo()"""
    p = os.path.join(U.DIR, sid, "theme.py")
    th = open(p, encoding="utf-8").read()
    i = th.index("\n\ndef demo(hf):")
    open(p, "w", encoding="utf-8").write(th[:i] + code.replace("zz_kit_test", sid) + th[i:])


def park_view(name, sid=SID_K):
    """(its parameters, its docstring, its planner line) of a template of the style as theme.py loads now"""
    import inspect
    mod = load(sid)
    fn = getattr(mod, name, None)
    ps = set(inspect.signature(fn).parameters) if callable(fn) else set()
    line = next((ln for ln in str(mod.STYLE.get("planner") or "").splitlines() if f'"{name}"' in ln), "")
    return ps, str(getattr(fn, "__doc__", "") or ""), line


def s6d_park_order():
    """2026-11-16 (the phase 2 landing review): the KIT block was appended at the end of theme.py the first time, and a BORROWED /
    DESIGNED block written later went AFTER it. A park of a template that block defines was built while theme.py was still loading -
    its template not there yet: it got (ctx, t0, dur, *, hold) and 'it draws nothing' as its docstring, a bare planner line, and
    hf_build dropped every key the plan gave it (a stamp drawn with its defaults, a diagram skipped). The KIT block stays last"""
    from studio import reapdesign as RD
    kit_style()
    with unlocked(True):
        c1, o1 = kit_add("track_ring", "ring")
        c2, o2 = run("borrow", SID_K, "gamehype:gh_stamp", "--as", f"{SID_K}_stamp", "--no-frame")
        c3, o3 = kit_add("park", "stamp_park", "--of", f"{SID_K}_stamp", "--corner", "tr")
        txt = theme_txt()
        ps, doc, line = park_view(f"{SID_K}_stamp_park")
        bb, kb = txt.find(RB.BORROW_START), txt.find(RK.KIT_START)
        ok(c1 == c2 == c3 == 0 and -1 < bb < kb and {"kind", "sub", "hold"} <= ps and "draws nothing" not in doc and "stamp" in doc
           and '"kind"' in line,
           f"kit:park around a template of a BORROWED block written after the KIT block (track_ring first, then borrow gh_stamp): the "
           f"BORROWED block goes in BEFORE the KIT block, the park keeps the stamp's parameters, docstring and planner line ({c1} {c2} "
           f"{c3}; BORROWED at {bb}, KIT at {kb}; {sorted(ps)}; {doc[:70]!r}; {line[:90]!r}; {(o2 + o3)[-160:]!r})")
        shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_stamp_park", "kind": "rumour", "sub": "BLOOMBERG"}},
                 {"id": 2, "start": 3.0}, {"id": 3, "start": 5.5}]
        project("_rkt_parkorder", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(8.0, [("rumour", 0.5)]), 8.0)
        page, log = build("_rkt_parkorder")
        ok("<b>RUMOUR</b>" in page and "BLOOMBERG" in page and "CONFIRMED" not in page and 'class="clip tpl rk-park"' in page,
           f"... a real build draws the plan's own stamp (kind rumour, sub BLOOMBERG - never its defaults) and parks it "
           f"({[x.strip()[:150] for x in log.splitlines() if 'stamp_park' in x or 'WARNING' in x][:3]})")
    kit_style()
    with unlocked(True), p3_unlocked(True):
        c1, o1 = kit_add("track_ring", "ring")
        c2, o2 = design("add", SID_K, "diagram", "--as", f"{SID_K}_dgm", "--no-frame")
        c3, o3 = kit_add("park", "dgm_park", "--of", f"{SID_K}_dgm", "--corner", "tr")
        txt = theme_txt()
        ps, doc, line = park_view(f"{SID_K}_dgm_park")
        db, kb = txt.find(RD.BLOCK_START), txt.find(RK.KIT_START)
        ok(c1 == c2 == c3 == 0 and -1 < db < kb and {"items", "title", "hold"} <= ps and "DIAGRAM DESIGNER" in doc
           and '"items"' in line,
           f"... and of a phase 3 DESIGNED block (python -m studio.reapdesign add after the KIT block): the DESIGNED block goes in before "
           f"it, the park keeps the diagram's parameters, docstring and planner line ({c1} {c2} {c3}; DESIGNED at {db}, KIT at {kb}; "
           f"{sorted(ps)}; {doc[:60]!r}; {line[:90]!r}; {(o2 + o3)[-160:]!r})")
        a, b = txt.find(RD.BLOCK_START), txt.find(RD.BLOCK_END) + len(RD.BLOCK_END)
        old = txt[:a].rstrip("\n") + "\n\n\n" + txt[b:].lstrip("\n")
        open(os.path.join(U.DIR, SID_K, "theme.py"), "w", encoding="utf-8").write(old.rstrip("\n") + "\n\n\n" + txt[a:b] + "\n")
        ps0, doc0, _l0 = park_view(f"{SID_K}_dgm_park")
        with contextlib.redirect_stdout(io.StringIO()):
            probs = R.check(U.read(SID_K), need_preview=False)
        hit = [p for p in probs if f"{SID_K}_dgm_park" in p]
        ok("items" not in ps0 and hit and f"kit:park --as {SID_K}_dgm_park --of {SID_K}_dgm --corner tr" in hit[0],
           f"a theme.py written before the fix (its KIT block BEFORE the DESIGNED block that defines the park's template): check (and so "
           f"done) says the park lost its template's parameters and the command that files it again ({sorted(ps0)}; {hit[:1]})")
        c4, o4 = kit_add("park", "dgm_park", "--of", f"{SID_K}_dgm", "--corner", "tr")
        txt2 = theme_txt()
        ps2, doc2, line2 = park_view(f"{SID_K}_dgm_park")
        with contextlib.redirect_stdout(io.StringIO()):
            probs2 = R.check(U.read(SID_K), need_preview=False)
        ok(c4 == 0 and -1 < txt2.find(RD.BLOCK_START) < txt2.find(RK.KIT_START) and {"items", "title"} <= ps2 and '"items"' in line2
           and not any(f"{SID_K}_dgm_park" in p for p in probs2),
           f"... filed again, the KIT block moves after it: the park has the diagram's parameters and planner line, check says nothing "
           f"of it ({c4} {o4[-160:]!r}; {sorted(ps2)}; {[p[:120] for p in probs2 if 'dgm_park' in p]})")


def s6e_park_as_its_template():
    """2026-11-16 (the phase 2 landing review): the park wrapper said line_times = False and carried none of its template's runtime
    attributes - a parked designed diagram came in at its own pace (no `times`: tplsync.takes_times read the park's False) and the
    graphics merge's "said in that shot" check read no number of its items (no _reap_shown) - the bug the phase 3 review fixed"""
    from studio import gtakit as GK
    kit_style()
    with unlocked(True), p3_unlocked(True):
        design("add", SID_K, "diagram", "--as", f"{SID_K}_dgm", "--no-frame")
        c, o = kit_add("park", "dgm_park", "--of", f"{SID_K}_dgm", "--corner", "tr")
        mod = load(SID_K)
        fd, fp = getattr(mod, f"{SID_K}_dgm", None), getattr(mod, f"{SID_K}_dgm_park", None)
        got = {}
        for w in ("dgm", "dgm_park"):
            shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_{w}", "title": "Two cities", "items": DGM_ITEMS}},
                     {"id": 2, "start": 4.0}, {"id": 3, "start": 7.0}]
            project(f"_rkt_{w}", dict(GPLAN, theme=SID_K, style=SID_K), shots,
                    words_for(10.0, [("Vice", 0.9), ("port", 1.8), ("map", 2.7)]), 10.0)
            page, log = build(f"_rkt_{w}")
            m = re.search(re.escape(f"{SID_K}_{w}") + r" - its 3 items each on its word \(([\d., ]+) s\)", log)
            got[w] = ([float(x) for x in m.group(1).split(",")] if m else None, "rdz-" in page,
                      [x.strip()[:150] for x in log.splitlines() if w in x or "WARNING" in x][:3])
        want = [0.65, 1.55, 2.45]
        ok(c == 0 and TS.takes_times(fp) is True and got["dgm"][0] is not None
           and all(abs(a - b) < 0.06 for a, b in zip(got["dgm"][0], want)) and got["dgm_park"][0] is not None
           and len(got["dgm_park"][0]) == 3 and all(abs(a - b) < 0.06 for a, b in zip(got["dgm_park"][0], want)) and got["dgm_park"][1],
           f"a parked designed diagram: each item on its word (Vice 0.9 s, port 1.8 s, map 2.7 s) as the diagram's own are - tplsync "
           f"judges the template it parks ({c}; {got})")
        tp = {"title": "Two cities", "items": [{"kind": "stat", "x": 0.5, "y": 0.5, "value": 45, "label": "cars"},
                                               {"kind": "pin", "x": 0.3, "y": 0.4, "label": "Vice City"}]}
        a = PG.unsaid_numbers(dict(tp, type=f"{SID_K}_dgm"), lambda: [])
        b = PG.unsaid_numbers(dict(tp, type=f"{SID_K}_dgm_park"), lambda: [])
        ok(a and b == a and any("45" in x for x in b),
           f"... and the graphics merge's 'said in that shot' check reads its items' numbers (a stat 45 nobody said) as for the diagram "
           f"itself ({a} / {b})")
        ok(callable(fd) and callable(fp) and GK.shipped(fp) == GK.shipped(fd) and getattr(fp, "hold_span", None) is True,
           "... it is judged as the template it parks (gtakit.shipped) and still takes a Hold of its own")


def s6f_park_own_number():
    """2026-11-16 (the phase 2 landing review): _park_call gave EVERY parked template that has a `hold` the park's Hold - also one
    whose hold is its own number (its seconds: bug mwelel3h's rule, gtakit.takes_hold False). With the landing's hold='auto' every
    such park followed by a plain shot got a Hold: `dur + float(hold)` raised TypeError and hf_build skipped the whole card"""
    from studio import gtakit as GK
    kit_style()
    theme_add(SECS_ADD)
    with unlocked(True):
        load(SID_K)
        c, o = kit_add("park", "secs_park", "--of", f"{SID_K}_secs", "--corner", "tr")
        mod = load(SID_K)
        inner = getattr(mod, f"{SID_K}_secs", None)
        shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_secs_park", "title": "Vice City"}},
                 {"id": 2, "start": 3.0}, {"id": 3, "start": 5.5},
                 {"id": 4, "start": 8.0, "_src": None, "template": {"type": f"{SID_K}_title", "text": "Next"}}, {"id": 5, "start": 10.5}]
        project("_rkt_parksecs", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(13.0, [("Vice", 0.4), ("Next", 8.6)]), 13.0)
        page, log = build("_rkt_parksecs")
        m = re.search(r'class="clip tpl rk-park" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
        end = round(float(m.group(1)) + float(m.group(2)), 3) if m else None
        ok(c == 0 and callable(inner) and not GK.takes_hold(inner) and end is not None and end > 3.5 and "Vice City" in page
           and "secs_park skipped" not in log and "stays on through 2 cuts" in log,
           f"kit:park around the style's own card whose hold is its own number of seconds: it gets no Hold (its own default), the card "
           f"is drawn and parks over the next plain shots ({c} {o[-120:]!r}; parked to {end}; "
           f"{[x.strip()[:160] for x in log.splitlines() if 'secs_park' in x or 'WARNING' in x][:3]})")


def s6g_plan_exit_park():
    """2026-11-16 (the phase 2 landing review fixes 2): template() gave a kit device hold="auto" only when its PICK says exit=park
    (--set exit=park:<corner>) - one filed plain kept hold=0, so a plan line's "exit": "park:tr" (every kit card takes it, s6_park
    calls it that way) got no Hold: it parked mid-shot and was gone at its own cut. The other way round, a device filed to park that a
    plan line fades got a Hold it never uses (the next shots marked held). The call's own exit decides (fn.hold_of - gtakit.asked:
    hf_build and stillmotion.held_text)"""
    import inspect
    from studio import gtakit as GK, stillmotion as SM
    kit_style()
    with unlocked(True):
        c1, o1 = kit_add("line_chart", "line")
        c2, o2 = kit_add("line_chart", "line2", "--set", "exit=park:tr")
        mod = load(SID_K)
        fl, fl2 = getattr(mod, f"{SID_K}_line", None), getattr(mod, f"{SID_K}_line2", None)
        pts = [["2019", 10], ["2021", 30], ["2023", 70]]
        shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_line", "title": "SALES", "points": pts, "exit": "park:tr"}},
                 {"id": 2, "start": 3.0}, {"id": 3, "start": 5.5},
                 {"id": 4, "start": 8.0, "template": {"type": f"{SID_K}_line2", "title": "SALES", "points": pts, "exit": "fade"}},
                 {"id": 5, "start": 10.5},
                 {"id": 6, "start": 13.0, "template": {"type": f"{SID_K}_line", "title": "SALES", "points": pts}},
                 {"id": 7, "start": 15.5}]
        hd = project("_rkt_exitpark", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(18.0), 18.0)
        page, log = build("_rkt_exitpark")
        ends = {round(float(m.group(1)), 1): round(float(m.group(1)) + float(m.group(2)), 2) for m in
                re.finditer(r'class="clip tpl rk-park" data-start="([\d.]+)" data-duration="([\d.]+)"', page)}
        said = [x.strip()[:150] for x in log.splitlines() if "_line" in x and ("stays on" in x or "WARNING" in x)]
        ok(c1 == c2 == 0 and abs((ends.get(0.0) or 0) - 8.0) < 0.12 and f"shot 1: {SID_K}_line stays on through 2 cuts" in log,
           f"a kit device filed plain (hold 0) whose PLAN line says \"exit\": \"park:tr\" parks and stays on over the next plain shots, to "
           f"the end of the last one (8.0 s) - never gone at its own cut (3.05 s) ({(o1 + o2)[-120:] if c1 or c2 else ''}ends {ends}; "
           f"{said})")
        ok(abs((ends.get(8.0) or 0) - 10.55) < 0.06 and not any(f"shot 4: {SID_K}_line2" in x for x in said),
           f"... a device filed to park (--set exit=park:tr) whose plan line says \"exit\": \"fade\" gets no Hold: it leaves at its own "
           f"cut (10.55 s), no shot after it held ({ends.get(8.0)}; {said})")
        ok(abs((ends.get(13.0) or 0) - 15.55) < 0.06 and not any(f"shot 6: {SID_K}_line" in x for x in said),
           f"... and one filed plain with no exit in its plan line fades at its cut, as before ({ends.get(13.0)})")
        plan = json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8"))
        reg = json.load(open(os.path.join(hd, "sources.json"), encoding="utf-8"))
        held = SM.held_text(plan["shots"], reg, plan)
        ok(sorted(held) == [1, 2], f"stillmotion.held_text (the still moves under held text) agrees with the page: shots 2 and 3 are "
                                   f"under the parked line, no shot after the fading ones ({held})")
    with unlocked(False):
        a1 = GK.asked(fl, {"exit": "park:tr"}, inspect.signature(fl).parameters) if callable(fl) else None
        a2 = GK.asked(fl2, {"exit": "fade"}, inspect.signature(fl2).parameters) if callable(fl2) else None
        ok(a1 == 0 and a2 == "auto", f"locked: the hold a call asks for is the signature's default, exactly as before ({a1!r}, {a2!r})")


def s8e_one_name():
    """2026-11-16 (the phase 2 landing review): `borrow <id> kit:<device> --as <w>` refused a w theme.py has as a `def` or a BORROWED
    pick only - a DESIGNED block's template of that name (or one the style makes another way) was taken: two templates under one
    name, the renderer drew one (user_styles.register: the first), the module, demo() and the preview the other"""
    kit_style()
    theme_add(SECS_ADD)
    with unlocked(True), p3_unlocked(True):
        c1, o1 = design("add", SID_K, "diagram", "--as", f"{SID_K}_scene", "--no-frame")
        load(SID_K)                                            # (registered on studio.motion, as a fresh process's import does)
        before = theme_txt()
        c2, o2 = kit_add("line_chart", "scene")
        after = theme_txt()
        ok(c1 == 0 and c2 != 0 and "designed" in o2 and after == before and after.count(f"{SID_K}_scene = ") == 1,
           f"borrow kit:line_chart --as <a DESIGNED block's name> is refused, theme.py unchanged - one template of that name "
           f"({c1} {c2} {o2[-200:]!r}; {after.count(f'{SID_K}_scene = ')} assignment(s))")
        c3, o3 = kit_add("line_chart", "alias")
        ok(c3 != 0 and f"{SID_K}_alias" in o3 and theme_txt() == after,
           f"... and the name of a template the style makes another way (a helper's function: no `def` line of its name) ({c3} "
           f"{o3[-200:]!r})")
        c4, o4 = kit_add("line_chart", "chart_one")
        ok(c4 == 0 and f"{SID_K}_chart_one = _RK.template(" in theme_txt(), f"... another name is filed ({c4} {o4[-160:]!r})")


DEMO_DREW = '''

def demo(hf):
    import shutil
    M = _m()
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(hf)
    ctx = M.Ctx(hf, theme=ID)
    S = lambda f: os.path.join(HERE, "demo_src", f)
    ctx.bg(S("a.mp4"), 0.0, 4.0, move="none")
    __CALL__
    ctx.bg(S("b.mp4"), 4.0, 3.0, move="none")
    zz_kit_test_title(ctx, 4.0, 3.0, "KIT TEST", bg=S("b.mp4"))
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 7.0))
'''


def preview_with(call, kit_on, p3_on, lock=None):
    """research/preview.json's record (templates drawn, left out) of the style's preview with demo() making `call` over a clip at 0-4 s
    -> (its record, its page, its build log); lock = the kit's lock for it (a context manager - 2026-11-17: followers_only()) instead
    of unlocked(kit_on)"""
    p = os.path.join(U.DIR, SID_K, "theme.py")
    txt = open(p, encoding="utf-8").read()
    if "def _demo_old(hf):" not in txt:
        txt = txt[:txt.index("def demo(hf):")] + "def _demo_old(hf):" + txt[txt.index("def demo(hf):") + len("def demo(hf):"):]
    else:
        txt = txt[:txt.index("\n\ndef demo(hf):")] + "\n"
    open(p, "w", encoding="utf-8").write(txt.rstrip("\n") + "\n" + DEMO_DREW.replace("__CALL__", call))
    MADE.append(os.path.join(ROOT, "projects", f"_reapprev_{SID_K}"))
    buf = io.StringIO()
    with (lock() if lock else unlocked(kit_on)), p3_unlocked(p3_on):
        mod = load(SID_K)
        try:
            with contextlib.redirect_stdout(buf):
                page_dir, pv = R._preview_build(U.read(SID_K), mod, U.path(SID_K, "hf"))
        except Exception as e:                                 # noqa: BLE001
            page_dir, pv = None, {"why": f"{type(e).__name__}: {str(e)[:200]}"}
    page = open(os.path.join(page_dir, "index.html"), encoding="utf-8").read() if page_dir else ""
    return pv, page, buf.getvalue()


def s8f_preview_drew_nothing():
    """2026-11-16 (the phase 2 landing review): the preview recorded a call as drawn once it RETURNED - a call that returned having
    drawn NOTHING stayed in research/preview.json's templates, never in left_out: phase 3's locked diagram (it prints 'it draws
    nothing'), a kit park whose template drew nothing, a borrowed catalog template the renderer skipped (animbuilder_rt never raises:
    'skipped ... - the shot keeps its footage'). compare said nothing and done passed the device - against this branch's What's new"""
    kit_style()
    with unlocked(True), p3_unlocked(True):
        c1, o1 = design("add", SID_K, "diagram", "--as", f"{SID_K}_dgm", "--no-frame")
        c2, o2 = kit_add("park", "dgm_park", "--of", f"{SID_K}_dgm", "--corner", "tr")
    c3, o3 = run("borrow", SID_K, "gamehype:gh_countdown", "--as", f"{SID_K}_count", "--no-frame")
    ok(c1 == c2 == c3 == 0, f"(fixture) a designed diagram, a kit park around it, a borrowed countdown ({c1} {c2} {c3} "
                            f"{(o1 + o2 + o3)[-200:]!r})")
    items = json.dumps(DGM_ITEMS[:2])
    res = {}
    for case, call, kon, don in (("park, phase 3 locked", f'zz_kit_test_dgm_park(ctx, 0.0, 4.0, title="Two cities", items={items})',
                                  True, False),
                                 ("diagram, phase 3 locked", f'zz_kit_test_dgm(ctx, 0.0, 4.0, title="Two cities", items={items})',
                                  False, False),
                                 ("diagram, phase 3 open", f'zz_kit_test_dgm(ctx, 0.0, 4.0, title="Two cities", items={items})',
                                  False, True),
                                 ("countdown skipped", 'zz_kit_test_count(ctx, 0.0, 4.0, days="twelve")', False, False),
                                 ("countdown drawn", 'zz_kit_test_count(ctx, 0.0, 4.0, days=12)', False, False)):
        pv, page, log = preview_with(call.replace("zz_kit_test", SID_K), kon, don)
        drawn = [x.get("type") for x in pv.get("templates") or []]
        left = {x.get("type"): x.get("why") for x in pv.get("left_out") or []}
        res[case] = (pv.get("through"), drawn, left, page, log, pv)
    for case, typ, why in (("park, phase 3 locked", f"{SID_K}_dgm_park", "a kit park whose template (phase 3's locked diagram) drew "
                                                                         "nothing"),
                           ("diagram, phase 3 locked", f"{SID_K}_dgm", "phase 3's locked diagram (it prints 'it draws nothing')"),
                           ("countdown skipped", f"{SID_K}_count", "a borrowed countdown the renderer skipped (days 'twelve')")):
        through, drawn, left, page, log, pv = res[case]
        ok(through == "hf_build" and typ not in drawn and typ in left,
           f"preview: {why} is LEFT OUT of research/preview.json, never listed as drawn (drawn {drawn}; left out {left}; "
           f"{[x.strip()[:140] for x in log.splitlines() if 'skipped' in x or 'draws nothing' in x or 'locked' in x][:2]}"
           f"{'; ' + str(pv.get('why')) if pv.get('why') else ''})")
    through, drawn, left, page, log, pv = res["park, phase 3 locked"]
    ok('class="clip tpl rk-park"' not in page, "... the reel's page has no parked clip of it")
    through, drawn, left, page, log, pv = res["countdown skipped"]
    spans, gone = R._reel_spans(pv)
    miss = R._reel_miss({"template": f"{SID_K}_count", "ours": 1.0}, spans, gone)
    # (2026-11-16, the landing review fixes 2: "skipped", never the one-template-per-shot "gone" - and what its call said, never
    #  "the build log above")
    ok(miss is not None and miss[1] == "skipped" and "left that call out" in miss[0] and "drew nothing" in miss[0]
       and "keeps its footage" in miss[0] and "build log" not in miss[0],
       f"... so precision (done) says its device is not in the reel: its call drew nothing, with what it said ({miss})")
    for case, typ in (("diagram, phase 3 open", f"{SID_K}_dgm"), ("countdown drawn", f"{SID_K}_count")):
        through, drawn, left, page, log, pv = res[case]
        ok(through == "hf_build" and typ in drawn and typ not in left,
           f"preview ({case}): a call that draws is listed as drawn, as before (drawn {drawn}; left out {left})")


RAISE_ADD = '''

def zz_kit_test_card(ctx, t0, dur, text):
    """a card the renderer cannot draw on the reel's shot (it raises in the preview's own build only - hf_build skips it there)"""
    if "_reapprev_" in os.path.abspath(str(getattr(ctx, "hf", ""))):
        raise ValueError("zz_kit_test_card: no picture for this shot")
    ctx.clip(f'<div class="zzk-info"><span>{E(text)}</span></div>', t0, dur, 13)


TEMPLATES = TEMPLATES + [zz_kit_test_card]
'''


def s8g_preview_why():
    """2026-11-16 (the phase 2 landing review fixes 2): a template hf_build skipped became a left_out record whose only why was 'the
    renderer did not draw it on its shot (the build log above says why)' - check / done printed it with no build log above, and they,
    compare and the video-reaper skill answered every left-out call with the one-template-per-shot remedy ('give it a clip of its own
    in demo()'): it had its own shot and clip, so the reap looped preview -> compare -> done on the same refusal. The record keeps the
    error (kit locked: the preview of every reap)"""
    kit_style()
    theme_add(RAISE_ADD)
    err = f"ValueError: {SID_K}_card: no picture for this shot"
    pv, page, log = preview_with(f'{SID_K}_card(ctx, 0.0, 4.0, "TWO")', False, False)
    left = [x for x in pv.get("left_out") or [] if x.get("type") == f"{SID_K}_card"]
    why = str(left[0].get("why") or "") if left else ""
    ok(pv.get("through") == "hf_build" and pv.get("v") == R.PREVIEW_V and left and err in why and "build log" not in why
       and left[0].get("cause") == "renderer",
       f"preview (the kit locked): a template the renderer skipped (it raised on its own shot) is left out WITH its error - never 'the "
       f"build log above says why' ({left or pv.get('why')}; {[x.strip()[:140] for x in log.splitlines() if 'skipped' in x][:1]})")
    notes = [n_ for n_ in pv.get("notes") or [] if f"{SID_K}_card" in n_]
    ok(notes and err in notes[0] and "a clip of its own" not in notes[0], f"... the preview's own note says the error too ({notes})")
    spans, gone = R._reel_spans(pv)
    miss = R._reel_miss({"template": f"{SID_K}_card", "ours": 1.0}, spans, gone)
    ok(miss is not None and miss[1] == "skipped" and err in miss[0] and "build log" not in miss[0],
       f"... so precision (check / done) and compare say it was SKIPPED, with the error - never the one-template-per-shot drop "
       f"('gone': give it a clip of its own) ({miss})")


def s8h_preview_locked_pick():
    """2026-11-17 round 2 (kitfast/rr3_preview1.log): a style whose demo() still calls a LOCKED kit pick (a layout device while only
    the followers are open - or any pick on a PC with both switches off: a tester's style) stopped `python -m app.reaper preview`
    with an uncaught ValueError from the kit's locked wrapper (studio/reapkit.py template(), through app/reaper.py _demo_record ->
    theme.py demo()) - origin/main the same, both switches off. The pick is skipped with ONE warning line, the renderer's own skip
    ("skipped - ValueError: ... (it stays its own footage)"): the shot keeps its footage, the rest of the reel is drawn"""
    kit_style()
    with unlocked(True):
        c1, o1 = kit_add("line_chart", "line")
        c2, o2 = kit_add("track_ring", "ring")
    ok(c1 == c2 == 0, f"(fixture) a tester's style: a line chart pick + a ring pick, filed while the kit was open ({(o1 + o2)[-160:]!r})")
    call = f'{SID_K}_line(ctx, 0.0, 4.0, points=[["2024", 10], ["2025", 30]], title="Players")'
    for case, kon, lock in (("both switches off", False, None), ("only the followers open", False, followers_only)):
        pv, page, log = preview_with(call, kon, False, lock=lock)
        warn = [x.strip() for x in log.splitlines() if "WARNING" in x and f"{SID_K}_line" in x]
        left = {x.get("type"): x for x in pv.get("left_out") or []}
        lf = left.get(f"{SID_K}_line") or {}
        ok(pv.get("through") == "hf_build" and len(warn) == 1 and "skipped - ValueError" in warn[0] and "locked" in warn[0]
           and "Traceback" not in log and f"{SID_K}_title" in [x.get("type") for x in pv.get("templates") or []]
           and "locked" in str(lf.get("why")) and lf.get("cause") == "renderer",
           f"preview ({case}): demo() calls the LOCKED line chart pick - the preview goes on, ONE warning line (the renderer's skip: the "
           f"shot keeps its footage), the rest of the reel drawn, the record says it was skipped and why "
           f"({pv.get('why') or warn}; left out {lf.get('why')!r})")
    renders, real_run = [], subprocess.run

    def fake_run(cmd, *a, **k):                                # (the render itself: a stand-in reel of the page's length - s8b)
        if isinstance(cmd, (list, tuple)) and "hyperframes" in cmd:
            html = open(os.path.join(k.get("cwd") or os.getcwd(), "index.html"), encoding="utf-8").read()
            dur = float(re.search(r'data-composition-id="main" data-start="0" data-duration="([\d.]+)"', html).group(1))
            renders.append(html)
            return real_run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", f"{dur:.3f}",
                             "-pix_fmt", "yuv420p", cmd[cmd.index("-o") + 1]], check=True)
        return real_run(cmd, *a, **k)
    subprocess.run = fake_run
    try:
        with followers_only(), p3_unlocked(False):
            load(SID_K)
            code, out = run("preview", SID_K)
    finally:
        subprocess.run = real_run
    warn = [x.strip() for x in out.splitlines() if "WARNING" in x and f"{SID_K}_line" in x]
    ok(code == 0 and "preview ready" in out and len(warn) == 1 and "Traceback" not in out and renders,
       f"`python -m app.reaper preview {SID_K}` with that pick locked runs to its end (exit {code}): ONE warning line for it "
       f"({warn or out.strip()[-300:]!r})")


# ================================================================================================ 10. the style's own look
THEME_LIGHT = '''"""Kit Light - a made-up LIGHT reaped style (a paper documentary: cream paper, black ink, one red accent; tools/reaper_kit_selftest.py)"""
import os

ID = "zz_kit_light"


def zz_kit_light_title(ctx, t0, dur, text):
    """a black title on the cream paper"""
    ctx.clip(f'<div class="zkl-title">{text}</div>', t0, dur, 12)


TEMPLATES = [zz_kit_light_title]
CSS = """
.zkl-stage{position:absolute;inset:0;background:#F3EDE2}
.zkl-title{position:absolute;left:120px;top:400px;font-family:'Anton';font-weight:400;font-size:120px;color:#141414}
.zkl-tag{font-family:'Mont';font-weight:700;font-size:30px;color:#C8102E;background:#F3EDE2;border:3px solid #141414}
.zkl-note{font-family:'Mont';font-weight:600;font-size:34px;color:#3A3A3A}
"""
THEME = {"accent": "#C8102E", "background": "#F3EDE2", "css": CSS}
STYLE = {"name": "Kit Light", "niche": "history", "tagline": "a made-up test style", "description": "cream paper, black ink, a red accent",
         "templates": ["Title"], "formats": ["long"], "plan": {}, "shot_len": "3-5", "planner": "STYLE: Kit Light"}


def demo(hf):
    pass
'''


def _hue(c):
    from studio import animcolor as AC
    return AC.hls(c)[0]


def s10_look():
    """2026-11-16 review (group 2): look() took a light style's background as its dark, then fell straight to the kit's own plum
    #0F0B18 (never the style's own ink), and any style with one accent got the kit's mint #3DF2C4 as its second colour - every second
    Gantt bar, the lit figure of '1 in 10', a lit limb / prop in a colour the style never uses"""
    from studio import animcolor as AC
    mint, plum = RK.DEFAULT_LOOK["accent2"], RK.DEFAULT_LOOK["dark"]
    looks = {}
    with unlocked(True):
        for sid, src in (("zz_kit_light", THEME_LIGHT),
                         ("zz_kit_yellow", THEME_LIGHT.replace("zz_kit_light", "zz_kit_yellow").replace("zkl-", "zky-")
                          .replace("#F3EDE2", "#0B0B0B").replace("#141414", "#FFFFFF").replace("#C8102E", "#FFC400")
                          .replace("#3A3A3A", "#D0D0D0"))):
            shutil.rmtree(os.path.join(U.DIR, sid), ignore_errors=True)
            make_style(sid, src)
            looks[sid] = RK.look(sid, load(sid))
        lt, ye = looks["zz_kit_light"], looks["zz_kit_yellow"]
        ok(lt["dark"] == "#141414" and lt["light"].upper() == "#F3EDE2",
           f"a LIGHT style (cream paper #F3EDE2, ink #141414): the kit's panels / stage in its OWN dark (its ink), its light its paper - "
           f"never the kit's plum {plum} ({lt})")
        bad = [(n, x["accent2"]) for n, x in looks.items() if x["accent2"].upper() == mint or x["accent2"].upper() == x["accent"].upper()
               or abs(((_hue(x["accent2"]) - _hue(x["accent"])) + 180) % 360 - 180) > 12 or AC.hls(x["accent2"])[1] <= AC.hls(x["accent"])[1]]
        ok(not bad, f"a style with ONE accent (red / yellow): its second colour is its own accent, lighter - never the kit's mint {mint} "
                    f"(light {lt['accent2']} from {lt['accent']}, yellow {ye['accent2']} from {ye['accent']}; {bad})")
        kit_style()
        kit_add("gantt", "gantt")
        kit_add("neon_figure", "fig")
        kl = RK.look(SID_K, load(SID_K))
        ok(kl["accent"].upper() == PINK and kl["accent2"].upper() == TEAL and kl["dark"].upper() == NIGHT,
           f"... a style with its own second colour and a dark stage keeps them (pink / teal / night: {kl})")
        for dev, what in (("gantt", "gantt"), ("neon_figure", "fig")):
            c, o = kit_add(dev, what, sid="zz_kit_light")
            ok(c == 0, f"(fixture) kit:{dev} filed in the light style ({o[-120:]!r})")
        ml = load("zz_kit_light")
        _, h1, _ = page_of(lambda c: ml.zz_kit_light_gantt(c, 0.0, 4.0, rows=[["One", 2020, 2022], ["Two", 2021, 2024], ["Three", 2023, 2025]],
                                                           title="Eras"), theme="zz_kit_light", total=4.5)
        _, h2, _ = page_of(lambda c: ml.zz_kit_light_fig(c, 0.0, 4.0, n=6, highlight=2, prop="phone"), theme="zz_kit_light", total=4.5)
        r2, g2, b2 = RK._rgb(mint)
        r3, g3, b3 = RK._rgb(plum)
        leak = [x for x in (mint, plum, f"rgba({r2},{g2},{b2},", f"rgba({r3},{g3},{b3},") for h in (h1, h2) if x.lower() in h.lower()]
        ok(not leak and "rgba(20,20,20," in h1, f"... the light style's Gantt panel in its own ink, its figures in its own colours - the "
                                                f"kit's own mint / plum never on its page ({leak})")


# ================================================================================================ 10b. the style's own stage (Fix 1)
# 2026-11-26 (Video Reaper phase 2 fixes, Fix 1): the layout devices stood on the shot's dimmed footage or the kit's own gradient -
# never on the reaped style's OWN stage (its glow, its paper, its grid): its stage helper (a template of its own that draws only the
# stage, named in devices.json "helpers" - since 2026-11-27 also one of its TEMPLATES with a stage name: the Diagram Designer's
# choice) or its stage rule (the full-frame stage class of its CSS); their look had no checked setting
OWN_STAGE_ADD = '''

def zz_kit_test_stage(ctx, t0, dur):
    """the style's OWN stage and nothing else (a plum glow + its stars) - devices.json "helpers" names it"""
    stars = "".join(f'<i style="left:{(k * 37) % 97 + 1}%;top:{(k * 53) % 95 + 2}%;width:3px;height:3px"></i>' for k in range(12))
    ctx.clip(f'<div class="zzk-stage">{stars}</div>', t0, dur, 10)


TEMPLATES = TEMPLATES + [zz_kit_test_stage]
CSS = CSS + ".zzk-stage{position:absolute;inset:0;background:radial-gradient(circle at 30% 30%,#3a1a5e,#140A24)}"
THEME = dict(THEME, css=CSS)
'''
BAD_STAGE_ADD = '''

def zz_kit_test_bad_stage(ctx, t0, dur):
    """a stage helper that breaks half-way: it draws, then raises"""
    eid = ctx.clip('<div class="zzk-halfstage"></div>', t0, dur, 10)
    ctx.js.append(f'tl.set("#{eid}",{{opacity:0.5}},{t0:.3f});/*zzk-half*/')
    raise RuntimeError("the stage broke half-way")


TEMPLATES = TEMPLATES + [zz_kit_test_bad_stage]
'''
DASH_ADD = '''

def zz_kit_test_dashboard(ctx, t0, dur, value="12"):
    """a content template drawn by (ctx, t0, dur) alone whose name holds a stage word only inside another ("board") - no stage"""
    ctx.clip(f'<div class="zzk-dash">{value}</div>', t0, dur, 12)


TEMPLATES = [zz_kit_test_dashboard] + TEMPLATES
'''
OWN_CALLS = (("line_chart", "line", {"points": [["2024", 10], ["2025", 30]], "title": "Players"}),
             ("gantt", "gantt", {"rows": [["Trailer", 2023, 2024], ["Launch", 2026, 2026.5]], "title": "Road to launch"}),
             ("paper_card", "paper", {"title": "Report", "lines": ["One", "Two"]}),
             ("neon_figure", "fig", {"pose": "run", "label": "THE DRIVER"}),
             ("icon_tiles", "icons", {"items": ["car", "money"]}))
GRAD = "radial-gradient(circle at 50% 38%"                     # (the kit's own dark stage: _backdrop's gradient)


def stage_helpers(names, sid=SID_K):
    """research/devices.json "helpers" = exactly these templates of the style (its own stage)"""
    p = os.path.join(U.DIR, sid, "research", "devices.json")
    D = json.load(open(p, encoding="utf-8"))
    D["helpers"] = {n: "the style's own stage - the kit's layout devices stand on it" for n in names}
    json.dump(D, open(p, "w", encoding="utf-8"), indent=1)


def _stage_clip(html):
    """(id, start, duration, its stars) of the clip that holds the style's .zzk-stage on a page - None: there is none"""
    m = re.search(r'<div id="([\w-]+)" class="clip tpl [^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*>'
                  r'<div class="zzk-stage"(?: style="position:absolute;inset:0")?>((?:<i [^>]*></i>)*)</div></div>', html)
    return (m.group(1), float(m.group(2)), float(m.group(3)), m.group(4).count("<i ")) if m else None


def s10b_own_stage():
    """2026-11-26 (Video Reaper phase 2 fixes, Fix 1): a reaped style's line chart, Gantt, paper card, neon figure and icon tiles
    stood on the shot's dimmed footage (or the kit's own gradient), never on the style's own stage - the glow / paper its own cards
    stand on. They stand on it now (its stage helper, else its stage rule) in their own shot; backdrop="footage" keeps the footage
    exactly as before, a style with no stage draws as before, and borrow refuses a backdrop / tiles the kit cannot draw. 2026-11-27
    (the kit's release - the stack audit): that stage is the Diagram Designer's choice (reapdesign.own_stage): its helper, else a
    stage template among its TEMPLATES, else its stage rule as ONE full-frame div with its layers"""
    kw0, kw1 = OWN_CALLS[0][2], OWN_CALLS[1][2]
    with unlocked(True):
        kit_style()
        theme_add(OWN_STAGE_ADD)
        stage_helpers([f"{SID_K}_stage"])
        filed = {dev: kit_add(dev, what) for dev, what, _kw in OWN_CALLS}
        mod = load(SID_K)
        lk = RK.look(SID_K)
        ok(lk.get("sid") == SID_K, f"look() says whose look it is: the reaped style's id ({lk.get('sid')!r})")
        odd = {d: o.strip()[-140:] for d, (c, o) in filed.items() if c or "stage helper" not in o}
        ok(all(c == 0 and "its LOOK is the style's own" in o and "    backdrop: " in o and f"stage helper {SID_K}_stage" in o
               for c, o in filed.values()) and "    tiles: " in filed["icon_tiles"][1],
           f"each layout device is filed; borrow names its look settings (backdrop - icon_tiles' tiles too) and the stage it stands "
           f"on: the style's own stage helper ({odd})")
        bad = []
        for dev, what, kw in OWN_CALLS:
            fn = getattr(mod, f"{SID_K}_{what}")
            _h, html, ctx = page_of(lambda c, fn=fn, kw=kw: fn(c, 0.0, 4.0, bg=CLIP, **kw), total=4.5)
            st, js = _stage_clip(html), "\n".join(ctx.js)
            if not st or st[3] != 12 or abs(st[1]) > 1e-6 or abs(st[2] - 4.0) > 1e-6:
                bad.append(f"{dev}: its stage {st}")
            elif not re.search(r'tl\.to\("#' + re.escape(st[0]) + r'",\{opacity:0', js):
                bad.append(f"{dev}: its stage never leaves")
            hit = [x for x in ("<video", "brightness(.42)", GRAD) if x in html]
            if hit:
                bad.append(f"{dev}: {hit}")
        ok(not bad, f"line_chart / gantt / paper_card / neon_figure / icon_tiles over the shot's footage (bg): each on the style's "
                    f"OWN stage - its helper's clip with its 12 stars, in the device's own shot, leaving with it -, never the shot's "
                    f"dimmed footage, never the kit's own gradient ({bad})")
        bare = {k: v for k, v in lk.items() if k != "sid"}     # (the look of no reaped style: the backdrop exactly as before)
        c3, o3 = kit_add("line_chart", "line_foot", "--set", "backdrop=footage")
        mod = load(SID_K)
        _h, h_kw, c_kw = page_of(lambda c: getattr(mod, f"{SID_K}_line")(c, 0.0, 4.0, bg=CLIP, backdrop="footage", **kw0), total=4.5)
        _h, h_set, c_set = page_of(lambda c: getattr(mod, f"{SID_K}_line_foot")(c, 0.0, 4.0, bg=CLIP, **kw0), total=4.5)
        _h, _h0, c_old = page_of(lambda c: RK.line_chart(c, 0.0, 4.0, bg=CLIP, look=bare, **kw0), total=4.5)
        same = [(x.els, x.js) == (c_old.els, c_old.js) for x in (c_kw, c_set)]
        ok(c3 == 0 and all(same) and all("<video" in h and "brightness(.42)" in h and 'class="zzk-stage"' not in h
                                         for h in (h_kw, h_set)),
           f"backdrop=footage - a call's keyword, or filed with --set: the shot's dimmed footage exactly as before (the page of a "
           f"look of no reaped style), no stage ({c3} {o3.strip()[-100:]!r}; the same: {same})")
        c8, o8 = kit_add("line_chart", "line_park", "--set", "exit=park:tr")
        load(SID_K)
        tp = {"type": f"{SID_K}_line_park", "title": "Players", "points": kw0["points"]}
        shots = [{"id": 1, "start": 0.0, "template": tp}, {"id": 2, "start": 3.0}, {"id": 3, "start": 5.5},
                 {"id": 4, "start": 8.0, "_src": None, "template": {"type": f"{SID_K}_title", "text": "Next"}},
                 {"id": 5, "start": 10.5}]
        project("_rkt_ownstage", dict(GPLAN, theme=SID_K, style=SID_K), shots,
                words_for(13.0, [("2024", 0.8), ("2025", 1.6), ("Next", 8.6)]), 13.0)
        page, log = build("_rkt_ownstage")
        js = page[page.find("<script>"):]
        st = _stage_clip(page)
        pk = re.search(r'tl\.fromTo\("#([\w-]+)",\{scale:1,x:0,y:0\},\{scale:0\.\d+[^}]*\},([\d.]+)\)', js)
        fade = re.search(r'tl\.to\("#' + re.escape(st[0]) + r'",\{opacity:0[^}]*\},([\d.]+)\)', js) if st else None
        parked = _el(page, pk.group(1)) if pk else ""
        mp = re.search(r'class="clip tpl rk-park" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
        end = round(float(mp.group(1)) + float(mp.group(2)), 3) if mp else None
        ok(c8 == 0 and st and st[1] + st[2] <= 3.0 + 0.011 and pk and fade and fade.group(1) == pk.group(2) and "Players" in parked
           and "zzk-stage" not in parked and end is not None and abs(end - 8.0) < 0.12 and "stays on through 2 cuts" in log
           and "kept its own shot's footage" not in log and f"{SID_K}_line_park skipped" not in log and "brightness(.42)" not in page,
           f"a real build of a line chart filed to park (--set exit=park:tr) on the style's stage helper: the stage stays in its "
           f"own shot - it ends at its cut ({st and round(st[1] + st[2], 3)} s), fading as the card parks (at "
           f"{fade and fade.group(1)} / {pk and pk.group(2)} s) -, only the panel parks and stays over the next plain shots "
           f"({end} s), no keep_own WARNING ({[x.strip()[:140] for x in log.splitlines() if 'line_park' in x or 'WARNING' in x][:3]})")
        before = theme_txt()
        r1 = kit_add("line_chart", "line_bad", "--set", "backdrop=nope")
        r2 = kit_add("icon_tiles", "icons_bad", "--set", "tiles=glass")
        kept = theme_txt() == before
        r3 = kit_add("gantt", "gantt_stage", "--set", "backdrop=stage")
        ok(r1[0] != 0 and r2[0] != 0 and kept and all(x in r1[1] for x in ("backdrop", '"auto"', '"stage"', '"footage"'))
           and all(x in r2[1] for x in ("tiles", '"neon"', '"solid"', '"line"')) and r3[0] == 0
           and "'backdrop': 'stage'" in theme_txt(),
           f"LAYOUT_LOOKS: --set backdrop=nope and --set tiles=glass are refused, the key and the values it takes named, theme.py "
           f"as it was; --set backdrop=stage is filed ({r1[1].strip()[-140:]!r} / {r2[1].strip()[-140:]!r} / {r3[0]})")
        stage_helpers([])
        theme_add(DASH_ADD)                                    # (the review: a defaulted <id>_dashboard listed FIRST - never the stage)
        c4t, o4t = kit_add("paper_card", "paper_tpl")
        mod = load(SID_K)
        _h, h4t, _c = page_of(lambda c: getattr(mod, f"{SID_K}_gantt")(c, 0.0, 4.0, bg=CLIP, **kw1), total=4.5)
        st4t = _stage_clip(h4t)
        if RD_REL is not None:
            RD_REL._STAGES.clear()                             # (own_stage's cache keys on the files' times: a fresh answer)
        rd4 = RD_REL.own_stage(SID_K) if RD_REL is not None else None
        ok(c4t == 0 and f"stage template {SID_K}_stage" in o4t and st4t and st4t[3] == 12 and "<video" not in h4t
           and GRAD not in h4t and "zzk-dash" not in h4t
           and rd4 == {"how": "template", "name": f"{SID_K}_stage"} == RK._designer_stage(SID_K),
           f"(2026-11-27, the kit's release: ONE stage with the Diagram Designer) no stage helper named: the stage TEMPLATE among its "
           f"own TEMPLATES - the one the Designer stands its diagrams on (reapdesign.own_stage {rd4}) - its clip with its 12 stars "
           f"under the device, never the footage; a defaulted {SID_K}_dashboard listed before it is no stage (a stage word only "
           f"inside its name) ({st4t}; {o4t.strip()[-120:]!r})")
        tp_ = os.path.join(U.DIR, SID_K, "theme.py")           # (now (ctx, t0, dur) alone cannot draw its stage template)
        txt_ = theme_txt()                                     # (read BEFORE open(..., "w") empties the file)
        open(tp_, "w", encoding="utf-8").write(txt_.replace(f"def {SID_K}_stage(ctx, t0, dur):",
                                                            f"def {SID_K}_stage(ctx, t0, dur, text):"))
        c4, o4 = kit_add("paper_card", "paper_rule")
        mod = load(SID_K)
        _h, h4, _c = page_of(lambda c: getattr(mod, f"{SID_K}_gantt")(c, 0.0, 4.0, bg=CLIP, **kw1), total=4.5)
        st4 = _stage_clip(h4)
        ok(c4 == 0 and "stage rule .zzk-stage" in o4 and st4 and st4[3] == 0 and h4.count('class="zzk-stage"') == 1
           and '<div class="zzk-stage" style="position:absolute;inset:0"></div>' in h4 and "<video" not in h4 and GRAD not in h4,
           f"no stage template (ctx, t0, dur) alone can draw: its stage RULE (.zzk-stage fills the frame, an opaque background) - ONE "
           f"full-frame zzk-stage clip, as the Designer draws it, "
           f"under the device, never the footage ({st4}; {o4.strip()[-120:]!r})")
        theme_add(BAD_STAGE_ADD)
        stage_helpers([f"{SID_K}_bad_stage"])
        mod = load(SID_K)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            _h, h6, _c = page_of(lambda c: getattr(mod, f"{SID_K}_gantt")(c, 0.0, 4.0, **kw1), total=4.5)
        said = [ln for ln in buf.getvalue().splitlines() if f"{SID_K}_bad_stage" in ln]
        ok(len(said) == 1 and "zzk-half" not in h6 and h6.count('<div class="zzk-stage" style="position:absolute;inset:0"></div>') == 1,
           f"a stage helper that raises half-way: all it drew is taken back, ONE line says so, its stage rule is drawn instead "
           f"({said}; {_stage_clip(h6)})")
        kit_style()                                            # (a style with NO stage: no helper, no stage rule)
        filed = {dev: kit_add(dev, what) for dev, what, _kw in OWN_CALLS}
        mod = load(SID_K)
        bare = {k: v for k, v in RK.look(SID_K).items() if k != "sid"}
        bad = []
        for dev, what, kw in OWN_CALLS:
            fn = getattr(mod, f"{SID_K}_{what}")
            for bg in ((None, CLIP) if dev in ("line_chart", "icon_tiles") else (None,)):
                _h, h, c_ = page_of(lambda c, fn=fn, bg=bg, kw=kw: fn(c, 0.0, 4.0, bg=bg, **kw), total=4.5)
                _h, _h0, c0 = page_of(lambda c, d=dev, bg=bg, kw=kw: getattr(RK, d)(c, 0.0, 4.0, bg=bg, look=bare, **kw), total=4.5)
                if (c_.els, c_.js) != (c0.els, c0.js) or 'class="zzk-stage"' in h \
                        or not all(x in h for x in (("<video", "brightness(.42)") if bg else (GRAD,))):
                    bad.append(f"{dev}{' over footage' if bg else ''}")
        ok(not any(c for c, _o in filed.values()) and all("give it one" in o for _c, o in filed.values()) and not bad,
           f"a style with NO stage (no helper, no stage rule): the kit's own gradient, and over footage the shot's dimmed footage - "
           f"each exactly as before (the page of a look of no reaped style); borrow says how to give it one ({bad})")
        _h, h5, _c = page_of(lambda c: getattr(mod, f"{SID_K}_gantt")(c, 0.0, 4.0, bg=CLIP, backdrop="stage", **kw1), total=4.5)
        ok(GRAD in h5 and "<video" not in h5 and "brightness(.42)" not in h5,
           "... backdrop=stage there: the kit's own dark stage - never the shot's footage")
        theme_add(BAD_STAGE_ADD)
        stage_helpers([f"{SID_K}_bad_stage"])
        mod = load(SID_K)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            _h, h6, _c = page_of(lambda c: getattr(mod, f"{SID_K}_gantt")(c, 0.0, 4.0, **kw1), total=4.5)
        said = [ln for ln in buf.getvalue().splitlines() if f"{SID_K}_bad_stage" in ln]
        ok(len(said) == 1 and "zzk-half" not in h6 and GRAD in h6,
           f"... and a stage helper that raises there (no stage rule): taken back, said once, the kit's own gradient instead ({said})")


# ================================================================================================ 11. long text fits its box
MEASURE_JS = r'''
const fs = require("fs");
const [, , PUP, EXE, PROFILE] = process.argv;
const spec = JSON.parse(fs.readFileSync(0, "utf8"));
const done = (o, code) => { process.stdout.write(JSON.stringify(o)); process.exit(code); };
setTimeout(() => done({error: "the measuring took over 120 s"}, 1), 120000).unref();
(async () => {
  const puppeteer = require(PUP);
  const browser = await puppeteer.launch({executablePath: EXE, headless: true, pipe: true, userDataDir: PROFILE,
    args: ["--no-first-run", "--no-default-browser-check", "--disable-gpu", "--disable-extensions", "--allow-file-access-from-files",
           "--host-resolver-rules=MAP * ~NOTFOUND"]});
  const out = [];
  try {
    const page = await browser.newPage();
    await page.setRequestInterception(true);
    page.on("request", q => (/^(file|data|about):/.test(q.url()) ? q.continue() : q.abort()));
    await page.setViewport({width: 1920, height: 1080});
    for (const p of spec) {
      await page.goto(p.url, {waitUntil: "load"});
      await page.evaluate(() => document.fonts.ready);
      out.push(await page.evaluate(sels => {
        const R = r => [r.left, r.top, r.right, r.bottom].map(v => Math.round(v * 10) / 10);
        const res = {fonts: [...document.fonts].filter(f => f.status === "loaded").map(f => f.family.replace(/["']/g, ""))};
        // its text's line boxes (text nodes only), and those on a row no box that clips (overflow / a line clamp) hides
        const text = el => {
          const all = [], vis = [], w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
          for (let n = w.nextNode(); n; n = w.nextNode()) {
            if (!n.nodeValue.trim()) continue;
            const clips = [];
            for (let q = n.parentElement; q; q = q.parentElement) {
              const o = getComputedStyle(q);
              if (o.overflowX !== "visible" || o.overflowY !== "visible") clips.push(q.getBoundingClientRect());
              if (q === el) break;
            }
            const g = document.createRange(); g.selectNodeContents(n);
            for (const r of g.getClientRects()) {
              if (r.width <= 0.5 || r.height <= 0.5) continue;
              all.push(R(r));
              const my = (r.top + r.bottom) / 2;
              if (clips.every(c => my >= c.top - 1 && my <= c.bottom + 1)) vis.push(R(r));
            }
          }
          return [all, vis];
        };
        for (const [name, sel] of Object.entries(sels)) {
          res[name] = [...document.querySelectorAll(sel)].map(el => {
            const cs = getComputedStyle(el), [rects, vis] = text(el);
            return {box: R(el.getBoundingClientRect()), rects, vis, dir: cs.direction, fs: parseFloat(cs.fontSize),
                    text: el.textContent.trim().slice(0, 80)};
          });
        }
        return res;
      }, p.sels));
    }
  } finally { await browser.close(); }
  done(out, 0);
})().catch(e => done({error: String((e && e.stack) || e)}, 1));
'''


def chrome():
    """(the studio's headless Chrome, node_modules/puppeteer-core) - (None, None) when this PC has not got them"""
    ch = os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome", "chrome-headless-shell")
    exe = (glob.glob(os.path.join(ch, "*", "*", "chrome-headless-shell.exe")) + glob.glob(os.path.join(ch, "*", "*", "chrome-headless-shell"))
           + [None])[0]
    pup = os.path.join(ROOT, "node_modules", "puppeteer-core")
    return (exe, pup) if exe and os.path.isdir(pup) else (None, None)


def measure(pages):
    """[(the page's index.html, {name: css selector})] -> per page {name: [{box, rects (its text's line boxes), dir, fs, text}], fonts}:
    laid out by the studio's own headless Chrome (fonts loaded, no script run: what the frame shows before any tween)"""
    exe, pup = chrome()
    js = os.path.join(TMP, "measure.js")
    open(js, "w", encoding="utf-8").write(MEASURE_JS)
    spec = [{"url": "file:///" + os.path.abspath(p).replace("\\", "/"), "sels": sels} for p, sels in pages]
    r = subprocess.run(["node", js, pup, exe, os.path.join(TMP, "chrome_profile")], input=json.dumps(spec), capture_output=True,
                       encoding="utf-8", errors="replace", timeout=180)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        got = {"error": (r.stdout + r.stderr)[-400:]}
    if isinstance(got, dict):
        raise RuntimeError(f"headless Chrome: {got.get('error')}")
    return got


def _vis(e):
    """an element's text rects on its visible rows: a row's middle inside every box that clips it (a row a line clamp hides below it
    is not one - a glyph's box may reach past its line box, a tall display font's above / below it)"""
    return e.get("vis", [r for r in e["rects"] if (r[1] + r[3]) / 2 < e["box"][3] - 1])


def _rows(e):
    """an element's visible text rows (its text's line boxes grouped by their middle)"""
    mids = sorted((r[1] + r[3]) / 2 for r in _vis(e))
    rows = []
    for t in mids:
        if not rows or t - rows[-1] > 3:
            rows.append(t)
    return rows


def _over(a, b):
    """two rectangles [l, t, r, b] overlap (more than a pixel each way)"""
    return min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1


def _ink(e):
    """the union of an element's visible text rects"""
    rs = _vis(e) or e["rects"] or [e["box"]]
    return [min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs)]


def s11_long_text():
    """2026-11-16 review (group 2): text had no fit - the paper card's 76 px title wrapped over its rule and first line, its lines
    were cut mid-word (an Arabic one lost its start: its right end is clipped), 8 month labels ran into each other ('January
    20February'), a Gantt row label was cut ('Grand Theft Auto \\'), a 3-word icon label ran over its neighbour's. Laid out by the
    studio's own headless Chrome, as the reviewer measured them"""
    exe, pup = chrome()
    if not exe:
        print("  skip  the studio's headless Chrome or node_modules/puppeteer-core is not on this PC (the HyperFrames setup installs both)")
        return
    kit_style()
    pages = {}
    with unlocked(True):
        for dev, what in (("paper_card", "paper"), ("line_chart", "line"), ("gantt", "gantt"), ("icon_tiles", "icons")):
            kit_add(dev, what)
        mod = load(SID_K)
        title = "Leonida Police Department Investigation Report"
        lines = ["The suspect fled in a red coupe toward Vice Beach at 140 miles per hour",
                 "Witnesses saw two masked men leave the Vice City bank with bags of cash"]
        arabic = "هرب المشتبه به في سيارة حمراء نحو شاطئ فايس بسرعة مئة وأربعين ميلا في الساعة"
        cases = {
            "paper_long": lambda c: mod.zz_kit_test_paper(c, 0.0, 5.0, title=title, lines=lines, kicker="CASE FILE"),
            "paper_rtl": lambda c: mod.zz_kit_test_paper(c, 0.0, 5.0, title="تقرير الشرطة السري", lines=[arabic], kicker="CASE FILE"),
            "line_long": lambda c: mod.zz_kit_test_line(c, 0.0, 5.0, points=[[f"{mo} 2024", v] for mo, v in zip(
                ("January", "February", "March", "April", "May", "June", "July", "August"), (10, 14, 19, 17, 25, 31, 28, 40))],
                title="Players a month"),
            "gantt_long": lambda c: mod.zz_kit_test_gantt(c, 0.0, 5.0, rows=[["Grand Theft Auto VI reveal trailer", 2023, 2024],
                                                                          ["Second trailer and screenshots", 2024, 2025],
                                                                          ["Launch", 2026, 2026.5]], title="Road to launch"),
            "icons_six": lambda c: mod.zz_kit_test_icons(c, 0.0, 5.0, items=[["car", "GETAWAY CAR"], ["money", "$2.5 MILLION"],
                                                                         ["star", "FIVE STARS WANTED"], ["ship", "VICE CITY PORT"],
                                                                         ["phone", "BURNER PHONE"], ["key", "SAFE KEY"]]),
        }
        js_of = {}
        for name, call in cases.items():
            hf, html, ctx = page_of(call, total=5.5)
            pages[name] = os.path.join(hf, "index.html")
            js_of[name] = "\n".join(ctx.js)
        fam = RK.look(SID_K)["display"]
    sels = {"paper_long": {"card": ".rk-paper", "kids": ".rk-paper > div", "lns": ".rk-lns", "ln": ".rk-ln"},
            "paper_rtl": {"card": ".rk-paper", "kids": ".rk-paper > div", "lns": ".rk-lns", "ln": ".rk-ln"},
            "line_long": {"xl": ".rk-xl", "val": ".rk-val"}, "gantt_long": {"lab": ".rk-glab"}, "icons_six": {"lab": ".rk-tile b"}}
    got = dict(zip(sels, measure([(pages[n], s) for n, s in sels.items()])))
    missing = [(n, f) for n, g in got.items() for f in ([fam] if n != "paper_rtl" else []) + (["Mont"] if n != "icons_six" else [])
               if f not in g.get("fonts", [])]
    ok(not missing, f"(the pages are laid out in the style's own fonts: {fam} + Mont loaded - missing {missing})")
    side = lambda e: [r for r in e["rects"] if r[0] < e["box"][0] - 1.5 or r[2] > e["box"][2] + 1.5]   # noqa: E731

    def paper(g, ttl):
        kids = g["kids"]
        t = next((k for k in kids if k["text"] == ttl), None)
        rule = next((k for k in kids if not k["text"] and k["box"][3] - k["box"][1] <= 4), None)
        lns, card = (g["lns"] or [None])[0], (g["card"] or [None])[0]
        bad = []
        if not (t and rule and lns and card):
            return [f"title / rule / lines not found ({[k['text'][:20] for k in kids]})"]
        if len(_rows(t)) > 2:
            bad.append(f"the title takes {len(_rows(t))} rows")
        if _ink(t)[3] > rule["box"][1] + 1:
            bad.append(f"the title runs to {_ink(t)[3]:.0f} px, over its rule at {rule['box'][1]:.0f}")
        if rule["box"][3] > lns["box"][1] + 1:
            bad.append(f"the rule ({rule['box'][3]:.0f}) is under the lines' top ({lns['box'][1]:.0f})")
        for e in g["ln"]:
            if side(e):
                bad.append(f"the line {e['text'][:24]!r} runs past its box ({e['box'][0]:.0f}-{e['box'][2]:.0f}: {side(e)[0]})")
            if len(_rows(e)) > 2:
                bad.append(f"the line {e['text'][:24]!r} takes {len(_rows(e))} rows")
            if _ink(e)[3] > card["box"][3] - 8:
                bad.append(f"the line {e['text'][:24]!r} runs off the card ({_ink(e)[3]:.0f} > {card['box'][3]:.0f})")
        return bad
    bad1 = paper(got["paper_long"], title)
    ok(not bad1, f"paper card, a long title + long lines: the title fits in 2 rows ABOVE its rule, the lines below it, each whole (wrapped, "
                 f"never cut mid-word) inside the card ({bad1})")
    g = got["paper_rtl"]
    rtl = [e for e in g["ln"] if e["text"] == arabic]
    wipe = re.search(r'\.rk-ln:nth-of-type\(1\)",\{opacity:0,clipPath:"inset\(0 0 0 100%\)"\}', js_of["paper_rtl"])
    bad2 = paper(g, "تقرير الشرطة السري") + ([] if rtl and rtl[0]["dir"] == "rtl" else [f"the Arabic line is laid out {rtl and rtl[0]['dir']}"]) \
        + ([] if wipe else ["its typing wipe starts on the left (its END in Arabic)"])
    ok(not bad2, f"paper card, an ARABIC line: right to left (dir), whole - its first words never clipped -, typed in from its right "
                 f"(its start) ({bad2})")
    for name, key, what in (("line_long", "xl", "8 month labels of a line chart"), ("gantt_long", "lab", "Gantt row labels"),
                            ("icons_six", "lab", "6 icon labels")):
        es = got[name][key]
        bad = [f"{e['text'][:22]!r} runs past its box" for e in es if side(e)]
        bad += [f"{a['text'][:16]!r} over {b['text'][:16]!r}" for i, a in enumerate(es) for b in es[i + 1:] if _over(_ink(a), _ink(b))]
        bad += [f"{e['text'][:22]!r} takes {len(_rows(e))} rows" for e in es if len(_rows(e)) > 2]
        ok(es and not bad, f"{what}: each whole in its own box (a smaller size, 2 rows at most - or every other one shown), never cut "
                           f"and never over each other ({len(es)} labels; {bad[:4]})")
    vals = got["line_long"]["val"]
    bad = [f"{a['text']!r} over {b['text']!r}" for i, a in enumerate(vals) for b in vals[i + 1:] if _over(_ink(a), _ink(b))]
    ok(not bad, f"... and the line chart's values never over each other ({bad[:3]})")


# ================================================================================================ 12. numbers in the video's language
def s12_numbers():
    """2026-11-16 review (group 2): the kit wrote its static numbers the English way (_fmt: f'{v:,}') - a French video's line chart
    showed '1,500 M' and '12.5 M' beside a counter in '2 243,5 M' (hf_build turns the page's toLocaleString into the video's language,
    never the HTML) - the R4 bug mwdmfoyt again. Every number the kit writes itself goes through studio/vlang.py's num"""
    from studio import vlang as VL
    NB = " "
    kit_style()
    out = {}
    with unlocked(True):
        kit_add("line_chart", "line")
        kit_add("neon_figure", "fig")
        kit_add("gantt", "gantt")
        mod = load(SID_K)
        was = VL.current()
        try:
            for lang in ("fr", "en"):
                VL.use(lang)
                _, h1, _ = page_of(lambda c: mod.zz_kit_test_line(c, 0.0, 4.0, points=[["2022", 12.5], ["2023", 1500], ["2024", 2243.5]],
                                                                  unit=" M"), total=4.5)
                _, h2, _ = page_of(lambda c: mod.zz_kit_test_fig(c, 0.0, 4.0, pose="stand", rows=[["WANTED", 72.5]]), total=4.5)
                _, h3, _ = page_of(lambda c: mod.zz_kit_test_gantt(c, 0.0, 4.0, rows=[["Trailer", 2023, 2025.5]]), total=4.5)
                vals = re.findall(r'<div class="rk-val"[^>]*>([^<]*)</div>', h1)
                stat = re.findall(r'<span style="float:right[^"]*">([^<]*)</span>', h2)
                rng = re.findall(r'class="rk-grng"[^>]*>([^<]*)</div>', h3)
                out[lang] = (vals, stat, rng)
        finally:
            VL.use(was)
    fr, en = out["fr"], out["en"]
    ok(fr[0] == ["12,5 M", f"1{NB}500 M"] and fr[1] == ["72,5"] and fr[2] == ["2023 - 2025,5"],
       f"a FRENCH video: the line chart's values, a figure's stat and a Gantt year are written the French way - VL.num, as its counter "
       f"(values {fr[0]}, stat {fr[1]}, years {fr[2]})")
    ok(en[0] == ["12.5 M", "1,500 M"] and en[1] == ["72.5"] and en[2] == ["2023 - 2025.5"],
       f"... an English one exactly as before ({en})")


# ================================================================================================ 13. the planner lines
def _top_keys(line):
    """the keys a planner line's example object writes at its top level (never those of an item inside its lists)"""
    s = line.replace("{{", "{").replace("}}", "}")
    i, depth, keys = s.find("{"), 0, []
    j = i
    while 0 <= j < len(s):
        ch = s[j]
        if ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
            if depth == 0:
                break
        elif ch == '"':
            k = s.find('"', j + 1)
            if k < 0:
                break
            if depth == 1 and s[k + 1:k + 2] == ":":
                keys.append(s[j + 1:k])
            j = k
        j += 1
    return keys


def s13_planner_lines():
    """2026-11-16 review (group 2): (1) the planners take every whole word of a style's notes that is a template on studio.motion for
    one of the style's own - the paper card's line wrote "stamp":"<1 word>", and Movie Explainer's red `stamp` was listed as a
    template of every style with a paper card; (2) the icon tiles' line showed a bare "<icon>" item - its code name ('car', 'pin')
    is rarely said (never matched: 3 letters), and one item not said puts the whole row on its own pace"""
    kit_style()
    with unlocked(True):
        for dev, what, extra in (("track_ring", "ring", []), ("track_bracket", "brk", ["--set", "kind=reticle"]), ("track_spot", "spot", []),
                                 ("line_chart", "line", []), ("gantt", "gantt", []), ("paper_card", "paper", ["--set", "entry=slide"]),
                                 ("neon_figure", "fig", ["--set", "pose=phone", "--set", "prop=money"]),
                                 ("icon_tiles", "icons", ["--set", "tiles=solid"]),
                                 ("park", "info_park", ["--of", f"{SID_K}_info", "--corner", "tl"])):
            c, o = kit_add(dev, what, *extra)
            ok(c == 0, f"(fixture) kit:{dev} -> {SID_K}_{what} ({o[-120:]!r})")
        mod = load(SID_K)
        st = dict(mod.STYLE, id=SID_K, user=True)
        cat = PG._style_catalog(st)
        listed = re.findall(r"^- ([a-z][a-z0-9_]*)\(", cat, re.M)
        own = {f.__name__ for f in mod.TEMPLATES}
        ok(listed and set(listed) <= own and not PG._style_tpl(st, "stamp"),
           f"the planners' catalog of a style with every kit device lists ONLY its own templates - no word of a kit line is another "
           f"style's template (Movie Explainer's stamp) (others listed: {sorted(set(listed) - own)})")
        bad = []
        for p in RK._picks(RK.read_block(theme_txt())[0]):
            if p["device"] == "park":
                continue
            line = next((ln for ln in st["planner"].splitlines() if f'"type":"{p["w"]}"' in ln), "")
            keys = set(_top_keys(line)) - {"type"}
            fn = getattr(mod, p["w"])
            params = set(__import__("inspect").signature(fn).parameters)
            if not line or not keys <= params:
                bad.append(f"{p['w']}: {sorted(keys - params) or 'no line'}")
        ok(not bad, f"every key a kit line writes is a parameter of its template (the renderer drops any other) ({bad})")
        hf, html, _ = page_of(lambda c: mod.zz_kit_test_paper(c, 0.0, 4.0, title="Memo", lines=["Line one"], **{
            re.search(r'"(\w+)":"<1 word>"', next(ln for ln in st["planner"].splitlines() if '"type":"zz_kit_test_paper"' in ln)).group(1):
            "SEALED"}), total=4.5)
        ok("SEALED" in html and "rk-stamp" in html, "... the paper card's stamp still slams on through the key its line writes")
        line = next((ln for ln in st["planner"].splitlines() if f'"type":"{SID_K}_icons"' in ln), "")
        m = re.search(r'"items":(\[.*\])\}\}', line)
        try:
            items = json.loads(m.group(1).replace("{{", "{").replace("}}", "}")) if m else None
        except ValueError:
            items = None
        ok(items and all(isinstance(x, dict) and str(x.get("label") or "").strip() for x in items),
           f"the icon tiles' planner line gives every item the words said for it - never a bare icon name ({m and m.group(1)})")
        its = [{"icon": "car", "label": "getaway ride"}, {"icon": "police", "label": "five stars"}, {"icon": "gamepad", "label": "controller"}]
        shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_icons", "items": its}}, {"id": 2, "start": 5.0}]
        words = words_for(7.0, [("getaway", 1.0), ("police", 1.6), ("five", 2.6), ("stars", 2.9), ("controller", 3.6)])
        project("_rkt_icons", dict(GPLAN, theme=SID_K, style=SID_K), shots, words, 7.0)
        page, log = build("_rkt_icons")
        js = page[page.find("<script>"):]
        pops = sorted(float(x) for x in re.findall(r'\.rk-tile:nth-of-type\(\d+\)",\{opacity:0[^}]*\},\{[^}]*\},([\d.]+)\)', js))
        want = [1.0 - TS.LEAD, 2.6 - TS.LEAD, 3.6 - TS.LEAD]
        ok("its 3 items each on its word" in log and len(pops) == 3 and all(abs(a - b) < 0.06 for a, b in zip(pops, want)),
           f"a real build: icon items written the line's way pop on the words said for them - the icon's own name never times one "
           f"('police' said first, the tile on 'five') (pops {pops}, want {want}; "
           f"{[x.strip()[:120] for x in log.splitlines() if 'icons' in x][:2]})")


# ================================================================================================ 0b / 1d. the followers' own switch
# 2026-11-17 (the owner's "yes, fast-track" on the Glooby re-reap's report): the kit's FOLLOWERS (track_ring, track_bracket,
# track_spot) and PARK open for members first, the rest of the kit (line_chart, gantt, paper_card, neon_figure, icon_tiles) and the
# Designer later - their OWN switch FOLLOW_UNLOCKED (+ a tester's YTA_REAPKIT_FOLLOW_UNLOCK), and every place that asks the lock
# asks it per device
FOLLOW_DEVS = ("track_ring", "track_bracket", "track_spot", "park")
LAYOUT_DEVS = ("line_chart", "gantt", "paper_card", "neon_figure", "icon_tiles")


@contextlib.contextmanager
def followers_only():
    """only the followers + park open in this process for a block (the module's FOLLOW_UNLOCKED, as their unlock set it on
    2026-11-17) - the whole kit locked, every tester's switch read as off"""
    old, old_f, old_sw = RK.UNLOCKED, RK.FOLLOW_UNLOCKED, RK._switch
    RK.UNLOCKED, RK.FOLLOW_UNLOCKED = False, True
    RK._switch = lambda name: False
    try:
        yield
    finally:
        RK.UNLOCKED, RK.FOLLOW_UNLOCKED, RK._switch = old, old_f, old_sw


@contextlib.contextmanager
def as_shipped():
    """(2026-11-17, the followers' unlock) the kit's switches AS SHIPPED for a block: UNLOCKED / FOLLOW_UNLOCKED as studio/reapkit.py
    writes them (read off the file - never set to what a check wants), every tester's switch read as off: every member's PC"""
    src = open(os.path.join(ROOT, "studio", "reapkit.py"), encoding="utf-8").read()
    flag = lambda n: (re.search(rf"^{n} = (True|False)\b", src, re.M) or [None, ""])[1] == "True"   # noqa: E731
    old, old_f, old_sw = RK.UNLOCKED, RK.FOLLOW_UNLOCKED, RK._switch
    RK.UNLOCKED, RK.FOLLOW_UNLOCKED = flag("UNLOCKED"), flag("FOLLOW_UNLOCKED")
    RK._switch = lambda name: False
    try:
        yield
    finally:
        RK.UNLOCKED, RK.FOLLOW_UNLOCKED, RK._switch = old, old_f, old_sw


def s0b_follow_switch():
    src = open(os.path.join(ROOT, "studio", "reapkit.py"), encoding="utf-8").read()
    ok(re.search(r"^FOLLOW_UNLOCKED = True\b", src, re.M) is not None and re.search(r"^FOLLOW_UNLOCKED = False\b", src, re.M) is None
       and re.search(r"^UNLOCKED = True\b", src, re.M) is not None,
       "(2026-11-17, their unlock: the GTA channel's re-reap passed) the shipped studio/reapkit.py opens its followers + park for every "
       "member (FOLLOW_UNLOCKED = True) - and since the kit's release (2026-11-27) the whole kit's UNLOCKED = True too")
    env = {k: v for k, v in os.environ.items() if k not in ("YTA_REAPKIT_UNLOCK", "YTA_REAPKIT_FOLLOW_UNLOCK")}
    dot = os.path.join(TMP, "dot_follow.env")
    open(dot, "w").write("# a test .env\nYTA_SOMETHING=1\n")
    env["YTA_NETPROXY_ENV"] = dot
    probe = ("from studio import reapkit as K; print(K.unlocked(), K.unlocked('track_ring'), K.unlocked('track_bracket'), "
             "K.unlocked('track_spot'), K.unlocked('park'), K.unlocked('line_chart'), K.FOLLOW_UNLOCKED, K.FOLLOW_SWITCH)")

    def probe_in(e, locked=True):
        """a fresh process -> its line; locked: its whole kit locked first (UNLOCKED False - a future lock since 2026-11-27)"""
        p_ = probe.replace("as K; ", "as K; K.UNLOCKED = False; ", 1) if locked else probe
        r = subprocess.run([sys.executable, "-c", p_], cwd=ROOT, env=e, capture_output=True, text=True, timeout=120)
        return r.stdout.strip() or r.stderr.strip()[-160:]
    s_ = probe_in(env, locked=False)
    ok(s_ == "True True True True True True True YTA_REAPKIT_FOLLOW_UNLOCK",
       f"AS SHIPPED (the kit's release, 2026-11-27): a fresh process with no switch anywhere - every member's PC - opens every device, "
       f"the followers + park and every layout device ({s_!r})")
    a = probe_in(env)
    ok(a == "False True True True True False True YTA_REAPKIT_FOLLOW_UNLOCK",
       f"the whole kit locked (UNLOCKED False - a future lock), no switch anywhere (every member's PC from 2026-11-17 to 2026-11-27): "
       f"the followers + park OPEN, the whole kit and every layout device locked ({a!r})")
    b = probe_in(dict(env, YTA_REAPKIT_FOLLOW_UNLOCK="1"))
    ok(b == a, f"the tester's YTA_REAPKIT_FOLLOW_UNLOCK=1 changes nothing now that they ship open - never the whole kit, never a layout "
               f"device ({b!r})")
    open(dot, "w").write("YTA_REAPKIT_FOLLOW_UNLOCK=on\n")
    c = probe_in(env)
    ok(c == b, f"... and as a .env line (read now, like the kit's own switch) ({c!r})")
    open(dot, "w").write("YTA_REAPKIT_FOLLOW_UNLOCK=0\n")
    d = probe_in(dict(env, YTA_REAPKIT_FOLLOW_UNLOCK="1"))
    ok(d == a, f"a .env line 0 locks nothing once they ship open (the tester's switch only opens; a future lock = FOLLOW_UNLOCKED = "
               f"False) ({d!r})")
    open(dot, "w").write("# none\n")
    e = probe_in(dict(env, YTA_REAPKIT_UNLOCK="1"))
    ok(e.startswith("True True True True True True"), f"the whole kit's switch still opens every device, the followers too ({e!r})")
    with followers_only():
        f_ = (RK.unlocked(), RK.unlocked("track_spot"), RK.unlocked("park"), RK.unlocked("gantt"), RK.any_open())
    ok(f_ == (False, True, True, False, True), f"the module flag FOLLOW_UNLOCKED alone opens them (their unlock, 2026-11-17) - "
                                               f"(whole kit, track_spot, park, gantt, any part) = {f_}")
    with unlocked(False):
        g_ = (RK.unlocked("track_ring"), RK.unlocked("park"), RK.any_open())
    ok(g_ == (False, False, False), f"unlocked(False) (the selftest's lock) locks them too ({g_})")
    ok(RK.FOLLOW_SWITCH not in RK.LOCKED_MSG and "FOLLOW" not in RK.LOCKED_MSG.upper(),
       f"LOCKED_MSG (a member's build log) never names the followers' tester's switch either ({RK.LOCKED_MSG!r})")
    npe = globals().get("NP_ENV")
    body = open(npe, "rb").read() if npe and os.path.isfile(npe) else b""
    fake = os.path.join(TMP, "pc_both_on.env")
    open(fake, "w", encoding="utf-8").write("# a tester's .env\nYTA_REAPKIT_UNLOCK=1\nYTA_REAPKIT_FOLLOW_UNLOCK=1\nYTA_SOMETHING_ELSE=7\n")
    pr = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "reaper_kit_selftest.py"), "--probe-lock"], cwd=ROOT,
                        env=dict(env, YTA_NETPROXY_ENV=fake, PYTHONIOENCODING="utf-8"), capture_output=True, encoding="utf-8",
                        errors="replace", timeout=300)
    cp_ = os.path.join(TMP, "pc_both_on_copy.env")             # (2026-11-17: they ship open - the copy itself shows the line dropped)
    pc_env_copy(fake, cp_)
    cb_ = open(cp_, "rb").read()
    ok(b"YTA_REAPKIT_FOLLOW_UNLOCK" not in body and b"YTA_REAPKIT_FOLLOW_UNLOCK" not in cb_ and b"YTA_REAPKIT_UNLOCK" not in cb_
       and b"YTA_SOMETHING_ELSE=7" in cb_ and pr.stdout.strip() == "LOCKED OPEN 7",
       f"this selftest's copy of the PC's .env drops the followers' switch too (a future lock counts on it): a fresh selftest process "
       f"on a PC whose .env opens both starts with the whole kit LOCKED (it locks it at its top - the kit ships open since "
       f"2026-11-27), the followers + park open only as shipped "
       f"({pr.stdout.strip()!r} {pr.stderr[-160:]!r})")


def s1d_followers_only():
    kit_style()
    with unlocked(True):                                       # (a pick of every device, filed while a tester had the whole kit open)
        for dev, what, extra in (("track_ring", "ring", []), ("track_bracket", "brk", []), ("track_spot", "spot", []),
                                 ("park", "info_park", ["--of", f"{SID_K}_info", "--corner", "tl"]), ("line_chart", "line", []),
                                 ("gantt", "gantt", []), ("paper_card", "paper", []), ("neon_figure", "fig", []),
                                 ("icon_tiles", "icons", [])):
            c, o = kit_add(dev, what, *extra)
            ok(c == 0, f"(fixture) kit:{dev} -> {SID_K}_{what} ({o[-120:]!r})")
    fw, lw = ("ring", "brk", "spot", "info_park"), ("line", "gantt", "paper", "fig", "icons")
    with followers_only():                                     # (2026-11-27: only the followers open = a future lock)
        ok(RK.unlocked() is False and all(RK.unlocked(d) for d in FOLLOW_DEVS) and not any(RK.unlocked(d) for d in LAYOUT_DEVS),
           "ONLY THE FOLLOWERS OPEN (every member's PC from 2026-11-17 to 2026-11-27 - a future lock of the whole kit now): track_ring "
           "/ track_bracket / track_spot / park ask open, the whole kit and every layout device locked")
        got = sorted({x["key"] for q in FIND_Q for x in RK.find(q, 9)})
        ok({f"kit:{d}" for d in FOLLOW_DEVS} <= set(got) and not set(got) - {f"kit:{d}" for d in FOLLOW_DEVS},
           f"find (borrow --find's kit rows), for every device's own words: the followers + park, never a layout device ({got})")
        c1, out1 = run("borrow", SID_K, "--find", "ring that follows a face")
        c2, out2 = run("borrow", SID_K, "--find", "line chart that draws itself")
        ok(c1 == 0 and c2 == 0 and "kit:track_ring" in out1 and not any(f"kit:{d}" in out1 + out2 for d in LAYOUT_DEVS),
           f"borrow --find: 'a ring that follows a face' lists kit:track_ring, 'a line chart' no kit row ({out1[-200:]!r} / {out2[-160:]!r})")
        mod = load(SID_K)
        pl = mod.STYLE["planner"].replace(" ", "")
        ok(all(f'"type":"{SID_K}_{w}"' in pl for w in fw) and not any(f'"{SID_K}_{w}"' in pl for w in lw),
           "the planners' lines: the followers' and park's only - no planner ever places a layout device")
        cat = PG._style_catalog(dict(mod.STYLE, id=SID_K, user=True))
        listed = set(re.findall(r"^- ([a-z][a-z0-9_]*)\(", cat, re.M))
        ok({f"{SID_K}_{w}" for w in fw} <= listed and not listed & {f"{SID_K}_{w}" for w in lw},
           f"... the planners' catalog lists the followers + park, never a layout pick ({sorted(listed)})")
        shots = [{"id": 1, "start": 0.0, "_src": "face", "template": {"type": f"{SID_K}_ring", "label": "Lucia"}},
                 {"id": 2, "start": 3.4, "_src": "face", "template": {"type": f"{SID_K}_spot"}},
                 {"id": 3, "start": 6.8, "_src": None, "template": {"type": f"{SID_K}_line", "points": [["2024", 10], ["2025", 30]]}},
                 {"id": 4, "start": 10.2, "template": {"type": f"{SID_K}_info_park", "title": "Vice City", "date": "MAY 26"}},
                 {"id": 5, "start": 13.2, "_src": None, "template": {"type": f"{SID_K}_gantt", "rows": [["Trailer", 2023, 2024]]}},
                 {"id": 6, "start": 16.6}]
        project("_rkt_follow", dict(GPLAN, theme=SID_K, style=SID_K), shots,
                words_for(19.0, [("Lucia", 1.0), ("2025", 7.6), ("Vice", 10.6), ("Trailer", 13.8)]), 19.0, clips={"face": clips()["face"]})
        page, log = build("_rkt_follow")
        drawn = [c for c in ('class="rk-ring"', 'class="rk-spot"', 'class="clip tpl rk-park"') if c in page]
        layout = [c for c in ("rk-line", "rk-bar", "rk-paper", "rk-fig", "rk-tile") if c in page]
        sk = [x.strip()[:120] for x in log.splitlines() if "skipped" in x]
        ok(len(drawn) == 3 and not layout and any(f"{SID_K}_line skipped" in x and "locked" in x for x in sk)
           and any(f"{SID_K}_gantt skipped" in x for x in sk) and not any(f"{SID_K}_ring " in x or f"{SID_K}_spot " in x for x in sk),
           f"a real build: the ring, the spotlight and the park are drawn, the line chart and the Gantt skipped (locked) - never a layout "
           f"device on the page (drawn {drawn}, layout {layout}; {sk[:3]})")
        with contextlib.redirect_stdout(io.StringIO()):
            probs = R.check(U.read(SID_K), need_preview=False)
        lk_ = [p for p in probs if "locked" in p]
        ok(all(any(f"{SID_K}_{w}," in p or f"{SID_K}_{w} " in p for p in lk_) for w in lw)
           and not any(f"{SID_K}_{w}," in p or f"{SID_K}_{w} " in p for p in lk_ for w in fw) and not any(RK.FOLLOW_SWITCH in p for p in probs),
           f"check (and so done): every layout pick said locked, no follower / park pick ({[p[:110] for p in lk_]})")
        c1, o1 = kit_add("track_spot", "spot2")
        c2, o2 = kit_add("gantt", "gantt2")
        c3, o3 = kit_add("nope_device", "x")
        ok(c1 == 0 and c2 != 0 and "no animation 'kit:gantt' on this PC" in o2 and c3 != 0 and "kit:track_ring" in o3
           and not any(f"kit:{d}" in o3 for d in LAYOUT_DEVS),
           f"borrow kit:<device>: a follower is filed, a layout device gets a locked kit's old answer, an unknown one lists only the open "
           f"devices ({o1[-80:]!r} / {o2[-100:]!r} / {o3[-160:]!r})")
        code, out = run("borrow", SID_K, "--list")
        rows_ = {w: next((ln for ln in out.splitlines() if f"{SID_K}_{w} " in ln), "") for w in fw + lw}
        ok(code == 0 and all(rows_.values()) and all("LOCKED" in rows_[w] for w in lw) and not any("LOCKED" in rows_[w] for w in fw),
           f"--list: every pick with its own state - each layout pick LOCKED on this PC, the followers + park not ({out[-420:]!r})")
        code, out = run("borrow", SID_K, "--drop", f"{SID_K}_gantt")
        ok(code == 0 and f"{SID_K}_gantt = " not in theme_txt(), f"--drop of a locked layout pick still works (never lock the way out) "
                                                                 f"({out[-120:]!r})")
    calls = {"track_ring": lambda c: RK.track_ring(c, 0.0, 2.0, os.path.join(TMP, "nope.mp4")),
             "track_bracket": lambda c: RK.track_bracket(c, 0.0, 2.0, os.path.join(TMP, "nope.mp4")),
             "track_spot": lambda c: RK.track_spot(c, 0.0, 2.0, os.path.join(TMP, "nope.mp4")),
             "line_chart": lambda c: RK.line_chart(c, 0.0, 2.0, [["a", 1], ["b", 2]]),
             "gantt": lambda c: RK.gantt(c, 0.0, 2.0, [["a", 2020, 2021]]),
             "paper_card": lambda c: RK.paper_card(c, 0.0, 2.0, "Memo"),
             "neon_figure": lambda c: RK.neon_figure(c, 0.0, 2.0),
             "icon_tiles": lambda c: RK.icon_tiles(c, 0.0, 2.0, ["car"]),
             "park_js": lambda c: RK.park_js(c, "#x", [0, 0, 400, 200], 1.0),
             "look": lambda c: RK.look(SID_G)}
    res = {}
    with followers_only():
        for n_, call in calls.items():
            c = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    call(c)
                res[n_] = "drew" if (c.els or c.js) else "returned"
            except ValueError as e:
                res[n_] = "locked" if "locked" in str(e).lower() else "its own error"
            except Exception as e:                             # noqa: BLE001
                res[n_] = type(e).__name__
    want = dict({d: "its own error" for d in FOLLOW_DEVS[:3]}, park_js="drew", look="returned", **{d: "locked" for d in LAYOUT_DEVS})
    ok(res == want, f"the kit called directly, only the followers open: the followers (on a missing file: its own error, never "
                    f"'locked'), park_js and look are open, every layout device is locked ({res})")
    d = os.path.join(U.DIR, SID_D)
    shutil.rmtree(d, ignore_errors=True)
    th = THEME_KIT.replace("zz_kit_test", SID_D)
    make_style(SID_D, th[:th.index("\n\ndef demo(hf):")] + DIRECT_ADD + th[th.index("\n\ndef demo(hf):"):])
    txt = open(os.path.join(d, "theme.py"), encoding="utf-8").read()
    park_only = txt.replace('_RK.line_chart(ctx, t0, dur, [["2024", 10], ["2025", 30]], title=title)', "pass")
    with followers_only():
        h1, h2 = RK.check_theme(SID_D, txt), RK.check_theme(SID_D, park_only)
    with unlocked(False):
        h3 = RK.check_theme(SID_D, park_only)
    ok(park_only != txt and h1 and "line_chart" in h1[0] and "locked" in h1[0] and not h2 and h3,
       f"check_theme per device: a theme.py of its own that calls the kit's line_chart is said (only the followers open), one that "
       f"calls park_js alone is not - and with every switch off it is, as before ({[x[:130] for x in h1]} / {h2} / {len(h3)})")
    # 2026-11-27 (THE KIT'S RELEASE - the owner's "switch everything on"): AS SHIPPED - the flags as studio/reapkit.py writes them, no
    # tester's switch - every device is open: find, borrow kit:, the planners' lines, a real page, check, --list and check_theme
    with as_shipped():
        sh_ = (RK.unlocked(), [d_ for d_ in FOLLOW_DEVS + LAYOUT_DEVS if not RK.unlocked(d_)])
        got_ = sorted({x["key"] for q in FIND_Q for x in RK.find(q, 9)})
        c5, o5 = kit_add("gantt", "gantt")
        pl_ = load(SID_K).STYLE["planner"].replace(" ", "")
        page_, log_ = build("_rkt_follow")
        with contextlib.redirect_stdout(io.StringIO()):
            probs_ = R.check(U.read(SID_K), need_preview=False)
        code_, out_ = run("borrow", SID_K, "--list")
        h4 = RK.check_theme(SID_D, txt)
    lay_ = [c_ for c_ in ("rk-line", "rk-bar") if c_ not in page_]
    sk_ = [x.strip()[:120] for x in log_.splitlines() if "skipped" in x and (f"{SID_K}_line" in x or f"{SID_K}_gantt" in x)]
    ok(sh_ == (True, []) and {f"kit:{d_}" for d_ in FOLLOW_DEVS + LAYOUT_DEVS} <= set(got_) and c5 == 0
       and all(f'"type":"{SID_K}_{w}"' in pl_ for w in fw + lw) and not lay_ and not sk_
       and not any("kit is locked" in p for p in probs_) and code_ == 0 and "the kit is open on this PC" in out_
       and "LOCKED" not in out_ and not h4,
       f"AS SHIPPED (the kit's release, 2026-11-27 - every member's PC): every device open - find lists the layout devices too, "
       f"borrow kit:gantt is filed, the planners get every pick's line, a real build draws the line chart and the Gantt, check, "
       f"--list and check_theme say nothing locked ({sh_}; {got_}; {o5[-80:]!r}; missing {lay_}; {sk_[:2]}; "
       f"{[p[:100] for p in probs_ if 'kit is locked' in p][:2]}; {h4[:1]})")


# ================================================================================================ 2b. a person in DIM game footage
# 2026-11-17 (the Glooby re-reap, kit bug 1): the slider 1 preview stopped twice on "track_spot: the person / the man is not found in
# the shot's picture" - a man walking away from the camera through a dim game room, plainly there: his back (no face), cut at the
# thighs by the frame's bottom, the room's mean brightness 12 %. The people detector never sees a figure the frame cuts. Synthetic
# stand-ins here (a figure drawn seen from behind); the real frame only where the builder keeps one (RKT_DIM_ROOM - a frame of a
# channel's video is never committed)
def draw_back(img, cx, top, hh, shirt=(222, 222, 216), skin=(150, 110, 90), hair=(40, 30, 25), pants=(70, 80, 70)):
    """a figure seen from BEHIND (no face): the back of a head, a neck, a t-shirt, arms, legs - hh = its whole height (px): more than
    the frame's, which cuts it at the thighs (the slider 1 room clip's man walking away)"""
    d = ImageDraw.Draw(img)
    u, sh = hh / 8.0, 1.05 * hh / 8.0
    d.ellipse([cx - 0.55 * u, top, cx + 0.55 * u, top + 1.05 * u], fill=hair)
    d.rectangle([cx - 0.28 * u, top + 0.9 * u, cx + 0.28 * u, top + 1.35 * u], fill=skin)
    d.polygon([(cx - sh, top + 1.4 * u), (cx + sh, top + 1.4 * u), (cx + 0.85 * u, top + 4.1 * u), (cx - 0.85 * u, top + 4.1 * u)],
              fill=shirt)
    for s in (-1, 1):
        d.polygon([(cx + s * sh, top + 1.4 * u), (cx + s * (sh + 0.45 * u), top + 2.3 * u), (cx + s * (sh + 0.1 * u), top + 2.55 * u),
                   (cx + s * (sh - 0.25 * u), top + 1.9 * u)], fill=shirt)
        d.line([(cx + s * (sh + 0.27 * u), top + 2.4 * u), (cx + s * (sh + 0.42 * u), top + 3.6 * u),
                (cx + s * (sh + 0.35 * u), top + 4.3 * u)], fill=skin, width=int(0.32 * u))
        d.polygon([(cx + s * 0.05 * u, top + 4.0 * u), (cx + s * 0.85 * u, top + 4.0 * u), (cx + s * 0.7 * u, top + 8.0 * u),
                   (cx + s * 0.15 * u, top + 8.0 * u)], fill=pants)
    return img


def dim_room(x=0.42, top=0.33, hh=1.15, gain=0.38, gamma=1.6, w=640, h=360, figure=True, face=None):
    """a dim room (blocks, a floor) and a figure seen from behind at x (its middle), the top of its head at `top`, hh frame heights
    tall (cut at the thighs), darkened: gain x picture ** gamma (0.38 / 1.6: a mean brightness of ~9 %). 2026-11-17 review:
    figure=False = the room alone; face = (x, y, size px) a drawn face in the room too, as dim"""
    fr = _room(w, h)
    fr[int(h * 0.62):] = (96, 92, 84)
    im = Image.fromarray(fr)
    if figure:
        im = draw_back(im, x * w, top * h, hh * h)
    if face:
        draw_face(im, face[0] * w, face[1] * h, face[2])
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    return ((np.asarray(im) / 255.0) ** gamma * gain * 255.0).clip(0, 255).astype(np.uint8)


@contextlib.contextmanager
def stand_in():
    """(2026-11-17, the false person - section 2d) the man sections 2b / 2c / 3c / 3d draw (draw_back) is a FLAT stand-in for the
    people detector's figure from behind - the lift, the padding, the hold, the label are what they check. The person segmenter that
    confirms every figure since (subjtrack _person / PERSON_MIN) sees no person in so flat a drawing, as it sees none in the VICE
    sign's letter, so while they run that check takes each figure the detector finds. Section 2d checks the check itself (letters
    refused, a drawn WHOLE person kept); the real clips where the builder keeps them (RKT_DIM_ROOM, RKT_DIM_ROOM3, RKT_DIM_SHOOT,
    RKT_VICE) run the whole path, never under this"""
    real = getattr(ST, "_person", None)                      # (the code before the fix has no person check: nothing stands aside)
    if real is not None:
        ST._person = lambda img, box: 1.0
    try:
        yield
    finally:
        if real is not None:
            ST._person = real


def s2b_dim_person():
    with stand_in():                                           # (2026-11-17, the false person: the flat stand-in man - stand_in())
        _s2b_drawn()
    _s2b_real()


def _s2b_drawn():
    D = os.path.join(TMP, "trk")
    os.makedirs(D, exist_ok=True)
    cut = make_clip(os.path.join(D, "dim_cut.mp4"), lambda t: dim_room(x=0.40 + 0.02 * t), 2.5)
    tr = ST.track(cut, 0.0, 2.5, "person")
    s = at_t(tr, 1.0)
    ok(tr["found"] and s and abs(s[1] - 0.42) < 0.06 and abs((s[2] - s[4] / 2) - 0.33) < 0.07 and tr["lost"] is None,
       f"a person seen from BEHIND (no face) in a dim room, cut at the thighs by the frame's bottom - the slider 1 room clip: FOUND and "
       f"followed, the box from the head down ({tr.get('engine')}, {tr.get('why')!r}, box {s and [round(v, 3) for v in s]})")
    tm = ST.track(cut, 0.0, 2.5, "man", at=[38, 55])
    sm = at_t(tm, 1.0)
    ok(tm["found"] and sm and abs(sm[1] - 0.42) < 0.06, f"... 'the man' at the reap's hint [38, 55] too ({tm.get('why')!r})")
    dark = make_clip(os.path.join(D, "dim_dark.mp4"), lambda t: dim_room(gain=0.08, gamma=2.4), 2.0)
    tr2 = ST.track(dark, 0.0, 2.0, "person")
    old_dim, tr3 = getattr(ST, "DIM", None), {"found": None}
    if old_dim is not None:
        ST.DIM = 0.0                                           # (the lift off: the frames as they are)
        try:
            tr3 = ST.track(dark, 0.0, 2.0, "person", cache=False)
        finally:
            ST.DIM = old_dim
    ok(tr2["found"] and tr2.get("lifted") is True and tr3["found"] is False,
       f"a VERY dim one (a mean brightness of ~1 %): found in its picture brightened first (one gamma for the whole clip) - with that "
       f"lift off, the same clip is not found ({tr2.get('why')!r}, lifted {tr2.get('lifted')}; lift off: {tr3.get('found')})")
    no = ST.track(clips()["static"], 0.0, 3.0, "person", cache=False)
    ok(not no["found"] and "face" in str(no.get("why")) and "figure" in str(no.get("why")) and no.get("looked"),
       f"nobody there: not found, and it says what it looked for ({no.get('why')!r} / {no.get('looked')!r})")


def _s2b_real():
    real = os.environ.get("RKT_DIM_ROOM") or ""
    if not os.path.isfile(real):
        print("  skip  the slider 1 room clip itself: RKT_DIM_ROOM=<a frame of it, or the clip> (on the builder PC - never committed)")
        return
    rt = ST.track(real, 0.0, 2.3, "person", cache=False)
    rh = ST.track(real, 0.0, 2.3, "man", at=[38, 55], cache=False)
    ss = rt.get("samples") or [[0, 9, 9, 0, 0]]
    ok(rt["found"] and rh["found"] and all(0.33 <= x[1] <= 0.47 and 0.28 <= x[2] - x[4] / 2 <= 0.44 for x in ss) and rt["lost"] is None,
       f"THE SLIDER 1 ROOM CLIP ({os.path.basename(real)}): the man walking away is found and followed, the box on him from his head "
       f"down ({rt.get('engine')}, {rt.get('why')!r}, {[[round(v, 3) for v in x] for x in ss[::6]]})")


# ================================================================================================ 2c. a person the track HOLDS
# 2026-11-17 (the review of the fast-track, findings 3 + 5). Slider 3's dim room clip, brightened: YuNet saw ONE face in ONE sample (the
# man in the red cap at the frame's right edge, 0.4 s) and that face pre-empted the people detector - the spotlight lit him for 0.5 s
# and went, nothing in the build log, while the detector found the man walking away (the man the fast-track fixed on slider 1).
# Slider 1's dim shooting clip: the detector's 540 px retry kept a window 0.21 of the frame high on a plain corridor wall beside the
# man, and the follower tracked the wall all shot. A person is one its track HOLDS (subjtrack HOLD_S), its figure never under the
# detector's own smallest window (subjtrack MIN_FIG). The real clips where the builder keeps them: RKT_DIM_ROOM3 = slider 3's room
# clip, RKT_DIM_SHOOT = slider 1's shooting clip (a channel's video is never committed)
def s2c_person_held():
    with stand_in():                                           # (2026-11-17, the false person: the flat stand-in man - stand_in())
        _s2c_drawn()
    _s2c_real()


def _s2c_drawn():
    D = os.path.join(TMP, "trk")
    os.makedirs(D, exist_ok=True)
    cam = lambda f, d: {"file": f, "kind": "video", "at": 0.0, "need": d, "origin": [0.5, 0.35], "segs": []}   # noqa: E731
    blink = lambda t: (0.82, 0.42, 56) if abs(t - 0.4) < 0.021 else None                                     # noqa: E731
    bl = make_clip(os.path.join(D, "dim_blink.mp4"), lambda t: dim_room(x=0.40 + 0.02 * t, face=blink(t)), 2.5)
    tr = ST.track(bl, 0.0, 2.5, "person")
    s = at_t(tr, 1.0)
    ok(tr["found"] and str(tr.get("engine")).startswith("hog") and s and abs(s[1] - 0.42) < 0.06 and tr["lost"] is None,
       f"a dim room - the man walking away, and a face YuNet sees in ONE sample (0.4 s, as dim): the person is the man, followed all "
       f"shot - a face seen for a moment never pre-empts the people detector ({tr.get('engine')}, lost {tr.get('lost')}, box at 1 s "
       f"{s and [round(v, 3) for v in s]})")
    real_h, nf = ST._hog, None
    ST._hog = lambda img, at=None: None                      # (the people detector finds nobody here: that face alone)
    try:
        to = ST.track(bl, 0.0, 2.5, "person", cache=False)
        with followers_only():
            try:                                             # (2.4 s: its own cache key - this one is measured without the detector)
                RK.track_spot(M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP)), 0.0, 2.4, bl, subject="person", cam=cam(bl, 2.4))
            except ValueError as e:
                nf = e
    finally:
        ST._hog = real_h
    ok(not to["found"] and "face" in str(to.get("why")) and "figure" in str(to.get("why")),
       f"... that face with no figure the detector finds: NOT found - never a light on it for half a second that goes without a "
       f"word ({to.get('found')}, {to.get('engine')}, {to.get('why')!r})")
    ok(nf is not None and "looked for" in str(getattr(nf, "plain", "")),
       f"... so its spotlight is left out with ONE plain build-log line, the shot keeps its footage ({getattr(nf, 'plain', None) or nf!r})")
    gone = make_clip(os.path.join(D, "dim_gone.mp4"), lambda t: dim_room(x=0.42, figure=t < 0.25), 2.0)
    tg = ST.track(gone, 0.0, 2.0, "person")
    ng = None
    with followers_only():
        try:
            RK.track_ring(M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP)), 0.0, 2.0, gone, subject="person", label="JASON",
                          cam=cam(gone, 2.0))
        except ValueError as e:
            ng = e
    ok(not tg["found"] and "lost" in str(tg.get("why")) and "too soon" in str(getattr(ng, "plain", "")),
       f"a figure the track loses 0.3 s after it finds it: NOT found - a person it cannot hold is none to mark - and the build log says "
       f"so in one plain line ({tg.get('found')}, lost {tg.get('lost')}, {tg.get('why')!r}; {getattr(ng, 'plain', None) or ng!r})")
    import cv2
    real_hog, got = cv2.HOGDescriptor, {}
    for what, short, y0, fh in (("a window 0.21 of the frame high at the 540 px retry only (the corridor wall)", 540, 0.33, 0.21),
                                ("a sliver the frame's bottom cuts to 0.22 (a minimap)", 360, 0.78, 0.36),
                                ("a figure 0.6 of the frame high", 540, 0.35, 0.6)):

        class _Hog:                                              # (the detector's answer, made up: ONE window, at that pass only)
            def setSVMDetector(self, d):
                pass

            def detectMultiScale(self, g, **k):
                hp = int(round(g.shape[0] / 1.6))               # (the picture's own height: _hog pads a tenth above, a half below)
                if hp != short:
                    return (), ()
                wh = fh * hp / 0.76                             # (its window: the figure is the window's 12 % - 88 %)
                return [[int(0.85 * g.shape[1]), int(round(0.1 * hp + y0 * hp - 0.12 * wh)), int(wh / 2), int(wh)]], [[0.9]]
        cv2.HOGDescriptor = lambda *a, _h=_Hog: _h()
        try:
            got[what] = ST._hog(np.zeros((1080, 1920, 3), np.uint8), None)
        finally:
            cv2.HOGDescriptor = real_hog
    v_ = list(got.values())
    ok(v_[0] is None and v_[1] is None and v_[2] is not None,
       f"the people detector's smallest windows are no person - one under its own 360 px window's figure (the 540 px retry's, a sliver "
       f"the frame cuts) is none, a figure is one ({ {k: v and [round(float(x), 3) for x in v] for k, v in got.items()} })")


def _s2c_real():
    r3 = os.environ.get("RKT_DIM_ROOM3") or ""
    if os.path.isfile(r3):
        t3 = ST.track(r3, 0.0, 2.3, "person", cache=False)
        ss = t3.get("samples") or [[0, 9, 9, 0, 0]]
        ok(t3["found"] and t3["lost"] is None and all(0.33 <= x[1] <= 0.47 for x in ss),
           f"THE SLIDER 3 ROOM CLIP ({os.path.basename(r3)}): the man walking away is the person, followed all shot - never the face in "
           f"the red cap seen for a moment ({t3.get('engine')}, lost {t3.get('lost')}, {[[round(v, 3) for v in x] for x in ss[::6]]})")
    else:
        print("  skip  the slider 3 room clip itself: RKT_DIM_ROOM3=<the clip> (on the builder PC - never committed)")
    sh = os.environ.get("RKT_DIM_SHOOT") or ""
    if os.path.isfile(sh):
        t5 = ST.track(sh, 0.0, 1.9, "person", cache=False)
        ss = t5.get("samples") or []
        ok(not t5["found"] or (ss and ss[0][4] >= 0.25 and not 0.83 <= ss[0][1] <= 0.92),
           f"THE SLIDER 1 SHOOTING CLIP ({os.path.basename(sh)}): the person is never the corridor wall the 540 px retry took (0.21 of "
           f"the frame high at x 0.87) - a figure, or not found ({t5.get('found')}, {t5.get('engine')}, {t5.get('why')!r}, "
           f"{[[round(v, 3) for v in x] for x in ss[:1]]})")
    else:
        print("  skip  the slider 1 shooting clip itself: RKT_DIM_SHOOT=<the clip> (on the builder PC - never committed)")


# ================================================================================================ 2d. a sign's letter is no person
# 2026-11-17 (the round-2 audit, its NEW bug): the reaper's "nobody" test lit a clip with NOBODY in it - the VICE sign at sunset - and
# dimmed the frame round the sign's tall I. The people detector had taken the letter on its two posts (a "body on two legs") for a
# figure: ONE weak window (0.34) at 0.4 s, x 0.38, 0.18 x 0.86 of the frame (its track cache 0e87a4e9: "hog+klt"), and the build log
# said nothing. A figure the detector finds is a person only when the repo's own person segmenter sees one in its window (subjtrack
# _person / PERSON_MIN). Synthetic letters here - the detector fires on each, as on the sign; the real clip where the builder keeps
# it: RKT_VICE=<the clip> (a channel's video is never committed)
def sign_pic(sky="night", letter="bright", grain=0.0, wires=False, top=0.25, bot=0.70, bw=0.10, x=0.38, zoom=1.0, w=640, h=360):
    """a tall letter I on two posts - a sign, no person: sky "night" (dark) / "sunset" (the VICE sign's warm sky), letter "bright" /
    "dark" (the sign's silhouette), grain = film grain (its std, levels), wires = power lines across the sky, zoom = a camera push-in
    (1.0: none) -> RGB uint8 (h, w, 3)"""
    rnd = np.random.default_rng(7)
    c0, c1 = ((30, 38, 56), (46, 58, 80)) if sky == "night" else ((150, 70, 60), (250, 170, 110))
    a = np.zeros((h, w, 3), np.float32)
    for k in range(3):
        a[:, :, k] = c0[k] + (c1[k] - c0[k]) * np.linspace(0.0, 1.0, h)[:, None]
    if grain:
        a = a + rnd.normal(0.0, grain, (h, w, 1))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if wires:
        for k in range(7):
            y_ = (0.2 + 0.07 * k) * h
            d.line([(0, y_), (w, y_ + float(rnd.uniform(-20, 20)))], fill=(60, 30, 30), width=2)
    fg = (235, 235, 225) if letter == "bright" else (58, 26, 28)
    x0, x1 = (x - bw / 2) * w, (x + bw / 2) * w
    d.rectangle([x0, top * h, x1, bot * h], fill=fg)
    for px in (x0 + 0.15 * (x1 - x0), x1 - 0.15 * (x1 - x0)):
        d.rectangle([px - 0.012 * w, bot * h, px + 0.012 * w, 0.93 * h], fill=fg)
    d.rectangle([0, 0.93 * h, w, h], fill=tuple(int(c * 0.5) for c in fg))
    im = im.filter(ImageFilter.GaussianBlur(1.0))
    if zoom != 1.0:
        W2, H2 = int(round(w * zoom)), int(round(h * zoom))
        im = im.resize((W2, H2), Image.BICUBIC).crop(((W2 - w) // 2, (H2 - h) // 2, (W2 - w) // 2 + w, (H2 - h) // 2 + h))
    return np.asarray(im)


def draw_person(img, cx, top, hh, skin=(196, 142, 110), hair=(48, 34, 26), shirt=(205, 205, 200), pants=(52, 66, 96)):
    """a WHOLE person seen from behind, drawn (no real person): the back of a head with its ears, a neck, round shoulders, a t-shirt,
    arms with hands, jeans, shoes - hh = its height (px). Unlike draw_back's flat stand-in, the person segmenter sees a person in it"""
    u = hh / 8.0
    d = ImageDraw.Draw(img)
    for s in (-1, 1):
        d.polygon([(cx + s * 0.08 * u, top + 3.9 * u), (cx + s * 0.95 * u, top + 3.9 * u), (cx + s * 0.75 * u, top + 7.6 * u),
                   (cx + s * 0.2 * u, top + 7.6 * u)], fill=pants)
        d.ellipse([cx + s * 0.47 * u - 0.38 * u, top + 7.45 * u, cx + s * 0.47 * u + 0.38 * u, top + 8.0 * u], fill=(30, 30, 32))
    d.polygon([(cx - 1.2 * u, top + 1.65 * u), (cx + 1.2 * u, top + 1.65 * u), (cx + 1.0 * u, top + 4.1 * u), (cx - 1.0 * u, top + 4.1 * u)],
              fill=shirt)
    for s in (-1, 1):
        d.ellipse([cx + s * 1.0 * u - 0.42 * u, top + 1.55 * u, cx + s * 1.0 * u + 0.42 * u, top + 2.35 * u], fill=shirt)
        d.line([(cx + s * 1.25 * u, top + 2.0 * u), (cx + s * 1.42 * u, top + 2.9 * u)], fill=shirt, width=int(0.5 * u))
        d.line([(cx + s * 1.42 * u, top + 2.9 * u), (cx + s * 1.5 * u, top + 3.9 * u), (cx + s * 1.45 * u, top + 4.4 * u)], fill=skin,
               width=int(0.34 * u))
        d.ellipse([cx + s * 1.45 * u - 0.2 * u, top + 4.3 * u, cx + s * 1.45 * u + 0.2 * u, top + 4.75 * u], fill=skin)
    d.rectangle([cx - 0.3 * u, top + 0.95 * u, cx + 0.3 * u, top + 1.7 * u], fill=skin)
    d.ellipse([cx - 0.5 * u, top + 0.05 * u, cx + 0.5 * u, top + 1.25 * u], fill=skin)
    for s in (-1, 1):
        d.ellipse([cx + s * 0.5 * u - 0.1 * u, top + 0.55 * u, cx + s * 0.5 * u + 0.1 * u, top + 0.85 * u], fill=skin)
    d.chord([cx - 0.53 * u, top, cx + 0.53 * u, top + 1.1 * u], 180, 360, fill=hair)
    d.ellipse([cx - 0.5 * u, top + 0.02 * u, cx + 0.5 * u, top + 1.05 * u], fill=hair)
    return img


def person_room(x=0.42, top=0.2, hh=0.62, gain=1.0, gamma=1.0, w=640, h=360, others=()):
    """the room (blocks, a floor) and a drawn WHOLE person (draw_person) at x, the top of the head at `top`, hh frame heights tall;
    gain / gamma = dim as dim_room; others = more drawn people [(x, top, hh)] (2026-11-18, section 2e: the man beside another)"""
    fr = _room(w, h)
    fr[int(h * 0.62):] = (96, 92, 84)
    im = Image.fromarray(fr)
    for ox, ot, oh in others:
        draw_person(im, ox * w, ot * h, oh * h)
    im = draw_person(im, x * w, top * h, hh * h).filter(ImageFilter.GaussianBlur(1.2))
    return ((np.asarray(im) / 255.0) ** gamma * gain * 255.0).clip(0, 255).astype(np.uint8)


def s2d_sign_letter():
    D = os.path.join(TMP, "trk")
    os.makedirs(D, exist_ok=True)
    cam = lambda f, d: {"file": f, "kind": "video", "at": 0.0, "need": d, "origin": [0.5, 0.35], "segs": []}   # noqa: E731
    seen = lambda img, b: (round(ST._person(img, b), 3) if getattr(ST, "_person", None) and b is not None else "-")   # noqa: E731
    signs = [("a BRIGHT letter on a plain night sky", dict(sky="night", letter="bright")),
             ("a bright letter on a grainy sunset sky", dict(sky="sunset", letter="bright", grain=6.0)),
             ("a bright letter behind power lines across a sunset sky", dict(sky="sunset", letter="bright", wires=True, top=0.14)),
             ("the VICE sign's look: a DARK letter against a sunset sky", dict(sky="sunset", letter="dark", top=0.14))]
    for k, (what, kw) in enumerate(signs):
        img = sign_pic(**kw)
        lit = ST._lift([(0.0, img)])[0][0][1]
        with stand_in():                                     # (the detector alone: does it fire on the letter, as on the sign?)
            pre = ST._hog(lit, None)
        pic = os.path.join(D, f"sign_{k}.png")
        Image.fromarray(img).save(pic)
        clip = make_clip(os.path.join(D, f"sign_{k}.mp4"), lambda t, i=img: i, 2.0)
        tp, tc = ST.track(pic, 0.0, 2.0, "person"), ST.track(clip, 0.0, 2.0, "person")
        ok(pre is not None and abs(pre[0] - 0.38) < 0.05
           and all(not r["found"] and r["samples"] == [] and r["lost"] is None and "no person" in str(r.get("why")) for r in (tp, tc)),
           f"{what}: the people detector fires on the letter (its figure {pre and [round(float(v), 3) for v in pre]}, the person check "
           f"aside; that check sees {seen(lit, pre)}) - NO person: its picture and a clip of it are not found ({tp['found']} / "
           f"{tc['found']}, {tc.get('engine')}, {tc.get('why')!r})")
    vice = lambda t: sign_pic(sky="sunset", letter="dark", top=0.14, zoom=1.0 + 0.03 * t)   # noqa: E731
    push = make_clip(os.path.join(D, "sign_push.mp4"), vice, 2.0)
    fr, _sz, _st = ST._frames(push, 0.0, 0.4, 10)
    with stand_in():
        fired = [round(t, 1) for t, im in ST._lift(fr)[0] if ST._hog(im, None) is not None]
    tv = ST.track(push, 0.0, 2.0, "person")
    nf = None
    with followers_only():
        try:
            hf, html, _ctx = page_of(lambda c: RK.track_spot(c, 0.0, 2.0, push, subject="person", cam=cam(push, 2.0)), total=2.5)
        except ValueError as e:
            nf, html = e, ""
    plain = str(getattr(nf, "plain", ""))
    ok(fired and not tv["found"] and tv["lost"] is None and "found no person" in plain and "looked for a face, then a whole figure" in plain
       and 'class="rk-spot"' not in html,
       f"the VICE sign's look under a slow camera push-in (the detector fires on the letter at {fired} s, the check aside): no person - "
       f"its spotlight is left out with today's ONE plain build-log line, nothing drawn ({tv['found']}, {tv.get('why')!r}; "
       f"{plain or nf!r})")
    man = person_room()
    mpic = os.path.join(D, "person_whole.png")
    Image.fromarray(man).save(mpic)
    walk = make_clip(os.path.join(D, "person_whole_dim.mp4"), lambda t: person_room(x=0.40 + 0.02 * t, gain=0.38, gamma=1.6), 2.0)
    tm_, tw = ST.track(mpic, 0.0, 2.0, "person"), ST.track(walk, 0.0, 2.0, "person")
    sm_, sw = at_t(tm_, 1.0), at_t(tw, 1.0)
    with followers_only():
        _hf, html2, _c2 = page_of(lambda c: RK.track_spot(c, 0.0, 2.0, walk, subject="person", cam=cam(walk, 2.0)), total=2.5)
    mbox = ST._hog(ST._lift([(0.0, man)])[0][0][1], None)
    ok(tm_["found"] and tw["found"] and str(tw.get("engine")).startswith("hog") and sm_ and abs(sm_[1] - 0.42) < 0.05 and sw
       and abs(sw[1] - 0.42) < 0.05 and tw["lost"] is None and 'class="rk-spot"' in html2,
       f"... and a drawn WHOLE person (a picture, and walking in a dim room) is still found and followed, his spotlight drawn - the "
       f"check sees a person in him ({seen(ST._lift([(0.0, man)])[0][0][1], mbox)}; {tw.get('engine')}, box at 1 s "
       f"{sw and [round(v, 3) for v in sw]})")
    real = os.environ.get("RKT_VICE") or ""
    if not os.path.isfile(real):
        print("  skip  the VICE sign's clip itself: RKT_VICE=<the clip> (on the builder PC - never committed)")
        return
    rv = ST.track(real, 0.0, 1.9, "person", cache=False)
    ok(not rv["found"] and rv["samples"] == [] and rv["lost"] is None and "no person" in str(rv.get("why")),
       f"THE VICE SIGN'S CLIP ({os.path.basename(real)}): nobody in it - NOT found, never a light on its tall I ({rv['found']}, "
       f"{rv.get('engine')}, {rv.get('why')!r})")


# ================================================================================================ 2e. one crop's misread is no verdict
# 2026-11-18 (the independent verify of the false-person fix 8a79257 FAILED): in the real render glooby_rr_1's spotlight no longer
# found the man walking away through the dim room - it lit the man in the red cap at the frame's right edge, lost him after 1.3 s, and
# the build log said nothing. The person check (subjtrack _person) read the man at 0.276, under PERSON_MIN, in the clip the BUILD
# tracks (its own copy: projects/_reapprev_glooby_rr_1/pool/c2_mm0_c_room.mp4 from 0.72 s - the demo clip encoded twice more), 0.49
# in the demo's own clip: the person segmenter, made for selfies, now and then reads NOBODY in one crop of a real person (that man
# anywhere from 0.0 to 0.85 as the crop moves or grows by a few per cent). A figure is read in seven crops a few per cent apart
# (subjtrack PERSON_CROPS) and the median read counts - one misread never decides; a sign's letter reads nobody in every crop. Drawn
# people here; the build's own copies where the builder keeps them: RKT_DIM_ROOM_BUILD, RKT_DIM_ROOM3_BUILD, RKT_VICE_BUILD (a
# channel's video is never committed)
ONE_CROP = ((1.15, 0.0, 0.0),)                                 # (the ONE crop 8a79257 read: subjtrack PERSON_CROPS' first)


@contextlib.contextmanager
def person_crops(crops):
    """subjtrack's person check on these crops only (PERSON_CROPS: (side in figure heights, shift right, shift down)): ONE_CROP = the
    crop 8a79257 read alone (the code before this fix reads that crop whatever is set here)"""
    old = getattr(ST, "PERSON_CROPS", None)
    ST.PERSON_CROPS = tuple(crops)
    try:
        yield
    finally:
        if old is None:
            delattr(ST, "PERSON_CROPS")
        else:
            ST.PERSON_CROPS = old


def s2e_person_steady():
    D = os.path.join(TMP, "trk")
    os.makedirs(D, exist_ok=True)
    rd = lambda v: None if v is None else round(float(v), 3)   # noqa: E731

    def figure(img, at=None):                                  # (the detector's figure, the person check aside)
        with stand_in():
            return ST._hog(img, at)
    man = person_room(x=0.44, top=0.28, hh=1.0, gain=0.38, gamma=1.6)   # (walking away, cut at the thighs, a mean of ~9 %)
    pic = os.path.join(D, "steady_man.png")
    Image.fromarray(man).save(pic)
    lit = ST._lift([(0.0, man)])[0][0][1]
    fig = figure(lit)
    with person_crops(ONE_CROP):
        one = rd(ST._person(lit, fig)) if fig else None
    every = rd(ST._person(lit, fig)) if fig else None
    tm = ST.track(pic, 0.0, 2.0, "person", cache=False)
    s = at_t(tm, 0.0)
    ok(fig is not None and tm["found"] and str(tm.get("engine")).startswith("hog") and s and abs(s[1] - 0.44) < 0.05
       and abs((s[2] - s[4] / 2) - 0.28) < 0.06,
       f"a drawn WHOLE man walking away in a dim room, cut at the thighs by the frame's bottom (the room clip's look) - the person "
       f"segmenter misreads him in ONE crop ({one}; the check: {every}): FOUND, the box on him from his head down ({tm['found']}, "
       f"{tm.get('engine')}, {tm.get('why')!r}, box {s and [rd(v) for v in s]})")
    two = person_room(x=0.44, top=0.28, hh=1.0, gain=0.38, gamma=1.6, others=[(0.78, 0.2, 0.62)])
    pic2 = os.path.join(D, "steady_two.png")
    Image.fromarray(two).save(pic2)
    th, tn = ST.track(pic2, 0.0, 2.0, "man", at=[44, 55], cache=False), ST.track(pic2, 0.0, 2.0, "person", cache=False)
    sh, sn = at_t(th, 0.0), at_t(tn, 0.0)
    ok(th["found"] and sh and abs(sh[1] - 0.44) < 0.05 and tn["found"] and sn and abs(sn[1] - 0.44) < 0.05,
       f"... beside another person (whole, at the right): with the reap's hint [44, 55] on the man HE is the subject - never the other "
       f"one (the build's room clip: the man in the red cap was lit instead); with no hint the biggest figure, him too (hint: "
       f"{sh and [rd(v) for v in sh]}; none: {sn and [rd(v) for v in sn]})")
    boxes = [(dx, k) for dx in (-0.02, -0.01, 0.0, 0.01, 0.02) for k in (0.97, 1.0, 1.03)]
    reads = lambda img, b: [ST._person(img, (b[0] + dx, b[1], b[2] * k, b[3] * k)) for dx, k in boxes]   # noqa: E731
    rm = reads(lit, fig) if fig else []
    lets = []
    for kw in (dict(sky="night", letter="bright"), dict(sky="sunset", letter="dark", top=0.14)):
        li = ST._lift([(0.0, sign_pic(**kw))])[0][0][1]
        lb = figure(li)
        lets.append(reads(li, lb) if lb else [9.0])
    ok(rm and min(rm) >= ST.PERSON_MIN and all(max(v) < ST.PERSON_MIN for v in lets),
       f"the check's verdict does not move with the detector's box ({len(boxes)} boxes: its centre +-1 / 2 % of the frame, its size "
       f"+-3 %): the drawn man is a person in every one (least {rd(min(rm)) if rm else None}), a sign's letter (bright on a night sky, "
       f"the VICE sign's look) in none (most {[rd(max(v)) for v in lets]})")
    real = os.environ.get("RKT_DIM_ROOM_BUILD") or ""
    if os.path.isfile(real):
        rb = ST.track(real, 0.72, 2.35, "person", at=[38, 55], cache=False)
        ss = rb.get("samples") or [[0, 9, 9, 0, 0]]
        ok(rb["found"] and rb["lost"] is None and all(0.33 <= x[1] <= 0.47 and 0.28 <= x[2] - x[4] / 2 <= 0.44 for x in ss),
           f"THE BUILD'S OWN COPY OF THE SLIDER 1 ROOM CLIP ({os.path.basename(real)} from 0.72 s, the hint [38, 55] - as hf_build "
           f"tracks it): the man walking away, held all shot - never the man in the red cap ({rb.get('engine')}, lost "
           f"{rb.get('lost')}, {[[rd(v) for v in x] for x in ss[::6]]})")
    else:
        print("  skip  the build's own copy of the slider 1 room clip: RKT_DIM_ROOM_BUILD=<projects/_reapprev_<id>/pool/c2_mm0_c_room.mp4> "
              "(on the builder PC - never committed)")
    r3 = os.environ.get("RKT_DIM_ROOM3_BUILD") or ""
    if os.path.isfile(r3):
        rb3 = ST.track(r3, 0.72, 3.15, "person", cache=False)
        ss = rb3.get("samples") or [[0, 9, 9, 0, 0]]
        ok(rb3["found"] and rb3["lost"] is None and all(0.33 <= x[1] <= 0.47 and 0.28 <= x[2] - x[4] / 2 <= 0.44 for x in ss),
           f"THE BUILD'S OWN COPY OF THE SLIDER 3 ROOM CLIP ({os.path.basename(r3)} from 0.72 s): the man walking away, held all shot "
           f"({rb3.get('engine')}, lost {rb3.get('lost')}, {[[rd(v) for v in x] for x in ss[::8]]})")
    else:
        print("  skip  the build's own copy of the slider 3 room clip: RKT_DIM_ROOM3_BUILD=<its pool clip> (on the builder PC - never "
              "committed)")
    rv = os.environ.get("RKT_VICE_BUILD") or ""
    if os.path.isfile(rv):
        vn, vh = ST.track(rv, 0.72, 2.05, "person", cache=False), ST.track(rv, 0.72, 2.05, "person", at=[38, 40], cache=False)
        ok(not vn["found"] and not vh["found"] and vn["samples"] == [] and vh["samples"] == [],
           f"THE BUILD'S OWN COPY OF THE VICE SIGN'S CLIP ({os.path.basename(rv)} from 0.72 s): nobody - also with a hint on its I "
           f"({vn.get('why')!r} / {vh.get('why')!r})")
    else:
        print("  skip  the build's own copy of the VICE sign's clip: RKT_VICE_BUILD=<its pool clip> (on the builder PC - never "
              "committed)")


# ================================================================================================ 3b. the followers' look
def s3b_follower_looks():
    """2026-11-17 (the Glooby re-reap, kit bugs 2-5 + 13 / report section 5 fixes 2, 3, 4, 11): the followers drew the kit's own look
    - one thick pink ring + a pink pill beside it, an oval reticle stretched to the face box, a grey box flashing over the face, a
    spotlight on the chest with a pink rim - and slider 3's reaper patched the kit's CSS classes to get closer (breaks with any kit
    change). Their look is now settings the reap measures on the reference and files with --set; the bracket's flash is shaped like
    its mark, a person's light is on the head, and each ends on a hard stop"""
    C = clips()
    cam = lambda f, d=3.0: {"file": f, "kind": "video", "at": 0.0, "need": d, "origin": [0.5, 0.35], "segs": []}   # noqa: E731
    kit_style()
    with unlocked(True):
        c1, o1 = kit_add("track_ring", "ring_w", "--set", "color=white", "--set", "ring=double", "--set", "label_at=under",
                         "--set", "label_bg=dark", "--set", "label_ink=white")
        c2, o2 = kit_add("track_bracket", "target", "--set", "kind=target", "--set", "color=#FF4FA3", "--set", "ring_color=lilac",
                         "--set", "label_at=right", "--set", "label_bg=cream", "--set", "label_ink=dark", "--set", "flash=false")
        c3, o3 = kit_add("track_spot", "spot_g", "--set", "outside=grey", "--set", "lit=true", "--set", "rim=false")
        bad = {s: kit_add("track_ring", "r_bad", "--set", s) for s in ("color=blurple", "ring=triple", "label_at=inside", "flash=maybe")}
    ok(c1 == c2 == c3 == 0, f"the followers' look is template parameters the reap files with --set: a thin double WHITE ring with a "
                            f"dark label under it; a target (a thin round lilac ring + a pink X) with a cream label on its right, no "
                            f"flash; a spotlight that greys the frame out round a lit disc, no rim ({(o1 + o2 + o3)[-240:]!r})")
    ok(all(c != 0 and s.split("=")[0] in o and "--set" in o for s, (c, o) in bad.items()) and f"{SID_K}_r_bad" not in theme_txt(),
       f"... a value the kit does not draw is refused when it is filed, with the values it takes "
       f"({ {s: o.strip()[-110:] for s, (c, o) in bad.items()} })")
    ok(all(k in o1 for k in ("color", "ring", "label_at", "label_bg", "label_ink", "flash", "lilac", "--set", "reference"))
       and all(k in o3 for k in ("aim", "rim", "lit", "outside")) and "kind" in o2,
       "... the borrow text names every look setting of its device, its values, and that the reap measures it on the reference")
    with followers_only():
        mod = load(SID_K)
        ln = next((x for x in mod.STYLE["planner"].splitlines() if f'"type":"{SID_K}_ring_w"' in x), "")
        ok('color "white"' in ln and 'ring "double"' in ln, f"... the planner line carries them as the style's own defaults ({ln[-150:]!r})")
        fr, fb, fs = (getattr(mod, f"{SID_K}_{w}") for w in ("ring_w", "target", "spot_g"))
        hf, html, ctx = page_of(lambda c: fr(c, 0.0, 3.0, src=C["face"], label="LUCIA", cam=cam(C["face"])), total=3.5)
        el = _el(html, (ids_with(html, "rk-ring") or ["none"])[0])
        rings = re.findall(r"border-radius:50%;border:(\d+)px solid (#[0-9A-Fa-f]{6})", el)
        lab = el[el.find('class="rk-lab-at"'):] if 'class="rk-lab-at"' in el else ""
        ok(len([r for r in rings if r[1].upper() == "#FFFFFF" and int(r[0]) <= 3]) >= 2 and not any(r[1].upper() == PINK for r in rings)
           and "top:calc(100% + " in lab and "background:" + NIGHT in lab.upper().replace("BACKGROUND:", "background:")
           and "color:#FFFFFF" in lab.upper().replace("COLOR:", "color:"),
           f"track_ring: a THIN DOUBLE ring in white (never the style's pink), its label UNDER it in the style's dark with white letters "
           f"(rings {rings}; label {lab[:160]!r})")
        hf, html, ctx = page_of(lambda c: fb(c, 0.0, 3.0, src=C["face"], subject="face", label="HIT ZONE: HEAD", cam=cam(C["face"])),
                                total=3.5)
        bid = (ids_with(html, "rk-brk") or ["none"])[0]
        el, js = _el(html, bid), "\n".join(ctx.js)
        boxes = [w[3] if w[0] == "set" else w[2] for w in tweens(js, bid) if "width" in (w[3] if w[0] == "set" else w[2])]
        ok(boxes and all(abs(b["width"] - b["height"]) < 0.6 for b in boxes) and "#C9A0FF" in el.upper() and "#FF4FA3" in el.upper()
           and "rotate(45deg)" in el and "rotate(-45deg)" in el and "rk-flash" not in el and ".rk-flash" not in js
           and "left:calc(100% + " in el and "#F6DEBA" in el.upper(),
           f"track_bracket kind=target on a face: a ROUND mark (never an oval stretched to the face box: {len(boxes)} keyframes "
           f"w = h), a thin lilac ring + a pink X of 4 ticks, the label a cream pill on its right, no flash")
        hf, html, ctx = page_of(lambda c: RK.track_bracket(c, 0.0, 3.0, C["face"], subject="face", label="NO MATCH", kind="reticle",
                                                           cam=cam(C["face"])), total=3.5)
        bid = (ids_with(html, "rk-brk") or ["none"])[0]
        boxes = [w[3] if w[0] == "set" else w[2] for w in tweens("\n".join(ctx.js), bid) if "width" in (w[3] if w[0] == "set" else w[2])]
        ok(boxes and all(abs(b["width"] - b["height"]) < 0.6 for b in boxes),
           f"... the reticle is round by itself (no setting needed) ({[(round(b['width']), round(b['height'])) for b in boxes[:2]]})")
        hf, html, ctx = page_of(lambda c: RK.track_bracket(c, 0.0, 3.0, C["face"], subject="face", label="NO MATCH", cam=cam(C["face"])),
                                total=3.5)
        el = _el(html, (ids_with(html, "rk-brk") or ["none"])[0])
        fl = el[el.find('class="rk-flash"'):] if 'class="rk-flash"' in el else ""
        ok(fl and "rk-brk-f" in fl and not re.search(r'class="rk-flash"[^>]*background', el) and ".rk-flash" in "\n".join(ctx.js),
           "track_bracket's entrance flash (on by default) is shaped like its mark - a bright copy of its corners - never a grey box over "
           "the face (kit bug 2)")
        small = os.path.join(TMP, "trk", "small_face.mp4")    # (a whole person in frame: the face small, high, the body under it)
        if not os.path.isfile(small):
            make_clip(small, face_frame([0.5], (0.22,), 44), 3.0)
        tr = ST.track(small, 0.0, 3.0, "face")
        f0 = at_t(tr, 0.0) or [0, 0.5, 0.22, 0.07, 0.14]
        FX, FY = RK.to_screen(cam(small), f0[1], f0[2], 0.0, tr.get("size"))
        fh = f0[4] * 1080.0
        rky = {}
        for aim in ("head", "body"):
            kw = {} if aim == "head" else {"aim": "body"}
            hf, html, ctx = page_of(lambda c: fs(c, 0.0, 3.0, src=small, subject="person", cam=cam(small), **kw), total=3.5)
            sp = (ids_with(html, "rk-spot") or ["none"])[0]
            m = re.search(r'tl\.set\("#' + re.escape(sp) + r'",\{"--rkx":([\d.]+),"--rky":([\d.]+),"--rkr":([\d.]+)\}', "\n".join(ctx.js))
            rky[aim] = float(m.group(2)) if m else -1e9
            if aim == "head":
                el_s = _el(html, sp)
                rim_el = _el(html, (ids_with(html, "rk-rim") or ["none"])[0])
        ok(abs(rky["head"] - FY) < 0.5 * fh and rky["body"] - FY > 0.8 * fh,
           f"track_spot on a PERSON: the light on the HEAD by default (its centre {rky['head']:.0f} px, the face {FY:.0f} px, a face "
           f"{fh:.0f} px tall) - aim=\"body\" puts it on the upper body as before ({rky['body']:.0f} px) (kit bug 4)")
        ok("grayscale(1)" in el_s and 'class="rk-light"' in rim_el and "border:2px solid" not in rim_el,
           "... outside=\"grey\" greys the frame out, lit=true lights the disc, rim=false draws no rim (the channel's look, no CSS patch)")
        hf, html, ctx = page_of(lambda c: RK.track_spot(c, 0.0, 3.0, C["face"], subject="face", cam=cam(C["face"])), total=3.5)
        rim_d = _el(html, (ids_with(html, "rk-rim") or ["none"])[0])
        ok("border:2px solid" in rim_d and "grayscale" not in html and 'class="rk-light"' not in html and "rk-burst" in rim_d,
           "... its defaults draw as before: a thin rim, the dim in the style's dark, the picture itself in the disc, the opening burst")
        nof = {}
        for dev, cls in (("track_ring", "rk-pulse"), ("track_bracket", "rk-flash"), ("track_spot", "rk-burst")):
            hf, html, ctx = page_of(lambda c: getattr(RK, dev)(c, 0.0, 3.0, C["face"], subject="face", label="X", flash=False,
                                                               cam=cam(C["face"])), total=3.5)
            nof[dev] = cls not in html and cls not in "\n".join(ctx.js)
        ok(all(nof.values()), f"flash=false: no entrance flash on any follower (the pulse, the mark's flash, the opening burst) ({nof})")
        hf, html, ctx = page_of(lambda c: [RK.track_ring(c, 1.0, 3.0, C["face"], subject="face", label="A", cam=cam(C["face"])),
                                           RK.track_bracket(c, 1.0, 3.0, C["face"], subject="face", label="B", cam=cam(C["face"])),
                                           RK.track_spot(c, 1.0, 3.0, C["face"], subject="face", cam=cam(C["face"])),
                                           c.clip('<div style="position:absolute;left:0;top:0;width:10px;height:10px"></div>', 4.0, 0.5, 9)],
                                total=4.5)
        js = "\n".join(ctx.js)
        ids = [i for cl in ("rk-ring", "rk-brk", "rk-spot", "rk-rim") for i in ids_with(html, cl)]
        miss = []
        for i in ids:
            kills = [float(t) for t in re.findall(r'tl\.set\("#' + re.escape(i) + r'",\{opacity:0\},([\d.]+)\)', js)]
            for d_, a_ in re.findall(r'tl\.to\("#' + re.escape(i) + r'",\{opacity:0,duration:([\d.]+)[^}]*\},([\d.]+)\)', js):
                if abs(float(a_) + float(d_) - 4.0) <= 0.05 + 1e-6 and not any(abs(k - 4.0) <= 0.05 for k in kills):
                    miss.append(i)
        ok(len(ids) == 4 and not miss, f"each follower ends on a HARD STOP at its element's end: a tl.set opacity 0 at 4.0 s after its exit "
                                       f"fade (kit bug 13) ({ids}; missing on {miss})")
        lint = os.path.join(ROOT, "node_modules", "hyperframes", "dist", "cli.js")
        if not os.path.isfile(lint):
            print("  skip  the renderer's own lint (node_modules/hyperframes) is not on this PC")
        else:
            r = subprocess.run(["node", lint, "lint", hf, "--json"], capture_output=True, encoding="utf-8", errors="replace", timeout=300)
            try:
                found = [f_ for f_ in json.loads(r.stdout).get("findings") or [] if f_.get("code") == "gsap_exit_missing_hard_kill"]
            except ValueError:
                found = [f"no JSON: {(r.stdout + r.stderr)[-200:]!r}"]
            ok(not found, f"... and the renderer's own lint finds no exit without its hard kill on them "
                          f"({[f_.get('selector') if isinstance(f_, dict) else f_ for f_ in found]})")


# ================================================================================================ 3c. nobody found: said, never silent
def s3c_not_found_log():
    """2026-11-17 (the Glooby re-reap, kit bug 1 / report section 5 fix 5): a follower that finds nobody in a REAL video is left out
    - say so in the build log, one plain line: which shot, what it looked for (a member's video otherwise just lost the device)"""
    kit_style()
    with unlocked(True):
        kit_add("track_ring", "ring")
        kit_add("track_spot", "spot")
    with followers_only(), stand_in():                         # (2026-11-17, the false person: the flat stand-in man - stand_in())
        load(SID_K)
        shots = [{"id": 1, "start": 0.0, "_src": "static", "template": {"type": f"{SID_K}_ring", "label": "Lucia"}},
                 {"id": 2, "start": 3.0, "_src": "dim", "template": {"type": f"{SID_K}_spot", "subject": "man"}},
                 {"id": 3, "start": 5.5}]
        dimc = make_clip(os.path.join(TMP, "trk", "dim_shot.mp4"), lambda t: dim_room(x=0.40 + 0.02 * t), 3.0)
        project("_rkt_nobody", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(8.0, [("Lucia", 0.6)]), 8.0,
                clips={"static": clips()["static"], "dim": dimc})
        page, log = build("_rkt_nobody")
    said = [x.strip() for x in log.splitlines() if f"shot 1: {SID_K}_ring" in x]
    ok(len(said) == 1 and "found no face" in said[0] and "looked for" in said[0] and "shot_1.mp4" in said[0] and "WARNING" not in said[0]
       and "Error" not in said[0] and 'class="rk-ring"' not in page,
       f"a ring whose shot shows no face: one PLAIN build-log line - the shot, what it looked for, in which clip - and the shot keeps "
       f"its footage ({said})")
    ok('class="rk-spot"' in page and not any(f"shot 2: {SID_K}_spot" in x and "skipped" in x for x in log.splitlines()),
       f"... the man walking away in a dim room (shot 2) is found: his spotlight is drawn "
       f"({[x.strip()[:120] for x in log.splitlines() if 'shot 2' in x][:2]})")


# ================================================================================================ 3d. a label never leaves the frame
def _lab_rects(html, js, mid, g):
    """a follower's label on the page at every keyframe box of its mark -> (its place, [its rect [l, t, r, b] per box]): its size and
    its offset from the mark as headless Chrome lays the page out (the mark at its first box), carried through each box the way its
    CSS place moves it (under / above: centred on a ring, left-aligned on a bracket; beside it: with that edge, at half its height)"""
    el = _el(html, mid)
    place = ("under" if "top:calc(100% + " in el else "above" if "bottom:calc(100% + " in el else
             "right" if "left:calc(100% + " in el else "left" if "right:calc(100% + " in el else None)
    mk, lb = g["mark"][0]["box"], g["lab"][0]["box"]
    w0, h0 = mk[2] - mk[0], mk[3] - mk[1]
    dx0, dy0, lw, lh = lb[0] - mk[0], lb[1] - mk[1], lb[2] - lb[0], lb[3] - lb[1]
    centred = 'class="rk-lab-at"' in el
    out = []
    for _k, _at, frm, to in tweens(js, mid):
        for b in (frm, to):
            if "width" not in b:
                continue
            x, y, w, h = b["x"], b["y"], b["width"], b["height"]
            if place in ("under", "above"):
                dx, dy = dx0 + ((w - w0) / 2.0 if centred else 0.0), dy0 + (h - h0 if place == "under" else 0.0)
            else:
                dx, dy = dx0 + (w - w0 if place == "right" else 0.0), dy0 + (h - h0) / 2.0
            out.append([x + dx, y + dy, x + dx + lw, y + dy + lh])
    return place, out


def s3d_label_in_frame():
    """2026-11-17 (the review of the fast-track, finding 4): the followers' explicit label places (under / above / right / left) never
    looked at the frame - the re-reap's own look (a dark pill UNDER a person's ring, a cream pill RIGHT of a target) put the name under
    the 1080 px frame and the target's label off its right edge. A place the label would leave the frame at takes the opposite one
    (then the other two); one that fits stays as filed. Measured in the studio's headless Chrome (the label's real size + its offset
    from its mark), carried through every keyframe box of the mark"""
    exe, _pup = chrome()
    if not exe:
        print("  skip  no headless Chrome / puppeteer-core here (the studio's own) - the followers' labels are not measured")
        return
    C = clips()
    cut = os.path.join(TMP, "trk", "dim_cut.mp4")
    if not os.path.isfile(cut):
        make_clip(cut, lambda t: dim_room(x=0.40 + 0.02 * t), 2.5)
    cam = lambda f, d: {"file": f, "kind": "video", "at": 0.0, "need": d, "origin": [0.5, 0.35], "segs": []}   # noqa: E731
    rl = dict(color="white", ring="double", label_bg="dark", label_ink="white")
    tl_ = dict(kind="target", color="#FF4FA3", ring_color="lilac", label_bg="cream", label_ink="dark")
    cases = [   # (what, the call, the mark's class, the label's class, the place filed, it fits there: kept as filed)
        ("a person's ring, its name UNDER it - the ring reaches the frame's bottom",
         lambda c: RK.track_ring(c, 0.0, 2.5, cut, subject="person", label="JASON", cam=cam(cut, 2.5), label_at="under", **rl),
         "rk-ring", "rk-lab", "under", False),
        ("a target on the face at the right, its label RIGHT of it",
         lambda c: RK.track_bracket(c, 0.0, 2.0, C["two"], subject="face", at="right", label="HIT ZONE: HEAD", cam=cam(C["two"], 2.0),
                                    label_at="right", **tl_), "rk-brk", "rk-blab", "right", False),
        ("a face ring in the middle, its name under it",
         lambda c: RK.track_ring(c, 0.0, 3.0, C["face"], label="LUCIA", cam=cam(C["face"], 3.0), label_at="under", **rl),
         "rk-ring", "rk-lab", "under", True),
        ("the target on the face at the left, its label right of it",
         lambda c: RK.track_bracket(c, 0.0, 2.0, C["two"], subject="face", at="left", label="HIT ZONE: HEAD", cam=cam(C["two"], 2.0),
                                    label_at="right", **tl_), "rk-brk", "rk-blab", "right", True)]
    kit_style()
    pages = []
    with followers_only(), stand_in():                         # (2026-11-17, the false person: the flat stand-in man - stand_in())
        load(SID_K)
        for _w, call, mcls, _lc, _p, _k in cases:
            hf, html, ctx = page_of(call, total=3.5)
            pages.append((hf, html, "\n".join(ctx.js), (ids_with(html, mcls) or ["none"])[0]))
    got = measure([(os.path.join(hf, "index.html"), {"mark": f"#{mid}", "lab": f"#{mid} .{c[3]}"})
                   for (hf, _h, _j, mid), c in zip(pages, cases)])
    rows, bad = [], []
    for (what, _c, _mc, _lc, filed, keep), (hf, html, js, mid), g in zip(cases, pages, got):
        if not g.get("mark") or not g.get("lab"):
            bad.append(f"{what}: no mark / label laid out")
            continue
        place, rects = _lab_rects(html, js, mid, g)
        out = max([max(-r[0], -r[1], r[2] - 1920.0, r[3] - 1080.0) for r in rects] or [99.0])
        rows.append(f"{what}: {filed} -> {place}, {len(rects)} boxes, {max(out, 0.0):.0f} px out at worst")
        if not rects or out > 1.0 or (keep and place != filed):
            bad.append(rows[-1])
    ok(not bad, f"a follower's label never leaves the 1920 x 1080 frame at any keyframe of its mark: a place it would leave it at takes "
                f"the opposite one, one that fits stays as filed - laid out by headless Chrome ({rows}; bad {bad})")


# ================================================================================================ 3e. a grey spotlight's way out
def s3e_spot_grey_exit():
    """2026-11-17 (the review of the fast-track, finding 6): track_spot outside="grey" greys the frame with a backdrop grayscale on its
    dim layer - and its way out faded the dim layer's PARENT: an element under opacity 1 is the backdrop root of what it holds, so the
    colour came back in ONE frame as the fade began, the frame still dimmed (a subject lost mid-shot too: the same way out). It fades
    the dim layer itself now, as its entrance does - played by GSAP, seeked like the renderer (in order and each frame cold): while the
    dim shows nothing above it is under opacity 1, and it is gone at its end"""
    C = clips()
    cam = lambda f, d: {"file": f, "kind": "video", "at": 0.0, "need": d, "origin": [0.5, 0.35], "segs": []}   # noqa: E731
    kit_style()
    bad, seen = [], []
    with followers_only():
        load(SID_K)
        for what, clip, t0, dur in (("a subject never lost", C["face"], 1.0, 3.0), ("a subject lost mid-shot", C["leave"], 0.0, 4.0)):
            hf, html, ctx = page_of(lambda c: RK.track_spot(c, t0, dur, clip, subject="face", outside="grey", lit=True, rim=False,
                                                            cam=cam(clip, dur)), total=t0 + dur + 0.5)
            sp = (ids_with(html, "rk-spot") or ["none"])[0]
            ts = frames(t0 + 0.7, t0 + dur - 0.01)
            g = gsap_play("\n".join(ctx.js), html, [(f"#{sp}", "opacity"), (f"#{sp} .rk-dim", "opacity")], ts)
            for mode in ("seq", "cold"):
                vals = [(1.0 if a is None else a, 1.0 if b is None else b) for a, b in g[mode]]
                cut = [f"{t:.2f} s: the dim at {b:.2f} under a parent at {a:.2f}" for t, (a, b) in zip(ts, vals) if a * b > 0.02 and a < 0.999]
                if cut:
                    bad.append(f"{what} ({mode}): {cut[:2]}")
                if vals[-1][0] * vals[-1][1] > 0.02:
                    bad.append(f"{what} ({mode}): still on at its end {vals[-1]}")
            seen.append(f"{what}: grey {'backdrop-filter:grayscale(1)' in _el(html, sp)}, dim {[round(a * b, 2) for a, b in vals[::8]]}")
    ok(not bad and all("grey True" in s for s in seen),
       f"track_spot outside=\"grey\": its way out fades the dim layer that greys the frame ITSELF - never its parent (the grey would go "
       f"in one frame, the frame still dimmed) - and it is gone at its end ({seen}; {bad})")


# ================================================================================================ 3f-3i + 8h. round 2 (2026-11-17)
# The audit of the fast-track's re-reap (round 1 FAILED it - kitfast/audit.md): the followers' hard stop sat 0.05 s after their cut
# (the renderer's lint flagged the spotlight), a grey spotlight greyed its own disc, its opening flash could not be seen, and the
# preview stopped on a locked kit pick in demo(). The frames are the studio's own headless Chrome's, as the renderer takes them.
FRAMES_JS = r'''
const fs = require("fs");
const [, , PUP, EXE, PROFILE] = process.argv;
const spec = JSON.parse(fs.readFileSync(0, "utf8"));
const done = (o, code) => { process.stdout.write(JSON.stringify(o)); process.exit(code); };
setTimeout(() => done({error: "the frames took over 240 s"}, 1), 240000).unref();
(async () => {
  const puppeteer = require(PUP);
  const browser = await puppeteer.launch({executablePath: EXE, headless: true, pipe: true, userDataDir: PROFILE,
    args: ["--no-first-run", "--no-default-browser-check", "--disable-gpu", "--disable-extensions", "--allow-file-access-from-files",
           "--host-resolver-rules=MAP * ~NOTFOUND"]});
  const out = [];
  try {
    const page = await browser.newPage();
    await page.setRequestInterception(true);
    page.on("request", q => (/^(file|data|about):/.test(q.url()) ? q.continue() : q.abort()));
    await page.setViewport({width: 1920, height: 1080});
    for (const p of spec) {
      await page.goto(p.url, {waitUntil: "load"});
      await page.evaluate(() => document.fonts.ready);
      const shots = [];
      for (const [i, t] of p.times.entries()) {
        await page.evaluate(t => {
          for (const el of document.querySelectorAll(".clip")) {        // (a clip shows from its data-start for its data-duration)
            const a = parseFloat(el.dataset.start || "0"), d = parseFloat(el.dataset.duration || "0");
            el.style.visibility = (t >= a - 1e-6 && t < a + d - 1e-6) ? "" : "hidden";
          }
          const tl = window.__timelines.main;                            // (seeked as the renderer seeks a frame)
          tl.pause(); tl.totalTime(t + 0.001, true); tl.totalTime(t, false);
        }, t);
        await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
        const f = `${p.out}_${i}.png`;
        await page.screenshot({path: f, type: "png"});
        shots.push(f);
      }
      out.push(shots);
    }
  } finally { await browser.close(); }
  done(out, 0);
})().catch(e => done({error: String((e && e.stack) || e)}, 1));
'''


def frames_at(page, times):
    """the page FRAMED by the studio's own headless Chrome at each time (its GSAP from this PC - studio/vendor.py; each clip shown
    from its data-start for its data-duration; the timeline seeked like the renderer: t + 1 ms, then t) -> [RGB array (1080, 1920, 3)]"""
    exe, pup = chrome()
    js = os.path.join(TMP, "frames.js")
    open(js, "w", encoding="utf-8").write(FRAMES_JS)
    from studio import vendor
    vendor.localize(os.path.dirname(page))
    out = tempfile.mkdtemp(prefix="fr_", dir=TMP)
    spec = [{"url": "file:///" + os.path.abspath(page).replace("\\", "/"), "times": list(times), "out": os.path.join(out, "f")}]
    r = subprocess.run(["node", js, pup, exe, os.path.join(TMP, "chrome_profile")], input=json.dumps(spec), capture_output=True,
                       encoding="utf-8", errors="replace", timeout=300)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        got = {"error": (r.stdout + r.stderr)[-400:]}
    if isinstance(got, dict):
        raise RuntimeError(f"headless Chrome: {got.get('error')}")
    return [np.asarray(Image.open(f).convert("RGB")) for f in got[0]]


def _box(a, x, y, s=24):
    """the mean RGB of a frame's (2s x 2s) box round (x, y)"""
    x, y = int(round(x)), int(round(y))
    return a[max(0, y - s):y + s, max(0, x - s):x + s].reshape(-1, 3).astype(float).mean(0)


def _chroma(c):
    return float(max(c) - min(c))


def colour_pic():
    """a saturated hue wheel (1920 x 1080): every part of it in colour, so what a grey layer takes away shows"""
    p = os.path.join(TMP, "colour.png")
    if not os.path.isfile(p):
        x, y = np.linspace(0, 1, 1920)[None, :, None], np.linspace(0, 1, 1080)[:, None, None]
        rgb = 0.5 + 0.5 * np.cos(2 * np.pi * ((x * 3 + y * 0.5) % 1.0 - np.arange(3)[None, None, :] / 3.0))
        Image.fromarray((40 + 150 * rgb * np.ones((1080, 1920, 3))).astype(np.uint8)).save(p)
    return p


def spot_frames(times, **kw):
    """track_spot over the colourful still from 1.0 s for 3.05 s (its cut at 4.0 s: hf_build's rest of the shot + 0.05 s), its
    subject a thing at the frame's [50 %, 45 %] -> (its frames at `times`, (the disc's centre x, y and radius) on the page)"""
    pic = colour_pic()
    cam = {"file": pic, "kind": "image", "at": 0.0, "need": 3.4, "origin": [0.5, 0.35], "segs": []}
    hf, html, ctx = page_of(lambda c: [c.bg(pic, 0.0, 6.0, move="none"),
                                       RK.track_spot(c, 1.0, 3.05, pic, subject="thing", at=[50, 45], cam=cam, **kw)], total=6.0)
    m = re.search(r'tl\.set\("#rks\d+",\{"--rkx":([\d.]+),"--rky":([\d.]+),"--rkr":([\d.]+)\}', "\n".join(ctx.js))
    disc = tuple(float(v) for v in m.groups()) if m else (960.0, 486.0, 238.0)
    return frames_at(os.path.join(hf, "index.html"), times), disc


def _exits(js, pre="#rk"):
    """every tween on a selector starting with `pre` that ENDS hidden (opacity 0) -> [(selector, its end)]"""
    out = []
    for m in re.finditer(r'tl\.(to|fromTo)\("(' + re.escape(pre) + r'[^"]*)",(\{[^{}]*\})(?:,(\{[^{}]*\}))?,(-?[\d.]+)\)', js):
        end = _obj(m.group(4) if m.group(1) == "fromTo" else m.group(3))
        if end.get("opacity") == 0 and "duration" in end:
            out.append((m.group(2), round(float(m.group(5)) + float(end["duration"]), 3)))
    return out


def _kills(js, sel):
    return [float(t) for t in re.findall(r'tl\.set\("' + re.escape(sel) + r'",\{opacity:0\},([\d.]+)\)', js)]


def _lint_kills(hf):
    """the renderer's own lint on a page -> its gsap_exit_missing_hard_kill findings' selectors (None: no lint on this PC)"""
    lint = os.path.join(ROOT, "node_modules", "hyperframes", "dist", "cli.js")
    if not os.path.isfile(lint):
        return None
    r = subprocess.run(["node", lint, "lint", hf, "--json"], capture_output=True, encoding="utf-8", errors="replace", timeout=300)
    try:
        return [f_.get("selector") for f_ in json.loads(r.stdout).get("findings") or [] if f_.get("code") == "gsap_exit_missing_hard_kill"]
    except ValueError:
        return [f"no JSON: {(r.stdout + r.stderr)[-200:]!r}"]


def _inside(html, wid):
    """(2026-11-17 round 2 review) the ids of the elements inside <div id="wid" ...> - the template a park clip wraps"""
    m = re.search(r'<div id="' + re.escape(wid) + r'"[^>]*>', html)
    if not m:
        return []
    depth, end = 1, len(html)
    for t in re.finditer(r"<(/?)div\b[^>]*>", html[m.end():]):
        depth += -1 if t.group(1) else 1
        if not depth:
            end = m.end() + t.start()
            break
    return re.findall(r'\bid="([\w-]+)"', html[m.end():end])


def _own_exits(js, ids):
    """the exits (selector, end) on those elements: their own selector or one inside it ("#m8", "#m8 .zzk-info")"""
    return [(s, e) for i in ids for s, e in _exits(js, f"#{i}") if s == f"#{i}" or s.startswith(f"#{i} ")]


def s3f_hard_stop_at_cut():
    """2026-11-17 round 2 (kit bug 13, left): rr3_preview3.log - the renderer's lint flagged the spotlight's two layers
    (gsap_exit_missing_hard_kill at its 53.30 s cut). hf_build calls a template with the rest of its shot + 0.05 s; the kit put each
    follower's hard stop at its ELEMENT's end, 53.35 s - 0.05 s after the cut its exit fades out on (the target's too: it passed only
    because nothing started at its cut). Every follower and park is hard-killed AT its cut, where its way out ends - built as hf_build
    calls them (the rr_3 reel's own times, the next shot's clip at the cut) and the renderer's own lint run on the page.
    2026-11-17 round 2 review: the template a park wraps leaves with its OWN exit (motion.exit_fade on its own clip, inside the park
    clip) and the lint matches a kill to that exact selector - the park clip's never counted, and this check dropped the lint's finding
    on it (#m<N>, not #rk* / the park's id). The whole page is linted now, and the held park's real build too"""
    C = clips()
    t0, cut = 50.25, 53.30
    dur = round(cut - t0 + 0.05, 3)
    cam = {"file": C["face"], "kind": "video", "at": 0.0, "need": dur, "origin": [0.5, 0.35], "segs": []}
    kit_style()
    with unlocked(True):
        c, o = kit_add("park", "info_park", "--of", f"{SID_K}_info", "--corner", "bl", "--box", "80,830,520,140")
    ok(c == 0, f"(fixture) a park around the style's own info card ({o[-120:]!r})")
    with followers_only():
        mod = load(SID_K)
        fpk = getattr(mod, f"{SID_K}_info_park")
        hf, html, ctx = page_of(lambda c: [RK.track_ring(c, t0, dur, C["face"], subject="face", label="A", cam=cam),
                                           RK.track_bracket(c, t0, dur, C["face"], subject="face", label="B", kind="target", cam=cam),
                                           RK.track_spot(c, t0, dur, C["face"], subject="face", outside="grey", cam=cam),
                                           fpk(c, t0, dur, title="Vice City", date="MAY 26"),
                                           c.clip('<div style="position:absolute;left:0;top:0;width:10px;height:10px"></div>', cut, 1.0, 9)],
                                total=cut + 1.2)
    js = "\n".join(ctx.js)
    ex = _exits(js)
    late = [f"{s} ends {e:.3f}, killed at {_kills(js, s)}" for s, e in ex if not any(abs(k - e) <= 0.0005 for k in _kills(js, s))]
    at_cut = [s for s, e in ex if abs(e - cut) <= 0.0005]
    ok(ex and not late and {s.split()[0][:4] for s in at_cut} >= {"#rkr", "#rkb", "#rks", "#rkm"} and all(e <= cut + 0.0005 for s, e in ex),
       f"each follower's way out (ring, target, the spotlight's dim + its mark, every flash) ends on a HARD STOP exactly where it ends - "
       f"AT its cut ({cut:.2f} s), never 0.05 s after it at its element's end (hf_build's tail) (ends at the cut: {sorted(at_cut)}; "
       f"late: {late})")
    pid = (ids_with(html, "clip tpl rk-park") or ["none"])[0]
    ok(any(abs(k - cut) <= 0.0005 for k in _kills(js, f"#{pid}")) and all(abs(k - e) <= 0.0005 for s, e in _exits(js, f"#{pid}")
                                                                          for k in _kills(js, s)[:1]),
       f"park (its own shot only, no Hold): the parked card is hard-killed AT its cut too - never a frame of it over the next shot "
       f"(the rr_3 reel's panel at 29.20 s) (kills {_kills(js, '#' + pid)})")
    own = _own_exits(js, _inside(html, pid))
    ok(own and all(any(abs(k - cut) <= 0.0005 for k in _kills(js, s)) and any(abs(k - e) <= 0.0005 for k in _kills(js, s))
                   for s, e in own),
       f"... and the template it parks: its OWN way out (on its own clip, inside the park clip) gets a hard stop of its own selector AT "
       f"the cut and where its fade ends (hf_build's tail) - the park clip's kill never counts for it, the lint matches the exact "
       f"selector ({[(s, e, _kills(js, s)) for s, e in own]})")
    found = _lint_kills(hf)
    if found is None:
        print("  skip  the renderer's own lint (node_modules/hyperframes) is not on this PC")
    else:
        ok(not found, f"... and the renderer's own lint finds no exit without its hard kill on the WHOLE page at the {cut:.2f} s cut - "
                      f"no follower, no park, no template it parks ({found})")
    with followers_only():
        load(SID_K)
        shots = [{"id": 1, "start": 0.0, "template": {"type": f"{SID_K}_info_park", "title": "Vice City", "date": "MAY 26"}},
                 {"id": 2, "start": 3.0}, {"id": 3, "start": 5.5}, {"id": 4, "start": 8.0, "_src": None,
                                                                    "template": {"type": f"{SID_K}_title", "text": "Next"}},
                 {"id": 5, "start": 10.5}]
        project("_rkt_parkcut", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(13.0, [("Vice", 0.4), ("Next", 8.6)]), 13.0)
        page, log = build("_rkt_parkcut")
    m = re.search(r'<div id="([\w-]+)" class="clip tpl rk-park" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
    end = float(m.group(2)) + float(m.group(3)) if m else -1.0
    pjs = page[page.find("<script>"):]
    ok(m and "stays on through 2 cuts" in log and abs(end - 8.0) < 0.002 and any(abs(k - 8.0) <= 0.0005 for k in _kills(pjs, f"#{m.group(1)}")),
       f"a real build: a parked card held over the next plain shots is hard-killed AT the end of the last one it spans (8.0 s, its "
       f"clip's end) ({m and _kills(pjs, '#' + m.group(1))}; clip ends {end:.3f})")
    own = _own_exits(pjs, _inside(page, m.group(1))) if m else []
    ok(own and all(abs(e - 8.0) <= 0.0005 and any(abs(k - e) <= 0.0005 for k in _kills(pjs, s)) for s, e in own),
       f"... and the template it parks: its own way out ends AT 8.0 s, where the title on shot 4 starts, on a hard stop of its own "
       f"selector exactly where its fade ends ({[(s, e, _kills(pjs, s)) for s, e in own]})")
    found = _lint_kills(os.path.join(ROOT, "projects", "_rkt_parkcut", "hf"))
    if found is None:
        print("  skip  the renderer's own lint (node_modules/hyperframes) is not on this PC")
    else:
        ok(not found, f"... and the renderer's own lint finds no exit without its hard kill on that built page - the held park ends "
                      f"AT 8.0 s, the title's clip start ({found})")


def s3g_spot_grey_outside():
    """2026-11-17 round 2 (kit bug 4, left): track_spot outside="grey" greyed the WHOLE frame, the disc's inside too (the audit: colour
    2 inside the disc against 15.5 / 20.7 in the clip itself at 51.4 / 52.0 s) - a backdrop grayscale over the whole frame. The grey
    (and the dim) only OUTSIDE the disc; inside it the clip's own picture. Framed in headless Chrome over a colourful still"""
    exe, _pup = chrome()
    if not exe:
        print("  skip  no headless Chrome / puppeteer-core here (the studio's own) - the spotlight's grey is not framed")
        return
    with followers_only():
        (pic, grey), (X, Y, R) = spot_frames([0.5, 2.5], outside="grey", lit=False)
        (dark,), _d = spot_frames([2.5], lit=False)
    rows = {}
    for nm, (x, y) in (("inside", (X, Y)), ("inside, by its edge", (X + 0.6 * R, Y)), ("outside", (X + R + 320, Y)),
                       ("far outside", (150, 950))):
        a, g, d = _box(pic, x, y), _box(grey, x, y), _box(dark, x, y)
        rows[nm] = (_chroma(a), _chroma(g), _chroma(d), a.mean(), g.mean())
    ins = [rows[k] for k in ("inside", "inside, by its edge")]
    outs = [rows[k] for k in ("outside", "far outside")]
    say = {k: f"colour {v[0]:.0f} -> {v[1]:.0f} (dark: {v[2]:.0f}), level {v[3]:.0f} -> {v[4]:.0f}" for k, v in rows.items()}
    ok(all(c1 >= 0.85 * c0 and abs(l1 - l0) <= 8 for c0, c1, _c2, l0, l1 in ins),
       f"track_spot outside=\"grey\": INSIDE the disc the clip's own picture - its colours and its level (kit bug 4: the grey covered "
       f"the disc too) ({say})")
    ok(all(c1 <= 0.15 * c0 and l1 <= 0.55 * l0 for c0, c1, _c2, l0, l1 in outs),
       "... OUTSIDE it the frame greyed out and dimmed")
    ok(all(c2 >= 0.85 * c0 for c0, _c1, c2, _l0, _l1 in ins) and all(c2 >= 0.2 * c0 for c0, _c1, c2, _l0, _l1 in outs),
       "... outside=\"dark\" (the default) as before: the picture itself in the disc, the dim round it keeps its colours")


def s3h_spot_flash():
    """2026-11-17 round 2: the spotlight's flash=true was close to invisible - its burst sat INSIDE the mark's fade-in layer (opacity 0
    until 50.35 s) and faded from 50.25 s: +22 levels at 50.43 s. The reference (Glooby v2_w1): a full-frame white at 4.6-4.7 s that
    closes onto the subject, closed by 5.3 s - then the settled look. On its FIRST frame the whole frame is white, outside any
    fade-in; in about 10 frames (0.33 s) the white has closed onto the disc; then the settled spotlight. Framed in headless Chrome"""
    exe, _pup = chrome()
    if not exe:
        print("  skip  no headless Chrome / puppeteer-core here (the studio's own) - the spotlight's flash is not framed")
        return
    ts = [0.5, 1.0, 1.0 + 5 / 30.0, 1.0 + 10 / 30.0, 1.9]
    with followers_only():
        fr, (X, Y, R) = spot_frames(ts, outside="grey", lit=False)
        fr_off, _d = spot_frames([1.0], outside="grey", lit=False, flash=False)
    pts = {"centre": (X, Y), "2 radii out": (X + 2 * R, Y), "far": (150, 950)}
    lv = {nm: [_box(f, *xy).mean() for f in fr] for nm, xy in pts.items()}
    ch = {nm: [_chroma(_box(f, *xy)) for f in fr] for nm, xy in pts.items()}
    say = {nm: [round(v) for v in vs] for nm, vs in lv.items()}
    ok(min(lv["centre"][1], lv["2 radii out"][1], lv["far"][1]) >= 200 and lv["far"][1] >= lv["far"][0] + 70,
       f"track_spot flash=true: its FIRST frame (its cut) is a full-frame white - the centre, 2 radii out and the far corner all white, "
       f"never inside a fade-in (levels at {ts}: {say})")
    ok(lv["far"][2] <= lv["far"][0] and lv["2 radii out"][3] <= lv["2 radii out"][0] and lv["centre"][3] >= 180,
       f"... it CLOSES onto the subject: the far corner out of the white by 5 frames, 2 radii out by 10 frames, the subject still in it "
       f"({say})")
    ok(abs(lv["centre"][4] - lv["centre"][0]) <= 8 and ch["centre"][4] >= 0.85 * ch["centre"][0] and lv["far"][4] <= 0.55 * lv["far"][0],
       f"... then the settled look: no white left, the clip's own picture in the disc, the frame greyed + dimmed round it ({say})")
    ok(_box(fr_off[0], 150, 950).mean() <= lv["far"][0] + 8, "flash=false: no white at its first frame")


def s3i_spot_size():
    """2026-11-17 round 2 (optional - the audit: the light about 4 times the head's width, the reference's hugs the head): size = the
    light's width in widths of the subject's HEAD (a face: its own box; a person: its head, the figure being 2.6 head widths wide
    in studio/subjtrack.py; anything else: its own width) - a number the reap measures on the reference and files with --set size=...;
    none = the default as before"""
    C = clips()
    cam = {"file": C["still_face"], "kind": "video", "at": 0.0, "need": 3.0, "origin": [0.5, 0.35], "segs": []}
    kit_style()
    with unlocked(True):
        c1, o1 = kit_add("track_spot", "spot_s", "--set", "size=1.6")
        bad = [kit_add("track_spot", "spot_b", "--set", f"size={v}")[0] for v in ("big", "0", "-2", "40")]
    ok(c1 == 0 and all(b != 0 for b in bad) and "size" in o1, f"track_spot --set size=1.6 is filed, a size it cannot draw refused "
                                                               f"({o1[-200:]!r})")
    with followers_only():
        mod = load(SID_K)
        tr = ST.track(C["still_face"], 0.0, 3.0, "face")
        f0 = at_t(tr, 0.0) or [0, 0.5, 0.45, 0.19, 0.33]
        sz = tr.get("size") or [640, 360]
        fw, fh = (f0[3] * RK.fit(sz)[0] * sz[0], f0[4] * RK.fit(sz)[0] * sz[1])          # (the face's box on the page, px)
        got = {}
        for nm, call in (("default", lambda c: RK.track_spot(c, 0.0, 3.0, C["still_face"], subject="face", cam=cam)),
                         ("size 1.6", lambda c: getattr(mod, f"{SID_K}_spot_s")(c, 0.0, 3.0, src=C["still_face"], subject="face",
                                                                                 cam=cam))):
            hf, html, ctx = page_of(call, total=3.5)
            m = re.search(r'tl\.set\("#(rks\d+)",\{"--rkx":[\d.]+,"--rky":[\d.]+,"--rkr":([\d.]+)\}', "\n".join(ctx.js))
            el = _el(html, m.group(1)) if m else ""
            w = re.search(r"calc\(var\(--rkr\) \* 1px \+ ([\d.]+)px\)", el)
            got[nm] = (float(m.group(2)) if m else -1.0, float(w.group(1)) if w else -1.0)
    r0, f0_ = got["default"]
    r1, f1 = got["size 1.6"]
    ok(f0_ == 120.0 and abs(r0 - max(max(fw, fh) * 0.85, 110.0)) < 1.0,
       f"the default light is as before: its clear radius {r0:.0f} px (0.85 of the face box's longer side, at least 110 px), its soft "
       f"edge 120 px")
    ok(abs((r1 + f1 / 2.0) * 2.0 - 1.6 * fw) <= 0.06 * fw and 0 < f1 <= f0_,
       f"size=1.6: the light (its clear disc + half its soft edge) is 1.6 face widths across ({(r1 + f1 / 2) * 2:.0f} px for a face "
       f"{fw:.0f} px wide; its soft edge {f1:.0f} px)")


# ================================================================================================ 6h. park: a margin from the reference
def s6h_park_margin():
    """2026-11-17 (the Glooby re-reap, kit bug 10 / report section 5 fix 9): park always parked 48 px from the frame's edges - slider 1
    almost flush on the bottom, slider 3 65 px too far left and 105 px too low. The reap measures the parked card's margin on the
    reference and files it: --margin x,y (px from the corner's side and its top / bottom edge)"""
    kit_style()
    with unlocked(True):
        c1, o1 = kit_add("park", "info_park", "--of", f"{SID_K}_info", "--corner", "bl", "--box", "80,830,520,140", "--margin", "114,156")
        bad = [kit_add("park", "p_bad", "--of", f"{SID_K}_info", "--margin", m)[0] for m in ("abc", "9999,4", "-5,10")]
        c2, o2 = kit_add("park", "info_park2", "--of", f"{SID_K}_info", "--corner", "bl", "--box", "80,830,520,140")
    ok(c1 == 0 and c2 == 0 and all(b != 0 for b in bad) and "'margin': [114.0, 156.0]" in theme_txt(),
       f"kit:park --margin 114,156 is filed with the pick (a bad margin refused) ({o1[-160:]!r})")
    ok("--margin" in o1 and "reference" in o1, f"... the borrow text says to measure it on the reference ({o1[-300:]!r})")
    with followers_only():
        mod = load(SID_K)
        got = {}
        for w in ("info_park", "info_park2"):
            hf, html, ctx = page_of(lambda c: getattr(mod, f"{SID_K}_{w}")(c, 0.0, 5.0, title="Vice City", date="MAY 26"), total=5.5)
            m = re.search(r'tl\.fromTo\("#([\w-]+)",\{scale:1,x:0,y:0\},\{scale:(0\.\d+),x:(-?[\d.]+),y:(-?[\d.]+)', "\n".join(ctx.js))
            got[w] = (float(m.group(2)), float(m.group(3)), float(m.group(4))) if m else None
        code, out = run("borrow", SID_K, "--list")
    s, x, y = got["info_park"] or (0, 0, 0)
    ok(got["info_park"] and abs(80 * s + x - 114) < 2 and abs(830 * s + y + 140 * s - (1080 - 156)) < 2,
       f"... its parked card sits 114 px from the left and 156 px above the bottom (box at {80 * s + x:.0f}, bottom "
       f"{830 * s + y + 140 * s:.0f})")
    s2, x2, y2 = got["info_park2"] or (0, 0, 0)
    ok(got["info_park2"] and abs(80 * s2 + x2 - 48) < 2 and abs(830 * s2 + y2 + 140 * s2 - (1080 - 48)) < 2,
       "... none filed: 48 px as before")
    ok("margin 114,156" in out, f"--list shows it ({out[-260:]!r})")


STAGE_ADD = '''

def zz_kit_test_panel(ctx, t0, dur, title):
    """a panel on the style's OWN stage (a plum glow + its stars: a clip of its own, the class .zzk-stage covers the frame)"""
    stars = "".join(f'<i style="left:{(k * 37) % 97 + 1}%;top:{(k * 53) % 95 + 2}%;width:3px;height:3px"></i>' for k in range(24))
    ctx.clip(f'<div class="zzk-stage">{stars}</div>', t0, dur, 10)
    eid = ctx.clip(f'<div class="zzk-info"><span>{E(title)}</span></div>', t0, dur, 13)
    _m().exit_fade(ctx, f"#{eid}", t0 + dur, d=0.3)


TEMPLATES = TEMPLATES + [zz_kit_test_panel]
CSS = CSS + ".zzk-stage{position:absolute;inset:0;background:radial-gradient(circle at 30% 30%,#3a1a5e,#140A24)}"
THEME = dict(THEME, css=CSS)
'''


def s6i_park_stage():
    """2026-11-17 (report section 5 fix 1, where it touches park): a parked card stands on the style's OWN stage in its shot (devices.json
    "helpers": the stage helper) - only the card parks, the stage (a clip of its own that covers the frame, its stars no picture)
    stays in its shot and ends at its cut. (The followers draw on the shot's own footage: no stage of theirs to keep)"""
    kit_style()
    theme_add(STAGE_ADD)
    with unlocked(True):
        load(SID_K)
        c, o = kit_add("park", "panel_park", "--of", f"{SID_K}_panel", "--corner", "tr", "--box", "80,830,520,140")
    ok(c == 0, f"(fixture) kit:park around a panel on the style's own stage ({o[-120:]!r})")
    with followers_only():
        load(SID_K)
        shots = [{"id": 1, "start": 0.0, "_src": None, "template": {"type": f"{SID_K}_panel_park", "title": "Vice City"}},
                 {"id": 2, "start": 3.0}, {"id": 3, "start": 6.0}]
        project("_rkt_parkstage", dict(GPLAN, theme=SID_K, style=SID_K), shots, words_for(9.0, [("Vice", 0.5)]), 9.0)
        page, log = build("_rkt_parkstage")
    parked = next((ln for ln in page.splitlines() if 'class="clip tpl rk-park"' in ln), "")
    st = next((ln for ln in page.splitlines() if 'class="zzk-stage"' in ln and 'class="clip tpl rk-park"' not in ln), "")
    m = re.search(r'data-start="([\d.]+)" data-duration="([\d.]+)"', st)
    ok(parked and "Vice City" in parked and "zzk-stage" not in parked and st and m and float(m.group(1)) + float(m.group(2)) <= 3.0 + 0.011,
       f"park on the style's own stage: only the card parks, the stage stays in its own shot and ends at its cut "
       f"({'stage parked too' if 'zzk-stage' in parked else 'card only'}; stage ends {m and round(float(m.group(1)) + float(m.group(2)), 3)})")


# ================================================================================================ 14. honest MATCH.md
HONEST_AUDIT = ("# AUDIT - a second look\n- title: MATCH - compare_01: the same title\n- info card: CLOSE - compare_01: our tab is shorter\n"
                "- track ring: OFF - compare_01: one thick pink ring where the channel's is a thin white double ring\n"
                "- diagram: OFF - compare_01: plain cards where the channel draws a keypad and sticky notes\n"
                "- stamp: CLOSE - compare_02: our red is darker\n")
HONEST_MATCH = ("- title: MATCH\n- info card: CLOSE - our tab is 4 px shorter (their font is heavier)\n"
                "- track ring: OFF - tool limit: the kit draws one glowing ring, the channel's is a thin double ring\n"
                "- diagram: OFF - tool limit: the Designer draws no keypad, sticky notes or door yet\n"
                "- stamp: CLOSE - its red is a shade darker (the catalog's own stamp)\n")


def s14_honest_match():
    """2026-11-17 (the Glooby re-reap, "For both phases"): both reaps wrote their 14 OFF kit / Designer devices as CLOSE, because done
    refuses an OFF. A device the STUDIO cannot draw closer yet (the kit's / the Designer's own drawing, never the reap's work) is now
    written "<name>: OFF - tool limit: <why>": precision / done accept it for a kit or Designer device only, and done says it for the
    member's message"""
    kit_style()
    with unlocked(True), p3_unlocked(True):
        c1, o1 = kit_add("track_ring", "ring", "--name", "track ring")
        c2, o2 = design("add", SID_K, "diagram", "--as", f"{SID_K}_dgm", "--name", "diagram", "--no-frame")
        c3, o3 = run("borrow", SID_K, "gamehype:gh_stamp", "--as", f"{SID_K}_stamp", "--name", "stamp", "--no-frame")
    ok(c1 == c2 == c3 == 0, f"(fixture) a kit ring, a designed diagram, a borrowed stamp + the style's own title / info card ({c1} {c2} {c3} "
                            f"{(o1 + o2 + o3)[-160:]!r})")
    res = U.path(SID_K, "research")
    Dj = devices()
    for d_ in Dj["devices"]:
        d_.update(ref=d_.get("ref") or "ref@3.0", seen=d_.get("seen") or ["ref@3.0", "ref@7.0"], ours=d_.get("ours") or 2.0,
                  dur=d_.get("dur") or 0.3)
    json.dump(Dj, open(os.path.join(res, "devices.json"), "w", encoding="utf-8"), indent=1)

    def verdicts(match, audit=HONEST_AUDIT):
        t_ = time.time()
        for f_ in ("compare_01.jpg", "compare_02.jpg"):          # (4 devices a page: the 5th, the stamp, is on compare_02)
            Image.new("RGB", (64, 36), (20, 20, 20)).save(os.path.join(res, f_))
            os.utime(os.path.join(res, f_), (t_ - 50, t_ - 50))
        for f_ in (U.path(SID_K, "theme.py"), os.path.join(res, "devices.json")):
            os.utime(f_, (t_ - 100, t_ - 100))
        json.dump({"at": t_ - 50, "ours": "preview.mp4", "devices": 5, "files": ["compare_01.jpg", "compare_02.jpg"]},
                  open(os.path.join(res, "compare.json"), "w", encoding="utf-8"))
        open(os.path.join(res, "MATCH.md"), "w", encoding="utf-8").write(match)
        open(os.path.join(res, "AUDIT.md"), "w", encoding="utf-8").write(audit)
        with contextlib.redirect_stdout(io.StringIO()):
            P = R.precision(U.read(SID_K))
        return [p for p in P if "MATCH.md" in p or "second look" in p]
    own_tl = HONEST_MATCH.replace("- title: MATCH", "- title: OFF - tool limit: the studio cannot load their font here")
    with unlocked(True), p3_unlocked(True):            # (2026-11-17 review, finding 1: a tool limit is only an OPEN kit's / Designer's)
        p0 = verdicts(HONEST_MATCH)
        p1 = verdicts(own_tl)
        p2 = verdicts(HONEST_MATCH.replace("- stamp: CLOSE - its red is a shade darker (the catalog's own stamp)",
                                           "- stamp: OFF - tool limit: the catalog's stamp is drawn a darker red"),
                      HONEST_AUDIT.replace("- stamp: CLOSE", "- stamp: OFF"))
        p3 = verdicts(HONEST_MATCH.replace("tool limit: the kit draws one glowing ring, the channel's is a thin double ring", "tool limit"))
        p4 = verdicts(HONEST_MATCH.replace("tool limit: the kit draws one glowing ring, the channel's is a thin double ring",
                                           "the ring is too thick"))
    ok(not [p for p in p0 if "'track ring'" in p or "'diagram'" in p],
       f"the kit and the Designer OPEN: MATCH.md \"<name>: OFF - tool limit: <why>\" for a kit device (track ring) and a Designer device "
       f"(diagram) - with AUDIT.md OFF too - is accepted: precision (and so done) refuses neither ({p0})")
    ok(any("'title'" in p and "tool limit" in p for p in p1) and any("'stamp'" in p and "tool limit" in p for p in p2),
       f"... never for the style's OWN template (title) or a BORROWED catalog template (stamp): refused, with why ({p1} / {p2})")
    ok(any("'track ring'" in p and "why" in p for p in p3) and any("'track ring'" in p and "fix it" in p and "tool limit" in p for p in p4),
       f"... a tool limit without its why is refused; a plain OFF of a kit device is refused as before, naming the tool-limit line "
       f"({p3} / {p4})")
    # 2026-11-17 review, finding 1: BOTH SWITCHES OFF (every member's PC) the tool-limit branch never asked the lock - an own template's
    # "OFF - tool limit" got a text naming the locked Reaper kit and Diagram Designer, and a kit pick filed while a tester had it open
    # was accepted. Off, an "OFF - tool limit" line is an OFF like any other: the text the code before the kit gave, nothing named
    plain = lambda nm: f"MATCH.md: {nm!r} is OFF - fix it, preview + compare again"   # noqa: E731
    with unlocked(False), p3_unlocked(False):
        q0 = verdicts(HONEST_MATCH)
        q1 = verdicts(own_tl)
        q2 = R.tool_limits(U.read(SID_K))
    leak = [p for p in q0 + q1 if re.search(r"tool limit|Reaper kit|Diagram Designer", p, re.I)]
    ok(plain("track ring") in q0 and plain("diagram") in q0 and plain("title") in q1 and not leak and q2 == [],
       f"BOTH SWITCHES OFF: a kit / Designer device's 'OFF - tool limit' is an OFF like any other and an own template's gets the text "
       f"it always got ('<name>' is OFF - fix it, preview + compare again) - the locked Reaper kit and Diagram Designer never named; "
       f"done prints no tool-limit line ({q0} / {q1} / {q2})")
    with followers_only(), p3_unlocked(False):
        f0 = verdicts(HONEST_MATCH)
        f1 = verdicts(own_tl)
    ok(not [p for p in f0 if "'track ring'" in p] and plain("diagram") in f0 and any("'title'" in p and "Reaper kit" in p for p in f1)
       and not [p for p in f0 + f1 if "Diagram Designer" in p],
       f"only the followers open: the kit ring's tool limit is accepted, the locked Designer's diagram is a plain OFF, an own "
       f"template's 'tool limit' names the Reaper kit alone - never the Designer ({f0} / {f1})")
    with unlocked(True), p3_unlocked(True):
        verdicts(HONEST_MATCH)
        real_c, real_p = R.check, R.precision
        R.check, R.precision = (lambda r, **k: []), (lambda r: [])
        try:
            code, out = run("done", SID_K)
        finally:
            R.check, R.precision = real_c, real_p
    tl = [x for x in out.splitlines() if "tool limit" in x.lower()]
    ok(code == 0 and tl and "track ring" in tl[0] and "diagram" in tl[0] and "thin double ring" in tl[0] and "keypad" in tl[0]
       and "member" in tl[0].lower() and U.read(SID_K).get("status") == "ready",
       f"done then says the tool-limit devices plainly, with their why, for the member's message ({tl or out[-300:]!r})")


# ================================================================================================ 9. the docs
def s9_docs():
    src = open(os.path.join(ROOT, "studio", "reapkit.py"), encoding="utf-8").read()
    doc = src.split('"""')[1]
    ok("ON since 2026-11-27" in doc and "False = locked for everyone" in doc and "YTA_REAPKIT_UNLOCK" in doc and "UNLOCKED" in doc,
       "reapkit's docstring says it is ON since 2026-11-27 (the owner's release), that False locks it for everyone and how a tester "
       "opens it then")
    ok(all(d in doc for d in ("track_ring", "track_bracket", "track_spot", "line_chart", "gantt", "paper_card", "park", "neon_figure",
                              "icon_tiles")), "... and names every device")
    ok("FOLLOW_UNLOCKED" in doc and "YTA_REAPKIT_FOLLOW_UNLOCK" in doc and all(k in doc for k in ("label_at", "lilac", "outside", "--margin")),
       "(2026-11-17) ... the followers' own switch and how a tester opens it; their look settings and park's margin")
    # 2026-11-17 review, finding 2: the skill's tool-limit line named the locked kit and Designer to every member - the video-reaper
    # skill is loaded on every reap. While all three shipped locked no skill named them. 2026-11-17, THE FOLLOWERS' UNLOCK (the GTA
    # channel's re-reap passed): the followers + park ship open, so the video-reaper skill names them (step 3: borrow --find lists them;
    # step 4: filing one, its look measured on the reference, a follower that finds nobody says so in the build log) and step 6 has the
    # tool-limit line that waited in reapkit's docstring; the layout devices and the Designer stay locked - no skill names them
    sk = {os.path.basename(os.path.dirname(p)): open(p, encoding="utf-8").read()
          for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md"))}
    rd_src = open(os.path.join(ROOT, "studio", "reapdesign.py"), encoding="utf-8").read()
    shipped = all(re.search(rx, s_, re.M) for rx, s_ in ((r"^UNLOCKED = True\b", src), (r"^FOLLOW_UNLOCKED = True\b", src),
                                                         (r"^UNLOCKED = True\b", rd_src))) and SHIPPED_P3 is True and SHIPPED_KIT is True
    vr = sk.get("video-reaper", "")
    s3_, s4_ = vr[vr.find("\n3. "):vr.find("\n4. ")], vr[vr.find("\n4. "):vr.find("\n5. ")]
    s6_ = vr[vr.find("\n6. "):vr.find("\n   1. ", vr.find("\n6. "))]
    miss = [w for w in ("borrow <id> --find", "`--find` also lists", "kit:track_ring", "kit:track_bracket", "kit:track_spot", "kit:park")
            if w not in s3_]
    miss += [w for w in ("borrow <id> --find", "borrow <id> kit:<device> --as <id>_<what>", "--set <name>=<value>", "--margin x,y",
                         "build log") if w not in s4_]                # (step 4: step 3 stays inside what a compaction keeps)
    ok(sk and shipped and not miss,
       f"(2026-11-17, the followers' unlock) the followers + park ship open (the whole kit + the Designer too) and the video-reaper "
       f"skill says when to use them: step 3 - borrow --find lists them; step 4 - how to file one, their look measured on the "
       f"reference (--set), park's margin, a follower that finds nobody says so in the build log (missing {miss})")
    ok(all(w in s6_ for w in ("`<name>: OFF - tool limit: <what the studio cannot draw yet>`", "never CLOSE", "ONE line")),
       "... and its step 6 the tool-limit line (OFF - tool limit: <why> in MATCH.md, never CLOSE - the member message says it in ONE line)")
    s3l = [w for w in ("kit:line_chart", "kit:gantt", "kit:paper_card", "kit:neon_figure", "kit:icon_tiles") if w not in s3_]
    s4l = [w for w in ("the Reaper kit's layout devices, open since 2026-11-27", "kit:line_chart --as <id>_<what>", "on its own word",
                       "`mode=line|bars`", "`bars=bars|pills`", "`layout=card|portrait`", "`stroke=regular|bold|thin`",
                       "`tiles=neon|solid|line`", "`backdrop=auto|stage|footage`", "the one its designed diagrams stand on")
           if w not in s4_]
    ok(not s3l and not s4l and "(a follower or a park)" not in s6_,
       f"(2026-11-27, the kit's release) the video-reaper skill names the layout devices: step 3 - borrow --find lists them; step 4 - "
       f"filing one, its items on their words, its look measured and filed with --set, the stage it stands on (the Designer's); step "
       f"6's tool-limit line for any kit device (missing {s3l} {s4l})")
    named = sorted(f"{k}: {w}" for k, t in sk.items() for w in ("tool limit", "Reaper kit", "Diagram Designer")
                   if w.lower() in t.lower() and k != "video-reaper")   # (2026-11-27: the Designer ON - its skill names it)
    lay = sorted(f"{k}: kit:{d}" for k, t in sk.items() for d in LAYOUT_DEVS if f"kit:{d}" in t and k != "video-reaper")
    ok(not named and not lay, f"... no other skill names the kit, the tool limit or the Designer (video-reaper's own), nor a layout device "
                              f"(video-reaper's own since 2026-11-27) ({named} {lay})")
    ok("tool limit" in doc and "video-reaper skill" in doc,
       "... reapkit's docstring names the video-reaper skill's tool-limit line (in the skill since the followers' unlock)")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e.get("id") for e in wn]
    e_ = next((e for e in wn if e.get("id") == "2026-11-17-reaper-followers"), {})
    i_, v5 = (ids.index(e_["id"]) if e_ else -1), (ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1)
    tx = json.dumps(e_, ensure_ascii=False)
    whole = json.dumps(wn, ensure_ascii=False).lower()
    ok(e_ and v5 >= 0 and i_ > v5 and ids.count(e_["id"]) == 1 and e_.get("date") == "2026-11-17" and e_.get("try")
       and all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:", "V5")) for x in wn[:v5] + wn[v5 + 1:i_ + 1])
       and len(e_.get("items") or []) >= 3 and all(w in tx.lower() for w in ("follow", "face", "person", "car", "ring", "brackets",
                                                                              "spotlight", "corner", "colour"))
       and not any(w in tx for w in (".py", "studio.", "kit:", "YTA_", "UNLOCK", "python -m", "--", "MATCH.md")),
       f"What's new: ONE entry for the followers + park at the top of the feature entries - under the V5 release (V5 on top, Smart "
       f"finder right under it - the owner's order, e3952fe -; only feature entries between them), in plain words ({ids[:3]})")
    ok(not any(w in whole for w in ("reapkit", "reaper kit", "neon figure", "gantt", "paper card", "icon tile"))
                                    and "chart" not in tx.lower(),
       "... and What's new names no kit device by its own name (reapkit, Reaper kit, neon figure, Gantt, paper card, icon tile) - the "
       "Designer has its own entry since its release, 2026-11-27 (tools/reaper_design_selftest.py 6), the layout devices theirs")
    e7 = next((e for e in wn if e.get("id") == "2026-11-27-reaper-kit-charts"), {})
    tx7 = json.dumps(e7, ensure_ascii=False)
    fx7 = next((j for j, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn))
    ok(e7 and ids.count(e7["id"]) == 1 and e7.get("date") == "2026-11-27" and e7.get("try") and len(e7.get("items") or []) >= 3
       and all(ids.index(a_) < ids.index(e7["id"]) < fx7 for a_ in ("2026-11-26-chat-first", "2026-11-27-text-fx",
                                                                     "2026-11-27-diagram-designer") if a_ in ids)
       and not str(e7.get("title", "")).startswith(("Fix:", "Fixes:", "V5", "V6"))
       and all(w in tx7.lower() for w in ("chart", "timeline", "paper", "figures", "icons", "colours", "word"))
       and not any(w in tx7 for w in (".py", "studio.", "kit:", "YTA_", "UNLOCK", "python -m", "--", "MATCH.md", "Gantt", "Reaper kit")),
       f"(the kit's release, 2026-11-27) What's new: ONE entry for the charts, timelines, paper documents, glowing figures and icons - "
       f"under the chat-first, Text FX and Diagram designer entries, above the first Fix - with its items and a try line, in plain "
       f"words ({ids[:10]})")
    st = open(os.path.join(ROOT, "studio", "subjtrack.py"), encoding="utf-8").read().split('"""')[1]
    ok("YuNet" in st and "lost" in st.lower() and "cache" in st.lower(), "subjtrack's docstring: the detectors, lost tracks, the cache")


# ================================================================================================ run
if __name__ == "__main__":
    t_start = time.time()
    section(0, "THE SWITCH: the whole kit UNLOCKED as shipped (2026-11-27); locked, a tester's YTA_REAPKIT_UNLOCK opens it", s0_switch)
    section(0, "THE FOLLOWERS' OWN SWITCH: FOLLOW_UNLOCKED (True as shipped since 2026-11-17) opens the followers + park only",
            s0b_follow_switch)
    section(1, "SWITCH OFF (both) = IDENTICAL: the code before the kit, rebuilt from this tree's base", s1_identical)
    section(1, "SWITCH OFF (both): a style that HAS kit picks - no planner line, nothing drawn, check says locked", s1b_locked_style)
    section(1, "SWITCH OFF (both): a style's own theme.py that calls the kit itself - nothing drawn, check says so", s1c_direct)
    section(1, "ONLY THE FOLLOWERS OPEN (a future lock): find / borrow / planner / page / check per device; AS SHIPPED every device",
            s1d_followers_only)
    section(2, "SUBJECT TRACK: faces, a person, cars, hints, stills, lost tracks, the cache", s2_track)
    section(2, "SUBJECT TRACK: a person in DIM game footage, from behind, cut by the frame (the slider 1 room clip)", s2b_dim_person)
    section(2, "SUBJECT TRACK: a person is one the track HOLDS - never a face seen for a moment, never the detector's smallest window",
            s2c_person_held)
    section(2, "SUBJECT TRACK: a sign's tall letter is NO person - the people detector fires on it, the person segmenter sees nobody",
            s2d_sign_letter)
    section(2, "SUBJECT TRACK: ONE crop's misread is no verdict - the man in the build's own copy of the dim room clip stays the person",
            s2e_person_steady)
    section(3, "FOLLOWING OVERLAYS: ring / bracket / spotlight on the track through the shot's own camera", s3_follow)
    section(3, "FOLLOWERS' LOOK: settings filed with --set, a round mark, the flash like the mark, the light on the head, a hard stop",
            s3b_follower_looks)
    section(3, "FOLLOWERS: nobody found in a real build - one plain build-log line, never a silent drop", s3c_not_found_log)
    section(3, "FOLLOWERS: a label never leaves the frame - a place it would leave it at takes the opposite one (headless Chrome)",
            s3d_label_in_frame)
    section(3, "FOLLOWERS: a grey spotlight's way out fades the layer that greys - the grey never goes in one frame", s3e_spot_grey_exit)
    section(3, "FOLLOWERS + PARK: a hard stop AT their cut, as hf_build calls them - the renderer's own lint (round 2)",
            s3f_hard_stop_at_cut)
    section(3, "FOLLOWERS: a grey spotlight greys only OUTSIDE its disc - the clip's own colours in it (headless Chrome, round 2)",
            s3g_spot_grey_outside)
    section(3, "FOLLOWERS: the spotlight's flash - a full-frame white that closes onto the subject in ~10 frames (headless Chrome, "
               "round 2)", s3h_spot_flash)
    section(3, "FOLLOWERS: the spotlight's size in head widths (--set size=...), the default as before (round 2)", s3i_spot_size)
    section(4, "CHARTS: a line chart and Gantt bars that draw themselves, each point on its word", s4_charts)
    section(4, "CHARTS: a line chart's points where their values are (numbers / times), word units, its pill in its panel, "
               "values off the line", s4b_line_axis)
    section(4, "CHARTS: a line chart's columns (mode bars), its no-panel look on the style's stage (kicker, gradient title)",
            s4c_line_bars_bare)
    section(4, "CHARTS: a line chart's smooth curve (monotone: never past its points), its marker (a dashed line + its label)",
            s4d_line_curve_marker)
    section(4, "GANTT LABELS: a bar's years never over the names column; the cursor's pill shows its year or the word given",
            s4e_gantt_labels)
    section(4, "GANTT PILLS: bars=\"pills\" - no names column, each row's label inside its pill on a rail, revealed by a clip",
            s4f_gantt_pills)
    section(5, "PAPER CARD: paper texture, shadow, drop / slide, its lines on their words, a stamp", s5_paper)
    section(5, "PAPER CARD: layout=portrait - a portrait document of FIELDS (label + value) on their words, an ID photo",
            s5b_paper_portrait)
    section(6, "PARK IN A CORNER: exit=park on a kit device, the park device around a style's own template, a Hold", s6_park)
    section(6, "PARK: a template's own backdrop (its copy of the footage) stays in its shot - only the card parks", s6b_park_backdrop)
    section(6, "PARK: around a template whose own hold is a number (a borrowed gh_stamp, hold=0) it still stays", s6c_park_own_hold)
    section(6, "PARK: its template in a BORROWED / DESIGNED block - the KIT block stays last, the park keeps what it parks",
            s6d_park_order)
    section(6, "PARK: a parked designed diagram keeps its items on their words and its numbers checked", s6e_park_as_its_template)
    section(6, "PARK: around a template whose own hold is its seconds - no Hold for it, the card is drawn", s6f_park_own_number)
    section(6, "PARK: exit=\"park:<corner>\" given by the PLAN to a kit device stays on (the call's own exit decides the Hold)",
            s6g_plan_exit_park)
    section(6, "PARK: its margin measured from the reference (--margin x,y) instead of the fixed 48 px", s6h_park_margin)
    section(6, "PARK: on the style's own stage - the stage stays in its shot, only the card parks", s6i_park_stage)
    section(7, "NEON FIGURES + ICON TILES", s7_figures_icons)
    section(7, "NEON FIGURES: ONE limb lit, the floor glow under the feet, --set stroke / label_at (under | above)", s7b_figure_fixes)
    section(7, "ICON TILES AS A SIDE PANEL: layout=list, side left / right - a row per item on its words, parked as the panel",
            s7c_icon_list)
    section(8, "WIRING: borrow --find / kit:<device> / --list / --drop, the planners, check, a real page", s8_wiring)
    section(8, "WIRING: the reap's own preview draws a kit device (demo() -> hf_build)", s8b_preview)
    section(8, "WIRING: the preview's follower on its own src=, a skipped template left out", s8c_preview_src)
    section(8, "WIRING: borrow --find with the kit AND phase 3 open (a fresh process): the kit rows + the design line, LOOK last",
            s8d_find_order)
    section(8, "WIRING: borrow kit: never takes a name the style already has (a DESIGNED block's, one of its own)", s8e_one_name)
    section(8, "WIRING: the preview leaves out a call that drew nothing (a locked phase 3 device, a park around it, a borrowed skip)",
            s8f_preview_drew_nothing)
    section(8, "WIRING: a template the renderer skipped is left out WITH its error - skipped, never 'a clip of its own'", s8g_preview_why)
    section(8, "WIRING: demo() calls a LOCKED kit pick - the preview goes on, one warning line (round 2)", s8h_preview_locked_pick)
    section(9, "THE DOCS", s9_docs)
    section(10, "THE STYLE'S OWN LOOK: a light style's own dark, a one-accent style's own second colour", s10_look)
    section(10, "THE STYLE'S OWN STAGE: the layout devices stand on the Designer's (helper, template, else rule) - LAYOUT_LOOKS",
            s10b_own_stage)
    section(11, "LONG TEXT: titles, lines and labels fit their boxes (headless Chrome)", s11_long_text)
    section(12, "NUMBERS: in the video's own language", s12_numbers)
    section(13, "PLANNER LINES: only the style's own templates, keys that reach them, icon items on their spoken words", s13_planner_lines)
    section(14, "HONEST MATCH.md: 'OFF - tool limit: <why>' for a kit / Designer device - done accepts it, never for an own template",
            s14_honest_match)
    ok(_listing() == BEFORE, "the real user_styles/ folder is untouched")
    if not KEEP:
        for d in MADE:
            shutil.rmtree(d, ignore_errors=True)
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"({time.time() - t_start:.0f} s)")
    if FAILED:
        print(f"FAILED: {len(FAILED)} of {N[0]}")
        for f in FAILED:
            print("  - " + f)
        sys.exit(1)
    print(f"ALL OK ({N[0]} checks)")
