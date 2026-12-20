"""Vercel Web Analytics: conta as visitas e as pessoas diferentes que abrem o site (20/12/2026, pedido do dono:
"coloca o analytics e publica", depois de perguntar quantas pessoas diferentes usaram o site).

O script vem da própria Vercel (/_vercel/insights/script.js), só existe quando o Web Analytics está ativado no painel
do projeto (aba Analytics) e não usa cookies. Antes disso o endereço dá 404 e nada é contado (o site não quebra).
Conta só daqui para frente: as visitas anteriores não ficaram registradas em lugar nenhum.

Chave 'analytics' em features.py.
"""

SNIPPET = (
    '<script id="nx-va">window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>'
    '<script defer src="/_vercel/insights/script.js"></script>'
)


def apply(s):
    if s.count('</head>') != 1:
        raise SystemExit('analytics: </head> não encontrado ou repetido')
    if 'id="nx-va"' in s:
        raise SystemExit('analytics: script já está no site')
    return s.replace('</head>', SNIPPET + '</head>', 1)
