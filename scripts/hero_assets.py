"""The animated pictures at the top of the profile: header, ticker, highlights, now strip and section divider.

Run through build_assets.py. Standard library only. Same rules as svgkit.py: flat shapes, no glow, the page's own light and dark
colours, and every animation begins from a visible state so a renderer that never advances the clock still shows the whole
picture. All motion is SMIL or CSS, which GitHub draws inside an image tag. Nothing here runs a script.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import T, esc, rect, svg  # noqa
from icons import IC_CSS, icon  # noqa

W = 880

# Every animation in these pictures stops when the viewer asks their system for reduced motion.
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def keyed(times, values):
    return f'keyTimes="{";".join(f"{t:.3f}" for t in times)}" values="{";".join(str(v) for v in values)}"'


# ---------------------------------------------------------------------------------------------------- header
NAME = "Bill Graham Peacemaker"
# Left edge of each letter of NAME at 44px in Space Grotesk Bold, measured from the font's own advance widths. Positioning the
# letters one by one is what lets each of them move on its own.
NAME_X = [0, 29.2, 40.9, 52.6, 64.3, 75.5, 104.6, 122.1, 147.5, 174.6, 200.0, 237.6, 248.8, 275.4, 300.7, 326.2, 352.0, 377.3, 414.9,
          440.4, 465.2, 490.6]
MONO_ADV = 0.6  # JetBrains Mono advance, in em


def typist(phrases, x, y, dur=18, size=14):
    """Lines that type themselves out, wait, then erase before the next one starts. Text, clip and caret are all SMIL, so it plays in an
    image tag. The first line is fully written in the markup, so a renderer that never animates shows it."""
    n, adv, out, defs = len(phrases), size * MONO_ADV, [], []
    for k, text in enumerate(phrases):
        c = len(text)
        a, seg = k / n, 1 / n
        t_type, t_hold, t_erase = a + seg * 0.28, a + seg * 0.80, a + seg * 0.93
        times, widths, carets, shown = [0.0], [0.0 if k else c * adv], [0.0 if k else c * adv], [0 if k else 1]
        # the first line begins typing at once; the others wait their turn
        pts = [(0.0, 0)]
        if k:
            pts.append((a, 0))
        for i in range(1, c + 1):
            pts.append((a + (t_type - a) * i / c, i))
        pts.append((t_hold, c))
        for i in range(c - 1, -1, -1):
            pts.append((t_hold + (t_erase - t_hold) * (c - i) / c, i))
        pts.append((1.0, 0))
        ts, ws = [], []
        for t, i in pts:
            if ts and t <= ts[-1]:
                t = ts[-1] + 0.0004
            ts.append(min(t, 1.0))
            ws.append(i * adv)
        ts[-1] = 1.0
        kt = ";".join(f"{t:.4f}" for t in ts)
        wv = ";".join(f"{w:.1f}" for w in ws)
        full = c * adv
        cid = f"ty{k}"
        defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y - size}" width="{full:.1f}" height="{size + 6}">'
                    f'<animate attributeName="width" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{wv}"/></rect></clipPath>')
        vis_t = [0.0, max(a, 0.0005), min(t_erase + 0.002, 0.999), 1.0] if k else [0.0, min(t_erase + 0.002, 0.999), 1.0]
        vis_v = [0, 1, 0, 0] if k else [1, 0, 0]
        out.append(f'<g opacity="{1 if k == 0 else 0}"><animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" '
                   f'{keyed(vis_t, vis_v)}/>'
                   f'<text x="{x}" y="{y}" class="mono ink" font-size="{size}" clip-path="url(#{cid})">{esc(text)}</text>'
                   f'<rect y="{y - size + 2}" width="7" height="{size}" class="dot">'
                   f'<animate attributeName="x" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" '
                   f'values="{";".join(f"{x + w + 1:.1f}" for w in ws)}"/>'
                   f'<animate attributeName="opacity" dur="0.9s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;0.5;0.5;1" calcMode="discrete"/></rect></g>')
    return "<defs>" + "".join(defs) + "</defs>" + "".join(out)


def header():
    H = 276
    nodes = [("Client", "phone"), ("API gateway", "globe"), ("Auth", "key"), ("Wallet", "wallet"), ("M-Pesa Daraja", "coin")]
    edges = ["request", "verify", "debit", "STK push"]
    nw = 126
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
             # every letter of the name lifts and turns blue in turn, then they all rest before the next pass
             "@keyframes ltr{0%,26%,100%{transform:translateY(0);fill:var(--ink)}9%{transform:translateY(-6px);fill:var(--accent)}17%{transform:translateY(0);fill:var(--ink)}}"
             ".ltr{animation:ltr 7s ease-in-out infinite}"
             + IC_CSS + CALM)

    b = list(grid)
    halo = "paint-order:stroke;stroke:var(--bg);stroke-width:8px;stroke-linejoin:round;"
    for i, ch in enumerate(NAME):
        if ch == " ":
            continue
        b.append(f'<text x="{NAME_X[i]}" y="62" class="disp bb ink ltr" font-size="44" style="{halo}animation-delay:{i * 0.07:.2f}s">{esc(ch)}</text>')
    b.append(T(0, 96, "Backend and API Support Engineer at Safaricom PLC", "dim", 19,
               extra='style="paint-order:stroke;stroke:var(--bg);stroke-width:6px;stroke-linejoin:round"'))
    b.append('<text x="0" y="136" class="mono acc b" font-size="14">$</text>')
    b.append(typist(["Java 21 and Spring Boot microservices", "M-Pesa Daraja and payments APIs",
                     "Flutter apps for clients and collectors", "Production API support for partners"], 16, 136))
    b.append(T(0, 166, "Nairobi, Kenya  ·  Fintech, telecom and cloud", "dim", 12.5, mono=True,
               extra='style="paint-order:stroke;stroke:var(--bg);stroke-width:6px"'))

    # the trace: one request crossing five services
    b.append(f'<line x1="{xs[0] + nw}" y1="{cy}" x2="{xs[4]}" y2="{cy}" class="ln"/>')
    for i, label in enumerate(edges):
        mid = xs[i] + nw + gap / 2
        b.append(T(f"{mid:.1f}", cy - 10, label, "dim", 10, "middle", True,
                   'style="paint-order:stroke;stroke:var(--bg);stroke-width:5px"'))
    for i, (name, ic) in enumerate(nodes):
        b.append(f'<g>{rect(f"{xs[i]:.1f}", cy - 20, nw, 40, "panel")}' + icon(ic, f"{xs[i] + 11:.1f}", cy - 8, 16)
                 + T(f"{xs[i] + 34:.1f}", cy + 4.5, name, "ink b", 12.5) + "</g>")
        t0 = arrive[i]
        times = [0, max(t0 - 0.001, 0.0005), t0 + 0.03, 0.93, 1] if i else [0, 0.03, 0.93, 1]
        vals = [0, 0, 1, 1, 0] if i else [1, 1, 1, 0]
        b.append(f'<g>{rect(f"{xs[i]:.1f}", cy - 20, nw, 40, "hit")}<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
                 f'{keyed(times, vals)}/></g>')
    x0, x1 = xs[0] + nw / 2, xs[4] + 6
    b.append(f'<circle r="4" cy="{cy}" class="dot"><animateMotion dur="{dur}s" repeatCount="indefinite" path="M{x0:.1f} 0 H{x1:.1f}" '
             f'keyPoints="0;1;1" keyTimes="0;{stop};1" calcMode="linear"/>'
             f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" {keyed([0, 0.02, stop, stop + 0.02, 1], [0, 1, 1, 0, 0])}/></circle>')
    b.append(f'<text x="{xs[4] + nw / 2:.1f}" y="{cy + 40}" text-anchor="middle" class="mono ok b" font-size="11" opacity="0">202 Accepted'
             f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" {keyed([0, stop, stop + 0.03, 0.93, 1], [0, 0, 1, 1, 0])}/></text>')
    return svg(W, H, f'<g transform="translate(0 4)">{"".join(b)}</g>', "Bill Graham Peacemaker, backend and API Support Engineer at Safaricom",
               "A request crossing client, API gateway, auth, wallet and M-Pesa Daraja", style, fonts=("sg700", "jb400", "in400", "in600"))


# ---------------------------------------------------------------------------------------------------- ticker
CHIPS_A = ["Java", "Spring Boot", "Spring Security", "Feign", "Node.js", "TypeScript", "Flutter", "Dart", "Riverpod", "Python", "SQL"]
CHIPS_B = ["MongoDB", "Redis", "RabbitMQ", "Oracle Database", "M-Pesa Daraja", "Stripe", "PayPal", "Flutterwave", "NOWPayments",
           "Docker", "GitHub Actions", "Oracle Cloud", "Google Cloud", "Claude", "OpenAI", "DeepSeek", "Grok"]


CHIP_ICON = {"Java": "code", "Spring Boot": "bolt", "Spring Security": "shield", "Feign": "route", "Node.js": "server", "TypeScript": "code",
             "Flutter": "phone", "Dart": "code", "Riverpod": "layers", "Python": "code", "SQL": "database", "MongoDB": "database",
             "Redis": "bolt", "RabbitMQ": "layers", "Oracle Database": "database", "M-Pesa Daraja": "phone", "Stripe": "card",
             "PayPal": "wallet", "Flutterwave": "globe", "NOWPayments": "coin", "Docker": "box", "GitHub Actions": "pulse",
             "Oracle Cloud": "cloud", "Google Cloud": "cloud", "Claude": "bot", "OpenAI": "bot", "DeepSeek": "bot", "Grok": "bot"}


def _row(chips, y, name):
    """One row of chips. The set is drawn twice, so sliding it by one set's width loops without a seam. Returns (svg, width)."""
    pad, gap, h = 14, 10, 34
    x, items = 0, []
    for c in chips:
        w = round(len(c) * 7.3 + 2 * pad + 22)
        items.append((x, w, c))
        x += w + gap
    total = x
    def chip(ix, w, c):
        return (f'<g>{rect(ix, 0, w, h, "panel", 17)}{icon(CHIP_ICON[c], ix + pad, 9, 16)}'
                f'{T(ix + pad + 24, 22, c, "ink b", 13)}</g>')
    g = "".join(chip(ix, w, c) for ix, w, c in items)
    twin = "".join(chip(ix + total, w, c) for ix, w, c in items)
    return f'<g transform="translate(0 {y})"><g class="{name}">{g}{twin}</g></g>', total


def ticker():
    a, wa = _row(CHIPS_A, 6, "ra")
    b, wb = _row(CHIPS_B, 52, "rb")
    H = 92
    style = (f"@keyframes sa{{to{{transform:translateX(-{wa}px)}}}}@keyframes sb{{from{{transform:translateX(-{wb}px)}}to{{transform:none}}}}"
             f".ra{{animation:sa {wa / 38:.0f}s linear infinite}}.rb{{animation:sb {wb / 34:.0f}s linear infinite}}" + IC_CSS + CALM)
    # the row fades out at both ends, so chips slide in and out of view instead of being cut
    mask = ('<defs><linearGradient id="edge" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="0.07" stop-color="#fff"/><stop offset="0.93" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask></defs>')
    return svg(W, H, f'{mask}<g mask="url(#fade)">{a}{b}</g>', "Technologies I work with",
               "Moving rows: " + ", ".join(CHIPS_A + CHIPS_B), style, fonts=("in600",))


# ------------------------------------------------------------------------------------------------- highlights
def roll(x, y, digit, size, delay, ident):
    """One digit that rolls up to its value. At rest, and in a renderer that never animates, it already shows the digit."""
    lh = round(size * 1.18)
    final = -digit * lh
    column = "".join(f'<text x="0" y="{i * lh + size * 0.86:.1f}" class="disp ink bb" font-size="{size}" text-anchor="middle">{i}</text>' for i in range(10))
    spline = "0.16 0.84 0.28 1;0 0 1 1"
    return (f'<clipPath id="c{ident}"><rect x="{x - size * 0.34:.1f}" y="{y}" width="{size * 0.68:.1f}" height="{lh}"/></clipPath>'
            f'<g clip-path="url(#c{ident})"><g transform="translate({x:.1f} {y + final})">{column}'
            f'<animateTransform attributeName="transform" type="translate" dur="14s" begin="{delay}s" repeatCount="indefinite" calcMode="spline" '
            f'keyTimes="0;0.13;1" keySplines="{spline}" values="{x:.1f} {y};{x:.1f} {y + final};{x:.1f} {y + final}"/></g></g>')


def highlights():
    tiles = [("5", "+", "years", "building and supporting production systems", "calendar"),
             ("19", "", "repositories", "on this page, from services to apps", "box"),
             ("5", "", "payment rails", "in one wallet, from M-Pesa and cards to crypto", "coin"),
             ("2", "", "cloud certifications", "Oracle Cloud Infrastructure and Google Cloud", "award")]
    gap = 14
    tw = (W - 3 * gap) / 4
    H = 150
    size = 44
    b = []
    for i, (num, suffix, label, note, ic) in enumerate(tiles):
        x = i * (tw + gap)
        b.append(f'<g class="rise" style="animation-delay:{i * 0.08:.2f}s">{rect(f"{x:.1f}", 0, f"{tw:.1f}", H, "panel", 8)}')
        cx = x + 20
        for k, d in enumerate(num):
            cx_d = cx + size * 0.34 + k * size * 0.62
            b.append(roll(cx_d, 14, int(d), size, 0.15 * i + 0.05 * k, f"{i}{k}"))
        sx = cx + len(num) * size * 0.62 + 2
        if suffix:
            b.append(T(f"{sx:.1f}", 14 + size * 0.86, suffix, "acc bb", size * 0.7))
        b.append(icon(ic, f"{x + tw - 38:.1f}", 18, 22))
        b.append(T(f"{x + 20:.1f}", 14 + round(size * 1.18) + 22, label, "disp ink bb", 15))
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
               "More than 5 years building and supporting production systems; 19 repositories on this page; 5 payment rails in one wallet; 2 cloud certifications.",
               IC_CSS + CALM, fonts=("sg700", "in400"))


# ---------------------------------------------------------------------------------------------------- now
def now():
    items = [("Building Garbigo", "Seven repositories: waste collection,", "payments, chat and an AI assistant.", "trash"),
             ("Growing Premisave", "Nine repositories, from tenant rent", "to an AI agent that waits for approval.", "home"),
             ("Supporting production APIs", "First line of support for partner", "integrations at Safaricom PLC.", "headset")]
    gap = 14
    tw = (W - 2 * gap) / 3
    H = 96
    style = ("@keyframes ring{0%{r:4;opacity:.55}100%{r:13;opacity:0}}.ring{animation:ring 2.4s ease-out infinite}" + IC_CSS + CALM)
    b = []
    for i, (title, l1, l2, ic) in enumerate(items):
        x = i * (tw + gap)
        b.append(f'<g class="fade" style="animation-delay:{i * 0.1:.1f}s">{rect(f"{x:.1f}", 0, f"{tw:.1f}", H, "panel", 8)}'
                 f'<circle cx="{x + 24:.1f}" cy="28" r="4" class="ok"/>'
                 f'<circle cx="{x + 24:.1f}" cy="28" r="4" fill="none" stroke="var(--ok)" stroke-width="1.5" class="ring" style="animation-delay:{i * 0.8:.1f}s"/>'
                 + icon(ic, f"{x + tw - 32:.1f}", 17, 18) + T(f"{x + 42:.1f}", 33, title, "disp ink bb", 14) + T(f"{x + 20:.1f}", 58, l1, "dim", 12) + T(f"{x + 20:.1f}", 76, l2, "dim", 12) + "</g>")
    return svg(W, H + 8, '<g transform="translate(0 4)">' + "".join(b) + "</g>", "What I am working on now",
               "Building Garbigo, growing Premisave and supporting production APIs at Safaricom.", style, fonts=("sg700", "in400"))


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


# ---------------------------------------------------------------------------------------------------- payments
RAILS = [("M-Pesa STK push", "phone"), ("Stripe cards", "card"), ("PayPal", "wallet"), ("Flutterwave", "globe"), ("NOWPayments crypto", "coin")]
SPENDS = [("Pickups and septic", "trash"), ("Collector payouts", "route"), ("Rent and bills", "home")]


def packet(path, dur, begin):
    """A dot that runs along a path. It is hidden between runs so it never rests on top of a label."""
    return (f'<circle r="3.6" class="dot" opacity="0"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path}" calcMode="linear"/>'
            f'<animate attributeName="opacity" dur="{dur}s" begin="{begin}s" repeatCount="indefinite" keyTimes="0;0.08;0.92;1" values="0;1;1;0"/></circle>')


def payments():
    H = 292
    pw, ph = 232, 40
    wx, wy, ww, wh = 330, 82, 220, 128
    ox = W - pw
    b = []
    gap_l = (H - 12 - len(RAILS) * ph) / (len(RAILS) - 1)
    cy = wy + wh / 2
    for i, (name, ic) in enumerate(RAILS):
        y = 6 + i * (ph + gap_l)
        yc = y + ph / 2
        path = f"M{pw} {yc:.1f} C{pw + 70} {yc:.1f} {wx - 70} {cy:.1f} {wx} {cy:.1f}"
        b.append(f'<path d="{path}" class="ln"/><path d="{path}" class="lna flow" opacity=".55"/>')
        b.append(packet(path, 4.4, f"{i * 0.8:.1f}"))
        b.append(f'<g class="fade" style="animation-delay:{i * 0.08:.2f}s">{rect(0, f"{y:.1f}", pw, ph, "panel", 8)}'
                 + icon(ic, 12, f"{yc - 9:.1f}", 18) + T(40, f"{yc + 4.5:.1f}", name, "disp ink bb", 13.5)
                 + "</g>")
    gap_r = (H - 12 - len(SPENDS) * ph) / (len(SPENDS) - 1)
    for i, (name, ic) in enumerate(SPENDS):
        y = cy - 98 + i * (ph + 38)
        yc = y + ph / 2
        path = f"M{wx + ww} {cy:.1f} C{wx + ww + 70} {cy:.1f} {ox - 70} {yc:.1f} {ox} {yc:.1f}"
        b.append(f'<path d="{path}" class="ln"/><path d="{path}" class="lna flow" opacity=".55"/>')
        b.append(packet(path, 3.6, f"{1.2 + i * 1.1:.1f}"))
        b.append(f'<g class="fade" style="animation-delay:{0.5 + i * 0.08:.2f}s">{rect(ox, f"{y:.1f}", pw, ph, "panel", 8)}'
                 + icon(ic, ox + 12, f"{yc - 9:.1f}", 18) + T(ox + 40, f"{yc + 4.5:.1f}", name, "disp ink bb", 13) + "</g>")
    # the wallet
    b.append(f'<g class="rise">{rect(wx, wy, ww, wh, "hit", 10)}{rect(wx + 4, wy + 4, ww - 8, wh - 8, "card", 7)}'
             + icon("wallet", wx + ww / 2 - 17, wy + 18, 34)
             + T(wx + ww / 2, wy + 74, "One USD wallet", "disp ink bb", 17, "middle")
             + T(wx + ww / 2, wy + 94, "every record is stored in USD", "dim", 11.5, "middle")
             + T(wx + ww / 2, wy + 110, "M-Pesa deposits are entered in KES", "dim", 11.5, "middle") + "</g>")
    return svg(W, H, '<g transform="translate(0 2)">' + "".join(b) + "</g>", "One wallet, five payment rails",
               "M-Pesa, Stripe, PayPal, Flutterwave and NOWPayments crypto flow into one USD wallet, which pays for pickups, collector payouts and rent.",
               IC_CSS + CALM, fonts=("sg700", "in400", "jb400"))
