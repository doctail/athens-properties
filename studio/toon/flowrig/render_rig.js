// uso: node render_rig.js scena.html out.mp4 [fps]  (durata = window.DUR)
const {chromium}=require('playwright');const {execSync}=require('child_process');const fs=require('fs'),path=require('path');
(async()=>{const [,,html,out,fp]=process.argv;const fps=+(fp||24),dir=fs.mkdtempSync('/tmp/rigf-');
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.resolve(html));await p.waitForTimeout(600);
const D=await p.evaluate(()=>window.DUR);
for(let i=0;i<D*fps;i++){await p.evaluate(t=>setT(t),i/fps);await p.screenshot({path:`${dir}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});}
await b.close();execSync(`ffmpeg -y -loglevel error -framerate ${fps} -i ${dir}/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 ${out}`);
fs.rmSync(dir,{recursive:true});console.log('ok',out,D+'s')})();
