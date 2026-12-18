"""Figure de la question 2 seule : groupes sociaux présentés comme taxés, et registre du verbe.
Version à un panneau de graphe_taxes_favorises.py (le panneau « favorisés » est retiré du rapport).
Sans titre ni source : le rapport les donne déjà, comme pour les autres figures recadrées.
Usage : ../venv/bin/python graphe_taxes.py ../figures/2_taxes.png
        (rapport HTML : ../figures/2_taxes.svg)"""
import json, sys
from style_figures import *
from matplotlib.patches import Rectangle

R = json.load(open('resultats/figures.json'))
LAB = {'Riches / hauts revenus': 'Riches, hauts revenus',
       'Grandes entreprises / multinationales / GAFA': 'Grandes entreprises, GAFA',
       'Ménages / contribuables / Français': 'Ménages, Français',
       'Retraités': 'Retraités',
       'Familles / jeunes / étudiants': 'Familles, jeunes, étudiants',
       'PME / TPE / artisans / indépendants': 'PME, artisans, indépendants',
       'Salariés / travailleurs': 'Salariés',
       'Classes moyennes': 'Classes moyennes',
       'Agriculteurs': 'Agriculteurs',
       'Actionnaires / rentiers / héritiers': 'Actionnaires, rentiers',
       'Modestes / pauvres / classes populaires': 'Revenus modestes, classes populaires',
       'Automobilistes / ruraux': 'Automobilistes, ruraux'}

taxes = {g: (R['q2']['groupes'][g]['total'], R['q2']['groupes'][g]['pejoratif']) for g in LAB}
ordre = sorted(LAB, key=lambda g: -taxes[g][0])

fig = plt.figure(figsize=(6.0, 3.7), dpi=DPI)
ax = fig.add_axes([0.38, 0.115, 0.55, 0.7])   # marge gauche : « Revenus modestes, classes populaires »
y = list(range(len(ordre)))
H = 0.56
xmax = max(v[0] for v in taxes.values())
ax.set_xlim(0, xmax * 1.12)
ax.set_ylim(len(ordre) - 0.4, -0.6)
axes_sobres(ax)
ax.set_yticks(y)
ax.set_yticklabels([LAB[g] for g in ordre], fontsize=7.5, color=TEXT)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: fr(v, 0)))
ax.axvline(0, color=BASELINE, lw=0.8, zorder=3)
fig.canvas.draw()
gap = 2 / (ax.get_window_extent().width / ax.get_xlim()[1])  # 2 px de surface entre segments
for yy, g in zip(y, ordre):
    total, pol = taxes[g]
    neutre = total - pol
    if pol and neutre:
        ax.add_patch(Rectangle((0, yy - H / 2), neutre, H, facecolor=BLUE, edgecolor='none', zorder=2))
        barre_h(ax, yy, neutre + gap, total, H, ORANGE)
    elif neutre:
        barre_h(ax, yy, 0, neutre, H, BLUE)
    elif pol:
        barre_h(ax, yy, 0, pol, H, ORANGE)
    ax.annotate(fr(total, 0), (total, yy), textcoords='offset points', xytext=(4, 0),
                va='center', ha='left', fontsize=7, color=TEXT)
    rangee(ax, yy - 0.5, yy + 0.5, f'{LAB[g]}\n{BLUE}|Verbe neutre : {fr(neutre, 0)}\n'
                                   f'{ORANGE}|Verbe polémique : {fr(pol, 0)}\nTotal : {nb(total, "occurrences")}')

# légende (deux séries) : pastille colorée + texte en encre normale
lx, ly = 0.03, 0.94
for col, txt in [(BLUE, 'Verbe neutre (taxer, fiscaliser)'),
                 (ORANGE, 'Verbe polémique (ponctionner, matraquer, surtaxer)')]:
    fig.patches.append(Rectangle((lx, ly - 0.012), 0.016, 0.028, transform=fig.transFigure, facecolor=col,
                                 edgecolor='none'))
    fig.text(lx + 0.024, ly + 0.002, txt, fontsize=7, color=TEXT, va='center')
    ly -= 0.05
NOTE = 'Occurrences par groupe social, 2017-2022. Hors 62 « entreprises » sans précision, 11 propriétaires et 46 autres acteurs.'
source(fig, NOTE, y=0.012, html=NOTE)
enregistre(fig, sys.argv[1])
