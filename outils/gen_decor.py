"""Décors de l'hermine (originaux de Norah) -> images/boutique-<pc|tel>.webp (la nuit), images/lumiere/base-<phase>-<pc|tel>.webp (aube, jour, couchant)
et images/comptoir/bord-base.webp (bord du tapis d'ouverture).
Usage : python3 outils/gen_decor.py DOSSIER_BOOSTER_SIM DOSSIER   (DOSSIER contient fond-boutique-pc.png et fond-boutique-tel.png) ; --voir : contours des fenêtres seulement
La méthode est celle de gen_lumiere.py ; seules les fenêtres changent : trois grandes baies sur PC, une seule sur téléphone."""
import os, sys, tempfile
from types import SimpleNamespace
import cv2
import numpy as np
from PIL import Image, ImageChops, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R, D = sys.argv[1:3]
sys.path.insert(0, os.path.abspath(R))
import gen_lumiere as g

RIEN = [(-60, 300), (-50, 300), (-50, 400)]
g.PLANS = {
    'pc': dict(sym=1345, c=(618, 727, 472, 196, 112), l=(478, 571, 474, 185, 102), r=(672.5, 145, 20, 20), rl=(-60, 240, 10, 10), p=[RIEN], lune=(676, 198, 720, 244), devant=[(440, 60, 506, 264), (440, 300, 498, 412)]),
    'tel': dict(sym=758, c=(297, 461, 838, 402, 288), l=(-60, -40, 700, 330, 270), r=(379, 336, 30, 30), rl=(-60, 240, 10, 10), p=[RIEN], lune=(386, 428, 448, 490)),
}
g.paysage = lambda skin, fmt, src, P, folder: np.ones((src.height, src.width), np.float32)     # rien dehors que le ciel : pas de toits à garder
_min = ImageFilter.MinFilter                                           # vitres entières jusqu'au bord : le ciel va jusqu'aux montants
g.ImageFilter = SimpleNamespace(**{**vars(ImageFilter), 'MinFilter': lambda n: _min(min(n, 3))})


def nettoie(im, P):
    """plombs assombris et ciel lissé dans les baies : le ciel de nuit, presque noir en haut, se confond sinon avec les plombs"""
    a = np.array(im); x0, y0, x1, y1 = P['lune']; m = 14                                                  # la lune et son halo : on reprend la vitre voisine
    xs = np.arange(max(x0 - m, P['sym'] // 2 + 8), x1 + m); a[y0 - m:y1 + m, xs] = a[y0 - m:y1 + m, P['sym'] - xs]
    f = cv2.GaussianBlur(cv2.medianBlur(a, 3), (0, 0), .5).astype(np.float32)          # sans les plus petites étoiles
    gris = 1 - np.clip(((f[..., 2] - f[..., 0]) / (f[..., 2] + 4) - .26) / .16, 0, 1)                    # le métal est gris, le ciel franchement bleu
    lum = f @ np.float32([.3, .5, .2]); fond = cv2.blur(cv2.medianBlur(lum.astype(np.uint8), 21), (9, 9)).astype(np.float32)
    trait = np.clip((.72 - lum / (fond + 1)) / .25, 0, 1)                                                # et son contour est presque noir
    gris[(lum > fond * 1.75) & (lum > 95)] = 0                                                           # étoiles
    creux = (cv2.morphologyEx(lum, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)) - lum) / (fond + 6)
    trait = np.maximum(trait, np.clip((creux - .22) / .2, 0, 1))                                          # montants très fins
    plomb = np.maximum(gris, trait)[..., None]
    zone = np.asarray(ImageChops.lighter(*g.shapes(P, im.size)), np.float32)[..., None] / 255
    for x, y, u, v in P.get('devant', ()): zone = zone.copy(); zone[y:v, x:u] = zone[y:v, P['sym'] - u:P['sym'] - x] = 0   # balcons et lampes, devant les baies
    froid = (a[..., 2:].astype(np.float32) - a[..., :1] > 6) | (np.abs(a.astype(np.int16) - a.mean(-1, keepdims=True)).max(-1, keepdims=True) < 14)   # le balcon et les lampes, devant la baie, ne bougent pas
    froid = cv2.morphologyEx(froid.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))[..., None]
    ciel = np.maximum(cv2.medianBlur(a, 7), np.uint8([22, 48, 100])).astype(np.float32)
    return Image.fromarray((a + (ciel * (1 - plomb) + np.float32([10, 11, 15]) * plomb - a) * zone * froid).clip(0, 255).astype(np.uint8))


if __name__ == '__main__':
    for d in ('lumiere', 'comptoir'): os.makedirs(f'{HERE}/images/{d}', exist_ok=True)
    for fmt in ('pc', 'tel'):
        im = Image.open(f'{D}/fond-boutique-{fmt}.png').convert('RGB')
        if '--voir' in sys.argv:
            im.paste((0, 255, 90), mask=ImageChops.lighter(*g.shapes(g.PLANS[fmt], im.size)).filter(ImageFilter.FIND_EDGES)); im.save(f'{D}/voir-{fmt}.png'); continue
        im.save(f'{HERE}/images/boutique-{fmt}.webp', quality=86, method=6)
        T = tempfile.mkdtemp(); nettoie(im, g.PLANS[fmt]).save(f'{T}/fond-boutique-{fmt}.png')
        for nom, j in g.paint('base', fmt, T).items(): j.save(f'{HERE}/images/lumiere/base-{nom}-{fmt}.webp', quality=84, method=6)
        if fmt == 'pc': im.crop((640, 683, 1270, 756)).save(f'{HERE}/images/comptoir/bord-base.webp', quality=90, method=6)
