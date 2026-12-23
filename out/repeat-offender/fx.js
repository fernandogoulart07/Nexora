// The noises of THE REPEAT OFFENDER: the real ones of the page itself (nxMfNoises in scripts/mandy_files_sound.js: keys, bell, tock) and the ones the
// films already had (coin, thud, swish, silk, spark, neon, drop, switch), at the seconds of the picture (times.json, from info.js). New here, made with the
// same two generators: the lever and its ratchet, a wheel that runs and a wheel that stops, a coin in the slit, a coin in the cup, a lamp that comes on,
// the printer of the receipt, and the machine when somebody pulls its plug.
//   NXV_WORK=… node fx.js → $NXV_WORK/fx.f32 and $NXV_WORK/air.f32 (stereo, 48 kHz)
const {chromium} = require('playwright'), fs = require('fs'), R = __dirname + '/../../scripts/', W = process.env.NXV_WORK;
const sound = fs.readFileSync(R + 'mandy_files_sound.js', 'utf8'), radio = fs.readFileSync(R + 'radio.py', 'utf8'), site = fs.readFileSync(__dirname + '/../daily-video/site_sfx.js', 'utf8');
const pick = n => { const a = radio.indexOf('function ' + n + '('); let i = radio.indexOf('{', radio.indexOf(')', a)), d = 0; for (let k = i; ; k++) { if (radio[k] === '{') d++; if (radio[k] === '}' && !--d) return radio.slice(a, k + 1); } };
const nz = sound.slice(sound.indexOf('function nxMfNz('), sound.indexOf('// the muted trumpet')), ns = sound.slice(sound.indexOf('const nxMfNoises'), sound.indexOf('function nxMfFx('));
const E = [], add = (t, n, g = 1, v) => E.push([t, n, g, v]), keys = (a, n, cps, g = .30) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * Math.random())); };
const T = JSON.parse(fs.readFileSync(__dirname + '/times.json')), BR = 5 / 3, B = BR / 4, b = (n, q = 0) => n * BR + q * B, S3 = T.STOPS;
// a coin turns, and goes in; the lamps come on, one after the other
add(.12, 'spin', .8, 1.35); add(T.COIN, 'slit', 1.5); for (let i = 0; i < 22; i++) add(T.COIN + .10 + i * 1.02 / 22, 'lamp', .34 + .012 * i, i); add(T.COIN + 1.02, 'spark', .5); add(T.COIN + 1.0, 'hum', .8, 1.4); add(b(2), 'thud', .7); add(b(2, 2), 'thud', .7); keys(b(3), 8, 26, .3);
// her
add(6.98, 'silk', .30, .4); add(11.1, 'silk', .24, .4);
// the lever, three wheels, three stops
add(b(7), 'swish', .4, .5); add(b(7, 1) - .02, 'glove', .7, .2); keys(b(7, 1), 18, 40, .18); add(T.PULL_T[0], 'lever', 1.5, .30); add(T.PULL_T[0] + .74, 'spring', 1.1); add(T.GO0, 'whirr', 1.0, S3[0][2] - T.GO0); S3[0].forEach((t, i) => add(t, 'stop', 1.15 + .1 * i, i)); add(S3[0][2] + .02, 'ding', .7);
keys(b(8, 2) + .1, 34, 46, .22); keys(b(9), 38, 46, .22);
// eight on the beat, sixteen on the half beat
T.PULL_T.slice(1, 9).forEach((t, i) => { add(t, 'lever', .9, .13); add(S3[i + 1][0] - .20, 'whirr', .7, .20); S3[i + 1].forEach((z, k) => add(z, 'stop', .62 + .05 * k, k)); add(S3[i + 1][2], 'ding', .26); });
S3.slice(9).forEach((z, j) => { add(z[2] - .10, 'whirr', .5, .10); add(z[2], 'stop', .8 + .02 * j, j % 3); j % 2 && add(z[2], 'lever', .4, .06); });
add(b(14), 'stop', 1.6, 0); add(b(14), 'thud', 1.0); add(b(14, 1), 'thud', .6); add(b(14, 3), 'thud', .6); add(b(14, 1) + .2, 'spring', .5); keys(b(15), 24, 44, .22);
// in her eyes
add(b(16), 'whirr', .55, B * 4); add(b(17), 'stop', .9, 0); add(b(17), 'whirr', .40, B); add(b(17, 1), 'stop', .95, 1); add(b(17, 1), 'whirr', .28, B); add(b(17, 2), 'stop', 1.05, 2); add(29.36, 'silk', .3, .4);
// coins in the cup; then many
T.DROPS.forEach((t, i) => { add(t + .24, 'cup', .62, i); add(t + .38, 'cup', .22, i + 3); }); keys(b(19, 1), 22, 40, .16); keys(b(20), 26, 44, .16);
T.GUSH.forEach((t, i) => { add(t, 'cup', .34, i); add(t + .36, 'coin', .40); i % 2 && add(t + .56, 'coin', .18); }); for (let i = 0; i < 11; i++) add(b(21) + i * B / 2, 'ding', .22); add(b(21, 3), 'spin', .6, 1.6); add(b(23) + .02, 'settle', .8, .9); add(b(23), 'thud', .6); add(b(23, 1), 'thud', .6); keys(b(23, 2), 30, 50, .16);
// one, two, three
add(b(24) + .10, 'lever', 1.4, .26); add(b(24) + .62, 'spring', 1.0); add(T.JGO, 'whirr', .9, T.JACK[0] - T.JGO); add(T.JACK[0], 'stop', 1.5, 0); add(T.JACK[0], 'whirr', .6, T.JACK[1] - T.JACK[0]); add(T.JACK[1], 'stop', 1.5, 1); add(T.JACK[1], 'whirr', .45, T.JACK[2] - T.JACK[1]); add(T.JACK[2], 'stop', 1.8, 2); add(T.JACK[2], 'thud', .9); for (let i = 0; i < 16; i++) add(T.JACK[2] + .05 + i * B / 2, 'ding', .34 - .012 * i); keys(b(27, 1), 34, 40, .2);
// she read it; the receipt, a row at a time; and what is left
add(48.96, 'silk', .3, .4); add(52.1, 'silk', .24, .4); add(b(32), 'hum', .5, 5.6); T.ROW.forEach((t, i) => add(t, 'print', .85, i)); add(T.KEPT - .10, 'print', 1.1, 3); add(T.KEPT, 'stop', 1.5, 0); add(T.KEPT, 'thud', 1.0); add(T.KEPT + .5, 'silk', .3, .6);
// the wink, and the plug
add(60.18, 'silk', .28, .4); add(T.WINK, 'bell', .35); add(T.PLUG - .05, 'switch', 1.6); add(T.PLUG, 'plug', 1.4); add(T.PLUG + .03, 'spark', .9); add(T.PLUG + .12, 'spark', .5);
// the sign
{ const n = b(39, 1), m = b(39, 3); [0, .06, .13].forEach(q => add(n + q, 'switch', .5)); for (let i = 0; i < 6; i++) add(n + i * .06, 'spark', .7 + .3 * Math.random()); for (let i = 0; i < 5; i++) add(m + i * .05, 'spark', .7 + .3 * Math.random()); for (let i = 0; i < 12; i++) add(n + .3 + i * .48, 'neon', .8); for (let i = 0; i < 9; i++) add(65.2 + i * .70 + .2 * Math.random(), 'drop', .18, i); keys(b(41), 30, 42, .24); keys(b(41, 2), 46, 54, .18); add(b(42), 'bell', .35); }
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
  nxMfNoises.finger=(t,f)=>{nxMfNz(t,.020,.30,"lowpass",760-60*(f||0),.9,.001);nxMfNz(t,.008,.10,"bandpass",1900,1.0,.0006);tn(128-9*(f||0),t,.07,.15,{f1:82});};
  nxMfNoises.chip=(t,k)=>{const q=1+.018*(k||0);for(const [f,g,d] of [[1710,.040,.045],[2950,.030,.034],[4480,.018,.022]])tn(f*q,t,d,g);nxMfNz(t,.007,.34,"bandpass",2500*q,1.2,.0004);nxMfNz(t+.034,.006,.14,"bandpass",2900*q,1.4,.0004);nxMfNz(t,.03,.12,"lowpass",420,.8,.001);};
  nxMfNoises.glove=(t,d)=>{nzs(t,d,.12,"bandpass",980,1500,.6,12);nzs(t+d*.35,d*.6,.070,"highpass",2700,3300,.6,9);nxMfNz(t+d*.92,.06,.20,"lowpass",300,.8,.004);nxMfNz(t+d*.92,.020,.050,"bandpass",1200,.8,.002);};
  nxMfNoises.wet=(t,k)=>{for(let i=0;i<9;i++){const u=t+.012+.22*Math.pow(Math.random(),1.5),f=360+700*Math.random();tn(f,u,.035+.03*Math.random(),.050*Math.random()+.015,{f1:f*(1.7+.6*Math.random())});nxMfNz(u,.012,.09*Math.random(),"bandpass",900+1500*Math.random(),2.4,.002);}nxMfNz(t,.12,.16,"lowpass",520,.9,.008);};
  nxMfNoises.gear=(t,k)=>{nxMfNz(t,.006,.32,"bandpass",3300+140*(k||0),1.8,.0004);for(const [f,g,d] of [[1240,.030,.07],[2790,.022,.05],[5130,.010,.03]])tn(f*(1+.03*(k||0)),t,d,g);nxMfNz(t+.004,.03,.10,"lowpass",460,.8,.001);};
  nxMfNoises.spin=(t,d)=>{let u=0,k=0;while(u<d){const q=.030+.045*u/d;tn(3150+260*(k%2),t+u,.10,.020+.012*Math.sin(k*1.3));tn(5230,t+u,.05,.008);nxMfNz(t+u,.004,.05,"highpass",4200,.7,.0006);u+=q;k++;}};
  nxMfNoises.settle=(t,d)=>{let u=0,k=0;while(u<d){tn(2480+40*k,t+u,.05,.045*(1-u/d)+.006);nxMfNz(t+u,.005,.16*(1-u/d)+.02,"bandpass",3200,1,.0006);u+=.085*Math.pow(1-u/d,1.1)+.012;k++;}nxMfNz(t+d,.02,.2,"bandpass",1500,1,.001);};
  nxMfNoises.slit=t=>{nxMfNz(t-.06,.05,.12,"bandpass",3600,1.4,.01);for(const [f,g,d] of [[2480,.06,.10],[4130,.045,.08]])tn(f,t,d,g);nxMfNz(t,.010,.50,"bandpass",2400,1.2,.0005);[.11,.19,.25,.30].forEach((u,i)=>{nxMfNz(t+u,.012,.30-.05*i,"bandpass",1500-180*i,1.2,.0006);tn(1900-260*i,t+u,.09,.05-.008*i);});nxMfNz(t+.36,.05,.45,"lowpass",420,.9,.001);tn(98,t+.36,.20,.26,{f1:58});nxMfNz(t+.36,.012,.35,"bandpass",1250,1,.0006);};
  nxMfNoises.lamp=(t,k)=>{nxMfNz(t,.006,.22,"bandpass",2600+60*(k||0),1.6,.0004);tn(1180+22*(k||0),t,.05,.016);nxMfNz(t,.03,.08,"lowpass",500,.8,.001);};
  nxMfNoises.hum=(t,d)=>{for(const [f,g] of [[100,.016],[200,.012],[300,.006]])nxTone("sawtooth",f,t,d,g,{out:we.m,lp:900,a:.12,sus:1});};
  nxMfNoises.lever=(t,d)=>{const n=Math.max(3,Math.round(d*34));for(let i=0;i<n;i++){const u=Math.pow(i/n,.8)*d;nxMfNz(t+u,.008,.26,"bandpass",1700+500*i/n,1.6,.0005);tn(880+240*i/n,t+u,.035,.022);}nxMfNz(t+d,.030,.50,"bandpass",980,.9,.001);nxMfNz(t+d,.10,.45,"lowpass",260,.8,.001);tn(82,t+d,.18,.26,{f1:50});for(const [f,g] of [[392,.05],[873,.03],[1510,.02]])tn(f,t+d,.22,g);};
  nxMfNoises.spring=t=>{tn(196,t,.26,.030,{f1:320});for(let i=0;i<5;i++)tn(420+90*i,t+.03+.05*i,.06,.022*(1-i/6),{w:"triangle"});nxMfNz(t,.14,.09,"bandpass",1300,.8,.02);nxMfNz(t+.20,.02,.22,"bandpass",1150,1,.001);nxMfNz(t+.20,.06,.18,"lowpass",300,.8,.001);};
  nxMfNoises.whirr=(t,d)=>{const n=Math.round(d*58);for(let i=0;i<n;i++){const u=i/n;nxMfNz(t+u*d,.010,(.055+.05*Math.sin(Math.PI*u))*(.7+.5*Math.random()),"bandpass",1250+500*Math.random(),1.4,.001);}nzs(t,d,.050,"bandpass",420,640,.8,Math.max(4,Math.round(d*14)));};
  nxMfNoises.stop=(t,k)=>{const q=1+.10*(k||0);nxMfNz(t,.014,.52,"bandpass",1350*q,1,.0005);nxMfNz(t,.07,.42,"lowpass",290,.8,.001);tn(118*q,t,.13,.26,{f1:70});for(const [f,g,d] of [[655,.050,.10],[1420,.030,.07],[2310,.016,.05]])tn(f*q,t,d,g);nxMfNz(t+.045,.008,.16,"bandpass",1900*q,1.4,.0005);};
  nxMfNoises.ding=t=>{for(const [f,g,d] of [[1975,.075,.55],[3951,.040,.40],[5340,.022,.30],[7120,.010,.18]])tn(f,t,d,g);nxMfNz(t,.005,.14,"highpass",3600,.7,.0005);};
  nxMfNoises.cup=(t,k)=>{const q=1+.05*(((k||0)*7)%5-2);for(const [f,g,d] of [[2210,.055,.30],[3480,.040,.24],[5150,.022,.16]])tn(f*q,t,d,g);for(const [f,g,d] of [[610,.045,.22],[1130,.030,.18]])tn(f,t,d,g);nxMfNz(t,.010,.36,"bandpass",2700*q,1.1,.0005);nxMfNz(t+.05,.008,.12,"bandpass",3300*q,1.3,.0005);};
  nxMfNoises.print=(t,k)=>{for(let i=0;i<9;i++){nxMfNz(t+i*.0125,.007,.20*(.7+.5*Math.random()),"bandpass",2300+90*(k%4),1.8,.0004);tn(1040+30*(k%3),t+i*.0125,.010,.020,{w:"square",lp:2600});}nxMfNz(t+.125,.020,.22,"bandpass",900,1,.001);nxMfNz(t+.125,.04,.14,"lowpass",300,.8,.001);};
  nxMfNoises.plug=t=>{nxMfNz(t,.018,.60,"bandpass",1500,1,.0005);nxMfNz(t,.08,.50,"lowpass",300,.8,.001);tn(120,t,.62,.18,{f1:26});nxTone("sawtooth",220,t,.60,.050,{out:we.m,lp:1100,a:.002,to:38,tt:.55});for(let i=0;i<14;i++){const u=i/14;nxMfNz(t+.05+u*u*.7,.010,.20*(1-u),"bandpass",1250-500*u,1.2,.0006);}};
  window.__go=async(E,air)=>{let seed=18;Math.random=()=>{seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
    const c=new OfflineAudioContext(2,(air?73:12)*48000,48000),nb=c.createBuffer(1,96000,48000),q=nb.getChannelData(0);for(let i=0;i<q.length;i++)q[i]=2*Math.random()-1;we.ctx=c;we.on=true;we.nb=nb;we.hum=null;
    const M=c.createGain(),K=c.createDynamicsCompressor();M.gain.value=.85;M.connect(K).connect(c.destination);xe.bus=M;xe.rv=c.createGain();xe.dl=c.createGain();
    if(!air){const now=Object.getOwnPropertyDescriptor(BaseAudioContext.prototype,'currentTime');for(const [t,n,g,v] of E){const G=c.createGain();G.gain.value=g;const P=c.createStereoPanner();P.pan.value=['card','chip','spark','silk','drop','gear','finger','cup','lamp'].includes(n)?-.6+1.2*Math.random():n==='coin'?-.7+1.4*Math.random():0;G.connect(P).connect(M);we.m=G;
      if(nxMfNoises[n])nxMfNoises[n](t,v);else{Object.defineProperty(c,'currentTime',{get:()=>t,configurable:true});ve[n]();delete c.currentTime;}}}
    else{const rain=(a,b,g)=>{for(const [pan,off] of [[-.8,.1],[.8,.9]]){const s=c.createBufferSource(),F=c.createBiquadFilter(),H=c.createBiquadFilter(),G=c.createGain(),P=c.createStereoPanner();s.buffer=nb;s.loop=true;F.type='lowpass';F.frequency.value=4200;H.type='highpass';H.frequency.value=700;P.pan.value=pan;G.gain.setValueAtTime(1e-4,a);G.gain.linearRampToValueAtTime(g,a+.3);G.gain.setValueAtTime(g,b-.3);G.gain.linearRampToValueAtTime(1e-4,b);s.connect(H).connect(F).connect(G).connect(P).connect(M);s.start(a,off);s.stop(b);}
        for(let t=a;t<b;t+=.018+Math.random()*.05){const P=c.createStereoPanner();P.pan.value=Math.random()*1.8-.9;P.connect(M);nxMfNz(t,.012+.02*Math.random(),g*(1+3.5*Math.random()),'bandpass',1800+4200*Math.random(),2,.001,P);}};
      rain(64.9,71.7,.040);for(let t=0;t<72;t+=.05+Math.random()*.22){const P=c.createStereoPanner();P.pan.value=Math.random()-.5;P.connect(M);nxMfNz(t,.006,.010+.03*Math.pow(Math.random(),4),'highpass',2600,.6,.001,P);}}
    const u=await c.startRendering(),L=u.getChannelData(0),Q=u.getChannelData(1),o=new Float32Array(L.length*2);for(let k=0;k<L.length;k++){o[2*k]=L[k];o[2*k+1]=Q[k];}let s='';const z=new Uint8Array(o.buffer);for(let k=0;k<z.length;k+=0x8000)s+=String.fromCharCode.apply(null,z.subarray(k,k+0x8000));return btoa(s);}`});
  const get = async (e, air) => { const B = Buffer.from(await p.evaluate(([e, a]) => __go(e, a), [e, air]), 'base64'); return new Float32Array(B.buffer, B.byteOffset, B.length / 4); };
  const out = new Float32Array(73 * 96000); for (let s0 = 0; s0 < 72; s0 += 8) { const f = await get(E.filter(e => e[0] >= s0 && e[0] < s0 + 8).map(([t, ...r]) => [t - s0, ...r]), 0); for (let i = 0; i < f.length && s0 * 96000 + i < out.length; i++) out[s0 * 96000 + i] += f[i]; }      // slices of 8 s, each with its tail: the work no longer grows with the square of the length
  for (const [n, f] of [['fx', out], ['air', await get([], 1)]]) { fs.writeFileSync(`${W}/${n}.f32`, Buffer.from(f.buffer, f.byteOffset, f.length * 4)); const o = []; for (let s = 0; s < 72; s++) { let k = 0; for (let i = s * 96000; i < (s + 1) * 96000; i++) k = Math.max(k, Math.abs(f[i])); o.push(k.toFixed(2)); } console.log(n, o.join(' ')); }
  await b.close(); process.exit(0);
})();
