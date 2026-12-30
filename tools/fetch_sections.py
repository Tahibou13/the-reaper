"""Download short sections of YouTube videos (for style preview reels).
python tools/fetch_sections.py <out_dir> <id>:<name>:<start>:<end> ..."""
import contextlib, os, sys, time
import truststore; truststore.inject_into_ssl()
import yt_dlp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); from studio import cookiecopy, netproxy      # the member's download proxy (optional)
_lane = contextlib.ExitStack(); _lane.enter_context(netproxy.run_lane("preview sections"))    # one download lane for the whole run
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
ck = None                                        # yt-dlp rewrites its cookie file: a temp copy of cookies.txt (studio.cookiecopy, security
#                                                  report 1, M-04), made at the first section that carries it, dropped at the end - at exit
#                                                  after a crash; none on a lane with its own login (netproxy.apply hands yt-dlp THAT login)
for spec in sys.argv[2:]:
    vid, name, a, b = spec.split(":")
    if os.path.exists(os.path.join(out, name + ".mp4")):
        continue
    if netproxy.check():                         # the download proxy is down (said once, in plain words)
        break
    if not ck and not netproxy.lane_cookies():   # (asked after check(): a lane that went down is swapped for another one there)
        ck = cookiecopy.copy(os.path.join(ROOT, "cookies.txt"), "sections")
    o = {"quiet": True, "no_warnings": True, "noprogress": True, **({"cookiefile": ck} if ck else {}), "js_runtimes": {"node": {}}, "remote_components": ["ejs:github"],
         "extractor_args": {"youtube": {"player_client": ["mweb", "tv_simply", "web_embedded", "web_safari"]}}, "socket_timeout": 60, "retries": 5,
         "format": "bv*[height<=1080][height>=720]/bv*[height<=1080]/b", "outtmpl": os.path.join(out, name + ".%(ext)s"),
         "merge_output_format": "mp4", "download_ranges": yt_dlp.utils.download_range_func(None, [(float(a), float(b))]),
         "force_keyframes_at_cuts": False}
    from studio import ytrange                   # ffmpeg asks in 10 MB pieces (YouTube paces one open request), when it can
    ytrange.section_opts(o)
    netproxy.apply(o)
    try:
        with yt_dlp.YoutubeDL(o) as y:
            i = y.extract_info("https://www.youtube.com/watch?v=" + vid)
        print(name, "ok", i.get("height"), flush=True)
    except Exception as e:                       # HLS streams: whole download, then cut locally
        if netproxy.failed(e):
            print(name, "FAILED", netproxy.explain(e), flush=True); break
        try:
            for f in os.listdir(out):
                if f.startswith(name + ".") or f.startswith(name + "_full"):
                    os.remove(os.path.join(out, f))
            o.pop("download_ranges"); o["outtmpl"] = os.path.join(out, name + "_full.%(ext)s")
            with yt_dlp.YoutubeDL(o) as y:
                i = y.extract_info("https://www.youtube.com/watch?v=" + vid)
            full = [f for f in os.listdir(out) if f.startswith(name + "_full")][0]
            import subprocess
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", a, "-i", os.path.join(out, full), "-t", str(float(b) - float(a)), "-an",
                            "-c:v", "libx264", "-crf", "18", "-preset", "fast", os.path.join(out, name + ".mp4")], check=True)
            os.remove(os.path.join(out, full))
            print(name, "ok (full+cut)", i.get("height"), flush=True)
        except Exception as e2:
            print(name, "FAILED", str(e2)[:120], flush=True)
    time.sleep(3)
_lane.close()                                    # the lane is free for a video again
cookiecopy.drop(ck)                              # (every YoutubeDL above is closed: their cookie jars went into the copy)
