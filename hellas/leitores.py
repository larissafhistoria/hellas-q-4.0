"""Leitura dos arquivos de uma pasta de autor (.txt, .json, .xml TEI) em passagens."""

import json
import re
from pathlib import Path

from lxml import etree

from .correcoes import Correcao, aplicar_correcoes, ler_correcoes
from .grego import suspeitos, tokenizar
from .passagem import Passagem, criar_passagem

TEI = "http://www.tei-c.org/ns/1.0"
XML_BASE = "{http://www.w3.org/XML/1998/namespace}base"
NAMESPACES = {"tei": TEI}

# Arquivos .txt da pasta que NÃO são textos gregos.
TXT_RESERVADOS = {"LEIA-ME.txt", "correcoes.txt", "fonte.txt"}

# Título exibido de obras lidas de XML, pela chave do Perseus/CTS (tlgAUTOR.tlgOBRA).
# Se a obra não estiver aqui, usa-se o título do cabeçalho do XML.
TITULOS_XML = {
    "tlg0554.tlg001": "Quéreas e Calírroe",
    "tlg0641.tlg001": "Efesíacas",
}

MAX_SUSPEITOS_NO_AVISO = 5


# ---------------------------------------------------------------- JSON
def carregar_json_tolerante(bruto: str):
    """Aceita JSON correto e dois jeitos comuns de 'quase JSON'.

    São eles: textos entre aspas triplas (\"\"\"...\"\"\") e objetos soltos sem o [ ] em volta.
    """
    try:
        return json.loads(bruto)
    except json.JSONDecodeError:
        pass
    bruto = re.sub(r'"""(.*?)"""', lambda m: json.dumps(m.group(1), ensure_ascii=False), bruto, flags=re.S)
    try:
        return json.loads(bruto)
    except json.JSONDecodeError:
        return json.loads("[" + bruto.strip().rstrip(",") + "]")


def itens_do_json(caminho: Path) -> list[dict]:
    """Lista de passagens de um .json: aceita uma lista, um objeto único ou {"passagens": [...]}."""
    dados = carregar_json_tolerante(caminho.read_text(encoding="utf-8-sig"))
    if isinstance(dados, dict):
        dados = dados.get("passagens", [dados])
    return dados


def ler_json(caminho: Path, correcoes: list[Correcao] = ()) -> list[Passagem]:
    """Lê um JSON com passagens: [{"obra": ..., "texto": ..., "genero": ...}, ...]."""
    return [
        criar_passagem(
            item.get("obra") or caminho.stem, item.get("texto", ""), item.get("genero", ""), correcoes
        )
        for item in itens_do_json(caminho)
    ]


# ---------------------------------------------------------------- TXT
def ler_txt(caminho: Path, correcoes: list[Correcao] = ()) -> list[Passagem]:
    """Um arquivo .txt = uma obra (o nome do arquivo aparece nas concordâncias)."""
    texto = caminho.read_text(encoding="utf-8-sig", errors="ignore")
    return [criar_passagem(caminho.stem, texto, "", correcoes)]


# ---------------------------------------------------------------- XML (TEI / Perseus)
def _numero(div) -> str:
    return div.get("n") or "?"


def _titulo_da_obra(arvore, caminho: Path) -> str:
    corpo = arvore.xpath("//tei:body", namespaces=NAMESPACES)
    base = (corpo[0].get(XML_BASE) or "") if corpo else ""
    chave = re.search(r"tlg\d+\.tlg\d+", base)
    if chave and chave.group(0) in TITULOS_XML:
        return TITULOS_XML[chave.group(0)]
    cabecalho = arvore.xpath(
        "string(//tei:teiHeader//tei:titleStmt/tei:title)", namespaces=NAMESPACES
    ).strip()
    return cabecalho or caminho.stem


def _edicoes_gregas(arvore) -> list:
    """Trechos da edição grega (a tradução, quando existe, fica de fora)."""
    edicoes = arvore.xpath("//tei:div[@type='edition']", namespaces=NAMESPACES)
    return edicoes or arvore.xpath("//tei:text", namespaces=NAMESPACES) or [arvore.getroot()]


def _passagens_por_capitulo(secoes, titulo: str, correcoes) -> list[Passagem]:
    """Junta as seções de um mesmo capítulo em uma passagem; cada palavra guarda sua referência."""
    passagens: list[Passagem] = []
    chave_atual, atual = None, None
    for secao in secoes:
        livro = secao.xpath("ancestor::tei:div[@subtype='book'][1]", namespaces=NAMESPACES)
        capitulo = secao.xpath("ancestor::tei:div[@subtype='chapter'][1]", namespaces=NAMESPACES)
        ref_capitulo = ".".join(_numero(d) for d in (livro[:1] + capitulo[:1]))
        referencia = f"{titulo} {ref_capitulo + '.' if ref_capitulo else ''}{_numero(secao)}"
        # "".join (e não " ".join): marcas como <del> aparecem no MEIO de palavras
        # (ex.: ἑκά<del>τερος</del>) e não podem partir a palavra.
        texto = aplicar_correcoes("".join(secao.itertext()), correcoes)
        tokens = tokenizar(texto)
        if (ref_capitulo or titulo) != chave_atual:
            chave_atual = ref_capitulo or titulo
            atual = Passagem(obra=f"{titulo} {ref_capitulo}".strip(), tokens=[], titulo=titulo)
            passagens.append(atual)
        atual.tokens += tokens
        atual.refs += [referencia] * len(tokens)
        atual.livros += [_numero(livro[0]) if livro else "-"] * len(tokens)
        atual.suspeitos += suspeitos(texto)
    return passagens


def ler_xml(caminho: Path, correcoes: list[Correcao] = ()) -> list[Passagem]:
    """Lê um arquivo TEI (formato Perseus/Open Greek and Latin) e devolve passagens.

    Se o texto tem a estrutura livro > capítulo > seção, cada capítulo vira uma passagem e cada
    palavra guarda a sua referência exata (ex.: 'Quéreas e Calírroe 1.1.4'). Notas são ignoradas.
    """
    arvore = etree.parse(str(caminho))
    etree.strip_elements(arvore, f"{{{TEI}}}note", with_tail=False)
    titulo = _titulo_da_obra(arvore, caminho)
    edicoes = _edicoes_gregas(arvore)
    secoes = [
        secao
        for edicao in edicoes
        for secao in edicao.xpath(".//tei:div[@subtype='section']", namespaces=NAMESPACES)
    ]
    if secoes:
        return _passagens_por_capitulo(secoes, titulo, correcoes)
    # texto sem estrutura: uma passagem só
    texto = " ".join("".join(e.itertext()) for e in edicoes)
    passagem = criar_passagem(titulo, texto, "", correcoes)
    passagem.titulo = titulo
    return [passagem]


# ---------------------------------------------------------------- pasta do autor
LEITORES = {".txt": ler_txt, ".xml": ler_xml, ".json": ler_json}


def _aviso_de_suspeitos(arquivo: Path, passagem: Passagem) -> str:
    palavras = ", ".join(passagem.suspeitos[:MAX_SUSPEITOS_NO_AVISO])
    return f"{arquivo.name} · {passagem.obra}: possível erro de digitação em {palavras}"


def carregar_autor(pasta: Path) -> tuple[list[Passagem], list[str]]:
    """Lê todos os arquivos da pasta de um autor.

    Devolve (passagens, avisos). Um arquivo malformado não derruba o programa: vira um aviso.
    """
    passagens: list[Passagem] = []
    avisos: list[str] = []
    correcoes = ler_correcoes(pasta)
    for arquivo in sorted(pasta.glob("*")):
        leitor = LEITORES.get(arquivo.suffix.lower())
        if leitor is None or arquivo.name in TXT_RESERVADOS:
            continue
        try:
            lidas = leitor(arquivo, correcoes)
        except Exception as erro:  # noqa: BLE001 - o arquivo é do usuário: avisar e seguir
            avisos.append(f"Não consegui ler {arquivo.name}: {erro}")
            continue
        passagens += lidas
        avisos += [_aviso_de_suspeitos(arquivo, p) for p in lidas if p.suspeitos]
    return passagens, avisos
