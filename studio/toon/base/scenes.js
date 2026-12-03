/* ===== TOON BASE – scenes.js: reusable backgrounds/sets ===== */
function dayBG(c,t){let g=`<rect x="-200" y="-200" width="1480" height="2400" fill="url(#skyDay)"/>`;
 const cs=k=>wrap(k+t*800/D,-500,1100);  /* clouds drift 800px per loop; pairs 800 apart => seamless */
 g+=Lr(c,.08,`<circle cx="790" cy="430" r="300" fill="url(#sun)"/><circle cx="790" cy="430" r="62" fill="#fffbe6" stroke="#f5d98c" stroke-width="5"/>`+cloud(cs(-140),330,.9)+cloud(cs(660),330,.9)+cloud(cs(160),250,.62)+cloud(cs(960),250,.62)+cloud(cs(420),520,.5,'#fff','#e3ebf6','#9fb0cf')+cloud(cs(1220),520,.5,'#fff','#e3ebf6','#9fb0cf'));
 g+=Lr(c,.25,mountains(900,[[-200,240],[80,330],[330,250],[560,360],[820,260],[1080,340],[1320,230]],'url(#mtnFar)','#7f97bf','#fff',1));
 g+=Lr(c,.45,mountains(1000,[[-300,160],[0,200],[260,150],[520,210],[760,140],[1000,210],[1300,150]],'url(#mtnMid)','#5f7aa8','#f4f9ff',2,999)+hills(1020,50,'#eef5fc','#7f9cc4',1));
 const mo={fur:'#a8846e',fur2:'#86644f',ink:'#4a3a48',lw:6};
 const mA=k=>wrap(k-t*940/D,-420,1460),mB=k=>wrap(k+t*940/D,-420,1460);
 g+=Lr(c,.65,mammoth(mB(380),1112,.32,t,{...mo,fur:'#b2927c',fur2:'#8f705b',flip:-1,ph:2.5,stride:98,sd:3})+mammoth(mB(1320),1112,.32,t,{...mo,fur:'#b2927c',fur2:'#8f705b',flip:-1,ph:2.5,stride:98,sd:3})+
  mammoth(mA(150),1122,.42,t,{...mo,ph:1,stride:75,sd:1})+mammoth(mA(1090),1122,.42,t,{...mo,ph:1,stride:75,sd:1}));
 g+=Lr(c,.65,hills(1120,30,'url(#snowDay)','#6f8fbf',4));
 return g}
function duskBG(c,t){let g=`<rect x="-200" y="-200" width="1480" height="2400" fill="url(#skyDusk)"/>`;
 let st='';for(let i=0;i<26;i++)st+=`<circle cx="${fx(hash(i)*1300-100)}" cy="${fx(hash(i*3)*520+120)}" r="${fx(2+hash(i*5)*3)}" fill="#fff" opacity="${fx(.4+.5*Math.abs(Math.sin(t*1.5+i)))}"/>`;
 g+=Lr(c,.06,st+`<circle cx="230" cy="620" r="260" fill="url(#sun)" opacity=".7"/><circle cx="230" cy="620" r="70" fill="#ffe2b5" stroke="#f2b07c" stroke-width="5"/>`+cloud(wrap(300+t*22,-400,1400),380,.7,'#f6c3c3','#c98fae','#6a4f86')+cloud(wrap(1200+t*22,-400,1400),300,.5,'#f6c3c3','#c98fae','#6a4f86'));
 g+=Lr(c,.25,mountains(940,[[-200,230],[80,300],[330,220],[600,330],[860,240],[1100,320],[1320,220]],'url(#mtnDusk)','#3d3468','#f6d6d6',3));
 g+=Lr(c,.45,hills(1030,60,'#d9b3c6','#4f4278',2,'#a98bb4'));
 return g}
/* registry: bg spec {type:'day'|'dusk'|'flat', ...}. Backgrounds draw their own parallax layers from the camera c. */
BACKGROUNDS.day=(c,t)=>dayBG(c,t);
BACKGROUNDS.dusk=(c,t)=>duskBG(c,t);
BACKGROUNDS.flat=(c,t,o)=>`<rect x="-200" y="-200" width="1480" height="2400" fill="${o.fill||'#f3e6cf'}"/>`;
/* snowy day set without the mammoth herd */
BACKGROUNDS.dayEmpty=(c,t)=>{let g=`<rect x="-200" y="-200" width="1480" height="2400" fill="url(#skyDay)"/>`;
 g+=Lr(c,.08,`<circle cx="790" cy="430" r="300" fill="url(#sun)"/><circle cx="790" cy="430" r="62" fill="#fffbe6" stroke="#f5d98c" stroke-width="5"/>`+cloud(wrap(-140+t*800/D,-500,1100),330,.9)+cloud(wrap(660+t*800/D,-500,1100),330,.9));
 g+=Lr(c,.25,mountains(900,[[-200,240],[80,330],[330,250],[560,360],[820,260],[1080,340],[1320,230]],'url(#mtnFar)','#7f97bf','#fff',1));
 g+=Lr(c,.45,hills(1020,50,'#eef5fc','#7f9cc4',1))+Lr(c,.65,hills(1120,30,'url(#snowDay)','#6f8fbf',4));return g};
