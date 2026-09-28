"""IBGE - Sidra (API de agregados v3).

Pesquisas usadas:
  - PAM (Produção Agrícola Municipal), tabela 5457, variável 8331
    "Área plantada ou destinada à colheita" (ha)
  - PPM (Pesquisa da Pecuária Municipal), tabela 3939, variável 105
    "Efetivo dos rebanhos" (cabeças)

Documentação da API: https://servicodados.ibge.gov.br/api/docs/agregados?versao=3
"""

import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

from osa import config
from osa.comum.io import pasta_coleta, ultima_coleta

FONTE = "ibge_sidra"
URL_BASE = "https://servicodados.ibge.gov.br/api/v3/agregados"

# Símbolos especiais do IBGE. "-" é zero absoluto; os demais indicam ausência de dado.
SIMBOLOS = {"-": 0.0, "..": None, "...": None, "X": None}


@dataclass(frozen=True)
class Consulta:
    tabela: int
    variavel: int
    classificacao: int
    categorias: tuple[int, ...]


CONSULTAS = {
    "pam_borracha": Consulta(5457, 8331, 782, (40137, 40468)),  # látex coagulado + líquido
    "pam_cacau": Consulta(5457, 8331, 782, (40138,)),  # em amêndoa
    "pam_cafe": Consulta(5457, 8331, 782, (40139,)),  # em grão, total
    "pam_dende": Consulta(5457, 8331, 782, (40146,)),  # cacho de coco
    "pam_soja": Consulta(5457, 8331, 782, (40124,)),  # em grão
    "ppm_bovino": Consulta(3939, 105, 79, (2670,)),
}


def _get(url: str, params: dict | None = None, tentativas: int = 4) -> list | dict:
    for tentativa in range(1, tentativas + 1):
        try:
            resp = requests.get(url, params=params, timeout=180)
            resp.raise_for_status()
            return resp.json()
        except (requests.RequestException, ValueError):
            if tentativa == tentativas:
                raise
            time.sleep(5 * tentativa)


def periodos_disponiveis(tabela: int) -> list[int]:
    return [int(p["id"]) for p in _get(f"{URL_BASE}/{tabela}/periodos")]


def _url_valores(c: Consulta, ano: int) -> tuple[str, dict]:
    url = f"{URL_BASE}/{c.tabela}/periodos/{ano}/variaveis/{c.variavel}"
    categorias = ",".join(str(x) for x in c.categorias)
    params = {"localidades": "N6[all]", "classificacao": f"{c.classificacao}[{categorias}]"}
    return url, params


def obter(anos: range | None = None) -> Path:
    """Baixa um JSON por consulta e ano. Arquivos já existentes na coleta do dia são mantidos,
    o que permite retomar um download interrompido."""
    anos = anos or range(config.ANO_INICIO, config.ANO_FIM + 1)
    destino = pasta_coleta(FONTE)
    periodos_por_tabela: dict[int, set[int]] = {}

    for nome, consulta in CONSULTAS.items():
        if consulta.tabela not in periodos_por_tabela:
            periodos_por_tabela[consulta.tabela] = set(periodos_disponiveis(consulta.tabela))
        disponiveis = periodos_por_tabela[consulta.tabela]

        pasta = destino / nome
        pasta.mkdir(exist_ok=True)
        for ano in anos:
            arquivo = pasta / f"{ano}.json"
            if ano not in disponiveis or arquivo.exists():
                continue
            url, params = _url_valores(consulta, ano)
            print(f"  {nome} {ano}")
            arquivo.write_text(json.dumps(_get(url, params), ensure_ascii=False), encoding="utf-8")

    manifesto = {
        "fonte": FONTE,
        "coletado_em": datetime.now().isoformat(timespec="seconds"),
        "url_base": URL_BASE,
        "consultas": {nome: asdict(c) for nome, c in CONSULTAS.items()},
        "periodos_disponiveis": {t: sorted(p) for t, p in periodos_por_tabela.items()},
    }
    (destino / "manifesto.json").write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return destino


def _valor(bruto: str) -> float | None:
    if bruto in SIMBOLOS:
        return SIMBOLOS[bruto]
    return float(bruto)


def interpretar(resposta: list) -> pd.DataFrame:
    """Converte uma resposta da API em linhas (Geocodigo, Ano, Categoria, Valor)."""
    linhas = []
    for variavel in resposta:
        for resultado in variavel["resultados"]:
            categoria = int(next(iter(resultado["classificacoes"][0]["categoria"])))
            for serie in resultado["series"]:
                geocodigo = int(serie["localidade"]["id"])
                for ano, bruto in serie["serie"].items():
                    linhas.append((geocodigo, int(ano), categoria, _valor(bruto)))
    return pd.DataFrame(linhas, columns=["Geocodigo", "Ano", "Categoria", "Valor"])


def ler(nome: str, coleta: Path | None = None) -> pd.DataFrame:
    """Lê todos os anos de uma consulta. Linhas sem dado (Valor nulo) são descartadas."""
    pasta = (coleta or ultima_coleta(FONTE)) / nome
    arquivos = sorted(pasta.glob("*.json"))
    if not arquivos:
        raise FileNotFoundError(f"Nenhum dado de '{nome}' em {pasta}")
    partes = [interpretar(json.loads(a.read_text(encoding="utf-8"))) for a in arquivos]
    return pd.concat(partes, ignore_index=True).dropna(subset=["Valor"])
