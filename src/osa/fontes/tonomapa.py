"""Tô no Mapa - automapeamento de territórios de povos e comunidades tradicionais e
agricultores familiares (IPAM, ISPN, Rede Cerrado e Instituto Cerrados).

Não há API pública nem download. O mapa público (https://tonomapa.org.br/mapa/) embute, no
HTML da página abaixo, um array JavaScript com todas as comunidades: as públicas trazem
município, estado e um ponto de referência (`poligonoMarker`, [lat, lon]); as não públicas
vêm sem localização.
"""

import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

from osa.comum.http import baixar
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "tonomapa"
URL_MAPA = "https://tonomapa.eita.org.br/relatorios/mapa_publico"
ARQUIVO = "mapa_publico.html"

_INICIO_REGISTRO = re.compile(r"\n\s*\{\s*\n\s*id:\s*")
_CAMPOS = {
    "nome": r"nome:\s*'((?:[^'\\]|\\.)*)'",
    "publico": r"publico:\s*(true|false)",
    "municipio": r"municipio:\s*'((?:[^'\\]|\\.)*)'",
    "estado": r"estado:\s*'((?:[^'\\]|\\.)*)'",
    "qtde_familias": r"qtde_familias:\s*(\d+)",
    "status_revisao": r'statusRevisao:\s*"([^"]*)"',
    "marcador": r"poligonoMarker:\s*\[\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\]",
}


def _decodificar(texto: str) -> str:
    """Desfaz escapes de string JavaScript (ex.: Igarapé\\u002DAçu, d\\'Água)."""
    texto = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m[1], 16)), texto)
    return texto.replace("\\'", "'")


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    baixar(URL_MAPA, destino / ARQUIVO)
    return destino


def interpretar(html: str) -> pd.DataFrame:
    """Uma linha por comunidade, com lat/lon do marcador quando houver."""
    linhas = []
    for bloco in _INICIO_REGISTRO.split(html)[1:]:
        registro = {"id": int(re.match(r"\d+", bloco).group())}
        for campo, padrao in _CAMPOS.items():
            m = re.search(padrao, bloco)
            if campo == "marcador":
                registro["lat"], registro["lon"] = (float(m[1]), float(m[2])) if m else (None, None)
            else:
                registro[campo] = _decodificar(m[1]) if m else None
        registro["publico"] = registro["publico"] == "true"
        linhas.append(registro)
    return pd.DataFrame(linhas)


def ler(coleta: Path | None = None) -> gpd.GeoDataFrame:
    """Comunidades públicas (as que têm município ou ponto de referência), em SIRGAS 2000.
    A geometria é vazia quando não há ponto."""
    html = ((coleta or ultima_coleta(FONTE)) / ARQUIVO).read_text(encoding="utf-8")
    df = interpretar(html)
    df = df[df["publico"] & (df["municipio"].notna() | df["lat"].notna())]
    return gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df["lon"], df["lat"]), crs="EPSG:4674")
