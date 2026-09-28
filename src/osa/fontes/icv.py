"""ICV - Polígonos do Prodes (Amazônia e Cerrado, 2009-2024) cruzados com autorizações de
supressão de vegetação (ASV/UAS) compiladas pelo Instituto Centro de Vida.

Fonte manual, fornecida pelo ICV. O geodatabase (~500 MB) fica em data/manual/icv/, fora do
git por ser maior que o limite do GitHub. A nota metodológica acompanha o arquivo na mesma
pasta.
"""

import zipfile
from pathlib import Path

import geopandas as gpd

from osa import config

FONTE = "icv"
ARQUIVO_ZIP = config.MANUAL / FONTE / "prodes_amz_cerrado_sj_asv.gdb.zip"
CAMADA_PRODES = "prodes_amz_cerrado_2009a2024_sj_asv_ibama_pontos_sj_asv_pol"
SEM_ASV = "Sem ASV"


def obter() -> Path:
    if not ARQUIVO_ZIP.exists():
        raise FileNotFoundError(f"Fonte manual. Solicite o arquivo ao ICV e salve em {ARQUIVO_ZIP}")
    print("  fonte manual: arquivo já presente em data/manual/icv/")
    return ARQUIVO_ZIP.parent


def _gdb() -> Path:
    """Descompacta o geodatabase em data/interim (ler um .gdb dentro do zip é muito lento)."""
    destino = config.INTERIM / FONTE
    gdbs = list(destino.glob("*.gdb"))
    if not gdbs:
        destino.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ARQUIVO_ZIP) as z:
            z.extractall(destino)
        gdbs = list(destino.glob("*.gdb"))
    return gdbs[0]


def ler_prodes(ano: int) -> gpd.GeoDataFrame:
    """Polígonos Prodes de um ano, com a classificação do ICV em `Indicio`."""
    return gpd.read_file(
        _gdb(), layer=CAMADA_PRODES, columns=["year", "Bioma", "Indicio"], where=f"year = {ano}"
    )
