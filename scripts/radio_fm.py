"""NEXORA FM no site (Fase D9 do CLAUDE.md): o estúdio da rádio com a Mandy de locutora. Sem dados, só diversão.

Pedido do dono (12/12/2026): dentro do menu de estações (o que abre ao tocar no nome da estação, no topo) um botão leva para
o terminal da rádio, com o mesmo visual do vídeo da NEXORA RADIO FM. A pessoa troca de estação e a Mandy conversa, narra as
músicas como uma locutora (anuncia, explica o gênero, diz se gosta e dança).

- Entrada: botão "▶ NEXORA FM · AO VIVO COM A MANDY" no menu de estações, ou o link #fm.
  Sai com "‹ NEXORA" ou Esc; ← → trocam de estação.
- Tela: barra (NO AR, relógio, voz liga/desliga), Mandy grande dançando (loops em alfa empilhado, WebGL), terço inferior com a
  fala, botões O QUE É? / VOCÊ GOSTA? / DANÇA! / ALEATÓRIO, TOCANDO AGORA (estação, set, BPM, compasso de verdade), visualizador
  da música real (AnalyserNode na saída da música), A SEGUIR (a ordem das setinhas), SESSÃO (tempo ouvindo e estações tocadas,
  Mandy falante/quieta) e o dial com as 19 estações. Cada estação tem paleta e fundo próprios.
- Falas: scripts/radio_fm_lines.py (gravadas pelo scripts/mandy_tts.py; chave 'fm' do data/voice_lines.json).
- Loops da Mandy e pontes entre eles: scripts/fm_dances.py → assets/fm/ + data/fm_loops.json. Animações de cada estação em POOLS
  (grupo e energia); o sequenciador do radio_fm.js emenda uma na outra.
- Pacote assets/fm.<hash>.json (falas com as vozes, temas, loops): só baixado ao abrir.
Código legível em scripts/radio_fm.js. Aplicado pelo scripts/build_site.py depois do fomo (antes do i18n_site).
"""
import hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import paths  # noqa: E402
import radio_fm_lines as LN  # noqa: E402
from mandy_tts import vk  # noqa: E402

MARK = '/*nx-radio-fm*/'

# tema de cada estação: a = cor principal, b = segunda cor, g = brilho, bg = fundo, m = fundo animado, set = nome do "programa",
# te/tp = etiquetas (inglês/português). LO-FI e NEXORA FM usam as cores do site.
TH = {
    'fm': dict(a='#4f6dff', b='#ffd8ac', g='#2445ff', bg='#030409', m='site', set='The Original', te=['HOME', 'AMBIENT', 'NEXORA'], tp=['CASA', 'AMBIENTE', 'NEXORA']),
    'lofi': dict(a='#7d8fff', b='#ffcf9e', g='#3a4fd0', bg='#04050c', m='rain', set='Slow Research', te=['FOCUS', 'CALM', 'RAINY DAY'], tp=['FOCO', 'CALMA', 'DIA DE CHUVA']),
    'synth': dict(a='#ff4fd8', b='#3de0ff', g='#a63cff', bg='#09030f', m='sun', set='Late Night Charts', te=['NIGHT DRIVE', 'NEON', 'RETRO'], tp=['ESTRADA À NOITE', 'NEON', 'RETRÔ']),
    'ambient': dict(a='#9fd8ff', b='#e6f3ff', g='#3b7fb8', bg='#02060a', m='fog', set='Low Tide', te=['NO DRUMS', 'SPACE', 'BREATHE'], tp=['SEM BATERIA', 'ESPAÇO', 'RESPIRA']),
    'boombap': dict(a='#ffb347', b='#f4e3c3', g='#b8661a', bg='#0a0603', m='vinyl', set='Golden Era', te=['90s', 'DRUMS', 'SAMPLES'], tp=['ANOS 90', 'BATERIA', 'SAMPLES']),
    'chillhop': dict(a='#ffd166', b='#9be3c5', g='#c98b16', bg='#070604', m='sun2', set='Sunny Side', te=['SUNNY', 'JAZZY', 'EASY'], tp=['SOL', 'JAZZ', 'LEVE']),
    'jazz': dict(a='#e0b25c', b='#f2e6cf', g='#8a5a1e', bg='#080503', m='smoke', set='Midnight Bar', te=['SWING', 'BRUSHES', 'WALKING BASS'], tp=['SWING', 'VASSOURINHA', 'BAIXO CAMINHANDO']),
    'house': dict(a='#2fd3ff', b='#7cf5d4', g='#0a9fd8', bg='#020b10', m='beams', set='Wallets in Motion', te=['GROOVE', 'WARM', '4 ON THE FLOOR'], tp=['GROOVE', 'QUENTE', 'BUMBO RETO']),
    'techno': dict(a='#e9eeff', b='#7f9cff', g='#8d9bd6', bg='#040508', m='strobe', set='Night Shift', te=['WAREHOUSE', 'ACID', '4 / 4'], tp=['GALPÃO', 'ÁCIDO', '4 / 4']),
    'dnb': dict(a='#b4ff3b', b='#3bffd8', g='#5fa80f', bg='#040801', m='speed', set='Rolling Out', te=['FAST', 'BREAKS', 'SUB BASS'], tp=['RÁPIDO', 'BREAKS', 'SUBGRAVE']),
    'trap': dict(a='#b86bff', b='#ff5d8f', g='#6a1fb8', bg='#07030c', m='smoke', set='Heavy Bags', te=['808', 'HI-HAT ROLLS', 'HALF-TIME'], tp=['808', 'CHIMBAL ROLANDO', 'MEIO TEMPO']),
    'citypop': dict(a='#ff8fb1', b='#7fd6ff', g='#d6487a', bg='#0a0410', m='city', set='Tokyo 1985', te=['80s', 'FUNK', 'CITY LIGHTS'], tp=['ANOS 80', 'FUNK', 'LUZES DA CIDADE']),
    'downtempo': dict(a='#7fb7a4', b='#f0d9b5', g='#3b6f60', bg='#030706', m='fog', set='Slow Motion', te=['CHILL-OUT', 'BROKEN BEAT', 'DEEP'], tp=['CHILL-OUT', 'BATIDA QUEBRADA', 'GRAVE']),
    'chip': dict(a='#5cff7a', b='#ffe14d', g='#1fae3a', bg='#020602', m='pixel', set='Insert Coin', te=['8-BIT', 'SQUARE WAVE', 'ARCADE'], tp=['8 BITS', 'ONDA QUADRADA', 'FLIPERAMA']),
    'space': dict(a='#a99bff', b='#7fe9ff', g='#5a46c8', bg='#020210', m='stars', set='Orbit', te=['NO GRAVITY', 'STARS', 'DRIFT'], tp=['SEM GRAVIDADE', 'ESTRELAS', 'À DERIVA']),
    'metal': dict(a='#ff3b3b', b='#d4dae4', g='#c40f0f', bg='#0c0202', m='hazard', set='Vertical Candle', te=['HEAVY', '16-BIT', 'E MINOR'], tp=['PESADO', '16 BITS', 'MI MENOR']),
    'aku': dict(a='#3ddc97', b='#ffd166', g='#14a866', bg='#020d08', m='ripples', set='Island Break', te=['TROPICAL', 'MARIMBA', 'BONGOS'], tp=['TROPICAL', 'MARIMBA', 'BONGÔS']),
    'orch': dict(a='#ffd27a', b='#f5efe0', g='#b8862a', bg='#070502', m='rays', set='Final Act', te=['STRINGS', 'CHOIR', 'TAIKO'], tp=['CORDAS', 'CORO', 'TAIKÔ']),
    'ny': dict(a='#c9ced9', b='#ffcc33', g='#6b7385', bg='#050506', m='vinyl', set='Rooftop Session', te=['BOOM BAP', 'PIANO', 'SCRATCH'], tp=['BOOM BAP', 'PIANO', 'SCRATCH']),
}

# animações de cada estação (pedido do dono, 13/12/2026: "várias animações fluidas, nada de uma só por rádio; nunca uma suave
# numa rádio de metal"; 26/12/2026: "mais variações encaixadas nas músicas, as danças têm que ser condizentes com a música").
# Cada loop de data/fm_loops.json tem grupo (g: base = de fones, oculos = de óculos escuros, mascara = com a máscara do AKU,
# metal = chifres) e, quando tem ritmo, as batidas (bt) e o quadro da 1ª (ph). Loops de grupos diferentes não se misturam
# (óculos e máscara não podem aparecer ou sumir no meio de uma troca), então cada estação usa um grupo só.
# Por estação, listas em ordem de preferência: b = as de sempre, d = botão DANÇA!, r = música parada (ela descansa) e, nas
# estações com forma (FORMS), uma lista por parte da música. De cada lista entram as que tocam perto da velocidade natural
# (RATE; a dança trava na batida da música em tempo normal, dobrado ou meio tempo); sobrando poucas, voltam as mais próximas.
POOLS = {
    # de fones, estações calmas
    'fm': dict(b=['chill', 'sway', 'groove'], d=['groove', 'wave', 'fists', 'fists2', 'claps'], r=['chill']),
    'lofi': dict(b=['chill', 'sway', 'groove'], d=['groove', 'fists2', 'fists', 'claps'], r=['chill']),
    'ambient': dict(b=['chill', 'sway'], d=['groove', 'wave', 'claps'], r=['chill']),
    'space': dict(b=['chill', 'sway'], d=['groove', 'wave', 'claps'], r=['chill']),
    'downtempo': dict(b=['chill', 'sway', 'groove', 'wave'], d=['groove', 'fists', 'fists2', 'wave', 'claps'], r=['chill']),
    # de fones, tempo médio
    'chillhop': dict(b=['chill', 'groove', 'fists', 'fists2', 'wave'], d=['fists2', 'hip', 'house', 'claps', 'pump'], r=['chill']),
    'jazz': dict(b=['chill', 'groove', 'wave', 'fists', 'claps'], d=['fists', 'fists2', 'hip', 'claps', 'house'], r=['chill']),
    'orch': dict(b=['chill', 'groove', 'fists2'], d=['pump', 'hip', 'house', 'party'], r=['chill'],
                 c=['chill', 'sway'], o=['groove', 'chill'], m=['fists2', 'fists', 'wave', 'claps'], x=['pump', 'hip', 'house', 'party']),
    # de fones, agitadas
    'house': dict(b=['house', 'hip', 'fists', 'fists2', 'wave', 'claps'], d=['pump', 'pump2', 'party', 'house'], r=['chill']),
    'dnb': dict(b=['hip', 'house', 'pump', 'fists2', 'wave'], d=['pump', 'pump2', 'party', 'house'], r=['chill']),
    'chip': dict(b=['house', 'hip', 'fists', 'fists2', 'wave', 'claps'], d=['pump', 'pump2', 'party', 'house'], r=['chill']),
    # de óculos escuros
    'synth': dict(b=['shades', 'sing', 'robot3', 'robot2'], d=['robot', 'robot2', 'robot3', 'sing2', 'dj'], r=['shades']),
    'citypop': dict(b=['sing', 'shades', 'dj', 'robot3', 'sing2'], d=['dj', 'sing2', 'robot', 'robot2'], r=['shades']),
    'trap': dict(b=['robot', 'robot2', 'robot3', 'shades'], d=['dj', 'sing2', 'sing', 'robot3'], r=['shades']),
    'boombap': dict(b=['shades', 'sing', 'robot3', 'dj'], d=['dj', 'robot3', 'robot2', 'sing2'], r=['shades']),
    'ny': dict(b=['shades', 'sing', 'robot3'], d=['dj', 'robot3', 'sing2'], r=['shades'],
               a=['shades', 'sing', 'robot3'], x=['dj', 'robot2', 'robot3', 'sing2', 'robot']),
    'techno': dict(b=['robot', 'robot2', 'robot3', 'sing2', 'dj'], d=['dj', 'sing2', 'robot', 'sing'], r=['shades']),
    # chifres e máscara: a dança segue as partes da música
    'metal': dict(b=['bang', 'horns'], d=['bang'], r=['mrest'], i=['horns', 'grin'], f=['bang']),
    'aku': dict(b=['aku'], d=['aku'], r=['mhold'], m=['aku'], p=['peek']),
}
# estações em que a música tem partes (scripts/radio.py: ph = compasso % volta): [compassos da volta, [[do compasso, lista de POOLS], …]]
# METAL: intro abafada (0–3: chifres para cima) → riff e refrão (4–19: bate cabeça) → arpejos (20–23) → solo (24–29) → quebra (30–31).
# AKU AKU: 6 compassos de máscara no rosto, 2 mostrando o rosto. ORQUESTRAL: sem baixo (0–5) → ostinato (6–7) → melodia
# (8–11) → tudo com a percussão (12–15). NY: 4 compassos mais vazios, 4 mais cheios.
FORMS = {
    'metal': [32, [[0, 'i'], [4, 'f'], [20, 'i'], [24, 'f'], [30, 'i']]],
    'aku': [8, [[0, 'm'], [6, 'p']]],
    'orch': [16, [[0, 'c'], [6, 'o'], [8, 'm'], [12, 'x']]],
    'ny': [8, [[0, 'a'], [4, 'x']]],
}
# BPM de cada estação (o mesmo do scripts/radio.py; JAZZ LOUNGE com a banda gravada toca a 76)
BPM = dict(fm=66, lofi=78, synth=100, ambient=56, boombap=90, chillhop=85, jazz=96, house=122, techno=128, dnb=172, trap=140,
           citypop=108, downtempo=92, chip=120, space=64, metal=150, aku=116, orch=84, ny=90)
RATE = (.74, 1.34)


def rate(lp, bpm):
    """velocidade em que o loop toca numa estação (igual ao nxfmRate do site)"""
    if lp.get('free'):
        return 1.0
    r = bpm / lp['bpm']
    while r > 1.42: r /= 2
    while r < .71: r *= 2
    return r


def pools(V, bpms):
    """listas de animações por estação: só os loops que existem, de preferência os que tocam perto da velocidade natural"""
    import math
    S, warn = {}, []
    for k, cfg in POOLS.items():
        out = {}
        for tag, ids in cfg.items():
            have = [i for i in ids if i in V]
            near = [i for i in have if RATE[0] <= rate(V[i], bpms[k]) <= RATE[1]]
            need = min(len(have), 3 if tag in 'bd' else 1 if tag == 'r' else 2)
            for i in sorted(have, key=lambda i: abs(math.log(rate(V[i], bpms[k])))):
                if len(near) >= need: break
                if i not in near: near.append(i)
            out[tag] = [i for i in have if i in near]
        if not out.get('b'):
            warn.append(k); out['b'] = [next(iter(V))]
        out.setdefault('d', out['b']); out.setdefault('r', out['b'])
        gs = {V[i].get('g', 'base') for ids in out.values() for i in ids}
        if len(gs) > 1:
            raise SystemExit(f'radio_fm: a estação {k} mistura grupos de animação {sorted(gs)} (óculos, máscara e chifres não podem aparecer no meio de uma troca)')
        S[k] = out
    if warn:
        print('radio_fm: estações sem as animações pedidas em POOLS:', warn)
    return S


CSS = r'''
@property --a{syntax:'<color>';inherits:true;initial-value:#4f6dff}
@property --b{syntax:'<color>';inherits:true;initial-value:#ffd8ac}
@property --g{syntax:'<color>';inherits:true;initial-value:#2445ff}
@property --bg{syntax:'<color>';inherits:true;initial-value:#030409}
html.fm-on,.fm-on body{overflow:hidden}
.fm-on #app,.fm-on #crt,.fm-on #hud,.fm-on #plinth,.fm-on #mandy,.fm-on footer.ver,.fm-on #scene,.fm-on #dust,.fm-on #vig,.fm-on #grade,.fm-on #intro{visibility:hidden}
#nxrm .nxrm-fm{display:flex;align-items:center;gap:10px;width:100%;margin:0 0 10px;padding:10px 12px;border-radius:3px;cursor:pointer;text-align:left;color:#fff;
 font:inherit;background:linear-gradient(90deg,rgba(79,109,255,.28),rgba(255,216,172,.08));border:1px solid rgba(143,163,255,.45);box-shadow:0 0 18px rgba(79,109,255,.25),inset 0 1px 0 rgba(255,255,255,.08)}
#nxrm .nxrm-fm:hover,#nxrm .nxrm-fm:focus-visible{border-color:#cfd8ff;box-shadow:0 0 22px rgba(79,109,255,.55);outline:none}
#nxrm .nxrm-fm i{width:9px;height:9px;border-radius:50%;background:#ff3b4e;box-shadow:0 0 10px #ff3b4e;flex:none;animation:nxfmp 1.6s ease-in-out infinite}
#nxrm .nxrm-fm span{display:grid;gap:3px;flex:1}#nxrm .nxrm-fm b{letter-spacing:.2em;font-size:12px;font-weight:500}
#nxrm .nxrm-fm small{font-size:10px;letter-spacing:.18em;opacity:.65}#nxrm .nxrm-fm em{font-style:normal;font-size:18px;opacity:.7}
@keyframes nxfmp{50%{opacity:.35}}
#nxfmhud{position:fixed;inset:0;z-index:9998;display:grid;place-items:center;background:radial-gradient(ellipse at 50% 50%,rgba(24,36,110,.85),rgba(2,3,10,.95));backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);opacity:0;pointer-events:none;transition:opacity .2s}
#nxfmhud.on{opacity:1;pointer-events:auto}
#nxfmhud .b{display:grid;gap:14px;justify-items:center;font:500 13px/1 var(--f1);letter-spacing:.42em;color:#cdd6ff;text-transform:uppercase}
#nxfmhud .n{font-size:30px;letter-spacing:.32em;color:#fff;text-shadow:0 0 18px rgba(79,109,255,.8)}
#nxfmhud .n u{text-decoration:none;color:#030409;background:#4f6dff;padding:2px 8px 0 11px;border-radius:3px;letter-spacing:.18em;box-shadow:0 0 18px rgba(79,109,255,.8)}
#nxfmhud .s{font:400 10px/1 var(--f2);letter-spacing:.26em;color:rgba(205,214,255,.6)}
#nxfmhud .bar{width:min(340px,72vw);height:3px;background:rgba(79,109,255,.2);overflow:hidden}
#nxfmhud .bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#4f6dff,#ffd8ac);box-shadow:0 0 12px rgba(79,109,255,.9)}
#nxfmhud.on .bar i{animation:nxfmlb .8s cubic-bezier(.3,.7,.3,1) forwards}
@keyframes nxfmlb{to{width:100%}}
#nxfm{--a:#4f6dff;--b:#ffd8ac;--g:#2445ff;--bg:#030409;--kk:0;--dim:#8d97ad;--spb:.5s;position:fixed;inset:0;z-index:9000;display:none;grid-template-rows:auto 1fr auto;
 background:var(--bg);color:#e6ebf7;font-family:var(--f1);overflow:hidden;opacity:0;transition:opacity .35s,--a .8s,--b .8s,--g .8s,--bg .8s}
.fm-on #nxfm{display:grid}#nxfm.in{opacity:1}
#nxfm button{font:inherit;color:inherit;cursor:pointer}
#nxfm .bgc,#nxfm .sc,#nxfm .st{position:absolute;inset:0;pointer-events:none}
#nxfm .bgc{background:radial-gradient(ellipse 48% 62% at 28% 58%,color-mix(in srgb,var(--g) calc(30% + var(--kk)*16%),transparent),transparent 72%),
 radial-gradient(ellipse 50% 40% at 78% 22%,color-mix(in srgb,var(--g) 13%,transparent),transparent 70%)}
#nxfm .bgc:before{content:'';position:absolute;inset:0;background-image:linear-gradient(rgba(143,163,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(143,163,255,.05) 1px,transparent 1px);
 background-size:60px 60px;-webkit-mask-image:radial-gradient(ellipse at 50% 45%,#000 20%,transparent 75%);mask-image:radial-gradient(ellipse at 50% 45%,#000 20%,transparent 75%)}
#nxfm .bgc i{position:absolute;inset:0;opacity:0;transition:opacity .8s}
#nxfm .sc{background:repeating-linear-gradient(0deg,rgba(255,255,255,.028) 0 1px,transparent 1px 3px),radial-gradient(ellipse at 42% 50%,transparent 50%,rgba(0,0,0,.7))}
#nxfm .st{opacity:0;mix-blend-mode:screen;background:repeating-linear-gradient(0deg,rgba(255,255,255,.4) 0 1px,transparent 1px 3px),repeating-linear-gradient(90deg,rgba(255,255,255,.16) 0 2px,transparent 2px 7px);
 -webkit-mask-image:linear-gradient(transparent 0,#000 10%,#000 22%,transparent 30%,transparent 55%,#000 62%,#000 70%,transparent 78%);mask-image:linear-gradient(transparent 0,#000 10%,#000 22%,transparent 30%,transparent 55%,#000 62%,#000 70%,transparent 78%)}
#nxfm.tune .st{animation:nxfmst .6s steps(6) forwards}
@keyframes nxfmst{0%{opacity:.9;-webkit-mask-position:0 0;mask-position:0 0}50%{opacity:.6;-webkit-mask-position:0 -300px;mask-position:0 -300px}100%{opacity:0;-webkit-mask-position:0 -600px;mask-position:0 -600px}}
/* fundos animados por estação (só transform/opacity) */
#nxfm.m-rain .l1{opacity:.5;inset:-20% 0 0;background:repeating-linear-gradient(100deg,transparent 0 22px,color-mix(in srgb,var(--a) 22%,transparent) 22px 23px,transparent 23px 61px);animation:nxfmrain 1.1s linear infinite}
@keyframes nxfmrain{to{transform:translate(-14px,20%)}}
#nxfm.m-sun .l1,#nxfm.m-city .l1{opacity:1;top:auto;height:44%;background:linear-gradient(transparent,color-mix(in srgb,var(--a) 10%,transparent)),repeating-linear-gradient(0deg,color-mix(in srgb,var(--a) 30%,transparent) 0 2px,transparent 2px 46px);
 -webkit-mask-image:linear-gradient(transparent,#000 60%);mask-image:linear-gradient(transparent,#000 60%);transform:perspective(500px) rotateX(58deg);transform-origin:50% 100%;animation:nxfmgrid calc(var(--spb)*2) linear infinite}
@keyframes nxfmgrid{to{background-position:0 0,0 46px}}
#nxfm.m-sun .l2,#nxfm.m-city .l2{opacity:.8;left:-40%;right:-40%;top:auto;height:44%;background:repeating-linear-gradient(90deg,color-mix(in srgb,var(--b) 30%,transparent) 0 2px,transparent 2px 120px);
 -webkit-mask-image:linear-gradient(transparent,#000 70%);mask-image:linear-gradient(transparent,#000 70%);transform:perspective(500px) rotateX(62deg);transform-origin:50% 100%}
#nxfm.m-sun .l3{opacity:.7;left:calc(27% - 17vmin);right:auto;top:13%;width:34vmin;height:34vmin;border-radius:50%;background:repeating-linear-gradient(0deg,transparent 0 6%,var(--bg) 6% 8%),linear-gradient(var(--b),var(--a));
 -webkit-mask-image:linear-gradient(#000 40%,transparent);mask-image:linear-gradient(#000 40%,transparent);filter:blur(.3px)}
#nxfm.m-city .l3{opacity:.55;top:auto;height:30%;background:linear-gradient(90deg,transparent 0 3%,color-mix(in srgb,var(--a) 22%,#000) 3% 7%,transparent 7% 9%,color-mix(in srgb,var(--b) 18%,#000) 9% 12%,transparent 12% 15%,color-mix(in srgb,var(--a) 16%,#000) 15% 21%,transparent 21% 70%,color-mix(in srgb,var(--b) 16%,#000) 70% 74%,transparent 74% 77%,color-mix(in srgb,var(--a) 22%,#000) 77% 83%,transparent 83%);
 -webkit-mask-image:linear-gradient(0deg,#000,transparent);mask-image:linear-gradient(0deg,#000,transparent)}
#nxfm.m-fog .l1,#nxfm.m-smoke .l1{opacity:.6;inset:-20%;background:radial-gradient(ellipse 30% 22% at 30% 70%,color-mix(in srgb,var(--a) 22%,transparent),transparent 70%),radial-gradient(ellipse 34% 26% at 72% 40%,color-mix(in srgb,var(--b) 14%,transparent),transparent 70%);animation:nxfmfog 22s ease-in-out infinite alternate}
#nxfm.m-smoke .l1{animation-duration:14s}
@keyframes nxfmfog{to{transform:translate(6%,-4%) scale(1.12)}}
#nxfm.m-vinyl .l1{opacity:.7;background:repeating-linear-gradient(90deg,color-mix(in srgb,var(--a) 4%,transparent) 0 1px,transparent 1px 4px)}
#nxfm.m-vinyl .l2,#nxfm.m-sun2 .l2{opacity:.35;left:-25vmin;top:auto;bottom:-25vmin;width:70vmin;height:70vmin;border-radius:50%;background:repeating-radial-gradient(circle,color-mix(in srgb,var(--a) 18%,transparent) 0 1px,transparent 1px 7px),radial-gradient(circle,transparent 16%,#000 17% 70%,transparent 71%);animation:nxfmspin 3s linear infinite}
#nxfm.m-sun2 .l1{opacity:.6;inset:-30%;background:conic-gradient(from 0deg at 75% 20%,transparent 0 10deg,color-mix(in srgb,var(--a) 12%,transparent) 10deg 20deg,transparent 20deg 40deg,color-mix(in srgb,var(--b) 8%,transparent) 40deg 50deg,transparent 50deg 360deg);animation:nxfmspin 60s linear infinite}
#nxfm.m-sun2 .l2{opacity:0}
@keyframes nxfmspin{to{transform:rotate(1turn)}}
#nxfm.m-beams .l1{opacity:1;inset:-30%;background:linear-gradient(115deg,transparent 30%,color-mix(in srgb,var(--a) 10%,transparent) 38%,transparent 46%),linear-gradient(115deg,transparent 52%,color-mix(in srgb,var(--b) 8%,transparent) 58%,transparent 64%),linear-gradient(65deg,transparent 60%,color-mix(in srgb,var(--a) 8%,transparent) 68%,transparent 75%);animation:nxfmsway calc(var(--spb)*8) ease-in-out infinite alternate}
@keyframes nxfmsway{to{transform:rotate(6deg) translateX(3%)}}
#nxfm.m-strobe .l1{opacity:calc(.25 + var(--kk)*.75);background:linear-gradient(90deg,rgba(235,240,255,.22),transparent 9%,transparent 91%,rgba(235,240,255,.22)),repeating-linear-gradient(90deg,transparent 0 180px,rgba(200,210,255,.035) 180px 186px)}
#nxfm.m-speed .l1{opacity:.6;inset:0 -50%;background:repeating-linear-gradient(0deg,transparent 0 30px,color-mix(in srgb,var(--a) 14%,transparent) 30px 31px,transparent 31px 77px),repeating-linear-gradient(0deg,transparent 0 51px,color-mix(in srgb,var(--b) 10%,transparent) 51px 52px,transparent 52px 113px);
 -webkit-mask-image:linear-gradient(90deg,transparent,#000 30%,#000 70%,transparent);mask-image:linear-gradient(90deg,transparent,#000 30%,#000 70%,transparent);animation:nxfmspd .5s linear infinite}
@keyframes nxfmspd{to{transform:translateX(-12%)}}
#nxfm.m-pixel .l1{opacity:.55;background:linear-gradient(color-mix(in srgb,var(--a) 7%,transparent) 1px,transparent 1px) 0 0/16px 16px,linear-gradient(90deg,color-mix(in srgb,var(--a) 7%,transparent) 1px,transparent 1px) 0 0/16px 16px}
#nxfm.m-pixel .l2{opacity:.7;background:radial-gradient(8px 8px at 12% 30%,var(--a) 50%,transparent 51%),radial-gradient(8px 8px at 82% 18%,var(--b) 50%,transparent 51%),radial-gradient(8px 8px at 64% 74%,var(--a) 50%,transparent 51%),radial-gradient(8px 8px at 30% 86%,var(--b) 50%,transparent 51%);animation:nxfmblink calc(var(--spb)*2) steps(2) infinite}
@keyframes nxfmblink{50%{opacity:.15}}
#nxfm.m-stars .l1,#nxfm.m-stars .l2{opacity:.8;inset:-10%;background:radial-gradient(1.5px 1.5px at 10% 20%,#fff 50%,transparent 51%),radial-gradient(1px 1px at 30% 70%,#fff 50%,transparent 51%),radial-gradient(1.5px 1.5px at 55% 35%,var(--b) 50%,transparent 51%),radial-gradient(1px 1px at 70% 80%,#fff 50%,transparent 51%),radial-gradient(1.5px 1.5px at 88% 15%,var(--a) 50%,transparent 51%),radial-gradient(1px 1px at 45% 90%,#fff 50%,transparent 51%);background-size:340px 340px;animation:nxfmdrift 90s linear infinite}
#nxfm.m-stars .l2{opacity:.5;background-size:520px 520px;animation-duration:150s}
@keyframes nxfmdrift{to{transform:translate(-340px,-120px)}}
#nxfm.m-hazard .l1{opacity:1;top:0;bottom:auto;height:10px;background:repeating-linear-gradient(-45deg,#ff3b3b 0 14px,#111 14px 28px)}
#nxfm.m-hazard .l2{opacity:1;top:auto;bottom:0;height:10px;background:repeating-linear-gradient(-45deg,#ff3b3b 0 14px,#111 14px 28px)}
#nxfm.m-hazard .l3{opacity:1;background:repeating-linear-gradient(90deg,rgba(255,40,40,.035) 0 1px,transparent 1px 4px)}
#nxfm.m-hazard .bd{transform:translate(calc(var(--kk)*2px),calc(var(--kk)*-1px))}
#nxfm.m-ripples .l1,#nxfm.m-ripples .l2{opacity:.6;left:28%;top:58%;right:auto;bottom:auto;width:0;height:0}
#nxfm.m-ripples .l1:before,#nxfm.m-ripples .l2:before{content:'';position:absolute;left:-40vmin;top:-40vmin;width:80vmin;height:80vmin;border-radius:50%;border:2px solid color-mix(in srgb,var(--a) 45%,transparent);animation:nxfmrip calc(var(--spb)*4) ease-out infinite}
#nxfm.m-ripples .l2:before{border-color:color-mix(in srgb,var(--b) 40%,transparent);animation-delay:calc(var(--spb)*2)}
@keyframes nxfmrip{from{transform:scale(.15);opacity:1}to{transform:scale(1.3);opacity:0}}
#nxfm.m-rays .l1{opacity:.7;inset:-40%;background:repeating-conic-gradient(from 0deg at 50% 60%,color-mix(in srgb,var(--a) 9%,transparent) 0 6deg,transparent 6deg 18deg);animation:nxfmspin 80s linear infinite}
/* barra de cima */
#nxfm .tb{position:relative;display:flex;align-items:center;gap:22px;padding:22px 40px 18px;border-bottom:1px solid transparent;
 border-image:linear-gradient(90deg,color-mix(in srgb,var(--a) 60%,transparent),rgba(143,163,255,.08) 60%,color-mix(in srgb,var(--a) 40%,transparent)) 1}
#nxfm .bk{background:rgba(6,9,20,.6);border:1px solid rgba(143,163,255,.3);border-radius:3px;padding:8px 14px;font:400 12px/1 var(--f2);letter-spacing:.2em}
#nxfm .bk:hover,#nxfm .bk:focus-visible{border-color:var(--a);box-shadow:0 0 14px color-mix(in srgb,var(--a) 50%,transparent);outline:none}
#nxfm .lg{display:flex;align-items:center;gap:12px}
#nxfm .lg .w{font-weight:300;font-size:38px;letter-spacing:.32em;color:#fff;text-shadow:0 0 26px color-mix(in srgb,var(--a) 70%,transparent)}
#nxfm .lg .fm{font-weight:500;font-size:20px;letter-spacing:.18em;color:var(--bg);background:var(--a);padding:4px 10px 2px 13px;border-radius:4px;box-shadow:0 0 22px color-mix(in srgb,var(--a) 70%,transparent)}
#nxfm .tg{font:400 11px/1.6 var(--f2);letter-spacing:.26em;color:var(--dim);max-width:260px}
#nxfm .sp{flex:1}
#nxfm .vo{display:flex;align-items:center;gap:8px;background:none;border:1px solid rgba(143,163,255,.25);border-radius:20px;padding:7px 14px 6px;font:400 11px/1 var(--f2);letter-spacing:.18em;color:#dfe5ff}
#nxfm .vo i{width:8px;height:8px;border-radius:50%;background:var(--b);box-shadow:0 0 8px var(--b)}#nxfm .vo.off{color:var(--dim)}#nxfm .vo.off i{background:#555;box-shadow:none}
#nxfm .air{display:flex;align-items:center;gap:10px;font-weight:500;font-size:20px;letter-spacing:.22em;padding:7px 16px 5px;border-radius:6px;border:1px solid rgba(255,70,80,.35);color:rgba(255,120,128,.5);min-width:120px;justify-content:center;transition:background .2s,box-shadow .2s,color .2s}
#nxfm .air i{width:12px;height:12px;border-radius:50%;background:rgba(255,70,80,.35)}
#nxfm .air.on{color:#fff;background:linear-gradient(180deg,#ff3b4e,#c8162b);border-color:#ff7a86;box-shadow:0 0 30px rgba(255,59,78,.7),inset 0 1px 0 rgba(255,255,255,.4)}
#nxfm .air.on i{background:#fff;box-shadow:0 0 12px #fff}
#nxfm .ck{text-align:right;display:grid}#nxfm .ck b{font-weight:300;font-size:38px;letter-spacing:.06em;color:#fff;line-height:1}
#nxfm .ck small{font:400 11px/1 var(--f2);letter-spacing:.24em;color:var(--dim);margin-top:4px}
/* corpo */
#nxfm .bd{position:relative;display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,1fr);gap:22px;padding:18px 40px 8px;min-height:0}
#nxfm .mz{position:relative;min-height:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end}
#nxfm .halo{position:absolute;left:50%;top:42%;width:70%;aspect-ratio:1;transform:translate(-50%,-50%) scale(calc(1 + var(--kk)*.04));border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--g) 40%,transparent),transparent 65%);filter:blur(10px)}
#nxfm.talk .halo{animation:nxfmh 1.2s ease-in-out infinite}@keyframes nxfmh{50%{opacity:.7}}
#nxfm .mz{container-type:size}
#nxfm .mc,#nxfm .mp,#nxfm .halo{pointer-events:none}
#nxfm .mc,#nxfm .mp{position:absolute;left:50%;bottom:0;height:100%;height:min(100cqh,125cqw);width:auto;aspect-ratio:4/5;transform:translateX(-50%);object-fit:contain}
#nxfm .mp{transform-origin:50% 100%;animation:nxfmbob .9s ease-in-out infinite}
@keyframes nxfmbob{0%,100%{transform:translateX(-50%)}50%{transform:translateX(-50%) translateY(1.2%) rotate(.6deg)}}
#nxfm .lt{position:relative;width:min(100%,860px);box-sizing:border-box;padding:14px 22px 16px 26px;border-radius:10px;margin-bottom:12px;
 background:linear-gradient(90deg,rgba(6,9,20,.9),rgba(6,9,20,.7));border:1px solid rgba(143,163,255,.18);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
#nxfm .lt:before{content:'';position:absolute;left:0;top:12px;bottom:12px;width:4px;border-radius:2px;background:var(--a);box-shadow:0 0 14px var(--a)}
#nxfm .lt .hd{display:flex;align-items:center;gap:12px;font:400 11px/1 var(--f2);letter-spacing:.26em;color:var(--dim)}
#nxfm .lt .lv{color:#ff5a68}#nxfm .lt .hd b{color:#fff;font-weight:400}
#nxfm .lt .dm{display:none;color:var(--bg);background:var(--b);padding:3px 7px 2px;border-radius:3px;letter-spacing:.2em}#nxfm.dance .lt .dm{display:inline-block;animation:nxfmp calc(var(--spb)) steps(2) infinite}
#nxfm .lt .mt{display:flex;gap:3px;align-items:flex-end;height:16px;margin-left:auto}
#nxfm .lt .mt i{width:5px;height:16px;background:var(--a);border-radius:1px;transform-origin:50% 100%;transform:scaleY(.12)}
#nxfm .lt .tx{font-weight:300;font-size:clamp(20px,2.1vw,32px);line-height:1.2;color:#f2f5ff;margin-top:8px;min-height:1.2em}
#nxfm .lt .tx span{opacity:.18;transition:opacity .12s}#nxfm .lt .tx span.v{opacity:1}
#nxfm .ch{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-bottom:6px}
#nxfm .ch button{background:rgba(6,9,20,.7);border:1px solid color-mix(in srgb,var(--a) 50%,transparent);border-radius:20px;padding:9px 16px 8px;font:400 12px/1 var(--f2);letter-spacing:.18em;color:#e6ebff;transition:background .15s,box-shadow .15s}
#nxfm .ch button:hover,#nxfm .ch button:focus-visible{background:color-mix(in srgb,var(--a) 22%,rgba(6,9,20,.8));box-shadow:0 0 14px color-mix(in srgb,var(--a) 45%,transparent);outline:none}
#nxfm .ch button.d{border-color:var(--b);color:var(--b)}#nxfm.dance .ch button.d{background:var(--b);color:var(--bg)}
#nxfm .rt{display:grid;grid-template-rows:auto minmax(90px,1fr) auto;gap:14px;min-height:0}
#nxfm .pn{position:relative;background:linear-gradient(180deg,rgba(14,18,36,.62),rgba(6,8,18,.62));border:1px solid rgba(143,163,255,.16);border-radius:10px;box-shadow:0 1px 0 rgba(255,255,255,.06) inset,0 18px 50px rgba(0,0,0,.45);overflow:hidden}
#nxfm .pn:before{content:'';position:absolute;left:18px;right:18px;top:0;height:1px;background:linear-gradient(90deg,transparent,color-mix(in srgb,var(--a) 70%,#fff),transparent);opacity:.6}
#nxfm .ph{display:flex;gap:10px;padding:14px 20px 0;font:400 11px/1 var(--f2);letter-spacing:.28em;color:var(--dim)}#nxfm .ph b{color:#fff;font-weight:400}#nxfm .ph span{margin-left:auto}
#nxfm .np{padding-bottom:16px}
#nxfm .np .nm{padding:8px 20px 0;font-weight:300;font-size:clamp(40px,5.2vw,86px);letter-spacing:.05em;line-height:1.02;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:calc(100% - 150px)}
#nxfm.tune .np .nm{animation:nxfmg .5s steps(5)}
@keyframes nxfmg{0%{text-shadow:-6px 0 #ff2a6a,6px 0 #2af0ff;transform:translateX(4px)}40%{text-shadow:4px 0 #ff2a6a,-4px 0 #2af0ff;transform:translateX(-3px);clip-path:inset(10% 0 40% 0)}70%{clip-path:inset(50% 0 5% 0)}100%{text-shadow:none;transform:none;clip-path:none}}
#nxfm .np .set{padding:4px 22px 0;font-weight:400;font-size:clamp(18px,1.9vw,28px);color:var(--b)}#nxfm .np .set small{font:400 11px/1 var(--f2);letter-spacing:.28em;color:var(--dim);margin-right:12px;vertical-align:middle}
#nxfm .np .pl{display:flex;flex-wrap:wrap;gap:8px;padding:12px 20px 0}
#nxfm .pill{font:400 11px/1 var(--f2);letter-spacing:.18em;padding:6px 11px 5px;border-radius:20px;border:1px solid color-mix(in srgb,var(--a) 55%,transparent);color:#dfe5ff}#nxfm .pill.k{background:var(--a);color:var(--bg);border-color:var(--a)}
#nxfm .np .ctl{position:absolute;right:20px;bottom:56px;display:flex;gap:8px}
#nxfm .np .ctl button{width:40px;height:40px;border-radius:50%;background:rgba(6,9,20,.7);border:1px solid color-mix(in srgb,var(--a) 50%,transparent);font-size:20px;line-height:1}
#nxfm .np .ctl button:hover,#nxfm .np .ctl button:focus-visible{background:color-mix(in srgb,var(--a) 25%,rgba(6,9,20,.8));outline:none}#nxfm .np .ctl .fv.on{color:#ffd36a;border-color:#ffd36a}
#nxfm .disc{position:absolute;right:26px;top:40px;width:96px;height:96px;border-radius:50%;background:repeating-radial-gradient(circle,#0b0d14 0 2px,#141826 2px 3px);box-shadow:0 0 0 1px rgba(143,163,255,.2),0 0 calc(10px + var(--kk)*24px) color-mix(in srgb,var(--a) 60%,transparent);animation:nxfmspin calc(var(--spb)*4) linear infinite}
#nxfm .disc i{position:absolute;inset:34%;border-radius:50%;background:conic-gradient(var(--a),var(--b),var(--a))}
#nxfm .np .pg{display:flex;align-items:center;gap:12px;padding:14px 20px 0;font:400 11px/1 var(--f2);letter-spacing:.2em;color:var(--dim);max-width:calc(100% - 150px)}
#nxfm .np .pg .bar{flex:1;height:4px;border-radius:2px;background:rgba(143,163,255,.15);overflow:hidden}
#nxfm .np .pg .bar i{display:block;height:100%;background:linear-gradient(90deg,var(--a),var(--b));box-shadow:0 0 10px var(--a);transform-origin:0 50%;transform:scaleX(0)}
#nxfm .vz canvas{position:absolute;inset:0;width:100%;height:100%}
#nxfm .duo{display:grid;grid-template-columns:1fr 1fr;gap:14px}
#nxfm .nx .ls{display:grid;gap:4px;padding:10px 14px 14px}
#nxfm .nx .lb2{display:flex;align-items:center;gap:10px;background:none;border:0;border-radius:4px;padding:6px 8px;font-size:clamp(17px,1.5vw,22px);letter-spacing:.06em;text-align:left}
#nxfm .nx .lb2:hover,#nxfm .nx .lb2:focus-visible{background:rgba(143,163,255,.1);outline:none}
#nxfm .nx .lb2 i{width:9px;height:9px;border-radius:50%;flex:none}#nxfm .nx .lb2 span{margin-left:auto;font:400 10px/1 var(--f2);letter-spacing:.18em;color:var(--dim)}
#nxfm .wk{display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto 1fr;align-items:center}
#nxfm .wk .ph{grid-column:1/3}
#nxfm .wk .rg{width:84px;height:84px;margin:8px 4px 12px 18px;transform:rotate(-90deg)}
#nxfm .wk .rg circle{fill:none;stroke:rgba(143,163,255,.15);stroke-width:6}#nxfm .wk .rg .p{stroke:var(--a);stroke-dasharray:264;stroke-linecap:round;filter:drop-shadow(0 0 4px var(--a))}
#nxfm .wt{display:grid;gap:4px;padding:6px 14px 10px 8px;justify-items:start}
#nxfm .wt .t{font-weight:300;font-size:clamp(28px,2.6vw,42px);color:#fff;line-height:1}#nxfm .wt small{font:400 10px/1.5 var(--f2);letter-spacing:.2em;color:var(--dim)}
#nxfm .wt .q{margin-top:4px;background:none;border:1px solid rgba(143,163,255,.3);border-radius:14px;padding:5px 10px 4px;font:400 10px/1 var(--f2);letter-spacing:.16em}
#nxfm .wt .q.on{border-color:var(--b);color:var(--b)}
/* dial */
#nxfm .dl{position:relative;padding:4px 40px 16px}
#nxfm .dh{font:400 10px/1 var(--f2);letter-spacing:.3em;color:var(--dim);margin-bottom:2px}
#nxfm .dw{overflow-x:auto;scrollbar-width:none}#nxfm .dw::-webkit-scrollbar{display:none}
#nxfm .tr{position:relative;height:84px;min-width:1120px}
#nxfm .tk{position:absolute;left:0;right:0;bottom:0;height:28px;background:repeating-linear-gradient(90deg,rgba(143,163,255,.35) 0 1px,transparent 1px 12px),linear-gradient(0deg,rgba(143,163,255,.25),rgba(143,163,255,.25)) 0 100%/100% 1px no-repeat;
 -webkit-mask-image:linear-gradient(0deg,#000 40%,transparent);mask-image:linear-gradient(0deg,#000 40%,transparent)}
#nxfm .tr .lb{position:absolute;top:6px;transform:translateX(-50%);background:none;border:0;padding:2px 3px;font:400 10px/1.25 var(--f2);letter-spacing:.04em;color:rgba(141,151,173,.6);max-width:64px;text-align:center;display:grid;gap:1px;justify-items:center}
#nxfm .tr .lb em{font-style:normal;font-size:9.5px;opacity:.7}
#nxfm .tr .lb:hover,#nxfm .tr .lb:focus-visible{color:#fff;outline:none}
#nxfm .tr .lb.pl{color:color-mix(in srgb,var(--a) 60%,#fff)}#nxfm .tr .lb.fav em{color:#ffd36a;opacity:1}
#nxfm .tr .lb.on{color:#fff;font-size:11.5px;text-shadow:0 0 12px var(--a);top:2px;background:var(--bg);z-index:2;max-width:96px}
#nxfm .nd{position:absolute;top:30px;bottom:0;width:2px;margin-left:-1px;background:var(--b);box-shadow:0 0 16px var(--b);transition:left .6s cubic-bezier(.4,0,.2,1)}
#nxfm .nd:before{content:'';position:absolute;left:-7px;bottom:-2px;border:8px solid transparent;border-bottom-color:var(--b)}
@media (max-width:1180px){#nxfm .tg{display:none}#nxfm .bd{gap:16px;padding:14px 24px 6px}#nxfm .tb{padding:16px 24px 14px}#nxfm .dl{padding:4px 24px 12px}}
@media (max-height:760px) and (min-width:861px) and (orientation:landscape){#nxfm .duo{display:none}#nxfm .rt{grid-template-rows:auto minmax(80px,1fr)}#nxfm .lg .w{font-size:30px}#nxfm .ck b{font-size:30px}}
@media (max-width:860px),(orientation:portrait) and (max-width:1180px){
 #nxfm{display:none;grid-template-rows:auto auto auto;overflow-y:auto;-webkit-overflow-scrolling:touch}
 .fm-on #nxfm{display:block}
 #nxfm .bgc,#nxfm .sc,#nxfm .st{position:fixed}
 #nxfm .tb{gap:10px;padding:max(12px,env(safe-area-inset-top)) 14px 10px;flex-wrap:nowrap}
 #nxfm .lg{gap:7px}#nxfm .lg .w{font-size:19px;letter-spacing:.2em}#nxfm .lg .fm{font-size:12px;padding:3px 7px 1px 9px}#nxfm .ck{display:none}#nxfm .bk{padding:7px 9px;font-size:10px;letter-spacing:.12em;white-space:nowrap}
 #nxfm .air{font-size:12px;min-width:0;padding:6px 9px 4px;gap:6px;white-space:nowrap;letter-spacing:.14em}#nxfm .air i{width:8px;height:8px}
 #nxfm .vo{padding:6px 9px 5px;font-size:0;gap:0}#nxfm .vo i{width:10px;height:10px}
 #nxfm .bd{display:block;padding:8px 14px 0}
 #nxfm .mz{height:min(66vh,128vw);justify-content:flex-end}
 #nxfm .lt{padding:10px 14px 12px 18px;margin-bottom:8px}#nxfm .lt .tx{font-size:18px}#nxfm .lt .hd{font-size:10px;letter-spacing:.2em}
 #nxfm .ch{gap:8px}
 #nxfm .ch button{padding:9px 13px 8px;font-size:11px}
 #nxfm .rt{display:grid;grid-template-rows:none;gap:10px;margin-top:10px}
 #nxfm .np .nm{font-size:40px;max-width:calc(100% - 96px)}#nxfm .disc{width:62px;height:62px;right:16px;top:36px}
 #nxfm .np .ctl{position:static;padding:12px 20px 0}#nxfm .np .ctl button{width:38px;height:38px}
 #nxfm .np .pg{max-width:none}
 #nxfm .vz{height:96px}
 #nxfm .duo{grid-template-columns:1fr;gap:10px}#nxfm .wk .rg{width:64px;height:64px}#nxfm .wt{padding:8px 14px 12px}
 #nxfm .nx .lb2{font-size:16px;padding:5px 6px}
 #nxfm .dl{padding:10px 0 max(16px,env(safe-area-inset-bottom))}#nxfm .dh{padding:0 14px}#nxfm .tr{min-width:1180px;margin:0 20px}
}
/* PERGUNTAR: chip, painel de perguntas e a pergunta do ouvinte acima da resposta */
#nxfm .ch button.ak{border-color:color-mix(in srgb,var(--b) 70%,transparent);color:var(--b)}#nxfm .ch button.ak.on{background:var(--b);color:var(--bg)}
#nxfm .akp{position:absolute;left:50%;transform:translateX(-50%);bottom:180px;width:min(100%,780px);box-sizing:border-box;overflow:auto;overscroll-behavior:contain;z-index:6;padding:14px 18px 16px;border-radius:12px;background:rgba(5,8,18,.94);border:1px solid color-mix(in srgb,var(--a) 45%,transparent);box-shadow:0 18px 50px rgba(0,0,0,.6),0 0 30px color-mix(in srgb,var(--a) 16%,transparent);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);animation:nxfmak .18s ease-out}
#nxfm .akp[hidden]{display:none}
#nxfm .akf{display:block;position:sticky;bottom:-16px;height:48px;margin:-48px -18px -16px;pointer-events:none;background:linear-gradient(rgba(5,8,18,0),rgba(5,8,18,.97) 72%);opacity:0;transition:opacity .2s}
#nxfm .akp.more .akf{opacity:1}
#nxfm .akf::after{content:"\25BE";position:absolute;left:50%;bottom:8px;transform:translateX(-50%);color:var(--a);font-size:13px;line-height:1}
@keyframes nxfmak{from{opacity:0;transform:translate(-50%,8px)}}
#nxfm .akh{display:flex;align-items:center;justify-content:space-between;gap:12px;font:400 11px/1.3 var(--f2);letter-spacing:.22em;color:var(--dim);margin-bottom:12px}
#nxfm .akh b{color:#fff;font-weight:400}
#nxfm .akx{flex:none;width:30px;height:30px;border-radius:50%;background:none;border:1px solid rgba(255,255,255,.2);color:#d6dcf0;font-size:12px}
#nxfm .akx:hover,#nxfm .akx:focus-visible{border-color:var(--a);color:#fff;outline:none}
#nxfm .akg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 18px}
#nxfm .akg small{display:block;font:400 10px/1 var(--f2);letter-spacing:.24em;color:var(--a);margin:2px 0 8px}
#nxfm .akg button{display:block;width:100%;text-align:left;box-sizing:border-box;margin-bottom:6px;padding:9px 12px 8px;border-radius:8px;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.09);color:#eaf0ff;font-weight:300;font-size:14.5px;line-height:1.25;transition:background .15s,border-color .15s}
#nxfm .akg button:hover,#nxfm .akg button:focus-visible{background:color-mix(in srgb,var(--a) 20%,rgba(6,9,20,.85));border-color:var(--a);outline:none}
#nxfm .lt .qq{display:none;align-items:baseline;gap:10px;margin-top:9px;color:#cfd7ef;font-size:15px;font-weight:300}
#nxfm .lt.ask .qq{display:flex}
#nxfm .lt .qq small{flex:none;font:400 10px/1 var(--f2);letter-spacing:.22em;color:var(--b)}
#nxfm .lt .qq span{font-style:italic;opacity:.9}
@media (max-width:860px),(orientation:portrait) and (max-width:1180px){
 #nxfm .akp{width:calc(100% - 8px);padding:12px 12px 14px}#nxfm .akf{bottom:-14px;margin:-48px -12px -14px}#nxfm .akg{grid-template-columns:1fr;gap:6px}#nxfm .akg button{font-size:14px;padding:9px 11px 8px}
 #nxfm .lt .qq{font-size:13px;margin-top:6px}
}
@media (prefers-reduced-motion:reduce){#nxfm .akp{animation:none}}
@media (prefers-reduced-motion:reduce){#nxfm .bgc i,#nxfm .disc,#nxfm .mp,#nxfm.tune .st,#nxfm.tune .np .nm{animation:none!important}}
.lite #nxfm .bgc i{animation:none}
'''

CSS_TUNER = r'''
/* sintonizador (radio_tuner.js): mostrador, medidor de sinal, botão giratório; ponteiro livre; chiado na tela sem sinal */
#nxfm .dl{display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:26px;align-items:center}
#nxfm .dh{grid-column:1;grid-row:1}#nxfm .dw{grid-column:1;grid-row:2;min-width:0}
#nxfm .tun{grid-column:2;grid-row:1/3;display:flex;align-items:center;gap:14px}
#nxfm .lcd{min-width:124px;padding:8px 11px 7px;border:1px solid color-mix(in srgb,var(--b) 32%,transparent);background:linear-gradient(180deg,rgba(0,0,0,.5),rgba(0,0,0,.25));border-radius:6px;box-shadow:inset 0 0 18px rgba(0,0,0,.5)}
#nxfm .lcd .rd{display:flex;align-items:baseline;gap:6px}
#nxfm .lcd .fq{font:500 25px/1 var(--f2);color:color-mix(in srgb,var(--b) 65%,#fff);text-shadow:0 0 14px var(--b);font-variant-numeric:tabular-nums;min-width:4.2ch;text-align:right}
#nxfm .lcd .rd span{font:400 10px/1 var(--f2);letter-spacing:.2em;color:var(--dim)}
#nxfm .lcd .row{display:flex;align-items:center;gap:8px;margin-top:6px}
#nxfm .sm{display:inline-flex;align-items:flex-end;gap:2px;height:12px}
#nxfm .sm i{width:3px;background:rgba(255,255,255,.14);transition:background .12s}
#nxfm .sm i:nth-child(1){height:4px}#nxfm .sm i:nth-child(2){height:6px}#nxfm .sm i:nth-child(3){height:8px}#nxfm .sm i:nth-child(4){height:10px}#nxfm .sm i:nth-child(5){height:12px}
#nxfm .sm i.on{background:var(--b);box-shadow:0 0 6px var(--b)}
#nxfm .ts{font:400 9.5px/1 var(--f2);letter-spacing:.22em;color:var(--dim);white-space:nowrap}
#nxfm .ts[data-s=lock]{color:color-mix(in srgb,var(--a) 55%,#fff)}#nxfm .ts[data-s=nos]{color:#ff8080}
#nxfm .hp{grid-column:1;grid-row:1;justify-self:end;font:400 9px/1 var(--f2);letter-spacing:.16em;color:var(--dim);margin-bottom:2px}
#nxfm .kn{position:relative;width:70px;height:70px;border-radius:50%;cursor:grab;touch-action:none;flex:none;user-select:none;-webkit-user-select:none;
 box-shadow:0 8px 18px rgba(0,0,0,.65),0 0 0 1px rgba(255,255,255,.07),0 0 26px color-mix(in srgb,var(--b) 22%,transparent)}
#nxfm .kn.on{cursor:grabbing;box-shadow:0 8px 18px rgba(0,0,0,.65),0 0 0 1px color-mix(in srgb,var(--b) 60%,transparent),0 0 30px color-mix(in srgb,var(--b) 45%,transparent)}
#nxfm .kn:focus-visible{outline:2px solid var(--b);outline-offset:4px}
#nxfm .kr{position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 40% 30%,#5d6884,#262c3d 60%,transparent 61%),repeating-conic-gradient(#4b5674 0 5deg,#1b2030 5deg 10deg)}
#nxfm .kr:after{content:'';position:absolute;inset:10px;border-radius:50%;box-shadow:inset 0 2px 3px rgba(255,255,255,.1),inset 0 -4px 7px rgba(0,0,0,.6)}
#nxfm .kr i{position:absolute;left:50%;top:13px;width:4px;height:12px;margin-left:-2px;border-radius:2px;background:var(--b);box-shadow:0 0 8px var(--b);z-index:1}
#nxfm .nd{transition:none}
@media (pointer:fine){#nxfm .tr{cursor:ew-resize}#nxfm .tr .lb{cursor:pointer}}
#nxfm .tr.drag{cursor:grabbing}
#nxfm.nosig .st{opacity:.2;animation:nxtust .2s steps(4) infinite}
@keyframes nxtust{0%{background-position:0 0,0 0}50%{background-position:0 2px,3px 0}100%{background-position:0 1px,6px 0}}
#nxfm.nosig .np .nm{color:var(--dim);letter-spacing:.08em}#nxfm.nosig .np .set,#nxfm.nosig .np .pl{opacity:.35}
#nxfm.nosig .vz canvas{opacity:.75}
@media (max-width:860px),(orientation:portrait) and (max-width:1180px){
 #nxfm .dl{display:block}#nxfm .hp{display:block;padding:0 14px;margin:4px 0 0;font-size:8.5px;letter-spacing:.1em}#nxfm .tun{display:flex;justify-content:space-between;align-items:center;padding:12px 14px 2px;gap:12px}
 #nxfm .lcd{flex:1;min-width:0}#nxfm .lcd .fq{font-size:26px}#nxfm .kn{width:66px;height:66px}
}
@media (prefers-reduced-motion:reduce){#nxfm.nosig .st{animation:none}}
'''

# sintonizador desligado (scripts/features.py): dial clássico com o BPM, as setinhas trocam de estação direto
CSS_PAGE = r'''
/* a Mandy dança na página a cada troca de estação (radio_page.js), sempre dentro do enquadramento */
.rdc{position:absolute;pointer-events:none;opacity:0;transition:opacity .28s ease;z-index:4}
.rd-on .rdc{opacity:1}
#mandy .rdc{left:50%;bottom:6%;height:92%;width:auto;aspect-ratio:4/5;transform:translateX(-50%);-webkit-mask:linear-gradient(to top,transparent,#000 14%);mask:linear-gradient(to top,transparent,#000 14%)}
#mandy picture img,#mandy img.sil,#mandy .mvc,#mandy .refl{transition:opacity .28s ease}
#mandy.rd-on picture img,#mandy.rd-on img.sil,#mandy.rd-on .mvc,#mandy.rd-on .refl{opacity:0!important}
#plinth .face>.rdc{z-index:3;left:50%;top:0;height:100%;width:auto;aspect-ratio:4/5;transform:translateX(-50%) scale(1.3);transform-origin:50% 4%}
#plinth .face .fb{transition:opacity .28s ease}#plinth .face.rd-on .fb{opacity:0}
#mandy.rd-bob .m-in,#plinth .face.rd-bob .fb{animation:rdbob var(--rdb,1.3s) ease-in-out infinite}
@keyframes rdbob{0%,100%{transform:translateY(0) rotate(0)}25%{transform:translateY(-1.2%) rotate(-1.2deg)}50%{transform:translateY(0) rotate(0)}75%{transform:translateY(-1.2%) rotate(1.2deg)}}
@media (prefers-reduced-motion:reduce){#mandy.rd-bob .m-in,#plinth .face.rd-bob .fb{animation:none}}
'''

# visualizações desligadas (chave fm_visuais): a tela de antes, sem o canvas atrás da Mandy, o disco-botão e o volume
VIS_OFF_JS = r'''
const NXFV = {on: 0};
function nxfvMount() {} function nxfvLabels() {} function nxfvRender() {} function nxfvTheme() {} function nxfvAct() {}
function nxfvEsc() { return !1 } function nxfvKey() { return !1 } function nxfvFrame() {} function nxfvSize() {} function nxfvOpen() {} function nxfvClose() {}
'''

# widget do topo (equalizador que só se mexe com a música tocando) e menu de estações (cada linha com a cor da estação)
WIDGET_JS = ('function nxRPl(p){if(NXR.pl!==p){NXR.pl=p;const w=document.getElementById("nxradio");w&&w.classList.toggle("play",!!p)}}'
             'function nxfvMenu(m){if(m.nxc)return;m.nxc=1;const C=__COLORS__;m.classList.add("v2");'
             'm.querySelectorAll("li").forEach(li=>{const c=C[+li.dataset.i];c&&li.style.setProperty("--c",c)})}')

TUNER_OFF_JS = r'''
const NXTU = {ui: {}};
function nxtuStep() { return 0 } function nxtuSeek() { return 0 } function nxtuTick() {} function nxtuMount() {} function nxtuLabels() {}
function nxtuOpen() {} function nxtuClose() {}
function nxtuLbl(j) { return NXR.st[j].e ? nxfmBpm(j) : "FM" }
function nxtuUI() { const el = NXFMD.el; el && (el.querySelector(".nd").style.left = (3.5 + NXR.i * 93 / (NXR.st.length - 1)) + "%") }
'''



def write_pack(pack):
    raw = paths.pack(json.dumps(pack, separators=(',', ':'), ensure_ascii=False).encode())
    h = hashlib.sha1(raw).hexdigest()[:8]
    for f in os.listdir(os.path.join(ROOT, 'assets')):
        if f.startswith('fm.') and f.endswith('.json'):
            os.remove(os.path.join(ROOT, 'assets', f))
    name = f'assets/fm.{h}.json'
    open(os.path.join(ROOT, name), 'wb').write(raw)
    return name, len(raw)


def build_pack():
    man = json.load(open(os.path.join(ROOT, 'data', 'voice_lines.json')))
    loops = json.load(open(os.path.join(ROOT, 'data', 'fm_loops.json')))
    import features
    qa_on = features.on('perguntas_radio')
    L = {}
    for li, lang in enumerate(('en', 'pt')):
        files = man.get(lang, {}).get('fm', {})
        def item(p):
            t = p[li]; f = files.get(vk(t))
            return [t, f if f and os.path.exists(os.path.join(ROOT, f)) else '']
        # botões com várias falas (O QUE É?, VOCÊ GOSTA?, DANÇA!) vão como lista: [[texto, voz], ...]
        L[lang] = {'st': {k: {kind: [item(x) for x in p] if isinstance(p, list) else item(p) for kind, p in LN.ST[k].items()} for k in LN.KEYS}}
        for g, arr in LN.GEN.items():
            L[lang][g] = [item(p) for p in arr]
        if qa_on:   # PERGUNTAR: respostas, texto das perguntas e grupos do painel
            L[lang]['qa'] = {q: [item(p) for p in e['a']] for q, e in LN.QA.items() if 'a' in e}
            L[lang]['qq'] = {q: e['q'][li] for q, e in LN.QA.items()}
            L[lang]['qg'] = [[g, lab[li], [q for q, e in LN.QA.items() if e['g'] == g]] for g, lab in LN.QA_GROUPS]
    flat = lambda v: v if isinstance(v[0], list) else [v]
    miss = [(lang, t[:40]) for lang in L for k in L[lang]['st'] for v in L[lang]['st'][k].values() for t, f in flat(v) if not f]
    miss += [(lang, t[:40]) for lang in L for arr in L[lang].get('qa', {}).values() for t, f in arr if not f]
    if miss:
        print(f'radio_fm: {len(miss)} falas sem gravação (rode scripts/mandy_tts.py en|pt): {miss[:3]}')
    V = {}
    for lid, e in loops['loops'].items():
        if all(os.path.exists(os.path.join(ROOT, e[c])) for c in ('av1', 'avc')):
            V[lid] = {'av1': e['av1'], 'avc': e['avc'], 'bpm': e['bpm'], 'd': e['d'], 'n': e.get('n', round(e['d'] * 30)),
                      'e': e.get('e', 3), 'g': e.get('g', 'base'), **({'free': 1} if e.get('free') else {}),
                      **({'bt': e['bt'], 'ph': e.get('ph', 0)} if e.get('bt') and not e.get('free') else {})}
    if not V:
        raise SystemExit('radio_fm: nenhum loop da Mandy em data/fm_loops.json (rode scripts/fm_dances.py)')
    bpms = dict(BPM, **({'jazz': 76} if features.on('banda') else {}))
    S = pools(V, bpms)
    used = {i for o in S.values() for ids in o.values() for i in ids}
    V = {i: v for i, v in V.items() if i in used}                      # loop que nenhuma estação usa não vai no pacote
    E = {}
    for k, e in loops.get('edges', {}).items():
        a, b = k.split('>')
        if a in V and b in V and (e['n'] == 0 or all(os.path.exists(os.path.join(ROOT, e[c])) for c in ('av1', 'avc'))):
            E[k] = {'a': e['a'], 'b': e['b'], 'n': e['n'], **({'av1': e['av1'], 'avc': e['avc']} if e['n'] else {})}
    # X: cortes casados (fm_dances.py), só dos pares que podem se encontrar numa mesma estação
    X = {}
    for o in S.values():
        ids = sorted({i for v in o.values() for i in v})
        for a in ids:
            for b in ids:
                if a != b and f'{a}>{b}' in loops.get('cuts', {}): X[f'{a}>{b}'] = loops['cuts'][f'{a}>{b}']
    # F: forma da música, só das estações em que cada parte tem a sua lista
    F = {k: f for k, f in FORMS.items() if all(S[k].get(t) for _, t in f[1])}
    # M: a dupla antiga (parada, dança) de cada estação, para quem ainda lê (dança da página, radio_page.js)
    M = {k: [S[k]['b'][0], S[k]['d'][0]] for k in S}
    assert list(TH) == LN.KEYS and set(POOLS) == set(LN.KEYS)
    QA = {}
    if qa_on:   # estação de cada resposta (índice em NXR.st) e o "o que ouvir depois" de cada estação
        QA = {'QA': {q: ({'to': [LN.KEYS.index(t) for t in e['to']]} if 'to' in e else {}) for q, e in LN.QA.items()},
              'NX': [LN.KEYS.index(LN.NEXT_TO[k]) for k in LN.KEYS]}
    return {'K': LN.KEYS, 'TH': TH, 'M': M, 'V': V, 'E': E, 'X': X, 'F': F, 'S': S, 'P': loops['poster'], 'L': L, **QA}


def apply(html: str) -> str:
    if MARK in html:
        return html
    url, size = write_pack(build_pack())
    print(f'radio_fm: pacote {size / 1024:.0f} KB ({url})')

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'radio_fm: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    import features

    def src(name):   # o cabeçalho fica só no arquivo-fonte
        t = open(os.path.join(ROOT, 'scripts', name), encoding='utf-8').read()
        return t.split('*/', 1)[1] if t.startswith('/*') else t

    # chaves (scripts/features.py): desligada, a parte some e entra um substituto mínimo com os mesmos nomes
    tuner = features.on('sintonizador')
    vis = features.on('fm_visuais')                          # visualizações atrás da Mandy + acabamento novo (radio_fm_vis.js + .css)
    js = src('radio_fm.js')
    js += src('radio_tuner.js') if tuner else TUNER_OFF_JS   # sintonizador: frequências, botão, chiado e mistura
    js += src('radio_fm_vis.js') + WIDGET_JS.replace('__COLORS__', json.dumps([TH[k]['a'] for k in LN.KEYS], separators=(',', ':'))) if vis else VIS_OFF_JS
    page = features.on('danca_pagina')
    if page:   # a Mandy dança na página a cada troca; comentário curto só de vez em quando (radio_page.js)
        js += src('radio_page.js').replace('__PAGE__', json.dumps([e for e, _ in LN.PAGE])).replace('__BACK__', json.dumps([e for e, _ in LN.PAGE_BACK]))
    once('</style>', CSS + (CSS_TUNER if tuner else '') + (src('radio_fm_vis.css') if vis else '') + (CSS_PAGE if page else '') + '</style>')
    if vis:   # widget do topo: equalizador pequeno ao lado de RADIO, aceso enquanto a música toca
        once('aria-expanded="false" title="All stations"><small>RADIO</small>', 'aria-expanded="false" title="All stations"><span class="nxr-q" aria-hidden="true"><i></i><i></i><i></i></span><small>RADIO</small>')
        once('function c(){const e=we.ctx,S=', 'function c(){nxRPl(1);const e=we.ctx,S=')
        once('function u(){if(xe.run){xe.run=!1,', 'function u(){if(xe.run){nxRPl(0),xe.run=!1,')
    once('</head>', '<script>var NXFM={on:!1}</script></head>')
    # botão no menu de estações (com o texto no idioma atual) e aviso de troca de estação para a NEXORA FM
    once('function nxRList(){const m=X("#nxrm");if(!m||m.hidden)return;',
         'function nxRList(){const m=X("#nxrm");if(!m||m.hidden)return;nxfmMenuBtn(m);' + ('nxfvMenu(m);' if vis else ''))
    # com a FM aberta, trocar de estação = o ponteiro varre o dial até ela (chiado no caminho); o sintonizador trava e anuncia
    if tuner:
        once('function nxRSet(i){try{n()}catch(e){}', 'function nxRSet(i){if(NXFM.on&&!NXFM.mute&&nxtuSeek(i))return;try{n()}catch(e){}')
    once('NXR.i=i;try{localStorage.setItem("nx_radio",NXR.i)}catch(e){}nxRName();',
         'NXR.i=i;try{localStorage.setItem("nx_radio",NXR.i)}catch(e){}nxRName();nxfmSt(i);' + ('nxrdSt(i);' if page else ''))
    if page:   # hora da última fala da Mandy na página (o comentário volta depois de 10 minutos calada)
        once('function h(e){Ht.spk=!!e;', 'function h(e){Ht.spk=!!e;e&&(self.nxrdLs=performance.now());')
    # animações do site paradas com a NEXORA FM aberta (os 3 laços da página)
    for pre, post, plus in (('!a.matches&&!Ht.open', '){', '&&!'), ('!document.hidden&&!Tt&&!Ht.open', '){t.clearRect', '&&!'),
                            ('||document.hidden||Ht.open', ')return void requestAnimationFrame(e)', '||')):
        once(pre + post, pre + plus + 'NXFM.on' + post)
    # com a NEXORA FM por cima, o terminal da Mandy não captura as teclas
    html = features.once_any(html, [('function nxOvl(){', 'function nxOvl(){if(NXFM.on)return!0;'),   # sem trade e sem fomo, não há nxOvl
                                    ('if(E.open){if(t.stopImmediatePropagation(),"Escape"===t.key)', 'if(E.open&&!NXFM.on){if(t.stopImmediatePropagation(),"Escape"===t.key)')], 'radio_fm')
    once('function P(e,t,n=!0,a){', MARK + js.replace('__URL__', url) + 'function P(e,t,n=!0,a){')
    return html
