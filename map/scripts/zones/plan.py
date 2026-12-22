"""Plan général : relief, côte, routes. Coordonnées en mètres, x est, y nord, z haut."""
import numpy as np, math
def bruit(x, y, f, s=0):
    x, y = np.asarray(x, float)*f+s*17.3, np.asarray(y, float)*f+s*9.1; i, j = np.floor(x), np.floor(y); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v); h = lambda a, b: np.modf(np.abs(np.sin(a*127.1+b*311.7)*43758.5453))[0]; return (h(i, j)*(1-u)+h(i+1, j)*u)*(1-v)+(h(i, j+1)*(1-u)+h(i+1, j+1)*u)*v
def fbm(x, y, f, n=5, s=0): return sum(bruit(x, y, f*2**k, s+k)*.5**(k+1) for k in range(n))
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
LAC = (-190, 500, 95, 62)
def h0(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = y-430-60*fbm(x, y, .004, 3, 3)+30+ .00012*(x-100)**2*0; m_ = ss(0, 330, d); r = 1-np.abs(2*fbm(x, y, .0042, 5, 1)-1); z = m_*(70+165*r*r)+ss(-40, 80, d)*6*fbm(x, y, .02, 3)
    lx, ly, ra, rb = LAC; q = np.sqrt(((x-lx)/ra)**2+((y-ly)/rb)**2)+.16*(fbm(x, y, .02, 3, 8)-.5); z = z*ss(1.05, 2.0, q); z = np.where(q < 1.12, np.minimum(z, .6), z)-5*ss(1.02, .55, q)
    co = -575+16*np.sin(x/95)+9*np.sin(x/37); port = (x > 225) & (x < 575); t = np.where(port, np.where(y < -606, -14, 0), 0); pl = np.where(port, 0, -1.9*ss(-487, co, y)*(y < -487)-13*ss(co+4, co-130, y)); z = z+pl+t; z = z-16*ss(-960, -1060, x)-16*ss(1120, 1200, x); return z
# type : (demi-chaussée, trottoir, matière)
TYPES = dict(avenue=(7., 3.6, 'asphalt'), rue=(5.5, 3.2, 'asphalt'), boulevard=(10., 4.5, 'asphalt'), residentiel=(4., 2.0, 'asphalt'), montagne=(4., 0, 'asphalt'), pavee=(4.5, 2.6, 'pave'), chemin=(1.8, 0, 'terre'), acces=(5., 2.0, 'asphalt'))
ROUTES = {
 'avenue_ouest': ('avenue', [(-82, 0), (-490, 0)]), 'avenue_est': ('avenue', [(82, 0), (560, 0)]), 'rue_nord': ('rue', [(0, 67), (0, 345)]), 'rue_sud': ('rue', [(0, -67), (0, -480)]),
 'boulevard_mer': ('boulevard', [(-490, -468), (0, -468), (560, -468)]), 'ceinture_ouest': ('rue', [(-480, 300), (-480, 0), (-480, -468)]), 'ceinture_est': ('rue', [(480, 345), (480, 0), (480, -468)]),
 'rue_des_erables': ('residentiel', [(0, 220), (480, 220)]), 'rue_du_belvedere': ('residentiel', [(110, 220), (110, 330), (440, 330), (440, 220)]),
 'rue_des_briques': ('pavee', [(-480, 200), (-200, 200), (-200, 0)]), 'quai_rouille': ('pavee', [(240, 0), (240, -220), (480, -220)]),
 'route_montagne': ('montagne', [(0, 345), (-20, 380), (-70, 405), (-140, 415), (-235, 418), (-310, 455), (-330, 520), (-290, 580), (-200, 610), (-110, 640), (-70, 700), (-120, 760), (-60, 800), (40, 790), (110, 740), (180, 690), (270, 650), (350, 600), (400, 520), (440, 430), (480, 345)]),
 'chemin_lac': ('chemin', [(-140, 415), (-120, 432), (-85, 455), (-70, 500), (-85, 545), (-130, 572), (-200, 580)]), 'acces_circuit': ('acces', [(-480, 180), (-560, 180)]), 'acces_stade': ('acces', [(0, -250), (-52, -250)]), 'acces_aeroport': ('acces', [(560, 0), (600, 0), (600, 95), (600, -95)]), 'acces_port': ('acces', [(400, -468), (400, -530)]), 'acces_centre': ('acces', [(-380, 0), (-380, -52)]),
 'rue_finance': ('rue', [(245, 0), (245, 220)]), 'rue_lumieres': ('rue', [(0, 115), (480, 115)]), 'rue_cathedrale': ('pavee', [(0, 250), (-200, 250), (-200, 200)]), 'rue_usines': ('acces', [(-480, -330), (-275, -330)]),
 'rue_gare': ('rue', [(0, -246), (240, -246), (240, -220)]), 'acces_prison': ('acces', [(480, -340), (452, -340)]), 'chemin_ferme': ('chemin', [(-480, 290), (-380, 302), (-260, 300), (-200, 250)])}
def lisse(P, pas=4.):
    """polyligne -> points réguliers, virages arrondis"""
    P = [np.array(p, float) for p in P]; Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); co = u@v/lu/lv; r = min(lu, lv)*.45 if co > -.98 else 0; r = min(r, 9 if abs(co) < .05 else 60)
        if r < .5: Q.append(b); continue
        Q += [(1-t)**2*(b+u/lu*r)+2*t*(1-t)*b+t*t*(b+v/lv*r) for t in np.linspace(0, 1, 9)]
    Q.append(P[-1]); Q = np.array(Q); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(1, int(round(d[-1]/pas))); s = np.linspace(0, d[-1], n+1); return np.stack([np.interp(s, d, Q[:, 0]), np.interp(s, d, Q[:, 1])], 1)
AXES = {k: lisse(p) for k, (t, p) in ROUTES.items()}; ALT = {}
for k, A in AXES.items():
    if ROUTES[k][0] in ('montagne', 'chemin'):
        z = np.maximum(h0(A[:, 0], A[:, 1]), .0); n = 30 if ROUTES[k][0] == 'montagne' else 5; p = np.pad(z, n, mode='edge'); w = np.hanning(2*n+1); z = np.convolve(p, w/w.sum(), 'valid'); s = np.arange(len(z)); z = z*ss(0, 14, s)*(ss(len(z)-1, len(z)-15, s) if ROUTES[k][0] == 'montagne' else 1); z = np.maximum(z, .02)
        if ROUTES[k][0] == 'chemin': z = np.minimum(z, 2.2)
    else: z = np.zeros(len(A))
    ALT[k] = z
def dist(k, x, y):
    """distance à l'axe et altitude de la route au plus près"""
    A, z = AXES[k], ALT[k]; x, y = np.asarray(x, float).ravel(), np.asarray(y, float).ravel(); a, b = A[:-1], A[1:]; best = np.full(len(x), 1e9); h = np.zeros(len(x))
    for i in range(len(a)):
        v = b[i]-a[i]; t = np.clip(((x-a[i][0])*v[0]+(y-a[i][1])*v[1])/(v@v), 0, 1); d = np.hypot(x-a[i][0]-t*v[0], y-a[i][1]-t*v[1]); q = d < best; best[q] = d[q]; h[q] = (z[i]+t*(z[i+1]-z[i]))[q]
    return best, h
def sol(x, y):
    """relief final, aplani sous les routes de montagne"""
    s = np.shape(x); x, y = np.asarray(x, float).ravel(), np.asarray(y, float).ravel(); z = h0(x, y)
    for k in ('route_montagne', 'chemin_lac'): w = TYPES[ROUTES[k][0]][0]; q = AXES[k]; bb = (x > q[:, 0].min()-60) & (x < q[:, 0].max()+60) & (y > q[:, 1].min()-60) & (y < q[:, 1].max()+60); d, h = dist(k, x[bb], y[bb]); t = ss(w+3, w+28, d); z[bb] = (h-.12)*(1-t)+z[bb]*t
    return z.reshape(s)
