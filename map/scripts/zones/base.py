"""Boîte à outils des zones hors centre-ville. Chaque zone s'enregistre dans export/<nom>.blend puis part dans le navigateur."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city.py')).read().split('# ================= RUES')[0], 'city.py', 'exec'))
import deco
C.update({n: coll(n) for n in ('12_logements',)}); U, V, T = '06_mobilier_urbain', '07_vehicules', '08_vegetation'; GARAGES, BLIPS, ROUTES, CIBL = [], [], [], {}
for _n in ('vieux_pave', 'pave_rond', 'tuiles_p', 'marbre_b', 'pierre_t', 'moellon', 'medieval', 'enduit_v', 'enduit_b', 'planches', 'tole_o', 'beton_b', 'roche_m', 'roche_a', 'neige', 'sable_p', 'sol_foret', 'herbe_l', 'briques_v', 'pave_b'): m(_n, _n, 'ffffff', 2.)
_s = json.load(open(os.path.join(TEX, 'tailles.json')))
for _d in D.values():
    if _d['tex'] in _s: _d['size'] = _s[_d['tex']]
REG, ASC, LUM = {}, [], []
def mk(name, fn, c, *a, **k): n0 = len(INST); b = MB(name, C[c]); fn(b, *a, **k); o = b.build(); C[c].objects.unlink(o); REG[o.data.name] = INST[n0:]; del INST[n0:]; return o
def put(o, c, x, y, a=0, k=1., z=Z): p = bpy.data.objects.new(o.name, getattr(o, 'data', o)); C[c].objects.link(p); p.location = (x, y, z); p.rotation_euler[2] = math.radians(a); p.scale = (k,)*3 if not isinstance(k, tuple) else k; return p
def garer(n, x, y, a, z=0., pnj=None): GARAGES.append(dict(n=n, p=[round(x, 2), round(y, 2), z], a=round(math.radians(a), 4), **({'pnj': pnj} if pnj else {})))
def blip(t, nom, x, y, z=0.): BLIPS.append(dict(t=t, nom=nom, p=[round(x, 2), round(y, 2), round(z, 2)]))
def pied(*l): ROUTES.append(dict(t='pied', l=[list(p) for p in l]))
def auto(l, n=2, v=9): ROUTES.append(dict(t='auto', n=n, v=v, l=[[round(q, 2) for q in p] for p in l]))
def fini(nom, quartier=None, carte=None, sauve=True):
    bpy.context.view_layer.update(); [INST.append((s_, o.matrix_world @ M_)) for o in list(bpy.data.objects) if o.type == 'MESH' and o.users_collection and o.data.name in REG and o.users_collection[0].name[:2] != '12' for s_, M_ in REG[o.data.name]]
    pose_tout(C['11_objets']); S = bpy.context.scene; S['garages'] = json.dumps(GARAGES); q = dict(blips=BLIPS, routes=ROUTES); ASC and q.update(ascenseurs=ASC); LUM and q.update(lumieres=LUM)
    PIE = {n: [(s_, [round(v, 3) for v in (*M_.to_translation(), *(lambda e: (e.x, e.y, e.z, e.w))(M_.to_quaternion()), *M_.to_scale())]) for s_, M_ in REG[n]] for n in {o.data.name for o in C['12_logements'].objects} if REG.get(n)}; S['pieces'] = json.dumps(PIE)
    if quartier: q['quartier'] = quartier
    S['plus'] = json.dumps(q); [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if m.users == 0]; bpy.data.orphans_purge(do_recursive=True); f = os.path.abspath(os.path.join(HERE, '..', 'export', nom+'.blend')); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print(nom, len(bpy.data.objects), 'objets', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.users_collection[0].name[:2] < '06'), 'faces')
# matières de plus
for n, c in dict(peche='d8a98c', menthe='9fc4ae', ciel='9ab7cc', jaune='dcc07a', rose='cf9a9a', creme='ddd4be', brique='9c5a45', ardoise='4d5560').items(): m('en_'+n, 'plaster', c, 3.)
m('herbe', 'grass', 'ffffff', 2.2); m('sable', 'sable_p', 'ffffff', _s['sable_p']); m('roche', 'roche_m', 'ffffff', _s['roche_m']); m('pave', 'vieux_pave', 'ffffff', _s['vieux_pave']); m('terre', 'dirt', 'b59a7c', 2.6); m('tuile', 'tuiles_p', 'ffffff', _s['tuiles_p']); m('tuile_n', 'tole', '3c4148', 1.4); m('bardage', 'paint_white', 'ffffff', 2.2); m('bardage_b', 'paint_white', '9db8c8', 2.2); m('bardage_v', 'paint_white', '9fb394', 2.2); m('bois_c', 'deck', 'b98a58', 2.0); m('dalle_b', 'dalle_b', 'ffffff', 6.); m('eau', tint='1d5566', rough=.08); m('eau_p', tint='1f6b80', rough=.04); m('rouge_v', tint='b8242a', rough=.5); m('blanc_v', tint='eeeeea', rough=.5); m('bleu_v', tint='2456a4', rough=.5); m('jaune_v', tint='e0b02a', rough=.5); m('vert_v', tint='2f7d4a', rough=.5); m('orange_v', tint='d9682a', rough=.5); m('piste', 'asphalt', '8b8b8b', 4.); m('gazon_s', 'grass', 'd6f0b0', 2.); m('neon_o2', tint='ff9a3c', emit=3.); m('neon_v2', tint='5cff8a', emit=3.)
from PIL import Image as _I, ImageDraw as _ID
if not os.path.exists(os.path.join(TEX, 'grille.png')):
    im = _I.new('RGBA', (256, 256), (150, 154, 156, 0)); d = _ID.Draw(im)
    for i in range(-8, 9): d.line([(i*32, 0), (i*32+256, 256)], (150, 154, 156, 255), 4); d.line([(i*32+256, 0), (i*32, 256)], (128, 132, 134, 255), 4)
    im.save(os.path.join(TEX, 'grille.png'))
m('grille', tint='969a9c', rough=.5); D['grille'].update(size=.45)
_mat = lib_mat = globals()['mat']
def _mat3(n): return hmat('grille', 'grille.png', None, .5, alpha=True) if n == 'grille' else _mat(n)
import lib as _lib; _lib.mat = _mat3
def boite(b, x0, x1, y0, y1, z0, z1, mt, r=0., **k): b.box(x0, x1, y0, y1, z0, z1, mt, r, **k)
def cloture(b, pts, h=1.1, mt='p_white', pas=2.2, grillage=False):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1-x0, y1-y0); a = math.degrees(math.atan2(y1-y0, x1-x0)); n = max(1, round(L/pas)); b.push(x0, y0, 0, a); [b.box(i*L/n-.04, i*L/n+.04, -.04, .04, 0, h, mt) for i in range(n+1) if not grillage or i in (0, n)]
        if grillage: q = max(1, round(L/1.91)); [(O3(b, 'modular_chainlink_fence_12', (i+.5)*L/q, 0, 0, .04, (L/q/1.91, 1, h/2.40)), O3(b, 'modular_chainlink_fence_9', i*L/q, 0, 0, 0, (1, 1, h/2.40))) for i in range(q)]; b.face([(0, 0, .05), (L, 0, .05), (L, 0, h), (0, 0, h)], 'grille_loin') if 0 else None
        else: [b.box(0, L, -.025, .025, z, z+.09, mt) for z in (.25, h-.2)]; [b.box(u-.045, u+.045, -.045, -.025, .08, h+.04, mt) for u in np.arange(.12, L, .16)] if mt != 'wood' else [b.box(0, L, -.03, .03, z, z+.13, mt) for z in np.arange(.1, h-.1, .17)]
        b.pop()
sys.path.insert(0, os.path.join(HERE, 'humain'))
from corps import hmat
