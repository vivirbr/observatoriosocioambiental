"""MMA - Cadastro Nacional de Unidades de Conservação (CNUC).

Limites de todas as UCs do país (federais, estaduais e municipais, incluindo RPPNs),
publicados em shapefile no portal de dados abertos do MMA.

https://dados.mma.gov.br/dataset/unidadesdeconservacao

O MMA passou a publicar algumas versões apenas por link do SharePoint, que exige login.
Nesse caso, baixe o zip pelo navegador e coloque-o em data/manual/mma_cnuc/ mantendo o
nome original (shp_cnuc_AAAA_MM*.zip): `ler()` usa sempre a versão mais recente entre a
baixada automaticamente e a manual.
"""

import re
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio

from osa import config
from osa.comum.http import baixar, get_json
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "mma_cnuc"
URL_CKAN = "https://dados.mma.gov.br/api/3/action/package_show"
DATASET = "unidadesdeconservacao"

COLUNA_GRUPO = "grupo"
GRUPO_USO_SUSTENTAVEL = "Uso Sustentável"

_VERSAO = re.compile(r"cnuc_(\d{4})_(\d{2})", re.IGNORECASE)


def _versao(nome: str) -> tuple[int, int]:
    m = _VERSAO.search(nome)
    return (int(m[1]), int(m[2])) if m else (0, 0)


def _recursos_shp() -> list[dict]:
    recursos = get_json(URL_CKAN, {"id": DATASET})["result"]["resources"]
    shp = [r for r in recursos if "shp" in (r.get("format") or "").lower()]
    return sorted(shp, key=lambda r: _versao(r["url"] + " " + (r.get("name") or "")), reverse=True)


def obter() -> Path:
    recursos = _recursos_shp()
    baixaveis = [r for r in recursos if r["url"].startswith("https://dados.mma.gov.br/")]
    if not baixaveis:
        raise RuntimeError("Nenhum shapefile do CNUC com download direto no portal do MMA")
    if recursos[0] is not baixaveis[0]:
        print(
            f"  aviso: há uma versão mais nova só no SharePoint ({recursos[0].get('name')}).\n"
            f"  Baixe pelo navegador e coloque em {config.MANUAL / FONTE}/\n"
            f"  {recursos[0]['url']}"
        )
    recurso = baixaveis[0]
    destino = pasta_coleta(FONTE)
    nome = recurso["url"].rsplit("/", 1)[-1]
    print(f"  {nome} (o servidor do MMA às vezes fica muito lento)")
    baixar(recurso["url"], destino / nome, timeout=900)
    return destino


def arquivo_mais_recente() -> Path:
    candidatos = list((config.MANUAL / FONTE).glob("*.zip"))
    try:
        candidatos += list(ultima_coleta(FONTE).glob("*.zip"))
    except FileNotFoundError:
        pass
    if not candidatos:
        raise FileNotFoundError(f"Nenhum shapefile do CNUC. Rode: python -m osa obter {FONTE}")
    return max(candidatos, key=lambda p: _versao(p.name))


def _corrigir_texto(valor):
    # O dbf tem campos UTF-8 truncados no meio de um caractere, o que quebra a leitura
    # direta em UTF-8. Lê-se em latin-1 e decodifica-se de volta, descartando o resto.
    return valor.encode("latin1").decode("utf-8", "ignore") if isinstance(valor, str) else valor


def ler(arquivo: Path | None = None) -> gpd.GeoDataFrame:
    """Polígonos das UCs. A camada de pontos (UCs sem poligonal) não tem área e é ignorada."""
    arquivo = arquivo or arquivo_mais_recente()
    camadas = [c for c, _ in pyogrio.list_layers(arquivo) if not c.endswith("_pontos")]
    gdf = gpd.read_file(arquivo, layer=camadas[0], encoding="latin1")
    for coluna in gdf.columns.drop("geometry"):
        if pd.api.types.is_string_dtype(gdf[coluna]):
            gdf[coluna] = gdf[coluna].map(_corrigir_texto)
    return gdf
