"""Immeubles new-yorkais autour du centre : 14 modèles (brownstones, lofts, briques, tours) posés le long des rues."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import plan as PL
r = random.Random(12); MOD = []
def ac(b): b.box(-.36, .36, -.30, .12, 0, .46, 'p_white', .012); [b.box(-.32, .32, -.305, -.30, .06+i*.07, .09+i*.07, 'p_gray') for i in range(5)]
NOMS = ['PIZZA RAPIDO', 'NAILS & CO', 'PRESSING', 'DELI 24H', 'QUINCAILLERIE', 'FLEURISTE', 'OPTIQUE', 'BAGELS', 'PHARMACIE', 'TAILLEUR', 'KEBAB', 'PRÊT SUR GAGES', 'CAVE À VINS', 'JOUETS']
def perron(b, u, h=1.1): [b.box(u-1.0, u+1.0, .3+i*.28-.0, 2.2, 0, h-(i)*h/6, 'brique_p') if False else b.box(u-1.0, u+1.0, 0, 2.0-i*.28, 0, (i+1)*h/6, 'en_brique') for i in range(6)]; [b.tube([(u+s*.95, 2.0, .9), (u+s*.95, .1, h+.9)], .03, 'p_black', 7) for s in (1, -1)]; [b.tube([(u+s*.95, y, 0), (u+s*.95, y, .9+(2-y)*h/2)], .025, 'p_black', 6) for s in (1, -1) for y in (2.0, 1.0, .1)]
SP = [('brick', 15, 14, 4, 'brick_dark', 1), ('brick', 13, 15, 5, 'brick_red', 2), ('stone', 16, 16, 7, None, 0), ('brick', 14, 14, 3, 'en_brique', 1), ('modern', 20, 18, 14, None, 0), ('stucco', 14, 15, 4, None, 1), ('brick', 18, 16, 6, 'brick_tan', 2), ('stone', 20, 18, 11, 'concrete', 0), ('brick', 12, 14, 4, 'brick_white', 1), ('modern', 22, 20, 20, 'brick_dark', 0), ('brick', 16, 15, 5, 'en_ardoise', 2), ('stucco', 13, 13, 3, 'stucco_b', 1), ('stone', 22, 20, 16, 'brick_tan', 0), ('brick', 15, 15, 6, 'brick_red', 2)]
for i, (sty, L, W, n, wall, q) in enumerate(SP):
    rng.seed(i+40); o = building(f'bloc_{i}', -L/2, L/2, -W, 0, n, sty, {'N': [NOMS[i]]} if i % 4 != 0 and q else {'N': [NOMS[i], NOMS[(i+5) % 14]]} if L >= 18 else {}, wall=wall, tank=n >= 5, fesc='N' if q == 2 else None, acs=.18, awn=('fab_r', 'fab_g', 'fab_b', 'fab_y')[i % 4]); INST.clear(); C['05_immeubles'].objects.unlink(o); MOD.append((o, L, W, n))
def ligne(x0, y0, x1, y1, haut, pas=.6, saute=()):
    """aligne des immeubles, façade N tournée à gauche du sens de marche"""
    D_ = math.hypot(x1-x0, y1-y0); a = math.degrees(math.atan2(y1-y0, x1-x0)); u = 0; k = r.randrange(14)
    while True:
        k = r.choice([j for j in range(14) if j != k and MOD[j][3] <= haut]); o, L, W, n = MOD[k]
        if u+L > D_: break
        cx, cy = x0+(u+L/2)*math.cos(math.radians(a)), y0+(u+L/2)*math.sin(math.radians(a)); u += L+pas
        if any(abs(cx-sx) < sr and abs(cy-sy) < sr for sx, sy, sr in saute): continue
        q = put(o, U, cx, cy, a, 1., -.02); q.name = 'bloc_x'; b.push(cx, cy, 0, a); b.box(-L/2-.3, L/2+.3, -W-1, .1, -.12, Z-.01, 'sidewalk'); b.pop()
b = MB('parcelles', C['01_rues'])
A_, S_ = 10.8, 9.0
# avenue ouest et est, rue nord et sud (façades vers la chaussée)
ligne(-88, -A_, -285, -A_, 11); ligne(-196, A_, -88, A_, 11) if False else ligne(-190, A_+0, -88, A_, 0) if False else None
def cote(x0, y0, x1, y1, h): ligne(x0, y0, x1, y1, h)
cote(232, A_, 86, A_, 20) if False else None
# façade N = +y local : bâtiment au sud de la rue -> a=0 (regarde le nord) ; au nord de la rue -> a=180
ligne(-280, -A_-.0, -88, -A_, 16); ligne(-88, A_, -186, A_, 16); ligne(88, -A_, 226, -A_, 20); ligne(470, A_, 88, A_, 20); ligne(255, -A_, 262, -A_, 3)
ligne(-S_, 210, -S_, 74, 14) if False else None
ligne(-S_, 208, -S_, 74, 14); ligne(S_, 74, S_, 208, 14); ligne(-S_, -74, -S_, -180, 14); ligne(S_, -230, S_, -74, 14); ligne(S_, -440, S_, -262, 7); ligne(-S_, -350, -S_, -440, 7)
ligne(490, -200, 490, -14, 7) if False else None
for x in (-150, -120, 130, 190, 320, 400): garer(r.choice(['berline_kerion', 'suv_altaro', 'compacte_orsa', 'break_tarn', 'coupe_mirel', 'monospace_nomade', 'fourgon_atlas']), x, 5.9*(1 if x % 20 else -1), 180 if x % 20 else 0, .02)
b.build()
for l in (([-90, 8.8], [-186, 8.8]), ([90, -8.8], [225, -8.8]), ([90, 8.8], [225, 8.8]), ([-7.2, 80], [-7.2, 205]), ([7.2, -80], [7.2, -225])): pied(*l, *[[p[0]+.4, p[1]+.4] for p in l[::-1]])
fini('q5', [dict(nom='Midtown', p=[150, 30]), dict(nom='Bas de la ville', p=[0, -300])])
