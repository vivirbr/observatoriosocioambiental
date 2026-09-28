"""Módulos de obtenção de dados, um por fonte.

Cada módulo expõe `obter()`, que baixa os dados brutos para
data/raw/<fonte>/<AAAA-MM-DD>/ e retorna esse diretório, e funções de leitura
usadas pelos indicadores.
"""

import importlib
import pkgutil


def disponiveis() -> list[str]:
    return sorted(m.name for m in pkgutil.iter_modules(__path__))


def obter(fonte: str):
    if fonte not in disponiveis():
        raise ValueError(f"fonte '{fonte}' não implementada. Disponíveis: {disponiveis()}")
    modulo = importlib.import_module(f"{__name__}.{fonte}")
    return modulo.obter()
