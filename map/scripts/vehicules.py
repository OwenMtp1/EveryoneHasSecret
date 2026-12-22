"""Gamme de véhicules originaux. Avant vers +x, posé sur z=0. Roues = objets séparés (prêtes à tourner).
python3 vehicules.py -> modeles/vehicules.blend + export/vehicules.glb"""
from props2 import *
from scipy.interpolate import PchipInterpolator as PC
from mathutils.bvhtree import BVHTree
_SZ = __import__('json').load(open(os.path.join(TEX, 'tailles.json')))
for _d in D.values():
    if _d['tex'] in _SZ: _d['size'] = _SZ[_d['tex']]
for k, c in dict(rouge='9a1414', blanc='e6e7e5', noir='0c0d0f', argent='a3a8ac', gris='4a4e53', bleu='17386e', cyan='1f7f98', vert='1f4a34', anis='7fae1e', jaune='dba510', orange='cf5312', violet='43225f', rose='c23a78', bordeaux='4d1018', beige='b8a888', marron='4b3222', creme='d9cfb4', turquoise='3f9c94', bronze='7c5a34', nuit='121a33').items(): m('c_'+k, tint=c, rough=.24)
for k, c in dict(armee='4c5334', sable='9c8a63', armee_f='2e3322', marine='46505a').items(): m('mat_'+k, 'painted', c, 2.5)
m('bache', 'fabric', '4a4f35', .5); m('plast', tint='17181a', rough=.55); m('verre', tint='0c1114', rough=.03); m('phare', tint='aab6be', rough=.04, emit=.12); m('phare_n', tint='30363b', rough=.05); m('feu', tint='b0100c', rough=.08, emit=.35); m('orange', tint='e07a12', rough=.1, emit=.2); m('carbone', tint='121315', rough=.3); m('inox', tint='b9bdc0', rough=.2, metal=1); m('jante', tint='8f9498', rough=.25, metal=1); m('jante_n', tint='1b1c1e', rough=.3, metal=.8); m('disque', tint='6d7276', rough=.3, metal=1); m('gyro_b', tint='2d6bff', rough=.1, emit=3.); m('gyro_r', tint='ff2318', rough=.1, emit=3.)
import carrosse
_mat = lib.mat
def _mat2(n):
    M = _mat(n)
    if n.startswith('c_') and not M.get('ok'): M['ok'] = 1; I = M.node_tree.nodes['Principled BSDF'].inputs; I['Coat Weight'].default_value = 1; I['Coat Roughness'].default_value = .03; I['Metallic'].default_value = .3
    return M
lib.mat = _mat2
ROUES = {}
def roue(style, r, w):
    """roue centrée, axe y, face extérieure vers -y"""
    k = f'roue_{style}_{int(r*100)}_{int(w*100)}'
    if k in ROUES: return ROUES[k]
    b = MB(k); jr = r*(.70 if style in ('sport', 'super', 'dix', 'turbine') else .58 if style in ('tout', 'camion', 'armee') else .63); h = w/2; N = 40; R = lambda rr, y: [(rr*C_(TAU*i/N)[0], y, rr*C_(TAU*i/N)[1]) for i in range(N)]
    prof = [(jr, h), (jr+.02, h), (r-.018, h*.98), (r, h*.72), (r, h*.25), (r-.006, h*.22), (r-.006, h*.10), (r, h*.07), (r, -h*.07), (r-.006, -h*.10), (r-.006, -h*.22), (r, -h*.25), (r, -h*.72), (r-.018, -h*.98), (jr+.02, -h), (jr, -h*.97)]; b.grid([R(*q) for q in prof], 'rubber', True, True)
    if style in ('tout', 'armee', 'camion'): [b.box(*sorted((x-.0, x+.0001)), 0, 1e-4, 0, 1e-4, 'rubber') for x in ()]; [b.push(M=Matrix.Rotation(TAU*i/22, 4, 'Y')) and (b.box(-.028, .028, *sorted((s*h*.15, s*h*1.02)), r-.012, r+.012, 'rubber', .004), b.pop()) for i in range(22) for s in (1, -1)]
    met = {'super': 'jante_n', 'steel': 'p_black', 'armee': 'mat_armee', 'turbine': 'jante', 'noire': 'jante_n'}.get(style, 'jante'); b.grid([R(jr, -h*.97), R(jr-.012, -h*.9), R(jr-.025, -h*.5), R(jr-.03, h)], met, True, True); b.face(R(jr-.03, h*.6)[::-1], 'plast'); b.grid([R(jr*.80, -h*.15), R(jr*.35, -h*.15)], 'disque', True, True); b.box(-jr*.1, jr*.32, -h*.35, 0, jr*.45, jr*.82, 'gyro_r' if False else 'p_red' if style in ('super', 'sport') else 'plast', .01)
    y = -h*.72; ns = {'sport': 5, 'super': 10, 'dix': 10, 'turbine': 16, 'std': 7, 'noire': 6, 'tout': 6}.get(style, 0)
    if ns:
        dbl = style in ('sport', 'super')
        for i in range(ns):
            t = TAU*i/ns
            for o in ((-.10, .10) if dbl and style == 'sport' else (0,)):
                e1, e2 = Vector((math.cos(t+o), 0, math.sin(t+o))), Vector((math.cos(t+o*2.2+(.16 if style == 'turbine' else 0)), 0, math.sin(t+o*2.2+(.16 if style == 'turbine' else 0)))); n = Vector((-math.sin(t), 0, math.cos(t))); wd = jr*{5: .085, 7: .11, 10: .055, 16: .04, 6: .13}[ns]; a, c = e1*jr*.16, e2*(jr-.008); Y = Vector((0, 1, 0)); f = [a-n*wd*.8+Y*(y+.012), c-n*wd+Y*(y-.0), c+n*wd+Y*(y-.0), a+n*wd*.8+Y*(y+.012)]; g = [p+Y*.03 for p in f]; b.face(f, met); [b.face([f[j], g[j], g[(j+1) % 4], f[(j+1) % 4]], met) for j in range(4)]
        b.cyl(0, 0, y-.004, y+.05, jr*.19, met, 18, axis='y'); b.cyl(0, 0, y-.012, y, jr*.09, 'inox', 14, axis='y')
    else:
        b.grid([R(jr-.02, y+.03), R(jr*.72, y+.005), R(jr*.5, y+.05), R(jr*.28, y+.02), R(jr*.2, y-.02), R(.001, y-.022)], met, True, True); [b.cyl(jr*.36*C_(TAU*i/8)[0], jr*.36*C_(TAU*i/8)[1], y-.004, y+.05, .012, 'inox', 6, axis='y') for i in range(8)]; [b.cyl(jr*.62*C_(TAU*i/8)[0], jr*.62*C_(TAU*i/8)[1], y+.004, y+.012, jr*.085, 'void', 10, axis='y') for i in range(8)]
    o = b.build(); bpy.context.scene.collection.objects.unlink(o); ROUES[k] = o.data; o.data.name = k; return o.data
class Auto:
    def __init__(s, nom): s.b = MB(nom); s.nom, s.roues, s.T, s.fen, s.cab, s.peint = nom, [], None, [], None, None
    def corps(s, L, W, top, bot, c, wf=.72, wr=.78, nf=.28, nr=.18, sec='rond', whe=(), arche=.075, flare=.03, crease=.012, dens=1):
        """caisse loftée ; L,W demi-dimensions ; top/bot = [(t,z)] t de -1 à 1"""
        s.peint = s.peint or c; b = s.b; tx = PC([q[0]*L for q in top], [q[1] for q in top]); bx = PC([q[0]*L for q in bot], [q[1] for q in bot]); s.top, s.L, s.W = tx, L, W
        P = np.linspace(0, 1, 10); SY, SZ = dict(rond=([.90, .97, 1, 1, .995, .975, .93, .80, .42, 0], [0, .07, .22, .45, .66, .82, .93, .985, 1.0, 1.01]), tendu=([.88, .96, .985, 1, .985, .97, .95, .86, .45, 0], [0, .08, .24, .50, .72, .86, .95, .99, 1.0, 1.008]), carre=([.93, .985, 1, 1, 1, .995, .985, .93, .5, 0], [0, .04, .12, .4, .68, .88, .955, .992, 1.0, 1.004]), van=([.92, .985, 1, 1, .99, .965, .935, .84, .45, 0], [0, .04, .12, .30, .52, .76, .90, .975, 1., 1.006]))[sec]; sy, sz = PC(P, SY), PC(P, SZ); ps = np.concatenate([np.linspace(0, .8, 26), np.linspace(.82, 1, 7)])
        wd = lambda x: (1-(1-wf)*max(0, (x-(L-nf*L))/(nf*L))**2.4) if x > 0 else (1-(1-wr)*max(0, (-x-(L-nr*L))/(nr*L))**2.4)
        xs = sorted({*[round(-L*math.cos(math.pi*i/(90*dens)), 4) for i in range(int(90*dens)+1)], *[round(wx+(wr_+arche)*q, 4) for wx, wr_, wz in whe for q in np.linspace(-1.02, 1.02, 21)]}); xs = [x for x in xs if -L <= x <= L]; G = []
        for x in xs:
            zb, zt = float(bx(x)), float(tx(x)); h = []
            for p in ps:
                z = zb+(zt-zb)*float(sz(p)); fl = sum(math.exp(-((x-wx)/(wr_*1.25))**2) for wx, wr_, wz in whe)*flare*math.exp(-((p-.42)/.24)**2); y = W*wd(x)*float(sy(p))+fl-crease*math.exp(-((p-.36)/.05)**2)*(1-min(1, sum(math.exp(-((x-wx)/(wr_*1.5))**2) for wx, wr_, wz in whe)))
                for wx, wr_, wz in whe:
                    R = wr_+arche; d2 = R*R-(x-wx)**2
                    if d2 > 0 and y > .5*W and z < wz+math.sqrt(d2): z = wz+math.sqrt(d2)+p*.004
                h.append((y, z))
            G.append([(x, y, z) for y, z in h]+[(x, -y, z) for y, z in h[-2::-1]])
        b.grid(G, c, True, True); b.face(G[-1], c); b.face(G[0][::-1], c); s.maj()
        for wx, wr_, wz in whe:
            for sd in (1, -1): b.grid([[(wx+(wr_+arche-.002)*math.cos(t), sd*yy, wz+(wr_+arche-.002)*math.sin(t)) for t in np.linspace(-.25, math.pi+.25, 18)] for yy in (W*.985, W*.45)], 'plast')
        return s
    def maj(s): s.T = BVHTree.FromPolygons([Vector(v) for v in s.b.v], s.b.f)
    def vis(s, vue, u, v, o=.004):
        """projette un point 2D sur la caisse : av/ar (y,z), g/d (x,z), h (x,y)"""
        A = {'av': ((9, u, v), (-1, 0, 0)), 'ar': ((-9, u, v), (1, 0, 0)), 'g': ((u, 9, v), (0, -1, 0)), 'd': ((u, -9, v), (0, 1, 0)), 'h': ((u, v, 9), (0, 0, -1))}[vue]; q = s.T.ray_cast(Vector(A[0]), Vector(A[1])); 
        if q[0] is None: return None
        n = q[1] if q[1].dot(Vector(A[1])) < 0 else -q[1]; return q[0]+n*o
    def patch(s, vue, q, mt, o=.004, n=8, k=4, bomb=0.):
        """quadrilatère (4 points 2D) plaqué ; bomb = bombé du verre"""
        if mt == 'verre': s.fen.append((vue, q, 0.))
        if mt == 'phare' and vue == 'av' and k > 1 and n > 4:
            u = lambda a, c: tuple((q[0][d]*(1-a)+q[1][d]*a)*(1-c)+(q[3][d]*(1-a)+q[2][d]*a)*c for d in (0, 1))
            for a0, a1 in ((.10, .36), (.46, .72)): s.patch(vue, [u(a0, .28), u(a1, .28), u(a1, .78), u(a0, .78)], 'led', o+.014, 4, 1)
        G = []
        for i in range(k+1):
            r = []
            for j in range(n+1): a, c = j/n, i/k; u = [(q[0][d]*(1-a)+q[1][d]*a)*(1-c)+(q[3][d]*(1-a)+q[2][d]*a)*c for d in (0, 1)]; r.append(s.vis(vue, *u, o+bomb*math.sin(math.pi*a)*math.sin(math.pi*c)))
            G.append(r)
        fl = {'av': 1, 'ar': 0, 'g': 0, 'd': 1, 'h': 1}[vue]
        for i in range(k):
            for j in range(n):
                f = [G[i][j], G[i][j+1], G[i+1][j+1], G[i+1][j]]
                if None in f or max((f[e_]-f[e_-1]).length for e_ in range(4)) > .5: continue
                nn = (f[1]-f[0]).cross(f[2]-f[0]); d_ = {'av': Vector((1, 0, 0)), 'ar': Vector((-1, 0, 0)), 'g': Vector((0, 1, 0)), 'd': Vector((0, -1, 0)), 'h': Vector((0, 0, 1))}[vue]; s.b.face(f if nn.dot(d_) > 0 else f[::-1], mt, None, True)
    def cadre(s, vue, q, mt, bord='plast', e=.012, **k):
        c = [sum(p[d] for p in q)/4 for d in (0, 1)]; s.patch(vue, [(p[0]+(e if p[0] > c[0] else -e), p[1]+(e if p[1] > c[1] else -e)) for p in q], bord, .003, k.get('n', 8), k.get('k', 4)); s.patch(vue, q, mt, k.get('o', .007), k.get('n', 8), k.get('k', 4), k.get('bomb', 0))
    def trait(s, vue, pts, w=.005, mt='rubber', o=.003):
        P = []
        for (u0, v0), (u1, v1) in zip(pts, pts[1:]): m_ = max(1, int(math.hypot(u1-u0, v1-v0)/.07)); P += [(u0+(u1-u0)*i/m_, v0+(v1-v0)*i/m_) for i in range(m_)]
        P.append(pts[-1])
        for (u0, v0), (u1, v1) in zip(P, P[1:]): l = math.hypot(u1-u0, v1-v0) or 1; a, c = -(v1-v0)/l*w/2, (u1-u0)/l*w/2; s.patch(vue, [(u0-a, v0-c), (u1-a, v1-c), (u1+a, v1+c), (u0+a, v0+c)], mt, o, 1, 1)
    def sym(s, q): return [(-p[0], p[1]) for p in q]
    def deux(s, vue, q, *a, **k): s.cadre(vue, q, *a, **k); s.cadre(vue, s.sym(q), *a, **k)
    def cotes(s, fn): fn('g'); fn('d')
    def txt(s, vue, u, v, t, h, mt):
        p = s.vis(vue, u, v, .01); a = {'d': 0, 'g': 180, 'av': 90, 'ar': -90}[vue]; s.b.push(p.x, p.y, p.z, a); s.b.text(t, 0, 0, 0, h, mt, .004); s.b.pop()
    def plaque(s, z, av=True, ar=True): n = '%02d %s %03d' % (rng.randrange(10, 99), ''.join(rng.choice('ABCDEFGHJKLMN') for _ in 'xx'), rng.randrange(100, 999)); [(lambda p, a: (s.b.push(p.x, 0, z, a), s.b.box(-.25, .25, -.014, .004, -.055, .055, 'plastic_w', .004), s.b.text(n, 0, 0, -.016, .075, 'p_black', .002), s.b.pop()))(s.vis(v, 0, z, .006), a) for v, a, ok in (('av', 90, av), ('ar', -90, ar)) if ok]
    def roue4(s, whe, style, w, W=None, jum=()):
        for i, (x, r, z) in enumerate(whe):
            me = roue(style, r, w); y = (W or s.W)-w/2-.005
            for sd in (1, -1): s.roues.append((me, Matrix.Translation((x, sd*y, z)) @ Matrix.Rotation(math.pi if sd > 0 else 0, 4, 'Z')))
            if i in jum: [s.roues.append((me, Matrix.Translation((x, sd*(y-w-.03), z)) @ Matrix.Rotation(math.pi if sd > 0 else 0, 4, 'Z'))) for sd in (1, -1)]
    def cabine(s, bx0, bx1, tx0, tx1, zt, c, serre=.17, base=.90, toit=None, portes=4, montant='rubber', lunette=True):
        """habitacle vitré (repris de la première voiture, plus fin)"""
        b, W, top = s.b, s.W, s.top; nf, ns = 8, 34; T_ = np.linspace(0, 1, 11)
        def ring(t):
            x0, x1 = bx0+(tx0-bx0)*t, bx1+(tx1-bx1)*t; w = W*(base-serre*t-.03*t*t); zz = lambda x: (float(top(max(-s.L, min(s.L, x))))-.014)*(1-t)+(zt-.045)*t; cr = .11; p = []
            for i in range(nf+1): y = -w+cr+(2*w-2*cr)*i/nf; p.append((x1+.12*(1-(y/w)**2), y, zz(x1)))
            for i in range(ns+1): x = x1-.06-(x1-x0-.12)*i/ns; p.append((x, w+.022*math.sin(math.pi*i/ns), zz(x)))
            for i in range(nf+1): y = w-cr-(2*w-2*cr)*i/nf; p.append((x0-.07*(1-(y/w)**2), y, zz(x0)))
            for i in range(ns+1): x = x0+.06+(x1-x0-.12)*i/ns; p.append((x, -w-.022*math.sin(math.pi*i/ns), zz(x)))
            return p
        G = [ring(t) for t in T_]; a1, a2, a3 = nf+1, nf+ns+2, 2*nf+ns+3; K = len(T_)-2; mil = {4: (15,), 2: (24,), 6: (13, 24), 0: ()}[portes]
        def gm(i, j):
            if i == 0: return c
            if i == K: return c
            if j < nf: return 'verre'
            if a2 <= j < a2+nf: return 'verre' if lunette else c
            k = j-a1 if a1 <= j < a1+ns else ns-1-(j-a3) if a3 <= j < a3+ns else -1
            if k < 0: return c
            if k < 1 or k >= ns-2: return c
            return montant if k in mil or k in (1, ns-3) or i in (1, K-1) else 'verre'
        b.grid(G, gm, True, True); tp = G[-1]; cx = (tx0+tx1)/2; b.grid([[(cx+(p[0]-cx)*k, p[1]*k, zt-.045+.05*(1-k**4)) for p in tp] for k in (1, .97, .9, .72, .4, .01)], toit or c, True, True); s.ctop = (tx0, tx1, zt); s.cb = (bx0, bx1)
    def retro(s, x, z, c, W=None): [(s.b.soft(x-.10, x+.08, *sorted((sd*((W or s.W)+.02), sd*((W or s.W)+.21))), z, z+.13, c, .55, 8), s.b.box(x-.02, x+.02, *sorted((sd*((W or s.W)-.12), sd*((W or s.W)+.05))), z+.01, z+.045, 'plast'), s.b.box(x-.108, x-.098, *sorted((sd*((W or s.W)+.045), sd*((W or s.W)+.19))), z+.025, z+.11, 'mirror')) for sd in (1, -1)]
    def finir(s, coll=None):
        o = s.b.build(); o['type'] = 'vehicule'; s.objs = [o]; bpy.context.scene.collection.objects.unlink(o) if coll else None; coll and coll.objects.link(o)
        for i, (me, M) in enumerate(s.roues): r = bpy.data.objects.new(f'{s.nom}_roue{i}', me); (coll or bpy.context.scene.collection).objects.link(r); r.parent = o; r.matrix_local = M; s.objs.append(r)
        if s.cab: import carrosse; s.objs += carrosse.finition(s, o, coll or bpy.context.scene.collection)
        elif getattr(s, 'assise', None): o['siege'] = list(s.assise); o['flanc'] = .45
        return o
# ---------------------------------------------------------------- voitures
FORMES = dict(
    berline=dict(top=[(-1, .66), (-.97, .88), (-.82, .97), (-.5, .97), (.36, .95), (.72, .87), (.93, .77), (1, .60)], cab=(-.80, .44, -.42, .03), H=1.45), compacte=dict(top=[(-1, .70), (-.97, .95), (-.8, 1.0), (.42, .98), (.76, .90), (.94, .80), (1, .62)], cab=(-.975, .52, -.72, .08), H=1.50), break_=dict(top=[(-1, .68), (-.97, .92), (-.8, .98), (.38, .96), (.74, .88), (.94, .78), (1, .60)], cab=(-.985, .46, -.86, .06), H=1.48),
    coupe=dict(top=[(-1, .72), (-.97, .92), (-.8, .97), (-.4, .95), (.30, .91), (.72, .84), (.94, .73), (1, .56)], cab=(-.88, .36, -.34, -.02), H=1.34), muscle=dict(top=[(-1, .74), (-.985, .95), (-.8, 1.0), (-.4, .97), (.24, .95), (.80, .93), (.965, .86), (1, .64)], cab=(-.80, .26, -.36, -.08), H=1.36), super=dict(top=[(-1, .72), (-.98, .90), (-.75, .95), (-.35, .92), (.25, .84), (.62, .70), (.90, .55), (1, .40)], cab=(-.70, .52, -.20, .10), H=1.15), gt=dict(top=[(-1, .72), (-.97, .90), (-.8, .95), (-.4, .92), (.20, .88), (.70, .81), (.93, .69), (1, .50)], cab=(-.90, .24, -.30, -.10), H=1.27),
    suv=dict(top=[(-1, .82), (-.98, 1.05), (-.8, 1.10), (.36, 1.09), (.76, 1.05), (.95, .95), (1, .72)], cab=(-.975, .46, -.84, .10), H=1.76), tt=dict(top=[(-1, .86), (-.99, 1.10), (.38, 1.10), (.92, 1.07), (.99, 1.0), (1, .8)], cab=(-.985, .40, -.93, .24), H=1.90), pickup=dict(top=[(-1, .86), (-.99, 1.08), (-.2, 1.09), (.30, 1.10), (.82, 1.07), (.96, .98), (1, .74)], cab=(-.12, .42, -.04, .12), H=1.82), mono=dict(top=[(-1, .74), (-.98, 1.0), (-.6, 1.04), (.52, 1.02), (.82, .90), (.96, .78), (1, .60)], cab=(-.985, .72, -.88, .18), H=1.72), retro=dict(top=[(-1, .60), (-.97, .80), (-.85, .90), (-.5, .95), (.34, .95), (.86, .92), (.98, .82), (1, .62)], cab=(-.72, .36, -.44, .02), H=1.44), roadster=dict(top=[(-1, .68), (-.97, .86), (-.75, .92), (-.45, .90), (.20, .86), (.70, .79), (.93, .68), (1, .50)], cab=None, H=1.2))
def voiture(nom, forme, c='c_rouge', L=2.25, W=.90, r=.33, jante='std', lw=.215, gc=.17, phare='oeil', cal='large', feu='rect', portes=4, H=None, aileron=0, bandes=None, toit=None, prise=0, sec=None, plast=False, barres=False, police=None, taxi=False, pare=False, echap=2, wf=None, dz=0., extra=None, larg=0, bas=0):
    F = FORMES[forme]; A = Auto(nom); sport = forme in ('super', 'gt', 'coupe', 'muscle', 'roadster'); dx = dict(super=(.60, -.60), gt=(.62, -.60), muscle=(.62, -.60), coupe=(.61, -.61), pickup=(.63, -.62), tt=(.62, -.60)).get(forme, (.62, -.62)); whe = [(dx[0]*L, r, r), (dx[1]*L, r, r)]; top = [(t, z+dz) for t, z in F['top']]; zf = top[-1][1]
    A.corps(L, W, top, [(-1, gc+.22), (-.93, gc+.06), (-.6, gc), (.6, gc), (.92, gc+.02), (1, gc+.14)], c, wf=wf or (.70 if sport else .76), nf=.30 if sport else .22, nr=.16, sec=sec or ('carre' if forme in ('tt', 'pickup', 'retro', 'muscle') else 'tendu' if sport or forme == 'suv' else 'rond'), whe=whe, flare=(.055 if sport else .03)+larg, crease=.014, arche=.055 if sport else .085 if forme in ('suv', 'tt', 'pickup') else .065); b = A.b; h1 = zf; h0 = gc+.14; hh = (H or F['H'])+dz
    if F['cab']: q = F['cab']; A.cabine(q[0]*L, q[1]*L, q[2]*L, q[3]*L, hh, c, serre=.20 if sport else .10 if forme in ('tt', 'pickup') else .15, toit=toit, portes=portes if forme != 'break_' and forme != 'suv' and forme != 'mono' or portes == 2 else 6)
    # ----- face avant
    yl = W*.93; zt = lambda y: h1+.02
    if phare == 'oeil': A.deux('av', [(W*.42, h1-.06), (W*.92, h1-.02), (W*.94, h1+.10), (W*.52, h1+.02)], 'phare', 'phare_n', bomb=.012)
    elif phare == 'fente': A.deux('av', [(W*.40, h1-.03), (W*.95, h1+.035), (W*.95, h1+.085), (W*.42, h1+.005)], 'phare', 'phare_n', e=.02, bomb=.006)
    elif phare == 'rect': A.deux('av', [(W*.56, h1-.13), (W*.93, h1-.13), (W*.93, h1+.03), (W*.56, h1+.03)], 'phare', 'inox' if forme == 'retro' else 'plast', bomb=.012)
    elif phare == 'double': [A.deux('av', [(W*(.50+i*.23), h1-.12), (W*(.69+i*.23), h1-.12), (W*(.69+i*.23), h1+.03), (W*(.50+i*.23), h1+.03)], 'phare', 'inox', e=.012, bomb=.018, n=6) for i in (0, 1)]
    elif phare == 'rond':
        for sd in (1, -1):
            p = A.vis('av', sd*W*.70, h1-.03, 0); b.push(M=Matrix.Translation((p.x-.03, p.y, p.z)) @ Matrix.Rotation(math.pi/2, 4, 'Y')); lathe(b, [(.135, -.02), (.135, .05), (.115, .055)], 'inox', 28); lathe(b, [(.115, .045), (.08, .07), (0, .08)], 'phare', 24); b.pop()
    if cal == 'large': A.cadre('av', [(-W*.40, h0+.10), (W*.40, h0+.10), (W*.44, h1-.02), (-W*.44, h1-.02)], 'plast', 'inox', n=12); [A.trait('av', [(-W*.40, h0+.13+i*.045), (W*.40, h0+.13+i*.045)], .012, 'inox', .012) for i in range(int((h1-h0-.14)/.045))]
    elif cal == 'fine': A.cadre('av', [(-W*.40, h1-.09), (W*.40, h1-.09), (W*.42, h1-.03), (-W*.42, h1-.03)], 'plast', n=12); A.cadre('av', [(-W*.55, h0), (W*.55, h0), (W*.50, h0+.12), (-W*.50, h0+.12)], 'plast', n=12)
    elif cal == 'basse': A.cadre('av', [(-W*.36, h0-.02), (W*.36, h0-.02), (W*.44, h1-.10), (-W*.44, h1-.10)], 'carbone', n=12); A.deux('av', [(W*.52, h0-.02), (W*.90, h0+.0), (W*.90, h0+.13), (W*.56, h0+.12)], 'carbone', n=6)
    elif cal == 'croco': A.cadre('av', [(-W*.88, h1-.15), (W*.88, h1-.15), (W*.88, h1+.05), (-W*.88, h1+.05)], 'plast', 'inox', n=18); [A.trait('av', [(-W*.5, h1-.12+i*.035), (W*.5, h1-.12+i*.035)], .010, 'inox', .012) for i in range(5)]
    elif cal == 'barres': A.cadre('av', [(-W*.44, h1-.20), (W*.44, h1-.20), (W*.44, h1+.02), (-W*.44, h1+.02)], 'plast', c, n=12); [A.trait('av', [(W*(-.36+i*.12), h1-.19), (W*(-.36+i*.12), h1+.01)], .035, c, .014) for i in range(7)]
    if cal in ('large', 'croco', 'barres'): A.cadre('av', [(-W*.60, h0-.03), (W*.60, h0-.03), (W*.60, h0+.05), (-W*.60, h0+.05)], 'plast', n=12)
    A.deux('av', [(W*.68, h0+.02), (W*.84, h0+.03), (W*.84, h0+.075), (W*.68, h0+.065)], 'phare', 'plast', n=4, k=2) if cal != 'basse' else None
    # ----- arrière
    zr = top[1][1]; zb = top[0][1]
    if feu == 'rect': A.deux('ar', [(W*.50, zr-.20), (W*.93, zr-.20), (W*.93, zr-.06), (W*.54, zr-.06)], 'feu', bomb=.01); A.deux('ar', [(W*.50, zr-.23), (W*.70, zr-.23), (W*.70, zr-.205), (W*.50, zr-.205)], 'orange', n=4, k=1)
    elif feu == 'barre': A.cadre('ar', [(-W*.92, zr-.14), (W*.92, zr-.14), (W*.92, zr-.075), (-W*.92, zr-.075)], 'feu', n=22, k=2)
    elif feu == 'vertical': A.deux('ar', [(W*.76, zr-.42), (W*.93, zr-.42), (W*.93, zr-.05), (W*.76, zr-.05)], 'feu', n=3, k=8, bomb=.01)
    elif feu == 'rond':
        for sd in (1, -1):
            for u in ((.80, .54) if sport else (.76,)): p = A.vis('ar', sd*W*u, zr-.14, 0); b.push(M=Matrix.Translation((p.x+.03, p.y, p.z)) @ Matrix.Rotation(-math.pi/2, 4, 'Y')); lathe(b, [(.082, -.03), (.082, .04), (.07, .045)], 'plast', 24); lathe(b, [(.07, .04), (.045, .055), (0, .06)], 'feu', 22); b.pop()
    A.cadre('ar', [(-W*.62, gc+.16), (W*.62, gc+.16), (W*.62, gc+.27), (-W*.62, gc+.27)], 'plast', n=12); A.trait('ar', [(-W*.70, zr-.26), (W*.70, zr-.26)], .005); A.trait('ar', [(-W*.74, zr-.02), (-W*.70, zr-.26)], .005); A.trait('ar', [(W*.74, zr-.02), (W*.70, zr-.26)], .005)
    for i in range(echap): sd = (1, -1)[i % 2]; yy = sd*(W*.50-.11*(i//2)); b.push(M=Matrix.Translation((-L+.10, yy, gc+.10)) @ Matrix.Rotation(-math.pi/2, 4, 'Y')); lathe(b, [(.03, 0), (.042, 0), (.045, .13), (.036, .13), (.034, .02)], 'inox', 18); b.pop()
    # ----- côtés : portes, poignées, bas de caisse
    cb = (F['cab'][0]*L, F['cab'][1]*L) if F['cab'] else (-.45*L, .24*L); xa = cb[1]-.02 if not sport else cb[1]-.10; xb = whe[1][0]+r+.12; xb = min(xb, xa-.95); xm = (xa+xb)/2-.04; zt = lambda x: float(A.top(x))-.03; lig = [xa, xm, xb] if portes == 4 else [xa, max(xa-1.28, xb-.1)]
    if forme == 'pickup' and portes == 2: lig = [xa, F['cab'][0]*L+.12]
    if forme == 'pickup' and portes == 4: xb = F['cab'][0]*L+.10; lig = [xa, (xa+xb)/2, xb]
    def cote(v):
        for x in lig: A.trait(v, [(x+.03, gc+.13), (x, gc+.40), (x-.01, zt(x))], .006)
        A.trait(v, [(lig[0]+.03, gc+.13), (lig[-1]+.03, gc+.13)], .006)
        for x in lig[1:]: p = A.vis(v, x+.14, zt(x)-.13, .010); b.soft(p.x-.095, p.x+.095, p.y-.020, p.y+.020, p.z-.018, p.z+.018, 'plast' if plast else c if sport else 'inox', .6, 6)
        A.patch(v, [(whe[1][0]+r+.08, gc+.015), (whe[0][0]-r-.08, gc+.015), (whe[0][0]-r-.08, gc+.10), (whe[1][0]+r+.08, gc+.10)], 'plast', .010, 16, 2)
        if plast:
            for x, rr, z in whe: A.trait(v, [(x+(rr+.10)*math.cos(t), z+(rr+.10)*math.sin(t)) for t in np.linspace(.12, math.pi-.12, 15)], .07, 'plast', .012)
        if bandes == 'course' or prise > 1: A.cadre(v, [(whe[1][0]+r+.10, .55), (whe[1][0]+r+.42, .62), (whe[1][0]+r+.30, .80), (whe[1][0]+r+.08, .78)], 'carbone', n=5)
    genre = 'sport' if sport else 'luxe' if c in ('c_noir', 'c_bordeaux') else 'std'; zb_ = float(A.top(lig[0]-.4)); hz = min(gc+.36, hh-.88) if forme != 'super' else gc+.24; hz = max(hz, gc+.22); xs = max(lig[0]-.86, lig[1]+.10); th = rng.choice(['int_noir', 'int_noir', 'int_tan', 'int_gris', 'int_beige', 'int_rouge' if sport else 'int_gris']) if not police else 'int_noir'; rf = F['cab']
    A.cab = dict(xa=lig[0]-.005, xb=lig[1]+.005, z0=gc+.135, z1=hh-.075, W=W, yc=W*.95, ceint=zb_-.02, sol=gc+.05, bord=min(cb[1]-.30, xs+.66), x0=max(cb[0]+.12, whe[1][0]-.1) if forme != 'pickup' else cb[0]+.10, siege=(xs, W*.40, hz), theme=th, genre=genre, toit=(rf[2]*L, rf[3]*L, hh) if rf else None, arriere=portes == 4 or forme in ('compacte', 'break_', 'suv', 'mono'), police=police and police != 'banal', pont=(cb[0]+.10, cb[1]-.12, W*.74, hh-.25), hv=.24 if sport else .27, zar=zb_)
    A.cotes(cote); [A.trait(v, [(cb[1]-.12, zt(cb[1]-.12)+.012), (cb[0]+.16, zt(cb[0]+.16)+.012)], .016, 'inox', .006) for v in 'gd'] if F['cab'] and genre != 'std' else None; [b.tube([(cb[1]+.10, y_, float(A.top(cb[1]+.10))+.012), (cb[1]-.06, y_+.34, float(A.top(cb[1]-.06))+.085)], .007, 'plast', 5) for y_ in (.42, -.18)] if F['cab'] else None; A.retro(cb[1]-.22 if F['cab'] else cb[1]-.05, float(A.top(cb[1]-.25))+.05, c, W*.90)
    # ----- capot / coffre
    xh = cb[1]+.16; [A.trait('h', [(xh, sd*W*.70), (L*.80, sd*W*.62), (L*.93, sd*W*.42)], .006) for sd in (1, -1)]; A.trait('h', [(L*.93, -W*.42), (L*.93, W*.42)], .006)
    if F['cab'] and forme in ('berline', 'coupe', 'muscle', 'retro', 'gt'): xc = F['cab'][0]*L-.08; [A.trait('h', [(xc, sd*W*.70), (-L*.95, sd*W*.72)], .006) for sd in (1, -1)]
    if bandes in ('double', 'course'):
        for u in (.16, -.16): A.patch('h', [(cb[1]+.14, u-.10), (L*.95, u-.10), (L*.95, u+.10), (cb[1]+.14, u+.10)], 'c_blanc' if c != 'c_blanc' else 'c_bleu', .003, 14, 2)
        A.maj(); [A.patch('h', [(-L*.97, u-.10), (cb[1]*.5, u-.10), (cb[1]*.5, u+.10), (-L*.97, u+.10)], 'c_blanc' if c != 'c_blanc' else 'c_bleu', .004, 30, 2) for u in (.16, -.16)] if False else None
    if prise in (1, 2): x = L*.52; z = float(A.top(x)); b.soft(x-.34, x+.22, -.24, .24, z-.10, z+.085, c, .45, 10); b.box(x+.16, x+.225, -.17, .17, z+.005, z+.05, 'plast', .01)
    if prise == 3: [A.cadre('h', [(L*.42, sd*.18), (L*.62, sd*.18), (L*.58, sd*.42), (L*.42, sd*.42)], 'carbone', n=5) for sd in (1, -1)]
    if aileron == 1: z = float(A.top(-L*.93)); b.box(-L-.02, -L+.20, -W*.80, W*.80, z+.02, z+.05, c, .012)
    if aileron == 2: z = float(A.top(-L*.90)); [b.box(-L*.93, -L*.93+.10, sd*W*.55-.015, sd*W*.55+.015, z-.02, z+.24, 'carbone', .005) for sd in (1, -1)]; b.push(M=Matrix.Translation((-L*.93, 0, z+.25)) @ Matrix.Rotation(.10, 4, 'Y')); b.box(-.17, .17, -W*.90, W*.90, -.012, .016, 'carbone', .01); [b.box(-.19, .19, sd*W*.90-.01, sd*W*.90+.01, -.08, .07, 'carbone', .004) for sd in (1, -1)]; b.pop()
    if sport: A.patch('av', [(-W*.72, gc+.02), (W*.72, gc+.02), (W*.72, gc+.06), (-W*.72, gc+.06)], 'carbone', .03, 14, 1)
    if barres and F['cab']: [b.tube([(F['cab'][2]*L, sd*W*.66, hh-.01), (F['cab'][2]*L+.08, sd*W*.66, hh+.045), (F['cab'][3]*L-.08, sd*W*.66, hh+.045), (F['cab'][3]*L, sd*W*.66, hh-.01)], .016, 'plast', 8) for sd in (1, -1)]
    if pare: [b.tube([(L-.05, sd*.30, gc+.1), (L+.12, sd*.30, gc+.15), (L+.12, sd*.30, h1+.02), (L-.02, sd*.30, h1+.10)], .028, 'plast', 8) for sd in (1, -1)]; [b.tube([(L+.12, -W*.8, z), (L+.12, W*.8, z)], .026, 'plast', 8) for z in (gc+.25, h1-.10)]
    A.plaque(h0+.04 if cal not in ('large',) else h0+.03, True, False); A.plaque(gc+.34 if zr-gc > .6 else gc+.21, False, True); A.roue4(whe, jante, lw, W+(.012 if not sport else .03)+larg*.6)
    if forme == 'pickup': benne(A, -L+.10, F['cab'][0]*L-.12, W*.80, gc+.42, float(A.top(-L*.5)), c)
    if forme == 'roadster': interieur_ouvert(A, cb, W, c)
    if taxi: b.box(-.22, .10, -.32, .32, hh, hh+.15, 'sign_w', .03); b.push(.105, 0, 0, 90); b.text('TAXI', 0, hh+.075, 0, .12, 'p_black', .003); b.pop(); b.push(-.225, 0, 0, -90); b.text('TAXI', 0, hh+.075, 0, .12, 'p_black', .003); b.pop(); A.cotes(lambda v: [A.patch(v, [(-1.1+i*.12+(j % 2)*.06, .62+dz+j*.055), (-1.04+i*.12+(j % 2)*.06, .62+dz+j*.055), (-1.04+i*.12+(j % 2)*.06, .675+dz+j*.055), (-1.1+i*.12+(j % 2)*.06, .675+dz+j*.055)], 'p_black', .005, 1, 1) for i in range(18) for j in range(2)])
    if police: livree(A, police, whe, r, gc, hh, F, L, W, dz)
    if extra: extra(A)
    return A
def benne(A, x0, x1, w, z0, z1, c):
    b = A.b; b.box(x0, x1, -w, w, z1+.004, z1+.010, 'plast'); b.box(x0, x1, -w, w, z1+.01, z1+.012, 'plast'); [b.box(x0-.02, x1+.02, *sorted((s*w, s*(w+.07))), z1-.02, z1+.05, 'plast', .015) for s in (1, -1)]
    # ridelles rehaussées : la benne se lit de l'extérieur
    [b.box(x0-.02, x1+.02, *sorted((s*(w+.0), s*(w+.05))), z1+.05, z1+.22, c, .02) for s in (1, -1)]; b.box(x0-.04, x0+.02, -w-.05, w+.05, z1, z1+.22, c, .02); b.box(x1-.03, x1+.03, -w-.05, w+.05, z1, z1+.22, c, .02); [b.box(x0+.05+i*.16, x0+.10+i*.16, -w+.02, w-.02, z1+.012, z1+.022, 'p_black') for i in range(int((x1-x0)/.16))]
def siege(b, x, y, z, c='cuir_black'): b.push(x, y, z, 90); b.soft(-.25, .25, -.25, .28, 0, .20, c, .4, 8); b.push(M=Matrix.Translation((0, .24, .12)) @ Matrix.Rotation(-.25, 4, 'X')); b.soft(-.24, .24, -.07, .08, 0, .58, c, .4, 8); b.soft(-.12, .12, -.05, .05, .56, .74, c, .5, 7); b.pop(); b.pop()
def volant(b, x, y, z, r=.18): b.push(M=Matrix.Translation((x, y, z)) @ Matrix.Rotation(-1.15, 4, 'Y')); b.tube([(r*C_(t)[0], r*C_(t)[1], 0) for t in np.linspace(0, TAU, 21)], .015, 'plast', 7); [b.tube([(0, 0, -.02), (r*C_(t)[0], r*C_(t)[1], 0)], .012, 'plast', 5) for t in (0, 2.1, 4.2)]; b.cyl(0, 0, -.25, -.02, .02, 'plast', 8); b.pop()
def interieur_ouvert(A, cb, W, c):
    b = A.b; z = float(A.top(-.2)); x0, x1 = cb[0]+.05, cb[1]-.12; [b.box(x0, x1, *sorted((s*W*.72, s*W*.80)), z-.02, z+.05, c, .02) for s in (1, -1)]; A.cab.update(z1=z+.03, pont=(x0, x1, W*.72, z+.3), x0=x0, theme='int_tan')
    # pare-brise et arceaux
    G = [[(x1+.16*(1-(y/W)**2)-.36*t, y*(1-.10*t), z+.02+.34*t) for y in np.linspace(-W*.76, W*.76, 11)] for t in np.linspace(0, 1, 5)]; b.grid(G, 'glass', True); b.tube([G[0][0], G[-1][0], G[-1][5], G[-1][-1], G[0][-1]], .02, c, 8); [b.tube([(x0+.12, s*.36-.20, z), (x0+.08, s*.36-.17, z+.42), (x0+.08, s*.36+.17, z+.42), (x0+.12, s*.36+.20, z)], .022, 'inox', 8) for s in (1, -1)]
def rampe(b, x, z, w=.60, l=.26): b.box(x-l/2, x+l/2, -w, w, z, z+.035, 'plast', .01); [b.box(x-l/2+.01, x+l/2-.01, *sorted((s*.10, s*w)), z+.035, z+.125, 'gyro_b' if s > 0 else 'gyro_r', .025) for s in (1, -1)]; b.box(x-l/2+.01, x+l/2-.01, -.10, .10, z+.035, z+.12, 'phare', .02)
def livree(A, st, whe, r, gc, hh, F, L, W, dz):
    b = A.b; x0, x1 = whe[1][0]+r+.16, whe[0][0]-r-.16; xt = (F['cab'][2]+F['cab'][3])/2*L; zt = float(A.top(0))
    if st == 'pie': A.cotes(lambda v: (A.patch(v, [(x0, gc+.14), (x1, gc+.14), (x1-.05, zt-.05), (x0+.02, zt-.05)], 'c_blanc', .003, 24, 8), A.txt(v, (x0+x1)/2, (gc+zt)/2+.10, 'POLICE', .27, 'c_nuit'), A.txt(v, (x0+x1)/2, gc+.28, 'PROTÉGER ET SERVIR', .06, 'c_nuit')))
    elif st == 'bande': A.cotes(lambda v: (A.patch(v, [(-L*.94, zt-.36), (L*.80, zt-.36), (L*.80, zt-.20), (-L*.94, zt-.20)], 'c_bleu', .003, 40, 2), A.patch(v, [(-L*.94, zt-.40), (L*.80, zt-.40), (L*.80, zt-.375), (-L*.94, zt-.375)], 'c_jaune', .003, 40, 1), A.txt(v, (x0+x1)/2, zt-.28, 'POLICE', .15, 'c_blanc')))
    elif st == 'sherif': A.cotes(lambda v: (A.patch(v, [(-L*.92, gc+.30), (L*.78, zt-.20), (L*.78, zt-.10), (-L*.92, gc+.55)], 'c_bronze', .003, 40, 2), A.txt(v, (x0+x1)/2, zt-.22, 'BRIGADE RURALE', .13, 'c_blanc')))
    if st != 'banal': rampe(b, xt, hh+.002); b.tube([(-L*.55, .3, hh-.2), (-L*.60, .3, hh+.45)], .006, 'plast', 5)
    else: b.box(F['cab'][1]*L-.42, F['cab'][1]*L-.36, -.25, .25, hh-.30, hh-.26, 'gyro_b')
# ---------------------------------------------------------------- utilitaires (volume unique)
def fourgon(nom, c='c_blanc', L=2.6, W=.98, H=2.15, nez=.30, r=.34, vitres=(), portes=True, jante='steel', bandeau=None, texte=None, tc='p_blue', gc=.22, extra=None, nezz=1.12, xr=-.56, xf=.64, sec='van', jum=(), hp=None, feux=True):
    """nez = fraction avant occupée par capot+pare-brise"""
    A = Auto(nom); xp = 1-nez; whe = [(xf*L, r, r), (xr*L, r, r)]; A.corps(L, W, [(-1, H-.10), (-.985, H-.015), (-.9, H), (xp-.22*nez-.10, H), (xp-.02, H-.05), (xp+nez*.60, nezz), (.95, nezz-.14), (1, nezz-.34)], [(-1, gc+.12), (-.95, gc+.02), (-.6, gc), (.6, gc), (.93, gc+.02), (1, gc+.12)], c, wf=.80, wr=.95, nf=.16, nr=.05, sec=sec, whe=whe, flare=.02, crease=.008, arche=.07); b = A.b
    xw0, xw1 = (xp-.01)*L, (xp+nez*.52)*L; A.patch('h', [(xw0, -W*.80), (xw1, -W*.86), (xw1, W*.86), (xw0, W*.80)], 'verre', .006, 8, 10)
    zz = lambda x: float(A.top(x)); fw = [(xw0-.72, nezz+.02), (xw0+(xw1-xw0)*.78, nezz+.02), (xw0+(xw1-xw0)*.22, min(H-.24, zz(xw0+(xw1-xw0)*.22)-.16)), (xw0-.72, H-.24)]; A.cotes(lambda v: A.cadre(v, fw, 'verre', 'plast', .018, n=8, k=6))
    for x0, x1 in vitres: A.cotes(lambda v: A.cadre(v, [(x0*L, nezz+.02), (x1*L, nezz+.02), (x1*L, H-.26), (x0*L, H-.26)], 'verre', 'plast', .018, n=6, k=5))
    h1 = nezz-.34; A.deux('av', [(W*.52, h1-.10), (W*.94, h1-.07), (W*.94, h1+.17), (W*.62, h1+.10)], 'phare', 'plast', bomb=.015); A.cadre('av', [(-W*.44, h1-.12), (W*.44, h1-.12), (W*.48, h1+.06), (-W*.48, h1+.06)], 'plast', n=12); [A.trait('av', [(-W*.44, h1-.08+i*.05), (W*.44, h1-.08+i*.05)], .012, 'inox', .012) for i in range(3)]; A.patch('av', [(-W*.95, gc+.04), (W*.95, gc+.04), (W*.95, gc+.24), (-W*.95, gc+.24)], 'plast', .02, 16, 3)
    if feux: A.deux('ar', [(W*.80, gc+.42), (W*.95, gc+.42), (W*.95, gc+1.0), (W*.80, gc+1.0)], 'feu', n=3, k=8); A.trait('ar', [(0, gc+.25), (0, H-.12)], .010); A.deux('ar', [(W*.12, H-.75), (W*.72, H-.75), (W*.72, H-.25), (W*.12, H-.25)], 'verre', n=5) if portes else None; A.patch('ar', [(-W*.92, gc+.05), (W*.92, gc+.05), (W*.92, gc+.22), (-W*.92, gc+.22)], 'plast', .03, 12, 2)
    xa = xw0+(xw1-xw0)*.80
    def cote(v):
        A.trait(v, [(xa, gc+.10), (xa, nezz)], .008); A.trait(v, [(xw0-.80, gc+.10), (xw0-.80, H-.14)], .008); portes and (A.trait(v, [(xw0-1.85, gc+.10), (xw0-1.85, H-.14)], .008), A.trait(v, [(xw0-1.9, H*.52), (-L*.95, H*.52)], .025, 'plast', .008)); A.patch(v, [(xr*L+r+.09, gc+.10), (xf*L-r-.09, gc+.10), (xf*L-r-.09, gc+.22), (xr*L+r+.09, gc+.22)], 'plast', .012, 14, 2)
        for x in (xw0-.62, xw0-1.02): p = A.vis(v, x, nezz-.14, .012); b.soft(p.x-.10, p.x+.10, p.y-.02, p.y+.02, p.z-.02, p.z+.02, 'plast', .6, 6)
        if bandeau: [A.patch(v, [(-L*.96, z), (xf*L+.25, z), (xf*L+.25, z+h_), (-L*.96, z+h_)], mt, .003, 40, 2) for z, h_, mt in bandeau]
        if texte: A.txt(v, *(hp or (-L*.36, H*.66)), texte, .26 if len(texte) < 10 else .19, tc)
    amb = nom.startswith('amb'); A.cab = dict(xa=xa, xb=xw0-.795, z0=gc+.10, z1=H-.145, W=W, yc=W*.96, ceint=nezz-.03, sol=gc+.16, bord=xa-.46, x0=xw0-.82 if not vitres else -.9*L, siege=(xw0-.18, W*.42, nezz-.24), theme='int_gris', genre='std', toit=(-.93*L if vitres else xw0-.8, xw0-.02, H), arriere=False, soute=__import__('carrosse').soute_ambu if amb else None, fond=-.92*L, zar=H-.1 if not amb and not vitres else nezz)
    if vitres: A.cab['soute'] = lambda b, K: [__import__('carrosse').siege2(b, x, s*W*.45, nezz-.24, 'int_gris', 'int_noir', False, .22, .56) for x in np.arange(-.80*L, xw0-.9, .85) for s in (1, 0, -1)]
    A.cotes(cote); A.retro(xa-.05, nezz+.06, 'plast', W); A.plaque(gc+.15); A.roue4(whe, jante, .22, W-.005, jum); extra and extra(A); return A
def bus(nom, c, L=5.6, W=1.24, H=3.0, scol=False, texte='CENTRE-VILLE', tc='neon_o'):
    A = Auto(nom); r = .48; whe = [(.62*L, r, r), (-.52*L, r, r)]; A.corps(L, W, [(-1, H-.18), (-.99, H-.04), (-.95, H), (.94, H), (.985, H-.06), (1, H-.24)], [(-1, .42), (-.97, .30), (.97, .30), (1, .42)], c, wf=.94, wr=.95, nf=.03, nr=.03, sec='carre', whe=whe, flare=.0, crease=.006, arche=.08, dens=1.3); b = A.b; n = 7; x0, x1 = -.93*L, .80*L
    A.cotes(lambda v: [A.cadre(v, [(x0+i*(x1-x0)/n+.05, 1.28), (x0+(i+1)*(x1-x0)/n-.05, 1.28), (x0+(i+1)*(x1-x0)/n-.05, H-.42), (x0+i*(x1-x0)/n+.05, H-.42)], 'verre', 'plast', .02, n=4) for i in range(n)]); [A.cadre('d', [(x, .42), (x+1.0, .42), (x+1.0, H-.42), (x, H-.42)], 'verre', 'plast', .03, n=4, k=8) for x in (.70*L, -.10*L)]; [A.trait('d', [(x+.5, .42), (x+.5, H-.42)], .05, 'plast', .012) for x in (.70*L, -.10*L)]
    A.cadre('av', [(-W*.90, 1.12), (W*.90, 1.12), (W*.88, H-.50), (-W*.88, H-.50)], 'verre', 'plast', .03, n=12, k=6); A.cadre('av', [(-W*.72, H-.40), (W*.72, H-.40), (W*.72, H-.16), (-W*.72, H-.16)], 'void', n=10); A.txt('av', 0, H-.28, texte, .15, tc); A.deux('av', [(W*.55, .62), (W*.92, .62), (W*.92, .84), (W*.55, .84)], 'phare', bomb=.02); A.patch('av', [(-W*.95, .36), (W*.95, .36), (W*.95, .54), (-W*.95, .54)], 'plast', .03, 14, 2)
    A.cadre('ar', [(-W*.75, 1.5), (W*.75, 1.5), (W*.75, H-.5), (-W*.75, H-.5)], 'verre', n=10); A.deux('ar', [(W*.78, .62), (W*.93, .62), (W*.93, 1.3), (W*.78, 1.3)], 'feu', n=3); A.cadre('ar', [(-W*.6, .60), (W*.6, .60), (W*.6, 1.2), (-W*.6, 1.2)], 'plast', n=8); b.box(-L*.5, L*.2, -W*.6, W*.6, H-.01, H+.22, 'p_white', .06); A.retro(L*.97, 1.9, 'plast', W); A.plaque(.45)
    A.cadre('g', [(.815*L, 1.50), (.94*L, 1.50), (.94*L, H-.46), (.815*L, H-.46)], 'verre', 'plast', .02, n=4); [A.trait('g', [(x, .50), (x, H-.36)], .010) for x in (.955*L, .800*L)]
    A.cab = dict(xa=.955*L, xb=.800*L, z0=.50, z1=H-.36, W=W, yc=W*.96, ceint=1.42, sol=.62, bord=.90*L, x0=-.92*L, siege=(.845*L, W*.50, 1.20), theme='int_gris', genre='bus', toit=None, scol=scol, zar=1.4, dz=-.1)
    if scol: A.cotes(lambda v: ([A.trait(v, [(-L*.96, z), (L*.94, z)], .05, 'p_black', .012) for z in (.80, 1.12)], A.txt(v, -.5, H-.24, 'TRANSPORT SCOLAIRE', .20, 'p_black')))
    else: A.cotes(lambda v: A.patch(v, [(-L*.96, .56), (L*.94, .56), (L*.94, .80), (-L*.96, .80)], 'c_blanc', .003, 40, 2))
    A.roue4(whe, 'steel' if scol else 'camion', .28, W, (1,)); return A
def camion(nom, c, L=3.4, W=1.10, cab=1.75, Hc=2.55, r=.46, essieux=(-.55,), caisse=None, haut=False, cadre='p_black', nezz=1.35, armee=False):
    """cabine avancée loftée + châssis + caisse au choix (fonction)"""
    A = Auto(nom); b = A.b; xc = L-cab; hc = cab/2
    A.b.push(xc+hc, 0, 0); B = Auto(nom); B.b = A.b; A.b.pop()
    whe = [(L-cab*.52, r, r)]+[(e_*L, r, r) for e_ in essieux]; ts = lambda x: ((x-(xc))/cab)*2-1
    A.corps(L, W, [(-1, .86), ((xc-.02)/L, .86), ((xc+.0)/L, Hc-.06), ((xc+.10)/L, Hc), ((L-.55)/L, Hc-.02), ((L-.30)/L, Hc-.14), ((L-.05)/L, nezz), (1, nezz-.35)], [(-1, .62), ((xc-.05)/L, .62), ((xc+.05)/L, .48), (.96, .48), (1, .58)], c, wf=.90, wr=.99, nf=.06, nr=.02, sec='carre', whe=whe[:1], flare=.0, crease=.006, arche=.09, dens=1.5) if False else None
    # cabine : loft indépendant recentré
    C = Auto(nom); C.b = MB('tmp'); C.corps(hc, W, [(-1, Hc-.08), (-.97, Hc), (.30, Hc), (.52, Hc-.08), (.90, nezz), (.985, nezz-.12), (1, nezz-.40)], [(-1, .52), (.95, .50), (1, .60)], c, wf=.90, wr=.97, nf=.12, nr=.04, sec='carre', whe=[(hc*2*.48-hc, r, r)], flare=.015, crease=.006, arche=.09); V = lambda *q: C.patch(*q)
    C.patch('h', [(hc*.36, -W*.84), (hc*.86, -W*.88), (hc*.86, W*.88), (hc*.36, W*.84)], 'verre', .008, 8, 10); C.cotes(lambda v: (C.cadre(v, [(-hc*.62, nezz+.06), (hc*.74, nezz+.06), (hc*.44, Hc-.24), (-hc*.62, Hc-.24)], 'verre', 'plast', .02, n=8, k=6), C.trait(v, [(-hc*.78, .62), (-hc*.78, Hc-.14)], .01), C.trait(v, [(hc*.80, .95), (hc*.80, nezz)], .01), C.trait(v, [(-hc*.70, nezz-.12), (-hc*.45, nezz-.12)], .05, 'plast', .02)))
    h1 = nezz-.40; C.cadre('av', [(-W*.55, h1-.18), (W*.55, h1-.18), (W*.58, h1+.22), (-W*.58, h1+.22)], 'plast', 'inox' if not armee else 'plast', n=12); [C.trait('av', [(-W*.54, h1-.13+i*.075), (W*.54, h1-.13+i*.075)], .022, 'inox' if not armee else c, .014) for i in range(5)]; C.deux('av', [(W*.66, h1-.14), (W*.93, h1-.14), (W*.93, h1+.08), (W*.66, h1+.08)], 'phare', bomb=.02); C.patch('av', [(-W*.96, .54), (W*.96, .54), (W*.96, .76), (-W*.96, .76)], 'plast' if not armee else c, .05, 14, 2); C.retro(hc*.78, nezz+.10, 'plast', W); C.plaque(.65, True, False)
    A.fen = [(v_, q_, xc+hc) for v_, q_, _ in C.fen]; A.peint = c; A.cab = dict(xa=xc+hc+hc*.80, xb=xc+hc-hc*.78, z0=.64, z1=Hc-.145, W=W, yc=W*.96, ceint=nezz-.02, sol=.92, bord=xc+hc+hc*.36, x0=xc+.10, siege=(xc+hc-hc*.18, W*.52, max(1.30, nezz-.08)), theme='int_gris' if not armee else 'int_noir', genre='camion', toit=(xc+.02, xc+hc*1.32, Hc), dv=.42, zar=Hc-.12)
    b.push(xc+hc, 0, 0); n0 = [b.M @ Vector(v) for v in C.b.v]; b.pop(); i0 = len(b.v); b.v += [tuple(p) for p in n0]; b.f += [tuple(i0+i for i in f) for f in C.b.f]; b.mt += [b.mi(C.b.names[k]) for k in C.b.mt]; b.uv += C.b.uv; b.sm += C.b.sm
    [b.box(-L, xc+.3, *sorted((s*.34, s*.44)), .62, .84, cadre, .01) for s in (1, -1)]; [b.box(x-.05, x+.05, -.4, .4, .66, .80, cadre) for x in np.arange(-L+.1, xc, .9)]; b.cyl(W*.72, .66, xc-1.25, xc-.35, .24, 'inox' if not armee else c, 20, axis='x'); b.box(xc-1.0, xc-.35, -W*.92, -W*.55, .50, .85, 'plast', .02); [b.cyl(z, r, -W*.7, W*.7, .06, 'plast', 10, axis='y') if False else b.cyl(x, r, -W*.75, W*.75, .06, 'plast', 10, axis='y') for x, _, z in whe[1:]]
    b.box(-L-.06, -L+.02, -W*.95, W*.95, .56, .72, 'plast', .015); [b.box(-L-.075, -L-.06, *sorted((s*W*.66, s*W*.93)), .58, .70, 'feu', .005) for s in (1, -1)]; [b.box(x-r*1.05, x+r*1.05, *sorted((s*(W-.32), s*(W-.02))), 2*r+.03, 2*r+.05, 'plast') for x, _, _ in whe[1:] for s in (1, -1)]
    A.W, A.L, A.top = W, L, lambda x: Hc; A.xc = xc; caisse and caisse(A, xc); A.roue4(whe, 'armee' if armee else 'camion', .28 if not armee else .34, W, () if armee else tuple(range(1, len(whe)))); return A
def boite(H=3.2, c='p_white', texte=None, tc='p_blue', bande=None):
    def f(A, xc):
        b, L, W = A.b, A.L, A.W; b.box(-L, xc-.10, -W, W, .92, H, c, .03); [b.box(x-.02, x+.02, -W-.012, W+.012, .92, H+.01, 'inox') for x in (-L+.02, xc-.12)]; [b.box(-L, xc-.10, *sorted((s*W, s*(W+.012))), z, z+.05, 'inox') for z in (.94, H-.06) for s in (1, -1)]; [b.box(-L-.012, -L, -W+.05, W-.05, 1.0+i*.24, 1.0+i*.24+.225, 'shutter', .004) for i in range(int((H-1.15)/.24))]
        bande and [b.box(-L+.05, xc-.16, *sorted((s*W, s*(W+.006))), bande[0], bande[1], bande[2]) for s in (1, -1)]
        if texte: [(b.push((xc-L)/2, s*(W+.012), 0, 0 if s < 0 else 180), b.text(texte, 0, (H+1.)/2+.1, 0, min(.5, 2.6*(xc+L)/len(texte)/1.9), tc, .01), b.pop()) for s in (1, -1)]
    return f
def plateau(ridelles=True, c='wood', charge=None):
    def f(A, xc):
        b, L, W = A.b, A.L, A.W; b.box(-L, xc-.10, -W, W, .90, 1.0, 'plancher_use', .01); b.box(xc-.16, xc-.10, -W, W, 1., 1.75, 'p_black', .01)
        if ridelles: [b.box(-L, xc-.16, *sorted((s*W, s*(W-.04))), 1.04+i*.17, 1.18+i*.17, c, .006) for s in (1, -1) for i in range(3)]; [b.box(x-.03, x+.03, *sorted((s*W, s*(W+.02))), .95, 1.55, 'p_black') for x in np.linspace(-L+.05, xc-.2, 5) for s in (1, -1)]
        charge and charge(b, L, W, xc)
    return f
def benne_tp(A, xc, c='c_jaune'):
    b, L, W = A.b, A.L, A.W; x0, x1 = -L-.05, xc-.15; P = [(x0, 1.35), (x0+.25, .95), (x1, .95), (x1, 2.15), (x0, 2.0)]
    for s in (1, -1): f = [(x, s*W, z) for x, z in P]; b.face(f if s < 0 else f[::-1], c); g = [(x, s*(W-.05), z) for x, z in P]; b.face(g[::-1] if s < 0 else g, c); [b.box(x-.04, x+.04, *sorted((s*W, s*(W+.05))), 1.0, 2.05, c, .01) for x in np.linspace(x0+.35, x1-.05, 6)]; b.box(x0, x1, *sorted((s*(W-.06), s*(W+.05))), 2.03, 2.14, c, .015)
    b.face([(x0, -W, 1.35), (x0+.25, -W, .95), (x0+.25, W, .95), (x0, W, 1.35)], c); b.face([(x0+.25, -W, .95), (x1, -W, .95), (x1, W, .95), (x0+.25, W, .95)], 'rouille'); b.box(x1-.05, x1, -W, W, .95, 2.2, c, .01); b.box(x1-.05, x1+.8, -W, W, 2.18, 2.26, c, .02); b.soft(x0+.3, x1-.1, -W+.06, W-.06, 1.2, 2.25, 'gravel', .5, 14)
def ordures(A, xc):
    b, L, W = A.b, A.L, A.W; b.box(-L+1.0, xc-.10, -W, W, .92, 3.0, 'c_vert', .10); [b.box(x-.03, x+.03, -W-.03, W+.03, 1.0, 2.9, 'c_vert', .01) for x in np.linspace(-L+1.3, xc-.4, 5)]; P = [(-L+1.05, .95), (-L-.05, 1.0), (-L-.45, 1.5), (-L-.25, 2.6), (-L+1.05, 3.05)]
    for s in (1, -1): f = [(x, s*W*.98, z) for x, z in P]; b.face(f if s < 0 else f[::-1], 'c_vert')
    [b.face([(P[i][0], -W*.98, P[i][1]), (P[i][0], W*.98, P[i][1]), (P[i+1][0], W*.98, P[i+1][1]), (P[i+1][0], -W*.98, P[i+1][1])][::-1], 'plast' if i in (1, 2) else 'c_vert') for i in range(4)]; [b.box(-L-.50, -L-.30, s*.7-.15, s*.7+.15, .55, .60, 'tole') for s in (1, -1)]; [b.tube([(-L-.2, s*W*.9, 1.2), (-L-.42, s*W*.95, 1.4), (-L-.35, s*W*.95, 2.3)], .02, 'p_yellow', 7) for s in (1, -1)]; b.box(xc-.35, xc-.2, -.4, .4, 3.0, 3.12, 'orange', .02)
def citerne(c='inox', tx='CARBURANT', tc='p_red'):
    def f(A, xc):
        b, L, W = A.b, A.L, A.W; b.push(M=Matrix.Translation((-L, 0, 1.75)) @ Matrix.Rotation(math.pi/2, 4, 'Y')); l = xc-.15+L; b.grid([[(-.78*k*math.cos(t), W*.95*k*math.sin(t), z) for t in [TAU*i/36 for i in range(36)]] for k, z in ((.01, 0), (.8, .02), (.97, .08), (1, .18), (1, l-.18), (.97, l-.08), (.8, l-.02), (.01, l))][::-1], c, True, True); b.pop(); [b.cyl(-L+x, 0, 2.5, 2.62, .24, 'inox', 20) for x in np.linspace(.6, l-.6, 3)]; b.box(-L+.2, xc-.3, -.28, .28, 2.50, 2.53, 'tole'); [b.box(-L+x-.05, -L+x+.05, -W*.9, W*.9, .86, 1.1, 'p_black', .01) for x in (.5, l-.5)]; [(b.push(-L+l/2, s*(W*.95+.005), 0, 0 if s < 0 else 180), b.text(tx, 0, 1.75, 0, .34, tc, .01), b.pop()) for s in (1, -1)]
    return f
def depanneuse(A, xc): b, L, W = A.b, A.L, A.W; b.box(-L, xc-.1, -W, W, .90, 1.05, 'tole', .02); b.box(xc-.9, xc-.12, -W, W, 1.05, 1.6, 'c_jaune', .03); b.push(M=Matrix.Translation((xc-1.0, 0, 1.3)) @ Matrix.Rotation(-.42, 4, 'Y')) if False else b.push(); [b.tube([(xc-1.0, s*.35, 1.25), (-L-.35, s*.12, 2.35)], .06, 'c_jaune', 10) for s in (1, -1)]; [b.tube([(xc-1.6, s*.30, 1.05), (-L+.5, s*.18, 1.95)], .045, 'inox', 8) for s in (1, -1)]; b.pop(); b.tube([(-L-.35, 0, 2.35), (-L-.36, 0, 1.0)], .012, 'acier', 6); b.box(-L-.95, -L, -.9, .9, .42, .52, 'p_black', .02); rampe_o(b, xc+.6, A.top(0))
def rampe_o(b, x, z): b.box(x-.12, x+.12, -.55, .55, z, z+.04, 'plast', .01); b.box(x-.10, x+.10, -.52, .52, z+.04, z+.13, 'orange', .03)
def pompier(A, xc):
    b, L, W = A.b, A.L, A.W; b.box(-L, xc-.05, -W, W, .70, 2.75, 'c_rouge', .05); [b.box(-L+.15+i*.92, -L+.98+i*.92, *sorted((s*W, s*(W+.012))), .85, 1.95, 'shutter', .006) for i in range(int((xc+L-.3)/.92)) for s in (1, -1)]; [b.box(-L+.05, xc-.1, *sorted((s*W, s*(W+.008))), 2.10, 2.32, 'c_blanc') for s in (1, -1)]; [(b.push((xc-L)/2, s*(W+.012), 0, 0 if s < 0 else 180), b.text('POMPIERS', 0, 2.21, 0, .22, 'c_rouge', .006), b.pop()) for s in (1, -1)]
    [b.tube([(-L-.3, s*.28, 3.02), (L-.5, s*.28, 3.02)], .035, 'inox', 8) for s in (1, -1)]; [b.tube([(x, -.28, 3.02), (x, .28, 3.02)], .02, 'inox', 6) for x in np.arange(-L-.1, L-.6, .32)]; [b.box(x-.05, x+.05, -.5, .5, 2.75, 2.98, 'p_black') for x in (-L+.4, xc-.5)]; b.box(L-1.0, L-.7, -.8, .8, A.top(0), A.top(0)+.13, 'gyro_r', .03); [b.box(-L-.02, -L, -W+.1, W-.1, .85, 2.0, 'shutter')]; [b.cyl(s*.4+0, 2.4, -L-.03, -L, .14, 'p_yellow', 18, axis='x') for s in (1, -1)]
def bache(A, xc, c='bache'):
    b, L, W = A.b, A.L, A.W; b.box(-L, xc-.10, -W, W, .90, 1.0, 'mat_armee', .01); [b.box(-L, xc-.12, *sorted((s*W, s*(W-.05))), 1., 1.5, 'mat_armee', .01) for s in (1, -1)]; b.box(-L-.02, -L+.03, -W, W, 1., 1.5, 'mat_armee', .01); n = 40; xs = np.linspace(-L+.02, xc-.15, n); G = [[(x, W*.98*math.copysign(abs(math.cos(t))**.42, math.cos(t))*(1-.012*(1+math.cos(i*TAU/8))/2), 1.45+1.45*abs(math.sin(t))**.45-.03*(1-math.cos(i*TAU/8))/2) for t in np.linspace(0, math.pi, 26)] for i, x in enumerate(xs)]; b.grid(G, c, True); b.face(G[-1], c); b.face(G[0][::-1], 'void')
# ---------------------------------------------------------------- blindés et armée
def prisme(b, P, w, mt, w2=None):
    """profil latéral (x,z) extrudé ; w2 = demi-largeur en haut (flancs inclinés)"""
    zs = [p[1] for p in P]; z0, z1 = min(zs), max(zs); W_ = lambda z: w+((w2 if w2 else w)-w)*(z-z0)/(z1-z0); A_, B_ = [(x, -W_(z), z) for x, z in P], [(x, W_(z), z) for x, z in P]; b.face(A_, mt); b.face(B_[::-1], mt); [b.face([A_[i], B_[i], B_[(i+1) % len(P)], A_[(i+1) % len(P)]], mt) for i in range(len(P))]
def tourelle(b, x, z, c, r=.85, canon=2.6, cal=.06, h=.55): lathe(b, [(r*1.02, 0), (r*1.05, .08), (r, h*.55), (r*.72, h), (0, h+.03)], c, 14, x, 0, z); b.push(x, 0, z+h*.5); b.box(r*.7, r*1.35, -.28, .28, -.18, .20, c, .05); b.cyl(0, 0, r*1.3, r*1.3+canon, cal, c, 16, cal*.8, axis='x'); b.cyl(0, 0, r*1.3+canon-.25, r*1.3+canon, cal*1.5, c, 14, axis='x'); b.pop(); b.cyl(x-.25, .3, z+h, z+h+.08, .26, c, 18); b.tube([(x-.1, -.35, z+h), (x-.1, -.35, z+h+.25), (x+.75, -.35, z+h+.28)], .025, 'p_black', 8); b.tube([(x-r*.8, -.5, z+h*.6), (x-r*.9, -.5, z+h+1.4)], .008, 'p_black', 5)
def char(nom, c='mat_armee'):
    A = Auto(nom); b = A.b; prisme(b, [(-3.2, .95), (-3.3, 1.45), (1.6, 1.45), (3.3, 1.0), (2.9, .55), (-2.9, .55)], 1.05, c)
    for s in (1, -1):
        y0, y1 = sorted((s*1.08, s*1.68)); pts = [(-2.75, .10), (2.45, .10), (3.25, .62), (3.10, .98), (-3.05, .98), (-3.30, .60)]; P = [(p[0]+(q[0]-p[0])*i/14, p[1]+(q[1]-p[1])*i/14) for p, q in zip(pts, pts[1:]+pts[:1]) for i in range(14)]; n = len(P); [b.face([(P[i][0], y0, P[i][1]), (P[i][0], y1, P[i][1]), (P[(i+1) % n][0], y1, P[(i+1) % n][1]), (P[(i+1) % n][0], y0, P[(i+1) % n][1])], 'p_black') for i in range(n)]
        for i in range(0, n): p, q = Vector((P[i][0], 0, P[i][1])), Vector((P[(i+1) % n][0], 0, P[(i+1) % n][1])); d = q-p; a = math.atan2(d.z, d.x); b.push(M=Matrix.Translation(((p.x+q.x)/2, 0, (p.z+q.z)/2)) @ Matrix.Rotation(-a, 4, 'Y')); b.box(-d.length*.36, d.length*.36, y0, y1, -.045, .012, 'rouille', .008); b.pop()
        for x, r, z in [(-2.35+i*.78, .33, .46) for i in range(7)]+[(2.95, .27, .68), (-2.98, .27, .68)]: b.cyl(x, z, y0+.10, y1-.02, r, c, 24, axis='y'); b.cyl(x, z, *sorted((s*1.66, s*1.70)), r*.35, 'p_black', 14, axis='y')
        b.box(-3.2, 3.0, y0-.02, y1+.06, 1.04, 1.09, c, .01); [b.box(-3.1+i*1.0, -2.15+i*1.0, *sorted((s*1.70, s*1.74)), .66, 1.08, c, .01) for i in range(6)]
    tourelle(b, -.15, 1.45, c, 1.25, 3.6, .085, .72); [b.box(-3.35, -3.25, s*.6-.25, s*.6+.25, 1.0, 1.35, 'void', .01) for s in (1, -1)]; [b.box(-1.9, -1.3, s*1.0-.2, s*1.0+.2, 1.5, 1.85, 'bache', .06) for s in (1, -1)]; [ball(b, 2.75, s*.85, 1.22, .08, 'phare', 8) for s in (1, -1)]; return A
def blinde(nom, c='mat_armee', n=4, tour=True, W=1.35, L=3.3, texte=None, haut=0., tc='p_white'):
    A = Auto(nom); b = A.b; r = .56; prisme(b, [(-L, .95), (-L-.05, 1.25), (-L+.1, 2.05+haut), (L*.42, 2.05+haut), (L*.80, 1.55+haut*.6), (L+.05, 1.25), (L-.25, .72), (-L+.35, .62)], W-.02, c, W*.80); xs = np.linspace(L*.72, -L*.74, n) if n > 2 else (L*.60, -L*.60)
    [b.box(x-r*1.05, x+r*1.05, *sorted((s*(W-.10), s*(W+.08))), 1.16, 1.22, c, .015) for x in xs for s in (1, -1)]; [ball(b, L*.96, s*W*.70, 1.32, .085, 'phare', 8) for s in (1, -1)]; [b.box(L*.60, L*.62, s*.42-.28, s*.42+.28, 1.75+haut*.7, 1.95+haut*.7, 'verre') for s in (1, -1)]
    y = lambda z: W*(1-.20*(z-.62)/(1.43+haut)); [(b.box(x, x+.42, *sorted((s*(y(1.7+haut)-.01), s*(y(1.7+haut)+.02))), 1.55+haut, 1.78+haut, 'verre', .01), b.box(x-.03, x+.45, *sorted((s*(y(1.7+haut)-.03), s*(y(1.7+haut)+.008))), 1.52+haut, 1.81+haut, c)) for x in ((-1.9, -1.1, -.3, .5) if not tour else (.9,)) for s in (1, -1)]; [b.box(-L*.9+i*.75, -L*.9+i*.75+.62, *sorted((s*(y(1.35)), s*(y(1.35)+.16))), 1.25, 1.55, 'mat_armee_f' if c.startswith('mat') else c, .03) for i in range(3) for s in (1, -1)] if tour else None
    [b.tube([(L*.2, s*W*.6, 2.05+haut), (L*.2, s*W*.6, 2.2+haut), (-L*.7, s*W*.6, 2.2+haut), (-L*.7, s*W*.6, 2.05+haut)], .018, c, 7) for s in (1, -1)]; b.box(-L-.09, -L-.02, -.6, .6, .95, 1.95+haut, c, .02); [b.box(-L-.07, -L-.03, s*W*.78-.08, s*W*.78+.08, 1.1, 1.3, 'feu', .01) for s in (1, -1)]; tour and tourelle(b, -.4, 2.05+haut, c, .72, 1.7, .035, .5)
    if texte: [(b.push(-.4, s*(y(1.35)+.02), 0, 0 if s < 0 else 180), b.text(texte, 0, 1.36, 0, .34, tc, .01), b.pop()) for s in (1, -1)]; rampe(b, L*.25, 2.05+haut, .8)
    A.W = W; A.roue4([(x, r, r) for x in xs], 'armee', .36, W+.05); return A
def jeep(nom, c='mat_armee', arme=False):
    A = Auto(nom); b = A.b; W, L = .82, 1.75; r = .38; whe = [(1.12, r, r), (-1.10, r, r)]; A.corps(L, W*.72, [(-1, .98), (.24, .98), (.30, 1.06), (.92, 1.02), (1, .98)], [(-1, .42), (1, .42)], c, wf=.97, wr=.99, nf=.05, nr=.03, sec='carre', whe=(), flare=0, crease=0); A.W = W
    [b.grid([[(x+(r+.10)*math.cos(t)*1.08, yy, r+.02+(r+.09)*math.sin(t)) for t in np.linspace(.05, math.pi-.05, 14)] for yy in sorted((s*W*.66, s*(W+.05)))], c, True) for x in (1.12, -1.10) for s in (1, -1)]; [b.box(-.70, .70, *sorted((s*W*.70, s*(W+.02))), .46, .52, 'tole', .01) for s in (1, -1)]
    b.box(-1.62, .28, -W*.60, W*.60, .985, .99, 'plast'); [siege(b, x, y, .90, 'bache') for x, y in ((-.35, .32), (-.35, -.32), (-1.15, .32), (-1.15, -.32))]; volant(b, .12, .32, 1.22); G = [[(.42-.10*t, y, 1.04+.44*t) for y in np.linspace(-W*.68, W*.68, 5)] for t in (0, 1)]; b.grid(G, 'glass'); b.tube([G[0][0], G[1][0], G[1][-1], G[0][-1], G[0][0]], .022, c, 8); [b.tube([(x, -W*.62, .95), (x, -W*.60, 1.68), (x, W*.60, 1.68), (x, W*.62, .95)], .025, 'p_black', 8) for x in (-.72, -1.5)]; [b.tube([(-.72, s*W*.6, 1.68), (-1.5, s*W*.6, 1.68)], .02, 'p_black', 7) for s in (1, -1)]
    [A.trait('av', [(y, .58), (y, .92)], .04, 'void', .006) for y in np.linspace(-.24, .24, 7)]; [(b.push(M=Matrix.Translation((L-.02, s*.42, .78)) @ Matrix.Rotation(math.pi/2, 4, 'Y')), lathe(b, [(.10, 0), (.10, .05), (.085, .055), (0, .07)], 'phare', 20), b.pop()) for s in (1, -1)]; b.box(L, L+.12, -W, W, .45, .60, c, .02); b.box(-L-.10, -L, -W, W, .45, .58, c, .02); b.push(M=Matrix.Translation((-L-.14, 0, .95))); me = roue('armee', r*.95, .20); b.pop(); A.roues.append((me, Matrix.Translation((-L-.14, 0, .98)) @ Matrix.Rotation(-math.pi/2, 4, 'Z'))); A.roue4(whe, 'armee', .24, W+.06)
    arme and (b.cyl(-.95, 0, .98, 1.75, .04, 'p_black', 10), b.box(-1.15, -.55, -.07, .07, 1.72, 1.86, 'p_black', .02), b.tube([(-.55, 0, 1.80), (.45, 0, 1.82)], .02, 'p_black', 8)); [b.box(-L*.92, -L*.72, s*W*.80-.09, s*W*.80+.09, .95, 1.25, 'mat_armee_f', .02) for s in (1,)]; return A
# ---------------------------------------------------------------- deux-roues
def moto(nom, c='c_noir', st='sport', police=False):
    A = Auto(nom); b = A.b; r = .32 if st != 'cross' else .36; e = .72 if st != 'chopper' else .92; q = Matrix.Rotation(0, 4, 'Z'); A.roues = [(roue('dix' if st == 'sport' else 'std' if st != 'cross' else 'turbine', r, .12), Matrix.Translation((e, 0, r))), (roue('dix' if st == 'sport' else 'std' if st != 'cross' else 'turbine', r, .17), Matrix.Translation((-.70, 0, r)))]
    gx, gz = (.40, .98) if st != 'chopper' else (.42, 1.02); [b.tube([(e, s*.10, r), (gx, s*.10, gz)], .026, 'inox', 10) for s in (1, -1)]; [b.tube([(-.70, s*.13, r), (-.10, s*.11, r+.08)], .028, 'p_black' if st != 'chopper' else 'inox', 8) for s in (1, -1)]; [b.tube([(gx-.02, 0, gz-.08), (-.05, s*.13, .72), (-.18, s*.13, .38), (.25, s*.10, .30), (gx-.04, s*.03, gz-.22)], .020, 'p_black', 8) for s in (1, -1)]
    b.box(-.12, .28, -.15, .15, .30, .56, 'acier', .04); [(b.push(M=Matrix.Translation((.10, 0, .52)) @ Matrix.Rotation(a, 4, 'Y')), b.box(-.09, .09, -.11, .11, 0, .22, 'p_black', .02), [b.box(-.10, .10, -.12, .12, .02+i*.035, .035+i*.035, 'acier') for i in range(5)], b.pop()) for a in ((.35, -.45) if st in ('chopper', 'classique') else (.25,))]
    b.soft(-.12, .36, -.15, .15, .70, .96 if st != 'chopper' else .92, c, .7, 12); zs = .80 if st != 'chopper' else .68; b.soft(-.72, -.06, -.14, .14, zs-.06, zs+.07, 'cuir_black', .4, 10); st == 'sport' and b.push(M=Matrix.Translation((-.62, 0, .82)) @ Matrix.Rotation(-.35, 4, 'Y')) and (b.soft(-.28, .16, -.10, .10, -.02, .12, c, .6, 9), b.box(-.29, -.26, -.07, .07, .01, .05, 'feu', .01), b.pop())
    [b.tube([(gx-.02, 0, gz+.02), (gx-.03, s*.10, gz+(.03 if st != 'chopper' else .22)), (gx-(.10 if st != 'chopper' else .25), s*.36, gz+(.05 if st != 'chopper' else .25))], .013, 'inox', 7) for s in (1, -1)]; [b.tube([(gx-(.05 if st != 'chopper' else .18), s*.24, gz+(.045 if st != 'chopper' else .235)), (gx-(.10 if st != 'chopper' else .25), s*.38, gz+(.05 if st != 'chopper' else .25))], .019, 'rubber', 8) for s in (1, -1)]; [(b.tube([(gx, s*.18, gz+.04), (gx-.02, s*.30, gz+.20)], .006, 'p_black', 5), b.soft(gx-.05, gx, s*.32-.055, s*.32+.055, gz+.18, gz+.25, 'plast', .6, 6)) for s in (1, -1)]
    if st == 'sport': b.soft(.16, .74, -.20, .20, .62, 1.06, c, .75, 14); b.soft(-.10, .52, -.19, .19, .30, .72, c, .5, 12); [b.soft(.62, .75, s*.09-.06, s*.09+.06, .80, .88, 'phare', .6, 7) for s in (1, -1)]; b.push(M=Matrix.Translation((.50, 0, 1.02)) @ Matrix.Rotation(-.9, 4, 'Y')); b.soft(-.02, .02, -.14, .14, 0, .24, 'verre', .5, 8); b.pop()
    else: b.push(M=Matrix.Translation((gx+.06, 0, gz-.08)) @ Matrix.Rotation(math.pi/2, 4, 'Y')); lathe(b, [(0, -.08), (.09, -.04), (.095, .05), (.08, .055), (0, .07)], 'inox' if st != 'cross' else c, 20); b.cyl(0, 0, .056, .072, .078, 'phare', 18); b.pop()
    F = lambda x, rr, a0, a1, w: b.grid([[(x+rr*math.cos(t), yy, r+rr*math.sin(t)) for t in np.linspace(a0, a1, 12)] for yy in (-w, -w*.6, 0, w*.6, w)], c, True); F(e, r+.035, .5, 2.4, .08); F(-.70, r+.04, .4, 2.6, .11) if st != 'sport' else None
    for s in ((-1, 1) if st == 'chopper' else (-1,)): b.tube([(.22, s*.10, .40), (.20, s*.19, .24), (-.25, s*.19, .24), (-.75, s*.20, .34 if st != 'sport' else .50)], .035, 'inox', 10, .048)
    b.tube([(-.05, -.16, .30), (.10, -.26, .28)], .012, 'inox', 6); b.tube([(-.05, .16, .30), (.10, .26, .28)], .012, 'inox', 6); b.tube([(-.2, .12, .28), (-.28, .30, .02)], .012, 'p_black', 6); b.box(-.95, -.90, -.09, .09, .52, .60, 'plastic_w', .004) if st != 'sport' else None; st != 'sport' and b.box(-.93, -.88, -.05, .05, .66, .72, 'feu', .01)
    if police: [b.box(-.85, -.40, s*.30-.10, s*.30+.10, .48, .82, 'c_blanc', .05) for s in (1, -1)]; b.box(-.95, -.65, -.17, .17, .88, 1.10, 'c_blanc', .05); [b.box(.58, .66, s*.22-.05, s*.22+.05, .95, 1.02, 'gyro_b' if s > 0 else 'gyro_r', .015) for s in (1, -1)]; b.tube([(-.92, 0, 1.0), (-.95, 0, 1.45)], .01, 'inox', 6); ball(b, -.95, 0, 1.48, .04, 'gyro_b', 7); [(b.push(-.62, s*.405, 0, 0 if s < 0 else 180), b.text('POLICE', 0, .65, 0, .09, 'c_nuit', .003), b.pop()) for s in (1, -1)]
    return A
def velo(nom, c='c_turquoise'):
    A = Auto(nom); b = A.b; r = .34; [b.tube([(x+r*C_(t)[0], 0, r+r*C_(t)[1]) for t in np.linspace(0, TAU, 37)], .017, 'rubber', 8) for x in (.52, -.50)]; [b.tube([(x+(r-.02)*C_(t)[0], 0, r+(r-.02)*C_(t)[1]) for t in np.linspace(0, TAU, 37)], .009, 'inox', 6) for x in (.52, -.50)]; [b.tube([(x, .015*(-1)**i, r), (x+(r-.02)*C_(TAU*i/24)[0], 0, r+(r-.02)*C_(TAU*i/24)[1])], .0013, 'inox', 4) for x in (.52, -.50) for i in range(24)]
    B_, S, T_ = (-.06, 0, .30), (-.18, 0, .74), (.36, 0, .78); [b.tube(p, .016, c, 9) for p in ([B_, S], [S, T_], [B_, (.38, 0, .70)], [(.35, 0, .84), (.40, 0, .64)])]; [b.tube([p, (-.50, s*.05, r)], .009, c, 7) for p in (B_, S) for s in (1, -1)]; [b.tube([(.40, 0, .64), (.43, s*.05, .58), (.52, s*.05, r)], .011, c, 7) for s in (1, -1)]; b.tube([S, (-.21, 0, .90)], .012, 'inox', 7); b.soft(-.33, -.07, -.07, .07, .89, .95, 'cuir_brown', .6, 9); b.tube([(.35, 0, .84), (.34, 0, .95)], .012, 'inox', 7); b.tube([(.22, -.28, .98), (.33, -.12, .96), (.34, 0, .95), (.33, .12, .96), (.22, .28, .98)], .011, 'inox', 7); [b.tube([(.22, s*.28, .98), (.14, s*.29, .985)], .016, 'rubber', 7) for s in (1, -1)]
    b.push(M=Matrix.Translation((-.06, .045, .30)) @ Matrix.Rotation(math.pi/2, 4, 'X')); lathe(b, [(.075, 0), (.09, .004), (.075, .008)], 'acier', 28); b.pop(); [b.tube([(-.06, s*.05, .30), (-.06+s*.12, s*.07, .30-s*.11)], .009, 'acier', 6) for s in (1, -1)]; [b.box(-.06+s*.12-.045, -.06+s*.12+.045, s*.12-.04, s*.12+.04, .29-s*.11, .31-s*.11, 'plast', .004) for s in (1, -1)]; b.tube([(-.50, .045, r+.04), (-.06, .045, .385)], .004, 'p_black', 4); b.tube([(-.50, .045, r-.04), (-.06, .045, .215)], .004, 'p_black', 4); b.push(.60, 0, .82); b.box(-.10, .12, -.15, .15, 0, .20, 'wood_l', .01, 'Z') if False else None; b.pop(); return A
def quad(nom, c='c_rouge'):
    A = Auto(nom); b = A.b; r = .28; whe = [(.55, r, r), (-.52, r, r)]; A.W = .56; b.box(-.60, .60, -.16, .16, .28, .46, 'p_black', .03); [b.tube([(x, -.42, r), (x, .42, r)], .025, 'acier', 8) for x in (.55, -.52)]; b.box(-.15, .22, -.17, .17, .40, .62, 'acier', .04); b.soft(-.05, .48, -.17, .17, .60, .86, c, .6, 10); b.soft(-.72, 0, -.16, .16, .70, .84, 'cuir_black', .4, 10); [b.grid([[(x+(r+.09)*math.cos(t), yy, r+.10+(r+.06)*math.sin(t)) for t in np.linspace(.25, 2.9, 12)] for yy in sorted((s*.16, s*.58))], c, True) for x in (.55, -.52) for s in (1, -1)]; b.soft(.45, .78, -.18, .18, .52, .78, c, .6, 9); [ball(b, .74, s*.11, .68, .05, 'phare', 8) for s in (1, -1)]; [b.tube([(.34, 0, .84), (.32, s*.12, .98), (.20, s*.36, 1.0)], .013, 'p_black', 7) for s in (1, -1)]; [b.tube([(x0, y, z), (x1, y, z)], .012, 'p_black', 6) for x0, x1, z in ((.40, .80, .88), (-.85, -.42, .90)) for y in np.linspace(-.30, .30, 5)]; A.roue4(whe, 'tout', .24, .60); return A
def chariot_elev(nom):
    A = Auto(nom); b = A.b; b.box(-1.0, .55, -.50, .50, .22, .95, 'c_jaune', .06); b.box(-1.15, -.65, -.50, .50, .30, 1.10, 'c_jaune', .10); siege(b, -.42, 0, .92); volant(b, .22, 0, 1.25); [b.tube([(.45, s*.44, .9), (.30, s*.42, 2.05), (-.75, s*.42, 2.05), (-.85, s*.44, 1.05)], .03, 'p_black', 8) for s in (1, -1)]; b.box(-.78, .34, -.46, .46, 2.04, 2.09, 'p_black', .015); [b.box(.62, .72, s*.36-.05, s*.36+.05, .08, 2.15, 'p_black', .01) for s in (1, -1)]; [b.box(.62, .72, -.36, .36, z, z+.06, 'p_black') for z in (.5, 1.3, 2.08)]; [(b.box(.74, .78, s*.24-.05, s*.24+.05, .06, .62, 'acier', .005), b.box(.74, 1.75, s*.24-.05, s*.24+.05, .05, .09, 'acier', .008)) for s in (1, -1)]; [b.box(.73, .76, -.42, .42, z, z+.07, 'p_black') for z in (.25, .55, 1.0)]; b.box(-.3, -.15, -.08, .08, 2.09, 2.2, 'orange', .02); A.W = .52; A.roue4([(.38, .27, .27), (-.72, .22, .22)], 'steel', .20, .52); return A
