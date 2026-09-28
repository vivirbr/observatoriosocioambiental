# Impactos ambientais (ia01–ia04)

| ID | Indicador | Unidade | Fonte | Anos |
|---|---|---|---|---|
| ia01 | Desmatamento (Prodes) | ha | [INPE](../fontes/inpe_prodes.md) | 2017–2025 |
| ia02 | Desmatamento sem ASV | ha | [ICV](../fontes/icv.md) | 2017–2024 |
| ia03 | Embargos por desmatamento ilegal | embargos | [IBAMA](../fontes/ibama.md) | 2002–2025 |
| ia04 | Cicatriz de fogo | ha | [MapBiomas Fogo](../fontes/mapbiomas_fogo.md) | 2002–2025 |

## ia01: desmatamento Prodes

Área desmatada **no ano** (incremento anual), somando os seis biomas.

- **Série comum de 2017 a 2025**, igual para todos os biomas. 2017 é o primeiro ano com
  mapeamento anual em todos eles (ver [fonte](../fontes/inpe_prodes.md)).
- **Ano Prodes:** o ano 2025 cobre agosto/2024 a julho/2025.
- Polígonos recortados pela malha municipal e unidos por município, para não contar duas vezes
  os trechos onde camadas de biomas vizinhos se sobrepõem. Municípios sem desmatamento no ano
  recebem 0.
- É área **mapeada**, não a taxa oficial estimada pelo INPE.

## ia02: desmatamento sem autorização de supressão (ASV)

Área, dentro do ia01, dos polígonos Prodes que o ICV classificou como `Sem ASV`: os que não
intersectam nenhuma autorização de supressão compilada pelo ICV.

- Só **Amazônia e Cerrado**, de **2017 a 2024** (limite da base do ICV).
- **Não considera embargos**, porque o cruzamento com embargos não veio no arquivo do ICV.
- Mesmo método de área do ia01 (recorte municipal, união, Albers).

## ia03: embargos do IBAMA

Número de termos de embargo válidos por município e ano, cujo auto de infração vinculado é do
tipo "Flora" (infrações contra a flora). Esse é o único critério consistente para toda a série;
os detalhes estão na [documentação da fonte](../fontes/ibama.md). Municípios sem embargos no ano
recebem 0.

## ia04: cicatriz de fogo

Área queimada no ano, em hectares, por município, a partir dos polígonos anuais do MapBiomas Fogo
(Coleção 5). Mesmo método de área do ia01. Municípios sem área queimada no ano recebem 0.
