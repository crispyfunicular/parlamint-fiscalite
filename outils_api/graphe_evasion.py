"""Figure de la question 6 : vocabulaire de l'évasion et de la fraude par bloc, et rapport fraude fiscale / sociale.
Usage : ../venv/bin/python graphe_evasion.py ../figures/6_evasion_fraude.png
        (rapport HTML : ../figures/6_evasion_fraude.svg)"""
import json, sys
from style_figures import *
from matplotlib.ticker import FuncFormatter

FR = json.load(open('resultats/final.json'))
EV = json.load(open('resultats/evasion.json'))
ED = json.load(open('resultats/ed.json'))
S = FR['sizes']
BL = ['Gauche', 'Majorité', 'Droite', 'Extrême-droite']
BSIZE = {'Gauche': S['blocs']['Gauche'], 'Majorité': S['blocs']['Majorité'], 'Droite': S['blocs']['Droite'],
         'Extrême-droite': ED['size']}
CORPUS = sum(S['years'].values())


def blocs(k):
    d = EV['V'][k]
    b = {x: d['blocs'].get(x, 0) for x in BL[:3]}
    b['Extrême-droite'] = ED['counts'][f'V||{k}']['n']
    return b


TERMES = [('évasion fiscale', 'évasion fiscale'), ('paradis fiscaux', 'paradis fiscaux'),
          ('optimisation fiscale', 'optimisation fiscale'), ('fraude fiscale', 'fraude fiscale'),
          ('verrou de Bercy', 'verrou de Bercy'), ('niches fiscales', 'niches fiscales'),
          ('dumping, concurrence fiscale', 'dumping / concurrence fiscale'),
          ('exil, exilés fiscaux', 'exil / exilés fiscaux'), ('fraude sociale', 'fraude sociale')]
rows = []
for lab, k in TERMES:
    b = blocs(k)
    rows.append((lab, {x: b[x] / BSIZE[x] * 1e6 for x in BL}, EV['V'][k]['total'] / CORPUS * 1e6, b))
rows.sort(key=lambda r: -penche_gauche(r[1], r[2]))
ff, fs = blocs('fraude fiscale'), blocs('fraude sociale')
rapport = {x: ff[x] / fs[x] for x in BL}

H = 6.4                                   # hauteur de la figure, en pouces
fig = plt.figure(figsize=(7.0, H), dpi=DPI)
f = lambda pouces: pouces / H              # pouces -> fraction de la figure
L, W, r = 0.375, 0.56, f(0.22)             # r : hauteur d'une ligne de la grille
haut = 1 - f(1.42)
ax_h = fig.add_axes([L, haut - len(rows) * r, W, len(rows) * r])
grille(fig, ax_h, rows, BL, 1, 'Vocabulaire de l’évasion et de la fraude', 'occurrences par million de mots du bloc')
y_leg = ax_h.get_position().y0 - f(0.42)
legende_rapport(fig, L, y_leg, W)

# --- rapport fraude fiscale / fraude sociale, une barre par bloc
ax = fig.add_axes([L, y_leg - f(0.72) - f(1.15), W, f(1.15)])
y = list(range(len(BL)))
ax.set_xlim(0, 30); ax.set_ylim(len(BL) - 0.4, -0.6)
axes_sobres(ax)
ax.set_yticks(y); ax.set_yticklabels([x + (' *' if x == 'Extrême-droite' else '') for x in BL], fontsize=7.5, color=TEXT)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fr(v, 0)))
ax.axvline(0, color=BASELINE, lw=0.8, zorder=3)
fig.canvas.draw()
for yy, x in zip(y, BL):
    barre_h(ax, yy, 0, rapport[x], 0.56, BLUE)
    ax.annotate(fr(rapport[x]), (max(rapport[x], 1), yy), textcoords='offset points', xytext=(4, 0),
                va='center', fontsize=7, color=TEXT)  # à droite du trait de référence si la barre est courte
    rangee(ax, yy - 0.5, yy + 0.5, f'{x}\n{fr(rapport[x])} « fraude fiscale » pour une « fraude sociale »\n'
                                   f'{fr(ff[x], 0)} contre {fr(fs[x], 0)} occurrences')
ax.axvline(1, color=TEXT2, lw=0.8, zorder=1)
fig.text(0.03, ax.get_position().y1 + 0.052, 'Fraude fiscale ou fraude sociale ?', fontsize=8.5, fontweight='bold',
         color=TEXT)
fig.text(0.03, ax.get_position().y1 + 0.031, 'occurrences de « fraude fiscale » pour une de « fraude sociale » ; trait vertical : 1, autant de l’une que de l’autre',
         fontsize=7, color=TEXT2)

entete(fig, 'À gauche l’évasion fiscale, à l’extrême-droite la fraude sociale',
       'La gauche parle d’évasion et de paradis fiscaux bien plus que les autres blocs. La majorité parle 26 fois plus\n'
       'de fraude fiscale que de fraude sociale ; l’extrême-droite est le seul bloc à parler davantage de fraude sociale.')
source(fig, 'Source : ParlaMint-FR 5.0, Assemblée nationale, juin 2017 – juin 2022. * Extrême-droite : 11 député·es, '
            '1,05 M de mots ; petits effectifs\n(fraude sociale : 20 des 28 occurrences sont d’Emmanuelle Ménard ; '
            'niches fiscales : 29 des 31).', y=0.012,
       html='* Extrême-droite : 11 député·es, 1,05 M de mots ; petits effectifs (fraude sociale : 20 des 28 occurrences\n'
            'sont d’Emmanuelle Ménard ; niches fiscales : 29 des 31).')
enregistre(fig, sys.argv[1])
