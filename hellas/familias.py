"""Vocabulário que o modo "Variantes dialetais" reconhece.

Cada família junta as formas que valem como "a mesma palavra" (casos, dialetos).
Para acrescentar uma palavra, copie um bloco e edite. Campos:

  nome     como a família aparece na tela
  formas   formas completas, escritas SEM acentos, espíritos ou maiúsculas e com σ no fim
           (ex.: ἔρωτος -> "ερωτοσ")
  radicais começos de palavra (mesma escrita), para famílias em que listar tudo é inviável
  exatas   formas COM acento, para separar homógrafos (ex.: ἔρῳ 'ao amor' x ἐρῶ 'amo')

Quem digitar qualquer palavra de uma família na busca recebe a família inteira.
Palavras sem família cadastrada são buscadas pelo radical (começo da palavra).
Confira as famílias com a sua leitura filológica: foram montadas a partir do paradigma
das palavras, não de um léxico, e podem faltar formas ou sobrar homógrafos.
"""

FAMILIAS = [
    {
        "nome": "ἔρως",
        "formas": {
            "ερωσ",
            "ερωτοσ",
            "ερωτι",
            "ερωτα",
            "ερωτεσ",
            "ερωτασ",  # ático/jônico/dórico
            "εροσ",
            "ερον",
            "εροι",
        },  # eólico (Safo)
        "exatas": {"ἔρῳ"},  # dativo eólico
        # Fora de propósito: ἐρωτικός, ἐρώμενος, ἐρᾶν/ἐρῶ (outras palavras da família) e
        # ἐρωτῶν/ἐρώτων (confundem com ἐρωτάω, 'perguntar').
    },
    {
        "nome": "πόθος",
        "formas": {
            "ποθοσ",
            "ποθου",
            "ποθον",
            "ποθε",
            "ποθοι",
            "ποθων",
            "ποθοισ",
            "ποθοισι",
            "ποθοισιν",
            "ποθουσ",
        },
        "exatas": {"πόθῳ"},
        # Fora: o verbo ποθέω (ποθῶ, ποθεῖς...).
    },
    {
        "nome": "ἵμερος",
        "formas": {
            "ιμεροσ",
            "ιμερου",
            "ιμερον",
            "ιμερε",
            "ιμεροι",
            "ιμερων",
            "ιμεροισ",
            "ιμεροισι",
            "ιμεροισιν",
            "ιμερουσ",
            "ιμερω",
        },
        # Fora: ἱμερόεις (adjetivo) e os verbos ἱμείρω/ἱμέρρω.
    },
    {
        "nome": "ἐπιθύω",
        "radicais": {"επιθυο", "επιθυω", "επιθυε"},  # ἐπιθύουσα, ἐπιθύων, ἐπιθύει...
        # Os radicais evitam ἐπιθυμία e ἐπιθυμέω (que têm μ depois de ἐπιθυ-).
    },
    {
        "nome": "φίλος",
        "formas": {
            "φιλοσ",
            "φιλου",
            "φιλον",
            "φιλε",
            "φιλοι",
            "φιλων",
            "φιλοισ",
            "φιλοισι",
            "φιλοισιν",
            "φιλουσ",
            "φιλη",
            "φιλησ",
            "φιλην",
            "φιλαι",
            "φιλαισ",
            "φιλαισι",
            "φιλαισιν",
            "φιλασ",
            "φιλησι",
            "φιλησιν",
            "φιλα",
        },
        "exatas": {"φίλῳ"},
        # Atenção: algumas formas coincidem com o verbo φιλέω (ex.: φιλῶν 'amando').
    },
    {
        "nome": "φιλότης",
        "formas": {
            "φιλοτησ",
            "φιλοτητοσ",
            "φιλοτητι",
            "φιλοτητα",
            "φιλοτητεσ",
            "φιλοτητων",
            "φιλοτασ",
            "φιλοτατοσ",
            "φιλοτατι",
            "φιλοτατα",
        },  # -ατ- = dórico/eólico
    },
    {
        "nome": "Κύπρις",
        "formas": {"κυπρισ", "κυπριδοσ", "κυπριδι", "κυπριδα", "κυπριν", "κυπρι"},
        # Fora: Κύπρος (a ilha).
    },
    {
        "nome": "Ἀφροδίτη",
        "formas": {
            "αφροδιτη",
            "αφροδιτα",
            "αφροδιτασ",
            "αφροδιτησ",
            "αφροδιταν",
            "αφροδιτην",
        },  # inclui Ἀφρόδιτα (dórico/eólico)
    },
    {
        "nome": "Κυπρογένεια",
        "radicais": {"κυπρογεν"},  # Κυπρογένεια, Κυπρογένηα (eólico)...
    },
    {
        "nome": "Κυθέρεια",
        "radicais": {"κυθερ"},  # Κυθέρεια, Κυθέρηα (eólico)...
    },
]
