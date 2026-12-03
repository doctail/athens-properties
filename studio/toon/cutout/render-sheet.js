/* Render pose sheet / joint zooms / rotation test for the Dave cut-out puppet.
   Usage: NODE_PATH=$(npm root -g) node render-sheet.js [sheet|zoom|rot|one <name>|all] */
const path=require('path'),fs=require('fs');
const D=require('./dave-cutout.js');const P=require('./poses.js');
const {chromium}=require('playwright');
const OUT=__dirname;

function bg(w,h){return `<defs><linearGradient id="snowBg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dfeaf5"/><stop offset=".62" stop-color="#eef4fa"/><stop offset=".63" stop-color="#ffffff"/><stop offset="1" stop-color="#dfe9f4"/></linearGradient></defs><rect width="${w}" height="${h}" fill="url(#snowBg)"/>`}
function cell(name,x,y,cw,ch,sc,label,num){const pose=P.POSES[name];
 const gy=y+ch-90;let s=`<g>`;
 s+=`<rect x="${x+6}" y="${y+6}" width="${cw-12}" height="${ch-12}" rx="18" fill="#f7fbff" stroke="#c9d6e6" stroke-width="3"/>`;
 s+=`<path d="M${x+20} ${gy}H${x+cw-20}" stroke="#b9cbe0" stroke-width="4"/>`;
 const cx=x+cw/2+(pose.sheetDx||0)*sc;
 const sceneB=P.scene(pose,'back'),sceneF=P.scene(pose,'front');
 s+=`<g transform="translate(${cx},${gy}) scale(${sc})">${sceneB}${D.drawDave(pose,{defs:false})}${sceneF}</g>`;
 /* silhouette thumbnail */
 s+=`<g transform="translate(${x+cw-70},${y+120}) scale(${sc*.16})" filter="url(#sil)">${D.drawDave(pose,{defs:false,shadow:false})}${P.scene(pose,'front',true)}</g>`;
 s+=`<text x="${x+24}" y="${y+ch-34}" font-family="Inter,Arial,sans-serif" font-size="30" font-weight="800" fill="#2a1a10">${num}. ${label}</text></g>`;
 return s}
async function shot(page,svg,w,h,file){
 const html=`<!doctype html><html><body style="margin:0;background:#fff"><svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${D.CUTOUT_DEFS}<defs><filter id="sil"><feColorMatrix values="0 0 0 0 .16 0 0 0 0 .1 0 0 0 0 .06 0 0 0 1 0"/></filter></defs>${svg}</svg></body></html>`;
 await page.setViewportSize({width:w,height:h});await page.setContent(html);await page.screenshot({path:file});console.log('wrote',file)}

async function main(){const mode=process.argv[2]||'all';
 const browser=await chromium.launch();const page=await browser.newPage();
 if(mode==='sheet'||mode==='all'){
  const list=P.SHEET;const cols=4,cw=560,ch=720,sc=.56,rows=Math.ceil(list.length/cols),W=cols*cw,Hh=rows*ch+90;
  let s=bg(W,Hh)+`<text x="24" y="58" font-family="Inter,Arial,sans-serif" font-size="40" font-weight="900" fill="#2a1a10">Dave cut-out puppet - key poses (Tappa 1)   [black thumb = silhouette]</text>`;
  list.forEach((it,i)=>{s+=cell(it[0],(i%cols)*cw,90+Math.floor(i/cols)*ch,cw,ch,sc,it[1],it[2])});
  await shot(page,s,W,Hh,path.join(OUT,'pose-sheet.png'))}
 if(mode==='one'){const name=process.argv[3];const W=700,H=900;let s=bg(W,H)+cell(name,0,0,W,H,.75,name,'');await shot(page,s,W,H,path.join(OUT,'_one.png'))}
 if(mode==='zoom'||mode==='all'){
  /* joint close-ups: shoulder, elbow, knee at several angles */
  const W=2400,H=1500;let s=bg(W,H);
  const zs=[
   ['Spalla 0-160 (fronte)',[0,60,110,160].map(a=>({...P.POSES.neutral,shR:a,elR:a>100?20:10,handR:'open'})),'shR',2.0],
   ['Gomito 0-150 (3/4)',[0,60,110,150].map(a=>({...P.POSES.walk_pass,shR:30,elR:a,handR:'fist'})),'elR',2.0],
   ['Ginocchio 0-150 (3/4)',[0,60,110,150].map(a=>({...P.POSES.walk_pass,legFrontR:1,hipR:70,knR:a,shR:-50,shL:-40,autoGround:false,py:-150})),'knR',2.0],
  ];
  zs.forEach((z,row)=>{const y0=row*500;s+=`<text x="20" y="${y0+44}" font-family="Inter,Arial" font-size="34" font-weight="800" fill="#2a1a10">${z[0]}</text>`;
   z[1].forEach((pose,i)=>{const r=D.rig(pose),j=r.J[z[2]];const x0=i*600,cx=x0+300,cy=y0+280,sc=z[3];
    const id='zc'+row+'_'+i;
    s+=`<clipPath id="${id}"><rect x="${x0+20}" y="${y0+60}" width="560" height="420" rx="16"/></clipPath><rect x="${x0+20}" y="${y0+60}" width="560" height="420" rx="16" fill="#f7fbff" stroke="#c9d6e6" stroke-width="3"/>`;
    s+=`<g clip-path="url(#${id})"><g transform="translate(${cx},${cy}) scale(${sc}) translate(${-j[0]},${-(j[1]+r.gshift)})">${D.drawDave(pose,{defs:false,shadow:false})}</g></g>`;
    s+=`<text x="${x0+36}" y="${y0+466}" font-family="Inter,Arial" font-size="26" font-weight="700" fill="#2a1a10">${z[2]} = ${pose[z[2]]}°</text>`})});
  await shot(page,s,W,H,path.join(OUT,'joints-zoom.png'))}
 if(mode==='rot'||mode==='all'){
  const W=2400,H=760;let s=bg(W,H)+`<text x="20" y="44" font-family="Inter,Arial" font-size="32" font-weight="800" fill="#2a1a10">Rotation test: shoulder 0 -> 160, elbow 0 -> 150 (8 frames)</text>`;
  for(let i=0;i<8;i++){const k=i/7,pose={...P.POSES.neutral,shR:Math.round(160*k),elR:Math.round(150*k),handR:'open',head:{...P.POSES.neutral.head,look:[1,-.6]}};
   const x0=i*300;s+=`<rect x="${x0+8}" y="60" width="284" height="690" rx="14" fill="#f7fbff" stroke="#c9d6e6" stroke-width="3"/>`;
   s+=`<g transform="translate(${x0+130},700) scale(.4)">${D.drawDave(pose,{defs:false})}</g><text x="${x0+20}" y="96" font-family="Inter,Arial" font-size="22" font-weight="700" fill="#2a1a10">sh ${pose.shR}° el ${pose.elR}°</text>`}
  await shot(page,s,W,H,path.join(OUT,'rotation-test.png'))}
 await browser.close()}
main().catch(e=>{console.error(e);process.exit(1)});
