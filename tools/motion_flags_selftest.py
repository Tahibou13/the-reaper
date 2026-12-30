"""Selftest: a flag that cannot be fetched at render time never fails the render, and an empty teaser draws nothing
(studio.motion_insolite: flag_file, flag_badge, teaser_strip - round 3 verify #7 / #4, 2026-11-01).

    .venv\\Scripts\\python.exe tools\\motion_flags_selftest.py      -> "ALL OK (N checks)"

hf_build has no try around a template (the owner's own hf_build.py is not changed here): a flag_badge whose flag download failed
(no internet, flagcdn down) raised URLError and stopped the whole render, and a read that timed out left a 0-byte flag that the next
render used without a word. Now the badge is skipped with a line, the flag is written whole or not at all, an empty one is fetched
again; a teaser_strip with no item photos (every item card found nothing) draws nothing instead of an empty dark stage.
Builds go through plan_gemini._dry (a throwaway page, the way hf_build calls a template). No network: urlopen is faked.
"""
import contextlib, io, os, shutil, sys, tempfile, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import motion_insolite as MI, plan_gemini as PG

N = [0]


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        sys.exit(1)


class Resp:
    def __init__(self, data=b"", fail=None):
        self.data, self.fail = data, fail

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        if self.fail:
            raise self.fail
        return self.data


def main():
    saved = (MI.ASSETS, urllib.request.urlopen)
    d = tempfile.mkdtemp(prefix="yta_flags_")
    try:
        MI.ASSETS = d
        flags = os.path.join(d, "flags")
        print("1. flag_file: whole or not at all")
        urllib.request.urlopen = lambda url, timeout=None: Resp(fail=TimeoutError("read timed out"))
        try:
            MI.flag_file("fr"); raised = False
        except TimeoutError:
            raised = True
        ok(raised and not os.path.exists(os.path.join(flags, "fr.png")) and not os.path.exists(os.path.join(flags, "fr.png.part")),
           "a read that times out leaves no flag file behind (it left a 0-byte fr.png the next render used silently)")
        open(os.path.join(flags, "jp.png"), "wb").close()                # an old broken download
        urllib.request.urlopen = lambda url, timeout=None: Resp(b"\x89PNG fake flag")
        p = MI.flag_file("jp")
        ok(open(p, "rb").read() == b"\x89PNG fake flag", "a 0-byte flag in the cache is fetched again")
        urllib.request.urlopen = lambda url, timeout=None: (_ for _ in ()).throw(AssertionError("no download for a cached flag"))
        ok(MI.flag_file("jp") == p, "a good cached flag: no download")

        print("2. flag_badge: the render goes on without it")
        urllib.request.urlopen = lambda url, timeout=None: (_ for _ in ()).throw(OSError("[Errno 11001] getaddrinfo failed"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            why = PG._dry(MI.flag_badge, None, {"country": "de"})
        ok(why is None and "flag 'de' skipped" in out.getvalue(), f"no internet at render time: it builds, the badge skipped with a line ({why})")
        urllib.request.urlopen = lambda url, timeout=None: Resp(b"\x89PNG fake flag")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            why = PG._dry(MI.flag_badge, None, {"country": "it"})
        ok(why is None and "skipped" not in out.getvalue(), "a flag that downloads: the badge as before")

        print("3. teaser_strip without item photos draws nothing")
        ok(PG._dry(MI.teaser_strip, None, {"imgs": "items"}, footage=False) is None, "every item card found nothing ([]): it builds, nothing drawn")
        src = open(os.path.join(ROOT, "studio", "motion_insolite.py"), encoding="utf-8").read()
        ok("if not imgs:" in src.split("def teaser_strip", 1)[1].split("def ", 1)[0], "...it returns before its dark stage")
    finally:
        MI.ASSETS, urllib.request.urlopen = saved
        shutil.rmtree(d, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
