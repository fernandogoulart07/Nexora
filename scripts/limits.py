"""Limite de perguntas do terminal da Mandy (provisório: 100 por hora para todos).

Trocar a chave do contador (nx_q1 -> nx_q2) zera a contagem de quem já usou o site.
"""


def apply(s):
    for a, b in [('ye={free:10,premium:100}', 'ye={free:100,premium:100}'),
                 ('FREE · 10/10 LEFT THIS HOUR', 'FREE · 100/100 LEFT THIS HOUR')]:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    n = s.count('"nx_q1"')
    assert n >= 1
    return s.replace('"nx_q1"', '"nx_q2"')
