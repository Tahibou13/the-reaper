"""THE GRAPHICS QUOTA (studio/plan_agents.py, 2026-11-08): every graphics part's prompt asks for a MINIMUM of the style's signature
(non-caption) devices - a reaped style's measured count per minute (research/devices.json sightings / "count", BREAKDOWN.md's device
lines, over channel_style.json's analysed minutes) scaled to the part's length, else 2 a part for a catalog style - and at most 40 %
plain captions; graphics-merge prints each part's device mix and WARNs when a part has none of the signature devices; a map's
center [lon, lat] is no picture ("do not use" no more). THE BASE FOOTAGE TEMPLATE (2026-11-15, bug mwignjkx): a member / pack
style's own footage shot (a reaped <id>_shot(bg, trans, tv, credit) "a footage / photo shot full frame" on every footage shot,
Footy Prime's fn_footage ...) is neither a signature device nor a caption - never counted, never stripped by the graphics agents
(graphics-merge keeps it, or puts it back from plan_parts/plan.before_graphics.json); no other template of a built-in style / pack
changes class. The fix's review (2026-11-15): the notes' wording must define the base (never "any footage shot whose ...", "every
other footage shot"), a caption word inside the name ("scanlines") is no caption, a wrapped notes line still counts; a strip is put
back only where an agent's row made it, in the part's first merge since the fix, never in a re-planned plan; a split made before
the fix asks for a new split. The video-reaper skill says how a reaped style names its base footage template (2026-11-16). Pure
Python, temp folders, no network, no Gemini, no claude.
  .venv\\Scripts\\python.exe tools\\graphics_quota_selftest.py     -> "ALL OK (N checks)" or the failed checks (exit 1)
"""
import contextlib, io, json, os, shutil, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import plan_agents as PA, plan_gemini as PG, styles as S, user_styles as U, motion as M

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


SID = "zzq_probe"                                     # a reaped style of the test's own (never a member's)
THEME_PY = '''
THEME = {"accent": "#EE1B33", "css": ""}
def zzq_probe_label(ctx, t0, dur, text, sub=None, x=26, y=22, size="m"):
    """headline label over the picture"""
def zzq_probe_lowline(ctx, t0, dur, text):
    """one plain statement low in the frame"""
def zzq_probe_boxes(ctx, t0, dur, left, right, link=True, y=50):
    """two text boxes over one picture"""
def zzq_probe_numtag(ctx, t0, dur, value, label, pos="bl"):
    """a counted number + label"""
def zzq_probe_routemap(ctx, t0, dur, center, span, route=(), places=(), caption=None):
    """light minimal map: center [lon, lat], span (degrees wide); route [[lon, lat], ...]"""
def zzq_probe_altchart(ctx, t0, dur, points, title="TRACK"):
    """altitude over time"""
def zzq_probe_timejump(ctx, t0, dur, text, a="", b=""):
    """a time jump on the black grid"""
def zzq_probe_doc(ctx, t0, dur, title, lines, marks=()):
    """a report page"""
def zzq_probe_nameplate(ctx, t0, dur, name, role="", kind="red", src=None):
    """who it was, full frame"""
def zzq_probe_ft_inset(ctx, t0, dur, src, kicker=None):
    """an old framed clip card (a helper)"""
def zzq_probe_ft_kicker(ctx, t0, dur, text):
    """an old date stamp, now the time plate (a helper)"""
TEMPLATES = [zzq_probe_label, zzq_probe_lowline, zzq_probe_boxes, zzq_probe_numtag, zzq_probe_routemap, zzq_probe_altchart,
             zzq_probe_timejump, zzq_probe_doc, zzq_probe_nameplate, zzq_probe_ft_inset, zzq_probe_ft_kicker]
STYLE = {"name": "ZZQ Probe", "niche": "test", "formats": ["long"], "shot_len": "3-5", "plan": {"burns": 0},
 "planner": "STYLE: ZZQ PROBE (test)\\n"
            "- On the shot's own footage:\\n"
            '  {{"type":"zzq_probe_label","text":"<2-4 WORDS>"}} names what is on screen\\n'
            '  {{"type":"zzq_probe_lowline","text":"<3-5 WORDS>"}} one plain statement\\n'
            '  {{"type":"zzq_probe_boxes","left":"<A>","right":"<B>"}} two facts\\n'
            '  {{"type":"zzq_probe_numtag","value":<number>,"label":"<UNIT>"}} a counted number\\n'
            "- Full-screen beats (the template draws its own page):\\n"
            '  {{"type":"zzq_probe_routemap","center":[lon,lat],"span":<deg>,"route":[[lon,lat],[lon,lat]]}} where it went\\n'
            '  {{"type":"zzq_probe_altchart","points":[["12:20",41000],["12:33",35000]]}} altitude over time\\n'
            '  {{"type":"zzq_probe_timejump","text":"<6 MONTHS LATER>","a":"<A>","b":"<B>"}} a jump in time\\n'
            '  {{"type":"zzq_probe_doc","title":"<report>","lines":["<line>"]}} a report page\\n'
            '  {{"type":"zzq_probe_nameplate","name":"<NAME>","role":"<ROLE>"}} a person named\\n'}
'''
DEVICES = {"devices": [
    {"name": "headline label", "template": "zzq_probe_label", "ref": "v1_full_open@10", "seen": ["v1_full_open@10", "v1_full_open@300",
                                                                                                 "v1_full_mid@900"]},
    {"name": "low line", "template": "zzq_probe_lowline", "ref": "v1_full_open@20", "seen": ["v1_full_open@20", "v1_full_open@400"]},
    {"name": "route map", "template": "zzq_probe_routemap", "ref": "v1_full_open@30",
     "seen": ["v1_full_open@30", "v1_full_open@32.5", "v1_full_open@600", "v1_full_end@1100"]},   # 30 / 32.5: one appearance
    {"name": "altitude chart", "template": "zzq_probe_altchart", "ref": "v1_full_open@50", "seen": ["v1_full_open@50", "v1_full_mid@700"],
     "count": 6},                                                       # the reaper counted every one: 6 beats its 2 sightings
    {"name": "time jump", "template": "zzq_probe_timejump", "ref": "v1_full_open@60", "seen": ["v1_full_open@60", "v1_full_open@800"]},
    {"name": "number tag", "template": "zzq_probe_numtag", "ref": "v1_full_open@70", "seen": ["v1_full_open@70", "v1_full_open@500"]},
    {"name": "name plate red", "template": "zzq_probe_nameplate", "ref": "v1_full_open@80", "seen": ["v1_full_open@80", "v1_full_open@90"]},
    {"name": "name plate white", "template": "zzq_probe_nameplate", "ref": "v1_full_open@95", "seen": ["v1_full_open@95", "v1_full_mid@990"]},
    {"name": "report page", "template": "zzq_probe_doc", "ref": "v1_full_open@120", "seen": ["v1_full_open@120", "v1_full_open@1000"]}],
    "helpers": {"zzq_probe_ft_inset": "an old framed clip card, kept for old plan rows; the niche never frames a clip like this",
                "zzq_probe_ft_kicker": "the old date stamp, now draws the time jump (the same device as zzq_probe_timejump)"}}
SID2 = "zzr_quota"                                    # a 2nd test style: text-only stages, a chapter card, the style's own pace,
THEME2_PY = '''                                        # pictures nobody can give, a WarTech-style map (center read as lon / lat)
THEME = {"accent": "#22AAEE", "css": ""}
def zzr_quota_title_card(ctx, t0, dur, text, kicker=None):
    """big words of the narrator on a black page"""
def zzr_quota_question_card(ctx, t0, dur, text):
    """the question on its own stage"""
def zzr_quota_quote_card(ctx, t0, dur, text, source=""):
    """a quote in large serif letters"""
def zzr_quota_chapter_title(ctx, t0, dur, title, num=1):
    """the chapter's title, full frame"""
def zzr_quota_routes(ctx, t0, dur, lit, center, span, routes):
    """dark relief map: lit countries glow, routes draw on"""
    P = lambda lon, lat: (lon if lon > center[0] - 180 else lon + 360, lat)
def zzr_quota_globe(ctx, t0, dur, center, span):
    """a spinning globe"""
def zzr_quota_panels(ctx, t0, dur, center, left):
    """two panels and a photo in the middle"""
def zzr_quota_portraits(ctx, t0, dur, imgs, names=()):
    """1-3 portraits side by side"""
def zzr_quota_chart(ctx, t0, dur, points):
    """a line chart over time"""
TEMPLATES = [zzr_quota_title_card, zzr_quota_question_card, zzr_quota_quote_card, zzr_quota_chapter_title, zzr_quota_routes,
             zzr_quota_globe, zzr_quota_panels, zzr_quota_portraits, zzr_quota_chart]
STYLE = {"name": "ZZR Quota", "niche": "test", "formats": ["long"], "shot_len": "3-5", "plan": {"burns": 0},
 "planner": "STYLE: ZZR QUOTA (test)\\n- Full-screen pages:\\n"
            '  {{"type":"zzr_quota_title_card","text":"<WORDS>"}} the turn line\\n'
            '  {{"type":"zzr_quota_question_card","text":"<QUESTION>"}} a question\\n'
            '  {{"type":"zzr_quota_quote_card","text":"<QUOTE>"}} a quote read out\\n'
            '  {{"type":"zzr_quota_chapter_title","title":"<CHAPTER>"}} at every chapter\\n'
            '  {{"type":"zzr_quota_portraits","imgs":[[path,"Name"],[path,"Name"]]}} 2-3 people introduced together\\n'
            '  {{"type":"zzr_quota_globe","center":[-80.1,26.7],"span":20}} where it is - every 2 min at most\\n'
            '  {{"type":"zzr_quota_panels","center":"<the photo>","left":"<text>"}} two things compared\\n'
            '  {{"type":"zzr_quota_chart","points":[["12:20",41000]]}} a value over time - every 60-90 s at most\\n'
            "- zzr_quota_routes(lit=[countries], center, span, routes=[[(lon,lat),(lon,lat)]]): who went where, every 2 min at most\\n"}
'''
BREAKDOWN = """# BREAKDOWN - ZZQ
## Rhythm
- measured: 10 shots
## Devices (each STYLE device: ...)
- route map (zzq_probe_routemap; ft_map builds it too) - 30, 128, 145, 430, 600, 960, 1100 s: where the flight went
- time jump (zzq_probe_timejump) - 60, 260, 800 s: the story jumps
- headline label (zzq_probe_label) - 10, 300, 900 s: names
## Transitions
- 12, 14, 99 s: never counted (another section)
"""
SID3 = "zzb_reel"                                     # a 3rd reaped style: a BASE FOOTAGE TEMPLATE on every footage shot (bug mwignjkx)
THEME3_PY = '''
THEME = {"accent": "#C8A24A", "css": ""}
def zzb_reel_shot(ctx, t0, dur, bg=None, trans="cut", tv=False, credit=""):
    """a footage / photo shot full frame"""
def zzb_reel_grade(ctx, t0, dur, bg=None, mode="warm"):
    """the archive look"""
def zzb_reel_label(ctx, t0, dur, text, x=26, y=22):
    """headline label over the picture"""
def zzb_reel_sub(ctx, t0, dur, bg=None, text=""):
    """a footage shot full frame with the line as a subtitle bar"""
def zzb_reel_inset(ctx, t0, dur, src=None, credit=""):
    """the clip in a framed card over a blurred copy of itself"""
def zzb_reel_map(ctx, t0, dur, center, span, route=()):
    """light minimal map: center [lon, lat], span (degrees wide); route [[lon, lat], ...]"""
def zzb_reel_chart(ctx, t0, dur, points, title=""):
    """a value over time"""
TEMPLATES = [zzb_reel_shot, zzb_reel_grade, zzb_reel_label, zzb_reel_sub, zzb_reel_inset, zzb_reel_map, zzb_reel_chart]
STYLE = {"name": "ZZB Reel", "niche": "test", "formats": ["long"], "shot_len": "3-5", "plan": {"burns": 0},
 "planner": "STYLE: ZZB REEL (test)\\n"
            '- On EVERY footage / photo shot: {{"type":"zzb_reel_shot","trans":"cut","tv":true,"credit":"<SOURCE>"}} - the old-TV '
            'frame, dissolves ("trans":"dissolve"), blur-ins ("trans":"blur")\\n'
            '- {{"type":"zzb_reel_grade","mode":"warm"}} on archive clips\\n'
            '- {{"type":"zzb_reel_label","text":"<2-4 WORDS>"}} names what is on screen; {{"type":"zzb_reel_sub","text":"<the line>"}} '
            'a subtitle bar\\n'
            '- {{"type":"zzb_reel_inset","credit":"<SOURCE>"}} evidence, framed; {{"type":"zzb_reel_map","center":[lon,lat],'
            '"span":<deg>}} where it went; {{"type":"zzb_reel_chart","points":[["2019",3],["2024",9]]}} a value over time\\n'}
'''
DEVICES3 = {"minutes": 10, "devices": [
    {"name": "footage shot", "template": "zzb_reel_shot", "count": 150},   # the reaper listed it as a device: never a quota device
    {"name": "headline label", "template": "zzb_reel_label", "count": 20},
    {"name": "subtitle bar", "template": "zzb_reel_sub", "count": 10},
    {"name": "framed evidence", "template": "zzb_reel_inset", "count": 6},
    {"name": "route map", "template": "zzb_reel_map", "count": 4},
    {"name": "value chart", "template": "zzb_reel_chart", "count": 2}],
    "helpers": {"zzb_reel_grade": "the base shot every archive clip runs through (no device of its own)"}}
SID4 = "zzd_crt"                                      # a 4th reaped style (2026-11-15, the fix's review): a base footage template
THEME4_PY = '''                                        # with a caption word inside its name, a zoom device, an old-TV frame
THEME = {"accent": "#7FD1B9", "css": ""}
def zzd_crt_scanlines(ctx, t0, dur, bg=None, trans="cut", tv=False, credit=""):
    """a footage / photo shot full frame"""
def zzd_crt_punchin(ctx, t0, dur, src=None, bw=False, punch=(), shake=()):
    """one footage cut, full frame, with hard punch-ins on the beat"""
def zzd_crt_tv(ctx, t0, dur, bg=None, trans="cut", credit=""):
    """the old-TV frame: a rounded bezel, scanlines, dissolves or blur-ins between shots, the source in the corner"""
def zzd_crt_zoom(ctx, t0, dur, bg=None, x=0.5, y=0.5, scale=1.6):
    """a hard punch-in on one detail of the picture (x, y)"""
def zzd_crt_map(ctx, t0, dur, center, span, route=()):
    """light minimal map: center [lon, lat], span (degrees wide); route [[lon, lat], ...]"""
def zzd_crt_chart(ctx, t0, dur, points, title=""):
    """a value over time"""
def zzd_crt_label(ctx, t0, dur, text, x=26, y=22):
    """headline label over the picture"""
TEMPLATES = [zzd_crt_scanlines, zzd_crt_punchin, zzd_crt_tv, zzd_crt_zoom, zzd_crt_map, zzd_crt_chart, zzd_crt_label]
STYLE = {"name": "ZZD CRT", "niche": "test", "formats": ["long"], "shot_len": "3-5", "plan": {"burns": 0},
 "planner": "STYLE: ZZD CRT (test)\\n"
            '- On EVERY footage / photo shot: {{"type":"zzd_crt_scanlines","trans":"cut","tv":true,"credit":"<SOURCE>"}} - the CRT '
            'look\\n'
            '- {{"type":"zzd_crt_zoom","x":<0-1>,"y":<0-1>}} a punch-in where the line names a small detail\\n'
            '- {{"type":"zzd_crt_map","center":[lon,lat],"span":<deg>}} where it went; {{"type":"zzd_crt_chart",'
            '"points":[["2019",3],["2024",9]]}} a value over time\\n'
            '- {{"type":"zzd_crt_label","text":"<2-4 WORDS>"}} names what is on screen\\n'}
'''
TMP = tempfile.mkdtemp(prefix="gq_selftest_")
saved = U.DIR, U.PACK
try:
    U.DIR, U.PACK = os.path.join(TMP, "user_styles"), os.path.join(TMP, "pack")
    d = os.path.join(U.DIR, SID)
    os.makedirs(os.path.join(d, "research"))
    open(os.path.join(d, "theme.py"), "w", encoding="utf-8").write(THEME_PY)
    json.dump({"id": SID, "name": "ZZQ Probe", "niche": "test", "status": "ready", "created": 1, "files": []},
              open(os.path.join(d, "request.json"), "w"))
    json.dump(DEVICES, open(os.path.join(d, "research", "devices.json"), "w"))
    open(os.path.join(d, "research", "BREAKDOWN.md"), "w", encoding="utf-8").write(BREAKDOWN)
    json.dump({"rhythm": {"combined": {"span_s": 1200.0}}}, open(os.path.join(d, "research", "channel_style.json"), "w"))
    d2 = os.path.join(U.DIR, SID2)
    os.makedirs(d2)
    open(os.path.join(d2, "theme.py"), "w", encoding="utf-8").write(THEME2_PY)
    json.dump({"id": SID2, "name": "ZZR Quota", "niche": "test", "status": "ready", "created": 1, "files": []},
              open(os.path.join(d2, "request.json"), "w"))
    d3 = os.path.join(U.DIR, SID3)
    os.makedirs(os.path.join(d3, "research"))
    open(os.path.join(d3, "theme.py"), "w", encoding="utf-8").write(THEME3_PY)
    json.dump({"id": SID3, "name": "ZZB Reel", "niche": "test", "status": "ready", "created": 1, "files": []},
              open(os.path.join(d3, "request.json"), "w"))
    json.dump(DEVICES3, open(os.path.join(d3, "research", "devices.json"), "w"))
    d4 = os.path.join(U.DIR, SID4)
    os.makedirs(d4)
    open(os.path.join(d4, "theme.py"), "w", encoding="utf-8").write(THEME4_PY)
    json.dump({"id": SID4, "name": "ZZD CRT", "niche": "test", "status": "ready", "created": 1, "files": []},
              open(os.path.join(d4, "request.json"), "w"))
    U.register(M)
    st = S.get(SID)
    ok(st is not None and st.get("user") and PG._style_tpl(st, "zzq_probe_routemap"), "the test style is a reaped style the planner knows")

    # ---- the classifier: signature vs plain caption
    full = PA._full_names(st)
    cls = {n: PA.device_class(n, st, full) for n in PA.style_templates(st)}
    ok(PA.style_templates(st) == ["zzq_probe_label", "zzq_probe_lowline", "zzq_probe_boxes", "zzq_probe_numtag", "zzq_probe_routemap",
                                  "zzq_probe_altchart", "zzq_probe_timejump", "zzq_probe_doc", "zzq_probe_nameplate"],
       f"style_templates: the templates the notes name, in order ({PA.style_templates(st)})")
    ok(full == {"zzq_probe_routemap", "zzq_probe_altchart", "zzq_probe_timejump", "zzq_probe_doc", "zzq_probe_nameplate"},
       f"the notes' full-screen section ({sorted(full)})")
    ok([n for n, c in cls.items() if c == "cap"] == ["zzq_probe_label", "zzq_probe_lowline", "zzq_probe_boxes"],
       f"plain captions: the label, the low line, two text boxes; the rest signature ({cls})")
    ok(PA.device_class("zzq_probe_label", st, full, {"zzq_probe_label": False}) == "sig"
       and PA.device_class("zzq_probe_numtag", st, full, {"zzq_probe_numtag": True}) == "cap",
       "the style's own say (devices.json \"caption\") wins over the name")
    cat = {n: PA.device_class(n, S.get("flighttest"), PA._full_names(S.get("flighttest")))
           for n in ("ft_kicker", "ft_punch", "ft_note", "ft_chapter", "ft_map", "ft_quote", "ft_timeline", "ft_question", "ft_polaroids",
                     "ft_bignum", "ft_inset")}
    ok([n for n, c in cat.items() if c == "cap"] == ["ft_kicker", "ft_punch", "ft_note", "ft_quote", "ft_question"]
       and cat["ft_chapter"] == "other",
       f"a catalog style (Flight Test): stamps / punch words / notes / a quote / a question card are captions, the chapter card "
       f"structure (other), its stages signature ({cat})")
    dd = {n: PA.device_class(n, S.get("deepdive"), PA._full_names(S.get("deepdive")))
          for n in ("country_map", "chapter_line", "glass_stat", "corner_tag", "serif_kicker", "pill_label", "callout_label", "article_card")}
    ok(dd == {"country_map": "sig", "chapter_line": "other", "glass_stat": "sig", "corner_tag": "cap", "serif_kicker": "cap",
              "pill_label": "cap", "callout_label": "sig", "article_card": "sig"}, f"Deep Dive's templates ({dd})")
    # F3: a text-only stage is a caption (a text card in the style's dress), a chapter card is structure - never the minimum
    st2 = S.get(SID2)
    f2 = PA._full_names(st2)
    c2 = {n: PA.device_class(n, st2, f2) for n in ("zzr_quota_title_card", "zzr_quota_question_card", "zzr_quota_quote_card",
                                                    "zzr_quota_chapter_title", "zzr_quota_chart", "zzr_quota_routes")}
    ok(c2 == {"zzr_quota_title_card": "cap", "zzr_quota_question_card": "cap", "zzr_quota_quote_card": "cap",
              "zzr_quota_chapter_title": "other", "zzr_quota_chart": "sig", "zzr_quota_routes": "sig"},
       f"text-only stages (title / question / quote cards) are captions, a chapter title other ({c2})")
    ok(PA.device_class("quote_type", S.get("documentary"), set()) == "cap" and PA.device_class("chapter_word", S.get("discovery"), set()) == "other"
       and PA.device_class("ft_define", S.get("flighttest"), set()) == "cap",
       "the catalog's quote_type / ft_define are captions, chapter_word structure")
    ok(PA.device_class("zzr_quota_title_card", st2, f2, None, (), {"zzr_quota_title_card"}) == "sig"
       and PA.device_class("zzr_quota_title_card", st2, f2, {"zzr_quota_title_card": False}) == "sig",
       "...unless the reaper measured it on the reference (devices.json) or marked it caption: false")
    ok(PA.gquota(S.get("discovery")) is None,
       "Discovery (its only template is chapter_word, 'every 60-90 s'): no quota - a 60 s sample is never told 'at least 2'")

    # ---- the measured counts
    m = PA.measured(st)
    ok(m and m["minutes"] == 20.0, f"the reference minutes: channel_style.json's analysed span (1200 s = 20 min) ({m and m['minutes']})")
    ok(m["count"]["zzq_probe_routemap"] == 7 and m["count"]["zzq_probe_altchart"] == 6 and m["count"]["zzq_probe_nameplate"] == 4
       and m["count"]["zzq_probe_timejump"] == 3 and m["count"]["zzq_probe_doc"] == 2,
       f"counts: the most of BREAKDOWN's list (7 route maps), a device's own \"count\" (6), sightings of 2 devices with one template "
       f"(4 name plates), 30 / 32.5 s = one appearance ({m['count']})")
    ok(m["helper"] == {"zzq_probe_ft_inset": None, "zzq_probe_ft_kicker": "zzq_probe_timejump"},
       f"helpers: 'the same device as' -> that device, else none ({m['helper']})")
    q = PA.gquota(st)
    ok(q["source"] == "measured" and q["cap"] == ["zzq_probe_label", "zzq_probe_lowline", "zzq_probe_boxes"]
       and "zzq_probe_label" not in q["count"] and abs(sum(q["count"].values()) / q["minutes"] - 1.2) < 1e-6
       and q["alias"] == {"zzq_probe_ft_inset": "other", "zzq_probe_ft_kicker": "sig"},
       f"gquota: signature counts only (24 in 20 min = 1.2 a minute), captions listed, helpers aliased ({q['count']}, {q['alias']})")
    pq = PA.part_quota(q, 2.5, 22)
    ok(pq["min"] == 3 and pq["cap"] == 0.4 and abs(pq["exp"]["zzq_probe_routemap"] - 0.88) < 0.01,
       f"part_quota: the reference's pace x the part's minutes (1.2 x 2.5 = 3) ({pq})")
    ok(PA.part_quota(q, 20, 8)["min"] == 4 and PA.part_quota(q, 0.2, 3)["min"] == 1,
       "...at most half the part's shots (one graphic a shot), at least 1")
    qc = PA.gquota(S.get("flighttest"))
    ok(qc and qc["source"] == "catalog" and PA.part_quota(qc, 3, 22)["min"] == 2 and PA.part_quota(qc, 1.0, 15)["min"] == 1
       and PA.part_quota(qc, 5, 40)["min"] == 4,
       "a catalog style (no measured counts): about 0.8 signature devices a minute of the part - 2 in 3 min, 1 in a 60 s sample, "
       "4 in 5 min (before: 2 whatever the length)")
    q2 = PA.gquota(st2)
    ok(q2 and q2["sig"] == ["zzr_quota_globe", "zzr_quota_chart", "zzr_quota_routes"] and "zzr_quota_portraits" not in q2["sig"] + q2["cap"]
       and q2["pace"].get("zzr_quota_chart") == 1.0 and q2["pace"].get("zzr_quota_globe") == 0.5,
       f"F7: a template its catalog calls 'do not use' (portraits nobody can give) is never a quota device; the style's own pace is "
       f"read ({q2 and q2['sig']}, {q2 and q2['pace']})")
    ok(PA.part_quota(q2, 1.0, 15)["min"] == 1 and PA.part_quota(q2, 0.4, 6)["min"] == 0 and PA.part_quota(q2, 3, 22)["min"] == 2,
       "the minimum never asks more than the style's own pace allows (chart every 60-90 s + globe / routes every 2 min: 1 in a "
       "60 s part, none in a 24 s part)")
    lines0 = PA._quota_lines(q2, PA.part_quota(q2, 0.4, 6), 0.4, 6, PA.gmix([], PA._classifier(st2, q2)))
    ok(any("No minimum in your part" in x for x in lines0) and not any("AT LEAST 0" in x for x in lines0),
       "...and a part the pace reaches no device in is told so (never 'AT LEAST 0')")
    gm0 = {"slug": "x", "quota": q2, "parts": [{"k": 1, "ids": [1], "quota": {"min": 0, "cap": 0.4}},
                                               {"k": 2, "ids": [2], "quota": {"min": 1, "cap": 0.4}}]}
    rep = PA._gquota_report({"shots": [{"id": 1}, {"id": 2}]}, gm0, st2)
    ok(not any("WARN g1" in x for x in rep) and any("WARN g2: none of the style's signature devices" in x for x in rep),
       "no WARN below a minimum the style's notes cannot reach; a part with a minimum still warns")
    ok(PA.gquota(S.get("consumer")) is None and PA.gquota(None) is None,
       "no quota for a style without signature templates (Consumer: overlays only) or no style")
    json.dump({**DEVICES, "minutes": 40}, open(os.path.join(d, "research", "devices.json"), "w"))
    ok(PA.measured(st)["minutes"] == 40.0, "devices.json \"minutes\" (the reaper's own) wins over channel_style.json")
    os.remove(os.path.join(d, "research", "channel_style.json"))
    json.dump(DEVICES, open(os.path.join(d, "research", "devices.json"), "w"))
    ok(PA.measured(st)["minutes"] is None and PA.gquota(st)["source"] == "catalog",
       "no reference minutes (no span, no reference file): the counts are not used - the catalog minimum")
    json.dump({"rhythm": {"combined": {"span_s": 1200.0}}}, open(os.path.join(d, "research", "channel_style.json"), "w"))

    # ---- the catalog's "do not use": a map's center [lon, lat] is no picture
    raw = PG._style_catalog(st)
    fixed = PA._coord_fix(raw, st)
    rrow = next(x for x in raw.split("\n") if x.startswith("- zzq_probe_routemap("))
    ok(PA._NOUSE not in rrow and "[pure graphic]" in rrow and "- zzq_probe_routemap(center, span" in rrow and fixed == raw,
       "plan_gemini's catalog itself calls the route map a pure graphic (its center [lon, lat] is a coordinate, 0c2f381) - "
       "_coord_fix has nothing left to change there")
    syn = "- zzq_probe_routemap(center, span, route=(), places=(), caption=None) " + PA._NOUSE + " light minimal map"
    ok("[pure graphic]" in PA._coord_fix(syn, st) and PA._NOUSE not in PA._coord_fix(syn, st),
       "_coord_fix on a 'do not use' row made elsewhere: the same rule (plan_gemini._coord_keys) relabels it")
    cat2 = PG._style_catalog(st2)
    row2 = lambda n: next(x for x in cat2.split("\n") if x.startswith(f"- {n}("))
    ok(PA._NOUSE in row2("zzr_quota_portraits") and PA._NOUSE in row2("zzr_quota_panels") and "[pure graphic]" in row2("zzr_quota_globe")
       and "[pure graphic]" in row2("zzr_quota_routes"),
       "F5: only a map's center is a coordinate, read from THIS template's own example / line / doc / code: a picture list "
       "(\"imgs\":[[path, \"Name\"]]) and a panel's photo 'center' stay 'do not use' even when another template's example holds "
       "\"center\":[-80.1, 26.7]; a WarTech-style map (routes=[[(lon,lat)...]], its code reads center[0] as lon) is offered")
    def zzq_cmp(ctx, t0, dur, center, left):
        """two panels and a picture in the middle"""
    M.zzq_cmp = zzq_cmp
    ok(PA._coord_fix("- zzq_cmp(center, left) " + PA._NOUSE + " x", {"planner": "{{\"type\":\"zzq_cmp\",\"center\":\"media:4\"}}"})
       .count(PA._NOUSE) == 1, "...a template whose center is a picture keeps its 'do not use'")

    # ---- the prompt's block, on a small video
    P = os.path.join(TMP, "projects", "gq")
    os.makedirs(P)
    os.chdir(TMP)
    words, t = [], 0.0
    for i in range(240):
        for w in (f"Line {i} says something about the route." if i % 7 else "The jet flew from Austin to Florida.").split():
            words.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.35
        t += 0.3
    json.dump({"duration": round(t, 2), "words": words}, open(os.path.join(P, "words.json"), "w"))
    sents = PG.sentences(words)
    shots = [{"id": i + 1, "start": s["s"] if i else 0.0, "kind": "video", "queries": ["a", "b", "c"], "must_show": "x", "overlays": []}
             for i, s in enumerate(sents[::2])]
    for s in shots[:12]:
        s["template"] = {"type": "zzq_probe_label", "text": "A LABEL"}
    shots[0]["overlays"] = [{"type": "lower_third", "at": 1, "at_word": "Line", "kicker": "K", "text": "a caption"}]
    plan = {"style": SID, "shots": shots, "subject": ""}
    json.dump(plan, open(os.path.join(P, "plan.json"), "w"))
    json.dump({"options": {"style": SID}}, open(os.path.join(P, "job.json"), "w"))
    made, out = quiet(PA.graphics, "gq")
    gm = json.load(open(os.path.join(P, "plan_parts", "gmeta.json"), encoding="utf-8"))
    g1 = open(os.path.join(P, "plan_parts", "g1.prompt.md"), encoding="utf-8").read()
    p1 = gm["parts"][0]
    ok(gm["quota"]["source"] == "measured" and all(p.get("quota", {}).get("min") >= 1 for p in gm["parts"]),
       "gmeta.json carries the style's quota and every part's minimum")
    ok("## Device quota" in g1 and f"AT LEAST {p1['quota']['min']} signature devices" in g1 and "at most 40%" in g1
       and "Measured on the style's reference: 24 of them in 20.0 min (1.2 a minute)" in g1 and "route map (zzq_probe_routemap) 7" in g1,
       "the graphics prompt: the minimum, the measured pace and mix, the caption share")
    ok("PLAIN CAPTIONS (zzq_probe_label, zzq_probe_lowline, zzq_probe_boxes, lower_third, tag)" in g1
       and "Now in your part: 0 signature" in g1 and "zzq_probe_label" in g1.split("Now in your part:")[1].split("\n")[0],
       "...the caption devices named (its templates + the caption overlays it offers) and the part's mix now")
    ok("[pure graphic]" in next(x for x in g1.split("\n") if x.startswith("- zzq_probe_routemap(")),
       "the route map is offered (no 'do not use')")
    ok("[graphics] quota: the style's signature devices" in out and "at the reference's pace" in out and "g1 >= " in out,
       "split prints the quota line")
    cat_p = PA._gprompt("x", {"k": 1, "t0": 0, "t1": 120}, 2, [], S.get("flighttest"), "x", "", [], [], [],
                        quota=(qc, PA.part_quota(qc, 2, 20)))
    ok("AT LEAST 2 signature devices in your part" in cat_p and "Measured" not in cat_p, "a catalog style's prompt: at least 2, no measured line")
    ok("## Device quota" not in PA._gprompt("x", {"k": 1, "t0": 0, "t1": 120}, 2, [], S.get("consumer"), "x", "", [], [], []),
       "no quota block without a quota (Consumer, old callers)")

    # ---- graphics-merge: each part's mix, WARN on a part with none of the signature devices
    rows = {p["k"]: [] for p in gm["parts"]}
    first = gm["parts"][0]["ids"]
    rows[1] = [{"id": first[1], "template": {"type": "zzq_probe_routemap", "center": [-97.7, 30.2], "span": 20,
                                             "route": [[-97.7, 30.2], [-80.1, 26.7]]}},
               {"id": first[2], "template": {"type": "zzq_probe_timejump", "text": "6 MONTHS LATER"}},
               {"id": first[3], "template": {"type": "zzq_probe_ft_inset", "kicker": "OLD"}}]
    for k, r in rows.items():
        json.dump({"shots": r}, open(os.path.join(P, "plan_parts", f"g{k}.json"), "w"))
    logs = []
    pl = PA.graphics_merge("gq", log=logs.append)
    mix1 = next(x for x in logs if x.startswith("[graphics] g1 mix:"))
    ok(pl is not None and "2 signature (zzq_probe_routemap 1, zzq_probe_timejump 1)" in mix1 and "other (zzq_probe_ft_inset 1" in mix1
       and "quota: >= " in mix1, f"graphics-merge prints each part's device mix; a helper the reference never shows is 'other' ({mix1})")
    w2 = [x for x in logs if x.startswith("[graphics] WARN g2:")]
    ok(w2 and "none of the style's signature devices" in w2[0] and "plan_parts/g2.prompt.md" in w2[0] and "studio.mapping map gq" in w2[0],
       f"a part with none of the signature devices: WARN, with what to do ({w2[:1]})")
    ok(any(x.startswith("[graphics] WARN g1:") and "its minimum is" in x for x in logs) or p1["quota"]["min"] <= 2,
       "a part under its minimum: WARN")
    ok(any(x.startswith("[graphics] the whole video:") for x in logs), "the whole video's mix")
    gmk = json.load(open(os.path.join(P, "plan_parts", "gmerged.json"), encoding="utf-8"))
    ok(gmk["made"] == gm["made"] and gmk["parts"] == [p["k"] for p in gm["parts"]],
       "plan_parts/gmerged.json: which parts of THIS split are merged (studio.mapping builds on it)")
    logs = []
    PA.graphics_merge("gq", log=logs.append)
    ok(any("nothing to change" in x for x in logs) and any(x.startswith("[graphics] g1 mix:") for x in logs),
       "graphics-merge again: nothing to change, the mix still printed")
    old_gm = dict(gm); old_gm.pop("quota"); [p.pop("quota", None) for p in old_gm["parts"]]
    lines = PA._gquota_report(pl, {**old_gm, "slug": "gq"}, st)
    ok(any(x.startswith("[graphics] g2 mix:") for x in lines) and any("WARN g2: none" in x for x in lines),
       "a split from before the quota: the mix from the style's lists now, the WARN too")
    quiet(PA.graphics, "gq")
    ok(not os.path.exists(os.path.join(P, "plan_parts", "gmerged.json")), "a new graphics split drops the old merge mark")

    # ---- THE BASE FOOTAGE TEMPLATE (2026-11-15, bug mwignjkx): a member's reaped <id>_shot(bg, trans, tv, credit) - "a footage /
    # photo shot full frame", on every footage shot - fell through device_class to "cap": the caption quota WARNed on 10 of 12 parts
    # and the graphics agents removed it from 142 shots (the old-TV frame, the dissolves, the blur-ins)
    BASES = getattr(PA, "base_templates", lambda s_: [])
    st3 = S.get(SID3)
    f3, m3 = PA._full_names(st3), PA.measured(st3) or {}
    c3 = {n: PA.device_class(n, st3, f3, m3.get("caption"), PA._prefixes(), set(m3.get("name") or ())) for n in PA.style_templates(st3)}
    ok(c3 == {"zzb_reel_shot": "base", "zzb_reel_grade": "base", "zzb_reel_label": "cap", "zzb_reel_sub": "cap", "zzb_reel_inset": "sig",
              "zzb_reel_map": "sig", "zzb_reel_chart": "sig"},
       f"a reaped style's base shot template (bg / trans / tv / credit, its doc 'a footage / photo shot full frame', its notes 'On "
       f"EVERY footage / photo shot') and the helper its devices.json calls the base shot are 'base' - neither signature nor caption; "
       f"a subtitle bar that takes the footage stays a caption, a framed clip card / map / chart signature ({c3})")
    ok(BASES(st3) == ["zzb_reel_shot", "zzb_reel_grade"], f"base_templates: the style's base footage templates in its notes' order "
                                                          f"({BASES(st3)})")
    alone = {**st3, "planner": st3["planner"].replace("On EVERY footage / photo shot: ", "")}
    ok(PA.device_class("zzb_reel_shot", alone, f3) == "base",
       "...its doc alone ('a footage / photo shot full frame') makes it the base when the notes do not say 'every footage shot'")
    json.dump({**DEVICES3, "devices": [dict(DEVICES3["devices"][0], base=False)] + DEVICES3["devices"][1:]},
              open(os.path.join(d3, "research", "devices.json"), "w"))
    ok(PA.device_class("zzb_reel_shot", st3, f3) == "cap" and PA.device_class("zzb_reel_grade", st3, f3) == "base",
       "...devices.json's \"base\": false is the reaper's say (the template is classed as before)")
    json.dump(DEVICES3, open(os.path.join(d3, "research", "devices.json"), "w"))
    q3 = PA.gquota(st3) or {}
    ok(q3.get("base") == ["zzb_reel_shot", "zzb_reel_grade"] and q3.get("sig") == ["zzb_reel_inset", "zzb_reel_map", "zzb_reel_chart"]
       and q3.get("cap") == ["zzb_reel_label", "zzb_reel_sub"] and "zzb_reel_shot" not in (q3.get("count") or {})
       and q3.get("source") == "measured",
       f"gquota lists the base templates apart - never a signature device (devices.json counted it 150 times: not in the pace) nor a "
       f"caption ({ {k: q3.get(k) for k in ('sig', 'cap', 'base', 'count')} })")
    sh3 = [{"id": i, "start": float(i), "kind": "video", "template": {"type": "zzb_reel_shot", "trans": "cut"}} for i in range(1, 13)]
    sh3[1]["template"] = {"type": "zzb_reel_map", "center": [-97.7, 30.2], "span": 20}
    sh3[5]["template"] = {"type": "zzb_reel_chart", "points": [["2019", 3]]}
    sh3[8]["template"] = {"type": "zzb_reel_label", "text": "A LABEL"}
    sh3[10]["template"] = {"type": "zzb_reel_grade"}
    gm3 = {"slug": "zb", "quota": q3, "parts": [{"k": 1, "ids": list(range(1, 13)), "quota": {"min": 2, "cap": 0.4}}]}
    rep3 = PA._gquota_report({"shots": sh3}, gm3, st3)
    ok(not any("WARN" in x for x in rep3) and any("base footage template on 9 shots" in x and "= 33% of 3" in x for x in rep3),
       f"a plan with the base template on every footage shot passes the quota with no WARN (1 caption of 3 graphics; the 9 base "
       f"shots never counted) ({rep3[:1]})")
    old3 = dict(q3, cap=list(q3.get("cap") or []) + ["zzb_reel_shot"], alias={"zzb_reel_grade": "other"})
    old3.pop("base", None)
    rep3o = PA._gquota_report({"shots": sh3}, dict(gm3, quota=old3), st3)
    ok(not any("WARN" in x for x in rep3o),
       f"...also on a split made before the fix (its gmeta quota lists the base template as a caption: 75% captions, WARN) ({rep3o[:2]})")
    L3 = PA._quota_lines(q3, PA.part_quota(q3, 2.0, 12) if q3 else None, 2.0, 12, PA.gmix(sh3, PA._classifier(st3, q3)))
    capl = next((x for x in L3 if x.startswith("- PLAIN CAPTIONS")), "")
    ok(any(x.startswith("- BASE FOOTAGE TEMPLATES (zzb_reel_shot, zzb_reel_grade)") and "never counted" in x and "never remove" in x
           for x in L3) and "zzb_reel_shot" not in capl and "zzb_reel_label" in capl,
       f"the graphics prompt's quota block names the base templates apart - never counted, never removed - and never among the "
       f"plain captions ({[x[:100] for x in L3 if 'BASE' in x or 'PLAIN' in x]})")
    P3 = os.path.join(TMP, "projects", "zb")
    os.makedirs(P3)
    w3, t = [], 0.0
    for i in range(60):
        for w in f"Line {i} says something about the old reel.".split():
            w3.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.35
        t += 0.3
    json.dump({"duration": round(t, 2), "words": w3}, open(os.path.join(P3, "words.json"), "w"))
    BASE_TP = {"type": "zzb_reel_shot", "trans": "dissolve", "tv": True, "credit": "ARCHIVE"}
    pshots = [{"id": i + 1, "start": s["s"] if i else 0.0, "kind": "image" if i % 9 == 4 else "video", "queries": ["a", "b", "c"],
               "must_show": "x", "overlays": [], "template": dict(BASE_TP)} for i, s in enumerate(PG.sentences(w3)[::2])]
    pshots[2]["template"] = {"type": "zzb_reel_label", "text": "A LABEL"}
    pshots[4]["template"] = {"type": "zzb_reel_grade", "mode": "warm"}
    json.dump({"style": SID3, "shots": pshots, "subject": ""}, open(os.path.join(P3, "plan.json"), "w"))
    json.dump({"options": {"style": SID3}}, open(os.path.join(P3, "job.json"), "w"))
    quiet(PA.graphics, "zb")
    gmz = json.load(open(os.path.join(P3, "plan_parts", "gmeta.json"), encoding="utf-8"))
    gpz = open(os.path.join(P3, "plan_parts", "g1.prompt.md"), encoding="utf-8").read()
    ok((gmz.get("quota") or {}).get("base") == ["zzb_reel_shot", "zzb_reel_grade"]
       and "- BASE FOOTAGE TEMPLATES (zzb_reel_shot, zzb_reel_grade)" in gpz,
       "the split: gmeta.json's quota lists the base templates and every part's prompt names them")
    idz = gmz["parts"][0]["ids"]
    rz = [{"id": idz[0], "template": None}, {"id": idz[1], "template": None, "overlays": []}, {"id": idz[2], "template": None},
          {"id": idz[3], "template": {"type": "zzb_reel_map", "center": [-97.7, 30.2], "span": 20}}, {"id": idz[4], "template": None},
          {"id": idz[5], "template": {"type": "zzb_reel_label", "text": "OLD REEL"}}]
    for p in gmz["parts"]:
        json.dump({"shots": rz if p["k"] == 1 else []}, open(os.path.join(P3, "plan_parts", f"g{p['k']}.json"), "w"))
    lgz = []
    plz = PA.graphics_merge("zb", log=lgz.append)
    byz = {s["id"]: s for s in (plz or {}).get("shots") or []}
    tpz = lambda i: ((byz.get(i) or {}).get("template") or {}).get("type")
    ok(plz is not None and tpz(idz[0]) == "zzb_reel_shot" and tpz(idz[1]) == "zzb_reel_shot" and tpz(idz[4]) == "zzb_reel_grade"
       and byz[idz[0]]["template"] == BASE_TP and any("base footage template zzb_reel_shot kept" in x for x in lgz),
       f"an agent answer that drops the base template (\"template\": null) gets it back: the merge keeps it as it was, the row's "
       f"overlays still apply ({[tpz(i) for i in idz[:6]]}; {[x for x in lgz if 'base footage' in x][:1]})")
    ok(tpz(idz[2]) is None and tpz(idz[3]) == "zzb_reel_map" and tpz(idz[5]) == "zzb_reel_label",
       "...a caption still goes on \"template\": null; a device or a caption an agent puts there still replaces the base template")
    pdz = os.path.join(P3, "plan_parts")

    def zb_edit(fn):
        """a hand edit of the zb project's plan.json (Claude's own, for the member)"""
        cur = json.load(open(os.path.join(P3, "plan.json"), encoding="utf-8"))
        fn(cur)
        json.dump(cur, open(os.path.join(P3, "plan.json"), "w"))

    def zb_off(*ids):
        """the template taken off these shots (an older merge's strip, or the member's own edit)"""
        zb_edit(lambda p_: [s.pop("template", None) for s in p_["shots"] if s["id"] in ids])
    old_mark = lambda: json.dump({"made": gmz["made"], "parts": [p["k"] for p in gmz["parts"]], "at": 1.0},
                                 open(os.path.join(pdz, "gmerged.json"), "w"))   # (the merge mark as the code before the fix wrote it)
    gone = list(idz[6:9])                             # the member's case: an OLDER merge (before the fix) applied its agent's
    zb_off(*gone)                                     # "template": null on these shots - its rows are still in g1.json, the plan
    json.dump({"shots": rz + [{"id": i, "template": None} for i in gone]}, open(os.path.join(pdz, "g1.json"), "w"))   # lost the
    old_mark()                                        # template, the merge mark has no "base" (2026-11-15 review: before, the test
    lgz = []                                          # popped templates no row names - what a hand edit looks like)
    plz = PA.graphics_merge("zb", log=lgz.append)
    byz = {s["id"]: s for s in (plz or {}).get("shots") or []}
    ok(plz is not None and len(gone) == 3 and all(tpz(i) == "zzb_reel_shot" for i in gone) and byz[gone[0]]["template"] == BASE_TP
       and sum("put back" in x for x in lgz) == 3 and tpz(idz[2]) is None and tpz(idz[3]) == "zzb_reel_map",
       f"a plan an older merge stripped (the member's 142 shots, its agent's \"template\": null rows still in g1.json): graphics-merge "
       f"puts the base template back from plan_parts/plan.before_graphics.json on each footage shot a row stripped; the removed "
       f"caption and the device stay as they are ({[tpz(i) for i in gone]}, {[x for x in lgz if 'put back' in x][:1]})")
    # (2026-11-15 review) a base template taken off a shot AFTER that - the member's "no TV frame on these 2 shots", a review that
    # hands a shot back with no template - is a choice: no later graphics-merge of the split puts it back (it did at every one: the
    # counter video's studio.mapping merge, an agent run again after a WARN, "graphics-merge again" after rushes / review)
    zb_off(idz[6], idz[10])                           # (idz[6]: a row stripped it once; idz[10]: no row names it)
    lgz = []
    plz = PA.graphics_merge("zb", log=lgz.append)
    byz = {s["id"]: s for s in (plz or {}).get("shots") or []}
    ok(plz is not None and tpz(idz[6]) is None and tpz(idz[10]) is None and tpz(idz[7]) == "zzb_reel_shot"
       and not any("put back" in x for x in lgz),
       f"...a base template the member took off later stays off at the next graphics-merge: only a part's first merge since the "
       f"fix puts back what its agents' rows stripped ({[tpz(i) for i in (idz[6], idz[10])]}, "
       f"{[x for x in lgz if 'put back' in x][:1]})")
    from studio import mapping as MP
    json.dump({"slug": "zb", "style": SID3, "made": 1.0, "rows": 1, "parts": [{"k": 1, "ids": list(idz), "shots": len(idz)}]},
              open(os.path.join(pdz, "mapmeta.json"), "w"))
    json.dump({"shots": [{"id": idz[12], "template": {"type": "zzb_reel_map", "center": [-80.1, 26.7], "span": 12},
                          "why": "1:02 MAP"}]}, open(os.path.join(pdz, "map_1.json"), "w"))
    lgz = []
    plz, _ = quiet(MP.merge, "zb", log=lgz.append)
    byz = {s["id"]: s for s in (plz or {}).get("shots") or []}
    ok(plz is not None and tpz(idz[12]) == "zzb_reel_map" and tpz(idz[6]) is None and tpz(idz[10]) is None
       and os.path.exists(os.path.join(pdz, "g1.first.json")) and not any("put back" in x for x in lgz),
       f"...nor a counter video's studio.mapping merge (its map row applied; the first pass kept as g1.first.json) "
       f"({[tpz(i) for i in (idz[6], idz[10], idz[12])]}, {[x for x in lgz if 'put back' in x][:1]})")
    zb_edit(lambda p_: [s.update(template=dict(BASE_TP)) for s in p_["shots"] if s["id"] == idz[6]])
    zb_off(idz[7])                                    # an older merge stripped idz[7]; the split's first pass waits in g1.first.json
    json.dump({"shots": []}, open(os.path.join(pdz, "g1.json"), "w"))   # (studio.mapping: a merged part's g1.json holds no rows)
    old_mark()
    lgz = []
    plz = PA.graphics_merge("zb", log=lgz.append)
    byz = {s["id"]: s for s in (plz or {}).get("shots") or []}
    ok(plz is not None and tpz(idz[7]) == "zzb_reel_shot" and tpz(idz[10]) is None and sum("put back" in x for x in lgz) == 1,
       f"...the first pass studio.mapping keeps (g1.first.json) proves an agent's strip too; a shot no row names stays as it is "
       f"({[tpz(i) for i in (idz[7], idz[10])]}, {[x for x in lgz if 'put back' in x]})")
    # (2026-11-15 review) never into a plan the split no longer matches: re-planned in another style, or a shot with another window
    zb_edit(lambda p_: p_.update(style="documentary"))
    zb_off(idz[8])
    old_mark()
    lgz = []
    plz = PA.graphics_merge("zb", log=lgz.append)
    byz = {s["id"]: s for s in (plz or {}).get("shots") or []}
    ok(plz is not None and tpz(idz[8]) is None and not any("put back" in x for x in lgz),
       f"a plan re-planned in another style since the split (a late agent of the old split merged): the old style's base template "
       f"is never written into it ({tpz(idz[8])}, {[x for x in lgz if 'put back' in x][:1]})")
    zb_edit(lambda p_: (p_.update(style=SID3), p_.update(shots=[s for s in p_["shots"] if s["id"] != idz[9]])))
    zb_off(idz[7])
    old_mark()
    lgz = []
    plz = PA.graphics_merge("zb", log=lgz.append)
    byz = {s["id"]: s for s in (plz or {}).get("shots") or []}
    ok(plz is not None and tpz(idz[8]) is None and tpz(idz[7]) == "zzb_reel_shot" and sum("put back" in x for x in lgz) == 1,
       f"...nor on a shot whose window changed since the split (the shot after it went: it ends elsewhere - the test the agents' "
       f"rows get); a shot that kept its window gets it back ({[tpz(i) for i in (idz[7], idz[8])]}, "
       f"{[x for x in lgz if 'put back' in x]})")

    # ---- (2026-11-15 review) a split made BEFORE the fix: its quota lists the base template as a signature device (Red Protocol's
    # red_protocol_footage) or a caption, with no "base" - and its prompts say so: running its agent again changes nothing. The
    # WARN names only today's signature devices, counts the minimum as a new split would, and asks for a new split
    olds = dict(q3, sig=list(q3.get("sig") or []) + ["zzb_reel_shot"])
    olds.pop("base", None)
    sh3s = [{"id": i, "start": float(i), "kind": "video", "template": {"type": "zzb_reel_shot"}} for i in range(1, 13)]
    sh3s[8]["template"] = {"type": "zzb_reel_label", "text": "A LABEL"}
    rep3s = PA._gquota_report({"shots": sh3s}, {"slug": "zb", "quota": olds, "parts": [{"k": 1, "ids": list(range(1, 13)),
                                                                                        "quota": {"min": 1, "cap": 0.4}}]}, st3)
    w3s = next((x for x in rep3s if x.startswith("[graphics] WARN g1:")), "")
    ok("none of the style's signature devices (zzb_reel_inset, zzb_reel_map, zzb_reel_chart)" in w3s
       and "python -m studio.plan_agents graphics zb" in w3s and "run g1's agent again" not in w3s,
       f"an old split that counted the base template as a signature device: the WARN never names it among the devices and asks "
       f"for a new split, not the same agent again ({w3s[:300]})")
    oldm = dict(olds, rate=dict(q3.get("rate") or {}, zzb_reel_shot=15.0), count=dict(q3.get("count") or {}, zzb_reel_shot=150))
    pqm = PA.part_quota(oldm, 2.0, 24) or {}
    sh3m = [{"id": i, "start": i * 5.0, "kind": "video", "template": {"type": "zzb_reel_shot"}} for i in range(1, 25)]
    sh3m[3]["template"] = {"type": "zzb_reel_map", "center": [-97.7, 30.2], "span": 20}
    sh3m[9]["template"] = {"type": "zzb_reel_chart", "points": [["2019", 3]]}
    sh3m[15]["template"] = {"type": "zzb_reel_inset", "credit": "ARCHIVE"}
    rep3m = PA._gquota_report({"shots": sh3m}, {"slug": "zb", "quota": oldm, "parts": [
        {"k": 1, "t0": 0.0, "t1": 120.0, "shots": 24, "ids": list(range(1, 25)), "quota": {"min": pqm.get("min"), "cap": 0.4}}]}, st3)
    ok(pqm.get("min") == 12 and not any("WARN" in x for x in rep3m) and any("quota: >= 2 signature" in x for x in rep3m),
       f"...its minimum counted again without the base template (the old split asked 12: the base template at 15 a minute; a new "
       f"split asks 2) - 3 devices pass ({pqm.get('min')}, {rep3m[:2]})")

    # ---- (2026-11-15 review) THE NOTES' WORDING must DEFINE the base ("On EVERY footage shot: <tpl>", "<tpl> is the base shot"):
    # a device whose own trigger says "any footage shot whose ...", "every other footage shot", "each archive clip that ...", "never
    # on every footage shot" is no base (glooby_test_1's zoombox went "base": out of the quota, an agent's null on it ignored)
    st4 = S.get(SID4)
    ZL = "a punch-in where the line names a small detail"
    narrow = {w: PA.device_class("zzd_crt_zoom", {**st4, "planner": st4["planner"].replace(ZL, w)}, set())
              for w in ("a punch-in on any footage shot whose line names a small detail", "a punch-in on every other footage shot",
                        "on each archive clip that shows a document up close", "never on every footage shot: only where the line names it",
                        "on all real clips whose line names a detail", "a punch-in between two shots of footage",
                        "punches into the base footage where the line names a small detail", "on any video clip of a crash, once a minute",
                        "never put a punch-in on every footage shot")}
    v1 = {**st4, "planner": st4["planner"].replace(ZL, "a punch-in on any footage shot whose line names a small detail")}
    qv1 = PA.gquota(v1) or {}
    ok(ZL in st4["planner"] and set(narrow.values()) == {"sig"} and "zzd_crt_zoom" in qv1.get("sig", [])
       and "zzd_crt_zoom" not in qv1.get("base", []) + BASES(v1),
       f"a zoom whose notes say 'any footage shot whose ...', 'every other footage shot', 'each ... clip that ...', 'never on every "
       f"footage shot' stays a signature device - never the base ({narrow}; base {qv1.get('base')})")
    TV1 = '{{"type":"zzd_crt_tv","trans":"cut","credit":"<SOURCE>"}}'
    defs = {w: PA.device_class("zzd_crt_tv", {**st4, "planner": "STYLE: ZZD CRT (test)\n" + w + "\n"}, set())
            for w in ("- On EVERY footage / photo shot: " + TV1 + " - the old-TV frame", "- " + TV1 + " is the base shot of this style.",
                      "- " + TV1 + " on every footage line (never on a card)", "- " + TV1 + " the default footage template, with the source")}
    ok(set(defs.values()) == {"base"}, f"...while a definition still makes the base ({defs})")
    # (2026-11-15 review) a caption word INSIDE the base template's name is no caption ("scanlines", "punchin", "pillarbox" ...):
    # zzd_crt_scanlines fell to "cap" - "WARN g1: captions are 83%" and the agents' strip, the bug itself
    f4 = PA._full_names(st4)
    q4 = PA.gquota(st4) or {}
    ok(PA.device_class("zzd_crt_scanlines", st4, f4) == "base" and q4.get("base") == ["zzd_crt_scanlines"]
       and q4.get("cap") == ["zzd_crt_label"] and PA.device_class("zzd_crt_punchin", st4, f4) == "base"
       and PA.device_class("zzb_reel_sub", st3, PA._full_names(st3)) == "cap",
       f"a base footage template named <id>_scanlines (notes 'On EVERY footage / photo shot') or <id>_punchin (doc 'one footage cut, "
       f"full frame') is 'base'; a caption word as a whole part of the name (<id>_sub) still says caption "
       f"({PA.device_class('zzd_crt_scanlines', st4, f4)}, {PA.device_class('zzd_crt_punchin', st4, f4)}, "
       f"{ {k: q4.get(k) for k in ('base', 'cap')} })")
    sh4 = [{"id": i, "start": float(i), "kind": "video", "template": {"type": "zzd_crt_scanlines", "trans": "cut"}} for i in range(1, 13)]
    sh4[1]["template"] = {"type": "zzd_crt_map", "center": [-97.7, 30.2], "span": 20}
    sh4[5]["template"] = {"type": "zzd_crt_chart", "points": [["2019", 3]]}
    sh4[8]["template"] = {"type": "zzd_crt_label", "text": "A LABEL"}
    rep4 = PA._gquota_report({"shots": sh4}, {"slug": "zd", "quota": q4, "parts": [{"k": 1, "ids": list(range(1, 13)),
                                                                                    "quota": {"min": 2, "cap": 0.4}}]}, st4)
    ok(not any("WARN" in x for x in rep4) and any("base footage template on 9 shots" in x for x in rep4),
       f"...so its plan passes the quota with no 'captions are 83%' WARN ({rep4[:2]})")
    # (2026-11-15 review) the notes' wording on another physical line than the template: a reaped style wraps its long lines
    TVJ = '{{"type":"zzd_crt_tv","trans":"cut","credit":"<SOURCE>"}}'
    MAPL = '- {{"type":"zzd_crt_map","center":[lon,lat],"span":<deg>}} where it went\n'
    LABL = '  {{"type":"zzd_crt_label","text":"<2-4 WORDS>"}}  names what is on screen\n'
    wraps = {"a bullet ending in ':' over its one template line":
             "STYLE: ZZD CRT (test)\n- On EVERY footage / photo shot (the old-TV look):\n  " + TVJ + "\n" + MAPL,
             "a template line wrapped onto a 4-space line": "STYLE: ZZD CRT (test)\n- Templates:\n  " + TVJ
             + "  the old-TV frame, dissolves - on\n    EVERY footage / photo shot\n" + LABL + MAPL,
             "a bullet wrapped onto a 2-space line":
             "STYLE: ZZD CRT (test)\n- The old-TV frame " + TVJ + " goes on\n  every footage / photo shot\n" + MAPL,
             "'EVERY shot:' with no footage word": "STYLE: ZZD CRT (test)\n- EVERY shot: " + TVJ + " - the old-TV frame\n" + MAPL}
    cw = {k: PA.device_class("zzd_crt_tv", {**st4, "planner": v}, set()) for k, v in wraps.items()}
    ok(PA.device_class("zzd_crt_tv", st4, f4) == "cap" and set(cw.values()) == {"base"},
       f"an old-TV frame (doc: no 'full frame') whose notes put it on every footage shot across a wrapped line is 'base' ({cw})")
    two = {**st4, "planner": "STYLE: ZZD CRT (test)\n- On EVERY footage / photo shot, one of:\n  " + TVJ + "  the old-TV frame\n"
           '  {{"type":"zzd_crt_zoom","x":0.5,"y":0.5}}  a punch-in\n' + MAPL}
    ok(PA.device_class("zzd_crt_tv", two, set()) == "cap" and PA.device_class("zzd_crt_zoom", two, set()) == "sig",
       "...but a bullet over TWO template lines defines neither as the base")
    for s_, want in ((st, set()), (st2, set()), (st3, {"zzb_reel_shot", "zzb_reel_grade"}), (st4, {"zzd_crt_scanlines"})):
        try:
            ch = {n for n in PA.style_templates(s_) if PA.device_class(n, s_, PA._full_names(s_))
                  != PA.device_class(n, s_, PA._full_names(s_), None, (), (), ())}
        except TypeError as e:
            ch = {f"error: {e}"}
        ok(ch == want, f"the test styles: only the base templates change class ({s_['id']}: {sorted(ch)})")

    # ---- the real Flight Probe style, when it is on this PC (read only)
    U.DIR, U.PACK = saved
    fp = S.get("flight_probe") if os.path.exists(os.path.join(saved[0], "flight_probe", "research", "devices.json")) else None
    if fp:
        qf = PA.gquota(fp)
        ok(qf and qf["source"] == "measured" and "flight_probe_routemap" in qf["sig"] and "flight_probe_label" in qf["cap"]
           and "flight_probe_lowline" in qf["cap"] and qf["minutes"] and qf["count"].get("flight_probe_routemap", 0) >= 6,
           f"the real Flight Probe: route maps signature, label / lowline captions, measured on its reference ({qf and qf['count']})")
        ok("[pure graphic]" in next(x for x in PA._coord_fix(PG._style_catalog(fp), fp).split("\n")
                                    if x.startswith("- flight_probe_routemap(")),
           "the real Flight Probe route map is offered in the graphics prompt")
    wt = S.get("wartech")                             # (a shipped style pack: library/style_pack/wartech)
    if wt:
        wrow = next((x for x in PG._style_catalog(wt).split("\n") if x.startswith("- wt_map(")), "")
        ok("[pure graphic]" in wrow and "wt_map" in (PA.gquota(wt) or {}).get("sig", []),
           f"F7: the real WarTech's wt_map (notes: routes=[[(lon,lat)...]]) is offered as a pure graphic and counted as a signature "
           f"device ({wrow[:70]})")
    for sid_, n_ in (("dispatch", "dp_reel"), ("lore_style", "lore_style_lineup"), ("launch_film_pro", "launch_film_pro_ring")):
        s_ = S.get(sid_)
        if s_ and n_ in PG._style_catalog(s_):
            ok(n_ not in (PA.gquota(s_) or {}).get("sig", []), f"F7: {sid_}'s {n_} ('do not use' in its catalog) is no quota device")

    # ---- the built-in style packs' base footage templates (2026-11-15): each pack's own footage shot is "base" (its notes: "the
    # base shot", "on every footage line", "every footage cut", "any plain shot"; or its doc: "full-frame footage", "one footage cut,
    # full frame", "a hero footage shot", "a plain footage / still shot", "the grade every plain shot gets") - and NOTHING else of a
    # built-in style / pack changes class (device_class(..., base=()) = the rules before; a catalog style's own shot card - Comic
    # Lore's cl_panel "the default shot", Movie's film_card on every shot - is its device as before)
    def _pack(sid_):
        """a built-in pack's catalog entry as user_styles.entries() builds it - a hidden one too (Footy CRT / Narrative / Punch)"""
        s_ = S.get(sid_)
        if s_ or not os.path.exists(os.path.join(U.PACK, sid_, "theme.py")):
            return s_
        mod = U._load(sid_)
        return {**mod.STYLE, "id": sid_, "theme": sid_, "user": False} if getattr(mod, "STYLE", None) else None
    PACK_BASE = {"footy_prime": "fn_footage", "footy_narrative": "fn_footage", "footy_punch": "fp_shot", "footy_crt": "fc_full",
                 "apex_tier": "apex_tier_clip", "deep_wild": "deep_wild_footage", "parallax_archive": "parallax_archive_layers",
                 "red_protocol": "red_protocol_footage", "teal_dossier": "teal_dossier_footage"}
    WAS = {"fn_footage": "cap", "fp_shot": "sig", "fc_full": "sig", "apex_tier_clip": "cap", "deep_wild_footage": "cap",
           "parallax_archive_layers": "cap", "red_protocol_footage": "sig", "teal_dossier_footage": "cap"}
    for sid_, n_ in PACK_BASE.items():
        s_ = _pack(sid_)
        if not s_:
            continue
        qb = PA.gquota(s_) or {}
        ok(PA.device_class(n_, s_, PA._full_names(s_)) == "base" and n_ in BASES(s_) and n_ not in qb.get("sig", []) + qb.get("cap", [])
           and (not qb or n_ in qb.get("base", [])),
           f"the {sid_} pack's base footage template {n_} is 'base' (it was '{WAS[n_]}'), never in its quota's devices or captions")
    rp = _pack("red_protocol")                        # (2026-11-15 review) a Red Protocol split made before the fix (its quota:
    if rp:                                            # red_protocol_footage a signature device, no "base") merged after it
        qr = PA.gquota(rp) or {}
        oldr = dict(qr, sig=list(qr.get("sig") or []) + ["red_protocol_footage"])
        oldr.pop("base", None)
        shr = [{"id": i, "start": float(i), "kind": "video"} for i in range(1, 13)]
        for i in (2, 6, 9):
            shr[i]["template"] = {"type": "red_protocol_footage", "fit": "contain"}
        shr[4]["template"] = {"type": "red_protocol_black", "text": "THE FILE"}
        wr = next((x for x in PA._gquota_report({"shots": shr}, {"slug": "rp", "quota": oldr, "parts": [
            {"k": 1, "ids": list(range(1, 13)), "quota": {"min": 1, "cap": 0.4}}]}, rp) if x.startswith("[graphics] WARN g1:")), "")
        devs = (wr.split("signature devices (", 1)[1:] or [""])[0].split(")")[0]
        ok(devs and "red_protocol_marker" in devs and "red_protocol_footage" not in devs
           and "python -m studio.plan_agents graphics rp" in wr and "run g1's agent again" not in wr,
           f"the real Red Protocol, a split made before the fix: the WARN never lists red_protocol_footage (its base footage template) "
           f"as a missing signature device and asks for a new split - its old prompt counts it ({wr[:260]})")
    ok(PA.device_class("cl_panel", S.get("comiclore"), PA._full_names(S.get("comiclore"))) == "sig"
       and PA.device_class("film_card", S.get("movie"), PA._full_names(S.get("movie"))) == "sig",
       "a catalog style's own shot card (Comic Lore's cl_panel 'the default shot', Movie's film_card on every shot) stays its device")
    every = ([s_ for s_ in S.available() if s_["id"] in {c["id"] for c in S.STYLES} or os.path.isdir(os.path.join(U.PACK, s_["id"]))]
             + [x for x in (_pack(i) for i in sorted(os.listdir(U.PACK)) if not S.get(i)) if x])   # (never a member's own style)
    changed, errs, n_tpl = [], [], 0
    for s_ in every:
        full_, pre_ = PA._full_names(s_), PA._prefixes()
        mod = U._load(s_["id"]) if os.path.exists(os.path.join(U.PACK, s_["id"], "theme.py")) else None
        names_ = list(dict.fromkeys(PA.style_templates(s_) + [f.__name__ for f in getattr(mod, "TEMPLATES", None) or []]))
        for n_ in names_:
            n_tpl += 1
            try:
                new_, old_ = PA.device_class(n_, s_, full_, None, pre_), PA.device_class(n_, s_, full_, None, pre_, (), ())
            except TypeError as e:
                errs.append(str(e)[:80])
                continue
            if new_ != old_:
                changed.append((s_["id"], n_, old_, new_))
    ok(not errs and n_tpl > 300 and sorted((a, b) for a, b, _, _ in changed) == sorted(PACK_BASE.items())
       and all(c == "base" and WAS[b] == o for _, b, o, c in changed),
       f"device_class over every template of every built-in style / pack ({len(every)} styles, {n_tpl} templates): the "
       f"{len(PACK_BASE)} base footage templates are the only change, each from its old class to 'base' ({changed}; {errs[:1]})")
finally:
    os.chdir(ROOT)
    U.DIR, U.PACK = saved
    shutil.rmtree(TMP, ignore_errors=True)

# 2026-11-16 (mwignjkx's follow-up for the Video Reaper): the video-reaper skill tells a reaping Claude how its style names its base
# footage template so the rules above find it - a default for every parameter, its doc, a planner bullet of its own (never that
# wording in a device's line), "base": true in devices.json and never "caption": true there
SK = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
s3, s4 = SK[SK.find("\n3. **Breakdown**"):SK.find("\n4. **Build**")], SK[SK.find("\n4. **Build**"):SK.find("\n5. **Preview")]
ok('`"base": true` on the base footage template' in s3 and 'never `"caption": true` on it' in s3 and '`"base": false` keeps' in s3
   and all(w in s4 for w in ("**base footage template**", "a default for every parameter", '"a footage / photo shot full frame"',
                             '`- On EVERY footage / photo shot: {"type":"<id>_shot",...}`', "never that wording in a device's line",
                             '`"base": true` in devices.json')),
   "the video-reaper skill: a reaped style's base footage template - a default for every parameter, its doc 'a footage / photo shot "
   "full frame', a planner bullet of its own (never that wording in a device's line), \"base\": true in devices.json, never "
   "\"caption\": true there (step 3)")

print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.exit(1 if BAD else 0)
