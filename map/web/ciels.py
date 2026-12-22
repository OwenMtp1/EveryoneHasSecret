"""Ciels photo (Poly Haven, CC0) : HDR 4k -> data/ciel_<heure>.webp, moitié haute seulement, valeur = (pixel/255)^3 * 12. Le soleil est ramené à l'azimut 0."""
import numpy as np, cv2, os, json
D = os.path.dirname(os.path.abspath(__file__))+'/data'; J = {}
for n, k, ex, fn in (('jour', 'kloofendal_48d_partly_cloudy_puresky', .62, None), ('soir', 'belfast_sunset_puresky', .30, None), ('nuit', 'qwantani_night_puresky', .05, 'nuit')):
    h = cv2.imread(f'/tmp/ph/hdr/{k}.hdr', cv2.IMREAD_UNCHANGED)[..., ::-1].astype('f4'); h = cv2.resize(h, (4096, 2048)) if h.shape[1] != 4096 else h; H, W = h.shape[:2]; l = h@np.array([.2126, .7152, .0722], 'f4'); s = cv2.GaussianBlur(l, (0, 0), 6)[:H//2]; y, x = np.unravel_index(s.argmax(), s.shape); el = 90-180*y/H; h = np.roll(h, W//2-x, 1); m = np.median(l[:H//2]); h = h/m*ex
    if fn:
        L = h@np.array([.2126, .7152, .0722], 'f4'); bl = cv2.GaussianBlur(L, (0, 0), 30); et = np.clip(L-bl*1.25, 0, 9); g = np.linspace(0, 1, H//2)[:, None]; g = np.concatenate([g, np.ones((H//2, 1))]); f = .010+.030*g**3; h = f[..., None]*np.array([.42, .60, 1.])+(et*3.2)[..., None]*np.array([.9, .95, 1.])*np.clip(1.25-g, 0, 1)[..., None]; el = 38.
    h = h[:H//2+8]; h[:] = np.minimum(h, 12); J[n] = dict(elev=round(float(el), 1), horizon=[round(float(v), 3) for v in h[int(H*.47):int(H*.495)].mean((0, 1))], zenith=[round(float(v), 3) for v in h[:200].mean((0, 1))]); q = (h/12)**(1/3)*255+np.random.default_rng(1).uniform(0, 1, h.shape); cv2.imwrite(f'{D}/ciel_{n}.webp', np.clip(q, 0, 255).astype('u1')[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 95]); print(n, J[n], os.path.getsize(f'{D}/ciel_{n}.webp')//1024, 'Ko')
json.dump(J, open(D+'/ciels.json', 'w'))
