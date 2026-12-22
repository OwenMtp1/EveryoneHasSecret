"""Relief, mer, lac, montagnes, forêts et réseau routier. python3 zones/monde.py -> export/monde.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import plan as PL
from plan import *
# --------- panneaux d'arbres (images fabriquées)
def cartes():
    from PIL import Image, ImageDraw, ImageFilter
    f = os.path.join(TEX, 'foret.png')
    r = random.Random(4); im = Image.new('RGBA', (2048, 1024), (40, 62, 30, 0)); d = ImageDraw.Draw(im)
    for k in range(2): # sapins
        x0 = 256+k*512; d.polygon([(x0-9, 1020), (x0+9, 1020), (x0+3, 60), (x0-3, 60)], (74, 56, 40, 255))
        for i in range(2600):
            t = r.random()**.75; y = 30+t*930; w = (8+t*215)*(.72+.28*abs(math.sin(t*34+k))); s = r.choice((-1, 1)); a = r.random()**.6; x = x0+s*w*a; c = r.uniform(.55, 1.15)*(.72+.4*a); L = 10+24*t; d.line([(x, y), (x+s*L, y+L*.62)], (int(44*c), int(74*c), int(42*c), 255), r.choice((3, 4, 5)))
    for k in range(2): # feuillus
        x0 = 1280+k*512; d.polygon([(x0-16, 1020), (x0+16, 1020), (x0+7, 520), (x0-7, 520)], (88, 70, 52, 255)); [d.line([(x0, 640), (x0+dx, 360+abs(dx)*.4)], (88, 70, 52, 255), 9) for dx in (-120, -60, 70, 130)]; B = [(x0+r.uniform(-130, 130), r.uniform(190, 560), r.uniform(70, 125)) for _ in range(13)]
        for bx, by, br in B:
            for i in range(620): a = r.uniform(0, 6.28); q = br*r.random()**.5; x, y = bx+q*math.cos(a), by+q*math.sin(a)*.8; c = (1.12-.5*(y-by+br)/(2*br))*r.uniform(.72, 1.14); s = r.uniform(4, 10); p = (92, 118, 48) if k else (70, 104, 44); d.ellipse([x-s, y-s*.7, x+s, y+s*.7], tuple(int(min(255, v*c)) for v in p)+(255,))
    im = Image.merge('RGBA', [c.point(lambda v: min(255, int(v*1.55))) for c in im.split()[:3]]+[im.split()[3]]); im.save(f)
cartes(); MF = hmat('foret', 'foret.png', None, .95, alpha=True)
def carte_arbre(nom, cell, w, h):
    P, F, U = [], [], []
    for a in (0, 60, 120): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); n = len(P); P += [(-w*c, -w*s, 0), (w*c, w*s, 0), (w*c, w*s, h), (-w*c, -w*s, h)]; F.append((n, n+1, n+2, n+3)); U += [(cell/4, 0), ((cell+1)/4, 0), ((cell+1)/4, 1), (cell/4, 1)]
    me = bpy.data.meshes.new(nom); me.from_pydata(P, [], F); l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', U[i]) for i in range(len(U))]; me.materials.append(MF); me.normals_split_custom_set_from_vertices([(0, 0, 1)]*len(P)); return me
AR = [carte_arbre('arbre_carte_%d' % i, i, w, h) for i, (w, h) in enumerate(((2.9, 11.5), (2.7, 10.5), (3.3, 6.8), (3.4, 7.4)))]
# --------- relief
E_ = 9.; xs, ys = np.arange(-1160, 1262, E_), np.arange(-860, 1010, E_); Xg, Yg = np.meshgrid(xs, ys); Zg = PL.sol(Xg, Yg); nx, ny = len(xs), len(ys)
ville = (np.abs(Xg) < 80) & (np.abs(Yg) < 64); plat = np.abs(Zg) < .02; Zg = np.where(plat, -.13, Zg); port = (Xg > 215) & (Xg < 585) & (Yg < -488) & (Yg > -616); Zg = np.where(ville, -.4, Zg)
P = np.stack([Xg, Yg, Zg], -1).reshape(-1, 3); I = np.arange(nx*ny).reshape(ny, nx); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); zc = P[F].mean(1); F = F[zc[:, 2] > -9]; me = bpy.data.meshes.new('relief'); me.from_pydata(P.tolist(), [], F.tolist())
gz = np.gradient(Zg, E_); pente = np.hypot(*gz); her = np.array([.225, .30, .115]); her2 = np.array([.30, .32, .15]); roc = np.array([.36, .335, .30]); neige = np.array([.86, .88, .92]); sab = np.array([.78, .66, .46]); foret = np.array([.13, .19, .085]); n1, n2 = fbm(Xg, Yg, .02, 4, 5), fbm(Xg, Yg, .006, 3, 6); mix_ = lambda a, b, t: a*(1-t[..., None])+b*t[..., None]
c = mix_(np.broadcast_to(her, (*Xg.shape, 3)), her2, np.clip(n2*1.4-.2, 0, 1)); c = mix_(c, foret, ss(6, 40, Zg)*.85); c = mix_(c, roc, np.maximum(ss(.72, 1.15, pente+n1*.45), ss(135, 185, Zg+n1*40))); c = mix_(c, neige, ss(172, 200, Zg+n1*30)*ss(1.3, .7, pente)); c = mix_(c, sab, ss(-484, -494, Yg)*(np.abs(Zg) < 14)); lac_ = ss(1.32, 1.12, np.sqrt(((Xg-LAC[0])/LAC[2])**2+((Yg-LAC[1])/LAC[3])**2)); c = mix_(c, np.array([.42, .36, .26]), lac_*(Zg < 1.5)); c = c*(.82+.36*n1[..., None])
urb = ss(18, 0, np.maximum(np.abs(Xg)-82, np.abs(Yg)-67)); c = mix_(c, np.array([.30, .30, .30]), urb)
at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([c.reshape(-1, 3), np.ones((len(P), 1))], 1).astype('f4').ravel()); me.polygons.foreach_set('use_smooth', [True]*len(F)); uv = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', (P[li][:, :2]/7).astype('f4').ravel())
from PIL import Image
im = np.asarray(Image.open(os.path.join(TEX, 'grass_c.jpg')).convert('L').resize((512, 512)), 'f4'); im = np.clip(im/im.mean()*150, 0, 255); Image.fromarray(im.astype('u1')).convert('RGB').save(os.path.join(TEX, 'terrain_c.jpg'), quality=88)
M_ = bpy.data.materials.new('terrain'); M_.use_nodes = True; nt = M_.node_tree; b_ = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, 'terrain_c.jpg')); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(v.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = .95
me.materials.append(M_); o = bpy.data.objects.new('relief', me); C['01_rues'].objects.link(o)
b = MB('eaux', C['06_mobilier_urbain']); 
E2 = MB('mer', C['01_rues']); E2.face([(-4200, -4200, -1.55), (4200, -4200, -1.55), (4200, 4200, -1.55), (-4200, 4200, -1.55)], 'eau'); lx, ly, ra, rb = LAC; E2.face([(lx+ra*1.25*math.cos(a), ly+rb*1.25*math.sin(a), -.35) for a in np.linspace(0, 6.283, 40)[:-1]], 'eau'); E2.build()
# --------- routes
def pres_autre(k, x, y, m_):
    for q in ROUTES_:
        if q != k and dist(q, [x], [y])[0][0] < TYPES[PL.ROUTES[q][0]][0]+m_: return True
    return False
ROUTES_ = PL.ROUTES; b = MB('routes', C['01_rues']); arbres, lamp = [], []
for ik, (k, (ty, _)) in enumerate(ROUTES_.items()):
    A, z = AXES[k], ALT[k]; w, tr, mt = TYPES[ty]; T_ = np.gradient(A, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N_ = np.stack([-T_[:, 1], T_[:, 0]], 1); e = .004+ik*.0035 if ty not in ('montagne',) else .02; n = len(A); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; sz = D[mt]['size'] or 4
    pt = lambda i, o, h=0: (*(A[i]+N_[i]*o), float(z[i])+e+h); q4 = lambda i, o0, o1, h, m_, h1=None, u=None: b.face([pt(i, o0, h), pt(i+1, o0, h), pt(i+1, o1, h if h1 is None else h1), pt(i, o1, h if h1 is None else h1)][::-1], m_, u)
    for i in range(n-1):
        U_ = [(o/sz, L[j]/sz) for j, o in ((i, w), (i+1, w), (i+1, -w), (i, -w))]; b.face([pt(i, -w), pt(i, w), pt(i+1, w), pt(i+1, -w)][::-1], mt, [(o/sz, L[j]/sz) for j, o in ((i, -w), (i, w), (i+1, w), (i+1, -w))][::-1]); cx, cy = (A[i]+A[i+1])/2; croise = pres_autre(k, cx, cy, 1.0)
        if not croise:
            if ty == 'avenue': [q4(i, s*.16-.05, s*.16+.05, .004, 'paint_yel') for s in (1, -1)]; i % 3 == 0 and [q4(i, s*3.5-.06, s*3.5+.06, .004, 'paint_line') for s in (1, -1)]
            elif ty == 'boulevard': q4(i, -1.5, 1.5, .16, 'herbe'); [q4(i, *sorted((s*1.5, s*1.75)), .17, 'curb') for s in (1, -1)]; [q4(i, s*1.75, s*1.76, 0, 'curb', .17) for s in (1, -1)]; i % 3 == 0 and [q4(i, s*5.7-.06, s*5.7+.06, .004, 'paint_line') for s in (1, -1)]; [q4(i, s*9.2-.05, s*9.2+.05, .004, 'paint_line') for s in (1, -1)]; i % 4 == 0 and arbres.append((cx, cy, .1, 't'))
            elif ty == 'rue': i % 3 == 0 and q4(i, -.07, .07, .004, 'paint_line')
            elif ty == 'montagne':
                q4(i, -.07, .07, .004, 'paint_yel'); [q4(i, s*(w-.3)-.06, s*(w-.3)+.06, .004, 'paint_line') for s in (1, -1)]
                for s in (1, -1): # glissière côté vide
                    ex = A[i]+N_[i]*s*(w+14)
                    if PL.sol(np.array([ex[0]]), np.array([ex[1]]))[0] < z[i]-3: q4(i, s*(w+.5), s*(w+.5)+.02, .42, 'metal', .74); i % 2 == 0 and b.box(*(lambda p: (p[0]-.05, p[0]+.05, p[1]-.05, p[1]+.05, p[2]-.1, p[2]+.7))(pt(i, s*(w+.6))), 'metal')
        if tr:
            for s in (1, -1):
                mx, my = A[i]+N_[i]*s*(w+tr/2); 
                if pres_autre(k, mx, my, 1.2) or (abs(mx) < 84 and abs(my) < 69): continue
                h = .15; o0, o1 = s*w, s*(w+tr); f = lambda oa, ob, ha, hb, m_: b.face((lambda Q: Q if s > 0 else Q[::-1])([pt(i, oa, ha), pt(i+1, oa, ha), pt(i+1, ob, hb), pt(i, ob, hb)][::-1]), m_); f(o0, o0+s*.01, 0, h, 'curb'); f(o0, o0+s*.18, h, h, 'curb')
                if ty in ('residentiel', 'boulevard') : f(o0+s*.18, o0+s*(tr*.42), h, h, 'herbe'); f(o0+s*tr*.42, o1, h, h, 'sidewalk')
                else: f(o0+s*.18, o1, h, h, 'sidewalk')
                f(o1, o1+s*.02, h, -.1, 'concrete')
                if ty != 'montagne' and i % (7 if ty != 'residentiel' else 6) == 3: p = A[i]+N_[i]*s*(w+.75); arbres.append((p[0], p[1], h, 'r' if ty == 'residentiel' else 'v'))
                if i % 8 == 7 and (s > 0) == (i % 16 == 7): p = A[i]+N_[i]*s*(w+.6); lamp.append((p[0], p[1], h, math.degrees(math.atan2(-N_[i][1]*s, -N_[i][0]*s))+90))
    # passages piétons aux bouts de rue
b.build()
sl = mk('lampadaire', streetlight, U); [put(sl, U, x, y, a, 1., z) for x, y, z, a in lamp]
tv = [mk('arbre_ville_%d' % i, tree, T, i+11, h, n, l) for i, (h, n, l) in enumerate(((7.4, 2600, 'leaf'), (6.2, 2200, 'leaf2'), (8.6, 3000, 'leaf')))]
D['leaf3'] = dict(D['leaf'], tint='a8542c'); te = mk('arbre_erable', tree, T, 21, 7., 2600, 'leaf3'); r = random.Random(3)
for i, (x, y, z, q) in enumerate(arbres): put(te if q == 'r' and i % 2 else tv[i % 3], T, x, y, r.uniform(0, 360), r.uniform(.75, 1.05), z)
# --------- forêts et bosquets
PADS = [(-90, 90, -75, 75), (-460, -190, 8, 215), (230, 495, -235, -5), (90, 460, 165, 350), (-475, -290, -210, -45), (-260, -40, -350, -160), (215, 590, -620, -480), (560, 1100, -420, 420), (-900, -485, 20, 360), (-270, -50, -660, -480)]
libre = lambda x, y: not any(a < x < b_ and c_ < y < d_ for a, b_, c_, d_ in PADS); R_ = np.random.default_rng(8); N = 9000; X_ = R_.uniform(-1050, 1120, N*3); Y_ = R_.uniform(-470, 900, N*3); H_ = PL.sol(X_, Y_); dm = np.full(len(X_), 1e9)
for k in ROUTES_: d_, _ = dist(k, X_, Y_); dm = np.minimum(dm, d_-TYPES[PL.ROUTES[k][0]][0]-TYPES[PL.ROUTES[k][0]][1])
den = fbm(X_, Y_, .009, 3, 4); lq = np.sqrt(((X_-LAC[0])/LAC[2])**2+((Y_-LAC[1])/LAC[3])**2); pe = np.abs(PL.sol(X_+3, Y_)-H_)/3+np.abs(PL.sol(X_, Y_+3)-H_)/3; nb = 0
for x, y, h, d_, q, l_, p_ in zip(X_, Y_, H_, dm, den, lq, pe):
    if d_ < 4 or not libre(x, y) or h > 165 or h < -.3 or l_ < 1.2 or p_ > 1.5: continue
    mont = h > 3 or y > 400
    if q < (.34 if mont else .56): continue
    i = (int(x*7+y*3) % 2) if h > 18 or (mont and q > .5) else 2+int(x*7+y*3) % 2; put(AR[i], T, float(x), float(y), float(R_.uniform(0, 360)), float(R_.uniform(.7, 1.25)), float(h)-.15); nb += 1
print('arbres', nb)
# rochers, herbes hautes, ponton, bancs du lac
def roc(b, s=1): b.soft(-1.2, 1.1, -.9, .95, -.4, .95, 'roche', .55, 9)
rk = mk('rocher', roc, U)
for i in range(70): x, y = R_.uniform(-900, 700), R_.uniform(440, 860); d_ = min(dist(k, [x], [y])[0][0] for k in ('route_montagne', 'chemin_lac')); h = float(PL.sol(np.array([x]), np.array([y]))[0]); d_ > 9 and h > 0 and put(rk, U, x, y, R_.uniform(0, 360), tuple(R_.uniform(.6, 2.6, 3)), h-.2)
b = MB('ponton', C['01_rues']); b.push(-103, 505, 0, 180-8); [b.box(0, 26, -1.1+i*.37, -.78+i*.37, .28, .34, 'deck') for i in range(6)]; [b.cyl(x, y, -3, 1.0, .09, 'wood', 8) for x in np.arange(2, 27, 4) for y in (-1.15, 1.15)]; b.box(20, 27, -3, 3, .28, .34, 'deck'); b.pop(); b.build()
def barque(b): b.grid([[(x, y*(1-abs(x/2.0)**2.6)*.75, .5*(abs(y)**1.7)+.12*(abs(x)/2)**2-.12) for y in np.linspace(-1, 1, 9)] for x in np.linspace(-1.95, 1.95, 13)], 'bois_c', True); [b.box(x-.12, x+.12, -.62, .62, .22, .26, 'wood') for x in (-.7, .5)]
bq = mk('barque', barque, U); put(bq, U, -128, 502.5, 60, 1., -.28); put(bq, U, -124, 513, 10, 1., -.28)
bn = mk('banc', bench, U); [put(bn, U, x, y, a, 1., float(PL.sol(np.array([x]), np.array([y]))[0])) for x, y, a in ((-80, 480, 90), (-90, 552, 120), (52, 781, 180), (46, 781, 180))]
# plage : parasols, serviettes, poste de secours, promenade en bois
b = MB('promenade', C['01_rues']); [b.box(-480, 215, -489+i*.42, -489+i*.42+.39, .0, .16, 'deck') for i in range(11)]; b.build()
def parasol(b, c): b.cyl(0, 0, 0, 2.1, .025, 'p_white', 8); lathe(b, [(1.25, 1.72), (.8, 2.0), (.3, 2.16), (.02, 2.2)], c, 12); b.push(1.2, .3, .02, 12); b.box(-.45, .45, -.95, .95, 0, .02, 'rouge_v' if c != 'rouge_v' else 'jaune_v'); b.pop()
ps = [mk('parasol_%d' % i, parasol, U, c) for i, c in enumerate(('rouge_v', 'bleu_v', 'jaune_v', 'vert_v'))]
for i in range(64): x, y = R_.uniform(-460, 190), R_.uniform(-545, -500); (-275 < x < -45) or put(ps[i % 4], U, x, y, R_.uniform(0, 360), 1., float(PL.sol(np.array([x]), np.array([y]))[0])-.02)
def secours(b): [b.tube([(x, y, 0), (x*.8, y*.8, 2.4)], .07, 'p_white', 7) for x in (-1.2, 1.2) for y in (-1.2, 1.2)]; b.box(-1.3, 1.3, -1.3, 1.3, 2.4, 2.5, 'deck'); b.box(-1.1, 1.1, -.2, 1.1, 2.5, 4.3, 'rouge_v'); b.box(-1.4, 1.4, -1.4, 1.3, 4.3, 4.42, 'p_white'); b.box(-.7, .7, -.22, -.19, 3.1, 4., 'glass_car'); cloture_(b)
def cloture_(b): [b.tube([(-1.3, -1.3, z), (1.3, -1.3, z)], .025, 'p_white', 6) for z in (2.9, 3.3)]; [b.box(-.35, .35, -1.6-i*.22, -1.45-i*.22, 2.25-i*.27, 2.3-i*.27, 'deck') for i in range(9)]
sc = mk('poste_secours', secours, U); [put(sc, U, x, -520, 0, 1., float(PL.sol(np.array([x]), np.array([-520.]))[0])) for x in (-400, -20, 130)]
blip('nature', 'Lac des Pins', -100, 505, .4); blip('nature', "Plage d'Argent", -330, -510); blip('nature', 'Belvédère du sommet', 20, 789, float(ALT['route_montagne'].max())*0+float(np.interp(0, [0], [PL.sol(np.array([20.]), np.array([789.]))[0]])))
garer('toutterrain_rok', 30, 797, 0, float(PL.sol(np.array([30.]), np.array([793.]))[0])+.2); garer('velo_ville', -150, 423, 30, .3); garer('moto_cross', -92, 462, 80, .3); garer('quad_dune', -360, -497, 0, 0)
g = 2.8  # circulation : boucles à droite
off = lambda P_, o: [[*(p+np.array([t[1], -t[0]])*o)] for p, t in zip(P_, (lambda G: G/np.linalg.norm(G, axis=1)[:, None])(np.gradient(P_, axis=0)))]
av = lisse([(-480, 0), (480, 0)], 12); tour = lisse([(-476, -3), (476, -3), (476, -465), (-476, -465), (-476, -4)][:], 12)
auto(off(lisse([(-480, 0), (0, 0), (480, 0), (480, -468), (0, -468), (-480, -468), (-480, -1)], 10), 2.9), 7, 11); auto(off(lisse([(480, 0), (0, 0), (-480, 0), (-480, -468), (0, -468), (480, -468), (480, -1)], 10), 2.9), 7, 11); auto(off(lisse([(0, 0), (0, 220), (480, 220), (480, 0), (1, 0)], 8), 2.0), 3, 8)
fini('monde', [dict(nom='Mont Sapin', p=[60, 700]), dict(nom="Plage d'Argent", p=[-380, -530]), dict(nom='Lac des Pins', p=[-190, 500])])
