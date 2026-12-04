"""Linha do tempo única dos vídeos (usada pela cena HTML e pelo gerador de áudio)."""
import json, os, subprocess

D = os.path.dirname(os.path.abspath(__file__))
BOTS = {
    'basedbot': dict(name='BasedBot', handle='@based_eth_bot', color='#5c80bc', text='#8fb3f2', glow='92,128,188', logo='logo/basedbot.jpg', round=True),
    'altcoinist': dict(name='Altcoinist', handle='@altcoinist_trenchbot', color='#38ff93', text='#38ff93', glow='56,255,147', logo='logo/altcoinist.png', round=False),
}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


for key, b in BOTS.items():
    words = json.load(open(os.path.join(D, 'audio', f'vo_{key}.words.json')))
    vd = dur(os.path.join(D, 'audio', f'vo_{key}.mp3'))
    VO = 25.6
    wt = lambda w: next(s for x, s, e in words if x.lower().startswith(w.lower()))
    T = dict(
        # intro
        introOut=2.7,
        # site
        winIn=2.9, curIn=4.2, s1=4.4, push1=(4.6, 7.0), mv1=(4.8, 6.9), hover1=6.6, click1=7.2,
        toToken=(7.4, 8.0), cam2=(7.6, 9.0), s2=8.8, push2=(9.0, 10.6), mv2=(9.0, 10.4), click2=10.7,
        menu=10.8, mv3=(11.2, 12.2), hover3=12.0, click3=12.6, s3=13.0,
        # transição
        winOut=(12.9, 14.0), flash=12.9, phoneIn=(13.3, 14.5),
        # telefone
        tapIn=14.9, mv4=(15.0, 15.6), tap1=15.8, outMsg=16.0, typing=(16.3, 17.1), card=17.2, s4=17.8,
        mv5=(18.4, 19.2), tap2=19.5, buying=19.8, bought=21.0, side=21.6, phonePush=(21.0, 23.6),
        toOutro=(23.4, 24.6),
        # final
        stage=24.4, mandyIn=(24.8, 25.8), vo=VO, logos=(25.9, 26.8), tag=27.2, sub=27.9,
        pose2=VO + wt('Tap') - .2, pose3=VO + wt('One') - .1,
        voEnd=VO + vd,
    )
    T['fade'] = (T['voEnd'] + 1.5, T['voEnd'] + 2.3)
    T['end'] = T['fade'][1]
    out = dict(bot=dict(key=key, **b), T=T, words=[[w, VO + s, VO + e] for w, s, e in words],
               token=dict(sym='$AGARTHA', ca='0x9b8a9bd15f2828a7ba802462b5059e1184c03b9d', px=2.438e-05, liq=12239))
    json.dump(out, open(os.path.join(D, f'tl_{key}.json'), 'w'), indent=1)
    print(key, 'duração', round(T['end'], 2), 's', 'voz', round(vd, 2))
