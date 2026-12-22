"""Réseau routier et trottoirs pour la circulation : python3 web/reseau.py -> data/reseau.json
n : carrefours [x, y, z, feu] ; a : tronçons {i, j, t, w, v, o: [décalages des voies], p: axe} ; t : trottoirs (allers-retours des passants)"""
import sys, os, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/../scripts/zones')
import plan as P
VOIES = dict(avenue=(1.85, 5.2), boulevard=(3.7, 7.4), rue=(2.6,), residentiel=(1.95,), pavee=(2.2,), acces=(2.5,), montagne=(1.95,), centre=(2.2,)); VIT = dict(avenue=13, boulevard=15, rue=11, residentiel=8.5, pavee=7.5, acces=9, montagne=12, centre=9.5)
AX = {k: (P.ROUTES[k][0], np.array(A), np.array(P.ALT[k])) for k, A in P.AXES.items() if P.ROUTES[k][0] != 'chemin'}
for k, pts in (('centre_eo', [(-82, 0), (82, 0)]), ('centre_ns', [(0, -67), (0, 67)])): A = P.lisse(pts); AX[k] = ('centre', A, np.zeros(len(A)))
W = {**{t: v[0] for t, v in P.TYPES.items()}, 'centre': 4.4}; TR = {**{t: v[1] for t, v in P.TYPES.items()}, 'centre': 3.2}
S = {k: np.r_[0, np.cumsum(np.linalg.norm(np.diff(a[1], axis=0), axis=1))] for k, a in AX.items()}; cou = {k: [] for k in AX}; N = []
def noeud(x, y, z):
    for i, n in enumerate(N):
        if math.hypot(n[0]-x, n[1]-y) < 7: return i
    N.append([round(float(x), 2), round(float(y), 2), round(float(z), 2)]); return len(N)-1
def proj(k, p):
    A = AX[k][1]; a, b = A[:-1], A[1:]; v = b-a; t = np.clip(((p-a)*v).sum(1)/(v*v).sum(1), 0, 1); q = a+v*t[:, None]; d = np.hypot(*(q-p).T); i = d.argmin(); return d[i], S[k][i]+t[i]*math.dist(a[i], b[i]), q[i], AX[k][2][i]
K = list(AX)
for i, k in enumerate(K):
    for l in K[:i]:
        A, B = AX[k][1], AX[l][1]; X = []
        for e in (A[0], A[-1]): d, s, q, z = proj(l, e); d < 4 and X.append((q, z))
        for e in (B[0], B[-1]): d, s, q, z = proj(k, e); d < 4 and X.append((q, z))
        a, u, b, v = A[:-1, None], np.diff(A, axis=0)[:, None], B[None, :-1], np.diff(B, axis=0)[None]; c = u[..., 0]*v[..., 1]-u[..., 1]*v[..., 0]; w = b-a
        with np.errstate(all='ignore'): t = (w[..., 0]*v[..., 1]-w[..., 1]*v[..., 0])/c; r = (w[..., 0]*u[..., 1]-w[..., 1]*u[..., 0])/c
        for m, n in zip(*np.where((np.abs(c) > 1e-6) & (t >= 0) & (t <= 1) & (r >= 0) & (r <= 1))): X.append((A[m]+(A[m+1]-A[m])*t[m, n], AX[k][2][m]))
        for q, z in X: n = noeud(*q, z); [cou[g].append((proj(g, np.array(N[n][:2]))[1], n)) for g in (k, l)]
E = []
for k in K:
    t, A, Z = AX[k]; L = []
    for s, n in sorted(set(cou[k])):
        if not L or L[-1][1] != n: L.append((s, n))
    for (s0, i), (s1, j) in zip(L, L[1:]):
        if s1-s0 < 12: continue
        m = max(2, int((s1-s0)/4)+1); s = np.linspace(s0, s1, m); E.append(dict(i=i, j=j, t=t, r=k, w=W[t], v=VIT[t], o=VOIES[t], p=[[round(float(np.interp(q, S[k], c)), 2) for c in (A[:, 0], A[:, 1], Z)] for q in s]))
while True: # impasses
    g = [0]*len(N); [(g.__setitem__(e['i'], g[e['i']]+1), g.__setitem__(e['j'], g[e['j']]+1)) for e in E]; F = [e for e in E if g[e['i']] > 1 and g[e['j']] > 1]
    if len(F) == len(E): break
    E = F
GR = {'avenue', 'boulevard', 'rue', 'centre'}
for i, n in enumerate(N): T_ = [e['t'] for e in E if i in (e['i'], e['j'])]; n.append(int(len(T_) > 2 and sum(t in GR for t in T_) >= 3))
def dec(A, d): v = np.gradient(A, axis=0); v /= np.linalg.norm(v, axis=1)[:, None]; return A+np.stack([-v[:, 1], v[:, 0]], 1)*d
T = []
for k, (t, A, Z) in AX.items():
    if TR[t] < 1.5 or k.startswith('acces_a'): continue
    for sd in (1, -1):
        d = sd*(W[t]+TR[t]*.52); B = dec(A, d); q = int(len(B)//45)+1
        for c in np.array_split(np.arange(1, len(B)-1), q):
            if len(c) > 6: T.append([[round(float(v), 2) for v in (*B[i], .15)] for i in c[::4]])
D = json.load(open(H+'/data/monde.json')); G = []
for z in json.load(open(H+'/data/carte.json'))['zones']: # voitures garées : une voie occupée n'est pas utilisée
    G += [v['p'][:2] for v in json.load(open(f"{H}/data/{z['id']}.json")).get('vehicules', [])]
G = np.array(G)
for e in E:
    A = np.array(e['p'])[:, :2]; e['o'] = [list(e['o']), list(e['o'])]
    for sens in (0, 1):
        for o in list(e['o'][sens]):
            B = dec(A, -o if sens == 0 else o); C = np.concatenate([B[:-1]+(B[1:]-B[:-1])*u for u in (0, .33, .66)]); m = np.hypot(*(C[:, None]-G[None]).transpose(2, 0, 1)).min()
            if m < 1.95: e['o'][sens].remove(o); print('voie prise', e['r'], sens, o, round(m, 2))
json.dump(dict(n=N, a=E, t=T), open(H+'/data/reseau.json', 'w'), separators=(',', ':')); print(len(N), 'carrefours', sum(n[3] for n in N), 'feux', len(E), 'tronçons', len(T), 'trottoirs'); [print(e['r'], N[e['i']][:2], N[e['j']][:2], e['o']) for e in E]
f = H+'/data/q1.json'; D = json.load(open(f)); n = 0 # les anciens feux fixes du centre laissent la place aux feux animés
for it in D['inst']:
    if 'l' not in it or len(it['l']) % 10: continue
    l = it['l']; R = [l[i:i+10] for i in range(0, len(l), 10)]; G = [r for r in R if (round(abs(r[0]), 2), round(abs(r[1]), 2)) not in ((8.6, 7.7), (6.2, 9.8))]; n += len(R)-len(G); it['l'] = [v for r in G for v in r]
D['inst'] = [it for it in D['inst'] if it.get('l') != []]; n and json.dump(D, open(f, 'w'), separators=(',', ':')); print('feux fixes retirés', n)
