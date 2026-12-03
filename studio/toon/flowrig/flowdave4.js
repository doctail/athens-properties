// Dave scena 2: camminata dal clip di Flow (sprite) -> dissolvenza sul puppet quando si ferma
const FD4={ground:1290,NC:1.486,P0:1,AX:194,AY:771,W:421,H:790,fadeA:2.5,fadeB:2.64};
window.WALK4_PRELOAD=Promise.all(Array.from({length:72},(_,i)=>new Promise(r=>{const im=new Image();im.onload=im.onerror=r;im.src=`walk4/w${String(i).padStart(2,'0')}.png`})));
PROPS.flowdave4=(it,ctx)=>{const t=ctx.lt,x=XD(t);
 const c=FD4.NC*FA.bez([.32,0,.5,1],Math.max(0,Math.min(1,t/2.8)));
 const idx=Math.floor((FD4.P0+c*72)%72);
 const k=window.K4!==undefined?window.K4:Math.max(0,Math.min(1,(t-FD4.fadeA)/(FD4.fadeB-FD4.fadeA)));
 let g=`<ellipse cx="${x+30}" cy="${FD4.ground+6}" rx="150" ry="22" fill="#1a1030" opacity=".35"/>`;
 if(k<1)g+=`<image href="walk4/w${String(idx).padStart(2,'0')}.png" x="${(x-FD4.AX).toFixed(1)}" y="${FD4.ground-FD4.AY}" width="${FD4.W}" height="${FD4.H}" opacity="${(1-k).toFixed(3)}"/>`;
 if(k>0){const pup=PROPS.flowdave3(it,ctx).replace(/<ellipse[^>]*\/>/,'');g+=`<g opacity="${k.toFixed(3)}">${pup}</g>`}
 return g};
