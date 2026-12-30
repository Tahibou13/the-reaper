"""ai33.pro (OpenSpeaker) API probe: voices, TTS, music (Suno), SFX. Key read from .env, sent only as xi-api-key header to api.ai33.pro.
Usage: python tools/ai33_test.py voices | tts | music | sfx | all
"""
import os, sys, json, time, pathlib, subprocess
import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://api.ai33.pro"
OUT = ROOT / "library" / "ai33_test"
LINE = "Dans GTA 6, ce détail caché change tout. Et presque personne ne l'a remarqué."


def key():
    for l in (ROOT / ".env").read_text(encoding="utf8").splitlines():
        if l.startswith("AI33_KEY="):
            return l.split("=", 1)[1].strip().strip('"\'')
    raise SystemExit("AI33_KEY missing")


H = {"xi-api-key": key()}


def call(method, path, **kw):
    r = requests.request(method, BASE + path, headers=H, timeout=120, **kw)
    try:
        j = r.json()
    except Exception:
        j = {"raw": r.text[:300]}
    return r.status_code, j


def voices(provider, **q):
    q = dict(provider=provider, page_size=100, **q)
    s, j = call("GET", "/v3/voices", params=q)
    return s, j


def wait(task_id, every=4, limit=300):
    t0 = time.time()
    while time.time() - t0 < limit:
        s, j = call("GET", f"/v1/task/{task_id}")
        if j.get("status") in ("done", "error", "failed"):
            return j
        time.sleep(every)
    return {"status": "timeout"}


def download(url, dest):
    r = requests.get(url, timeout=120)  # result URLs are not ai33's API host: no key sent
    r.raise_for_status()
    dest.write_bytes(r.content)


def cmd_voices():
    OUT.mkdir(parents=True, exist_ok=True)
    allv = {}
    for prov in ("elevenlabs", "minimax", "edge", "fishaudio", "kokoro", "vbee"):
        for lang in ("French", "fr"):
            s, j = voices(prov, language=lang)
            n = len(j.get("data") or [])
            print(prov, lang, s, n, (j.get("pagination") or {}).get("total"))
            if n:
                allv[prov] = j["data"]
                break
    (OUT / "voices_fr.json").write_text(json.dumps(allv, ensure_ascii=False, indent=1), encoding="utf8")
    for prov, lst in allv.items():
        for v in lst[:40]:
            print(prov, "|", v.get("voice_id"), "|", v.get("name"), "|", v.get("gender"), "|", v.get("language"), "|", ",".join(v.get("tags") or [])[:60])


def cmd_tts(ids):
    OUT.mkdir(parents=True, exist_ok=True)
    for vid in ids:
        s, j = call("POST", "/v3/text-to-speech", files={"text": (None, LINE), "voice_id": (None, vid), "speed": (None, "1")})
        print(vid, s, {k: v for k, v in j.items()})
        tid = j.get("task_id")
        if not tid:
            continue
        r = wait(tid)
        print("  ->", r.get("status"), "credit_cost", r.get("credit_cost"), r.get("error_message"))
        url = r.get("output_uri") or (r.get("metadata") or {}).get("audio_url")
        if url:
            download(url, OUT / ("tts_" + vid.replace(":", "_") + ".mp3"))


def cmd_music():
    OUT.mkdir(parents=True, exist_ok=True)
    body = {"create_mode": "simple", "make_instrumental": True,
            "gpt_description_prompt": "Dark tense documentary underscore, instrumental, low drones, slow pulsing bass, subtle ticking, no vocals, around 20 seconds"}
    s, j = call("POST", "/v1s/task/music-generation", json=body)
    print("music", s, j)
    tid = j.get("task_id")
    if tid:
        r = wait(tid, every=8, limit=420)
        print("  ->", r.get("status"), "credit_cost", r.get("credit_cost"), r.get("error_message"))
        md = r.get("metadata") or {}
        (OUT / "music_task.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf8")
        url = md.get("audio_url") or r.get("output_uri")
        if not url:
            clips = (md.get("suno_result") or {}).get("clips") or []
            url = clips and (clips[0].get("audio_url") or clips[0].get("aud"))
        if url:
            download(url, OUT / "music_bed.mp3")


def cmd_sfx():
    OUT.mkdir(parents=True, exist_ok=True)
    s, j = call("POST", "/v1/task/sound-effect", json={"text": "whoosh transition", "duration_seconds": 1.5})
    print("sfx", s, j)
    tid = j.get("task_id")
    if tid:
        r = wait(tid)
        print("  ->", r.get("status"), "credit_cost", r.get("credit_cost"), r.get("error_message"))
        url = r.get("output_uri") or (r.get("metadata") or {}).get("audio_url")
        if url:
            download(url, OUT / "sfx_whoosh.mp3")


if __name__ == "__main__":
    a = sys.argv[1:] or ["voices"]
    if a[0] == "voices":
        cmd_voices()
    elif a[0] == "tts":
        cmd_tts(a[1:])
    elif a[0] == "music":
        cmd_music()
    elif a[0] == "sfx":
        cmd_sfx()
