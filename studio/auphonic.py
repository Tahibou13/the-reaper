"""Optional narration clean-up by Auphonic (paid by the hour of audio): adaptive leveler, auto-EQ,
noise and hum reduction (auto), loudness to the niche target. studio/nichesound.py's tone match runs
after it. Any failure, no key or too few credits -> None: the caller keeps the local chain.
A result is cached by the hash of the input, so a re-mix never pays twice.
Above 10 min the cost is printed and AUPHONIC_CONFIRM=1 is required.

    clean(in_wav, work_dir, lufs=-16.0) -> path of the processed wav, or None
    REAPER_AUPHONIC=0 turns it off.
"""
import hashlib, json, os, re, subprocess, time, urllib.error, urllib.request, uuid as _uuid

API = "https://auphonic.com/api"
LONG_S = 600


def _key():
    if os.environ.get("AUPHONIC_API_KEY"):
        return os.environ["AUPHONIC_API_KEY"]
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for f in (os.path.join(here, ".env"), os.path.join(os.path.dirname(here), "KadraStudio", ".env.local")):
        if os.path.exists(f):
            m = re.search(r'^\s*AUPHONIC_API_KEY\s*=\s*"?([^"\r\n]+)"?', open(f, encoding="utf-8", errors="ignore").read(), re.M)
            if m:
                return m.group(1).strip()
    return None


def _req(url, key, data=None, headers=None, method=None):
    h = {"Authorization": f"bearer {key}", **(headers or {})}
    r = urllib.request.Request(url, data=data, headers=h, method=method or ("POST" if data is not None else "GET"))
    try:
        with urllib.request.urlopen(r, timeout=300) as resp:
            return resp.read()
    except urllib.error.HTTPError as e:                            # say which step and what Auphonic answered (never the key)
        try:
            j = json.loads(e.read())
            why = j.get("error_message") or json.dumps(j.get("form_errors") or {})[:200]
        except Exception:
            why = ""
        raise RuntimeError(f"{url.rsplit('/', 1)[-1]} {e.code} {why}") from None


def _dur(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout
    try:
        return float(out.strip())
    except ValueError:
        return 0.0


def clean(in_wav, work_dir, lufs=-16.0, log=print):
    if os.environ.get("REAPER_AUPHONIC") == "0":
        return None
    key = _key()
    if not key:
        log("[auphonic] no AUPHONIC_API_KEY: local chain only")
        return None
    d = os.path.join(work_dir, "auphonic"); os.makedirs(d, exist_ok=True)
    h = hashlib.sha1(open(in_wav, "rb").read() + f"{lufs}|lev60-soft".encode()).hexdigest()[:12]
    out = os.path.join(d, f"{h}.wav")
    if os.path.exists(out):
        log("[auphonic] already processed (cache)")
        return out
    try:
        dur = _dur(in_wav); hours = dur / 3600
        credits = float(json.loads(_req(f"{API}/user.json", key)).get("data", {}).get("credits") or 0)
        log(f"[auphonic] {dur / 60:.1f} min = {hours:.3f} h of credit, {credits:.2f} h left")
        if credits < hours * 1.1:
            log("[auphonic] not enough credits: local chain only"); return None
        _env = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")   # the owner's standing yes (2026-12-16)
        _ok = os.environ.get("AUPHONIC_CONFIRM") == "1" or (os.path.exists(_env) and re.search(
            r"^\s*AUPHONIC_CONFIRM\s*=\s*1\s*$", open(_env, encoding="utf-8", errors="ignore").read(), re.M))
        if dur > LONG_S and not _ok:
            log(f"[auphonic] long file: run again with AUPHONIC_CONFIRM=1 to spend {hours:.2f} h; local chain only this time"); return None
        body = {"metadata": {"title": f"reaper {os.path.basename(in_wav)} {h}"},
                "algorithms": {"leveler": True, "levelerstrength": 60, "compressor": "soft", "normloudness": True, "loudnesstarget": int(round(lufs)), "maxpeak": -1.5,
                               "filtering": True, "filtermethod": "autoeq", "denoise": True, "denoisemethod": "dynamic", "denoiseamount": 0,
                               "dehum": 0, "dehumamount": 0, "deverbamount": -1},
                "output_files": [{"format": "wav"}]}
        uid = json.loads(_req(f"{API}/productions.json", key, json.dumps(body).encode(), {"Content-Type": "application/json"}))["data"]["uuid"]
        b = _uuid.uuid4().hex
        data = (f"--{b}\r\nContent-Disposition: form-data; name=\"input_file\"; filename=\"{os.path.basename(in_wav)}\"\r\n"
                f"Content-Type: application/octet-stream\r\n\r\n").encode() + open(in_wav, "rb").read() + f"\r\n--{b}--\r\n".encode()
        _req(f"{API}/production/{uid}/upload.json", key, data, {"Content-Type": f"multipart/form-data; boundary={b}"})
        _req(f"{API}/production/{uid}/start.json", key, b"", method="POST")
        deadline = time.time() + max(600, dur * 2)
        while True:
            time.sleep(5)
            p = json.loads(_req(f"{API}/production/{uid}.json", key)).get("data", {})
            if p.get("status") == 2:
                raise RuntimeError(p.get("error_message") or "Auphonic error")
            if p.get("status") == 3:
                url = (p.get("output_files") or [{}])[0].get("download_url")
                if not url:
                    raise RuntimeError("no output file")
                # the download redirects to storage that refuses a second auth: send the token in the
                # query, no header; write to a temp file so a failure never leaves a bad cache entry
                sep = "&" if "?" in url else "?"
                with urllib.request.urlopen(f"{url}{sep}bearer_token={key}", timeout=600) as resp:
                    open(out + ".part", "wb").write(resp.read())
                os.replace(out + ".part", out)
                log(f"[auphonic] voice processed ({uid})")
                return out
            if time.time() > deadline:
                raise RuntimeError("too long")
    except Exception as e:                                         # the key never goes into the message
        log(f"[auphonic] failed ({type(e).__name__}: {str(e)[:120]}): local chain only")
        return None
