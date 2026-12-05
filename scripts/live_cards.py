"""Builds the live profile cards from the GitHub API: stats, languages, streak, one card per repository and the avatar.

Run by .github/workflows/profile-cards.yml every day. Needs a token in GH_TOKEN (the workflow passes PROFILE_TOKEN if you
saved one, otherwise the built in GITHUB_TOKEN). Standard library only.

    python3 scripts/live_cards.py --out dist
    python3 scripts/live_cards.py --out /tmp/preview --sample     (made up numbers, only to look at the layout)
"""
import argparse
import base64
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request
import zlib

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *  # noqa

LOGIN = os.environ.get("PROFILE_LOGIN", "peacemakerbill")
API = "https://api.github.com/graphql"

# Repositories that get a card, with the colour of their family and a fallback blurb used when GitHub has no description.
GROUPS = {"garbigo": GREEN, "premisave": BLUE, "agentx": PURPLE, "earlier": ORANGE}
CARDS = {
    "garbigo_auth-service": "garbigo", "garbigo-collection-service": "garbigo", "garbigo-messenger-service": "garbigo",
    "garbigo-wallet-service": "garbigo", "garbigo-c2b-hakiksha-service_m-pesa": "garbigo", "garbigo_flutter_frontend": "garbigo",
    "premisave_auth_service": "premisave", "premisave-wallet-service": "premisave", "premisave-listing-service": "premisave",
    "premisave-property-management-service": "premisave", "premisave-messenger-service": "premisave",
    "premisave-developer-service": "premisave", "premisave-ai-service": "premisave",
    "premisave-c2b-hakikisha-service-m-pesa": "premisave", "premisave_flutter_frontend": "premisave",
    "mpesa-ai-agent": "agentx", "nawassco_flutter_frontend": "earlier", "nawassco_node_backend": "earlier",
}
FALLBACK = {
    "mpesa-ai-agent": "Daraja Agent-X: chat with an assistant, approve on your phone and pay inside M-Pesa.",
    "nawassco_flutter_frontend": "Flutter app for NAWASSCO: sign in, profile, admin dashboard, dark mode, all platforms.",
    "nawassco_node_backend": "Node.js and TypeScript backend for the NAWASSCO app.",
}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def fmt(n):
    n = int(n)
    if n >= 1000:
        return f"{n / 1000:.2f}".rstrip("0").rstrip(".") + "k"
    return str(n)


def ago(iso):
    try:
        t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except Exception:
        return ""
    d = (dt.datetime.now(dt.timezone.utc) - t).days
    if d <= 0:
        return "updated today"
    if d == 1:
        return "updated yesterday"
    if d < 30:
        return f"updated {d} days ago"
    if d < 365:
        return f"updated {d // 30} mo ago"
    return f"updated {d // 365} y ago"


# ------------------------------------------------------------------- data
def gql(query, variables):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("No token: set GH_TOKEN.")
    req = urllib.request.Request(
        API, data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-cards", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    if out.get("errors"):
        raise SystemExit("GitHub said: " + json.dumps(out["errors"])[:600])
    return out["data"]


PROFILE_Q = """query($login:String!){ user(login:$login){ name login createdAt avatarUrl(size:300)
 followers{totalCount} following{totalCount} pullRequests{totalCount} issues{totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100,orderBy:{field:PUSHED_AT,direction:DESC}){
  totalCount nodes{ name description url stargazerCount forkCount pushedAt isArchived
   primaryLanguage{name color}
   languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}
   repositoryTopics(first:6){nodes{topic{name}}} } } } }"""

YEAR_Q = """query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
 contributionsCollection(from:$from,to:$to){ totalCommitContributions totalIssueContributions totalPullRequestContributions
  totalPullRequestReviewContributions restrictedContributionsCount
  contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }"""


def fetch():
    u = gql(PROFILE_Q, {"login": LOGIN})["user"]
    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    commits = contributions = reviews = 0
    days = {}
    start = created
    while start < now:
        end = min(start + dt.timedelta(days=364), now)
        c = gql(YEAR_Q, {"login": LOGIN, "from": start.isoformat(), "to": end.isoformat()})["user"]["contributionsCollection"]
        commits += c["totalCommitContributions"] + c["restrictedContributionsCount"]
        reviews += c["totalPullRequestReviewContributions"]
        contributions += c["contributionCalendar"]["totalContributions"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
        start = end + dt.timedelta(seconds=1)
    repos = u["repositories"]["nodes"]
    return {
        "name": u["name"] or u["login"], "login": u["login"], "created": u["createdAt"], "avatar": u["avatarUrl"],
        "followers": u["followers"]["totalCount"], "following": u["following"]["totalCount"],
        "prs": u["pullRequests"]["totalCount"], "issues": u["issues"]["totalCount"], "repo_count": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos), "commits": commits, "contributions": contributions, "reviews": reviews,
        "days": days, "repos": repos,
    }


def sample():
    import random
    random.seed(4)
    today = dt.date.today()
    days = {(today - dt.timedelta(days=i)).isoformat(): (random.randint(1, 9) if random.random() > 0.15 else 0) for i in range(280)}
    langs = [("Java", "#b07219", 640), ("Dart", "#00B4AB", 420), ("TypeScript", "#3178c6", 120), ("Python", "#3572A5", 60), ("HTML", "#e34c26", 90), ("Shell", "#89e051", 30)]
    repos = []
    for n in CARDS:
        repos.append({"name": n, "description": "Garbigo wallet service: wallets, deposits, withdrawals and currency conversion with M-Pesa, Stripe and crypto (NOWPayments), plus B2C Hakikisha name checks on phone numbers. Spring Boot 4, Java 21, MongoDB.", "stargazerCount": 0, "forkCount": 0, "pushedAt": "2026-12-03T10:00:00Z", "isArchived": False,
                      "primaryLanguage": {"name": "Java" if "flutter" not in n else "Dart", "color": "#b07219" if "flutter" not in n else "#00B4AB"},
                      "languages": {"edges": [{"size": s, "node": {"name": l, "color": c}} for l, c, s in langs]},
                      "repositoryTopics": {"nodes": [{"topic": {"name": t}} for t in ("spring-boot", "java", "mongodb")]}})
    return {"name": "Bill Graham Peacemaker", "login": LOGIN, "created": "2026-03-01T00:00:00Z", "avatar": None, "followers": 3, "following": 5,
            "prs": 12, "issues": 4, "repo_count": 20, "stars": 7, "commits": 1200, "contributions": 1500, "reviews": 0, "days": days, "repos": repos}


# --------------------------------------------------------------- rendering
SHARED_STYLE = f"""
@keyframes rise{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
@keyframes sweep{{from{{transform:translateX(-120%)}}to{{transform:translateX(320%)}}}}
@keyframes draw{{from{{stroke-dashoffset:var(--len)}}to{{stroke-dashoffset:0}}}}
@keyframes pulse{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
.r{{animation:rise .8s ease-out backwards}}
.lab{{font:700 12px {MONO};letter-spacing:3px;fill:{MUTED}}}
"""


def card_bg(w, h, c1=BLUE, c2=GREEN):
    return (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="{CARD}" stroke="{EDGE}"/>'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="url(#wash)"/>'), \
           grad("wash", [(0, c1, 0.12), (0.6, c1, 0.0), (1, c2, 0.08)], "0", "0", "1", "1")


def stats_card(d):
    W, H = 600, 280
    bg, wash = card_bg(W, H)
    age_days = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(d["created"].replace("Z", "+00:00"))).days
    age = f"{age_days // 365} y" if age_days >= 365 else f"{max(age_days // 30, 1)} mo"
    tiles = [("Contributions", d["contributions"], BLUE), ("Commits", d["commits"], GREEN), ("Pull requests", d["prs"], PURPLE),
             ("Issues", d["issues"], ORANGE), ("Stars earned", d["stars"], GOLD), ("Public repos", d["repo_count"], PINK)]
    b = [bg, f'<text x="28" y="40" class="lab">GITHUB STATS</text>',
         text(28, 72, d["name"], 22, TEXT, 800), text(W - 28, 72, f"@{d['login']}", 14, MUTED, 600, "end", MONO)]
    for i, (label, val, col) in enumerate(tiles):
        x = 28 + (i % 3) * 184
        y = 98 + (i // 3) * 80
        b.append(f'<g class="r" style="animation-delay:{0.1 + i * 0.1}s"><rect x="{x}" y="{y}" width="170" height="68" rx="12" fill="{col}" fill-opacity="0.09" stroke="{col}" stroke-opacity="0.4"/>'
                 f'<text x="{x + 14}" y="{y + 38}" font-family="{FONT}" font-size="28" font-weight="800" fill="{col}">{fmt(val)}</text>'
                 f'<text x="{x + 14}" y="{y + 57}" font-family="{FONT}" font-size="12" font-weight="600" fill="{MUTED}">{label}</text>'
                 f'<rect x="{x + 14}" y="{y + 63}" width="40" height="2" rx="1" fill="{col}"><animate attributeName="width" values="0;40;{150 if i % 2 else 60};40" dur="6s" repeatCount="indefinite"/></rect></g>')
    b.append(text(28, 266, f"{fmt(d['followers'])} followers  ·  {fmt(d['following'])} following  ·  on GitHub for {age}", 12.5, MUTED, 600))
    return svg(W, H, "".join(b), wash, SHARED_STYLE, "GitHub stats", f"{d['contributions']} contributions, {d['commits']} commits")


def languages_card(d):
    W, H = 600, 280
    bg, wash = card_bg(W, H, PURPLE, BLUE)
    tot = {}
    for r in d["repos"]:
        if r.get("isArchived"):
            continue
        for e in r["languages"]["edges"]:
            n = e["node"]
            t = tot.setdefault(n["name"], [0, n["color"] or "#8b9bb4"])
            t[0] += e["size"]
    items = sorted(tot.items(), key=lambda kv: -kv[1][0])
    total = sum(v[0] for _, v in items) or 1
    top = items[:6]
    rest = total - sum(v[0] for _, v in top)
    segs = [(n, v[1], v[0] / total) for n, v in top] + ([("Other", "#586377", rest / total)] if rest > 0 else [])
    cx, cy, r = 150, 164, 78
    circ = 2 * math.pi * r
    b = [bg, f'<text x="28" y="40" class="lab">TOP LANGUAGES</text>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{EDGE}" stroke-width="22"/>']
    off = 0
    for i, (n, col, frac) in enumerate(segs):
        ln = max(frac * circ - 2, 0.5)
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{col}" stroke-width="22" stroke-dasharray="{ln:.2f} {circ - ln:.2f}" stroke-dashoffset="{-off:.2f}" '
                 f'transform="rotate(-90 {cx} {cy})" style="--len:{ln:.1f};animation:fade .9s ease-out backwards;animation-delay:{i * 0.15}s"/>')
        off += frac * circ
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 22}" stroke="{BLUE}" stroke-opacity="0.25" stroke-dasharray="2 10" stroke-width="1.5"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="40s" repeatCount="indefinite"/></circle>')
    b.append(text(cx, cy - 2, str(len(items)), 30, TEXT, 800, "middle"))
    b.append(text(cx, cy + 20, "languages", 12, MUTED, 600, "middle"))
    for i, (n, col, frac) in enumerate(segs):
        y = 76 + i * 29
        b.append(f'<g class="r" style="animation-delay:{0.2 + i * 0.08}s"><circle cx="304" cy="{y}" r="6" fill="{col}"/>'
                 f'<text x="320" y="{y + 5}" font-family="{FONT}" font-size="14" font-weight="700" fill="{TEXT}">{esc(n)}</text>'
                 f'<text x="{W - 28}" y="{y + 5}" text-anchor="end" font-family="{MONO}" font-size="13" font-weight="700" fill="{MUTED}">{frac * 100:.1f}%</text>'
                 f'<rect x="320" y="{y + 11}" width="{W - 28 - 320}" height="3" rx="1.5" fill="{EDGE}"/>'
                 f'<rect x="320" y="{y + 11}" width="{(W - 348) * frac:.1f}" height="3" rx="1.5" fill="{col}"/></g>')
    style = SHARED_STYLE + "@keyframes fade{from{opacity:0}to{opacity:1}}"
    return svg(W, H, "".join(b), wash, style, "Top languages", ", ".join(n for n, _, _ in segs))


def streaks(days):
    ds = sorted(days)
    today = dt.date.today()
    longest = cur = 0
    best_end = None
    prev = None
    run = 0
    for s in ds:
        day = dt.date.fromisoformat(s)
        if days[s] > 0:
            run = run + 1 if prev and (day - prev).days == 1 else 1
            prev = day
            if run > longest:
                longest, best_end = run, day
        else:
            run = 0
            prev = None
    # current streak counts back from today, or from yesterday if today has nothing yet
    d = today
    if days.get(d.isoformat(), 0) == 0:
        d -= dt.timedelta(days=1)
    while days.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    return cur, longest, best_end


def streak_card(d):
    W, H = 1200, 220
    bg, wash = card_bg(W, H, ORANGE, GREEN)
    cur, longest, best_end = streaks(d["days"])
    ending = best_end.strftime("%d %b %Y") if best_end else "n/a"
    cols = [("Total contributions", fmt(d["contributions"]), "since joining GitHub", BLUE, 1.0),
            ("Current streak", str(cur), "days in a row", ORANGE, min(cur / max(longest, 1), 1)),
            ("Longest streak", str(longest), f"days, ending {ending}", GREEN, 1.0)]
    b = [bg, f'<text x="32" y="42" class="lab">CONTRIBUTION STREAK</text>']
    r = 58
    circ = 2 * math.pi * r
    for i, (label, big, sub, col, frac) in enumerate(cols):
        cx = 120 + i * 400
        size = 38 if len(big) < 5 else 30
        b.append(f'<g class="r" style="animation-delay:{i * 0.2}s">'
                 f'<circle cx="{cx}" cy="132" r="{r}" stroke="{EDGE}" stroke-width="8"/>'
                 f'<circle cx="{cx}" cy="132" r="{r}" stroke="{col}" stroke-width="8" stroke-linecap="round" '
                 f'stroke-dasharray="{max(frac * circ, 1):.1f} {circ:.1f}" transform="rotate(-90 {cx} 132)">'
                 f'<animate attributeName="stroke-dasharray" values="0 {circ:.1f};{max(frac * circ, 1):.1f} {circ:.1f}" dur="1.6s" fill="freeze"/></circle>'
                 f'<text x="{cx}" y="{132 + size * 0.35:.0f}" text-anchor="middle" font-family="{FONT}" font-size="{size}" font-weight="800" fill="{col}">{big}</text>'
                 f'<text x="{cx + r + 26}" y="124" font-family="{FONT}" font-size="15" font-weight="700" fill="{TEXT}">{label}</text>'
                 f'<text x="{cx + r + 26}" y="146" font-family="{FONT}" font-size="12.5" fill="{MUTED}">{esc(sub)}</text></g>')
    return svg(W, H, "".join(b), wash, SHARED_STYLE, "Contribution streak", f"current {cur}, longest {longest}")


def wrap(s, width=50, lines=2):
    words, out, line = (s or "").split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line)
            line = w
            if len(out) == lines:
                break
        else:
            line = f"{line} {w}".strip()
    if len(out) < lines and line:
        out.append(line)
    if len(out) == lines and len(" ".join(words)) > len(" ".join(out)):
        out[-1] = out[-1][: width - 1].rstrip(" ,.;") + "..."
    return out


def repo_card(r, group):
    W, H = 400, 186
    col = GROUPS[group]
    name = r["name"]
    desc = r.get("description") or FALLBACK.get(name, "")
    bg, wash = card_bg(W, H, col, col)
    b = [bg, f'<rect x="1" y="14" width="4" height="{H - 28}" rx="2" fill="{col}"/>',
         f'<g transform="translate(24 24)"><rect width="18" height="22" rx="3" stroke="{col}" stroke-width="1.8"/><path d="M5 6h8M5 11h8" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/></g>',
         f'<text x="52" y="42" font-family="{FONT}" font-size="{16.5 if len(name) <= 30 else 14}" font-weight="800" fill="{TEXT}">{esc(name if len(name) <= 44 else name[:43] + "...")}</text>']
    for i, ln in enumerate(wrap(desc, 56, 3)):
        b.append(f'<text x="24" y="{72 + i * 18}" font-family="{FONT}" font-size="12.5" fill="{MUTED}">{esc(ln)}</text>')
    topics = [t["topic"]["name"] for t in r["repositoryTopics"]["nodes"]][:3]
    x = 24
    for t in topics:
        w = len(t) * 6.6 + 18
        if x + w > W - 20:
            break
        b.append(f'<rect x="{x}" y="128" width="{w:.0f}" height="20" rx="10" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.4"/>'
                 f'<text x="{x + w / 2:.0f}" y="142" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="600" fill="{col}">{esc(t)}</text>')
        x += w + 6
    pl = r.get("primaryLanguage") or {}
    y = 170
    cx = 24
    if pl:
        b.append(f'<circle cx="{cx + 5}" cy="{y - 4}" r="5" fill="{pl.get("color") or MUTED}"/><text x="{cx + 16}" y="{y}" font-family="{FONT}" font-size="12" font-weight="600" fill="{TEXT}">{esc(pl["name"])}</text>')
        cx += 16 + len(pl["name"]) * 7 + 14
    b.append(f'<path d="M{cx + 6} {y - 11} l2.2 4.6 5 .7 -3.6 3.5 .9 5 -4.5 -2.4 -4.5 2.4 .9 -5 -3.6 -3.5 5 -.7z" fill="{GOLD}"/>'
             f'<text x="{cx + 20}" y="{y}" font-family="{FONT}" font-size="12" font-weight="600" fill="{TEXT}">{r["stargazerCount"]}</text>')
    cx += 20 + len(str(r["stargazerCount"])) * 7 + 12
    b.append(f'<path d="M{cx + 3} {y - 11} v5 a3 3 0 0 0 3 3 h2 a3 3 0 0 0 3 -3 v-5 M{cx + 9} {y - 3} v6" stroke="{MUTED}" stroke-width="1.5" stroke-linecap="round"/>'
             f'<text x="{cx + 20}" y="{y}" font-family="{FONT}" font-size="12" font-weight="600" fill="{TEXT}">{r["forkCount"]}</text>')
    b.append(f'<text x="{W - 20}" y="{y}" text-anchor="end" font-family="{FONT}" font-size="11" fill="{MUTED}">{esc(ago(r["pushedAt"]))}</text>')
    b.append(f'<rect x="0" y="0" width="60" height="{H}" fill="url(#sh)" opacity="0.5" style="animation:sweep 7s ease-in-out infinite;animation-delay:{(zlib.crc32(name.encode()) % 50) / 10}s"/>')
    style = SHARED_STYLE
    sh = grad("sh", [(0, "#ffffff", 0), (0.5, "#ffffff", 0.07), (1, "#ffffff", 0)])
    return svg(W, H, "".join(b), wash + sh, style, name, desc)


def fetch_bytes(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "profile-cards"}), timeout=30) as r:
            return r.read(), r.headers.get("Content-Type", "image/png")
    except Exception as e:
        print("avatar not fetched:", e)
        return None, None


def avatar(d):
    W = H = 240
    c = 120
    data, mime = fetch_bytes(d["avatar"]) if d.get("avatar") else (None, None)
    defs = (grad("ring", [(0, BLUE, None), (0.5, GREEN, None), (1, ORANGE, None)], "0", "0", "1", "1")
            + f'<clipPath id="cp"><circle cx="{c}" cy="{c}" r="84"/></clipPath>' + GLOW_F)
    if data:
        pic = f'<image href="data:{mime};base64,{base64.b64encode(data).decode()}" x="{c - 84}" y="{c - 84}" width="168" height="168" preserveAspectRatio="xMidYMid slice" clip-path="url(#cp)"/>'
    else:
        pic = (f'<circle cx="{c}" cy="{c}" r="84" fill="{CARD}"/><text x="{c}" y="{c + 18}" text-anchor="middle" font-family="{FONT}" font-size="54" font-weight="800" fill="{TEXT}">BG</text>')
    b = [f'<circle cx="{c}" cy="{c}" r="108" stroke="{EDGE}" stroke-width="1.5" stroke-dasharray="2 8"><animateTransform attributeName="transform" type="rotate" from="360 {c} {c}" to="0 {c} {c}" dur="30s" repeatCount="indefinite"/></circle>',
         f'<circle cx="{c}" cy="{c}" r="96" stroke="url(#ring)" stroke-width="5" stroke-linecap="round" stroke-dasharray="190 413" filter="url(#g)"><animateTransform attributeName="transform" type="rotate" from="0 {c} {c}" to="360 {c} {c}" dur="7s" repeatCount="indefinite"/></circle>',
         f'<circle cx="{c}" cy="{c}" r="96" stroke="url(#ring)" stroke-opacity="0.25" stroke-width="2"/>', pic]
    return svg(W, H, "".join(b), defs, "", "Profile picture")


GLOW_F = '<filter id="g" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--sample", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d = sample() if a.sample else fetch()

    def put(name, content):
        with open(os.path.join(a.out, name), "w", encoding="utf-8") as f:
            f.write(content)
        print("wrote", name)

    put("stats.svg", stats_card(d))
    put("languages.svg", languages_card(d))
    put("streak.svg", streak_card(d))
    put("avatar.svg", avatar(d))
    have = {r["name"]: r for r in d["repos"]}
    for name, group in CARDS.items():
        if name in have:
            put(f"repo-{slug(name)}.svg", repo_card(have[name], group))
        else:
            print("not on GitHub (skipped):", name)


if __name__ == "__main__":
    main()
