"""Nouvelles matières photo (Poly Haven, CC0) pour les nouveaux quartiers et le relief. Attend les images brutes dans /tmp/ph/tex."""
import json, os, numpy as np
from PIL import Image
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); S = json.load(open(T+'/tailles.json')); dims = json.load(open('/tmp/ph/dims.json'))
L = dict(vieux_pave='cobblestone_floor_04', pave_rond='cobblestone_floor_08', tuiles_p='clay_roof_tiles_02', marbre_b='marble_01', pierre_t='white_sandstone_blocks_02', moellon='stone_brick_wall_001', medieval='medieval_blocks_02', enduit_v='plastered_wall_04', enduit_b='beige_wall_001', planches='dark_wooden_planks', tole_o='corrugated_iron_02', beton_b='concrete_wall_008', roche_m='cliff_side', roche_a='aerial_rocks_02', neige='snow_02', sable_p='coast_sand_01', sol_foret='forest_ground_04', herbe_l='leafy_grass', herbe_r='aerial_grass_rock', briques_v='castle_brick_02_red', pave_b='brick_pavement_02')
for n, s in L.items():
    if not os.path.exists(f'/tmp/ph/tex/{s}_c.jpg'): print('manque', s); continue
    im = Image.open(f'/tmp/ph/tex/{s}_c.jpg').convert('RGB').resize((2048, 2048), 3); a = np.asarray(im).astype('f4')/255; mo = dict(moellon=.40, medieval=.42, tole_o=.46, planches=.26, briques_v=.40, beton_b=.52, roche_m=.36).get(n); l_ = (a@np.array([.3, .59, .11])).mean(); a = np.clip(a*(mo/l_), 0, None) if mo else a; a = a/(1+np.maximum(a-.8, 0)); im = Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')); im.save(f'{T}/{n}_c.jpg', quality=86); q = lambda m: Image.open(f'/tmp/ph/tex/{s}_{m}.jpg').convert('RGB').resize((1024, 1024), 3)
    q('n').save(f'{T}/{n}_n.jpg', quality=84); r = q('r').convert('L'); z = Image.new('L', r.size); Image.merge('RGB', (z, r, z)).save(f'{T}/{n}_r.jpg', quality=80); S[n] = round(dims[s], 2)
json.dump(S, open(T+'/tailles.json', 'w'))
