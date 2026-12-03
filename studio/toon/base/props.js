/* ===== TOON BASE – props.js: reusable objects (bones, fire, mammoth, hut, snow, clouds, lens, ...) ===== */
function bonePath(L,w){const r=w*.62,hl=L/2;return `M${-hl+r*.6} ${-w*.42}L${hl-r*.6} ${-w*.42}C${hl-r*.2} ${-w*1.25} ${hl+r*1.5} ${-w*1.2} ${hl+r*.75} ${-w*.05}C${hl+r*1.5} ${w*1.2} ${hl-r*.2} ${w*1.25} ${hl-r*.6} ${w*.42}L${-hl+r*.6} ${w*.42}C${-hl+r*.2} ${w*1.25} ${-hl-r*1.5} ${w*1.2} ${-hl-r*.75} ${w*.05}C${-hl-r*1.5} ${-w*1.2} ${-hl+r*.2} ${-w*1.25} ${-hl+r*.6} ${-w*.42}Z`}
function bone(x,y,rot,L=120,w=26,burnt=0,lw=6){const b=burnt?C.burn:C.bone,b2=burnt?C.burn2:C.bone2;let inner='';
 if(burnt){for(let i=0;i<3;i++)inner+=`<circle cx="${(i-1)*L*.28}" cy="${(i%2?-1:1)*w*.15}" r="${w*.22}" fill="url(#ember)" opacity="${.55+.45*Math.sin(BOIL*.9+i*2+x)}"/>`;inner+=line(`M${-L*.3} ${-w*.1} l${L*.08} ${w*.25} l${L*.06} ${-w*.2}`,2.5,'#1a1312',.8)}
 else inner=`<path d="M${-L*.32} ${-w*.18}L${L*.32} ${-w*.18}" stroke="#fff" stroke-width="${w*.2}" stroke-linecap="round" opacity=".7"/>`;
 return `<g transform="translate(${x},${y}) rotate(${rot})">${cel(bonePath(L,w),b,b2,{w:lw,off:[-3,-w*.35],inner})}</g>`}
function cloud(x,y,s,col='#fff',sh='#dbe5f3',ink='#8b9cc0'){const id=uid(),cs=[[-110,10,60],[-50,-26,78],[30,-40,90],[100,-6,66],[150,20,46],[-150,26,40],[0,22,70],[80,26,56],[-90,30,50]];
 const C1=cs.map(c=>`<circle cx="${c[0]}" cy="${c[1]}" r="${c[2]}"/>`).join('');
 return `<g transform="translate(${fx(x)},${fx(y)}) scale(${s})"><g fill="${ink}" stroke="${ink}" stroke-width="10">${C1}</g><clipPath id="${id}">${C1}</clipPath><g clip-path="url(#${id})"><rect x="-220" y="-150" width="440" height="300" fill="${col}"/><ellipse cx="0" cy="70" rx="210" ry="50" fill="${sh}"/><ellipse cx="-20" cy="-70" rx="90" ry="34" fill="#fff" opacity=".6"/></g></g>`}
function mountains(y,pts,fill,ink,capc='#fff',sd=0,capMin=280){const P=[[-900,y+600],...pts.map(q=>[q[0],y-q[1]]),[2000,y+600]];const d=smooth(P);const id=uid();
 let caps='';pts.forEach((q,i)=>{if(q[1]>capMin){const cx=q[0],cy=y-q[1];caps+=`<path d="${smooth(wob([[cx-70,cy+70],[cx-40,cy-12],[cx,cy-40],[cx+40,cy-12],[cx+70,cy+70],[cx+40,cy+52],[cx+18,cy+78],[cx-8,cy+56],[cx-36,cy+80]],2,i+sd))}" fill="${capc}"/>`}});
 return `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${ink}" transform="translate(2,4)" stroke="${ink}" stroke-width="7"/><path d="${d}" fill="${fill}"/><g clip-path="url(#${id})">${caps}<path d="${d}" fill="#000" opacity=".10" transform="translate(-60,0)"/></g><path d="${d}" fill="none" stroke="${ink}" stroke-width="6"/>`}
function hills(y,amp,fill,ink,sd,shade='#c5d8ee'){const P=[[-900,y+900]];for(let i=0;i<=10;i++){P.push([-900+i*290,y-amp*(.5+.5*Math.sin(i*1.9+sd))])}P.push([2000,y+900]);const d=smooth(P);const id=uid();
 let sp='';for(let i=0;i<14;i++){const xx=-300+hash(i+sd)*1700,yy=y+40+hash(i*3+sd)*300,tw=.5+.5*Math.sin(BOIL*.8+i*2);sp+=`<path d="M${fx(xx)} ${fx(yy-9*tw)} L${fx(xx+3)} ${fx(yy)} L${fx(xx)} ${fx(yy+9*tw)} L${fx(xx-3)} ${fx(yy)}Z M${fx(xx-9*tw)} ${fx(yy)} L${fx(xx)} ${fx(yy-3)} L${fx(xx+9*tw)} ${fx(yy)} L${fx(xx)} ${fx(yy+3)}Z" fill="#fff" opacity=".9"/>`}
 return `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${ink}" transform="translate(2,4)" stroke="${ink}" stroke-width="8"/><path d="${d}" fill="${fill}"/><g clip-path="url(#${id})"><path d="${d}" fill="${shade}" opacity=".7" transform="translate(70,60)"/><path d="${d}" fill="${fill}" transform="translate(40,90)" opacity=".8"/>${sp}</g><path d="${d}" fill="none" stroke="${ink}" stroke-width="6.5"/>`}
function smoke(x,y,t,n=6,sc=1,col='#9b8fa8'){let g='';for(let i=0;i<n;i++){const k=((t*.18)+i/n)%1,px=x+Math.sin(k*5+i)*40*sc+k*60*sc,py=y-k*520*sc,r=(18+k*70)*sc;
 g+=`<path d="${smooth(wob(ell(px,py,r,r*.85,9,.2,i*7),1,i))}" fill="${col}" opacity="${fx(.55*(1-k)*cl(k*6))}"/>`}return g}
function puff(x,y,k,sc=1){if(k<=0||k>=1)return'';const r=(14+k*40)*sc;return `<path d="${smooth(ell(x+40*sc+k*90*sc,y+10*sc-k*60*sc,r,r*.8,9,.25,3))}" fill="#fff" opacity="${fx(.85*(1-k))}" stroke="#a9bcd6" stroke-width="3"/>`}
function hut(x,y,s,t){let g=`<g transform="translate(${x},${y}) scale(${s})">`;
 const dome=smooth(wob([[-260,0],[-250,-120],[-190,-240],[-90,-300],[0,-312],[90,-300],[190,-240],[250,-120],[260,0]],2,5));
 g+=cel(dome,'#9b6a44','#6d452c',{w:7,off:[-24,-10],hi:[-80,-240,90,30],hio:.3,inner:
  [[-190,-230],[-120,-280],[-40,-305],[40,-305],[120,-280],[190,-230]].map((q,i)=>`<g transform="translate(${q[0]},${q[1]+70}) rotate(${(i-2.5)*18})">${cel(bonePath(130,20),C.bone,C.bone2,{w:5,off:[-2,-6]})}</g>`).join('')+
  [-200,-130,130,200].map((xx,i)=>`<g transform="translate(${xx},-110) rotate(${90+(i<2?-12:12)})">${cel(bonePath(150,22),C.bone,C.bone2,{w:5,off:[-2,-6]})}</g>`).join('')});
 // mandible ring at base
 for(let i=0;i<9;i++){const xx=-232+i*58;g+=cel(`M${xx-30} 4 Q${xx-26} -54 ${xx} -60 Q${xx+26} -54 ${xx+30} 4 Q${xx+14} -26 ${xx} -28 Q${xx-14} -26 ${xx-30} 4Z`,C.bone,C.bone2,{w:5,off:[-3,-4]})}
 // door + tusk arch
 g+=cel(`M-74 2 Q-80 -150 0 -158 Q80 -150 74 2Z`,'#3a1d12','#2a140c',{w:7,inner:`<ellipse cx="0" cy="-40" rx="80" ry="110" fill="url(#door)" opacity="${.75+.25*nz(t*6)}"/>`});
 g+=cel(tube([[-96,6],[-112,-110],[-70,-200],[-8,-226]],[42,36,28,16]),C.tusk,C.tusk2,{w:6,off:[-6,-4]})+cel(tube([[96,6],[112,-110],[70,-200],[8,-226]],[42,36,28,16]),C.tusk,C.tusk2,{w:6,off:[-6,-4]});
 return g+`</g>`}
function macro(t,lt){let g=`<rect x="-300" y="-300" width="1700" height="2500" fill="url(#macroBg)"/>`;
 // huge burned bone surface with spongy texture
 g+=`<linearGradient id="mb" x1="0" x2="1"><stop offset="0" stop-color="#efdcb4"/><stop offset=".35" stop-color="#b89a7a"/><stop offset=".6" stop-color="#5e4a44"/><stop offset="1" stop-color="#2a201f"/></linearGradient><g transform="translate(540,880) rotate(-18) scale(4.6)">${cel(bonePath(240,58),'url(#mb)','#3a2d2b',{w:3,off:[-3,-10]})}</g>`;
 for(let i=0;i<40;i++){const x=hash(i*3.1)*900+90,y=hash(i*5.3)*700+560;g+=`<ellipse cx="${fx(x)}" cy="${fx(y)}" rx="${fx(10+hash(i)*26)}" ry="${fx(8+hash(i*2)*18)}" fill="#2a1d1a" opacity=".55" transform="rotate(${fx(hash(i*9)*90)} ${fx(x)} ${fx(y)})"/>`}
 g+=line('M180 700 q60 40 40 110 q-10 60 60 90 M640 560 q-40 80 20 130 q50 40 10 110 M820 980 q-60 30 -40 100',7,'#140f0e',.9);
 for(let i=0;i<9;i++){const x=hash(i*7.7)*800+140,y=hash(i*2.9)*600+600;g+=`<circle cx="${fx(x)}" cy="${fx(y)}" r="${fx(40+20*Math.sin(t*3+i))}" fill="url(#ember)" opacity="${fx(.5+.4*Math.sin(t*4+i*2))}"/>`}
 for(let i=0;i<7;i++){const k=(t*.4+i/7)%1;g+=`<circle cx="${fx(200+hash(i)*700+Math.sin(t+i)*40)}" cy="${fx(1300-k*800)}" r="${fx(10*(1-k)+3)}" fill="#ffd98a" opacity="${fx(1-k)}"/>`}
 return g}
/* ================= WORLD (v4: everything alive, loop-periodic) ================= */
function deadTree(x,y,s,t,col='#6b4a33',droop=0){const sw=osc(t,20)*3+osc(t,7)*2;
 const tr=tube([[0,0],[8,-90],[-6,-180],[sw+4,-260]],[34,26,18,9]);const b1=tube([[-2,-150],[-48,-196],[-62+sw,-236]],[14,9,5]);
 const b2=tube([[0,0],[42,-30],[62+sw,-66]],[13,8,5]);
 return `<g transform="translate(${x},${y}) scale(${s})">${cel(tr,col,'#4a3020',{w:6,off:[-4,0]})}${cel(b1,col,'#4a3020',{w:5,off:[0,0]})}<g transform="translate(4,-110) rotate(${fx(droop)})">${cel(b2,col,'#4a3020',{w:5,off:[0,0]})}</g><ellipse cx="4" cy="4" rx="46" ry="12" fill="#1d2550" opacity=".15"/></g>`}
/* mammoth with a real walk cycle (diagonal gait, knees, body bob, trunk wave, ear flap, tail) */
function mammoth(x,y,s,t,o={}){const ph=t*Wn(o.cyc||15)+(o.ph||0),fur=o.fur||C.fur,fur2=o.fur2||C.fur2,ink=o.ink||INK,lw=o.lw||7,S=o.stride||70;
 const bb=-Math.abs(Math.cos(ph))*7+3;
 const leg=(lx,off,dk,front)=>{const f=((ph/TAU+off)%1+1)%1;let rel,lift=0;
  if(f<.6){rel=S/2-f/.6*S}else{const u=(f-.6)/.4;rel=-S/2+sio(u)*S;lift=Math.sin(u*Math.PI)*34}
  const H=[lx,-150+bb*.6],A=[lx-rel,-14-lift],G=ik2(H,A,78,74,[lx+(front?60:-60)*-1,-80]);
  return cel(tube([H,G.e,A],[88,80,76]),dk?fur2:fur,dk?'#4d2a18':fur2,{w:lw,ink,off:[-6,-4]})+`<ellipse cx="${fx(A[0])}" cy="${fx(A[1]+4)}" rx="40" ry="11" fill="#e9dcc0" stroke="${ink}" stroke-width="4"/>`};
 let g=`<g transform="translate(${fx(x)},${fx(y)}) scale(${s*(o.flip||1)},${s})"><ellipse cx="0" cy="0" rx="200" ry="26" fill="#1d2550" opacity=".18"/>`;
 g+=leg(95,.5,1,0)+leg(-75,0,1,1);
 g+=`<g transform="translate(0,${fx(bb)}) rotate(${fx(Math.sin(ph*2)*1.2)} 0 -200)">`;
 const tl=Math.sin(ph*2+1)*14;g+=line(`M180 -230 q${fx(26+tl*.3)} ${fx(20+tl)} ${fx(16+tl)} 60`,10,ink)+line(`M180 -230 q${fx(26+tl*.3)} ${fx(20+tl)} ${fx(16+tl)} 60`,4,fur);
 const BP=[[-150,-200],[-120,-300],[-40,-340],[60,-338],[150,-300],[196,-220],[190,-140],[150,-120],[110,-110],[80,-124],[50,-108],[20,-122],[-10,-108],[-40,-122],[-70,-108],[-100,-124],[-140,-120],[-160,-160]];
 g+=cel(smooth(wob(BP,1.6,o.sd||1)),fur,fur2,{w:lw,ink,off:[-20,-14],hi:[-10,-300,90,26],hio:.35,inner:line('M-60 -260 q20 20 0 40 M30 -280 q20 20 0 40 M110 -250 q20 20 0 40',5,fur2,.8)});
 g+=leg(110,0,0,0)+leg(-60,.5,0,1);
 g+=`<g transform="translate(-150,-250) rotate(${fx(Math.sin(ph*2+.6)*3)})">`;
 const ear=Math.sin(ph*2+2)*10;g+=`<g transform="rotate(${fx(ear)} 40 -40)">`+cel(smooth(ell(52,-10,34,44,9,.1,2)),fur2,'#4d2a18',{w:lw-1,ink,off:[0,0]})+`</g>`;
 const tw=k=>Math.sin(ph-k*1.3)*(6+k*7);
 g+=cel(tube([[-30,30],[-70+tw(0),90],[-74+tw(1),160],[-50+tw(2)*1.4,192],[-26+tw(3)*1.6,178]],[74,58,40,28,22]),fur,fur2,{w:lw,ink,off:[-8,-4],inner:line('M-90 80 h30 M-96 110 h28 M-92 140 h24',4,fur2,.7)});
 g+=cel(smooth(wob([[-70,-60],[-20,-120],[50,-110],[90,-40],[70,40],[0,70],[-70,50],[-96,-6]],1.4,(o.sd||1)+1)),fur,fur2,{w:lw,ink,off:[-12,-10],hi:[-10,-80,40,18],hio:.4});
 g+=`<ellipse cx="-38" cy="-26" rx="13" ry="16" fill="#fff" stroke="${ink}" stroke-width="4"/><circle cx="-41" cy="-23" r="8" fill="${INK}"/><circle cx="-38" cy="-27" r="3" fill="#fff"/>`+line('M-56 -50 q16 -8 30 0',5,ink);
 g+=cel(tube([[-38,44],[-80,80],[-120,50],[-126,10]],[30,26,20,12]),C.tusk,C.tusk2,{w:lw-1,ink,off:[0,-4]});
 return g+`</g></g></g>`}
/* fluid flame tongue: waves travel up the body */
function tongue(bx,w,h,t,i,col,ink){const N=9,Lp=[],Rp=[];for(let j=0;j<=N;j++){const u=j/N,hw=w*1.15*Math.sin(Math.PI*(.2+.8*u))*Math.pow(1-u,.4)*(1+.12*Math.sin(u*9-t*14+i));
  const cx=bx+Math.pow(u,1.3)*(w*.9*Math.sin(u*3.4-t*8.5+i*1.7)+w*.7*nz(t*1.7+i*3.1)),y=-u*h;Lp.push([cx-hw,y]);Rp.push([cx+hw,y])}
 const P=[[bx,w*.3],...Lp.slice(0,N),Lp[N],...Rp.slice(0,N).reverse()];const d=smooth(P);
 return ink?`<path d="${d}" fill="${col}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>`:`<path d="${d}" fill="${col}"/>`}
function fire(x,y,s,t,int=1,pile=1){let g=`<g transform="translate(${fx(x)},${fx(y)}) scale(${s})">`;
 g+=`<ellipse cx="0" cy="10" rx="190" ry="38" fill="url(#ash)" stroke="${INK}" stroke-width="6"/>`;
 if(pile)g+=bone(-60,0,-14,150,26,1)+bone(60,2,16,150,26,1);
 const T=[[-62,44,.8],[52,42,.85],[0,60,1.05],[-24,38,.75],[30,34,.72]];
 const lay=(sc,col,ink)=>T.map((q,i)=>{const hh=(170+70*nz(t*2.6+i*7))*q[2]*int*sc;return tongue(q[0]*sc,q[1]*sc*(1+.12*int),hh,t,i,col,ink)}).join('');
 g+=lay(1,'#ee5a24',1)+lay(.78,'#ff8f2e',0)+lay(.56,'#ffc94a',0)+lay(.32,'#fff4c2',0);
 if(pile)g+=bone(-20,8,8,120,22,1)+bone(28,12,-24,110,22,1);
 for(let i=0;i<12;i++){const sp=.55*(1+i%3*.3),k=((t*sp+hash(i)*7)%1),px=(hash(i)-.5)*140+Math.sin(k*6+i)*40*k+nz(t+i)*20*k,py=-90-k*400*int;g+=`<circle cx="${fx(px)}" cy="${fx(py)}" r="${fx(7*(1-k)+2)}" fill="#ffe28a" opacity="${fx(1-k)}"/>`}
 return g+`</g>`}
function fireGlow(x,y,r,t,a=1){const f=1+nz(t*5)*.06+nz(t*13)*.03;return `<circle cx="${x}" cy="${y}" r="${fx(r*f)}" fill="url(#glow)" opacity="${a}" style="mix-blend-mode:screen"/>`}
/* snow with gusting wind (periodic over the loop) */
const windX=t=>70*osc(t,2,.5)+38*osc(t,5,1.7)+16*osc(t,11,.3);
function snow(t,n,lay,col){let g='';const sp=[1,2,3][lay],rr=[5,9,15][lay];for(let i=0;i<n;i++){const s0=hash(i*13.7+lay*91),x0=hash(i*7.3+lay*17)*1300-110;
 const y=((s0*2400+2400*sp*(t/D))%2400)-300,x=x0+windX(t+s0*2)*(lay+1)*.9+Math.sin(t*Wn(30+(i%5)*4)+i)*16*(lay+1);g+=`<circle cx="${fx(x)}" cy="${fx(y)}" r="${fx(rr*(.7+s0*.6))}" fill="url(#flake)" opacity="${col||.9}"/>`}return g}
/* breath puff from a world point */
function breath(x,y,k,sc=1,dir=1){if(k<=0||k>=1)return'';let g='';for(let j=0;j<3;j++){const kk=cl(k*1.25-j*.12);if(kk<=0||kk>=1)continue;const r=(10+eo(kk)*38+j*6)*sc;
 g+=`<path d="${smooth(ell(x+dir*(30+eo(kk)*110+j*18)*sc,y+(6-eo(kk)*70-j*10)*sc,r,r*.8,9,.25,3+j))}" fill="#fff" opacity="${fx(.8*(1-kk))}" stroke="#a9bcd6" stroke-width="3"/>`}return g}
function burst(cx,cy,k,r0=70,n=9,col='#ffd23c'){let g='';for(let i=0;i<n;i++){const a=i/n*TAU+.3,r1=r0+k*r0,r2=r1+(50*(1-k)+8);
 const d=`M${fx(cx+Math.cos(a)*r1)} ${fx(cy+Math.sin(a)*r1)} L${fx(cx+Math.cos(a)*r2)} ${fx(cy+Math.sin(a)*r2)}`;g+=line(d,13,INK,1-k)+line(d,6,col,1-k)}return g}
function snowPuff(x,y,k,sc=1){if(k<=0||k>=1)return'';let g='';for(let i=0;i<7;i++){const a=Math.PI*(1.05+i/6*.9),r=eo(k)*90*sc,rr=(14+eo(k)*14)*sc*(1-k*.5);
 g+=`<circle cx="${fx(x+Math.cos(a)*r)}" cy="${fx(y+Math.sin(a)*r*.55-k*20*sc)}" r="${fx(rr)}" fill="#fff" stroke="#a9bcd6" stroke-width="3" opacity="${fx(1-k)}"/>`}return g}
/* small extra props */
function charcoal(x,y,rot=0,sd=0,s=1){return `<g transform="translate(${fx(x)},${fx(y)}) rotate(${rot}) scale(${s})">${cel(smooth(wob([[-14,-7],[2,-11],[15,-4],[12,7],[-3,10],[-15,4]],.6,sd+7)),'#2b2321','#121010',{w:4,off:[-2,-3],inner:line('M-9 -2 L9 -4 M-7 3 L8 2',1.8,'#4a3f3b',.9)})}</g>`}
function snowMound(x,y){return `<path d="${smooth(wob([[x-52,y+6],[x-30,y-14],[x,y-20],[x+30,y-14],[x+52,y+6]],1,2),false)}Z" fill="#f4f9ff" stroke="#7f9cc4" stroke-width="4"/>`}
function lensHandle(LL){return `<g>${line(`M0 0 L${LL-62} 0`,26,INK)}${line(`M0 0 L${LL-62} 0`,14,'#9a6a38')}</g>`}
function questionMark(x,y,s,rot){return `<g transform="translate(${fx(x)},${fx(y)}) rotate(${fx(rot)}) scale(${fx(s*1000)/1000})"><text x="0" y="0" font-family="Inter Display" font-weight="900" font-size="200" text-anchor="middle" fill="#ffd23c" stroke="${INK}" stroke-width="16" paint-order="stroke" stroke-linejoin="round">?</text></g>`}
/* ================= PROP REGISTRY (used by story JSON layers) =================
   every prop: PROPS.type(spec, ctx) -> svg string. ctx = {lt,t,p,v,c,J,sc}. Any field may be a track or "=expr".
   common field: when:[a,b,'()'] visibility window (scene time). */
const E=(x,ctx,d)=>x==null?d:ev(x,ctx.lt,ctx.t,ctx.v);
PROPS.dave=(o,ctx)=>dave(ctx.p,ctx.J);
PROPS.bone=(o,ctx)=>bone(E(o.x,ctx),E(o.y,ctx),E(o.rot,ctx,0),E(o.L,ctx,120),E(o.w,ctx,26),E(o.burnt,ctx,0),E(o.lw,ctx,6));
PROPS.charcoal=(o,ctx)=>charcoal(E(o.x,ctx),E(o.y,ctx),E(o.rot,ctx,0),o.seed||0,E(o.s,ctx,1));
PROPS.tree=(o,ctx)=>deadTree(o.x,o.y,o.s||1,ctx.t,o.col||'#6b4a33',E(o.droop,ctx,0));
PROPS.mound=(o,ctx)=>snowMound(o.x,o.y);
PROPS.hut=(o,ctx)=>hut(o.x,o.y,o.s||1,ctx.t);
PROPS.smoke=(o,ctx)=>smoke(o.x,o.y,ctx.t,o.n||6,o.s||1,o.col||'#9b8fa8');
PROPS.fire=(o,ctx)=>fire(E(o.x,ctx),E(o.y,ctx),E(o.s,ctx,1),ctx.t,E(o.int,ctx,1),o.pile??1);
PROPS.fireGlow=(o,ctx)=>fireGlow(E(o.x,ctx),E(o.y,ctx),E(o.r,ctx,500),ctx.t,E(o.a,ctx,1));
PROPS.ellipse=(o,ctx)=>`<ellipse cx="${E(o.cx,ctx)}" cy="${E(o.cy,ctx)}" rx="${E(o.rx,ctx)}" ry="${E(o.ry,ctx)}" fill="${o.fill||'#000'}" opacity="${E(o.opacity,ctx,1)}"/>`;
PROPS.tint=(o,ctx)=>`<rect x="-200" y="-200" width="1480" height="2400" fill="${o.fill}" opacity="${fx(E(o.opacity,ctx,.08)*1000)/1000}"/>`;
PROPS.snow=(o,ctx)=>snow(ctx.t,o.n,o.lay||0,o.col);
PROPS.snowPuff=(o,ctx)=>snowPuff(E(o.x,ctx),E(o.y,ctx),(ctx.lt-o.at)/(o.dur||.6),o.s||1);
/* puffs under feet after stomps: list [[t0,side]], delay, dur */
PROPS.footPuffs=(o,ctx)=>{let g='';for(const [t0,sd] of o.list){const k=ctx.J.legs[sd<0?'L':'R'].A,w=ctx.J.R2W(k[0],k[1]+40);g+=snowPuff(w[0],w[1],(ctx.lt-t0-(o.delay??.25))/(o.dur||.5),o.s||.45)}return g};
/* breath clouds from Dave's mouth: list [[t0,dur,scale]] */
PROPS.breath=(o,ctx)=>{const mw=mouthW(ctx.p,ctx.J);let g='';for(const [t0,d,s] of o.list)g+=breath(mw[0],mw[1],(ctx.lt-t0)/d,s);return g};
/* radial accent burst at a body point (body:[x,y]) or at a hand (hand:'R', off:[dx,dy]) */
PROPS.burst=(o,ctx)=>{let x,y;if(o.body)[x,y]=ctx.J.B2W(...o.body);else{[x,y]=ctx.J.B2W(...wristPt(ctx.J,o.hand,0,40));x+=(o.off||[0,0])[0];y+=(o.off||[0,0])[1]}
 return burst(x,y,eo(cl((ctx.lt-o.at)/(o.dur||.6))),o.r||70,o.n||9,o.col||'#ffd23c')};
/* sparks thrown out of a fire */
PROPS.sparkRing=(o,ctx)=>{const k=cl((ctx.lt-o.at)/(o.dur||.75));let g='';for(let i=0;i<16;i++){const a=-Math.PI/2+(i/15-.5)*2.6,r=60+eo(k)*340;g+=`<circle cx="${fx(o.x+Math.cos(a)*r)}" cy="${fx(o.y+Math.sin(a)*r*1.1+k*k*140)}" r="${fx(11*(1-k)+2)}" fill="#ffe08a" opacity="${fx(1-k)}"/>`}return g};
/* thing held in a hand with a fixed WORLD angle (deg). item: {type:'bone',L,w,burnt|burntFrom,flame,dx} | {type:'lensHandle',LL}
   angle: number/track/expr; boneW: gain of the spring wobble; slide: track (px along item) */
PROPS.held=(o,ctx)=>{const p=ctx.p,it=o.item,lt=ctx.lt;let ang=E(o.angle,ctx,0)+(p.boneW||0)*(o.boneW??0);
 let inner='';if(it.type=='bone'){const burnt=it.burntFrom!=null?lt>it.burntFrom:!!it.burnt;inner=bone(0,0,0,it.L||150,it.w||26,burnt?1:0);
  if(it.flame&&lt>it.flame){const k=cl((lt-it.flame)/.2);inner+=`<g transform="translate(${(it.L||150)/2+3},0) rotate(${fx(-ang-90+8*Math.sin(lt*7))}) scale(${fx(.45*k)})">${tongue(0,40,170,ctx.t,1,'#ee5a24',1)+tongue(0,26,120,ctx.t,2,'#ffc94a',0)}</g>`}
  const sl=E(o.slide,ctx,0)+(it.dx||0);if(sl)inner=`<g transform="translate(${fx(sl)},0)">${inner}</g>`}
 else if(it.type=='lensHandle')inner=lensHandle(it.LL||150);
 p['hold'+o.hand]=grip(ctx.J,o.hand,ang,inner);return ''};
/* magnifier: full-screen macro reveal that shrinks into the lens glass held by hand R (needs ctx.v.lens from inspectLens) */
PROPS.lensView=(o,ctx)=>{const {lt,t,c,J}=ctx,LL=o.LL||150,HA=o.HA,s=ctx.p.s;const [wx,wy]=J.B2W(...wristPt(J,'R',0,40)),dr=(HA+180)*R;let g='';
 if(lt<o.until){const L=LL*s,lx=wx+Math.cos(dr)*L,ly=wy+Math.sin(dr)*L,lr=56*s;
  const sx=540+(lx-c.x)*c.z,sy=CY+(ly-c.y)*c.z,sr=lr*c.z;const rv=o.reveal||[1.3,1];
  const rev=EZ.inout(cl((lt-rv[0])/rv[1])),rad=lerp(1300,sr,rev),cx=lerp(540,sx,rev),cy=lerp(820,sy,rev),msc=lerp(1,sr/430,rev)*kv(lt,[[0,1],[rv[0],1.12,EZ.soft]]);
  const blur=o.blur?Math.abs(K(lt,o.blur)):0,id=uid(),fid=uid();
  g+=`<filter id="${fid}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="${fx(blur)}"/></filter><clipPath id="${id}"><circle cx="${fx(cx)}" cy="${fx(cy)}" r="${fx(rad)}"/></clipPath><g clip-path="url(#${id})" opacity="${fx(lerp(1,.9,rev))}"><g filter="url(#${fid})"><g transform="translate(${fx(cx)},${fx(cy)}) scale(${fx(msc*1000)/1000}) translate(-540,-820)">${macro(t,lt)}</g></g></g>`;
  const rr=Math.min(rad,700);g+=`<circle cx="${fx(cx)}" cy="${fx(cy)}" r="${fx(rr)}" fill="none" stroke="${INK}" stroke-width="${fx(lerp(60,15,rev))}"/><circle cx="${fx(cx)}" cy="${fx(cy)}" r="${fx(rr)}" fill="none" stroke="#c9963f" stroke-width="${fx(lerp(34,8,rev))}"/><path d="M${fx(cx-rr*.62)} ${fx(cy-rr*.5)} q${fx(rr*.3)} ${fx(-rr*.3)} ${fx(rr*.7)} ${fx(-rr*.26)}" stroke="#fff" stroke-width="${fx(lerp(26,6,rev))}" fill="none" opacity=".55" stroke-linecap="round"/>`}
 else if(lt<o.until+.4){const k=EZ.in(cl((lt-o.until)/.4));g+=Lr(c,1,`<g transform="translate(${fx(wx)},${fx(wy+k*40)}) rotate(${fx(HA+180-k*70)}) scale(${fx((1-k)*s)})">${line('M0 0 L72 0',26,INK)}${line('M0 0 L72 0',14,'#9a6a38')}<circle cx="150" cy="0" r="72" fill="#dff1ff" opacity=".5" stroke="${INK}" stroke-width="15"/></g>`)}
 return g};
/* bobbing question mark above a body point */
PROPS.question=(o,ctx)=>{const lt=ctx.lt,q=K(lt,o.q);if(q<=.01)return '';const b0=o.beatFrom??.75;
 const beat=1+.13*Math.pow(Math.max(0,Math.sin((lt-b0)*TAU*1.4)),6)*(lt>b0+.05?1:0);const [qx,qy]=ctx.J.B2W(...(o.body||[235,-1010]));
 return questionMark(qx,qy+Math.sin(lt*4)*6,q*beat*(o.s||.66),Math.sin(lt*3)*9+(1-cl(q))*-40)};
