"""Índice de pressão socioambiental: notas de 0 a 100 por tema e no total.

1. Cada indicador vira uma nota de 0 a 100 pelo percentil com zero fixo (ver `escala`).
2. A nota do tema é a média das notas dos indicadores disponíveis no município e ano,
   escalonada de novo de 0 a 100.
3. A pressão socioambiental é a média das notas dos temas disponíveis, escalonada de 0 a 100.

Indicadores ausentes num município e ano não entram na média (divide-se pelo número de
indicadores ou temas disponíveis). Indicadores sem série anual (situação atual das categorias
fundiárias, risco climático; ver TEMAS_ESTATICOS) são repetidos em todos os anos. Em todos os indicadores, valor maior
significa mais pressão. Os percentis são calculados sobre toda a série 2002-2025, para que as
notas sejam comparáveis entre anos.
"""

import pandas as pd

from osa import catalogo, config

PREFIXO_TEMA = "tema_"
TIPO_PRESSAO = "pressao_socioambiental"


def escala(valores: pd.Series) -> pd.Series:
    """Percentil de 0 a 100 com zero fixo: o menor valor (em geral 0) recebe 0, o maior recebe
    100, e empates recebem a mesma nota (a do primeiro da fila). Assim os muitos municípios sem
    ocorrência ficam em 0, e não numa posição intermediária."""
    posicao = valores.rank(method="min")
    maximo = posicao.max()
    if maximo <= 1:
        return pd.Series(0.0, index=valores.index)
    return (posicao - 1) / (maximo - 1) * 100


# Temas sem série anual (situação atual das categorias fundiárias; ano de referência do
# AdaptaBrasil): seus indicadores valem para todos os anos da série
TEMAS_ESTATICOS = {"categorias_fundiarias", "risco_climatico"}


def _repetir_estaticos(dados: pd.DataFrame) -> pd.DataFrame:
    anos = pd.DataFrame({"Ano": range(config.ANO_INICIO, config.ANO_FIM + 1)})
    estaticos = dados["tema"].isin(TEMAS_ESTATICOS)
    repetidos = dados[estaticos].drop(columns="Ano").merge(anos, how="cross")
    return pd.concat([dados[~estaticos], repetidos], ignore_index=True)


def calcular(indicadores: pd.DataFrame) -> pd.DataFrame:
    """Recebe os indicadores (Geocodigo, Ano, Valor, Tipo) e devolve as notas dos temas e da
    pressão socioambiental no mesmo formato."""
    tema_do_tipo = {ind.tipo: ind.tema for ind in catalogo.carregar().values()}
    dados = indicadores.dropna(subset=["Valor"]).assign(tema=lambda d: d["Tipo"].map(tema_do_tipo))
    dados = _repetir_estaticos(dados)
    dados["nota"] = dados.groupby("Tipo")["Valor"].transform(escala)

    temas = dados.groupby(["Geocodigo", "Ano", "tema"], as_index=False)["nota"].mean()
    temas["nota"] = temas.groupby("tema")["nota"].transform(escala)

    pressao = temas.groupby(["Geocodigo", "Ano"], as_index=False)["nota"].mean()
    pressao["nota"] = escala(pressao["nota"])

    saida = pd.concat([
        temas.assign(Tipo=PREFIXO_TEMA + temas["tema"]),
        pressao.assign(Tipo=TIPO_PRESSAO),
    ], ignore_index=True)
    return saida.rename(columns={"nota": "Valor"})[config.COLUNAS_SAIDA]
