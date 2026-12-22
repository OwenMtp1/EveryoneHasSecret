"""Matières d'intérieur. Les murs w_* couvrent 4,2 m de haut : soubassement, usure et crasse sont peints dedans. Original, CC0."""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures.py')).read().split('# --- sols')[0].replace('N = 1024', 'N = 2048').replace('default_rng(7)', 'default_rng(21)')
exec(src)
M = 4.2; Y, X = np.mgrid[0:N, 0:N]/N*M; Zh = M-Y  # Zh = hauteur en m depuis z=0 monde ; sol à .15
Zf = Zh-.15; H = col; e = lambda a: a[..., None]
blot = ss(.5, .85, noise(1.7, 2)); drip = np.clip(noise(.9, 5, ax=.5, ay=9)*1.7-.55, 0, 1); scr = ss(.72, .8, noise(.35, 20, ax=.25, ay=2)); chip = ss(.775, .81, noise(1.1, 8))
def wear(rgb, amt=1., base='2a241c'):
    """crasse au pied du mur, coulures en haut, taches, griffures à hauteur de main"""
    foot = np.exp(-np.clip(Zf, 0, 9)*3.2)*(.55+.9*mid); top = np.exp(-np.clip(3.45-Zf, 0, 9)*1.6)*drip
    a = np.clip((foot*.75+top*.5+blot*.16)*amt, 0, .85); rgb = lerp(rgb, H(base)[None, None], e(a)); return rgb*(1-e(scr*np.exp(-((Zf-.75)/.4)**2)*.28*amt))
def solid(h): return np.ones((N, N, 3))*H(h)
def band(rgb, h, a, b, r=None, rough=None, k=.4): w = ((Zf >= a) & (Zf < b)).astype(float); return lerp(rgb, np.ones(3)*H(h), e(w))
def two(name, low, high, h=1.2, stripe='1c1f22', amt=1., rl=.32, tilew=0, chips=None):
    lo = Zf < h; rgb = np.where(e(lo), solid(low), solid(high))*(.94+.12*e(big))*(.98+.04*e(fine)); hgt = noise(.6, 30)*.25+fine*.1; ro = np.where(lo, rl+.15*mid, .85)
    if tilew:
        fx, fz = (X/tilew+.5*(np.floor(Zf/(tilew/2)) % 2)) % 1, (Zf/(tilew/2)) % 1; j = ((np.minimum(fx, 1-fx)*tilew < .003) | (np.minimum(fz, 1-fz)*tilew/2 < .003)) & lo; tid = (np.floor(X/tilew+.5*(np.floor(Zf/(tilew/2)) % 2))*131+np.floor(Zf/(tilew/2))*17).astype(int) % 997
        rgb = rgb*np.where(e(lo), .9+.2*e(R.random(997)[tid]), 1); rgb = np.where(e(j), H('6d675c'), rgb); hgt = np.where(lo, np.where(j, 0, 1.), hgt); ro = np.where(j, .9, np.where(lo, .13+.1*mid, ro))
    if chips: c = chip*(~j if tilew else 1)*(1 if not tilew else ~lo); rgb = lerp(rgb, H(chips)[None, None], e(c)); hgt = hgt-c*.8; ro = np.where(c > .5, .95, ro)
    if stripe: s = (Zf > h) & (Zf < h+.055); rgb = np.where(e(s), H(stripe), rgb); hgt = np.where(s, 1.4, hgt)
    b = Zf < .11; rgb = np.where(e(b), H('231f1b'), rgb); hgt = np.where(b, 1.5, hgt); save(name, wear(rgb, amt), hgt, ro, 2.2)
def vboards(h, c1, c2, w, xo=0):
    i = np.floor(X/w).astype(int); f = (X/w) % 1; j = np.minimum(f, 1-f)*w < .004; g = np.clip(noise(.9, 5, ax=.8, ay=12)*.7+R.random(999)[i]*.35, 0, 1); return mix(c1, c2, g)*np.where(e(j), .25, 1), np.where(j, 0, 1.)+g*.2
def wood_wall(name, c1, c2, high, h=1.25, paper=None, amt=1.):
    wd, hw = vboards(h, c1, c2, .14); up = solid(high)*(.9+.2*e(big))*(.97+.06*e(fine)); hu = noise(.6, 30)*.25
    if paper: # motif végétal répété
        px, pz = (X/.35) % 1-.5, (Zh/.35+.5*(np.floor(X/.35) % 2)) % 1-.5; p = (np.abs(np.hypot(px*1.6, pz)-.30) < .035) | (np.hypot(px, pz*.7) < .10) | (np.abs(np.abs(px)-.22-.12*np.cos(pz*9)) < .02); up = np.where(e(p), H(paper), up); hu = hu+p*.3
    lo = Zf < h; rgb = np.where(e(lo), wd, up); hg = np.where(lo, hw, hu); ro = np.where(lo, .34+.2*mid, .82)
    for a, b_ in ((h, h+.09), (0, .16)): s = (Zf > a) & (Zf < b_); rgb = np.where(e(s), H(c1)*.75, rgb); hg = np.where(s, 1.6, hg)
    save(name, wear(rgb, amt), hg, ro, 2.2)
def bricks(name, c1, c2, mortar, paint=None, cover=.5, amt=1., bw=.25, bh=.0833, stripe=None):
    r = np.floor(Zh/bh).astype(int); xs = X/bw+.5*(r % 2); fx, fz = xs % 1, (Zh/bh) % 1; m_ = ss(.004, .012, np.minimum(fx, 1-fx)*bw)*ss(.004, .012, np.minimum(fz, 1-fz)*bh); tid = (np.floor(xs).astype(int)*53+r*97) % 991; t = R.random(991)[tid]
    rgb = mix(c1, c2, t)*(.75+.5*e(fine))*(.88+.24*e(big)); rgb = lerp(H(mortar)*(.8+.4*e(mid)), rgb, e(m_)); hg = m_*1.1+fine*.25; ro = .92-.05*m_
    if paint: p = ss(cover-.02, cover+.02, noise(1.35, 3)*.8+fine*.2); rgb = lerp(rgb, H(paint)[None, None]*(.92+.1*e(mid))*(.82+.18*e(m_)), e(p)); ro = lerp(ro, .55, p)
    if stripe: s = (Zf > 1.35) & (Zf < 1.6) & (chip < .5); rgb = np.where(e(s), H(stripe)*(.8+.2*e(m_)), rgb)
    save(name, wear(rgb, amt), hg, ro, 3)
two('w_police', '44606a', 'c9c3ae', 1.25, '1d2a30', 1.0, .3, chips='8f8a7c'); two('w_diner', '2f8f8c', 'e6d9bd', 1.2, 'd8d8d6', .8, tilew=.15); two('w_barber', 'e4e2da', '1f3b35', 1.5, '141414', .7, tilew=.15); two('w_laundry', 'd9b24a', 'd6cfbd', 1.35, '2f5f8a', 1.1, tilew=.15, chips='9d978a')
two('w_tattoo', '17171a', '5a2424', 1.1, 'b08b3e', 1., .4, chips='2c1414'); two('w_shop', '4f6b52', 'd3cab0', 1.1, 'a8322a', 1.2, .4, chips='97917f'); two('w_apart', 'b9a283', 'b9a283', 0, None, .9); two('w_apart2', '4a5a66', '4a5a66', 0, None, .8); two('w_disc', '2b2440', '3a3157', 0, None, .8)
two('w_bain', '8fb0ab', 'ddd8c8', 1.6, '2a3b3c', 1., tilew=.15)
wood_wall('w_hotel', '3b2115', '6a3f26', '24423a', 1.25, 'a98d4e', .5); wood_wall('w_bar', '26160f', '4b2c1b', '5b2620', 1.3, None, 1.1)
bricks('w_brick', '6f3324', '935240', '8f877b', None, amt=.9); bricks('w_brick_blanc', '6f3324', '935240', '8f877b', 'd8d2c3', .47, 1.1); bricks('w_garage', '87857e', 'a09e96', '6b6963', 'b9b8ae', .45, 1.7, .4, .2, 'c79a26'); bricks('w_boxe', '5c2c21', '7f4535', '7d766b', '2b2b2d', .55, 1.2, stripe='a8322a')
# marbre, banque
v = np.abs(noise(1.25, 2)-.5)*2; vein = np.exp(-(v/.035)**2)*ss(.4, .6, noise(1.4, 2)); fx, fz = (X/1.05) % 1, (Zf/1.05) % 1; j = (np.minimum(fx, 1-fx)*1.05 < .004) | (np.minimum(fz, 1-fz)*1.05 < .004); mar = mix('cfc6b4', 'e9e3d6', big)*(1-.45*e(vein)); rgb = np.where(e(j), H('6a6152'), mar)
br = (Zf > 1.05) & (Zf < 1.13) | (Zf < .14); rgb = np.where(e(br), H('8a6a34')*(.85+.3*e(mid)), rgb); save('w_banque', wear(rgb, .25), np.where(j, 0, 1.)+br*.6, np.where(br, .3, .12+.08*mid), 2); save('marbre_n', mix('17181a', '2b2d30', big)+.45*e(vein), 1-j*1., .07+.1*mid, 1.5)
# --- sols et plafonds
def tilefloor(name, c1, c2, n, gap=.004, dirt=.5, r0=.22, chk=True):
    ids, m = grid(n, n, 0, (gap, gap)); yy, xx = np.mgrid[0:N, 0:N]*n//N; t = ((xx+yy) % 2) if chk else R.random((n, n))[yy, xx]; rgb = mix(c1, c2, t*1.)*(.88+.2*e(R.random(n*n)[ids]))*(.93+.14*e(fine)); g = np.clip(blot*.6+(1-m)*.7+scr*.25, 0, 1)*dirt
    save(name, lerp(rgb, H('2a241d')[None, None], e(g)), m-chip*.25, np.clip(r0+.45*g+.15*mid, 0, 1), 1.6)
tilefloor('damier', '1b1b1c', 'd9d3c4', 8, dirt=.5); tilefloor('damier_rouge', '7c1f1c', 'd9d0ba', 8, dirt=.45); tilefloor('lino_old', '7f8c80', 'b3b29d', 8, .002, .55, .3); tilefloor('mosaique', 'c9c3b2', 'e4dfd0', 40, .06, .5, .3, False)
ter = solid('b8b0a0')
for c_, lo, hi, s0 in (('4e4a45', .70, .74, 1), ('8a4b38', .73, .77, 2), ('e9e4d8', .69, .73, 3), ('6d7f74', .75, .79, 4)): ter = lerp(ter, H(c_)[None, None], e(ss(lo, hi, noise(.45, 25, 130))))
save('terrazzo', lerp(ter, H('2a241d')[None, None], e(blot*.22+scr*.1)), fine*.05, .16+.25*blot+.1*mid, .6)
save('beton_huile', mix('5d5a55', '85817a', mid)*(.85+.3*e(fine))*(1-.5*e(ss(.55, .85, noise(1.5, 2))))*(1-.5*e(ss(.985, .995, 1-np.abs(noise(1.3, 2)-.5)*2))), fine*.4+mid*.4, .55-.35*ss(.52, .8, noise(1.5, 2))+.2*mid, 1.6)
i = np.floor(X/.21).astype(int); jj = np.floor((Y+R.random(99)[i]*M)/2.1).astype(int); f = (X/.21) % 1; fy = ((Y+R.random(99)[i]*M)/2.1) % 1; j = (np.minimum(f, 1-f)*.21 < .003) | (np.minimum(fy, 1-fy)*2.1 < .004); g = np.clip(noise(.9, 5, ax=.8, ay=12)*.7+R.random(997)[(i*31+jj*7) % 997]*.4, 0, 1)
pl = mix('2c1a10', '6b4428', g)*np.where(e(j), .2, 1); wr = np.clip(blot*.7+scr*.6, 0, 1); save('plancher_use', lerp(pl, H('80664a')[None, None], e(wr*.35)), np.where(j, 0, 1.)+g*.2, .32+.4*wr, 2)
ids, m = grid(7, 7, 0, (.012, .012)); pin = ss(.66, .74, noise(0, 140, 440)); st2 = ss(.71, .80, noise(1.6, 2)); ring = np.exp(-((st2-.5)/.25)**2)*(st2 > .02); save('plafond_use', H('cfcabb')*(.94+.08*e(fine))*(.45+.55*e(m))*(1-.35*e(pin))*(1-e(ring*.35+st2*.12)*np.array([.4, .7, 1.1])), m*1.5-pin*.5, .95+0*m, 2)
save('platre_vieux', mix('b9b2a2', 'd8d2c2', big)*(1-.28*e(blot))*(1-.5*e(ss(.988, .996, 1-np.abs(noise(1.3, 2)-.5)*2))), noise(.6, 30)*.4, .9+0*mid, 1.2)
save('tole', mix('4a4d50', '6a6e71', mid)*(1-.3*e(blot)), (np.abs(np.sin(X*np.pi/M*60))*np.abs(np.sin(Y*np.pi/M*60)) > .72)*1., .35+.3*mid, 2)
lg = noise(.15, 60, 400); save('cuir', solid('d6d6d6')*(.72+.45*e(lg))*(1-.35*e(ss(.6, .8, noise(1.2, 4)))), lg, .30+.25*mid, 2.2)
rs = ss(.42, .62, noise(1.2, 3)); save('rouille', lerp(mix('5a5d5f', '7a7d7f', mid), mix('4d2413', '9a5426', fine), e(rs)), rs*.5+fine*.4, .4+.5*rs, 2)
px, py = (X/.7) % 1-.5, (Y/.7) % 1-.5; k = (np.abs(np.abs(px)+np.abs(py)-.34) < .05) | (np.hypot(px, py) < .10) | (np.minimum(np.abs(px), np.abs(py)) < .012); save('moquette_hotel', np.where(e(k), H('b2893f'), H('5c1a1e'))*(.75+.5*e(noise(0, 200)))*(1-.2*e(blot)), noise(0, 200), .97+0*X, 2.5)
rr = np.maximum(np.abs(X/M-.5), np.abs(Y/M-.5))*2; k = (np.abs(rr-.86) < .025) | (np.abs(rr-.74) < .012); z = ((np.abs((X/M*14) % 1-.5)+np.abs((Y/M*14) % 1-.5)) < .28) & (rr < .7); z2 = (np.abs(np.abs(X/M-.5)*1.4+np.abs(Y/M-.5)*2-.55) < .04) & (rr < .7); rug = solid('6e2320'); rug = np.where(e(z), H('1f3040'), rug); rug = np.where(e(z2 | k), H('cda868'), rug); rug = np.where(e(rr > .9), H('22262e'), rug); save('tapis', rug*(.75+.5*e(noise(0, 150)))*(1-.2*e(blot)), noise(0, 150), .97+0*X, 2.5)
# décalcomanies
n = 512; yy, xx = np.mgrid[0:n, 0:n]/n

def dec(name, rgb, a): Image.fromarray((np.dstack([np.broadcast_to(rgb, a.shape+(3,)), np.clip(a, 0, 1)])*255).astype('uint8')).save(f'{OUT}/{name}.png')
dec('d_edge', col('15110c'), (yy**2.4)*(.30+1.2*noise(1.1, 3, n=n))*.8)
rr = np.hypot(xx-.5, yy-.5)*2; dec('d_flaque', col('1a140d'), ss(.5, .62, noise(1.5, 2, n=n)+.3*(1-rr))*(1-ss(.7, 1, rr))*.28); dec('d_eraflure', col('100e0c'), ss(.66, .78, noise(.5, 6, ax=.2, ay=3, n=n))*(1-ss(.7, 1, rr))*.6)
dec('d_sang', col('4a0f0b'), (ss(.55, .6, noise(1.2, 3, n=n)+.4*(.6-rr)))*(1-ss(.8, 1, rr))*.75)
# ---------- affiches 4x4 (512) : créations originales
F = lambda s: ImageFont.truetype(FONT, s); A = Image.new('RGB', (2048, 2048)); d = ImageDraw.Draw(A); h3 = lambda c: tuple(int(c[j:j+2], 16) for j in (0, 2, 4))
def bg(i, c): x, y = (i % 4)*512, (i//4)*512; d.rectangle([x, y, x+511, y+511], fill=h3(c)); return x, y
def tx(x, y, s, size, c, a='mm'): d.text((x, y), s, font=F(size), fill=h3(c), anchor=a)
x, y = bg(0, 'd8b25a'); d.ellipse([x+130, y+60, x+390, y+320], fill=h3('a8322a')); [d.polygon([(x+256, y+190), (x+256+int(300*np.cos(t)), y+190+int(300*np.sin(t))), (x+256+int(300*np.cos(t+.1)), y+190+int(300*np.sin(t+.1)))], fill=h3('c99a3c')) for t in np.arange(0, 6.2, .4)]; d.ellipse([x+150, y+80, x+370, y+300], fill=h3('a8322a')); tx(x+256, y+190, 'KO', 130, 'f3ead2'); tx(x+256, y+375, 'GALA DE BOXE', 54, '1d1a17'); tx(x+256, y+440, 'ROCCO vs LE CORSE', 38, '7a1f1a')
x, y = bg(1, '1a1626'); [d.line([x, y+300+q*14, x+511, y+300+q*14+q*3], fill=h3('e0457e'), width=3) for q in range(15)]; d.ellipse([x+156, y+80, x+356, y+280], fill=h3('f5a43c')); tx(x+256, y+60, 'SOLEIL NOIR', 54, 'ffffff'); tx(x+256, y+470, 'EN CONCERT', 44, '4de0e0')
x, y = bg(2, 'efe6cf'); tx(x+256, y+50, 'CARTE', 60, '7a1f1a'); [(tx(x+40, y+110+q*42, s, 27, '2a2420', 'lm'), tx(x+470, y+110+q*42, p, 27, '7a1f1a', 'rm')) for q, (s, p) in enumerate((('Café noir', '2'), ('Milkshake', '6'), ('Oeufs bacon', '9'), ('Pancakes', '8'), ('Burger maison', '12'), ('Frites', '4'), ('Tarte cerise', '6'), ('Soda', '3'), ('Plat du jour', '11')))]
x, y = bg(3, 'e9dfc6')
for q in range(9): # flash tatouage
    cx, cy = x+90+(q % 3)*166, y+90+(q//3)*166; c = ['a8322a', '1f5a58', '26282c'][q % 3]
    if q % 4 == 0: d.polygon([(cx, cy+58), (cx-56, cy-10), (cx-30, cy-46), (cx, cy-20), (cx+30, cy-46), (cx+56, cy-10)], fill=h3('a8322a'), outline=(20, 20, 20)); d.rectangle([cx-62, cy-4, cx+62, cy+20], fill=h3('e6c878'), outline=(20, 20, 20)); tx(cx, cy+8, 'MAMAN', 22, '1d1a17')
    elif q % 4 == 1: [d.polygon([(cx, cy), (cx+int(62*np.cos(t)), cy+int(62*np.sin(t))), (cx+int(20*np.cos(t+.63)), cy+int(20*np.sin(t+.63)))], fill=h3(c)) for t in np.arange(0, 6.2, 1.2566)]
    elif q % 4 == 2: d.line([cx, cy-60, cx, cy+45], fill=h3('26282c'), width=12); d.arc([cx-50, cy-30, cx+50, cy+55], 0, 180, fill=h3('26282c'), width=12); d.ellipse([cx-16, cy-72, cx+16, cy-42], outline=h3('26282c'), width=8); d.line([cx-32, cy-28, cx+32, cy-28], fill=h3('26282c'), width=10)
    else: d.ellipse([cx-44, cy-56, cx+44, cy+30], fill=h3('f7f1de'), outline=(20, 20, 20), width=5); [d.ellipse([cx+s*20-13, cy-22, cx+s*20+13, cy+6], fill=(20, 20, 20)) for s in (-1, 1)]; d.rectangle([cx-24, cy+22, cx+24, cy+52], fill=h3('f7f1de'), outline=(20, 20, 20), width=4); [d.line([cx+o, cy+24, cx+o, cy+50], fill=(20, 20, 20), width=3) for o in (-10, 0, 10)]
x, y = bg(4, 'f1efe8'); tx(x+256, y+60, 'RECHERCHÉ', 66, '1d1a17'); d.rectangle([x+136, y+110, x+376, y+370], fill=h3('9b9890')); d.ellipse([x+206, y+140, x+306, y+260], fill=h3('4a4843')); d.pieslice([x+156, y+260, x+356, y+480], 180, 360, fill=h3('4a4843')); d.rectangle([x+130, y+371, x+390, y+490], fill=h3('f1efe8')); tx(x+256, y+405, '« LE FURET »', 40, 'a8322a'); tx(x+256, y+460, 'PRIME 5 000', 36, '1d1a17')
x, y = bg(5, '1f5a58'); [d.arc([x+256-q*30, y+300-q*30, x+256+q*30, y+300+q*30], 180, 360, fill=h3(['f0c95a', 'e07a3c', 'efe6cf'][q % 3]), width=18) for q in range(2, 9)]; tx(x+256, y+365, 'CÔTE DORÉE', 60, 'efe6cf'); tx(x+256, y+430, 'LA MER, LE SOLEIL, NOUS', 28, 'f0c95a')
x, y = bg(6, '7a1f1a'); d.ellipse([x+66, y+50, x+446, y+430], outline=h3('e6c878'), width=14); tx(x+256, y+190, 'BIÈRE', 90, 'f3ead2'); tx(x+256, y+280, 'DU PORT', 62, 'e6c878'); tx(x+256, y+470, 'BRASSÉE ICI DEPUIS 1931', 26, 'f3ead2')
x, y = bg(7, '22252b'); d.polygon([(x+60, y+330), (x+130, y+250), (x+200, y+190), (x+330, y+190), (x+410, y+255), (x+470, y+275), (x+470, y+340), (x+60, y+340)], fill=h3('d7622a')); [d.ellipse([x+q, y+295, x+q+80, y+375], fill=(12, 12, 12), outline=(200, 200, 200), width=8) for q in (105, 350)]; tx(x+256, y+90, 'NITRO', 110, 'f3ead2'); tx(x+256, y+440, 'PIÈCES & TUNING', 42, 'd7622a')
x, y = bg(8, '161c26'); [d.rectangle([x+30+q*57, y+470-int(v_*330), x+72+q*57, y+470], fill=h3('4bb38a' if v_ > .5 else 'd1594a')) for q, v_ in enumerate(R.random(8)*.8+.2)]; tx(x+256, y+60, 'BOURSE  +2,4%', 48, '9fe0c2')
x, y = bg(9, 'e8e2d2'); [d.line([x+20, y+q, x+490, y+q], fill=h3('8a8474'), width=2) for q in range(130, 500, 13)]; tx(x+256, y+60, 'LE QUOTIDIEN', 58, '1d1a17'); d.rectangle([x+20, y+130, x+250, y+300], fill=h3('77736a'))
x, y = bg(10, '0d3b2e'); tx(x+256, y+110, 'LOTO', 130, 'f0c95a'); [(d.ellipse([x+40+q*90, y+230, x+115+q*90, y+305], fill=h3(['c8322b', '2467a8', 'edc53a', 'e9e4d8', 'e2872a'][q])), tx(x+78+q*90, y+268, str(v_), 36, '1d1a17')) for q, v_ in enumerate((7, 12, 23, 31, 44))]; tx(x+256, y+410, 'CAGNOTTE 2 M', 58, 'ffffff')
x, y = bg(11, 'f0eee6'); [d.rounded_rectangle([x+20+q % 3*160, y+20+q//3*160, x+165+q % 3*160, y+165+q//3*160], 8, fill=h3(['b9d6e8', 'f2e3a0', 'f3c6b8', 'cfe3c0'][q % 4])) for q in range(9)]; [d.line([x+34+q % 3*160, y+50+q//3*160+w*24, x+145+q % 3*160-w*17, y+50+q//3*160+w*24], fill=(90, 90, 95), width=5) for q in range(9) for w in range(4)]
x, y = bg(12, '2a2d33'); tx(x+256, y+70, 'TARIFS', 70, 'f3ead2'); [(tx(x+40, y+160+q*62, s, 36, 'f3ead2', 'lm'), tx(x+470, y+160+q*62, p, 36, 'e6c878', 'rm')) for q, (s, p) in enumerate((('Coupe', '18'), ('Dégradé', '22'), ('Barbe', '14'), ('Rasage', '20'), ('La totale', '35')))]
x, y = bg(13, 'c9c1a9'); im = Image.fromarray((np.clip(mix('27414a', 'e2a265', ss(.25, .8, np.linspace(0, 1, 512)[:, None]*.7+noise(1.8)[:512, :512]*.45)), 0, 1)*255).astype('uint8')); A.paste(im, (x, y)); d.ellipse([x+300, y+230, x+380, y+310], fill=h3('f6dca0')); d.polygon([(x, y+400), (x+150, y+280), (x+260, y+380), (x+380, y+300), (x+511, y+420), (x+511, y+511), (x, y+511)], fill=h3('1a2a30'))
x, y = bg(14, '12110f'); [d.ellipse([x+256-q, y+230-q, x+256+q, y+230+q], outline=h3('3a3733'), width=2) for q in range(60, 210, 9)]; d.ellipse([x+196, y+170, x+316, y+290], fill=h3('d7a02a')); d.ellipse([x+248, y+222, x+264, y+238], fill=(12, 12, 12)); tx(x+256, y+470, 'VINYLES 33 / 45', 42, 'd7a02a')
x, y = bg(15, 'b7322a'); tx(x+256, y+160, 'NE LÂCHE', 78, 'f3ead2'); tx(x+256, y+255, 'RIEN', 130, 'f3ead2'); d.rectangle([x+60, y+340, x+450, y+352], fill=h3('f3ead2')); tx(x+256, y+410, 'BOXE CLUB 1974', 40, '1d1a17')
A.save(f'{OUT}/affiches.jpg', quality=88)
# ---------- pochettes 8x8
A = Image.new('RGB', (2048, 2048)); d = ImageDraw.Draw(A); pal = 'c8322b e2872a edc53a 2f7d5a 2467a8 6c3f94 e9e4d8 17191d d95a8a 27a3a0 7a4a2c'.split(); nm = 'LUNE,ORAGE,VELVET,KILO,SABLE,NORD,ÉCHO,MIRAGE,ZÉRO,FAUVE,ATLAS,BRUME,TEMPO,ROUGE,SEPT,IRIS'.split(',')
for i in range(64):
    x, y = (i % 8)*256, (i//8)*256; a, b, c = [h3(q) for q in R.choice(pal, 3, replace=False)]; d.rectangle([x, y, x+255, y+255], fill=a); k = i % 6
    if k == 0: [d.ellipse([x+128-r, y+140-r, x+128+r, y+140+r], fill=b if (r//22) % 2 else c) for r in range(110, 0, -22)]
    elif k == 1: [d.rectangle([x+q*32, y+90, x+q*32+16, y+255], fill=b if q % 2 else c) for q in range(8)]
    elif k == 2: d.polygon([(x+128, y+70), (x+235, y+240), (x+20, y+240)], fill=b); d.ellipse([x+95, y+130, x+160, y+195], fill=c)
    elif k == 3: [d.line([x, y+90+q*18, x+128, y+60+q*18+(q % 3)*12, x+255, y+90+q*18], fill=b if q % 2 else c, width=8) for q in range(9)]
    elif k == 4: d.pieslice([x+30, y+80, x+226, y+276], 180, 360, fill=b); d.rectangle([x, y+180, x+255, y+255], fill=c)
    else: [d.rectangle([x+int(q)*42+6, y+80+int(w)*42, x+int(q)*42+40, y+114+int(w)*42], fill=b if (q+w) % 2 else c) for q in range(6) for w in range(4)]
    d.text((x+14, y+12), nm[i % 16], font=F(42), fill=(245, 240, 225) if sum(a) < 420 else (20, 20, 22))
A.save(f'{OUT}/pochettes.jpg', quality=88); print('textures2 ok')
import glob
for p in glob.glob(f'{OUT}/*_[nr].jpg'):
    im = Image.open(p)
    if im.width > 1024: im.resize((1024, 1024), Image.LANCZOS).save(p, quality=80)
