# IBGE — Sidra

- **Instituição:** Instituto Brasileiro de Geografia e Estatística (IBGE)
- **Acesso:** API de agregados v3 — https://servicodados.ibge.gov.br/api/docs/agregados?versao=3
- **Obtenção:** automática (`python -m osa obter ibge_sidra`)
- **Módulo:** [`src/osa/fontes/ibge_sidra.py`](../../src/osa/fontes/ibge_sidra.py)
- **Indicadores:** pr01–pr06

## Tabelas utilizadas

| Pesquisa | Tabela | Variável | Classificação / categoria | Indicador |
|---|---|---|---|---|
| PAM | [5457](https://sidra.ibge.gov.br/tabela/5457) | 8331 — Área plantada ou destinada à colheita (ha) | 782 — 40137 Borracha (látex coagulado) + 40468 Borracha (látex líquido) | pr01 |
| PPM | [3939](https://sidra.ibge.gov.br/tabela/3939) | 105 — Efetivo dos rebanhos (cabeças) | 79 — 2670 Bovino | pr02 |
| PAM | 5457 | 8331 | 782 — 40138 Cacau (em amêndoa) | pr03 |
| PAM | 5457 | 8331 | 782 — 40139 Café (em grão) Total | pr04 |
| PAM | 5457 | 8331 | 782 — 40146 Dendê (cacho de coco) | pr05 |
| PAM | 5457 | 8331 | 782 — 40124 Soja (em grão) | pr06 |

## Tratamento

- Uma requisição por consulta e ano, no nível municipal (`N6[all]`). A resposta bruta é salva em
  `data/raw/ibge_sidra/<data>/<consulta>/<ano>.json`, junto com um `manifesto.json` que registra
  os parâmetros e os períodos disponíveis no momento da coleta.
- Símbolos especiais do IBGE: `-` (zero absoluto) vira `0`. `..`, `...` e `X` (não se aplica, não
  disponível e sigilo) são descartados e não geram linha no CSV.
- A borracha soma as áreas de látex coagulado e látex líquido.

## Limitações

- A PPM é publicada com cerca de um ano a mais de defasagem que a PAM. Por isso o rebanho bovino
  pode terminar um ano antes dos demais indicadores.
- Municípios instalados depois de 2002 só aparecem a partir do ano de criação.
