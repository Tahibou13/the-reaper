"""VISUAL CUES in GTA 6 scripts (the GTA 6 gameplay section, 2026-11-11): a long-form gta6:* script carries a ## SHOTS row per sentence
(n | ON SCREEN | SOURCE: pack <moment id> / capture cueNN / creator clip / device <...>); the writer gets the official moments per
beat with their ids and the CUE BRIEF; save checks the sheet (meta "cues", cues.json) - studio/gta6.py cue_sheet / cue_check /
cue_line / script_cues / moments_per_beat, studio/scripter.py GTA_SHOTS / _layout / _gta_cues.
    .venv\\Scripts\\python.exe tools\\gta6_cues_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
No network (a connection out fails the run), no headless Claude; Script Reaper files go to a throwaway lab."""
import contextlib, io, json, os, shutil, socket, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
LAB = tempfile.mkdtemp(prefix="g6cues_")
os.environ["YTA_SCRIPT_LAB"] = LAB                                  # Script Reaper requests / scripts go to a throwaway lab
from studio import gta6 as G, scripter as SC

NET = []


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost", "", None):
        NET.append(str(host)); raise OSError(f"gta6_cues_selftest: no network ({host})")
    return _real(self, addr)


socket.socket.connect = _no_net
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


@contextlib.contextmanager
def full_pack():
    """(2026-11-16 review) the writer and the cue sheet are offered only what this PC can show (studio.gta6 _can_show): these checks
    stand in for the whole pack on this PC (empty files) and a fresh job record - this PC's own pack never decides them"""
    keep = G.MEDIA_D, G.STATE_P
    d = tempfile.mkdtemp(prefix="g6cpack_", dir=LAB)
    G.MEDIA_D, G.STATE_P = os.path.join(d, "media"), os.path.join(d, "state.json")
    os.makedirs(G.MEDIA_D)
    for o in G.farm()["official"]:
        open(os.path.join(G.MEDIA_D, o["name"] + ".mp4"), "wb").close()
    try:
        yield
    finally:
        G.MEDIA_D, G.STATE_P = keep


try:
    # ---- the layout: a GTA script gets the ## SHOTS block before ## BEATS, any other script keeps its layout
    lg = SC._layout("gta6:secrets")
    ok("## SHOTS" in lg and lg.index("## SHOTS") < lg.index("## BEATS") and lg.index("## SCRIPT") < lg.index("## SHOTS")
       and "pack <an OFFICIAL MOMENT's id>" in lg and "capture cueNN" in lg, "a gta6:* layout: ## SHOTS after ## SCRIPT, before ## BEATS")
    ok(SC._layout("0101-my-format") == SC.SCRIPT_FORMAT and SC._layout(None) == SC.SCRIPT_FORMAT and "## SHOTS" not in SC.SCRIPT_FORMAT,
       "any other long-form layout is unchanged")

    # ---- a SOURCE cell
    cs = G._cue_source
    ok(cs("pack trailer1:47.53") == {"kind": "pack", "ref": "trailer1:47.53"} and cs("SOURCE: pack [trailer2:90.37]")["ref"] == "trailer2:90.37",
       "SOURCE: pack <id> (with or without brackets / the SOURCE: prefix)")
    ok(cs("SOURCE: pack gp_1121-05519e:6673.03") == {"kind": "pack", "ref": "gp_1121-05519e:6673.03"}
       and cs("pack [gp_1121-05519e:12]")["ref"] == "gp_1121-05519e:12" and cs("pack launch:4.37")["ref"] == "launch:4.37",
       "SOURCE: pack <the member's own gameplay moment> - its id holds a hyphen (bug mwrun863)")
    ok(cs("capture cue7") == {"kind": "capture", "ref": "cue07"} and cs("capture") == {"kind": "capture", "ref": None}
       and cs("cue 12") == {"kind": "capture", "ref": "cue12"} and cs("own gameplay")["kind"] == "capture",
       "SOURCE: capture cueNN (numbered cue01 ..., a bare capture = no id yet)")
    ok(cs("device map of Leonida")["kind"] == "device" and cs("device map of Leonida")["ref"] == "map of Leonida"
       and cs("creator clip (their HUD)")["kind"] == "creator" and cs("whatever this is")["kind"] == "?",
       "SOURCE: device / creator clip / unreadable")

    # ---- the cue sheet of a script
    have_pack = bool(G.shot_list(True, False))
    MD = ("# Five Secrets Nobody Found\nTITLES: a | b | c\n## SCRIPT\nThere is an alligator in the swamp. It waits under the old pier "
          "at night. Most players drive past it. Here is how you reach it. Bring a boat.\n"
          "## SHOTS\n1 | ON SCREEN: the alligator in the swamp, close-up | SOURCE: pack trailer1:47.53\n"
          "| 2 | the old pier at night, wide, minimap on | capture |\n3 | gameplay | capture cue02\n"
          "5 | first person, steering the airboat into the swamp | who knows\n"
          "## BEATS\n0 | hook | open loop | the swamp\n")
    sh = G.cue_sheet(MD)
    ok(len(sh["sentences"]) == 5 and sh["rows"] == 4 and sh["shots"] and sh["missing"] == [4] and sh["generic"] == [3]
       and sh["unknown"] == [5], f"cue sheet: rows by sentence number, one missing (4), one vague (3), one with no source (5) ({sh})")
    ok(sh["cues"][1]["sentence"] == "It waits under the old pier at night." and sh["cues"][0]["on"].startswith("the alligator"),
       "...each row tied to its sentence, 'ON SCREEN:' prefix and table pipes read")
    summ, rows = G.cue_check(MD)
    caps = [r for r in rows if r["kind"] == "capture"]
    ok(summ["sentences"] == 5 and summ["with_cue"] == 2 and summ["sources"]["pack"] == 1 and summ["sources"]["capture"] == 2
       and [c["ref"] for c in caps] == ["cue01", "cue02"] and summ["captures"] == 2,
       f"cue check: 2 of 5 good, a bare capture numbered cue01 (cue02 is taken) ({summ}, {[c['ref'] for c in caps]})")
    line = G.cue_line(summ)
    ok(line.startswith("cues: 2/5 sentences have a visual cue") and "2 shot(s) to record" in line and "sentences 3, 4, 5" in line,
       f"the cue line names the count, the shots to record and the sentences to fix ({line})")
    bad = MD.replace("pack trailer1:47.53", "pack trailer9:1.00")
    if have_pack:
        ok(G.cue_sheet(bad)["bad_pack"] == [1], "a moment id the pack does not have is flagged")
        with full_pack():
            s2, r2 = G.cue_check(MD.replace("| 2 | the old pier at night, wide, minimap on | capture |",
                                            "2 | the alligator in the swamp, close-up | capture"))
        ok(r2[1].get("suggest") == "trailer1:47.53", f"a capture row an official moment shows well gets it as a suggestion ({r2[1]})")
    else:
        print("(no footage pack descriptions here: the pack-id checks are skipped)")
    none_md = "# T\n## SCRIPT\nOne. Two.\n## BEATS\n0 | a | b | c\n"
    s3, _ = G.cue_check(none_md)
    ok(not s3["block"] and s3["missing"] == [1, 2] and "no ## SHOTS block" in G.cue_line(s3), "a GTA script with no ## SHOTS block: said")
    ab_md = ("# T\n## SCRIPT\nDrive to Mt. Chiliad at 3 a.m. and wait. The UFO shows up.\n## SHOTS\n1 | the cable car | capture cue01\n"
             "2 | the UFO over the summit | capture cue02\n## BEATS\n0 | a | b | c\n")
    s4, _ = G.cue_check(ab_md)
    ok(s4["split"] == [1, 2] and "ends on an abbreviation" in G.cue_line(s4) and not summ["split"],
       f"save: a sentence cut at an abbreviation (Mt. / a.m.) is named - the ## SHOTS numbers after it drift ({s4['split']})")
    real = [G.cue_check("# T\n## SCRIPT\n" + t + "\n")[0]["split"] for t in (
        "Can you swim in GTA 6? The answer is no. But you can dive. Here is why.",
        "¿Se puede nadar en GTA 6? No. Pero puedes bucear. Y eso cambia todo.",
        "Go there at 3 a.m. Then wait for the fog.", "Number eight. No. 7 is the UFO. Then the ghost.")]
    ok(real == [[], [], [], [2]], f"...never a real sentence end: 'the answer is no.', Spanish 'No.', '3 a.m.' then a new sentence - "
                                  f"'No.' only before a number (No. 7) (review) ({real})")

    # ---- SAYS: a row is placed by its sentence's first words, not by the writer's number (the GTA 5 training script, 2026-11-11:
    #      its rows drifted 1-2 sentences after the writer merged "Number four." into the next sentence, skipped one, split one)
    sy_md = ("# T\n## SCRIPT\nNumber four. Finish the game one hundred percent, and UFOs show up. One hovers over Mount Chiliad. "
             "You can't touch it. Eat one, and you control an animal. Eat one, and you become the Sasquatch.\n## SHOTS\n"
             "1 | SAYS: Number four. Finish the game | ON SCREEN: counter 4, the stats page at 100 percent | SOURCE: capture cue22\n"
             "2 | SAYS: One hovers over Mount Chiliad | ON SCREEN: the UFO over Mount Chiliad in a storm | SOURCE: capture cue23\n"
             "3 | SAYS: One hovers over | ON SCREEN: a second row for the same sentence | SOURCE: capture cue40\n"
             "3 | SAYS: You can't touch it | ON SCREEN: the player standing under the UFO | SOURCE: capture cue24\n"
             "4 | SAYS: Eat one, and you control | ON SCREEN: the player eating a peyote plant | SOURCE: capture cue26\n"
             "5 | SAYS: Eat one, and you become | ON SCREEN: the Sasquatch walking in the snow | SOURCE: capture cue31\n"
             "## BEATS\n0 | a | b | c\n")
    sy = G.cue_sheet(sy_md)
    by = {c["n"]: c.get("ref") for c in sy["cues"]}
    ok(by == {1: "cue22", 2: "cue22", 3: "cue23", 4: "cue24", 5: "cue26", 6: "cue31"} and sy["missing"] == [] and sy["says"] == 6,
       f"SAYS: rows go to the sentence their words open, whatever their number; a quote that runs past 'Number four.' covers the "
       f"next sentence too; a 2nd row for a sentence is ignored; two sentences opening 'Eat one, and you' told apart by order ({by})")
    sm = G.cue_sheet(sy_md.replace("SAYS: You can't touch it", "SAYS: Nobody wrote this"))
    ok(sm["says_miss"] == [3] and {c["n"]: c.get("ref") for c in sm["cues"]}.get(3) == "cue23" and 4 in sm["missing"],
       f"...a SAYS that opens no sentence is named; its number never takes a sentence a row claimed by its words, so the "
       f"sentence it meant shows as missing ({sm['says_miss']}, missing {sm['missing']})")
    s_sy, _ = G.cue_check(sy_md)
    ok(not s_sy["drift"] and not s_sy["says_miss"] and "drifted" not in G.cue_line(s_sy), "...a SAYS sheet: no drift warning")

    def placed(script, rows, extra=""):
        md_ = ("# T\n## SCRIPT\n" + script + "\n## SHOTS\n" + "".join(f"{i + 1} | SAYS: {q} | ON SCREEN: shot {i + 1} on screen | "
               f"SOURCE: capture{extra or f' cue{i + 1:02d}'}\n" for i, q in enumerate(rows)) + "## BEATS\n0 | a | b | c\n")
        sh_ = G.cue_sheet(md_)
        return {c["n"]: c.get("ref") for c in sh_["cues"]}, sh_, md_
    an, an_sh, _ = placed("You can rob a bank in Vice City. You can rob a gas station on the highway. You can rob a jewelry store "
                          "downtown.", ["You can rob a"] * 3)
    ok(an == {1: "cue01", 2: "cue02", 3: "cue03"} and an_sh["missing"] == [],
       f"...three sentences opening alike ('You can rob a' x3): one row each, in order - never all on the first (review) ({an})")
    eat, _sh, _ = placed("Number three. Eat one, and you control an animal. Find them all. Eat one, and you become the Sasquatch.",
                         ["Number three.", "Eat one, and you", "Find them all", "Eat one, and you"])
    ok(eat == {1: "cue01", 2: "cue02", 3: "cue03", 4: "cue04"}, f"...a 4-word opening used twice, 2 sentences apart: each on its own ({eat})")
    why, why_sh, _ = placed("Why would Rockstar do this? Why? Because money talks.", ["Why would Rockstar do", "Why", "Because money talks"])
    ok(why == {1: "cue01", 2: "cue02", 3: "cue03"}, f"...a one-word sentence ('Why?') and its one-word quote (review) ({why})")
    ru, ru_sh, _ = placed("GTA 6 выйдет в мае. GTA 6 покажет "
                          "Вайс-Сити. GTA 6 вернёт Лусию.",
                          ["GTA 6 выйдет", "GTA 6 покажет",
                           "GTA 6 вернёт"])
    ar, ar_sh, _ = placed("مرحبا بكم في قناتنا. "
                          "تصدر GTA 6 في عام 2026.",
                          ["مرحبا بكم في", "تصدر GTA 6 في"])
    ok(ru == {1: "cue01", 2: "cue02", 3: "cue03"} and not ru_sh["says_miss"] and ar == {1: "cue01", 2: "cue02"} and not ar_sh["says_miss"],
       f"...Russian and Arabic quotes copied exactly: every row on its sentence, no false 'copy the words' warning (review) ({ru}, {ar})")
    ok(G._wtoks("GTA6は来年") == ["g", "t", "a", "6", "は", "来", "年"] and G._wtoks("Don’t stop") == ["don", "t", "stop"],
       "...Japanese / Chinese read letter by letter (no spaces between words), a curly apostrophe like a straight one")
    _b, _bsh, bmd = placed("Number four. Finish the game one hundred percent. One hovers over Mount Chiliad.",
                           ["Number four. Finish the game", "One hovers over Mount Chiliad"], extra=" ")
    bs, _ = G.cue_check(bmd)
    brefs = {c["n"]: c.get("ref") for c in G.cue_check(bmd)[1]}
    ok(bs["captures"] == 2 and brefs[1] == brefs[2] != brefs[3],
       f"...a bare 'capture' row whose quote covers 2 sentences: ONE shot to record, the same cue on both (review) ({brefs})")
    dr_sents = ["The ghost waits on Mount Gordo at night.", "Players have argued about the mural since 2013.",
                "The egg symbol means full completion of the story.", "UFOs hover over Mount Chiliad in a storm at dawn.",
                "A cloaked UFO floats above Fort Zancudo near Sandy Shores.", "Peyote plants hide across the map for players.",
                "Eat a peyote plant and you control an animal.", "Golden peyote plants glow on the hillside in fog."]
    dr_rows = ["the ghost on Mount Gordo at night, wide", "the egg symbol on the mural, completion, close-up",
               "UFO hovering over Mount Chiliad storm dawn", "cloaked UFO above Fort Zancudo, Sandy Shores",
               "pause map with peyote plants across the map", "eating a peyote plant, control an animal",
               "golden peyote plants glowing on a hillside, fog", "the list card of all ten"]
    dr_md = ("# T\n## SCRIPT\n" + " ".join(dr_sents) + "\n## SHOTS\n" +
             "".join(f"{i + 1} | ON SCREEN: {r} | SOURCE: capture cue{i + 1:02d}\n" for i, r in enumerate(dr_rows)) + "## BEATS\n0 | a | b | c\n")
    s_dr, _ = G.cue_check(dr_md)
    ok(len(s_dr["drift"]) >= 3 and "drifted" in G.cue_line(s_dr) and 1 not in s_dr["drift"],
       f"numbered rows (no SAYS) one sentence behind from row 2: the drift is named - the row COUNT still matches ({s_dr['drift']})")
    al_md = ("# T\n## SCRIPT\n" + " ".join(dr_sents) + "\n## SHOTS\n" + "".join(
        f"{i + 1} | ON SCREEN: {s.rstrip('.')}, wide | SOURCE: capture cue{i + 1:02d}\n" for i, s in enumerate(dr_sents)) + "## BEATS\n0 | a | b | c\n")
    s_al, _ = G.cue_check(al_md)
    ok(s_al["drift"] == [] and not summ["drift"], f"...rows on their own sentences: no drift warning ({s_al['drift']})")

    # ---- the writer's official moments: the topic's + each beat's, ids shown, no repeats
    if have_pack:
        cat = {"structure": [{"beat": "the alligator", "what_happens": "a swamp creature"}, {"beat": "Vice City beach at night"},
                             {"beat": "the alligator", "what_happens": "a swamp creature"}]}
        with full_pack():
            ms = G.moments_per_beat(cat, "secrets nobody found")
        ids = [m["id"] for m in ms]
        ok(len(ids) == len(set(ids)) and "trailer1:47.53" in ids and any(i.startswith("trailer2:9") for i in ids) and len(ids) <= 20,
           f"moments per beat: each beat's own moments, no repeats ({ids})")
        ok(G._moment_line(ms[0]).startswith(f"[{ms[0]['id']}] "), "a moment line carries its id (the ## SHOTS row cites it)")

    # ---- write -> the request's notes + prompt; save -> meta "cues" + cues.json
    r = G.write("secrets", "Five secrets nobody found in the swamp", minutes=12)
    ok(G.CUE_BRIEF in r["args"]["notes"], "a long-form GTA request carries the CUE BRIEF")
    rs = G.write("s_detail", "The billboard in Vice City")
    ok(G.CUE_BRIEF not in rs["args"]["notes"], "...a GTA Short does not (it has its own ## SHOTS layout)")
    pr = open(SC.build_prompt(SC._j(SC.D("requests", r["id"] + ".json"))), encoding="utf-8").read()
    ok("## SHOTS" in pr and pr.index("## SHOTS") < pr.index("## BEATS") and "VISUAL CUES" in pr,
       "the GTA request's prompt asks for the ## SHOTS cue sheet")
    ans = os.path.join(LAB, "answer.md")
    open(ans, "w", encoding="utf-8").write(MD)
    sid, out = quiet(SC.save, r["id"], ans)
    meta = SC._j(SC.D("scripts", sid, "meta.json"), {})
    cj = SC._j(SC.D("scripts", sid, "cues.json"), {})
    ok(meta.get("cues", {}).get("with_cue") == 2 and len(cj.get("cues") or []) == 4 and cj["summary"]["sentences"] == 5,
       f"save keeps the cue summary in meta and the rows in cues.json ({meta.get('cues')})")
    ok("cues: 2/5 sentences have a visual cue" in out, "save prints the cue line")
    ok("## SHOTS" in open(SC.D("scripts", sid, "script.md"), encoding="utf-8").read()
       and "alligator in the swamp, close-up" not in SC.narration(MD), "script.md keeps the cue sheet; the narration never reads it")
    msg = G.script_cues(sid)
    ok(msg.startswith("cues: 2/5") and "cue01" in msg, f"python -m studio.gta6 cues <sid>: checked again, rows shown ({msg[:80]})")
    try:
        G.script_cues("nope"); code = 0
    except SystemExit as e:
        code = e.code
    ok(code and "no script nope" in str(code), "...a script that does not exist is said")

    # ---- step 3: recordings tagged with a cue -> place gives them to that cue's lines first (temp gameplay folder + project)
    ok(G.cue_id(7) == "cue07" and G.cue_id("cue7") == "cue07" and G.cue_id("07") == "cue07" and G.cue_id("Cue12_secret_room.mp4") == "cue12"
       and G.cue_id("my_cue03-pier.mov") == "cue03" and G.cue_id("gen02_vice_night.mp4") == "gen02" and G.cue_id("rescue7.mp4") is None
       and G.cue_id("") is None and G.cue_id(0) is None, "cue ids: 7 / cue7 / 07 / a cueNN or genNN file name; 'rescue7' is no cue")
    ok(G.cue_id("cue04_old_gen_30_fps_ps5.mp4") == "cue04" and G.cue_id("cue04_next_gen_4k.mp4") == "cue04"
       and G.cue_id("gen00_cue05.mp4") == "cue05",
       "...the id that comes FIRST in the name wins: a shot's words with 'gen 30' in them never make it filler shot gen30 (review)")
    import subprocess
    keep_root, keep_gp = G.ROOT, G.GP_D
    TR = os.path.join(LAB, "root")
    G.ROOT, G.GP_D = TR, os.path.join(TR, "library", "gta6", "gameplay")
    try:
        clip = os.path.join(LAB, "cue01_pier_at_night.mp4")
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=10:d=8", "-c:v", "libx264",
                            "-pix_fmt", "yuv420p", clip], capture_output=True)
        if r.returncode or not os.path.exists(clip):
            print("(no ffmpeg here: the placing checks are skipped)")
        else:
            def add(game, cue=None, script=None, moments=(), name=None):
                gid = G.gameplay_add(clip, name=name, game=game, cue=cue, script=script)
                json.dump({"shots": [dict(a=a, b=b, d=d, tags=d.split()[:3], violence=0) for a, b, d in moments]},
                          open(os.path.join(G.GP_D, gid, "tags.json"), "w"))
                return gid
            g5 = add("gta5", moments=[(0, 4, "the pier at night"), (4, 8, "a ladder under the pier")])     # cue from the file name
            g5b = add("gta5", cue="2", script="other-script", moments=[(0, 8, "a boat on the sea")])
            g6 = add(None, cue=1, script=sid, moments=[(0, 4, "a beach at night in Vice City"), (4, 8, "neon street")])
            m5 = G._j(os.path.join(G.GP_D, g5, "meta.json"), {})
            ok(m5.get("cue") == "cue01" and m5.get("game") == "gta5" and "script" not in m5
               and G._j(os.path.join(G.GP_D, g6, "meta.json"), {}).get("script") == sid,
               "gameplay add: the cue from --cue or the file name, the script it was made for, the game")
            import shutil as _sh
            tmpup = os.path.join(LAB, "upload_tmp_x1y2.mp4"); _sh.copy(clip, tmpup)   # a page upload: a temp file, the member's name kept
            gup = G.gameplay_add(tmpup, name="cue04_beach_at_dawn", move=True)
            ok(G._j(os.path.join(G.GP_D, gup, "meta.json"), {}).get("cue") == "cue04",
               "a page upload (temp file) takes the cue from the member's own file name")
            G.gameplay_remove(gup)
            r5, r6 = G.cue_recordings("gta5"), G.cue_recordings("gta6")
            ok([m["a"] for m in r5.get("cue01", [])] == [0, 4] and "cue02" in r5 and list(r6) == ["cue01"]
               and r6["cue01"][0]["id"].startswith(f"gp_{g6}:") and "cue02" not in G.cue_recordings("gta5", script="this-script"),
               "cue recordings: per game, moments in order; a recording made for another script's list is left out")
            # needs_pack: a GTA 5 capture is no GTA 6 footage (a GTA 6 video must still get the official pack)
            PJ = lambda slug, *p: os.path.join(TR, "projects", slug, *p)
            S6 = ["GTA 6 has a secret pier in Vice City.", "Go there at night in GTA 6.", "Lucia waits in Leonida.",
                  "Jason drives the coast of Leonida in GTA 6."]
            def project(slug, sents, md, job=None):
                os.makedirs(PJ(slug), exist_ok=True)
                words, t, shots = [], 0.0, []
                for i, s in enumerate(sents):
                    shots.append({"id": i + 1, "start": round(t, 2), "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []})
                    for w in s.split():
                        words.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.4
                    t += 0.6
                json.dump({"duration": round(t, 2), "words": words}, open(PJ(slug, "words.json"), "w"))
                json.dump({"style": "gta_countdown", "gta6": True, "shots": shots}, open(PJ(slug, "plan.json"), "w"))
                open(PJ(slug, "script.md"), "w", encoding="utf-8").write(md)
                if job:
                    json.dump({"options": job}, open(PJ(slug, "job.json"), "w"))
            md6 = ("# T\n## SCRIPT\n" + " ".join(S6) + "\n## SHOTS\n1 | the pier at night, wide | capture cue01\n"
                   "2 | the pier at night, walk-up | capture cue01\n3 | Lucia, close-up | device name tag\n"
                   "4 | the coast road from a car | capture cue09\n## BEATS\n0 | a | b | c\n")
            project("p6", S6, md6, {"script_id": sid})
            keep_pack = G.pack
            G.pack = lambda: []                                    # no official pack on this "PC"
            gl = G.gameplay_list
            G.gameplay_list = lambda: [g for g in gl() if g.get("game") == "gta5"]
            ok(G.needs_pack("p6"), "needs_pack: only GTA 5 captures on the PC - a GTA 6 video still needs the official pack")
            S5r = ["GTA 5 hides a ghost on Mount Gordo.", "In GTA 5 she stands on a rock.", "GTA 5 players walk past her.",
                   "GTA 5 shows her only at night."]
            project("p5r", S5r, "# T\n## SCRIPT\n" + " ".join(S5r) + "\n## BEATS\n0 | a | b | c\n")
            _p5 = json.load(open(PJ("p5r", "plan.json"))); _p5.pop("gta6", None)      # judged by its lines, like the real one
            json.dump(_p5, open(PJ("p5r", "plan.json"), "w"))
            plan5r, rows5r = G._lines("p5r")
            ok(G._gta_project(plan5r, rows5r) and not G.needs_pack("p5r"),
               "...a GTA 5 video ('GTA 5' on every line: it still counts for place / the GTA steps) needs NO GTA 6 pack - its trailers "
               "never go on lines about another game (the GTA 5 training video was refused for it)")
            from studio import gtakit as GK
            class _Ctx:
                pass
            c5, c6, cx = _Ctx(), _Ctx(), _Ctx()
            c5.hf, c6.hf, cx.hf = PJ("p5r_p1", "hf"), PJ("p6", "hf"), os.path.join(TR, "a_demo_page", "hf")
            ok(not G.six_video(plan5r, rows5r) and GK.no_six(c5, "GTA 5", "GTA 6") == ("GTA 5", "")
               and GK.no_six(c6, "GTA 5", "GTA 6") == ("GTA 5", "GTA 6") and GK.no_six(cx, "GTA 5", "GTA 6") == ("GTA 5", "GTA 6"),
               "game chips: a GTA 5 video's render part drops the 'GTA 6' chip (the hook count showed it by default); a GTA 6 video "
               "and a demo page keep both")
            from studio import hf_build as HB
            ok(GK.gameplay({"gta6": "gp_1111-92d3db:0.00"}) and not GK.gameplay({"gta6": "trailer1:47.53"})
               and not GK.gameplay({"gta6": "gp_x:0.00", "hud": False}) and not GK.gameplay({})
               and "scale:1.012" in HB.motion_js("#s16", "hud", 48.5, 3.0) and "scale:1.4" not in HB.motion_js("#s16", "hud", 48.5, 9.0)
               and "scale:1.14" in HB.motion_js("#s9", "video", 1.0, 3.0),
               "a My-gameplay shot (its HUD is the proof) drifts 1.2 % - never the 1.04-1.40 push that cropped the training video's "
               "minimap + ability bar; other footage keeps the push")
            from studio import premiere as PR
            class _C:
                w, h = 1920, 1080
            at_h, j_h = PR._lf_cam("hud", 0.0, 6.0, {"v": {"w": 1920, "h": 1080}}, _C)
            ok(round(at_h(0)[0], 3) == 1.0 and round(at_h(6)[0], 3) == 1.012 and j_h == [],
               "...and the Premiere / CapCut / fast export's camera matches it (they cropped the HUD the render kept - review)")
            # (2026-11-16, bug mwjmxkk5) the official pack: every official shot ONE slow push to 1.06 (its whole picture stays on
            # screen); a pack moment tagged HUD (the Extended Look's minimap / money / stars) the HUD drift - by its OWN "hud" flag,
            # never by calling a pack moment "gameplay" (gtakit.gameplay is the member's own / a creator's recording)
            def _t(fn):
                try:
                    return fn()
                except Exception as e:                     # noqa: BLE001 - (the code before the fix: a FAIL line, never a crash)
                    return f"{type(e).__name__}: {e}"
            pm = _t(lambda: [GK.pack_moment(e) for e in ({"gta6": "trailer2:41.00"}, {"gta6": "extended:770.03"}, {"gta6": "gp_x:1.00"},
                                                         {"gta6": "trailer2"}, {})])
            ok(pm == [True, True, False, False, False],
               f"an official pack moment = sources.json \"gta6\": \"<video>:<seconds>\" - never a My-gameplay / creator id (gp_...) ({pm})")
            hw = _t(lambda: [GK.hud_whole({"gta6": "extended:770.03", "hud": True}), GK.gameplay({"gta6": "extended:770.03", "hud": True}),
                             GK.hud_whole({"gta6": "trailer1:47.53"}), GK.hud_whole({"gta6": "gp_1111-92d3db:0.00"}),
                             GK.hud_whole({"gta6": "gp_x:0.00", "hud": False})])
            ok(hw == [True, False, False, True, False],
               f"a pack moment tagged HUD keeps its HUD whole by its own \"hud\": true (gtakit.hud_whole) - it is never \"gameplay\" (the "
               f"member's own / a creator's recording); an official moment without it does not, My gameplay still does ({hw})")
            mj = _t(lambda: [HB.motion_js("#s1", "pack", 1.0, 9.0, fm=f) for f in (None, "push:1.8", "punch", "push")])
            ok(isinstance(mj, list) and mj[0].count("tl.fromTo(") == 1 and 'tl.fromTo("#s1",{scale:1},{scale:1.06,duration:9.000,ease:"none"},1.000);' == mj[0]
               and not any(x in mj[0] for x in ("1.14", "1.28", "1.4")) and mj[1:] == [mj[0]] * 3,
               f"an official pack shot: ONE slow push 1.00 -> 1.06 over the whole shot, never the jump-cut punch-ins; a style's push:1.8 "
               f"stops at 1.06 (1.162 uncapped), punch / push are the pack push ({mj if not isinstance(mj, list) else mj[0]})")
            cam = _t(lambda: (lambda a, j, a2, j2: (round(a(0)[0], 4), round(a(3)[0], 4), round(a(6)[0], 4), j, round(a2(6)[0], 4), j2))(
                *PR._lf_cam("pack", 0.0, 6.0, {"v": {"w": 1920, "h": 1080}}, _C),
                *PR._lf_cam("pack:push:1.8", 0.0, 6.0, {"v": {"w": 1920, "h": 1080}}, _C)))
            ok(cam == (1.0, 1.03, 1.06, [], 1.06, []),
               f"...the Premiere / CapCut / Fast export camera plays the same push: 1.0 -> 1.06 over 6 s, no jump; push:1.8 capped at 1.06 ({cam})")
            G.gameplay_list = gl
            ok(not G.needs_pack("p6"), "...a GTA 6 capture of the member's own is footage (no pack needed)")
            sents, cmap = G.project_cues("p6")
            plan, rows = G._lines("p6")
            smap = G._row_sentences(rows, sents)
            ok(smap == {0: 1, 1: 2, 2: 3, 3: 4} and cmap[1]["ref"] == "cue01" and cmap[4]["ref"] == "cue09",
               f"each shot's line found in the script's sentences ({smap})")
            json.dump({"title": "GTA 6 secrets nobody noticed", "options": {"script_id": sid}}, open(PJ("p6", "job.json"), "w"))
            sb = G.show_block("p6")
            ok("VISUAL CUES" in sb and "4 cues, 2 shots to record" in sb and "studio.gta6 capture p6" in sb and "optin p6" in sb,
               "app.status show: a GTA video's steps say its script has visual cues, the shot list to record and the opt-in")
            picks, out = quiet(G.place, "p6", dry=True)
            ok(picks.get("1", (0, 0, 0, {}))[3].get("id") == f"gp_{g6}:0.00" and picks.get("2", (0, 0, 0, {}))[3].get("id") == f"gp_{g6}:4.00"
               and "its visual cue (cue01)" in out,
               f"place: the recording made for cue01 goes on cue01's two lines, its moments in order ({ {k: v[3]['id'] for k, v in picks.items()} })")
            ok(all(v[3].get("game", "gta6") == "gta6" for v in picks.values()), "...a GTA 6 video never gets a GTA 5 capture on a GTA 6 line")
            S5 = ["In GTA 5 there is a ladder under the pier.", "Climb it at night.", "Then take a boat to the island."]
            md5 = ("# T5\n## SCRIPT\n" + " ".join(S5) + "\n## SHOTS\n1 | the pier at night | capture cue01\n"
                   "2 | a ladder under the pier, close-up | capture cue01\n3 | a boat on the sea | capture cue02\n## BEATS\n0 | a | b | c\n")
            project("p5", S5, md5, {"script_id": "this-script"})
            p5, out5 = quiet(G.place, "p5", dry=True, game="gta5")
            ok(p5.get("1", (0, 0, 0, {}))[3].get("id") == f"gp_{g5}:0.00" and p5.get("2", (0, 0, 0, {}))[3].get("id") == f"gp_{g5}:4.00"
               and all(v[3].get("game") == "gta5" for v in p5.values()),
               f"place --game gta5 (the rehearsal): the GTA 5 captures by cue on every line ({ {k: v[3]['id'] for k, v in p5.items()} })")
            ok(p5.get("3", (0, 0, 0, {}))[3].get("id") != f"gp_{g5b}:0.00" or "cue02" not in out5,
               "...a recording made for ANOTHER script's cue02 is not taken as this script's cue02")
            ok("the hook's own recording" not in out5, "...lines that have their own match keep it (the hook fallback is a fallback only)")
            S5n = ["In GTA 5 there is a ladder under the pier.", "Nobody ever talks about it.", "Somebody built it long ago.",
                   "Most players never look.", "Go back to the pier at night."]
            md5n = ("# T5n\n## SCRIPT\n" + " ".join(S5n) + "\n## SHOTS\n1 | SAYS: In GTA 5 there is | ON SCREEN: the pier at night | "
                    "SOURCE: capture cue01\n2 | SAYS: Nobody ever talks about | ON SCREEN: list card | SOURCE: device list card\n"
                    "3 | SAYS: Somebody built it long | ON SCREEN: name card | SOURCE: device name card\n4 | SAYS: Most players never "
                    "look | ON SCREEN: count card | SOURCE: device number card\n5 | SAYS: Go back to the | ON SCREEN: the pier at "
                    "night again | SOURCE: capture cue01\n## BEATS\n0 | a | b | c\n")
            project("p5n", S5n, md5n, {"script_id": "this-script"})
            pn, outn = quiet(G.place, "p5n", dry=True, game="gta5")
            ok(str(pn.get("5", (0, 0, 0, {}))[3].get("id", "")).startswith(f"gp_{g5}:") and "its visual cue (cue01)" in outn,
               f"a cue's own recording goes on EVERY line of that cue, also 4 lines later (a still after its 1st use) - the training "
               f"video's payoff line got a gunfight while the ghost's recording sat 45 lines earlier ({ {k: v[3]['id'] for k, v in pn.items()} })")
            S5h = ["Nobody talks about this one.", "In GTA 5 there is a ladder under the pier.", "Climb it at night."]
            md5h = ("# T5h\n## SCRIPT\n" + " ".join(S5h) + "\n## SHOTS\n1 | SAYS: Nobody talks about this | ON SCREEN: a hidden "
                    "corner, wide | SOURCE: capture cue09\n2 | SAYS: In GTA 5 there is | ON SCREEN: the pier at night | SOURCE: capture "
                    "cue01\n3 | SAYS: Climb it at night | ON SCREEN: a ladder under the pier | SOURCE: capture cue01\n## BEATS\n0 | a | b | c\n")
            project("p5h", S5h, md5h, {"script_id": "this-script"})
            ph, outh = quiet(G.place, "p5h", dry=True, game="gta5")
            ok(str(ph.get("1", (0, 0, 0, {}))[3].get("id", "")).startswith(f"gp_{g5}:") and "the hook's own recording (cue01)" in outh,
               f"an opening line nothing fits (its cue unrecorded) gets the hook's own recording - never a card in the first 7 s "
               f"(the training video opened on 6 s of cards) ({ {k: v[3]['id'] for k, v in ph.items()} })")
            S6g = ["GTA 6 has a secret pier in Vice City.", "In GTA 5 the cops gave up fast.", "Lucia waits in Leonida at night."]
            md6g = ("# T6g\n## SCRIPT\n" + " ".join(S6g) + "\n## SHOTS\n1 | SAYS: GTA 6 has a secret | ON SCREEN: the old pier at night,"
                    " wide | SOURCE: capture cue01\n2 | SAYS: In GTA 5 the cops | ON SCREEN: a GTA 5 police chase | SOURCE: capture cue05\n"
                    "3 | SAYS: Lucia waits in Leonida | ON SCREEN: Lucia at night | SOURCE: capture cue06\n## BEATS\n0 | a | b | c\n")
            project("p6g", S6g, md6g, {"script_id": sid})
            pg, outg = quiet(G.place, "p6g", dry=True)
            ok("2" not in pg, f"...never a GTA 6 recording on a GTA 5 line inside the first 7 s of a GTA 6 video "
                              f"({ {k: v[3]['id'] for k, v in pg.items()} })")
            try:
                quiet(G.place, "p5", dry=True, game="rdr2"); code = 0
            except SystemExit as e:
                code = e.code
            ok(code and "no RDR2 capture" in str(code), "place --game <a game with no capture>: said")
            G.pack = keep_pack

            # ---- step 2: the capture list - on the day before GTA 6's release day (WHERE is TBD only before it: with today's
            # clock this check failed from launch day 2026-11-19 on), then once on launch day (WHERE = the place the cue names)
            import datetime as _dtm
            keep_today = os.environ.get("YTA_GTA6_TODAY")
            launch = G._d(G.farm()["dates"]["launch"])
            try:
                os.environ["YTA_GTA6_TODAY"] = (launch - _dtm.timedelta(days=1)).isoformat()
                cap = G.capture(sid)
                os.environ["YTA_GTA6_TODAY"] = launch.isoformat()
                c1_after = next((i for i in G.capture(sid, write_files=False)["cues"] if i["cue"] == "cue01"), {})
            finally:
                os.environ.pop("YTA_GTA6_TODAY", None)
                if keep_today is not None:
                    os.environ["YTA_GTA6_TODAY"] = keep_today
            ok("TBD" not in c1_after.get("where", "TBD") and c1_after.get("file") and c1_after.get("when"),
               f"...from GTA 6's release day on: WHERE is no longer TBD ({c1_after.get('where')})")
            c1 = next((i for i in cap["cues"] if i["cue"] == "cue01"), {})
            ok([i["cue"] for i in cap["cues"]] == ["cue01", "cue02"] and c1.get("priority") == 1 and c1.get("recorded") == [g6]
               and c1["file"].startswith("cue01_old_pier_night") and "TBD" in c1["where"] and "night" in c1["when"]
               and any("HUD ON" in h for h in c1["how"]) and any("7-second" in h for h in c1["how"]) and c1["seconds"] >= 6,
               f"capture list: per cue its lines, file name, WHERE TBD before launch, WHEN from the cue, HUD on for a how-to line, the "
               f"hook rule, recorded ({c1})")
            names = [G._cap_name(t) for t in ("counter 10 top-left, Michael on a Los Santos street, wide, minimap only",
                                              "close-up of the health bar under the minimap stopped at half after a fall",
                                              "the station mural, wide then detail, red ring on the UFO (WHAT)",
                                              "counter 6 top-left, Lester's house, wide, then Lester at the table (ENTRY)")]
            ok(names == ["michael_los_santos_street", "health_bar_minimap_stopped_half", "station_mural_ufo", "lester_s_house_table"],
               f"...a file name is its subject: the on-screen devices (counter 10 top-left, a red ring), the line kind (ENTRY), framing and small words out ({names})")
            ok(cap["todo"] == 1 and cap["done"] == 1 and len(cap["generic"]) == 4 and cap["generic"][0]["cue"] == "gen01",
               "...what is still to record, and the 4 filler shots")
            md_cap = open(SC.D("scripts", sid, "CAPTURE.md"), encoding="utf-8").read()
            ok("[x] cue01" in md_cap and "[ ] cue02" in md_cap and f"--script {sid}" in md_cap and "OPENS THE VIDEO" in md_cap
               and os.path.exists(SC.D("scripts", sid, "capture.json")), "CAPTURE.md: a checklist with the add command, capture.json")
            c5 = G.capture("p5", game="gta5")
            ok(c5["game"] == "gta5" and "TBD" not in c5["cues"][0]["where"] and "Vespucci" in json.dumps(c5["generic"])
               and os.path.exists(PJ("p5", "CAPTURE.md")), "capture <project> --game gta5: GTA 5 places and filler, written in the project")
            try:
                G.capture("nope"); code = 0
            except SystemExit as e:
                code = e.code
            ok(code and "no script or project" in str(code), "capture: an unknown target is said")

            # ---- the page: My gameplay's checklist (capture_view) + the drop zone's game / shot / script fields
            cv = G.capture_view()
            ok(cv and cv["script"] == sid and cv["total"] == 2 and cv["done"] == 1 and [c["cue"] for c in cv["cues"]] == ["cue01", "cue02"]
               and cv["cues"][0]["recorded"] and len(cv["generic"]) == 4 and "what" not in cv["generic"][0],
               f"capture_view: the newest GTA script's shots to record, recorded or not, + the 4 filler shots (their names come from the "
               f"page's own strings) ({cv and {k: cv[k] for k in ('script', 'done', 'total')}})")
            ok(G.capture_view() is cv, "...cached while the script and the recordings stay the same (the page polls)")
            import io
            from flask import Flask
            from app import gta6_api as GA
            calls = []
            keep = (G.gameplay_add, GA.threading.Thread, GA._view)
            class _NoThread:
                def __init__(self, *a, **k): pass
                def start(self): pass
            try:
                G.gameplay_add = lambda path, name=None, move=False, game=None, cue=None, script=None: calls.append(
                    (name, game, cue, script)) or "1111-aaaaaa"
                GA.threading.Thread, GA._view = _NoThread, (lambda: {"ok": True})
                fa = Flask("g6cues"); fa.register_blueprint(GA.bp)
                cl = fa.test_client()
                up = lambda files, **form: cl.post("/api/gta6/gameplay", data=dict(form, video=[(io.BytesIO(b"x"), n) for n in files]),
                                                   content_type="multipart/form-data")
                r1 = up(["my_take.mp4"], game="gta5", cue="3", script="sid-1")
                r2 = up(["a.mp4", "cue09_b.mp4"], game="gta6", cue="3")
                r3 = up(["c.mp4"], game="xbox")
                ok(r1.status_code == 200 and calls[0] == ("my_take", "gta5", "cue03", "sid-1"),
                   f"the drop zone: one file keeps the shot picked + the game + the checklist's script ({calls[:1]})")
                ok(r2.status_code == 200 and calls[1:3] == [("a", None, None, None), ("cue09_b", None, None, None)],
                   f"...several files: no shot from the picker (each file's own name says it), GTA 6 = no game key ({calls[1:3]})")
                ok(r3.status_code == 400 and r3.get_json().get("error") == "game" and len(calls) == 3, "...an unknown game is refused")
            finally:
                G.gameplay_add, GA.threading.Thread, GA._view = keep
    finally:
        G.ROOT, G.GP_D = keep_root, keep_gp

    # ---- a non-GTA script never gets a cue check
    ok(SC._gta_cues("x", MD, {"catalog": "0101-other"}) is None and SC._gta_cues("x", MD, {"catalog": "gta6:s_detail", "short": True}) is None,
       "the cue check runs only for long-form gta6:* scripts")
    ok(not NET, f"no connection out of this PC ({NET[:3]})")
finally:
    shutil.rmtree(LAB, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.exit(1 if BAD else 0)
