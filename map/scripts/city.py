"""Construit le quartier 01. Usage : python3 city.py [--glb]"""
import sys
from lieux import *
import json
bpy.ops.wm.read_factory_settings(use_empty=True)
C = {n: coll(n) for n in ('01_rues', '02_commissariat', '03_superette', '04_immeuble_appartement', '05_immeubles', '06_mobilier_urbain', '07_vehicules', '08_vegetation', '09_arriere_plan', '10_lumieres', '11_objets')}
Z = .15  # niveau trottoir
SIDES = lambda x0, x1, y0, y1: dict(S=(x1, y0, 180, x1-x0), N=(x0, y1, 0, x1-x0), E=(x1, y1, -90, y1-y0), W=(x0, y0, 90, y1-y0))
def light(x, y, z, w, sx, sy, col=(1, .93, .82)):
    l = bpy.data.lights.new('plafonnier', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, w, col; o = bpy.data.objects.new('plafonnier', l); C['10_lumieres'].objects.link(o); o.location = (x, y, z)
MUR = {cafe: 'w_diner', bar: 'w_bar', barbier: 'w_barber', tatoueur: 'w_tattoo', laverie: 'w_laundry', banque: 'w_banque', boxe: 'w_boxe', hotel: 'w_hotel', disquaire: 'w_disc'}
for _n, _c in (('mur_blanc', 'e9e6de'), ('mur_creme', 'ece2cd')): m(_n, 'mur_lisse', _c, 3.)
def vide(b, L): pass  # vitrine ouverte : la boutique et le hall sont dans zones/quartiers.py (q13)
MUR[vide] = 'mur_blanc'
def decoupe(x0, x1, y0, y1, t):
    """rectangle moins un trou (x0, x1, y0, y1)"""
    return [q for q in ((x0, x1, y0, t[2]), (x0, x1, t[3], y1), (x0, t[0], t[2], t[3]), (t[1], x1, t[2], t[3])) if q[1]-q[0] > .02 and q[3]-q[2] > .02]
def baies(k, x0, x1, y0, y1, L, s, plat):
    """positions des fenêtres d'un étage ouvert : deux par pièce en façade, couloirs seulement en pignon. -> liste (u, factice)"""
    if k in plat['face']+dict(S='N', N='S', E='W', W='E')[plat['face']]: w = (L-.6)/plat['n']; return [(.3+(i+q)*w, False) for i in range(plat['n']) for q in ((.5,) if s['ww'] > 2 else (.27, .73))]
    f = plat['face']; q = [(a, c) for a, c in plat['bandes']] if (f, k) in (('S', 'W'), ('N', 'E'), ('E', 'S'), ('W', 'N')) else [(L-c, L-a) for a, c in plat['bandes']]; h = s['ww']/2
    v = [((a+c)/2, False) for a, c in q if c-a < 4.4]+[(a+(c-a)*t, False) for a, c in q if c-a >= 4.4 for t in ((.27, .73) if s['ww'] < 2 else (.5,))]; nb = max(1, round((L-.8)/s['bay'])); return v+[(u, True) for u in [(j+.5)*L/nb for j in range(nb)] if all(u+h < a-.1 or u-h > c+.1 for a, c in q)]
_rw = random.Random(31); m('store_c', 'mur_lisse', 'd9cfb8', 2.); m('store_g', 'mur_lisse', '9a958c', 2.); m('store_v', 'shutter', 'd8d5cc', .9, metal=0.); m('voilage', 'fabric', 'e4ddcf', .5)
# ---------- éléments de façade (repère u, n, z)
def window(b, u0, u1, z0, z1, fr='p_white', sash=True, sill='concrete', fake=True, lintel=None, nv=1):
    f = .055; [b.box(u, u+f, -.17, -.10, z0, z1, fr, .006) for u in (u0, u1-f)]; [b.box(u0+f, u1-f, -.17, -.10, z, z+f, fr, .006) for z in (z0, z1-f)]
    if sash: b.box(u0+f, u1-f, -.165, -.115, (z0+z1)/2-.025, (z0+z1)/2+.025, fr, .004)
    for i in range(1, nv): u = u0+(u1-u0)*i/nv; b.box(u-.025, u+.025, -.165, -.11, z0+f, z1-f, fr)
    b.face([(u1-f, -.138, z0+f), (u0+f, -.138, z0+f), (u0+f, -.138, z1-f), (u1-f, -.138, z1-f)], 'verre_ext'); b.face([(u0+f, -.142, z0+f), (u1-f, -.142, z0+f), (u1-f, -.142, z1-f), (u0+f, -.142, z1-f)], 'verre_int')
    if sill: b.box(u0-.08, u1+.08, -.12, .07, z0-.09, z0, sill, .012)
    if not fake and z1-z0 > .9 and u1-u0 < 4.3: # stores, voilages et rideaux derrière les vraies fenêtres
        for i in range(max(1, nv if u1-u0 > 1.6 else 1)):
            n_ = max(1, nv if u1-u0 > 1.6 else 1); a, c = u0+f+(u1-u0-2*f)*i/n_, u0+f+(u1-u0-2*f)*(i+1)/n_; q_ = _rw.random(); h_ = z1-(z1-z0)*_rw.choice((.22, .35, .5, .7, .95))
            if q_ < .30: b.box(a+.01, c-.01, -.205, -.198, h_, z1-.03, _rw.choice(('store_c', 'store_c', 'store_g')), 0, 'xX')
            elif q_ < .46: b.box(a+.01, c-.01, -.215, -.20, h_, z1-.03, 'store_v', 0, 'xX')
            elif q_ < .62: [b.grid([[(p_+w_*k_/5, -.21+.02*math.sin(k_*2.2), z_) for k_ in range(6)] for z_ in (z0+.04, z1-.04)], 'voilage', True) for p_, w_ in ((a, (c-a)*.3), (c-(c-a)*.3, (c-a)*.3))]
    if lintel: b.box(u0-.12, u1+.12, -.05, .035, z1, z1+.2, lintel, .01)
    if fake:
        d = -.75; k = rng.random(); lit = rng.random() < .22; q = lambda a, c, e, g, n, mt: b.face([(c, n, e), (a, n, e), (a, n, g), (c, n, g)], mt)
        q(u0-.3, u1+.3, z0-.3, z1+.3, d, rng.choice(['plaster', 'plaster_t', 'plaster_g']) if lit else 'void'); b.face([(u0-.3, d, z0-.05), (u1+.3, d, z0-.05), (u1+.3, -.2, z0-.05), (u0-.3, -.2, z0-.05)], 'wood')
        if lit: b.box((u0+u1)/2-.12, (u0+u1)/2+.12, d+.02, d+.22, z1-.35, z1-.2, 'lamp', .02)
        if k < .45:  # rideaux
            c = rng.choice(['fab_w', 'fab_w', 'fab_g', 'fab_y']); w = (u1-u0)*rng.uniform(.18, .42)
            for a, e in ((u0, u0+w), (u1-w, u1)): N = 14; b.grid([[(a+(e-a)*i/N, -.24+.025*math.sin(i*1.9), z) for i in range(N+1)] for z in (z0, z1)], c)
        elif k < .75: h = (z1-z0)*rng.uniform(.25, .95); n = max(3, int(h/.05)); [b.face([(u1-f, -.20, z1-i*.05), (u0+f, -.20, z1-i*.05), (u0+f, -.235, z1-.035-i*.05), (u1-f, -.235, z1-.035-i*.05)][::-1], 'p_cream') for i in range(n)]
def shopfront(b, L, H, name, tint='p_black', door=None, awn='fab_r', back=True, sgn='sign_w', prop=None, m0=.5, wallm='brick_tan', inner=None, cell=5):
    """vitrine sur toute la largeur, retourne rien ; back=True -> pièce factice de 3 m"""
    a, c, top = m0, L-m0, 3.05; du = door if door is not None else L/2; ops = [(a, c, 0, top)]; b.wall(L, H, wallm, inner, .3, ops, cap=False)
    us = [a]+[du-.6, du+.6]+[c]
    for s0, s1 in ((a, du-.6), (du+.6, c)):
        n = max(1, round((s1-s0)/1.9)); b.box(s0, s1, -.22, -.06, 0, .5, tint, .015); [b.box(s0+(i+.08)*(s1-s0)/n, s0+(i+.92)*(s1-s0)/n, -.06, -.045, .09, .42, tint, .01) for i in range(n)]
        for i in range(n+1): u = s0+(s1-s0)*i/n; b.box(u-.035, u+.035, -.19, -.08, .5, top, tint, .008)
        b.box(s0, s1, -.19, -.08, 2.45, 2.52, tint, .006); b.box(s0, s1, -.19, -.08, top-.07, top, tint, .006); b.face([(s1, -.13, .5), (s0, -.13, .5), (s0, -.13, top), (s1, -.13, top)], 'glass')
    [b.box(u-.04, u+.04, -.22, -.05, 0, top, tint, .008) for u in (du-.6, du+.6)]; b.box(du-.6, du+.6, -.2, -.07, 2.2, 2.28, tint); b.face([(du+.6, -.13, 2.28), (du-.6, -.13, 2.28), (du-.6, -.13, top), (du+.6, -.13, top)], 'glass')
    if back: glassdoor(b, du-.56, .56*2, 2.18, 0, tint)
    b.box(.15, L-.15, 0, .16, top+.08, top+.78, tint, .02); b.box(.1, L-.1, 0, .24, top+.78, top+.86, tint, .02); b.text(name, -L/2, top+.43, -.17, .42, sgn, .04) if 0 else (b.push(L/2, .165, 0, 180), b.text(name, 0, top+.42, -.02, min(.52, 1.25*L/len(name)*.95), sgn, .04), b.pop())
    [(b.tube([(u, .2, top+.9), (u, .55, top+1.05), (u, .62, top+.92)], .018, 'p_black', 6), b.cyl(u, .62, top+.82, top+.93, .09, 'p_black', 12, .03), b.cyl(u, .62, top+.81, top+.822, .07, 'lamp', 10)) for u in np.arange(1, L-.4, 2.2)]
    if awn:
        n = int(L/.3); w = (L-.4)/n
        for i in range(n): u = .2+i*w; c_ = awn if i % 2 else 'fab_w'; b.face([(u+w, .1, top+.05), (u, .1, top+.05), (u, 1.15, top-.45), (u+w, 1.15, top-.45)][::-1], c_); b.face([(u+w, 1.15, top-.45), (u, 1.15, top-.45), (u, 1.15, top-.66), (u+w, 1.15, top-.66)][::-1], c_)
        [b.tube([(u, .05, top-.5), (u, 1.13, top-.46)], .015, 'p_black', 6) for u in (.22, L-.22)]
    if back:
        d = -3.4; b.face([(0, d, 0), (L, d, 0), (L, -.2, 0), (0, -.2, 0)], 'tile'); b.face([(L, d, 0), (0, d, 0), (0, d, H), (L, d, H)], 'plaster_t'); b.face([(.32, d, 0), (.32, -.3, 0), (.32, -.3, H), (.32, d, H)], 'plaster'); b.face([(L-.32, d, 0), (L-.32, -.3, 0), (L-.32, -.3, H), (L-.32, d, H)], 'plaster'); b.face([(0, d, top+.3), (L, d, top+.3), (L, -.3, top+.3), (0, -.3, top+.3)], 'plaster')
        [b.box(u-.5, u+.5, -1.9, -1.7, top+.2, top+.24, 'lamp') for u in np.arange(1.3, L-.8, 2.4)]
        for u in np.arange(1.2, L-1, 2.1):
            if abs(u-du) < 1.1: continue
            b.push(u, -1.6, 0, 180); (prop or table)(b, *([.9, .7, .75] if prop is None else [])); b.pop()
        for u in np.arange(1., L-1.5, 2.4): b.push(u+.5, d+.18, 0, 180); shelf(b, 1.5, 2.3, .3, 5, 'wood_l'); b.pop()
        b.push(m0+1., -.128, 0, 180); b.card(-.35, .35, .9, 1.6, -.002, 'posters', cell); b.pop()
def glassdoor(b, u, w, h, ang=0, tint='p_black', hinge=0):
    """porte vitrée battante, gonds en u (hinge=0) ou u+w (1) ; ang = ouverture vers l'intérieur"""
    b.push(u if not hinge else u+w, -.13, 0, -ang if not hinge else 180+ang); k = 1
    [b.box(x, x+.08, -.025, .025, .01, h, tint, .006) for x in (0, w-.08)]; b.box(.08, w-.08, -.025, .025, .01, .22, tint, .006); b.box(.08, w-.08, -.025, .025, h-.09, h, tint, .006); b.box(.08, w-.08, -.004, .004, .22, h-.09, 'glass'); [b.tube([(w-.13, y*.7, .85), (w-.13, y, .9), (w-.13, y, 1.3), (w-.13, y*.7, 1.35)], .012, 'chrome', 6) for y in (-.07, .07)]; b.pop()
def part(b, x0, y0, x1, y1, h, ma, mb=None, ops=(), leaf='wood_l', ang=95, frame='wood_w', side=1):
    """cloison 12 cm ; ops=[(u0,u1,z0,z1)] ; si z0=0 : huisserie + porte ouverte (leaf=None -> passage)"""
    L = math.hypot(x1-x0, y1-y0); b.push(x0, y0, 0, math.degrees(math.atan2(y1-y0, x1-x0))); b.push(0, .06); b.wall(L, h, ma, mb or ma, .12, ops, cap=True, ends=True); b.pop()
    for s in (1, -1):  # plinthes
        cuts = sorted([(o[0], o[1]) for o in ops if o[2] == 0]); u = 0
        for a, c in cuts+[(L, L)]:
            if a-u > .05: b.box(u, a, s*.06, s*.075, 0, .09, frame)
            u = c
    for a, c, z0, z1 in ops:
        [b.box(u, u+.05, -.08, .08, z0, z1, frame, .006) for u in (a, c-.05)]; b.box(a, c, -.08, .08, z1-.05, z1, frame, .006)
        if z0 == 0 and leaf:
            b.push(a+.05, .06*side, 0, ang*side); w = c-a-.1; b.box(0, w, -.02, .02, .01, z1-.055, leaf, .004); [b.box(.12, w-.12, y, y+.004, p, q, leaf, .002) for y in (-.024, .02) for p, q in ((.2, .95), (1.1, z1-.25))]; [(b.cyl(w-.07, 1.02, y, y+.05, .012, 'chrome', 8, axis='y'), b.box(w-.19, w-.06, y+(.04 if y > 0 else 0), y+(.055 if y > 0 else .015), 1.01, 1.035, 'chrome', .004)) for y in (.02, -.07)]; b.pop()
        elif z0 > 0: b.box(a, c, -.08, .08, z0, z0+.05, frame, .006); b.box(a+.05, c-.05, -.004, .004, z0+.05, z1-.05, 'glass')
    b.pop()
def ceiling_panels(b, x0, x1, y0, y1, z, nx, ny, w=60, real=True):
    for i in range(nx):
        for j in range(ny): x = x0+(x1-x0)*(i+.5)/nx; y = y0+(y1-y0)*(j+.5)/ny; on = rng.random() > .22; b.box(x-.6, x+.6, y-.15, y+.15, z-.03, z, 'lamp_c' if on else 'papier'); b.box(x-.63, x+.63, y-.18, y+.18, z-.02, z, 'p_white'); real and on and light(x, y, z-.05+Z, w*.5, 1.2, .3, (.95, 1, .93))
def slab(b, x0, x1, y0, y1, z, mt): b.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mt)
def ceil(b, x0, x1, y0, y1, z, mt): b.face([(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], mt)
def fire_escape(b, u, z0, fh, n):
    W, D_ = 3.4, 1.15
    for i in range(n):
        z = z0+i*fh; [b.box(u-W/2, u+W/2, .05+k*.1, .09+k*.1, z-.03, z, 'p_black') for k in range(11)]; [b.box(x-.03, x+.03, 0, D_+.05, z-.09, z-.03, 'p_black') for x in (u-W/2+.05, u, u+W/2-.05)]
        for zz in (.5, 1.0): b.tube([(u-W/2, 0, z+zz), (u-W/2, D_, z+zz), (u+W/2, D_, z+zz), (u+W/2, 0, z+zz)], .018, 'p_black', 6)
        [b.box(x-.008, x+.008, D_-.008, D_+.008, z, z+1, 'p_black') for x in np.arange(u-W/2, u+W/2+.01, .17)]; [b.tube([(x, 0, z-.9), (x, D_, z-.06)], .02, 'p_black', 6) for x in (u-W/2+.05, u+W/2-.05)]
        if i < n-1:
            s = 1 if i % 2 else -1; [b.tube([(u-s*1.2, y, z), (u+s*1.2, y, z+fh)], .025, 'p_black', 6) for y in (.55, 1.05)]; [b.box(u-s*1.2+s*2.4*k/12-.1, u-s*1.2+s*2.4*k/12+.1, .55, 1.05, z+fh*k/12-.012, z+fh*k/12, 'p_black') for k in range(1, 12)]
    b.tube([(u+1.3, .5, z0-2.2), (u+1.3, .5, z0)], .02, 'p_black', 6); b.tube([(u+1.3, .9, z0-2.2), (u+1.3, .9, z0)], .02, 'p_black', 6); [b.tube([(u+1.3, .5, z0-2.1+k*.3), (u+1.3, .9, z0-2.1+k*.3)], .012, 'p_black', 6) for k in range(7)]
def roof(b, x0, x1, y0, y1, H, wallm, trim, extras=True, tank=False):
    slab(b, x0+.3, x1-.3, y0+.3, y1-.3, H, 'gravel')
    for k, (x, y, a, L) in SIDES(x0, x1, y0, y1).items(): b.push(x, y, H, a); b.wall(L, .85, wallm, wallm, .3, cap=False); b.box(-.06, L+.06, -.36, .10, .85, .97, trim, .02); b.pop()
    if extras:
        cx, cy = (x0+x1)/2, (y0+y1)/2; b.push(x0+(x1-x0)*.28, cy, H, 90*rng.randrange(2)); hvac(b); b.pop(); b.box(cx+1.5, cx+4.3, cy-1.4, cy+1.6, H, H+2.5, wallm, 0, 'z', 'concrete'); b.box(cx+2.2, cx+3.2, cy-1.44, cy-1.4, H, H+2.1, 'p_gray', .01); [b.cyl(cx-2+i*.9, y1-2, H, H+.9, .09, 'metal', 10) for i in range(3)]
        b.tube([(cx-1, cy+2, H), (cx-1, cy+2, H+4)], .025, 'metal', 6); [b.tube([(cx-1-w, cy+2, H+h), (cx-1+w, cy+2, H+h)], .012, 'metal', 6) for w, h in ((.6, 3.8), (.5, 3.5), (.4, 3.2))]
        if tank: b.push(x0+3.2, y1-3.2, H); watertank(b); b.pop()
STY = dict(  # mur, encadrement, menuiserie, travée, l×h fenêtre, allège, guillotine, vantaux
    brick=dict(w='brick_red', t='concrete', f='p_white', bay=2.9, ww=1.15, wh=1.75, zs=.75, sash=True, nv=1), modern=dict(w='concrete_d', t='concrete_d', f='p_black', bay=3.1, ww=2.75, wh=2.1, zs=.7, sash=False, nv=3), stone=dict(w='stone', t='concrete', f='p_black', bay=3., ww=1.25, wh=2., zs=.55, sash=False, nv=2), stucco=dict(w='stucco', t='stucco', f='wood', bay=3.3, ww=1.3, wh=1.6, zs=.85, sash=False, nv=2))
def upper(b, L, n, fh, s, fake=lambda u, i: True, inner=lambda i: None, acs=.1, start=0, fen=None):
    nb = max(1, round((L-.8)/s['bay'])); q = L/nb
    for i in range(start, n):
        b.push(0, 0, i*fh); us = [(j+.5)*q for j in range(nb)]; pl = fen(i) if fen else None; us = [u for u, _ in pl] if pl else us; fx = dict(pl) if pl else {}; ops = [(u-s['ww']/2, u+s['ww']/2, s['zs'], s['zs']+s['wh']) for u in us]; b.wall(L, fh, s['w'], inner(i), .3, ops, cap=False, reveal=s['t'] if s['w'] != 'concrete_d' else None)
        for u, o in zip(us, ops):
            fk = fx.get(u, fake(u, i)); window(b, *o, s['f'], s['sash'], s['t'], fk, s['t'] if s['sash'] or s['w'] == 'stone' else None, s['nv'])
            if fk and rng.random() < acs: b.push(u, .02, o[2], 180); ac(b); b.pop()
            if rng.random() < .55: b.push(u, .012, 0, 180); b.card(-.75, .75, o[2]-1.0, o[2]-.09, 0, 'd_grime'); b.pop()
            if s['w'].startswith('stucco') and i and rng.random() < .3: b.box(u-1.1, u+1.1, 0, .9, -.05, .08, 'concrete', .02); b.tube([(u-1.05, 0, 1.05), (u-1.05, .86, 1.05), (u+1.05, .86, 1.05), (u+1.05, 0, 1.05)], .02, 'p_black', 6); [b.box(x-.008, x+.008, .85, .87, .08, 1.05, 'p_black') for x in np.arange(u-1.05, u+1.06, .13)]
        b.pop()
def building(name, x0, x1, y0, y1, n, sty, shops=None, fh=3.3, gh=4.1, wall=None, tank=False, fesc=None, blind='', acs=.1, props=None, awn='fab_r', tint='p_black', plat=None, portes={}):
    s = dict(STY[sty]); s['w'] = wall or s['w']; b = MB(name, C['05_immeubles']); b.push(0, 0, Z); shops = shops or {}
    for k, (x, y, a, L) in SIDES(x0, x1, y0, y1).items():
        b.push(x, y, 0, a)
        if k in blind: b.wall(L, gh+fh*n, s['w'], None, .3, cap=False); b.pop(); continue
        if k in shops:
            nm = [t if isinstance(t, tuple) else (t, 1, None) for t in shops[k]]; tot = sum(t[1] for t in nm); u0 = 0
            for i, (t, wt, fn) in enumerate(nm):
                q = L*wt/tot; b.push(u0, 0, 0); u0 += q; aw = [awn, None, 'fab_b'][(i+len(name)) % 3]; tn = tint if i % 2 == 0 else 'p_green'
                if fn is garage: facade_garage(b, q, gh, t, s['w'])
                else: shopfront(b, q, gh, t, tn, q*.5, aw, fn is None, prop=props, wallm=s['w'], cell=5+(i % 2), inner=MUR.get(fn))
                if fn: fn is not garage and glassdoor(b, q*.5-.56, 1.12, 2.18, 92, tn); b.push(q, 0, 0, 180); fn(b, q); b.pop()
                b.pop()
        else:
            nb = max(1, round(L/5)); q = L/nb; pq = portes.get(k, ()); ops = [((j+.5)*q-.8, (j+.5)*q+.8, 1.1, 2.9) for j in range(nb)]; ops = [o for o in ops if all(o[1] < p-.1 or o[0] > p+1.4 for p in pq)]; b.wall(L, gh, s['w'], 'mur_blanc' if plat else None, .3, ops+[(p, p+1.3, 0, 2.4) for p in pq], cap=False); arr = plat and k == dict(S='N', N='S', E='W', W='E')[plat['face']]; [window(b, *o, s['f'], False, s['t'], not plat, None, 2) for o in ops]; [(glassdoor(b, p+.02, 1.26, 2.3, 95, 'p_black'), b.box(p-.3, p+1.6, 0, 1., 2.55, 2.68, 'p_black', .02), b.box(p-.1, p+1.4, .2, .9, 2.535, 2.55, 'lamp_c')) for p in pq]
            if rng.random() < .8 and not pq: b.push(L*.5+q*.5 if nb % 2 else L*.5, 0, 0); b.box(-.55, .55, -.05, .03, 0, 2.2, 'p_gray', .01); b.box(-.6, .6, 0, .05, 2.2, 2.28, 'p_black'); b.pop()
        b.box(0, L, 0, .12, gh-.16, gh+.04, s['t'], .02); b.push(0, 0, gh); upper(b, L, n, fh, s, inner=(lambda i: 'mur_blanc') if plat else (lambda i: None), acs=acs, fen=(lambda i, k=k, L=L: baies(k, x0, x1, y0, y1, L, s, plat)) if plat else None)
        if sty in ('brick', 'stone'): b.box(-.2, L+.2, 0, .32, n*fh-.35, n*fh+.02, s['t'], .04); [b.box(u-.07, u+.07, 0, .26, n*fh-.62, n*fh-.35, s['t'], .02) for u in np.arange(.4, L, .8)]
        if sty == 'modern': jj = [.3+j*(L-.6)/plat['n'] for j in range(plat['n']+1)] if plat and k in 'SN' else [j*L/round(L/3.1) for j in range(round(L/3.1)+1)]; [b.box(j-.12, j+.12, 0, .28, -.1, n*fh, 'p_black', .01) for j in jj if not (plat and k not in 'SN' and any(abs(j-u) < 1.6 for u, f_ in baies(k, x0, x1, y0, y1, L, s, plat) if not f_))]
        if fesc == k: fire_escape(b, L*.5, 0, fh, n)
        b.pop(); b.cyl(.25, .1, .1, gh+n*fh, .055, 'p_gray', 8); b.pop()
    roof(b, x0, x1, y0, y1, gh+n*fh, s['w'], s['t'], tank=tank); b.pop(); return b.build()
# ================= RUES
b = MB('plaine', C['01_rues']); slab(b, -1500, 1500, -1500, 1500, -.012, 'asphalt'); b.build(); b = MB('chaussee', C['01_rues']); slab(b, -82, 82, -67, 67, 0, 'asphalt'); g = 'paint_line'
def line(x0, x1, y0, y1, mt='paint_line', z=.004): slab(b, x0, x1, y0, y1, z, mt)
for s in (1, -1):
    [line(*sorted((s*13.5, s*75)), y, y+.12, 'paint_yel') for y in (-.2, .08)]; [line(*sorted((s*x, s*(x+3))), y-.06, y+.06) for x in range(17, 74, 6) for y in (3.4, -3.4) if False]; [line(x, x+.1, *sorted((s*16, s*60)), 'paint_yel') for x in (-.15, .05)]
    [line(*sorted((s*9.6, s*12.4)), y, y+.5) for y in np.arange(-6.6, 6.5, 1.)]; [line(x, x+.5, *sorted((s*11.6, s*14.4))) for x in np.arange(-5.1, 5, 1.)]; line(*sorted((s*13.1, s*13.5)), *sorted((-s*.2, -s*6.8)) if s < 0 else (.2, 6.8)); line(*((.2, 5.3) if s < 0 else (-5.3, -.2)), *sorted((s*15.1, s*15.5)))
    for t in (1, -1): [line(s*x-.05, s*x+.05, *sorted((t*4.8, t*7))) for x in np.arange(20, 72, 6.)]
for i in range(26): b.flat(rng.uniform(-70, 70), rng.uniform(-6, 6), *[rng.uniform(1.2, 3)]*2, .006+i*.0001, rng.choice(['d_oil', 'd_oil', 'd_crack', 'd_crack']), rng.uniform(0, 360))
for i in range(12): b.flat(rng.uniform(-4.5, 4.5), rng.choice([-1, 1])*rng.uniform(16, 58), *[rng.uniform(1.2, 2.6)]*2, .009+i*.0001, rng.choice(['d_oil', 'd_crack']), rng.uniform(0, 360))
for x, y in ((-6, 2), (24, -2.2), (2, 25), (-38, 2.1), (-2, -30), (50, 1.8), (1, 1)): None
def block(x0, x1, y0, y1, r=3.2, w=.18):
    c = [(x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180), (x1-r, y0+r, 270)]; ring = lambda o, z: [(cx+(r+o)*math.cos(math.radians(a+k*11.25)), cy+(r+o)*math.sin(math.radians(a+k*11.25)), z) for cx, cy, a in c for k in range(9)]
    A, B_, D2, E_ = ring(-w, Z), ring(-.02, Z), ring(0, Z-.02), ring(0, 0); n = len(A); b.face(A, 'sidewalk')
    for P, Q in ((B_, A), (D2, B_), (E_, D2)): [b.face([P[i], P[(i+1) % n], Q[(i+1) % n], Q[i]], 'curb') for i in range(n)]
for sx in (1, -1):
    for sy in (1, -1): block(*sorted((sx*5.5, sx*76)), *sorted((sy*7, sy*61)))
b.build()
# ================= COMMISSARIAT  x 9..35  y 11..29
def commissariat():
    x0, x1, y0, y1, gh, fh = 9, 35, 11, 29, 4.2, 3.4; b = MB('commissariat', C['02_commissariat']); b.push(0, 0, Z); s = dict(STY['stone'], bay=3.25, ww=1.5, wh=1.9, w='stone'); pb = 'w_police'
    for k, (x, y, a, L) in SIDES(x0, x1, y0, y1).items():
        b.push(x, y, 0, a)
        if k == 'S': wn = [(u-1.1, u+1.1, .9, 3.) for u in (1.9, 5.6, 19.9, 23.8)]+[(u-1., u+1., .5, 3.) for u in (9.6, 16.4)]; ops = wn+[(11.9, 14.1, 0, 2.6)]
        elif k == 'E': wn = [(12.1, 14.1, .9, 3.), (15., 17., .9, 3.)]; ops = wn+[(8.4, 9.6, 0, 2.2)]
        elif k == 'W': wn = [(1.5, 3.5, .9, 3.), (4.6, 6.6, .9, 3.)]; ops = wn
        else: wn = [(u-.7, u+.7, 2.2, 3.) for u in (2., 5.2, 8.4, 18.5, 23.5)]; ops = wn
        b.wall(L, gh, 'stone', 'w_police', .3, ops, cap=False); [window(b, *o, 'p_black', False, 'concrete', False, 'concrete' if k != 'N' else None, 2) for o in wn]
        b.box(0, L, 0, .06, 0, .55, 'concrete_d', .02) if k in 'NW' else [b.box(p, q, 0, .06, 0, .5, 'concrete_d', .02) for p, q in (((0, 11.8), (14.2, 26)) if k == 'S' else ((0, 8.3), (9.7, 18)))]
        b.box(0, L, 0, .14, gh-.2, gh+.05, 'concrete', .02); b.push(0, 0, gh); upper(b, L, 1, fh, s, inner=lambda i: 'mur_blanc', acs=0, fen=lambda i, k=k, L=L: baies(k, x0, x1, y0, y1, L, dict(s, ww=1.5), dict(face='S', n=6, bandes=[(5.7, 12.3)]))); b.box(-.25, L+.25, 0, .38, fh-.3, fh+.02, 'concrete', .04); b.pop()
        if k == 'S':
            glassdoor(b, 11.92, 1.08, 2.5, 88); glassdoor(b, 13., 1.08, 2.5, 88, hinge=1); b.box(10.9, 15.1, 0, 2.2, 3.1, 3.35, 'concrete', .03); b.box(11., 15., .1, 2.1, 3.085, 3.1, 'lamp_c'); [b.cyl(u, 1.85, 0, 3.1, .16, 'concrete', 20) for u in (11.2, 14.8)]
            b.box(10.9, 15.1, 2.2, 2.26, 3.05, 3.85, 'p_blue', .02); b.push(13, 2.27, 0, 180); b.text('POLICE', 0, 3.45, -.01, .62, 'sign_w', .05); b.pop(); b.push(13, .02, gh, 180); b.text('COMMISSARIAT DU 1er DISTRICT', 0, -.52, -.03, .36, 'p_black', .04); b.pop()
            for u in (11.45, 14.55): b.box(u-.06, u+.06, 0, .16, 2.1, 2.5, 'p_black', .01); b.soft(u-.13, u+.13, .1, .36, 2.1, 2.5, 'neon_b', .6, 8)
            b.tube([(18.2, .1, gh+.6), (18.2, 1.7, gh+2.9)], .03, 'metal'); b.grid([[(18.2-.03*math.sin(i), .55+1.1*j/6*1+.02*i, gh+1.25+1.6*j/6-i*.17) for j in range(7)] for i in range(7)], 'fab_b')
        if k == 'E': b.push(8.45, -.13, 0, -100); b.box(0, 1.1, -.025, .025, .01, 2.15, 'p_gray', .006); b.pop(); b.push(9, .02, 0, 180); b.text('PERSONNEL', 0, 2.42, -.01, .17, 'p_black', .01); b.pop()
        b.pop()
    H = 3.3; F = lambda *a: slab(b, *a); a, c, d, e = x0+.3, x1-.3, y0+.3, y1-.3
    F(a, 17, d, 19, .004, 'carpet'); F(17, 27, y0, 19, .004, 'terrazzo'); F(27, c, d, 19, .004, 'plancher_use'); F(a, x1, 19, 21, .004, 'lino_old'); F(a, 19, 21, e, .004, 'beton_huile'); F(19, 24.5, 21, e, .004, 'beton_huile'); F(24.5, c, 21, e, .004, 'lino_old'); [ceil(b, *q, H, 'plafond_use') for q in decoupe(a, c, d, e, (26., 28.72, 24.8, e))]
    door = lambda u, w=1.: (u, u+w, 0, 2.15)
    part(b, 17, d, 17, 19, H, 'w_police', 'w_police', [door(5.6), (1., 4.6, 1., 2.4)], side=1); part(b, 27, d, 27, 19, H, 'w_police', 'w_police', [(1., 4., 1., 2.4)])
    part(b, a, 19, c, 19, H, 'w_police', 'w_police', [door(3.), door(12.9, 1.1), door(20.)], side=-1); part(b, a, 21, c, 21, H, 'w_police', 'w_police', [door(8.2, 1.1), door(11.), (12.6, 14.6, 1., 2.2), door(17.2), door(23.)], leaf='p_gray')
    part(b, 19, 21, 19, e, H, 'concrete'); part(b, 24.5, 21, 24.5, e, H, 'w_police', 'concrete'); part(b, 30.2, 21, 30.2, e, H, 'w_police', 'w_police')
    # accueil
    b.push(22, 16.8); b.box(-2.6, 2.6, -.4, .1, 0, 1.08, 'wood', .015); b.box(-2.7, 2.7, -.5, .15, 1.08, 1.13, 'p_black', .008); b.box(-2.6, 2.6, .1, .75, .72, .76, 'wood_l'); b.box(-2.2, 2.2, -.415, -.40, .25, .85, 'cuir_black', .006); b.text('ACCUEIL', 0, .55, -.42, .32, 'sign_w', .02); b.pop()
    for x in (20.8, 23.2): b.push(x, 17.35, 0, 180); monitor(b, .76, 0); b.pop(); b.push(x, 18.1, 0, 180 if x < 22 else 200); office_chair(b); b.pop()
    b.push(22, 18.92); b.box(-1.6, 1.6, -.03, 0, 2.3, 3., 'p_blue', .01); b.text('POLICE', 0, 2.65, -.05, .42, 'sign_w', .03); b.pop()
    for y in (12.6, 14.5): b.push(18.1, y, 0, 90); [(b.box(x-.25, x+.25, -.25, .22, .42, .47, 'p_blue', .02), b.box(x-.25, x+.25, .2, .24, .5, .95, 'p_blue', .015)) for x in (-.55, 0, .55)]; b.box(-.85, .85, -.03, .03, .36, .42, 'p_black'); [b.box(x-.03, x+.03, -.25, .25, 0, .36, 'p_black') for x in (-.7, .7)]; b.pop()
    b.push(26.93, 16., 0, -90); b.card(-.5, .5, 1.1, 2.1, -.01, 'posters', 2); b.pop(); b.push(26.4, 12.1); plant(b); b.pop(); b.push(26.4, 18.3); plant(b, 1.4); b.pop(); b.push(26.6, 14, 0, -90); b.box(-.3, .3, -.25, .25, 0, 1.75, 'p_white', .03); b.box(-.2, .2, -.255, -.25, .9, 1.5, 'glass_car'); b.pop()
    ceiling_panels(b, 17, 27, d, 19, H, 3, 2)
    # bureaux
    for x in (11.2, 14.4):
        for y in (13., 16.4): b.push(x, y); desk_set(b, 1.6, rng.choice([0, 0, 7])); b.pop(); b.push(x-.1, y-.85, 0, 180+rng.uniform(-25, 25)); office_chair(b); b.pop()
        for y in (14.35,): b.push(x, y-.47); b.box(-.85, .85, -.02, .02, .4, 1.35, 'fab_b', .008); b.pop()
    [(b.push(9.62, y, 0, 90), cabinet(b), b.pop()) for y in (18.2,)]; b.push(12.2, 18.9); b.box(-1.0, .0, -.03, 0, 1.0, 2.1, 'wood_l', .01); b.card(-.95, -.05, 1.05, 2.05, -.035, 'posters', 1); b.pop()
    b.push(15.2, 18.9); b.box(-.9, 1., -.03, 0, .95, 2.15, 'p_white', .01); [b.card(-.75+i*.42, -.48+i*.42, 1.35+(i % 2)*.3, 1.65+(i % 2)*.3, -.035, 'posters', c_) for i, c_ in enumerate((7, 3, 7, 4))]; [b.tube([(-.6+i*.42, -.04, 1.6), (-.2+i*.42, -.04, 1.5)], .004, 'p_red', 4) for i in range(3)]; b.pop()
    ceiling_panels(b, a, 17, d, 19, H, 2, 3)
    # bureau du commissaire
    b.push(31.2, 15.2, 0, 180); desk_set(b, 1.9, 0); b.pop(); b.push(31.3, 16.2); office_chair(b, 'p_brown'); b.pop(); [(b.push(x, 13.7, 0, 180), chair(b), b.pop()) for x in (30.6, 31.9)]; b.push(33, 18.7); shelf(b, 1.6, 2.1); b.pop(); b.push(28.2, 18.3); plant(b, 1.3); b.pop(); b.push(28.1, 12.6, 0, 90); sofa(b, 1.7, 'p_brown'); b.pop(); b.push(34.68, 18.1, 0, -90); b.card(-.7, .7, 1.2, 2.2, -.005, 'posters', 3); b.pop(); ceiling_panels(b, 27, c, d, 19, H, 2, 2)
    ceiling_panels(b, a, c, 19, 21, H, 6, 1, 45); [(b.push(x, 20.92), b.card(-.3, .3, 1.3, 2., -.01, 'posters', k), b.pop()) for x, k in ((14.5, 2), (25.8, 7), (31., 2))]
    # cellules : couloir y 21..23.4 puis 3 cellules
    fy = 23.6
    for i in range(3):
        xa, xb = a+i*3.23, a+(i+1)*3.23 if i < 2 else 18.94; o0 = xa+1.9
        for x in np.arange(xa+.1, xb, .115):
            if not o0 < x < o0+.95: b.cyl(x, fy, 0, 2.6, .014, 'p_black', 8, cap=False)
        [b.box(p, q, fy-.025, fy+.025, z, z+.05, 'p_black') for z in (0.0, 1.1) for p, q in ((xa, o0), (o0+.95, xb))]; b.box(xa, xb, fy-.03, fy+.03, 2.6, H, 'concrete'); b.box(xa, xb, fy-.03, fy+.03, 2.55, 2.62, 'p_black')
        b.push(o0, fy, 0, -100 if i != 1 else -75); [b.cyl(x, 0, .05, 2.5, .014, 'p_black', 8, cap=False) for x in np.arange(.03, .95, .115)]; [b.box(0, .93, -.02, .02, z, z+.05, 'p_black') for z in (.03, 1.1, 2.47)]; b.box(.8, .95, -.04, .04, 1., 1.22, 'metal', .01); b.pop()
        if i: b.box(xa-.06, xa+.06, fy, e, 0, H, 'concrete')
        b.box(xa+.1, xa+.95, e-2.1, e-.05, .38, .46, 'metal', .02); b.soft(xa+.13, xa+.92, e-2.05, e-.1, .45, .58, 'fab_g', .3); b.soft(xa+.2, xa+.85, e-.55, e-.15, .55, .68, 'fab_w', .5); b.push(xb-.45, e-.35); toilet(b); b.pop(); ceiling_panels(b, xa, xb, fy, e, H, 1, 1, 45)
    ceiling_panels(b, a, 19, 21, fy, H, 2, 1, 40)
    # interrogatoire
    b.push(21.7, 25.2); table(b, 1.7, .85, .75, 'metal', 'p_black'); b.box(-.2, .2, -.12, .12, .75, .79, 'plastic_k', .01); b.pop(); [(b.push(x, y, 0, r), chair(b, 'p_gray'), b.pop()) for x, y, r in ((21.7, 26.2, 0), (21.3, 24.2, 180), (22.2, 24.2, 170))]; b.tube([(21.7, 25.2, H), (21.7, 25.2, 2.2)], .008, 'p_black', 6); b.cyl(21.7, 25.2, 2.05, 2.2, .26, 'p_black', 24, .06, cap=False); b.cyl(21.7, 25.2, 2.08, 2.1, .16, 'lamp', 16); light(21.7, 25.2, 2.15, 60, .3, .3)
    # vestiaire
    for y in (22.2, 24.6, 27.): b.push(24.86, y, 0, 90); [(b.box(-.9+i*.45, -.46+i*.45, -.25, .25, .05, 2., 'p_blue', .008), [b.box(-.78+i*.45, -.58+i*.45, -.256, -.25, 1.7+j*.05, 1.72+j*.05, 'void') for j in range(3)], b.box(-.54+i*.45, -.51+i*.45, -.27, -.25, 1.05, 1.2, 'chrome')) for i in range(4)]; b.pop()
    ceiling_panels(b, 24.5, 30.2, 21, 23.2, H, 2, 1, 50)
    # salle de pause
    b.push(32.4, e); kitchen(b, 3.4); b.pop(); b.push(32.9, 24.4); table(b, 1.3, .8, .75, 'wood_l', 'p_black'); b.pop(); [(b.push(x, y, 0, r), chair(b, 'p_white'), b.pop()) for x, y, r in ((32.6, 25.1, 0), (33.2, 23.7, 180))]; b.push(30.75, 23.2, 0, 90); b.box(-.45, .45, -.4, .4, 0, 1.9, 'p_red', .02); b.card(-.38, .38, .7, 1.75, -.402, 'screen', 5); b.pop(); ceiling_panels(b, 30.2, c, 21, e, H, 1, 2, 50)
    plus_commissariat(b); roof(b, x0, x1, y0, y1, gh+fh, 'stone', 'concrete'); b.pop(); b.build()
commissariat()
# ================= SUPÉRETTE  x -25..-9  y -25..-11
def superette():
    x0, x1, y0, y1, gh, fh = -25, -9, -25, -11, 4.1, 3.4; b = MB('superette', C['03_superette']); b.push(0, 0, Z); s = dict(STY['brick'], w='brick_tan'); H = 3.35
    for k, (x, y, a, L) in SIDES(x0, x1, y0, y1).items():
        b.push(x, y, 0, a)
        if k == 'N': shopfront(b, L, gh, 'ÉPICERIE DU CARREFOUR', 'p_green', 12.6, 'fab_b', False, inner='w_shop', wallm='brick_tan'); glassdoor(b, 12.04, 1.12, 2.18, 92, 'p_green'); b.push(9.4, -.12, 0, 180); b.card(-.45, .45, .8, 1.7, -.012, 'posters', 5); b.pop(); b.push(3.4, -.12, 0, 180); b.card(-.45, .45, .8, 1.7, -.012, 'posters', 5); b.pop()
        elif k == 'E': o = [(1., 5., .6, 3.)]; b.wall(L, gh, 'brick_tan', 'w_shop', .3, o, cap=False); window(b, *o[0], 'p_green', False, 'concrete', False, None, 3); b.push(9.6, .015, 0, 180); b.card(-2.6, 2.6, .5, 3.1, 0, 'd_graffiti'); b.pop()
        else: b.wall(L, gh, 'brick_tan', 'w_shop', .3, cap=False)
        b.box(0, L, 0, .12, gh-.1, gh+.06, 'concrete', .02); b.push(0, 0, gh); upper(b, L, 2, fh, s, inner=lambda i: 'mur_blanc', fen=lambda i, k=k, L=L: baies(k, x0, x1, y0, y1, L, s, dict(face='N', n=4, bandes=[(5.7, 8.3)]))); b.box(-.2, L+.2, 0, .3, 2*fh-.3, 2*fh+.02, 'concrete', .04); b.pop(); b.pop()
    a, c, d, e = x0+.3, x1-.3, y0+.3, y1-.3; slab(b, a, c, d, y1, .004, 'damier_rouge'); [ceil(b, *q, H, 'plafond_use') for q in decoupe(a, c, d, e, (-11.75, c, d, -20.8))]
    for x in (-22., -19.2, -16.4): b.push(x, -17.4, 0, 90); gondola(b, 5.); b.pop()
    for i in range(4): b.push(-23.4+i*2.42, -24.3, 0, 180); cooler(b, 2.4); b.pop()
    b.push(-24.45, -16.2, 0, 90)
    for i in range(5): z = .15+i*.42; b.box(-3.6, 3.6, -.2, .22, z, z+.03, 'wood_l'); prod(b, -3.55, 3.55, -.18, z+.03, .33, .25)
    [b.box(x-.02, x+.02, -.2, .22, 0, 2.2, 'wood') for x in (-3.6, -1.2, 1.2, 3.6)]; b.pop()
    b.push(-11.2, -15.6, 0, -90); checkout(b); b.pop(); b.push(-9.55, -15.6, 0, -90)
    for i in range(4): z = .9+i*.36; b.box(-1.6, 1.6, -.15, .2, z, z+.025, 'wood'); prod(b, -1.55, 1.55, -.14, z+.025, .28, .18)
    b.box(-1.6, 1.6, -.2, .22, 0, .88, 'wood', .01); b.pop()
    for i, t in enumerate(('p_red', 'p_yellow', 'leaf', 'fab_y', 'car_red', 'leaf2')):  # étal de fruits
        x = -23.9+(i % 3)*.95; y = -12.55-(i//3)*.75; z = .62+(i//3)*.2; b.box(x, x+.9, y-.34, y+.34, z-.22, z, 'wood_l', .01); b.box(x+.05, x+.85, y-.3, y+.3, 0, z-.2, 'wood'); tas(b, FRUITS[i % 3], x+.45, y, z+.0, 7, 5, .112, .118, .98)
    for i in range(5): b.push(-15.2, -11.9+i*.0, .0+i*.14); b.tube([(-.2, -.14, .2), (.2, -.14, .2), (.2, .14, .2), (-.2, .14, .2), (-.2, -.14, .2)], .012, 'p_red', 6); b.box(-.19, .19, -.13, .13, .05, .19, 'p_red', .02); b.pop()
    for x, t in ((-22, 'BOISSONS'), (-19.2, 'ÉPICERIE'), (-16.4, 'HYGIÈNE')):
        for r in (0, 180): b.push(x, -14.4, 0, r); b.box(-.7, .7, -.01, 0, 2.45, 2.8, 'p_green'); b.text(t, 0, 2.625, -.012, .2, 'sign_w', .008); b.pop()
        [b.tube([(x+u, -14.4, 2.8), (x+u, -14.4, H)], .005, 'chrome', 4) for u in (-.6, .6)]
    ceiling_panels(b, a, c, -21.2, e, H, 4, 3, 70); ceiling_panels(b, a, -14.6, d, -21.2, H, 3, 1, 60); 0
    plus_superette(b); roof(b, x0, x1, y0, y1, gh+2*fh, 'brick_tan', 'concrete'); b.pop(); b.build()
superette()
# ================= IMMEUBLE + APPARTEMENT  x -27..-9  y 11..27
def immeuble():
    x0, x1, y0, y1, gh, fh, n = -27, -9, 11, 27, 4., 3.4, 5; b = MB('immeuble_appartement', C['04_immeuble_appartement']); b.push(0, 0, Z); s = STY['brick']; hx0, hx1 = -20, -16
    for k, (x, y, a, L) in SIDES(x0, x1, y0, y1).items():
        b.push(x, y, 0, a)
        if k == 'S':
            shopfront(b, 7, gh, 'PRESSING', 'p_blue', 3.5, 'fab_b', False, wallm='brick_red', inner='mur_blanc'); glassdoor(b, 2.94, 1.12, 2.18, 92, 'p_blue'); b.push(11, 0); shopfront(b, 7, gh, 'BARBIER', 'p_black', 3.5, None, False, wallm='brick_red', cell=6, inner='w_barber'); glassdoor(b, 2.94, 1.12, 2.18, 92, 'p_black'); b.push(.9, .02, 0, 180); poteau_barbier(b, 1.9); b.pop(); b.push(7, 0, 0, 180); barbier(b, 7); b.pop(); b.pop(); b.push(7, 0); b.wall(4, gh, 'brick_red', 'plaster', .3, [(1.3, 2.7, 0, 2.9)], cap=False, reveal='concrete')
            b.box(1.05, 1.3, -.05, .12, 0, 3.1, 'concrete', .02); b.box(2.7, 2.95, -.05, .12, 0, 3.1, 'concrete', .02); b.box(.95, 3.05, -.05, .3, 3.1, 3.4, 'concrete', .03); glassdoor(b, 1.33, 1.34, 2.3, 95, 'wood'); b.box(1.3, 2.7, -.2, -.07, 2.3, 2.38, 'wood'); b.face([(2.7, -.13, 2.38), (1.3, -.13, 2.38), (1.3, -.13, 2.9), (2.7, -.13, 2.9)], 'glass'); b.push(2, .02, 0, 180); b.text('12', 0, 3.25, -.29, .2, 'p_black', .01); b.pop(); b.box(3.05, 3.2, 0, .03, 1.3, 1.65, 'chrome', .006); b.box(1.9, 2.1, .02, .2, 3.45, 3.7, 'lamp', .03); b.pop()
        else: q = L/3; o = [((j+.5)*q-.7, (j+.5)*q+.7, 1.1, 2.9) for j in range(3)]; b.wall(L, gh, 'brick_red', None, .3, o, cap=False); [window(b, *w, 'p_white', True, 'concrete', True, 'concrete') for w in o]
        real = {'S': lambda u, i: False, 'E': lambda u, i: i != 0, 'N': lambda u, i: 7 < u < 11, 'W': lambda u, i: not 5.9 < u < 10.1}[k]
        b.box(0, L, 0, .12, gh-.14, gh+.04, 'concrete', .02); b.push(0, 0, gh); upper(b, L, n, fh, s, real, lambda i: 'w_apart' if i == 0 else 'mur_blanc', fen=lambda i, k=k, L=L: baies(k, x0, x1, y0, y1, L, s, dict(face='S', n=4, bandes=[(5.7, 10.3)])) if i else None); b.box(-.2, L+.2, 0, .34, n*fh-.35, n*fh+.02, 'concrete', .04); [b.box(u-.07, u+.07, 0, .28, n*fh-.65, n*fh-.35, 'concrete', .02) for u in np.arange(.4, L, .8)]
        if k == 'W': pass
        b.pop()
        if k == 'N': b.push(0, 0, gh); fire_escape(b, L*.33, 0, fh, n); b.pop()
        b.pop()
    # hall et escalier
    a, c, d, e = x0+.3, x1-.3, y0+.3, y1-.3; F1 = gh; CE = gh+fh-.3; ye = 21.3; slab(b, hx0, hx1, y0, ye, .004, 'damier')  # escalier et ascenseur au fond du hall : zones/quartiers.py (q13)
    part(b, hx0, d, hx0, ye, gh-.25, 'plaster', 'plaster', [(8.95, 9.85, 0, 2.1)], 'wood'); part(b, hx1, d, hx1, ye, gh-.25, 'plaster', 'plaster', [(8.95, 9.85, 0, 2.1)], 'wood'); b.push(0, 0, F1); part(b, hx0, d, hx0, ye, fh-.3, 'w_apart', 'plaster', [(7.1, 8., 0, 2.1)], 'wood'); b.pop()
    b.box(hx0, hx1, d, ye, F1-.25, F1, 'platre_vieux', 0, '', 'damier'); ceil(b, hx0, hx1, d, ye, CE, 'platre_vieux'); b.box(hx1-.06, hx1+.06, d, ye, gh-.25, gh, 'plaster'); b.box(hx0-.06, hx0+.06, d, ye, gh-.25, gh, 'plaster')
    b.push(hx0+.07, 13.4, 0, 90); [b.box(-.8+i*.33, -.49+i*.33, -.12, 0, .95+j*.28, 1.21+j*.28, 'metal', .006) for i in range(5) for j in range(3)]; b.pop(); b.push(-16.5, 12.3); plant(b, 1.2); b.pop(); b.box(-18.15, -17.85, 13.5, 13.8, gh-.33, gh-.25, 'lamp', .02); light(-18, 13.6, gh-.2, 70, .4, .4); b.box(-18.15, -17.85, 14.5, 14.8, CE-.08, CE, 'lamp', .02); light(-18, 14.6, CE, 70, .4, .4); light(-18, 19.5, CE, 60, .5, .5)
    # appartement
    H = fh-.3; b.push(0, 0, F1); w = 'plaster'; X = hx1
    part(b, X, d, X, e, H, 'w_apart', 'w_apart', [(3.6, 4.5, 0, 2.1)], leaf='wood', side=-1); b.push(X-.07, 15.85+.0, 0, -90) ; b.text('1A', .75, 1.6, -.012, .1, 'chrome', .006); b.pop()
    part(b, X, 18.2, c, 18.2, H, 'w_bain', 'w_apart', [(.35, 1.25, 0, 2.1)], leaf='wood_w'); part(b, -14.4, 18.2, -14.4, 21.2, H, 'w_apart', 'w_bain', [(1., 1.85, 0, 2.1)], leaf='wood_w', side=-1); part(b, X, 21.2, c, 21.2, H, 'w_apart2', 'w_apart', [(.35, 1.25, 0, 2.1)], leaf='wood_w')
    slab(b, X, c, d, 18.2, .003, 'plancher_use'); slab(b, X, -14.4, 18.2, 21.2, .003, 'plancher_use'); slab(b, -14.4, c, 18.2, 21.2, .003, 'mosaique'); slab(b, X, c, 21.2, e, .003, 'plancher_use'); ceil(b, X, c, d, e, H, 'platre_vieux')
    b.push(-15.65, 13., 0, 90); tv(b); b.pop(); b.push(-11.9, 13.05, 0, -90); sofa(b, 2.2, 'cuir_brown'); b.pop(); b.box(-15.0, -11.6, 11.7, 14.4, .004, .02, 'fab_r', .005); b.box(-14.85, -11.75, 11.85, 14.25, .02, .024, 'fab_w'); b.push(-13.55, 13.05, .024); table(b, .65, 1.15, .4, 'wood_l', 'p_black'); b.box(-.15, .1, -.35, -.02, .4, .43, 'p_blue', .003); b.box(-.13, .07, -.33, -.04, .43, .455, 'p_cream', .003); b.cyl(.1, .3, .4, .49, .04, 'p_red', 14); b.pop()
    b.push(-11.6, 11.75); lamp_floor(b); b.pop(); light(-11.6, 11.75, gh+1.35, 25, .25, .25, (1, .75, .5)); b.push(-9.8, 11.85); plant(b, 1.5); b.pop(); b.push(-15.72, 17.1, 0, 90); shelf(b, 1.2, 2.1); b.pop(); b.push(-11.0, 18.13); kitchen(b, 3.3); b.pop(); b.push(-13.05, 17.78); fridge(b); b.pop()
    b.push(-10.6, 15.35); table(b, 1.3, .85, .75, 'wood_l', 'wood_l'); b.cyl(0, 0, .75, .8, .15, 'ceramic', 24, .2); [b.soft(-.09+i*.09, .0+i*.09, -.05+(i % 2)*.05, .04+(i % 2)*.05, .79, .88, t, 1, 7) for i, t in enumerate(('p_red', 'p_yellow', 'leaf2'))]; b.pop(); [(b.push(x, y, 0, q), chair(b, 'wood_l'), b.pop()) for x, y, q in ((-10.9, 16., 5), (-10.3, 14.7, 180), (-11.6, 15.35, 80))]; b.tube([(-10.6, 15.35, H), (-10.6, 15.35, 1.95)], .006, 'p_black', 6); b.cyl(-10.6, 15.35, 1.7, 1.95, .22, 'p_black', 28, .06, cap=False); b.soft(-10.66, -10.54, 15.29, 15.41, 1.72, 1.84, 'lamp', 1, 7); light(-10.6, 15.35, gh+1.85, 35, .2, .2, (1, .8, .58))
    [(b.push(X+.07, y, 0, 90), b.box(-.42, .42, -.03, 0, 1.25+o, 2.09+o, 'p_black', .008), b.card(-.39, .39, 1.28+o, 2.06+o, -.032, 'posters', k), b.pop()) for y, o, k in ((14.35, .1, 4),)]; light(-12.6, 14.6, gh+H-.03, 34, 1.6, 1.6, (1, .85, .68))
    def drape(x, y, r, wd=.42): b.push(x, y, 0, r); [b.grid([[(q+wd*i/16, .05*math.sin(i*1.7), z) for i in range(17)] for z in (.03, 2.65)], 'fab_w') for q in (-.98, .98-wd)]; b.tube([(-1.1, 0, 2.68), (1.1, 0, 2.68)], .014, 'p_black', 6); b.pop()
    q = 18/6; [drape(-9-(j+.5)*q, d+.09, 0) for j in range(2)]; q = 16/5; [drape(c-.09, 27-(j+.5)*q, 90) for j in (0, 1, 3, 4)]
    b.push(-9.78, 18.6+.35, 0, 0); b.pop(); b.push(-13.4, 20.88); sink(b); b.pop(); b.push(-12., 20.85); toilet(b); b.pop(); b.push(-9.8, 20.65); shower(b); b.pop(); b.box(-11.2, -10.6, 18.9, 19.7, .004, .03, 'fab_b', .01); light(-12, 19.7, gh+H-.03, 26, .5, .5, (1, .95, .88)); b.box(-12.2, -11.8, 19.5, 19.9, H-.05, H, 'lamp', .02)
    b.push(-12.2, 25.55); bed(b); b.pop(); [(b.push(x, 26.35), b.box(-.24, .24, -.2, .2, .08, .5, 'wood_l', .01), b.box(-.21, .21, -.21, -.2, .2, .45, 'wood', .004), b.cyl(0, 0, .5, .72, .02, 'p_black', 8), b.cyl(0, 0, .68, .9, .14, 'fab_w', 20, .09, cap=False), b.soft(-.04, .04, -.04, .04, .73, .81, 'lamp', 1, 6), b.pop(), light(x, 26.35, gh+.95, 9, .15, .15, (1, .7, .42))) for x in (-13.5, -10.9)]
    b.push(-15.6, 25.2, 0, 90); b.box(-1.1, 1.1, -.3, .32, .05, 2.2, 'wood_w', .01); [b.box(-1.08+i*.73, -.38+i*.73, -.32, -.3, .1, 2.17, 'wood_w', .006) for i in range(3)]; b.pop(); b.push(-10.6, 21.62, 0, 180); desk_set(b, 1.4, 6); b.pop(); b.push(-10.5, 22.5); office_chair(b, 'fab_r'); b.pop(); b.box(-13.8, -10.6, 23.3, 25., .004, .02, 'fab_g', .005); b.push(-12.2, e); b.box(-.6, .6, -.03, 0, 1.45, 2.25, 'p_black', .008); b.card(-.57, .57, 1.48, 2.22, -.032, 'posters', 3); b.pop(); light(-12.6, 23.6, gh+H-.03, 48, 1.6, 1.6, (1, .85, .68)); plus_appartement(b); b.pop()
    roof(b, x0, x1, y0, y1, gh+n*fh, 'brick_red', 'concrete', tank=True); b.pop(); b.build()
immeuble()
# ================= AUTRES IMMEUBLES

building('tour_bureaux', 50, 75, 11, 33, 10, 'modern', {'S': [('BANQUE NOVA', 2, banque), ('TÉLÉPHONIE', 1, vide), ('NOVA TOWER', 1, vide)]}, awn=None, blind='', acs=0, fh=3.4, plat=dict(face='S', n=6, bandes=[(5.70, 8.30), (13.70, 16.30)]))

building('cafe', -43, -27, 11, 27, 3, 'stucco', {'S': [('CAFÉ MIRADOR', 1, cafe), ('FLEURS', .55, vide), ('LE MIRADOR', .45, vide)]}, wall='stucco_o', awn='fab_y', blind='E', fh=3.4, plat=dict(face='S', n=4, bandes=[(5.70, 10.30)]))
building('hotel', -75, -43, 11, 30, 7, 'stone', {'S': [('HÔTEL AURORA', 1, hotel), ('AURORA CHAMBRES', 1, vide), ('PHARMACIE', 1, vide)]}, blind='', fh=3.4, plat=dict(face='S', n=7, bandes=[(5.70, 13.30)]))
building('nord_ouest_a', -27, -9, 32, 60, 4, 'stucco', {'E': [('LAVERIE', 1, laverie), ('PIZZA ROMA', .62, vide), ('LE 32', .38, vide), ('TATOUAGE', 1, tatoueur)]}, wall='stucco', fh=3.4, plat=dict(face='E', n=6, bandes=[(5.70, 12.30)]))
building('sud_ouest_b', -75, -41, -31, -11, 6, 'brick', {'N': [('QUINCAILLERIE', .62, vide), ('LE MARCEAU', .38, vide), ('BOXE CLUB', 1, boxe), ('NOUILLES', 1, vide)]}, wall='brick_dark', tank=True, fesc='N', fh=3.4, plat=dict(face='N', n=8, bandes=[(5.70, 14.30)]))
building('sud_ouest_c', -25, -9, -60, -31, 3, 'stucco', {'E': [('GARAGE NITRO', 1, garage), ('PRIMEUR', 1, vide), ('COUTURE', .62, vide), ('LE 47', .38, vide)]}, wall='stucco_b', fh=3.4, plat=dict(face='E', n=7, bandes=[(5.70, 10.30)]))
building('sud_est_a', 35, 53, -29, -11, 5, 'brick', {'N': [('BAR LE PHARE', 1, bar), ('DISQUES', 1, disquaire)]}, tank=True, fesc='N', awn='fab_b', fh=3.4, portes={'S': (1.6, 12.2)}, plat=dict(face='N', n=4, bandes=[(5.70, 12.30)]))
# ================= PARC x 9..33 y -42..-11
b = MB('parc', C['01_rues']); b.push(0, 0, Z); slab(b, 9.4, 33, -42, -11.4, .006, 'grass')
for q in ((9.4, 33, -28, -25.4), (19.8, 22.4, -42, -11.4)): slab(b, *q, .012+.002*(q[0] > 10), 'gravel')
R_ = [(21.1+5*math.cos(t), -26.7+5*math.sin(t), .02) for t in [k*math.pi/20 for k in range(40)]]; b.face(R_, 'sidewalk')
G = [[(21.1+r*math.cos(t), -26.7+r*math.sin(t), z) for t in [k*math.pi/24 for k in range(48)]] for r, z in ((2.3, 0), (2.3, .5), (2.25, .55), (1.95, .55), (1.9, .5), (1.9, .1))]; b.grid(G, 'concrete', True, True); b.cyl(21.1, -26.7, .1, .42, 1.92, 'water', 48); b.cyl(21.1, -26.7, .1, 1.2, .16, 'concrete', 20); b.cyl(21.1, -26.7, 1.2, 1.4, .25, 'concrete', 28, .95); b.cyl(21.1, -26.7, 1.4, 1.41, .85, 'water', 28)
for p, q in (((9.4, -11.4), (19.4, -11.4)), ((22.8, -11.4), (33, -11.4)), ((9.4, -11.4), (9.4, -25)), ((9.4, -28.4), (9.4, -42))):
    v = Vector((q[0]-p[0], q[1]-p[1], 0)); L = v.length; b.push(p[0], p[1], 0, math.degrees(math.atan2(v.y, v.x))); b.box(0, L, -.1, .1, 0, .3, 'concrete', .02); [b.box(0, L, -.015, .015, z, z+.04, 'p_black') for z in (.4, 1.1)]; [b.box(u-.009, u+.009, -.009, .009, .3, 1.25, 'p_black') for u in np.arange(.1, L, .14)]; [b.box(u-.04, u+.04, -.04, .04, .3, 1.35, 'p_black', .01) for u in np.linspace(0.05, L-.05, max(2, int(L/2.5)))]; b.pop()
[(b.push(21.1+4.2*math.cos(t), -26.7+4.2*math.sin(t), .02, math.degrees(t)-90), bench(b), b.pop()) for t in (.8, 2.35, 3.95, 5.5)]; b.pop(); b.build()
# parking police
b = MB('parking_police', C['01_rues']); b.push(0, 0, Z); slab(b, 9.4, 35, 30.5, 60, .006, 'asphalt'); [slab(b, 10+i*2.8, 10.1+i*2.8, 31, 36, .012, 'paint_line') for i in range(9)]
for p, q, r in (((9.4, 39), (9.4, 60), 0), ((9.4, 60), (35, 60), 0), ((35, 60), (35, 30.5), 0)): L = math.hypot(q[0]-p[0], q[1]-p[1]); b.push(p[0], p[1], 0, math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))); b.box(0, L, -.1, .1, 0, 2.2, 'concrete', .01); b.box(0, L, -.14, .14, 2.2, 2.3, 'concrete_d', .01); b.pop()
b.pop(); b.build()
# ================= MOBILIER URBAIN
def mk(name, fn, c, *a, **k): b = MB(name, C[c]); fn(b, *a, **k); o = b.build(); C[c].objects.unlink(o); bpy.data.collections.get('_src') or None; return o
def put(o, c, x, y, a=0, k=1., z=Z): p = bpy.data.objects.new(o.name, getattr(o, 'data', o)); C[c].objects.link(p); p.location = (x, y, z); p.rotation_euler[2] = math.radians(a); p.scale = (k,)*3; return p
U, V, T = '06_mobilier_urbain', '07_vehicules', '08_vegetation'
sl = mk('lampadaire', streetlight, U)
for x in (-68, -50, -32, -14.5, 14.5, 32, 50, 68): put(sl, U, x, 7.6); put(sl, U, x+(0 if abs(x) < 20 else 6), -7.6, 180)
for y in (24, 42, 57): put(sl, U, -6.1, y, 90); put(sl, U, 6.1, -y, -90); put(sl, U, 6.1, y, -90); put(sl, U, -6.1, -y, 90)
sg = [mk('feu_%d' % i, signal, U, i) for i in (0, 2)]; put(sg[1], U, 8.6, 7.7, 0); put(sg[1], U, -8.6, -7.7, 180); put(sg[0], U, -6.2, 9.8, 90); put(sg[0], U, 6.2, -9.8, -90)
O = {n: mk(n, f, U, *a) for n, f, a in (('borne_incendie', hydrant, ()), ('poubelle', bin_, ()), ('benne', dumpster, ()), ('journaux_bleu', newsbox, ()), ('journaux_rouge', newsbox, ('p_red',)), ('abribus', busstop, ()), ('banc', bench, ()))}
O['borne_incendie'], O['poubelle'] = maille('fire_hydrant_0'), maille('metal_trash_can_0')
for n, x, y, a in (('borne_incendie', 12, 7.7, 180), ('borne_incendie', -30, -7.7, 0), ('borne_incendie', 42, -7.7, 0), ('poubelle', -11, 8, 0), ('poubelle', 17, 8, 0), ('poubelle', -12, -8, 0), ('poubelle', 28, -8.2, 0), ('poubelle', -48, 8, 0), ('poubelle', 18.9, -24.4, 0), ('benne', -28.6, 29.5, 90), ('benne', -20, 29.4, 0), ('benne', -20, -28, 0), ('benne', 41, 32.5, 0), ('journaux_bleu', -22.5, 7.9, 180), ('journaux_rouge', -21.9, 7.9, 180), ('journaux_bleu', 38, -8, 0), ('abribus', -38, -8.6, 180), ('abribus', 42, 8.6, 0), ('banc', -34.2, 9.9, 0), ('banc', 11.5, 10.2, 0), ('banc', -14, -10.1, 180) if False else ('banc', 57, 10., 0)): put(O[n], U, x, y, a)
rue(None, lambda s, x, y, a=0, k=1., z=0.: put(maille(s), C['11_objets'] and '11_objets', x, y, a, k, Z+z))
# terrasse du café
# grilles et arbres
tr = [mk('arbre_%d' % i, tree, T, i+3, h, n, l) for i, (h, n, l) in enumerate(((7.2, 11000, 'leaf'), (8.2, 13000, 'leaf2'), (6.4, 9000, 'leaf')))]
def pit(b): b.box(-.65, .65, -.65, .65, 0, .015, 'dirt'); [b.box(-.7+(1.34 if i == 1 else 0), (.7 if i != 0 else -.64), -.7, .7, 0, .03, 'p_black') for i in (0, 1)]; [b.box(-.7, .7, y, y+.06, 0, .03, 'p_black') for y in (-.7, .64)]
pt = mk('fosse', pit, T)
for i, (x, s) in enumerate([(x, s) for x in (-62, -56, -44, -26, -19.5, 21, 26.5, 38, 56, 62) for s in (1, -1)]):
    if s > 0 and x in (38, 21): continue
    if s < 0 and x == -44: continue
    put(pt, T, x, s*8.1); put(tr[i % 3], T, x, s*8.1, i*77, rng.uniform(.72, .95))
for i, (x, y) in enumerate(((12.5, -15), (16.5, -20), (12, -22), (26, -15), (30, -20), (29.5, -14), (13, -32), (17, -37), (12, -39), (26, -33), (30, -31), (27, -39), (31, -38), (25.5, -21))): put(tr[(i*2) % 3], T, x, y, i*53, rng.uniform(.85, 1.2))
def tuft(b):
    for i in range(500): x, y = rng.gauss(0, .55), rng.gauss(0, .55); a = rng.uniform(0, 6.28); h = rng.uniform(.05, .13); dx, dy = .007*math.cos(a), .007*math.sin(a); b.face([(x-dx, y-dy, 0), (x+dx, y+dy, 0), (x+rng.gauss(0, .025), y+rng.gauss(0, .025), h)], 'leaf' if i % 3 else 'leaf2')
# ================= VÉHICULES
GARAGES = []
def garer(n, x, y, a, z=0.): GARAGES.append(dict(n=n, p=[x, y, z], a=round(math.radians(a), 4)))
for n, x, y, a in (('gt_nordwind', -23, 5.9, 180), ('compacte_orsa', -35, 5.8, 180), ('suv_altaro', -53, 5.8, 180), ('grand_tourisme_imperia', -59.5, 5.8, 180), ('retro_perla', -17, -5.9, 0), ('citadine_pica', -29.5, -5.8, 0), ('pickup_corral', -47, -5.7, 0), ('fourgon_livraison', -55.5, -5.6, 0), ('police_berline', 20, 5.8, 180), ('police_suv', 26.4, 5.8, 180), ('berline_valmont', 47, 5.9, 180), ('super_kobra', 59, 5.9, 180), ('hyper_zenith', 65.5, 5.9, 180),
                   ('gt_aurelia', 23.2, -5.9, 0), ('monospace_nomade', 35, -5.8, 0), ('lowrider_santana', 53, -5.8, 0), ('moto_sport_fury', 41.2, -6.2, 60), ('chopper_desperado', 42.4, -6.2, 60), ('moto_classique', 43.6, -6.2, 60), ('berline_kerion_taxi', -20.5, -2.6, 0), ('coupe_mirel', 17.5, 2.4, 180), ('berline_kerion_taxi', 37, -2.4, 0), ('muscle_brutus', -40, 2.4, 180), ('bus_ville', 62, -2.6, 0), ('compacte_orsa_sport', -2.7, 21, -90), ('break_tarn', -2.6, 33, -90), ('tuning_ronin', 2.6, -21, 90), ('camion_caisse', 4.0, 46, 90), ('citadine_luma', -4.3, -47, -90), ('depanneuse', -3.9, -34, -90), ('camion_glaces', 4.0, -33, 90), ('velo_ville', 12.6, -10.4, 10), ('camion_ordures', -2.7, 48, -90)): garer(n, x, y, a)
for n, i in (('police_intercepteur', 0), ('police_berline', 1), ('police_municipale', 2), ('police_banalisee', 4), ('police_moto', 6), ('police_blinde_intervention', 7)): garer(n, 11.45+i*2.8, 33.5 if i != 7 else 41, 90, Z+.006)
garer('police_fourgon', 20, 50, 0, Z+.006); garer('police_rurale_pickup', 28, 50, 0, Z+.006)
for n, M_ in VEH: t_ = M_.translation; GARAGES.append(dict(n=n, p=[round(v, 3) for v in t_], a=round(math.atan2(M_[1][0], M_[0][0]), 4)))
# ================= ARRIÈRE-PLAN
b = MB('ville_lointaine', C['09_arriere_plan']); r2 = random.Random(5)
XS = [9+44*k for k in range(7)]; YS = [11]+[73+42*k for k in range(6)]
for X in XS+[-x-34.5 for x in XS]:
    for Y in YS+[-y-32.5 for y in YS]:
        if X < 77 and X+34.5 > -77 and Y < 62 and Y+32.5 > -62: continue
        b.box(X-3, X+37.5, Y-3, Y+35.5, 0, Z, 'sidewalk')
        for dx, dy in ((0, 0), (18, 0), (0, 17), (18, 17)):
            x, y = X+dx, Y+dy; h = r2.choice([4, 5, 6, 8, 10, 14])*3.33*(1.6 if math.hypot(X, Y) > 170 and r2.random() < .4 else 1); f = r2.choice('aabcc'); b.box(x, x+16.5, y, y+15.5, 0, h, 'facade_'+f, 0, 'z', 'gravel'); b.box(x-.2, x+16.7, y-.2, y+15.7, h, h+.8, 'concrete', 0, 'z', 'gravel'); r2.random() < .5 and b.box(x+5, x+9, y+5, y+9, h+.8, h+3.5, 'concrete')
b.build()
pose_tout(C['11_objets']); [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if m.users == 0]; bpy.data.orphans_purge(do_recursive=True)
for p, w, s1, s2, col, a in LAMPES: light(*p, w, s1, s2, col); o = C['10_lumieres'].objects[-1]; o.rotation_euler[2] = math.radians(a); o.visible_glossy = max(s1, s2) < 1.5
bpy.context.scene['garages'] = json.dumps(GARAGES); bpy.context.scene['vues'] = json.dumps(VUES); bpy.context.scene['cibles'] = json.dumps(CIBLES)
tris = sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'); uniq = sum(sum(len(p.vertices)-2 for p in me.polygons) for me in bpy.data.meshes); print('objets', len(bpy.data.objects), 'triangles affichés', tris, 'uniques', uniq)
out = os.path.abspath(os.path.join(HERE, '..', 'export')); os.makedirs(out, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'quartier_01.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
if '--glb' in sys.argv: bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'quartier_01.glb'), export_format='GLB', export_image_format='JPEG', export_jpeg_quality=85, export_apply=False, export_lights=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_animations=False)
if '--stats' in sys.argv:
    for me in sorted(bpy.data.meshes, key=lambda m: -len(m.loops))[:14]: print(me.name, len(me.loops))
