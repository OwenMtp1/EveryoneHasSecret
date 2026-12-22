"""Dos de livres (étagères réalistes) : textures/dos_livres.png, 4 rangées de 2 m environ, hauteurs irrégulières, fond transparent."""
import random, os
from PIL import Image, ImageDraw, ImageFilter
T = os.path.dirname(os.path.abspath(__file__))+'/../textures'; W, H = 2048, 1024; R = random.Random(5); im = Image.new('RGBA', (W, H), (20, 14, 10, 255)); d = ImageDraw.Draw(im)
PAL = [(92, 38, 32), (44, 58, 74), (38, 62, 48), (122, 96, 58), (60, 42, 32), (150, 134, 108), (28, 28, 32), (104, 62, 40), (70, 78, 84), (134, 52, 40), (176, 160, 132), (52, 44, 66), (88, 92, 62), (190, 180, 160), (40, 74, 82)]
for r in range(4):
    y1 = (r+1)*256; x = 0
    while x < W:
        n = R.choice((1, 1, 1, 2, 4, 6)); c0 = R.choice(PAL); w0 = R.randint(18, 46); h0 = R.randint(178, 240)
        for k in range(n):
            if R.random() < .03 and n == 1: x += R.randint(14, 40); break
            c = tuple(max(8, min(235, int(v*R.uniform(.88, 1.1)))) for v in c0); y0 = y1-h0+R.randint(-2, 2); d.rectangle((x, y0, x+w0, y1), fill=c+(255,))
            for i in range(w0): q = abs(i/w0-.42)*1.7; d.line((x+i, y0, x+i, y1), fill=tuple(int(v*(1.12-.62*q*q)) for v in c)+(255,))
            g = R.choice(((206, 176, 104), (232, 226, 212), (24, 22, 20))); a = R.randint(12, 30); [d.line((x+2, yy, x+w0-2, yy), fill=g+(255,), width=R.choice((1, 2))) for yy in (y0+a, y0+a+5, y1-a)]
            m = x+w0//2; tw = max(5, w0//3); yy = y0+a+16
            while yy < y1-a-24: L = R.randint(5, 15); d.rectangle((m-tw//2, yy, m+tw//2, yy+L), fill=tuple(int((u*2+v)/3) for u, v in zip(g, c))+(255,)) if R.random() < .72 else None; yy += L+R.randint(2, 6)
            d.line((x+w0, y0, x+w0, y1), fill=(12, 9, 8, 255), width=2); x += w0+1
im.filter(ImageFilter.GaussianBlur(.7)).convert('RGB').save(T+'/dos_livres.png')
