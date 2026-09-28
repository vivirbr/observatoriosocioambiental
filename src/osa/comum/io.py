"""Convenções de leitura e escrita de arquivos da pipeline.

Dados brutos ficam em data/raw/<fonte>/<AAAA-MM-DD>/, um diretório por coleta,
para que qualquer versão publicada possa ser reproduzida.
"""

from datetime import date
from pathlib import Path

import pandas as pd

from osa import config
from osa.catalogo import Indicador


def pasta_coleta(fonte: str, dia: date | None = None) -> Path:
    """Cria (se preciso) e retorna o diretório da coleta de hoje para a fonte."""
    pasta = config.RAW / fonte / (dia or date.today()).isoformat()
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def ultima_coleta(fonte: str) -> Path:
    """Retorna o diretório da coleta mais recente da fonte."""
    base = config.RAW / fonte
    coletas = sorted(p for p in base.glob("????-??-??") if p.is_dir()) if base.exists() else []
    if not coletas:
        raise FileNotFoundError(
            f"Nenhuma coleta encontrada para '{fonte}'. Rode: python -m osa obter {fonte}"
        )
    return coletas[-1]


def caminho_saida(indicador: Indicador) -> Path:
    return config.PROCESSED / indicador.tema / f"{indicador.tipo}.csv"


def salvar_indicador(df: pd.DataFrame, indicador: Indicador) -> Path:
    destino = caminho_saida(indicador)
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(destino, index=False)
    return destino
