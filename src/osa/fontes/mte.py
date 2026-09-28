"""MTE - Cadastro de Empregadores que tenham submetido trabalhadores a condições análogas às de
escravo ("lista suja"), da Inspeção do Trabalho.

https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/areas-de-atuacao/combate-ao-trabalho-escravo-e-analogo-ao-de-escravo

O cadastro é uma lista vigente: cada empregador permanece nela por dois anos após a inclusão
(depois da decisão administrativa sem recurso). Não há histórico oficial das versões anteriores.
"""

import re
from pathlib import Path

import pandas as pd

from osa.comum.http import baixar
from osa.comum.io import pasta_coleta, ultima_coleta
from osa.fontes import ibge_malhas

FONTE = "mte"
# O DF é um único município; o cadastro o descreve por região administrativa (Taguatinga etc.)
GEOCODIGO_BRASILIA = 5300108
URL = (
    "https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/areas-de-atuacao/"
    "cadastro_de_empregadores.csv"
)
ARQUIVO = "cadastro_de_empregadores.csv"

_UF_NO_FIM = re.compile(r"[/\s\-–]\s*([A-Z]{2})[\s.,]*$")
_PREFIXOS = re.compile(
    r"^(?:.*\b(?:ZONA RURAL|MUNIC[ÍIÌ]PIOS?|CIDADES?|DISTRITO)\s+(?:D[EOA]S?\s+)?|D[EOA]\s+|EM\s+)",
    re.IGNORECASE,
)


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    baixar(URL, destino / ARQUIVO)
    return destino


def municipio_do_endereco(endereco: str, uf_padrao: str | None) -> int | None:
    """Geocódigo do município citado no fim do endereço do estabelecimento.

    O endereço é texto livre ("..., ZONA RURAL - MONTEZUMA/MG", "...MUNICÍPIO DE X/PA").
    Usa a UF do fim do endereço (ou `uf_padrao`) e testa os trechos separados por vírgula,
    hífen ou barra, do último para o primeiro."""
    if not isinstance(endereco, str):
        return None
    texto = endereco.strip()
    m = _UF_NO_FIM.search(texto)
    uf = m[1] if m else uf_padrao
    if m:
        texto = texto[: m.start()]
    if not uf:
        return None
    if uf == "DF":
        return GEOCODIGO_BRASILIA
    for trecho in reversed(re.split(r"\s*[,;/]\s*|\s+[-–]\s*|\s*[-–]\s+", texto)):
        trecho = _PREFIXOS.sub("", trecho).strip(" .")
        if len(trecho) >= 3 and (geocodigo := ibge_malhas.geocodigo_aproximado(trecho, uf)):
            return geocodigo
    return None


def ler(coleta: Path | None = None) -> pd.DataFrame:
    """Empregadores do cadastro com Ano (da ação fiscal), trabalhadores e Geocodigo."""
    arquivo = (coleta or ultima_coleta(FONTE)) / ARQUIVO
    df = pd.read_csv(arquivo, sep=";", encoding="latin1", dtype=str)
    df = df.rename(columns={"Ano da ação fiscal": "Ano", "Trabalhadores envolvidos": "Trabalhadores"})
    df = df[df["Estabelecimento"].notna()].copy()
    df["Ano"] = pd.to_numeric(df["Ano"], errors="coerce").astype("Int64")
    df["Trabalhadores"] = pd.to_numeric(df["Trabalhadores"], errors="coerce")
    df["Geocodigo"] = [
        municipio_do_endereco(e, uf) for e, uf in zip(df["Estabelecimento"], df["UF"])
    ]
    df["Geocodigo"] = df["Geocodigo"].astype("Int64")
    return df
