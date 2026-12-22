"""Deuxième lot d'objets scannés (Poly Haven, CC0) : glTF 1k -> modeles/objets2.blend + modeles/objets2.json + textures/objets2/.
python3 modeles2.py <dossier des glTF>. Un modèle qui contient plusieurs variantes séparées devient slug_0, slug_1…"""
import bpy, bmesh, sys, os, json, math, numpy as np
from mathutils import Vector, Matrix
SRC = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); TX = H+'/../textures/objets2'; os.makedirs(TX, exist_ok=True)
ENTIER = {'chess_set', 'chemistry_set', 'tea_set_01', 'painted_wooden_sofa', 'chinese_screen_panels', 'wheelchair_01', 'overhead_crane', 'large_iron_gate', 'katana_stand_01', 'stone_fire_pit', 'dutch_ship_medium', 'cannon_01', 'GothicBed_01', 'filmstrip_projector_8mm', 'modular_wooden_pier', 'garden_hose_wall_mounted_01', 'projector_screen', 'wooden_barrels_01', 'treasure_chest', 'flood_lights', 'portable_searchlight', 'seeding_tray_01'}
SAUTE = {'fir_tree_01', 'pine_sapling_small', 'dandelion_01', 'bark_debris_01'}
bpy.ops.wm.read_factory_settings(use_empty=True); INFO = {}; garde = []
def image(img, nom, t=512):
    if img.get('fait'): return img
    w, h = img.size; k = t/max(w, h, 1); k < 1 and img.scale(max(1, int(w*k)), max(1, int(h*k))); a = img.depth == 32 and img.alpha_mode != 'NONE' and nom.endswith('A'); f = f'{TX}/{nom[:-1] if a else nom}.{"png" if a else "jpg"}'; img.file_format = 'PNG' if a else 'JPEG'; img.filepath_raw = f; img.save(quality=88) if not a else img.save(); img['fait'] = 1; img.name = os.path.basename(f); [img.unpack(method='REMOVE') for _ in (0,) if img.packed_file]; img.filepath = f; img.reload(); return img
for s in sorted(os.listdir(SRC)):
    if s in SAUTE or not os.path.exists(f'{SRC}/{s}/{s}.gltf'): continue
    av = set(bpy.data.objects); 
    try: bpy.ops.import_scene.gltf(filepath=f'{SRC}/{s}/{s}.gltf')
    except Exception as e: print('!!', s, str(e)[:100]); continue
    bpy.context.view_layer.update(); N = [o for o in bpy.data.objects if o not in av]; O = [o for o in N if o.type == 'MESH' and len(o.data.polygons)]; B = []
    for o in O: P = np.array([o.matrix_world @ v.co for v in o.data.vertices]); B.append((P.min(0), P.max(0)))
    G = list(range(len(O))); f_ = lambda i: i if G[i] == i else f_(G[i]); mg = .012
    for i in range(len(O)):
        for j in range(i):
            if s in ENTIER or all(B[i][0][k]-mg < B[j][1][k] and B[j][0][k]-mg < B[i][1][k] for k in range(3)): G[f_(i)] = f_(j)
    R = sorted({f_(i) for i in range(len(O))}, key=lambda r: (round(-B[r][0][1], 1), B[r][0][0])); mats = {}
    for q, r in enumerate(R):
        nom = s if len(R) == 1 else f'{s}_{q}'; bm = bmesh.new(); ms = []
        for i, o in enumerate(O):
            if f_(i) != r: continue
            me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().copy(); me.transform(o.matrix_world); base = len(ms); ms += [m for m in o.data.materials] or [None]; me.polygons.foreach_set('material_index', [base+min(p.material_index, max(0, len(o.data.materials)-1)) for p in me.polygons]); bm.from_mesh(me)
        me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); idx = {}; uni = []
        for m in ms:
            if m not in uni: uni.append(m)
        me.polygons.foreach_set('material_index', [uni.index(ms[p.material_index]) for p in me.polygons]); [me.materials.append(m) for m in uni]
        P = np.array([v.co for v in me.vertices]); lo, hi = P.min(0), P.max(0); d = hi-lo; c = Vector(((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2])) if len(R) > 1 else Vector((0, 0, 0)); me.transform(Matrix.Translation(-c)); n = sum(len(p.vertices)-2 for p in me.polygons); al = any(m and m.name and any(x.type == 'TEX_IMAGE' and x.outputs['Alpha'].is_linked for x in m.node_tree.nodes) for m in uni)
        cible = 9000 if max(d) > 1.5 else 6000 if max(d) > .7 else 3000 if max(d) > .3 else 1500; cible = 14000 if al else cible; o = bpy.data.objects.new(nom, me)
        if n > cible and not al:
            bpy.context.scene.collection.objects.link(o); b2 = bmesh.new(); b2.from_mesh(me); bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=1e-5); b2.to_mesh(me); b2.free(); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = cible/n; md.use_collapse_triangulate = True; me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me2.name = nom+'_'; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); me = me2; me.name = nom; o = None
        elif n > cible: # feuillage : on retire des îlots entiers
            b2 = bmesh.new(); b2.from_mesh(me); b2.faces.ensure_lookup_table(); vu = set(); I = []
            for f in b2.faces:
                if f in vu: continue
                p, L = [f], []; vu.add(f)
                while p:
                    x = p.pop(); L.append(x); [(vu.add(y), p.append(y)) for e in x.edges for y in e.link_faces if y not in vu]
                I.append(L)
            rn = np.random.default_rng(3).permutation(len(I)); k = 0; sup = []
            for j in rn: k += len(I[j]); k > cible and len(I[j]) < cible*.5 and sup.extend(I[j])
            bmesh.ops.delete(b2, geom=sup, context='FACES'); b2.to_mesh(me); b2.free()
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.name = nom; me.use_fake_user = True; garde.append(me); INFO[nom] = [round(float(v), 3) for v in d]+[len(me.polygons)]
    for k, m in enumerate(dict.fromkeys(m for r in garde[-len(R):] for m in r.materials if m)):
        m.name = f'obj_{s}.{k:03d}' if k else f'obj_{s}'
        for i, x in enumerate(x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image): image(x.image, f'{s}_{k}_{i}'+('A' if x.outputs['Alpha'].is_linked else ''))
    [bpy.data.objects.remove(o) for o in N]; print('ok', s, len(R), [INFO[k][3] for k in (s,) if k in INFO], flush=True)
for me in list(bpy.data.meshes):
    if me not in garde: bpy.data.meshes.remove(me)
bpy.data.orphans_purge(do_recursive=True); json.dump(INFO, open(H+'/../modeles/objets2.json', 'w')); f = os.path.abspath(H+'/../modeles/objets2.blend'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=True); print(len(INFO))
