(()=>{const {track,bez,EZ}=FA;const cl=x=>Math.max(0,Math.min(1,x)),lerp=(a,b,t)=>a+(b-a)*t;
// Scena 2 (profilo): cammina 5 passi verso il fuoco, si ferma, si accovaccia, strofina le mani, esulta
const X0=-356,DX=616,NC=2.5,TW=2.8;
const wf=lt=>bez([.32,0,.5,1],cl(lt/TW));
const WA=lt=>track([[0,.4,'io'],[.3,1,'hold'],[2.6,1,'io'],[2.95,0]],lt);
window.XD=lt=>X0+DX*wf(lt);
const cyc=lt=>NC*wf(lt);
const fire=lt=>cl((lt-2.9)/.55);
const eo=u=>1-Math.pow(1-u,2.2),sm=u=>u*u*(3-2*u);
// camminata a piedi PIANTATI: traiettoria della caviglia nel sistema del bacino + IK a due ossa (coscia, stinco)
const LSTEP=237,HH=660;   // lunghezza passo e altezza anca-caviglia, in unita' pezzo
const dist=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1]);
const getL=()=>{const M=R3.M;return [dist(M.thigh.top,M.thigh.bot),dist(M.shinNf.top,M.shinNf.bot)]};
const ang=(x,y)=>Math.atan2(-x,y)*180/Math.PI,uv=p=>[-Math.sin(p*Math.PI/180),Math.cos(p*Math.PI/180)];
const ik=(ax,ay)=>{const [L1,L2]=getL();let D=Math.hypot(ax,ay);D=Math.min(D,L1+L2-1);const fd=ang(ax,ay);
 const be=Math.acos(Math.max(-1,Math.min(1,(L1*L1+D*D-L2*L2)/(2*L1*D))))*180/Math.PI;const f1=fd-be;
 const u=uv(f1),kx=u[0]*L1,ky=u[1]*L1;const f2=ang(ax-kx,ay-ky);return {t:f1,k:f2}};
const K1=1;
const legPose=(ph,sd,cbob,wa)=>{ph=((ph%1)+1)%1;let x,lift=0,up=0,f=0;
 if(ph<.5){const u=ph/.5;x=LSTEP/2-LSTEP*u;f=ph<.07?-14*(1-ph/.07):(ph>.38?38*sm((ph-.38)/.12):0);lift=105*Math.sin(Math.max(0,f)*Math.PI/180)}
 else{const u=(ph-.5)/.5;x=-LSTEP/2+LSTEP*(3*u*u-2*u*u*u)-LSTEP*u*(2*u-1)*(u-1)*K1;f=38*(1-sm(Math.min(1,u*1.6)))-14*sm(Math.max(0,(u-.7)/.3));lift=105*Math.sin(Math.max(0,f)*Math.PI/180)*(1-sm(Math.min(1,u*2)))+110*Math.pow(Math.sin(Math.PI*Math.pow(u,.85)),1.2)}
 f*=wa;lift*=wa;const g=ik(x,HH-cbob-lift);return {t:g.t,k:g.k,up,f,arm:(sd=='N'?24:20)*Math.cos(2*Math.PI*ph),arm2:(sd=='N'?24:20)*Math.cos(2*Math.PI*(ph-.11))}};
const L=lt=>{const w=cl((lt-2.45)/.5),wk=1-w;const c=cyc(lt),wa=WA(lt),cb=14*wa*(.5+.5*Math.cos(4*Math.PI*(c-.07))),n=legPose(c,'N',cb,wa),f=legPose(c+.5,'F',cb,wa);
 const P={tN:n.t*wk,kN:n.k*wk,fN:n.f*wk,tF:f.t*wk,kF:f.k*wk,fF:f.f*wk,
  aN:n.arm*wk*wa,eN:(n.arm2*wa*1.25-12)*wk,aF:-n.arm*wk*wa*.85,eF:(-n.arm2*wa*1.1-12)*wk,spine:(6+1.5*Math.sin(4*Math.PI*c))*wk*wa,pelRot:3*Math.sin(2*Math.PI*c)*wk*wa,sq:0,headRot:0,hdx:0,hdy:-6.5*Math.cos(4*Math.PI*c)*wa*wk};
 const cr=track([[2.95,0,'io'],[3.45,1,'out'],[6,1]],lt);
 const rub=lt>3.85&&lt<4.7?Math.sin((lt-3.85)*2*Math.PI*3.4)*cl((lt-3.85)*6)*cl((4.7-lt)*6):0;
 const happy=track([[4.6,0,'io'],[4.9,1,'out'],[5.8,.2,'io']],lt);
 const arms=track([[3.2,0,'io'],[3.75,1,'out'],[6,1]],lt);
 const C={tN:-70,kN:30,tF:-66,kF:26,spine:26,hdy:0};
 P.tN=lerp(P.tN,C.tN,cr);P.kN=lerp(P.kN,C.kN,cr);P.tF=lerp(P.tF,C.tF,cr);P.kF=lerp(P.kF,C.kF,cr);P.fN=lerp(P.fN,0,cr);P.fF=lerp(P.fF,0,cr);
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
