"""Análise de um autor: contagem das palavras buscadas, concordâncias, colocados e distribuição."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field

from .busca import Termo
from .estatistica import Colocados, Vizinhanca, calcular_colocados
from .grego import forma_de_exibicao, normalizar
from .passagem import Passagem


@dataclass
class Concordancia:
    """Uma ocorrência com o contexto de cada lado (KWIC)."""

    termo: str  # palavra(s) buscada(s) que casaram
    obra: str  # obra ou referência exata (ex.: 'Efesíacas 1.2.3')
    esquerda: str
    palavra: str
    direita: str


@dataclass
class DistribuicaoPorLivro:
    """Contagens por livro (vazias para textos sem livros, como os poemas)."""

    livros: list[str] = field(default_factory=list)  # em ordem numérica
    total: dict[str, int] = field(default_factory=dict)  # palavras de cada livro
    termo: dict[tuple[str, str], int] = field(default_factory=dict)  # (palavra buscada, livro)
    geral: dict[str, int] = field(default_factory=dict)  # todas as buscadas, sem repetição


@dataclass
class ResultadoAutor:
    total: int  # palavras do corpus do autor
    achados: int  # ocorrências (cada palavra do texto conta uma vez, mesmo casando com várias)
    por_termo: dict[str, int]
    formas: dict[tuple[str, str], int]  # (palavra buscada, forma encontrada) -> ocorrências
    concordancias: list[Concordancia]
    colocados: Colocados
    por_livro: DistribuicaoPorLivro


def ordenar_livros(livros) -> list[str]:
    """Livros numéricos em ordem crescente; os demais ('-', '?') depois, em ordem alfabética."""

    def chave(livro):
        eh_numero = str(livro).isdigit()
        return (not eh_numero, int(livro) if eh_numero else 0, str(livro))

    return sorted(livros, key=chave)


def _janela_de_contexto(alvos: set[int], n_tokens: int, janela: int) -> set[int]:
    """Posições até `janela` palavras de cada lado dos alvos, sem os próprios alvos."""
    contexto: set[int] = set()
    for posicao in alvos:
        contexto.update(range(max(0, posicao - janela), min(n_tokens, posicao + janela + 1)))
    contexto -= alvos
    return contexto


class _Acumulador:
    """Vai somando as contagens passagem a passagem."""

    def __init__(self, termos: list[Termo], janela: int):
        self.termos = termos
        self.janela = janela
        self.total = 0
        self.achados = 0
        self.por_termo = {t.rotulo: 0 for t in termos}
        self.formas: Counter = Counter()
        self.concordancias: list[Concordancia] = []
        self.livro_total: Counter = Counter()
        self.livro_termo: Counter = Counter()
        self.livro_geral: Counter = Counter()
        self.frequencia_no_corpus: Counter = Counter()
        self.superficies: defaultdict = defaultdict(Counter)
        self.vizinhancas: list[Vizinhanca] = []

    def adicionar(self, passagem: Passagem) -> None:
        tokens = passagem.tokens
        normalizadas = [normalizar(t) for t in tokens]
        self.total += len(tokens)
        alvos: set[int] = set()
        for posicao, (token, norma) in enumerate(zip(tokens, normalizadas, strict=True)):
            self.frequencia_no_corpus[norma] += 1
            self.superficies[norma][forma_de_exibicao(token)] += 1
            if passagem.livros:
                self.livro_total[passagem.livros[posicao]] += 1
            casaram = [t.rotulo for t in self.termos if t.casa(token, norma)]
            if casaram:
                alvos.add(posicao)
                self._registrar_ocorrencia(passagem, posicao, casaram)
        contexto = _janela_de_contexto(alvos, len(tokens), self.janela)
        self.vizinhancas.append(Vizinhanca(normalizadas, contexto, alvos))

    def _registrar_ocorrencia(self, passagem: Passagem, posicao: int, casaram: list[str]) -> None:
        tokens = passagem.tokens
        forma = forma_de_exibicao(tokens[posicao])
        livro = passagem.livros[posicao] if passagem.livros else None
        self.achados += 1
        for rotulo in casaram:
            self.por_termo[rotulo] += 1
            self.formas[(rotulo, forma)] += 1
            if livro is not None:
                self.livro_termo[(rotulo, livro)] += 1
        if livro is not None:
            self.livro_geral[livro] += 1
        self.concordancias.append(
            Concordancia(
                termo=", ".join(casaram),
                obra=passagem.refs[posicao] if passagem.refs else passagem.obra,
                esquerda=" ".join(tokens[max(0, posicao - self.janela) : posicao]),
                palavra=tokens[posicao],
                direita=" ".join(tokens[posicao + 1 : posicao + 1 + self.janela]),
            )
        )

    def resultado(self, funcionais: bool) -> ResultadoAutor:
        colocados = calcular_colocados(
            self.vizinhancas, self.superficies, self.frequencia_no_corpus, self.total, funcionais
        )
        return ResultadoAutor(
            total=self.total,
            achados=self.achados,
            por_termo=self.por_termo,
            formas=dict(self.formas),
            concordancias=self.concordancias,
            colocados=colocados,
            por_livro=DistribuicaoPorLivro(
                livros=ordenar_livros(self.livro_total),
                total=dict(self.livro_total),
                termo=dict(self.livro_termo),
                geral=dict(self.livro_geral),
            ),
        )


def analisar(
    passagens: list[Passagem], termos: list[Termo], janela: int, funcionais: bool = False
) -> ResultadoAutor:
    """Conta as ocorrências de cada palavra buscada e monta concordâncias e colocados.

    O contexto nunca atravessa o limite de uma passagem. Uma palavra do texto que casa com mais
    de um termo conta em cada um deles, mas só uma vez em `achados`.
    """
    acumulador = _Acumulador(termos, janela)
    for passagem in passagens:
        acumulador.adicionar(passagem)
    return acumulador.resultado(funcionais)
