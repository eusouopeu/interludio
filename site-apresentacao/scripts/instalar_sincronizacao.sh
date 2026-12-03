#!/usr/bin/env bash
# Instala (ou remove, com --remover) o agente do macOS que roda sincronizar_downloads.sh sempre que muda
# um arquivo oferecido para baixar no site: o PDF do texto, as planilhas, os slides ou o white paper.
#
# O agente vigia as pastas do tcc-luderia (textos-tcc/, planilhas/, slides-video/ e white-paper/), que mudam
# quando um arquivo é criado, apagado ou salvo pelo Office, e os próprios arquivos, que mudam quando um script
# os regrava; de reserva, confere tudo a cada 15 minutos. Espera a gravação terminar e publica só o que mudou.
# Registro em ~/Library/Logs/interludio-downloads.log.
set -euo pipefail

ROTULO="com.pedro.interludio-downloads"
PLIST="$HOME/Library/LaunchAgents/$ROTULO.plist"
SCRIPT="$(cd "$(dirname "$0")" && pwd)/sincronizar_downloads.sh"
TCC="${TCC_LUDERIA_DIR:-$HOME/Codigos/analise-dados/tcc-luderia}"
LOG="$HOME/Library/Logs/interludio-downloads.log"

launchctl bootout "gui/$(id -u)/$ROTULO" 2>/dev/null || true
if [[ "${1:-}" == "--remover" ]]; then
  rm -f "$PLIST"
  echo "Agente $ROTULO removido."
  exit 0
fi

# O launchd não carrega o perfil do shell: o PATH leva as pastas de node, pnpm, python3 e git desta máquina.
CAMINHOS="$(for c in node pnpm python3 git; do dirname "$(command -v "$c")"; done | awk '!v[$0]++' | paste -sd: -):/usr/bin:/bin"

cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$ROTULO</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$SCRIPT</string></array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key><string>$CAMINHOS</string>
    <key>TCC_LUDERIA_DIR</key><string>$TCC</string>
    <key>SINCRONIZACAO_AUTOMATICA</key><string>1</string>
  </dict>
  <key>WatchPaths</key>
  <array>
    <string>$TCC/textos-tcc</string>
    <string>$TCC/textos-tcc/planilhas</string>
    <string>$TCC/textos-tcc/slides-video</string>
    <string>$TCC/textos-tcc/white-paper</string>
    <string>$TCC/textos-tcc/slides-video/slides-vfinal.pptx</string>
    <string>$TCC/textos-tcc/white-paper/white_paper_luderia.pdf</string>
    <string>$TCC/textos-tcc/planilhas/quadros_do_texto.xlsx</string>
    <string>$TCC/textos-tcc/planilhas/P9_financeiro.xlsx</string>
$(for f in "$TCC"/textos-tcc/planilhas/B[0-9]_dados_agregados*.xlsx; do echo "    <string>$f</string>"; done)
  </array>
  <key>StartInterval</key><integer>900</integer>
  <key>ThrottleInterval</key><integer>120</integer>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
</dict>
</plist>
PLIST

launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Agente $ROTULO instalado: vigia $TCC/textos-tcc. Registro em $LOG."
