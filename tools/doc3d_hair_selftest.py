"""3D Doc Studio render check (needs node + headless Chrome, ~30-60 s with a GPU): the strand-card hair seen FROM BEHIND / over the
shoulder with depth of field must not paint glowing squares (round 3, 2026-10-26: the anisotropic highlight's tangent frame collapsed
on hair cards seen edge-on -> one huge specular pixel per card, spread by DOF + bloom into white / green boxes at the nape and ears).

  .venv\\Scripts\\python.exe tools\\doc3d_hair_selftest.py        -> "ALL OK (N checks)" or the first failed check

A temp project: shirt_m (crop), shirt_f (bob) and coat_f (bob) in dark clothes, from behind in a dark room, a warm spot in FRONT of them (it lights the
hair towards the camera, the case that failed), four over-the-shoulder / behind shots with a shallow focus. Every still: no cluster of
near-white pixels (nothing in these frames is white: the lamp is out of shot), and the hair is there (the heads are not empty).
Everything goes to a temp folder; nothing in projects/ is touched."""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="doc3d_hair_")
import studio.doc3d as D                               # noqa: E402
D.PROJ = os.path.join(TMP, "projects")
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


DARK = {"shirt": "#2b2d33", "jacket": "#25262b", "pants": "#222225"}   # dark clothes: in these frames only a glow box can be near-white
people = [{"id": "a", "kind": "person", "look": "shirt_m", "at": [-0.45, -0.75], "rot": 180, "pose": "Idle_Loop", "colors": DARK},
          {"id": "b", "kind": "person", "look": "shirt_f", "at": [0.45, -0.75], "rot": 180, "pose": "Idle_Loop", "colors": DARK},
          {"id": "c", "kind": "person", "look": "coat_f", "at": [1.35, -0.6], "rot": 160, "pose": "Idle_Loop", "colors": DARK}]
cam = lambda p, l, fov=34: {"from": {"pos": p, "look": l, "fov": fov}, "to": {"pos": p, "look": l, "fov": fov}}
doc = {"title": "hair from behind", "theme": "casefile", "duration": 8, "music": False,
       "sets": {"room": {"type": "room", "size": [8, 6, 3], "night": True, "haze": .03, "env": .16, "floor": "#3a2c22", "wall": "#3a3733",
                         "lamps": [{"kind": "spot", "at": [0.3, 2.9, -2.4], "to": [0.3, 1.5, 0.0], "int": 45, "angle": 45, "cone": 0},
                                   {"kind": "spot", "at": [-1.5, 2.9, -2.6], "to": [-0.4, 1.5, 0.0], "int": 30, "angle": 40, "cone": 0, "color": "#bfffd0"}],
                         "items": people}},
       "shots": [{"t": 0, "set": "room", "cam": cam([-0.2, 1.62, 0.55], [-0.45, 1.5, -1.6]), "focus": [-0.45, 1.4, -2.0], "dof": {"aperture": 1.8}},
                 {"t": 2, "set": "room", "cam": cam([0.7, 1.58, 0.35], [0.45, 1.5, -1.6]), "focus": [0.45, 1.4, -2.0], "dof": {"aperture": 2.2}},
                 {"t": 4, "set": "room", "cam": cam([1.9, 1.5, 0.9], [1.2, 1.45, -1.6], 32), "focus": [1.2, 1.4, -2.0], "dof": {"aperture": 2.4}},
                 {"t": 6, "set": "room", "cam": cam([0.0, 1.55, 1.8], [0.2, 1.4, -1.6], 40), "focus": "b", "dof": {"aperture": 1.4}}],
       "texts": []}
pd = os.path.join(D.PROJ, "hairtest"); os.makedirs(pd)
json.dump(doc, open(os.path.join(pd, "doc.json"), "w", encoding="utf-8"))
print("build + capture (hair from behind, over the shoulder, shallow focus)")
hf, d = D.build("hairtest")
out = os.path.join(pd, "out"); os.makedirs(out)
r = subprocess.run(["node", os.path.join(ROOT, "studio", "threed", "capture.js"), hf, out, "times", "1,3,5,7"], capture_output=True, text=True,
                   env=D._capture_env(d), timeout=600)
ok(r.returncode == 0, "the stills render" + ("" if r.returncode == 0 else ": " + (r.stderr or r.stdout)[-600:]))
bad = [l for l in (r.stderr + r.stdout).splitlines() if "Shader Error" in l or "no such field" in l or "VALIDATE_STATUS false" in l]
ok(not bad, "every shader compiles (hair, skin, cloth)" + ("" if not bad else ": " + " | ".join(bad[:4])))
import numpy as np                                     # noqa: E402
from PIL import Image                                  # noqa: E402
from scipy import ndimage                              # noqa: E402
frames = sorted(f for f in os.listdir(out) if f.endswith(".jpg"))
ok(len(frames) == 4, "four stills")
for f in frames:
    a = np.asarray(Image.open(os.path.join(out, f)).convert("RGB")).astype(np.int16)
    hot = (a.min(axis=2) > 225)                                         # near-white (a white / green-white glow box)
    lab, n = ndimage.label(ndimage.binary_dilation(hot, iterations=2))
    big = max([int((lab == i).sum()) for i in range(1, n + 1)] or [0])
    ok(big < 400, f"{f}: no glowing cluster on the hair (largest near-white blob {big} px, limit 400)")
    dark = (a.max(axis=2) < 40).mean()
    ok(dark < .97, f"{f}: the frame is not empty")
print(f"ALL OK ({N[0]} checks)")
shutil.rmtree(TMP, ignore_errors=True)
