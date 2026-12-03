(()=>{const {track,step}=FA;const cl=x=>Math.max(0,Math.min(1,x));
// timeline scena 1 (estratta da scene1.html)
const HUG={uL:12,fL:-132,uR:-12,fR:132},HANG={uL:9,fL:14,uR:-9,fR:-14},UP={uL:150,fL:158,uR:-150,fR:-158};
const noise=t=>Math.sin(t*50)*.6+Math.sin(t*34+1.3)*.4;
const K={ // canali animati
 // forza del brivido (inviluppo), non e un movimento continuo ovunque
 shiv:[[0,1,'hold'],[1.0,1,'io'],[1.3,.25,'io'],[2.3,.25,'io'],[2.6,1,'io'],[3.1,1,'io'],[3.4,0],[6,0]],
 dy:[[0,0,'io'],[1.0,0,'io'],[1.15,3,'io'],[1.5,0,'hold'],[2.15,0,'in'],[2.3,-6,'in'],[2.4,10,'out'],[2.5,0,'io'],[2.85,0,'in'],[2.97,-8,'in'],[3.07,12,'out'],[3.2,0,'io'],[3.5,0,'io'],[4.0,18,'io'],[4.3,18,'in'],[4.45,22,'in'],[4.62,-36,'out'],[4.95,0,'bk'],[5.2,2,'io'],[6,0]],
 sq:[[0,0,'io'],[2.3,0,'in'],[2.4,.07,'out'],[2.55,0,'io'],[2.97,0,'in'],[3.07,.08,'out'],[3.25,0,'io'],[4.0,.06,'io'],[4.4,.08,'in'],[4.62,-.06,'out'],[4.95,.05,'io'],[5.15,0,'io'],[6,0]],
 lean:[[0,0,'io'],[1.1,0,'io'],[1.4,-.8,'io'],[2.0,.8,'io'],[2.4,0,'io'],[3.3,0,'io'],[3.9,1.5,'io'],[4.3,1.5,'in'],[4.5,-1,'out'],[5.0,0,'io'],[6,0]],
 headRot:[[0,0,'io'],[1.15,0,'io'],[1.5,-3,'io'],[1.85,-3,'io'],[2.15,3,'io'],[2.6,3,'io'],[2.9,0,'io'],[3.3,0,'io'],[3.9,2,'io'],[4.3,2,'in'],[4.45,-2,'out'],[4.8,1,'io'],[5.1,0,'io'],[6,0]],
 hdy:[[0,0,'io'],[3.3,0,'io'],[3.9,26,'io'],[4.3,26,'in'],[4.5,-8,'out'],[4.9,0,'io'],[6,0]],
 hdx:[[0,0,'io'],[1.15,0,'io'],[1.5,-16,'io'],[1.85,-16,'io'],[2.15,16,'io'],[2.6,16,'io'],[2.9,0,'io'],[6,0]],
 uL:[[0,HUG.uL,'io'],[3.3,HUG.uL,'io'],[3.9,HANG.uL,'io'],[4.3,HANG.uL,'in'],[4.45,HANG.uL-6,'out'],[4.62,UP.uL+10,'bk'],[5.0,UP.uL,'io'],[5.35,UP.uL,'io'],[5.95,HUG.uL,'io'],[6,HUG.uL]],
 fL:[[0,HUG.fL,'io'],[3.3,HUG.fL,'io'],[3.9,HANG.fL,'io'],[4.3,HANG.fL,'in'],[4.45,HANG.fL+8,'out'],[4.66,UP.fL+12,'bk'],[5.0,UP.fL,'io'],[5.35,UP.fL,'io'],[5.95,HUG.fL,'io'],[6,HUG.fL]],
 uR:[[0,HUG.uR,'io'],[3.3,HUG.uR,'io'],[3.9,HANG.uR,'io'],[4.3,HANG.uR,'in'],[4.45,HANG.uR+6,'out'],[4.62,UP.uR-10,'bk'],[5.0,UP.uR,'io'],[5.35,UP.uR,'io'],[5.95,HUG.uR,'io'],[6,HUG.uR]],
 fR:[[0,HUG.fR,'io'],[3.3,HUG.fR,'io'],[3.9,HANG.fR,'io'],[4.3,HANG.fR,'in'],[4.45,HANG.fR-8,'out'],[4.66,UP.fR-12,'bk'],[5.0,UP.fR,'io'],[5.35,UP.fR,'io'],[5.95,HUG.fR,'io'],[6,HUG.fR]],
 front:[[0,1,'hold'],[3.75,0,'hold'],[5.6,1,'hold']],
 hipL:[[0,4,'io'],[2.0,4,'io'],[2.2,10,'io'],[2.3,24,'out'],[2.4,4,'snap'],[2.8,4,'io'],[2.97,9,'out'],[3.07,4,'io'],[4.45,4,'io'],[4.65,12,'out'],[5.0,6,'io'],[6,4]],
 hipR:[[0,-4,'io'],[2.6,-4,'io'],[2.75,-10,'io'],[2.85,-24,'out'],[2.97,-4,'snap'],[4.45,-4,'io'],[4.65,-12,'out'],[5.0,-6,'io'],[6,-4]],
};
const FACE=[[0,'head_closed'],[1.05,'head_smile'],[2.05,'head_closed'],[2.12,'head_smile'],[2.3,'head_closed'],[3.3,'head_closed'],[4.3,'head_shock'],[5.15,'head_smile'],[5.9,'head_closed'],[6,'head_closed']];
const FACEMAP={head_smile:'head_smile',head_closed:'head_closed',head_shock:'head_shock'};
const ch=document.getElementById('ch'),cache={};
const IMG={head_smile:'parts/p00.png',head_closed:'parts/p01.png',head_shock:'parts/p02.png',upL:'parts/p03.png',upR:'parts/p04.png',torso:'parts/p05.png',foL:'parts/p06.png',foR:'parts/p07.png',lgL:'parts/p08.png',lgR:'parts/p09.png'};
function img(k){if(!cache[k]){const e=document.createElement('img');e.src=IMG[k];e.draggable=false;cache[k]=e}return cache[k]}
const WORDS="No trees? Burn bones.".split(' '),cap=document.getElementById('cap');
function poseAt(t){const g=n=>track(K[n],t),sh=g('shiv'),nz=noise(t);
 return {dx:sh*nz*2.4,dy:g('dy')+sh*Math.sin(t*44)*1.2,lean:g('lean'),sq:g('sq')+.004*Math.sin(t*2.6),headRot:g('headRot')+sh*nz*.8,hdx:g('hdx')+sh*nz*1.5,hdy:g('hdy'),face:step(FACE,t),
  uL:g('uL'),fL:g('fL'),uR:g('uR'),fR:g('fR'),hipL:g('hipL'),hipR:g('hipR'),front:step(K.front,t)}}
window.poseAt=poseAt;

})();
