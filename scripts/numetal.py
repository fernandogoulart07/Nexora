"""NU METAL editável (pedido do dono, 03/12/2026): "quero personalizar manualmente, com instrumentos, compassos e tudo".

Uma música do NU METAL é um JSON ("song"):
  {v:1, bpm, sw (swing), dist (distorção), padChord ("sombrio"|"menor"|"power"), bassFollow (baixo segue a guitarra),
   uom: {mode: "rise"|"dive"|"flat", wob (0..8 Hz), vowel (0..1)} (UOOOM: faixa extra, nova), vol: {faixa: 0..1.5}, mute: {faixa: true},
   bars: [ {gtr:[16], lead:[16], pad:[16], kick:[16], snare:[16], hat:[16], ride:[16], crash:[16], scratch:[16]} ]}
  - faixas com nota (gtr, lead, pad): cada passo é null ou [nota MIDI, duração em passos (1..16), extra]
    extra: gtr = acento; lead = segunda voz (terça acima); pad = acorde da nota (0 = o da música, 1 menor, 2 sombrio,
    3 power, 4 maior, 5 sus2).
  padAtk = ataque da harmonia em segundos (padrão 0,25; antes era ~1 s).
  - bateria: 0 (nada), 1 (normal), 2 (forte).
Cada compasso tem 16 passos (semicolcheias).

NM_JS = o tocador (mesmo código no rádio do site e no estúdio). Usa as funções do rádio: nxF, nxTone, nxNoise, NXD,
we.ctx, xe.bus/rv/dl. preset_default() = a NU METAL original do site, escrita nesse formato (ponto de partida do estúdio).
"""
import json

TRACKS = ['gtr', 'lead', 'pad', 'uom', 'kick', 'snare', 'hat', 'ride', 'crash', 'scratch']

NM_JS = r'''const NMCH=["","menor","sombrio","power","maior","sus2"],NM={dz:null,dzb:null,k:0};function nmDist(k){const c=we.ctx;if(!NM.dz||NM.dzb!==xe.bus||NM.k!==k){const sh=c.createWaveShaper(),N=2048,cu=new Float32Array(N);for(let i=0;i<N;i++)cu[i]=Math.tanh((i/N*2-1)*k);sh.curve=cu;sh.oversample="4x";const pre=c.createGain(),hp=c.createBiquadFilter(),lp=c.createBiquadFilter(),pk=c.createBiquadFilter(),o=c.createGain();hp.type="highpass";hp.frequency.value=70;lp.type="lowpass";lp.frequency.value=3800;pk.type="peaking";pk.frequency.value=800;pk.gain.value=-6;pk.Q.value=1.1;o.gain.value=.085;pre.connect(hp).connect(sh).connect(lp).connect(pk).connect(o).connect(xe.bus);NM.dz=pre;NM.dzb=xe.bus;NM.k=k}return NM.dz}
function nmUom(S,m,dur,t,v){const c=we.ctx,U=S.uom||{},f0=nxF(m),mode=U.mode||"rise",wob=+U.wob||0,vw=U.vowel==null?1:+U.vowel,end=t+dur;const sh=c.createWaveShaper(),N=1024,cu=new Float32Array(N);for(let i=0;i<N;i++)cu[i]=Math.tanh((i/N*2-1)*(S.dist||26)*.6);sh.curve=cu;const bp=c.createBiquadFilter(),lp=c.createBiquadFilter(),G=c.createGain(),pre=c.createGain();pre.gain.value=.6;bp.type="bandpass";bp.Q.value=2.2+2*vw;lp.type="lowpass";lp.frequency.value=2600;
const a=Math.min(.35*dur,.6);bp.frequency.setValueAtTime(260,t);bp.frequency.exponentialRampToValueAtTime(260+620*vw+120,t+a);bp.frequency.setValueAtTime(260+620*vw+120,Math.max(t+a,end-.45*dur));bp.frequency.exponentialRampToValueAtTime(200,end);
G.gain.setValueAtTime(1e-4,t);G.gain.exponentialRampToValueAtTime(.3*v,t+.05);G.gain.setValueAtTime(.3*v,Math.max(t+.06,end-.12));G.gain.exponentialRampToValueAtTime(1e-4,end+.25);
pre.connect(sh).connect(bp).connect(lp).connect(G).connect(xe.bus);G.connect(xe.rv);
let L=null;if(wob>0){L=c.createOscillator();const LG=c.createGain();L.frequency.value=wob;LG.gain.value=300*vw+150;L.connect(LG).connect(bp.frequency);L.start(t);L.stop(end+.3)}
[[1,"sawtooth"],[1.006,"sawtooth"],[.5,"square"]].forEach(([mul,ty])=>{const x=c.createOscillator();x.type=ty;const f=f0*mul;if(mode==="rise"){x.frequency.setValueAtTime(f/2,t);x.frequency.exponentialRampToValueAtTime(f,t+Math.min(.5*dur,.9))}else if(mode==="dive"){x.frequency.setValueAtTime(f,t);x.frequency.setValueAtTime(f,t+.3*dur);x.frequency.exponentialRampToValueAtTime(f/2,end)}else x.frequency.setValueAtTime(f,t);x.connect(pre);x.start(t);x.stop(end+.3)})}
function nmLead(m,dur,t,g,k){const c=we.ctx,f=nxF(m),end=t+dur;if(!NM.lc||NM.lk!==k){const N=2048;NM.lc=new Float32Array(N);for(let i=0;i<N;i++)NM.lc[i]=Math.tanh((i/N*2-1)*k*1.6);NM.lk=k}const sh=c.createWaveShaper();sh.curve=NM.lc;sh.oversample="2x";const hp=c.createBiquadFilter(),pk=c.createBiquadFilter(),lp=c.createBiquadFilter(),G=c.createGain(),pre=c.createGain();pre.gain.value=.7;hp.type="highpass";hp.frequency.value=180;pk.type="peaking";pk.frequency.value=1500;pk.gain.value=5;pk.Q.value=.9;lp.type="lowpass";lp.frequency.value=4600;
G.gain.setValueAtTime(1e-4,t);G.gain.exponentialRampToValueAtTime(g,t+.008);G.gain.setValueAtTime(g,Math.max(t+.01,end-.06));G.gain.exponentialRampToValueAtTime(1e-4,end+.18);pre.connect(hp).connect(sh).connect(pk).connect(lp).connect(G);G.connect(xe.bus);G.connect(xe.dl);G.connect(xe.rv);
const os=[[1,"sawtooth"],[1.004,"sawtooth"],[.5,"square"]].map(([mu,ty])=>{const x=c.createOscillator();x.type=ty;const ff=f*mu;x.frequency.setValueAtTime(ff*.94,t);x.frequency.exponentialRampToValueAtTime(ff,t+.045);x.connect(pre);x.start(t);x.stop(end+.25);return x});
if(dur>.35){const L=c.createOscillator(),LG=c.createGain();L.frequency.value=5.6;LG.gain.setValueAtTime(0,t);LG.gain.setValueAtTime(0,t+.22);LG.gain.linearRampToValueAtTime(f*.012,t+.45);L.connect(LG);os.forEach(x=>LG.connect(x.frequency));L.start(t);L.stop(end+.25)}}
function nmStep(S,s,t){const n=S.bars&&S.bars.length;if(!n)return;const B=S.bars[(s>>4)%n],b=s%16,e=60/(S.bpm||100)/4,V=S.vol||{},M=S.mute||{},on=k=>!M[k]&&(V[k]==null?1:V[k])>0,v=k=>V[k]==null?1:+V[k],D=nmDist(S.dist||26),at=k=>B[k]&&B[k][b];
let c=at("gtr");if(c&&on("gtr")){const[m,l,ac]=c,dur=Math.max(.09,l*e*.95),g=(ac?.3:.25)*v("gtr");const su=l>=4?1:0,dd=su?dur-.35:dur;nxTone("sawtooth",nxF(m),t,dd,g,{out:D,a:.003,sus:su});nxTone("sawtooth",nxF(m)*1.004,t,dd,g*.8,{out:D,a:.003,sus:su});nxTone("sawtooth",nxF(m+7),t,dd,g*.75,{out:D,a:.003,sus:su});nxTone("sawtooth",nxF(m+12),t,dd,g*.45,{out:D,a:.003,sus:su});S.bassFollow!==false&&nxTone("sawtooth",nxF(m-12),t,dd,.08*v("gtr"),{lp:280,a:.004,sus:su})}
c=at("lead");if(c&&on("lead")){const[m,l,h]=c,dur=Math.max(.14,l*e*.95),g=v("lead");nmLead(m,dur,t,.03*g,S.dist||26);h&&nmLead(m+3,dur,t,.018*g,S.dist||26)}
c=at("pad");if(c&&on("pad")){const[m,l,ch]=c,CH={menor:[0,3,7],sombrio:[0,7,13],power:[0,7,12],maior:[0,4,7],sus2:[0,2,7]},I=CH[NMCH[ch|0]]||CH[S.padChord]||CH.sombrio,dur=Math.max(.3,l*e);nxChord(I.map(x=>m+x),t,dur,.007*v("pad")*1.4,"sawtooth",{a:Math.max(.005,Math.min(S.padAtk==null?.25:+S.padAtk,dur*.5)),sus:1,lp:1300,rv:1})}
c=at("uom");c&&on("uom")&&nmUom(S,c[0],Math.max(.2,c[1]*e),t,v("uom"));
const d=k=>{const x=at(k);return x&&on(k)?(x===2?1.3:1)*v(k):0};let q;
(q=d("kick"))&&NXD.kick(t,.26*q);(q=d("snare"))&&NXD.snare(t,.15*q);(q=d("hat"))&&NXD.hat(t,.016*q);(q=d("ride"))&&nxNoise(t,.3,.026*q,"highpass",6200,.6,{rv:1});(q=d("crash"))&&nxNoise(t,1.4,.045*q,"highpass",4500,.4,{rv:1});(q=d("scratch"))&&(nxNoise(t,.12,.06*q,"bandpass",900,4),nxNoise(t+.1,.1,.05*q,"bandpass",1700,4))}'''


def _empty_bar():
    return {k: [None if k in ('gtr', 'lead', 'pad', 'uom') else 0 for _ in range(16)] for k in TRACKS}


def preset_default():
    """A NU METAL do site (16 compassos) no formato editável."""
    RA = [38, 38, 0, 38, 38, 0, 41, 0, 38, 38, 0, 39, 0, 38, 44, 43]
    RB = [38, 0, 38, 38, 0, 38, 46, 0, 38, 0, 38, 38, 45, 0, 44, 0]
    M = [74, 0, 75, 74, 0, 72, 0, 74, 77, 0, 75, 0, 74, 0, 72, 70, 74, 0, 75, 77, 0, 79, 0, 80, 79, 0, 77, 75, 0, 74, 0, 0]
    bars = []
    for ph in range(16):
        B = _empty_bar()
        if ph == 15:
            for b, m in ((0, 38), (6, 39), (12, 44)):
                B['gtr'][b] = [m, 5, 1]
                B['kick'][b] = 1
                B['crash'][b] = 1
            B['snare'][9] = 1
            B['scratch'][15] = 1
            bars.append(B)
            continue
        R = RA if ph % 8 < 4 else RB
        for b in range(16):
            if R[b]:
                ac = R[b] != 38
                B['gtr'][b] = [R[b], 2 if ac else 1, 1 if ac else 0]
                if b % 2 == 0:
                    B['kick'][b] = 1
            if b % 2 == 1:
                B['hat'][b] = 1
            if b % 4 == 0:
                B['ride'][b] = 1
        B['kick'][0] = 1
        B['snare'][4] = B['snare'][12] = 1
        if ph % 4 == 0:
            B['crash'][0] = 1
        if ph < 8 and ph % 2 == 0:
            B['pad'][0] = [62, 16]
        if ph >= 8:
            for b in range(16):
                m = M[(ph % 2) * 16 + b]
                if m:
                    B['lead'][b] = [m, 2, 1 if ph >= 12 else 0]
        if ph % 2 == 1:
            B['scratch'][15] = 1
        bars.append(B)
    return {'v': 1, 'name': 'NU METAL (original)', 'bpm': 100, 'sw': 1, 'dist': 26, 'padChord': 'sombrio', 'padAtk': 1.0, 'bassFollow': True, 'uom': {'mode': 'rise', 'wob': 0, 'vowel': 1}, 'vol': {}, 'mute': {}, 'bars': bars}


def preset_uom():
    """Demonstração do UOOOM: o riff original com um UOOOM longo a cada 2 compassos."""
    s = preset_default()
    s['name'] = 'UOOOM demo'
    s['bars'] = s['bars'][:4]
    for i, B in enumerate(s['bars']):
        B['lead'] = [None] * 16
        B['pad'] = [None] * 16
        if i % 2 == 0:
            B['uom'][0] = [38, 16]
        B['gtr'] = [None] * 8 + B['gtr'][8:]
    return s


# Harmonia nova (pedido do dono: "ataque menor e mais variações"): progressão em Ré frígio com ritmos diferentes por compasso.
# (passo, nota, duração, acorde)  acorde: 1 menor, 2 sombrio, 3 power, 4 maior, 5 sus2
PAD_NEW = [
    [(0, 62, 16, 2)],
    [(0, 58, 8, 4), (8, 60, 8, 4)],
    [(0, 63, 12, 4), (12, 62, 4, 1)],
    [(0, 62, 4, 5), (4, 62, 4, 5), (8, 65, 8, 4)],
    [(0, 62, 8, 1), (8, 63, 8, 4)],
    [(0, 67, 16, 1)],
    [(0, 58, 6, 4), (6, 60, 6, 4), (12, 63, 4, 4)],
    [(0, 57, 16, 3)],
    [(0, 62, 2, 1), (3, 62, 2, 1), (6, 62, 2, 1), (8, 63, 8, 4)],
    [(0, 65, 8, 4), (8, 63, 8, 4)],
    [(0, 62, 16, 2)],
    [(0, 56, 8, 4), (8, 58, 8, 4)],
    [(0, 62, 4, 1), (4, 63, 4, 4), (8, 65, 4, 4), (12, 67, 4, 1)],
    [(0, 58, 16, 4)],
    [(0, 60, 8, 4), (8, 63, 8, 4)],
    [(0, 62, 16, 2)],
]

# 4 variações da guitarra (pedido do dono: "durações maiores e cadenciada, às vezes sem guitarra e às vezes com 1, 2, 3 ou
# 4 compassos com notas diferentes, para ficar pesado"). Cada uma = 16 compassos; [] = compasso sem guitarra.
# (passo, nota, duração em passos (32 = 2 compassos), acento)  notas em drop D: 38 Ré, 39 Mib, 41 Fá, 43 Sol, 44 Láb, 46 Sib
_A = [[(0, 38, 16, 1)], [(0, 39, 8, 1), (8, 41, 8, 0)], [(0, 38, 32, 1)], []]
_B = [[(0, 38, 16, 1)], [], [(0, 43, 16, 1)], [], [(0, 38, 8, 1), (8, 39, 8, 0)], [(0, 38, 16, 1)], [], [(0, 44, 16, 1)]]
_C = [[(0, 38, 32, 1)], [], [(0, 41, 16, 1)], [(0, 39, 8, 1), (8, 38, 8, 0)], [(0, 46, 32, 1)], [], [(0, 44, 16, 1)], [(0, 38, 16, 1)]]
_D3 = [[(0, 38, 4, 1), (4, 38, 4, 0), (8, 41, 8, 1)], [(0, 44, 16, 1)], [(0, 43, 8, 1), (8, 39, 8, 0)], []]
GTR_VARS = {
    'A': ('MURALHA', '1 compasso inteiro, 2 meias, 1 nota de 2 compassos', _A * 4),
    'B': ('PANCADA', 'notas de 1 compasso inteiro com compassos vazios no meio', _B * 2),
    'C': ('ARRASTO', 'notas de 2 compassos (estilo doom), arrastadas e pesadas', _C * 2),
    'D': ('GALOPE', 'o mais movimentado: começa com 1/4 e termina em notas longas + 1 vazio', (_D3 * 4)[:15] + [[(0, 38, 16, 1)]]),
}


def _cells(spec):
    out = []
    for bar in spec:
        row = [None] * 16
        for st, m, ln, ex in bar:
            row[st] = [m, ln, ex]
        out.append(row)
    return out


def presets_json():
    return json.dumps({'default': preset_default(), 'uom': preset_uom(), 'pad': _cells(PAD_NEW), 'gv': {k: {'n': n, 'd': d, 'bars': _cells(b)} for k, (n, d, b) in GTR_VARS.items()}}, separators=(',', ':'))
