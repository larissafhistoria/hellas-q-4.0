"""O corpus: autores (uma subpasta de corpus/ cada), seus textos e a fonte de cada um."""

from dataclasses import dataclass
from pathlib import Path

from .config import AMOSTRA_MINIMA, PASTA_CORPUS
from .leitores import carregar_autor, itens_do_json
from .passagem import Passagem

# Nomes exibidos das pastas conhecidas (a ordem daqui é a ordem na tela).
NOMES_CONHECIDOS = {
    "safo": "Safo de Lesbos",
    "anacreonte": "Anacreonte",
    "cariton": "Cáriton de Afrodísias",
    "xenofonte_efeso": "Xenofonte de Éfeso",
}

# Origem de cada corpus, para o painel "Sobre o corpus". Para pastas novas (ou para corrigir),
# crie corpus/<autor>/fonte.txt com uma linha descrevendo a edição e a licença: ela substitui
# o que está aqui.
FONTES = {
    "cariton": {
        "edicao": "Perseus Digital Library, ed. R. Hercher (Teubner, 1859), tlg0554.tlg001",
        "licenca": "CC BY-SA 4.0",
    },
    "xenofonte_efeso": {
        "edicao": "Perseus Digital Library, ed. R. Hercher (Teubner, 1858), tlg0641.tlg001",
        "licenca": "CC BY-SA 4.0",
    },
    "safo": {
        "edicao": "Fragmentos fornecidos pela pesquisadora (edição a registrar)",
        "licenca": "a conferir",
    },
    "anacreonte": {
        "edicao": "Trecho fornecido pela pesquisadora (edição a registrar)",
        "licenca": "a conferir",
    },
}
FONTE_DESCONHECIDA = {"edicao": "não informada (crie fonte.txt na pasta)", "licenca": "a conferir"}
OBRA_AVULSA = "Passagens avulsas (fragmentos, poemas)"


@dataclass
class ResumoObra:
    obra: str
    passagens: int
    palavras: int


@dataclass
class ResumoAutor:
    """Dados do painel 'Sobre o corpus' (não dependem da busca)."""

    autor: str
    pasta: str
    edicao: str
    licenca: str
    obras: list[ResumoObra]
    avisos: int

    @property
    def passagens(self) -> int:
        return sum(o.passagens for o in self.obras)

    @property
    def palavras(self) -> int:
        return sum(o.palavras for o in self.obras)

    @property
    def pequena(self) -> bool:
        return self.palavras < AMOSTRA_MINIMA


def _nome_no_json(pasta: Path) -> str | None:
    """Campo "autor" do primeiro .json da pasta (usado para pastas novas)."""
    for arquivo in sorted(pasta.glob("*.json")):
        try:
            for item in itens_do_json(arquivo):
                if item.get("autor"):
                    return item["autor"]
        except Exception:  # noqa: BLE001 - arquivo malformado: tenta o próximo
            continue
    return None


def descobrir_autores(pasta_corpus: Path = PASTA_CORPUS) -> dict[str, str]:
    """Cada subpasta de corpus/ é um autor. Devolve {nome exibido: nome da pasta}.

    Para incluir um autor novo, basta criar a pasta e colocar os textos nela.
    """
    if not pasta_corpus.exists():
        return {}
    pastas = [p for p in pasta_corpus.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))]
    conhecidos = [p for nome in NOMES_CONHECIDOS for p in pastas if p.name == nome]
    novos = sorted((p for p in pastas if p.name not in NOMES_CONHECIDOS), key=lambda p: p.name)
    autores = {}
    for pasta in conhecidos + novos:
        nome = (
            NOMES_CONHECIDOS.get(pasta.name) or _nome_no_json(pasta) or pasta.name.replace("_", " ").title()
        )
        autores[nome] = pasta.name
    return autores


class Corpus:
    """Todos os autores da pasta de corpus. Cada autor é lido uma única vez e guardado em memória
    (depois de mexer nos arquivos, reinicie o servidor)."""

    def __init__(self, pasta_corpus: Path = PASTA_CORPUS):
        self.pasta = pasta_corpus
        self.autores = descobrir_autores(pasta_corpus)  # {nome exibido: nome da pasta}
        self._lidos: dict[str, tuple[list[Passagem], list[str]]] = {}

    def passagens(self, autor: str) -> tuple[list[Passagem], list[str]]:
        """(passagens, avisos de leitura) do autor, pelo nome exibido."""
        if autor not in self._lidos:
            self._lidos[autor] = carregar_autor(self.pasta / self.autores[autor])
        return self._lidos[autor]

    def fonte(self, autor: str) -> dict[str, str]:
        """Edição e licença do autor (de fonte.txt, se existir)."""
        pasta = self.autores[autor]
        arquivo = self.pasta / pasta / "fonte.txt"
        if arquivo.exists():
            return {"edicao": arquivo.read_text(encoding="utf-8-sig").strip(), "licenca": "ver fonte"}
        return FONTES.get(pasta, FONTE_DESCONHECIDA)

    def resumo(self) -> list[ResumoAutor]:
        """Resumo de todo o corpus (independe da busca): fonte, licença, obras e tamanhos."""
        resumos = []
        for autor, pasta in self.autores.items():
            passagens, avisos = self.passagens(autor)
            obras: dict[str, ResumoObra] = {}
            for passagem in passagens:
                titulo = passagem.titulo or OBRA_AVULSA
                obra = obras.setdefault(titulo, ResumoObra(titulo, 0, 0))
                obra.passagens += 1
                obra.palavras += len(passagem.tokens)
            fonte = self.fonte(autor)
            resumos.append(
                ResumoAutor(
                    autor=autor,
                    pasta=pasta,
                    edicao=fonte["edicao"],
                    licenca=fonte["licenca"],
                    obras=list(obras.values()),
                    avisos=len(avisos),
                )
            )
        return resumos
