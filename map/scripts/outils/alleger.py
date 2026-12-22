"""Allège un lot de modèles Poly Haven -> .blend léger par modèle + infos"""
import bpy,os,json,sys,math
from mathutils import Vector
R='/tmp/ph/mod/'; O='/tmp/ph/leger/'; os.makedirs(O,exist_ok=True)
for s in sys.argv[1:]:
    p=R+s+'/'+s+'.gltf'
    if not os.path.exists(p) or os.path.exists(O+s+'.json'): continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=p)
    except Exception as e: print('ECHEC',s,str(e)[:90],flush=True); continue
    bpy.context.view_layer.update(); parts=[]
    tot=sum(len(x.data.loop_triangles) or sum(len(f.vertices)-2 for f in x.data.polygons) for x in bpy.data.objects if x.type=='MESH'); noms=[]
    MAX=9000 if not any(k in s for k in ('tree','plant','shrub','fern','grass','botany','pachira','calathea')) else (60000 if 'tree' in s else 14000)
    for x in list(bpy.data.objects):
        if x.type!='MESH': continue
        me=x.data; me.transform(x.matrix_world); q=[v.co for v in me.vertices]; t=sum(len(f.vertices)-2 for f in me.polygons); noms.append([x.name,*[round(min(c[k] for c in q),3) for k in range(3)],*[round(max(c[k] for c in q),3) for k in range(3)],t]); parts.append(x)
    for x in parts: x.parent=None; x.matrix_world.identity()
    for im in bpy.data.images:
        if im.size[0]>512: im.scale(512,512*im.size[1]//im.size[0]); im.pack()
    ratio=min(1,MAX/max(tot,1))
    if ratio<.98:
        for x in parts:
            bpy.context.view_layer.objects.active=x; d=x.modifiers.new('d','DECIMATE'); d.ratio=max(ratio,.004); bpy.ops.object.modifier_apply(modifier='d') if False else None
        dg=bpy.context.evaluated_depsgraph_get()
        for x in parts: nm=bpy.data.meshes.new_from_object(x.evaluated_get(dg)); x.modifiers.clear(); x.data=nm
    t2=sum(sum(len(f.vertices)-2 for f in x.data.polygons) for x in parts)
    for x in list(bpy.data.objects):
        if x not in parts: bpy.data.objects.remove(x)
    bpy.data.libraries.write(O+s+'.blend',set(parts),fake_user=True,compress=True)
    json.dump(dict(parts=noms,tris=tot,leger=t2),open(O+s+'.json','w')); print('ok',s,tot,t2,flush=True)
