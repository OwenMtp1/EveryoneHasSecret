"""Outils : matériaux PBR + constructeur de maillage. Unités = mètres, Z vers le haut.
Repère local d'une façade : u = le long du mur, n = vers l'extérieur, z = haut."""
import bpy, math, os, random, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, '..', 'textures')
rng = random.Random(42)
# nom : (texture, teinte hex, taille du motif en m, rugosité×, métal, relief)
D = {}
def m(n, tex=None, tint='ffffff', size=2., rough=None, metal=0., bump=1., alpha=None, emit=0., glass=False): D[n] = dict(tex=tex, tint=tint, size=size, rough=rough, metal=metal, bump=bump, alpha=alpha, emit=emit, glass=glass)
m('asphalt', 'asphalt', size=4); m('sidewalk', 'sidewalk', size=3); m('curb', 'concrete', 'c9c7c2', 2); m('concrete', 'concrete', size=3); m('concrete_d', 'concrete', '8d8b88', 3)
m('grass', 'grass', size=3); m('dirt', 'dirt', size=2); m('gravel', 'gravel', size=3); m('bark', 'bark', size=1); m('deck', 'deck', size=1.6)
m('brick_red', 'brick_red'); m('brick_tan', 'brick_tan'); m('brick_dark', 'brick_dark'); m('brick_white', 'brick_tan', 'f2efe8', 2)
m('stucco', 'stucco', size=3); m('stucco_o', 'stucco', 'e0a878', 3); m('stucco_b', 'stucco', '9fb4bd', 3); m('stone', 'stone', size=2.4); m('metro', 'metro', size=1.2)
m('plaster', 'plaster', size=3); m('plaster_g', 'plaster', 'b9c4c4', 3); m('plaster_b', 'plaster', '6f8ba0', 3); m('plaster_t', 'plaster', 'd9b48c', 3); m('plaster_s', 'plaster', '8fa088', 3)
m('parquet', 'parquet', size=2); m('wood', 'wood', size=1.2); m('wood_l', 'wood_light', size=1.2); m('wood_w', 'painted', 'f2f0ea', 1); m('tile', 'tile_floor', size=1.2); m('vinyl', 'vinyl', size=1.2); m('ceiling', 'ceiling', size=1.2); m('carpet', 'carpet', size=2)
m('fab_g', 'fabric', '7d8790', .5); m('fab_b', 'fabric', '3f5872', .5); m('fab_r', 'fabric', 'a8492f', .5); m('fab_w', 'fabric', 'f0ece2', .5); m('fab_y', 'fabric', 'd0a040', .5); m('fab_k', 'fabric', '2b2d31', .5)
m('metal', 'metal', size=1, metal=1.); m('shutter', 'shutter', size=1.2, metal=.6)
for k, c in dict(black='1d1f21', white='ececea', green='2d5a43', red='a8322a', blue='27507f', yellow='d9a520', gray='7f8488', cream='ddd2b8', brown='4d3a2c').items(): m('p_'+k, 'painted', c, 1)
m('rubber', tint='141415', rough=.85); m('plastic_k', tint='1c1d1f', rough=.45); m('plastic_w', tint='dcdcd8', rough=.4); m('chrome', tint='d5d8da', rough=.12, metal=1); m('leaf', tint='4f7030', rough=.6); m('leaf2', tint='6b8238', rough=.6); m('ceramic', tint='f1f1ee', rough=.08); m('skinny', tint='caa27a', rough=.6)
m('glass', tint='dfe8e8', glass=True); m('verre_ext', tint='3b4a55', rough=.04); m('verre_int', tint='dfe8e8', glass=True); m('glass_car', tint='11171a', rough=.04); m('water', tint='7fa5a8', rough=.05); m('void', tint='14161a', rough=.9); m('mirror', tint='e8ecee', rough=.02, metal=1)
for k, c in dict(red='8e1b1b', blue='1d3f6e', white='e3e4e2', black='101214', silver='9ba0a4', yellow='d79a16', green='2f4d3d').items(): m('car_'+k, tint=c, rough=.22)
m('paint_line', 'paint_white', size=2); m('paint_yel', 'paint_white', 'e2ae36', 2); m('products', 'products.jpg', size=0, rough=.45); m('posters', 'posters.jpg', size=0, rough=.5); m('screen', 'posters.jpg', size=0, emit=1.6)
m('lamp', tint='fff2dc', emit=9.); m('lamp_c', tint='f1f6ff', emit=7.); m('lamp_r', tint='ff2a1c', emit=5.); m('lamp_g', tint='35ff8a', emit=5.); m('lamp_a', tint='ffb040', emit=5.); m('neon_p', tint='ff3a86', emit=3.2); m('neon_b', tint='4aa8ff', emit=3.5); m('sign_w', tint='fbfaf4', emit=.6); m('head', tint='eef2f5', rough=.08); m('tail', tint='a81410', rough=.12)
for k in 'oil crack grime manhole graffiti'.split(): m('d_'+k, 'd_'+k+'.png', size=0, rough=.8, alpha=True)
m('feuilles_a', 'feuilles_a.png', size=0, rough=.75, alpha=True); m('feuilles_b', 'feuilles_b.png', size=0, rough=.75, alpha=True); m('feuilles_r', 'feuilles_a.png', 'e08a4a', 0, rough=.75, alpha=True); m('feuilles_j', 'feuilles_b.png', 'ffd070', 0, rough=.75, alpha=True)
for k in 'abc': m('facade_'+k, 'facade_'+k, size=20)
_m = {}
def srgb(h): return tuple(((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (0, 2, 4)))+(1.,)
def img(nt, f, data):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(TEX, f), check_existing=True)
    if data: n.image.colorspace_settings.name = 'Non-Color'
    return n
def mat(name):
    if name in _m: return _m[name]
    d = D[name]; M = bpy.data.materials.new(name); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs; L = nt.links.new
    c = srgb(d['tint']); I['Base Color'].default_value = c; I['Metallic'].default_value = d['metal']; I['Roughness'].default_value = d['rough'] if d['rough'] is not None else .5
    if d['tex']:
        single = '.' in d['tex']; t = img(nt, d['tex'] if single else d['tex']+'_c.jpg', False); out = t.outputs['Color']
        if d['tint'] != 'ffffff':
            x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; L(out, x.inputs[6]); x.inputs[7].default_value = c; out = x.outputs[2]
        L(out, I['Base Color'])
        if d['emit']: L(out, I['Emission Color']); I['Emission Strength'].default_value = d['emit']
        if d['alpha']: L(t.outputs['Alpha'], I['Alpha'])
        if not single:
            r = img(nt, d['tex']+'_r.jpg', True); s = nt.nodes.new('ShaderNodeSeparateColor'); L(r.outputs['Color'], s.inputs[0]); L(s.outputs[1], I['Roughness'])
            nn = img(nt, d['tex']+'_n.jpg', True); q = nt.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = d['bump']; L(nn.outputs['Color'], q.inputs['Color']); L(q.outputs[0], I['Normal'])
    elif d['emit']: I['Emission Color'].default_value = c; I['Emission Strength'].default_value = d['emit']
    if name.startswith('verre_'): M.use_backface_culling = True
    if d['glass']: I['Roughness'].default_value = .02; I['Alpha'].default_value = .16
    if name.startswith('car_'): I['Coat Weight'].default_value = 1; I['Coat Roughness'].default_value = .03; I['Metallic'].default_value = .25
    if name.startswith('leaf'): I['Subsurface Weight'].default_value = .0
    _m[name] = M; return M

class MB:
    """Accumule des faces puis crée un seul objet Blender."""
    def __init__(s, name, coll=None): s.name, s.coll = name, coll; s.v, s.f, s.mt, s.uv, s.sm = [], [], [], [], []; s.names = []; s.M = Matrix(); s.st = []
    def push(s, x=0, y=0, z=0, a=0, M=None): s.st.append(s.M); s.M = s.M @ (M if M is not None else Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z')); return s
    def pop(s): s.M = s.st.pop()
    def __enter__(s): return s
    def __exit__(s, *a): s.pop()
    def mi(s, n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def face(s, pts, mt, uv=None, smooth=False):
        P = [s.M @ Vector(p) for p in pts]; i = len(s.v); s.v += [tuple(p) for p in P]; s.f.append(tuple(range(i, i+len(P)))); s.mt.append(s.mi(mt)); s.sm.append(smooth)
        if uv is None:
            k = D[mt]['size'] or 1; n = Vector((0, 0, 0))
            for a, b in zip(P, P[1:]+P[:1]): n += Vector(((a.y-b.y)*(a.z+b.z), (a.z-b.z)*(a.x+b.x), (a.x-b.x)*(a.y+b.y)))
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            zo = 4. if mt in ('w_apart', 'w_apart2', 'w_bain') else 0.  # murs du 1er étage
            uv = [((p.x, p.y) if az >= ax and az >= ay else (p.y, p.z-zo) if ax > ay else (p.x, p.z-zo)) for p in P]; uv = [(a/k, b/k) for a, b in uv]
        s.uv += uv
    def grid(s, G, mt, smooth=True, closed=False, uv=None):
        """G[i][j] points partagés -> surface lisse. mt peut être une fonction(i,j)."""
        b = len(s.v); ni, nj = len(G), len(G[0]); s.v += [tuple(s.M @ Vector(p)) for r in G for p in r]
        for i in range(ni-1):
            for j in range(nj if closed else nj-1):
                q = (j+1) % nj; mm = mt(i, j) if callable(mt) else mt
                if mm is None: continue
                k = D[mm]['size'] or 1; s.f.append((b+i*nj+j, b+i*nj+q, b+(i+1)*nj+q, b+(i+1)*nj+j)); s.mt.append(s.mi(mm)); s.sm.append(smooth)
                s.uv += [(j/nj*2/k, i/ni*2/k), ((j+1)/nj*2/k, i/ni*2/k), ((j+1)/nj*2/k, (i+1)/ni*2/k), (j/nj*2/k, (i+1)/ni*2/k)]
    def box(s, x0, x1, y0, y1, z0, z1, mt, b=0., skip='', top=None):
        """pavé, arêtes chanfreinées si b>0 ; skip = faces omises parmi xXyYzZ"""
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0
        b = min(b, (x1-x0)*.45, (y1-y0)*.45, (z1-z0)*.45); X, Y, Z = (x0, x1), (y0, y1), (z0, z1); t = top or mt; q = b
        F = {'x': [(x0, y0+q, z0+q), (x0, y0+q, z1-q), (x0, y1-q, z1-q), (x0, y1-q, z0+q)], 'X': [(x1, y0+q, z0+q), (x1, y1-q, z0+q), (x1, y1-q, z1-q), (x1, y0+q, z1-q)],
             'y': [(x0+q, y0, z0+q), (x1-q, y0, z0+q), (x1-q, y0, z1-q), (x0+q, y0, z1-q)], 'Y': [(x0+q, y1, z0+q), (x0+q, y1, z1-q), (x1-q, y1, z1-q), (x1-q, y1, z0+q)],
             'z': [(x0+q, y0+q, z0), (x0+q, y1-q, z0), (x1-q, y1-q, z0), (x1-q, y0+q, z0)], 'Z': [(x0+q, y0+q, z1), (x1-q, y0+q, z1), (x1-q, y1-q, z1), (x0+q, y1-q, z1)]}
        for k, p in F.items():
            if k not in skip: s.face(p, t if k == 'Z' else mt)
        if b > 0:
            def out(p):  # oriente vers l'extérieur
                c = Vector(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); a = [Vector(v) for v in p]; n = (a[1]-a[0]).cross(a[2]-a[0]); s.face(p if n.dot(a[0]-c) > 0 else p[::-1], t)
            for i in (0, 1):
                for j in (0, 1):
                    dx, dy = q*(1-2*i), q*(1-2*j); xx, yy, zz = X[i], Y[i], Z[i]
                    out([(X[i], Y[j]+dy, z0+q), (X[i]+dx, Y[j], z0+q), (X[i]+dx, Y[j], z1-q), (X[i], Y[j]+dy, z1-q)])
                    out([(X[i], y0+q, Z[j]+dy), (X[i]+dx, y0+q, Z[j]), (X[i]+dx, y1-q, Z[j]), (X[i], y1-q, Z[j]+dy)])
                    out([(x0+q, Y[i], Z[j]+dy), (x0+q, Y[i]+dx, Z[j]), (x1-q, Y[i]+dx, Z[j]), (x1-q, Y[i], Z[j]+dy)])
    def cyl(s, x, y, z0, z1, r, mt, n=14, r1=None, axis='z', cap=True):
        r1 = r if r1 is None else r1; A = {'z': lambda a, b, c: (x+a, y+b, c), 'x': lambda a, b, c: (c, x+a, y+b), 'y': lambda a, b, c: (x+b, c, y+a)}[axis]
        c = [(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n)) for i in range(n)]; B = [A(a*r, b*r, z0) for a, b in c]; T = [A(a*r1, b*r1, z1) for a, b in c]
        s.grid([B, T], mt, True, True)
        if cap: s.face(T, mt); s.face(B[::-1], mt)
    def tube(s, pts, r, mt, n=8, r1=None):
        P = [Vector(p) for p in pts]; G = []
        for i, p in enumerate(P):
            d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); a = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); b = d.cross(a); rr = r if r1 is None else r+(r1-r)*i/(len(P)-1)
            G.append([p-(a*math.cos(t)+b*math.sin(t))*rr for t in [2*math.pi*k/n for k in range(n)]])
        s.grid(G, mt, True, True)
    def soft(s, x0, x1, y0, y1, z0, z1, mt, e=.35, n=12):
        """coussin : superellipsoïde"""
        c = ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); h = ((x1-x0)/2, (y1-y0)/2, (z1-z0)/2); p = lambda v, e: math.copysign(abs(v)**e, v); G = []
        for i in range(n+1):
            a = -math.pi/2+math.pi*i/n; G.append([(c[0]+h[0]*p(math.cos(a), e)*p(math.cos(t), e), c[1]+h[1]*p(math.cos(a), e)*p(math.sin(t), e), c[2]+h[2]*p(math.sin(a), e)) for t in [2*math.pi*j/(2*n) for j in range(2*n)]])
        s.grid(G, mt, True, True)
    def card(s, x0, x1, z0, z1, y, mt, cell=None, grid=(4, 2), flip=False):
        """panneau vertical face à -y ; cell = case d'atlas"""
        if cell is None: uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        else: gx, gy = grid; a, r = cell % gx, cell//gx; u0, u1, v0, v1 = a/gx, (a+1)/gx, 1-(r+1)/gy, 1-r/gy; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        p = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        if flip: p = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
        s.face(p, mt, uv)
    def flat(s, x, y, w, h, z, mt, a=0):
        with s.push(x, y, z, a): s.face([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], mt, [(0, 0), (1, 0), (1, 1), (0, 1)])
    def wall(s, L, H, mo, mi, t=.3, ops=(), cap=True, ends=False, reveal=None):
        """mur percé : ops = [(u0,u1,z0,z1)] ; face extérieure n=0, intérieure n=-t"""
        us = sorted({0, L, *[o[0] for o in ops], *[o[1] for o in ops]}); hole = lambda u, z: any(o[0] < u < o[1] and o[2] < z < o[3] for o in ops)
        for a, b in zip(us, us[1:]):
            zs = sorted({0, H, *[z for o in ops if o[0] < (a+b)/2 < o[1] for z in o[2:4]]})
            for c, d in zip(zs, zs[1:]):
                if hole((a+b)/2, (c+d)/2): continue
                s.face([(b, 0, c), (a, 0, c), (a, 0, d), (b, 0, d)], mo)
                if mi: s.face([(a, -t, c), (b, -t, c), (b, -t, d), (a, -t, d)], mi)
        rv = reveal or mo
        for a, b, c, d in ops:
            s.face([(a, 0, c), (a, -t, c), (a, -t, d), (a, 0, d)], rv); s.face([(b, -t, c), (b, 0, c), (b, 0, d), (b, -t, d)], rv); s.face([(a, -t, d), (b, -t, d), (b, 0, d), (a, 0, d)], rv)
            if c > 0: s.face([(a, 0, c), (b, 0, c), (b, -t, c), (a, -t, c)], rv)
        if cap: s.face([(0, 0, H), (L, 0, H), (L, -t, H), (0, -t, H)][::-1], mo)
        if ends: s.face([(0, 0, 0), (0, -t, 0), (0, -t, H), (0, 0, H)][::-1], mo); s.face([(L, 0, 0), (L, -t, 0), (L, -t, H), (L, 0, H)], mo)
    def text(s, txt, x, z, y, size, mt, depth=.03, axis_flip=False):
        """texte 3D centré, lisible depuis -y"""
        c = bpy.data.curves.new('t', 'FONT'); c.body = txt; c.size = size; c.extrude = depth/2; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 3
        c.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', check_existing=True); o = bpy.data.objects.new('t', c); me = o.to_mesh(); R = Matrix.Rotation(math.pi/2, 4, 'X')
        with s.push(x, y, z, 180 if axis_flip else 0):
            for p in me.polygons: s.face([R @ me.vertices[i].co for i in p.vertices], mt)
        o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    def build(s, loc=(0, 0, 0), rot=0):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(s.uv, 'f').ravel())
        for n in s.names: me.materials.append(mat(n))
        me.polygons.foreach_set('material_index', s.mt); me.polygons.foreach_set('use_smooth', s.sm); me.validate(); me.update()
        o = bpy.data.objects.new(s.name, me); (s.coll or bpy.context.scene.collection).objects.link(o); o.location = loc; o.rotation_euler[2] = math.radians(rot); return o
def inst(o, x, y, z=.15, a=0, k=1., coll=None):
    p = bpy.data.objects.new(o.name, o.data); (coll or o.users_collection[0]).objects.link(p); p.location = (x, y, z); p.rotation_euler[2] = math.radians(a); p.scale = (k, k, k); return p
def coll(n): c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); return c
