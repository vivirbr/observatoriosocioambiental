# FUNAI — Terras Indígenas

- **Instituição:** Fundação Nacional dos Povos Indígenas (FUNAI)
- **Acesso:** GeoServer WFS — https://geoserver.funai.gov.br/geoserver/Funai/wfs
- **Obtenção:** automática (`python -m osa obter funai`)
- **Módulo:** [`src/osa/fontes/funai.py`](../../src/osa/fontes/funai.py)
- **Indicadores:** cf01, cf06
- **Licença:** reprodução permitida com citação da fonte

## Camadas baixadas

| Camada | Conteúdo | Uso |
|---|---|---|
| `Funai:tis_poligonais_portarias` | Polígonos das TIs, com fase, modalidade e data/ato de cada fase | cf01 |
| `Funai:tis_pontos` | TIs em estudo sem poligonal definida (pontos) | cf06 |
| `Funai:aldeias_pontos` | Aldeias indígenas (pontos) | cf06 (só as ativas) |

## Observações

- O servidor responde **403** para o user-agent padrão das bibliotecas HTTP. O download usa um
  user-agent de navegador ([`osa.comum.http`](../../src/osa/comum/http.py)).
- O atributo `superficie_perimetro_ha` tem erros em algumas TIs (ex.: 777 ha para um polígono de
  ~778 mil ha). Por isso a pipeline calcula a área pela geometria.
