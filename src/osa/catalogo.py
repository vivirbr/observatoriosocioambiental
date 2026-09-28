"""Leitura do catálogo de indicadores (catalogo/indicadores.yaml)."""

from dataclasses import dataclass, field
from functools import cache

import yaml

from osa import config


@dataclass(frozen=True)
class Indicador:
    id: str
    tipo: str
    tema: str
    nome: str
    descricao: str
    unidade: str
    fonte: str
    obtencao: str
    status: str
    fontes_complementares: tuple[str, ...] = field(default_factory=tuple)


@cache
def carregar() -> dict[str, Indicador]:
    """Retorna os indicadores do catálogo, indexados pelo id (ex.: 'pr06')."""
    with open(config.CATALOGO, encoding="utf-8") as f:
        bruto = yaml.safe_load(f)

    indicadores = {}
    for tema, itens in bruto.items():
        for item in itens:
            item = dict(item)
            item["fontes_complementares"] = tuple(item.get("fontes_complementares", ()))
            ind = Indicador(tema=tema, **item)
            if ind.id in indicadores:
                raise ValueError(f"id duplicado no catálogo: {ind.id}")
            indicadores[ind.id] = ind
    return indicadores
