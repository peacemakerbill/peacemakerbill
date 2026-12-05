"""Builds the static, animated SVGs in assets/. Run:  python3 scripts/build_assets.py
The live cards (stats, languages, streak, repository cards) are made by scripts/live_cards.py in CI."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *  # noqa

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(os.path.join(OUT, "sections"), exist_ok=True)


def write(name, content):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote assets/{name} ({len(content)//1024 or 1} KB)")


# ------------------------------------------------------------------ header
def header():
    W, H = 1200, 380
    defs = (
        grad("bg", [(0, "#0a1426", None), (0.55, "#0e1b36", None), (1, "#10243f", None)], "0", "0", "1", "1")
        + grad("name", [(0, "#ffffff", None), (0.5, "#9fd0ff", None), (1, "#7df0c0", None)])
        + grad("shine", [(0, "#ffffff", 0), (0.5, "#ffffff", 0.55), (1, "#ffffff", 0)])
        + radial("blobA", [(0, BLUE_D, 0.55), (1, BLUE_D, 0)])
        + radial("blobB", [(0, GREEN_D, 0.45), (1, GREEN_D, 0)])
        + radial("blobC", [(0, PURPLE, 0.35), (1, PURPLE, 0)])
        + '<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" stroke="#3b9eff" stroke-opacity="0.07" stroke-width="1"/></pattern>'
        + '<clipPath id="nameclip"><rect x="60" y="120" width="720" height="84"/></clipPath>'
        + '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )
    style = f"""
    .tag{{font:700 13px {FONT};letter-spacing:4px;fill:{BLUE}}}
    .name{{font:800 62px {FONT};letter-spacing:-1px}}
    .node{{font:700 11px {FONT};letter-spacing:1px;fill:{TEXT}}}
    .sm{{font:600 14px {FONT};fill:{MUTED}}}
    @keyframes floaty{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-8px)}}}}
    @keyframes ping{{0%{{r:5;opacity:.9}}100%{{r:17;opacity:0}}}}
    @keyframes flow{{to{{stroke-dashoffset:-48}}}}
    .flow{{stroke-dasharray:4 8;animation:flow 2.4s linear infinite}}
    .ping{{animation:ping 2.2s ease-out infinite}}
    .fl{{animation:floaty 6s ease-in-out infinite}}
    """
    b = [f'<rect width="{W}" height="{H}" fill="url(#bg)"/>', f'<rect width="{W}" height="{H}" fill="url(#grid)">'
         f'<animateTransform attributeName="transform" type="translate" from="0 0" to="40 40" dur="6s" repeatCount="indefinite"/></rect>']
    # aurora blobs
    for id_, cx, cy, r, dx, dy, dur in [("blobA", 220, 80, 360, 90, 40, 14), ("blobB", 980, 330, 340, -80, -50, 17), ("blobC", 700, 40, 280, -60, 70, 19)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{id_})"><animateTransform attributeName="transform" type="translate" '
                 f'values="0 0;{dx} {dy};0 0" dur="{dur}s" repeatCount="indefinite"/></circle>')
    # constellation on the right
    nodes = {
        "api": (930, 150, "API", BLUE), "mpesa": (1085, 105, "M-PESA", GREEN), "flutter": (1090, 245, "FLUTTER", "#4fc3f7"),
        "spring": (800, 255, "SPRING", "#6db33f"), "cloud": (960, 310, "CLOUD", ORANGE), "ai": (815, 85, "AI", PURPLE),
    }
    edges = [("api", "mpesa"), ("api", "flutter"), ("api", "spring"), ("api", "ai"), ("spring", "cloud"), ("cloud", "flutter"), ("ai", "mpesa")]
    for i, (a, c) in enumerate(edges):
        x1, y1 = nodes[a][:2]
        x2, y2 = nodes[c][:2]
        b.append(f'<path id="e{i}" d="M{x1} {y1} L{x2} {y2}" stroke="{BLUE}" stroke-opacity="0.35" stroke-width="1.4" class="flow"/>')
    for i in range(len(edges)):
        dur = 2.6 + (i % 4) * 0.7
        col = [GREEN, BLUE, ORANGE, PURPLE][i % 4]
        b.append(f'<circle r="3.4" fill="{col}" filter="url(#glow)"><animateMotion dur="{dur}s" begin="{i*0.4}s" repeatCount="indefinite" keyPoints="0;1" keyTimes="0;1" calcMode="linear">'
                 f'<mpath href="#e{i}"/></animateMotion></circle>')
    for k, (key, (x, y, label, col)) in enumerate(nodes.items()):
        w = len(label) * 8 + 30
        b.append(f'<g class="fl" style="animation-delay:{-k*0.9}s"><circle cx="{x}" cy="{y}" r="5" fill="{col}" class="ping" style="animation-delay:{-k*0.5}s"/>'
                 f'<rect x="{x - w/2}" y="{y - 15}" width="{w}" height="30" rx="15" fill="#0b1630" fill-opacity="0.92" stroke="{col}" stroke-opacity="0.85"/>'
                 f'<circle cx="{x - w/2 + 14}" cy="{y}" r="4" fill="{col}"/>'
                 f'<text x="{x + 6}" y="{y + 4}" class="node" text-anchor="middle">{label}</text></g>')
    # left text
    b.append(f'<text x="62" y="86" class="tag">FULLSTACK  ·  API INTEGRATION  ·  FINTECH  ·  TELECOM</text>')
    b.append(f'<g clip-path="url(#nameclip)"><text x="60" y="186" class="name" fill="url(#name)">Bill Graham Peacemaker</text>'
             f'<rect x="-200" y="120" width="140" height="84" fill="url(#shine)" transform="skewX(-20)"><animate attributeName="x" values="-200;900" dur="5.5s" repeatCount="indefinite"/></rect></g>')
    lines = ["Building systems that scale, secure, and ship on time.", "API Support Engineer at Safaricom PLC.",
             "Garbigo, Premisave and Daraja Agent-X on GitHub.", "Java  ·  Spring Boot  ·  Flutter  ·  Node.js  ·  Python"]
    clips, texts = typing_lines(62, 248, lines, 21, GREEN, cycle=17)
    defs += clips
    b.append(texts)
    # status chips
    x = 62
    for label, col, dot in [("Nairobi, Kenya", BLUE, False), ("Safaricom PLC", GREEN, False), ("Open to work", ORANGE, True)]:
        if dot:
            w = round(len(label) * 13 * 0.58 + 24 + 16, 1)
            b.append(f'<rect x="{x}" y="288" width="{w}" height="28" rx="14" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.55"/>'
                     f'<circle cx="{x + 16}" cy="302" r="4.5" fill="{col}"/><circle cx="{x + 16}" cy="302" r="4.5" fill="{col}" class="ping"/>'
                     f'<text x="{x + 28 + (w - 40) / 2}" y="307" font-family="{FONT}" font-size="13" font-weight="600" fill="{col}" text-anchor="middle">{label}</text>')
        else:
            p, w = pill(x, 288, label, col, size=13)
            b.append(p)
        x += w + 14
    b.append(f'<rect x="0" y="{H-3}" width="{W}" height="3" fill="url(#name)" opacity="0.9"><animate attributeName="opacity" values="0.4;1;0.4" dur="4s" repeatCount="indefinite"/></rect>')
    write("header.svg", svg(W, H, "".join(b), defs, style, "Bill Graham Peacemaker", "Fullstack developer, API integration, fintech and telecom"))


# ---------------------------------------------------------------- sections
SECTIONS = [
    ("about", "About me", BLUE), ("experience", "Work experience", PURPLE), ("projects", "Projects on GitHub", ORANGE),
    ("stack", "Tech stack", BLUE), ("credentials", "Certifications and education", GOLD), ("expertise", "Core domain expertise", GREEN),
    ("working", "How I work", BLUE), ("analytics", "GitHub analytics", BLUE), ("connect", "Let's connect", ORANGE),
    ("support", "Support my work", ORANGE),
]


def section(slug, title, color, idx):
    W, H = 1200, 92
    defs = (grad("g", [(0, color, None), (1, "#ffffff", None)]) + grad("ln", [(0, color, 0.0), (0.5, color, 0.9), (1, color, 0.0)])
            + grad("bar", [(0, color, None), (1, color, 0.2)], "0", "0", "0", "1") + grad("wash", [(0, color, 0.14), (0.5, color, 0.0), (1, color, 0.0)])
            + '<clipPath id="c"><rect x="0" y="0" width="1200" height="92"/></clipPath>')
    style = f"""
    .num{{font:800 15px {MONO};fill:{color};letter-spacing:2px}}
    .ttl{{font:800 38px {FONT};letter-spacing:-0.5px}}
    @keyframes rise{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:translateY(0)}}}}
    @keyframes pulse{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
    .t{{animation:rise .8s ease-out backwards}}
    .d{{animation:pulse 2.4s ease-in-out infinite}}
    """
    tw = len(title) * 21 + 50
    b = [
        f'<rect x="0.5" y="0.5" width="1199" height="91" rx="16" fill="{BG0}" stroke="{EDGE}"/>',
        f'<rect x="0.5" y="0.5" width="1199" height="91" rx="16" fill="url(#wash)"/>',
        f'<rect x="20" y="22" width="5" height="46" rx="2.5" fill="url(#bar)"><animate attributeName="height" values="20;46;46" keyTimes="0;0.4;1" dur="1.2s" fill="freeze"/></rect>',
        f'<text x="42" y="34" class="num t">{idx:02d} /</text>',
        f'<text x="42" y="72" class="ttl t" fill="url(#g)" style="animation-delay:.15s">{esc(title)}</text>',
        f'<line x1="{tw + 40}" y1="50" x2="1160" y2="50" stroke="{color}" stroke-opacity="0.18" stroke-width="2"/>',
        f'<line x1="{tw + 40}" y1="50" x2="1160" y2="50" stroke="url(#ln)" stroke-width="2.5" stroke-dasharray="160 900"><animate attributeName="stroke-dashoffset" values="160;-{max(1160 - tw - 40, 200) + 200}" dur="3.6s" repeatCount="indefinite"/></line>',
        f'<circle cx="1172" cy="50" r="4.5" fill="{color}" class="d"/>',
    ]
    write(f"sections/{slug}.svg", svg(W, H, "".join(b), defs, style, title))


def divider():
    W, H = 1200, 24
    defs = grad("ln", [(0, BLUE, 0), (0.35, BLUE, 0.9), (0.65, GREEN, 0.9), (1, GREEN, 0)])
    b = [f'<line x1="40" y1="12" x2="1160" y2="12" stroke="{EDGE}" stroke-width="1.5"/>',
         f'<line x1="40" y1="12" x2="1160" y2="12" stroke="url(#ln)" stroke-width="2.5" stroke-dasharray="260 1400"><animate attributeName="stroke-dashoffset" values="260;-1400" dur="5s" repeatCount="indefinite"/></line>',
         f'<circle cx="600" cy="12" r="4" fill="{GREEN}"><animate attributeName="r" values="3;6;3" dur="2.4s" repeatCount="indefinite"/></circle>']
    write("divider.svg", svg(W, H, "".join(b), defs, ""))


def footer():
    W, H = 1200, 150
    defs = grad("bg", [(0, "#0a1426", None), (1, "#0e2a2a", None)], "0", "0", "1", "1") + grad("ln", [(0, BLUE, 0), (0.5, GREEN, 1), (1, BLUE, 0)])
    style = f"@keyframes wave{{0%{{transform:translateX(0)}}100%{{transform:translateX(-600px)}}}}.w{{animation:wave 14s linear infinite}}"
    path = "M0 70 " + " ".join(f"Q{x+150} {40 if (x//300)%2==0 else 100} {x+300} 70" for x in range(0, 1800, 300)) + " V150 H0 Z"
    b = [f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
         f'<g class="w" opacity="0.5"><path d="{path}" fill="{GREEN_D}" fill-opacity="0.35"/></g>',
         f'<g class="w" opacity="0.6" style="animation-duration:9s"><path d="{path}" transform="translate(-200 12)" fill="{BLUE_D}" fill-opacity="0.35"/></g>',
         f'<rect y="0" width="{W}" height="3" fill="url(#ln)"/>',
         text(600, 62, "Enterprise systems should be scalable, secure, and seamless.", 20, TEXT, 600, "middle"),
         text(600, 92, "Bill Graham Peacemaker  ·  Nairobi, Kenya", 14, MUTED, 500, "middle")]
    write("footer.svg", svg(W, H, "".join(b), defs, style))



# ------------------------------------------------------------------- stack
STACK = [
    ("LANGUAGES", [("Java", "#ed8b00"), ("Dart", "#0175c2"), ("Python", "#3776ab"), ("JavaScript", "#f7df1e"), ("TypeScript", "#3178c6"),
                   ("SQL", "#00a3c4"), ("C#", "#9b4f96"), ("C++", "#00599c")]),
    ("FRAMEWORKS", [("Spring Boot", "#6db33f"), ("Spring Security", "#6db33f"), ("Flutter", "#54c5f8"), ("Riverpod", "#2ee59d"),
                    ("Node.js", "#339933"), ("Django", "#44b78b"), ("React", "#61dafb"), ("Next.js", "#e6edf3"), (".NET", "#8a6bff")]),
    ("DATA AND MESSAGING", [("MongoDB", "#47a248"), ("PostgreSQL", "#4f86d6"), ("MySQL", "#4479a1"), ("Redis", "#dc382d"),
                            ("RabbitMQ", "#ff6600"), ("Flyway", "#e0443e"), ("WebSocket", "#3b9eff")]),
    ("CLOUD AND DEVOPS", [("Oracle Cloud", "#f80000"), ("Google Cloud", "#4285f4"), ("Docker", "#2496ed"), ("Kubernetes", "#326ce5"),
                          ("GitHub Actions", "#2088ff"), ("Git", "#f05032"), ("Maven", "#c71a36"), ("Postman", "#ff6c37")]),
    ("INTEGRATION AND PAYMENTS", [("M-Pesa Daraja", "#2ee59d"), ("Stripe", "#7a73ff"), ("PayPal", "#2a7de1"), ("Flutterwave", "#f5a623"),
                                  ("NOWPayments", "#6c8cff"), ("REST", "#3b9eff"), ("SOAP", "#8b5cf6"), ("GraphQL", "#e10098"),
                                  ("JWT", "#ff4d8d"), ("OAuth 2.0", "#f7df1e"), ("Claude", "#d97757"), ("OpenAI", "#10a37f"), ("DeepSeek", "#4d6bfe")]),
]


def stack():
    W = 1200
    row_h, label_h, pad = 44, 26, 18
    H = 28 + len(STACK) * (label_h + row_h + pad)
    defs = (f'<linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset="0.07" stop-color="#fff"/>'
            f'<stop offset="0.93" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask>')
    style = f".lab{{font:700 12px {MONO};letter-spacing:3px;fill:{MUTED}}}.chip{{font:600 15px {FONT};fill:{TEXT}}}"
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="18" fill="{BG0}" stroke="{EDGE}"/>']
    y = 24
    for r, (label, items) in enumerate(STACK):
        b.append(f'<text x="28" y="{y + 14}" class="lab">{label}</text>')
        b.append(f'<line x1="{28 + len(label) * 10 + 14}" y1="{y + 10}" x2="{W - 28}" y2="{y + 10}" stroke="{EDGE}"/>')
        y += label_h
        chips, x = [], 0
        for name, col in items:
            w = round(len(name) * 8.9 + 54)
            chips.append(
                f'<g transform="translate({x} 0)"><rect width="{w}" height="{row_h - 6}" y="3" rx="{(row_h-6)/2}" fill="{col}" fill-opacity="0.1" stroke="{col}" stroke-opacity="0.5"/>'
                f'<circle cx="24" cy="{row_h/2}" r="9" fill="{col}" fill-opacity="0.9"/>'
                f'<text x="24" y="{row_h/2 + 4}" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="800" fill="#0b1220">{esc(name[0])}</text>'
                f'<text x="42" y="{row_h/2 + 5}" class="chip">{esc(name)}</text></g>')
            x += w + 14
        total = x
        reps = max(2, math.ceil((W + total) / total) + 1)
        strip = "".join(f'<g transform="translate({k * total} 0)">{"".join(chips)}</g>' for k in range(reps))
        dur = max(24, total / 38)
        frm, to = (0, -total) if r % 2 == 0 else (-total, 0)
        b.append(f'<g mask="url(#m)" transform="translate(0 {y})"><g><animateTransform attributeName="transform" type="translate" from="{frm} 0" to="{to} 0" dur="{dur:.1f}s" repeatCount="indefinite"/>{strip}</g></g>')
        y += row_h + pad
    write("stack.svg", svg(W, H, "".join(b), defs, style, "Tech stack"))


# -------------------------------------------------------- Safaricom card
def safaricom():
    W, H = 1200, 230
    defs = (grad("bg", [(0, "#0a1f1a", None), (1, "#0b1220", None)], "0", "0", "1", "1") + grad("hb", [(0, GREEN, 0), (0.5, GREEN, 1), (1, GREEN, 0)])
            + '<clipPath id="hc"><rect x="790" y="30" width="380" height="170"/></clipPath>')
    style = f"""
    .big{{font:800 54px {FONT}}} .cap{{font:600 14px {FONT};fill:{MUTED}}} .k{{font:700 12px {MONO};letter-spacing:3px;fill:{GREEN}}}
    @keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:translateY(0)}}}}
    .a{{animation:up .9s ease-out backwards}}
    """
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="20" fill="url(#bg)" stroke="{EDGE}"/>',
         f'<text x="40" y="52" class="k">SAFARICOM PLC  ·  FULL-TIME  ·  NAIROBI</text>',
         text(40, 92, "API Support Engineer", 30, TEXT, 800)]
    tiles = [("5+", "years across fintech,\ntelecom and cloud", BLUE), ("40M+", "subscribers across the\nSafaricom ecosystem", GREEN), ("1st", "line of defence for\nproduction APIs", ORANGE)]
    for i, (big, cap, col) in enumerate(tiles):
        x = 40 + i * 250
        l1, l2 = cap.split("\n")
        b.append(f'<g class="a" style="animation-delay:{0.2 + i * 0.25}s"><rect x="{x}" y="112" width="235" height="96" rx="14" fill="{col}" fill-opacity="0.09" stroke="{col}" stroke-opacity="0.45"/>'
                 f'<text x="{x + 18}" y="156" class="big" fill="{col}" style="font-size:42px">{big}</text>'
                 f'<text x="{x + 18}" y="180" class="cap" font-size="12.5">{esc(l1)}</text>'
                 f'<text x="{x + 18}" y="196" class="cap" font-size="12.5">{esc(l2)}</text></g>')
    # heartbeat line = production integrations staying healthy
    pts = "M800 120 H850 L862 120 L874 78 L890 160 L904 100 L915 120 H970 L982 120 L994 90 L1008 150 L1020 112 L1030 120 H1090 L1102 120 L1114 82 L1130 156 L1160 120"
    b.append(f'<g clip-path="url(#hc)"><path d="{pts}" stroke="{GREEN}" stroke-opacity="0.18" stroke-width="2.5"/>'
             f'<path d="{pts}" stroke="url(#hb)" stroke-width="3" stroke-linecap="round" stroke-dasharray="140 900"><animate attributeName="stroke-dashoffset" values="140;-760" dur="3.2s" repeatCount="indefinite"/></path></g>')
    b.append(text(985, 196, "REST  ·  SOAP  ·  M-Pesa  ·  Oracle ERP", 13, MUTED, 600, "middle"))
    write("safaricom.svg", svg(W, H, "".join(b), defs, style, "Safaricom PLC, API Support Engineer"))


# ------------------------------------------------------ shared diagram bits
def node_box(x, y, w, h, title, sub, color, port=None):
    p = f'<text x="{x + w - 14}" y="{y + 26}" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{color}">:{port}</text>' if port else ""
    return (f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{CARD}" stroke="{color}" stroke-opacity="0.75"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{color}" fill-opacity="0.07"/>'
            f'<rect x="{x}" y="{y}" width="5" height="{h}" rx="2.5" fill="{color}"/>'
            f'<text x="{x + 20}" y="{y + 28}" font-family="{FONT}" font-size="17" font-weight="800" fill="{TEXT}">{esc(title)}</text>{p}'
            f'<text x="{x + 20}" y="{y + 52}" font-family="{FONT}" font-size="12.5" font-weight="500" fill="{MUTED}">{esc(sub)}</text></g>')


def packet(path_id, color, dur, begin=0, r=3.6, reverse=False):
    kp = "1;0" if reverse else "0;1"
    return (f'<circle r="{r}" fill="{color}" filter="url(#glow)"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" '
            f'keyPoints="{kp}" keyTimes="0;1" calcMode="linear"><mpath href="#{path_id}"/></animateMotion></circle>')


GLOW = '<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'


# ------------------------------------------------------ Garbigo architecture
def garbigo_arch():
    W, H = 1200, 560
    defs = (grad("bg", [(0, "#0a1426", None), (1, "#0d1a2e", None)], "0", "0", "1", "1") + GLOW
            + '<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#3b9eff" fill-opacity="0.12"/></pattern>')
    style = f"""
    .lab{{font:700 12px {MONO};letter-spacing:3px;fill:{MUTED}}} .ln{{stroke-dasharray:3 7;animation:flow 2.6s linear infinite}}
    @keyframes flow{{to{{stroke-dashoffset:-40}}}}
    @keyframes rise{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
    .r{{animation:rise .7s ease-out backwards}}
    .chip{{font:700 12.5px {FONT}}}
    """
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="20" fill="url(#bg)" stroke="{EDGE}"/>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="20" fill="url(#dots)"/>',
         f'<text x="36" y="40" class="lab">GARBIGO  ·  SMART WASTE PLATFORM</text>']
    lg = 1160
    for label, col in [("wallet account sync", PINK), ("chat with the collector", PURPLE)]:
        lg -= len(label) * 7 + 34
        b.append(f'<circle cx="{lg}" cy="36" r="4.5" fill="{col}"/><text x="{lg + 12}" y="40" font-family="{FONT}" font-size="12.5" fill="{MUTED}">{label}</text>')
    # app
    ax, ay, aw, ah = 330, 62, 540, 76
    b.append(f'<g class="r"><rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="16" fill="{CARD}" stroke="#4fc3f7" stroke-opacity="0.8"/>'
             f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="16" fill="#4fc3f7" fill-opacity="0.08"/>'
             f'<text x="{ax + aw/2}" y="{ay + 31}" text-anchor="middle" font-family="{FONT}" font-size="20" font-weight="800" fill="{TEXT}">Garbigo App  ·  Flutter</text>'
             f'<text x="{ax + aw/2}" y="{ay + 55}" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{MUTED}">Android  ·  iOS  ·  web  ·  desktop   |   clients, collectors, operations, finance, support, admin</text></g>')
    services = [
        ("Auth", "accounts, JWT, roles,\ncollector applications", BLUE, 8080), ("Collection", "pickups, routes,\nassignment, ratings", GREEN, 8081),
        ("Messenger", "chats, calls,\nlive location", PURPLE, 8082), ("Wallet", "one USD wallet,\nfive payment rails", ORANGE, 8084),
        ("C2B Hakikisha", "M-Pesa account\nname lookup", PINK, 8090),
    ]
    bw, gap, sy, sh = 190, 24, 215, 96
    x0 = (W - (5 * bw + 4 * gap)) / 2
    cx = []
    for i, (name, sub, col, port) in enumerate(services):
        x = x0 + i * (bw + gap)
        cx.append(x + bw / 2)
        l1, l2 = sub.split("\n")
        b.append(f'<g class="r" style="animation-delay:{0.15 + i * 0.12}s"><rect x="{x}" y="{sy}" width="{bw}" height="{sh}" rx="14" fill="{CARD}" stroke="{col}" stroke-opacity="0.8"/>'
                 f'<rect x="{x}" y="{sy}" width="{bw}" height="{sh}" rx="14" fill="{col}" fill-opacity="0.08"/>'
                 f'<rect x="{x}" y="{sy}" width="{bw}" height="5" rx="2.5" fill="{col}"/>'
                 f'<text x="{x + 16}" y="{sy + 34}" font-family="{FONT}" font-size="17" font-weight="800" fill="{TEXT}">{esc(name)}</text>'
                 f'<text x="{x + bw - 14}" y="{sy + 34}" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{col}">:{port}</text>'
                 f'<text x="{x + 16}" y="{sy + 61}" font-family="{FONT}" font-size="12.5" fill="{MUTED}">{esc(l1)}</text>'
                 f'<text x="{x + 16}" y="{sy + 79}" font-family="{FONT}" font-size="12.5" fill="{MUTED}">{esc(l2)}</text></g>')
    # data band
    dy = 470
    b.append(f'<rect x="{x0}" y="{dy}" width="{5 * bw + 4 * gap}" height="62" rx="14" fill="{CARD}" stroke="{EDGE}"/>')
    b.append(f'<text x="{x0 + 20}" y="{dy + 36}" class="lab">DATA</text>')
    cxp = x0 + 110
    for name, col in [("MongoDB", "#47a248"), ("Redis", "#dc382d"), ("RabbitMQ", "#ff6600")]:
        w = len(name) * 9 + 44
        b.append(f'<rect x="{cxp}" y="{dy + 15}" width="{w}" height="32" rx="16" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.7"/>'
                 f'<circle cx="{cxp + 18}" cy="{dy + 31}" r="5" fill="{col}"/><text x="{cxp + 32}" y="{dy + 36}" class="chip" fill="{TEXT}">{name}</text>')
        cxp += w + 14
    b.append(f'<text x="{x0 + 5 * bw + 4 * gap - 20}" y="{dy + 36}" text-anchor="end" font-family="{FONT}" font-size="13" fill="{MUTED}">JWT issued by Auth, trusted by every service</text>')
    # vertical lines service -> data (behind)
    paths = []
    for i, c in enumerate(cx):
        b.insert(3, f'<line x1="{c}" y1="{sy + sh}" x2="{c}" y2="{dy}" stroke="{EDGE}" stroke-width="1.5" stroke-dasharray="2 6"/>')
    # app -> services
    ax_c = ax + aw / 2
    for i, c in enumerate(cx):
        col = services[i][2]
        d = f"M{ax_c + (i - 2) * 70} {ay + ah} C{ax_c + (i - 2) * 70} {sy - 40} {c} {sy - 70} {c} {sy}"
        b.insert(3, f'<path id="p{i}" d="{d}" stroke="{col}" stroke-opacity="0.55" stroke-width="1.6" class="ln"/>')
        b.append(packet(f"p{i}", col, 2.4 + i * 0.35, i * 0.3))
        b.append(packet(f"p{i}", TEXT, 2.9 + i * 0.3, 1 + i * 0.25, 2.6, True))
    # collection -> wallet arc (below), collection -> messenger, wallet -> C2B
    x_col, x_wal = cx[1], cx[3]
    arc = f"M{x_col} {sy + sh} Q{(x_col + x_wal) / 2} {sy + sh + 70} {x_wal} {sy + sh}"
    b.insert(3, f'<path id="arc" d="{arc}" stroke="{ORANGE}" stroke-opacity="0.7" stroke-width="1.8" class="ln"/>')
    b.append(packet("arc", ORANGE, 3.2, 0.5))
    b.append(f'<text x="{(x_col + x_wal) / 2 - 90}" y="{sy + sh + 52}" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{ORANGE}">collector paid from the client wallet</text>')
    mid1 = (cx[1] + cx[2]) / 2
    b.append(f'<path id="chat" d="M{cx[1] + bw/2 - 4} {sy + 62} H{cx[2] - bw/2 + 4}" stroke="{PURPLE}" stroke-width="1.8" class="ln"/>')
    b.append(packet("chat", PURPLE, 1.6, 0))
    b.append(f'<path id="sync" d="M{cx[3] + bw/2 - 4} {sy + 62} H{cx[4] - bw/2 + 4}" stroke="{PINK}" stroke-width="1.8" class="ln"/>')
    b.append(packet("sync", PINK, 1.6, 0.3))
    # payment rails under wallet, Safaricom under C2B
    rails = [("M-Pesa", GREEN), ("Cards", "#7a73ff"), ("PayPal", "#2a7de1"), ("Flutterwave", "#f5a623"), ("Crypto", "#6c8cff")]
    ry = 392
    b.append(f'<text x="{cx[3] - 154}" y="{ry - 10}" class="lab" style="font-size:11px">PAYMENT RAILS</text>')
    rx = cx[3] - 154
    for name, col in rails:
        w = len(name) * 8.4 + 34
        b.append(f'<rect x="{rx}" y="{ry}" width="{w}" height="30" rx="15" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.65"/>'
                 f'<circle cx="{rx + 15}" cy="{ry + 15}" r="4.5" fill="{col}"/><text x="{rx + 27}" y="{ry + 20}" class="chip" fill="{TEXT}">{name}</text>')
        rx += w + 10
    b.append(f'<path id="rails" d="M{cx[3]} {sy + sh} V{ry}" stroke="{ORANGE}" stroke-opacity="0.0"/>')
    sf_y = 330
    b.append(f'<g><rect x="{cx[4] - 78}" y="{sf_y}" width="156" height="30" rx="15" fill="{GREEN}" fill-opacity="0.14" stroke="{GREEN}" stroke-opacity="0.65"/>'
             f'<circle cx="{cx[4] - 62}" cy="{sf_y + 15}" r="4.5" fill="{GREEN}"/><text x="{cx[4] - 50}" y="{sf_y + 20}" class="chip" fill="{TEXT}">Safaricom asks</text></g>')
    b.append(f'<path id="saf" d="M{cx[4]} {sf_y} V{sy + sh}" stroke="{GREEN}" stroke-width="1.8" class="ln"/>')
    b.append(packet("saf", GREEN, 2.2, 0))
    write("garbigo-architecture.svg", svg(W, H, "".join(b), defs, style, "Garbigo platform architecture",
                                         "Flutter app talking to the auth, collection, messenger, wallet and C2B Hakikisha services on MongoDB, Redis and RabbitMQ"))


# ----------------------------------------------------- Premisave AI radar
def premisave_radar():
    W, H = 1200, 520
    cx0, cy0, R = 300, 282, 172
    defs = (grad("bg", [(0, "#0a1426", None), (1, "#10162e", None)], "0", "0", "1", "1") + GLOW
            + radial("beam", [(0, GREEN, 0.5), (1, GREEN, 0.0)], "0", "0.5", "1")
            + radial("core", [(0, PURPLE, 0.9), (1, PURPLE, 0.0)]))
    style = f"""
    .lab{{font:700 12px {MONO};letter-spacing:3px;fill:{MUTED}}} .svc{{font:700 12.5px {FONT};fill:{TEXT}}}
    .row{{font:600 15px {FONT};fill:{TEXT}}} .sub{{font:500 12.5px {FONT};fill:{MUTED}}}
    @keyframes pulse{{0%{{r:5;opacity:.85}}60%,100%{{r:20;opacity:0}}}}
    @keyframes blink{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
    @keyframes press{{0%,70%,100%{{transform:scale(1)}}80%{{transform:scale(1.07)}}}}
    """
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="20" fill="url(#bg)" stroke="{EDGE}"/>',
         f'<text x="36" y="40" class="lab">PREMISAVE  ·  REAL ESTATE PLATFORM</text>']
    for r in (R, R * 0.66, R * 0.33):
        b.append(f'<circle cx="{cx0}" cy="{cy0}" r="{r}" stroke="{BLUE}" stroke-opacity="0.22" stroke-dasharray="3 6"/>')
    b.append(f'<line x1="{cx0 - R}" y1="{cy0}" x2="{cx0 + R}" y2="{cy0}" stroke="{BLUE}" stroke-opacity="0.12"/><line x1="{cx0}" y1="{cy0 - R}" x2="{cx0}" y2="{cy0 + R}" stroke="{BLUE}" stroke-opacity="0.12"/>')
    # sweep
    wedge = f"M{cx0} {cy0} L{cx0 + R} {cy0} A{R} {R} 0 0 0 {cx0 + R * math.cos(-0.7):.1f} {cy0 + R * math.sin(-0.7):.1f} Z"
    b.append(f'<g><path d="{wedge}" fill="url(#beam)" transform="translate({cx0 - cx0} 0)"/>'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx0} {cy0}" to="360 {cx0} {cy0}" dur="8s" repeatCount="indefinite"/></g>')
    svcs = [("Auth", BLUE), ("Messenger", PURPLE), ("Listing", GREEN), ("Wallet", ORANGE), ("Property", "#4fc3f7"), ("C2B", PINK), ("Developer", GOLD)]
    n = len(svcs)
    for i, (name, col) in enumerate(svcs):
        ang = -math.pi / 2 + i * 2 * math.pi / n
        x, y = cx0 + (R - 8) * math.cos(ang), cy0 + (R - 8) * math.sin(ang)
        # beam rotates clockwise in screen space; node is hit when beam angle reaches ang
        frac = ((ang + 0.0) % (2 * math.pi)) / (2 * math.pi)
        delay = -(8 - frac * 8) % 8
        b.append(f'<path id="s{i}" d="M{cx0} {cy0} L{x:.1f} {y:.1f}" stroke="{col}" stroke-opacity="0.28" stroke-width="1.4"/>')
        b.append(packet(f"s{i}", col, 2.4, i * 0.35))
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{col}" style="animation:pulse 8s ease-out infinite;animation-delay:{delay:.2f}s"/>')
        w = len(name) * 8.2 + 26
        lx = x + (0 if abs(math.cos(ang)) < 0.3 else (w / 2 + 12) * (1 if math.cos(ang) > 0 else -1))
        ly = y + (-22 if math.sin(ang) < -0.3 else (28 if math.sin(ang) > 0.3 else 5))
        b.append(f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{col}"/><rect x="{lx - w/2:.1f}" y="{ly - 14:.1f}" width="{w:.1f}" height="24" rx="12" fill="#0b1630" fill-opacity="0.9" stroke="{col}" stroke-opacity="0.7"/>'
                 f'<text x="{lx:.1f}" y="{ly + 3:.1f}" text-anchor="middle" class="svc">{name}</text></g>')
    b.append(f'<circle cx="{cx0}" cy="{cy0}" r="58" fill="url(#core)"><animate attributeName="r" values="52;64;52" dur="3.6s" repeatCount="indefinite"/></circle>'
             f'<circle cx="{cx0}" cy="{cy0}" r="38" fill="{CARD}" stroke="{PURPLE}" stroke-width="2"/>'
             f'<text x="{cx0}" y="{cy0 - 2}" text-anchor="middle" font-family="{FONT}" font-size="20" font-weight="800" fill="{TEXT}">AI</text>'
             f'<text x="{cx0}" y="{cy0 + 16}" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PURPLE}" letter-spacing="1.5">AGENT</text>')
    # right panel
    px = 640
    b.append(f'<text x="{px}" y="96" font-family="{FONT}" font-size="34" font-weight="800" fill="{TEXT}">Premisave AI</text>')
    b.append(f'<text x="{px}" y="126" font-family="{FONT}" font-size="16" fill="{MUTED}">Ask once. It does the rounds across seven services.</text>')
    rows = [("Acts as the person who is signed in", "Same token as every other service. No powers of its own.", BLUE),
            ("Approval card before anything changes", "Emails, data changes and money wait for a yes.", ORANGE),
            ("Claude, DeepSeek or OpenAI", "An administrator picks the model and the keys.", PURPLE),
            ("Web console and Flutter app", "Tags with @ bring other people or records in.", GREEN)]
    for i, (t, s_, col) in enumerate(rows):
        y = 168 + i * 62
        b.append(f'<g><circle cx="{px + 12}" cy="{y}" r="6" fill="{col}"><animate attributeName="opacity" values="0.5;1;0.5" dur="{2.4 + i * 0.4}s" repeatCount="indefinite"/></circle>'
                 f'<text x="{px + 32}" y="{y + 5}" class="row">{esc(t)}</text><text x="{px + 32}" y="{y + 25}" class="sub">{esc(s_)}</text></g>')
    # approval card mock
    cy = 420
    b.append(f'<g><rect x="{px}" y="{cy}" width="500" height="64" rx="14" fill="{CARD}" stroke="{ORANGE}" stroke-opacity="0.7"/>'
             f'<text x="{px + 20}" y="{cy + 27}" class="row" font-size="14">Send this email?</text>'
             f'<text x="{px + 20}" y="{cy + 47}" class="sub">Nothing is sent until you approve.</text>'
             f'<g style="transform-origin:{px + 432}px {cy + 32}px;animation:press 4s ease-in-out infinite"><rect x="{px + 376}" y="{cy + 16}" width="100" height="32" rx="16" fill="{GREEN_D}"/>'
             f'<text x="{px + 426}" y="{cy + 37}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="800" fill="#ffffff">Approve</text></g></g>')
    write("premisave-ai-radar.svg", svg(W, H, "".join(b), defs, style, "Premisave AI agent",
                                      "An AI agent scanning the Premisave auth, messenger, listing, wallet, property, C2B and developer services"))


# --------------------------------------------------- Daraja Agent-X flow
def agentx_flow():
    W, H = 1200, 340
    defs = grad("bg", [(0, "#0a1f1a", None), (1, "#0b1220", None)], "0", "0", "1", "1") + GLOW
    style = f"""
    .lab{{font:700 12px {MONO};letter-spacing:3px;fill:{GREEN}}} .t{{font:800 17px {FONT};fill:{TEXT}}} .s{{font:500 12.5px {FONT};fill:{MUTED}}}
    .q{{font:600 13.5px {MONO};fill:{GREEN}}} @keyframes flow{{to{{stroke-dashoffset:-40}}}} .ln{{stroke-dasharray:3 7;animation:flow 2.4s linear infinite}}
    @keyframes lit{{0%,100%{{opacity:.35}}8%,22%{{opacity:1}}30%{{opacity:.35}}}}
    """
    steps = [("1 · Chat", "English or Swahili, text,\nvoice, photo, location", BLUE, '"send 500 to Mama"'),
             ("2 · Prepare", "Claude with tool use.\nOnly prepare tools exist", PURPLE, "prepared, not sent"),
             ("3 · Approve", "The customer approves\non their own phone", ORANGE, "approved by you"),
             ("4 · Pay", "Finished inside M-Pesa,\nthe system that works", GREEN, "done in M-Pesa")]
    bw, gap, y0 = 245, 62, 88
    x0 = (W - (4 * bw + 3 * gap)) / 2
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="20" fill="url(#bg)" stroke="{EDGE}"/>',
         f'<text x="36" y="40" class="lab">DARAJA AGENT-X  ·  CHAT, APPROVE, PAY INSIDE M-PESA</text>']
    cyc = 9.6
    for i, (t, s_, col, q) in enumerate(steps):
        x = x0 + i * (bw + gap)
        a, c = s_.split("\n")
        b.append(f'<g><rect x="{x}" y="{y0}" width="{bw}" height="120" rx="16" fill="{CARD}" stroke="{col}" stroke-opacity="0.75"/>'
                 f'<rect x="{x}" y="{y0}" width="{bw}" height="120" rx="16" fill="{col}" fill-opacity="0.08"><animate attributeName="fill-opacity" values="0.06;0.28;0.06;0.06" keyTimes="0;{(i*0.25+0.05):.3f};{(i*0.25+0.2):.3f};1" dur="{cyc}s" repeatCount="indefinite"/></rect>'
                 f'<text x="{x + 20}" y="{y0 + 34}" class="t">{t}</text><text x="{x + 20}" y="{y0 + 60}" class="s">{esc(a)}</text><text x="{x + 20}" y="{y0 + 78}" class="s">{esc(c)}</text>'
                 f'<text x="{x + 20}" y="{y0 + 106}" class="q" fill="{col}" style="fill:{col}">{esc(q)}</text></g>')
        if i < 3:
            x1, x2 = x + bw, x + bw + gap
            b.append(f'<path id="a{i}" d="M{x1 + 4} {y0 + 60} H{x2 - 4}" stroke="{col}" stroke-width="2" class="ln"/>')
            b.append(f'<path d="M{x2 - 12} {y0 + 52} L{x2 - 3} {y0 + 60} L{x2 - 12} {y0 + 68}" stroke="{col}" stroke-width="2" stroke-linecap="round"/>')
            b.append(packet(f"a{i}", col, 1.5, i * 0.9))
    # guardrails
    gy = 252
    rails = [("The assistant never moves money", BLUE), ("The phone number comes from the signed-in token", PURPLE), ("Details are checked against a whitelist", GREEN)]
    gx = x0
    for t, col in rails:
        w = len(t) * 7.4 + 44
        b.append(f'<rect x="{gx}" y="{gy}" width="{w:.0f}" height="34" rx="17" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.6"/>'
                 f'<path d="M{gx + 14} {gy + 17} l5 5 l9 -10" stroke="{col}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<text x="{gx + 38}" y="{gy + 22}" font-family="{FONT}" font-size="13" font-weight="600" fill="{TEXT}">{esc(t)}</text>')
        gx += w + 14
    write("agentx-flow.svg", svg(W, H, "".join(b), defs, style, "Daraja Agent-X flow",
                               "A customer chats, the assistant prepares the request, the customer approves on their own phone and M-Pesa completes it"))


if __name__ == "__main__":
    header()
    divider()
    footer()
    for i, (slug, title, color) in enumerate(SECTIONS, 1):
        section(slug, title, color, i)
    stack()
    safaricom()
    garbigo_arch()
    premisave_radar()
    agentx_flow()
