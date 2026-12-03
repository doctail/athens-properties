(()=>{const {track,step}=FA;
// Scena 1 sul pupazzo rig2: brivido stretto -> si guarda intorno -> pestoni -> si affloscia -> si accovaccia a prendere l'osso -> salta -> torna a stringersi
const HUG={uL:16,fL:-124,uR:-16,fR:124},HANG={uL:8,fL:12,uR:-8,fR:-12},UP={uL:150,fL:158,uR:-150,fR:-158},REACH={uL:34,fL:38,uR:-34,fR:-38};
const noise=t=>Math.sin(t*50)*.6+Math.sin(t*34+1.3)*.4;
const K={
 shiv:[[0,1,'hold'],[1.0,1,'io'],[1.3,.25,'io'],[2.0,.25,'io'],[2.6,.5,'io'],[3.1,1,'io'],[3.4,0],[6,0]],
 // accovacciata: plie' (cosce in fuori, stinchi in dentro) - 0 = in piedi
 cr:[[0,0,'io'],[3.6,0,'io'],[4.05,.9,'io'],[4.4,1,'in'],[4.55,.3,'out'],[4.68,0,'out'],[5.12,0,'in'],[5.26,.55,'out'],[5.55,0,'io'],[6,0]],
 air:[[0,0,'hold'],[4.55,0,'out'],[4.88,150,'in'],[5.2,0,'out'],[6,0]],
 spine:[[0,0,'io'],[1.1,0,'io'],[1.5,-1,'io'],[2.0,1,'io'],[2.4,0,'io'],[3.3,0,'io'],[3.9,10,'io'],[4.4,14,'in'],[4.7,-3,'out'],[5.1,0,'io'],[5.3,5,'out'],[5.6,0,'io'],[6,0]],
 sq:[[0,0,'io'],[2.3,0,'in'],[2.4,.05,'out'],[2.55,0,'io'],[2.97,0,'in'],[3.07,.05,'out'],[3.25,0,'io'],[4.4,.05,'io'],[4.7,-.05,'out'],[5.2,.04,'io'],[5.5,0,'io'],[6,0]],
 headRot:[[0,0,'io'],[1.15,0,'io'],[1.5,-3,'io'],[1.85,-3,'io'],[2.15,3,'io'],[2.6,3,'io'],[2.9,0,'io'],[3.3,0,'io'],[3.9,4,'io'],[4.3,4,'in'],[4.45,-2,'out'],[4.8,1,'io'],[5.1,0,'io'],[6,0]],
 hdy:[[0,0,'io'],[3.3,0,'io'],[3.9,10,'io'],[4.3,10,'in'],[4.5,-6,'out'],[4.9,0,'io'],[6,0]],
 hdx:[[0,0,'io'],[1.15,0,'io'],[1.5,-14,'io'],[1.85,-14,'io'],[2.15,14,'io'],[2.6,14,'io'],[2.9,0,'io'],[6,0]],
 uL:[[0,HUG.uL,'io'],[3.3,HUG.uL,'io'],[3.9,HANG.uL,'io'],[4.1,HANG.uL,'io'],[4.35,REACH.uL,'out'],[4.5,REACH.uL,'io'],[4.72,UP.uL+10,'bk'],[5.05,UP.uL,'io'],[5.6,UP.uL,'io'],[5.95,HUG.uL,'io'],[6,HUG.uL]],
 fL:[[0,HUG.fL,'io'],[3.3,HUG.fL,'io'],[3.9,HANG.fL,'io'],[4.1,HANG.fL,'io'],[4.35,REACH.fL,'out'],[4.5,REACH.fL,'in'],[4.76,UP.fL+12,'bk'],[5.05,UP.fL,'io'],[5.6,UP.fL,'io'],[5.95,HUG.fL,'io'],[6,HUG.fL]],
 uR:[[0,HUG.uR,'io'],[3.3,HUG.uR,'io'],[3.9,HANG.uR,'io'],[4.1,HANG.uR,'io'],[4.35,REACH.uR,'out'],[4.5,REACH.uR,'in'],[4.72,UP.uR-10,'bk'],[5.05,UP.uR,'io'],[5.6,UP.uR,'io'],[5.95,HUG.uR,'io'],[6,HUG.uR]],
 fR:[[0,HUG.fR,'io'],[3.3,HUG.fR,'io'],[3.9,HANG.fR,'io'],[4.1,HANG.fR,'io'],[4.35,REACH.fR,'out'],[4.5,REACH.fR,'in'],[4.76,UP.fR-12,'bk'],[5.05,UP.fR,'io'],[5.6,UP.fR,'io'],[5.95,HUG.fR,'io'],[6,HUG.fR]],
 hh:[[0,20,'io'],[3.3,20,'io'],[3.9,0,'io'],[5.35,0,'io'],[5.95,20,'io'],[6,20]],
 front:[[0,1,'hold'],[3.75,0,'hold'],[5.8,1,'hold']],
 // pestoni: alza il piede (coscia e ginocchio), poi lo abbatte
 stL:[[0,0,'io'],[2.0,0,'io'],[2.22,1,'out'],[2.34,0,'snap'],[6,0]],
 stR:[[0,0,'io'],[2.7,0,'io'],[2.86,1,'out'],[2.97,0,'snap'],[6,0]],
};
const FACE=[[0,'face_shiver'],[1.0,'head'],[1.05,'face_smile'],[2.05,'face_closed'],[2.12,'face_smile'],[2.3,'face_shiver'],[3.3,'face_sad'],[4.3,'face_shock'],[5.15,'face_smile'],[5.9,'face_closed'],[6,'face_closed']];
window.poseAt=function(t){const g=n=>track(K[n],t),sh=g('shiv'),nz=noise(t),cr=g('cr'),sL=g('stL'),sR=g('stR');
 const tuck=Math.min(1,g('air')/150)*.55;
 return {dx:sh*nz*2.4,spine:g('spine')+sh*nz*.5,sq:g('sq')+.004*Math.sin(t*2.6),headRot:g('headRot')+sh*nz*.8,hdx:g('hdx')+sh*nz*1.5,hdy:g('hdy')+12+sh*Math.sin(t*44)*1,face:step(FACE,t),
  hL:1.5*g('hh'),hR:-1.5*g('hh'),uL:g('uL'),fL:g('fL'),uR:g('uR'),fR:g('fR'),front:step(K.front,t),air:g('air'),
  tL:3+cr*50+tuck*28+sL*16+sh*Math.sin(t*44)*.8,sL:3-cr*22-tuck*28-sL*38,tR:-3-cr*50-tuck*28-sR*16-sh*Math.sin(t*44)*.8,sR:-3+cr*22+tuck*28+sR*38}};
})();
