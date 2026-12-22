"""30 personnages « parents » (15 hommes, 15 femmes) + mannequins mélangeables.
python3 personnages.py [filtre] -> modeles/personnages.blend, export/personnages.glb, export/createur_{homme,femme}.glb"""
import sys
from vetements import *
A, C, E_u = (1, 0, 0), (0, 1, 0), (0, 0, 1)
mix = lambda a=0, s=0, c=0: (a, s, c)
def D_(**k): return {a.replace('_', '-'): v for a, v in k.items()}
def P_(n, **k): return n, k
# nom, morphologie, visage (détails), teint, yeux, coiffure+couleur, poils, tenue
G = [
 ('victor', 'male', dict(age=.15, muscle=.70, poids=.52, taille=.25, eth=E_u), D_(head_square=.7, chin_width_incr=.6, nose_hump_incr=.5, cheek_bones_incr=.4), 'clair', 'bleu', ('arriere', '3b2a1c'), dict(barbe=.45), 'costume'),
 ('malik', 'male', dict(muscle=.85, poids=.5, taille=.35, eth=A), D_(head_rectangular=.5, mouth_lowerlip_volume_incr=.3, chin_prominent_incr=.4), 'cafe', 'noir', ('ras', '0d0a08'), dict(bouc=.8, mou=.6), 'basket'),
 ('enzo', 'male', dict(muscle=.55, poids=.42, eth=mix(.1, 0, .9)), D_(head_oval=.6, nose_scale_vert_incr=.4, eyebrows_angle_down=.4), 'dore', 'brun', ('degrade', '1d130d'), dict(barbe=.30, tatou=True), 'rue'),
 ('kenji', 'male', dict(muscle=.50, poids=.38, eth=C), D_(head_diamond=.5, nose_width1_decr=.3, chin_triangle=.4), 'dore', 'noir', ('raie', '0f0c0b'), {}, 'patron'),
 ('dusty', 'male', dict(age=.55, muscle=.45, poids=.78, eth=E_u), D_(head_round=.7, nose_volume_incr=.7, neck_double_incr=.6), 'rose', 'gris', ('ras', '6a5a4a'), dict(barbe=.95), 'biker'),
 ('ramon', 'male', dict(age=.35, muscle=.62, poids=.66, taille=-.1, eth=mix(.25, .25, .5)), D_(head_square=.5, nose_width2_incr=.5, mouth_scale_horiz_incr=.3), 'mat', 'brun', ('arriere', '14100d'), dict(mou=1.), 'mecano'),
 ('oleg', 'male', dict(age=.30, muscle=.92, poids=.70, taille=.55, eth=E_u), D_(head_rectangular=.7, forehead_nubian_incr=.4, chin_width_incr=.8, nose_hump_incr=.6), 'porcelaine', 'bleu', ('ras', '9a8466'), dict(barbe=.25), 'videur'),
 ('samir', 'male', dict(muscle=.52, poids=.46, eth=mix(.25, 0, .75)), D_(nose_curve_convex=.6, head_oval=.4, eyebrows_trans_down=.3), 'olive', 'noisette', ('boucles', '17100c'), dict(barbe=.85), 'survet'),
 ('leo', 'male', dict(muscle=.45, poids=.34, eth=E_u), D_(head_triangular=.4, nose_scale_vert_decr=.3, mouth_upperlip_volume_incr=.3), 'clair', 'vert', ('court', 'b08a50'), {}, 'skate'),
 ('andre', 'male', dict(age=.95, muscle=.35, poids=.55, taille=-.15, eth=A), D_(nose_volume_incr=.4, head_oval=.3), 'brun', 'brun', ('court', 'b9b6b0'), dict(barbe=.6), 'papy'),
 ('officier_ray', 'male', dict(age=.25, muscle=.72, poids=.60, taille=.2, eth=mix(.5, 0, .5)), D_(head_square=.6, chin_cleft_incr=.7), 'mat', 'brun', ('ras', '15100c'), dict(mou=.8), 'police'),
 ('sergent_cole', 'male', dict(age=.20, muscle=.80, poids=.50, taille=.3, eth=E_u), D_(cheek_bones_incr=.6, chin_width_incr=.4, nose_scale_depth_incr=.3), 'rose', 'gris', ('ras', '4a3622'), dict(barbe=.35), 'soldat'),
 ('tariq', 'male', dict(muscle=.66, poids=.44, taille=.15, eth=mix(.8, 0, .2)), D_(head_diamond=.4, cheek_bones_incr=.5), 'ebene', 'noir', ('nattes', '0c0908'), dict(bouc=.5), 'gang_vert'),
 ('mateo', 'male', dict(muscle=.60, poids=.52, taille=-.2, eth=mix(.1, .45, .45)), D_(head_square=.3, nose_width2_incr=.3), 'mat', 'noir', ('degrade', '0f0b09'), dict(mou=.5, bouc=.4, tatou=True), 'gang_violet'),
 ('walter', 'male', dict(age=.75, muscle=.42, poids=.72, eth=E_u), D_(head_fat_incr=.4, nose_hump_incr=.4, eye_bag_incr=.6), 'rose', 'bleu', ('court', 'c4bfb6'), dict(mou=.7), 'chantier'),
 ('nina', 'female', dict(muscle=.55, poids=.42, taille=.1, eth=E_u), D_(head_oval=.6, mouth_upperlip_volume_incr=.5, mouth_lowerlip_volume_incr=.4, cheek_bones_incr=.3), 'clair', 'vert', ('long', '5a321a'), dict(levres='a83a42', fard='6a4a42'), 'affaires'),
 ('aisha', 'female', dict(muscle=.60, poids=.46, taille=.15, eth=A), D_(head_diamond=.4, cheek_bones_incr=.6, mouth_lowerlip_volume_incr=.3), 'cafe', 'noir', ('afro', '120c0a'), dict(levres='7a2a34'), 'street_f'),
 ('mei', 'female', dict(muscle=.48, poids=.36, taille=-.1, eth=C), D_(head_oval=.4, chin_triangle=.5), 'porcelaine', 'noir', ('frange', '100d0e'), dict(levres='b5454e', fard='7a4650'), 'robe_noire'),
 ('carla', 'female', dict(muscle=.55, poids=.58, eth=mix(.2, .25, .55)), D_(mouth_upperlip_volume_incr=.6, mouth_lowerlip_volume_incr=.6, nose_volume_incr=.2), 'mat', 'brun', ('long_boucle', '1a100b'), dict(levres='9a2a30', fard='4a2c28'), 'ete'),
 ('ingrid', 'female', dict(muscle=.65, poids=.42, taille=.45, eth=E_u), D_(head_rectangular=.3, cheek_bones_incr=.5, nose_scale_vert_incr=.3), 'porcelaine', 'bleu', ('queue', 'd2b27a'), {}, 'jogging_f'),
 ('fatou', 'female', dict(muscle=.45, poids=.74, eth=A), D_(head_round=.6, cheek_volume_incr=.5), 'brun', 'brun', ('tresses', '130d0a'), {}, 'infirmiere'),
 ('rosa', 'female', dict(age=.85, muscle=.35, poids=.72, taille=-.3, eth=mix(.1, .2, .7)), D_(head_round=.4, nose_volume_incr=.4), 'olive', 'brun', ('chignon', 'a9a6a2'), {}, 'mamie'),
 ('jade', 'female', dict(muscle=.58, poids=.40, eth=mix(.45, 0, .55)), D_(head_oval=.4, eye_scale_incr=.3), 'dore', 'noisette', ('boucles', '3a2012'), dict(levres='a5524e', taches=.6), 'gang_f'),
 ('lena', 'female', dict(muscle=.50, poids=.38, eth=E_u), D_(head_triangular=.4, nose_scale_horiz_decr=.3, eyebrows_angle_up=.4), 'porcelaine', 'gris', ('carre', '7a1f3a'), dict(levres='2e1420', fard='241c22', tatou=True), 'punk'),
 ('officiere_diaz', 'female', dict(muscle=.68, poids=.50, taille=.1, eth=mix(.1, .3, .6)), D_(head_square=.3, chin_width_incr=.3), 'mat', 'brun', ('chignon', '1c120d'), {}, 'police'),
 ('capitaine_moreau', 'female', dict(age=.2, muscle=.75, poids=.45, taille=.2, eth=E_u), D_(cheek_bones_incr=.6, head_rectangular=.3), 'rose', 'vert', ('queue', '6a3c1e'), dict(taches=.8), 'soldat'),
 ('zoe', 'female', dict(muscle=.50, poids=.40, taille=-.15, eth=mix(.7, 0, .3)), D_(head_oval=.5, mouth_scale_horiz_incr=.2), 'mat', 'brun', ('nattes', '100b09'), dict(levres='8a3a3a'), 'survet_f'),
 ('claire', 'female', dict(age=.50, muscle=.45, poids=.50, eth=E_u), D_(eye_bag_incr=.3, mouth_scale_vert_decr=.2), 'rose', 'bleu', ('carre', 'c8a468'), dict(levres='b06060'), 'bourgeoise'),
 ('priya', 'female', dict(muscle=.48, poids=.48, eth=mix(.2, .35, .45)), D_(head_oval=.5, eye_scale_incr=.3, nose_curve_convex=.3), 'mat', 'noir', ('long', '0f0b0b'), dict(levres='7e2a38', fard='3c2622'), 'serveuse'),
 ('tina', 'female', dict(age=.35, muscle=.40, poids=.32, eth=E_u), D_(cheek_volume_decr=.6, eye_bag_incr=.6, head_oval=.2), 'clair', 'noisette', ('long', 'b99a62'), dict(levres='9a5a56', taches=.4), 'motel')]
def tenue(p, t):
    f = p.sexe == 'female'
    if t == 'costume': haut(p, 'e9e9ea', 'coton', .93, .5, .008, .006, 6.05, .20); col(p, 'e9e9ea', h=.045, ouvre=.22); cravate(p, '7a1f26'); veste(p, '3c4048', bas=-.6); bas(p, '3c4048', 'costume', .985, .010, .006); chaussures(p, '2a1712', 'p_black', 'ville'); montre(p)
    elif t == 'patron': haut(p, '1b1b1e', 'coton', .93, .5, .008, .005, 6.05, .25); col(p, '1b1b1e', ouvre=.45); veste(p, 'd8d2c4', bas=-.6); bas(p, 'd8d2c4', 'costume', .985); chaussures(p, 'e8e4da', 'p_brown', 'ville'); chaine(p, 'or', .0022, .11, False); lunettes(p, mont='laiton')
    elif t == 'videur': haut(p, '141416', 'coton', .30, .2, .008, .004, 5.95); veste(p, '26272b', bas=-.6); bas(p, '26272b', 'costume'); chaussures(p, '141414', 'p_black', 'ville'); lunettes(p)
    elif t == 'basket': haut(p, 'c83a2e', 'coton', .10, -.6, .012, .022, 5.75, .55, .2); motif(p, 'products.jpg', 40, (8, 8), -.001, .001, 1.2, 1.202) if False else None; numero(p, '23', 'p_white'); bas(p, '1c1d22', 'coton', .52, .014, .030); chaussures(p, 'e8e8e8', 'p_red', 'basket'); chaine(p, 'or', .0045, .18)
    elif t == 'rue': haut(p, '2c2f36', 'coton', .95, -.5, .018, .018, 6.0, .12); capuche(p, '2c2f36'); bas(p, '4c5b74', 'denim', .97, .010, .010, .004); chaussures(p, 'd8d8d8'); casquette(p, 'p_black', logo='N')
    elif t == 'biker': haut(p, '1a1a1c', 'coton', .28, .2, .010, .012, 5.95); motif(p, 'affiches.jpg', 7, (4, 4), -.10, .10, p.j('spine02').z-.10, p.j('spine02').z+.08); veste(p, '2a2522', 'cuir', 1.0, .55, .020, .010, manche=.0); bas(p, '343c4a', 'denim', .97, .010, .010); ceinture(p); chaussures(p, '241c18', 'p_black', 'botte'); casquette(p, 'p_red', 'bonnet') if False else lunettes(p); chaine(p, 'acier', .003, .16)
    elif t == 'mecano': haut(p, '3f5a78', 'toile', .30, .6, .014, .014, 5.95, .3); col(p, '3f5a78', 'toile', ouvre=.4); bas(p, '3f5a78', 'toile', .97, .014, .014); ceinture(p); boutons(p, p.j('spine03').z-.05, p.j('spine01').z+.09, 5, 0, 'p_gray'); chaussures(p, '3a2a1e', 'p_black', 'botte'); casquette(p, 'p_blue', inverse=True)
    elif t in ('survet', 'survet_f'): c = '1f5a45' if t == 'survet' else 'b0486a'; haut(p, c, 'laine', .95, .1, .014, .012, 6.05, .06); col(p, c, 'laine', .035, .010, .15); bas(p, c, 'laine', .97, .012, .014); [bande_cote(p, s) for s in (1, -1)]; chaussures(p, 'f0f0f0'); f or chaine(p, 'or', .0035, .14)
    elif t == 'skate': haut(p, 'e2c14a', 'coton', .36, -.5, .016, .026, 5.95); motif(p, 'affiches.jpg', 1, (4, 4), -.10, .10, p.j('spine02').z-.10, p.j('spine02').z+.08); bas(p, '4a4d42', 'toile', .55, .016, .034); chaussures(p, '22242a', 'p_white'); casquette(p, 'p_red', 'bonnet'); sac(p, 'p_blue')
    elif t == 'papy': haut(p, 'cfd6dc', 'coton', .93, .5, .008, .006, 6.05, .2); col(p, 'cfd6dc'); haut(p, '7a4a38', 'laine', .0, .4, .016, .010, 5.45, .8, .5, nom='haut_pull'); bas(p, '6b6152', 'costume', .98, .012, .012, haut_=1.9); chaussures(p, '4a3022', 'p_brown', 'ville'); lunettes(p, 'glass', 'p_brown', 'ronde')
    elif t == 'police': c = '20283a'; haut(p, c, 'toile', .32, .6, .010, .006, 6.0, .22); col(p, c, 'toile'); bas(p, c, 'toile', .975, .010, .008); ceinture(p, '141414', 1.05, 1.60); holster(p); gilet(p, '15181e', texte='POLICE'); chaussures(p, '141414', 'p_black', 'botte'); f or casquette(p, 'c_nuit' if 'c_nuit' in D else 'p_black', 'police')
    elif t == 'soldat': haut(p, 'x', 'camo', .95, .2, .014, .010, 6.0, .15); bas(p, 'x', 'camo', .97, .014, .016); ceinture(p, '4a4a34', 1.05, 1.50, 'p_black'); gilet(p, '55573a'); chaussures(p, '3a2c20', 'p_black', 'botte'); f or casquette(p, 'mil', 'militaire')
    elif t in ('gang_vert', 'gang_violet'): c = '2f7a3e' if t == 'gang_vert' else '6a3c8c'; haut(p, 'e8e8e8', 'coton', .20, -.2, .010, .012, 5.85, .4); veste(p, c, 'laine', -.4, .30, .020, .018, manche=.95); bas(p, '2b2f3a', 'denim', .97, .014, .026, .006); chaussures(p, 'f0f0f0', 'p_green' if t == 'gang_vert' else 'p_white'); chaine(p, 'or', .0045, .20); casquette(p, 'p_green' if t == 'gang_vert' else 'p_black', 'bonnet' if t != 'gang_vert' else 'baseball', None, True) if t == 'gang_violet' else None
    elif t == 'chantier': haut(p, '6a6f76', 'coton', .95, .2, .012, .010, 6.0); gilet(p, 'e8761f', poches=False, bandes=True, ep=.022); bas(p, '55452f', 'toile', .97, .012, .014); ceinture(p); chaussures(p, '8a5a2a', 'p_black', 'botte'); casquette(p, 'p_yellow', 'chantier')
    elif t == 'affaires': haut(p, 'f0ece6', 'coton', .93, .8, .006, .003, 5.75, .5, .4); veste(p, '2e3a52', bas=-.2, ouvert=.34, ep=.014, ample=.004); p_jupe(p, '2e3a52', 'costume', -3.0, .0); chaussures(p, '1c1c20', 'p_black', 'ville'); montre(p)
    elif t == 'street_f': haut(p, 'f2c230', 'coton', .16, 2.0, .007, .003, 5.75, .5, .2); veste(p, '7d8ea6', 'denim', .8, .55, .022, .016, manche=.94); bas(p, '26282e', 'coton', .975, .005, 0, haut_=2.1, plis=.001); chaussures(p, 'f0f0f0'); chaine(p, 'or', .003, .10, False); lunettes(p, 'glass_car', 'laiton', 'ronde')
    elif t == 'robe_noire': robe(p, '1c1c22', 'coton', -2.6, .0, .45, .010); chaussures(p, '1a1a1c', 'p_black', 'ville'); chaine(p, 'or', .0016, .07, True)
    elif t == 'ete': haut(p, 'd8503a', 'coton', .05, 2.2, .006, .002, 5.5, .6, .45); bas(p, '7f93b0', 'denim', .20, .008, .004, haut_=1.95); ceinture(p, '5a3a22', 1.55, 1.9); chaussures(p, 'e8e8e8'); lunettes(p, 'glass_car', 'p_white')
    elif t == 'jogging_f': haut(p, '3fb0b8', 'coton', .0, 1.7, .005, .0, 5.45, .5, .35, plis=.001); bas(p, '25262c', 'coton', .93, .004, 0, haut_=2.0, plis=.001); chaussures(p, 'f05a78', 'p_white'); montre(p, 'p_black')
    elif t == 'infirmiere': haut(p, '5fa6a8', 'toile', .32, -.2, .014, .012, 5.8, .4, .6); bas(p, '5fa6a8', 'toile', .97, .014, .014); chaussures(p, 'f2f2f2'); montre(p, 'p_white')
    elif t == 'mamie': robe(p, '7a5a86', 'laine', -4.2, .93, .2, .03); haut(p, 'c9b48a', 'laine', .90, .3, .020, .010, 5.7, .5, .3, .36, 'veste_gilet'); chaussures(p, '4a3428', 'p_brown', 'ville'); lunettes(p, 'glass', 'laiton', 'ronde')
    elif t == 'gang_f': haut(p, '1c1c1e', 'coton', .0, 2.4, .005, .001, 5.45, .5, .3, plis=.001); veste(p, '2f7a3e', 'laine', .2, .60, .022, .020, manche=.95, col_=False); bas(p, '5a5f4a', 'camo', .97, .014, .022, haut_=1.6); chaussures(p, '1c1c1e', 'p_white'); chaine(p, 'or', .003, .12); casquette(p, 'p_green', inverse=False)
    elif t == 'punk': haut(p, 'b8b8b8', 'coton', .20, 1.2, .008, .008, 5.8, .4); motif(p, 'affiches.jpg', 14, (4, 4), -.09, .09, p.j('spine02').z-.08, p.j('spine02').z+.08); veste(p, '201d1d', 'cuir', 1.1, .45, .018, .006, manche=.95); p_jupe(p, '7a1f26', 'costume', -1.6, .03); bas(p, '1a1a1e', 'coton', .98, .003, 0, plis=.0005, nom='bas_collant'); chaussures(p, '1a1a1a', 'p_black', 'botte')
    elif t == 'bourgeoise': robe(p, 'e6ddcc', 'costume', -3.4, .0, .3, .008); veste(p, 'b89a78', 'laine', -1.0 if False else .2, .42, .018, .008, manche=.93); chaussures(p, 'b89a78', 'p_brown', 'ville'); lunettes(p, 'glass_car', 'p_brown'); chaine(p, 'p_white', .0045, .07, False)
    elif t == 'serveuse': haut(p, 'f0ece6', 'coton', .30, .8, .007, .004, 5.95, .3); col(p, 'c23a3a', h=.04, ouvre=.35); p_jupe(p, 'c23a3a', 'coton', -2.2, .035); tablier(p); chaussures(p, 'f0f0f0')
    elif t == 'motel': haut(p, 'c9a9b8', 'coton', .30, 1.0, .010, .010, 5.7, .5, .3); haut(p, '7a7f88', 'laine', .95, .2, .020, .016, 5.9, .3, 0, .42, 'veste_gilet'); bas(p, '6f86a6', 'denim', .97, .006, .004); chaussures(p, 'c0b0a0')
def p_jupe(p, tint, base, long_, evase): p.habit('jupe', lambda d: d['y'] > long_, tint, base, .012, lambda d: (evase*np.clip((1.6-d['y'])/4, 0, 1), 0), 3, .005, jupe=True); p.couvre.append(('j', max(0, (.4-long_)/8*.8)))
def tablier(p):
    z1, z0 = p.j('spine03').z, p.j('upperleg01.L').z-.22; xs = np.linspace(-.11, .11, 9); G = [[(x, devant2(p, x, z)-.006, z) for x in xs] for z in np.linspace(z0, p.j('spine04').z+.02, 12)]; b = MB(p.nom+'_tablier', p.c); b.grid(G, 'fab_w', True); p.ajoute(b.build(), 'root')
def devant2(p, x, z):
    q = [BVH(o).ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))[0] for o in p.O]; q = [v.y for v in q if v is not None]; return min(q) if q else -.12
def numero(p, t, mt):
    for arr in (False, True): z = p.j('spine02').z-.01; y = devant(p, 0, z, arr); b = MB(p.nom+'_numero', p.c); b.push(0, y+(.006 if arr else -.006), z, 180 if arr else 0); b.text(t, 0, 0, 0, .15, mt, .003); b.pop(); p.ajoute(b.build(), 'spine02')
def bande_cote(p, s):
    pass
def armature(p):
    a = bpy.data.armatures.new(p.nom+'_squelette'); o = bpy.data.objects.new(p.nom+'_squelette', a); p.c.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n in GARDE:
        e = a.edit_bones.new(n); e.head = p.j(n); e.tail = p.j(n, 't')
        if (e.tail-e.head).length < .004: e.tail = e.head+Vector((0, 0, .02))
        q = SK['os'][n]['p']; e.parent = a.edit_bones[garde(q)] if q else None
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def poser(p, arm, var=0): import anim; anim.pose_photo(p, arm)
def poser_vieux(p, arm, var=0):
    """bras le long du corps, doigts relâchés"""
    pb = arm.pose.bones; RT_ = {n: arm.data.bones[n].matrix_local.to_3x3() for n in GARDE}; d0 = lambda a_, b_: (p.j(b_)-p.j(a_)).normalized(); rg = random.Random(p.nom)
    def tourne(n, R): m_ = RT_[n]; pb[n].matrix_basis = (m_.inverted() @ R @ m_).to_4x4()
    for c, s in (('L', 1), ('R', -1)):
        ec = rg.uniform(.16, .24); av = rg.uniform(-.06, .10); u = d0('upperarm01.'+c, 'lowerarm01.'+c); f = d0('lowerarm01.'+c, 'wrist.'+c); R1 = u.rotation_difference(Vector((s*ec, av, -1)).normalized()).to_matrix(); ft = Vector((s*(.04+rg.uniform(0, .06)), -.26-rg.uniform(0, .20), -1)).normalized(); f1 = R1 @ f; R2 = f1.rotation_difference(ft).to_matrix(); tw = Matrix.Rotation(s*rg.uniform(-.1, .15), 3, ft); tourne('upperarm01.'+c, R1); tourne('lowerarm01.'+c, R1.inverted() @ tw @ R2 @ R1)
        n1 = (p.j('finger2-1.'+c)-p.j('wrist.'+c)).cross(p.j('finger5-1.'+c)-p.j('wrist.'+c)).normalized()
        for i in range(2, 6):
            for k in (1, 2, 3): d = (p.j(f'finger{i}-{k}.{c}', 't')-p.j(f'finger{i}-{k}.{c}')).normalized(); ax = d.cross(n1).normalized(); tourne(f'finger{i}-{k}.{c}', Matrix.Rotation(-s*(.22+.05*i)*(1 if k > 1 else .7), 3, ax))
    for c, s in (('L', 1), ('R', -1)): k = math.radians(rg.uniform(6, 8.5))*s; tourne('upperleg01.'+c, Matrix.Rotation(k, 3, 'Y')); tourne('foot.'+c, Matrix.Rotation(-k, 3, 'Y'))
    return
    tourne('neck02', Matrix.Rotation(rg.uniform(-.14, .14), 3, 'Z')); tourne('head', Matrix.Rotation(rg.uniform(-.10, .10), 3, 'Z') @ Matrix.Rotation(rg.uniform(-.04, .06), 3, 'X'))
def cree(nom, sexe, mo, det, ton, iris, coif, poil, ten, c, pose=True):
    V = morph(sexe, det=det, **mo); hh = np.ptp(V[np.unique(F0[FB])][:, 1])/10; V = V*((1.77 if sexe == 'male' else 1.65)+.16*mo.get('taille', 0))/hh; p = Perso(nom, V, c); p.sexe = sexe; p.sol = p.P[FB_v()][:, 2].min(); st, tc = coif; tex = peau(nom, ton, sexe, mo.get('age', 0), tc if st != 'ras' or sexe == 'female' else tc, crane={'ras': .95, 'nattes': .8, 'court': .5, 'degrade': .75}.get(st, .55), **poil); tenue(p, ten)
    # corps : on retire la peau cachée sous les vêtements
    q = V0[F0[FB]].mean(1); idx, F, uv = sous(V, FB); rg = reg(np.arange(len(V0))); g = {k: (v[F0[FB]].mean(1) if v.dtype != bool else v[F0[FB]].mean(1) >= .5) for k, v in rg.items() if k not in ('q', 'ra', 'rj')}; cache = np.zeros(len(FB), bool)
    for w in p.couvre:
        if w == 'pieds': cache |= g['jambe'] & (g['tj'] > .985)
        elif w[0] == 'j': cache |= (g['jambe'] & (g['tj'] < w[1]-.03)) | (~g['jambe'] & ~g['bras'] & (g['y'] < 1.0))
        else: cache |= (~g['jambe'] & ~g['bras'] & (g['y'] > w[0]) & (g['y'] < min(w[1], 4.9)-.5*np.clip(g['z'], 0, 1))) | (g['bras'] & (g['ta'] < w[2]) & (w[2] > .1))
    fi = FB[~cache]; idx, F, uv = sous(V, fi); o = objet(nom+'_peau', p.P[idx], F, [hmat('peau_'+nom, 'humains/'+tex, None, .5, 'humains/peau_n.jpg', 'humains/peau_r.jpg', sss=.12, nst=.35)], None, uv, True, c); poids(o, idx); p.O.append(o)
    [p.ajoute(o) for o in yeux(V, nom+'_oeil', iris, c)]; couvert = any('couvrechef' in o.name for o in p.O); [p.ajoute(o) for o in coiffure(V, nom+'_cheveux', st if not couvert or st in ('long', 'queue', 'chignon', 'tresses', 'carre', 'boucles', 'ras') else 'ras', tc, c, len(nom))]
    a = armature(p); [(setattr(o, 'parent', a), o.modifiers.new('squelette', 'ARMATURE').__setattr__('object', a)) for o in p.O if o.type == 'MESH' or True]; pose and poser(p, a); p.arm = a; a.location.z = -p.sol; a['taille'] = round(float(p.P[FB_v()][:, 2].max()-p.sol), 2); return p
MB.__init__.__defaults__
D.update(nuit=dict(D['fab_k'], tint='1c2536'), c_nuit=dict(D['p_blue'], tint='1a2233'), mil=dict(D['mat_armee'] if 'mat_armee' in D else D['p_green'], tint='4c5334', rough=.85, bump=0.))
EXPO = os.path.abspath(os.path.join(HERE, '..', 'export'))
def glb(obs, f, **k):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_image_format='AUTO', export_jpeg_quality=85, export_rest_position_armature=True, export_def_bones=False, **dict(dict(export_animations=False), **k))
def createur(sexe, c):
    """tête aux 15 visages parents en shape keys (héritage façon éditeur de personnage) sur un corps habillé"""
    L = [g for g in G if g[1] == sexe]; mo = dict(muscle=.55, poids=.45, eth=(.33, .33, .34)); ref = morph(sexe, **mo); H = (1.77 if sexe == 'male' else 1.65); ref = ref*H/(np.ptp(ref[np.unique(F0[FB])][:, 1])/10); nom = 'createur_'+('homme' if sexe == 'male' else 'femme')
    p = cree(nom, sexe, mo, {}, 'mat', 'brun', ('ras' if sexe == 'male' else 'carre', '2c1b11'), {}, 'rue' if sexe != 'male' and 0 else 'survet' if sexe == 'male' else 'jogging_f', c, False); o = next(q for q in p.O if q.name.startswith(nom+'_peau')); me = o.data; P = np.array([v.co for v in me.vertices]); full = bl(ref); from scipy.spatial import cKDTree; ix = cKDTree(full[:13380]).query(P)[1]; o.shape_key_add(name='Base'); y = V0[ix][:, 1]; w = ss(5.9, 6.7, y)[:, None]; ce = lambda V: V-V[FB_v()][V0[FB_v()][:, 1] > 6.9].mean(0)
    for g in L: V = morph(sexe, det=g[3], **g[2]); hh = lambda Q: np.ptp(Q[FB_v()][V0[FB_v()][:, 1] > 6.6][:, 1]); V = ce(V)*hh(ref)/hh(V)*1.0; d = bl(V-ce(ref))[ix]*w; k = o.shape_key_add(name=g[0]); k.data.foreach_set('co', (P+d).ravel())
    o['parents'] = [g[0] for g in L]; return p
if __name__ == '__main__':
    import json, anim; fl = next((a for a in sys.argv[1:] if not a.startswith('--')), ''); os.makedirs(EXPO+'/personnages', exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); commun(); L = [g for g in G if not fl or g[0] in fl.split(',')]; info = {}; rigs = {}
    for i, g in enumerate(L):
        c = coll(g[0]); p = cree(*g, c); info[g[0]] = dict(sexe=p.sexe, taille=p.arm['taille'], teint=g[4], coupe=g[6][0], tenue=g[8], triangles=sum(len(q.vertices)-2 for o in p.O for q in o.data.polygons)); print(g[0], info[g[0]], flush=True)
        if g[0] in ('enzo', 'nina'): rigs['homme' if g[1] == 'male' else 'femme'] = anim.Rig(p, p.arm)
        '--glb' in sys.argv and glb([p.arm]+p.O, f'{EXPO}/personnages/{g[0]}.glb'); p.arm.location.x = (i % 10)*.95; p.arm.location.y = (i//10)*1.6
    if not fl: anim.exporte_clips(rigs, EXPO+'/personnages/animations.json'); json.dump(info, open(EXPO+'/personnages/personnages.json', 'w'), indent=1, ensure_ascii=False)
    bpy.context.preferences.filepaths.save_version = 0; f = '/tmp/mh/perso.blend' if fl else os.path.join(HERE, '..', 'modeles', 'personnages.blend'); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f), compress=True); fl or (bpy.ops.file.make_paths_relative(), bpy.ops.wm.save_mainfile(compress=True))
    if not fl and '--glb' in sys.argv:
        for sx, n in (('male', 'homme'), ('female', 'femme')): c = coll('createur_'+n); p = createur(sx, c); glb([p.arm]+p.O, f'{EXPO}/personnages/createur_{n}.glb', export_morph=True, export_morph_normal=False)
