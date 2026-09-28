"""Operações espaciais comuns: projeção, correção de geometrias e agregação por município.

Áreas são calculadas na projeção Albers cônica equivalente usada pelo IBGE para o
Brasil (SIRGAS 2000), que preserva áreas.
"""

from functools import cache

import geopandas as gpd
import pandas as pd
import shapely

from osa import config
from osa.comum.io import ultima_coleta

ALBERS_BR = (
    "+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 "
    "+x_0=5000000 +y_0=10000000 +ellps=GRS80 +units=m +no_defs"
)
M2_POR_HA = 10_000

# Pontos que caem fora da malha (ex.: litoral, margens de rios de fronteira) são
# atribuídos ao município mais próximo, até esta distância
DISTANCIA_MAX_PONTO_M = 5_000


def preparar(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Projeta para Albers, corrige geometrias inválidas e mantém só as partes poligonais."""
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty].to_crs(ALBERS_BR)
    gdf = gdf.set_geometry(shapely.make_valid(gdf.geometry.values))
    gdf = gdf.explode(index_parts=False)
    gdf = gdf[gdf.geom_type.isin(["Polygon", "MultiPolygon"])]
    return gdf.reset_index(drop=True)


@cache
def municipios() -> gpd.GeoDataFrame:
    """Malha municipal mais recente (Geocodigo, geometry) em Albers, com cache em data/interim."""
    from osa.fontes import ibge_malhas

    coleta = ultima_coleta(ibge_malhas.FONTE)
    cache_arq = config.INTERIM / ibge_malhas.FONTE / f"municipios_albers_{coleta.name}.parquet"
    if cache_arq.exists():
        return gpd.read_parquet(cache_arq)

    gdf = preparar(ibge_malhas.ler(coleta))
    gdf = gdf.dissolve(by="Geocodigo", as_index=False)[["Geocodigo", "geometry"]]
    cache_arq.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_parquet(cache_arq)
    return gdf


def _todos_municipios(valores: pd.Series) -> pd.DataFrame:
    """Junta os valores por Geocodigo à lista completa de municípios; ausentes viram 0."""
    df = municipios()[["Geocodigo"]].merge(
        valores.rename("Valor").reset_index(), on="Geocodigo", how="left"
    )
    df["Valor"] = df["Valor"].fillna(0.0)
    return df


def area_por_municipio(gdf: gpd.GeoDataFrame) -> pd.DataFrame:
    """Área (ha) ocupada pelas feições em cada município, sem dupla contagem.

    As feições são recortadas pela malha municipal (o que cai fora do território, como
    áreas marinhas, é descartado) e, em cada município, unidas (dissolve) antes do cálculo
    da área: trechos sobrepostos contam uma única vez.

    Retorna Geocodigo e Valor para todos os municípios (0 onde não há feição).
    """
    feicoes = preparar(gdf[["geometry"]])
    pecas = gpd.overlay(feicoes, municipios(), how="intersection", keep_geom_type=True)
    areas = pecas.dissolve(by="Geocodigo").area / M2_POR_HA
    return _todos_municipios(areas)


def contagem_por_municipio(gdf: gpd.GeoDataFrame) -> pd.DataFrame:
    """Número de feições pontuais em cada município.

    Retorna Geocodigo e Valor para todos os municípios (0 onde não há ponto). Pontos a
    mais de DISTANCIA_MAX_PONTO_M de qualquer município são descartados com aviso.
    """
    pontos = gdf[gdf.geometry.notna()][["geometry"]].to_crs(ALBERS_BR)
    malha = municipios()
    dentro = gpd.sjoin(pontos, malha, how="left", predicate="within")
    dentro = dentro[~dentro.index.duplicated()]  # ponto exatamente na divisa conta uma vez

    fora = pontos.loc[dentro["Geocodigo"].isna()]
    if len(fora):
        proximos = gpd.sjoin_nearest(fora, malha, how="left", max_distance=DISTANCIA_MAX_PONTO_M)
        proximos = proximos[~proximos.index.duplicated()]
        dentro.loc[proximos.index, "Geocodigo"] = proximos["Geocodigo"]
        descartados = dentro["Geocodigo"].isna().sum()
        if descartados:
            print(f"  aviso: {descartados} pontos fora da malha municipal foram descartados")

    contagem = dentro.dropna(subset=["Geocodigo"]).astype({"Geocodigo": "int64"})
    return _todos_municipios(contagem.groupby("Geocodigo").size().astype(float))
