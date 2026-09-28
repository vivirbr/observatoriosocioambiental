"""Tema: Conflitos sociais."""

import pandas as pd

from osa.fontes import cimi, ibge_malhas, mte
from osa.indicadores import indicador


@indicador("cs05")
def trabalho_escravo_mte() -> pd.DataFrame:
    """Trabalhadores em situação análoga à escravidão no cadastro de empregadores do MTE, por
    município do estabelecimento e ano da ação fiscal.

    O cadastro é uma lista vigente (cada empregador fica dois anos), então só aparecem os anos
    das ações ainda listadas. Municípios sem registro não recebem linha.
    """
    cadastro = mte.ler()
    sem_municipio = cadastro["Geocodigo"].isna()
    print(f"  cs05: {int(cadastro.loc[sem_municipio, 'Trabalhadores'].sum())} trabalhadores "
          f"({sem_municipio.sum()} empregadores) sem município identificável no endereço")
    localizados = cadastro[~sem_municipio]
    return (
        localizados.groupby(["Geocodigo", "Ano"], as_index=False)["Trabalhadores"].sum()
        .rename(columns={"Trabalhadores": "Valor"})
    )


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
