"""Animations des personnages réalistes (squelette Microsoft Rocketbox) :
capture de mouvement Rocketbox (marche, course, danse, téléphone…) + entrée en voiture, conduite et éjection calculées ici.
python3 anim_rb.py <dossier public/characters du dépôt> <dossier anims> <sortie.json>"""
import bpy, sys, json, struct, base64, math, os, types, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim
from anim import Rig, R, X, Y, Z, u_, rep, FPS
def lit(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[20+n+8:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; dt = {5126: 'f4', 5123: 'u2', 5121: 'u1', 5122: 'i2', 5120: 'i1', 5125: 'u4'}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); s = v.get('byteStride') or 0; d = np.dtype(dt); r = np.frombuffer(B, d, a['count']*k, o).reshape(-1, k) if not s or s == d.itemsize*k else np.stack([np.frombuffer(B, d, k, o+q*s) for q in range(a['count'])]); r = r.astype('f8')
        if a.get('normalized'): r = r/{'i2': 32767, 'i1': 127, 'u1': 255, 'u2': 65535}[dt]
        return r
    return j, acc
def qm(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
MAP = {'root': 'Hips', 'spine05': 'Spine', 'spine03': 'Spine1', 'spine01': 'Spine2', 'neck02': 'Neck', 'head': 'Head'}
for c in 'LR':
    MAP.update({f'clavicle.{c}': f'{c}_Clavicle', f'upperarm01.{c}': f'{c}_UpperArm', f'lowerarm01.{c}': f'{c}_Forearm', f'wrist.{c}': f'{c}_Hand', f'upperleg01.{c}': f'{c}_Thigh', f'lowerleg01.{c}': f'{c}_Calf', f'foot.{c}': f'{c}_Foot'}); MAP.update({f'finger{i+1}-{k+1}.{c}': f'{c}_Finger{i}{k if k else ""}' for i in range(5) for k in range(3)})
class RigRB(Rig):
    def __init__(s, f, femme):
        j, acc = lit(f); N = j['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; W = {}
        def monde(i):
            if i in W: return W[i]
            n = N[i]; A = np.eye(4); A[:3, :3] = qm(n.get('rotation', [0, 0, 0, 1]))*np.array(n.get('scale', [1, 1, 1])); A[:3, 3] = n.get('translation', [0, 0, 0]); W[i] = (monde(par[i])@A if i in par else A); return W[i]
        idx = {n.get('name'): i for i, n in enumerate(N)}; s.nomj = {}; P = {}
        for a, b in MAP.items():
            k = b if b in idx else next((q for q in idx if q and q.replace('_', '').lower() == b.replace('_', '').lower()), None)
            if k is None: print('manque', b); continue
            s.nomj[a] = k; p = monde(idx[k])[:3, 3]; P[a] = np.array([p[0], -p[2], p[1]])
        s.B = s.ordre = [a for a in MAP if a in P]; s.J = P; inv = {idx[v]: k for k, v in s.nomj.items()}; s.par = {}
        for a in s.B:
            i = par.get(idx[s.nomj[a]]); 
            while i is not None and i not in inv: i = par.get(i)
            s.par[a] = inv.get(i)
        s.ordre.sort(key=lambda a: (lambda n: n)(sum(1 for _ in s.chaine(a)))); print({a: s.par[a] for a in s.B if 'finger' not in a}); T = {}
        for a in s.B:
            e = [b for b in s.B if s.par[b] == a]; T[a] = P[e[0]] if len(e) == 1 else P[a]+(P[a]-P[s.par[a]] if s.par[a] else np.array([0, 0, .1]))*.8
        for c in 'LR': t = monde(idx[f'{c}_Toe0'])[:3, 3]; T['foot.'+c] = np.array([t[0], -t[2], t[1]])
        s.T = T; s.L0 = {}; J = P; s.f = femme; s.nom = os.path.basename(f); Vz = min(acc(p['attributes']['POSITION'])[:, 1].min() for m in j['meshes'] for p in m['primitives']); s.sol = 0.; print('sol sommets', Vz)
        for c in 'LR':
            a, b, w = J['upperarm01.'+c], J['lowerarm01.'+c], J['wrist.'+c]; s.L0['bras'+c] = (np.linalg.norm(b-a), np.linalg.norm(w-b)); sg = 1 if c == 'L' else -1; k = u_(np.cross(b-a, w-b)); n0 = u_(np.cross(b-a, np.array([0, -1., 0]))) ; s.L0['Fb'+c] = rep(b-a, n0); s.L0['Fa'+c] = rep(w-b, n0)
            a, b, w = J['upperleg01.'+c], J['lowerleg01.'+c], J['foot.'+c]; s.L0['jambe'+c] = (np.linalg.norm(b-a), np.linalg.norm(w-b)); s.L0['Fc'+c] = rep(b-a, X); s.L0['Fm'+c] = rep(w-b, X); to = u_((T['foot.'+c]-w)*[1, 1, 0]); s.L0['ouv'+c] = math.atan2(to[0], -to[1])
        s.cheville = J['foot.L'][2]; s.hanche = J['upperleg01.L'][2]; s.doigt = {}
        for c in 'LR':
            w = J['wrist.'+c]; n1 = u_(np.cross(J['finger2-1.'+c]-w, J['finger5-1.'+c]-w))
            for i in range(1, 6):
                for k in (1, 2, 3):
                    b = f'finger{i}-{k}.{c}'
                    if b in J: s.doigt[b] = (u_(np.cross(u_(T[b]-J[b]), n1)), -(1 if c == 'L' else -1), i, k)
    def tronc(s, W, *a, **k):
        Rig.tronc(s, W, *a, **k)
        for c in 'LR': W['clavicle.'+c] = W['spine01']
    def chaine(s, a):
        while a: yield a; a = s.par.get(a)
def clips(r):
    C = {}
    for k, (h, dx) in anim.CLASSES.items():
        C['conduire_'+k] = ([r.assis(h, t=i/60) for i in range(61)], True, None); F, p = r.monter(h, dx); C['monter_'+k] = (F, False, p); F, p = r.monter(h, dx, False); C['entrer_'+k] = (F, False, p); F, p = r.ejecter(h, dx); C['ejecter_'+k] = (F, False, p); C['sorti_'+k] = (r.sorti(h, dx), False, None); C['descendre_'+k] = (C['monter_'+k][0][::-1], False, [(round(3.2-a, 3), b) for a, b in C['monter_'+k][2][::-1]])
    C['moto'] = ([r.image(dict(p=(0, 0, .97), yaw=0, pit=.36+.01*math.sin(i/60*6.28), tete=.05*math.sin(i/60*6.28), tp=-.10, L=(.20, -.06, .42), Rr=(-.20, -.06, .42), fl=.1, fr=.1, hL=(.33, -.56, 1.12), hR=(-.33, -.56, 1.12), po=(.9, .9), pj=(.2, -1, .3))) for i in range(61)], True, None); return C
def calcules(r, pas=2):
    from mathutils import Matrix
    o = {}
    for n, (F, bcl, porte) in clips(r).items():
        idx = list(range(0, len(F), pas)); idx += [len(F)-1] if idx[-1] != len(F)-1 else []; Q = np.zeros((len(idx), len(r.ordre), 4)); T = np.zeros((len(idx), 3), 'f4')
        for a, i in enumerate(idx):
            W, root, *po = F[i]; po = po[0] if po else (.35, .35); G = {}; T[a] = (root[0], root[2], -root[1])
            for b, nb in enumerate(r.ordre):
                q = r.par[nb]; Gq = G[q] if q else np.eye(3)
                if nb in W: g = W[nb]
                elif nb in r.doigt: ax, sg, ii, k = r.doigt[nb]; c = po[0 if nb.endswith('L') else 1]; g = Gq@R(ax, sg*(c*(1.35 if k > 1 else 1.1)*(.8+.06*ii) if ii > 1 else c*.45))
                else: g = Gq
                G[nb] = g; qn = Matrix((Gq.T@g).tolist()).to_quaternion(); v = np.array([qn.x, qn.z, -qn.y, qn.w]); Q[a, b] = -v if a and v@Q[a-1, b] < 0 else v
        o[n] = dict(boucle=bcl, t=[round(i/FPS, 4) for i in idx], q=base64.b64encode((Q*32767).astype('<i2').tobytes()).decode(), p=base64.b64encode(T.astype('<f4').tobytes()).decode(), porte=porte)
    return o
def captures(f):
    j, acc = lit(f); N = j['nodes']; out = {}; os_ = None; v = {}
    for a in j['animations']:
        ch = {}; pos = None
        for c in a['channels']:
            s = a['samplers'][c['sampler']]; t = acc(s['input'])[:, 0]; d = acc(s['output']); n = N[c['target']['node']]['name']
            if c['target']['path'] == 'rotation': ch[n] = (t, d)
            elif c['target']['path'] == 'translation' and n == 'Bip01': pos = (t, d)
        os_ = os_ or [n for n in ch]; D_ = max(t[-1] for t, _ in ch.values()); loc = a['name'] in ('marche', 'marche_vite', 'marche_cool', 'course', 'sprint'); fps = 24 if loc else 12; fin = min(D_, D_ if loc else 9. if a['name'] != 'salut' else 5); n = max(2, int(round(fin*fps))+1); tt = np.linspace(0, fin, n); fond = 0 if loc or fin == D_ else .8
        def ech(t, d, x):
            i = np.clip(np.searchsorted(t, x)-1, 0, max(0, len(t)-2)); 
            if len(t) < 2: return np.repeat(d[:1], len(x), 0)
            u = np.clip((x-t[i])/np.maximum(t[i+1]-t[i], 1e-6), 0, 1)[:, None]; A, B = d[i], d[i+1]
            if d.shape[1] == 4: B = np.where((A*B).sum(1, keepdims=True) < 0, -B, B)
            q = A*(1-u)+B*u; return q/np.linalg.norm(q, axis=1, keepdims=True) if d.shape[1] == 4 else q
        def boucle(t, d):
            q = ech(t, d, tt)
            if fond: # retour doux vers la première image
                w = np.clip((tt-(fin-fond))/fond, 0, 1)[:, None]; w = w*w*(3-2*w); q0 = q[:1]; s_ = np.where((q*q0).sum(1, keepdims=True) < 0, -1, 1) if d.shape[1] == 4 else 1; q = q*(1-w)+q0*s_*w; q = q/np.linalg.norm(q, axis=1, keepdims=True) if d.shape[1] == 4 else q
            return q
        Q = np.stack([boucle(*ch[n_]) if n_ in ch else np.tile([0, 0, 0, 1.], (n, 1)) for n_ in os_], 1)
        for b in range(1, n): Q[b] = np.where((Q[b]*Q[b-1]).sum(1, keepdims=True) < 0, -Q[b], Q[b])
        P = boucle(*pos) if pos else np.tile([0, .9, 0], (n, 1)); ex = a.get('extras') or {}; v[a['name']] = ex.get('speed') or ex.get('vitesse')
        out[a['name']] = dict(boucle=a['name'] != 'salut', abs=1, t=[round(float(x), 4) for x in tt], q=base64.b64encode((Q*32767).round().astype('<i2').tobytes()).decode(), p=base64.b64encode(P.astype('<f4').tobytes()).decode())
    return os_, out, j
if __name__ == '__main__':
    PC, AN, SORT = sys.argv[1:4]; out = {}
    for sexe, f, g in (('homme', 'm01', 'm'), ('femme', 'f04', 'f')):
        r = RigRB(f'{PC}/{f}.glb', g == 'f'); os_, C, j = captures(f'{AN}/anims-{g}.glb'); print(json.dumps(j.get('extras'))[:900]); K = calcules(r); out[sexe] = dict(os=[r.nomj[a] for a in r.ordre], osa=os_, hanche=float(r.hanche), clips={**C, **K}); out[sexe]['extras'] = j.get('extras')
    json.dump(out, open(SORT, 'w'), separators=(',', ':')); print(os.path.getsize(SORT)/1e6, 'Mo')
