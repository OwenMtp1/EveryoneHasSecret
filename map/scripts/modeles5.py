"""Mobilier de rue réaliste (Objaverse / Sketchfab, CC BY 4.0, auteurs dans modeles/credits.json) -> modeles/objets5.blend + objets5.json. python3 modeles5.py <dossier des glb>"""
import bpy, bmesh, sys, os, json, numpy as np
from mathutils import Matrix, Vector
SRC = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); TX = H+'/../textures/objets5'; os.makedirs(TX, exist_ok=True)
# fichier : (nom, hauteur visée en m, faces max, séparer les morceaux, axe)
L = dict(d021f4=('hyd_vert', .85, 3500, 2), e4f1c3=('hyd_jaune', .80, 3000, 0), **{'989ea7': ('benne', 1.35, 5000, 2)}, a52355=('journaux', 1.25, 2600, 2), d03971=('parcmetre', 1.45, 2000, 0), c5d23e=('corbeille_v', .95, 4000, 0), **{'15e01b': ('benne_ouverte', 1.9, 2600, 0), '259fa8': ('rue', 0, 2600, 9), '525722': ('feu_pole', 0, 6000, 0)})
bpy.ops.wm.read_factory_settings(use_empty=True); INFO, garde = {}, []
for f, (nom, h, mx, sep) in L.items():
    av = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{SRC}/{f}.glb'); O = [o for o in bpy.data.objects if o not in av and o.type == 'MESH']; bpy.context.view_layer.update()
    for o in O: me = o.data.copy(); me.transform(o.matrix_world); o.data = me; o.parent = None; o.matrix_world = Matrix()
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; len(O) > 1 and bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5*max(o.dimensions)); bm.verts.ensure_lookup_table(); lots = [list(range(len(bm.faces)))]
    if sep: # morceaux séparés dans l'espace : on regroupe les îlots dont les boîtes se touchent
        vu = set(); I = []
        for q in bm.faces:
            if q in vu: continue
            p, l = [q], []; vu.add(q)
            while p: x = p.pop(); l.append(x); [(vu.add(y), p.append(y)) for e in x.edges for y in e.link_faces if y not in vu]
            I.append(l)
        B = [(np.min([v.co for x in l for v in x.verts], 0), np.max([v.co for x in l for v in x.verts], 0)) for l in I]; P = list(range(len(I))); fd = lambda i: i if P[i] == i else fd(P[i]); m = max(o.dimensions)*.004
        for i in range(len(I)):
            for j in range(i):
                if fd(i) != fd(j) and all(B[i][0][k]-m < B[j][1][k] and B[j][0][k]-m < B[i][1][k] for k in range(3)): P[fd(i)] = fd(j)
        g = {}; bm.faces.index_update(); [g.setdefault(fd(i), []).extend(x.index for x in l) for i, l in enumerate(I)]; lots = sorted(g.values(), key=len, reverse=True); lots = [l for l in lots if len(l) > 60]
    for k, l in enumerate(lots[:30]):
        b2 = bm.copy(); b2.faces.ensure_lookup_table(); s = set(l); bmesh.ops.delete(b2, geom=[x for x in b2.faces if x.index not in s] if len(lots) > 1 else [], context='FACES'); me = bpy.data.meshes.new('x'); b2.to_mesh(me); b2.free(); [me.materials.append(m) for m in o.data.materials]; n = nom if len(lots) == 1 else f'{nom}_{k}'; V = np.array([v.co for v in me.vertices]); lo, hi = V.min(0), V.max(0); e = h/(hi[2]-lo[2]) if h else 4.2 if nom == 'rue' else 1; me.transform(Matrix.Scale(e, 4) @ Matrix.Translation((-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, -lo[2]))); q = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(q); nf = sum(len(p.vertices)-2 for p in me.polygons)
        if nf > mx: d = q.modifiers.new('d', 'DECIMATE'); d.ratio = mx/nf; me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        us = sorted({p.material_index for p in me.polygons}); mats = [me.materials[i] for i in us]; mi = [us.index(p.material_index) for p in me.polygons]; me.materials.clear(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', mi); bpy.data.objects.remove(q); me.name = n; me.use_fake_user = True; garde.append(me); V = np.array([v.co for v in me.vertices]); d = V.max(0)-V.min(0); INFO[n] = [round(float(x), 3) for x in d]+[len(me.polygons)]; print(n, INFO[n], [m.name for m in mats])
    bm.free(); bpy.data.objects.remove(o)
for m in {m for me in garde for m in me.materials if me.name.startswith('corbeille')}: # l'étiquette d'une vraie enseigne est repeinte en vert
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image and nd.image.colorspace_settings.name == 'sRGB':
            im = nd.image; w, hh = im.size; p = np.empty(w*hh*4, np.float32); im.pixels.foreach_get(p); p = p.reshape(hh, w, 4); r = (p[..., 0] > .35) & (p[..., 0] > 1.6*p[..., 1]) & (p[..., 3] > .5); from scipy import ndimage as nd2; lb, n_ = nd2.label(nd2.binary_dilation(r, iterations=6)); md = np.median(p[(p[..., 3] > .9) & ~r][:, :3], 0)
            for sl in nd2.find_objects(lb): (sl[0].stop-sl[0].start)*(sl[1].stop-sl[1].start) > 900 and p[sl].__setitem__((Ellipsis, slice(0, 3)), md)
            im.pixels.foreach_set(p.ravel()); im.update(); print('etiquette', n_)
for im in bpy.data.images:
    if im.users and im.size[0]: k = 768/max(im.size); k < 1 and im.scale(int(im.size[0]*k), int(im.size[1]*k)); im.pack()
for m in {m for me in garde for m in me.materials}: m.name = 'obj_'+m.name
json.dump(INFO, open(H+'/../modeles/objets5.json', 'w')); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(H+'/../modeles/objets5.blend'), compress=True)
