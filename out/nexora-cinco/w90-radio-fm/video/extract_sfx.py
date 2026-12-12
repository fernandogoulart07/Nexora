"""Extrai do index.html os efeitos sonoros reais do site, sem mudar nada → site_sfx.js:
o objeto dos efeitos (tick, blip, swell, chime, rev, swoosh, pulse, metal, wallet, token, err, rise, hum) e as funções que ele
usa: a (oscilador com envelope), s (ruído filtrado) e ye (relógio do áudio). No site eles tocam por i("nome") no master
(we.m, ganho .85 → compressor), o mesmo master da rádio."""
import os, re
D = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(D, '..', '..', '..', '..', 'index.html')).read()


def block(i):
    j = s.find('{', i); d = 0
    for k in range(j, len(s)):
        d += s[k] == '{'; d -= s[k] == '}'
        if d == 0: return s[i:k + 1]


def func(name, sig):
    i = s.find('function ' + name + '(' + sig); assert i >= 0, name; return block(i)


i = s.find('const ve={rise(){'); assert i >= 0
ve = block(i)
names = re.findall(r'[,{]([a-z]+)\(\)\{', ve)
out = ('const ye=()=>we.ctx.currentTime;\n' + func('a', 'e,t,n,a,s,i,o,l=.005)') + '\n' + func('s', 'e,t,n,a,s,i,o=1,l=.01,r)') + '\n'
       + ve.replace('const ve=', 'window.ve=', 1) + ';\n')
open(os.path.join(D, 'site_sfx.js'), 'w').write(out)
print(len(out), 'bytes ·', names)
