"""Split a built HyperFrames composition into time-window parts (too many videos in one composition break frame extraction).
python tools/hf_split.py <hf_dir> <cut1> <cut2> ...  -> <hf_dir>_part1 ... (render each, then join with ffmpeg concat)
Each part: clips outside its window are dropped, clips crossing an edge are trimmed (videos/audio get a later data-media-start),
data-start is shifted, and the GSAP timeline plays the matching slice of the original timeline."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, re, shutil, sys

src = sys.argv[1].rstrip("/\\")
cuts = [float(x) for x in sys.argv[2:]]
html = open(os.path.join(src, "index.html"), encoding="utf-8").read()
total = float(re.search(r'id="root"[^>]*data-duration="([\d.]+)"', html).group(1))
bounds = [0.0] + cuts + [total]
body_a = html.index('<div id="root"'); body_a = html.index(">", body_a) + 1
body_b = html.index("</div>\n<script>", body_a)
els = html[body_a:body_b].strip("\n").split("\n")

SAFE = ('const __q=document.querySelector.bind(document);document.querySelector=function(s){return __q(s)||'
        'document.createElementNS("http://www.w3.org/2000/svg","path")};\n')

for n, (a, b) in enumerate(zip(bounds, bounds[1:]), 1):
    out = []
    for el in els:
        m = re.search(r'data-start="([\d.\-]+)" data-duration="([\d.]+)"', el)
        if not m:
            out.append(el); continue
        s, d = float(m.group(1)), float(m.group(2))
        if s + d <= a or s >= b:
            continue
        ns = s - a; nd = d
        if ns < 0:
            nd = d + ns
            if re.match(r"\s*<(video|audio)", el):
                ms = re.search(r'data-media-start="([\d.]+)"', el)
                old = float(ms.group(1)) if ms else 0.0
                el = (el.replace(ms.group(0), f'data-media-start="{old - ns:.3f}"') if ms
                      else el.replace(m.group(0), m.group(0) + f' data-media-start="{-ns:.3f}"'))
            ns = 0.0
        nd = min(nd, b - a - ns)
        out.append(el.replace(m.group(0), f'data-start="{ns:.3f}" data-duration="{nd:.3f}"'))
    part = html[:body_a] + "\n" + "\n".join(out) + "\n" + html[body_b:]
    part = re.sub(r'(id="root"[^>]*data-duration=")[\d.]+', lambda mm: mm.group(1) + f"{b - a:.3f}", part, count=1)
    part = part.replace("window.__timelines = window.__timelines || {};", SAFE + "window.__timelines = window.__timelines || {};", 1)
    part = part.replace('window.__timelines["main"] = tl;',
                        f'const __o=gsap.timeline({{paused:true}});__o.add(tl.tweenFromTo({a:.3f},{b:.3f},{{ease:"none"}}),0);window.__timelines["main"] = __o;', 1)
    dst = f"{src}_part{n}"
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("render.log", "*.mp4.part"))
    open(os.path.join(dst, "index.html"), "w", encoding="utf-8").write(part)
    vids = sum(1 for e in out if re.match(r"\s*<video", e) or "<video" in e)
    print(f"part{n}: {a:.1f}-{b:.1f}s  elements={len(out)}  with-video={vids}  -> {dst}")
