"""Marques d'usure réelles (ambientCG, CC0) : plaques d'égout, rustines, nids-de-poule, feuilles mortes, huile, flaques, coulures, graffitis.
python3 decals.py <dossier des sets> -> modeles/objets3.blend + objets3.json + textures/marques_*.png"""
import sys, os, json, numpy as np, cv2, bpy
S = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); TX = H+'/../textures/objets2'; R = np.random.default_rng(4)
def lit(n, k=512):
    a = cv2.imread(f'{S}/{n}/{n}_1K-PNG_Color.png')[:, :, :3]; o = cv2.imread(f'{S}/{n}/{n}_1K-PNG_Opacity.png', 0); return np.dstack([a, o if o is not None else np.full(a.shape[:2], 255, 'u1')])
def r(a, w, h): return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
def bruit(n, s): q = cv2.resize(R.random((max(2, n//s)+3,)*2, np.float32), (n, n), interpolation=cv2.INTER_CUBIC); return q
def fondu(n=512, p=2.4, irr=.35): y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; d = np.sqrt(x*x+y*y)+irr*(bruit(n, 90)-.5)+irr*.5*(bruit(n, 30)-.5); return np.clip((1-d)*p, 0, 1)
A = np.zeros((2048, 2048, 4), 'u1'); cel = {}
def met(i, im, nom, w, h=None): y, x = i//4*512, i % 4*512; A[y+4:y+508, x+4:x+508] = r(im, 504, 504); cel[nom] = ('sol', x/2048, y/2048, .25, .25, w, h or w)
for i, n in enumerate(('ManholeCover001', 'ManholeCover002', 'ManholeCover005', 'ManholeCover009')): met(i, lit(n), f'egout_{i}', .82)
a = lit('AsphaltDamage001'); a[..., :3] = (a[..., :3]*.62).astype('u1'); met(4, a, 'rustine_0', 2.4, 1.7)
b = lit('AsphaltDamageSet002'); [met(5+i, b[y:y+512, x:x+512], f'trou_{i}', 1.1) for i, (y, x) in enumerate(((0, 0), (0, 512), (512, 0)))]
c = lit('AsphaltDamageSet001'); c[..., :3] = (c[..., :3]*.7).astype('u1'); [met(8+i, r(c[y0:y1], 512, 512), f'fissure_{i}', 3.6, 1.0) for i, (y0, y1) in enumerate(((0, 256), (256, 512), (512, 768)))]
f = lit('ScatteredLeaves001')
for i, (p, irr) in enumerate(((1.6, .5), (.9, .9))): q = f[i*400:i*400+512, i*300:i*300+512].copy(); m = (bruit(512, 26) < fondu(512, p, irr)*1.05); q[..., 3] = (q[..., 3]*m).astype('u1'); met(11+i, q, f'feuilles_{i}', 2.6)
q = np.zeros((512, 512, 4), 'u1'); q[..., :3] = (14, 15, 18); yy, xx = np.mgrid[-1:1:512j, -1:1:512j]; q[..., 3] = (np.clip(fondu(512, 1.8, .6)*np.clip((.97-np.sqrt(xx*xx+yy*yy))*4, 0, 1)*(.35+.75*bruit(512, 40)), 0, 1)*205).astype('u1'); met(13, q, 'huile_0', 1.5)
q = np.zeros((512, 512, 4), 'u1'); q[..., :3] = (22, 22, 24); y, x = np.mgrid[0:512, 0:512]; t = sum(np.exp(-((y-c0-14*np.sin(x/170))/17.)**2) for c0 in (150, 360)); q[..., 3] = (np.clip(t*(.35+.6*bruit(512, 22))*np.clip(np.minimum(x, 511-x)/130, 0, 1), 0, 1)*150).astype('u1'); met(14, q, 'pneus_0', 5.5, 2.2)
q = lit('ChewingGum001')[:512, :512].copy(); q[..., :3] = (q[..., :3]*.42).astype('u1'); q[..., 3] = (q[..., 3]*(fondu(512, 2.5, .3))).astype('u1'); met(15, q, 'taches_0', 2.8)
cv2.imwrite(TX+'/marques_sol.png', A)
fl = np.zeros((512, 1024, 4), 'u1'); fl[..., :3] = (30, 27, 25)
for i in range(2): fl[:, i*512:(i+1)*512, 3] = (np.clip(fondu(512, 5, .95)*1.3, 0, 1)*215).astype('u1'); cel[f'flaque_{i}'] = ('eau', i*.5, 0, .5, 1, 2.6, 1.9)
cv2.imwrite(TX+'/marques_eau.png', fl)
g = lit('GraffitiSet001'); cv2.imwrite(TX+'/marques_tag.png', g)
for i in range(16): cel[f'tag_{i}'] = ('tag', i % 4*.25, i//4*.25, .25, .25, 1.7, 1.7)
M = np.zeros((2048, 2048, 4), 'u1'); y = 0
for n in ('Leaking001', 'Leaking003', 'Leaking004', 'Leaking007', 'Leaking008'):
    q = lit(n); h = q.shape[0]//(1 if q.shape[0] == 256 else 2)*1; q = r(q, 2048, 512 if q.shape[0] == 512 else 256); M[y:y+q.shape[0]] = q; bas = n > 'Leaking006'
    for j in range(2): cel[f'{"moisi" if bas else "coulure"}_{len([1 for k in cel if k.startswith("moisi" if bas else "coulure")])}'] = ('mur', j*.5, y/2048, .5, q.shape[0]/2048, 4., .8 if bas else 2.)
    y += q.shape[0]
q = r(lit('Leaking006'), 40, 128) if 0 else None; cv2.imwrite(TX+'/marques_mur.png', M)
bpy.ops.wm.read_factory_settings(use_empty=True); mats = {}; INFO = {}
for k, ro in (('sol', .85), ('eau', .03), ('tag', .6), ('mur', .9)):
    m = bpy.data.materials.new('dk_'+k); m.use_nodes = True; n = m.node_tree.nodes; bs = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TX}/marques_{k}.png'); m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color']); m.node_tree.links.new(t.outputs['Alpha'], bs.inputs['Alpha']); bs.inputs['Roughness'].default_value = ro; m.blend_method = 'BLEND'; mats[k] = m
for n, (k, u, v, du, dv, w, h) in cel.items():
    v = 1-v-dv; P = [(-w/2, -h/2, .012), (w/2, -h/2, .012), (w/2, h/2, .012), (-w/2, h/2, .012)] if k in ('sol', 'eau') else [(-w/2, -.012, 0), (w/2, -.012, 0), (w/2, -.012, h), (-w/2, -.012, h)]
    me = bpy.data.meshes.new('dk_'+n); me.from_pydata(P, [], [(0, 1, 2, 3)]); me.materials.append(mats[k]); L = me.uv_layers.new(); [setattr(L.data[i], 'uv', q) for i, q in enumerate(((u, v), (u+du, v), (u+du, v+dv), (u, v+dv)))]; me.use_fake_user = True; INFO['dk_'+n] = [w, h, .01, 1] if k in ('sol', 'eau') else [w, .01, h, 1]
json.dump(INFO, open(H+'/../modeles/objets3.json', 'w')); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(H+'/../modeles/objets3.blend'), compress=True); print(len(INFO), list(INFO))
