"""The tune inside the box, and where every note of it falls. 180 to the minute: a beat is 1/3 s, a bar is one second of film.
python3 tune.py → tune.json: the notes that the cylinder plays from second 4 to 13, read by the film (one pin each) and by score.py."""
import json, os
B = 1 / 3; N = {n: i for i, n in enumerate('C C# D Eb E F F# G Ab A Bb B'.split())}
def m(s): return N[s[:-1]] + 12 * (int(s[-1]) + 1)
# sixteen bars: (chord, bass, melody as note:beats)
THEME = [('G3 Bb3 D4', 'G2', 'Bb5:2 A5:1'), ('G3 Bb3 D4', 'D2', 'G5:2 D5:1'), ('F#3 A3 C4', 'F#2', 'C6:2 Bb5:1'), ('F#3 A3 C4', 'D2', 'A5:3'), ('F#3 C4 D4', 'A2', 'A5:2 G5:1'), ('F#3 A3 C4', 'D2', 'F#5:2 D5:1'), ('G3 Bb3 D4', 'G2', 'Bb5:2 A5:1'), ('G3 Bb3 D4', 'D2', 'G5:3'),
         ('F3 G3 B3', 'G2', 'D6:2 C6:1'), ('F3 G3 D4', 'B2', 'B5:2 G5:1'), ('Eb3 G3 C4', 'C3', 'Eb6:2 D6:1'), ('Eb3 G3 C4', 'G2', 'C6:3'), ('G3 Bb3 D4', 'D3', 'Bb5:1 A5:1 G5:1'), ('F#3 A3 C4', 'D2', 'F#5:1 A5:1 D5:1'), ('G3 Bb3 D4', 'G2', 'G5:3'), ('G3 Bb3 D4', 'G2', 'D5:1 G5:1 A5:1')]


def bar(i):
    """a bar of the theme → bass, [three notes of the chord], [(beat, length, note)] of the melody"""
    c, b, mel = THEME[i % 16]; out, x = [], 0
    for q in mel.split(): n, l = q.split(':'); out.append((x, float(l), m(n))); x += float(l)
    return m(b), [m(n) for n in c.split()], out


def box(t0, bars, first=0):
    """the small steel comb: tune on top, a bass and two broken chords under it, an octave higher than an orchestra would"""
    out = []
    for k in range(bars):
        b, c, mel = bar(first + k); T = t0 + k
        for x, l, n in mel: out.append((T + x * B, n + 12, 1.0))
        out += [(T, c[0] + 12, .62), (T + B, c[1] + 12, .42), (T + B * 1.5, c[2] + 12, .34), (T + 2 * B, c[1] + 12, .42)]
        if k % 4 == 3: out += [(T + 1.5 * B, c[2] + 24, .40), (T + 2 * B, c[0] + 24, .40), (T + 2.5 * B, c[1] + 24, .44)]
    return sorted((round(t, 4), n, v) for t, n, v in out)


if __name__ == '__main__':
    D = os.path.dirname(os.path.abspath(__file__)); n = [(3.0 + 2 * B, m('D6'), .55), (3.0 + 2.5 * B, m('F#6'), .55)] + box(4, 9); json.dump({'box': n}, open(D + '/tune.json', 'w'), separators=(',', ':')); print(len(n), 'notes,', len({x[1] for x in n}), 'teeth')
