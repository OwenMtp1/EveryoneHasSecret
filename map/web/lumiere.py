"""Volume de lumière de la ville, calculé par lancer de rayons sur les collisions brutes (/tmp/web/raw/*_col.glb) -> data/lumiere.bin + lumiere.json
canaux A : ciel visible vers +x, -x, +z, -z (repère three) ; B : ciel vers le haut, rebond du soleil, part d'intérieur, rebond du sol. python3 web/lumiere.py"""
import numpy as np, json, struct, glob, os, sys, time
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
H = os.path.dirname(os.path.abspath(__file__)); X0, X1, Y0, Y1, P = -486, 486, -470, 402, 2.; NZ = 8; ALT = lambda k: 1.5*2**(k*.75)-1
SOL = dict(el=50, az=203) # soleil de jour, repère Blender (degrés)
def tris(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[28+n:]; out = []
    def acc(i, dt, k): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(B, dt, a['count']*k, v.get('byteOffset', 0)+a.get('byteOffset', 0))
    for nn in j['nodes']:
        if 'mesh' not in nn: continue
        for p in j['meshes'][nn['mesh']]['primitives']: q = acc(p['attributes']['POSITION'], np.float32, 3).reshape(-1, 3)+np.array(nn.get('translation', [0, 0, 0]), np.float32); i = acc(p['indices'], {5125: np.uint32, 5123: np.uint16}[j['accessors'][p['indices']]['componentType']], 1); out.append(q[i].reshape(-1, 3, 3))
    return np.concatenate(out)
T = [tris(f) for f in sorted(glob.glob('/tmp/web/raw/*_col.glb')) if 'deco' not in f]; T = np.concatenate(T).astype(np.float32); print(len(T), 'triangles', flush=True); S = rs.EmbreeScene(); TriangleMesh(S, T)
N_ = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); N_ /= np.linalg.norm(N_, axis=1)[:, None]+1e-9
xs = np.arange(X0+P/2, X1, P); zs = np.arange(-Y1+P/2, -Y0, P); ys = np.array([ALT(k) for k in range(NZ)]); nx, nz = len(xs), len(zs); print(nx, nz, NZ, ys.round(1))
M = 72; g = (1+5**.5)/2; i = np.arange(M)+.5; ph = 2*np.pi*i/g; ct = 1-2*i/M; D = np.stack([np.sqrt(1-ct**2)*np.cos(ph), ct, np.sqrt(1-ct**2)*np.sin(ph)], 1).astype(np.float32) # sphère entière
e, a = np.radians(SOL['el']), np.radians(SOL['az']); L = np.array([np.cos(a)*np.cos(e), np.sin(e), -np.sin(a)*np.cos(e)], np.float32); W = dict(xp=[1, 0, 0], xm=[-1, 0, 0], zp=[0, 0, 1], zm=[0, 0, -1], up=[0, 1, 0]); w = {k: np.maximum(D@np.array(v), 0) for k, v in W.items()}
A = np.zeros((NZ, nz, nx, 4), np.float32); B = np.zeros_like(A); t0 = time.time(); ciel = np.where(D[:, 1] > .02, .75+.5*D[:, 1], 0)
for k in range(NZ):
    for j0 in range(0, nz, 24):
        zz = zs[j0:j0+24]; O = np.stack(list(np.meshgrid(zz, xs, indexing='ij')[::-1])+[np.full((len(zz), nx), ys[k])], -1).astype(np.float32)[..., [0, 2, 1]].reshape(-1, 3); n = len(O); o = np.repeat(O, M, 0); d = np.tile(D, (n, 1)); r = S.run(o, d, query='INTERSECT', output=1); id_, tf = r['primID'], r['tfar']; hit = id_ >= 0; V = np.where(~hit, np.tile(ciel, n), 0).reshape(n, M)
        # rebond : le point touché voit-il le soleil ?
        R = np.zeros(n*M, np.float32); h = np.where(hit & (tf < 90))[0]; q = o[h]+d[h]*(tf[h, None]-.03); nn = N_[id_[h]]; nn = np.where((nn*d[h]).sum(1)[:, None] > 0, -nn, nn); c = nn@L; s = c > .02; h2 = h[s]; oc = S.run((q[s]+nn[s]*.03).astype(np.float32), np.tile(L, (s.sum(), 1)), query='OCCLUDED') if s.any() else np.zeros(0); R[h2] = np.where(oc < 0, c[s], 0) if s.any() else 0; R = R.reshape(n, M)
        up = (hit.reshape(n, M) & (D[:, 1] > .8)); TF = tf.reshape(n, M); toit = (up & (TF < 7)).sum(1)/(D[:, 1] > .8).sum(); sh = (n//nx, nx)
        for ci, kk in enumerate(('xp', 'xm', 'zp', 'zm')): A[k, j0:j0+24, :, ci] = (V@w[kk]/w[kk].sum()*1.6).reshape(sh)
        B[k, j0:j0+24, :, 0] = (V@w['up']/(w['up'].sum()*1.05)).reshape(sh); B[k, j0:j0+24, :, 1] = R.mean(1).reshape(sh)*2.2; B[k, j0:j0+24, :, 2] = toit.reshape(sh); lo = D[:, 1] < -.2; B[k, j0:j0+24, :, 3] = R[:, lo].mean(1).reshape(sh)*1.4
    print(k, round(ys[k], 1), 'ciel', round(float(B[k, ..., 0].mean()), 2), 'rebond', round(float(B[k, ..., 1].mean()), 2), round(time.time()-t0), 's', flush=True)
# dehors, près des façades : les points tombés dans un bâtiment ne doivent pas assombrir le mur extérieur
from scipy import ndimage as nd
q = lambda x: (np.clip(x, 0, 1)*255+.5).astype(np.uint8); Z = np.concatenate([q(A), q(B)]).tobytes(); open(H+'/data/lumiere.bin', 'wb').write(Z); json.dump(dict(x=X0, z=-Y1, p=P, nx=nx, nz=nz, ny=NZ, el=SOL['el'], az=SOL['az']), open(H+'/data/lumiere.json', 'w')); import gzip; print(len(Z)//1000, 'ko', len(gzip.compress(Z, 6))//1000, 'ko compressé')
for k in (1, 3): 
    from PIL import Image; Image.fromarray(np.dstack([q(B[k, ..., 0]), q(B[k, ..., 1]), q(B[k, ..., 2])])).save('/tmp/web/lum%d.png' % k)
