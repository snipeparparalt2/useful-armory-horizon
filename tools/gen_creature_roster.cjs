// Regenerate only the six approved creatures and their new items. Node standard library only.
const fs=require('fs'),path=require('path'),zlib=require('zlib');
const {build,rotate}=require('./mob_models.cjs');
const ROOT=path.resolve(__dirname,'..'),CONTENT=path.join(ROOT,'content');
const NS='useful_armory',D=`data/${NS}`,A=`assets/${NS}`;
const id=n=>`${NS}:${n}`;
function write(p,value){p=path.join(CONTENT,p);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,Buffer.isBuffer(value)?value:JSON.stringify(value,null,2)+'\n');}
function read(p){return JSON.parse(fs.readFileSync(path.join(CONTENT,p),'utf8'));}
function crc(buf){let n=0xffffffff;for(const b of buf){n^=b;for(let j=0;j<8;j++)n=(n>>>1)^((n&1)?0xedb88320:0);}return(n^0xffffffff)>>>0;}
function chunk(type,data){const tag=Buffer.from(type),len=Buffer.alloc(4),c=Buffer.alloc(4);len.writeUInt32BE(data.length);c.writeUInt32BE(crc(Buffer.concat([tag,data])));return Buffer.concat([len,tag,data,c]);}
function png(w,h,pixels){const header=Buffer.alloc(13);header.writeUInt32BE(w);header.writeUInt32BE(h,4);header[8]=8;header[9]=6;const rows=Buffer.alloc((w*4+1)*h);for(let y=0;y<h;y++)pixels.copy(rows,y*(w*4+1)+1,y*w*4,(y+1)*w*4);return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',header),chunk('IDAT',zlib.deflateSync(rows)),chunk('IEND',Buffer.alloc(0))]);}
const roster=[
 {name:'aquite_reefclaw',title:'Aquite Reefclaw',hp:28,speed:.24,damage:5,armor:6,drop:'tidal_pincer',weapon:'reefsplitter',weaponTitle:'Reefsplitter',material:'aquiteingot',color:'#55daca',biomes:['minecraft:beach','minecraft:stony_shore'],weight:3},
 {name:'cinderback',title:'Cinderback',hp:44,speed:.20,damage:7,armor:8,drop:'furnace_heart',weapon:'cindermaul',weaponTitle:'Cindermaul',material:'colosifiteingot',color:'#ff9b36',biomes:['minecraft:badlands','minecraft:nether_wastes'],weight:2},
 {name:'veilray',title:'Veilray',hp:22,speed:.28,damage:4,armor:0,drop:'veil_membrane',weapon:'veilblade',weaponTitle:'Veilblade',material:'shadowingot',color:'#d999ff',biomes:['minecraft:dark_forest'],weight:2,idle:true},
 {name:'prismwing',title:'Prismwing',hp:18,speed:.28,damage:3,armor:0,drop:'prismatic_wing_shard',weapon:'prism_bow',weaponTitle:'Prism Bow',material:'ultimateingot',color:'#79d9ee',biomes:['minecraft:flower_forest'],weight:1,idle:true},
 {name:'ruincoil',title:'Ruincoil',hp:32,speed:.27,damage:6,armor:5,drop:'runed_vertebra',weapon:'coil_spear',weaponTitle:'Coil Spear',material:'obsidainingot',color:'#b6e6a1',biomes:['minecraft:dripstone_caves'],weight:2},
 {name:'hollowhart',title:'Hollowhart',hp:30,speed:.30,damage:5,armor:2,drop:'heartwood_core',weapon:'briar_staff',weaponTitle:'Briar Staff',material:'emerald',color:'#c5ff9e',biomes:['minecraft:forest','minecraft:old_growth_birch_forest'],weight:2,neutral:true}
];
const title=s=>s.split('_').map(w=>w[0].toUpperCase()+w.slice(1)).join(' ');
const lang=read(`${A}/lang/en_us.json`),tab=read(`${D}/horizon/creative_tab/armory.json`),config=read(`${D}/armory_lib.json`);
function asset(name,color,shape){
 const pixels=require('./creature_item_art.cjs').paint(name);
 write(`${A}/textures/item/${name}.png`,png(32,32,pixels));
 write(`${A}/items/${name}.json`,{model:{type:'minecraft:model',model:id(`item/${name}`)}});
 write(`${A}/models/item/${name}.json`,{parent:shape==='drop'?'minecraft:item/generated':'minecraft:item/handheld',textures:{layer0:id(`item/${name}`)}});
}
function item(name,label,color,kind='drop'){
 const template=kind==='bow'?'bow':kind==='drop'?'amethyst_shard':'iron_sword';
 const components={'minecraft:item_model':id(name),'minecraft:item_name':{translate:`item.${NS}.${name}`},'!minecraft:cooking_fuel':{},'!minecraft:repairable':{}};
 if(kind!=='drop'){components['minecraft:max_damage']=kind==='bow'?700:900;if(kind!=='bow')components['minecraft:attribute_modifiers']=[{type:'minecraft:attack_damage',amount:kind==='hammer'?9:kind==='staff'?4:6,id:'minecraft:base_attack_damage',operation:'add_value',slot:'mainhand'},{type:'minecraft:attack_speed',amount:kind==='hammer'?-3.4:-2.7,id:'minecraft:base_attack_speed',operation:'add_value',slot:'mainhand'}];}
 write(`${D}/horizon/item/${name}.json`,{template:`minecraft:${template}`,components});asset(name,color,kind);lang[`item.${NS}.${name}`]=label;if(!tab.items.includes(id(name)))tab.items.push(id(name));
}
function vertices(part){return Array.from({length:8},(_,i)=>{
 let q=part.p.map((a,j)=>a+((i>>j&1)?1:-1)*part.s[j]/2);
 if(part.localRz!==undefined)q=rotate(q.map((a,j)=>a-part.p[j]),0,0,part.localRz).map((a,j)=>a+part.p[j]);
 const origin=part.pivot||part.p;q=rotate(q.map((a,j)=>a-origin[j]),part.rx,part.ry,part.rz).map((a,j)=>a+origin[j]);
 return [q[0],24-q[1],q[2]].map(v=>Math.round(v*1000)/1000);
});}
for(let index=0;index<roster.length;index++){
 const mob=roster[index],tiles=new Map(),colors=[],frames=[],initial=build(index,0).map(vertices);
 for(let f=0;f<48;f++){
  const t=f/12,returnWeight=f<38?0:((f-38)/10)**2*(3-2*(f-38)/10);
  frames.push(build(index,t).map((p,i)=>{
   const c=[1,3,5].map(j=>Math.min(255,Math.round(parseInt(p.col.slice(j,j+2),16)/8)*8));
   const key=c.join(',')+':'+!!p.em;if(!tiles.has(key)){tiles.set(key,colors.length);colors.push({c,em:!!p.em});}
   const v=vertices(p).map((xyz,j)=>xyz.map((v,k)=>Math.round((v+(initial[i][j][k]-v)*returnWeight)*1000)/1000));
   return {vertices:v,tile:tiles.get(key)};
  }));
 }
 if(colors.length>4096)throw Error('Atlas overflow');
 const atlas=Buffer.alloc(256*256*4),emissive=Buffer.alloc(atlas.length);
 colors.forEach(({c,em},i)=>{for(let y=0;y<4;y++)for(let x=0;x<4;x++){const at=(((i>>6)*4+y)*256+(i%64)*4+x)*4;const shade=em?1:(x*7+y*3+i)%5===0?1.1:.94;const rgba=[...c.map(v=>Math.min(255,Math.round(v*shade))),255];atlas.set(rgba,at);if(em)emissive.set(rgba,at);}});
 const texture=`entity/${mob.name}/${mob.name}`;
 write(`${A}/textures/${texture}.png`,png(256,256,atlas));write(`${A}/textures/${texture}_e.png`,png(256,256,emissive));
 write(`${D}/models/entity/${mob.name}.json`,Buffer.from(JSON.stringify({format:1,fps:12,texture_size:256,tile_size:4,animate_idle:!!mob.idle,frames})+'\n'));
 const kind=id(mob.name);
 config.mob_looks=config.mob_looks.filter(l=>l.kind!==kind);config.mob_looks.push({kind,rig:'custom',model:`${D}/models/entity/${mob.name}.json`,texture:id(texture),emissive:id(texture+'_e'),scale:mob.name==='hollowhart'?.85:.8});
 config.mob_rules=config.mob_rules.filter(r=>r.kind!==kind);config.mob_rules.push({kind,no_conversion:true,no_sunburn:true,behavior:mob.idle?'flying':mob.neutral?'neutral':'hunter',dimensions:mob.neutral?[.8,1.9]:mob.idle?[1.3,.7]:mob.name==='ruincoil'?[1.2,.6]:[1.3,1.1],...(mob.name==='cinderback'?{fire_proof:true}:{}),...(mob.name==='ruincoil'?{on_hit:[{effect:'minecraft:slowness',ticks:40,amplifier:0}]}:{})});
 const attributes={'minecraft:max_health':mob.hp,'minecraft:movement_speed':mob.speed,'minecraft:armor':mob.armor};
 attributes['minecraft:attack_damage']=mob.damage;
 // The trader template retains its timed disappearance even with custom goals.
 // A zombie template with our neutral goal set avoids trader trades/despawning.
 write(`${D}/horizon/entity_type/${mob.name}.json`,{template:'minecraft:zombie',attributes});
 lang[`entity.${NS}.${mob.name}`]=mob.title;
 write(`${D}/neoforge/biome_modifier/spawn_${mob.name}.json`,{type:'neoforge:add_spawns',biomes:mob.biomes,spawners:[{type:kind,weight:mob.weight,minCount:1,maxCount:1}]});
 const drops=[mob.drop,...(mob.neutral?['antler_fragment']:[])];
 write(`${D}/loot_table/entities/${mob.name}.json`,{type:'minecraft:entity',pools:drops.map(name=>({rolls:1,entries:[{type:'minecraft:item',name:id(name),functions:[{function:'minecraft:set_count',count:{type:'minecraft:uniform',min:1,max:2}}]}]}))});
 for(const drop of drops)item(drop,title(drop),mob.color);
 const shape=mob.weapon==='prism_bow'?'bow':mob.weapon==='cindermaul'?'hammer':mob.weapon==='briar_staff'?'staff':'blade';
 item(mob.weapon,mob.weaponTitle,mob.color,shape);
 write(`${D}/recipe/${mob.weapon}.json`,{type:'minecraft:crafting_shaped',group:NS,pattern:shape==='bow'?[' DS','D S',' DS']:[' DD',' MD','S  '],key:shape==='bow'?{D:id(mob.drop),S:'minecraft:string'}:{D:id(mob.drop),M:mob.material==='emerald'?'minecraft:emerald':id(mob.material),S:mob.neutral?id('antler_fragment'):'minecraft:stick'},result:{id:id(mob.weapon),count:1}});
 console.log(`${mob.title}: ${frames[0].length} cuboids, ${frames.length} frames, ${colors.length} atlas tiles`);
}
config.weapons=config.weapons||[];
for(const [weapon,effect] of [['cindermaul',{fire_ticks:60,splash:{radius:1.5,share:.25}}],['veilblade',{backstab:1.5}]]){
 config.weapons=config.weapons.filter(w=>!w.items?.includes(id(weapon)));config.weapons.push({items:[id(weapon)],...effect});
}
write(`${D}/armory_lib.json`,config);write(`${A}/lang/en_us.json`,lang);write(`${D}/horizon/creative_tab/armory.json`,tab);
// Preserve reviewed custom looks if the older Python generator is run afterwards.
write(`${D}/creature_roster.json`,{mob_looks:config.mob_looks.filter(l=>roster.some(m=>id(m.name)===l.kind)),mob_rules:config.mob_rules.filter(l=>roster.some(m=>id(m.name)===l.kind)),weapons:config.weapons.filter(w=>w.items?.some(item=>roster.some(m=>id(m.weapon)===item)))});
module.exports={roster,png,crc};
