"""Version HTML sobre du rapport, générée à partir de « Fouille de textes.md » (qui n'est pas modifié).

Page de garde : titre, auteurs, problématique et un bloc par partie (question et première phrase de
« Sur le fond ») ; un clic sur un bloc affiche la partie seule (adresse …#partie-2).
Dans chaque partie, visible : requêtes CQL, figures, évaluation, fond.
Repliés (un clic pour les ouvrir) : traductions en langage naturel, échantillons relus
(resultats/echantillons_precision.md). À l'impression, tout s'ouvre.
Chaque requête CQL renvoie à son résultat dans NoSketchEngine ; les captures du .md ne sont plus reprises.
Figures : à chaque exécution, les scripts graphe_*.py les régénèrent en SVG (figures/*.svg, sans titre ni
source, voir style_figures.py), insérées telles quelles dans la page à la place des PNG du .md.
Au survol, une infobulle donne ce que la figure n'affiche pas (écart exact à l'Assemblée, effectifs, détail
neutre / polémique, valeurs de l'année).
Glossaire (GLOSSAIRE) : dans chaque partie, la première occurrence de chaque sigle (INFOBULLES) est soulignée en
pointillé ; au survol, au toucher ou au clavier, la même infobulle donne sa définition. Toutes les définitions,
sigles et autres termes, sont réunies dans une vue « Glossaire », utile sur téléphone et à l'impression.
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
DEPOT = 'https://github.com/crispyfunicular/parlamint-fiscalite'   # lien en pied de page
# logo GitHub (Octicons « mark-github »), en ligne pour que la page reste autonome
LOGO_GITHUB = ('<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 '
               '3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23'
               '-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87'
               '.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64'
               '-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 '
               '2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 '
               '8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>')

# Glossaire, par groupe : (terme affiché, motif cherché dans le texte de la page, définition).
# Motifs : expressions régulières sans groupe capturant ; seuls servent ceux des sigles (INFOBULLES).
# Un terme qui en contient un autre l'emporte, car il commence plus tôt dans le texte.
GLOSSAIRE = [
    ('Corpus et outils', [
        ('CQL', r'\bCQL\b',
         'Corpus Query Language, langage de requêtes qui cherche des suites de mots dans un corpus annoté, selon leur '
         'forme, leur lemme ou leur catégorie grammaticale.'),
        ('NoSketchEngine', r'\bNoSketchEngine\b',
         'version libre du concordancier Sketch Engine ; ici, celle de CLARIN.SI, qui héberge les corpus ParlaMint.'),
        ('CLARIN.SI', r'\bCLARIN\.SI\b',
         'branche slovène de CLARIN, l’infrastructure européenne de ressources et d’outils pour les langues.'),
        ('ParlaMint', r'\bParlaMint\b',
         'ensemble de corpus de débats parlementaires européens, transcrits, annotés (lemmes, catégories, syntaxe) et '
         'accompagnés d’informations sur les orateur·rices (parti, genre…).'),
        ('token', r'\btokens?\b',
         'unité de découpage du texte (un mot, un nombre ou un signe de ponctuation).'),
        ('pmw', r'\bpmw\b',
         'per million words, soit le nombre d’occurrences par million de mots, pour comparer des années ou des blocs '
         'de tailles différentes.'),
        ('lemme, lemmatisation', r'\blemm(?:es?|atisation)\b',
         'forme de base d’un mot, qui regroupe toutes ses formes (« impôts » → impôt, « taxées » → taxer) ; la '
         'lemmatisation l’attribue automatiquement à chaque mot du corpus.'),
        ('dépendances universelles', r'\bdépendances universelles\b',
         'en anglais Universal Dependencies, annotation syntaxique qui relie chaque mot à celui dont il dépend, en '
         'nommant la relation (objet, sujet passif…).'),
        ('recherche de surface', r'\brecherche de surface\b',
         'requête sur la suite des mots telle qu’elle apparaît dans le texte, sans l’annotation syntaxique.'),
        ('fenêtre', r'\b[Ff]enêtre\b',
         'nombre de mots quelconques permis entre deux éléments d’une requête ; []{0,5} accepte de zéro à cinq mots.'),
        ('précision', r'\b[Pp]récision\b',
         'part des résultats d’une requête qui correspondent bien à ce que l’on cherche ; plus elle est haute, moins '
         'il y a de bruit.'),
        ('rappel', r'\b[Rr]appel\b',
         'part de ce que l’on cherche dans le corpus que la requête retrouve ; plus il est haut, moins il y a de '
         'silences.'),
        ('bruit', r'\b[Bb]ruit\b',
         'résultats trouvés à tort par une requête.'),
        ('silence', r'\b[Ss]ilences?\b',
         'occurrence pertinente que la requête ne trouve pas.'),
        ('indice (2018 = 100)', r'\bindice\b',
         'valeur rapportée à celle de 2018, fixée à 100 ; 50 veut dire que la fréquence a été divisée par deux.'),
    ]),
    ('Fiscalité', [
        ('session budgétaire', r'\bsession budgétaire\b',
         'période de l’automne où le Parlement examine le projet de loi de finances, c’est-à-dire le budget de '
         'l’année suivante.'),
        ('CSG', r'\bCSG\b',
         'contribution sociale généralisée, prélèvement sur la plupart des revenus, qui finance la Sécurité sociale ; '
         'sa hausse de 1,7 point en 2018 a touché les retraité·es.'),
        ('ISF', r'\bISF\b',
         'impôt de solidarité sur la fortune, sur l’ensemble du patrimoine des ménages les plus aisés ; remplacé par '
         'l’IFI en 2018.'),
        ('IFI', r'\bIFI\b',
         'impôt sur la fortune immobilière, qui depuis 2018 ne taxe plus que le patrimoine immobilier.'),
        ('taxe d’habitation', r'\b[Tt]axes? d[\'’]habitation\b',
         'impôt local payé par les occupant·es d’un logement ; supprimé pour les résidences principales, par étapes, '
         'de 2018 à 2023.'),
        ('taxe carbone', r'\b[Tt]axes? carbone\b',
         'part des taxes sur l’énergie calculée sur les émissions de CO₂ (« contribution climat-énergie ») ; sa '
         'hausse prévue pour 2019 a été abandonnée face aux gilets jaunes.'),
        ('flat tax, PFU', r'\bPFU\b',
         'prélèvement forfaitaire unique, taux unique de 30 % sur les revenus du capital (intérêts, dividendes, '
         'plus-values), en place depuis 2018.'),
        ('CICE', r'\bCICE\b',
         'crédit d’impôt pour la compétitivité et l’emploi, accordé aux entreprises selon leur masse salariale '
         '(2013-2018) ; remplacé en 2019 par une baisse durable des cotisations patronales.'),
        ('bouclier fiscal', r'\b[Bb]ouclier fiscal\b',
         'plafonnement des impôts directs d’un ménage à une part de ses revenus (50 % à partir de 2007) ; créé en '
         '2006, supprimé en 2011.'),
        ('GAFA, GAFAM', r'\bGAFAM?\b',
         'les géants du numérique, Google, Apple, Facebook, Amazon (et Microsoft).'),
        ('taxe GAFA', r'\b[Tt]axe GAFA\b',
         'taxe française de 3 % sur le chiffre d’affaires de certains services numériques des très grandes '
         'entreprises, votée en 2019.'),
        ('PME', r'\bPME\b',
         'petites et moyennes entreprises, de moins de 250 salarié·es.'),
        ('niche fiscale', r'\b[Nn]iches? fiscales?\b',
         'avantage fiscal (réduction, crédit d’impôt, exonération) qui déroge à la règle commune, pour encourager une '
         'activité ou aider un public.'),
        ('fraude fiscale', r'\b[Ff]raudes? fiscales?\b',
         'fait d’enfreindre la loi pour payer moins d’impôts, par exemple en dissimulant des revenus.'),
        ('optimisation fiscale', r'\b[Oo]ptimisation fiscale\b',
         'réduction de l’impôt par des moyens légaux, souvent par des montages entre pays.'),
        ('évasion fiscale', r'\b[ÉéEe]vasion fiscale\b',
         'fait de soustraire des revenus ou des bénéfices à l’impôt d’un pays, en les déplaçant à l’étranger ; '
         'recouvre selon les cas la fraude et l’optimisation.'),
        ('paradis fiscal', r'\b[Pp]aradis fisca(?:l|ux)\b',
         'pays ou territoire à fiscalité très faible et peu transparent, vers lequel on transfère des revenus ou des '
         'bénéfices.'),
        ('dumping fiscal, concurrence fiscale', r'\b[Dd]umping\b|\b[Cc]oncurrence fiscale\b',
         'baisse des impôts par un État pour attirer entreprises et capitaux aux dépens des autres.'),
        ('verrou de Bercy', r'\b[Vv]errou de Bercy\b',
         'monopole du ministère de l’Économie et des Finances (« Bercy ») pour décider des poursuites pénales pour '
         'fraude fiscale ; assoupli en 2018.'),
        ('fraude sociale', r'\b[Ff]raudes? sociales?\b',
         'fraude aux prestations sociales (allocations, aides) ou aux cotisations sociales, notamment par le travail '
         'dissimulé.'),
    ]),
    ('Expressions du débat', [
        ('gilets jaunes', r'\bgilets jaunes\b',
         'mouvement de protestation né en novembre 2018 contre la hausse des taxes sur les carburants.'),
        ('président des riches', r'\bprésident des riches\b',
         'surnom donné par leurs opposant·es à Nicolas Sarkozy, puis à Emmanuel Macron après la suppression de l’ISF.'),
        ('premiers de cordée', r'\b[Pp]remiers de cordée\b',
         'image employée par Emmanuel Macron en 2017 pour les personnes qui réussissent et « tirent » les autres ; '
         'reprise ironiquement par l’opposition.'),
        ('théorie du ruissellement', r'\bthéorie du ruissellement\b',
         'idée selon laquelle l’enrichissement des plus aisé·es finit par profiter à toute la société ; citée surtout '
         'pour la critiquer.'),
    ]),
]
INTRO_GLOSSAIRE = ('Les termes et sigles techniques du rapport, en quelques mots. Dans les parties, les sigles sont '
                   'soulignés en pointillé à leur première apparition : survolez-les ou touchez-les pour afficher leur '
                   'définition.')
RESUME_GLOSSAIRE = 'Les termes et sigles techniques du rapport, en quelques mots.'
ENTREES = [e for _, groupe in GLOSSAIRE for e in groupe]
# soulignés dans les parties, avec infobulle : les sigles seulement ; les autres termes sont dans la vue Glossaire
INFOBULLES = {'CQL', 'pmw', 'CSG', 'ISF', 'IFI', 'flat tax, PFU', 'CICE', 'GAFA, GAFAM', 'PME'}
assert INFOBULLES <= {t for t, _, _ in ENTREES}, INFOBULLES - {t for t, _, _ in ENTREES}
MOTIF_TERMES = re.compile('|'.join(f'(?P<t{i}>{motif})' for i, (t, motif, _) in enumerate(ENTREES)
                                   if t in INFOBULLES))
# pas de soulignement dans le code, les liens, les titres, les replis, les figures ni les tableaux
SANS_TERMES = {'a', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'summary', 'details', 'figure', 'svg', 'table',
               'style', 'script'}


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
titre = re.search(r'<h1[^>]*>(.*?)</h1>', contenu).group(1)
contenu = re.sub(r'^<p>(.*?pluriTAL.*?)</p>', r'<p class="auteurs">\1</p>', contenu, count=1)   # ligne d'auteurs
RESUME_CORPUS = ('ParlaMint-FR 5.0 : les débats de la XV<sup>e</sup> législature (55,5 M de tokens) '
                 'et la définition des quatre blocs politiques.')


def texte_seul(h):
    return html.unescape(re.sub('<[^>]+>', '', h)).strip()


def phrase(d):
    return d[0].upper() + d[1:]


def termes(h):
    """Souligne, dans le html d'une vue, la première occurrence de chaque sigle du glossaire (hors SANS_TERMES).
    Le terme porte sa définition (data-info, première ligne en titre), que le script de la page affiche."""
    vus, profondeur, out = set(), 0, []

    def souligne(m):
        i = int(m.lastgroup[1:])
        if i in vus:
            return m.group(0)
        vus.add(i)
        t, _, d = ENTREES[i]
        return (f'<span class="terme" tabindex="0" data-info="{html.escape(t)}&#10;{html.escape(phrase(d))}">'
                f'{m.group(0)}</span>')

    for morceau in re.split(r'(<[^>]+>)', h):
        if morceau.startswith('<'):
            balise = re.match(r'<(/?)([a-zA-Z0-9]+)', morceau)
            if balise and balise.group(2).lower() in SANS_TERMES and not morceau.endswith('/>'):
                profondeur += -1 if balise.group(1) else 1
            out.append(morceau)
        else:
            out.append(MOTIF_TERMES.sub(souligne, morceau) if profondeur == 0 else morceau)
    assert profondeur == 0, profondeur
    return ''.join(out)


def vue_glossaire():
    groupes = ''.join(f'<h3>{html.escape(g)}</h3>\n<dl class="glossaire">\n'
                      + ''.join(f'<dt>{html.escape(t)}</dt><dd>{html.escape(phrase(d))}</dd>\n' for t, _, d in entrees)
                      + '</dl>\n' for g, entrees in GLOSSAIRE)
    return f'<h2 id="glossaire-liste">Glossaire</h2>\n<p>{INTRO_GLOSSAIRE}</p>\n{groupes}'


def pages(contenu):
    """Page de garde (titre, auteurs, problématique, un bloc par partie) et une vue par partie, que le script
    de la page affiche seule quand on clique sur son bloc (adresse …#partie-2). Sans script, et à l'impression,
    tout se lit à la suite."""
    tete, *secs = re.split(r'(?=<h2 )', contenu)
    problematique, conclusion, vues = '', '', []   # vue : (id, étiquette, titre, résumé, html)
    for s in secs:
        m = re.match(r'<h2 id="([^"]+)">(.*?)</h2>', s)
        t, corps = texte_seul(m.group(2)), s[m.end():]
        num = re.match(r'(\d+)\.\s*(.*)', t)
        if m.group(1) == 'introduction':   # problématique sur la page de garde, le reste dans « Corpus et méthode »
            h3 = re.split(r'(?=<h3 )', corps)
            problematique = ''.join(h3[:2])
            vues.append(('corpus', 'Introduction', 'Corpus et méthode', RESUME_CORPUS,
                         '<h2 id="corpus-et-methode">Corpus et méthode</h2>\n' + ''.join(h3[2:])))
        elif num:                           # résumé du bloc : première phrase de « Sur le fond »
            fond = re.search(r'<strong>Sur le fond\.</strong>\s*(.+?[.!?])(?=\s|</p>)', corps, re.S)
            vues.append((f'partie-{num.group(1)}', f'Partie {num.group(1)}', num.group(2),
                         fond.group(1) if fond else '', s))
        elif texte_seul(corps):             # conclusion, une fois rédigée : sous les blocs
            conclusion += s
    vues = [v[:4] + (termes(v[4]),) for v in vues]
    vues.append(('glossaire', 'Annexe', 'Glossaire', RESUME_GLOSSAIRE, vue_glossaire()))
    libelle = lambda v: f'{v[1][7:]}. {v[2]}' if v[0].startswith('partie') else v[2]
    blocs = ''.join(f'<a class="bloc{" large" if v[0] == "corpus" else ""}" href="#{v[0]}">'
                    f'<span class="num">{v[1]}</span><span class="question">{html.escape(v[2])}</span>'
                    + (f'<span class="resume">{v[3]}</span>' if v[3] else '') + '</a>\n' for v in vues)
    sections = []
    for k, v in enumerate(vues):
        prec, suiv = (vues[k - 1] if k else None), (vues[k + 1] if k + 1 < len(vues) else None)
        nav = ('<nav class="navparties">'
               + (f'<a href="#{prec[0]}">← {html.escape(libelle(prec))}</a>' if prec else '')
               + (f'<a class="suivante" href="#{suiv[0]}">{html.escape(libelle(suiv))} →</a>' if suiv else '')
               + '</nav>')
        sections.append(f'<section class="vue" id="{v[0]}" data-titre="{html.escape(libelle(v))}">\n'
                        f'<p class="retour"><a href="#">← Toutes les parties</a></p>\n{v[4].strip()}\n{nav}\n</section>')
    return (f'<div id="accueil">\n{tete.strip()}\n{problematique.strip()}\n<div class="blocs">\n{blocs}</div>\n'
            f'{conclusion.strip()}\n</div>\n' + '\n'.join(sections))


contenu = pages(contenu)
assert contenu.count('class="vue"') == 7, contenu.count('class="vue"')

PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<script>document.documentElement.classList.add('js')   // sans script, tout reste visible à la suite</script>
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
  p.requete {{ margin: 0.3rem 0; }}
  /* termes du glossaire : soulignés en pointillé, définition dans la même bulle que les figures */
  .terme {{ text-decoration: underline dotted #8f8f8f; text-decoration-thickness: 1px; text-underline-offset: 0.2em;
           cursor: help; border-radius: 2px; }}
  .terme:hover, .terme:focus-visible {{ background: #eef2ff; text-decoration-color: #1d4ed8; outline: none; }}
  dl.glossaire {{ margin: 0.4rem 0 1.4rem; }}
  dl.glossaire dt {{ font-weight: bold; margin-top: 0.75rem; }}
  dl.glossaire dd {{ margin: 0.1rem 0 0; }}
  /* page de garde : un bloc par partie ; la partie cliquée s'affiche seule */
  .js .vue, .js #accueil:not(.active) {{ display: none; }}
  .js .vue.active {{ display: block; }}
  .blocs {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(19rem, 1fr)); gap: 0.9rem;
           margin: 1.8rem 0 2rem; }}
  a.bloc {{ display: block; padding: 0.85rem 1.1rem 0.95rem; border: 1px solid #ddd; border-radius: 8px;
           color: #1a1a1a; background: #fff; transition: border-color 0.15s, box-shadow 0.15s; }}
  a.bloc:hover, a.bloc:focus-visible {{ color: #1a1a1a; border-color: #1d4ed8;
                                       box-shadow: 0 2px 10px rgba(29, 78, 216, 0.12); outline: none; }}
  a.bloc.large {{ grid-column: 1 / -1; }}
  .bloc .num {{ display: block; margin-bottom: 0.2rem; color: #1d4ed8; font-size: 0.78rem; font-weight: bold;
               letter-spacing: 0.05em; text-transform: uppercase; }}
  .bloc .question {{ display: block; font-size: 1.02rem; font-weight: bold; line-height: 1.35; }}
  .bloc .resume {{ display: block; margin-top: 0.45rem; color: #555; font-size: 0.9rem; line-height: 1.5; }}
  .retour {{ margin: 0 0 0.6rem; font-size: 0.92rem; }}
  .vue > h2 {{ margin-top: 0.4rem; padding-top: 0; border-top: none; }}
  .navparties {{ display: flex; flex-wrap: wrap; gap: 0.6rem 1.5rem; margin-top: 2.5rem; padding-top: 0.8rem;
                border-top: 1px solid #ddd; font-size: 0.92rem; }}
  .navparties .suivante {{ margin-left: auto; text-align: right; }}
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
  /* pied de page, visible sur la page de garde comme dans chaque partie */
  footer {{ margin-top: 3rem; padding-top: 0.9rem; border-top: 1px solid #ddd; font-size: 0.9rem; }}
  footer a {{ display: inline-flex; align-items: center; gap: 0.45rem; color: #555; }}
  footer a:hover {{ color: #1a1a1a; }}
  footer svg {{ width: 1.2em; height: 1.2em; }}
  @media print {{ body {{ margin: 0; font-size: 11pt; }} summary {{ color: #1a1a1a; }}
                 figure.graphique {{ break-inside: avoid; }} .bulle {{ display: none; }}
                 .terme {{ text-decoration: none; }}
                 #accueil, .vue {{ display: block !important; }} .blocs, .retour, .navparties {{ display: none; }}
                 .vue > h2 {{ margin-top: 2.8rem; padding-top: 0.8rem; border-top: 1px solid #ddd; }}
                 details {{ border-left: none !important; padding-left: 0 !important; }} }}
</style>
</head>
<body>
{contenu}
<footer><a href="{depot}">{logo}Code source sur GitHub</a></footer>
<script>
  // page de garde ou partie seule, selon l'adresse (…#partie-2) : le bouton Retour du navigateur fonctionne
  const accueil = document.getElementById('accueil'), vues = [accueil, ...document.querySelectorAll('.vue')];
  const titreDoc = document.title;
  function montre() {{
    const id = decodeURIComponent(location.hash.slice(1));
    const cible = id ? document.getElementById(id) : null;
    const vue = cible ? (cible.closest('.vue') || accueil) : accueil;
    vues.forEach(v => v.classList.toggle('active', v === vue));
    document.title = vue === accueil ? titreDoc : vue.dataset.titre + ' — ' + titreDoc;
    if (cible && cible !== vue) cible.scrollIntoView(); else scrollTo(0, 0);
  }}
  addEventListener('hashchange', montre);
  montre();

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

  // termes du glossaire : la même bulle, près de la souris au survol ; sous le terme au clavier ou au toucher,
  // jusqu'à ce que le terme perde le focus (toucher ailleurs, Tab, Échap, défilement)
  function sousTerme(el) {{
    remplit(el.dataset.info); bulle.hidden = false;
    const r = el.getBoundingClientRect(), b = bulle.getBoundingClientRect();
    let x = Math.min(r.left, innerWidth - b.width - 8), y = r.bottom + 6;
    if (y + b.height > innerHeight - 8) y = r.top - 6 - b.height;
    bulle.style.left = Math.max(4, x) + 'px'; bulle.style.top = Math.max(4, y) + 'px';
  }}
  document.querySelectorAll('.terme').forEach(el => {{
    el.addEventListener('pointerenter', e => {{
      if (e.pointerType === 'mouse') {{ remplit(el.dataset.info); bulle.hidden = false; place(e); }}
    }});
    el.addEventListener('pointermove', e => {{ if (e.pointerType === 'mouse') place(e); }});
    el.addEventListener('pointerleave', e => {{ if (e.pointerType === 'mouse') bulle.hidden = true; }});
    el.addEventListener('focus', () => {{ if (el.matches(':focus-visible')) sousTerme(el); }});
    el.addEventListener('click', e => {{ if (e.pointerType !== 'mouse') sousTerme(el); }});
    el.addEventListener('blur', () => {{ bulle.hidden = true; }});
    el.addEventListener('keydown', e => {{ if (e.key === 'Escape') el.blur(); }});
  }});
  addEventListener('scroll', () => {{
    if (document.activeElement && document.activeElement.classList.contains('terme')) document.activeElement.blur();
  }}, {{ passive: true }});
</script>
</body>
</html>
"""
Path(sys.argv[1]).write_text(PAGE.format(titre=html.escape(re.sub('<[^>]+>', '', titre)), contenu=contenu,
                                         depot=DEPOT, logo=LOGO_GITHUB), encoding='utf-8')
print('ok', sys.argv[1])
