"""INCRA - Assentamentos de reforma agrária e áreas quilombolas (Acervo Fundiário).

Fonte manual: os servidores do INCRA não respondem de todas as redes. Baixe os shapefiles
"Brasil" pelo navegador e salve-os, sem renomear, em data/manual/incra/.

https://certificacao.incra.gov.br/csv_shp/export_shp.py
"""

from pathlib import Path

import geopandas as gpd

from osa import config

FONTE = "incra"
PASTA = config.MANUAL / FONTE
ARQUIVOS = {
    "assentamentos": "Assentamento Brasil.zip",
    "quilombolas": "Áreas de Quilombolas.zip",
}


def obter() -> Path:
    faltando = [a for a in ARQUIVOS.values() if not (PASTA / a).exists()]
    if faltando:
        raise FileNotFoundError(
            f"Fonte manual. Baixe em https://certificacao.incra.gov.br/csv_shp/export_shp.py "
            f"e salve em {PASTA}/: {', '.join(faltando)}"
        )
    print("  fonte manual: arquivos já presentes em data/manual/incra/")
    return PASTA


def ler(camada: str) -> gpd.GeoDataFrame:
    return gpd.read_file(PASTA / ARQUIVOS[camada])
