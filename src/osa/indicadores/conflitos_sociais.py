"""Tema: Conflitos sociais."""

import pandas as pd

from osa import config
from osa.fontes import cimi, cpt, ibge_malhas, mte
from osa.indicadores import indicador


@indicador("cs05")
def trabalho_escravo_mte() -> pd.DataFrame:
    """Trabalhadores em situação análoga à escravidão no cadastro de empregadores do MTE, por
    município do estabelecimento e ano da ação fiscal.

    O cadastro é uma lista vigente (cada empregador fica dois anos), então só aparecem os anos
    das ações ainda listadas. Municípios sem registro recebem 0 nos anos cobertos.
    """
    cadastro = mte.ler()
    sem_municipio = cadastro["Geocodigo"].isna()
    print(f"  cs05: {int(cadastro.loc[sem_municipio, 'Trabalhadores'].sum())} trabalhadores "
          f"({sem_municipio.sum()} empregadores) sem município identificável no endereço")
    localizados = cadastro[~sem_municipio].astype({"Geocodigo": "int64", "Ano": "int64"})
    contagem = localizados.groupby(["Geocodigo", "Ano"])["Trabalhadores"].sum().rename("Valor")
    # Municípios fora do cadastro recebem 0 nos anos que o cadastro cobre
    anos = range(int(localizados["Ano"].min()), int(localizados["Ano"].max()) + 1)
    grade = pd.MultiIndex.from_product([ibge_malhas.ler()["Geocodigo"], anos], names=["Geocodigo", "Ano"])
    return contagem.reindex(grade, fill_value=0).reset_index().astype({"Valor": float})


@indicador("cs06")
def violencia_indigenas() -> pd.DataFrame:
    """Casos de violência contra povos indígenas registrados nos relatórios anuais do CIMI, por
    município e ano.

    Conta todos os casos listados nos capítulos do relatório (violência contra o patrimônio,
    contra a pessoa e por omissão do poder público). Não entram os dados agregados de fontes
    oficiais (assassinatos do SIM, suicídios, mortalidade na infância), que não têm município.
    O município é o do campo MUNICÍPIO ou, na falta dele, o da Terra Indígena (primeiro
    listado pela FUNAI na UF do caso). Municípios sem casos no ano recebem 0.
    """
    partes = []
    for relatorio in cimi.RELATORIOS:
        casos = cimi.casos_localizados(relatorio)
        ok = casos["Geocodigo"].notna() & casos["Ano"].notna()
        print(f"  cs06 {relatorio}: {len(casos)} casos, {ok.sum()} localizados ({ok.mean():.0%})")
        partes.append(casos.loc[ok, ["Geocodigo", "Ano"]])
    casos = pd.concat(partes, ignore_index=True).astype("int64")
    anos = sorted(casos["Ano"].unique())
    contagem = casos.groupby(["Geocodigo", "Ano"]).size().rename("Valor")
    grade = pd.MultiIndex.from_product([ibge_malhas.ler()["Geocodigo"], anos], names=["Geocodigo", "Ano"])
    return contagem.reindex(grade, fill_value=0).reset_index().astype({"Valor": float})


def _por_municipio_e_ano(registros: pd.DataFrame, coluna: str | None) -> pd.DataFrame:
    """Soma `coluna` (ou conta registros, se None) por município e ano, com 0 para os municípios
    sem registro em cada ano da série."""
    municipios = ibge_malhas.ler()["Geocodigo"]
    fora = ~registros["Geocodigo"].isin(municipios)
    if fora.any():
        print(f"  {fora.sum()} registros com código de município fora da malha descartados")
    registros = registros[~fora].astype({"Geocodigo": "int64"})
    agrupado = registros.groupby(["Geocodigo", "Ano"])
    valores = (agrupado[coluna].sum() if coluna else agrupado.size()).rename("Valor")
    grade = pd.MultiIndex.from_product(
        [municipios, range(config.ANO_INICIO, config.ANO_FIM + 1)], names=["Geocodigo", "Ano"]
    )
    return valores.reindex(grade, fill_value=0).reset_index().astype({"Valor": float})


@indicador("cs01")
def conflitos_terra() -> pd.DataFrame:
    """Ocorrências de conflitos por terra (CPT), pelo município primário do conflito."""
    return _por_municipio_e_ano(cpt.ler("terra"), "Numero De Conflitos")


@indicador("cs02")
def conflitos_agua() -> pd.DataFrame:
    """Ocorrências de conflitos pela água (CPT), pelo município primário do conflito."""
    return _por_municipio_e_ano(cpt.ler("agua"), "Numero De Conflitos")


@indicador("cs03")
def trabalho_escravo_cpt() -> pd.DataFrame:
    """Ocorrências de trabalho escravo rural (CPT): cada linha da planilha é uma ocorrência."""
    return _por_municipio_e_ano(cpt.ler("trabalho"), None)


@indicador("cs04")
def pessoas_vitimas_violencia() -> pd.DataFrame:
    """Pessoas vítimas de violência no campo (CPT). Usa a planilha de número de vítimas, em que
    cada pessoa conta uma vez mesmo tendo sofrido mais de um tipo de violência."""
    return _por_municipio_e_ano(cpt.ler("vitimas"), "Numero De Pessoas")
