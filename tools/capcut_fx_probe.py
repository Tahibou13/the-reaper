"""CapCut probe for Fast export: does CapCut draw (1) a ProRes 4444 graphic's transparency over a clip, (2) the Screen blend on a
light leak, (3) a transparent PNG? Makes ONE small CapCut project "YTA fx probe <time>" from the member's template project - in the
REAL CapCut on this computer (that is the point: a human looks at it). Run on 2026-10-27 with CapCut 9.6.0 for Windows: all three
work; CapCut kept the tool's Screen entry and its ids when it saved (it filled in its own path) - studio/capcut.py SCREEN_ENTRY.
Run it again on a new CapCut version or on a Mac before trusting Fast export to CapCut there. PROBE_CLIP=<a clip> = your own footage
under the layers (default: a test pattern). The probe's media are in projects/_capcut_fx_probe/kit/; delete the probe project in
CapCut when done.

  python tools/capcut_fx_probe.py make        (CapCut closed)
  -> open CapCut -> Projects -> "YTA fx probe ..." and look:
     V1 a clip; V2 a light leak, 0-4 s with the tool's Screen blend, 4-8 s plain; V3 a ProRes 4444 title with a half-transparent
     red box; V4 a vignette PNG (darker corners)
  python tools/capcut_fx_probe.py read [project name]   (after setting Blend -> Screen by hand on the 4-8 s leak and closing CapCut)
  -> prints CapCut's own mix-mode material and every extra_material_refs entry of the probe's V2 clips
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json
import os
import shutil
import subprocess
import sys
import time

from studio import capcut as CC          # noqa: E402
from studio import premiere as PR        # noqa: E402

W, H, FPS, DUR = 1280, 720, 30, 8.0
KIT = os.path.join(PR.PROJ, "_capcut_fx_probe", "kit")


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def make_media():
    os.makedirs(os.path.join(KIT, "media"), exist_ok=True)
    m = lambda n: os.path.join(KIT, "media", n)
    base = os.environ.get("PROBE_CLIP")             # any clip of your own with detail (the leak and the box must be seen over it)
    if base and os.path.isfile(base):
        ff("-i", base, "-t", DUR, "-vf", f"scale={W}:{H},fps={FPS}", "-c:v", "libx264", "-crf", "18", "-an", m("base.mp4"))
    else:
        ff("-f", "lavfi", "-i", f"testsrc2=s={W}x{H}:r={FPS}:d={DUR}", "-c:v", "libx264", "-crf", "18", m("base.mp4"))
    ff("-f", "lavfi", "-i", f"sine=f=220:d={DUR}", "-c:a", "aac", m("tone.m4a"))
    leak = os.path.join(PR.ROOT, "library", "fx", "burn-16.mp4")        # a film burn flash (under 1 s): looped to fill the probe
    ff("-stream_loop", "-1", "-i", leak, "-t", DUR, "-vf", f"scale={W}:{H},fps={FPS}", "-c:v", "libx264", "-crf", "18", "-an", m("leak.mp4"))
    # ProRes 4444 with alpha: a fully transparent frame, an opaque white title and a 50 % red box (geq writes the box's alpha - drawbox
    # on a transparent frame leaves it at 0, an invisible box)
    font = "C\\:/Windows/Fonts/arialbd.ttf" if os.name == "nt" else "/System/Library/Fonts/Helvetica.ttc"
    box = "between(X,80,600)*between(Y,440,640)"
    ff("-f", "lavfi", "-i", f"color=c=black@0.0:s={W}x{H}:r={FPS}:d={DUR},format=rgba",
       "-vf", f"drawtext=fontfile='{font}':text='PRORES 4444 TEST':fontsize=72:fontcolor=white:x=80:y=80,"
              f"geq=r='if({box},255,r(X,Y))':g='if({box},0,g(X,Y))':b='if({box},0,b(X,Y))':a='if({box},128,alpha(X,Y))',format=yuva444p10le",
       "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", m("gfx_prores4444.mov"))
    # vignette PNG: transparent centre, dark corners
    ff("-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:d=1,format=rgba",
       "-vf", "geq=r=0:g=0:b=0:a='255*min(1,max(0,(hypot(X-W/2,Y-H/2)/hypot(W/2,H/2)-0.45)*2.2))'", "-frames:v", "1", m("vignette.png"))
    return {k: f"media/{k}" for k in ("base.mp4", "leak.mp4", "gfx_prores4444.mov", "vignette.png")} | {"tone": "media/tone.m4a"}


def make():
    root, _ = CC.locate()
    CC._need_capcut(root)
    tpl = CC.pick_template(root)
    print(f'template: "{tpl.name}" CapCut {tpl.last_app} (format {tpl.version})')
    f = make_media()
    D = CC.Draft(tpl, KIT, W, H, FPS)
    clip = lambda file, t0, t1, a=0.0, **k: dict(file=file, t0=t0, t1=t1, a=a, scale=100.0, **k)
    v1 = [D.video_seg(clip(f["base.mp4"], 0, DUR))]
    leak_a = D.video_seg(clip(f["leak.mp4"], 0, 4, 0, blend="screen"))           # studio/capcut.py SCREEN_ENTRY
    leak_b = D.video_seg(clip(f["leak.mp4"], 4, DUR, 4))                          # plain: set Screen by hand to compare
    v3 = [D.video_seg(clip(f["gfx_prores4444.mov"], 0, DUR))]
    v4 = [D.video_seg(clip(f["vignette.png"], 0, DUR))]
    a1 = [D.audio_seg(dict(file=f["tone"], t0=0, t1=DUR, a=0.0, db=-30))]
    tracks = [D.track("video", v1, "V1 clip"), D.track("video", [leak_a, leak_b], "V2 leak: 0-4 s Screen (tool), 4-8 s plain"),
              D.track("video", v3, "V3 ProRes 4444 graphic"), D.track("video", v4, "V4 vignette PNG")]
    at = [D.track("audio", a1, "A1 tone")]
    total = int(DUR * CC.US)
    D.d["tracks"], D.d["duration"] = D.assemble(tracks, at), total
    nm = "YTA fx probe " + time.strftime("%H%M")
    final = os.path.join(root, CC.folder_name(nm))
    ctx = type("Ctx", (), {"w": W, "h": H, "dur": DUR})()
    _, store = CC._store(root)
    json_root = CC._capcut_root(root, store, tpl)
    tmp = os.path.join(root, f"{CC.TMP}{CC.nid()[:8]}")
    os.makedirs(tmp)
    try:
        draft_id = CC._write_project(tmp, final, root, tpl, D, ctx, nm, os.path.join(KIT, *f["base.mp4"].split("/")), json_root)
        if CC.capcut_running():
            raise SystemExit("CapCut is running - close it and run again")
        rp, store = CC._store(root)
        os.rename(tmp, final)
        CC._add_to_list(rp, store, root, tpl, final, draft_id, nm, total, D.size, json_root)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'made: CapCut -> Projects -> "{nm}"  ({final})')


def read(name=None):
    root, _ = CC.locate()
    folders = [os.path.join(root, x) for x in os.listdir(root) if x.startswith("YTA fx probe")]
    if name:
        folders = [x for x in folders if os.path.basename(x) == CC.folder_name(name)]
    if not folders:
        raise SystemExit("no probe project")
    folder = max(folders, key=os.path.getmtime)
    c = CC._read_json(os.path.join(folder, "draft_content.json"))
    eff = {e["id"]: e for e in c["materials"].get("effects") or []}
    by_id = {x["id"]: (k, x) for k, lst in c["materials"].items() if isinstance(lst, list) for x in lst if isinstance(x, dict) and "id" in x}
    print("probe:", folder, "| last saved by CapCut", (c.get("last_modified_platform") or {}).get("app_version"))
    for t in c["tracks"]:
        for s in t.get("segments") or []:
            mat = by_id.get(s["material_id"], ("?", {}))[1]
            if "leak" not in str(mat.get("path", "")):
                continue
            print(f"\n{t.get('name')} | {s['target_timerange']['start'] / CC.US:.1f}s  alpha={s.get('clip', {}).get('alpha')}")
            for r in s.get("extra_material_refs") or []:
                k, x = by_id.get(r, ("?", {}))
                if k == "effects" or (isinstance(x, dict) and x.get("type") == "mix_mode"):
                    print(json.dumps(x, indent=1, ensure_ascii=False))
                else:
                    print("  ref:", k, x.get("type") if isinstance(x, dict) else "")
    print("\nall mix_mode materials:", json.dumps([e for e in eff.values() if e.get("type") == "mix_mode"], indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"make": make, "read": lambda: read(sys.argv[2] if len(sys.argv) > 2 else None)}[sys.argv[1]]()
