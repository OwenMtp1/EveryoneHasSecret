"""Prépare les fichiers légers du navigateur (étape 1 : Blender -> GLB bruts dans /tmp/web/raw, étape 2 : pack.mjs).
python3 exporte.py zone <fichier.blend> <nom>   |   python3 exporte.py vehicules   |   python3 exporte.py coupes"""
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from zones_plus import PLUS
PHO = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/props.json'))
H = os.path.dirname(os.path.abspath(__file__)); RAW = '/tmp/web/raw'; DATA = H+'/data'; os.makedirs(RAW, exist_ok=True); os.makedirs(DATA, exist_ok=True)
def glb(obs, f, **k):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_image_format='AUTO', export_jpeg_quality=88, export_animations=False, export_lights=False, export_extras=True, **k)
def separe(o):
    """faces visibles de l'extérieur / de l'intérieur seulement"""
    me = o.data; n = len(me.polygons); V = [v.co for v in me.vertices]; P = [tuple(p.vertices) for p in me.polygons]; T = BVHTree.FromPolygons(V, P); lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]; ex = np.zeros(n, bool); nm = [m.name if m else '' for m in me.materials]; verre = {i for i, s in enumerate(nm) if s.startswith(('glass', 'verre'))}
    for i, p in enumerate(me.polygons):
        c, N = p.center, p.normal; a = N.orthogonal().normalized(); b = N.cross(a)
        for d in (N, (N+a*.9).normalized(), (N-a*.9).normalized(), (N+b*.9).normalized(), (N-b*.9).normalized()):
            q, ok = c+N*.01+d*.01, True
            for _ in range(3):
                h = T.ray_cast(q, d, 60)
                if h[0] is None: break
                if me.polygons[h[2]].material_index in verre: q = h[0]+d*.02; ok = False; continue
                ok = None; break
            if ok is True and (d.z > .75 or min(c.x-lo[0], hi[0]-c.x, c.y-lo[1], hi[1]-c.y) < 4 or c.z > hi[2]-3): ex[i] = 1; break
    return ex
def sous(o, sel, nom, ratio=1.):
    if ratio in (.55, .42): ratio = 1.  # les façades et intérieurs ne sont plus simplifiés (vitres et enseignes intactes)
    me = o.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(~sel)[0]], context='FACES'); ratio < 1 and bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); m2 = bpy.data.meshes.new(nom); bm.to_mesh(m2); bm.free(); [m2.materials.append(m) for m in me.materials]; q = bpy.data.objects.new(nom, m2); bpy.context.scene.collection.objects.link(q); q.matrix_world = o.matrix_world
    if ratio < 1 and len(m2.polygons) > 400 and nom != 'x' or nom == 'x' and ratio == .26:
        # lettres et petites pièces : jamais simplifiées
        bm = bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table(); vu = set(); g = set()
        for f in bm.faces:
            if f in vu: continue
            pile, comp = [f], []; vu.add(f)
            while pile:
                x = pile.pop(); comp.append(x)
                for ed in x.edges:
                    for y in ed.link_faces:
                        if y not in vu: vu.add(y); pile.append(y)
            if len(comp) <= 14 or any(len(x.verts) > 6 and x.calc_area() < .35 and len(x.verts) != 8 for x in comp): g.update(comp)
        ids = np.array([f in g for f in bm.faces]); parts = []
        for w in (True, False): b2 = bm.copy(); b2.faces.ensure_lookup_table(); bmesh.ops.delete(b2, geom=[b2.faces[i] for i in np.where(ids != w)[0]], context='FACES'); k = bpy.data.meshes.new('k'); b2.to_mesh(k); b2.free(); parts.append(k)
        bm.free(); q.data = parts[1]; [parts[1].materials.append(m) for m in me.materials]
        d = q.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True; e = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.modifiers.clear(); bm = bmesh.new(); bm.from_mesh(e); bm.from_mesh(parts[0]); bm.to_mesh(e); bm.free(); q.data = e; e.polygons.foreach_set('use_smooth', [True]*len(e.polygons)); e.set_sharp_from_angle(angle=math.radians(38)); e.update()
    elif nom == 'x': d = q.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; e = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.modifiers.clear(); q.data = e; e.set_sharp_from_angle(angle=math.radians(40))
    return q
def lampe(o):
    """point lumineux d'un lampadaire (coordonnées de l'objet)"""
    if not o.data.name.startswith(('lampadaire', 'street_lamp', 'reverbere', 'mat_eclairage')): return {}
    me = o.data; ix = {i for i, m in enumerate(me.materials) if m and m.name.startswith('lamp')}; P = [me.vertices[v].co for p in me.polygons if p.material_index in ix for v in p.vertices]
    if P: c = sum(P, Vector())/len(P); return dict(lp=[round(c.x, 2), round(c.y, 2), round(c.z-.15, 2)])
    z = max(v.co.z for v in me.vertices); return dict(lp=[0, 0, round(z*.93, 2)])
k_imm = lambda o: o.data.name.startswith('imm_')
def ciel_ouvert(o, _c={}):
    dg = _c.setdefault('d', bpy.context.evaluated_depsgraph_get()); p = o.matrix_world.translation; return not bpy.context.scene.ray_cast(dg, (p.x, p.y, max((o.matrix_world @ Vector(v)).z for v in o.bound_box)+.05), (0, 0, 1), distance=60)[0]
def zone(blend, nom):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); bpy.context.view_layer.update(); S = bpy.context.scene; PIE = json.loads(S.get('pieces', '{}')); arch, inst, veh, lib = [], {}, [], {}; colV, colF = [], []; off = 0
    if nom == 'q1': pass
    ob = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and not o.users_collection[0].name.startswith('_') and not o.hide_render]
    for o in ob:
        c = o.users_collection[0].name[:2]; n = o.name.split('.')[0]
        if c == '07':
            if o.parent is None and (o.get('type') == 'vehicule' or o.get('veh')): M = o.matrix_world; a = math.atan2(M[1][0], M[0][0]); veh.append(dict(n=o.get('veh') or n, p=[round(v, 3) for v in M.translation], a=round(a, 4)))
            continue
        P = [o.matrix_world @ Vector(v) for v in o.bound_box]; d = [max(p[i] for p in P)-min(p[i] for p in P) for i in range(3)]
        if max(d[:2]) > 1400 and nom == 'q1': continue
        if nom == 'q1' and c == '11': q0 = o.matrix_world.translation; 
        if nom == 'q1' and c == '11' and (abs(q0.x) < 5.2 or abs(q0.y) < 6.2) and q0.z < 2: continue
        if nom == 'q1' and c == '07' and False: continue
        if nom == 'q1' and (c == '09' or o.name == 'plaine'): continue
        if c in ('01', '02', '03', '04', '05', '09') : arch.append((o, c))
        else:
            k = o.data.name; k = k.split('.')[0]+('' if c == '11' and not ciel_ouvert(o) else '@') if k.split('.')[0] in PHO else k; lib.setdefault(k, o); q = o.matrix_world.decompose(); inst.setdefault(k, []).append([round(v, 3) for v in (*q[0], q[1].x, q[1].y, q[1].z, q[1].w, *q[2])])
        # collisions : structure = vraies faces, objets = boîte orientée
        if c == '08' and max(d) > 2.5: t = min(d[0], d[1], .5)*.5; ctr = o.matrix_world.translation; bx = [(ctr.x+sx*.22, ctr.y+sy*.22, z) for z in (ctr.z, ctr.z+3) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        elif k_imm(o): bx = None
        elif o.name.startswith('bloc_'): bx = [P[i] for i in (0, 4, 7, 3, 1, 5, 6, 2)]
        elif c in ('06', '11') and sorted(d)[1] > .28 and d[2] > .30 and P[0].z < 60 and max(d) < 6: bx = [P[i] for i in (0, 4, 7, 3, 1, 5, 6, 2)]
        else: bx = None
        if c == '12':
            for s_, l_ in PIE.get(k, ()):
                q_ = PHO.get(s_)
                if not q_: continue
                e_ = [q_[i+5]*l_[7+i]-q_[i+2]*l_[7+i] for i in range(3)]
                if sorted(e_)[1] < .28 or e_[2] < .30 or l_[2] > 1.2: continue
                M_ = o.matrix_world @ Matrix.LocRotScale(Vector(l_[:3]), Quaternion((l_[6], *l_[3:6])), Vector(l_[7:])); colV += [tuple(M_ @ Vector((x_, y_, z_))) for z_ in (q_[4], q_[7]) for x_, y_ in ((q_[2], q_[3]), (q_[5], q_[3]), (q_[5], q_[6]), (q_[2], q_[6]))]; colF += [[off+i for i in f] for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))]; off += 8
            W = o.matrix_world; me = o.data; mp = {}
            for p in me.polygons:
                if p.area < (.10 if nom in ('q1', 'q2', 'q3', 'q4') or nom[0] != 'q' else .24): continue
                fc = []
                for i in p.vertices:
                    if i not in mp: mp[i] = off; colV.append(tuple(W @ me.vertices[i].co)); off += 1
                    fc.append(mp[i])
                colF.append(fc)
            continue
        if k_imm(o):
            W = o.matrix_world; me = o.data; mp = {}; nm = [m.name if m else '' for m in me.materials]; bad = {i for i, s in enumerate(nm) if s.startswith(('verre', 'lamp', 'leaf', 'sign', 'd_', 'fab_'))}
            for p in me.polygons:
                if p.material_index in bad or p.area < .10: continue
                fc = []
                for i in p.vertices:
                    if i not in mp: mp[i] = off; colV.append(tuple(W @ me.vertices[i].co)); off += 1
                    fc.append(mp[i])
                colF.append(fc)
            continue
        if bx: colV += [tuple(p) for p in bx]; colF += [[off+i for i in f] for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))]; off += 8
        elif c in ('01', '02', '03', '04', '05') or (c == '06' and max(d) > 6):
            me = o.data; nm = [m.name if m else '' for m in me.materials]; bad = {i for i, s in enumerate(nm) if s.startswith(('d_', 'paint_l', 'paint_y', 'lamp', 'leaf', 'grass_', 'poster', 'neon', 'screen', 'eau'))}; W = o.matrix_world; mp = {}
            for p in me.polygons:
                if p.material_index in bad or p.area < .004: continue
                fc = []
                for i in p.vertices:
                    if i not in mp: mp[i] = off; colV.append(tuple(W @ me.vertices[i].co)); off += 1
                    fc.append(mp[i])
                colF.append(fc)
    out = []
    for o, c in arch:
        n = o.name.replace('.', '_')
        if c in ('02', '03', '04', '05') and not (nom[0] == 'q' and int(nom[1:]) > 5) and len(o.data.polygons) > 3000 and (nom[0] == 'q' or n.startswith(('terminal', 'centre', 'entrepot', 'stands'))):
            e = separe(o); a, b = sous(o, e, n+'__ext', .55), sous(o, ~e, n+'__int', .42); out += [a, b]; print(n, len(a.data.polygons), len(b.data.polygons), flush=True)
        else: q = sous(o, np.ones(len(o.data.polygons), bool), n+('__mer' if n == 'mer' else '__loin' if c == '09' else '__sol' if c == '01' else '__ext')); out.append(q)
    for f in os.listdir(RAW): f.startswith(nom+'_') and os.remove(RAW+'/'+f)
    I_ = [q for q in out if q.name.endswith('__int')]; E_ = [q for q in out if q not in I_]; nb = len(out)
    for suf in ('__ext', '__sol', '__loin'):
        J = [q for q in E_ if q.name.endswith(suf)]
        if len(J) > 1: bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in J]; bpy.context.view_layer.objects.active = J[0]; bpy.ops.object.join(); J[0].name = 'tout'+suf; E_ = [q for q in E_ if q not in J[1:]]
    if not E_: vide = bpy.data.meshes.new('vide'); vide.from_pydata([(0, 0, -40), (.01, 0, -40), (0, .01, -40)], [], [(0, 1, 2)]); E_ = [bpy.data.objects.new('vide__ext', vide)]; S.collection.objects.link(E_[0])
    glb(E_, f'{RAW}/{nom}_ext.glb'); L = []; ints = []
    for q in I_:
        glb([q], f"{RAW}/{nom}_int_{q.name[:-5]}.glb"); P = [q.matrix_world @ Vector(v) for v in q.bound_box]; ints.append(dict(f=f"{nom}_int_{q.name[:-5]}", b=[round(g(p[i] for p in P), 2) for g in (min, max) for i in (0, 1, 2)]))
    LQ = '/tmp/web/raw_q5_lib.json'; ref = json.load(open(LQ)) if nom[0] == 'q' and nom[1:].isdigit() and int(nom[1:]) > 5 else {}
    if nom == 'q5': json.dump({k: i for i, k in enumerate(lib) if k.rstrip('@') not in PHO}, open(LQ, 'w'))
    for i, (k, o) in enumerate(lib.items()):
        if k in ref or k.rstrip('@') in PHO: continue
        if k.startswith('bloc_'): M = o.matrix_world.copy(); o.matrix_world = Matrix(); q = sous(o, separe(o), 'x', .26); q.name = f'o{i}'; o.matrix_world = M; print(k, len(q.data.polygons), flush=True)
        elif not k.startswith(('arbre', 'logement', 'grass', 'fern', 'imm_')) and len(o.data.polygons) > 3000: M = o.matrix_world.copy(); o.matrix_world = Matrix(); q = sous(o, np.ones(len(o.data.polygons), bool), 'x', 2200/len(o.data.polygons)); q.name = f'o{i}'; o.matrix_world = M
        else: q = bpy.data.objects.new(f'o{i}', o.data); S.collection.objects.link(q)
        L.append(q)
        if k.startswith('imm_'): # version lointaine : grandes surfaces seulement
            A_ = np.array([p.area for p in o.data.polygons]); nm = [m.name if m else '' for m in o.data.materials]; ix = np.array([p.material_index for p in o.data.polygons]); M = o.matrix_world.copy(); o.matrix_world = Matrix(); q2 = sous(o, (A_ > .30) & (ix != nm.index('verre_int') if 'verre_int' in nm else True), 'l_'); q2.name = f'o{i}L'; o.matrix_world = M; L.append(q2); print(k, len(q.data.polygons), '->', len(q2.data.polygons), flush=True)
    if not L: vi = bpy.data.meshes.new('vide_o'); vi.from_pydata([(0, 0, -40), (.01, 0, -40), (0, .01, -40)], [], [(0, 1, 2)]); L = [bpy.data.objects.new('o9999', vi)]; S.collection.objects.link(L[0])  # tout vient de la bibliothèque q5
    glb(L, f'{RAW}/{nom}_objets.glb'); me = bpy.data.meshes.new('col'); me.from_pydata(colV, [], colF); q = bpy.data.objects.new('collisions', me); S.collection.objects.link(q); glb([q], f'{RAW}/{nom}_col.glb', export_materials='NONE', export_normals=False, export_texcoords=False)
    tail = {k: round(max(o.dimensions[i]/abs(o.scale[i] or 1) for i in range(3)), 3) for k, o in lib.items()}
    json.dump(dict(inst=[dict(o=k.rstrip('@') if k.rstrip('@') in PHO else f'o{ref.get(k, i)}', **({'ph': 1} if k.rstrip('@') in PHO else {}), **({'z': 'q5'} if k in ref and k.rstrip('@') not in PHO else {}), nm=k.rstrip('@'), t=tail[k], v=k.startswith(('arbre', 'plante', 'tree')) or lib[k].users_collection[0].name[:2] == '08', **({'l_': 2 if k.startswith('logement_b_') else 1} if lib[k].users_collection[0].name[:2] == '12' else {}), **({'im': 1} if k.startswith('imm_') else {}), **({'p': [[s_, *l_] for s_, l_ in PIE[k] if s_ in PHO]} if k in PIE else {}), **(lampe(lib[k])), **({'dn': 1} if not k.endswith('@') and (nom == 'q5' or ref or k in PHO) and lib[k].users_collection[0].name[:2] == '11' and 'aircon' not in lib[k].name+k else {}), l=[x for r in inst[k] for x in r]) for i, k in enumerate(lib)], vehicules=[v for v in json.loads(S.get('garages', '[]')) if nom != 'q1' or not (abs(v['p'][1]) < 4.6 or abs(v['p'][0]) < 4.7)], interieurs=ints, **dict(PLUS.get(nom, {}), **json.loads(S.get('plus', '{}')))), open(f'{DATA}/{nom}.json', 'w'), separators=(',', ':')); print(nom, nb, 'blocs', len(lib), 'objets', sum(map(len, inst.values())), 'instances', len(veh), 'vehicules', len(colF), 'faces collision')
def vehicules():
    bpy.ops.wm.open_mainfile(filepath=H+'/../modeles/vehicules.blend'); info = json.load(open(H+'/../modeles/vehicules.json')); R = {}
    for o in [o for o in bpy.data.objects if o.name in info]:
        o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); L = [o]+list(o.children_recursive)
        for q in L[1:]: q.name = 'roue_'+q.name.split('_roue')[-1] if '_roue' in q.name else 'porte' if q.name.endswith('_porte') else 'interieur'
        i = info[o.name]; R[o.name] = dict(famille=i['famille'], dim=[i['longueur'], i['largeur'], i['hauteur']], siege=list(o.get('siege', [0, 0, 1])), flanc=o.get('flanc', .5), porte=any(q.name.startswith('porte') for q in L), charniere=list(o.get('charniere', []))); n = o.name; glb(L, f'{RAW}/v_{n}.glb')
        for q in L[1:]: q.name = 'x'
    json.dump(R, open(DATA+'/vehicules.json', 'w'), separators=(',', ':'), default=float)
def coupes():
    sys.path[:0] = [H+'/../scripts', H+'/../scripts/humain']; sys.argv = ['x']; import vetements as v, coupes as cp; bpy.ops.wm.read_factory_settings(use_empty=True); v.commun(); R = {}
    for sx, L in (('male', cp.HOMME), ('female', cp.FEMME)):
        V = v.morph(sx, muscle=.5, poids=.45, eth=(.33, .33, .34)); h = v.bl(V)[v.FB_v()]; q = v.V0[v.FB_v()][:, 1] > 6.9; b = h[q]; ref = [b.min(0).tolist(), b.max(0).tolist()]
        for st in L: c = v.coll(st); O = cp.coiffe(V, st, st, '808080', c, 3); glb(O, f'{RAW}/c_{st}.glb'); R[st] = dict(s='homme' if sx == 'male' else 'femme', ref=ref)
    json.dump(dict(coupes=R, teintes=v.COULEURS), open(DATA+'/coupes.json', 'w'), separators=(',', ':'))
if __name__ == '__main__': dict(zone=lambda: zone(*sys.argv[2:4]), vehicules=vehicules, coupes=coupes)[sys.argv[1]]()
