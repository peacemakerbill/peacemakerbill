"""Builds the live profile cards from the GitHub API: stats, languages, streak, one card per repository and the avatar.

Run by .github/workflows/profile-cards.yml every day. Needs a token in GH_TOKEN (the workflow passes PROFILE_TOKEN if you
saved one, otherwise the built in GITHUB_TOKEN). Standard library only. Same look as build_assets.py: flat, neutral, one accent,
light and dark by itself.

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
from svgkit import T, esc, rect, svg, wrap  # noqa

LOGIN = os.environ.get("PROFILE_LOGIN", "peacemakerbill")
API = "https://api.github.com/graphql"

# Repositories that get a card, and the family each belongs to. FALLBACK is used when GitHub has no description.
CARDS = {
    "garbigo_auth-service": "garbigo", "garbigo-collection-service": "garbigo", "garbigo-messenger-service": "garbigo",
    "garbigo-wallet-service": "garbigo", "garbigo-c2b-hakiksha-service_m-pesa": "garbigo", "garbigo_flutter_frontend": "garbigo",
    "garbigo-ai-service": "garbigo",
    "premisave_auth_service": "premisave", "premisave-wallet-service": "premisave", "premisave-listing-service": "premisave",
    "premisave-property-management-service": "premisave", "premisave-messenger-service": "premisave",
    "premisave-developer-service": "premisave", "premisave-ai-service": "premisave",
    "premisave-c2b-hakikisha-service-m-pesa": "premisave", "premisave_flutter_frontend": "premisave",
    "mpesa-ai-agent": "agentx", "nawassco_flutter_frontend": "earlier", "nawassco_node_backend": "earlier",
}
FALLBACK = {
    "garbigo-ai-service": "Garbigo AI: the assistant in every role's menu. It uses the person's own sign in and asks before it changes anything.",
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
    langs = [("Dart", "#00B4AB", 403), ("Java", "#b07219", 259), ("HTML", "#e34c26", 224), ("TypeScript", "#3178c6", 80), ("Python", "#3572A5", 22), ("JavaScript", "#f1e05a", 3), ("Shell", "#89e051", 9)]
    repos = []
    for n in CARDS:
        repos.append({"name": n, "description": "Garbigo wallet service: wallets, deposits, withdrawals and currency conversion with M-Pesa, Stripe and crypto (NOWPayments), plus B2C Hakikisha name checks on phone numbers. Spring Boot 4, Java 21, MongoDB.", "stargazerCount": 0, "forkCount": 0, "pushedAt": "2026-12-03T10:00:00Z", "isArchived": False,
                      "primaryLanguage": {"name": "Java" if "flutter" not in n else "Dart", "color": "#b07219" if "flutter" not in n else "#00B4AB"},
                      "languages": {"edges": [{"size": s, "node": {"name": l, "color": c}} for l, c, s in langs]},
                      "repositoryTopics": {"nodes": [{"topic": {"name": t}} for t in ("spring-boot", "java", "mongodb")]}})
    return {"name": "Bill Graham Peacemaker", "login": LOGIN, "created": "2026-03-01T00:00:00Z", "avatar": None, "followers": 26, "following": 29,
            "prs": 12, "issues": 4, "repo_count": 20, "stars": 17, "commits": 1531, "contributions": 1553, "reviews": 0, "days": days, "repos": repos}


# --------------------------------------------------------------- rendering
ICON_REPO = ("M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z")
ICON_STAR = ("M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z")
ICON_FORK = ("M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z")


def icon(path, x, y, cls="dim", scale=1):
    return f'<path d="{path}" class="{cls}" transform="translate({x} {y}) scale({scale})"/>'


def stats_card(d):
    W, H = 436, 236
    age_days = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(d["created"].replace("Z", "+00:00"))).days
    age = f"{age_days // 365} years" if age_days >= 365 else f"{max(age_days // 30, 1)} months"
    tiles = [("Contributions", d["contributions"]), ("Commits", d["commits"]), ("Pull requests", d["prs"]),
             ("Issues", d["issues"]), ("Stars earned", d["stars"]), ("Public repos", d["repo_count"])]
    b = [rect(0, 0, W, H, "card"), T(20, 36, d["name"], "ink bb", 16), T(W - 20, 36, f"@{d['login']}", "dim", 12, "end", True),
         f'<line x1="1" y1="52.5" x2="{W - 1}" y2="52.5" class="ln"/>']
    for i, (label, val) in enumerate(tiles):
        x = 20 + (i % 3) * 132
        y = 98 + (i // 3) * 66
        b.append(f'<g class="rise" style="animation-delay:{i * 0.07:.2f}s">' + T(x, y, fmt(val), "ink bb", 26) + T(x, y + 20, label, "dim", 12) + "</g>")
    b.append(f'<line x1="1" y1="202.5" x2="{W - 1}" y2="202.5" class="ln"/>')
    b.append(T(20, 224, f"{fmt(d['followers'])} followers  ·  {fmt(d['following'])} following  ·  on GitHub for {age}", "dim", 12))
    return svg(W, H, "".join(b), "GitHub stats", f"{d['contributions']} contributions, {d['commits']} commits, {d['stars']} stars, {d['repo_count']} public repositories")


def languages_card(d):
    W, H = 436, 236
    tot = {}
    for r in d["repos"]:
        if r.get("isArchived"):
            continue
        for e in r["languages"]["edges"]:
            n = e["node"]
            t = tot.setdefault(n["name"], [0, n["color"] or "#8b949e"])
            t[0] += e["size"]
    items = sorted(tot.items(), key=lambda kv: -kv[1][0])
    total = sum(v[0] for _, v in items) or 1
    top = items[:7]
    rest = total - sum(v[0] for _, v in top)
    segs = [(n, v[1], v[0] / total) for n, v in top] + ([("Other", "#8b949e", rest / total)] if rest > 0.0005 else [])
    bx, bw, by, bh = 20, W - 40, 62, 10
    b = [rect(0, 0, W, H, "card"), T(20, 36, "Top languages", "ink bb", 16), T(W - 20, 36, f"{len(items)} in total", "dim", 12, "end")]
    bars, x = [], bx
    for i, (n, col, frac) in enumerate(segs):
        w = frac * bw
        bars.append(f'<rect class="fade" style="animation-delay:{i * 0.08:.2f}s" x="{x:.2f}" y="{by}" width="{max(w - 2, 1):.2f}" height="{bh}" rx="2" fill="{col}"/>')
        x += w
    b.append("".join(bars))
    for i, (n, col, frac) in enumerate(segs):
        cx = 20 + (i // 4) * 212
        y = 106 + (i % 4) * 28
        b.append(f'<g class="fade" style="animation-delay:{0.3 + i * 0.07:.2f}s"><circle cx="{cx + 5}" cy="{y - 4}" r="5" fill="{col}"/>'
                 + T(cx + 18, y, n, "ink b", 13) + T(cx + 184, y, f"{frac * 100:.1f}%", "dim", 12, "end", True) + "</g>")
    b.append(f'<line x1="1" y1="202.5" x2="{W - 1}" y2="202.5" class="ln"/>')
    b.append(T(20, 224, "By code size across public repositories", "dim", 12))
    return svg(W, H, "".join(b), "Top languages", ", ".join(f"{n} {f * 100:.0f}%" for n, _, f in segs))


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
    # the current streak counts back from today, or from yesterday if today has nothing yet
    d = today
    if days.get(d.isoformat(), 0) == 0:
        d -= dt.timedelta(days=1)
    while days.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    return cur, longest, best_end


def streak_card(d):
    W, H, WEEKS = 880, 236, 40
    cur, longest, best_end = streaks(d["days"])
    today = dt.date.today()
    last_sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    first = last_sunday - dt.timedelta(weeks=WEEKS - 1)
    counts = sorted(c for k, c in d["days"].items() if c > 0 and dt.date.fromisoformat(k) >= first)

    def level(c):
        if c <= 0 or not counts:
            return 0
        q = [counts[int(len(counts) * f)] for f in (0.25, 0.5, 0.75)]
        return 1 + sum(c > t for t in q)

    b = [rect(0, 0, W, H, "card"), T(20, 36, "Contributions", "ink bb", 16),
         T(W - 20, 36, f"last {WEEKS} weeks", "dim", 12, "end")]
    ending = best_end.strftime("%d %b %Y") if best_end else "none yet"
    rows = [(fmt(d["contributions"]), "", "Contributions since joining"),
            (str(cur), " days" if cur != 1 else " day", "Current streak"),
            (str(longest), " days" if longest != 1 else " day", f"Longest streak, ended {ending}")]
    for i, (val, unit, label) in enumerate(rows):
        y = 88 + i * 56
        num = (f'<text x="20" y="{y}" class="sans ink bb" font-size="26">{esc(val)}'
               f'<tspan class="dim" font-size="14" font-weight="400">{esc(unit)}</tspan></text>')
        b.append(f'<g class="rise" style="animation-delay:{i * 0.1:.1f}s">{num}' + T(20, y + 19, label, "dim", 12) + "</g>")
    x0, pitch, cell = 240, 16, 13
    y0 = 72
    for w in range(WEEKS):
        col = []
        for r in range(7):
            day = first + dt.timedelta(weeks=w, days=r)
            if day > today:
                continue
            lv = level(d["days"].get(day.isoformat(), 0))
            col.append(f'<rect x="{x0 + w * pitch}" y="{y0 + r * pitch}" width="{cell}" height="{cell}" rx="2" class="c{lv}"/>')
        b.append(f'<g class="fade" style="animation-delay:{w * 0.025:.3f}s">{"".join(col)}</g>')
    right = x0 + WEEKS * pitch - 3
    ly = y0 + 7 * pitch + 18
    cells_end = right - 34
    b.append(T(right, ly + 10, "More", "dim", 11, "end"))
    for k in range(5):
        b.append(f'<rect x="{cells_end - (5 - k) * pitch + 3}" y="{ly}" width="{cell}" height="{cell}" rx="2" class="c{k}"/>')
    b.append(T(cells_end - 5 * pitch - 3, ly + 10, "Less", "dim", 11, "end"))
    return svg(W, H, "".join(b), "Contributions", f"{d['contributions']} contributions, current streak {cur} days, longest {longest} days")


def repo_card(r, group):
    W, H = 436, 150
    name = r["name"]
    desc = r.get("description") or FALLBACK.get(name, "")
    b = [rect(0, 0, W, H, "card"), icon(ICON_REPO, 20, 20, "dim"),
         T(44, 33, name if len(name) <= 42 else name[:41] + "...", "acc bb", 14 if len(name) <= 34 else 13)]
    for i, ln in enumerate(wrap(desc, 58, 3)):
        b.append(T(20, 62 + i * 18, ln, "dim", 12.5))
    y = 132
    x = 20
    pl = r.get("primaryLanguage") or {}
    if pl:
        b.append(f'<circle cx="{x + 5}" cy="{y - 4}" r="5" fill="{pl.get("color") or "#8b949e"}"/>' + T(x + 16, y, pl["name"], "dim", 12))
        x += 16 + len(pl["name"]) * 6.6 + 18
    b.append(icon(ICON_STAR, x, y - 12, "dim", 0.875) + T(x + 20, y, r["stargazerCount"], "dim", 12))
    x += 20 + len(str(r["stargazerCount"])) * 7 + 16
    b.append(icon(ICON_FORK, x, y - 12, "dim", 0.875) + T(x + 20, y, r["forkCount"], "dim", 12))
    b.append(T(W - 20, y, ago(r["pushedAt"]).capitalize(), "dim", 11.5, "end"))
    return svg(W, H, "".join(b), name, desc)


def fetch_bytes(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "profile-cards"}), timeout=30) as r:
            return r.read(), r.headers.get("Content-Type", "image/png")
    except Exception as e:
        print("avatar not fetched:", e)
        return None, None


def avatar(d):
    S, c, rad = 200, 100, 92
    data, mime = fetch_bytes(d["avatar"]) if d.get("avatar") else (None, None)
    defs = f'<defs><clipPath id="cp"><circle cx="{c}" cy="{c}" r="{rad}"/></clipPath></defs>'
    if data:
        pic = (f'<image href="data:{mime};base64,{base64.b64encode(data).decode()}" x="{c - rad}" y="{c - rad}" width="{rad * 2}" height="{rad * 2}" '
               f'preserveAspectRatio="xMidYMid slice" clip-path="url(#cp)"/>')
    else:
        pic = f'<circle cx="{c}" cy="{c}" r="{rad}" class="panel"/>' + T(c, c + 16, "BG", "ink bb", 48, "middle")
    ring = f'<circle cx="{c}" cy="{c}" r="{rad + 0.5}" class="ln" stroke-width="1.5"/>'
    return svg(S, S, defs + pic + ring, "Profile picture")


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
