# Fiscalité et groupes sociaux à l'Assemblée nationale

Morgane Bona-Pellissier, Marianne Chamboux-Leroux et Achille Lacroix (master 2 pluriTAL)

**[Lire le rapport en ligne](https://crispyfunicular.github.io/parlamint-fiscalite/)** : toutes les requêtes CQL avec leur traduction en langage naturel, un lien vers le résultat de chaque requête dans NoSketchEngine, des figures interactives et les échantillons relus.

> *Quels groupes sociaux sont présentés comme les plus et les moins taxés dans les débats de l'Assemblée nationale, qui tient ces discours, et comment évoluent-ils pendant le premier mandat d'Emmanuel Macron (2017-2022) ?*

## Corpus et méthode

- **Corpus** : [ParlaMint-FR 5.0](https://www.clarin.eu/parlamint), les débats de l'Assemblée nationale pendant la XV<sup>e</sup> législature (27 juin 2017 – 29 juin 2022), soit 55,5 millions de tokens. Les années et les blocs n'ayant pas la même taille, les fréquences sont données en occurrences par million de mots (pmw).
- **Outil** : requêtes CQL sur le [NoSketchEngine de CLARIN.SI](https://www.clarin.si/ske/) (corpus `parlamint50_fr`).
- **Blocs politiques** : gauche, majorité et droite d'après les groupes parlementaires des orateurs (`speaker_party`) ; extrême droite, sans groupe, d'après le nom de ses 11 député·es (`speaker_name`).
- **Évaluation** : pour chaque requête, nous commentons surtout la forme des résultats (précision, rappel, silences), en nous appuyant sur des échantillons de lignes tirées au hasard.

## 1. Comment le vocabulaire fiscal évolue-t-il ?

```
[lemma="impôt|taxe|fiscalité|fiscal"]
```

et une requête par terme suivi : *impôt*, CSG, ISF, IFI, taxe d’habitation, taxe carbone, en cherchant aussi les formes développées (« impôt de solidarité sur la fortune », « contribution climat-énergie »…).

![Évolution du vocabulaire fiscal, 2018-2021, en indice (2018 = 100)](figures/1_vocabulaire_fiscal_indice.svg)

**Évaluation.** Très bonne précision. Les requêtes cherchent aussi les formes développées des sigles (+19 % d’occurrences pour l’ISF, +34 % pour l’IFI), sans compter deux fois « impôt de solidarité sur la fortune (ISF) ». Seules les années complètes (2018-2021) sont comparées, le vocabulaire fiscal se concentrant à l’automne, pendant la session budgétaire.

**Résultat.** Le vocabulaire fiscal baisse de près de moitié entre 2018 et 2021, avec un rebond en 2019 (gilets jaunes, taxe GAFA). L'ISF, pourtant supprimé, reste plus cité que l'IFI.

[Détail de la partie 1](https://crispyfunicular.github.io/parlamint-fiscalite/#partie-1)

## 2. Quels groupes sociaux sont taxés ?

```
[dep="obj|nsubj:pass" & dep_head_lemma="taxer|surtaxer|ponctionner|matraquer|fiscaliser" & pos="NOUN|PROPN|ADJ"]
```

Le complément d'objet (« taxer **les riches** ») ou le sujet passif (« **les retraités** sont ponctionnés ») de cinq verbes, grâce à l'annotation syntaxique du corpus. *Taxer* et *fiscaliser* sont neutres ; *surtaxer*, *ponctionner* et *matraquer* portent un jugement.

![Groupes sociaux présentés comme taxés, selon que le verbe est neutre ou polémique](figures/2_taxes.svg)

**Évaluation.** Très bonne précision syntaxique (50 lignes sur 50 correctes), mais un complément sur quatre seulement désigne un groupe social (388 sur 1 468), d'où un tri manuel. Silences : les pronoms (« les taxer ») et les noms d'action (« la taxation des géants du numérique »).

**Résultat.** On veut taxer les grandes entreprises, les GAFA et les riches, avec le verbe neutre *taxer*, surtout à gauche. On plaint les retraités et les Français d'être « ponctionnés » ou « matraqués », surtout à droite et à l'extrême droite.

[Détail de la partie 2](https://crispyfunicular.github.io/parlamint-fiscalite/#partie-2)

## 3. Quels groupes sociaux sont favorisés ?

```
[lemma="cadeau"] []{0,5} [word="aux|pour"] [pos="DET"]? [lemma="plus"]? [pos="ADJ|NOUN"] within <s/>
```

et une requête par mesure qualifiée de cadeau : suppression de l'ISF, flat tax, CICE, bouclier fiscal.

![Bénéficiaires des « cadeaux » fiscaux, et évolution des mesures qualifiées de cadeaux](figures/4_cadeaux_mesures.svg)

**Évaluation.** La fenêtre élargie gagne 70 % d'occurrences (de 254 à 433), mais ne couvre qu'un tiers des « cadeau(x) » du corpus. Bonne précision, à ceci près que la requête compte les dénégations (« nous n'offrons aucun cadeau aux plus riches ») avec les accusations.

**Résultat.** Les trois quarts des « cadeaux » vont aux riches, aux actionnaires ou aux entreprises. La gauche emploie le mot trois fois sur quatre, la majorité surtout pour le nier. Les mesures visées sont surtout débattues en 2017, puis reculent de 83 à 96 % jusqu'en 2021.

[Détail de la partie 3](https://crispyfunicular.github.io/parlamint-fiscalite/#partie-3)

## 4. Où se situent les groupes parlementaires dans le débat fiscal ?

Fréquence, dans chaque bloc, des groupes sociaux et de quelques marqueurs du débat (« président des riches », « premiers de cordée », « matraquage fiscal »…). Par exemple, pour ne garder que le sens économique de *ruissellement* :

```
[lemma="ruissellement"] within (<s/> !containing [lemma="eau|pluvial|inondation|érosion|sol|crue|boue|gemapi|GEMAPI|imperméabilisation|torrentiel"])
```

![Groupes sociaux et marqueurs du débat fiscal, par bloc politique](figures/5_blocs_groupes_marqueurs.svg)

**Évaluation.** Le sous-corpus d'extrême droite est petit (1,05 M de mots, dont 63 % pour Emmanuelle Ménard) : ses chiffres sont fragiles. Le bruit des groupes sociaux, comptés dès qu'ils apparaissent dans une phrase fiscale, n'est pas mesuré. Le filtre du ruissellement est efficace (20 lignes sur 25 visent la théorie économique).

**Résultat.** La gauche parle huit fois plus des riches que la majorité et la droite, et est presque la seule à employer des slogans contre le gouvernement. La droite et l'extrême droite parlent davantage des retraités et de « matraquage fiscal » ; la majorité, des PME.

[Détail de la partie 4](https://crispyfunicular.github.io/parlamint-fiscalite/#partie-4)

## 5. Évasion fiscale : qui est désigné comme fraudeur et comment sont qualifiées les niches fiscales ?

Fréquence, dans chaque bloc, d'expressions comme « évasion fiscale », « paradis fiscaux », « niches fiscales » ou « fraude sociale », et recherche des fraudeurs désignés :

```
[lemma="évasion|fraude|optimisation|évitement"] [lemma="fiscal"] [word="des|du|de|par"] [pos="DET"]? [lemma="plus"]? [pos="NOUN|PROPN|ADJ"]
```

![Vocabulaire de l'évasion et de la fraude par bloc, et rapport fraude fiscale / fraude sociale](figures/6_evasion_fraude.svg)

**Évaluation.** Très bonne précision pour les expressions figées. La coordination (« la fraude et l'évasion fiscales ») et « la fraude aux prestations » échappent aux requêtes : en les ajoutant, le rapport fraude fiscale / fraude sociale est à peu près divisé par deux, sans changer l'ordre des blocs. La requête sur les fraudeurs a un rappel très faible.

**Résultat.** L'évasion fiscale et les paradis fiscaux sont des thèmes de gauche, et les fraudeurs désignés sont les grandes entreprises. L'extrême droite est le seul bloc à parler davantage de fraude sociale que de fraude fiscale.

[Détail de la partie 5](https://crispyfunicular.github.io/parlamint-fiscalite/#partie-5)

## Contenu du dépôt

- `index.html` : la page publiée, en un seul fichier (figures comprises).
- `Fouille de textes.md` : le rapport source, dont la page est tirée.
- `outils_api/rapport_html.py` : génère `index.html` à partir du rapport source.
- `outils_api/graphe_*.py` et `style_figures.py` : les figures, en SVG.
- `outils_api/resultats/` : les résultats des requêtes (JSON) et les échantillons relus.

Pour régénérer la page :

```
python3 -m venv venv && venv/bin/pip install -r requirements.txt
cd outils_api && ../venv/bin/python rapport_html.py ../index.html
```

## Licence

MIT (voir [LICENSE](LICENSE)).
