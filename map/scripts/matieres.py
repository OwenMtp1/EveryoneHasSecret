"""Bibliothèque de matières partagée : web/data/tx_<texture>_{c,n,r}.webp + web/data/matieres.json {matière: [texture, relief]}. Chaque zone n'embarque plus ses textures."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zones')); sys.argv = ['x']
from base import *
exec(compile(open(os.path.join(HERE, 'zones', 'pieces.py')).read().split('def coque_')[0], 'pieces.py', 'exec'))
from PIL import Image
W = os.path.join(HERE, '..', 'web', 'data'); [os.remove(os.path.join(W, f)) for f in os.listdir(W) if f.startswith('tx_')]; J, vu, tot = {}, set(), 0; GR = {'asphalt', 'sidewalk', 'grass', 'brick_red', 'brick_tan', 'brick_dark', 'stone', 'herbe_l', 'roche_m', 'vieux_pave'}
for n, d in D.items():
    t = d['tex']
    if not t or '.' in t or not os.path.exists(f'{TEX}/{t}_c.jpg'): continue
    J[n] = [t, round(float(d['bump']), 2)]
    if t in vu: continue
    vu.add(t)
    for k, s, q in (('c', 1536 if t in GR else 1024, 80), ('n', 768 if t in GR else 512, 78), ('r', 512, 70)):
        im = Image.open(f'{TEX}/{t}_{k}.jpg').convert('RGB'); im = im.resize((min(s, im.size[0]),)*2, 3); f = f'{W}/tx_{t}_{k}.webp'; im.save(f, quality=q, method=5); tot += os.path.getsize(f)
# images uniques et feuillages (transparence) : partagés aussi
for n, d in list(D.items())+[('foret', dict(tex='foret.png')), ('epis', dict(tex='epis.png')), ('ecran2', D.get('ecran2') or dict(tex='x.x'))]:
    t = d['tex']
    if not t or '.' not in t or t.startswith('d_') or not os.path.exists(f'{TEX}/{t}'): continue
    b = t.split('.')[0]; J[n] = [b, -1]
    if b in vu: continue
    vu.add(b); im = Image.open(f'{TEX}/{t}'); im = im.convert('RGBA' if t.endswith('png') else 'RGB'); s = 1536 if not t.endswith('png') else 2048; im.thumbnail((s, s), 3); f = f'{W}/tx_{b}_c.webp'; im.save(f, quality=84, method=5, exact=True); tot += os.path.getsize(f)
for n in ('sakura',): J[n] = ['feuilles_b', -1]
json.dump(J, open(W+'/matieres.json', 'w'), separators=(',', ':')); print(len(J), 'matières', len(vu), 'textures', round(tot/1e6, 1), 'Mo')
