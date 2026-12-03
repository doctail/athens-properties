// usage: node render.js stories/x.json out.mp4 [fps]      (NODE_PATH=$(npm root -g))
// Renders the story through short.template.html, frame by frame (deterministic setT), then encodes H.264 yuv420p.
const {chromium}=require('playwright');const {execSync}=require('child_process');const fs=require('fs'),path=require('path');
(async()=>{const [,,story,out,fp]=process.argv;if(!story||!out){console.log('usage: node render.js stories/x.json out.mp4 [fps]');process.exit(1)}
 const fps=+(fp||24),st=JSON.parse(fs.readFileSync(story,'utf8')),W=st.w||1080,H=st.h||1920;
 const D=st.scenes.reduce((a,s)=>a+s.dur,0),N=Math.round(D*fps),dir=fs.mkdtempSync('/tmp/toonb-');
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:W,height:H}});
 await p.addInitScript(s=>{window.STORY=s},st);await p.goto('file://'+path.join(__dirname,'short.template.html'));
 await p.waitForFunction(()=>window.READY===true);
 for(let i=0;i<N;i++){await p.evaluate(t=>setT(t),i/fps);await p.screenshot({path:`${dir}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});
  if(i%(fps*5)==0)process.stdout.write(`\r${i}/${N}`)}
 await b.close();execSync(`ffmpeg -y -loglevel error -framerate ${fps} -i ${dir}/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 ${out}`);
 fs.rmSync(dir,{recursive:true});console.log('\nok',out,N,'frames',D+'s')})();
