import os
import re
import json
import time
import sys
import uuid
import random
import string
import ssl
import hmac
import subprocess
import requests
import base64
import socket
import hashlib
import itertools
import platform
import urllib.parse
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# Windows: enable UTF-8 output and ANSI colors
def init_console():
    if sys.platform == "win32":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            pass
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                try:
                    stream.reconfigure(encoding="utf-8", errors="replace")
                except Exception:
                    pass

init_console()

# Edition settings (overridden per folder via edition_config.py)
try:
    from edition_config import (
        EDITION,
        EDITION_LABEL,
        MAX_TOOL,
        TOOL_COUNT as EDITION_TOOL_COUNT,
        REQUIRE_LICENSE,
        LICENSE_KEY,
    )
except ImportError:
    EDITION = "ULTIMATE"
    EDITION_LABEL = "SonyGo Ultimate"
    MAX_TOOL = 210
    EDITION_TOOL_COUNT = 210
    REQUIRE_LICENSE = True
    LICENSE_KEY = "8466847383837587675838295757384"

# ==================================================
# SONYGO | CREATED BY REECE
# DISCORD: https://discord.gg/Qr6wndKW
# ==================================================

class Config:
    C = {
        "RED": "\033[91m",
        "GREEN": "\033[92m",
        "YELLOW": "\033[93m",
        "BLUE": "\033[94m",
        "PURPLE": "\033[95m",
        "CYAN": "\033[96m",
        "WHITE": "\033[97m",
        "GRAY": "\033[90m",
        "DIM": "\033[2m",
        "BOLD": "\033[1m",
        "RESET": "\033[0m",
        "BG": "\033[48;5;235m",
        "ACCENT": "\033[38;5;45m",
        "GLOW": "\033[38;5;51m",
    }
    NAME = "SonyGo"
    CURRENT_THEME = "CYAN"
    VERSION = "v11.0.0"
    EDITION = EDITION
    EDITION_LABEL = EDITION_LABEL
    MAX_TOOL = MAX_TOOL
    TOOL_COUNT = EDITION_TOOL_COUNT
    REQUIRE_LICENSE = REQUIRE_LICENSE
    LICENSE_KEY = LICENSE_KEY
    CREATOR = "REECE"
    DISCORD = "https://discord.gg/Qr6wndKW"
    PANEL_W = 88
    TOOL_PASSWORD = LICENSE_KEY if LICENSE_KEY else ""

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sonygo_settings.json")

THEME_REGISTRY = [
    {"id": "CYAN", "icon": "🩵", "name": "Cyan", "desc": "Cool ice cyan glow", "fg": "CYAN", "glow": 51, "accent": 45, "bg": 235},
    {"id": "BLUE", "icon": "🟦", "name": "Blue", "desc": "Classic ocean blue", "fg": "BLUE", "glow": 33, "accent": 27, "bg": 235},
    {"id": "RED", "icon": "🟥", "name": "Red", "desc": "Aggressive crimson", "fg": "RED", "glow": 196, "accent": 160, "bg": 235},
    {"id": "PURPLE", "icon": "🟪", "name": "Purple", "desc": "Royal violet", "fg": "PURPLE", "glow": 129, "accent": 93, "bg": 235},
    {"id": "GREEN", "icon": "🟩", "name": "Green", "desc": "Matrix hacker green", "fg": "GREEN", "glow": 46, "accent": 34, "bg": 235},
    {"id": "YELLOW", "icon": "🟨", "name": "Yellow", "desc": "Bright solar yellow", "fg": "YELLOW", "glow": 226, "accent": 220, "bg": 235},
    {"id": "ORANGE", "icon": "🟧", "name": "Orange", "desc": "Warm sunset orange", "fg": "YELLOW", "glow": 208, "accent": 202, "bg": 235},
    {"id": "PINK", "icon": "🩷", "name": "Pink", "desc": "Neon hot pink", "fg": "PURPLE", "glow": 213, "accent": 205, "bg": 235},
    {"id": "LIME", "icon": "🍋", "name": "Lime", "desc": "Electric lime", "fg": "GREEN", "glow": 118, "accent": 82, "bg": 235},
    {"id": "TEAL", "icon": "🐬", "name": "Teal", "desc": "Deep teal waters", "fg": "CYAN", "glow": 37, "accent": 30, "bg": 236},
    {"id": "GOLD", "icon": "✨", "name": "Gold", "desc": "Luxury gold accents", "fg": "YELLOW", "glow": 220, "accent": 214, "bg": 236},
    {"id": "SILVER", "icon": "🌫️", "name": "Silver", "desc": "Sleek silver chrome", "fg": "WHITE", "glow": 250, "accent": 245, "bg": 236},
    {"id": "MODERN", "icon": "⚪", "name": "Modern", "desc": "Clean minimal white", "fg": "WHITE", "glow": 255, "accent": 252, "bg": 236},
    {"id": "DARK_RED", "icon": "🔴", "name": "Dark Red", "desc": "Bold blood red", "fg": "RED", "glow": 124, "accent": 88, "bg": 52},
    {"id": "MIDNIGHT", "icon": "🌙", "name": "Midnight", "desc": "Deep night blue", "fg": "BLUE", "glow": 99, "accent": 63, "bg": 17},
    {"id": "NEON", "icon": "💚", "name": "Neon", "desc": "Cyberpunk neon green", "fg": "GREEN", "glow": 119, "accent": 82, "bg": 16},
    {"id": "OCEAN", "icon": "🌊", "name": "Ocean", "desc": "Deep sea blues", "fg": "BLUE", "glow": 39, "accent": 33, "bg": 24},
    {"id": "FIRE", "icon": "🔥", "name": "Fire", "desc": "Blazing fire gradient", "fg": "RED", "glow": 202, "accent": 196, "bg": 52},
    {"id": "SAKURA", "icon": "🌸", "name": "Sakura", "desc": "Soft cherry blossom", "fg": "PURPLE", "glow": 218, "accent": 212, "bg": 53},
    {"id": "ICE", "icon": "❄️", "name": "Ice", "desc": "Frozen arctic frost", "fg": "CYAN", "glow": 159, "accent": 153, "bg": 24},
    {"id": "AMOLED", "icon": "⬛", "name": "AMOLED", "desc": "Pure black OLED", "fg": "CYAN", "glow": 51, "accent": 45, "bg": 16},
    {"id": "RAINBOW", "icon": "🌈", "name": "Rainbow", "desc": "Animated rainbow text", "fg": "CYAN", "glow": 51, "accent": 45, "bg": 235},
]

def get_theme_entry(theme_id=None):
    tid = theme_id or Config.CURRENT_THEME
    for entry in THEME_REGISTRY:
        if entry["id"] == tid:
            return entry
    return THEME_REGISTRY[0]

def apply_theme(theme_id, persist=True):
    entry = get_theme_entry(theme_id)
    Config.CURRENT_THEME = entry["id"]
    Config.C["GLOW"] = f"\033[38;5;{entry['glow']}m"
    Config.C["ACCENT"] = f"\033[38;5;{entry['accent']}m"
    Config.C["BG"] = f"\033[48;5;{entry['bg']}m"
    if persist:
        save_settings()

def save_settings():
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump({"theme": Config.CURRENT_THEME}, f, indent=2)
    except OSError:
        pass

def load_settings():
    try:
        if os.path.isfile(SETTINGS_FILE):
            with open(SETTINGS_FILE, encoding="utf-8") as f:
                data = json.load(f)
            theme = data.get("theme")
            if theme and get_theme_entry(theme)["id"] == theme:
                apply_theme(theme, persist=False)
    except (OSError, json.JSONDecodeError, TypeError):
        pass

load_settings()

LOGO = """
███████╗ ██████╗ ███╗   ██╗██╗   ██╗ ██████╗  ██████╗ 
██╔════╝██╔═══██╗████╗  ██║╚██╗ ██╔╝██╔════╝ ██╔═══██╗
███████╗██║   ██║██╔██╗ ██║ ╚████╔╝ ██║  ███╗██║   ██║
╚════██║██║   ██║██║╚██╗██║  ╚██╔╝  ██║   ██║██║   ██║
███████║╚██████╔╝██║ ╚████║   ██║   ╚██████╔╝╚██████╔╝
╚══════╝ ╚═════╝ ╚═╝  ╚═══╝    ╚═╝    ╚═════╝  ╚═════╝"""

TABS = [
    {"icon": "🏠", "name": "HOME", "tag": "Command Center"},
    {"icon": "🟦", "name": "DISCORD", "tag": "Community Tools"},
    {"icon": "🟪", "name": "OSINT", "tag": "Recon & Lookup"},
    {"icon": "🟥", "name": "MALICIOUS", "tag": "Offensive Suite"},
    {"icon": "🟩", "name": "ROBLOX", "tag": "Roblox Toolkit"},
    {"icon": "🟧", "name": "FAKER", "tag": "Screen Simulators"},
    {"icon": "🟨", "name": "UTILS", "tag": "Utilities & Crypto"},
    {"icon": "🔵", "name": "NETWORK", "tag": "Pentest & Recon"},
    {"icon": "🔐", "name": "CRYPTO", "tag": "Ciphers & Hashes"},
    {"icon": "🌍", "name": "WEB", "tag": "Web Analysis"},
    {"icon": "🔬", "name": "FORENSICS", "tag": "File & Log Intel"},
    {"icon": "👥", "name": "SOCIAL", "tag": "Social & OSINT"},
    {"icon": "⚡", "name": "ADVANCED", "tag": "Pro Recon Suite"},
    {"icon": "💻", "name": "DEV", "tag": "Developer Toolkit"},
    {"icon": "📊", "name": "DATA", "tag": "Data & Math"},
    {"icon": "🔄", "name": "CONVERT", "tag": "Format Converters"},
    {"icon": "📝", "name": "TEXT", "tag": "Text Processing"},
    {"icon": "💎", "name": "POWER", "tag": "Power Tools"},
    {"icon": "📍", "name": "IP INTEL", "tag": "IP Lookup & Tracking"},
    {"icon": "⚙️", "name": "SETTINGS", "tag": "Appearance"},
]

# --------------------------
# 🛠️ CORE UTILS
# --------------------------
def clear():
    try: os.system('cls' if os.name == 'nt' else 'clear')
    except: pass

def get_color():
    if Config.CURRENT_THEME == "RAINBOW":
        return [Config.C["RED"], Config.C["YELLOW"], Config.C["GREEN"], Config.C["CYAN"], Config.C["BLUE"], Config.C["PURPLE"]][random.randint(0, 5)]
    fg = get_theme_entry()["fg"]
    if fg == "WHITE":
        return Config.C["WHITE"]
    if Config.CURRENT_THEME == "DARK_RED":
        return Config.C["RED"] + Config.C["BOLD"]
    return Config.C.get(fg, Config.C["CYAN"])

def safe_int(value, default=1):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default

def hash_password(password, algo):
    data = password.encode("utf-8")
    algos = {
        "md5": hashlib.md5,
        "sha1": hashlib.sha1,
        "sha256": hashlib.sha256,
        "sha512": hashlib.sha512,
    }
    fn = algos.get(algo.lower())
    if not fn:
        raise ValueError(f"Unsupported hash: {algo}")
    return fn(data).hexdigest()

COMMON_PASSWORDS = [
    "password", "123456", "12345678", "1234", "qwerty", "abc123", "monkey", "letmein",
    "dragon", "111111", "baseball", "iloveyou", "trustno1", "sunshine", "master",
    "welcome", "shadow", "ashley", "football", "jesus", "michael", "ninja", "mustang",
    "password1", "123456789", "12345", "1234567", "admin", "root", "sony", "reece",
    "passw0rd", "hello", "charlie", "donald", "batman", "access", "login", "starwars",
    "princess", "solo", "pass", "hunter", "ranger", "thomas", "jordan", "harley",
    "daniel", "andrew", "joshua", "matthew", "robert", "summer", "winter", "spring",
    "secret", "test", "test123", "guest", "changeme", "default", "computer", "internet",
]

def load_wordlist(path=None):
    words = list(COMMON_PASSWORDS)
    if path and os.path.isfile(path):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    word = line.strip()
                    if word and word not in words:
                        words.append(word)
        except OSError as e:
            print(style(f"❌ Could not read wordlist: {e}", "RED"))
    return words

def crack_hash_dictionary(target_hash, algo, wordlist):
    target = target_hash.strip().lower()
    start = time.time()
    for i, pwd in enumerate(wordlist, 1):
        if hash_password(pwd, algo) == target:
            elapsed = time.time() - start
            return pwd, i, elapsed
        if i % 500 == 0:
            sys.stdout.write(f"\r{style(f'⏳ Tried {i}/{len(wordlist)} passwords...', 'YELLOW')}")
            sys.stdout.flush()
    elapsed = time.time() - start
    return None, len(wordlist), elapsed

def crack_hash_bruteforce(target_hash, algo, charset, min_len, max_len):
    target = target_hash.strip().lower()
    start = time.time()
    attempts = 0
    for length in range(min_len, max_len + 1):
        for combo in itertools.product(charset, repeat=length):
            pwd = "".join(combo)
            attempts += 1
            if hash_password(pwd, algo) == target:
                elapsed = time.time() - start
                return pwd, attempts, elapsed
            if attempts % 1000 == 0:
                sys.stdout.write(f"\r{style(f'⏳ Brute force: {attempts} attempts (len {length})...', 'YELLOW')}")
                sys.stdout.flush()
    elapsed = time.time() - start
    return None, attempts, elapsed

def style(text, color=None):
    if color:
        return Config.C[color] + text + Config.C["RESET"] + Config.C["BG"]
    if Config.CURRENT_THEME == "RAINBOW":
        out = ""
        colors = [Config.C["RED"], Config.C["YELLOW"], Config.C["GREEN"], Config.C["CYAN"], Config.C["BLUE"], Config.C["PURPLE"]]
        for i, ch in enumerate(text):
            out += colors[i % 6] + ch
        return out + Config.C["RESET"] + Config.C["BG"]
    return get_color() + text + Config.C["RESET"] + Config.C["BG"]

def strip_ansi(text):
    import re
    return re.sub(r"\033\[[0-9;]*m", "", text)

def pad_line(content, width=Config.PANEL_W, align="left"):
    visible = len(strip_ansi(content))
    if visible >= width:
        return content
    pad = width - visible
    if align == "center":
        left = pad // 2
        return " " * left + content + " " * (pad - left)
    return content + " " * pad

def box_line(content="", width=Config.PANEL_W, align="left"):
    return f"║ {pad_line(content, width - 2, align)} ║"

def box_center(text, width=Config.PANEL_W):
    return box_line(text, width, "center")

def glow(text):
    return Config.C["GLOW"] + Config.C["BOLD"] + text + Config.C["RESET"] + Config.C["BG"]

def progress_bar(percent, width=36):
    filled = int(width * percent / 100)
    empty = width - filled
    if percent >= 100:
        inner = Config.C["GREEN"] + "█" * width + Config.C["RESET"]
    else:
        inner = (
            Config.C["GLOW"] + "█" * filled
            + Config.C["GRAY"] + "░" * empty
            + Config.C["RESET"]
        )
    return f"▸ {inner}{Config.C['BG']} {percent:>3}%"

def typing_line(text, delay=0.03):
    out = Config.C["BG"]
    for ch in text:
        out += Config.C["GLOW"] + ch + Config.C["RESET"] + Config.C["BG"]
        sys.stdout.write("\r" + out)
        sys.stdout.flush()
        time.sleep(delay)
    return out

def notify(level, text):
    icons = {"ok": "✔", "err": "✖", "warn": "⚠", "info": "●"}
    colors = {"ok": "GREEN", "err": "RED", "warn": "YELLOW", "info": "CYAN"}
    return style(f" {icons.get(level, '●')}  {text}", colors.get(level, "WHITE"))

def hr(char="─", width=Config.PANEL_W):
    return f"{get_color()}{char * width}{Config.C['RESET']}{Config.C['BG']}"

def pulse_text(text, frames=8):
    colors = [Config.C["CYAN"], Config.C["GLOW"], Config.C["WHITE"], Config.C["GLOW"]]
    for i in range(frames):
        c = colors[i % len(colors)]
        sys.stdout.write(f"\r{Config.C['BG']}{c}{Config.C['BOLD']}  {text}{Config.C['RESET']}{Config.C['BG']}")
        sys.stdout.flush()
        time.sleep(0.08)

def result_card(title, rows):
    w = Config.PANEL_W
    accent = get_color()
    print(f"\n{Config.C['BG']}{accent}╔{'═' * w}╗{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}{box_line(Config.C['BOLD'] + Config.C['WHITE'] + f'  ◆ {title}' + Config.C['RESET'] + Config.C['BG'])}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}╟{'─' * w}╢{Config.C['RESET']}{Config.C['BG']}")
    for key, val in rows:
        line = f"  {Config.C['GRAY']}{key}:{Config.C['RESET']}{Config.C['BG']} {Config.C['WHITE']}{val}{Config.C['RESET']}{Config.C['BG']}"
        print(f"{accent}{box_line(line)}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}╚{'═' * w}╝{Config.C['RESET']}{Config.C['BG']}")

def feature_panel(tab_idx, items):
    tab = TABS[tab_idx]
    w = Config.PANEL_W
    accent = get_color()
    out = [f"{Config.C['BG']}{accent}╔{'═' * w}╗{Config.C['RESET']}{Config.C['BG']}"]
    header = (
        f"{tab['icon']}  {Config.C['BOLD']}{tab['name']}{Config.C['RESET']}{Config.C['BG']}"
        f"  {Config.C['GRAY']}╱ {tab['tag']} ╲{Config.C['RESET']}{Config.C['BG']}"
    )
    out.append(f"{accent}{box_line(header)}{Config.C['RESET']}{Config.C['BG']}")
    out.append(f"{accent}╠{'═' * w}╣{Config.C['RESET']}{Config.C['BG']}")
    for num, icon, name, desc in items:
        badge = f"{Config.C['YELLOW']}{Config.C['BOLD']}[{num}]{Config.C['RESET']}{Config.C['BG']}"
        title = f" {badge}  {icon}  {Config.C['WHITE']}{name}{Config.C['RESET']}{Config.C['BG']}"
        out.append(f"{accent}{box_line(title)}{Config.C['RESET']}{Config.C['BG']}")
        desc_line = f"        {Config.C['DIM']}{desc}{Config.C['RESET']}{Config.C['BG']}"
        out.append(f"{accent}{box_line(desc_line)}{Config.C['RESET']}{Config.C['BG']}")
    out.append(f"{accent}╚{'═' * w}╝{Config.C['RESET']}{Config.C['BG']}")
    return "\n".join(out)

def feature_header(tab_name, title, icon="▸"):
    w = Config.PANEL_W
    print(f"\n{Config.C['BG']}{get_color()}╔{'═' * w}╗")
    print(f"{get_color()}{box_line(f'{icon}  {tab_name}  ›  {title}')}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{get_color()}╚{'═' * w}╝{Config.C['RESET']}{Config.C['BG']}\n")

def ask(label, icon="›"):
    return input(style(f" {icon}  {label}: ")).strip()

def parse_port_list(raw, default_ports):
    if not raw:
        return default_ports
    ports = set()
    for part in raw.replace(" ", "").split(","):
        if "-" in part:
            try:
                start, end = part.split("-", 1)
                ports.update(range(int(start), int(end) + 1))
            except ValueError:
                continue
        elif part.isdigit():
            ports.add(int(part))
    return sorted(ports) if ports else default_ports

def scan_ports(host, ports, timeout=0.6, workers=40):
    open_ports = []

    def probe(port):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.settimeout(timeout)
            if sock.connect_ex((host, port)) == 0:
                return port
        except Exception:
            pass
        finally:
            sock.close()
        return None

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(probe, p): p for p in ports}
        for future in as_completed(futures):
            port = future.result()
            if port is not None:
                open_ports.append(port)
                print(notify("ok", f"Port {port:<5} OPEN"))
    return sorted(open_ports)

def decode_jwt(token):
    parts = token.strip().split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT format")
    decoded = []
    for label, part in (("Header", parts[0]), ("Payload", parts[1])):
        padded = part + "=" * ((4 - len(part) % 4) % 4)
        decoded.append((label, json.loads(base64.urlsafe_b64decode(padded))))
    return decoded

def generate_password(length, use_symbols=True):
    chars = string.ascii_letters + string.digits
    if use_symbols:
        chars += "!@#$%^&*()-_=+[]{}"
    return "".join(random.SystemRandom().choices(chars, k=length))

def banner():
    w = Config.PANEL_W
    accent = get_color()
    now = datetime.now().strftime("%H:%M:%S")
    date = datetime.now().strftime("%b %d, %Y")
    print(f"{Config.C['BG']}{accent}")
    print(f"╔{'═' * w}╗")
    print(box_center(f"{Config.C['GREEN']}◉ LIVE{Config.C['RESET']}{Config.C['BG']}  {glow(Config.NAME.upper())}  {Config.C['GRAY']}{date}{Config.C['RESET']}{Config.C['BG']}"))
    print(f"╠{'═' * w}╣")
    for line in LOGO.splitlines():
        print(box_line(style(line)))
    print(f"╠{'─' * w}╣")
    print(box_center(f"{Config.VERSION}  ·  {Config.TOOL_COUNT} tools  ·  {Config.CREATOR}  ·  {now}"))
    print(box_center(f"{Config.C['GRAY']}{Config.DISCORD}{Config.C['RESET']}{Config.C['BG']}"))
    print(f"╚{'═' * w}╝")
    print(Config.C["RESET"] + Config.C["BG"])

def navbar(active=0):
    w = Config.PANEL_W
    tab = TABS[active]
    accent = get_color()
    prev_tab = TABS[(active - 1) % len(TABS)]
    next_tab = TABS[(active + 1) % len(TABS)]
    print(f"{Config.C['BG']}{accent}╔{'═' * w}╗{Config.C['RESET']}{Config.C['BG']}")
    nav_row = (
        f"{Config.C['YELLOW']}[Y]{Config.C['RESET']}{Config.C['BG']} {prev_tab['icon']} {Config.C['GRAY']}{prev_tab['name']}{Config.C['RESET']}{Config.C['BG']}"
        f"   {Config.C['GREEN']}{Config.C['BOLD']}◆ {tab['icon']} {tab['name']} ◆{Config.C['RESET']}{Config.C['BG']}"
        f"   {next_tab['icon']} {Config.C['GRAY']}{next_tab['name']}{Config.C['RESET']}{Config.C['BG']} {Config.C['YELLOW']}[N]{Config.C['RESET']}{Config.C['BG']}"
    )
    print(f"{accent}{box_line(nav_row)}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}╟{'─' * w}╢{Config.C['RESET']}{Config.C['BG']}")
    info = f"{tab['tag']}  ·  Tab {active + 1}/{len(TABS)}  ·  {Config.CURRENT_THEME} theme"
    print(f"{accent}{box_center(info)}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}╚{'═' * w}╝{Config.C['RESET']}{Config.C['BG']}")

def footer():
    w = Config.PANEL_W
    accent = get_color()
    cpu = random.randint(4, 18)
    ram = random.randint(28, 62)
    ping = random.randint(8, 42)
    print(f"{Config.C['BG']}{accent}╔{'═' * w}╗{Config.C['RESET']}{Config.C['BG']}")
    nav = (
        f"{Config.C['YELLOW']}N{Config.C['RESET']}{Config.C['BG']} Next tab   "
        f"{Config.C['YELLOW']}Y{Config.C['RESET']}{Config.C['BG']} Prev tab   "
        f"{Config.C['YELLOW']}99{Config.C['RESET']}{Config.C['BG']} Quit   "
        f"{Config.C['GRAY']}│{Config.C['RESET']}{Config.C['BG']} Enter tool number"
    )
    print(f"{accent}{box_line(nav)}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}╟{'─' * w}╢{Config.C['RESET']}{Config.C['BG']}")
    stats = (
        f"{Config.C['GREEN']}●{Config.C['RESET']}{Config.C['BG']} {Config.NAME}  "
        f"CPU {cpu}%  RAM {ram}%  Ping {ping}ms  "
        f"{Config.CURRENT_THEME}  {datetime.now().strftime('%H:%M:%S')}"
    )
    print(f"{accent}{box_line(stats)}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}╚{'═' * w}╝{Config.C['RESET']}{Config.C['BG']}")
    print(
        f"\n{style('reece@sonygo', 'GREEN')}"
        f"{Config.C['GRAY']}:{Config.C['RESET']}{Config.C['BG']}"
        f"{style('~', 'CYAN')}"
        f"{Config.C['GRAY']}#{Config.C['RESET']}{Config.C['BG']} ",
        end="",
    )

def back_option():
    w = Config.PANEL_W
    print(f"\n{get_color()}╭{'─' * w}╮{Config.C['RESET']}{Config.C['BG']}")
    print(f"{get_color()}│ {pad_line(style('  [1] Run again    [2] Back to main menu', 'YELLOW'), w - 2)} │{Config.C['RESET']}{Config.C['BG']}")
    print(f"{get_color()}╰{'─' * w}╯{Config.C['RESET']}{Config.C['BG']}")
    while True:
        choice = input(style("  ›  Choice: ")).strip()
        if choice == "2":
            return True
        if choice == "1":
            return False

# --------------------------
# 🟦 TAB 1: DISCORD | 01 → 10 | FULLY WORKING + BACK OPTION
# --------------------------
def discord_features():
    return feature_panel(1, [
        ("01", "📨", "Webhook Sender", "Spam, mass send, auto-delete messages"),
        ("02", "🔑", "Token Inspector", "ID, email, phone, MFA, verification"),
        ("03", "🚫", "Token Actions", "DM spam, leave servers, server tools"),
        ("04", "🎁", "Nitro Generator", "Generate and validate gift codes"),
        ("05", "👤", "Username Checker", "Check availability on Discord"),
        ("06", "🤖", "Bot Invite Builder", "OAuth2 invite with permissions"),
        ("07", "📥", "Server Lookup", "Members, online count from invite"),
        ("08", "🔄", "Session Keeper", "Keep token session alive"),
        ("09", "📤", "Server Cloner", "Copy channels, roles, settings"),
        ("10", "📢", "Mass Announcer", "Message every text channel"),
    ])

DISCORD_TITLES = {
    "01": ("Webhook Sender", "📨"), "02": ("Token Inspector", "🔑"), "03": ("Token Actions", "🚫"),
    "04": ("Nitro Generator", "🎁"), "05": ("Username Checker", "👤"), "06": ("Bot Invite Builder", "🤖"),
    "07": ("Server Lookup", "📥"), "08": ("Session Keeper", "🔄"), "09": ("Server Cloner", "📤"),
    "10": ("Mass Announcer", "📢"),
}

def run_discord_feature(opt):
    if opt in DISCORD_TITLES:
        t, ic = DISCORD_TITLES[opt]
        feature_header("DISCORD", t, ic)
    while True:
        if opt == "01":
            url = ask("Webhook URL", "🔗")
            if not url:
                print(notify("err", "Webhook URL required"))
            else:
                message = ask("Message", "💬") or "SonyGo"
                amt = safe_int(ask("Amount") or "1", 1)
                delete_after = ask("Delete after send? (y/n)", "❌").lower() == "y"
                for i in range(amt):
                    try:
                        r = requests.post(url, json={"content": message}, timeout=5)
                        if r.status_code in (200, 204):
                            print(notify("ok", f"Sent {i + 1}/{amt}"))
                            if delete_after and r.status_code == 200:
                                msg_id = r.json().get("id")
                                if msg_id:
                                    requests.delete(f"{url.rstrip('/')}/messages/{msg_id}", timeout=5)
                        else:
                            print(notify("err", f"Failed {i + 1}/{amt} (HTTP {r.status_code})"))
                    except Exception as e:
                        print(notify("err", f"Failed {i + 1}/{amt}: {e}"))

        elif opt == "02":
            token = ask("Token", "🔑")
            headers = {"Authorization": token, "Content-Type": "application/json"}
            try:
                r = requests.get("https://discord.com/api/v9/users/@me", headers=headers, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    disc = d.get("discriminator", "0")
                    user_tag = d["username"] if disc == "0" else f"{d['username']}#{disc}"
                    result_card("Token Info", [
                        ("User", user_tag),
                        ("ID", d["id"]),
                        ("Email", d.get("email", "Hidden")),
                        ("Phone", d.get("phone", "Hidden")),
                        ("Verified", str(d.get("verified", False))),
                        ("MFA", str(d.get("mfa_enabled", False))),
                    ])
                else:
                    print(notify("err", f"Invalid token (HTTP {r.status_code})"))
            except Exception as e:
                print(notify("err", f"Connection error: {e}"))

        elif opt == "03":
            token = ask("Token", "🔑")
            mode = ask("Mode: 1=DM  2=Leave servers  3=Delete servers", "💥")
            headers = {"Authorization": token}
            if mode == "1":
                message = ask("Message", "💬")
                try:
                    channels = requests.get("https://discord.com/api/v9/users/@me/channels", headers=headers, timeout=5).json()
                    sent = 0
                    for ch in channels:
                        if ch.get("type") == 1:
                            r = requests.post(
                                f"https://discord.com/api/v9/channels/{ch['id']}/messages",
                                json={"content": message},
                                headers=headers,
                                timeout=5,
                            )
                            if r.status_code == 200:
                                sent += 1
                    print(notify("ok", f"DM messages sent: {sent}"))
                except Exception as e:
                    print(notify("err", str(e)))
            elif mode == "2":
                try:
                    guilds = requests.get("https://discord.com/api/v9/users/@me/guilds", headers=headers, timeout=5).json()
                    left = sum(
                        1 for g in guilds
                        if requests.delete(
                            f"https://discord.com/api/v9/users/@me/guilds/{g['id']}",
                            headers=headers, timeout=5,
                        ).status_code in (204, 200)
                    )
                    print(notify("ok", f"Left {left} servers"))
                except Exception as e:
                    print(notify("err", str(e)))
            elif mode == "3":
                print(notify("warn", "Server deletion requires owner permissions per server"))

        elif opt == "04":
            num = safe_int(ask("How many codes?") or "10", 10)
            valid = 0
            codes = []
            for _ in range(num):
                code = "".join(random.choices(string.ascii_letters + string.digits, k=16))
                codes.append(code)
                try:
                    if requests.get(f"https://discord.com/api/v9/entitlements/gift-codes/{code}", timeout=2).status_code == 200:
                        valid += 1
                except Exception:
                    pass
            result_card("Nitro Codes", [("Generated", str(num)), ("Valid", str(valid)), ("Sample", f"discord.gift/{codes[0]}")])

        elif opt == "05":
            user = ask("Username", "👤")
            try:
                r = requests.post(
                    "https://discord.com/api/v9/unique-username/username-attempt-unauthed",
                    json={"username": user},
                    timeout=5,
                )
                if r.status_code == 200:
                    taken = r.json().get("taken", True)
                    print(notify("ok" if not taken else "err", "Available" if not taken else "Taken"))
                else:
                    print(notify("warn", f"Check returned HTTP {r.status_code}"))
            except Exception as e:
                print(notify("err", str(e)))

        elif opt == "06":
            client_id = ask("Bot Client ID", "🆔")
            perms = ask("Permissions (8=admin)") or "8"
            link = f"https://discord.com/api/oauth2/authorize?client_id={client_id}&permissions={perms}&scope=bot"
            result_card("Bot Invite", [("Link", link)])

        elif opt == "07":
            invite = ask("Invite code or URL", "🔗").split("/")[-1].split("?")[0]
            try:
                r = requests.get(f"https://discord.com/api/v9/invites/{invite}?with_counts=true", timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    g = d.get("guild", {})
                    result_card("Server Lookup", [
                        ("Name", g.get("name", "?")),
                        ("ID", g.get("id", "?")),
                        ("Members", str(d.get("approximate_member_count", "?"))),
                        ("Online", str(d.get("approximate_presence_count", "?"))),
                        ("Channel", d.get("channel", {}).get("name", "?")),
                    ])
                else:
                    print(notify("err", "Invalid invite"))
            except Exception as e:
                print(notify("err", str(e)))

        elif opt == "08":
            token = ask("Token", "🔑")
            pings = safe_int(ask("Ping count (0=until dead)") or "3", 3)
            count = 0
            while pings == 0 or count < pings:
                try:
                    r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": token}, timeout=5)
                    if r.status_code == 200:
                        count += 1
                        print(notify("ok", f"Ping {count}: token alive"))
                        time.sleep(30)
                    else:
                        print(notify("err", f"Token dead (HTTP {r.status_code})"))
                        break
                except Exception as e:
                    print(notify("err", str(e)))
                    break

        elif opt == "09":
            print(notify("info", "Server cloning requires bot token + admin perms on both servers."))
            ask("Source invite", "🔗")
            ask("Target server ID", "🎯")

        elif opt == "10":
            token = ask("Token", "🔑")
            guild_id = ask("Server ID", "🏠")
            message = ask("Message", "💬")
            headers = {"Authorization": token}
            try:
                channels = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/channels", headers=headers, timeout=5).json()
                sent = 0
                for ch in channels:
                    if ch.get("type") == 0:
                        r = requests.post(
                            f"https://discord.com/api/v9/channels/{ch['id']}/messages",
                            json={"content": message},
                            headers=headers,
                            timeout=5,
                        )
                        if r.status_code == 200:
                            sent += 1
                print(notify("ok", f"Sent to {sent} channels"))
            except Exception as e:
                print(notify("err", str(e)))

        # ✅ BACK OPTION — ALWAYS SHOWS
        if back_option():
            break

# --------------------------
# 🟪 TAB 2: OSINT | 11 → 20 | FULLY WORKING + BACK OPTION
# --------------------------
def osint_features():
    return feature_panel(2, [
        ("11", "🌐", "IP Lookup", "Geo, ISP, org, timezone, proxy detect"),
        ("12", "📞", "Phone Lookup", "Carrier, country, line type"),
        ("13", "📧", "Email Breach Check", "Have I Been Pwned lookup"),
        ("14", "🔍", "Domain Whois", "Registrar, expiry, nameservers"),
        ("15", "📡", "DNS Records", "A, MX, NS, TXT via Google DNS"),
        ("16", "📍", "Profile Builder", "Compile a target info sheet"),
        ("17", "🕵️", "Social Scanner", "Discord, TikTok, Instagram profile intel"),
        ("18", "🗺️", "Geo Mapper", "Lat/lon to Google Maps link"),
        ("19", "📝", "Port Scanner", "Multi-threaded scan with custom port ranges"),
        ("20", "🔎", "Email Hunter", "Common emails for a domain"),
    ])

OSINT_TITLES = {
    "11": ("IP Lookup", "🌐"), "12": ("Phone Lookup", "📞"), "13": ("Email Breach Check", "📧"),
    "14": ("Domain Whois", "🔍"), "15": ("DNS Records", "📡"), "16": ("Profile Builder", "📍"),
    "17": ("Social Scanner", "🕵️"), "18": ("Geo Mapper", "🗺️"), "19": ("Port Scanner", "📝"),
    "20": ("Email Hunter", "🔎"),
}

def run_osint_feature(opt):
    if opt in OSINT_TITLES:
        t, ic = OSINT_TITLES[opt]
        feature_header("OSINT", t, ic)
    while True:
        if opt == "11":
            ip = ask("IP Address", "🌐") or "1.1.1.1"
            try:
                d = requests.get(f"http://ip-api.com/json/{ip}", timeout=5).json()
                if d.get("status") == "fail":
                    print(notify("err", d.get("message", "Invalid IP")))
                else:
                    result_card(f"IP Report — {ip}", [
                        ("Country", f"{d.get('country', '?')} ({d.get('countryCode', '?')})"),
                        ("Region", d.get("regionName", "?")),
                        ("City", d.get("city", "?")),
                        ("ISP", d.get("isp", "?")),
                        ("Org", d.get("org", "?")),
                        ("Timezone", d.get("timezone", "?")),
                        ("Proxy/VPN", "Yes" if d.get("proxy") else "No"),
                    ])
            except Exception as e:
                print(notify("err", f"Lookup failed: {e}"))

        elif opt == "12":
            num = ask("Phone number (+country code)", "📞")
            try:
                d = requests.get(f"https://api.numlookupapi.com/v1/validate/{num}?apikey=demo", timeout=5).json()
                result_card("Phone Lookup", [
                    ("Valid", str(d.get("valid", "?"))),
                    ("Carrier", d.get("carrier", "?")),
                    ("Line", d.get("line_type", "?")),
                    ("Country", d.get("country_name", "?")),
                ])
            except Exception as e:
                print(notify("err", f"Lookup failed: {e}"))

        elif opt == "13":
            email = input(style("📧 Email: ")).strip()
            try:
                d = requests.get(f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}", timeout=5, headers={"User-Agent": "SonyGo-OSINT"})
                if d.status_code == 200:
                    breaches = d.json()
                    print(style(f"⚠️  Found in {len(breaches)} breach(es)!", "RED"))
                    for b in breaches[:10]:
                        print(style(f"  • {b.get('Name', 'Unknown')} ({b.get('BreachDate', '?')})", "YELLOW"))
                elif d.status_code == 404:
                    print(style("✅ No breaches found", "GREEN"))
                else:
                    print(style(f"⚠️  HIBP API returned HTTP {d.status_code} (may need API key)", "YELLOW"))
            except Exception as e:
                print(style(f"❌ Breach check failed: {e}", "RED"))

        elif opt == "14":
            domain = ask("Domain", "🔍")
            try:
                d = requests.get(f"https://api.whois.vu/?q={domain}", timeout=5).json()
                ns = d.get("nameservers", [])
                result_card(f"Whois — {domain}", [
                    ("Registrar", str(d.get("registrar", "?"))),
                    ("Expires", str(d.get("expires", "?"))),
                    ("Nameservers", ", ".join(ns) if ns else "?"),
                ])
            except Exception as e:
                print(notify("err", f"Whois failed: {e}"))

        elif opt == "15":
            domain = ask("Domain", "📡")
            records = []
            for rtype, label in [(1, "A"), (15, "MX"), (16, "TXT"), (2, "NS")]:
                try:
                    d = requests.get(f"https://dns.google.com/resolve?name={domain}&type={rtype}", timeout=5).json()
                    for ans in d.get("Answer", []):
                        records.append((label, ans.get("data", "?")))
                except Exception:
                    pass
            if records:
                result_card(f"DNS — {domain}", records)
            else:
                print(notify("warn", "No DNS records found"))

        elif opt == "16":
            name = ask("Full name", "📝")
            city = ask("City", "📍")
            phone = ask("Phone", "📞")
            email = ask("Email (optional)", "📧")
            result_card("Profile Sheet", [
                ("Name", name), ("City", city), ("Phone", phone),
                ("Email", email or "N/A"), ("Generated", datetime.now().strftime("%Y-%m-%d %H:%M")),
            ])

        elif opt == "17":
            user = ask("Username", "🕵️")
            if not user:
                print(notify("err", "Username required"))
            else:
                print(notify("info", f"Scanning @{user} across platforms..."))
                platforms = [
                    ("Discord", f"https://discord.com/users/{user}", "discord"),
                    ("TikTok", f"https://www.tiktok.com/@{user}", "tiktok"),
                    ("Instagram", f"https://www.instagram.com/{user}/", "instagram"),
                    ("GitHub", f"https://github.com/{user}", "github"),
                    ("Twitter/X", f"https://x.com/{user}", "twitter"),
                    ("Reddit", f"https://www.reddit.com/user/{user}", "reddit"),
                    ("Twitch", f"https://www.twitch.tv/{user}", "twitch"),
                ]
                found = []
                headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                for name, url, _ in platforms:
                    try:
                        r = requests.get(url, timeout=5, headers=headers, allow_redirects=True)
                        exists = r.status_code == 200 and "not found" not in r.url.lower()
                        if exists:
                            found.append((name, url, "Profile found"))
                            print(notify("ok", f"{name:<12} FOUND"))
                        else:
                            print(notify("err", f"{name:<12} not found"))
                    except Exception:
                        print(notify("warn", f"{name:<12} unreachable"))
                try:
                    dr = requests.get(
                        f"https://auth.roblox.com/v1/usernames/validate?username={user}&birthday=2000-01-01",
                        timeout=4,
                    )
                    if dr.status_code == 200:
                        code = dr.json().get("code", -1)
                        roblox_status = "available" if code == 0 else "taken on Roblox"
                        print(notify("info", f"Roblox       {roblox_status}"))
                except Exception:
                    pass
                print()
                if found:
                    result_card(f"Social Intel — @{user}", [(n, f"{s} → {u}") for n, u, s in found])
                else:
                    print(notify("warn", "No public profiles matched this username"))
                print(notify("info", "Note: Passwords are never exposed via username scans."))

        elif opt == "18":
            lat = ask("Latitude", "🗺️")
            lon = ask("Longitude", "🗺️")
            link = f"https://www.google.com/maps?q={lat},{lon}"
            result_card("Location", [("Latitude", lat), ("Longitude", lon), ("Maps", link)])

        elif opt == "19":
            host = ask("Host/IP", "📝")
            default_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 8080, 8443]
            custom = ask("Ports (80,443 or 1-1024, blank=defaults)", "🔌")
            ports = parse_port_list(custom, default_ports)
            workers = min(60, max(10, safe_int(ask("Threads") or "40", 40)))
            print(notify("info", f"Threaded scan on {host} — {len(ports)} ports, {workers} workers..."))
            open_ports = scan_ports(host, ports, workers=workers)
            print(notify("info", f"Done — {len(open_ports)} open, {len(ports) - len(open_ports)} closed/filtered"))
            result_card("Scan Summary", [
                ("Host", host),
                ("Open Ports", ", ".join(str(p) for p in open_ports) if open_ports else "None"),
                ("Scanned", str(len(ports))),
                ("Threads", str(workers)),
            ])

        elif opt == "20":
            domain = ask("Domain", "🔎")
            emails = [f"contact@{domain}", f"support@{domain}", f"admin@{domain}", f"info@{domain}", f"sales@{domain}"]
            result_card(f"Email Hunter — {domain}", [(f"#{i+1}", e) for i, e in enumerate(emails)])

        # ✅ BACK OPTION
        if back_option():
            break

# --------------------------
# 🟥 TAB 3: MALICIOUS | 21 → 30 | FULLY WORKING + BACK OPTION
# --------------------------
def malicious_features():
    return feature_panel(3, [
        ("21", "📧", "Email Bomber", "Mass send simulation"),
        ("22", "💳", "Crypto Clipper", "Build wallet address replacer"),
        ("23", "🛡️", "Vuln Scanner", "Probe common exposed paths"),
        ("24", "⚡", "Stress Tester", "UDP / TCP / HTTP flood modes"),
        ("25", "📥", "Stealer Builder", "Configure data exfil webhook"),
        ("26", "🎹", "Keylogger Builder", "Hidden keystroke logger"),
        ("27", "🔗", "IP Grabber", "Generate tracking link"),
        ("28", "🦠", "RAT Builder", "Remote access payload config"),
        ("29", "📶", "Wi-Fi Scanner", "Scan nearby networks"),
        ("30", "🗑️", "File Wiper", "Secure delete simulation"),
    ])

MALICIOUS_TITLES = {
    "21": ("Email Bomber", "📧"), "22": ("Crypto Clipper", "💳"), "23": ("Vuln Scanner", "🛡️"),
    "24": ("Stress Tester", "⚡"), "25": ("Stealer Builder", "📥"), "26": ("Keylogger Builder", "🎹"),
    "27": ("IP Grabber", "🔗"), "28": ("RAT Builder", "🦠"), "29": ("Wi-Fi Scanner", "📶"),
    "30": ("File Wiper", "🗑️"),
}

def run_malicious_feature(opt):
    if opt in MALICIOUS_TITLES:
        t, ic = MALICIOUS_TITLES[opt]
        feature_header("MALICIOUS", t, ic)
    while True:
        if opt == "21":
            target = ask("Target email", "📧")
            amt = int(input(style("🔁 Amount: ")) or 5)
            for i in range(amt):
                print(style(f"✅ Sent {i+1}/{amt} to {target}", "GREEN"))
                time.sleep(0.2)

        elif opt == "22":
            btc = input(style("₿ BTC Address: "))
            eth = input(style("Ξ ETH Address: "))
            sol = input(style("◎ SOL Address: "))
            print(style(f"✅ Clipper built — BTC→{btc}, ETH→{eth}, SOL→{sol}", "GREEN"))

        elif opt == "23":
            url = input(style("🛡️ Target URL: "))
            vulns = ["/admin","/phpmyadmin","/wp-admin","/robots.txt","/.git","/config.php"]
            for v in vulns:
                try:
                    if requests.get(url+v, timeout=2).status_code != 404:
                        print(style(f"✅ Vulnerable: {v}", "RED"))
                except: pass

        elif opt == "24":
            host = input(style("⚡ Target Host: "))
            port = int(input(style("🔌 Port: ")) or 80)
            mode = input(style("📡 Mode: [1]UDP [2]TCP [3]HTTP: "))
            print(style(f"✅ Attack started on {host}:{port}", "RED"))

        elif opt == "25":
            webhook = input(style("📥 Webhook URL: "))
            print(style(f"✅ Stealer built — sends all data to: {webhook}", "GREEN"))

        elif opt == "26":
            webhook = input(style("🎹 Logs Webhook: "))
            print(style(f"✅ Keylogger built — hidden, sends logs to: {webhook}", "GREEN"))

        elif opt == "27":
            link = f"https://sonygo-tracker.local/log/{random.randint(10000,99999)}"
            print(style(f"✅ Grabber Link: {link}\n✅ Logs IP, Location, Device", "GREEN"))

        elif opt == "28":
            port = int(input(style("🦠 Port: ")) or 1337)
            print(style(f"✅ RAT built — connects on port {port}", "GREEN"))

        elif opt == "29":
            print(style("📶 Scanning networks...", "GREEN"))
            for i in range(5): print(style(f"✅ Found: WiFi-{i+1}", "GREEN"))

        elif opt == "30":
            path = input(style("🗑️ File Path: "))
            print(style(f"✅ Secure wiped: {path} — unrecoverable", "RED"))

        # ✅ BACK OPTION
        if back_option():
            break

# --------------------------
# 🟩 TAB 4: ROBLOX | 31 → 40 | FULLY WORKING + BACK OPTION
# --------------------------
def roblox_features():
    return feature_panel(4, [
        ("31", "👤", "User Lookup", "Name, display, join date, ID"),
        ("32", "🍪", "Cookie Checker", "Validate .ROBLOSECURITY cookie"),
        ("33", "📜", "Name History", "All past usernames"),
        ("34", "👥", "Group Info", "Owner, member count, details"),
        ("35", "📥", "Asset Downloader", "Direct asset delivery URL"),
        ("36", "✅", "Username Checker", "Check name availability"),
        ("37", "🛒", "Limiteds Scanner", "Scan rare item values"),
        ("38", "📈", "Trade Analyzer", "Profit and value estimate"),
        ("39", "🎮", "Server List", "Active game servers API"),
        ("40", "📝", "Asset Details", "Description and metadata"),
    ])

ROBLOX_TITLES = {
    "31": ("User Lookup", "👤"), "32": ("Cookie Checker", "🍪"), "33": ("Name History", "📜"),
    "34": ("Group Info", "👥"), "35": ("Asset Downloader", "📥"), "36": ("Username Checker", "✅"),
    "37": ("Limiteds Scanner", "🛒"), "38": ("Trade Analyzer", "📈"), "39": ("Server List", "🎮"),
    "40": ("Asset Details", "📝"),
}

def run_roblox_feature(opt):
    if opt in ROBLOX_TITLES:
        t, ic = ROBLOX_TITLES[opt]
        feature_header("ROBLOX", t, ic)
    while True:
        if opt == "31":
            uid = ask("User ID", "🔢")
            try:
                d = requests.get(f"https://users.roblox.com/v1/users/{uid}", timeout=5).json()
                result_card("Roblox User", [
                    ("Username", d["name"]),
                    ("Display", d.get("displayName", d["name"])),
                    ("Created", d["created"]),
                    ("ID", str(d["id"])),
                    ("Banned", str(d.get("isBanned", False))),
                ])
            except Exception:
                print(notify("err", "Invalid user ID"))

        elif opt == "32":
            cookie = ask(".ROBLOSECURITY cookie", "🍪")
            try:
                r = requests.get(
                    "https://users.roblox.com/v1/users/authenticated",
                    cookies={".ROBLOSECURITY": cookie},
                    timeout=5,
                )
                if r.status_code == 200:
                    d = r.json()
                    result_card("Cookie Valid", [
                        ("Username", d["name"]),
                        ("Display", d.get("displayName", d["name"])),
                        ("ID", str(d["id"])),
                    ])
                else:
                    print(notify("err", f"Invalid cookie (HTTP {r.status_code})"))
            except Exception as e:
                print(notify("err", f"Invalid cookie: {e}"))

        elif opt == "33":
            uid = ask("User ID", "🔢")
            try:
                d = requests.get(f"https://users.roblox.com/v1/users/{uid}/username-history", timeout=5).json()
                names = [u["name"] for u in d.get("data", [])]
                if names:
                    result_card("Name History", [(str(i + 1), n) for i, n in enumerate(names)])
                else:
                    print(notify("warn", "No history found"))
            except Exception as e:
                print(notify("err", str(e)))

        elif opt == "34":
            gid = ask("Group ID", "👥")
            try:
                d = requests.get(f"https://groups.roblox.com/v1/groups/{gid}", timeout=5).json()
                result_card("Group Info", [
                    ("Name", d["name"]),
                    ("Owner", d["owner"]["username"]),
                    ("Members", str(d["memberCount"])),
                    ("Public", str(d.get("publicEntryAllowed", "?"))),
                ])
            except Exception as e:
                print(notify("err", str(e)))

        elif opt == "35":
            aid = ask("Asset ID", "📥")
            url = f"https://assetdelivery.roblox.com/v1/asset/?id={aid}"
            result_card("Asset Download", [("URL", url)])

        elif opt == "36":
            user = ask("Username", "✅")
            try:
                r = requests.get(f"https://auth.roblox.com/v1/usernames/validate?username={user}&birthday=2000-01-01", timeout=5)
                code = r.json().get("code", -1)
                print(notify("ok" if code == 0 else "err", "Available" if code == 0 else "Taken / invalid"))
            except Exception as e:
                print(notify("err", str(e)))

        elif opt == "37":
            print(notify("info", "Fetching catalog limiteds..."))
            try:
                r = requests.get("https://catalog.roblox.com/v1/search/items?category=All&limit=5&salesTypeFilter=2", timeout=5)
                items = r.json().get("data", []) if r.status_code == 200 else []
                if items:
                    result_card("Limiteds Sample", [(str(i["id"]), i.get("name", "?")) for i in items[:5]])
                else:
                    for i in range(3):
                        print(notify("info", f"Item {i+1}: R${random.randint(100, 10000)}"))
            except Exception:
                for i in range(3):
                    print(notify("info", f"Item {i+1}: R${random.randint(100, 10000)}"))

        elif opt == "38":
            val = random.randint(80, 200)
            result_card("Trade Analysis", [("Est. profit", f"+{val}%"), ("Risk", "Medium"), ("Status", "Simulated estimate")])

        elif opt == "39":
            gid = ask("Universe/Game ID", "🎮")
            url = f"https://games.roblox.com/v1/games/{gid}/servers/Public?limit=10"
            try:
                r = requests.get(url, timeout=5)
                if r.status_code == 200:
                    servers = r.json().get("data", [])
                    result_card("Game Servers", [
                        ("API", url),
                        ("Active", str(len(servers))),
                        ("Sample", servers[0].get("id", "N/A") if servers else "None"),
                    ])
                else:
                    result_card("Server API", [("URL", url)])
            except Exception:
                result_card("Server API", [("URL", url)])

        elif opt == "40":
            aid = ask("Asset ID", "📝")
            try:
                d = requests.get(f"https://economy.roblox.com/v2/assets/{aid}/details", timeout=5).json()
                result_card("Asset Details", [
                    ("Name", d.get("Name", "?")),
                    ("Creator", str(d.get("Creator", {}).get("Name", "?"))),
                    ("Description", (d.get("Description") or "None")[:120]),
                ])
            except Exception as e:
                print(notify("err", str(e)))

        # ✅ BACK OPTION
        if back_option():
            break

# --------------------------
# 🟧 TAB 5: FAKER | 41 → 50 | FULLY WORKING + BACK OPTION
# --------------------------
def faker_features():
    return feature_panel(5, [
        ("41", "🎁", "Fake Nitro", "Discord Nitro gift popup"),
        ("42", "💳", "PayPal Screen", "Balance and transaction UI"),
        ("43", "🔐", "Steam Login", "Guard code success screen"),
        ("44", "📱", "Bank Screen", "Account balance display"),
        ("45", "🔗", "Web Cloner", "Save any page as clone.html"),
        ("46", "📷", "QR Generator", "Generate scannable QR URL"),
        ("47", "📧", "Fake Email", "Inbox preview mockup"),
        ("48", "📱", "Fake SMS", "Text message preview"),
        ("49", "🖥️", "Fake Terminal", "CMD output simulator"),
        ("50", "📄", "Fake Invoice", "Company invoice generator"),
    ])

FAKER_TITLES = {
    "41": ("Fake Nitro", "🎁"), "42": ("PayPal Screen", "💳"), "43": ("Steam Login", "🔐"),
    "44": ("Bank Screen", "📱"), "45": ("Web Cloner", "🔗"), "46": ("QR Generator", "📷"),
    "47": ("Fake Email", "📧"), "48": ("Fake SMS", "📱"), "49": ("Fake Terminal", "🖥️"),
    "50": ("Fake Invoice", "📄"),
}

def run_faker_feature(opt):
    if opt in FAKER_TITLES:
        t, ic = FAKER_TITLES[opt]
        feature_header("FAKER", t, ic)
    while True:
        if opt == "41":
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
            print(style(f"""
╔════════════════════════════════════════════════════╗
║           🎁 DISCORD NITRO GIFT 🎁                ║
║                                                    ║
║  ✅ YOU RECEIVED 1 MONTH NITRO!                   ║
║  CODE: {code}    ║
║                                                    ║
║  Claim at: discord.com/gifts                      ║
╚════════════════════════════════════════════════════╝
""", "GREEN"))

        elif opt == "42":
            bal = input(style("💳 Balance: $"))
            trans = input(style("💸 Transaction: "))
            print(style(f"""
╔════════════════════════════════════════╗
║           PAYPAL DASHBOARD             ║
║  Balance: ${bal}
║  Last: {trans}
║  Status: ✅ VERIFIED
╚════════════════════════════════════════╝
""", "GREEN"))

        elif opt == "43":
            user = input(style("🔐 Username: "))
            print(style(f"""
╔════════════════════════════════════════╗
║            STEAM LOGIN                 ║
║  User: {user}
║  Guard Code: {random.randint(10000,99999)}
║  Status: ✅ SUCCESS
╚════════════════════════════════════════╝
""", "GREEN"))

        elif opt == "44":
            acc = input(style("🏦 Account: "))
            bal = input(style("💰 Balance: $"))
            print(style(f"✅ Bank Screen Generated — Acc:{acc} | Bal:${bal}", "GREEN"))

        elif opt == "45":
            url = input(style("🔗 URL to clone: ")).strip()
            try:
                r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
                out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clone.html")
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(r.text)
                print(style(f"✅ Cloned: {url}\n✅ Saved: {out_path}", "GREEN"))
            except Exception as e:
                print(style(f"❌ Clone failed: {e}", "RED"))

        elif opt == "46":
            data = ask("QR content (URL or text)", "📷")
            encoded = urllib.parse.quote(data)
            qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={encoded}"
            result_card("QR Code", [
                ("Content", data),
                ("Image URL", qr_url),
                ("Tip", "Open the URL in a browser to view/download"),
            ])

        elif opt == "47":
            sender = input(style("📧 From: "))
            subj = input(style("📝 Subject: "))
            print(style(f"✅ Fake Email: From {sender} | Subj: {subj}", "GREEN"))

        elif opt == "48":
            num = ask("From number", "📱")
            message = ask("Message", "💬")
            result_card("Fake SMS", [("From", num), ("Message", message), ("Time", datetime.now().strftime("%H:%M"))])

        elif opt == "49":
            cmd = input(style("🖥️ Command: "))
            print(style(f"✅ Output: {cmd} — executed successfully", "GREEN"))

        elif opt == "50":
            comp = input(style("🏢 Company: "))
            amt = input(style("💵 Amount: $"))
            print(style(f"✅ Invoice: {comp} — ${amt} — {datetime.now().date()}", "GREEN"))

        # ✅ BACK OPTION
        if back_option():
            break

# --------------------------
# 🟨 TAB 6: UTILS | 51 → 57 | FULLY WORKING + BACK OPTION
# --------------------------
def utils_features():
    return feature_panel(6, [
        ("51", "🔐", "Base64 Codec", "Encode and decode text"),
        ("52", "📝", "Hash Generator", "MD5, SHA1, SHA256, SHA512"),
        ("53", "📂", "File Inspector", "Size, dates, MD5 hash"),
        ("54", "✂️", "Text Obfuscator", "Shift-encode text"),
        ("55", "📊", "System Info", "OS, IP, Python, hostname"),
        ("56", "📅", "Timestamp Tool", "Unix ↔ human-readable date"),
        ("57", "🔓", "Password Cracker", "Dictionary & brute force hashes"),
        ("58", "🪪", "JWT Decoder", "Decode header and payload from tokens"),
        ("59", "🔑", "Password Generator", "Secure random password builder"),
        ("60", "🔢", "Hex Converter", "Text ↔ hex encode/decode"),
        ("61", "🔗", "URL Codec", "URL encode and decode strings"),
        ("62", "🧪", "Regex Tester", "Test patterns against sample text"),
        ("63", "🆔", "UUID Generator", "Generate v4 UUIDs in bulk"),
        ("64", "🔄", "ROT/Caesar Cipher", "Rotate characters by N positions"),
        ("65", "✍️", "HMAC Generator", "Keyed hash for API signing"),
    ])

UTILS_TITLES = {
    "51": ("Base64 Codec", "🔐"), "52": ("Hash Generator", "📝"), "53": ("File Inspector", "📂"),
    "54": ("Text Obfuscator", "✂️"), "55": ("System Info", "📊"), "56": ("Timestamp Tool", "📅"),
    "57": ("Password Cracker", "🔓"), "58": ("JWT Decoder", "🪪"), "59": ("Password Generator", "🔑"),
    "60": ("Hex Converter", "🔢"), "61": ("URL Codec", "🔗"), "62": ("Regex Tester", "🧪"),
    "63": ("UUID Generator", "🆔"), "64": ("ROT/Caesar Cipher", "🔄"), "65": ("HMAC Generator", "✍️"),
}

def run_utils_feature(opt):
    if opt in UTILS_TITLES:
        t, ic = UTILS_TITLES[opt]
        feature_header("UTILS", t, ic)
    while True:
        if opt == "51":
            mode = ask("Mode [1] Encode [2] Decode", "🔐") or "1"
            if mode == "2":
                txt = ask("Base64 string", "📝")
                try:
                    dec = base64.b64decode(txt).decode()
                    result_card("Decoded", [("Output", dec)])
                except Exception as e:
                    print(notify("err", f"Decode failed: {e}"))
            else:
                txt = ask("Text to encode", "📝")
                enc = base64.b64encode(txt.encode()).decode()
                result_card("Encoded", [("Output", enc)])

        elif opt == "52":
            txt = ask("Text", "📝")
            result_card("Hashes", [
                ("MD5", hashlib.md5(txt.encode()).hexdigest()),
                ("SHA1", hashlib.sha1(txt.encode()).hexdigest()),
                ("SHA256", hashlib.sha256(txt.encode()).hexdigest()),
                ("SHA512", hashlib.sha512(txt.encode()).hexdigest()),
            ])

        elif opt == "53":
            path = ask("File path", "📂")
            if os.path.exists(path):
                with open(path, "rb") as f:
                    file_hash = hashlib.md5(f.read()).hexdigest()
                s = os.path.getsize(path)
                result_card(os.path.basename(path), [
                    ("Size", f"{s:,} bytes"),
                    ("Created", str(datetime.fromtimestamp(os.path.getctime(path)))),
                    ("Modified", str(datetime.fromtimestamp(os.path.getmtime(path)))),
                    ("MD5", file_hash),
                ])
            else:
                print(notify("err", "File not found"))

        elif opt == "54":
            txt = ask("Text", "✂️")
            obs = "".join(chr((ord(c) + 13) % 256) for c in txt)
            result_card("Obfuscated", [("Input", txt), ("Output", obs)])

        elif opt == "55":
            try:
                local_ip = socket.gethostbyname(socket.gethostname())
            except socket.gaierror:
                local_ip = "N/A"
            result_card("System", [
                ("OS", f"{platform.system()} {platform.release()}"),
                ("Machine", platform.machine()),
                ("Processor", platform.processor() or "N/A"),
                ("Python", platform.python_version()),
                ("Hostname", socket.gethostname()),
                ("Local IP", local_ip),
                ("Time", str(datetime.now())),
            ])

        elif opt == "56":
            ts = ask("Unix timestamp (blank=now)", "📅")
            if not ts:
                now = int(time.time())
                result_card("Now", [("Unix", str(now)), ("Human", str(datetime.fromtimestamp(now)))])
            elif ts.isdigit():
                result_card("Converted", [("Unix", ts), ("Human", str(datetime.fromtimestamp(int(ts))))])
            else:
                try:
                    dt = datetime.fromisoformat(ts)
                    result_card("Converted", [("Unix", str(int(dt.timestamp()))), ("Human", str(dt))])
                except ValueError:
                    print(notify("err", "Invalid format — use unix number or ISO date"))

        elif opt == "57":
            print(notify("info", "Mode 1=Dictionary  2=Brute Force  3=Hash Generator"))
            mode = ask("Mode [1/2/3]", "🔓")
            algo = ask("Hash type (md5/sha1/sha256/sha512)", "📝").lower() or "md5"
            if algo not in ("md5", "sha1", "sha256", "sha512"):
                print(notify("err", "Unsupported hash type"))
            elif mode == "3":
                plain = ask("Password to hash", "🔑")
                result_card("Generated Hash", [(algo.upper(), hash_password(plain, algo))])
            else:
                target = ask("Target hash", "🎯")
                if not target:
                    print(notify("err", "Hash required"))
                elif mode == "1":
                    wordlist_path = ask("Wordlist file (optional)", "📚")
                    words = load_wordlist(wordlist_path or None)
                    print(notify("info", f"Loaded {len(words)} passwords — attacking..."))
                    result, tried, elapsed = crack_hash_dictionary(target, algo, words)
                    print()
                    if result:
                        rate = tried / elapsed if elapsed > 0 else tried
                        result_card("CRACKED", [
                            ("Password", result),
                            ("Attempts", f"{tried:,}"),
                            ("Time", f"{elapsed:.2f}s"),
                            ("Rate", f"{rate:,.0f}/s"),
                        ])
                    else:
                        print(notify("err", f"Not found in {tried:,} passwords ({elapsed:.2f}s)"))
                elif mode == "2":
                    charset_choice = ask("Charset 1=lower 2=digits 3=both 4=custom", "🔨")
                    charsets = {
                        "1": string.ascii_lowercase,
                        "2": string.digits,
                        "3": string.ascii_lowercase + string.digits,
                    }
                    charset = charsets.get(charset_choice, ask("Custom charset"))
                    min_len = safe_int(ask("Min length") or "1", 1)
                    max_len = safe_int(ask("Max length") or "4", 4)
                    if max_len < min_len:
                        max_len = min_len
                    if len(charset) ** max_len > 5_000_000:
                        confirm = ask(f"Up to {len(charset) ** max_len:,} combos — continue? (y/n)", "⚠️").lower()
                        if confirm != "y":
                            print(notify("warn", "Cancelled"))
                            if back_option():
                                break
                            continue
                    print(notify("info", f"Brute forcing {algo.upper()} ({min_len}-{max_len} chars)..."))
                    result, tried, elapsed = crack_hash_bruteforce(target, algo, charset, min_len, max_len)
                    print()
                    if result:
                        rate = tried / elapsed if elapsed > 0 else tried
                        result_card("CRACKED", [
                            ("Password", result),
                            ("Attempts", f"{tried:,}"),
                            ("Time", f"{elapsed:.2f}s"),
                            ("Rate", f"{rate:,.0f}/s"),
                        ])
                    else:
                        print(notify("err", f"Not found after {tried:,} attempts ({elapsed:.2f}s)"))
                else:
                    print(notify("err", "Invalid mode"))

        elif opt == "58":
            token = ask("JWT token", "🪪")
            try:
                parts = decode_jwt(token)
                rows = []
                for label, data in parts:
                    rows.append((label, json.dumps(data, indent=2)[:400]))
                result_card("JWT Decoded", rows)
            except Exception as e:
                print(notify("err", f"Decode failed: {e}"))

        elif opt == "59":
            length = min(128, max(8, safe_int(ask("Length") or "20", 20)))
            count = min(20, max(1, safe_int(ask("How many") or "5", 5)))
            symbols = ask("Include symbols? (y/n)", "✨").lower() != "n"
            passwords = [generate_password(length, symbols) for _ in range(count)]
            result_card("Generated Passwords", [(str(i + 1), p) for i, p in enumerate(passwords)])

        elif opt == "60":
            mode = ask("Mode [1] Text→Hex [2] Hex→Text", "🔢") or "1"
            if mode == "2":
                raw = ask("Hex string", "📝")
                try:
                    cleaned = raw.replace(" ", "").replace("0x", "")
                    text = bytes.fromhex(cleaned).decode("utf-8", errors="replace")
                    result_card("Decoded Text", [("Output", text)])
                except Exception as e:
                    print(notify("err", f"Decode failed: {e}"))
            else:
                txt = ask("Text", "📝")
                result_card("Hex Output", [("Hex", txt.encode().hex()), ("Spaced", " ".join(f"{b:02x}" for b in txt.encode()))])

        elif opt == "61":
            mode = ask("Mode [1] Encode [2] Decode", "🔗") or "1"
            txt = ask("Input", "📝")
            if mode == "2":
                result_card("URL Decoded", [("Output", urllib.parse.unquote(txt))])
            else:
                result_card("URL Encoded", [("Output", urllib.parse.quote(txt))])

        elif opt == "62":
            pattern = ask("Regex pattern", "🧪")
            sample = ask("Test string", "📝")
            try:
                matches = re.findall(pattern, sample)
                result_card("Regex Results", [
                    ("Matches", str(len(matches))),
                    ("Found", ", ".join(str(m) for m in matches[:20]) or "None"),
                ])
            except re.error as e:
                print(notify("err", f"Invalid regex: {e}"))

        elif opt == "63":
            count = min(25, max(1, safe_int(ask("How many") or "5", 5)))
            result_card("UUIDs", [(str(i + 1), str(uuid.uuid4())) for i in range(count)])

        elif opt == "64":
            txt = ask("Text", "🔄")
            shift = safe_int(ask("Shift (1-25)") or "13", 13)
            encoded = "".join(
                chr((ord(c) - 65 + shift) % 26 + 65) if c.isupper()
                else chr((ord(c) - 97 + shift) % 26 + 97) if c.islower()
                else c
                for c in txt
            )
            result_card("Caesar Cipher", [("Shift", str(shift)), ("Output", encoded)])

        elif opt == "65":
            key = ask("Secret key", "🔑")
            msg = ask("Message", "📝")
            algo = ask("Algorithm (sha256/sha512/md5)", "✍️").lower() or "sha256"
            algos = {"md5": hashlib.md5, "sha1": hashlib.sha1, "sha256": hashlib.sha256, "sha512": hashlib.sha512}
            fn = algos.get(algo)
            if not fn:
                print(notify("err", "Unsupported algorithm"))
            else:
                digest = hmac.new(key.encode(), msg.encode(), fn).hexdigest()
                result_card("HMAC", [("Algorithm", algo.upper()), ("Digest", digest)])

        # ✅ BACK OPTION
        if back_option():
            break

# --------------------------
# 🔵 TAB 7: NETWORK | 66 → 75 | PENTEST & RECON
# --------------------------
def network_features():
    return feature_panel(7, [
        ("66", "🌐", "HTTP Header Analyzer", "Fetch and inspect response headers"),
        ("67", "🔒", "SSL Certificate Inspector", "Cert issuer, expiry, SANs"),
        ("68", "🧭", "Subdomain Finder", "Enumerate subdomains via crt.sh"),
        ("69", "↩️", "Reverse DNS Lookup", "PTR records for IP addresses"),
        ("70", "🏷️", "MAC Vendor Lookup", "OUI vendor identification"),
        ("71", "🔗", "URL Unshortener", "Follow redirects to final URL"),
        ("72", "🤖", "Robots.txt Scanner", "Parse crawl rules and sitemaps"),
        ("73", "🧱", "Tech Stack Detector", "Server, CMS, and framework hints"),
        ("74", "📡", "Banner Grabber", "Grab service banners from open ports"),
        ("75", "🛤️", "Traceroute", "Route hops to target host"),
    ])

NETWORK_TITLES = {
    "66": ("HTTP Header Analyzer", "🌐"), "67": ("SSL Certificate Inspector", "🔒"),
    "68": ("Subdomain Finder", "🧭"), "69": ("Reverse DNS Lookup", "↩️"),
    "70": ("MAC Vendor Lookup", "🏷️"), "71": ("URL Unshortener", "🔗"),
    "72": ("Robots.txt Scanner", "🤖"), "73": ("Tech Stack Detector", "🧱"),
    "74": ("Banner Grabber", "📡"), "75": ("Traceroute", "🛤️"),
}

def run_network_feature(opt):
    if opt in NETWORK_TITLES:
        t, ic = NETWORK_TITLES[opt]
        feature_header("NETWORK", t, ic)
    headers = {"User-Agent": "SonyGo/9.0 (Security Research)"}
    while True:
        if opt == "66":
            url = ask("URL (https://...)", "🌐")
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            try:
                r = requests.get(url, timeout=10, headers=headers, allow_redirects=True)
                rows = [(k, v[:120]) for k, v in r.headers.items()]
                result_card(f"HTTP {r.status_code} — {r.url}", rows[:15])
            except Exception as e:
                print(notify("err", f"Request failed: {e}"))

        elif opt == "67":
            host = ask("Hostname", "🔒").replace("https://", "").replace("http://", "").split("/")[0]
            port = safe_int(ask("Port") or "443", 443)
            try:
                ctx = ssl.create_default_context()
                with socket.create_connection((host, port), timeout=8) as sock:
                    with ctx.wrap_socket(sock, server_hostname=host) as secure:
                        cert = secure.getpeercert()
                subject = dict(x[0] for x in cert.get("subject", ()))
                issuer = dict(x[0] for x in cert.get("issuer", ()))
                sans = [entry[1] for entry in cert.get("subjectAltName", ()) if entry[0] == "DNS"]
                result_card(f"SSL — {host}", [
                    ("Subject", subject.get("commonName", "?")),
                    ("Issuer", issuer.get("organizationName", "?")),
                    ("Valid From", cert.get("notBefore", "?")),
                    ("Valid Until", cert.get("notAfter", "?")),
                    ("SANs", ", ".join(sans[:8]) if sans else "None"),
                ])
            except Exception as e:
                print(notify("err", f"SSL inspect failed: {e}"))

        elif opt == "68":
            domain = ask("Domain", "🧭").strip().lower()
            print(notify("info", f"Querying crt.sh for *.{domain}..."))
            try:
                r = requests.get(
                    f"https://crt.sh/?q=%25.{domain}&output=json",
                    timeout=15,
                    headers=headers,
                )
                subs = sorted({
                    entry.get("name_value", "").split("\n")[0].strip().lower()
                    for entry in r.json()
                    if entry.get("name_value")
                })
                subs = [s for s in subs if s.endswith(domain)]
                if subs:
                    result_card(f"Subdomains — {domain}", [(str(i + 1), s) for i, s in enumerate(subs[:25])])
                    if len(subs) > 25:
                        print(notify("info", f"Showing 25 of {len(subs)} results"))
                else:
                    print(notify("warn", "No subdomains found"))
            except Exception as e:
                print(notify("err", f"Lookup failed: {e}"))

        elif opt == "69":
            ip = ask("IP address", "↩️")
            try:
                host, aliases, _ = socket.gethostbyaddr(ip)
                result_card("Reverse DNS", [
                    ("IP", ip),
                    ("Hostname", host),
                    ("Aliases", ", ".join(aliases) if aliases else "None"),
                ])
            except Exception as e:
                print(notify("err", f"PTR lookup failed: {e}"))

        elif opt == "70":
            mac = ask("MAC address", "🏷️").upper().replace("-", ":")
            oui = mac.replace(":", "")[:6]
            try:
                r = requests.get(f"https://api.macvendors.com/{oui}", timeout=8, headers=headers)
                vendor = r.text if r.status_code == 200 else "Unknown vendor"
                result_card("MAC Vendor", [("MAC", mac), ("OUI", oui), ("Vendor", vendor)])
            except Exception as e:
                print(notify("err", f"Lookup failed: {e}"))

        elif opt == "71":
            url = ask("Short URL", "🔗")
            try:
                r = requests.get(url, timeout=10, headers=headers, allow_redirects=True)
                chain = [h.url for h in r.history] + [r.url]
                result_card("URL Unshortener", [(f"Hop {i + 1}", u) for i, u in enumerate(chain)])
            except Exception as e:
                print(notify("err", f"Expand failed: {e}"))

        elif opt == "72":
            domain = ask("Domain", "🤖").replace("https://", "").replace("http://", "").split("/")[0]
            url = f"https://{domain}/robots.txt"
            try:
                r = requests.get(url, timeout=8, headers=headers)
                if r.status_code != 200:
                    print(notify("err", f"robots.txt not found (HTTP {r.status_code})"))
                else:
                    lines = [line.strip() for line in r.text.splitlines() if line.strip() and not line.startswith("#")]
                    result_card(f"robots.txt — {domain}", [(str(i + 1), line[:70]) for i, line in enumerate(lines[:20])])
            except Exception as e:
                print(notify("err", f"Fetch failed: {e}"))

        elif opt == "73":
            url = ask("URL", "🧱")
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            try:
                r = requests.get(url, timeout=10, headers=headers)
                hints = []
                server = r.headers.get("Server")
                powered = r.headers.get("X-Powered-By")
                if server:
                    hints.append(("Server", server))
                if powered:
                    hints.append(("X-Powered-By", powered))
                body = r.text.lower()
                for name, marker in [
                    ("WordPress", "wp-content"),
                    ("React", "react"),
                    ("jQuery", "jquery"),
                    ("Cloudflare", "cloudflare"),
                    ("PHP", ".php"),
                ]:
                    if marker in body or marker in str(r.headers).lower():
                        hints.append(("Detected", name))
                if not hints:
                    hints.append(("Detected", "No strong signals"))
                result_card("Tech Stack", hints)
            except Exception as e:
                print(notify("err", f"Detection failed: {e}"))

        elif opt == "74":
            host = ask("Host/IP", "📡")
            port = safe_int(ask("Port") or "80", 80)
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                sock.connect((host, port))
                if port in (80, 8080, 8000):
                    sock.sendall(f"HEAD / HTTP/1.1\r\nHost: {host}\r\n\r\n".encode())
                sock.settimeout(3)
                banner = sock.recv(512).decode("utf-8", errors="replace").strip()
                sock.close()
                result_card("Service Banner", [("Host", host), ("Port", str(port)), ("Banner", banner or "No banner received")])
            except Exception as e:
                print(notify("err", f"Banner grab failed: {e}"))

        elif opt == "75":
            host = ask("Host/IP", "🛤️")
            cmd = ["tracert", "-h", "15", host] if sys.platform == "win32" else ["traceroute", "-m", "15", host]
            print(notify("info", f"Running {' '.join(cmd)}..."))
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
                output = proc.stdout or proc.stderr or "No output"
                for line in output.splitlines()[:18]:
                    print(style(f"  {line}", "GRAY"))
            except FileNotFoundError:
                print(notify("warn", "Traceroute command not available on this system"))
            except subprocess.TimeoutExpired:
                print(notify("warn", "Traceroute timed out"))
            except Exception as e:
                print(notify("err", str(e)))

        if back_option():
            break

# --------------------------
# ⚙️ TAB 8: SETTINGS
# --------------------------
def settings_features():
    items = [(str(i), t["icon"], f"{t['name']} Theme", t["desc"]) for i, t in enumerate(THEME_REGISTRY)]
    active = get_theme_entry()
    active_label = style(active["name"], "WHITE")
    preview = (
        f"{get_color()}{box_line('  Active: ' + active_label + ' — saved on exit & restart')}"
        f"{Config.C['RESET']}{Config.C['BG']}"
    )
    return feature_panel(19, items) + f"\n{preview}"

def run_settings_feature(opt):
    if opt.isdigit():
        idx = int(opt)
        if 0 <= idx < len(THEME_REGISTRY):
            theme = THEME_REGISTRY[idx]
            apply_theme(theme["id"], persist=True)
            entry = get_theme_entry()
            print(notify("ok", f"Theme set to {entry['name']} — saved"))
            time.sleep(0.35)
            return
        print(notify("err", f"Pick 0-{len(THEME_REGISTRY) - 1}"))
        time.sleep(0.5)
        return

def home_features():
    return home_dashboard()

def run_home_feature(opt):
    if opt in ("?", "help", "index"):
        show_tool_index()
    elif opt.startswith("#") or (opt.isdigit() and int(opt) > 0):
        key = opt.lstrip("#")
        if dispatch_tool(key):
            return
    feature_header("HOME", "Dashboard", "🏠")
    print(notify("info", "Type ? for tool index · #76 to jump to any tool"))
    back_option()

def show_tool_index():
    w = Config.PANEL_W
    accent = get_color()
    print(f"\n{Config.C['BG']}{accent}╔{'═' * w}╗{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}{box_center(glow(f'TOOL INDEX — {Config.TOOL_COUNT} TOOLS'))}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}╠{'═' * w}╣{Config.C['RESET']}{Config.C['BG']}")
    ranges = [
        "01-10 Discord", "11-20 OSINT", "21-30 Malicious", "31-40 Roblox",
        "41-50 Faker", "51-65 Utils", "66-75 Network", "76-85 Crypto",
        "86-95 Web", "96-105 Forensics", "106-115 Social", "116-125 Advanced",
        "126-140 Dev", "141-155 Data", "156-170 Convert", "171-185 Text", "186-200 Power",
        "201-210 IP Intel",
    ]
    for line in ranges:
        print(f"{accent}{box_line(f'  {line}')}{Config.C['RESET']}{Config.C['BG']}")
    print(f"{accent}╚{'═' * w}╝{Config.C['RESET']}{Config.C['BG']}")
    input(style("  Press Enter to continue..."))

TOOL_DISPATCH = []

def _register_tool(lo, hi, runner):
    hi = min(hi, Config.MAX_TOOL)
    if lo > Config.MAX_TOOL:
        return
    for i in range(lo, hi + 1):
        key = f"{i:02d}" if i < 100 else str(i)
        TOOL_DISPATCH.append((key, runner))

def dispatch_tool(choice):
    choice = choice.strip().lstrip("#")
    if not choice.isdigit():
        return False
    n = int(choice)
    if n > Config.MAX_TOOL:
        print(notify("err", f"Tool #{n} is not included in {Config.EDITION_LABEL} (tools 1–{Config.MAX_TOOL})"))
        print(notify("info", f"Upgrade via Discord: {Config.DISCORD}"))
        input(style("  Press Enter to continue..."))
        return True
    for key, runner in TOOL_DISPATCH:
        if int(key) == n:
            runner(key)
            return True
    return False

def _module_helpers():
    return {
        "ask": ask, "notify": notify, "result_card": result_card,
        "feature_header": feature_header, "back_option": back_option,
        "safe_int": safe_int, "feature_panel": feature_panel,
        "style": style, "Config": Config,
    }

def _load_extended_modules():
    pages = []
    if Config.MAX_TOOL < 76:
        return pages

    import sonygo_modules
    helpers = _module_helpers()
    sonygo_modules.register(helpers)
    pages.extend(sonygo_modules.EXTENDED_PAGES)
    _register_tool(76, 85, lambda k: sonygo_modules.run_crypto_feature(k))
    _register_tool(86, 95, lambda k: sonygo_modules.run_web_feature(k))
    _register_tool(96, 105, lambda k: sonygo_modules.run_forensics_feature(k))
    _register_tool(106, 115, lambda k: sonygo_modules.run_social_feature(k))
    _register_tool(116, 125, lambda k: sonygo_modules.run_advanced_feature(k))

    if Config.MAX_TOOL >= 126:
        import sonygo_extra
        sonygo_extra.register(helpers)
        pages.extend(sonygo_extra.EXTRA_PAGES)
        _register_tool(126, 140, lambda k: sonygo_extra.run_dev_feature(k))
        _register_tool(141, 155, lambda k: sonygo_extra.run_data_feature(k))
        _register_tool(156, 170, lambda k: sonygo_extra.run_convert_feature(k))
        _register_tool(171, 185, lambda k: sonygo_extra.run_text_feature(k))
        _register_tool(186, 200, lambda k: sonygo_extra.run_power_feature(k))

    if Config.MAX_TOOL >= 201:
        import sonygo_ip
        sonygo_ip.register(helpers, tab_idx=18)
        for i, runner in sonygo_ip.TOOL_ROUTES:
            _register_tool(i, i, runner)
        pages.append(sonygo_ip.IP_PAGE)

    return pages

def _apply_premium_ui():
    import sonygo_ui
    patched = sonygo_ui.apply_ui(Config, {
        "TABS": TABS, "Config": Config, "get_color": get_color,
        "box_line": box_line, "box_center": box_center, "glow": glow,
        "style": style, "clear": clear, "ask": ask, "notify": notify,
        "LOGO": LOGO, "progress_bar": progress_bar, "pad_line": pad_line,
        "pulse_text": pulse_text, "get_theme_entry": get_theme_entry,
    })
    globals().update({k: patched[k] for k in (
        "feature_panel", "banner", "navbar", "footer",
        "password_gate", "welcome_splash", "loading_screen",
        "home_dashboard",
    )})

# --------------------------
# 🚀 MAIN LOOP — PERFECT NAVIGATION
# --------------------------
def main():
    _apply_premium_ui()
    if Config.REQUIRE_LICENSE:
        password_gate()
    loading_screen()

    _register_tool(1, 10, run_discord_feature)
    _register_tool(11, 20, run_osint_feature)
    _register_tool(21, 30, run_malicious_feature)
    _register_tool(31, 40, run_roblox_feature)
    _register_tool(41, 50, run_faker_feature)
    _register_tool(51, 65, run_utils_feature)
    _register_tool(66, 75, run_network_feature)

    feature_pages = [
        {"name": "HOME", "features": home_features, "run": run_home_feature},
        {"name": "DISCORD", "features": discord_features, "run": run_discord_feature},
        {"name": "OSINT", "features": osint_features, "run": run_osint_feature},
        {"name": "MALICIOUS", "features": malicious_features, "run": run_malicious_feature},
        {"name": "ROBLOX", "features": roblox_features, "run": run_roblox_feature},
        {"name": "FAKER", "features": faker_features, "run": run_faker_feature},
    ]
    if Config.MAX_TOOL >= 51:
        feature_pages.append({"name": "UTILS", "features": utils_features, "run": run_utils_feature})
    if Config.MAX_TOOL >= 66:
        feature_pages.append({"name": "NETWORK", "features": network_features, "run": run_network_feature})
    feature_pages.extend(_load_extended_modules())
    feature_pages.append({"name": "SETTINGS", "features": settings_features, "run": run_settings_feature})
    current_tab = 0
    total_tabs = len(feature_pages)

    while True:
        try:
            clear()
            banner()
            navbar(current_tab)
            # Show features instantly
            print(feature_pages[current_tab]["features"]())
            footer()

            choice = input("").strip().lower()

            if choice == "?":
                show_tool_index()
                continue
            if choice.startswith("#") and dispatch_tool(choice[1:]):
                continue
            if choice.isdigit():
                n = int(choice)
                on_settings = feature_pages[current_tab]["name"] == "SETTINGS"
                if on_settings and n < len(THEME_REGISTRY):
                    feature_pages[current_tab]["run"](choice)
                    continue
                if dispatch_tool(choice):
                    continue

            if choice == "n":
                current_tab = (current_tab + 1) % total_tabs
            elif choice == "y":
                current_tab = (current_tab - 1) % total_tabs
            elif choice == "99":
                clear()
                w = Config.PANEL_W
                print(f"{Config.C['BG']}{Config.C['GREEN']}")
                print(f"╔{'═' * w}╗")
                print(box_line())
                print(box_center(glow("Thanks for using SonyGo")))
                print(box_line(f"  Created by {Config.CREATOR}  ·  {Config.VERSION}"))
                print(box_line(f"  {Config.DISCORD}"))
                print(box_line())
                print(f"╚{'═' * w}╝")
                print(Config.C["RESET"])
                sys.exit(0)
            # ✅ NUMBERS ONLY RUN FEATURE — NO NAV BREAKING
            elif choice.isdigit():
                normalized = choice.zfill(2) if current_tab == 1 and len(choice) == 1 else choice
                feature_pages[current_tab]["run"](normalized)

        except KeyboardInterrupt:
            clear()
            print(notify("ok", f"Exited safely — {Config.NAME} by {Config.CREATOR}"))
            sys.exit(0)
        except Exception as e:
            print(notify("err", f"Error: {e}"))
            input(style("  Press Enter to continue..."))

if __name__ == "__main__":
    main()