#!/bin/bash
# Gera o que os curtas usam e não vai para o git (rodar uma vez por sessão, antes do 1º curta; se já existe, não refaz):
#   - os 13 efeitos sonoros reais do site: out/nexora-cinco/f5-filter/sfx/audio/sfx/NOME.f32 (13 MB, ~10 s)
#     a partir de site_sfx.js (copiado do index.html por extract_sfx.py), no mesmo master do site;
#   - os quadros da Mandy (pose present, busto): out/nexora-cinco/mandy/present/NNN.png (70 MB, ~1 min), só usados com fala,
#     a partir dos loops do site (data/mandy_loops.json → assets/mandy/).
# Uso: bash <pasta-da-skill>/scripts/preparar.sh [--sem-mandy]
set -e
SK="$(cd "$(dirname "$0")/.." && pwd)"; ROOT="$(bash "$SK/scripts/raiz.sh")"; NC="$ROOT/out/nexora-cinco"
FX="chime err hum metal pulse rev rise swell swoosh token wallet tick blip"
falta=""; for n in $FX; do [ -s "$NC/f5-filter/sfx/audio/sfx/$n.f32" ] || falta="$falta $n"; done
if [ -n "$falta" ]; then
  echo "efeitos do site:$falta"
  ( cd "$NC/f5-filter/sfx" && NODE_PATH="$(npm root -g)" node render_sfx.js $falta )
else echo "efeitos do site: os 13 já existem"; fi
if [ "$1" != "--sem-mandy" ]; then
  if [ -s "$NC/mandy/present/179.png" ]; then echo "quadros da Mandy: já existem"
  else echo "quadros da Mandy (present, busto)…"; ( cd "$NC/f5-filter" && python3 mandy_frames.py bust present ); fi
fi
echo "pronto: $NC"
