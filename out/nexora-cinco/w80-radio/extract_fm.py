"""Extrai do index.html o motor da NEXORA FM (a estação original, f:null no NXR.st) → fm_engine.js, sem mudar nada:
$e (nota → Hz), Ee (semicolcheia a 66 BPM), Te/be (acordes e baixos) e as funções r (sequência), l (pad), a (oscilador), s (ruído)."""
import os, re
D = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(D, '..', '..', '..', 'index.html')).read()
def func(name, sig):
    i = s.find('function ' + name + '(' + sig)
    assert i >= 0, name
    j = s.find('{', i); d = 0
    for k in range(j, len(s)):
        d += s[k] == '{'; d -= s[k] == '}'
        if d == 0: return s[i:k + 1]
m = re.search(r'\$e=e=>440\*2\*\*\(\(e-69\)/12\),Ee=60/66/4,Te=(\[\[[^;]*?\]\]),be=(\[[^\]]*\])', s)
out = ('const $e=e=>440*2**((e-69)/12),Ee=60/66/4,Te=' + m.group(1) + ',be=' + m.group(2) + ';\n'
       + func('a', 'e,t,n,a,s,i,o,l=.005)') + '\n' + func('s', 'e,t,n,a,s,i,o=1,l=.01,r)') + '\n'
       + func('l', 'e,t,n)') + '\n' + func('r', 'e,t)') + '\n')
open(os.path.join(D, 'fm_engine.js'), 'w').write(out); print(len(out), 'bytes'); print(out[:300])
