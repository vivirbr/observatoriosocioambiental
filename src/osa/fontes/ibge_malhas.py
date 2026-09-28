"""IBGE - Malha municipal.

Base de todas as agregações espaciais por município. Usa-se a malha mais recente para
todos os anos da série.

https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html
"""

import difflib
import re
import unicodedata
from functools import cache
from pathlib import Path

import geopandas as gpd
import pandas as pd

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
    """Retorna Geocodigo, Municipio, UF (sigla), Estado (nome) e geometry (SIRGAS 2000)."""
    coleta = coleta or ultima_coleta(FONTE)
    gdf = gpd.read_file(_arquivo(coleta), columns=["CD_MUN", "NM_MUN", "SIGLA_UF", "NM_UF"])
    gdf = gdf.rename(
        columns={"CD_MUN": "Geocodigo", "NM_MUN": "Municipio", "SIGLA_UF": "UF", "NM_UF": "Estado"}
    )
    gdf["Geocodigo"] = gdf["Geocodigo"].astype("int64")
    return gdf[~gdf["Geocodigo"].isin(CODIGOS_NAO_MUNICIPIOS)].reset_index(drop=True)


def normalizar_nome(nome: str) -> str:
    """Minúsculas, sem acentos, com hífen e apóstrofo tratados como espaço."""
    sem_acento = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[-'`´’]", " ", sem_acento).lower().split())


def geocodigo_por_nome(municipios: pd.Series, estados: pd.Series) -> pd.Series:
    """Geocódigo IBGE a partir do nome do município e do nome (ou sigla) do estado.
    Retorna <NA> onde não houver correspondência exata após normalização."""
    malha = ler().drop(columns="geometry")
    indice = {}
    for linha in malha.itertuples():
        for uf in (linha.UF, linha.Estado):
            indice[(normalizar_nome(linha.Municipio), normalizar_nome(uf))] = linha.Geocodigo
    chaves = zip(municipios.map(normalizar_nome), estados.map(normalizar_nome))
    return pd.Series([indice.get(c) for c in chaves], index=municipios.index, dtype="Int64")


@cache
def _nomes_por_uf() -> dict[str, dict[str, int]]:
    """{sigla UF: {nome normalizado: geocódigo}}"""
    indice: dict[str, dict[str, int]] = {}
    for linha in ler().drop(columns="geometry").itertuples():
        indice.setdefault(linha.UF, {})[normalizar_nome(linha.Municipio)] = linha.Geocodigo
    return indice


def geocodigo_aproximado(nome: str, uf: str, similaridade_minima: float = 0.88) -> int | None:
    """Geocódigo do município de nome mais parecido dentro da UF (sigla), tolerando erros de
    digitação (ex.: "COROMADEL" -> Coromandel). None se nada atingir a similaridade mínima."""
    nomes = _nomes_por_uf().get(uf, {})
    alvo = normalizar_nome(nome)
    if alvo in nomes:
        return nomes[alvo]
    parecidos = difflib.get_close_matches(alvo, nomes, n=1, cutoff=similaridade_minima)
    return nomes[parecidos[0]] if parecidos else None
