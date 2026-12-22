import json,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor as T
R='/tmp/ph/'
def get(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return True
    os.makedirs(os.path.dirname(p),exist_ok=True)
    return subprocess.run(['curl','-sf','-m','120','--retry','3','-o',p,u]).returncode==0
def files(s):
    p=R+'meta/'+s+'.json'; get('https://api.polyhaven.com/files/'+s,p); return json.load(open(p))
def tex(s,res='1k',maps=('Diffuse',)):
    try:
        f=files(s)
        for m in maps:
            k=next(k for k in f if k.lower()==m.lower()); e=f[k].get(res) or f[k]['1k']; e=e.get('jpg') or e['png']; get(e['url'],f'{R}tex/{s}_{m}_{res}.jpg')
        return s,True
    except Exception as e: return s,repr(e)
def mod(s,res='1k'):
    try:
        f=files(s)['gltf'][res]['gltf']; d=f'{R}mod/{s}/'; ok=get(f['url'],d+s+'.gltf')
        for n,e in f['include'].items():
            assert '..' not in n and not n.startswith('/'); ok&=get(e['url'],d+n)
        return s,ok
    except Exception as e: return s,repr(e)
if __name__=='__main__':
    fn={'tex':tex,'mod':mod}[sys.argv[1]]
    with T(8) as p:
        for s,ok in p.map(fn,open(sys.argv[2]).read().split()):
            if ok is not True: print('ECHEC',s,ok)
