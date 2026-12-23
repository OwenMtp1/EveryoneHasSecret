"""Objets réalistes (Poly Haven, CC0) : remplace les versions simplifiées de props.py / props2.py."""
from props2 import *
import json
import props as _p, props2 as _p2
_SZ = json.load(open(os.path.join(TEX, 'tailles.json'))); m('brick_white', 'brick_white')
for _d in D.values():
    if _d['tex'] in _SZ: _d['size'] = _SZ[_d['tex']]
DIMS = json.load(open(os.path.join(HERE, '..', 'modeles', 'objets.json'))); DIMS2 = {**json.load(open(os.path.join(HERE, '..', 'modeles', 'objets2.json'))), **json.load(open(os.path.join(HERE, '..', 'modeles', 'objets3.json'))), **json.load(open(os.path.join(HERE, '..', 'modeles', 'objets5.json'))), **json.load(open(os.path.join(HERE, '..', 'modeles', 'objets6.json')))}; DIMS.update({k: v for k, v in DIMS2.items() if k not in DIMS}); INST, _me = [], {}
def maille(slug):
    if not _me:
        for f_ in ('objets', 'objets2', 'objets3', 'objets5', 'objets6'):
            with bpy.data.libraries.load(os.path.join(HERE, '..', 'modeles', f_+'.blend')) as (a, b): b.meshes = [n for n in a.meshes if n in DIMS and n not in _me]; noms = list(b.meshes)
            for n, me in zip(noms, b.meshes): _me[n] = me; me.use_fake_user = False
    return _me[slug]
def O3(b, slug, x=0, y=0, a=0, z=0, k=1., rx=0, ry=0):
    """pose un objet ; k = échelle ou (kx,ky,kz)"""
    assert slug in DIMS, slug; k = k if isinstance(k, tuple) else (k, k, k)
    INST.append((slug, b.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Diagonal((*k, 1))))
def pose_tout(c):
    for s, M in INST: o = bpy.data.objects.new(s, maille(s)); c.objects.link(o); o.matrix_world = M
# ---------- remplacements
def chair(b, c='wood'): O3(b, 'painted_wooden_chair_01' if c == 'wood_l' else 'dining_chair_02' if c == 'wood' else 'SchoolChair_01', a=0)
def sofa(b, w=2.1, c='fab_g'): O3(b, 'sofa_03', k=w/2.4) if c == 'cuir_brown' else O3(b, 'sofa_02', k=w/1.75) if c == 'p_brown' else O3(b, 'Sofa_01', k=w/1.57)
def chesterfield(b, w=2., c='cuir_brown'): O3(b, 'sofa_03', k=w/2.45) if c == 'cuir_brown' else O3(b, 'ArmChair_01', k=1.05) if c == 'cuir_green' else O3(b, 'sofa_02', k=w/1.81)
def tabouret(b, c='cuir_red', h=.76):
    if h < .6: O3(b, 'metal_stool_02', k=h/.46)
    elif c == 'cuir_red': _p2.tabouret(b, c, h)
    else: O3(b, 'metal_stool_01' if c == 'cuir_black' else 'bar_chair_round_01', a=rng.uniform(-30, 30)-90, k=h/(.80 if c == 'cuir_black' else .72))
def fauteuil_barbier(b, c=None): O3(b, 'BarberShopChair_01')
def caisse(b, z): O3(b, 'CashRegister_01', z=z, k=.72)
def ventilo(b, H, r=.65): O3(b, 'ceiling_fan', z=H, a=rng.uniform(0, 72)); ball(b, 0, 0, H-.50, .055, 'lampe_ch')
def suspension(b, H, z, c='p_black', r=.2, k=0):
    if c in ('rouille', 'p_green') or r >= .26: q = r*2.1/.55; O3(b, 'hanging_industrial_lamp', z=z+1.35*q, k=q, a=rng.uniform(0, 90)); ball(b, 0, 0, z+.10, .06, 'lampe_ch'); z+1.35*q < H and b.tube([(0, 0, z+1.3*q), (0, 0, H)], .006, 'p_black', 5)
    elif k == 1: O3(b, 'modern_ceiling_lamp_01', z=z+.72, k=.75); ball(b, 0, 0, z+.12, .06, 'lampe_ch'); b.tube([(0, 0, z+.70), (0, 0, H)], .005, 'p_black', 5)
    else: _p2.suspension(b, H, z, c, r, k)
def lustre(b, H, z=2.35): q = (H-z+.35)/.80; O3(b, 'Chandelier_01', z=H, k=min(q, 1.7)); [ball(b, .30*min(q, 1.7)*C_(TAU*i/6+.5)[0], .30*min(q, 1.7)*C_(TAU*i/6+.5)[1], H-.47*min(q, 1.7), .03, 'lampe_ch', 6) for i in range(6)]
def extincteur(b): O3(b, 'korean_fire_extinguisher_01', 0, -.22, k=.95); b.box(-.1, .1, -.008, 0, 1.45, 1.65, 'p_red')
def camera(b, z=2.8): O3(b, 'security_camera_02', z=z)
def horloge(b, z=2.4, r=.17): O3(b, 'wall_clock', z=z, k=r*2.2/.32)
def flechettes(b, z=1.73): b.box(-.36, .36, -.03, 0, z-.36, z+.36, 'cuir_brown', .01); O3(b, 'dartboard', y=-.03, z=z)
def poubelle(b): O3(b, 'corbeille_v', a=rng.uniform(-20, 20))
def hydrant(b): O3(b, 'hyd_vert_0')
def dumpster(b): O3(b, ('benne_0', 'benne_ouverte', 'benne_1')[rng.randrange(3)])
_p.hydrant, _p.dumpster = hydrant, dumpster
def sacpoubelle(b, s=1.): O3(b, 'trashbag', k=s*1.05, a=rng.uniform(0, 360))
def plant(b, h=1.1):
    if h >= 1.45: lathe(b, [(0, 0), (.19, 0), (.24, .38), (.25, .40), (.225, .40), (.21, .34), (0, .34)], 'p_cream', 28); O3(b, 'pachira_aquatica_01_3', z=.32, k=(h-.32)/1.75, a=rng.uniform(0, 360))
    elif h >= 1.25: O3(b, 'potted_plant_01', k=h/1.35, a=rng.uniform(0, 360))
    else: O3(b, 'potted_plant_02', k=h/.95, a=rng.uniform(0, 360))
def carton(b, w=.5, d=.4, h=.35, ouvert=False): _p2.carton(b, w, d, h, True) if ouvert else O3(b, 'cardboard_box_01', k=(d/.52, w/.39*.75, h/.34) if False else (w/.40, d/.52, h/.34))
def pneus(b, n=4, r=.33): [O3(b, 'old_tyre', rng.gauss(0, .02), rng.gauss(0, .02), rng.uniform(0, 360), .15*(n > 0)-.09+i*.172*r/.3+.0, r/.3, rx=90) for i in range(n)]
def bidon(b, c='p_blue'): O3(b, {'p_blue': 'barrel_03', 'p_red': 'Barrel_01'}.get(c, 'Barrel_02'), a=rng.uniform(0, 360))
def servante(b, c='p_red', w=.75, h=.95):
    if c == 'p_blue': O3(b, 'tool_cart'); O3(b, 'metal_toolbox', -.25, 0, 10, .90); return
    _p2.servante(b, c, w, h); O3(b, 'metal_tool_chest', 0, 0, 0, h+.02, w/.72)
def compresseur(b): O3(b, 'old_military_compressor', a=90)
def valise(b, c='cuir_tan', h=.5): O3(b, 'vintage_suitcase_%d' % (c != 'cuir_tan'), k=h/.55)
def ac(b): O3(b, 'exterior_aircon_unit_%d' % rng.randrange(2), 0, -.17, 0, -.38, .85)
def bottles(b, x0, x1, y, z, gap=.088, d=0):
    x = x0+.05
    while x < x1-.04:
        if rng.random() < .22: O3(b, 'wine_bottles_01_%d' % rng.randrange(4), x, y, rng.uniform(-20, 20), z)
        elif rng.random() > .07: bottle(b, x, y+rng.uniform(-.01, .01), z, rng.uniform(.25, .34))
        x += gap+rng.uniform(0, .012)
def tablo(b, w, h, z, cell, frame='wood', mt='affiches'):
    if cell == 13 and w > .6: O3(b, 'fancy_picture_frame_01', z=z, k=(w*1.15/.60, 1.3, w*.85/.46))
    elif cell == 5 and w > .9: O3(b, 'fancy_picture_frame_02', z=z, k=w/.70)
    else: poster(b, w, h, z, cell, frame, 0, mt)
def desk_set(b, w=1.5, cell=0):
    O3(b, 'metal_office_desk', k=(w/2, .76/.95, .74/.79))
    if cell == 7: O3(b, 'classic_laptop', -.12, .02, 8, .742, .62)
    else: b.push(-.15, .05); monitor(b, .74, cell); b.box(-.22, .22, -.28, -.14, .74, .76, 'plastic_k', .005); b.pop(); b.soft(.2, .26, -.24, -.14, .74, .775, 'plastic_k', .8, 5)
    O3(b, 'binder_notebook_%d' % rng.randrange(2), .52, -.1, rng.uniform(-20, 20), .742); O3(b, 'office_notepads_%d' % rng.choice([0, 1, 4]), -.55, -.16, rng.uniform(-20, 20), .742); O3(b, 'office_notepads_8', .33, .12, 15, .742); O3(b, 'stationery_supplies_1', -.62, .2, 0, .742)
def verse(b, noms, x0, x1, y, z, k=1., pas=.0, prof=1):
    """aligne de vrais produits sur une étagère"""
    x = x0
    while True:
        s = rng.choice(noms); w = DIMS[s][0]*k+.012+pas
        for _ in range(rng.randint(2, 4)):
            if x+w > x1: return
            [O3(b, s, x+w/2, y+j*DIMS[s][1]*k*1.1, rng.uniform(-5, 5), z, k) for j in range(prof)]; x += w

# ---------- véhicules de la gamme (modeles/vehicules.blend)
VEH, _vh = [], {}
def vehicule(nom):
    if not _vh:
        with bpy.data.libraries.load(os.path.join(HERE, '..', 'modeles', 'vehicules.blend')) as (a, b): b.objects = list(a.objects)
        for o in b.objects:
            if o and not o.parent: _vh[o.name] = (o.data, [(q.data, q.matrix_local.copy()) for q in b.objects if q and q.parent is o])
    return _vh[nom]
def pose_vehicule(nom, M, c):
    me, r = vehicule(nom); o = bpy.data.objects.new(nom, me); c.objects.link(o); o.matrix_world = M
    for i, (d, L) in enumerate(r): q = bpy.data.objects.new(f'{nom}_roue{i}', d); c.objects.link(q); q.parent = o; q.matrix_local = L
    return o
def car(b, c='car_red', kind='sedan', *a): VEH.append(({'car_red': 'muscle_dakar69', 'car_black': 'suv_luxe_baron'}.get(c, 'berline_kerion'), b.M.copy()))

_AR = np.load(os.path.join(HERE, '..', 'modeles', 'arbres.npz'))
def tree(b, seed=1, h=7., leaves=0, mt='leaf'):
    """arbre : tronc relevé sur un modèle photo, feuillage en touffes de vraies feuilles (deux plans croisés par touffe)"""
    r = random.Random(seed); k = 'b' if seed % 7 == 5 else 'ac'[seed % 2]; h = h*(1.12 if k != 'c' else 1.0); V, F, C_ = _AR['V'+k]*h, _AR['F'+k], _AR['C'+k]*h; a = r.uniform(0, 6.28); c, s = math.cos(a), math.sin(a); sx = r.uniform(.92, 1.1); ro = lambda P: np.stack([(P[:, 0]*c-P[:, 1]*s)*sx, P[:, 0]*s+P[:, 1]*c, P[:, 2]], 1); V, C_ = ro(V), ro(C_); m_ = {'leaf': 'feuilles_a', 'leaf2': 'feuilles_b', 'leaf3': 'feuilles_r'}.get(mt, mt); n0 = len(b.v)
    for f in F:
        p = [V[i] for i in f]; ax = (p[0]+p[1]+p[2])/3; b.face([tuple(q) for q in p], 'bark', [((math.atan2(q[1]-0, q[0])*.32), q[2]) for q in p], True)
    q_ = h*{'a': .155, 'b': .15, 'c': .125}[k]
    for p in C_:
        t0 = r.uniform(0, 3.14)
        for j in range(2):
            t = t0+j*1.57+r.uniform(-.2, .2); u = np.array([math.cos(t), math.sin(t), r.uniform(-.25, .25)]); w = np.array([-math.sin(t)*r.uniform(-.5, .5), math.cos(t)*r.uniform(-.5, .5), 1.]); u, w = u/np.linalg.norm(u)*q_*r.uniform(.85, 1.2), w/np.linalg.norm(w)*q_*r.uniform(.85, 1.2); ce = p+np.array([r.gauss(0, .1)*q_ for _ in 'xyz']); cx, cy = r.choice(((0, 0), (.5, 0), (0, .5), (.5, .5))); b.face([tuple(ce-u-w), tuple(ce+u-w), tuple(ce+u+w), tuple(ce-u+w)], m_, [(cx, cy), (cx+.5, cy), (cx+.5, cy+.5), (cx, cy+.5)], True)
# arbres de jeu (evolveduk, aliyeredon : CC BY 4.0, scripts/arbres.py) : tronc et feuillage texturés d'après photo
_AJ = np.load(os.path.join(HERE, '..', 'modeles', 'arbres_jeu.npz')); ESP = dict(leaf=('hetre', 'platane', 'erable', 'hetre'), leaf2=('platane', 'erable', 'hetre'), leaf3=('erable',), leaf4=('hetre',), sakura=('hetre',))
for _n in {k[1:] for k in _AJ.files}:
    for _q in _AJ['N'+_n]: m(str(_q), str(_q)+('.png' if str(_q).startswith('feuilles') else ''), 'ffffff', 1., rough=.85, alpha=str(_q).startswith('feuilles') or None)
_TE = dict(erable='c9d3a4', hetre='cdd3ae', platane='f4f6dc', robinier='f4f6dc')
for _n, _t in _TE.items():
    for _q in _AJ['N'+_n]: str(_q).startswith('feuilles') and D[str(_q)].update(tint=_t)
D['feuilles_automne'] = dict(D['feuilles_erable_1'], tint='c98a4a'); D['feuilles_sakura'] = dict(D['feuilles_hetre_1'], tint='ffc4d4')
def arbre_jeu(b, esp, h=None, seed=1, feuille=None):
    r = random.Random(seed); V = _AJ['V'+esp].astype(float).copy(); F, U, M_, N = _AJ['F'+esp], _AJ['U'+esp], _AJ['M'+esp], [str(x) for x in _AJ['N'+esp]]; H0 = V[:, 2].max(); h = h or H0; pal = esp in ('palmier', 'dattier', 'cocotier'); t = V[:, 2]/H0
    if not pal: k = np.interp(t, [0, .22, 1], [0, .30, 1]); V[:, 2] = k*H0  # tronc dégagé au-dessus des passants
    if esp == 'erable': # feuilles isolées : agrandies autour de leur centre
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; lf = np.array([N[i].startswith('feuilles') for i in M_]); G = F[lf]; nc, lab = connected_components(coo_matrix((np.ones(len(G)*2), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), (len(V), len(V))), False); iv = np.unique(G); cn = np.bincount(lab[iv], minlength=nc).clip(1); ce = np.stack([np.bincount(lab[iv], V[iv, j], nc)/cn for j in range(3)], 1)[lab[iv]]; V[iv] = ce+(V[iv]-ce)*2.1
    V *= h/H0; a = r.uniform(0, TAU); c, s = math.cos(a), math.sin(a); V = np.stack([V[:, 0]*c-V[:, 1]*s, V[:, 0]*s+V[:, 1]*c, V[:, 2]-.05], 1)
    if esp == 'hetre': # couronne plus fournie : feuillage doublé, tourné autour du tronc
        lf = np.array([N[i].startswith('feuilles') for i in M_]); q = .9+r.uniform(-.2, .2); cc, ss_ = math.cos(q), math.sin(q); V2 = np.stack([(V[:, 0]*cc-V[:, 1]*ss_)*.95, (V[:, 0]*ss_+V[:, 1]*cc)*.95, V[:, 2]*.985+.05], 1); F, U, M_ = np.r_[F, F[lf]+len(V)], np.r_[U, U[lf]], np.r_[M_, M_[lf]]; V = np.r_[V, V2]
    for f, uv, mi in zip(F, U, M_): n = N[mi]; b.face([tuple(V[i]) for i in f], feuille if feuille and n.startswith('feuilles') else n, [(float(q[0]), float(q[1])) for q in uv], True)
def tree(b, seed=1, h=7., leaves=0, mt='leaf'):
    e = ESP.get(mt, ESP['leaf']); arbre_jeu(b, e[seed % len(e)], h*1.32, seed, {'leaf3': 'feuilles_automne', 'leaf4': 'feuilles_sakura', 'sakura': 'feuilles_sakura'}.get(mt))
_p.tree = tree

def buisson(b, x, y, z, r, h, mt='feuilles_b', n=0):
    """arbuste : touffes de vraies feuilles en volume, dense au centre"""
    q = random.Random(int(x*77+y*31+r*9)); n = n or int(26+60*r)
    for i in range(n):
        t, p = q.uniform(0, 6.28), math.acos(q.uniform(-.55, 1)); d = q.uniform(.45, .92); c = np.array([x+r*d*math.sin(p)*math.cos(t), y+r*d*math.sin(p)*math.sin(t), z+h*.5+h*.5*d*math.cos(p)]); u = np.array([-math.sin(t), math.cos(t), q.uniform(-.5, .5)]); w = np.array([math.cos(t)*math.cos(p)*.6, math.sin(t)*math.cos(p)*.6, .85]); s = min(r, h/2)*q.uniform(.42, .62); u, w = u/np.linalg.norm(u)*s, w/np.linalg.norm(w)*s; cx, cy = q.choice(((0, 0), (.5, 0), (0, .5), (.5, .5))); b.face([tuple(c-u-w), tuple(c+u-w), tuple(c+u+w), tuple(c-u+w)], mt, [(cx, cy), (cx+.5, cy), (cx+.5, cy+.5), (cx, cy+.5)], True)
_soft = MB.soft
def _soft2(s, x0, x1, y0, y1, z0, z1, mt, e=.35, n=12):
    if mt in ('leaf', 'leaf2', 'leaf3'): buisson(s, (x0+x1)/2, (y0+y1)/2, z0-(z1-z0)*.12, (x1-x0+y1-y0)/4*1.12, (z1-z0)*1.25, 'feuilles_a' if mt == 'leaf' else 'feuilles_b')
    else: _soft(s, x0, x1, y0, y1, z0, z1, mt, e, n)
MB.soft = _soft2
exec(compile(open(os.path.join(HERE, 'objets6.py')).read(), 'objets6.py', 'exec'))
