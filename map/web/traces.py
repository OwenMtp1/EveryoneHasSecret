"""Carte des traces de roulement de la ville (data/routes.webp) : R bandes polies par les pneus, G huile au milieu des voies, B teinte des reprises d'enrobé. python3 web/traces.py (après reseau.py)"""
import json, os, numpy as np, cv2, random, math
H = os.path.dirname(os.path.abspath(__file__)); X0, Y0, L, M, K = -490, -480, 980, 890, 3.0; W, HH = int(L*K), int(M*K); R = random.Random(4); d = json.load(open(H+'/data/reseau.json')); r, g = np.zeros((HH, W), np.uint8), np.zeros((HH, W), np.uint8); b = np.full((HH, W), 128, np.uint8)
px = lambda P: np.round(np.stack([(P[:, 0]-X0)*K, (-P[:, 1]+Y0+M)*K], 1)*16).astype(np.int32) # z three = -y ; origine z = -410
def dec(A, o): v = np.gradient(A, axis=0); v /= np.linalg.norm(v, axis=1)[:, None]+1e-9; return A+np.stack([-v[:, 1], v[:, 0]], 1)*o
for a in d['a']:
    A = np.array(a['p'])[:, :2]
    for s in (0, 1):
        for o in a['o'][s]:
            o = -o if s == 0 else o
            for q in (-.82, .82): cv2.polylines(r, [px(dec(A, o+q))], False, 215, max(1, round(.62*K)), cv2.LINE_AA, 4)
            t = np.zeros_like(g); cv2.polylines(t, [px(dec(A, o))], False, 170, max(1, round(.9*K)), cv2.LINE_AA, 4); g = np.maximum(g, t)
    # reprises d'enrobé le long de la rue
    for i in range(1, len(A)-1):
        if R.random() < .30: v = A[i+1]-A[i-1]; v = v/np.linalg.norm(v); n = np.array([-v[1], v[0]]); c = A[i]+n*R.uniform(-.8, .8)*a['w']; l, w = R.uniform(.8, 5), R.uniform(.5, 1.6); cv2.fillPoly(b, [px(np.array([c+v*l+n*w, c+v*l-n*w, c-v*l-n*w, c-v*l+n*w]))], R.choice((62, 78, 92, 100, 150, 165)), cv2.LINE_AA, 4)
        if R.random() < .5: v = A[i+1]-A[i-1]; v = v/np.linalg.norm(v); n = np.array([-v[1], v[0]]); c = A[i]+v*R.uniform(-2, 2); cv2.polylines(b, [px(np.array([c+n*u*a['w']+v*R.uniform(-.25, .25) for u in np.linspace(-1, 1, 9)]))], False, 35, 1, cv2.LINE_AA, 4) # joint de bitume
    e = dec(A, a['w']-.25); [cv2.polylines(g, [px(dec(A, s*(a['w']-.22)))], False, 120, max(1, round(.45*K)), cv2.LINE_AA, 4) for s in (1, -1)] # caniveaux
for n in d['n']: x, y = (n[0]-X0)*K, (-n[1]+Y0+M)*K; cv2.circle(g, (int(x), int(y)), int(4*K), 60, -1, cv2.LINE_AA) if g[min(HH-1, max(0, int(y))), min(W-1, max(0, int(x)))] < 60 else None
r = cv2.GaussianBlur(r, (0, 0), 1.0); g = cv2.GaussianBlur(g, (0, 0), 1.2); cv2.imwrite(H+'/data/routes.webp', np.dstack([b, g, r]), [cv2.IMWRITE_WEBP_QUALITY, 82]); print(W, HH, os.path.getsize(H+'/data/routes.webp')//1000, 'ko')
