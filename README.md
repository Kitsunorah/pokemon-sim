# pokemon-sim

Simulateur d'ouverture de boosters Pokémon, jumeau de [booster-sim](https://github.com/Kitsunorah/booster-sim). Projet de fan, usage personnel, non officiel. En ligne : https://kitsunorah.github.io/pokemon-sim/

- `pk.json` : 41 extensions (17 d'Épée et Bouclier, 16 d'Écarlate et Violet, 8 de Méga-Évolution), 8 088 cartes, recettes et taux (relevés de la communauté, aucun taux officiel).
- `packs/pk/` : visuels des sachets.
- `outils/gen_pk.py` : refait `pk.json` depuis les bases publiques (sources et suppositions dans l'en-tête).
- `outils/build.py BOOSTER_SIM SORTIE` : construit l'appli avec le moteur de booster-sim, sans modifier booster-sim.

## Le Pokédex

- `pokedex.js`, `pokedex.css` : la page et les fiches, placées dans l'appli par `build.py`. Tout se déduit de la collection ; `HUB.dx` ne garde que les dates et les portraits choisis.
- `dex.json`, `images/dex/` : 1 025 espèces (nom, catégorie, types, lignée) et leurs silhouettes, faits par `outils/gen_dex.py` depuis PokeAPI. À refaire quand une nouvelle génération sort.
- Lien carte vers Pokémon : 5e colonne des cartes de `pk.json`, écrite par `gen_pk.py` (numéros de TCGdex).

## Les trésors

- `tresors.js`, `tresors.css` : la page des sleeves (dos des cartes) et du médaillier, avec le pile ou face du jour. État dans `HUB.tr`.
- `tresors.json`, `images/sleeves/`, `images/pieces/` : la sélection, faite par `outils/gen_tresors.py CACHE` (sources et règles d'accès dans l'en-tête). Nouvelle extension : une ligne de plus dans `EXT`.

## Les promos et les Coffrets Dresseur d'Élite

- `promos.js`, `promos.css` : deux onglets de plus dans les trésors. Un tiroir de promos par bloc (scellé, puis ouvert par des missions), et les coffrets. État dans `HUB.pr` et `HUB.et`.
- `promos.json`, `images/coffrets/` : 636 promos et 41 coffrets, faits par `outils/gen_promos.py CACHE` (sources et inventions assumées dans l'en-tête). `build.py` ajoute les promos à `pk.json` comme extensions hors booster (`PR-EB`, `PR-EV`, `PR-ME`).
- Nouvelle extension : sa ligne dans `EXT` (gen_tresors.py), puis dans `COFFRETS` (gen_promos.py), avec un cache vide pour voir aussi les nouvelles promos.

Pokémon © Nintendo, Creatures Inc., GAME FREAK inc.

## L'hermine

- `hermine.js` : tout ce qu'elle dit (à découvrir en jouant). `build.py` branche ces textes à la place de ceux du lièvre.
- `outils/gen_hermine.py planche.png` : détoure la planche d'expressions, puis fabrique les icônes provisoires (`icones/`).
- `outils/gen_decor.py BOOSTER_SIM DOSSIER` : décor de nuit d'origine, plus les versions aube, jour et couchant.
- `images/pk-back.webp` : dos de carte officiel, depuis tcg.pokemon.com.
- `docs/` : appli construite par `outils/build.py`, à publier avec GitHub Pages (branche main, dossier /docs). Ne pas modifier à la main.
- Passage : `images/passage-lievre.webp`, icône de la boutique, mène à `../booster-sim/`.
