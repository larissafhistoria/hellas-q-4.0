from hellas.comparacao import Consulta, comparar
from hellas.corpus import Corpus


def consulta(busca="ἔρως", autores=("Autor A", "Autor B"), modo="exata", janela=3):
    return Consulta(busca, list(autores), modo, janela)


def test_descobre_autores_pelas_pastas(pasta_corpus):
    assert list(Corpus(pasta_corpus).autores) == ["Autor A", "Autor B"]


def test_contagem_exata(pasta_corpus):
    d = comparar(Corpus(pasta_corpus), consulta())
    assert d.celulas["ἔρως"]["Autor A"].n == 2
    assert d.celulas["ἔρως"]["Autor B"].n == 1
    assert d.geral["Autor A"].n == 2


def test_radical_pega_formas_flexionadas(pasta_corpus):
    d = comparar(Corpus(pasta_corpus), consulta(modo="radical"))
    assert d.celulas["ἔρως"]["Autor A"].n == 3  # ἔρως ×2 + ἔρωτος


def test_amostra_pequena_fica_sem_cor_e_fora_dos_testes(pasta_corpus):
    d = comparar(Corpus(pasta_corpus), consulta())
    assert all(a.pequena for a in d.autores)
    assert d.celulas["ἔρως"]["Autor A"].calor is None
    assert d.celulas["ἔρως"]["Autor A"].estilo == ""
    assert d.estatistica == []


def test_concordancia_respeita_o_limite_de_janela(pasta_corpus):
    d = comparar(Corpus(pasta_corpus), consulta(autores=("Autor A",), janela=2))
    primeira = d.concordancias["Autor A"].linhas[0]
    assert primeira.palavra == "Ἔρως"
    assert primeira.obra == "Obra 1 (1.1)"
    assert primeira.esquerda == "ὁ"
    assert primeira.direita == "καλός ἐστιν"


def test_varias_palavras_geram_item_geral_sem_repeticao(pasta_corpus):
    d = comparar(Corpus(pasta_corpus), consulta(busca="ἔρως πόθος"))
    assert [t.rotulo for t in d.termos] == ["ἔρως", "πόθος"]
    assert d.geral["Autor B"].n == 3


def test_dados_para_grafico_so_tem_o_necessario(pasta_corpus):
    dados = comparar(Corpus(pasta_corpus), consulta()).dados_para_grafico()
    assert set(dados) == {"autores", "termos", "celulas", "livros"}
    assert dados["celulas"]["ἔρως"]["Autor A"] == {
        "n": 2,
        "freq": dados["celulas"]["ἔρως"]["Autor A"]["freq"],
    }
