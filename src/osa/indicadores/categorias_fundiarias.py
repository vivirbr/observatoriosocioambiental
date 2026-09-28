"""Tema: Categorias fundiárias.

Situação atual das bases (Ano = ANO_SITUACAO_ATUAL). Cada categoria é calculada de forma
independente e sem sobreposição interna: as feições da categoria são unidas antes do
cálculo da área (ver osa.comum.geo).
"""

import pandas as pd

from osa import config
from osa.comum import geo
from osa.fontes import funai, incra, mma_cnuc
from osa.indicadores import indicador

ANO_SITUACAO_ATUAL = config.ANO_FIM


def _situacao_atual(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(Ano=ANO_SITUACAO_ATUAL)


@indicador("cf01")
def terras_indigenas() -> pd.DataFrame:
    # Todas as TIs com poligonal, em qualquer fase do processo de demarcação
    return _situacao_atual(geo.area_por_municipio(funai.ler("tis_poligonais_portarias")))


@indicador("cf02")
def ucs_uso_sustentavel() -> pd.DataFrame:
    ucs = mma_cnuc.ler()
    ucs = ucs[ucs[mma_cnuc.COLUNA_GRUPO] == mma_cnuc.GRUPO_USO_SUSTENTAVEL]
    return _situacao_atual(geo.area_por_municipio(ucs))


@indicador("cf03")
def territorios_quilombolas() -> pd.DataFrame:
    quilombolas = incra.ler("quilombolas")
    # Todas as fases do reconhecimento (RTID, portaria, decreto, título), exceto título anulado
    quilombolas = quilombolas[quilombolas["fase"].fillna("") != "TITULO ANULADO"]
    return _situacao_atual(geo.area_por_municipio(quilombolas))


@indicador("cf04")
def assentamentos() -> pd.DataFrame:
    return _situacao_atual(geo.area_por_municipio(incra.ler("assentamentos")))


@indicador("cf06")
def aldeias_tis_em_estudo() -> pd.DataFrame:
    aldeias = funai.ler("aldeias_pontos")
    aldeias = aldeias[aldeias["flag_ativo"] == "A"]
    # TIs em estudo ainda sem poligonal; as que já têm poligonal entram na área do cf01
    tis_em_estudo = funai.ler("tis_pontos")
    pontos = pd.concat([aldeias[["geometry"]], tis_em_estudo[["geometry"]]], ignore_index=True)
    return _situacao_atual(geo.contagem_por_municipio(pontos))
