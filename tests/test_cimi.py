from osa.fontes import cimi

NOVO = """Ameaça de morte
3 casos
Acre
2 casos
05/10/2024
VÍTIMA(S): Fulano
POVO(S): Kaxinawá
MUNICÍPIO: Tarauacá
DESCRIÇÃO: texto do caso
com duas linhas
MEIO EMPREGADO: Ameaças verbais
2024
VÍTIMA(S): Comunidade
TERRA INDÍGENA: Kaxinawá do Baixo Rio Jordão
DESCRIÇÃO: outro caso
Alagoas
1 caso
04/2024
VÍTIMA(S): Todo o povo
TERRA INDÍGENA: Kariri-Xocó
MUNICÍPIO: Porto Real do Colégio
DESCRIÇÃO: terceiro caso""".split("\n")

ANTIGO = """Mato Grosso do Sul: 2 casos
06.01.2003
Terra indígena (município): Buriti (Dois Irmãos do Buriti
Povo: Terena
Tipo de conflito/Envolvidos: Os índios foram à sede da Funai
13.01.2003
Terra Indígena: Taquara
Povo: Guarani-Kaiowá
Município: Juti
Fonte: Jornal""".split("\n")


def test_formato_novo_bate_com_totais():
    casos, blocos = cimi.interpretar(NOVO, "descricao")
    conferencia = cimi.conferir(casos, blocos)
    assert (conferencia.casos_impressos == conferencia.lidos).all()
    assert list(casos["UF"]) == ["AC", "AC", "AL"]
    assert casos.loc[0, "MUNICÍPIO"] == "Tarauacá"
    assert casos.loc[1, "TERRA INDÍGENA"] == "Kaxinawá do Baixo Rio Jordão"
    assert list(casos["categoria"].unique()) == ["Ameaça de morte"]


def test_formato_antigo_com_data_e_rotulo_combinado():
    casos, blocos = cimi.interpretar(ANTIGO, "qualquer")
    assert len(casos) == 2 and blocos.loc[0, "casos_impressos"] == 2
    assert casos.loc[0, "TERRA INDÍGENA"] == "Buriti"
    assert casos.loc[0, "MUNICÍPIO"] == "Dois Irmãos do Buriti"
    assert list(casos["ano_caso"]) == [2003, 2003]


def test_primeiro_municipio():
    assert cimi.primeiro_municipio("Dourados e Caarapó") == "Dourados"
    assert cimi.primeiro_municipio("Lábrea, Porto Velho") == "Lábrea"
