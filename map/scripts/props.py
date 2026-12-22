"""Mobilier, objets de rue, voitures, arbres. Convention : l'objet regarde vers -y, posé sur z=0."""
from lib import *
from scipy.interpolate import PchipInterpolator as PC
# ---------- intérieur
def sofa(b, w=2.1, c='fab_g'):
    b.box(-w/2, w/2, -.42, .42, .10, .30, c, .03); b.soft(-w/2, w/2, .2, .5, .15, .86, c); [b.soft(x, x+.24, -.46, .46, .10, .64, c) for x in (-w/2-.05, w/2-.19)]
    n = 2 if w < 2 else 3; q = (w-.40)/n; [b.soft(-w/2+.2+i*q, -w/2+.2+(i+1)*q, -.46, .25, .27, .50, c, .3) for i in range(n)]; [b.soft(-w/2+.22+i*q, -w/2+.18+(i+1)*q, .08, .32, .45, .84, c, .45) for i in range(n)]
    b.soft(-w/2+.25, -w/2+.65, -.08, .14, .48, .84, 'fab_y', .6); [b.cyl(x, y, 0, .1, .025, 'wood', 8) for x in (-w/2+.1, w/2-.1) for y in (-.35, .35)]
def table(b, w, d, h, t='wood', leg='wood', r=.03): b.box(-w/2, w/2, -d/2, d/2, h-.04, h, t, .008); [b.box(x-r, x+r, y-r, y+r, 0, h-.04, leg, .004) for x in (-w/2+.07, w/2-.07) for y in (-d/2+.07, d/2-.07)]
def chair(b, c='wood'): b.box(-.21, .21, -.21, .21, .43, .47, c, .012); [b.box(x-.018, x+.018, y-.018, y+.018, 0, .43 if y < 0 else .92, c, .004) for x in (-.19, .19) for y in (-.19, .19)]; [b.box(-.18, .18, .18, .2, z, z+.07, c, .006) for z in (.6, .72, .84)]
def office_chair(b, c='fab_k'):
    b.soft(-.25, .25, -.25, .25, .42, .54, c, .4, 8); b.soft(-.23, .23, .2, .3, .58, 1.12, c, .45, 8); b.cyl(0, 0, .1, .44, .03, 'chrome', 8); b.box(-.03, .03, .22, .30, .45, .65, 'plastic_k')
    for i in range(5): t = i*1.2566; b.tube([(0, 0, .1), (.29*math.cos(t), .29*math.sin(t), .07)], .022, 'plastic_k', 6); b.cyl(.29*math.cos(t), .06, .29*math.sin(t)-.02, .29*math.sin(t)+.02, .03, 'rubber', 8, axis='y') if 0 else b.soft(.29*math.cos(t)-.03, .29*math.cos(t)+.03, .29*math.sin(t)-.03, .29*math.sin(t)+.03, 0, .06, 'rubber', 1, 5)
    [b.box(x-.03, x+.03, -.12, .16, .66, .69, 'plastic_k', .01) for x in (-.29, .29)]; [b.box(x-.015, x+.015, .05, .09, .48, .66, 'plastic_k') for x in (-.29, .29)]
def monitor(b, z=.75, cell=0): b.box(-.12, .12, .0, .18, z, z+.012, 'plastic_k', .004); b.box(-.02, .02, .1, .13, z, z+.2, 'plastic_k'); b.box(-.28, .28, .05, .085, z+.12, z+.46, 'plastic_k', .008); b.card(-.265, .265, z+.135, z+.445, .049, 'screen', cell)
def desk(b, w=1.5, cell=0):
    b.box(-w/2, w/2, -.38, .38, .71, .74, 'wood_l', .006); [b.box(x, x+.03, -.36, .36, 0, .71, 'p_gray', .004) for x in (-w/2+.02, w/2-.05)]; b.box(w/2-.47, w/2-.07, -.3, .34, .05, .66, 'p_gray', .008)
    [b.box(w/2-.45, w/2-.09, -.312, -.3, .07+i*.2, .24+i*.2, 'p_white', .004) for i in range(3)]; b.box(-w/2+.05, w/2-.05, .33, .35, .3, .71, 'p_gray')
def desk_set(b, w=1.5, cell=0):
    """bureau : l'agent est assis côté -y"""
    desk(b, w)
    with b.push(-.15, .05): monitor(b, .74, cell); b.box(-.22, .22, -.28, -.14, .74, .76, 'plastic_k', .005)
    b.soft(.2, .26, -.24, -.14, .74, .775, 'plastic_k', .8, 5); b.box(.42, .63, -.2, .1, .74, .74+rng.uniform(.02, .09), 'plastic_w', .003); b.cyl(-.6, .1, .74, .84, .04, 'p_white', 12)
    b.push(-.58, -.18, .7415, rng.uniform(-15, 15)); b.face([(-.105, -.15, 0), (.105, -.15, 0), (.105, .15, 0), (-.105, .15, 0)], 'posters', [(.75, 0), (1, 0), (1, .5), (.75, .5)]); b.pop()
def cabinet(b, w=.9, h=1.3, d=.45, n=4, c='p_gray'): b.box(-w/2, w/2, -d/2, d/2, .03, h, c, .008); q = (h-.08)/n; [(b.box(-w/2+.02, w/2-.02, -d/2-.012, -d/2, .06+i*q, .04+(i+1)*q, c, .004), b.box(-.07, .07, -d/2-.03, -d/2-.012, .05+(i+.72)*q, .065+(i+.72)*q, 'chrome')) for i in range(n)]
def books(b, x0, x1, z, y=-.1):
    x = x0
    while x < x1-.05:
        w = rng.uniform(.018, .045); h = rng.uniform(.17, .26); b.box(x, x+w, y, y+.17, z, z+h, rng.choice(['p_red', 'p_blue', 'p_cream', 'p_green', 'p_black', 'p_yellow', 'fab_r', 'p_white', 'p_brown']), .002); x += w+.001
        if rng.random() < .05: x += .12
def shelf(b, w=1., h=2., d=.3, n=5, c='wood'):
    [b.box(x, x+.025, -d/2, d/2, 0, h, c, .003) for x in (-w/2, w/2-.025)]; b.box(-w/2, w/2, d/2-.01, d/2, 0, h, c)
    for i in range(n+1): z = .05+i*(h-.08)/n; b.box(-w/2+.025, w/2-.025, -d/2, d/2-.01, z, z+.025, c); i < n and books(b, -w/2+.04, w/2-rng.uniform(.03, .35), z+.025)
def plant(b, h=1.1):
    b.cyl(0, 0, 0, .3, .13, 'p_cream', 18, .17); b.cyl(0, 0, .26, .285, .155, 'dirt', 14)
    for i in range(15):
        a = i*2.4; l = h*rng.uniform(.45, .9); k = rng.uniform(.2, .45); G = []
        for j in range(7): t = j/6; r = .02+k*t**1.5; z = .28+l*(t-.35*t*t*(1 if i % 2 else .5)); w = .055*math.sin(math.pi*min(1, t*.92+.06)); G.append([(r*math.cos(a)-w*math.sin(a), r*math.sin(a)+w*math.cos(a), z+.012), (r*math.cos(a), r*math.sin(a), z), (r*math.cos(a)+w*math.sin(a), r*math.sin(a)-w*math.cos(a), z+.012)])
        b.grid(G, 'leaf')
def bed(b, w=1.6): b.box(-w/2-.04, w/2+.04, -1.03, 1.05, .1, .30, 'wood', .015); b.box(-w/2-.06, w/2+.06, 1.02, 1.08, .1, 1.05, 'wood', .02); b.soft(-w/2, w/2, -1, 1, .26, .54, 'fab_w', .15, 12); b.soft(-w/2-.05, w/2+.05, -1.05, .42, .30, .61, 'fab_b', .16, 14); [b.soft(x-.34, x+.34, .55, .98, .5, .7, 'fab_w', .5) for x in (-w/4, w/4)]; b.soft(-w/2-.06, w/2+.06, -.95, -.45, .32, .64, 'fab_y', .16, 12)
def tv(b): b.box(-.9, .9, -.2, .2, .08, .48, 'wood_l', .01); [b.box(x+.01, x+.58, -.215, -.2, .11, .45, 'wood_w', .004) for x in (-.9, -.3, .3)]; b.box(-.7, .7, .02, .06, .56, 1.38, 'plastic_k', .008); b.card(-.685, .685, .575, 1.365, .019, 'screen', 3); b.box(-.25, .25, -.08, .12, .48, .5, 'plastic_k'); b.box(-.04, .04, .02, .06, .5, .6, 'plastic_k')
def lamp_floor(b): b.cyl(0, 0, 0, .025, .15, 'p_black', 20); b.cyl(0, 0, .02, 1.45, .012, 'p_black', 8); b.cyl(0, 0, 1.4, 1.7, .2, 'fab_w', 24, .14, cap=False); b.soft(-.05, .05, -.05, .05, 1.48, 1.6, 'lamp', 1, 6)
def kitchen(b, L=3.4):
    """plan de travail le long du mur (dos à y=0, façade vers -y)"""
    b.box(-L/2, L/2, -.58, 0, .1, .87, 'wood_w'); b.box(-L/2, L/2, -.52, 0, 0, .1, 'p_black'); n = round(L/.57); q = L/n; b.box(-L/2, L/2, -.63, 0, .87, .91, 'wood_l', .006); b.face([(-L/2, -.004, .91), (L/2, -.004, .91), (L/2, -.004, 1.5), (-L/2, -.004, 1.5)], 'metro')
    for i in range(n):
        x = -L/2+i*q
        if i == 1: b.box(x+.01, x+q-.01, -.6, -.58, .14, .84, 'plastic_k', .005); b.box(x+.05, x+q-.05, -.606, -.6, .22, .62, 'glass_car'); b.tube([(x+.06, -.63, .7), (x+q-.06, -.63, .7)], .01, 'chrome'); b.box(x+.02, x+q-.02, -.56, -.06, .91, .918, 'glass_car'); [b.cyl(x+u, y, .918, .92, .085, 'plastic_k', 20) for u in (.15, .41) for y in (-.2, -.43)]; b.box(x+.02, x+q-.02, -.45, 0, 1.55, 1.62, 'metal', .01); b.box(x+q/2-.13, x+q/2+.13, -.28, 0, 1.6, 2.4, 'metal', .01); b.cyl(x+.42, -.2, .92, 1.04, .1, 'chrome', 20); b.cyl(x+.42, -.2, 1.04, 1.05, .105, 'p_black', 20)
        else:
            b.box(x+.006, x+q-.006, -.6, -.58, .13, .85, 'wood_w', .004); b.tube([(x+q-.05, -.62, .68), (x+q-.05, -.62, .80)], .006, 'chrome', 6); b.box(x, x+q, -.34, 0, 1.5, 2.25, 'wood_w'); b.box(x+.005, x+q-.005, -.36, -.34, 1.505, 2.245, 'wood_w', .004); b.tube([(x+q-.05, -.38, 1.55), (x+q-.05, -.38, 1.67)], .006, 'chrome', 6)
    x = L/2-.95; b.box(x-.28, x+.28, -.5, -.12, .905, .914, 'metal', .003); b.box(x-.25, x+.25, -.47, -.15, .9145, .9155, 'glass_car'); b.tube([(x, -.07, .91), (x, -.07, 1.17), (x, -.13, 1.23), (x, -.24, 1.2), (x, -.25, 1.14)], .013, 'chrome')
    for i in range(3): b.cyl(-L/2+.12+i*.1, -.12, .91, 1.06+.03*i, .042, 'wood_l' if i % 2 else 'p_cream', 14)
    b.soft(L/2-.35, L/2-.27, -.25, -.17, .92, 1., 'p_red', 1, 7); b.soft(L/2-.28, L/2-.20, -.3, -.22, .92, 1., 'p_yellow', 1, 7)
def fridge(b): b.box(-.32, .32, -.3, .33, .03, 1.82, 'metal', .015); b.box(-.315, .315, -.35, -.305, .05, .68, 'metal', .012); b.box(-.315, .315, -.35, -.305, .70, 1.81, 'metal', .012); [b.tube([(-.25, -.39, a), (-.25, -.39, c)], .011, 'chrome') for a, c in ((.35, .62), (.78, 1.25))]
def toilet(b): b.soft(-.19, .19, -.42, .12, .12, .42, 'ceramic', .7); b.soft(-.1, .1, -.2, .2, 0, .3, 'ceramic', .5, 8); b.box(-.2, .2, .08, .26, .4, .78, 'ceramic', .03); b.soft(-.2, .2, -.44, .08, .40, .45, 'plastic_w', .7, 8); b.cyl(0, .17, .78, .79, .03, 'chrome')
def sink(b): b.box(-.4, .4, -.24, .22, .12, .78, 'wood_l', .01); b.box(-.42, .42, -.27, .23, .78, .86, 'ceramic', .02); b.cyl(0, -.04, .855, .862, .17, 'metal', 24); b.tube([(0, .15, .86), (0, .15, 1.), (0, .02, 1.02), (0, 0, .97)], .013, 'chrome'); b.box(-.35, .35, .2, .23, 1.15, 1.95, 'p_black', .008); b.face([(-.335, .198, 1.165), (.335, .198, 1.165), (.335, .198, 1.935), (-.335, .198, 1.935)], 'mirror'); b.box(-.3, .3, .1, .2, 2., 2.05, 'lamp', .01)
def shower(b): b.box(-.45, .45, -.45, .45, 0, .08, 'ceramic', .02); b.box(-.45, .45, -.455, -.445, .08, 2.05, 'glass'); [b.box(x-.015, x+.015, -.465, -.435, .08, 2.05, 'chrome') for x in (-.45, .45)]; b.tube([(0, .42, 1.), (0, .42, 2.1), (0, .1, 2.15)], .012, 'chrome'); b.cyl(0, .1, 2.11, 2.14, .11, 'chrome', 20)
def bench(b, w=1.6): [b.box(-w/2, w/2, -.24+i*.1, -.16+i*.1, .43, .46, 'deck', .006) for i in range(5)]; [b.box(-w/2, w/2, .27+i*.025, .295+i*.025, .54+i*.12, .62+i*.12, 'deck', .006) for i in range(3)]; [(b.box(x-.025, x+.025, -.24, .27, .38, .43, 'p_black', .005), b.box(x-.025, x+.025, -.22, -.17, 0, .4, 'p_black', .005), b.box(x-.025, x+.025, .24, .29, 0, .55, 'p_black', .005), b.tube([(x, .27, .5), (x, .345, .9)], .02, 'p_black', 6)) for x in (-w/2+.2, w/2-.2)]
def prod(b, x0, x1, y, z, h, d=.2, kind=None):
    """rangée de produits face à -y"""
    x = x0
    while x < x1-.06:
        k = kind or rng.choice('bbcct'); c = rng.randrange(64); w = {'b': rng.uniform(.12, .2), 'c': .075, 't': .085}[k]; hh = min(h, {'b': rng.uniform(.18, .3), 'c': .115, 't': .27}[k]); n = max(1, int(rng.uniform(.25, .5)/w)); u, v = (c % 8)/8, 1-(c//8+1)/8; E = .125
        for _ in range(n):
            if x+w > x1: return
            if rng.random() > .05:
                if k == 'b':
                    b.face([(x, y, z), (x+w, y, z), (x+w, y, z+hh), (x, y, z+hh)], 'products', [(u, v), (u+E, v), (u+E, v+E), (u, v+E)])
                    for q in ([(x, y+d, z), (x, y, z), (x, y, z+hh), (x, y+d, z+hh)], [(x+w, y, z), (x+w, y+d, z), (x+w, y+d, z+hh), (x+w, y, z+hh)], [(x, y, z+hh), (x+w, y, z+hh), (x+w, y+d, z+hh), (x, y+d, z+hh)]): b.face(q, 'products', [(u+.01, v+.004), (u+.03, v+.004), (u+.03, v+.02), (u+.01, v+.02)])
                else:
                    r = w*.47; N = 10; ring = lambda zz, rr: [(x+w/2+rr*math.cos(2*math.pi*i/N), y+r+rr*math.sin(2*math.pi*i/N), zz) for i in range(N)]
                    lv = [(0, r), (hh, r)] if k == 'c' else [(0, r), (hh*.62, r), (hh*.82, r*.35), (hh, r*.35)]
                    for (za, ra), (zb, rb) in zip(lv, lv[1:]):
                        A, B = ring(z+za, ra), ring(z+zb, rb)
                        for i in range(N): j = (i+1) % N; f = lambda i: ((i-N*.5) % N)/N; ua, ub = u+E*(i % N)/N*.999, u+E*(i+1)/N*.999; b.face([A[i], A[j], B[j], B[i]], 'products', [(ua, v+E*za/hh), (ub, v+E*za/hh), (ub, v+E*zb/hh), (ua, v+E*zb/hh)], True)
                    b.face(ring(z+hh, lv[-1][1]), 'chrome' if k == 'c' else 'p_white')
            x += w+.006
def gondola(b, L=4.):
    b.box(-L/2, L/2, -.42, .42, 0, .12, 'p_black', .01); b.box(-L/2, L/2, -.02, .02, .1, 1.62, 'p_cream'); [b.box(x, x+.03, -.42, .42, .1, 1.66, 'p_gray', .008) for x in (-L/2-.03, L/2)]
    for s in (0, 180):
        with b.push(a=s):
            for i in range(4): z = .12+i*.38; b.box(-L/2, L/2, -.40, -.02, z, z+.025, 'p_white'); b.box(-L/2, L/2, -.412, -.40, z-.01, z+.035, 'p_yellow' if i % 2 else 'p_white'); prod(b, -L/2+.02, L/2-.02, -.38, z+.025, .32)
def cooler(b, L=2.4):
    n = round(L/.8); b.box(-L/2, L/2, .3, .36, 0, 2.1, 'p_white'); [b.box(x, x+.04, -.36, .36, 0, 2.1, 'p_black', .006) for x in (-L/2, L/2-.04)]; b.box(-L/2, L/2, -.36, .36, 0, .18, 'p_black', .01); b.box(-L/2, L/2, -.36, .36, 1.95, 2.15, 'p_black', .01); b.box(-L/2+.05, L/2-.05, -.3, -.24, 1.93, 1.95, 'lamp_c'); b.text('FRAIS', 0, 2.05, -.37, .13, 'sign_w', .01)
    for i in range(5): z = .22+i*.34; b.box(-L/2+.04, L/2-.04, -.25, .3, z, z+.015, 'chrome'); prod(b, -L/2+.06, L/2-.06, -.24, z+.015, .29, .3, 't' if i in (1, 2, 3) else 'c')
    for i in range(n): x = -L/2+i*L/n; b.box(x+.03, x+L/n-.03, -.352, -.345, .2, 1.93, 'glass'); [b.box(a, a+.03, -.365, -.335, .18, 1.95, 'p_black') for a in (x+.01, x+L/n-.04)]; b.tube([(x+.1, -.4, .9), (x+.1, -.4, 1.35)], .011, 'chrome', 6)
def checkout(b): b.box(-1.1, 1.1, -.35, .35, 0, .95, 'wood_l', .015); b.box(-1.14, 1.14, -.39, .39, .95, .99, 'p_black', .008); b.push(.2, 0, .24, 180); monitor(b, .75, 7); b.pop(); b.box(-.2, .25, -.05, .3, .99, 1.09, 'plastic_k', .01); b.box(-.62, -.48, -.25, -.1, .99, 1.12, 'plastic_k', .01); [b.box(-1.05+i*.28, -.8+i*.28, -.37, -.35, .1+j*.27, .13+j*.27, 'p_white') for i in range(7) for j in range(3)]; [prod(b, -1.05, 1.05, -.42, .13+j*.27, .16, .05, 'b') for j in range(3)]
# ---------- rue
def streetlight(b): b.cyl(0, 0, 0, .5, .13, 'p_black', 12, .10); b.cyl(0, 0, .5, 7.2, .085, 'p_black', 12, .055); b.tube([(0, 0, 7.1), (0, -.3, 7.6), (0, -1., 7.85), (0, -1.9, 7.9)], .045, 'p_black'); b.box(-.14, .14, -2.4, -1.75, 7.84, 7.95, 'p_black', .03); b.box(-.1, .1, -2.35, -1.85, 7.825, 7.84, 'lamp'); b.box(-.09, .09, -.09-.03, -.1, .6, .95, 'p_gray', .01)
def signal(b, state=0):
    b.cyl(0, 0, 0, .3, .16, 'p_black', 12, .12); b.cyl(0, 0, 0, 5.8, .08, 'p_black', 12, .06); b.tube([(0, 0, 5.6), (0, -2, 5.85), (0, -5., 5.95)], .055, 'p_black')
    def head(x, y, z):
        b.box(x-.17, x+.17, y-.02, y+.2, z-.5, z+.5, 'p_yellow', .03); b.box(x-.28, x+.28, y+.2, y+.215, z-.62, z+.62, 'p_black')
        for i, c in enumerate(('lamp_r', 'lamp_a', 'lamp_g')): zz = z+.31-i*.31; b.cyl(zz, x, y-.03, y-.02, .115, c if i == state else 'void', 20, axis='y') if 0 else b.push(x, y, zz) and (b.face([(.115*math.cos(t), -.022, .115*math.sin(t)) for t in [2*math.pi*k/20 for k in range(20)]], c if i == state else 'glass_car'), [b.face([(.13*math.cos(t), -.02, .13*math.sin(t)), (.13*math.cos(t), -.2, .13*math.sin(t)), (.13*math.cos(t2), -.2, .13*math.sin(t2)), (.13*math.cos(t2), -.02, .13*math.sin(t2))], 'p_black') for t, t2 in [(math.pi*k/8, math.pi*(k+1)/8) for k in range(8)]], b.pop())
    b.push(0, -4.8, 5.35, 90); head(0, 0, 0); b.pop(); b.push(.0, 0, 3.4, 90); head(0, -.32, 0); b.pop(); b.box(-.12, .12, -.2, -.08, 1., 1.3, 'p_yellow', .02)
def hydrant(b): b.cyl(0, 0, 0, .06, .17, 'p_red', 16); b.cyl(0, 0, .06, .55, .105, 'p_red', 16); b.soft(-.13, .13, -.13, .13, .48, .74, 'p_red', 1, 8); b.cyl(0, 0, .72, .79, .03, 'p_red', 6); b.cyl(0, .42, -.2, .2, .055, 'p_yellow', 12, axis='x'); b.cyl(0, .42, -.2, 0, .075, 'p_yellow', 12, axis='y')
def bin_(b): b.cyl(0, 0, .04, .85, .26, 'p_green', 20, .29); b.cyl(0, 0, .85, .9, .31, 'p_black', 20); b.soft(-.29, .29, -.29, .29, .8, 1.08, 'p_black', .8, 8); [b.box(.27*math.cos(t)-.012, .27*math.cos(t)+.012, .27*math.sin(t)-.012, .27*math.sin(t)+.012, .06, .84, 'p_black') for t in [i*.449 for i in range(14)]]
def dumpster(b): b.box(-1, 1, -.55, .55, .15, 1.2, 'p_green', .03); [b.box(x-.03, x+.03, -.6, -.55, .15, 1.2, 'p_green', .01) for x in (-.9, -.45, 0, .45, .9)]; b.box(-1.02, 0, -.58, .58, 1.2, 1.25, 'plastic_k', .015); b.push(.51, .55, 1.22, M=Matrix.Translation((.51, .55, 1.22)) @ Matrix.Rotation(-.35, 4, 'X')); b.box(-.5, .5, -1.13, 0, 0, .05, 'plastic_k', .015); b.pop(); [b.soft(x-.25, x+.3, -.35, .3, .95, 1.4, 'rubber', .9, 7) for x in (.3, .65)]; [b.cyl(y, .08, x-.03, x+.03, .08, 'rubber', 12, axis='x') for x in (-.85, .85) for y in (-.4, .4)]
def newsbox(b, c='p_blue'): b.box(-.24, .24, -.2, .2, .25, 1.05, c, .02); b.box(-.19, .19, -.21, -.2, .55, .98, 'glass_car'); b.card(-.16, .16, .6, .95, -.213, 'posters', 7); [b.box(x-.02, x+.02, -.15, .15, 0, .25, 'p_black') for x in (-.18, .18)]
def busstop(b):
    [b.box(x-.04, x+.04, y-.04, y+.04, 0, 2.5, 'p_black', .006) for x in (-2, 0, 2) for y in (.6,)]; [b.box(x-.04, x+.04, -.64, -.56, 0, 2.5, 'p_black', .006) for x in (-2, 2)]; b.box(-2.15, 2.15, -.85, .75, 2.5, 2.6, 'p_black', .02); [b.box(a, a+1.9, .595, .605, .25, 2.4, 'glass') for a in (-1.95, .05)]
    b.push(-.6, .25); bench(b, 1.8); b.pop(); b.push(2, 0, 0, 90); b.box(-.6, .6, -.07, .07, .4, 2.2, 'p_black', .02); b.card(-.54, .54, .48, 2.12, -.072, 'screen', 6); b.card(-.54, .54, .48, 2.12, .072, 'screen', 3, flip=True); b.pop(); b.box(-.7, .7, -.86, -.85, 2.53, 2.58, 'sign_w')
def ac(b): b.box(-.4, .4, -.32, .1, 0, .5, 'p_white', .015); [b.box(-.36, .36, -.33, -.32, .06+i*.06, .08+i*.06, 'p_gray') for i in range(7)]; [b.box(x-.02, x+.02, -.28, .1, -.05, 0, 'p_gray') for x in (-.3, .3)]
def hvac(b): b.box(-1.1, 1.1, -.8, .8, .15, 1.4, 'metal', .03); [(b.cyl(x, 0, 1.4, 1.5, .42, 'p_gray', 24), b.cyl(x, 0, 1.5, 1.505, .37, 'void', 24), [b.box(x-.37, x+.37, y-.006, y+.006, 1.505, 1.52, 'metal') for y in (-.24, -.12, 0, .12, .24)]) for x in (-.52, .52)]; [b.box(-1., 1., -.815, -.8, .3+i*.12, .34+i*.12, 'p_gray') for i in range(8)]; [b.box(x-.06, x+.06, -.8, .8, 0, .15, 'p_black') for x in (-.8, .8)]; b.tube([(1.1, .2, .7), (1.8, .2, .7), (1.8, .2, 0)], .18, 'metal', 12)
def watertank(b): [b.box(x-.08, x+.08, y-.08, y+.08, 0, 2.6, 'p_black') for x in (-1, 1) for y in (-1, 1)]; [b.tube([(x, y, .2), (-x, y, 2.4)], .03, 'p_black', 6) for x in (-1, 1) for y in (-1, 1)]; b.box(-1.4, 1.4, -1.4, 1.4, 2.6, 2.75, 'wood'); b.cyl(0, 0, 2.75, 5.4, 1.45, 'deck', 32); [b.cyl(0, 0, z, z+.05, 1.47, 'p_black', 32) for z in (3., 3.6, 4.2, 4.8)]; b.cyl(0, 0, 5.4, 6.4, 1.6, 'p_brown', 32, .05)
def tree(b, seed=1, h=7., leaves=5200, mt='leaf'):
    r = random.Random(seed); tips = []
    def br(p, d, L, rad, k):
        pts = [p]
        for i in range(4): d = (d+Vector((r.gauss(0, .13), r.gauss(0, .13), .05 if k else 0))).normalized(); p = p+d*L/4; pts.append(p)
        b.tube(pts, rad, 'bark', 10 if k == 0 else 5, rad*.6)
        if k >= 2: tips.extend(pts[1:])
        if k < 4:
            for j in range(4 if k == 0 else 3): a = j*2.1+r.random()*1.5; ax = d.cross(Vector((math.cos(a), math.sin(a), .1))).normalized(); br(p, (Matrix.Rotation(r.uniform(.4, .85), 3, ax) @ d), L*r.uniform(.6, .8), rad*.58, k+1)
    br(Vector((0, 0, 0)), Vector((0, 0, 1)), h*.36, h*.022, 0); c = Vector((0, 0, h*.68))
    for i in range(leaves):
        p = r.choice(tips)+Vector([r.gauss(0, .24) for _ in 'xyz']); n = ((p-c).normalized()+Vector([r.gauss(0, .5) for _ in 'xyz'])+Vector((0, 0, .5))).normalized(); t = n.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized(); s = n.cross(t); l = r.uniform(.09, .16); w = l*.42
        b.face([p-t*l, p+s*w-n*.015, p+t*l, p-s*w-n*.015], mt if r.random() < .72 else 'leaf2')
# ---------- voiture
def car(b, c='car_red', kind='sedan', police=False, taxi=False):
    """avant vers +x"""
    suv = kind == 'suv'; L = 2.32 if not suv else 2.4; dz = .16 if suv else 0; W = .92 if not suv else .97
    X = np.array([-L, -L+.06, -L+.35, -1.5, -.6, .5, 1.05, 1.7, L-.35, L-.08, L]); f = lambda y: PC(X, np.array(y, float))
    top = f([.80, .90, .97, .98, .96, .945, .935, .89, .83, .74, .60]) if not suv else f([.9, 1.02, 1.05, 1.03, 1.02, 1.01, 1.0, .98, .94, .86, .70]); wid = f([.80, .90, .97, 1, 1, 1, 1, .985, .93, .83, .72]); bot = f([.42, .30, .24, .2, .19, .19, .19, .2, .22, .26, .34])
    P = np.linspace(0, 1, 9); sy = PC(P, [.93, .985, 1, 1, .985, .955, .86, .5, 0]); sz = PC(P, [0, .10, .32, .55, .76, .93, 1, 1.015, 1.025])
    half = np.linspace(0, 1, 27); xs = np.linspace(-L, L, 109); wh = [(-1.42, .335+dz*.3), (1.42, .335+dz*.3)]; wr = .335+dz*.3
    def S(x, p, o=0.): zb, zt = float(bot(x))+dz, float(top(x))+dz*.6; return (x, (W*float(wid(x))*float(sy(p))+o), zb+(zt-zb)*float(sz(p)))
    inarch = lambda x, z: any((x-wx)**2+(z-wz)**2 < (wr+.075)**2 for wx, wz in wh)
    for s in (1, -1):
        G = [[(lambda q: (q[0], s*q[1], q[2]))(S(x, p)) for p in half] for x in xs]
        # arches de roue : on rabat les points de la caisse sur le cercle
        for wx, wz in wh:
            R = wr+.075
            for row in G:
                for j in range(18):
                    x, y, z = row[j]; d2 = R*R-(x-wx)**2
                    if d2 > 0 and z < wz+math.sqrt(d2) and abs(y) > .55*W: row[j] = (x, y, wz+math.sqrt(d2)+j*.0006)
        b.grid(G if s > 0 else [r[::-1] for r in G], c)
        for e, st in ((0, 1), (-1, -1)): b.face([p for p in (G[e] if st*s < 0 else G[e][::-1])]+[(G[e][0][0], 0, G[e][0][2])] if 0 else ([*G[e], (G[e][0][0], 0, G[e][0][2])][::-1 if st*s > 0 else 1]), c)
    b.box(-L+.3, L-.3, -W*.8, W*.8, .2+dz, .32+dz, 'rubber')
    # habitacle
    if suv: bx0, bx1, tx0, tx1, zt = -2.28, 1.12, -2.02, .18, 1.78
    else: bx0, bx1, tx0, tx1, zt = -1.92, 1.12, -1.18, .12, 1.44
    nf, ns = 6, 22; T = np.linspace(0, 1, 9)
    def ring(t):
        x0, x1 = bx0+(tx0-bx0)*t, bx1+(tx1-bx1)*t; w = W*(.90-.17*t-.03*t*t); zb = lambda x: float(top(np.clip(x, -L, L)))+dz*.6-.012; pts = []
        zz = lambda x: zb(x)*(1-t)+(zt-.05)*t; cr = .10
        for i in range(nf+1): y = -w+cr+(2*w-2*cr)*i/nf; pts.append((x1+.10*(1-(y/w)**2), y, zz(x1)))
        for i in range(ns+1): x = x1-.06-(x1-x0-.12)*i/ns; pts.append((x, w+.02*math.sin(math.pi*i/ns), zz(x)))
        for i in range(nf+1): y = w-cr-(2*w-2*cr)*i/nf; pts.append((x0-.06*(1-(y/w)**2), y, zz(x0)))
        for i in range(ns+1): x = x0+.06+(x1-x0-.12)*i/ns; pts.append((x, -w-.02*math.sin(math.pi*i/ns), zz(x)))
        return pts
    G = [ring(t) for t in T]; a1, a2, a3 = nf+1, nf+ns+2, 2*nf+ns+3
    def gm(i, j):
        if i == 0 or i == len(T)-2: return c
        if j < nf or a2 <= j < a2+nf: return 'glass_car'
        k = j-a1 if a1 <= j < a1+ns else j-a3 if a3 <= j < a3+ns else -1
        if k < 0: return c
        if j >= a3: k = ns-1-k
        return c if k < 1 or k >= ns-(1 if suv else 2) else ('rubber' if k == 10 or (suv and k == 16) else 'glass_car')
    b.grid(G, gm, True, True); top_ = G[-1]; cx = (tx0+tx1)/2
    b.grid([[(cx+(p[0]-cx)*k, p[1]*k, zt-.05+.055*(1-k**4)) for p in top_] for k in (1, .96, .88, .7, .4, .01)], c, True, True)
    # joints de portes, poignées, optiques
    def strip(pts, w, mt, s, o=.004):
        for (x0, p0), (x1, p1) in zip(pts, pts[1:]):
            dx, dp = x1-x0, p1-p0; l = math.hypot(dx, dp*.7) or 1; ox, op = -dp*.7/l*w, dx/l*w/.7; q = [S(x0-ox, p0-op, o), S(x1-ox, p1-op, o), S(x1+ox, p1+op, o), S(x0+ox, p0+op, o)]; q = [(a, s*yy, z) for a, yy, z in q]; b.face(q if s < 0 else q[::-1], mt)
    for s in (1, -1):
        for x in ((.98, -.12, -1.02) if not suv else (.98, -.1, -1.02)): strip([(x-(.10 if x < -1 and i > 2 else 0)*0, .12+i*.09) for i in range(7)], .0045, 'rubber', s)
        strip([(x, .14) for x in np.linspace(-1.0, .98, 14)], .005, 'rubber', s); strip([(x, .33) for x in np.linspace(-.98, .96, 14)], .018, 'plastic_k' if suv else 'rubber', s, .008)
        for x in (.02, -.88): q = S(x, .56, .012); b.soft(x-.10, x+.10, s*q[1]-.018, s*q[1]+.018, q[2]-.018, q[2]+.018, 'chrome' if not suv else 'plastic_k', .6, 6)
        q = S(.82, .74); b.soft(.70, .90, s*(q[1]+.02), s*(q[1]+.22), q[2]+.06, q[2]+.20, c, .6, 8); b.box(.78, .82, s*(q[1]-.08), s*(q[1]+.06), q[2]+.06, q[2]+.10, 'plastic_k')
        b.soft(L-.30, L-.012, *sorted((s*.34, s*.70)), .53+dz, .70+dz, 'head', .5, 10)
        b.box(-L-.008, -L+.02, s*.36, s*.72, .68+dz, .80+dz, 'tail', .012)
    b.box(L-.05, L+.012, -.38, .38, .36+dz, .55+dz, 'plastic_k', .015); [b.box(L+.008, L+.018, -.36, .36, .385+dz+i*.035, .395+dz+i*.035, 'chrome') for i in range(5)]; b.box(L-.14, L+.03, -.66, .66, .24+dz, .33+dz, 'plastic_k', .03); b.box(-L-.03, -L+.14, -.70, .70, .30+dz, .42+dz, 'plastic_k', .03)
    for x, a in ((L+.02, 90), (-L-.012, -90)): b.push(x, 0, 0, a); b.box(-.26, .26, -.012, .004, .44+dz, .55+dz, 'plastic_w', .004); b.text('NV-%03d' % rng.randrange(100, 999), 0, .495+dz, -.014, .085, 'p_blue', .002); b.pop()
    for wx, wz in wh:
        for s in (1, -1):
            y0, y1 = s*(W-.235), s*(W-.02); prof = [(.19, 0), (.30, 0), (wr, .03), (wr, .18), (.30, .215), (.235, .21), (.225, .15)]
            b.grid([[(wx+r*math.cos(t), y0+(y1-y0)*q/.215, wz+r*math.sin(t)) for t in [2*math.pi*k/28*(-s) for k in range(28)]] for r, q in prof], lambda i, j: 'rubber' if i < 4 else 'chrome', True, True)
            yy = s*(W-.07); b.cyl(wx, wz, min(yy-s*.02, yy-s*.05), max(yy-s*.02, yy-s*.05), .23, 'void', 24, axis='y')
            for k in range(5):
                t = 2*math.pi*k/5+.3; e, n_ = Vector((math.cos(t), 0, math.sin(t))), Vector((-math.sin(t), 0, math.cos(t))); o = Vector((wx, yy, wz)); q = [o+e*.03-n_*.045, o+e*.232-n_*.032, o+e*.232+n_*.032, o+e*.03+n_*.045]; b.face(q if s > 0 else q[::-1], 'chrome')
            b.cyl(wx, wz, min(yy, yy+s*.015), max(yy, yy+s*.015), .055, 'metal', 14, axis='y')
            # fond de passage de roue
            b.grid([[(wx+(wr+.074)*math.cos(t), s*yv, wz+(wr+.074)*math.sin(t)) for t in [math.pi*k/12-.1 for k in range(14)]] for yv in (W*.99, W*.6)], 'rubber')
    zr = zt+.01
    if police:
        b.box(-.68, -.42, -.55, .55, zr, zr+.03, 'plastic_k', .01); b.box(-.66, -.44, -.54, -.06, zr+.03, zr+.11, 'lamp_r', .02); b.box(-.66, -.44, .06, .54, zr+.03, zr+.11, 'neon_b', .02)
        for s in (1, -1):
            for i in range(24): x0, x1 = -.98+i*.0808, -.98+(i+1)*.0808; q = [(a, s*y, z) for a, y, z in (S(x0, .16, .003), S(x1, .16, .003), S(x1, .72, .003), S(x0, .72, .003))]; b.face(q if s < 0 else q[::-1], 'p_white')
            b.push(0, s*(W*1.006), 0, 0 if s < 0 else 180); b.text('POLICE', 0, .60+dz*.6, -.004, .26, 'p_blue', .004); b.pop()
    if taxi: b.box(-.65, -.45, -.3, .3, zr, zr+.16, 'sign_w', .03); b.push(-.44, 0, 0, 90); b.text('TAXI', 0, zr+.08, -.006, .13, 'p_black', .003); b.pop()
