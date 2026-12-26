"""Détoure la planche d'expressions de l'hermine (originaux de Norah) -> images/hermine-<humeur>.webp, 648×864, même cadre que les sprites de booster-sim.
Usage : python3 outils/gen_hermine.py planche.png
Même méthode que gen_mascotte.py avec les cadres de cette planche ; la fourrure blanche sur fond crème demande un seuil plus fin."""
import os, sys
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROPS = {'charmant': (30, 45, 290, 392), 'heureux': (322, 45, 578, 392), 'surpris': (585, 45, 865, 392), 'calcul': (872, 55, 1125, 392),
         'arrogant': (30, 462, 300, 795), 'triste': (326, 460, 562, 795), 'agace': (598, 470, 860, 795), 'seducteur': (858, 475, 1105, 795)}
# morceaux de fond enfermés par le dessin (entre la joue et le gant, entre l'épaule et la queue) : un point de la planche dans chacun
POCHES = {'heureux': [(470, 235)], 'surpris': [(804, 278), (781, 356)], 'agace': [(775, 640)], 'seducteur': [(1057, 628)]}
K, W, H = 3, 648, 864
k3 = np.ones((3, 3), np.uint8)


def cut(sheet, box, poches=(), seuil=9):
    x0, y0, x1, y1 = box
    im = sheet[y0:y1, x0:x1]; h, w = im.shape[0] * K, im.shape[1] * K
    up = cv2.resize(im, (w, h), interpolation=cv2.INTER_LANCZOS4)
    lab = cv2.cvtColor(up, cv2.COLOR_BGR2LAB).astype(np.float32)
    bg = np.median(np.concatenate([im[:, :4].reshape(-1, 3), im[:, -4:].reshape(-1, 3), im[:4].reshape(-1, 3)]), 0)
    bl = cv2.cvtColor(np.uint8([[bg]]), cv2.COLOR_BGR2LAB).astype(np.float32)[0, 0]
    d = np.sqrt((((lab - bl) * (.7, 1.6, 1.6)) ** 2).sum(-1))          # la teinte crème compte plus que la clarté
    libre = (cv2.GaussianBlur(d, (0, 0), 1.6) < seuil).astype(np.uint8)
    libre = cv2.erode(libre, k3, iterations=2)                          # petites ouvertures du trait refermées
    _, l = cv2.connectedComponents(libre, connectivity=4)
    keep = (set(l[:, [0, -1]].ravel()) | set(l[0])) - {0}
    for x, y in poches:                                                 # la tache de fond la plus proche du point, à 5 px près
        cx, cy = int((x - x0) * K), int((y - y0) * K); z = l[cy - 15:cy + 16, cx - 15:cx + 16]; yy, xx = np.nonzero(z)
        assert len(yy), (x, y); i = ((yy - 15) ** 2 + (xx - 15) ** 2).argmin(); keep.add(z[yy[i], xx[i]])
    out = cv2.dilate(np.isin(l, list(keep)).astype(np.uint8), k3, iterations=3)
    band = cv2.dilate(out, k3, iterations=4)
    soft = np.clip((bg.mean() - up.mean(-1) - 4) / (bg.mean() - 90), 0, 1)
    alpha = np.where(out > 0, soft * (soft > .12), np.where(band > 0, soft, 1)).astype(np.float32)
    col = np.clip((up - (1 - alpha[..., None]) * bg) / np.maximum(alpha[..., None], .15), 0, 255)
    body = cv2.morphologyEx((alpha > .35).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    _, b, st, _ = cv2.connectedComponentsWithStats(body)
    main = (b == 1 + st[1:, 4].argmax()).astype(np.uint8)
    loin = cv2.dilate(main, k3, iterations=3) == 0
    col[loin] = (205, 212, 220); alpha[loin] *= .8                      # moustaches éclaircies : invisibles sinon sur fond sombre
    _, c, st, _ = cv2.connectedComponentsWithStats((alpha > .02).astype(np.uint8))
    alpha[(c != 1 + st[1:, 4].argmax()) & ((cv2.dilate(main, k3, iterations=40) == 0) | (np.arange(h)[:, None] > h * .7))] = 0
    bas = np.where(main.any(1))[0].max()
    alpha[int(bas - .12 * h):][loin[int(bas - .12 * h):]] = 0            # traits du comptoir sous les coudes
    f = np.clip((bas - 4 - np.arange(h)) / (.11 * h), 0, 1); alpha *= (f * f * (3 - 2 * f))[:, None]
    return Image.fromarray(cv2.cvtColor(np.dstack([col, alpha * 255]).astype(np.uint8), cv2.COLOR_BGRA2RGBA))


def cadre(im, r):
    c = Image.new('RGBA', (W, H)); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    c.paste(im, ((W - im.width) // 2, H - im.height)); return c


if __name__ == '__main__':
    s = cv2.imread(sys.argv[-1]); os.makedirs(HERE + '/images', exist_ok=True); L = {}
    for n, b in CROPS.items():
        im = cut(s, b, POCHES.get(n, ())); L[n] = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    r = min(min(W / i.width, H / i.height) for i in L.values())          # une seule échelle : la tête garde la même taille d'une humeur à l'autre
    for n, i in L.items(): cadre(i, r).save(f'{HERE}/images/hermine-{n}.webp', quality=88, method=6)
    t = Image.open(f'{HERE}/images/hermine-charmant.webp').convert('RGBA').crop((168, 40, 598, 470))   # la tête : icônes et bulle, en attendant un dessin de Norah
    t.resize((180, 180), Image.LANCZOS).save(f'{HERE}/images/hermine-tete.webp', quality=90)
    for nom, n, marge in (('croupier-192.png', 192, .06), ('croupier-512.png', 512, .06), ('croupier-maskable-512.png', 512, .16), ('apple-touch-icon.png', 180, .06), ('images/logo.webp', 256, .06)):
        c = Image.new('RGBA', (n, n), '#101a4a'); m = round(n * marge); u = t.resize((n - 2 * m, n - 2 * m), Image.LANCZOS)
        c.alpha_composite(u, (m, n - u.height)); os.makedirs(f'{HERE}/icones', exist_ok=True); c.convert('RGB').save(f'{HERE}/icones/{os.path.basename(nom)}')
    print('échelle', round(r, 3))
