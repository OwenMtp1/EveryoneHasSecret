"""peinture des pièces : saleté réduite au-dessus du soubassement (une seule passe, à lancer après textures2.py)"""
import numpy as np, os
from PIL import Image
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')
for n, y, k, lu in (('police', .645, .30, 1.10), ('laundry', .615, .30, 1.05), ('shop', .665, .30, 1.05), ('diner', .655, .30, 1.05), ('bain', .555, .30, 1.06), ('apart', .92, .30, 1.12), ('garage', .57, .6, 1.03), ('barber', .58, .5, 1.), ('bar', .63, .6, 1.)):
    f = f'{T}/w_{n}_c.jpg'; a = np.array(Image.open(f).convert('RGB')).astype(np.float32); h = int(a.shape[0]*y); z = a[:h]; m = z.mean((0, 1)); a[:h] = m*lu+(z-m)*k; Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f, quality=92)
