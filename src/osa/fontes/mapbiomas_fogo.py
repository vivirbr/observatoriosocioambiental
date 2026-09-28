"""MapBiomas Fogo - Polígonos anuais de área queimada (Coleção 5).

Não há estatística municipal para download: o painel da plataforma calcula sob demanda e a
coleção no Dataverse não traz tabelas. Os vetores anuais estão no bucket público do MapBiomas.

https://brasil.mapbiomas.org/iniciativas-e-produtos/fogo/mapeamento-anual/anual/
"""

from pathlib import Path

import geopandas as gpd

from osa import config
from osa.comum.http import baixar
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "mapbiomas_fogo"
URL = (
    "https://storage.googleapis.com/mapbiomas-public/initiatives/brasil/collection_10/fire-col5/"
    "annual_burned_vectors_v1/mapbiomas_fire_collection5_burned_area_{ano}.zip"
)


def anos() -> range:
    return range(config.ANO_INICIO, config.ANO_FIM + 1)


def _arquivo(coleta: Path, ano: int) -> Path:
    return coleta / f"burned_area_{ano}.zip"


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    for ano in anos():
        if not _arquivo(destino, ano).exists():
            print(f"  {ano}")
        baixar(URL.format(ano=ano), _arquivo(destino, ano))
    return destino


# CRS de todos os arquivos da coleção. O zip de 2009 não traz o .prj.
CRS = "EPSG:4326"


def ler(ano: int, coleta: Path | None = None) -> gpd.GeoDataFrame:
    """Polígonos queimados no ano (todos com DN = 1)."""
    gdf = gpd.read_file(_arquivo(coleta or ultima_coleta(FONTE), ano), columns=["DN"])
    return gdf if gdf.crs else gdf.set_crs(CRS)
