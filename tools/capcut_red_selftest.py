"""CapCut for Mac: every clip "File not accessible" (a member's bug report of 2026-11-08) - its regression test, offline. Everything runs
in a temp folder: a synthetic studio in ~/Documents, CapCut for Mac's projects folder in ~/Movies (tools/capcut_selftest.py's synthetic
CapCut 9.5-for-Mac projects) - nothing is written into projects/, user_styles/, library/ or CapCut's own folders, nothing is rendered.
CapCut from the Mac App Store is sandboxed: it opens only its own folders, so a project whose clips point into the studio's kit
(projects/<slug>/out/capcut/<name>/) plays nothing. As a Mac ($YTA_CAPCUT_SYSTEM=Darwin):
  - Fast export to CapCut (the member's case) and Open in CapCut (a synthetic finished video): every clip / sound path and every media
    panel entry names the project's OWN copy (<project>/Resources/yta_kit/<the kit's path>), each copy there with the kit file's size,
    no project file names the studio folder; the READ_ME and the page's line say so (no "keep this folder" / Link media advice);
    kit.json and the Fast export record say where the copies are; the project still counts as the studio's own (never the template)
  - a Mac project made before the fix (no "inside"): never "already in CapCut" - the next Open in CapCut makes one that plays - and
    the Fast export card offers Fast export to CapCut again
  - the App Store build whose files spell its folder through its sandbox container: the copies are spelled the same way
  - too little disk for real copies (the studio on another drive): refused in plain words, nothing left in CapCut's folder, no kit;
    a drive that cannot clone / hard-link gets a real copy
  - Windows: as before (the kit's own paths, no copies, the READ_ME's keep-this-folder steps, no "inside", the card ready)

  .venv\\Scripts\\python.exe tools\\capcut_red_selftest.py      -> "ALL OK (N checks)", else every failed check (exit 1)"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from studio import capcut as CC                      # noqa: E402
from studio import fastexport as FE                  # noqa: E402
from studio import premiere as PR                    # noqa: E402
from studio import sounddesign as S                  # noqa: E402
import capcut_selftest as CS                         # noqa: E402  (its synthetic CapCut projects folders + ffmpeg helper)

ENV_INSIDE = getattr(CC, "ENV_INSIDE", "YTA_CAPCUT_INSIDE")
INSIDE = getattr(CC, "INSIDE", ("Resources", "yta_kit"))
VIDEO, FAST = "_ccred_video", "_ccred_fast"        # the synthetic projects (in the temp studio only)
N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    print(f"  {'ok  ' if cond else 'FAIL'} {what}")
    if not cond:
        FAILED.append(what)
    return bool(cond)


def _project(folder):
    """(every clip / sound path, every media panel entry, the text of every project file) of a CapCut project folder"""
    main = "draft_info.json" if os.path.isfile(os.path.join(folder, "draft_info.json")) else "draft_content.json"
    d = CC._read_json(os.path.join(folder, main))
    meta = CC._read_json(os.path.join(folder, "draft_meta_info.json"))
    mats = [x["path"] for k in ("videos", "audios") for x in d["materials"].get(k) or []]
    panel = [e["file_Path"] for g in meta.get("draft_materials") or [] if g.get("type") == 0 for e in g.get("value") or []]
    own = os.path.normcase(os.path.join(folder, INSIDE[0]))
    texts = [open(os.path.join(dp, f), encoding="utf-8").read() for dp, _, fs in os.walk(folder)
             if not os.path.normcase(dp).startswith(own) for f in fs if f.endswith(".json")]
    return mats, panel, texts


def _not_own(man, paths, spelled=None):
    """the paths that are NOT the project's own copy of a kit file. spelled = how the project must name its copies folder (<project>/
    Resources/yta_kit, as CapCut spells its projects folder); each copy must be on disk with the kit file's size"""
    pre = CC.fw(spelled or os.path.join(man["draft_folder"], *INSIDE)) + "/"
    bad = []
    for p in paths:
        rel = p[len(pre):] if p.startswith(pre) else ""
        mine = os.path.join(man["draft_folder"], *INSIDE, *rel.split("/"))
        kitf = os.path.join(man["kit"], *rel.split("/"))
        if not (rel and os.path.isfile(mine) and os.path.isfile(kitf) and os.path.getsize(mine) == os.path.getsize(kitf)):
            bad.append(p)
    return bad


def _in_kit(man, paths):
    pre = CC.fw(man["kit"]) + "/"
    return [p for p in paths if not (p.startswith(pre) and os.path.isfile(p))]


def _video_project(slug, title):
    """a finished video (two scenes + its sound) in the temp studio: Open in CapCut cuts it at its scene cut, like a 3D video"""
    d = os.path.join(PR.PROJ, slug)
    os.makedirs(os.path.join(d, "out"))
    json.dump({"title": title}, open(os.path.join(d, "job.json"), "w", encoding="utf-8"))
    CS._ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=1.5", "-f", "lavfi", "-i", "smptebars=s=1280x720:r=30:d=1.5",
           "-f", "lavfi", "-i", "sine=f=330:d=3", "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-map", "2:a",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", os.path.join(d, "out", "final.mp4"))


def _fast_model(slug, title):
    """a Fast export model (no finished video, studio/fastexport.py's shape) of a project in the temp studio: V1 a clip whose name has a
    space, V2 a light leak (Screen, fading), V3 a still graphic, V4 the vignette; the mastered mix + the muted voice stem"""
    jd = os.path.join(PR.PROJ, slug)
    src = os.path.join(jd, "src")
    os.makedirs(src)
    m = lambda n: os.path.join(src, n)
    CS._ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", m("s1 clip.mp4"))
    CS._ff("-f", "lavfi", "-i", "color=c=orange:s=1920x1080:r=30:d=1", "-c:v", "libx264", "-pix_fmt", "yuv420p", m("burn-01.mp4"))
    CS._ff("-f", "lavfi", "-i", "color=c=black@0.0:s=1920x1080:d=1,format=rgba", "-vf", "geq=r=255:g=0:b=0:a='if(lt(X,400),200,0)'",
           "-frames:v", "1", m("gfx_still.png"))
    CS._ff("-f", "lavfi", "-i", "color=c=black:s=1920x1080:d=1,format=rgba", "-vf", "geq=r=0:g=0:b=0:a='if(lt(X,400),160,0)'",
           "-frames:v", "1", m("vig.png"))
    CS._ff("-f", "lavfi", "-i", "sine=f=330:d=2", "-ar", "48000", "-ac", "2", m("fast_master.wav"))
    CS._ff("-f", "lavfi", "-i", "sine=f=220:d=2", "-ar", "48000", "-ac", "2", m("voice.mp3"))

    class Job:                                       # fastexport.FastJob's face: no finished video
        rel, clip, video = f"{slug}/out/fast", None, None
        P = staticmethod(lambda *a: os.path.join(jd, *a))
    Job.slug = Job.sslug = slug
    Job.title = title

    class Ctx:
        w, h, fps, dur, fdur = 1920, 1080, 30, 2.0, 2.0
        words, plain, notes, engine, v1_kind, sd, missing_sfx, master, gain, sfx_gain = [], [], [], "long-form", "clean", False, [], None, 0.0, 0.0
    Ctx.job, Ctx.final, Ctx.S = Job(), m("fast_master.wav"), S
    vtracks = [{"name": "Footage", "clips": [PR.vclip(m("s1 clip.mp4"), 0.0, 2.0, 0.0, scale=100.0)]},
               {"name": "Light leaks", "clips": [PR.vclip(m("burn-01.mp4"), 0.5, 1.5, 0.0, blend="screen", okeys=[(0.5, 0.0), (1.0, 100.0), (1.5, 0.0)])]},
               {"name": "Graphics", "clips": [PR.vclip(m("gfx_still.png"), 1.0, 2.0, 0.0, "graphics (still)", still=True, alpha=True, scale=100.0)]},
               {"name": "Vignette", "clips": [PR.vclip(m("vig.png"), 0.0, 2.0, 0.0, "vignette", still=True, alpha=True, scale=100.0)]}]
    alanes = [{"name": "Mastered mix", "clips": [PR.aclip(m("fast_master.wav"), 0.0, 2.0, 0.0, enabled=True, name="mastered mix")]},
              {"name": "Voice (switched off - the mastered mix holds it)", "clips": [PR.aclip(m("voice.mp3"), 0.0, 2.0, 0.0, enabled=False)]}]
    return Job, Ctx, vtracks, alanes


def _lanes(alanes):
    """copies of the sound lanes (capcut._build points a lane's clips at its kit in place)"""
    return [dict(ln, clips=[dict(c) for c in ln["clips"]]) for ln in alanes]


def _write_fast(slug, Ctx, vtracks, alanes, drafts):
    """the page's Fast export to CapCut minus the render: fastexport.write_capcut (its record out/fast/capcut.json) into `drafts`"""
    os.environ[CC.ENV_DRAFTS] = drafts
    try:
        return FE.write_capcut(slug, Ctx(), vtracks, _lanes(alanes), [], {}, say=lambda *a: None)
    finally:
        os.environ.pop(CC.ENV_DRAFTS, None)


def _export_fast(Job, Ctx, vtracks, alanes, drafts, name):
    """the same model straight through capcut.export_model (no record)"""
    return CC.export_model(Job(), Ctx(), vtracks, _lanes(alanes), [], list(FE.CAPCUT_LABELS), lambda *a: FE.readme_capcut(*a, plan={}, stats={}),
                           kit_info={"kind": "fast", "slug": Job.slug}, drafts=drafts, default_name=name, quiet=True)


def switch_checks():
    print("== which CapCut gets the project's own copies")
    mi = getattr(CC, "media_inside", None)
    res = {}
    if mi:
        os.environ.pop(ENV_INSIDE, None)
        res = {"Mac": mi("Darwin") is True, "Windows": mi("Windows") is False}
        try:
            os.environ[ENV_INSIDE] = "1"; res["forced on"] = mi("Windows") is True
            os.environ[ENV_INSIDE] = "0"; res["forced off"] = mi("Darwin") is False
        finally:
            os.environ.pop(ENV_INSIDE, None)
    ok(mi and all(res.values()), "every CapCut for Mac (the App Store build is sandboxed, the builds cannot be told apart), wherever the studio is; "
                                 "Windows never; $YTA_CAPCUT_INSIDE=1 / 0 forces it" + (f" {[k for k, v in res.items() if not v]}" if res and not all(res.values()) else ""))


def fast_mac(base, home):
    """the member's report: a Fast export to CapCut on a Mac, the studio in ~/Documents"""
    print("== Fast export to CapCut on a Mac, the studio in ~/Documents (the member's case)")
    R = CS.make_mac_drafts(os.path.join(home, "Movies", "CapCut", "User Data", "Projects"))
    Job, Ctx, vtracks, alanes = _fast_model(FAST, "Mac red fast")
    n0 = len(CS._store(R)["all_draft_store"])
    rec = _write_fast(FAST, Ctx, vtracks, alanes, R)
    kit, folder = rec["kit"], rec["draft_folder"]
    man = dict(PR._j(os.path.join(kit, "kit.json")) or {}, kit=kit)
    mats, panel, texts = _project(folder)
    bad = _not_own(man, mats + panel)
    studio = CC.fw(os.path.dirname(PR.PROJ))
    ok(mats and set(panel) == set(mats) and not bad and not any(CC.fw(kit) in t or studio in t for t in texts),
       f"Mac: all {len(mats)} clips / sounds (a file name with a space too) and the media panel name the project's OWN copies "
       f"(<project>/Resources/yta_kit, each there with the kit file's size) - no project file names the studio folder in ~/Documents"
       + (f" {bad[:2]}" if bad else ""))
    own = CC.fw(os.path.join(folder, *INSIDE))
    ok(man.get("inside") == own and rec.get("inside") == own and len(CS._store(R)["all_draft_store"]) == n0 + 1,
       "Mac: kit.json and the Fast export record say where the project's own copies are; the project is on CapCut's list")
    rd = open(os.path.join(kit, "READ_ME.txt"), encoding="utf-8").read()
    ok("carries its own copy of every clip" in rd and "keep it where it is" not in rd and "Link media" not in rd
       and any("only reads its own folders" in x for x in rec.get("plain") or []) and "Export (top right)" in rd,
       "Mac: the READ_ME and the page's yellow line say the project carries its own copies (no 'keep this folder' / Link media advice)")
    ok(CC.Template(folder).ours and CC.pick_template(R).name == "My Mac edit",
       "Mac: that project is still the studio's own - the member's own project stays the format template")
    st = FE.state(FAST)
    cp = FE.capcut_path(FAST)
    r0 = json.load(open(cp, encoding="utf-8"))
    json.dump({k: v for k, v in r0.items() if k != "inside"}, open(cp, "w", encoding="utf-8"), indent=1)
    st_old = FE.state(FAST)
    json.dump(r0, open(cp, "w", encoding="utf-8"), indent=1)
    ok(st.get("state") == "ready" and st.get("editor") == "capcut" and st.get("name") == rec["name"] and st_old.get("state") == "none",
       f"Mac: the Fast export card shows it ready; a Mac record made before the fix (its clips read the studio folder) is not ready - the "
       f"card offers Fast export to CapCut again ({st.get('state')} / {st_old.get('state')})")
    return R, Job, Ctx, vtracks, alanes


def refusal_mac(base, R, Job, Ctx, vtracks, alanes):
    print("== too little disk for real copies, a drive that cannot link")
    go = lambda: _export_fast(Job, Ctx, vtracks, alanes, R, "Mac red fast (fast)")
    h, kits0, n0 = CS.tree_hash(R), set(os.listdir(CC.kits_dir(Job()))), len(CS._store(R)["all_draft_store"])
    real_link, real_du = CC._can_link, shutil.disk_usage
    in_r = lambda p: os.path.normcase(os.path.abspath(p)).startswith(os.path.normcase(os.path.abspath(R)) + os.sep)
    CC._can_link = lambda folder: False if in_r(folder) else real_link(folder)          # (only CapCut's drive: the kit's is fine)
    shutil.disk_usage = lambda p: shutil._ntuple_diskusage(10 * 2**20, 0, 10 * 2**20) if in_r(p) else real_du(p)
    try:
        good, msg = CS._raises("disk", go)
    finally:
        CC._can_link, shutil.disk_usage = real_link, real_du
    ok(good and "own copy" in msg and CS.tree_hash(R) == h and set(os.listdir(CC.kits_dir(Job()))) == kits0
       and not [e for e in os.listdir(R) if e.startswith(CC.TMP)] and len(CS._store(R)["all_draft_store"]) == n0,
       f"Mac, the studio on another drive than CapCut's projects and too little free space for real copies: refused in plain words, "
       f"nothing left in CapCut's folder, no kit ({msg[:80]}...)")
    a, b = os.path.join(base, "a.bin"), os.path.join(base, "b.bin")
    open(a, "wb").write(os.urandom(4096))
    clone, real_os_link = getattr(CC, "_clone", None), os.link
    os.link = lambda *x, **k: (_ for _ in ()).throw(OSError("no hard links on this drive"))
    try:
        if clone:
            clone(a, b)
    finally:
        os.link = real_os_link
    ok(clone and os.path.isfile(b) and open(b, "rb").read() == open(a, "rb").read() and not os.path.samefile(a, b),
       "a drive that cannot hard-link gets a file of its own with the same bytes (an APFS clone on a Mac, else a real copy)")


def open_mac(base, home):
    print("== Open in CapCut on a Mac (a synthetic finished video, the studio in ~/Documents)")
    R = CS.make_mac_drafts(os.path.join(home, "Movies", "CapCut", "User Data", "Projects2"))
    _video_project(VIDEO, "Mac red video")
    man = CC.export(VIDEO, drafts=R, again=True, quiet=True)
    folder, kit = man["draft_folder"], man["kit"]
    mats, panel, texts = _project(folder)
    bad = _not_own(man, mats + panel)
    final_p = CC.fw(os.path.join(folder, *INSIDE)) + "/" + str(man.get("final"))
    studio = CC.fw(os.path.dirname(PR.PROJ))
    ok(mats and set(panel) == set(mats) | {final_p} and not bad and not any(CC.fw(kit) in t or studio in t for t in texts)
       and man.get("inside") == CC.fw(os.path.join(folder, *INSIDE)),
       f"Mac: all {len(mats)} clips / sounds and the media panel (+ the finished video) name the project's OWN copies, each there with "
       f"the kit file's size; no project file names the studio folder; kit.json says where" + (f" {bad[:2]}" if bad else ""))
    rd = open(os.path.join(kit, "READ_ME.txt"), encoding="utf-8").read()
    ok("carries its own copy of every clip" in rd and "keep it where it is" not in rd and "Link media" not in rd
       and any("only reads its own folders" in x for x in man["plain"]), "Mac: its READ_ME and the page's line say so too")
    m2 = CC.export(VIDEO, drafts=R, quiet=True)
    ok(m2.get("existing") and m2["draft_folder"] == folder, "Mac: the same video again = that project (it plays: no copy)")
    kj = os.path.join(kit, "kit.json")
    km = json.load(open(kj, encoding="utf-8"))
    CC._write(kj, json.dumps({k: v for k, v in km.items() if k != "inside"}, indent=1, ensure_ascii=False))      # = made before the fix
    lt = CC.latest(VIDEO, R)
    m3 = CC.export(VIDEO, drafts=R, quiet=True)
    mats3, panel3, _ = _project(m3["draft_folder"])
    ok(lt is None and not m3.get("existing") and m3["kit"] != kit and m3["name"] == man["name"] + " 2" and not _not_own(m3, mats3 + panel3)
       and (CC.latest(VIDEO, R) or {}).get("kit") == m3["kit"],
       f"Mac: a project made before the fix (its clips read the kit: red) is not 'already in CapCut' - the next click makes "
       f"\"{m3['name']}\", which plays its own copies, and that one is reused after")


def container_mac(base, home):
    """the App Store build: its container's Data/Movies is a link to ~/Movies, and CapCut's own files spell its folder through it"""
    print("== CapCut for Mac from the App Store, its files spelling its folder through its sandbox container")
    ch = os.path.join(base, "ct", "Users", "member")
    ud = os.path.join(ch, "Movies", "CapCut", "User Data")
    R = CS.make_mac_drafts(os.path.join(ud, "Projects"))
    link = os.path.join(ch, *CC.MAC_CONTAINER[:5])
    CS._link_dir(os.path.join(ch, "Movies"), link)
    try:
        CR = CC.fw(os.path.join(ch, *CC.MAC_CONTAINER, "Projects", "com.lveditor.draft"))
        fr = CC.fw(R)
        rp = os.path.join(R, "root_meta_info.json")
        store = json.load(open(rp, encoding="utf-8"))
        for e in store["all_draft_store"]:
            for k in ("draft_cover", "draft_fold_path", "draft_json_file", "draft_root_path"):
                e[k] = e[k].replace(fr, CR)
        store["root_path"] = CR
        json.dump(store, open(rp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        man = _export_fast(*FE_MODEL, R, "Mac red container (fast)")
        nmf = os.path.basename(man["draft_folder"])
        spelled = CR + "/" + nmf + "/" + "/".join(INSIDE)
        mats, panel, _ = _project(man["draft_folder"])
        bad = _not_own(man, mats + panel, spelled)
        seen = [os.path.join(CR, nmf, *INSIDE, *p[len(spelled) + 1:].split("/")) for p in mats if p.startswith(spelled + "/")]
        ok(mats and not bad and man.get("inside") == spelled and len(seen) == len(mats) and all(os.path.isfile(p) for p in seen),
           f"App Store CapCut: its {len(mats)} clips / sounds are the project's own copies spelled through CapCut's container path, like the "
           "project itself (written through ~/Movies, found at CapCut's own path)" + (f" {bad[:2]}" if bad else ""))
    finally:
        CS._unlink_dir(link)


def windows(base):
    print("== Windows: as before (CapCut reads the kit)")
    os.environ[CC.ENV_SYSTEM] = "Windows"
    try:
        R = CS.make_drafts(os.path.join(base, "win"))
        Job, Ctx, vtracks, alanes = FE_MODEL
        rec = _write_fast(FAST, Ctx, vtracks, alanes, R)
        km = PR._j(os.path.join(rec["kit"], "kit.json")) or {}
        mats, panel, _ = _project(rec["draft_folder"])
        rd = open(os.path.join(rec["kit"], "READ_ME.txt"), encoding="utf-8").read()
        st = FE.state(FAST)
        ok(mats and not _in_kit(dict(km, kit=rec["kit"]), mats + panel) and not os.path.exists(os.path.join(rec["draft_folder"], INSIDE[0]))
           and "inside" not in km and "inside" not in rec and "keep it where it is" in rd and "Link media" in rd
           and "carries its own copy" not in rd and not any("own folders" in x for x in rec.get("plain") or [])
           and st.get("state") == "ready" and st.get("name") == rec["name"],
           f"Windows, Fast export to CapCut: all {len(mats)} paths are the kit's files, no copies in the project, the READ_ME's "
           "keep-this-folder / Link media steps, no 'inside', the card ready")
        man = CC.export(VIDEO, drafts=R, again=True, quiet=True)
        mats, panel, _ = _project(man["draft_folder"])
        m2 = CC.export(VIDEO, drafts=R, quiet=True)
        ok(mats and not _in_kit(man, mats + panel) and "inside" not in man and not os.path.exists(os.path.join(man["draft_folder"], INSIDE[0]))
           and m2.get("existing") and m2["draft_folder"] == man["draft_folder"],
           f"Windows, Open in CapCut: all {len(mats)} paths are the kit's files, no copies; the same video again = that project")
    finally:
        os.environ.pop(CC.ENV_SYSTEM, None)


FE_MODEL = None


def main():
    global FE_MODEL
    base = tempfile.mkdtemp(prefix="capcut_red_")
    home = os.path.join(base, "Users", "member")
    keep = {k: os.environ.get(k) for k in (CC.ENV_SYSTEM, ENV_INSIDE, CC.ENV_DRAFTS)}
    real = (PR.PROJ, FE.PROJ, CC.capcut_running)
    real_projects = os.path.join(ROOT, "projects")
    clash = [s for s in (VIDEO, FAST) if os.path.exists(os.path.join(real_projects, s))]
    if clash:
        raise SystemExit(f"a project folder named {clash} is in projects/ - this test needs those names for its own temp projects")
    try:
        for k in keep:
            os.environ.pop(k, None)
        PR.PROJ = FE.PROJ = os.path.join(home, "Documents", "the reaper", "projects")    # the studio in ~/Documents (temp)
        os.makedirs(PR.PROJ)
        CC.capcut_running = lambda *a, **k: False   # nothing here runs CapCut
        switch_checks()
        os.environ[CC.ENV_SYSTEM] = "Darwin"
        try:
            R, *FE_MODEL = fast_mac(base, home)
            refusal_mac(base, R, *FE_MODEL)
            open_mac(base, home)
            container_mac(base, home)
        finally:
            os.environ.pop(CC.ENV_SYSTEM, None)
        windows(base)
        ok(not any(os.path.exists(os.path.join(real_projects, s)) for s in (VIDEO, FAST)),
           "nothing of this test reached the studio's real projects/ folder")
    finally:
        PR.PROJ, FE.PROJ, CC.capcut_running = real
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(base, ignore_errors=True)
    if FAILED:
        print(f"\n{len(FAILED)} of {N[0]} checks FAILED:" + "".join(f"\n  - {f}" for f in FAILED))
        raise SystemExit(1)
    print(f"\nALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
