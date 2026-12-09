"""Interpretação da busca: cada palavra digitada vira um Termo com a sua regra de comparação."""

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass

from .config import MAX_TERMOS
from .familias import FAMILIAS
from .grego import normalizar, tokenizar

SEPARADORES_DE_PALAVRAS = re.compile(r"[\s,;|]+")


@dataclass(frozen=True)
class Termo:
    """Uma palavra buscada e a regra que diz se um token do corpus conta como ela."""

    rotulo: str  # a palavra como aparece na tela (sem colchetes)
    interpretacao: str  # explicação mostrada ao usuário
    casa: Callable[[str, str], bool]  # (token original, token normalizado) -> bool


def _forma_ou_radical(familia: dict, normalizada: str) -> bool:
    return normalizada in familia.get("formas", ()) or any(
        normalizada.startswith(radical) for radical in familia.get("radicais", ())
    )


def achar_familia(normalizada: str) -> dict | None:
    """Família cadastrada em familias.py que contém a palavra (já normalizada), se houver."""
    return next((f for f in FAMILIAS if _forma_ou_radical(f, normalizada)), None)


def _termo_exato(rotulo: str, alvo: str) -> Termo:
    return Termo(rotulo, "forma exata", lambda _token, norm: norm == alvo)


def _termo_de_familia(rotulo: str, familia: dict) -> Termo:
    exatas = familia.get("exatas", ())  # formas COM acento, para separar homógrafos

    def casa(token: str, norm: str) -> bool:
        return _forma_ou_radical(familia, norm) or unicodedata.normalize("NFC", token).lower() in exatas

    return Termo(rotulo, f"variantes de «{familia['nome']}»", casa)


def _termo_radical(rotulo: str, alvo: str) -> Termo:
    radical = alvo[:-1] if alvo.endswith("σ") else alvo  # 'ἔρως' -> 'ερω'
    return Termo(
        rotulo,
        f"radical «{radical}» (qualquer palavra que comece assim)",
        lambda _token, norm: norm.startswith(radical),
    )


def montar_termos(busca: str, modo: str) -> list[Termo]:
    """Uma entrada por palavra digitada (separadas por espaço, vírgula, ; ou |).

    Colchetes de edição na busca são ignorados: Κ]υπρογέν[ηα vira Κυπρογένηα.
    Modos: 'exata', 'variantes' (famílias de familias.py) e 'radical' (início da palavra).
    No modo 'variantes', palavra sem família cadastrada cai no radical.
    """
    termos: list[Termo] = []
    vistos: set[str] = set()
    for palavra in SEPARADORES_DE_PALAVRAS.split(busca):
        rotulo = unicodedata.normalize("NFC", "".join(tokenizar(palavra)))
        alvo = normalizar(rotulo)
        if not alvo or alvo in vistos or len(termos) >= MAX_TERMOS:
            continue
        vistos.add(alvo)
        familia = achar_familia(alvo) if modo == "variantes" else None
        if modo == "exata":
            termos.append(_termo_exato(rotulo, alvo))
        elif familia:
            termos.append(_termo_de_familia(rotulo, familia))
        else:
            termos.append(_termo_radical(rotulo, alvo))
    return termos
