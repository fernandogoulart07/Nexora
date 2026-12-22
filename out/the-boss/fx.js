// The noises of THE BOSS: the real ones of the MANDY FILES page (nxMfNoises in scripts/mandy_files_sound.js) and of the site
// (out/daily-video/site_sfx.js), played by the same engine at the seconds of the film. Added, made with the same two
// generators: rain, an old record, matches, a coin, leather, thread and things that slide. NXV_WORK=… node fx.js → $NXV_WORK/fx.f32 and $NXV_WORK/air.f32 (stereo, 48 kHz)
const {chromium} = require('playwright'), fs = require('fs'), R = __dirname + '/../../scripts/', W = process.env.NXV_WORK;
const sound = fs.readFileSync(R + 'mandy_files_sound.js', 'utf8'), radio = fs.readFileSync(R + 'radio.py', 'utf8'), site = fs.readFileSync(__dirname + '/../daily-video/site_sfx.js', 'utf8');
const pick = n => { const a = radio.indexOf('function ' + n + '('); let i = radio.indexOf('{', radio.indexOf(')', a)), d = 0; for (let k = i; ; k++) { if (radio[k] === '{') d++; if (radio[k] === '}' && !--d) return radio.slice(a, k + 1); } };
const nz = sound.slice(sound.indexOf('function nxMfNz('), sound.indexOf('// the muted trumpet')), ns = sound.slice(sound.indexOf('const nxMfNoises'), sound.indexOf('function nxMfFx('));
const E = [], add = (t, n, g = 1, v) => E.push([t, n, g, v]);
const T = JSON.parse(fs.readFileSync(__dirname + '/times.json')), keys = (a, n, cps, g = .30) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * Math.random())); };
add(.46, 'strike', 1); add(3.36, 'blow', 1); add(3.50, 'out', .9);                                                   // the match
add(4.0, 'stamp', .7); add(4.0, 'pulse', .5); keys(6.1, 22, 34); add(6.80, 'bell', .45);
keys(8.35, 1, 1, 0); add(12.0, 'paper', 1); add(12.10, 'slide', .8, .85); add(12.95, 'stamp', .34); keys(12.5, 35, 44, .22);
add(14.02, 'coin', .8); add(14.30, 'coin', 1.1); add(14.62, 'coin', .7); keys(14.5, 18, 30, .22);
add(16.02, 'thud', .8); add(16.32, 'slide', 1.3, 1.45); keys(16.5, 37, 44, .22);
add(18.5, 'stamp', 1.35); add(18.5, 'thud', 1); add(18.5, 'pulse', .5); add(18.66, 'paper', .5); keys(18.75, 16, 34); add(19.25, 'bell', .5); [19.0, 19.5].forEach((t, i) => add(t, 'tock', 3.4, i));
add(20.24, 'zip', .8, .82); add(21.06, 'pluck', .8);
T.AT.forEach((t, k) => { add(t, 'card', k < 9 ? 1.0 : .42); add(t + .012, 'tick', k < 9 ? 1.4 : .5); }); add(22.0, 'stamp', .5);
add(26.0, 'stamp', .9); add(26.0, 'paper', .8); T.TH.forEach((t, k) => k % 2 || add(t - .40, 'zip', .20 + .006 * k, .36)); T.TH.forEach(t => add(t, 'tick', .40)); add(28.0, 'stamp', .9); add(28.0, 'pulse', .6); add(28.0, 'pluck', .9);
T.ON.forEach((t, k) => add(t, 'strike', k % 6 ? .13 : .34)); keys(34.15, 31, 46, .22); T.OFF.forEach((t, k) => add(t, k === 41 ? 'out' : 'puff', k === 41 ? 1 : .36));
keys(42.75, 17, 22, .34); add(42.35, 'creak', .8, 2.4); add(45.02, 'torch', 1.1); add(45.05, 'torch', .5); add(45.10, 'torch', .9); add(45.02, 'thud', .7); add(46.5, 'stamp', .4);
for (let i = 0; i < 9; i++) add(48.02 + i * .045 + .02 * Math.random(), 'coin', .22 + .2 * Math.random()); for (let i = 0; i < 9; i++) add(49.0 + i * .045 + .02 * Math.random(), 'coin', .22 + .2 * Math.random()); add(48.05, 'creak', .30, .4); add(49.5, 'creak', .22, .6); keys(51.0, 34, 60, .24);
add(55.24, 'found', .42); add(55.95, 'cloth', .8); add(56.82, 'reel', .6); add(57.0, 'stamp', .75); keys(57.5, 46, 70, .30); keys(58.25, 33, 50, .30); add(58.95, 'bell', .7); add(60.35, 'torch', .7);
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); await p.setContent('<html></html>');
  await p.addScriptTag({content: 'window.we={};let xe={bus:null,rv:null,dl:null};' + site + ';function nxF(m){return 440*2**((m-69)/12)}' + pick('nxTone') + pick('nxNoise') + nz + ns + `
  nxMfNoises.buzz=t=>{for(const [f,g] of [[100,.016],[200,.010],[300,.006],[1200,.0012]])nxTone("sawtooth",f,t,1.5,g,{out:we.m,lp:1600,a:.02,sus:1});};
  const tn=(f,t,d,g,o)=>nxTone(o&&o.w||"sine",f,t,d,g,{out:we.m,a:.002,...o}),nzs=(t,d,g,ty,f0,f1,q,n=14)=>{for(let i=0;i<n;i++){const u=i/n;nxMfNz(t+u*d,d/n*2.4,g*Math.sin(Math.PI*(u*.9+.08)),ty,f0*Math.pow(f1/f0,u),q,d/n);}};
  nxMfNoises.strike=t=>{for(let i=0;i<9;i++)nxMfNz(t-.11+i*.013,.02,.05+.03*Math.random(),"bandpass",2600+1800*Math.random(),1.4,.002);nxMfNz(t+.01,.09,.34,"highpass",1800,.6,.004);nxMfNz(t+.05,.55,.17,"bandpass",1500,.7,.02);nxMfNz(t+.04,.95,.07,"highpass",4200,.6,.06);nxMfNz(t+.02,.35,.20,"lowpass",240,.7,.02);for(let i=0;i<16;i++)nxMfNz(t+.1+1.6*Math.random(),.006,.05*Math.random(),"highpass",3000,.7,.001);};
  nxMfNoises.blow=t=>{nzs(t,.34,.17,"bandpass",620,1500,.9,12);nzs(t+.02,.30,.07,"bandpass",2600,3800,.8,10);};
  nxMfNoises.out=t=>{nxMfNz(t,.10,.10,"lowpass",420,.7,.004);nxMfNz(t+.02,.42,.055,"highpass",5200,.7,.01);};nxMfNoises.puff=t=>{nxMfNz(t,.05,.16,"bandpass",900,.8,.003);nxMfNz(t+.012,.20,.055,"highpass",5600,.7,.006);};
  nxMfNoises.coin=t=>{for(const [f,g,d] of [[2480,.05,.9],[4130,.038,.7],[6120,.024,.5],[7950,.012,.3]])tn(f*(1+.004*Math.random()),t,d,g);nxMfNz(t,.012,.16,"highpass",3800,.7,.001);};
  nxMfNoises.thud=t=>{tn(74,t,.26,.30,{f1:44});nxMfNz(t,.10,.34,"lowpass",260,.8,.002);nxMfNz(t,.03,.10,"bandpass",900,.8,.001);};
  nxMfNoises.slide=(t,d)=>{nzs(t,d,.050,"bandpass",900,560,.7,26);nzs(t,d,.060,"lowpass",300,180,.7,26);for(let i=0;i<d*26;i++)nxMfNz(t+d*Math.random(),.01,.03*Math.random(),"bandpass",1500+1600*Math.random(),1.6,.002);};
  nxMfNoises.zip=(t,d)=>{for(let i=0;i<d*60;i++){const u=i/(d*60);nxMfNz(t+u*d,.012,.050*(.5+.5*Math.sin(Math.PI*u)),"bandpass",1500+2600*u,3,.001);}};nxMfNoises.pluck=t=>{for(const [f,g] of [[196,.12],[392,.06],[590,.03]])tn(f,t,.5,g,{w:"triangle",lp:1800});nxMfNz(t,.01,.12,"highpass",1800,.7,.001);};
  nxMfNoises.creak=(t,d)=>{let u=0;while(u<d){const k=Math.sin(Math.PI*u/d),f=150+90*Math.sin(u*2.1)+40*k;tn(f,t+u,.05,.002+.018*k*(.5+Math.random()),{w:"sawtooth",lp:900});nxMfNz(t+u,.018,.001+.044*k*Math.random(),"bandpass",f*5,6,.002);u+=.028+.05*Math.random()*(1.3-k);}};nxMfNoises.cloth=t=>nzs(t,.5,.060,"bandpass",1200,700,.7,14);
  window.__go=async(E,air)=>{let seed=18;Math.random=()=>{seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
    const c=new OfflineAudioContext(2,61.5*48000,48000),nb=c.createBuffer(1,96000,48000),q=nb.getChannelData(0);for(let i=0;i<q.length;i++)q[i]=2*Math.random()-1;we.ctx=c;we.on=true;we.nb=nb;we.hum=null;
    const M=c.createGain(),K=c.createDynamicsCompressor();M.gain.value=.85;M.connect(K).connect(c.destination);xe.bus=M;xe.rv=c.createGain();xe.dl=c.createGain();
    if(!air){const now=Object.getOwnPropertyDescriptor(BaseAudioContext.prototype,'currentTime');for(const [t,n,g,v] of E){const G=c.createGain();G.gain.value=g;const P=c.createStereoPanner();P.pan.value=['card','tick','puff','zip','strike'].includes(n)?-.6+1.2*Math.random():n==='coin'&&t>47?(t<48.9?-.6:.6):0;G.connect(P).connect(M);we.m=G;
      if(nxMfNoises[n])nxMfNoises[n](t,v);else{Object.defineProperty(c,'currentTime',{get:()=>t,configurable:true});ve[n]();delete c.currentTime;}}}
    else{const rain=(a,b,g)=>{for(const [pan,off] of [[-.8,.1],[.8,.9]]){const s=c.createBufferSource(),F=c.createBiquadFilter(),H=c.createBiquadFilter(),G=c.createGain(),P=c.createStereoPanner();s.buffer=nb;s.loop=true;F.type='lowpass';F.frequency.value=4200;H.type='highpass';H.frequency.value=700;P.pan.value=pan;G.gain.setValueAtTime(1e-4,a);G.gain.linearRampToValueAtTime(g,a+.3);G.gain.setValueAtTime(g,b-.3);G.gain.linearRampToValueAtTime(1e-4,b);s.connect(H).connect(F).connect(G).connect(P).connect(M);s.start(a,off);s.stop(b);}
        for(let t=a;t<b;t+=.018+Math.random()*.05){const P=c.createStereoPanner();P.pan.value=Math.random()*1.8-.9;P.connect(M);nxMfNz(t,.012+.02*Math.random(),g*(1+3.5*Math.random()),'bandpass',1800+4200*Math.random(),2,.001,P);}};
      rain(0,8.05,.009);rain(7.98,12.05,.036);rain(29.95,34.05,.013);rain(41.9,48.1,.009);rain(51.95,61.4,.010);for(let t=0;t<61;t+=.05+Math.random()*.22)if(t<41.4||t>42.1){const P=c.createStereoPanner();P.pan.value=Math.random()-.5;P.connect(M);nxMfNz(t,.006,.010+.03*Math.pow(Math.random(),4),'highpass',2600,.6,.001,P);}}
    const u=await c.startRendering(),L=u.getChannelData(0),Q=u.getChannelData(1),o=new Float32Array(L.length*2);for(let k=0;k<L.length;k++){o[2*k]=L[k];o[2*k+1]=Q[k];}let s='';const z=new Uint8Array(o.buffer);for(let k=0;k<z.length;k+=0x8000)s+=String.fromCharCode.apply(null,z.subarray(k,k+0x8000));return btoa(s);}`});
  for (const [n, air] of [['fx', 0], ['air', 1]]) { const B = Buffer.from(await p.evaluate(([e, a]) => __go(e, a), [E, air]), 'base64'); fs.writeFileSync(`${W}/${n}.f32`, B); const f = new Float32Array(B.buffer, B.byteOffset, B.length / 4), o = []; for (let s = 0; s < 61; s++) { let k = 0; for (let i = s * 96000; i < (s + 1) * 96000; i++) k = Math.max(k, Math.abs(f[i])); o.push(k.toFixed(2)); } console.log(n, o.join(' ')); }
  await b.close();
})();
