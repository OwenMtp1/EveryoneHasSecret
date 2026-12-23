"""Étages complets dans une enveloppe existante : rangées de pièces meublées, couloirs, escalier, ascenseur, dalles.
Repère local : façade principale en y=0, x de 0 à Lg, fond en y=Dp."""
POOL = dict(
    logement=(('salon', 'chambre', 'cuisine', 'chambre', 'salon', 'enfant'), ('bain', 'chambre', 'enfant', 'cuisine', 'bureau', 'bain')), hotel=(('hotel', 'hotel', 'hotel', 'suite'), ('hotel',)*3), bureaux=(('openspace', 'reunion', 'direction', 'openspace'), ('bureau', 'sanitaires', 'serveurs', 'archives', 'bureau', 'cafeteria')),
    police=(('police_bureaux', 'briefing', 'direction', 'reunion'), ('archives', 'sanitaires', 'serveurs', 'bureau', 'labo')), sport=(('gym', 'gym', 'reunion'), ('vestiaire', 'sanitaires', 'bain', 'bureau')), panorama=(('restaurant', 'bar', 'direction', 'conseil'), ('cuisine_pro', 'sanitaires', 'archives', 'bureau')))
def rangee(n, pool, g, avant=None):
    L, k = [], 0; pool = [p for p in pool if p in PIECES]
    while n > 0:
        C__ = [p for p in pool if PIECES[p][0] <= n and p != avant] or [p for p in PIECES if PIECES[p][0] == 1 and p in ('chambre', 'bureau', 'archives')]; p = C__[(k+g.randrange(2)) % len(C__)]; k += 1; L.append(p); n -= PIECES[p][0]; avant = p
    return L
def larg(L, w): return [(t, w*(1 if t == 'ESC' else PIECES[t][0])) for t in L]
def etages_(genre, ne, n, esc, w, graine, mid=False, haut=None):
    """programme de ne étages : [(rangée façade, rangée fond, rangée centrale)]"""
    g = random.Random(graine); R = []
    for e in range(ne):
        q = haut if haut and e == ne-1 else genre; av, ar = POOL[q]; k = e % 3; av = av[k:]+av[:k]; ar = ar[k:]+ar[:k]
        R.append((larg(rangee(n, av, g), w), larg(rangee(esc, ar, g)+['ESC']+rangee(n-esc-1, ar[::-1], g), w), larg(rangee(n, ('sanitaires', 'archives', 'serveurs', 'cafeteria', 'reunion', 'bureau'), g), w) if mid else None))
    return R
def porte_asc(b, x0, w, etq):
    """porte palière centrée dans un pan de largeur w, façade vers -y"""
    c = x0+w/2; b.box(x0, x0+w, 0, .12, 0, H_, 'mur_creme'); b.box(c-.6, c+.6, -.04, 0, 0, 2.3, 'inox', .01); [b.box(q, q+.53, -.055, -.04, .02, 2.15, 'inox', .004) for q in (c-.535, c+.005)]; b.box(c-.25, c+.25, -.05, 0, 2.38, 2.54, 'p_black', .01); b.push(c, -.055); b.text(etq, 0, 2.46, 0, .11, 'neon_o', .004); b.pop(); b.box(c-.72, c-.65, -.03, 0, 1.05, 1.25, 'p_black', .005)
def cage(b, w, z, H, R, monte=True, etq=''):
    """cage d'escalier et ascenseur, repère d'une pièce : porte y=0, fond y=R"""
    ws = w-1.5; b.push(0, 0, z); part(b, 0, .06, ws+.08, .06, H_, 'mur_blanc', 'mur_creme', [(.12, ws-.07, 0, 2.6)], None); b.box(0, .06, 0, R, 0, H, 'mur_blanc', 0, 'x'); b.box(ws, ws+.08, 0, R, 0, H, 'mur_blanc'); b.box(w-.06, w, 0, R, 0, H, 'mur_blanc')
    if monte: escalier_(b, ws, 0, H, 'x'); R > RD+.02 and b.box(.06, ws, RD, R, H/2-.16, H/2, 'concrete')
    else: b.tube([(.1, 1.52, 1.), (ws/2, 1.52, 1.)], .025, 'p_black', 6); [b.box(q-.01, q+.01, 1.51, 1.53, 0, 1., 'p_black') for q in np.arange(.12, ws/2, .13)]; b.face([(0, R, H_), (ws, R, H_), (ws, 0, H_), (0, 0, H_)], 'mur_blanc')
    porte_asc(b, ws+.04, w-ws-.04, etq); b.box(0, w, 0, .12, H_, H-.1, 'mur_creme'); b.pop()
def rects(x0, x1, y0, y1, trous):
    """rectangle moins des trous alignés"""
    if not trous: return [(x0, x1, y0, y1)] if x1-x0 > .02 and y1-y0 > .02 else []
    a, c, d, e = trous[0]; a, c, d, e = max(a, x0), min(c, x1), max(d, y0), min(e, y1)
    if c <= a or e <= d: return rects(x0, x1, y0, y1, trous[1:])
    return [r for q in ((x0, x1, y0, d), (x0, x1, e, y1), (x0, a, d, e), (c, x1, d, e)) for r in rects(*q, trous[1:])]
def salon_etage(b): P(b, 0, .85, 0, chesterfield, 2.1); P(b, 0, -.35, 0, table, 1.1, .6, .42); P(b, 1.7, .9, 0, plant, 1.4); P(b, -1.7, .9, 0, lamp_floor)
def paire_bancs(b): P(b, 0, .3, 0, banc_attente, 3); P(b, 1.35, .3, 0, plant, 1.2)
SALONS = {}
def meuble_palier(nom, fn):
    if nom not in SALONS: SALONS[nom] = mk('logement_'+nom, fn, '12_logements')
    return SALONS[nom]
def plateau(b, Lg, Dp, z0, H, prog, bas=None, sy=1., sol='moq_gris', contour=None, noyau=None, sol_bas=None, num0=1, esc_bas=True, etq_bas='RDC'):
    """prog : étages ; bas : altitude du rez-de-chaussée relié (ou None) ; contour : fonction z -> points de la dalle (tours rondes) ; noyau : (x0, x1) gaine d'ascenseur dans la rangée de façade"""
    R = RD*sy; yb = Dp-R; nb = 0; u_e, w_e = next((sum(q[1] for q in ar[:i]), ar[i][1]) for av, ar, mid in prog[:1] for i in range(len(ar)) if ar[i][0] == 'ESC'); ws = w_e-1.5; Zs = []
    def pose_m(t, M): q = put(module(t), '12_logements', 0, 0); q.matrix_world = b.M @ M
    sc = lambda w, t: Matrix.Diagonal((w/(PIECES[t][0]*RW), sy, 1, 1)); TR = Matrix.Translation; PI_ = Matrix.Rotation(math.pi, 4, 'Z'); gm = random.Random(len(prog)*7)
    if bas is not None and esc_bas: b.push(u_e, yb, 0); cage(b, w_e, bas, z0-bas, R, True, etq_bas); b.pop(); Zs.append(bas)
    for e, (av, ar, mid) in enumerate(prog):
        z = z0+e*H; trou = [(u_e, u_e+ws+.08, yb+1.5, Dp)] if e or (bas is not None and esc_bas) else []
        for q in rects(0, Lg, 0, Dp, trou): b.box(*q, z-.12, z+.004, 'mur_blanc', 0, '', sol)
        if contour: # couronne entre le plan rectangulaire et la façade courbe
            C__ = contour(z); K = len(C__); cx, cy = Lg/2, Dp/2
            def bord(p):
                dx, dy = p[0]-cx, p[1]-cy; k = min(cx/abs(dx) if abs(dx) > 1e-6 else 9e9, cy/abs(dy) if abs(dy) > 1e-6 else 9e9); return (cx+dx*k, cy+dy*k)
            E_ = sorted(C__+[(cx+s*cx*1.4, cy+t*cy*1.4) for s in (1, -1) for t in (1, -1)], key=lambda p: math.atan2(p[1]-cy, p[0]-cx)); P_ = []
            for p in E_: # aux angles du rectangle, on projette sur le contour
                if p in C__: P_.append(p); continue
                a = math.atan2(p[1]-cy, p[0]-cx); q = min(C__, key=lambda c_: abs((math.atan2(c_[1]-cy, c_[0]-cx)-a+math.pi) % (2*math.pi)-math.pi)); r = math.hypot(q[0]-cx, q[1]-cy); P_.append((cx+r*math.cos(a), cy+r*math.sin(a)))
            for i in range(len(P_)):
                p, q = P_[i], P_[(i+1) % len(P_)]; c, d = bord(p), bord(q); b.face([(*c, z+.004), (*p, z+.004), (*q, z+.004), (*d, z+.004)], sol); b.face([(*d, z+H-.13), (*q, z+H-.13), (*p, z+H-.13), (*c, z+H-.13)], 'ceiling')
        u = 0
        for t, w in av:
            if t == 'NOYAU': b.push(u, 0, z); b.box(.06, w-.06, 0, R-.02, 0, H-.1, 'mur_creme'); b.push(w, R, 0, 180); porte_asc(b, 0, w, str(e+num0)); b.pop(); b.pop()
            else: pose_m(t, TR((u+w, R, z)) @ PI_ @ sc(w, t)); nb += 1
            u += w
        u = 0
        for t, w in ar:
            if t != 'ESC': pose_m(t, TR((u, yb, z)) @ sc(w, t)); nb += 1
            u += w
        b.push(u_e, yb, 0); cage(b, w_e, z, H, R, e+1 < len(prog), str(e+num0)); b.pop()
        bandes = [(R, yb)]
        if mid:
            ym = (Dp-R)/2; bandes = [(R, ym), (ym+R, yb)]; u = 0
            for t, w in mid: pose_m(t, TR((u, ym, z)) @ sc(w, t)); nb += 1; u += w
            b.box(0, Lg, ym+R-.01, ym+R+.09, z, z+H-.12, 'mur_creme')
        for i, (y0, y1) in enumerate(bandes):
            b.face([(0, y1, z+H_), (Lg, y1, z+H_), (Lg, y0, z+H_), (0, y0, z+H_)], 'ceiling'); k = max(2, round(Lg/5)); [b.box(Lg*(j+.5)/k-.5, Lg*(j+.5)/k+.5, (y0+y1)/2-.09, (y0+y1)/2+.09, z+H_-.03, z+H_-.004, 'lamp_c') for j in range(k)]
            if y1-y0 > 4.2: o = meuble_palier('salon_etage', salon_etage); k = int(Lg//7); [setattr(put(o, '12_logements', 0, 0), 'matrix_world', b.M @ TR((Lg*(j+.5)/k, (y0+y1)/2, z+.006)) @ Matrix.Rotation(math.pi*((j+e) % 2), 4, 'Z')) for j in range(k)]
            elif y1-y0 > 3.: o = meuble_palier('paire_bancs', paire_bancs); [setattr(put(o, '12_logements', 0, 0), 'matrix_world', b.M @ TR((Lg*q, y0+(y1-y0)*.5, z+.006)) @ Matrix.Rotation(math.pi*((j+e) % 2), 4, 'Z')) for j, q in enumerate((.22, .78))]
            else: P(b, .5, (y0+y1)/2, 0, plant, 1.2, z=z) if not contour else None
        Zs.append(z+.01)
    v = b.M @ Vector((u_e+ws+.77, yb-.8, 0))
    if noyau is None: ASC.append(dict(p=[round(v.x, 2), round(v.y, 2)], z=[round((b.M @ Vector((0, 0, q))).z, 3) for q in Zs], n=[0 if bas is not None and esc_bas and i == 0 else i+num0-(1 if bas is not None and esc_bas else 0) for i in range(len(Zs))]))
    print('plateau', len(prog), 'étages', nb, 'pièces', flush=True); return Zs, nb
