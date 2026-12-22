"""Assemble les modèles allégés en une seule bibliothèque : modeles/objets.blend + textures/objets/"""
import bpy, os, json, re
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); O = '/tmp/ph/leger/'; T = os.path.join(H, '..', '..', 'textures', 'objets'); os.makedirs(T, exist_ok=True); OUT = os.path.join(H, '..', '..', 'modeles')
MUR = 'dartboard fancy_picture_frame_01 fancy_picture_frame_02 fire_alarm hanging_picture_frame_02 industrial_wall_lamp ornate_mirror_01 power_box_01 security_camera_02 vintage_telephone_wall_clock wall_clock security_light'.split(); PLAF = 'Chandelier_01 Chandelier_02 Chandelier_03 ceiling_fan caged_hanging_light hanging_industrial_lamp modern_ceiling_lamp_01'.split()
SKIP = 'jacaranda_tree tree_small_02 island_tree_02 steel_frame_shelves_01 modular_street_seating bench_vice_01 book_pattern industrial_caged_sconce shrub_02 street_rat'.split()
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; info = {}
for f in sorted(os.listdir(O)):
    s = f[:-6]
    if not f.endswith('.blend') or s in SKIP: continue
    with bpy.data.libraries.load(O+f) as (a, b): b.objects = a.objects
    obs = [o for o in b.objects if o and len(o.data.polygons)]; bb = {o: ([min(v.co[k] for v in o.data.vertices) for k in range(3)], [max(v.co[k] for v in o.data.vertices) for k in range(3)]) for o in obs}; cl = []
    for o in obs:
        S.collection.objects.link(o); lo, hi = bb[o]; m = [c for c in cl if any(all(lo[k] < bb[q][1][k]+.006 and hi[k] > bb[q][0][k]-.006 for k in (0, 1)) for q in c)]; n = [o]
        for c in m: n += c; cl.remove(c)
        cl.append(n)
    cl.sort(key=lambda c: min(bb[o][0][0] for o in c))
    for i, c in enumerate(cl):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in c]; bpy.context.view_layer.objects.active = c[0]; len(c) > 1 and bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; me = o.data
        lo = [min(v.co[k] for v in me.vertices) for k in range(3)]; hi = [max(v.co[k] for v in me.vertices) for k in range(3)]; d = max(hi[k]-lo[k] for k in range(3)); veg = any(k in s for k in ('plant', 'fern', 'grass', 'botany', 'pachira', 'calathea', 'shrub'))
        t = sum(len(p.vertices)-2 for p in me.polygons); lim = 1e9 if veg else 900 if d < .13 else 2000 if d < .45 else 5000 if d < 1. else 8000
        if t > lim: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = lim/t; q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me = q
        y = hi[1] if s in MUR else (lo[1]+hi[1])/2; z = hi[2] if s in PLAF else (lo[2]+hi[2])/2 if s in MUR else lo[2]; me.transform(Matrix.Translation((-(lo[0]+hi[0])/2, -y, -z))); nm = s if len(cl) == 1 else f'{s}_{i}'; me.name = nm; o.name = nm; info[nm] = [round(hi[k]-lo[k], 3) for k in range(3)]+[sum(len(p.vertices)-2 for p in me.polygons)]
    ids = {}
    for o in [x for c in cl for x in c]:
        try: ms = [m for m in o.data.materials if m]
        except ReferenceError: continue
        for m in ms:
            m.name = 'obj_'+s if not m.name.startswith('obj_') else m.name
            for l in m.node_tree.links:
                if l.from_node.type == 'TEX_IMAGE' and l.from_node.image and l.from_node.image not in ids: ids[l.from_node.image] = False
            for l in m.node_tree.links:
                if l.from_node.type == 'TEX_IMAGE' and l.to_socket.name == 'Alpha' and l.from_node.image: ids[l.from_node.image] = True
    for k, (im, al) in enumerate(ids.items()):
        p = os.path.join(T, f'{s}_{k}.'+('png' if al else 'jpg')); im.file_format = 'PNG' if al else 'JPEG'; im.save(filepath=p, quality=84); 
        if im.packed_file: im.unpack(method='REMOVE')
        im.filepath = p; im.name = os.path.basename(p)
me = [m for m in bpy.data.meshes if m.name in info]; bpy.context.preferences.filepaths.save_version = 0
for m in me: m.use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'objets.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
json.dump(info, open(os.path.join(OUT, 'objets.json'), 'w'), indent=0, sort_keys=True); print(len(info), 'objets'); [print(k, *v) for k, v in sorted(info.items()) if re.search(r'_\d+$', k) and k[-2:] not in ('01', '02', '03', '04')]
