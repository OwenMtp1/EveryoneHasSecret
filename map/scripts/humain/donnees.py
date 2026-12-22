"""Prépare humain/base.npz depuis MakeHuman (CC0) : maillage, morphologies utiles, squelette."""
import json, os, sys, numpy as np
D = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); V, UV, F, U, G, g = [], [], [], [], [], None
for l in open(D+'/3dobjs/base.obj'):
    p = l.split()
    if not p: continue
    if p[0] == 'v': V.append([float(x) for x in p[1:4]])
    elif p[0] == 'vt': UV.append([float(x) for x in p[1:3]])
    elif p[0] == 'g': g = p[1]
    elif p[0] == 'f': q = [x.split('/') for x in p[1:5]]; q = q+[q[2]] if len(q) == 3 else q; F.append([int(x[0])-1 for x in q]); U.append([int(x[1])-1 if len(x) > 1 and x[1] else 0 for x in q]); G.append(g)
T = {}
def tg(p, n):
    f = f'{D}/targets/{p}.target'
    if os.path.exists(f): a = [l.split() for l in open(f) if l.strip() and not l.startswith('#')]; T[n] = (np.array([int(x[0]) for x in a], 'i4'), np.array([[float(y) for y in x[1:4]] for x in a], 'f4').reshape(-1, 3))
for s in ('male', 'female'):
    for a in ('young', 'old'):
        for e in ('african', 'asian', 'caucasian'): tg(f'macrodetails/{e}-{s}-{a}', f'E/{e}-{s}-{a}')
        for m in ('min', 'average', 'max'):
            for w in ('min', 'average', 'max'):
                tg(f'macrodetails/universal-{s}-{a}-{m}muscle-{w}weight', f'U/{s}-{a}-{m}-{w}')
                for h in ('min', 'max'): tg(f'macrodetails/height/{s}-{a}-{m}muscle-{w}weight-{h}height', f'H/{s}-{a}-{m}-{w}-{h}')
                tg(f'macrodetails/proportions/{s}-{a}-{m}muscle-{w}weight-idealproportions', f'P/{s}-{a}-{m}-{w}')
for d in ('nose', 'mouth', 'cheek', 'chin', 'eyes', 'head', 'forehead', 'eyebrows', 'ears', 'neck'):
    for f in sorted(os.listdir(f'{D}/targets/{d}')):
        if f.endswith('.target'): tg(f'{d}/{f[:-7]}', f'D/{f[:-7]}')
sk = json.load(open(D+'/rigs/default.mhskel')); wt = json.load(open(D+'/rigs/default_weights.mhw'))['weights']; gs = sorted(set(G))
np.savez_compressed(H+'/base.npz', V=np.array(V, 'f4'), UV=np.array(UV, 'f4'), F=np.array(F, 'i4'), U=np.array(U, 'i4'), G=np.array([gs.index(x) for x in G], 'i2'), noms=np.array(gs), **{'Ti/'+k: v[0] for k, v in T.items()}, **{'Td/'+k: v[1].astype('f2') for k, v in T.items()})
json.dump(dict(os={k: dict(h=sk['joints'][v['head']], t=sk['joints'][v['tail']], p=v['parent']) for k, v in sk['bones'].items()}, poids={k: [[i, round(w, 4)] for i, w in v] for k, v in wt.items()}), open(H+'/squelette.json', 'w'), separators=(',', ':')); print(len(T), 'morphologies', os.path.getsize(H+'/base.npz')//1000, 'ko')
