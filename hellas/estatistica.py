"""Medidas estatísticas: log-verossimilhança entre autores (G²), significância e colocados."""

import math
from collections import Counter
from dataclasses import dataclass
from typing import NamedTuple

from .config import COLOCADO_MIN_OCORRENCIAS, MAX_COLOCADOS
from .funcionais import FUNCIONAIS

ESPERADO_MINIMO = 5  # abaixo disso a aproximação do qui-quadrado é pouco confiável


class ResultadoLR(NamedTuple):
    g2: float
    p: float
    razao: float  # log2 da razão entre as duas frequências
    esperado_baixo: bool


def log_verossimilhanca(a: int, total_a: int, b: int, total_b: int) -> ResultadoLR:
    """Teste de razão de verossimilhança (G², Dunning) para a mesma palavra em dois corpora.

    a ocorrências em total_a palavras x b ocorrências em total_b palavras.
    Compara com o qui-quadrado de 1 grau de liberdade: p = erfc(sqrt(G²/2)).
    """
    soma, total = a + b, total_a + total_b
    esperado_a, esperado_b = total_a * soma / total, total_b * soma / total
    g2 = 2 * ((a * math.log(a / esperado_a) if a else 0) + (b * math.log(b / esperado_b) if b else 0))
    p = math.erfc(math.sqrt(max(g2, 0) / 2))
    razao = math.log2(((a or 0.5) / total_a) / ((b or 0.5) / total_b))  # 'log ratio' (0 -> 0,5)
    return ResultadoLR(g2, p, razao, min(esperado_a, esperado_b) < ESPERADO_MINIMO)


def sinal_de_significancia(p_ajustado: float) -> str:
    """***, ** ou * conforme o p ajustado; 'ns' = não significativo."""
    if p_ajustado < 0.001:
        return "***"
    if p_ajustado < 0.01:
        return "**"
    if p_ajustado < 0.05:
        return "*"
    return "ns"


# ---------------------------------------------------------------- colocados
@dataclass
class Colocado:
    forma: str
    co: int  # vezes que aparece perto das palavras buscadas
    no_corpus: int  # vezes que aparece no corpus do autor
    g2: float
    assoc: float  # log2 da razão entre a frequência perto e a geral


@dataclass
class Colocados:
    linhas: list[Colocado]
    n_janela: int  # palavras de contexto (fora das buscadas)
    n_nos: int  # ocorrências das palavras buscadas


class Vizinhanca(NamedTuple):
    """Uma passagem vista pela busca: palavras normalizadas, posições-vizinhas e posições-alvo."""

    normalizadas: list[str]
    contexto: set[int]
    alvos: set[int]


def _g2_de_tabela(a: int, b: int, c: int, d: int) -> float:
    """G² de uma tabela 2x2: (a, b) = perto/longe da palavra buscada; (c, d) = o mesmo no resto."""
    n = a + b + c + d
    esperados = (
        (a + b) * (a + c) / n,
        (a + b) * (b + d) / n,
        (c + d) * (a + c) / n,
        (c + d) * (b + d) / n,
    )
    return 2 * sum(o * math.log(o / e) for o, e in zip((a, b, c, d), esperados, strict=True) if o and e)


def calcular_colocados(
    vizinhancas: list[Vizinhanca],
    superficies: dict[str, Counter],
    frequencia_no_corpus: Counter,
    total: int,
    funcionais: bool = False,
) -> Colocados:
    """Palavras que aparecem perto das palavras buscadas, com associação (G²) ao resto do autor.

    Só entram vizinhas mais frequentes perto do que no resto do texto e com pelo menos
    COLOCADO_MIN_OCORRENCIAS ocorrências; palavras gramaticais só se `funcionais` for True.
    """
    perto: Counter = Counter()
    n_janela = n_nos = 0
    for normalizadas, contexto, alvos in vizinhancas:
        n_nos += len(alvos)
        n_janela += len(contexto)
        for posicao in contexto:
            perto[normalizadas[posicao]] += 1
    fora_dos_alvos = total - n_nos
    linhas = []
    for palavra, a in perto.items():
        if a < COLOCADO_MIN_OCORRENCIAS or (not funcionais and palavra in FUNCIONAIS):
            continue
        b = n_janela - a  # outras palavras perto
        c = frequencia_no_corpus[palavra] - a  # esta palavra, longe
        d = fora_dos_alvos - n_janela - c  # outras palavras, longe
        if min(b, c, d) < 0:
            continue
        taxa_perto = a / (a + b)
        taxa_longe = c / (c + d) if c + d else 0
        if taxa_perto <= taxa_longe:
            continue  # só associação positiva
        n = a + b + c + d
        linhas.append(
            Colocado(
                forma=superficies[palavra].most_common(1)[0][0],
                co=a,
                no_corpus=frequencia_no_corpus[palavra],
                g2=_g2_de_tabela(a, b, c, d),
                assoc=math.log2(taxa_perto / ((a + c) / n)),
            )
        )
    linhas.sort(key=lambda x: -x.g2)
    return Colocados(linhas[:MAX_COLOCADOS], n_janela, n_nos)
