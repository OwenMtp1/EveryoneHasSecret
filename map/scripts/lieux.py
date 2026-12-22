"""Les lieux visitables. Repère d'une pièce : x = vers la droite en entrant, y = profondeur, porte en (L/2, 0)."""
from deco import *
CIBLES, VUES, LAMPES = {}, {}, []
# lumière d'ambiance en W/m² selon le mur (évite les noirs bouchés)
FOND = dict(w_bar=.9, w_barber=1.3, w_tattoo=1.5, w_garage=1.3, w_boxe=1.7, w_hotel=1.9, w_diner=.6, w_disc=.6, w_laundry=.4, acier=3.)
def monde(b, p): return tuple(b.M @ Vector(p))
def cible(b, n, x, y, z=0): CIBLES[n] = monde(b, (x, y, z))
def vue(b, n, p, t, lens=19, ex=.9): VUES[n] = (monde(b, p), monde(b, t), lens, ex)
def rl(b, x, y, z, w, s=.3, col=(1, .78, .52), s2=None): LAMPES.append((monde(b, (x, y, z)), w, s, s2 or s, col, math.degrees(b.M.to_euler().z)))
CH, FR, NE = (1, .72, .42), (.90, 1, .93), (1, .95, .86)
def P(b, x, y, a, fn, *q, z=0, **k): b.push(x, y, z, a); fn(b, *q, **k); b.pop()
def crasse(b, p, q, w=.5):
    """dégradé sale au sol le long du mur p->q (la pièce est à gauche de p->q)"""
    v = Vector((q[0]-p[0], q[1]-p[1], 0)); L = v.length; v /= L; n = Vector((-v.y, v.x, 0)); k = L/2.2; b.face([(p[0], p[1], .013), (q[0], q[1], .013), (q[0]+n.x*w, q[1]+n.y*w, .013), (p[0]+n.x*w, p[1]+n.y*w, .013)], 'd_edge', [(0, 0), (k, 0), (k, 1), (0, 1)])
def taches(b, x0, x1, y0, y1, n=6):
    for i in range(n): b.flat(rng.uniform(x0, x1), rng.uniform(y0, y1), *[rng.uniform(.5, 1.5)]*2, .0085+i*.0004, rng.choice(['d_flaque', 'd_eraflure', 'd_eraflure']), rng.uniform(0, 360))
def piece(b, x0, x1, y0, y1, H, mur, sol, plaf, L=None, plinthe='wood', corn=None, z=.006, fond=True, n=6):
    b.face([(x0, y0-.3, z), (x1, y0-.3, z), (x1, y1, z), (x0, y1, z)], sol); b.face([(x0, y1, H), (x1, y1, H), (x1, y0, H), (x0, y0, H)], plaf)
    b.face([(x0, y1, 0), (x0, y0, 0), (x0, y0, H), (x0, y1, H)], mur); b.face([(x1, y0, 0), (x1, y1, 0), (x1, y1, H), (x1, y0, H)], mur); fond and b.face([(x1, y1, 0), (x0, y1, 0), (x0, y1, H), (x1, y1, H)], mur)
    if L is not None: [b.face([(q, y0, 0), (p, y0, 0), (p, y0, H+.5), (q, y0, H+.5)], mur) for p, q in ((0, x0), (x1, L)) if q-p > .05]
    b.box(x0, x0+.018, y0, y1, 0, .11, plinthe); b.box(x1-.018, x1, y0, y1, 0, .11, plinthe); fond and b.box(x0, x1, y1-.018, y1, 0, .11, plinthe)
    F = FOND.get(mur); F and rl(b, (x0+x1)/2, (y0+y1)/2, H-.4, F*(x1-x0)*(y1-y0), (x1-x0)*.7, (1, .84, .66), (y1-y0)*.7)
    if corn: [b.box(*q, H-.1, H, corn, .02) for q in ((x0, x0+.09, y0, y1), (x1-.09, x1, y0, y1), (x0, x1, y1-.09, y1))]
    crasse(b, (x0, y1), (x0, y0)); crasse(b, (x1, y0), (x1, y1)); fond and crasse(b, (x1, y1), (x0, y1)); crasse(b, (x0, y0), (x1, y0), .35); taches(b, x0+.6, x1-.6, y0+.6, y1-.6, n)
def vetement(b, x, y, z, mt, r=.27):
    """habit froissé jeté au sol"""
    q = [rng.uniform(0, TAU) for _ in range(6)]; N = 40; f = lambda t: r*(1+.28*math.sin(2*t+q[0])+.16*math.sin(3*t+q[1])+.08*math.sin(7*t+q[2])); b.grid([[(x+k*f(t)*C_(t)[0], y+k*f(t)*C_(t)[1], z+(1-k**3)*(.035+.028*math.sin(5*t+q[3]+k*7)+.022*math.sin(9*t+q[4]-k*11))+.003) for t in [TAU*i/N for i in range(N)]] for k in (1, .93, .82, .68, .52, .36, .2, .02)], mt, True, True)
def porte(b, txt=None, c='wood', w=.9): b.box(-w/2-.07, w/2+.07, -.05, 0, 0, 2.17, c, .01); b.box(-w/2, w/2, -.065, -.05, .01, 2.1, c, .004); [b.box(-w/2+.12, w/2-.12, -.072, -.065, p, q, c, .004) for p, q in ((.18, .92), (1.08, 1.95))]; b.cyl(w/2-.09, 1., -.12, -.065, .013, 'laiton', 8, axis='y'); ball(b, w/2-.09, -.13, 1., .03, 'laiton', 7); b.box(-w/2+.1, w/2-.1, -.074, -.066, .02, .16, 'laiton'); txt and (b.box(-.16, .16, -.08, -.072, 1.5, 1.62, 'laiton', .003), b.text(txt, 0, 1.56, -.083, .07, 'p_black', .003))
def comptoir(b, w, d=.6, h=1.05, face='wood', top='wood', pan=True, foot=True):
    b.box(-w/2, w/2, -d/2+.06, d/2, 0, h-.05, face, .008); b.box(-w/2-.04, w/2+.04, -d/2-.06, d/2+.02, h-.05, h, top, .014); n = max(2, round(w/.7)); pan and [b.box(-w/2+(i+.09)*w/n, -w/2+(i+.91)*w/n, -d/2+.045, -d/2+.06, .16, h-.16, face, .008) for i in range(n)]; b.box(-w/2, w/2, -d/2+.03, -d/2+.06, 0, .1, 'p_black')
    if foot: b.tube([(-w/2+.05, -d/2-.10, .2), (w/2-.05, -d/2-.10, .2)], .02, 'laiton', 8); [b.tube([(x, -d/2+.05, .2), (x, -d/2-.10, .2)], .012, 'laiton', 6) for x in np.linspace(-w/2+.2, w/2-.2, max(2, int(w/1.4)))]
def table_ronde(b, h=.75, r=.38, t='wood'): b.cyl(0, 0, h-.03, h, r, t, 28); b.cyl(0, 0, .03, h-.03, .035, 'p_black', 12); lathe(b, [(.24, 0), (.24, .015), (.06, .05)], 'p_black', 22)
# =============================================================== CAFÉ MIRADOR (diner)
def cafe(b, L):
    D, H = 11, 3.4; x0, x1 = .35, L-.35; piece(b, x0, x1, .3, D, H, 'w_diner', 'damier', 'plafond_use', L, 'p_black')
    for i, y in enumerate((2.55, 4.95, 7.35)):
        P(b, 1.1, y-.86, 180, banquette, 1.4); P(b, 1.1, y+.86, 0, banquette, 1.4); b.box(.42, 1.75, y-.36, y+.36, .73, .765, 'p_cream', .012); b.box(.41, 1.76, y-.37, y+.37, .735, .758, 'chrome', .004); b.cyl(1.05, y, 0, .73, .04, 'chrome', 14); lathe(b, [(.26, 0), (.25, .02), (.05, .05)], 'chrome', 22, 1.05, y)
        assiette(b, 1.25, y-.16, .765, i != 1); mug(b, .9, y+.2, .765); bottle(b, .52, y-.08, .765, .19, 'p_red', 0); bottle(b, .52, y+.02, .765, .19, 'p_yellow', 0); b.box(.5, .6, y+.1, y+.2, .765, .87, 'chrome', .008); verre(b, 1.45, y+.15, .765, 0, 'p_brown'); b.push(1.55, y+.12, .765, 70); b.box(-.1, .1, -.14, .14, 0, .004, 'papier'); b.pop()
        P(b, 1.1, y, 0, suspension, H, 1.75, 'p_red', .19); rl(b, 1.1, y, 1.72, 16); P(b, x0, y, 90, tablo, .6, .6, 1.95, (5, 1, 13)[i], 'chrome')
    cx = 5.55; P(b, cx, 5.6, -90, comptoir, 6.6, .62, 1.04, 'cuir_red', 'p_cream', True); b.box(cx-.385, cx-.37, 2.25, 8.95, .985, 1.045, 'chrome'); [b.box(cx-.268, cx-.255, 2.3, 8.9, z, z+.018, 'chrome') for z in (.2, .3, .8, .9)]
    for i in range(7): P(b, 4.85, 2.8+i*.93, 0, tabouret)
    for i, y in enumerate((3.2, 5.1, 7.0)): bottle(b, cx+.1, y+.4, 1.04, .19, 'p_red', 0); bottle(b, cx+.1, y+.48, 1.04, .19, 'p_yellow', 0); b.box(cx+.05, cx+.15, y+.55, y+.65, 1.04, 1.15, 'chrome', .008); (assiette if i % 2 == 0 else mug)(b, cx-.12, y, 1.04); P(b, cx, y+.45, 0, suspension, H, 2.05, 'p_cream', .2, 1); rl(b, cx, y+.45, 2., 18)
    P(b, cx, 2.6, -90, vitrine_gateaux, 1.04, .8); P(b, cx+.05, 8.6, 90, caisse, 1.04)
    # arrière-comptoir
    X = x1; b.box(X-.6, X, 2.4, 8.9, 0, .9, 'acier', .01); b.box(X-.62, X, 2.38, 8.92, .9, .93, 'chrome', .006); [b.box(X-.615, X-.6, 2.45+i*.65, 3.03+i*.65, .1, .85, 'acier', .008) for i in range(10)]; P(b, X-.3, 6., -90, expresso, .93); P(b, X-.3, 7.1, -90, caisse, .93)
    for z in (1.55, 1.95): b.box(X-.3, X, 2.5, 5.2, z, z+.03, 'chrome', .004); [mug(b, X-.15-(j % 2)*.09, 2.62+j*.115, z+.03, rng.choice(['ceramic', 'p_red', 'ceramic', 'p_cream'])) for j in range(22)]
    [lathe(b, [(0, 0), (.05, 0), (.055, .16), (.03, .2), (.035, .23)], 'glass', 14, X-.3, 3.+i*.17, .93) or b.cyl(X-.3, 3.+i*.17, .94, 1.05+.02*i, .047, 'p_brown', 14) for i in range(4)]; [b.box(X-.45, X-.1, 4.0+i*.42, 4.35+i*.42, .93, 1.13, 'chrome', .03) for i in range(3)]
    for i in range(3): P(b, X, 5.65+i*1.05, -90, tablo, .95, .95, 2.25, 2, 'p_black'); 
    rl(b, X-.5, 5.6, 2.9, 25, 3, NE, .2)
    # fond : passe-plat, juke-box, enseigne
    b.push(6.1, D); b.box(-1.0, 1.0, -.03, 0, 1.1, 1.95, 'chrome', .01); b.box(-.93, .93, -.034, -.03, 1.17, 1.88, 'cuir_tan'); b.box(-1., 1., -.3, 0, 1.08, 1.12, 'acier', .006); assiette(b, -.5, -.15, 1.12); assiette(b, .1, -.15, 1.12); [b.box(-.8+i*.24, -.66+i*.24, -.05, -.035, 1.62, 1.84, 'papier') for i in range(6)]; b.cyl(.7, 0, 1.12, 1.15, .05, 'laiton', 14) if False else None; b.pop(); rl(b, 6.1, D-.3, 1.85, 8, 1.4, CH, .1)
    P(b, 3.9, D, 0, porte, 'WC', 'p_red'); P(b, 2.35, D-.33, 0, jukebox); rl(b, 2.35, D-.75, 1.2, 7, .5, (1, .35, .3)); P(b, 2.35, D, 0, neon, 'MIRADOR', 2.55, .38, 'neon_p'); rl(b, 2.35, D-.4, 2.5, 6, 1.4, (1, .3, .55), .2); P(b, 5.0, D, 0, horloge, 2.55); P(b, 3.2, D, 0, sortie, 2.45)
    [P(b, 3.3, y, 0, ventilo, H) for y in (3.2, 7.6)]; rl(b, 3.3, 3.2, H-.55, 14); rl(b, 3.3, 7.6, H-.55, 14); P(b, .9, D-.5, 0, plant, 1.4); P(b, 7.1, 1., 0, poubelle); P(b, 7.55, .9, -90, extincteur); P(b, x0, 9.4, 90, tablo, .55, .55, 1.7, 6, 'wood'); P(b, x1, 1.6, -90, camera)
    cible(b, 'café : salle', 3.4, 5.5); vue(b, '20_cafe', (3.0, .75, 1.7), (3.9, 8.5, 1.05), 18, .75); vue(b, '21_cafe_comptoir', (2.4, 9.8, 1.65), (6.0, 3.8, 1.1), 20, .75)
# =============================================================== BAR LE PHARE
def bar(b, L):
    D, H = 14, 3.4; x0, x1 = .35, L-1.05; piece(b, x0, x1, .3, D, H, 'w_bar', 'plancher_use', 'platre_vieux', L, 'wood', 'wood', n=12)
    for y in np.arange(1.6, D, 2.3): b.box(x0, x1, y-.09, y+.09, H-.2, H, 'wood', .015)
    cx = 2.25; P(b, cx, 6.2, 90, comptoir, 7., .62, 1.1, 'wood', 'plancher_use'); [P(b, 3.05, 3.2+i*.95, 0, tabouret, 'cuir_brown') for i in range(7)]
    P(b, cx, 5., 90, tireuse, 1.1); P(b, cx, 8.4, 90, tireuse, 1.1); P(b, cx-.05, 6.7, -90, caisse, 1.1)
    for y in (3.4, 4.1, 5.9, 7.5, 9.): verre(b, cx+.15, y, 1.1, 0, 'v_ambre' if y < 7 else 'pizza'); b.cyl(cx+.15, y, 1.1, 1.103, .05, 'cuir_tan', 14)
    [lathe(b, [(0, .005), (.05, .003), (.08, .05), (.075, .05), (.05, .012), (0, .012)], 'wood_l', 16, cx+.12, y, 1.1) for y in (4.6, 7.9)]; [P(b, cx+.2, y, rng.uniform(0, 90), papiers, 0, 0, 0, 1, z=1.1) for y in (6.3,)]
    # mur de bouteilles rétroéclairé
    b.box(x0, x0+.5, 2.8, 9.6, 0, .95, 'wood', .01); b.box(x0, x0+.54, 2.76, 9.64, .95, .99, 'plancher_use', .01); b.box(x0, x0+.02, 2.9, 9.5, 1.05, 2.75, 'mirror')
    for i, z in enumerate((1.12, 1.52, 1.92)):
        b.box(x0, x0+.34-.05*i, 2.9, 9.5, z-.03, z, 'glass'); b.box(x0+.02, x0+.05, 2.92, 9.48, z-.045, z-.03, 'lampe_ch'); b.push(x0+.13, 0, 0, 0)
        y = 3.
        while y < 9.4:
            if rng.random() > .06: bottle(b, rng.uniform(-.01, .02), y, z, rng.uniform(.25, .33))
            if i < 2 and rng.random() > .25: bottle(b, .11, y+.04, z, rng.uniform(.25, .32))
            y += .095
        b.pop(); rl(b, x0+.35, 6.2, z+.33, 9, .1, CH, 6)
    [b.box(x0, x0+.4, y-.09, y+.09, .99, 2.85, 'wood', .015) for y in (2.85, 5.05, 7.35, 9.55)]; b.box(x0, x0+.45, 2.75, 9.65, 2.8, 3., 'wood', .03); P(b, x0+.47, 6.2, 90, neon, 'LE PHARE', 2.9-.0, .30, 'neon_c'); rl(b, x0+.9, 6.2, 2.85, 6, .2, (.3, .85, 1), 2.4)
    [verre(b, x0+.4, 3.1+i*.1, .99, 1) for i in range(12)]; [b.box(x0+.35, x0+.5, 5.4+i*.4, 5.7+i*.4, .99, 1.05, 'p_black', .01) for i in range(2)]
    for y in (3.6, 5.6, 7.6): P(b, cx+.1, y+.5, 0, suspension, H, 2.0, 'laiton', .17); rl(b, cx+.1, y+.5, 1.97, 11)
    # banquettes à droite
    for i, y in enumerate((2.3, 4.7, 7.1)):
        P(b, x1-.78, y-.85, 180, banquette, 1.4, 'cuir_black'); P(b, x1-.78, y+.85, 0, banquette, 1.4, 'cuir_black'); b.box(x1-1.4, x1-.08, y-.34, y+.34, .72, .76, 'plancher_use', .01); b.box(x1-.8, x1-.7, y-.05, y+.05, 0, .72, 'p_black'); [bottle(b, x1-rng.uniform(.4, 1.2), y+rng.uniform(-.2, .2), .76, .24, 'v_brun', 0) for _ in range(rng.randint(2, 4))]; verre(b, x1-.7, y+.2, .76, 0, 'v_ambre'); P(b, x1-.3, y, 0, lathe, [(0, 0), (.045, 0), (.05, .06), (.03, .07)], 'v_rouge', 14, z=.76); ball(b, x1-.3, y, .84, .012, 'lampe_ch', 5)
        P(b, x1, y, -90, tablo, .62, .62, 1.95, (6, 1, 5)[i], 'laiton'); P(b, x1-.8, y, 0, suspension, H, 1.8, 'p_green', .2); rl(b, x1-.8, y, 1.77, 11)
    # billard, fléchettes, bornes
    P(b, 5.1, 11.3, 0, billard); b.box(4.2, 6., 11.15, 11.45, 1.95, 2.12, 'p_green', .05); b.box(4.25, 5.95, 11.2, 11.4, 1.94, 1.95, 'lampe_ch'); [b.tube([(x, 11.3, 2.1), (x, 11.3, H)], .006, 'laiton', 5) for x in (4.4, 5.8)]; rl(b, 5.1, 11.3, 1.9, 40, 1.6, CH, .3)
    P(b, x1, 11.4, -90, flechettes); rl(b, x1-.6, 11.4, 2.8, 8); [P(b, 1.1+i*.85, D-.42, 0, arcade, c, k) for i, (c, k) in enumerate((('car_blue', 1), ('car_red', 7), ('car_black', 15)))]; rl(b, 1.9, D-1.1, 1.4, 9, 1.8, (.6, .35, 1), .4); P(b, 5.9, D, 0, porte, 'TOILETTES'); P(b, 5.9, D, 0, sortie, 2.42); P(b, 4.2, D, 0, neon, 'BIÈRES', 2.45, .28, 'neon_r', 'p_black'); rl(b, 4.2, D-.4, 2.4, 6, 1., (1, .25, .2), .2); P(b, x1-.35, D-.35, 0, poubelle)
    b.push(x0, 10.5, 0, 90); b.box(-.4, .4, -.05, 0, .9, 1.7, 'wood', .01); [b.tube([(-.3+i*.15, -.09, .25), (-.3+i*.15, -.06, 1.68)], .013, 'wood_l', 7, .006) for i in range(5)]; b.pop()
    P(b, x1-.5, 1.0+.0, -60, ampli); P(b, x1-.95, .85, 170, guitare, 'car_red') if False else None; [P(b, 4., y, 0, ventilo, H-.15) for y in (4., 8.)]; rl(b, 4., 4, H-.8, 7); rl(b, 4., 8, H-.8, 7); P(b, 1.0, 1.1, 0, plant, 1.2)
    cible(b, 'bar : comptoir', 4., 6); cible(b, 'bar : billard', 3., 12.); vue(b, '22_bar', (4.6, .8, 1.7), (2.9, 8.5, 1.35), 18, 1.5); vue(b, '23_bar_billard', (x1-.5, 8.7, 1.75), (3.5, 13., 1.05), 19, 1.6)
# =============================================================== BARBIER
def barbier(b, L):
    D, H = 9, 3.4; x0, x1 = 1.05, L-.35; piece(b, x0, x1, .3, D, H, 'w_barber', 'damier', 'platre_vieux', L, 'p_black', 'p_white')
    for i, y in enumerate((2.3, 4.2, 6.1)):
        P(b, x1, y, -90, coiffeuse, 1.45); P(b, x1-1.35, y, -90, fauteuil_barbier, ('cuir_red', 'cuir_black', 'cuir_red')[i]); rl(b, x1-.3, y, 2.15, 22, 1., CH, .1); P(b, x1-1.3, y, 0, suspension, H, 2.35, 'laiton', .16)
        b.cyl(x1-1.3, y, .012, .015, .75, 'v_brun', 32) if False else None; [b.soft(x1-1.5+rng.gauss(0, .3), x1-1.45+rng.gauss(0, .3)+.05, y-.4+rng.gauss(0, .2), y-.33+rng.gauss(0, .2)+.05, .008, .02, 'p_brown', 1, 4) for _ in range(7)]
    b.push(x0, 3.4, 0, 90)
    for i in range(4): x = -1.35+i*.9; b.soft(x-.36, x+.36, -.62, -.1, .38, .52, 'cuir_green', .3, 9); b.soft(x-.36, x+.36, -.18, -.04, .5, 1.02, 'cuir_green', .4, 9); [b.tube([(x+s*.39, -.08, 0), (x+s*.39, -.08, .72), (x+s*.39, -.6, .72), (x+s*.39, -.6, 0)], .014, 'chrome', 7) for s in (1, -1)]
    b.pop(); [P(b, x0, y, 90, tablo, w, w, z, k, f) for y, w, z, k, f in ((1.6, .7, 1.95, 12, 'laiton'), (2.7, .55, 2.0, 0, 'p_black'), (3.6, .7, 1.95, 13, 'laiton'), (4.7, .55, 2., 15, 'p_black'))]; P(b, x0, 6.1, 90, porteman, 1.); P(b, x0+.35, 7.2, 0, plant, 1.3)
    b.push(3.55, D); b.box(-.7, .7, -.5, 0, .0, .82, 'wood', .01); b.box(-.72, .72, -.52, 0, .82, .87, 'marbre_n', .008); lathe(b, [(.19, .0), (.2, .02), (.15, -.08), (0, -.1)], 'ceramic', 24, -.3, -.27, .87); b.tube([(-.3, -.05, .87), (-.3, -.05, 1.15), (-.3, -.2, 1.18), (-.3, -.24, 1.1)], .012, 'laiton'); [b.soft(.1+i*.0, .5, -.4, -.12, .87+i*.055, .94+i*.055, 'fab_w', .25, 6) for i in range(5)]; [(b.box(-.7, .7, -.22, 0, z, z+.03, 'wood', .005), bottles(b, -.68, .68, -.11, z+.03, .09)) for z in (1.45, 1.85)]; b.pop()
    P(b, x1-.6, D, 0, porte, 'PRIVÉ'); P(b, 3.55, D, 0, neon, 'BARBIER', 2.65, .34, 'neon_r'); rl(b, 3.55, D-.45, 2.6, 5, 1.2, (1, .3, .25), .2); P(b, 2.05, D, 0, horloge, 2.2); P(b, x0+.45, 1.0, 90, comptoir, 1., .5, 1.05, 'wood', 'marbre_n', True, False); P(b, x0+.45, 1.0, 90, caisse, 1.05); P(b, 3., 4.5, 0, ventilo, H); rl(b, 2.9, 4.5, H-.6, 26, .5); P(b, x1, 7.6, -90, radiateur, .9); P(b, x1, 7.6, -90, tablo, .6, .6, 1.75, 1, 'p_black')
    cible(b, 'barbier', 3., 4.); vue(b, '24_barbier', (1.75, .75, 1.7), (4.9, 6.6, 1.15), 19, .9)
# =============================================================== TATOUEUR
def tatoueur(b, L):
    D, H = 9, 3.4; x0, x1 = 1.05, L-.35; piece(b, x0, x1, .3, D, H, 'w_tattoo', 'plancher_use', 'platre_vieux', L, 'p_black', 'p_black')
    gaine(b, [(x0+.6, D-.1, H-.3), (x0+.6, 1.2, H-.3)], .15)
    for i, y in enumerate((4.0, 6.9)):
        P(b, x1-1.6, y, 90, table_tatouage); P(b, x1-2.4, y+1.0, 200, servante_encres); P(b, x1-1.9, y+.95, 160, lampe_bras); rl(b, x1-1.5, y+.35, 1.5, 9, .15, NE); P(b, x1-2.6, y+.1, 0, tabouret, 'cuir_black', .52); P(b, x1, y, -90, tablo, 1., 1., 1.85, 3, 'p_black'); P(b, x1, y+1.0, -90, tablo, .7, .7, 1.95, (0, 14)[i], 'laiton'); P(b, x1, y-.95, -90, tablo, .7, .7, 1.75, (13, 3)[i], 'p_red'); rl(b, x1-.5, y, 2.9, 12, 1.5, CH, .2)
    b.box(x1-3.4, x1-.0, 5.42, 5.5, 0, 1.25, 'p_black', .01); b.box(x1-3.4, x1, 5.43, 5.49, 1.25, 2.1, 'glass'); [b.box(x-.03, x+.03, 5.42, 5.5, 0, 2.15, 'p_black') for x in (x1-3.4, x1-1.7)]
    # accueil + murs de flashs
    P(b, 3.2, 2.25, 0, comptoir, 1.9, .6, 1.08, 'cuir_black', 'marbre_n', False, False); P(b, 3.2, 2.25, 180, caisse, 1.08); [papiers(b, 2.6, 2.2, 1.08, 3)]; P(b, 3.2, 1.98, 0, neon, 'ENCRE', .62, .30, 'neon_r'); rl(b, 3.2, 1.6, .6, 4, 1., (1, .2, .2), .2)
    for i in range(4):
        for j in range(3): P(b, x0, 3.2+i*.78, 90, poster, .7, .7, 1.05+j*.76, 3 if (i+j) % 3 else (14, 0, 13, 1)[i], 'p_black')
    rl(b, x0+.6, 4.4, 2.95, 18, 3., CH, .2); P(b, x0+.75, 7.6, 90, chesterfield, 1.9, 'cuir_red'); P(b, x0+1.9, 7.6, 90, table, .8, .5, .4, 'wood', 'p_black'); [papiers(b, x0+1.9, 7.6, .4, 5)]; b.box(x0+.2, x0+2.6, 6.5, 8.7, .009, .02, 'fab_k', .004)
    P(b, x0+2.9, D, 0, neon, 'TATTOO', 2.5, .42, 'neon_p'); rl(b, x0+2.9, D-.45, 2.4, 10, 1.6, (1, .25, .5), .2); P(b, x0+3., D, 0, porte, None, 'p_black'); P(b, 6.3, D, 0, coiffeuse, 1.5); rl(b, 6.3, D-.4, 2.1, 12, 1., CH, .1); P(b, 1.6, 1.0, 180, guitare, 'car_black'); P(b, x1-.45, 1.1, 0, plant, 1.4); b.push(x1, 1.9, 0, -90); shelf(b, .9, 2., .3, 4, 'p_black'); b.pop(); P(b, 4., 3.6, 0, ventilo, H); rl(b, 3.7, 3.4, H-.6, 12)
    b.push(4.9, D-.2); lathe(b, [(0, 0), (.09, .01), (.11, .09), (.10, .17), (.05, .23), (0, .24)], 'p_cream', 14, 0, 0, 1.2); [ball(b, s*.04, -.085, 1.32, .028, 'void', 6) for s in (-1, 1)]; b.box(-.2, .2, -.12, .2, 1.17, 1.2, 'wood', .005); b.pop()
    cible(b, 'tatoueur', 4.2, 4.6); vue(b, '25_tatoueur', (x0+.4, 1.3, 1.75), (6.1, 6.8, 1.1), 19, 1.35)
# =============================================================== LAVERIE
def laverie(b, L):
    D, H = 9.5, 3.4; x0, x1 = .35, L-1.05; piece(b, x0, x1, .3, D, H, 'w_laundry', 'lino_old', 'plafond_use', L, 'p_blue', n=10)
    k = ['fab_r', 'fab_b', 'fab_w', 'fab_y', 'fab_g']
    for i in range(9):
        y = 1.3+i*.72; P(b, x0+.36, y, 90, machine, 'p_white', .1, i == 5, k[i % 5]); P(b, x0+.36, y, 90, machine, 'p_cream', 1.04, i == 2, k[(i+2) % 5])
    b.box(x0, x0+.72, .92, 7.45, 0, .1, 'p_black'); b.box(x0, x0+.74, .9, 7.47, 1.97, 2.45, 'p_blue', .02); b.push(x0+.745, 4.2, 0, 90); b.text('LAVAGE  4   ·   SÉCHAGE  2', 0, 2.21, -.01, .24, 'sign_w', .01); b.pop()
    for i in range(6): y = 2.9+i*.72; P(b, 4.05, y, -90, machine, 'p_blue', .1, i == 3, k[(i*2) % 5]); P(b, 4.75, y, 90, machine, 'p_blue', .1, False, k[(i*2+1) % 5])
    b.box(3.7, 5.1, 2.5, 6.9, 0, .1, 'p_black'); b.box(3.66, 5.14, 2.5, 6.9, 1.02, 1.06, 'p_cream', .01); [pile_linge(b, 4.0+(i % 2)*.7, 2.9+i*.62, 1.06, rng.randint(2, 7)) for i in range(6)]; [lathe(b, [(0, 0), (.06, 0), (.06, .2), (.03, .24), (.03, .28)], c, 12, 4.4, y, 1.06) for y, c in ((3.3, 'p_blue'), (4.6, 'p_yellow'), (6.3, 'p_red'))]
    P(b, x1-.4, 8.1, -90, distributeur, 'p_blue'); P(b, x1-.4, 7.05, -90, distributeur, 'p_red'); rl(b, x1-1.2, 7.6, 1.3, 9, .6, (.8, .92, 1), 1.2)
    b.push(x1, 3.4, 0, -90); [(b.soft(x-.25, x+.25, -.62, -.14, .40, .47, 'v_rouge' if i % 2 else 'p_yellow', .3, 7), b.soft(x-.25, x+.25, -.18, -.1, .5, .92, 'v_rouge' if i % 2 else 'p_yellow', .4, 7)) for i, x in enumerate((-1.2, -.6, 0, .6, 1.2))]; b.box(-1.5, 1.5, -.4, -.34, .34, .40, 'acier'); [b.box(x-.03, x+.03, -.6, -.14, 0, .36, 'acier') for x in (-1.1, 0, 1.1)]; b.pop()
    [P(b, x1, y, -90, poster, .55, .55, z, c, None, t) for y, z, c, t in ((2.2, 1.75, 4, 3), (2.9, 1.95, 1, -2), (3.6, 1.7, 0, 1), (4.3, 1.95, 7, -3), (4.95, 1.7, 11, 2))]; P(b, x1-.3, 5.7, -90, lambda b: (b.box(-.3, .3, -.2, .25, 0, 1.4, 'p_gray', .02), b.text('MONNAIE', 0, 1.25, -.21, .1, 'p_yellow', .006), b.box(-.1, .1, -.21, -.2, .8, 1.0, 'p_black'), b.box(-.12, .12, -.22, -.2, .45, .6, 'chrome', .01)))
    P(b, 3.1, 7.9, 20, panier, 'p_blue'); P(b, 3.0, 3.3, 0, panier, 'p_yellow'); P(b, 6., 6.2, 0, panier, 'p_red'); P(b, 6.7, .9, 0, poubelle); P(b, 2.6, D, 0, porte, 'PRIVÉ', 'p_blue'); P(b, 4.7, D, 0, tablo, .9, .9, 1.8, 11, 'wood'); P(b, 2.6, D, 0, sortie); P(b, 6., D, 0, horloge, 2.4, .2); P(b, 1.2, D-.35, 0, plant, 1.)
    tuyau(b, [(x0+.15, .6, 2.75), (x0+.15, D-.2, 2.75)]); tuyau(b, [(x0+.27, .6, 2.85), (x0+.27, D-.2, 2.85)], .02, 'acier'); gaine(b, [(4.4, D-.05, H-.35), (4.4, 1.2, H-.35)], .19)
    for i, (x, y) in enumerate(((2.3, 2.4), (2.3, 5.), (2.3, 7.6), (6.1, 2.4), (6.1, 5.), (6.1, 7.6))): b.box(x-.09, x+.09, y-.65, y+.65, H-.09, H-.02, 'p_white', .01); b.box(x-.06, x+.06, y-.62, y+.62, H-.10, H-.085, 'lamp_c' if i != 4 else 'papier'); i != 4 and rl(b, x, y, H-.13, 26, .15, FR, 1.2)
    b.flat(2.4, 5.2, 1.7, 1.2, .012, 'd_flaque')
    cible(b, 'laverie', 2.4, 4.4); vue(b, '26_laverie', (x1-.6, 1.55, 1.75), (1.9, 6.3, 1.0), 19, .55)
# =============================================================== GARAGE
def garage(b, L):
    D, H = 13, 3.75; x0, x1 = .35, L-1.05; piece(b, x0, x1, .3, D, H, 'w_garage', 'beton_huile', 'tole', L, 'p_black', n=16)
    [b.box(x0, x1, y-.08, y+.08, H-.28, H, 'rouille', .01) for y in np.arange(1.5, D, 2.4)]; P(b, 3.0, 5.1, 0, pont, 1.75); b.push(3.0, 5.1, 1.62, 90); car(b, 'car_red'); b.pop(); b.push(6.55, 9.6, .006, 82); car(b, 'car_black', 'suv'); b.pop()
    P(b, 3.0, D, 0, etabli, 3.6); rl(b, 3.0, D-.6, 2.4, 16, 2.4, NE, .1); b.box(1.8, 4.2, D-.75, D-.6, 2.45, 2.52, 'p_white', .01); b.box(1.85, 4.15, D-.74, D-.61, 2.435, 2.45, 'lamp_c'); [P(b, *q) for q in ((x1-.3, 3.6, -90, servante), (x1-.3, 4.6, -90, servante, 'p_blue', .75, .8), (.95, 8.6, 90, servante, 'p_red', .9, 1.05))]
    [P(b, x, y, 0, pneus, n) for x, y, n in ((.95, 10.6, 5), (.95, 11.4, 3), (1.6, 11.0, 4), (x1-.55, 1.2, 4), (x1-1.3, 1.1, 2))]; [P(b, x, y, 0, bidon, c) for x, y, c in ((.8, 1.2, 'p_blue'), (1.45, 1.05, 'p_red'), (.85, 1.85, 'rouille'))]; P(b, 5.7, 4.9, 25, moteur); P(b, 6.9, 6.3, -60, compresseur)
    b.push(x1, 7.2, 0, -90); [(b.box(-1., 1., -.42, 0, z, z+.04, 'acier'), ) for z in (.3, .95, 1.6, 2.2)]; [b.box(x-.03, x+.03, y-.03, y+.03, 0, 2.4, 'acier') for x in (-.97, .97) for y in (-.39, -.03)]; [P(b, -.7+i*.47, -.2, rng.uniform(-8, 8), carton, .4, .33, rng.uniform(.22, .38), rng.random() < .3, z=z) for z in (.34, .99, 1.64) for i in range(4) if rng.random() < .8]; b.pop()
    P(b, x0, 6.6, 90, tablo, .9, .9, 2.1, 7, 'p_black'); P(b, x0, 4.4, 90, poster, .8, .8, 2.2, 0, None, 2); P(b, x0, 2.9, 90, extincteur); P(b, x0, 7.7, 90, horloge, 2.6, .2); P(b, 6.6, D, 0, porte, 'BUREAU', 'p_blue'); P(b, 5.2, D, 0, neon, 'NITRO', 2.6, .4, 'neon_o'); rl(b, 5.2, D-.5, 2.5, 8, 1.4, (1, .5, .15), .2); P(b, 7.6, D, 0, tablo, .7, .7, 1.9, 13, 'wood')
    tuyau(b, [(x0+.1, .5, 3.1), (x0+.1, D-.1, 3.1)], .035, 'rouille'); gaine(b, [(x1-.5, .5, 3.2), (x1-.5, D-.1, 3.2)], .17)
    for x, y in ((3.0, 2.2), (3., 8.3), (6.2, 4.), (6.2, 8.8)): b.box(x-.65, x+.65, y-.1, y+.1, H-.42, H-.34, 'p_white', .01); b.box(x-.62, x+.62, y-.07, y+.07, H-.43, H-.42, 'lamp_c'); [b.tube([(x+u, y, H-.34), (x+u, y, H)], .004, 'acier', 4) for u in (-.5, .5)]; rl(b, x, y, H-.47, 38, 1.2, NE, .15)
    P(b, 3.0, 5.4, 0, lathe, [(0, .02), (.24, 0), (.27, .08), (.25, .08), (.22, .02)], 'p_black', 22); b.flat(3.1, 5.0, 2.2, 2.2, .011, 'd_oil'); b.flat(6.4, 9.8, 2., 2., .0115, 'd_oil', 40); b.tube([(2.3, 3.4, .02), (2.9, 3., .02), (4.1, 3.2, .02), (4.6, 4.2, .02), (5.4, 4.4, .02)], .012, 'p_yellow', 6)
    cible(b, 'garage', 4.9, 3.); cible(b, 'garage : établi', 4.4, 11.5); vue(b, '27_garage', (7.7, 1.6, 1.75), (2.3, 8.2, 1.35), 18, .55); vue(b, '28_garage_etabli', (5.1, 7.4, 1.7), (1.9, 12.6, 1.1), 20, .6)
def facade_garage(b, L, H, name, wallm):
    a, c, top = 1.2, L-3.1, 3.1; pd = (L-2.1, L-1.0); b.wall(L, H, wallm, 'w_garage', .3, [(a, c, 0, top), (*pd, 0, 2.2)], cap=False); [b.box(u-.09, u+.09, -.2, .03, 0, top, 'p_yellow', .01) for u in (a, c)]; b.box(a-.1, c+.1, -.45, -.05, top-.12, top+.35, 'shutter', .03); [b.box(a, c, -.16, -.13, top-.12-i*.13-.12, top-.12-i*.13, 'shutter', .01) for i in range(2)]
    b.push(pd[0]+.03, -.15, 0, -85); b.box(0, 1.04, -.025, .025, .01, 2.15, 'p_blue', .006); b.pop(); b.box(.2, L-.2, 0, .14, 3.25, 3.98, 'p_black', .02); b.push(L/2, .15, 0, 180); b.text(name, 0, 3.61, -.02, .5, 'neon_o', .04); b.pop()
    [b.box(u-.06, u+.06, .1, .22, 0, .9, 'p_yellow', .02) for u in (a-.25, c+.25)]; b.push(.6, .2, 0); pneus(b, 3); b.pop()
# =============================================================== BANQUE + COFFRE
def banque(b, L):
    D, H = 11.2, 3.6; x0, x1 = .35, L-1.05; piece(b, x0, x1, .3, D, H, 'w_banque', 'sol_marbre', 'platre_vieux', L, 'laiton', 'laiton', fond=False, n=0); b.box(1.6, x1-1.2, 1.6, 6.4, .007, .012, 'marbre_n'); b.box(1.75, x1-1.35, 1.75, 6.25, .008, .014, 'sol_marbre')
    for x in (2.3, x1-2.): 
        for y in (2.2, 5.8): lathe(b, [(.36, 0), (.36, .12), (.29, .16), (.27, .25), (.245, 3.0), (.29, 3.1), (.36, 3.2), (.36, H)], 'marbre_n', 28, x, y); [lathe(b, [(.30, z), (.315, z+.03), (.30, z+.06)], 'laiton', 28, x, y) for z in (.2, 3.08)]
    # guichets
    b.push(4.5, 7.6); b.box(-4.1, 3.4, -.32, .32, 0, 1.08, 'marbre_n', .012); b.box(-4.15, 3.45, -.42, .36, 1.08, 1.13, 'sol_marbre', .01); [b.box(-3.9+i*1.8, -2.35+i*1.8, -.335, -.32, .2, .9, 'laiton', .01) for i in range(4)]
    for i in range(4):
        x = -3.15+i*1.8; b.box(x-.82, x+.82, -.01, .01, 1.4, 2.35, 'glass'); [b.box(x+s*.86-.03, x+s*.86+.03, -.03, .03, 1.13, 2.4, 'laiton', .006) for s in (-1, 1)]; b.box(x-.2, x+.2, -.1, .1, 1.128, 1.135, 'chrome'); b.box(x-.22, x+.22, -.05, .02, 2.42, 2.62, 'p_black', .01); b.text(str(i+1), x, 2.52, -.055, .14, 'led_g', .004); P(b, x+.35, .2, 180, monitor, 1.13-.0, 8) if False else P(b, x+.4, .28, 180, caisse, .95); P(b, x, 1., 180, office_chair)
    b.box(-4.1, 3.4, -.04, .04, 2.38, 2.44, 'laiton', .008); b.pop(); b.box(8.0, 8.06, 7.5, 7.7, 0, 1.1, 'laiton', .01); b.push(8.05, 7.6, 0, -70); b.box(0, 1.0, -.02, .02, .15, 1.05, 'wood', .008); b.pop()
    b.push(4.5, D-.02); neon(b, 'BANQUE NOVA', 3.1, .34, 'or') if False else b.text('BANQUE NOVA', 0, 3.15, -.05, .36, 'laiton', .06); b.pop()
    # cloison du coffre
    cx = 4.5; b.push(L, D, 0, 180); b.wall(L, H, 'w_banque', 'acier', .5, [(L-cx-.95, L-cx+.95, .17, 2.07)], cap=False, reveal='acier') if False else None; b.pop()
    b.push(0, D, 0, 0)
    for q in ([(x0, 0, 0), (cx-.95, 0, 0), (cx-.95, 0, H), (x0, 0, H)], [(cx+.95, 0, 0), (x1, 0, 0), (x1, 0, H), (cx+.95, 0, H)], [(cx-.95, 0, 2.07), (cx+.95, 0, 2.07), (cx+.95, 0, H), (cx-.95, 0, H)], [(cx-.95, 0, 0), (cx+.95, 0, 0), (cx+.95, 0, .17), (cx-.95, 0, .17)]): b.face(q, 'w_banque'); b.face([(x, .5, z) for x, y, z in q][::-1], 'acier')
    b.box(cx-1., cx-.95, 0, .5, 0, 2.1, 'acier'); b.box(cx+.95, cx+1., 0, .5, 0, 2.1, 'acier'); b.box(cx-1, cx+1, 0, .5, 0, .17, 'acier'); b.box(cx-1, cx+1, 0, .5, 2.07, 2.12, 'acier'); b.box(cx-.8, cx+.8, -.32, 0, 0, .09, 'tole', .005); b.push(cx, 0); porte_coffre(b, 1.02, 118); b.pop(); b.pop()
    V0, V1 = D+.5, D+5.2; piece(b, cx-3.2, cx+3.2, V0, V1, 2.9, 'acier', 'tole', 'acier', None, 'p_black', n=0); P(b, cx, V1, 0, coffrets, 6.2); P(b, cx-3.2, V0+2.4, 90, coffrets, 4.2); P(b, cx+3.2, V0+2.4, -90, coffrets, 4.2)
    P(b, cx-1.6, V0+3.3, 90, chariot, 'or'); P(b, cx+1.7, V0+3.2, 90, chariot, 'billet'); P(b, cx+1.9, V0+1.3, 80, chariot, 'billet'); b.push(cx+.1, V0+3.6); table(b, 1.1, .7, .8, 'acier', 'acier'); [b.box(-.35+(i % 4)*.17, -.21+(i % 4)*.17, -.2+(i//4)*.12, -.12+(i//4)*.12, .8, .8+.05*rng.randint(1, 4), 'billet', .003) for i in range(12)]; b.box(.3, .5, -.2, .1, .8, .9, 'p_black', .01); b.pop()
    [P(b, cx-2.2+i*.55, V0+.45, rng.uniform(-20, 20), sacpoubelle, .7) for i in range(2)]; [b.box(x-.6, x+.6, V0+2.3, V0+2.45, 2.84, 2.9, 'lamp_c') for x in (cx-1.5, cx+1.5)]; [rl(b, x, V0+2.4, 2.8, 38, 1.2, (.86, .95, 1), .2) for x in (cx-1.5, cx+1.5)]
    # hall
    for i, x in enumerate((3.4, 4.9, 6.4)): [P(b, x, y, 0, potelet) for y in (4.6, 6.0)]; cordon(b, (x, 4.6), (x, 6.0))
    P(b, x0+.6, 3.4, 90, chesterfield, 1.9, 'cuir_black'); P(b, x1-.55, 3.2, -90, atm); P(b, x1-.55, 4.0, -90, atm); P(b, x1-.7, 5.6, 0, plant, 1.6); P(b, x0+.6, 1.3, 0, plant, 1.6); P(b, x0+.6, 5.4, 0, plant, 1.5); b.push(5.2, 3.); b.box(-.7, .7, -.25, .25, 1.02, 1.07, 'marbre_n', .01); b.box(-.1, .1, -.1, .1, 0, 1.02, 'laiton', .01); papiers(b, -.3, 0, 1.07, 3); b.cyl(.4, 0, 1.07, 1.17, .04, 'laiton', 12); b.pop()
    P(b, x0, 3.4, 90, tablo, 1.2, 1.2, 2.1, 13, 'laiton'); P(b, x1, 1.9, -90, tablo, .9, .9, 1.9, 8, 'laiton'); [P(b, x, 4., 0, lustre, H, 2.65) for x in (3.4, 7.)]; [rl(b, x, 4., 2.5, 60, .8) for x in (3.4, 7.)]; rl(b, 4.5, 8.7, H-.05, 55, 6, NE, .4); [b.box(1.+i*1.8, 2.+i*1.8, 8.6, 8.8, H-.03, H, 'lampe_ch') for i in range(5)]; [P(b, x, D, 0, camera, 3.) for x in (1.2, 8.)]; P(b, x1, 8.9, -90, casiers, 3, 'p_gray')
    cible(b, 'banque : hall', 4.2, 3.6); cible(b, 'banque : coffre', cx, V0+1.6, 0); vue(b, '29_banque', (8.6, .8, 1.75), (3.6, 9.5, 1.45), 18, .5); vue(b, '30_banque_coffre', (6.6, 8.35, 1.7), (3.6, 13.5, 1.15), 18, .55); vue(b, '31_coffre', (cx-.7, V0+.5, 1.7), (cx+.5, V1, 1.0), 17, 1.25)
# =============================================================== BOXE CLUB
def boxe(b, L):
    D, H = 15, 3.75; x0, x1 = .35, L-.35; piece(b, x0, x1, .3, D, H, 'w_boxe', 'plancher_use', 'tole', L, 'p_black', n=14); [b.box(x0, x1, y-.09, y+.09, H-.3, H, 'rouille', .012) for y in np.arange(1.7, D, 2.2)]
    P(b, 6.4, 8.2, 0, ring); 
    for x, y in ((5.3, 7.1), (7.5, 7.1), (5.3, 9.3), (7.5, 9.3)): P(b, x, y, 0, suspension, H, 3.05, 'p_black', .26); rl(b, x, y, 3.0, 60, .3)
    [P(b, 1.5, 3.4+i*1.9, 0, sac_frappe, H-.3, c) for i, c in enumerate(('cuir_brown', 'cuir_black', 'cuir_red', 'cuir_brown', 'cuir_black'))]; b.box(x0+.05, 2.7, 2.3, 12.2, .008, .03, 'fab_k', .004)
    P(b, x1-1.1, 2.5, 90, banc_muscu); P(b, x1-1.1, 4.4, 90, banc_muscu); b.push(x1, 5.75, 0, -90) ; [b.box(-.8, .8, -.45, -.08, z, z+.05, 'acier', .008) for z in (.35, .75)]; [b.box(x-.03, x+.03, -.45, -.08, 0, .85, 'acier') for x in (-.75, .75)]; [(b.cyl(-.27, z+.12, x-.10, x+.10, .016, 'chrome', 8, axis='x'), [b.cyl(-.27, z+.12, *sorted((x+s*.09, x+s*.17)), .06+.012*(i % 3), 'p_black', 12, axis='x') for s in (1, -1)]) for z in (.4, .8) for i, x in enumerate((-.55, -.18, .19, .56))]; b.pop() if False else b.pop()
    [P(b, x, y, a, haltere, 1.6, .22, .225, n) for x, y, a, n in ((9.4, 1.2, 8, 2),)]; P(b, 2.6, D, 0, casiers, 7, 'p_red'); b.push(2.6, D-1.1); b.box(-1.3, 1.3, -.18, .18, .42, .47, 'plancher_use', .01); [b.box(x-.03, x+.03, -.15, .15, 0, .42, 'p_black') for x in (-1.1, 1.1)]; b.soft(.3, .9, -.14, .16, .47, .72, 'cuir_black', .6, 8); b.soft(-.8, -.45, -.12, .12, .47, .53, 'fab_w', .3, 6); b.pop()
    P(b, 5., D, 0, porte, 'DOUCHES', 'p_black'); P(b, 7.6, D, 0, neon, 'BOXE CLUB', 2.75, .5, 'neon_r'); rl(b, 7.6, D-.5, 2.7, 14, 2.6, (1, .22, .18), .2); [P(b, 6.3+i*1., D, 0, tablo, .85, .85, 1.65, k, 'p_black') for i, k in enumerate((15, 0, 13, 15))]
    [P(b, x0, y, 90, poster, .8, .8, 2.2, k, None, t) for y, k, t in ((2.6, 0, -2), (4.5, 15, 1), (6.4, 0, 2), (8.3, 1, -1), (10.2, 15, 1))]; [P(b, x1, 7.3+i*.62, -90, gants, 1.65, c) for i, c in enumerate(('cuir_red', 'v_bleu', 'cuir_black', 'cuir_red', 'cuir_brown'))]; b.box(x1-.03, x1, 7., 10.1, 1.72, 1.82, 'wood', .006)
    b.box(x1-.03, x1, 1.4, 5.1, .4, 2.4, 'p_black', .01); b.box(x1-.034, x1-.03, 1.45, 5.05, .45, 2.35, 'mirror'); P(b, 1.0, 1.1, 0, fontaine); P(b, x1-.5, 13.6, -90, distributeur, 'p_red'); P(b, 9.6, 12.3, 0, poubelle); [P(b, 3.2+i*.0, 12.6+i*.5, 0, panier, 'p_blue') for i in range(1)]; gaine(b, [(3., .6, 3.15), (3., D-.05, 3.15)], .2)
    [rl(b, 1.8, y, 3.3, 16, .3) for y in (4., 7.8, 11.4)]; [P(b, 1.8, y, 0, suspension, H, 3.0, 'rouille', .22) for y in (4., 7.8, 11.4)]; rl(b, 9.8, 3., 3.3, 20, .3); P(b, 9.8, 3., 0, suspension, H, 3.0, 'rouille', .22); rl(b, 4.5, 13.4, 3.3, 14); P(b, 4.5, 13.4, 0, suspension, H, 3., 'rouille', .22); P(b, 7.6, 1.9, 40, tabouret, 'cuir_red', .5); P(b, 4.2, 1.2, 0, sacpoubelle, .8)
    cible(b, 'boxe', 3.2, 6.); vue(b, '32_boxe', (2.9, 1., 1.75), (7.0, 9.6, 1.45), 18, .75); vue(b, '33_boxe_sacs', (3.35, 13.7, 1.8), (2.0, 5., 1.2), 20, .9)
# =============================================================== HÔTEL AURORA
def hotel(b, L):
    D, H = 12, 3.6; x0, x1 = .35, L-1.05; piece(b, x0, x1, .3, D, H, 'w_hotel', 'moquette_hotel', 'platre_vieux', L, 'wood', 'wood', n=3); b.box(1.6, 8., 2.2, 6.6, .008, .02, 'p_black', .004); b.face([(1.65, 2.25, .022), (7.95, 2.25, .022), (7.95, 6.55, .022), (1.65, 6.55, .022)], 'tapis', [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(4):
        for j in range(5): x, y = x0+i*(x1-x0)/3, .3+j*(D-.3)/4; b.box(x0 if i == 0 else x-.08, x1 if i == 3 else x+.08, .3, D, H-.12, H, 'wood', .02) if j == 0 and i in (1, 2) else None
    [b.box(x0, x1, y-.09, y+.09, H-.13, H, 'wood', .02) for y in (3.2, 6.1, 9.)]
    b.push(5., 9.4); b.box(-2.2, 2.2, -.38, .3, 0, 1.06, 'wood', .015); b.box(-2.3, 2.3, -.48, .36, 1.06, 1.11, 'marbre_n', .01); [b.box(-2.05+i*1.05, -1.1+i*1.05, -.40, -.38, .2, .9, 'cuir_green', .012) for i in range(4)]; [b.box(-2.2, 2.2, -.395, -.38, z, z+.03, 'laiton') for z in (.12, .97)]; lathe(b, [(0, .06), (.02, .06), (.03, .035), (.05, .01), (.055, 0)], 'laiton', 16, -.4, -.25, 1.11); b.push(.3, -.1, 1.11, 8); b.box(-.26, .26, -.18, .18, 0, .035, 'cuir_brown', .008); b.box(-.24, -.01, -.16, .16, .035, .05, 'papier'); b.box(.01, .24, -.16, .16, .035, .05, 'papier'); b.pop()
    for x in (-1.75, 1.75): lathe(b, [(.1, 0), (.09, .02), (.03, .05), (.05, .15), (.02, .28), (.02, .34)], 'laiton', 16, x, 0, 1.11); lathe(b, [(.17, .32), (.10, .55)], 'cuir_green', 22, x, 0, 1.11); ball(b, x, 0, 1.5, .04, 'lampe_ch'); LAMPES.append((monde(b, (x, 0, 1.42)), 10, .2, .2, CH, 0))
    b.box(.9, 1.2, -.05, .2, 1.11, 1.2, 'p_black', .03); b.tube([(.93, .07, 1.23), (1.17, .07, 1.23)], .025, 'p_black', 8); [papiers(b, -1.1, -.1, 1.11, 3)]; b.pop(); P(b, 4.4, 10.4, 180, office_chair, 'cuir_brown'); P(b, 5., D, 0, casier_cles, 3.2); P(b, 5., D, 0, lambda b: b.text('AURORA', 0, 2.6, -.05, .46, 'laiton', .06)); rl(b, 5., D-.5, 3.1, 24, 2.6, CH, .2); P(b, 7.6, D, 0, horloge, 2.5, .22); P(b, 7.9, D, 0, porte, 'DIRECTION')
    P(b, x0, 8., 90, ascenseur); rl(b, x0+.8, 8., 3., 14); P(b, x0, 10.6, 90, porte, 'ESCALIER'); P(b, 1.4, 6.6+.0, 90, bagagiste) if False else P(b, 2.1, 9.7, 70, bagagiste); [P(b, 2.9, 10.6+i*.35, 10, valise, c, h) for i, (c, h) in enumerate((('cuir_tan', .5), ('cuir_red', .42)))]
    P(b, 1.75, 4.4, 90, chesterfield, 2.1); P(b, 5.6, 4.4, -90, chesterfield, 2.1); P(b, 3.7, 4.4, 90, table, 1.2, .7, .45, 'wood', 'laiton'); papiers(b, 3.6, 4.2, .45, 4); P(b, 3.75, 4.7, 0, lathe, [(0, 0), (.06, 0), (.09, .1), (.04, .2), (.05, .24)], 'v_bleu', 16, z=.45); [b.tube([(3.75, 4.7, .65), (3.75+rng.gauss(0, .12), 4.7+rng.gauss(0, .12), 1.0+rng.uniform(-.08, .08))], .004, 'leaf', 4) or ball(b, 3.75+rng.gauss(0, .12), 4.7+rng.gauss(0, .12), 1.02+rng.uniform(-.05, .08), .035, 'fab_r', 6) for _ in range(9)]
    P(b, x1-.6, 2.6, -90, chesterfield, 1., 'cuir_green'); P(b, x1-.45, 4.2, 0, plant, 1.7); P(b, x0+.55, 2.0, 0, plant, 1.7); P(b, x1, 2.6, -90, tablo, 1., 1., 2.1, 13, 'laiton'); P(b, x1, 6.0, -90, tablo, 1.3, 1.3, 2.1, 5, 'laiton'); P(b, x0, 4.4, 90, tablo, 1.4, 1.4, 2.2, 13, 'laiton'); P(b, x1-.25, 7.6, -90, distributeur, 'cuir_black') if False else P(b, x1-.32, 6., -90, lambda b: (table(b, 1.3, .42, .85, 'marbre_n', 'laiton'), lathe(b, [(.08, 0), (.04, .05), (.07, .2), (.02, .3)], 'ceramic', 16, 0, 0, .85), lathe(b, [(.17, .28), (.1, .5)], 'fab_w', 20, 0, 0, .85), ball(b, 0, 0, 1.24, .04, 'lampe_ch')))
    rl(b, x1-.4, 6., 1.4, 8); P(b, 3.7, 4.4, 0, lustre, H, 2.55); rl(b, 3.7, 4.4, 2.45, 62, .8); [(b.box(X+s*.0-.02, X+.02, y-.05, y+.05, 1.85, 2.05, 'laiton', .01), ball(b, X+s*.1, y, 2.1, .05, 'lampe_ch'), rl(b, X+s*.2, y, 2.15, 6, .15)) for X, s in ((x0, 1), (x1, -1)) for y in (1.2, 3.2, 5.6)]
    cible(b, 'hôtel', 6.6, 6.8); vue(b, '34_hotel', (7.6, 1., 1.75), (3.9, 9.2, 1.3), 18, .95)
# =============================================================== DISQUAIRE
def disquaire(b, L):
    D, H = 9, 3.4; x0, x1 = 1.05, L-.35; piece(b, x0, x1, .3, D, H, 'w_disc', 'plancher_use', 'platre_vieux', L, 'wood', None)
    b.face([(x0+.01, D, 0), (x0+.01, .3, 0), (x0+.01, .3, H), (x0+.01, D, H)], 'w_brick')
    [P(b, x0+.45, 2.1+i*1.75, 90, bac_disques, 1.7) for i in range(3)]; [P(b, 4.3, 3.0+i*2.0, 0, bac_disques, 1.8) for i in range(2)]; [P(b, 4.3, 3.76+i*2.0, 180, bac_disques, 1.8) for i in range(2)]
    for i in range(9):
        for j in range(3): P(b, x0+.01, 1.2+i*.62, 90, poster, .36, .36, 1.35+j*.5, rng.randrange(64), 'p_black', 0, 'pochettes', (8, 8))
    P(b, x1-.9, 4.2, -90, comptoir, 3., .7, 1.0, 'wood', 'plancher_use', True, False); P(b, x1-.95, 3.3, 90, platine, 1.0); P(b, x1-.95, 4.6, 90, platine, 1.0); b.box(x1-1.1, x1-.75, 3.8, 4.1, 1.0, 1.09, 'p_black', .01); [b.cyl(x1-1.02+i*.07, 3.88+j*.07, 1.09, 1.105, .012, 'led_r' if (i+j) % 3 else 'chrome', 8) for i in range(4) for j in range(3)]; P(b, x1-.9, 5.4, 90, caisse, 1.0)
    b.push(x1, 4.2, 0, -90)
    for j in range(5): z = .3+j*.42; b.box(-1.6, 1.6, -.34, 0, z, z+.03, 'wood', .004); [b.box(-1.55+i*.0095, -1.547+i*.0095, -.32, -.01, z+.03, z+.34, rng.choice(['p_red', 'p_cream', 'p_black', 'p_blue', 'p_yellow', 'p_green', 'papier', 'car_red', 'fab_y'])) for i in range(320) if rng.random() < .93]
    [b.box(x-.02, x+.02, -.34, 0, 0, 2.45, 'wood', .004) for x in (-1.6, -.53, .53, 1.6)]; b.pop()
    [P(b, x, D-.3, 0, enceinte, h) for x, h in ((2.1, 1.1), (6.2, 1.1))]; P(b, 4.15, D, 0, neon, 'DISQUES', 2.55, .42, 'neon_v'); rl(b, 4.15, D-.45, 2.45, 13, 1.8, (.6, .3, 1), .2); [P(b, 3.0+i*.75, D, 0, tablo, .62, .62, 1.75, k, 'p_black') for i, k in enumerate((1, 14, 5, 0))]; P(b, 4.15, D-.4, 0, sofa, 1.7, 'fab_r'); P(b, 3.0, D-.45, 0, lamp_floor); rl(b, 3.0, D-.5, 1.55, 10); [P(b, x, D-.12, 0, guitare, c, z=.35) for x, c in ((5.35, 'car_yellow'),)]; P(b, 6.95, D-.4, 0, ampli)
    P(b, x1, 7.3, -90, tablo, .8, .8, 1.9, 14, 'laiton'); P(b, x1, 1.6, -90, tablo, .8, .8, 1.8, 1, 'laiton'); P(b, x1-.45, 1.2, 0, plant, 1.4); P(b, x1-1.4, 7.4, 0, arcade, 'car_red', 5) if False else P(b, x1-.4, 7.4, -90, jukebox); rl(b, x1-1.0, 7.4, 1.2, 6, .5, (1, .45, .25))
    [b.tube([(x, 1., H-.12), (x, D-.6, H-.12)], .02, 'p_black', 6) for x in (2.3, 4.3, 6.4)]; [(b.push(x, y, H-.14), lathe(b, [(.03, 0), (.06, -.05), (.06, -.18), (.055, -.18)], 'p_black', 14), b.cyl(0, 0, -.17, -.165, .05, 'lampe_ch', 12), b.pop(), rl(b, x, y, H-.36, 9, .1)) for x in (2.3, 4.3, 6.4) for y in (2., 4.2, 6.4)]; b.box(2.9, 5.7, 7.1, 8.4, .009, .02, 'fab_b', .004); P(b, 2.6, 1.2, 10, carton, .45, .4, .34, True)
    cible(b, 'disquaire', 2.9, 4.4); vue(b, '35_disquaire', (6.9, .85, 1.75), (3.0, 6.6, 1.1), 19, 1.25)
# =============================================================== COMMISSARIAT : habillage (coordonnées monde)
def plus_commissariat(b):
    H = 3.3; Q = lambda *a, **k: P(b, *a, **k)
    for x0, x1, y0, y1 in ((9.3, 17, 11.3, 19), (17, 27, 11.3, 19), (27, 34.7, 11.3, 19), (9.3, 34.7, 19, 21), (9.3, 19, 21, 28.7), (19, 24.5, 21, 28.7), (24.5, 30.2, 21, 28.7), (30.2, 34.7, 21, 28.7)):
        e = .07; [crasse(b, *q) for q in (((x0+e, y1-e), (x0+e, y0+e)), ((x1-e, y0+e), (x1-e, y1-e)), ((x1-e, y1-e), (x0+e, y1-e)), ((x0+e, y0+e), (x1-e, y0+e)))]; taches(b, x0+.8, x1-.8, y0+.7, y1-.7, 7 if y1-y0 > 3 else 5)
    # accueil
    Q(26.93, 12.9+.0, -90, poster, .55, .55, 2.2, 11, None, 2); b.push(24.9, 18.93); b.box(-.75, .75, -.04, 0, .95, 2.0, 'wood_l', .01); [P(b, -.5+(i % 4)*.33, -.04, 0, poster, .28, .28, 1.22+(i//4)*.4, (4, 4, 11, 4, 9, 4, 4, 11)[i], None, rng.uniform(-6, 6)) for i in range(8)]; b.pop()
    Q(19.2, 18.93, 0, horloge, 2.6, .2); Q(17.4, 18.5, 0, fontaine); Q(26.93, 15.1, -90, sortie, 2.6); [Q(x, 18.93, 0, camera, 2.95) for x in (17.6, 26.4)]; Q(17.07, 11.75, 90, extincteur); Q(26.6, 17.3, -90, atm); Q(18.5, 11.35+.4, 180, poubelle)
    b.push(22, 16.8, 1.13); papiers(b, -1.6, -.2, 0, 3); papiers(b, 1.7, -.2, 0, 4); mug(b, .5, -.15, 0); mug(b, -2.1, -.1, 0, 'p_blue'); lathe(b, [(.055, 0), (.05, .02), (.02, .05), (0, .055)], 'laiton', 16, 0, -.25, 0); b.box(-.9, -.6, -.35, -.1, 0, .07, 'p_black', .01); b.pop(); b.flat(21.5, 14.2, 2.6, 2.6, .02, 'd_eraflure'); b.box(20.7, 23.3, 11.5, 12.7, .008, .022, 'fab_k', .005)
    [(lathe(b, [(.30, H-3.3+3.05), (.30, 3.09), (.27, 3.09)], 'laiton', 28, x, 14.4), b.cyl(x, 14.4, 3.055, 3.07, .27, 'lampe_ch', 24), b.tube([(x, 14.4, 3.08), (x, 14.4, H)], .01, 'laiton', 6), rl(b, x, 14.4, 3.0, 22, .5, CH)) for x in (19.8, 24.2)]
    # bureaux : bordel de travail
    for x in (11.2, 14.4):
        for y in (13., 16.4):
            b.push(x, y, .74); papiers(b, .35, -.15, 0, 7); papiers(b, -.5, .1, 0, 4); mug(b, .15, .2, 0, rng.choice(['p_red', 'ceramic', 'p_blue'])); [b.box(.45, .72, .02, .28, .001+i*.028, .026+i*.028, rng.choice(['cuir_tan', 'carton', 'p_blue', 'p_cream']), .003) for i in range(rng.randint(3, 9))]; b.box(-.72, -.55, .12, .3, 0, .05, 'p_black', .01); b.tube([(-.70, .21, .07), (-.57, .21, .07)], .022, 'p_black', 6); b.pop(); b.push(x-.62, y+.15, .74); b.cyl(0, 0, 0, .02, .08, 'laiton', 16); b.tube([(0, 0, .02), (0, 0, .35)], .01, 'laiton', 6); b.box(-.14, .14, -.07, .07, .33, .41, 'cuir_green', .03); b.box(-.12, .12, -.05, .05, .325, .33, 'lampe_ch'); b.pop(); rl(b, x-.62, y+.15, 1.03, 3.5, .2); y < 14 and P(b, x+1.05, y+.1, 0, poubelle)
    Q(16.55, 17.6, -90, imprimante); [Q(9.6+(i % 2)*.42, 11.75+(i//2)*.0, rng.uniform(-10, 10), carton, .4, .34, .3, z=(i//2)*.3) for i in range(5)]; Q(16.6, 14.2, -90, cabinet, .9, 1.3); [carton(b.push(16.6, 14.2+k, 1.3), .36, .36, .28) or b.pop() for k in (-.2, .2)]; Q(9.37, 15.4, 90, radiateur, 1.); Q(9.37, 12.1, 90, tablo, .6, .6, 1.9, 13, 'wood') if False else None
    b.push(13.2, 14.75); ventilo(b, H); b.pop(); rl(b, 13.2, 14.75, 2.7, 14, .3); gaine(b, [(16.4, 11.5, H-.25), (16.4, 18.8, H-.25)], .15); [P(b, 14.6+.32*(i % 3), 18.86, 0, poster, .27, .27, 1.12+.0*(i//3), 4, None, rng.uniform(-8, 8)) for i in range(3)]
    # chef
    Q(31.3, 18.93, 0, tablo, .8, .8, 1.9, 5, 'laiton'); Q(34.63, 14.45, -90, tablo, .7, .7, 1.8, 9, 'wood'); b.push(31.2, 15.2, .74, 180); [papiers(b, .4, 0, 0, 5)]; bottle(b, -.7, .2, 0, .27, 'v_ambre', 2); verre(b, -.55, .2, 0, 0, 'v_ambre'); lathe(b, [(.03, 0), (.05, .02), (.06, .12), (.09, .2)], 'or', 16, .78, .2, 0); b.pop(); b.box(29.6, 32.9, 12.9, 16.9, .008, .02, 'p_black', .004); b.face([(29.65, 12.95, .022), (32.85, 12.95, .022), (32.85, 16.85, .022), (29.65, 16.85, .022)], 'tapis', [(0, 0), (1, 0), (1, 1), (0, 1)]); Q(34.3, 12., -90, plant, 1.4); Q(27.07, 16.5, 90, porteman, 1.)
    # couloir, cellules, interrogatoire
    [Q(x, 20.93, 0, extincteur) for x in (16.6, 28.9)]; Q(9.7, 20.4, 90, distributeur, 'p_blue'); Q(33.4, 20.93, 0, sortie, 2.4); [b.box(x-.45, x+.45, 19.1, 19.5, .4, .46, 'acier', .01) or [b.box(x+s*.38-.02, x+s*.38+.02, 19.12, 19.48, 0, .4, 'p_black') for s in (1, -1)] for x in (15.4, 26.6)]; tuyau(b, [(9.4, 20.75, 3.05), (34.6, 20.75, 3.05)], .035, 'rouille'); tuyau(b, [(9.4, 20.62, 3.12), (34.6, 20.62, 3.12)], .022, 'cuivre')
    for i in range(3): x = 9.3+i*3.23; b.flat(x+1.8, 26.2, 1.6, 1.6, .012, ('d_flaque', 'd_sang', 'd_oil')[i]); b.push(x+1.5, 28.62); [b.box(u*.045, u*.045+.012, -.012, -.006, 1.3+(v*.14), 1.4+v*.14, 'papier') for v in range(3) for u in range(4+(i+v) % 3)]; b.pop(); rl(b, x+1.6, 25.8, 3.05, 6, .5, FR)
    b.push(21.7, 25.2, .75); papiers(b, .3, -.1, 0, 5); mug(b, -.55, .15, 0, 'papier'); lathe(b, [(.05, 0), (.06, .02), (.05, .02)], 'acier', 14, -.45, -.2, 0); [b.cyl(-.45+rng.gauss(0, .015), -.2+rng.gauss(0, .015), .012, .035, .005, 'papier', 5) for _ in range(5)]; b.pop(); Q(24.4, 27.4, -90, camera, 2.9); Q(19.07, 24.6, 90, horloge, 2.4); Q(24.1, 28.2, 0, lambda b: (b.box(-.02, .02, -.02, .02, 0, 1.25, 'p_black'), [b.tube([(0, 0, .3), (.3*C_(t)[0], .3*C_(t)[1], 0)], .012, 'p_black', 5) for t in (0, 2.1, 4.2)], b.box(-.06, .06, -.13, .1, 1.25, 1.37, 'p_black', .01), b.cyl(0, 1.31, -.18, -.13, .04, 'glass_car', 12, axis='y')))
    # vestiaire, pause
    b.push(27.6, 25., .47, 90); b.soft(-1.2, -.7, -.15, .15, 0, .22, 'cuir_black', .6, 8); b.soft(.4, .8, -.12, .12, 0, .06, 'fab_b', .3, 6); [b.soft(1.1+s*.07-.045, 1.1+s*.07+.045, -.14, .14, 0, .1, 'cuir_black', .7, 6) for s in (1, -1)]; b.pop(); Q(27.4, 28.62, 0, coiffeuse, 1.6); [Q(29.5, 21.6+i*.0, 0, casiers, 0) for i in range(0)]
    b.push(32.9, 24.4, .75); pizza(b, 0); [mug(b, x, y, 0, c) for x, y, c in ((-.45, .2, 'p_blue'), (.45, -.2, 'ceramic'))]; b.push(.35, .2, 0, 20); b.face([(-.2, -.15, .002), (.2, -.15, .002), (.2, .15, .002), (-.2, .15, .002)], 'affiches', [(.25, .25), (.5, .25), (.5, .5), (.25, .5)]); b.pop(); b.pop(); Q(34.3, 22.1, -90, fontaine); Q(34.63, 23.6, -90, tablo, .9, .9, 1.8, 6, 'laiton'); Q(31.2, 21.5+.3, 180, poubelle); Q(30.27, 25.6, 90, tablo, .7, .7, 1.8, 11, 'wood'); lathe(b, [(0, 0), (.06, 0), (.07, .16), (.05, .2)], 'glass', 14, 33.6, 28.3, .91)
    VUES['04_commissariat_accueil'] = ((17.7, 11.9, 1.85), (23.8, 18.2, 1.35), 18, .85); VUES['05_commissariat_bureaux'] = ((16.2, 11.8, 1.95), (11.4, 17.8, 1.0), 18, .85); VUES['06_commissariat_cellules'] = ((16.7, 21.4, 1.85), (10.8, 24.9, 1.2), 18, 1.2); VUES['16_interrogatoire'] = ((19.5, 22.1, 1.85), (22.6, 26.6, 1.1), 20, 1.5); VUES['17_bureau_chef'] = ((27.8, 18.2, 1.85), (32.4, 14.1, 1.05), 19, 1.0)
# =============================================================== SUPÉRETTE : habillage
def plus_superette(b):
    Q = lambda *a, **k: P(b, *a, **k); H = 3.35; x0, x1, y0, y1 = -24.7, -9.3, -24.7, -11.3; taches(b, x0+1, x1-1, y0+1, y1-1, 22)
    for p, q in (((x1, -21.1), (x0+9, -21.1)), ((x0, y1), (x0, y0)), ((x0, y0), (-14.6, y0)), ((x1, -21), (x1, y1)), ((x1, y1), (x0, y1))): crasse(b, p, q) if p[0] != q[0] or p[1] < q[1] or p[0] == x0 else None
    # comptoir : alcool, tabac, loto, café
    b.push(-11.2, -15.6, .99, -90); b.box(-.95, -.62, -.3, .05, 0, .42, 'glass'); b.box(-.95, -.62, -.3, .05, .42, .46, 'p_red', .01); b.cyl(-.785, -.12, .05, .06, .13, 'chrome', 18); [b.cyl(-.785+.09*C_(t)[0], -.12+.09*C_(t)[1], .06, .22, .018, 'pizza', 8) for t in np.arange(0, 6, 1.05)]; b.box(-.95, -.62, -.3, .05, 0, .05, 'p_black', .01); b.push(.75, -.2); poster(b, .3, .3, .2, 10); b.box(-.17, .17, 0, .02, 0, .37, 'p_green', .004); b.pop(); [bottle(b, .95, -.25+i*.09, 0, .16, None, 0) for i in range(5)]; papiers(b, .45, -.2, 0, 2); b.pop()
    Q(-9.33, -15.6, -90, neon, 'OUVERT 24H', 2.65, .3, 'neon_r', 'p_black'); rl(b, -10., -15.6, 2.6, 8, 1.6, (1, .28, .22), .3); b.push(-9.55, -18.6, 0, -90); b.box(-.9, .9, -.4, .22, 0, .9, 'acier', .01); b.box(-.92, .92, -.42, .24, .9, .94, 'p_black', .006); expresso(b, .94) if False else None
    for i, (c, l) in enumerate((('v_rouge', 'neon_r'), ('v_bleu', 'neon_b'))): x = -.6+i*.36; b.box(x-.15, x+.15, -.18, .18, .94, 1.12, 'p_black', .01); b.box(x-.13, x+.13, -.16, .14, 1.12, 1.55, 'glass'); b.box(x-.12, x+.12, -.15, .13, 1.13, 1.48, c); b.box(x-.15, x+.15, -.18, .18, 1.55, 1.68, l, .01)
    b.push(.35, 0); b.box(-.2, .2, -.2, .2, .94, 1.5, 'p_black', .02); b.box(-.15, .15, -.21, -.2, 1.3, 1.45, 'led_g'); lathe(b, [(0, 0), (.06, 0), (.07, .14), (.04, .18)], 'v_brun', 14, 0, -.12, .95); b.pop(); [lathe(b, [(0, 0), (.028, 0), (.04, .1)], 'papier', 10, .7, -.2+i*.09, .94+.0) for i in range(4)]; b.pop(); Q(-9.33, -18.6, -90, tablo, .8, .8, 2.3, 2, 'p_red')
    Q(-9.65, -12.6, -90, atm)
    # présentoirs : magazines, bacs congelés, piles de packs
    b.push(-11.1, -20.9, 0, 0); b.box(-.9, .9, -.3, .0, 0, .15, 'p_black'); [(b.box(-.9, .9, -.28+j*.06, -.26+j*.06, .15+j*.33, .2+j*.33, 'acier'), [b.face([(-.86+i*.29, -.27+j*.06, .17+j*.33), (-.60+i*.29, -.27+j*.06, .17+j*.33), (-.60+i*.29, -.20+j*.06, .47+j*.33), (-.86+i*.29, -.20+j*.06, .47+j*.33)], 'pochettes', (lambda c: [(c % 8/8, 1-(c//8+1)/8), (c % 8/8+.125, 1-(c//8+1)/8), (c % 8/8+.125, 1-c//8/8), (c % 8/8, 1-c//8/8)])(rng.randrange(64))) for i in range(6)]) for j in range(4)]; b.pop()
    for x, y, c in ((-14., -13.6, 3), (-17.9, -13.1, 9)): # îlots de packs
        for l in range(4):
            for i in range(3-(l > 2)):
                for j in range(2): b.push(x-.42+i*.42+(l > 2)*.2, y-.2+j*.42, l*.27, rng.uniform(-3, 3)); b.box(-.2, .2, -.2, .2, 0, .26, ('p_red', 'p_blue')[c == 9], .008); [(b.push(a=r), b.card(-.19, .19, .02, .24, -.202, 'products', c, (8, 8)), b.pop()) for r in (0, 90, 180, 270)]; b.pop()
        b.push(x, y-.42, 1.1); b.pop()
    b.push(-14.05, -13.6, 0, 0); b.box(-.01, .01, -.01, .01, 0, 1.75, 'acier'); b.push(0, -.0, 1.45, 180); poster(b, .5, .4, .2, 5, None, 0, 'posters', (4, 2)); b.pop(); b.push(0, 0, 1.45); poster(b, .5, .4, .2, 5, None, 0, 'posters', (4, 2)); b.pop(); b.pop()
    b.push(-15.05, -23.0, 0, -90); b.box(-1.2, 1.2, -.42, .4, 0, .82, 'p_white', .03); b.box(-1.14, 1.14, -.36, .34, .82, .84, 'chrome', .004); [b.box(x+.02, x+1.1, -.34, .32, .845, .855, 'glass') for x in (-1.13, .02)]; prod(b, -1.1, 1.1, -.3, .6, .2, .2, 'b'); b.text('GLACES', 0, .45, -.425, .26, 'p_blue', .01); b.pop()
    for x in (-22., -19.2, -16.4): [P(b, x+s*.0, -17.4+s*2.53, 0 if s < 0 else 180, lambda b: ([(b.box(-.4, .4, -.24, 0, z, z+.02, 'p_white'), prod(b, -.38, .38, -.23, z+.02, .28, .2)) for z in (.15, .5, .85, 1.2)],)) for s in (-1, 1)]
    # objets tombés, signalétique, plafond
    for i in range(9): x, y = rng.choice([(-20.6, -17), (-17.8, -18.5), (-23.3, -19.)]); b.push(x+rng.gauss(0, .25), y+rng.gauss(0, 1.), .035, rng.uniform(0, 180)); b.cyl(0, 0, -.06, .06, .033, rng.choice(['p_red', 'p_blue', 'p_yellow', 'acier']), 12, axis='x'); b.pop()
    gaine(b, [(-12.6, -11.6, 2.98), (-12.6, -21., 2.98)], .2); gaine(b, [(-12.6, -16., 2.98), (-24.5, -16., 2.98)], .16); tuyau(b, [(-24.6, -11.6, 3.1), (-24.6, -24.5, 3.1)], .03, 'rouille'); [Q(x, y, a, camera, 2.95) for x, y, a in ((-24.6, -23.9, 90), (-9.35, -20.6, -90))]; Q(-14.68, -23.9+2.3, -90, extincteur); Q(-14.68, -21.7, -90, sortie, 2.6) if False else None; Q(-14.2, -21.13, 180, lambda b: None); Q(-10.2, -21.13, 180, horloge, 2.4, .2)
    [Q(x, -23.6+(i % 2)*.5, rng.uniform(-10, 10), carton, .5, .4, .38, i == 3, z=(i//4)*.38) for i, x in enumerate((-10.0, -10.0, -10.6, -9.8, -10.0, -10.0))]; Q(-13.6, -11.75, 180, poubelle)
    VUES['07_superette'] = ((-10.0, -12.1, 1.95), (-19.5, -19.6, 1.05), 18, .55); VUES['18_superette_comptoir'] = ((-14.9, -12.4, 1.85), (-9.9, -17.2, 1.2), 20, .6); VUES['19_superette_rayon'] = ((-20.6, -13.2, 1.75), (-21.0, -23., 1.1), 20, .7)
# =============================================================== APPARTEMENT : habillage (z du 1er déjà appliqué)
def plus_appartement(b):
    Q = lambda *a, **k: P(b, *a, **k); X, c, d, e, H = -15.94, -9.3, 11.3, 26.7, 2.9; taches(b, X+1, c-1, d+1, 18, 7); taches(b, X+1, c-1, 22, e-1, 5)
    for x0, x1, y0, y1 in ((X, c, d, 18.14), (-14.34, c, 18.26, 21.14), (X, c, 21.26, e)): [crasse(b, *q, .4) for q in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y0), (x1, y0)))]
    # brique apparente derrière la télé et le lit
    b.face([(X+.004, 14.72, 0), (X+.004, d, 0), (X+.004, d, H), (X+.004, 14.72, H)], 'w_brick'); [b.box(X, X+.10, y-.09, y+.09, 0, H, 'wood', .012) for y in (14.72,)]; [b.box(X, c, y-.08, y+.08, H-.17, H, 'wood', .015) for y in (13.1, 15.9)]
    b.box(-15.0, -11.6, 11.65, 14.45, .021, .026, 'p_black'); b.face([(-14.98, 11.67, .028), (-11.62, 11.67, .028), (-11.62, 14.43, .028), (-14.98, 14.43, .028)], 'tapis', [(0, 0), (1, 0), (1, 1), (0, 1)])
    # salon : console, bouteilles, pizza, linge
    b.push(-13.55, 13.05, .424); pizza(b, 0) if False else P(b, .03, .32, 25, pizza, 0); [bottle(b, x, y, 0, .24, 'v_brun', 0) for x, y in ((-.22, .05), (.22, -.05), (.16, -.42), (-.1, -.48))]; lathe(b, [(.05, 0), (.065, .025), (.055, .025), (.045, .008)], 'v_ambre', 16, -.05, -.18, 0); [b.box(.02, .17, y, y+.05, 0, .025, 'p_black', .008) for y in (-.28, -.2)]; b.push(.0, .0, 0, 30); [b.box(-.09, .09, -.13, .13, i*.008, .007+i*.008, t) for i, t in enumerate(('p_red', 'p_cream', 'p_blue'))]; b.pop(); b.pop(); [bottle(b, x, y, .028, .24, 'v_brun', 0) for x, y in ((-12.75, 12.2), (-12.8, 12.35), (-14.4, 13.95))]
    b.push(-15.6, 13., .5, 90); b.box(.35, .7, -.12, .12, 0, .07, 'p_black', .012); ball(b, .42, -.125, .035, .006, 'neon_c', 5); [b.soft(x-.07, x+.07, -.33, -.24, -.02, .04, 'p_black', .8, 6) for x in (-.55, -.35)]; b.pop(); [Q(-15.7, y, 90, enceinte, .95) for y in (11.75, 14.3)]; rl(b, -14.9, 13., 1.0, 8, .5, (.55, .7, 1), 1.2); b.push(-11.9, 13.05, 0, -90); b.soft(.35, 1.0, -.35, .15, .47, .57, 'fab_b', .5, 8); b.soft(-.9, -.55, -.15, .1, .48, .8, 'fab_r', .6, 7); b.pop()
    Q(-15.55, 11.6+.0, 120, guitare, 'car_yellow', z=.0) if False else Q(-9.65, 14.35, -90, guitare, 'car_red', z=.02); Q(-9.75, 13.5, -90, ampli); [Q(c, y, -90, poster, w, w, z, k, None, t) for y, w, z, k, t in ((14.0, .62, 1.9, 1, 2),)] if False else None; Q(X+.01, 12.9, 90, neon, 'NUIT', 2.2, .34, 'neon_p'); rl(b, X+.5, 12.9, 2.1, 7, .9, (1, .3, .6), .2)
    b.push(-13.4, d+.03, 0, 180); b.pop(); [Q(-12.0, d, 180, poster, .8, .8, 1.75, 0, None, -2) for _ in range(1)]; Q(-10.0, d, 180, poster, .55, .55, 1.9, 5, None, 3) if False else None
    [b.tube([(-15.8+i*.65, 15.9-.09, H-.22-.09*abs(math.sin(i*1.57))), (-15.15+i*.65, 15.81, H-.22-.09*abs(math.sin((i+1)*1.57)))], .004, 'p_black', 4) or ball(b, -15.8+i*.65, 15.80, H-.27-.09*abs(math.sin(i*1.57)), .022, 'lampe_ch', 6) for i in range(10)]
    # cuisine : vaisselle, courses, frigo
    b.push(-11.0, 18.13, .91); [assiette(b, -.32, -.42, i*.016, False) for i in range(5)]; [verre(b, .35+i*.09, -.12, 0) for i in range(3)]; bottles(b, -.1, .33, -.1, 0); b.push(-.62+.55, -.30); b.pop(); b.box(.05, .38, -.5, -.28, 0, .02, 'wood_l', .004); b.box(.1, .26, -.44, -.36, .02, .1, 'cuir_tan', .03); b.box(.29, .31, -.5, -.3, .02, .024, 'chrome'); b.box(-.45, -.2, -.33, -.1, 0, .2, 'p_red', .03); b.pop(); b.push(-13.05, 17.78); [b.box(-.22+(i % 3)*.17, -.10+(i % 3)*.17, -.356, -.352, 1.25+(i//3)*.2, 1.38+(i//3)*.2, ('p_yellow', 'papier', 'p_blue', 'papier', 'p_red')[i]) for i in range(5)]; [carton(b.push(0, 0, 1.82), .45, .4, .25), b.pop()]; b.pop()
    b.push(-10.6, 15.35, .75); [papiers(b, -.4, -.15, 0, 5)]; mug(b, .4, .2, 0, 'p_blue'); b.box(.2, .5, -.3, -.1, 0, .018, 'plastic_k', .004); b.push(M=Matrix.Translation((.35, -.1, .018)) @ Matrix.Rotation(-.25, 4, 'X')); b.box(-.15, .15, 0, .008, 0, .2, 'plastic_k', .003); b.card(-.14, .14, .01, .19, -.002, 'ecran2', 8, (4, 4)); b.pop(); b.pop(); Q(-14.15, 17.8, 0, sacpoubelle, .85); Q(-13.75, 17.55, 0, sacpoubelle, .65)
    [b.soft(-15.65+(i % 2)*.13, -15.55+(i % 2)*.13, 15.95+0*(i//2)+.95, 16.22+.95, .005, .1, ('p_white', 'cuir_red')[i//2], .6, 7) for i in range(2)]; Q(X, 14.72-.0, 90, interrupteur); Q(X+.0, 16.35, 90, porteman, .7)
    # chambre
    b.face([(c, 26.695, 0), (X, 26.695, 0), (X, 26.695, H), (c, 26.695, H)], 'w_brick') if False else None; b.push(-12.2, 25.55); b.soft(-.5, .35, -.75, -.1, .56, .68, 'fab_g', .6, 9); b.push(.35, -.5, .615, 25); b.box(-.17, .17, -.12, .12, 0, .015, 'plastic_k', .003); b.pop(); b.pop(); b.face([(c, 21.136, 0), (-14.34, 21.136, 0), (-14.34, 21.136, H), (c, 21.136, H)], 'w_bain'); [vetement(b, x, y, .018, t) for x, y, t in ((-14.4, 23.6, 'fab_b'), (-13.6, 22.6, 'fab_w'), (-14.9, 24.4, 'fab_r'), (-11.3, 23.2, 'fab_k'))]; [b.soft(-10.7+i*.13, -10.6+i*.13, 23.9, 24.17, .02, .11, 'p_white', .6, 7) for i in range(2)]
    Q(-9.32, 23.75, -90, tablo, .75, .75, 1.75, 15, 'p_black') if False else None; Q(X, 23.1, 90, tablo, .8, .8, 1.75, 14, 'p_black'); Q(-13.6, 21.27, 180, tablo, .7, .7, 1.8, 1, 'p_black'); Q(-12.6, 21.27, 180, tablo, .55, .55, 1.7, 13, 'wood'); Q(-9.9, 23.75, -90, sac_frappe, H, 'cuir_black', .95); b.push(-10.6, 21.62, .74, 180); [bottle(b, -.6+i*.08, .2, 0, .2, 'v_brun', 0) for i in range(3)]; b.pop(); Q(-10.9, 21.9, 180, neon, 'ON AIR', 1.75, .16, 'neon_v') if False else None; rl(b, -10.6, 21.8, 1.4, 4, .4, (.6, .5, 1)); Q(-9.65, 22.7, -90, ampli)
    # salle de bain
    Q(-11.0, 21.12, 0, porteman, .8); b.soft(-10.95, -10.6, 18.95, 19.3, .03, .1, 'fab_w', .8, 7); [bottle(b, -13.15+i*.08, 21.0, .86, .15, t, 0) for i, t in enumerate(('p_blue', 'p_red', 'v_vert'))]; lathe(b, [(.03, 0), (.035, .09)], 'v_clair', 12, -13.7, 20.95, .86); Q(-11.55, 20.95, 0, lathe, [(.02, 0), (.055, 0), (.055, .11), (.02, .11)], 'papier', 14, z=.0)
    [rl(b, -15.2+.0, y, H-.05, 9, .3) for y in (19.6,)]; Q(-9.32, 19.6, -90, poster, .4, .4, 1.7, 13) if False else None
    Zp = 4.15; VUES['08_appartement_salon'] = ((-9.85, 17.2, Zp+1.75), (-14.8, 12.3, Zp+.85), 18, 1.35); VUES['09_appartement_cuisine'] = ((-15.45, 11.7, Zp+1.75), (-10.6, 17.4, Zp+.95), 18, 1.35); VUES['10_appartement_chambre'] = ((-15.5, 21.7, Zp+1.75), (-11.2, 25.9, Zp+.75), 18, 1.5); VUES['14_salle_de_bain'] = ((-9.6, 18.55, Zp+1.75), (-13.3, 20.9, Zp+.95), 18, 1.)

cafe, bar, barbier, tatoueur, laverie, garage, banque, boxe, hotel, disquaire = [avec(f, d) for f, d in ((cafe, d_cafe), (bar, d_bar), (barbier, d_barbier), (tatoueur, d_tatoueur), (laverie, d_laverie), (garage, d_garage), (banque, d_banque), (boxe, d_boxe), (hotel, d_hotel), (disquaire, d_disquaire))]
plus_commissariat, plus_superette, plus_appartement = avec(plus_commissariat, d_commissariat), avec(plus_superette, d_superette), avec(plus_appartement, d_appartement)
