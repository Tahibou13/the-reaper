"""The next step, as one question (studio/suggest.py + library/suggest.json, 2026-11-30 - the owner: "everything has to be suggested
... a suggestion every time they finish something"). Checks the MAP (every answer has its words, its moments and a check that
exists; every skill it names is a real skill) and the RULES (what is asked at which moment, that a thing already used or already
answered is never asked again, that a no is remembered, that Autopilot's own videos and a member who turned suggestions off get
nothing).

Its own folders only: a temp copy of ROOT (projects/, library/autopilot, user_voices ...) - never this PC's projects, ledger,
licence or network.

  .venv\\Scripts\\python.exe tools\\suggest_selftest.py     -> "ALL OK (N checks)" or every failed check
"""
import json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import suggest as S                              # noqa: E402

REAL_MAP = S.load_map()
MOMENTS = {"long_video", "video_start", "video_done", "sample_done", "short_done", "clip_done", "headcast_done", "stickman_done", "doc3d_done", "script_done",
           "style_reaped", "thumbnail_done", "video_posted", "update_done", "channel_linked", "niche_found", "voice_added",
           "edit_ready", "idle"}

# ---------------------------------------------------------------- the map
fs = REAL_MAP["features"]
keys = [f.get("key") for f in fs]
ok(len(fs) >= 30 and len(set(keys)) == len(keys), f"the map has {len(fs)} answers, every key once")
ok(all(isinstance(f.get(k), str) and f[k].strip() for f in fs for k in ("key", "say", "why", "yes")), "every answer has its button, its line and what a yes starts")
ok(all(f.get("kind") in ("step", "try") for f in fs), "every answer is a next step or something never used")
ok(all(isinstance(f.get("after"), dict) and f["after"] and set(f["after"]) <= MOMENTS and all(isinstance(v, int) for v in f["after"].values())
       for f in fs), "every answer names its moments (known ones) with a place in line")
names = {n for f in fs for n in ([f["used"]] if f.get("used") else []) + list(f.get("needs") or [])}
ok(all(n in S.CHECKS or n.startswith("kind:") for n in names), f"every used / needs check exists ({len(names)})")
ok(all(len(f["say"]) <= 45 for f in fs), "every button is short (45 characters at most)")
ok(not any(ch in json.dumps(REAL_MAP, ensure_ascii=False) for ch in "—–‘’“”"), "plain punctuation only (no curly quotes, no long dashes)")
ok(set(REAL_MAP.get("ask") or {}) == MOMENTS, "every moment has its question")
skills = set(os.listdir(os.path.join(ROOT, ".claude", "skills")))
named = {m for f in fs for m in re.findall(r"load the ([a-z0-9-]+) skill", f["yes"])}
ok(named and named <= skills, f"every skill a yes names is a real skill ({sorted(named - skills) or len(named)})")
mods = {m for f in fs for m in re.findall(r"python -m ((?:studio|app)\.[a-z0-9_]+)", f["yes"])}
ok(all(os.path.exists(os.path.join(ROOT, *m.split(".")) + ".py") or os.path.isdir(os.path.join(ROOT, *m.split("."))) for m in mods),
   f"every command a yes names is a real module ({len(mods)})")
ok(not any(w in (f["say"] + f["why"] + (f.get("why_slow") or "")).lower() for f in fs for w in ("beta", "experimental", "may not work", "might not")),
   "no warning words on any answer (BETA features are suggested like the others)")
# what cuts a slow video's time (the owner, 2026-11-30: the suggestions "should be cutting slow video finish with everything we built")
slow_fs = [f for f in fs if f.get("slow") is not None or f.get("why_slow") is not None]
ok(slow_fs and all(isinstance(f.get("slow") or {}, dict) and set(f.get("slow") or {}) <= MOMENTS and all(isinstance(v, int) for v in (f.get("slow") or {}).values())
                   and isinstance(f.get("why_slow"), str) and "{footage}" in f["why_slow"] and f["kind"] == "try" for f in slow_fs),
   f"every answer with a place after a slow video is something never used, with its own line that says the time it took ({[f['key'] for f in slow_fs]})")
bykey = {f["key"]: f for f in fs}
savers = ("gemini_key", "footage_fast", "image_first", "more_lanes")
ok(all(k in bykey for k in savers) and all(S.place(bykey[k], "video_done", True) < 20 for k in savers)
   and [k for k in sorted(savers, key=lambda k: S.place(bykey[k], "video_done", True))] == list(savers),
   "after a slow video the time-savers lead what was never used: a free Gemini key, Faster matching, more photos, more download lanes - "
   "what costs nothing and changes nothing first")
ok(bykey["more_lanes"].get("once") and set(bykey["more_lanes"]["needs"]) == {"slow_video", "no_proxy"} and "paid" in bykey["more_lanes"]["why"]
   and "password" in bykey["more_lanes"]["yes"], "more download lanes: asked once, only after a slow video on a PC with no proxy, and it says proxies cost money")
ok(bykey.get("appeal_maker", {}).get("used") == "appeal_any" and "appeal-maker" in bykey["appeal_maker"]["yes"] and "untrue" in bykey["appeal_maker"]["yes"],
   "the Appeal Maker is on the map (every feature has its answer), with its honest rule in what a yes starts")
ok(all(len(f["why"]) <= 200 and len(f.get("why_slow") or "") <= 240 and len(f.get("why_long") or "") <= 260 for f in fs), "every line under a button stays short")
long_fs = [f for f in fs if "long_video" in f["after"]]
ok([f["key"] for f in sorted(long_fs, key=lambda f: f["after"]["long_video"])] == ["more_lanes", "gemini_key"]
   and all(isinstance(f.get("why_long"), str) and f["kind"] == "try" for f in long_fs)
   and "long_video" not in bykey["image_first"]["after"] and not bykey["image_first"].get("yes_long") and not bykey["image_first"].get("why_long")
   and "{estimate}" in REAL_MAP["ask"]["long_video"] and S.LONG == "long_video" and S.LONG in S.QUIET,
   "before a long video is planned: only what the member alone can do - more download lanes, a free Gemini key - each with its own "
   "line for THAT video; more photos is no question any more (2026-12-01: the brain turns it on by itself for a long video); it is "
   "no finish (the count of finishes does not move)")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
wi = next((k for k, x in enumerate(wn) if x["id"] == "2026-11-30-slow-video"), None)
fix0 = next((k for k, x in enumerate(wn) if x["title"].lower().startswith("fix")), len(wn))
ok(wi is not None and wi < fix0 and len(wn[wi]["items"]) >= 3 and wn[wi].get("try") and not any(ch in json.dumps(wn[wi], ensure_ascii=False) for ch in "—–‘’“”"),
   "What's new: the slow-video entry among the features on top (above every Fix), in plain punctuation, with its try line")
mv = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
ok("fetch_times.jsonl" in mv and "A slow video" in mv and "studio.suggest said more_lanes" in mv,
   "make-video: how the footage time is measured, what a slow video's question brings, and the proxy offer recorded so it is never asked twice")
rule = open(os.path.join(ROOT, ".claude", "rules", "next-step.md"), encoding="utf-8").read()
ok("NEXT STEP" in rule and "studio.suggest said" in rule and "edit_ready" in rule and "studio.suggest list" in rule and "studio.suggest off" in rule,
   "the always-loaded rule names the block, the answer command, the two moments without a finish command and the off switch")
ok(len(rule) < 3500, f"the always-loaded rule stays small ({len(rule)} characters)")

# ---------------------------------------------------------------- the rules, on a temp studio
TMP = tempfile.mkdtemp(prefix="suggest_selftest_")
try:
    S.ROOT, S.PROJ = TMP, os.path.join(TMP, "projects")
    S.CHECKS["no_gemini"] = lambda c: False                  # (this PC's keys are never read here)
    os.makedirs(S.PROJ)
    T0 = 1_800_000_000.0

    def fresh():
        S._CACHE.clear()
        shutil.rmtree(S.PROJ, ignore_errors=True); os.makedirs(S.PROJ)
        for d in ("library", "user_voices", "user_styles", "script_lab"):
            shutil.rmtree(os.path.join(TMP, d), ignore_errors=True)

    def job(slug, **kw):
        os.makedirs(os.path.join(S.PROJ, slug, "out"), exist_ok=True)
        j = {"slug": slug, "status": kw.pop("status", "done"), "options": kw.pop("options", {"style": "discovery"}), **kw}
        json.dump(j, open(os.path.join(S.PROJ, slug, "job.json"), "w", encoding="utf-8"))
        S._CACHE.clear()
        return j

    def keys_of(lines):
        return re.findall(r"on yes \[([a-z0-9_]+)\]", "\n".join(lines))

    # a first finished video on an empty studio
    fresh(); j = job("v1")
    b = S.block("video_done", slug="v1", video="v1/out/v1_sd.mp4", job=j, now=T0)
    k = keys_of(b)
    ok(b and b[0].startswith("NEXT STEP") and "What should I do next?" in b[1], "a finished video ends with the NEXT STEP block and its question")
    ok(k[:2] == ["post_youtube", "thumbnail_ai"] and len(k) == 3, f"post it, its thumbnail, then one thing never used ({k})")
    ok(k[2] == "link_channel" and "(they have never used it)" in "\n".join(b), "the third answer is something never used, and it says so")
    ok("v1/out/v1_sd.mp4" in "\n".join(b) and "<video>" not in "\n".join(b), "the commands carry the real video, no placeholder")
    ok(sum(1 for ln in b if re.match(r"\s+\d\. ", ln)) == 3, "three answers at most (Nothing now is the 4th button)")

    # the member picks posting: the others step back, and nothing about this video is asked twice
    msg = S.said("post_youtube", "yes", now=T0 + 60)
    ok("post_youtube = yes" in msg and "youtube-post" in msg, "a yes answers with what to do now")
    b2 = S.block("video_done", slug="v1", video="v1/out/v1_sd.mp4", job=j, now=T0 + 120)
    k2 = keys_of(b2)
    ok("post_youtube" not in k2 and "thumbnail_ai" not in k2, f"the same video again: its answered steps are not asked twice ({k2})")
    ok("link_channel" not in k2, "a one-time choice that was not picked is never asked again (Link my channel)")
    j2 = job("v2")
    k3 = keys_of(S.block("video_done", slug="v2", video="v2/out/v2_sd.mp4", job=j2, now=T0 + 200))
    ok(k3[:2] == ["post_youtube", "thumbnail_ai"], f"the next video gets its own steps again ({k3})")

    # what is on disk is never offered
    fresh(); j = job("v3")
    json.dump({"v3_sd.mp4": {"slot": T0}}, open(os.path.join(S.PROJ, "v3", "out", "post.json"), "w"))
    os.makedirs(os.path.join(S.PROJ, "v3", "out", "thumbnail")); open(os.path.join(S.PROJ, "v3", "out", "thumbnail", "t_yt.jpg"), "w").close()
    os.makedirs(os.path.join(TMP, "library", "autopilot")); json.dump({"linked": True}, open(os.path.join(TMP, "library", "autopilot", "link.json"), "w"))
    os.makedirs(os.path.join(TMP, "library", "nichereverse", "r1")); open(os.path.join(TMP, "library", "nichereverse", "r1", "report.md"), "w").close()
    k = keys_of(S.block("video_done", slug="v3", video="v3/out/v3_sd.mp4", job=j, now=T0))
    ok(not {"post_youtube", "thumbnail_ai", "link_channel", "niche_blueprint"} & set(k), f"scheduled, thumbnail made, channel linked, niche analysed: none of them is offered ({k})")
    ok(k and k[0] == "next_video", "a linked channel: 'Pick my next video' leads")

    # a no is remembered: quiet for 10 finishes AND 14 days, a second no = never
    fresh(); j = job("a")
    S.block("video_posted", slug="a", video="a/out/a.mp4", job=j, now=T0)
    S.said("niche_blueprint", "no", now=T0)
    seen = []
    for i in range(1, 13):
        jj = job(f"n{i}")
        seen.append("niche_blueprint" in keys_of(S.block("video_done", slug=f"n{i}", video=f"n{i}/out/x.mp4", job=jj, now=T0 + i * 3600)))
    ok(not any(seen), "after a no: not in the next 12 finishes of the same day")
    jj = job("late")
    late = keys_of(S.block("video_posted", slug="late", video="late/out/x.mp4", job=jj, now=T0 + 15 * 86400))
    ok("niche_blueprint" in late, "after 10 finishes and 14 days it may come back once")
    S.said("niche_blueprint", "no", now=T0 + 15 * 86400)
    jj = job("later2")
    ok("niche_blueprint" not in keys_of(S.block("video_posted", slug="later2", video="later2/out/x.mp4", job=jj, now=T0 + 400 * 86400)),
       "a second no: never again")
    ok(any(f["key"] == "niche_blueprint" for f, _ in S.missing()), "'what am I missing?' still lists it")

    # Nothing now: every answer of the block steps back, the others get their turn
    fresh(); j = job("u")
    first = keys_of(S.block("update_done", now=T0))
    S.said("none", now=T0)
    second = keys_of(S.block("update_done", now=T0 + 10))
    ok(first and second and not set(first) & set(second), f"after Nothing now the next question brings other things ({first} -> {second})")

    # Autopilot's own video, suggestions off, the env switch
    fresh(); j = job("ap", options={"style": "discovery", "autopilot": True})
    ok(S.block("video_done", slug="ap", video="ap/out/ap.mp4", job=j, now=T0) == [], "Autopilot's own video: no block")
    j = job("m")
    led = S.ledger(); led["off"] = True; S._save(led)
    ok(S.block("video_done", slug="m", video="m/out/m.mp4", job=j, now=T0) == [], "suggestions turned off: no block")
    led = S.ledger(); led["off"] = False; S._save(led)
    os.environ["YTA_NO_SUGGEST"] = "1"
    ok(S.block("video_done", slug="m", video="m/out/m.mp4", job=j, now=T0) == [], "YTA_NO_SUGGEST=1: no block")
    os.environ.pop("YTA_NO_SUGGEST")
    ok(S.block("video_done", slug="m", video="m/out/m.mp4", job=j, now=T0) != [], "back on: the block is there")

    # the finish choice before the render
    fresh(); j = job("long1", status="running")
    k = keys_of(S.block("edit_ready", slug="long1", job=j, now=T0))
    ok(k == ["render_here", "fast_export", "cloud_render"], f"a long video's edit is ready: render here, Fast export, a rented GPU ({k})")
    ok(S.ledger().get("n") in (0, None), "the finish choice does not count as a finish")
    js = job("s1", kind="shorts", status="running")
    ok(S.block("edit_ready", slug="s1", job=js, now=T0) == [], "a Short: no finish choice")
    jq = job("q1", status="running", options={"style": "discovery", "sample": 60})
    ok(S.block("edit_ready", slug="q1", job=jq, now=T0) == [], "a 60-second sample: no finish choice")
    for i in range(3):
        jj = job(f"e{i}", status="running")
        S.block("edit_ready", slug=f"e{i}", job=jj, now=T0 + i)
        S.said("fast_export", "no", now=T0 + i); S.said("cloud_render", "no", now=T0 + i)
    jj = job("e9", status="running")
    ok(S.block("edit_ready", slug="e9", job=jj, now=T0 + 9) == [], "three no in a row to both: only 'Render on this PC' is left, so nothing is asked")

    # the other desks and moments
    fresh()
    ok(S.event_of({"kind": "shorts"}) == "short_done" and S.event_of({"kind": "podcast"}) == "clip_done"
       and S.event_of({"options": {"sample": 60}}) == "sample_done" and S.event_of({}) == "video_done", "each desk's finish is its own moment")
    k = keys_of(S.block("script_done", item="sc1", now=T0))
    ok(k and k[0] == "make_from_script", f"a script: 'Make the video from it now' leads ({k})")
    b = S.block("style_reaped", item="mystyle", now=T0)
    ok(keys_of(b)[0] == "sample_in_style" and "--style mystyle" in "\n".join(b), "a new style: a 60-second sample in it, with the style's own id")
    k = keys_of(S.block("sample_done", slug="q1", job=job("q1", options={"style": "x", "sample": 60}), now=T0))
    ok(k and k[0] == "full_video", f"a sample: 'Make the full video now' leads ({k})")
    job("w1", status="waiting"); job("w2", status="waiting"); j = job("d1")
    b = S.block("video_done", slug="d1", video="d1/out/d1.mp4", job=j, now=T0)
    ok(any("more request(s) wait" in ln for ln in b), "waiting requests: the block says to ask once, after the last one")
    fresh()
    k = keys_of(S.block("update_done", now=T0))
    ok(k and k[0] == "niche_start", f"after an update on a studio with no video yet: 'Find me a niche' leads ({k})")
    job("has1")
    ok("niche_start" not in keys_of(S.block("update_done", now=T0 + 5)), "a member with a finished video is not asked to find a niche")
    # a slow video: what cuts its time comes first among what was never used, with the time it really took
    from studio import footage as FP

    def footage(slug, shots, *runs):
        d = os.path.join(S.PROJ, slug)
        json.dump({"shots": [{"id": i} for i in range(1, shots + 1)]}, open(os.path.join(d, "plan.json"), "w"))
        with open(os.path.join(d, FP.TIMES_FILE), "w", encoding="utf-8") as fh:
            for mins, n in runs:
                fh.write(json.dumps({"what": "fetch" if n > 5 else "redo", "started": T0, "ended": T0 + mins * 60 + 9 * 3600, "how": "done",
                                     "active": mins * 60, "n": n, "done": n, "done0": 0, "proxies": 0}) + "\n")

    def third(slug, shots, *runs, **kw):
        fresh(); j = job(slug)
        footage(slug, shots, *runs)
        b = S.block("video_done", slug=slug, video=f"{slug}/out/x.mp4", job=j, now=T0, **kw)
        k = keys_of(b)
        return (k[2] if len(k) > 2 else None), "\n".join(b)

    S.CHECKS["match_fast"] = lambda c: False                 # (this PC's saved footage choice and its proxies are never read here)
    S.CHECKS["no_proxy"] = lambda c: True
    k, txt = third("quick", 40, (15, 40))
    ok(k == "link_channel" and "footage took" not in txt, f"a video whose footage took 15 min for 40 shots: the usual answers ({k})")
    k, txt = third("slow1", 273, (180, 273), (5, 2))
    ok(k == "footage_fast" and "Your last video's footage took 3 h 05 for 273 shots." in txt and "{footage}" not in txt,
       f"a video whose footage worked 3 h 05 (its first fetch + a redo; the 9 hours asleep are not counted): Faster matching, with that time in its line ({k})")
    S.CHECKS["no_gemini"] = lambda c: True
    k, txt = third("slow2", 273, (180, 273))
    ok(k == "gemini_key" and "footage took 3 h 00 for 273 shots" in txt, f"...and with no Gemini key: the free key first - it costs nothing and changes nothing ({k})")
    S.CHECKS["no_gemini"] = lambda c: False
    k, _ = third("pershot", 30, (45, 30))
    k2, _ = third("pershot2", 30, (20, 30))
    k3, _ = third("few", 10, (30, 10))
    ok(k == "footage_fast" and k2 == "link_channel" and k3 == "link_channel",
       f"under an hour: slow means {S.SLOW_SHOTS} shots or more at {S.SLOW_SHOT_MIN:g} min a shot or more (45 min for 30 shots: yes; 20 min for 30, 30 min for 10: no) ({k}, {k2}, {k3})")
    k, _ = third("norec", 273, (5, 2))
    ok(k == "link_channel", f"a video whose time is not known (only a redo in its record): never called slow ({k})")
    # the time-savers take turns: one not picked steps back, the next slow video brings the next one
    fresh(); seen = []
    for i in range(1, 6):
        jj = job(f"s{i}"); footage(f"s{i}", 100, (150, 100))
        kk = keys_of(S.block("video_done", slug=f"s{i}", video=f"s{i}/out/x.mp4", job=jj, now=T0 + i * 86400))
        seen.append(kk[2] if len(kk) > 2 else None)
        S.said("post_youtube", "yes", now=T0 + i * 86400 + 60)
    ok(seen[:2] == ["footage_fast", "image_first"] and set(seen) == {"footage_fast", "image_first", "more_lanes"},
       f"slow videos in a row: Faster matching, then more photos, then more download lanes - each one not picked steps back and the next gets its turn ({seen})")
    fresh(); jj = job("p1"); footage("p1", 100, (150, 100))
    S.CHECKS["match_fast"] = lambda c: True
    S.CHECKS["no_proxy"] = lambda c: False
    kk = keys_of(S.block("video_done", slug="p1", video="p1/out/x.mp4", job=jj, now=T0))
    ok("more_lanes" not in kk and "footage_fast" not in kk and kk[2] == "image_first",
       f"a PC that has proxies is never asked for more lanes, a member on Faster matching never for it again ({kk})")
    S.CHECKS["match_fast"] = lambda c: False
    S.CHECKS["no_proxy"] = lambda c: True
    fresh(); job("old1"); footage("old1", 100, (150, 100))
    lst = {f["key"]: S.why_of(f, c0) for c0 in [{}] for f, _ in S.missing(c0)}
    ok("more_lanes" in lst and "2 h 30 for 100 shots" in lst["more_lanes"] and "appeal_maker" in lst and "image_first" in lst,
       "'what am I missing?' lists them too - with the last finished video's footage time")
    os.makedirs(os.path.join(TMP, "appeals", "a1")); open(os.path.join(TMP, "appeals", "a1", "appeal.json"), "w").close()
    job("imgb", options={"style": "discovery", "image_first": True, "image_first_by": "brain"})
    lst_b = {f["key"] for f, _ in S.missing()}
    job("img1", options={"style": "discovery", "image_first": True})
    lst2 = {f["key"] for f, _ in S.missing()}
    ok("appeal_maker" not in lst2 and "image_first" not in lst2 and "image_first" in lst_b,
       "an appeal already started, a request the member made with more photos: not offered - a video the brain gave more photos by "
       "itself (2026-12-01) is no 'used': still offered")
    shutil.rmtree(os.path.join(TMP, "appeals"), ignore_errors=True)
    # BEFORE a long video is planned (2026-11-30): the time-savers that fit THIS member and THIS video, as ONE question
    fresh()
    gem_was, px_was = S.CHECKS["no_gemini"], S.CHECKS["no_proxy"]
    S.CHECKS["no_gemini"] = lambda c: True
    S.CHECKS["no_proxy"] = lambda c: True
    jl = job("lv", status="waiting", options={"style": "discovery"})
    bl = S.block(S.LONG, slug="lv", job=jl, now=T0, extra={"estimate": "3.5 h"})
    txt = "\n".join(bl)
    ok(bool(bl) and bl[0].startswith("BEFORE YOU PLAN") and "needs about 3.5 h of footage search on your PC" in bl[1] and keys_of(bl) == ["more_lanes", "gemini_key"]
       and "image-first" not in txt and "No, make it as it is" in bl[0] and not S.ledger().get("n")
       and "more photos for a long video" in bl[0] and "two clean takes from one clip" in bl[0] and "the community library first" in bl[0],
       f"a long video on a PC with no proxy and no Gemini key: ONE question before the plan - download lanes, then the key; its head says "
       f"what is on by itself (the community library, a photo before an empty shot, more photos, two clean takes) ({keys_of(bl)})")
    S.CHECKS["no_gemini"] = lambda c: False
    S.CHECKS["no_proxy"] = lambda c: False
    only = keys_of(S.block(S.LONG, slug="lv", job=jl, now=T0, record=False, extra={"estimate": "3.5 h"}))
    jg = job("lg", status="waiting", options={"style": "gta_guide"})
    gta = S.block(S.LONG, slug="lg", job=jg, now=T0, record=False, extra={"estimate": "3.5 h"})
    jn = job("ln", status="waiting", options={"style": None})
    none = S.block(S.LONG, slug="ln", job=jn, now=T0, record=False, extra={"estimate": "3.5 h"})
    ok(only == [] and gta == [] and none == [],
       "reasoned for this member: a PC with proxies and a key has nothing left to ask (more photos is on by itself) - no question")
    S.CHECKS["no_gemini"] = lambda c: True
    S.CHECKS["no_proxy"] = lambda c: True
    S.said("more_lanes", "yes", now=T0 + 5)
    ok("more_lanes" not in keys_of(S.block(S.LONG, slug="lv", job=jl, now=T0 + 10, record=False, extra={"estimate": "3.5 h"})),
       "an answer already given is never asked again")
    # ONE advice, once a video (2026-12-02): the no-proxy line of a video's start (studio/lanecheck.py LANES TIP) is the more_lanes advice
    fresh()
    jt = job("lt", status="waiting", options={"style": "discovery"}, lanes_tip={"lanes": 2, "saves": 34.6})
    jf = job("lf", status="waiting", options={"style": "discovery"})
    told_b = S.block(S.LONG, slug="lt", job=jt, now=T0, record=False, extra={"estimate": "3.5 h"})
    free_b = "\n".join(S.block(S.LONG, slug="lf", job=jf, now=T0, record=False, extra={"estimate": "3.5 h"}))
    ok(bykey["more_lanes"].get("told") == "lanes_tip" and "more_lanes" not in keys_of(told_b) and "gemini_key" in keys_of(told_b)
       and "on yes [more_lanes]" in free_b and "with 2 to 4 of them the footage takes about a third of the time" in free_b,
       "a request whose start already said the no-proxy line (its own mark, the map's \"told\") is not asked more lanes again; one "
       "whose start said nothing is asked as before, in the map's own words")
    was = (S.refused("more_lanes"), S.put_since("more_lanes", T0 - 1))
    S.block(S.LONG, slug="lf", job=jf, now=T0, extra={"estimate": "3.5 h"})
    put = (S.put_since("more_lanes", T0 - 1), S.put_since("more_lanes", T0 + 1), S.put_since("more_lanes", 0), S.refused("more_lanes"))
    S.said("none", now=T0 + 2)
    ok(was == (False, False) and put == (True, False, False, False) and not S.refused("more_lanes") and not S.refused("gemini_key")
       and "more_lanes" not in keys_of(S.block(S.LONG, slug="lf", job=jf, now=T0 + 3, record=False, extra={"estimate": "3.5 h"})),
       "the ledger answers for that line too: put to them since a request was made (its question was its advice); a question "
       "not picked is never asked again, but it is no refusal of the advice itself")
    fresh()
    S.said("more_lanes", "later", now=T0)
    later = (S.refused("more_lanes", now=T0 + 3600), S.refused("more_lanes", now=T0 + (S.LATER_DAYS + 1) * 86400))
    S.said("more_lanes", "no", now=T0 + 10)
    no = S.refused("more_lanes")
    fresh()
    led0 = S.ledger(); led0["off"] = True; S._save(led0)
    ok(later == (True, False) and no and S.refused("more_lanes"), "...their own no is one for good, a later for its 2 days, and "
                                                                 "suggestions turned off refuse it all")
    S.CHECKS["no_gemini"], S.CHECKS["no_proxy"] = gem_was, px_was
    # a yes said OUTSIDE a question (2026-12-02): the LANES TIP's or the footage step's offer, recorded with `said more_lanes yes` while
    # the last question - a finished video's NEXT STEP that a batch queue holds, or one the member let pass - is still open
    fresh(); jo = job("o1")
    ko = keys_of(S.block("video_done", slug="o1", video="o1/out/o1_sd.mp4", job=jo, now=T0))
    S.said("more_lanes", "yes", now=T0 + 60)
    lo = S.ledger()
    out_q = (S._quiet_reason(bykey["link_channel"], {"event": "video_done", "slug": "o2", "job": {}}, lo, T0 + 30 * 86400),
             (lo["f"].get("more_lanes") or {}).get("said"), lo["last"]["keys"])
    S.said("post_youtube", "yes", now=T0 + 120)
    li = S.ledger()
    ok(ko == ["post_youtube", "thumbnail_ai", "link_channel"] and out_q == (None, "yes", ko) and not lo["i"]
       and not any((lo["f"].get(k) or {}).get(x) for k in ko for x in ("said", "skip"))
       and li["f"]["link_channel"].get("said") == "none" and li["f"]["thumbnail_ai"].get("skip") == 1,
       "a yes said outside the question (said more_lanes yes after the LANES TIP or the footage step's offer) answers nothing of the "
       "last one: its answers stay as they were - Link my channel is not 'asked once', the video's post and thumbnail are not "
       "answered for it - and the member's own pick there still steps the others back")
    # at a video's START (2026-11-30): a member who never opened the Editor window is asked ONCE whether they want to watch it there
    fresh()
    js = job("st1", status="waiting", options={"style": "discovery"})
    bs = S.block(S.START, slug="st1", job=js, now=T0)
    ts = "\n".join(bs)
    ok(bool(bs) and bs[0].startswith("BEFORE YOU START") and "No, just make it" in bs[0] and "make the video as usual" in bs[0]
       and "Want to watch this video come together on a timeline while I make it?" in bs[1] and keys_of(bs) == ["editor_window"]
       and "1. Yes, open the Editor window (they have never used it) - Every shot lands on a timeline while I work" in ts
       and "on yes [editor_window]: python -m app.editor open st1 (its own window" in ts and not S.ledger().get("n")
       and S.START == "video_start" and S.START in S.QUIET and S.wants("editor_window") is False,
       "a video's start: ONE question for a member who never opened the Editor window - its own button, its own line, the command with the video's name")
    open(os.path.join(S.PROJ, ".editor_seen"), "w").close()
    S._CACHE.clear()
    seen_b = S.block(S.START, slug="st1", job=js, now=T0 + 1, record=False)
    os.remove(os.path.join(S.PROJ, ".editor_seen"))
    S._CACHE.clear()
    S.said("editor_window", "yes", now=T0 + 2)
    yes_b, yes_w = S.block(S.START, slug="st1", job=js, now=T0 + 3, record=False), S.wants("editor_window")
    S.said("editor_window", "no", now=T0 + 4)
    ok(seen_b == [] and yes_b == [] and yes_w is True and S.wants("editor_window") is False
       and S.block(S.START, slug="st1", job=js, now=T0 + 5, record=False) == [],
       "... never for a member who opened the window themselves; a yes is remembered (the next videos open it), a no after it ends that")
    fresh()
    can_was = S.CHECKS["shortcut_can"]
    S.CHECKS["shortcut_can"] = lambda c: True
    lst3 = {f["key"] for f, _ in S.missing()}
    json.dump({"editor": {"removed": 1}}, open(os.path.join(S.PROJ, ".shortcuts.json"), "w", encoding="utf-8"))
    S._CACHE.clear()
    lst4 = {f["key"] for f, _ in S.missing()}
    os.remove(os.path.join(S.PROJ, ".shortcuts.json"))
    S.CHECKS["shortcut_can"] = lambda c: False
    S._CACHE.clear()
    lst5 = {f["key"] for f, _ in S.missing()}
    S.CHECKS["shortcut_can"] = can_was
    S._CACHE.clear()
    ok("desktop_icon" in lst3 and "desktop_icon" not in lst4 and "desktop_icon" not in lst5,
       "the desktop icon is offered to a member who never made it - not once it was made (or taken off again), not on a system without one")
    try:
        S.said("no_such_thing", "yes"); bad = False
    except SystemExit:
        bad = True
    ok(bad, "an unknown answer key is refused")
    ok(not os.path.exists(os.path.join(ROOT, "projects", ".suggest_selftest")) and S.PROJ.startswith(TMP), "nothing was written outside the temp folder")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
