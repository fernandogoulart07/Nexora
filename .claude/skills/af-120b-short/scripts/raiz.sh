#!/bin/bash
# Acha a pasta do repositório da NEXORA (a que tem out/nexora-cinco/common/lib.js) e imprime o caminho.
# Procura nesta ordem: NEXORA_ROOT, o git da pasta da skill (cópia do repositório), o git da pasta atual e a pasta atual.
# Assim a skill funciona tanto em .claude/skills/ do repositório quanto instalada pela conta do Claude (fora do repositório).
SK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
for d in "${NEXORA_ROOT:-}" "$(git -C "$SK" rev-parse --show-toplevel 2>/dev/null)" "$(git rev-parse --show-toplevel 2>/dev/null)" "$PWD"; do
  [ -n "$d" ] && [ -f "$d/out/nexora-cinco/common/lib.js" ] && { echo "$d"; exit 0; }
done
echo "não achei o repositório da NEXORA (out/nexora-cinco/common/lib.js): rode de dentro dele ou defina NEXORA_ROOT" >&2
exit 1
