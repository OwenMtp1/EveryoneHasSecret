"""Regroupe les petits fichiers (véhicules, coupes) en lots pour la mise en ligne : data/lot_*.glb + data/lots.json"""
import os, json, glob
D = os.path.dirname(os.path.abspath(__file__))+'/data'; idx = {}; [os.remove(f) for f in glob.glob(D+'/lot_*')]
AL = json.load(open(D+'/vehicules.json'))['alias']; zone = [AL.get(v['n'], v['n']) for v in json.load(open(D+'/q1.json'))['vehicules']]
PH = json.load(open(D+'/props.json')); US = {}  # objets réellement posés, ceux de la rue d'abord
for z in ['deco']+[q['id'] for q in json.load(open(D+'/carte.json'))['zones']]:
    for i in json.load(open(f'{D}/{z}.json'))['inst']:
        if i.get('ph') and i['o'] in PH: US.setdefault(PH[i['o']][0], (0 if z == 'deco' or not i.get('dn') else 1, len(US)))
        for l in i.get('p', ()): l[0] in PH and US.setdefault(PH[l[0]][0], (2, len(US)))
print(len(US), 'modèles utilisés')
for pre, mx in (('v_', 3.6e6), ('c_', 2.6e6), ('p_', 3.2e6), ('o_', 1.9e6)):
    F = [f for f in sorted(os.listdir(D)) if f.startswith(pre) and (pre != 'o_' or f[2:-4] in US)]; pre == 'o_' and F.sort(key=lambda f: US[f[2:-4]]); F.sort(key=lambda f: f[2:-4] != 'enzo') if pre == 'p_' else None if pre == 'o_' else F.sort(key=lambda f: (zone.index(f[2:-4]) if f[2:-4] in zone else 99)); b, k = b'', 0
    for f in F+[None]:
        d = open(f'{D}/{f}', 'rb').read() if f else b''
        if b and (not f or len(b)+len(d) > mx): open(f'{D}/lot_{pre}{k}.glb', 'wb').write(b); b = b''; k += 1
        if f: idx[f[:-4]] = [f'lot_{pre}{k}', len(b), len(d)]; b += d+b'\0'*(-len(d) % 4)
json.dump(idx, open(D+'/lots.json', 'w'), separators=(',', ':')); print({p: sum(1 for f in os.listdir(D) if f.startswith('lot_'+p)) for p in ('v_', 'c_', 'p_', 'o_')})
