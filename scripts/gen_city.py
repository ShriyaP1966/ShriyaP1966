#!/usr/bin/env python3
"""Builds assets/city.svg: an animated isometric-style skyline of the last year of public contributions.

One building per day, one column per week (Sunday at the back, Saturday at the front).
Taller = more contributions. Buildings grow in on load; windows twinkle, the tallest tower has a
beacon, a light sweeps across the city and a shooting star passes now and then.

Usage:
  python3 scripts/gen_city.py --login ShriyaP1966 --out assets/city.svg     (needs GITHUB_TOKEN)
  python3 scripts/gen_city.py --placeholder --out assets/city.svg           (flat grid, no data)
  add  --fill blueprint|sparks|park|roads|water|districts|festive|sakura|circuit|colony|rain|none  to decorate days with no contributions
Standard library only.
"""
import argparse, datetime, json, os, random, urllib.request

QUERY = ("query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{"
         "totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}")
CY, VI, PK, MT = "#22d3ee", "#a78bfa", "#f472b6", "#34d399"
TEXT, MUTED, BORDER = "#e6edf7", "#8b98b5", "#243049"
PALETTE = ["#0e7490", "#06b6d4", CY, VI, PK]  # overwritten by use_theme()


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-city"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GraphQL error: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["weekday"], d["contributionCount"], d["date"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    return cal["totalContributions"], weeks


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(h, f):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in _rgb(h))


def tint(h, t):
    return "#%02x%02x%02x" % tuple(int(c + (255 - c) * t) for c in _rgb(h))


def streaks(counts):
    best = cur = 0
    for c in counts:
        cur = cur + 1 if c > 0 else 0
        best = max(best, cur)
    now = 0
    for c in reversed(counts):
        if c > 0:
            now += 1
        elif now or c == 0:
            break
    return best, now



# --------------------------------------------------------------------------------------------
# Themes: colours + sky for the whole city. "midnight" is the original look.
# --------------------------------------------------------------------------------------------
THEMES = {
    "midnight": dict(bg=[("0", "#080c18"), ("1", "#14123a")], bgdir=(0, 0, 1, 1), glow="#7c3aed", sky="stars", fill="blueprint",
                     CY="#22d3ee", VI="#a78bfa", PK="#f472b6", MT="#34d399", TEXT="#e6edf7", MUTED="#8b98b5", BORDER="#243049",
                     PALETTE=["#0e7490", "#06b6d4", "#22d3ee", "#a78bfa", "#f472b6"], plate=("#18223b", "#101830"),
                     platform=("#0a1022", "#243049"), faces=(.92, .45), win=None, plates={}),
    "lagoon": dict(bg=[("0", "#aee3f5"), ("0.6", "#e4f6f1"), ("1", "#fff3d6")], bgdir=(0, 0, 0, 1), glow="#fde68a", sky="day", fill="beach", cycle=True,
                   night=dict(TEXT="#eaf6ff", MUTED="#a9cdd8", BORDER="#2f5f8f"),
                   CY="#14b8a6", VI="#38bdf8", PK="#fb7185", MT="#22c55e", TEXT="#12343b", MUTED="#3f6f78", BORDER="#9fd0d3",
                   PALETTE=["#8fdcd2", "#4fd1c5", "#14b8a6", "#fb923c", "#f43f5e"], plate=("#d3ece8", "#b3d6d1"),
                   platform=("#bfe8e6", "#6fbfc4"), faces=(.98, .74), side=.62, win="#fff6cf",
                   plates={"beach": ("#f4e2b8", "#dcc592"), "water": ("#8fd8f5", "#5bbce4"), "park": ("#c4f1cf", "#93dca8")}),
    "sunset": dict(bg=[("0", "#1b1446"), ("0.45", "#6b2d8f"), ("0.78", "#e8557a"), ("1", "#ffa66b")], bgdir=(0, 0, 0, 1), glow="#ff9f68", sky="dusk", fill="water",
                   CY="#5eead4", VI="#c4b5fd", PK="#fb7185", MT="#fcd34d", TEXT="#fff1e6", MUTED="#f7c9b5", BORDER="#ff9f68",
                   PALETTE=["#4a3a85", "#6a47a8", "#8b55d6", "#d946a8", "#fb7185"], plate=("#3a2a66", "#271b4d"),
                   platform=("#1b1440", "#ff9f68"), faces=(.95, .5), win="#ffe3a3",
                   plates={"water": ("#2f4c9a", "#1f3374"), "beach": ("#e9c79a", "#c29f73"), "park": ("#2c5a55", "#1c3f3b")}),
    "neon": dict(bg=[("0", "#04060d"), ("1", "#0d0724")], bgdir=(0, 0, 1, 1), glow="#ff2bd6", sky="neon", fill="circuit",
                 CY="#00e5ff", VI="#a855f7", PK="#ff2bd6", MT="#b6ff3b", TEXT="#e8f7ff", MUTED="#7d93b2", BORDER="#1b2a4a",
                 PALETTE=["#0a4f66", "#0891b2", "#00e5ff", "#a855f7", "#ff2bd6"], plate=("#0c1428", "#070d1c"),
                 platform=("#050914", "#00e5ff"), faces=(.95, .4), win=None,
                 plates={"circuit": ("#0a1a26", "#06121b"), "blueprint": ("#0c1530", "#080f24")}),
    "holo": dict(bg=[("0", "#eef3fb"), ("1", "#f6efff")], bgdir=(0, 0, 1, 1), glow="#c7b8ff", sky="holo", fill="blueprint",
                 CY="#22b8e8", VI="#8b7bff", PK="#f06be0", MT="#2dd4a7", TEXT="#14213d", MUTED="#5b6b8c", BORDER="#c9d4ee",
                 PALETTE=["#bfe3ff", "#8fd0ff", "#8fa2ff", "#c08bff", "#f08bf0"], plate=("#e3e9f6", "#cbd5ea"),
                 platform=("#ffffff", "#b9c6e6"), faces=(1.0, .82), side=.8, win="#ffffff", plates={"blueprint": ("#e9eefb", "#d3dcf0")}),
}
T = THEMES["midnight"]


def use_theme(name):
    """Point the module-level colour constants at the chosen theme."""
    global T, CY, VI, PK, MT, TEXT, MUTED, BORDER, PALETTE
    T = THEMES[name]
    CY, VI, PK, MT, TEXT, MUTED, BORDER, PALETTE = (T[k] for k in ("CY", "VI", "PK", "MT", "TEXT", "MUTED", "BORDER", "PALETTE"))


def sky(kind, rnd, W, cyc=False):
    o = []
    if kind == "stars":
        for _ in range(38):
            o.append(f'<circle class="st" cx="{rnd.randint(14, W - 14)}" cy="{rnd.randint(10, 210)}" r="{rnd.choice([.8, 1, 1.3])}" fill="#fff" opacity=".7" style="animation-delay:{rnd.uniform(0, 3.5):.1f}s"/>')
        o.append('<g class="shoot"><line x1="40" y1="30" x2="0" y2="14" stroke="url(#sg)" stroke-width="1.6" stroke-linecap="round"/></g>')
    elif kind in ("day", "dusk"):
        if kind == "day" and not cyc:
            o.append('<circle cx="760" cy="96" r="120" fill="url(#sun)" opacity=".9"/><circle cx="760" cy="96" r="34" fill="#fff4b8"/>')
            o.append('<g class="spin" style="transform-origin:760px 96px">' + "".join(
                f'<line x1="760" y1="{96 - 46}" x2="760" y2="{96 - 62}" stroke="#ffe08a" stroke-width="3" stroke-linecap="round" transform="rotate({a} 760 96)"/>' for a in range(0, 360, 30)) + '</g>')
        else:
            o.append('<circle class="glow" cx="520" cy="338" r="170" fill="url(#sun)"/><circle cx="520" cy="338" r="62" fill="#ffd59a"/>')
            for _ in range(26):
                o.append(f'<circle class="st" cx="{rnd.randint(14, W - 14)}" cy="{rnd.randint(8, 150)}" r="{rnd.choice([.7, 1, 1.2])}" fill="#fff" opacity=".6" style="animation-delay:{rnd.uniform(0, 3.5):.1f}s"/>')
        for i in range(5):
            cx, cy, sc = rnd.randint(0, W), rnd.randint(30, 150), rnd.uniform(.7, 1.3)
            cc = "#ffffff" if kind == "day" else "#ffc2b0"
            o.append(f'<g class="cl" style="animation-duration:{rnd.uniform(70, 120):.0f}s;animation-delay:-{rnd.uniform(0, 100):.0f}s"><g transform="translate({cx - 400} {cy}) scale({sc:.2f})" opacity="{.85 if kind == "day" else .35}">'
                     f'<ellipse cx="0" cy="0" rx="34" ry="9" fill="{cc}"/><ellipse cx="-14" cy="-7" rx="16" ry="10" fill="{cc}"/><ellipse cx="10" cy="-9" rx="20" ry="12" fill="{cc}"/></g></g>')
        for i in range(3):
            bc = "#2b4a52" if kind == "day" else "#2a1a4a"
            o.append(f'<g class="bird" style="animation-duration:{rnd.uniform(18, 28):.0f}s;animation-delay:-{rnd.uniform(0, 24):.0f}s"><path d="M0,{60 + i * 22} q4,-5 8,0 q4,-5 8,0" fill="none" stroke="{bc}" stroke-width="1.3" stroke-linecap="round"/></g>')
    elif kind == "neon":
        for _ in range(34):
            o.append(f'<circle class="st" cx="{rnd.randint(14, W - 14)}" cy="{rnd.randint(10, 200)}" r="{rnd.choice([.7, 1, 1.2])}" fill="#bfefff" opacity=".7" style="animation-delay:{rnd.uniform(0, 3.5):.1f}s"/>')
        o.append('<g opacity=".9"><circle cx="700" cy="170" r="56" fill="url(#ns)"/>' + "".join(
            f'<rect x="630" y="{176 + i * 8}" width="140" height="{1.2 + i * .6:.1f}" fill="#050914"/>' for i in range(5)) + '</g>')
        o.append('<g class="shoot"><line x1="40" y1="30" x2="0" y2="14" stroke="url(#sg)" stroke-width="1.6" stroke-linecap="round"/></g>')
    elif kind == "holo":
        for cx, cy, r, c, d in [(160, 330, 150, "#8fd0ff", 0), (640, 120, 130, "#d4b8ff", 2), (900, 300, 160, "#ffb8f0", 4)]:
            o.append(f'<circle class="orb" cx="{cx}" cy="{cy}" r="{r}" fill="url(#ob{[0, 1, 2][[160, 640, 900].index(cx)]})" style="animation-delay:-{d}s"/>')
        for _ in range(40):
            o.append(f'<circle class="st" cx="{rnd.randint(14, W - 14)}" cy="{rnd.randint(10, 230)}" r="1.1" fill="#8b7bff" opacity=".5" style="animation-delay:{rnd.uniform(0, 3.5):.1f}s"/>')
        o.append('<g fill="none" stroke="#8b7bff" stroke-opacity=".28" stroke-width="1"><circle class="spin" cx="780" cy="170" r="98" stroke-dasharray="4 8" style="transform-origin:780px 170px"/><circle class="spin2" cx="780" cy="170" r="130" stroke-dasharray="1 9" style="transform-origin:780px 170px"/></g>')
    return "".join(o)


# --------------------------------------------------------------------------------------------
# Day -> night loop (lagoon). One cycle = CYC_D seconds: sun sets behind the skyline, stars and a moon come
# out, buildings darken a little, text switches to a light colour, then dawn.  Same clock as gen_theme.py.
# --------------------------------------------------------------------------------------------
CYC_D = 40


def cycle_css(sun_dx=40, sun_dy=250, tint=.34):
    D = CYC_D
    kf = lambda n, body: f"@keyframes {n}{{{body}}}"
    o = [kf("duskO", "0%,26%{opacity:0}40%,46%{opacity:1}58%{opacity:0}84%{opacity:0}92%{opacity:.85}100%{opacity:0}"),
         kf("nightO", "0%,38%{opacity:0}56%,82%{opacity:1}96%,100%{opacity:0}"),
         kf("starsC", "0%,46%{opacity:0}58%,84%{opacity:1}94%,100%{opacity:0}"),
         kf("moonC", "0%,46%{opacity:0;transform:translateY(26px)}60%,82%{opacity:1;transform:translateY(0)}94%,100%{opacity:0;transform:translateY(26px)}"),
         kf("sunC", f"0%,28%{{transform:translate(0,0);opacity:1}}44%{{transform:translate({sun_dx}px,{sun_dy}px);opacity:1}}48%{{transform:translate({sun_dx}px,{sun_dy}px);opacity:0}}"
                    f"86%{{transform:translate({sun_dx}px,{sun_dy}px);opacity:0}}90%{{transform:translate({sun_dx * .8:.0f}px,{sun_dy * .85:.0f}px);opacity:1}}100%{{transform:translate(0,0);opacity:1}}"),
         kf("tintC", f"0%,40%{{opacity:0}}58%,82%{{opacity:{tint}}}96%,100%{{opacity:0}}")]
    for c in ("duskO", "nightO", "starsC", "moonC", "sunC", "tintC"):
        o.append(f".{c}{{opacity:0;animation:{c} {D}s ease-in-out infinite}}")
    o.append(".sunC{opacity:1}")
    return "".join(o)


def cycle_text_css(T):
    """Text/border colours that change with the sky (matched by attribute so no per-element classes are needed)."""
    N = T["night"]; css = []
    pairs = [(T["TEXT"], N["TEXT"], "fill"), (T["MUTED"], N["MUTED"], "fill"), (T["BORDER"], N["BORDER"], "stroke"), (T["TEXT"], N["TEXT"], "stroke")]
    for i, (d, n, prop) in enumerate(pairs):
        css.append(f"@keyframes t{i}{{0%,30%{{{prop}:{d}}}40%,90%{{{prop}:{n}}}99%,100%{{{prop}:{d}}}}}[{prop}=\"{d}\"]{{animation:t{i} {CYC_D}s ease-in-out infinite}}")
    return "".join(css)


def cycle_sky(rnd, W, SX, SY):
    """overlays + stars + moon; drawn above the day sky and below the buildings"""
    st = "".join(f'<circle class="st" cx="{rnd.randint(14, W - 14)}" cy="{rnd.randint(10, 230)}" r="{rnd.choice([.8, 1, 1.3])}" fill="#fff" style="animation-delay:{rnd.uniform(0, 3.5):.1f}s"/>' for _ in range(46))
    moon = (f'<g class="moonC"><circle cx="{SX}" cy="{SY}" r="110" fill="url(#mglow)"/><circle cx="{SX}" cy="{SY}" r="32" fill="#f7f3dc"/>'
            f'<circle cx="{SX - 9}" cy="{SY - 8}" r="7" fill="#e6dfb8" opacity=".8"/><circle cx="{SX + 11}" cy="{SY + 9}" r="9" fill="#e6dfb8" opacity=".7"/><circle cx="{SX + 6}" cy="{SY - 15}" r="4" fill="#e6dfb8" opacity=".8"/></g>')
    sun = (f'<g class="sunC"><circle cx="{SX}" cy="{SY}" r="120" fill="url(#sun)" opacity=".9"/><circle cx="{SX}" cy="{SY}" r="34" fill="#fff4b8"/>'
           f'<g class="spin" style="transform-origin:{SX}px {SY}px">' + "".join(
               f'<line x1="{SX}" y1="{SY - 46}" x2="{SX}" y2="{SY - 62}" stroke="#ffe08a" stroke-width="3" stroke-linecap="round" transform="rotate({a} {SX} {SY})"/>' for a in range(0, 360, 30)) + '</g></g>')
    return (f'<rect class="duskO" width="{W}" height="470" fill="url(#duskG)"/>{sun}<rect class="nightO" width="{W}" height="470" fill="url(#nightG)"/>'
            f'<g class="starsC">{st}<g class="shoot"><line x1="40" y1="30" x2="0" y2="14" stroke="url(#sg)" stroke-width="1.6" stroke-linecap="round"/></g></g>{moon}')


CSS = """
text{font-family:Inter,'Segoe UI',Helvetica,Arial,sans-serif}.m{font-family:'Fira Code','JetBrains Mono',Consolas,'DejaVu Sans Mono',monospace}
.b{transform-box:fill-box;transform-origin:50% 100%;animation:up .9s cubic-bezier(.2,.9,.3,1.1) backwards}
@keyframes up{from{transform:scaleY(0);opacity:0}}
.wa,.wb,.wc,.wd{animation:tw 3s ease-in-out infinite}
.wb{animation-duration:4.3s;animation-delay:-1s}.wc{animation-duration:2.4s;animation-delay:-2s}.wd{animation-duration:5.6s;animation-delay:-.5s}
@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}
.st{animation:tw 3.5s ease-in-out infinite}
.beam{animation:sweep 9s ease-in-out infinite}
@keyframes sweep{0%{transform:translateX(0)}55%,100%{transform:translateX(1300px)}}
.shoot{animation:shoot 12s linear infinite;opacity:0}
@keyframes shoot{0%{transform:translate(0,0);opacity:0}2%{opacity:1}11%{transform:translate(300px,120px);opacity:0}100%{transform:translate(300px,120px);opacity:0}}
.ring{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out infinite}
@keyframes ring{from{transform:scale(1);opacity:.9}to{transform:scale(4.5);opacity:0}}
.bk{animation:bk 1.6s ease-in-out infinite}@keyframes bk{50%{opacity:.25}}
.late{animation:fi .7s ease backwards}@keyframes fi{from{opacity:0}}
.glow{animation:gl 4s ease-in-out infinite alternate}@keyframes gl{from{opacity:.35}to{opacity:.9}}
.edge{stroke-dasharray:70 900;animation:run 6s linear infinite}@keyframes run{to{stroke-dashoffset:-970}}
/* empty-day themes */
.sw{transform-box:fill-box;transform-origin:50% 100%;animation:sw 4s ease-in-out infinite alternate}.sw2{animation-duration:5.3s;animation-delay:-1s}.sw3{animation-duration:3.4s;animation-delay:-2s}
@keyframes sw{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}
.bob{animation:bob 3s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-1.2px)}}
.gh{stroke-dasharray:50;animation:dr 5s ease-in-out infinite alternate}.gh2{animation-duration:6.5s;animation-delay:-2s}.gh3{animation-duration:4s;animation-delay:-1s}
@keyframes dr{from{stroke-dashoffset:50;opacity:.2}to{stroke-dashoffset:0;opacity:.85}}
.sp{animation:spk 4s ease-in infinite}@keyframes spk{0%{transform:translateY(0);opacity:0}15%{opacity:.95}100%{transform:translateY(-28px) translateX(4px);opacity:0}}
.car{animation:drv 11s linear infinite}.carL{animation:drvl 13s linear infinite}.train{animation:drv 7s linear infinite}
@keyframes drv{from{transform:translateX(0)}to{transform:translateX(830px)}}@keyframes drvl{from{transform:translateX(830px)}to{transform:translateX(0)}}
/* more themes */
.fall{animation:fall 9s linear infinite}@keyframes fall{from{transform:translate(0,-10px)}to{transform:translate(26px,470px)}}
.pet{transform-box:fill-box;transform-origin:center;animation:pet 11s linear infinite}@keyframes pet{from{transform:translate(0,-10px) rotate(0)}to{transform:translate(70px,470px) rotate(540deg)}}
.rain{animation:rain 1s linear infinite}@keyframes rain{from{transform:translate(0,-12px)}to{transform:translate(-14px,470px)}}
.rp{transform-box:fill-box;transform-origin:center;animation:rp 2.6s ease-out infinite}@keyframes rp{from{transform:scale(.2);opacity:.9}to{transform:scale(1.5);opacity:0}}
.pls{stroke-dasharray:2 12;animation:pls 1.6s linear infinite}@keyframes pls{to{stroke-dashoffset:-14}}
.rv{animation:rv 6s ease-in-out infinite alternate}@keyframes rv{to{transform:translateX(7px)}}
/* theme skies */
.spin{animation:spin 60s linear infinite}.spin2{animation:spin 90s linear infinite reverse}@keyframes spin{to{transform:rotate(360deg)}}
.cl{animation:cl 90s linear infinite}@keyframes cl{from{transform:translateX(0)}to{transform:translateX(1500px)}}
.bird{animation:bd 22s linear infinite}@keyframes bd{from{transform:translate(-40px,0)}50%{transform:translate(520px,-14px)}to{transform:translate(1080px,6px)}}
.orb{animation:ob 14s ease-in-out infinite alternate}@keyframes ob{to{transform:translate(40px,-24px)}}
.pm{transform-box:fill-box;transform-origin:50% 100%;animation:pm 5s ease-in-out infinite alternate}@keyframes pm{from{transform:rotate(-2.5deg)}to{transform:rotate(2.5deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


FILLS = ("none", "park", "roads", "water", "blueprint", "sparks", "districts", "beach",
         "festive", "sakura", "circuit", "colony", "rain")
DISTRICTS = ["park", "water", "roads", "blueprint", "sparks"]


def decor(fill, x, Y, bw, bd, rnd):
    """Returns (plate_top, plate_front, extras_svg) for a day with no contributions."""
    cx, cy = x + (bw + bd) / 2, Y - 1.6 - bd / 2
    top, front, ex = T["plate"][0], T["plate"][1], ""
    if fill == "park":
        top, front = "#10261f", "#0a1a15"
        u = rnd.random()
        sway = rnd.choice(["sw", "sw sw2", "sw sw3"])
        g = rnd.choice(["#34d399", "#10b981", "#059669", "#2dd4bf"])
        if u < .32:     # pine
            ex = (f'<g class="{sway}"><rect x="{cx - .6:.1f}" y="{cy - 3:.1f}" width="1.2" height="3" fill="#6b4a2f"/>'
                  f'<polygon points="{cx:.1f},{cy - 14:.1f} {cx - 3.4:.1f},{cy - 3:.1f} {cx + 3.4:.1f},{cy - 3:.1f}" fill="{g}"/>'
                  f'<polygon points="{cx:.1f},{cy - 16:.1f} {cx - 2.4:.1f},{cy - 9:.1f} {cx + 2.4:.1f},{cy - 9:.1f}" fill="{shade(g, 1.2)}"/></g>')
        elif u < .62:   # round tree
            ex = (f'<g class="{sway}"><rect x="{cx - .6:.1f}" y="{cy - 3.5:.1f}" width="1.2" height="3.5" fill="#6b4a2f"/>'
                  f'<circle cx="{cx:.1f}" cy="{cy - 6.5:.1f}" r="3.7" fill="{g}"/><circle cx="{cx - 1:.1f}" cy="{cy - 7.6:.1f}" r="1.6" fill="{shade(g, 1.3)}"/></g>')
        elif u < .70:   # flowers
            for _ in range(3):
                ex += f'<circle cx="{cx + rnd.uniform(-3, 3):.1f}" cy="{cy + rnd.uniform(-1, 1):.1f}" r=".9" fill="{rnd.choice([PK, VI, "#fde68a"])}"/>'
        elif u < .74:   # pond
            ex = f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="4" ry="1.6" fill="#0e7490" opacity=".85"/>'
    elif fill == "roads":
        top, front = "#232e4a", "#141c30"
        ex = f'<rect x="{x + 1.2:.1f}" y="{cy - .35:.1f}" width="{bw - .4:.1f}" height=".8" fill="#ffd479" opacity=".55"/>'
        if rnd.random() < .12:
            ex += (f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy - 8:.1f}" stroke="#8b98b5" stroke-width=".8"/>'
                   f'<circle class="w{rnd.choice("abcd")}" cx="{cx:.1f}" cy="{cy - 8.5:.1f}" r="1.7" fill="#ffd479"/>')
    elif fill == "water":
        top, front = "#0b3556", "#07233b"
        for _ in range(rnd.choice([0, 1, 1, 2])):
            ex += f'<rect class="w{rnd.choice("abcd")}" x="{cx + rnd.uniform(-4, 3):.1f}" y="{cy + rnd.uniform(-1.5, 1):.1f}" width="2.2" height=".6" rx=".3" fill="#9be7ff"/>'
        if rnd.random() < .05:
            ex += (f'<g class="bob"><polygon points="{cx:.1f},{cy - 8:.1f} {cx + 3.2:.1f},{cy - 2:.1f} {cx:.1f},{cy - 2:.1f}" fill="#e6edf7"/>'
                   f'<polygon points="{cx - 3.2:.1f},{cy - 1.6:.1f} {cx + 3.5:.1f},{cy - 1.6:.1f} {cx + 2:.1f},{cy + .4:.1f} {cx - 2:.1f},{cy + .4:.1f}" fill="#f472b6"/></g>')
    elif fill == "blueprint":
        top, front = "#101a33", "#0b1226"
        if rnd.random() < .55:
            h = rnd.uniform(5, 18)
            pts = lambda a: " ".join(f"{px:.1f},{py:.1f}" for px, py in a)
            ex = (f'<g class="gh gh{rnd.choice("123")}" fill="{CY}" fill-opacity=".05" stroke="{CY}" stroke-width=".7" stroke-linejoin="round">'
                  f'<polygon points="{pts([(x, Y - 1.6), (x + bw, Y - 1.6), (x + bw, Y - 1.6 - h), (x, Y - 1.6 - h)])}"/>'
                  f'<polygon points="{pts([(x + bw, Y - 1.6), (x + bw + bd, Y - 1.6 - bd), (x + bw + bd, Y - 1.6 - bd - h), (x + bw, Y - 1.6 - h)])}"/>'
                  f'<polygon points="{pts([(x, Y - 1.6 - h), (x + bw, Y - 1.6 - h), (x + bw + bd, Y - 1.6 - bd - h), (x + bd, Y - 1.6 - bd - h)])}"/></g>')
    elif fill == "sparks":
        top, front = "#141c38", "#0d1328"
        if rnd.random() < .5:
            col = rnd.choice([CY, VI, PK, MT])
            ex = (f'<circle class="sp" cx="{cx + rnd.uniform(-3, 3):.1f}" cy="{cy:.1f}" r="{rnd.uniform(.8, 1.5):.1f}" fill="{col}" '
                  f'style="animation-delay:-{rnd.uniform(0, 4):.1f}s;animation-duration:{rnd.uniform(3, 6):.1f}s"/>')
    elif fill == "beach":
        top, front = "#f4e2b8", "#dcc592"
        u = rnd.random()
        sway = rnd.choice(["pm", "pm sw2", "pm sw3"])
        if u < .34:     # palm tree
            lean = rnd.choice([-1.4, 1.4])
            leaf = rnd.choice(["#2fa66a", "#1f8f5a", "#3cb878"])
            fronds = "".join(f'<path d="M{cx + lean:.1f},{cy - 11:.1f} q{dx:.1f},{dy:.1f} {ex_:.1f},{ey:.1f}" fill="none" stroke="{leaf}" stroke-width="1.5" stroke-linecap="round"/>'
                             for dx, dy, ex_, ey in [(-3, -3, -6, 1), (3, -3, 6, 1), (-1.5, -4.5, -3.5, -1), (1.5, -4.5, 3.5, -1), (0, -4, 0, -3)])
            ex = (f'<g class="{sway}"><path d="M{cx:.1f},{cy:.1f} q{lean * .4:.1f},-6 {lean:.1f},-11" fill="none" stroke="#8a6a45" stroke-width="1.3" stroke-linecap="round"/>{fronds}'
                  f'<circle cx="{cx + lean - .8:.1f}" cy="{cy - 10:.1f}" r=".8" fill="#6b4a2f"/></g>')
        elif u < .44:   # umbrella
            c1, c2 = rnd.choice([(PK, "#ffffff"), ("#fb923c", "#ffffff"), (CY, "#ffffff")])
            ex = (f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy - 7:.1f}" stroke="#7a5c3a" stroke-width=".8"/>'
                  f'<path d="M{cx - 4:.1f},{cy - 7:.1f} a4,3 0 0 1 8,0 Z" fill="{c1}"/><path d="M{cx - 1.3:.1f},{cy - 7:.1f} a1.3,3 0 0 1 2.6,0 Z" fill="{c2}"/>')
        elif u < .52:   # towel
            ex = f'<rect x="{cx - 2.6:.1f}" y="{cy - 1.2:.1f}" width="5.2" height="2.2" rx=".4" fill="{rnd.choice([PK, CY, "#fbbf24"])}" opacity=".9"/>'
        elif u < .60:   # shell / sparkle
            ex = f'<circle class="w{rnd.choice("abcd")}" cx="{cx + rnd.uniform(-3, 3):.1f}" cy="{cy:.1f}" r=".9" fill="#fff"/>'
    elif fill == "festive":
        top, front = "#5d7896", "#3f566f"
        u = rnd.random()
        if u < .42:
            lights = "".join(f'<circle class="w{rnd.choice("abcd")}" cx="{cx + dx:.1f}" cy="{cy - yy:.1f}" r=".85" fill="{rnd.choice(["#ff5d73", "#ffd479", CY, PK])}"/>'
                             for dx, yy in [(-1.6, 4.6), (1.5, 7.2), (-.7, 10), (.9, 3.4), (-.2, 13)])
            ex = (f'<rect x="{cx - .6:.1f}" y="{cy - 2.6:.1f}" width="1.2" height="2.6" fill="#6b4a2f"/>'
                  f'<polygon points="{cx:.1f},{cy - 8:.1f} {cx - 3.5:.1f},{cy - 2.4:.1f} {cx + 3.5:.1f},{cy - 2.4:.1f}" fill="#0f7a4a"/>'
                  f'<polygon points="{cx:.1f},{cy - 12:.1f} {cx - 2.8:.1f},{cy - 6:.1f} {cx + 2.8:.1f},{cy - 6:.1f}" fill="#12985c"/>'
                  f'<polygon points="{cx:.1f},{cy - 15:.1f} {cx - 2.1:.1f},{cy - 9.6:.1f} {cx + 2.1:.1f},{cy - 9.6:.1f}" fill="#16b36d"/>'
                  f'<circle cx="{cx:.1f}" cy="{cy - 15.6:.1f}" r="1.1" fill="#ffd479"/>{lights}')
        elif u < .54:
            gc = rnd.choice(["#ef4444", PK, CY, "#fbbf24"])
            ex = (f'<rect x="{cx - 1.8:.1f}" y="{cy - 2.8:.1f}" width="3.6" height="2.8" fill="{gc}"/>'
                  f'<rect x="{cx - .3:.1f}" y="{cy - 2.8:.1f}" width=".6" height="2.8" fill="#fff7d6"/>'
                  f'<circle cx="{cx:.1f}" cy="{cy - 3.3:.1f}" r=".9" fill="#fff7d6"/>')
        elif u < .60:
            ex = (f'<circle cx="{cx:.1f}" cy="{cy - 1.9:.1f}" r="2" fill="#f1f5f9"/><circle cx="{cx:.1f}" cy="{cy - 4.8:.1f}" r="1.4" fill="#f8fafc"/>'
                  f'<polygon points="{cx:.1f},{cy - 4.8:.1f} {cx + 2.2:.1f},{cy - 4.4:.1f} {cx:.1f},{cy - 4.1:.1f}" fill="#fb923c"/>')
    elif fill == "sakura":
        top, front = "#2a1d3a", "#1b1228"
        u = rnd.random()
        if u < .5:
            sway = rnd.choice(["sw", "sw sw2", "sw sw3"])
            ex = (f'<g class="{sway}"><rect x="{cx - .7:.1f}" y="{cy - 4.5:.1f}" width="1.4" height="4.5" fill="#7a5a4a"/>'
                  f'<circle cx="{cx - 1.9:.1f}" cy="{cy - 7:.1f}" r="2.7" fill="#f9a8d4"/><circle cx="{cx + 2:.1f}" cy="{cy - 6.8:.1f}" r="2.6" fill="#f472b6"/>'
                  f'<circle cx="{cx:.1f}" cy="{cy - 9:.1f}" r="2.9" fill="#fbcfe8"/></g>')
        elif u < .66:
            for _ in range(3):
                ex += f'<ellipse cx="{cx + rnd.uniform(-3.5, 3.5):.1f}" cy="{cy + rnd.uniform(-1.2, 1):.1f}" rx="1" ry=".5" fill="#f9a8d4" opacity=".85"/>'
    elif fill == "circuit":
        top, front = "#0b1e29", "#071620"
        t = rnd.random()
        if t < .5:
            path = f"M{x - 2.2:.1f},{cy:.1f} H{x + bw + 2.2:.1f}"
        elif t < .78:
            path = f"M{x - 2.2:.1f},{cy:.1f} H{cx:.1f} l{bd * .8:.1f},{-bd * .8:.1f}"
        else:
            path = ""
        if path:
            ex += (f'<path d="{path}" fill="none" stroke="#0e7490" stroke-width=".9" stroke-linecap="round"/>'
                   f'<path class="pls" style="animation-delay:-{rnd.uniform(0, 1.6):.1f}s" d="{path}" fill="none" stroke="{CY}" stroke-width="1.3" stroke-linecap="round"/>')
        if rnd.random() < .25:
            ex += f'<circle class="w{rnd.choice("abcd")}" cx="{cx:.1f}" cy="{cy:.1f}" r="1.1" fill="{rnd.choice([CY, VI, MT])}"/>'
        if rnd.random() < .07:
            ex += (f'<rect x="{cx - 3:.1f}" y="{cy - 2.4:.1f}" width="6" height="3.4" rx=".6" fill="#123649" stroke="{CY}" stroke-width=".5"/>'
                   + "".join(f'<line x1="{cx - 2.2 + i * 1.5:.1f}" y1="{cy + 1:.1f}" x2="{cx - 2.2 + i * 1.5:.1f}" y2="{cy + 2.1:.1f}" stroke="#0e7490" stroke-width=".6"/>' for i in range(4)))
    elif fill == "colony":
        top, front = "#181a30", "#0f1124"
        u = rnd.random()
        if u < .38:
            r = rnd.uniform(3.4, 4.6)
            ex = (f'<path d="M{cx - r:.1f},{cy:.1f} a{r:.1f},{r * .95:.1f} 0 0 1 {2 * r:.1f},0 Z" fill="url(#gd)" stroke="{CY}" stroke-opacity=".6" stroke-width=".6"/>'
                  f'<circle class="w{rnd.choice("abcd")}" cx="{cx:.1f}" cy="{cy - 1.3:.1f}" r="1" fill="#fde68a"/>'
                  f'<line x1="{cx + 1.6:.1f}" y1="{cy:.1f}" x2="{cx + 1.6:.1f}" y2="{cy - 1.5:.1f}" stroke="{MT}" stroke-width=".8"/>')
        elif u < .48:
            ex = (f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy - 10:.1f}" stroke="#8b98b5" stroke-width=".8"/>'
                  f'<circle class="bk" cx="{cx:.1f}" cy="{cy - 10.4:.1f}" r="1.3" fill="{PK}"/>')
        elif u < .52:
            ex = (f'<g class="rv"><rect x="{cx - 2.5:.1f}" y="{cy - 2.6:.1f}" width="5" height="1.6" rx=".5" fill="#cbd5e1"/>'
                  f'<circle cx="{cx - 1.6:.1f}" cy="{cy - .6:.1f}" r=".8" fill="#334155"/><circle cx="{cx + 1.6:.1f}" cy="{cy - .6:.1f}" r=".8" fill="#334155"/>'
                  f'<line x1="{cx + 1.5:.1f}" y1="{cy - 2.6:.1f}" x2="{cx + 2.3:.1f}" y2="{cy - 4.4:.1f}" stroke="#cbd5e1" stroke-width=".5"/></g>')
    elif fill == "rain":
        top, front = "#0d1a2e", "#08111f"
        col = rnd.choice([CY, PK, VI])
        if rnd.random() < .3:
            ex += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="4.4" ry="1.7" fill="{col}" opacity=".24"/>'
        if rnd.random() < .4:
            ex += f'<ellipse class="rp" style="animation-delay:-{rnd.uniform(0, 2.6):.1f}s" cx="{cx + rnd.uniform(-2, 2):.1f}" cy="{cy:.1f}" rx="3" ry="1.1" fill="none" stroke="#bdeaff" stroke-width=".6"/>'
        if rnd.random() < .06:
            ex += (f'<rect x="{cx - .5:.1f}" y="{cy - 7:.1f}" width="1" height="7" fill="{col}"/>'
                   f'<circle class="w{rnd.choice("abcd")}" cx="{cx:.1f}" cy="{cy - 7:.1f}" r="2.2" fill="{col}" opacity=".5"/>')
    if fill in T["plates"]:
        top, front = T["plates"][fill]
    return top, front, ex


def weather(fill, rnd, W):
    o = []
    if fill == "festive":
        for _ in range(70):
            o.append(f'<circle class="fall" cx="{rnd.randint(10, W - 10)}" cy="0" r="{rnd.uniform(.8, 1.7):.1f}" fill="#fff" opacity=".75" '
                     f'style="animation-duration:{rnd.uniform(7, 14):.1f}s;animation-delay:-{rnd.uniform(0, 14):.1f}s"/>')
    elif fill == "sakura":
        for _ in range(30):
            o.append(f'<ellipse class="pet" cx="{rnd.randint(10, W - 80)}" cy="0" rx="1.9" ry="1" fill="{rnd.choice(["#f9a8d4", "#fbcfe8", "#f472b6"])}" opacity=".85" '
                     f'style="animation-duration:{rnd.uniform(9, 16):.1f}s;animation-delay:-{rnd.uniform(0, 16):.1f}s"/>')
    elif fill == "rain":
        for _ in range(90):
            x = rnd.randint(20, W + 14)
            o.append(f'<line class="rain" x1="{x}" y1="0" x2="{x - 2}" y2="8" stroke="#9be7ff" stroke-width=".8" opacity=".38" '
                     f'style="animation-duration:{rnd.uniform(.7, 1.2):.2f}s;animation-delay:-{rnd.uniform(0, 1.2):.2f}s"/>')
    return "".join(o)


def render(total, weeks, caption=None, fill=None, theme="midnight", cycle=None):
    use_theme(theme)
    fill = fill or T["fill"]
    cyc = T.get("cycle", False) if cycle is None else (cycle and "night" in T)
    W, H = 1000, 470
    n = len(weeks)
    cw, bw, bd = 15.2, 10.8, 5.0          # column pitch, building width, building depth
    rx_, ry_ = 5.5, 8.0                    # row shift (x, y) toward the back
    HMAX = 150.0
    span = n * cw + 6 * rx_
    x0 = (W - span) / 2 + 6
    Yg = 392.0                             # baseline of the front row

    flat = [c for w in weeks for (_, c, *_) in w]
    mx = max(flat) if flat and max(flat) > 0 else 1
    active = sum(1 for c in flat if c > 0)
    best, now = streaks(flat)

    bx1, by1, bx2, by2 = T["bgdir"]
    defs = [f'<linearGradient id="bg" x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in T["bg"]) + '</linearGradient>',
            f'<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{T["glow"]}" stop-opacity=".85"/><stop offset="1" stop-color="{T["glow"]}" stop-opacity="0"/></radialGradient>',
            *[f'<radialGradient id="ob{i}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{c}" stop-opacity=".55"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for i, c in enumerate(["#8fd0ff", "#c9a8ff", "#ffa8ec"])],
            f'<radialGradient id="ns" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffe600"/><stop offset="1" stop-color="#ff2bd6"/></radialGradient>',
            f'<linearGradient id="num" gradientUnits="userSpaceOnUse" x1="44" y1="0" x2="260" y2="0" spreadMethod="reflect">'
            f'<stop offset="0" stop-color="{CY}"/><stop offset=".55" stop-color="{VI}"/><stop offset="1" stop-color="{PK}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="216 0" dur="6s" repeatCount="indefinite"/></linearGradient>',
            f'<linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CY}" stop-opacity=".55"/><stop offset="1" stop-color="{VI}" stop-opacity=".14"/></linearGradient>',
            f'<radialGradient id="hz" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{T["glow"]}" stop-opacity=".38"/><stop offset="1" stop-color="{T["glow"]}" stop-opacity="0"/></radialGradient>',
            f'<radialGradient id="hot" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{PK}" stop-opacity=".75"/><stop offset="1" stop-color="{PK}" stop-opacity="0"/></radialGradient>',
            f'<linearGradient id="bm" x1="0" x2="1"><stop offset="0" stop-color="{CY}" stop-opacity="0"/><stop offset=".5" stop-color="{CY}" stop-opacity=".22"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></linearGradient>',
            '<linearGradient id="sg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>',
            f'<clipPath id="cp"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22"/></clipPath>']
    if cyc:
        defs += ['<linearGradient id="duskG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b3d86"/><stop offset=".55" stop-color="#c8658f"/><stop offset="1" stop-color="#ffb27a"/></linearGradient>',
                 '<linearGradient id="nightG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060f2c"/><stop offset=".6" stop-color="#0f2a5c"/><stop offset="1" stop-color="#1c4a7c"/></linearGradient>',
                 '<radialGradient id="mglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#cfe3ff" stop-opacity=".55"/><stop offset="1" stop-color="#cfe3ff" stop-opacity="0"/></radialGradient>']
    for i, col in enumerate(PALETTE):
        defs.append(f'<linearGradient id="f{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shade(col, T["faces"][0])}"/><stop offset="1" stop-color="{shade(col, T["faces"][1])}"/></linearGradient>')

    out = []
    rnd = random.Random(7)
    out.append(sky(T["sky"], rnd, W, cyc))
    if cyc:
        out.append(cycle_sky(rnd, W, 760, 96))
    out.append(f'<ellipse cx="{W / 2}" cy="{Yg - 20}" rx="470" ry="110" fill="url(#hz)"/>')

    # platform
    P = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    fl, fr = (x0 - 10, Yg + 8), (x0 + n * cw + 2, Yg + 8)
    br, bl = (fr[0] + 6 * rx_ + 4, Yg - 6 * ry_ - bd - 3), (fl[0] + 6 * rx_ + 4, Yg - 6 * ry_ - bd - 3)
    out.append(f'<polygon points="{P([fl, fr, br, bl])}" fill="{T['platform'][0]}" stroke="{T['platform'][1]}" stroke-width="1.2"/>')
    out.append(f'<polyline class="edge" points="{P([bl, fl, fr, br])}" fill="none" stroke="{CY}" stroke-width="1.6" stroke-linecap="round" opacity=".9"/>')

    # find the tallest day
    tall = None
    for wi, days in enumerate(weeks):
        for d, c, *_ in days:
            if c == mx and tall is None:
                tall = (wi, d)

    hot_spots, beacon = [], None
    for r in range(7):                       # back row first
        for wi, days in enumerate(weeks):
            c = next((cc for dd, cc, *_ in days if dd == r), None)
            if c is None:
                continue
            x = x0 + wi * cw + (6 - r) * rx_
            Y = Yg - (6 - r) * ry_
            if c == 0:
                top = [(x, Y - 1.6), (x + bw, Y - 1.6), (x + bw + bd, Y - 1.6 - bd), (x + bd, Y - 1.6 - bd)]
                pt, pf, ex = decor(DISTRICTS[wi * len(DISTRICTS) // n] if fill == "districts" else fill, x, Y, bw, bd, rnd)
                out.append(f'<polygon points="{P(top)}" fill="{pt}"/><rect x="{x:.1f}" y="{Y - 1.6:.1f}" width="{bw}" height="1.6" fill="{pf}"/>{ex}')
                continue
            q = c / mx
            h = 5 + HMAX * q ** 0.62
            k = 0 if q < .2 else 1 if q < .4 else 2 if q < .65 else 3 if q < .85 else 4
            col = PALETTE[k]
            front = [(x, Y), (x + bw, Y), (x + bw, Y - h), (x, Y - h)]
            right = [(x + bw, Y), (x + bw + bd, Y - bd), (x + bw + bd, Y - bd - h), (x + bw, Y - h)]
            top = [(x, Y - h), (x + bw, Y - h), (x + bw + bd, Y - h - bd), (x + bd, Y - h - bd)]
            g = [f'<polygon points="{P(front)}" fill="url(#f{k})"/>',
                 f'<polygon points="{P(right)}" fill="{shade(col, T.get("side", .42))}"/>',
                 f'<polygon points="{P(top)}" fill="{tint(col, .18)}"/>']
            if h >= 17:
                wc = T["win"] or tint(col, .8)
                for rowi in range(int((h - 9) // 5.2)):
                    wy = Y - 6 - rowi * 5.2
                    for cx_ in (x + 2.2, x + bw - 2.2 - 2.4):
                        if rnd.random() < .55:
                            g.append(f'<rect class="w{rnd.choice("abcd")}" x="{cx_:.1f}" y="{wy - 2.2:.1f}" width="2.4" height="2.2" rx=".5" fill="{wc}"/>')
            delay = wi * .022 + (6 - r) * .01
            out.append(f'<g class="b" style="animation-delay:{delay:.2f}s">{"".join(g)}</g>')
            if q >= .65:
                hot_spots.append((x + bw / 2 + bd / 2, Y - h - bd / 2, delay + .9))
            if (wi, r) == tall:
                beacon = (x + bw / 2 + bd / 2, Y - h - bd / 2, delay + .9)

    if cyc:
        out.append(f'<rect class="tintC" width="{W}" height="{H}" fill="#0a1d44"/>')
    for hx, hy, hd in hot_spots[:6]:
        out.append(f'<g class="late" style="animation-delay:{hd:.2f}s"><ellipse class="glow" cx="{hx:.1f}" cy="{hy:.1f}" rx="22" ry="14" fill="url(#hot)"/></g>')
    if beacon:
        bx, by, bdl = beacon
        out.append(f'<g class="late" style="animation-delay:{bdl:.2f}s"><line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx:.1f}" y2="{by - 11:.1f}" stroke="{TEXT}" stroke-width="1"/>'
                   f'<circle class="ring" cx="{bx:.1f}" cy="{by - 12:.1f}" r="2.6" fill="none" stroke="{PK}" stroke-width="1.4"/>'
                   f'<circle class="bk" cx="{bx:.1f}" cy="{by - 12:.1f}" r="2.6" fill="{PK}"/></g>')

    out.append(weather(fill, rnd, W))
    if fill in ("roads", "districts"):
        ry = Yg + 17
        out.append(f'<line x1="{x0 - 10:.0f}" y1="{ry}" x2="{x0 + n * cw + 30:.0f}" y2="{ry}" stroke="#2a3654" stroke-width="3" stroke-linecap="round"/>')
        out.append(f'<g class="train" style="animation-delay:-2s"><rect x="{x0 - 60:.0f}" y="{ry - 3.5}" width="46" height="5" rx="2.5" fill="{CY}"/>'
                   + "".join(f'<rect x="{x0 - 56 + i * 7:.0f}" y="{ry - 2.3}" width="4" height="2" rx=".6" fill="#e6fbff"/>' for i in range(6)) + '</g>')
        for i, (col, cl, dl) in enumerate([(PK, "car", -1), (VI, "car", -6), (MT, "carL", -3), (CY, "carL", -9)]):
            yy = Yg + 10 + (i // 2) * 0 + (2 if cl == "carL" else 0)
            out.append(f'<g class="{cl}" style="animation-delay:{dl}s"><rect x="{x0 - 20:.0f}" y="{yy}" width="7" height="2.8" rx="1.2" fill="{col}"/>'
                       f'<rect x="{x0 - 14 if cl == "car" else x0 - 20:.0f}" y="{yy + .7}" width="1.2" height="1.2" fill="#fff7d6"/></g>')

    # light sweep over the whole city
    out.append(f'<g class="beam"><rect x="-200" y="200" width="120" height="215" transform="skewX(-18)" fill="url(#bm)"/></g>')

    # month labels
    last_x = -99
    for wi, days in enumerate(weeks):
        dstr = days[0][2] if days and len(days[0]) > 2 else None
        if not dstr:
            continue
        d0 = datetime.date.fromisoformat(dstr)
        prev = weeks[wi - 1][0][2] if wi else None
        nxt = weeks[wi + 1][0][2] if wi + 1 < n and weeks[wi + 1] and len(weeks[wi + 1][0]) > 2 else None
        if wi == 0 and nxt and datetime.date.fromisoformat(nxt).month != d0.month:
            continue                      # next month starts right away: skip the cramped first label
        if wi == 0 or datetime.date.fromisoformat(prev).month != d0.month:
            lx = x0 + wi * cw
            if lx - last_x >= 30:
                out.append(f'<text class="m" x="{lx:.1f}" y="{Yg + 30}" font-size="11" fill="{MUTED}">{d0.strftime("%b").lower()}</text>')
                last_x = lx

    if caption is None:
        big, sub1 = f"{total:,}", "contributions in the last year"
        sub2 = f"{active} active days · busiest day {mx if flat else 0} · longest streak {best}"
    else:
        big, sub1, sub2 = "—", caption, "the city fills in after the first sync"
    head = (f'<text x="44" y="64" font-size="28" font-weight="800" fill="{TEXT}">The city I built this year</text>'
            f'<text x="44" y="128" font-size="64" font-weight="800" fill="url(#num)">{big}</text>'
            f'<text class="m" x="46" y="154" font-size="13" fill="{MUTED}">{sub1}</text>'
            f'<text class="m" x="46" y="174" font-size="13" fill="{MUTED}">{sub2}</text>')
    legend = "".join(f'<rect x="{74 + i * 18}" y="{H - 36}" width="12" height="12" rx="3" fill="{c}"/>' for i, c in enumerate([T["plate"][0]] + PALETTE))
    foot = (f'<text class="m" x="40" y="{H - 26}" font-size="11" fill="{MUTED}">less</text>{legend}'
            f'<text class="m" x="{74 + 6 * 18 + 6}" y="{H - 26}" font-size="11" fill="{MUTED}">more</text>'
            f'<text class="m" x="{W - 40}" y="{H - 26}" font-size="11" fill="{MUTED}" text-anchor="end">1 building = 1 day · 1 column = 1 week</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="Animated skyline of GitHub contributions over the last year">'
            f'<defs>{"".join(defs)}</defs><style>{(cycle_text_css(T) + cycle_css()) if cyc else ""}{CSS}</style>'
            f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="url(#bg)" stroke="{BORDER}"/>'
            f'<g clip-path="url(#cp)">{"".join(out)}</g>{head}{foot}</svg>')


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--login", default=os.environ.get("GITHUB_REPOSITORY_OWNER", ""))
    ap.add_argument("--out", default="assets/city.svg")
    ap.add_argument("--placeholder", action="store_true")
    ap.add_argument("--fill", choices=FILLS, default=None, help="what to put on days with no contributions (default: the theme's own, blueprint for midnight)")
    ap.add_argument("--theme", choices=list(THEMES), default="midnight", help="colour theme for the whole city")
    ap.add_argument("--no-cycle", action="store_true", help="turn off the day-to-night loop (lagoon only)")
    a = ap.parse_args()
    cyc_arg = False if a.no_cycle else None
    if a.placeholder:
        start = datetime.date.today() - datetime.timedelta(days=(datetime.date.today().weekday() + 1) % 7 + 52 * 7)
        weeks = [[(d, 0, (start + datetime.timedelta(days=wi * 7 + d)).isoformat()) for d in range(7)] for wi in range(53)]
        svg = render(0, weeks, caption="first sync pending", fill=a.fill, theme=a.theme, cycle=cyc_arg)
    else:
        total, weeks = fetch(a.login, os.environ["GITHUB_TOKEN"])
        svg = render(total, weeks, fill=a.fill, theme=a.theme, cycle=cyc_arg)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", a.out)
