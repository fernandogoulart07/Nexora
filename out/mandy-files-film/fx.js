// The noises of MANDY FILES: the real ones of the page itself (nxMfNoises in scripts/mandy_files_sound.js: keys, stamp, paper, flashlight, sting, found, bell)
// and the ones the films already had (switch, spark, neon, coins, thud, swish), at the seconds of the picture (times.json, from info.js). New here, made with
// the same two generators: a television tube, a folder that lands, a card that turns, a steel drawer, a padlock, a page torn off, a mouse, a receipt that sticks.
//   NXV_WORK=… node fx.js → $NXV_WORK/fx.f32 and $NXV_WORK/air.f32 (stereo, 48 kHz)
const {chromium} = require('playwright'), fs = require('fs'), R = __dirname + '/../../scripts/', W = process.env.NXV_WORK;
const sound = fs.readFileSync(R + 'mandy_files_sound.js', 'utf8'), radio = fs.readFileSync(R + 'radio.py', 'utf8'), site = fs.readFileSync(__dirname + '/../daily-video/site_sfx.js', 'utf8');
const pick = n => { const a = radio.indexOf('function ' + n + '('); let i = radio.indexOf('{', radio.indexOf(')', a)), d = 0; for (let k = i; ; k++) { if (radio[k] === '{') d++; if (radio[k] === '}' && !--d) return radio.slice(a, k + 1); } };
const nz = sound.slice(sound.indexOf('function nxMfNz('), sound.indexOf('// the muted trumpet')), ns = sound.slice(sound.indexOf('const nxMfNoises'), sound.indexOf('function nxMfFx('));
const E = [], add = (t, n, g = 1, v) => E.push([t, n, g, v]), keys = (a, n, cps, g = .30) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * Math.random())); };
const T = JSON.parse(fs.readFileSync(__dirname + '/times.json')), F = T.FLIP, mouse = (...t) => t.forEach(x => add(x, 'mouse', 1));
// the lamp, the tube warming up, the page
add(.40, 'switch', 1.3); add(.46, 'spark', .35); add(.80, 'tube', 1.2); add(2.0, 'key', .6); add(2.0, 'spark', .3); add(3.9, 'silk', .30, .5);
// into the screen; the folders come out of it
add(6.32, 'swish', .8, .8); mouse(7.95); add(8.7, 'paper', .5); T.LIFT.forEach((t, i) => { add(t, 'paper', 1.1); add(t + .05, 'swish', .35 + .03 * i, .32); });
// seven folders on the table
T.LAND.forEach((t, i) => { add(t - .10, 'swish', .35, .12); add(t, 'slap', 1.05, i % 3); add(t, 'thud', .45); }); keys(11.62, 10, 26, .26); keys(12.82, 17, 40, .24);
add(15.3, 'silk', .35, .5);
// the cards: dealt, then every one that turns
for (let i = 0; i < 12; i++) add(17.58 + i * .032, 'card', .55); mouse(18.0, 18.4, 18.8, 19.6); F.forEach((t, i) => add(t + .05, 'flip', [6, 8, 12].includes(i) ? 1.5 : .85)); keys(17.78, 14, 30, .20); add(20.78, 'stamp', .35);
// in the dark
add(22.42, 'torch', 1); add(22.7, 'swish', .22, .6); add(23.5, 'swish', .22, .6); add(24.3, 'swish', .22, .6); keys(22.65, 18, 34, .20); keys(24.42, 18, 40, .20); add(25.58, 'mouse', 1); add(25.60, 'switch', 1.3); add(25.68, 'spark', .4); add(25.6, 'sting', .50); [25.86, 26.0, 26.13, 26.27, 26.4].forEach(t => add(t, 'stamp', .40));
// the receipts
add(27.25, 'paper', .8); mouse(28.0, 28.8); for (const t of [28.0, 28.8]) { add(t, 'swish', .45, .26); add(t + .22, 'stick', 1.2); } add(28.98, 'paper', .9); add(29.0, 'found', .38); keys(27.4, 18, 36, .20);
// solved
add(30.24, 'swish', .5, .14); add(30.4, 'stamp', 1.7); add(30.4, 'thud', 1.4); add(30.46, 'paper', .5); mouse(31.8); add(32.0, 'swish', .9, .6); add(32.05, 'paper', 1.1); add(32.72, 'slap', .35);
// two drawers for everybody
for (const t of Object.values(T.FREE)) { add(t - .02, 'drawer', 1.0, .36); add(t + .02, 'bell', .7); } keys(35.0, 20, 40, .22);
// the coins
T.STACK.forEach((s, k) => { for (let i = 0; i < 12; i++) add(s - .10 + i * .024, 'coin', .13 + .012 * i + .02 * k); add(s + .19, 'coin', .42); add(s + .18, 'thud', .30); }); keys(38.42, 36, 44, .20); mouse(39.6);
// five padlocks
Object.values(T.OPEN).forEach((t, i) => { add(t, 'lock', 1.25, i); add(t + .52, 'fall', .55, i); add(t + .10, 'drawer', .55, .40); }); keys(43.6, 40, 48, .18);
// every day a page
T.TEAR.forEach(t => { add(t - .02, 'tear', 1.1, .24); add(t + .24, 'swish', .5, .4); }); T.NEWF.forEach((t, i) => { add(t - .10, 'swish', .35, .12); add(t, 'slap', 1.0, i); }); mouse(45.9); add(48.4, 'paper', .5); keys(45.0, 18, 36, .20); keys(47.5, 23, 44, .20);
add(50.0, 'silk', .30, .5);
// the sign
[52.8, 52.86, 52.93].forEach(t => add(t, 'torch', .6)); for (let i = 0; i < 6; i++) add(52.8 + i * .045, 'spark', .7 + .3 * Math.random()); for (let i = 0; i < 5; i++) add(53.2 + i * .04, 'spark', .7 + .3 * Math.random()); for (let i = 0; i < 3; i++) add(53.6 + i * .06, 'spark', .6); for (let t = 52.85; t < 58.7; t += .5) add(t, 'neon', t < 53.2 ? .5 : .9); add(56.3, 'spark', .4);
for (let i = 0; i < 8; i++) add(53.0 + i * .7 + .2 * Math.random(), 'drop', .18, i); keys(54.0, 14, 24, .28); keys(55.0, 52, 50, .20); add(58.27, 'bell', .4);
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); await p.setContent('<html></html>');
  await p.addScriptTag({content: 'window.we={};let xe={bus:null,rv:null,dl:null};' + site + ';function nxF(m){return 440*2**((m-69)/12)}' + pick('nxTone') + pick('nxNoise') + nz + ns + `
  const tn=(f,t,d,g,o)=>nxTone(o&&o.w||"sine",f,t,d,g,{out:we.m,a:.002,...o}),nzs=(t,d,g,ty,f0,f1,q,n=14)=>{for(let i=0;i<n;i++){const u=i/n;nxMfNz(t+u*d,d/n*2.4,g*Math.sin(Math.PI*(u*.9+.08)),ty,f0*Math.pow(f1/f0,u),q,d/n);}};
  nxMfNoises.puff=t=>{nxMfNz(t,.05,.16,"bandpass",900,.8,.003);nxMfNz(t+.012,.20,.055,"highpass",5600,.7,.006);};
  nxMfNoises.coin=t=>{for(const [f,g,d] of [[2480,.05,.9],[4130,.038,.7],[6120,.024,.5],[7950,.012,.3]])tn(f*(1+.004*Math.random()),t,d,g);nxMfNz(t,.012,.16,"highpass",3800,.7,.001);};
  nxMfNoises.thud=t=>{tn(74,t,.26,.30,{f1:44});nxMfNz(t,.10,.34,"lowpass",260,.8,.002);nxMfNz(t,.03,.10,"bandpass",900,.8,.001);};
  nxMfNoises.slide=(t,d)=>{nzs(t,d,.050,"bandpass",900,560,.7,26);nzs(t,d,.060,"lowpass",300,180,.7,26);for(let i=0;i<d*26;i++)nxMfNz(t+d*Math.random(),.01,.03*Math.random(),"bandpass",1500+1600*Math.random(),1.6,.002);};
  nxMfNoises.silk=(t,d)=>{nzs(t,d,.040,"bandpass",2100,3200,.6,12);nzs(t,d,.030,"bandpass",620,460,.7,12);};
  nxMfNoises.spark=t=>{for(let i=0;i<7;i++)nxMfNz(t+.05*Math.random(),.008,.16*Math.random(),"highpass",2800,.7,.001);nxTone("sawtooth",120,t,.07,.030,{out:we.m,lp:2400,a:.001});};
  nxMfNoises.neon=t=>{for(const [f,g] of [[120,.010],[240,.007],[360,.004],[1440,.0009]])nxTone("sawtooth",f,t,.62,g,{out:we.m,lp:1900,a:.06,sus:1});};
  nxMfNoises.drop=(t,s)=>{const f=620+420*(((s*7.31)%1+1)%1);tn(f,t,.075,.13,{f1:f*1.9});tn(f*1.52,t+.028,.055,.060,{f1:f*2.6});nxMfNz(t,.006,.10,"highpass",2600,.7,.001);tn(f*.5,t+.004,.10,.040,{f1:f*.72});};
  nxMfNoises.steel=(t,k)=>{for(const [f,g,d] of [[212,.13,.5],[487,.10,.7],[911,.065,.55],[1630,.040,.40],[2740,.022,.28]])tn(f*(1+.07*k),t,d,g);nxMfNz(t,.03,.40,"bandpass",1500,.8,.001);nxMfNz(t,.10,.34,"lowpass",240,.8,.001);};
  nxMfNoises.switch=t=>{nxMfNz(t,.012,.55,"bandpass",1700,1.2,.0005);nxMfNz(t,.05,.40,"lowpass",300,.8,.001);tn(150,t,.12,.20,{f1:88});nxMfNz(t+.045,.010,.25,"bandpass",2500,1.6,.0005);tn(1240,t,.35,.018);};
  nxMfNoises.swish=(t,d)=>{nzs(t,d,.085,"bandpass",520,1900,.8,18);nzs(t+d*.1,d,.030,"highpass",3200,2400,.6,14);};
  nxMfNoises.creak=(t,d)=>{let u=0;while(u<d){const k=Math.sin(Math.PI*u/d),f=150+90*Math.sin(u*2.1)+40*k;tn(f,t+u,.05,.002+.018*k*(.5+Math.random()),{w:"sawtooth",lp:900});nxMfNz(t+u,.018,.001+.044*k*Math.random(),"bandpass",f*5,6,.002);u+=.028+.05*Math.random()*(1.3-k);}};nxMfNoises.cloth=t=>nzs(t,.5,.060,"bandpass",1200,700,.7,14);
  // new in this film
  nxMfNoises.tube=t=>{nxMfNz(t,.014,.45,"bandpass",1500,1.2,.0005);tn(62,t+.01,.50,.16,{f1:118});for(let i=0;i<34;i++){const u=i/34;nxMfNz(t+.02+u*.62,.034,.085*(1-u)*(1-u)*(.6+.8*Math.random()),"bandpass",2200+3800*Math.random(),.6,.002);}tn(5200,t+.05,1.6,.0030,{f1:9400,a:.25,sus:1});for(let i=0;i<6;i++)nxMfNz(t+.03+.2*Math.random(),.007,.14*Math.random(),"highpass",3200,.7,.001);};
  nxMfNoises.slap=(t,k)=>{nxMfNz(t,.030,.42,"bandpass",820,.7,.001);nxMfNz(t,.11,.34,"lowpass",240,.8,.002);tn(92,t,.16,.20,{f1:56});nxMfNz(t+.006,.09,.085,"highpass",2300,.7,.004);nxMfNz(t+.05,.12,.030,"bandpass",1700+300*(k||0),.7,.02);};
  nxMfNoises.flip=t=>{nxMfNz(t,.10,.050,"bandpass",1500,.8,.03,null,3600);nxMfNz(t+.11,.014,.24,"bandpass",2100,1.0,.0008);nxMfNz(t+.11,.035,.13,"lowpass",620,.8,.001);};
  nxMfNoises.drawer=(t,d)=>{for(let i=0;i<d*70;i++){const u=i/(d*70);nxMfNz(t+u*d,.022,.050*Math.sin(Math.PI*(.12+.80*u))*(.6+.7*Math.random()),"bandpass",620+520*u+120*Math.random(),1.6,.004);}for(const [f,g] of [[176,.020],[352,.012],[611,.008]])nxTone("sawtooth",f,t+.02,d,g,{out:we.m,lp:1100,a:.05,to:f*1.12,tt:d});nxMfNz(t+d,.030,.46,"bandpass",1050,.9,.001);nxMfNz(t+d,.09,.40,"lowpass",230,.8,.001);for(const [f,g,q] of [[241,.085,.45],[566,.055,.5],[1190,.028,.35]])tn(f,t+d,q,g);};
  nxMfNoises.lock=(t,k)=>{const q=1+.05*(k||0);nxMfNz(t,.010,.60,"bandpass",2600,1.4,.0005);tn(1850*q,t,.16,.060);tn(3120*q,t,.12,.034);nxMfNz(t+.055,.012,.50,"bandpass",1700,1.6,.0005);tn(980*q,t+.055,.20,.055);nxMfNz(t+.06,.05,.24,"lowpass",360,.8,.001);for(let i=0;i<5;i++)tn((2200+900*Math.random())*q,t+.09+.035*i,.05,.016*(1-i/6));};
  nxMfNoises.fall=(t,k)=>{for(const [u,g] of [[0,1],[.085,.5],[.14,.28],[.175,.15]]){nxMfNz(t+u,.016,.55*g,"bandpass",1300,1,.0006);for(const [f,h,d] of [[742,.070,.20],[1660,.050,.22],[2890,.030,.18]])tn(f*(1+.04*(k||0)),t+u,d,h*g);tn(84,t+u,.12,.16*g,{f1:52});}};
  nxMfNoises.tear=(t,d)=>{for(let i=0;i<d*170;i++){const u=i/(d*170);nxMfNz(t+u*d*(1-.15*Math.random()),.010,(.10+.20*u)*Math.random(),"bandpass",1500+2800*u+700*Math.random(),1.1,.0008);}nzs(t,d,.085,"highpass",2100,4200,.6,12);nxMfNz(t+d,.02,.22,"bandpass",1500,.9,.001);};
  nxMfNoises.mouse=t=>{nxMfNz(t,.006,.30,"bandpass",3100,1.8,.0004);nxMfNz(t+.075,.006,.17,"bandpass",3900,1.8,.0004);tn(1250,t,.02,.018);};
  nxMfNoises.stick=t=>{nxMfNz(t,.014,.30,"bandpass",1500,1.1,.0008);nxMfNz(t,.05,.20,"lowpass",420,.8,.001);nxMfNz(t+.01,.07,.040,"highpass",2600,.7,.004);};
  window.__go=async(E,air)=>{let seed=18;Math.random=()=>{seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
    const c=new OfflineAudioContext(2,60*48000,48000),nb=c.createBuffer(1,96000,48000),q=nb.getChannelData(0);for(let i=0;i<q.length;i++)q[i]=2*Math.random()-1;we.ctx=c;we.on=true;we.nb=nb;we.hum=null;
    const M=c.createGain(),K=c.createDynamicsCompressor();M.gain.value=.85;M.connect(K).connect(c.destination);xe.bus=M;xe.rv=c.createGain();xe.dl=c.createGain();
    if(!air){const now=Object.getOwnPropertyDescriptor(BaseAudioContext.prototype,'currentTime');for(const [t,n,g,v] of E){const G=c.createGain();G.gain.value=g;const P=c.createStereoPanner();P.pan.value=['card','flip','spark','silk','drop','lock','fall','stick'].includes(n)?-.6+1.2*Math.random():n==='coin'?-.7+1.4*Math.random():0;G.connect(P).connect(M);we.m=G;
      if(nxMfNoises[n])nxMfNoises[n](t,v);else{Object.defineProperty(c,'currentTime',{get:()=>t,configurable:true});ve[n]();delete c.currentTime;}}}
    else{const rain=(a,b,g)=>{for(const [pan,off] of [[-.8,.1],[.8,.9]]){const s=c.createBufferSource(),F=c.createBiquadFilter(),H=c.createBiquadFilter(),G=c.createGain(),P=c.createStereoPanner();s.buffer=nb;s.loop=true;F.type='lowpass';F.frequency.value=4200;H.type='highpass';H.frequency.value=700;P.pan.value=pan;G.gain.setValueAtTime(1e-4,a);G.gain.linearRampToValueAtTime(g,a+.3);G.gain.setValueAtTime(g,b-.3);G.gain.linearRampToValueAtTime(1e-4,b);s.connect(H).connect(F).connect(G).connect(P).connect(M);s.start(a,off);s.stop(b);}
        for(let t=a;t<b;t+=.018+Math.random()*.05){const P=c.createStereoPanner();P.pan.value=Math.random()*1.8-.9;P.connect(M);nxMfNz(t,.012+.02*Math.random(),g*(1+3.5*Math.random()),'bandpass',1800+4200*Math.random(),2,.001,P);}};
      rain(52.75,59.2,.040);for(let t=0;t<59;t+=.05+Math.random()*.22){const P=c.createStereoPanner();P.pan.value=Math.random()-.5;P.connect(M);nxMfNz(t,.006,.010+.03*Math.pow(Math.random(),4),'highpass',2600,.6,.001,P);}}
    const u=await c.startRendering(),L=u.getChannelData(0),Q=u.getChannelData(1),o=new Float32Array(L.length*2);for(let k=0;k<L.length;k++){o[2*k]=L[k];o[2*k+1]=Q[k];}let s='';const z=new Uint8Array(o.buffer);for(let k=0;k<z.length;k+=0x8000)s+=String.fromCharCode.apply(null,z.subarray(k,k+0x8000));return btoa(s);}`});
  for (const [n, air] of [['fx', 0], ['air', 1]]) { const B = Buffer.from(await p.evaluate(([e, a]) => __go(e, a), [E, air]), 'base64'); fs.writeFileSync(`${W}/${n}.f32`, B); const f = new Float32Array(B.buffer, B.byteOffset, B.length / 4), o = []; for (let s = 0; s < 59; s++) { let k = 0; for (let i = s * 96000; i < (s + 1) * 96000; i++) k = Math.max(k, Math.abs(f[i])); o.push(k.toFixed(2)); } console.log(n, o.join(' ')); }
  await b.close();
})();
