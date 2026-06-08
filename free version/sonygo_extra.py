"""SonyGo extra modules — tools 126-200."""
import os
import re
import json
import math
import random
import string
import hashlib
import platform
import urllib.parse
from datetime import datetime, date

_h = {}

def register(helpers):
    global _h
    _h = helpers

def _ask(*a, **k):
    return _h["ask"](*a, **k)

def _notify(*a, **k):
    return _h["notify"](*a, **k)

def _card(*a, **k):
    return _h["result_card"](*a, **k)

def _header(tab, title, icon):
    return _h["feature_header"](tab, title, icon)

def _back():
    return _h["back_option"]()

def _safe_int(v, d=1):
    return _h["safe_int"](v, d)

def _panel(idx, items):
    return _h["feature_panel"](idx, items)

def _run_tab(opt, titles, tab_name, handlers):
    if opt in titles:
        _header(tab_name, titles[opt][0], titles[opt][1])
    while True:
        fn = handlers.get(opt)
        if fn:
            try:
                fn()
            except Exception as e:
                print(_notify("err", str(e)))
        if _back():
            break

# ── DEV 126-140 ───────────────────────────────────────────────
DEV_ITEMS = [
    ("126", "🐍", "Python Info", "Version, paths, platform details"),
    ("127", "🔑", "API Key Generator", "Secure random API keys"),
    ("128", "🌐", "User-Agent Generator", "Random browser user agents"),
    ("129", "🎨", "Color Converter", "HEX ↔ RGB ↔ HSL"),
    ("130", "📋", "Lorem Generator", "Placeholder text blocks"),
    ("131", "🕐", "Cron Explainer", "Describe cron expressions"),
    ("132", "📁", "Gitignore Builder", "Generate .gitignore templates"),
    ("133", "🔢", "ASCII Table", "Print ASCII character table"),
    ("134", "📦", "JSON Minify", "Compress JSON strings"),
    ("135", "🧩", "JSON Pretty Print", "Format JSON with indent"),
    ("136", "🔗", "Query String Builder", "Build URL query params"),
    ("137", "📝", "Markdown Table", "Generate markdown tables"),
    ("138", "⚙️", "Env Inspector", "Show environment variables"),
    ("139", "🧪", "Diff Checker", "Compare two text blocks"),
    ("140", "📐", "Slug Generator", "URL-safe slugs from text"),
]

DEV_TITLES = {n: (name, icon) for n, icon, name, _ in DEV_ITEMS}

def dev_features():
    return _panel(13, DEV_ITEMS)

def _d126():
    _card("Python Environment", [
        ("Version", platform.python_version()),
        ("Implementation", platform.python_implementation()),
        ("OS", f"{platform.system()} {platform.release()}"),
        ("Arch", platform.machine()),
        ("Executable", __import__("sys").executable),
    ])

def _d127():
    n = _safe_int(_ask("Count") or "3", 3)
    keys = ["".join(random.SystemRandom().choices(string.ascii_letters + string.digits, k=32)) for _ in range(n)]
    _card("API Keys", [(str(i+1), k) for i, k in enumerate(keys)])

def _d128():
    agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "SonyGo/11.0 Security-Research",
    ]
    _card("User Agents", [(str(i+1), a[:70]) for i, a in enumerate(agents)])

def _d129():
    hx = _ask("HEX color (#RRGGBB)", "🎨").lstrip("#")
    try:
        r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
        r2, g2, b2 = r/255, g/255, b/255
        mx, mn = max(r2, g2, b2), min(r2, g2, b2)
        l = (mx + mn) / 2
        if mx == mn:
            h = s = 0
        else:
            d = mx - mn
            s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
            if mx == r2: h = (g2 - b2) / d + (6 if g2 < b2 else 0)
            elif mx == g2: h = (b2 - r2) / d + 2
            else: h = (r2 - g2) / d + 4
            h /= 6
        _card("Color", [("RGB", f"{r},{g},{b}"), ("HSL", f"{int(h*360)}° {int(s*100)}% {int(l*100)}%")])
    except Exception:
        print(_notify("err", "Invalid hex color"))

def _d130():
    words = "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor".split()
    n = _safe_int(_ask("Paragraphs") or "3", 3)
    paras = []
    for _ in range(n):
        count = random.randint(40, 80)
        paras.append(" ".join(random.choice(words) for _ in range(count)).capitalize() + ".")
    _card("Lorem Ipsum", [(str(i+1), p[:90]) for i, p in enumerate(paras)])

def _d131():
    cron = _ask("Cron expression", "🕐")
    parts = cron.split()
    labels = ["Minute", "Hour", "Day(month)", "Month", "Day(week)"]
    rows = [(labels[i], parts[i]) for i in range(min(len(parts), 5))]
    _card("Cron Breakdown", rows + [("Tip", "Use crontab.guru for full validation")])

def _d132():
    t = _ask("Template: python/node/web/os", "📁") or "python"
    templates = {
        "python": "__pycache__/\n*.pyc\n.env\nvenv/\n.idea/\n",
        "node": "node_modules/\n.env\n.dist/\n",
        "web": ".DS_Store\nnode_modules/\ndist/\n",
        "os": ".DS_Store\nThumbs.db\n",
    }
    content = templates.get(t.lower(), templates["python"])
    path = ".gitignore"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(_notify("ok", f"Wrote {path}"))
    _card("Gitignore", [("Template", t), ("Preview", content.replace("\n", " / ")[:80])])

def _d133():
  start = _safe_int(_ask("Start") or "32", 32)
  end = _safe_int(_ask("End") or "126", 126)
  rows = [(chr(i), str(i), hex(i)) for i in range(start, min(end + 1, 256))]
  _card("ASCII Table", rows[:20])
  if len(rows) > 20:
      print(_notify("info", f"Showing 20 of {len(rows)} chars"))

def _d134():
    raw = _ask("JSON", "📦")
    try:
        compact = json.dumps(json.loads(raw), separators=(",", ":"))
        _card("Minified", [("Output", compact[:500])])
    except json.JSONDecodeError as e:
        print(_notify("err", str(e)))

def _d135():
    raw = _ask("JSON or file path", "🧩")
    if os.path.isfile(raw):
        with open(raw, encoding="utf-8") as f:
            raw = f.read()
    try:
        pretty = json.dumps(json.loads(raw), indent=2)
        print(_h["style"](pretty[:1200], "WHITE"))
    except json.JSONDecodeError as e:
        print(_notify("err", str(e)))

def _d136():
    params = {}
    while True:
        k = _ask("Param (blank=done)", "🔗")
        if not k:
            break
        params[k] = _ask("Value")
    qs = urllib.parse.urlencode(params)
    _card("Query String", [("Output", qs)])

def _d137():
    cols = _safe_int(_ask("Columns") or "3", 3)
    rows = _safe_int(_ask("Rows") or "4", 4)
    header = "| " + " | ".join(f"Col{i+1}" for i in range(cols)) + " |"
    sep = "|" + "|".join("---" for _ in range(cols)) + "|"
    body = "\n".join("| " + " | ".join(f"R{r}C{c}" for c in range(1, cols+1)) + " |" for r in range(1, rows+1))
    print(_h["style"](header + "\n" + sep + "\n" + body, "CYAN"))

def _d138():
    keys = sorted(os.environ.keys())[:25]
    _card("Environment", [(k, os.environ[k][:50]) for k in keys])

def _d139():
    a = _ask("Text A (or file)", "🧪")
    b = _ask("Text B (or file)", "🧪")
    if os.path.isfile(a):
        with open(a, encoding="utf-8", errors="ignore") as f: a = f.read()
    if os.path.isfile(b):
        with open(b, encoding="utf-8", errors="ignore") as f: b = f.read()
    match = a == b
    print(_notify("ok" if match else "warn", "Identical" if match else "Different"))
    _card("Diff", [("Len A", str(len(a))), ("Len B", str(len(b)))])

def _d140():
    text = _ask("Text", "📐").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    _card("Slug", [("Output", slug)])

DEV_HANDLERS = {f"{i}": globals()[f"_d{i}"] for i in range(126, 141)}

def run_dev_feature(opt):
    _run_tab(opt, DEV_TITLES, "DEV", DEV_HANDLERS)

# ── DATA 141-155 ──────────────────────────────────────────────
DATA_ITEMS = [
    ("141", "🔢", "Base Converter", "Dec/bin/oct/hex conversion"),
    ("142", "🎲", "Random Number", "Random int/float in range"),
    ("143", "🎯", "Dice Roller", "Roll any dice notation"),
    ("144", "📅", "Date Diff", "Days between two dates"),
    ("145", "🎂", "Age Calculator", "Age from birthdate"),
    ("146", "📊", "Percentage", "Percent of, increase, decrease"),
    ("147", "🔀", "Sort Lines", "Sort text lines A-Z"),
    ("148", "↩️", "Reverse Lines", "Reverse line order"),
    ("149", "🧹", "Unique Lines", "Remove duplicate lines"),
    ("150", "📈", "Word Frequency", "Top words in text"),
    ("151", "➕", "Sum/Avg Numbers", "Stats from number list"),
    ("152", "🔍", "CSV Column", "Extract CSV column by index"),
    ("153", "📏", "Unit Convert", "km/mi, kg/lb, C/F"),
    ("154", "🪙", "Coin Flip", "Flip coins in bulk"),
    ("155", "🃏", "Card Draw", "Random playing cards"),
]

DATA_TITLES = {n: (name, icon) for n, icon, name, _ in DATA_ITEMS}

def data_features():
    return _panel(14, DATA_ITEMS)

def _get_text(prompt):
    src = _ask(prompt, "📝")
    if os.path.isfile(src):
        with open(src, encoding="utf-8", errors="ignore") as f:
            return f.read()
    return src

def _x141():
    n = _safe_int(_ask("Decimal number"), 255)
    _card("Bases", [("Decimal", str(n)), ("Binary", bin(n)), ("Octal", oct(n)), ("Hex", hex(n))])

def _x142():
    lo = _safe_int(_ask("Min") or "1", 1)
    hi = _safe_int(_ask("Max") or "100", 100)
    typ = _ask("Type int/float", "🔢") or "int"
    val = random.uniform(lo, hi) if typ == "float" else random.randint(lo, hi)
    _card("Random", [("Value", str(val))])

def _x143():
    notation = _ask("Dice (e.g. 2d6+3)", "🎯") or "1d6"
    m = re.match(r"(\d+)d(\d+)([+-]\d+)?", notation.replace(" ", ""))
    if not m:
        print(_notify("err", "Use format like 2d6+3"))
        return
    rolls = [random.randint(1, int(m.group(2))) for _ in range(int(m.group(1)))]
    mod = int(m.group(3) or 0)
    _card("Roll", [("Dice", notation), ("Rolls", str(rolls)), ("Total", str(sum(rolls) + mod))])

def _x144():
    a = _ask("Date 1 (YYYY-MM-DD)", "📅")
    b = _ask("Date 2 (YYYY-MM-DD)", "📅")
    d1, d2 = date.fromisoformat(a), date.fromisoformat(b)
    _card("Date Diff", [("Days", str(abs((d2 - d1).days))), ("From", a), ("To", b)])

def _x145():
    bday = _ask("Birthdate (YYYY-MM-DD)", "🎂")
    born = date.fromisoformat(bday)
    today = date.today()
    age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
    _card("Age", [("Years", str(age)), ("Born", bday)])

def _x146():
    mode = _ask("1=% of  2=increase  3=decrease", "📊") or "1"
    a = float(_ask("Value A") or "0")
    b = float(_ask("Value B") or "0")
    if mode == "1":
        res = (a / b * 100) if b else 0
        _card("Percent", [(f"{a} is % of {b}", f"{res:.2f}%")])
    elif mode == "2":
        _card("Increase", [("Result", f"{a * (1 + b/100):.4f}")])
    else:
        _card("Decrease", [("Result", f"{a * (1 - b/100):.4f}")])

def _x147():
    lines = sorted(_get_text("Text or file").splitlines())
    print(_h["style"]("\n".join(lines[:30]), "WHITE"))

def _x148():
    lines = _get_text("Text or file").splitlines()
    print(_h["style"]("\n".join(reversed(lines)[:30]), "WHITE"))

def _x149():
    lines = _get_text("Text or file").splitlines()
    unique = list(dict.fromkeys(lines))
    _card("Unique", [("Before", str(len(lines))), ("After", str(len(unique)))])

def _x150():
    text = _get_text("Text or file").lower()
    words = re.findall(r"\b\w+\b", text)
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    top = sorted(freq.items(), key=lambda x: -x[1])[:15]
    _card("Frequency", [(w, str(c)) for w, c in top])

def _x151():
    nums = [float(x) for x in re.findall(r"-?\d+\.?\d*", _ask("Numbers", "➕"))]
    if not nums:
        print(_notify("err", "No numbers found"))
        return
    _card("Stats", [("Count", str(len(nums))), ("Sum", f"{sum(nums):.4f}"), ("Avg", f"{sum(nums)/len(nums):.4f}"), ("Min", str(min(nums))), ("Max", str(max(nums)))])

def _x152():
    col = _safe_int(_ask("Column index (0-based)") or "0", 0)
    lines = _get_text("CSV file or paste").splitlines()
    vals = [line.split(",")[col].strip() for line in lines if "," in line]
    _card("Column", [(str(i+1), v) for i, v in enumerate(vals[:20])])

def _x153():
    mode = _ask("1=km→mi 2=mi→km 3=kg→lb 4=C→F 5=F→C", "📏") or "1"
    v = float(_ask("Value") or "0")
    conv = {"1": ("km", v/1.609, "mi"), "2": ("mi", v*1.609, "km"), "3": ("kg", v*2.205, "lb"),
            "4": ("°C", v*9/5+32, "°F"), "5": ("°F", (v-32)*5/9, "°C")}
    a, r, b = conv.get(mode, conv["1"])
    _card("Convert", [(f"{v} {a}", f"{r:.4f} {b}")])

def _x154():
    n = _safe_int(_ask("Flips") or "10", 10)
    flips = [random.choice(["Heads", "Tails"]) for _ in range(n)]
    h = flips.count("Heads")
    _card("Coin Flips", [("Heads", str(h)), ("Tails", str(n-h)), ("Sample", ", ".join(flips[:15]))])

def _x155():
    suits = ["♠", "♥", "♦", "♣"]
    ranks = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
    deck = [f"{r}{s}" for s in suits for r in ranks]
    n = _safe_int(_ask("Draw count") or "5", 5)
    hand = random.sample(deck, min(n, len(deck)))
    _card("Cards", [(str(i+1), c) for i, c in enumerate(hand)])

DATA_HANDLERS = {f"{i}": globals()[f"_x{i}"] for i in range(141, 156)}

def run_data_feature(opt):
    _run_tab(opt, DATA_TITLES, "DATA", DATA_HANDLERS)

# ── CONVERT 156-170 ───────────────────────────────────────────
CONVERT_ITEMS = [
    ("156", "🔤", "Case Converter", "upper/lower/title/swap"),
    ("157", "🌐", "HTML Entities", "Encode/decode HTML entities"),
    ("158", "🔣", "Unicode Escape", "Text ↔ \\uXXXX"),
    ("159", "📞", "NATO Alphabet", "Text to NATO phonetic"),
    ("160", "👾", "Leetspeak", "Text to leet speak"),
    ("161", "🔀", "Camel/Snake", "camelCase ↔ snake_case"),
    ("162", "✅", "Palindrome Check", "Check if text is palindrome"),
    ("163", "🔤", "Anagram Check", "Check if two words are anagrams"),
    ("164", "📐", "Tab Spaces", "Tabs ↔ spaces converter"),
    ("165", "📋", "Line Numbers", "Add/remove line numbers"),
    ("166", "✂️", "Word Wrap", "Wrap text to width"),
    ("167", "🧹", "Strip HTML", "Remove HTML tags"),
    ("168", "🔢", "Roman Numerals", "Number ↔ Roman"),
    ("169", "🔊", "Soundex", "Phonetic soundex code"),
    ("170", "📝", "JSON→CSV", "Simple JSON array to CSV"),
]

CONVERT_TITLES = {n: (name, icon) for n, icon, name, _ in CONVERT_ITEMS}

def convert_features():
    return _panel(15, CONVERT_ITEMS)

def _v156():
    text = _ask("Text", "🔤")
    mode = _ask("upper/lower/title/swap", "🔤") or "upper"
    ops = {"upper": text.upper(), "lower": text.lower(), "title": text.title(), "swap": text.swapcase()}
    _card("Case", [("Output", ops.get(mode, text.upper()))])

def _v157():
    import html
    mode = _ask("1=encode 2=decode", "🌐") or "1"
    text = _ask("Text", "📝")
    out = html.escape(text) if mode == "1" else html.unescape(text)
    _card("HTML", [("Output", out)])

def _v158():
    mode = _ask("1=encode 2=decode", "🔣") or "1"
    text = _ask("Text", "📝")
    if mode == "2":
        out = bytes(text, "utf-8").decode("unicode_escape")
    else:
        out = text.encode("unicode_escape").decode("ascii")
    _card("Unicode", [("Output", out)])

def _v159():
    nato = {"A": "Alpha", "B": "Bravo", "C": "Charlie", "D": "Delta", "E": "Echo", "F": "Foxtrot",
            "G": "Golf", "H": "Hotel", "I": "India", "J": "Juliet", "K": "Kilo", "L": "Lima",
            "M": "Mike", "N": "November", "O": "Oscar", "P": "Papa", "Q": "Quebec", "R": "Romeo",
            "S": "Sierra", "T": "Tango", "U": "Uniform", "V": "Victor", "W": "Whiskey", "X": "X-ray",
            "Y": "Yankee", "Z": "Zulu"}
    text = _ask("Text", "📞").upper()
    out = " ".join(nato.get(c, c) for c in text if c.isalpha() or c == " ")
    _card("NATO", [("Output", out)])

def _v160():
    leet = str.maketrans("aeioAEIOtsTS", "431043104575")
    text = _ask("Text", "👾")
    _card("Leet", [("Output", text.translate(leet))])

def _v161():
    text = _ask("Text", "🔀")
    if "_" in text:
        out = "".join(w.capitalize() if i else w for i, w in enumerate(text.split("_")))
    else:
        out = re.sub(r"(?<!^)(?=[A-Z])", "_", text).lower()
    _card("Convert", [("Output", out)])

def _v162():
    text = re.sub(r"[^a-zA-Z0-9]", "", _ask("Text", "✅").lower())
    ok = text == text[::-1] and len(text) > 0
    print(_notify("ok" if ok else "err", "Palindrome!" if ok else "Not a palindrome"))

def _v163():
    a = sorted(_ask("Word 1", "🔤").lower())
    b = sorted(_ask("Word 2", "🔤").lower())
    print(_notify("ok" if a == b else "err", "Anagram!" if a == b else "Not anagrams"))

def _v164():
    text = _ask("Text", "📐")
    n = _safe_int(_ask("Spaces per tab") or "4", 4)
    mode = _ask("1=tabs→spaces 2=spaces→tabs", "📐") or "1"
    out = text.replace("\t", " " * n) if mode == "1" else text.replace(" " * n, "\t")
    _card("Tabs", [("Output", out[:300])])

def _v165():
    text = _get_text("Text or file")
    mode = _ask("1=add 2=remove", "📋") or "1"
    if mode == "1":
        lines = [f"{i+1:4d} | {line}" for i, line in enumerate(text.splitlines())]
    else:
        lines = [re.sub(r"^\s*\d+\s*[\|:]\s*", "", line) for line in text.splitlines()]
    print(_h["style"]("\n".join(lines[:25]), "WHITE"))

def _v166():
    text = _ask("Text", "✂️")
    width = _safe_int(_ask("Width") or "60", 60)
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    print(_h["style"]("\n".join(lines), "WHITE"))

def _v167():
    text = _ask("HTML", "🧹")
    clean = re.sub(r"<[^>]+>", "", text)
    _card("Stripped", [("Output", clean[:400])])

def _v168():
    vals = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    syms = "M CM D CD C XC L XL X IX V IV I".split()
    mode = _ask("1=num→roman 2=roman→num", "🔢") or "1"
    if mode == "1":
        n = _safe_int(_ask("Number") or "2024", 2024)
        out = ""
        for i, v in enumerate(vals):
            while n >= v:
                out += syms[i]
                n -= v
        _card("Roman", [("Output", out)])
    else:
        roman = _ask("Roman", "🔢").upper()
        total, i = 0, 0
        while i < len(roman):
            pair = roman[i:i+2]
            if pair in ("CM", "CD", "XC", "XL", "IX", "IV"):
                total += vals[syms.index(pair)]
                i += 2
            else:
                total += vals[syms.index(roman[i])]
                i += 1
        _card("Number", [("Output", str(total))])

def _v169():
    word = _ask("Word", "🔊").upper()
    word = re.sub(r"[^A-Z]", "", word)
    if not word:
        print(_notify("err", "Letters only"))
        return
    codes = "BFPV CGJKQSXZ DTLM N R"
    mapping = {}
    for i, group in enumerate(codes.split()):
        for c in group:
            mapping[c] = str(i)
    out = word[0] + "".join(mapping.get(c, "") for c in word[1:])[:3]
    _card("Soundex", [("Code", out.ljust(4, "0")[:4])])

def _v170():
    raw = _ask("JSON array", "📝")
    try:
        data = json.loads(raw)
        if not isinstance(data, list) or not data:
            print(_notify("err", "Need non-empty JSON array"))
            return
        keys = list(data[0].keys())
        lines = [",".join(keys)]
        for row in data:
            lines.append(",".join(str(row.get(k, "")) for k in keys))
        print(_h["style"]("\n".join(lines), "CYAN"))
    except Exception as e:
        print(_notify("err", str(e)))

CONVERT_HANDLERS = {f"{i}": globals()[f"_v{i}"] for i in range(156, 171)}

def run_convert_feature(opt):
    _run_tab(opt, CONVERT_TITLES, "CONVERT", CONVERT_HANDLERS)

# ── TEXT 171-185 ──────────────────────────────────────────────
TEXT_ITEMS = [
    ("171", "📧", "Email Extractor", "Pull emails from any text"),
    ("172", "🔗", "URL Extractor", "Pull URLs from text"),
    ("173", "#️⃣", "Hashtag Extractor", "Pull #hashtags"),
    ("174", "🔍", "Find & Replace", "Replace all occurrences"),
    ("175", "✂️", "Split Text", "Split by delimiter"),
    ("176", "🔗", "Join Lines", "Join with custom separator"),
    ("177", "🧹", "Trim Lines", "Strip whitespace per line"),
    ("178", "📏", "Text Stats", "Chars, words, sentences"),
    ("179", "🔒", "Mask String", "Hide middle of sensitive text"),
    ("180", "🔄", "Repeat Text", "Repeat string N times"),
    ("181", "🎭", "Fake Identity", "Random name/email/profile"),
    ("182", "💳", "Luhn Validator", "Validate card numbers"),
    ("183", "📱", "E.164 Phone", "Format phone numbers"),
    ("184", "🌐", "IPv6 Tools", "Expand/compress IPv6"),
    ("185", "🔐", "Basic Auth", "Encode basic auth header"),
]

TEXT_TITLES = {n: (name, icon) for n, icon, name, _ in TEXT_ITEMS}

def text_features():
    return _panel(16, TEXT_ITEMS)

def _t171():
    text = _get_text("Text or file")
    emails = sorted(set(re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)))
    _card(f"Emails — {len(emails)}", [(str(i+1), e) for i, e in enumerate(emails[:20])])

def _t172():
    text = _get_text("Text or file")
    urls = sorted(set(re.findall(r"https?://[^\s\"'<>]+", text)))
    _card(f"URLs — {len(urls)}", [(str(i+1), u[:65]) for i, u in enumerate(urls[:20])])

def _t173():
    text = _get_text("Text or file")
    tags = sorted(set(re.findall(r"#\w+", text)))
    _card("Hashtags", [(str(i+1), t) for i, t in enumerate(tags[:25])] or [("Tags", "None")])

def _t174():
    text = _get_text("Text or file")
    find, repl = _ask("Find", "🔍"), _ask("Replace", "🔍")
    out = text.replace(find, repl)
    _card("Replaced", [("Count", str(text.count(find))), ("Preview", out[:300])])

def _t175():
    text = _ask("Text", "✂️")
    delim = _ask("Delimiter", "✂️") or ","
    parts = text.split(delim)
    _card("Split", [(str(i+1), p.strip()[:60]) for i, p in enumerate(parts[:20])])

def _t176():
    text = _get_text("Lines")
    sep = _ask("Separator", "🔗") or ", "
    _card("Joined", [("Output", sep.join(text.splitlines())[:400])])

def _t177():
    lines = [ln.strip() for ln in _get_text("Text or file").splitlines()]
    print(_h["style"]("\n".join(lines[:30]), "WHITE"))

def _t178():
    text = _get_text("Text or file")
    sents = len(re.findall(r"[.!?]+", text))
    _card("Stats", [
        ("Characters", str(len(text))), ("Words", str(len(re.findall(r"\b\w+\b", text)))),
        ("Lines", str(text.count("\n")+1)), ("Sentences", str(sents or 1)),
    ])

def _t179():
    text = _ask("Sensitive text", "🔒")
    show = _safe_int(_ask("Show chars each end") or "2", 2)
    if len(text) <= show * 2:
        masked = "*" * len(text)
    else:
        masked = text[:show] + "*" * (len(text) - show * 2) + text[-show:]
    _card("Masked", [("Output", masked)])

def _t180():
    text = _ask("Text", "🔄")
    n = _safe_int(_ask("Times") or "3", 3)
    _card("Repeated", [("Output", (text * n)[:400])])

def _t181():
    first = random.choice(["Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Quinn"])
    last = random.choice(["Smith", "Johnson", "Lee", "Brown", "Garcia", "Martinez"])
    domain = random.choice(["mail.com", "inbox.net", "proton.me"])
    email = f"{first.lower()}.{last.lower()}{random.randint(10,99)}@{domain}"
    _card("Fake Identity", [("Name", f"{first} {last}"), ("Email", email), ("Username", f"{first.lower()}{random.randint(100,999)}")])

def _t182():
    num = re.sub(r"\D", "", _ask("Card number", "💳"))
    if not num:
        print(_notify("err", "No digits"))
        return
    digits = [int(d) for d in num]
    for i in range(len(digits)-2, -1, -2):
        digits[i] *= 2
        if digits[i] > 9:
            digits[i] -= 9
    valid = sum(digits) % 10 == 0
    print(_notify("ok" if valid else "err", "Valid (Luhn)" if valid else "Invalid"))

def _t183():
    raw = re.sub(r"\D", "", _ask("Phone", "📱"))
    if raw.startswith("1") and len(raw) == 11:
        e164 = f"+{raw}"
    elif len(raw) >= 10:
        e164 = f"+1{raw[-10:]}"
    else:
        e164 = f"+{raw}"
    _card("E.164", [("Formatted", e164)])

def _t184():
    import ipaddress
    mode = _ask("1=expand 2=compress", "🌐") or "1"
    addr = _ask("IPv6", "🌐")
    try:
        ip = ipaddress.IPv6Address(addr)
        out = ip.exploded if mode == "1" else ip.compressed
        _card("IPv6", [("Output", out)])
    except Exception as e:
        print(_notify("err", str(e)))

def _t185():
    user, pwd = _ask("Username", "🔐"), _ask("Password", "🔐")
    import base64
    token = base64.b64encode(f"{user}:{pwd}".encode()).decode()
    _card("Basic Auth", [("Header", f"Authorization: Basic {token}"), ("Token", token)])

TEXT_HANDLERS = {f"{i}": globals()[f"_t{i}"] for i in range(171, 186)}

def run_text_feature(opt):
    _run_tab(opt, TEXT_TITLES, "TEXT", TEXT_HANDLERS)

# ── POWER 186-200 ─────────────────────────────────────────────
POWER_ITEMS = [
    ("186", "🌍", "Timezone Convert", "UTC offset time conversion"),
    ("187", "⏰", "World Clock", "Time in major cities"),
    ("188", "🔍", "Google Dork", "Build search dork queries"),
    ("189", "📡", "Shodan Dork", "Build Shodan-style queries"),
    ("190", "🧬", "Hash All", "All hashes at once"),
    ("191", "🔐", "Bcrypt Info", "Identify bcrypt cost factor"),
    ("192", "📊", "HTTP Code Lookup", "Status code meanings"),
    ("193", "🗂️", "MIME Type Lookup", "Extension to MIME type"),
    ("194", "🔢", "Prime Check", "Test if number is prime"),
    ("195", "🔢", "Factorize", "Prime factors of number"),
    ("196", "📐", "Fibonacci", "Generate Fibonacci sequence"),
    ("197", "🔣", "Permutations", "String permutations (short)"),
    ("198", "🎯", "QR URL Builder", "Build QR image URLs"),
    ("199", "📋", "Clipboard Quote", "Random dev quotes"),
    ("200", "🏁", "Tool Roulette", "Random tool suggestion"),
]

POWER_TITLES = {n: (name, icon) for n, icon, name, _ in POWER_ITEMS}

def power_features():
    return _panel(17, POWER_ITEMS)

def _p186():
    from datetime import timezone, timedelta
    utc_h = _safe_int(_ask("UTC offset hours") or "0", 0)
    tz = timezone(timedelta(hours=utc_h))
    now = datetime.now(tz)
    _card("Timezone", [("Offset", f"UTC{utc_h:+d}"), ("Time", now.strftime("%Y-%m-%d %H:%M:%S"))])

def _p187():
    import requests
    cities = {"London": "Europe/London", "New York": "America/New_York", "Tokyo": "Asia/Tokyo", "Sydney": "Australia/Sydney"}
    rows = []
    for city, tz in cities.items():
        try:
            r = requests.get(f"http://worldtimeapi.org/api/timezone/{tz}", timeout=5).json()
            rows.append((city, r.get("datetime", "?")[:19]))
        except Exception:
            rows.append((city, "unavailable"))
    _card("World Clock", rows)

def _p188():
    site = _ask("Site (optional)", "🌍")
    kw = _ask("Keywords", "🔍")
    dorks = [
        f'site:{site} filetype:pdf {kw}' if site else f'filetype:pdf {kw}',
        f'site:{site} inurl:admin' if site else 'inurl:admin',
        f'intitle:"index of" {kw}',
        f'"{kw}" ext:log OR ext:txt',
    ]
    _card("Google Dorks", [(str(i+1), d) for i, d in enumerate(dorks)])

def _p189():
    kw = _ask("Search term", "📡")
    dorks = [f'hostname:{kw}', f'port:22 {kw}', f'http.title:"{kw}"', f'ssl:{kw}', f'org:"{kw}"']
    _card("Shodan Dorks", [(str(i+1), d) for i, d in enumerate(dorks)])

def _p190():
    text = _ask("Text", "🧬")
    b = text.encode()
    _card("All Hashes", [
        ("MD5", hashlib.md5(b).hexdigest()), ("SHA1", hashlib.sha1(b).hexdigest()),
        ("SHA256", hashlib.sha256(b).hexdigest()), ("SHA512", hashlib.sha512(b).hexdigest()),
    ])

def _p191():
    h = _ask("Bcrypt hash", "🔐")
    m = re.match(r"\$2[aby]?\$(\d+)\$", h)
    _card("Bcrypt", [("Cost", m.group(1) if m else "Not bcrypt"), ("Format", "Valid" if m else "Invalid")])

def _p192():
    code = _safe_int(_ask("HTTP status code") or "404", 404)
    codes = {200: "OK", 301: "Moved Permanently", 302: "Found", 400: "Bad Request",
             401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 500: "Internal Server Error",
             502: "Bad Gateway", 503: "Service Unavailable"}
    _card("HTTP Status", [("Code", str(code)), ("Meaning", codes.get(code, "Lookup at iana.org/assignments/http-status-codes"))])

def _p193():
    ext = _ask("Extension (e.g. .png)", "🗂️").lower()
    mimes = {".png": "image/png", ".jpg": "image/jpeg", ".gif": "image/gif", ".pdf": "application/pdf",
             ".json": "application/json", ".html": "text/html", ".css": "text/css", ".js": "application/javascript",
             ".zip": "application/zip", ".mp4": "video/mp4", ".mp3": "audio/mpeg", ".txt": "text/plain"}
    _card("MIME", [("Extension", ext), ("MIME", mimes.get(ext, "application/octet-stream"))])

def _p194():
    n = _safe_int(_ask("Number") or "17", 17)
    if n < 2:
        prime = False
    else:
        prime = all(n % i != 0 for i in range(2, int(n**0.5) + 1))
    print(_notify("ok" if prime else "info", "Prime!" if prime else "Not prime"))

def _p195():
    n = _safe_int(_ask("Number") or "360", 360)
    factors, d, orig = [], 2, n
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    _card("Factors", [(str(orig), " × ".join(map(str, factors)))])

def _p196():
    n = min(40, _safe_int(_ask("Count") or "15", 15))
    fib = [0, 1]
    for _ in range(n - 2):
        fib.append(fib[-1] + fib[-2])
    _card("Fibonacci", [("Sequence", ", ".join(map(str, fib[:n])))])

def _p197():
    text = _ask("Text (max 6 chars)", "🔣")
    if len(text) > 6:
        print(_notify("warn", "Truncating to 6 chars"))
        text = text[:6]
    from itertools import permutations
    perms = sorted(set("".join(p) for p in permutations(text)))
    _card(f"Permutations — {len(perms)}", [(str(i+1), p) for i, p in enumerate(perms[:20])])

def _p198():
    data = _ask("QR content", "🎯")
    url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={urllib.parse.quote(data)}"
    _card("QR Code", [("Content", data), ("Image URL", url)])

def _p199():
    quotes = [
        "Talk is cheap. Show me the code. — Linus Torvalds",
        "Any fool can write code that a computer can understand.",
        "First, solve the problem. Then, write the code.",
        "Security is not a product, but a process.",
        "The only truly secure system is one that is powered off.",
    ]
    print(_h["style"](random.choice(quotes), "CYAN"))

def _p200():
    n = random.randint(1, 200)
    key = f"{n:02d}" if n < 100 else str(n)
    print(_notify("info", f"Try tool #{key} today!"))
    _card("Roulette", [("Tool #", key), ("Tip", "Type #<number> from any tab to jump")])

POWER_HANDLERS = {f"{i}": globals()[f"_p{i}"] for i in range(186, 201)}

def run_power_feature(opt):
    _run_tab(opt, POWER_TITLES, "POWER", POWER_HANDLERS)

EXTRA_PAGES = [
    {"name": "DEV", "features": dev_features, "run": run_dev_feature},
    {"name": "DATA", "features": data_features, "run": run_data_feature},
    {"name": "CONVERT", "features": convert_features, "run": run_convert_feature},
    {"name": "TEXT", "features": text_features, "run": run_text_feature},
    {"name": "POWER", "features": power_features, "run": run_power_feature},
]

TOOL_ROUTES = (
    [(i, run_dev_feature) for i in range(126, 141)] +
    [(i, run_data_feature) for i in range(141, 156)] +
    [(i, run_convert_feature) for i in range(156, 171)] +
    [(i, run_text_feature) for i in range(171, 186)] +
    [(i, run_power_feature) for i in range(186, 201)]
)
