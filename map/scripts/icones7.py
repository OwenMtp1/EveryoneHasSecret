"""icônes des armes et de l'équipement : web/data/icones.webp + icones.json (cases de 192 x 120)"""
import bpy, json, os, math, numpy as np
from mathutils import Vector
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(H+'/../modeles/objets7.json')); bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(H+'/../modeles/objets7.blend') as (a, b): b.meshes = list(J)
S = bpy.context.scene; W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1.1
l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 4; l.rotation_euler = (.8, .3, .3); S.collection.objects.link(l); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'
S.render.engine = 'CYCLES'; S.cycles.samples = 14; S.cycles.use_denoising = False; S.render.film_transparent = True; S.render.resolution_x, S.render.resolution_y = 192, 120; S.view_settings.view_transform = 'Standard'
N = list(J); c = 10; A = Image.new('RGBA', (192*c, 120*math.ceil(len(N)/c))); I = {}
for i, n in enumerate(N):
    o = bpy.data.objects.new(n, bpy.data.meshes[n]); S.collection.objects.link(o); V = np.array([v.co for v in o.data.vertices]); m = Vector(((V.min(0)+V.max(0))/2).tolist()); ar = n.startswith('arme_'); d = Vector((0, -1, .12)) if ar else Vector((.55, -1, .5)); cam.location = m+d*20; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); P = np.array([cam.matrix_world.inverted() @ Vector(v.tolist()) for v in V[::3]]); e = np.ptp(P[:, :2], 0); q = (P[:, :2].max(0)+P[:, :2].min(0))/2; cam.location = cam.location+cam.matrix_world.to_3x3() @ Vector((q[0], q[1], 0)); cam.data.ortho_scale = max(e[0], e[1]*1.6)*1.08
    S.render.filepath = '/tmp/web/ic.png'; bpy.ops.render.render(write_still=True); A.paste(Image.open('/tmp/web/ic.png').convert('RGBA'), (i % c*192, i//c*120)); I[n] = [i % c, i//c]; bpy.data.objects.remove(o)
A.save(H+'/../web/data/icones.webp', quality=82); json.dump(dict(c=c, n=I), open(H+'/../web/data/icones.json', 'w'), separators=(',', ':')); print(A.size)
