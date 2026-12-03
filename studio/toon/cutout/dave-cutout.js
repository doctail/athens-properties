/* =====================================================================
   Dave CUT-OUT puppet (Tappa 1) - stile Rive/Spine/Flash.
   Pezzi vettoriali disegnati a mano, ciascuno con perno fisso, in gerarchia FK.
   I pezzi RUOTANO e basta (nessuna deformazione). Giunti = cerchio coprente
   centrato sul perno (raggio = meta' spessore) + inchiostro "unione" disegnato
   sotto a tutta la catena => giunzione pulita a qualsiasi angolo.
   Testa = quella della v6 (solida, capelli massa unica), portata invariata.

   API:  drawDave(pose, opts) -> stringa SVG (<g>...</g>)
         rig(pose) -> { joints, ground, warnings }   (FK, per debug/oggetti)
         clampPose(pose) -> { pose, warnings }       (limiti anatomici)
         CUTOUT_DEFS, C, INK, bone(), lensProp()
   Coordinate: mondo con y verso il basso, suolo y=0, altezza Dave ~1000 u.
   ===================================================================== */
(function (root) {
'use strict';
const INK = '#2a1a10';
const C = {skin:'#f7c69c',skin2:'#e29a70',blush:'#f0806e',nose:'#f2875f',nose2:'#d4603c',hood:'#f2b52e',hood2:'#cf8a16',hood3:'#b87510',
 jean:'#4b74b8',jean2:'#30528f',hair:'#6f3d1b',hair2:'#4b2611',beard:'#7e4723',beard2:'#5e3218',shoe:'#fbf7ee',shoe2:'#d8cfbf',
 bone:'#f6ebcf',bone2:'#d9c393',burn:'#4a3d3a',burn2:'#2c2322'};
/* far side (3/4 view, limb behind the body): slightly darker */
const CF = {hood:'#dd9f22',hood2:'#b8780f',jean:'#41679f',jean2:'#2a4880',shoe:'#e9e2d3',shoe2:'#c7bca9',skin:'#eab48a',skin2:'#d08a62'};

/* ---------- math (same helpers as v6) ---------- */
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k,R=Math.PI/180;
const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const fx=v=>Math.round(v*10)/10;
const BOIL=0;let UID=0;const uid=()=>'dc'+(UID++);
function smooth(P,closed=true){const n=P.length;let d=`M${fx(P[0][0])} ${fx(P[0][1])}`;const g=i=>closed?P[(i+n)%n]:P[cl(i,0,n-1)];
 for(let i=0;i<(closed?n:n-1);i++){const p0=g(i-1),p1=g(i),p2=g(i+1),p3=g(i+2);
  d+=`C${fx(p1[0]+(p2[0]-p0[0])/6)} ${fx(p1[1]+(p2[1]-p0[1])/6)} ${fx(p2[0]-(p3[0]-p1[0])/6)} ${fx(p2[1]-(p3[1]-p1[1])/6)} ${fx(p2[0])} ${fx(p2[1])}`}
 return d+(closed?'Z':'')}
function wob(P,a=1.4,sd=0){return P.map((p,i)=>[p[0]+(hash(i*3.1+sd+BOIL*1.7)-.5)*2*a,p[1]+(hash(i*5.7+sd*1.3+BOIL*2.3)-.5)*2*a])}
function ell(cx,cy,rx,ry,n=12,irr=0,sd=0,a0=0){const P=[];for(let i=0;i<n;i++){const a=a0+i/n*Math.PI*2,r=1+irr*(hash(i*9.1+sd)-.5);P.push([cx+Math.cos(a)*rx*r,cy+Math.sin(a)*ry*r])}return P}
function cel(d,base,shade,o={}){const w=o.w??7,id=uid(),off=o.off||[-13,-11];let s='';
 if(w>0)s+=`<path d="${d}" fill="${o.ink||INK}" stroke="${o.ink||INK}" stroke-width="${w+1.5}" stroke-linejoin="round" transform="translate(${o.wx??2.4},${o.wy??3.2})"/>`;
 s+=`<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${shade}"/><path d="${d}" fill="${base}" transform="translate(${off[0]},${off[1]})"/>`;
 if(o.hi)s+=`<ellipse cx="${o.hi[0]}" cy="${o.hi[1]}" rx="${o.hi[2]}" ry="${o.hi[3]}" fill="url(#hl)" opacity="${o.hio??.75}"/>`;
 if(o.inner)s+=o.inner;
 s+=`</g>`;if(w>0)s+=`<path d="${d}" fill="none" stroke="${o.ink||INK}" stroke-width="${w}" stroke-linejoin="round"/>`;return s}
const line=(d,w=6,c=INK,op=1)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${op}"/>`;
const CUTOUT_DEFS=`<defs><radialGradient id="hl"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>`;

/* ---------- 2D affine matrices [a,b,c,d,e,f] ---------- */
const mul=(A,B)=>[A[0]*B[0]+A[2]*B[1],A[1]*B[0]+A[3]*B[1],A[0]*B[2]+A[2]*B[3],A[1]*B[2]+A[3]*B[3],A[0]*B[4]+A[2]*B[5]+A[4],A[1]*B[4]+A[3]*B[5]+A[5]];
const T=(x,y)=>[1,0,0,1,x,y],S=(x,y)=>[x,0,0,y,0,0],Rd=deg=>{const c=Math.cos(deg*R),s=Math.sin(deg*R);return [c,s,-s,c,0,0]};
const chain=(...Ms)=>Ms.reduce((A,B)=>mul(A,B));
const ap=(M,p)=>[M[0]*p[0]+M[2]*p[1]+M[4],M[1]*p[0]+M[3]*p[1]+M[5]];
const mstr=M=>`matrix(${M.map(v=>Math.round(v*10000)/10000).join(' ')})`;
const angOf=M=>Math.atan2(M[1],M[0])/R;

/* ---------- proportions (units) ---------- */
const DIM={pelvisY:-330, waist:[0,-22], hipF:58, hipY:12, neck:[0,-330], headUp:158,
 upper:160, fore:140, thigh:145, shin:143,
 rSh:38, rEl:33, rWr:29, rHip:48, rKn:42, rAn:37};

/* ---------- anatomical limits (deg) ---------- */
const LIM={pelvis:[-40,40],waist:[-35,70],neck:[-40,45],sh:[-170,170],elF:[-150,150],el3:[0,150],wr:[-85,85],
 hip:[-60,130],hipF:[-30,60],kn:[0,150],an:[-40,45],shrug:[-1,1.2]};
function clampPose(p){const q={...p},W=[];const c=(k,lim)=>{if(q[k]==null)return;const v=cl(q[k],lim[0],lim[1]);if(v!==q[k]){W.push(`${k} ${q[k]}->${v}`);q[k]=v}};
 const v3=(q.view==='3q');
 c('pelvis',LIM.pelvis);c('waist',LIM.waist);c('neck',LIM.neck);c('shrug',LIM.shrug);
 for(const s of ['L','R']){c('sh'+s,LIM.sh);c('el'+s,v3?LIM.el3:LIM.elF);c('wr'+s,LIM.wr);c('hip'+s,v3?LIM.hip:LIM.hipF);c('kn'+s,LIM.kn);c('an'+s,LIM.an)}
 return {pose:q,warnings:W}}

/* =====================================================================
   PIECES (local coords: pivot at origin, segment along +y)
   ===================================================================== */
/* tapered limb with round cap at pivot; distal end rounded (covered by child) */
function limbPath(L,r0,r1,bulge=0,flat=false){
 const end=flat?`L${r1} ${L+4}Q0 ${L+10} ${-r1} ${L+4}`:`A${r1} ${r1} 0 0 1 ${-r1} ${L}`;
 return `M${r0} 0Q${r0+bulge} ${L*.5} ${r1} ${L}${end}Q${-r0-bulge} ${L*.5} ${-r0} 0A${r0} ${r0} 0 0 1 ${r0} 0Z`}
/* open outline: the two sides only (+ optional distal edge) */
function limbSides(L,r0,r1,bulge=0,y0=0,hem=false){const k=y0/L,xa=lerp(r0,r1,k);
 let d=`M${fx(xa+bulge*k*1.6)} ${y0}Q${r0+bulge} ${L*.5} ${r1} ${L}M${fx(-xa-bulge*k*1.6)} ${y0}Q${-r0-bulge} ${L*.5} ${-r1} ${L}`;
 if(hem)d=`M${fx(xa)} ${y0}Q${r0+bulge} ${L*.5} ${r1} ${L+4}Q0 ${L+10} ${-r1} ${L+4}Q${-r0-bulge} ${L*.5} ${fx(-xa)} ${y0}`;
 return d}
const UPPER=limbPath(DIM.upper,DIM.rSh,DIM.rEl,3),UPPER_S=limbSides(DIM.upper,DIM.rSh,DIM.rEl,3,8);
const FORE=limbPath(DIM.fore,DIM.rEl,DIM.rWr,2),FORE_S=limbSides(DIM.fore,DIM.rEl,DIM.rWr,2,0);
const THIGH=limbPath(DIM.thigh,DIM.rHip,DIM.rKn,2),THIGH_S=limbSides(DIM.thigh,DIM.rHip,DIM.rKn,2,26);
const SHIN_L=DIM.shin+8,SHIN=limbPath(SHIN_L,DIM.rKn,DIM.rAn+2,1,true),SHIN_S=limbSides(SHIN_L,DIM.rKn,DIM.rAn+2,1,0,true);
/* sleeve cuff (in forearm frame, around the wrist) */
const CUFF=`M-31 ${DIM.fore-22}Q0 ${DIM.fore-27} 31 ${DIM.fore-22}Q35 ${DIM.fore-4} 31 ${DIM.fore+9}Q0 ${DIM.fore+14} -31 ${DIM.fore+9}Q-35 ${DIM.fore-4} -31 ${DIM.fore-22}Z`;
/* jeans hem band (in shin frame) */
const HEM=`M${-DIM.rAn-1} ${SHIN_L-20}Q0 ${SHIN_L-15} ${DIM.rAn+1} ${SHIN_L-20}L${DIM.rAn+3} ${SHIN_L+4}Q0 ${SHIN_L+10} ${-DIM.rAn-3} ${SHIN_L+4}Z`;
/* pelvis (jeans) */
const PELVIS='M-112 -58L112 -58Q120 -6 110 40Q62 64 0 52Q-62 64 -110 40Q-120 -6 -112 -58Z';
/* shoes: local origin = ankle, toe toward +x, sole at y=+30 */
const SHOE_F=[[-56,-26],[-14,-36],[36,-26],[72,-6],[76,16],[44,30],[-38,30],[-64,16],[-66,-8]];
const SHOE_S=[[-52,-24],[-10,-34],[40,-22],[84,-4],[94,14],[70,30],[-44,30],[-64,16],[-62,-6]];

/* ---------- torso (origin = waist pivot) ---------- */
const TORSO_R=[[58,-334],[100,-339],[137,-325],[155,-297],[160,-248],[156,-160],[152,-70],[155,6],[151,46],[100,55]];
function torsoPts(shrug,sx){const R0=TORSO_R,P=[[0,-329],...R0,[0,57],...R0.slice().reverse().map(q=>[-q[0],q[1]])];
 return P.map(q=>{let y=q[1];if(y<-280){const f=cl((-280-y)/45);y-=shrug*30*f*(1-Math.abs(q[0])/320)}return [q[0]*sx,y]})}

/* =====================================================================
   HANDS: stroke-built (palm fill + finger capsules), local origin = wrist,
   +y toward fingertips, thumb on -x.  Order: palm ink, fingers (ink+skin
   each, back to front), palm skin on top (hides roots), thumb, details.
   ===================================================================== */
const HANDS={
 relaxed:{palm:'M-25 2C-28 18 -28 36 -22 50Q0 58 22 50C28 36 28 18 25 2Z',
  fingers:[['M13 46Q16 62 14 74',15],['M0 49Q0 68 3 82',17],['M-13 46Q-16 63 -11 77',16]],thumb:['M-21 14Q-33 30 -29 46',16],
  det:'M-6 30Q2 36 12 32'},
 open:{palm:'M-25 2C-28 18 -28 36 -22 50Q0 58 22 50C28 36 28 18 25 2Z',
  fingers:[['M14 44L28 80',15],['M0 47L1 92',17],['M-14 44L-26 83',16]],thumb:['M-22 16Q-42 24 -52 42',17],
  det:'M-12 26Q0 36 14 28'},
 flat:{palm:'M-25 2C-28 18 -28 36 -22 50Q0 58 22 50C28 36 28 18 25 2Z',
  fingers:[['M13 46L16 84',15],['M0 48L1 92',17],['M-13 46L-15 86',16]],thumb:['M-22 14Q-40 22 -47 38',16],
  det:'M-14 22Q0 32 14 26M-8 36Q2 40 10 38'},
 fist:{palm:'M-26 0C-31 20 -31 46 -21 60Q2 71 24 58C32 42 31 18 26 0Z',fingers:[],thumb:['M-23 18Q-18 37 3 38',15],
  det:'M-17 46Q-13 57 -3 59M2 47Q6 58 15 57M-17 46Q-6 42 2 47'},
 point:{palm:'M-26 0C-31 20 -31 46 -21 60Q2 71 24 58C32 42 31 18 26 0Z',fingers:[['M-12 50L-14 100',16]],thumb:['M-23 18Q-18 37 3 38',15],
  det:'M2 47Q6 58 15 57'}
};
function handSVG(type,far){const H=HANDS[type]||HANDS.relaxed,sk=far?CF.skin:C.skin,sk2=far?CF.skin2:C.skin2;let s='<g transform="scale(1.12)">';
 const st=(d,w,c)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
 /* shadow weight + ink */
 s+=`<g transform="translate(2.2,3)"><path d="${H.palm}" fill="${INK}" stroke="${INK}" stroke-width="15" stroke-linejoin="round"/>${H.fingers.map(f=>st(f[0],f[1]+12,INK)).join('')}${st(H.thumb[0],H.thumb[1]+12,INK)}</g>`;
 s+=`<path d="${H.palm}" fill="${INK}" stroke="${INK}" stroke-width="15" stroke-linejoin="round"/>`;
 for(const f of H.fingers)s+=st(f[0],f[1]+11,INK)+st(f[0],f[1],sk);
 s+=`<path d="${H.palm}" fill="${sk}"/>`;
 s+=`<ellipse cx="9" cy="34" rx="15" ry="17" fill="${sk2}" opacity=".45"/><ellipse cx="-9" cy="16" rx="9" ry="6" fill="#fff" opacity=".35"/>`;
 s+=st(H.thumb[0],H.thumb[1]+11,INK)+st(H.thumb[0],H.thumb[1],sk);
 s+=line(H.det,3.6,type==='fist'||type==='point'?INK:sk2,type==='fist'||type==='point'?.75:.95);
 return s+'</g>'}

/* ---------- props ---------- */
function bonePath(L,w){const r=w*.62,hl=L/2;return `M${-hl+r*.6} ${-w*.42}L${hl-r*.6} ${-w*.42}C${hl-r*.2} ${-w*1.25} ${hl+r*1.5} ${-w*1.2} ${hl+r*.75} ${-w*.05}C${hl+r*1.5} ${w*1.2} ${hl-r*.2} ${w*1.25} ${hl-r*.6} ${w*.42}L${-hl+r*.6} ${w*.42}C${-hl+r*.2} ${w*1.25} ${-hl-r*1.5} ${w*1.2} ${-hl-r*.75} ${w*.05}C${-hl-r*1.5} ${-w*1.2} ${-hl+r*.2} ${-w*1.25} ${-hl+r*.6} ${-w*.42}Z`}
function bone(x,y,rot,L=120,w=26,burnt=0,lw=6){const b=burnt?C.burn:C.bone,b2=burnt?C.burn2:C.bone2;
 const inner=`<path d="M${-L*.32} ${-w*.18}L${L*.32} ${-w*.18}" stroke="#fff" stroke-width="${w*.2}" stroke-linecap="round" opacity=".7"/>`;
 return `<g transform="translate(${x},${y}) rotate(${rot})">${cel(bonePath(L,w),b,b2,{w:lw,off:[-3,-w*.35],inner})}</g>`}
/* magnifier: handle through the fist along x, ring at +x */
function lensProp(r=50){const cx=72+r;return `<g>`+
 line(`M-34 0L${cx-r+4} 0`,26,INK)+line(`M-34 0L${cx-r+4} 0`,15,'#9a6a38')+line(`M-26 -3L${cx-r} -3`,4,'#c8955a',.8)+
 `<circle cx="${cx}" cy="0" r="${r}" fill="#cfe7f5" fill-opacity=".55" stroke="${INK}" stroke-width="22"/><circle cx="${cx}" cy="0" r="${r}" fill="none" stroke="#7a5a3a" stroke-width="11"/>`+
 `<path d="M${cx-r*.55} ${-r*.2}Q${cx-r*.45} ${-r*.55} ${cx-r*.1} ${-r*.62}" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".85"/></g>`}
function propSVG(h){if(!h)return '';if(typeof h==='string')h={type:h};
 const x=h.x??0,y=h.y??39,r=h.rot??0;
 if(h.type==='bone')return bone(x,y,r,h.L??130,h.w??27,h.burnt?1:0);
 if(h.type==='lens')return `<g transform="translate(${x},${y}) rotate(${r})">${lensProp(h.r??50)}</g>`;
 return h.svg?`<g transform="translate(${x},${y}) rotate(${r})">${h.svg}</g>`:''}

/* =====================================================================
   HEAD  (ported from s2-burn-bones-v6.html, unchanged look; tilt/nod via neck)
   ===================================================================== */
function mouth(m,o,chat){const id=uid();let pth,teeth='',tong='';
 if(m=='smile'){pth=`M-46 -10 Q0 -2 46 -10 Q34 ${30*o+8} 0 ${32*o+10} Q-34 ${30*o+8} -46 -10Z`;teeth=`<path d="M-50 -14 Q0 -4 50 -14 L50 2 Q0 10 -50 2Z" fill="#fff"/>`;tong=`<ellipse cx="6" cy="${30*o+14}" rx="26" ry="16" fill="#e8706c"/>`}
 else if(m=='grin'){pth=`M-58 -16 Q0 -4 58 -16 Q46 ${44*o+10} 0 ${48*o+12} Q-46 ${44*o+10} -58 -16Z`;teeth=`<path d="M-60 -20 Q0 -6 60 -20 L60 4 Q0 14 -60 4Z" fill="#fff"/>`;tong=`<ellipse cx="0" cy="${44*o+18}" rx="32" ry="20" fill="#e8706c"/>`}
 else if(m=='o'){pth=smooth(ell(0,4,16+6*o,20+12*o,10));tong=`<ellipse cx="0" cy="${16+10*o}" rx="14" ry="9" fill="#e8706c"/>`}
 else if(m=='chatter'){const c=(chat??.4)*o;pth=`M-34 ${-6-c*6} Q0 ${-12-c*6} 34 ${-6-c*6} Q38 ${6+c*8} 30 ${14+c*8} Q0 ${20+c*8} -30 ${14+c*8} Q-38 ${6+c*8} -34 ${-6-c*6}Z`;teeth=`<path d="M-40 ${-16-c*6} L40 ${-16-c*6} L40 ${-2-c*3} L-40 ${-2-c*3}Z M-40 ${8+c*6} L40 ${8+c*6} L40 ${30} L-40 30Z" fill="#fff"/>`+line(`M-12 ${-14-c*6} V${-2-c*3} M12 ${-14-c*6} V${-2-c*3} M-12 ${8+c*6} V24 M12 ${8+c*6} V24`,2.5,'#c9c0b2')}
 else if(m=='worry'){pth=`M-36 4 Q-18 -10 0 0 Q18 -10 36 4 Q18 ${10+8*o} 0 ${8+8*o} Q-18 ${10+8*o} -36 4Z`;teeth=`<path d="M-40 -10 L40 -10 L40 3 L-40 3Z" fill="#fff"/>`}
 else if(m=='frown'){pth=`M-34 10 Q0 -12 34 10 Q0 0 -34 10Z`}
 else {pth=`M-30 2 Q0 ${-4} 32 -2 Q0 8 -30 2Z`}
 return `<clipPath id="${id}"><path d="${pth}"/></clipPath><path d="${pth}" fill="#6a1f1a" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/><g clip-path="url(#${id})">${tong}${teeth}</g><path d="${pth}" fill="none" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>`}
function headSVG(h){h=h||{};const turn=h.turn||0,tx=turn*30,look=h.look||[0,0],es=h.eyeS||1,fy=(h.nod||0)*6;let g='';
 const BH=ell(0,-58,156,142,18,0,0,Math.PI).map((q,i)=>{const r=(i%2?1.07:1);return [q[0]*r,-58+(q[1]+58)*r]});
 g+=cel(smooth(wob(BH,1.6,11)),C.hair,C.hair2,{w:7,off:[-8,-10]});
 [-1,1].forEach(sd=>{const ex=sd*130+tx*.3;g+=cel(smooth(ell(ex,8,24,32,9)),C.skin,C.skin2,{w:6,off:[sd*6,-2]})+line(`M${fx(ex+sd*-4)} -6 q${sd*10} 10 0 26`,4,C.skin2)});
 const FP=[[0,-152],[72,-142],[120,-100],[136,-30],[134,40],[114,100],[66,140],[0,152],[-66,140],[-114,100],[-134,40],[-136,-30],[-120,-100],[-72,-142]].map(q=>[q[0]+tx*.12*(1-Math.abs(q[0])/140),q[1]]);
 g+=cel(smooth(wob(FP,1.3,21)),C.skin,C.skin2,{off:[-16-tx*.3,-12],hi:[-50+tx,-70,60,40],hio:.5});
 const bly=fy+(h.mo||0)*(h.m=='o'||h.m=='grin'?6:0);
 const BP=[[124,16],[130,58],[112,108],[66,146],[0,160],[-66,146],[-112,108],[-130,58],[-124,16],[-112,50],[-90,82],[-60,76],[-30,62],[0,66],[30,62],[60,76],[90,82],[112,50]].map((q,i)=>{const w=cl((q[1]-16)/144);return [q[0]+tx*.6,q[1]+(i<9&&i>0?((i%2)?5:-3):0)+bly*w]});
 g+=cel(smooth(wob(BP,1.5,31)),C.beard,C.beard2,{w:6,off:[-8,-10]});
 let stub='';for(let i=0;i<16;i++){stub+=`<circle cx="${fx(tx*.6+(hash(i*3.3)-.5)*190)}" cy="${fx(80+hash(i*7.7)*60+bly*.5)}" r="2.6" fill="${C.beard2}" opacity=".8"/>`}g+=stub;
 g+=`<g transform="translate(${fx(tx*.7)},${fx(98+fy)})">${mouth(h.m||'smile',h.mo??1,h.chat)}</g>`;
 g+=`<ellipse cx="${fx(-82+tx)}" cy="${fx(40+fy)}" rx="26" ry="15" fill="${C.blush}" opacity="${fx(.45+(h.blush||0))}"/><ellipse cx="${fx(82+tx)}" cy="${fx(40+fy)}" rx="26" ry="15" fill="${C.blush}" opacity="${fx(.45+(h.blush||0))}"/>`;
 const blink=h.lid||0,ny=fy;
 [-1,1].forEach(sd=>{const ex=sd*50+tx,ey=-20+ny,id=uid(),ep=smooth(ell(ex,ey,30*es,38*es,10));const lid=cl(blink+(sd>0?h.lidR||0:h.lidL||0));
  g+=`<clipPath id="${id}"><path d="${ep}"/></clipPath><path d="${ep}" fill="#fff" stroke="${INK}" stroke-width="10" transform="translate(1,2)"/><path d="${ep}" fill="#fff"/>`;
  const pr=h.pr||14,lx=look[0]*13*es+sd*(h.cross||0)*-9,ly=look[1]*14*es;
  g+=`<g clip-path="url(#${id})"><ellipse cx="${fx(ex)}" cy="${fx(ey+20*es)}" rx="${fx(30*es)}" ry="14" fill="#dfe6f2"/><circle cx="${fx(ex+lx)}" cy="${fx(ey+4+ly)}" r="${pr}" fill="${INK}"/><circle cx="${fx(ex+lx+5)}" cy="${fx(ey-2+ly)}" r="5" fill="#fff"/>`;
  if(h.happy){g+=`<path d="M${ex-40} ${ey-60} L${ex+40} ${ey-60} L${ex+40} ${ey+60} L${ex-40} ${ey+60}Z" fill="${C.skin}"/>`+line(`M${ex-26} ${ey+8} Q${ex} ${ey-18} ${ex+26} ${ey+8}`,7)}
  else if(lid>0.01){const ly2=ey-40*es+lid*80*es;g+=`<path d="M${ex-40} ${ey-60} L${ex+40} ${ey-60} L${ex+40} ${fx(ly2)} Q${ex} ${fx(ly2+12*(1-lid*.6))} ${ex-40} ${fx(ly2)}Z" fill="${C.skin}"/>`+line(`M${ex-34} ${fx(ly2+2)} Q${ex} ${fx(ly2+14*(1-lid*.6))} ${ex+34} ${fx(ly2+2)}`,6)}
  g+=`</g>`;if(!h.happy)g+=`<path d="${ep}" fill="none" stroke="${INK}" stroke-width="5.5"/>`;
  const raise=(h.brow||0)+(sd<0?(h.browL||0):(h.browR||0)),ang=(h.angry||0)*sd*-1;
  g+=`<g transform="translate(${fx(ex)},${fx(ey-58*es-raise*16)}) rotate(${fx(ang*14+sd*-4)})"><path d="M-34 6 Q-4 -18 34 -2 Q4 -4 -34 16Z" fill="${C.hair2}" stroke="${C.hair2}" stroke-width="5" stroke-linejoin="round"/></g>`});
 const nw=h.nw||0;
 g+=`<g transform="translate(${fx(tx*1.25)},${fx(32+ny)}) scale(${fx((1+nw*.12)*1000)/1000},${fx((1-nw*.1)*1000)/1000}) translate(${fx(-tx*1.25)},-32)">`+cel(smooth(wob(ell(tx*1.25,32,30,25,10),1,41)),C.nose,C.nose2,{w:6,off:[-6,-6],hi:[tx*1.25-10,24,10,7],hio:.9})+`</g>`;
 const FH=[];const N=13;for(let i=0;i<=N;i++){const a=Math.PI*(1.06+i/N*.88),r=(i%2?1:1.09);FH.push([Math.cos(a)*150*r,-46+Math.sin(a)*150*r])}
 const fr=[[126,-50],[116,-86],[92,-74],[72,-104],[42,-84],[14,-108],[-18,-86],[-46,-110],[-74,-84],[-98,-100],[-118,-70],[-130,-40]].map(q=>[q[0]+tx*.25,q[1]]);
 g+=cel(smooth(wob([...FH,...fr],1.8,51)),C.hair,C.hair2,{w:7,off:[-10,-12],hi:[-40,-150,50,22],hio:.35,inner:line(`M-80 -150 q30 -24 60 -6 M10 -170 q34 -18 64 6 M-30 -128 q20 -12 40 0`,5,C.hair2,.9)});
 [-1,1].forEach(sd=>{g+=cel(smooth(ell(sd*124+tx*.3,-20,16,36,8)),C.hair,C.hair2,{w:5,off:[0,-6]})});
 if(h.sniff){const d=turn>=0?1:-1;g+=line(`M${fx(tx*1.25+d*40)} 10 q${d*16} -6 ${d*26} -2 M${fx(tx*1.25+d*44)} 30 q${d*18} 0 ${d*28} 6`,5,INK,h.sniff)}
 return g}

/* =====================================================================
   RIG: FK -> list of draw pieces with world matrices
   Conventions (deg):
    view 'front': L = screen-left limb, R = screen-right. Limbs drawn in a
      mirrored frame (outward = +x).  sh+ = arm raised outward (abduction),
      el+ = forearm bends outward/up, el- = inward (across body); hip+ =
      leg outward, kn+ = shin toward midline (knock-knee); wr+ = hand outward.
    view '3q' (face=+1 looks screen-right): L = FAR limb, R = NEAR limb.
      sh+ = arm forward/up, el+ = forearm flexes forward (0..150),
      hip+ = thigh forward, kn+ = shin back (0..150), an+ = toe down.
    waist/neck/pelvis: in 3q + = lean forward; in front + = clockwise tilt.
   ===================================================================== */
function rig(pose0){
 const {pose:p,warnings}=clampPose(pose0||{});
 const v3=p.view==='3q',face=v3?(p.face||1):1,turn=p.bodyTurn??(v3?1:0),sx=1-.2*turn,dx=face*turn*20;
 const shrug=p.shrug||0;
 const a=(k,d=0)=>p[k]??d;
 const fwd=v3?face:1; /* rotation sign for trunk */
 const Mpel=chain(T(p.px||0,DIM.pelvisY+(p.py||0)),Rd(fwd*a('pelvis')));
 const Mtor=chain(Mpel,T(DIM.waist[0],DIM.waist[1]),Rd(fwd*a('waist')));
 const Mneck=chain(Mtor,T(dx*.5,DIM.neck[1]-shrug*16),Rd(fwd*a('neck')+(p.head&&p.head.tilt||0)));
 const Mhead=chain(Mneck,T(0,-DIM.headUp+((p.head&&p.head.nod)||0)*4));
 /* limb roots */
 const shY=-288-shrug*30;
 const shPos=s=>v3?(s==='R'?[-face*22,shY]:[face*66,shY-6]):[s==='L'?-116:116,shY];
 const hipPos=s=>v3?(s==='R'?[-face*22,DIM.hipY]:[face*26,DIM.hipY-4]):[s==='L'?-DIM.hipF:DIM.hipF,DIM.hipY];
 const mir=s=>v3?face:(s==='L'?-1:1);
 const J={};const arm={},leg={};
 for(const s of ['L','R']){const m=mir(s);
  const Mu=chain(Mtor,T(...shPos(s)),S(m,1),Rd(-a('sh'+s)));
  const Mf=chain(Mu,T(0,DIM.upper),Rd(-a('el'+s)));
  const Mh=chain(Mf,T(0,DIM.fore),Rd(-a('wr'+s)),S(p['hflip'+s]?-1:1,1),S(v3?-1:1,1));
  arm[s]={Mu,Mf,Mh,m};J['sh'+s]=ap(Mu,[0,0]);J['el'+s]=ap(Mf,[0,0]);J['wr'+s]=ap(Mh,[0,0]);
  const Mt=chain(Mpel,T(...hipPos(s)),S(m,1),Rd(-a('hip'+s)));
  const Ms=chain(Mt,T(0,DIM.thigh),Rd(a('kn'+s)));
  const an=ap(Ms,[0,DIM.shin]);
  /* foot: world-level by default (IK-free "flat foot" helper), + ankle offset */
  const Mfoot=chain(T(an[0],an[1]),S(m,1),Rd(a('an'+s)));
  leg[s]={Mt,Ms,Mfoot,m};J['hip'+s]=ap(Mt,[0,0]);J['kn'+s]=ap(Ms,[0,0]);J['an'+s]=an;
 }
 /* ground: lowest sole point -> y=0 (autoGround, default on) */
 const soleY=s=>{const sh=v3?SHOE_S:SHOE_F;return Math.max(...[[sh[6][0],30],[sh[5][0],30],[0,30],[sh[7][0],sh[7][1]],[sh[4][0],sh[4][1]]].map(q=>ap(leg[s].Mfoot,q)[1]))};
 let low=Math.max(soleY('L'),soleY('R'));
 let gshift=(p.autoGround===false)?0:-low;
 return {p,v3,face,turn,sx,dx,shrug,Mpel,Mtor,Mneck,Mhead,arm,leg,J,gshift,soleL:soleY('L')+gshift,soleR:soleY('R')+gshift,warnings}}

/* =====================================================================
   DRAW
   ===================================================================== */
const W_INK=7;
function piece(M,d,base,shade,o={}){return {M,d,base,shade,off:o.off||[-9,0],open:o.open||null,full:!!o.full,inner:o.inner||'',union:o.union!==false&&!o.full,ow:o.ow??5.5}}
function raw(svg){return {raw:svg}}
function renderGroup(list){let s='';const U=list.filter(q=>!('raw' in q)&&q.union);
 if(U.length){s+=`<g transform="translate(2.4,3.2)">`;for(const q of U)s+=`<path transform="${mstr(q.M)}" d="${q.d}" fill="${INK}" stroke="${INK}" stroke-width="${W_INK*2+1.5}" stroke-linejoin="round"/>`;s+=`</g>`;
  for(const q of U)s+=`<path transform="${mstr(q.M)}" d="${q.d}" fill="${INK}" stroke="${INK}" stroke-width="${W_INK*2}" stroke-linejoin="round"/>`}
 for(const q of list){if('raw' in q){s+=q.raw;continue}
  const id=uid();s+=`<g transform="${mstr(q.M)}">`;
  if(q.full)s+=`<path d="${q.d}" fill="${INK}" stroke="${INK}" stroke-width="${W_INK+1.5}" stroke-linejoin="round" transform="translate(1.6,2.6)"/>`;
  s+=`<clipPath id="${id}"><path d="${q.d}"/></clipPath><g clip-path="url(#${id})"><path d="${q.d}" fill="${q.shade}"/><path d="${q.d}" fill="${q.base}" transform="translate(${q.off[0]},${q.off[1]})"/>${q.inner}</g>`;
  if(q.full)s+=`<path d="${q.d}" fill="none" stroke="${INK}" stroke-width="${W_INK}" stroke-linejoin="round"/>`;
  if(q.open)s+=`<path d="${q.open}" fill="none" stroke="${INK}" stroke-width="${q.ow}" stroke-linecap="round" stroke-linejoin="round"/>`;
  s+=`</g>`}
 return s}

function drawDave(pose,opts={}){
 const r=rig(pose),p=r.p,v3=r.v3,face=r.face,sx=r.sx,dx=r.dx,shrug=r.shrug;
 const G=T(0,r.gshift);const W=M=>mul(G,M);
 const hold=s=>p['hold'+s];
 /* ---- arm pieces ---- */
 const armPieces=(s,far)=>{const A=r.arm[s],col=far?CF:C,L=[];
  L.push(piece(W(A.Mu),UPPER,col.hood,col.hood2,{open:UPPER_S,off:[-9,0],inner:line(`M-14 ${DIM.upper-18}Q2 ${DIM.upper-6} 16 ${DIM.upper-16}`,4,C.hood3,.55)}));
  L.push(piece(W(A.Mf),FORE,col.hood,col.hood2,{open:FORE_S,off:[-8,0],inner:line(`M-12 18Q0 26 14 18`,4,C.hood3,.5)}));
  return L};
 const handPieces=(s,far)=>{const A=r.arm[s],L=[];const ht=p['hand'+s]||'relaxed';
  L.push(raw(`<g transform="${mstr(W(A.Mh))}">${propSVG(hold(s))}${handSVG(ht,far)}</g>`));
  L.push(piece(W(A.Mf),CUFF,(far?CF:C).hood2,C.hood3,{full:true,off:[-5,-3],inner:line(`M-18 ${DIM.fore-14}V${DIM.fore+4}M-6 ${DIM.fore-16}V${DIM.fore+6}M6 ${DIM.fore-16}V${DIM.fore+6}M18 ${DIM.fore-14}V${DIM.fore+4}`,3,C.hood3,.8)}));
  return L};
 /* ---- leg pieces ---- */
 const legPieces=(s,far)=>{const Lg=r.leg[s],col=far?CF:C,L=[];
  const sh=v3?SHOE_S:SHOE_F,d=smooth(wob(sh,1,s==='L'?1:2));
  L.push(piece(W(Lg.Mfoot),d,col.shoe,col.shoe2,{full:true,off:[-6,-8],inner:`<path d="M-80 16L100 16" stroke="${col.shoe2}" stroke-width="13"/>`+line(`M-80 22L100 22`,3,INK,.35)+line(`M-6 -26q14 22 36 30M12 -30q14 22 36 30`,5,'#9aa3b5',.9)}));
  L.push(piece(W(Lg.Mt),THIGH,col.jean,col.jean2,{open:THIGH_S,off:[-10,0]}));
  L.push(piece(W(Lg.Ms),SHIN,col.jean,col.jean2,{open:SHIN_S,off:[-9,0],inner:`<path d="${HEM}" fill="${col.jean2}" opacity=".55"/>`+line(`M${-DIM.rAn} ${SHIN_L-19}Q0 ${SHIN_L-14} ${DIM.rAn} ${SHIN_L-19}`,4,INK,.6)+line(`M-14 6Q0 14 14 6`,4,C.jean2,.8)}));
  return L};
 /* ---- torso pieces ---- */
 const Mt=W(r.Mtor);
 const TP=torsoPts(shrug,sx),tor=smooth(wob(TP,1.2,7));
 const D2=(x,y)=>`${fx(x*sx+dx)} ${fx(y)}`;
 const pocket=`M${D2(-92,-6)}Q${D2(-104,-90)} ${D2(-56,-102)}L${D2(56,-102)}Q${D2(104,-90)} ${D2(92,-6)}`;
 const torInner=`<path d="M${fx(-170)} 8Q0 28 170 8L170 80L-170 80Z" fill="${C.hood2}"/>`+line(`M-160 8Q0 28 160 8`,5,INK,.85)+
  `<path d="${pocket}" fill="${C.hood2}" opacity=".35"/>`+line(pocket,5,INK,.85)+
  line(`M${D2(-118,-170)}Q${D2(-104,-120)} ${D2(-122,-70)}M${D2(120,-160)}Q${D2(104,-112)} ${D2(124,-60)}M${D2(-30,-30)}Q${D2(0,-22)} ${D2(30,-30)}`,4,C.hood3,.8)+
  (v3?line(`M${fx(-face*118*sx)} -250Q${fx(-face*128*sx)} -150 ${fx(-face*124*sx)} -40`,4,C.hood3,.7):'');
 const hoodBack=smooth(wob(ell(-face*(v3?26:0),-340-shrug*30,v3?142:158,70,12,.08,3),1.2,4));
 const neck=smooth(ell(dx*.6,-322-shrug*20,54,34,10));
 const collar=`M${D2(-132,-312)}Q${D2(-90,-230)} ${D2(0,-250)}Q${D2(90,-230)} ${D2(132,-312)}Q${D2(96,-266)} ${D2(0,-278)}Q${D2(-96,-266)} ${D2(-132,-312)}Z`;
 /* drawstrings hang vertically in the world: counter-rotate by torso world angle */
 const ta=angOf(Mt);let strings='';
 [-1,1].forEach(sd=>{const x0=sd*30*sx+dx,y0=-278-shrug*28,L=108,vx=Math.sin(ta*R),vy=Math.cos(ta*R),ex=x0+vx*L+sd*4,ey=y0+vy*L;
   strings+=line(`M${fx(x0)} ${fx(y0)}Q${fx(x0+sd*3)} ${fx(y0+50)} ${fx(ex)} ${fx(ey)}`,9,INK)+line(`M${fx(x0)} ${fx(y0)}Q${fx(x0+sd*3)} ${fx(y0+50)} ${fx(ex)} ${fx(ey)}`,4.5,'#fffaf0')+`<ellipse cx="${fx(ex)}" cy="${fx(ey+8)}" rx="6" ry="11" fill="#d8cfbf" stroke="${INK}" stroke-width="3.5" transform="rotate(${fx(-ta)} ${fx(ex)} ${fx(ey)})"/>`});
 const torsoPieces=[piece(Mt,hoodBack,C.hood2,C.hood3,{off:[0,10]}),piece(Mt,neck,C.skin2,'#c98460',{off:[0,0]}),
  piece(Mt,tor,C.hood,C.hood2,{off:[-20,-6],inner:torInner+`<ellipse cx="${fx(-60*sx+dx)}" cy="-210" rx="70" ry="50" fill="url(#hl)" opacity=".4"/>`}),
  piece(chain(Mt,T(0,-shrug*30)),collar,C.hood,C.hood2,{full:true,off:[0,-8]}),raw(`<g transform="${mstr(Mt)}">${strings}</g>`)];
 /* pelvis */
 const Mp=W(r.Mpel);
 const pelvis=piece(chain(Mp,S(v3?.84:1,1)),PELVIS,C.jean,C.jean2,{off:[-10,0],inner:line('M0 -40V40',4,C.jean2,.7)});
 /* ---- assemble layers ---- */
 const layer=s=>p['layer'+s]||(v3&&s==='L'?'back':'mid');
 let out=`<g${opts.scale?` transform="translate(${opts.x||0},${opts.y||0}) scale(${opts.scale})"`:''}>`;
 if(opts.defs!==false)out+=CUTOUT_DEFS;
 if(opts.shadow!==false)out+=`<ellipse cx="${fx((r.J.anL[0]+r.J.anR[0])/2)}" cy="4" rx="${fx(150+Math.abs(r.J.anL[0]-r.J.anR[0])*.45)}" ry="24" fill="#1d2550" opacity=".2"/>`;
 /* back arms */
 for(const s of ['L','R'])if(layer(s)==='back')out+=renderGroup([...armPieces(s,v3),...handPieces(s,v3)]);
 /* legs + pelvis (one union) */
 let LG=[];
 if(v3){LG=[...legPieces('L',true),pelvis,...legPieces('R',false)]}
 else{LG=[...legPieces('L',false),...legPieces('R',false),pelvis]}
 let legFront='';
 if(v3&&p.legFrontR){LG=[...legPieces('L',true),pelvis];legFront=renderGroup(legPieces('R',false))}
 out+=renderGroup(LG);
 /* torso + mid arms (one union => shoulders blend into the body) */
 const mids=['L','R'].filter(s=>layer(s)==='mid');
 if(p.armOrder==='RL')mids.reverse();
 let TG=[...torsoPieces];const hands=[];
 for(const s of mids){TG.push(...armPieces(s,false));hands.push(...handPieces(s,false))}
 /* hands of mid arms after all arm fills (each with its cuff) */
 out+=renderGroup([...TG.slice(0,5),raw(legFront),...TG.slice(5),...hands]);
 /* head */
 out+=`<g transform="${mstr(W(r.Mhead))}">${headSVG(p.head)}</g>`;
 for(const s of ['L','R'])if(layer(s)==='front')out+=renderGroup([...armPieces(s,false),...handPieces(s,false)]);
 if(opts.pivots){for(const k in r.J){const q=r.J[k];out+=`<circle cx="${fx(q[0])}" cy="${fx(q[1]+r.gshift)}" r="6" fill="#e33" stroke="#fff" stroke-width="2"/>`}}
 return out+`</g>`}

const API={drawDave,rig,clampPose,headSVG,handSVG,bone,lensProp,CUTOUT_DEFS,C,INK,DIM,LIM,HANDS,_m:{mul,T,S,Rd,ap,chain}};
if(typeof module!=='undefined'&&module.exports)module.exports=API;else root.DaveCutout=API;
})(typeof window!=='undefined'?window:globalThis);
