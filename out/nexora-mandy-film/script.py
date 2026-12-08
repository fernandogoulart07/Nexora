"""Roteiro e janelas do filme (fonte única para voz, timeline, legendas e áudio)."""
FPS = 30
DURATION = 58.0
FRAMES = 1740

# cena, imagem (início, fim), fala (início, fim), modo, texto falado (TTS), texto da legenda
SCENES = [
    dict(n=1, img=(0.00, 5.20), vo=(0.55, 4.65), mode='onscreen',
         say='Fifty wallets. One question. Who actually bought?',
         sub='Fifty wallets. One question.\nWho actually bought?'),
    dict(n=2, img=(5.20, 11.60), vo=(5.65, 11.25), mode='vo',
         say='Nexora maps scored Elysium wallets and links them to the tokens they touched.',
         sub='Nexora maps scored Elysium wallets\nand links them to the tokens they touched.'),
    dict(n=3, img=(11.60, 19.65), vo=(12.20, 18.20), mode='vo',
         say='Gold marks positions worth at least twenty dollars. Blue traces recorded activity.',
         sub='Gold marks positions worth at least $20.\nBlue traces recorded activity.'),
    dict(n=4, img=(19.65, 25.20), vo=(20.05, 24.70), mode='onscreen',
         say='Nineteen wallets held it. I checked where the tokens came from.',
         sub='Nineteen wallets held it.\nI checked where the tokens came from.'),
    dict(n=5, img=(25.20, 32.95), vo=(26.00, 31.40), mode='vo',
         say='One sender. Identical transfers. A distribution had taken the top spot.',
         sub='One sender. Identical transfers.\nA distribution had taken the top spot.'),
    dict(n=6, img=(32.95, 39.75), vo=(33.45, 39.20), mode='vo',
         say='Five factors shaped the ranking. Wallet quality carried the most weight.',
         sub='Five factors shaped the ranking.\nWallet quality carried the most weight.'),
    dict(n=7, img=(39.75, 47.20), vo=(40.20, 46.90), mode='vo',
         say='After the check, Mantle ranked first with a Nexora Score of eighty-one point one.',
         sub='After the check, $MANT3L ranked first\nwith a Nexora Score of 81.1.'),
    dict(n=8, img=(47.20, 51.75), vo=(47.30, 51.45), mode='vo',
         say='Wallet twelve held the qualifying position. Liquidity risk was high.',
         sub='Wallet #12 held the qualifying position.\nLiquidity risk was high.'),
    dict(n=9, img=(51.75, 58.00), vo=(52.00, 56.40), mode='onscreen',
         say='Open the link. See the wallet behind the score.',
         sub='Open the link.\nSee the wallet behind the score.'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
