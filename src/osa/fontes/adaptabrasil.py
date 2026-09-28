"""AdaptaBrasil MCTI - Índices de risco de impacto climático por município.

A API não é documentada; as rotas abaixo são as usadas pelo próprio painel
(https://sistema.adaptabrasil.mcti.gov.br). `/api/hierarquia` lista todos os indicadores,
com os anos disponíveis; `/api/mapa-dados/BR/municipio/<indicador>/<ano>/null` devolve o
valor de cada município. O cenário é `null` para o ano de referência (presente); projeções
(2030, 2050) exigem um cenário e não são usadas aqui.
"""

import json
from datetime import date
from pathlib import Path

import pandas as pd

from osa.comum.http import get_json
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "adaptabrasil"
URL_API = "https://sistema.adaptabrasil.mcti.gov.br/api"

# Indicadores baixados (id -> descrição curta)
INDICADORES = {
    2: "Risco de impacto do estresse hídrico (Recursos hídricos)",
    5001: "Risco de impacto da seca na disponibilidade de alimentos (Segurança alimentar)",
    5048: "Risco de impacto da seca no acesso e consumo de alimentos (Segurança alimentar)",
}


def ano_presente(indicador: dict) -> int:
    """Ano de referência do indicador: o mais recente que não é projeção."""
    return max(a for a in indicador["years"] if a <= date.today().year)


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    hierarquia = get_json(f"{URL_API}/hierarquia")
    (destino / "hierarquia.json").write_text(json.dumps(hierarquia, ensure_ascii=False), encoding="utf-8")
    por_id = {i["id"]: i for i in hierarquia}
    for id_ in INDICADORES:
        ano = ano_presente(por_id[id_])
        print(f"  indicador {id_} ({ano})")
        dados = get_json(f"{URL_API}/mapa-dados/BR/municipio/{id_}/{ano}/null")
        (destino / f"{id_}.json").write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    return destino


def ler(indicador: int, coleta: Path | None = None) -> pd.DataFrame:
    """Geocodigo, Ano e Valor (0 = menor risco, 1 = maior risco)."""
    coleta = coleta or ultima_coleta(FONTE)
    dados = json.loads((coleta / f"{indicador}.json").read_text(encoding="utf-8"))
    df = pd.DataFrame(dados)
    return pd.DataFrame({
        "Geocodigo": df["geocod_ibge"].astype("int64"),
        "Ano": df["year"].astype("int64"),
        "Valor": df["value"].astype(float),
    })
