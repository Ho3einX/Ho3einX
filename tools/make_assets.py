"""Generates the animated SVG artwork of the profile README (assets folder)."""
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
os.makedirs(OUT, exist_ok=True)

BG0, BG1 = "%23050307", "%23140309"
C = {
    "bg0": "\x23050307", "bg1": "\x23120309", "crimson": "\x23E1062C", "blood": "\x23FF2E4D",
    "violet": "\x238B5CF6", "lilac": "\x23C4A1FF", "steel": "\x23ECEAF4", "muted": "\x239A93AD",
    "dark": "\x230B0710", "gold": "\x23C9A45C",
}
SANS = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono',Consolas,'Courier New',monospace"
JP = "'Noto Serif JP','Yu Mincho','Hiragino Mincho ProN','MS Mincho',serif"


def write(name, body, w, h):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
           'fill="none" role="img">%s</svg>' % (w, h, w, h, body))
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(name, len(svg))


def petals(n, w, h, seed, colors, size=(6, 13), dur=(7, 14)):
    rnd = random.Random(seed)
    css, shapes = [], []
    for i in range(n):
        x = rnd.uniform(0, w)
        d = rnd.uniform(*dur)
        delay = -rnd.uniform(0, d)
        s = rnd.uniform(*size)
        drift = rnd.uniform(-160, 60)
        spin = rnd.choice([-1, 1]) * rnd.randint(200, 540)
        col = rnd.choice(colors)
        op = rnd.uniform(0.45, 0.95)
        css.append("@keyframes p%d{0%%{transform:translate(%.0fpx,-30px) rotate(0deg);opacity:0}"
                   "10%%{opacity:%.2f}90%%{opacity:%.2f}100%%{transform:translate(%.0fpx,%dpx) rotate(%ddeg);opacity:0}}"
                   ".p%d{animation:p%d %.2fs linear %.2fs infinite}"
                   % (i, x, op, op, x + drift, h + 30, spin, i, i, d, delay))
        shapes.append('<g class="p%d"><path d="M0 0 C %.1f %.1f %.1f %.1f 0 %.1f C %.1f %.1f %.1f %.1f 0 0Z" fill="%s"/></g>'
                      % (i, s * .7, s * .2, s * .6, s * .9, s * 1.2, -s * .6, s * .9, -s * .7, s * .2, col))
    return "".join(css), "".join(shapes)


def katana(x0, y, length, scale=1.0, sweep_id="sw", sweep_dur=3.2):
    """Horizontal katana: handle on the left, blade to the right, slight curve."""
    s = scale
    hx = x0
    handle_len = 150 * s
    tsuba_x = hx + handle_len
    blade_end = x0 + length
    curve = 10 * s
    blade = ("M %.1f %.1f Q %.1f %.1f %.1f %.1f L %.1f %.1f Q %.1f %.1f %.1f %.1f Z"
             % (tsuba_x + 10 * s, y - 5 * s,
                (tsuba_x + blade_end) / 2, y - 5 * s - curve, blade_end, y - 2 * s - curve * 1.6,
                blade_end - 40 * s, y + 4 * s - curve * 1.2,
                (tsuba_x + blade_end) / 2, y + 6 * s - curve, tsuba_x + 10 * s, y + 6 * s))
    hamon_pts = []
    n = 26
    for i in range(n + 1):
        t = i / n
        x = tsuba_x + 18 * s + t * (blade_end - tsuba_x - 70 * s)
        yy = y + 1.5 * s - curve * (4 * t * (1 - t)) * 1.0 - t * curve * 0.4 + math.sin(i * 1.7) * 1.4 * s
        hamon_pts.append("%.1f %.1f" % (x, yy))
    hamon = "M " + " L ".join(hamon_pts)
    wraps = "".join('<path d="M %.1f %.1f l %.1f %.1f l %.1f %.1f l %.1f %.1f Z" fill="%s" opacity=".9"/>'
                    % (hx + 14 * s + k * 17 * s, y, 8 * s, -6 * s, 8 * s, 6 * s, -8 * s, 6 * s, C["crimson"])
                    for k in range(7))
    parts = [
        '<defs><linearGradient id="bl%s" x1="0" x2="1"><stop offset="0" stop-color="\x23C9CBD6"/>'
        '<stop offset=".5" stop-color="\x23F7F7FB"/><stop offset="1" stop-color="\x239EA2B4"/></linearGradient>'
        '<linearGradient id="%s" x1="0" x2="1"><stop offset="0" stop-color="\x23fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="\x23fff" stop-opacity=".95"/><stop offset="1" stop-color="\x23fff" stop-opacity="0"/>'
        '</linearGradient><clipPath id="cl%s"><path d="%s"/></clipPath></defs>' % (sweep_id, sweep_id, sweep_id, blade),
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="\x23141018" stroke="%s" stroke-width="1"/>'
        % (hx, y - 7 * s, handle_len - 14 * s, 14 * s, 5 * s, C["crimson"]),
        wraps,
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s"/>' % (hx - 8 * s, y - 8 * s, 10 * s, 16 * s, C["gold"]),
        '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="\x23120d16" stroke="%s" stroke-width="2"/>'
        % (tsuba_x - 4 * s, y, 7 * s, 20 * s, C["gold"]),
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (tsuba_x + 3 * s, y - 6 * s, 9 * s, 12 * s, C["gold"]),
        '<path d="%s" fill="url(\x23bl%s)"/>' % (blade, sweep_id),
        '<path d="%s" clip-path="url(\x23cl%s)" stroke="\x23ffffff" stroke-opacity=".55" stroke-width="%.1f"/>' % (hamon, sweep_id, 1.1 * s),
        '<g clip-path="url(\x23cl%s)"><rect class="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(\x23%s)"/></g>'
        % (sweep_id, sweep_id, tsuba_x - 120 * s, y - 40 * s, 120 * s, 80 * s, sweep_id),
    ]
    css = ("@keyframes k%s{0%%{transform:translateX(0)}60%%,100%%{transform:translateX(%.0fpx)}}"
           ".%s{animation:k%s %.1fs cubic-bezier(.6,0,.2,1) infinite}" % (sweep_id, length - handle_len + 140 * s,
                                                                         sweep_id, sweep_id, sweep_dur))
    return css, "".join(parts)


def hero():
    w, h = 1200, 440
    pcss, pshapes = petals(34, w, h, 7, [C["crimson"], C["blood"], C["violet"], C["lilac"], "\x23ff8fa3"])
    rnd = random.Random(3)
    stars = "".join('<circle class="tw%d" cx="%.0f" cy="%.0f" r="%.1f" fill="\x23fff"/>'
                    % (i % 4, rnd.uniform(0, w), rnd.uniform(0, h * .55), rnd.uniform(.5, 1.4)) for i in range(70))
    mountains = ('<path d="M0 340 L120 270 L210 310 L330 220 L450 300 L560 250 L690 320 L820 240 L930 300 L1050 230 L1200 300 L1200 440 L0 440Z" fill="\x230d0812"/>'
                 '<path d="M0 380 L160 320 L300 360 L420 300 L560 370 L700 330 L860 380 L1000 320 L1200 370 L1200 440 L0 440Z" fill="\x23090510"/>')
    torii = ('<g transform="translate(1040 268)" fill="%s" opacity=".95">'
             '<rect x="0" y="0" width="120" height="9" rx="3"/><rect x="-10" y="-9" width="140" height="8" rx="4"/>'
             '<rect x="12" y="18" width="96" height="6"/><rect x="18" y="0" width="9" height="104"/>'
             '<rect x="93" y="0" width="9" height="104"/></g>' % C["crimson"])
    kcss, kbody = katana(110, 372, 860, 1.0, "hsw", 3.6)
    css = (
        pcss + kcss +
        "@keyframes tw{0%,100%{opacity:.15}50%{opacity:.9}}"
        ".tw0{animation:tw 3s infinite}.tw1{animation:tw 4.2s .7s infinite}.tw2{animation:tw 5s 1.4s infinite}.tw3{animation:tw 3.6s 2s infinite}"
        "@keyframes halo{0%,100%{opacity:.55;transform:scale(1)}50%{opacity:.95;transform:scale(1.06)}}"
        ".halo{transform-origin:860px 150px;animation:halo 5s ease-in-out infinite}"
        "@keyframes gl1{0%,86%,100%{transform:translate(0,0)}88%{transform:translate(-6px,2px)}90%{transform:translate(5px,-2px)}92%{transform:translate(-3px,0)}}"
        "@keyframes gl2{0%,86%,100%{transform:translate(0,0)}88%{transform:translate(6px,-2px)}90%{transform:translate(-5px,2px)}92%{transform:translate(3px,0)}}"
        ".g1{animation:gl1 4s steps(1) infinite}.g2{animation:gl2 4s steps(1) infinite}"
        "@keyframes slash{0%,70%{stroke-dashoffset:1400;opacity:0}72%{opacity:1}80%{stroke-dashoffset:0;opacity:1}92%,100%{stroke-dashoffset:0;opacity:0}}"
        ".slash{stroke-dasharray:1400;animation:slash 4s ease-out infinite}"
        "@keyframes flash{0%,76%,100%{opacity:0}79%{opacity:.22}84%{opacity:0}}.flash{animation:flash 4s infinite}"
        "@keyframes up{0%{opacity:0;transform:translateY(14px)}100%{opacity:1;transform:translateY(0)}}"
        ".sub{animation:up 1.4s ease-out both}"
        "@keyframes cur{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:cur 1s steps(1) infinite}"
        "@keyframes vt{0%,100%{opacity:.35}50%{opacity:.9}}.vt{animation:vt 6s ease-in-out infinite}"
    )
    body = (
        "<style>%s</style>" % css +
        '<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="\x23050307"/>'
        '<stop offset=".7" stop-color="\x23150510"/><stop offset="1" stop-color="\x23070409"/></linearGradient>'
        '<radialGradient id="moon" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="\x23ff4560"/>'
        '<stop offset=".7" stop-color="\x23c2001f"/><stop offset="1" stop-color="\x237a0014"/></radialGradient>'
        '<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset=".35" stop-color="%s" stop-opacity=".55"/>'
        '<stop offset=".6" stop-color="%s" stop-opacity=".22"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="\x23ffffff"/><stop offset=".55" stop-color="\x23ffd6dd"/>'
        '<stop offset="1" stop-color="%s"/></linearGradient>'
        '<linearGradient id="sl" x1="0" x2="1"><stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset=".5" stop-color="\x23fff"/>'
        '<stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient></defs>' % (C["violet"], C["crimson"], C["crimson"], C["blood"], C["violet"], C["crimson"]) +
        '<rect width="%d" height="%d" rx="18" fill="url(\x23bg)"/>' % (w, h) +
        stars +
        '<circle class="halo" cx="860" cy="150" r="150" fill="url(\x23halo)"/>'
        '<circle cx="860" cy="150" r="78" fill="url(\x23moon)"/>'
        '<path d="M800 128 q30 -8 60 4 M830 170 q30 6 70 -6" stroke="\x23ff7a8c" stroke-opacity=".35" stroke-width="3"/>' +
        mountains + torii +
        '<g class="vt" font-family="%s" font-size="30" fill="%s" text-anchor="middle">'
        '<text x="1160" y="70">赤</text><text x="1160" y="110">い</text><text x="1160" y="150">侍</text></g>' % (JP, C["crimson"]) +
        '<text x="60" y="80" font-family="%s" font-size="14" letter-spacing="6" fill="%s">// THE CRIMSON RONIN</text>' % (MONO, C["lilac"]) +
        '<g font-family="%s" font-weight="800" font-size="118" letter-spacing="2">' % SANS +
        '<text class="g1" x="56" y="200" fill="%s" opacity=".75">Ho3einX</text>' % C["violet"] +
        '<text class="g2" x="56" y="200" fill="%s" opacity=".75">Ho3einX</text>' % C["crimson"] +
        '<text x="56" y="200" fill="url(\x23name)">Ho3einX</text></g>'
        '<g class="sub"><text x="60" y="246" font-family="%s" font-size="17" letter-spacing="3" fill="%s">'
        'APPLICATION ENGINEER  ·  REVERSE ENGINEER  ·  SECURITY RESEARCHER</text>' % (MONO, C["steel"]) +
        '<text x="60" y="280" font-family="%s" font-size="15" fill="%s">&gt; build. break. understand. rebuild.'
        '<tspan class="cur" fill="%s"> ▌</tspan></text></g>' % (MONO, C["muted"], C["blood"]) +
        kbody +
        '<path class="slash" d="M-40 420 L1240 40" stroke="url(\x23sl)" stroke-width="5" stroke-linecap="round"/>'
        '<rect class="flash" width="%d" height="%d" rx="18" fill="\x23fff"/>' % (w, h) +
        pshapes +
        '<rect x=".5" y=".5" width="%d" height="%d" rx="18" stroke="%s" stroke-opacity=".45"/>' % (w - 1, h - 1, C["crimson"])
    )
    write("hero.svg", body, w, h)


def divider():
    w, h = 1200, 60
    kcss, kbody = katana(150, 30, 900, 0.85, "dsw", 4.0)
    css = kcss + ("@keyframes glow{0%,100%{opacity:.25}50%{opacity:.7}}.gl{animation:glow 4s ease-in-out infinite}")
    body = ("<style>%s</style>" % css +
            '<defs><linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="%s" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient></defs>'
            % (C["violet"], C["crimson"], C["violet"]) +
            '<rect class="gl" x="0" y="29" width="%d" height="2" fill="url(\x23ln)"/>' % w + kbody)
    write("divider.svg", body, w, h)


SECTIONS = [
    ("about", "壱", "THE WARRIOR'S CODE", "己を知る · who I am"),
    ("identity", "弐", "PROFESSIONAL IDENTITY", "道 · the path"),
    ("arsenal", "参", "TECHNICAL ARSENAL", "武器 · languages, frameworks & tools"),
    ("expertise", "肆", "REVERSE ENGINEERING & SECURITY", "解析 · where I dig deep"),
    ("projects", "伍", "THE FORGE", "鍛冶 · projects by category"),
    ("stats", "陸", "BATTLE RECORD", "戦績 · GitHub activity"),
    ("contact", "漆", "SUMMON THE RONIN", "連絡 · contact & network"),
]


def section(key, num, title, sub, idx):
    w, h = 1200, 110
    title = title.replace("&", "&amp;")
    sub = sub.replace("&", "&amp;")
    accent = C["crimson"] if idx % 2 == 0 else C["violet"]
    other = C["violet"] if idx % 2 == 0 else C["crimson"]
    css = ("@keyframes draw{0%{stroke-dashoffset:520}45%,80%{stroke-dashoffset:0}100%{stroke-dashoffset:-520}}"
           ".ul{stroke-dasharray:520;animation:draw 5s ease-in-out infinite}"
           "@keyframes enso{0%{stroke-dashoffset:300;opacity:.2}40%,85%{stroke-dashoffset:22;opacity:1}100%{stroke-dashoffset:22;opacity:.2}}"
           ".en{stroke-dasharray:300;animation:enso 5s ease-in-out infinite}"
           "@keyframes pulse{0%,100%{opacity:.6}50%{opacity:1}}.pl{animation:pulse 3s ease-in-out infinite}")
    body = ("<style>%s</style>" % css +
            '<circle class="en" cx="70" cy="55" r="40" stroke="%s" stroke-width="5" stroke-linecap="round" transform="rotate(-80 70 55)"/>' % accent +
            '<text class="pl" x="70" y="68" text-anchor="middle" font-family="%s" font-size="38" font-weight="700" fill="%s">%s</text>' % (JP, C["steel"], num) +
            '<text x="135" y="55" font-family="%s" font-size="32" font-weight="800" letter-spacing="3" fill="%s">%s</text>' % (SANS, C["steel"], title) +
            '<text x="137" y="84" font-family="%s" font-size="14" letter-spacing="2" fill="%s">%s</text>' % (MONO, C["muted"], sub) +
            '<path class="ul" d="M135 98 L655 98" stroke="%s" stroke-width="3" stroke-linecap="round"/>' % accent +
            '<path d="M135 98 L1180 98" stroke="%s" stroke-opacity=".18" stroke-width="1"/>' % other +
            '<path d="M1150 30 l20 -14 M1150 50 l30 -22 M1160 60 l20 -14" stroke="%s" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"/>' % other)
    write("section-%s.svg" % key, body, w, h)


def footer():
    w, h = 1200, 300
    pcss, pshapes = petals(22, w, h, 11, [C["crimson"], C["violet"], C["blood"], C["lilac"]], (5, 10), (6, 11))
    css = pcss + (
        "@keyframes enso{0%{stroke-dashoffset:820;opacity:0}8%{opacity:1}50%,85%{stroke-dashoffset:60;opacity:1}100%{stroke-dashoffset:60;opacity:0}}"
        ".en{stroke-dasharray:820;animation:enso 6s cubic-bezier(.5,0,.2,1) infinite}"
        "@keyframes fade{0%,20%{opacity:0}40%,85%{opacity:1}100%{opacity:0}}.fd{animation:fade 6s infinite}")
    body = ("<style>%s</style>" % css +
            '<defs><linearGradient id="fb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="\x23050307" stop-opacity="0"/>'
            '<stop offset="1" stop-color="\x23180610"/></linearGradient>'
            '<linearGradient id="es" x1="0" x2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
            % (C["crimson"], C["violet"]) +
            '<rect width="%d" height="%d" rx="18" fill="url(\x23fb)"/>' % (w, h) +
            '<circle class="en" cx="600" cy="130" r="120" stroke="url(\x23es)" stroke-width="14" stroke-linecap="round" transform="rotate(-100 600 130)"/>'
            '<text class="fd" x="600" y="150" text-anchor="middle" font-family="%s" font-size="44" font-weight="700" fill="%s" letter-spacing="4">一刀両断</text>' % (JP, C["steel"]) +
            '<text x="600" y="282" text-anchor="middle" font-family="%s" font-size="13" letter-spacing="4" fill="%s">'
            'UNDERSTAND SYSTEMS AT THE LOWEST LEVEL  ·  ENGINEER WITH PRECISION AT THE HIGHEST</text>' % (MONO, C["muted"]) +
            pshapes)
    write("footer.svg", body, w, h)


if __name__ == "__main__":
    hero()
    divider()
    for i, s in enumerate(SECTIONS):
        section(*s, idx=i)
    footer()
