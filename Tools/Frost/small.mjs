import sharp from 'sharp';
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {prune,dedup,weld,simplifyPrimitive} from '@gltf-transform/functions';
import {MeshoptSimplifier} from 'meshoptimizer';
await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
for (const path of process.argv.slice(2)){
  const doc = await io.read(path);
  await doc.transform(weld(),dedup());
  let before=0,after=0;
  for (const mesh of doc.getRoot().listMeshes()){
    for (const primitive of mesh.listPrimitives()){
      const n=primitive.getIndices()?.getCount() || primitive.getAttribute('POSITION').getCount();
      before+=n;
      const name=primitive.getMaterial()?.getName()||'';
      const detailed=/skin|eye |lash|lid |lip |nail|hand|lens|frames|brow|pinna|keratin/i.test(name);
      const knit=/yarn/i.test(name);
      if (n>450) simplifyPrimitive(primitive,{simplifier:MeshoptSimplifier,ratio:detailed?.285:knit?.04:.112,error:detailed?.00085:knit?.013:.0035,lockBorder:false});
      after+=primitive.getIndices()?.getCount() || primitive.getAttribute('POSITION').getCount();
    }
  }
  await doc.transform(prune({keepAttributes:true}),dedup());
  // Photographic RGB maps have no transparency. Keep the small iris map lossless.
  for (const map of doc.getRoot().listTextures()) {
    if(map.getName()==='iris') continue;
    const source=map.getImage();
    const fabric=/knit|pack/.test(map.getName());
    const jpg=await sharp(source).resize({width:fabric?896:1024, withoutEnlargement:true}).jpeg({quality:fabric?91:96, chromaSubsampling:'4:4:4'}).toBuffer();
    map.setImage(jpg).setMimeType('image/jpeg');
  }
  console.log(path, before/3,'->',after/3);
  await io.write(path.replace(/\.glb$/,'_Lite.glb'),doc);
}
