#!/usr/bin/env bash
# Sincroniza os arquivos para baixar do site com o projeto do TCC (tcc-luderia).
#
# Copia a versão mais atual de cada arquivo (scripts/copiar_downloads.py) e, se algo mudou desde o último
# envio, publica só a pasta downloads/ da branch gh-pages; o resto do site publicado fica como está, e o site
# lê o índice novo (downloads/indice.json) ao abrir.
#
# Roda sozinho pelo agente com.pedro.interludio-downloads (launchd) quando um dos arquivos muda;
# instalar ou remover o agente: scripts/instalar_sincronizacao.sh [--remover]. Também pode rodar à mão.
#   --forcar  publica mesmo sem mudança
set -euo pipefail

SITE="$(cd "$(dirname "$0")/.." && pwd)"
ESTADO="$HOME/Library/Caches/interludio-downloads.sha"
TRAVA="${TMPDIR:-/tmp}/interludio-downloads.trava"
FORCAR=0
[[ "${1:-}" == "--forcar" ]] && FORCAR=1

# Uma execução por vez: o launchd pode disparar de novo enquanto o envio anterior não terminou.
mkdir "$TRAVA" 2>/dev/null || { echo "$(date '+%F %T') já há uma sincronização em andamento"; exit 0; }
trap 'rmdir "$TRAVA"' EXIT

# Quem salva no Word, no Excel ou no PowerPoint grava o arquivo em etapas: espera a gravação terminar.
[[ -n "${SINCRONIZACAO_AUTOMATICA:-}" ]] && sleep 60

cd "$SITE"
python3 scripts/copiar_downloads.py
ATUAL="$(cd public/downloads && find . -type f -print0 | sort -z | xargs -0 shasum | shasum | cut -d' ' -f1)"
if (( ! FORCAR )) && [[ -f "$ESTADO" && "$(cat "$ESTADO")" == "$ATUAL" ]]; then
  echo "$(date '+%F %T') downloads já em dia"
  exit 0
fi

pnpm exec gh-pages -d public/downloads -e downloads -m "Downloads: arquivos mais atuais do TCC ($(date '+%d/%m/%Y %H:%M'))"
echo "$ATUAL" > "$ESTADO"
echo "$(date '+%F %T') downloads publicados"
