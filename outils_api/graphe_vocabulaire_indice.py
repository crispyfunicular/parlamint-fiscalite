"""Graphique unique de la requête 1 : indice base 100 en 2018 (calculé sur les pmw), un seul axe.
Seules les années complètes (2018-2021) sont tracées : 2017 (juin-déc.) est presque entièrement
occupée par la session budgétaire, et 2022 (janv.-juin) n'en a pas. Leurs chiffres sont dans le tableau.
Usage : ../venv/bin/python graphe_vocabulaire_indice.py ../figures/1_vocabulaire_fiscal_indice.png
        (rapport HTML : ../figures/1_vocabulaire_fiscal_indice.svg)"""
import json, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator
from style_figures import POUR_HTML, enregistre, colonne   # sortie .svg : version du rapport HTML, sans titre

# Jetons de la palette de référence (thème clair) ; couleurs catégorielles dans l'ordre fixe 1 -> 6
SURFACE, TEXT, TEXT2 = '#ffffff', '#191919', '#666666'
GRID, BASELINE, NEUTRAL = '#e7e7e7', '#c2c2c2', '#666666'
SLOTS = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17']
MARKERS = ['o', 's', '^', 'D', 'v', 'P']

FR = json.load(open('resultats/final.json'))
YS = FR['sizes']['years']
YEARS = ['2018', '2019', '2020', '2021']
LABELS = ['impôt, taxe, fiscalité, fiscal', 'impôt(s)', 'CSG', 'ISF', 'IFI', 'taxe(s) d’habitation', 'taxe(s) carbone']
DATA = []
for lab, (q, d) in zip(LABELS, FR['r1'].items()):
    pmw = [d['years'].get(y, 0) / YS[y] * 1e6 for y in YEARS]
    DATA.append((lab, pmw, [v / pmw[0] * 100 for v in pmw]))

def fr(x, dec=1):
    return f'{x:,.{dec}f}'.replace(',', ' ').replace('.', ',')

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'text.color': TEXT,
                     'axes.edgecolor': BASELINE, 'xtick.color': TEXT2, 'ytick.color': TEXT2,
                     'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE})
fig, ax = plt.subplots(figsize=(7.0, 5.0), dpi=200)
fig.subplots_adjust(left=0.08, right=0.97, top=0.775, bottom=0.155)
x = list(range(len(YEARS)))

handles = []
for k, (lab, pmw, idx) in enumerate(DATA):
    if k == 0:   # ensemble du vocabulaire : ligne de référence grise, plus épaisse
        color, marker, lw, z = NEUTRAL, 'o', 2.6, 2
    else:
        color, marker, lw, z = SLOTS[k - 1], MARKERS[k - 1], 1.6, 3
    ax.plot(x, idx, color=color, lw=lw, solid_capstyle='round', solid_joinstyle='round', zorder=z)
    ax.scatter(x, idx, s=26, marker=marker, color=color, edgecolor=SURFACE, linewidth=1, zorder=z + 1)
    h, = ax.plot([], [], color=color, lw=lw, marker=marker, markersize=5, markeredgewidth=0)
    handles.append((h, f'{lab}  ({fr(pmw[0])} → {fr(pmw[-1])} pmw)'))

# axes sobres ; ligne de référence 100 = niveau de 2018
ax.axhline(100, color=BASELINE, lw=0.9, zorder=1)
ax.text(x[-1] + 0.33, 101.5, '2018 = 100', ha='right', va='bottom', fontsize=6.8, color=TEXT2)
ax.set_ylim(0, 140)
ax.yaxis.set_major_locator(MultipleLocator(25))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fr(v, 0)))
ax.grid(axis='y', color=GRID, lw=0.6); ax.set_axisbelow(True)
for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
ax.spines['bottom'].set_linewidth(0.8)
ax.tick_params(axis='both', length=0, labelsize=7.5, pad=4)
ax.set_xticks(x); ax.set_xticklabels(YEARS); ax.set_xlim(-0.25, x[-1] + 0.35)
COUL = [NEUTRAL] + SLOTS[:len(DATA) - 1]     # infobulle : toutes les séries de l'année survolée
for i, an in enumerate(YEARS):
    colonne(ax, i - 0.5, i + 0.5, f'{an} : indice (fréquence)\n'
            + '\n'.join(f'{c}|{lab} : {fr(idx[i], 0)} ({fr(pmw[i])} pmw)' for c, (lab, pmw, idx) in zip(COUL, DATA)))

fig.legend([h for h, _ in handles], [t for _, t in handles], loc='upper left', bbox_to_anchor=(0.07, 0.905),
           ncol=2, frameon=False, fontsize=7, labelcolor=TEXT2, handlelength=2.2, columnspacing=1.6, borderaxespad=0)
NOTE = 'Indice calculé sur les fréquences en pmw, 2018 = 100 ; entre parenthèses, la fréquence en 2018 puis en 2021.'
if POUR_HTML:   # le rapport donne le titre, et explique déjà pourquoi 2017 et 2022 sont écartées
    fig.text(0.08, 0.07, NOTE, fontsize=6.5, color=TEXT2, va='bottom')
else:
    fig.text(0.08, 0.955, 'Évolution du vocabulaire fiscal à l’Assemblée nationale, 2018-2021',
             fontsize=10.5, fontweight='bold', color=TEXT)
    fig.text(0.08, 0.025, NOTE + '\n'
             '2017 (juin-déc.) et 2022 (janv.-juin) ne sont pas tracées : années incomplètes, la première presque entièrement\n'
             'consacrée au budget (session d’octobre à décembre), la seconde sans session budgétaire.',
             fontsize=6.5, color=TEXT2, va='bottom', linespacing=1.4)
enregistre(fig, sys.argv[1])
