/* Dave cut-out: library of KEY POSES (pure joint angles, deg) + tiny scene props for the sheet.
   Conventions: see rig() in dave-cutout.js.
   front view: L/R = screen-left/right; 3q view: L = far limb, R = near limb, face=+1 looks right. */
(function(root){
const D=(typeof module!=='undefined'&&module.exports)?require('./dave-cutout.js'):root.DaveCutout;
const H0={turn:0,look:[0,0],m:'smile',mo:.7};
const POSES={
 neutral:{view:'front',shL:7,elL:-8,wrL:0,handL:'relaxed',shR:7,elR:-8,handR:'relaxed',hipL:3,hipR:3,head:{...H0}},
 shiver:{view:'front',shrug:1,py:16,shL:-6,elL:-128,wrL:-10,handL:'fist',shR:-6,elR:-122,wrR:-6,handR:'fist',armOrder:'LR',
  hipL:5,hipR:5,knL:12,knR:12,neck:-4,head:{m:'chatter',mo:1,chat:.5,brow:.6,eyeS:1.1,look:[.2,.3],blush:.25}},
 stomp:{view:'3q',face:1,waist:4,shrug:.6,shL:-20,elL:70,handL:'fist',shR:-24,elR:80,handR:'fist',
  hipL:-4,knL:6,hipR:62,knR:88,anR:8,neck:4,head:{turn:.9,m:'chatter',mo:.8,angry:.8,look:[.6,.4]},fx:['stomp']},
 lookAside:{view:'front',pelvis:-2,waist:-3,shL:6,elL:-10,handL:'relaxed',shR:172,elR:52,wrR:34,handR:'flat',layerR:'front',
  hipL:4,hipR:4,knL:4,neck:-6,head:{turn:-.9,look:[-1,-.1],m:'flat',brow:.3,browL:.3}},
 defeated:{view:'3q',face:1,waist:12,neck:20,pelvis:-4,shrug:-.8,shL:10,elL:6,handL:'relaxed',shR:6,elR:8,handR:'relaxed',hipL:2,hipR:-2,knL:6,knR:6,
  head:{turn:.6,nod:1,m:'frown',lid:.45,look:[.2,1],brow:-.3}},
 crouchPull:{view:'3q',face:1,legFrontR:1,waist:32,neck:-14,pelvis:0,shL:56,elL:6,wrL:4,handL:'fist',shR:46,elR:4,wrR:6,handR:'fist',holdR:{type:'bone',rot:-28,L:148,w:30,x:-30,y:40},
  hipL:118,knL:142,anL:-6,hipR:96,knR:132,anR:-4,head:{turn:.9,m:'chatter',mo:.6,angry:.6,lidL:.35,lidR:.35,look:[.6,.5]},scene:['snowBone']},
 triumph:{view:'front',shL:22,elL:-40,handL:'fist',shR:166,elR:12,wrR:0,handR:'fist',holdR:{type:'bone',rot:90,L:170,w:32},hipL:8,hipR:4,knL:4,
  pelvis:2,waist:3,head:{m:'grin',mo:1,look:[.5,-1],brow:.6},fx:['burst']},
 walk_contact:{view:'3q',face:1,waist:3,shL:30,elL:22,handL:'relaxed',shR:-30,elR:14,handR:'relaxed',hipL:-24,knL:6,anL:28,hipR:30,knR:4,anR:-18,head:{turn:.9,look:[.8,0]}},
 walk_down:{view:'3q',face:1,waist:5,shL:20,elL:18,handL:'relaxed',shR:-22,elR:12,handR:'relaxed',hipL:-14,knL:40,anL:22,hipR:20,knR:26,anR:-2,head:{turn:.9,look:[.8,.1]}},
 walk_pass:{view:'3q',face:1,waist:4,shL:0,elL:12,handL:'relaxed',shR:2,elR:12,handR:'relaxed',hipL:28,knL:62,anL:16,hipR:-2,knR:6,anR:0,head:{turn:.9,look:[.8,0]}},
 walk_up:{view:'3q',face:1,waist:4,shL:-18,elL:12,handL:'relaxed',shR:18,elR:16,handR:'relaxed',hipL:30,knL:30,anL:2,hipR:-22,knR:0,anR:26,head:{turn:.9,look:[.8,-.1]}},
 fireWarm:{view:'3q',face:1,legFrontR:1,waist:10,neck:-6,shL:80,elL:30,wrL:-70,handL:'flat',shR:72,elR:34,wrR:-68,handR:'flat',layerL:'back',
  hipL:112,knL:140,hipR:100,knR:138,anL:-4,anR:-4,head:{turn:.9,m:'smile',mo:.6,happy:1,blush:.3},scene:['fire'],sheetDx:-120},
 sniff:{view:'3q',face:1,waist:-2,neck:-6,shR:72,elR:112,wrR:-30,handR:'fist',holdR:{type:'bone',rot:12,L:130},layerR:'front',shL:6,elL:20,handL:'relaxed',
  hipL:-4,hipR:4,knL:4,head:{turn:.9,lid:.7,m:'o',mo:.3,sniff:1,nw:1,brow:.4}},
 surprise:{view:'3q',face:1,waist:-16,neck:-12,pelvis:-4,shR:78,elR:76,wrR:-36,handR:'open',shL:-140,elL:20,wrL:20,handL:'open',layerR:'front',
  hipL:-16,knL:10,hipR:26,knR:20,anR:-10,head:{turn:.9,eyeS:1.35,pr:10,m:'o',mo:1,brow:1.2},fx:['take']},
 lens:{view:'3q',face:1,waist:10,neck:4,shR:78,elR:62,wrR:-18,handR:'fist',holdR:{type:'lens',rot:-74},layerR:'front',
  shL:62,elL:44,wrL:-10,handL:'fist',holdL:{type:'bone',rot:20,L:120},hipL:-4,hipR:6,knL:6,knR:4,head:{turn:.9,look:[1,.3],m:'o',mo:.3,brow:.5,browR:.5}},
 shrug:{view:'front',shrug:1,shL:30,elL:96,wrL:58,handL:'flat',shR:30,elR:96,wrR:58,handR:'flat',hipL:4,hipR:4,neck:7,
  head:{m:'worry',mo:.5,brow:1,browL:.4,look:[.3,-.3]},fx:['question']}
};
const SHEET=[['neutral','neutra',1],['shiver','brivido',2],['stomp','pestata',3],['lookAside','guarda a lato',4],['defeated','sconfitto',5],
 ['crouchPull','strappa l\'osso',6],['triumph','osso trionfante',7],['walk_contact','cammina: contatto',8],['walk_down','cammina: giu',8],
 ['walk_pass','cammina: passaggio',8],['walk_up','cammina: su',8],['fireWarm','mani al fuoco',9],['sniff','annusa l\'osso',10],
 ['surprise','sorpresa / take',11],['lens','lente sull\'osso',12],['shrug','shrug ?',13]];

/* --- sheet-only scene bits (world coords, ground y=0) --- */
function fire(x){const ink=D.INK;return `<g transform="translate(${x},0)"><ellipse cx="0" cy="2" rx="110" ry="22" fill="#3a2d2b"/>`+
 `<path d="M-60 -6L50 -30M-50 -30L60 -4" stroke="${ink}" stroke-width="30" stroke-linecap="round"/><path d="M-60 -6L50 -30M-50 -30L60 -4" stroke="#6b4a33" stroke-width="18" stroke-linecap="round"/>`+
 `<path d="M-62 -20C-80 -90 -40 -120 -30 -190C-10 -140 10 -170 6 -250C40 -190 70 -150 64 -90C80 -110 78 -60 62 -20Z" fill="#ee5a24" stroke="${ink}" stroke-width="7" stroke-linejoin="round"/>`+
 `<path d="M-40 -22C-50 -70 -24 -96 -16 -140C0 -110 16 -128 14 -180C36 -130 50 -100 42 -22Z" fill="#ffb53a"/><path d="M-20 -24C-24 -54 -8 -70 -2 -96C12 -70 22 -60 20 -24Z" fill="#fff4c2"/></g>`}
function scene(pose,where,silOnly){let s='';const sc=pose.scene||[],fxl=pose.fx||[];
 if(where==='back'){
  if(sc.includes('fire')&&!silOnly)s+=`<circle cx="330" cy="-150" r="260" fill="#ffcf7a" opacity=".35"/>`;
 }
 if(where==='front'){
  if(sc.includes('fire'))s+=fire(330);
  if(sc.includes('snowBone')){const r=D.rig(pose),w=r.J.wrR;s+=`<path d="M${w[0]-90} 2Q${w[0]-40} -46 ${w[0]+10} -40Q${w[0]+70} -40 ${w[0]+110} 2Z" fill="#fff" stroke="#9fb6d3" stroke-width="5"/>`}
  if(fxl.includes('question')&&!silOnly)s+=`<text x="150" y="-1060" font-family="Inter,Arial" font-size="170" font-weight="900" fill="#ffd23c" stroke="${D.INK}" stroke-width="12" paint-order="stroke">?</text>`;
  if(fxl.includes('stomp')&&!silOnly){s+=[[-150,-10],[-120,-50],[60,-50],[100,-10]].map((q,i)=>`<circle cx="${q[0]-20}" cy="${q[1]}" r="${22-i%2*6}" fill="#fff" stroke="#a9bcd6" stroke-width="4"/>`).join('')+`<path d="M60 -330l40 -20M70 -300l46 0M60 -270l40 18" stroke="${D.INK}" stroke-width="7" stroke-linecap="round"/>`}
  if(fxl.includes('burst')&&!silOnly){for(let i=0;i<9;i++){const a=i/9*Math.PI*2,cx=170,cy=-1170;s+=`<path d="M${cx+Math.cos(a)*90} ${cy+Math.sin(a)*90}L${cx+Math.cos(a)*140} ${cy+Math.sin(a)*140}" stroke="#ffd23c" stroke-width="14" stroke-linecap="round"/>`}}
  if(fxl.includes('take')&&!silOnly){s+=`<path d="M-230 -1000l-40 -40M-250 -900l-60 -10M-230 -800l-50 30M230 -1060l30 -46M270 -980l56 -20" stroke="${D.INK}" stroke-width="8" stroke-linecap="round"/>`}
 }
 return s}
const API={POSES,SHEET,scene,fire};
if(typeof module!=='undefined'&&module.exports)module.exports=API;else root.DavePoses=API;
})(typeof window!=='undefined'?window:globalThis);
