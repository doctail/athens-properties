/* ===== TOON BASE – engine.js =====
   Generic core: math/easing, ink+cel drawing, IK rig solve, near-critical springs, camera, keyframe tracks,
   JSON story interpreter (scenes, wipes, captions word-by-word, badge, progress bar, exact loop).
   No story content here. Deterministic: window.setT(t). */
let W=1080,H=1920,D=30,CY=830;
const INK='#2a1a10';
const C={skin:'#f7c69c',skin2:'#e29a70',blush:'#f0806e',nose:'#f2875f',nose2:'#d4603c',hood:'#f2b52e',hood2:'#cf8a16',hood3:'#b87510',
 jean:'#4b74b8',jean2:'#30528f',hair:'#6f3d1b',hair2:'#4b2611',beard:'#7e4723',beard2:'#5e3218',shoe:'#fbf7ee',shoe2:'#d8cfbf',
 bone:'#f6ebcf',bone2:'#d9c393',burn:'#4a3d3a',burn2:'#2c2322',fur:'#9a5f3c',fur2:'#6f3f25',tusk:'#fbf1d8',tusk2:'#dcc79a'};
/* ---------- math ---------- */
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k,R=Math.PI/180;
const eio=k=>{k=cl(k);return k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2};
const sio=k=>{k=cl(k);return -(Math.cos(Math.PI*k)-1)/2};
const eo=k=>{k=cl(k);return 1-Math.pow(1-k,3)};
const ei=k=>{k=cl(k);return k*k*k};
const back=k=>{k=cl(k);const c=2.2,c3=c+1;return 1+c3*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const elas=k=>{k=cl(k);if(k===0||k===1)return k;return Math.pow(2,-9*k)*Math.sin((k*9-.75)*2.094)+1};
function kf(t,K,fd=eio){if(t<=K[0][0])return K[0][1];for(let i=1;i<K.length;i++){if(t<=K[i][0]){const a=K[i-1],b=K[i];return lerp(a[1],b[1],(b[2]||fd)((t-a[0])/(b[0]-a[0])))}}return K[K.length-1][1]}
const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const nz=x=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return lerp(hash(i),hash(i+1),u)*2-1};
const fx=v=>Math.round(v*10)/10;
let BOIL=0,UID=0;const uid=()=>'k'+(UID++);
/* ---------- path helpers ---------- */
function smooth(P,closed=true){const n=P.length;let d=`M${fx(P[0][0])} ${fx(P[0][1])}`;const g=i=>closed?P[(i+n)%n]:P[cl(i,0,n-1)];
 for(let i=0;i<(closed?n:n-1);i++){const p0=g(i-1),p1=g(i),p2=g(i+1),p3=g(i+2);
  d+=`C${fx(p1[0]+(p2[0]-p0[0])/6)} ${fx(p1[1]+(p2[1]-p0[1])/6)} ${fx(p2[0]-(p3[0]-p1[0])/6)} ${fx(p2[1]-(p3[1]-p1[1])/6)} ${fx(p2[0])} ${fx(p2[1])}`}
 return d+(closed?'Z':'')}
function wob(P,a=1.4,sd=0){return P.map((p,i)=>[p[0]+(hash(i*3.1+sd+BOIL*1.7)-.5)*2*a,p[1]+(hash(i*5.7+sd*1.3+BOIL*2.3)-.5)*2*a])}
function ell(cx,cy,rx,ry,n=12,irr=0,sd=0,a0=0){const P=[];for(let i=0;i<n;i++){const a=a0+i/n*Math.PI*2,r=1+irr*(hash(i*9.1+sd)-.5);P.push([cx+Math.cos(a)*rx*r,cy+Math.sin(a)*ry*r])}return P}
function crPt(p0,p1,p2,p3,u){const u2=u*u,u3=u2*u;return [0,1].map(j=>.5*((2*p1[j])+(-p0[j]+p2[j])*u+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*u2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*u3))}
function tube(P,Wd,n=7){const S=[],U=[],m=P.length,g=i=>P[cl(i,0,m-1)];
 for(let i=0;i<m-1;i++)for(let k=0;k<n;k++){S.push(crPt(g(i-1),g(i),g(i+1),g(i+2),k/n));U.push(i+k/n)}S.push(P[m-1]);U.push(m-1);
 const wAt=u=>{const i=Math.min(Math.floor(u),m-2);return lerp(Wd[i],Wd[i+1],u-i)/2};const L=[],Rr=[];
 for(let i=0;i<S.length;i++){const a=S[Math.max(0,i-1)],b=S[Math.min(S.length-1,i+1)];let dx=b[0]-a[0],dy=b[1]-a[1];const l=Math.hypot(dx,dy)||1;dx/=l;dy/=l;const w=wAt(U[i]);
  L.push([S[i][0]-dy*w,S[i][1]+dx*w]);Rr.push([S[i][0]+dy*w,S[i][1]-dx*w])}
 const cap=(c,dx,dy,w)=>[[c[0]+dx*w*.72+(-dy)*w*.72,c[1]+dy*w*.72+dx*w*.72],[c[0]+dx*w*1.0,c[1]+dy*w*1.0],[c[0]+dx*w*.72+dy*w*.72,c[1]+dy*w*.72-dx*w*.72]];
 const e=S.length-1;let dx=S[e][0]-S[e-1][0],dy=S[e][1]-S[e-1][1],l=Math.hypot(dx,dy)||1;const ce=cap(S[e],dx/l,dy/l,wAt(U[e]));
 dx=S[0][0]-S[1][0];dy=S[0][1]-S[1][1];l=Math.hypot(dx,dy)||1;const cs=cap(S[0],dx/l,dy/l,wAt(0));
 return smooth(wob([...L,...ce,...Rr.reverse(),...cs],.8,P[0][0]))}
/* cel shaded ink shape: hand-drawn weight (thicker lower-right), 2-tone, soft highlight */
function cel(d,base,shade,o={}){const w=o.w??7,id=uid(),off=o.off||[-13,-11];let s='';
 if(w>0)s+=`<path d="${d}" fill="${o.ink||INK}" stroke="${o.ink||INK}" stroke-width="${w+1.5}" stroke-linejoin="round" transform="translate(${o.wx??2.4},${o.wy??3.2})"/>`;
 s+=`<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${shade}"/><path d="${d}" fill="${base}" transform="translate(${off[0]},${off[1]})"/>`;
 if(o.hi)s+=`<ellipse cx="${o.hi[0]}" cy="${o.hi[1]}" rx="${o.hi[2]}" ry="${o.hi[3]}" fill="url(#hl)" opacity="${o.hio??.75}"/>`;
 if(o.inner)s+=o.inner;
 s+=`</g>`;if(w>0)s+=`<path d="${d}" fill="none" stroke="${o.ink||INK}" stroke-width="${w}" stroke-linejoin="round"/>`;return s}
const line=(d,w=6,c=INK,op=1)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${op}"/>`;
/* ---------- defs ---------- */
const DEFS=`<defs>
<radialGradient id="hl"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="skyDay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fb9e6"/><stop offset=".45" stop-color="#b9dcf2"/><stop offset=".8" stop-color="#f6ead6"/><stop offset="1" stop-color="#fde6c4"/></linearGradient>
<linearGradient id="skyDusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c2f66"/><stop offset=".45" stop-color="#7d4f8c"/><stop offset=".8" stop-color="#ee8d6a"/><stop offset="1" stop-color="#ffc58a"/></linearGradient>
<linearGradient id="snowDay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#e8f2fb"/><stop offset="1" stop-color="#bcd3ea"/></linearGradient>
<linearGradient id="snowDusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f8dccd"/><stop offset=".5" stop-color="#c7a7c4"/><stop offset="1" stop-color="#7a6c9e"/></linearGradient>
<linearGradient id="mtnFar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9c3e3"/><stop offset="1" stop-color="#d7e5f2"/></linearGradient>
<linearGradient id="mtnMid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fa0cc"/><stop offset="1" stop-color="#b8cde6"/></linearGradient>
<linearGradient id="mtnDusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a4f8e"/><stop offset="1" stop-color="#9a74a2"/></linearGradient>
<linearGradient id="mtnDusk2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3e3a74"/><stop offset="1" stop-color="#6c5a8f"/></linearGradient>
<radialGradient id="sun"><stop offset="0" stop-color="#fffbe6"/><stop offset=".25" stop-color="#fff2bf" stop-opacity=".85"/><stop offset="1" stop-color="#ffe6a8" stop-opacity="0"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffd27a" stop-opacity=".95"/><stop offset=".35" stop-color="#ff9a3c" stop-opacity=".45"/><stop offset="1" stop-color="#ff7a2a" stop-opacity="0"/></radialGradient>
<radialGradient id="flake"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<radialGradient id="ember"><stop offset="0" stop-color="#fff3b0"/><stop offset=".4" stop-color="#ffab3d"/><stop offset="1" stop-color="#ff5a1f" stop-opacity="0"/></radialGradient>
<linearGradient id="hutG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a5714a"/><stop offset="1" stop-color="#6e4630"/></linearGradient>
<radialGradient id="door"><stop offset="0" stop-color="#ffb24a"/><stop offset=".6" stop-color="#a24a1c"/><stop offset="1" stop-color="#3a1d12"/></radialGradient>
<radialGradient id="ash"><stop offset="0" stop-color="#5a4a47"/><stop offset="1" stop-color="#2d2422"/></radialGradient>
<radialGradient id="macroBg"><stop offset="0" stop-color="#6b5550"/><stop offset=".7" stop-color="#3a2d2b"/><stop offset="1" stop-color="#211918"/></radialGradient>
</defs>`;
/* ================= ANIMATION CORE ================= */
const TAU=Math.PI*2,Wn=n=>TAU*n/D;              /* integer cycles over the 30 s loop => seamless */
const osc=(t,n,ph=0)=>Math.sin(t*Wn(n)+ph);
function bez(x1,y1,x2,y2){return k=>{k=cl(k);if(k<=0||k>=1)return k;let a=0,b=1,u=k;for(let i=0;i<22;i++){u=(a+b)/2;const x=3*x1*u*(1-u)*(1-u)+3*x2*u*u*(1-u)+u*u*u;if(x<k)a=u;else b=u}
 return 3*y1*u*(1-u)*(1-u)+3*y2*u*u*(1-u)+u*u*u}}
const EZ={snap:bez(.7,0,.2,1),over:bez(.3,0,.2,1.32),big:bez(.34,0,.15,1.6),out:bez(.1,.65,.3,1),inout:bez(.6,0,.35,1),soft:bez(.45,0,.55,1),ant:bez(.45,-.35,.35,1.25),in:bez(.6,0,.9,.6)};
/* anticipation -> fast action -> overshoot -> settle, 0..1 */
function AOS(k){k=cl(k);if(k<.22)return -.1*sio(k/.22);if(k<.55)return lerp(-.1,1.09,EZ.snap((k-.22)/.33));const u=(k-.55)/.45;return 1+.09*Math.cos(u*Math.PI*1.5)*(1-u)}
const kv=(t,K,fd)=>kf(t,K,fd||EZ.inout);
const kp=(t,K)=>[kf(t,K.map(q=>[q[0],q[1][0],q[2]||EZ.inout])),kf(t,K.map(q=>[q[0],q[1][1],q[2]||EZ.inout]))];
function blinkAt(t){t=((t%D)+D)%D;const k=Math.floor(t/2.9),tb=k*2.9+.4+hash(k*7.3)*1.7,d=t-tb;return d>0&&d<.16?Math.sin(d/.16*Math.PI):0}
function decay(u,f=3,d=5){return u<0?0:Math.sin(u*Math.PI*2*f)*Math.exp(-u*d)}
/* ---------- two-bone IK with pole target ---------- */
/* v6 limb: upper + lower segment drawn as ONE inked shape (no seam, no bulge): ink under both, fills on top */
function limb(P0,P1,P2,w0,w1,w2,base,shade,o={}){const w=o.w??7,ds=[tube([P0,P1],[w0,w1],5),tube([P1,P2],[w1,w2],5),smooth(ell(P1[0],P1[1],w1/2,w1/2,12))],off=o.off||[-12,-8];let s='';
 for(const d of ds)s+=`<path d="${d}" fill="${INK}" stroke="${INK}" stroke-width="${w+1.5}" stroke-linejoin="round" transform="translate(2.4,3.2)"/>`;
 for(const d of ds)s+=`<path d="${d}" fill="${INK}" stroke="${INK}" stroke-width="${w*2}" stroke-linejoin="round"/>`;
 for(const d of ds){const id=uid();s+=`<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${shade}"/><path d="${d}" fill="${base}" transform="translate(${off[0]},${off[1]})"/></g>`}
 return s}
/* v6 two-bone IK with JOINT LIMITS: flex 0..148 deg (target clamped between min fold and 99.5% reach, bones never
   stretch), bend side given by a continuous 'bend' in [-1,1] (sign = side, |bend|<1 straightens the joint smoothly,
   so a side change always passes through a straight limb: no flips). Without bend, the old pole rule (legs). */
const FLEXMAX=148;
function ik2(S,T,l1,l2,pole,bend){const dx=T[0]-S[0],dy=T[1]-S[1],d=Math.hypot(dx,dy)||1e-3,ux=dx/d,uy=dy/d;
 const dmin=Math.sqrt(l1*l1+l2*l2-2*l1*l2*Math.cos((180-FLEXMAX)*R)),dmax=(l1+l2)*.995,dc=cl(d,dmin,dmax);
 const sg=bend!=null?cl(bend,-1,1):(((pole[0]-S[0])*uy-(pole[1]-S[1])*ux)<0?1:-1);
 const a=Math.acos(cl((l1*l1+dc*dc-l2*l2)/(2*l1*dc),-1,1))*sg;
 const e=[S[0]+(ux*Math.cos(a)-uy*Math.sin(a))*l1,S[1]+(ux*Math.sin(a)+uy*Math.cos(a))*l1];let w=[S[0]+ux*dc,S[1]+uy*dc];
 if(Math.abs(sg)<.999){const ex=w[0]-e[0],ey=w[1]-e[1],el=Math.hypot(ex,ey)||1;w=[e[0]+ex/el*l2,e[1]+ey/el*l2]}
 return {e,w,ang:Math.atan2(-(w[0]-e[0]),w[1]-e[1])/R,over:d-dmax,under:dmin-d}}
/* ---------- skeleton solve: body frame (torso) -> root frame (ground) -> world ---------- */
const PIV=-335;
function solve(p){const lean=(p.lean||0)*R,px=p.px||0,py=p.py||0,co=Math.cos(lean),si=Math.sin(lean),t=p.t||0;
 const B2R=(x,y)=>{const dy=y-PIV;return [px+x*co-dy*si,py+PIV+x*si+dy*co]};
 const R2B=(x,y)=>{const dx=x-px,dy=y-py-PIV;return [dx*co+dy*si,-dx*si+dy*co+PIV]};
 const S=p.s||1,sq=p.sq||0,sx=(1+sq*.6)*(p.fl||1)*S,sy=(1-sq)*S,sh=p.shiv||0;
 const jx=sh*(Math.sin(t*Wn(331))*5.5+Math.sin(t*Wn(213))*3.5),jy=sh*Math.sin(t*Wn(271))*2.6,ox=p.x+jx*S,oy=p.y+jy*S;
 const R2W=(x,y)=>[ox+x*sx,oy+y*sy],W2R=(x,y)=>[(x-ox)/sx,(y-oy)/sy];
 const J={B2R,R2B,R2W,W2R,B2W:(x,y)=>R2W(...B2R(x,y)),W2B:(x,y)=>R2B(...W2R(x,y)),ox,oy,sx,sy,lean:p.lean||0,arms:{},legs:{}};
 const shr=p.shrug||0;
 [-1,1].forEach(side=>{const k=side<0?'L':'R',T=p['h'+k]||[side*150,-312],Sh=[side*124,-612-shr*38];
  const up=cl((Sh[1]-40-T[1])/260);Sh[1]-=16*up;Sh[0]+=side*5*up;   /* clavicle: shoulder rises a little when the hand goes up */
  /* anatomical elbow side, automatic and continuous: the elbow always points outward/down from the shoulder->hand
     line; only when the hand points ~45 deg down-out (where both sides meet) the arm straightens instead of flipping */
  const ux=T[0]-Sh[0],uy=T[1]-Sh[1],ul=Math.hypot(ux,uy)||1,auto=Math.tanh(4*(ux-side*uy)/ul/Math.SQRT2);
  J.arms[k]={S:Sh,...ik2(Sh,T,168,156,null,p['bend'+k]??auto)}});
 [-1,1].forEach(side=>{const k=side<0?'L':'R',H=B2R(side*56,PIV),kd=p['k'+k]??side;let A=p['f'+k]||[side*66,-46];{const dx=A[0]-H[0],dy=A[1]-H[1],d=Math.hypot(dx,dy),m=(156+152)*.995;if(d>m)A=[H[0]+dx*m/d,H[1]+dy*m/d]}
  J.legs[k]={H,A,...ik2(H,A,156,152,[(H[0]+A[0])/2+kd*400,(H[1]+A[1])/2-30])}});
 return J}
/* point in a wrist frame (lx,ly; +y along fingers) -> body frame */
function wristPt(J,k,lx,ly){const G=J.arms[k],a=G.ang*R;return [G.w[0]+lx*Math.cos(a)-ly*Math.sin(a),G.w[1]+lx*Math.sin(a)+ly*Math.cos(a)]}
/* svg held in the fist, with a fixed WORLD angle */
function grip(J,k,deg,inner,along=40){return `<g transform="translate(0,${along}) rotate(${fx(deg-J.arms[k].ang-J.lean)})">${inner}</g>`}
/* ---------- follow-through: damped springs integrated deterministically from scene start ---------- */
/* v5: [0],[1] drive the HAIR only: k=400,c=32 -> zeta .8, ~1.5% overshoot, settles in ~0.25 s */
const SPR=[[400,32],[400,32],[90,6],[210,9],[120,7]];
function drivers(p){const lx=p.x/p.s,l=(p.lean||0)*R;return [lx+(p.px||0)+495*Math.sin(l)+(p.tilt||0)*2.4+(p.turn||0)*40,(p.py||0)+(p.hbob||0)+(p.sq||0)*300,lx+(p.px||0)+300*Math.sin(l),(p.py||0)+(p.sq||0)*500,(p.boneA||0)]}
function follow(sc,lt){const dt=1/90,t0=-1.6,n=Math.max(0,Math.floor((lt-t0)/dt));let c=sc._c;
 if(!c||c.n>n){const d=drivers(sc.pose(t0));c={n:0,x:d.slice(),v:d.map(()=>0)}}
 while(c.n<n){c.n++;const d=drivers(sc.pose(t0+c.n*dt));for(let i=0;i<d.length;i++){const [k,dm]=SPR[i];c.v[i]+=(k*(d[i]-c.x[i])-dm*c.v[i])*dt;c.x[i]+=c.v[i]*dt}}
 sc._c=c;const d=drivers(sc.pose(t0+n*dt));const o=c.x.map((x,i)=>x-d[i]);
 return {lag:cl(o[0],-46,46),lagY:cl(o[1],-34,34),hairR:3*Math.tanh(o[0]*.12/3),hairY:2.5*Math.tanh(o[1]*.1/2.5),dsw:cl(o[2]*.55,-28,28),bj:cl(o[3]*.0035,-.06,.06),boneW:cl(o[4],-30,30)}}
function withFollow(sc,lt){const p=sc.pose(lt),f=follow(sc,lt);p.lag=(p.lag||0)+f.lag;p.lagY=f.lagY;p.hairR=f.hairR;p.hairY=f.hairY;p.beardR=f.hairR*.3;p.dsw=(p.dsw||0)+f.dsw;p.bj=f.bj;p.boneW=f.boneW;return p}

function camT(c,pf=1){const z=1+(c.z-1)*pf,cx=540+(c.x-540)*pf,cy=CY+(c.y-CY)*pf;return `translate(540,${CY}) rotate(${fx((c.r||0)*pf)}) scale(${fx(z*1000)/1000}) translate(${fx(-cx)},${fx(-cy)})`}
const Lr=(c,pf,inner)=>`<g transform="${camT(c,pf)}">${inner}</g>`;
const wrap=(v,a,b)=>a+(((v-a)%(b-a))+(b-a))%(b-a);
/* ================= KEYFRAME TRACKS from JSON =================
   track = [[t, value, ease?], ...]; value: number | [x,y] | string (step). ease: name in EZ / eio sio eo ei back lin, or [x1,y1,x2,y2] bezier.
   Default ease = 'inout' (cubic-bezier .6,0,.35,1). A value or field written as "=expr" is a JS expression (lt, t, v = scene vars, plus all globals). */
const EASE_FN={eio,sio,eo,ei,back,elas,lin:k=>cl(k)};
function easeOf(e,def){if(e==null)return def||EZ.inout;if(typeof e=='function')return e;if(Array.isArray(e))return bez(...e);return EZ[e]||EASE_FN[e]||def||EZ.inout}
function K(lt,tr,def){if(!Array.isArray(tr))return tr;if(!tr.length)return 0;const v0=tr[0][1];
 if(typeof v0=='string'){let v=v0;for(const q of tr)if(lt>=q[0])v=q[1];return v}
 if(Array.isArray(v0))return v0.map((_,j)=>kf(lt,tr.map(q=>[q[0],q[1][j],easeOf(q[2],def)])));
 return kf(lt,tr.map(q=>[q[0],q[1],easeOf(q[2],def)]))}
const _EXC={};
function ev(x,lt,t,v){if(typeof x=='string'&&x[0]=='='){const f=_EXC[x]||(_EXC[x]=new Function('lt','t','v','with(v){return ('+x.slice(1)+')}'));return f(lt,t,v||{})}
 if(Array.isArray(x)&&x.length&&Array.isArray(x[0]))return K(lt,x);if(Array.isArray(x))return x.map(q=>ev(q,lt,t,v));return x}
function setPath(p,k,val,add){const m=k.split('.');if(m.length==2){const a=p[m[0]]=(p[m[0]]||[0,0]).slice();a[+m[1]]=add?(a[+m[1]]||0)+val:val;return}
 if(add){const o=p[k];if(Array.isArray(val))p[k]=val.map((q,i)=>((o&&o[i])||0)+q);else p[k]=(o||0)+val}else p[k]=val}
function inWin(lt,w){if(!w)return true;const a=w[0]??-1e9,b=w[1]??1e9,m=w[2]||'()';return (m[0]=='['?lt>=a:lt>a)&&(m[1]==']'?lt<=b:lt<b)}
/* ================= SCENE INTERPRETER ================= */
const ACTIONS={},PROPS={},BACKGROUNDS={},PRESETS={};
function applyOps(p,ops,ctx){for(const op of ops||[]){const lt=ctx.lt;if(!inWin(lt,op.win))continue;
 if(op.set)for(const k in op.set)setPath(p,k,ev(op.set[k],lt,ctx.t,ctx.v),0);
 if(op.keys)for(const k in op.keys)setPath(p,k,ev(op.keys[k],lt,ctx.t,ctx.v),0);
 if(op.add)for(const k in op.add)setPath(p,k,ev(op.add[k],lt,ctx.t,ctx.v),1);
 if(op.mul)for(const k in op.mul)p[k]=(p[k]||0)*ev(op.mul[k],lt,ctx.t,ctx.v);
 if(op.act){const f=ACTIONS[op.act];if(!f)throw new Error('unknown action '+op.act);const r=f(p,lt,op,ctx);if(r)p=r}
 if(op.do)p=applyOps(p,op.do,ctx)}
 return p}
function evalVars(sc,ctx){for(const k in sc.vars||{})ctx.v[k]=ev(sc.vars[k],ctx.lt,ctx.t,ctx.v)}
function makeScene(spec,start){const sc={spec,start,dur:spec.dur};
 sc.pose=function(lt){const t=start+lt,d=spec.dave||{x:540,y:1240,s:.62};const ctx={lt,t,v:{},sc};evalVars(spec,ctx);
  let p=(PRESETS[d.preset||'stand'])(d.x,d.y,d.s,t);p=applyOps(p,spec.do,ctx);
  const ba=spec.boneDriver;if(ba){const h=p['h'+ba.hand]||[0,0];p.boneA=(h[0]+h[1]*(ba.ky??1))*(ba.gain??.3)+(ba.nod?(p.nod||0)*ba.nod:0)}
  p._v=ctx.v;return p};
 sc.cam=function(lt,v){const c=spec.camera||{};const o={x:540,y:CY,z:1,r:0};for(const k of ['x','y','z','r'])if(c[k]!=null)o[k]=ev(c[k],lt,start+lt,v);return o};
 sc.draw=function(lt,t,p){const v=p._v||{};const c=sc.cam(lt,v);const ctx={lt,t,p,v,c,sc};const bg=spec.bg||{type:'day'};
  let g=(BACKGROUNDS[bg.type])(c,t,bg,ctx);const J=solve(p);ctx.J=J;
  for(const L of spec.layers||[])for(const it of L.items)if(it.type=='held'&&inWin(lt,it.when))PROPS.held(it,ctx);
  for(const L of spec.layers||[]){let s='';for(const it of L.items){if(it.type=='held'||!inWin(lt,it.when))continue;const f=PROPS[it.type];if(!f)throw new Error('unknown prop '+it.type);s+=f(it,ctx)}
   g+=L.screen?s:Lr(c,L.pf??1,s)}
  return g};
 return sc}
/* ================= SHORT RUNTIME: captions, badge, bar, wipes, loop ================= */
const Short={story:null,scenes:[],load(story){this.story=story;W=story.w||1080;H=story.h||1920;CY=story.cy||830;let s=0;
  this.scenes=story.scenes.map(sp=>{const sc=makeScene(sp,s);s+=sp.dur;return sc});D=s;
  const b=document.getElementById('badge');if(b){b.textContent=story.badge||'';b.style.display=story.badge?'':'none'}
  setT(0)}};
function renderScene(i,lt,t){const sc=Short.scenes[i];const p=withFollow(sc,lt);p.t=t;return sc.draw(lt,t,p)}
window.setT=function(t){const S=Short.scenes;t=cl(t,0,D-1e-3);UID=0;BOIL=Math.floor(t*8)%240;let i=0;while(i<S.length-1&&t>=S[i].start+S[i].dur)i++;
 const sc=S[i],lt=t-sc.start,TL=(Short.story.transition||{}).dur??.45,last=i==S.length-1;
 let h=DEFS+`<g>${renderScene(i,lt,t)}</g>`;
 if(!last&&lt>sc.dur-TL){const k=eio((lt-(sc.dur-TL))/TL),id=uid(),[cx,cy]=sc.spec.wipe||[540,960];const r=k*1500;
  h+=`<clipPath id="${id}"><circle cx="${cx}" cy="${cy}" r="${fx(r)}"/></clipPath><g clip-path="url(#${id})">${renderScene(i+1,lt-sc.dur,t)}</g><circle cx="${cx}" cy="${cy}" r="${fx(r)}" fill="none" stroke="${INK}" stroke-width="22"/><circle cx="${cx}" cy="${cy}" r="${fx(r)}" fill="none" stroke="#ffd23c" stroke-width="10"/>`}
 document.getElementById('s').innerHTML=h;
 const capT=sc.spec.caption||'',words=capT?capT.split(' '):[],fsz=capT.length>30?84:96,out=!last?cl((sc.dur-TL+.12-lt)/.12):cl((sc.dur-.06-lt)/.3);
 document.getElementById('cap').innerHTML=words.map((w,k)=>{const st=.12+k*.13,a=back((lt-st)/.38),o=cl((lt-st)/.1)*out,wig=Math.sin((lt-st)*14)*Math.exp(-(lt-st)*5)*(lt>st?1:0);
  return `<span style="font-size:${fsz}px;opacity:${fx(o*100)/100};transform:translateY(${fx((1-cl(a))*60)}px) scale(${fx(lerp(.4,1,a)*1000)/1000},${fx(lerp(.4,1,a)*(1+wig*.08)*1000)/1000}) rotate(${fx(wig*-4)}deg)">${w}</span>`}).join('');
 document.getElementById('bar').style.width=(t/D*1012)+'px'};
/* ================= ANATOMY CHECK (v6) =================
   window.anatReport(fps) scans the whole loop and logs frames with: elbow bent backwards (must point outward/down
   relative to the shoulder->wrist line), arm/leg target out of reach (>0.3% beyond length = limb would stretch or hand
   miss), bones stretched >3%, arm folded tighter than 40 deg (puffy sleeve), elbow flipping between frames. */
function anatFrame(p,J){const out=[];
 for(const k of ['L','R']){const side=k=='L'?-1:1,G=J.arms[k],S=G.S,T=p['h'+k]||[side*150,-312],E=G.e,Wr=G.w;
  const d=Math.hypot(T[0]-S[0],T[1]-S[1]);if(G.over>1)out.push(`arm${k}:reach+${Math.round(G.over)}`);if(G.under>1)out.push(`arm${k}:fold`);
  const lu=Math.hypot(E[0]-S[0],E[1]-S[1]),lf=Math.hypot(Wr[0]-E[0],Wr[1]-E[1]);if(Math.abs(lu/168-1)>.03||Math.abs(lf/156-1)>.03)out.push(`arm${k}:stretch`);
  const a1=Math.atan2(S[1]-E[1],S[0]-E[0]),a2=Math.atan2(Wr[1]-E[1],Wr[0]-E[0]);let ia=Math.abs(a1-a2)/R;if(ia>180)ia=360-ia;
  const ux=(Wr[0]-S[0]),uy=(Wr[1]-S[1]),ul=Math.hypot(ux,uy)||1;let nx=-uy/ul,ny=ux/ul;if(nx*side+ny<0){nx=-nx;ny=-ny}
  const m=[(S[0]+Wr[0])/2,(S[1]+Wr[1])/2],off=(E[0]-m[0])*nx+(E[1]-m[1])*ny;if(off<-12)out.push(`arm${k}:elbowBack${Math.round(off)}`)}
 for(const k of ['L','R']){const L=J.legs[k],lu=Math.hypot(L.e[0]-L.H[0],L.e[1]-L.H[1]),lf=Math.hypot(L.A[0]-L.e[0],L.A[1]-L.e[1]);
  if(Math.abs(lu/156-1)>.03||Math.abs(lf/152-1)>.03)out.push(`leg${k}:stretch`);const F=p['f'+k]||[0,-46];if(Math.hypot(F[0]-L.w[0],F[1]-L.w[1])>3&&F[1]>-50&&!((p.py||0)<-2))out.push(`leg${k}:footOff`)}
 return out}
window.anatReport=function(fps=24,verbose=0){const rows=[],cnt={};for(let i=0;i<Short.scenes.length;i++){const sc=Short.scenes[i];sc._c=null;let prev=null;
 for(let f=0;f<sc.dur*fps;f++){const lt=f/fps,p=withFollow(sc,lt);p.t=sc.start+lt;const J=solve(p),iss=anatFrame(p,J);
  if(prev)for(const k of ['L','R']){const de=Math.hypot(J.arms[k].e[0]-prev[k].e[0],J.arms[k].e[1]-prev[k].e[1]),dw=Math.hypot(J.arms[k].w[0]-prev[k].w[0],J.arms[k].w[1]-prev[k].w[1]);if(de>40&&de>2.5*dw)iss.push(`arm${k}:elbowJump${Math.round(de)}`)}
  const ft={};for(const k of ['L','R']){const F=p['f'+k]||[0,-46],Aw=J.R2W(...J.legs[k].w);ft[k]={w:Aw,planted:F[1]>-47.5&&!((p.py||0)<-2)&&!p.shiv};
   if(prev&&prev.ft[k].planted&&ft[k].planted&&Math.abs(Aw[0]-prev.ft[k].w[0])>1.5)iss.push(`leg${k}:footSlide${Math.round(Aw[0]-prev.ft[k].w[0])}`)}
  prev={L:{e:J.arms.L.e,w:J.arms.L.w},R:{e:J.arms.R.e,w:J.arms.R.w},ft};
  for(const q of iss){const key=i+':'+q.replace(/[-+\d%]+$/,'');cnt[key]=(cnt[key]||0)+1}if(iss.length)rows.push((sc.start+lt).toFixed(2)+' '+iss.join(' '))}}
 const sum=Object.entries(cnt).map(([k,v])=>k+'='+v).join(' ');console.log('ANAT',rows.length,'frames flagged',sum);if(verbose)console.log(rows.join('\n'));return {n:rows.length,sum,rows}};
