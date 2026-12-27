"""Génère dex.json (espèces du Pokédex) et images/dex/<génération>.webp (silhouettes) pour le Pokédex de l'hermine.
Usage : python3 outils/gen_dex.py DOSSIER_CSV DOSSIER_IMAGES
  DOSSIER_CSV    pokemon_species.csv, pokemon_species_names.csv et pokemon_types.csv, depuis github.com/PokeAPI/pokeapi (data/v2/csv)
  DOSSIER_IMAGES <numéro>.png, depuis github.com/PokeAPI/sprites (sprites/pokemon/other/home) ; seul le contour en est gardé
Une espèce : [nom français, catégorie (« Pokémon Souris »), génération, types, numéro de la pré-évolution ou 0]. Le lien carte -> espèce est dans pk.json (gen_pk.py).
Planche d'une génération : 16 silhouettes blanches par ligne, 128 px chacune, dans l'ordre des numéros."""
import csv, json, os, sys
from PIL import Image

C, I = sys.argv[1:3]; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PAR, PX = 16, 128
lire = lambda n: csv.DictReader(open(os.path.join(C, n + '.csv'), encoding='utf-8'))
noms = {int(r['pokemon_species_id']): (r['name'], r['genus']) for r in lire('pokemon_species_names') if r['local_language_id'] == '5'}   # 5 = français
types = {}
for r in lire('pokemon_types'): types.setdefault(int(r['pokemon_id']), []).append(int(r['type_id']))
esp = {int(r['id']): r for r in lire('pokemon_species')}
assert sorted(esp) == list(range(1, len(esp) + 1))
dex = [[*noms[n], int(r['generation_id']), types[n], int(r['evolves_from_species_id'] or 0)] for n, r in sorted(esp.items())]
json.dump(dex, open(os.path.join(H, 'dex.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
os.makedirs(os.path.join(H, 'images', 'dex'), exist_ok=True)
for g in sorted({d[2] for d in dex}):
    ns = [i for i, d in enumerate(dex, 1) if d[2] == g]; assert ns == list(range(ns[0], ns[-1] + 1))
    al = Image.new('L', (PAR * PX, -(-len(ns) // PAR) * PX))
    for i, n in enumerate(ns):
        a = Image.open(os.path.join(I, f'{n}.png')).convert('RGBA').getchannel('A'); a = a.crop(a.point(lambda v: 255 * (v > 40)).getbbox()); a.thumbnail((PX - 10, PX - 10), Image.LANCZOS)
        al.paste(a, (i % PAR * PX + (PX - a.width) // 2, i // PAR * PX + (PX - a.height) // 2))
    im = Image.new('RGBA', al.size, (255, 255, 255, 0)); im.putalpha(al); p = os.path.join(H, 'images', 'dex', f'{g}.webp'); im.save(p, quality=60, alpha_quality=70, method=6)
    print(g, len(ns), 'silhouettes', os.path.getsize(p) // 1024, 'Ko')
print(len(dex), 'espèces')
