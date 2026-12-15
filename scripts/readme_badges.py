"""Prints the badge rows used in README.md, so the list is edited here and pasted once. Standard library only.

Badges are served by shields.io, which draws each brand's own logo from the Simple Icons set. A badge with no logo name is text only
(Simple Icons has no entry for it). These are the only third party images in the README.
"""
from urllib.parse import quote

GREY = "30363d"
GROUPS = [
    ("Languages and apps", [("Java", "ED8B00", "openjdk", "white"), ("Dart", "0175C2", "dart", "white"), ("Flutter", "02569B", "flutter", "white"),
                            ("TypeScript", "3178C6", "typescript", "white"),
                   ("JavaScript", "F7DF1E", "javascript", "black"), ("Python", "3776AB", "python", "white")]),
    ("Backend and APIs", [("Spring Boot", "6DB33F", "springboot", "white"), ("Spring Security", "6DB33F", "springsecurity", "white"),
                          ("Node.js", "339933", "nodedotjs", "white"), ("GraphQL", "E10098", "graphql", "white"),
                          ("JWT", "000000", "jsonwebtokens", "white"), ("Postman", "FF6C37", "postman", "white")]),
    ("Data and messaging", [("MongoDB", "47A248", "mongodb", "white"), ("Redis", "DC382D", "redis", "white"),
                            ("RabbitMQ", "FF6600", "rabbitmq", "white"), ("Oracle Database", GREY, None, None)]),
    ("Payments and telecom", [("M-Pesa Daraja", GREY, None, None), ("Stripe", "635BFF", "stripe", "white"), ("PayPal", "003087", "paypal", "white"),
                              ("Flutterwave", GREY, None, None), ("NOWPayments", GREY, None, None)]),
    ("Cloud and tooling", [("Oracle Cloud", GREY, None, None), ("Google Cloud", "4285F4", "googlecloud", "white"), ("Docker", "2496ED", "docker", "white"),
                           ("GitHub Actions", "2088FF", "githubactions", "white"), ("Git", "F05032", "git", "white"),
                           ("Linux", "FCC624", "linux", "black")]),
    ("AI", [("Claude", "D97757", "claude", "white"), ("OpenAI", GREY, None, None), ("DeepSeek", "4D6BFE", "deepseek", "white"), ("Grok", GREY, None, None)]),
]


def badge(label, color, logo, logo_color, style="for-the-badge"):
    text = quote(label.replace("-", "--").replace(" ", "_"), safe="_-")
    url = f"https://img.shields.io/badge/{text}-{color}?style={style}"
    if logo:
        url += f"&amp;logo={logo}&amp;logoColor={logo_color}"
    return f'<img src="{url}" alt="{label}" height="28"/>'


def rows(groups=GROUPS):
    out = []
    for title, items in groups:
        out.append(f"<b>{title}</b><br/>\n" + "\n".join(badge(*i) for i in items))
    return "\n\n".join(f"<p>{o}</p>" for o in out)


CONTACT = [("Email", "EA4335", "gmail", "white", "mailto:grahambill011@gmail.com"),
           ("GitHub", "181717", "github", "white", "https://github.com/peacemakerbill"),
           ("PayPal", "003087", "paypal", "white", "https://www.paypal.com/donate/?business=grahambill011@gmail.com&currency_code=USD")]


def contact():
    return "\n".join(f'<a href="{h.replace("&", "&amp;")}">{badge(l, c, g, lc)}</a>' for l, c, g, lc, h in CONTACT)


if __name__ == "__main__":
    print(rows())
    print()
    print(contact())
