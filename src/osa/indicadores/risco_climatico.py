"""Tema: Risco climático (AdaptaBrasil MCTI).

Valores do ano de referência (presente) de cada índice; projeções não são usadas.
"""

import pandas as pd

from osa.fontes import adaptabrasil
from osa.indicadores import indicador


@indicador("rc01")
def risco_estresse_hidrico() -> pd.DataFrame:
    return adaptabrasil.ler(2)


@indicador("rc02")
def risco_seguranca_alimentar() -> pd.DataFrame:
    # "Acesso e consumo de alimentos": risco de impacto da seca pela instabilidade na
    # disponibilidade de alimentos para o acesso e consumo
    return adaptabrasil.ler(5048)
