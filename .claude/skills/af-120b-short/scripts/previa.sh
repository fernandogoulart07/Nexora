#!/bin/bash
# Prévias de um curta: apaga as antigas, grava os quadros pedidos e monta as folhas de contato para olhar com o Read.
# Uso: bash .claude/skills/af-120b-short/scripts/previa.sh wNN-nome 0.5,1.6,2.95,3.3,…   (precisa do servidor: servidor.sh)
set -e
SK="$(cd "$(dirname "$0")/.." && pwd)"; ROOT="$(git -C "$SK" rev-parse --show-toplevel)"; NC="$ROOT/out/nexora-cinco"
F="$1"; TS="$2"; [ -z "$TS" ] && { echo "uso: previa.sh wNN-nome t1,t2,…"; exit 1; }
bash "$SK/scripts/servidor.sh" > /dev/null
cd "$NC" && rm -rf "$F/prev" && NODE_PATH=$(npm root -g) node common/render.js "$F" preview "$TS"
python3 "$SK/scripts/folha.py" "$NC/$F/prev"
