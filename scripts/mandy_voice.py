"""Voz e presença da Mandy.

1. Celular: destrava áudio/voz no toque que abre o terminal (exigência do iOS) e no envio de perguntas.
2. Botão de microfone sempre visível; sem reconhecimento de fala no navegador → abre o teclado
   (o usuário usa o microfone do teclado para ditar). Microfone bloqueado → avisa como liberar.
3. Saudações variadas (hora do dia, sem repetir as últimas) e "bem-vindo de volta" ao reabrir; pose aleatória.
4. Respostas sem gravação (com dados: nomes de tokens, carteiras, scores): a voz ao vivo era cara demais (pedido do
   dono, 03/12/2026). Agora ela fala uma frase gravada curta ("Aqui está essa carteira. O score e as posições estão na
   tela.") e os dados ficam escritos para ler. Frases em NXF (carteira / token / geral), gravadas nas duas vozes; não
   chama /api/tts (o arquivo continua no repositório, mas o site não usa).
Aplicado pelo scripts/build_site.py. Idempotente.
"""
MARK = '/*nx-mandy-voice*/'

JS = (MARK + r'''let NXT=null;function nxUnlock(){try{n();const c=we.ctx;if(c){"suspended"===c.state&&c.resume();const b=c.createBuffer(1,1,22050),s=c.createBufferSource();s.buffer=b;s.connect(c.destination);s.start(0)}}catch(e){}try{if(!nxUnlock.sp&&window.speechSynthesis){const u=new SpeechSynthesisUtterance(" ");u.volume=0;speechSynthesis.speak(u);nxUnlock.sp=1}}catch(e){}}function nxSay(s){return String(s).replace(/0x[0-9a-f]{40}/gi,"this address").replace(/([+−-]?)\$([\d.,]+)\s?([KMB])\b/g,(m,g,v,u)=>(g==="−"||g==="-"?"minus ":"")+v+" "+{K:"thousand",M:"million",B:"billion"}[u]+" dollars").replace(/([+−-]?)\$([\d][\d.,]*)/g,(m,g,v)=>(g==="−"||g==="-"?"minus ":"")+v+" dollars").replace(/\bx(\d+(?:\.\d+)?)\b/g,"$1 times").replace(/\b(\d+(?:\.\d+)?)x\b/g,"$1 times").replace(/\bFDV\b/g,"F.D.V.").replace(/\bCA\b/g,"contract").replace(/−/g,"minus ")}function nxSayPT(s){return String(s).replace(/0x[0-9a-f]{40}/gi,"este endereço").replace(/([+−-]?)\$([\d.,]+)\s?([KMB])\b/g,(m,g,v,u)=>(g==="−"||g==="-"?"menos ":"")+v.replace(".",",")+" "+{K:"mil",M:"milhões de",B:"bilhões de"}[u]+" dólares").replace(/([+−-]?)\$([\d][\d.,]*)/g,(m,g,v)=>(g==="−"||g==="-"?"menos ":"")+v+" dólares").replace(/\bx(\d+(?:[.,]\d+)?)\b/g,(m,v)=>v.replace(".",",")+" vezes").replace(/\b(\d+(?:[.,]\d+)?)x\b/g,(m,v)=>v.replace(".",",")+" vezes").replace(/(\d)\.(\d)/g,"$1,$2").replace(/\bFDV\b/g,"F.D.V.").replace(/\bCA\b/g,"contrato").replace(/−/g,"menos ")}
const NXF={"w": ["Here's this wallet. Its score and positions are on the screen.", "Take a look at this wallet's numbers on the screen."], "t": ["Here's this token. The scores and the wallets behind it are on the screen.", "Take a look at this token's numbers on the screen."], "g": ["Here's what I found. The details are on the screen.", "Done. Take a look at the screen.", "Got it. Everything is right here on the screen."]};function nxTTS(s,id,left){const f=String(s).trim().split(/[.!?](?:\s|$)/)[0],L=/^(top|as|os) \d/i.test(f),W=!L&&(/^(a |the )?(0x|carteira|wallet)/i.test(f)||/0x[0-9a-f]{4}/i.test(f)&&!/^\$/.test(f)),T=!L&&(/^\$/.test(f)||!W&&/\$[A-Za-z0-9]/.test(f)),A=W&&!T?NXF.w:T&&!W?NXF.t:NXF.g,line=A[(nxTTS.i=(nxTTS.i|0)+1)%A.length];if(!nxVoH(vk(nxT(line))))return void h(0);Sp(line)}const NXG=[t=>`Good ${t}. I'm Mandy. Want the strongest wallet on Elysium right now, or a quick read on a token?`,()=>"Hey, welcome in. I'm watching fifty smart wallets on Elysium. Ask me who's leading, or paste any address.",()=>"Hi there. Fresh snapshot loaded. Pick a wallet, ask about a token, or drop a contract address and I'll score it.",()=>"Hi, I'm Mandy, your NEXORA guide. Ask me about any wallet, token or score, or tap a question below.",()=>"Hi, I'm Mandy. Ask me about wallets, tokens or scores, or paste a token CA or wallet address and I'll score it.",()=>"Welcome to Nexora. I can open any wallet's galaxy for you, compare tokens, or show you where each score lives.",()=>"Hey. Fifty wallets, hundreds of tokens, no noise. Where do you want to start?",t=>`Good ${t}, and welcome. Curious where the smart money is sitting today? Just ask.`,()=>"Good to see you. Should I show you the top wallet, or do we dig into a token together?",()=>"Hello. I just went through the network. Ask me what the best wallets are holding, or paste an address.",()=>"Hey, I'm here. Tell me a wallet number or a token, or paste an address, and I'll take you there.",()=>"Hi. Hunting for early entries? Ask me which tokens the smart wallets found first."],NXB=["Welcome back. Where were we?","Hey, you're back. Want to keep exploring?","Good to see you again. Ask me anything.","I'm still here. What should we look at next?","Back already? Let's find something interesting.","There you are. Pick up where we left off, or ask me something new."];const NXH={w:["Choose a wallet. I will show you where its conviction goes.","Pick any sphere and I'll open its token galaxy.","Tap a wallet to see what it's holding right now.","The bigger the sphere, the stronger the wallet. Pick one.","Every sphere is a smart wallet. Open one and follow the money."],t:["Follow a token signal to see which wallets stand behind it.","Tap a token to see which smart wallets are inside.","Pick a ring and I'll show you who's holding it.","Every ring is a token. Open one to see its score up close."]};function nxHint(k){const L=NXH[k],key="nx_h"+k;let u=[];try{u=JSON.parse(localStorage.getItem(key)||"[]")}catch(e){}if(!Array.isArray(u))u=[];const pool=L.map((_,i)=>i).filter(i=>!u.includes(i)),i=pool[Math.random()*pool.length|0]??0;u=[i,...u.filter(x=>x!==i)].slice(0,L.length-1);try{localStorage.setItem(key,JSON.stringify(u))}catch(e){}return L[i]}function nxGreet(back){const L=back?NXB:NXG,key=back?"nx_gb":"nx_g";let used=[];try{used=JSON.parse(localStorage.getItem(key)||"[]")}catch(e){}if(!Array.isArray(used))used=[];const keep=Math.min(L.length-1,back?3:6),pool=L.map((_,i)=>i).filter(i=>!used.includes(i)),i=pool[Math.random()*pool.length|0]??0;used=[i,...used.filter(x=>x!==i)].slice(0,keep);try{localStorage.setItem(key,JSON.stringify(used))}catch(e){}const hr=new Date().getHours(),tod=hr<5?"evening":hr<12?"morning":hr<18?"afternoon":"evening",it=L[i];return typeof it=="function"?it(tod):it}''')


def apply(html: str) -> str:
    if MARK in html:
        return html
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'mandy_voice: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)
    once('function P(e,t,n=!0,a){', JS + 'function P(e,t,n=!0,a){')
    # voz do navegador mais natural (antes: rate .9, pitch 1.22)
    once('t.rate=.9,t.pitch=1.22,t.volume=.92', 't.rate=.98,t.pitch=1.03,t.volume=1')
    once('const t=new SpeechSynthesisUtterance(Le(s))', 'const t=new SpeechSynthesisUtterance(Le(nxSay(s)))')
    # respostas sem gravação: voz neural do servidor, com volta para a do navegador
    once('if(!VO.h.has(k))return void Fb(s,dl);', 'if(!VO.h.has(k))return void nxTTS(s,id,left);')
    # destrava áudio no toque (iOS) ao abrir o terminal e ao enviar
    once('E.show=function(t){t="string"==typeof t?t:"",', 'E.show=function(t){nxUnlock(),t="string"==typeof t?t:"",')
    once('E.send=function(e){if(!(e=String(e||"").trim().slice(0,160))', 'E.send=function(e){nxUnlock();if(!(e=String(e||"").trim().slice(0,160))')
    # microfone sempre visível; sem reconhecimento de fala → teclado com ditado
    once('Ce&&(f.hidden=!1)', 'f.hidden=!1')
    once('f.addEventListener("click",()=>Oe.listening?yt():function(){if(!Ce||Oe.listening)return;',
         'f.addEventListener("click",()=>Oe.listening?yt():function(){if(Oe.listening)return;if(!Ce){l.placeholder="Tap the mic on your keyboard and talk…";l.focus();return}')
    once('/not-allowed|service-not-allowed/.test(e.error)&&(f.hidden=!0)', '/not-allowed|service-not-allowed/.test(e.error)&&(l.placeholder="Allow the microphone in your browser settings to talk")')
    # saudações variadas + pose aleatória
    once('m("Hi, I\'m Mandy. Ask me about wallets, tokens or scores, or paste a token CA or wallet address and I\'ll score it.")',
         '(E.nextPose=[0,1,6,3,14][Math.random()*5|0],m(nxGreet(0)))')
    once('L.length?(Le(v>=0?v:Se.cur),setTimeout(It,900),t&&setTimeout(()=>E.send(t),700))',
         'L.length?(Le(v>=0?v:Se.cur),setTimeout(It,900),t?setTimeout(()=>E.send(t),700):setTimeout(()=>{if(!E.open||x||!Oe.on)return;const e=ot("");E.pend=e,x=!0,C=performance.now(),E.nextPose=[0,6,14][Math.random()*3|0],setTimeout(()=>{E.open&&m(nxGreet(1))},450)},700))')
    # dicas de tela variadas (a original gravada continua no sorteio)
    once('if("wallets"===e)return"Choose a wallet. I will show you where its conviction goes.";if("tokens"===e)return"Follow a token signal to see which wallets stand behind it.";',
         'if("wallets"===e)return nxHint("w");if("tokens"===e)return nxHint("t");')
    # saudação aparece sempre que o usuário ainda não perguntou nada (substitui a dica automática)
    once('setTimeout(()=>{if(!E.open||L.length)return;if(t)return void E.send(t);const e=ot(""),s=e.querySelector(".mt-code");',
         'setTimeout(()=>{if(!E.open||L.some(e=>e.querySelector(".mt-q")))return;if(t)return void E.send(t);L.forEach(e=>e.remove()),L=[];const e=ot(""),s=e.querySelector(".mt-code");')
    return html
