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

from make_assets import font_face, particles, brush, topic_fx, TOPIC_CSS, SRC, OUT, H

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
LINE = H + "8D8891"
PAPER = H + "F2EFE8"
TEXT = H + "D8D4CC"
MUTED = H + "8D8891"

STILL = "*{animation:none!important}.up,.ik,.pt{opacity:1!important;transform:none!important}"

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
        "@keyframes paint{0%%{transform:scaleX(0)}18%%,88%%{transform:scaleX(1)}100%%{transform:scaleX(1);opacity:0}}"
        ".pt{transform-origin:0 0;transform-box:fill-box;animation:paint 7s cubic-bezier(.7,0,.2,1) infinite}"
        "@keyframes ink{0%%,10%%{opacity:0}24%%,90%%{opacity:1}100%%{opacity:0}}.ik{animation:ink 7s infinite}"
        "@keyframes blink{50%%{opacity:0}}.caret{animation:blink 1s steps(1) infinite}"
        "@keyframes pulse{0%%,100%%{r:4}50%%{r:7}}.pulse{animation:pulse 2s ease-in-out infinite}"
        ".t{font-family:Sho,serif;fill:%s}.b{font-family:Can,sans-serif;fill:%s}.k{font-family:Yuji,serif}"
        % (perim, seg, perim - seg, w, w, PAPER, TEXT)
    )


def frame(w, h, r=26, glow_at=None):
    return '<defs><clipPath id="cl"><rect x="0" y="0" width="%d" height="%d" rx="%d"/></clipPath></defs>' % (w, h, r)


def ink(x, y, text, size, seed, delay=0.0):
    """A title painted on a dry brush stroke, the same look as the section headers."""
    tw = text_width(text, size, SHO)
    bh = size * 1.75
    bw = tw + size * 1.9
    d, sc = brush(bw, bh, seed)
    return ('<g style="animation-delay:%.2fs"><g transform="translate(%.0f %.0f)"><path class="pt" d="%s" fill="%s" style="animation-delay:%.2fs"/>'
            '<path class="pt" d="%s" stroke="%s" stroke-opacity=".25" stroke-width="1.4" style="animation-delay:%.2fs"/></g>'
            '<text class="ik" x="%.0f" y="%.0f" font-family="Sho,serif" font-size="%d" fill="%s" style="animation-delay:%.2fs">%s</text></g>'
            % (delay, x - size * .8, y - size * .36, d, PAPER, delay, sc, INK, delay, x, y, size, INK, delay, esc(text)))


def topic_title(x, y, text, size, seed, uid):
    tw = text_width(text, size, SHO)
    bh = size * 1.75
    bw = tw + size * 2.8
    d, sc = brush(bw, bh, seed)
    sheen, slash = topic_fx(d, bw, bh, uid)
    return ('<g transform="translate(%.0f %.0f)"><path d="%s" fill="%s"/>%s<path d="%s" stroke="%s" stroke-opacity=".25" stroke-width="1.4"/>%s</g>'
            '<text x="%.0f" y="%.0f" font-family="Sho,serif" font-size="%d" fill="%s">%s</text>'
            % (x - size * .8, y - size * .36, d, PAPER, sheen, sc, INK, slash, x, y, size, INK, esc(text)))


def enso(cx, cy, r, col, delay=0.0):
    return ('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="14" stroke-linecap="round" stroke-opacity=".75" '
            'stroke-dasharray="%.0f 400" transform="rotate(-70 %d %d)"/>'
            '<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="3" stroke-opacity=".5" stroke-dasharray="%.0f 900" transform="rotate(120 %d %d)"/>'
            % (cx, cy, r, col, 2 * 3.1416 * r * .78, cx, cy, cx, cy, r - 16, VIO, 2 * 3.1416 * (r - 16) * .45, cx, cy))


def tag(x, y, label, delay=0.0, cls="up", col=None):
    col = col or VIO_L
    tw = text_width(label, 15) + 28
    return ('<g class="%s" style="animation-delay:%.2fs"><rect x="%d" y="%d" width="%.0f" height="30" rx="15" fill="none" stroke="%s" stroke-opacity=".6"/>'
            '<circle class="pulse" cx="%d" cy="%d" r="4" fill="%s"/>'
            '<text class="b" x="%d" y="%d" font-size="15" letter-spacing="1.6" style="fill:%s">%s</text></g>'
            % (cls, delay, x, y, tw + 14, LINE, x + 16, y + 15, RED, x + 28, y + 20, col, esc(label)))


def chip(x, y, label, delay, size=15):
    tw = text_width(label, size) + 26
    return ('<g class="up" style="animation-delay:%.2fs"><rect x="%.0f" y="%d" width="%.0f" height="%d" rx="%d" fill="%s" stroke="%s"/>'
            '<text class="b" x="%.0f" y="%d" font-size="%d">%s</text></g>'
            % (delay, x, y, tw, size + 17, (size + 17) // 2, "none", H + "8D8891\" stroke-opacity=\".45", x + 13, y + size + 6, size, esc(label)), tw)


def write(name, w, h, fonts_text, body, extra_css="", animate=False):
    t_sho, t_can, t_yuji = fonts_text
    fonts = font_face("Sho", SHO, t_sho) + font_face("Can", CAN, t_can)
    if t_yuji:
        fonts += font_face("Yuji", YUJI, t_yuji)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%d" height="%d" '
           'viewBox="0 0 %d %d" role="img"><style>%s%s%s</style>%s%s</svg>'
           % (w, h, w, h, fonts, base_css(w, h), extra_css + ("" if animate else STILL), frame(w, h), body))
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("%-26s %6d KB" % (name, len(svg) // 1024))


def about():
    w, h = 1600, 580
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
    body.append(ink(100, 112, "CipherX", 56, 11))
    body.append('<text class="k up" x="%d" y="110" font-size="44" style="fill:%s;animation-delay:.3s">侍</text>' % (100 + text_width("CipherX", 56, SHO) + 60, RED))
    y = 172
    for i, line in enumerate(wrap(intro, 22, 1360)):
        body.append('<text class="b up" x="64" y="%d" font-size="22" style="animation-delay:%.2fs">%s</text>' % (y, .4 + i * .12, esc(line)))
        y += 36
    y += 26
    for c, (head, items) in enumerate(cols):
        x = 64 + c * 720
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
    moon = enso(1330, 300, 220, RED)
    pcss, pshapes = "", ""
    art = ""
    write("card-about.svg", w, h, ("CipherX" + can.upper(), can + "WHO I AM", "侍"), art + "".join(body), pcss)


def terminal():
    w, h = 1600, 400
    lines = [("cipherx", ":", ""), ("  name", ": ", "Ho3ein"), ("  based_in", ": ", "Iran"),
             ("  focus", ": ", "[application engineering, reverse engineering, security research]"),
             ("  platforms", ": ", "[Android, Windows, Linux]"),
             ("  forging_now", ": ", "[PyEitaa, RubX, DEXFORGE]"),
             ("  code", ": ", '"Build. Break. Understand. Rebuild."')]
    body = ['<rect x="4" y="4" width="%d" height="%d" rx="20" fill="none" stroke="%s" stroke-opacity=".35"/><path d="M4 56H%d" stroke="%s" stroke-opacity=".35"/>' % (w - 8, h - 8, LINE, w - 4, LINE)]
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
        body.append('<text class="b" x="70" y="%d" font-size="22" xml:space="preserve" data-l="%d"><tspan style="fill:%s">%s</tspan><tspan style="fill:%s">%s</tspan><tspan style="fill:%s">%s</tspan></text>'
                    % (y, i, VIO_L if i else RED, esc(k), MUTED, esc(sep), vcol, esc(v)))
        y += 38
    write("card-terminal.svg", w, h, ("x", text + "0123456789", ""), "".join(body), "".join(css))


def expertise():
    w, h = 1600, 552
    tiles = [("Binary analysis", "Native binaries, Windows PE internals, static & dynamic analysis", "解"),
             ("Low level", "x86 / x64 assembly, memory analysis, debugging", "心"),
             ("Reverse engineering", "Ghidra, x64dbg, binary patching, app modification", "刀"),
             ("Mobile research", "APK reversing, Smali, Android internals, protocol recovery", "忍"),
             ("Application security", "Web pentesting, vulnerability research, secure architecture", "武"),
             ("Game research", "Game internals, anti debug & anti tamper concepts", "戦")]
    img, iw = cutout("katana", 600)
    body = []
    tw, th, gap = 474, 230, 26
    can, sho, yuji = "EXPERTISE", "", ""
    for i, (title, desc, kan) in enumerate(tiles):
        x = 64 + (i % 3) * (tw + gap)
        y = 30 + (i // 3) * (th + gap)
        d = .2 + i * .15
        sho += title
        can += desc
        yuji += kan
        lines = wrap(desc, 19, tw - 56)
        t = ['<g class="up" style="animation-delay:%.2fs">' % d,
             '<rect x="%d" y="%d" width="%d" height="%d" rx="18" fill="none" stroke="%s" stroke-opacity=".3"/>' % (x, y, tw, th, LINE),
             '<rect x="%d" y="%d" width="56" height="4" rx="2" fill="%s"/>' % (x + 28, y + 26, (RED, VIO)[i % 2]),
             '<text class="k" x="%d" y="%d" font-size="74" text-anchor="end" style="fill:%s;fill-opacity:.22">%s</text>' % (x + tw - 22, y + 92, (RED, VIO_L)[i % 2], kan),
             '<text class="b" x="%d" y="%d" font-size="15" letter-spacing="2" style="fill:%s">0%d</text>' % (x + 28, y + 58, MUTED, i + 1),
             ink(x + 40, y + 106, title, 24, 30 + i, .3 + i * .4)]
        for j, line in enumerate(lines):
            t.append('<text class="b" x="%d" y="%d" font-size="19" style="fill:%s">%s</text>' % (x + 28, y + 160 + j * 29, TEXT, esc(line)))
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
    body = ['<g class="fl"><text class="k" x="70" y="108" font-size="78" style="fill:%s">%s</text></g>' % ((RED, VIO_L)[i % 2], KANJI[i]),
            '<text class="b up" x="180" y="44" font-size="15" letter-spacing="3" style="fill:%s;animation-delay:.1s">0%d / 04</text>' % (MUTED, i + 1),
            topic_title(200, 98, title, 30, 50 + i, "g%d" % i),
            '<text class="b up" x="180" y="143" font-size="18" style="fill:%s;animation-delay:.3s">%s</text>' % (MUTED, esc(sub))]
    from coderain import strip
    rc, rs, ru = strip(1080, 1600, 150, 90 + i, prefix="m")
    body.insert(0, '<g font-family="Mono,monospace" font-size="15" opacity=".45">%s</g>' % rs)
    write("card-group-%d.svg" % (i + 1), w, h, (title, sub + "0123456789/ ", KANJI[i]), "".join(body).replace(" up\"", "\""),
          TOPIC_CSS + ".up{opacity:1!important;animation:none!important}" + rc + font_face("Mono", os.path.join(SRC, "IPAGothic.ttf"), ru), animate=True)


def project_card(slug, name, desc, stack, cmd, seed):
    w, h = 780, 250
    rnd = random.Random(seed)
    lines = wrap(desc, 19, w - 120)
    body = [ink(56, 74, name, 30, seed + 100),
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
        body.append('<g class="up" style="animation-delay:.8s"><rect x="%.0f" y="%d" width="%.0f" height="32" rx="16" fill="none" stroke="%s"/>'
                    '<text class="b" x="%.0f" y="%d" font-size="15" style="fill:%s">$ %s</text></g>'
                    % (w - 40 - tw, y, tw, RED, w - 40 - tw + 13, y + 21, PAPER, esc(cmd)))
    write("project-%s.svg" % slug.lower(), w, h, (name, can + "$ ", ""), "".join(body))


def contact():
    w, h = 1600, 360
    img, iw = cutout("shadow", 400)
    rows = [("GitHub", "github.com/Ho3einX"), ("Email", "cipherho3einx@gmail.com"), ("Telegram", "@OrSaku")]
    body = [
            ink(96, 88, "Let's build something sharp", 42, 77),
            '<text class="b up" x="64" y="146" font-size="21" style="fill:%s;animation-delay:.2s">Open to collaboration on SDKs, reverse engineering research and security reviews.</text>' % MUTED]
    can = "CONTACT Open to collaboration on SDKs, reverse engineering research and security reviews."
    for i, (k, v) in enumerate(rows):
        x = 64 + i * 490
        can += k + v
        body.append('<g class="up" style="animation-delay:%.2fs"><rect x="%d" y="190" width="470" height="104" rx="18" fill="none" stroke="%s" stroke-opacity=".35"/>'
                    '<text class="b" x="%d" y="228" font-size="15" letter-spacing="2" style="fill:%s">%s</text>'
                    '<text class="b" x="%d" y="266" font-size="20" style="fill:%s">%s</text></g>'
                    % (.35 + i * .15, x, LINE, x + 24, (RED, VIO_L, RED)[i], k.upper(), x + 24, PAPER, esc(v)))
    write("card-contact.svg", w, h, ("Let's build something sharp", can + can.upper(), ""), "".join(body))


LABELS = [("languages", "LANGUAGES"), ("mobile", "MOBILE & DESKTOP"), ("web", "WEB & BACKEND"),
          ("systems", "SYSTEMS & SECURITY"), ("tools", "TOOLS & DEVOPS")]


def label(i, key, text):
    w, h = 520, 44
    tw = text_width(text, 18)
    x = (w - tw) / 2
    col = (RED, VIO_L)[i % 2]
    body = ('<rect x="%.0f" y="12" width="4" height="22" rx="2" fill="%s"/>'
            '<text class="b" x="%.0f" y="30" font-size="18" letter-spacing="3" style="fill:%s">%s</text>'
            % (x - 22, col, x, TEXT, esc(text)))
    write("label-%s.svg" % key, w, h, ("x", text, ""), body)


if __name__ == "__main__":
    for i, (key, text) in enumerate(LABELS):
        label(i, key, text)
    about()

    expertise()
    for i, (title, sub, items) in enumerate(PROJECTS):
        group_card(i, title, sub)
        for n, (name, desc, stack, cmd) in enumerate(items):
            project_card(name, name, desc, stack, cmd, i * 10 + n)
    contact()
