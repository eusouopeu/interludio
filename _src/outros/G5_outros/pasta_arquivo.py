"""Pasta de arquivo (versões superadas) de uma pasta do projeto (_docs/_instrucoes/1c_versoes.md).

Desde 15/12/2026 as versões superadas ficam fora do repositório, em
~/Codigos/analise-dados/arquivos-tcc-luderia/, no mesmo caminho da pasta de origem,
sem o "_" ou "." inicial de cada nome; a raiz de textos-tcc/ vai para textos-tcc/trabalho/.

    pasta_arquivo(ROOT / "dados-brutos" / "B2_avaliacoes")
    -> arquivos-tcc-luderia/dados-brutos/B2_avaliacoes
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ARQUIVO_RAIZ = ROOT.parent / "arquivos-tcc-luderia"


def pasta_arquivo(origem: Path) -> Path:
    partes = [p.lstrip("_.") for p in Path(origem).resolve().relative_to(ROOT).parts]
    if partes == ["textos-tcc"]:
        partes.append("trabalho")
    return ARQUIVO_RAIZ.joinpath(*partes)
