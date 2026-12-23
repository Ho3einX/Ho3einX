"""Builds the animated SVG artwork of the profile README.

Every scene embeds a 4K still (webp) plus subset fonts, so it renders the same
everywhere and loops forever. Sources live in tools/src (see SOURCES.md).
"""
import base64
import io
import os
import random

from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "src")
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

H = "\x23"
RED = H + "C1121F"
RED2 = H + "E01E2B"
INK = H + "0B0B0D"
PAPER = H + "F2EFE8"
MUTED = H + "B9B4AA"


def font_face(family, path, text):
    font = TTFont(path)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    sub = subset.Subsetter(opts)
    sub.populate(text=text + " ")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2')}" % (family, data)


def still(name, width=3840, crop=None, quality=82, crop_y=0.45):
    im = Image.open(os.path.join(SRC, name)).convert("RGB")
    if crop:
        w, h = im.size
        tw, th = crop
        target = tw / th
        if w / h > target:
            nw = int(h * target)
            x = (w - nw) // 2
            im = im.crop((x, 0, x + nw, h))
        else:
            nh = int(w / target)
            y = int((h - nh) * crop_y)
            im = im.crop((0, y, w, y + nh))
    if im.size[0] > width:
        im = im.resize((width, round(im.size[1] * width / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(), im.size


def brush(w, h, seed, taper=True):
    """A rough dry brush stroke as a path, from x=0 to x=w, centred on y=0."""
    rnd = random.Random(seed)
    top, bottom = [], []
    steps = 60
    for i in range(steps + 1):
        x = w * i / steps
        t = i / steps
        thick = h / 2
        if taper and t > .82:
            thick *= max(.08, 1 - (t - .82) / .18)
        if t < .03:
            thick *= .7 + t * 10
        top.append((x, -thick + rnd.uniform(-2.2, 2.2)))
        bottom.append((x, thick + rnd.uniform(-2.2, 2.2)))
    d = "M %.1f %.1f " % top[0] + " ".join("L %.1f %.1f" % p for p in top[1:])
    d += " " + " ".join("L %.1f %.1f" % p for p in reversed(bottom)) + " Z"
    scratches = []
    for _ in range(9):
        y = rnd.uniform(-h * .35, h * .35)
        x0 = rnd.uniform(w * .05, w * .6)
        scratches.append("M %.1f %.1f L %.1f %.1f" % (x0, y, x0 + rnd.uniform(w * .1, w * .35), y + rnd.uniform(-1, 1)))
    return d, " ".join(scratches)


VIOLET = H + "7C3AED"
TOPIC_CSS = (
    "@keyframes sw{0%{transform:translateX(-220px)}70%,100%{transform:translateX(var(--bw))}}"
    ".sw{animation:sw 4.8s cubic-bezier(.6,0,.3,1) infinite}"
    "@keyframes sl{0%{stroke-dashoffset:var(--sl)}40%,62%{stroke-dashoffset:0}100%{stroke-dashoffset:calc(var(--sl) * -1)}}"
    ".sl{animation:sl 4.8s ease-in-out infinite}"
    "@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}.fl{animation:fl 4.8s ease-in-out infinite}")


def topic_fx(bd, bw, bh, uid):
    """Readable topic motion: a red sheen across the brush and a blade slash under it. Text never fades."""
    sheen = ('<clipPath id="bc%s"><path d="%s"/></clipPath><g clip-path="url(%sbc%s)"><g class="sw" style="--bw:%dpx">'
             '<rect x="0" y="%d" width="70" height="%d" fill="%s" fill-opacity=".28" transform="skewX(-24)"/>'
             '<rect x="84" y="%d" width="18" height="%d" fill="%s" fill-opacity=".22" transform="skewX(-24)"/></g></g>'
             % (uid, bd, H, uid, bw + 220, -bh, bh * 2, RED2, -bh, bh * 2, VIOLET))
    ln = bw * .9
    slash = ('<path class="sl" style="--sl:%.0f;stroke-dasharray:%.0f" d="M 10 %.0f L %.0f %.0f" stroke="%s" stroke-width="3" '
             'stroke-linecap="round" fill="none"/>' % (ln, ln, bh / 2 + 9, ln + 10, bh / 2 + 4, RED2))
    return sheen, slash


def particles(n, w, h, seed, color, size=(1.2, 3.2), dur=(9, 18), wind=(-220, -60), cls="sn", leaf=False):
    rnd = random.Random(seed)
    css, shapes = [], []
    for i in range(n):
        x = rnd.uniform(0, w + 200)
        d = rnd.uniform(*dur)
        delay = -rnd.uniform(0, d)
        s = rnd.uniform(*size)
        dx = rnd.uniform(*wind)
        op = rnd.uniform(.35, .9)
        spin = rnd.choice([-1, 1]) * rnd.randint(180, 720) if leaf else 0
        css.append("@keyframes %s%d{0%%{transform:translate(%.0fpx,-20px) rotate(0deg);opacity:0}12%%{opacity:%.2f}"
                   "88%%{opacity:%.2f}100%%{transform:translate(%.0fpx,%.0fpx) rotate(%ddeg);opacity:0}}"
                   ".%s%d{animation:%s%d %.1fs linear %.1fs infinite}"
                   % (cls, i, x, op, op, x + dx, h + 20, spin, cls, i, cls, i, d, delay))
        if leaf:
            shape = ('<path d="M0 0 C %.1f %.1f %.1f %.1f 0 %.1f C %.1f %.1f %.1f %.1f 0 0Z" fill="%s"/>'
                     % (s * .8, s * .3, s * .7, s, s * 1.4, -s * .7, s, -s * .8, s * .3, color))
        else:
            shape = '<circle r="%.1f" fill="%s"/>' % (s, color)
        shapes.append('<g class="%s%d">%s</g>' % (cls, i, shape))
    return "".join(css), "".join(shapes)


def write(name, w, h, style, body):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%d" height="%d" '
           'viewBox="0 0 %d %d" role="img"><style>%s</style>%s</svg>' % (w, h, w, h, style, body))
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("%-22s %6d KB" % (name, len(svg) // 1024))


def hero():
    w, h = 1600, 900
    img, _ = still("katana.webp", 3840)
    title = "CipherX"
    items = ["APPLICATION ENGINEERING", "REVERSE ENGINEERING", "SECURITY RESEARCH", "Reboot / Shutdown"]
    small = "SOFTWARE ENGINEER · REVERSE ENGINEER · SECURITY RESEARCHER Use the and keys to select github.com/Ho3einX ↑↓"
    fonts = (font_face("Sho", os.path.join(SRC, "Shojumaru.ttf"), title) +
             font_face("Can", os.path.join(SRC, "Cantarell.ttf"), "".join(items) + small) +
             font_face("Yuji", os.path.join(SRC, "YujiBoku.ttf"), "侍"))
    pcss, pshapes = "", ""
    x0, y0, step = 92, 430, 72
    bd, bs = brush(560, 52, 21)
    n = len(items)
    hold = 2.2
    move = .45
    total = n * (hold + move)
    key_t, vals = [], []
    t = 0.0
    for i in range(n + 1):
        idx = i % n
        y = idx * step
        if i == 0:
            key_t.append(0)
            vals.append("0 %d" % y)
            t = hold
            key_t.append(t / total)
            vals.append("0 %d" % y)
            continue
        t += move
        key_t.append(min(1, t / total))
        vals.append("0 %d" % y)
        if i < n:
            t += hold
            key_t.append(t / total)
            vals.append("0 %d" % y)
    key_t[-1] = 1
    anim = ('<animateTransform attributeName="transform" type="translate" dur="%.2fs" repeatCount="indefinite" '
            'keyTimes="%s" values="%s"/>' % (total, ";".join("%.4f" % k for k in key_t), ";".join(vals)))
    anim = ""
    style = fonts + (
        ".it{font-family:Can,'Segoe UI',sans-serif;font-size:30px;letter-spacing:1.5px}"
    )
    menu_light = "".join('<text class="it" x="%d" y="%d" fill="%s">%s</text>' % (x0 + 22, y0 + i * step + 11, PAPER, s)
                         for i, s in enumerate(items))
    menu_dark = "".join('<text class="it" x="%d" y="%d" fill="%s">%s</text>' % (x0 + 22, y0 + i * step + 11, INK, s)
                        for i, s in enumerate(items))
    body = (
        '<defs><linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="%s" stop-opacity=".78"/>'
        '<stop offset=".45" stop-color="%s" stop-opacity=".25"/><stop offset=".7" stop-color="%s" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="vg" x1="0" y1="0" x2="0" y2="1"><stop offset=".6" stop-color="%s" stop-opacity="0"/>'
        '<stop offset="1" stop-color="%s" stop-opacity=".7"/></linearGradient>'
        '<clipPath id="frame"><rect width="%d" height="%d" rx="14"/></clipPath>'
        '<clipPath id="sel"><path transform="translate(%d %d)" d="%s">%s</path></clipPath></defs>'
        % (INK, INK, INK, INK, INK, w, h, x0, y0, bd, anim)
    )
    body += '<g clip-path="url(%sframe)">' % H
    body += '<image class="bg" href="%s" xlink:href="%s" width="%d" height="%d" preserveAspectRatio="xMidYMid slice"/>' % (img, img, w, h)
    body += '<rect width="%d" height="%d" fill="url(%ssh)"/><rect width="%d" height="%d" fill="url(%svg)"/>' % (w, h, H, w, h, H)
    body += pshapes
    body += ('<g class="ti"><text x="%d" y="225" font-family="Sho,serif" font-size="118" fill="%s">%s</text>'
             '<text x="%d" y="225" font-family="Yuji,serif" font-size="64" fill="%s">侍</text>'
             '<text x="%d" y="285" font-family="Can,sans-serif" font-size="19" letter-spacing="3" fill="%s">'
             'SOFTWARE ENGINEER · REVERSE ENGINEER · SECURITY RESEARCHER</text></g>'
             % (x0, PAPER, title, x0 + 640, RED2, x0 + 4, MUTED))
    body += '<g transform="translate(%d %d)"><g><path d="%s" fill="%s" opacity=".96"/>' % (x0, y0, bd, PAPER)
    body += '<path d="%s" stroke="%s" stroke-opacity=".25" stroke-width="1.4"/>%s</g></g>' % (bs, INK, anim)
    body += menu_light
    body += '<g clip-path="url(%ssel)">%s</g>' % (H, menu_dark)
    body += ('<text x="%d" y="%d" font-family="Can,sans-serif" font-size="19" fill="%s" opacity=".8">'
             'Use the ↑ and ↓ keys to select<tspan class="bk" fill="%s"> _</tspan></text>'
             % (x0 + 22, h - 70, MUTED, RED2))
    body += ('<text x="%d" y="%d" text-anchor="end" font-family="Can,sans-serif" font-size="19" fill="%s" opacity=".8">'
             'github.com/Ho3einX</text>' % (w - 60, h - 70, MUTED))
    body += "</g>"
    write("hero.svg", w, h, style, body)


def scene(name, src, title, sub, kanji, seed, leaves=True, crop=(21, 9), align="left", crop_y=0.45):
    w, h = 1600, int(1600 * crop[1] / crop[0])
    img, _ = still(src, 3840, crop, crop_y=crop_y)
    fonts = (font_face("Sho", os.path.join(SRC, "Shojumaru.ttf"), title) +
             font_face("Can", os.path.join(SRC, "Cantarell.ttf"), sub) +
             font_face("Yuji", os.path.join(SRC, "YujiBoku.ttf"), kanji))
    lcss, lshapes = particles(22 if leaves else 0, w, h, seed, RED2, (5, 10), (8, 15), (-320, -120), "lf", True)
    scss, sshapes = particles(26, w, h, seed + 1, PAPER, (.8, 2.2), (10, 18), (-200, -80), "sn")
    x = 70 if align == "left" else w - 70
    anchor = "start" if align == "left" else "end"
    bd, _ = brush(110, 8, seed + 5)
    style = fonts + lcss + scss + (
        "@keyframes kb{0%{transform:scale(1.0) translateX(0)}100%{transform:scale(1.07) translateX(-14px)}}"
        ".bg{transform-origin:50% 50%;animation:kb 22s ease-in-out infinite alternate}"
        "@keyframes cap{0%,8%{opacity:0;transform:translateY(10px)}22%,84%{opacity:1;transform:translateY(0)}100%{opacity:0}}"
        ".cap{animation:cap 9s ease-in-out infinite}")
    body = ('<defs><clipPath id="fr"><rect width="%d" height="%d" rx="14"/></clipPath>'
            '<linearGradient id="vg" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="%s" stop-opacity="0"/>'
            '<stop offset="1" stop-color="%s" stop-opacity=".85"/></linearGradient></defs>' % (w, h, INK, INK))
    body += '<g clip-path="url(%sfr)">' % H
    body += '<image class="bg" href="%s" xlink:href="%s" width="%d" height="%d" preserveAspectRatio="xMidYMid slice"/>' % (img, img, w, h)
    body += '<rect width="%d" height="%d" fill="url(%svg)"/>' % (w, h, H)
    body += lshapes + sshapes
    bx = x if align == "left" else x - 110
    body += ('<g class="cap"><text x="%d" y="%d" text-anchor="%s" font-family="Sho,serif" font-size="56" fill="%s">%s</text>'
             '<g transform="translate(%d %d)"><path d="%s" fill="%s"/></g>'
             '<text x="%d" y="%d" text-anchor="%s" font-family="Can,sans-serif" font-size="20" letter-spacing="4" fill="%s">%s</text>'
             '<text x="%d" y="%d" text-anchor="%s" font-family="Yuji,serif" font-size="34" fill="%s">%s</text></g>'
             % (x, h - 120, anchor, PAPER, title, bx, h - 92, bd, RED2, x, h - 52, anchor, MUTED, sub,
                w - 70 if align == "left" else 70, 80, "end" if align == "left" else "start", RED2, kanji))
    body += "</g>"
    write(name, w, h, style, body)


def section(key, title, kanji, sub, seed):
    from coderain import strip
    w, h = 1600, 150
    fonts = (font_face("Sho", os.path.join(SRC, "Shojumaru.ttf"), title) +
             font_face("Can", os.path.join(SRC, "Cantarell.ttf"), sub) +
             font_face("Yuji", os.path.join(SRC, "YujiBoku.ttf"), kanji))
    bw = 120 + len(title) * 34
    bd, bs = brush(bw, 82, seed)
    sheen, slash = topic_fx(bd, bw, 82, key)
    rc, rs, ru = strip(1080, 1600, 150, seed, prefix="m")
    style = fonts + font_face("Mono", os.path.join(SRC, "IPAGothic.ttf"), ru) + TOPIC_CSS + rc
    body = ('<g font-family="Mono,monospace" font-size="15" opacity=".45">%s</g>' % rs)
    body += ('<g transform="translate(40 66)"><path d="%s" fill="%s"/>%s'
            '<path d="%s" stroke="%s" stroke-opacity=".25" stroke-width="1.4"/>%s</g>' % (bd, PAPER, sheen, bs, INK, slash))
    body += ('<text x="78" y="86" font-family="Sho,serif" font-size="46" fill="%s">%s</text>' % (INK, title))
    body += ('<g class="fl"><text x="%d" y="88" font-family="Yuji,serif" font-size="46" fill="%s">%s</text></g>' % (bw + 80, RED2, kanji))
    body += ('<text x="%d" y="88" font-family="Can,sans-serif" font-size="20" letter-spacing="4" fill="%s">%s</text>'
             % (bw + 80 + 60 * len(kanji), MUTED, sub.replace("&", "&amp;")))
    write("section-%s.svg" % key, w, h, style, body)


def tagline():
    w, h = 1600, 96
    l1 = "// Application Engineer · Reverse Engineering & Binary Analysis · Security Research"
    l2 = "Android | Windows | Linux  ·  build · break · understand · rebuild"
    style = font_face("Mono", os.path.join(SRC, "IPAGothic.ttf"), l1 + l2) + font_face("Yuji", os.path.join(SRC, "YujiBoku.ttf"), "侍")
    body = ('<text x="800" y="38" text-anchor="middle" font-family="Mono,monospace" font-size="22" fill="%s">%s</text>'
            '<text x="800" y="78" text-anchor="middle" font-family="Mono,monospace" font-size="18" fill="%s">%s</text>'
            % (H + "D8D8D8", l1.replace("&", "&amp;"), MUTED, l2))
    write("tagline.svg", w, h, style, body)


SECTIONS = [
    ("about", "Who I Am", "己", "THE PERSON BEHIND THE CODE"),
    ("arsenal", "Arsenal", "武器", "LANGUAGES · FRAMEWORKS · TOOLS"),
    ("expertise", "Expertise", "解析", "REVERSE ENGINEERING & SECURITY"),
    ("projects", "The Forge", "鍛冶", "PROJECTS BY CATEGORY"),
    ("stats", "Record", "戦績", "GITHUB ACTIVITY"),
    ("contact", "Contact", "連絡", "SUMMON CIPHERX"),
]

if __name__ == "__main__":
    for old in os.listdir(OUT):
        os.remove(os.path.join(OUT, old))
    hero()
    scene("scene-ronin.svg", "masked-ronin.webp", "The Way of the Code", "BUILD · BREAK · UNDERSTAND · REBUILD", "道", 31,
          leaves=True, crop=(21, 9))
    scene("scene-jin.svg", "jin-red-leaves.webp", "Forged in Silence", "TRAIN IN SILENCE · STRIKE WITH PRECISION", "鍛",
          41, leaves=True, crop=(21, 9), align="right")
    scene("scene-shadow.svg", "shadow-ronin.webp", "CipherX", "UNDERSTAND SYSTEMS AT THE LOWEST LEVEL", "影", 51,
          leaves=True, crop=(21, 9), crop_y=0.08)
    for i, s in enumerate(SECTIONS):
        section(*s, seed=60 + i)
