"""A small set of original line icons on a 24 by 24 grid, drawn for this profile. Standard library only.

They are generic pictograms (wallet, phone, cloud and so on), not any company's logo. icon() returns a group to place at x, y.
"""

ICONS = {
    "wallet": "M4 7h13a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1z M3 8V6a2 2 0 0 1 2-2h11 M15.5 13.5h3",
    "phone": "M8 2h8a1.5 1.5 0 0 1 1.5 1.5v17A1.5 1.5 0 0 1 16 22H8a1.5 1.5 0 0 1-1.5-1.5v-17A1.5 1.5 0 0 1 8 2z M10.5 18.5h3",
    "card": "M4 5h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z M2 10h20 M6 15h4",
    "coin": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M9.5 9.5h4a1.5 1.5 0 0 1 0 3h-3a1.5 1.5 0 0 0 0 3h4 M12 7.5v2 M12 15.5v2",
    "shield": "M12 3l8 3v6c0 4.5-3.2 8-8 9-4.8-1-8-4.5-8-9V6z M9 12l2 2 4-4",
    "key": "M8 11a4 4 0 1 0 0 8 4 4 0 0 0 0-8z M10.8 12.2L20 3 M16 7l3 3 M14 9l2 2",
    "cloud": "M7 18h10.5a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.6 9.3 4.5 4.5 0 0 0 7 18z",
    "database": "M12 3c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3z M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6 M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3",
    "layers": "M4 4h16a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z M4 10h16a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-2a1 1 0 0 1 1-1z M4 16h16a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-2a1 1 0 0 1 1-1z",
    "box": "M12 2l9 5v10l-9 5-9-5V7z M3 7l9 5 9-5 M12 12v10",
    "bot": "M7 8h10a3 3 0 0 1 3 3v6a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3v-6a3 3 0 0 1 3-3z M12 8V5 M12 3.2a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4z M9 13v1 M15 13v1 M9.5 17h5",
    "code": "M8 7l-5 5 5 5 M16 7l5 5-5 5 M14 4l-4 16",
    "globe": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M3 12h18 M12 3c3 3 3 15 0 18 M12 3c-3 3-3 15 0 18",
    "server": "M5 4h14a2 2 0 0 1 2 2v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z M5 14h14a2 2 0 0 1 2 2v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a2 2 0 0 1 2-2z M7 7h.5 M7 17h.5",
    "pulse": "M3 12h4l3-7 4 14 3-7h4",
    "home": "M4 21V9l8-6 8 6v12 M9.5 21v-6h5v6",
    "trash": "M4 7h16 M9 7V4h6v3 M6 7l1 13h10l1-13 M10 11v6 M14 11v6",
    "headset": "M4 15v-3a8 8 0 0 1 16 0v3 M3.5 14h2.5a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1H5a1.5 1.5 0 0 1-1.5-1.5z M20.5 14H18a1 1 0 0 0-1 1v3a1 1 0 0 0 1 1h1a1.5 1.5 0 0 0 1.5-1.5z M19 19c0 1.5-2 2.5-5 2.5",
    "award": "M12 3a6 6 0 1 0 0 12 6 6 0 0 0 0-12z M8.5 14L7 22l5-3 5 3-1.5-8",
    "calendar": "M5 5h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z M3 10h18 M8 3v4 M16 3v4",
    "mail": "M4 5h16a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1z M3 7l9 6 9-6",
    "pin": "M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z M12 7.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z",
    "route": "M6 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4z M18 9a2 2 0 1 0 0-4 2 2 0 0 0 0 4z M8 17h6a3 3 0 0 0 0-6h-4a3 3 0 0 1 0-6h6",
    "chat": "M5 4h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-8l-5 4v-4H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z",
    "bolt": "M13 2L4 14h7l-1 8 9-12h-7z",
}


def icon(name, x, y, size=18, cls="ic", extra=""):
    """A stroke icon. Colour comes from the .ic rule in the picture's stylesheet (stroke, round caps)."""
    s = size / 24
    return f'<g transform="translate({float(x):g} {float(y):g}) scale({s:.4f})" class="{cls}" {extra}><path d="{ICONS[name]}"/></g>'


IC_CSS = ".ic{fill:none;stroke:var(--accent);stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}.icd{fill:none;stroke:var(--dim);stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}"
