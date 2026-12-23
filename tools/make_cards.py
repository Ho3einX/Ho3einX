"""Builds the animated dark glass cards of the profile README.

Every card is a self contained SVG: subset fonts and cut out artwork are embedded,
so it renders the same on GitHub and loops forever. Run after make_assets.py:

    python tools/make_cards.py
"""
import base64
import io
import os
import random

from PIL import Image, ImageFont

from make_assets import font_face, particles, SRC, OUT, H

CUT = os.path.join(SRC, "cutouts")
SHO = os.path.join(SRC, "Shojumaru.ttf")
CAN = os.path.join(SRC, "Cantarell.ttf")
YUJI = os.path.join(SRC, "YujiBoku.ttf")

RED = H + "E01E2B"
RED_D = H + "8E0E18"
VIO = H + "7C3AED"
VIO_L = H + "A78BFA"
VIO_D = H + "2E1065"
INK = H + "0B0B0D"
CARD = H + "131018"
LINE = H + "2A2A31"
PAPER = H + "F2EFE8"
TEXT = H + "D8D4CC"
MUTED = H + "8D8891"

_measure = {}


def text_width(text, size, path=CAN):
    key = (path, size)
    if key not in _measure:
        _measure[key] = ImageFont.truetype(path, size * 4)
    return _measure[key].getlength(text) / 4


def wrap(text, size, width, path=CAN):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_width(trial, size, path) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cutout(name, height, quality=80):
    im = Image.open(os.path.join(CUT, name + ".png")).convert("RGBA")
    scale = height * 2 / im.size[1]
    if scale < 1:
        im = im.resize((round(im.size[0] * scale), round(im.size[1] * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=quality, method=6)
    w = im.size[0] * height / im.size[1]
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(), w


def base_css(w, h, r=26):
    perim = 2 * (w - 8 + h - 8)
    seg = min(520, perim / 5)
    return (
        "@keyframes sweep{to{stroke-dashoffset:-%.0f}}"
        ".sweep{stroke-dasharray:%.0f %.0f;animation:sweep 7s linear infinite}"
        "@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
        ".up{opacity:0;animation:up .8s cubic-bezier(.2,.8,.2,1) forwards}"
        "@keyframes float{0%%,100%%{transform:translateY(0)}50%%{transform:translateY(-12px)}}"
        ".float{animation:float 6s ease-in-out infinite}"
        "@keyframes glow{0%%,100%%{opacity:.35}50%%{opacity:.75}}"
        ".glow{animation:glow 4.5s ease-in-out infinite}"
        "@keyframes shine{0%%{transform:translateX(-%dpx)}60%%,100%%{transform:translateX(%dpx)}}"
        ".shine{animation:shine 6s ease-in-out infinite}"
        "@keyframes blink{50%%{opacity:0}}.caret{animation:blink 1s steps(1) infinite}"
        "@keyframes pulse{0%%,100%%{r:4}50%%{r:7}}.pulse{animation:pulse 2s ease-in-out infinite}"
        ".t{font-family:Sho,serif;fill:%s}.b{font-family:Can,sans-serif;fill:%s}.k{font-family:Yuji,serif}"
        % (perim, seg, perim - seg, w, w, PAPER, TEXT)
    )


def frame(w, h, r=26, glow_at=(0.82, 0.3)):
    gx, gy = glow_at
    u = "url(" + H
    return (
        '<defs>'
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + CARD + '"/>'
        '<stop offset="1" stop-color="' + INK + '"/></linearGradient>'
        '<radialGradient id="rg" cx="%.2f" cy="%.2f" r=".55"><stop offset="0" stop-color="%s" stop-opacity=".38"/>'
        '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (gx, gy, RED, RED) +
        '<radialGradient id="vg" cx="%.2f" cy="%.2f" r=".6"><stop offset="0" stop-color="%s" stop-opacity=".42"/>'
        '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (1 - gx, 1 - gy * .3, VIO, VIO) +
        '<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="' + PAPER + '" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="' + PAPER + '" stop-opacity=".07"/><stop offset="1" stop-color="' + PAPER + '" stop-opacity="0"/></linearGradient>'
        '<pattern id="grid" width="34" height="34" patternUnits="userSpaceOnUse"><path d="M34 0H0V34" fill="none" stroke="' + PAPER + '" stroke-opacity=".05"/></pattern>'
        '<clipPath id="cl"><rect x="4" y="4" width="%d" height="%d" rx="%d"/></clipPath></defs>' % (w - 8, h - 8, r) +
        '<rect x="4" y="4" width="%d" height="%d" rx="%d" fill="%sbg)"/>' % (w - 8, h - 8, r, u) +
        '<g clip-path="%scl)"><rect width="%d" height="%d" fill="%sgrid)"/>' % (u, w, h, u) +
        '<rect width="%d" height="%d" fill="%svg)"/>' % (w, h, u) +
        '<rect class="glow" width="%d" height="%d" fill="%srg)" opacity=".7"/>' % (w, h, u) +
        '<rect class="shine" x="0" y="0" width="%d" height="%d" fill="%ssh)" transform="skewX(-18)"/></g>' % (w // 3, h, u) +
        '<rect x="4.5" y="4.5" width="%d" height="%d" rx="%d" fill="none" stroke="%s" stroke-opacity=".9" stroke-width="1"/>' % (w - 9, h - 9, r, H + "241B30") +
        ''
    )


def tag(x, y, label, delay=0.0, cls="up", col=None):
    col = col or VIO_L
    tw = text_width(label, 15) + 28
    return ('<g class="%s" style="animation-delay:%.2fs"><rect x="%d" y="%d" width="%.0f" height="30" rx="15" fill="%s" fill-opacity=".14" stroke="%s" stroke-opacity=".55"/>'
            '<circle class="pulse" cx="%d" cy="%d" r="4" fill="%s"/>'
            '<text class="b" x="%d" y="%d" font-size="15" letter-spacing="1.6" style="fill:%s">%s</text></g>'
            % (cls, delay, x, y, tw + 14, VIO, VIO, x + 16, y + 15, RED, x + 28, y + 20, col, esc(label)))


def chip(x, y, label, delay, size=15):
    tw = text_width(label, size) + 26
    return ('<g class="up" style="animation-delay:%.2fs"><rect x="%.0f" y="%d" width="%.0f" height="%d" rx="%d" fill="%s" stroke="%s"/>'
            '<text class="b" x="%.0f" y="%d" font-size="%d">%s</text></g>'
            % (delay, x, y, tw, size + 17, (size + 17) // 2, H + "1D1628", H + "3B2A55", x + 13, y + size + 6, size, esc(label)), tw)


def write(name, w, h, fonts_text, body, extra_css=""):
    t_sho, t_can, t_yuji = fonts_text
    fonts = font_face("Sho", SHO, t_sho) + font_face("Can", CAN, t_can)
    if t_yuji:
        fonts += font_face("Yuji", YUJI, t_yuji)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%d" height="%d" '
           'viewBox="0 0 %d %d" role="img"><style>%s%s%s</style>%s%s</svg>'
           % (w, h, w, h, fonts, base_css(w, h), extra_css, frame(w, h), body))
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("%-26s %6d KB" % (name, len(svg) // 1024))


def about():
    w, h = 1600, 640
    intro = ("I'm CipherX, a software engineer who lives on both sides of the blade: I build applications "
             "and break them open to see how they really work. I move from the application layer down to "
             "protocols, binaries and memory, then turn what I learn into clean, typed, documented tools.")
    cols = [("ENGINEERING", ["Senior application engineering", "Software architecture & clean design",
                             "Android application engineering", "Windows desktop engineering",
                             "Linux systems & tooling", "Async SDKs for real world APIs"]),
            ("RESEARCH & SECURITY", ["Reverse engineering & binary analysis", "Protocol & API reverse engineering",
                                     "Web & application penetration testing", "Vulnerability research",
                                     "Mobile app analysis (APK, Smali, native)", "Anti debug & anti tamper concepts"])]
    img, iw = cutout("jin", 600)
    body, can = [], intro
    body.append(tag(64, 58, "WHO I AM"))
    body.append('<text class="t up" x="64" y="150" font-size="60" style="animation-delay:.15s">CipherX</text>')
    body.append('<text class="k up" x="%d" y="146" font-size="40" style="fill:%s;animation-delay:.3s">侍</text>' % (64 + text_width("CipherX", 60, SHO) + 16, RED))
    y = 200
    for i, line in enumerate(wrap(intro, 22, 760)):
        body.append('<text class="b up" x="64" y="%d" font-size="22" style="animation-delay:%.2fs">%s</text>' % (y, .4 + i * .12, esc(line)))
        y += 36
    y += 26
    for c, (head, items) in enumerate(cols):
        x = 64 + c * 430
        d0 = 1.0 + c * .25
        body.append('<g class="up" style="animation-delay:%.2fs"><rect x="%d" y="%d" width="4" height="22" rx="2" fill="%s"/>'
                    '<text class="t" x="%d" y="%d" font-size="21" letter-spacing="1.5">%s</text></g>' % (d0, x, y - 19, (RED, VIO)[c], x + 16, y, esc(head)))
        can += head
        for j, item in enumerate(items):
            yy = y + 40 + j * 35
            body.append('<g class="up" style="animation-delay:%.2fs"><path d="M%d %d l7 -6 l7 6 l-7 6z" fill="%s"/>'
                        '<text class="b" x="%d" y="%d" font-size="19">%s</text></g>'
                        % (d0 + .15 + j * .1, x + 2, yy - 6, (RED, VIO_L)[c], x + 24, yy, esc(item)))
            can += item
    moon = ('<defs><linearGradient id="mn" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
            '<circle class="glow" cx="1330" cy="300" r="220" fill="url(\x23mn)" fill-opacity=".45"/><circle cx="1330" cy="300" r="220" fill="none" stroke="%s" stroke-opacity=".4"/>' % (RED, VIO, VIO_L))
    pcss, pshapes = particles(22, w, h, 7, RED, (3, 6), (9, 16), (-260, -120), cls="lf", leaf=True)
    art = '<g clip-path="url(\x23cl)">%s<g class="float"><image href="%s" x="%.0f" y="%d" width="%.0f" height="600"/></g>%s</g>' % (moon, img, 1600 - iw + 30, 40, iw, pshapes)
    write("card-about.svg", w, h, ("CipherX" + can.upper(), can + "WHO I AM", "侍"), art + "".join(body), pcss)


def terminal():
    w, h = 1600, 400
    lines = [("cipherx", ":", ""), ("  name", ": ", "Ho3ein"), ("  based_in", ": ", "Iran"),
             ("  focus", ": ", "[application engineering, reverse engineering, security research]"),
             ("  platforms", ": ", "[Android, Windows, Linux]"),
             ("  forging_now", ": ", "[PyEitaa, RubX, DEXFORGE]"),
             ("  code", ": ", '"Build. Break. Understand. Rebuild."')]
    body = ['<rect x="4" y="4" width="%d" height="52" rx="26" fill="%s"/><rect x="4" y="30" width="%d" height="26" fill="%s"/>' % (w - 8, H + "17171C", w - 8, H + "17171C")]
    for i, c in enumerate([H + "FF5F56", H + "FFBD2E", H + "27C93F"]):
        body.append('<circle cx="%d" cy="30" r="8" fill="%s"/>' % (36 + i * 26, c))
    body.append('<text class="b" x="800" y="36" font-size="16" text-anchor="middle" style="fill:%s">~/cipherx/profile.yml</text>' % MUTED)
    text = "~/cipherx/profile.yml$ cat"
    css = []
    y = 104
    for i, (k, sep, v) in enumerate(lines):
        d = .3 + i * .35
        full = k + sep + v
        text += full
        n = len(full)
        body.append('<clipPath id="c%d"><rect x="70" y="%d" height="34" width="0">'
                    '<animate attributeName="width" from="0" to="%d" begin="%.2fs" dur="%.2fs" calcMode="discrete" fill="freeze" '
                    'values="%s"/></rect></clipPath>'
                    % (i, y - 26, int(text_width(full, 22) * 1.08 + 40), d, .3 + n * .03,
                       ";".join(str(int(text_width(full[:k], 22) * 1.08 + 4)) for k in range(0, n)) + ";%d" % int(text_width(full, 22) * 1.08 + 40)))
        vcol = H + "FFD27A" if v.startswith('"') else (H + "8FD3FF" if v.startswith("[") else PAPER)
        body.append('<text class="b" x="36" y="%d" font-size="16" style="fill:%s">%d</text>' % (y, MUTED, i + 1))
        body.append('<text class="b" x="70" y="%d" font-size="22" xml:space="preserve" clip-path="url(\x23c%d)"><tspan style="fill:%s">%s</tspan><tspan style="fill:%s">%s</tspan><tspan style="fill:%s">%s</tspan></text>'
                    % (y, i, VIO_L if i else RED, esc(k), MUTED, esc(sep), vcol, esc(v)))
        y += 38
    body.append('<rect class="caret" x="70" y="%d" width="12" height="24" fill="%s"/>' % (y - 24, RED))
    write("card-terminal.svg", w, h, ("x", text + "0123456789", ""), "".join(body), "".join(css))


def expertise():
    w, h = 1600, 640
    tiles = [("Binary analysis", "Native binaries, Windows PE internals, static & dynamic analysis", "解"),
             ("Low level", "x86 / x64 assembly, memory analysis, debugging", "心"),
             ("Reverse engineering", "Ghidra, x64dbg, binary patching, app modification", "刀"),
             ("Mobile research", "APK reversing, Smali, Android internals, protocol recovery", "忍"),
             ("Application security", "Web pentesting, vulnerability research, secure architecture", "武"),
             ("Game research", "Game internals, anti debug & anti tamper concepts", "戦")]
    img, iw = cutout("katana", 600)
    body = ['<g clip-path="url(\x23cl)" opacity=".5"><g class="float"><image href="%s" x="%.0f" y="20" width="%.0f" height="600"/></g></g>' % (img, w - iw - 30, iw)]
    body.append(tag(64, 50, "EXPERTISE"))
    tw, th, gap = 452, 230, 26
    can, sho, yuji = "EXPERTISE", "", ""
    for i, (title, desc, kan) in enumerate(tiles):
        x = 64 + (i % 3) * (tw + gap)
        y = 112 + (i // 3) * (th + gap)
        d = .2 + i * .15
        sho += title
        can += desc
        yuji += kan
        lines = wrap(desc, 19, tw - 56)
        t = ['<g class="up" style="animation-delay:%.2fs">' % d,
             '<rect x="%d" y="%d" width="%d" height="%d" rx="18" fill="%s" fill-opacity=".86" stroke="%s"/>' % (x, y, tw, th, H + "16121D", H + "2A2036"),
             '<rect x="%d" y="%d" width="56" height="4" rx="2" fill="%s"/>' % (x + 28, y + 26, (RED, VIO)[i % 2]),
             '<text class="k" x="%d" y="%d" font-size="74" text-anchor="end" style="fill:%s;fill-opacity:.22">%s</text>' % (x + tw - 22, y + 92, (RED, VIO_L)[i % 2], kan),
             '<text class="b" x="%d" y="%d" font-size="15" letter-spacing="2" style="fill:%s">0%d</text>' % (x + 28, y + 62, MUTED, i + 1),
             '<text class="t" x="%d" y="%d" font-size="27">%s</text>' % (x + 28, y + 104, esc(title))]
        for j, line in enumerate(lines):
            t.append('<text class="b" x="%d" y="%d" font-size="19" style="fill:%s">%s</text>' % (x + 28, y + 146 + j * 29, TEXT, esc(line)))
        t.append("</g>")
        body.append("".join(t))
    write("card-expertise.svg", w, h, (sho, can + "0123456789", yuji), "".join(body))


def arsenal():
    w, h = 1600, 400
    groups = [("REVERSE ENGINEERING", ["Ghidra", "x64dbg", "jadx", "apktool", "Frida", "Assembly x86/x64"]),
              ("SECURITY", ["Burp Suite", "Wireshark", "Nmap", "OWASP", "Kali Linux"]),
              ("BUILD", ["Python", "Rust", "Kotlin", "Dart / Flutter", "Tauri", "React", "Docker"])]
    body = [tag(64, 50, "ARSENAL")]
    can, sho = "ARSENAL", ""
    y = 140
    for g, (head, items) in enumerate(groups):
        sho += head
        body.append('<g class="up" style="animation-delay:%.2fs"><text class="t" x="64" y="%d" font-size="19" letter-spacing="1.5">%s</text></g>' % (.15 + g * .3, y + 4, head))
        x = 400
        for j, it in enumerate(items):
            s, tw = chip(x, y - 22, it, .3 + g * .3 + j * .07, 17)
            body.append(s)
            can += it
            x += tw + 14
        y += 82
    shadow, sw = cutout("shadow", 360)
    body.insert(0, '<g clip-path="url(\x23cl)" opacity=".85"><g class="float"><image href="%s" x="%.0f" y="40" width="%.0f" height="360"/></g></g>' % (shadow, w - sw + 40, sw))
    write("card-arsenal.svg", w, h, (sho, can, ""), "".join(body))


PROJECTS = [
    ("Messenger Frameworks & Bots", "Typed async SDKs and bots, built from protocol research", [
        ("PyEitaa", "Python framework for the Eitaa messenger: login, sessions, events, 440+ raw methods.", ["Python", "asyncio", "MTProto"], "pip install eitaax"),
        ("RubX", "Fully typed async framework for Rubika: user API, Bot API and Rubino.", ["Python", "asyncio", "typed"], ""),
        ("RubX-UserBot", "Modular, plugin based Rubika userbot built on RubX.", ["Python", "plugins", "SQLite"], ""),
        ("HaikX", "Telegram self bot with plugins, AI commands and backups.", ["Python", "Telegram"], ""),
        ("InstaX", "Async Instagram automation: commands, middleware, scheduler, workflows.", ["Python", "instagrapi"], ""),
    ]),
    ("FinTech API Clients", "Reverse engineered banking & exchange APIs as clean async clients", [
        ("Wepod", "Async client for the Wepod (Pasargad digital bank) API, 260 endpoints.", ["Python", "httpx", "async"], ""),
        ("ZypodBank", "Fast async client for the Zypod (Pasargad teen bank) API, 204 endpoints.", ["Python", "httpx", "async"], ""),
        ("bluFramework", "BluPy: unofficial Python client for the Blu Bank API.", ["Python", "API"], ""),
        ("Nobitex", "Client for the Nobitex crypto exchange API.", ["Python", "crypto"], ""),
    ]),
    ("Security, Reverse Engineering & OSINT", "Tools that open systems up and show how they work", [
        ("DEXFORGE", "Desktop APK workbench: inspect, edit Smali, read Java, rebuild, align, sign.", ["Rust", "Tauri 2", "React"], ""),
        ("osint-telegram", "TELEINT: evidence first Telegram OSINT framework with offline HTML reports.", ["Python", "OSINT"], ""),
        ("NetworkMapperPro", "Offline Android network mapper with port audit and an authorized web testing lab.", ["Flutter", "Dart"], ""),
        ("WifiMapper", "Privacy first Android app that maps nearby WiFi access points with GPS.", ["Flutter", "Dart"], ""),
        ("CryptoX", "Educational message vault with hand built cryptography in pure PHP.", ["PHP", "crypto"], ""),
    ]),
    ("Apps & Products", "Offline first, Persian first products for real businesses", [
        ("KarYar", "Business manager for salons, gyms, tutors and repair shops.", ["Flutter", "offline first"], ""),
        ("Gym", "Offline Android gym manager: members, plans, payments, SMS.", ["Flutter", "RTL"], ""),
        ("ANPR", "Vehicle and licence plate recognition with entry/exit log and speed estimation.", ["Python", "CV", "GPU"], ""),
        ("SchoolSmart", "School management for managers, teachers and students.", ["HTML", "web"], ""),
        ("KillZonePage", "Esports tournament platform front end.", ["HTML", "web"], ""),
    ]),
]
KANJI = ["道", "技", "忍", "武"]


def group_card(i, title, sub):
    w, h = 1600, 150
    body = ['<text class="k up" x="70" y="108" font-size="78" style="fill:%s">%s</text>' % ((RED, VIO_L)[i % 2], KANJI[i]),
            '<text class="b up" x="180" y="58" font-size="15" letter-spacing="3" style="fill:%s;animation-delay:.1s">0%d / 04</text>' % (MUTED, i + 1),
            '<text class="t up" x="180" y="98" font-size="34" style="animation-delay:.2s">%s</text>' % esc(title),
            '<text class="b up" x="180" y="128" font-size="18" style="fill:%s;animation-delay:.3s">%s</text>' % (MUTED, esc(sub))]
    write("card-group-%d.svg" % (i + 1), w, h, (title, sub + "0123456789/ ", KANJI[i]), "".join(body))


def project_card(slug, name, desc, stack, cmd, seed):
    w, h = 780, 250
    rnd = random.Random(seed)
    lines = wrap(desc, 19, w - 120)
    body = ['<text class="t up" x="40" y="74" font-size="32">%s</text>' % esc(name),
            '<g class="up" style="animation-delay:.1s"><circle cx="%d" cy="62" r="5" fill="%s"/><circle class="pulse" cx="%d" cy="62" r="4" fill="none" stroke="%s"/></g>'
            % (w - 54, RED, w - 54, RED),
            '<path class="up" d="M%d 50 l12 12 l-12 12" fill="none" stroke="%s" stroke-width="2.4" style="animation-delay:.15s"/>' % (w - 88, VIO_L)]
    for j, line in enumerate(lines[:3]):
        body.append('<text class="b up" x="40" y="%d" font-size="19" style="animation-delay:%.2fs">%s</text>' % (114 + j * 29, .2 + j * .1, esc(line)))
    x = 40
    y = h - 62
    can = desc + "".join(stack) + cmd
    for k, s in enumerate(stack):
        c, tw = chip(x, y, s, .5 + k * .08, 15)
        body.append(c)
        x += tw + 10
    if cmd:
        tw = text_width("$ " + cmd, 15) + 26
        body.append('<g class="up" style="animation-delay:.8s"><rect x="%.0f" y="%d" width="%.0f" height="32" rx="16" fill="%s" fill-opacity=".16" stroke="%s"/>'
                    '<text class="b" x="%.0f" y="%d" font-size="15" style="fill:%s">$ %s</text></g>'
                    % (w - 40 - tw, y, tw, RED, RED, w - 40 - tw + 13, y + 21, PAPER, esc(cmd)))
    write("project-%s.svg" % slug.lower(), w, h, (name, can + "$ ", ""), "".join(body))


def contact():
    w, h = 1600, 420
    img, iw = cutout("shadow", 400)
    rows = [("GitHub", "github.com/Ho3einX"), ("Email", "cipherho3einx@gmail.com"), ("Telegram", "@OrSaku")]
    body = ['<g clip-path="url(\x23cl)"><circle class="glow" cx="1330" cy="230" r="190" fill="%s" fill-opacity=".35"/>'
            '<g class="float"><image href="%s" x="%.0f" y="20" width="%.0f" height="400"/></g></g>' % (VIO, img, w - iw - 60, iw),
            tag(64, 50, "CONTACT"),
            '<text class="t up" x="64" y="146" font-size="46" style="animation-delay:.1s">Let\'s build something sharp</text>',
            '<text class="b up" x="64" y="186" font-size="21" style="fill:%s;animation-delay:.2s">Open to collaboration on SDKs, reverse engineering research and security reviews.</text>' % MUTED]
    can = "CONTACT Open to collaboration on SDKs, reverse engineering research and security reviews."
    for i, (k, v) in enumerate(rows):
        x = 64 + i * 330
        can += k + v
        body.append('<g class="up" style="animation-delay:%.2fs"><rect x="%d" y="238" width="310" height="104" rx="18" fill="%s" stroke="%s"/>'
                    '<text class="b" x="%d" y="276" font-size="15" letter-spacing="2" style="fill:%s">%s</text>'
                    '<text class="b" x="%d" y="314" font-size="20" style="fill:%s">%s</text></g>'
                    % (.35 + i * .15, x, H + "16121D", H + "2A2036", x + 24, (RED, VIO_L, RED)[i], k.upper(), x + 24, PAPER, esc(v)))
    write("card-contact.svg", w, h, ("Let's build something sharp", can + can.upper(), ""), "".join(body))


if __name__ == "__main__":
    about()
    terminal()
    arsenal()
    expertise()
    for i, (title, sub, items) in enumerate(PROJECTS):
        group_card(i, title, sub)
        for n, (name, desc, stack, cmd) in enumerate(items):
            project_card(name, name, desc, stack, cmd, i * 10 + n)
    contact()
