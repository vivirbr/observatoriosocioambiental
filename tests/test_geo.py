import geopandas as gpd
import pytest
from shapely.geometry import Point, box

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


def _valores(df):
    return df.set_index("Geocodigo")["Valor"].to_dict()


def _gdf(geometrias):
    return gpd.GeoDataFrame(geometry=geometrias, crs=geo.ALBERS_BR)


def test_area_sobreposicao_conta_uma_vez():
    feicoes = _gdf([
        box(0, 0, 1000, 1000),   # cobre todo o município A
        box(0, 0, 500, 1000),    # sobrepõe metade de A: não pode somar
    ])
    assert _valores(geo.area_por_municipio(feicoes)) == pytest.approx({1100015: 100, 1100023: 0})


def test_area_feicao_dividida_entre_municipios_e_fora_do_territorio():
    feicoes = _gdf([box(750, 0, 1250, 1000), box(5000, 5000, 6000, 6000)])  # a 2ª fica fora
    assert _valores(geo.area_por_municipio(feicoes)) == pytest.approx({1100015: 25, 1100023: 25})


def test_contagem_pontos():
    pontos = _gdf([
        Point(100, 100), Point(200, 200),   # dois em A
        Point(2100, 500),                   # 100 m fora de B: vai para o mais próximo
        Point(50_000, 50_000),              # longe de tudo: descartado
    ])
    assert _valores(geo.contagem_por_municipio(pontos)) == {1100015: 2, 1100023: 1}
