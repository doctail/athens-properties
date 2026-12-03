(()=>{const {track,bez,EZ}=FA;const cl=x=>Math.max(0,Math.min(1,x)),lerp=(a,b,t)=>a+(b-a)*t;
// Scena 2 (profilo): cammina 5 passi verso il fuoco, si ferma, si accovaccia, strofina le mani, esulta
const X0=-620,DX=880,NC=2.5,TW=2.8;
const wf=lt=>{const u=cl(lt/TW);return 1-Math.pow(1-u,1.8)};
window.XD=lt=>X0+DX*wf(lt);
const cyc=lt=>NC*wf(lt);
const fire=lt=>cl((lt-2.9)/.55);
const eo=u=>1-Math.pow(1-u,2.2);
const legPose=(ph,sd)=>{ph=((ph%1)+1)%1;let t,b;
 if(ph<.5){const u=ph/.5;t=-11+20*u;b=3+11*Math.sin(Math.PI*Math.min(1,u*1.6))*(u<.625?1:0)} // appoggio: coscia indietro, ginocchio morbido al carico
 else{const u=(ph-.5)/.5;t=9-20*eo(u);b=3+62*Math.pow(Math.sin(Math.PI*Math.pow(u,.62)),1.2)} // slancio: la coscia precede, lo stinco segue
 return {t,k:t+b,up:ph>.42&&ph<.6?1:0,arm:20*Math.cos(2*Math.PI*ph)}};
const L=lt=>{const w=cl((lt-2.45)/.5),wk=1-w;const c=cyc(lt),n=legPose(c,'N'),f=legPose(c+.5,'F');
 const P={tN:n.t*wk,kN:n.k*wk,uN:wk>.5?n.up:0,tF:f.t*wk,kF:f.k*wk,uF:wk>.5?f.up:0,
  aN:n.arm*wk,eN:(n.arm-24)*wk,aF:-n.arm*wk*.9,eF:(-n.arm*.9-24)*wk,spine:(4+2.5*Math.sin(2*Math.PI*c))*wk,pelRot:3*Math.sin(2*Math.PI*c)*wk,sq:0,headRot:0,hdx:0,hdy:0};
 const cr=track([[2.95,0,'io'],[3.45,1,'out'],[6,1]],lt);
 const rub=lt>3.85&&lt<4.7?Math.sin((lt-3.85)*2*Math.PI*3.4)*cl((lt-3.85)*6)*cl((4.7-lt)*6):0;
 const happy=track([[4.6,0,'io'],[4.9,1,'out'],[5.8,.2,'io']],lt);
 const arms=track([[3.2,0,'io'],[3.75,1,'out'],[6,1]],lt);
 const C={tN:-70,kN:30,tF:-66,kF:26,spine:26,hdy:0};
 P.tN=lerp(P.tN,C.tN,cr);P.kN=lerp(P.kN,C.kN,cr);P.tF=lerp(P.tF,C.tF,cr);P.kF=lerp(P.kF,C.kF,cr);P.uN=0;P.uF=0;
 P.spine=lerp(P.spine,C.spine,cr)+track([[3.4,0,'io'],[3.5,5,'out'],[3.8,0,'io']],lt)-happy*10;
 P.aN=lerp(P.aN,-52,arms);P.eN=lerp(P.eN,-86+rub*10,arms);P.aF=lerp(P.aF,-44,arms);P.eF=lerp(P.eF,-82-rub*10,arms);
 // alla fine delle mani al fuoco: braccia giu' e spallucce
 const rel=track([[4.7,0,'io'],[5.0,1,'io'],[6,1]],lt);
 P.aN=lerp(P.aN,-10,rel*happy);P.eN=lerp(P.eN,-24,rel*happy);P.aF=lerp(P.aF,-6,rel*happy);P.eF=lerp(P.eF,-18,rel*happy);
 P.sq=track([[3.4,0,'io'],[3.5,.03,'out'],[3.75,0,'io']],lt)+happy*.02*Math.sin((lt-4.6)*2*Math.PI*1.3);
 P.headRot=track([[2.9,0,'io'],[3.3,-4,'io'],[6,-4]],lt)+happy*Math.sin((lt-4.6)*2*Math.PI*1.3+.8)*5;
 P.hdy=happy*Math.sin((lt-4.6)*2*Math.PI*2.6)*3;
 return P};
window.poseAt3=L;
})();
