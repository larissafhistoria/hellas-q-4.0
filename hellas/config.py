"""Constantes de configuração do HELLAS-Q (valores que se podem ajustar em um só lugar)."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_CORPUS = RAIZ / "corpus"

# --- parâmetros de busca (o que o usuário pode escolher na tela)
MODOS = ("variantes", "radical", "exata")
MODO_PADRAO = "variantes"
BUSCA_PADRAO = "ἔρως"
BUSCA_MAX_CARACTERES = 500
MAX_TERMOS = 20  # palavras distintas por busca
JANELA_MIN, JANELA_MAX, JANELA_PADRAO = 2, 10, 3  # palavras de contexto de cada lado

# --- limites da análise
AMOSTRA_MINIMA = 1000  # abaixo disso, a frequência por 10 mil palavras engana
LIMITE_CONCORDANCIAS = 500  # linhas mostradas por autor na tela (o CSV traz todas)
MAX_COLOCADOS = 20  # vizinhas listadas por autor
COLOCADO_MIN_OCORRENCIAS = 2  # vizinha precisa aparecer perto pelo menos tantas vezes
BASE_FREQUENCIA = 10_000  # frequências são sempre "por 10 mil palavras"

# Uma palavra por botão de atalho; clicar acrescenta (ou tira) a palavra da busca.
ATALHOS = (
    "ἔρως",
    "πόθος",
    "ἵμερον",
    "φίλος",
    "Κύπρις",
    "φιλότητι",
    "ἐπιθύουσα",
    "Ἀφρόδιτα",
    "Κυπρογένηα",
    "Κυθέρηα",
)
