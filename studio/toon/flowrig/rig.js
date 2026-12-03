// Pupazzo cut-out con i PEZZI DI FLOW (raster). FK pura: pose = angoli. Nessuna IK, nessuna deformazione.
const RIG=(()=>{
const P={ // misure dei pezzi in pixel sorgente (da parts.json)
 head:{w:298,h:394,piv:[148,372]},
 torso:{w:357,h:553},
 upL:{w:174,h:303,top:[130,13],bot:[61,289]}, upR:{w:174,h:303,top:[43,13],bot:[112,289]},
 foL:{w:153,h:401,top:[61,18],bot:[87,381]}, foR:{w:154,h:401,top:[91,18],bot:[66,381]},
 lgL:{w:222,h:696,top:[137,32],bot:[93,665]}, lgR:{w:222,h:696,top:[84,32],bot:[128,665]}};
const inset=(a,b,d)=>{const dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy);return [a[0]+dx/L*d,a[1]+dy/L*d]};
const rest=(a,b)=>Math.atan2(-(b[0]-a[0]),b[1]-a[1])*180/Math.PI; // gradi orari dalla verticale in giu (schermo)
for(const k of ['upL','upR']){const p=P[k];p.piv=inset(p.top,p.bot,38);p.elb=inset(p.bot,p.top,38);p.rest=rest(p.top,p.bot)}
for(const k of ['foL','foR']){const p=P[k];p.piv=inset(p.top,p.bot,30);p.rest=rest(p.top,p.bot)}
for(const k of ['lgL','lgR']){const p=P[k];p.piv=inset(p.top,p.bot,40);p.rest=rest(p.top,p.bot)}
const SOCK={upL:[20,142],upR:[337,142],lgL:[120,505],lgR:[238,505],head:[178,76]};
const mul=(A,B)=>[A[0]*B[0]+A[2]*B[1],A[1]*B[0]+A[3]*B[1],A[0]*B[2]+A[2]*B[3],A[1]*B[2]+A[3]*B[3],A[0]*B[4]+A[2]*B[5]+A[4],A[1]*B[4]+A[3]*B[5]+A[5]];
const T=(x,y)=>[1,0,0,1,x,y],R=d=>{const a=d*Math.PI/180,c=Math.cos(a),s=Math.sin(a);return [c,s,-s,c,0,0]},S=(sx,sy)=>[sx,0,0,sy,0,0];
const dir={};
function layout(pose,o){ // restituisce lista pezzi {key,img,M,z}
 const s=o.scale,p=pose;
 // torso: ruota attorno al bacino; squash verticale attorno ai fianchi
 let W=mul(T(o.x+p.dx,o.y+p.dy),mul(S(s,s),mul(T(178,515),mul(R(p.lean),mul(S(1+p.sq*-.4,1+p.sq),T(-178,-515))))));
 const out=[];
 const place=(key,img,parentW,att,pivot,deg,z)=>{const M=mul(parentW,mul(T(att[0],att[1]),mul(R(deg),T(-pivot[0],-pivot[1]))));out.push({key,img,M,z});return M};
 out.push({key:'torso',img:'torso',M:W,z:30});
 // gambe
 // gamba: angolo assoluto phi (orario dalla verticale) => rotazione css = phi - rest
 for(const side of ['L','R']){const k='lg'+side,q=P[k];place(k,k,W,SOCK[k],q.piv,p['hip'+side]-q.rest,10)}
 // braccia: angoli assoluti nello schermo rispetto al torso
 for(const side of ['L','R']){const k='up'+side,q=P[k],ph=p['u'+side];
  const MU=place(k,k,W,SOCK[k],q.piv,ph-q.rest,20);
  const f='fo'+side,qf=P[f],ph2=p['f'+side];
  // punto gomito nel sistema del pezzo upper => forearm usa MU come parent
  place(f,f,MU,q.elb,qf.piv,(ph2-qf.rest)-(ph-q.rest),p.front?40:15);}
 // testa (bobbing + rotazione attorno al collo), indipendente dalle spalle
 const hk=p.face;
 place('head',hk,W,[SOCK.head[0]+p.hdx,SOCK.head[1]+p.hdy],P.head.piv,p.headRot,35);
 return out;
}
return {P,layout,mul,T,R,S};
})();
