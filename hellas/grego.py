"""Texto grego: normalização, limpeza de marcas editoriais e tokenização."""

import re
import unicodedata

# Letras gregas e sinais combinados (acentos, espíritos) nos blocos Unicode do grego.
FAIXAS_GREGAS = r"̀-ͯͰ-Ͽἀ-῿"
LETRA_GREGA = f"[{FAIXAS_GREGAS}]"
PALAVRA_GREGA = re.compile(f"{LETRA_GREGA}+")

# Sinais de edição crítica que não fazem parte do texto.
SINAIS_EDITORIAIS = "[]⟨⟩†*"
_SINAIS = "".join(re.escape(c) for c in SINAIS_EDITORIAIS)
_SINAL_ENTRE_LETRAS = re.compile(rf"(?<={LETRA_GREGA})[{_SINAIS}]+(?={LETRA_GREGA})")
_SINAL_SOLTO = re.compile(rf"[{_SINAIS}]")
_HIFEN_DE_QUEBRA = re.compile(r"-[ \t]*\n[ \t]*")
_LETRAS_APAGADAS = re.compile(r"\{[^}]*\}")
_MISTURA_NO_MEIO = re.compile(rf"\S*{LETRA_GREGA}[A-Za-z0-9]+{LETRA_GREGA}\S*")

# Apóstrofos e sinais isolados do bloco "Grego Estendido" (ex.: ᾿ U+1FBF, muito comum em edições
# digitais). Estão dentro da faixa grega, então grudariam na palavra (δ᾿, ἔρωτ᾿) e quebrariam a
# busca; viram o apóstrofo comum ’, que não é letra e separa a palavra.
_SINAIS_ISOLADOS = "᾽᾿῀῁῍῎῏῝῞῟῭΅`´῾"
_TRADUCAO_APOSTROFOS = {ord(c): "’" for c in _SINAIS_ISOLADOS}

_PONTUACAO_NAS_PONTAS = ".,;:·[]()‘’“”"


def normalizar(palavra: str) -> str:
    """Tira acentos/espíritos, passa para minúsculas e unifica o sigma final.

    Ex.: 'ἔρως' -> 'ερωσ'; 'Ἔρωτος' -> 'ερωτοσ'.
    """
    decomposta = unicodedata.normalize("NFD", palavra)
    sem_marcas = "".join(c for c in decomposta if unicodedata.category(c) != "Mn")
    return sem_marcas.lower().replace("ς", "σ")


def forma_de_exibicao(token: str) -> str:
    """Forma 'limpa' para a tabela de formas encontradas.

    Fica em minúsculas e sem o ponto sublinear dos editores (ex.: 'Ἔρος' e 'ἔρος' contam juntas).
    """
    sem_ponto = unicodedata.normalize("NFD", token).replace("̣", "")
    return unicodedata.normalize("NFC", sem_ponto).lower()


def limpar_editorial(texto: str) -> str:
    """Tira as marcas de edição crítica para não partir as palavras.

    ἐπ[ὶ τόνδ]ε -> ἐπὶ τόνδε; ἴθε-⏎ρος -> ἴθερος; πόλ{ε}ις -> πόλις
    ({...} = letras que o editor manda apagar).
    """
    texto = _HIFEN_DE_QUEBRA.sub("", texto)  # palavra quebrada no fim do verso
    texto = _LETRAS_APAGADAS.sub("", texto)
    texto = _SINAL_ENTRE_LETRAS.sub("", texto)  # dentro da palavra: junta
    return _SINAL_SOLTO.sub(" ", texto)  # fora da palavra: vira espaço


def tokenizar(texto: str) -> list[str]:
    """Separa o texto em palavras gregas (descarta números, latim e pontuação)."""
    texto = unicodedata.normalize("NFC", texto).translate(_TRADUCAO_APOSTROFOS)
    return PALAVRA_GREGA.findall(limpar_editorial(texto))


def suspeitos(texto: str) -> list[str]:
    """Palavras com letra latina ou número NO MEIO de letras gregas (ex.: 'ἀρις1τεὺς').

    Quase sempre é erro de digitação ou de cópia. Números de verso no começo ('4.τοὶς') e notas
    no fim ('ἔνη1') são ignorados.
    """
    return [m.group(0).strip(_PONTUACAO_NAS_PONTAS) for m in _MISTURA_NO_MEIO.finditer(texto)]
