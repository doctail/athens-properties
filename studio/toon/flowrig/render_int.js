// uso: node render_int.js pagina.html out.mp4 [fps] [sub]  -> sovracampionamento temporale (motion blur)
const {chromium}=require('playwright');const {execSync}=require('child_process');const fs=require('fs'),path=require('path');
(async()=>{const [,,html,out,fp,sb]=process.argv;const fps=+(fp||30),sub=+(sb||4),dir=fs.mkdtempSync('/tmp/rigi-');
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.resolve(html));await p.waitForFunction(()=>window.READY,null,{timeout:20000});await p.waitForTimeout(600);
const D=await p.evaluate(()=>window.DUR||Short.scenes.reduce((a,s)=>a+s.dur,0));const N=Math.round(D*fps*sub),sh=1/(fps*sub)*(sub-1)/2;
for(let i=0;i<N;i++){const t=(i/(fps*sub))-(sub>1?(1/fps)*0.25:0);await p.evaluate(t=>setT(Math.max(0,t)),Math.max(0,t));await p.screenshot({path:`${dir}/f${String(i).padStart(6,'0')}.jpg`,type:'jpeg',quality:92});}
await b.close();
const w=Array(sub).fill(1).join(' ');
execSync(`ffmpeg -y -loglevel error -framerate ${fps*sub} -i ${dir}/f%06d.jpg -vf "tmix=frames=${sub}:weights='${w}',select='not(mod(n\\,${sub}))'" -r ${fps} -c:v libx264 -pix_fmt yuv420p -crf 18 ${out}`);
fs.rmSync(dir,{recursive:true});console.log('ok',out,D+'s',fps+'fps')})();
