"""Armes, engins et équipement (Objaverse / Sketchfab, CC BY 4.0) -> modeles/objets7.blend + objets7.json. python3 modeles7.py <dossier glb> <dossier de choix.py>
Armes : canon ou lame vers +X, dessus vers +Z, origine à la poignée. Équipement : posé au sol, centré."""
import bpy, bmesh, sys, os, json, numpy as np
from mathutils import Matrix, Vector
SRC, CH = sys.argv[1:3]; sys.path.insert(0, CH); from choix_armes import A, B, C
H = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True)
LONG = dict(couteau=.32, papillon=.25, karambit=.20, cuisine=.32, cran=.24, machette=.62, kukri=.46, matraque=.62, tonfa=.60, batte=.86, batte_alu=.86, batte_clous=.86, hache=.82, hachette=.42, tomahawk=.48, katana=1.02, cle=.46, pelle=1.02, marteau=.36, poing_us=.12, p1911=.22, p92=.22, p320=.21, aigle=.27, revolver=.27, rev500=.34, rhino=.19, taser=.20, fusee=.21, mac=.46, mp5=.66, thompson=.84, pm85=.46, agram=.48, p90=.52, ar15=.84, ak=.88, ak74=.93, sg=.90, scar=.90, m16=.99, pompe=1.05, pompe_bois=1.05, juxta=1.08, pompe_tac=1.05, pompe_noir=1.02, scie=1.0, sniper=1.18, sniper_vert=1.16, m40=1.12, svd=1.22, g28=1.08, rpg=1.25, lance_gren=.72, lance_gren2=.74, lmg=1.12, m249=1.05, flamme=1.1, arbalete=.80,
 g_frag=.105, g_f1=.12, g_rgd=.115, g_fumi=.145, g_flash=.135, g_manche=.35, molotov=.30, dynamite=.24, c4=.26, c4_code=.24, charge=.28, claymore=.22, mine=.31)
HAUT = dict(gilet=.58, gilet_lourd=.60, caisse_mun=.42, caisse_arme=.45, caisse_vert=.36, boite_mun=.19, trousse=.26, trousse_tac=.22, talkie=.22, telephone=.15, coffre=.62, coffre_ancien=1.25, chantier=1.55, barrieres=1.25, tente=2.7, tour_garde=6.8, sacs_sable=1.05, sacs_sable2=1.05, tas_sacs=.35, cone=.72, bouclier=1.15, jerrican=.47, radio=.32, etabli=1.25, ratelier=1.95, beton=.92, barriere_foule=1.1, caisse_larg=.75, caisse_mil=.62, sac_sport=.34, cagoule=.30)
# corrections vues à l'œil : t = tourner de 180° (canon à l'envers), r = retourner tête en bas, q = quart de tour autour du canon
FIX = json.load(open(H+'/armes_fix.json')) if os.path.exists(H+'/armes_fix.json') else {}
INFO, garde = {}, []
for nom, f in {**A, **B, **C}.items():
    p = f'{SRC}/{f}.glb'
    if not os.path.exists(p): print('absent', nom); continue
    av = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); bpy.context.view_layer.update(); O = [o for o in bpy.data.objects if o not in av and o.type == 'MESH' and len(o.data.polygons)]
    dg = bpy.context.evaluated_depsgraph_get(); Q = []
    for o in O: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); q = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(q); Q.append(q)
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in av and o not in Q]
    for q in Q:
        while len(q.data.uv_layers) > 1: q.data.uv_layers.remove(q.data.uv_layers[-1])
        q.data.uv_layers and setattr(q.data.uv_layers[0], 'name', 'UVMap')
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in Q]; bpy.context.view_layer.objects.active = Q[0]; len(Q) > 1 and bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; bm = bmesh.new(); bm.from_mesh(o.data); D = max(o.dimensions); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5*D)
    arme = nom in LONG; fx = FIX.get(nom, '')
    if arme and 'g' not in fx: # on garde le plus gros ensemble de morceaux qui se touchent (balles et chargeurs de présentation écartés)
        vu, I = set(), []
        for a in bm.faces:
            if a in vu: continue
            st, l = [a], []; vu.add(a)
            while st: x = st.pop(); l.append(x); [(vu.add(y), st.append(y)) for e in x.edges for y in e.link_faces if y not in vu]
            I.append(l)
        BB = [(np.min([v.co for x in l for v in x.verts], 0), np.max([v.co for x in l for v in x.verts], 0)) for l in I]; P = list(range(len(I)))
        def fd(i):
            while P[i] != i: P[i] = P[P[i]]; i = P[i]
            return i
        lo = np.array([b[0] for b in BB]); hi = np.array([b[1] for b in BB]); m = D*.012
        for i in range(len(I)):
            for j in np.where((lo[i]-m < hi).all(1) & (lo-m < hi[i]).all(1))[0]: P[fd(i)] = fd(int(j))
        g = {}; [g.setdefault(fd(i), []).extend(l) for i, l in enumerate(I)]; best = max(g.values(), key=lambda l: np.prod(np.ptp([v.co for x in l for v in x.verts], 0)+.02*D)*len(l)**.5); s = set(best)
        from scipy.spatial import cKDTree
        isl = [l for i, l in enumerate(I) if l[0] in s]; tot = len(s)
        if 'b' in fx and 1 < len(isl) < 400:
            pts = [np.array([v.co for x in l for v in x.verts]) for l in isl]
            gr = list(range(len(isl))) # morceaux regroupés par contact, on ne garde que le plus gros ensemble
            def ra(i):
                while gr[i] != i: i = gr[i]
                return i
            KD = [cKDTree(p_) for p_ in pts]; bo = [(p_.min(0)-.004*D, p_.max(0)+.004*D) for p_ in pts]
            for a_ in range(len(isl)):
                for b_ in range(a_):
                    if ra(a_) != ra(b_) and (bo[a_][0] < bo[b_][1]).all() and (bo[b_][0] < bo[a_][1]).all() and min(KD[a_].query(pts[b_])[0].min(), 9) < .006*D: gr[ra(a_)] = ra(b_)
            tl = {}
            for a_ in range(len(isl)): tl[ra(a_)] = tl.get(ra(a_), 0)+len(isl[a_])
            pr = max(tl, key=tl.get)
            for a_, l in enumerate(isl):
                if ra(a_) != pr: s -= set(l)
            print(nom, 'ensembles', sorted(tl.values()))
        bmesh.ops.delete(bm, geom=[x for x in bm.faces if x not in s], context='FACES')
    bm.to_mesh(o.data); bm.free(); me = o.data; V = np.array([v.co for v in me.vertices])
    if arme:
        d = np.ptp(V, 0); ax = list(np.argsort(-d)); lg = ax[0]
        if lg == 2: ha = ax[1]  # debout : la largeur devient la hauteur
        else: ha = 2 if d[2] > .35*sorted(d)[1] and 'q' not in fx else [a for a in range(3) if a not in (lg, 2)][0]
        ep = 3-lg-ha; R = np.zeros((3, 3)); R[0, lg] = 1; R[2, ha] = 1; R[1, ep] = 1
        if np.linalg.det(R) < 0: R[1] *= -1
        V2 = V@R.T; x = (V2[:, 0]-V2[:, 0].min())/np.ptp(V2[:, 0]); e = [np.ptp(V2[(x >= a) & (x <= a+.22)][:, 2]) for a in (0, .78)]
        if e[1] > e[0]: R = np.diag([-1, -1, 1])@R
        if 't' in fx: R = np.diag([-1, -1, 1])@R
        if 'r' in fx: R = np.diag([1, -1, -1])@R
        V2 = V@R.T; 
        if 'p' in fx or 'a' in fx: # arme présentée en biais : on la remet à l'horizontale
            t_ = np.radians(float(fx.split('a')[1])) if 'a' in fx else -np.arctan2(*np.linalg.eigh(np.cov((V2[:, [0, 2]]).T))[1][::-1, 1])
            if 'a' not in fx: t_ = (t_+np.pi/2) % np.pi-np.pi/2
            R = np.array([[np.cos(t_), 0, -np.sin(t_)], [0, 1, 0], [np.sin(t_), 0, np.cos(t_)]])@R; V2 = V@R.T
        k = LONG[nom]/np.ptp(V2[:, 0]); c = (V2.min(0)+V2.max(0))/2; M = Matrix.Scale(k, 4) @ Matrix(R.tolist()).to_4x4(); me.transform(M); me.transform(Matrix.Translation(-Vector((c*k).tolist())))
        nm = {**A}.get(nom) and nom or nom; mx = 5200 if LONG[nom] > .4 else 3000
    else:
        if fx.lstrip('-').isdigit(): me.transform(Matrix.Rotation(np.radians(int(fx)), 4, 'Z')); V = np.array([v.co for v in me.vertices])
        k = HAUT[nom]/np.ptp(V[:, 2]); lo, hi = V.min(0), V.max(0); me.transform(Matrix.Scale(k, 4) @ Matrix.Translation((-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, -lo[2]))); mx = 6000 if HAUT[nom] > 1 else 2800
    nf = sum(len(p_.vertices)-2 for p_ in me.polygons)
    if nf > mx: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = mx/nf; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    us = sorted({p_.material_index for p_ in me.polygons}); mats = [me.materials[i] if i < len(me.materials) else None for i in us] or [None]; mi = [us.index(p_.material_index) for p_ in me.polygons]; me.materials.clear(); [me.materials.append(m_ or bpy.data.materials.new('gris')) for m_ in mats]; me.polygons.foreach_set('material_index', mi)
    n = ('arme_' if arme else 'eq_')+nom; bpy.data.objects.remove(o); me.name = n; me.use_fake_user = True; garde.append(me); V = np.array([v.co for v in me.vertices]); INFO[n] = [round(float(x_), 3) for x_ in np.ptp(V, 0)]+[len(me.polygons)]; print(n, INFO[n], len(mats), flush=True)
for im in bpy.data.images:
    if im.users and im.size[0]: k = 768/max(im.size); k < 1 and im.scale(int(im.size[0]*k), int(im.size[1]*k)); im.pack()
for m in {m for me in garde for m in me.materials}: m.name = 'obj_a_'+m.name
json.dump(INFO, open(H+'/../modeles/objets7.json', 'w')); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(H+'/../modeles/objets7.blend'), compress=True)
