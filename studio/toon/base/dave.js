/* ===== TOON BASE – dave.js: Dave rig (parts, poses, expressions) + gesture/action library ===== */
/* ================= DAVE (rigged) ================= */
function dave(p,J){const t=p.t||0,br=1+Math.sin(t*Wn(12))*.016,turn=p.turn||0,tx=turn*30,look=p.look||[0,0],lag=p.lag||0,lagY=p.lagY||0;
 let g=`<g transform="translate(${fx(J.ox)},${fx(J.oy)}) scale(${fx(J.sx*1000)/1000},${fx(J.sy*1000)/1000})">`;
 const shw=170+(p.py>0?p.py*.25:0);g+=`<ellipse cx="${fx((p.px||0)*.5)}" cy="4" rx="${fx(shw+(p.sq||0)*60)}" ry="26" fill="#1d2550" opacity=".22"/>`;
 /* legs (IK) */
 const legSvg=side=>{const k=side<0?'L':'R',G=J.legs[k],H=G.H,kn=G.e,sd=p.walkDir||side;
  const an=G.w;let o=limb(H,kn,an,98,88,76,C.jean,C.jean2,{off:[side*-10,-6],w:7});
  const kd=[kn[0]-(H[0]+an[0])/2,kn[1]-(H[1]+an[1])/2];o+=line(`M${fx(kn[0]-kd[0]*.25-14)} ${fx(kn[1]-6)} q14 10 28 2`,4,C.jean2,.85);
  const fr=p['fr'+k]||0;o+=`<g transform="rotate(${fx(fr)} ${fx(an[0])} ${fx(an[1])})">`;
  o+=cel(smooth(ell(an[0],an[1]-4,44,17,10)),'#5a82c4',C.jean2,{w:6,off:[0,-5]});
  const sx2=an[0]+sd*18,sy2=an[1]+22;const SP=[[-56,-26],[-14,-36],[36,-26],[72,-6],[76,16],[44,30],[-38,30],[-64,16],[-66,-8]].map(q=>[sx2+sd*q[0],sy2+q[1]]);
  o+=cel(smooth(wob(SP,1,side)),C.shoe,C.shoe2,{w:7,off:[sd*-6,-8],hi:[sx2+sd*10,sy2-18,30,10],
   inner:`<path d="M${fx(sx2-sd*70)} ${fx(sy2+16)} L${fx(sx2+sd*80)} ${fx(sy2+16)}" stroke="${C.shoe2}" stroke-width="14"/>`+line(`M${fx(sx2-sd*8)} ${fx(sy2-26)} q${sd*14} 22 ${sd*36} 30 M${fx(sx2+sd*10)} ${fx(sy2-30)} q${sd*14} 22 ${sd*36} 30`,5,'#9aa3b5',.9)});
  o+=line(`M${fx(sx2-sd*66)} ${fx(sy2+10)} Q${fx(sx2)} ${fx(sy2+18)} ${fx(sx2+sd*74)} ${fx(sy2+8)}`,4,INK,.7);return o+`</g>`};
 g+=`<g transform="translate(${fx(p.px||0)},${fx(p.py||0)}) rotate(${fx(p.lean||0)} 0 ${PIV})"><!--FAR--></g>`;
 const back=(p.walkDir||0)>0?-1:1;g+=legSvg(back)+legSvg(-back);
 g+=`<g transform="translate(${fx(p.px||0)},${fx(p.py||0)}) rotate(${fx(p.lean||0)} 0 ${PIV})">`;
 const shr=p.shrug||0;
 const far=p.farArm;let farSvg='';
 /* hood back */
 g+=cel(smooth(wob(ell(cl(-lag*.3,-8,8),-690-shr*30+cl(lagY*.2,-4,4),158,70,12,.08,3),1.2,4)),C.hood2,C.hood3,{w:7,off:[0,10]});
 /* torso + belly jiggle */
 const TP=[[-112,-646],[-58,-668],[0,-672],[58,-668],[112,-646],[146,-575],[156,-470],[154,-380],[140,-318],[70,-298],[0,-294],[-70,-298],[-140,-318],[-154,-380],[-156,-470],[-146,-575]].map(q=>[q[0],q[1]<-600?q[1]-shr*(q[1]<-640?34:20)*(1-Math.abs(q[0])/300):q[1]]);
 const tor=smooth(wob(TP,1.3,7)),bj=p.bj||0;
 g+=`<g transform="translate(0,-300) scale(${fx((1+bj*.6)*1000)/1000},${fx(br*(1-bj)*1000)/1000}) translate(0,300)">`;
 g+=cel(tor,C.hood,C.hood2,{off:[-20,-6],hi:[-60,-560,70,50],hio:.45,inner:
  `<path d="M-150 -352 Q0 -330 150 -352 L160 -280 L-160 -280Z" fill="${C.hood2}"/>`+line('M-148 -352 Q0 -330 148 -352',5,INK,.85)+
  `<path d="M-92 -356 Q-104 -440 -56 -452 L56 -452 Q104 -440 92 -356" fill="${C.hood2}" opacity=".35"/>`+line('M-92 -356 Q-104 -440 -56 -452 L56 -452 Q104 -440 92 -356',5,INK,.85)+
  line('M-118 -520 Q-104 -470 -122 -420 M120 -510 Q104 -462 124 -410 M-30 -380 Q0 -372 30 -380',4,C.hood3,.8)});
 g+=`</g>`;
 /* drawstrings: pendulum follow-through */
 const ds=(p.dsw||0)-(p.lean||0)*.8;
 [-1,1].forEach(sd=>{const x0=sd*30,y0=-628-shr*28,x1=x0+Math.sin((ds+sd*2)*R)*-110+sd*4,y1=y0+Math.cos(ds*R)*108+lagY*.25;g+=line(`M${x0} ${fx(y0)} Q${x0+sd*4} ${fx(y0+60)} ${fx(x1)} ${fx(y1)}`,9,INK)+line(`M${x0} ${fx(y0)} Q${x0+sd*4} ${fx(y0+60)} ${fx(x1)} ${fx(y1)}`,4.5,'#fffaf0')+`<ellipse cx="${fx(x1)}" cy="${fx(y1+8)}" rx="6" ry="11" fill="#d8cfbf" stroke="${INK}" stroke-width="3.5" transform="rotate(${fx(-ds)} ${fx(x1)} ${fx(y1)})"/>`});
 /* neck + collar */
 g+=cel(smooth(ell(tx*.15,-672-shr*20,58,34,10)),C.skin2,'#c98460',{w:6});
 g+=`<g transform="translate(0,${fx(-shr*30)})">`+cel('M-132 -662 Q-90 -580 0 -600 Q90 -580 132 -662 Q96 -616 0 -628 Q-96 -616 -132 -662Z',C.hood,C.hood2,{w:6,off:[0,-8]})+`</g>`;
 /* arms (IK) */
 const arm=side=>{const k=side<0?'L':'R',G=J.arms[k],S=G.S;
  let o=limb([S[0],S[1]+4],G.e,G.w,84,74,64,C.hood,C.hood2,{off:[side*-12,-8],w:7});
  o+=line(`M${fx(G.e[0]-12)} ${fx(G.e[1]-6)} q12 8 24 2`,4,C.hood3,.8);
  const hold=p['hold'+k]||'',hf=p['holdF'+k]||'';
  o+=`<g transform="translate(${fx(G.w[0])},${fx(G.w[1])}) rotate(${fx(G.ang)})">${hold}${cel(smooth(ell(0,-6,36,17,10)),C.hood2,C.hood3,{w:6,off:[0,-4]})}<g transform="translate(0,4) rotate(${fx(p['ht'+k]=='up'?lerp(p['hr'+k]||0,-90*side-G.ang-(p.lean||0),p['upW'+k]??1):(p['hr'+k]||0))})">${hand(p['ht'+k]||'open',side)}</g>${hf}</g>`;return o};
 let armsSvg;if(far){farSvg=arm(far=='L'?-1:1);armsSvg=arm(far=='L'?1:-1)}else armsSvg=(p.armOrder==='RL'?arm(1)+arm(-1):arm(-1)+arm(1));
 g=g.replace('<!--FAR-->',farSvg);
 if(!p.armsFront)g+=armsSvg;
 /* head */
 const hb=(p.hbob||0)+shr*14,es=p.eyeS||1;
 const isx=1/(1+(p.sq||0)*.6),isy=1/(1-(p.sq||0)),hR_=p.hairR||0,hY_=(p.hairY||0)-(p.hairUp||0)*6,fy=(p.nod||0)*6;
 const HAIR=`translate(0,${fx(hY_)}) rotate(${fx(hR_)} 0 -40)`;
 g+=`<g transform="translate(0,${fx(-830+hb)}) scale(${fx(isx*1000)/1000},${fx(isy*1000)/1000}) rotate(${fx(p.tilt||0)} 0 130)">`;
 const BH=ell(0,-58,156,142,18,0,0,Math.PI).map((q,i)=>{const r=(i%2?1.07:1);return [q[0]*r,-58+(q[1]+58)*r]});
 g+=`<g transform="${HAIR}">`+cel(smooth(wob(BH,1.6,11)),C.hair,C.hair2,{w:7,off:[-8,-10]})+`</g>`;
 [-1,1].forEach(sd=>{const ex=sd*130+tx*.3;g+=cel(smooth(ell(ex,8,24,32,9)),C.skin,C.skin2,{w:6,off:[sd*6,-2]})+line(`M${fx(ex+sd*-4)} -6 q${sd*10} 10 0 26`,4,C.skin2)});
 const FP=[[0,-152],[72,-142],[120,-100],[136,-30],[134,40],[114,100],[66,140],[0,152],[-66,140],[-114,100],[-134,40],[-136,-30],[-120,-100],[-72,-142]].map(q=>[q[0]+tx*.12*(1-Math.abs(q[0])/140),q[1]]);
 g+=cel(smooth(wob(FP,1.3,21)),C.skin,C.skin2,{off:[-16-tx*.3,-12],hi:[-50+tx,-70,60,40],hio:.5});
 /* beard: lags behind the jaw */
 const blx=0,bly=fy+(p.mo||0)*(p.m=='o'||p.m=='grin'?6:0);
 const BP=[[124,16],[130,58],[112,108],[66,146],[0,160],[-66,146],[-112,108],[-130,58],[-124,16],[-112,50],[-90,82],[-60,76],[-30,62],[0,66],[30,62],[60,76],[90,82],[112,50]].map((q,i)=>{const w=cl((q[1]-16)/144);return [q[0]+tx*.6+blx*w,q[1]+(i<9&&i>0?((i%2)?5:-3):0)+bly*w]});
 g+=`<g transform="rotate(${fx(p.beardR||0)} 0 16)">`+cel(smooth(wob(BP,1.5,31)),C.beard,C.beard2,{w:6,off:[-8,-10]});
 let stub='';for(let i=0;i<16;i++){stub+=`<circle cx="${fx(tx*.6+(hash(i*3.3)-.5)*190+blx*.5)}" cy="${fx(80+hash(i*7.7)*60+bly*.5)}" r="2.6" fill="${C.beard2}" opacity=".8"/>`}g+=stub+`</g>`;
 g+=`<g transform="translate(${fx(tx*.7)},${fx(98+fy)})">${mouth(p.m||'smile',p.mo??1,t)}</g>`;
 g+=`<ellipse cx="${fx(-82+tx)}" cy="${fx(40+fy)}" rx="26" ry="15" fill="${C.blush}" opacity="${fx(.45+(p.blushX||0))}"/><ellipse cx="${fx(82+tx)}" cy="${fx(40+fy)}" rx="26" ry="15" fill="${C.blush}" opacity="${fx(.45+(p.blushX||0))}"/>`;
 const blink=Math.max(p.lid||0,p.blink||0),ny=fy;
 [-1,1].forEach(sd=>{const ex=sd*50+tx,ey=-20+ny,id=uid(),ep=smooth(ell(ex,ey,30*es,38*es,10));const lid=cl(blink+(sd>0?p.lidR||0:p.lidL||0));
  g+=`<clipPath id="${id}"><path d="${ep}"/></clipPath><path d="${ep}" fill="#fff" stroke="${INK}" stroke-width="10" transform="translate(1,2)"/><path d="${ep}" fill="#fff"/>`;
  const pr=p.pr||14,lx=look[0]*13*es+sd*(p.cross||0)*-9,ly=look[1]*14*es;
  g+=`<g clip-path="url(#${id})"><ellipse cx="${fx(ex)}" cy="${fx(ey+20*es)}" rx="${fx(30*es)}" ry="14" fill="#dfe6f2"/><circle cx="${fx(ex+lx)}" cy="${fx(ey+4+ly)}" r="${pr}" fill="${INK}"/><circle cx="${fx(ex+lx+5)}" cy="${fx(ey-2+ly)}" r="5" fill="#fff"/>`;
  if(p.happy){g+=`<path d="M${ex-40} ${ey-60} L${ex+40} ${ey-60} L${ex+40} ${ey+60} L${ex-40} ${ey+60}Z" fill="${C.skin}"/>`+line(`M${ex-26} ${ey+8} Q${ex} ${ey-18} ${ex+26} ${ey+8}`,7)}
  else if(lid>0.01){const ly2=ey-40*es+lid*80*es;g+=`<path d="M${ex-40} ${ey-60} L${ex+40} ${ey-60} L${ex+40} ${fx(ly2)} Q${ex} ${fx(ly2+12*(1-lid*.6))} ${ex-40} ${fx(ly2)}Z" fill="${C.skin}"/>`+line(`M${ex-34} ${fx(ly2+2)} Q${ex} ${fx(ly2+14*(1-lid*.6))} ${ex+34} ${fx(ly2+2)}`,6)}
  g+=`</g>`;if(!p.happy)g+=`<path d="${ep}" fill="none" stroke="${INK}" stroke-width="5.5"/>`;
  const raise=(p.brow||0)+(sd<0?(p.browL||0):(p.browR||0)),ang=(p.angry||0)*sd*-1;
  g+=`<g transform="translate(${fx(ex)},${fx(ey-58*es-raise*16)}) rotate(${fx(ang*14+sd*-4)})"><path d="M-34 6 Q-4 -18 34 -2 Q4 -4 -34 16Z" fill="${C.hair2}" stroke="${C.hair2}" stroke-width="5" stroke-linejoin="round"/></g>`});
 const nw=p.nw||0;
 g+=`<g transform="translate(${fx(tx*1.25)},${fx(32+ny)}) scale(${fx((1+nw*.12)*1000)/1000},${fx((1-nw*.1)*1000)/1000}) translate(${fx(-tx*1.25)},-32)">`+cel(smooth(wob(ell(tx*1.25,32,30,25,10),1,41)),C.nose,C.nose2,{w:6,off:[-6,-6],hi:[tx*1.25-10,24,10,7],hio:.9})+`</g>`;
 const FH=[];const N=13;for(let i=0;i<=N;i++){const a=Math.PI*(1.06+i/N*.88),r=(i%2?1:1.09);FH.push([Math.cos(a)*150*r,-46+Math.sin(a)*150*r])}
 const fr=[[126,-50],[116,-86],[92,-74],[72,-104],[42,-84],[14,-108],[-18,-86],[-46,-110],[-74,-84],[-98,-100],[-118,-70],[-130,-40]].map(q=>[q[0]+tx*.25,q[1]]);
 g+=`<g transform="${HAIR}">`+cel(smooth(wob([...FH,...fr],1.8,51)),C.hair,C.hair2,{w:7,off:[-10,-12],hi:[-40,-150,50,22],hio:.35,inner:line(`M-80 -150 q30 -24 60 -6 M10 -170 q34 -18 64 6 M-30 -128 q20 -12 40 0`,5,C.hair2,.9)});
 [-1,1].forEach(sd=>{g+=cel(smooth(ell(sd*124+tx*.3,-20,16,36,8)),C.hair,C.hair2,{w:5,off:[0,-6]})});g+=`</g>`;
 if(p.sniff)g+=line(`M${fx(tx*1.25+40)} 10 q16 -6 26 -2 M${fx(tx*1.25+44)} 30 q18 0 28 6`,5,INK,p.sniff);
 g+=`</g>`;
 if(p.armsFront)g+=armsSvg;
 g+=`</g></g>`;return g}
function hand(type,side,hold){/* local: +y along forearm, origin = wrist */ let fin='',body='';const sk=C.skin,ink=INK;
 const cap=(x1,y1,x2,y2,w)=>`<path d="M${x1} ${y1}L${x2} ${y2}" stroke-width="${w}" stroke-linecap="round"/>`;
 let parts=[];
 if(type=='open'){parts=[`<ellipse cx="0" cy="34" rx="34" ry="31"/>`,cap(-16,44,-26,88,24),cap(0,48,0,96,25),cap(16,44,24,88,24),cap(-26,26,-56,44,22)]}
 else if(type=='up'){parts=[`<ellipse cx="2" cy="34" rx="24" ry="34"/>`,cap(-8,50,-6,86,22),cap(6,50,12,84,22),cap(12,22,38,34,22)]}
 else if(type=='point'){parts=[`<ellipse cx="0" cy="34" rx="36" ry="32"/>`,cap(4,44,8,104,24),cap(-28,28,-40,52,24)]}
 else {parts=[`<ellipse cx="0" cy="36" rx="38" ry="35"/>`,cap(-28,24,-36,52,24)]}
 const P=parts.join('');
 let s=`<g transform="scale(${side},1)"><g fill="${ink}" stroke="${ink}" transform="translate(2,3)" style="stroke-width:12">${P.replace(/stroke-width="(\d+)"/g,(m,v)=>`stroke-width="${+v+13}"`)}</g>`;
 s+=`<g fill="${ink}" stroke="${ink}">${P.replace(/stroke-width="(\d+)"/g,(m,v)=>`stroke-width="${+v+11}"`).replace(/<ellipse /g,'<ellipse stroke-width="11" ')}</g>`;
 s+=`<g fill="${sk}" stroke="${sk}">${P.replace(/<ellipse /g,'<ellipse stroke-width="0" ')}</g>`;
 s+=`<ellipse cx="10" cy="44" rx="24" ry="20" fill="${C.skin2}" opacity=".45"/><ellipse cx="-10" cy="26" rx="12" ry="8" fill="#fff" opacity=".35"/>`;
 if(type=='fist')s+=line('M-14 58 Q-8 66 -2 58 M2 60 Q8 68 14 58',4,INK,.7);
 if(type=='open')s+=line('M-8 52 L-10 66 M8 52 L10 66',3.5,C.skin2,.9);
 if(type=='up')s+=`<ellipse cx="8" cy="40" rx="10" ry="22" fill="#ffe0c4" opacity=".8"/>`+line('M0 62 L0 76',3.5,C.skin2,.9);
 return s+`</g>`}
function mouth(m,o,t){const id=uid();let pth,teeth='',tong='';
 if(m=='smile'){pth=`M-46 -10 Q0 -2 46 -10 Q34 ${30*o+8} 0 ${32*o+10} Q-34 ${30*o+8} -46 -10Z`;teeth=`<path d="M-50 -14 Q0 -4 50 -14 L50 2 Q0 10 -50 2Z" fill="#fff"/>`;tong=`<ellipse cx="6" cy="${30*o+14}" rx="26" ry="16" fill="#e8706c"/>`}
 else if(m=='grin'){pth=`M-58 -16 Q0 -4 58 -16 Q46 ${44*o+10} 0 ${48*o+12} Q-46 ${44*o+10} -58 -16Z`;teeth=`<path d="M-60 -20 Q0 -6 60 -20 L60 4 Q0 14 -60 4Z" fill="#fff"/>`;tong=`<ellipse cx="0" cy="${44*o+18}" rx="32" ry="20" fill="#e8706c"/>`}
 else if(m=='o'){pth=smooth(ell(0,4,16+6*o,20+12*o,10));tong=`<ellipse cx="0" cy="${16+10*o}" rx="14" ry="9" fill="#e8706c"/>`}
 else if(m=='chatter'){const c=Math.abs(Math.sin(t*Wn(162)))*o;pth=`M-34 ${-6-c*6} Q0 ${-12-c*6} 34 ${-6-c*6} Q38 ${6+c*8} 30 ${14+c*8} Q0 ${20+c*8} -30 ${14+c*8} Q-38 ${6+c*8} -34 ${-6-c*6}Z`;teeth=`<path d="M-40 ${-16-c*6} L40 ${-16-c*6} L40 ${-2-c*3} L-40 ${-2-c*3}Z M-40 ${8+c*6} L40 ${8+c*6} L40 ${30} L-40 30Z" fill="#fff"/>`+line(`M-12 ${-14-c*6} V${-2-c*3} M12 ${-14-c*6} V${-2-c*3} M-12 ${8+c*6} V24 M12 ${8+c*6} V24`,2.5,'#c9c0b2')}
 else if(m=='worry'){pth=`M-36 4 Q-18 -10 0 0 Q18 -10 36 4 Q18 ${10+8*o} 0 ${8+8*o} Q-18 ${10+8*o} -36 4Z`;teeth=`<path d="M-40 -10 L40 -10 L40 3 L-40 3Z" fill="#fff"/>`}
 else {pth=`M-30 2 Q0 ${-4} 32 -2 Q0 8 -30 2Z`}
 return `<clipPath id="${id}"><path d="${pth}"/></clipPath><path d="${pth}" fill="#6a1f1a" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/><g clip-path="url(#${id})">${tong}${teeth}</g><path d="${pth}" fill="none" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>`}
/* ================= POSES ================= */
function base(x,y,s,t){return {x,y,s,t,px:0,py:0,lean:0,shrug:0,sq:0,turn:0,look:[0,0],tilt:0,hbob:0,m:'smile',mo:.8,brow:0,angry:0,blink:blinkAt(t)}}
function mixPose(a,b,k){const o={...a};for(const key in b){const va=a[key],vb=b[key];
 if(typeof vb=='number'&&typeof va=='number')o[key]=lerp(va,vb,k);
 else if(Array.isArray(vb)&&Array.isArray(va))o[key]=vb.map((v,i)=>lerp(va[i],v,k));
 else if(va===undefined&&typeof vb=='number')o[key]=vb*k;
 else o[key]=k>.5?vb:va}return o}
function shiver(p,t,a=1){const r=osc(t,40);
 p.armsFront=1;p.hL=[92,-505+r*14*a];p.hR=[-96,-478-r*14*a];p.htL='open';p.htR='open';p.hrL=-135;p.hrR=-135;
 p.poleL=[-330,-300];p.poleR=[330,-300];p.shrug=.6*a;p.shiv=a;p.m='chatter';p.mo=a;p.brow=.6*a;p.angry=-.6*a;
 p.fL=[-52,-46];p.fR=[52,-46];p.lean=osc(t,13)*1.3*a;p.py=2+osc(t,71)*2.5*a;p.look=[osc(t,9)*.12,.1];return p}
const mouthW=(p,J)=>J.B2W((p.turn||0)*21,-830+(p.hbob||0)+(p.shrug||0)*14+98);
function crouchBase(x,y,s,t){const p=base(x,y,s,t);p.walkDir=1;p.turn=.5;p.kL=1;p.kR=1;p.fL=[48,-46];p.fR=[-52,-46];p.py=126;p.lean=10;return p}
/* ================= PRESETS (starting poses) ================= */
PRESETS.stand=(x,y,s,t)=>base(x,y,s,t);
PRESETS.crouch=(x,y,s,t)=>crouchBase(x,y,s,t);
/* ================= ACTION LIBRARY =================
   Every action: ACTIONS.name(p, lt, op, ctx) mutates the pose p (or returns a new one).
   All times in op are SCENE times (seconds). Tracks follow engine K() rules. World points are in stage px. */
const kk=(op,name,lt,def)=>op[name]==null?def:ev(op[name],lt,0,{});
const W2Bp=(p,w)=>solve(p).W2B(w[0],w[1]);
/* shiver: arms hug, chatter, body jitter. amp = track or number */
ACTIONS.shiver=(p,lt,op,ctx)=>shiver(p,ctx.t,kk(op,'amp',lt,1));
/* stomps: list [[t0,side],...] weight shift -> lift -> slam -> squash */
ACTIONS.stomps=(p,lt,op)=>{for(const [t0,sd] of op.list){const u=lt-t0;if(u<-.25||u>.9)continue;const k=sd<0?'L':'R';
 const sh=kv(u,[[-.25,0],[0,-sd*18],[.34,-sd*18],[.75,0]]),lift=kf(u,[[0,0],[.17,1,EZ.out],[.25,0,ei]]),imp=u>.25?decay(u-.25,1.6,7):0;
 p.px+=sh;p['f'+k]=[p['f'+k][0]+sd*8,p['f'+k][1]-lift*84];p['fr'+k]=-sd*lift*12;p.py+=-lift*8+Math.max(0,imp)*16;p.sq+=imp*.05;p.lean+=-sd*lift*3;p.shrug+=lift*.15}};
/* look track: eyes x/y tracks; mixIn [t0,dur] fades out the previous x; y used from yFrom on */
ACTIONS.look=(p,lt,op)=>{const lx=op.x?K(lt,op.x):0,ly=op.y?K(lt,op.y):p.look[1],mi=op.mixIn;
 p.look=[mi?p.look[0]*(1-cl((lt-mi[0])/mi[1]))+lx:lx,(op.yFrom==null||lt>op.yFrom)?ly:p.look[1]]};
/* pick an object up from the ground (world point) with one hand, crouching, then spring up and raise it */
ACTIONS.pickUpRaise=(p,lt,op)=>{const h=op.hand||'R',o=h=='R'?'L':'R',sd=h=='R'?1:-1;
 const cr=K(lt,op.cr),gw=K(lt,op.gw),up=K(lt,op.up);
 p.py+=cr*(op.crouch??150);p.lean+=K(lt,op.lean);p.sq+=K(lt,op.sq);
 const sp=cl(cr*1.2);p.fL=[lerp(-52,-84,sp),-46];p.fR=[lerp(52,92,sp),-46];
 const J=solve(p),grab=J.W2B(op.target[0],op.target[1]),raise=op.raise;
 const hg=[lerp(p['h'+h][0],grab[0],gw),lerp(p['h'+h][1],grab[1],gw)];p['h'+h]=[lerp(hg[0],raise[0],up),lerp(hg[1],raise[1],up)];
 p['pole'+h]=[sd*420,-260];p['ht'+h]=gw>.95?'fist':'open';p['hr'+h]=lerp(-80,0,gw);
 const oh=op.other||[-236,-430];p['h'+o]=[lerp(p['h'+o][0],oh[0],gw),lerp(p['h'+o][1],oh[1],gw)];p['pole'+o]=[-sd*420,-200];p['ht'+o]=lt>(op.fistAt??1e9)?'fist':'open';p['hr'+o]=lerp(-80,0,gw);
 if(op.lookDown&&lt<op.lookDown[0])p.look=op.lookDown[1];ctx_save(p,'up',up)};
function ctx_save(p,k,v){(p._tmp||(p._tmp={}))[k]=v}
/* proud hold after pickUpRaise: grin, brow wiggle, look track, small shake of the raised hand */
ACTIONS.proudHold=(p,lt,op)=>{const up=(p._tmp||{}).up??1,h=op.hand||'R',o=h=='R'?'L':'R';const a=op.otherFrom||[-236,-430],b=op.otherTo||[-170,-470];
 p['h'+o]=[lerp(a[0],b[0],up),lerp(a[1],b[1],up)];p.m='grin';p.mo=1;const w=op.wiggle||[5.2,5.9];
 p.brow=1.3+.25*Math.max(0,Math.sin((lt-w[0])*14))*cl((lt-w[0])*4)*cl((w[1]-lt)*4);p.angry=0;
 if(op.look)p.look=K(lt,op.look);
 const s0=op.shakeFrom??4.9,bz=cl((lt-s0)/.3);p['h'+h]=[p['h'+h][0]+Math.sin(lt*10)*9*bz,p['h'+h][1]+Math.cos(lt*10)*5*bz];p.shrug+=Math.max(0,Math.sin((lt-s0)*16))*.12*bz};
/* walk cycle in 3/4 view: feet planted (no skating), bob, lean, arm swing (near hand stays beside the body) */
function walkSpec(op){const st=op.step||110,n=op.steps||5,ds=op.s,x0=op.from;return {st,n,ds,x0,X:lt=>kf(lt,[[op.t[0],x0],[op.t[1],x0+n*st*ds,easeOf(op.ease)]])}}
function walkFoot(side,c,wa,STEP){const f=((c+(side<0?.5:0))%1+1)%1;let rel,lift=0,fr;
 if(f<.5){rel=STEP/2-f/.5*STEP;fr=f<.12?lerp(-12,0,f/.12):f>.36?lerp(0,20,(f-.36)/.14):0}
 else{const u=(f-.5)/.5;rel=-STEP/2+sio(u)*STEP;lift=Math.sin(Math.PI*Math.pow(u,.8))*48;fr=lerp(20,-12,eio(u))}
 return {x:side*22+rel,y:-46-lift*wa,fr:fr*wa}}
ACTIONS.walk=(p,lt,op)=>{const w=walkSpec(op);p.x=w.X(lt);p.s=w.ds;const c=(p.x-w.x0)/w.ds/(2*w.st),wa=K(lt,op.wa??1);
 p.walkDir=1;p.turn=op.turn??.55;p.kL=1;p.kR=1;
 ['L','R'].forEach(k=>{const f=walkFoot(k=='L'?-1:1,c,wa,w.st);p['f'+k]=[f.x,f.y];p['fr'+k]=f.fr});
 p.py=(9*(.5+.5*Math.cos(4*Math.PI*(c-.07)))-3)*wa;p.lean=(6+1.5*Math.sin(4*Math.PI*c))*wa;
 const sw=Math.cos(2*Math.PI*c)*wa,fR=-sw,fL=sw;p.farArm='L';
 /* v6: arms swing as pendulums from the shoulder (constant length 300/296 < reach: never straight, never folded) */
 {const aR=fR*(op.swingR??24)*R,aL=fL*(op.swingL??20)*R;p.hR=[146+300*Math.sin(aR),-612+300*Math.cos(aR)];p.hL=[-134+296*Math.sin(aL),-612+296*Math.cos(aL)];p.hrR=-fR*14;p.hrL=-fL*12};p.htR='open';p.htL='open';
 p.hbob=-3*Math.cos(4*Math.PI*c)*wa};
/* one settling step of a foot to body-x, with lift */
ACTIONS.stepTo=(p,lt,op)=>{const k=op.foot||'R',st=K(lt,op.k);p['f'+k]=[lerp(p['f'+k][0],op.x,st),p['f'+k][1]-Math.sin(st*Math.PI)*(op.lift??30)];p['fr'+k]=lerp(p['fr'+k]||0,0,st);if(op.zeroOther)p['fr'+(k=='R'?'L':'R')]=0};
/* warm both hands at a fire (world points), optional rubbing */
ACTIONS.warmHands=(p,lt,op)=>{const J=solve(p),pa=K(lt,op.pa),tog=K(lt,op.tog||0),r=op.rub;
 const rub=r&&lt>r[0]&&lt<r[1]?Math.sin((lt-r[0])*TAU*r[2])*cl((lt-r[0])*6)*cl((r[1]-lt)*6):0;
 const ra=op.rubAmp??12,tr=op.space=='body'?(x,y)=>[x,y]:J.W2B;/* v6: space:'body' = targets in body space (always inside reach) */
 const aR=tr(lerp(op.R[0][0],op.R[1][0],tog),lerp(op.R[0][1],op.R[1][1],tog)+rub*ra),aL=tr(lerp(op.L[0][0],op.L[1][0],tog),lerp(op.L[0][1],op.L[1][1],tog)-rub*ra);if(op.frontAt!=null&&pa>op.frontAt){p.farArm=null;p.armOrder='LR'}
 p.hR=[lerp(p.hR[0],aR[0],pa),lerp(p.hR[1],aR[1],pa)];p.hL=[lerp(p.hL[0],aL[0],pa),lerp(p.hL[1],aL[1],pa)];
 p.hrR=lerp(p.hrR,lerp(-95,-20,tog),pa);p.hrL=lerp(p.hrL,lerp(-95,-20,tog),pa);
 const pR=op.poleR||[200,-100],pL=op.poleL||[180,-120],qR=op.poleR0||[384,-372],qL=op.poleL0||[-384,-372];
 p.poleR=[lerp(qR[0],pR[0],pa),lerp(qR[1],pR[1],pa)];p.poleL=[lerp(qL[0],pL[0],pa),lerp(qL[1],pL[1],pa)];if(op.look)p.look=op.look};
/* happy bounce: eyes closed smile, sway, blush, shrug up */
ACTIONS.joy=(p,lt,op)=>{const a=op.at,j=cl((lt-a)/.3);p.happy=j>.5?1:0;p.m='grin';p.mo=1;p.blushX=.3*j;p.px+=Math.sin((lt-a)*TAU*1.3)*9*j;p.tilt=Math.sin((lt-a)*TAU*1.3+.8)*6*j;
 p.shrug=kv(lt,[[a,0],[a+.3,.4,EZ.over],[a+.9,.4],[a+1.3,.1]]);p.brow=.8};
/* put hands at world points (optional save as named anchors in ctx.v) */
ACTIONS.handsTo=(p,lt,op,ctx)=>{const J=solve(p);for(const k of ['L','R'])if(op[k]){const b=op.space=='body'?[...op[k]]:J.W2B(op[k][0],op[k][1]);p['h'+k]=b;if(op.save)ctx.v[op.save+k]=b;if(op.hr!=null)p['hr'+k]=op.hr;if(op['pole'+k])p['pole'+k]=op['pole'+k]}};
/* reach from a saved anchor to a world object, grab (fist), lift to a body point */
ACTIONS.reachGrabLift=(p,lt,op,ctx)=>{const h=op.hand||'R',J=solve(p),g=J.W2B(op.grab[0],op.grab[1]),f=ctx.v[op.from]||p['h'+h],rch=K(lt,op.rch),lf=K(lt,op.lf);
 let q=[lerp(f[0],g[0],rch),lerp(f[1],g[1],rch)];q=[lerp(q[0],op.to[0],lf),lerp(q[1],op.to[1],lf)];p['h'+h]=q;p['ht'+h]=lt>op.fistAt?'fist':'open';
 p['hr'+h]=lerp(op.hr?op.hr[0]:-95,op.hr?op.hr[1]:0,cl(rch));if(op.pole)p['pole'+h]=op.pole};
/* rest a hand on a knee */
ACTIONS.handToKnee=(p,lt,op,ctx)=>{const h=op.hand||'L',J=solve(p),kn=J.R2B(...J.legs[op.knee||'L'].e),f=ctx.v[op.from]||p['h'+h],k=K(lt,op.k),o=op.off||[-10,-50];
 p['h'+h]=[lerp(f[0],kn[0]+o[0],k),lerp(f[1],kn[1]+o[1],k)];p['hr'+h]=lerp(op.hr?op.hr[0]:-95,op.hr?op.hr[1]:-30,k);if(op.pole)p['pole'+h]=op.pole};
/* blend a hand toward a body point */
ACTIONS.handBlend=(p,lt,op)=>{const h=op.hand||'R',k=K(lt,op.k);p['h'+h]=[lerp(p['h'+h][0],op.to[0],k),lerp(p['h'+h][1],op.to[1],k)]};
/* gaussian pulses: pset fields to pulse*value, padd pulse*value (names differ from the generic set/add ops) */
ACTIONS.pulses=(p,lt,op)=>{const w=op.w||.06,s=op.times.map(q=>Math.exp(-Math.pow((lt-q)/w,2))).reduce((a,b)=>a+b,0);
 for(const k in op.pset||{})p[k]=s*op.pset[k];for(const k in op.padd||{})p[k]=(p[k]||0)+s*op.padd[k]};
/* pull the hand back to a body point, then thrust to a world point (saved as op.save) */
ACTIONS.pullReach=(p,lt,op,ctx)=>{const h=op.hand||'R',J=solve(p),wt=J.W2B(op.world[0],op.world[1]);if(op.save)ctx.v[op.save]=wt;
 if(lt>op.from){const pb=K(lt,op.pb),rf=K(lt,op.rf);p['h'+h]=[lerp(lerp(p['h'+h][0],op.back[0],pb),wt[0],rf),lerp(lerp(p['h'+h][1],op.back[1],pb),wt[1],rf)]}};
/* big take: jump back onto the butt, eyes pop, hair lifts (rigid), one hand flies up. Times relative to op.at */
ACTIONS.jumpBackTake=(p,lt,op,ctx)=>{if(lt<=op.at)return;const u=lt-op.at,ft=ctx.v[op.from]||p.hR;
 p.eyeS=kv(u,[[0,1],[.07,1.45,EZ.snap],[.5,1.4],[.9,1.05,EZ.soft]]);p.pr=u<.8?8:14;p.brow=kv(u,[[0,1],[.07,2.2,EZ.snap],[.8,1.8],[1.2,1]]);p.browL=0;p.browR=0;p.m=u<.9?'o':'grin';p.mo=1;p.hairUp=kv(u,[[0,0],[.07,1.4,EZ.snap],[.7,.4],[1.1,0]]);
 p.px=kv(u,[[0,0],[.22,-96,EZ.snap],[.3,-90,EZ.soft]]);p.lean=kv(u,[[0,26],[.16,-24,EZ.snap],[.45,-12,EZ.soft],[.9,-6]]);
 p.py=kv(u,[[0,136],[.14,96,EZ.out],[.32,182,EZ.in],[.42,170,EZ.soft]]);p.sq=kv(u,[[.3,0],[.36,.035,EZ.snap],[.5,-.01],[.62,0]]);
 p.fL=[kv(u,[[0,48],[.2,120],[.45,120]]),kv(u,[[0,-46],[.2,-150,EZ.out],[.42,-46,EZ.in]])];p.frL=kv(u,[[0,0],[.2,-30],[.42,-8]]);
 p.hR=[kv(u,[[0,ft[0]],[.2,300,EZ.snap]]),kv(u,[[0,ft[1]],[.2,-640,EZ.snap],[1.5,-690]])];
 const up=[-250,-770];p.hL=[kv(u,[[0,p.hL[0]],[.09,-230,EZ.out],[.18,up[0],EZ.out],[.9,up[0]],[1.3,-210]]),kv(u,[[0,p.hL[1]],[.09,-430,EZ.out],[.18,up[1],EZ.out],[.9,up[1]],[1.3,-470]])];p.htL='open';p.hrL=0;p.poleL=[-400,-500];
 p.look=u<.9?[.6,-.1]:[-.25,0];p.turn=u<.9?.5:.3;
 if(u>.95){p.shrug=.15*Math.max(0,Math.sin((u-.95)*15));p.blushX=.2}};
/* slow idle sway: [base, amp, Hz] for py and px */
ACTIONS.sway=(p,lt,op)=>{const a=op.py||[0,3,.4],b=op.px||[0,4,.2];p.py=a[0]+Math.sin(lt*TAU*a[2])*a[1];p.px=b[0]+Math.sin(lt*TAU*b[2])*b[1]};
/* inspect an object held in hand L with a magnifier in hand R. Saves lens world centre in ctx.v.lens */
ACTIONS.inspectLens=(p,lt,op,ctx)=>{const show=K(lt,op.show),A=op.hL[0],B=op.hL[1];
 p.hL=[lerp(A[0],B[0],show),lerp(A[1],B[1],show)];p.htL='fist';p.poleL=op.poleL||[-300,-1100];
 const J=solve(p),bf=J.B2W(...wristPt(J,'L',0,40)),s=p.s,ba=op.BA*R,along=K(lt,op.along),foc=K(lt,op.foc),t=ctx.t;
 const lc=[bf[0]+Math.cos(ba)*along*s+nz(t*2.3)*3,bf[1]+Math.sin(ba)*along*s-foc*8-34*s+nz(t*2.9+5)*3];ctx.v.lens=lc;
 const ha=op.HA*R,rw=[lc[0]+Math.cos(ha)*op.LL*s,lc[1]+Math.sin(ha)*op.LL*s],rb=J.W2B(...rw);
 const off=K(lt,op.off),rest=op.rest||[160,-320];p.hR=[lerp(rb[0],rest[0],off),lerp(rb[1],rest[1],off)];p.htR=off>.5?'open':'fist';p.poleR=op.poleR||[300,-260]};
/* head nod: whole face plate + head bob (rigid head) */
ACTIONS.nod=(p,lt,op)=>{const n=K(lt,op.k);p.nod=n;p.hbob+=n*(op.hbob??18);p.look=[p.look[0],p.look[1]+n*(op.look??.5)];p.lean+=n*(op.lean??2)};
/* shrug with anticipation/overshoot (AOS), palms turn up. saves sh in ctx.v.sh */
ACTIONS.shrug=(p,lt,op,ctx)=>{const sh=AOS(cl((lt-op.t0)/op.dur))*(op.amount??1);ctx.v.sh=sh;const a=op.from||[150,-312],b=op.to||[268,-548];
 p.shrug=sh;p.hL=[lerp(-a[0],-b[0],sh),lerp(a[1],b[1],sh)];p.hR=[lerp(a[0],b[0],sh),lerp(a[1],b[1],sh)];p.poleL=[-420,-420];p.poleR=[420,-420];
 p.hrL=lerp(0,op.hr??-70,cl(sh));p.hrR=lerp(0,op.hr??-70,cl(sh));p.tilt=-8*sh;p.browL=1.1*cl(sh);p.browR=-.25*cl(sh);p.py=-6*sh;p.lean=-1.5*sh};
ACTIONS.relaxShrug=(p,lt,op,ctx)=>{const relax=K(lt,op.k),sh=ctx.v.sh||0,a=op.rest||[150,-312];p.shrug*=relax;
 p.hL=[lerp(-a[0],p.hL[0],relax),lerp(a[1],p.hL[1],relax)];p.hR=[lerp(a[0],p.hR[0],relax),lerp(a[1],p.hR[1],relax)];
 const uw=op.upHands?cl((sh-.3)/.45)*cl((relax-.6)/.25):0;if(uw>0){p.htL='up';p.htR='up';p.upWL=uw;p.upWR=uw}};
/* talking mouth between [from,to] */
ACTIONS.talk=(p,lt,op)=>{if(lt>op.from&&lt<op.to){p.m=op.m||'o';p.mo=(op.base??.45)+(op.amp??.4)*Math.abs(Math.sin((lt-op.from)*(op.rate??7.5)))}};
/* blend into the shiver loop pose (used to close a loop exactly on scene 1's first frame) */
ACTIONS.toShiverLoop=(p,lt,op,ctx)=>{const k=K(lt,op.k),d=ctx.sc.spec.dave;if(lt<=op.from)return;const s0=shiver(base(d.x,d.y,d.s,ctx.t),ctx.t,1);
 let q=mixPose(p,s0,cl(k));if(k>1)q=mixPose(s0,{hL:[s0.hL[0]+(k-1)*30,s0.hL[1]],hR:[s0.hR[0]-(k-1)*30,s0.hR[1]]},1);if(lt>=op.end)q=s0;return q};
