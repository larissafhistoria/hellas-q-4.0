from app import ler_consulta


def args(**kw):
    from werkzeug.datastructures import MultiDict

    return MultiDict(kw)


AUTORES = ["Autor A", "Autor B"]


def test_primeira_visita_seleciona_todos_os_autores():
    c = ler_consulta(args(), AUTORES)
    assert c.autores == AUTORES
    assert c.busca == "ἔρως"


def test_valores_invalidos_voltam_ao_padrao():
    c = ler_consulta(args(q="x", modo="???", janela="abc"), AUTORES)
    assert (c.modo, c.janela) == ("variantes", 3)


def test_janela_e_limitada_entre_2_e_10():
    assert ler_consulta(args(q="x", janela="99"), AUTORES).janela == 10
    assert ler_consulta(args(q="x", janela="0"), AUTORES).janela == 2


def test_autores_repetidos_ou_desconhecidos_sao_descartados():
    from werkzeug.datastructures import MultiDict

    m = MultiDict([("q", "x"), ("autor", "Autor A"), ("autor", "Autor A"), ("autor", "Fulano")])
    assert ler_consulta(m, AUTORES).autores == ["Autor A"]


def test_pagina_inicial_e_busca(cliente):
    r = cliente.get("/?q=ἔρως&autor=Autor+A&modo=exata")
    assert r.status_code == 200
    assert "Como cada palavra foi interpretada" in r.get_data(as_text=True)


def test_sem_autor_pede_selecao(cliente):
    html = cliente.get("/?q=ἔρως").get_data(as_text=True)
    assert "Selecione pelo menos um autor" in html


def test_csv_tem_bom_e_cabecalho(cliente):
    r = cliente.get("/csv/frequencias?q=ἔρως&autor=Autor+A&modo=exata")
    assert r.status_code == 200
    assert r.data.startswith(b"\xef\xbb\xbf")
    assert "hellas_q_frequencias.csv" in r.headers["Content-Disposition"]


def test_csv_inexistente_da_404(cliente):
    assert cliente.get("/csv/nada").status_code == 404
