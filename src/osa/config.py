"""Caminhos e parâmetros globais da pipeline."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

DADOS = RAIZ / "data"
RAW = DADOS / "raw"
MANUAL = DADOS / "manual"
INTERIM = DADOS / "interim"
PROCESSED = DADOS / "processed"

CATALOGO = RAIZ / "catalogo" / "indicadores.yaml"

# Série temporal publicada na plataforma
ANO_INICIO = 2002
ANO_FIM = 2025

# Formato de saída de todos os indicadores
COLUNAS_SAIDA = ["Geocodigo", "Ano", "Valor", "Tipo"]
