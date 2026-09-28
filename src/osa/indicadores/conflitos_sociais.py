"""Tema: Conflitos sociais."""

import pandas as pd

from osa.fontes import mte
from osa.indicadores import indicador


@indicador("cs05")
def trabalho_escravo_mte() -> pd.DataFrame:
    """Trabalhadores em situação análoga à escravidão no cadastro de empregadores do MTE, por
    município do estabelecimento e ano da ação fiscal.

    O cadastro é uma lista vigente (cada empregador fica dois anos), então só aparecem os anos
    das ações ainda listadas. Municípios sem registro não recebem linha.
    """
    cadastro = mte.ler()
    sem_municipio = cadastro["Geocodigo"].isna()
    print(f"  cs05: {int(cadastro.loc[sem_municipio, 'Trabalhadores'].sum())} trabalhadores "
          f"({sem_municipio.sum()} empregadores) sem município identificável no endereço")
    localizados = cadastro[~sem_municipio]
    return (
        localizados.groupby(["Geocodigo", "Ano"], as_index=False)["Trabalhadores"].sum()
        .rename(columns={"Trabalhadores": "Valor"})
    )
