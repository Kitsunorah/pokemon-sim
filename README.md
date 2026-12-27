# pokemon-sim

Simulateur d'ouverture de boosters Pokémon, jumeau de [booster-sim](https://github.com/Kitsunorah/booster-sim). Projet de fan, usage personnel, non officiel. En ligne : https://kitsunorah.github.io/pokemon-sim/

- `pk.json` : 41 extensions (17 d'Épée et Bouclier, 16 d'Écarlate et Violet, 8 de Méga-Évolution), 8 088 cartes, recettes et taux (relevés de la communauté, aucun taux officiel).
- `packs/pk/` : visuels des sachets.
- `outils/gen_pk.py` : refait `pk.json` depuis les bases publiques (sources et suppositions dans l'en-tête).
- `outils/build.py BOOSTER_SIM SORTIE` : construit l'appli avec le moteur de booster-sim, sans modifier booster-sim.

Pokémon © Nintendo, Creatures Inc., GAME FREAK inc.

## L'hermine

- `hermine.js` : tout ce qu'elle dit (à découvrir en jouant). `build.py` branche ces textes à la place de ceux du lièvre.
- `outils/gen_hermine.py planche.png` : détoure la planche d'expressions, puis fabrique les icônes provisoires (`icones/`).
- `outils/gen_decor.py BOOSTER_SIM DOSSIER` : décor de nuit d'origine, plus les versions aube, jour et couchant.
- `images/pk-back.webp` : dos de carte officiel, depuis tcg.pokemon.com.
- `docs/` : appli construite par `outils/build.py`, à publier avec GitHub Pages (branche main, dossier /docs). Ne pas modifier à la main.
- Passage : `images/passage-lievre.webp`, icône de la boutique, mène à `../booster-sim/`.
