// Pupazzo di PROFILO (rivolto a destra) dalla scheda B: FK con ginocchio, gomito, colonna. Angoli: gradi orari da "giu'".
const R3=(()=>{const M=window.RIG3META;
const mul=(A,B)=>[A[0]*B[0]+A[2]*B[1],A[1]*B[0]+A[3]*B[1],A[0]*B[2]+A[2]*B[3],A[1]*B[2]+A[3]*B[3],A[0]*B[4]+A[2]*B[5]+A[4],A[1]*B[4]+A[3]*B[5]+A[5]];
const T=(x,y)=>[1,0,0,1,x,y],Rot=d=>{const a=d*Math.PI/180,c=Math.cos(a),s=Math.sin(a);return [c,s,-s,c,0,0]},S=(sx,sy)=>[sx,0,0,sy,0,0];
const restAng=k=>{const m=M[k];return Math.atan2(-(m.bot[0]-m.top[0]),m.bot[1]-m.top[1])*180/Math.PI};
const PEL={waist:[112,22],hip:[100,96]};            // coordinate nel pezzo bacino
const CHE={waist:[150,372],neck:[112,40],sh:[132,128]}; // nel pezzo torace
const HEAD={neck:[96,292]};                          // nel pezzo testa
const pt=(W,p)=>[W[0]*p[0]+W[2]*p[1]+W[4],W[1]*p[0]+W[3]*p[1]+W[5]];
function layout(p,o){const s=o.scale;
 const build=dy=>{const L=[];
  const WP=mul(T(o.x,dy),mul(S(s,s),mul(Rot(p.pelRot||0),T(-PEL.waist[0],-PEL.waist[1]))));
  L.push({img:'pelvis',M:WP,z:20});
  const WC=mul(WP,mul(T(PEL.waist[0],PEL.waist[1]),mul(Rot(p.spine||0),mul(S(1-(p.sq||0)*.3,1+(p.sq||0)),T(-CHE.waist[0],-CHE.waist[1])))));
  L.push({img:'chest',M:WC,z:22});
  L.push({img:'head',M:mul(WC,mul(T(CHE.neck[0]+(p.hdx||0),CHE.neck[1]+(p.hdy||0)),mul(Rot(p.headRot||0),T(-HEAD.neck[0],-HEAD.neck[1])))),z:30});
  const joint=(W,att,key,ang,z,parent)=>{const m=M[key];const W2=mul(W,mul(T(att[0],att[1]),mul(Rot(ang-restAng(key)-(parent?parent.ang-parent.ra:0)),T(-m.top[0],-m.top[1]))));L.push({img:key,M:W2,z});return W2};
  const res={};
  for(const sd of ['N','F']){const near=sd=='N';
   // braccio
   const ua=p['a'+sd]??0,fa=p['e'+sd]??ua;
   const WU=joint(WC,CHE.sh,'upper'+sd,ua,near?34:8);
   const ub=M['upper'+sd].bot,fk='fore'+sd;
   const WF=mul(WU,mul(T(ub[0],ub[1]),mul(Rot((fa-restAng(fk))-(ua-restAng('upper'+sd))),T(-M[fk].top[0],-M[fk].top[1]))));L.push({img:fk,M:WF,z:near?36:9});
   // gamba: coscia -> stinco (senza scarpa) -> scarpa con caviglia propria (angolo piede f, libero)
   const ta=p['t'+sd]??0,ka=p['k'+sd]??ta,sk='legS'+sd,shoe='shoe'+sd,ftA=p['f'+sd]??0;
   const WT=joint(WP,PEL.hip,'thigh',ta,near?24:12);L[L.length-1].far=!near;
   const kb=M.thigh.bot,hp=PEL.hip,L1=Math.hypot(M.thigh.bot[0]-M.thigh.top[0],M.thigh.bot[1]-M.thigh.top[1]),L2=Math.hypot(M[sk].bot[0]-M[sk].top[0],M[sk].bot[1]-M[sk].top[1]);
   const uvv=a=>[-Math.sin(a*Math.PI/180),Math.cos(a*Math.PI/180)];
   const WS=mul(WT,mul(T(kb[0],kb[1]),mul(Rot((ka-restAng(sk))-(ta-restAng('thigh'))),T(-M[sk].top[0],-M[sk].top[1]))));L.push({img:sk,M:WS,z:near?26:13});
   const k1=uvv(ta),a1=uvv(ka),ank=[hp[0]+k1[0]*L1+a1[0]*L2,hp[1]+k1[1]*L1+a1[1]*L2];
   const WSh=mul(WP,mul(T(ank[0],ank[1]),mul(Rot(ftA),T(-M[shoe].top[0],-M[shoe].top[1]))));L.push({img:shoe,M:WSh,z:near?27:14});
   res['sole'+sd]=pt(WSh,[M[shoe].w*.55,M[shoe].h-8]);
  }
  return {L,res}};
 let r=build(0);const low=Math.max(r.res.soleN[1],r.res.soleF[1]);const dy=o.ground-low-(p.air||0);r=build(dy);r.L.sort((a,b)=>a.z-b.z);r.dy=dy;return r}
return {layout,M,restAng};
})();
