"""SonyGo extended modules — tools 76-125."""
import os
import re
import json
import zlib
import uuid
import hmac
import math
import random
import string
import socket
import hashlib
import binascii
import platform
import urllib.parse
from datetime import datetime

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

# ── CRYPTO 76-85 ──────────────────────────────────────────────
CRYPTO_TITLES = {
    "76": ("PBKDF2 Deriver", "🔑"), "77": ("XOR Cipher", "⚡"), "78": ("Vigenere Cipher", "🔤"),
    "79": ("Morse Codec", "📟"), "80": ("Binary Codec", "💾"), "81": ("Hash Comparator", "⚖️"),
    "82": ("Password Strength", "💪"), "83": ("Entropy Calculator", "📈"),
    "84": ("File Checksum", "📁"), "85": ("CRC32 Hash", "🔢"),
}

MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---",
    "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...",
    "8": "---..", "9": "----.", " ": "/",
}
REV_MORSE = {v: k for k, v in MORSE.items()}

def crypto_features():
    return _panel(8, [
        ("76", "🔑", "PBKDF2 Deriver", "Derive keys with salt + iterations"),
        ("77", "⚡", "XOR Cipher", "Repeating-key XOR encrypt/decrypt"),
        ("78", "🔤", "Vigenere Cipher", "Classic polyalphabetic cipher"),
        ("79", "📟", "Morse Codec", "Text to/from Morse code"),
        ("80", "💾", "Binary Codec", "Text ↔ binary strings"),
        ("81", "⚖️", "Hash Comparator", "Timing-safe hash comparison"),
        ("82", "💪", "Password Strength", "Score strength + feedback"),
        ("83", "📈", "Entropy Calculator", "Shannon entropy of text"),
        ("84", "📁", "File Checksum", "SHA256/MD5 file hashes"),
        ("85", "🔢", "CRC32 Hash", "CRC32 checksum generator"),
    ])

def _c76():
    pwd = _ask("Password", "🔑")
    salt = _ask("Salt (blank=random)", "🧂") or binascii.hexlify(os.urandom(8)).decode()
    iters = _safe_int(_ask("Iterations") or "100000", 100000)
    algo = _ask("Hash (sha256/sha512)", "📝").lower() or "sha256"
    fn = {"sha256": hashlib.sha256, "sha512": hashlib.sha512}.get(algo, hashlib.sha256)
    key = hashlib.pbkdf2_hmac(algo, pwd.encode(), salt.encode(), iters)
    _card("PBKDF2", [("Algorithm", algo), ("Salt", salt), ("Iterations", str(iters)), ("Key (hex)", key.hex())])

def _c77():
    text = _ask("Text", "📝")
    key = _ask("Key", "🔑")
    out = "".join(chr(ord(c) ^ ord(key[i % len(key)])) for i, c in enumerate(text))
    _card("XOR Result", [("Hex", out.encode().hex()), ("Raw", out)])

def _c78():
    text = _ask("Text", "🔤")
    key = _ask("Key", "🔑").upper()
    out = []
    ki = 0
    for c in text:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            shift = ord(key[ki % len(key)]) - 65
            out.append(chr((ord(c) - base + shift) % 26 + base))
            ki += 1
        else:
            out.append(c)
    _card("Vigenere", [("Output", "".join(out))])

def _c79():
    mode = _ask("Mode [1] Encode [2] Decode", "📟") or "1"
    text = _ask("Input", "📝").upper()
    if mode == "2":
        parts = text.split()
        decoded = "".join(REV_MORSE.get(p, "?") for p in parts)
        _card("Decoded", [("Text", decoded)])
    else:
        encoded = " ".join(MORSE.get(c, "") for c in text if c in MORSE or c == " ")
        _card("Morse", [("Code", encoded)])

def _c80():
    mode = _ask("Mode [1] Text→Bin [2] Bin→Text", "💾") or "1"
    if mode == "2":
        bits = _ask("Binary", "📝").replace(" ", "")
        text = "".join(chr(int(bits[i:i+8], 2)) for i in range(0, len(bits) - len(bits) % 8, 8))
        _card("Decoded", [("Text", text)])
    else:
        text = _ask("Text", "📝")
        binary = " ".join(f"{ord(c):08b}" for c in text)
        _card("Binary", [("Output", binary)])

def _c81():
    h1 = _ask("Hash 1", "⚖️").lower()
    h2 = _ask("Hash 2", "⚖️").lower()
    match = hmac.compare_digest(h1, h2)
    print(_notify("ok" if match else "err", "Match" if match else "No match"))

def _c82():
    pwd = _ask("Password", "💪")
    score = 0
    tips = []
    if len(pwd) >= 8: score += 1
    else: tips.append("Use 8+ characters")
    if len(pwd) >= 12: score += 1
    if re.search(r"[A-Z]", pwd): score += 1
    else: tips.append("Add uppercase")
    if re.search(r"[a-z]", pwd): score += 1
    else: tips.append("Add lowercase")
    if re.search(r"\d", pwd): score += 1
    else: tips.append("Add digits")
    if re.search(r"[^A-Za-z0-9]", pwd): score += 1
    else: tips.append("Add symbols")
    labels = ["Very Weak", "Weak", "Fair", "Good", "Strong", "Very Strong"]
    _card("Password Strength", [("Score", f"{score}/6 — {labels[min(score, 5)]}"), ("Tips", "; ".join(tips) or "Looks solid")])

def _c83():
    text = _ask("Text", "📈")
    if not text:
        print(_notify("err", "Text required"))
        return
    freq = {}
    for c in text:
        freq[c] = freq.get(c, 0) + 1
    length = len(text)
    entropy = -sum((n / length) * math.log2(n / length) for n in freq.values())
    _card("Entropy", [("Length", str(length)), ("Unique chars", str(len(freq))), ("Bits/char", f"{entropy:.3f}"), ("Total bits", f"{entropy * length:.1f}")])

def _c84():
    path = _ask("File path", "📁")
    if not os.path.isfile(path):
        print(_notify("err", "File not found"))
        return
    with open(path, "rb") as f:
        data = f.read()
    _card(os.path.basename(path), [
        ("MD5", hashlib.md5(data).hexdigest()),
        ("SHA1", hashlib.sha1(data).hexdigest()),
        ("SHA256", hashlib.sha256(data).hexdigest()),
        ("Size", f"{len(data):,} bytes"),
    ])

def _c85():
    text = _ask("Text", "🔢")
    crc = zlib.crc32(text.encode()) & 0xFFFFFFFF
    _card("CRC32", [("Input", text), ("CRC32", f"{crc:08x}",), ("Decimal", str(crc))])

CRYPTO_HANDLERS = {"76": _c76, "77": _c77, "78": _c78, "79": _c79, "80": _c80, "81": _c81, "82": _c82, "83": _c83, "84": _c84, "85": _c85}

def run_crypto_feature(opt):
    _run_tab(opt, CRYPTO_TITLES, "CRYPTO", CRYPTO_HANDLERS)

# ── WEB 86-95 ─────────────────────────────────────────────────
WEB_TITLES = {
    "86": ("HTTP Status Check", "🌐"), "87": ("Cookie Analyzer", "🍪"), "88": ("CORS Checker", "🔀"),
    "89": ("Security Headers", "🛡️"), "90": ("Sitemap Parser", "🗺️"), "91": ("Meta Scraper", "🏷️"),
    "92": ("Link Extractor", "🔗"), "93": ("Open Graph Scraper", "📰"), "94": ("HTTP Methods", "📡"),
    "95": ("Speed Benchmark", "⏱️"),
}

def web_features():
    return _panel(9, [
        ("86", "🌐", "HTTP Status Check", "Status code + timing for URLs"),
        ("87", "🍪", "Cookie Analyzer", "Parse Set-Cookie headers"),
        ("88", "🔀", "CORS Checker", "Inspect CORS policy headers"),
        ("89", "🛡️", "Security Headers", "Audit HSTS, CSP, X-Frame, etc."),
        ("90", "🗺️", "Sitemap Parser", "List URLs from sitemap.xml"),
        ("91", "🏷️", "Meta Scraper", "Title, description, keywords"),
        ("92", "🔗", "Link Extractor", "Extract all hrefs from a page"),
        ("93", "📰", "Open Graph Scraper", "og:title, image, description"),
        ("94", "📡", "HTTP Methods", "Test allowed HTTP verbs"),
        ("95", "⏱️", "Speed Benchmark", "Multi-request latency stats"),
    ])

def _fetch(url):
    import requests
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return requests.get(url, timeout=12, headers={"User-Agent": "SonyGo/9.0"}, allow_redirects=True)

def _w86():
    url = _ask("URL", "🌐")
    import time
    start = time.time()
    r = _fetch(url)
    elapsed = (time.time() - start) * 1000
    _card(f"HTTP {r.status_code}", [("URL", r.url), ("Time", f"{elapsed:.0f}ms"), ("Size", f"{len(r.content):,} bytes")])

def _w87():
    url = _ask("URL", "🍪")
    r = _fetch(url)
    cookies = r.headers.get("Set-Cookie", "")
    if not cookies and r.cookies:
        rows = [(c.name, c.value[:60]) for c in r.cookies]
    else:
        rows = [("Set-Cookie", cookies[:200])] if cookies else [("Cookies", "None found")]
    _card("Cookies", rows if rows else [("Cookies", "None")])

def _w88():
    url = _ask("URL", "🔀")
    r = _fetch(url)
    cors = {k: v for k, v in r.headers.items() if "access-control" in k.lower()}
    rows = list(cors.items()) if cors else [("CORS", "No CORS headers in response")]
    _card("CORS Headers", rows)

def _w89():
    url = _ask("URL", "🛡️")
    r = _fetch(url)
    checks = [
        "Strict-Transport-Security", "Content-Security-Policy", "X-Frame-Options",
        "X-Content-Type-Options", "Referrer-Policy", "Permissions-Policy",
    ]
    rows = []
    for h in checks:
        val = r.headers.get(h)
        rows.append((h, val if val else "MISSING"))
    present = sum(1 for _, v in rows if v != "MISSING")
    _card(f"Security Audit — {present}/{len(checks)}", rows)

def _w90():
    domain = _ask("Domain", "🗺️").replace("https://", "").split("/")[0]
    import requests
    for path in ("/sitemap.xml", "/sitemap_index.xml"):
        try:
            r = requests.get(f"https://{domain}{path}", timeout=10, headers={"User-Agent": "SonyGo/9.0"})
            if r.status_code == 200:
                urls = re.findall(r"<loc>(.*?)</loc>", r.text)[:30]
                _card(f"Sitemap — {len(urls)} URLs", [(str(i+1), u[:70]) for i, u in enumerate(urls)])
                return
        except Exception:
            pass
    print(_notify("warn", "No sitemap found"))

def _w91():
    url = _ask("URL", "🏷️")
    r = _fetch(url)
    title = re.search(r"<title[^>]*>(.*?)</title>", r.text, re.I | re.S)
    desc = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', r.text, re.I)
    kw = re.search(r'<meta[^>]+name=["\']keywords["\'][^>]+content=["\'](.*?)["\']', r.text, re.I)
    _card("Meta Tags", [
        ("Title", (title.group(1).strip()[:120] if title else "N/A")),
        ("Description", (desc.group(1)[:200] if desc else "N/A")),
        ("Keywords", (kw.group(1)[:120] if kw else "N/A")),
    ])

def _w92():
    url = _ask("URL", "🔗")
    r = _fetch(url)
    links = sorted(set(re.findall(r'href=["\'](.*?)["\']', r.text, re.I)))[:40]
    _card(f"Links — {len(links)} found", [(str(i+1), lnk[:65]) for i, lnk in enumerate(links)])

def _w93():
    url = _ask("URL", "📰")
    r = _fetch(url)
    ogs = re.findall(r'<meta[^>]+property=["\']og:([^"\']+)["\'][^>]+content=["\'](.*?)["\']', r.text, re.I)
    if not ogs:
        ogs = re.findall(r'<meta[^>]+content=["\'](.*?)["\'][^>]+property=["\']og:([^"\']+)["\']', r.text, re.I)
        ogs = [(b, a) for a, b in ogs]
    _card("Open Graph", [(k, v[:100]) for k, v in ogs[:12]] or [("OG", "No tags found")])

def _w94():
    import requests
    url = _ask("URL", "📡")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    methods = ["GET", "HEAD", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"]
    rows = []
    for m in methods:
        try:
            r = requests.request(m, url, timeout=6, headers={"User-Agent": "SonyGo/9.0"}, allow_redirects=False)
            rows.append((m, str(r.status_code)))
        except Exception as e:
            rows.append((m, f"err: {e}"))
    _card("HTTP Methods", rows)

def _w95():
    import time, requests
    url = _ask("URL", "⏱️")
    n = min(10, max(1, _safe_int(_ask("Requests") or "5", 5)))
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    times = []
    for i in range(n):
        start = time.time()
        requests.get(url, timeout=12, headers={"User-Agent": "SonyGo/9.0"})
        times.append((time.time() - start) * 1000)
    avg = sum(times) / len(times)
    _card("Benchmark", [
        ("Requests", str(n)), ("Avg", f"{avg:.0f}ms"),
        ("Min", f"{min(times):.0f}ms"), ("Max", f"{max(times):.0f}ms"),
    ])

WEB_HANDLERS = {f"{i}": globals()[f"_w{i}"] for i in range(86, 96)}

def run_web_feature(opt):
    _run_tab(opt, WEB_TITLES, "WEB", WEB_HANDLERS)

# ── FORENSICS 96-105 ──────────────────────────────────────────
FORENSICS_TITLES = {
    "96": ("Magic Bytes Detector", "🔮"), "97": ("Strings Extractor", "📜"), "98": ("Word Counter", "📊"),
    "99": ("Duplicate Finder", "🔍"), "100": ("IP Log Extractor", "🌐"), "101": ("JSON Tool", "📋"),
    "102": ("Base64 Detector", "🔐"), "103": ("File Compare", "⚖️"), "104": ("Hex Dump", "💾"),
    "105": ("Hash Identifier", "🆔"),
}

MAGIC = [
    (b"\x89PNG", "PNG Image"), (b"GIF8", "GIF Image"), (b"\xff\xd8\xff", "JPEG Image"),
    (b"%PDF", "PDF Document"), (b"PK\x03\x04", "ZIP Archive"), (b"\x7fELF", "ELF Binary"),
    (b"MZ", "Windows EXE/DLL"), (b"\x1f\x8b", "GZIP"), (b"RIFF", "RIFF/WAV/AVI"),
]

def forensics_features():
    return _panel(10, [
        ("96", "🔮", "Magic Bytes Detector", "Identify file type by header"),
        ("97", "📜", "Strings Extractor", "Pull readable strings from binaries"),
        ("98", "📊", "Word Counter", "Words, lines, chars, top words"),
        ("99", "🔍", "Duplicate Finder", "Find duplicate lines in text"),
        ("100", "🌐", "IP Log Extractor", "Extract IPs from logs/text"),
        ("101", "📋", "JSON Tool", "Validate, format, minify JSON"),
        ("102", "🔐", "Base64 Detector", "Find and decode base64 in text"),
        ("103", "⚖️", "File Compare", "Compare two files by hash"),
        ("104", "💾", "Hex Dump", "Hex dump first bytes of a file"),
        ("105", "🆔", "Hash Identifier", "Guess hash type by length/format"),
    ])

def _f96():
    import os
    path = _ask("File path", "🔮")
    if not os.path.isfile(path):
        print(_notify("err", "File not found"))
        return
    with open(path, "rb") as f:
        header = f.read(16)
    ftype = "Unknown"
    for sig, name in MAGIC:
        if header.startswith(sig):
            ftype = name
            break
    _card("File Type", [("Path", path), ("Type", ftype), ("Header (hex)", header[:8].hex())])

def _f97():
    import os
    path = _ask("File path", "📜")
    min_len = _safe_int(_ask("Min string length") or "4", 4)
    if not os.path.isfile(path):
        print(_notify("err", "File not found"))
        return
    with open(path, "rb") as f:
        data = f.read(500000)
    strings = re.findall(rb"[\x20-\x7e]{%d,}" % min_len, data)
    unique = sorted(set(s.decode("ascii", errors="ignore") for s in strings))[:30]
    _card(f"Strings — {len(unique)} shown", [(str(i+1), s[:70]) for i, s in enumerate(unique)])

def _f98():
    text = _ask("Paste text or file path", "📊")
    import os
    if os.path.isfile(text):
        with open(text, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    words = re.findall(r"\b\w+\b", text.lower())
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    top = sorted(freq.items(), key=lambda x: -x[1])[:10]
    _card("Text Stats", [
        ("Lines", str(text.count("\n") + 1)), ("Words", str(len(words))),
        ("Chars", str(len(text))), ("Top word", top[0][0] if top else "N/A"),
    ] + [(f"#{i+1}", f"{w} ({c})") for i, (w, c) in enumerate(top[:5])])

def _f99():
    import os
    src = _ask("Text or file path", "🔍")
    if os.path.isfile(src):
        with open(src, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    else:
        lines = src.splitlines()
    seen = {}
    dups = []
    for i, line in enumerate(lines, 1):
        key = line.strip()
        if key in seen:
            dups.append((str(i), f"dup of line {seen[key]}: {key[:50]}"))
        else:
            seen[key] = i
    _card(f"Duplicates — {len(dups)}", dups[:20] or [("Result", "No duplicates")])

def _f100():
    import os
    src = _ask("Text or file path", "🌐")
    if os.path.isfile(src):
        with open(src, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    else:
        text = src
    ips = sorted(set(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)))
    _card(f"IPs Found — {len(ips)}", [(str(i+1), ip) for i, ip in enumerate(ips[:30])] or [("IPs", "None")])

def _f101():
    raw = _ask("JSON string or file path", "📋")
    import os
    if os.path.isfile(raw):
        with open(raw, "r", encoding="utf-8") as f:
            raw = f.read()
    try:
        data = json.loads(raw)
        formatted = json.dumps(data, indent=2)[:800]
        _card("Valid JSON", [("Type", type(data).__name__), ("Preview", formatted)])
    except json.JSONDecodeError as e:
        print(_notify("err", f"Invalid JSON: {e}"))

def _f102():
    import os, base64
    src = _ask("Text or file path", "🔐")
    if os.path.isfile(src):
        with open(src, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    else:
        text = src
    found = re.findall(r"[A-Za-z0-9+/]{20,}={0,2}", text)[:10]
    rows = []
    for i, chunk in enumerate(found):
        try:
            decoded = base64.b64decode(chunk).decode("utf-8", errors="replace")[:60]
            rows.append((str(i+1), decoded))
        except Exception:
            rows.append((str(i+1), "decode failed"))
    _card("Base64 Found", rows or [("Result", "No base64 detected")])

def _f103():
    import os
    a, b = _ask("File 1", "⚖️"), _ask("File 2", "⚖️")
    if not os.path.isfile(a) or not os.path.isfile(b):
        print(_notify("err", "Both files must exist"))
        return
    with open(a, "rb") as f: ha = hashlib.sha256(f.read()).hexdigest()
    with open(b, "rb") as f: hb = hashlib.sha256(f.read()).hexdigest()
    match = ha == hb
    print(_notify("ok" if match else "warn", "Files are identical" if match else "Files differ"))
    _card("Compare", [("File 1", ha), ("File 2", hb)])

def _f104():
    import os
    path = _ask("File path", "💾")
    nbytes = min(256, max(16, _safe_int(_ask("Bytes") or "128", 128)))
    if not os.path.isfile(path):
        print(_notify("err", "File not found"))
        return
    with open(path, "rb") as f:
        data = f.read(nbytes)
    lines = []
    for i in range(0, len(data), 16):
        chunk = data[i:i+16]
        hexpart = " ".join(f"{b:02x}" for b in chunk)
        asciipart = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"{i:08x}  {hexpart:<48}  {asciipart}")
    print(_h["style"]("\n".join(lines), "GRAY"))

def _f105():
    h = _ask("Hash", "🆔").strip()
    types = {
        32: "MD5", 40: "SHA1", 56: "SHA224", 64: "SHA256", 96: "SHA384", 128: "SHA512",
    }
    guess = types.get(len(h), "Unknown")
    if re.fullmatch(r"[a-fA-F0-9]+", h):
        _card("Hash ID", [("Length", str(len(h))), ("Likely", guess), ("Format", "hex")])
    elif re.fullmatch(r"\$2[aby]?\$.+", h):
        _card("Hash ID", [("Likely", "bcrypt"), ("Format", "bcrypt")])
    else:
        _card("Hash ID", [("Likely", guess), ("Format", "unknown")])

FORENSICS_HANDLERS = {f"{i}": globals()[f"_f{i}"] for i in range(96, 106)}

def run_forensics_feature(opt):
    _run_tab(opt, FORENSICS_TITLES, "FORENSICS", FORENSICS_HANDLERS)

# ── SOCIAL 106-115 ────────────────────────────────────────────
SOCIAL_TITLES = {
    "106": ("GitHub User Lookup", "🐙"), "107": ("GitHub Repo Stats", "📦"), "108": ("Reddit User Check", "🔴"),
    "109": ("Gravatar Lookup", "👤"), "110": ("Wayback Check", "📚"), "111": ("Email Validator", "📧"),
    "112": ("MX Record Check", "📬"), "113": ("Username Generator", "🎲"), "114": ("Pastebin Search", "📋"),
    "115": ("Have I Been Pwned", "🔓"),
}

def social_features():
    return _panel(11, [
        ("106", "🐙", "GitHub User Lookup", "Profile, repos, followers"),
        ("107", "📦", "GitHub Repo Stats", "Stars, forks, language"),
        ("108", "🔴", "Reddit User Check", "Account age and karma"),
        ("109", "👤", "Gravatar Lookup", "Avatar URL from email hash"),
        ("110", "📚", "Wayback Check", "Archive.org snapshot dates"),
        ("111", "📧", "Email Validator", "Syntax + domain checks"),
        ("112", "📬", "MX Record Check", "Mail server DNS lookup"),
        ("113", "🎲", "Username Generator", "Random handle ideas"),
        ("114", "📋", "Pastebin Search", "Search public paste titles"),
        ("115", "🔓", "Have I Been Pwned", "Email breach lookup"),
    ])

def _s106():
    import requests
    user = _ask("GitHub username", "🐙")
    r = requests.get(f"https://api.github.com/users/{user}", timeout=8, headers={"User-Agent": "SonyGo/9.0"})
    if r.status_code != 200:
        print(_notify("err", "User not found"))
        return
    d = r.json()
    _card(f"GitHub — {user}", [
        ("Name", d.get("name") or "N/A"), ("Bio", (d.get("bio") or "N/A")[:80]),
        ("Repos", str(d.get("public_repos", 0))), ("Followers", str(d.get("followers", 0))),
        ("Location", d.get("location") or "N/A"), ("URL", d.get("html_url", "")),
    ])

def _s107():
    import requests
    repo = _ask("owner/repo", "📦")
    r = requests.get(f"https://api.github.com/repos/{repo}", timeout=8, headers={"User-Agent": "SonyGo/9.0"})
    if r.status_code != 200:
        print(_notify("err", "Repo not found"))
        return
    d = r.json()
    _card(repo, [
        ("Stars", str(d.get("stargazers_count", 0))), ("Forks", str(d.get("forks_count", 0))),
        ("Language", d.get("language") or "N/A"), ("Open Issues", str(d.get("open_issues_count", 0))),
        ("License", (d.get("license") or {}).get("name", "N/A")),
    ])

def _s108():
    import requests
    user = _ask("Reddit username", "🔴")
    r = requests.get(f"https://www.reddit.com/user/{user}/about.json", timeout=8, headers={"User-Agent": "SonyGo/9.0"})
    if r.status_code != 200:
        print(_notify("err", "User not found"))
        return
    d = r.json().get("data", {})
    _card(f"Reddit — u/{user}", [
        ("Karma", str(d.get("total_karma", 0))),
        ("Created", datetime.fromtimestamp(d.get("created_utc", 0)).strftime("%Y-%m-%d")),
        ("Verified", str(d.get("verified", False))),
    ])

def _s109():
    email = _ask("Email", "👤").strip().lower()
    h = hashlib.md5(email.encode()).hexdigest()
    _card("Gravatar", [
        ("MD5", h),
        ("Avatar", f"https://www.gravatar.com/avatar/{h}?s=200"),
        ("Profile", f"https://www.gravatar.com/{h}"),
    ])

def _s110():
    import requests
    url = _ask("URL", "📚")
    r = requests.get(f"http://archive.org/wayback/available?url={urllib.parse.quote(url)}", timeout=10)
    d = r.json().get("archived_snapshots", {}).get("closest", {})
    if d:
        _card("Wayback Machine", [("Available", str(d.get("available"))), ("Date", d.get("timestamp", "?")), ("URL", d.get("url", "?"))])
    else:
        print(_notify("warn", "No snapshots found"))

def _s111():
    email = _ask("Email", "📧")
    valid = re.fullmatch(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", email) is not None
    domain = email.split("@")[-1] if "@" in email else ""
    print(_notify("ok" if valid else "err", "Valid format" if valid else "Invalid format"))
    _card("Email Check", [("Domain", domain or "N/A"), ("Format", "Valid" if valid else "Invalid")])

def _s112():
    domain = _ask("Domain", "📬")
    import requests
    try:
        d = requests.get(f"https://dns.google/resolve?name={domain}&type=MX", timeout=8).json()
        answers = d.get("Answer", [])
        rows = [(f"MX {i+1}", a.get("data", "?")) for i, a in enumerate(answers)]
        _card(f"MX — {domain}", rows or [("MX", "No records")])
    except Exception as e:
        print(_notify("err", str(e)))

def _s113():
    bases = ["shadow", "cyber", "ghost", "neo", "dark", "zero", "phantom", "nova", "hex", "byte"]
    count = min(15, max(1, _safe_int(_ask("How many") or "8", 8)))
    names = []
    for _ in range(count):
        base = random.choice(bases)
        suffix = "".join(random.choices(string.digits, k=random.randint(2, 4)))
        names.append(base + suffix)
    _card("Usernames", [(str(i+1), n) for i, n in enumerate(names)])

def _s114():
    query = _ask("Search term", "📋")
    import requests
    try:
        r = requests.get(f"https://psbdmp.ws/api/v3/search/{urllib.parse.quote(query)}", timeout=10)
        results = r.json() if r.status_code == 200 else []
        if isinstance(results, list) and results:
            _card(f"Pastebin — {len(results)} hits", [(r.get("id", "?"), (r.get("title") or "untitled")[:50]) for r in results[:15]])
        else:
            print(_notify("warn", "No results or API unavailable"))
    except Exception as e:
        print(_notify("err", str(e)))

def _s115():
    import requests
    email = _ask("Email", "🔓")
    try:
        r = requests.get(f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}", timeout=8, headers={"User-Agent": "SonyGo-OSINT"})
        if r.status_code == 200:
            breaches = r.json()
            _card(f"Pwned — {len(breaches)} breaches", [(b.get("Name", "?"), b.get("BreachDate", "?")) for b in breaches[:10]])
        elif r.status_code == 404:
            print(_notify("ok", "No breaches found"))
        else:
            print(_notify("warn", f"HIBP returned HTTP {r.status_code}"))
    except Exception as e:
        print(_notify("err", str(e)))

SOCIAL_HANDLERS = {f"{i}": globals()[f"_s{i}"] for i in range(106, 116)}

def run_social_feature(opt):
    _run_tab(opt, SOCIAL_TITLES, "SOCIAL", SOCIAL_HANDLERS)

# ── ADVANCED 116-125 ──────────────────────────────────────────
ADVANCED_TITLES = {
    "116": ("LAN Host Discovery", "📡"), "117": ("DNS Propagation", "🌍"), "118": ("ASN Lookup", "🏢"),
    "119": ("SPF Record Check", "📧"), "120": ("DMARC Checker", "🛡️"), "121": ("Wordlist Builder", "📖"),
    "122": ("HTTP/2 Check", "⚡"), "123": ("TLS Version Check", "🔒"), "124": ("CIDR Calculator", "🔢"),
    "125": ("Public IP Info", "🌐"),
}

def advanced_features():
    return _panel(12, [
        ("116", "📡", "LAN Host Discovery", "Ping sweep local /24 subnet"),
        ("117", "🌍", "DNS Propagation", "Compare DNS across resolvers"),
        ("118", "🏢", "ASN Lookup", "ASN, org, and network info"),
        ("119", "📧", "SPF Record Check", "Parse SPF TXT records"),
        ("120", "🛡️", "DMARC Checker", "Parse DMARC policy"),
        ("121", "📖", "Wordlist Builder", "Generate custom wordlists"),
        ("122", "⚡", "HTTP/2 Check", "Detect HTTP/2 support"),
        ("123", "🔒", "TLS Version Check", "Probe TLS 1.2/1.3 support"),
        ("124", "🔢", "CIDR Calculator", "Network range from CIDR"),
        ("125", "🌐", "Public IP Info", "Full geo/ISP report"),
    ])

def _local_subnet():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ".".join(ip.split(".")[:3])
    except Exception:
        return "192.168.1"

def _a116():
    import subprocess
    from concurrent.futures import ThreadPoolExecutor, as_completed
    base = _ask("Subnet base (blank=auto)", "📡") or _local_subnet()
    print(_notify("info", f"Threaded ping sweep on {base}.0/24..."))
    alive = []
    win = platform.system() == "Windows"

    def ping_host(i):
        ip = f"{base}.{i}"
        cmd = ["ping", "-n", "1", "-w", "200", ip] if win else ["ping", "-c", "1", "-W", "1", ip]
        try:
            proc = subprocess.run(cmd, capture_output=True, timeout=2)
            if proc.returncode == 0:
                return ip
        except Exception:
            pass
        return None

    with ThreadPoolExecutor(max_workers=50) as pool:
        futures = [pool.submit(ping_host, i) for i in range(1, 255)]
        for future in as_completed(futures):
            ip = future.result()
            if ip:
                alive.append(ip)
                print(_notify("ok", ip))
    alive.sort(key=lambda x: int(x.rsplit(".", 1)[-1]))
    _card("LAN Scan", [("Subnet", base + ".0/24"), ("Alive", str(len(alive))), ("Hosts", ", ".join(alive[:20]) or "None")])

def _a117():
    domain = _ask("Domain", "🌍")
    import requests
    resolvers = ["8.8.8.8", "1.1.1.1", "9.9.9.9", "208.67.222.222"]
    rows = []
    for ns in resolvers:
        try:
            d = requests.get(f"https://dns.google/resolve?name={domain}&type=A", timeout=6).json()
            ans = ", ".join(a.get("data", "?") for a in d.get("Answer", [])[:3]) or "No A record"
            rows.append((ns, ans))
        except Exception as e:
            rows.append((ns, str(e)))
    _card(f"DNS — {domain}", rows)

def _a118():
    ip = _ask("IP address", "🏢")
    import requests
    d = requests.get(f"http://ip-api.com/json/{ip}?fields=status,as,org,isp,country,city", timeout=8).json()
    if d.get("status") == "fail":
        print(_notify("err", "Lookup failed"))
        return
    _card("ASN Lookup", [("ASN", d.get("as", "?")), ("Org", d.get("org", "?")), ("ISP", d.get("isp", "?")), ("Location", f"{d.get('city')}, {d.get('country')}")])

def _a119():
    domain = _ask("Domain", "📧")
    import requests
    d = requests.get(f"https://dns.google/resolve?name={domain}&type=TXT", timeout=8).json()
    spf = [a.get("data", "").strip('"') for a in d.get("Answer", []) if "spf1" in a.get("data", "").lower()]
    _card("SPF Records", [(str(i+1), s[:70]) for i, s in enumerate(spf)] or [("SPF", "Not found")])

def _a120():
    domain = _ask("Domain", "🛡️")
    import requests
    d = requests.get(f"https://dns.google/resolve?name=_dmarc.{domain}&type=TXT", timeout=8).json()
    dmarc = [a.get("data", "").strip('"') for a in d.get("Answer", [])]
    _card("DMARC", [(str(i+1), r[:80]) for i, r in enumerate(dmarc)] or [("DMARC", "Not found")])

def _a121():
    charset = _ask("Charset (blank=lower+digits)", "📖") or (string.ascii_lowercase + string.digits)
    min_l = _safe_int(_ask("Min length") or "4", 4)
    max_l = _safe_int(_ask("Max length") or "6", 6)
    count = min(500, max(10, _safe_int(_ask("Count") or "100", 100)))
    words = set()
    while len(words) < count:
        length = random.randint(min_l, max_l)
        words.add("".join(random.choices(charset, k=length)))
    path = "wordlist.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(words)))
    print(_notify("ok", f"Saved {len(words)} words to {path}"))

def _a122():
    host = _ask("Host", "⚡").replace("https://", "").split("/")[0]
    import ssl
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=8) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                alpn = ssock.selected_alpn_protocol()
                _card("HTTP/2", [("Host", host), ("ALPN", alpn or "http/1.1"), ("HTTP/2", "Yes" if alpn == "h2" else "No")])
    except Exception as e:
        print(_notify("err", str(e)))

def _a123():
    host = _ask("Host", "🔒").replace("https://", "").split("/")[0]
    import ssl
    rows = []
    for proto in [ssl.TLSVersion.TLSv1_2, ssl.TLSVersion.TLSv1_3]:
        try:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.minimum_version = proto
            ctx.maximum_version = proto
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            with socket.create_connection((host, 443), timeout=6) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                    rows.append((proto.name, "Supported"))
        except Exception:
            rows.append((proto.name, "Not supported"))
    _card(f"TLS — {host}", rows)

def _a124():
    cidr = _ask("CIDR (e.g. 192.168.1.0/24)", "🔢")
    import ipaddress
    try:
        net = ipaddress.ip_network(cidr, strict=False)
        _card("CIDR", [
            ("Network", str(net.network_address)), ("Broadcast", str(net.broadcast_address)),
            ("Netmask", str(net.netmask)), ("Hosts", str(net.num_addresses - 2)),
            ("Range", f"{net.network_address + 1} - {net.broadcast_address - 1}"),
        ])
    except ValueError as e:
        print(_notify("err", str(e)))

def _a125():
    import requests
    d = requests.get("http://ip-api.com/json/?fields=status,query,country,regionName,city,zip,lat,lon,timezone,isp,org,as,proxy,hosting", timeout=10).json()
    if d.get("status") != "success":
        print(_notify("err", "Lookup failed"))
        return
    _card("Your Public IP", [
        ("IP", d.get("query", "?")), ("Location", f"{d.get('city')}, {d.get('regionName')}, {d.get('country')}"),
        ("ISP", d.get("isp", "?")), ("Org", d.get("org", "?")), ("ASN", d.get("as", "?")),
        ("Timezone", d.get("timezone", "?")), ("Proxy/VPN", "Yes" if d.get("proxy") else "No"),
        ("Maps", f"https://www.google.com/maps?q={d.get('lat')},{d.get('lon')}"),
    ])

ADVANCED_HANDLERS = {f"{i}": globals()[f"_a{i}"] for i in range(116, 126)}

def run_advanced_feature(opt):
    _run_tab(opt, ADVANCED_TITLES, "ADVANCED", ADVANCED_HANDLERS)

EXTENDED_PAGES = [
    {"name": "CRYPTO", "features": crypto_features, "run": run_crypto_feature},
    {"name": "WEB", "features": web_features, "run": run_web_feature},
    {"name": "FORENSICS", "features": forensics_features, "run": run_forensics_feature},
    {"name": "SOCIAL", "features": social_features, "run": run_social_feature},
    {"name": "ADVANCED", "features": advanced_features, "run": run_advanced_feature},
]
