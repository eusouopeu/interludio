"""Copia para public/downloads/ os arquivos que o site oferece para baixar e grava o índice deles.

Arquivos (sempre a versão mais atual, lida do projeto do TCC, `tcc-luderia`):
- Texto do trabalho: textos-tcc/TCC_luderia_v<n>.pdf de maior n.
- Slides: textos-tcc/slides-video/slides-vfinal.pptx.
- White paper: textos-tcc/white-paper/white_paper_luderia.pdf.
- Planilhas agregadas dos blocos: textos-tcc/planilhas/B<n>_dados_agregados*.xlsx.
- Quadros do texto: textos-tcc/planilhas/quadros_do_texto.xlsx.
- Modelo financeiro: textos-tcc/planilhas/P9_financeiro.xlsx.

O índice vai para dois lugares: public/downloads/indice.json, que o site publicado lê ao abrir (assim a
sincronização automática troca os arquivos sem refazer o site), e src/conteudo/downloads.json, embutido no
build como reserva. Arquivo que não existe nesta máquina entra como indisponível e o botão fica desativado.

Roda sozinho antes do `pnpm dev` e do `pnpm build` (predev e prebuild) e no sincronizar_downloads.sh.
O projeto do TCC fica em ~/Codigos/analise-dados/tcc-luderia; outro lugar pela variável TCC_LUDERIA_DIR.
"""
import json
import os
import re
import shutil
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("TCC_LUDERIA_DIR", Path.home() / "Codigos" / "analise-dados" / "tcc-luderia"))
TEXTOS = ROOT / "textos-tcc"
PLANILHAS = TEXTOS / "planilhas"
DESTINO = APP / "public" / "downloads"
INDICE = APP / "src" / "conteudo" / "downloads.json"

BLOCOS = {
    "B1_dados_agregados.xlsx": ("B1 · Concorrentes", "Estabelecimentos, cardápios, acervos e redes sociais"),
    "B1_dados_agregados_resumido.xlsx": ("B1 · Concorrentes (resumida)", "As abas principais do B1"),
    "B2_dados_agregados.xlsx": ("B2 · Avaliações", "Análise de conteúdo das avaliações do Google Maps"),
    "B3_dados_agregados.xlsx": ("B3 · Contagem", "Ocupação, giro e NFC-e na São Jogue"),
    "B4_dados_agregados.xlsx": ("B4 · Bases públicas", "IBGE, Novo CAGED, FipeZap, Simples Nacional e BCB"),
    "B5_dados_agregados.xlsx": ("B5 · Aluguel e cotações", "Anúncios de aluguel, mobiliário e reforma"),
}


def versao(p: Path) -> int:
    m = re.search(r"_v(\d+)\.pdf$", p.name)
    return int(m.group(1)) if m else -1


def item(origem: Path | None, rotulo: str, detalhe: str, formato: str) -> dict:
    if origem is None or not origem.is_file():
        return {"rotulo": rotulo, "detalhe": detalhe, "formato": formato, "arquivo": None, "tamanho": None}
    shutil.copy2(origem, DESTINO / origem.name)
    return {
        "rotulo": rotulo,
        "detalhe": detalhe,
        "formato": formato,
        "arquivo": f"downloads/{origem.name}",
        "tamanho": origem.stat().st_size,
    }


def main() -> None:
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    DESTINO.mkdir(parents=True)

    pdf = max(TEXTOS.glob("TCC_luderia_v*.pdf"), key=versao, default=None)
    n = versao(pdf) if pdf else None
    trabalho = [
        item(pdf, "Texto do TCC", f"Versão mais atual (v{n})" if n else "Versão mais atual", "PDF"),
        item(TEXTOS / "slides-video" / "slides-vfinal.pptx", "Slides da apresentação", "Deck da defesa", "PPTX"),
        item(TEXTOS / "white-paper" / "white_paper_luderia.pdf", "White paper", "O plano em 12 páginas", "PDF"),
    ]
    # Planilhas dos blocos: as conhecidas na ordem acima; outra B<n>_dados_agregados*.xlsx nova entra no fim.
    extras = sorted(p.name for p in PLANILHAS.glob("B[0-9]_dados_agregados*.xlsx") if p.name not in BLOCOS)
    planilhas = [item(PLANILHAS / nome, r, d, "XLSX") for nome, (r, d) in BLOCOS.items()]
    planilhas += [item(PLANILHAS / nome, nome.removesuffix(".xlsx"), "Dados agregados", "XLSX") for nome in extras]
    planilhas += [
        item(PLANILHAS / "quadros_do_texto.xlsx", "Quadros do texto", "Os quadros do trabalho em planilha", "XLSX"),
        item(PLANILHAS / "P9_financeiro.xlsx", "Modelo financeiro", "Premissas, DRE, fluxo de caixa e cenários", "XLSX"),
    ]

    texto = json.dumps({"trabalho": trabalho, "planilhas": planilhas}, ensure_ascii=False, indent=2) + "\n"
    INDICE.write_text(texto, encoding="utf-8")
    (DESTINO / "indice.json").write_text(texto, encoding="utf-8")
    faltam = [i["rotulo"] for i in trabalho + planilhas if not i["arquivo"]]
    print(f"downloads: {len(trabalho + planilhas) - len(faltam)} arquivos copiados para public/downloads/ (de {ROOT})")
    if faltam:
        print("indisponíveis nesta máquina:", ", ".join(faltam))


if __name__ == "__main__":
    main()
