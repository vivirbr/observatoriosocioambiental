"""FUNAI - Terras Indígenas (GeoServer WFS).

A camada `tis_poligonais_portarias` traz os polígonos de todas as TIs com poligonal
definida (em estudo, delimitadas, declaradas, homologadas, regularizadas etc.) e a data
de publicação de cada fase do processo de demarcação.

https://www.gov.br/funai/pt-br/atuacao/terras-indigenas/geoprocessamento-e-mapas
"""

from pathlib import Path

import geopandas as gpd

from osa.comum.http import baixar_wfs
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "funai"
URL_WFS = "https://geoserver.funai.gov.br/geoserver/Funai/wfs"
CAMADAS = {
    "tis_poligonais_portarias": "Funai:tis_poligonais_portarias",
    # TIs em estudo sem poligonal (apenas ponto) e aldeias: guardadas para referência,
    # não entram no cálculo de área
    "tis_pontos": "Funai:tis_pontos",
    "aldeias_pontos": "Funai:aldeias_pontos",
}


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    for nome, camada in CAMADAS.items():
        print(f"  {camada}")
        baixar_wfs(URL_WFS, camada, destino / f"{nome}.geojson")
    return destino


def ler(camada: str = "tis_poligonais_portarias", coleta: Path | None = None) -> gpd.GeoDataFrame:
    coleta = coleta or ultima_coleta(FONTE)
    return gpd.read_file(coleta / f"{camada}.geojson")
