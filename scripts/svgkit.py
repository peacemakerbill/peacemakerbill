"""Shared helpers for the profile pictures. Standard library only.

Design rules, kept deliberately plain:
  * flat shapes, 1px borders, no gradients, no glow, no blur
  * neutral greys plus one blue accent, and green only for status and the contribution map
  * fonts are embedded as small data subsets (fontdata.py) and fall back to system fonts, so nothing is fetched from outside
  * one stylesheet that switches to dark colours by itself (prefers-color-scheme), so every picture suits both themes
  * motion only where it explains something: a request moving through services, cells appearing
  * nothing starts invisible: every animation begins from a visible state, so a renderer that never advances the clock
    (link previews, screenshots, some browsers) still shows the full picture
"""
from html import escape

SANS = "'Inter G', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono G', ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEME = f"""
svg{{--bg:#ffffff;--panel:#f6f8fa;--line:#d1d9e0;--ink:#1f2328;--dim:#59636e;--accent:#0969da;--ok:#1a7f37;
--c0:#eaeef2;--c1:#aceebb;--c2:#4ac26b;--c3:#2da44e;--c4:#116329}}
@media (prefers-color-scheme:dark){{svg{{--bg:#0d1117;--panel:#151b23;--line:#3d444d;--ink:#f0f6fc;--dim:#9198a1;--accent:#4493f8;--ok:#3fb950;
--c0:#161b22;--c1:#0e4429;--c2:#006d32;--c3:#26a641;--c4:#39d353}}}}
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}} .disp{{font-family:'Space Grotesk G',{SANS}}}
.ink{{fill:var(--ink)}} .dim{{fill:var(--dim)}} .acc{{fill:var(--accent)}} .ok{{fill:var(--ok)}}
.panel{{fill:var(--panel);stroke:var(--line)}} .card{{fill:none;stroke:var(--line)}} .hit{{fill:none;stroke:var(--accent)}}
.ln{{stroke:var(--line);fill:none}} .lna{{stroke:var(--accent);fill:none}} .dot{{fill:var(--accent)}}
.c0{{fill:var(--c0)}} .c1{{fill:var(--c1)}} .c2{{fill:var(--c2)}} .c3{{fill:var(--c3)}} .c4{{fill:var(--c4)}}
.b{{font-weight:600}} .bb{{font-weight:700}}
@keyframes flow{{to{{stroke-dashoffset:-16}}}}
@keyframes rise{{from{{transform:translateY(6px)}}to{{transform:none}}}}
@keyframes fade{{from{{opacity:.25}}to{{opacity:1}}}}
.flow{{stroke-dasharray:4 4;animation:flow 1.4s linear infinite}}
.rise{{animation:rise .6s ease-out backwards}}
.fade{{animation:fade .5s ease-out backwards}}
@media (prefers-reduced-motion:reduce){{.flow,.rise,.fade{{animation:none}}}}
"""


def esc(s):
    return escape(str(s), quote=True)


def font_css(*keys):
    """@font-face rules for the named faces in fontdata.FACES, with the font data inline."""
    if not keys:
        return ""
    from fontdata import FACES
    return "".join(f"@font-face{{font-family:'{FACES[k][0]}';font-weight:{FACES[k][1]};font-style:normal;"
                   f"src:url(data:font/woff2;base64,{FACES[k][2]}) format('woff2')}}" for k in keys)


def svg(width, height, body, title, desc="", extra_style="", fonts=()):
    d = f"<desc>{esc(desc)}</desc>" if desc else ""
    extra_style = font_css(*fonts) + extra_style
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>{d}<style>{THEME}{extra_style}</style>{body}</svg>\n')


def T(x, y, s, cls="ink", size=14, anchor="start", mono=False, extra=""):
    """One line of text. cls is a space separated list of the classes above."""
    fam = "mono" if mono else "sans"
    return (f'<text x="{x}" y="{y}" class="{fam} {cls}" font-size="{size}" '
            f'{"" if anchor == "start" else f"text-anchor={chr(34)}{anchor}{chr(34)} "}{extra}>{esc(s)}</text>')


def rect(x, y, w, h, cls="card", r=6, extra=""):
    # +0.5 keeps a 1px border on whole pixels, which is what makes thin lines look crisp
    x, y, w, h = float(x), float(y), float(w), float(h)
    return f'<rect x="{x + 0.5:g}" y="{y + 0.5:g}" width="{w - 1:g}" height="{h - 1:g}" rx="{r}" class="{cls}" {extra}/>'


def wrap(s, width=62, lines=3):
    """Greedy word wrap with an ellipsis when the text does not fit. width is characters per line."""
    words, out, line = (s or "").split(), [], ""
    for w in words:
        if len(line) + len(w) + (1 if line else 0) > width:
            out.append(line)
            line = w
            if len(out) == lines:
                break
        else:
            line = f"{line} {w}".strip()
    if len(out) < lines and line:
        out.append(line)
    full = " ".join(words)
    if len(out) == lines and len(" ".join(out)) < len(full):
        cut = out[-1][: width - 3]
        if " " in cut and not out[-1][len(cut) - 0:len(cut) + 1] in (" ", ""):
            cut = cut[: cut.rindex(" ")]
        out[-1] = cut.rstrip(" ,.;:") + "..."
    return out
