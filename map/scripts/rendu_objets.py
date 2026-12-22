"""Photo studio en plein air. python3 rendu_objets.py fichier.blend sortie.jpg largeur ech famille [cx cy cz tx ty tz lens]"""
import bpy, sys, math, os
from mathutils import Vector
f, out, W, SPP, fam = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; H = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=f); S = bpy.context.scene
for c in S.collection.children: c.hide_render = fam != 'tout' and c.name != fam
obs = [o for c in S.collection.children if not c.hide_render for o in c.objects if o.type == 'MESH' and not o.parent]; bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(v) for o in obs for v in o.bound_box]; lo = Vector([min(p[k] for p in P) for k in range(3)]); hi = Vector([max(p[k] for p in P) for k in range(3)]); c = (lo+hi)/2
me = bpy.data.meshes.new('sol'); me.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('sol', me); S.collection.objects.link(g); m = bpy.data.materials.new('sol'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', (x*90, y*90)) for i, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
for k, s in (('c', 'Base Color'), ('r', 'Roughness'), ('n', 'Normal')):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{H}/../textures/asphalt_{k}.jpg'); k != 'c' and setattr(t.image.colorspace_settings, 'name', 'Non-Color'); o_ = t.outputs[0]
    if k == 'n': q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(o_, q.inputs['Color']); o_ = q.outputs[0]
    if k == 'r': q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o_, q.inputs[0]); o_ = q.outputs[1]
    nt.links.new(o_, b.inputs[s])
me.materials.append(m)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{H}/../ciel/ciel_jour.hdr'); nt.links.new(e.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .8
l = bpy.data.lights.new('s', 'SUN'); l.energy = 5; l.color = (1, .82, .62); l.angle = .02; o = bpy.data.objects.new('s', l); S.collection.objects.link(o); o.rotation_euler = (math.radians(50), 0, math.radians(35))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 40
if len(sys.argv) > 6: q = [float(a) for a in sys.argv[6:]]; p, t = Vector(q[:3]), Vector(q[3:6]); cam.data.lens = q[6]
else: p = Vector((c.x+(hi.x-lo.x)*.10, lo.y-(hi.x-lo.x)*.62-4, (hi.x-lo.x)*.36+2.5)); t = Vector((c.x, c.y-(hi.y-lo.y)*.06, .4))
cam.location = p; cam.rotation_euler = (t-p).to_track_quat('-Z', 'Y').to_euler(); S.render.engine = 'CYCLES'; y = S.cycles; y.samples = SPP; y.use_denoising = True; y.max_bounces = 6; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(os.environ.get('EXPO', .1)); S.render.resolution_x = W; S.render.resolution_y = W*9//16; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92; S.render.filepath = out; bpy.ops.render.render(write_still=True); print('OK', out)
