"""Junta os CSVs de todos os indicadores prontos em um único arquivo, junto com as notas
de 0 a 100 dos temas e da pressão socioambiental (ver osa.indice)."""

from pathlib import Path

import pandas as pd

from osa import catalogo, config, indice
from osa.comum.io import caminho_saida
from osa.comum.validacao import validar

ARQUIVO_CONSOLIDADO = config.PROCESSED / "indicadores_consolidados.csv"
CASAS_DECIMAIS = 1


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
    indicadores = pd.concat(partes, ignore_index=True)[config.COLUNAS_SAIDA]
    notas = indice.calcular(indicadores)
    if not notas["Valor"].between(0, 100).all():
        raise ValueError("notas fora do intervalo 0-100")
    consolidado = pd.concat([indicadores, notas], ignore_index=True)
    destino.parent.mkdir(parents=True, exist_ok=True)
    # O índice é calculado com precisão completa; só o arquivo final é gravado com 1 casa decimal
    consolidado.to_csv(destino, index=False, float_format=f"%.{CASAS_DECIMAIS}f")
    return destino, ausentes
