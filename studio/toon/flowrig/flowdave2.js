const FD2={scale:.55,ground:1250,x:540};
PROPS.flowdave=(it,ctx)=>{const t=ctx.lt,p=poseAt(t);
 const r=R2.layout(p,{scale:FD2.scale,x:FD2.x+p.dx,ground:FD2.ground});
 const air=p.air||0,k=Math.max(.45,1-air/260);
 let g=`<ellipse cx="${FD2.x}" cy="${FD2.ground+6}" rx="${210*FD2.scale*1.9*k}" ry="${30*k}" fill="#3d5a8a" opacity="${.30*k}"/><ellipse cx="${FD2.x}" cy="${FD2.ground+4}" rx="${120*FD2.scale*1.5*k}" ry="${15*k}" fill="#243a66" opacity="${.30*k}"/>`;
 for(const o of r.L){const im=o.face?`rig2/${o.img}.png`:`rig2/${o.img}.png`;const sz=o.face?[270,349]:[R2.M[o.img].w,R2.M[o.img].h];
  g+=`<image href="${im}" width="${sz[0]}" height="${sz[1]}" transform="matrix(${o.M.map(v=>v.toFixed(4)).join(',')})"/>`}
 return g};
