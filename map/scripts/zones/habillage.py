"""Habillage de toute la ville : mobilier de trottoir, bas de murs, coulures, graffitis, égouts, fissures, poteaux et câbles, végétation basse, scènes de vie.
Lit les collisions et les sols déjà exportés (/tmp/web/raw) pour poser chaque objet au bon endroit, sans bloquer les portes. python3 zones/habillage.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
from base import *
import re
import plan as PL
from mathutils.bvhtree import BVHTree
RAW = '/tmp/web/raw'; R = random.Random(21); ZN = [z['id'] for z in json.load(open(os.path.join(HERE, '..', 'web', 'data', 'carte.json')))['zones'] if z['id'] != 'deco']
def lire(f, mats=False):
    av = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update(); V, F, M_ = [], [], []
    for o in [o for o in bpy.data.objects if o not in av]:
        if o.type == 'MESH': n = len(V); W = o.matrix_world; V += [W @ v.co for v in o.data.vertices]; nm = [m.name.split('.')[0] if m else '' for m in o.data.materials]; [(F.append([n+i for i in p.vertices]), M_.append(nm[p.material_index] if nm else '')) for p in o.data.polygons]
        bpy.data.objects.remove(o)
    return BVHTree.FromPolygons(V, F), M_
COL = [lire(f'{RAW}/{z}_col.glb')[0] for z in ZN]; EXT = [lire(f'{RAW}/{z}_ext.glb') for z in ZN]; bas = Vector((0, 0, -1)); [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if not m.users]; print('géométrie lue', flush=True)
def ray(p, d, L):
    b = None
    for T_ in COL:
        h = T_.ray_cast(p, d, L)
        if h[0] and (b is None or h[3] < b[3]): b = h
    return b
def sol(x, y, z0=140.):
    """altitude et matière du sol si rien n'est posé dessus, sinon None"""
    p = Vector((x, y, z0)); e = None
    for T_, M_ in EXT:
        h = T_.ray_cast(p, bas, 200)
        if h[0] and (e is None or h[0].z > e[0]+.004): e = (h[0].z, M_[h[2]])
    if e is None: return None
    c = ray(p, bas, 200)
    if c and c[0].z > e[0]+.12: return None
    return e
PAV = re.compile('dalle|sidewalk|pave|marbre|concrete|beton|gravel|tile|pierre|terrazzo|deck|curb|damier'); ROU = re.compile('asphalt|paint'); HER = re.compile('terrain|herbe|grass|sol_foret'); TER = re.compile('dirt|terre|ble|sable')
def classe(m_): return 'p' if PAV.search(m_) else 'r' if ROU.search(m_) else 'h' if HER.search(m_) else 't' if TER.search(m_) else '-'
OCC = {}
def libre(x, y, r):
    k = (int(x//4), int(y//4))
    return all(math.hypot(x-a, y-b) > r+c for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, c in OCC.get((k[0]+i, k[1]+j), ()))
def prend(x, y, r): OCC.setdefault((int(x//4), int(y//4)), []).append((x, y, r))
NB = {}
def pose(s, x, y, a=0, z=None, k=1., inc=None):
    if s not in DIMS: raise KeyError(s)
    if z is None:
        g = sol(x, y)
        if g is None: return False
        z = g[0]
    o = bpy.data.objects.new(s, maille(s)); C[U].objects.link(o); q = k if isinstance(k, tuple) else (k, k, k); M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z')
    if inc: M_ = M_ @ Matrix.Rotation(math.radians(inc[0]), 4, 'X') @ Matrix.Rotation(math.radians(inc[1]), 4, 'Y')
    o.matrix_world = M_ @ Matrix.Diagonal((*q, 1)); NB[s.rsplit('_', 1)[0]] = NB.get(s.rsplit('_', 1)[0], 0)+1; return True
def degage(x, y, z, r): return all(not ray(Vector((x, y, z+.45)), Vector((math.cos(t), math.sin(t), 0)), r) for t in np.linspace(0, TAU, 9)[:-1])
def objet(s, x, y, a, r=.4, cl='p', k=1.):
    g = sol(x, y)
    if not g or classe(g[1]) not in cl or not libre(x, y, r) or not degage(x, y, g[0], r*.9): return False
    prend(x, y, r); return pose(s, x, y, a, g[0], k)
# ---------- caractère des lieux
ZONES = [('q9', -472, -460, -258, -202), ('q11', 24, -462, 474, -228), ('q7', 252, 25, 474, 214), ('q6', 24, 25, 238, 214), ('q8', -198, 26, -22, 262), ('q2', -470, 12, -205, 196), ('q3', 246, -216, 474, -14), ('q10', 24, -240, 236, -26), ('q12', -474, 214, -204, 392), ('q4', 80, 222, 474, 345), ('q1', -78, -64, 78, 64), ('port', 222, -640, 580, -474), ('plage', -500, -600, 220, -474)]
GENRE = dict(q9='indus', q11='mili', q7='tokyo', q6='riche', q8='vieux', q2='pauvre', q3='pauvre', q10='riche', q12='champ', q4='villa', q1='centre', port='indus', plage='plage')
def genre(x, y): return next((GENRE[n] for n, a, b, c, d in ZONES if a <= x <= c and b <= y <= d), 'normal')
ch = lambda L: L[R.randrange(len(L))]
SAC = lambda x, y, n=3: [pose('trashbag', x+R.gauss(0, .45), y+R.gauss(0, .3), R.uniform(0, 360), None, R.uniform(.75, 1.1)) for _ in range(n)]
# ---------- 1. trottoirs et chaussées, le long de chaque rue
def cote(A, d):
    v = np.gradient(A, axis=0); v /= np.linalg.norm(v, axis=1)[:, None]; return A+np.stack([-v[:, 1], v[:, 0]], 1)*d, np.degrees(np.arctan2(v[:, 1], v[:, 0]))
MUR = []
def carrefour(k, x, y): return any(o != k and abs(PL.dist(o, x, y)[0][0]) < PL.TYPES[PL.ROUTES[o][0]][0]+4 for o in PL.AXES if o not in ('route_montagne',))
RUES = dict(PL.AXES); RUES['centre_eo'] = PL.lisse([(-82, 0), (82, 0)]); RUES['centre_ns'] = PL.lisse([(0, -67), (0, 67)]); TY = {k: PL.TYPES[PL.ROUTES[k][0]] if k in PL.ROUTES else (4.4, 3.2, 'asphalt') for k in RUES}
for k, A in RUES.items():
    w, s, mt = TY[k]; A = np.array(A); L_ = len(A)
    for i in range(1, L_-1):
        x, y = A[i]; g = genre(x, y); t = math.degrees(math.atan2(*(A[i+1]-A[i-1])[::-1])); sal = dict(pauvre=1.7, indus=1.7, tokyo=1.3, centre=1.2, riche=.6, villa=.6).get(g, 1.)
        n = np.array([-math.sin(math.radians(t)), math.cos(math.radians(t))])
        def su(d, u=0): return x+n[0]*d+math.cos(math.radians(t))*u, y+n[1]*d+math.sin(math.radians(t))*u
        dec = lambda s_, d, a=None, k_=1., u=0: (lambda p, q: q and classe(q[1]) in 'rp' and pose(s_, *p, t+R.uniform(-4, 4) if a is None else a, q[0]+.004*R.random(), k_))(su(d, u), sol(*su(d, u)))
        if mt == 'asphalt' or mt == 'pave':
            if i % 9 == 4: dec('dk_egout_%d' % (2+R.randrange(2)), ch((-1, 1))*w*.45, R.uniform(0, 360))
            if R.random() < .16*sal and mt == 'asphalt': dec('dk_rustine_0', R.uniform(-.7, .7)*w, None, R.uniform(.6, 1.5))
            if R.random() < .20*sal and mt == 'asphalt': dec('dk_fissure_%d' % R.randrange(3), R.uniform(-.8, .8)*w, t+ch((0, 90, 180)), R.uniform(.7, 1.3))
            if R.random() < .05*sal and mt == 'asphalt': dec('dk_trou_%d' % R.randrange(3), R.uniform(-.8, .8)*w, R.uniform(0, 360), R.uniform(.5, 1.))
            if R.random() < .10*sal: dec('dk_huile_0', ch((-1, 1))*w*R.uniform(.35, .8), R.uniform(0, 360), R.uniform(.5, 1.3))
            if R.random() < .06: dec('dk_pneus_0', ch((-1, 1))*w*.45, None, R.uniform(.8, 1.4))
            if R.random() < .05*sal: dec('dk_flaque_%d' % R.randrange(2), ch((-1, 1))*w*.86, t, (R.uniform(.7, 1.5), R.uniform(.5, .8), 1))
        if s < 1: continue
        for sd in (1, -1):
            if R.random() < .03: dec('dk_feuilles_%d' % R.randrange(2), sd*(w-.5), R.uniform(0, 360), R.uniform(.35, .6))
            if R.random() < .16: dec('dk_taches_0', sd*(w+s*.5), R.uniform(0, 360), R.uniform(.7, 1.1))
            if R.random() < .10*sal: dec('dk_fissure_1', sd*(w+s*.55), t+R.uniform(0, 180), R.uniform(.5, .8))
            if R.random() < .03: dec('dk_feuilles_1', sd*(w+s*R.uniform(.3, .8)), R.uniform(0, 360), R.uniform(.5, .9))
            if carrefour(k, x, y): continue
            a = t+(0 if sd < 0 else 180); d = sd*(w+.55); u = R.uniform(-1.4, 1.4); p = su(d, u); q = R.random(); T_ = dict(centre=1., riche=.8, tokyo=.7, pauvre=.8, vieux=.6, indus=.7, villa=.45).get(g, .6)
            if i % 14 == (3 if sd > 0 else 10): objet(('hyd_jaune', 'hyd_vert_0')[k in ('centre_eo', 'centre_ns')], *p, a, .5)
            elif q < .055*T_: objet('utility_box_0%d' % ch((1, 2)), *p, a+180, .7)
            elif q < .10*T_: objet('corbeille_v', *p, a+R.uniform(-40, 40), .5)
            elif q < .135*T_ and g != 'villa': [objet('rue_%d' % ch((8, 10)), *su(d, u+j*1.05), a+R.uniform(-14, 14), .5) for j in range(ch((1, 2, 3)))]; g != 'riche' and objet('rue_%d' % ch((0, 1, 6, 7)), *su(d+sd*.2, u-1.0), R.uniform(0, 360), .4)
            elif q < .165*T_ and g in ('centre', 'normal', 'tokyo', 'riche', 'pauvre'): [objet('journaux_%d' % ch((0, 1)), *su(d+sd*.05, u+j*.62), a, .4) for j in range(ch((1, 2, 3)))]
            elif q < .17*T_ and g in ('riche', 'centre', 'vieux', 'normal'): [objet('planter_box_0%d' % ch((1, 2)), *su(d+sd*.1, u+j*1.5), t, .6, k=1.15) for j in range(ch((1, 2, 3)))]
            elif q < .19*T_: [objet('concrete_road_barrier' if g != 'riche' else 'planter_box_03', *su(d, u+j*1.62), t, .6) for j in range(3)]
            elif q < .205*T_ and g != 'villa': objet('korean_public_payphone_01', *p, a, .4) if 0 else None
            # façade en face : point et normale exacts
            z = 1.0; o_ = su(sd*(w+s*.5), R.uniform(-1.8, 1.8)); h = ray(Vector((*o_, z)), Vector((n[0]*sd, n[1]*sd, 0)), 16)
            if h and abs(h[1].z) < .15: MUR.append((h[0], h[1], g))
print('rues', sum(NB.values()), len(MUR), 'murs', flush=True)
# ---------- murs des cours, ruelles, places
N_ = 0
for nz, x0, y0, x1, y1 in ZONES:
    if nz in ('plage', 'q12'): continue
    for _ in range(int((x1-x0)*(y1-y0)/22)):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); c = ray(Vector((x, y, 90)), bas, 100)
        if not c or c[0].z > 1.6: continue
        t = R.uniform(0, TAU); h = ray(Vector((x, y, c[0].z+1.)), Vector((math.cos(t), math.sin(t), 0)), 6)
        if h and abs(h[1].z) < .15: MUR.append((h[0], h[1], GENRE[nz])); N_ += 1
print(N_, 'murs de cour', flush=True)
def plat(P, N, u0, u1, z0, z1, tol=.035):
    """mur plein et plan sur le rectangle demandé (ni porte, ni fenêtre)"""
    t = Vector((-N.y, N.x, 0)); m_ = max(2, int((u1-u0)/.55)+1); l_ = max(2, int((z1-z0)/.6)+1)
    for u in np.linspace(u0, u1, m_):
        for z in np.linspace(z0, z1, l_):
            h = ray(P+t*float(u)+Vector((0, 0, float(z)-P.z))+N*.9, -N, 1.4)
            if not h or abs(h[3]-.9) > tol: return False
    return True
R.shuffle(MUR)
for P, N, g in MUR:
    N = Vector((N.x, N.y, 0)).normalized(); c = P+N*1.2
    if (sol_ := sol(c.x, c.y)) is None: N = -N; c = P+N*1.2; sol_ = sol(c.x, c.y)
    if sol_ is None or sol_[0] > 3: continue
    z = sol_[0]; a = math.degrees(math.atan2(N.x, -N.y)); t = Vector((-N.y, N.x, 0)); at = lambda d, u=0: (P.x+N.x*d+t.x*u, P.y+N.y*d+t.y*u); q = R.random(); cl = classe(sol_[1])
    # traces sur le mur
    if q < .34 and plat(P, N, -1.4, 1.4, z+.15, z+.75): kx = R.uniform(.55, .7); pose('dk_moisi_%d' % R.randrange(4), *at(.004), a, z, (kx, 1, R.uniform(.7, 1.2)))
    zz = z+R.uniform(2.5, 5.5); w_ = R.uniform(.35, .75)
    if R.random() < dict(pauvre=.5, indus=.55, vieux=.4, tokyo=.4, centre=.35).get(g, .18) and plat(P, N, -2*w_, 2*w_, zz+.1, zz+1.1*w_*2): pose('dk_coulure_%d' % R.randrange(6), *at(.005), a, zz, (w_, 1, w_*R.uniform(.8, 1.3)))
    if R.random() < dict(pauvre=.42, indus=.38, tokyo=.30, centre=.10, normal=.12).get(g, 0): zt = z+R.uniform(.5, 1.2); kt = R.uniform(.7, 1.25); plat(P, N, -.85*kt, .85*kt, zt+.1, zt+1.5*kt) and libre(P.x+N.x*.05, P.y+N.y*.05, .9) and pose('dk_tag_%d' % R.randrange(16), *at(.006), a, zt, kt)
    if cl not in 'ptr' or g == 'champ': continue
    # équipement accroché
    q = R.random(); zz = z+2.75
    if q < .10 and g != 'riche' and plat(P, N, -.5, .5, zz-.1, zz+.9): pose('exterior_aircon_unit_%d' % R.randrange(2), *at(.20), a, zz, .95)
    elif q < .16 and plat(P, N, -.3, .3, z+1.0, z+1.8): pose('power_box_01', *at(0), a, z+1.4, 1.)
    elif q < .22 and plat(P, N, -.25, .25, zz-.2, zz+.4): pose(ch(('security_light', 'industrial_wall_lamp', 'security_camera_02')), *at(0), a, zz+.1, 1.)
    elif q < .245 and g in ('villa', 'vieux', 'pauvre') and plat(P, N, -.35, .35, z+.6, z+1.6): pose('garden_hose_wall_mounted_01', *at(0), a, z+1.1, 1.)
    # au pied du mur
    if not plat(P, N, -.75, .75, z+.3, z+1.4, .08) or not libre(*at(.6), 1.1) or not degage(*at(.62), z, .5): continue
    q = R.random(); D_ = dict(pauvre=.62, indus=.70, tokyo=.52, centre=.42, vieux=.45, riche=.28, villa=.35, mili=.4).get(g, .35)
    if q > D_: continue
    prend(*at(.6), .9); q /= D_; J = lambda s_, d, u=0, da=0, k_=1., dz=0: pose(s_, *at(d, u), a+da+R.uniform(-8, 8), z+dz, k_)
    if g in ('pauvre', 'indus', 'tokyo', 'centre', 'mili', 'normal'):
        if q < .13 and g != 'centre' and plat(P, N, -1.15, 1.15, z+.3, z+1.4, .08) and degage(*at(1.0), z, .9): J(ch(('benne_0', 'benne_1', 'benne_ouverte')), .92); J('rue_%d' % ch((0, 1)), .5, 1.6)
        elif q < .24: J('metal_trash_can_%d' % R.randrange(2), .38); SAC(*at(.45, .8), 2); R.random() < .6 and J('cardboard_box_01', .32, -.75, 20, .9)
        elif q < .36: SAC(*at(.45), 3); J('plastic_crate_0%d' % ch((1, 2, 3)), .3, -.8)
        elif q < .47: [J(ch(('Barrel_01', 'Barrel_02', 'barrel_03')), .36, u_, R.uniform(0, 360)) for u_ in (-.62, 0, .6)]
        elif q < .56: J('wooden_crate_01', .4, -.4, 5); J('wooden_crate_02', .4, .45, 12); R.random() < .5 and J('wooden_crate_02', .4, -.35, 30, .9, DIMS['wooden_crate_01'][2])
        elif q < .64: [J('old_tyre', .35, u_, 0, 1., 0) if 0 else pose('old_tyre', *at(.38, u_), R.uniform(0, 360), z+.09+j_*.17, 1., (90, 0)) for u_ in (-.35, .4) for j_ in range(ch((1, 2, 3)))]
        elif q < .70: J('utility_box_0%d' % ch((1, 2)), .26)
        elif q < .75: J('propane_tank', .3, -.2); J('small_lpg_tank', .3, .3)
        elif q < .80: J('sofa_03', .55, 0, 0, .9); J('trashbag', .5, 1.25)
        elif q < .84: J('wooden_ladder', .4, 0, 0)
        elif q < .88: J('hand_truck', .3, -.3); J('cardboard_box_01', .4, .4, 10); J('cardboard_box_01', .42, .42, 25, .85, .34)
        elif q < .92: J('metal_jerrycan', .25, -.2); J('metal_jerrycan_green', .25, .1); J('plastic_jerrycan', .25, .4)
        elif q < .95: J('plastic_monobloc_chair_01', .4, -.4, 15); J('plastic_monobloc_chair_01', .4, .4, -20)
        else: J('industrial_storage_cart' if g != 'tokyo' else 'CoffeeCart_01', .5)
    else:
        if q < .30: [J('planter_box_0%d' % ch((1, 2)), .3, u_, 0) for u_ in ((-.7, .7) if q < .15 else (0,))]
        elif q < .50: J(ch(('potted_plant_01', 'potted_plant_02', 'pachira_aquatica_01_3')), .35, 0, R.uniform(0, 360)); R.random() < .5 and J('planter_pot_clay', .25, .5)
        elif q < .62: J('painted_wooden_bench', .32)
        elif q < .70: J('watering_can_metal_01', .3, -.3, 40); J('planter_pot_clay', .25, .2); J('compost_bag_02', .3, .55)
        elif q < .78: J('wine_barrel_01', .42)
        elif q < .85: J('standing_chalkboard_01', .7, 0, 0, .8)
        elif q < .92: J('wicker_basket_02', .3)
        else: J('corbeille_v', .38)
print('murs habillés', sum(NB.values()), flush=True)
# ---------- 2. scènes de vie sur les espaces libres
def scene(x, y, L, r, cl, a0=None):
    g = sol(x, y)
    if not g or g[0] > 40 or classe(g[1]) not in cl or not libre(x, y, r) or not degage(x, y, g[0], r): return False
    if any((lambda e: e is None or abs(e[0]-g[0]) > .35 or classe(e[1]) not in cl)(sol(x+r*.8*math.cos(t), y+r*.8*math.sin(t))) for t in np.linspace(0, TAU, 7)[:-1]): return False
    prend(x, y, r); a0 = R.uniform(0, 360) if a0 is None else a0; c, s = math.cos(math.radians(a0)), math.sin(math.radians(a0))
    for n, dx, dy, a, *k in L:
        n = ch(n) if isinstance(n, tuple) else n; X, Y = x+dx*c-dy*s, y+dx*s+dy*c; dz = k[1] if len(k) > 1 else 0; q = sol(X, Y); q and pose(n, X, Y, a0+a+R.uniform(-6, 6), q[0]+dz, k[0] if k else 1., (90, 0) if n in ('old_tyre',) else None)
    return True
CAISSES = ('wooden_crate_01', 'wooden_crate_02')
SC = dict(
    squat=([('sofa_03', 0, 1.3, 0, .9), ('barrel_stove', 0, -.3, 0), ('plastic_monobloc_chair_01', 1.4, .2, 100), ('plastic_monobloc_chair_01', -1.4, -.1, -110), ('plastic_crate_01', .9, .9, 10), ('old_tyre', -1.6, 1.4, 0, 1., .09), ('trashbag', 1.8, 1.5, 0), ('wine_bottles_01_1', .8, .8, 0, 1., .3), ('boombox', -1.0, 1.0, 20), ('can_rusted', .3, .4, 0), ('dk_taches_0', 0, 0, 0)], 2.4, 'pht'),
    epave=([('covered_car', 0, 0, 0), ('old_tyre', 1.5, 1.2, 0, 1., .09), ('old_tyre', 1.6, 1.3, 40, 1., .26), ('rusted_wheel_rim_01', -1.5, .4, 0), ('small_oil_can_01', -1.4, -.6, 0), ('dk_huile_0', .3, -1.9, 0)], 2.9, 'pht'),
    pique=([('wooden_picnic_table', 0, 0, 0, .9), ('wicker_basket_01', .4, .2, 0, 1., .68), ('wine_bottles_01_2', -.2, .1, 0, 1., .68), ('food_apple_01', 0, -.3, 0, 1., .68), ('carrot_cake', -.5, -.2, 0, .9, .68), ('football_0', 1.9, 1.2, 0)], 2.3, 'hp'),
    depot=([(CAISSES, 0, 0, 0), (CAISSES, 1.0, .1, 10), (CAISSES, .45, .05, 30, .9, .5), ('Barrel_01', -1.0, .2, 0), ('Barrel_02', -1.0, -.45, 0), ('barrel_03', -1.65, 0, 0), ('hand_truck', .6, -1.1, 200), ('plastic_crate_02', 1.6, -.7, 15), ('dk_huile_0', -1.2, -1.2, 0)], 2.2, 'ptr'),
    chantier=([('concrete_road_barrier_02', -1.9, 1.6, 0), ('concrete_road_barrier_02', 0, 1.65, 3), ('concrete_road_barrier_02', 1.9, 1.55, -4), ('cement_bag', -.9, .3, 10), ('cement_bag', -.85, .35, 40, 1., .13), ('portable_generator', 1.2, .1, 0), ('wooden_ladder_02', -1.9, -.4, 60), ('metal_toolbox', .3, -.3, 20), ('rusted_spade_01', .1, .7, 0), ('wooden_bucket_02', -.2, -.9, 0), ('flood_lights', 0, -1.9, 180, .55)], 2.8, 'pr'),
    militaire=([('wooden_military_crate', 0, 0, 0), ('wooden_military_crate', 1.2, .1, 8), ('old_military_crate_1', .5, .9, 5), ('old_military_crate_0', -.9, .8, -10), ('metal_jerrycan_green', -1.1, -.2, 0), ('metal_jerrycan_green', -1.35, -.15, 20), ('portable_searchlight', .5, -.9, 0), ('old_military_compressor', -.4, 1.7, 90), ('Megaphone_01', 1.2, .1, 0, 1., .45)], 2.4, 'phtr'),
    camp=([('stone_fire_pit', 0, 0, 0), ('dead_tree_trunk', 0, 1.7, 0, .8), ('folding_wooden_stool', 1.5, .2, 90), ('folding_wooden_stool', -1.4, -.3, -80), ('Lantern_01', 1.3, .9, 0), ('metal_jug', -.8, .8, 0), ('dry_branches_medium_01_0', -1.2, -1.4, 0), ('dry_branches_medium_01_1', -.6, -1.6, 50), ('wooden_axe', .9, -1.2, 0), ('dk_feuilles_0', 0, 0, 0)], 2.4, 'ht'),
    foot=([('football_0', 0, 0, 0), ('rubber_boots_0', 1.2, .6, 0), ('plastic_crate_03', -1.0, .5, 0), ('dirty_football', .7, -.8, 0)], 1.6, 'hp'),
    jardin=([('planter_box_03', 0, 0, 0), ('planter_box_02', 0, 1.1, 0), ('watering_can_metal_01', .9, .4, 30), ('compost_bags', -1.3, .4, 0, .8), ('flower_gazania_3', .2, 0, 0, 1.6, .72), ('flower_gazania_1', -.2, 0, 0, 1.6, .72), ('garden_gnome', 1.0, 1.1, 200), ('wooden_bucket_01', -1.0, 1.2, 0)], 1.9, 'ht'),
    banc=([('painted_wooden_bench', 0, 0, 0), ('corbeille_v', 1.15, .05, 0, .9), ('dk_feuilles_1', 0, -.9, 0)], 1.4, 'hp'),
    table=([('outdoor_table_chair_set_01', 0, 0, 0), ('potted_plant_04', 0, 0, 0, .8, .75), ('planter_box_01', 1.2, 0, 90)], 1.6, 'p'),
    bouees=([('ocean_buoy', 0, 0, 0, .8), ('lifebuoy', 1.2, .4, 30), ('wooden_barrels_01', 0, 2.6, 0, .7), ('plastic_crate_02', 1.4, -.6, 0), ('metal_jerrycan', -1.1, 0, 0)], 2.6, 'pt'),
    rochers=([('rock_moss_set_01_%d' % R.randrange(6), 0, 0, 0, .7), ('rock_moss_set_02_%d' % R.randrange(7), 1.7, .5, 70, .7), ('fern_02_1', .9, 1.0, 0, 1.4), ('fern_02_0', -1.1, .9, 0, 1.4)], 2.2, 'ht'))
PLAN = [('q2', dict(squat=16, epave=9, pique=6, foot=8, banc=14, depot=8, rochers=6)), ('q3', dict(squat=16, epave=9, pique=5, foot=8, banc=14, depot=8)), ('q9', dict(depot=46, epave=12, chantier=12, squat=4)), ('q11', dict(militaire=34, depot=14, chantier=6, foot=5, banc=14, pique=6)), ('port', dict(depot=26, bouees=22, chantier=6)), ('q12', dict(jardin=14, depot=8, rochers=14, camp=2)), ('q4', dict(jardin=26, banc=8, pique=8, table=10)), ('q6', dict(table=16, banc=14)), ('q8', dict(table=26, banc=14, depot=6)), ('q10', dict(banc=26, pique=14, table=10, rochers=12, foot=4)), ('q7', dict(depot=10, table=8)), ('plage', dict(pique=6, foot=10, bouees=8, rochers=26)), ('q1', dict(chantier=2, table=4))]
for nz, S_ in PLAN:
    x0, y0, x1, y1 = next(z[1:] for z in ZONES if z[0] == nz)
    for n, k in S_.items(): L, r, cl = SC[n]; f = 0; [(f := f+scene(R.uniform(x0+3, x1-3), R.uniform(y0+3, y1-3), L, r, cl)) for _ in range(k*14) if f < k]
[scene(x+R.uniform(-9, 9), y+R.uniform(-9, 9), *SC['camp']) for x, y in ((-85, 470), (-90, 520), (-120, 445), (-250, 440), (-290, 480), (-110, 560), (60, 380), (300, 400)) for _ in range(3)]
print('scènes', sum(NB.values()), flush=True)
# ---------- 3. végétation basse et rochers
def buis(b, r, h, mt): buisson(b, 0, 0, 0, r, h, mt)
BU = [mk('arbre_buis_%d' % i, buis, T, *q) for i, q in enumerate(((.55, .8, 'feuilles_a'), (.8, 1.15, 'feuilles_b'), (1.1, 1.0, 'feuilles_a'), (.45, .5, 'feuilles_b'), (.95, 1.7, 'feuilles_b')))]
AR = [mk('arbre_d_%d' % i, lambda b, q: tree(b, *q), T, q) for i, q in enumerate(((3, 8.5), (4, 10.), (5, 9.), (12, 11.), (8, 7.5)))]; na = 0
for nz, nb in (('q2', 130), ('q3', 90), ('q4', 40), ('q12', 60), ('q11', 40), ('q10', 20), ('q9', 30), ('port', 0)):
    x0, y0, x1, y1 = next(z[1:] for z in ZONES if z[0] == nz); k = 0
    for _ in range(nb*30):
        if k >= nb: break
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); g = sol(x, y)
        if g and g[0] < 30 and classe(g[1]) in 'ht' and libre(x, y, 3.2) and degage(x, y, g[0]+1, 5.) and float(PL.fbm(x, y, .03, 2, 4)) > .42: put(ch(AR), T, x, y, R.uniform(0, 360), R.uniform(.75, 1.2), g[0]-.05); prend(x, y, 1.8); k += 1
    na += k
print('arbres', na, flush=True)
FL = ['flower_gazania_%d' % i for i in range(4)]+['flower_empodium_%d' % i for i in range(3)]+['periwinkle_plant_%d' % i for i in range(4)]; HB = ['fern_02_%d' % i for i in range(4)]+['nettle_plant_%d' % i for i in range(3)]+['crystalline_iceplant_%d' % i for i in range(3)]
nv = 0
for _ in range(52000):
    x, y = R.uniform(-600, 640), R.uniform(-480, 420); d = float(PL.fbm(x, y, .018, 3, 5)); e = float(PL.fbm(x, y, .06, 2, 9))
    if R.random() > (.10+max(0, d-.46)*4.2): continue
    if 590 < x or -900 < x < -590: pass
    g = sol(x, y)
    if not g or g[0] > 60 or not HER.search(g[1]) or not libre(x, y, .9): continue
    q = R.random(); gn = genre(x, y); nv += 1
    if q < .30: o = ch(BU); p = put(o, T, x, y, R.uniform(0, 360), R.uniform(.7, 1.25), g[0]-.05); prend(x, y, .8)
    elif q < .37: s_ = ch(['rock_moss_set_01_%d' % i for i in range(6)]+['rock_moss_set_02_%d' % i for i in range(7)]+['boulder_01', 'stone_01', 'rock_09']); pose(s_, x, y, R.uniform(0, 360), g[0]-.08, R.uniform(.35, .9)); prend(x, y, 1.2)
    elif q < .39: pose(ch(('tree_stump_01', 'tree_stump_02', 'dead_tree_trunk', 'dead_tree_trunk_02')), x, y, R.uniform(0, 360), g[0]-.02, R.uniform(.6, 1.)); prend(x, y, 1.4)
    elif q < .43: pose('dry_branches_medium_01_%d' % R.randrange(3), x, y, R.uniform(0, 360), g[0], R.uniform(.8, 1.4))
    elif q < .72: [(lambda X, Y: (lambda h: h and HER.search(h[1]) and pose(f_, X, Y, R.uniform(0, 360), h[0]-.01, R.uniform(1.6, 2.6)))(sol(X, Y)))(x+R.gauss(0, .7), y+R.gauss(0, .7)) for f_ in [ch(FL)] for _ in range(ch((2, 3, 5)))]
    else: [(lambda X, Y: (lambda h: h and HER.search(h[1]) and pose(ch(HB), X, Y, R.uniform(0, 360), h[0]-.01, R.uniform(1.2, 2.4)))(sol(X, Y)))(x+R.gauss(0, .6), y+R.gauss(0, .6)) for _ in range(ch((1, 2, 3)))]
print('végétation', nv, sum(NB.values()), flush=True)
# mauvaises herbes et fissures dans les grandes cours
for nz in ('q9', 'q11', 'port', 'q3', 'q2', 'q10', 'q6'):
    x0, y0, x1, y1 = next(z[1:] for z in ZONES if z[0] == nz)
    for _ in range(int((x1-x0)*(y1-y0)/75)):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); g = sol(x, y)
        if not g or g[0] > 3 or classe(g[1]) not in 'pr': continue
        q = R.random(); sal = nz in ('q9', 'q11', 'port', 'q3', 'q2')
        if q < .40: pose('dk_fissure_%d' % R.randrange(3), x, y, R.uniform(0, 360), g[0], R.uniform(.6, 1.6))
        elif q < .55: pose('dk_taches_0', x, y, R.uniform(0, 360), g[0], R.uniform(.8, 1.5))
        elif q < .66 and sal: pose('dk_huile_0', x, y, R.uniform(0, 360), g[0], R.uniform(.7, 2.))
        elif q < .74 and sal: pose('dk_rustine_0', x, y, R.uniform(0, 360), g[0], R.uniform(.8, 1.8))
        elif q < .80 and sal: pose('dk_flaque_%d' % R.randrange(2), x, y, R.uniform(0, 360), g[0], R.uniform(.7, 1.8))
        elif q < .88: pose('dk_feuilles_%d' % R.randrange(2), x, y, R.uniform(0, 360), g[0], R.uniform(.6, 1.2))
        elif sal: [pose(ch(('weed_plant_02_0', 'weed_plant_02_2', 'weed_plant_02_4', 'nettle_plant_1')), x+R.gauss(0, .25), y+R.gauss(0, .25), R.uniform(0, 360), g[0], R.uniform(1.2, 2.2)) for _ in range(4)]
        if sal and q < .10: pose('dk_pneus_0', x, y, R.uniform(0, 360), g[0], R.uniform(1., 1.8))
print('cours', sum(NB.values()), flush=True)
# ---------- 4. poteaux électriques et câbles
for k, cotes in (('rue_des_briques', 1), ('quai_rouille', -1), ('ceinture_ouest', 1), ('ceinture_est', -1), ('rue_usines', 1), ('rue_des_erables', 1), ('rue_du_belvedere', 1), ('chemin_ferme', 1), ('acces_circuit', 1), ('rue_gare', -1)):
    w, s, _ = TY[k]; P_, an = cote(PL.AXES[k], cotes*(w+max(s-.35, 1.2))); pr = None; b = MB('cables_'+k, C[U]); n = 0
    for i in range(3, len(P_)-2, 8):
        ok = None
        for j in (0, 1, -1, 2, -2):
            q = min(max(i+j, 0), len(P_)-1); x, y = P_[q]; g = sol(x, y)
            if g and classe(g[1]) in 'pht' and libre(x, y, .5) and degage(x, y, g[0], .6): ok = (x, y, g[0], an[q]); break
        if not ok: pr = None; continue
        x, y, z, a = ok; prend(x, y, .6); km = 1.3; pose('modular_electricity_poles_%d' % ch((3, 23)), x, y, a+90, z, km); c_, s_ = math.cos(math.radians(a+90)), math.sin(math.radians(a+90)); tt = [(x+c_*u, y+s_*u, z+hz) for u, hz in ((-.68, 7.55), (0, 7.62), (.68, 7.55), (.12, 5.9))]
        if pr and math.dist(pr[0][:2], tt[0][:2]) < 60:
            for p, q in zip(pr, tt): L_ = math.dist(p, q); b.tube([tuple(p[m_]+(q[m_]-p[m_])*t for m_ in range(2))+(p[2]+(q[2]-p[2])*t-.018*L_*4*t*(1-t)*.9,) for t in np.linspace(0, 1, 9)], .014, 'p_black', 3)
        pr = tt; n += 1
    n and b.build()
# ---------- 5. toits plats : climatisations, gaines, antennes
nt = 0
for nz, x0, y0, x1, y1 in [z for z in ZONES if z[0] in ('q1', 'q2', 'q3', 'q6', 'q7', 'q9', 'q10', 'q11')]+[('av', -200, -30, 480, 30), ('av', -470, -30, -80, 30)]:
    for _ in range(int((x1-x0)*(y1-y0)/60)):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); c = ray(Vector((x, y, 180)), bas, 170)
        if not c or c[0].z < 5 or c[1].z < .98: continue
        z = c[0].z; ok = all((lambda h: h and abs(h[0].z-z) < .06)(ray(Vector((x+dx, y+dy, 180)), bas, 178)) for dx, dy in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6), (1.2, 1.2), (-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2)))
        if not ok or not libre(x, y, 1.6): continue
        prend(x, y, 1.6); nt += 1; q = R.random(); a = ch((0, 90, 180, 270))
        if q < .45: [pose('exterior_aircon_unit_%d' % R.randrange(2), x+math.cos(math.radians(a))*u, y+math.sin(math.radians(a))*u, a, z, 1.) for u in (-.55, .55)]
        elif q < .75: c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); [pose('modular_airduct_rectangular_01_%d' % m_, x-s_*u, y+c_*u, a, z+.18, 1.) for m_, u in ((9, 0), (13, 1.2), (16, -.93))]
        elif q < .9: pose('modular_airduct_circular_01_2', x, y, a, z, 1.); pose('modular_airduct_circular_01_2', x+.9, y+.2, a+90, z, .8)
        else: pose('metal_trash_can_1', x, y, a, z, .8); pose('wooden_ladder_02', x+.8, y, a, z)
print('toits', nt, 'total', sum(NB.values()), dict(sorted(NB.items(), key=lambda q: -q[1])[:40]), flush=True)
fini('deco')
