"""Remplace les matières générées par de vraies photos (Poly Haven, CC0).
À lancer après textures.py et textures2.py. Cache : ~/.cache/quartier (ou $CACHE)."""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(here, 'textures2.py')).read().split("two('w_police'")[0].replace('os.path.abspath(__file__)', "os.path.join(here, 'x')"))
CA = os.environ.get('CACHE', os.path.expanduser('~/.cache/quartier')); os.makedirs(CA, exist_ok=True)
def get(u, p):
    if not (os.path.exists(p) and os.path.getsize(p)): subprocess.run(['curl', '-sf', '-m', '180', '--retry', '3', '-o', p, u], check=True)
    return p
CAT = json.load(open(get('https://api.polyhaven.com/assets?t=textures', CA+'/catalogue.json')))
def fetch(s, res='2k'):
    f = json.load(open(get('https://api.polyhaven.com/files/'+s, f'{CA}/{s}.json'))); o = {}
    for k, v in f.items():
        m = {'diffuse': 'c', 'nor_gl': 'n', 'rough': 'r'}.get(k.lower())
        if m: e = v.get(res) or v['1k']; o[m] = get((e.get('jpg') or e['png'])['url'], f'{CA}/{s}_{m}_{res}.jpg')
    return o
dim = lambda s: CAT[s]['dimensions'][0]/1000
def rd(s, m, res='2k'): 
    p = fetch(s, res).get(m); im = Image.open(p); 
    if im.mode.startswith('I'): im = Image.fromarray((np.asarray(im)/257).astype('uint8'))
    return im.convert('RGB' if m != 'r' else 'L')
lum = lambda a: a@np.array([.3, .59, .11])
def teinte(rgb, c, k=1., sat=.25, moy=None):
    """recolore une photo vers c en gardant ses détails de lumière et un peu de sa couleur"""
    l = lum(rgb); l = l/(moy or l.mean()); q = rgb/(l[..., None]*lum(rgb).mean()+1e-4); q = q/q.mean((0, 1)); return np.clip(H(c)*np.clip(1+(l-1)*k, .05, 2.2)[..., None]*lerp(1, q, sat), 0, 1)
SZ = {}
def ecrit(name, rgb, nor, ro, taille, res=1024):
    im = Image.fromarray((np.clip(rgb, 0, 1)*255).astype('uint8')); im.resize((res, res), Image.LANCZOS).save(f'{OUT}/{name}_c.jpg', quality=87)
    nor = nor/np.linalg.norm(nor, axis=2, keepdims=True); Image.fromarray(((nor*.5+.5)*255).astype('uint8')).resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/{name}_n.jpg', quality=84)
    r = Image.fromarray((np.clip(ro, .03, 1)*255).astype('uint8')).resize((1024, 1024), Image.LANCZOS); z = Image.new('L', r.size); Image.merge('RGB', (z, r, z)).save(f'{OUT}/{name}_r.jpg', quality=80); SZ[name] = round(taille, 3)
A = lambda im: np.asarray(im, 'f')/255
def simple(name, s, c=None, k=1., sat=.3, r=1., r0=0., nk=1., res=1024, mul=1., taille=None, fn=None):
    rgb = A(rd(s, 'c')); rgb = teinte(rgb, c, k, sat) if c else rgb*mul; nor = A(rd(s, 'n'))*2-1; nor[..., :2] *= nk; ro = A(rd(s, 'r'))*r+r0; rgb = fn(rgb) if fn else rgb; ecrit(name, rgb, nor, ro, taille or dim(s), res)
todo = 'clean_asphalt concrete_pavement concrete_wall_008 gravel_floor_02 leafy_grass brown_mud_leaves_01 bark_platanus weathered_planks red_brick factory_brick brick_wall_10 whitewashed_brick brick_wall_001 painted_plaster_wall marble_01 long_white_tiles white_plaster_02 wood_table_worn oak_veneer_01 old_wood_floor herringbone_parquet floor_tiles_08 floor_tiles_06 rough_linen poly_wool_herringbone blue_metal_plate painted_metal_shutter concrete_floor_02 plaster_grey_04 corrugated_iron_02 leather_white rusty_metal_04 terrazzo_tiles checkered_pavement_tiles marble_tiles grey_plaster_02 painted_brick peeling_painted_wall blue_plaster_weathered red_plaster_weathered wooden_panels painted_worn_brick red_bricks_04 plastered_wall_04 decrepit_wallpaper dark_wooden_planks damaged_plaster'.split()
with ThreadPoolExecutor(8) as ex: list(ex.map(fetch, todo))
# --- matières simples
tache = lum(A(rd('concrete_floor_02', 'c'))); tache = np.asarray(Image.fromarray(tache/tache.mean()).resize((2048, 2048)))
simple('asphalt', 'clean_asphalt', res=2048, taille=4.2, fn=lambda q: teinte(q, '3d3d3f', 2.2, .1)*np.clip(e(.55+.45*tache[:q.shape[0], :q.shape[1]]), .5, 1.4)); simple('sidewalk', 'concrete_pavement', '9a968f', 1.25, .25, res=2048); simple('concrete', 'concrete_wall_008', 'a39f97', 1.3, .2); simple('gravel', 'gravel_floor_02', '8b867d', 1, .3)
simple('grass', 'leafy_grass', '4f5c31', 1.35, .8, res=2048); simple('dirt', 'brown_mud_leaves_01', '4e3c2b', 1.2, .5); simple('bark', 'bark_platanus', '6a5a4b', 1.3, .4); simple('deck', 'weathered_planks', '7d7064', 1.2, .5)
simple('brick_red', 'red_brick', res=2048, mul=np.array([.86, .76, .74])); simple('brick_tan', 'factory_brick', 'b39570', 1.2, .5, res=2048); simple('brick_dark', 'brick_wall_10', '4f3a34', 1.25, .5, res=2048); simple('brick_white', 'whitewashed_brick', 'cdc6b9', 1.1, .4, res=2048)
simple('stucco', 'painted_plaster_wall', 'dcd7cd', 1.6, .15); simple('stone', 'marble_01', 'bdb29c', 1.5, .5, res=2048); simple('metro', 'long_white_tiles', 'e4e4de', 1, .2); simple('plaster', 'white_plaster_02', 'dedad0', 1., .15)
simple('wood', 'wood_table_worn', '6e4528', 1.2, .5, taille=1.1); simple('wood_light', 'oak_veneer_01', 'bd9468', 1.2, .5); simple('parquet', 'herringbone_parquet', '96683f', 1.2, .5, r=.7); simple('plancher_use', 'old_wood_floor', '6a452b', 1.35, .35, r=.72, res=2048); simple('tile_floor', 'floor_tiles_08', 'b5aea2', 1.1, .3, r=.7)
simple('carpet', 'poly_wool_herringbone', '4a545f', 1.4, .1); simple('fabric', 'rough_linen', 'd0d0d0', 1.6, 0, taille=.5); simple('painted', 'blue_metal_plate', 'dedede', .32, 0, r=.8, nk=.6); simple('shutter', 'painted_metal_shutter', 'a2a6a9', 1.2, .2); simple('platre_vieux', 'plaster_grey_04', 'bfb6a4', 1.4, .2); simple('tole', 'corrugated_iron_02', '5b5e61', 1.3, .2); simple('cuir', 'leather_white', 'c9c9c9', 2.2, 0, r=.75, nk=1.6); simple('rouille', 'rusty_metal_04', res=1024); simple('terrazzo', 'terrazzo_tiles', 'b3ab9d', 1.8, .4, r=.45)
# damiers : photo de carreaux + deux couleurs
def damier(name, a, b, n=8, t=2.4, k=1.1, r0=.55):
    d = lum(A(rd('white_plaster_02', 'c').resize((N, N)))); d = d/d.mean(); d2 = lum(A(rd('concrete_floor_02', 'c').resize((N, N)))); d2 = d2/d2.mean(); nor = A(rd('white_plaster_02', 'n').resize((N, N)))*2-1; nor[..., :2] *= .5
    ids, m_ = grid(n, n, 0, (.012, .012)); yy, xx = np.mgrid[0:N, 0:N]*n//N; c = np.where(e((xx+yy) % 2 == 0), H(a), H(b))*(.9+.2*e(R.random(n*n)[ids])); rgb = c*np.clip(1+(e(d)-1)*k*2.2, .3, 1.6)*np.clip(1+(e(d2)-1)*.45, .5, 1.3)*(.35+.65*e(m_))
    nor[..., 0] -= (np.roll(m_, -1, 1)-np.roll(m_, 1, 1))*1.5; nor[..., 1] += (np.roll(m_, -1, 0)-np.roll(m_, 1, 0))*1.5; ro = np.clip(r0-.3+.55*(1-np.clip(d2, .5, 1.2)/1.2)+.4*(1-m_)+.1*mid, .12, .95); ecrit(name, rgb, nor, ro, t, 2048)
damier('damier', '1e1e1f', 'd8d1c1'); damier('damier_rouge', '7a201c', 'd2c8b1'); damier('lino_old', '73857a', 'aeac97', 8, 3.2, .8, .6)
simple('mosaique', 'marble_tiles', 'c9c3b4', .8, .25, r=.7)
# béton de garage : photo + huile
def huile(rgb): g = ss(.55, .85, noise(1.5, 2)); return teinte(rgb, '77736c', 1.2, .3)*(1-.5*e(g))
simple('beton_huile', 'concrete_floor_02', fn=huile, r=.8, res=2048)
# --- murs intérieurs composés (4,2 m)
def couche(s, c=None, k=1., sat=.25, rep=None, mul=1.):
    n = rep or max(1, round(M/dim(s))); t = lambda m: A(Image.fromarray(np.tile(np.asarray(rd(s, m).resize((N//n+1,)*2, Image.LANCZOS)), (n, n) if m == 'r' else (n, n, 1))).crop((0, 0, (N//n+1)*n, (N//n+1)*n)).resize((N, N), Image.LANCZOS))
    rgb = t('c'); return (teinte(rgb, c, k, sat) if c else np.clip(rgb*mul, 0, 1)), t('n')*2-1, t('r')
def mur(name, bas, haut, h=1.25, bande=None, plinthe='26211c', amt=1., rb=.8, motif=None, extra=None, res=2048):
    lo = (Zf < h).astype(float) if h else np.zeros((N, N)); a, na, ra = bas or haut; b, nb, rb2 = haut; b = motif(b) if motif else b; rgb = lerp(b, a, e(lo)); nor = lerp(nb, na, e(lo)); ro = lerp(rb2, ra*rb, lo); hg = np.zeros((N, N))
    if extra: rgb, ro = extra(rgb, ro)
    if bande: s = (Zf > h) & (Zf < h+.06); rgb = np.where(e(s), H(bande)*(.85+.3*e(mid)), rgb); hg += s*1.; ro = np.where(s, .4, ro)
    if plinthe: s = Zf < .11; rgb = np.where(e(s), H(plinthe)*(.8+.4*e(mid)), rgb); hg += s*1.; ro = np.where(s, .5, ro)
    nor = nor.copy(); nor[..., 1] += (np.roll(hg, -1, 0)-np.roll(hg, 1, 0))*1.5; rgb = wear(rgb, amt*.8); ecrit(name, rgb, nor, ro, M, res)
def nuance(q): return (q[0]*(.78+.44*e(noise(1.6, 1))), q[1], q[2])
P1 = lambda c, k=1.3: nuance(couche('plaster_grey_04', c, k, .2, rep=2)); P2 = lambda c, k=1.3: nuance(couche('grey_plaster_02', c, k, .3, rep=2)); T = lambda c: couche('long_white_tiles', c, 1.1, .1); PB = lambda c: couche('painted_brick', c, 1.3, .15)
mur('w_police', PB('4a6873'), P1('c6bfa9'), 1.25, '1d2a30'); mur('w_shop', PB('55735a'), P1('cfc5aa'), 1.1, 'a8322a'); mur('w_diner', T('3a938f'), P1('e0d2b4', 1.), 1.2, 'd2d2ce', amt=.7); mur('w_barber', T('dedcd3'), P2('24443c', .8), 1.5, '141414', amt=.6); mur('w_laundry', T('d0a945'), P1('cfc7b3'), 1.35, '2f5f8a'); mur('w_bain', T('8fb0a9'), P1('d6d0bf'), 1.6, '2a3b3c')
mur('w_tattoo', couche('dark_wooden_planks', '232326', 1.2, .2), couche('peeling_painted_wall', '6a2826', 1.1, .3), 1.1, 'b08b3e'); mur('w_apart', None, P2('b89f7e', 1.1), 0, amt=.8); mur('w_apart2', None, couche('blue_plaster_weathered', '4c5d69', 1.2, .3), 0, amt=.7); mur('w_disc', None, couche('blue_plaster_weathered', '3d3359', 1.2, .3), 0, amt=.7)
wp = couche('wooden_panels', '6b3c24', 1.25, .5, rep=max(1, round(M/dim('wooden_panels'))))
def papier(b): px, pz = (X/.35) % 1-.5, (Zh/.35+.5*(np.floor(X/.35) % 2)) % 1-.5; p = (np.abs(np.hypot(px*1.6, pz)-.30) < .035) | (np.hypot(px, pz*.7) < .10) | (np.abs(np.abs(px)-.22-.12*np.cos(pz*9)) < .02); l = lum(b); return np.where(e(p), H('b0924f'), H('24443b'))*e(l/l.mean())
mur('w_hotel', wp, couche('decrepit_wallpaper', '808080', .8, 0), 1.25, '3b2115', '2a170e', .5, .55, papier); mur('w_bar', couche('wooden_panels', '45291b', 1.25, .5), couche('red_plaster_weathered', '6a2a24', 1.2, .3), 1.3, '26160f', '1c110b', .9, .55)
mur('w_brick', None, couche('brick_wall_001', mul=1.05, rep=3), 0, None, None, .7)
def peint(c, cov, bandec=None):
    def f(rgb, ro): p = ss(cov-.02, cov+.02, noise(1.35, 3)*.8+fine*.2); l = lum(rgb); q = H(c)*np.clip(.55+.45*e(l/l.mean()), 0, 1.5); rgb = lerp(rgb, q, e(p)); s = (Zf > 1.35) & (Zf < 1.6) & (chip < .5); return (np.where(e(s), H(bandec)*np.clip(.5+.5*e(l/l.mean()), 0, 1.4), rgb) if bandec else rgb), lerp(ro, .6, p)
    return f
mur('w_boxe', None, couche('red_bricks_04', '7d4433', 1.2, .5), 0, None, None, 1., extra=peint('2d2d2f', .55, 'a8322a')); mur('w_garage', None, couche('painted_worn_brick', 'aeaca2', 1.3, .15), 0, None, None, 1.4, extra=peint('c6c3b7', .5, 'c79a26')); mur('w_brick_blanc', None, couche('brick_wall_001', mul=1.05, rep=3), 0, None, None, .8, extra=peint('d8d2c3', .47))
def laiton(rgb, ro): s = (Zf > 1.05) & (Zf < 1.13) | (Zf < .14); return np.where(e(s), H('8a6a34')*(.85+.3*e(mid)), rgb), np.where(s, .3, ro*.35)
mur('w_banque', None, couche('marble_01', 'dccfb6', .75, .3, rep=2), 0, None, None, .2, extra=laiton)
json.dump(SZ, open(OUT+'/tailles.json', 'w'), indent=0); print('photo ok', len(SZ))
