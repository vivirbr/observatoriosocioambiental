"""Tema: Risco climático (AdaptaBrasil MCTI).

Valores do ano de referência (presente) de cada índice; projeções não são usadas.
"""

import pandas as pd

from osa.fontes import adaptabrasil
from osa.indicadores import indicador


@indicador("rc01")
def risco_estresse_hidrico() -> pd.DataFrame:
    return adaptabrasil.ler(2)
