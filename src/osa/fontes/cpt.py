"""CPT - Conflitos no Campo (Centro de Documentação Dom Tomás Balduino, CEDOC).

Fonte manual: planilhas por ocorrência, de 2002 a 2025, cedidas pelo CEDOC da CPT a pedido do
projeto (set/2026). Ficam em data/manual/cpt/, com os nomes originais. Cada linha traz o
código IBGE do município primário do conflito ("Municipio Primario Cod").

O painel público da CPT (https://cptnacional.org.br/acervo/conflitos-no-campo/painel-de-conflitos-no-campo/)
só mostra totais por estado, e os Cadernos de Conflitos só trazem tabelas municipais até 2022.
"""

from pathlib import Path

import pandas as pd

from osa import config

FONTE = "cpt"
PASTA = config.MANUAL / FONTE
PLANILHAS = {
    "terra": "Ocorrências de Conflitos por Terra – 2002-2025.xlsx",
    "agua": "Ocorrências de Conflitos por Água 2002-2025.xlsx",
    "trabalho": "Ocorrências de Conflitos Trabalhistas – 2002-2025.xlsx",
    # Uma linha por tipo de violência: uma pessoa que sofreu duas violências aparece duas vezes
    "violencias": "Violência Contra a Pessoa 2002-2025.xlsx",
    # Uma linha por grupo de vítimas, com todas as violências que sofreram: número de pessoas
    "vitimas": "Violência contra a Pessoa - Nº de Vítimas – 2002-2025.xlsx",
}
COLUNA_MUNICIPIO = "Municipio Primario Cod"


def obter() -> Path:
    faltando = [a for a in PLANILHAS.values() if not (PASTA / a).exists()]
    if faltando:
        raise FileNotFoundError(f"Fonte manual (CEDOC/CPT). Faltam em {PASTA}/: {', '.join(faltando)}")
    print("  fonte manual: planilhas já presentes em data/manual/cpt/")
    return PASTA


def ler(planilha: str) -> pd.DataFrame:
    """Registros da planilha, sem as linhas de total e de crédito do fim, com Ano e Geocodigo
    inteiros."""
    df = pd.read_excel(PASTA / PLANILHAS[planilha], sheet_name=0, header=1)
    df["Ano"] = pd.to_numeric(df["Ano"], errors="coerce")
    df = df[df["Ano"].notna()].copy()
    df["Geocodigo"] = pd.to_numeric(df[COLUNA_MUNICIPIO], errors="coerce")
    return df.astype({"Ano": "int64"})


def totais_publicados(planilha: str) -> pd.Series | None:
    """Totais por ano da aba-resumo da planilha, quando houver, para conferência."""
    abas = {"trabalho": ("Total", "Contagem"), "vitimas": ("Número de Vítimas", "Soma - Numero De Pessoas")}
    if planilha not in abas:
        return None
    aba, coluna = abas[planilha]
    df = pd.read_excel(PASTA / PLANILHAS[planilha], sheet_name=aba)
    df["Ano"] = pd.to_numeric(df["Ano"], errors="coerce")
    return df.dropna(subset=["Ano"]).astype({"Ano": "int64"}).set_index("Ano")[coluna]
