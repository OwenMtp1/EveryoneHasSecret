"""Deux quartiers populaires. Les Briques : tours de brique façon grands ensembles new-yorkais. Quai Rouille : barres à coursives aux façades pastel délavées.
Tous les logements sont ouverts et meublés. python3 zones/pauvres.py briques|quai"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); QUI = sys.argv[1]
from base import *
R_ = random.Random(QUI); FH = 2.9; LW, LD = 7.2, 7.8  # hauteur d'étage, module logement
m('tag', 'd_graffiti', 'ffffff', 2.) if 0 else None
# ------------------------------------------------ petits objets dédiés aux lieux illégaux (accessoires de jeu)
def sachets(b, x, y, z, n=9, c='p_white'): [b.soft(px-.028, px+.028, py-.02, py+.02, z, z+.028, c, .7, 5) for px, py in ((x+R_.uniform(-.16, .16), y+R_.uniform(-.12, .12)) for _ in range(n))]
def balance(b, x, y, z): b.box(x-.10, x+.10, y-.13, y+.13, z, z+.035, 'plastic_k', .008); b.box(x-.08, x+.08, y-.06, y+.10, z+.035, z+.043, 'acier', .003); b.box(x-.05, x+.05, y-.115, y-.08, z+.035, z+.039, 'neon_v2')
def liasses(b, x, y, z, n=8): [b.box(x+(i % 4)*.09-.17, x+(i % 4)*.09-.10, y+(i//4 % 2)*.17-.15, y+(i//4 % 2)*.17, z+(i//8)*.022, z+(i//8)*.022+.02, 'vert_v', .002) for i in range(n)]; [b.box(x+(i % 4)*.09-.171, x+(i % 4)*.09-.099, y+(i//4 % 2)*.17-.09, y+(i//4 % 2)*.17-.06, z+(i//8)*.022, z+(i//8)*.022+.0205, 'p_white') for i in range(n)]
def paquets(b, x, y, z, nx=3, ny=2, nz=3, c='carton'): [b.box(x+i*.23, x+i*.23+.21, y+j*.15, y+j*.15+.135, z+k*.075, z+k*.075+.07, c, .012) for i in range(nx) for j in range(ny) for k in range(nz) if not (k == nz-1 and i == nx-1)]
def pot_vert(b, x, y, h=.9): lathe(b, [(0, 0), (.13, 0), (.17, .26), (.15, .26), (0, .23)], 'p_black', 12, x, y, 0); b.tube([(x, y, .2), (x, y, .25+h)], .008, 'leaf', 5); [b.card(x+dx, y+dy, .3+h*t, .30*(1.15-t), .30*(1.15-t), 'leaf') if False else b.face([(x, y, .3+h*t), (x+dx*.6-dy*.18, y+dy*.6+dx*.18, .34+h*t), (x+dx, y+dy, .26+h*t), (x+dx*.6+dy*.18, y+dy*.6-dx*.18, .34+h*t)], 'leaf') for t in np.linspace(.05, .95, 9) for dx, dy in ((lambda a, r: (r*math.cos(a), r*math.sin(a)))(a+t*9, .30*(1.2-t)) for a in (0, 1.57, 3.14, 4.71))]
def rampe_lumiere(b, x, y, z, w=1.2): b.box(x-w/2, x+w/2, y-.18, y+.18, z, z+.06, 'metal', .01); [b.box(x-w/2+.04, x+w/2-.04, y+q-.02, y+q+.02, z-.02, z, 'neon_p') for q in (-.1, 0, .1)]; [b.tube([(x+q, y, z+.06), (x+q, y, FH-.12)], .004, 'p_black', 4) for q in (-w*.4, w*.4)]
def matelas(b, x, y, a=0, c='fab_w'): b.push(x, y, 0, a); b.soft(-.45, .45, -.95, .95, .0, .17, c, .25, 8); b.soft(-.3, .3, .58, .88, .16, .27, 'fab_b', .7, 7); b.soft(-.46, .44, -.9, .25, .14, .21, R_.choice(['fab_r', 'fab_g', 'fab_k']), .5, 8); b.pop()
def linge(b, x0, x1, y, z): b.tube([(x0, y, z), ((x0+x1)/2, y, z-.06), (x1, y, z)], .005, 'p_white', 4); [b.box(x, x+w, y-.01, y+.01, z-.06-h, z-.03, c) for x, w, h, c in ((x0+.15+i*.55, R_.uniform(.3, .48), R_.uniform(.4, .8), R_.choice(['fab_w', 'fab_r', 'fab_b', 'fab_y', 'fab_g'])) for i in range(int((x1-x0-.2)/.55)))]
def parabole(b, x, y, z): b.push(x, y, z, R_.uniform(-30, 30)); lathe(b, [(0, 0), (.16, .02), (.29, .09)], 'p_white', 14) if False else b.grid([[(r*math.cos(a), -.18-r*r*.9, r*math.sin(a)+.1) for a in np.linspace(0, TAU, 14)] for r in (.01, .15, .29)], 'p_white', True); b.tube([(0, 0, 0), (0, -.2, .1), (0, -.55, .12)], .012, 'p_gray', 5); b.pop()
def feu_bidon(b): lathe(b, [(.28, 0), (.29, .86), (.27, .86), (.26, .6), (0, .58)], 'rouille', 16); [b.tube([(R_.uniform(-.15, .15), R_.uniform(-.15, .15), .55), (R_.uniform(-.2, .2), R_.uniform(-.2, .2), .98)], .03, 'wood', 6) for _ in range(5)]; [b.soft(x-.07, x+.07, y-.07, y+.07, .78, 1.15, 'neon_o2', .9, 6) for x, y in ((0, 0), (.09, .06), (-.08, .05))]
# ------------------------------------------------ logements : module LW x LD, porte côté y=0, fenêtres côté y=LD
def coque(b, mur, sol, ops_ext, mur_ext, haut=True):
    """cloisons du module (murs mitoyens compris), sol et plafond"""
    piece(b, 0, LW, 0.3, LD-.25, FH-.12, mur, sol, 'plaster_t', None, 'wood', None, .02, False, 3)
    b.push(LW, LD, 0, 180); b.wall(LW, FH, mur_ext, mur, .25, ops_ext, cap=False); b.pop()
def logement(b, k):
    mur = ['plaster_g', 'plaster_b', 'platre_vieux', 'plaster_t', 'w_apart', 'plaster', 'platre_vieux', 'w_apart2'][k % 8]; mur = mur if mur in D else 'plaster_t'; sol = ['parquet', 'vinyl', 'lino_old', 'plancher_use', 'tile', 'carpet'][k % 6]; sol = sol if sol in D else 'parquet'; X = b
    X.face([(0, .12, .02), (LW, .12, .02), (LW, LD-.25, .02), (0, LD-.25, .02)], sol); X.face([(0, LD-.25, FH-.1), (LW, LD-.25, FH-.1), (LW, .12, FH-.1), (0, .12, FH-.1)], 'plaster_t'); X.box(0, .06, .12, LD-.25, 0, FH-.1, mur); X.box(LW-.06, LW, .12, LD-.25, 0, FH-.1, mur)
    part(X, 0, .06, LW, .06, FH-.1, mur, 'plaster_s' if QUI == 'briques' else 'en_creme', [(.7, 1.6, 0, 2.08)], 'wood_l' if k % 2 else 'p_green'); part(X, .06, 4.2, LW-.06, 4.2, FH-.1, mur, None, [(1.2, 2.0, 0, 2.05), (5.3, 6.1, 0, 2.05)], 'wood_w'); part(X, 4.3, 4.25, 4.3, LD-.25, FH-.1, mur, None, ())
    # fond droit : salle d'eau ouverte sur la chambre 2
    P(X, 6.75, 7.05, 180, sink) if k % 2 else P(X, 6.7, 7.0, 180, sink); P(X, 4.85, 7.0, 180, toilet); P(X, 6.65, 5.1, 90, shower); X.box(4.36, LW-.06, 4.32, LD-.25, .021, .026, 'tile')
    # coin cuisine contre le mur gauche du séjour
    P(X, .42, 2.95, -90 if False else 90, lambda b: kitchen(b, 1.9) if False else cuisinette(b)); P(X, .45, 3.75, 90, fridge)
    ampoule(X, 3.4, 2.1); ampoule(X, 2.2, 6.1); ampoule(X, 5.7, 5.9)
    # chambre
    if k != 5: P(X, 1.15, 6.4, 0, bed, 1.35) if k % 3 else matelas(X, .8, 6.3, 0); P(X, 3.7, 7.1, 180, cabinet, .8, 1.1); k % 2 and P(X, 3.95, 5.2, -90, shelf, 1.1, 1.9)
    G = [famille, encombre, etudiant, grand_mere, squat, planque, gamer, atelier][k % 8]; G(X)
def ampoule(b, x, y): b.tube([(x, y, FH-.1), (x, y, FH-.42)], .006, 'p_black', 5); b.soft(x-.045, x+.045, y-.045, y+.045, FH-.54, FH-.42, 'lamp', .9, 7)
def cuisinette(b): b.box(-.95, .95, -.3, .3, 0, .86, 'wood_w', .01); b.box(-.97, .97, -.33, .3, .86, .90, 'p_gray', .006); [b.box(x+.02, x+.44, -.315, -.3, .08, .80, 'p_cream', .005) for x in (-.95, -.48, .02, .5)]; b.box(-.85, -.4, -.22, .16, .895, .905, 'metal', .003); b.tube([(-.62, .2, .9), (-.62, .2, 1.12), (-.62, .02, 1.12)], .012, 'chrome', 6); b.box(.25, .85, -.25, .22, .90, .915, 'p_black', .004); [b.cyl(x, y, .915, .925, .075, 'plastic_k', 14) for x in (.4, .7) for y in (-.1, .1)]; lathe(b, [(0, 0), (.09, 0), (.095, .1), (.085, .1), (0, .02)], 'metal', 14, .4, .1, .925); b.box(-.95, .95, .0, .3, 1.5, 2.1, 'wood_w', .01); [b.box(x+.02, x+.6, -.012, 0, 1.53, 2.07, 'p_cream', .004) for x in (-.95, -.32, .31)]
def base_salon(b, c, tele=True): P(b, 4.9, .75, 180, sofa, 1.9, c); tele and P(b, 4.9, 3.72, 0, tv); O3(b, 'WoodenTable_01', 4.9, 2.0, 0, .02)
def famille(b): base_salon(b, 'fab_r'); P(b, 2.6, 3.0, 0, table, .9, .9, .74); [P(b, 2.6+dx, 3.0+dy, a, chair) for dx, dy, a in ((0, -.75, 180), (-.75, 0, 90), (.7, 0, -90))]; [assiette(b, 2.6+dx, 3.+dy, .745) for dx, dy in ((0, -.25), (-.25, 0))]; [ball(b, R_.uniform(3.2, 6), R_.uniform(1.4, 3), .10, .07, c, 7) for c in ('rouge_v', 'bleu_v', 'jaune_v')]; P(b, 3.4, .16, 180, poster, .5, .7, 1.5, 3)
def encombre(b): base_salon(b, 'fab_y', False); [P(b, R_.uniform(1.9, 6.7), R_.uniform(1.6, 3.9), R_.uniform(0, 90), carton, R_.uniform(.4, .6), .4, R_.uniform(.3, .5), z=.0) for _ in range(9)]; [P(b, 6.6-i*.1, 3.0+R_.uniform(-.8, .8), R_.uniform(0, 90), carton, .5, .4, .38, z=.38) for i in range(3)]; [P(b, R_.uniform(2.2, 6.5), R_.uniform(1.4, 3.8), 0, sacpoubelle) for _ in range(5)]; O3(b, 'Television_01', 6.4, 1.2, 200, .02)
def etudiant(b): matelas(b, 5.6, 2.9, 90, 'fab_b'); P(b, 3.4, .6, 180, desk, 1.3, 2); P(b, 3.4, 1.4, 0, office_chair); P(b, 6.7, .8, 0, guitare); [P(b, 2.4+i*.8, 4.13, 0, poster, .5, .72, 1.6, 4+i) for i in range(4) if i not in (3,)]; [bottle(b, R_.uniform(4, 6.5), R_.uniform(1.2, 2), .02) for _ in range(6)]; pizza_(b, 4.4, 1.9)
def pizza_(b, x, y): b.push(x, y); pizza(b, .02); b.pop()
def grand_mere(b): base_salon(b, 'fab_g'); P(b, 6.7, 2.9, 0, lamp_floor); [P(b, x, 3.95, 0, plant, h) for x, h in ((2.5, .8), (6.75, 1.1))]; P(b, 2.5, 1.0, 180, shelf, 1., 1.8); b.box(3.6, 6.2, 1.35, 2.75, .021, .03, 'fab_r', .004); P(b, 4.9, .16, 180, poster, .7, .5, 1.6, 8, 'wood')
def squat(b): [matelas(b, x, y, a, 'dirt' if i else 'fab_w') for i, (x, y, a) in enumerate(((3.2, 1.6, 20), (5.8, 3.0, 80)))]; [bottle(b, R_.uniform(2, 6.6), R_.uniform(1, 3.8), .02) for _ in range(14)]; [P(b, R_.uniform(2, 6.6), R_.uniform(1, 3.8), 0, sacpoubelle) for _ in range(3)]; O3(b, 'Barrel_01', 6.5, 1., 0, .02); b.box(4.0, 4.5, 1.7, 2.1, .02, .32, 'wood', .01); [b.cyl(4.1+i*.12, 1.9, .32, .40, .018, 'p_cream', 8) for i in range(3)]
def planque(b): # lieu de préparation : accessoires de jeu
    P(b, 4.6, 2.1, 0, table, 2.2, .9, .76, 'metal'); sachets(b, 4.1, 2.1, .765, 14); balance(b, 4.7, 2.1, .765); liasses(b, 5.3, 2.15, .765, 16); paquets(b, 6.15, .45, .02, 3, 3, 5); [P(b, 4.1+i*1.0, 1.35, 180, chair) for i in range(2)]; O3(b, 'metal_tool_chest', 2.6, .7, 180, .02); [pot_vert(b, .6+i*.62, 4.9+j*.62, .75+.1*((i+j) % 3)) for i in range(5) for j in range(4)]; [rampe_lumiere(b, 1.2+i*1.3, 5.8, 2.0) for i in range(2)]; b.box(5.4, 6.0, 3.6, 4.0, .02, .5, 'plastic_k', .02); liasses(b, 5.7, 3.8, .5, 8); ventilo_sol(b, 3.9, 7.0)
def ventilo_sol(b, x, y): b.cyl(x, y, .02, .05, .2, 'plastic_k', 16); b.cyl(x, y, .05, 1.0, .015, 'plastic_k', 8); b.push(x, y, 1.15); [b.box(-.18, .18, -.03, .03, -.02, .02, 'plastic_k')]; b.grid([[(.22*math.cos(t), q, .22*math.sin(t)) for t in np.linspace(0, TAU, 20)] for q in (-.07, .07)], 'plastic_k', True); b.pop()
def gamer(b): base_salon(b, 'fab_k'); P(b, 6.6, 1.9, -90, arcade); P(b, 2.6, .55, 180, distributeur); [P(b, x, .16, 180, neon, 'JEU', 1.9, .22, 'neon_b') for x in (4.9,)]; b.soft(3.3, 4.0, 2.5, 3.2, .02, .5, 'fab_r', .8, 9)
def atelier(b): P(b, 4.9, .6, 180, etabli); P(b, 6.6, 3.2, 0, pneus, 3); P(b, 3.0, 3.6, 0, bidon); O3(b, 'metal_tool_chest', 5.6, 3.7, 0, .02); O3(b, 'metal_jerrycan', 5.0, 3.8, 0, .02); P(b, 2.5, .6, 180, shelf, 1., 1.9)
def _safe(fn):
    def f(b, *a, **k):
        try: fn(b, *a, **k)
        except (KeyError, TypeError, AssertionError) as e: print('  !', fn.__name__, repr(e)[:90])
    return f
NL = 8; LOG = []
for k in range(NL):
    n0 = len(INST); s = MB(f'logement_{k}', C['12_logements']); logement(s, k); o = s.build(); REG[o.data.name] = INST[n0:]; del INST[n0:]; C['12_logements'].objects.unlink(o); LOG.append(o)
def pose_log(k, x, y, z, a, miroir=False): p = put(LOG[k % NL], '12_logements', x, y, a, 1., z); return p
FEN = [(.9, 2.1, .95, 2.25), (4.9, 6.1, 1.25, 2.25)]
def facade_travees(b, n, z, mur, tint_f, ac=.3, vitre=True):
    """façade extérieure d'un étage : n modules, fenêtres alignées sur les logements"""
    ops = [(i*LW+LW-o[1], i*LW+LW-o[0], o[2], o[3]) for i in range(n) for o in FEN]; b.push(0, 0, z); b.wall(n*LW, FH, mur, 'plaster_t', .25, ops, cap=False)
    for o in ops:
        window(b, *o, tint_f, True, 'concrete', False)
        if R_.random() < ac: b.push((o[0]+o[1])/2, .28, o[2]); ac_(b); b.pop()
    b.pop()
def ac_(b): b.box(-.33, .33, -.35, .12, 0, .42, 'p_white', .012); [b.box(-.29, .29, .12, .128, .05+i*.055, .07+i*.055, 'p_gray') for i in range(6)]
def escalier(b, w, d, z, H, mur):
    """volées droites en U : arrivée au palier y=0 ; w x d la cage"""
    n = 8; h = H/(2*n); g = .27; y0 = 1.5; [b.box(.15, w/2-.08, y0+i*g, y0+(i+1)*g+.02, z+max(0, i*h-.12), z+(i+1)*h, 'concrete') for i in range(n)]; yp = y0+n*g; b.box(.1, w-.1, yp, yp+1.4, z+H/2-.16, z+H/2, 'concrete'); [b.box(w/2+.08, w-.15, yp-(i+1)*g-.02, yp-i*g, z+H/2+i*h-.14, z+H/2+(i+1)*h, 'concrete') for i in range(n)]
    b.tube([(w/2, y0, z+.95), (w/2, yp, z+H/2+.95), (w/2, y0, z+H+.95)], .025, 'p_black', 6); [b.tube([(w/2, y0+i*.54, z+i*2*h), (w/2, y0+i*.54, z+i*2*h+.95)], .012, 'p_black', 5) for i in range(5)]
# ================================================================ LES BRIQUES
def tour_brique(nom, x, y, a, ne=9, spec=()):
    """5 logements par étage autour d'un couloir ; escalier au centre sud"""
    n = 3; L = n*LW; CO = 1.9; T_ = LD*2+CO; b = MB(nom, C['05_immeubles']); b.push(x, y, 0, a); b.push(-L/2, -T_/2, 0); mur = 'brick_red'
    b.box(-.5, L+.5, -.5, T_+.5, 0, Z, 'concrete'); GH = FH
    for e in range(ne+1):
        z = Z+e*FH
        if e < ne:
            b.push(L, T_, 0, 180); b.push(0, 0, 0) ; b.pop(); b.pop()
            b.push(L, T_, 0, 180) if False else None
            # façades nord (y=T_) et sud (y=0)
            for sd in (0, 1):
                b.push(*((0, 0, 0, 0) if sd == 0 else (L, T_, 0, 180))) if False else b.push(*((L, 0, 0, 180) if sd == 0 else (0, T_, 0, 0)))
                if e == 0:
                    ops = [(i*LW+LW-o[1], i*LW+LW-o[0], o[2], o[3]) for i in range(n) for o in FEN if not (sd == 0 and i == 1)]+([(12.7-1.1, 12.7+1.1, 0, 2.3)] if sd == 0 else []); b.push(0, 0, z); b.wall(L, FH, mur, 'plaster_t', .25, ops, cap=False); [window(b, *o, 'p_white', True, 'concrete', False) for o in ops if o[2] > 0]; [[b.box(u-.012, u+.012, .03, .05, o[2], o[3], 'p_black') for u in np.arange(o[0]+.12, o[1], .15)] for o in ops if o[2] > 0]; b.pop()
                    if sd == 0: b.push(12.7, 0, z); b.box(-1.6, 1.6, 0, 1.6, 2.5, 2.64, 'concrete', .02); [b.cyl(s*1.45, 1.45, 0, 2.5, .07, 'p_black', 10) for s in (1, -1)]; [b.box(s*1.14-.05, s*1.14+.05, -.2, .04, 0, 2.3, 'p_black') for s in (1, -1)]; b.push(0, .06, 3.0, 180); b.text(nom.replace('_', ' ').upper(), 0, 0, 0, .34, 'p_white', .02); b.pop(); b.pop()
                elif sd == 0:
                    ops = [(i*LW+LW-o[1], i*LW+LW-o[0], o[2], o[3]) for i in (0, 2) for o in FEN]+[(LW*1.5-.8, LW*1.5+.8, .5, 2.2)]; b.push(0, 0, z); b.wall(L, FH, mur, 'plaster_t', .25, ops, cap=False); [window(b, *o, 'p_white', True, 'concrete', False) for o in ops]
                    for o in ops[:-1]:
                        if R_.random() < .3: b.push((o[0]+o[1])/2, .12, o[2]); ac_(b); b.pop()
                    b.pop()
                else: facade_travees(b, n, z, mur, 'p_white', .3)
                b.box(-.04, L+.04, 0, .05, z+FH-.14, z+FH+.02, 'concrete', .01) if e % 3 == 2 else None; b.pop()
            for sd in (0, 1): # pignons : fenêtre de couloir
                b.push(*((-.1, 0, 0, 90) if sd == 0 else (L+.1, T_, 0, -90))); b.push(0, 0, z); b.wall(T_, FH, mur, 'plaster_t', .25, [(T_/2-.55, T_/2+.55, .6, 2.2)], cap=False); window(b, T_/2-.55, T_/2+.55, .6, 2.2, 'p_white', True, 'concrete', False); b.pop(); b.pop()
        # dalle avec trémie d'escalier
        zz = z-.0; hole = (LW+.1, 2*LW-.1, 1.2, LD-1.4)
        if e == 0: b.face([(.25, .25, z+.008), (L-.25, .25, z+.008), (L-.25, T_-.25, z+.008), (.25, T_-.25, z+.008)], 'terrazzo' if 'terrazzo' in D else 'tile')
        elif e < ne:
            for q in ((.25, L-.25, 5.08, T_-.25), (.25, LW+.1, .25, 5.08), (2*LW-.1, L-.25, .25, 5.08), (LW+.1, LW+3.65, .25, 5.08)): b.box(q[0], q[1], q[2], q[3], z-.1, z+.006, 'plaster_t', 0, '', 'terrazzo' if 'terrazzo' in D else 'tile')
        if e < ne:
            y0, y1 = LD, LD+CO; # logements
            ks = [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1)]
            for i, sd in ks:
                kk = spec.get((e, i, sd)) if isinstance(spec, dict) else None; kk = R_.choice((0, 1, 2, 3, 4, 6, 7, 0, 3)) if kk is None else kk; b_ = b.M @ (Matrix.Translation((i*LW, y1, z)) if sd == 1 else Matrix.Translation(((i+1)*LW, y0, z)) @ Matrix.Rotation(math.pi, 4, 'Z')); p = put(LOG[kk], '12_logements', 0, 0); p.matrix_world = b_
                if kk == 5: q = b_ @ Vector((4.6, 2.9, 0)); blip('illegal', 'Planque des Briques', q.x, q.y, q.z+.05)
            # murs de cage et numéros
            b.push(LW, 0, 0); b.push(0, 0, 0); b.box(-.03, .05, .25, LD, z, z+FH-.1, 'brick_white'); b.box(LW-.05, LW+.03, .25, LD, z, z+FH-.1, 'brick_white'); b.pop()
            if e < ne-1: b.push(LW-.0, LD-.1, 0, 180); escalier(b, LW, LD, z, FH, 'brick_white') if False else None; b.pop(); b.push(3.7, 0, 0); b.push(3.4, LD-1.2+.0, 0, 180); escalier(b, 3.4, 6, z, FH, 'brick_white'); b.pop(); b.pop()
            b.pop(); [b.box(q-.5, q+.5, LD+CO/2-.09, LD+CO/2+.09, z+FH-.13, z+FH-.1, 'lamp_c') for q in (3.6, 10.8, 18)]
            b.push(1.0, LD+.02, z+1.6, 180); b.pop(); [(b.push(xx, LD+(.01 if sd == 0 else CO-.01), z, 180 if sd == 0 else 0), b.box(-.10, .10, -.02, 0, 1.75, 1.9, 'p_gray'), b.pop()) for xx, sd in ((5.0, 0), (16.6, 0), (2.4, 1), (9.6, 1), (16.8, 1))]
            R_.random() < .55 and (b.push(R_.uniform(3, 18), LD+CO-.14, z, 0), b.patch(0, 0, 0, 0) if False else None, b.pop())
    # hall : boîtes aux lettres, chaises, caddie
    b.push(LW+.1, 1.0, Z, 90); [b.box(i*.32, i*.32+.29, -.22, -.02, .9+j*.3, 1.16+j*.3, 'metal', .008) for i in range(5) for j in range(3)]; b.pop(); P(b, LW+.6, 5.2, 90, chair, z=Z); P(b, LW+.6, 6.0, 60, chair, z=Z); P(b, LW+.7, 6.9, 0, sacpoubelle, z=Z)
    b.pop(); roof(b, -L/2, L/2, -T_/2, T_/2, Z+ne*FH, mur, 'concrete', tank=True); [(b.push(R_.uniform(-8, 8), -T_/2+.8, Z+ne*FH), parabole(b, 0, 0, .2), b.pop()) for _ in range(4)]; b.pop(); b.build(); print(nom, 'ok', flush=True)
# ================================================================ QUAI ROUILLE
def barre(nom, x, y, a, n=6, ne=6, spec=()):
    """barre à coursives : tous les logements s'ouvrent sur une galerie extérieure, tours d'escalier à claire-voie"""
    L = n*LW; b = MB(nom, C['05_immeubles']); b.push(x, y, 0, a); b.push(-L/2, 0, 0); pal = ['en_peche', 'en_menthe', 'en_ciel', 'en_jaune', 'en_rose', 'en_creme']; CO = 1.7
    b.box(-3.9, L+3.9, -CO-.6, LD+.4, 0, Z, 'concrete')
    for e in range(ne):
        z = Z+e*FH; b.push(0, LD, 0, 0)
        ops = [(i*LW+o[0], i*LW+o[1], o[2], o[3]) for i in range(n) for o in ((LW-o_[1], LW-o_[0], o_[2], o_[3]) for o_ in FEN)] if False else [(i*LW+o[0], i*LW+o[1], o[2], o[3]) for i in range(n) for o in FEN]
        for i in range(n):
            c = pal[(i*2+e) % 6]; oo = [(o[0], o[1], o[2], o[3]) for o in FEN]; b.push(i*LW, 0, z); b.wall(LW, FH, c, 'plaster_t', .25, oo, cap=False); [window(b, *o, 'p_brown', False, 'concrete', False, None, 2) for o in oo]
            if R_.random() < .55: linge(b, .2, 2.9, .42, 2.0) if False else (b.box(.6, 2.4, 0, .75, .72, .80, 'concrete'), [b.box(u-.012, u+.012, .72, .74, .8, 1.55, 'rouille') for u in np.arange(.62, 2.41, .15)], b.tube([(.6, .73, 1.55), (2.4, .73, 1.55)], .02, 'rouille', 6), linge(b, .65, 2.35, .6, 1.95))
            if R_.random() < .3: parabole(b, 3.6, .2, 1.4)
            b.pop()
        b.pop()
        for sd in (0, 1): b.push(*((-.1, 0, 0, 90) if sd == 0 else (L+.1, LD, 0, -90))); b.push(0, 0, z); b.wall(LD, FH, 'en_ardoise' if e % 2 else 'en_brique', 'plaster_t', .25, (), cap=False); b.pop(); b.pop()
        b.box(0, L, -CO, LD-.25, z-.14, z+.004, 'concrete', 0, '', 'sidewalk') if e else b.face([(0, -CO, z+.004), (L, -CO, z+.004), (L, LD-.25, z+.004), (0, LD-.25, z+.004)], 'sidewalk')
        for i in range(n):
            kk = (spec.get((e, i)) if isinstance(spec, dict) else None); kk = R_.choice((0, 1, 2, 3, 4, 6, 7, 1, 4)) if kk is None else kk; M = b.M @ Matrix.Translation((i*LW, 0, z)); p = put(LOG[kk], '12_logements', 0, 0); p.matrix_world = M
            if kk == 5: q = M @ Vector((4.6, 2.9, 0)); blip('illegal', 'Labo de Quai Rouille', q.x, q.y, q.z+.05)
            b.box(i*LW-.12, i*LW+.12, -CO, -CO+.24, z, z+FH-.14, 'concrete')
            if e: b.tube([(i*LW, -CO+.05, z+1.05), ((i+1)*LW, -CO+.05, z+1.05)], .03, 'rouille', 6); [b.box(u-.011, u+.011, -CO+.03, -CO+.06, z, z+1.05, 'rouille') for u in np.arange(i*LW+.2, (i+1)*LW, .14)]
            if e and R_.random() < .4: linge(b, i*LW+2.4, i*LW+6.6, -CO+.3, z+2.2)
            if R_.random() < .4: b.push(i*LW+R_.uniform(3, 6), -.35, z); R_.choice([lambda b: plant(b, .8), lambda b: sacpoubelle(b), lambda b: chair(b), lambda b: velo_(b)])(b); b.pop()
            b.box(i*LW+3.2, i*LW+4.1, -.02, .02, z+FH-.5, z+FH-.42, 'lamp_a')
        b.box(L-.12, L+.12, -CO, -CO+.24, z, z+FH-.14, 'concrete')
    H = Z+ne*FH; b.box(-.3, L+.3, -CO-.3, LD+.3, H-.14, H+.12, 'concrete', .02, '', 'gravel'); [b.push(L*t, LD/2, H+.12) and (watertank(b) if i % 2 else hvac(b), b.pop()) for i, t in enumerate((.2, .5, .8))]
    for X_ in (-3.4, L+.0): # tours d'escalier
        b.push(X_, -CO-.0, 0); w = 3.4; [b.box(p, p+.2, q, q+.2, 0, H+2.4, 'en_brique') for p in (0, w-.2) for q in (-.0, 5.6)]; b.box(-.1, w+.1, -.1, 5.9, H+2.4, H+2.55, 'concrete')
        for e in range(ne):
            z = Z+e*FH; e < ne-1 and escalier(b, w, 6, z, FH, 'x'); e and b.box(0, w, 0, 1.52, z-.14, z, 'concrete'); side = 0 if X_ > 0 else w; [b.box(o-.012 if s_ else o-.012, o+.012, 5.72, 5.76, z, z+FH, 'rouille') for s_ in (0,) for o in np.arange(.3, w-.2, .16)]; [b.box((w-.06 if X_ > 0 else 0), (w if X_ > 0 else .06), q, q+.03, z+.0, z+1.1, 'rouille') for q in np.arange(.3, 5.6, .16)]; b.box(.2, w-.2, .0, .04, z, z+1.05, 'grille' if 'grille' in D else 'metal') if e else None
        b.pop()
    b.pop(); b.push(0, LD, 0, 0); b.pop(); b.pop(); b.build(); print(nom, 'ok', flush=True)
def velo_(b): [b.grid([[((.30+r*math.cos(q))*math.cos(t)+s*.5, r*math.sin(q), .32+(.30+r*math.cos(q))*math.sin(t)) for t in np.linspace(0, TAU, 20)] for q in np.linspace(0, TAU, 5)] if (r := .018) else [], 'rubber', True) for s in (1, -1)]; [b.tube([p, q], .016, 'bleu_v', 6) for p, q in (((-.5, 0, .32), (-.12, 0, .35)), ((-.12, 0, .35), (.38, 0, .75)), ((-.12, 0, .35), (-.25, 0, .82)), ((-.25, 0, .72), (.38, 0, .78)), ((.5, 0, .32), (.36, 0, .95)))]; b.box(-.36, -.14, -.05, .05, .82, .88, 'cuir_black' if 'cuir_black' in D else 'p_black', .02); b.tube([(.34, -.25, .97), (.36, 0, .95), (.34, .25, .97)], .012, 'chrome', 6)
# ------------------------------------------------ vie de quartier
def epicerie(nom, enseigne, x, y, a, mur, awn, tint='p_red'):
    L, W, H = 11., 9., 3.6; b = MB(nom, C['05_immeubles']); b.push(x, y, 0, a); b.box(-L/2-.3, L/2+.3, -W-.3, 2.2, 0, Z, 'sidewalk'); b.push(-L/2, 0, Z); shopfront(b, L, H, enseigne, tint, L*.5, awn, False, wallm=mur); glassdoor(b, L*.5-.56, 1.12, 2.18, 92, tint)
    for (px, py, aa, l) in ((L, 0, -90, W), (L, -W, 180, L), (0, -W, 90, W)): b.push(px, py, 0, aa); b.wall(l, H, mur, 'plaster_t', .3, (), cap=False); b.pop()
    b.face([(.3, -W+.3, .01), (L-.3, -W+.3, .01), (L-.3, -.2, .01), (.3, -.2, .01)], 'lino_old' if 'lino_old' in D else 'tile'); b.face([(.3, -.2, H-.2), (L-.3, -.2, H-.2), (L-.3, -W+.3, H-.2), (.3, -W+.3, H-.2)], 'ceiling'); b.box(0, L, -W, 0, H, H+.15, 'concrete', 0, '', 'gravel'); [b.box(x_-.6, x_+.6, y_-.1, y_+.1, H-.24, H-.2, 'lamp_c') for x_ in (2.8, 8.2) for y_ in (-2.5, -6)]
    b.push(3.4, -4.4, 0, 90); gondola(b, 3.6); b.pop(); b.push(5.6, -5.2, 0, 90); gondola(b, 3.6); b.pop(); b.push(6.8, -W+.75, 0, 180); cooler(b, 4.8); b.pop(); b.push(9.2, -2.2, 0, -90); checkout(b); b.pop(); b.push(1.0, -W+1.0, 0, 90); distributeur(b); b.pop(); P(b, 10.2, -5.8, -90, shelf, 1.4, 2.); P(b, .75, -5, 90, shelf, 1.4, 2.)
    for i in range(5): b.push(1.0+i*.85, .9, 0); b.box(-.38, .38, -.3, .3, .35, .62, 'wood', .01); [ball(b, R_.uniform(-.28, .28), R_.uniform(-.2, .2), .64, .055, ('orange_v', 'rouge_v', 'vert_v', 'jaune_v', 'rouge_v')[i], 6) for _ in range(16)]; [b.box(sx-.03, sx+.03, -.25, .25, 0, .35, 'wood') for sx in (-.3, .3)]; b.pop()
    b.pop(); q = b.M @ Vector((0, -2.0, Z)); b.pop(); b.build(); blip('commerce', enseigne.title(), q.x, q.y, Z)
def basket(b): # terrain 26 x 15
    b.face([(-13, -7.5, .02), (13, -7.5, .02), (13, 7.5, .02), (-13, 7.5, .02)], 'en_ciel' if QUI == 'quai' else 'en_brique'); Lg = lambda x0, x1, y0, y1: b.face([(x0, y0, .026), (x1, y0, .026), (x1, y1, .026), (x0, y1, .026)], 'paint_line'); [Lg(-12.5, 12.5, y-.04, y+.04) for y in (-7.1, 7.1)]; [Lg(x-.04, x+.04, -7.1, 7.1) for x in (-12.5, 0, 12.5)]; [[Lg(s*8.2-.04, s*8.2+.04, -2, 2)]+[Lg(*sorted((s*8.2, s*12.5)), y-.04, y+.04) for y in (-2, 2)] for s in (1, -1)]
    [b.face([(1.8*math.cos(t), 1.8*math.sin(t), .026), (1.88*math.cos(t), 1.88*math.sin(t), .026), (1.88*math.cos(t+.27), 1.88*math.sin(t+.27), .026), (1.8*math.cos(t+.27), 1.8*math.sin(t+.27), .026)], 'paint_line') for t in np.arange(0, 6.28, .26)]
    for s in (1, -1): b.tube([(s*13.4, 0, 0), (s*13.4, 0, 3.0), (s*12.3, 0, 3.3)], .08, 'p_black', 8); b.box(*sorted((s*12.25, s*12.3)), -.9, .9, 2.9, 3.95, 'p_white', .01); b.box(*sorted((s*12.24, s*12.245)), -.3, .3, 3.05, 3.5, 'rouge_v'); b.tube([(s*12.02+.23*math.cos(t), .23*math.sin(t), 3.05) for t in np.linspace(0, TAU, 17)], .012, 'orange_v', 6)
    cloture(b, [(-14.5, -9), (14.5, -9), (14.5, 9), (2, 9)], 3.2, 'p_gray', 3., True); cloture(b, [(-2, 9), (-14.5, 9), (-14.5, -9)], 3.2, 'p_gray', 3., True)
def potager(b):
    for i in range(3):
        for j in range(3):
            b.push(i*3.2-3.2, j*2.2-2.2); b.box(-1.2, 1.2, -.6, .6, 0, .35, 'wood', .02); b.face([(-1.12, -.52, .36), (1.12, -.52, .36), (1.12, .52, .36), (-1.12, .52, .36)], 'dirt'); [b.soft(x-.13, x+.13, y-.13, y+.13, .34, .34+R_.uniform(.18, .4), R_.choice(['leaf', 'leaf2']), .9, 6) for x in (-.9, -.45, 0, .45, .9) for y in (-.25, .25)]; [ball(b, R_.uniform(-1, 1), R_.uniform(-.4, .4), .55, .05, ('rouge_v', 'orange_v', 'jaune_v')[j], 6) for _ in range(6)]; b.pop()
    cloture(b, [(-6, -4.4), (6, -4.4), (6, 4.4), (-6, 4.4), (-6, 1)], 1.1, 'wood', 2.); b.box(4.2, 5.8, 2.6, 4.2, 0, 2.1, 'bois_c'); b.box(4.0, 6.0, 2.4, 4.4, 2.1, 2.2, 'tole'); b.push(-4.8, 3.4); bench(b); b.pop(); O3(b, 'compost_bags', -4.6, -3.3, 0, 0)
def jeux(b): b.cyl(0, 0, 0, .03, 7, 'en_jaune', 32); [b.tube([(x, y, 0), (x, y, 3)], .05, 'rouge_v', 8) for x in (-1, 1) for y in (-1, 1)]; b.box(-1.05, 1.05, -1.05, 1.05, 1.5, 1.58, 'bleu_v'); b.grid([[(1+t*2.6, y, 1.58-1.45*t**1.1+.0) for y in (-.35, .35)] for t in np.linspace(0, 1, 9)], 'jaune_v', True); b.grid([[(x, -1.3*(1-abs(x)/1.3)**0*0-(1.15 if q else -1.15), 3) for x in (-1.15, 1.15)] for q in (0, 1)], 'vert_v'); [b.tube([(-1.05-i*.18, s*.4, 1.4-i*.3), (-1.05-i*.18, -s*.4, 1.4-i*.3)], .025, 'metal', 6) for i in range(5) for s in (1,)]; b.push(-4.2, 0); [b.tube([(s*1.5, -.8, 0), (s*1.5, 0, 2.3), (s*1.5, .8, 0)], .04, 'vert_v', 7) for s in (1, -1)]; b.tube([(-1.5, 0, 2.3), (1.5, 0, 2.3)], .04, 'vert_v', 7); [([b.tube([(x+q, 0, 2.3), (x+q, 0, .5)], .008, 'metal', 4) for q in (-.2, .2)], b.box(x-.22, x+.22, -.1, .1, .46, .5, 'rubber')) for x in (-.7, .7)]; b.pop()
def deal(b): [chair(b)]; b.push(.9, .1); feu_bidon(b); b.pop(); b.push(1.8, -.1, 0, 120); chair(b); b.pop(); b.push(.4, -1.2); b.box(-.35, .35, -.25, .25, 0, .45, 'plastic_k', .02); sachets(b, 0, 0, .45, 6); liasses(b, .16, .1, .45, 4); b.pop()
def mural(b, L, H, cols):
    r = random.Random(L); [b.face([(x, .02+i*.002, z), (x+w, .02+i*.002, z+dz), (x+w*.8, .02+i*.002, z+h+dz), (x-.1, .02+i*.002, z+h)][::-1], r.choice(cols)) for i, (x, w, z, h, dz) in enumerate((r.uniform(.3, L-3.2), r.uniform(1.4, 2.9), r.uniform(.3, H-2.2), r.uniform(.8, 1.9), r.uniform(-.3, .3)) for _ in range(16))]; b.push(L/2, .07, H*.5, 180); b.text({'briques': 'LES BRIQUES', 'quai': 'QUAI ROUILLE'}[QUI], 0, 0, 0, H*.21, 'p_white', .03); b.pop()
AB = [mk('arbre_q%d' % i, tree, T, i+31, h, n, l) for i, (h, n, l) in enumerate(((7.4, 2600, 'leaf'), (5.6, 1900, 'leaf2')))]
bc = mk('banc', bench, U); pb = maille('metal_trash_can_0'); sl = mk('lampadaire', streetlight, U); fb = mk('feu_bidon', feu_bidon, U); dp = mk('benne', dumpster, U); dl = mk('point_vente', deal, U)
if QUI == 'briques':
    for i, (n, x, y, a, sp) in enumerate((('Tour_A', -405, 60, 0, {(0, 0, 1): 5, (6, 2, 0): 5}), ('Tour_B', -285, 70, 90, {(3, 1, 1): 5}), ('Tour_C', -415, 155, 90, {(0, 2, 1): 5}), ('Tour_D', -290, 158, 0, {(8, 1, 1): 5}))): tour_brique(n, x, y, a, 9 if i % 2 == 0 else 7, sp); f = math.radians(a); blip('logement', n.replace('_', ' ')+' (45 logements)' if i % 2 == 0 else n.replace('_', ' ')+' (35 logements)', x-1.9*math.cos(f)+10.6*math.sin(f), y-1.9*math.sin(f)-10.6*math.cos(f), Z)
    b = MB('allees', C['01_rues']); [b.box(*q, 0, Z-.02, 'sidewalk') for q in ((-440, -225, 108, 113), (-352, -346, 14, 190), (-405, -352, 40, 44), (-352, -300, 68, 72), (-412, -400, 44, 50))]; b.face([(-345, 118, .03), (-318, 118, .03), (-318, 142, .03), (-345, 142, .03)], 'asphalt'); [b.face([(-458, 12, .02), (-428, 12, .02), (-428, 40, .02), (-458, 40, .02)], 'asphalt')]; [b.face([(-456+i*2.8, 30, .03), (-455.9+i*2.8, 30, .03), (-455.9+i*2.8, 35, .03), (-456+i*2.8, 35, .03)], 'paint_line') for i in range(10)]; b.build()
    b = MB('terrain_basket', C['01_rues']); b.push(-377, 88, 0, 0); basket(b); b.pop(); b.build(); b = MB('jardin_partage', C['01_rues']); b.push(-330, 40, .02); potager(b); b.pop(); b.build(); b = MB('aire_jeux', C['01_rues']); b.push(-330, 92, .02); jeux(b); b.pop(); b.build()
    epicerie('epicerie_briques', 'ÉPICERIE DU BLOC', -250, 17, 180, 'brick_dark', 'fab_g', 'p_green'); epicerie('laverie_briques', 'SNACK ET TABAC', -232, 17, 180, 'brick_tan', 'fab_r')
    b = MB('fresque', C['05_immeubles']); b.push(-365, 14, 0, 180); b.wall(16, 3.2, 'brick_dark', 'brick_dark', .3); mural(b, 16, 3.2, ['rouge_v', 'bleu_v', 'jaune_v', 'orange_v', 'vert_v', 'c_nuit' if 'c_nuit' in D else 'p_black']); b.pop(); b.build()
    for x, y in ((-425, 90), (-440, 115), (-385, 120), (-360, 130), (-340, 60), (-310, 45), (-265, 40), (-250, 95), (-255, 130), (-320, 180), (-360, 175), (-390, 180), (-430, 20), (-395, 25), (-300, 25), (-310, 110), (-235, 60), (-230, 160)): put(AB[int(x) % 2], T, x, y, x*7, R_.uniform(.8, 1.25), 0)
    for x, y, a in ((-354, 60, 90), (-354, 80, 90), (-344, 100, -90), (-320, 99, 180), (-338, 92, 90), (-395, 114.5, 180)): put(bc, U, x, y, a)
    for x, y, a in ((-392, 47, 30), (-272, 85, 200), (-402, 140, 100), (-341, 115, 0)): put(dl, U, x, y, a, 1., .03); blip('illegal', 'Point de deal', x, y, .05)
    for x, y in ((-356, 30), (-356, 100), (-356, 150), (-300, 74), (-380, 38), (-260, 115), (-420, 115)): put(sl, U, x, y, 90, 1., 0)
    for x, y in ((-425, 45), (-300, 150), (-270, 50)): put(dp, U, x, y, 0, 1., 0)
    for n, x, y, a in (('lowrider_santana', -452, 32.5, 90), ('berline_kerion', -443.6, 32.5, 90), ('muscle_dakar69', -438, 32.5, -90), ('citadine_luma', -432.5, 32.5, 90), ('fourgonnette_artisan', -340, 122, 0), ('velo_ville', -334, 100, 40), ('police_banalisee', -355, 7.5 if 0 else -8, 180)): garer(n, x, y, a, .05)
    pied([-349, 20], [-349, 185], [-347.5, 185], [-347.5, 20]); pied([-435, 110], [-235, 110], [-235, 111.5], [-435, 111.5]); blip('nature', 'Jardin partagé', -330, 34, .1); blip('loisir', 'Terrain de basket', -377, 88, .1)
    fini('q2', dict(nom='Les Briques', p=[-345, 105]))
else:
    for i, (n, x, y, a, sp) in enumerate((('Barre_Nord', 350, -52, 0, {(2, 1): 5, (0, 4): 5}), ('Barre_Est', 446, -112, -90, {(4, 3): 5}), ('Barre_Sud', 352, -190, 180, {(0, 1): 5, (5, 5): 5}))): barre(n, x, y, a, 7 if i != 1 else 6, 6 if i % 2 == 0 else 7, sp); blip('logement', n.replace('_', ' ')+(' (42 logements)'), x+(-3 if i == 1 else 0), y+(-3 if i == 0 else 3 if i == 2 else 0), Z)
    b = MB('cour', C['01_rues']); b.box(262, 432, -178, -66, -.05, .04, 'pave'); b.face([(262, -62, .045), (300, -62, .045), (300, -20, .045), (262, -20, .045)], 'asphalt'); b.build()
    b = MB('terrain_quai', C['01_rues']); b.push(300, -122, .05, 90); basket(b); b.pop(); b.build(); b = MB('jardin_quai', C['01_rues']); b.push(395, -92, .05); potager(b); b.pop(); b.build(); b = MB('jeux_quai', C['01_rues']); b.push(395, -140, .05); jeux(b); b.pop(); b.build()
    epicerie('epicerie_quai', 'BAZAR DU QUAI', 262, -205, 0, 'en_menthe', 'fab_y', 'p_blue'); epicerie('friture_quai', 'FRITURE CHEZ MOMO', 275.5, -205, 0, 'en_rose', 'fab_b', 'p_brown')
    b = MB('fresque', C['05_immeubles']); b.push(330, -75, .04, 180); b.wall(18, 3.4, 'concrete_d', 'concrete_d', .3); mural(b, 18, 3.4, ['en_peche', 'en_menthe', 'en_ciel', 'en_jaune', 'rouge_v', 'bleu_v']); b.pop(); b.build()
    def conteneur(b, c): b.box(-3, 3, -1.2, 1.2, .05, 2.6, c, .02); [b.box(x, x+.08, s*1.2-.03, s*1.2+.03, .15, 2.5, c) for x in np.arange(-2.85, 2.9, .24) for s in (1, -1)]; [b.box(3., 3.04, y-.02, y+.02, .2, 2.45, 'metal') for y in (-.5, -.15, .15, .5)]
    CT = [mk('conteneur_%d' % i, conteneur, U, c) for i, c in enumerate(('rouille', 'en_ardoise', 'orange_v'))]; [put(CT[i % 3], U, x, y, a, 1., z) for i, (x, y, a, z) in enumerate(((330, -100, 10, .04), (330, -100, 14, 2.65), (338, -106, 80, .04), (372, -165, 0, .04), (380, -165, 4, .04), (290, -160, 90, .04)))]
    b = MB('hangar_vente', C['05_immeubles']); b.push(352, -118, .04, 0); W_, H_ = 14, 4.2 # marché couvert de fortune
    [b.box(x-.08, x+.08, y-.08, y+.08, 0, H_-(.8 if y > 0 else 0), 'rouille') for x in (-7, -2.3, 2.3, 7) for y in (-4.5, 4.5)]; b.face([(-7.6, -5.2, H_+.05), (7.6, -5.2, H_+.05), (7.6, 5.2, H_-.75), (-7.6, 5.2, H_-.75)], 'tole'); [b.push(x, 0, 0) and (table(b, 1.8, .8, .78, 'metal'), (sachets, liasses, lambda b, x, y, z: paquets(b, x-.3, y-.1, z))[i](b, 0, 0, .785), balance(b, .6, .1, .785) if i == 0 else None, chair(b) if False else None, b.pop()) for i, x in enumerate((-4.6, 0, 4.6))]; [b.push(x, 1.3, 0, 180) and (chair(b), b.pop()) for x in (-4.6, 0, 4.6)]; [paquets(b, x, 3.2, 0, 4, 3, 6) for x in (-6, 2)]; [b.box(x-.4, x+.4, -.1, .1, 3.2, 3.26, 'lamp_a') for x in (-4.6, 0, 4.6)]; b.pop(); b.build(); blip('illegal', 'Marché noir du quai', 352, -121, .05)
    for x, y in ((285, -75), (310, -82), (370, -80), (410, -78), (420, -120), (375, -125), (318, -150), (345, -160), (410, -168), (278, -100), (278, -145)): put(AB[int(x) % 2], T, x, y, x*7, R_.uniform(.75, 1.1), 0)
    for x, y, a in ((365, -88, 0), (322, -128, 90), (395, -152, 180), (380, -100, 90)): put(bc, U, x, y, a, 1., .04)
    for x, y, a in ((312, -96, 40), (425, -150, 250), (300, -172, 90)): put(dl, U, x, y, a, 1., .04); blip('illegal', 'Point de deal', x, y, .05)
    for x, y in ((290, -70), (340, -84), (400, -112), (330, -165), (420, -70)): put(sl, U, x, y, 0, 1., 0)
    for x, y in ((305, -66), (430, -165), (268, -190)): put(dp, U, x, y, 0, 1., .04)
    for n, x, y, a in (('retro_perla', 268, -27, 90), ('drift_kaze', 274, -27, 90), ('pickup_corral_xl', 280, -28, -90), ('camion_plateau', 290, -30, 90), ('moto_classique', 297, -28, 70), ('chopper_desperado', 298.5, -28, 70), ('break_tarn', 268, -50, -90), ('camion_glaces', 370, -108, 160)): garer(n, x, y, a, .05)
    pied([270, -70], [425, -70], [425, -72], [270, -72]); pied([285, -92], [285, -170], [425, -175], [425, -92]); blip('nature', 'Jardin du quai', 395, -98, .1); blip('loisir', 'Terrain du quai', 300, -122, .1)
    fini('q3', dict(nom='Quai Rouille', p=[350, -130]))
