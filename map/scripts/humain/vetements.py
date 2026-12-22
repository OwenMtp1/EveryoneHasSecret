"""Vêtements taillés sur la combinaison (helper-tights) : ils suivent toutes les morphologies."""
from corps import *
from mathutils import noise as mn
for _n, _a in dict(cuir_black=dict(tint='1a1817', rough=.42), or_=dict(tint='d9a53c', rough=.22, metal=1.), laiton=dict(tint='b8923e', rough=.3, metal=1.), acier=dict(tint='b4b8bd', rough=.25, metal=1.)).items():
    D[_n.rstrip('_')] = dict(D['p_black'], tex=None, bump=0., **_a)
FT = grp('helper-tights'); FJ = grp('helper-skirt'); IT, RT, _ = sous(V0, FT); QT = V0[IT]
_w = SK['poids']; PB = np.zeros(len(V0)); PJ = np.zeros(len(V0))
for b, l in _w.items():
    i = [q[0] for q in l]; w = [q[1] for q in l]
    if any(k in b for k in ('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger')): PB[i] += w
    if any(k in b for k in ('upperleg', 'lowerleg', 'foot', 'toe')): PJ[i] += w
_tt = np.zeros(len(V0))
for l in _w.values(): _tt[[q[0] for q in l]] += [q[1] for q in l]
PB /= np.maximum(_tt, 1e-6); PJ /= np.maximum(_tt, 1e-6)
S_, E_, W_, H_, K_, A_ = [np.array(q) for q in ((1.68, 5.25, .15), (3.13, 3.49, .13), (4.31, 2.45, 1.76), (1.1, .49, .12), (1.58, -3.69, .32), (2.2, -7.45, 0))]
def param(q, a, b, c):
    """abscisse 0..1 le long d'un membre (deux os), et vecteur radial"""
    q = np.array(q, 'f4'); sx = np.where(q[:, 0] < 0, -1, 1); p = q.copy(); p[:, 0] *= sx; l1, l2 = np.linalg.norm(b-a), np.linalg.norm(c-b); t1 = ((p-a)@(b-a))/l1**2; t2 = ((p-b)@(c-b))/l2**2; d1 = np.linalg.norm(p-(a+np.clip(t1, 0, 1)[:, None]*(b-a)), axis=1); d2 = np.linalg.norm(p-(b+np.clip(t2, 0, 1)[:, None]*(c-b)), axis=1); u = d2 < d1; t = np.where(u, (l1+t2*l2)/(l1+l2), t1*l1/(l1+l2)); ax = np.where(u[:, None], b+np.clip(t2, 0, 1)[:, None]*(c-b), a+np.clip(t1, 0, 1)[:, None]*(b-a)); r = p-ax; r[:, 0] *= sx; return t, r/(np.linalg.norm(r, axis=1, keepdims=True)+1e-6)
def reg(idx): q = V0[idx]; ta, ra = param(q, S_, E_, W_); tj, rj = param(q, H_, K_, A_); return dict(q=q, bras=PB[idx] > .5, ta=ta, ra=ra, tj=tj, rj=rj, jambe=(PJ[idx] > .5) & (q[:, 1] < .9), y=q[:, 1], x=q[:, 0], z=q[:, 2])
RG = reg(IT)
def fsel(fn, F=RT, rg=RG):
    d = {k: (v[F].mean(1) if v.dtype != bool else v[F].mean(1) >= .5) for k, v in rg.items() if k not in ('q', 'ra', 'rj')}; return np.where(fn(d))[0]
def eclaire(t, k): return ''.join('%02x' % min(255, int(int(t[i:i+2], 16)*k)) for i in (0, 2, 4))
def tissu(nom, tint, base='coton', rough=None, metal=0.):
    if base == 'costume': tint = eclaire(tint, 1.75)
    t = {'coton': 'coton', 'denim': 'denim', 'laine': 'laine', 'cuir': 'cuir', 'costume': 'carpet', 'camo': 'camo', 'camo_sable': 'camo_sable', 'toile': 'fabric'}.get(base); return hmat(f'tissu_{base}_{tint}', f'{t}_c.jpg', None if base.startswith('camo') else tint, .85 if base != 'cuir' else .4, f'{t}_n.jpg', f'{t}_r.jpg' if base in ('cuir',) else None, nst=.8, spec=.3)
TAILLE = dict(coton=.4, denim=.9, laine=.35, cuir=.3, costume=.27, camo=.9, camo_sable=.9, toile=.5)
def lisse(P, F, it, bord=True):
    n = len(P); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); e = np.sort(e[e[:, 0] != e[:, 1]], 1); u, c = np.unique(e, axis=0, return_counts=True); bd = u[c == 1]; isb = np.zeros(n, bool); isb[bd.ravel()] = True; a = u[~(isb[u[:, 0]] ^ isb[u[:, 1]])]; a = np.concatenate([a[~(isb[a[:, 0]] & isb[a[:, 1]])], bd]); ext = u[isb[u[:, 0]] ^ isb[u[:, 1]]]
    for _i in range(it):
        s = np.zeros_like(P); k = np.zeros(n)
        for i, j in ((0, 1), (1, 0)): np.add.at(s, a[:, i], P[a[:, j]]); np.add.at(k, a[:, i], 1)
        m_ = ~isb[ext]; # sommets intérieurs reliés au bord
        for i, j in ((0, 1), (1, 0)): w = m_[:, i]; np.add.at(s, ext[w, i], P[ext[w, j]]); np.add.at(k, ext[w, i], 1)
        P = np.where((k > 0)[:, None], P*.5+.5*s/np.maximum(k, 1)[:, None], P)
    return P, bd
class Perso:
    def __init__(s, nom, V, coll): s.nom, s.V, s.c, s.O, s.couvre = nom, V, coll, [], []; s.P = bl(V); s.N = normales(s.P, F0[FT])
    def habit(s, nom, sel, mat_, base='coton', ep=.010, ample=None, it=5, plis=.004, ourlet=.012, sub=1, jupe=False, bouts=None, uvs=None):
        """ep = décollement m ; ample(rg)->m supplémentaire radial (membres) ou normal (torse)"""
        F_all = RT if not jupe else sous(V0, FJ)[1]; idx0 = IT if not jupe else sous(V0, FJ)[0]; rg = RG if not jupe else reg(idx0); fi = fsel(sel, F_all, rg); F = F_all[fi]; u = np.unique(F); r = np.full(len(idx0), -1); r[u] = np.arange(len(u)); F = r[F]; idx = idx0[u]; P = s.P[idx].copy(); N = (s.N if not jupe else normales(s.P, F0[FJ]))[idx]; d = {k: v[u] for k, v in rg.items()}
        P0 = P.copy(); P += N*ep
        if ample: am, mode = ample(d); rad = np.where(d['bras'][:, None], d['ra'], np.where(d['jambe'][:, None], d['rj'], np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1))); P += bl(rad*10)*am[:, None]
        P, bd = lisse(P, F, it); dd = ((P-P0)*N).sum(1); P += N*np.maximum(0, ep*.75-dd)[:, None]
        # ourlet : le bord rentre vers le corps
        n = len(P); cb = np.unique(bd); m2 = {int(v): n+i for i, v in enumerate(cb)}; P = np.concatenate([P, P[cb]-N[cb]*ourlet]); fs = {}
        for f in F.tolist():
            for a, b in zip(f, f[1:]+f[:1]): fs[(a, b)] = 1
        X = [[b, a, m2[a], m2[b]] if (a, b) in fs else [a, b, m2[b], m2[a]] for a, b in bd.tolist()]; F = np.concatenate([F, np.array(X, F.dtype)]) if X else F; idx = np.concatenate([idx, idx[cb]])
        me = bpy.data.meshes.new(nom); me.from_pydata(P.tolist(), [], F.tolist()); o = bpy.data.objects.new(s.nom+'_'+nom, me); s.c.objects.link(o); poids(o, idx)
        if sub: m_ = o.modifiers.new('s', 'SUBSURF'); m_.levels = m_.render_levels = sub; q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old = o.data; o.data = q; bpy.data.meshes.remove(old); me = q
        me.name = nom
        if plis:
            vn = [v.normal.copy() for v in me.vertices]
            for v, k in zip(me.vertices, vn): c = v.co; a = mn.noise(Vector((c.x*13, c.y*13, c.z*26)))+.6*mn.noise(Vector((c.x*30+5, c.y*30, c.z*44))); v.co = c+k*(a*plis)
        uvbox(me, TAILLE.get(base, .5)); me.materials.append(mat_ if not isinstance(mat_, str) else tissu(nom, mat_, base)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); s.O.append(o); return o
    def ajoute(s, o, os_='head'): g = o.vertex_groups.new(name=os_); g.add(range(len(o.data.vertices)), 1, 'REPLACE'); s.O.append(o); return o
    def j(s, n, b='h'): return Vector(s.P[SK['os'][n][b]].mean(0))
def uvbox(me, k):
    l = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap'); 
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for li, vi in zip(p.loop_indices, p.vertices): c = me.vertices[vi].co; l.data[li].uv = (c[a]/k, c[b]/k)
# ------------------------------------------------ os conservés
GARDE = ['root', 'spine05', 'spine04', 'spine03', 'spine02', 'spine01', 'neck01', 'neck02', 'neck03', 'head', 'jaw']+[f'{b}.{c}' for c in 'LR' for b in ['clavicle', 'shoulder01', 'upperarm01', 'upperarm02', 'lowerarm01', 'lowerarm02', 'wrist', 'pelvis', 'upperleg01', 'upperleg02', 'lowerleg01', 'lowerleg02', 'foot']+[f'metacarpal{i}' for i in range(1, 5)]+[f'finger{i}-{k}' for i in range(1, 6) for k in (1, 2, 3)]]
def garde(b):
    while b not in GARDE: b = SK['os'][b]['p']
    return b
_pv = None
def poids(o, idx):
    global _pv
    if _pv is None:
        _pv = {}
        for b, l in _w.items():
            g = garde(b)
            for i, w in l: d = _pv.setdefault(i, {}); d[g] = d.get(g, 0)+w
    gr = {}
    for k, i in enumerate(idx):
        d = sorted(_pv.get(int(i), {'root': 1}).items(), key=lambda q: -q[1])[:4]; t = sum(w for _, w in d) or 1
        for b, w in d:
            if b not in gr: gr[b] = o.vertex_groups.new(name=b)
            gr[b].add([k], w/t, 'REPLACE')
# ------------------------------------------------ pièces
TORSE = lambda d: ~d['bras'] & ~d['jambe']
def encolure(d, h=5.95, dec=.30, v=0.): return (np.abs(d['x']) > .92) | (d['y'] < h-dec*np.clip(d['z']+.1, 0, 1.2)-v*np.clip(1-np.abs(d['x'])/.55, 0, 1)*(d['z'] > .2))
def haut(p, tint, base='coton', manche=.30, bas=.05, ep=.010, ample=.010, h=5.95, dec=.30, v=0., ouvert=0., nom='haut', plis=.004, it=5, epaule=9., taille=None):
    sel = lambda d: ((TORSE(d) & (d['y'] > bas) & encolure(d, h, dec, v) & (np.abs(d['x']) < epaule)) | (d['bras'] & (d['ta'] < manche) & (manche > .01)) | (d['jambe'] & (d['y'] > bas))) & ~((np.abs(d['x']) < ouvert) & (d['z'] > .1) & ~d['bras'])
    am = lambda d: (np.where(d['bras'], ample*1.3*np.clip(d['ta']*3, .2, 1), ample*np.exp(-((d['y']-(taille or 1.2))/2.2)**2)), 0); p.couvre.append((bas+.35, 5.2, manche-.08)); return p.habit(nom, sel, tint, base, ep, am, it, plis)
def bas(p, tint, base='denim', long_=.985, ep=.010, ample=.008, evase=0., haut_=1.55, nom='bas', plis=.005, it=4):
    sel = lambda d: ((TORSE(d) & (d['y'] < haut_)) | (d['jambe'] & (d['tj'] < long_))); am = lambda d: (np.where(d['jambe'], ample*np.clip(d['tj']*2.5+.3, 0, 1)+evase*np.clip(d['tj']-.45, 0, 1)*1.6, ample*.4), 0); p.couvre.append(('j', long_-.05)); return p.habit(nom, sel, tint, base, ep, am, it, plis)
def ceinture(p, tint='1b1613', y0=1.30, y1=1.62, boucle='laiton'):
    p.habit('ceinture', lambda d: TORSE(d) & (d['y'] < y1) & (d['y'] > y0), tint, 'cuir', .022, None, 6, 0, .006); f = p.O[-1].data.vertices; y = min(f, key=lambda v: v.co.y).co; b = MB(p.nom+'_boucle', p.c); b.box(-.022, .022, y.y-.006, y.y+.002, y.z-.017, y.z+.017, boucle, .004); p.ajoute(b.build(), 'spine05')
def robe(p, tint, base='coton', long_=-3.6, manche=.0, v=.5, ample=.02):
    haut(p, tint, base, manche, .9, .010, .004, 5.75, .45, v, nom='robe_haut'); sel = lambda d: d['y'] > long_; am = lambda d: (ample*np.clip((1.6-d['y'])/5, 0, 1), 0); p.habit('jupe', sel, tint, base, .014, lambda d: (ample*np.clip((1.6-d['y'])/5, 0, 1), 0), 3, .006, jupe=True); p.couvre.append(('j', .0+max(0, (.4-long_)/8*.8)))
def col(p, tint, base='coton', h=.045, r=.012, ouvre=.35, nom='col'):
    """col de chemise ou de veste : anneau autour du cou, ouvert devant"""
    c = p.j('neck01', 't'); q = p.P[IT]; k = q[(np.abs(q[:, 2]-c.z) < .012) & (np.abs(q[:, 0]) < .09)]; rx = (k[:, 0].max()-k[:, 0].min())/2+r; ry = (k[:, 1].max()-k[:, 1].min())/2+r; cy = (k[:, 1].max()+k[:, 1].min())/2; G = []
    for dz, e in ((-.028, .010), (0, .004), (h*.75, .004), (h*.80, .010), (h*.30, .020), (-.022, .026)): G.append([((rx+e)*math.sin(t), cy-(ry+e)*math.cos(t)*1.0-.004*(1+math.cos(t)), c.z+dz-.018*(1+math.cos(t))/2) for t in np.linspace(ouvre, TAU_-ouvre, 30)])
    b = MB(p.nom+'_'+nom, p.c); b.grid(G, 'fabric' if 0 else 'fab_w', True); o = b.build(); o.data.materials.clear(); o.data.materials.append(tissu(nom, tint, base)); uvbox(o.data, TAILLE.get(base, .5)); p.ajoute(o, 'neck01'); return o
def capuche(p, tint, base='coton'):
    c = p.j('neck01', 't'); G = []
    for i in range(9):
        t = i/8; r = .022+.030*math.sin(math.pi*t)
        G.append([((.075+.030*math.sin(math.pi*t))*math.sin(a)*(1+.05*math.sin(3*a)), c.y+.015-(.062+.02*t)*math.cos(a)+.055*t*(1+math.cos(a+math.pi))*.5+.018, c.z-.035+.075*math.sin(math.pi*t)*(1-.55*(1+math.cos(a))/2)-.10*t*(1+math.cos(a+math.pi))*.35) for a in np.linspace(.35, TAU_-.35, 30)])
    b = MB(p.nom+'_capuche', p.c); b.grid(G, 'fab_w', True); o = b.build(); o.data.materials.clear(); o.data.materials.append(tissu('c', tint, base)); uvbox(o.data, .4); m_ = o.modifiers.new('e', 'SOLIDIFY'); m_.thickness = .008; p.ajoute(o, 'spine01'); b = MB(p.nom+'_cordons', p.c); f = lambda x: devant(p, x, c.z-.10)-.006; [b.tube([(s*.030, devant(p, s*.03, c.z-.045)-.010, c.z-.045), (s*.034, f(s*.034), c.z-.10), (s*.032, devant(p, s*.032, c.z-.17)-.006, c.z-.17)], .0028, 'p_white', 6) for s in (1, -1)]; p.ajoute(b.build(), 'spine01')
def devant(p, x, z, arr=False):
    """y de la surface habillée devant (ou derrière) au point x,z"""
    best = None
    for o in p.O:
        if o.name.split('_', 1)[-1].startswith(('haut', 'bas', 'veste', 'robe', 'gilet', 'chemise', 'peau')) or 'haut' in o.name:
            h = BVH(o).ray_cast(Vector((x, 2 if arr else -2, z)), Vector((0, -1 if arr else 1, 0)))
            if h[0] is not None: best = h[0].y if best is None else (max if arr else min)(best, h[0].y)
    return best if best is not None else (.1 if arr else -.1)
_b = {}
def BVH(o):
    k = (o.name, len(o.data.vertices))
    if k not in _b: _b[k] = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons])
    return _b[k]
def motif(p, img_, cell, grid_, x0, x1, z0, z1, os_='spine02', arr=False, mat_=None, nx=8, nz=8, off=.0025):
    G = [[(x0+(x1-x0)*i/nx, devant(p, x0+(x1-x0)*i/nx, z0+(z1-z0)*k/nz, arr)+(off if arr else -off), z0+(z1-z0)*k/nz) for i in range(nx+1)] for k in range(nz+1)]; gx, gy = grid_; a, r = cell % gx, cell//gx; F, U = [], []
    for k in range(nz):
        for i in range(nx): F.append((k*(nx+1)+i, k*(nx+1)+i+1, (k+1)*(nx+1)+i+1, (k+1)*(nx+1)+i)); u = lambda i, k: ((a+(1-i/nx if arr else i/nx))/gx, 1-(r+1-k/nz)/gy); U.append([u(i, k), u(i+1, k), u(i+1, k+1), u(i, k+1)])
    o = objet(p.nom+'_motif', np.array([q for r_ in G for q in r_]), np.array(F), [mat_ or hmat('motif_'+img_, img_, None, .8, alpha=img_.endswith('png'))], None, U, True, p.c); return p.ajoute(o, os_)
def boutons(p, z0, z1, n, x=0., c='p_white', r=.0055, os_='spine02'): b = MB(p.nom+'_boutons', p.c); [b.push(M=Matrix.Translation((x, devant(p, x, z0+(z1-z0)*i/(n-1))-.001, z0+(z1-z0)*i/(n-1))) @ Matrix.Rotation(math.pi/2, 4, 'X')) and (b.cyl(0, 0, 0, .004, r, c, 12), b.pop()) for i in range(n)]; p.ajoute(b.build(), os_)
def cravate(p, tint): c = p.j('neck01', 't'); b = MB(p.nom+'_cravate', p.c); zs = np.linspace(c.z-.052, c.z-.40, 12); G = [[(s*w, devant(p, s*w*.6, z)-.006-(.004 if s == 0 else 0), z) for s in (-1, 0, 1)] for z, w in zip(zs, [.018, .012, .013, .015, .018, .021, .024, .027, .030, .033, .028, .001])]; b.grid(G, 'fab_w', True); o = b.build(); o.data.materials.clear(); o.data.materials.append(tissu('c', tint, 'costume')); uvbox(o.data, .27); p.ajoute(o, 'spine02')
def veste(p, tint, base='costume', bas=-.2, ouvert=.38, ep=.022, ample=.012, revers=True, manche=.96, nom='veste', col_=True):
    haut(p, tint, base, manche, bas, ep, ample, 5.85, .55, 0, ouvert, nom, .004, 6); 
    if col_: col(p, tint, base, .012, .016, .62, 'col_veste')
def chaussures(p, tint='f0f0ee', semelle='p_white', st='basket', base='cuir'):
    for sd, c in ((1, 'L'), (-1, 'R')):
        q = p.P[FB_v()]; f = q[(q[:, 2] < q[:, 2].min()+.085) & (np.sign(q[:, 0]) == sd)]; an, to = p.j('foot.'+c), Vector(p.P[SK['os']['toe2-1.'+c]['t']].mean(0)); a = Vector((to.x-an.x, to.y-an.y, 0)).normalized(); e = Vector((-a.y, a.x, 0)); R = f-np.array(an); u = R@np.array(a); w = R@np.array(e); z0 = f[:, 2].min(); u0, u1 = u.min()-.008, u.max()+.012; L = u1-u0; b = MB(f'{p.nom}_chaussure_{c}', p.c); O = np.array((an.x, an.y, 0)); T_ = np.linspace(0, 1, 15); hs = PC([0, .12, .30, .48, .68, .88, 1], dict(basket=[.070, .092, .098, .082, .058, .045, .022], botte=[.075, .10, .11, .095, .066, .055, .028], ville=[.062, .080, .085, .070, .046, .034, .014])[st]); larg = []
        for t in T_: k = np.abs(u-(u0+t*L)) < .022; ww = w[k] if k.sum() > 3 else np.array([-.03, .03]); larg.append((ww.min()-.006, ww.max()+.006))
        ro = lambda t: (max(.02, 1-abs((.10-t)/.10)**2.2))**.5 if t < .10 else (max(.02, 1-((t-.80)/.20)**2.2))**.5 if t > .80 else 1.; G, D1, D2 = [], [], []; hsol = .030 if st != 'ville' else .018
        pt = lambda t, wv, z: tuple(O+np.array(a)*(u0+t*L)+np.array(e)*wv+np.array((0, 0, z0-hsol+z)))
        for t, (lo, hi) in zip(T_, larg): m_, h = (lo+hi)/2, float(hs(t))+hsol; r = (hi-lo)/2*ro(t); G.append([pt(t, m_+r*math.copysign(abs(math.cos(v))**.62, math.cos(v))*(1 if math.sin(v) < .75 else .98), hsol*.7+(h-hsol*.7)*abs(math.sin(v))**.72) for v in np.linspace(0, math.pi, 15)]); rs = r+.006; D1.append([pt(t, m_-rs, 0), pt(t, m_-rs-.002, hsol*.55), pt(t, m_-rs+.001, hsol*1.05)]); D2.append([pt(t, m_+rs, 0), pt(t, m_+rs+.002, hsol*.55), pt(t, m_+rs-.001, hsol*1.05)])
        b.grid(G, 'cuir_black', True); b.grid(D1, semelle, True); b.grid([r[::-1] for r in D2], semelle, True); b.grid([[x[0], y[0]] for x, y in zip(D1, D2)], 'rubber', False); b.face([*D1[0], *D2[0][::-1]], semelle); b.face([*D1[-1][::-1], *D2[-1]][::-1], semelle); b.grid([[x[2], y[2]] for x, y in zip(D1, D2)], semelle)
        # tige : anneau de cheville
        zt = {'basket': .125, 'botte': .30, 'ville': .100}[st]; kn = p.j('lowerleg01.'+c); rr = []
        for z in np.linspace(.055, zt, 4 if st != 'botte' else 9):
            zz = z0+z; tt = np.clip((zz-an.z)/(kn.z-an.z), 0, 1); ax = np.array((an.x+(kn.x-an.x)*tt, an.y+(kn.y-an.y)*tt)); w_ = q[(np.sign(q[:, 0]) == sd) & (np.linalg.norm(q[:, :2]-ax, axis=1) < (.085 if z < .1 else .11))]; tol = .014
            while True:
                k = w_[np.abs(w_[:, 2]-zz) < tol]
                if len(k) >= 10: break
                tol *= 1.4
            cc = (k.min(0)+k.max(0))/2; rx, ry = (k[:, 0].max()-k[:, 0].min())/2, (k[:, 1].max()-k[:, 1].min())/2; m2 = .010 if st != 'botte' else .014; rr.append([(cc[0]+(rx+m2)*math.cos(v), cc[1]+(ry+m2)*math.sin(v), zz) for v in np.linspace(0, TAU_, 25)[:-1]])
        b.grid(rr+[[(x*.97+cc[0]*.03, y*.97+cc[1]*.03, z-.004) for x, y, z in rr[-1]]], 'cuir_black', True, True)
        if st != 'ville': [b.tube([pt(t, m_l-.020, float(hs(t))+hsol+.001), pt(t, m_l, float(hs(t))+hsol+.006), pt(t, m_l+.020, float(hs(t))+hsol+.001)], .0024, 'p_white' if st == 'basket' else 'p_black', 6) for t, m_l in [(t, (larg[int(t*14)][0]+larg[int(t*14)][1])/2) for t in (.40, .46, .52, .58, .64)]]
        o = b.build(); [o.data.materials.__setitem__(i, tissu('ch', tint, base)) for i, m_ in enumerate(o.data.materials) if m_.name.startswith('cuir_black')]; p.ajoute(o, 'foot.'+c); p.sol = z0-hsol
    p.couvre.append('pieds')
# ------------------------------------------------ accessoires de tête
def crane_(p): P = p.P[FB_v()]; top = P[:, 2].max(); h = P[P[:, 2] > top-.115]; return Vector(((h[:, 0].min()+h[:, 0].max())/2, (h[:, 1].min()+h[:, 1].max())/2, top)), (h[h[:, 2] > top-.10][:, 0].max()-h[h[:, 2] > top-.10][:, 0].min())/2, (h[:, 1].max()-h[:, 1].min())/2
def casquette(p, mt='p_black', st='baseball', logo=None, inverse=False):
    mt = {'p_black': 'fab_k', 'p_red': 'fab_r', 'p_blue': 'fab_b', 'p_green': 'fab_g', 'c_nuit': 'nuit'}.get(mt, mt) if st in ('baseball', 'bonnet', 'police') else mt
    c, rx, ry = crane_(p); b = MB(p.nom+'_couvrechef', p.c); rx += .008; ry += .008; z = c.z-.085; hh = .096; s = -1 if inverse else 1; dome = lambda k0, e=1.: [[(c.x+rx*e*math.cos(a)*math.cos(v)**.55 if math.cos(v) > 0 else c.x, c.y+ry*e*math.sin(a)*max(0, math.cos(v))**.55, z+hh*math.sin(v)*k0) for a in [TAU_*i/36 for i in range(36)]] for v in np.linspace(0, math.pi/2-.02, 10)]
    if st == 'baseball': b.grid(dome(1), mt, True, True); b.cyl(c.x, c.y, z+hh-.002, z+hh+.006, .008, mt, 12); G = [[(c.x+(rx+.004)*math.sin(t)*(1+.05*r), c.y-s*((ry-.006)*math.cos(t)+.078*r*max(0, math.cos(t*1.08))**.5), z+.010-.020*r*(1-.6*math.sin(t)**2)-.012*math.sin(t)**2) for t in np.linspace(-1.12, 1.12, 21)] for r in np.linspace(0, 1, 7)]; b.grid(G, mt, True); b.grid([[(x, y, q-.004) for x, y, q in r] for r in G][::-1], mt, True); logo and (b.push(c.x, c.y-s*(ry+.004), z+.045, 0 if s > 0 else 180), b.text(logo, 0, 0, 0, .035, 'p_white', .004), b.pop())
    elif st == 'bonnet': b.grid([[(x, y, q+(.0)) for x, y, q in r] for r in dome(1.12, 1.03)], mt, True, True); [b.grid([[(c.x+(rx+e)*math.cos(a), c.y+(ry+e)*math.sin(a), z+h) for a in [TAU_*i/36 for i in range(36)]] for e, h in ((.004, -.012), (.013, -.008), (.014, .025), (.005, .030))], mt, True, True)]
    elif st == 'police': b.grid(dome(.55), mt, True, True); b.grid([[(c.x+(rx+e)*math.cos(a), c.y+(ry+e)*math.sin(a)-.008*(h > .04), z+h+.018*(h > .04)*max(0, -math.sin(a))) for a in [TAU_*i/36 for i in range(36)]] for e, h in ((.002, 0), (.003, .035), (.030, .070), (.028, .078), (-.05, .090), (-rx+.001, .092))], mt, True, True); G = [[(c.x+(rx+.004)*math.sin(t), c.y-((ry-.004)*math.cos(t)+.052*r*max(0, math.cos(t*1.1))**.6), z+.006-.028*r) for t in np.linspace(-1.05, 1.05, 19)] for r in np.linspace(0, 1, 5)]; b.grid(G, 'plastic_k', True); b.push(c.x, c.y-ry-.022, z+.060); b.soft(-.018, .018, -.004, .004, -.018, .020, 'laiton', .8, 8); b.pop(); b.grid([[(c.x+(rx+.0045)*math.cos(a), c.y+(ry+.0045)*math.sin(a), z+h) for a in [TAU_*i/36 for i in range(36)]] for h in (.004, .020)], 'p_black', True, True)
    elif st in ('chantier', 'militaire'):
        k = 1.10; b.grid([[(c.x+(x-c.x)*k, c.y+(y-c.y)*k, q*1.0+.010) for x, y, q in r] for r in dome(1.06)], mt, True, True); b.grid([[(c.x+(rx*k+e)*math.cos(a), c.y+(ry*k+e*(1.6 if math.sin(a) < 0 and st == 'chantier' else 1))*math.sin(a), z+.010-h-(.030*max(0, abs(math.cos(a))-.3) if st == 'militaire' else 0)) for a in [TAU_*i/36 for i in range(36)]] for e, h in ((0, 0), (.018 if st == 'chantier' else .004, .004), (.018 if st == 'chantier' else .004, .010 if st == 'chantier' else .030))], mt, True, True); st == 'chantier' and [b.box(c.x+x-.006, c.x+x+.006, c.y-ry*.7, c.y+ry*.7, z+hh*1.02, z+hh*1.13, mt, .004) for x in (-.03, 0, .03)]
    elif st == 'cowboy': b.grid(dome(1.15), mt, True, True); b.grid([[(c.x+(rx+e*1.0)*math.cos(a), c.y+(ry+e*.85)*math.sin(a), z+.004+.050*(e/.085)**1.6*abs(math.cos(a))**2-.010*(e/.085)*abs(math.sin(a))) for a in [TAU_*i/40 for i in range(40)]] for e in (0, .02, .045, .07, .085)], mt, True, True); b.grid([[(c.x+(rx+.003)*math.cos(a), c.y+(ry+.003)*math.sin(a), z+h) for a in [TAU_*i/36 for i in range(36)]] for h in (.004, .024)], 'cuir_black', True, True)
    p.ajoute(b.build(), 'head')
def lunettes(p, verre='glass_car', mont='p_black', st='soleil'):
    l, r = [p.P[np.unique(F0[grp(g)])].mean(0) for g in ('helper-l-eye', 'helper-r-eye')]; b = MB(p.nom+'_lunettes', p.c); nz = p.P[FB_v()]; k = nz[(np.abs(nz[:, 0]) < .012) & (np.abs(nz[:, 2]-l[2]) < .012)][:, 1].min(); y = min(k-.004, l[1]-.026); w, h = (.027, .021) if st != 'ronde' else (.022, .022); ex = 1.0 if st == 'ronde' else .62; ring = lambda c, e, yy: [(c[0]+math.copysign(abs(math.cos(t))**ex, math.cos(t))*(w+e), yy+.010*(abs(c[0]+math.cos(t)*w)/.06)**2, c[2]+.001+math.copysign(abs(math.sin(t))**ex, math.sin(t))*(h+e)) for t in [TAU_*i/28 for i in range(28)]]
    for c in (l, r): b.face(ring(c, 0, y), verre); b.grid([ring(c, -.0005, y-.002), ring(c, .003, y-.002), ring(c, .003, y+.002), ring(c, -.0005, y+.002)], mont, True, True); s = 1 if c[0] > 0 else -1; ea = nz[(np.sign(nz[:, 0]) == s) & (np.abs(nz[:, 2]-l[2]) < .02) & (nz[:, 1] > l[1]+.03) & (nz[:, 1] < l[1]+.08)]; x1 = np.abs(ea[:, 0]).max()+.003; b.tube([(c[0]+s*(w+.002), y+.010, l[2]+.008), (s*x1, l[1]+.035, l[2]+.010), (s*(x1+.001), l[1]+.085, l[2]+.004), (s*(x1-.002), l[1]+.100, l[2]-.018)], .0022, mont, 6)
    b.tube([(r[0]+w, y+.001, l[2]+.006), (0, y-.003, l[2]+.009), (l[0]-w, y+.001, l[2]+.006)], .0022, mont, 6); p.ajoute(b.build(), 'head')
def chaine(p, mt='or', r=.0032, bas_=.15, pend=True):
    c = p.j('neck01', 't'); b = MB(p.nom+'_chaine', p.c); pts = []
    for t in np.linspace(0, TAU_, 41): x = .072*math.sin(t); f = (1+math.cos(t))/2; z = c.z-.010-bas_*f**1.5; pts.append((x*(1-.15*f), (devant(p, x*.85, z)-.005) if f > .25 else (c.y+.02-.060*math.cos(t)), z))
    b.tube(pts, r, mt, 7); pend and b.push(M=Matrix.Translation(Vector(pts[0])+Vector((0, -.003, -.022))) @ Matrix.Rotation(math.pi/2, 4, 'X')) and (b.cyl(0, 0, -.002, .004, .018, mt, 20), b.pop()); p.ajoute(b.build(), 'spine01')
def montre(p, mt='or', c='L'): w, e = p.j('wrist.'+c), p.j('lowerarm02.'+c); d = (w-e).normalized(); m_ = w-d*.030; q = p.P[FB_v()]; k = q[np.abs((q-np.array(m_))@np.array(d)) < .010]; k = k[np.linalg.norm(k-np.array(m_), axis=1) < .06]; r = np.linalg.norm(k-k.mean(0), axis=1).mean()+.005; b = MB(p.nom+'_montre', p.c); b.push(M=Matrix.Translation(Vector(k.mean(0))) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); b.grid([[(r*math.cos(t), r*math.sin(t), z) for t in [TAU_*i/24 for i in range(24)]] for z in (-.009, .009)], mt, True, True); b.push(M=Matrix.Rotation(math.pi/2, 4, 'Y')); b.cyl(0, 0, r, r+.007, .019, mt, 20); b.cyl(0, 0, r+.007, r+.0075, .016, 'glass_car', 20); b.pop(); b.pop(); p.ajoute(b.build(), 'lowerarm02.'+c)
def gilet(p, tint='23272c', base='toile', poches=True, texte=None, bandes=None, ep=.030):
    haut(p, tint, base, 0., 1.35, ep, .004, 5.55, .40, 0, 0, 'gilet', .002, 8, 1.75); z0, z1 = p.P[IT][:, 2].min(), p.j('neck01').z; b = MB(p.nom+'_poches', p.c); zc = p.j('spine03').z
    if poches: [b.push(x, devant(p, x, zc-.02+dz)-.018, zc-.05+dz) and (b.box(-.030, .030, -.020, .018, 0, .085, 'p_black', .008), b.box(-.031, .031, -.024, .018, .060, .090, 'p_black', .006), b.pop()) for x, dz in ((-.085, 0), (0, 0), (.085, 0))]
    if bandes: [p.habit('bande', lambda d, y=y: TORSE(d) & (d['y'] < y+.35) & (d['y'] > y) & (np.abs(d['x']) < 1.75), 'e8e8e0', 'toile', ep+.004, None, 8, 0, .004) for y in (1.9, 3.2)]
    b.v and p.ajoute(b.build(), 'spine03')
    if texte:
        for arr in (False, True): z = p.j('spine02').z+.075; b = MB(p.nom+'_texte', p.c); y = devant(p, 0, z, arr); b.push(0, y+(.005 if arr else -.005), z, 180 if arr else 0); b.text(texte, 0, 0, 0, .052, 'p_white', .003); b.pop(); p.ajoute(b.build(), 'spine02')
def holster(p, s=-1): x = p.j('upperleg01.L').x*s*1.55; z = p.j('upperleg01.L').z-.02; b = MB(p.nom+'_holster', p.c); b.push(x+s*.035, .02, z); b.box(-.018, .018, -.030, .040, -.10, .05, 'cuir_black', .008); b.box(-.012, .012, -.045, .035, .045, .085, 'p_black', .006); b.pop(); p.ajoute(b.build(), 'root')
def sac(p, mt='p_black'): z = p.j('spine02').z; y = devant(p, 0, z, True); b = MB(p.nom+'_sac', p.c); b.soft(-.15, .15, y-.005, y+.15, z-.22, z+.17, mt, .45, 12); b.soft(-.11, .11, y+.12, y+.18, z-.20, z-.02, mt, .4, 9); [b.tube([(s*.09, y+.01, z+.12)]+[(s*.095, devant(p, s*.095, zz)-.008, zz) for zz in (z+.13, z+.05, z-.05)]+[(s*.15, 0, z-.14), (s*.12, y, z-.16)], .012, mt, 6) for s in (1, -1)]; p.ajoute(b.build(), 'spine02')
