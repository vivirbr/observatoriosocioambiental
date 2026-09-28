"""Executa um indicador de ponta a ponta: calcula, padroniza, valida e salva."""

from pathlib import Path

import pandas as pd

from osa import catalogo, config, indicadores
from osa.comum.io import salvar_indicador
from osa.comum.validacao import validar


def padronizar(df: pd.DataFrame, tipo: str) -> pd.DataFrame:
    df = df[["Geocodigo", "Ano", "Valor"]].dropna(subset=["Valor"])
    df = df[df["Ano"].between(config.ANO_INICIO, config.ANO_FIM)]
    df = df.astype({"Geocodigo": "int64", "Ano": "int64", "Valor": "float64"})
    df = df.assign(Tipo=tipo).sort_values(["Geocodigo", "Ano"]).reset_index(drop=True)
    return df[config.COLUNAS_SAIDA]


def processar(id_: str) -> Path:
    ind = catalogo.carregar()[id_]
    funcoes = indicadores.registro()
    if id_ not in funcoes:
        raise NotImplementedError(f"indicador '{id_}' ({ind.tipo}) ainda não implementado")

    df = padronizar(funcoes[id_](), ind.tipo)
    validar(df, ind.tipo)
    return salvar_indicador(df, ind)
