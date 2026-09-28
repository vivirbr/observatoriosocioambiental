"""Tema: Categorias fundiárias.

Áreas por município e ano, sem sobreposição dentro de cada categoria: as feições
vigentes em cada ano são unidas antes do cálculo (ver osa.comum.geo).
"""

import pandas as pd

from osa.comum import geo
from osa.fontes import funai, icmbio
from osa.indicadores import indicador


@indicador("cf01")
def terras_indigenas() -> pd.DataFrame:
    tis = funai.ler("tis_poligonais_portarias")
    # A TI passa a contar a partir da primeira fase publicada (em geral, "em estudo").
    # TIs sem nenhuma data (ex.: reservas antigas) são consideradas anteriores a 2002.
    datas = tis.filter(like="data_").apply(pd.to_datetime, errors="coerce", utc=True)
    tis["ano_inicio"] = datas.min(axis=1).dt.year.fillna(0).astype(int)
    return geo.area_por_municipio_e_ano(tis, "ano_inicio")


@indicador("cf02")
def ucs_uso_sustentavel() -> pd.DataFrame:
    ucs = icmbio.ler()
    ucs = ucs[ucs["grupouc"] == "US"].copy()
    ucs["ano_inicio"] = pd.to_numeric(ucs["criacaoano"], errors="coerce").fillna(0).astype(int)
    return geo.area_por_municipio_e_ano(ucs, "ano_inicio")
