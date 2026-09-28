# ICMBio — Unidades de Conservação federais

- **Instituição:** Instituto Chico Mendes de Conservação da Biodiversidade (ICMBio)
- **Acesso:** GeoServer da INDE — https://geoservicos.inde.gov.br/geoserver/ICMBio/ows,
  camada `ICMBio:limiteucsfederais_a`
- **Obtenção:** automática (`python -m osa obter icmbio`)
- **Módulo:** [`src/osa/fontes/icmbio.py`](../../src/osa/fontes/icmbio.py)
- **Indicadores:** cf02

## Conteúdo

347 UCs federais (setembro/2026), com grupo (`grupouc`: PI = proteção integral, US = uso
sustentável), categoria, ano e ato de criação.

## Limitações

- Somente UCs **federais**. UCs estaduais e municipais estão no CNUC (MMA).
- **Não inclui RPPNs**, que o ICMBio publica separadamente (SIMRPPN).
