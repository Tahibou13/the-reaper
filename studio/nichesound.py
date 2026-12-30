"""The voice's tone and the mix's loudness copied from the top videos of the niche (reap what works).

aviation: measured 2026-12-15 (ffmpeg ebur128, astats per band, mid/side) on the first 10 min of
TheFlightChannel "Comair 5191" (3.2 M views), neo "The Worst Crash That Never Happened" (10.4 M) and
Mentour Pilot "Comair 5191" (0.9 M). Bands: RMS dB relative to the 200 Hz band, averaged.
Same profile as Kadra Studio (src/docu/niche.ts): keep the two in step.

    voice_chain(slug, voice_file) -> (ffmpeg filter for the voice, label for the log)
"""
import json, os, re, subprocess

NICHE_SOUND = {
    # music: the bed under the voice (dB), its lift in the gaps between lines (dB) and its width (extrastereo m).
    # Measured: the refs' side channel (the music: the voice sits in the centre) is 9-22 dB under the mid
    # (avg -14.6), ours was -24.8; their short-term loudness spreads 5-14 LU (the music swells between
    # lines), ours 2.3. Demucs (2026-12-15): their background (music + ambience) sits -7.7 / -6.8 / -25 dB under the voice
    # (avg -13), ours -28 (Reaper) / -39 (Kadra). A louder, wider bed that lifts more in the gaps brings both to the niche.
    # edit: the top videos' editing (TheFlightChannel / neo / Mentour, first 10 min measured with ffmpeg, 2026-12-15):
    # 3.1 hard cuts/min (0.7-6.4) with 40 % dissolves, 16 SFX onsets/min (2.6-24; ours 35-39), luma 74, contrast 51.
    "aviation": {"lufs": -16.0, "lra": 7.0, "music": {"under": -14.0, "gap": 9.0, "width": 1.6},
                 "edit": {"sfx_per_min": 20, "luma": 74, "dissolve": 0.4},
                 # ambience: a cabin / engine bed under everything - TheFlightChannel's background is mostly engine noise
                 # (CLAP 0.96, Demucs: background alone 39 % of the time). Synthesised (no licence), its spectrum matched
                 # to that stem. dB under the voice, constant (it does not duck: the cabin never stops).
                 "ambience": {"under": -24.0},
                 # beats: breathing room in the narration - the top videos leave 16 runs of 2 s+ without a voice per 10 min
                 # (TheFlightChannel 31, neo 16, Mentour 1; ours 0). A generated voice gets `per_10min` pauses of `secs` at
                 # sentence ends, never in the hook; the music swells into them (the bed's gap lift).
                 "beats": {"per_10min": 12, "secs": 2.0, "after": 25.0},  # Kadra: src/docu/niche.ts
                 "bands": [(1000, -0.2), (3500, -9.0), (7000, -11.3), (11000, -18.9)]},
}
# 2026-12-19 (sound vs the niche, report: projects/_son_avant_apres/RAPPORT_MESURE.md): Demucs stems of 2-3 top videos per
# niche vs ours. "music.under" is moved by the HEARD gap (refs' background under the voice minus ours), because the bed's own
# setting and what is heard differ by up to 12 dB (Comair: set -14.5, heard -26.5 vs neo -15.1 / Mentour -23.9).
# fx_db / duck_ratio: our GTA mix has ~21 cues/min but only ~4/min are heard (refs: 15-55 heard, median 28, 75 % on a word):
# the effects are made louder and ducked less; the count stays the designer's (capped at the niche's median).
NICHE_SOUND["aviation"]["music"]["under"] = -8.0   # heard -26.5 -> refs' -19.5 (neo / Mentour): +6 (not the full +7: one piece measured)
NICHE_SOUND["aviation"]["tame"] = "deesser=i=0.35,acompressor=threshold=-20dB:ratio=1.8:attack=15:release=200:makeup=1.5"  # LRA 2.2 vs refs 4.8-5.6
NICHE_SOUND["restaurants"] = {   # Modern Business (3.8 M), Company Man (3.1 M), Weird History Food; ours: Quiznos
    "lufs": -16.0, "lra": 4.0,
    "music": {"under": -18.0, "gap": 5.0, "width": 1.3},   # heard: refs median -20.7, ours -25.5 at -23 -> +5
    "edit": {"sfx_per_min": 30},
    "bands": [(1000, -1.9), (3500, -6.7), (7000, -9.0), (11000, -19.7)]}   # refs' median; ours -3.6 / -10.4 / -13.0 / -24.7 (dull)
NICHE_SOUND["gta"] = {   # 3 top French GTA 6 channels (library/niche_ref_gta_fr); ours: GTA 6 15 astuces v2
    "lufs": -14.0, "lra": 4.0,
    "music": {"under": -18.0, "gap": 3.0, "width": 1.2},   # heard: refs median -21.2, ours -26.7 at -23 -> +5
    "edit": {"sfx_per_min": 28, "fx_db": 4.0, "duck_ratio": 2.5},
    "bands": [(1000, -5.1), (3500, -12.8), (7000, -14.0), (11000, -23.6)]}  # refs' median; ours a touch brighter at 11 kHz
KEYWORDS = {"gta": r"\b(gta|vice city|leonida|rockstar|lucia|jason)\b",
            "restaurants": r"\b(restaurants?|franchis\w*|menus?|sandwich(?:es)?|pizzas?|burgers?|diners?|bankruptcy|eatery|fast[- ]food)\b",
            "aviation": r"\b(flight|crash|airline|airliner|aircraft|runway|cockpit|pilot|ntsb|boeing|airbus|mayday|plane)s?\b"}

CLEAN = "highpass=f=70"
TAME = "deesser=i=0.35,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2,acompressor=threshold=-14dB:ratio=2:attack=3:release=60"


def _band(f):
    if f >= 11000:
        return "highpass=f=11000"
    return f"bandpass=f={f}:width_type=o:w={1 if f >= 3500 else 1.5}"


def _rms(path, flt):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", f"{flt},astats=measure_perchannel=none:measure_overall=RMS_level",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"RMS level dB:\s*(-?[\d.]+)", r.stderr or "")
    return float(m.group(1)) if m else None


def music_of(slug, projects_dir="projects"):
    """The niche's music bed settings, or None (the sound designer's own choice stays)."""
    return (NICHE_SOUND.get(niche_of(slug, projects_dir)) or {}).get("music")


AMBIENCE_EQ = ("equalizer=f=63:t=o:w=1.2:g=-9,equalizer=f=125:t=o:w=1:g=-3,equalizer=f=500:t=o:w=1:g=2.5,"
               "equalizer=f=4000:t=o:w=1:g=2.5,equalizer=f=8000:t=o:w=1.5:g=3")   # Kadra: src/docu/niche.ts AMBIENCE_EQ


def ambience_of(slug, projects_dir="projects"):
    """The niche's ambience bed settings, or None."""
    return (NICHE_SOUND.get(niche_of(slug, projects_dir)) or {}).get("ambience")


def make_ambience(out_wav, seconds, rms_db):
    """A cabin / engine bed of `seconds`, its RMS at rms_db dBFS: two brown noises (a wide stereo) + a faint hiss, the slow
    swell of an airliner's hum, the spectrum of TheFlightChannel's background. Made once per length, cached."""
    if os.path.exists(out_wav):
        return out_wav
    tmp = out_wav + ".raw.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=c=brown:r=48000:a=0.5:s=1", "-f", "lavfi",
                    "-i", "anoisesrc=c=brown:r=48000:a=0.5:s=2", "-f", "lavfi", "-i", "anoisesrc=c=pink:r=48000:a=0.08:s=3",
                    "-filter_complex", "[0][1]amerge=inputs=2[st];[2]pan=stereo|c0=c0|c1=c0,highpass=f=300,lowpass=f=3000[hiss];"
                    f"[st][hiss]amix=inputs=2:normalize=0,highpass=f=35,lowpass=f=12000,tremolo=f=0.13:d=0.12,{AMBIENCE_EQ}",
                    "-t", f"{seconds:.2f}", tmp], check=True)
    now = _rms(tmp, "anull") or -30.0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={rms_db - now:.2f}dB,afade=t=in:d=3,afade=t=out:st={max(0, seconds - 3):.2f}:d=3",
                    out_wav], check=True)
    os.remove(tmp)
    return out_wav


def add_beats(slug, audio, words_json, projects_dir="projects", log=print):
    """Pauses of the niche's top videos into a GENERATED voice-over (audio + words.json, both rewritten). Sentence ends nearest
    every 600/per_10min s get `secs` of silence; later words shift. Returns the number of pauses added (0 = none / no profile)."""
    import numpy as np, json as _json
    b = (NICHE_SOUND.get(niche_of(slug, projects_dir)) or {}).get("beats")
    if not b or not os.path.exists(audio) or not os.path.exists(words_json):
        return 0
    d = _json.load(open(words_json, encoding="utf-8"))
    if d.get("beats"):
        return 0                                                    # already done (a resumed job)
    w = d.get("words") or []
    ks, ke = ("s", "e") if w and "s" in w[0] else ("start", "end")        # the Reaper's {w, s, e} or {word, start, end}
    txt = lambda x: str(x.get("w", x.get("word", x.get("text", "")))).rstrip()
    ends = [i for i in range(len(w) - 1) if float(w[i][ke]) >= b["after"]       # a sentence end: its punctuation, else the
            and (txt(w[i]).endswith((".", "!", "?")) or float(w[i + 1][ks]) - float(w[i][ke]) >= 0.3)]   # voice's own breath
    if not ends:
        return 0
    step, picks, t = 600.0 / b["per_10min"], [], b["after"] + 600.0 / b["per_10min"] / 2
    last = float(w[-1][ke])
    while t < last - 10:
        i = min(ends, key=lambda i: abs(float(w[i][ke]) - t))
        if i not in picks and abs(float(w[i][ke]) - t) < step / 2:
            picks.append(i)
        t += step
    if not picks:
        return 0
    sr = 48000
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True)
    y = np.frombuffer(r.stdout, np.float32)
    gap = np.zeros(int(b["secs"] * sr), np.float32)
    cuts = sorted(picks)
    segs, prev = [], 0
    for i in cuts:                                                   # the pause starts mid-way to the next word (the breath stays)
        at = int(((float(w[i][ke]) + float(w[i + 1][ks])) / 2) * sr)
        segs += [y[prev:at], gap]; prev = at
    segs.append(y[prev:])
    out = np.concatenate(segs)
    tmp = audio + ".beats" + os.path.splitext(audio)[1]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", tmp], input=out.tobytes(), check=True)
    os.replace(tmp, audio)
    for k, x in enumerate(w):
        sh = sum(b["secs"] for i in cuts if k > i)
        if sh:
            x[ks] = round(float(x[ks]) + sh, 3); x[ke] = round(float(x[ke]) + sh, 3)
    d["words"] = w; d["beats"] = [round(float(w[i][ke]), 2) for i in cuts]
    if d.get("duration"):
        d["duration"] = round(float(d["duration"]) + b["secs"] * len(cuts), 3)
    _json.dump(d, open(words_json, "w", encoding="utf-8"), ensure_ascii=False)
    log(f"[voice] {len(cuts)} pauses of {b['secs']:g} s added at sentence ends, like the niche's top videos")
    return len(cuts)


def edit_of(slug, projects_dir="projects"):
    """The niche's editing targets (SFX density, brightness), or None."""
    return (NICHE_SOUND.get(niche_of(slug, projects_dir)) or {}).get("edit")


GRADES = [  # darker + a soft vignette, from light to strong: the one whose result lands nearest the niche's luma wins
    "vignette=PI/6",
    "curves=all='0/0 0.3/0.22 0.7/0.72 1/1',vignette=PI/6",
    "curves=all='0/0 0.35/0.2 0.65/0.7 1/1',vignette=PI/6",
]


def _luma(video, vf=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-t", "600", "-i", video, "-vf",
                        f"fps=0.2,scale=320:180,{vf + ',' if vf else ''}signalstats,metadata=print:file=-", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    y = [float(m) for m in re.findall(r"YAVG=([\d.]+)", (r.stdout or "") + (r.stderr or ""))]
    return sum(y) / len(y) if y else None


def grade_for(video, luma):
    """The grade that brings a video's mean luma to the niche's (None when it is already within 6)."""
    now = _luma(video)
    if now is None or now - luma <= 6:
        return None
    best = min(((abs((_luma(video, g) or now) - luma), g) for g in GRADES))
    return best[1]


def thin_cues(cues, per_min, accent=lambda c: False):
    """Keep the niche's SFX density: the louder sounds first, none within 60/per_min s of a kept one.
    Text / UI accents (pops, clicks) stay - they are not what makes a video feel busy."""
    gap = 60.0 / per_min
    keep, kept_t = [], []
    for c in sorted(cues, key=lambda c: -float(c.get("vol", 0.3))):
        t = float(c["t"])
        if accent(c) or all(abs(t - k) >= gap for k in kept_t):
            keep.append(c)
            if not accent(c):
                kept_t.append(t)
    return sorted(keep, key=lambda c: float(c["t"]))


def niche_of(slug, projects_dir="projects"):
    """The niche a project belongs to, from its title and script; None when no profile matches."""
    txt = ""
    for name in ("job.json", "script.txt", "lines.txt"):
        p = os.path.join(projects_dir, slug, name)
        if os.path.exists(p):
            try:
                txt += open(p, encoding="utf-8", errors="ignore").read(20000)
            except OSError:
                pass
    for niche, rx in KEYWORDS.items():
        if len(re.findall(rx, txt, re.I)) >= 5:
            return niche
    return None


def voice_chain(slug, voice_file, projects_dir="projects"):
    """Every TTS voice gets the clean-up (rumble, sibilance, gentle 2-stage compression); a voice in a
    measured niche also gets its tone matched to the niche's top videos (each band moved at most 6 dB)."""
    niche = niche_of(slug, projects_dir)
    prof = NICHE_SOUND.get(niche)
    if not prof:
        return f"{CLEAN},{TAME}", "voice: clean-up only (no niche profile)"
    def rel_bands(path):
        body = _rms(path, "bandpass=f=200:width_type=o:w=1.5")
        return {f: (None if body is None or (o := _rms(path, _band(f))) is None else o - body) for f, _ in prof["bands"]}

    def chain(gains):
        eq = [f"treble=g={gains[f]:.1f}:f=10000" if f >= 11000 else f"equalizer=f={f}:t=q:w={1.2 if f >= 7000 else 1}:g={gains[f]:.1f}"
              for f, _ in prof["bands"]]
        return ",".join([CLEAN, *eq, prof.get("tame", TAME)])

    own = rel_bands(voice_file)
    gains = {f: 0.0 if own[f] is None else max(-6.0, min(6.0, rel - own[f])) for f, rel in prof["bands"]}
    # the bands overlap (the 7 kHz bell and the 10 kHz shelf both lift 7 kHz): one pass overshoots
    # by 2-3 dB. Apply on up to 2 min, measure, correct once.
    probe = os.path.splitext(voice_file)[0] + ".match-probe.wav"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "120", "-i", voice_file, "-af", f"aresample=48000,{chain(gains)}", probe])
    if r.returncode == 0:
        got = rel_bands(probe)
        gains = {f: gains[f] if got[f] is None else max(-9.0, min(9.0, gains[f] + rel - got[f])) for f, rel in prof["bands"]}
        os.remove(probe)
    moves = [f"{f / 1000:g}kHz {gains[f]:+.1f}" for f, _ in prof["bands"]]
    return chain(gains), f"voice matched to the {niche} niche: {', '.join(moves)}"


if __name__ == "__main__":
    import sys
    print(json.dumps(voice_chain(sys.argv[1], sys.argv[2]), indent=1))
