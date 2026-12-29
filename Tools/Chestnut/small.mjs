/** Finish the base GLB, then create the cheaper Godot version. */
import sharp from "sharp";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import {
  prune, dedup, weld, unweld, tangents, simplifyPrimitive,
} from "@gltf-transform/functions";
import { MeshoptSimplifier } from "meshoptimizer";
import { generateTangents } from "mikktspace";
import validator from "gltf-validator";
import { readFile } from "node:fs/promises";

await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);

function setup(doc) {
  for (const mat of doc.getRoot().listMaterials()) {
    if (mat.getName() === "Hair / veil")
      mat.setAlphaMode("MASK").setAlphaCutoff(0.39).setDoubleSided(true);
    if (mat.getName() === "Hair / chestnut wave")
      mat.setBaseColorFactor([0.60, 0.60, 0.60, 1]).setRoughnessFactor(0.66);
  }
  for (const mesh of doc.getRoot().listMeshes()) {
    for (const prim of mesh.listPrimitives()) {
      if (!prim.getMaterial()?.getBaseColorTexture())
        prim.setAttribute("TEXCOORD_0", null);
    }
  }
}

// Tapered ends can collapse a UV triangle to a line. Construct a perpendicular
// tangent from the normal if MikkTSpace could not find a direction there.
function orthogonalTangents(positions, normals, uv) {
  const values = generateTangents(positions,normals,uv);
  for (let i=0, j=0; i<values.length; i+=4, j+=3) {
    const x=normals[j], y=normals[j+1], z=normals[j+2];
    let a=values[i], b=values[i+1], c=values[i+2];
    const dot=a*x+b*y+c*z;
    a-=dot*x; b-=dot*y; c-=dot*z;
    let length=Math.hypot(a,b,c);
    if(!(length>1e-6)) {
      [a,b,c]=Math.abs(x)<.8 ? [0,-z,y] : [-y,x,0];
      length=Math.hypot(a,b,c);
    }
    values[i]=a/length; values[i+1]=b/length; values[i+2]=c/length;
    values[i+3]=values[i+3]<0 ? -1 : 1;
  }
  return values;
}

async function write(doc, path) {
  // Compute tangents after all vertex reductions, using the final normals and UVs.
  await doc.transform(prune(), unweld(), tangents({generateTangents:orthogonalTangents, overwrite:true}));
  for (const mesh of doc.getRoot().listMeshes()) {
    for (const prim of mesh.listPrimitives()) {
      if (!prim.getMaterial()?.getNormalTexture()) prim.setAttribute("TANGENT",null);
    }
  }
  await doc.transform(weld(), dedup(), prune());
  const count=doc.getRoot().listMeshes().flatMap(m=>m.listPrimitives())
    .reduce((n,p) => n+p.getIndices().getCount()/3,0);
  await io.write(path,doc);
  const bytes=await readFile(path);
  const {issues}=await validator.validateBytes(new Uint8Array(bytes), {maxIssues:4000});
  console.log(path, count, "triangles", issues.numErrors, "errors", issues.numWarnings, "warnings");
  if (issues.numErrors || issues.numWarnings) {
    console.log(issues.messages.filter(i=>i.severity<=1).slice(0,4));
    if(issues.numErrors) throw new Error("GLB validation failed");
  }
}

for (const path of process.argv.slice(2)) {
  const full = await io.read(path);
  const doc = await io.read(path);
  setup(full);setup(doc);
  await doc.transform(weld(),dedup());
  for (const mesh of doc.getRoot().listMeshes()) {
    for (const primitive of mesh.listPrimitives()) {
      const n=primitive.getIndices()?.getCount() || primitive.getAttribute("POSITION").getCount();
      const name=primitive.getMaterial()?.getName()||"";
      if(n<=450 || name==="Hair / veil") continue;
      const face=/skin .*cheek|skin .*neck/i.test(name);
      const detailed=/skin|eye |lash|lid |lip |nail|hand|lens|frames|brow|pinna|keratin/i.test(name);
      const tress=name==="Hair / chestnut wave";
      const strand=name.startsWith("Hair / curl");
      const coat=name==="Puffer / navy microfibre";
      const ratio=face ? .063 : detailed ? .17 : tress ? .145 : strand ? .052 : coat ? .221 : .084;
      const error=face ? .0011 : detailed ? .0012 : tress ? .008 : strand ? .025 : coat ? .002 : .0035;
      simplifyPrimitive(primitive,{simplifier:MeshoptSimplifier,ratio,error,lockBorder:false});
    }
  }
  // Keep the eye detailing and the transparent hair atlas lossless.
  for (const map of doc.getRoot().listTextures()) {
    if(map.getMimeType()==="image/png" && !map.getName().includes("orm")) continue;
    const source=map.getImage();
    const fabric=/fleece|navy|nubuck/.test(map.getName());
    const jpg=await sharp(source).resize({width:fabric?480:1024, withoutEnlargement:true})
      .jpeg({quality:fabric?91:96, chromaSubsampling:"4:4:4"}).toBuffer();
    map.setImage(jpg).setMimeType("image/jpeg");
  }
  await write(doc,path.replace(/\.glb$/,"_Lite.glb"));
  await write(full,path);
}
