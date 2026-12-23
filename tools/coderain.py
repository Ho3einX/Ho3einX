"""Shared white and gray code rain used by the hero and the topic headers."""
import random

GLYPHS = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789ABCDEF{}[]=+-*/;:"
HEAD = "\x23F2EFE8"
TONES = ("\x23B8B8B8", "\x23808080")


def strip(x0, x1, h, seed, step=18, size=15, prefix="m", fade=True):
    """Columns of falling glyphs between x0 and x1. Returns (css, svg, glyphs used)."""
    rnd = random.Random(seed)
    css, out, used = [], [], set()
    cols = int((x1 - x0) // step)
    for i in range(cols):
        n = rnd.randint(5, 10)
        dur = rnd.uniform(3.5, 8)
        delay = -rnd.uniform(0, dur)
        length = n * size
        x = x0 + i * step
        edge = min(1, i / max(1, cols * .35)) if fade else 1
        spans = []
        for k in range(n):
            ch = rnd.choice(GLYPHS)
            used.add(ch)
            head = k == n - 1
            op = (1 if head else 0.15 + 0.6 * (k / n) ** 1.5) * edge
            col = HEAD if head else rnd.choice(TONES)
            spans.append('<tspan x="%d" y="%d" fill="%s" fill-opacity="%.2f">%s</tspan>' % (x, k * size, col, op, ch))
        css.append(".%s%d{animation:%sf %.1fs linear %.1fs infinite;--l:-%dpx}" % (prefix, i, prefix, dur, delay, length))
        out.append('<text class="%s%d">%s</text>' % (prefix, i, "".join(spans)))
    css.append("@keyframes %sf{from{transform:translateY(var(--l))}to{transform:translateY(%dpx)}}" % (prefix, h + 20))
    return "".join(css), "".join(out), "".join(sorted(used))
