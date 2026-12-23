"""Mobilier et objets scannés à la place des formes simples (exécuté dans l'espace de noms des bâtiments, après pieces.py)."""
import props as _p, props2 as _p2
def fit(b, s, w, d, h, a=0, x=0, y=0, z=0, dos=False):
    """pose l'objet scanné s mis à la taille w x d x h ; dos=True : l'arrière touche y=0"""
    D3 = DIMS[s]; q = ((w/D3[1], d/D3[0]) if a % 180 else (w/D3[0], d/D3[1])); k = (q[1], q[0], h/D3[2]) if a % 180 else (q[0], q[1], h/D3[2]); O3(b, s, x, y-(d/2 if dos else 0), a, z, k)
def pick(L): return L[G_.randrange(len(L))]
def table(b, w, d, h, t='wood', leg='wood', r=.03):
    if h < .56: fit(b, *{'wood': (pick(('CoffeeTable_01', 'WoodenTable_01', 'small_wooden_table_01')), w, d, h), 'wood_l': ('CoffeeTable_01', w, d, h)}.get(t, ('industrial_coffee_table' if w < 1 else 'modern_coffee_table_01', w, d, h)), a=90 if t not in ('wood', 'wood_l') and w >= 1 else 0)
    elif t in ('metal', 'inox', 'marbre_n', 'blanc_v'): _p.table(b, w, d, h, t, leg, r)
    elif w > 1.4: fit(b, 'dining_table' if t == 'wood' else 'painted_wooden_table', w, d, h)
    else: fit(b, 'wooden_table_02' if t == 'wood_l' else 'WoodenTable_03', w, d, h)
def table_ronde(b, h=.75, r=.38, t='wood'): fit(b, 'round_wooden_table_02' if r < .7 else 'round_wooden_table_01', 2*r, 2*r, h, G_.uniform(0, 90)*0)
CHAISE = ['dining_chair_02']
def chair(b, c='wood'):
    s = 'SchoolChair_01' if c not in ('wood', 'wood_l') else 'painted_wooden_chair_01' if c == 'wood_l' else CHAISE[0]; O3(b, s, G_.uniform(-.02, .02), G_.uniform(-.03, .03), G_.uniform(-9, 9))
def siege_(b, c='bleu_v'): fit(b, 'SchoolChair_01' if c in ('bleu_v', 'p_black') else 'plastic_monobloc_chair_01', .5, .52, .84, 0)
def pupitre(b): [(O3(b, 'SchoolDesk_01', x, 0, 180, 0, (.82, .85, .85)), O3(b, 'SchoolChair_01', x, .5, G_.uniform(-12, 12), 0, .82), G_.random() < .5 and O3(b, pick(('binder_notebook_0', 'office_notepads_4', 'binder_notebook_1')), x, .02, G_.uniform(-25, 25), .765)) for x in (-.31, .31)]
def armoire(b, w=1.2, c='wood'): fit(b, *(('modern_wooden_cabinet', w, .55, .85) if False else ('painted_wooden_cabinet_02', w, .6, 2.15) if c != 'wood' else (pick(('vintage_cabinet_01', 'GothicCabinet_01')) if w >= 1.6 else 'drawer_cabinet', w, .56, 2.05)), dos=True)
def cabinet(b, w=.9, h=1.3, d=.45, n=4, c='p_gray'):
    if c in ('wood', 'wood_l') and h < .75: fit(b, pick(('ClassicNightstand_01', 'painted_wooden_nightstand')), w, d, h+.12); fit(b, pick(('alarm_clock_01', 'standing_picture_frame_01')), *DIMS['alarm_clock_01'][:3], z=h+.12, x=-.08) ; O3(b, pick(('book_encyclopedia_set_01',)), .1, .02, 90, h+.12, (.35, .8, .8)) if G_.random() < .3 else None
    elif c in ('wood', 'wood_l'): fit(b, 'drawer_cabinet', w, d, h)
    else: _p.cabinet(b, w, h, d, n, c); G_.random() < .5 and O3(b, pick(('cardboard_box_01', 'binder_notebook_0', 'potted_plant_04')), .05, 0, G_.uniform(-15, 15), h, .55)
m('dos_livres', 'dos_livres.png', 'ffffff', 0, rough=.75) if 'dos_livres' not in D else None
def livres_(b, w):
    b.box(-w/2, w/2, -.02, 0, 0, 2.15, 'wood'); [b.box(q-.015, q+.015, -.3, 0, 0, 2.15, 'wood') for q in (-w/2+.015, w/2-.015)]; b.box(-w/2-.03, w/2+.03, -.33, 0, 2.13, 2.19, 'wood', .008)
    for i in range(7):
        z = .06+i*.34; b.box(-w/2, w/2, -.3, 0, z-.03, z, 'wood')
        if i == 6: continue
        u, v, y = G_.random()*(1-w/2.1), G_.randrange(4)/4, -.245-G_.uniform(0, .015); du = w/2.1; b.face([(-w/2+.03, y, z), (w/2-.03, y, z), (w/2-.03, y, z+.27), (-w/2+.03, y, z+.27)], 'dos_livres', [(u, v), (u+du, v), (u+du, v+.25), (u, v+.25)]); b.box(-w/2+.03, w/2-.03, y+.004, -.03, z+.245, z+.25, 'papier', 0, 'Z')
        if G_.random() < .4: O3(b, pick(('brass_vase_02', 'ceramic_vase_02', 'mantel_clock_01', 'standing_picture_frame_01', 'lion_head', 'horse_statue_01', 'Camera_01', 'antique_ceramic_vase_01')), G_.uniform(-w/2+.2, w/2-.2), -.29, G_.uniform(-20, 20), z+.0, .55) if False else None
    O3(b, pick(('ceramic_vase_04', 'horse_statue_01', 'brass_vase_04', 'wicker_basket_01', 'vintage_suitcase_0')), G_.uniform(-w/3, w/3), -.15, G_.uniform(-20, 20), 2.19, .6)
def cage_livres(b, x, y, a, w=1.6): P(b, x, y, a, livres_, w)
def bed(b, w=1.6):
    """lit : cadre bois, matelas, couette froissée qui retombe, vrais coussins"""
    r = random.Random(int(w*100)+G_.randrange(4)); c1 = pick(('fab_b', 'fab_g', 'fab_w')) if w > 1.2 else 'fab_b'; b.box(-w/2-.04, w/2+.04, -1.03, 1.05, .12, .30, 'wood', .015); [b.box(x-.04, x+.04, y-.04, y+.04, 0, .14, 'wood', .008) for x in (-w/2, w/2) for y in (-.95, .97)]
    b.box(-w/2-.06, w/2+.06, 1.02, 1.09, .1, 1.12, 'wood', .025); n = max(2, round(w/.42)); [b.box(-w/2+i*w/n+.03, -w/2+(i+1)*w/n-.03, .995, 1.02, .55, 1.04, 'cuir_brown' if c1 == 'fab_g' else 'wood', .012) for i in range(n)]
    b.soft(-w/2+.03, w/2-.03, -.97, 1, .22, .49, 'fab_w', .15, 12); nx, ny = 26, 22; f = [(r.uniform(3, 9), r.uniform(3, 9), r.uniform(0, 6), r.uniform(.004, .011)) for _ in range(6)]; G = []
    for j in range(ny+1):
        L = []
        for i in range(nx+1):
            u, v = i/nx*2-1, j/ny; e = max(0, abs(u)-.86)/.14; x = (w/2+.05)*min(1, abs(u)/.88)*(1 if u > 0 else -1)+(.03*e*(1 if u > 0 else -1)); y = -1.06+v*1.62; bo = max(0, .07-v)/.07; h = .585-(.30*e**1.3)-(.27*bo**1.3); z = h+sum(a*math.sin(p*x*2.1+q*y*1.7+o) for p, q, o, a in f)*(1-.5*max(e, bo))+.02*math.sin(v*9+u*2)*(v > .8); L.append((x+(.012*math.sin(y*14+1) if e else 0), y, z))
        G.append(L)
    b.grid(G, c1, True); b.grid([[(p[0]*1.004, .50+t*.16, p[2]+.028-.02*abs(t-.5)) for p in G[-3]] for t in (0, .25, .5, .75, 1)], 'fab_w', True)
    for x in ((-w/4, w/4) if w > 1.2 else (0,)): b.push(x, .80, 0, r.uniform(-6, 6)); b.soft(-.34, .34, -.2, .2, .53, .72, 'fab_w', .55, 14); b.pop(); b.push(x+r.uniform(-.05, .05), .64, 0, r.uniform(-14, 14)); b.soft(-.24, .24, -.09, .12, .60, .92, pick(('fab_y', 'fab_r', 'fab_g')), .6, 12); b.pop()
    b.grid([[(x*(w/2+.075), -.98+t*.42+.02*math.sin(x*5), (.612 if abs(x) < .9 else .612-.25*(abs(x)-.9)/.1)+.008*math.sin(x*9+t*7)) for x in np.linspace(-1, 1, 21)] for t in np.linspace(0, 1, 6)], 'fab_y', True)
_kitchen = kitchen
def kitchen(b, L=3.4):
    _kitchen(b, L); z = .912; O3(b, 'vintage_electric_kettle', -L/2+.95+.35, -.22, 20, z, .8) if L > 3 else None
    for s, x, y, a, k in (('wooden_cutting_board', L/2-1.45, -.30, 85, 1.), ('food_apple_01', L/2-1.5, -.34, 0, 1.), ('yellow_onion', L/2-1.38, -.28, 40, 1.), ('jug_01', -L/2+.42, -.16, 0, .8), ('wooden_bowl_01', L/2-.32, -.26, 0, .8), ('food_pears_asian_01', L/2-.32, -.26, 0, 1.), ('bananas_0', L/2-1.75, -.2, 60, 1.), ('all_purpose_cleaner', L/2-.62, -.09, 15, .9)): O3(b, s, x, y, a, z+(.06 if s.startswith('food_pe') else .025 if s in ('food_apple_01', 'yellow_onion') else 0), k)
    n = round(L/.57); q = L/n; x = -L/2+q; O3(b, 'pot_enamel_01', x+.15, -.2, 30, .92, .75); O3(b, 'brass_pan_01', x+.41, -.43, 200, .92, .8)
def desk_set(b, w=1.5, cell=0):
    bois = G_.random() < .35; fit(b, 'metal_office_desk', w, .76, .74) if not bois else fit(b, 'WoodenTable_03', w, .72, .74)
    if cell == 7: O3(b, 'classic_laptop', -.12, .02, 8, .742, .62)
    else: b.push(-.15, .05); monitor(b, .74, cell); b.box(-.22, .22, -.28, -.14, .74, .76, 'plastic_k', .005); b.pop(); b.soft(.2, .26, -.24, -.14, .74, .775, 'plastic_k', .8, 5)
    O3(b, 'binder_notebook_%d' % G_.randrange(2), w*.35, -.1, G_.uniform(-20, 20), .742); O3(b, 'office_notepads_%d' % pick([0, 1, 4]), -w*.36, -.16, G_.uniform(-20, 20), .742); O3(b, 'office_notepads_8', .33, .12, 15, .742); O3(b, 'stationery_supplies_1', -w*.41, .2, 0, .742); G_.random() < .55 and O3(b, 'desk_lamp_arm_01', w*.40, .2, -140, .742, .62); G_.random() < .4 and O3(b, pick(('potted_plant_04', 'plastic_thermos', 'Camera_01', 'rubber_duck_toy' if 'rubber_duck_toy' in DIMS else 'plastic_thermos', 'standing_picture_frame_01')), -w*.28, .24, 20, .742, .6)
_rayon = rayon
def rayon(b, w, d=.4, h=2.0, n=5, c='p_white', prods=True):
    if c in ('p_gray', 'inox') and not prods: fit(b, 'steel_frame_shelves_03' if w > 1.5 else 'worn_metal_rack', w, max(d, .45), h, dos=True)
    else: _rayon(b, w, d, h, n, c, prods)
def cadre(b, x, y, a, k, w=.7, h=.5, z=1.6): P(b, x, y, a, poster, w, h, z, (k % 16 if k % 16 not in (2, 3) else k % 2), ('wood', 'p_black', 'laiton')[k % 3])
def chesterfield(b, w=2., c='cuir_brown'):
    if c == 'cuir_green': O3(b, pick(('modern_arm_chair_01', 'mid_century_lounge_chair', 'ArmChair_01')), k=.95)
    else: O3(b, 'sofa_03', k=w/2.45); O3(b, 'throw_pillows_01', .35, .06, 4, .44, .8)
def sofa(b, w=2.1, c='fab_g'): O3(b, 'sofa_02' if c != 'cuir_brown' else 'sofa_03', k=w/(1.75 if c != 'cuir_brown' else 2.4)); O3(b, 'throw_pillows_01', -.3, .02, 3, .42, .85)
def lit_hopital(b, _f=lit_hopital): _f(b); O3(b, 'clipboard', 0, -1.06, 0, .72, 1., 80)
def plan_inox(b, L=2.2, plats=False, _f=plan_inox): _f(b, L, False); plats and [O3(b, s, x, y, a, .9, k) for s, x, y, a, k in (('wooden_cutting_board', -L/2+.35, 0, 90, 1.1), ('food_lime_01', -L/2+.3, .02, 0, 1), ('lemon', -L/2+.42, -.05, 0, 1), ('brass_pan_01', .1, .05, 30, 1), ('pot_enamel_01', .55, .05, 0, 1), ('wooden_bowl_02', L/2-.35, .1, 0, 1), ('bananas_1', L/2-.7, -.15, 0, 1), ('jug_01', -.25, .2, 0, .9))]
def bureau_vide(b): pass
# habillage : objets ajoutés pièce par pièce (nom, x, y, angle, z, échelle) ; x < 0 compte depuis le mur de droite
HAB = dict(
    reunion=[('classic_laptop', 3.4, 2.75, 180, .75, .6), ('plastic_thermos', 4.6, 3.05, 0, .75, 1.), ('office_notepads_1', 5.4, 3.35, 10, .75, 1.), ('binder_notebook_0', 2.7, 3.3, 170, .75, 1.), ('wall_clock', 1.2, .08, 180, 2.3, 1.2), ('projector_screen', 7.4, 4.7, -60, 0, 1.)],
    bloc=[('medical_box', 5.0, 4.6, 20, .9, 1.), ('small_lpg_tank', .4, 1.6, 0, 0, .8), ('fire_alarm', .08, .9, 90, 1.5, 1.)],
    imagerie=[('wheelchair_01', 7.4, 1.6, 40, 0, 1.), ('clipboard', 2.6, 2.6, 80, .75, 1.)],
    sanitaires=[('WetFloorSign_01', 2.1, 1.6, 40, 0, 1.), ('plastic_broom', .25, .45, 0, 0, 1.), ('all_purpose_cleaner', .5, .4, 0, 0, 1.)],
    conseil=[('ornate_mirror_01', 6.3, .08, 180, 1.8, 2.), ('decorative', 0, 0, 0, -9, 0)],
    etat_civil=[('vintage_grandfather_clock_01', .4, .5, 90, 0, 1.), ('office_notepads_3', 2.0, 2.75, 8, 1.0, 1.), ('stationery_supplies_1', 4.5, 2.75, 0, 1., 1.)],
    briefing=[('Megaphone_01', 7.2, 2.0, 40, .74, 1.), ('projector_screen', 7.9, 4.6, -90, 0, 1.)],
    b_pharmacie=[('medical_box', 1.2, 4.6, 30, 0, 1.), ('wheelchair_01', 5.0, 4.6, 200, 0, 1.), ('vintage_crutches_01', .1, 3.9, 90, 0, 1.)],
    b_coiffeur=[('ornate_mirror_01', .08, 4.6, 90, 1.7, 1.6), ('potted_plant_02', .5, 5.0, 0, 0, 1.)],
    b_telephone=[('vintage_telephone_wall_clock', .1, 3.0, 90, 1.7, 1.), ('potted_plant_01', 7.8, 4.9, 0, 0, 1.)],
    b_arcade=[('boombox', 7.6, 1.4, 160, 1., 1.), ('metal_stool_01', 3.0, 3.0, 0, 0, .8), ('trashbag', .4, .5, 0, 0, .8)],
    b_jouets=[('football_0', 1.2, 4.2, 0, 0, 1.), ('dirty_football', 1.5, 4.4, 0, 0, 1.), ('american_football', 1.35, 4.0, 40, .05, 1.), ('chess_set', 6.6, 1.5, 10, 1., .8)],
    salon=[('vintage_grandfather_clock_01', 3.0, .32, 180, 0, .95), ('hanging_picture_frame_01', 5.2, .07, 180, 1.35, 1.), ('hanging_picture_frame_03', 5.9, .07, 180, 1.5, 1.), ('side_table_tall_01', .4, 4.55, 0, 0, .8), ('mantel_clock_01', .4, 4.55, 60, .6, 1.), ('chess_set', 2.3, 3.1, 20, .43, .8), ('ClassicConsole_01', 6.6, .42, 180, 0, 1.), ('ceramic_vase_01', 6.2, .35, 0, .95, .8), ('standing_picture_frame_01', 6.9, .35, 200, .95, 1.1), ('brass_candleholders_1', 6.55, .3, 0, .95, 1.), ('Television_01', 7.6, 4.8, 200, 0, 1.), ('Ukulele_01', -.35, 1.3, -70, .05, 1.)],
    cuisine=[('vintage_microwave', 3.72, 4.75, -90, 0, .01), ('wine_bottles_01_1', 1.05, 4.2, 0, .75, 1.), ('watering_can_metal_01', .5, .55, 40, 0, 1.), ('wall_clock', .07, 3.6, 90, 2.1, 1.1), ('plastic_broom', .3, 1.2, 0, 0, 1.), ('dustpan', .45, 1.35, 30, 0, 1.)],
    chambre=[('ornate_mirror_01', .08, 4.55, 90, 1.7, 1.3), ('mid_century_lounge_chair', 1.2, 1.1, 150, 0, .8), ('vintage_suitcase_0', 3.6, .5, 185, 0, 1.), ('standing_picture_frame_02', .3, 4.9, 60, .75, 1.), ('wicker_basket_02', 2.6, .5, 0, 0, 1.)],
    enfant=[('football_0', 1.8, 2.2, 0, 0, 1.), ('cardboard_box_01', .5, 1.2, 15, 0, .9), ('gamepad', 1.7, 3.2, 40, .03, 1.), ('painted_wooden_shelves', 3.9, 2.1, -90, 0, 1.), ('rubber_boots_0', .45, .45, 170, 0, .7)],
    bain=[('wicker_basket_01', 3.7, 2.6, 0, 0, 1.), ('bleach_bottle', .3, 1.25, 30, 0, 1.), ('plastic_bottle_gallon', .3, 4.75, 0, 0, .6), ('potted_plant_04', 1.0, 5.1, 0, 0, .8)],
    bureau=[('marble_bust_01', .45, 1.3, 90, 0, .01), ('horse_statue_01', .35, 2.55, 60, 1.32, 1.), ('ornate_mirror_01', 2.4, .075, 180, 1.75, 1.2), ('vintage_grandfather_clock_01', 3.6, .3, 180, 0, 1.), ('desk_lamp_arm_01', 1.75, 3.25, 30, .742, .7), ('leather_cleaner_can', .3, 2.4, 0, 1.32, .8)],
    openspace=[('CoffeeCart_01', 1.1, 1.0, 180, 0, .01), ('wall_clock', .07, 1.2, 90, 2.2, 1.2), ('cardboard_box_01', 7.6, 2.0, 12, 0, .9), ('fire_alarm', 3.0, .07, 180, 1.5, 1.), ('projector_screen', .01, .01, 0, -9, .01), ('vintage_telephone_wall_clock', 2.6, .1, 180, 1.4, .01)],
    direction=[('horse_statue_01', 2.3, 3.3, 30, .42, .8), ('marble_bust_01', 4.4, 5.0, 200, .8, 1.), ('side_table_tall_01', 4.4, 5.0, 0, 0, 1.05), ('vintage_grandfather_clock_01', 2.4, .32, 180, 0, 1.05), ('lion_head', 8.33, 2.45, -90, 2.4, 1.)],
    restaurant=[('ornate_mirror_01', 8.33, 3.0, -90, 1.8, 2.), ('wine_barrel_01', 8.0, .6, 0, 0, 1.), ('wine_bottles_01_2', 7.9, .6, 0, .87, 1.), ('wine_bottles_01_0', 8.1, .7, 0, .87, 1.), ('brass_candleholders_1', 1.6, 2.05, 0, .756, .8), ('brass_candleholders_1', 4.3, 4.25, 0, .756, .8), ('brass_candleholders_1', 7.0, 2.05, 0, .756, .8)],
    bar=[('wine_barrel_01', .6, 1.2, 0, 0, 1.), ('wine_barrel_01', 1.4, 1.0, 40, 0, 1.), ('dartboard', 2.2, .1, 180, 1.73, 1.), ('CashRegister_01', 5.9, 1.6, 90, 1.1, .7), ('wine_bottles_01_3', 5.75, 2.6, 0, 1.1, 1.), ('bull_head', .1, 3.0, 90, 2.3, 1.)],
    cafeteria=[('wall_clock', .07, 2.2, 90, 2.2, 1.3), ('metal_trash_can_0', 7.9, .55, 200, 0, .7), ('WetFloorSign_01', 5.6, 1.3, 30, 0, 1.)],
    classe=[('football_1', .4, 1.0, 0, 0, 1.), ('vintage_microscope', 7.1, 3.4, 30, .75, .01), ('wall_clock', 8.33, 1.2, -90, 2.4, 1.2), ('steel_frame_shelves_02', .4, 5.0, 0, 0, .9), ('projector_screen', .01, .01, 0, -9, .01)],
    labo_sciences=[('vintage_microscope', 2.0, 2.4, 60, .94, 1.), ('industrial_microscope', 4.0, 3.4, 60, .94, 1.), ('chemistry_set', 6.0, 3.0, 90, .94, .8), ('bunsen_burner', 2.0, 3.9, 0, .94, 1.)],
    labo=[('industrial_microscope', 2.2, 4.6, 90, .92, 1.), ('vintage_microscope', 2.2, 2.6, 90, .92, 1.), ('chemistry_set', 2.2, 3.6, 90, .92, .7), ('medical_box', 3.6, 4.9, 0, 0, 1.)],
    hopital=[('wheelchair_01', 1.35, 2.5, 60, 0, 1.), ('vintage_crutches_01', .2, 1.5, 90, 0, 1.), ('medical_box', 3.75, 5.0, 0, 0, 1.)],
    attente=[('wheelchair_01', 6.8, 4.6, 200, 0, 1.), ('potted_plant_01', 7.8, 4.9, 0, 0, 1.)],
    consultation=[('medical_box', .4, 5.0, 20, .68, 1.), ('vintage_microscope', 3.7, 4.7, -60, 1.3, 1.)],
    infirmerie=[('medical_box', 2.0, 1.75, 10, 1.14, 1.), ('wheelchair_01', .7, 1.6, 100, 0, 1.)],
    police_bureaux=[('korean_public_payphone_01', .1, 2.2, 90, 1.1, 1.), ('metal_detector', 7.6, 1.3, 0, 0, 1.), ('Megaphone_01', 3.45, 5.05, 30, 1.3, 1.), ('cardboard_box_01', 7.9, 2.4, 5, 0, 1.), ('cardboard_box_01', 7.92, 2.42, 20, .34, .9)],
    archives=[('wooden_ladder', 1.4, 2.2, 30, 0, 1.), ('cardboard_box_01', 3.2, 1.6, 10, .75, .9), ('hand_truck', 1.2, 1.1, 200, 0, 1.)],
    interrogatoire=[('security_camera_02', .3, .12, 180, 2.8, 1.), ('caged_hanging_light', 2.1, 3.3, 0, -9, .01), ('cassette_player', 1.6, 3.2, 20, .75, 1.)],
    cellule=[('metal_jerrycan', .4, .4, 0, -9, .01), ('street_rat', 3.4, 2.3, 60, 0, 1.)],
    hall=[('ornate_mirror_01', 4.2, .08, 180, 1.8, 1.8), ('ClassicConsole_01', 4.2, .42, 180, 0, 1.), ('antique_ceramic_vase_01', 4.0, .36, 0, .95, 1.), ('Rockingchair_01', 7.5, 4.6, 200, 0, .01)],
    accueil=[('potted_plant_02', 7.9, 5.0, 0, 0, 1.2), ('concrete_cat_statue', 2.1, 4.0, 90, 1.13, .7), ('metal_detector', 4.6, 1.2, 0, 0, .01)],
    buanderie=[('all_purpose_cleaner', 1.2, 4.3, 0, .85, 1.), ('multi_cleaner_5_litre', 1.4, 2.8, 30, .85, 1.), ('wooden_ladder_02', .4, 2.6, 80, 0, 1.), ('plastic_broom', .25, .5, 0, 0, 1.)],
    gym=[('dirty_football', 5.0, 1.4, 0, 0, 1.), ('metal_stool_02', 7.9, 1.0, 0, 0, 1.), ('wall_clock', 8.33, 3.0, -90, 2.4, 1.4)],
    cuisine_pro=[('fire_alarm', .07, .8, 90, 1.5, 1.), ('korean_fire_extinguisher_01', 3.9, .4, 180, 0, 1.), ('plastic_crate_01', 3.6, .9, 10, 0, 1.), ('sweet_potato' if 'sweet_potato' in DIMS else 'yellow_onion', 3.6, .9, 0, .1, 1.), ('wooden_crate_02', 1.2, .6, 0, 0, .8)],
    vestiaire=[('rubber_boots_0', 2.05, 2.4, 30, 0, 1.), ('fishermans_hat', 2.1, 3.3, 0, .47, 1.), ('trashbag', 3.6, .6, 0, 0, .8)],
    serveurs=[('circuit_board', 2.1, 3.0, 20, .02, 1.), ('cardboard_box_01', 2.0, 1.2, 25, 0, 1.), ('metal_toolbox', 2.4, 4.4, 80, 0, 1.), ('modular_electric_cables_3', 1.9, 2.2, 0, .02, 1.)],
    bibliotheque=[('marble_bust_01', 4.6, .5, 180, .8, 1.), ('side_table_tall_01', 4.6, .5, 0, 0, 1.05), ('wooden_ladder', 7.3, 2.4, 100, 0, 1.), ('modern_arm_chair_01', 3.2, 4.9, 0, 0, .9)],
    suite=[('chess_set', 2.3, 3.4, 10, .42, .8), ('ornate_mirror_01', 4.27, 1.6, 90, 1.7, 1.6), ('mid_century_lounge_chair', 5.0, 4.7, -30, 0, .9), ('bronze_whale_statue', .5, 1.8, 0, .98, .5)],
    hotel=[('vintage_suitcase_1', 1.4, 4.9, 20, 0, 1.), ('ornate_mirror_01', .08, 3.2, 90, 1.7, 1.2), ('vintage_telephone_wall_clock', 3.6, 2.65, -90, -9, .01)],
    b_vetements=[('ornate_mirror_01', .08, 3.1, 90, 1.5, 2.4), ('throw_pillows_01', 5.8, 4.5, 0, .4, 1.), ('Ottoman_01', 5.8, 4.4, 0, 0, 1.), ('potted_plant_01', .6, 5.0, 0, 0, 1.)],
    b_cafe=[('carrot_cake', 7.6, 1.6, 0, 1.06, 1.), ('croissant', 6.4, 1.95, 30, 1.06, 1.), ('croissant', 6.52, 1.98, 80, 1.06, 1.), ('tea_set_01_1', 5.4, 1.75, 40, 1.06, 1.), ('tea_set_01_3', 5.6, 1.8, 0, 1.06, 1.), ('CashRegister_01', 5.15, 1.55, 180, 1.06, .6), ('standing_chalkboard_01', .7, .7, 200, 0, .8)],
    b_librairie=[('vintage_grandfather_clock_01', 7.9, .4, 180, 0, 1.), ('CashRegister_01', 6.6, 1.5, 180, 1.0, .7), ('modern_arm_chair_01', 6.6, 4.4, 150, 0, .9), ('wooden_ladder', 3.4, 4.2, 30, 0, 1.)],
    b_epicerie=[('wooden_crate_02', 6.4, 4.7, 5, 0, 1.), ('food_apple_01', 6.3, 4.65, 0, .28, 1.2), ('food_pomegranate_01', 6.5, 4.75, 0, .28, 1.2), ('bananas_0', 6.4, 4.5, 40, .28, 1.2), ('plastic_crate_01', 7.2, 4.7, 0, 0, 1.), ('yellow_onion', 7.15, 4.7, 0, .2, 1.2), ('yellow_onion', 7.3, 4.6, 50, .2, 1.2)],
    b_ramen=[('chinese_stool', .6, 4.6, 0, 0, .8), ('lantern_chandelier_01', 4.2, 3.6, 0, 2.95, .7), ('chinese_screen_panels', .8, .5, 160, 0, 1.1), ('wooden_bowl_01', 4.0, 1.9, 0, 1.05, 1.)],
    b_souvenirs=[('chess_set', 4.2, 2.7, 0, .9, .01), ('concrete_cat_statue', .5, 4.9, 20, 0, 1.), ('chinese_cabinet', 7.9, 2.4, -90, 0, .9), ('katana_stand_01', 7.7, 4.6, -90, 0, 1.)],
)
MAISON = {'salon', 'cuisine', 'chambre', 'enfant', 'bain', 'bureau', 'hotel', 'suite', 'direction', 'conseil'}; CUR = ['']; _coque = coque_
def coque_(b, W, mur, sol, coul='mur_creme', plaf='ceiling', **k):
    if CUR[0] not in MAISON: _coque(b, W, mur, sol, coul, plaf, **k)
    else:
        _coque(b, W, mur, sol, coul, 'plaf_b', **k)
        for q in ((.06, .16, .06, RD), (W-.16, W-.06, .06, RD), (.06, W-.06, .06, .16), (.06, W-.06, RD-.10, RD)): b.box(*q, H_-.10, H_, 'wood_w', .03, 'Z')
        for q in ((.06, .10, .06, RD), (W-.10, W-.06, .06, RD)): b.box(*q, .92, .97, 'wood_w', .01) if CUR[0] in ('salon', 'bureau', 'direction', 'hotel') else None
    b.box(.0+(1.72), 1.80, .055, .07, 1.08, 1.17, 'p_white', .003); [b.box(x, x+.09, RD-.012, RD, .26, .35, 'p_white', .003) for x in (.3, W-.4)]
m('plaf_b', 'mur_lisse', 'f4f1ea', 3.)
def module(nom):
    if nom not in MODS:
        w, f = PIECES[nom]; CUR[0] = nom; G_.seed(nom); CHAISE[0] = {'restaurant': 'dining_chair_02', 'cuisine': 'painted_wooden_chair_01', 'salon': 'dining_chair_02', 'b_cafe': 'gallinera_chair', 'bibliotheque': 'GreenChair_01', 'bureau': 'GreenChair_01', 'interrogatoire': 'SchoolChair_01', 'conseil': 'GreenChair_01', 'hotel': 'gallinera_chair', 'hopital': 'plastic_monobloc_chair_01', 'consultation': 'plastic_monobloc_chair_01', 'etat_civil': 'GreenChair_01'}.get(nom, 'dining_chair_02')
        def g(b):
            f(b, w*RW)
            for s, x, y, a, z, k in HAB.get(nom, ()):
                if z > -5 and k > .05 and s in DIMS and k: O3(b, s, x if x >= 0 else w*RW+x, y, a, z, k)
        MODS[nom] = mk('logement_'+nom, g, '12_logements')
    return MODS[nom]
exec(compile(open(os.path.join(HERE, 'objets6.py')).read(), 'objets6.py', 'exec'))
