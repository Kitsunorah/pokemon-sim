"""Génère pk.json (JCC Pokémon, blocs Épée et Bouclier, 17 extensions, Écarlate et Violet, 16, et Méga-Évolution, 8) pour l'appli jumelle.
Usage : python3 outils/gen_pk.py DOSSIER_TCGDEX DOSSIER_POKEMONTCG DOSSIER_TCGCSV [en]
  DOSSIER_TCGDEX     copie de github.com/tcgdex/cards-database (noms français, numéros, liste des cartes)
  DOSSIER_POKEMONTCG copie de github.com/PokemonTCG/pokemon-tcg-data (raretés détaillées)
  DOSSIER_TCGCSV     fetch_tcgcsv.py 3 DOSSIER, script de booster-sim (repérage des illustrations alternatives ; images anglaises avec l'option en)
Images : assets.tcgdex.net en français, vérifiées le 2026-12-26 (3 337 cartes sur 3 363 ; Collection Classique et Mew doré de Célébrations en anglais) (option en : tcgplayer-cdn.tcgplayer.com, pour essayer l'appli sans TCGdex).

Booster international : 10 cartes = 5 C + 3 U + 1 reverse + 1 rare ou mieux ; l'énergie de base ou le marqueur VSTAR en plus n'est pas simulé.
Célébrations : 4 cartes, toutes brillantes. EB3.5 et EB4.5 : les énergies reverse (1 booster sur 13 et sur 18) sont comptées avec les communes reverse.
TAUX : The Pokémon Company n'en publie aucun. RARE et REV = nombre de boosters pour une carte, relevé sur cardcodex.com le 2026-12-26 (taille des
échantillons non précisée), recoupé avec elitefourum.com (4 628 boosters pour EB1) et digitaltq.com (370 à 1 000 boosters par extension).
Chaque emplacement fait 100 % à ±2,5 % près dans la source, puis il est ramené à 100 %.
SUPPOSÉ : à rareté égale, toutes les cartes ont la même chance (alternatives comprises) ; répartition des 4 cartes de Célébrations.

ÉCARLATE ET VIOLET : 10 cartes = 4 C + 3 U + 2 reverse + 1 rare holo ou mieux ; l'énergie en plus n'est pas simulée.
Taux relevés sur cardcodex.com le 2026-12-27 (1 200 boosters de TCGplayer pour EV8.5, d'après pokebeach.com ; taille non précisée ailleurs). EX et UL remplacent la rare ;
les autres raretés prennent la place d'une reverse. Le reste des deux emplacements est une reverse, avec la même chance pour chaque carte C, U ou rare.
Motifs Poké Ball et Master Ball (EV8.5, BLK, WHT) : liste des cartes concernées d'après TCGplayer.
SUPPOSÉ : lequel des deux emplacements reverse porte chaque rareté (sans effet sur les taux) ; box de 36 pour les mini-séries, qui n'en ont pas.
Images : assets.tcgdex.net en français, les 3 414 vérifiées le 2026-12-27.

MÉGA-ÉVOLUTION : même recette qu'Écarlate et Violet. Taux de cardcodex.com, lus le 2026-12-27 et recoupés avec les relevés de TCGplayer (2 000 à 8 500 boosters selon
l'extension, cités par techtrotree.co.uk) ; ME06 : 2 152 boosters (tcgsetprices.com), où la Méga Hyper Rare n'est sortie que 3 fois.
ME2.5 : chaque Pokémon a deux reverses (motif énergie et motif balle, ou R de la Team Rocket) ; les autres cartes ont une reverse simple. La Mega Attack Rare prend la place de la rare.
SUPPOSÉ pour ME2.5 : motif énergie dans le premier emplacement reverse, motif balle dans le second. God Packs du set non simulés.
30A (30e anniversaire) : 5 cartes toutes brillantes = 2 C + 1 C, illustration rare ou Collection Classique + 1 rare ou mieux + 1 Pikachu (emplacements : wargamer.com).
Taux : plus de 3 000 boosters de TCGplayer. Mew RVB : 1 sur 4 063, d'après UN SEUL tirage relevé, donc très incertain.
Images : 1 278 en français sur 1 311, vérifiées le 2026-12-27 ; les 30 cartes de la Collection Classique et les 3 Mew RVB n'existent qu'en anglais (TCGplayer)."""
import collections, glob, json, os, re, sys

T, P, C = sys.argv[1:4]; EN = 'en' in sys.argv[4:]
B = os.path.join(T, 'data', 'Sword & Shield')
# clé : (dossier TCGdex, sous-ensemble, fichiers pokemon-tcg-data, groupes TCGplayer, nom court, boosters par display (0 = pas de display), couleurs)
SETS = {
 'EB01': ('Sword & Shield', None, ['swsh1'], [2585], 36, ['#2f7fd0', '#a5203a']),
 'EB02': ('Rebel Clash', None, ['swsh2'], [2626], 36, ['#d9632b', '#2b2f5e']),
 'EB03': ('Darkness Ablaze', None, ['swsh3'], [2675], 36, ['#b3202b', '#1b1020']),
 'EB3.5': ("Champion's Path", None, ['swsh35'], [2685], 0, ['#c9a13a', '#5a1330']),
 'EB04': ('Vivid Voltage', None, ['swsh4'], [2701], 36, ['#f0c020', '#2a4fa0']),
 'EB4.5': ('Shining Fates', 'Shining Fates Shiny Vault', ['swsh45', 'swsh45sv'], [2754, 2781], 0, ['#e8a8d0', '#3a2a7a']),
 'EB05': ('Battle Styles', None, ['swsh5'], [2765], 36, ['#c23a2a', '#2a5fb0']),
 'EB06': ('Chilling Reign', None, ['swsh6'], [2807], 36, ['#7fc8f0', '#2a3a7a']),
 'EB07': ('Evolving Skies', None, ['swsh7'], [2848], 36, ['#5fb8e8', '#2a6a4a']),
 'CEL': ('Celebrations', 'Celebrations Classic Collection', ['cel25', 'cel25c'], [2867], 0, ['#e0b840', '#23232b']),
 'EB08': ('Fusion Strike', None, ['swsh8'], [2906], 36, ['#e0509a', '#3a1a5a']),
 'EB09': ('Brilliant Stars', 'Brilliant Stars Trainer Gallery', ['swsh9', 'swsh9tg'], [2948, 3020], 36, ['#f0c848', '#7a2a1a']),
 'EB10': ('Astral Radiance', 'Astral Radiance Trainer Gallery', ['swsh10', 'swsh10tg'], [3040, 3068], 36, ['#6a7ae0', '#d08ab0']),
 'PGO': ('Pokémon GO', None, ['pgo'], [3064], 0, ['#2a9ad8', '#e8b030']),
 'EB11': ('Lost Origin', 'Lost Origin Trainer Gallery', ['swsh11', 'swsh11tg'], [3118, 3172], 36, ['#8a5ad0', '#1a1030']),
 'EB12': ('Silver Tempest', 'Silver Tempest Trainer Gallery', ['swsh12', 'swsh12tg'], [3170, 17674], 36, ['#b8c4d8', '#2a3a6a']),
 'EB12.5': ('Crown Zenith', 'Crown Zenith Galarian Gallery', ['swsh12pt5', 'swsh12pt5gg'], [17688, 17689], 0, ['#d8b050', '#3a2060']),
}
r = lambda s: {k: 1 / float(v) for k, v in (x.split('=') for x in s.split())}
# emplacement « rare ou mieux »
RARE = {k: r(v) for k, v in {
 'EB01': 'R=1.7 H=5.5 V=7 VMAX=45.5 UR=26.7 RR=81.3 SR=109.9', 'EB02': 'R=1.7 H=5.7 V=7.9 VMAX=29.4 UR=26.6 RR=66.7 SR=105.3',
 'EB03': 'R=1.7 H=5.9 V=7.9 VMAX=26 UR=26 RR=84 SR=114.9', 'EB3.5': 'H=1.4 V=6.4 VMAX=28.2 UR=18.6 RR=63.7 SR=75.8',
 'EB04': 'R=1.8 H=4.6 V=7.9 VMAX=23.3 UR=25.2 RR=78.7 SR=90.1', 'EB4.5': 'R=1.6 H=5.6 V=9.2 VMAX=18.4 UR=30.8 RR=84',
 'EB05': 'R=1.6 H=5.6 V=12.4 VMAX=24.8 UR=27.4 RR=93.6 SR=117', 'EB06': 'R=1.6 H=5.6 V=12.7 VMAX=23.7 UR=25 RR=96.2 SR=100',
 'EB07': 'R=1.7 H=5.5 V=9.5 VMAX=17.9 UR=25.8 RR=87.7 SR=109.9', 'EB08': 'R=1.6 H=5.6 V=11.1 VMAX=26.5 UR=26 RR=91.9 SR=120',
 'EB09': 'R=1.7 H=5.7 V=7 VSTAR=43 VMAX=96 UR=24.3 RR=68 SR=117', 'EB10': 'R=1.7 H=5.7 V=7.8 VSTAR=37.1 VMAX=129.7 UR=25.3 RR=78.1 SR=131.6',
 'PGO': 'H=1.4 V=6 VSTAR=40 VMAX=53 UR=19.4 RR=38.7 SR=63', 'EB11': 'R=1.7 H=5.6 V=8.6 VSTAR=26.4 VMAX=158.4 UR=25.6 RR=78.1 SR=131.6',
 'EB12': 'R=1.6 H=5.6 V=8.7 VSTAR=31.4 VMAX=188.2 UR=27 RR=79.4 SR=106.4', 'EB12.5': 'R=1.6 H=5.6 V=8.1 VSTAR=30.7 VMAX=49.1 UR=35.1 SR=133.3',
 'CEL': 'CC=2.5 V=2.8 VMAX=13 UR=25 SR=150'}.items()}
# emplacement « reverse » : reverse d'une C, U, R ou H, ou carte de galerie, Radieux, Magnifique, chromatique
REV = {k: r(v) for k, v in {
 'EB01': 'C=2.8 U=2.9 R=5.2 H=9.7', 'EB02': 'C=3 U=3 R=4.7 H=8.4', 'EB03': 'C=2.9 U=3.1 R=4.6 H=8.6', 'EB3.5': 'C=2.37 U=2.4 H=5.9',
 'EB04': 'C=3.4 U=3.3 R=4.6 H=7.9 MAG=17.5', 'EB4.5': 'C=3.67 U=6.3 R=10.2 H=11.7 MAG=17.4 CH=4.4 CHV=19.8 CHVMAX=25.5 CHS=109.9',
 'EB05': 'C=3 U=2.7 R=6.2 H=7.7', 'EB06': 'C=3.2 U=3 R=5.9 H=5.7', 'EB07': 'C=3.1 U=2.6 R=6.9 H=6.6', 'EB08': 'C=2.4 U=2.6 R=6.8 H=16.7',
 'EB09': 'C=3.4 U=3.1 R=5.5 H=14.2 G=11.4 GV=81.4 GVMAX=97.6 GUR=97.6 GS=109.1', 'EB10': 'C=3.9 U=3.3 R=7.4 H=7.8 RAD=20.1 G=11.4 GV=56.6 GVMAX=254.9 GUR=101.9 GS=128.6',
 'PGO': 'C=2.8 U=3.1 H=3.9 RAD=17', 'EB11': 'C=3.7 U=3.6 R=6.4 H=8.2 RAD=20 G=11.7 GV=82.5 GVMAX=144.3 GUR=96.2 GS=109.1',
 'EB12': 'C=3.3 U=3.1 R=8.3 H=12.5 RAD=19.6 G=12 GV=74.1 GVMAX=129.7 GUR=86.4 GS=109.1',
 'EB12.5': 'C=4.5 U=6.5 R=8.5 H=9.4 RAD=22 G=4.5 GV=29.6 GVMAX=88.9 GVSTAR=26.7 GUR=26.7 GS=125'}.items()}
CLASSIQUE = [250319, 250320, 250321, 250322, 250294, 250323, 250324, 250325, 250326, 250327, 250328, 250329, 250330, 250331, 250332, 250333, 250334, 250335, 250336, 250337, 250338, 250339, 250340, 250341, 250342]   # TCGplayer, CC001 à CC025
EV = {
 'EV01': ('Scarlet & Violet', 22873, ['#e0402f', '#7a3fc0'], 'EX=7.3 UL=15.2 IR=13 SIR=31.7 HR=54.1'),
 'EV02': ('Paldea Evolved', 23120, ['#8a5a3a', '#3a8a5a'], 'EX=7.3 UL=15.1 IR=13 SIR=31.5 HR=56.8'),
 'EV03': ('Obsidian Flames', 23228, ['#f06a20', '#3a1a3a'], 'EX=7.3 UL=15.1 IR=13.2 SIR=31.9 HR=52.1'),
 'EV3.5': ('151', 23237, ['#f08ab8', '#c02a2a'], 'EX=7.5 UL=15.5 IR=11.8 SIR=32.2 HR=51.5'),
 'EV04': ('Paradox Rift', 23286, ['#2a9ac8', '#c0302f'], 'EX=6.4 UL=15.1 IR=13 SIR=47.4 HR=82'),
 'EV4.5': ('Paldean Fates', 23353, ['#e8b84a', '#142a2a'], 'EX=6.3 UL=15.1 IR=13.9 SIR=58.1 HR=62.1 SH=3.9 SHU=13'),
 'EV05': ('Temporal Forces', 23381, ['#4a7ae0', '#5a2a7a'], 'EX=5.9 UL=15 ACE=20 IR=13 SIR=85.5 HR=138.9'),
 'EV06': ('Twilight Masquerade', 23473, ['#2aa87a', '#4a2a7a'], 'EX=5.9 UL=15.1 ACE=19.8 IR=12.9 SIR=85.5 HR=147.1'),
 'EV6.5': ('Shrouded Fable', 23529, ['#c0409a', '#1f3a1a'], 'EX=6 UL=14.3 ACE=20 IR=13 SIR=87.2 HR=128.3'),
 'EV07': ('Stellar Crown', 23537, ['#4ac0d8', '#2a4a9a'], 'EX=5.9 UL=14.8 ACE=20.2 IR=12.8 SIR=90.1 HR=137'),
 'EV08': ('Surging Sparks', 23651, ['#f0c828', '#1f4a9a'], 'EX=5.9 UL=14.8 ACE=19.9 IR=13 SIR=87 HR=188.7'),
 'EV8.5': ('Prismatic Evolutions', 23821, ['#e0b8e8', '#6a4ab0'], 'EX=6.1 UL=13.4 ACE=21.4 SIR=45 HR=178.6 PB=3 MB=20.3'),
 'EV09': ('Journey Together', 24073, ['#2ab0b8', '#c0502a'], 'EX=4.9 UL=15.3 IR=11.8 SIR=86.2 HR=137'),
 'EV10': ('Destined Rivals', 24269, ['#c02a2f', '#3a2a5a'], 'EX=5 UL=15.6 IR=12.1 SIR=94.3 HR=149.3'),
 'BLK': ('Black Bolt', 24325, ['#2a8ab0', '#15151f'], 'EX=4.7 UL=17.2 IR=6.1 SIR=80 NB=496 PB=3.3 MB=19.5'),
 'WHT': ('White Flare', 24326, ['#e8e8f0', '#b02a5a'], 'EX=4.7 UL=17.2 IR=6.1 SIR=80 NB=496 PB=3.3 MB=19.5'),
}
ME = {
 'ME01': ('Mega Evolution', 24380, ['#e08a2a', '#2a5a9a'], 'EX=5 UL=12 IR=9 SIR=101 MHR=1260'),
 'ME02': ('Phantasmal Flames', 24448, ['#2ab0c8', '#7a1a7a'], 'EX=5 UL=12 IR=9 SIR=80 MHR=1260'),
 'ME2.5': ('Ascended Heroes', 24541, ['#f0a030', '#2a8a7a'], 'EX=5 UL=21 MAR=29 IR=9 SIR=70 MHR=540'),
 'ME03': ('Perfect Order', 24587, ['#f0a0c0', '#3a8ad0'], 'EX=5 UL=12 IR=9 SIR=81 MHR=1786'),
 'ME04': ('Chaos Rising', 24655, ['#2a7ad0', '#e05a2a'], 'EX=5 UL=12 IR=9 SIR=83 MHR=956'),
 'ME05': ('Pitch Black', 24688, ['#8a5ad8', '#1a1420'], 'EX=5 UL=12 IR=9 SIR=80 MHR=1081'),
 '30A': ('30th Celebration', 24722, ['#e8c040', '#5a8ad8'], 'IR=5.07 CC=9.85 EX=4.76 SIR=20.5 FUT=120 RVB=4063'),
 'ME06': ('Delta Reign', 24831, ['#3aa04a', '#e0701f'], 'EX=4.8 UL=12.6 IR=8.85 SIR=82.6 MHR=717'),
}
FOILS = {'energy': 'Énergie', 'pokeball': 'Poké Ball', 'loveball': 'Love Ball', 'friendball': 'Copain Ball', 'quickball': 'Rapide Ball', 'duskball': 'Sombre Ball', 'team-rocket': 'Team Rocket'}
PNG = {('me05', '072')}          # TCGdex n'a pas la version webp de cette image
EVR = {'Common': 'C', 'Uncommon': 'U', 'Rare': 'H', 'Double rare': 'EX', 'Ultra Rare': 'UL', 'ACE SPEC Rare': 'ACE', 'Illustration rare': 'IR', 'Special illustration rare': 'SIR',
       'Hyper rare': 'HR', 'Shiny rare': 'SH', 'Shiny Ultra Rare': 'SHU', 'Black White Rare': 'NB',
       'Mega Hyper Rare': 'MHR', 'Mega Attack Rare': 'MAR', 'Pikachu Rare': 'PIK', 'Futuristic Rare': 'FUT', 'RGB Rare': 'RVB', 'None': 'CC'}
MOTIFS = {'PB': 'Poké Ball', 'MB': 'Master Ball'}
RAR = {'C': ('c', '', 'Commune'), 'U': ('u', '', 'Peu commune'), 'R': ('r', '', 'Rare'), 'H': ('r', 'shimmer', 'Rare holo'), 'V': ('rr', 'silver', 'Pokémon-V'),
       'VMAX': ('rr', 'gold', 'Pokémon-VMAX'), 'VSTAR': ('rr', 'gold', 'Pokémon-VSTAR'), 'MAG': ('rr', 'rainbow', 'Magnifique'), 'RAD': ('rr', 'emerald', 'Radieux'),
       'G': ('rr', 'shimmer', 'Galerie'), 'GV': ('rr', 'silver', 'Galerie V'), 'GVMAX': ('rr', 'gold', 'Galerie VMAX'), 'GVSTAR': ('rr', 'gold', 'Galerie VSTAR'),
       'CH': ('rr', 'starlight', 'Chromatique'), 'CHV': ('rr', 'starlight', 'Chromatique V'), 'CHVMAX': ('rr', 'starlight', 'Chromatique VMAX'),
       'CC': ('rr', 'gold', 'Collection Classique'), 'UR': ('rr', 'sapphire', 'Pleine illustration'), 'GUR': ('rr', 'sapphire', 'Galerie pleine illustration'),
       'ALT': ('top', 'starlight', 'Alternative'), 'RR': ('top', 'rainbow', 'Arc-en-ciel'), 'SR': ('top', 'gold', 'Secrète dorée'), 'GS': ('top', 'gold', 'Galerie dorée'),
       'CHS': ('top', 'gold', 'Chromatique dorée'), 'ALTS': ('top', 'starlight', 'Alternative secrète'),
       'EX': ('rr', 'silver', 'Double rare'), 'ACE': ('rr', 'ruby', 'HIGH-TECH rare'), 'SH': ('rr', 'starlight', 'Chromatique rare'), 'SHU': ('rr', 'starlight', 'Chromatique ultra rare'),
       'UL': ('rr', 'sapphire', 'Ultra rare'), 'IR': ('rr', 'shimmer', 'Illustration rare'), 'SIR': ('top', 'starlight', 'Illustration spéciale rare'), 'HR': ('top', 'gold', 'Hyper rare'),
       'NB': ('top', 'silver', 'Rare Noir Blanc'),
       'CB': ('c', 'shimmer', 'Commune brillante'), 'PIK': ('r', 'gold', 'Pikachu rare'), 'MAR': ('rr', 'ruby', 'Mega Attack Rare'), 'MHR': ('top', 'gold', 'Méga Hyper Rare'),
       'FUT': ('top', 'silver', 'Futuristic Rare'), 'RVB': ('top', 'starlight', 'Mew RVB')}
BASE = {'Common': 'C', 'Uncommon': 'U', 'Rare': 'R', 'Rare Holo': 'H', 'Rare Holo V': 'V', 'Rare Holo VMAX': 'VMAX', 'Rare Holo VSTAR': 'VSTAR', 'Rare Ultra': 'UR',
        'Rare Rainbow': 'RR', 'Rare Secret': 'SR', 'Amazing Rare': 'MAG', 'Radiant Rare': 'RAD', 'Classic Collection': 'CC'}
GAL = {'Trainer Gallery Rare Holo': 'G', 'Rare Holo V': 'GV', 'Rare Holo VMAX': 'GVMAX', 'Rare Holo VSTAR': 'GVSTAR', 'Rare Ultra': 'GUR', 'Rare Secret': 'GS'}
CHR = {'Rare Shiny': 'CH', 'Rare Holo V': 'CHV', 'Rare Holo VMAX': 'CHVMAX', 'Rare Secret': 'CHS'}
lire = lambda p: open(p, encoding='utf-8').read()
def txt(s, k):
    m = re.search(r'\b' + k + r""": (?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)'|`([^`]*)`)""", s)
    return next((re.sub(r'\\(.)', r'\1', x) for x in m.groups() if x), None) if m else None


def dex(c):
    """numéro(s) de Pokédex national d'une carte TCGdex : un nombre, une liste s'il y en a plusieurs, 0 pour un Dresseur ou une énergie (5e colonne de cards, lue par pokedex.js)"""
    if 'category: "Pokemon"' not in c: return 0
    l = [int(x) for x in re.findall(r'\d+', re.search(r'dexId: \[([^\]]*)\]', c)[1])]; assert l
    return l[0] if len(l) == 1 else l


tri = lambda n: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', n)]
sets, bilan = {}, []
for k, (dos, sous, pt, tcg, disp, col) in SETS.items():
    detail, prod, rows, sans = {}, {}, [], []
    for f in pt:
        for i, c in enumerate(json.load(open(os.path.join(P, 'cards/en', f + '.json'), encoding='utf-8')), 1):
            detail[(pt.index(f), f'CC{i:03d}' if f == 'cel25c' else c['number'])] = c
    for g in tcg:
        p = os.path.join(C, f'{g}.json')
        for q in json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []:
            n = next((e['value'] for e in q.get('extendedData', []) if e['name'] == 'Number'), '').split('/')[0].lstrip('0')
            if n: prod.setdefault(n, q)
    noms = {}
    for j, d in enumerate([dos] + ([sous] if sous else [])):
        s = lire(os.path.join(B, d + '.ts')); sid = txt(s, 'id'); noms[j] = txt(s, 'fr')
        if j == 0: sid0 = sid                                           # les images des galeries et du Coffre Étincelant sont rangées sous l'extension principale
        for f in sorted(glob.glob(os.path.join(glob.escape(os.path.join(B, d)), '*.ts')), key=lambda f: tri(os.path.basename(f))):
            num = os.path.basename(f)[:-3]; src = lire(f); bloc = re.search(r'\n\tname: \{(.*?)\n\t\}', src, re.S)[1]
            c = detail.get((j, num)) or detail.get((j, num.lstrip('0')))
            assert c, (k, num)
            t = BASE.get(c.get('rarity')) if j == 0 or k == 'CEL' else (CHR if k == 'EB4.5' else GAL).get(c.get('rarity'))
            if k == 'CEL' and j == 0: t = {'R': 'H'}.get(t, t); t = 'SR' if num == '25' else t      # tout le booster est brillant ; 25 = Mew doré
            assert t in RAR, (k, num, c.get('rarity'))
            q = prod.get(num.lstrip('0'))
            if j == 0 and q and 'lternat' in q['name']: t = 'ALT' if t == 'UR' else 'ALTS'
            if k == 'CEL' and (j or num == '25'):                       # TCGdex n'a aucune image de ces 26 cartes : images anglaises
                img = f'https://tcgplayer-cdn.tcgplayer.com/product/{CLASSIQUE[int(num[2:]) - 1] if j else 250295}_in_1000x1000.jpg'
            elif EN: img = q['imageUrl'].replace('_200w', '_in_1000x1000') if q else c['images']['large']
            else: img = f'https://assets.tcgdex.net/fr/swsh/{sid0}/{num}/high.webp'
            fr = txt(bloc, 'fr')
            if not fr: sans.append(num)
            rows.append([f'{k}-{num}', fr or txt(bloc, 'en'), t, img, dex(src)])
    cnt = collections.Counter(x[2] for x in rows)
    if k == 'CEL':
        s4 = dict(RARE[k]); s4['H'] = 1 - sum(s4.values()); slots, w = [['H']] * 3 + [list(s4)], [None] * 3 + [s4]; rev = None
    else:
        ra, rv = dict(RARE[k]), dict(REV[k])
        for a, base in (('ALT', ['UR']), ('ALTS', ['RR', 'SR'])):         # les alternatives sont comptées dans la rareté d'origine : part proportionnelle au nombre de cartes
            if cnt[a]:
                tot = sum(ra.get(b, 0) for b in base); n = cnt[a] + sum(cnt[b] for b in base); ra[a] = tot * cnt[a] / n
                for b in base:
                    if b in ra: ra[b] *= 1 - cnt[a] / n
        for o in (ra, rv):
            for x in list(o): assert cnt[x], (k, x, 'aucune carte')
            tot = sum(o.values()); assert abs(tot - 1) < .035, (k, tot)
            for x in o: o[x] /= tot
        slots, w = [['C']] * 5 + [['U']] * 3 + [list(rv), list(ra)], [None] * 8 + [rv, ra]; rev = 8
    n = disp or 36
    typ = {'n': n, 'slots': slots, 'w': [x and {a: round(b, 7) for a, b in x.items()} for x in w]}
    if rev is not None: typ['rev'] = rev
    assert set(cnt) == {x for s in slots for x in s}, (k, set(cnt) ^ {x for s in slots for x in s})
    sets[k] = {'name': noms[0] + f' ({k})', 'short': noms[0], 'colors': col, 'boxPacks': n, 'packSize': len(slots), 'types': [typ], 'off': {}, 'est': 1, 'weights': {}, 'alias': {}, 'cards': rows}
    print(f'{k:7}{noms[0]:24}{len(rows):4} cartes, sans nom français : {len(sans)}', dict(cnt))
for k, (dos, tcg, col, taux), serie, rep in [(k, v, 'Scarlet & Violet', 'sv') for k, v in EV.items()] + [(k, v, 'Mega Evolution', 'me') for k, v in ME.items()]:
    BV = os.path.join(T, 'data', serie)
    s = lire(os.path.join(BV, dos + '.ts')); sid, nom = txt(s, 'id'), txt(s, 'fr'); rows, foils, simples = [], collections.defaultdict(list), []
    for d, pre in [(dos, '')] + ([('30th Classic Collection', 'CC')] if k == '30A' else []):
        for f in sorted(glob.glob(os.path.join(glob.escape(os.path.join(BV, d)), '*.ts')), key=lambda f: tri(os.path.basename(f))):
            c = lire(f); num = os.path.basename(f)[:-3]; fr = txt(re.search(r'\n\tname: \{(.*?)\n\t\}', c, re.S)[1], 'fr'); assert fr, (k, num)
            t = EVR[txt(c, 'rarity')]
            if k == '30A' and t == 'C': t = 'CB'
            if t in ('CC', 'RVB'): img = f"https://tcgplayer-cdn.tcgplayer.com/product/{re.search(r'tcgplayer: ([0-9]+)', c)[1]}_in_1000x1000.jpg"
            else: img = f"https://assets.tcgdex.net/fr/{rep}/{sid}/{num}/high.{'png' if (sid, num) in PNG else 'webp'}"
            rows.append([f'{k}-{pre}{num}', fr, t, img, dex(c)])
            fo = [x for x in re.findall(r'foil: "([^"]+)"', c) if x in FOILS]
            for x in fo: foils[FOILS[x]].append(num)
            if t in ('C', 'U', 'H') and not fo: simples.append(num)
    cnt = collections.Counter(x[2] for x in rows); p = r(taux); motifs = {}
    if k == '30A':
        e3 = {x: p.pop(x) for x in ('IR', 'CC')}; e3 = {'CB': 1 - sum(e3.values()), **e3}; ra = {'H': 1 - sum(p.values()), **p}
        slots = [['CB'], ['CB'], list(e3), list(ra), ['PIK']]; w = [None, None, e3, ra, None]
    else:
        ra = {x: p.pop(x) for x in ('EX', 'UL', 'MAR') if x in p}; ra = {'H': 1 - sum(ra.values()), **ra}
        base = {x: cnt[x] for x in 'CUH'}; e1 = {}; e2 = p
        if k == 'ME2.5':
            motifs = {**foils, 'Reverse': simples}; nb = len(foils['Énergie']) + len(simples); assert nb == sum(base.values())
            balles = {x: len(l) for x, l in motifs.items() if x != 'Énergie'}; assert sum(balles.values()) == nb
            b1, b2 = {x: len(motifs[x]) for x in ('Énergie', 'Reverse')}, balles
        else:
            for m, lib in MOTIFS.items():
                if m in p:
                    nums = {x[0].split('-', 1)[1].lstrip('0'): x[0].split('-', 1)[1] for x in rows}
                    p[lib] = p.pop(m); prod = json.load(open(os.path.join(C, f'{tcg}.json'), encoding='utf-8'))
                    motifs[lib] = [nums[next(e['value'] for e in q['extendedData'] if e['name'] == 'Number').split('/')[0].lstrip('0')] for q in prod if lib.replace('é', 'e') + ' Pattern' in q['name']]
            e1 = {x: v for x, v in p.items() if x in ('ACE', 'Poké Ball')}; e2 = {x: v for x, v in p.items() if x not in e1}; b1 = b2 = base
        e1, e2 = ({**{x: (1 - sum(e.values())) * n / sum(b.values()) for x, n in b.items()}, **e} for e, b in ((e1, b1), (e2, b2)))
        slots = [['C']] * 4 + [['U']] * 3 + [list(e1), list(e2), list(ra)]; w = [None] * 7 + [e1, e2, ra]
    assert set(cnt) == {x for s in slots for x in s} - set(motifs), (k, cnt)
    assert all(v > 0 for x in w if x for v in x.values()), k
    typ = {'n': 36, 'slots': slots, 'w': [x and {a: round(b, 7) for a, b in x.items()} for x in w], **({} if k == '30A' else {'rev': [7, 8]})}
    sets[k] = {'name': f'{nom} ({k})', 'short': nom, 'colors': col, 'boxPacks': 36, 'packSize': len(slots), 'types': [typ], 'off': {}, 'est': 1, 'weights': {}, 'alias': {}, **({'motifs': motifs} if motifs else {}), 'cards': rows}
    print(f'{k:7}{nom:24}{len(rows):4} cartes', dict(cnt), {a: len(b) for a, b in motifs.items()})
out = {'meta': {'blocs': [['Épée et Bouclier', list(SETS)], ['Écarlate et Violet', list(EV)], ['Méga-Évolution', list(ME)]],
                'tierLabels': {'c': 'Communes', 'u': 'Peu communes', 'r': 'Rares', 'rr': 'Très rares', 'top': 'Ultimes'},
                'txt': {'boxName': 'Box complet', 'boxDesc': 'Ouvrir un box entier', 'rr1': 'Obtenir une carte très rare (V, ex, illustration rare…) ou mieux', 'top1': 'Obtenir une carte ultime (alternative, illustration spéciale, dorée…)',
                        'top10Name': 'Chasseur de légendes', 'top10Desc': 'Obtenir 10 cartes ultimes'},
                'icon': '⚡', 'short': 'Pokémon', 'h1': 'JCC Pokémon — Booster Sim', 'title': 'Booster Sim — Pokémon', 'packLabel': 'JCC POKÉMON', 'back': 'POKÉMON', 'charExclude': [],
                'footer': 'Cartes : TCGdex et pokemon-tcg-data · Taux NON publiés : relevés de la communauté (cardcodex.com) · Pokémon © Nintendo, Creatures, GAME FREAK · Simulateur non officiel de fan, usage personnel'},
       'rarities': {a: {'tier': t, 'order': i, **({'foil': f} if f else {}), 'name': n} for i, (a, (t, f, n)) in enumerate(RAR.items(), 1)}, 'sets': sets}
json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pk.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(sets), 'extensions,', sum(len(s['cards']) for s in sets.values()), 'cartes')
