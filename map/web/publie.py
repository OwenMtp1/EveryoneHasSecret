"""Prépare la version en ligne : python3 web/publie.py <dossier>. Regroupe chaque quartier et les reliefs de matières en paquets compressés."""
import os, sys, gzip, shutil, re, json
W = os.path.dirname(os.path.abspath(__file__)); D = W+'/data/'; O = sys.argv[1]; shutil.rmtree(O, ignore_errors=True); os.makedirs(O+'/data'); idx = {}; G = {}
[shutil.copy(f'{W}/{f}', O) for f in ('index.html', 'jeu.js', 'rendu.js', 'trafic.js')]; Z = [z['id'] for z in json.load(open(D+'carte.json'))['zones']]
def ecrit(n, b, gz=True): open(f'{O}/data/{n}', 'wb').write(gzip.compress(b, 9, mtime=0) if gz else b)
for f in sorted(os.listdir(D)):
    if re.match(r'(v_|c_|p_|o_|\.)', f) or f == 'paquets.json': continue
    m = re.match(r'([a-z]+\d*)(_ext|_objets|_col)?\.(glb|json)$', f)
    if m and m[1] in Z: G.setdefault('zone_'+m[1], []).append(f)
    elif re.match(r'q[234]_int_', f): G.setdefault('interieurs_'+f[:2], []).append(f)
    elif re.match(r'tx_w_.*_c\.webp$', f): G.setdefault('murs', []).append(f)
    elif re.match(r'tx_(asphalt|sidewalk|feuilles|foret|grass|bark|concrete|brick|roche|sable|neige|sol_foret|herbe|tole|metal|stone|stucco|dirt|gravel|paint)', f) and f.endswith('_c.webp'): G.setdefault('dehors', []).append(f)
    elif re.match(r'tx_.*_c\.webp$', f): G.setdefault('matieres', []).append(f)
    elif re.match(r'tx_.*_[nr]\.webp$', f): G.setdefault('reliefs', []).append(f)
    else: ecrit(f, open(D+f, 'rb').read(), f.endswith('.glb') or f == 'lumiere.bin')
for g, F in G.items():
    b = b''
    for f in F: d = open(D+f, 'rb').read(); idx[f] = [g+'.glb', len(b), len(d)]; b += d
    ecrit(g+'.glb', b)
json.dump(idx, open(O+'/data/paquets.json', 'w'), separators=(',', ':')); print(len(os.listdir(O+'/data')), 'fichiers', round(sum(os.path.getsize(f'{O}/data/{f}') for f in os.listdir(O+'/data'))/1e6, 1), 'Mo')
