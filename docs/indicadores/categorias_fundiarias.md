# Categorias fundiárias (cf01–cf06)

Situação **atual** de cada categoria fundiária por município. Todos os registros têm `Ano = 2025`.

## Metodologia de área (cf01–cf04)

Implementada em [`osa.comum.geo.area_por_municipio`](../../src/osa/comum/geo.py).

1. **Projeção:** as geometrias são reprojetadas para a Albers cônica equivalente do IBGE
   (SIRGAS 2000, `lat_1=-2 lat_2=-22 lat_0=-12 lon_0=-54`), que preserva áreas. Geometrias
   inválidas são corrigidas com `make_valid`.
2. **Recorte municipal:** cada feição é intersectada com a
   [malha municipal do IBGE](../fontes/ibge_malhas.md). A parte fora do território municipal
   (por exemplo, UCs marinhas) é descartada.
3. **Sem sobreposição dentro da categoria:** em cada município, as feições da categoria são
   **unidas (dissolve) antes do cálculo da área**. Se duas UCs de uso sustentável se sobrepõem,
   o trecho em comum conta uma única vez.
4. **Categorias independentes:** cada categoria é calculada separadamente. Um trecho de TI
   sobreposto a uma UC conta nas duas.
5. **Área calculada, não declarada:** a área vem da geometria e não dos atributos de área das
   fontes, que às vezes têm erros de digitação.
6. Municípios sem nenhuma feição da categoria recebem `Valor = 0`.

## Indicadores

| ID | Indicador | Unidade | Fonte | O que entra |
|---|---|---|---|---|
| cf01 | Terras Indígenas | ha | [FUNAI](../fontes/funai.md) `tis_poligonais_portarias` | Todas as TIs com poligonal, em qualquer fase (em estudo, delimitada, declarada, homologada, encaminhada RI, regularizada) e modalidade |
| cf02 | UCs de Uso Sustentável | ha | [CNUC/MMA](../fontes/mma_cnuc.md) | UCs com `grupo = Uso Sustentável`, das esferas federal, estadual e municipal, incluindo RPPNs |
| cf03 | Territórios Quilombolas | ha | [INCRA](../fontes/incra.md) | Todas as fases do reconhecimento (RTID, portaria, decreto, título, CCDRU), exceto título anulado |
| cf04 | Assentamentos | ha | [INCRA](../fontes/incra.md) | Todos os projetos de assentamento (fases 3 a 7) |
| cf05 | Comunidades (Tô no Mapa) | comunidades | [Tô no Mapa](../fontes/tonomapa.md) | Comunidades públicas do mapa, contadas no município declarado |
| cf06 | Aldeias e Terras Indígenas em estudo | ocorrências | [FUNAI](../fontes/funai.md) `aldeias_pontos` + `tis_pontos` | Aldeias ativas (`flag_ativo = A`) + TIs em estudo ainda sem poligonal |

### cf06: contagem de ocorrências

Complementa o cf01 para o que não tem área: aldeias e TIs em estudo que a FUNAI registra só como
ponto. Cada ponto é atribuído ao município que o contém. Pontos que caem até 5 km fora da malha
(litoral, rios de fronteira) vão para o município mais próximo. As TIs em estudo que já têm
poligonal não entram aqui, porque já estão na área do cf01.

**Tooltip sugerido:** _Número de aldeias indígenas e de Terras Indígenas em estudo (ainda sem
limites definidos) localizadas no município. Dados distribuídos pela Fundação Nacional dos Povos
Indígenas (FUNAI)._

## Limitações conhecidas

- **cf02:** 180 UCs do CNUC existem só como ponto (camada `_pontos`), sem poligonal, e ficam fora
  da área.
- **cf01:** as áreas dos DSEIs não estão disponíveis no GeoServer da FUNAI.
