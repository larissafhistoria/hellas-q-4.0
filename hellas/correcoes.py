"""Correções de digitalização: trocas 'errado => certo' feitas sem mexer nos arquivos originais."""

import unicodedata
from pathlib import Path

Correcao = tuple[str, str]  # (errado, certo)


def ler_correcoes(pasta: Path) -> list[Correcao]:
    """Lê corpus/<autor>/correcoes.txt: uma correção por linha, no formato `errado => certo`.

    Linhas começando com # são comentários.
    """
    arquivo = pasta / "correcoes.txt"
    if not arquivo.exists():
        return []
    correcoes = []
    for linha in arquivo.read_text(encoding="utf-8-sig").splitlines():
        if "=>" not in linha or linha.lstrip().startswith("#"):
            continue
        errado, certo = (unicodedata.normalize("NFC", p.strip()) for p in linha.split("=>", 1))
        if errado:
            correcoes.append((errado, certo))
    return correcoes


def aplicar_correcoes(texto: str, correcoes: list[Correcao] | tuple = ()) -> str:
    """Aplica as trocas na ordem em que foram escritas."""
    if not correcoes:
        return texto
    texto = unicodedata.normalize("NFC", texto)
    for errado, certo in correcoes:
        texto = texto.replace(errado, certo)
    return texto
