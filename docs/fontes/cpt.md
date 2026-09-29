# CPT — Conflitos no Campo

- **Instituição:** Comissão Pastoral da Terra (CPT), Centro de Documentação Dom Tomás Balduino (CEDOC)
- **Obtenção:** **manual**, planilhas cedidas pelo CEDOC a pedido do projeto (29/09/2026)
- **Arquivos:** `data/manual/cpt/`, com os nomes originais. **Não versionados**: as planilhas de
  violência contra a pessoa têm dados pessoais das vítimas (nome, idade, raça/cor, orientação
  sexual). Para reproduzir, solicite os arquivos ao CEDOC/CPT.
- **Módulo:** [`src/osa/fontes/cpt.py`](../../src/osa/fontes/cpt.py)
- **Indicadores:** cs01, cs02, cs03, cs04

## Por que manual

O [painel público da CPT](https://cptnacional.org.br/acervo/conflitos-no-campo/painel-de-conflitos-no-campo/)
(Metabase) só mostra totais por estado, e sua API exige login para as tabelas. Os Cadernos de
Conflitos trazem tabelas municipais em PDF apenas até 2022. O CEDOC enviou os registros de
2002 a 2025 por ocorrência, com o código IBGE do município primário de cada conflito.

## Planilhas

| Arquivo | Uma linha é… | Uso |
|---|---|---|
| Ocorrências de Conflitos por Terra – 2002-2025 | um conflito por terra num ano; `Numero De Conflitos` = ocorrências | cs01 |
| Ocorrências de Conflitos por Água 2002-2025 | um conflito pela água num ano; `Numero De Conflitos` = ocorrências | cs02 |
| Ocorrências de Conflitos Trabalhistas – 2002-2025 | uma ocorrência de trabalho escravo rural | cs03 |
| Violência contra a Pessoa - Nº de Vítimas – 2002-2025 | um grupo de vítimas; `Numero De Pessoas` = pessoas; `Tipo De Violencia` lista todas as violências que sofreram | cs04 |
| Violência Contra a Pessoa 2002-2025 | um tipo de violência; `Numero De Pessoas` = número de violências daquele tipo | referência |

Segundo o CEDOC, na planilha "Violência Contra a Pessoa 2002-2025" a mesma pessoa aparece uma vez
para cada tipo de violência sofrido. Para contar **pessoas** (cs04) usa-se a planilha de Nº de
Vítimas.

## Conferência

- **Trabalho escravo (cs03):** ocorrências por ano iguais às da aba "Total" da planilha (4.252 no período).
- **Vítimas (cs04):** pessoas por ano iguais às da aba "Número de Vítimas" (42.341 no período).
- **Terra (cs01):** os totais por UF de 2024 batem com o painel público somando conflitos,
  ocupações/retomadas e acampamentos, que a planilha agrupa como "Violência Terra"
  (ex.: BA 135 + 9 = 144; MS 93 + 6 = 99). O cs01 é, portanto, o total do eixo terra.

## Tratamento

- Descartam-se as linhas de total e de crédito do fim das planilhas.
- Todas as linhas têm código IBGE do município; municípios sem registro no ano recebem 0.
