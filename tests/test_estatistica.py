import math
from collections import Counter

import pytest

from hellas.estatistica import Vizinhanca, calcular_colocados, log_verossimilhanca, sinal_de_significancia


def test_g2_zero_quando_as_taxas_sao_iguais():
    r = log_verossimilhanca(10, 1000, 10, 1000)
    assert r.g2 == pytest.approx(0, abs=1e-9)
    assert r.p == pytest.approx(1.0)
    assert r.razao == pytest.approx(0)


def test_g2_cresce_com_a_diferenca_e_p_cai():
    r = log_verossimilhanca(60, 34000, 11, 1000)
    assert r.g2 > 15
    assert r.p == pytest.approx(math.erfc(math.sqrt(r.g2 / 2)))
    assert r.esperado_baixo  # só 71 ocorrências no total, esperado < 5 no corpus pequeno


@pytest.mark.parametrize(("p", "sinal"), [(0.0005, "***"), (0.005, "**"), (0.03, "*"), (0.2, "ns")])
def test_sinal_de_significancia(p, sinal):
    assert sinal_de_significancia(p) == sinal


def test_colocados_exige_minimo_de_ocorrencias_e_associacao_positiva():
    # "x" aparece perto do alvo 3 vezes e nunca longe; "y" só uma vez perto.
    normalizadas = ["a", "x", "alvo", "y", "b", "c", "d", "e"]
    viz = [Vizinhanca(normalizadas, {1, 3}, {2})] * 3
    superficies = {p: Counter({p: 1}) for p in set(normalizadas)}
    freq = Counter({p: 3 * normalizadas.count(p) for p in normalizadas})
    freq["y"] = 3  # y: 3 perto, mais nada
    res = calcular_colocados(viz, superficies, freq, total=3 * len(normalizadas))
    formas = [c.forma for c in res.linhas]
    assert "x" in formas
    assert res.n_nos == 3
    assert res.n_janela == 6
