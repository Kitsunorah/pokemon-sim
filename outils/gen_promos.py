"""Promos et Coffrets Dresseur d'Élite : écrit promos.json et images/coffrets/.
Usage : python3 outils/gen_promos.py DOSSIER_CACHE   (Pillow et numpy ; ce qui est déjà dans le cache n'est pas redemandé, le vider pour voir les nouvelles promos)
Promos : liste, noms français et numéros de Pokédex par api.tcgdex.net. Images : assets.tcgdex.net, sinon TCGplayer (en anglais) quand TCGdex n'en a pas.
  Les images de TCGdex pour Méga-Évolution (mep) sont en anglais, même à l'adresse française (vu le 2026-12-27) : les noms affichés, eux, sont français.
Coffrets : photo, nombre de boosters et promo d'après la fiche de chaque « Elite Trainer Box » de TCGplayer (tcgcsv.com), numéros des promos recoupés avec
  Bulbapedia (« SWSH / SVP / MEP Black Star Promos », lu le 2026-12-27) ; Kyogre d'Impérium Delta (ME06) : pikawiz.com et wargamer.com, numéro d'après TCGplayer.
  Les coffrets ordinaires d'Épée et Bouclier n'avaient pas de promo : le jeu y met une promo au hasard du bloc (invention assumée, dite dans l'appli).
  Célébrations : le vrai coffret contient aussi 5 boosters d'autres extensions, non simulés.
Nouvelle extension : une ligne dans COFFRETS (sa sleeve est celle de tresors.json, à faire avant avec gen_tresors.py)."""
import concurrent.futures, json, os, re, sys, urllib.error, urllib.request
import numpy as np
from PIL import Image, ImageDraw

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CACHE = sys.argv[1]
# clé du tiroir : bloc, série et extension TCGdex, préfixe des identifiants, groupe TCGplayer, couleurs
TIROIRS = {'PR-EB': ('Épée et Bouclier', 'swsh', 'swshp', '', 2545, ['#2f7fd0', '#a5203a']), 'PR-EV': ('Écarlate et Violet', 'sv', 'svp', 'SVP-', 22872, ['#e0402f', '#7a3fc0']),
           'PR-ME': ('Méga-Évolution', 'me', 'mep', 'MEP-', 24451, ['#e08a2a', '#2a5a9a'])}
# extension, produit TCGplayer, boosters, promo (- : aucune dans le vrai coffret)
COFFRETS = '''EB01 206038 8 -|EB02 210572 8 -|EB03 216856 8 -|EB3.5 218791 10 SWSH050|EB04 221752 8 -|EB4.5 228821 10 SWSH087|EB05 229284 8 -|EB06 236261 8 -|EB07 242434 8 -|CEL 242811 10 SWSH144
EB08 247671 8 -|EB09 256138 8 -|EB10 265527 8 -|PGO 270708 10 SWSH223|EB11 277335 8 -|EB12 283401 8 -|EB12.5 453470 10 SWSH291
EV01 478335 9 SVP-014|EV02 493974 9 SVP-027|EV03 501264 9 SVP-044|EV3.5 503313 9 SVP-051|EV04 512815 9 SVP-065|EV4.5 528040 9 SVP-075|EV05 532845 9 SVP-097|EV06 543845 9 SVP-123
EV6.5 552999 9 SVP-129|EV07 557350 9 SVP-141|EV08 565630 9 SVP-159|EV8.5 593355 9 SVP-173|EV09 610930 9 SVP-189|EV10 624676 9 SVP-203|BLK 630686 9 SVP-209|WHT 630689 9 SVP-210
ME01 648394 9 MEP-010|ME02 654136 9 MEP-022|ME2.5 668496 9 MEP-031|ME03 672401 9 MEP-070|ME04 684450 9 MEP-080|ME05 692947 9 MEP-088|30A 704143 9 MEP-101|ME06 712102 9 MEP-117'''
UA = {'User-Agent': 'Mozilla/5.0 (compatible; hobby-research)'}


def lire(url, nom, tete=False):
    """contenu de l'adresse (gardé dans le cache), ou None si elle n'existe pas ; tete : demande seulement si elle existe"""
    f = os.path.join(CACHE, nom)
    if not os.path.exists(f):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA, method='HEAD' if tete else 'GET'), timeout=30) as r: d = r.read() if not tete else b'1'
        except urllib.error.HTTPError as e:
            if e.code not in (403, 404): raise
            d = b''
        open(f, 'wb').write(d)
    return open(f, 'rb').read() or None


def boite(i):
    """photo sur fond blanc : la boîte est convexe, donc son enveloppe suffit à la détourer, même quand elle est blanche"""
    lire(f'https://tcgplayer-cdn.tcgplayer.com/product/{i}_in_1000x1000.jpg', f'etb-{i}.jpg'); im = Image.open(os.path.join(CACHE, f'etb-{i}.jpg')).convert('RGB')
    m = np.asarray(im).min(2) < 247; pts = []
    for y in np.where(m.sum(1) > 2)[0]: xs = np.where(m[y])[0]; pts += [(int(xs[0]), int(y)), (int(xs[-1]) + 1, int(y))]
    pts = sorted(set(pts)); hull = demi(pts)[:-1] + demi(pts[::-1])[:-1]
    k = 4; g = Image.new('L', (im.width * k, im.height * k)); ImageDraw.Draw(g).polygon([(x * k, y * k) for x, y in hull], fill=255)
    im.putalpha(g.resize(im.size, Image.LANCZOS)); im = im.crop(im.getchannel('A').getbbox()); im.thumbnail((640, 640), Image.LANCZOS)
    return im


def demi(P):
    """moitié de l'enveloppe convexe (Andrew)"""
    h = []
    for p in P:
        while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
        h.append(p)
    return h


def main():
    os.makedirs(CACHE, exist_ok=True); os.makedirs(os.path.join(H, 'images', 'coffrets'), exist_ok=True)
    cof = [l.split() for t in COFFRETS.split('\n') for l in t.split('|')]; du_coffret = {c[3] for c in cof}; sets, anglais = {}, 0
    for k, (bloc, serie, ext, pre, groupe, coul) in TIROIRS.items():
        prod = {}
        for p in json.loads(lire(f'https://tcgcsv.com/tcgplayer/3/{groupe}/products', f'tcg-{groupe}.json'))['results']:
            n = next((e['value'] for e in p['extendedData'] if e['name'] == 'Number'), '').split('/')[0].strip()
            if n and (n not in prod or len(p['name']) < len(prod[n]['name'])): prod[n] = p          # le nom le plus court : ni [Staff], ni tampon Pokémon Center
        ids = [c['localId'] for c in json.loads(lire(f'https://api.tcgdex.net/v2/fr/sets/{ext}', f'{ext}.json'))['cards']]

        def carte(n):
            c = json.loads(lire(f'https://api.tcgdex.net/v2/fr/cards/{ext}-{n}', f'{ext}-{n}.json')); img = f'https://assets.tcgdex.net/fr/{serie}/{ext}/{n}/high.webp'; en = False
            if not lire(img, f'img-{ext}-{n}', True):
                num = prod.get(n, {}).get('productId') or next(v['thirdParty']['tcgplayer'] for v in c['variants_detailed'] if (v.get('thirdParty') or {}).get('tcgplayer'))
                img = f'https://tcgplayer-cdn.tcgplayer.com/product/{num}_in_1000x1000.jpg'; en = True; assert lire(img, f'img-{ext}-{n}-tcg', True), (ext, n, 'aucune image')
            i, d = pre + n, c.get('dexId') or [0]; assert d != [0] or c['category'] != 'Pokémon', i
            return [i, c['name'], 'PRX' if re.search(r'(-ex|[ -]V|VMAX|VSTAR|V-UNION)$', c['name']) else 'PRC' if i in du_coffret else 'PR', img, d[0] if len(d) == 1 else d], en
        with concurrent.futures.ThreadPoolExecutor(6) as ex: L = list(ex.map(carte, ids))
        anglais += sum(e for _, e in L); sets[k] = {'name': f'Promos {bloc}', 'short': f'Promos {bloc}', 'bloc': bloc, 'promo': 1, 'colors': coul, 'boxPacks': 1, 'packSize': 1, 'types': [], 'off': {}, 'est': 1, 'weights': {}, 'alias': {}, 'cards': [c for c, _ in L]}
        print(k, len(L), 'promos,', sum(e for _, e in L), 'images de TCGplayer')
    connues = {c[0] for s in sets.values() for c in s['cards']}; assert du_coffret - {'-'} <= connues, du_coffret - connues
    for _, i, _, _ in cof: boite(i).save(os.path.join(H, 'images', 'coffrets', i + '.webp'), quality=84, method=6)
    out = {'sets': sets, 'coffrets': [[k, i, int(n), '' if p == '-' else p] for k, i, n, p in cof]}
    json.dump(out, open(os.path.join(H, 'promos.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(cof), 'coffrets')


main()
