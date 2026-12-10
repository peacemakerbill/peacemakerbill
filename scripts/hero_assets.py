"""The animated pictures at the top of the profile: header, ticker, highlights, now strip and section divider.

Run through build_assets.py. Standard library only. Same rules as svgkit.py: flat shapes, no glow, the page's own light and dark
colours, and every animation begins from a visible state so a renderer that never advances the clock still shows the whole
picture. All motion is SMIL or CSS, which GitHub draws inside an image tag. Nothing here runs a script.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import T, esc, rect, svg  # noqa

W = 880

# Every animation in these pictures stops when the viewer asks their system for reduced motion.
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def keyed(times, values):
    return f'keyTimes="{";".join(f"{t:.3f}" for t in times)}" values="{";".join(str(v) for v in values)}"'


# ---------------------------------------------------------------------------------------------------- header
def rotator(phrases, x, y, dur=13, size=14):
    """Lines of text that take turns. The first one is on screen before anything moves."""
    n = len(phrases)
    out = []
    for k, text in enumerate(phrases):
        a, b = k / n, (k + 1) / n
        fade = 0.025
        if k == 0:
            times = [0, b - fade, b, 1 - fade, 1]
            vals = [1, 1, 0, 0, 1]
        elif k == n - 1:
            times = [0, a, a + fade, 1 - fade, 1]
            vals = [0, 0, 1, 1, 0]
        else:
            times = [0, a, a + fade, b - fade, b, 1]
            vals = [0, 0, 1, 1, 0, 0]
        out.append(
            f'<text x="{x}" y="{y}" class="mono ink" font-size="{size}" opacity="{1 if k == 0 else 0}">{esc(text)}'
            f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" {keyed(times, vals)}/></text>')
    return "".join(out)


def header():
    H = 276
    nodes = ["Client", "API gateway", "Auth", "Wallet", "M-Pesa Daraja"]
    edges = ["request", "verify", "debit", "STK push"]
    nw = 112
    gap = (W - 5 * nw) / 4
    cy = 214
    xs = [i * (nw + gap) for i in range(5)]
    dur = 9
    stop = 0.78
    arrive = [stop * i / 4 for i in range(5)]

    # a field of dots whose brightness travels across it from left to right, drawn behind everything
    cols = W // 20
    grid = ['<defs><pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="10" cy="10" r="1.15" fill="var(--line)"/></pattern></defs>']
    for c in range(cols):
        grid.append(f'<rect class="wave" x="{c * 20}" y="0" width="20" height="{H}" fill="url(#dots)" style="animation-delay:{c * 0.09 - 4:.2f}s"/>')
    style = ("@keyframes wave{0%,100%{opacity:.12}50%{opacity:.95}}"
             ".wave{opacity:.35;animation:wave 4.2s ease-in-out infinite}"
             + CALM)

    b = list(grid)
    b.append(T(0, 62, "Bill Graham Peacemaker", "ink bb", 44, extra='style="paint-order:stroke;stroke:var(--bg);stroke-width:8px;stroke-linejoin:round"'))
    b.append(T(0, 96, "Backend and API Support Engineer at Safaricom PLC", "dim", 19,
               extra='style="paint-order:stroke;stroke:var(--bg);stroke-width:6px;stroke-linejoin:round"'))
    b.append(f'<text x="0" y="136" class="mono acc b" font-size="14">$</text>')
    b.append(rotator(["Java 21 and Spring Boot microservices", "M-Pesa Daraja and payments APIs",
                      "Flutter apps for clients and collectors", "Production API support for partners"], 16, 136))
    b.append(T(0, 166, "Nairobi, Kenya  ·  Fintech, telecom and cloud", "dim", 12.5, mono=True,
               extra='style="paint-order:stroke;stroke:var(--bg);stroke-width:6px"'))

    # the trace: one request crossing five services
    b.append(f'<line x1="{xs[0] + nw}" y1="{cy}" x2="{xs[4]}" y2="{cy}" class="ln"/>')
    for i, label in enumerate(edges):
        mid = xs[i] + nw + gap / 2
        b.append(T(f"{mid:.1f}", cy - 10, label, "dim", 10.5, "middle", True,
                   'style="paint-order:stroke;stroke:var(--bg);stroke-width:5px"'))
    for i, name in enumerate(nodes):
        b.append(f'<g>{rect(f"{xs[i]:.1f}", cy - 20, nw, 40, "panel")}'
                 + T(f"{xs[i] + nw / 2:.1f}", cy + 4, name, "ink b", 12.5, "middle") + "</g>")
        t0 = arrive[i]
        times = [0, max(t0 - 0.001, 0.0005), t0 + 0.03, 0.93, 1] if i else [0, 0.03, 0.93, 1]
        vals = [0, 0, 1, 1, 0] if i else [1, 1, 1, 0]
        b.append(f'<g>{rect(f"{xs[i]:.1f}", cy - 20, nw, 40, "hit")}<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
                 f'{keyed(times, vals)}/></g>')
    x0, x1 = xs[0] + nw / 2, xs[4] + nw / 2
    b.append(f'<circle r="4" cy="{cy}" class="dot"><animateMotion dur="{dur}s" repeatCount="indefinite" path="M{x0:.1f} 0 H{x1:.1f}" '
             f'keyPoints="0;1;1" keyTimes="0;{stop};1" calcMode="linear"/>'
             f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" {keyed([0, 0.02, stop, stop + 0.02, 1], [0, 1, 1, 0, 0])}/></circle>')
    b.append(f'<text x="{xs[4] + nw / 2:.1f}" y="{cy + 40}" text-anchor="middle" class="mono ok b" font-size="11" opacity="0">202 Accepted'
             f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" {keyed([0, stop, stop + 0.03, 0.93, 1], [0, 0, 1, 1, 0])}/></text>')
    return svg(W, H, f'<g transform="translate(0 4)">{"".join(b)}</g>', "Bill Graham Peacemaker, backend and API Support Engineer at Safaricom",
               "A request crossing client, API gateway, auth, wallet and M-Pesa Daraja", style)


# ---------------------------------------------------------------------------------------------------- ticker
CHIPS_A = ["Java", "Spring Boot", "Spring Security", "Feign", "Node.js", "TypeScript", "Flutter", "Dart", "Riverpod", "Python", "SQL"]
CHIPS_B = ["MongoDB", "Redis", "RabbitMQ", "Oracle Database", "M-Pesa Daraja", "Stripe", "PayPal", "Flutterwave", "NOWPayments",
           "Docker", "GitHub Actions", "Oracle Cloud", "Google Cloud", "Claude", "DeepSeek", "OpenAI"]


def _row(chips, y, name):
    """One row of chips. The set is drawn twice, so sliding it by one set's width loops without a seam. Returns (svg, width)."""
    pad, gap, h = 14, 10, 34
    x, items = 0, []
    for c in chips:
        w = round(len(c) * 7.3 + 2 * pad)
        items.append((x, w, c))
        x += w + gap
    total = x
    g = "".join(f'<g>{rect(ix, 0, w, h, "panel", 17)}{T(ix + w / 2, 22, c, "ink b", 13, "middle")}</g>' for ix, w, c in items)
    twin = "".join(f'<g>{rect(ix + total, 0, w, h, "panel", 17)}{T(ix + total + w / 2, 22, c, "ink b", 13, "middle")}</g>' for ix, w, c in items)
    return f'<g transform="translate(0 {y})"><g class="{name}">{g}{twin}</g></g>', total


def ticker():
    a, wa = _row(CHIPS_A, 6, "ra")
    b, wb = _row(CHIPS_B, 52, "rb")
    H = 92
    style = (f"@keyframes sa{{to{{transform:translateX(-{wa}px)}}}}@keyframes sb{{from{{transform:translateX(-{wb}px)}}to{{transform:none}}}}"
             f".ra{{animation:sa {wa / 38:.0f}s linear infinite}}.rb{{animation:sb {wb / 34:.0f}s linear infinite}}" + CALM)
    # the row fades out at both ends, so chips slide in and out of view instead of being cut
    mask = ('<defs><linearGradient id="edge" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="0.07" stop-color="#fff"/><stop offset="0.93" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask></defs>')
    return svg(W, H, f'{mask}<g mask="url(#fade)">{a}{b}</g>', "Technologies I work with",
               "Moving rows: " + ", ".join(CHIPS_A + CHIPS_B), style)


# ------------------------------------------------------------------------------------------------- highlights
def roll(x, y, digit, size, delay, ident):
    """One digit that rolls up to its value. At rest, and in a renderer that never animates, it already shows the digit."""
    lh = round(size * 1.18)
    final = -digit * lh
    column = "".join(f'<text x="0" y="{i * lh + size * 0.86:.1f}" class="sans ink bb" font-size="{size}" text-anchor="middle">{i}</text>' for i in range(10))
    spline = "0.16 0.84 0.28 1;0 0 1 1"
    return (f'<clipPath id="c{ident}"><rect x="{x - size * 0.34:.1f}" y="{y}" width="{size * 0.68:.1f}" height="{lh}"/></clipPath>'
            f'<g clip-path="url(#c{ident})"><g transform="translate({x:.1f} {y + final})">{column}'
            f'<animateTransform attributeName="transform" type="translate" dur="14s" begin="{delay}s" repeatCount="indefinite" calcMode="spline" '
            f'keyTimes="0;0.13;1" keySplines="{spline}" values="{x:.1f} {y};{x:.1f} {y + final};{x:.1f} {y + final}"/></g></g>')


def highlights():
    tiles = [("5", "+", "years", "building and supporting production systems"),
             ("18", "", "repositories", "on this page, from services to apps"),
             ("5", "", "payment rails", "in one wallet, from M-Pesa and cards to crypto"),
             ("2", "", "cloud certifications", "Oracle Cloud Infrastructure and Google Cloud")]
    gap = 14
    tw = (W - 3 * gap) / 4
    H = 150
    size = 44
    b = []
    for i, (num, suffix, label, note) in enumerate(tiles):
        x = i * (tw + gap)
        b.append(f'<g class="rise" style="animation-delay:{i * 0.08:.2f}s">{rect(f"{x:.1f}", 0, f"{tw:.1f}", H, "panel", 8)}')
        cx = x + 20
        for k, d in enumerate(num):
            cx_d = cx + size * 0.34 + k * size * 0.62
            b.append(roll(cx_d, 14, int(d), size, 0.15 * i + 0.05 * k, f"{i}{k}"))
        sx = cx + len(num) * size * 0.62 + 2
        if suffix:
            b.append(T(f"{sx:.1f}", 14 + size * 0.86, suffix, "acc bb", size * 0.7))
        b.append(T(f"{x + 20:.1f}", 14 + round(size * 1.18) + 22, label, "ink b", 14))
        # the note wraps at about 30 characters
        words, line, lines = note.split(), "", []
        for w in words:
            if len(line) + len(w) + 1 > 27:
                lines.append(line)
                line = w
            else:
                line = f"{line} {w}".strip()
        lines.append(line)
        for k, ln in enumerate(lines[:2]):
            b.append(T(f"{x + 20:.1f}", 14 + round(size * 1.18) + 40 + k * 15, ln, "dim", 11.5))
        b.append("</g>")
    return svg(W, H + 8, '<g transform="translate(0 4)">' + "".join(b) + "</g>", "Highlights",
               "More than 5 years building and supporting production systems; 18 repositories on this page; 5 payment rails in one wallet; 2 cloud certifications.")


# ---------------------------------------------------------------------------------------------------- now
def now():
    items = [("Building Garbigo", "Six repositories: waste collection,", "payments and chat for clients and collectors."),
             ("Growing Premisave", "Nine repositories, from tenant rent", "to an AI agent that waits for approval."),
             ("Supporting production APIs", "First line of support for partner", "integrations at Safaricom PLC.")]
    gap = 14
    tw = (W - 2 * gap) / 3
    H = 96
    style = ("@keyframes ring{0%{r:4;opacity:.55}100%{r:13;opacity:0}}.ring{animation:ring 2.4s ease-out infinite}" + CALM)
    b = []
    for i, (title, l1, l2) in enumerate(items):
        x = i * (tw + gap)
        b.append(f'<g class="fade" style="animation-delay:{i * 0.1:.1f}s">{rect(f"{x:.1f}", 0, f"{tw:.1f}", H, "panel", 8)}'
                 f'<circle cx="{x + 24:.1f}" cy="28" r="4" class="ok"/>'
                 f'<circle cx="{x + 24:.1f}" cy="28" r="4" fill="none" stroke="var(--ok)" stroke-width="1.5" class="ring" style="animation-delay:{i * 0.8:.1f}s"/>'
                 + T(f"{x + 42:.1f}", 33, title, "ink bb", 14.5) + T(f"{x + 20:.1f}", 58, l1, "dim", 12) + T(f"{x + 20:.1f}", 76, l2, "dim", 12) + "</g>")
    return svg(W, H + 8, '<g transform="translate(0 4)">' + "".join(b) + "</g>", "What I am working on now",
               "Building Garbigo, growing Premisave and supporting production APIs at Safaricom.", style)


# ---------------------------------------------------------------------------------------------------- divider
def divider():
    H = 28
    style = ("@keyframes run{from{transform:translateX(0)}to{transform:translateX(" + str(W - 8) + "px)}}"
             ".run{animation:run 7s ease-in-out infinite alternate}" + CALM)
    body = (f'<line x1="0" y1="14.5" x2="{W}" y2="14.5" class="ln"/>'
            f'<g class="run"><rect x="0" y="12" width="8" height="5" rx="2.5" class="dot"/></g>')
    from svgkit import THEME
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" aria-hidden="true">'
            f'<style>{THEME}{style}</style>{body}</svg>\n')
