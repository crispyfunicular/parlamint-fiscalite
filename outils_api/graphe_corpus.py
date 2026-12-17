"""Composition du corpus : taille de chaque année, en camembert (choix du groupe).
Une part par année, dans l'ordre chronologique, dans le sens des aiguilles d'une montre depuis midi ;
chaque part porte son année, sa taille et sa part du corpus. 2017 et 2022, années incomplètes, en bleu clair.
Usage : ../venv/bin/python graphe_corpus.py ../figures/0_corpus_annees.png
        (rapport HTML : ../figures/0_corpus_annees.svg)"""
import json, math, sys
from style_figures import *

YS = json.load(open('resultats/final.json'))['sizes']['years']
ANNEES = sorted(YS)
TOTAL = sum(YS.values())
CLAIR = '#84b9f3'   # rampe bleue, pas 250 : le plus clair qui se détache encore du fond blanc
INCOMPLETE = {'2017': ('juin-déc.', 'du 27 juin à décembre'), '2022': ('janv.-juin', 'de janvier au 29 juin')}

fig = plt.figure(figsize=(4.6, 3.5), dpi=DPI)
ax = fig.add_axes([0.2, 0.1, 0.6, 0.7])
parts, _ = ax.pie([YS[a] for a in ANNEES], colors=[CLAIR if a in INCOMPLETE else BLUE for a in ANNEES],
                  startangle=90, counterclock=False, radius=1,
                  wedgeprops=dict(edgecolor=SURFACE, linewidth=1.4))   # trait blanc entre les parts
ax.set_aspect('equal')

for a, w in zip(ANNEES, parts):
    t = math.radians((w.theta1 + w.theta2) / 2)
    x, y = math.cos(t), math.sin(t)
    pct = YS[a] / TOTAL * 100
    nom = f'{a} ({INCOMPLETE[a][0]})' if a in INCOMPLETE else a
    ax.text(1.1 * x, 1.1 * y, f'{nom}\n{fr(YS[a] / 1e6, 2)} M · {fr(pct, 0)} %', fontsize=7.5, color=TEXT,
            linespacing=1.35, ha='left' if x > 0.1 else 'right' if x < -0.1 else 'center',
            va='bottom' if y > 0.6 else 'top' if y < -0.6 else 'center')
    info(w, f'{a}' + (f' ({INCOMPLETE[a][1]})' if a in INCOMPLETE else '')
            + f'\n{fr(YS[a] / 1e6, 2)} millions de tokens\n{fr(pct, 1)} % du corpus')

entete(fig, 'Taille du corpus par année', 'En millions de tokens et en part du corpus ; bleu clair : année incomplète.')
source(fig, 'Source : ParlaMint-FR 5.0, Assemblée nationale, 27 juin 2017 – 29 juin 2022.',
       html='En millions de tokens et en part du corpus ; bleu clair : année incomplète.')
enregistre(fig, sys.argv[1])
