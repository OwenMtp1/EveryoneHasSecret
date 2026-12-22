"""Rendus Cycles. Usage : python3 render.py quartier.blend dossier largeur echantillons [vues...]"""
import bpy, sys, math, os
from mathutils import Vector
f, out, W, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); want = sys.argv[5:]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f); S = bpy.context.scene
# nom : (caméra, cible, focale, exposition)
V = {'01_rue': ((-31, -3.6, 1.75), (6, 5.2, 4.2), 26, .25), '02_vue_aerienne': ((-34, -66, 74), (3, 1, 0), 27, .1), '03_commissariat': ((3.5, -8.5, 2.1), (22.5, 12, 3.6), 24, .2),
     '04_commissariat_accueil': ((18.0, 11.9, 1.75), (23.6, 18.4, 1.35), 19, .3), '05_commissariat_bureaux': ((16.5, 11.8, 1.8), (11, 18, 1.1), 19, .35), '06_commissariat_cellules': ((16.7, 21.4, 1.75), (10.8, 24.9, 1.15), 18, .7),
     '07_superette': ((-10.2, -12.6, 1.8), (-20, -20.4, 1.1), 19, .3), '08_appartement_salon': ((-10.0, 17.0, 5.75), (-14.6, 12.4, 5.05), 19, 1.2), '09_appartement_cuisine': ((-15.3, 12.0, 5.8), (-10.6, 17.4, 5.1), 19, 1.1), '10_appartement_chambre': ((-15.2, 21.8, 5.8), (-11.2, 25.6, 4.9), 19, 1.4),
     '11_escalier': ((-18.9, 12.2, 1.75), (-17.2, 19, 2.3), 20, .7), '12_facade_superette': ((2.5, 1.5, 1.8), (-15.5, -13, 3.6), 24, .6), '13_parc': ((23.4, -41.2, 1.8), (20, -24, 2.4), 24, .5), '14_carrefour': ((-7.2, -8.6, 1.75), (15, 14.5, 4.4), 24, .2), '15_nuit': ((-1.5, -9.2, 1.8), (-19, 13, 3.6), 22, 2.4)}
import json; V.update(json.loads(S['vues'])); V.pop('14_carrefour', 0)
w = bpy.data.worlds.new('ciel'); S.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_elevation = math.radians(31); sky.sun_rotation = math.radians(248); sky.sun_size = math.radians(.6); sky.aerosol_density = 1.6; sky.air_density = 1.1
nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .13
S.render.engine = 'CYCLES'; c = S.cycles; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
S.render.resolution_x = W; S.render.resolution_y = W*9//16; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_start = .05; cam.data.clip_end = 1500; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
lamps = [o for o in bpy.data.objects if o.name.startswith('lampadaire')]
def nuit():
    nt.links.clear(); bg = nt.nodes['Background']; nt.links.new(bg.outputs[0], nt.nodes['World Output'].inputs[0]); bg.inputs[0].default_value = (.05, .09, .2, 1); bg.inputs[1].default_value = .10
    for o in lamps:
        if o.location.length > 60: continue
        l = bpy.data.lights.new('nuit', 'SPOT'); l.energy = 1500; l.color = (1, .72, .42); l.spot_size = 2.4; l.spot_blend = .8; l.shadow_soft_size = .2; q = bpy.data.objects.new('nuit', l); S.collection.objects.link(q); q.location = o.matrix_world @ Vector((0, -2.1, 7.75))
for n, (p, t, l, e) in V.items():
    if want and not any(n.startswith(q) for q in want): continue
    if 'nuit' in n: nuit()
    cam.location = p; cam.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = l; S.view_settings.exposure = e; S.render.filepath = os.path.join(out, n+'.jpg'); bpy.ops.render.render(write_still=True); print('OK', n, flush=True)
