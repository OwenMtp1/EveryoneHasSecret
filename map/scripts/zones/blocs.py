"""Rues autour du centre : 17 modèles d'immeubles complets (17 styles et usages), tous les étages meublés et accessibles par escalier ou ascenseur."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import plan as PL
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pieces.py')).read(), 'pieces.py', 'exec'))
r = random.Random(12); MOD = {}
L1 = (['salon', 'chambre', 'cuisine'], ['bain', 'ESC', 'enfant', 'chambre']); L2 = (['cuisine', 'salon', 'chambre'], ['chambre', 'ESC', 'bain', 'bureau'])  # 4 travées
P1 = (['chambre', 'cuisine', 'salon'], ['bain', 'ESC', 'enfant', 'bureau'])
S1 = (['salon', 'chambre'], ['cuisine', 'ESC', 'bain']); S2 = (['cuisine', 'salon'], ['chambre', 'ESC', 'enfant'])  # 3 travées
X1 = (['salon', 'cuisine', 'chambre', 'salon'], ['chambre', 'bain', 'ESC', 'cuisine', 'bain', 'enfant']); X2 = (['chambre', 'salon', 'cuisine', 'chambre', 'bureau'], ['bain', 'enfant', 'ESC', 'chambre', 'bain', 'cuisine'])  # 6 travées
R3 = (['hall', 'cuisine'], ['buanderie', 'ESC', 'archives'])
def rdc4(a): return ([a, 'hall'], ['archives', 'ESC', 'buanderie', 'cuisine'])
def rdc6(a, c): return ([a, 'hall', c], ['archives', 'cuisine', 'ESC', 'buanderie', 'archives', 'sanitaires'])
HO = (['hotel', 'hotel', 'hotel', 'suite', 'hotel'], ['hotel', 'hotel', 'ESC', 'hotel', 'hotel', 'hotel']); B1 = (['openspace', 'reunion', 'openspace'], ['sanitaires', 'serveurs', 'ESC', 'archives', 'cafeteria']); B2 = (['direction', 'openspace', 'reunion'], ['bureau', 'sanitaires', 'ESC', 'bureau', 'openspace'])
C_ = lambda *a: list(a)
CAT = dict(  # nom : (style, travées, étages, enseignes, options)
  imm_brownstone=('brun', 3, [R3, S1, S2, S1], (), {}), imm_maison_blanche=('blanc', 3, [R3, S2, S1, S2, S1], (), dict(fesc=True)), imm_ocre=('ocre', 3, [R3, S1, S2, S1], (), {}),
  imm_brique_deli=('brique', 4, [rdc4('b_epicerie'), L1, L2, P1, L1], ('DELI 24H',), dict(fesc=True)), imm_brun_cafe=('brun', 4, [rdc4('b_cafe'), L2, P1, L1], ('CAFÉ MODERNE',), {}), imm_tan_livres=('tan', 4, [rdc4('b_librairie'), P1, L1, L2, P1, L2], ('LIBRAIRIE',), dict(fesc=True)),
  imm_enduit_coiffeur=('enduit', 4, [rdc4('b_coiffeur'), L1, P1, L2, L1], ('COIFFEUR',), {}), imm_pierre_mode=('pierre', 6, [rdc6('b_vetements', 'b_pharmacie'), X1, X2, X1, X2, X1, X2], ('LA GARDE-ROBE', 'PHARMACIE'), {}), imm_brique_duo=('brique', 6, [rdc6('b_jouets', 'b_cafe'), X2, X1, X2, X1, X2], ('JOUETS', 'LE COMPTOIR'), dict(fesc=True)),
  imm_blanc_duo=('blanc', 6, [rdc6('b_telephone', 'b_epicerie'), X1, X2, X1, X2], ('TÉLÉPHONIE', 'SUPÉRETTE'), {}),
  imm_manoir=('pierre', 6, [(C_('salon', 'hall', 'bibliotheque'), C_('cuisine_pro', 'ESC', 'bar', 'bureau', 'buanderie')), (C_('suite', 'suite', 'salon'), C_('bain', 'ESC', 'enfant', 'enfant', 'bain', 'chambre')), (C_('chambre', 'chambre', 'gym', 'direction'), C_('bain', 'ESC', 'archives', 'cafeteria', 'chambre'))], (), dict(enseigne='MANOIR DES PINS')),
  imm_domaine=('enduit', 6, [(C_('restaurant', 'hall', 'salon'), C_('cuisine_pro', 'ESC', 'archives', 'gym', 'bain')), (C_('suite', 'chambre', 'chambre', 'suite'), C_('bain', 'ESC', 'bureau', 'enfant', 'bain', 'cuisine')), (C_('bibliotheque', 'bar', 'suite'), C_('bain', 'ESC', 'chambre', 'chambre', 'bain', 'bureau'))], (), dict(enseigne='DOMAINE DU LAC')),
  imm_tour_bureaux=('moderne', 6, [(C_('b_cafe', 'accueil', 'b_librairie'), C_('sanitaires', 'archives', 'ESC', 'serveurs', 'cafeteria'))]+[B1, B2]*6, ('CAFÉ', 'PRESSE'), dict(hall='accueil', enseigne='MERIDIAN')), imm_tour_verre=('moderne', 6, [(C_('b_vetements', 'accueil', 'restaurant'), C_('sanitaires', 'archives', 'ESC', 'cuisine_pro', 'gym'))]+[B2, B1]*8, ('CONCEPT STORE',), dict(hall='accueil', enseigne='ALTAIR')),
  imm_grand_hotel=('pierre', 6, [(C_('restaurant', 'accueil', 'bar'), C_('cuisine_pro', 'archives', 'ESC', 'buanderie', 'gym'))]+[HO]*7, (), dict(hall='accueil', enseigne='GRAND HÔTEL')),
  imm_hopital=('clinique', 8, [(C_('attente', 'accueil', 'infirmerie', 'consultation', 'consultation'), C_('imagerie', 'labo', 'ESC', 'sanitaires', 'archives', 'consultation', 'consultation')), (C_('bloc', 'bloc', 'attente', 'infirmerie'), C_('imagerie', 'labo', 'ESC', 'sanitaires', 'labo', 'archives', 'vestiaire'))]+[(C_('hopital', 'hopital', 'hopital', 'infirmerie', 'hopital', 'hopital', 'hopital'), C_('hopital', 'hopital', 'hopital', 'ESC', 'sanitaires', 'hopital', 'hopital', 'hopital'))]*3, (), dict(hall='accueil', enseigne='HÔPITAL CENTRAL')),
  imm_ecole=('ecole', 8, [(C_('classe', 'accueil', 'classe', 'bibliotheque'), C_('cafeteria', 'cuisine_pro', 'ESC', 'sanitaires', 'vestiaire', 'gym'))]+[(C_('classe', 'classe', 'labo_sciences', 'classe'), C_('classe', 'bureau', 'ESC', 'sanitaires', 'archives', 'classe')), (C_('labo_sciences', 'classe', 'classe', 'reunion'), C_('labo_sciences', 'bureau', 'ESC', 'sanitaires', 'archives', 'reunion'))], (), dict(hall='accueil', enseigne='LYCÉE DU LAC')),
  imm_mairie=('pierre', 8, [(C_('etat_civil', 'accueil', 'etat_civil', 'attente'), C_('bibliotheque', 'archives', 'ESC', 'sanitaires', 'cafeteria', 'archives')), (C_('conseil', 'reunion', 'direction', 'bureau'), C_('bureau', 'bureau', 'bureau', 'ESC', 'sanitaires', 'openspace', 'archives')), (C_('openspace', 'reunion', 'openspace', 'direction'), C_('bureau', 'serveurs', 'archives', 'ESC', 'sanitaires', 'openspace', 'bureau'))], (), dict(hall='accueil', enseigne='HÔTEL DE VILLE')),
  imm_police=('tan', 8, [(C_('attente', 'accueil', 'police_bureaux', 'interrogatoire', 'interrogatoire'), C_('cellule', 'cellule', 'cellule', 'cellule', 'ESC', 'sanitaires', 'vestiaire', 'archives')), (C_('police_bureaux', 'briefing', 'police_bureaux', 'direction'), C_('cafeteria', 'sanitaires', 'archives', 'ESC', 'serveurs', 'gym')), (C_('police_bureaux', 'police_bureaux', 'reunion', 'direction'), C_('bureau', 'bureau', 'sanitaires', 'archives', 'ESC', 'labo', 'openspace'))], (), dict(hall='accueil', enseigne='HÔTEL DE POLICE')))
SEUL = sys.argv[1].split(',') if len(sys.argv) > 1 else None
for nom, (sty, n, et, ns, op) in CAT.items():
    if SEUL and nom not in SEUL: continue
    MOD[nom] = immeuble(nom, sty, n, et, ns, **op)
print(len(MODS), 'pièces modèles', sum(I['npieces'] for I in MOD.values()), 'pièces dans les modèles')
TOT = [0, 0]
TROUS = [(245, 0), (0, 115), (0, -246)]
def ligne(x0, y0, x1, y1, haut, uniques=(), pas=.6):
    """aligne des immeubles complets, façade N tournée vers la rue ; uniques : bâtiments publics placés en premier au milieu"""
    D_ = math.hypot(x1-x0, y1-y0); a = math.degrees(math.atan2(y1-y0, x1-x0)); u = 0; prec = None; U_ = list(uniques); cand = [k for k in MOD if MOD[k]['n'] <= haut and k not in PUB]
    while True:
        if U_ and u > D_*.12: k = U_.pop(0)
        else:
            ok = [q for q in cand if q != prec and u+MOD[q]['L'] <= D_]
            if not ok: break
            k = r.choice(ok)
        I = MOD[k]; L, W = I['L'], I['W']
        if u+L > D_: break
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); t_ = [q for q in ((gx-x0)*ca+(gy-y0)*sa for gx, gy in TROUS if abs(-(gx-x0)*sa+(gy-y0)*ca) < 14) if u-9.6 < q < u+L+9.6]
        if t_: u = t_[0]+9.8; (k in uniques and U_.insert(0, k)); continue
        cx, cy = x0+(u+L/2)*math.cos(math.radians(a)), y0+(u+L/2)*math.sin(math.radians(a)); u += L+pas; prec = k; nm, ty = PUB.get(k, (None, None)); pose_immeuble(I, cx, cy, a, nm, U, ty); TOT[0] += 1; TOT[1] += I['npieces']
        b.push(cx, cy, 0, a); b.box(-L/2-.3, L/2+.3, -W-1, .1, -.12, Z-.03, 'sidewalk'); b.pop()
PUB = {k: v for k, v in dict(imm_manoir=('Manoir des Pins', 'logement'), imm_domaine=('Domaine du Lac', 'logement'), imm_grand_hotel=('Grand Hôtel', 'logement'), imm_hopital=('Hôpital central', 'lieu'), imm_ecole=('Lycée du Lac', 'lieu'), imm_mairie=('Hôtel de ville', 'lieu'), imm_police=('Hôtel de police', 'police'), imm_tour_bureaux=('Tour Meridian', 'lieu'), imm_tour_verre=('Tour Altair', 'lieu')).items()}
b = MB('parcelles', C['01_rues']); A_, S_ = 10.8, 9.0
if not SEUL:
    ligne(-280, -A_, -88, -A_, 7, ('imm_police', 'imm_tour_bureaux')); ligne(-88, A_, -186, A_, 7, ('imm_grand_hotel',)); ligne(88, -A_, 226, -A_, 7, ('imm_tour_verre', 'imm_mairie')); ligne(470, A_, 88, A_, 7, ('imm_hopital', 'imm_ecole'))
    ligne(-S_, 208, -S_, 74, 7); ligne(S_, 74, S_, 208, 7); ligne(-S_, -74, -S_, -180, 7); ligne(S_, -230, S_, -74, 7); ligne(S_, -440, S_, -262, 5); ligne(-S_, -350, -S_, -440, 5)
else: [pose_immeuble(MOD[k], i*45, 0, 0, k, U) for i, k in enumerate(MOD)]
if not SEUL: # centre-ville : immeubles complets à la place des façades fermées
    for k, x, y, a in (('imm_maison_blanche', 42.5, 11, 180), ('imm_brique_deli', 46, 60, 0), ('imm_enduit_coiffeur', 64.5, 60, 0), ('imm_brique_duo', -61.5, 60, 0), ('imm_tan_livres', -39.6, 60, 0), ('imm_ocre', -33, -11, 0), ('imm_blanc_duo', -61.5, -60, 180), ('imm_brun_cafe', -39.6, -60, 180), ('imm_brun_cafe', 62, -11, 0), ('imm_pierre_mode', 24.5, -60, 180), ('imm_brownstone', 50, -60, 180), ('imm_ocre', 64, -60, 180), ('imm_manoir', 40, 236, 180), ('imm_domaine', 84, 236, 180)): pose_immeuble(MOD[k], x, y, a, *((PUB[k][0], U, PUB[k][1]) if k in PUB else (k, U))); TOT[0] += 1; TOT[1] += MOD[k]['npieces']
[(b.box(x-1.6, x+1.6, 225.5, 236, -.1, .12, 'pave'), [b.box(x+q*2.2-.25, x+q*2.2+.25, 226, 235, 0, .7, 'leaf') for q in (1, -1)]) for x in ((40, 84) if not SEUL else ())]
print(TOT, 'immeubles / pièces visitables')
for x in (-150, -120, 130, 190, 320, 400): garer(r.choice(['berline_sport', 'suv_luxe', 'compacte_sport', 'executive', 'coupe_arriere', 'electrique', 'van_amenage']), x, 5.9*(1 if x % 20 else -1), 180 if x % 20 else 0, .02)
b.build()
for l in (([-90, 8.8], [-186, 8.8]), ([90, -8.8], [225, -8.8]), ([90, 8.8], [225, 8.8]), ([-7.2, 80], [-7.2, 205]), ([7.2, -80], [7.2, -225])): pied(*l, *[[p[0]+.4, p[1]+.4] for p in l[::-1]])
SEUL or fini('q5', [dict(nom='Midtown', p=[150, 30]), dict(nom='Bas de la ville', p=[0, -300])])
SEUL and fini('essai')
