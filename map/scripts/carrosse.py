"""Finition des véhicules : vitres percées, porte conducteur séparée (charnière), habitacle complet.
Repère véhicule : avant +x, gauche (conducteur) +y."""
import bmesh, bpy, math, numpy as np, random
from mathutils import Vector, Matrix
import lib
from lib import m, D, MB
m('int_noir', tint='1b1b1d', rough=.7); m('int_gris', tint='4b4d50', rough=.75); m('int_tan', 'fabric' if 0 else None, '7d5231', rough=.5); m('int_beige', tint='b3a488', rough=.6); m('int_rouge', tint='6d1518', rough=.5); m('ciel', tint='b9b6ae', rough=.95); m('moquette', tint='1a1b1d', rough=1.); m('cadran', tint='0a0d12', rough=.1, emit=0.); m('aig', tint='ff5a2a', emit=1.6); m('ecran_v', tint='3f8fd0', rough=.1, emit=.9); m('led', tint='f4f8ff', rough=.05, emit=5.); m('sac_v', tint='202124', rough=.6); m('bois_v', tint='4a2a15', rough=.25)
def vitre():
    M = bpy.data.materials.get('verre')
    if M and not M.get('v'): M['v'] = 1; I = M.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = (.012, .018, .022, 1); I['Alpha'].default_value = .36; I['Roughness'].default_value = .02; I['Metallic'].default_value = 0
AX = {'av': (1, 2), 'ar': (1, 2), 'g': (0, 2), 'd': (0, 2), 'h': (0, 1)}; DIR = {'av': (0, 1), 'ar': (0, -1), 'g': (1, 1), 'd': (1, -1), 'h': (2, 1)}
def plan(bm, faces, co, no): g = list({e for f in faces for e in f.edges})+list({v for f in faces for v in f.verts})+list(faces); bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, dist=1e-4)
def perce(bm, o, vue, q, dx):
    """retire la tôle derrière une vitre plaquée"""
    a, b = AX[vue]; ax, sg = DIR[vue]; q = [(p[0]+(dx if a == 0 else 0), p[1]) for p in q]; lo = [min(p[i] for p in q)-.03 for i in (0, 1)]; hi = [max(p[i] for p in q)+.03 for i in (0, 1)]; nm = [M.name for M in o.data.materials]
    def pres(): return [f for f in bm.faces if nm[f.material_index] != 'verre' and max(v.co[a] for v in f.verts) > lo[0] and min(v.co[a] for v in f.verts) < hi[0] and max(v.co[b] for v in f.verts) > lo[1] and min(v.co[b] for v in f.verts) < hi[1] and f.normal[ax]*sg > .12]
    c = [sum(p[i] for p in q)/4 for i in (0, 1)]; pl = []
    for i in range(4):
        p0, p1 = q[i], q[(i+1) % 4]; n = (p1[1]-p0[1], p0[0]-p1[0]); l = math.hypot(*n) or 1; n = (n[0]/l, n[1]/l)
        if (c[0]-p0[0])*n[0]+(c[1]-p0[1])*n[1] < 0: n = (-n[0], -n[1])
        co, no = [0, 0, 0], [0, 0, 0]; co[a], co[b], no[a], no[b] = p0[0], p0[1], n[0], n[1]; pl.append((p0, n)); plan(bm, pres(), co, no)
    bm.faces.ensure_lookup_table(); de = [f for f in pres() if all((f.calc_center_median()[a]-p[0])*n[0]+(f.calc_center_median()[b]-p[1])*n[1] > -1e-4 for p, n in pl)]; bmesh.ops.delete(bm, geom=de, context='FACES')
def bord(bm, faces, off, mi):
    """épaisseur : prolonge les arêtes libres d'un groupe de faces"""
    S = set(faces); cache = {}
    def dup(v):
        if v not in cache: cache[v] = bm.verts.new(v.co+Vector(off))
        return cache[v]
    for e in [e for f in faces for e in f.edges if sum(g in S for g in e.link_faces) == 1]:
        try: f = bm.faces.new((e.verts[0], e.verts[1], dup(e.verts[1]), dup(e.verts[0]))); f.material_index = mi
        except ValueError: pass
def finition(A, o, coll):
    vitre(); K = A.cab; b = K; nm = [M.name for M in o.data.materials]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.normal_update()
    if 'plast' not in nm: o.data.materials.append(lib.mat('plast')); nm.append('plast')
    ip = nm.index('plast'); peint = A.peint
    for vue, q, dx in A.fen: perce(bm, o, vue, q, dx)
    if K.get('pont'): # dessus de caisse sous l'habitacle
        x0, x1, w, zt = K['pont']; f_ = lambda: [f for f in bm.faces if f.normal.z > .55 and nm[f.material_index] in (peint, 'plast', 'c_blanc', 'c_bleu') and f.calc_center_median().z < zt and abs(f.calc_center_median().y) < w+.3 and x0-.3 < f.calc_center_median().x < x1+.3]
        for co, no in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, w, 0), (0, 1, 0)), ((0, -w, 0), (0, 1, 0))): plan(bm, f_(), co, no)
        bmesh.ops.delete(bm, geom=[f for f in f_() if x0 < f.calc_center_median().x < x1 and abs(f.calc_center_median().y) < w], context='FACES')
    xa, xb, z0, z1, W = K['xa'], K['xb'], K['z0'], K['z1'], K['W']; lat = lambda f: f.calc_center_median().y > W*.52 and (abs(f.normal.y) > .22 or f.calc_center_median().y > W*.84)
    def zone(): return [f for f in bm.faces if lat(f) and max(v.co.x for v in f.verts) > xb-.01 and min(v.co.x for v in f.verts) < xa+.01 and max(v.co.z for v in f.verts) > z0-.01 and min(v.co.z for v in f.verts) < z1+.01]
    for co, no in (((xa, 0, 0), (1, 0, 0)), ((xb, 0, 0), (1, 0, 0)), ((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1))): plan(bm, zone(), co, no)
    P = [f for f in zone() if xb < f.calc_center_median().x < xa and z0 < f.calc_center_median().z < z1]; Ps = set(P); charn = Vector((xa, K.get('yc', W*.93), 0))
    # porte
    d = bpy.data.meshes.new(A.nom+'_porte'); bd = bmesh.new(); uv = bm.loops.layers.uv.active; uvd = bd.loops.layers.uv.new('UVMap'); mp = {}; T = []
    for f in P:
        vs = []
        for v in f.verts:
            if v not in mp: mp[v] = bd.verts.new(v.co-charn)
            vs.append(mp[v])
        try: g = bd.faces.new(vs)
        except ValueError: continue
        g.material_index = f.material_index; g.smooth = f.smooth
        for l0, l1 in zip(f.loops, g.loops): l1[uvd].uv = l0[uv].uv if uv else (0, 0)
        if nm[f.material_index] in (peint, 'rubber') and not (f.calc_center_median().z > K['ceint'] and f.calc_center_median().y > W*.95): T.append(g)
    ii = K['theme']; mats = nm+[ii]; jt = [f for f in T]; bord(bd, jt, (0, -.055, 0), ip); dup = {}
    for f in jt: # contre-porte
        if f.normal.length and f.calc_center_median().z+0 > K['ceint']-.0: mi = ip
        else: mi = len(nm)
        vs = []
        for v in f.verts:
            if v not in dup: dup[v] = bd.verts.new(v.co+Vector((0, -.056, 0)))
            vs.append(dup[v])
        try: g = bd.faces.new(vs[::-1]); g.material_index = mi
        except ValueError: pass
    bd.to_mesh(d); [d.materials.append(M) for M in o.data.materials]; d.materials.append(lib.mat(ii)); po = bpy.data.objects.new(A.nom+'_porte', d); coll.objects.link(po); po.parent = o; po.location = charn
    # encadrement côté caisse
    bmesh.ops.delete(bm, geom=P, context='FACES'); e = [e for e in bm.edges if e.is_boundary and all(xb-.004 <= v.co.x <= xa+.004 and z0-.004 <= v.co.z <= z1+.004 and v.co.y > W*.5 for v in e.verts)]; c2 = {}
    for q in e:
        for v in q.verts:
            if v not in c2: c2[v] = bm.verts.new(v.co+Vector((0, -.09, 0)))
        try: f = bm.faces.new((q.verts[0], q.verts[1], c2[q.verts[1]], c2[q.verts[0]])); f.material_index = nm.index(peint) if peint in nm else ip
        except ValueError: pass
    bm.to_mesh(o.data); bm.free(); bd.free(); o.data.update()
    # garniture de porte
    g = MB('t'); h = K['ceint']; x0, x1 = xb+.08, xa-.12; yy = K.get('yc', W*.93)-.075; L_ = x1-x0; t2 = 'int_noir' if ii != 'int_noir' else 'int_gris'; g.soft(x0+.05, x1-.05, yy-.075, yy-.01, h-.24, h-.16, t2, .5, 8); g.box(x0+.10, x1-.02, yy-.05, yy-.005, z0+.05, z0+.19, 'int_noir', .015); g.tube([(x1-.25, yy-.055, h-.13), (x1-.16, yy-.07, h-.12), (x1-.10, yy-.055, h-.13)], .009, 'inox', 7); g.cyl(x1-.10, z0+.15, yy-.052, yy-.045, .065, 'plast', 20, axis='y')
    q = g.build(); bpy.context.scene.collection.objects.unlink(q) if q.name in bpy.context.scene.collection.objects else None; q.data.transform(Matrix.Translation(-charn)); fusion(po, q)
    I = habitacle(A, K); I.parent = o; I.name = A.nom+'_interieur'
    for c in list(I.users_collection): c.objects.unlink(I)
    coll.objects.link(I); o['siege'] = [round(float(v), 3) for v in K['siege']]; o['flanc'] = round(float(W-K['siege'][1]), 3); o['charniere'] = [round(float(v), 3) for v in charn]; po['charniere'] = 1; return [po, I]
def fusion(a, b):
    bm = bmesh.new(); bm.from_mesh(a.data); off = len(a.data.materials); [a.data.materials.append(M) for M in b.data.materials]; me = b.data
    for p in me.polygons: p.material_index += off
    bm.from_mesh(me); bm.to_mesh(a.data); bm.free(); bpy.data.objects.remove(b); bpy.data.meshes.remove(me)
def siege2(b, x, y, z, c, t, sp=False, lar=.25, dos=.62):
    """z = haut de l'assise ; siège baquet orienté vers +x"""
    b.push(x, y, z, 0); b.soft(-.24, .30, -lar+.03, lar-.03, -.13, .0, c, .35, 10); [b.soft(-.22, .30, *sorted((s*(lar-.07), s*(lar+.01))), -.12, .045 if sp else .025, t, .5, 8) for s in (1, -1)]; b.box(-.20, .22, -lar+.06, lar-.06, -.30, -.12, 'plast', .01)
    b.push(M=Matrix.Translation((-.22, 0, -.06)) @ Matrix.Rotation(-.30, 4, 'Y')); b.soft(-.09, .03, -lar+.04, lar-.04, 0, dos, c, .35, 10); [b.soft(-.09, .075, *sorted((s*(lar-.08), s*(lar+.0))), .04, dos*.86, t, .5, 9) for s in (1, -1)]; [b.trait_(z_) for z_ in ()]; b.soft(-.075, .02, -.13, .13, dos+(.02 if sp else .06), dos+(.17 if sp else .21), t, .55, 8); [b.tube([(-.03, s*.06, dos-.05), (-.03, s*.06, dos+.10)], .008, 'inox', 6) for s in (1, -1)]; b.pop(); b.pop()
def volant2(b, x, y, z, r=.185, inc=.42, sport=False, bus=False):
    """volant : plan incliné, face au conducteur (vers -x)"""
    b.push(M=Matrix.Translation((x, y, z)) @ Matrix.Rotation(-math.pi/2+(inc if not bus else .95), 4, 'Y')); pt = lambda t, k=1.: (r*k*math.cos(t)*(.90 if sport and math.cos(t) < -.75 else 1), r*k*math.sin(t), 0)
    b.tube([pt(t) for t in np.linspace(0, 2*math.pi, 33)], .0155, 'int_noir', 8); b.soft(-.055, .045, -.062, .062, -.012, .035, 'sac_v', .7, 9); [b.tube([(.0, 0, 0), pt(t, .5), pt(t)], .013, 'inox' if sport else 'plast', 6) for t in ((math.pi/2, -math.pi/2, math.pi) if not bus else (0, 2.1, -2.1))]; b.cyl(0, 0, -.24, -.01, .032, 'plast', 12); b.pop(); [b.tube([(x+.05, y+s*.04, z-.01), (x+.03, y+s*.17, z+.01)], .008, 'plast', 6) for s in (1, -1)]
def habitacle(A, K):
    r = random.Random(A.nom+'i'); b = MB(A.nom+'_int'); W, xs, ys, h = K['W'], *K['siege']; zf = K['sol']; zb = K['ceint']; xd = K['bord']; x0 = K['x0']; c = K['theme']; t = 'int_noir' if c != 'int_noir' else 'int_gris'; genre = K['genre']; w = W*.86; sport = genre == 'sport'; toit = K.get('toit')
    b.box(x0, xd+.45, -w, w, zf-.03, zf, 'moquette'); b.box(xd+.42, xd+.46, -w, w, zf, zb-.05, 'plast')
    # flancs intérieurs
    b.box(x0, xd+.40, -w-.02, -w+.02, zf, zb-.05, c, .01); b.box(x0, xd+.1, -w+.02, -w+.075, zb-.24, zb-.16, t, .02); K['xb']-x0 > .15 and b.box(x0, K['xb']-.03, w-.02, w+.02, zf, zb-.05, c, .01); b.box(K['xa']+.02, xd+.45, w-.02, w+.02, zf, zb-.05, 'plast'); b.box(K['xb'], K['xa'], w-.03, w+.05, zf-.05, zf+.035, 'inox' if sport else 'plast', .01)
    b.box(x0-.02, x0+.02, -w, w, zf, K.get('zar', zb), t if genre != 'camion' else 'int_gris', .01)
    if toit: tx0, tx1, tz = toit; b.box(tx0+.10, tx1-.02, -W*.66, W*.66, tz-.085, tz-.07, 'ciel', .005); b.soft(tx1-.03, tx1-.0, -.12, .12, tz-.19, tz-.12, 'int_noir', .5, 7); b.box(tx1-.036, tx1-.031, -.11, .11, tz-.183, tz-.128, 'mirror'); [b.box(tx1-.20, tx1-.03, *sorted((s*.15, s*W*.60)), tz-.095, tz-.080, 'ciel', .005) for s in (1, -1)]
    # planche de bord
    e = xd; z = zb+K.get('dz', 0); b.soft(e-.06, e+.50, -w, w, z-.22, z-.01, 'int_noir', .32, 12); b.soft(e-.02, e+.40, -w, w, z-.42, z-.18, c if c != 'int_noir' else 'int_gris', .30, 10); b.box(e-.068, e-.055, -w*.96, w*.96, z-.150, z-.138, 'inox' if sport or genre == 'luxe' else 'plast', .003)
    b.soft(e-.10, e+.16, ys-.17, ys+.17, z-.07, z+.055, 'int_noir', .55, 9); b.box(e-.102, e-.085, ys-.135, ys+.135, z-.10, z+.02, 'cadran', .01)
    for s in (1, -1):
        b.push(M=Matrix.Translation((e-.104, ys+s*.065, z-.04)) @ Matrix.Rotation(-math.pi/2, 4, 'Y')); b.cyl(0, 0, 0, .003, .050, 'inox', 24); b.cyl(0, 0, .003, .004, .046, 'cadran', 24); a = r.uniform(2.4, 4); [b.tube([(.036*math.cos(q), .036*math.sin(q), .005), (.043*math.cos(q), .043*math.sin(q), .005)], .0012, 'p_white', 4) for q in np.linspace(.9, 5.4, 10)]; b.tube([(0, 0, .006), (.036*math.cos(a), .036*math.sin(a), .006)], .0016, 'aig', 4); b.pop()
    ym = 0 if genre not in ('bus',) else ys-.45; b.box(e-.085, e-.06, ym-.115, ym+.115, z-.14, z+.0, 'plast', .008); b.box(e-.090, e-.084, ym-.10, ym+.10, z-.125, z-.015, 'ecran_v'); [b.box(e-.075, e-.055, y_-.05, y_+.05, z-.115, z-.055, 'plast', .008) for y_ in (w-.07, -w+.07, ym+.18 if ym+.18 < ys-.17 else -.2, ym-.18)]; [b.box(e-.079, e-.074, y_-.042, y_+.042, z-.105+i*.018, z-.100+i*.018, 'int_gris') for y_ in (w-.07, -w+.07, ym-.18) for i in range(3)]; [b.cyl(ym+(i-1)*.055, z-.185, e-.10, e-.05, .017, 'inox', 14, axis='x') for i in range(3)]
    b.box(e-.045, e-.03, -w*.8, -w*.32, z-.36, z-.22, 'plast', .008)
    # volant, pédales, levier
    hv = h+K.get('hv', .27); xv = xs+K.get('dv', .40)+.02; volant2(b, xv, ys, hv, .235 if genre in ('camion', 'bus') else .175 if sport else .185, .42, sport, genre in ('bus', 'camion')); b.tube([(xv+.06, ys, hv-.05), (e+.05, ys, z-.20)], .035, 'plast', 8); [b.box(e+.20, e+.22, ys+y_-.03, ys+y_+.03, zf+.10, zf+.20, 'inox' if sport else 'rubber', .006) for y_ in (.10, 0, -.10)]
    if genre not in ('bus',):
        b.soft(xs-.25, e+.06, -.105, .105, zf-.02, min(h-.0, zf+.30), 'int_noir', .28, 9); zc = min(h, zf+.30); b.tube([(xs+.33, 0, zc-.04), (xs+.31, 0, zc+.10)], .009, 'inox', 7); b.soft(xs+.285, xs+.335, -.025, .025, zc+.08, zc+.14, 'int_noir' if not sport else 'inox', .8, 8); b.tube([(xs+.02, -.045, zc-.02), (xs+.20, -.045, zc+.03)], .013, 'plast', 7); [b.cyl(xs+.16+i*.09, .035, zc-.012, zc+.002, .034, 'plast', 16) for i in (0,)]; b.soft(xs-.28, xs-.02, -.09, .09, zc-.03, zc+.05, c, .5, 7)
    siege2(b, xs-.0, ys, h-.09, c, t, sport); genre not in ('bus',) and siege2(b, xs, -ys, h-.09, c, t, sport); [b.tube([(xs-.42, s*(w-.03), min(h+.62, (toit[2]-.12) if toit else h+.5)), (xs-.36, s*(w-.05), h+.1), (xs-.12, s*(w-.03), zf+.12)], .010, 'int_gris', 5) for s in (1, -1) if genre != 'bus']
    if K.get('arriere'):
        xr = xs-.86; [siege2(b, xr, s*W*.40, h-.05, c, t, False, W*.36, .56) for s in (1, -1)] if xr-.35 > x0-.1 else None
    if K.get('police'): b.box(xs-.52, xs-.50, -w, w, h-.1, h+.25, 'int_noir', .005); [b.tube([(xs-.51, y_, h+.25), (xs-.51, y_, (toit[2] if toit else h+.8)-.10)], .006, 'inox', 5) for y_ in np.linspace(-w*.75, w*.75, 14)]; b.push(e-.18, -.10, z-.10, -18); b.box(-.10, .10, -.13, .13, 0, .015, 'plast', .004); b.box(.10, .112, -.13, .13, .01, .18, 'plast', .004); b.box(.094, .10, -.12, .12, .02, .17, 'ecran_v'); b.pop()
    if K.get('soute'): K['soute'](b, K)
    if genre == 'bus': bus_int(b, K, A)
    return b.build()
def bus_int(b, K, A):
    W = K['W']; zf = K['sol']+.0; x1 = K['siege'][0]-.9; n = int((x1-K['x0'])/.82)
    for i in range(n):
        for s in (1, -1):
            if s < 0 and abs(K['x0']+.5+i*.82-(-.10*A.L+.5)) < .8: continue
            [siege2(b, K['x0']+.5+i*.82, s*(W*.86-.24-.46*k), zf+.46, 'p_blue' if not K.get('scol') else 'int_noir', 'int_gris', False, .21, .52) for k in (0, 1)]
    [b.tube([(x, y, zf), (x, y, A.top(0)-.05)], .017, 'c_jaune', 8) for x in np.arange(K['x0']+.9, x1, 1.7) for y in (.28, -.28)]; [b.tube([(K['x0']+.5, y, A.top(0)-.22), (x1, y, A.top(0)-.22)], .015, 'c_jaune', 7) for y in (.30, -.30)]; b.box(K['x0'], K['xb']+.2, -.9, .9, A.top(0)-.07, A.top(0)-.055, 'ciel')
def soute_vide(b, K): W = K['W']; x0, x1 = K['x0'], K['siege'][0]-.52; b.box(x1, x1+.02, -W*.84, W*.84, K['sol'], K['toit'][2]-.12, 'int_gris', .005)
def soute_ambu(b, K): W = K['W']; x0, x1 = K['fond'], K['siege'][0]-.5; z = K['sol']; b.box(x0, x1, -W*.84, W*.84, z-.03, z, 'p_white'); b.box(x0+.2, x0+2.0, -.28, .28, z+.45, z+.53, 'p_white', .03); b.soft(x0+.25, x0+1.95, -.26, .26, z+.52, z+.62, 'p_blue', .4, 8); b.soft(x0+1.6, x0+1.92, -.2, .2, z+.60, z+.70, 'p_white', .6, 7); [b.tube([(x0+.3+i*1.4, s*.24, z+.05), (x0+.3+i*1.4, s*.24, z+.5)], .015, 'inox', 7) for i in (0, 1) for s in (1, -1)]; b.box(x0+.1, x1, W*.52, W*.84, z, z+.9, 'p_white', .01); b.box(x0+.1, x1, W*.60, W*.84, z+1.1, z+1.55, 'p_white', .01)
