"""Passagem: um trecho de texto já separado em palavras."""

from dataclasses import dataclass, field

from .correcoes import Correcao, aplicar_correcoes
from .grego import suspeitos, tokenizar


@dataclass
class Passagem:
    """Um poema, fragmento ou capítulo. O contexto de uma busca nunca atravessa passagens."""

    obra: str
    tokens: list[str]
    genero: str = ""
    suspeitos: list[str] = field(default_factory=list)  # palavras com possível erro de digitação
    titulo: str | None = None  # título da obra (só textos lidos de XML)
    refs: list[str] = field(default_factory=list)  # referência exata de cada token (XML)
    livros: list[str] = field(default_factory=list)  # livro de cada token (XML)


def criar_passagem(
    obra: str, texto: str, genero: str = "", correcoes: list[Correcao] | tuple = ()
) -> Passagem:
    """Aplica as correções, separa o texto em palavras e anota as palavras suspeitas."""
    texto = aplicar_correcoes(texto, correcoes)
    return Passagem(obra=obra, genero=genero, tokens=tokenizar(texto), suspeitos=suspeitos(texto))
