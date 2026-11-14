const fs=require('fs'),path=require('path'),assert=require('assert/strict'),zlib=require('zlib');
const root=path.resolve(__dirname,'../content'),ns='useful_armory',d=`data/${ns}`,a=`assets/${ns}`;
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const exists=p=>assert(fs.existsSync(path.join(root,p)),`Missing ${p}`);
const roster=read(`${d}/creature_roster.json`),config=read(`${d}/armory_lib.json`);
assert.equal(roster.mob_looks.length,6);
function png(p,expected){
 const b=fs.readFileSync(path.join(root,p));assert.equal(b.subarray(1,4).toString(),'PNG');assert.equal(b.readUInt32BE(16),expected);assert.equal(b.readUInt32BE(20),expected);
 const compressed=[];for(let i=8;i<b.length;){const size=b.readUInt32BE(i),type=b.subarray(i+4,i+8).toString();if(type==='IDAT')compressed.push(b.subarray(i+8,i+8+size));i+=size+12;}
 const pixels=zlib.inflateSync(Buffer.concat(compressed));assert.equal(pixels.length,(expected*4+1)*expected);return pixels;
}
for(const look of roster.mob_looks){
 const name=look.kind.split(':')[1],model=read(look.model);
 assert.equal(config.mob_looks.filter(l=>l.kind===look.kind).length,1);
 assert.equal(config.mob_rules.filter(l=>l.kind===look.kind).length,1);
 assert.equal(model.format,1);assert.equal(model.frames.length,48);assert(model.frames[0].length<=192);
 for(const frame of model.frames){assert.equal(frame.length,model.frames[0].length);for(const cube of frame){assert.equal(cube.vertices.length,8);assert(cube.tile>=0&&cube.tile<4096);for(const xyz of cube.vertices){assert.equal(xyz.length,3);assert(xyz.every(v=>Number.isFinite(v)&&Math.abs(v)<=256));}}}
 for(const texture of [look.texture,look.emissive])png(`assets/${texture.replace(':','/textures/')}.png`,256);
 const mask=png(`assets/${look.emissive.replace(':','/textures/')}.png`,256);let opaque=0,clear=0;
 for(let y=0;y<256;y++)for(let x=0;x<256;x++){if(mask[y*1025+1+x*4+3])opaque++;else clear++;}assert(opaque>0&&clear>0,'Mask must contain both glowing and transparent pixels');
 const entity=read(`${d}/horizon/entity_type/${name}.json`);assert(entity.attributes['minecraft:max_health']>0);
 const spawns=read(`${d}/neoforge/biome_modifier/spawn_${name}.json`);assert.equal(spawns.spawners[0].type,look.kind);
 const loot=read(`${d}/loot_table/entities/${name}.json`);for(const pool of loot.pools)for(const entry of pool.entries)exists(`${d}/horizon/item/${entry.name.split(':')[1]}.json`);
 console.log(`${name}: geometry, atlas, emissive mask, registration, spawn and loot references valid`);
}
for(const name of ['reefsplitter','cindermaul','veilblade','prism_bow','coil_spear','briar_staff']){
 const recipe=read(`${d}/recipe/${name}.json`);assert.equal(recipe.result.id,`${ns}:${name}`);
 for(const ingredient of Object.values(recipe.key)){assert.notEqual(ingredient,recipe.result.id);if(ingredient.startsWith(ns+':'))exists(`${d}/horizon/item/${ingredient.split(':')[1]}.json`);}
 exists(`${d}/horizon/item/${name}.json`);exists(`${a}/items/${name}.json`);exists(`${a}/models/item/${name}.json`);png(`${a}/textures/item/${name}.png`,32);
}
console.log('All six recipes resolve to registered items with 32x32 textures.');
