"""Ajudantes da timeline: tempos das palavras da voz final, legendas sem sobreposição e SRT."""
import importlib.util, json, os


def load(fd):
    sp = importlib.util.spec_from_file_location('script', os.path.join(fd, 'script.py'))
    S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
    V = json.load(open(os.path.join(fd, 'audio', 'vo_words.json')))
    return S, V


class Words:
    def __init__(self, words):
        self.W = words

    def __call__(self, scene, word, k=0, end=False):
        """início (ou fim) da k-ésima ocorrência de `word` na cena (compara o começo, sem pontuação)"""
        hits = [x for x in self.W if x['scene'] == scene and x['w'].lower().strip('.,?!').startswith(word.lower().strip('.,?!'))]
        return hits[k]['e' if end else 's']

    def last(self, scene):
        return max(x['e'] for x in self.W if x['scene'] == scene)

    def first(self, scene):
        return min(x['s'] for x in self.W if x['scene'] == scene)


def build_cues(words, spec, lead=0.08, tail=0.30, min_read=0.9):
    cues, after = [], {}
    for sc, a, b, text in spec:
        sw = [x for x in words if x['scene'] == sc]
        ia = next(k for k, x in enumerate(sw) if x['w'] == a and k > after.get(sc, -1))
        ib = next(k for k, x in enumerate(sw) if x['w'] == b and k >= ia)
        after[sc] = ib
        cues.append(dict(scene=sc, s=round(sw[ia]['s'] - lead, 3), e=round(sw[ib]['e'] + tail, 3), text=text))
    for a, b in zip(cues, cues[1:]):
        if a['e'] > b['s'] - 0.06:
            a['e'] = round(b['s'] - 0.06, 3)
    for c in cues:
        assert c['e'] - c['s'] >= min_read, c
        for ln in c['text'].split('\n'):
            assert len(ln) <= 46, ('linha longa', ln)
        assert c['text'].count('\n') <= 1, c
    return cues


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def write_srt(path, cues):
    with open(path, 'w') as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['text']}\n\n")


def save(fd, S, V, cues, E, SFX, extra=None):
    write_srt(os.path.join(fd, S.NAME + '.' + getattr(S, 'SRT', 'en') + '.srt'), cues)
    tl = dict(lang=getattr(S, 'LANG', 'en'), fps=S.FPS, duration=S.DURATION, frames=S.FRAMES,
              scenes=[dict(n=s['n'], img=s['img'], vo=s['vo'], mode=s['mode']) for s in S.SCENES],
              words=V['words'], cues=cues, E=E, sfx=SFX, takes=V['takes'], **(extra or {}))
    json.dump(tl, open(os.path.join(fd, 'tl.json'), 'w'), indent=1)
    print('legendas', len(cues), '· fim da voz', round(max(x['e'] for x in V['words']), 2))
    for c in cues:
        print(f"  {c['s']:6.2f}-{c['e']:6.2f}  {c['text'].replace(chr(10), ' / ')}")
