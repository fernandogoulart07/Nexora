#!/bin/sh
# Gera assets/ak/ (AppKit da Reown para o CONNECT WALLET, Fase W). Rodar da raiz do repositório:
#   sh scripts/appkit/build.sh
# Versões fixas em scripts/appkit/package.json. Depois rodar o build do site (wallet_gate.py acha o ak-<hash>.js sozinho).
set -e
cd scripts/appkit
npm ci --no-audit --no-fund >/dev/null
rm -rf ../../assets/ak
npx esbuild entry.js --bundle --minify --format=esm --splitting --target=es2020 --outdir=../../assets/ak \
  --entry-names=ak-[hash] --chunk-names=c-[hash] --legal-comments=none --log-level=warning
echo "ok: $(ls ../../assets/ak | wc -l) arquivos em assets/ak"
