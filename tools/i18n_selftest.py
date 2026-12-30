"""Interface languages self-test (app/i18n.py, app/static/i18n.js, app/static/i18n/*.json, the pages under app/static).

  .venv\\Scripts\\python.exe tools\\i18n_selftest.py              -> "ALL OK (N checks)" + the TODO report, or the first failed check
  ... tools\\i18n_selftest.py --strict                           TODOs fail too: English not wrapped (outside ALLOW), en.json keys
                                                                 no page uses, a built key with no en.json key, a stale ALLOW entry
  ... tools\\i18n_selftest.py --strict --complete                 and every language fully translated (phase 2)
  ... tools\\i18n_selftest.py --list index.html [scripts.html]   every English string still to wrap in those files (with its line)
  I18N_ALL=1 ... report every failed check instead of stopping at the first

Checks:
  FILES     the 7 dictionaries exist, are flat {"key": "text"} JSON objects, keys "<area>.<name>" (lower case), plural sets complete
            (a "<key>.one" needs "<key>.other"; never a plain key and plural forms of the same key); the language list of
            app/i18n.py = LANGS of i18n.js
  KEYS      every key the pages use - t("k") / th("k") / tn("k", n) / I18N.t("k") / data-i18n*="k" - is in en.json; a built key
            (t(`stage.${id}`)) needs at least one en.json key with its prefix
  HTML      a data-i18n element holds text only (no child elements); the English inside the tag / attribute = en.json's text;
            an <option> with data-i18n keeps an English value=; i18n.js is the first script in every page's <head>
  TRANSLATE every key of de / es / pt-BR / fr / nl / ar exists in en.json (or is a plural form of an en.json plural key); same
            {params} (a plural form may leave out {n}); same HTML tags; the names in KEEP_EN stay as they are; no empty text
  CORE      i18n.js in node: language tags, fallback to English, params, escaping, plurals in all 7 languages (the Python
            plural rules = Intl.PluralRules for 0-250 and more), number / date / time-ago helpers
  SCOPE     every script of every page parses, and no local variable hides t / th / tn / I18N where the code calls them
            (esbuild from node_modules; skipped without it)
  SERVER    app/i18n.py T() + GET / POST /api/settings (a temp settings file - the member's own choice is never touched),
            a refused language, a request from another web site, the dictionaries served without a stale cache
TODO report (not a failure unless --strict): English UI strings not wrapped yet per file (the ALLOW list = English on purpose:
console commands, codes, server values), en.json keys no page uses, untranslated keys per language (with --complete).
INFO (never a failure): untranslated keys before phase 2, physical CSS (left / right) - rtl.css + logical properties cover
what a right-to-left page needs; the pages were checked in Arabic by eye."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from app import i18n as I                                  # noqa: E402

STATIC = os.path.join(ROOT, "app", "static")
JS = os.path.join(STATIC, "i18n.js")
STRICT = "--strict" in sys.argv
COMPLETE = "--complete" in sys.argv                        # phase 2: untranslated keys are TODOs too
KEEP_GOING = os.environ.get("I18N_ALL") == "1"
N, FAILED, TODO, INFO = [0], [], [], []
PAGES = sorted(f for f in os.listdir(STATIC) if f.endswith(".html"))
SCRIPTS = sorted(f for f in os.listdir(STATIC) if f.endswith(".js") and f != "i18n.js")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
ATTRS = ("title", "placeholder", "aria-label", "alt", "label", "value")


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        raise SystemExit(f"FAILED: {what}")
    return True


def section(name):
    print(f"[{name}]")


def load(code):
    with open(I.path(code), encoding="utf-8") as f:
        return json.load(f)


def norm_ws(s):
    return " ".join((s or "").split())


def tags(s):
    return sorted(re.findall(r"</?([a-zA-Z][a-zA-Z0-9]*)", s or ""))


def params(s):
    return set(re.findall(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", s or ""))


def plural_base(key, d):
    """'x.count' when key is 'x.count.<form>' and the dict has 'x.count.other' (or the form is a plural form), else None"""
    head, _, form = key.rpartition(".")
    return head if form in I.PLURAL_FORMS and head else None


# ------------------------------------------------------------------ source scanning helpers
def strip_js_comments(src):
    """the code without // and /* */ comments (strings and template literals kept as they are)"""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i); i = n if j < 0 else j; continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2); i = n if j < 0 else j + 2; out.append(" "); continue
        if c in "'\"`":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                elif c != "`" and src[j] == "\n":
                    break
                j += 1
            out.append(src[i:j + 1]); i = j + 1; continue
        out.append(c); i += 1
    return "".join(out)


def js_literals(src, base=0):
    """(position, string literal body) for every '', "" and `` literal (comments skipped; ${...} scanned on its own)"""
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i); i = n if j < 0 else j; continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2); i = n if j < 0 else j + 2; continue
        if c in "'\"`":
            q, j, buf = c, i + 1, []
            while j < n:
                ch = src[j]
                if ch == "\\":
                    buf.append(src[j:j + 2]); j += 2; continue
                if q == "`" and ch == "$" and j + 1 < n and src[j + 1] == "{":
                    k, d = j + 2, 1
                    while k < n and d:
                        if src[k] == "{": d += 1
                        elif src[k] == "}": d -= 1
                        k += 1
                    yield from js_literals(src[j + 2:k - 1], base + j + 2)
                    buf.append(" ${} "); j = k; continue
                if ch == q or (ch == "\n" and q != "`"):
                    break
                buf.append(ch); j += 1
            yield base + i, "".join(buf)
            i = j + 1; continue
        i += 1


def scripts_of(fn):
    """(offset, code) of every inline <script> of a page, or the whole file for a .js"""
    src = open(os.path.join(STATIC, fn), encoding="utf-8").read()
    if fn.endswith(".js"):
        return src, [(0, src)]
    return src, [(m.start(1), m.group(1)) for m in re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", src, re.S)]


def line_of(src, pos):
    return src.count("\n", 0, pos) + 1


KEY_CALL = re.compile(r"(?<![\w$.])(?:(?:I18N|core|c2|window\.I18N)\.)?(t|th|tn)\(\s*([\"'`])((?:(?!\2)[^\\]|\\.)*?)\2")
ATTR_KEY = re.compile(r"\bdata-i18n(?:-(html|title|placeholder|aria-label|alt|label|value))?=\\?([\"'])([^\"'\\]*)\\?\2")   # also =\"k\" inside a JS string


def used_keys():
    """{key: [file:line]}, {dynamic prefix: [file:line]} used by the pages and their scripts"""
    keys, dyn = {}, {}
    for fn in PAGES + SCRIPTS + ["i18n.js"]:
        src, blocks = scripts_of(fn)
        for off, code in blocks:
            clean = strip_js_comments(code)
            for m in KEY_CALL.finditer(clean):
                k, where = m.group(3), f"{fn}:{line_of(src, off + m.start())}"
                if "${" in k:
                    dyn.setdefault(k.split("${")[0], []).append(where)
                elif re.fullmatch(r"[a-z0-9_]+(\.[a-z0-9_-]+)+", k):
                    keys.setdefault(k, []).append(where)
            for m in ATTR_KEY.finditer(clean):                     # data-i18n="..." written inside JS templates
                keys.setdefault(m.group(3), []).append(f"{fn}:{line_of(src, off + m.start())}")
        if fn.endswith(".html"):
            body = re.sub(r"<script(?![^>]*\bsrc=)[^>]*>.*?</script>", lambda m: " " * len(m.group(0)), src, flags=re.S)
            body = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), body, flags=re.S)
            for m in ATTR_KEY.finditer(body):
                keys.setdefault(m.group(3), []).append(f"{fn}:{line_of(src, m.start())}")
    return keys, dyn


# ------------------------------------------------------------------ the unwrapped-English inventory (also: tools/i18n_selftest.py --list)
CODEY = re.compile(r"^(#|\.|/|https?:|data:|[a-z]+/[a-z+.-]+$|yta_|ap_|[\w-]+\.(js|css|png|jpg|mp4|json|html|py|txt|zip)$)")
CSSY = re.compile(r"[{};]|^\s*[\w-]+\s*:\s*[^ ]+;?$|^[a-z-]+\([^)]*\)$")
WORD = re.compile(r"[A-Za-z][a-z]{2,}")
KEEP_RE = re.compile("|".join(re.escape(k) for k in sorted(I.KEEP_EN, key=len, reverse=True)))


KEYNAMES = {"Enter", "Escape", "Backspace", "PageUp", "PageDown", "ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown",
            "use strict"}                              # key names that are also UI words (Tab, Home, End, Delete) go in ALLOW
CODE2 = re.compile(r"\[[\w-]+\s*[~|^$*]?=[^\]]*\]"            # an attribute selector: input[name=mode][value="..."]
                   r"|^\((?:prefers|max|min|orientation|hover|pointer)[\w-]*\s*:"   # a media query
                   r"|^\d+(?:\.\d+)?(?:px|em|rem|vh|vw)\b"     # a CSS value: 1px solid ...
                   r"|^\w+=[^&]*&\w+="                        # a query string: kind=..&seconds=..
                   r"|^[\w-]+=\"")                            # an attribute fragment: poster="..."


def ui_text(s):
    s = re.sub(r"\$\{[^}]*\}", " ", s)
    s = re.sub(r"&[#\w]+;", " ", s).strip()
    if not s or CODEY.search(s) or CSSY.search(s) or s in KEYNAMES or CODE2.search(s):
        return False
    if s.startswith("<") and ">" not in s:                     # the start of an HTML tag built in pieces: '<button class="x'
        return False
    if not WORD.findall(s):
        return False
    rest = KEEP_RE.sub(" ", s)                                  # only feature names (+ badges / punctuation): they stay English
    if not re.search(r"[A-Za-z]{2,}", re.sub(r"\b(NEW|BETA|V\d[\d.]*|HOT)\b", " ", rest)):
        return False
    if " " not in s.strip():
        if re.search(r"[a-z][A-Z]", s):                        # camelCase = code (DOMContentLoaded, innerHTML)
            return False
        return bool(re.fullmatch(r"[A-Z][a-zA-Z'’]+[.!?…]*|[A-Z0-9]{2,}[ A-Z0-9.·]*", s.strip())) and s.strip() not in ("GET", "POST", "DELETE", "HEAD")
    if re.fullmatch(r"[\w\s,.-]+", s) and all(w.islower() and "_" in w for w in s.split()):
        return False
    return True


class Page(HTMLParser):
    """English in markup that is not inside a data-i18n / data-i18n-html element (and attributes without data-i18n-<attr>);
    also collects every data-i18n element for the HTML checks"""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.stack, self.marked = [], 0, [], []

    def _wrapped(self):
        return any(w for _, w, _ in self.stack)

    def handle_starttag(self, tag, attrs, closed=False):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
        for k in ATTRS:
            v = a.get(k)
            if v and ui_text(v) and f"data-i18n-{k}" not in a and not (k == "value" and tag != "input"):
                self.out.append((self.getpos()[0], "attr:" + k, v.strip()))
        mark = None
        if any(k == "data-i18n" or k.startswith("data-i18n-") for k in a):
            mark = {"tag": tag, "attrs": a, "line": self.getpos()[0], "text": [], "children": 0}
            self.marked.append(mark)
        for _, _, m in self.stack:
            if m is not None:
                m["children"] += 1
        if tag in VOID or closed:
            return
        self.stack.append((tag, "data-i18n" in a or "data-i18n-html" in a, mark))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs, closed=True)
        if tag in ("script", "style"):
            self.skip -= 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        for i in range(len(self.stack) - 1, -1, -1):           # tolerant of unclosed <p> / <li>
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, d):
        for _, _, m in self.stack:
            if m is not None:
                m["text"].append(d)
        if not self.skip and not self._wrapped() and ui_text(d):
            self.out.append((self.getpos()[0], "text", " ".join(d.split())))


def frags(lit):
    if re.search(r"<[a-z][^>]*>|</[a-z]+>", lit, re.I):
        p = Page(); p.feed(lit.replace("${}", "X")); return [(k, v) for _, k, v in p.out]
    return [("js", " ".join(lit.split()))] if ui_text(lit) else []


LOGGY = re.compile(r"(console\.\w+|throw new \w*Error|new Error)\(\s*$")

# English that stays English ON PURPOSE (the only strings --strict lets through): {file: {text: why}}. A text ending in "*" matches
# every string that starts with it. An entry that no longer matches anything fails --strict (keep this list honest).
_CMD = "a Claude console command the member copies (Claude's trigger phrase - Claude answers in the member's language)"
_RULE = "the rules text studio/density.py parses (\"max 1 animation every 8 s\"); the chip labels are translated"
ALLOW = {
    "autopilot.html": {
        "Channel": "<h2>Channel <span>Autopilot</span>: the feature name Channel Autopilot (KEEP_EN), split by its colour span",
        "too early": "the server's verdict code (compared, never shown; shown through autopilot.verdict.*)",
        "small err": "CSS class names",
    },
    "index.html": {
        **{c: _CMD for c in ("make my video", "reap my style", "reap my podcast", "reap my stream", "make my shorts",
                             "make my stickman", "make my 3D documentary", "edit my head cast", "save-style X", "reap my style X")},
        "All": "the catalog's every-niche value (compared; shown as idx.cat.all)",
        **{p: "element id suffixes of the home page's tabs (PAGES)" for p in ("Cat", "Trend", "Reap", "Shorts", "Stick", "Head", "Pod", "Vids", "Anim")},
        "footer.pxy details": "a CSS selector",
        "Files": "the browser's drag type for files (DataTransfer.types): a file dropped next to a drop zone never opens in the tab",
        "B-roll first: real footage of exactly what is said.*": _RULE,
        "The stream itself is the footage: no stock filler*": _RULE,
        **{c: _RULE for c in ("B-roll first, graphics only as accents", "Max 1 animation every 8 s", "No captions",
                              "Keep my face on screen most of the time", "Literal footage only, no stock filler",
                              "Slow, calm pacing", "Fast cuts")},
        **{h: "studio/styles.py TREND heat labels used as lookup keys (shown through idx.trend.heat_*)"
           for h in ("Hardest niche", "Hot", "Rising", "Steady")},
        "the a an same format style but in my own words*": "the stop-word list that guesses a style name from the member's English request",
        **{n: "the train card's niche value, saved with the request (request.json) like every request field - read by Claude"
           for n in ("Talking-head videos", "Stickman videos", "3D documentaries", "Podcast clips")},
    },
    "niche.html": {
        "process my niche requests": _CMD,
        "- the project folder is": _CMD,
        "(read its CLAUDE.md, then the ideation skill: .claude/skills/ideation/SKILL.md, section Niche Finder)": _CMD,
        "verdict v-": "a CSS class prefix",
        "Check -": "the prefix of the server's English check lines (matched, never shown)",
        "claude ideas": "the idea board's source code (app/niche_api.py SOURCES)",
        "finish my niche blueprint": _CMD,
        "(read its CLAUDE.md, then the ideation skill: .claude/skills/ideation/SKILL.md, section Niche blueprint)": _CMD,
        "script request": "the niche blueprint's pick record (studio/nichereverse.py pick: \"script request <id>\" - matched, never shown)",
        "format request": "the niche blueprint's pick record while a long-video blueprint's script format is made (studio/nichereverse.py "
                          "pick: \"format request <id>\" - matched, never shown)",
    },
    "gta6.html": {"process my script requests": _CMD, "make my video": _CMD, "process my GTA 6 idea requests": _CMD,
                  "reap my style": _CMD, "reap my stream": _CMD, "find my GTA shots": _CMD,
                  "Farm": "the second half of the feature name GTA 6 Farm (KEEP_EN), set apart for its script font"},
    "voices.html": {"msg err": "CSS class names", "Tab": "a key name (e.key)"},
    "myvoices.js": {
        "This is my own voice": "the consent sentence's fallback: the server's sentence is stored word for word with the voice",
        "Fish Audio (online, fast)": "the server's voice group code (matched; shown through myvoices.group.fish)",
        "Free neural voices": "the server's voice group code (matched; shown through myvoices.group.free)",
    },
    "navmore.js": {"Tab": "a key name (e.key)"},
    "animbuilder.js": {"make my video": _CMD},
    "livewatch.js": {"reap my stream": _CMD},                        # (V5.1: an ended watch's request - tell Claude reap my stream <slug>)
    "editor.js": {"B-roll first: real footage of exactly what is said.*": _RULE + " (HOME's old pre-filled default: compared, never shown)",
                  "reap the style of this channel*": _CMD},
}
ALLOW_HIT = set()


def allowed(fn, text):
    for a, why in ALLOW.get(fn, {}).items():
        if text == a or (a.endswith("*") and text.startswith(a[:-1])):
            ALLOW_HIT.add((fn, a))
            return True
    return False


def unwrapped(fn, all_=False):
    """[(line, kind, text)] - English UI strings of one file that do not go through t() / data-i18n yet (not the ALLOW list)"""
    src, blocks = scripts_of(fn)
    found = []
    if fn.endswith(".html"):
        p = Page(); p.feed(src)
        found += [(ln, "html:" + k, v) for ln, k, v in p.out]
    for off, code in blocks:
        for pos, lit in js_literals(code):
            before = code[max(0, pos - 40):pos]
            if LOGGY.search(before):
                continue
            found += [(line_of(src, off + pos), "js:" + k, v) for k, v in frags(lit)]
    return found if all_ else [f for f in found if not allowed(fn, f[2])]


PHYS = re.compile(r"(?<![\w-])(margin-left|margin-right|padding-left|padding-right|border-left|border-right|left|right|float)\s*:"
                  r"|text-align\s*:\s*(left|right)|\.style\.(left|right)\b")


# ================================================================== checks
def check_files():
    section("FILES")
    ok(os.path.isfile(JS), "app/static/i18n.js exists")
    ok(os.path.isfile(os.path.join(STATIC, "rtl.css")), "app/static/rtl.css exists")
    dicts = {}
    for code in I.CODES:
        p = I.path(code)
        ok(os.path.isfile(p), f"{os.path.relpath(p, ROOT)} exists")
        try:
            d = load(code)
        except ValueError as e:
            ok(False, f"{code}.json is valid JSON ({e})"); continue
        ok(isinstance(d, dict), f"{code}.json is a JSON object")
        bad = [k for k, v in d.items() if not isinstance(v, str)]
        ok(not bad, f"{code}.json: every value is a string" + (f" (not: {bad[:5]})" if bad else ""))
        badk = [k for k in d if not I.KEY_RE.match(k)]
        ok(not badk, f"{code}.json: keys look like area.name (lower case)" + (f" - wrong: {badk[:5]}" if badk else ""))
        dicts[code] = d
    en = dicts.get("en", {})
    ok(len(en) > 0, "en.json is not empty")
    bases = {plural_base(k, en) for k in en} - {None}
    for b in sorted(bases):
        ok(f"{b}.other" in en, f"en.json: plural key {b} has {b}.other")
        ok(b not in en, f"en.json: {b} is either a plain key or a plural key, not both")
    # the language list is the same on both sides
    js_langs = node(f"const m=require({json.dumps(JS)});console.log(JSON.stringify(m.LANGS))")
    if js_langs is not None:
        ok(json.loads(js_langs) == [{"code": c, "name": n, "dir": d} for c, n, d in I.LANGS],
           "the language list of app/i18n.py = LANGS in i18n.js")
    return dicts


def check_keys(en):
    section("KEYS")
    keys, dyn = used_keys()
    for k, where in sorted(keys.items()):
        ok(k in en or f"{k}.other" in en, f"key {k} ({where[0]}) is in en.json")
    for pre, where in sorted(dyn.items()):
        if not any(k.startswith(pre) for k in en):
            TODO.append(f"built key {pre}${{...}} ({where[0]}): no en.json key starts with {pre!r} yet")
    unused = [k for k in en if k not in keys and plural_base(k, en) not in keys and not any(k.startswith(p) for p in dyn)]
    if unused:
        TODO.append(f"{len(unused)} en.json keys no page uses yet: {', '.join(unused[:8])}{' ...' if len(unused) > 8 else ''}")
    print(f"  {len(keys)} keys used ({len(dyn)} built from a prefix), en.json has {len(en)}")


def check_html(en):
    section("HTML")
    for fn in PAGES:
        src = open(os.path.join(STATIC, fn), encoding="utf-8").read()
        head = src[:src.find("</head>")] if "</head>" in src else ""
        scripts = re.findall(r"<script[^>]*>", head)
        ok(bool(scripts) and 'src="/static/i18n.js"' in scripts[0], f"{fn}: i18n.js is the first script in <head>")
        p = Page(); p.feed(src)
        for m in p.marked:
            a, where = m["attrs"], f"{fn}:{m['line']}"
            pr = a.get("data-i18n-params")
            if "data-i18n" in a:
                ok(m["children"] == 0, f"{where}: data-i18n=\"{a['data-i18n']}\" holds text only (put the badge / icon outside it)")
                k = a["data-i18n"]
                if k in en and not pr:
                    ok(norm_ws("".join(m["text"])) == norm_ws(en[k]),
                       f"{where}: the English in the tag = en.json[{k}] ({norm_ws(''.join(m['text']))[:60]!r} vs {en[k][:60]!r})")
                if m["tag"] == "option":
                    ok("value" in a, f"{where}: <option data-i18n> keeps an English value=")
            if "data-i18n-html" in a:
                k = a["data-i18n-html"]
                if k in en and not pr:
                    ok(norm_ws("".join(m["text"])) == norm_ws(re.sub(r"<[^>]+>", "", en[k])),
                       f"{where}: the English in the tag = en.json[{k}] (text without tags)")
            for at in ATTRS:
                k = a.get(f"data-i18n-{at}")
                if k and k in en and not pr:
                    ok(norm_ws(a.get(at, "")) == norm_ws(en[k]), f"{where}: {at}= = en.json[{k}]")


def check_translations(dicts):
    section("TRANSLATE")
    en = dicts["en"]
    keep = [k for k in I.KEEP_EN]
    for code in I.CODES[1:]:
        d = dicts.get(code, {})
        for k, v in d.items():
            base = plural_base(k, d)
            if base and f"{base}.other" in en:
                src = en[f"{base}.other"]
                ok(params(v) <= params(src) | {"n"}, f"{code}.json[{k}]: only the params of en.json[{base}.other]")
            else:
                ok(k in en, f"{code}.json[{k}] is a key of en.json")
                if k not in en:
                    continue
                src = en[k]
                ok(params(v) == params(src), f"{code}.json[{k}]: the same {{params}} as English {sorted(params(src))}")
            ok(v.strip() != "", f"{code}.json[{k}] is not empty")
            ok(tags(v) == tags(src), f"{code}.json[{k}]: the same HTML tags as English")
            for name in keep:
                if re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", src):
                    ok(name in v, f"{code}.json[{k}]: keeps the name {name!r} in English")
        base_keys = [k for k in en if not plural_base(k, en)] + sorted({plural_base(k, en) for k in en} - {None})
        have = sum(1 for k in base_keys if k in d or f"{k}.other" in d)
        pct = 100 * have // max(1, len(base_keys))
        print(f"  {code:6} {have}/{len(base_keys)} texts translated ({pct} %)")
        if have < len(base_keys):
            (TODO if COMPLETE else INFO).append(f"{code}: {len(base_keys) - have} of {len(base_keys)} texts not translated yet")
    ar = dicts.get("ar", {})
    for b in sorted({plural_base(k, en) for k in en} - {None}):
        if any(k.startswith(b + ".") for k in ar):
            for form in ("zero", "one", "two", "few", "many", "other"):
                ok(f"{b}.{form}" in ar, f"ar.json: plural {b} has the form {form} (Arabic uses all six)")


def node(code, timeout=60):
    exe = shutil.which("node")
    if not exe:
        return None
    r = subprocess.run([exe, "-e", code], capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    if r.returncode != 0:
        ok(False, f"node ran ({r.stderr.strip()[-600:]})")
    return r.stdout.strip()


CORE_TEST = r"""
const m = require(JSPATH), out = [];
const eq = (a, b, what) => out.push([JSON.stringify(a) === JSON.stringify(b), what + " -> " + JSON.stringify(a) + (JSON.stringify(a) === JSON.stringify(b) ? "" : " (want " + JSON.stringify(b) + ")")]);
eq(["de-AT","pt","pt-PT","pt_br","PT-BR","ar-EG","en-US","ja","",null].map(m.norm), ["de","pt-BR","pt-BR","pt-BR","pt-BR","ar","en",null,null,null], "norm");
const en = {"a.hi": "Hello {name}", "a.tag": "Say <b>{w}</b>", "a.n.one": "{n} video", "a.n.other": "{n} videos", "a.only": "English only",
            "fmt.just_now": "just now", "a.year": "In {y}"};
const de = {"a.hi": "Hallo {name}", "a.n.one": "{n} Video", "a.n.other": "{n} Videos"};
const ar = {"a.n.zero": "لا فيديو", "a.n.one": "فيديو واحد", "a.n.two": "فيديوان", "a.n.few": "{n} فيديوهات", "a.n.many": "{n} فيديو", "a.n.other": "{n} فيديو"};
const NOW = Date.UTC(2026, 9, 26, 12, 0, 0);
const E = m.create("en", en, null, () => NOW), D = m.create("de", en, de, () => NOW), A = m.create("ar", en, ar, () => NOW),
      F = m.create("fr", en, {}, () => NOW), X = m.create("xx", en, de);
eq(X.lang, "en", "an unknown language is English");
eq(D.t("a.hi", {name: "Ana"}), "Hallo Ana", "de text + param");
eq(D.t("a.only"), "English only", "missing in de -> English");
eq(D.t("a.nope"), "a.nope", "missing everywhere -> the key");
eq(E.t("a.hi"), "Hello {name}", "a param not given stays visible");
eq(E.th("a.tag", {w: "<i>x</i>"}), "Say <b>&lt;i&gt;x&lt;/i&gt;</b>", "th escapes params, keeps the key's markup");
eq(E.th("a.tag", {w: E.raw("<i>x</i>")}), "Say <b><i>x</i></b>", "raw() param");
eq(E.t("a.tag", {w: "<i>"}), "Say <b><i></b>", "t() never escapes (text only)");
eq([0, 1, 2, 5].map(n => E.tn("a.n", n)), ["0 videos", "1 video", "2 videos", "5 videos"], "en plurals");
eq([1, 3].map(n => D.t("a.n", {n})), ["1 Video", "3 Videos"], "de plurals via t(k, {n})");
eq([0, 1, 2, 3, 11, 100, 102].map(n => A.tn("a.n", n)), ["لا فيديو", "فيديو واحد", "فيديوان", "3 فيديوهات", "11 فيديو", "100 فيديو", "102 فيديو"], "ar: six plural forms");
eq([0, 1, 2].map(n => F.tn("a.n", n)), ["0 videos", "1 video", "2 videos"], "fr without translations: English forms by the English rule");
eq(D.t("a.hi", {name: 12345.5}), "Hallo 12.345,5", "numbers in params: German separators");
eq(E.t("a.year", {y: 2026}), "In 2026", "a 4-digit number (a year) has no group separator");
eq(D.has("a.n") && D.has("a.only") && !D.has("zz.q"), true, "has()");
eq([E.compact(999), E.compact(12345), E.compact(1234567), E.compact(null)], ["999", "12K", "1.2M", "–"], "compact en");
eq(D.compact(1234567).replace(/\s/g, " "), "1,2 Mio.", "compact de");
eq(E.num(1234.5), "1,234.5", "num en");
eq(D.num(1234.5), "1.234,5", "num de");
eq(F.num(1234.5).replace(/\s/g, " "), "1 234,5", "num fr");
eq(A.num(1234.5), "1,234.5", "num ar: Western digits");
eq(E.pct(0.123), "12%", "pct");
eq(E.money(1234), "$1,234", "money");
eq(E.money(12345), "$12.3K", "money compact");
eq(E.bytes(2.5e9), "2.5 GB", "bytes");
eq(E.bytes(734e6), "734 MB", "bytes MB");
eq(F.bytes(2.5e9).replace(/\s/g, " "), "2,5 Go", "bytes fr");
eq(E.unit(5, "minute"), "5 min", "unit");
eq([E.clock(83), E.clock(3725), E.clock(null)], ["1:23", "1:02:05", ""], "clock");
eq(E.ago(NOW / 1000 - 20), "just now", "ago: just now");
eq(E.ago(NOW / 1000 - 7200), "2 hours ago", "ago: hours (epoch seconds)");
eq(E.ago(NOW - 5 * 86400e3), "5 days ago", "ago: days (ms)");
eq(D.ago(new Date(NOW - 7200e3)), "vor 2 Stunden", "ago de (Date)");
eq(E.ago(0, "never"), "never", "ago: empty");
eq(E.date(Date.UTC(2026, 9, 26, 12) / 1000), "Oct 26, 2026", "date en");
eq(D.date(Date.UTC(2026, 9, 26, 12) / 1000), "26. Okt. 2026", "date de");
eq(E.list(["a", "b", "c"]), "a, b, and c", "list en");
eq(D.langName("fr"), "Französisch", "langName de");
eq([E.dir, A.dir, A.locale], ["ltr", "rtl", "ar-u-nu-latn"], "dir / locale");
const PL = {};
for (const l of m.LANGS) { const pr = new Intl.PluralRules(l.code === "ar" ? "ar-u-nu-latn" : l.code); PL[l.code] = NS.map(n => pr.select(n)); }
console.log(JSON.stringify({checks: out, plural: PL}));
"""


def check_core():
    section("CORE")
    ns = list(range(0, 251)) + [1000, 1001, 1000000, 2000000, 1.5, 0.5, 2.5]
    js = CORE_TEST.replace("JSPATH", json.dumps(JS)).replace("NS.map", json.dumps(ns) + ".map")
    res = node(js)
    if res is None:
        print("  skip: node is not installed (the page side is checked in a browser instead)")
        return
    r = json.loads(res)
    for good, what in r["checks"]:
        ok(good, "i18n.js " + what)
    for code, cats in r["plural"].items():
        py = [I.plural_cat(code, n) for n in ns]
        diff = [(n, a, b) for n, a, b in zip(ns, cats, py) if a != b]
        ok(not diff, f"plural rules {code}: Python = Intl.PluralRules" + (f" (differ: {diff[:4]})" if diff else ""))
    print(f"  {len(r['checks'])} i18n.js checks, plural rules of {len(r['plural'])} languages on {len(ns)} numbers")


SCOPE_JS = r"""
const esbuild = require(ESBUILD), fs = require("fs"), out = [];
for (const [fn, line, code] of JSON.parse(fs.readFileSync(BLOCKS, "utf8"))) {
  let js;      // "t;th;tn;" = the globals are used here, so esbuild renames a local of the same name (t -> t2); define swaps the global ones
  try { js = esbuild.transformSync("t;th;tn;I18N;\n" + code, {loader: "js", define: {t: "G_t", th: "G_th", tn: "G_tn", I18N: "G_I18N"}}).code; }
  catch (e) { out.push([fn, line, "syntax: " + e.message.split("\n")[0].slice(0, 300)]); continue; }
  for (const m of js.matchAll(/(?<![\w$.])(t\d+\(|th\d+\(|tn\d+\(|I18N\d+\.)/g))
    out.push([fn, line, `a local ${m[1].replace(/\d+\W$/, "")} hides the global helper: ...${js.slice(Math.max(0, m.index - 70), m.index + 50).replace(/\s+/g, " ")}`]);
}
console.log(JSON.stringify(out));
"""


def check_scope():
    """every script of every page parses, and no local variable hides t() / th() / tn() / I18N where the code calls them
    (const th = '<video ...>' then th("key") = a TypeError on the member's page). Needs node + esbuild (node_modules, as for Remotion)."""
    section("SCOPE")
    esb = os.path.join(ROOT, "node_modules", "esbuild")
    if not shutil.which("node") or not os.path.isdir(esb):
        print("  skip: node / node_modules/esbuild not found (npm install)")
        return
    blocks = []
    for fn in PAGES + SCRIPTS:                             # (i18n.js itself defines t / th / tn: its own locals)
        src, bl = scripts_of(fn)
        blocks += [(fn, line_of(src, off), code) for off, code in bl if code.strip()]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(blocks, fh)
    try:
        res = node(SCOPE_JS.replace("ESBUILD", json.dumps(esb)).replace("BLOCKS", json.dumps(fh.name)), timeout=120)
    finally:
        os.remove(fh.name)
    if res is None:
        return
    bad = json.loads(res)
    for fn in PAGES + SCRIPTS:
        mine = [f"{f}:{ln} {why}" for f, ln, why in bad if f == fn]
        ok(not mine, f"{fn}: its scripts parse and no local name hides t / th / tn / I18N" + (f" - {mine[:3]}" if mine else ""))
    print(f"  {len(blocks)} scripts in {len(PAGES + SCRIPTS)} files: they parse, no local name hides t / th / tn / I18N")


def check_server(en):
    section("SERVER")
    ok(I.norm("pt") == "pt-BR" and I.norm("de-CH") == "de" and I.norm("xx") is None and I.norm("AR") == "ar", "app/i18n.py norm()")
    k = next(iter(en))
    ok(I.T(k, "de") == en[k] or k in load("de"), "T(): a key missing in German falls back to English")
    ok(I.T("zz.nope", "fr") == "zz.nope", "T(): an unknown key comes back as the key")
    ok(I.T("lang.suggest", "en", name="Deutsch") == en["lang.suggest"].replace("{name}", "Deutsch"), "T(): params")
    tmp = tempfile.mkdtemp(prefix="i18n_selftest_")
    real = I.SETTINGS
    I.SETTINGS = os.path.join(tmp, "studio_settings.json")
    try:
        from app import server                                 # noqa: E402
        c = server.app.test_client()
        r = c.get("/api/settings")
        ok(r.status_code == 200 and r.get_json()["lang"] is None and len(r.get_json()["langs"]) == 7, "GET /api/settings (nothing chosen yet)")
        r = c.post("/api/settings", json={"lang": "pt-br"})
        ok(r.status_code == 200 and r.get_json()["lang"] == "pt-BR", "POST lang pt-br -> pt-BR")
        ok(json.load(open(I.SETTINGS, encoding="utf-8"))["lang"] == "pt-BR" and I.lang() == "pt-BR", "saved in studio_settings.json")
        r = c.post("/api/settings", json={"lang": "ja"})
        ok(r.status_code == 400 and "Unknown language" in r.get_json()["error"], "an unsupported language is refused")
        r = c.post("/api/settings", json={"lang": "pt"})
        ok(r.status_code == 400, "only exact codes are stored (pt is not pt-BR)")
        r = c.post("/api/settings", json={"lang_suggested": True})
        ok(r.status_code == 200 and r.get_json()["lang_suggested"] and r.get_json()["lang"] == "pt-BR", "lang_suggested keeps the language")
        r = c.post("/api/settings", json={})
        ok(r.status_code == 400, "an empty change is refused")
        r = c.post("/api/settings", json={"lang": "de"}, headers={"Origin": "https://evil.example"})
        ok(r.status_code == 403 and I.lang() == "pt-BR", "a POST from another web site is refused")
        r = c.post("/api/settings", json={"lang": None})
        ok(r.status_code == 200 and r.get_json()["lang"] is None and I.lang() == "en", "lang null = back to English (the default)")
        ok(I.T("lang.title") == en["lang.title"], "T() without a language uses the setting")
        for p in ("/static/i18n/en.json", "/static/i18n/ar.json", "/static/i18n.js", "/static/rtl.css"):
            r = c.get(p)
            ok(r.status_code == 200 and "no-cache" in r.headers.get("Cache-Control", ""), f"GET {p}: served, never from a stale cache")
            r.close()
    finally:
        I.SETTINGS = real
        shutil.rmtree(tmp, ignore_errors=True)


def todo_report():
    section("TODO")
    total = 0
    for fn in PAGES + SCRIPTS:
        u = unwrapped(fn)
        total += len(u)
        if u:
            TODO.append(f"{fn}: {len(u)} English strings not wrapped yet (--list {fn})")
    phys = {}
    for fn in PAGES + SCRIPTS:
        src = open(os.path.join(STATIC, fn), encoding="utf-8").read()
        n = len(PHYS.findall(src))
        if n:
            phys[fn] = n
    if phys:
        INFO.append(f"physical CSS left / right (what is left is on purpose: left:50% + translate centring, boxes placed by JS, "
                    f"pixel decorations - new CSS uses logical properties): " +
                    ", ".join(f"{f} {n}" for f, n in sorted(phys.items(), key=lambda x: -x[1])))
    stale = [f"{fn}: {a!r}" for fn, d in ALLOW.items() for a in d if (fn, a) not in ALLOW_HIT]
    if stale:
        TODO.append(f"ALLOW entries that match nothing any more (remove them): {', '.join(stale)}")
    return total


def list_files(files):
    for fn in files:
        fn = os.path.basename(fn)
        u = unwrapped(fn, all_=True)
        todo = [x for x in u if not allowed(fn, x[2])]
        print(f"== {fn}: {len(todo)}" + (f" (+ {len(u) - len(todo)} English on purpose: ALLOW, --allowed shows them)" if len(u) > len(todo) else ""))
        for x in u:
            if x in todo or "--allowed" in sys.argv:
                print(f"  {x[0]:5} {x[1]:16} {'' if x in todo else 'ALLOW '}{x[2][:110]}")


if __name__ == "__main__":
    if "--list" in sys.argv:
        list_files([a for a in sys.argv[sys.argv.index("--list") + 1:] if not a.startswith("--")] or PAGES + SCRIPTS)
        sys.exit(0)
    d = check_files()
    check_keys(d["en"])
    check_html(d["en"])
    check_translations(d)
    check_core()
    check_scope()
    check_server(d["en"])
    ok("data-i18n" in open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read(), "CLAUDE.md has the interface-language rule")
    n_unwrapped = todo_report()
    for t in TODO:
        print(f"  TODO {t}")
    for t in INFO:
        print(f"  INFO {t}")
    if FAILED:
        raise SystemExit(f"FAILED: {len(FAILED)} of {N[0]} checks")
    if STRICT and TODO:
        raise SystemExit(f"FAILED (--strict): {len(TODO)} TODO lines, {n_unwrapped} English strings not wrapped")
    print(f"ALL OK ({N[0]} checks)" + (" --strict" if STRICT else "") +
          (f" - TODO: {n_unwrapped} English strings to wrap, {len(TODO)} TODO lines" if TODO else ""))
