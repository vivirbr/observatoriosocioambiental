"""IBGE - Malha municipal.

Base de todas as agregações espaciais por município. Usa-se a malha mais recente para
todos os anos da série.

https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html
"""

from pathlib import Path

import geopandas as gpd

from osa.comum.http import baixar
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "ibge_malhas"
ANO_MALHA = 2025
URL = (
    "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/"
    f"municipio_{ANO_MALHA}/Brasil/BR_Municipios_{ANO_MALHA}.zip"
)

# Lagoa dos Patos e Lagoa Mirim têm código na malha, mas não são municípios
CODIGOS_NAO_MUNICIPIOS = {4300001, 4300002}


def _arquivo(coleta: Path) -> Path:
    return coleta / f"BR_Municipios_{ANO_MALHA}.zip"


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    baixar(URL, _arquivo(destino))
    return destino


def ler(coleta: Path | None = None) -> gpd.GeoDataFrame:
    """Retorna Geocodigo, Municipio, UF e geometry (SIRGAS 2000)."""
    coleta = coleta or ultima_coleta(FONTE)
    gdf = gpd.read_file(_arquivo(coleta), columns=["CD_MUN", "NM_MUN", "SIGLA_UF"])
    gdf = gdf.rename(columns={"CD_MUN": "Geocodigo", "NM_MUN": "Municipio", "SIGLA_UF": "UF"})
    gdf["Geocodigo"] = gdf["Geocodigo"].astype("int64")
    return gdf[~gdf["Geocodigo"].isin(CODIGOS_NAO_MUNICIPIOS)].reset_index(drop=True)
