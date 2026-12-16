"""Liga o terminal e o mapa à busca real e ao backend da Mandy."""

from pathlib import Path

BACKEND = Path(__file__).with_name("mandy_backend")
ORIGIN = "https://nexora.goulart-fernando07.workers.dev"
ENDPOINT = "https://nexora-mandy-api.goulart-fernando07.workers.dev/api/mandy"


def apply(html: str) -> str:
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f"mandy_backend: ponto de inserção inválido: {old[:70]}")
        html = html.replace(old, new)

    market = (BACKEND / "market.mjs").read_text().replace("export ", "")
    once('const Pe={endpoint:"/api/mandy",timeout:12e3,history:4}',
         "const nxMandyMarket=(()=>{" + market + "\nreturn{lookupMarket}})();\n" +
         (BACKEND / "terminal.js").read_text() +
         f'\nconst Pe={{endpoint:location.origin==="{ORIGIN}"?"{ENDPOINT}":"/api/mandy",timeout:9e3,history:2}}')
    once('if(ke.test(e))return E.open?E.send(e):E.show(e),!0;',
         'if(ke.test(e)||nxMandyAssetQuery(e))return E.open?E.send(e):E.show(e),!0;')
    once('const c=!r&&nt(e);',
         'if(nxMandyLookup(e,(say,ctx)=>{if(E.open&&E.pend===t){E.nextCtx=ctx;m(say)}}))return;'
         'const c=!r&&nt(e);')
    # Remove the obsolete simulated address scan and Base assumption.
    start = html.index('if(r){const t=r[0].toLowerCase()', html.index('E.send=function'))
    end = html.index("_e()?(['<i>›</i> <b>query", start)
    html = html[:start] + html[end:]
    once('case"xtoken":{const a=n.d&&n.d.a,',
         'case"lookup":return nxMandyLookupLinks(n.results);case"xtoken":{const a=n.d&&n.d.a,')
    once('headers:{"content-type":"application/json"},signal:t.signal,body:JSON.stringify({q:e,ctx:',
         'headers:{"content-type":"text/plain;charset=UTF-8"},signal:t.signal,body:JSON.stringify({q:e,ctx:')
    once('nxSecAI(s);!function(e){', 
         'nxSecAI(s);if(typeof nxResearchModelWalletAction==="function"&&nxResearchModelWalletAction(e,s))return;!function(e){')
    once('case"voice_on":y(!0,!0)}m(t)}(s),M(e,s.say)',
         'case"voice_on":y(!0,!0)}m(t,!1)}(s),M(e,s.say)')
    # The readiness badge is informational. A visitor can ask before its probe resolves.
    once('!Be.ready||Ye(Fe(e))||!I.f', 'Ye(Fe(e))||!I.f')
    once("if(Be.ready&&!L.na&&/^I didn't catch that/", "if(/^I didn't catch that/")
    once('return(Be.ready&&!L.na?qe(t,"nexora"):De(t,"nexora","what is","o que e","about","sobre","how does","como funciona"))?',
         'return qe(t,"nexora")?')
    once('catch(t){S(!1),Oe.on&&(L.na=1,L(e),L.na=0)}finally',
         'catch(t){S(!1),Oe.on&&m(nxLookupText("As respostas livres estão indisponíveis agora. Posso abrir carteiras, comparar fichas ou mostrar o Roadmap.",'
         '"Free-form answers are unavailable right now. I can open wallets, compare profiles or show you the Roadmap."),!1)}finally')
    return html
