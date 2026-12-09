from hellas.grego import forma_de_exibicao, limpar_editorial, normalizar, suspeitos, tokenizar


def test_normalizar_tira_acentos_e_unifica_sigma():
    assert normalizar("Ἔρως") == "ερωσ"
    assert normalizar("ἔρωτος") == "ερωτοσ"


def test_tokenizar_ignora_latim_numeros_e_pontuacao():
    assert tokenizar("ὁ Ἔρως, καλός 12 abc ·") == ["ὁ", "Ἔρως", "καλός"]


def test_marcas_editoriais_somem():
    assert tokenizar("Κ]υπρογέν[ηα") == ["Κυπρογένηα"]
    assert "[" not in limpar_editorial("[ἔρως]")


def test_apostrofo_isolado_nao_gruda_na_palavra():
    assert tokenizar("ἀλλ᾿ ἄγε") == tokenizar("ἀλλ’ ἄγε")


def test_suspeitos_acha_letra_latina_no_meio_da_palavra():
    assert suspeitos("ἀρις1τεὺς καλός") == ["ἀρις1τεὺς"]


def test_forma_de_exibicao_mantem_letras():
    assert forma_de_exibicao("ἔρως") == "ἔρως"
