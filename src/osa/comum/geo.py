"""Operações espaciais comuns: projeção, correção de geometrias e área por município.

Áreas são calculadas na projeção Albers cônica equivalente usada pelo IBGE para o
Brasil (SIRGAS 2000), que preserva áreas.
"""

from functools import cache

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

from osa import config
from osa.comum.io import ultima_coleta

ALBERS_BR = (
    "+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 "
    "+x_0=5000000 +y_0=10000000 +ellps=GRS80 +units=m +no_defs"
)
M2_POR_HA = 10_000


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


def recortar_por_municipio(gdf: gpd.GeoDataFrame, colunas: list[str] | None = None) -> gpd.GeoDataFrame:
    """Intersecta as feições com a malha municipal. Cada pedaço recebe o Geocodigo
    do município em que está; o que cai fora do território (ex.: mar) é descartado."""
    colunas = colunas or []
    feicoes = preparar(gdf[colunas + ["geometry"]])
    return gpd.overlay(feicoes, municipios(), how="intersection", keep_geom_type=True)


def _area_uniao_ha(geometrias) -> float:
    return shapely.union_all(np.asarray(geometrias)).area / M2_POR_HA


def area_por_municipio_e_ano(gdf: gpd.GeoDataFrame, coluna_ano: str) -> pd.DataFrame:
    """Área (ha) ocupada pelas feições em cada município e ano, sem dupla contagem.

    Uma feição passa a contar a partir do ano em `coluna_ano`; anos anteriores ao início
    da série contam desde o primeiro ano. Em cada município e ano, as feições vigentes são
    unidas (dissolve) antes do cálculo da área, de modo que trechos sobrepostos contam uma
    única vez. Municípios sem nenhuma feição recebem Valor 0.

    Retorna Geocodigo, Ano e Valor para todos os municípios e anos da série.
    """
    anos = np.arange(config.ANO_INICIO, config.ANO_FIM + 1)
    pecas = recortar_por_municipio(gdf, [coluna_ano])
    pecas[coluna_ano] = pecas[coluna_ano].clip(lower=config.ANO_INICIO)
    pecas = pecas[pecas[coluna_ano] <= config.ANO_FIM]

    linhas = []
    for geocodigo, grupo in pecas.groupby("Geocodigo"):
        # A área só muda nos anos em que surge uma nova feição no município
        for ano_mudanca in np.unique(grupo[coluna_ano]):
            vigentes = grupo.geometry[grupo[coluna_ano] <= ano_mudanca]
            linhas.append((geocodigo, int(ano_mudanca), _area_uniao_ha(vigentes)))

    mudancas = pd.DataFrame(linhas, columns=["Geocodigo", "Ano", "Valor"])
    grade = pd.MultiIndex.from_product(
        [municipios()["Geocodigo"], anos], names=["Geocodigo", "Ano"]
    ).to_frame(index=False)
    resultado = grade.merge(mudancas, on=["Geocodigo", "Ano"], how="left")
    resultado["Valor"] = resultado.groupby("Geocodigo")["Valor"].ffill().fillna(0.0)
    return resultado
