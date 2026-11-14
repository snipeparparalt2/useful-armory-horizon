// Approved Useful Armory cuboid designs. Generated from the reviewed 3D preview.
// Coordinates here are Y-up texels; export converts to Horizon model space.
let parts=[];
const palette={shell:'#246679',plate:'#3f8793',edge:'#79b6b5',crystal:'#55daca',light:'#bcfff1',rock:'#49434b',iron:'#75616a',coal:'#302b33',fire:'#ff9b36',hot:'#ffe69a',dark:'#392f56',wing:'#5e467a',rim:'#8b68aa',violet:'#d999ff'};
function box(x,y,z,w,h,d,col,options={}){parts.push({p:[x,y,z],s:[w,h,d],col:palette[col]||col,...options});}
function reef(t){
 box(0,10,0,13,5,12,'shell');box(0,13,1,11,3,10,'plate');box(0,15,2,7,2,7,'edge');
 box(0,10,-7,8,3,3,'shell');
 for(const s of [-1,1]){
  box(s*3,12,-8,2,2,2,'coal');box(s*3,12,-9.1,1,1,.25,'light',{em:true});
  for(let i=0;i<3;i++){
   let a=Math.sin(t*5+i*2+s)*.22,pivot=[s*5,10,(i-1)*4];
   box(s*9,8,(i-1)*5,7,2,2,'plate',{pivot,rz:s*(.4+a)});
   box(s*12,4,(i-1)*5,2,7,2,'shell',{pivot,rz:s*(.4+a)});
   box(s*13,1,(i-1)*5,3,1,2,'edge',{pivot,rz:s*(.4+a)});
  }
  let pivot=[s*5,10,-5],rz=s*Math.sin(t*3)*.16;
  box(s*8,9,-9,3,3,7,'plate',{pivot,rz});box(s*9,9,-14,5,4,5,'shell',{pivot,rz});
  box(s*11,9,-17,2,3,5,'edge',{pivot,rz});box(s*7.5,9,-17,2,3,4,'edge',{pivot,rz:rz+s*(.12+Math.sin(t*3)*.16)});
 }
 for(const [x,z,h] of [[0,1,9],[-4,3,5],[4,3,6],[-3,-3,4],[3,-2,5]]){
  box(x,15+h/2,z,2,h,2,'crystal',{rz:x*.045});box(x,15+h,z,1,1,1,'light',{em:true});
  box(x-.6,16+h/2,z-1.05,.5,h*.65,.15,'light',{em:true});
 }
}
function cinder(t){
 box(0,12,1,13,9,18,'coal');box(0,17,3,15,3,16,'rock');
 for(const s of [-1,1]){
  for(let i=0;i<4;i++){box(s*6.65,13,-5+i*4,.4,5,1,'fire',{em:true});box(s*7,16,-5+i*4,2,3,3,'iron');}
  for(const z of [-5,8]){let pivot=[s*5,11,z],rx=Math.sin(t*4+z+s)*.22;
   box(s*6,7,z,5,8,5,'rock',{pivot,rx});box(s*6,2,z-1,6,3,7,'coal',{pivot,rx});
   for(let k=-1;k<=1;k++)box(s*6+k*1.6,1,z-4.6,1,1,1,'iron',{pivot,rx});
  }
 }
 box(0,12,-11,10,7,7,'rock');box(0,9,-14,9,3,6,'iron');box(0,11,-17.1,7,1,.2,'fire',{em:true});
 for(const s of [-1,1]){box(s*3,14,-14.6,2,1,.3,'hot',{em:true});box(s*5,16,-10,2,5,2,'iron',{rz:-s*.4});}
 for(let i=0;i<3;i++){box(0,19,6-i*5,6-i,3,3,'iron');box(0,20.6,6-i*5,3-i*.5,.25,2,'fire',{em:true});}
 const ry=Math.sin(t*2)*.25,pivot=[0,12,9];box(0,12,15,3,3,10,'iron',{pivot,ry});box(0,12,21,9,7,6,'rock',{pivot,ry});box(0,12,24.1,5,3,.2,'fire',{em:true,pivot,ry});
}
function ray(t){
 const bob=Math.sin(t*2)*.6;box(0,16+bob,0,6,4,12,'dark');box(0,16+bob,-7,8,3,4,'wing');
 box(0,17+bob,-9.1,3,1,.25,'violet',{em:true});box(0,18+bob,-6,2,2,4,'rim');
 for(const s of [-1,1]){
  const pivot=[s*2,16+bob,0],rz=s*(.12+Math.sin(t*2.4)*.22);
  for(let i=0;i<5;i++){
   const x=s*(5+i*3),z=i*1.5,d=14-i*1.4;
   box(x,16+bob,z,3,1.3,d,'wing',{pivot,rz});
   box(x,16.8+bob,z-d/2+.7,3,.3,1.3,'rim',{pivot,rz});
   box(x,16.9+bob,z+1,1,.2,1,'violet',{em:true,pivot,rz});
   if(i<4)box(x,16+bob,z+d/2+1,2,1,3,'dark',{pivot,rz});
  }
  for(let i=0;i<5;i++){let x=s*(2+Math.sin(t*2+i*.5)*.8);box(x,15-i*1.4+bob,8+i*2.4,1.4,1.4,3,'dark',{rx:-.2});if(i===4)box(x,8.8+bob,20,1.5,1.5,2,'violet',{em:true});}
 }
 box(0,18+bob,1,2,2,7,'rim');
}
function spectrum(t){
 const c=[0,2,4].map(p=>Math.round(155+100*Math.sin(t+p)));
 return '#'+c.map(x=>x.toString(16).padStart(2,'0')).join('');
}
function prism(t){
 const bob=Math.sin(t*2.8)*.65;
 box(0,16+bob,0,3,4,10,'#3d465d');box(0,17+bob,-6,5,4,4,'#6e7d99');
 box(0,16+bob,7,2,2,5,'#687a9c');box(0,16+bob,10,1,1,2,spectrum(t),{em:true});
 for(const s of [-1,1]){
  box(s*1.6,18+bob,-8.1,1,1,.25,'light',{em:true});
  box(s*2,20+bob,-6,1,4,1,'#98a9c7',{rz:-s*.35});
  box(s*2.7,22+bob,-6,1,1,1,spectrum(t+s),{em:true});
  for(const rear of [0,1]){
   const pivot=[s*1.5,17+bob,rear?3:-3],rz=s*(.1+Math.sin(t*5+rear*.9)*.42);
   for(let i=0;i<5;i++){
    const x=s*(3.5+i*2.8),z=(rear?5:-5)+(rear?1:-1)*i*.8;
    const d=(rear?6:8)-Math.abs(i-1)*1.3;
    box(x,17+bob,z,3,1.2,d,i%2?'#92b5d2':'#607f9f',{pivot,rz});
    box(x,17.75+bob,z,2,.25,Math.max(1,d-2),spectrum(t*2-i*.65+rear*1.3),{em:true,pivot,rz});
    box(x,17+bob,z-d/2,3,1.6,.7,'#d1dced',{pivot,rz});
   }
  }
  for(let i=0;i<3;i++)box(s*2.5,13.5+bob,i*2-3,.7,4,.7,'#6e7d99',{rz:s*.4,rx:Math.sin(t*5+i)*.15});
 }
}
function coil(t){
 for(let i=0;i<13;i++){
  const phase=i*.48-t*2.6,x=Math.sin(phase)*5,z=16-i*2.5,y=3.3+Math.sin(i*.55)*1.2;
  const size=2.2+Math.min(i,5)*.45,ry=Math.atan2(-Math.cos(phase)*2.4,2.5);
  box(x,y,z,size,size,3.3,'#59645c',{ry});box(x,y+size*.5,z,size+.7,1,2.5,'#899281',{ry});
  box(x,y+size*.5+.6,z,1,.25,1.8,spectrum(1.2+Math.sin(t*3-i*.6)*.3),{em:true,ry});
  for(const s of [-1,1])box(x+s*size*.5,y,z,.3,1.7,.65,'#b6e6a1',{em:true,ry});
 }
 const x=Math.sin(12*.48-t*2.6)*5,pivot=[x,5,-14],ry=Math.sin(t*2.6)*.15;
 box(x,6,-16,8,5,7,'#727c6d',{pivot,ry});box(x,4,-19,7,2,5,'#a0aa92',{pivot,ry});
 box(x,8.7,-16,5,1,5,'#a0aa92',{pivot,ry});
 for(const s of [-1,1]){
  box(x+s*3,7,-19.6,1.5,1,.25,'#d6ff96',{em:true,pivot,ry});
  box(x+s*3.5,9,-14,1.3,4,1.3,'#a0aa92',{rz:-s*.4,pivot,ry});
  box(x+s*2.5,3,-20,1,2,1,'#d7d4bb',{pivot,ry});
 }
}
function hart(t){
 const bark='#62534a',bone='#c1b99a',moss='#62855d',pale='#c5ff9e';
 // Branch endpoints share one head transform. Local beam orientation must
 // happen around each beam centre, before the head's animated rotation.
 function branch(a,b,width,col,pose){
  const dx=b[0]-a[0],dy=b[1]-a[1];
  box((a[0]+b[0])/2,(a[1]+b[1])/2,a[2],width,Math.hypot(dx,dy)+.25,width,col,{...pose,localRz:-Math.atan2(dx,dy)});
 }
 box(0,15,2,2,2,12,bark);box(0,12,-2,7,2,3,bark);box(0,13,7,6,4,4,bark);
 for(const s of [-1,1]){
  for(let i=0;i<4;i++){
   box(s*3.3,13,5-i*2.5,1,5,1,bone,{rz:s*.25});
   box(s*2,10.8,5-i*2.5,3,1,1,bone,{rz:s*-.2});
  }
  for(const z of [-3,7]){
   const pivot=[s*2.5,12,z],rx=Math.sin(t*3.3+(z>0?Math.PI:0)+s)*.15;
   box(s*2.8,8.5,z,1.7,7,1.8,bone,{pivot,rx});
   box(s*2.8,3.5,z+1,1.3,5,1.5,bark,{pivot,rx});
   box(s*2.8,1,z,2.3,2,3,'#373b38',{pivot,rx});
  }
  box(s*3.6,12,4,1,5,3,moss);box(s*4,9.5,5,.7,3,1,moss,{rz:Math.sin(t*2)*.1});
 }
 const pivot=[0,15,-4],rx=Math.sin(t*1.8)*.05;
 box(0,19,-5,3,10,3,bark,{pivot,rx:rx-.2});box(0,24,-8,5,5,6,bone,{pivot,rx});
 box(0,22.5,-12,3,2,4,bone,{pivot,rx});
 for(const s of [-1,1]){
  box(s*2.6,24,-9.5,.3,1.5,2,pale,{em:true,pivot,rx});
  box(s*3.5,25,-6,3,1,2,bark,{pivot,rx});
  const pose={pivot,rx},root=[s*1.7,26,-7],fork=[s*3.4,29.5,-7],outer=[s*6.8,32,-7];
  branch(root,fork,1.5,bark,pose);
  branch(fork,outer,1.3,bone,pose);
  const branches=[
   [fork,[s*3.4,34,-7]],
   [[s*5.1,30.75,-7],[s*5.8,35,-7]],
   [outer,[s*8.2,35.5,-7]],
   [[s*2.6,27.85,-7],[s*1.4,30,-7]]
  ];
  for(const [a,b] of branches){
   branch(a,b,1,bone,pose);
   box(...b,1.15,.85,1.15,pale,{em:true,...pose});
  }
 }
 box(0,13+Math.sin(t*2.5)*.5,0,2.5,3,2.5,pale,{em:true,ry:t*.6,rz:.3});
 box(0,13,10,1.5,4,1.5,moss,{rx:.6+Math.sin(t*3)*.1});
}

function rotate(v,rx=0,ry=0,rz=0){let[x,y,z]=v;[y,z]=[y*Math.cos(rx)-z*Math.sin(rx),y*Math.sin(rx)+z*Math.cos(rx)];[x,z]=[x*Math.cos(ry)+z*Math.sin(ry),-x*Math.sin(ry)+z*Math.cos(ry)];return[x*Math.cos(rz)-y*Math.sin(rz),x*Math.sin(rz)+y*Math.cos(rz),z];}

const builders=[reef,cinder,ray,prism,coil,hart];
module.exports={build(index,time){parts=[];builders[index](time);return parts;},rotate};
