#!/usr/bin/env bash
# Publica o deck ao vivo (textos-tcc/slides-video/ao-vivo/navegador/) no repositório público "dados-em-jogo",
# servido pelo GitHub Pages em https://eusouopeu.github.io/dados-em-jogo/
#
# O apresentar.html vira index.html e abre direto no modo ao vivo (sem precisar de ?vivo), com as camadas
# em WebP sem perda. Só vão as camadas que o linha.js usa e as fontes; notas e roteiro não são publicados.
#
# Uso: publicar_apresentacao.sh [--sem-push]
set -euo pipefail

ORIGEM="$(cd "$(dirname "$0")/../../.." && pwd)/textos-tcc/slides-video/ao-vivo/navegador"
DESTINO="${APRESENTACAO_DIR:-$HOME/Codigos/web/sites/dados-em-jogo}"
[[ -d "$DESTINO/.git" ]] || { echo "Repositório dados-em-jogo não encontrado em $DESTINO" >&2; exit 1; }

python3 - "$ORIGEM" "$DESTINO" <<'PY'
import hashlib, re, shutil, sys
from pathlib import Path
from PIL import Image
o, d = map(Path, sys.argv[1:])
h = (o / "apresentar.html").read_text()
def troca(a, b):
    global h
    assert h.count(a) == 1, f"trecho não encontrado uma única vez no apresentar.html: {a}"
    h = h.replace(a, b)
troca("<title>Dados em jogo · vídeo da apresentação animado</title>",
      '<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Dados em jogo · apresentação</title>')
troca('if (q.has("vivo")) aoVivo();', 'if (!q.has("t") && !q.has("play")) aoVivo();')
linha = (o / "linha.js").read_text()
usadas = set(re.findall(r'"(s\d+[^"/]*\.png)"', linha))
for p, nomes in (("camadas", usadas), ("fontes", {"Rubik-Bold.ttf", "Poppins-Bold.ttf"})):
    shutil.rmtree(d / p, ignore_errors=True); (d / p).mkdir()
    for n in nomes:
        if p == "fontes": shutil.copy2(o / p / n, d / p)
        else: Image.open(o / p / n).save(d / p / n.replace(".png", ".webp"), lossless=True, method=6, exact=True)
linha = re.sub(r'"(s\d+[^"/]*)\.png"', r'"\1.webp"', linha)
(d / "linha.js").write_text(linha)
# a versão no endereço do linha.js evita que o navegador misture a página nova com a lista antiga em cache
troca('src="linha.js"', f'src="linha.js?v={hashlib.md5(linha.encode()).hexdigest()[:8]}"')
(d / "index.html").write_text(h)
(d / ".nojekyll").touch()
print(len(usadas), "camadas copiadas")
PY

cd "$DESTINO"
git add -A
if git diff --cached --quiet; then echo "dados-em-jogo já está em dia."; exit 0; fi
git diff --cached --stat | tail -1
[[ "${1:-}" == "--sem-push" ]] && { git reset -q; echo "Pasta atualizada sem commit (--sem-push)."; exit 0; }
git commit -qm "Atualiza os slides da apresentação"
git push -q -u origin main
echo "Publicado: https://eusouopeu.github.io/dados-em-jogo/"
