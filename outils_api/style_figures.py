"""Style commun des figures (même charte que graphe_vocabulaire.py) et petites fonctions de dessin.

Deux sorties, selon l'extension du fichier demandé :
- .png : figure complète (titre, sous-titre, source), 200 dpi, comme dans le Google Doc ;
- .svg : version pour le rapport HTML (rapport_html.py l'insère dans la page). Sans titre principal ni
  mention de la source, que le rapport donne déjà ; seules les notes utiles à la lecture restent.
  Texte gardé comme texte (sélectionnable), marges rognées."""
import sys
from html import escape as _echappe
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import PathPatch
from matplotlib.path import Path

# Palette de référence, thème clair
SURFACE, TEXT, TEXT2 = '#ffffff', '#191919', '#666666'
GRID, BASELINE = '#e7e7e7', '#c2c2c2'
BLUE, ORANGE = '#257de0', '#f47230'          # emplacements catégoriels 1 et 2
# Divergente bleu <-> rouge, milieu gris neutre (sous-représenté <-> sur-représenté)
DIVERGING = LinearSegmentedColormap.from_list(
    'bleu_rouge', ['#1757ac', '#519ced', '#b6d5f8', '#efefef', '#f6b3b3', '#ec4647', '#b42a2b'])
POUR_HTML = len(sys.argv) > 1 and sys.argv[1].endswith('.svg')
# En SVG, la figure s'affiche à environ 100 px par pouce dans la colonne du rapport : les écarts de 2 px
# et les arrondis de 4 px, calculés en pixels de la figure, restent alors à peu près de 2 et 4 px à l'écran.
DPI = 100 if POUR_HTML else 200

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'text.color': TEXT,
                     'axes.edgecolor': BASELINE, 'xtick.color': TEXT2, 'ytick.color': TEXT2,
                     'axes.labelcolor': TEXT2, 'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE,
                     'svg.fonttype': 'none', 'svg.hashsalt': 'parlamint'})


def enregistre(fig, chemin):
    """PNG 200 dpi, ou SVG rogné pour le rapport HTML. DejaVu Sans manque sous Windows et macOS :
    Verdana, de chasse très proche, prend le relais."""
    if chemin.endswith('.svg'):
        fig.savefig(chemin, format='svg', bbox_inches='tight', pad_inches=0.04, facecolor=SURFACE,
                    metadata={'Date': None})
        with open(chemin, encoding='utf-8') as f:
            s = f.read()
        for gid, (texte, genre) in _INFOS.items():   # infobulles : texte porté par la zone survolée
            a = f'<g id="{gid}">'
            assert s.count(a) == 1, gid
            s = s.replace(a, f'<g id="{gid}" class="info {genre}" data-info="'
                             + _echappe(texte, quote=True).replace('\n', '&#10;') + '">')
        with open(chemin, 'w', encoding='utf-8') as f:
            f.write(s.replace("font-family: 'DejaVu Sans'", "font-family: 'DejaVu Sans', Verdana, sans-serif"))
    else:
        fig.savefig(chemin, dpi=DPI, facecolor=SURFACE)
    print('ok', chemin)


def fr(x, dec=1):
    """Nombre au format français : 1 234,5."""
    return f'{x:,.{dec}f}'.replace(',', ' ').replace('.', ',')


def axes_sobres(ax, grid_axis='x'):
    ax.grid(axis=grid_axis, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ('top', 'right', 'left', 'bottom'):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis='both', length=0, labelsize=7, pad=3)


def barre_h(ax, y, x0, x1, h, color, arrondi_px=4):
    """Barre horizontale de x0 à x1 : extrémité droite arrondie (4 px), côté ligne de base carré.
    À appeler après avoir fixé les limites des axes et la taille de la figure."""
    if x1 <= x0:
        return
    fig = ax.figure
    bbox = ax.get_window_extent()
    px_x = bbox.width / (ax.get_xlim()[1] - ax.get_xlim()[0])     # pixels par unité en x
    px_y = bbox.height / abs(ax.get_ylim()[1] - ax.get_ylim()[0])  # pixels par unité en y
    rx = min(arrondi_px / px_x, (x1 - x0))
    ry = min(arrondi_px / px_y, h / 2)
    y0, y1 = y - h / 2, y + h / 2
    k = 0.5523  # approximation du quart de cercle par une courbe de Bézier
    verts = [(x0, y0), (x1 - rx, y0),
             (x1 - rx + k * rx, y0), (x1, y0 + ry - k * ry), (x1, y0 + ry),
             (x1, y1 - ry),
             (x1, y1 - ry + k * ry), (x1 - rx + k * rx, y1), (x1 - rx, y1),
             (x0, y1), (x0, y0)]
    codes = [Path.MOVETO, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO,
             Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor=color, edgecolor='none', zorder=2))


def encre_sur(rgb):
    """Texte blanc ou presque noir selon la luminance du fond."""
    r, g, b = to_rgb(rgb)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return '#0b0b0b' if lum > 0.55 else '#ffffff'


def entete(fig, titre, sous_titre, x=0.03):
    if POUR_HTML:   # le rapport donne déjà le titre de la partie
        return
    fig.text(x, 0.975, titre, fontsize=10.5, fontweight='bold', color=TEXT, va='top')
    fig.text(x, 0.938, sous_titre, fontsize=7.5, color=TEXT2, va='top', linespacing=1.4)


def source(fig, texte, x=0.03, y=0.018, html=None):
    """html : la note gardée dans la version SVG (par défaut, aucune : la source figure dans le rapport)."""
    if POUR_HTML:
        if not html:
            return
        texte = html
    fig.text(x, y, texte, fontsize=6.5, color=TEXT2, va='bottom', linespacing=1.4)


# ------------------------------------------------------------------ carte de chaleur blocs × lignes
import math as _math
from matplotlib.colors import Normalize as _Normalize
from matplotlib.patches import Rectangle as _Rectangle

NORM_RAPPORT = _Normalize(-2, 2)  # log2 du rapport à la moyenne : de ÷ 4 à × 4


def log_rapport(v, ref):
    return max(-2, min(2, _math.log2(v / ref))) if v > 0 else -2


def penche_gauche(valeurs, ref):
    """Ordre des lignes : écart de la gauche moins celui de la droite et de l'extrême-droite."""
    return log_rapport(valeurs['Gauche'], ref) - (log_rapport(valeurs['Droite'], ref)
                                                  + log_rapport(valeurs['Extrême-droite'], ref)) / 2


def grille(fig, ax, rows, cols, dec, titre, sous, etoile='Extrême-droite'):
    """rows : (étiquette, {colonne: valeur}, valeur de référence). Case : valeur ; couleur : rapport à la référence."""
    n = len(rows)
    ax.set_xlim(0, len(cols)); ax.set_ylim(n, 0)
    ax.axis('off')
    fig.canvas.draw()
    bb = ax.get_window_extent()
    gx, gy = 2 / (bb.width / len(cols)), 2 / (bb.height / n)   # 2 px de surface entre les cases
    for i, (lab, v, ref, *brut) in enumerate(rows):   # brut (facultatif) : {colonne: effectif}
        ax.text(-0.08, i + 0.5, lab, ha='right', va='center', fontsize=7.5, color=TEXT)
        for j, k in enumerate(cols):
            col = DIVERGING(NORM_RAPPORT(log_rapport(v[k], ref)))
            case = ax.add_patch(_Rectangle((j + gx / 2, i + gy / 2), 1 - gx, 1 - gy, facecolor=col, edgecolor='none'))
            ax.text(j + 0.5, i + 0.5, fr(v[k], dec), ha='center', va='center', fontsize=7, color=encre_sur(col))
            info(case, f'{lab} · {k}\n{fr(v[k], dec)} {sous}\n{ecart(v[k], ref, dec)}'
                       + (f'\nEffectif : {nb(brut[0][k], sous.split()[0])}' if brut else ''), 'marque')
    for j, k in enumerate(cols):
        ax.text(j + 0.5, -0.25, k + (' *' if k == etoile else ''), ha='center', va='bottom', fontsize=7.5, color=TEXT2)
    fig.text(0.03, ax.get_position().y1 + 0.052, titre, fontsize=8.5, fontweight='bold', color=TEXT)
    fig.text(0.03, ax.get_position().y1 + 0.031, sous, fontsize=7, color=TEXT2)


def legende_rapport(fig, x, y, w):
    """Échelle de couleur divergente, graduée en rapports à la moyenne."""
    lg = fig.add_axes([x, y, w, 0.014])
    larg = 4 / 199 * (2 if POUR_HTML else 1) + 0.001   # en SVG, chaque bande chevauche la suivante : pas de liseré
    for i in range(200):
        t = -2 + 4 * i / 199
        lg.add_patch(_Rectangle((t, 0), larg, 1, facecolor=DIVERGING(NORM_RAPPORT(t)), edgecolor='none'))
    lg.set_xlim(-2, 2); lg.set_ylim(0, 1); lg.set_yticks([])
    lg.set_xticks([-2, -1, 0, 1, 2])
    lg.set_xticklabels(['÷ 4', '÷ 2', 'moyenne', '× 2', '× 4'], fontsize=7, color=TEXT2)
    for s in lg.spines.values():
        s.set_visible(False)
    lg.tick_params(length=0, pad=3)
    fig.text(x, y + 0.021, 'Couleur : fréquence dans le bloc rapportée à celle de toute l’Assemblée',
             fontsize=7, color=TEXT2)


# ------------------------------------------------------------------ infobulles (rapport HTML seulement)
# Chaque zone survolable est un groupe SVG qui porte son texte (data-info) ; rapport_html.py affiche la bulle.
# Première ligne : titre. « #rrggbb|texte » : ligne précédée d'une pastille de cette couleur.
_INFOS = {}


def info(artiste, texte, genre='marque'):
    """genre : « marque » (la case elle-même, soulignée au survol) ou « zone » (bande invisible, teintée)."""
    if POUR_HTML:
        gid = f'info-{len(_INFOS)}'
        artiste.set_gid(gid)
        _INFOS[gid] = (texte, genre)
    return artiste


def _zone(ax, xy, w, h, transform, texte):
    if POUR_HTML:
        r = _Rectangle(xy, w, h, transform=transform, facecolor=TEXT, edgecolor='none', alpha=0, zorder=10,
                       clip_on=False)
        r.set_in_layout(False)            # n'intervient pas dans le rognage de la figure
        ax.add_artist(r)
        info(r, texte, 'zone')


def rangee(ax, y0, y1, texte, gauche=0.01):
    """Zone de survol d'une rangée de barres, étiquette comprise (de « gauche », en fraction de la figure, au bord droit)."""
    pos = ax.get_position()
    x0 = (gauche - pos.x0) / pos.width
    _zone(ax, (x0, y0), 1 - x0, y1 - y0, ax.get_yaxis_transform(), texte)


def colonne(ax, x0, x1, texte):
    """Zone de survol d'une colonne (une année), sur toute la hauteur du graphique."""
    lo, hi = ax.get_xlim()
    x0, x1 = max(x0, lo), min(x1, hi)
    _zone(ax, (x0, 0), x1 - x0, 1, ax.get_xaxis_transform(), texte)


def nb(n, nom):
    """« 1 234 occurrences », « 1 occurrence »."""
    return f'{fr(n, 0)} {nom if n > 1 else nom.rstrip("s")}'


def ecart(v, ref, dec=1):
    """Écart à toute l'Assemblée, en clair (la couleur des cartes est plafonnée à × 4 et ÷ 4)."""
    tous = f'toute l’Assemblée ({fr(ref, dec)})'
    if v == 0:
        return f'Absent de ce bloc ; {tous}'
    r = v / ref
    if 0.95 <= r <= 1.05:
        return f'Comme {tous}'
    return f'{fr(r)} fois plus que {tous}' if r > 1 else f'{fr(1 / r)} fois moins que {tous}'
