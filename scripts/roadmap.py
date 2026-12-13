"""Guia da Mandy no Roadmap, com perguntas fixas e as vozes já gravadas do site."""

import json
import re
from pathlib import Path

import cabals_mandy_lines
import features
import fomo_lines
import radio_fm_lines
from i18n import pt
from mandy_tts import MANIFEST, vk

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
MARK = '/*nx-roadmap*/'
INTRO = "Good to see you. Should I show you the top wallet, or do we dig into a token together?"

UI = (
    {'close': 'Close Roadmap', 'questions': 'Questions for Mandy', 'listen': 'Listen', 'stop': 'Stop voice'},
    {'close': 'Fechar Roadmap', 'questions': 'Perguntas para a Mandy', 'listen': 'Ouvir', 'stop': 'Parar voz'},
)

HTML = '''<dialog id="nxroadmap" aria-labelledby="nxroadmap-title" data-noi18n>
  <header class="rd-header">
    <h2 id="nxroadmap-title">Roadmap</h2>
    <button class="rd-close" type="button" autofocus>×</button>
  </header>
  <div class="rd-mandy">
    <picture class="rd-portrait" aria-hidden="true">
      <source type="image/avif"><img alt="" decoding="async" draggable="false">
    </picture>
    <div class="rd-bubble">
      <div class="rd-speaker"><strong>Mandy</strong><button class="rd-listen" type="button" hidden></button></div>
      <p class="rd-answer" aria-live="polite" aria-atomic="true"></p>
    </div>
  </div>
  <button class="rd-link" type="button" hidden></button>
  <div class="rd-questions" role="group"></div>
  <audio preload="none"></audio>
</dialog>'''


def standard(en):
    return en, pt.SAY[en]


def topics():
    items = [
        ('wallets', ('How do I use the bubble map?', 'Como uso o mapa de bolhas?'),
         ('Open wallet ranking', 'Abrir ranking de carteiras'), 'files',
         standard("Click a wallet sphere to open the tokens it holds.")),
        ('tokens', ('What can I see on a token?', 'O que posso ver num token?'),
         ('Open token ranking', 'Abrir ranking de tokens'), 'files',
         standard("Click a token ring to open the wallets behind it.")),
        ('terminal', ('What can I ask you?', 'O que posso te perguntar?'),
         ('Open Mandy’s terminal', 'Abrir terminal da Mandy'), 'files',
         standard("Hey, I'm here. Tell me a wallet number or a token, or paste an address, and I'll take you there.")),
    ]
    if features.on('cabalas'):
        search = next(step for step in cabals_mandy_lines.STEPS if step['id'] == 'search')
        items.append(('cabals', ('How do I explore Cabals?', 'Como exploro o Cabals?'),
                      ('Open Cabals (beta)', 'Abrir Cabals (em teste)'), 'cab', (search['en'][1], search['pt'][1])))
    if features.on('radio_fm'):
        items.append(('radio', ('What is NEXORA FM?', 'O que é a NEXORA FM?'),
                      ('Open NEXORA FM', 'Abrir NEXORA FM'), 'fm', radio_fm_lines.ST['fm']['on']))
    if features.on('fomo'):
        line = fomo_lines.LINES[1]
        items.append(('fomo', ('Where do I follow your signals?', 'Onde acompanho seus sinais?'),
                      ('Open Mandy on FOMO', 'Abrir Mandy no FOMO'), 'fo', (line['en'], line['pt'])))
    return items


def build_data(html):
    manifest = json.loads(Path(MANIFEST).read_text(encoding='utf-8')) if Path(MANIFEST).is_file() else {}
    portrait = {
        ext: match.group(0)
        for ext in ('avif', 'webp')
        if (match := re.search(rf'assets/mt/b10\.[0-9a-f]+\.{ext}', html))
    }
    if 'webp' not in portrait:
        raise SystemExit('roadmap: retrato da Mandy não encontrado')

    data = {'portrait': portrait}
    items = topics()
    for i, lang in enumerate(('en', 'pt')):
        recordings = manifest.get(lang, {})

        def reply(group, line):
            path = recordings.get(group, {}).get(vk(line))
            return {'text': line, 'audio': path if path and (ROOT / path).is_file() else ''}

        data[lang] = {
            'ui': UI[i],
            'intro': reply('files', standard(INTRO)[i]),
            'topics': [dict(id=key, question=question[i], action=action[i], **reply(group, line[i]))
                       for key, question, action, group, line in items],
        }
    return data


def apply(html):
    if MARK in html:
        return html
    data = json.dumps(build_data(html), ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    css = (SCRIPTS / 'roadmap.css').read_text(encoding='utf-8')
    js = (SCRIPTS / 'roadmap.js').read_text(encoding='utf-8')
    anchor = 'function P(e,t,n=!0,a){'
    if html.count(anchor) != 1:
        raise SystemExit('roadmap: ponto de inserção do script não encontrado ou ambíguo')
    html = html.replace(anchor, f'{MARK}const NXROADMAP={data};\n{js}\n{anchor}', 1)
    html = html.replace('</style>', css + '</style>', 1)
    return html.replace('</body>', HTML + '</body>', 1)
