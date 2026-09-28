import pandas as pd
import pytest

from osa.comum.validacao import ErroValidacao, validar
from osa.pipeline import padronizar

TIPO = "pr06_soja_area_plantada"


def _df(**colunas):
    base = {"Geocodigo": [1100015, 1100023], "Ano": [2020, 2020], "Valor": [10.0, 0.0]}
    base.update(colunas)
    return padronizar(pd.DataFrame(base), TIPO)


def test_valido():
    validar(_df(), TIPO)


def test_padronizar_remove_nulos_e_anos_fora_da_serie():
    df = _df(Ano=[1990, 2020], Valor=[1.0, None])
    assert df.empty


def test_geocodigo_invalido():
    with pytest.raises(ErroValidacao, match="Geocodigo"):
        validar(_df(Geocodigo=[11, 1100023]), TIPO)


def test_duplicados():
    with pytest.raises(ErroValidacao, match="duplicadas"):
        validar(_df(Geocodigo=[1100015, 1100015]), TIPO)


def test_tipo_errado():
    with pytest.raises(ErroValidacao, match="Tipo"):
        validar(_df(), "outro")
