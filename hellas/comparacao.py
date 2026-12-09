"""Comparação entre autores: junta a análise de cada autor nas tabelas e testes da tela."""

from dataclasses import dataclass, field

from .analise import Concordancia, ResultadoAutor, analisar
from .busca import Termo, montar_termos
from .config import AMOSTRA_MINIMA, BASE_FREQUENCIA, LIMITE_CONCORDANCIAS
from .corpus import Corpus
from .estatistica import Colocados, log_verossimilhanca, sinal_de_significancia

ROTULO_TODAS = "(todas as palavras)"


# ---------------------------------------------------------------- pedido do usuário
@dataclass(frozen=True)
class Consulta:
    """O que o usuário pediu: palavras, autores e opções."""

    busca: str
    autores: list[str]
    modo: str
    janela: int
    funcionais: bool = False


# ---------------------------------------------------------------- resultado
@dataclass
class AutorComparado:
    nome: str
    total: int  # palavras do corpus do autor
    pequena: bool  # amostra pequena: sem cor no mapa de calor e fora dos testes


@dataclass
class Celula:
    """Contagem e frequência de uma palavra em um autor (ou livro)."""

    n: int
    freq: float  # por 10 mil palavras
    calor: float | None = None  # 0 a 1 (proporção do maior valor da linha); None = sem cor
    estilo: str = ""  # CSS da célula do mapa de calor


@dataclass
class FormaEncontrada:
    termo: str
    forma: str
    por_autor: dict[str, int]

    @property
    def total(self) -> int:
        return sum(self.por_autor.values())


@dataclass
class ConcordanciasDoAutor:
    total: int
    linhas: list[Concordancia]  # no máximo LIMITE_CONCORDANCIAS


@dataclass
class LinhaDeLivro:
    livro: str
    total: int  # palavras do livro
    celulas: dict[str, Celula]  # por palavra buscada
    geral: Celula


@dataclass
class BlocoDeLivros:
    autor: str
    linhas: list[LinhaDeLivro]


@dataclass
class TesteEstatistico:
    """Teste G² de uma palavra entre dois autores."""

    termo: str
    a: str
    b: str
    na: int
    nb: int
    fa: float
    fb: float
    maior: str  # autor em que a palavra é mais frequente
    g2: float
    p: float
    razao: float
    esperado_baixo: bool
    p_ajust: float  # p com correção de Bonferroni
    sinal: str


@dataclass
class Comparacao:
    """Tudo o que a tela mostra para uma consulta."""

    termos: list[Termo]
    autores: list[AutorComparado]
    celulas: dict[str, dict[str, Celula]]  # [palavra buscada][autor]
    geral: dict[str, Celula]  # todas as palavras buscadas, sem repetição
    formas: list[FormaEncontrada]
    concordancias: dict[str, ConcordanciasDoAutor]
    livros: list[BlocoDeLivros]
    estatistica: list[TesteEstatistico]
    aptos: list[str]  # autores com amostra suficiente para os testes
    colocados: dict[str, Colocados]
    funcionais: bool
    resultados: dict[str, ResultadoAutor]
    avisos: list[str] = field(default_factory=list)

    @property
    def n_testes(self) -> int:
        return len(self.estatistica)

    @property
    def sem_termos(self) -> bool:
        return not self.termos

    @property
    def sem_corpus(self) -> bool:
        return sum(a.total for a in self.autores) == 0

    def dados_para_grafico(self) -> dict:
        """Dados no formato que o JavaScript usa para desenhar os gráficos."""

        def simples(celula: Celula) -> dict:
            return {"n": celula.n, "freq": celula.freq}

        return {
            "autores": [{"nome": a.nome, "total": a.total, "pequena": a.pequena} for a in self.autores],
            "termos": [{"rotulo": t.rotulo, "interpretacao": t.interpretacao} for t in self.termos],
            "celulas": {
                rotulo: {autor: simples(c) for autor, c in por_autor.items()}
                for rotulo, por_autor in self.celulas.items()
            },
            "livros": {
                bloco.autor: {
                    "livros": [linha.livro for linha in bloco.linhas],
                    "celulas": {
                        t.rotulo: [simples(linha.celulas[t.rotulo]) for linha in bloco.linhas]
                        for t in self.termos
                    },
                }
                for bloco in self.livros
            },
        }


# ---------------------------------------------------------------- células
def frequencia(n: int, total: int) -> float:
    """Ocorrências por 10 mil palavras."""
    return round(n / total * BASE_FREQUENCIA, 2) if total else 0.0


def estilo_calor(calor: float | None) -> str:
    """Cor de fundo da célula do mapa de calor (vazio = sem cor, amostra pequena)."""
    if calor is None:
        return ""
    texto = "#FFFFFF" if calor > 0.55 else "#0B2A5B"
    return f"background: rgba(29,95,209,{0.08 + 0.72 * calor:.2f}); color: {texto}"


def montar_linha(contagens: dict[str, int], autores: list[AutorComparado]) -> dict[str, Celula]:
    """Células de uma linha da tabela, uma por autor, com cor proporcional ao maior valor.

    Autores de amostra pequena ficam sem cor e não entram no cálculo do maior valor.
    """
    celulas = {a.nome: Celula(contagens[a.nome], frequencia(contagens[a.nome], a.total)) for a in autores}
    maior = max((celulas[a.nome].freq for a in autores if not a.pequena), default=0)
    for autor in autores:
        celula = celulas[autor.nome]
        if not autor.pequena:
            celula.calor = celula.freq / maior if maior else 0
        celula.estilo = estilo_calor(celula.calor)
    return celulas


def _celula_simples(n: int, total: int) -> Celula:
    return Celula(n, frequencia(n, total))


# ---------------------------------------------------------------- blocos da comparação
def _agregar_formas(resultados: dict[str, ResultadoAutor], termos: list[Termo]) -> list[FormaEncontrada]:
    """Formas atestadas, da palavra buscada mais à esquerda para a direita, das mais comuns às raras."""
    por_forma: dict[tuple[str, str], dict[str, int]] = {}
    for autor, resultado in resultados.items():
        for chave, n in resultado.formas.items():
            por_forma.setdefault(chave, {})[autor] = n
    ordem_dos_termos = {t.rotulo: i for i, t in enumerate(termos)}
    formas = [FormaEncontrada(termo, forma, por_autor) for (termo, forma), por_autor in por_forma.items()]
    formas.sort(key=lambda f: (ordem_dos_termos[f.termo], -f.total, f.forma))
    return formas


def _montar_livros(
    autores: list[AutorComparado], resultados: dict[str, ResultadoAutor], termos: list[Termo]
) -> list[BlocoDeLivros]:
    """Distribuição por livro (só para autores com pelo menos dois livros no XML)."""
    blocos = []
    for autor in autores:
        distribuicao = resultados[autor.nome].por_livro
        if len(distribuicao.livros) < 2:
            continue
        linhas = []
        for livro in distribuicao.livros:
            total = distribuicao.total[livro]
            linhas.append(
                LinhaDeLivro(
                    livro=livro,
                    total=total,
                    celulas={
                        t.rotulo: _celula_simples(distribuicao.termo.get((t.rotulo, livro), 0), total)
                        for t in termos
                    },
                    geral=_celula_simples(distribuicao.geral.get(livro, 0), total),
                )
            )
        blocos.append(BlocoDeLivros(autor.nome, linhas))
    return blocos


def _testar_autores(
    autores: list[AutorComparado], resultados: dict[str, ResultadoAutor], termos: list[Termo]
) -> list[TesteEstatistico]:
    """G² para cada palavra e cada par de autores de amostra suficiente, com Bonferroni."""
    aptos = [a for a in autores if not a.pequena]
    pares = [(a, b) for i, a in enumerate(aptos) for b in aptos[i + 1 :]]
    itens = [
        (t.rotulo, {nome: r.por_termo.get(t.rotulo, 0) for nome, r in resultados.items()}) for t in termos
    ]
    if len(termos) > 1:
        itens.append((ROTULO_TODAS, {nome: r.achados for nome, r in resultados.items()}))

    brutos = []
    for rotulo, contagens in itens:
        for autor_a, autor_b in pares:
            na, nb = contagens[autor_a.nome], contagens[autor_b.nome]
            if na + nb:
                brutos.append(
                    (
                        rotulo,
                        autor_a,
                        autor_b,
                        na,
                        nb,
                        log_verossimilhanca(na, autor_a.total, nb, autor_b.total),
                    )
                )

    n_testes = len(brutos)
    testes = []
    for rotulo, autor_a, autor_b, na, nb, lr in brutos:
        fa, fb = frequencia(na, autor_a.total), frequencia(nb, autor_b.total)
        p_ajustado = min(1.0, lr.p * n_testes)
        testes.append(
            TesteEstatistico(
                termo=rotulo,
                a=autor_a.nome,
                b=autor_b.nome,
                na=na,
                nb=nb,
                fa=fa,
                fb=fb,
                maior=autor_a.nome if fa >= fb else autor_b.nome,
                g2=lr.g2,
                p=lr.p,
                razao=lr.razao,
                esperado_baixo=lr.esperado_baixo,
                p_ajust=p_ajustado,
                sinal=sinal_de_significancia(p_ajustado),
            )
        )
    testes.sort(key=lambda t: t.p)
    return testes


# ---------------------------------------------------------------- função principal
def comparar(corpus: Corpus, consulta: Consulta) -> Comparacao:
    """Analisa cada autor escolhido e monta a comparação."""
    termos = montar_termos(consulta.busca, consulta.modo)
    autores: list[AutorComparado] = []
    resultados: dict[str, ResultadoAutor] = {}
    avisos: list[str] = []
    for nome in consulta.autores:
        passagens, avisos_do_autor = corpus.passagens(nome)
        avisos += [f"{nome}: {aviso}" for aviso in avisos_do_autor]
        resultado = analisar(passagens, termos, consulta.janela, consulta.funcionais)
        resultados[nome] = resultado
        autores.append(AutorComparado(nome, resultado.total, resultado.total < AMOSTRA_MINIMA))

    celulas = {
        t.rotulo: montar_linha(
            {nome: r.por_termo.get(t.rotulo, 0) for nome, r in resultados.items()}, autores
        )
        for t in termos
    }
    geral = montar_linha({nome: r.achados for nome, r in resultados.items()}, autores)
    return Comparacao(
        termos=termos,
        autores=autores,
        celulas=celulas,
        geral=geral,
        formas=_agregar_formas(resultados, termos),
        concordancias={
            nome: ConcordanciasDoAutor(len(r.concordancias), r.concordancias[:LIMITE_CONCORDANCIAS])
            for nome, r in resultados.items()
        },
        livros=_montar_livros(autores, resultados, termos),
        estatistica=_testar_autores(autores, resultados, termos),
        aptos=[a.nome for a in autores if not a.pequena],
        colocados={nome: r.colocados for nome, r in resultados.items()},
        funcionais=consulta.funcionais,
        resultados=resultados,
        avisos=avisos,
    )
