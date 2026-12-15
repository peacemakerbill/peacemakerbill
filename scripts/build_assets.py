"""Draws the fixed pictures in assets/. Run from the repository root:  python3 scripts/build_assets.py
Standard library only. The live cards (stats, languages, streak, repositories) come from live_cards.py instead."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import T, rect, svg  # noqa
import hero_assets  # noqa

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
W = 880


def write(name, content):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name)


def keyed(times, values):
    return f'keyTimes="{";".join(f"{t:.3f}" for t in times)}" values="{";".join(str(v) for v in values)}"'


# ------------------------------------------------------------------------------------------------ architectures
def svc(x, y, w, h, name, lines, port=None, accent=False):
    out = [rect(x, y, w, h, "hit" if accent else "card"), T(x + 14, y + 27, name, "ink b", 14)]
    for i, ln in enumerate(lines):
        out.append(T(x + 14, y + 51 + i * 17, ln, "dim", 12))
    if port:
        out.append(T(x + 14, y + h - 13, port, "dim", 11.5, mono=True))
    return "".join(out)


def packet(path, dur, begin=0):
    """A small dot that travels along a link, so the diagram shows traffic. It is hidden until it starts, so a renderer that
    never animates shows only the diagram."""
    return (f'<circle r="3.2" class="dot" opacity="0"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path}"/>'
            f'<animate attributeName="opacity" dur="{dur}s" begin="{begin}s" repeatCount="indefinite" keyTimes="0;0.12;0.88;1" values="0;1;1;0"/></circle>')


def vline(x, y1, y2, delay=0):
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" class="lna flow" style="animation-delay:-{delay}s"/>'


def garbigo():
    bw, g = 160, 20
    xs = [i * (bw + g) for i in range(5)]
    cx = [x + bw / 2 for x in xs]
    top, row, rh = 8, 124, 118
    b = [rect(0, top, W, 60, "panel"),
         T(20, top + 27, "Garbigo app", "ink bb", 15), T(20, top + 47, "Flutter for Android, iOS, web and desktop", "dim", 12.5),
         T(W - 20, top + 37, "Clients  ·  Collectors  ·  Operations  ·  Finance  ·  Support  ·  Admin", "dim", 12.5, "end")]
    for i, c in enumerate(cx):
        b.append(vline(c, top + 60, row, i * 0.3))
        b.append(packet(f"M{c} {top + 60} V{row}", 2.4, i * 0.45))
    items = [("Auth", ["Accounts, JWT, roles,", "collector applications"], ":8080"),
             ("Collection", ["Pickups, septic, routes,", "assignment, ratings"], ":8081"),
             ("Messenger", ["Chats, calls and", "live location"], ":8082"),
             ("Wallet", ["One USD wallet over", "M-Pesa, cards, PayPal,", "Flutterwave and crypto"], ":8084"),
             ("C2B Hakikisha", ["M-Pesa name lookup,", "fed by wallet accounts"], ":8090")]
    for x, (n, ls, p) in zip(xs, items):
        b.append(svc(x, row, bw, rh, n, ls, p))
    # service to service links sit in the gaps
    for gx in (xs[1] + bw, xs[3] + bw):
        b.append(f'<line x1="{gx}" y1="{row + 58}" x2="{gx + g}" y2="{row + 58}" class="lna flow"/>')
    # collector payout: collection to wallet
    y0, ylow = row + rh, row + rh + 30
    b.append(f'<path d="M{cx[1]} {y0} V{ylow - 12} Q{cx[1]} {ylow} {cx[1] + 12} {ylow} H{cx[3] - 12} Q{cx[3]} {ylow} {cx[3]} {ylow - 12} V{y0}" class="lna flow"/>')
    b.append(packet(f"M{cx[1]} {y0} V{ylow - 12} Q{cx[1]} {ylow} {cx[1] + 12} {ylow} H{cx[3] - 12} Q{cx[3]} {ylow} {cx[3]} {ylow - 12} V{y0}", 3.6, 0.6))
    b.append(T((cx[1] + cx[3]) / 2, ylow + 20, "collector payout, taken from the client's wallet", "dim", 11.5, "middle"))
    ya = ylow + 40
    b.append(rect(0, ya, W, 66, "hit"))
    b.append(T(20, ya + 26, "AI service", "ink b", 14) + T(106, ya + 26, ":8085", "dim", 11.5, mono=True))
    b.append(T(W - 20, ya + 26, "Claude, OpenAI, DeepSeek or Grok, switched by an administrator", "dim", 12, "end"))
    b.append(T(20, ya + 48, "The assistant in every role's menu. It calls the services above with the person's own token and asks before it changes anything.", "dim", 12))
    d = ya + 66 + 20
    b.append(rect(0, d, W, 48, "panel"))
    b.append(T(20, d + 29, "DATA", "dim", 11, mono=True))
    b.append(T(74, d + 29, "MongoDB", "ink b", 13) + T(150, d + 29, "·", "dim", 13) + T(166, d + 29, "Redis", "ink b", 13)
             + T(209, d + 29, "·", "dim", 13) + T(225, d + 29, "RabbitMQ", "ink b", 13))
    b.append(T(W - 20, d + 29, "JWT issued by Auth, trusted by every service", "dim", 12.5, "end"))
    H = d + 48 + 8
    return svg(W, H, "".join(b), "Garbigo architecture",
               "The Flutter app talks to the auth, collection, messenger, wallet and C2B Hakikisha services and to the AI service, which use MongoDB, Redis and RabbitMQ.", fonts=("in400", "in600", "jb400"))


def premisave():
    cols, gx = 4, 20
    bw = (W - (cols - 1) * gx) / cols
    xs = [i * (bw + gx) for i in range(cols)]
    cx = [x + bw / 2 for x in xs]
    top, r1, rh, r2 = 8, 100, 96, 244
    b = [rect(0, top, W, 56, "panel"),
         T(20, top + 25, "Premisave app", "ink bb", 15), T(20, top + 44, "One Flutter app for every role", "dim", 12.5),
         T(W - 20, top + 34, "Clients  ·  Home owners  ·  Staff  ·  Administrators", "dim", 12.5, "end")]
    for i, c in enumerate(cx):
        b.append(vline(f"{c:.1f}", top + 56, r1, i * 0.3))
        b.append(packet(f"M{c:.1f} {top + 56} V{r1}", 2.2, i * 0.5))
    row1 = [("Auth", ["Accounts, JWT, profiles,", "social features"]),
            ("Wallet", ["One USD wallet, five rails,", "ledger and conversion"]),
            ("Listing", ["Listings, bookings,", "promotions and ads"]),
            ("Property management", ["Leases, rent,", "inspections, occupancy"])]
    row2 = [("Messenger", ["Chat and calls over", "Redis pub/sub"]),
            ("Developer", ["Merchant API on top of", "the wallet"]),
            ("C2B Hakikisha", ["M-Pesa name lookup", "for wallet accounts"]),
            ("AI service", ["Daraja Agent-X: tool calls", "that wait for your approval"])]
    for x, (n, ls) in zip(xs, row1):
        b.append(svc(x, r1, bw, rh, n, ls))
    for i, (x, (n, ls)) in enumerate(zip(xs, row2)):
        b.append(svc(x, r2, bw, rh, n, ls, accent=(i == 3)))
    bus = r1 + rh + 24
    b.append(f'<line x1="{cx[0]:.1f}" y1="{bus}" x2="{cx[3]:.1f}" y2="{bus}" class="lna flow"/>')
    for i, c in enumerate(cx):
        b.append(f'<line x1="{c:.1f}" y1="{r1 + rh}" x2="{c:.1f}" y2="{bus}" class="ln"/><line x1="{c:.1f}" y1="{bus}" x2="{c:.1f}" y2="{r2}" class="{"lna" if i == 3 else "ln"}"/>')
    b.append(T(W / 2, bus - 6, "REST, Feign and Redis pub/sub", "dim", 11, "middle", True,
               'style="paint-order:stroke;stroke:var(--bg);stroke-width:6px"'))
    H = r2 + rh + 8
    return svg(W, H, "".join(b), "Premisave architecture",
               "The Flutter app and eight Spring Boot services: auth, wallet, listing, property management, messenger, developer, C2B Hakikisha and the AI service.", fonts=("in400", "in600", "jb400"))


# --------------------------------------------------------------------------------------------- agent flow
def agentx():
    H = 168
    steps = [("Chat", ["Text, voice note, photo or", "location, in English or Swahili"]),
             ("Prepare", ["Reads \"send 500 to Mama\" and", "prepares the payment"]),
             ("Approve", ["You approve it on your own", "phone, nothing moves before"]),
             ("Pay", ["You finish inside M-Pesa.", "The assistant never moves money"])]
    colw = W / 4
    cx = [colw * i + colw / 2 for i in range(4)]
    cy = 26
    dur, stop = 8, 0.75
    arrive = [stop * i / 3 for i in range(4)]
    b = [f'<line x1="{cx[0]}" y1="{cy}" x2="{cx[3]}" y2="{cy}" class="ln"/>']
    for i, (n, ls) in enumerate(steps):
        t0 = arrive[i]
        times = [0, max(t0 - 0.001, 0.0005), t0 + 0.03, 0.93, 1] if i else [0, 0.03, 0.93, 1]
        vals = [0, 0, 1, 1, 0] if i else [1, 1, 1, 0]
        b.append(f'<circle cx="{cx[i]}" cy="{cy}" r="15" fill="var(--bg)" class="ln"/>'
                 f'<circle cx="{cx[i]}" cy="{cy}" r="15" fill="none" stroke="var(--accent)" stroke-width="2"><animate attributeName="opacity" dur="{dur}s" '
                 f'repeatCount="indefinite" {keyed(times, vals)}/></circle>'
                 f'<text x="{cx[i]}" y="{cy + 4.5}" text-anchor="middle" class="mono b ink" font-size="13">{i + 1}</text>')
        b.append(T(cx[i], cy + 56, n, "ink bb", 15, "middle"))
        for k, ln in enumerate(ls):
            b.append(T(cx[i], cy + 80 + k * 18, ln, "dim", 12, "middle"))
    b.append(f'<circle r="4" cy="{cy}" class="dot"><animateMotion dur="{dur}s" repeatCount="indefinite" path="M{cx[0]} 0 H{cx[3]}" '
             f'keyPoints="0;1;1" keyTimes="0;{stop};1" calcMode="linear"/>'
             f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" {keyed([0, 0.02, stop, stop + 0.02, 1], [0, 1, 1, 0, 0])}/></circle>')
    # the number inside a lit circle must stay readable on the accent fill
    body = "".join(b)
    return svg(W, H, body, "Daraja Agent-X flow", "Chat, prepare, approve on your phone, then pay inside M-Pesa.", fonts=("in400", "in600", "jb400"))


# ----------------------------------------------------------------------------------------------------- stack
def stack():
    rows = [("LANGUAGES", "Java, Dart, TypeScript, JavaScript, Python, SQL"),
            ("BACKEND", "Spring Boot, Spring Security, Node.js, REST, SOAP, GraphQL, Feign"),
            ("MOBILE AND WEB", "Flutter, Riverpod, go_router, Material 3"),
            ("DATA AND MESSAGING", "MongoDB, Redis, RabbitMQ, Oracle Database"),
            ("PAYMENTS AND TELECOM", "M-Pesa Daraja, Stripe, PayPal, Flutterwave, NOWPayments, SMS gateways"),
            ("CLOUD AND TOOLING", "Oracle Cloud, Google Cloud, Docker, GitHub Actions, Postman, Linux"),
            ("AI", "Claude tool use, OpenAI, DeepSeek, Grok")]
    rh = 38
    b = []
    for i, (label, items) in enumerate(rows):
        y = i * rh
        parts = [p.strip() for p in items.split(",")]
        spans = ""
        for k, p in enumerate(parts):
            spans += f'<tspan class="ink">{p}</tspan>' + (f'<tspan class="dim">   /   </tspan>' if k < len(parts) - 1 else "")
        b.append(f'<g class="rise" style="animation-delay:{i * 0.07:.2f}s">'
                 f'<line x1="0" y1="{y + 0.5}" x2="{W}" y2="{y + 0.5}" class="ln"/>'
                 + T(0, y + 24, label, "dim", 11, mono=True)
                 + f'<text x="210" y="{y + 24}" class="sans" font-size="14">{spans}</text></g>')
    H = len(rows) * rh + 1
    b.append(f'<line x1="0" y1="{H - 0.5}" x2="{W}" y2="{H - 0.5}" class="ln"/>')
    return svg(W, H, "".join(b), "Tech stack", "; ".join(f"{l.title()}: {i}" for l, i in rows), fonts=("in400", "in600", "jb400"))


def main():
    write("header.svg", hero_assets.header())
    write("ticker.svg", hero_assets.ticker())
    write("highlights.svg", hero_assets.highlights())
    write("now.svg", hero_assets.now())
    write("payments.svg", hero_assets.payments())
    write("divider.svg", hero_assets.divider())
    write("garbigo-architecture.svg", garbigo())
    write("premisave-architecture.svg", premisave())
    write("agentx-flow.svg", agentx())
    write("stack.svg", stack())


if __name__ == "__main__":
    main()
