import geopandas as gpd
import pytest
from shapely.geometry import box

from osa import config
from osa.comum import geo

# Dois municípios de 100 ha (1 km x 1 km) lado a lado, já em Albers
MUNICIPIOS = gpd.GeoDataFrame(
    {"Geocodigo": [1100015, 1100023]},
    geometry=[box(0, 0, 1000, 1000), box(1000, 0, 2000, 1000)],
    crs=geo.ALBERS_BR,
)


@pytest.fixture(autouse=True)
def malha_ficticia(monkeypatch):
    monkeypatch.setattr(geo, "municipios", lambda: MUNICIPIOS)


def _area(df, geocodigo, ano):
    return df.set_index(["Geocodigo", "Ano"]).loc[(geocodigo, ano), "Valor"]


def test_sobreposicao_conta_uma_vez_e_serie_temporal():
    feicoes = gpd.GeoDataFrame(
        {"ano_inicio": [1990, 2010, 2010]},
        geometry=[
            box(0, 0, 1000, 1000),      # cobre todo o município A desde antes da série
            box(0, 0, 500, 1000),       # sobrepõe metade de A: não pode somar
            box(1000, 0, 1500, 1000),   # metade de B a partir de 2010
        ],
        crs=geo.ALBERS_BR,
    )
    df = geo.area_por_municipio_e_ano(feicoes, "ano_inicio")

    assert len(df) == 2 * (config.ANO_FIM - config.ANO_INICIO + 1)
    assert _area(df, 1100015, config.ANO_INICIO) == pytest.approx(100)
    assert _area(df, 1100015, config.ANO_FIM) == pytest.approx(100)
    assert _area(df, 1100023, 2009) == 0
    assert _area(df, 1100023, 2010) == pytest.approx(50)
    assert _area(df, 1100023, config.ANO_FIM) == pytest.approx(50)


def test_feicao_dividida_entre_municipios():
    feicoes = gpd.GeoDataFrame(
        {"ano_inicio": [2005]}, geometry=[box(750, 0, 1250, 1000)], crs=geo.ALBERS_BR
    )
    df = geo.area_por_municipio_e_ano(feicoes, "ano_inicio")
    assert _area(df, 1100015, 2005) == pytest.approx(25)
    assert _area(df, 1100023, 2005) == pytest.approx(25)
    assert _area(df, 1100015, 2004) == 0
