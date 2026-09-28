"""ICMBio - Limites das Unidades de Conservação federais (GeoServer da INDE).

https://www.gov.br/icmbio/pt-br/assuntos/dados_geoespaciais
"""

from pathlib import Path

import geopandas as gpd

from osa.comum.http import baixar_wfs
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "icmbio"
URL_WFS = "https://geoservicos.inde.gov.br/geoserver/ICMBio/ows"
CAMADA = "ICMBio:limiteucsfederais_a"


def _arquivo(coleta: Path) -> Path:
    return coleta / "limiteucsfederais_a.geojson"


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    baixar_wfs(URL_WFS, CAMADA, _arquivo(destino))
    return destino


def ler(coleta: Path | None = None) -> gpd.GeoDataFrame:
    return gpd.read_file(_arquivo(coleta or ultima_coleta(FONTE)))
