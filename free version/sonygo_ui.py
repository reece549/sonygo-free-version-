"""SonyGo UI helpers — premium panel rendering."""
import sys
import time
import random
import getpass
from datetime import datetime


def apply_ui(Config, helpers):
    """Patch rendering helpers onto sonytool module globals."""
    g = helpers

    def feature_panel(tab_idx, items):
        tab = g["TABS"][tab_idx]
        w = g["Config"].PANEL_W
        accent = g["get_color"]()
        C = g["Config"].C
        count = len(items)
        out = [f"{C['BG']}{accent}╔{'═' * w}╗{C['RESET']}{C['BG']}"]
        hdr = (
            f"{C['GLOW']}{C['BOLD']}◈ {tab['name']}{C['RESET']}{C['BG']}"
            f"  {C['GRAY']}│ {tab['tag']} │{C['RESET']}{C['BG']}"
            f"  {C['CYAN']}{count} tools{C['RESET']}{C['BG']}"
        )
        out.append(f"{accent}{g['box_line'](hdr)}{C['RESET']}{C['BG']}")
        out.append(f"{accent}╠{'═' * w}╣{C['RESET']}{C['BG']}")
        for i, (num, icon, name, desc) in enumerate(items):
            badge = f"{C['YELLOW']}{C['BOLD']}[{num}]{C['RESET']}{C['BG']}"
            title = f" ▹ {badge}  {icon}  {C['WHITE']}{C['BOLD']}{name}{C['RESET']}{C['BG']}"
            out.append(f"{accent}{g['box_line'](title)}{C['RESET']}{C['BG']}")
            desc_line = f"     {C['GRAY']}{desc}{C['RESET']}{C['BG']}"
            out.append(f"{accent}{g['box_line'](desc_line)}{C['RESET']}{C['BG']}")
        out.append(f"{accent}╚{'═' * w}╝{C['RESET']}{C['BG']}")
        return "\n".join(out)

    def banner():
        w = g["Config"].PANEL_W
        accent = g["get_color"]()
        C = g["Config"].C
        theme = g["get_theme_entry"]()
        now = datetime.now().strftime("%H:%M:%S")
        date = datetime.now().strftime("%b %d %Y")
        print(f"{C['BG']}{accent}")
        print(f"╔{'═' * w}╗")
        top = (
            f"{C['GREEN']}● ONLINE{C['RESET']}{C['BG']}"
            f"  {g['glow'](g['Config'].EDITION_LABEL.upper())}"
            f"  {theme['icon']} {C['GRAY']}{theme['name']}{C['RESET']}{C['BG']}"
        )
        print(g["box_center"](top))
        print(f"╠{'═' * w}╣")
        mid = (
            f"{C['WHITE']}{g['Config'].TOOL_COUNT} tools{C['RESET']}{C['BG']}"
            f"  {C['GRAY']}·{C['RESET']}{C['BG']}"
            f"  {len(g['TABS'])} modules{C['RESET']}{C['BG']}"
            f"  {C['GRAY']}·{C['RESET']}{C['BG']}"
            f"  {g['Config'].VERSION}{C['RESET']}{C['BG']}"
            f"  {C['GRAY']}·{C['RESET']}{C['BG']}"
            f"  {date} {now}"
        )
        print(g["box_center"](mid))
        print(g["box_center"](f"{C['DIM']}{g['Config'].DISCORD}{C['RESET']}{C['BG']}"))
        print(f"╚{'═' * w}╝")
        print(C["RESET"] + C["BG"])

    def navbar(active=0):
        w = g["Config"].PANEL_W
        accent = g["get_color"]()
        C = g["Config"].C
        tabs = g["TABS"]
        tab = tabs[active]
        print(f"{C['BG']}{accent}╔{'═' * w}╗{C['RESET']}{C['BG']}")
        strip = []
        for i, t in enumerate(tabs):
            if i == active:
                strip.append(f"{C['GLOW']}{C['BOLD']}● {t['icon']}{C['RESET']}{C['BG']}")
            else:
                strip.append(f"{C['GRAY']}○ {t['icon']}{C['RESET']}{C['BG']}")
        row = "  ".join(strip[:9])
        if len(tabs) > 9:
            row += f"  {C['GRAY']}+{len(tabs)-9}{C['RESET']}{C['BG']}"
        print(f"{accent}{g['box_line'](row)}{C['RESET']}{C['BG']}")
        nav = (
            f"{C['YELLOW']}[Y]{C['RESET']}{C['BG']} Prev  "
            f"{C['GREEN']}{C['BOLD']}◆ {tab['icon']} {tab['name']} ◆{C['RESET']}{C['BG']}  "
            f"{C['YELLOW']}[N]{C['RESET']}{C['BG']} Next  "
            f"{C['GRAY']}Tab {active+1}/{len(tabs)}{C['RESET']}{C['BG']}"
        )
        print(f"{accent}{g['box_line'](nav)}{C['RESET']}{C['BG']}")
        print(f"{accent}╚{'═' * w}╝{C['RESET']}{C['BG']}")

    def footer():
        w = g["Config"].PANEL_W
        accent = g["get_color"]()
        C = g["Config"].C
        theme = g["get_theme_entry"]()
        cpu = random.randint(3, 22)
        ram = random.randint(24, 58)
        print(f"{C['BG']}{accent}╔{'═' * w}╗{C['RESET']}{C['BG']}")
        nav = (
            f"{C['YELLOW']}N/Y{C['RESET']}{C['BG']} Tabs  "
            f"{C['YELLOW']}?{C['RESET']}{C['BG']} Index  "
            f"{C['YELLOW']}#{C['RESET']}{C['BG']} Jump  "
            f"{C['YELLOW']}99{C['RESET']}{C['BG']} Quit"
        )
        print(f"{accent}{g['box_line'](nav)}{C['RESET']}{C['BG']}")
        stats = (
            f"{theme['icon']} {theme['name']}  "
            f"{C['GREEN']}●{C['RESET']}{C['BG']} CPU {cpu}%  RAM {ram}%  "
            f"{datetime.now().strftime('%H:%M:%S')}"
        )
        print(f"{accent}{g['box_line'](stats)}{C['RESET']}{C['BG']}")
        print(f"{accent}╚{'═' * w}╝{C['RESET']}{C['BG']}")
        print(
            f"\n{g['style']('reece@sonygo', 'GREEN')}"
            f"{C['GRAY']}:{C['RESET']}{C['BG']}"
            f"{g['style']('~', 'CYAN')}"
            f"{C['GRAY']}#{C['RESET']}{C['BG']} ",
            end="",
        )

    def home_dashboard():
        w = g["Config"].PANEL_W
        accent = g["get_color"]()
        C = g["Config"].C
        theme = g["get_theme_entry"]()
        modules = [
            ("DISCORD", "01-10", "Community"), ("OSINT", "11-20", "Recon"),
            ("MALICIOUS", "21-30", "Offensive"), ("ROBLOX", "31-40", "Gaming"),
            ("FAKER", "41-50", "Simulators"), ("UTILS", "51-65", "Utilities"),
            ("NETWORK", "66-75", "Pentest"), ("CRYPTO", "76-85", "Ciphers"),
            ("WEB", "86-95", "Web Intel"), ("FORENSICS", "96-105", "Forensics"),
            ("SOCIAL", "106-115", "Social OSINT"), ("ADVANCED", "116-125", "Pro Recon"),
            ("DEV", "126-140", "Developer"), ("DATA", "141-155", "Data"),
            ("CONVERT", "156-170", "Converters"), ("TEXT", "171-185", "Text"),
            ("POWER", "186-200", "Power"),
            ("IP INTEL", "201-210", "IP Tools"),
        ]
        out = [f"{C['BG']}{accent}╔{'═' * w}╗{C['RESET']}{C['BG']}"]
        out.append(g["box_center"](g["glow"]("COMMAND CENTER")))
        out.append(f"{accent}╠{'═' * w}╣{C['RESET']}{C['BG']}")
        out.append(g["box_center"](
            f"{theme['icon']} {C['WHITE']}{theme['name']} theme{C['RESET']}{C['BG']}"
            f"  {C['GRAY']}·{C['RESET']}{C['BG']}  "
            f"{C['GRAY']}#{C['CYAN']}76{C['GRAY']} jump  {C['CYAN']}?{C['GRAY']} index{C['RESET']}{C['BG']}"
        ))
        out.append(f"{accent}╠{'─' * w}╣{C['RESET']}{C['BG']}")
        for name, ids, tag in modules:
            line = f"  {C['GLOW']}{name:<12}{C['RESET']}{C['BG']} {C['YELLOW']}{ids:<10}{C['RESET']}{C['BG']} {C['GRAY']}{tag}{C['RESET']}{C['BG']}"
            out.append(f"{accent}{g['box_line'](line)}{C['RESET']}{C['BG']}")
        out.append(f"{accent}╚{'═' * w}╝{C['RESET']}{C['BG']}")
        return "\n".join(out)

    def password_gate():
        if not getattr(g["Config"], "REQUIRE_LICENSE", True):
            g["clear"]()
            print(g["notify"]("ok", f"{g['Config'].EDITION_LABEL} — no license key required"))
            time.sleep(0.6)
            g["clear"]()
            return

        g["clear"]()
        w = g["Config"].PANEL_W
        C = g["Config"].C
        accent = g["get_color"]()
        theme = g["get_theme_entry"]()
        attempts = 0
        locks = ["🔒", "🔐", "🛡️", "🔑"]
        license_key = getattr(g["Config"], "LICENSE_KEY", g["Config"].TOOL_PASSWORD)

        while True:
            lock = locks[attempts % len(locks)]
            print(f"{C['BG']}{accent}")
            print(f"╔{'═' * w}╗")
            print(g["box_center"](f"{C['DIM']}{'▰' * 3} {lock} LICENSE KEY {lock} {'▰' * 3}{C['RESET']}{C['BG']}"))
            print(f"╠{'═' * w}╣")
            for line in g["LOGO"].strip().splitlines()[:3]:
                print(g["box_center"](g["style"](line.strip(), theme["fg"])))
            print(f"╠{'─' * w}╣")
            print(g["box_center"](g["glow"](g["Config"].EDITION_LABEL.upper())))
            print(g["box_center"](
                f"{C['GRAY']}Enter your license key to unlock {g['Config'].NAME}{C['RESET']}{C['BG']}"
            ))
            print(g["box_center"](
                f"{theme['icon']} {C['DIM']}{theme['name']} theme · {g['Config'].VERSION}{C['RESET']}{C['BG']}"
            ))
            print(f"╠{'─' * w}╣")
            scan = "".join(random.choice("░▒▓█") for _ in range(min(40, w - 10)))
            print(g["box_center"](f"{C['DIM']}{scan}{C['RESET']}{C['BG']}"))
            print(f"╚{'═' * w}╝")
            print(C["RESET"] + C["BG"])
            print()
            try:
                pwd = getpass.getpass(g["style"](f" {lock}  License key (hidden): ", "YELLOW"))
            except Exception:
                pwd = g["ask"]("License key", lock)
            if pwd == license_key:
                for i in range(12):
                    bar = g["progress_bar"](int((i + 1) * 100 / 12), width=30)
                    sys_msg = g["style"](" Verifying license... ", "CYAN") if i < 8 else g["style"](" License accepted! ", "GREEN")
                    sys.stdout.write(f"\r{C['BG']}{accent}  {bar}  {sys_msg}{C['RESET']}{C['BG']}   ")
                    sys.stdout.flush()
                    time.sleep(0.05)
                print(f"\n{g['notify']('ok', f'{g['Config'].EDITION_LABEL} unlocked — launching SonyGo...')}")
                time.sleep(0.45)
                g["clear"]()
                return
            attempts += 1
            shake = random.choice(["INVALID KEY", "ACCESS DENIED", "TRY AGAIN"])
            print(g["notify"]("err", f"{shake} — attempt {attempts}"))
            time.sleep(0.85)
            g["clear"]()

    def welcome_splash():
        g["clear"]()
        w = g["Config"].PANEL_W
        accent = g["get_color"]()
        C = g["Config"].C
        theme = g["get_theme_entry"]()
        sparks = ["✦", "✧", "⋆", "★", "◇", "◆"]

        print(f"{C['BG']}{accent}")
        print(f"╔{'═' * w}╗")
        print(g["box_center"](f"{C['DIM']}{' '.join(sparks)}{C['RESET']}{C['BG']}"))
        print(g["box_center"](g["glow"]("WELCOME BACK")))
        print(g["box_center"](g["glow"](g["Config"].NAME.upper())))
        print(g["box_center"](
            f"{C['PURPLE']}═══ {g['Config'].VERSION} · {theme['icon']} {theme['name']} ═══{C['RESET']}{C['BG']}"
        ))
        print(g["box_center"](
            f"{C['GRAY']}{g['Config'].TOOL_COUNT} tools · {len(g['TABS'])} modules · {g['Config'].CREATOR}{C['RESET']}{C['BG']}"
        ))
        print(g["box_center"](f"{C['DIM']}{' '.join(sparks)}{C['RESET']}{C['BG']}"))
        print(f"╚{'═' * w}╝")
        print(C["RESET"] + C["BG"])
        g["pulse_text"]("Warming up engines...")
        print()
        time.sleep(0.3)
        g["clear"]()

    def loading_screen():
        welcome_splash()
        w = g["Config"].PANEL_W
        accent = g["get_color"]()
        C = g["Config"].C
        theme = g["get_theme_entry"]()
        spinners = ["◐", "◓", "◑", "◒", "◴", "◷"]
        modules = [
            ("SonyGo Core", 8), ("Theme Engine", 6), ("Discord Engine", 7),
            ("OSINT Intel", 8), ("Network Layer", 8), ("Pentest Engine", 7),
            ("Crypto Vault", 7), ("Web Analyzer", 7), ("Forensics Lab", 7),
            ("Social Intel", 7), ("Advanced Recon", 7), ("Dev Toolkit", 6),
            ("Data Suite", 6), ("UI Renderer", 8), ("Launch Prep", 6),
        ]

        print(f"{C['BG']}{accent}")
        print(f"╔{'═' * w}╗")
        print(g["box_center"](g["glow"]("◈ LOADING SONYGO ◈")))
        print(f"╠{'═' * w}╣")
        for line in g["LOGO"].strip().splitlines():
            print(g["box_center"](g["style"](line, theme["fg"])))
        print(f"╠{'─' * w}╣")
        print(g["box_center"](
            f"{theme['icon']} {theme['name']}  ·  {g['Config'].VERSION}  ·  {g['Config'].TOOL_COUNT} tools"
        ))
        print(f"╠{'═' * w}╣")
        print(g["box_center"](f"{C['GRAY']}Initializing modules...{C['RESET']}{C['BG']}"))
        print(f"╚{'═' * w}╝")
        print(C["RESET"] + C["BG"])
        print()

        total_steps = sum(weight for _, weight in modules)
        step = 0
        for name, weight in modules:
            for _ in range(weight):
                step += 1
                percent = int(step * 100 / total_steps)
                spin = spinners[step % len(spinners)]
                bar = g["progress_bar"](percent, width=40)
                if percent == 100:
                    tag = g["style"]("READY", "GREEN")
                elif percent > 70:
                    tag = g["style"]("SYNC", "CYAN")
                else:
                    tag = g["style"]("LOAD", "YELLOW")
                line = f" {spin}  {bar}  {tag}  {C['GRAY']}{name}{C['RESET']}{C['BG']}"
                sys.stdout.write(f"\r{C['BG']}{accent}{g['pad_line'](line, w + 6)}{C['RESET']}{C['BG']}")
                sys.stdout.flush()
                time.sleep(0.032)

        print(f"\r{C['BG']}{g['notify']('ok', f'{g['Config'].NAME} online — opening dashboard...')}{' ' * 18}{C['RESET']}{C['BG']}")
        time.sleep(0.5)
        g["clear"]()

    return {
        "feature_panel": feature_panel,
        "banner": banner,
        "navbar": navbar,
        "footer": footer,
        "home_dashboard": home_dashboard,
        "password_gate": password_gate,
        "welcome_splash": welcome_splash,
        "loading_screen": loading_screen,
    }
