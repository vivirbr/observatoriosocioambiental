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

import difflib
import json
import re
from functools import cache
from pathlib import Path

import pandas as pd

from osa import config
from osa.comum.http import baixar
from osa.comum.io import pasta_coleta, ultima_coleta
from osa.fontes import funai, ibge_malhas

FONTE = "cimi"

# Ano do relatório -> PDF (edições em português)
# Relatório (dados do ano) -> PDF. As edições 2003-2005 e 2006-2007 são volumes únicos.
_WAYBACK = (
    "https://web.archive.org/web/{}id_/https://{}/pub/relatorio/"
    "Relatorio-violencia-contra-povos-indigenas_{}-Cimi.pdf"
)
RELATORIOS = {
    "2003-2005": "https://cimi.org.br/wp-content/uploads/2020/02/relatorio-violencia-contra-povos-indigenas_2003-2005-cimi-completo.pdf",
    # 2006-2016: os links do site do CIMI estão quebrados (404); usam-se as cópias do
    # Internet Archive ("id_" devolve o arquivo original, sem a barra do Wayback)
    "2006-2007": _WAYBACK.format("20250805005735", "cimi.org.br", "2006-2007"),
    "2008": _WAYBACK.format("20250805005735", "cimi.org.br", "2008"),
    "2009": _WAYBACK.format("20250805005735", "cimi.org.br", "2009"),
    "2010": _WAYBACK.format("20240228155153", "www.cimi.org.br", "2010"),
    "2011": _WAYBACK.format("20250805005735", "cimi.org.br", "2011"),
    "2012": _WAYBACK.format("20250805005735", "cimi.org.br", "2012"),
    "2013": _WAYBACK.format("20231211213717", "www.cimi.org.br", "2013"),
    "2014": _WAYBACK.format("20260819000247", "www.cimi.org.br", "2014"),
    "2015": _WAYBACK.format("20231211230357", "cimi.org.br", "2015"),
    "2016": _WAYBACK.format("20260819000247", "www.cimi.org.br", "2016"),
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


# Separadores de listas de municípios ("Dourados e Caarapó", "A, B", "A/B")
_SEPARA_MUNICIPIOS = re.compile(r"\s*(?:,|;|/|\se\s)\s*")


def primeiro_municipio(texto: str) -> str:
    return _SEPARA_MUNICIPIOS.split(texto.strip(), maxsplit=1)[0].strip(" .")


@cache
def _tis_por_uf() -> dict[str, dict[str, list[str]]]:
    """{UF: {nome da TI normalizado: municípios, na ordem listada pela FUNAI}}.
    TIs em mais de um estado ("RO,MT") entram no índice de cada UF."""
    indice: dict[str, dict[str, list[str]]] = {}
    for camada in ("tis_poligonais_portarias", "tis_pontos"):
        tis = funai.ler(camada).drop(columns="geometry")
        for ti in tis.itertuples():
            if not (isinstance(ti.municipio_nome, str) and ti.municipio_nome.strip()):
                continue
            nome = ibge_malhas.normalizar_nome(ti.terrai_nome)
            municipios = [m.strip(" .") for m in _SEPARA_MUNICIPIOS.split(ti.municipio_nome) if m.strip()]
            for uf in re.split(r"[,/\s]+", str(ti.uf_sigla).strip()):
                if uf:
                    indice.setdefault(uf, {}).setdefault(nome, municipios)
    return indice


def _variantes_nome_ti(ti: str) -> list[str]:
    """Formas do nome da TI a testar: como veio, sem os parênteses (ex.: "(reestudo)", "(AM)"),
    o conteúdo dos parênteses e, em nomes compostos, cada parte ("Geralda / Toco Preto")."""
    variantes = [ti, re.sub(r"\s*\([^)]*\)?", "", ti)]
    variantes += re.findall(r"\(([^)]*)\)?", ti)
    variantes += re.split(r"\s*(?:/| - )\s*", variantes[1])
    vistas, resultado = set(), []
    for v in variantes:
        v = ibge_malhas.normalizar_nome(v)
        if len(v) >= 3 and v not in vistas:
            vistas.add(v)
            resultado.append(v)
    return resultado


def _ti_na_uf(ti: str, uf: str, similaridade_minima: float) -> list[str] | None:
    nomes = _tis_por_uf().get(uf, {})
    variantes = _variantes_nome_ti(ti)
    for v in variantes:
        if v in nomes:
            return nomes[v]
    for v in variantes:
        if parecidos := difflib.get_close_matches(v, nomes, n=1, cutoff=similaridade_minima):
            return nomes[parecidos[0]]
    for v in variantes:
        contidos = [n for n in nomes if len(n) >= 6 and (n in v or v in n)]
        if len(contidos) == 1:
            return nomes[contidos[0]]
    return None


def geocodigo_da_ti(ti: str, uf: str, similaridade_minima: float = 0.85) -> int | None:
    """Primeiro município da TI, na ordem da FUNAI, que fica na UF do caso.

    O nome da TI é comparado por variantes (sem parênteses, partes de nomes compostos) e
    com tolerância de grafia; ver _variantes_nome_ti."""
    municipios = _ti_na_uf(ti, uf, similaridade_minima) or []
    for municipio in municipios:
        if geo := ibge_malhas.geocodigo_aproximado(municipio, uf):
            return geo
    return None


def localizar(caso: dict) -> tuple[int | None, str]:
    """(Geocodigo, origem) do caso: pelo campo MUNICÍPIO ou, na falta dele, pela TI.
    Com vários municípios, usa-se o primeiro listado."""
    uf = caso.get("UF")
    if not uf:
        return None, "sem UF"
    municipio = caso.get("MUNICÍPIO")
    if isinstance(municipio, str) and municipio.strip():
        geo = ibge_malhas.geocodigo_aproximado(primeiro_municipio(municipio), uf)
        if geo:
            return geo, "municipio"
    ti = caso.get("TERRA INDÍGENA")
    if isinstance(ti, str) and ti.strip():
        if geo := geocodigo_da_ti(ti, uf):
            return geo, "terra indigena"
    return None, "nao localizado"
