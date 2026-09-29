"""Junta os CSVs de todos os indicadores prontos em um único arquivo."""

from pathlib import Path

import pandas as pd

from osa import catalogo, config
from osa.comum.io import caminho_saida
from osa.comum.validacao import validar

ARQUIVO_CONSOLIDADO = config.PROCESSED / "indicadores_consolidados.csv"


def consolidar(destino: Path = ARQUIVO_CONSOLIDADO) -> tuple[Path, list[str]]:
    """Concatena os CSVs em data/processed/<tema>/ na ordem do catálogo, validando cada um.
    Retorna o arquivo gerado e a lista de indicadores do catálogo que ainda não têm CSV."""
    partes, ausentes = [], []
    for ind in catalogo.carregar().values():
        arquivo = caminho_saida(ind)
        if not arquivo.exists():
            ausentes.append(ind.id)
            continue
        df = pd.read_csv(arquivo)
        validar(df, ind.tipo)
        partes.append(df)
    consolidado = pd.concat(partes, ignore_index=True)[config.COLUNAS_SAIDA]
    destino.parent.mkdir(parents=True, exist_ok=True)
    consolidado.to_csv(destino, index=False)
    return destino, ausentes
