"""Makes every picture of the profile page. Run: python tools/build.py  (needs fonttools and brotli)"""
from letters import Page, Wall

C2 = 434            # the second column. Everything on the page starts at 0 or here
SERVICES = [
    ("Websites", ["Fast, hand-built, and easy", "to find and to use."]),
    ("Web apps", ["Logins, payments and data.", "They keep working offline."]),
    ("Desktop tools", ["Windows apps and services", "that quietly keep running."]),
    ("Bots", ["Discord bots for whole", "communities."]),
]
HOW = [
    ("The whole product", ["Interface, server, database, tests and", "launch come from one person, so nothing", "gets lost between teams."]),
    ("Tests that press buttons", ["Automated tests use a product the way", "a person does, and catch what breaks", "before you see it."]),
    ("Honest about limits", ["I tell you what a thing can’t do as", "plainly as what it can."]),
]
WITH = [
    ("Web apps", ["React, TypeScript, Next.js, Vite"]),
    ("Servers and data", ["Postgres, TimescaleDB, Redis, Fastify,", "Cloudflare Workers"]),
    ("Websites", ["Hand-written CSS, Astro, WebGL"]),
    ("Desktop and mobile", ["Electron, native Windows code,", "Capacitor, Kotlin"]),
    ("Bots", ["Python, discord.py"]),
    ("Tests", ["Vitest, Playwright, pgTAP"]),
]
LINKS = [
    ("site", "tomgeva.me", "My own site"),
    ("mail", "contact@tomgeva.me", "Write to me"),
    ("mnetworks", "m-networks.net", "Websites for businesses"),
    ("itsmoreno", "itsmoreno.dev", "Bots for communities"),
]


def rows(p, y, items, big):
    for h, t in items:
        if big:
            p.t(0, y, 23, 700, h)
            p.t(C2, y, 19, 450, t, p.soft)
            y += max(1, len(t)) * 27.55 + 27
        else:
            p.t(24, y, 20, 700, h)
            p.t(24, y + 29, 16.5, 450, t, p.soft)
            y += 29 + len(t) * 24 + 24
    return y


for th in ("dark", "light", "phone"):
    big = th != "phone"
    W, x, n = (846, 0, "-" + th) if big else (360, 24, "-phone")
    iw = W - 2 * x

    p = Page(th, W)
    p.body += (Wall(["TOM", "GEVA"], iw, 440, 10, 285, 15, 78, 2.4, 1.7) if big else Wall(["TOM", "GEVA"], iw, 236, 6, 150, 7, 36, 2.4, 1.7, 4)).svg(x, 0 if big else 24, p.ink, p.ink)
    if big:
        p.t(0, 508, 34, 750, ["Full-stack", "developer"], lead=1.18)
        p.t(C2, 503, 21, 450, ["I build websites, web apps, desktop", "tools and bots. I do every part myself,", "from the first screen to the database."], p.soft)
        p.save("name" + n, 590, "Tom Geva")
    else:
        p.t(24, 306, 25, 750, "Full-stack developer")
        p.t(24, 340, 16.5, 450, ["I build websites, web apps, desktop", "tools and bots. I do every part myself,", "from the first screen to the database."], p.soft)
        p.save("name" + n, 412, "Tom Geva")

    p = Page(th, W)
    names = [s[0].upper() for s in SERVICES]
    wall = Wall(names, iw, 460, 10, 196, 12, 50, 2.3, 1.5) if big else Wall(names, iw, 262, 6, 112, 5.5, 22, 2.3, 1.5, 3.5)
    p.body += wall.svg(x, 0 if big else 24, p.ink, p.hot)
    for i, (h, t) in enumerate(SERVICES):
        cx, cy = ((0, C2)[i % 2], 530 + (i // 2) * 128) if big else (24, 332 + i * 104)
        mark = p.hot if i == 0 else p.ink
        p.t(cx, cy, 26 if big else 20, 700, h, mark, extra=wall.on(i, p.ink, p.hot))
        p.t(cx, cy + (34 if big else 28), 19 if big else 16.5, 450, t, p.soft)
    p.save("services" + n, 760 if big else 728, "Websites, web apps, desktop tools and bots")

    for name, title, items in (("how", "How I work", HOW), ("with", "What I work with", WITH)):
        p = Page(th, W)
        p.t(x, 46 if big else 56, 44 if big else 30, 800, title)
        y = rows(p, 112 if big else 100, items, big)
        p.save(name + n, round(y + (14 if big else -18)), title)

    p = Page(th, W)
    p.body += (Wall(["SAY", "HELLO"], iw, 400, 10, 262, 15, 70, 2.4, 1.7) if big else Wall(["SAY", "HELLO"], iw, 220, 6, 140, 7, 32, 2.4, 1.7, 4)).svg(x, 0 if big else 24, p.hot, p.hot)
    if big:
        p.t(0, 466, 26, 700, "Tell me what you need.")
        p.t(C2, 464, 21, 450, ["Email is best. On Discord I’m mor_eno."], p.soft)
        p.save("hello" + n, 500, "Say hello")
    else:
        p.t(24, 288, 21, 700, "Tell me what you need.")
        p.t(24, 320, 16.5, 450, ["Email is best. On Discord I’m mor_eno."], p.soft)
        p.save("hello" + n, 346, "Say hello")

    for i, (k, a, b) in enumerate(LINKS):
        w = (W - C2 if i % 2 else C2) if big else 360
        cx = 0 if big else 24
        p = Page(th, w)
        p.t(cx, 40, 27 if big else 24, 750, a, p.hot)
        p.t(cx, 70, 19 if big else 16.5, 450, b, p.soft)
        p.save("link-" + k + n, 100 if big else 96, a)


# The page itself. GitHub drops the width rule of a dark or light picture when a visitor has picked a theme by hand,
# so the phone picture has its own background, comes first, and is also the fallback.
def pic(name, alt, w=846):
    return (f'<picture><source media="(max-width: 1011px)" srcset="art/{name}-phone.svg"><source media="(prefers-color-scheme: dark)" srcset="art/{name}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="art/{name}-light.svg"><img src="art/{name}-phone.svg" width="{w}" alt="{alt}"></picture>')


def say(items):
    return " ".join(f"{h}: {' '.join(t)}" + ("" if t[-1].endswith(".") else ".") for h, t in items)


URL = {"site": "https://tomgeva.me", "mail": "mailto:contact@tomgeva.me", "mnetworks": "https://m-networks.net", "itsmoreno": "https://itsmoreno.dev"}
md = [
    f'<a href="https://tomgeva.me">{pic("name", "Tom Geva, full-stack developer. I build websites, web apps, desktop tools and bots. I do every part myself, from the first screen to the database.")}</a>',
    pic("services", say(SERVICES)),
    pic("how", "How I work. " + say(HOW)),
    pic("with", "What I work with. " + say(WITH)),
    f'<a href="mailto:contact@tomgeva.me">{pic("hello", "Say hello. Tell me what you need. Email is best: contact@tomgeva.me. On Discord I’m mor_eno.")}</a>',
    "".join(f'<a href="{URL[k]}">{pic("link-" + k, f"{a}: {b}", 412 if i % 2 else C2)}</a>' for i, (k, a, b) in enumerate(LINKS)),
]
import os
from letters import ROOT
gap = "\n\n<br>\n\n"
open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8", newline="\n").write(gap.join(md[:-1]) + "\n\n" + md[-1] + "\n")
