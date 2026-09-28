"""Checagens do formato de saída comum a todos os indicadores."""

import pandas as pd

from osa import config


class ErroValidacao(ValueError):
    pass


def validar(df: pd.DataFrame, tipo: str) -> None:
    """Levanta ErroValidacao listando todos os problemas encontrados."""
    problemas = []

    if list(df.columns) != config.COLUNAS_SAIDA:
        raise ErroValidacao(f"[{tipo}] colunas {list(df.columns)} != {config.COLUNAS_SAIDA}")

    if df.empty:
        problemas.append("nenhuma linha")

    geo = df["Geocodigo"]
    if not pd.api.types.is_integer_dtype(geo):
        problemas.append("Geocodigo não é inteiro")
    elif not geo.between(1_000_000, 5_399_999).all():
        problemas.append("Geocodigo fora do padrão IBGE de 7 dígitos")

    ano = df["Ano"]
    if not pd.api.types.is_integer_dtype(ano):
        problemas.append("Ano não é inteiro")
    elif not ano.between(config.ANO_INICIO, config.ANO_FIM).all():
        problemas.append(f"Ano fora do intervalo {config.ANO_INICIO}-{config.ANO_FIM}")

    if not pd.api.types.is_numeric_dtype(df["Valor"]):
        problemas.append("Valor não é numérico")
    elif df["Valor"].isna().any():
        problemas.append(f"{df['Valor'].isna().sum()} valores nulos (remova-os)")

    if (df["Tipo"] != tipo).any():
        problemas.append(f"coluna Tipo deveria conter apenas '{tipo}'")

    duplicados = df.duplicated(["Geocodigo", "Ano"]).sum()
    if duplicados:
        problemas.append(f"{duplicados} linhas duplicadas de (Geocodigo, Ano)")

    if problemas:
        raise ErroValidacao(f"[{tipo}] " + "; ".join(problemas))
