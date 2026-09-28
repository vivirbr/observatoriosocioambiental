"""Tema: Categorias fundiárias.

Situação atual das bases (Ano = ANO_SITUACAO_ATUAL). Cada categoria é calculada de forma
independente e sem sobreposição interna: as feições da categoria são unidas antes do
cálculo da área (ver osa.comum.geo).
"""

import pandas as pd

from osa import config
from osa.comum import geo
from osa.fontes import funai, ibge_malhas, incra, mma_cnuc, tonomapa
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



@indicador("cf05")
def comunidades_tonomapa() -> pd.DataFrame:
    """Comunidades públicas por município declarado no cadastro. Quando o nome declarado não
    corresponde a nenhum município do IBGE, usa-se o município do ponto de referência."""
    comunidades = tonomapa.ler()
    comunidades["Geocodigo"] = ibge_malhas.geocodigo_por_nome(
        comunidades["municipio"], comunidades["estado"]
    )
    por_nome = comunidades["Geocodigo"].dropna().astype("int64").value_counts()

    sem_nome = comunidades[comunidades["Geocodigo"].isna() & ~comunidades.geometry.is_empty]
    por_ponto = geo.contagem_por_municipio(sem_nome).set_index("Geocodigo")["Valor"]

    perdidas = comunidades["Geocodigo"].isna().sum() - int(por_ponto.sum())
    print(f"  cf05: {int(por_nome.sum())} pelo nome, {int(por_ponto.sum())} pelo ponto, "
          f"{perdidas} sem município")
    total = por_ponto.add(por_nome, fill_value=0).rename_axis("Geocodigo").rename("Valor")
    return _situacao_atual(total.reset_index())


@indicador("cf06")
def aldeias_tis_em_estudo() -> pd.DataFrame:
    aldeias = funai.ler("aldeias_pontos")
    aldeias = aldeias[aldeias["flag_ativo"] == "A"]
    # TIs em estudo ainda sem poligonal; as que já têm poligonal entram na área do cf01
    tis_em_estudo = funai.ler("tis_pontos")
    pontos = pd.concat([aldeias[["geometry"]], tis_em_estudo[["geometry"]]], ignore_index=True)
    return _situacao_atual(geo.contagem_por_municipio(pontos))
