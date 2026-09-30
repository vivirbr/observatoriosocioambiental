import pandas as pd
import pytest

from osa import indice


def test_escala_zero_fixo_e_maximo_100():
    notas = indice.escala(pd.Series([0, 0, 0, 5, 10]))
    assert list(notas) == [0, 0, 0, 75, 100]


def test_escala_constante_vira_zero():
    assert list(indice.escala(pd.Series([3, 3]))) == [0, 0]


@pytest.fixture
def catalogo_ficticio(monkeypatch):
    class Ind:
        def __init__(self, tipo, tema):
            self.tipo, self.tema = tipo, tema

    inds = {"a": Ind("a1", "producao"), "b": Ind("b1", "producao"), "c": Ind("c1", "risco_climatico")}
    monkeypatch.setattr(indice.catalogo, "carregar", lambda: inds)
    monkeypatch.setattr(indice.config, "ANO_INICIO", 2020)
    monkeypatch.setattr(indice.config, "ANO_FIM", 2021)


def test_media_so_dos_disponiveis_e_estaticos_repetidos(catalogo_ficticio):
    dados = pd.DataFrame([
        # a1 existe nos dois anos; b1 só em 2021 (em 2020 o tema usa só a1)
        (1, 2020, 10, "a1"), (2, 2020, 0, "a1"), (1, 2021, 10, "a1"), (2, 2021, 0, "a1"),
        (1, 2021, 0, "b1"), (2, 2021, 8, "b1"),
        # c1 é de tema estático: vale para 2020 e 2021
        (1, 2021, 1, "c1"), (2, 2021, 0, "c1"),
    ], columns=["Geocodigo", "Ano", "Valor", "Tipo"])
    notas = indice.calcular(dados).set_index(["Tipo", "Geocodigo", "Ano"])["Valor"]

    assert set(notas.index.get_level_values("Tipo")) == {"tema_producao", "tema_risco_climatico", "pressao_socioambiental"}
    assert notas[("tema_risco_climatico", 1, 2020)] == notas[("tema_risco_climatico", 1, 2021)] == 100  # repetido
    # 2020: município 1 tem a nota máxima de a1 e nenhum b1 -> média só de a1
    assert notas[("tema_producao", 1, 2020)] == 100
    assert notas.between(0, 100).all()
