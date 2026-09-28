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
    # Internet Archive ("id_" devolve o arquivo original, sem a barra do Wayback). Algumas
    # cópias estão truncadas; as datas abaixo foram escolhidas por abrirem por inteiro.
    "2006-2007": _WAYBACK.format("20250805005735", "cimi.org.br", "2006-2007"),
    "2008": _WAYBACK.format("20250805005735", "cimi.org.br", "2008"),
    "2009": _WAYBACK.format("20250805005735", "cimi.org.br", "2009"),
    "2010": _WAYBACK.format("20240228155153", "www.cimi.org.br", "2010"),
    "2011": _WAYBACK.format("20250805005735", "cimi.org.br", "2011"),
    "2012": _WAYBACK.format("20250805005735", "cimi.org.br", "2012"),
    "2013": _WAYBACK.format("20221205184240", "cimi.org.br", "2013"),
    "2014": _WAYBACK.format("20260819000247", "www.cimi.org.br", "2014"),
    "2015": _WAYBACK.format("20221205184108", "www.cimi.org.br", "2015"),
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

_SIGLAS = set(UFS.values())
_UF_POR_NOME = {k.upper(): v for k, v in UFS.items()}

# Totais por estado, em uma linha ("AL – 2 caso(s) – 2 Vítima(s)", "Mato Grosso do Sul: 23
# casos", "PARANÁ - 1 Caso") ou em duas ("Acre" / "1 caso", a partir de ~2020)
_UF_E_TOTAL = re.compile(
    r"^(?P<uf>[A-Za-zÀ-ÿ ]+?)\s*[–—:-]\s*(?P<n>\d+)\s*casos?(?:\(s\))?\b.*$", re.IGNORECASE
)
_TOTAL = re.compile(r"^(?P<n>\d+)\s*casos?(?:\(s\))?\b(?:\s*[—–-]\s*\d+\s*v[íi]timas?(?:\(s\))?)?\s*[—–-]?$", re.IGNORECASE)
_TOTAL_CATEGORIA = re.compile(r"^total de casos:\s*(?P<n>\d+)", re.IGNORECASE)
_DATA = re.compile(r"^(?:\d{1,2}[./-])?(?:\d{1,2}[./-])?(?P<ano>(?:19|20)\d{2})$")
_CAMPO = re.compile(r"^(?P<rotulo>[A-Za-zÀ-ÿ /()]{3,40}?)\s*:\s*(?P<valor>.*)$")

# Rótulos que identificam o caso; a repetição de um deles abre um caso novo
_ROTULOS = {
    "VÍTIMA": "VÍTIMA", "VÍTIMA(S)": "VÍTIMA", "VÍTIMAS": "VÍTIMA",
    "POVO": "POVO", "POVO(S)": "POVO", "POVOS": "POVO",
    "TERRA INDÍGENA": "TERRA INDÍGENA",
    "MUNICÍPIO": "MUNICÍPIO", "MUNICÍPIOS": "MUNICÍPIO",
    "LOCAL DA OCORRÊNCIA": "LOCAL DA OCORRÊNCIA",
    "TIPO DE DANO/CONFLITO": "TIPO DE DANO/CONFLITO", "TIPO DE DANO": "TIPO DE DANO/CONFLITO",
    "TIPO DE CONFLITO": "TIPO DE DANO/CONFLITO", "TIPO DE CONFLITO/ENVOLVIDOS": "TIPO DE DANO/CONFLITO",
    "DESCRIÇÃO": "DESCRIÇÃO",
}


# Rótulos que podem abrir um caso logo após a data
_ROTULOS_DE_CASO = set(_ROTULOS) | {"TERRA INDÍGENA (MUNICÍPIO)"}

# Rótulos cuja repetição sempre abre um caso novo; os demais só abrem depois da descrição.
# O formato muda entre edições, e cada relatório usa o modo que reproduz mais totais impressos.
_MODOS = {
    "descricao": {"DESCRIÇÃO"},
    "identificadores": {"DESCRIÇÃO", "TERRA INDÍGENA", "MUNICÍPIO"},
    "qualquer": set(_ROTULOS.values()),
}


def _uf(texto: str) -> str | None:
    texto = texto.strip().upper()
    return texto if texto in _SIGLAS else _UF_POR_NOME.get(texto)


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


def interpretar(linhas: list[str], modo: str = "identificadores") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna (casos, blocos).

    casos: uma linha por caso, com categoria, UF, bloco, ano da data do caso (quando houver)
    e os campos rotulados.
    blocos: um por cabeçalho de estado, com o total impresso ("casos_impressos"), para
    conferir a extração.

    Um caso novo começa numa linha de data seguida de rótulo, na repetição de um rótulo
    de _MODOS[modo], ou quando outro rótulo se repete depois da descrição do caso atual. Os rótulos são comparados em maiúsculas (alguns relatórios trazem
    "MUnicípio", "descriÇÃo" por causa da fonte).
    """
    casos, blocos = [], []
    estado = {"categoria": None, "UF": None, "bloco": None}
    pendente: dict = {}
    data_pendente = None

    def fechar():
        nonlocal pendente
        if any(k in pendente for k in _ROTULOS.values()):
            casos.append({**estado, **pendente})
        pendente = {}

    def abrir_bloco(uf, n):
        fechar()
        estado["UF"], estado["bloco"] = uf, len(blocos)
        blocos.append({"bloco": len(blocos), "categoria": estado["categoria"], "UF": uf, "casos_impressos": n})

    for i, bruta in enumerate(linhas):
        linha = bruta.strip()
        if not linha:
            continue
        anterior = linhas[i - 1].strip() if i else ""
        if (m := _TOTAL.match(linha)) and _uf(anterior):
            abrir_bloco(_uf(anterior), int(m["n"]))
            continue
        if (m := _UF_E_TOTAL.match(linha)) and _uf(m["uf"]):
            abrir_bloco(_uf(m["uf"]), int(m["n"]))
            continue
        if m := (_TOTAL.match(linha) or _TOTAL_CATEGORIA.match(linha)):
            fechar()
            if _TOTAL.match(linha):
                estado["categoria"] = anterior
            estado["UF"], estado["bloco"] = None, None
            continue
        if m := _DATA.match(linha):
            proxima = next((x.strip() for x in linhas[i + 1:i + 3] if x.strip()), "")
            if (c := _CAMPO.match(proxima)) and c["rotulo"].strip().upper() in _ROTULOS_DE_CASO:
                fechar()
                data_pendente = m["ano"]
                pendente["ano_caso"] = int(data_pendente)
            continue
        if m := _CAMPO.match(linha):
            bruto = m["rotulo"].strip().upper()
            if bruto == "TERRA INDÍGENA (MUNICÍPIO)":
                # Edição 2003-2005: "Terra indígena (município): Karuazu (Pariconha)", às vezes
                # com o parêntese cortado pela quebra de linha
                if "TERRA INDÍGENA" in pendente and (_MODOS[modo] & {"TERRA INDÍGENA"} or "DESCRIÇÃO" in pendente):
                    fechar()
                ti, _, municipio = m["valor"].partition("(")
                if ti.strip():
                    pendente.setdefault("TERRA INDÍGENA", ti.strip())
                if municipio.strip(" )"):
                    pendente.setdefault("MUNICÍPIO", municipio.strip(" )"))
                continue
            rotulo = _ROTULOS.get(bruto)
            if rotulo is None:
                continue
            # Um caso pode listar a mesma informação mais de uma vez (duas vítimas, dois povos);
            # só se abre um caso novo quando o rótulo se repete depois da descrição do atual.
            if rotulo in pendente and (rotulo in _MODOS[modo] or "DESCRIÇÃO" in pendente):
                fechar()
            pendente.setdefault(rotulo, m["valor"].strip())
    fechar()
    return pd.DataFrame(casos), pd.DataFrame(blocos, columns=["bloco", "categoria", "UF", "casos_impressos"])


def conferir(casos: pd.DataFrame, blocos: pd.DataFrame) -> pd.DataFrame:
    """Blocos de estado com o total impresso e o número de casos lidos."""
    lidos = casos.groupby("bloco").size().rename("lidos") if len(casos) else pd.Series(name="lidos", dtype=int)
    return blocos.set_index("bloco").join(lidos).fillna({"lidos": 0}).astype({"lidos": int})


def ler(ano: int | str, coleta: Path | None = None) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """(casos, conferência por bloco, modo escolhido) de um relatório."""
    linhas = texto_em_colunas(_arquivo(coleta or ultima_coleta(FONTE), ano))
    melhor = None
    for modo in _MODOS:
        casos, blocos = interpretar(linhas, modo)
        conferencia = conferir(casos, blocos)
        acertos = int((conferencia.casos_impressos == conferencia.lidos).sum())
        if melhor is None or acertos > melhor[0]:
            melhor = (acertos, casos, conferencia, modo)
    return melhor[1], melhor[2], melhor[3]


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


def _ufs_do_nome_de_municipio(nome: str) -> list[str]:
    alvo = ibge_malhas.normalizar_nome(nome)
    return [uf for uf, nomes in ibge_malhas._nomes_por_uf().items() if alvo in nomes]


def _ufs_da_ti(ti: str) -> list[str]:
    variantes = set(_variantes_nome_ti(ti))
    return [uf for uf, nomes in _tis_por_uf().items() if variantes & set(nomes)]


def localizar(caso: dict) -> tuple[int | None, str]:
    """(Geocodigo, origem) do caso: pelo campo MUNICÍPIO ou, na falta dele, pela TI.
    Com vários municípios, usa-se o primeiro listado.

    Sem UF (edições 2013-2015, em que o estado não aparece no texto), o município ou a TI só
    são aceitos se o nome existir em uma única UF."""
    uf = caso.get("UF") if isinstance(caso.get("UF"), str) else None
    municipio = caso.get("MUNICÍPIO")
    ti = caso.get("TERRA INDÍGENA")
    tem_municipio = isinstance(municipio, str) and municipio.strip()
    tem_ti = isinstance(ti, str) and ti.strip()

    if uf is None:
        if tem_municipio and len(ufs := _ufs_do_nome_de_municipio(primeiro_municipio(municipio))) == 1:
            uf = ufs[0]
        elif tem_ti and len(ufs := _ufs_da_ti(ti)) == 1:
            uf = ufs[0]
        else:
            return None, "sem UF"

    if tem_municipio and (geo := ibge_malhas.geocodigo_aproximado(primeiro_municipio(municipio), uf)):
        return geo, "municipio"
    if tem_ti and (geo := geocodigo_da_ti(ti, uf)):
        return geo, "terra indigena"
    return None, "nao localizado"


def anos_do_relatorio(relatorio: str) -> list[int]:
    inicio, _, fim = relatorio.partition("-")
    return list(range(int(inicio), int(fim or inicio) + 1))


def casos_localizados(relatorio: str, coleta: Path | None = None) -> pd.DataFrame:
    """Casos de um relatório com Ano, Geocodigo e origem da localização.

    Nos volumes que cobrem mais de um ano, cada caso usa o ano da sua data; casos sem data
    herdam o ano do caso anterior no mesmo bloco de estado (as listas são cronológicas), ou
    do seguinte, se forem os primeiros do bloco."""
    casos, _, _ = ler(relatorio, coleta)
    anos = anos_do_relatorio(relatorio)
    if len(anos) == 1:
        casos["Ano"] = anos[0]
    else:
        ano = casos.get("ano_caso", pd.Series(index=casos.index, dtype=float))
        ano = ano.where(ano.isin(anos))
        grupo = casos["bloco"].fillna(-1)
        casos["Ano"] = ano.groupby(grupo).transform(lambda s: s.ffill().bfill())
    localizacao = casos.apply(lambda c: localizar(c.to_dict()), axis=1, result_type="expand")
    casos["Geocodigo"], casos["origem"] = localizacao[0], localizacao[1]
    return casos
