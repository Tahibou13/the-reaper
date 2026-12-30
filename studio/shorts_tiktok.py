# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""The TikTok target of the Shorts engine (2026-12-15): a finished short project -> its TikTok version, never posted by the tool.

  python -m studio.shorts tiktok <slug> [--workers 2] [--reset]

1. projects/<slug>_tiktok = a copy of the short (pool/ clips/ src/ hard-linked, no extra disk) with shorts.json "platform": "tiktok":
   captions + devices kept out of TikTok's UI (SAFE_ZONES["tiktok"] in studio/shorts.py: the bottom ~25 % caption / username row,
   the right ~180 px button column, the top ~150 px tabs); devices outside are moved in (printed).
2. LENGTH: TikTok Creator Rewards pays only videos of 1 minute or more (checked 2026-12-15) -> the TikTok version must last
   >= 61 s. A shorter voice-over stops here with the words to add to projects/<slug>_tiktok/script.txt (keep every shot's "at"
   word and their order); run the command again: it re-voices with the SAME voice + rate (words.json) and makes the short.
3. make (build -> render -> sheet -> qc with the TikTok checks: K safe zone = PROBLEM, T length + no YouTube call to action) ->
   projects/<slug>/out/short_tiktok.mp4 + out/tiktok.txt (TikTok caption + hashtags + credits + the AI-content label line)
   + out/youtube.txt (the YouTube Shorts description, next to it). The YouTube short (out/short.mp4) is never touched.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, subprocess, sys, unicodedata
from studio import shorts as S
from studio import shortslint as SL

COPY_DIRS = ("pool", "clips", "src", "ref", "media")
SKIP_FILES = {"progress.json", "make.log"}
STOP = {"pourquoi", "comment", "quand", "les", "des", "une", "est", "the", "why", "how", "what", "and", "for", "with", "script"}


def tt_slug(slug):
    return slug if slug.endswith("_tiktok") else f"{slug}_tiktok"


def _link_tree(a, b):
    """copy a folder with hard links (same disk: no extra space), a plain copy where a link fails"""
    def cp(s, d):
        try:
            os.link(s, d)
        except OSError:
            shutil.copy2(s, d)
    shutil.copytree(a, b, copy_function=cp, dirs_exist_ok=True)


def clamp_devices(cfg):
    """move every device into the TikTok safe zone -> list of 'type at: (x, y) -> (x, y)' lines"""
    sz = S.SAFE_ZONES["tiktok"]; moved = []
    def fix(x, y, r):
        nx = min(x, sz["right"] + 60 - r * 0.5) if x is not None else x
        ny = y
        if y is not None:
            ny = max(min(y, sz["bottom"] - r * 0.5), sz["top"] + r * 0.5)
        return (round(nx) if nx is not None else None), (round(ny) if ny is not None else None)
    for d in cfg.get("devices") or []:
        r = float(d.get("r") or 60)
        x, y = d.get("x"), d.get("y")
        nx, ny = fix(x, y, r)
        if (nx, ny) != (x, y):
            moved.append(f"{d.get('type')} at '{d.get('at', d.get('t'))}': ({x}, {y}) -> ({nx}, {ny})")
            if x is not None:
                d["x"] = nx
            if y is not None:
                d["y"] = ny
        for p in d.get("path") or []:
            if isinstance(p, list) and len(p) >= 3:
                p[1], p[2] = fix(p[1], p[2], r)
        if d.get("type") == "label" and d.get("pos") == "bottom":
            d["pos"] = "top"; moved.append(f"label at '{d.get('at')}': pos bottom -> top")
    co = cfg.get("caption_opts") or {}
    if co.get("y") and co["y"] > sz["cap_y"]:
        moved.append(f"caption_opts y {co['y']} -> {sz['cap_y']}"); co["y"] = sz["cap_y"]
    return moved


def prepare(slug, reset=False):
    """projects/<slug>_tiktok from projects/<slug> (only the first time, or --reset) -> (tt slug, created?)"""
    tt = tt_slug(slug); src, dst = S.P(slug), S.P(tt)
    if not os.path.isfile(os.path.join(src, "shorts.json")):
        sys.exit(f"[tiktok] no projects/{slug}/shorts.json - make the short first")
    fresh = reset or not os.path.isfile(os.path.join(dst, "shorts.json"))
    if fresh:
        os.makedirs(dst, exist_ok=True)
        for f in os.listdir(src):
            p = os.path.join(src, f)
            if os.path.isfile(p) and f not in SKIP_FILES:
                shutil.copy2(p, os.path.join(dst, f))
            elif os.path.isdir(p) and f in COPY_DIRS:
                _link_tree(p, os.path.join(dst, f))
    cfg = S.jl(os.path.join(dst, "shorts.json"), {}) or {}
    cfg["platform"] = "tiktok"
    if cfg.get("tiktok_rewards") and float(cfg.get("target_s") or 0) < S.TIKTOK_MIN_S:
        cfg["target_s"] = S.TIKTOK_MIN_S              # only when the niche's own outliers pass 1 min (tiktok_niche --slug)
    for m in clamp_devices(cfg):
        print("[tiktok] moved into the safe zone:", m)
    json.dump(cfg, open(os.path.join(dst, "shorts.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"[tiktok] projects/{tt}" + (" created (a copy of the short, platform tiktok)" if fresh else " (kept: --reset copies it again)"))
    return tt, fresh


def _voice_of(slug):
    """the voice + edge-tts rate the short was voiced with (words.json), so the TikTok version keeps the SAME voice"""
    w = S.jl(S.P(slug, "words.json"), {}) or {}
    name = w.get("voice")
    m = re.search(r"([+-]\d+%)", str(w.get("engine") or ""))
    return name, (m.group(1) if m else None), w.get("speed"), w.get("label")


def _voice_len(slug):
    w = S.jl(S.P(slug, "words.json"), {}) or {}
    ws = w.get("words") if isinstance(w, dict) else w
    return float(ws[-1]["e"]) if ws else 0.0, len(ws or [])


def _strip(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def hashtags(cfg, lang, n=5):
    """shorts.json "tiktok_tags" if set, else the title / topic's names ("GTA 6" -> #gta6) + the For You tags of the language"""
    if cfg.get("tiktok_tags"):
        return ["#" + t.lstrip("#") for t in cfg["tiktok_tags"]][:n]
    text = re.sub(r"\(.*?\)", " ", f"{cfg.get('title') or ''} {cfg.get('topic') or ''}")
    toks = re.findall(r"[A-Za-zÀ-ſ]+(?:\s\d+)?", text)
    tags = []
    for i, t in enumerate(toks):                      # names only: capitalised words (not the sentence's first word) / acronyms
        word = t.split()[0]
        if not word[0].isupper() or (i == 0 and not word.isupper()):
            continue
        base = _strip(t).lower().replace(" ", "")
        if len(re.sub(r"\d", "", base)) < 2 or re.sub(r"\d", "", base) in STOP:
            continue
        tags.append(base)
        if re.search(r"\d", base):
            tags.append(re.sub(r"\d+", "", base))
    tags += ["pourtoi", "fyp"] if lang == "fr" else ["fyp", "foryou"]
    out = []
    for t in tags:
        if t and t not in out:
            out.append(t)
    return ["#" + t for t in out[:n]]


def _lang_of(cfg, text, voice_name=""):
    """the script's language: shorts.json "lang" if set, else French / Spanish / English by common words (a voice NAME says nothing)"""
    if cfg.get("lang"):
        return str(cfg["lang"])[:2].lower()
    w = re.findall(r"[a-zà-ÿ']+", (text or "").lower())
    fr = sum(x in {"le", "la", "les", "des", "est", "et", "une", "pour", "pas", "qui", "à", "en", "du", "ça", "toi"} for x in w)
    es = sum(x in {"el", "los", "las", "es", "y", "una", "para", "no", "que", "por", "del", "tú"} for x in w)
    en = sum(x in {"the", "is", "and", "a", "to", "of", "it", "you", "for", "in", "that", "was"} for x in w)
    best = max((fr, "fr"), (es, "es"), (en, "en"))
    return best[1] if best[0] else "en"


def descriptions(slug, tt):
    """out/tiktok.txt + out/youtube.txt in projects/<slug>/out"""
    cfg = S.merged_cfg(S.jl(S.P(tt, "shorts.json"), {}) or {})
    name, _, _, label = _voice_of(tt)
    lang = _lang_of(cfg, S._script_text(tt), name)
    sents = SL.sentences(S._script_text(tt)) or [cfg.get("topic") or ""]
    hook, last = sents[0], sents[-1]
    title = re.sub(r"\s*\(.*?\)\s*", " ", cfg.get("title") or hook).strip()
    used = sorted({str(s_.get("src", "")).replace("\\", "/") for s_ in cfg.get("shots") or []})
    cr = S.credits_of(tt)
    credits = list(dict.fromkeys(str(cr[u]).strip().rstrip(" -") for u in used if u in cr and cr[u]))
    cred_h = "Sources :" if lang == "fr" else "Sources:"
    ask = next((x for x in reversed(sents[-2:]) if "?" in x), "")   # the closing question (the last line may be "write it below")
    tags = hashtags(cfg, lang)
    tk = [f"{hook} {ask}".strip(), "", " ".join(tags)]
    if credits:
        tk += ["", cred_h] + credits
    ai = ("AI voice" if not label else label)
    N = S.jl(os.path.join(S.ROOT, cfg["tiktok_niche"]), {}) if cfg.get("tiktok_niche") else {}
    if N and N.get("best_hours_utc"):
        tk += ["", f"# post at: {', '.join(str(h) + 'h' for h in N['best_hours_utc'])} UTC, {', '.join(N.get('best_days') or [])} "
                   "(when this niche's outliers went up)"]
    tk += ["", "# for the member, not the caption: turn ON TikTok's \"AI-generated content\" label when posting (" + ai + ")",
           "# post by hand from the TikTok app / TikTok Studio - The Reaper never posts by itself"]
    yt = [title, "", hook, "", " ".join(["#shorts"] + [t for t in tags if t not in ("#fyp", "#foryou", "#pourtoi")][:3])]
    if credits:
        yt += ["", cred_h] + credits
    os.makedirs(S.P(slug, "out"), exist_ok=True)
    for f, L in (("tiktok.txt", tk), ("youtube.txt", yt)):
        open(S.P(slug, "out", f), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    bad = SL.tiktok_checks("\n".join(tk[:3]))
    for st, msg, ln in bad:
        print(f"[tiktok] {st}: tiktok.txt - {msg}")
    return S.P(slug, "out", "tiktok.txt"), S.P(slug, "out", "youtube.txt")


def _min_len(cfg):
    """the length floor the NICHE decided: 61 s when tiktok_rewards (its outliers mostly pass 1 min), else none (None = no niche yet)"""
    if "tiktok_rewards" not in cfg:
        return None
    return S.TIKTOK_MIN_S if cfg.get("tiktok_rewards") else 0.0


def tiktok(slug, workers=None, reset=False, review=True):
    own = S.platform_of(S.jl(S.P(slug, "shorts.json"), {}) or {}) == "tiktok" and not slug.endswith("_tiktok")
    if own:                                           # a short MADE for TikTok (new --platform tiktok): no copy, its own folder
        base = tt = slug
    else:                                             # a finished YouTube short -> its TikTok copy
        base = slug[:-len("_tiktok")] if slug.endswith("_tiktok") else slug
        tt, fresh = prepare(base, reset)
    sc, vo = S.P(tt, "script.txt"), S.P(tt, "voice.mp3")
    if os.path.isfile(sc) and os.path.isfile(vo) and os.path.getmtime(sc) > os.path.getmtime(vo) + 1:
        name, rate, speed, _ = _voice_of(tt)          # re-voice an edited script with the SAME voice + rate
        print(f"[tiktok] script.txt changed -> voice again with {name} {rate or ''}".rstrip())
        S.voice(tt, name, rate, speed if speed and speed != 1.0 else None)
    cfg = S.jl(S.P(tt, "shorts.json"), {}) or {}
    lint = SL.tiktok_checks(S._script_text(tt), cfg.get("title") or "")
    end, nw = _voice_len(tt)
    floor = _min_len(cfg)
    stop = []
    if floor is None:
        stop.append(f"  NICHE   no TikTok niche measured for this short: `python -m studio.tiktok_niche scan @creator1 @creator2 ... "
                    f"--topic \"...\" --slug {tt}` (and `reap @best --slug {tt}`) - its length comes from TikTok's own outliers")
    elif end + 0.3 < floor:
        wps = nw / end if end else 3.0
        add = int((floor + 1.0 - end) * wps + 0.999)
        stop.append(f"  LENGTH  the voice-over lasts {end:.1f} s; this niche's outliers mostly run >= 1 min (Creator Rewards) -> "
                    f">= {floor:.0f} s.\n          Add ~{add} words ({wps:.1f} words/s) to projects/{tt}/script.txt: real story beats, "
                    "keep every shot's \"at\" word first in its place (no earlier copy of it).")
    for st_, msg, ln in lint:
        stop.append(f"  CTA     {msg}\n          > {ln}")
    if stop:
        print("\nTIKTOK: NOT READY\n" + "\n".join(stop))
        print(f"  then:   python -m studio.shorts tiktok {base}")
        sys.exit(2)
    probs = S.make(tt, workers)
    out = S.P(tt, "out", "short.mp4")
    os.makedirs(S.P(base, "out"), exist_ok=True)
    if not own:
        shutil.copy2(out, S.P(base, "out", "short_tiktok.mp4"))
        for a, b in (("qc.json", "qc_tiktok.json"), ("sheet.jpg", "sheet_tiktok.jpg"), ("cuts.jpg", "cuts_tiktok.jpg")):
            if os.path.isfile(S.P(tt, "out", a)):
                shutil.copy2(S.P(tt, "out", a), S.P(base, "out", b))
    tk, yt = descriptions(base, tt)
    if own and os.path.isfile(out):
        shutil.copy2(out, S.P(base, "out", "short_tiktok.mp4"))
    verdict = None
    if not probs and review:                          # the reasoning agents (studio/tiktok_review.py): 3 passes on THIS render
        from studio import tiktok_review as TR
        r = TR.review(tt)
        verdict = r["verdict"] if r else "PENDING"
    state = ("qc PROBLEMS - fix them in projects/" + tt) if probs else ("READY (3 review passes: PASS)" if verdict == "PASS" else
             "MADE, NOT REVIEWED (--no-review): run python -m studio.tiktok_review " + tt if not review else
             f"REVIEW {verdict} - read the agents' fixes (projects/{tt}/out/tiktok_review.json), fix, run again")
    print(f"\nTIKTOK: {state}")
    print(f"  video   {S.P(base, 'out', 'short_tiktok.mp4')}  ({S._dur(out):.1f} s)")
    print(f"  text    {tk}\n          {yt}")
    print(f"  LOOK    {S.P(tt, 'out', 'sheet.jpg')} - captions + devices clear of the TikTok UI (bottom / right column)")
    print("  never posted by the tool: the member posts it (AI-generated content label ON)")
    return probs or ([] if verdict == "PASS" else [f"review {verdict or 'not run'}"])
