#!/usr/bin/env python3
"""25/12/2026, the owner: "algumas falas ja estao no site podem ser colocadas nela". Some of the recordings of the site hold a sentence that a detective could say, in the middle of others that she could not.
Here that sentence becomes a recording of its own (no new voice is made, nothing is spent): the piece is cut in the silence round it and saved with the name that its words have in the site (mandy_tts.vk).
    python3 scripts/mandy_voice_cuts.py        → assets/vo/<en|pt>/<hash>.<voice>.mp3 and the key 'mf' of data/voice_lines.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from mandy_tts import vk

ROOT, SR = Path(__file__).resolve().parents[1], 24000
# words of the piece, the recording it comes from, and roughly where it is (seconds): the edges are found here
CUTS = {
    'en': [("Good evening, and welcome.", '5c793f73', .03, 1.45), ("Open one and follow the money.", '5aaeb96d', 2.02, 3.70), ("It's a good story.", '1019df92', 3.50, 4.45), ("Worth watching, not following yet.", 'd0891e29', 1.12, 3.20),
           ("It's old school, and old school never really gets old.", '63c65434', .90, 3.50), ("Let me show you.", '9141dcbc', 5.40, 6.40),
           # catchphrases (scripts/mandy_bordoes.py) and the first line of the old tour, from recordings that went away with NEXORA CABALS: they come out of the history
           ("Good to see you again, detective.", '8eac9ec1', .02, 1.48), ("Happy hunting, detective.", '868b6a03', 7.58, 9.10), ("These are the case files.", 'ab842111', .02, 1.46), ("There you are.", 'ae2de789', 0, .90),
           ("Low lights, slow bass, nothing to worry about.", '3f4e8927', 1.00, 3.90)],
    'pt': [("Boa noite, e seja bem-vindo.", 'c278a599', .08, 1.95), ("Abra uma e siga o dinheiro.", '22b817d2', 2.235, 4.02), ("É uma boa história.", '0b25f872', 3.97, 5.02), ("Vale acompanhar, mas ainda não vale seguir.", '314cdb31', 1.36, 3.60),
           ("É das antigas, e o que é das antigas nunca envelhece de verdade.", '461d3436', .90, 4.66), ("Vem que eu te mostro.", '76570ac9', 3.86, 5.00),
           ("Que bom te ver de novo, detetive.", 'd3311f4a', .05, 3.00), ("Boa investigação, detetive.", 'f5e61b95', 8.60, 10.50), ("Estes são os arquivos dos casos.", '0f432eba', .02, 2.26), ("Olha você aí.", 'a319618c', 0, 1.10),
           ("Luz baixa, baixo lento e nada pra se preocupar.", 'b262bd56', 1.02, 3.30)]}
OLD = '2614f5c~1'                                            # the last commit that had them
LEAD = .03                                                   # what is left before the first sound


def read(p):
    if not Path(p).exists():
        b = subprocess.run(['git', '-C', str(ROOT), 'show', f'{OLD}:{Path(p).relative_to(ROOT)}'], capture_output=True, check=True).stdout
        return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=b, capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)


def main():
    J = ROOT / 'data/voice_lines.json'
    man = json.loads(J.read_text())
    for lang, L in CUTS.items():
        tag = 'bt1' if lang == 'en' else 'js3'
        for words, src, a, b in L:
            rel = f'assets/vo/{lang}/{vk(words)}.{tag}.mp3'
            if (ROOT / rel).exists():                        # made once: a catchphrase never changes
                man[lang].setdefault('mf', {})[vk(words)] = rel
                continue
            x = read(ROOT / f'assets/vo/{lang}/{src}.{tag}.mp3')
            e = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, 'same'))
            w = e[int(a * SR):int(b * SR)]
            on = np.where(w > max(w.max() * .035, .0025))[0]
            i, j = int(a * SR) + on[0], int(a * SR) + on[-1]
            i0, j0 = max(0, i - int(LEAD * SR)), min(len(x), j + int(.09 * SR))
            y = x[i0:j0].copy()
            f, g = int(.030 * SR), int(.07 * SR)
            y[:f] *= np.linspace(0, 1, f) ** 2
            y[-g:] *= np.linspace(1, 0, g) ** 1.5
            y = np.concatenate([y, np.zeros(int(.05 * SR))]).astype(np.float32)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', str(ROOT / rel)], input=y.tobytes(), check=True)
            man[lang].setdefault('mf', {})[vk(words)] = rel
            print(lang, vk(words), words, 'sound', round(i / SR, 3), round(j / SR, 3), 'file', round(len(y) / SR, 2), 'before', round(float(e[max(0, i0 - 480):i0].max()) if i0 else 0, 4), 'after', round(float(e[j0:j0 + 480].max()) if j0 < len(x) else 0, 4))
    J.write_text(json.dumps(man, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main()
