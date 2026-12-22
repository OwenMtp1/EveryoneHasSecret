"""Corps, peau, yeux, cheveux. Unités internes MakeHuman : dm, y haut, z avant. Sortie Blender : m, z haut, face vers -y."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lib import *
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import PchipInterpolator as PC
from mathutils.bvhtree import BVHTree
HU = os.path.dirname(os.path.abspath(__file__)); B0 = np.load(HU+'/base.npz'); V0, UV0, F0, U0, G0 = [B0[k] for k in ('V', 'UV', 'F', 'U', 'G')]; NOMS = list(B0['noms']); SK = json.load(open(HU+'/squelette.json')); TH = os.path.join(TEX, 'humains'); os.makedirs(TH, exist_ok=True)
grp = lambda n: np.where(G0 == NOMS.index(n))[0]
_t = {}
def cible_(k):
    if k not in _t: _t[k] = (B0['Ti/'+k], B0['Td/'+k].astype('f4'))
    return _t[k]
def morph(s='male', age=.0, muscle=.5, poids=.5, taille=0., eth=(0, 0, 1), prop=.6, det={}):
    """s sexe ; age 0 jeune..1 vieux ; muscle/poids 0..1 ; taille -1..1 ; eth=(afr, asi, cau) ; det={détail: poids}"""
    V = V0.copy()
    def add(k, w):
        if abs(w) > 1e-4 and 'Ti/'+k in B0.files: i, d = cible_(k); V[i] += d*w
    tri = lambda v: {'min': max(0, 1-2*v), 'average': 1-abs(2*v-1), 'max': max(0, 2*v-1)}
    for a, wa in (('young', 1-age), ('old', age)):
        for e, we in zip(('african', 'asian', 'caucasian'), eth): add(f'E/{e}-{s}-{a}', wa*we/sum(eth))
        for m_, wm in tri(muscle).items():
            for w_, ww in tri(poids).items():
                add(f'U/{s}-{a}-{m_}-{w_}', wa*wm*ww); add(f'H/{s}-{a}-{m_}-{w_}-{"max" if taille > 0 else "min"}', wa*wm*ww*abs(taille)); add(f'P/{s}-{a}-{m_}-{w_}', wa*wm*ww*prop)
    for k, w in det.items():
        for q in ((k,) if 'Ti/D/'+k in B0.files else ('l-'+k, 'r-'+k)): add('D/'+q, w)
    return V
bl = lambda V: np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)*.1
def normales(V, F):
    n = np.cross(V[F[:, 2]]-V[F[:, 0]], V[F[:, 3]]-V[F[:, 1]]); N = np.zeros_like(V); [np.add.at(N, F[:, j], n) for j in range(4)]; return N/(np.linalg.norm(N, axis=1, keepdims=True)+1e-9)
# ------------------------------------------------ carte des positions dans l'UV (repères du visage sur le corps de base)
RES = 2048; FB = grp('body')
def carte():
    p = '/tmp/mh/pos.npy'
    if os.path.exists(p): return np.load(p)
    M = np.full((RES, RES, 7), np.nan, 'f4'); N = normales(V0, F0[FB]); lip = np.zeros(len(V0), 'f4')
    for t in ('mouth-upperlip-volume-incr', 'mouth-lowerlip-volume-incr'): i, d = cible_('D/'+t); q = np.linalg.norm(d, axis=1); lip[i] = np.maximum(lip[i], q/q.max())
    A = np.concatenate([V0, N, lip[:, None]], 1)
    for f, u in zip(F0[FB], U0[FB]):
        for tr in ((0, 1, 2), (0, 2, 3)):
            q = UV0[u[list(tr)]]*RES; q[:, 1] = RES-q[:, 1]; x0, y0 = np.floor(q.min(0)).astype(int)-2; x1, y1 = np.ceil(q.max(0)).astype(int)+3; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, RES), min(y1, RES)
            if x1 <= x0 or y1 <= y0: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]+.5; d = (q[1, 1]-q[2, 1])*(q[0, 0]-q[2, 0])+(q[2, 0]-q[1, 0])*(q[0, 1]-q[2, 1])
            if abs(d) < 1e-9: continue
            a = ((q[1, 1]-q[2, 1])*(xx-q[2, 0])+(q[2, 0]-q[1, 0])*(yy-q[2, 1]))/d; b = ((q[2, 1]-q[0, 1])*(xx-q[2, 0])+(q[0, 0]-q[2, 0])*(yy-q[2, 1]))/d; c = 1-a-b; e = 1.6/max(1, np.sqrt(abs(d))); ok = (a >= -e) & (b >= -e) & (c >= -e); vide = np.isnan(M[y0:y1, x0:x1, 0]); st = (a >= 0) & (b >= 0) & (c >= 0); w = ok & (vide | st)
            M[y0:y1, x0:x1][w] = (a[..., None]*A[f[tr[0]]]+b[..., None]*A[f[tr[1]]]+c[..., None]*A[f[tr[2]]])[w]
    np.save(p, np.nan_to_num(M, nan=-99)); return np.load(p)
R_ = np.random.default_rng(3); ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def bruit(beta, lo=0, hi=1e9, n=RES, ax=1, ay=1):
    f = np.fft.rfft2(R_.standard_normal((n, n)).astype('f4')); fy = np.fft.fftfreq(n)[:, None]*n*ay; fx = np.fft.rfftfreq(n)[None]*n*ax; r = np.hypot(fx, fy); r[0, 0] = 1; a = r**(-beta); a[(r < lo) | (r > hi)] = 0; a[0, 0] = 0; x = np.fft.irfft2(f*a, s=(n, n)); return np.clip((x-x.mean())/(x.std()+1e-9)*.18+.5, 0, 1).astype('f4')
HL = PC(np.radians([0, 18, 38, 52, 64, 76, 88, 100, 116, 140, 180]), [7.93, 7.95, 7.92, 7.74, 7.45, 7.30, 7.52, 7.46, 7.05, 6.72, 6.60])
def scalp(x, y, z, recul=0.): th = np.abs(np.arctan2(x, z-.15)); return y-(HL(th)+recul*np.exp(-(th/.6)**2))
def masques():
    P = carte(); x, y, z = P[..., 0], P[..., 1], P[..., 2]; ax = np.abs(x); av = (z > .75) & (y > 6) & (y < 8.6); m = {}; m['P'] = P; m['tete'] = y > 5.9
    t = np.clip((ax-.10)/.50, 0, 1); yb = 7.485+.058*np.sin(np.pi*np.clip(t*.80+.05, 0, 1))-.07*np.clip(t-.70, 0, 1); ep = .056*(1-.66*t)*ss(-.02, .10, t+.02); m['sourcil'] = (1-ss(.55, 1.15, np.abs(y-yb)/(ep+1e-4)))*av*(ax > .085)*(ax < .62)
    m['levre'] = ss(.30, .62, P[..., 6])*av; inl = np.exp(-((y-6.60)/.018)**2)*(ax < .26)*(z > 1.3); m['bouche'] = inl*av
    mou = ss(6.695, 6.73, y)*(1-ss(6.84, 6.90, y+.18*ax))*(1-ss(.27, .36, ax))*av; bou = (1-ss(.20, .30, ax))*(1-ss(6.44, 6.50, y))*ss(6.02, 6.16, y)*(z > .85); jo = ss(.30+.0, .52, ax+.35*(6.75-y))*(1-ss(6.72, 6.92, y-.55*np.clip(ax-.50, 0, 1)*2.2))*ss(5.95, 6.2, y+.25*np.clip(z-.2, 0, 1))*ss(.12, .30, z)*(y < 7.45); m['moustache'], m['bouc'], m['barbe'] = mou*(1-m['levre']), bou*(1-m['levre']), np.clip(jo+bou, 0, 1)*(1-m['levre'])*(y > 5.9)*(1-ss(.40, .52, ax*0+0))
    m['joue'] = np.exp(-(((ax-.46)/.17)**2+((y-6.98)/.17)**2))*av; m['nez'] = np.exp(-((x/.13)**2+((y-6.98)/.12)**2))*(z > 1.4); m['oeil'] = np.exp(-(((ax-.32)/.17)**2+((y-7.28)/.10)**2))*av; m['cerne'] = np.exp(-(((ax-.30)/.15)**2+((y-7.15)/.045)**2))*av; m['oreille'] = np.exp(-(((ax-.78)/.10)**2+((y-7.08)/.2)**2))*(y > 6.5)
    m['cheveu'] = ss(-.03, .09, scalp(x, y, z)+.05*(bruit(.6, 20)-.5)*2)*(y > 6.3); m['main'] = ss(3.9, 4.4, ax)*(y < 3.2)*(y > 0); m['ride'] = np.exp(-((y-7.80)/.13)**2)*(ax < .5)*av
    return m
_mq = None
TONS = dict(porcelaine='e8c4ae', clair='dcae90', rose='d9a184', dore='c99568', olive='b98a5f', mat='a5744b', brun='85563a', cafe='67402a', ebene='46291c', nuit='33201a')
rgb_ = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)], 'f4')
def peau(nom, ton='clair', sexe='male', age=0., poil='2a1a12', barbe=0., mou=0., bouc=0., crane=0., levres=None, fard=None, taches=0., sour=1., tatou=False, seed=0):
    global _mq
    if _mq is None: _mq = masques()
    m_ = _mq; b = rgb_(TONS[ton]); som = b.mean() < .40; g1, g2, g3 = bruit(1.4, 3), bruit(.8, 25), bruit(.1, 220); E = lambda a: a[..., None]
    c = b*(1+E((g1-.5)*.16+(g2-.5)*.14+(g3-.5)*.10)); sang = b*np.array([1.10, .70, .66]); z_ = np.clip(m_['joue']*(.55 if sexe == 'female' else .40)+m_['nez']*.45+m_['oreille']*.6+m_['main']*.25*g2, 0, 1)*(.55 if som else .8); c = c*(1-E(z_))+sang*E(z_)
    c = c*(1-E(m_['oeil']*(.16+.10*age)+m_['cerne']*(.10+.22*age))); lv = rgb_(levres) if levres else b*np.array([.86, .52, .50]) if not som else b*np.array([1.05, .70, .70]); w = m_['levre']*(.92 if levres else .62); c = c*(1-E(w))+lv*(1+E((g2-.5)*.3))*E(w); c = c*(1-E(m_['bouche']*.55))
    if fard: q = np.exp(-(((np.abs(m_['P'][..., 0])-.33)/.18)**2+((m_['P'][..., 1]-7.385)/.055)**2))*(m_['P'][..., 2] > .9); c = c*(1-E(q*.65))+rgb_(fard)*E(q*.65)
    if taches: q = ss(.70, .80, bruit(.2, 60, 160))*np.clip(m_['joue']+m_['nez'], 0, 1); c = c*(1-E(q*.45*taches))
    if age > .3: q = ss(.80, .92, bruit(.5, 40, 140))*age; c = c*(1-E(q*.10)); l = np.abs(np.sin(m_['P'][..., 1]*42+3*g1)); c = c*(1-E(m_['ride']*(l > .93)*.20*age))
    pl = rgb_(poil); br = bruit(.15, 90, 700, ax=.45); br2 = bruit(.1, 200); q = np.clip(m_['sourcil']*(.35+1.1*br)*sour, 0, .95); c = c*(1-E(q))+pl*E(q)
    q = np.clip(m_['barbe']*barbe+m_['moustache']*max(mou, barbe)+m_['bouc']*bouc, 0, 1)*(.25+1.1*br2); q = np.clip(q, 0, .92); c = c*(1-E(q))+pl*.85*E(q)
    if crane: q = np.clip(m_['cheveu']*crane*(.45+.9*br2), 0, .95); c = c*(1-E(q))+pl*.8*E(q)
    if tatou:
        x, y, z = [m_['P'][..., i] for i in range(3)]; s = np.sin(x*9+3*np.sin(y*5))*np.sin(y*8+2*np.sin(z*7)); q = (ss(.25, .32, s)+ss(.62, .66, np.abs(np.sin(y*14+z*6)))*.6)*((np.abs(x) > 2.1) & (np.abs(x) < 4.1) & (y > 1)); c = c*(1-E(np.clip(q, 0, 1)*.68))+np.array([.05, .08, .10])*E(np.clip(q, 0, 1)*.68)
    Image.fromarray((np.clip(c, 0, 1)*255).astype('u1')).save(f'{TH}/peau_{nom}.jpg', quality=84); return f'peau_{nom}.jpg'
def commun():
    """textures partagées : relief de peau, iris, cils, mèches, coques capillaires, tissus"""
    if os.path.exists(TH+'/ok'): return
    h = bruit(.3, 180)*.6+bruit(.8, 60)*.4; dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*1.1; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*1.1; n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n*.5+.5)*255).astype('u1')).resize((1024, 1024)).save(TH+'/peau_n.jpg', quality=85)
    global _mq; _mq = _mq or masques(); r = .50-.12*_mq['levre']-.10*_mq['nez']-.06*np.exp(-((_mq['P'][..., 1]-7.8)/.25)**2)*(_mq['P'][..., 2] > 1)+.12*(bruit(.5, 80)-.5); z = np.zeros_like(r); Image.fromarray((np.dstack([z, np.clip(r, 0, 1), z])*255).astype('u1')).resize((1024, 1024)).save(TH+'/peau_r.jpg', quality=82)
    k = 512; yy, xx = (np.mgrid[0:k, 0:k]+.5)/k*2-1; rr = np.hypot(xx, yy); an = np.arctan2(yy, xx); fib = np.interp((an/np.pi*.5+.5)*400 % 400, np.arange(401), np.append(R_.random(400), .5)); vn = bruit(.6, 8, n=k)
    for nm, a, b in (('brun', '4a2a14', '8a5a2a'), ('noir', '1d110b', '3f2616'), ('bleu', '3f668c', '9cc0d8'), ('vert', '45603a', '9aa865'), ('noisette', '6a4a20', 'a98a48'), ('gris', '5c6a72', 'a9b6bb')):
        bl_ = np.array([.90, .87, .84])*(1-.10*rr[..., None])-np.array([0, .10, .10])*(ss(.62, .72, vn)*ss(.5, 1, rr))[..., None]; ri = .47; t = np.clip(rr/ri, 0, 1); ir = rgb_(a)*(1-(fib*.7+.15)[..., None])+rgb_(b)*(fib*.7+.15)[..., None]; ir = ir*(1-.75*ss(.80, 1., t))[..., None]*(1-.35*ss(.6, .35, t))[..., None]; w = 1-ss(ri-.02, ri+.02, rr); c = bl_*(1-w[..., None])+ir*w[..., None]; c = c*ss(.185, .205, rr)[..., None]; Image.fromarray((np.clip(c, 0, 1)*255).astype('u1')).save(f'{TH}/oeil_{nm}.jpg', quality=90)
    # mèche : fibres verticales + alpha
    k = 512; f = bruit(.5, 6, n=k, ax=.35, ay=26); f2 = bruit(.1, 60, n=k, ax=.6, ay=60); yy, xx = np.mgrid[0:k, 0:k]/k; s = np.clip(.52+1.5*(f-.5)+.8*(f2-.5), .12, 1); bord = ss(0, .22, xx)*ss(0, .22, 1-xx); al = np.clip((bord*1.5+(f-.5)*1.6+(f2-.5)*.7-.35)*2.2, 0, 1); al *= 1-ss(.62, 1., yy+.55*(f-.5)*2+.2*(np.abs(xx-.5)*2)); Image.fromarray((np.dstack([s, s, s, al])*255).astype('u1')).save(TH+'/meche.png')
    for i in range(6): d = bruit(.05, 260); m_ = _mq['cheveu']; q = np.clip((d-(.40+.055*i))*9, 0, 1)*ss(.35+.05*i, .8, m_); c = np.clip(.45+.09*i+(d-.5)*.8, 0, 1); Image.fromarray((np.dstack([c, c, c, q])*255).astype('u1')).resize((1536, 1536)).save(f'{TH}/coque_{i}.png')
    k = 256; yy, xx = np.mgrid[0:k, 0:k]/k; al = np.zeros((k, k))
    for i in range(34): x0 = (i+.5)/34; cx = x0+.06*(yy**2)*np.sign(x0-.5); al = np.maximum(al, (np.abs(xx-cx) < .010*(1-yy))*1.)
    Image.fromarray((np.dstack([np.full((k, k), .04)]*3+[al])*255).astype('u1')).save(TH+'/cils.png'); open(TH+'/ok', 'w').write('1')
# ------------------------------------------------ matériaux
def hmat(nom, img_c=None, tint=None, rough=.5, nrm=None, rimg=None, alpha=False, sss=0., metal=0., spec=.5, nst=.6):
    M = bpy.data.materials.get(nom)
    if M: return M
    M = bpy.data.materials.new(nom); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs; L = nt.links.new; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; c = srgb(tint) if tint else (1, 1, 1, 1); I['Base Color'].default_value = c
    if img_c:
        t = img(nt, img_c, False); o = t.outputs['Color']
        if tint: x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; L(o, x.inputs[6]); x.inputs[7].default_value = c; o = x.outputs[2]
        L(o, I['Base Color']); alpha and L(t.outputs['Alpha'], I['Alpha'])
    if nrm: t = img(nt, nrm, True); q = nt.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nst; L(t.outputs['Color'], q.inputs['Color']); L(q.outputs[0], I['Normal'])
    if rimg: t = img(nt, rimg, True); s = nt.nodes.new('ShaderNodeSeparateColor'); L(t.outputs[0], s.inputs[0]); L(s.outputs[1], I['Roughness'])
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (.9, .35, .2); I['Subsurface Scale'].default_value = .008
    return M
def objet(nom, P, F, mats, mi=None, uv=None, lisse=True, coll=None):
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(p) for p in P.tolist()], [], [tuple(f) if f[2] != f[3] else tuple(f[:3]) for f in F.tolist()] if isinstance(F, np.ndarray) else F)
    if uv is not None: l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.concatenate([np.asarray(u if len(set(map(tuple, np.round(f_, 6).tolist() if 0 else [[q] for q in f_]))) == 4 else u[:3], 'f4') for u, f_ in zip(uv, F)]).ravel())
    [me.materials.append(m) for m in mats]; mi is not None and me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', [lisse]*len(me.polygons)); me.update(); o = bpy.data.objects.new(nom, me); (coll or bpy.context.scene.collection).objects.link(o); return o
def sous(V, fi, P=None):
    """extrait un sous-maillage : renvoie (idx sommets, faces renumérotées, uv par face)"""
    F = F0[fi]; idx = np.unique(F); r = np.full(len(V0), -1); r[idx] = np.arange(len(idx)); return idx, r[F], UV0[U0[fi]]
# ------------------------------------------------ cheveux
def tete_bvh(V): idx, F, _ = sous(V, FB); P = bl(V)[idx]; return BVHTree.FromPolygons([Vector(p) for p in P], [tuple(f) for f in F.tolist()])
def racines(V, n, filtre=None, seed=1, recul=0.):
    rg = np.random.default_rng(seed); c = V0[F0[FB]].mean(1); ok = (scalp(c[:, 0], c[:, 1], c[:, 2], recul) > .04) & (c[:, 1] > 6.4)
    if filtre is not None: ok &= filtre(c)
    fi = FB[ok]; Pn = bl(V); a = np.linalg.norm(np.cross(Pn[F0[fi, 2]]-Pn[F0[fi, 0]], Pn[F0[fi, 3]]-Pn[F0[fi, 1]]), axis=1); k = rg.choice(len(fi), n, p=a/a.sum()); w = rg.dirichlet((1, 1, 1, 1), n); p = (Pn[F0[fi[k]]]*w[..., None]).sum(1); N = normales(Pn, F0[FB]); nn = (N[F0[fi[k]]]*w[..., None]).sum(1); q = (V0[F0[fi[k]]]*w[..., None]).sum(1); return p, nn/np.linalg.norm(nn, axis=1, keepdims=True), q, rg
def meches(V, nom, mat_, n, peigne, long_, grav=.25, larg=.020, marge=(.004, .014), seg=8, boucle=0., filtre=None, seed=1, bvh=None, coll=None, recul=0., tube=None, bout=None, colle=0., jusque=7.35):
    """peigne(q)->direction (repère Blender) ; long_(q)->longueur m"""
    V_ech = float(V[FB_v()][:, 1].max()/V0[FB_v()][:, 1].max())*.1; p, nn, q, rg = racines(V, n, filtre, seed, recul); bvh = bvh or tete_bvh(V); P, F, U = [], [], []
    for i in range(n):
        x = Vector(p[i]); no = Vector(nn[i]); L = float(long_(q[i]))*rg.uniform(.82, 1.12); mg = rg.uniform(*marge); d = Vector(peigne(q[i], rg)).normalized(); d = (d-no*d.dot(no)*.85+no*.18).normalized(); pts = [x-no*.002]; ph = rg.uniform(0, 6.28); st = L/seg; cur = x+no*mg*.5; nr = [no]
        for s in range(seg):
            g = min(1, grav*(1+s*.35)); d = (d*(1-g)+Vector((0, 0, -1))*g).normalized()
            if bout is not None: t = Vector(bout)-cur; d = (d*.55+t.normalized()*.45).normalized() if t.length > st else d
            c = cur+d*st
            if boucle: c += Vector((math.cos(ph+s*1.9), math.sin(ph+s*1.9), 0))*boucle
            h = bvh.find_nearest(c); no2 = no
            if h[0] is not None:
                v = c-h[0]; di = v.length*(1 if v.dot(h[1]) > 0 else -1)
                if di < mg: c = h[0]+h[1]*mg; no2 = h[1]
                elif colle and di < .09 and c.z > V_ech*jusque: c = c.lerp(h[0]+h[1]*mg, colle); no2 = h[1]
                elif di < .05: no2 = h[1]
            d = (c-cur).normalized() if (c-cur).length > 1e-5 else d; cur = c; pts.append(c); nr.append((nr[-1]*.4+no2*.6).normalized())
        b = len(P)
        if tube:
            for s, c in enumerate(pts):
                t = (pts[min(s+1, seg)]-pts[max(s-1, 0)]).normalized(); a = t.cross(nr[s]).normalized(); e = t.cross(a); r = tube*(1-.45*(s/seg)**3)*(1+.16*(s % 2))
                P += [tuple(c+(a*math.cos(w)+e*math.sin(w))*r) for w in [TAU_*k/6 for k in range(6)]]
            for s in range(seg): F += [(b+s*6+k, b+s*6+(k+1) % 6, b+s*6+6+(k+1) % 6, b+s*6+6+k) for k in range(6)]; U += [[(k/6*.4+.3, s/seg*.5), ((k+1)/6*.4+.3, s/seg*.5), ((k+1)/6*.4+.3, (s+1)/seg*.5), (k/6*.4+.3, (s+1)/seg*.5)] for k in range(6)]
        else:
            tw = rg.uniform(-.35, .35); w0 = larg*rg.uniform(.7, 1.3)
            for s, c in enumerate(pts): t = (pts[min(s+1, seg)]-pts[max(s-1, 0)]).normalized(); a = t.cross(nr[s]).normalized(); a = (a+nr[s]*tw).normalized(); w = w0*(1-.35*s/seg)/2; P += [tuple(c-a*w), tuple(c+nr[s]*w*.30), tuple(c+a*w)]
            for s in range(seg):
                for k in (0, 1): F.append((b+s*3+k, b+s*3+k+1, b+s*3+4+k, b+s*3+3+k)); v0, v1 = 1-s/seg, 1-(s+1)/seg; U.append([(k/2, v0), ((k+1)/2, v0), ((k+1)/2, v1), (k/2, v1)])
    return objet(nom, np.array(P), np.array(F), [mat_], None, U, True, coll)
TAU_ = 2*math.pi
COULEURS = dict(noir='0f0c0b', noir_bleute='10131f', brun_fonce='1d130d', brun='2c1b11', chatain='4a2f1c', chatain_clair='6b4729', noisette='7d5530', caramel='96683a', blond_fonce='a07c48', blond='c49c5e', blond_clair='dcbd84', platine='ece2cc', roux='a0431a', auburn='6a2316', acajou='4c1418', gris='7e7c7a', argent='b4b4b6', blanc='e6e5e2', rouge='b01822', bordeaux='5e1024', rose='e0628e', rose_pale='edb0c2', violet='6b35a0', lavande='a691cf', bleu='1f58b8', turquoise='1ba6ac', vert='2f8c42', vert_fluo='86c92c', orange='e2701c')
def coques(V, nom, teinte_, h, n=6, coll=None, bosse=0., recul=0.):
    c = V0[F0[FB]].mean(1); fi = FB[(scalp(c[:, 0], c[:, 1], c[:, 2], recul) > -.10) & (c[:, 1] > 6.35)]; idx, F, uv = sous(V, fi); P = bl(V); N = normales(P, F0[FB])[idx]; q = V0[idx]; k = ss(-.02, .30, scalp(q[:, 0], q[:, 1], q[:, 2], recul)); PP, FF, UU, MI = [], [], [], []; rg = np.random.default_rng(5); bo = 1+bosse*np.sin(q[:, 0]*9+1)*np.sin(q[:, 1]*8)*np.sin(q[:, 2]*7)
    for i in range(n): PP.append(P[idx]+N*(h*(i+1)/n*k*bo+.0012)[:, None]); FF.append(F+i*len(idx)); UU += list(uv); MI += [i]*len(F)
    ms = [hmat(f'cheveu_coque{min(i*6//n, 5)}_{teinte_}', f'humains/coque_{min(i*6//n, 5)}.png', teinte_, .75, alpha=True) for i in range(n)]; return objet(nom, np.concatenate(PP), np.concatenate(FF), ms, MI, UU, True, coll)
def coiffure(V, nom, st, teinte_, coll=None, seed=1):
    import coupes; return coupes.coiffe(V, nom, st, COULEURS.get(teinte_, teinte_), coll, seed)
_fbv = None
def FB_v():
    global _fbv
    if _fbv is None: _fbv = np.unique(F0[FB])
    return _fbv
def tete_arriere(V): P = bl(V)[FB_v()]; return P[P[:, 2] > P[:, 2].max()-.17][:, 1].max()
def queue(a, nom, m_, coll, seed, bv):
    rg = np.random.default_rng(seed); P, F, U = [], [], []; seg = 10
    for i in range(70):
        ph = rg.uniform(0, 6.28); r = rg.uniform(.002, .022); w0 = .022; b = len(P); L = rg.uniform(.22, .30)
        for s in range(seg+1): t = s/seg; e = math.sin(math.pi*min(1, t*1.15+.12)); c = a+Vector((math.cos(ph)*r*e, .012+.045*math.sin(t*1.9)+math.sin(ph)*r*e, -L*t**1.25)); A = Vector((-math.sin(ph), math.cos(ph), 0)); w = w0*(1-.4*t)/2; no = Vector((math.cos(ph), math.sin(ph), 0)); P += [tuple(c-A*w), tuple(c+no*w*.3), tuple(c+A*w)]
        for s in range(seg):
            for k in (0, 1): F.append((b+s*3+k, b+s*3+k+1, b+s*3+4+k, b+s*3+3+k)); v0, v1 = 1-s/seg, 1-(s+1)/seg; U.append([(k/2, v0), ((k+1)/2, v0), ((k+1)/2, v1), (k/2, v1)])
    return objet(nom, np.array(P), np.array(F), [m_], None, U, True, coll)
# ------------------------------------------------ assemblage du corps
def yeux(V, nom, iris, coll):
    P = bl(V); O = []; ms = [hmat('iris_'+iris, f'humains/oeil_{iris}.jpg', None, .06, spec=.6)]
    for g in ('helper-l-eye', 'helper-r-eye'):
        idx, F, _ = sous(V, grp(g)); p = P[idx]; c = (p.min(0)+p.max(0))/2; r = (p[:, 2].max()-p[:, 2].min())/2; uv = [[((p[j, 0]-c[0])/r*.5+.5, (p[j, 2]-c[2])/r*.5+.5) for j in f] for f in F]; O.append(objet(nom+g[6:], p, F, ms, None, uv, True, coll))
    fi = np.concatenate([grp(f'helper-{s}-eyelashes-{k}') for s in 'lr' for k in (1, 2)]); idx, F, uv = sous(V, fi); O.append(objet(nom+'_cils', P[idx], F, [hmat('cils', 'humains/cils.png', None, .6, alpha=True)] if False else [hmat('cils_noirs', None, '120c0a', .6)], None, uv, True, coll)); return O
