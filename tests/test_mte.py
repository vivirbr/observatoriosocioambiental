import pytest

from osa.fontes import mte


@pytest.fixture(autouse=True)
def nomes(monkeypatch):
    indice = {"MG": {"montezuma": 3143153, "coromandel": 3119401, "alfenas": 3101607},
              "PA": {"sao felix do xingu": 1507300}}
    monkeypatch.setattr(mte.ibge_malhas, "_nomes_por_uf", lambda: indice)


@pytest.mark.parametrize("endereco, uf, esperado", [
    ("FAZENDA LA PRATA, SN - ZONA RURAL - MONTEZUMA/MG", "MG", 3143153),
    ("FAZENDA SOL NASCENTE, S/N, MUNICÌPIO DE SÃO FÉLIX DO XINGU/PA", "PA", 1507300),
    ("FAZENDA RIO BRILHANTE, ZONA RURAL, COROMADEL/MG", "MG", 3119401),  # erro de digitação
    ("SÍTIO DO EDVAR, ZONA RURAL, DISTRITO DE GASPAR LOPES, ALFENAS/MG", "MG", 3101607),
    ("QUADRA QNA 11, LT 33, LOJA 03, TAGUATINGA/DF", "DF", mte.GEOCODIGO_BRASILIA),
    ("RESIDÊNCIA DE FULANO DE TAL", "MG", None),
])
def test_municipio_do_endereco(endereco, uf, esperado):
    assert mte.municipio_do_endereco(endereco, uf) == esperado
