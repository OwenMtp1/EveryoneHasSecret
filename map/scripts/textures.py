"""Génère toutes les textures PBR du quartier (tuilables). Œuvre originale, CC0."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); os.makedirs(OUT, exist_ok=True)
N = 1024
R = np.random.default_rng(7)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def noise(beta=1.0, lo=0, hi=1e9, n=N, ax=1, ay=1):
    """bruit 1/f tuilable (FFT), normalisé 0..1 ; ax/ay étirent."""
    f = np.fft.fft2(R.standard_normal((n, n)))
    fy, fx = np.meshgrid(np.fft.fftfreq(n)*n*ay, np.fft.fftfreq(n)*n*ax, indexing='ij')
    r = np.hypot(fx, fy); r[0, 0] = 1
    a = r**(-beta); a[(r < lo) | (r > hi)] = 0; a[0, 0] = 0
    x = np.real(np.fft.ifft2(f*a)); x = (x-x.mean())/(x.std()+1e-9)
    return np.clip(x*0.18+0.5, 0, 1)
def lerp(a, b, t): return a+(b-a)*t
def col(h): return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def mix(c1, c2, t): return lerp(col(c1)[None, None], col(c2)[None, None], t[..., None])
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def save(name, rgb, h, rough, k=4.0):
    Image.fromarray((np.clip(rgb, 0, 1)*255).astype('uint8')).save(f'{OUT}/{name}_c.jpg', quality=88)
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(f'{OUT}/{name}_n.jpg', quality=88)
    r = np.clip(rough, 0.03, 1); z = np.zeros_like(r)
    # canal G = rugosité (convention glTF)
    Image.fromarray((np.dstack([z, r, z])*255).astype('uint8')).save(f'{OUT}/{name}_r.jpg', quality=85)
def grid(nx, ny, stag=0.0, gap=(.02, .06)):
    """cellules : (id par cellule, masque 1=dalle 0=joint)"""
    y, x = np.mgrid[0:N, 0:N]/N
    row = np.floor(y*ny).astype(int); xs = x*nx+stag*(row % 2)
    c = np.floor(xs).astype(int) % nx
    fx = xs % 1; fy = (y*ny) % 1
    dx = np.minimum(fx, 1-fx); dy = np.minimum(fy, 1-fy)
    m = ss(gap[0]*.5, gap[0], dx)*ss(gap[1]*.5, gap[1], dy)
    return row*nx+c, m
def rnd(ids): return R.random(ids.max()+1)[ids]

big, mid, fine = noise(1.6), noise(1.0, 4), noise(0.2, 60)
# --- sols extérieurs
g = noise(0.0, 90); sp = ss(.62, .8, g); pit = ss(.62, .8, noise(0, 120))
save('asphalt', mix('2c2c2e', '46464a', big)*(0.8+.4*g[..., None])+sp[..., None]*.10-pit[..., None]*.06, g*.6+sp*.5-pit*.4, .82+.12*big-.1*sp, 2.2)
stain = ss(.35, .95, noise(1.9, 2))
base = mix('8f8c86', 'aaa69e', mid)*(0.88+.24*fine[..., None])
save('concrete', base*(1-.12*stain[..., None]), mid*.5+fine*.35, .82+.1*fine, 1.6)
ids, m = grid(2, 2, 0, (.008, .008)); t = rnd(ids)
gum = ss(.80, .83, noise(.4, 14, 60))
save('sidewalk', base*(.9+.14*t[..., None])*(1-.25*stain[..., None])*(.45+.55*m[..., None])*(1-.45*gum[..., None]), m*1.2+fine*.3, .85-.1*stain, 2)
save('gravel', mix('6f6b65', 'a39d93', noise(0, 40, 160))*(.7+.6*g[..., None]), noise(0, 40, 160), .95+0*g, 4)
gr = noise(.3, 50, ax=.35); save('grass', mix('26361a', '5d7434', gr)*(.75+.5*big[..., None]), gr, .9+0*g, 5)
save('dirt', mix('3d2f22', '6b563f', mid)*(.8+.4*fine[..., None]), mid+fine*.5, .95+0*g, 4)
# --- murs
def brick(name, c1, c2, mortar, worn=0):
    ids, m = grid(8, 24, .5, (.045, .13)); m = np.clip(m-ss(.7, .95, noise(.6, 30))*.35, 0, 1)
    t = rnd(ids); rgb = mix(c1, c2, t)*(.78+.44*fine[..., None])*(.9+.2*big[..., None])
    dark = (rnd(ids) > .93)[..., None]; rgb = rgb*np.where(dark, .62, 1)
    rgb = lerp(col(mortar)*(.8+.4*mid[..., None]), rgb, m[..., None])
    save(name, rgb*(1-.09*stain[..., None]), m*1.1+fine*.28+t*.12, .9-.08*m, 3.2)
brick('brick_red', '7a3526', '99503a', '9c948a'); brick('brick_tan', 'a88a66', 'c2a681', 'b0a698'); brick('brick_dark', '43332d', '5f4a40', '79726b')
st = noise(.3, 30); save('stucco', mix('cfcac0', 'e6e2da', big)*(.92+.16*st[..., None])*(1-.10*stain[..., None]), st, .92+0*st, 2.6)
save('plaster', mix('e4e1da', 'eeece7', big)*(.98+.04*fine[..., None]), noise(.6, 40)*.5, .88+0*st, .8)
ids, m = grid(2, 4, .5, (.006, .012)); t = rnd(ids)
save('stone', mix('b3a994', 'c4bba6', t)*(.86+.28*mid[..., None])*(.55+.45*m[..., None])*(1-.16*stain[..., None]), m+fine*.25+mid*.3, .78+0*m, 2.4)
ids, m = grid(6, 12, .5, (.02, .04)); t = rnd(ids)
save('metro', mix('dfe3e2', 'f1f3f2', t)*(.55+.45*m[..., None]), m*1.4, lerp(.8, .14, m), 3)
# --- bois / sols intérieurs
def planks(name, c1, c2, nx, ny, r0):
    ids, m = grid(nx, ny, .5, (.004, .025)); m = m if ny > 1 else m*0+1; off = rnd(ids); g1 = noise(.9, 6, ax=9, ay=1).T if 0 else noise(.9, 4, ax=12, ay=.8)
    gg = np.clip(g1*.75+.25*noise(.2, 40, ax=10, ay=1), 0, 1)
    rgb = mix(c1, c2, np.clip(gg*.75+off*.45-.1, 0, 1)); save(name, rgb*(.4+.6*m[..., None]), m+gg*.15, r0+.18*gg, 1.8)
planks('parquet', '6d4526', 'a9774a', 2, 14, .32); planks('wood', '5a3a22', '8a5f3a', 1, 1, .42); planks('wood_light', 'a98357', 'd2ae80', 1, 1, .45); planks('deck', '6b6056', '93877a', 1, 8, .75)
ids, m = grid(2, 2, 0, (.006, .006)); t = rnd(ids); v = noise(1.3, 2)
save('tile_floor', mix('b9b5ad', 'd3d0c9', v)*(.94+.1*t[..., None])*(.55+.45*m[..., None]), m, lerp(.85, .22, m)+.12*mid, 2)
save('vinyl', mix('c9c8c2', 'dcdbd6', noise(0, 50, 200))*(.96+.06*t[..., None])*(.8+.2*m[..., None])*(1-.08*stain[..., None]), m*.4, .30+.2*mid, 1)
ids, m = grid(2, 2, 0, (.012, .012)); pin = ss(.66, .74, noise(0, 70, 220))
save('ceiling', (col('e6e5e1')[None, None]*(.96+.05*fine[..., None]))*(.62+.38*m[..., None])*(1-.3*pin[..., None]), m*1.5-pin*.6, .95+0*m, 2)
w = np.indices((N, N)).sum(0); cp = noise(0, 120)
save('carpet', mix('3b4450', '59636f', cp)*(.85+.3*big[..., None]), cp, .97+0*cp, 3)
wv = (np.sin(np.mgrid[0:N, 0:N][0]*2*np.pi*64/N)*np.sin(np.mgrid[0:N, 0:N][1]*2*np.pi*64/N))*.5+.5
save('fabric', mix('b8b8b8', 'e2e2e2', wv*.6+cp*.4), wv, .95+0*wv, 2.5)
# --- métaux, écorce
br = noise(.1, 30, ax=.05, ay=3); save('metal', mix('a5a8ab', 'c0c3c6', br), br*.3, .30+.18*br+.12*big, .6)
rust = ss(.6, .78, noise(1.2, 3)); save('painted', mix('d8d8d8', 'f0f0f0', big)*(.985+.03*fine[..., None]), fine*.12, .40+.12*mid, .5)
y = np.mgrid[0:N, 0:N][0]/N; sh = np.abs(np.sin(y*np.pi*12)); save('shutter', mix('8f9294', 'b9bcbe', sh)*(.9+.2*big[..., None]), sh*3, .5+.15*mid, 3)
bk = noise(.7, 6, ax=2.5, ay=.5); save('bark', mix('3a2f27', '7d6c5c', bk), bk*2, .95+0*bk, 5)
# façade lointaine : fenêtres
def facade(name, wall, nx, ny, fw, fh):
    y, x = np.mgrid[0:N, 0:N]/N; ids = (np.floor(y*ny)*nx+np.floor(x*nx)).astype(int); fx, fy = (x*nx) % 1, (y*ny) % 1
    win = ((abs(fx-.5) < fw) & (abs(fy-.5) < fh)).astype(float); fr = ((abs(fx-.5) < fw+.03) & (abs(fy-.5) < fh+.03))-win
    t = rnd(ids); g = mix('1c2630', '55697a', np.clip(t*.7+(1-fy)*.35, 0, 1)); g = np.where((rnd(ids) > .72)[..., None] & (fy < .5+R.random()*.1)[..., None], col('b9b2a2')*.8, g)
    rgb = col(wall)*(.85+.3*mid[..., None])*(1-.15*stain[..., None]); rgb = lerp(rgb, col('3a3c3e'), fr[..., None]*.8); save(name, lerp(rgb, g, win[..., None]), 1-win*.8, lerp(.88, .10, win), 3)
facade('facade_a', 'a99f90', 6, 6, .28, .32); facade('facade_b', '6f7478', 8, 6, .46, .36); facade('facade_c', '86503c', 6, 6, .22, .3)
# --- décalcomanies RGBA
def decal(name, rgb, a, n=512): Image.fromarray((np.dstack([np.broadcast_to(rgb, a.shape+(3,)), np.clip(a, 0, 1)])*255).astype('uint8')).save(f'{OUT}/{name}.png')
n = 512; yy, xx = np.mgrid[0:n, 0:n]/n; rr = np.hypot(xx-.5, yy-.5)*2
decal('d_oil', col('0b0b0c'), ss(.45, .7, noise(1.4, 2, n=n)+.35*(1-rr))*(1-ss(.6, 1, rr))*.6)
im = Image.new('L', (n, n)); d = ImageDraw.Draw(im)
for s in range(5):
    x, yv, a = n/2, n/2, s*1.26+R.random()
    for k in range(60):
        a += R.normal(0, .35); x2, y2 = x+np.cos(a)*9, yv+np.sin(a)*9; d.line([x, yv, x2, y2], fill=230, width=max(1, 4-k//16)); x, yv = x2, y2
        if R.random() < .06: d.line([x, yv, x+R.normal(0, 40), yv+R.normal(0, 40)], fill=170, width=1)
decal('d_crack', col('101010'), np.asarray(im)/255*(1-ss(.8, 1, rr))*.85)
decal('d_grime', col('1d1a15'), np.clip(noise(.8, 3, ax=.6, ay=8, n=n)*1.6-.45, 0, 1)*(1-yy)**1.3*.75*ss(0, .1, xx)*ss(0, .1, 1-xx))
rr = np.hypot(xx-.5, yy-.5)*2; pat = ((np.sin(xx*70)*np.sin(yy*70)) > 0)*.10
Image.fromarray((np.dstack([(.17+pat+.08*noise(1, 4, n=n)-(abs(rr-.86) < .03)*.12)[..., None]*np.ones(3), (rr < .98).astype(float)])*255).astype('uint8')).save(f'{OUT}/d_manhole.png')
# marquage usé
wear = noise(.5, 8); save('paint_white', mix('9c9c98', 'e2e2dc', ss(.3, .5, wear)), g[..., 0]*.4 if g.ndim == 3 else g, .7+0*wear, 1.5)
# graffiti (motif original)
im = Image.new('RGBA', (1024, 512)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 250)
for o, c in ((22, (15, 15, 20, 255)), (12, (240, 240, 235, 255)), (0, (225, 60, 120, 255))): d.text((60, 90), 'NOVA', font=f, fill=c, stroke_width=o, stroke_fill=c)
for i in range(26): x = int(R.integers(80, 940)); d.line([x, 330, x, 330+int(R.integers(20, 150))], fill=(225, 60, 120, 220), width=5)
im = im.transform((1024, 512), Image.AFFINE, (1, .18, -60, .05, 1, -20), Image.BICUBIC); im.save(f'{OUT}/d_graffiti.png')
# --- atlas produits 8x8 (marques inventées)
names = 'MIRA,SOLÉA,KROK,BULO,TAVO,NEVA,ORZO,PIPA,LUMI,ZEST,RONDO,FRIZ,COCO+,VELA,DORI,MANGA,BRIO,TIKA,OLLA,PURA,SAVO,GUSTO,MOKA,NUBE,FIGO,YUMA,RAVI,TOKO,LIMA,BASIL,HOPI,CRUNA'.split(',')
A = Image.new('RGB', (2048, 2048)); d = ImageDraw.Draw(A); pal = ['c8322b', 'e2872a', 'edc53a', '3c8d4a', '2467a8', '6c3f94', 'e9e4d8', '232a33', 'd95a8a', '27a3a0', '8a5a34', 'f1f1ee']
for i in range(64):
    x, yv = (i % 8)*256, (i//8)*256; c1, c2 = R.choice(pal, 2, replace=False); h = lambda c: tuple(int(c[j:j+2], 16) for j in (0, 2, 4))
    d.rectangle([x, yv, x+255, yv+255], fill=h(c1)); k = i % 4
    if k == 0: d.ellipse([x+48, yv+100, x+208, yv+250], fill=h(c2))
    elif k == 1: d.rectangle([x, yv+120, x+255, yv+210], fill=h(c2))
    elif k == 2: d.polygon([(x, yv+255), (x+255, yv+110), (x+255, yv+255)], fill=h(c2))
    else:
        for q in range(5): d.rectangle([x+q*52, yv+130, x+q*52+26, yv+255], fill=h(c2))
    d.rounded_rectangle([x+14, yv+28, x+241, yv+96], 16, fill=(250, 250, 246)); nm = names[i % 32]; ff = ImageFont.truetype(FONT, 48 if len(nm) < 6 else 40)
    d.text((x+128, yv+62), nm, font=ff, fill=h(c1) if c1 not in ('e9e4d8', 'f1f1ee', 'edc53a') else (30, 30, 30), anchor='mm')
A.save(f'{OUT}/products.jpg', quality=88)
# --- atlas affiches / écrans 4x2
A = Image.new('RGB', (2048, 1024), (235, 233, 226)); d = ImageDraw.Draw(A); F = lambda s: ImageFont.truetype(FONT, s)
def cell(i): return (i % 4)*512, (i//4)*512
x, yv = cell(0); d.rectangle([x, yv, x+511, yv+511], fill=(20, 32, 52))
for q in range(9): d.rectangle([x+30, yv+70+q*44, x+90+int(R.integers(120, 380)), yv+90+q*44], fill=(90, 150, 210) if q % 3 else (230, 180, 70))
d.text((x+30, yv+20), 'REGISTRE CENTRAL', font=F(32), fill=(240, 240, 240))
x, yv = cell(1); d.rectangle([x, yv, x+511, yv+511], fill=(226, 222, 208))
for q in range(16): c = [(180, 205, 160), (205, 200, 190), (170, 195, 215)][q % 3]; d.rectangle([x+(q % 4)*128+7, yv+(q//4)*128+7, x+(q % 4)*128+120, yv+(q//4)*128+120], fill=c)
for q in range(6): px, py = R.integers(40, 470, 2); d.ellipse([x+px-9, yv+py-9, x+px+9, yv+py+9], fill=(200, 40, 40))
x, yv = cell(2); d.rectangle([x, yv, x+511, yv+511], fill=(24, 60, 120)); d.text((x+256, yv+110), 'AVIS', font=F(90), fill='white', anchor='mm'); d.text((x+256, yv+230), 'VOUS AVEZ VU', font=F(44), fill='white', anchor='mm'); d.text((x+256, yv+290), 'QUELQUE CHOSE ?', font=F(44), fill='white', anchor='mm'); d.text((x+256, yv+420), 'PARLEZ-EN', font=F(60), fill=(250, 200, 60), anchor='mm')
x, yv = cell(3)
A.paste(Image.fromarray((np.clip(mix('20405a', 'd98f55', ss(.2, .8, noise(1.8, n=512)*.6+yy*.5)), 0, 1)*255).astype('uint8')), (x, yv))
x, yv = cell(4); d.rectangle([x, yv, x+511, yv+511], fill=(237, 229, 212)); d.ellipse([x+130, yv+90, x+390, yv+350], fill=(204, 92, 58)); d.rectangle([x+70, yv+300, x+300, yv+440], fill=(40, 70, 82)); d.ellipse([x+280, yv+300, x+440, yv+460], fill=(222, 176, 84))
x, yv = cell(5); d.rectangle([x, yv, x+511, yv+511], fill=(214, 40, 44)); d.text((x+256, yv+150), 'PROMO', font=F(110), fill=(255, 235, 60), anchor='mm'); d.text((x+256, yv+320), '-30%', font=F(170), fill='white', anchor='mm')
x, yv = cell(6); d.rectangle([x, yv, x+511, yv+511], fill=(16, 18, 24)); d.text((x+256, yv+200), 'NUIT', font=F(150), fill=(240, 90, 150), anchor='mm'); d.text((x+256, yv+340), 'LIVE 22H', font=F(70), fill=(120, 220, 230), anchor='mm')
x, yv = cell(7); d.rectangle([x, yv, x+511, yv+511], fill=(250, 250, 248)); [d.line([x+50, yv+60+q*32, x+460-(q*37 % 120), yv+60+q*32], fill=(120, 120, 125), width=6) for q in range(13)]
A.save(f'{OUT}/posters.jpg', quality=88)
print('ok', len(os.listdir(OUT)))
