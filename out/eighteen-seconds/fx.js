// The noises of EIGHTEEN SECONDS: the real ones of the MANDY FILES page (nxMfNoises in scripts/mandy_files_sound.js) and of the site
// (out/daily-video/site_sfx.js), played by the same engine at the seconds of the film. Added: rain, an old record and the glass, made
// with the same two generators. NXV_WORK=… node fx.js → $NXV_WORK/fx.f32 and $NXV_WORK/air.f32 (stereo, 48 kHz)
const {chromium} = require('playwright'), fs = require('fs'), R = __dirname + '/../../scripts/', W = process.env.NXV_WORK;
const sound = fs.readFileSync(R + 'mandy_files_sound.js', 'utf8'), radio = fs.readFileSync(R + 'radio.py', 'utf8'), site = fs.readFileSync(__dirname + '/../daily-video/site_sfx.js', 'utf8');
const pick = n => { const a = radio.indexOf('function ' + n + '('); let i = radio.indexOf('{', radio.indexOf(')', a)), d = 0; for (let k = i; ; k++) { if (radio[k] === '{') d++; if (radio[k] === '}' && !--d) return radio.slice(a, k + 1); } };
const nz = sound.slice(sound.indexOf('function nxMfNz('), sound.indexOf('// the muted trumpet')), ns = sound.slice(sound.indexOf('const nxMfNoises'), sound.indexOf('function nxMfFx('));
const CASE = JSON.parse(fs.readFileSync(__dirname + '/case.json')), E = [], add = (t, n, g = 1, v) => E.push([t, n, g, v]);
add(.05, 'torch', .8); add(.16, 'torch', .5);
for (let t = 6.1; t < 6.88; t += .078) add(t, 'key', .34); add(6.92, 'bell', .6);
[0, .16, .25, .41, .5, .66, .75, .91, 1, 1.06, 1.12, 1.18, 1.25, 1.3, 1.36, 1.42].forEach((k, i) => add(10.32 + k, 'key', i % 4 ? 1.7 : 2.2)); add(11.80, 'bell', 1.6); add(10.12, 'paper', 1);
for (let s = 0; s < 18; s++) add(12 + s, 'tock', s > 13 ? 8 : 2.6, s % 2); for (let s = 14; s < 17.8; s++) add(12.5 + s, 'tock', 4, 1);
add(12, 'pulse', .30); [15.02, 15.12, 15.24, 15.4].forEach((t, i) => add(t, 'card', .7 - .1 * i));
for (let i = 0; i < 47; i++) add(15.62 + i * .0290, 'tick', .8 + .5 * (i / 47)); add(17, 'stamp', .55); for (let t = 16.4; t < 17.2; t += .085) add(t, 'key', .22);
add(18.04, 'torch', .8); [20.10, 20.27, 20.5, 21.18, 21.26].forEach((t, i) => add(t, 'torch', i < 3 ? .8 : .4)); add(20.5, 'buzz', 1); add(22.5, 'rise', .34);
add(29.9, 'crack', 1); add(29.9, 'sting', .9); add(29.9, 'stamp', 1); add(29.9, 'pulse', .55);
[30.95, 31.0].forEach(t => add(t, 'torch', .9)); add(32.05, 'stamp', 1.1); add(32.05, 'pulse', .34); for (let t = 32.7; t < 33.42; t += .078) add(t, 'key', .34);
CASE.forEach((q, i) => add(34.05 + i * .052 + .16, 'card', .30 + .22 * Math.random())); { let n = 0; CASE.forEach(q => { if (q.sold) { n++; add(n <= 4 ? 36.75 + n * .25 : 37.75 + (n - 4) * .058, 'stamp', n <= 4 ? .75 : .26); } }); }
add(40.04, 'torch', .7); add(41.78, 'torch', 1); add(41.90, 'torch', .5); for (let t = 42.75; t < 43.2; t += .078) add(t, 'key', .30);
add(46.32, 'found', .5); add(47.55, 'torch', 1); add(47.75, 'reel', .8); for (let t = 48.5; t < 49.32; t += .078) add(t, 'key', .30); add(49.36, 'bell', .8);
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); await p.setContent('<html></html>');
  await p.addScriptTag({content: 'window.we={};let xe={bus:null,rv:null,dl:null};' + site + ';function nxF(m){return 440*2**((m-69)/12)}' + pick('nxTone') + pick('nxNoise') + nz + ns + `
  nxMfNoises.buzz=t=>{for(const [f,g] of [[100,.016],[200,.010],[300,.006],[1200,.0012]])nxTone("sawtooth",f,t,1.5,g,{out:we.m,lp:1600,a:.02,sus:1});};
  nxMfNoises.crack=t=>{nxMfNz(t,.05,.42,"highpass",2400,.7,.001);nxMfNz(t+.004,.16,.20,"bandpass",5200,.6,.001);nxMfNz(t+.05,.7,.05,"highpass",5200,.6,.03);
    for(let i=0;i<46;i++){const u=.02+1.5*Math.pow(Math.random(),1.7),f=2300+5600*Math.random();nxTone("sine",f,t+u,.05+.22*Math.random(),.030*(1-u/1.9)*(.4+Math.random()),{out:we.m,a:.001});nxTone("sine",f*1.51,t+u,.05,.012*(1-u/1.9),{out:we.m,a:.001});}};
  window.__go=async(E,air)=>{let seed=18;Math.random=()=>{seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
    const c=new OfflineAudioContext(2,51.5*48000,48000),nb=c.createBuffer(1,96000,48000),q=nb.getChannelData(0);for(let i=0;i<q.length;i++)q[i]=2*Math.random()-1;we.ctx=c;we.on=true;we.nb=nb;we.hum=null;
    const M=c.createGain(),K=c.createDynamicsCompressor();M.gain.value=.85;M.connect(K).connect(c.destination);xe.bus=M;xe.rv=c.createGain();xe.dl=c.createGain();
    if(!air){const now=Object.getOwnPropertyDescriptor(BaseAudioContext.prototype,'currentTime');for(const [t,n,g,v] of E){const G=c.createGain();G.gain.value=g;const P=c.createStereoPanner();P.pan.value=n==='card'||n==='tick'?-.5+Math.random():0;G.connect(P).connect(M);we.m=G;
      if(nxMfNoises[n])nxMfNoises[n](t,v);else{Object.defineProperty(c,'currentTime',{get:()=>t,configurable:true});ve[n]();delete c.currentTime;}}}
    else{const rain=(a,b,g)=>{for(const [pan,off] of [[-.8,.1],[.8,.9]]){const s=c.createBufferSource(),F=c.createBiquadFilter(),H=c.createBiquadFilter(),G=c.createGain(),P=c.createStereoPanner();s.buffer=nb;s.loop=true;F.type='lowpass';F.frequency.value=4200;H.type='highpass';H.frequency.value=700;P.pan.value=pan;G.gain.setValueAtTime(1e-4,a);G.gain.linearRampToValueAtTime(g,a+.3);G.gain.setValueAtTime(g,b-.3);G.gain.linearRampToValueAtTime(1e-4,b);s.connect(H).connect(F).connect(G).connect(P).connect(M);s.start(a,off);s.stop(b);}
        for(let t=a;t<b;t+=.018+Math.random()*.05){const P=c.createStereoPanner();P.pan.value=Math.random()*1.8-.9;P.connect(M);nxMfNz(t,.012+.02*Math.random(),g*(1+3.5*Math.random()),'bandpass',1800+4200*Math.random(),2,.001,P);}};
      rain(0,4.1,.012);rain(19.9,22.1,.034);rain(43.8,48.2,.011);for(let t=0;t<51;t+=.05+Math.random()*.22)if(t<25.9||t>30.5){const P=c.createStereoPanner();P.pan.value=Math.random()-.5;P.connect(M);nxMfNz(t,.006,.010+.03*Math.pow(Math.random(),4),'highpass',2600,.6,.001,P);}}
    const u=await c.startRendering(),L=u.getChannelData(0),Q=u.getChannelData(1),o=new Float32Array(L.length*2);for(let k=0;k<L.length;k++){o[2*k]=L[k];o[2*k+1]=Q[k];}let s='';const z=new Uint8Array(o.buffer);for(let k=0;k<z.length;k+=0x8000)s+=String.fromCharCode.apply(null,z.subarray(k,k+0x8000));return btoa(s);}`});
  for (const [n, air] of [['fx', 0], ['air', 1]]) { const B = Buffer.from(await p.evaluate(([e, a]) => __go(e, a), [E, air]), 'base64'); fs.writeFileSync(`${W}/${n}.f32`, B); const f = new Float32Array(B.buffer, B.byteOffset, B.length / 4), o = []; for (let s = 0; s < 50; s++) { let k = 0; for (let i = s * 96000; i < (s + 1) * 96000; i++) k = Math.max(k, Math.abs(f[i])); o.push(k.toFixed(2)); } console.log(n, o.join(' ')); }
  await b.close();
})();
