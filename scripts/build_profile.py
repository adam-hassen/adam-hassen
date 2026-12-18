"""Génère les visuels du profil GitHub dans assets/ (variante claire et sombre de chacun).

Tout est dessiné à 880 px de large, la largeur réelle d'un README sur GitHub :
le texte s'affiche à sa vraie taille au lieu d'être réduit.
Usage : python scripts/build_profile.py
"""
import html
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from theme import write_pair  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
W = 880
e = html.escape

TOKENS = """
:root{--card:#FFFFFF;--line:#E1E6EF;--soft:#F5F7FB;--ink:#0F172A;--body:#3B4563;--muted:#6B7592;
--acc:#2F5BEA;--acc2:#0E9F8F;--ok:#12A150;--wash:#EEF2FF}
@media (prefers-color-scheme:dark){:root{--card:#0F1626;--line:#232C42;--soft:#151D31;--ink:#EEF2FB;--body:#B6BED4;
--muted:#8790AA;--acc:#7C9CFF;--acc2:#3CCFBE;--ok:#3DDC84;--wash:#152046}}
"""

BASE = f"""
.card{{fill:var(--card);stroke:var(--line)}}
.h1{{fill:var(--ink);font:700 44px {SANS};letter-spacing:-1px}}
.h2{{fill:var(--ink);font:650 22px {SANS};letter-spacing:-.2px}}
.h3{{fill:var(--ink);font:650 16px {SANS}}}
.lead{{fill:var(--acc);font:600 19px {SANS}}}
.body{{fill:var(--body);font:400 15.5px {SANS}}}
.small{{fill:var(--muted);font:400 13.5px {SANS}}}
.kick{{fill:var(--acc);font:600 13.5px {SANS}}}
.mono{{fill:var(--acc);font:600 13px {MONO}}}
.num{{fill:var(--ink);font:700 28px {SANS};letter-spacing:-.6px;font-variant-numeric:tabular-nums}}
.in{{opacity:0;animation:in .7s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes in{{from{{opacity:0;transform:translateY(5px)}}to{{opacity:1;transform:none}}}}
@keyframes show{{to{{opacity:1}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes pulse{{0%{{transform:scale(1);opacity:.8}}100%{{transform:scale(3.2);opacity:0}}}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 2.2s ease-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important;stroke-dashoffset:0!important;transform:none!important}}.pulse{{opacity:0!important}}}}
"""


def svg(w, h, body, label, css="", defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{e(label)}"><defs>{defs}</defs><style>{TOKENS}{BASE}{css}</style>{body}</svg>')


def write(name, content):
    write_pair(OUT, name, content)


def text_w(s, size):
    return sum(size * (0.66 if c.isupper() else 0.54) for c in s)


def wrap(t, n):
    words, lines, cur = t.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def smooth(pts):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def frame(h, rx=16):
    return f'<rect class="card" x=".5" y=".5" width="{W-1}" height="{h-1}" rx="{rx}"/>'


# ─────────────────────────────── BANNIÈRE ───────────────────────────────
def header():
    H = 280
    gx0, gx1, gy0, gy1 = 560, 840, 70, 190
    rnd = random.Random(11)
    v, vals = 0.0, []
    for i in range(48):
        v += rnd.gauss(0.08, 0.5)
        vals.append(v + 1.5 * math.sin(i / 5.5))
    k = 34
    hist = vals[:k]
    slope = abs(hist[-1] - hist[-8]) / 7 + .15
    nf = len(vals) - k + 1
    fc = [hist[-1] + slope * i * .85 for i in range(nf)]
    band = [.3 + .3 * i for i in range(nf)]
    lo = min(min(hist), min(a - b for a, b in zip(fc, band))) - .6
    hi = max(max(hist), max(a + b for a, b in zip(fc, band))) + .6
    n = len(vals)
    P = lambda arr, s: [(gx0 + (gx1 - gx0) * (s + i) / (n - 1), gy1 - (gy1 - gy0) * (a - lo) / (hi - lo)) for i, a in enumerate(arr)]
    ph, pf = P(hist, 0), P(fc, k - 1)
    up, dn = P([a + b for a, b in zip(fc, band)], k - 1), P([a - b for a, b in zip(fc, band)], k - 1)
    dh, df = smooth(ph), smooth(pf)
    dband = smooth(up) + " L" + smooth(list(reversed(dn)))[1:] + " Z"
    area = dh + f" L{ph[-1][0]:.1f},{gy1} L{ph[0][0]:.1f},{gy1} Z"
    sx = ph[-1][0]
    ex, ey = pf[-1]
    grid = "".join(f'<line x1="{gx0}" x2="{gx1}" y1="{gy0 + (gy1-gy0)*i/2:.0f}" y2="{gy0 + (gy1-gy0)*i/2:.0f}" stroke="var(--line)"/>' for i in range(3))
    facts = [("loc", "Le Mans, France"), ("ok", "Disponible en mars 2027"), ("lang", "Français, anglais, arabe")]
    icons = {
        "loc": '<path d="M0-7a5 5 0 0 1 5 5c0 4-5 9-5 9s-5-5-5-9a5 5 0 0 1 5-5z" fill="none" stroke="var(--muted)" stroke-width="1.5"/><circle cy="-2" r="1.7" fill="var(--muted)"/>',
        "ok": '<circle r="4" fill="var(--ok)"/><circle class="pulse" r="4" fill="none" stroke="var(--ok)" stroke-width="1.5"/>',
        "lang": '<circle r="6.5" fill="none" stroke="var(--muted)" stroke-width="1.5"/><path d="M-6.5 0h13M0-6.5c3 3.5 3 9.5 0 13M0-6.5c-3 3.5-3 9.5 0 13" fill="none" stroke="var(--muted)" stroke-width="1.2"/>',
    }
    fx, row = 40, []
    for i, (ic, t) in enumerate(facts):
        row.append(f'<g class="in" style="animation-delay:{.5 + i*.1:.1f}s"><g transform="translate({fx+7} 234)">{icons[ic]}</g>'
                   f'<text class="small" style="fill:var(--body)" x="{fx+22}" y="239">{e(t)}</text></g>')
        fx += text_w(t, 13.5) + 58
    defs = ('<linearGradient id="wash" x1="0" y1="0" x2="1" y2="0"><stop offset=".5" stop-color="var(--card)" stop-opacity="0"/>'
            '<stop offset="1" stop-color="var(--wash)"/></linearGradient>'
            '<linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--acc)" stop-opacity=".16"/><stop offset="1" stop-color="var(--acc)" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="cc"><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16"/></clipPath>')
    css = (".hist{fill:none;stroke:var(--acc);stroke-width:2.2;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:1;animation:draw 2.2s cubic-bezier(.45,0,.2,1) .3s forwards}"
           ".area{opacity:0;animation:show 1s ease-out 2.2s forwards}"
           ".fc{fill:none;stroke:var(--acc2);stroke-width:2;stroke-dasharray:5 6;opacity:0;animation:show .8s ease-out 2.5s forwards}"
           ".band{fill:var(--acc2);opacity:0;animation:band 1.2s ease-out 2.6s forwards}@keyframes band{to{opacity:.13}}"
           ".now{stroke:var(--muted);stroke-dasharray:2 4;opacity:0;animation:show .6s ease-out 2.3s forwards}"
           ".late{opacity:0;animation:show .5s ease-out 3s forwards}")
    body = [frame(H), f'<g clip-path="url(#cc)"><rect width="{W}" height="{H}" fill="url(#wash)"/></g>',
            '<text class="h1 in" x="40" y="88">Adam Hassen</text>',
            '<text class="lead in" style="animation-delay:.12s" x="41" y="124">Élève ingénieur en Data Science et IA</text>',
            '<text class="body in" style="animation-delay:.25s" x="41" y="162">Double diplôme ESPRIT (Tunis) et ENSIM (Le Mans).</text>',
            '<text class="body in" style="animation-delay:.3s" x="41" y="186">Stage de fin d\'études de 6 mois en Data et IA.</text>',
            f'<line x1="40" x2="{W-40}" y1="208" y2="208" stroke="var(--line)"/>',
            "".join(row), grid,
            f'<path class="area" d="{area}" fill="url(#fill)"/>', f'<path class="band" d="{dband}"/>',
            f'<line class="now" x1="{sx:.1f}" x2="{sx:.1f}" y1="{gy0-16}" y2="{gy1}"/>',
            f'<path class="hist" pathLength="1" d="{dh}"/>', f'<path class="fc" d="{df}"/>',
            f'<circle class="late" cx="{ex:.1f}" cy="{ey:.1f}" r="4.5" fill="var(--acc2)"/>',
            f'<text class="small in" style="animation-delay:2.4s" x="{sx-8:.1f}" y="{gy0-22}" text-anchor="end">historique</text>',
            f'<text class="small in" style="animation-delay:2.7s;fill:var(--acc2)" x="{sx+8:.1f}" y="{gy0-22}">prévision</text>']
    write("header.svg", svg(W, H, "".join(body), "Adam Hassen, élève ingénieur en Data Science et IA. Double diplôme ESPRIT et ENSIM. Stage de fin d'études de 6 mois en Data et IA, disponible en mars 2027.", css, defs))


# ─────────────────────── ASSURIA : schéma qui relie les trois dépôts ───────────────────────
def assuria():
    H = 470
    css = (".edge{fill:none;stroke:var(--line);stroke-width:1.6}"
           ".flow{fill:none;stroke:var(--acc);stroke-width:1.6;stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1s ease-out forwards}"
           ".box{fill:var(--card);stroke:var(--line)}.repo{fill:var(--soft);stroke:var(--acc);stroke-width:1.3}"
           ".pk{opacity:0;animation:show .3s ease-out 1.5s forwards}")
    b = [frame(H),
         '<g class="in"><text class="kick" x="32" y="44">Projet principal, ENSIM 5e année, en cours</text>'
         '<text class="h2" style="font-size:24px" x="32" y="78">AssurIA, IA générative pour l\'assurance</text>'
         '<text class="body" x="32" y="106">Trois services pour l\'assurance auto et moto en Europe, construits sur trois dépôts reliés.</text></g>']

    def box(x, y, w, h, title, sub, repo=None, d=0.0):
        s = f'<g class="in" style="animation-delay:{d:.2f}s"><rect class="{"repo" if repo else "box"}" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>'
        ty = y + 26
        if repo:
            s += f'<text class="mono" x="{x+14}" y="{ty}">{e(repo)}</text>'
            ty += 24
        s += f'<text class="h3" x="{x+14}" y="{ty}">{e(title)}</text>'
        for j, l in enumerate(sub):
            s += f'<text class="small" x="{x+14}" y="{ty + 22 + j*19}">{e(l)}</text>'
        return s + "</g>"

    # colonnes : sources | assuria-donnees | assuria-projet | services
    b.append(box(32, 150, 160, 140, "Sources", ["Fiches d'offres", "Sinistres, 6 pays", "Prix relevés"], d=.15))
    b.append(box(232, 160, 176, 120, "Collecte", ["nettoie et fusionne", "chaque lundi"], repo="assuria-donnees", d=.35))
    b.append(box(448, 160, 176, 120, "Données prêtes", ["par objectif,", "dans Neon Postgres"], repo="assuria-projet", d=.55))
    svc = [("Recommandation", "petit LLM fine-tuné"), ("Conseiller RAG", "cite la clause exacte"), ("Coût des sinistres", "ML contre LLM hybrides")]
    for i, (t, s) in enumerate(svc):
        b.append(box(664, 132 + i * 64, 184, 54, t, [], d=.75 + i * .1).replace("</g>", f'<text class="small" x="678" y="{132 + i*64 + 44}">{e(s)}</text></g>'))
    b.append('<g class="in" style="animation-delay:1.1s"><text class="mono" x="664" y="334">assuria-profil-slm</text>'
             '<text class="small" x="664" y="353">mon modèle fine-tuné</text></g>')

    def link(x1, y1, x2, y2, d, dur):
        mx = (x1 + x2) / 2
        p = f"M{x1},{y1} C{mx},{y1} {mx},{y2} {x2},{y2}"
        return (f'<path class="edge" d="{p}"/><path class="flow" pathLength="1" style="animation-delay:{d:.2f}s" d="{p}"/>'
                f'<circle class="pk" r="3" fill="var(--acc2)"><animateMotion dur="{dur}s" begin="{d+.8:.1f}s" repeatCount="indefinite" path="{p}"/></circle>')
    edges = (link(192, 220, 232, 220, .3, 1.6) + link(408, 220, 448, 220, .5, 1.6)
             + "".join(link(624, 220, 664, 159 + i * 64, .7 + i * .05, 1.8 + i * .2) for i in range(3))
             + f'<path d="M756 314 V292" stroke="var(--acc)" stroke-width="1.4" stroke-dasharray="3 3"/>')
    b.insert(2, edges)

    b.append(f'<line x1="32" x2="{W-32}" y1="382" y2="382" stroke="var(--line)"/>')
    stats = [("104", "offres réelles"), ("100 008", "profils d'assurés"), ("8 471", "passages pour le RAG"), ("269 730", "sinistres réels")]
    cw = (W - 64) / 4
    for i, (n, l) in enumerate(stats):
        x = 32 + i * cw
        b.append(f'<g class="in" style="animation-delay:{1.2 + i*.1:.2f}s"><text class="num" x="{x}" y="424">{n}</text>'
                 f'<text class="small" x="{x}" y="448">{e(l)}</text></g>')
    write("assuria.svg", svg(W, H, "".join(b),
          "AssurIA : sources publiques, collecte (assuria-donnees), données prêtes (assuria-projet, Neon Postgres) et trois services : recommandation par petit LLM fine-tuné (assuria-profil-slm), conseiller RAG, coût des sinistres. 104 offres réelles, 100 008 profils, 8 471 passages pour le RAG, 269 730 sinistres réels.", css))


# ─────────────────────── LIGNE DE PROJET (une par dépôt) ───────────────────────
def project(fname, kicker, title, repo, desc, metrics, tech):
    lines = wrap(desc, 60)
    H = 112 + len(lines) * 22 + 34
    css = ".arrow{opacity:.55}"
    b = [frame(H),
         f'<g class="in"><text class="kick" x="32" y="40">{e(kicker)}</text>'
         f'<text class="h2" x="32" y="72">{e(title)}</text></g>']
    for j, l in enumerate(lines):
        b.append(f'<text class="body in" style="animation-delay:.08s" x="32" y="{102 + j*22}">{e(l)}</text>')
    b.append(f'<text class="small in" style="animation-delay:.15s" x="32" y="{102 + len(lines)*22 + 14}">'
             f'<tspan style="font-family:{MONO};fill:var(--acc)">{e(repo)}</tspan>   {e(tech)}</text>')
    x0 = 604
    b.append(f'<line x1="{x0-28}" x2="{x0-28}" y1="28" y2="{H-28}" stroke="var(--line)"/>')
    mh = (H - 40) / len(metrics)
    for i, (n, l) in enumerate(metrics):
        y = 20 + mh * i + mh / 2
        b.append(f'<g class="in" style="animation-delay:{.2 + i*.12:.2f}s"><text class="num" x="{x0}" y="{y+4:.0f}">{e(n)}</text>'
                 f'<text class="small" x="{x0}" y="{y+26:.0f}">{e(l)}</text></g>')
    b.append(f'<path class="arrow" d="M{W-36} 30l8-8m0 0h-7m7 0v7" fill="none" stroke="var(--muted)" stroke-width="1.6" stroke-linecap="round"/>')
    write(fname, svg(W, H, "".join(b), f"{title} : {desc} " + ", ".join(f"{n} {l}" for n, l in metrics), css))


PROJECTS = [
    ("p-slm.svg", "IA générative, fine-tuning", "Profil de l'assuré par un petit LLM", "assuria-profil-slm",
     "Fine-tuning LoRA d'un Qwen 2.5 qui lit la conversation conseiller-client et en sort le profil en JSON. Une information jamais donnée reste vide : le modèle apprend à ne rien inventer.",
     [("6 000", "conversations d'entraînement"), ("28", "champs extraits")], "Qwen 2.5, LoRA, MLX, Ollama"),
    ("p-donnees.svg", "Data engineering", "Pipeline de données AssurIA", "assuria-donnees",
     "Collecte, nettoyage et fusion des sources européennes (CASdatasets, Mendeley, fiches d'offres), simulateur de prix et dashboard Streamlit, relancés chaque lundi.",
     [("7", "jeux de sinistres fusionnés"), ("26 444", "sinistres détaillés")], "Python, Parquet, Streamlit, GitHub Actions"),
    ("p-trader.svg", "Finance quantitative", "Trader automatique", "ensim-trader-adam",
     "Une décision toutes les 30 minutes sur un marché simulé : retour à la moyenne et modèle des cycles recalibré par moindres carrés. Testé par Monte-Carlo sur 300 marchés.",
     [("+81,4 %", "rendement médian"), ("R² > 0,98", "cycles retrouvés")], "Python, NumPy, Monte-Carlo"),
    ("p-stock.svg", "Data engineering et NLP", "Données boursières et sentiment", "stock-auto-update",
     "Chaque soir de semaine : cours de 8 actifs, indicateurs techniques, articles de presse et score de sentiment FinBERT, publiés sur Hugging Face.",
     [("8", "actifs suivis"), ("5 j / 7", "mise à jour automatique")], "Python, FinBERT, yfinance"),
    ("p-eeg.svg", "Machine learning sur signaux", "Charge cognitive du conducteur", "EEG",
     "Prétraitement de signaux EEG, 40 features par canal et par fenêtre de 10 s, puis classification de la charge cognitive sur le dataset CL-Drive.",
     [("21", "conducteurs"), ("40", "features par canal")], "Python, SciPy, scikit-learn"),
]


# ─────────────────────────────── PARCOURS ───────────────────────────────
def parcours():
    exp = [("2025 – 2026", "Associé technique", "LinqCe",
            "Cofondation d'une plateforme de mise en relation. Intégration de l'IA et développement full-stack."),
           ("2024 – 2025", "Stage ingénieur", "Vermeg, département Assurance",
            "Dashboard de surveillance des logs, classification des erreurs et modèle prédictif des incidents."),
           ("2023 – 2024", "Stage", "Aman Bank",
            "Application web bancaire en Angular et Node.js.")]
    edu = [("2025 – 2027", "Ingénieur, Interaction Personnes-Systèmes", "ENSIM, Le Mans Université",
            "UX, visualisation, DevOps, machine learning avancé."),
           ("2021 – 2026", "Ingénieur, Data Science", "ESPRIT, Tunis",
            "Statistiques, séries temporelles, actuariat, Big Data, deep learning.")]

    def col(x0, title, items, color, d0):
        out = [f'<text class="h2 in" style="animation-delay:{d0}s" x="{x0}" y="52">{e(title)}</text>']
        y, tops = 96, []
        for i, (date, role, org, desc) in enumerate(items):
            lines = wrap(desc, 44)
            tops.append(y)
            out.append(f'<g class="in" style="animation-delay:{d0 + .2 + i*.15:.2f}s">'
                       f'<circle cx="{x0+5}" cy="{y-5}" r="5" fill="var(--card)" stroke="{color}" stroke-width="2"/>'
                       f'<text class="small" x="{x0+24}" y="{y}">{e(date)}</text>'
                       f'<text class="h3" x="{x0+24}" y="{y+24}">{e(role)}</text>'
                       f'<text class="small" style="fill:{color};font-weight:600" x="{x0+24}" y="{y+44}">{e(org)}</text>'
                       + "".join(f'<text class="body" style="font-size:14.5px" x="{x0+24}" y="{y+68 + j*20}">{e(l)}</text>' for j, l in enumerate(lines))
                       + "</g>")
            y += 68 + len(lines) * 20 + 26
        out.insert(1, f'<line x1="{x0+5}" x2="{x0+5}" y1="{tops[0]}" y2="{tops[-1]-10}" stroke="var(--line)" stroke-width="2"/>')
        return "".join(out), y

    l, hl = col(32, "Expérience", exp, "var(--acc)", 0)
    r, hr = col(464, "Formation", edu, "var(--acc2)", .2)
    H = int(max(hl, hr)) + 4
    write("parcours.svg", svg(W, H, frame(H) + f'<line x1="440" x2="440" y1="32" y2="{H-32}" stroke="var(--line)"/>' + l + r,
          "Expérience : associé technique chez LinqCe (2025–2026), stage ingénieur chez Vermeg (2024–2025), stage chez Aman Bank (2023–2024). Formation : ENSIM (2025–2027), ESPRIT (2021–2026)."))


# ─────────────────────────────── COMPÉTENCES ───────────────────────────────
import json as _json

ICON_LIB = _json.load(open(os.path.join(os.path.dirname(__file__), "icons.json"), encoding="utf-8"))

# (libellé, logo ou None)
SKILLS = [
    ("Machine learning", [("Python", "python"), ("Pandas", "pandas"), ("NumPy", "numpy"), ("scikit-learn", "sklearn"),
                          ("PyTorch", "pytorch"), ("TensorFlow", "tensorflow"), ("SciPy", "scipy"), ("Jupyter", "jupyter"),
                          ("Séries temporelles", None), ("Traitement du signal", None)]),
    ("NLP et IA générative", [("Transformers", "hf"), ("Ollama", "ollama"), ("Llama", "meta"), ("FinBERT", None),
                              ("Fine-tuning LoRA", None), ("RAG", None), ("Qwen", None)]),
    ("Data engineering", [("PostgreSQL", "postgres"), ("MySQL", "mysql"), ("Parquet", "parquet"), ("GitHub Actions", "gha"),
                          ("Docker", "docker"), ("Streamlit", "streamlit"), ("Git", "git"), ("Power BI", None)]),
    ("Statistiques", [("Actuariat vie et non-vie", None), ("Solvabilité", None), ("Monte-Carlo", None)]),
    ("Développement", [("Java", "java"), ("C# et .NET", "dotnet"), ("C++", "cpp"), ("Angular", "angular"),
                       ("Node.js", "node"), ("Next.js", "next"), ("Kotlin", "kotlin")]),
]


def _lum(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def skills():
    used = {k for _, items in SKILLS for _, k in items if k}
    css = (".tag{fill:var(--soft);stroke:var(--line)}"
           ".tt{fill:var(--ink);font:500 14px " + SANS + "}"
           ".lab{fill:var(--ink);font:650 15.5px " + SANS + "}")
    dark = []
    for k in used:
        hx = ICON_LIB[k]["hex"]
        css += f".i-{k}{{fill:{hx}}}"
        if _lum(hx) < .09:
            dark.append(f".i-{k}{{fill:var(--ink)}}")
        if _lum(hx) > .55:  # trop clair sur fond blanc
            css += f".i-{k}{{stroke:#8a6d00;stroke-width:.6px}}"
    css += "@media (prefers-color-scheme:dark){" + "".join(dark) + "}"
    tw = lambda t: sum(14 * (0.68 if c.isupper() else 0.33 if c in "il.,-" else 0.54) for c in t)
    x0, x1, th, gap = 232, W - 32, 34, 8
    b, y = [], 32
    for r, (label, items) in enumerate(SKILLS):
        rows, x, ty = [], x0, y
        for t, k in items:
            w = tw(t) + (26 if not k else 50)
            if x + w > x1:
                x, ty = x0, ty + th + gap
            rows.append((x, ty, w, t, k))
            x += w + gap
        row_h = ty + th - y
        d = .1 + r * .12
        b.append(f'<g class="in" style="animation-delay:{d:.2f}s">'
                 f'<rect x="32" y="{y + row_h/2 - 9:.0f}" width="3" height="18" rx="1.5" fill="var(--acc)"/>'
                 f'<text class="lab" x="46" y="{y + row_h/2 + 5.5:.0f}">{e(label)}</text>')
        for (tx, tyy, w, t, k) in rows:
            b.append(f'<rect class="tag" x="{tx:.0f}" y="{tyy}" width="{w:.0f}" height="{th}" rx="9"/>')
            if k:
                b.append(f'<path class="i-{k}" transform="translate({tx+12:.0f} {tyy+8}) scale(.75)" d="{ICON_LIB[k]["path"]}"/>')
                b.append(f'<text class="tt" x="{tx + 38:.0f}" y="{tyy + 22}">{e(t)}</text>')
            else:
                b.append(f'<text class="tt" style="fill:var(--body)" x="{tx + 13:.0f}" y="{tyy + 22}">{e(t)}</text>')
        b.append("</g>")
        y += row_h + 22
        if r < len(SKILLS) - 1:
            b.append(f'<line x1="32" x2="{W-32}" y1="{y - 11}" y2="{y - 11}" stroke="var(--line)"/>')
    H = y + 10
    write("competences.svg", svg(W, H, frame(H) + "".join(b),
          "Compétences. " + " ".join(f"{l} : {', '.join(t for t, _ in i)}." for l, i in SKILLS), css))


# ─────────────────────────────── BOUTONS DE CONTACT ───────────────────────────────
ICONS = {
    "mail": '<rect x="-9" y="-6.5" width="18" height="13" rx="2.5" fill="none" stroke="var(--k)" stroke-width="1.7"/>'
            '<path d="M-8-5l8 6 8-6" fill="none" stroke="var(--k)" stroke-width="1.7" stroke-linejoin="round"/>',
    "linkedin": '<rect x="-9" y="-9" width="18" height="18" rx="3.5" fill="var(--k)"/>'
                '<path d="M-5-1.5v6.5M-1.2-1.5v6.5M-1.2 1.2c0-1.8 1.2-2.9 2.7-2.9s2.6 1 2.6 2.9v3.8" fill="none" stroke="var(--card)" stroke-width="1.8" stroke-linecap="round"/>'
                '<circle cx="-5" cy="-4.6" r="1.2" fill="var(--card)"/>',
    "hf": '<circle r="9" fill="none" stroke="var(--k)" stroke-width="1.7"/><circle cx="-3.2" cy="-2" r="1.3" fill="var(--k)"/>'
          '<circle cx="3.2" cy="-2" r="1.3" fill="var(--k)"/><path d="M-4 2.5c1.2 2.4 6.8 2.4 8 0" fill="none" stroke="var(--k)" stroke-width="1.7" stroke-linecap="round"/>',
}


def button(fname, icon, label, primary=False):
    w = int(text_w(label, 15) + 78)
    h = 48
    css = (":root{--k:var(--acc)}.bt{fill:var(--ink);font:600 15px " + SANS + "}.prit{fill:#FFFFFF;font:600 15px " + SANS + "}")
    if primary:
        css += ":root{--k:#FFFFFF}"
        bg = f'<rect fill="#2F5BEA" x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{h/2-.5}"/>'
        tc = "prit"
    else:
        bg = f'<rect class="card" x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{h/2-.5}"/>'
        tc = "bt"
    body = (bg + f'<g transform="translate(30 {h/2})">{ICONS[icon]}</g>'
            f'<text class="{tc}" x="52" y="{h/2 + 5.5}">{e(label)}</text>')
    write(fname, svg(w, h, body, label, css))


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".svg"):
            os.remove(os.path.join(OUT, f))
    button("btn-mail.svg", "mail", "adam.hassen941@gmail.com", primary=True)
    button("btn-linkedin.svg", "linkedin", "LinkedIn")
    button("btn-hf.svg", "hf", "Portfolio Hugging Face")
    header()
    assuria()
    for p in PROJECTS:
        project(*p)
    parcours()
    skills()
    print("Visuels générés dans", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
