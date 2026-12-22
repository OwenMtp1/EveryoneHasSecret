"""Animations calculées (repos, marche, course, conduite, montée en voiture, éjection) appliquées au squelette de chaque personnage.
Repère : z haut, le personnage regarde -y, sa gauche est +x. Tout est en mètres / radians."""
import numpy as np, math, random, json
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator, CubicSpline
FPS = 30; X, Y, Z = np.eye(3); d2r = math.radians
def R(ax, a): c, s = math.cos(a), math.sin(a); x, y, z = ax; return np.array([[c+x*x*(1-c), x*y*(1-c)-z*s, x*z*(1-c)+y*s], [y*x*(1-c)+z*s, c+y*y*(1-c), y*z*(1-c)-x*s], [z*x*(1-c)-y*s, z*y*(1-c)+x*s, c+z*z*(1-c)]])
u_ = lambda v: v/(np.linalg.norm(v)+1e-9)
def rep(d, n): d = u_(d); n = u_(n-d*(n@d)); return np.stack([d, n, np.cross(d, n)], 1)
def cyc(pts):
    t, v = zip(*pts); t, v = list(t)+[t[0]+1], list(v)+[v[0]]; f = CubicSpline(t, v, bc_type='periodic'); return lambda x: float(f((x-t[0]) % 1+t[0]))
def cles(k):
    t = [a for a, _ in k]; v = np.array([np.atleast_1d(b) for _, b in k], float); f = PchipInterpolator(t, v, axis=0); return lambda x: f(min(max(x, t[0]), t[-1]))
class Rig:
    def __init__(s, p, arm):
        from personnages import GARDE; from corps import SK; from vetements import garde
        s.arm = arm; s.B = GARDE; s.par = {n: (garde(SK['os'][n]['p']) if SK['os'][n]['p'] else None) for n in s.B}; s.J = {n: np.array(p.j(n)) for n in s.B}; s.T = {n: np.array(p.j(n, 't')) for n in s.B}; s.sol = p.sol; s.f = p.sexe == 'female'; s.nom = p.nom
        s.rest = {n: np.array(arm.data.bones[n].matrix_local.to_3x3()) for n in s.B}; s.L0 = {}; J = s.J
        s.ordre = []; [s.ordre.append(n) for n in s.B]
        for c in 'LR':
            a, b, w = J['upperarm01.'+c], J['lowerarm01.'+c], J['wrist.'+c]; s.L0['bras'+c] = (np.linalg.norm(b-a), np.linalg.norm(w-b)); n0 = u_(np.cross(b-a, w-b)); s.L0['Fb'+c] = rep(b-a, n0); s.L0['Fa'+c] = rep(w-b, n0)
            a, b, w = J['upperleg01.'+c], J['lowerleg01.'+c], J['foot.'+c]; s.L0['jambe'+c] = (np.linalg.norm(b-a), np.linalg.norm(w-b)); s.L0['Fc'+c] = rep(b-a, X); s.L0['Fm'+c] = rep(w-b, X)
            q = p.P; from vetements import FB_v; P = q[FB_v()]; k = P[(np.sign(P[:, 0]) == (1 if c == 'L' else -1)) & (P[:, 2] < P[:, 2].min()+.05)]; to = u_((s.T['foot.'+c]-w)*[1, 1, 0]); m = k@to; s.L0['tal'+c] = np.array([*(k[m.argmin()][:2]), s.sol])-w; s.L0['poi'+c] = np.array([*(k[m.argmax()][:2]), s.sol])-w; s.L0['ouv'+c] = math.atan2(to[0], -to[1])
            s.L0['nm'+c] = u_(np.cross(J['finger2-1.'+c]-w, J['finger5-1.'+c]-w)) if False else None
        s.cheville = J['foot.L'][2]-s.sol; s.hanche = J['upperleg01.L'][2]-s.sol
        hw = {c: J['wrist.'+c] for c in 'LR'}; s.doigt = {}
        for c in 'LR':
            n1 = u_(np.cross(J['finger2-1.'+c]-hw[c], J['finger5-1.'+c]-hw[c]))
            for i in range(1, 6):
                for k in (1, 2, 3): b = f'finger{i}-{k}.{c}'; d = u_(s.T[b]-J[b]); s.doigt[b] = (u_(np.cross(d, n1)), -(1 if c == 'L' else -1), i, k)
    def fk(s, W, root):
        """W : rotations monde (delta vs repos) ; renvoie positions des articulations"""
        P, G = {}, {}
        for n in s.ordre: q = s.par[n]; G[n] = W.get(n, G[q] if q else np.eye(3)); P[n] = s.J[n]+root if q is None else P[q]+G[q]@(s.J[n]-s.J[q])
        return P, G
    def membre(s, W, root, cote, cible, pole, bras=True):
        P, G = s.fk(W, root); a_, b_ = ('upperarm01.', 'lowerarm01.') if bras else ('upperleg01.', 'lowerleg01.'); A = P[a_+cote]; l1, l2 = s.L0[('bras' if bras else 'jambe')+cote]; t = cible-A; D = min(np.linalg.norm(t), (l1+l2)*.998); t = u_(t); u = u_(pole-t*(pole@t)); ca = np.clip((l1*l1+D*D-l2*l2)/(2*l1*D), -1, 1); d1 = t*ca+u*math.sqrt(1-ca*ca); E = A+d1*l1; d2 = u_(A+t*D-E); n = np.cross(u, t); k = ('b', 'a') if bras else ('c', 'm'); W[a_+cote] = rep(d1, n)@s.L0['F'+k[0]+cote].T; W[b_+cote] = rep(d2, n)@s.L0['F'+k[1]+cote].T
    def tronc(s, W, yaw, pitch, roll=0, tors=0, tete=0, tp=0):
        """pitch>0 = penché en avant"""
        H = R(Z, yaw)@R(X, pitch*.35)@R(Y, roll); W['root'] = H; W['spine05'] = R(Z, yaw+tors*.25)@R(X, pitch*.5)@R(Y, roll*.4); W['spine03'] = R(Z, yaw+tors*.7)@R(X, pitch*.8)@R(Y, -roll*.3); W['spine01'] = R(Z, yaw+tors)@R(X, pitch)@R(Y, -roll*.4); W['neck02'] = R(Z, yaw+tete*.5+tors*.3)@R(X, pitch*.45+tp*.5); W['head'] = R(Z, yaw+tete)@R(X, pitch*.12+tp)
        for c in 'LR': W['upperleg01.'+c] = H
    def pied(s, W, c, yaw, pitch): W['foot.'+c] = R(Z, yaw)@R(X, pitch)@R(Z, -s.L0['ouv'+c]*0)
    def bras_fk(s, W, c, phi, ecart, coude, yaw, dedans=.05):
        sg = 1 if c == 'L' else -1; M = R(Z, yaw); d1 = M@R(X, -phi)@u_(np.array([sg*ecart, 0, -1.])); d2 = M@R(X, -phi-coude)@u_(np.array([sg*(ecart*.4-dedans*2*min(1, coude)), 0, -1.])); n = M@np.array([-1., sg*-.0, 0]); W['upperarm01.'+c] = rep(d1, n)@s.L0['Fb'+c].T; W['lowerarm01.'+c] = rep(d2, n)@s.L0['Fa'+c].T
    def ecrit(s, nom, frames, boucle, key=True):
        """frames : liste (W, root, poing G, poing D)"""
        a = s.arm; pb = a.pose.bones; last = {}
        import bpy
        if key: a.animation_data_create(); act = bpy.data.actions.new(f'{s.nom}|{nom}'); a.animation_data.action = act
        for f, (W, root, *po) in enumerate(frames):
            po = po[0] if po else (.35, .35); G = {}
            for n in s.ordre:
                q = s.par[n]; Gq = G[q] if q else np.eye(3)
                if n in W: g = W[n]
                elif n in s.doigt: ax, sg, i, k = s.doigt[n]; c = po[0 if n.endswith('L') else 1]; an = (c*(1.35 if k > 1 else 1.1)*(.8+.06*i) if i > 1 else c*.45); g = Gq@R(ax, sg*an)
                else: g = Gq
                G[n] = g; loc = Gq.T@g; m = s.rest[n].T@loc@s.rest[n]; b = pb[n]; qn = Matrix(m.tolist()).to_quaternion()
                if n in last and qn.dot(last[n]) < 0: qn.negate()
                last[n] = qn; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = qn
                if n == 'root': b.location = Vector((s.rest[n].T@root).tolist())
                if key and (n in W or n in s.doigt or n == 'root') : b.keyframe_insert('rotation_quaternion', frame=f); n == 'root' and b.keyframe_insert('location', frame=f)
        if key: tr = a.animation_data.nla_tracks.new(); tr.name = nom; st = tr.strips.new(nom, 0, act); tr.mute = True; a.animation_data.action = None
    # ------------------------------------------------ allures
    def allure(s, t, course):
        """une image du cycle t in 0..1 ; t=0 : talon gauche au sol"""
        if course: hip, kn, an = cyc([(0, 42), (.18, 14), (.36, -16), (.46, -14), (.62, 26), (.80, 58), (.92, 52)]), cyc([(0, 18), (.14, 42), (.34, 16), (.46, 42), (.62, 104), (.76, 92), (.92, 26)]), cyc([(0, 2), (.16, 20), (.36, -24), (.50, -20), (.75, 4)])
        else: hip, kn, an = cyc([(0, 27), (.12, 23), (.32, 2), (.50, -13), (.62, -4), (.78, 24), (.90, 29)]), cyc([(0, 4), (.13, 17), (.38, 4), (.50, 13), (.62, 40), (.72, 60), (.86, 28), (.96, 4)]), cyc([(0, 2), (.07, -5), (.25, 5), (.46, 11), (.62, -17), (.76, 0), (.90, 3)])
        w = 2*math.pi*t; W = {}; fx = 1.35 if s.f else 1.; py = d2r(8 if course else 6)*math.cos(w)*-1; pr = d2r(3.0 if not course else 4)*math.sin(w+.35)*fx; tw = -py*2.1; s.tronc(W, py, d2r(13 if course else 3.2)+d2r(1.2)*math.cos(2*w+.8), pr, tw, -py*.9, d2r(-2)); lat = -(.018 if not course else .010)*fx*math.sin(w+.2)*-1
        for c, ph in (('L', 0), ('R', .5)):
            sg = 1 if c == 'L' else -1; h, k, a = d2r(hip(t+ph)), d2r(kn(t+ph)), d2r(an(t+ph)); add = sg*(-.035 if s.f else -.012); M = R(Z, py*.35)
            d1 = M@R(X, -h)@u_(np.array([add, 0, -1.])); d2 = M@R(X, -h+k)@u_(np.array([add, 0, -1.])); W['upperleg01.'+c] = rep(d1, M@X)@s.L0['Fc'+c].T; W['lowerleg01.'+c] = rep(d2, M@X)@s.L0['Fm'+c].T; W['foot.'+c] = R(Z, sg*.06)@R(X, -h+k-a)
            sw = math.cos(w+2*math.pi*ph+math.pi-.25); yy = py+tw
            if course: s.bras_fk(W, c, d2r(4+38*sw), .22, d2r(88+16*sw), yy, .22)
            else: s.bras_fk(W, c, d2r(4+(23 if not s.f else 20)*sw), .15 if not s.f else .13, d2r(17+13*sw), yy, .03)
        return W, lat
    def cycle(s, course):
        n = 20 if course else 32; dur = n/FPS; F = []; B = []; pos = []
        for f in range(n):
            W, lat = s.allure(f/n, course); P, G = s.fk(W, np.zeros(3)); lo = {c: min((P['foot.'+c]+G['foot.'+c]@s.L0[k+c])[2] for k in ('tal', 'poi')) for c in 'LR'}; F.append((W, lat)); B.append(s.sol-min(lo.values())); pos.append({c: (P['foot.'+c]+G['foot.'+c]@(s.L0['tal'+c]*.4+s.L0['poi'+c]*.6))[1] for c in 'LR'}|{'b': min(lo, key=lo.get)})
        B = np.array(B); 
        if course:
            t = np.arange(n)/n; ph = (t*2) % 1; vol = np.clip((ph-.66)/.34, 0, 1); B = B+.055*np.sin(np.pi*vol)
        k = np.array([.06, .24, .4, .24, .06]); B = sum(k[i]*np.roll(B, i-2) for i in range(5)); v = [(pos[(f+1) % n][pos[f]['b']]-pos[f][pos[f]['b']])*FPS for f in range(n) if pos[f]['b'] == pos[(f+1) % n]['b']]; s.vit = round(float(np.median(v)), 2); fr = [(W, np.array([lat, 0, b]), (.45, .45) if not course else (.95, .95)) for (W, lat), b in zip(F, B)]; return fr+[fr[0]]
    def debout(s, t=0., v=0):
        W = {}; b = math.sin(2*math.pi*t); s.tronc(W, 0, d2r(1.2+.9*b), d2r(1.6*math.sin(2*math.pi*t+1)), 0, d2r(7*math.sin(2*math.pi*t+2)+v*8), d2r(1.5*b)); root = np.array([.010*math.sin(2*math.pi*t+1), 0, -.012-.002*b])
        for c in 'LR': sg = 1 if c == 'L' else -1; s.membre(W, root, c, np.array([sg*.115, .02-(.05 if c == 'L' else -.03), s.sol+s.cheville]), np.array([sg*.12, -1, 0.]), False); W['foot.'+c] = R(Z, sg*.14); s.bras_fk(W, c, d2r(3+1.2*b+(3 if c == 'L' else 0)), .17+.004*b, d2r(16), 0, .03)
        return W, root, (.42, .42)
    # ------------------------------------------------ voiture : repère = point au sol sous le bassin assis
    def assis(s, h, volant=(0, -.40, .26), tors=0, pit=-.30, mains=None, t=0., moto=False):
        """h : hauteur d'assise (bassin). volant : centre du volant relatif au bassin"""
        k = cles; return s.image(dict(p=(0, 0, h), yaw=0, pit=pit+.01*math.sin(6.28*t), tors=.02*math.sin(6.28*t), tete=.10*math.sin(6.28*t), L=(.13, -.62, max(.10, h-.30)), Rr=(-.10, -.66, max(.10, h-.30)), fl=.5, fr=.5, hL=(volant[0]+.17, volant[1], h+volant[2]), hR=(volant[0]-.17, volant[1], h+volant[2]), po=(.8, .8)))
    def image(s, q):
        """pose par cinématique inverse : p bassin, yaw/pit/tors/tete, L/Rr chevilles, hL/hR poignets (None = bras pendants)"""
        q = dict(q); Zs = np.array([0, 0, s.sol])
        for k in ('p', 'L', 'Rr', 'hL', 'hR'):
            if q.get(k) is not None: q[k] = np.array(q[k], float)+Zs
        W = {}; bas = s.J['root']*0; hz = (s.J['upperleg01.L']+s.J['upperleg01.R'])/2; root = np.array(q['p'], float)-hz; ps = d2r(0); s.tronc(W, q['yaw'], q['pit'], q.get('roll', 0), q.get('tors', 0), q.get('tete', 0), q.get('tp', 0))
        W['root'] = R(Z, q['yaw'])@R(X, q['pit']*q.get('kb', .8))@R(Y, q.get('roll', 0)); P, _ = s.fk(W, root); root = root+np.array(q['p'])-(P['upperleg01.L']+P['upperleg01.R'])/2; M = R(Z, q['yaw'])
        for c, k, f in (('L', 'L', 'fl'), ('R', 'Rr', 'fr')):
            sg = 1 if c == 'L' else -1; W['upperleg01.'+c] = W['root']; pk = q.get('pj', (0, -1, .55)); s.membre(W, root, c, np.array(q[k], float), M@np.array([sg*.16+pk[0], pk[1], pk[2]], float), False); W['foot.'+c] = R(Z, q.get('y'+f, q['yaw']))@R(X, -q.get(f, 0))
        yy = q['yaw']+q.get('tors', 0)
        for c, k in (('L', 'hL'), ('R', 'hR')):
            sg = 1 if c == 'L' else -1; v = q.get(k); w = q.get('w'+k, 1)
            s.bras_fk(W, c, .08-q['pit']*0, .2, .3, yy)
            if v is not None and w > .01:
                A = {n: W[n] for n in ('upperarm01.'+c, 'lowerarm01.'+c)}; s.membre(W, root, c, np.array(v, float), R(Z, yy)@np.array([sg*.75, .35, -.8]), True)
                if w < .99:
                    for n in A: a = Matrix(A[n].tolist()).to_quaternion(); b = Matrix(W[n].tolist()).to_quaternion(); W[n] = np.array(a.slerp(b, float(w)).to_matrix())
        return W, root, q.get('po', (.4, .4))
    def suite(s, K, dur, pas):
        """K : {canal: [(t, valeur)]} ; pas : {pied: [(t0, t1, hauteur)]} soulève le pied"""
        f = {k: cles(v) for k, v in K.items()}; F = []
        for i in range(int(dur*FPS)+1):
            t = i/FPS; q = {}
            for k, g in f.items(): v = g(t); q[k] = float(v[0]) if len(v) == 1 else v.copy()
            for p_, l in pas.items():
                for a, b, h in l:
                    if a < t < b: q[p_][2] += h*math.sin(math.pi*(t-a)/(b-a))
            q['po'] = tuple(q['po']) if 'po' in q else (.4, .4); F.append(s.image(q))
        return F
    def monter(s, h, dx, ouvre=True, t0=0.):
        """h : hauteur du bassin assis, dx : distance siège -> flanc extérieur. Renvoie images, courbe de porte"""
        hd = s.hanche-.02; ch = s.cheville; o = dx+.52; y0 = .34; pl = max(.10, h-.30)+.0; T = 0 if ouvre else -.85; k = lambda *a: [(max(0, t+T) if t+T > 0 or t == 0 else (t+T), v) for t, v in a]
        def K_(*a):
            r = {}
            for t, v in a: r[max(0., t+T)] = v
            return sorted(r.items())
        K = dict(p=K_((0, (o+.06, y0+.10, hd)), (.55, (o, y0, hd-.03)), (.95, (o+.08, y0+.08, hd-.02)), (1.45, (o-.22, .12, hd-.10)), (1.85, (dx*.55, .02, max(h+.12, hd*.80))), (2.2, (.05, 0, h+.02)), (2.35, (0, 0, h)), (3.2, (0, 0, h))),
          yaw=K_((0, -1.57), (.95, -1.45), (1.45, -1.0), (1.85, -.55), (2.3, -.12), (2.6, 0), (3.2, 0)), pit=K_((0, .05), (.5, .20), (.95, .08), (1.5, .45), (1.85, .72), (2.2, .22), (2.5, -.12), (2.75, -.24), (3.2, -.30)), tors=K_((0, 0), (1., -.15), (1.8, .1), (2.45, .35), (2.8, .12), (3.2, 0)), tete=K_((0, 0), (1.6, .1), (2.45, .55), (2.9, 0), (3.2, 0)), tp=K_((0, 0), (.5, .2), (1.0, 0), (1.8, .2), (2.3, 0), (3.2, 0)),
          L=K_((0, (o+.05, y0-.02, ch)), (.75, (o+.05, y0-.02, ch)), (1.05, (o+.06, y0+.02, ch)), (2.05, (o-.12, .0, ch)), (2.12, (o-.12, .0, ch)), (2.62, (.13, -.60, pl)), (3.2, (.13, -.62, pl))), Rr=K_((0, (o+.09, y0+.24, ch)), (1.02, (o+.09, y0+.24, ch)), (1.65, (.02, -.42, pl+.05)), (2.2, (-.10, -.62, pl)), (3.2, (-.10, -.66, pl))),
          fl=K_((0, 0), (2.1, 0), (2.6, .5), (3.2, .5)), fr=K_((0, 0), (1.1, 0), (1.6, .2), (2.2, .5), (3.2, .5)), hL=K_((0, (dx+.14, .12, .86)), (.40, (dx+.07, .20, max(.86, h+.32))), (.60, (dx+.10, .18, max(.86, h+.32))), (.95, (dx+.62, -.28, max(.90, h+.34))), (1.35, (dx+.60, -.40, h+.50)), (1.8, (dx+.52, -.42, h+.42)), (2.35, (dx+.40, -.42, h+.32)), (2.72, (dx-.06, -.36, h+.24)), (3.0, (.17, -.42, h+.28)), (3.2, (.17, -.42, h+.27))), whL=K_((0, 0), (.38, 1), (1.05, 1), (1.4, .7), (2.2, .8), (2.4, 1), (3.2, 1)),
          hR=K_((0, (o, y0+.3, .8)), (1.3, (dx*.7, .15, h+.75)), (1.8, (-.05, -.30, h+.40)), (2.3, (-.17, -.41, h+.27)), (3.2, (-.17, -.42, h+.27))), whR=K_((0, 0), (1., 0), (1.5, .9), (1.9, 1), (3.2, 1)), po=K_((0, (.4, .4)), (.4, (.9, .4)), (1.2, (.5, .5)), (1.8, (.4, .85)), (2.4, (.9, .85)), (3.2, (.85, .85))), kb=K_((0, .5), (1.8, .7), (2.4, .8), (3.2, .8)))
        pas = dict(L=[(max(0, .75+T), max(.01, 1.05+T), .05), (2.12+T, 2.62+T, .16+max(0, h-.55)*.3)], Rr=[(1.02+T, 1.65+T, .22+max(0, h-.55)*.6)]); porte = K_((0, 0), (.48, 0), (.98, 1), (2.36, 1), (2.76, 0), (3.2, 0)) if ouvre else [(0, 1), (2.36+T, 1), (2.76+T, 0), (3.2+T, 0)]; return s.suite(K, 3.2+T, pas), [(round(a, 3), b) for a, b in porte]
    def ejecter(s, h, dx):
        hd = s.hanche-.02; ch = s.cheville; o = dx+.52; y0 = .34; K = dict(p=[(0, (o+.06, y0+.10, hd)), (.55, (o, y0, hd-.03)), (.95, (o+.06, y0+.06, hd-.02)), (1.25, (o-.16, .16, hd-.10)), (1.55, (o-.10, .20, hd-.12)), (2.0, (o+.22, .02, hd-.08)), (2.4, (o+.10, y0-.02, hd)), (2.6, (o+.08, y0+.08, hd-.02))], yaw=[(0, -1.57), (1.2, -1.35), (1.6, -1.2), (2.0, -.5), (2.3, -1.1), (2.6, -1.45)], pit=[(0, .05), (.5, .2), (.95, .1), (1.3, .55), (1.55, .35), (1.9, -.05), (2.3, .12), (2.6, .08)], tors=[(0, 0), (1.3, -.2), (1.6, .1), (2., .6), (2.4, .1), (2.6, -.1)], tete=[(0, 0), (1.9, .5), (2.6, 0)], L=[(0, (o+.05, y0-.02, ch)), (1.55, (o+.05, y0-.02, ch)), (1.9, (o+.25, -.22, ch)), (2.2, (o+.25, -.22, ch)), (2.5, (o+.05, y0-.02, ch)), (2.6, (o+.05, y0-.02, ch))], Rr=[(0, (o+.09, y0+.24, ch)), (.95, (o+.09, y0+.24, ch)), (1.25, (o-.12, y0+.12, ch)), (1.95, (o-.12, y0+.12, ch)), (2.25, (o+.09, y0+.24, ch)), (2.6, (o+.09, y0+.24, ch))], hL=[(0, (dx+.14, .12, .86)), (.4, (dx+.07, .20, max(.86, h+.32))), (.6, (dx+.1, .18, max(.86, h+.32))), (.95, (dx+.62, -.28, max(.9, h+.34))), (1.3, (.18, -.10, h+.38)), (1.55, (dx*.7, -.02, h+.45)), (1.95, (o+.55, .30, 1.0)), (2.2, (o+.35, .2, .9)), (2.6, (dx+.62, -.28, max(.9, h+.34)))], whL=[(0, 0), (.38, 1), (2.1, 1), (2.35, .4), (2.6, .7)], hR=[(0, (o, y0+.3, .8)), (.95, (dx, .25, 1.)), (1.3, (.16, .10, h+.40)), (1.55, (dx*.7, .14, h+.45)), (1.95, (o+.50, .55, 1.0)), (2.3, (o+.2, .5, .9)), (2.6, (o, .5, .8))], whR=[(0, 0), (.9, 0), (1.2, 1), (2.05, 1), (2.4, 0), (2.6, 0)], po=[(0, (.4, .4)), (.4, (.9, .4)), (1.0, (.5, .3)), (1.3, (1, 1)), (1.95, (1, 1)), (2.1, (.2, .2)), (2.6, (.6, .4))])
        return s.suite(K, 2.6, dict(L=[(1.55, 1.9, .10), (2.2, 2.5, .08)], Rr=[(.95, 1.25, .08), (1.95, 2.25, .08)])), [(0, 0), (.48, 0), (.98, 1), (2.6, 1)]
    def sorti(s, h, dx):
        """le conducteur est tiré dehors, tombe, puis se relève"""
        ch = s.cheville; hd = s.hanche-.02; e = dx+1.25; pl = max(.10, h-.30); K = dict(p=[(0, (0, 0, h)), (1.3, (0, 0, h)), (1.6, (dx*.6, .06, h+.10)), (1.95, (e-.25, .42, .52)), (2.2, (e, .55, .16)), (2.9, (e+.05, .58, .15)), (3.5, (e, .52, .42)), (4.1, (e+.05, .45, hd-.06)), (4.5, (e+.05, .45, hd))], yaw=[(0, 0), (1.3, .05), (1.7, .8), (2.1, 1.3), (4.5, 1.57)], pit=[(0, -.30), (1.3, -.2), (1.6, .35), (1.95, .75), (2.2, 1.25), (2.8, 1.35), (3.5, .85), (4.1, .25), (4.5, .05)], tors=[(0, 0), (1.3, .2), (1.6, .3), (2.2, 0), (4.5, 0)], tete=[(0, 0), (.9, .5), (1.3, .6), (1.8, 0), (4.5, 0)], tp=[(0, 0), (1.9, -.3), (2.3, -.7), (3.5, -.3), (4.5, 0)], L=[(0, (.13, -.62, pl)), (1.45, (.13, -.60, pl)), (1.95, (dx+.35, -.05, .16)), (2.25, (e-.55, .42, .10)), (3.0, (e-.42, .42, .10)), (3.5, (e+.02, .34, ch)), (4.5, (e+.05, .34, ch))], Rr=[(0, (-.10, -.66, pl)), (1.45, (-.10, -.62, pl)), (2.0, (dx+.15, .20, .20)), (2.3, (e-.60, .68, .10)), (3.2, (e-.45, .66, .10)), (3.9, (e+.0, .57, ch)), (4.5, (e+.05, .57, ch))], fl=[(0, .5), (1.5, .5), (2.1, -.9), (3.1, -.9), (3.6, 0), (4.5, 0)], fr=[(0, .5), (1.5, .5), (2.1, -.9), (3.3, -.9), (3.9, 0), (4.5, 0)], hL=[(0, (.17, -.42, h+.27)), (1.0, (.17, -.42, h+.27)), (1.35, (.30, -.25, h+.45)), (1.8, (e+.05, .25, .5)), (2.15, (e+.50, .32, .10)), (3.2, (e+.45, .32, .10)), (3.7, (e+.30, .3, .5)), (4.5, (e+.1, .2, .8))], whL=[(0, 1), (3.3, 1), (3.9, 0), (4.5, 0)], hR=[(0, (-.17, -.42, h+.27)), (1.1, (-.17, -.42, h+.27)), (1.4, (.0, -.25, h+.45)), (1.8, (e+.05, .75, .5)), (2.15, (e+.50, .82, .10)), (3.2, (e+.45, .82, .10)), (3.7, (e+.30, .8, .5)), (4.5, (e+.1, .8, .8))], whR=[(0, 1), (3.3, 1), (3.9, 0), (4.5, 0)], po=[(0, (.85, .85)), (1.2, (.4, .4)), (2.2, (.05, .05)), (3.3, (.1, .1)), (4.5, (.4, .4))], kb=[(0, .8), (1.6, .8), (2.2, .97), (3.2, .97), (4.0, .5), (4.5, .4)])
        return s.suite(K, 4.5, {})
# hauteurs d'assise : clé -> (bassin assis, distance au flanc)
CLASSES = dict(bas=(.38, .56), normal=(.54, .55), haut=(.86, .56), camion=(1.32, .56))
def anime(p, arm):
    r = Rig(p, arm); info = {}
    r.ecrit('repos', [r.debout(i/90) for i in range(0, 91, 1)][::1], True); r.ecrit('marche', r.cycle(False), True); info['marche'] = r.vit; r.ecrit('course', r.cycle(True), True); info['course'] = r.vit
    for k, (h, dx) in CLASSES.items():
        F, po = r.monter(h, dx); r.ecrit('monter_'+k, F, False); info['porte_monter'] = po; r.ecrit('conduire_'+k, [r.assis(h, t=i/60) for i in range(0, 61, 4)], True)
        F, po = r.monter(h, dx, False); r.ecrit('entrer_'+k, F, False); info['porte_entrer'] = po; F, po = r.ejecter(h, dx); r.ecrit('ejecter_'+k, F, False); info['porte_ejecter'] = po; r.ecrit('sorti_'+k, r.sorti(h, dx), False)
    pose_photo(p, arm); return info
def pose_photo(p, arm):
    r = Rig(p, arm); g = random.Random(p.nom); r.ecrit('photo', [r.debout(g.random(), g.uniform(-1, 1))], False, False)
def clips(r):
    """toutes les animations sous forme brute (réutilisables sur n'importe quel personnage)"""
    C = {'repos': ([r.debout(i/90) for i in range(91)], True, None), 'marche': (r.cycle(False), True, None)}; v1 = r.vit; C['course'] = (r.cycle(True), True, None); v2 = r.vit
    for k, (h, dx) in CLASSES.items():
        C['conduire_'+k] = ([r.assis(h, t=i/60) for i in range(61)], True, None); F, p = r.monter(h, dx); C['monter_'+k] = (F, False, p); F, p = r.monter(h, dx, False); C['entrer_'+k] = (F, False, p); F, p = r.ejecter(h, dx); C['ejecter_'+k] = (F, False, p); C['sorti_'+k] = (r.sorti(h, dx), False, None)
        C['descendre_'+k] = (C['monter_'+k][0][::-1], False, [(round(3.2-a, 3), b) for a, b in C['monter_'+k][2][::-1]])
    C['moto'] = ([r.image(dict(p=(0, 0, .97), yaw=0, pit=.42+.01*math.sin(i/60*6.28), tete=.05*math.sin(i/60*6.28), tp=-.12, L=(.20, .02, .42), Rr=(-.20, .02, .42), fl=.1, fr=.1, hL=(.34, -.60, 1.06), hR=(-.34, -.60, 1.06), po=(.9, .9), pj=(.2, -1, .3))) for i in range(61)], True, None)
    return C, dict(marche=v1, course=v2)
def exporte_clips(rigs, f, pas=2):
    """JSON compact : rotations relatives par os (axes du personnage, y vers le haut) + déplacement du bassin"""
    import base64; out = {}
    for sexe, r in rigs.items():
        C, v = clips(r); o = {}
        for n, (F, bcl, porte) in C.items():
            idx = list(range(0, len(F), pas)); idx += [len(F)-1] if idx[-1] != len(F)-1 else []; Q = np.zeros((len(idx), len(r.ordre), 4), 'f4'); T = np.zeros((len(idx), 3), 'f4')
            for a, i in enumerate(idx):
                W, root, *po = F[i]; po = po[0] if po else (.35, .35); G = {}; T[a] = (root[0], root[2], -root[1])
                for b, nb in enumerate(r.ordre):
                    q = r.par[nb]; Gq = G[q] if q else np.eye(3)
                    if nb in W: g = W[nb]
                    elif nb in r.doigt: ax, sg, ii, k = r.doigt[nb]; c = po[0 if nb.endswith('L') else 1]; g = Gq@R(ax, sg*(c*(1.35 if k > 1 else 1.1)*(.8+.06*ii) if ii > 1 else c*.45))
                    else: g = Gq
                    G[nb] = g; qn = Matrix((Gq.T@g).tolist()).to_quaternion(); v4 = np.array([qn.x, qn.z, -qn.y, qn.w]); v4 = -v4 if a and v4@Q[a-1, b] < 0 else v4; Q[a, b] = v4
            o[n] = dict(boucle=bcl, t=[round(i/FPS, 4) for i in idx], q=base64.b64encode((Q*32767).astype('<i2').tobytes()).decode(), p=base64.b64encode(T.astype('<f4').tobytes()).decode(), porte=porte)
        out[sexe] = dict(os=r.ordre, vitesses=v, hanche=float(r.hanche), clips=o)
    json.dump(out, open(f, 'w'), separators=(',', ':'))
