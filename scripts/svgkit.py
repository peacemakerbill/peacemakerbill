"""Small helpers shared by the SVG builders. Standard library only."""
from html import escape

FONT = "'Segoe UI', system-ui, -apple-system, 'Helvetica Neue', Roboto, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# Palette. Dark cards with the brand colours already used on the profile.
BG0 = "#0b1220"
BG1 = "#101a31"
CARD = "#0f172a"
EDGE = "#1f2c49"
TEXT = "#e6edf3"
MUTED = "#8b9bb4"
BLUE = "#3b9eff"
BLUE_D = "#0a66c2"
GREEN = "#2ee59d"
GREEN_D = "#1da462"
ORANGE = "#ff6b35"
PURPLE = "#8b5cf6"
GOLD = "#f7df1e"
PINK = "#ff4d8d"
RED = "#ff5a5f"


def esc(s):
    return escape(str(s), quote=True)


def svg(width, height, body, defs="", style="", title=None, desc=None):
    t = f"<title>{esc(title)}</title>" if title else ""
    d = f"<desc>{esc(desc)}</desc>" if desc else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" fill="none">{t}{d}'
        f"<defs>{defs}</defs>"
        f"<style>{style}</style>"
        f"{body}</svg>\n"
    )


def _stops(stops):
    out = []
    for o, c, op in stops:
        extra = "" if op is None else ' stop-opacity="%s"' % op
        out.append('<stop offset="%s" stop-color="%s"%s/>' % (o, c, extra))
    return "".join(out)


def grad(id_, stops, x1="0", y1="0", x2="1", y2="0"):
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{_stops(stops)}</linearGradient>'


def radial(id_, stops, cx="0.5", cy="0.5", r="0.5"):
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{_stops(stops)}</radialGradient>'


def text(x, y, content, size=16, fill=TEXT, weight=400, anchor="start", family=FONT, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(content)}</text>'
    )


def mono_width(s, size):
    return round(len(s) * size * 0.6, 1)


def pill(x, y, label, color, size=13, pad=12, h=28, fg=None, opacity=0.16):
    w = round(len(label) * size * 0.58 + pad * 2, 1)
    fg = fg or color
    return (
        f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{color}" fill-opacity="{opacity}" '
        f'stroke="{color}" stroke-opacity="0.55"/>'
        f'<text x="{x + w/2}" y="{y + h/2 + size*0.35}" font-family="{FONT}" font-size="{size}" font-weight="600" '
        f'fill="{fg}" text-anchor="middle">{esc(label)}</text></g>'
    ), w


def typing_lines(x, y, lines, size, color, cycle=None, type_frac=0.42, hold_frac=0.40, cursor=True):
    """Types each line in turn, holds it, erases it, and loops. Pure SMIL, no scripts."""
    n = len(lines)
    cycle = cycle or n * 4.2
    out, clips = [], []
    for i, line in enumerate(lines):
        w = mono_width(line, size)
        a = i / n
        seg = 1 / n
        t0, t1, t2, t3 = a, a + seg * type_frac, a + seg * (type_frac + hold_frac), a + seg
        kt, vals = [], []

        def add(k, v):
            kt.append(f"{k:.4f}")
            vals.append(f"{v}")

        if t0 > 0:
            add(0, 0)
        add(t0, 0)
        add(t1, w)
        add(t2, w)
        add(t3, 0)
        if t3 < 1:
            add(1, 0)
        kts, vs = ";".join(kt), ";".join(vals)
        cid = f"tl{i}"
        clips.append(
            f'<clipPath id="{cid}"><rect x="{x}" y="{y - size - 4}" height="{size * 1.8}" width="0">'
            f'<animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" keyTimes="{kts}" values="{vs}"/></rect></clipPath>'
        )
        out.append(
            f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="600" fill="{color}" '
            f'textLength="{w}" lengthAdjust="spacingAndGlyphs" clip-path="url(#{cid})">{esc(line)}</text>'
        )
        if cursor:
            cx_vals = ";".join(f"{x + float(v):.1f}" for v in vals)
            out.append(
                f'<rect x="{x}" y="{y - size}" width="2.5" height="{size * 1.25}" rx="1" fill="{color}">'
                f'<animate attributeName="x" dur="{cycle}s" repeatCount="indefinite" keyTimes="{kts}" values="{cx_vals}"/>'
                f'<animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" keyTimes="{kts}" '
                f'values="{";".join("1" if float(v) > 0 else "0" for v in vals)}"/></rect>'
            )
    return "".join(clips), "".join(out)
