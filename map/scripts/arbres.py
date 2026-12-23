import bpy,numpy as np,os,io
from PIL import Image
R='/home/claude/everyonehassecret/map'; T=R+'/textures'; A={}
SP=dict(hetre=('0983d8',10.5),erable=('b5e945',11.),platane=('736ac8',12.5),robinier=('b2379f',10.),palmier=('00f2b5',9.),dattier=('11acf7',8.5),cocotier=('26e787',11.))
for n,(f,H) in SP.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='glb/%s.glb'%f); V,F,U,M=[],[],[],[]; mats=[]; off=0
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        me=o.data; me.calc_loop_triangles(); W=np.array(o.matrix_world); v=np.array([q.co for q in me.vertices]); v=(np.c_[v,np.ones(len(v))]@W.T)[:,:3]; uv=np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
        mm=[]
        for m in me.materials:
            if m.name not in mats: mats.append(m.name)
            mm.append(mats.index(m.name))
        t=np.array([q.vertices[:] for q in me.loop_triangles]); l=np.array([q.loops[:] for q in me.loop_triangles]); k=np.array([mm[q.material_index] for q in me.loop_triangles]); V.append(v); F.append(t+off); U.append(uv[l]); M.append(k); off+=len(v)
    V,F,U,M=map(np.concatenate,(V,F,U,M)); V-=[0,0,V[:,2].min()]; b=V[V[:,2]<V[:,2].max()*.02]; V[:,:2]-=b[:,:2].mean(0); s=H/V[:,2].max(); V*=s
    info=[]
    for i,mn in enumerate(mats):
        m=bpy.data.materials[mn]; im={}
        for nd in m.node_tree.nodes:
            if nd.type=='TEX_IMAGE' and nd.image:
                for q in nd.outputs:
                    for lk in q.links:
                        a=lk.to_socket.name; nn=lk.to_node.type; im.setdefault('n' if nn=='NORMAL_MAP' else 'c' if a in('Base Color','A','B','Color1','Color2') or nn in('MIX','MIX_RGB') else 'a' if a=='Alpha' else 'x',nd.image)
        c=im.get('c') or im.get('a'); 
        if c is None: info.append((mn,'?')); continue
        def arr(I): w,h=I.size; p=np.empty(w*h*4,np.float32); I.pixels.foreach_get(p); return (p.reshape(h,w,4)[::-1]*255).round().astype(np.uint8)
        p=arr(c); alpha=(p[...,3]<128).mean()>.05; name='%s_%s_%d'%('feuilles' if alpha else 'ecorce',n,i)
        if alpha:
            rgb=p[...,:3].astype(float); al=p[...,3]; # couleur étalée sous le vide
            from scipy import ndimage as nd2; idx=nd2.distance_transform_edt(al<140,return_distances=False,return_indices=True); rgb=rgb[idx[0],idx[1]]; Image.fromarray(np.dstack([rgb.astype(np.uint8),al])).save(f'{T}/{name}.png')
        else:
            Image.fromarray(p[...,:3]).save(f'{T}/{name}_c.jpg',quality=92); q=im.get('n'); Image.fromarray(arr(q)[...,:3] if q else np.full((64,64,3),(128,128,255),np.uint8)).save(f'{T}/{name}_n.jpg',quality=92); Image.new('RGB',(64,64),(225,225,225)).save(f'{T}/{name}_r.jpg')
        info.append((name,p.shape[:2],round(float(p[...,3].mean()/255),2),[int(x) for x in (p[...,:3][p[...,3]>128]).mean(0)]))
    A.update({'V'+n:V.astype(np.float32),'F'+n:F.astype(np.int32),'U'+n:U.astype(np.float32),'M'+n:M.astype(np.int8),'N'+n:np.array([i[0] for i in info])}); lz=V[F[[info[k][0].startswith('feuilles') for k in M]]][...,2]; print(n,len(F),'larg',round(float(np.abs(V[:,:2]).max()),1),'couronne dès',round(float(np.percentile(lz,1)),1),info)
np.savez_compressed(R+'/modeles/arbres.npz',**A); print(os.path.getsize(R+'/modeles/arbres.npz')//1000,'ko')
