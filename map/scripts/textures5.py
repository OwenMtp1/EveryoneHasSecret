"""Textures photo réalistes : asphalte usé, trottoirs en dalles coulées, briques, enduits (Poly Haven, CC0), avec variations larges contre la répétition. python3 scripts/textures5.py"""
import numpy as np, os, urllib.request, cv2, json
H = os.path.dirname(os.path.abspath(__file__)); T = H+'/../textures'; SRC = '/home/claude/src/tx'; os.makedirs(SRC, exist_ok=True)
def get(s, m, r='2k'):
    for mm in (m,)+{'diff': ('col_1', 'diffuse', 'col_01', 'col'), 'nor_gl': ('nor_gl',), 'rough': ('rough',)}[m]:
        f = f'{SRC}/{s}_{mm}_{r}.jpg'
        if not os.path.exists(f):
            try: open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{r}/{s}/{s}_{mm}_{r}.jpg', headers={'User-Agent': 'carte'}), timeout=120).read())
            except Exception: os.path.exists(f) and os.remove(f); continue
        return cv2.imread(f)[..., ::-1].astype(np.float32)/255
    raise SystemExit(s+' '+m)
rg = np.random.default_rng(8); R = 2048
def bruit(f, n=4, res=R): # bruit périodique
    o = np.zeros((res, res), np.float32); a = 1; t = 0
    for i in range(n): g = rg.random((f*2**i,)*2).astype(np.float32); g = np.pad(g, 3, mode='wrap'); k = res//(f*2**i); b = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); c = 3*k; b = np.roll(b[c:c+f*2**i*k, c:c+f*2**i*k], 0); b = cv2.resize(b, (res, res)); o += a*b; t += a; a *= .5
    return o/t
def rep(a, k): a = cv2.resize(a, (R//k, R//k), interpolation=cv2.INTER_AREA); return np.tile(a, (k, k, 1))
def lum(a): return a@np.array([.3, .59, .11], np.float32)
def ecrit(n, c, nor, ro): [cv2.imwrite(f'{T}/{n}_{k}.jpg', (np.clip(a, 0, 1)*255).astype(np.uint8)[..., ::-1] if a.ndim == 3 else (np.clip(a, 0, 1)*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92]) for k, a in (('c', c), ('n', nor), ('r', np.repeat(ro[..., None], 3, 2) if ro.ndim == 2 else ro))]; print(n, (c.mean((0, 1))*255).round())
e = lambda x: x[..., None]
def norm(h, k): gx = np.roll(h, -1, 1)-np.roll(h, 1, 1); gy = np.roll(h, -1, 0)-np.roll(h, 1, 0); n = np.dstack([-gx*k, gy*k, np.ones_like(h)]); return n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5
def melN(a, b): q = a*2-1; p = b*2-1; r = np.dstack([q[..., 0]+p[..., 0], q[..., 1]+p[..., 1], q[..., 2]*p[..., 2]]); return r/np.linalg.norm(r, axis=2, keepdims=True)*.5+.5
def sat(c, k): return e(lum(c))+(c-e(lum(c)))*k
# asphalte clair et usé (4 m)
c = sat(get('asphalt_04', 'diff'), .5); c = c/c.mean()*.43; f = get('asphalt_02', 'diff'); fl = lum(f); fis = np.clip((fl/cv2.GaussianBlur(fl, (0, 0), 30)-.35)/.3, 0, 1); g = bruit(3); c = c*(.84+.32*e(g))*(.74+.26*e(fis))*np.array([1.0, 1., .985]); gr = rg.normal(0, 1, (R, R)).astype(np.float32); gr = cv2.GaussianBlur(gr, (0, 0), .8); c *= 1+.10*e(gr); ecrit('asphalt', c, melN(get('asphalt_04', 'nor_gl'), get('asphalt_02', 'nor_gl')), .82+.12*g)
# trottoir : dalles coulées de 1,5 m (3 x 3 = 4,5 m), joints, auréoles, chewing-gums
b = sat(get('concrete_floor_worn_001', 'diff'), .2); a6 = sat(get('asphalt_06', 'diff'), .55); c = a6/a6.mean()*.60*(.72+.28*b/b.mean()); q = R/3; yy, xx = np.mgrid[0:R, 0:R]; i, j = (xx//q).astype(int) % 3, (yy//q).astype(int) % 3; tone = rg.uniform(.86, 1.08, (3, 3)); c *= e(tone[j, i]); dx = np.minimum(xx % q, q-xx % q); dy = np.minimum(yy % q, q-yy % q); d = np.minimum(dx, dy); jo = np.clip(d/7, 0, 1); bord = np.clip(d/60, 0, 1); c *= e(.38+.62*jo)*e(.90+.10*bord); s = bruit(4); c *= .80+.36*e(s)
gum = np.ones((R, R), np.float32); [cv2.circle(gum, (int(x), int(y)), int(rr), float(v), -1, cv2.LINE_AA) for x, y, rr, v in zip(rg.uniform(0, R, 95), rg.uniform(0, R, 95), rg.uniform(3, 8, 95), rg.uniform(.45, .8, 95))]; c *= e(cv2.GaussianBlur(gum, (0, 0), 1)); fis2 = np.rot90(fis); c *= e(.72+.28*np.where(((i+j) % 3 == 0), fis2, 1)); h = jo*3+cv2.GaussianBlur(gr, (0, 0), 1.2)*.8
ecrit('sidewalk', c*np.array([1.01, 1., .965]), norm(h, 1.6), .80+.12*s)
# briques : 2 x 2 motifs + taches larges
def brique(n, s, k, moy, sa=.85, eau=.30, nk=1):
    c = rep(sat(get(s, 'diff'), sa), k); c = c/c.mean()*moy; g, g2 = bruit(2), bruit(6); c = c*(1-eau/2+eau*e(g))*(.93+.14*e(g2)); ecrit(n, c, rep(get(s, 'nor_gl'), k), lum(rep(get(s, 'rough'), k))*.5+.45)
brique('brick_red', 'red_brick_03', 2, .345, 1.0); brique('brick_dark', 'brick_wall_10', 2, .27, .8); brique('brick_tan', 'brick_wall_11', 1, .47, .75, .22); brique('brick_white', 'brick_wall_13', 2, .62, .5, .24); brique('briques_v', 'castle_brick_07', 1, .33, .85)
# enduits extérieurs, murs intérieurs lisses
def enduit(n, s, moy, sa=.5, am=.28, k=1, nk=1., cc=1.):
    c = rep(sat(get(s, 'diff'), sa), k); c = c/c.mean()*moy; mo = c.mean((0, 1)); c = mo+(c-mo)*cc; g = bruit(3); c *= 1-am/2+am*e(g); nn = rep(get(s, 'nor_gl'), k)*2-1; nn[..., :2] *= nk; nn /= np.linalg.norm(nn, axis=2, keepdims=True); ecrit(n, c, nn*.5+.5, .82+.12*g)
enduit('stucco', 'plastered_wall', .70, .6, .22); enduit('mur_lisse', 'painted_plaster_wall', .88, .3, .05, 1, .35, .6); enduit('plaster', 'plastered_wall_02', .84, .4, .05, 1, .4, .4); enduit('concrete', 'concrete_floor_worn_001', .60, .25, .26); enduit('enduit_v', 'plastered_wall_04', .62, .5, .28)
