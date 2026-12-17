"""Figure de la question 4 : à qui vont les « cadeaux », et évolution des mesures qualifiées de cadeaux.
Usage : ../venv/bin/python graphe_cadeaux.py ../figures/4_cadeaux_mesures.png
        (rapport HTML : ../figures/4_cadeaux_mesures.svg)"""
import json, sys
from style_figures import *
from matplotlib.ticker import MaxNLocator, FuncFormatter

R = json.load(open('resultats/figures.json'))
FR = json.load(open('resultats/final.json'))
EV = json.load(open('resultats/evasion.json'))
YS = FR['sizes']['years']
YEARS = ['2017', '2018', '2019', '2020', '2021', '2022']

ben = R['q4_cadeaux']['beneficiaires']
ORDRE = ['Riches et fortunés', 'Entreprises (sans précision)', 'Grandes entreprises et multinationales',
         'Actionnaires et rentiers', 'Autres bénéficiaires']
total = R['q4_cadeaux']['total']
assert sum(ben.values()) == total
MESURES = [('Suppression de l’ISF', "suppression de l'ISF"), ('Flat tax / PFU', 'flat tax / PFU'),
           ('CICE', 'CICE'), ('Bouclier fiscal', 'bouclier fiscal')]

fig = plt.figure(figsize=(7.0, 5.8), dpi=DPI)
gs = fig.add_gridspec(2, 4, height_ratios=[1.0, 1], hspace=0.78, wspace=0.45,
                      left=0.075, right=0.975, top=0.79, bottom=0.125)

# --- haut : bénéficiaires (une seule série, « autres » en gris)
ax = fig.add_subplot(gs[0, :])
pos = ax.get_position()
ax.set_position([0.33, pos.y0, 0.645, pos.height])  # marge gauche pour les noms de catégories
vals = [ben.get(k, 0) for k in ORDRE]
y = list(range(len(ORDRE)))
ax.set_xlim(0, max(vals) * 1.18)
ax.set_ylim(len(ORDRE) - 0.4, -0.6)
axes_sobres(ax)
ax.set_yticks(y)
ax.set_yticklabels(ORDRE, fontsize=7.5, color=TEXT)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fr(v, 0)))
ax.axvline(0, color=BASELINE, lw=0.8, zorder=3)
fig.canvas.draw()
for yy, k, v in zip(y, ORDRE, vals):
    barre_h(ax, yy, 0, v, 0.56, BASELINE if k.startswith('Autres') else BLUE)
    ax.annotate(f'{fr(v, 0)}', (v, yy), textcoords='offset points', xytext=(4, 0), va='center', fontsize=7, color=TEXT)
    rangee(ax, yy - 0.5, yy + 0.5, f'{k}\n{nb(v, "occurrences")}, soit {fr(v / total * 100, 0)} % des {fr(total, 0)}')
ax.set_title('À qui vont les « cadeaux » ?', loc='left', fontsize=8.5, fontweight='bold', color=TEXT, pad=16,
             x=-0.405)
ax.text(-0.405, 1.012, f'« cadeau(x) … aux / pour » + bénéficiaire, {fr(total, 0)} occurrences',
        transform=ax.transAxes, fontsize=7, color=TEXT2, va='bottom')

# --- bas : quatre mesures, une échelle par panneau
x = list(range(len(YEARS)))
for i, (lab, k) in enumerate(MESURES):
    a = fig.add_subplot(gs[1, i])
    d = EV['V'][k]['years']
    v = [d.get(yy, 0) / YS[yy] * 1e6 for yy in YEARS]
    a.plot(x[:5], v[:5], color=BLUE, lw=1.6, solid_capstyle='round', solid_joinstyle='round', zorder=2)
    a.plot(x[4:], v[4:], color=BLUE, lw=1.2, ls=(0, (2, 2)), zorder=2)
    a.scatter(x[:5], v[:5], s=20, color=BLUE, edgecolor=SURFACE, linewidth=1.2, zorder=3)
    a.scatter([x[5]], [v[5]], s=20, facecolor=SURFACE, edgecolor=BLUE, linewidth=1.2, zorder=3)
    a.set_ylim(0, max(v) * 1.3)
    a.yaxis.set_major_locator(MaxNLocator(nbins=3, steps=[1, 2, 5, 10], min_n_ticks=3))
    a.yaxis.set_major_formatter(FuncFormatter(lambda t, _: fr(t, 0 if float(t).is_integer() else 1)))
    axes_sobres(a, 'y')
    a.spines['bottom'].set_visible(True); a.spines['bottom'].set_linewidth(0.8)
    a.set_xticks(x); a.set_xticklabels(["’17", "’18", "’19", "’20", "’21", "’22"], fontsize=6.5)
    a.set_xlim(-0.4, 5.4)
    for j in sorted({max(range(5), key=lambda j: v[j]), 4}):
        off, ha = ((6, 2), 'left') if j == 0 else ((0, 6), 'center')
        a.annotate(fr(v[j]), (x[j], v[j]), textcoords='offset points', xytext=off, ha=ha, va='bottom',
                   fontsize=6.5, color=TEXT)
    for j, an in enumerate(YEARS):
        quand = {'2017': '2017 (juin-décembre)', '2022': '2022 (janvier-juin)'}.get(an, an)
        colonne(a, j - 0.5, j + 0.5, f'{lab}, {quand}\n{fr(v[j])} pmw ({nb(d.get(an, 0), "occurrences")})')
    var = (v[4] - v[0]) / v[0] * 100
    a.set_title(lab, loc='left', fontsize=8, fontweight='bold', color=TEXT, pad=14)
    a.text(0, 1.03, f'2017 → 2021 : {"+" if var > 0 else "−"}{fr(abs(var), 0)} %', transform=a.transAxes,
           fontsize=6.5, color=TEXT2, va='bottom')
fig.text(0.075, a.get_position().y1 + 0.085, 'Les mesures qualifiées de cadeaux, en occurrences par million de mots (pmw)',
         fontsize=8.5, fontweight='bold', color=TEXT)

entete(fig, 'Les « cadeaux fiscaux » vont aux riches et aux entreprises',
       'Les trois quarts des « cadeaux » ont pour bénéficiaire les riches, les actionnaires ou les entreprises.\n'
       'Les mesures visées sont surtout débattues en 2017, lors du premier budget, puis reculent nettement.', x=0.075)
source(fig, 'Source : ParlaMint-FR 5.0, Assemblée nationale. « Autres bénéficiaires » : salariés, personnes, enfants… '
            '(dont des cadeaux au sens propre).\nCourbes : une échelle par panneau. 2017 ne couvre que juin-décembre, '
            'période du budget, ce qui gonfle sa valeur (voir question 1) ;\n2022 = janvier-juin (pointillés, point creux).',
       x=0.075,
       html='« Autres bénéficiaires » : salariés, personnes, enfants… (dont des cadeaux au sens propre).\n'
            'Courbes : une échelle par panneau. 2017 ne couvre que juin-décembre, période du budget, ce qui gonfle sa valeur\n'
            '(voir partie 1) ; 2022 = janvier-juin (pointillés, point creux).')
enregistre(fig, sys.argv[1])
