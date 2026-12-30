"""NICHE MATCH (2026-11-07): a catalog style tuned to the member's niche before the edit. The Style catalog's "Make it match your
niche" box (options.niche_refs, catalog styles only), `python -m app.reaper from-style` (a Video Reaper request starting FROM the
catalog style: its templates wrapped with their own parameters, its look and planner text), `app.status show` (NICHE MATCH / IN
PROGRESS / ready / NICHE CHECK) and `app.status use-style`. No network.
   python tools/nichematch_selftest.py"""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}
TMP = tempfile.mkdtemp(prefix="niche_")
MADE_P, MADE_S = [], []


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def out_of(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            fn(*a)
        except SystemExit as e:
            print("EXIT", e)
    return buf.getvalue()


try:
    print("the page:")
    html = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    ok('id="nicheBox" hidden' in html and 'id="nicheRefs"' in html, "the Style catalog form has the 'Make it match your niche' box (hidden until a style is picked)")
    ok("$(\"#nicheBox\").hidden=!s||!!s.user" in html, "it shows for a catalog style only (never for the member's own reaped style)")
    ok('fd.append("niche_refs",$("#nicheRefs").value)' in html, "Send to Claude sends the links")
    for lang in ("en", "de", "es", "pt-BR", "fr", "nl", "ar"):
        d = json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lang}.json"), encoding="utf-8"))
        if not all(k in d for k in ("idx.cat.niche_title", "idx.cat.niche_ph", "idx.cat.niche_note")):
            ok(False, f"{lang}.json lacks the box's texts"); break
    else:
        ok(True, "its 3 texts are in all 7 language files")

    print("the request (POST /api/upload):")
    from app import server
    c = server.app.test_client()
    H = {"Origin": "http://localhost"}
    aud = os.path.join(TMP, "voice.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-t", "3", "-i", "anullsrc=r=44100:cl=mono", aud], check=True)

    def upload(style, refs):
        res = c.post("/api/upload", data={"style": style, "title": "Copper mining test", "niche_refs": refs,
                                          "audio": (open(aud, "rb"), "voice.mp3")}, headers=H, content_type="multipart/form-data")
        j = res.get_json() or {}
        if j.get("slug"):
            MADE_P.append(j["slug"])
        return res, j

    refs = "https://www.youtube.com/@CopperChannel\nhttps://example.com/not-youtube https://youtu.be/AbCdEfGhIjK\nhttps://www.youtube.com/watch?v=ZZZZZZZZZZZ\nhttps://youtu.be/QqQqQqQqQqQ"
    res, j = upload("deepdive", refs)
    nr = (j.get("options") or {}).get("niche_refs")
    ok(res.status_code == 200 and nr == ["https://www.youtube.com/@CopperChannel", "https://youtu.be/AbCdEfGhIjK",
                                          "https://www.youtube.com/watch?v=ZZZZZZZZZZZ"],
       f"a catalog style: up to 3 YouTube links saved, the non-YouTube one left out ({nr})")
    slug = j.get("slug")
    res2, j2 = upload("deepdive", "")
    ok("niche_refs" not in (j2.get("options") or {}), "no links: no niche_refs (an old request looks the same)")

    print("from-style:")
    from app import reaper as R, status as STS
    from studio import user_styles as U
    o = out_of(R.main, ["from-style", slug])
    rid = (re.search(r"NICHE MATCH request (\S+)", o) or [None, None])[1]
    if rid:
        MADE_S.append(rid)
    ok(bool(rid), f"from-style <slug> makes a Video Reaper request ({rid})")
    r = U.read(rid) if rid else {}
    ok(r.get("base_style") == "deepdive" and r.get("for_request") == slug and r.get("channel", {}).get("n") == 3
       and r.get("channel", {}).get("url") == "https://www.youtube.com/@CopperChannel" and r.get("status") == "waiting",
       "  it starts from Deep Dive, is tied to the request, studies the member's first link (3 of its best videos: the precision rule)")
    ok("NICHE MATCH" in r.get("notes", "") and "youtu.be/AbCdEfGhIjK" in r.get("notes", ""), "  its notes say how to tune it and keep the other links")
    jj = json.load(open(os.path.join(ROOT, "projects", slug, "job.json"), encoding="utf-8"))
    ok(jj["options"].get("niche_style") == rid, "  the request remembers it (options.niche_style)")
    mod = U._load(rid)
    import inspect
    from studio import motion as M
    names = [f.__name__ for f in getattr(mod, "TEMPLATES", [])]
    ok(len(names) >= 10 and all(n.startswith(rid + "_") for n in names), f"  theme.py wraps the catalog's templates as {rid}_<name> ({len(names)})")
    gs = getattr(mod, f"{rid}_glass_stat", None)
    ok(gs and list(inspect.signature(gs).parameters) == list(inspect.signature(M.glass_stat).parameters),
       "  a wrapper keeps the catalog template's own parameters (the build fills bg / src / img from the shot by those names)")
    ok(f'"type":"{rid}_country_map"' in mod.STYLE["planner"] and '"type":"country_map"' not in mod.STYLE["planner"],
       "  its planner text names the new templates")
    ok(len(mod.THEME.get("css", "")) > 2000 and mod.THEME.get("accent"), "  it carries the catalog's look (THEME + its CSS)")
    ok(os.path.exists(U.path(rid, "research", "BASE_STYLE.md")), "  research/BASE_STYLE.md describes the catalog style it starts from")
    ok("python -m app.reaper show " + rid in o and "use-style " + slug in o, "  it prints the next steps")
    ok("EXIT" in out_of(R.main, ["from-style", "deepdive"]), "from-style with no links refuses (ask the member for them)")
    ok("EXIT" in out_of(R.main, ["from-style", "no_such_style", "https://youtu.be/AbCdEfGhIjK"]), "an unknown style refuses")

    print("from-style carries the member's rules, and its reap always runs on Full effort (2026-11-12):")
    from studio import effort as EF
    RULES_X = "No captions.\nMax 1 animation every 8 s."
    res3 = c.post("/api/upload", data={"style": "deepdive", "title": "Copper rules test", "niche_refs": "https://youtu.be/AbCdEfGhIjK",
                                       "rules": RULES_X, "effort": "fast", "audio": (open(aud, "rb"), "voice.mp3")}, headers=H,
                  content_type="multipart/form-data")
    j3 = res3.get_json() or {}
    if j3.get("slug"):
        MADE_P.append(j3["slug"])
    ok((j3.get("options") or {}).get("effort") == "fast" and (j3.get("options") or {}).get("rules") == RULES_X,
       "  the request saved Faster and the member's rules")
    o3 = out_of(R.main, ["from-style", j3.get("slug") or "?"])
    rid3 = (re.search(r"NICHE MATCH request (\S+)", o3) or [None, None])[1]
    if rid3:
        MADE_S.append(rid3)
    r3 = U.read(rid3) if rid3 else {}
    from app.reqtool import rules_of
    ok(rules_of(r3) == RULES_X and "rules came along" in o3,
       "  from-style copies the request's rules into the reap (options.rules - before, the reap never saw them)")
    ok(EF.for_style(r3) == "full" and EF.is_niche(r3) and "always FULL" in o3,
       "  the NICHE MATCH reap runs on Full although the video is Faster (the tuned style is reused for every later video)")
    o3s = out_of(R.main, ["show", rid3 or "?"])
    ok("No captions." in o3s and "Max 1 animation every 8 s." in o3s and "MEMBER RULES" in o3s,
       "  app.reaper show prints the copied rules in its RULES block")
    ok("EFFORT: FULL - a NICHE MATCH reap ALWAYS runs on Full" in o3s and "PRECISION PROTOCOL - FASTER" not in o3s,
       "  app.reaper show: the Full protocol + an EFFORT block saying a NICHE MATCH reap is always Full")
    ok("EXIT" in out_of(EF.main, [rid3 or "?", "fast"]) and EF.for_style(U.read(rid3) if rid3 else {}) == "full",
       "  python -m studio.effort <niche reap> fast refuses - nothing to set")
    o3v = out_of(STS.main, ["show", j3.get("slug") or "?"])
    ok("EFFORT: FASTER" in o3v and "its tuning reap ALWAYS runs on Full effort" in o3v,
       "  app.status show of the Faster video says its tuning reap still runs on Full")

    print("app.status show:")
    o = out_of(STS.main, ["show", slug])
    ok("NICHE MATCH IN PROGRESS" in o and rid in o, "the tuned style is being made: show says so (make the video only after it)")
    o = out_of(STS.main, ["show", j2["slug"]])
    ok("NICHE CHECK" in o and "from-style" in o, "a catalog style with no links: ask the member once for their niche's videos")
    jj2 = json.load(open(os.path.join(ROOT, "projects", j2["slug"], "job.json"), encoding="utf-8"))
    jj2["options"]["niche_refs"] = ["https://youtu.be/AbCdEfGhIjK"]
    json.dump(jj2, open(os.path.join(ROOT, "projects", j2["slug"], "job.json"), "w", encoding="utf-8"))
    o = out_of(STS.main, ["show", j2["slug"]])
    ok("NICHE MATCH - the member wants" in o and f"from-style {j2['slug']}" in o and "use-style" in o, "links given: the 3 steps")
    ok("EXIT" in out_of(STS.main, ["use-style", slug, rid]), "use-style refuses a style that is not done yet")
    r["status"] = "ready"
    U.write(r)
    o = out_of(STS.main, ["show", slug])
    ok("is ready -> python -m app.status use-style" in o, "the tuned style is ready: show gives the use-style line")
    o = out_of(STS.main, ["use-style", slug, rid])
    jj = json.load(open(os.path.join(ROOT, "projects", slug, "job.json"), encoding="utf-8"))
    ok(jj["options"]["style"] == rid and jj["options"]["base_style"] == "deepdive", "use-style: the request now uses the tuned style (base kept)")
    o = out_of(STS.main, ["show", slug])
    ok("NICHE" not in o, "the request on its tuned style: no niche block any more")

    # 2026-11-15, 2nd review: a NICHE MATCH style is a member style, so its planner notes went through plan_gemini.no_media_note
    # for the Gemini planner and the graphics agents - R1's rule cut whole sentences: a copy of Teal Dossier lost 5 of its 13 template
    # lines and kept JSON tails ('..],"names":[...'). Now each template line stays whole - and (the R1 follow-up, 2026-11-15) the copy's
    # templates are the pack's own (gtakit.shipped through _catalog_fn): the plan keeps their "media:<shot id>" refs and the build
    # resolves them, so their asks stay - the stage cards ask for their photos again; only a member's own template loses them
    print("a NICHE MATCH note with media refs keeps its template lines and the pack's photo asks (2026-11-15):")
    from studio import plan_gemini as PG, plan_agents as PA, styles as S
    o4 = out_of(R.main, ["from-style", "teal_dossier", "https://youtu.be/AbCdEfGhIjK"])
    rid4 = (re.search(r"NICHE MATCH request (\S+)", o4) or [None, None])[1]
    if rid4:
        MADE_S.append(rid4)
        r4 = U.read(rid4)
        r4["status"] = "ready"                         # (tuned: the catalog lists it, a video uses it)
        U.write(r4)
    st4 = (S.get(rid4) if rid4 else None) or {}
    pl4 = st4.get("planner") or ""
    types4 = lambda t: sorted(re.findall(r'"type"\s*:\s*"([A-Za-z0-9_]+)"', t))
    ok(st4.get("user") and "media:<" in pl4 and len(types4(pl4)) >= 10 and all(n.startswith(rid4 + "_") for n in types4(pl4)),
       f"  from-style teal_dossier: a member style whose notes name its own templates and ask for media refs ({rid4}, {len(types4(pl4))})")
    sn4 = getattr(PG, "style_notes", None) or (lambda st: PG.no_media_note(st.get("planner") or ""))   # (before: every ask out)
    gem4 = PG._braces(sn4(st4)).format(k=1, n=1, lines="", subject="Copper")             # (the Gemini planner: prepare())
    gfx4 = PA._style_block(st4, "Copper", 1, 3)                                         # (the graphics agents' notes)
    ok(PG.own_no_end(st4) and "gta_ui_endscreen" not in gem4 + gfx4,
       "  from-style teal_dossier: the copy keeps Teal Dossier's own ending (end_screen False: plan_gemini.own_no_end) - "
       "no end screen offered to its planners")

    def cut4(t):
        """lines left in pieces + this style's template examples that no longer read as JSON"""
        bad = [ln.strip()[:60] for ln in t.split("\n") if re.match(r"\s*(\.\.(?!\.)|[\]},])", ln)
               or re.search(r"[\[{,]\s*,|,\s*[\]}]", re.sub(r",\s*\.\.\.\s*(?=[\]}])", "", ln))]
        for ln in t.split("\n"):
            depth = at = 0
            for i, ch in enumerate(ln):
                if ch == "{":
                    at = i if not depth else at
                    depth += 1
                elif ch == "}" and depth:
                    depth -= 1
                    if not depth and f'"type":"{rid4}_' in ln[at:i + 1]:
                        try:
                            json.loads(re.sub(r",\s*\.\.\.\s*(?=[\]}])", "", ln[at:i + 1]))
                        except ValueError:
                            bad.append(ln[at:at + 60])
        return bad
    ask4 = f'"type":"{rid4}_teal_dossier_stage_cards","imgs":["media:<photo id>"'
    for what, t in (("the Gemini planner's prompt", gem4), ("the graphics agents' notes", gfx4)):
        ok(pl4 and all(types4(t).count(n) >= types4(pl4).count(n) for n in set(types4(pl4))) and not cut4(t) and ask4 in t
           and t.count("media:<") >= pl4.count("media:<"),
           f"  {what}: every template line kept whole, no JSON fragment - and the copy's stage cards ask for their photos again (its "
           f"templates are the pack's own: the plan keeps their refs, the build resolves them) "
           f"({sum(n in types4(t) for n in set(types4(pl4)))} of {len(set(types4(pl4)))} templates; {t.count('media:<')} of "
           f"{pl4.count('media:<')} media asks; {cut4(t)[:2]})")
finally:
    for s in MADE_P:
        shutil.rmtree(os.path.join(ROOT, "projects", s), ignore_errors=True)
    for s in MADE_S:
        shutil.rmtree(os.path.join(ROOT, "user_styles", s), ignore_errors=True)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
