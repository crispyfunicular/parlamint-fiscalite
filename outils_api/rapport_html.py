"""Version HTML sobre du rapport, générée à partir de « Fouille de textes.md » (qui n'est pas modifié).

Visible : questions, requêtes CQL, figures, évaluation, fond.
Repliés (un clic pour les ouvrir) : traductions en langage naturel, échantillons relus
(resultats/echantillons_precision.md). À l'impression, tout s'ouvre.
Chaque requête CQL renvoie à son résultat dans NoSketchEngine ; les captures du .md ne sont plus reprises.
Figures : à chaque exécution, les scripts graphe_*.py les régénèrent en SVG (figures/*.svg, sans titre ni
source, voir style_figures.py), insérées telles quelles dans la page à la place des PNG du .md.
Au survol, une infobulle donne ce que la figure n'affiche pas (écart exact à l'Assemblée, effectifs, détail
neutre / polémique, valeurs de l'année).
Le fichier produit est autonome : on peut l'envoyer tel quel.

Usage (depuis outils_api/) : ../venv/bin/python rapport_html.py ../index.html"""
import re, sys, html, subprocess
from pathlib import Path
from urllib.parse import quote
import markdown

ICI = Path(__file__).resolve().parent
MD = ICI.parent / 'Fouille de textes.md'
ECH = ICI / 'resultats' / 'echantillons_precision.md'
FIG = ICI.parent / 'figures'
# Figures du .md (les autres images sont des captures) : script qui la produit, fichier SVG, description
# lue par les lecteurs d'écran. « corpus » n'est pas une image du .md : elle remplace la liste des tailles par année.
FIGURES = {
    'corpus': ('graphe_corpus.py', '0_corpus_annees.svg',
               'Taille du corpus par année, en camembert : 2017 (juin-déc.) 5,65 M de tokens, 2018 13,42 M, '
               '2019 11,93 M, 2020 10,93 M, 2021 11,43 M, 2022 (janv.-juin) 2,19 M'),
    'image1': ('graphe_vocabulaire_indice.py', '1_vocabulaire_fiscal_indice.svg',
               'Évolution du vocabulaire fiscal à l’Assemblée nationale, 2018-2021, en indice (2018 = 100)'),
    'image3': ('graphe_taxes.py', '2_taxes.svg',
               'Groupes sociaux présentés comme taxés, selon que le verbe est neutre ou polémique'),
    'image8': ('graphe_cadeaux.py', '4_cadeaux_mesures.svg',
               'Bénéficiaires des « cadeaux » fiscaux, et évolution des mesures qualifiées de cadeaux'),
    'image11': ('graphe_blocs.py', '5_blocs_groupes_marqueurs.svg',
                'Groupes sociaux et marqueurs du débat fiscal, par bloc politique'),
    'image15': ('graphe_evasion.py', '6_evasion_fraude.svg',
                'Vocabulaire de l’évasion et de la fraude par bloc, et rapport fraude fiscale / fraude sociale'),
}
COLONNE_PX = 736   # largeur de la colonne de texte (46rem) : la plus large des figures la remplit
GARDER_CAPTURES = False   # captures de NoSketchEngine : remplacées par les liens « Voir dans NoSketchEngine »
ECHANTILLON_PAR_PARTIE = {'## 2\\.': 'Requête 2', '## 3\\.': 'Requête 3', '## 4\\.': 'Requête 4'}


NOSKE = 'https://www.clarin.si/ske/#concordance?corpname=parlamint50_fr&tab=advanced&queryselector=cql&cql={}&showresults=1'


def lien_noske(ligne):
    """Après chaque requête CQL de la ligne (code qui commence par [ ou par ( ), un lien vers son résultat."""
    def ajoute(m):
        q = m.group(1)
        if re.match(r'\s*[\[(]', q) and re.search(r'\b(lemma|word|dep|pos|lc)\s*=', q):
            return f'{m.group(0)} [Voir dans NoSketchEngine]({NOSKE.format(quote(q, safe=""))})'
        return m.group(0)
    return re.sub(r'`([^`]+)`', ajoute, ligne)


def exposants(ligne):
    """XVe -> XV<sup>e</sup> (numéral romain d'au moins deux lettres, pour épargner « Le », « Ce »),
    hors des requêtes entre accents graves."""
    morceaux = ligne.split('`')
    morceaux[::2] = [re.sub(r'\b([IVXLC]{2,})e\b', r'\1<sup>e</sup>', m) for m in morceaux[::2]]
    return '`'.join(morceaux)


def replie(titre, corps, classe):
    return f'<details class="{classe}" markdown="1">\n<summary>{titre}</summary>\n\n{corps.strip()}\n\n</details>'


def replier_traductions(lignes):
    """Une traduction va de « → Traduction… » jusqu'à la prochaine requête, image ou titre."""
    fin = re.compile(r'^(#|!\[|`|<details)|^[^`]*: `|^- [^`]*: `')
    out, i = [], 0
    while i < len(lignes):
        l = lignes[i]
        if not l.startswith('→ Traduction en langage naturel'):
            out.append(l); i += 1; continue
        reste = l.split(':', 1)[1].strip()
        bloc = [reste] if reste else []
        i += 1
        while i < len(lignes) and not fin.search(lignes[i]):
            bloc.append(lignes[i]); i += 1
        out += replie('Traduction en langage naturel', '\n'.join(bloc), 'traduction').split('\n') + ['']
    return out


def figures_svg():
    """Régénère chaque figure en SVG avec son script, puis la prépare pour l'insérer dans la page.
    Toutes à la même échelle, pour que leur texte ait partout la même taille."""
    brut = {}
    for img, (script, nom, _) in FIGURES.items():
        subprocess.run([sys.executable, script, str(FIG / nom)], cwd=ICI, check=True)
        s = (FIG / nom).read_text(encoding='utf-8')
        s = s[s.index('<svg'):]                                           # sans en-tête XML ni DOCTYPE
        brut[img] = re.sub(r'<metadata>.*?</metadata>\s*', '', s, flags=re.S)
    largeur = {img: float(re.search(r'width="([\d.]+)pt"', s).group(1)) for img, s in brut.items()}
    echelle = COLONNE_PX / max(largeur.values())
    out = {}
    for img, s in brut.items():
        ids = set(re.findall(r'\bid="([^"]+)"', s))     # identifiants préfixés : uniques dans la page
        s = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{img}-{m.group(1)}"', s)
        s = re.sub(r'(href="#|url\(#)([^")]+)',
                   lambda m: m.group(1) + (f'{img}-{m.group(2)}' if m.group(2) in ids else m.group(2)), s)
        s = s.replace('<style type="text/css">*{', '<style type="text/css">svg.figure *{')  # style limité aux figures
        s = re.sub(r'<svg ([^>]*?)width="[\d.]+pt" height="[\d.]+pt" ', r'<svg \1', s, count=1)
        s = s.replace('<svg ', f'<svg class="figure" role="img" aria-label="{html.escape(FIGURES[img][2])}" '
                               f'style="width: {largeur[img] * echelle:.0f}px" ', 1)
        out[img] = f'<figure class="graphique">\n{s.strip()}\n</figure>'
    return out


def echantillons():
    """Sections de echantillons_precision.md, indexées par leur début de titre (« Requête 2 »…)."""
    if not ECH.exists():
        return {}
    secs = re.split(r'\n(?=## )', ECH.read_text(encoding='utf-8'))
    out = {}
    for s in secs[1:]:
        titre, corps = s.split('\n', 1)
        cle = re.match(r'## (Requête \d)', titre).group(1)
        n = re.search(r'\((\d+) lignes', titre)
        out[cle] = (f'Échantillon relu ({n.group(1)} lignes tirées au hasard)' if n else 'Échantillon relu', corps)
    return out


texte = MD.read_text(encoding='utf-8')
corps, _, defs = texte.partition('\n[image')
defs = '[image' + defs                                   # définitions des images (base64), à la fin
lignes = [l for l in corps.split('\n') if l.strip() != '&nbsp;']
lignes = [l.replace('&nbsp;', '') for l in lignes]
lignes = [lien_noske(exposants(l)) for l in lignes]
lignes = replier_traductions(lignes)
corps = '\n'.join(lignes)

# figures : repère remplacé par le SVG après conversion ; captures retirées (ou repliées si GARDER_CAPTURES)
corps = re.sub(r'^!\[\]\[(image\d+)\]$',
               lambda m: f'FIGURE-{m.group(1)}' if m.group(1) in FIGURES
               else (replie('Capture du concordancier', m.group(0), 'capture') if GARDER_CAPTURES else ''),
               corps, flags=re.M)

# présentation du corpus : la liste des tailles par année cède la place au camembert
corps, n = re.subn(r'\n- 2017 \(juin-déc\.\) : [^\n]*(?:\n- 20\d\d[^\n]*)*', '\nFIGURE-corpus', corps)
assert n == 1, 'liste des tailles par année introuvable'

# échantillons relus : sous l'évaluation de la partie concernée
ECH_SECS = echantillons()
parties = re.split(r'\n(?=## )', corps)
for k, p in enumerate(parties):
    for debut, cle in ECHANTILLON_PAR_PARTIE.items():
        if p.startswith(debut) and cle in ECH_SECS and '**Sur le fond.**' in p:
            titre, contenu = ECH_SECS[cle]
            parties[k] = p.replace('**Sur le fond.**', replie(titre, contenu, 'echantillon') + '\n\n**Sur le fond.**', 1)
corps = '\n'.join(parties)

contenu = markdown.markdown(corps + '\n\n' + defs, extensions=['md_in_html', 'tables', 'sane_lists', 'toc'],
                            output_format='html')
SVG = figures_svg()
contenu = re.sub(r'<p>FIGURE-(\w+)</p>', lambda m: SVG[m.group(1)], contenu)
assert 'FIGURE-' not in contenu
contenu = re.sub(r'<table>', '<div class="tableau"><table>', contenu).replace('</table>', '</table></div>')
contenu = re.sub(r'<p>(<code>[^<]*</code>(?: <a href="https://www\.clarin\.si/ske/#concordance[^"]*">[^<]*</a>)?)</p>',
                 r'<p class="requete">\1</p>', contenu)   # requête seule : compacte
contenu = contenu.replace('<a href="https://www.clarin.si/ske/#concordance', '<a class="noske" href="https://www.clarin.si/ske/#concordance')
contenu = re.sub(r'<a ((?:class="[^"]*" )?href="https?://)', r'<a target="_blank" rel="noopener" \1', contenu)
sommaire = ''.join(f'<li><a href="#{i}">{re.sub("<[^>]+>", "", t)}</a></li>'
                   for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', contenu))
titre = re.search(r'<h1[^>]*>(.*?)</h1>', contenu).group(1)

PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<style>
  body {{ max-width: 46rem; margin: 2.5rem auto; padding: 0 1.25rem; color: #1a1a1a; background: #fff;
         font: 17px/1.6 Georgia, "Times New Roman", serif; }}
  h1 {{ font-size: 1.6rem; line-height: 1.25; margin: 0.4rem 0 1.5rem; }}
  h2 {{ font-size: 1.25rem; margin-top: 2.8rem; padding-top: 0.8rem; border-top: 1px solid #ddd; }}
  h3 {{ font-size: 1.05rem; margin-top: 1.8rem; }}
  h4 {{ font-size: 0.98rem; font-style: italic; font-weight: normal; margin: 1.4rem 0 0.4rem; }}
  a {{ color: #1d4ed8; text-decoration: none; }}
  sup {{ line-height: 0; }}   /* XV<sup>e</sup> : sans écarter les lignes */
  a:hover {{ color: #1e3a8a; }}
  a.noske {{ font-size: 0.85em; white-space: nowrap; margin-left: 0.3em; }}
  code {{ font: 0.82em/1.5 ui-monospace, Menlo, Consolas, monospace; background: #f3f3f3; padding: 0.1em 0.3em;
         border-radius: 3px; overflow-wrap: anywhere; }}
  img {{ max-width: 100%; height: auto; display: block; margin: 1rem auto; }}
  figure.graphique {{ margin: 1.2rem 0 1.4rem; }}
  figure.graphique svg {{ display: block; max-width: 100%; height: auto; margin: 0 auto; }}
  /* survol des figures : la case survolée est cernée, la rangée ou la colonne survolée est teintée */
  svg.figure text {{ pointer-events: none; }}
  svg.figure g.marque:hover path {{ stroke: #191919 !important; stroke-width: 1.5px !important; }}
  svg.figure g.zone path {{ pointer-events: all; }}   /* zone invisible (fill: none) mais survolable */
  svg.figure g.zone:hover path {{ fill: #191919 !important; opacity: 0.07 !important; }}
  .bulle {{ position: fixed; z-index: 10; pointer-events: none; max-width: 24rem; padding: 0.45rem 0.65rem;
           background: #fff; color: #191919; border: 1px solid #d4d4d4; border-radius: 6px;
           box-shadow: 0 2px 8px rgba(0, 0, 0, 0.12); font: 13px/1.45 system-ui, "Segoe UI", sans-serif; }}
  .bulle[hidden] {{ display: none; }}
  .bulle .titre {{ font-weight: 600; margin-bottom: 0.1rem; }}
  .bulle .pastille {{ display: inline-block; width: 0.65rem; height: 0.65rem; border-radius: 2px;
                     margin-right: 0.4rem; vertical-align: -0.05rem; }}
  nav ul {{ list-style: none; padding-left: 0; }}
  nav li {{ margin: 0.15rem 0; }}
  p.requete {{ margin: 0.3rem 0; }}
  nav {{ font-size: 0.95rem; }}
  details {{ margin: 0.5rem 0 0.9rem; }}
  summary {{ cursor: pointer; color: #1d4ed8; font-size: 0.92rem; width: fit-content; }}
  summary:hover {{ color: #1e3a8a; }}
  details[open] > summary {{ margin-bottom: 0.5rem; }}
  details > :not(summary) {{ margin-left: 0.2rem; }}
  details[open] {{ border-left: 2px solid #ddd; padding-left: 0.9rem; }}
  /* captures : plus larges que la colonne de texte, pour que le concordancier reste lisible */
  details.capture img {{ width: min(94vw, 1150px); max-width: none; position: relative; left: 50%;
                         transform: translateX(-50%); border: 1px solid #e5e5e5; }}
  .tableau {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; font-size: 0.78rem; line-height: 1.4; }}
  th, td {{ border-bottom: 1px solid #e5e5e5; padding: 0.3rem 0.5rem; text-align: left; vertical-align: top; }}
  th {{ font-weight: bold; }}
  .auteurs {{ color: #555; font-size: 0.95rem; }}
  @media print {{ body {{ margin: 0; font-size: 11pt; }} summary {{ color: #1a1a1a; }}
                 figure.graphique {{ break-inside: avoid; }} .bulle {{ display: none; }}
                 details {{ border-left: none !important; padding-left: 0 !important; }} }}
</style>
</head>
<body>
{contenu}
<script>
  // à l'impression, tout est déplié ; puis on revient à l'état précédent
  let ouverts = [];
  addEventListener('beforeprint', () => {{
    ouverts = [...document.querySelectorAll('details')].map(d => d.open);
    document.querySelectorAll('details').forEach(d => d.open = true);
  }});
  addEventListener('afterprint', () => document.querySelectorAll('details').forEach((d, i) => d.open = ouverts[i]));

  // infobulles des figures : chaque zone survolable porte son texte (data-info, voir style_figures.py).
  // Première ligne en titre ; « #rrggbb|texte » : ligne précédée d'une pastille de cette couleur.
  const bulle = document.createElement('div');
  bulle.className = 'bulle'; bulle.hidden = true; document.body.append(bulle);
  function remplit(texte) {{
    bulle.replaceChildren();
    texte.split('\\n').forEach((ligne, i) => {{
      const div = document.createElement('div');
      const m = ligne.match(/^(#[0-9a-f]{{6}})\\|(.*)$/i);
      if (m) {{
        const p = document.createElement('span');
        p.className = 'pastille'; p.style.background = m[1];
        div.append(p); ligne = m[2];
      }}
      div.append(ligne);
      if (i === 0) div.className = 'titre';
      bulle.append(div);
    }});
  }}
  function place(e) {{
    const d = 14, r = bulle.getBoundingClientRect();
    let x = e.clientX + d, y = e.clientY + d;
    if (x + r.width > innerWidth - 8) x = e.clientX - d - r.width;
    if (y + r.height > innerHeight - 8) y = e.clientY - d - r.height;
    bulle.style.left = Math.max(4, x) + 'px'; bulle.style.top = Math.max(4, y) + 'px';
  }}
  document.querySelectorAll('svg.figure g.info').forEach(g => {{
    g.addEventListener('pointerenter', e => {{ remplit(g.dataset.info); bulle.hidden = false; place(e); }});
    g.addEventListener('pointermove', place);
    g.addEventListener('pointerleave', () => {{ bulle.hidden = true; }});
  }});
</script>
</body>
</html>
"""
# ligne d'auteurs en tête, sommaire juste après le titre
contenu = re.sub(r'^<p>(.*?pluriTAL.*?)</p>', r'<p class="auteurs">\1</p>', contenu, count=1)
contenu = contenu.replace('</h1>', '</h1>\n<nav><ul>' + sommaire + '</ul></nav>', 1)
Path(sys.argv[1]).write_text(PAGE.format(titre=html.escape(re.sub('<[^>]+>', '', titre)), contenu=contenu),
                             encoding='utf-8')
print('ok', sys.argv[1])
