"""56 coupes (28 homme, 28 femme) générées sur la tête du personnage : elles s'adaptent donc à toutes les morphologies.
Teintes : corps.COULEURS (29). coiffe(V, nom, coupe, teinte)"""
from corps import *
sg = lambda x: 1 if x > 0 else -1
# --- peignes : direction selon la racine (repère Blender, visage vers -y)
PG = dict(
 arriere=lambda q, r: (q[0]*.18, 1, .22), avant=lambda q, r: (q[0]*.3+r.normal(0, .12), -1, .12), haut=lambda q, r: (q[0]*.3+r.normal(0, .15), r.normal(0, .15), 1),
 droite=lambda q, r: (-1, .30+r.normal(0, .08), .10), raie=lambda q, r: ((-1 if q[0] < .28 else 1), .28, .08), milieu=lambda q, r: (sg(q[0]), .22, .05),
 bas=lambda q, r: (q[0]*.4, .35, -1), radial=lambda q, r: (q[0]+r.normal(0, .3), -q[2]+.2+r.normal(0, .3), (q[1]-7.5)+r.normal(0, .3)), fou=lambda q, r: (q[0]*.6+r.normal(0, .55), r.normal(-.1, .5), .75),
 banane=lambda q, r: (q[0]*.15, -.15 if q[2] > .55 else .9, 1), long_=lambda q, r: (sg(q[0]-.05)*(1. if q[2] > .3 else .45), .5, .04), longm=lambda q, r: (sg(q[0])*(1. if q[2] > .3 else .4), .5, .02), bol=lambda q, r: (q[0]*1.2, -q[2]*.8-.1, -.15), cotesg=lambda q, r: (1, .3, .05))
haut_ = lambda c: c[:, 1] > 7.80
dessus = lambda c: (c[:, 1] > 7.70)
cotes = lambda c: c[:, 1] <= 7.85
devant_ = lambda c: (c[:, 2] > .50) & (c[:, 1] > 7.85) & (np.abs(c[:, 0]) < .6)
bande = lambda w: (lambda c: (np.abs(c[:, 0]) < w) & (c[:, 1] > 7.1))
def L_(top, cote, nuque=None): return lambda q: top if q[1] > 7.75 else (nuque or cote) if q[2] < -.1 else cote
def tombe(bas, mini=.10): return lambda q: max(mini, (q[1]-bas)*.1+.055*(q[2] > .2)+.03)
def m1(n, pg, lg, **k): return dict(n=n, pg=pg, lg=lg, k=dict(dict(grav=.10, larg=.016, marge=(.003, .010), seg=8, colle=.75), **k))
# coupe : base (épaisseur, couches), mèches, attaches
C = {
 # ---------------- homme
 'boule_a_zero': dict(b=(.0015, 1)), 'ras': dict(b=(.004, 4)), 'militaire': dict(b=(.003, 3), m=[m1(300, 'haut', .012, seg=3, filtre=dessus, colle=0, grav=0)]),
 'brosse': dict(b=(.005, 4), m=[m1(520, 'haut', .030, seg=3, filtre=dessus, colle=0, grav=0)]), 'court': dict(b=(.009, 5), m=[m1(560, 'avant', L_(.045, .020), seg=5)]),
 'court_decoiffe': dict(b=(.009, 5), m=[m1(560, 'fou', L_(.050, .022), seg=5, colle=.35)]), 'cesar': dict(b=(.008, 5), m=[m1(600, 'avant', L_(.050, .018), seg=6, grav=.14)]),
 'degrade': dict(b=(.005, 5), m=[m1(420, 'avant', .042, seg=5, filtre=dessus, colle=.4)]), 'degrade_haut': dict(b=(.004, 4), m=[m1(420, 'haut', .040, seg=4, filtre=haut_, colle=0, grav=0)]),
 'degrade_boucle': dict(b=(.005, 5), m=[m1(330, 'fou', .070, seg=8, filtre=dessus, colle=.2, boucle=.009, larg=.013, marge=(.005, .026))]), 'arriere': dict(b=(.008, 5), m=[m1(760, 'arriere', L_(.13, .070), seg=11)]),
 'arriere_gomine': dict(b=(.006, 5), m=[m1(820, 'arriere', L_(.15, .080), seg=12, colle=.95, marge=(.002, .005), larg=.013)]), 'raie': dict(b=(.007, 5), m=[m1(780, 'raie', L_(.105, .034), seg=10, grav=.16)]),
 'raie_nette': dict(b=(.005, 5), m=[m1(560, 'raie', .095, seg=10, filtre=dessus, colle=.9, marge=(.003, .008))]), 'banane': dict(b=(.006, 5), m=[m1(300, 'arriere', .050, filtre=cotes), m1(420, 'banane', .105, seg=9, filtre=dessus, colle=.30, grav=0, marge=(.010, .030))]),
 'pompadour': dict(b=(.005, 5), m=[m1(520, 'banane', .12, seg=10, filtre=dessus, colle=.42, grav=.02, marge=(.014, .036))]), 'meche_cote': dict(b=(.006, 5), m=[m1(520, 'droite', .11, seg=9, filtre=dessus, colle=.55, marge=(.005, .020))]),
 'crete': dict(b=(.003, 4), m=[m1(420, 'haut', .080, seg=5, filtre=bande(.20), colle=0, grav=0, larg=.018)]), 'iroquois': dict(b=(.0015, 1), m=[m1(420, 'haut', .16, seg=6, filtre=bande(.13), colle=0, grav=0, larg=.024)]),
 'bol': dict(b=(.010, 5), m=[m1(820, 'bol', L_(.105, .055), seg=9, grav=.18, marge=(.006, .012))]), 'mulet': dict(b=(.008, 5), m=[m1(420, 'avant', .050, filtre=dessus, seg=5), m1(420, 'bas', tombe(6.35), seg=12, filtre=lambda c: c[:, 2] < -.05, colle=.5, jusque=7.2)]),
 'surfeur': dict(b=(.008, 5), m=[m1(780, 'raie', tombe(7.0), seg=13, grav=.24, boucle=.004)]), 'mi_long': dict(b=(.008, 5), m=[m1(860, 'milieu', tombe(6.8), seg=14, grav=.24)]), 'homme_long': dict(b=(.008, 5), m=[m1(860, 'arriere', tombe(6.2, .16), seg=16, grav=.22)]),
 'chignon_homme': dict(b=(.005, 5), m=[m1(620, 'arriere', .15, seg=10, bout='haut', colle=.9)], a=['chignon_haut_p']), 'afro_court': dict(co=(.026, 9, .03)), 'afro': dict(co=(.062, 14, .05)), 'dreads_courts': dict(b=(.004, 3), t=[m1(150, 'fou', L_(.085, .060), seg=8, tube=.0046, colle=.1, marge=(.004, .030))]),
 'dreads': dict(b=(.004, 3), t=[m1(130, 'arriere', tombe(6.7, .12), seg=14, tube=.0056, grav=.24, colle=.7, marge=(.005, .018))]), 'nattes': dict(b=(.003, 3), t=[m1(110, 'arriere', .16, seg=13, tube=.0050, colle=1, marge=(.0032, .0048))]),
 # ---------------- femme
 'long': dict(b=(.008, 5), m=[m1(980, 'long_', tombe(5.9), seg=19, grav=.25, larg=.017, marge=(.003, .016))]), 'long_milieu': dict(b=(.008, 5), m=[m1(980, 'longm', tombe(5.9), seg=19, grav=.27, larg=.017)]), 'tres_long': dict(b=(.008, 5), m=[m1(980, 'longm', tombe(5.0), seg=22, grav=.27, larg=.018)]),
 'long_ondule': dict(b=(.009, 5), m=[m1(960, 'long_', tombe(5.9), seg=20, grav=.24, boucle=.0045, marge=(.004, .022))]), 'long_boucle': dict(b=(.012, 5), m=[m1(900, 'long_', tombe(6.1), seg=22, grav=.22, boucle=.010, larg=.015, marge=(.006, .034), colle=.5)]),
 'arriere_long': dict(b=(.008, 5), m=[m1(980, 'arriere', tombe(5.8, .20), seg=19, grav=.20, colle=.85)]), 'frange': dict(b=(.008, 5), m=[m1(900, 'longm', tombe(6.0), seg=18, grav=.27)], f=.078), 'frange_rideau': dict(b=(.008, 5), m=[m1(900, 'longm', tombe(6.3), seg=17, grav=.25)], f='rideau'),
 'carre': dict(b=(.009, 5), m=[m1(960, 'long_', tombe(6.85), seg=14, grav=.27, marge=(.004, .016))]), 'carre_plongeant': dict(b=(.009, 5), m=[m1(960, 'long_', lambda q: max(.08, (q[1]-(6.65 if q[2] > .1 else 7.15))*.1+.05), seg=14, grav=.27)]), 'carre_frange': dict(b=(.009, 5), m=[m1(940, 'longm', tombe(6.9), seg=14, grav=.28)], f=.078),
 'carre_boucle': dict(b=(.014, 5), m=[m1(860, 'long_', tombe(6.8), seg=16, grav=.20, boucle=.010, larg=.014, marge=(.008, .036), colle=.4)]), 'carre_long': dict(b=(.008, 5), m=[m1(960, 'raie', tombe(6.45), seg=16, grav=.25)]), 'asymetrique': dict(b=(.007, 5), m=[m1(900, 'droite', lambda q: .19 if q[0] < 0 else .05 if q[1] < 7.8 else .20, seg=14, grav=.20)]),
 'pixie': dict(b=(.008, 5), m=[m1(720, 'droite', L_(.075, .038), seg=8, grav=.14)]), 'garconne': dict(b=(.010, 5), m=[m1(760, 'avant', L_(.080, .055), seg=8, grav=.18)]), 'undercut': dict(b=(.004, 4), m=[m1(620, 'droite', .17, seg=13, filtre=lambda c: (c[:, 1] > 7.6) & (c[:, 0] < .55), grav=.20)]),
 'queue': dict(b=(.006, 5), m=[m1(760, 'arriere', .17, seg=10, bout='mi', colle=.95, marge=(.002, .007))], a=['queue_mi']), 'queue_haute': dict(b=(.006, 5), m=[m1(760, 'arriere', .17, seg=10, bout='haut', colle=.95, marge=(.002, .007))], a=['queue_haut']), 'queue_basse': dict(b=(.006, 5), m=[m1(760, 'arriere', .18, seg=10, bout='bas', colle=.95, marge=(.002, .007))], a=['queue_bas']),
 'chignon': dict(b=(.006, 5), m=[m1(760, 'arriere', .17, seg=10, bout='mi', colle=.95, marge=(.002, .007))], a=['chignon_mi']), 'chignon_haut': dict(b=(.006, 5), m=[m1(760, 'arriere', .17, seg=10, bout='haut', colle=.95, marge=(.002, .007))], a=['chignon_haut']), 'couettes': dict(b=(.006, 5), m=[m1(760, 'milieu', .13, seg=10, bout='deux', colle=.95, marge=(.002, .007))], a=['queue_d', 'queue_g']),
 'macarons': dict(b=(.006, 5), m=[m1(760, 'milieu', .12, seg=10, bout='deuxh', colle=.95, marge=(.002, .007))], a=['chignon_hd', 'chignon_hg']), 'natte': dict(b=(.006, 5), m=[m1(760, 'arriere', .18, seg=10, bout='bas', colle=.95, marge=(.002, .007))], a=['natte_bas']), 'tresses': dict(b=(.004, 3), t=[m1(190, 'longm', tombe(5.9, .14), seg=17, tube=.0046, grav=.27, marge=(.004, .018))]),
 'tresses_chignon': dict(b=(.004, 3), t=[m1(120, 'arriere', .17, seg=11, tube=.0046, bout='haut', colle=1, marge=(.003, .006))], a=['chignon_haut']), 'afro_volume': dict(co=(.085, 16, .06)), 'afro_puffs': dict(b=(.006, 5), m=[m1(600, 'milieu', .11, seg=9, bout='deuxh', colle=.95, marge=(.002, .006))], a=['pouf_hd', 'pouf_hg']), 'boucles': dict(b=(.014, 6), m=[m1(720, 'radial', .085, seg=10, grav=.12, boucle=.011, larg=.013, marge=(.008, .040), colle=.25)]),
}
FEMME = list(C)[list(C).index('long'):]; HOMME = [k for k in C if k not in FEMME]
def coiffe(V, nom, st, t, coll=None, seed=1):
    s = C[st]; m_ = hmat('meche_'+t, 'humains/meche.png', t, .42, alpha=True); mt = hmat('tresse_'+t, 'humains/coque_plein.png' if 0 else None, t, .7); O = []; bv = tete_bvh(V); h = bl(V)[FB_v()]; top = h[:, 2].max(); e = float(V[FB_v()][:, 1].max()/V0[FB_v()][:, 1].max()); ar = tete_arriere(V)
    A = dict(haut=Vector((0, ar-.045*e, top-.012)), mi=Vector((0, ar+.004, top-.075*e)), bas=Vector((0, ar-.012, top-.155*e)), d=Vector((.082*e, .03, top-.10*e)), g=Vector((-.082*e, .03, top-.10*e)), hd=Vector((.062*e, .0, top-.018*e)), hg=Vector((-.062*e, .0, top-.018*e)))
    if 'b' in s: O.append(coques(V, nom+'_base', t, *s['b'], coll))
    if 'co' in s: k, n, bo = s['co']; O.append(coques(V, nom+'_vol', t, k, n, coll, bo)); O.append(meches(V, nom+'_f', m_, 420, PG['radial'], lambda q: k*1.02, 0, .016, (.001, .003), 3, .004, coll=coll, seed=seed, bvh=bv))
    for i, l in enumerate(s.get('m', [])+s.get('t', [])):
        k = dict(l['k']); lg = l['lg'] if callable(l['lg']) else (lambda q, v=l['lg']: v); b = k.pop('bout', None); f0 = k.pop('filtre', None); mm = m_ if i < len(s.get('m', [])) else mt; js = k.pop('jusque', 7.35)
        if b in ('deux', 'deuxh'):
            for sd, a in ((1, 'd'), (-1, 'g')): O.append(meches(V, f'{nom}_{i}{a}', mm, l['n']//2, PG[l['pg']], lg, coll=coll, seed=seed, bvh=bv, bout=A[('h' if b == 'deuxh' else '')+a], filtre=lambda c, sd=sd: c[:, 0]*sd > 0, jusque=js, **k))
        else: O.append(meches(V, f'{nom}_{i}', mm, l['n'], PG[l['pg']], lg, coll=coll, seed=seed+i, bvh=bv, bout=A.get(b), filtre=f0, jusque=js, **k))
    if 'f' in s:
        r = s['f'] == 'rideau'; O.append(meches(V, nom+'_fr', m_, 190, (lambda q, r_: (sg(q[0])*1.1, -.8, -.1)) if r else (lambda q, r_: (q[0]*.35, -1, -.05)), lambda q: .105 if r else s['f'], .20, .016, (.006, .013), 8, filtre=devant_, coll=coll, seed=seed+7, bvh=bv, colle=.6, jusque=7.0))
    for a in s.get('a', []):
        ty, w = a.split('_', 1)[0], a.split('_', 1)[1]; p = '_p' in w[1:]; c = A[w.replace('_p', '')]
        if ty == 'queue': c2 = c+Vector((0, .012, 0)) if w not in 'dg' else c; O.append(queue2(c2, nom+'_q'+w, m_, coll, seed, .20 if w in 'dg' else .26, sg(c.x) if w in 'dg' else 0)); O.append(boule(c, nom+'_el'+w, mt, .013, coll))
        elif ty == 'chignon': n = c-Vector((0, .0, top-.10)); n.normalize(); O.append(boule(c+n*(.012 if p else .020), nom+'_ch'+w, mt, .026 if p or 'h' == w[0] and len(w) == 2 else .038, coll, m_))
        elif ty == 'pouf': n = Vector((sg(c.x)*.8, .1, .7)).normalized(); O.append(pouf(c+n*.040, nom+'_pf'+w, t, .056, coll))
        elif ty == 'natte': O.append(natte(c, nom+'_nt', mt, .34, coll))
    return O
def rubans(P0, nom, mt, coll, W):
    """P0 : liste de (points, normales, largeur)"""
    P, F, U = [], [], []
    for pts, nr, w0 in P0:
        b = len(P); n = len(pts)-1
        for s, c in enumerate(pts): t = (pts[min(s+1, n)]-pts[max(s-1, 0)]).normalized(); a = t.cross(nr[s]).normalized(); w = w0*(1-.4*s/n)/2; P += [tuple(c-a*w), tuple(c+nr[s]*w*.3), tuple(c+a*w)]
        for s in range(n):
            for k in (0, 1): F.append((b+s*3+k, b+s*3+k+1, b+s*3+4+k, b+s*3+3+k)); v0, v1 = 1-s/n, 1-(s+1)/n; U.append([(k/2, v0), ((k+1)/2, v0), ((k+1)/2, v1), (k/2, v1)])
    return objet(nom, np.array(P), np.array(F), [mt], None, U, True, coll)
def queue2(c, nom, mt, coll, seed, L, cote):
    r = np.random.default_rng(seed); R = []
    for i in range(170):
        a = r.uniform(0, TAU_); q = r.uniform(.2, 1)**.5; o = Vector((math.cos(a), math.sin(a)*.8, 0)); pts, nr = [], []; l = L*r.uniform(.8, 1.05)
        for s in range(11): u = s/10; g = q*(.010+.024*math.sin(math.pi*min(1, u*.85+.12))); pts.append(c+Vector((cote*.045*math.sin(u*2), (.045 if not cote else .01)*math.sin(min(u*3, 1.57)), .012*math.sin(u*5)*(u < .6)-l*u**1.25))+o*g); nr.append((o+Vector((0, 0, .1))).normalized())
        R.append((pts, nr, .017))
    return rubans(R, nom, mt, coll, .017)
def boule(c, nom, mt, r, coll, mm=None):
    b = MB(nom, coll); n = 14; [b.tube([(c.x+math.cos(k*TAU_/n+w*.9)*math.sin(math.pi*w)*r*1.08, c.y+math.sin(k*TAU_/n+w*.9)*math.sin(math.pi*w)*r*1.0, c.z+math.cos(math.pi*w)*r*.82) for w in np.linspace(.04, .96, 11)], r*.24, 'plastic_k', 6) for k in range(n)]; o = b.build(); o.data.materials.clear(); o.data.materials.append(mt); return o
def natte(c, nom, mt, L, coll):
    b = MB(nom, coll)
    for k in range(3): b.tube([(c.x+math.sin(u*L*62+k*TAU_/3)*.013*(1-.45*u), c.y+.014+.010*math.sin(2*(u*L*62+k*TAU_/3))*(1-.4*u), c.z-L*u) for u in np.linspace(0, 1, 60)], .0125, 'plastic_k', 7, .0065)
    o = b.build(); o.data.materials.clear(); o.data.materials.append(mt); return o
def pouf(c, nom, t, r, coll):
    P, F, MI, U = [], [], [], []; n = 10
    for i in range(n):
        k = r*(.55+.45*(i+1)/n); b = len(P); P += [(c.x+k*math.cos(a)*math.cos(v), c.y+k*math.sin(a)*math.cos(v), c.z+k*math.sin(v)) for v in np.linspace(-1.55, 1.55, 11) for a in [TAU_*j/18 for j in range(18)]]
        for v in range(10):
            for j in range(18): F.append((b+v*18+j, b+v*18+(j+1) % 18, b+v*18+18+(j+1) % 18, b+v*18+18+j)); MI.append(min(i*6//n, 5)); U.append([(j/18*.35, v/10*.2), ((j+1)/18*.35, v/10*.2), ((j+1)/18*.35, (v+1)/10*.2), (j/18*.35, (v+1)/10*.2)])
    return objet(nom, np.array(P), np.array(F), [hmat(f'cheveu_coque{i}_{t}', f'humains/coque_{i}.png', t, .75, alpha=True) for i in range(6)], MI, U, True, coll)
