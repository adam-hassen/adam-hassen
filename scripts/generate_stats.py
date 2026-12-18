"""Génère les graphiques de statistiques du profil (SVG animés, thème clair et sombre).

Utilisé par .github/workflows/stats.yml. Test local : python scripts/generate_stats.py --demo
"""
import datetime as dt
import html
import json
import os
import sys
import urllib.request
from collections import OrderedDict

OUT = "stats-out"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
ACC, LIGHT, MUTED, TXT = "#6E7BFF", "#B8C4FF", "#8C93AE", "#F2F4FF"
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
e = html.escape

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      commitContributionsByRepository(maxRepositories: 10) {
        repository { name isPrivate }
        contributions { totalCount }
      }
      totalPullRequestContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"Erreur API GitHub : {data['errors']}")
    return data["data"]["user"]


def demo():
    today = dt.date.today()
    days = [{"date": (today - dt.timedelta(days=i)).isoformat(),
             "contributionCount": (i * 7) % 5 if i % 3 else 0} for i in range(363, -1, -1)]
    return {
        "followers": {"totalCount": 2},
        "repositories": {"totalCount": 18, "nodes": [
            {"stargazerCount": 3, "languages": {"edges": [
                {"size": 900, "node": {"name": "Jupyter Notebook", "color": "#DA5B0B"}},
                {"size": 600, "node": {"name": "Python", "color": "#3572A5"}},
                {"size": 300, "node": {"name": "Java", "color": "#b07219"}},
                {"size": 250, "node": {"name": "TypeScript", "color": "#3178c6"}},
                {"size": 150, "node": {"name": "HTML", "color": "#e34c26"}},
                {"size": 120, "node": {"name": "CSS", "color": "#563d7c"}},
                {"size": 60, "node": {"name": "C++", "color": "#f34b7d"}}]}}]},
        "contributionsCollection": {
            "totalCommitContributions": 180, "totalPullRequestContributions": 6,
            "commitContributionsByRepository": [
                {"repository": {"name": n, "isPrivate": False}, "contributions": {"totalCount": c}}
                for n, c in [("assuria-donnees", 64), ("stock-auto-update", 41), ("assuria-projet", 33),
                             ("ensim-trader-adam", 28), ("assuria-profil-slm", 19), ("adam-hassen", 12)]],
            "restrictedContributionsCount": 0,
            "contributionCalendar": {"totalContributions": 254,
                                     "weeks": [{"contributionDays": days}]}},
    }




sys.path.insert(0, os.path.dirname(__file__))
from theme import write_pair  # noqa: E402

# ─────────────── tableau de bord du compte (variante claire et sombre) ───────────────
# Palette catégorielle de référence (ordre fixe, validée en clair et en sombre)
PAL_L = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
PAL_D = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23"]
JOURS = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
W = 880

CSS = (":root{--card:#FFFFFF;--line:#E1E6EF;--soft:#F5F7FB;--ink:#0F172A;--body:#3B4563;--muted:#6B7592;--track:#EEF1F7;--acc:#2F5BEA;--acc2:#0E9F8F;"
       + "".join(f"--l{i}:{c};" for i, c in enumerate(PAL_L)) + "}"
       "@media (prefers-color-scheme:dark){:root{--card:#0F1626;--line:#232C42;--soft:#151D31;--ink:#EEF2FB;--body:#B6BED4;--muted:#8790AA;--track:#1A2238;--acc:#7C9CFF;--acc2:#3CCFBE;"
       + "".join(f"--l{i}:{c};" for i, c in enumerate(PAL_D)) + "}}"
       f".card{{fill:var(--card);stroke:var(--line)}}"
       f".h2{{fill:var(--ink);font:650 22px {FONT};letter-spacing:-.2px}}"
       f".h3{{fill:var(--ink);font:650 15.5px {FONT}}}"
       f".sub{{fill:var(--muted);font:400 13.5px {FONT}}}"
       f".kpi{{fill:var(--ink);font:700 30px {FONT};letter-spacing:-.6px;font-variant-numeric:tabular-nums}}"
       f".kl{{fill:var(--body);font:500 13.5px {FONT}}}"
       f".ax{{fill:var(--muted);font:400 12.5px {FONT}}}"
       f".val{{fill:var(--ink);font:600 13px {FONT};font-variant-numeric:tabular-nums}}"
       f".repo{{fill:var(--ink);font:500 12.5px {MONO}}}"
       f".lg{{fill:var(--body);font:500 13.5px {FONT}}}"
       f".lp{{fill:var(--muted);font:400 13px {FONT};font-variant-numeric:tabular-nums}}"
       ".col{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:up .7s cubic-bezier(.2,.7,.2,1) forwards}"
       ".row{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:gx .8s cubic-bezier(.3,0,.2,1) forwards}"
       ".in{opacity:0;animation:in .7s ease-out forwards}"
       "@keyframes up{to{transform:scaleY(1)}}@keyframes gx{to{transform:scaleX(1)}}@keyframes in{to{opacity:1}}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important;transform:none!important;opacity:1!important}}")


def lang_share(u):
    tot = OrderedDict()
    for r in u["repositories"]["nodes"]:
        for ed in r["languages"]["edges"]:
            tot[ed["node"]["name"]] = tot.get(ed["node"]["name"], 0) + ed["size"]
    items = sorted(tot.items(), key=lambda x: -x[1])
    s = sum(v for _, v in items) or 1
    top = [(n, v / s * 100) for n, v in items[:5]]
    rest = 100 - sum(p for _, p in top)
    if rest >= 0.5:
        top.append(("Autres", rest))
    return top


def streaks(days):
    longest = cur = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    for d in reversed(days):
        if d["contributionCount"]:
            cur += 1
        elif cur or d is not days[-1]:
            break
    return longest, cur


def tw(t, k):
    return sum((k * 1.25 if c.isupper() or c in "+#" else k) for c in t)


def dashboard(u):
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for wk in cal["weeks"] for d in wk["contributionDays"]][-365:]
    total = cal["totalContributions"]
    commits = cc["totalCommitContributions"]
    active = sum(1 for d in days if d["contributionCount"])
    longest, current = streaks(days)
    repos = u["repositories"]["totalCount"]

    b = [f'<text class="h2" x="32" y="52">Activité GitHub</text>',
         f'<text class="sub" x="32" y="76">Les 12 derniers mois, mis à jour chaque nuit</text>',
         f'<text class="sub" x="{W-32}" y="52" text-anchor="end">au {dt.date.today().day} {MOIS[dt.date.today().month-1]} {dt.date.today().year}</text>']

    # chiffres clés
    kpis = [(str(total), "contributions"), (str(commits), "commits"),
            (f"{active}", f"jours actifs sur {len(days)}"), (f"{longest} j", "plus longue série")]
    cw = (W - 64) / 4
    for i, (v, l) in enumerate(kpis):
        x = 32 + i * cw
        b.append(f'<g class="in" style="animation-delay:{.1 + i*.08:.2f}s">'
                 + (f'<line x1="{x-16:.0f}" x2="{x-16:.0f}" y1="104" y2="160" stroke="var(--line)"/>' if i else "")
                 + f'<text class="kpi" x="{x:.0f}" y="138">{v}</text><text class="kl" x="{x:.0f}" y="162">{e(l)}</text></g>')
    b.append(f'<line x1="32" x2="{W-32}" y1="190" y2="190" stroke="var(--line)"/>')

    # contributions par semaine
    weeks, months, last = [], [], None
    for i in range(0, len(days), 7):
        ch = days[i:i + 7]
        weeks.append(sum(d["contributionCount"] for d in ch))
        m = dt.date.fromisoformat(ch[0]["date"]).month
        months.append(MOIS[m - 1] if m != last else "")
        last = m
    weeks, months = weeks[-52:], months[-52:]
    mx = max(weeks) or 1
    imax = weeks.index(mx)
    b.append(f'<text class="h3" x="32" y="226">Contributions par semaine</text>')
    x0, x1, top, base = 32, W - 32, 262, 372
    b.append(f'<line x1="{x0}" x2="{x1}" y1="{base}" y2="{base}" stroke="var(--line)"/>')
    step = (x1 - x0) / len(weeks)
    bw = step * .64
    for i, v in enumerate(weeks):
        cx = x0 + step * i + (step - bw) / 2
        if not v:
            continue
        h = max(4, (base - top) * v / mx)
        b.append(f'<rect class="col" style="animation-delay:{.2 + i*.015:.3f}s" x="{cx:.1f}" y="{base-h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="{min(4, bw/2):.1f}" fill="var(--acc)"/>')
    px = x0 + step * imax + step / 2
    b.append(f'<text class="val in" style="animation-delay:1.2s" x="{min(max(px, 60), W-60):.1f}" y="{top-10}" text-anchor="middle">{mx}</text>')
    for i, m in enumerate(months):
        if m:
            b.append(f'<text class="ax" x="{x0 + step*i + step/2:.1f}" y="{base+20}" text-anchor="middle">{m}</text>')
    b.append(f'<line x1="32" x2="{W-32}" y1="414" y2="414" stroke="var(--line)"/>')

    # dépôts où je commite le plus
    by = [(r["repository"]["name"], r["contributions"]["totalCount"]) for r in cc.get("commitContributionsByRepository", [])
          if not r["repository"]["isPrivate"]][:6]
    b.append(f'<text class="h3" x="32" y="450">Dépôts les plus actifs</text>')
    b.append(f'<text class="sub" x="32" y="470">commits sur 12 mois</text>')
    if by:
        rmax = max(c for _, c in by) or 1
        bx0, bx1 = 236, 396
        for i, (n, c) in enumerate(by):
            y = 494 + i * 30
            w = max(4, (bx1 - bx0) * c / rmax)
            b.append(f'<text class="repo in" style="animation-delay:{.4 + i*.06:.2f}s" x="32" y="{y+12}">{e(n if len(n) <= 24 else n[:23] + "…")}</text>'
                     f'<rect class="row" style="animation-delay:{.45 + i*.06:.2f}s" x="{bx0}" y="{y}" width="{w:.1f}" height="16" rx="4" fill="var(--acc)"/>'
                     f'<text class="val in" style="animation-delay:{.8 + i*.06:.2f}s" x="{bx0 + w + 8:.1f}" y="{y+12.5}">{c}</text>')
    b.append(f'<line x1="452" x2="452" y1="436" y2="676" stroke="var(--line)"/>')

    # par jour de la semaine
    wd = [0] * 7
    for d in days:
        wd[dt.date.fromisoformat(d["date"]).weekday()] += d["contributionCount"]
    b.append(f'<text class="h3" x="484" y="450">Par jour de la semaine</text>')
    b.append(f'<text class="sub" x="484" y="470">contributions cumulées</text>')
    wmax = max(wd) or 1
    gx0, gx1, gtop, gbase = 484, W - 32, 512, 650
    gstep = (gx1 - gx0) / 7
    gw = gstep * .56
    b.append(f'<line x1="{gx0}" x2="{gx1}" y1="{gbase}" y2="{gbase}" stroke="var(--line)"/>')
    for i, v in enumerate(wd):
        cx = gx0 + gstep * i + (gstep - gw) / 2
        h = max(3, (gbase - gtop) * v / wmax)
        b.append(f'<rect class="col" style="animation-delay:{.5 + i*.05:.2f}s" x="{cx:.1f}" y="{gbase-h:.1f}" width="{gw:.1f}" height="{h:.1f}" rx="4" fill="var(--acc2)"/>'
                 f'<text class="val in" style="animation-delay:{.9 + i*.05:.2f}s" x="{cx + gw/2:.1f}" y="{gbase-h-7:.1f}" text-anchor="middle">{v}</text>'
                 f'<text class="ax" x="{cx + gw/2:.1f}" y="{gbase+20}" text-anchor="middle">{JOURS[i]}</text>')
    b.append(f'<line x1="32" x2="{W-32}" y1="700" y2="700" stroke="var(--line)"/>')

    # langages
    langs = lang_share(u)
    b.append(f'<text class="h3" x="32" y="736">Langages</text>')
    b.append(f'<text class="sub" x="{W-32}" y="736" text-anchor="end">{repos} dépôts publics</text>')
    lx0, lx1, ly = 32, W - 32, 756
    b.append(f'<clipPath id="lc"><rect x="{lx0}" y="{ly}" width="{lx1-lx0}" height="14" rx="7"/></clipPath><g clip-path="url(#lc)">')
    x = lx0
    for i, (name, p) in enumerate(langs):
        w = (lx1 - lx0) * p / 100
        b.append(f'<rect class="row" style="animation-delay:{.4 + i*.12:.2f}s" x="{x:.1f}" y="{ly}" width="{max(0, w - 2):.1f}" height="14" fill="var(--l{i})"/>')
        x += w
    b.append('</g>')
    x, yl = lx0, 800
    for i, (name, p) in enumerate(langs):
        label = f"{p:.0f} %"
        nw = tw(name, 7.4) + 4
        if x + 22 + nw + len(label) * 7.4 > W - 32:
            x, yl = lx0, yl + 26
        b.append(f'<g class="in" style="animation-delay:{.6 + i*.1:.2f}s"><circle cx="{x+5}" cy="{yl-5}" r="5" fill="var(--l{i})"/>'
                 f'<text class="lg" x="{x+16}" y="{yl}">{e(name)}</text>'
                 f'<text class="lp" x="{x + 22 + nw:.0f}" y="{yl}">{label}</text></g>')
        x += 22 + nw + len(label) * 7.4 + 20
    H = yl + 32
    body = f'<rect class="card" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16"/>' + "".join(b)
    label = (f"Activité GitHub sur 12 mois : {total} contributions, {commits} commits, {active} jours actifs, "
             f"plus longue série de {longest} jours. Dépôts les plus actifs : " + ", ".join(f"{n} ({c})" for n, c in by) + ".")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{e(label)}"><style>{CSS}</style>{body}</svg>')


def main():
    u = demo() if "--demo" in sys.argv else fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"])
    os.makedirs(OUT, exist_ok=True)
    write_pair(OUT, "activite.svg", dashboard(u))
    print("Graphiques générés dans", OUT)


if __name__ == "__main__":
    main()
