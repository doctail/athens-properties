const FD3={scale:.47,ground:1290};
PROPS.flowdave3=(it,ctx)=>{const t=ctx.lt,p=poseAt3(t);
 const r=R3.layout(p,{scale:FD3.scale,x:XD(t),ground:FD3.ground});
 let g=`<ellipse cx="${XD(t)+30}" cy="${FD3.ground+6}" rx="${150}" ry="22" fill="#1a1030" opacity=".35"/>`;
 for(const o of r.L){const m=R3.M[o.img];g+=`<image href="rig3/${o.img}.png" width="${m.w}" height="${m.h}" ${o.far?'style="filter:brightness(.72)"':''} transform="matrix(${o.M.map(v=>v.toFixed(4)).join(',')})"/>`}
 return g};
