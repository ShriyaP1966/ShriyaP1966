#!/usr/bin/env python3
"""Re-skins the whole profile README: writes every asset (hero, section headers, terminal, cards, toolkit, footer)
in one of four themes, keeping your text and the same file names, so README.md does not change.

  python3 scripts/gen_theme.py --theme lagoon --out assets      # calm, bright, tropical day
  python3 scripts/gen_theme.py --theme sunset --out assets      # calm, dusk on the water
  python3 scripts/gen_theme.py --theme neon   --out assets      # futuristic, dark, synthwave HUD
  python3 scripts/gen_theme.py --theme holo   --out assets      # futuristic, light, glass + iridescence

The commit city is drawn by gen_city.py; pass the same name there:  gen_city.py --theme lagoon ...
Lagoon also has a day -> night loop (sun sets, moon and stars, light text at night). Turn it off with --no-cycle.
Project cards are drawn as boarding passes, the small builds as postcards, the toolkit as luggage tags (--layout grid keeps the old cards).
Standard library only. Edit CONTENT below to change the words.
"""
import argparse, html, math, os, random, textwrap

CONTENT = dict(
    name="Shriya Patil", hi="Hi, I'm", chip="OPEN TO INTERNSHIPS · RESEARCH · HACKATHONS",
    sub="AI & ML developer · B.Sc. Artificial Intelligence, University of Mumbai",
    typing=["> VIGIL · scam-link intelligence", "> Multilingual LLM Safety Benchmark",
            "> ModelForge · AI Model Evolution Lab", "> Sepolia Sentiment API · AI × Blockchain"],
    slides=[
        ("vigil.link()", "reports → evidence-linked leads", [("Observed match", "same phone / UPI / domain"), ("Candidate link", "similar script, no shared ID"), ("Disputed link", "counter-evidence rule fired")], "hypotheses until a person accepts"),
        ("refusal.eval()", "same prompt → every language", [("EN", "English"), ("हि", "हिन्दी"), ("म", "मराठी")], "104 prompt sets · 13 attack categories"),
        ("modelforge.lineage()", "dataset → reproducible experiments", [("data", "tabular dataset in"), ("v1 → v5", "12 candidate models"), ("best", "lineage · diffs · health checks")], "12 models · lineage · diffs"),
        ("sentiment.log()", "text → sentiment → testnet", [("text in", "API-key protected"), ("score", "VADER sentiment"), ("tx", "optional: record on Sepolia")], "API-key protected · rate limited"),
    ],
    headers=[("h-now", "01 / status", "Right now"), ("h-work", "02 / projects", "Featured work"), ("h-more", "03 / playground", "More builds & experiments"),
             ("h-stack", "04 / stack", "Toolkit"), ("h-city", "05 / activity", "My year in commits"), ("h-connect", "06 / contact", "Let's connect")],
    now=[("focus:", "NLP & LLMs · AI safety evaluation · applied ML · full-stack AI", 0), ("exploring:", "multilingual safety for Indian languages · RAG · agents & tool use · CV", 1),
         ("studying:", "B.Sc. Artificial Intelligence (TY) @ University of Mumbai", 2), ("open_to:", "AI/ML internships · research projects · hackathon teams", 3),
         ("method:", "build it end to end, then test whether it works as claimed", 4)],
    cards=[("card-vigil", "VIBEATHON 2026 · FRAUD INTEL", "HACKATHON", "VIGIL", ["Offline-first, explainable tool that links scam reports by", "shared identifiers or scripts, with counter-evidence", "beside every link. Synthetic data."], ["FastAPI", "React", "React Flow"], 0),
           ("card-safety", "RESEARCH · NLP SAFETY", "RESEARCH", "Multilingual LLM Safety Benchmark", ["Do English refusals still hold in Hindi and Marathi? 104", "prompt sets, 13 attack categories, XLM-R and MuRIL", "classifiers, multiple-comparison correction."], ["Python", "PyTorch", "XLM-R", "MuRIL"], 1),
           ("card-modelforge", "FULL-STACK · ML PLATFORM", "LIVE DEMO", "ModelForge", ["AI Model Evolution Lab: turns a tabular dataset into", "traceable, reproducible experiments with health checks, 12", "models, lineage trees and diffs."], ["React", "FastAPI", "scikit-learn"], 3),
           ("card-stakeout", "HACKER HOUSE GOA 2026 · AI X CRYPTO", "HACKATHON", "STAKEOUT", ["A scam oracle for crypto wallets: staked reports become", "flags, confirmed only with graph evidence. I built the AI,", "voice and backend layers."], ["Solidity", "Next.js", "TigerGraph"], 2)],
    minis=[("m-sepolia", "AI × BLOCKCHAIN", "Sepolia Sentiment API", ["VADER sentiment REST API that can log", "results on Sepolia."], None, 1),
           ("m-mlfraud", "ML · COMPARATIVE STUDY", "ML Fraud Detection", ["Classical ML models compared on two", "imbalanced fraud datasets."], None, 0),
           ("m-goa", "GAME · VOICE CONTROL", "Exploring Goa", ["Voice-controlled three-day adventure", "game set in Goa."], "▶ PLAY", 4)],
    stack=[("languages", 0, ["Python", "TypeScript", "JavaScript", "GSQL", "Solidity"]), ("ml / nlp", 1, ["scikit-learn", "PyTorch", "Transformers", "NLTK", "spaCy"]),
           ("llm / agents", 2, ["Gemini", "Groq", "LangGraph", "GraphRAG"]), ("backend", 4, ["FastAPI", "Flask", "Streamlit"]),
           ("frontend", 3, ["React", "Vite", "Tailwind CSS"]), ("graph / data", 0, ["TigerGraph", "NetworkX"]), ("tooling", 1, ["Git", "pytest", "Render", "Vercel"])],
    foot=("Build it. Test it. Then trust it.", "thanks for stopping by ✦ if you test your AI in more than one language, we'll get along"),
)

THEMES = {
    "lagoon": dict(dark=False, panel=("#ffffff", 1), glass=.78, border="#9fd0d3", text="#12343b", text2="#2f5961", muted="#4b7f88",
                   a=["#0e9aa7", "#2b8fd9", "#f0506e", "#1f9d55", "#d9830a"], sky=["#aee3f5", "#e4f6f1", "#fff3d6"], cycle=True,
                   night=dict(panel="#0f2747", border="#2f5f8f", text="#eaf6ff", text2="#bfe0ea", muted="#8fb8c4",
                              a=["#3fd4e0", "#6bb8ff", "#ff8097", "#4fe08a", "#ffb347"])),
    "sunset": dict(dark=True, panel=("#241a52", 1), glass=.6, border="#b8704f", text="#fff1e6", text2="#f7d9c8", muted="#f1b9a4",
                   a=["#5eead4", "#c4b5fd", "#fb7185", "#fcd34d", "#fdba74"], sky=["#1b1446", "#6b2d8f", "#e8557a", "#ffa66b"]),
    "neon": dict(dark=True, panel=("#08101f", 1), glass=.88, border="#12456a", text="#e8f7ff", text2="#a9c3de", muted="#6f89a8",
                 a=["#00e5ff", "#a855f7", "#ff2bd6", "#b6ff3b", "#ffe600"], sky=["#04060d", "#0d0724"]),
    "holo": dict(dark=False, panel=("#ffffff", 1), glass=.72, border="#c9d4ee", text="#14213d", text2="#3d4d75", muted="#6a79a0",
                 a=["#1ea7d6", "#6f5cf0", "#d44fc4", "#14a98a", "#d98a1a"], sky=["#eef3fb", "#f6efff"]),
}
FONT = "font-family:Inter,'Segoe UI','Noto Sans Devanagari','Nirmala UI',Helvetica,Arial,sans-serif"
MONO = "font-family:'Fira Code','JetBrains Mono','SFMono-Regular',Consolas,monospace"
BASE = f"text{{{FONT}}}.m{{{MONO}}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"
E = lambda t: html.escape(t, quote=False)
CYC = ""          # set by build(): colour-cycle css for the active theme


# ---------------------------------------------------------------------------------------------- day / night
CYC_D = 40        # seconds for one full day -> night -> day loop (same clock in gen_city.py)


def cycle_css(P):
    """Colours that swap with the sky. Matched by attribute so the asset code stays plain."""
    if not P.get("cycle"):
        return ""
    N, css, k = P["night"], [], 0

    def anim(sel, day, night):
        nonlocal k
        k += 1
        d = ";".join(f"{a}:{b}" for a, b in day.items()); n = ";".join(f"{a}:{b}" for a, b in night.items())
        css.append(f"@keyframes c{k}{{0%,30%{{{d}}}40%,90%{{{n}}}99%,100%{{{d}}}}}{sel}{{animation:c{k} {CYC_D}s ease-in-out infinite}}")
    pairs = [(P["text"], N["text"]), (P["text2"], N["text2"]), (P["muted"], N["muted"]), (P["panel"][0], N["panel"]), (P["border"], N["border"])] + list(zip(P["a"], N["a"]))
    for d, n in pairs:
        anim(f'[fill="{d}"]', {"fill": d}, {"fill": n})
        anim(f'[stroke="{d}"]', {"stroke": d}, {"stroke": n})
    for d, n in zip(P["a"], N["a"]):
        anim(f'[fill="{d}"][stroke="{d}"]', {"fill": d, "stroke": d}, {"fill": n, "stroke": n})
    anim(f'[fill="{P["panel"][0]}"][stroke="{P["border"]}"]', {"fill": P["panel"][0], "stroke": P["border"]}, {"fill": N["panel"], "stroke": N["border"]})
    return "".join(css)


def sky_css(dx=40, dy=300, tint=.5):
    kf = lambda n, b: f"@keyframes {n}{{{b}}}"
    o = [kf("duskO", "0%,26%{opacity:0}40%,46%{opacity:1}58%{opacity:0}84%{opacity:0}92%{opacity:.85}100%{opacity:0}"),
         kf("nightO", "0%,38%{opacity:0}56%,82%{opacity:1}96%,100%{opacity:0}"),
         kf("starsC", "0%,46%{opacity:0}58%,84%{opacity:1}94%,100%{opacity:0}"),
         kf("moonC", "0%,46%{opacity:0;transform:translateY(26px)}60%,82%{opacity:1;transform:translateY(0)}94%,100%{opacity:0;transform:translateY(26px)}"),
         kf("sunC", f"0%,28%{{transform:translate(0,0);opacity:1}}44%{{transform:translate({dx}px,{dy}px);opacity:1}}48%{{transform:translate({dx}px,{dy}px);opacity:0}}"
                    f"86%{{transform:translate({dx}px,{dy}px);opacity:0}}90%{{transform:translate({dx * .8:.0f}px,{dy * .85:.0f}px);opacity:1}}100%{{transform:translate(0,0);opacity:1}}"),
         kf("tintC", f"0%,40%{{opacity:0}}58%,82%{{opacity:{tint}}}96%,100%{{opacity:0}}"),
         kf("nmD", "0%,30%{opacity:1}40%,90%{opacity:0}99%,100%{opacity:1}"), kf("nmN", "0%,30%{opacity:0}40%,90%{opacity:1}99%,100%{opacity:0}")]
    for c in ("duskO", "nightO", "starsC", "moonC", "tintC", "nmN"):
        o.append(f".{c}{{opacity:0;animation:{c} {CYC_D}s ease-in-out infinite}}")
    o.append(f".sunC{{animation:sunC {CYC_D}s ease-in-out infinite}}.nmD{{animation:nmD {CYC_D}s ease-in-out infinite}}"
             ".shoot{opacity:0;animation:sht 9s linear infinite}@keyframes sht{0%{opacity:0;transform:translate(0,0)}3%{opacity:1}13%{opacity:0;transform:translate(-260px,100px)}100%{opacity:0}}")
    return "".join(o)


SKY_DEFS = (lambda: ('<linearGradient id="duskG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b3d86"/><stop offset=".55" stop-color="#c8658f"/><stop offset="1" stop-color="#ffb27a"/></linearGradient>'
                     '<linearGradient id="nightG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060f2c"/><stop offset=".6" stop-color="#0f2a5c"/><stop offset="1" stop-color="#1c4a7c"/></linearGradient>'
                     '<radialGradient id="mglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#cfe3ff" stop-opacity=".55"/><stop offset="1" stop-color="#cfe3ff" stop-opacity="0"/></radialGradient>'
                     '<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fde68a" stop-opacity=".9"/><stop offset="1" stop-color="#fde68a" stop-opacity="0"/></radialGradient>'
                     '<linearGradient id="sg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'))


def sun_g(cx, cy, r, glow=170, rays=True):
    g = f'<g class="sunC"><circle cx="{cx}" cy="{cy}" r="{glow}" fill="url(#sun)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff4b8"/>'
    if rays:
        g += f'<g class="spin" style="transform-origin:{cx}px {cy}px">' + "".join(
            f'<line x1="{cx}" y1="{cy - r - 6}" x2="{cx}" y2="{cy - r - 22}" stroke="#ffe08a" stroke-width="3.5" stroke-linecap="round" transform="rotate({k} {cx} {cy})"/>' for k in range(0, 360, 30)) + '</g>'
    return g + '</g>'


def moon_g(cx, cy, r):
    return (f'<g class="moonC"><circle cx="{cx}" cy="{cy}" r="{r * 3.3:.0f}" fill="url(#mglow)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#f7f3dc"/>'
            f'<circle cx="{cx - r * .3:.1f}" cy="{cy - r * .25:.1f}" r="{r * .22:.1f}" fill="#e6dfb8" opacity=".8"/><circle cx="{cx + r * .35:.1f}" cy="{cy + r * .3:.1f}" r="{r * .3:.1f}" fill="#e6dfb8" opacity=".7"/>'
            f'<circle cx="{cx + r * .2:.1f}" cy="{cy - r * .5:.1f}" r="{r * .12:.1f}" fill="#e6dfb8" opacity=".8"/></g>')


def stars_g(rnd, W, ymax, n, sx=1000, sy=14):
    return ('<g class="starsC">' + "".join(f'<circle class="twk" cx="{rnd.randint(14, W - 14)}" cy="{rnd.randint(8, ymax)}" r="{rnd.choice([.8, 1, 1.3])}" fill="#fff" style="animation-delay:{rnd.uniform(0, 3):.1f}s"/>' for _ in range(n))
            + f'<g class="shoot"><line x1="{sx}" y1="{sy}" x2="{sx - 40}" y2="{sy + 16}" stroke="url(#sg)" stroke-width="1.8" stroke-linecap="round"/></g></g>')


def doc(w, h, defs, css, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">'
            f'<defs>{defs}</defs><style>{BASE}{CYC}{css}</style>{body}</svg>')


def lingrad(i, stops, vertical=False, extra=""):
    x = 'x1="0" y1="0" x2="0" y2="1"' if vertical else 'x1="0" y1="0" x2="1" y2="0"'
    return f'<linearGradient id="{i}" {x} {extra}>' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops) + '</linearGradient>'


def panel(P, w, h, rx=18, extra=""):
    c, op = P["panel"]
    return f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="{c}" fill-opacity="{op}" stroke="{P["border"]}" stroke-opacity=".9" {extra}/>'


def shine(w, h, rx, dark):
    op = ".10" if dark else ".55"
    return (f'<clipPath id="shc"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}"/></clipPath>'
            f'<linearGradient id="shg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity="{op}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
            f'.shine{{animation:sh 7s ease-in-out infinite}}@keyframes sh{{0%{{transform:translateX(0)}}45%,100%{{transform:translateX({w + 260}px)}}}}',
            f'<g clip-path="url(#shc)"><g class="shine"><rect x="-200" y="0" width="110" height="{h}" transform="skewX(-18)" fill="url(#shg)"/></g></g>')


# ---------------------------------------------------------------------------------------------- small art
def palm(x, y, h, lean, trunk, leaf, cls="pm"):
    tx, ty = x + lean, y - h
    fr = ""
    for ang in (-150, -115, -80, -35, 0, 35, 70, 105):
        import math
        r = h * .55
        ex = tx + r * math.cos(math.radians(ang)) * (1 if abs(ang) < 100 else 1)
        ey = ty + r * math.sin(math.radians(ang)) * .55 - (6 if abs(ang) > 100 else 0)
        fr += f'<path d="M{tx:.1f},{ty:.1f} Q{(tx + ex) / 2:.1f},{ty - r * .55:.1f} {ex:.1f},{ey + r * .25:.1f}" fill="none" stroke="{leaf}" stroke-width="{max(2, h * .05):.1f}" stroke-linecap="round"/>'
    return (f'<g class="{cls}"><path d="M{x},{y} Q{x + lean * .2:.1f},{y - h * .55:.1f} {tx:.1f},{ty:.1f}" fill="none" stroke="{trunk}" stroke-width="{max(3, h * .06):.1f}" stroke-linecap="round"/>{fr}'
            f'<circle cx="{tx - 2:.1f}" cy="{ty + 3:.1f}" r="{max(2, h * .035):.1f}" fill="{trunk}"/><circle cx="{tx + 3:.1f}" cy="{ty + 4:.1f}" r="{max(2, h * .035):.1f}" fill="{trunk}"/></g>')


def waves(y, colors, w=1200, h=190, amp=14, speeds=(9, 14, 20)):
    o = ""
    for i, (c, op) in enumerate(colors):
        yy = y + i * 14
        seg = "".join(f"q150 {-amp} 300 0 t300 0 " for _ in range(5))
        o += f'<path class="wv{i}" d="M0 {yy} {seg}V{h} H0 Z" fill="{c}" fill-opacity="{op}"/>'
    css = "".join(f".wv{i}{{animation:wv {speeds[i % len(speeds)]}s linear infinite{' reverse' if i % 2 else ''}}}" for i in range(len(colors))) + "@keyframes wv{from{transform:translateX(0)}to{transform:translateX(-600px)}}"
    return o, css


# ---------------------------------------------------------------------------------------------- header strip
def header(P, num, title):
    defs = lingrad("g", [(0, P["a"][3], 1), (1, P["a"][3], 0)]) + lingrad("spk", [(0, "#fff", 0), (1, "#fff", 1)])
    css = ".bl{animation:b 2.4s ease-in-out infinite}@keyframes b{50%{opacity:.3}}.spark{animation:sp 3.8s ease-in-out infinite}@keyframes sp{0%{transform:translateX(0)}70%,100%{transform:translateX(1100px)}}"
    body = (panel(P, 1000, 74, 16) + f'<clipPath id="uc"><rect x="20" y="64" width="960" height="3" rx="1.5"/></clipPath>'
            f'<text class="m" x="26" y="29" font-size="13" fill="{P["a"][3]}" letter-spacing="2">{E(num)}</text>'
            f'<text x="25" y="57" font-size="26" font-weight="800" fill="{P["text"]}" letter-spacing="-.4">{E(title)}</text>'
            f'<rect x="20" y="64" width="960" height="3" rx="1.5" fill="url(#g)" opacity=".8"/>'
            f'<g clip-path="url(#uc)"><rect class="spark" x="-140" y="64" width="140" height="3" fill="url(#spk)"/></g>'
            f'<circle class="bl" cx="968" cy="30" r="5" fill="{P["a"][3]}"/>')
    return doc(1000, 74, defs, css, body, title)


# ---------------------------------------------------------------------------------------------- terminal
def now(P):
    a = P["a"]; dark = P["dark"]
    defs = ""
    css = ".cur{animation:cu 1.1s steps(1) infinite}@keyframes cu{50%{opacity:0}}"
    body = panel(P, 1000, 364, 18)
    body += f'<rect x="1" y="1" width="998" height="44" rx="18" fill="{P["text"]}" fill-opacity="{.06 if not dark else .08}"/>'
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        body += f'<circle cx="{30 + i * 22}" cy="23" r="6" fill="{c}"/>'
    body += f'<text class="m" x="500" y="28" text-anchor="middle" font-size="13" fill="{P["muted"]}">shriya@lab: ~/now</text>'
    body += f'<text class="m" x="36" y="92" font-size="16" fill="{P["text"]}"><tspan fill="{a[3]}">shriya@lab</tspan> <tspan fill="{a[1]}">~</tspan> $ cat now.yaml</text>'
    for i, (k, v, ci) in enumerate(CONTENT["now"]):
        y = 136 + i * 40
        body += f'<text class="m" x="36" y="{y}" font-size="16" fill="{a[ci]}">{E(k)}<tspan fill="{P["text2"]}" x="170">{E(v)}</tspan></text>'
    body += f'<text class="m" x="36" y="{136 + 5 * 40 + 10}" font-size="16" fill="{P["text"]}"><tspan fill="{a[3]}">shriya@lab</tspan> <tspan fill="{a[1]}">~</tspan> $ <tspan class="cur" fill="{a[0]}">█</tspan></text>'
    return doc(1000, 364, defs, css, body, "now.yaml: focus on NLP, LLMs and AI safety evaluation; studying B.Sc. AI at University of Mumbai; open to internships, research and hackathon teams")


# ---------------------------------------------------------------------------------------------- cards
def chips(P, items, x0, y, accent):
    o, x = "", x0
    for t in items:
        w = len(t) * 7.3 + 26
        o += (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="26" rx="13" fill="{accent}" fill-opacity=".10" stroke="{accent}" stroke-opacity=".4"/>'
              f'<text class="m" x="{x + w / 2:.1f}" y="{y + 17.5}" text-anchor="middle" font-size="12" fill="{P["text"]}">{E(t)}</text>')
        x += w + 8
    return o


def card(P, kicker, tag, title, lines, tech, ci):
    w, h, ac = 500, 232, P["a"][ci]
    sd, scss, sbody = shine(w, h, 18, P["dark"])
    defs = lingrad("t", [(0, ac, 1), (1, P["a"][(ci + 1) % 5], 1)]) + f'<linearGradient id="w" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ac}" stop-opacity=".18"/><stop offset="1" stop-color="{ac}" stop-opacity="0"/></linearGradient>' + sd
    css = ".glow{animation:g 4s ease-in-out infinite alternate}@keyframes g{from{opacity:.5}to{opacity:1}}.acc{transform-box:fill-box;transform-origin:left;animation:ac 3.6s ease-in-out infinite alternate}@keyframes ac{from{transform:scaleX(.5)}to{transform:scaleX(1.7)}}" + scss
    tw = len(tag) * 7.6 + 26
    body = panel(P, w, h) + f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="url(#w)" class="glow"/><rect class="acc" x="28" y="1" width="64" height="4" rx="2" fill="url(#t)"/>'
    body += f'<text class="m" x="28" y="42" font-size="12" fill="{ac}" letter-spacing="1.8">{E(kicker)}</text>'
    body += f'<rect x="{w - 28 - tw:.1f}" y="26" width="{tw:.1f}" height="22" rx="11" fill="{ac}" fill-opacity=".14" stroke="{ac}" stroke-opacity=".5"/><text class="m" x="{w - 28 - tw / 2:.1f}" y="41" text-anchor="middle" font-size="11" font-weight="700" fill="{ac}">{E(tag)}</text>'
    body += f'<text x="28" y="82" font-size="{24 if len(title) < 22 else 21}" font-weight="800" fill="{P["text"]}">{E(title)}</text>'
    for i, ln in enumerate(lines):
        body += f'<text x="28" y="{112 + i * 22}" font-size="14.5" fill="{P["text2"]}">{E(ln)}</text>'
    body += chips(P, tech, 28, 180, ac) + sbody
    return doc(w, h, defs, css, body, f"{title}: {' '.join(lines)}")


def mini(P, kicker, title, lines, cta, ci):
    w, h, ac = 300, 128, P["a"][ci]
    sd, scss, sbody = shine(w, h, 16, P["dark"])
    defs = f'<linearGradient id="w" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ac}" stop-opacity=".16"/><stop offset="1" stop-color="{ac}" stop-opacity="0"/></linearGradient>' + sd
    css = scss
    body = panel(P, w, h, 16) + f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#w)"/>'
    body += f'<text class="m" x="20" y="30" font-size="10.5" fill="{ac}" letter-spacing="1.6">{E(kicker)}</text><text x="20" y="58" font-size="18" font-weight="800" fill="{P["text"]}">{E(title)}</text>'
    for i, ln in enumerate(lines):
        body += f'<text x="20" y="{80 + i * 18}" font-size="12.5" fill="{P["text2"]}">{E(ln)}</text>'
    if cta:
        cw = len(cta) * 8 + 26
        body += f'<rect x="{w - 20 - cw}" y="{h - 40}" width="{cw}" height="24" rx="12" fill="{ac}" fill-opacity=".16" stroke="{ac}" stroke-opacity=".5"/><text class="m" x="{w - 20 - cw / 2}" y="{h - 24}" text-anchor="middle" font-size="11" font-weight="700" fill="{ac}">{E(cta)}</text>'
    body += sbody
    return doc(w, h, defs, css, body, f"{title}: {' '.join(lines)}")


# ---------------------------------------------------------------------------------------------- stack
def stack(P):
    rows = CONTENT["stack"]; w, h = 1000, 388
    css = ".pill{animation:fi .5s ease backwards,fl 5s ease-in-out infinite}@keyframes fi{from{opacity:0;transform:translateY(6px)}}@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}.dot{animation:dp 2.8s ease-in-out infinite}@keyframes dp{50%{opacity:.35}}"
    body = panel(P, w, h); n = 0
    for r, (label, ci, items) in enumerate(rows):
        ac = P["a"][ci]; y = 20 + r * 53
        body += f'<text class="m" x="32" y="{y + 23}" font-size="13" fill="{ac}" letter-spacing="1.2">{E(label)}</text>'
        x = 200
        for t in items:
            n += 1; pw = len(t) * 8.6 + 40
            body += (f'<g class="pill" style="animation-delay:{n * .03:.2f}s,{(n % 9) * .45:.2f}s"><rect x="{x:.1f}" y="{y}" width="{pw:.1f}" height="34" rx="17" fill="{ac}" fill-opacity=".10" stroke="{ac}" stroke-opacity=".45"/>'
                     f'<circle class="dot" cx="{x + 18:.1f}" cy="{y + 17}" r="4" fill="{ac}"/><text class="m" x="{x + 30:.1f}" y="{y + 22}" font-size="14" fill="{P["text"]}">{E(t)}</text></g>')
            x += pw + 12
        if r < len(rows) - 1:
            body += f'<line x1="24" y1="{y + 43}" x2="{w - 24}" y2="{y + 43}" stroke="{P["border"]}" stroke-opacity=".5"/>'
    return doc(w, h, "", css, body, "Toolkit: " + ", ".join(t for _, _, it in rows for t in it))


# ---------------------------------------------------------------------------------------------- hero
def slides(P, x, y, w, h):
    a = P["a"]; o = ""
    for i, (title, sub, rows, foot) in enumerate(CONTENT["slides"]):
        ac = a[[0, 1, 3, 2][i]]
        s = f'<g class="sl" style="animation-delay:{i * 4}s"><text class="m" x="{x + 26}" y="{y + 70}" font-size="18" font-weight="700" fill="{ac}">{E(title)}</text>'
        s += f'<text class="m" x="{x + 26}" y="{y + 94}" font-size="12.5" fill="{P["muted"]}">{E(sub)}</text>'
        for j, (lab, desc) in enumerate(rows):
            yy = y + 132 + j * 52
            s += (f'<rect x="{x + 24}" y="{yy - 20}" width="{w - 48}" height="42" rx="10" fill="{ac}" fill-opacity=".09" stroke="{ac}" stroke-opacity=".28"/>'
                  f'<circle cx="{x + 42}" cy="{yy + 1}" r="4" fill="{ac}"/><text x="{x + 56}" y="{yy - 2}" font-size="14" font-weight="700" fill="{P["text"]}">{E(lab)}</text>'
                  f'<text class="m" x="{x + 56}" y="{yy + 14}" font-size="11.5" fill="{P["text2"]}">{E(desc)}</text>')
        s += f'<text class="m" x="{x + 26}" y="{y + h - 20}" font-size="12" fill="{P["muted"]}">↳ {E(foot)}</text></g>'
        o += s
    return o


HERO_CSS = (".sl{opacity:0;animation:cyc 16s infinite}.ty{opacity:0;animation:cyc 16s infinite}@keyframes cyc{0%{opacity:0}3%,22%{opacity:1}25%,100%{opacity:0}}"
            ".cur{animation:cu 1s steps(1) infinite}@keyframes cu{50%{opacity:0}}.fl{animation:fl 7s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-12px)}}"
            ".twk{animation:tw 3s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}.dotb{animation:b 2s ease-in-out infinite}@keyframes b{50%{opacity:.3}}"
            ".spin{animation:spin 60s linear infinite}.spin2{animation:spin 90s linear infinite reverse}@keyframes spin{to{transform:rotate(360deg)}}"
            ".cl{animation:cl 90s linear infinite}@keyframes cl{from{transform:translateX(0)}to{transform:translateX(1500px)}}"
            ".bird{animation:bd 22s linear infinite}@keyframes bd{from{transform:translate(-40px,0)}50%{transform:translate(620px,-14px)}to{transform:translate(1280px,6px)}}"
            ".pm{transform-box:fill-box;transform-origin:50% 100%;animation:pm 5s ease-in-out infinite alternate}@keyframes pm{from{transform:rotate(-2.5deg)}to{transform:rotate(2.5deg)}}"
            ".glow{animation:g 4s ease-in-out infinite alternate}@keyframes g{from{opacity:.55}to{opacity:1}}"
            ".scan{animation:sc 6s linear infinite}@keyframes sc{from{transform:translateY(-10px)}to{transform:translateY(430px)}}"
            ".gl{animation:gl 5s steps(1) infinite}@keyframes gl{0%,92%,100%{transform:translate(0,0)}93%{transform:translate(-4px,1px)}95%{transform:translate(3px,-1px)}97%{transform:translate(-2px,0)}}"
            ".sh{animation:shm 3.4s ease-in-out infinite}@keyframes shm{50%{opacity:.35;transform:scaleX(.82)}}")


def clouds(rnd, color, op, n=5, w=1200, y0=30, y1=160):
    o = ""
    for _ in range(n):
        cx, cy, sc = rnd.randint(0, w), rnd.randint(y0, y1), rnd.uniform(.8, 1.5)
        o += (f'<g class="cl" style="animation-duration:{rnd.uniform(70, 120):.0f}s;animation-delay:-{rnd.uniform(0, 100):.0f}s"><g transform="translate({cx - 500} {cy}) scale({sc:.2f})" opacity="{op}">'
              f'<ellipse cx="0" cy="0" rx="40" ry="11" fill="{color}"/><ellipse cx="-16" cy="-8" rx="19" ry="12" fill="{color}"/><ellipse cx="12" cy="-11" rx="24" ry="14" fill="{color}"/></g></g>')
    return o


def birds(rnd, color, n=3, y0=70):
    return "".join(f'<g class="bird" style="animation-duration:{rnd.uniform(18, 28):.0f}s;animation-delay:-{rnd.uniform(0, 24):.0f}s"><path d="M0,{y0 + i * 24} q4,-5 8,0 q4,-5 8,0" fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round"/></g>' for i in range(n))


def hero(theme, P):
    if theme == "lagoon" and P.get("cycle"):
        return hero_cycle(P)
    rnd = random.Random(11); a = P["a"]; W, H = 1200, 420
    defs = lingrad("sky", [(i / (len(P["sky"]) - 1), c, 1) for i, c in enumerate(P["sky"])], vertical=True)
    defs += (f'<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="70" y1="0" x2="720" y2="0">'
             f'<stop offset="0" stop-color="{a[0]}"/><stop offset=".5" stop-color="{a[1]}"/><stop offset="1" stop-color="{a[2]}"/></linearGradient>')
    defs += f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="26"/></clipPath>'
    art, css_extra = "", ""
    nm_fill = "url(#nm)"
    if theme == "lagoon":
        defs += '<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fde68a" stop-opacity=".9"/><stop offset="1" stop-color="#fde68a" stop-opacity="0"/></radialGradient>'
        art += '<circle cx="1000" cy="80" r="170" fill="url(#sun)"/><circle cx="1000" cy="80" r="42" fill="#fff4b8"/>'
        art += '<g class="spin" style="transform-origin:1000px 80px">' + "".join(f'<line x1="1000" y1="22" x2="1000" y2="6" stroke="#ffe08a" stroke-width="3.5" stroke-linecap="round" transform="rotate({k} 1000 80)"/>' for k in range(0, 360, 30)) + '</g>'
        art += clouds(rnd, "#ffffff", .9, 6, y0=28, y1=190) + birds(rnd, "#2b4a52")
        wv, wc = waves(372, [("#5fd0c8", .55), ("#2fb8b0", .6), ("#14a39c", .75)], W, H, 10)
        art += wv + f'<rect x="0" y="412" width="{W}" height="8" fill="#0e8f8a"/>'; css_extra = wc
    elif theme == "sunset":
        defs += '<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff9f68" stop-opacity=".95"/><stop offset="1" stop-color="#ff9f68" stop-opacity="0"/></radialGradient>'
        for _ in range(60):
            art += f'<circle class="twk" cx="{rnd.randint(10, W - 10)}" cy="{rnd.randint(6, 220)}" r="{rnd.choice([.8, 1, 1.4])}" fill="#fff" style="animation-delay:{rnd.uniform(0, 3):.1f}s"/>'
        art += '<circle class="glow" cx="640" cy="372" r="230" fill="url(#sun)"/><circle cx="640" cy="372" r="82" fill="#ffd59a"/>'
        art += clouds(rnd, "#ffc2b0", .3, 4, y0=40, y1=200) + birds(rnd, "#2a1a4a")
        art += f'<rect x="0" y="372" width="{W}" height="{H - 372}" fill="#1b1440"/>'
        for k in range(7):
            art += f'<rect class="sh" x="{640 - (70 - k * 8)}" y="{380 + k * 6}" width="{(70 - k * 8) * 2}" height="2.4" rx="1.2" fill="#ffb98a" opacity=".8" style="animation-delay:{k * .35}s;transform-origin:640px 0"/>'
        wv, wc = waves(368, [("#3a2a66", .75), ("#271b4d", .9)], W, H, 8); art += wv; css_extra = wc
    elif theme == "neon":
        defs += '<linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff2bd6" stop-opacity="0"/><stop offset="1" stop-color="#ff2bd6" stop-opacity=".55"/></linearGradient>'
        for _ in range(50):
            art += f'<circle class="twk" cx="{rnd.randint(10, W - 10)}" cy="{rnd.randint(6, 250)}" r="{rnd.choice([.7, 1, 1.3])}" fill="#bfefff" style="animation-delay:{rnd.uniform(0, 3):.1f}s"/>'
        art += f'<rect x="0" y="372" width="{W}" height="48" fill="url(#gr)"/>'
        for k in range(-14, 15):
            art += f'<line x1="600" y1="300" x2="{600 + k * 120}" y2="{H}" stroke="#ff2bd6" stroke-opacity=".35" stroke-width="1"/>'
        for k in range(9):
            yy = 300 + (k / 8) ** 2 * 120
            art += f'<line class="twk" x1="0" y1="{yy:.1f}" x2="{W}" y2="{yy:.1f}" stroke="#00e5ff" stroke-opacity=".45" style="animation-delay:{k * .25:.2f}s"/>'
        for (x0, y0, dx, dy) in [(24, 24, 1, 1), (W - 24, 24, -1, 1), (24, H - 24, 1, -1), (W - 24, H - 24, -1, -1)]:
            art += f'<path d="M{x0},{y0 + dy * 26} V{y0} H{x0 + dx * 26}" fill="none" stroke="#00e5ff" stroke-width="2"/>'
        art += '<rect class="scan" x="0" y="0" width="1200" height="2" fill="#00e5ff" opacity=".18"/>'
        art += f'<text class="m" x="70" y="{H - 28}" font-size="11" fill="#4a6b8c" letter-spacing="3">SYS.ONLINE · NODE 01 · UPLINK STABLE</text>'
        nm_fill = "url(#nm)"
    else:  # holo
        defs += "".join(f'<radialGradient id="ob{i}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{c}" stop-opacity=".6"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for i, c in enumerate(["#8fd0ff", "#c9a8ff", "#ffa8ec"]))
        art += '<circle class="fl" cx="180" cy="330" r="230" fill="url(#ob0)"/><circle class="fl" style="animation-delay:-3s" cx="700" cy="60" r="200" fill="url(#ob1)"/><circle class="fl" style="animation-delay:-5s" cx="1080" cy="330" r="260" fill="url(#ob2)"/>'
        art += '<g stroke="#8b7bff" stroke-opacity=".10">' + "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}"/>' for x in range(0, W, 60)) + "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in range(0, H, 60)) + '</g>'
        art += '<g fill="none" stroke="#8b7bff" stroke-opacity=".35"><circle class="spin" cx="935" cy="210" r="190" stroke-dasharray="4 9" style="transform-origin:935px 210px"/><circle class="spin2" cx="935" cy="210" r="225" stroke-dasharray="1 10" style="transform-origin:935px 210px"/></g>'
        for _ in range(40):
            art += f'<circle class="twk" cx="{rnd.randint(10, W - 10)}" cy="{rnd.randint(6, H - 6)}" r="1.2" fill="#8b7bff" style="animation-delay:{rnd.uniform(0, 3):.1f}s"/>'
    bg = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    # text column
    t = f'<circle class="dotb" cx="78" cy="62" r="5" fill="{a[3]}"/><text class="m" x="94" y="67" font-size="13" fill="{a[3]}" letter-spacing="2">{E(CONTENT["chip"])}</text>'
    t += f'<text x="70" y="152" font-size="30" fill="{P["muted"]}">{E(CONTENT["hi"])}</text>'
    if theme == "neon":
        t += f'<g class="gl"><text x="71.5" y="242.5" font-size="92" font-weight="800" fill="#ff2bd6" opacity=".55">{E(CONTENT["name"])}</text><text x="68.5" y="241.5" font-size="92" font-weight="800" fill="#00e5ff" opacity=".55">{E(CONTENT["name"])}</text></g>'
    t += f'<text x="70" y="242" font-size="92" font-weight="800" fill="{nm_fill}" letter-spacing="-2">{E(CONTENT["name"])}</text>'
    t += f'<text x="70" y="294" font-size="17" fill="{P["text2"]}">{E(CONTENT["sub"])}</text>'
    for i, ln in enumerate(CONTENT["typing"]):
        t += f'<text class="m ty" x="70" y="342" font-size="17" fill="{P["text"]}" style="animation-delay:{i * 4}s">{E(ln)}<tspan class="cur" fill="{a[0]}">▌</tspan></text>'
    # panel
    px, py, pw, ph = 748, 56, 392, 308
    c = P["panel"][0]
    t += f'<g class="fl"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="20" fill="{c}" fill-opacity="{min(.94, P["glass"] + .08)}" stroke="{P["border"]}"/>'
    for i, col in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        t += f'<circle cx="{px + 26 + i * 20}" cy="{py + 26}" r="5.5" fill="{col}"/>'
    t += slides(P, px, py, pw, ph) + '</g>'
    border = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="none" stroke="{P["border"]}" stroke-opacity=".8"/>'
    body = f'<g clip-path="url(#cp)">{bg}{art}{t}</g>{border}'
    return doc(W, H, defs, HERO_CSS + css_extra, body, "Shriya Patil: AI and ML developer. Rotating project showcase: VIGIL, Multilingual LLM Safety Benchmark, ModelForge, Sepolia Sentiment API")


# ---------------------------------------------------------------------------------------------- footer
def footer(theme, P):
    if theme == "lagoon" and P.get("cycle"):
        return footer_cycle(P)
    W, H = 1200, 190; rnd = random.Random(5); a = P["a"]
    defs = lingrad("sky", [(i / (len(P["sky"]) - 1), c, 1) for i, c in enumerate(P["sky"])], vertical=True) + f'<clipPath id="fc"><rect width="{W}" height="{H}" rx="26"/></clipPath>'
    art, css = "", ""
    if theme == "lagoon":
        art += clouds(rnd, "#fff", .85, 3, W, 14, 60)
        art += palm(70, 175, 120, 18, "#8a6a45", "#2fa66a") + palm(130, 180, 84, -10, "#8a6a45", "#3cb878") + palm(1130, 178, 118, -20, "#8a6a45", "#2fa66a")
        wv, css = waves(146, [("#5fd0c8", .6), ("#2fb8b0", .7), ("#14a39c", .85)], W, H, 8); art += wv
    elif theme == "sunset":
        defs += '<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff9f68" stop-opacity=".9"/><stop offset="1" stop-color="#ff9f68" stop-opacity="0"/></radialGradient>'
        art += '<circle class="glow" cx="600" cy="150" r="170" fill="url(#sun)"/><circle cx="600" cy="150" r="52" fill="#ffd59a"/>' + birds(rnd, "#2a1a4a", 2, 30)
        wv, css = waves(148, [("#3a2a66", .8), ("#271b4d", .92)], W, H, 8); art += wv
    elif theme == "neon":
        defs += '<linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff2bd6" stop-opacity="0"/><stop offset="1" stop-color="#ff2bd6" stop-opacity=".5"/></linearGradient>'
        art += f'<rect x="0" y="120" width="{W}" height="70" fill="url(#gr)"/>'
        for k in range(-14, 15):
            art += f'<line x1="600" y1="110" x2="{600 + k * 110}" y2="{H}" stroke="#ff2bd6" stroke-opacity=".35"/>'
        for k in range(6):
            art += f'<line class="twk" x1="0" y1="{110 + (k / 5) ** 2 * 80:.1f}" x2="{W}" y2="{110 + (k / 5) ** 2 * 80:.1f}" stroke="#00e5ff" stroke-opacity=".5" style="animation-delay:{k * .3}s"/>'
    else:
        wv, css = waves(140, [("#8fd0ff", .4), ("#c9a8ff", .45), ("#ffa8ec", .5)], W, H, 14, (9, 14, 20)); art += wv
    t = f'<text x="600" y="62" text-anchor="middle" font-size="26" font-weight="700" fill="{P["text"]}">{E(CONTENT["foot"][0])}</text>'
    t += f'<text class="m" x="600" y="92" text-anchor="middle" font-size="14" fill="{P["text2"]}">{E(CONTENT["foot"][1])}</text>'
    body = f'<g clip-path="url(#fc)"><rect width="{W}" height="{H}" fill="url(#sky)"/>{art}{t}</g><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="none" stroke="{P["border"]}" stroke-opacity=".8"/>'
    return doc(W, H, defs, HERO_CSS + css, body, CONTENT["foot"][0])



# ---------------------------------------------------------------------------------------------- day/night hero + footer (lagoon)
def _night_name_defs(a, N):
    return (f'<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="70" y1="0" x2="720" y2="0"><stop offset="0" stop-color="{a[0]}"/><stop offset=".5" stop-color="{a[1]}"/><stop offset="1" stop-color="{a[2]}"/></linearGradient>'
            f'<linearGradient id="nmn" gradientUnits="userSpaceOnUse" x1="70" y1="0" x2="720" y2="0"><stop offset="0" stop-color="{N["a"][0]}"/><stop offset=".5" stop-color="{N["a"][1]}"/><stop offset="1" stop-color="{N["a"][2]}"/></linearGradient>')


def hero_cycle(P):
    rnd = random.Random(11); a = P["a"]; N = P["night"]; W, H = 1200, 420; SX, SY = 640, 100
    defs = lingrad("sky", [(i / 2, c, 1) for i, c in enumerate(P["sky"])], vertical=True) + SKY_DEFS() + _night_name_defs(a, N) + f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="26"/></clipPath>'
    art = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + clouds(rnd, "#fdffff", .9, 6, y0=28, y1=190) + birds(rnd, "#2b4a52")
    art += (f'<rect class="duskO" width="{W}" height="{H}" fill="url(#duskG)"/>' + sun_g(SX, SY, 42, 170)
            + f'<rect class="nightO" width="{W}" height="{H}" fill="url(#nightG)"/>' + stars_g(rnd, W, 250, 60, 1000, 22) + moon_g(SX, SY, 38))
    wv, wc = waves(372, [("#5fd0c8", .55), ("#2fb8b0", .6), ("#14a39c", .75)], W, H, 10)
    art += f'<rect x="0" y="370" width="{W}" height="{H - 370}" fill="#2fb8b0"/>' + wv + f'<rect x="0" y="412" width="{W}" height="8" fill="#0e8f8a"/>'
    art += f'<rect class="tintC" x="0" y="360" width="{W}" height="{H - 360}" fill="#061a3c"/>'
    art += '<g class="starsC">' + "".join(f'<rect class="sh" x="{SX - (64 - k * 9)}" y="{380 + k * 6}" width="{(64 - k * 9) * 2}" height="2.4" rx="1.2" fill="#dbe8ff" style="animation-delay:{k * .35:.2f}s;transform-origin:{SX}px 0"/>' for k in range(6)) + '</g>'
    t = f'<circle class="dotb" cx="78" cy="62" r="5" fill="{a[3]}"/><text class="m" x="94" y="67" font-size="13" fill="{a[3]}" letter-spacing="2">{E(CONTENT["chip"])}</text>'
    t += f'<text x="70" y="152" font-size="30" fill="{P["muted"]}">{E(CONTENT["hi"])}</text>'
    nm = E(CONTENT["name"])
    t += (f'<g class="nmD"><text x="70" y="242" font-size="92" font-weight="800" fill="url(#nm)" letter-spacing="-2">{nm}</text></g>'
          f'<g class="nmN"><text x="70" y="242" font-size="92" font-weight="800" fill="url(#nmn)" letter-spacing="-2">{nm}</text></g>')
    t += f'<text x="70" y="294" font-size="17" fill="{P["text2"]}">{E(CONTENT["sub"])}</text>'
    t += f'<g fill="{P["text"]}">' + "".join(f'<text class="m ty" x="70" y="342" font-size="17" style="animation-delay:{i * 4}s">{E(ln)}<tspan class="cur" fill="{a[0]}">▌</tspan></text>' for i, ln in enumerate(CONTENT["typing"])) + '</g>'
    px, py, pw, ph = 748, 56, 392, 308
    t += f'<g class="fl"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="20" fill="{P["panel"][0]}" fill-opacity="{min(.94, P["glass"] + .08)}" stroke="{P["border"]}"/>'
    for i, col in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        t += f'<circle cx="{px + 26 + i * 20}" cy="{py + 26}" r="5.5" fill="{col}"/>'
    t += slides(P, px, py, pw, ph) + '</g>'
    border = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="none" stroke="{P["border"]}" stroke-opacity=".8"/>'
    return doc(W, H, defs, HERO_CSS + sky_css(110, 320, .6) + wc, f'<g clip-path="url(#cp)">{art}{t}</g>{border}',
               "Shriya Patil: AI and ML developer. Rotating project showcase: VIGIL, Multilingual LLM Safety Benchmark, ModelForge, Sepolia Sentiment API")


def footer_cycle(P):
    W, H = 1200, 190; rnd = random.Random(5)
    defs = lingrad("sky", [(i / 2, c, 1) for i, c in enumerate(P["sky"])], vertical=True) + SKY_DEFS() + f'<clipPath id="fc"><rect width="{W}" height="{H}" rx="26"/></clipPath>'
    art = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + clouds(rnd, "#fdffff", .85, 3, W, 14, 60)
    art += (f'<rect class="duskO" width="{W}" height="{H}" fill="url(#duskG)"/>' + sun_g(1040, 44, 20, 90)
            + f'<rect class="nightO" width="{W}" height="{H}" fill="url(#nightG)"/>' + stars_g(rnd, W, 110, 40, 900, 12) + moon_g(1040, 44, 19))
    art += f'<rect x="0" y="150" width="{W}" height="{H - 150}" fill="#2fb8b0"/>'
    art += palm(70, 175, 120, 18, "#8a6a45", "#2fa66a") + palm(130, 180, 84, -10, "#8a6a45", "#3cb878") + palm(1130, 178, 118, -20, "#8a6a45", "#2fa66a")
    wv, wc = waves(146, [("#5fd0c8", .6), ("#2fb8b0", .7), ("#14a39c", .85)], W, H, 8)
    art += wv + f'<rect class="tintC" width="{W}" height="{H}" fill="#061a3c"/>'
    t = f'<text x="600" y="62" text-anchor="middle" font-size="26" font-weight="700" fill="{P["text"]}">{E(CONTENT["foot"][0])}</text>'
    t += f'<text class="m" x="600" y="92" text-anchor="middle" font-size="14" fill="{P["text2"]}">{E(CONTENT["foot"][1])}</text>'
    body = f'<g clip-path="url(#fc)">{art}{t}</g><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="none" stroke="{P["border"]}" stroke-opacity=".8"/>'
    return doc(W, H, defs, HERO_CSS + sky_css(30, 140, .4) + wc, body, CONTENT["foot"][0])


# ---------------------------------------------------------------------------------------------- new card layouts
PLANE = "M-10,0 L-2,-2 L-6,-9 L-3,-9 L4,-3 L9,-4 Q11,-4 11,0 Q11,4 9,4 L4,3 L-3,9 L-6,9 L-2,2 Z"


def card_pass(P, kicker, tag, title, lines, tech, ci, idx=0):
    """A boarding pass: colour band on top, project on the left, perforated stub with a flying plane and barcode."""
    w, h = 1000, 184; ac, ac2 = P["a"][ci], P["a"][(ci + 1) % 5]; xn, r = 760, 11
    shape = (f"M23,1 H{xn - r} A{r},{r} 0 0 0 {xn + r},1 H977 Q999,1 999,23 V{h - 23} Q999,{h - 1} 977,{h - 1} H{xn + r} A{r},{r} 0 0 0 {xn - r},{h - 1} H23 Q1,{h - 1} 1,{h - 23} V23 Q1,1 23,1 Z")
    defs = (f'<clipPath id="pc"><path d="{shape}"/></clipPath>' + lingrad("t", [(0, ac, 1), (1, ac2, 1)])
            + f'<linearGradient id="w" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ac}" stop-opacity=".14"/><stop offset="1" stop-color="{ac}" stop-opacity="0"/></linearGradient>'
            + f'<linearGradient id="shg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity="{.10 if P["dark"] else .55}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    css = (f".shine{{animation:sh 8s ease-in-out infinite;animation-delay:-{idx * 2}s}}@keyframes sh{{0%{{transform:translateX(0)}}45%,100%{{transform:translateX(1260px)}}}}"
           ".scn{animation:sc 3.4s ease-in-out infinite alternate}@keyframes sc{from{transform:translateX(0)}to{transform:translateX(150px)}}"
           ".bl{animation:b 2.4s ease-in-out infinite}@keyframes b{50%{opacity:.3}}")
    body = f'<path d="{shape}" fill="{P["panel"][0]}" stroke="{P["border"]}" stroke-opacity=".9"/><g clip-path="url(#pc)">'
    body += f'<rect width="{w}" height="{h}" fill="url(#w)"/><rect width="{w}" height="34" fill="url(#t)"/>'
    body += f'<text class="m" x="28" y="22.5" font-size="12" fill="#fff" letter-spacing="2">{E(kicker)}</text>'
    body += f'<text class="m" x="{w - 28}" y="22.5" text-anchor="end" font-size="12" fill="#fff" fill-opacity=".92" letter-spacing="2">BOARDING PASS · {idx + 1:02d}</text>'
    body += f'<text class="m" x="28" y="58" font-size="10" fill="{P["muted"]}" letter-spacing="2">PROJECT</text>'
    body += f'<text x="28" y="88" font-size="{28 if len(title) < 22 else 25}" font-weight="800" fill="{P["text"]}">{E(title)}</text>'
    for i, ln in enumerate(textwrap.wrap(" ".join(lines), 88)[:2]):
        body += f'<text x="28" y="{111 + i * 20}" font-size="14.5" fill="{P["text2"]}">{E(ln)}</text>'
    body += chips(P, tech, 28, 146, ac)
    body += f'<line x1="{xn}" y1="22" x2="{xn}" y2="{h - 22}" stroke="{P["border"]}" stroke-opacity=".9" stroke-dasharray="4 6"/>'
    body += f'<text class="m" x="790" y="58" font-size="10" fill="{P["muted"]}" letter-spacing="2">TYPE</text><text x="790" y="86" font-size="21" font-weight="800" fill="{ac}">{E(tag)}</text>'
    path = "M792,128 Q880,98 968,128"
    body += (f'<path d="{path}" fill="none" stroke="{ac}" stroke-opacity=".6" stroke-width="1.6" stroke-dasharray="2 5" stroke-linecap="round"/>'
             f'<circle cx="792" cy="128" r="3.5" fill="{ac}"/><circle class="bl" cx="968" cy="128" r="3.5" fill="{ac}"/>'
             f'<g fill="{ac}"><path d="{PLANE}"/><animateMotion dur="5s" begin="-{idx * 1.3:.1f}s" repeatCount="indefinite" rotate="auto" path="{path}"/></g>')
    br, x, bars = random.Random(idx * 7 + 3), 792.0, ""
    while x < 964:
        bw = br.choice([1.5, 1.5, 2.5, 3.5]); bars += f'<rect x="{x:.1f}" y="144" width="{bw}" height="26" fill="{P["text"]}"/>'; x += bw + br.choice([1.5, 2.5, 3])
    body += bars + f'<g class="scn"><rect x="788" y="140" width="18" height="34" rx="3" fill="{ac}" fill-opacity=".3"/></g>'
    body += f'<g class="shine"><rect x="-200" y="0" width="110" height="{h}" transform="skewX(-18)" fill="url(#shg)"/></g></g>'
    return doc(w, h + 12, defs, css, body, f"{title}: {' '.join(lines)}")


def postcard(P, kicker, title, lines, cta, ci, idx=0):
    """A postcard with an airmail border, a stamp and a postmark; sways a little."""
    w, h = 300, 184; ac, ac2 = P["a"][ci], P["a"][(ci + 2) % 5]; x0, y0, cw, ch = 10, 12, 280, 160
    sx, sy = x0 + cw - 22 - 38, y0 + 14
    css = (".pc{transform-box:fill-box;transform-origin:50% 50%;animation:pcs 7s ease-in-out infinite alternate}@keyframes pcs{from{transform:rotate(-1.4deg)}to{transform:rotate(1.4deg)}}"
           ".shine{animation:sh 8s ease-in-out infinite}@keyframes sh{0%{transform:translateX(0)}45%,100%{transform:translateX(420px)}}")
    defs = (f'<clipPath id="pk"><rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" rx="10"/></clipPath>'
            f'<linearGradient id="shg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity="{.10 if P["dark"] else .55}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    b = f'<g class="pc" style="animation-delay:-{idx * 2.3:.1f}s;animation-direction:{"alternate" if idx % 2 == 0 else "alternate-reverse"}">'
    b += f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" rx="10" fill="{P["panel"][0]}" stroke="{P["border"]}" stroke-opacity=".9"/>'
    for col, off in ((ac, 0), (ac2, 14)):
        b += f'<rect x="{x0 + 6}" y="{y0 + 6}" width="{cw - 12}" height="{ch - 12}" rx="6" fill="none" stroke="{col}" stroke-width="3.2" stroke-dasharray="14 14" stroke-dashoffset="{off}" stroke-opacity=".85"/>'
    b += f'<text class="m" x="{x0 + 22}" y="{y0 + 38}" font-size="10" fill="{ac}" letter-spacing="1.6">{E(kicker)}</text>'
    b += f'<text x="{x0 + 22}" y="{y0 + 62}" font-size="17.5" font-weight="800" fill="{P["text"]}">{E(title)}</text>'
    for i, ln in enumerate(lines):
        b += f'<text x="{x0 + 22}" y="{y0 + 86 + i * 18}" font-size="12.5" fill="{P["text2"]}">{E(ln)}</text>'
    for i, wd in enumerate((120, 84)):
        b += f'<line x1="{x0 + 22}" y1="{y0 + 126 + i * 15}" x2="{x0 + 22 + wd}" y2="{y0 + 126 + i * 15}" stroke="{P["border"]}" stroke-opacity=".9" stroke-width="1.4" stroke-linecap="round"/>'
    # stamp
    b += f'<rect x="{sx}" y="{sy}" width="38" height="44" rx="2" fill="{ac}" fill-opacity=".14" stroke="{ac}" stroke-width="2" stroke-dasharray="3 2.4"/>'
    ic = idx % 3
    if ic == 0:
        b += f'<circle cx="{sx + 19}" cy="{sy + 22}" r="6" fill="{ac}"/>' + "".join(f'<line x1="{sx + 19}" y1="{sy + 11}" x2="{sx + 19}" y2="{sy + 7}" stroke="{ac}" stroke-width="2" stroke-linecap="round" transform="rotate({k} {sx + 19} {sy + 22})"/>' for k in range(0, 360, 45))
    elif ic == 1:
        b += "".join(f'<path d="M{sx + 7},{sy + 16 + k * 8} q3.5,-5 7,0 t7,0 t7,0" fill="none" stroke="{ac}" stroke-width="2" stroke-linecap="round"/>' for k in range(3))
    else:
        b += (f'<path d="M{sx + 19},{sy + 8} V{sy + 29} H{sx + 8} Z" fill="{ac}"/><path d="M{sx + 21},{sy + 13} V{sy + 29} H{sx + 30} Z" fill="{ac}" fill-opacity=".6"/>'
              f'<path d="M{sx + 6},{sy + 32} H{sx + 32} L{sx + 28},{sy + 38} H{sx + 10} Z" fill="{ac}"/>')
    b += f'<g fill="none" stroke="{P["muted"]}" stroke-opacity=".7" stroke-width="1.3"><circle cx="{sx + 2}" cy="{sy + 6}" r="15"/><circle cx="{sx + 2}" cy="{sy + 6}" r="10.5"/></g>'
    if cta:
        pw = len(cta) * 8 + 26
        b += f'<rect x="{x0 + cw - 22 - pw}" y="{y0 + ch - 46}" width="{pw}" height="24" rx="12" fill="{ac}" fill-opacity=".16" stroke="{ac}" stroke-opacity=".5"/><text class="m" x="{x0 + cw - 22 - pw / 2}" y="{y0 + ch - 30}" text-anchor="middle" font-size="11" font-weight="700" fill="{ac}">{E(cta)}</text>'
    b += f'<g clip-path="url(#pk)"><g class="shine"><rect x="-200" y="0" width="90" height="{h}" transform="skewX(-18)" fill="url(#shg)"/></g></g></g>'
    return doc(w, h, defs, css, b, f"{title}: {' '.join(lines)}")


def stack_tags(P):
    """Toolkit as luggage tags, two per row, pills wrap inside each tag."""
    rows = CONTENT["stack"]; colw, gap, pad, fw = 488, 24, 62, 7.8

    def flow(items, avail):
        lines, cur, x = [], [], 0.0
        for t in items:
            pw = len(t) * fw + 42
            if cur and x + pw > avail:
                lines.append(cur); cur, x = [], 0.0
            cur.append((t, x, pw)); x += pw + 8
        return lines + [cur]
    groups = [rows[i:i + 2] for i in range(0, len(rows), 2)]
    css = ".pill{animation:fi .5s ease backwards,fl 5s ease-in-out infinite}@keyframes fi{from{opacity:0;transform:translateY(6px)}}@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}.dot{animation:dp 2.8s ease-in-out infinite}@keyframes dp{50%{opacity:.35}}"
    body, y, n = "", 6, 0
    for grp in groups:
        full = len(grp) == 1; tw_ = 1000 - 2 if full else colw
        lay = [flow(it, tw_ - pad - 20) for _, _, it in grp]
        rh = max(52 + len(l) * 38 + 6 for l in lay)
        for gi, ((label, ci, items), lines) in enumerate(zip(grp, lay)):
            ac = P["a"][ci]; x = 1 + gi * (colw + gap); h = rh; w = tw_
            hx, hy = x + 30, y + h / 2
            d = (f"M{x + 23},{y + 1} H{x + w - 18} Q{x + w - 1},{y + 1} {x + w - 1},{y + 18} V{y + h - 18} Q{x + w - 1},{y + h - 1} {x + w - 18},{y + h - 1} H{x + 23} L{x + 1},{y + h - 23} V{y + 23} Z"
                 f" M{hx - 8},{hy} a8,8 0 1 0 16,0 a8,8 0 1 0 -16,0 Z")
            body += f'<path d="{d}" fill-rule="evenodd" fill="{P["panel"][0]}" stroke="{P["border"]}" stroke-opacity=".9"/><path d="{d}" fill-rule="evenodd" fill="{ac}" fill-opacity=".06"/>'
            body += f'<circle cx="{hx}" cy="{hy}" r="14" fill="none" stroke="{ac}" stroke-opacity=".5" stroke-dasharray="2 3"/>'
            body += f'<text class="m" x="{x + pad}" y="{y + 31}" font-size="13" fill="{ac}" letter-spacing="1.4">{E(label)}</text>'
            for li, ln in enumerate(lines):
                for t, px, pw in ln:
                    n += 1; py = y + 46 + li * 38
                    body += (f'<g class="pill" style="animation-delay:{n * .03:.2f}s,{(n % 9) * .45:.2f}s"><rect x="{x + pad + px:.1f}" y="{py}" width="{pw:.1f}" height="30" rx="15" fill="{ac}" fill-opacity=".10" stroke="{ac}" stroke-opacity=".45"/>'
                             f'<circle class="dot" cx="{x + pad + px + 16:.1f}" cy="{py + 15}" r="3.8" fill="{ac}"/><text class="m" x="{x + pad + px + 28:.1f}" y="{py + 19.5}" font-size="13" fill="{P["text"]}">{E(t)}</text></g>')
        y += rh + 14
    return doc(1000, y - 8, "", css, body, "Toolkit: " + ", ".join(t for _, _, it in rows for t in it))


# ---------------------------------------------------------------------------------------------- main
def build(theme, cycle=True, layout="pass"):
    global CYC
    P = dict(THEMES[theme])
    if not cycle:
        P["cycle"] = False
    CYC = cycle_css(P)
    stk = stack_tags if layout == "pass" else stack
    out = {"hero": hero(theme, P), "now": now(P), "stack": stk(P), "footer": footer(theme, P)}
    for fn, num, title in CONTENT["headers"]:
        out[fn] = header(P, num, title)
    for i, (fn, k, t, ti, ln, tech, ci) in enumerate(CONTENT["cards"]):
        out[fn] = card_pass(P, k, t, ti, ln, tech, ci, i) if layout == "pass" else card(P, k, t, ti, ln, tech, ci)
    for i, (fn, k, ti, ln, cta, ci) in enumerate(CONTENT["minis"]):
        out[fn] = postcard(P, k, ti, ln, cta, ci, i) if layout == "pass" else mini(P, k, ti, ln, cta, ci)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", choices=list(THEMES), required=True)
    ap.add_argument("--out", default="assets")
    ap.add_argument("--no-cycle", action="store_true", help="lagoon: no day-to-night loop")
    ap.add_argument("--layout", choices=["pass", "grid"], default="pass", help="pass = boarding passes + postcards + luggage tags (README uses full-width cards); grid = the earlier 2x2 cards")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for name, svg in build(a.theme, not a.no_cycle, a.layout).items():
        with open(os.path.join(a.out, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)
    print(f"wrote theme '{a.theme}' to {a.out}/ (city.svg comes from gen_city.py --theme {a.theme})")
