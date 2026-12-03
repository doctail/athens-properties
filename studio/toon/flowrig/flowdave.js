// Prop 'flowdave': il Dave dei pezzi di Flow dentro il motore della base (sfondi, camera, neve, ombre).
const FD={scale:.56,ground:1250,x:540,cal:null,IMG:{head_smile:'parts/p00.png',head_closed:'parts/p01.png',head_shock:'parts/p02.png',upL:'parts/p03.png',upR:'parts/p04.png',torso:'parts/p05.png',foL:'parts/p06.png',foR:'parts/p07.png',lgL:'parts/p08.png',lgR:'parts/p09.png'}};
function fdCalib(){ // y del torso tale che la suola tocca il terreno nella posa di riposo
 const p={dx:0,dy:0,lean:0,sq:0,headRot:0,hdx:0,hdy:0,face:'head_smile',uL:9,fL:14,uR:-9,fR:-14,hipL:4,hipR:-4,front:0};
 const L=RIG.layout(p,{scale:FD.scale,x:FD.x-178*FD.scale,y:0});let maxY=-1e9;
 for(const o of L){if(o.img==='lgL'||o.img==='lgR'){const q=RIG.P[o.img];const w=q.w,h=q.h;for(const [px,py] of [[w*.3,h],[w*.7,h]]){const y=o.M[1]*px+o.M[3]*py+o.M[5];if(y>maxY)maxY=y}}}
 FD.cal=FD.ground-maxY}
PROPS.flowdave=(it,ctx)=>{if(FD.cal==null)fdCalib();const t=ctx.lt,p=poseAt(t);
 const L=RIG.layout(p,{scale:FD.scale,x:FD.x-178*FD.scale,y:FD.cal});L.sort((a,b)=>a.z-b.z);
 // ombra di contatto: si stringe e sbiadisce quando salta, cresce in atterraggio
 const lift=Math.max(0,-p.dy),k=Math.max(.45,1-lift/260);
 let g=`<ellipse cx="${FD.x}" cy="${FD.ground+6}" rx="${210*FD.scale*1.9*k}" ry="${30*k}" fill="#3d5a8a" opacity="${.30*k}"/><ellipse cx="${FD.x}" cy="${FD.ground+4}" rx="${120*FD.scale*1.5*k}" ry="${15*k}" fill="#243a66" opacity="${.30*k}"/>`;
 for(const o of L){const q=Object.assign({},RIG.P);const sz=FDsz(o.img);g+=`<image href="${FD.IMG[o.img]}" width="${sz[0]}" height="${sz[1]}" transform="matrix(${o.M.map(v=>v.toFixed(4)).join(',')})"/>`}
 return g};
function FDsz(k){const S={head_smile:[298,394],head_closed:[298,394],head_shock:[298,394],upL:[174,303],upR:[174,303],torso:[357,553],foL:[153,401],foR:[154,401],lgL:[222,696],lgR:[222,696]};return S[k]}
