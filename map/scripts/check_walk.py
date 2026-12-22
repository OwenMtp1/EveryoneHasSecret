"""Vérifie qu'un personnage (1,75 m, rayon 25 cm) peut aller à pied de la rue jusqu'à chaque pièce."""
import bpy, sys, math
from collections import deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); V, F = [], []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.users_collection and o.users_collection[0].name[:2] in ('01', '02', '03', '04', '05', '06', '11'):
        n = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(n+i for i in p.vertices) for p in o.data.polygons]
T = BVHTree.FromPolygons(V, F); g = .15; D = [Vector((math.cos(a), math.sin(a), 0)) for a in [i*math.pi/6 for i in range(12)]]; dn = Vector((0, 0, -1))
def free(x, y, z):
    if T.ray_cast(Vector((x, y, z+.4)), -dn, 1.35)[0]: return False
    return not any(T.ray_cast(Vector((x, y, z+h)), d, .25)[0] for h in (.45, .9, 1.4) for d in D)
G = {'commissariat : accueil': (22, 13.5, .15), 'commissariat : bureaux': (12.8, 17.6, .15), 'commissariat : bureau du chef': (29.5, 16.2, .15), 'commissariat : cellule 1': (11.6, 25, .15), 'commissariat : interrogatoire': (20.3, 22.5, .15), 'commissariat : vestiaire': (26, 22.2, .15), 'commissariat : salle de pause': (31.7, 23.2, .15),
     'commissariat : sortie parking': (36, 20, .15) if False else (34, 20, .15), 'supérette : rayons': (-20.6, -17.4, .15), 'supérette : réserve': (-13.8, -21.9, .15), 'immeuble : palier 1er': (-18, 15.5, 4.15), 'appartement : salon': (-13.5, 15.6, 4.15), 'appartement : salle de bain': (-13, 19.6, 4.15), 'appartement : chambre': (-14.4, 23.8, 4.15)}
import json; G.update(json.loads(bpy.context.scene['cibles'])); q = deque([(0, 0, 0.)]); seen = {(0, 0, 0): 1}; got = {}
while q and len(got) < len(G):
    i, j, z = q.popleft(); x, y = i*g, j*g
    for k, t in G.items():
        if k not in got and abs(x-t[0]) < .45 and abs(y-t[1]) < .45 and abs(z-t[2]) < .3: got[k] = 1
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        X, Y = (i+a)*g, (j+b)*g
        if not (-76 < X < 76 and -47 < Y < 61): continue
        h = T.ray_cast(Vector((X, Y, z+.45)), dn, 1.)
        if not h[0]: continue
        k = (i+a, j+b, round(h[0].z*2))
        if k in seen or h[0].z-z > .32 or not free(X, Y, h[0].z): continue
        seen[k] = 1; q.append((i+a, j+b, h[0].z))
for k in G: print('OK  ' if k in got else 'BLOQUÉ', k)
sys.exit(len(got) < len(G))
