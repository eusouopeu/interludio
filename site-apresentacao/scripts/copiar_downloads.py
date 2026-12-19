"""Copia para public/downloads/ os arquivos que o site oferece para baixar e grava o índice deles.

Arquivos (sempre a versão mais atual, lida do projeto do TCC, `tcc-luderia`):
- Texto do trabalho: textos-tcc/TCC_luderia_v-entregue.pdf; sem ele, o TCC_luderia_v<n>.pdf de maior n.
- Planilhas agregadas dos blocos: textos-tcc/planilhas/B<n>_dados_agregados*.xlsx, menos as de FORA.
- Modelo financeiro: textos-tcc/planilhas/P9_financeiro.xlsx.
- Scripts de coleta: dois ZIPs montados aqui, só com arquivos versionados no git do projeto do TCC:
  scripts_coleta_python.zip (os .py de _src/pyScripts/*/1_collect/ e os módulos do projeto que eles importam)
  e webscripts_coleta_javascript.zip (os instaláveis do Tampermonkey e o script do ObservaSSA).

O índice vai para dois lugares: public/downloads/indice.json, que o site publicado lê ao abrir (assim a
sincronização automática troca os arquivos sem refazer o site), e src/conteudo/downloads.json, embutido no
build como reserva. Arquivo que não existe nesta máquina entra como indisponível e o botão fica desativado.

Roda sozinho antes do `pnpm dev` e do `pnpm build` (predev e prebuild) e no sincronizar_downloads.sh.
O projeto do TCC fica em ~/Codigos/analise-dados/tcc-luderia; outro lugar pela variável TCC_LUDERIA_DIR.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("TCC_LUDERIA_DIR", Path.home() / "Codigos" / "analise-dados" / "tcc-luderia"))
TEXTOS = ROOT / "textos-tcc"
PLANILHAS = TEXTOS / "planilhas"
DESTINO = APP / "public" / "downloads"
INDICE = APP / "src" / "conteudo" / "downloads.json"

LEIA_ME_PYTHON = """Scripts de coleta em Python do TCC "Dados em jogo".

1. Manter a estrutura de pastas: os scripts localizam os módulos auxiliares e os dados por ela.
2. Instalar as dependências: pip install -r requirements.txt
3. Rodar a partir desta pasta, por exemplo: python3 _src/pyScripts/B4_Financeiro/1_collect/B4c_bcb.py

O cabeçalho de cada script diz o que ele coleta e onde grava. Os que usam a API do Google Places ou a da
Ludopedia pedem chave própria num arquivo .env (GOOGLE_PLACES_API_KEY e LUDOPEDIA_ACCESS_TOKEN). Alguns leem
resultados de etapas anteriores, em dados-brutos/ ou dados-agregados/, que não estão neste arquivo.
Código completo: https://github.com/eusouopeu/interludio
"""

BLOCOS = {
    "B1_dados_agregados.xlsx": ("B1 · Concorrentes", "Estabelecimentos, cardápios, acervos e redes sociais"),
    "B2_dados_agregados.xlsx": ("B2 · Avaliações", "Análise de conteúdo das avaliações do Google Maps"),
    "B3_dados_agregados.xlsx": ("B3 · Contagem", "Ocupação, giro e NFC-e na São Jogue"),
    "B4_dados_agregados.xlsx": ("B4 · Bases públicas", "IBGE, Novo CAGED, FipeZap, Simples Nacional e BCB"),
    "B5_dados_agregados.xlsx": ("B5 · Aluguel e cotações", "Anúncios de aluguel, mobiliário e reforma"),
}

# Planilhas que o site não oferece: a versão resumida do B1 repete a completa.
FORA = {"B1_dados_agregados_resumido.xlsx"}


def versao(p: Path) -> float:
    """Número da versão do PDF; a versão entregue vem antes de qualquer v<n>."""
    if p.name.endswith("_v-entregue.pdf"):
        return float("inf")
    m = re.search(r"_v(\d+)\.pdf$", p.name)
    return int(m.group(1)) if m else -1


def item(origem: Path | None, rotulo: str, detalhe: str, formato: str) -> dict:
    if origem is None or not origem.is_file():
        return {"rotulo": rotulo, "detalhe": detalhe, "formato": formato, "arquivo": None, "tamanho": None}
    if origem.parent != DESTINO:
        shutil.copy2(origem, DESTINO / origem.name)
    return {
        "rotulo": rotulo,
        "detalhe": detalhe,
        "formato": formato,
        "arquivo": f"downloads/{origem.name}",
        "tamanho": origem.stat().st_size,
    }


def versionados(*caminhos: str) -> list[str]:
    """Arquivos do git do projeto do TCC, para nada ignorado (.env, brutos, logs) entrar nos ZIPs."""
    saida = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", *caminhos], capture_output=True, text=True, check=True)
    return sorted(c for c in saida.stdout.split("\0") if c and (ROOT / c).is_file())


def scripts_python() -> list[str]:
    """Scripts de 1_collect/ e, em cadeia, os módulos do projeto que eles importam."""
    todos = [c for c in versionados("_src/pyScripts", "_src/outros") if c.endswith(".py")]
    modulos = {Path(c).stem: c for c in todos}
    fila = [c for c in todos if "/1_collect/" in c]
    escolhidos = set(fila)
    while fila:
        for no in ast.walk(ast.parse((ROOT / fila.pop()).read_text(encoding="utf-8"))):
            nomes = [a.name for a in no.names] if isinstance(no, ast.Import) else [no.module or ""] if isinstance(no, ast.ImportFrom) else []
            for c in (modulos.get(n.split(".")[0]) for n in nomes):
                if c and c not in escolhidos:
                    escolhidos.add(c)
                    fila.append(c)
    return sorted(escolhidos)


def compactar(nome: str, arquivos: dict[str, bytes]) -> Path:
    """ZIP com data fixa: o mesmo conteúdo gera os mesmos bytes, e a sincronização só publica o que mudou."""
    destino = DESTINO / nome
    with zipfile.ZipFile(destino, "w") as z:
        for caminho, conteudo in sorted(arquivos.items()):
            info = zipfile.ZipInfo(f"{destino.stem}/{caminho}", (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, conteudo)
    return destino


def zips_de_scripts() -> list[dict]:
    py = scripts_python() if ROOT.is_dir() else []
    web = "_src/webScripts/"
    js = [c for c in versionados(web + "_instalaveis", web + "B4_bases_publicas") if c.endswith(".js")] if ROOT.is_dir() else []
    zip_py = zip_js = None
    if py:
        arquivos = {c: (ROOT / c).read_bytes() for c in [*py, "requirements.txt"]}
        zip_py = compactar("scripts_coleta_python.zip", {**arquivos, "LEIA-ME.txt": LEIA_ME_PYTHON.encode()})
    if js:
        zip_js = compactar("webscripts_coleta_javascript.zip", {c.removeprefix(web): (ROOT / c).read_bytes() for c in [*js, web + "README.md"]})
    return [
        item(zip_py, "Scripts de coleta", "Coletas em Python: APIs, bases públicas e páginas", "ZIP"),
        item(zip_js, "Webscripts de coleta", "Coletas no navegador em JavaScript, pelo Tampermonkey", "ZIP"),
    ]


def main() -> None:
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    DESTINO.mkdir(parents=True)

    pdf = max(TEXTOS.glob("TCC_luderia_v*.pdf"), key=versao, default=None)
    n = versao(pdf) if pdf else -1
    rotulo = "Versão entregue" if n == float("inf") else f"Versão mais atual (v{n})" if n >= 0 else "Versão mais atual"
    trabalho = [
        item(pdf, "Texto do TCC", rotulo, "PDF"),
    ]
    # Planilhas dos blocos: as conhecidas na ordem acima; outra B<n>_dados_agregados*.xlsx nova entra no fim.
    extras = sorted(p.name for p in PLANILHAS.glob("B[0-9]_dados_agregados*.xlsx") if p.name not in BLOCOS and p.name not in FORA)
    planilhas = [item(PLANILHAS / nome, r, d, "XLSX") for nome, (r, d) in BLOCOS.items()]
    planilhas += [item(PLANILHAS / nome, nome.removesuffix(".xlsx"), "Dados agregados", "XLSX") for nome in extras]
    planilhas += [
        item(PLANILHAS / "P9_financeiro.xlsx", "Modelo financeiro", "Premissas, DRE, fluxo de caixa e cenários", "XLSX"),
    ]

    scripts = zips_de_scripts()
    itens = trabalho + planilhas + scripts

    texto = json.dumps({"trabalho": trabalho, "planilhas": planilhas, "scripts": scripts}, ensure_ascii=False, indent=2) + "\n"
    INDICE.write_text(texto, encoding="utf-8")
    (DESTINO / "indice.json").write_text(texto, encoding="utf-8")
    faltam = [i["rotulo"] for i in itens if not i["arquivo"]]
    print(f"downloads: {len(itens) - len(faltam)} arquivos copiados para public/downloads/ (de {ROOT})")
    if faltam:
        print("indisponíveis nesta máquina:", ", ".join(faltam))


if __name__ == "__main__":
    main()
