"""The Reaper Intelligence tab (V6, 2026-11-25): app/ri_api.py's view / forget / undo on a TEMP taste store (YTA_TASTE_DIR - this PC's own
memory is never read or written), the page's wiring (HOME's #pRi section, its #riApp mount, page('ri') -> RI.open, ri.js loaded) and
every ri.* string ri.js uses in the 7 language files. "Let the Reaper build my style" needs no direction (2026-11-25): the view's mine
(Autopilot's channel, read locally) and analyzed (the channels this PC's Channel Analyzer measured) from TEMP folders (YTA_AUTOPILOT_DIR,
YTA_USER_STYLES, YTA_NICHESTUDY_DIR - this PC's channel, requests and studies are never read), the chips' wiring, HOME's #reapBox and
its ytLink() (a table run in node, when node is installed). The AI assistant card (BETA, ON since the owner's release 2026-11-25; YTA_ASSISTANT=0 turns it off on one PC): flags.assistant
follows YTA_ASSISTANT, its 3 steps open HOME's goAssist(), no AI assistant tab button is left. Check: python tools/ri_tab_selftest.py"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
N, FAILS = [0], []


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


TMP = tempfile.mkdtemp(prefix="yta_ri_")
ENV_KEYS = ("YTA_TASTE_DIR", "YTA_TASTE", "YTA_AUTOPILOT_DIR", "YTA_USER_STYLES", "YTA_NO_AUTOPILOT", "YTA_NICHESTUDY_DIR", "YTA_REAPER_STYLE",
            "YTA_ASSISTANT")
keep = {k: os.environ.get(k) for k in ENV_KEYS}
os.environ["YTA_TASTE_DIR"] = TMP
os.environ.pop("YTA_TASTE", None)                     # (the memory as shipped: on)
# (set before any studio import - autopilot.D and user_styles.DIR are read once: this PC's own channel, requests and studies are never read)
AP_DIR, US_DIR = os.path.join(TMP, "autopilot"), os.path.join(TMP, "user_styles")
os.environ.update(YTA_AUTOPILOT_DIR=AP_DIR, YTA_USER_STYLES=US_DIR, YTA_NICHESTUDY_DIR=os.path.join(TMP, "nichestudy"), YTA_NO_AUTOPILOT="1")
os.environ.pop("YTA_REAPER_STYLE", None)              # (the Reaper's style as shipped: on)
OWN, COMP = "UC" + "m" * 22, "UC" + "c" * 22          # (made up: the member's own channel id, a competitor's)


def wj(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(o, fh)


try:
    wj(os.path.join(AP_DIR, "state.json"), {"channel": {"link": "https://youtube.com/@zzme", "name": "ZZ Me", "cid": OWN}})
    # (Channel Analyzer requests with the files nichestudy._measured_requests reads: a newer and an older analysis of ONE channel,
    #  a stopped one, one of the member's own channel)
    for sid, made, state, niche, ch in (
            ("zz_ri_comp_new", 1_700_000_300, "analyzed", "zz deep sea", {"id": COMP, "name": "ZZ Comp", "url": "@zzcomp"}),
            ("zz_ri_comp_old", 1_700_000_100, "analyzed", "zz old niche", {"id": COMP, "name": "ZZ Comp", "url": "@zzcomp"}),
            ("zz_ri_stopped", 1_700_000_400, "stopped", "zz stopped", {"id": "UC" + "s" * 22, "name": "ZZ Stop", "url": "@zzstop"}),
            ("zz_ri_own", 1_700_000_200, "analyzed", "zz mine", {"id": OWN, "name": "ZZ Me", "url": "@zzme"})):
        rq = {"id": sid, "name": "ZZ " + sid, "niche": niche, "status": "waiting", "created": made, "analysis": {"state": state}}
        wj(os.path.join(US_DIR, sid, "request.json"), rq)
        wj(os.path.join(US_DIR, sid, "channel.json"), {"channel": ch, "picks": []})
        wj(os.path.join(US_DIR, sid, "research", "channel_style.json"), {})
        wj(os.path.join(US_DIR, sid, "research", ".frames", "frames.json"), {})
    from flask import Flask
    from app import ri_api as RA
    from studio import taste as TS
    app = Flask(__name__)
    app.register_blueprint(RA.bp)
    c = app.test_client()

    print("1. GET /api/ri - a fresh store: the memory on, nothing remembered yet")
    v = c.get("/api/ri").get_json()
    ok(isinstance(v, dict) and v["flags"]["taste"] is True and v["taste"]["on"] is True and v["taste"]["items"] == []
       and v["taste"]["undo"] == [] and isinstance(v["studies"], list), f"the view's shape ({json.dumps(v)[:160]})")

    print("2. two lines remembered, one forgotten, undone")
    a1, _ = TS.add("calm piano music under my voice", "sound")
    a2, _ = TS.add("fewer animations, let the footage breathe", "graphics")
    v = c.get("/api/ri").get_json()
    ids = [x["id"] for x in v["taste"]["items"]]
    ok(sorted(ids) == sorted([a1["id"], a2["id"]]) and all(x["all"] is True for x in v["taste"]["items"]),
       f"both lines listed, for all the long videos ({ids})")
    r = c.post("/api/ri/taste/forget", json={"id": a1["id"]})
    v = r.get_json()
    ok(r.status_code == 200 and [x["id"] for x in v["taste"]["items"]] == [a2["id"]] and [x["id"] for x in v["taste"]["undo"]] == [a1["id"]],
       "forget: the line goes from the list and waits in undo")
    r = c.post("/api/ri/taste/undo")
    v = r.get_json()
    ok(r.status_code == 200 and sorted(x["id"] for x in v["taste"]["items"]) == sorted(ids) and v["taste"]["undo"] == [],
       "undo: the line is back")
    for bad in ("last", "all", "../x", "", "a" * 65):
        r = c.post("/api/ri/taste/forget", json={"id": bad})
        ok(r.status_code == 404 and r.get_json().get("code") == "gone", f"forget {bad[:12]!r}: refused (gone) - never the words last / all")
    r = c.post("/api/ri/taste/undo")
    ok(r.status_code == 404 and r.get_json().get("code") == "gone", "undo with nothing to undo: gone")

    print("3. the memory off on this PC (YTA_TASTE=0): an empty list, forget refused")
    os.environ["YTA_TASTE"] = "0"
    v = c.get("/api/ri").get_json()
    ok(v["flags"]["taste"] is False and v["taste"] == {"on": False, "items": [], "undo": []}, "off: nothing listed")
    r = c.post("/api/ri/taste/forget", json={"id": a2["id"]})
    ok(r.status_code == 409 and r.get_json().get("code") == "off", "off: forget answers 'off'")
    os.environ.pop("YTA_TASTE", None)

    print("4. the page's wiring")
    idx, js = read("app", "static", "index.html"), read("app", "static", "ri.js")
    ok('id="pRi"' in idx and 'id="riApp"' in idx and 'ri:"Ri"' in idx and "RI.open()" in idx and 'src="/static/ri.js"' in idx,
       "HOME: the #pRi section, its #riApp mount, the route ri, page('ri') calls RI.open(), ri.js loaded")
    ok("window.RI = {open: load" in js and "pRI" not in js and "riBody" not in js, "ri.js: RI.open is its load(); the ids are HOME's")
    ok("""const E = s => String(s ?? "").replace(/[&<>"']/g""" in js
       and not re.search(r"\$\{\s*(?:it|s)\.(?:text|label|name|niche|words|id|poster|never)\b(?!\s*\?(?![?.]))", js),   # (${it.x ? ...}:
       #                                                                     a test, not output; ${it.x}, ${it.x ?? ""}: raw)
       "ri.js: every value goes into the page through E() (& < > \" ' escaped) - a line's words, a style's name / id never raw")

    ok(all(x in js for x in ('data-act="mine"', 'data-act="ref"', "aria-pressed", "riMore", "reapRefs", "ytLink"))
       and ("#myChan" in js or '"myChan"' in js),
       "ri.js: the 'Use my channel' chip, the analyzed channels' chips (aria-pressed), #riMore, HOME's #myChan / #reapRefs, ytLink()")
    ok(not re.search(r"\$\{\s*(?:a|mine|d\.mine)\.(?:name|link|niche|id)\b(?!\s*\?(?![?.]))", js),
       "ri.js: an analyzed channel's name / link / niche and the member's own channel go into the page through E() too")
    tags = re.findall(r'<input[^>]*id="(?:riNiche|myChan)"[^>]*>', js + idx)
    ok(len(tags) == 2 and all('maxlength="300"' in x for x in tags),
       f"#riNiche and HOME's #myChan hold a whole channel or video link (maxlength 300) ({len(tags)} found)")
    nb = re.search(r"function nicheShow\(\)\{.*?\n(?=\S)", idx, re.S)
    ok(all(x in idx for x in ('id="reapBox"', 'id="myChan"', 'id="reapRefs"', 'fd.append("my_channel"', "function ytLink("))
       and bool(nb) and "#reapBox" in nb.group(0),
       "HOME: #reapBox (Or your channel link, Channels to learn from) shown by nicheShow() with no style, ytLink(), Send's my_channel")
    ok('data-act="assist"' in js and "goAssist(" in js and "fl.assistant" in js,
       "ri.js: the AI assistant card, drawn only while flags.assistant - its 3 steps open HOME's goAssist('#<step>')")
    ok('id="tAssist"' not in idx and 'data-f="assist"' not in idx, "HOME: no AI assistant tab button left (Reaper Intelligence's card opens it)")
    i0 = idx.find("function ytLink(")
    fsrc, depth = "", 0
    for j in range(idx.find("{", i0) if i0 >= 0 else len(idx), len(idx)):   # (the function alone: its braces counted)
        depth += {"{": 1, "}": -1}.get(idx[j], 0)
        if depth == 0:
            fsrc = idx[i0:j + 1]
            break
    node = shutil.which("node")
    if node and fsrc:
        U22 = "UC" + "z" * 22
        tbl = [("@zz.me", "https://www.youtube.com/@zz.me"), (U22, "https://www.youtube.com/channel/" + U22),
               ("youtube.com/@x/videos", "https://youtube.com/@x/videos"), ("https://youtu.be/abcdefghijk", "https://youtu.be/abcdefghijk"),
               ("https://www.youtube.com/watch?v=abcdefghijk", "https://www.youtube.com/watch?v=abcdefghijk"),
               ("https://www.youtube.com/playlist?list=PLzzzzzzzzzz", ""), ("facebook.com/x", ""), ("space documentaries", ""),
               ("javascript:x", "")]
        jsf = os.path.join(TMP, "ytlink_check.js")
        with open(jsf, "w", encoding="utf-8") as fh:
            fh.write(fsrc + "\nprocess.stdout.write(JSON.stringify(" + json.dumps([a for a, _ in tbl]) + ".map(v => ytLink(v))));\n")
        import subprocess
        pr = subprocess.run([node, jsf], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        try:
            got = json.loads(pr.stdout or "null")
        except ValueError:
            got = None
        ok(got == [b for _, b in tbl], "ytLink() in node: a handle / UC id made a full link, youtube.com/... given https://, video links "
           f"kept; a playlist only, another site, words and javascript: give '' ({got if got is not None else pr.stderr.strip()[-200:]})")
    elif not node:
        print("  skip ytLink()'s table: node is not installed here")

    print("5. every ri.* string ri.js uses, in the 7 language files")
    #   (+ the strings ri.js borrows from HOME / the assistant page, by their literal keys - checked in the 7 files too)
    OTHER = ("idx.cat.reap_refs_label", "idx.cat.reap_refs_ph", "nav.assistant", "assist.step.channel", "assist.step.channel_sub",
             "assist.step.autopilot", "assist.step.autopilot_sub", "assist.step.posting", "assist.step.posting_sub")
    ok(all(k in js for k in OTHER), f"ri.js names the strings it borrows by their literal keys ({', '.join(OTHER)})")
    keys = sorted(set(re.findall(r"""\bt\(\s*["'](ri\.[A-Za-z0-9_.]+)["']""", js))
                  | {f"ri.area_{a}" for a in TS.AREAS} | {f"ri.err.{c}" for c in ("off", "gone", "failed")} | set(OTHER))   # (+ the ones ri.js
    #                                                                     builds: t(`ri.area_${it.area}`), t(`ri.err.${k}`) - never
    #                                                                     "ri.area.other": i18n reads <key>.other as a plural form)
    ok(len(keys) >= 10, f"ri.js uses its own strings ({len(keys)})")
    for f in ("en", "de", "es", "fr", "nl", "pt-BR", "ar"):
        d = json.loads(read("app", "static", "i18n", f + ".json"))
        miss = [k for k in keys if not isinstance(d.get(k), str) or not d[k].strip()]
        ok(not miss, f"{f}.json has them all {miss[:4]}")

    print("6. the build card's data: the member's own channel, the channels this PC analyzed (temp folders only)")
    v = c.get("/api/ri").get_json()
    ok(v.get("mine") == {"name": "ZZ Me", "link": "https://youtube.com/@zzme"},
       f"mine: the channel Autopilot knows (its state.json, read locally - no YouTube call) ({v.get('mine')})")
    ok(v.get("analyzed") == [{"id": "zz_ri_comp_new", "name": "ZZ Comp", "link": "https://www.youtube.com/@zzcomp", "niche": "zz deep sea"}],
       "analyzed: one row per channel (its newest analysis) with its full link - never a stopped analysis or the member's own channel "
       f"({json.dumps(v.get('analyzed'))[:240]})")
    os.environ["YTA_REAPER_STYLE"] = "0"
    v = c.get("/api/ri").get_json()
    os.environ.pop("YTA_REAPER_STYLE", None)
    ok("mine" in v and v["mine"] is None and v.get("analyzed") == [],
       "the Reaper's style off on this PC (YTA_REAPER_STYLE=0): no 'Use my channel' chip, no channel listed")

    print("7. the AI assistant card (BETA, ON since the owner's release 2026-11-25): /api/ri's flags.assistant follows YTA_ASSISTANT")
    for val, want in (("1", True), ("0", False)):
        os.environ["YTA_ASSISTANT"] = val
        fa = c.get("/api/ri").get_json()["flags"].get("assistant")
        ok(fa is want, f"YTA_ASSISTANT={val}: flags.assistant is {want} ({fa!r})")
    if keep["YTA_ASSISTANT"] is None:
        os.environ.pop("YTA_ASSISTANT", None)
    else:
        os.environ["YTA_ASSISTANT"] = keep["YTA_ASSISTANT"]
except Exception as e:                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    for k, val in keep.items():
        if val is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = val
    shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not FAILS else 'FAILED: ' + str(len(FAILS))} ({N[0]} checks)")
sys.exit(1 if FAILS else 0)
