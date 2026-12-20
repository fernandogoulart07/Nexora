#!/bin/bash
# Liga o servidor local da gravação (porta 8161, servindo out/nexora-cinco) se ainda não estiver de pé.
# O render.js abre http://localhost:8161/PASTA/film.html. Rodar de novo é seguro: se já estiver no ar, não faz nada.
ROOT="$(bash "$(dirname "$0")/raiz.sh")" || exit 1; NC="$ROOT/out/nexora-cinco"
up() { [ "$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8161/common/lib.js)" = 200 ]; }
if up; then echo "servidor já está no ar (porta 8161)"; exit 0; fi
( cd "$NC" && exec setsid nohup python3 -m http.server 8161 ) > /dev/null 2>&1 < /dev/null &   # nada fica preso à saída de quem chamou
for i in 1 2 3 4 5 6 7 8 9 10; do sleep .5; up && { echo "servidor no ar (porta 8161, $NC)"; exit 0; }; done
echo "o servidor não subiu"; exit 1
