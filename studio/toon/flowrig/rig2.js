// Pupazzo cut-out v2 dai pezzi di Flow: bacino, torace (vita), collo/testa, braccia con gomito, gambe con ginocchio. FK + piedi a terra automatici.
const R2=(()=>{
const M=window.RIG2META; // rig2.json
const mul=(A,B)=>[A[0]*B[0]+A[2]*B[1],A[1]*B[0]+A[3]*B[1],A[0]*B[2]+A[2]*B[3],A[1]*B[2]+A[3]*B[3],A[0]*B[4]+A[2]*B[5]+A[4],A[1]*B[4]+A[3]*B[5]+A[5]];
const T=(x,y)=>[1,0,0,1,x,y],Rot=d=>{const a=d*Math.PI/180,c=Math.cos(a),s=Math.sin(a);return [c,s,-s,c,0,0]},S=(sx,sy)=>[sx,0,0,sy,0,0];
const restAng=k=>{const m=M[k];return Math.atan2(-(m.bot[0]-m.top[0]),m.bot[1]-m.top[1])*180/Math.PI};
const len=k=>{const m=M[k];return Math.hypot(m.bot[0]-m.top[0],m.bot[1]-m.top[1])};
const PEL={w:265,h:230,waist:[132,92],hipL:[70,150],hipR:[196,150]};
const CHE={w:281,h:365,waist:[140,330],neck:[140,60],shL:[28,100],shR:[253,100]};
const HEAD={w:270,h:349,neck:[135,325]};
function layout(p,o){ // p: pose; o:{scale,x,ground}
 const s=o.scale,out=[];
 const base=(dy)=>mul(T(o.x,dy),mul(S(s,s),mul(Rot(p.pelRot||0),T(-PEL.waist[0],-PEL.waist[1]))));
 const build=(dy)=>{const L=[];
  const WP=base(dy); // coordinate bacino -> mondo
  L.push({img:'pelvis',M:WP,z:5});
  // torace attorno alla vita (colonna): rotazione + schiacciamento
  const WC=mul(WP,mul(T(PEL.waist[0],PEL.waist[1]),mul(Rot(p.spine||0),mul(S(1+(p.sq||0)*-.35,1+(p.sq||0)),T(-CHE.waist[0],-CHE.waist[1])))));
  L.push({img:'chest',M:WC,z:32});L.push({img:'chestcollar',M:WC,z:40});
  L.push({img:p.face||'head',M:mul(WC,mul(T(CHE.neck[0]+(p.hdx||0),CHE.neck[1]+(p.hdy||0)),mul(Rot(p.headRot||0),T(-HEAD.neck[0],-HEAD.neck[1])))),z:36,face:1});
  const limb=(parentW,att,key,ang,z,parentAbs)=>{const m=M[key],ra=restAng(key);const W=mul(parentW,mul(T(att[0],att[1]),mul(Rot(ang-ra-(parentAbs?parentAbs.ang-parentAbs.ra:0)),T(-m.top[0],-m.top[1]))));L.push({img:key,M:W,z});return W};
  const pt=(W,pt)=>[W[0]*pt[0]+W[2]*pt[1]+W[4],W[1]*pt[0]+W[3]*pt[1]+W[5]];
  const res={};
  for(const sd of ['L','R']){
   // braccio: upper -> fore (angoli assoluti nel sistema del torace)
   const shS=sd=='L'?CHE.shL:CHE.shR,front=p.front?1:0;
   const uk='upper'+sd,fk='fore'+sd,au=p['u'+sd]??8,af=p['f'+sd]??10;
   const WU=limb(WC,shS,uk,au,22);
   const ep=M[uk].bot; const WF=mul(WU,mul(T(ep[0],ep[1]),mul(Rot((af-restAng(fk))-(au-restAng(uk))),T(-M[fk].top[0],-M[fk].top[1]))));
   const dh=p.dh!==0,sk2=dh?'sleeve'+sd+'c':'sleeve'+sd,hk=dh?(sd=='R'?'handRb3':'handRb2'):'hand'+sd,zf=front?48:16;
   L.push({img:sk2,M:WF,z:zf});
   const wr=M[sk2].wrist,hr=p['h'+sd]||0;
   const WH=mul(WF,mul(T(wr[0],wr[1]),mul(Rot(hr),T(-M[hk].top[0],-M[hk].top[1]))));
   L.push({img:hk,M:WH,z:dh?zf+1:zf-1});
   // gamba: coscia -> stinco (angoli assoluti nel sistema del bacino)
   const hp=sd=='L'?PEL.hipL:PEL.hipR,tk='thigh'+(sd=='L'?'R':'L'),sk='shin'+(sd=='L'?'R':'L'),at=p['t'+sd]??3,as=p['s'+sd]??3;
   const WT=limb(WP,hp,tk,at,10);
   const kp=M[tk].bot; const WS=mul(WT,mul(T(kp[0],kp[1]),mul(Rot((as-restAng(sk))-(at-restAng(tk))),T(-M[sk].top[0],-M[sk].top[1]))));
   L.push({img:sk,M:WS,z:11});
   // suola: punto in basso del pezzo stinco (centro-piede)
   const sole=pt(WS,[M[sk].w*.5,M[sk].h-6]);res['sole'+sd]=sole;
  }
  return {L,res}};
 // piedi a terra: calcola dy in modo che il piede piu basso tocchi terra; air solleva
 let r=build(0);let low=Math.max(r.res.soleL[1],r.res.soleR[1]);
 const dy=o.ground-low-(p.air||0);r=build(dy);r.L.sort((a,b)=>a.z-b.z);r.dy=dy;r.low=low+dy;return r}
return {layout,M,restAng,len};
})();
