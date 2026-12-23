"""rameaux plus fournis : plusieurs copies du même rameau, tournées et ombrées, dans la même image (couverture 15 % -> 45 %)"""
import numpy as np, sys, os
from PIL import Image, ImageEnhance
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); S = sys.argv[1] if len(sys.argv) > 1 else T
for n, cop in dict(hetre_1=[(38, .95, .55, .10, -.02), (-35, .9, .62, -.08, .06), (180, .9, .7, .02, .02), (90, .9, .78, 0, .04), (-90, .85, .88, .05, 0), (14, .95, .95, -.03, -.05), (0, 1, 1, 0, 0)], platane_0=[(180, .95, .6, .02, .0), (24, .9, .68, .12, -.05), (-24, .9, .76, -.12, -.05), (165, .85, .88, -.08, .1), (8, .9, .95, .06, -.12), (0, 1, 1, 0, 0)], robinier_0=[(180, .95, .6, -.02, .0), (-26, .9, .7, .1, -.05), (26, .9, .78, -.1, -.05), (195, .85, .88, .08, .1), (0, 1, 1, 0, 0)]).items():
    im = Image.open(f'{S}/feuilles_{n}.png').convert('RGBA'); w, h = im.size; W = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for a, k, lu, dx, dy in cop:
        q = im.resize((int(w*k), int(h*k)), Image.LANCZOS); g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); g.paste(q, ((w-q.width)//2, (h-q.height)//2)); g = g.rotate(a, Image.BICUBIC, translate=(int(dx*w), int(dy*h))); al = g.getchannel('A'); g = ImageEnhance.Brightness(g.convert('RGB')).enhance(lu); g.putalpha(al.point(lambda v: 255 if v > 150 else v)); W.alpha_composite(g)
    A = np.array(W); m = A[..., 3] > 100; A[~m, :3] = A[m, :3].mean(0); print(n, m.mean().round(2)); Image.fromarray(A).save(f'{T}/feuilles_{n}.png')
# érable : une feuille par carte -> grappe de feuilles
import random; r = random.Random(4); im = Image.open(f'{S}/feuilles_erable_1.png').convert('RGBA').resize((512, 512), Image.LANCZOS); W = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
for i in range(30):
    k = r.uniform(.38, .5); q = im.resize((int(512*k),)*2, Image.LANCZOS).rotate(r.uniform(0, 360), Image.BICUBIC, expand=True); al = q.getchannel('A'); q = ImageEnhance.Brightness(q.convert('RGB')).enhance(.55+.42*i/29); q.putalpha(al); W.alpha_composite(q, (int(np.clip(r.gauss(256, 105)-q.width/2, 0, 511-q.width)), int(np.clip(r.gauss(256, 105)-q.height/2, 0, 511-q.height))))
A = np.array(W); m = A[..., 3] > 100; A[~m, :3] = A[m, :3].mean(0); print('erable', m.mean().round(2)); Image.fromarray(A).save(f'{T}/feuilles_erable_1.png')
