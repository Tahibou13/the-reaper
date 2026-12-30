"""Free disk space ("free up disk space" / disk almost full): delete rebuildable intermediates of finished projects, keep every final video.
python tools/free_space.py            dry run (sizes only)
python tools/free_space.py --apply    delete
Only projects with a final video in out/ are touched (a test folder keeps its finals next to its clips; AI clips cannot be rebuilt).
Kept in every project: out/ (finals), *.json (plan, words, job, picks, edit ...), voice / vo / script files, CREDITS.md.
Deleted: downloaded footage + render intermediates (pool, rushes, clips, cuts, src, cutaways, matte, hf*, *_pN part folders,
_thumbs, sheets, audio16k.wav, big *.mp4/*.mov/*.wav outside out/), the original of a voice-over the studio made clean when it
arrived (voice.orig.wav, original_podcast.wav ..., also in audio/ and in/ - only next to its clean copy, which holds the very same
samples: studio/voicecheck.py), and the Premiere Pro exports (out/premiere/: the page's
"Download for Premiere Pro" rebuilds one in seconds - its media are hard links of the project's clips, so they held that footage
on the disk). Skips projects touched in the last 36 h, ACTIVE ones and a Premiere export being built right now.
CapCut kits (out/capcut/<name>/, studio/capcut.py) are NEVER deleted while their CapCut project exists: CapCut reads the project's
clips from them (hard links, so the clips stay on the disk even when the project's own copies go). Deleted: an unfinished kit (its
kit.json not "done", over 1 h old) and a kit whose CapCut project is gone (deleted in CapCut and out of its recycle bin) - only while
CapCut's projects folder is still there, it is the folder CapCut uses NOW (studio/capcut.py locate: CapCut's Draft location setting -
a kit made for a folder CapCut no longer reads is kept, its project may have moved with the member's projects) and no project in it
(renamed, copied, in the recycle bin) still reads the kit; a project file that cannot be read (an encrypting CapCut) keeps every kit.
Nothing in out/capcut while a CapCut project is being made, and never a folder without our kit.json.
"Freed" counts a file only when every hard link of it goes (a clip still linked from another folder stays on the disk).
Windows junctions / symlinks are unlinked, never followed (a followed junction once deleted a shared library).
Also: the add-on export's frame-check indexes of a style's studied videos (user_styles/<id>/research/.frame_index/*.npz, 1-4 MB per
minute of studied video - flight_probe's 66 min: 76 MB) written over 36 h ago - a pure cache: sharing that style again reads its
studied videos once more (about 3 s a minute), nothing else changes. Temp files of index writes that never finished go too.
Smart finder (studio/smartlib.py, while the library grows): with --apply a finished video the member's library has not recorded
yet gives it the shots its review kept BEFORE its media/ goes (studio.smartlib.ingest, no picture model - the next round embeds them
from the library's copy), then the library is trimmed to its cap (files go, rows stay); the dry run prints "your library: 12.4 GB
of 20.0 GB - 3 finished video(s) would be stored first"."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, stat, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, "projects")
ACTIVE = re.compile(r"^(facecam_|c\d+_ref|shorts_|reaper_v2|podtest|sh_|the-rise-and-fall|clipper)")
DIRS = re.compile(r"^(pool|rushes|clips|cuts|src|cutaways|matte|rendered|ref|fsheet|hf.*|.*_p\d+|_thumbs|sheets|cap|in_norm|norm|media|tmp|frames|w\d*)$", re.I)
FILES = re.compile(r"(audio16k\.wav|\.(mp4|mov|mkv|webm|m4v|wav|png|jpg|jpeg)$)", re.I)
KEEP_FILES = re.compile(r"^(voice|vo|script|narration|podcast)\b|CREDITS", re.I)


def is_link(p):
    try:
        st = os.lstat(p)
    except OSError:
        return False
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)   # 0x400 = reparse point (junction)


def size(p):
    if is_link(p):
        return 0
    if os.path.isfile(p):
        return os.path.getsize(p)
    t = 0
    for dp, dn, fn in os.walk(p):
        dn[:] = [d for d in dn if not is_link(os.path.join(dp, d))]
        t += sum(os.path.getsize(os.path.join(dp, f)) for f in fn if not is_link(os.path.join(dp, f)))
    return t


def rm(p):
    if is_link(p):
        os.rmdir(p) if os.path.isdir(p) else os.unlink(p); return
    if os.path.isdir(p):
        for dp, dn, fn in os.walk(p, topdown=True):
            for d in list(dn):
                q = os.path.join(dp, d)
                if is_link(q):
                    os.rmdir(q); dn.remove(d)
        shutil.rmtree(p, ignore_errors=True)
    else:
        os.remove(p)


def files_of(p):
    """every real file under p (links / junctions not followed)"""
    if is_link(p):
        return
    if os.path.isfile(p):
        yield p; return
    for dp, dn, fn in os.walk(p):
        dn[:] = [d for d in dn if not is_link(os.path.join(dp, d))]
        for f in fn:
            q = os.path.join(dp, f)
            if not is_link(q):
                yield q


def freed(paths):
    """bytes really freed by deleting these paths: a hard-linked file counts once, and only when all its links are in the set"""
    seen, total = {}, 0
    for p in paths:
        for f in files_of(p):
            try:
                st = os.stat(f)
            except OSError:
                continue
            key = (st.st_dev, st.st_ino) if st.st_ino else f
            n = seen.get(key, (0, st.st_nlink, st.st_size))
            seen[key] = (n[0] + 1, st.st_nlink, st.st_size)
    for k, (n, links, sz) in seen.items():
        if n >= max(1, links):
            total += sz
    return total


def premiere_exports(out_dir, now):
    """out/premiere: the Premiere Pro exports (rebuildable) - kept while one is being built (a fresh .lock)"""
    pdir = os.path.join(out_dir, "premiere")
    if not os.path.isdir(pdir) or is_link(pdir):
        return []
    try:
        if any(e.endswith(".lock") and now - os.path.getmtime(os.path.join(pdir, e)) < 120 for e in os.listdir(pdir)):
            return []
    except OSError:
        return []
    return [pdir]


def kit_in_use(kit, root):
    """a project in CapCut's projects folder (or its recycle bin) still reads files of this kit - or one cannot be read (keep it)"""
    want = kit.replace("\\", "/").rstrip("/").lower() + "/"
    folders = []
    for base in (root, os.path.join(root, ".recycle_bin")):
        try:
            folders += [os.path.join(base, n) for n in os.listdir(base)]
        except OSError:
            if base == root:
                return True
    for d in folders:
        # the project's timeline file: draft_content.json (Windows), draft_info.json (CapCut for Mac: at the root and per timeline -
        # Mac 9.2.8+ works from Timelines/<id>/, the root copy may lag)
        tl = os.path.join(d, "Timelines")
        try:
            subs = [os.path.join(tl, n, "draft_info.json") for n in os.listdir(tl)]
        except OSError:
            subs = []
        for p in [os.path.join(d, "draft_content.json"), os.path.join(d, "draft_info.json")] + subs:
            if not os.path.isfile(p):
                continue
            try:
                txt = open(p, "rb").read().decode("utf-8", "replace")
            except OSError:
                return True
            if not txt.lstrip("\ufeff \r\n\t").startswith("{"):
                return True                                   # encrypted: cannot tell, keep
            if want in txt.replace("\\\\", "/").replace("\\", "/").lower():
                return True
    return False


def capcut_root():
    """the projects folder CapCut uses now (its Draft location setting, else its default; YTA_CAPCUT_DRAFTS wins) - None = unknown"""
    try:
        from studio import capcut as CC                  # the repo root is on sys.path (the licence line above)
        return CC.drafts_root()
    except Exception:                                    # noqa: BLE001 - unknown = every kit kept
        return None


def _same(a, b):
    return bool(a and b) and os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def capcut_kits(out_dir, now, current=...):
    """out/capcut: the CapCut kits that may go - an unfinished one (kit.json not "done", > 1 h old) or one whose CapCut project was
    deleted (its folder gone, CapCut's projects folder still there and still the one CapCut uses). A kit whose project exists is never in
    the list. current = CapCut's projects folder now (... = look it up)."""
    cdir = os.path.join(out_dir, "capcut")
    if not os.path.isdir(cdir) or is_link(cdir):
        return []
    try:
        names = os.listdir(cdir)
        if any(e.endswith(".lock") and now - os.path.getmtime(os.path.join(cdir, e)) < 120 for e in names):
            return []
    except OSError:
        return []
    out = []
    for n in names:
        k = os.path.join(cdir, n)
        if not os.path.isdir(k) or is_link(k):
            continue
        try:
            m = json.load(open(os.path.join(k, "kit.json"), encoding="utf-8"))
        except (OSError, ValueError):
            continue                                         # not one of our kits (a make_capcut.py kit, the member's own files): kept
        if not isinstance(m, dict):
            continue
        if m.get("state") != "done":
            try:
                if now - os.path.getmtime(os.path.join(k, "kit.json")) > 3600:
                    out.append(k)
            except OSError:
                pass
            continue
        df = m.get("draft_folder") or ""
        root = m.get("drafts_root") or os.path.dirname(df)
        if current is ...:
            current = capcut_root()
        if df and root and os.path.isdir(root) and not os.path.isdir(df) and _same(root, current) and not kit_in_use(k, root):
            out.append(k)
    return out


def kept_originals(d):
    """the originals studio/voicecheck.py make_clean kept of the voice-overs it made clean in one project folder (voice.orig.wav,
    original_podcast.wav ..., in the folder itself and in audio/ + in/: the desks' own recordings, a Viet Documentary's narration) -
    only while the clean copy they belong to is next to them: the very same samples, every one checked when it was made (2026-11-17
    review: a member whose recorder writes such headers kept two copies of every voice-over, never freed). Only make_clean's own: a
    WAV whose header is not its sound next to its clean WAV - never a words.orig.json, the words.json.orig studio/fix_align.py keeps,
    a script.orig.txt or a member's own *.orig.wav with a correct header (2026-11-17 verifier: the name alone matched them all)"""
    try:
        from studio.voicecheck import kept_original, clean_sibling, is_wav, problem
    except Exception:                                    # noqa: BLE001 - never what stops a cleanup: they just stay
        return []
    out = []
    for sub in ("", "audio", "in"):
        f = os.path.join(d, sub) if sub else d
        if not os.path.isdir(f) or is_link(f):
            continue
        for e in sorted(os.listdir(f)):
            p = os.path.join(f, e)
            try:
                if (kept_original(e) and os.path.isfile(p) and not is_link(p) and problem(p)
                        and is_wav(clean_sibling(p)) and not problem(clean_sibling(p))):
                    out.append(p)
            except Exception:                            # noqa: BLE001 - a file that cannot be read stays
                pass
    return out


def plan(d, now):
    """the paths free_space deletes in one project folder (nothing when out/ holds no final video: a test folder keeps its
    finals next to its clips, and AI-generated clips can't be rebuilt)"""
    out = []
    od = os.path.join(d, "out")
    if not (os.path.isdir(od) and any(re.search(r"\.(mp4|mov|mkv|webm|m4v)$", f, re.I) for f in os.listdir(od))):
        return out
    orig = kept_originals(d)
    out += orig
    orig = {os.path.normcase(p) for p in orig}
    for e in os.listdir(d):
        p = os.path.join(d, e)
        if os.path.normcase(p) in orig:
            continue
        if e == "out":
            for f in os.listdir(p):                          # drafts next to the final
                q = os.path.join(p, f)
                if re.search(r"(_draft|_old|_test|_v1)\.(mp4|mov)$", f, re.I) and os.path.isfile(q):
                    out.append(q)
            out += premiere_exports(p, now)
            out += capcut_kits(p, now)
            continue
        if os.path.isdir(p) and e.lower() == "media" and any(f.startswith("ai_shot_") for f in os.listdir(p)):
            out += [os.path.join(p, f) for f in os.listdir(p) if not f.startswith("ai_shot_")]   # the member's AI pictures stay
            continue
        if (os.path.isdir(p) and DIRS.match(e)) or (os.path.isfile(p) and FILES.search(e) and not KEEP_FILES.search(e)):
            out.append(p)
    return out


STYLES = os.path.join(ROOT, "user_styles")
FRAME_INDEX = os.path.join("research", ".frame_index")      # (studio/addons.py FRAME_INDEX)


def frame_indexes(now):
    """the add-on export's frame-check index entries (user_styles/<id>/research/.frame_index/*.npz, and *.tmp of a write that never
    finished) written over 36 h before now - a share running now reads or writes only fresh ones"""
    out = []
    try:
        styles = sorted(os.listdir(STYLES))
    except OSError:
        return out
    for s in styles:
        c = os.path.join(STYLES, s, FRAME_INDEX)
        if not os.path.isdir(c) or is_link(c) or is_link(os.path.join(STYLES, s)):
            continue
        for f in sorted(os.listdir(c)):
            p = os.path.join(c, f)
            try:
                if f.endswith((".npz", ".tmp")) and os.path.isfile(p) and not is_link(p) and now - os.path.getmtime(p) > 36 * 3600:
                    out.append(p)
            except OSError:
                pass
    return out


def last_touch(d):
    t = os.path.getmtime(d)
    for f in os.listdir(d):
        try:
            t = max(t, os.path.getmtime(os.path.join(d, f)))
        except OSError:
            pass
    return t


def _smartlib():
    """Smart finder's library module while the library grows (studio.smartlib.growing) and this run cleans the projects folder the
    library reads (a selftest's own folder never reaches the member's library), else None"""
    try:
        from studio import smartlib
        same = os.path.normcase(os.path.abspath(smartlib.PROJ)) == os.path.normcase(os.path.abspath(PROJ))
        return smartlib if same and smartlib.growing() else None
    except Exception:                                    # noqa: BLE001 - never what stops a cleanup
        return None


def main():
    apply = "--apply" in sys.argv
    now, total, rows = time.time(), 0, []
    sl, store = _smartlib(), []                          # (Smart finder: a finished video's kept shots go into the member's own
    for name in sorted(os.listdir(PROJ)):                #  library BEFORE its media/ goes - stage 4.3; the library's copy stays)
        d = os.path.join(PROJ, name)
        if not os.path.isdir(d) or is_link(d) or ACTIVE.match(name) or now - last_touch(d) < 36 * 3600:
            continue
        paths = plan(d, now)
        gone = freed(paths)
        med = os.path.normcase(os.path.join(d, "media"))
        # (media/ itself - or, when it holds the member's AI pictures, its other files one by one (plan): the 11-16 review - such a
        # video's kept clips were deleted unstored)
        if sl and any(os.path.normcase(p) == med or os.path.normcase(p).startswith(med + os.sep) for p in paths):
            try:
                if not sl.recorded(name):
                    store.append(name)
                    if apply:                            # (no picture model here: the next round embeds the rows from the copy)
                        sl.ingest(name, embed=False, say=lambda m: None)
            except Exception as e:                       # noqa: BLE001 - the cleanup goes on: that video's clips are just not kept
                print(f"your library: {name} not stored ({type(e).__name__}: {str(e)[:80]})")
        if apply:
            for p in paths:
                rm(p)
        if gone > 20 * 2**20:
            rows.append((gone, name)); total += gone
    if sl:
        try:
            if apply:
                sl.trim(say=lambda m: None)
            cap, have = sl.cap_bytes()
            print(f"your library: {have / 1e9:.1f} GB of {cap / 1e9:.1f} GB" + (
                f" - {len(store)} finished video(s) {'stored' if apply else 'would be stored'} first" if store else "")
                + f" ({sl.LIB}; smaller: python -m studio.smartlib set cap_gb <N>, then python -m studio.smartlib trim)")
        except Exception as e:                           # noqa: BLE001
            print(f"your library: not checked ({type(e).__name__}: {str(e)[:80]})")
    for g, n in sorted(rows, reverse=True)[:25]:
        print(f"{g / 2**30:6.2f} GB  {n}")
    fi = frame_indexes(now)                              # the shared styles' frame-check cache (rebuilt on the next share)
    fg = freed(fi)
    if apply:
        for p in fi:
            try:
                os.remove(p)
            except OSError:                              # (in use by an export right now: kept)
                pass
    if fi:
        print(f"frame-check indexes of shared styles: {fg / 2**20:.0f} MB in {len(fi)} file(s) - sharing a style again reads its "
              f"studied videos once more (about 3 s a minute)")
    cache = os.path.join(os.environ.get("TEMP", ""), "hyperframes-extract-cache-u")
    cg = 0
    if os.path.isdir(cache):
        for e in os.listdir(cache):
            p = os.path.join(cache, e)
            if now - os.path.getmtime(p) > 3 * 3600:       # entries an active render could be reading are kept
                cg += size(p)
                if apply:
                    rm(p)
    print(f"projects: {total / 2**30:.1f} GB · render cache: {cg / 2**30:.1f} GB · {'DELETED' if apply else 'dry run'}")


if __name__ == "__main__":
    main()
