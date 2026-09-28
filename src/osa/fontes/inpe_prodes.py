"""INPE - Prodes: incremento anual de desmatamento (supressão da vegetação nativa) por bioma.

Os polígonos são baixados do GeoServer do TerraBrasilis por bioma e ano, em páginas. O vetor
em lote não está disponível para Amazônia e Cerrado, e o WFS completo de todos os anos passa
de 6 milhões de polígonos.

https://terrabrasilis.dpi.inpe.br
"""

import json
import math
import re
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd

from osa import config
from osa.comum.http import baixar, get_texto
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "inpe_prodes"
URL_GEOSERVER = "https://terrabrasilis.dpi.inpe.br/geoserver/{workspace}/ows"

# Bioma -> camada de incremento anual. Para a Amazônia usa-se o recorte do bioma (e não o da
# Amazônia Legal), para não sobrepor ao Cerrado.
CAMADAS = {
    "amazonia": "prodes-amazon-nb:yearly_deforestation_biome",
    "cerrado": "prodes-cerrado-nb:yearly_deforestation",
    "caatinga": "prodes-caatinga-nb:yearly_deforestation",
    "mata_atlantica": "prodes-mata-atlantica-nb:yearly_deforestation",
    "pampa": "prodes-pampa-nb:yearly_deforestation",
    "pantanal": "prodes-pantanal-nb:yearly_deforestation",
}

# Primeiro ano com incremento anual em todos os biomas. Antes disso, Caatinga, Mata Atlântica,
# Pampa e Pantanal têm mapeamentos bienais (o "2016" deles cobre 2015 e 2016) e o Cerrado só
# é anual desde 2013. Para manter a série comparável entre biomas, todos começam aqui.
ANO_INICIO_SERIE = 2017

# O GeoServer devolve no máximo 50 mil feições por requisição, sem avisar que cortou
FEICOES_POR_PAGINA = 50_000
# ...e responde 429 quando recebe requisições em sequência rápida
PAUSA_ENTRE_REQUISICOES_S = 3


def anos() -> range:
    return range(ANO_INICIO_SERIE, config.ANO_FIM + 1)


def _params_base(camada: str, ano: int) -> dict:
    return {
        "service": "WFS",
        "version": "2.0.0",
        "request": "GetFeature",
        "typeNames": camada,
        "cql_filter": f"year={ano}",
        # "EPSG:4674" (e não a forma URN) garante a ordem longitude/latitude; sem isso o
        # WFS 2.0 devolve latitude/longitude
        "srsName": "EPSG:4674",
    }


def _url(camada: str) -> str:
    return URL_GEOSERVER.format(workspace=camada.split(":")[0])


def contar(camada: str, ano: int) -> int:
    xml = get_texto(_url(camada), {**_params_base(camada, ano), "resultType": "hits"})
    return int(re.search(r'numberMatched="(\d+)"', xml)[1])


def _pasta(coleta: Path, bioma: str, ano: int) -> Path:
    return coleta / bioma / str(ano)


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    manifesto_arq = destino / "manifesto.json"
    totais = json.loads(manifesto_arq.read_text()) if manifesto_arq.exists() else {}

    for bioma, camada in CAMADAS.items():
        for ano in anos():
            chave = f"{bioma}/{ano}"
            if chave not in totais:
                totais[chave] = contar(camada, ano)
                time.sleep(PAUSA_ENTRE_REQUISICOES_S)
            paginas = math.ceil(totais[chave] / FEICOES_POR_PAGINA)
            for pagina in range(paginas):
                arquivo = _pasta(destino, bioma, ano) / f"{pagina:02d}.zip"
                if arquivo.exists():
                    continue
                print(f"  {bioma} {ano} página {pagina + 1}/{paginas}")
                params = {
                    **_params_base(camada, ano),
                    "outputFormat": "SHAPE-ZIP",
                    # Sem propertyName: nas camadas fora da Amazônia, combiná-lo com o
                    # cql_filter dispara um erro no GeoServer ("Can handle 2 attributes only")
                    "sortBy": "fid",
                    "count": FEICOES_POR_PAGINA,
                    "startIndex": pagina * FEICOES_POR_PAGINA,
                }
                baixar(_url(camada), arquivo, params=params, timeout=900)
                time.sleep(PAUSA_ENTRE_REQUISICOES_S)
            manifesto_arq.write_text(json.dumps(totais, indent=2, sort_keys=True))
    return destino


def ler_ano(ano: int, coleta: Path | None = None) -> gpd.GeoDataFrame:
    """Polígonos de desmatamento de todos os biomas em um ano Prodes.

    Confere, para cada bioma, se o número de polígonos lidos bate com o total informado
    pelo servidor na coleta."""
    coleta = coleta or ultima_coleta(FONTE)
    totais = json.loads((coleta / "manifesto.json").read_text())
    partes = []
    for bioma in CAMADAS:
        arquivos = sorted(_pasta(coleta, bioma, ano).glob("*.zip"))
        gdf = pd.concat([gpd.read_file(a, columns=["year"]) for a in arquivos], ignore_index=True)
        esperado = totais[f"{bioma}/{ano}"]
        if len(gdf) != esperado:
            raise ValueError(f"{bioma} {ano}: {len(gdf)} polígonos lidos, servidor informou {esperado}")
        partes.append(gdf.assign(bioma=bioma))
    return gpd.GeoDataFrame(pd.concat(partes, ignore_index=True), crs=partes[0].crs)
