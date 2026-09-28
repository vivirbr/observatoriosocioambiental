"""IBAMA - Termos de embargo e autos de infração (dados abertos, atualização diária).

https://dadosabertos.ibama.gov.br/dataset/fiscalizacao-termo-de-embargo
https://dadosabertos.ibama.gov.br/dataset/fiscalizacao-auto-de-infracao

Os links do termo de embargo no portal CKAN estão desatualizados (apontam para
dados/TERMOS/...); o arquivo atual fica em dados/TERMOS_DE_EMBARGO/.
"""

import zipfile
from pathlib import Path

import pandas as pd

from osa.comum.http import baixar
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "ibama"
URL_BASE = "https://stibamadadosabertosprd.blob.core.windows.net/dados-abertos/dados"
ARQUIVOS = {
    "termo_de_embargo.csv": f"{URL_BASE}/TERMOS_DE_EMBARGO/TERMO_EMBARGO/termo_de_embargo.csv",
    "auto_infracao_csv.zip": f"{URL_BASE}/SIFISC/auto_infracao/auto_infracao/auto_infracao_csv.zip",
}

# Status de formulário que não representam um embargo em vigor
STATUS_INVALIDOS = {"Cancelado", "Substituído por outro", "Excluído"}


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    for nome, url in ARQUIVOS.items():
        print(f"  {nome}")
        baixar(url, destino / nome)
    return destino


def ler_embargos(coleta: Path | None = None) -> pd.DataFrame:
    """Termos de embargo válidos (um por SEQ_TAD), com data e município."""
    coleta = coleta or ultima_coleta(FONTE)
    colunas = ["SEQ_TAD", "DES_STATUS_FORMULARIO", "SIT_CANCELADO", "DAT_EMBARGO",
               "COD_MUNICIPIO", "SEQ_AUTO_INFRACAO", "TIPO_AREA"]
    df = pd.read_csv(coleta / "termo_de_embargo.csv", sep=";", dtype=str, usecols=colunas,
                     encoding="utf-8-sig")
    df = df.drop_duplicates("SEQ_TAD")
    df = df[(df["SIT_CANCELADO"] != "S") & ~df["DES_STATUS_FORMULARIO"].isin(STATUS_INVALIDOS)]
    df["SEQ_AUTO_INFRACAO"] = df["SEQ_AUTO_INFRACAO"].str.replace(r"\.0+$", "", regex=True)
    # Há datas digitadas com erro (ex.: 2925); viram NaT ou caem fora da série
    df["DAT_EMBARGO"] = pd.to_datetime(df["DAT_EMBARGO"], errors="coerce")
    df["COD_MUNICIPIO"] = pd.to_numeric(df["COD_MUNICIPIO"], errors="coerce").astype("Int64")
    return df


def ler_autos(colunas: list[str], coleta: Path | None = None) -> pd.DataFrame:
    """Autos de infração (um por SEQ_AUTO_INFRACAO). O zip traz um CSV por ano."""
    coleta = coleta or ultima_coleta(FONTE)
    colunas = ["SEQ_AUTO_INFRACAO", *colunas]
    with zipfile.ZipFile(coleta / "auto_infracao_csv.zip") as z:
        partes = [
            pd.read_csv(z.open(nome), sep=";", dtype=str, usecols=colunas, encoding="utf-8-sig")
            for nome in z.namelist() if nome.endswith(".csv")
        ]
    return pd.concat(partes, ignore_index=True).drop_duplicates("SEQ_AUTO_INFRACAO")
