"""Meubles réalistes de modeles/objets6.blend à la place des formes simples. Exécuté à la fin de objets3d.py puis de objets4.py (mêmes noms de fonctions, mêmes emprises)."""
_R6 = random.Random(606); _anc = dict(bed=globals().get('bed'), tv=globals().get('tv'), distributeur=globals().get('distributeur'), cabinet=globals().get('cabinet'), casiers=globals().get('casiers'))
def F6(b, s, w, d, h, x=0, y=0, z=0, a=0): D3 = DIMS[s]; O3(b, s, x, y, a, z, (w/D3[0], d/D3[1], h/D3[2]))
def bed(b, w=1.6):
    if w > 1.2: F6(b, 'lit_double', w+.42, 2.28, .98) if _R6.random() < .6 else _anc['bed'](b, w)
    else: F6(b, 'lit_fer', w+.1, 2.08, 1.12) if _R6.random() < .35 else (F6(b, 'lit_simple', w, 2.08, .56))
def fridge(b): F6(b, 'frigo', .70, .68, 1.80)
def toilet(b): O3(b, 'wc', 0, -.07)
def sink(b): F6(b, 'lavabo', .86, .52, 1.02, 0, -.02)
def shower(b): F6(b, 'douche', .94, .94, 2.14)
def tv(b): b.box(-.9, .9, -.2, .2, .08, .48, 'wood_l', .01); [b.box(x+.01, x+.58, -.215, -.2, .11, .45, 'wood_w', .004) for x in (-.9, -.3, .3)]; F6(b, 'tele_plate', 1.3, .3, .80, 0, 0, .48)
def office_chair(b, c='fab_k'): O3(b, 'chaise_bureau' if _R6.random() < .6 else 'chaise_bureau_b', 0, 0, _R6.uniform(-25, 25))
def fontaine(b): O3(b, 'fontaine_eau')
def cabinet(b, w=.9, h=1.3, d=.45, n=4, c='p_gray'):
    if c in ('wood', 'wood_l') or h < .6 or h > 1.6: return _anc['cabinet'](b, w, h, d, n, c)
    k = max(1, round(w/.52)); [F6(b, 'classeur', w/k-.01, d, h, -w/2+(i+.5)*w/k) for i in range(k)]
def casiers(b, n=4, c='p_blue'):
    x = -n*.2
    while n >= 3: F6(b, 'casier_0', 1.19, .46, 1.92, x+.6, -.23); x += 1.2; n -= 3
    for i in range(int(n)): F6(b, 'casier_1', .395, .46, 1.92, x+.2, -.23); x += .4
def lamp_floor(b): O3(b, 'lampadaire_int'); ball(b, 0, 0, 1.47, .05, 'lampe_ch')
def livres_(b, w): F6(b, 'biblio', w, .36, 2.25, 0, -.18)
def sofa(b, w=2.1, c='fab_g'): F6(b, 'canape_cuir' if c == 'cuir_brown' else 'canape_clair' if _R6.random() < .4 else 'canape_gris', w, .95, .82)
def chesterfield(b, w=2., c='cuir_brown'): (O3(b, ('modern_arm_chair_01', 'mid_century_lounge_chair', 'ArmChair_01')[_R6.randrange(3)], k=.95) if c == 'cuir_green' else F6(b, 'canape_cuir', w, .92, .80))
def distributeur(b, c='p_red', cell=5): q = _R6.random(); _anc['distributeur'](b, c, cell) if q < .3 else F6(b, 'distri_cafe', .72, .70, 1.86) if q < .6 else F6(b, 'distri_boissons', .95, .82, 1.98)
def cuisinette(b): F6(b, 'cuisine_evier', 1.94, .64, 1.2)
def imprimante(b): F6(b, 'photocopieur', .66, .60, 1.12)
