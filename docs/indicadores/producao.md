# Produção (pr01–pr06)

Dados anuais por município da [PAM e da PPM do IBGE](../fontes/ibge_sidra.md), de 2002 ao
último ano publicado.

| ID | Indicador | Unidade | Tabela Sidra | Variável | Produto |
|---|---|---|---|---|---|
| pr01 | Borracha — área plantada | ha | 5457 (PAM) | 8331 | Látex coagulado + látex líquido |
| pr02 | Rebanho bovino | cabeças | 3939 (PPM) | 105 | Bovino |
| pr03 | Cacau — área plantada | ha | 5457 (PAM) | 8331 | Cacau (em amêndoa) |
| pr04 | Café — área plantada | ha | 5457 (PAM) | 8331 | Café (em grão), total |
| pr05 | Dendê — área plantada | ha | 5457 (PAM) | 8331 | Dendê (cacho de coco) |
| pr06 | Soja — área plantada | ha | 5457 (PAM) | 8331 | Soja (em grão) |

## Tratamento

- A variável 8331 é a "área plantada ou destinada à colheita".
- O IBGE não publica "óleo de palma"; usa-se o dendê (cacho de coco).
- `-` (zero absoluto) vira `Valor = 0`. `..`, `...` e `X` (não se aplica, não disponível e
  sigilo) não geram linha.
- A PPM sai com cerca de um ano a mais de defasagem que a PAM, então o rebanho bovino pode
  terminar um ano antes.

## Validação

Totais nacionais conferidos com os divulgados pelo IBGE: soja com ~16,4 Mha em 2002 e ~47,6 Mha
em 2025; rebanho bovino com ~185 milhões de cabeças em 2002 e ~238 milhões em 2024.
