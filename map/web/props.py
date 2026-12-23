"""Bibliothèque d'objets scannés pour le navigateur : un fichier par modèle (variantes et version lointaine dedans).
python3 web/props.py [modèle…]  -> data/o_<modèle>.glb + data/props.json {objet: [fichier, taille, hauteur, rayon]}"""
import bpy, sys, os, json, re, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RAW = '/tmp/web/rawo'; os.makedirs(RAW, exist_ok=True); D = {}; bpy.ops.wm.read_factory_settings(use_empty=True); SAUTE = re.compile('grass_|fir_tree|street_lamp_0[12]$x')
for f in ('objets', 'objets2', 'objets3', 'objets5', 'objets6', 'objets7'):
    J = json.load(open(f'{H}/../modeles/{f}.json'))
    with bpy.data.libraries.load(f'{H}/../modeles/{f}.blend') as (a, b): b.meshes = [n for n in a.meshes if n in J and n not in D]; L = list(b.meshes)
    for n, me in zip(L, b.meshes): D[n] = me
G = {}
for n in D:
    if not SAUTE.search(n): G.setdefault('dk_'+D[n].materials[0].name[3:].split('.')[0] if n.startswith('dk_') else re.sub(r'(?<=[a-z\d])_\d+$', '', n) if re.sub(r'_\d+$', '', n)+'_0' in D else n, []).append(n)
seul = sys.argv[1:]; IDX = json.load(open(H+'/data/props.json')) if seul and os.path.exists(H+'/data/props.json') else {}
for g, N in G.items():
    if seul and g not in seul: continue
    O = []
    for n in N: o = bpy.data.objects.new(n, D[n]); bpy.context.scene.collection.objects.link(o); O.append(o); P = np.array([v.co for v in D[n].vertices]); lo, hi = P.min(0), P.max(0); IDX[n] = [g, round(float((hi-lo).max()), 2)]+[round(float(v), 3) for v in (*lo, *hi)]
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]
    bpy.ops.export_scene.gltf(filepath=f'{RAW}/o_{g}.glb', export_format='GLB', use_selection=True, export_image_format='AUTO', export_animations=False); [bpy.data.objects.remove(o) for o in O]
json.dump(IDX, open(H+'/data/props.json', 'w'), separators=(',', ':')); print(len(IDX), 'objets', len(G), 'fichiers')
