"""Figure de la question 5 : de quels groupes et avec quels slogans chaque bloc parle-t-il ?
Deux cartes de chaleur. Chiffre dans la case : fréquence dans le bloc. Couleur : écart à la moyenne de
l'Assemblée (tous orateurs confondus), en rapport : rouge = le bloc en parle plus que la moyenne.
Usage : ../venv/bin/python graphe_blocs.py ../figures/5_blocs_groupes_marqueurs.png
        (rapport HTML : ../figures/5_blocs_groupes_marqueurs.svg)"""
import json, sys
from style_figures import *

FR = json.load(open('resultats/final.json'))
ED = json.load(open('resultats/ed.json'))
X = json.load(open('resultats/figures.json'))
S = FR['sizes']
BL = ['Gauche', 'Majorité', 'Droite', 'Extrême-droite']
BSIZE = {'Gauche': S['blocs']['Gauche'], 'Majorité': S['blocs']['Majorité'], 'Droite': S['blocs']['Droite'],
         'Extrême-droite': ED['size']}
FISC_B = {'Gauche': S['fisc_blocs']['Gauche'], 'Majorité': S['fisc_blocs']['Majorité'],
          'Droite': S['fisc_blocs']['Droite'], 'Extrême-droite': ED['fisc'][0]}
CORPUS = sum(S['years'].values())
FISC_TOT = S['fisc_total']


def blocs(d, ed_n):
    b = {k: d['blocs'].get(k, 0) for k in BL[:3]}
    b['Extrême-droite'] = ed_n
    return b


# --- groupes sociaux : mentions pour 1 000 mots fiscaux
GLAB = {'Riches / hauts revenus': 'Riches, hauts revenus',
        'Grandes entreprises / multinationales / GAFA': 'Grandes entreprises, GAFA',
        'Actionnaires / rentiers / héritiers': 'Actionnaires, rentiers',
        'Modestes / pauvres / classes populaires': 'Revenus modestes, classes populaires',
        'PME / TPE / artisans / indépendants': 'PME, artisans, indépendants',
        'Salariés / travailleurs': 'Salariés', 'Ménages / contribuables / Français': 'Ménages, Français',
        'Classes moyennes': 'Classes moyennes', 'Familles / jeunes / étudiants': 'Familles, jeunes, étudiants',
        'Automobilistes / ruraux': 'Automobilistes, ruraux', 'Agriculteurs': 'Agriculteurs',
        'Retraités': 'Retraités'}
G = []
for g, lab in GLAB.items():
    d = FR['r5'][g]
    b = blocs(d, ED['counts'][f'r5||{g}']['n'])
    ref = d['total'] / FISC_TOT * 1000
    G.append((lab, {k: b[k] / FISC_B[k] * 1000 for k in BL}, ref, b))   # b : effectifs, pour les infobulles

# --- marqueurs : occurrences par million de mots
M = []
MLAB = [('« président des riches »', FR['r6']['« président des riches »'], ED['counts']['r6||« président des riches »']['n']),
        ('« ruissellement »', X['q5_marqueurs']['« ruissellement »'], None),
        ('« premiers de cordée »', X['q5_marqueurs']['« premiers de cordée »'], None),
        ('rétablir l’ISF', FR['r6']["rétablir l'ISF"], ED['counts']["r6||rétablir l'ISF"]['n']),
        ('« justice fiscale »', FR['r6']['« justice fiscale »'], ED['counts']['r6||« justice fiscale »']['n']),
        ('« superprofits », « profiteurs de crise »', FR['r6']['« superprofits » / « profiteurs de crise »'],
         ED['counts']['r6||« superprofits » / « profiteurs de crise »']['n']),
        ('taxe GAFA', FR['r6']['taxe GAFA'], ED['counts']['r6||taxe GAFA']['n']),
        ('« matraquage fiscal »', FR['r6']['« matraquage fiscal »'], ED['counts']['r6||« matraquage fiscal »']['n'])]
for lab, d, edn in MLAB:
    b = blocs(d, d['blocs'].get('Extrême-droite', 0) if edn is None else edn)
    M.append((lab, {k: b[k] / BSIZE[k] * 1e6 for k in BL}, d['total'] / CORPUS * 1e6, b))


G.sort(key=lambda r: -penche_gauche(r[1], r[2]))
M.sort(key=lambda r: -penche_gauche(r[1], r[2]))

fig = plt.figure(figsize=(7.0, 8.4), dpi=DPI)
L, W = 0.375, 0.56          # début et largeur des grilles
r = 0.028                   # hauteur d'une ligne, en fraction de la figure
hg, hm, gap_v = len(G) * r, len(M) * r, 0.095
top = 0.81
ax_g = fig.add_axes([L, top - hg, W, hg])
ax_m = fig.add_axes([L, top - hg - gap_v - hm, W, hm])


grille(fig, ax_g, G, BL, 1, 'Groupes sociaux', 'mentions pour 1 000 mots fiscaux du bloc')
grille(fig, ax_m, M, BL, 1, 'Marqueurs du débat', 'occurrences par million de mots du bloc')

legende_rapport(fig, L, 0.082, W)

entete(fig, 'La gauche parle des riches, la droite des retraités',
       'Rouge : le bloc en parle plus que la moyenne de l’Assemblée ; bleu : moins. Les lignes vont des thèmes les plus\n'
       'propres à la gauche (en haut) aux plus propres à la droite et à l’extrême-droite (en bas).')
source(fig, 'Source : ParlaMint-FR 5.0, Assemblée nationale, juin 2017 – juin 2022. * Extrême-droite : 11 député·es, '
            '1,05 M de mots dont 63 % pour\nEmmanuelle Ménard ; petits effectifs. « Ruissellement » : sens hydrologique '
            'écarté (« eaux pluviales et de ruissellement »).', y=0.012,
       html='* Extrême-droite : 11 député·es, 1,05 M de mots dont 63 % pour Emmanuelle Ménard ; petits effectifs.')
enregistre(fig, sys.argv[1])
