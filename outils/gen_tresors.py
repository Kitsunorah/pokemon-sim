"""Sleeves et pièces de l'hermine : télécharge les images choisies, les redresse, écrit images/sleeves/, images/pieces/ et tresors.json.
Usage : python3 outils/gen_tresors.py DOSSIER_CACHE   (Pillow et numpy ; une image déjà dans le cache n'est pas redemandée)
Sources : sleeves réelles, photos de produits TCGplayer (sélection à la main, une par extension : pas de copie en masse) ;
sleeves de Pokémon TCG Pocket et pièces, archives.bulbagarden.net (robots.txt : 5 s entre deux requêtes ; pas de lien direct vers les images, d'où la copie).
Nouvelle extension : ajouter sa ligne dans EXT (numéro de produit TCGplayer, catégorie 31, groupe 2299 sur tcgcsv.com)."""
import json, os, sys, time, urllib.parse, urllib.request
import numpy as np
from PIL import Image, ImageDraw

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CACHE = sys.argv[1]
W, HT, D = 480, 670, 240
# extension, produit TCGplayer, nom
EXT = '''EB01 210181 Zacian|EB02 220674 Pachyradjah|EB03 220675 Éthernatos|EB3.5 224095 Dracaufeu|EB04 227647 Pikachu Gigamax|EB4.5 232635 Évoli Gigamax|EB05 238383 Shifours Poing Final|EB06 242411 Sylveroy, Cavalier d’Effroi
EB07 247517 Évolitions|CEL 251631 Pikachu, 25 ans|EB08 255290 Mew|EB09 265284 Arceus|EB10 265516 Darkrai|PGO 278649 Mewtwo|EB11 278837 Giratina|EB12 724475 Lugia|EB12.5 478961 Lucario
EV01 491190 Koraidon|EV02 500848 Starters de Paldea|EV03 512038 Salamèche|EV3.5 517555 Les 151 premiers|EV04 527209 Rugit-Lune|EV4.5 536270 Mimiqui|EV05 544189 Serpente-Eau|EV06 552790 Ogerpon|EV6.5 575150 Le trio de Septentria
EV07 583520 Terapagos|EV08 598076 Éclair|EV8.5 614504 Évoli de cristal|EV09 639448 N et Zoroark|EV10 637450 Giovanni et Mewtwo|BLK 647650 Zekrom|WHT 647648 Reshiram
ME01 662629 Méga-Lucario|ME02 664094 Méga-Dracaufeu X|ME2.5 680498 Méga-Dracolosse|ME03 686358 Zygarde, Cellule et Nucléon|ME04 695322 Méga-Amphinobi|ME05 707158 Méga-Darkrai|30A 719748 Pikachu, 30 ans|ME06 732844 Méga-Rayquaza'''
CENTRE = '451154 Noctali et la Ball|528099 Évoli au chapeau de paille|541547 Ectoplasma en fleurs|689010 Métamorph|733437 Taupiqueur|515034 Ancien dos japonais'
POCKET = '''7/7c Charizard Dracaufeu|f/fa Espeon_Umbreon Mentali et Noctali|7/75 Gengar Ectoplasma|d/d9 Greninja Amphinobi|c/cc Gardevoir Gardevoir|5/57 Eevee Évoli
3/32 Arceus Arceus|3/35 Iono Mashynn|f/f6 Acerola Margie|4/4f Alolan_Vulpix Goupix d’Alola'''
PLATES = {'227647', '242411', '247517', '251631', '255290', '478961', '500848', '637450', '662629', '707158', '732844', '724475', '265284', '278649', *(x.split()[0] for x in CENTRE.split('|'))}   # déjà à plat ; les autres sont en éventail
CLAIRES = {'517555', '719748', '265284'}                    # sleeves presque blanches sur fond blanc
COINS = {'238383': [(.155, 0), (1, .105), (.845, 1), (0, .9)]}   # photographiée de travers
EVENTAIL = [(.454, .302), (.882, .211), (1, .902), (.567, .9985)]   # coins de la sleeve de devant, en part de la photo (même mise en page pour tous les coffrets)
PIECES = {
    'Épée et Bouclier': '''3/3e/SK_Gold_V_Coin.png V doré|3/3f/SN_Silver_V_Coin.png V argenté|8/87/SF_Blue_V_Coin.png V bleu|4/42/MPTC_Pink_Marnie_Coin.png Rosemary|b/b2/CPTC_Silver_Cyrus_Coin.jpg Hélio|2/26/KPTC_Pink_Klara_Coin.jpg Sophora
c/c8/PJPTC_Green_Professor_Juniper_Coin.png Professeure Keteleeria|3/30/NSSVS_Blue_Nessa_Coin.png Donna|c/c4/RBD_Gray_Steven_Coin.png Pierre Rochard|c/ce/SEF_Green_Gigantamax_Venusaur_Coin.png Florizarre Gigamax|d/d0/F2020CC_Gold_Gigantamax_Charizard_Coin.png Dracaufeu Gigamax
9/94/SEK_Blue_Gigantamax_Blastoise_Coin.png Tortank Gigamax|3/36/CEL_Gold_Charizard_Coin.png Dracaufeu des 25 ans|6/63/ASRBL_Gold_Charizard_Coin.png Dracaufeu doré|4/43/VIV_Gold_Charizard_Coin.png Dracaufeu d’or clair|6/62/FSTBL_Silver_Blastoise_Coin.png Tortank argenté|2/25/GPMT_Blue_Blastoise_Coin.jpg Tortank bleu
f/f7/BRSBL_Gold_Pikachu_Coin.jpg Pikachu doré|a/a0/VBD_Green_Venusaur_Coin.png Florizarre vert|9/9e/TCGBA_Silver_PikachuCharizardMewtwo_Coin.png Pikachu, Dracaufeu et Mewtwo''',
    'Écarlate et Violet': '''8/83/SVAM_Green_Sprigatito_Coin.png Poussacha|d/d8/SVAL_Red_Fuecoco_Coin.png Chochodile|d/d9/SVAW_Blue_Quaxly_Coin.png Coiffeton|1/1f/151UPC_Pink_Mew_Coin.jpg Mew|6/63/SVC_Gold_Pikachu_Coin.png Pikachu pailleté|f/f0/HC2023_Blue_Alolan_Vulpix_Coin.png Goupix d’Alola|3/3f/HC2023_Blue_Snom_Coin.png Frissonille
c/cb/SVG_Green_Venusaur_Coin.png Florizarre|d/de/SVG_Orange_Charizard_Coin.png Dracaufeu|f/fd/SVG_Blue_Blastoise_Coin.png Tortank|c/c1/CTVM_Purple_Ditto_Coin.jpg Métamorph|1/10/CTVM_Yellow_Psyduck_Coin.jpg Psykokwak|6/6f/CTVM_Pink_Slowpoke_Coin.jpg Ramoloss|f/fc/CTVM_Silver_Alakazam_Coin.jpg Alakazam|6/65/CTVM_Gold_Dragonite_Coin.jpg Dracolosse
9/96/CTVM_Gold_Fidough_Coin.jpg Pâtachiot|e/ea/CTVM_Blue_Baxcalibur_Coin.jpg Glaivodo|5/5a/CTVM_Gold_Meltan_Coin.jpg Meltan|5/51/PC_Green_Ogerpon_Coin.png Ogerpon|3/35/S2023CC_Red_Koraidon_Coin.jpg Koraidon|d/d4/S2023CC_Blue_Miraidon_Coin.jpg Miraidon|8/80/DBD_Green_Meowscarada_Coin.jpg Miascarade|d/d7/DBD_Blue_Quaquaval_Coin.jpg Palmaval
d/db/SVEL_Silver_Skeledirge_Coin.png Flâmigator|0/0c/MFB_Bulbasaur_Pikachu_Coin.jpg Bulbizarre et Pikachu|e/ee/MFB_Charmander_Squirtle_Coin.jpg Salamèche et Carapuce|3/37/DBD_Red_Ninetales_Coin.jpg Feunard|8/85/DBD_Yellow_Zapdos_Coin.jpg Électhor|f/f7/IC24_Metal_Armarouge_Ceruledge_Coin.jpg Carmadura et Malvalame|3/38/IPTC_Pink_Iono_Coin.png Mashynn|6/62/TWMBL_Gold_Lechonk_Coin.jpg Gourmelet
4/4b/BTSCC_Pink_Scream_Tail_Coin.jpg Hurle-Queue|a/a8/BTSCC_Blue_Iron_Valiant_Coin.jpg Garde-de-Fer|6/61/TEFBL_Gold_Pawmi_Coin.jpg Pohm''',
    'Méga-Évolution': '''1/1a/30CBL_Silver_30th_Celebration_Coin.png 30 ans, argent|f/f9/30CETB_Gold_30th_Celebration_Coin.png 30 ans, or|b/b5/ASCC_Gold_Larry_Coin.png Okuba|7/76/ASCC_Green_Erika_Coin.png Erika|f/f9/CFS_Green_N_Coin.png N|2/22/CFS_White_Lillie_Coin.png Lilie|9/9b/MDEGB_Purple_Marnie_Coin.png Rosemary violette
f/f1/PFLETB_Mega_Charizard_X_Coin.png Méga-Dracaufeu X|d/d7/KOC_Gold_Venusaur_Coin.jpg Florizarre doré|3/35/CTVM_Orange_Mega_Charizard_Y_Coin.png Méga-Dracaufeu Y'''}
PILE, DEPART = '2/2e/Coin_Back_CG.png', 'BRSBL_Gold_Pikachu'


def prendre(url, nom, pause):
    f = os.path.join(CACHE, nom)
    if not os.path.exists(f):
        time.sleep(pause)
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; hobby-research)'}), timeout=30) as r: d = r.read()
        open(f, 'wb').write(d)
    return Image.open(f)


def produit(i):
    try: return prendre(f'https://tcgplayer-cdn.tcgplayer.com/product/{i}_in_1000x1000.jpg', i + '.jpg', 1)
    except urllib.error.HTTPError: return prendre(f'https://tcgplayer-cdn.tcgplayer.com/product/{i}_200w.jpg', i + '.jpg', 1)


bulba = lambda p: prendre('https://archives.bulbagarden.net/media/upload/' + urllib.parse.quote(p), p.split('/')[-1], 5)


def redresser(i):
    im = produit(i).convert('RGB'); m = np.asarray(im).min(2) < (246 if i in CLAIRES else 225)
    ys, xs = np.where(m.mean(1) > .004)[0], np.where(m.mean(0) > .004)[0]; x, y, w, h = xs[0], ys[0], xs[-1] + 1 - xs[0], ys[-1] + 1 - ys[0]
    q = COINS.get(i) or ([(0, 0), (1, 0), (1, 1), (0, 1)] if i in PLATES else EVENTAIL)
    q = np.array([(x + u * w, y + v * h) for u, v in q]); c = q.mean(0); q = c + (q - c) * (.95 if i == '278649' else .978)       # un peu en dedans : ni bord blanc ni ombre
    A, B = [], []
    for (a, b), (u, v) in zip([(0, 0), (W, 0), (W, HT), (0, HT)], q): A += [[a, b, 1, 0, 0, 0, -u * a, -u * b], [0, 0, 0, a, b, 1, -v * a, -v * b]]; B += [u, v]
    return im.transform((W, HT), Image.PERSPECTIVE, tuple(np.linalg.solve(A, B)), Image.BICUBIC)


def ronde(p):
    """pièce détourée : le rond inscrit dans ce qui n'est pas le fond (transparent ou blanc)"""
    im = bulba(p).convert('RGBA'); a = np.asarray(im); fond = a[..., 3] < 40
    if not fond.any(): fond = a[..., :3].min(2) > 243
    m = ~fond; ys, xs = np.where(m.mean(1) > .03)[0], np.where(m.mean(0) > .03)[0]; b = (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1)
    e = max(1, round((b[2] - b[0]) * .008)); im = im.crop((b[0] + e, b[1] + e, b[2] - e, b[3] - e)).resize((D, D), Image.LANCZOS)
    plein = Image.new('RGBA', (D, D), '#101a48'); plein.alpha_composite(im)
    masque = Image.new('L', (D * 4, D * 4)); ImageDraw.Draw(masque).ellipse((2, 2, D * 4 - 3, D * 4 - 3), fill=255); plein.putalpha(masque.resize((D, D), Image.LANCZOS))
    return plein


def main():
    for d in ('sleeves', 'pieces'): os.makedirs(os.path.join(H, 'images', d), exist_ok=True)
    os.makedirs(CACHE, exist_ok=True); S, P = [], []
    ecrire = lambda im, d, i: im.save(os.path.join(H, 'images', d, i + '.webp'), quality=84, method=6)
    lignes = lambda t: [x for l in t.split('\n') for x in l.split('|')]
    for l in lignes(EXT):
        k, i, n = l.split(' ', 2); ecrire(redresser(i), 'sleeves', 'x' + i); S.append(['x' + i, n, k, 'ext'])
    for l in lignes(CENTRE):
        i, n = l.split(' ', 1); ecrire(redresser(i), 'sleeves', 'x' + i); S.append(['x' + i, n, '', 'centre'])
    for l in lignes(POCKET):
        d, f, n = l.split(' ', 2); i = 'p-' + f.lower().replace('_', '-')
        ecrire(bulba(f'{d}/TCGP_Sleeve_{f}.png').convert('RGB').resize((W, HT), Image.LANCZOS), 'sleeves', i); S.append([i, n, '', 'pocket'])
    ident = lambda p: p.split('/')[-1].rsplit('.', 1)[0].replace('_Coin', '')
    for bloc, t in PIECES.items():
        for l in lignes(t):
            p, n = l.split(' ', 1); ecrire(ronde(p), 'pieces', ident(p)); P.append([ident(p), n, bloc])
    ecrire(ronde(PILE), 'pieces', 'pile')
    assert len({s[0] for s in S}) == len(S) and len({p[0] for p in P}) == len(P) and DEPART in {p[0] for p in P}
    json.dump({'sleeves': S, 'pieces': P, 'depart': DEPART}, open(os.path.join(H, 'tresors.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(S), 'sleeves,', len(P), 'pièces')


main()
