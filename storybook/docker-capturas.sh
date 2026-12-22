#!/bin/sh
# Ejecuta las capturas dentro de la imagen oficial de Playwright (Linux), la misma que usa el CI.
# Uso: npm run capturas:docker (compara) | npm run capturas:actualizar (reescribe las de referencia).
# Requiere Docker y storybook-static/ ya construido (npm run build-storybook).
set -eu
IMAGEN="mcr.microsoft.com/playwright:v1.66.1-noble"
cd "$(dirname "$0")"
docker run --rm --ipc=host \
  -v "$PWD:/trabajo" -v diseno-asturias-node-modules:/trabajo/node_modules \
  -w /trabajo -e CI=1 "$IMAGEN" \
  sh -c 'npm ci --ignore-scripts --no-audit --no-fund && npx playwright test "$@"' sh "$@"
