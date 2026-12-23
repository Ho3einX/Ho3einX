"""Animated code hero: white and gray code rain with a katana forged out of code.

    python tools/make_hero.py
"""
import math
import os
import random

from PIL import Image, ImageDraw

from make_assets import font_face, write, SRC, H, INK, PAPER, RED2

MONO = os.path.join(SRC, "IPAGothic.ttf")
SHO = os.path.join(SRC, "Shojumaru.ttf")
YUJI = os.path.join(SRC, "YujiBoku.ttf")

GLYPHS = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789ABCDEF<>{}[]=+-*/;:"
CODE = (
    "async def strike(target): session = await Client.connect(target) "
    "payload = bytes.fromhex(key) ^ salt for frame in session.stream(): "
    "if frame.ok: yield frame.decode() else: raise BladeError(frame) "
    "return Build(Break(Understand(Rebuild(target)))) "
)
W, HGT = 1600, 900


def rain(rnd):
    css, out = [], []
    step, size = 20, 18
    cols = W // step
    for i in range(cols):
        n = rnd.randint(14, 30)
        dur = rnd.uniform(5.5, 13)
        delay = -rnd.uniform(0, dur)
        length = n * size
        x = i * step + 4
        spans = []
        for k in range(n):
            ch = rnd.choice(GLYPHS)
            head = k == n - 1
            op = 1 if head else 0.12 + 0.7 * (k / n) ** 1.6
            col = PAPER if head else ("\x23B8B8B8" if rnd.random() < .5 else "\x23808080")
            spans.append('<tspan x="%d" y="%d" fill="%s" fill-opacity="%.2f">%s</tspan>' % (x, k * size, col, op, ch.replace("<", "&lt;").replace(">", "&gt;")))
        css.append(".c%d{animation:fall %.1fs linear %.1fs infinite;--l:-%dpx}" % (i, dur, delay, length))
        out.append('<text class="c%d">%s</text>' % (i, "".join(spans)))
    css.append("@keyframes fall{from{transform:translateY(var(--l))}to{transform:translateY(%dpx)}}" % (HGT + 40))
    return "".join(css), "".join(out)


def katana_mask():
    """Draw the katana shape at 1 px per unit, return the mask image and the blade centre line."""
    im = Image.new("L", (W, HGT), 0)
    part = Image.new("L", (W, HGT), 0)
    d, dp = ImageDraw.Draw(im), ImageDraw.Draw(part)
    hx, hy = 880, 850
    tx, ty = 1550, 60
    ang = math.atan2(ty - hy, tx - hx)
    ln = math.hypot(tx - hx, ty - hy)
    nx, ny = -math.sin(ang), math.cos(ang)
    ux, uy = math.cos(ang), math.sin(ang)

    def pt(t, off):
        bend = -60 * max(0, (t - .3) / .7) ** 2
        return (hx + ux * ln * t + nx * (off + bend), hy + uy * ln * t + ny * (off + bend))

    handle_end = .3
    top, bot = [], []
    steps = 120
    for s in range(steps + 1):
        t = handle_end + (1 - handle_end) * s / steps
        r = (t - handle_end) / (1 - handle_end)
        wdt = 46 * (1 - r ** 8) if r < .95 else 46 * (1 - r ** 8) * max(.05, 1 - (r - .95) / .05)
        top.append(pt(t, -wdt / 2))
        bot.append(pt(t, wdt / 2))
    d.polygon(top + bot[::-1], fill=255)
    dp.polygon(top + bot[::-1], fill=1)
    ht, hb = [], []
    for s in range(41):
        t = .02 + (handle_end - .055) * s / 40
        ht.append(pt(t, -24))
        hb.append(pt(t, 24))
    d.polygon(ht + hb[::-1], fill=255)
    dp.polygon(ht + hb[::-1], fill=2)
    cx, cy = pt(handle_end - .02, 0)
    pts = []
    for a in range(36):
        th = a / 36 * 2 * math.pi
        ex, ey = 70 * math.cos(th), 18 * math.sin(th)
        pts.append((cx + ex * nx + ey * ux, cy + ex * ny + ey * uy))
    d.polygon(pts, fill=255)
    dp.polygon(pts, fill=3)
    return im, part


def katana():
    im, part = katana_mask()
    cell_w, cell_h, size = 8, 11, 11
    code = CODE
    k = 0
    blade, hilt, guard = [], [], []
    for row in range(HGT // cell_h):
        for col in range(W // cell_w):
            x, y = col * cell_w + cell_w // 2, row * cell_h + cell_h // 2
            if im.getpixel((x, y)) < 128:
                continue
            p = part.getpixel((x, y))
            if p == 1:
                ch = code[k % len(code)]
                k += 1
                if ch == " ":
                    ch = "_"
                blade.append((col * cell_w, row * cell_h + size, ch))
            elif p == 2:
                hilt.append((col * cell_w, row * cell_h + size, "<>"[(row + col) % 2]))
            else:
                guard.append((col * cell_w, row * cell_h + size, "0"))
    used = set(code + "_<>0")

    def layer(items, fill, cls=""):
        return "".join('<text x="%d" y="%d"%s fill="%s">%s</text>' % (x, y, cls, fill, c.replace("<", "&lt;").replace(">", "&gt;"))
                       for x, y, c in items)

    body = '<g font-family="Mono,monospace" font-size="%d">' % size
    body += layer(guard, "\x239A9A9A")
    body += layer(hilt, "\x23707070")
    body += '<g fill="\x23E6E6E6">' + layer(blade, "\x23E6E6E6") + "</g>"
    flick = random.Random(9).sample(range(len(blade)), min(40, len(blade)))
    body += "".join('<text x="%d" y="%d" class="fk" style="animation-delay:-%.1fs" fill="%s">%s</text>'
                    % (blade[i][0], blade[i][1], (i % 7) * .6, PAPER, "1" if i % 2 else "0") for i in flick)
    body += "</g>"
    glint = ('<mask id="gm"><rect width="%d" height="%d" fill="black"/>'
             '<g class="gl"><rect x="-260" y="-200" width="120" height="1400" fill="white" transform="rotate(35)"/></g></mask>'
             '<g mask="url(\x23gm)" font-family="Mono,monospace" font-size="%d">%s</g>' % (W, HGT, size, layer(blade, "\x23FFFFFF")))
    return body + glint, used


def hero():
    rnd = random.Random(42)
    rcss, rsvg = rain(rnd)
    kat, used = katana()
    title = "CipherX"
    sub = "SOFTWARE ENGINEER · REVERSE ENGINEER · SECURITY RESEARCHER"
    line = "$ forging tools from raw bytes"
    foot = "github.com/Ho3einX"
    style = (font_face("Mono", MONO, GLYPHS + "".join(used) + sub + line + foot + "_") +
             font_face("Sho", SHO, title) + font_face("Yuji", YUJI, "侍") + rcss +
             ".gl{animation:gl 5s cubic-bezier(.6,0,.3,1) infinite}"
             "@keyframes gl{0%{transform:translateX(0)}60%,100%{transform:translateX(2200px)}}"
             ".fk{animation:fk 2.4s steps(1) infinite;opacity:0}@keyframes fk{0%,40%{opacity:0}41%,70%{opacity:1}71%{opacity:0}}"
             ".bk{animation:bk 1.1s steps(1) infinite}@keyframes bk{50%{opacity:0}}")
    body = ('<defs><clipPath id="fr"><rect width="%d" height="%d" rx="16"/></clipPath>'
            '<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="%s" stop-opacity=".92"/>'
            '<stop offset=".42" stop-color="%s" stop-opacity=".6"/><stop offset=".62" stop-color="%s" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="vg" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="%s" stop-opacity="0"/>'
            '<stop offset="1" stop-color="%s" stop-opacity=".85"/></radialGradient></defs>' % (W, HGT, INK, INK, INK, INK, INK))
    body += '<g clip-path="url(\x23fr)"><rect width="%d" height="%d" fill="%s"/>' % (W, HGT, INK)
    body += '<g font-family="Mono,monospace" font-size="18" opacity=".5">%s</g>' % rsvg
    body += '<rect width="%d" height="%d" fill="url(\x23sh)"/><rect width="%d" height="%d" fill="url(\x23vg)"/>' % (W, HGT, W, HGT)
    body += kat
    body += ('<text x="92" y="360" font-family="Sho,serif" font-size="118" fill="%s">%s</text>'
             '<text x="732" y="360" font-family="Yuji,serif" font-size="64" fill="%s">侍</text>'
             '<text x="96" y="420" font-family="Mono,monospace" font-size="19" letter-spacing="2" fill="\x23A8A8A8">%s</text>'
             '<text x="96" y="500" font-family="Mono,monospace" font-size="26" fill="%s">%s<tspan class="bk" fill="%s">_</tspan></text>'
             '<text x="%d" y="%d" text-anchor="end" font-family="Mono,monospace" font-size="18" fill="\x23808080">%s</text>'
             % (PAPER, title, RED2, sub, PAPER, line, RED2, W - 50, HGT - 40, foot))
    body += "</g>"
    write("hero.svg", W, HGT, style, body)


if __name__ == "__main__":
    hero()
