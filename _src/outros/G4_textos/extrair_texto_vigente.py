"""Extrai o texto do .docx em vigor para textos-tcc/TCC_vigente.md.

O arquivo gerado é a referência pesquisável do texto (grep -n), na ordem do
documento: títulos com #, parágrafos e tabelas em linhas "| a | b |". Não é
fonte: em divergência vale o .docx. Rodar de novo sempre que o .docx mudar.

Uso: python3 _src/outros/G4_textos/extrair_texto_vigente.py [caminho.docx]
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

RAIZ = Path(__file__).resolve().parents[3]
PASTA = RAIZ / "textos-tcc"
SAIDA = PASTA / "TCC_vigente.md"


def docx_em_vigor() -> Path:
    """O TCC_luderia_v<n>*.docx de maior número fora de _arquivo/."""
    candidatos = []
    for arq in PASTA.glob("TCC_luderia_v*.docx"):
        m = re.match(r"TCC_luderia_v(\d+)", arq.name)
        if m and not arq.name.startswith("~$"):
            candidatos.append((int(m.group(1)), arq.stat().st_mtime, arq))
    if not candidatos:
        sys.exit("Nenhum TCC_luderia_v<n>.docx em textos-tcc/")
    return max(candidatos)[2]


def nivel_titulo(par: Paragraph) -> int:
    nome = (par.style.name or "") if par.style is not None else ""
    m = re.search(r"(Heading|Título|Titulo)\s*(\d)", nome)
    return int(m.group(2)) if m else 0


def limpar(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


def main() -> None:
    origem = Path(sys.argv[1]) if len(sys.argv) > 1 else docx_em_vigor()
    doc = Document(str(origem))
    linhas = [
        f"<!-- Gerado de {origem.name} por extrair_texto_vigente.py. "
        "Não editar: em divergência vale o .docx. -->",
        "",
    ]
    for bloco in doc.element.body.iterchildren():
        tag = bloco.tag.rsplit("}", 1)[-1]
        if tag == "p":
            par = Paragraph(bloco, doc)
            texto = limpar(par.text)
            if not texto:
                continue
            nivel = nivel_titulo(par)
            linhas.append(f"{'#' * nivel} {texto}" if nivel else texto)
            linhas.append("")
        elif tag == "tbl":
            for linha in Table(bloco, doc).rows:
                celulas, anterior = [], None
                for celula in linha.cells:
                    # células mescladas repetem o mesmo objeto
                    if celula._tc is anterior:
                        continue
                    anterior = celula._tc
                    celulas.append(limpar(celula.text).replace("|", "/"))
                linhas.append("| " + " | ".join(celulas) + " |")
            linhas.append("")
    SAIDA.write_text("\n".join(linhas), encoding="utf-8")
    print(f"{SAIDA.relative_to(RAIZ)}: {len(linhas)} linhas, de {origem.name}")


if __name__ == "__main__":
    main()
