"""HYPE FIRST in the GTA editing planners (Papa Tahibou TALL 2026-11-10: "the fact checker are making the videos boring ... everyone wanna be hyped
not discouraged"; the winning GTA 6 channels make about 1 fact-check moment per 10 minutes, our GTA 6 guide made 16.4). The planner
texts of Game Hype (studio/styles.py), the shared GTA_BORROW block and the 7 GTA style packs (library/style_pack/gta_*/theme.py) no
longer tell the planner that the narration grades every claim or that every claim gets its stamp: a stamp / proof tag / grade pill is
a hype accent only where the line itself says it, at most one every ~45 s, never one per claim, never on every list entry. Kept: the
honesty rules (a guess said as a guess, the RECREATION chip, no leak shown or recreated, the first 7 seconds), every stamp / grade
template documented exactly as before, str.format(). Also the page strings of the GTA 6 Farm (the leaks rule card, the Before You Play
promise) in all 7 languages. Review 2026-11-10: GONE IN GTA 6 stays on every entry of an only-in-GTA-5 list (a change, not a proof
label); the stamp templates' own docs (what plan_gemini._style_catalog puts in every GTA planner prompt, and the Animation Builder's
public.json one-liners) say the same; the Daily News card has no "how sure it is" grade; French "avec énergie". No network, no render.
   python tools/gta_planner_hype_selftest.py
   python tools/gta_planner_hype_selftest.py --check <file> ...   (only the old-wording check, on planner texts saved as files)"""
import importlib.util, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


# the old wording: the narration grades every claim out loud / every claim gets its stamp (a regex each, case-insensitive)
OLD = [r"\bevery (?:gta vi )?claim\b", r"\beach claim\b", r"\btagged out loud\b", r"\bproof level out loud\b",
       r"\bsaid out loud in the narration\b", r"(?<!never )\bone (?:stamp )?per claim\b", r"\b(?:a|the) graded claim\b",
       r"\bclaim the narration grades\b", r"\bin a run of claims\b", r"\bon every item's first shot\b", r"\bnumbers graded rumour\b",
       r"\bmay mark one claim\b"]
OLD_RX = re.compile("|".join(OLD), re.I)


def old_lines(text):
    """the lines of a text that still use the old wording"""
    return [" ".join(ln.split())[:150] for ln in (text or "").splitlines() if OLD_RX.search(ln)]


if "--check" in sys.argv:                                   # the old-wording check on files (e.g. the planner texts before the change)
    hits = 0
    for fn in sys.argv[sys.argv.index("--check") + 1:]:
        found = old_lines(open(fn, encoding="utf-8").read())
        hits += len(found)
        print(f"{os.path.basename(fn)}: {len(found)} line(s) with the old wording" + "".join(f"\n    {x}" for x in found))
    sys.exit(1 if hits else 0)

print("the old-wording check catches the old lines (and not the new rule):")
OLD_SAMPLES = [   # the exact old planner lines (before 2026-11-10)
    "- Every claim is tagged out loud in the narration: CONFIRMED (Rockstar said or showed it), REPORTED (a named outlet), RUMOUR",
    "- Every claim is tagged CONFIRMED / REPORTED / RUMOUR in the narration. Show it as the caption's label on that line",
    "- Every claim is graded in the narration: CONFIRMED (Rockstar said / showed it), REPORTED (a named outlet reports it), RUMOUR",
    "- EVERY claim is graded, said out loud in the narration AND on screen: CONFIRMED (Rockstar / Take-Two said or showed it)",
    "- Every GTA VI claim says its proof level out loud in the narration: CONFIRMED (Rockstar said / showed it)",
    "  footage of each claim the narration grades (CONFIRMED / REPORTED / RUMOUR) - one per claim, never two shots in a row",
    "  RUMOUR (unverified). Stamp the graded claim on its footage with Game Hype's",
    "One stamp per claim; in a run of claims with the same grade (a rumours part, an \"only in GTA 5\" list) on every item's first shot.",
    "  Game Hype's gh_stamp may mark one claim on its footage:",
    "said to be fan-made, its numbers graded RUMOUR - never as GTA 6 footage",
    "GTA 6 and big-release gaming videos: trailer footage plus real-world news, one-word captions and every claim sourced on screen.",
    "GTA 6 news as a numbered radar: every story on a ticking dial, its proof full screen, every claim graded."]
miss = [s for s in OLD_SAMPLES if not old_lines(s)]
ok(not miss, f"all {len(OLD_SAMPLES)} old lines are caught" + (f" - missed: {miss}" if miss else ""))
NEW_RULE = "- at most one every ~45 s, never one per claim, never on every list entry (never one per claim; default = top right)"
ok(not old_lines(NEW_RULE), "the new rule's own words ('never one per claim') are not the old wording")

print("everything imports:")
from studio import styles as S, plan_gemini as PG, animtext as AT   # noqa: E402
ok(True, "studio.styles imports")
PACKS = ("gta_atlas", "gta_countdown", "gta_doc", "gta_guide", "gta_recap", "gta_reveal", "gta_briefing")
MODS = {}
for pid in PACKS:
    fn = os.path.join(ROOT, "library", "style_pack", pid, "theme.py")
    try:
        spec = importlib.util.spec_from_file_location(f"_hype_selftest_{pid}", fn)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        MODS[pid] = mod
        ok(isinstance(mod.STYLE, dict) and isinstance(mod.STYLE.get("planner"), str) and mod.STYLE["planner"].strip(),
           f"{pid}/theme.py imports, its STYLE has its planner text")
    except Exception as e:                                       # noqa: BLE001
        ok(False, f"{pid}/theme.py does not import: {type(e).__name__}: {e}")

print("the planner texts: HYPE FIRST, stamps only where the line says it:")
for sid in S.GTA_STYLES:
    st = S.get(sid)
    if not st:
        ok(False, f"{sid}: not in the catalog")
        continue
    own = (MODS[sid].STYLE["planner"] if sid in MODS else next(x for x in S.STYLES if x["id"] == sid)["planner"])
    pl = st["planner"]                                           # what the planner reads: its own text + the borrowed block
    bad = old_lines(pl) + old_lines(st.get("tagline", "")) + old_lines(st.get("description", ""))
    ok(not bad, f"{sid}: no line says the narration grades every claim / one stamp per claim" + (f" - {bad}" if bad else ""))
    flat = " ".join(own.split())
    ok(all(w in flat for w in ("HYPE FIRST (Papa Tahibou TALL 2026-11-10)", "only where the line itself says it", "at most one every ~45 s",
                                "never one per claim")) and "fact-check moment per 10 minutes" in " ".join(own.split()),
       f"  its own text: HYPE FIRST (about one fact-check moment per 10 minutes), a stamp only where the line says it, ~45 s apart")
    stamps = next((ln for ln in pl.splitlines() if ln.startswith("- STAMPS (gh_stamp, gta_doc_stamp)")), "")
    ok(all(w in stamps for w in ("HYPE FIRST", "only where the line itself says it", "at most one every ~45 s", "never one per claim",
                                 "never on every item of a list or a part", '"kind":"gone"', '"slam":true,"ring":true')),
       "  the shared STAMPS rule: a hype accent, ~45 s apart, never one per claim or per list item (slam / ring / gone kept)")
    ok(PG._style_tpl(st, "gh_stamp"), "  gh_stamp is still offered")
    try:
        PG._braces(pl).format()
        PG._braces(own).format()
        ok(True, "  str.format() survives (own text and with the borrowed block)")
    except (KeyError, IndexError, ValueError) as e:
        ok(False, f"  the planner text breaks str.format(): {e}")
    for fn in ("gh_stamp", "gta_doc_stamp", "gta_reveal_ring"):  # a member's Animation Builder style takes the line with the template
        line = AT.planner_line(st, fn, "zz_" + fn)
        if line:
            ok(not old_lines(line) and ("never one per claim" in line or "only when the line says one" in line),
               f"  the Animation Builder's {fn} line carries the rule: ...{line[line.rfind('}') + 1:].strip()[:100]}")

print("every stamp / grade template is documented exactly as before:")
sq = lambda s: re.sub(r"\s+", "", s)                         # noqa: E731
ok(sq('{{"type":"gh_stamp","kind":"confirmed|reported|rumour"}}') in sq(S.GTA_BORROW),
   "GTA_BORROW: the borrowed gh_stamp line's JSON unchanged (a style that names no gh_stamp of its own gets it)")
DOCS = {"gamehype": ['{{"type":"gh_stamp","kind":"confirmed|reported|rumour|leak|fake|spoilers",'
                     '"sub":"<the source, e.g. ROCKSTAR NEWSWIRE>"}}'],
        "gta_atlas": ['{{"type":"gh_stamp","kind":"confirmed|reported|rumour","sub":"<source>"}}',
                      '"status":"<CONFIRMED or a 1-2 word fact>"'],
        "gta_countdown": ['{{"type":"gh_stamp","kind":"confirmed|reported|rumour","sub":"<source>"}}',
                          '"tag":"CONFIRMED · <source>" (mint)', '"REPORTED · <outlet>" (blue)', '"RUMOUR · <source>" (dashed)'],
        "gta_doc": ['{{"type":"gta_doc_stamp","text":"CONFIRMED|REPORTED|RUMOUR|DELAYED|DENIED","sub":"<source / date>",'
                    '"x":1480,"y":170}}'],
        "gta_guide": ['{{"type":"gh_stamp","kind":"confirmed|reported|rumour","sub":"<the source>"}}'],
        "gta_recap": ['{{"type":"gh_stamp","kind":"confirmed|reported|rumour","sub":"<the source, e.g. ROCKSTAR NEWSWIRE>"}}'],
        "gta_reveal": ['{"type":"gta_reveal_ring","n":<story number>,"grade":"confirmed|reported|rumour",'
                       '"span":<seconds until the next story, optional>}',
                       '{"type":"gh_stamp","kind":"confirmed|reported|rumour","sub":"<the source>"}', '"grade":"..."']}
for sid, docs in DOCS.items():
    pl = sq((S.get(sid) or {}).get("planner") or "")
    gone = [d for d in docs if sq(d) not in pl]
    ok(not gone, f"{sid}: {len(docs)} stamp / grade docs unchanged" + (f" - missing {gone}" if gone else ""))

stamps = next((ln for ln in S.GTA_BORROW.splitlines() if ln.startswith("- STAMPS (gh_stamp, gta_doc_stamp)")), "")
ok("except GONE IN GTA 6, one per entry of an only-in-GTA-5 list, as the winners do (it is a change, not a proof label)" in stamps,
   "the shared STAMPS rule keeps the winners' GONE IN GTA 6 on every entry of an only-in-GTA-5 list (a change, not a proof label)")

print("the templates' own docs the planners read (plan_gemini._style_catalog: each named template's docstring, review 2026-11-10):")
for sid in PACKS:
    cat = PG._style_catalog(S.get(sid) or {})
    bad = old_lines(cat) + [x for x in ("every claim's proof level", "the claim's proof level", "a run of claims with one grade") if x in cat]
    ok(cat and "gh_stamp(" in cat and not bad, f"{sid}: no template doc tells its planner every claim gets a proof level"
       + (f" - {bad}" if bad else ""))
from studio import motion_gamehype as MG                         # noqa: E402
ok("a hype accent only where the line itself says it, never one per claim" in " ".join((MG.gh_stamp.__doc__ or "").split())
   and "a story accent where the line says it" in " ".join((getattr(MODS.get("gta_doc"), "gta_doc_stamp", None).__doc__ or "").split()),
   "gh_stamp + gta_doc_stamp: a hype / story accent only where the line says it")
_pj = open(os.path.join(ROOT, "library", "animbuilder", "public.json"), encoding="utf-8").read()
ok("proof level" not in _pj and _pj.count("a hype accent only where the line itself says it, never one per claim") == 4,
   "library/animbuilder/public.json (the Animation Builder's descriptions): the stamps' new one-liners, no 'proof level' left")

print("the honesty rules stay:")
HONEST = {"gamehype": ["a guessed position is said as a guess", "Never use leaked builds", "never shown as fact"],
          "gta_atlas": ["a guessed map position as a guess", "the fans' measurement", "never as fact", "RECREATION chip"],
          "gta_countdown": ["never a leak or a rumour"], "gta_guide": ["spoilers flagged", "its RECREATION chip comes by itself",
                                                                     "never a leak or a rumour"],
          "gta_doc": ["Never the leaked 2022 footage", "never invent a quote, a figure or a source"],
          "gta_recap": ["never leaked builds"],
          "gta_briefing": ["RECREATION chip by itself", "spoilers flagged where the line says so"],
          "gta_reveal": ["never told as fact", "never invent a source, a post, a quote or a figure", "never a leak",
                         "RECREATION · NOT REAL GAMEPLAY"]}
SHARED = ["First 7 seconds", "leaks: never shown, never recreated", "NOT ROCKSTAR", "RECREATION · NOT REAL GAMEPLAY",
          "said to be fan-made"]                          # (GTA_BORROW's older-games / fan-project / leaks lines: every GTA planner)
for sid, words in HONEST.items():
    flat = " ".join(((S.get(sid) or {}).get("planner") or "").split())
    gone = [w for w in words + SHARED if w not in flat]
    ok(not gone, f"{sid}: {len(words + SHARED)} honesty rules still in its planner text" + (f" - missing {gone}" if gone else ""))

print("the catalog cards:")
gh = S.get("gamehype") or {}
ok("the proof on screen where it counts" in gh.get("tagline", "") and not old_lines(gh.get("tagline", "")),
   f"Game Hype's tagline: {gh.get('tagline')}")
rv = S.get("gta_reveal") or {}
ok(not old_lines(rv.get("tagline", "")) and not old_lines(rv.get("description", "")), f"Reveal Radar's tagline: {rv.get('tagline')}")

print("the page strings (GTA 6 Farm), all 7 languages:")
LANGS = ("en", "de", "es", "pt-BR", "fr", "nl", "ar")
D = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8")) for lg in LANGS}
SPEC = {"gta6.ruletitle.leaks": "No leaks - rumours never sold as fact",
        "gta6.rulehow.leaks": "Official facts told with hype; a rumour fans talk about is said once, with who claims it - and the footage "
                              "pack holds official videos only.",
        "gta6.fmtpromise.before_you_play": "The one chaptered video every buyer needs before launch day - every confirmed detail, told "
                                           "with hype, plus the rumours fans are talking about."}
for k, v in SPEC.items():
    ok(D["en"].get(k) == v, f"en {k} = the spec's sentence")
# the old wording, in each language (title: "rumours said out loud"; promise: "rumours clearly marked"; how: the 3 labels)
OLD_PAGE = {"en": ("said out loud", "clearly marked"), "de": ("laut gesagt", "klar markiert"), "es": ("en voz alta", "bien marcados"),
            "pt-BR": ("em voz alta", "bem marcados"), "fr": ("à voix haute", "clairement signalées"),
            "nl": ("hardop", "duidelijk gemarkeerd"), "ar": ("تُقال بوضوح", "موسومة بوضوح")}
for lg in LANGS:
    t, h, p = (D[lg].get(k) or "" for k in SPEC)
    ttl_old, pr_old = OLD_PAGE[lg]
    ok(t and h and p and ttl_old not in t and pr_old not in p and not re.search(r"\b(?:CONFIRMED|REPORTED|RUMOUR)\b", h)
       and (lg == "en" or (t, h, p) != tuple(D["en"][k] for k in SPEC)),
       f"{lg}: the leaks card + the Before You Play promise say HYPE FIRST (no labels read out, translated)")
NEWS_EN = "Today's GTA 6 stories in one video, biggest first, each with its source on screen."
SURE = r"how sure|wie sicher|lo seguras|o quanto é confiável|niveau de certitude|hoe zeker|درجة التأكد"
ok(D["en"].get("gta6.fmtpromise.daily_news") == NEWS_EN
   and all(D[lg].get("gta6.fmtpromise.daily_news") and not re.search(SURE, D[lg]["gta6.fmtpromise.daily_news"])
           and (lg == "en" or D[lg]["gta6.fmtpromise.daily_news"] != NEWS_EN) for lg in LANGS),
   "the Daily News card: biggest first, each with its source on screen - no 'how sure it is' grade (all 7 languages, review 2026-11-10)")
ok("avec la hype" not in json.dumps(D["fr"], ensure_ascii=False) and "raconté avec énergie" in D["fr"]["gta6.fmtpromise.before_you_play"]
   and "racontés avec énergie ;" in D["fr"]["gta6.rulehow.leaks"], "French: 'avec énergie' (idiomatic), the U+00A0 before ';' kept")
farm = json.load(open(os.path.join(ROOT, "library", "gta6", "farm.json"), encoding="utf-8"))
keys = [f["key"] for f in farm.get("formats") or [] if f.get("key")]
holes = [f"{lg}:{p}{k}" for lg in LANGS for k in keys for p in ("gta6.fmtname.", "gta6.fmtpromise.") if not D[lg].get(p + k)]
ok(keys and not holes, f"every format of farm.json ({len(keys)}) has its name + promise in all 7 languages (the page builds the key)"
   + (f" - missing {holes[:6]}" if holes else ""))
ok(not any(isinstance(v, str) and v == s.get("tagline") for s in S.STYLES for v in D["en"].values()),
   "style taglines are served as written (no i18n key holds one): nothing to translate there")
try:                                                          # (lane B sets the format's own promise - shown, never failed on here)
    pr = json.load(open(os.path.join(ROOT, "library", "gta6", "formats", "before_you_play.json"), encoding="utf-8")).get("promise")
    same = pr == SPEC["gta6.fmtpromise.before_you_play"]
    print(f"  info before_you_play.json promise {'= the page sentence' if same else 'differs from the page sentence'}"
          " (nothing keeps the two in sync: the page shows the i18n key)")
except Exception as e:                                        # noqa: BLE001
    print(f"  info before_you_play.json not read: {e}")

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
