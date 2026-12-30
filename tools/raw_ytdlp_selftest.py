"""Selftest: no skill tells Claude to run raw yt-dlp for a member (handoffs/2026-11-22-channel-workflow-test.md item 3 - the owner's
test: `python -m yt_dlp ...` failed with CERTIFICATE_VERIFY_FAILED behind Avast's HTTPS scan; the studio's own modules inject truststore
and work). The proven-demand search is `python -m studio.nichefinder demand "<subject>"`. Offline: the search itself is faked.

    .venv\\Scripts\\python.exe tools\\raw_ytdlp_selftest.py      -> "ALL OK (N checks)"

  DOCS     CLAUDE.md, AGENTS.md, every skill and the studio's own hint lines never give Claude a raw yt-dlp command line
  DEMAND   nichefinder demand: the cached flat search (one call, no login), most viewed first, a plain line per video
  UPLOADS  nichefinder channel <link> --videos: the channel's uploads, a plain line each (without --videos: its numbers only), each
           list headed with the read's age
  CAPPED   a list as long as the read asked for (60 videos / 48 Shorts, deep 150 / 96) says it holds the newest only, its age and
           where an older telling shows (the demand search's channel column); under the cap the plain 'VIDEOS - N (newest first)'
  FAILED   a demand search that failed (a certificate / proxy error, a list with no view counts: the [warn] line) says FAILED and
           exits 1 - never "0 videos" with exit 0; a truly empty search keeps its 'nothing came back' line (the real
           _search_flat, its YouTube read faked)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, os, re, sys, time  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N = [0, 0]
RAW = re.compile(r"`\s*(?:python -m yt_dlp|yt-dlp)\s|python -m yt_dlp\b|\byt-dlp\s+(?:--|-[a-zA-Z]\s|\\?\"ytsearch)")


def ok(cond, what):
    N[0 if cond else 1] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def docs():
    print("\n[DOCS]")
    files = ["CLAUDE.md", "AGENTS.md"]
    sk = os.path.join(ROOT, ".claude", "skills")
    for d in sorted(os.listdir(sk)):
        if os.path.isfile(os.path.join(sk, d, "SKILL.md")):
            files.append(os.path.join(".claude", "skills", d, "SKILL.md"))
    hits = []
    for f in files:
        for i, line in enumerate(open(os.path.join(ROOT, f), encoding="utf-8").read().splitlines(), 1):
            if RAW.search(line):
                hits.append(f"{f}:{i}: {line.strip()[:120]}")
    ok(not hits, f"no raw yt-dlp command line in CLAUDE.md, AGENTS.md or the {len(files) - 2} skills" + ("" if not hits else ": " + " | ".join(hits[:3])))
    src = open(os.path.join(ROOT, "studio", "aiassist.py"), encoding="utf-8").read()
    ok("ytsearch40" not in src and "studio.nichefinder demand" in src, "the AI assistant's DUE line points at the studio command")
    ap = "\n".join(open(os.path.join(sk, d, "SKILL.md"), encoding="utf-8").read() for d in ("autopilot", "autopilot-link")
                   if os.path.isfile(os.path.join(sk, d, "SKILL.md")))      # (2026-11-22: the section moved to autopilot-link)
    at = ap.find("### Find my next video")
    sec = re.split(r"\n#{1,3} ", ap[at + 4:])[0] if at >= 0 else ""
    ok('python -m studio.nichefinder demand "<subject>"' in sec and "python -m studio.nichefinder channel <link> --videos" in sec,
       "Find my next video (the autopilot skills' section, wherever it lives): the demand search + a channel's list through the studio")


def demand():
    print("\n[DEMAND]")
    from studio import nichefinder as NF
    calls = []
    now = time.time()

    def fake(url, n, cb=None, fresh=False):
        calls.append((url, n, fresh))
        return [{"id": "aaaaaaaaaaa", "title": "Small one", "views": 1200, "ts": now - 3 * 86400, "channel": "A"},
                {"id": "bbbbbbbbbbb", "title": "The big one", "views": 2_400_000, "ts": now - 90 * 86400, "channel": "B"},
                {"id": "ccccccccccc", "title": "No count", "views": None, "ts": None, "channel": None}]
    real = NF._search_flat
    NF._search_flat = fake
    try:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            NF.main(["demand", "yacht", "sank", "in", "a", "storm", "--n", "30"])
        txt = out.getvalue()
    finally:
        NF._search_flat = real
    ok(calls == [("ytsearch30:yacht sank in a storm", 30, False)], f"one cached flat search of the subject, --n kept ({calls})")
    lines = [l for l in txt.splitlines() if "youtu.be/" in l]
    ok(len(lines) == 3 and "bbbbbbbbbbb" in lines[0] and "aaaaaaaaaaa" in lines[1] and "2.4M" in lines[0] and "90 d" in lines[0],
       "most viewed first, one plain line each (views, age, channel, title, link)")
    ok("total" in txt and 'DEMAND - "yacht sank in a storm"' in txt, "a header and the total")


def uploads():
    print("\n[UPLOADS]")
    from studio import nichefinder as NF
    now = time.time()
    c = {"id": "UC" + "x" * 22, "name": "Fake", "videos": [
        {"id": "nnnnnnnnnnn", "title": "Newest upload", "views": 3400, "ts": now - 2 * 86400},
        {"id": "ooooooooooo", "title": "Older upload", "views": 125000, "ts": now - 40 * 86400}],
        "shorts": [{"id": "sssssssssss", "title": "A short", "views": 900}], "n_req": {"videos": 60, "shorts": 48}, "video_count": 3,
        "fetched": now - 8 * 3600}
    got = []
    keep = NF.fetch_channel, NF.metrics, NF.opportunity
    NF.fetch_channel = lambda ref, fresh=False, **k: got.append((ref, fresh)) or c
    NF.metrics = lambda c_, *a, **k: {"spark": [], "median": 1}
    NF.opportunity = lambda m: 50
    try:
        outs = []
        for args in (["channel", "https://www.youtube.com/@fake", "--videos"], ["channel", "https://www.youtube.com/@fake"]):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                NF.main(args)
            outs.append(out.getvalue())
    finally:
        NF.fetch_channel, NF.metrics, NF.opportunity = keep
    lines = [l for l in outs[0].splitlines() if "youtu.be/" in l]
    ok(got == [("https://www.youtube.com/@fake", False)] * 2, f"one channel read, the link without the flag ({got})")
    ok(len(lines) == 3 and "nnnnnnnnnnn" in lines[0] and "Older upload" in lines[1] and "125.0k" in lines[1] and "40 d" in lines[1]
       and "sssssssssss" in lines[2], "--videos: every upload, newest first, a plain line each (views, age, title, link)")
    ok("VIDEOS - 2" in outs[0] and "SHORTS - 1" in outs[0] and "youtu.be/" not in outs[1], "the two lists headed; without --videos only the numbers")
    ok("VIDEOS - 2 (newest first), read 8 h ago (--fresh reads it again)" in outs[0] and "SHORTS - 1 (newest first), read 8 h ago" in outs[0],
       "under the cap: the plain header + how old the read is")


def capped():
    print("\n[CAPPED]")
    from studio import nichefinder as NF
    now = time.time()
    vids = [{"id": f"v{i:010d}", "title": f"Upload {i}", "views": 1000 + i, "ts": now - (i + 1) * 86400} for i in range(60)]
    shorts = [{"id": f"s{i:010d}", "title": f"Short {i}", "views": 500 + i} for i in range(48)]

    def show(**k):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            NF.uploads(dict({"id": "UC" + "y" * 22, "videos": vids, "shorts": shorts, "n_req": {"videos": 60, "shorts": 48},
                             "video_count": 412, "fetched": now - 2 * 86400 - 600}, **k))
        return out.getvalue()
    txt = show()
    heads = [l for l in txt.splitlines() if not l.startswith("  ")]
    tail = ', read 2 d ago (--fresh reads it again): an older telling of the story shows in `demand "<subject>"` (its channel column)'
    ok(heads == ["VIDEOS - the newest 60 only (the channel has 412 uploads in all)" + tail,
                 "SHORTS - the newest 48 only (the channel has 412 uploads in all)" + tail] and txt.count("youtu.be/") == 108,
       f"60 videos / 48 Shorts read of 60 / 48 asked: the newest only, the read's age, where an older telling shows ({heads[:1]})")
    deep = show(n_req={"videos": 150, "shorts": 96}, deep=True, fetched=now - 3 * 3600)
    ok("VIDEOS - 60 (newest first), read 3 h ago" in deep and "SHORTS - 48 (newest first), read 3 h ago" in deep
       and " only" not in deep and "--fresh" not in deep,
       "a deep read (150 / 96 asked) that got 60 / 48 = every upload; 3 h old: no --fresh hint (it re-reads only after 6 h)")
    every = show(shorts=[], video_count=60)
    ok("VIDEOS - 60 (newest first)" in every and "SHORTS - none read" in every and " only" not in every,
       "a channel with exactly the 60 uploads asked for: all read, no 'newest only'")


def demand_failed():
    print("\n[FAILED]")
    from studio import nichefinder as NF

    class NoLock:                                      # the shared YouTube lock is not needed for a faked read
        def __init__(self, *a, **k): pass
        def __enter__(self): return self
        def __exit__(self, *a): return False
    subject = f"raw ytdlp selftest {os.getpid()} {time.time():.0f}"     # never a cached search
    keep = NF._flat, NF._lock

    def run(flat):
        NF._flat, NF._lock = flat, NoLock
        out, code = io.StringIO(), 0
        try:
            with contextlib.redirect_stdout(out):
                NF.main(["demand", subject])
        except SystemExit as e:
            code = e.code
        finally:
            NF._flat, NF._lock = keep
        return out.getvalue(), code

    def cert(url, n):
        raise OSError("[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate")
    for what, flat in (("a certificate error (an antivirus' HTTPS scan)", cert),
                       ("a list with no view counts (a logged-in page)", lambda url, n: {"entries": [{"id": "x" * 11, "title": "t"}]})):
        txt, code = run(flat)
        ok(code == 1 and "[warn] search" in txt and f'DEMAND - "{subject}": the search FAILED (the [warn] line above' in txt
           and "`python -m studio.netproxy test`" in txt and "0 videos" not in txt and "nothing came back" not in txt,
           f"{what}: the search FAILED, exit 1 - never '0 videos' (exit {code})")
    txt, code = run(lambda url, n: {"entries": []})
    ok(code == 0 and "0 videos" in txt and "nothing came back (a block or an empty search - try again in an hour)" in txt
       and "FAILED" not in txt, f"a truly empty search keeps its line, exit 0 (exit {code})")


def main():
    for fn in (docs, demand, uploads, capped, demand_failed):
        try:
            fn()
        except Exception as e:                         # noqa: BLE001
            import traceback
            traceback.print_exc()
            ok(False, f"{fn.__name__} crashed: {type(e).__name__}: {e}")
    print(f"\n{'ALL OK' if not N[1] else 'FAILED'} ({N[0]} checks{'' if not N[1] else f', {N[1]} failed'})")
    return 1 if N[1] else 0


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    sys.exit(main())
