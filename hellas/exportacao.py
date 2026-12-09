"""Exportação dos resultados em CSV (cada função monta uma planilha a partir da comparação)."""

import csv
import io
from collections.abc import Callable
from dataclasses import dataclass

from .comparacao import ROTULO_TODAS, Comparacao
from .corpus import Corpus

ROTULO_TODAS_SEM_REPETICAO = "(todas as palavras, sem repetição)"


@dataclass
class Planilha:
    arquivo: str
    cabecalho: list[str]
    linhas: list[list]

    def em_csv(self) -> bytes:
        """CSV em UTF-8 com BOM, para o Excel reconhecer os acentos."""
        saida = io.StringIO()
        escritor = csv.writer(saida)
        escritor.writerow(self.cabecalho)
        escritor.writerows(self.linhas)
        return saida.getvalue().encode("utf-8-sig")


def frequencias(d: Comparacao, _corpus: Corpus) -> Planilha:
    linhas = [
        [
            t.rotulo,
            t.interpretacao,
            a.nome,
            a.total,
            d.celulas[t.rotulo][a.nome].n,
            d.celulas[t.rotulo][a.nome].freq,
        ]
        for t in d.termos
        for a in d.autores
    ]
    linhas += [
        [ROTULO_TODAS_SEM_REPETICAO, "", a.nome, a.total, d.geral[a.nome].n, d.geral[a.nome].freq]
        for a in d.autores
    ]
    return Planilha(
        "hellas_q_frequencias.csv",
        [
            "Palavra buscada",
            "Interpretação",
            "Autor",
            "Palavras no corpus",
            "Ocorrências",
            "Freq. por 10 mil",
        ],
        linhas,
    )


def formas(d: Comparacao, _corpus: Corpus) -> Planilha:
    linhas = [[f.termo, f.forma, autor, n] for f in d.formas for autor, n in f.por_autor.items()]
    return Planilha(
        "hellas_q_formas.csv", ["Palavra buscada", "Forma encontrada", "Autor", "Ocorrências"], linhas
    )


def concordancias(d: Comparacao, _corpus: Corpus) -> Planilha:
    linhas = [
        [autor, c.termo, c.obra, c.esquerda, c.palavra, c.direita]
        for autor, resultado in d.resultados.items()
        for c in resultado.concordancias
    ]
    return Planilha(
        "hellas_q_concordancias.csv",
        [
            "Autor",
            "Palavra buscada",
            "Obra / passagem",
            "Contexto à esquerda",
            "Palavra",
            "Contexto à direita",
        ],
        linhas,
    )


def por_livro(d: Comparacao, _corpus: Corpus) -> Planilha:
    linhas = [
        [
            bloco.autor,
            linha.livro,
            linha.total,
            t.rotulo,
            linha.celulas[t.rotulo].n,
            linha.celulas[t.rotulo].freq,
        ]
        for bloco in d.livros
        for linha in bloco.linhas
        for t in d.termos
    ]
    return Planilha(
        "hellas_q_por_livro.csv",
        ["Autor", "Livro", "Palavras no livro", "Palavra buscada", "Ocorrências", "Freq. por 10 mil"],
        linhas,
    )


def estatistica(d: Comparacao, _corpus: Corpus) -> Planilha:
    linhas = [
        [
            e.termo, e.a, e.na, e.fa, e.b, e.nb, e.fb, e.maior,
            round(e.g2, 3), f"{e.p:.6f}", f"{e.p_ajust:.6f}", e.sinal,
            round(e.razao, 2), "sim" if e.esperado_baixo else "não",
        ]
        for e in d.estatistica
    ]  # fmt: skip
    return Planilha(
        "hellas_q_estatistica.csv",
        [
            "Palavra buscada", "Autor A", "Ocorr. A", "Freq. A (10 mil)", "Autor B", "Ocorr. B",
            "Freq. B (10 mil)", "Mais frequente em", "G2", "p", "p ajustado (Bonferroni)",
            "Significância", "Log ratio (A/B)", "Esperado < 5",
        ],
        linhas,
    )  # fmt: skip


def colocados(d: Comparacao, _corpus: Corpus) -> Planilha:
    linhas = [
        [autor, c.forma, c.co, c.no_corpus, round(c.g2, 2), round(c.assoc, 2)]
        for autor, bloco in d.colocados.items()
        for c in bloco.linhas
    ]
    return Planilha(
        "hellas_q_colocados.csv",
        ["Autor", "Palavra vizinha", "Vezes perto", "Vezes no corpus do autor", "G2", "Associação (log2)"],
        linhas,
    )


def sobre_o_corpus(_d: Comparacao, corpus: Corpus) -> Planilha:
    linhas = [
        [c.autor, o.obra, o.passagens, o.palavras, c.edicao, c.licenca]
        for c in corpus.resumo()
        for o in c.obras
    ]
    return Planilha(
        "hellas_q_corpus.csv", ["Autor", "Obra", "Passagens", "Palavras", "Edição / fonte", "Licença"], linhas
    )


# Nome usado na URL (/csv/<nome>) -> função que monta a planilha.
PLANILHAS: dict[str, Callable[[Comparacao, Corpus], Planilha]] = {
    "frequencias": frequencias,
    "formas": formas,
    "concordancias": concordancias,
    "livros": por_livro,
    "estatistica": estatistica,
    "colocados": colocados,
    "corpus": sobre_o_corpus,
}

__all__ = ["PLANILHAS", "Planilha", "ROTULO_TODAS"]
