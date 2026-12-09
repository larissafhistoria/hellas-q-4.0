from hellas.busca import achar_familia, montar_termos


def test_exata_so_casa_a_mesma_forma_sem_acento():
    (termo,) = montar_termos("ἔρως", "exata")
    assert termo.interpretacao == "forma exata"
    assert termo.casa("Ἔρως", "ερωσ")
    assert not termo.casa("ἔρωτος", "ερωτοσ")


def test_radical_casa_qualquer_palavra_que_comece_assim():
    (termo,) = montar_termos("ἔρως", "radical")
    assert "radical «ερω»" in termo.interpretacao
    assert termo.casa("ἔρωτος", "ερωτοσ")


def test_variantes_usa_familia_cadastrada():
    (termo,) = montar_termos("ἔρως", "variantes")
    assert termo.interpretacao.startswith("variantes de «")
    assert termo.casa("ἔρωτι", "ερωτι") or termo.casa("ἔρος", "εροσ")
    assert achar_familia("ερωσ") is not None


def test_palavras_repetidas_e_sem_grego_sao_ignoradas():
    termos = montar_termos("ἔρως Ἔρως abc, πόθος", "exata")
    assert [t.rotulo for t in termos] == ["ἔρως", "πόθος"]


def test_busca_sem_grego_nao_gera_termos():
    assert montar_termos("abc 123", "variantes") == []
