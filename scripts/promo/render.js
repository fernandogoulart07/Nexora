// node render.js <bot> preview t1,t2,...   |  node render.js <bot> video out.mp4
const {chromium}=require('playwright');const {spawn}=require('child_process');
const [key,mode,arg]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>m.type()==='error'&&errs.push(m.text()));
await p.goto('http://localhost:8150/promo.html');const end=await p.evaluate(k=>init(k),key);
if(mode==='preview'){for(const t of arg.split(',').map(Number)){await p.evaluate(t=>R(t),t);await p.screenshot({path:`prev/${key}_${String(t).replace('.','_')}.jpg`,type:'jpeg',quality:88})}}
else{const N=Math.round(end*30);const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',arg],{stdio:['pipe','inherit','inherit']});
 const t0=Date.now();for(let f=0;f<N;f++){await p.evaluate(t=>R(t),f/30);const buf=await p.screenshot({type:'jpeg',quality:94});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(f%60===0)console.log(key,f,'/',N,Math.round((Date.now()-t0)/1000)+'s')}
 ff.stdin.end();await new Promise(r=>ff.on('close',r))}
console.log('errors',errs.slice(0,5));await b.close()})();
