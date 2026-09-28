"""Tema: Impactos ambientais."""

import os
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from osa import config
from osa.comum import geo
from osa.comum.io import ultima_coleta
from osa.fontes import ibama, ibge_malhas, icv, inpe_prodes, mapbiomas_fogo
from osa.indicadores import indicador


@indicador("ia01")
def desmatamento_prodes() -> pd.DataFrame:
    """Incremento anual de desmatamento (ha) por município, somando todos os biomas.

    O Ano segue a convenção do Prodes: o ano 2025 cobre agosto/2024 a julho/2025.
    """
    anos = []
    for ano in inpe_prodes.anos():
        print(f"  ia01: {ano}")
        # A união por município evita dupla contagem onde polígonos de biomas vizinhos se tocam
        anos.append(geo.area_por_municipio(inpe_prodes.ler_ano(ano)).assign(Ano=ano))
    return pd.concat(anos, ignore_index=True)


# Último ano Prodes na base do ICV (ago/2023 a jul/2024)
ANO_FIM_ICV = 2024


@indicador("ia02")
def desmatamento_sem_asv() -> pd.DataFrame:
    """Área (ha) desmatada sem autorização de supressão de vegetação, por município e ano.

    Usa os polígonos Prodes classificados pelo ICV como "Sem ASV" (Amazônia e Cerrado). Os
    anos seguem a série comum do ia01 (desde inpe_prodes.ANO_INICIO_SERIE) até o último ano
    da base do ICV.
    """
    anos = []
    for ano in range(inpe_prodes.ANO_INICIO_SERIE, min(ANO_FIM_ICV, config.ANO_FIM) + 1):
        print(f"  ia02: {ano}")
        poligonos = icv.ler_prodes(ano)
        sem_asv = poligonos[poligonos["Indicio"] == icv.SEM_ASV]
        anos.append(geo.area_por_municipio(sem_asv).assign(Ano=ano))
    return pd.concat(anos, ignore_index=True)


# Tipo de infração do auto vinculado ao embargo que caracteriza dano à vegetação
TIPO_INFRACAO_FLORA = "Flora"


@indicador("ia03")
def embargos_ibama() -> pd.DataFrame:
    """Número de embargos do IBAMA por desmatamento/dano à vegetação, por município e ano.

    Conta os termos de embargo válidos cujo auto de infração é do tipo "Flora" (infrações
    contra a flora do Decreto 6.514/2008: desmatar, destruir ou danificar vegetação nativa,
    APP, reserva legal etc.), pelo município e pelo ano da data do embargo. É o único critério
    disponível de forma consistente em toda a série; o tipo de área e o enquadramento legal do
    próprio termo só existem a partir de 2014 e 2019.
    """
    embargos = ibama.ler_embargos()
    autos = ibama.ler_autos(["TIPO_INFRACAO"])
    embargos = embargos.merge(autos, on="SEQ_AUTO_INFRACAO", how="left")
    flora = embargos[embargos["TIPO_INFRACAO"] == TIPO_INFRACAO_FLORA].copy()
    flora["Ano"] = flora["DAT_EMBARGO"].dt.year

    municipios = ibge_malhas.ler()["Geocodigo"]
    fora_da_malha = ~flora["COD_MUNICIPIO"].isin(municipios)
    if fora_da_malha.any():
        print(f"  ia03: {fora_da_malha.sum()} embargos com código de município inválido descartados")
    flora = flora[~fora_da_malha]

    contagem = flora.groupby(["COD_MUNICIPIO", "Ano"]).size().rename("Valor")
    grade = pd.MultiIndex.from_product(
        [municipios, range(config.ANO_INICIO, config.ANO_FIM + 1)], names=["COD_MUNICIPIO", "Ano"]
    )
    resultado = contagem.reindex(grade, fill_value=0).reset_index()
    return resultado.rename(columns={"COD_MUNICIPIO": "Geocodigo"}).astype({"Valor": float})


# Cada ano de área queimada tem ~500 mil polígonos e leva ~12 min; os anos são processados em
# paralelo e cada processo usa ~3 GB de memória. Ajuste OSA_PROCESSOS à máquina (padrão 2).
PROCESSOS_FOGO = int(os.environ.get("OSA_PROCESSOS", "2"))


def _area_queimada_ano(ano: int) -> pd.DataFrame:
    """Área queimada por município em um ano, com cache em data/interim: se o processamento for
    interrompido, os anos já calculados não são refeitos."""
    coleta = ultima_coleta(mapbiomas_fogo.FONTE)
    cache_arq = config.INTERIM / mapbiomas_fogo.FONTE / coleta.name / f"area_{ano}.parquet"
    if cache_arq.exists():
        return pd.read_parquet(cache_arq)
    df = geo.area_por_municipio(mapbiomas_fogo.ler(ano, coleta)).assign(Ano=ano)
    cache_arq.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(cache_arq)
    return df


@indicador("ia04")
def cicatriz_fogo() -> pd.DataFrame:
    """Área queimada no ano (ha) por município, MapBiomas Fogo Coleção 5."""
    geo.municipios()  # gera o cache da malha antes de abrir os processos
    anos = list(mapbiomas_fogo.anos())
    with ProcessPoolExecutor(PROCESSOS_FOGO) as executor:
        resultados = []
        for ano, df in zip(anos, executor.map(_area_queimada_ano, anos)):
            print(f"  ia04: {ano}")
            resultados.append(df)
    return pd.concat(resultados, ignore_index=True)
