"""Processamento dos indicadores, um módulo por tema.

Cada indicador é uma função sem argumentos, registrada com @indicador("<id>"),
que retorna um DataFrame com as colunas Geocodigo, Ano e Valor. A coluna Tipo,
o recorte de anos, a validação e a gravação ficam a cargo de osa.pipeline.
"""

import importlib
import pkgutil
from collections.abc import Callable

import pandas as pd

FuncaoIndicador = Callable[[], pd.DataFrame]

_REGISTRO: dict[str, FuncaoIndicador] = {}


def indicador(id_: str):
    def registrar(funcao: FuncaoIndicador) -> FuncaoIndicador:
        if id_ in _REGISTRO:
            raise ValueError(f"indicador '{id_}' registrado duas vezes")
        _REGISTRO[id_] = funcao
        return funcao

    return registrar


def registro() -> dict[str, FuncaoIndicador]:
    for modulo in pkgutil.iter_modules(__path__):
        importlib.import_module(f"{__name__}.{modulo.name}")
    return _REGISTRO
