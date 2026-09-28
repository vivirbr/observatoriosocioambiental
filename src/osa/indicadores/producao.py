"""Tema: Produção (IBGE - PAM e PPM)."""

import pandas as pd

from osa.fontes import ibge_sidra
from osa.indicadores import indicador


def _somar_categorias(consulta: str) -> pd.DataFrame:
    df = ibge_sidra.ler(consulta)
    return df.groupby(["Geocodigo", "Ano"], as_index=False)["Valor"].sum()


@indicador("pr01")
def borracha_area_plantada() -> pd.DataFrame:
    return _somar_categorias("pam_borracha")


@indicador("pr02")
def rebanho_bovino() -> pd.DataFrame:
    return _somar_categorias("ppm_bovino")


@indicador("pr03")
def cacau_area_plantada() -> pd.DataFrame:
    return _somar_categorias("pam_cacau")


@indicador("pr04")
def cafe_area_plantada() -> pd.DataFrame:
    return _somar_categorias("pam_cafe")


@indicador("pr05")
def dende_area_plantada() -> pd.DataFrame:
    return _somar_categorias("pam_dende")


@indicador("pr06")
def soja_area_plantada() -> pd.DataFrame:
    return _somar_categorias("pam_soja")
