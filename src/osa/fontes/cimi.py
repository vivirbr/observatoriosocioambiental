"""CIMI - Relatório "Violência contra os Povos Indígenas no Brasil" (anual, em PDF).

https://cimi.org.br/observatorio-da-violencia/edicoes-anteriores/

Cada caso é um bloco de campos rotulados, agrupado sob um cabeçalho de categoria
("Ameaça de morte / 20 casos") e de estado ("Acre / 1 caso"):

    04/2024
    VÍTIMA(S): Todo o povo
    POVO(S): Kariri-Xokó
    TERRA INDÍGENA: Kariri-Xocó
    MUNICÍPIO: Porto Real do Colégio
    DESCRIÇÃO: ...

O relatório é diagramado em duas colunas; o texto é extraído coluna a coluna.
"""

import json
import re
from pathlib import Path

import pandas as pd

from osa import config
from osa.comum.http import baixar
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "cimi"

# Ano do relatório -> PDF (edições em português)
# Relatório (dados do ano) -> PDF. As edições 2003-2005 e 2006-2007 são volumes únicos.
_BASE_ANTIGA = "https://cimi.org.br/pub/relatorio/Relatorio-violencia-contra-povos-indigenas_{}-Cimi.pdf"
RELATORIOS = {
    "2003-2005": "https://cimi.org.br/wp-content/uploads/2020/02/relatorio-violencia-contra-povos-indigenas_2003-2005-cimi-completo.pdf",
    "2006-2007": _BASE_ANTIGA.format("2006-2007"),
    **{str(a): _BASE_ANTIGA.format(a) for a in range(2008, 2017)},
    "2017": "https://cimi.org.br/wp-content/uploads/2018/09/Relatorio-violencia-contra-povos-indigenas_2017-Cimi.pdf",
    "2018": "https://cimi.org.br/wp-content/uploads/2019/09/relatorio-violencia-contra-os-povos-indigenas-brasil-2018.pdf",
    "2019": "https://cimi.org.br/wp-content/uploads/2020/10/relatorio-violencia-contra-os-povos-indigenas-brasil-2019-cimi.pdf",
    "2020": "https://cimi.org.br/wp-content/uploads/2021/11/relatorio-violencia-povos-indigenas-2020-cimi.pdf",
    "2021": "https://cimi.org.br/wp-content/uploads/2022/08/relatorio-violencia-povos-indigenas-2021-cimi.pdf",
    "2022": "https://cimi.org.br/wp-content/uploads/2023/07/relatorio-violencia-povos-indigenas-2022-cimi.pdf",
    "2023": "https://cimi.org.br/wp-content/uploads/2024/07/relatorio-violencia-povos-indigenas-2023-cimi.pdf",
    "2024": "https://cimi.org.br/wp-content/uploads/2025/07/relatorio-violencia-povos-indigenas-2024-cimi.pdf",
    "2025": "https://cimi.org.br/wp-content/uploads/2026/08/relatorio-violencia-povos-indigenas-2025-cimi.pdf",
}

UFS = {
    "Acre": "AC", "Alagoas": "AL", "Amapá": "AP", "Amazonas": "AM", "Bahia": "BA", "Ceará": "CE",
    "Distrito Federal": "DF", "Espírito Santo": "ES", "Goiás": "GO", "Maranhão": "MA",
    "Mato Grosso": "MT", "Mato Grosso do Sul": "MS", "Minas Gerais": "MG", "Pará": "PA",
    "Paraíba": "PB", "Paraná": "PR", "Pernambuco": "PE", "Piauí": "PI", "Rio de Janeiro": "RJ",
    "Rio Grande do Norte": "RN", "Rio Grande do Sul": "RS", "Rondônia": "RO", "Roraima": "RR",
    "Santa Catarina": "SC", "São Paulo": "SP", "Sergipe": "SE", "Tocantins": "TO",
}

_TOTAL = re.compile(r"^(\d+)\s+casos?(?:\s*[—–-]\s*\d+\s+v[íi]timas?)?$")
_CAMPO = re.compile(
    r"^(VÍTIMA\(S\)|VÍTIMA|POVO\(S\)|POVO|TERRA INDÍGENA|MUNICÍPIO|LOCAL DA OCORRÊNCIA|"
    r"TIPO DE DANO/CONFLITO|DESCRIÇÃO|MEIO EMPREGADO):\s*(.*)$"
)


def _arquivo(coleta: Path, ano: int | str) -> Path:
    return coleta / f"relatorio_{ano}.pdf"


def obter() -> Path:
    destino = pasta_coleta(FONTE)
    for ano, url in RELATORIOS.items():
        print(f"  {ano}")
        baixar(url, _arquivo(destino, ano))
    return destino


def texto_em_colunas(pdf_path: Path) -> list[str]:
    """Linhas do PDF lidas coluna a coluna (esquerda, depois direita), com cache em interim."""
    cache = config.INTERIM / FONTE / f"{pdf_path.parent.name}_{pdf_path.stem}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    import pdfplumber

    linhas = []
    with pdfplumber.open(pdf_path) as pdf:
        for pagina in pdf.pages:
            largura = pagina.width
            for x0, x1 in ((0, largura / 2), (largura / 2, largura)):
                texto = pagina.crop((x0, 0, x1, pagina.height)).extract_text() or ""
                linhas.extend(texto.split("\n"))
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(linhas, ensure_ascii=False), encoding="utf-8")
    return linhas


def interpretar(linhas: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna (casos, totais).

    casos: uma linha por caso, com categoria, UF e os campos rotulados.
    totais: os totais impressos nos cabeçalhos (categoria, UF ou None para o total da
    categoria, número de casos), usados para conferir a extração.
    """
    casos, totais = [], []
    categoria, uf, pendente = None, None, {}
    for i, bruta in enumerate(linhas):
        linha = bruta.strip()
        if m := _TOTAL.match(linha):
            anterior = linhas[i - 1].strip() if i else ""
            if anterior in UFS:
                uf = UFS[anterior]
                totais.append((categoria, uf, int(m[1])))
            else:
                categoria, uf = anterior, None
                totais.append((categoria, None, int(m[1])))
            pendente = {}
            continue
        if m := _CAMPO.match(linha):
            rotulo = m[1].replace("(S)", "")
            if rotulo == "DESCRIÇÃO":
                casos.append({"categoria": categoria, "UF": uf, **pendente})
                pendente = {}
            elif rotulo in ("VÍTIMA", "POVO", "TERRA INDÍGENA", "MUNICÍPIO", "LOCAL DA OCORRÊNCIA",
                            "TIPO DE DANO/CONFLITO"):
                pendente[rotulo] = m[2].strip()
    return (pd.DataFrame(casos),
            pd.DataFrame(totais, columns=["categoria", "UF", "casos_impressos"]))


def ler(ano: int | str, coleta: Path | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    return interpretar(texto_em_colunas(_arquivo(coleta or ultima_coleta(FONTE), ano)))
