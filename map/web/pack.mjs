// GLB brut -> GLB léger pour navigateur. node pack.mjs entree.glb sortie.glb [taille couleur] [taille relief] [erreur simplification] [ratio]
import {createRequire} from 'module'; const rq=createRequire('/tmp/gt/x.js'); const im=p=>import(rq.resolve(p));
const {NodeIO}=await im('@gltf-transform/core'), E=await im('@gltf-transform/extensions'), F=await im('@gltf-transform/functions'), {MeshoptEncoder,MeshoptSimplifier}=await im('meshoptimizer'); const sharp=rq('sharp');
await MeshoptEncoder.ready; await MeshoptSimplifier.ready;
const [,,a,b,tc='512',tn='256',err='0.0006',ratio='0',garder='']=process.argv; const io=new NodeIO().registerExtensions(E.ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder}); const doc=await io.read(a), R=doc.getRoot();
for(const m of R.listMaterials()){ if(m.getMetallicRoughnessTexture()){m.setMetallicRoughnessTexture(null); if(m.getRoughnessFactor()>.95)m.setRoughnessFactor(.8); if(m.getMetallicFactor()>.9)m.setMetallicFactor(0)} m.setOcclusionTexture(null); if(+tn===0)m.setNormalTexture(null); for(const x of m.listExtensions()) if(!/emissive/.test(x.extensionName)) m.setExtension(x.extensionName,null); if(m.getAlphaMode()==='BLEND'&&m.getBaseColorTexture()&&!/^(d_|verre|glass)/.test(m.getName())){m.setAlphaMode('MASK');m.setAlphaCutoff(.38)} }
if(garder==='col') for(const m of R.listMeshes()) for(const p of m.listPrimitives()) for(const s of p.listSemantics()) if(s!=='POSITION') p.setAttribute(s,null);
await doc.transform(F.prune({keepExtras:true,keepLeaves:true}),F.dedup({propertyTypes:['Accessor','Mesh','Texture','Material']}),F.weld());
if(+err>0) await doc.transform(F.simplify({simplifier:MeshoptSimplifier,ratio:+ratio,error:+err,lockBorder:false}));
if(garder==='objets'){ let nb=0; for(const m of R.listMeshes()) for(const p of m.listPrimitives()){ const n=p.getIndices()?p.getIndices().getCount()/3:0; if(n>650&&!/^(bloc|leaf)/.test(p.getMaterial()?.getName()||'')){ F.simplifyPrimitive(p,{simplifier:MeshoptSimplifier,ratio:Math.max(.12,650/n),error:.045,lockBorder:false}); nb++ } } }
const nrm=new Set(R.listMaterials().map(m=>m.getNormalTexture()).filter(Boolean));
for(const t of R.listTextures()){const s=nrm.has(t)?+tn:+tc; const q=await sharp(Buffer.from(t.getImage())).resize(s,s,{fit:'inside',withoutEnlargement:true}).webp({quality:nrm.has(t)?70:78,alphaQuality:80}).toBuffer(); t.setImage(q).setMimeType('image/webp')}
if(R.listTextures().length) doc.createExtension(E.EXTTextureWebP).setRequired(true);
await doc.transform(F.prune({keepExtras:true,keepLeaves:true}),F.meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:16,quantizeTexcoord:14}));
let n=0; for(const m of R.listMeshes()) for(const p of m.listPrimitives()) n+=p.getIndices()?p.getIndices().getCount()/3:p.getAttribute('POSITION').getCount()/3;
await io.write(b,doc); const {statSync}=await import('fs'); console.log(b.split('/').pop(),Math.round(n),'tri',R.listTextures().length,'tex',(statSync(b).size/1e6).toFixed(2),'Mo');
