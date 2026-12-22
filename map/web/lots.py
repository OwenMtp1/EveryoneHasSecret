"""Regroupe les petits fichiers (véhicules, coupes) en lots pour la mise en ligne : data/lot_*.glb + data/lots.json"""
import os, json, glob
D = os.path.dirname(os.path.abspath(__file__))+'/data'; idx = {}; [os.remove(f) for f in glob.glob(D+'/lot_*')]
AL = json.load(open(D+'/vehicules.json'))['alias']; zone = [AL.get(v['n'], v['n']) for v in json.load(open(D+'/q1.json'))['vehicules']]
for pre, mx in (('v_', 3.6e6), ('c_', 2.6e6), ('p_', 3.2e6)):
    F = [f for f in sorted(os.listdir(D)) if f.startswith(pre)]; F.sort(key=lambda f: f[2:-4] != 'enzo') if pre == 'p_' else F.sort(key=lambda f: (zone.index(f[2:-4]) if f[2:-4] in zone else 99)); b, k = b'', 0
    for f in F+[None]:
        d = open(f'{D}/{f}', 'rb').read() if f else b''
        if b and (not f or len(b)+len(d) > mx): open(f'{D}/lot_{pre}{k}.glb', 'wb').write(b); b = b''; k += 1
        if f: idx[f[:-4]] = [f'lot_{pre}{k}', len(b), len(d)]; b += d+b'\0'*(-len(d) % 4)
json.dump(idx, open(D+'/lots.json', 'w'), separators=(',', ':')); print({p: sum(1 for f in os.listdir(D) if f.startswith('lot_'+p)) for p in ('v_', 'c_', 'p_')})
