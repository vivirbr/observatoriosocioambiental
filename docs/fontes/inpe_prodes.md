# INPE — Prodes

- **Instituição:** Instituto Nacional de Pesquisas Espaciais (INPE), programa BiomasBR
- **Acesso:** GeoServer do TerraBrasilis — https://terrabrasilis.dpi.inpe.br/geoserver
- **Obtenção:** automática (`python -m osa obter inpe_prodes`)
- **Módulo:** [`src/osa/fontes/inpe_prodes.py`](../../src/osa/fontes/inpe_prodes.py)
- **Indicadores:** ia01 (e base para o ia02)

## Camadas

Incremento anual de desmatamento (supressão da vegetação nativa), uma camada por bioma:

| Bioma | Camada | Anual contínuo desde |
|---|---|---|
| Amazônia | `prodes-amazon-nb:yearly_deforestation_biome` | 2008 |
| Cerrado | `prodes-cerrado-nb:yearly_deforestation` | 2013 |
| Caatinga | `prodes-caatinga-nb:yearly_deforestation` | 2017 |
| Mata Atlântica | `prodes-mata-atlantica-nb:yearly_deforestation` | 2017 |
| Pampa | `prodes-pampa-nb:yearly_deforestation` | 2017 |
| Pantanal | `prodes-pantanal-nb:yearly_deforestation` | 2017 |

Na Amazônia, usa-se o recorte do **bioma** e não o da Amazônia Legal, que se sobrepõe ao Cerrado.

## Série temporal

- **Início comum em 2017** para todos os biomas. Antes disso, Caatinga, Mata Atlântica, Pampa
  e Pantanal têm mapeamentos bienais: o "2016" deles vem logo após 2014 e acumula dois anos.
  Por decisão do projeto, a série é a mesma para todos os biomas, inclusive a Amazônia.
- **Ano Prodes:** vai de agosto do ano anterior a julho do ano de referência (Prodes 2025 =
  ago/2024 a jul/2025). A coluna `Ano` segue essa convenção.

## Download

Um arquivo `SHAPE-ZIP` por bioma e ano, via WFS com `cql_filter=year=<ano>` (sem `propertyName`,
que em algumas camadas causa erro no GeoServer), em
`data/raw/inpe_prodes/<data>/<bioma>/<ano>.zip`. Não se usa o download em lote do TerraBrasilis
porque ele não está disponível para Amazônia e Cerrado.

O GeoServer responde **429 (Too Many Requests)** a requisições seguidas. O módulo espera alguns
segundos entre os downloads e repete os que falham.

## Área mapeada × taxa oficial

A pipeline soma a **área dos polígonos mapeados**. A **taxa** anual que o INPE divulga (por
exemplo, para a Amazônia Legal) é uma estimativa estatística que corrige áreas cobertas por
nuvens, e por isso é maior que a área mapeada. Os valores deste repositório não devem ser
comparados diretamente com a taxa oficial.
