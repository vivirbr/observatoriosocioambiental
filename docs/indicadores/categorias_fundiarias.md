# Categorias fundiárias (cf01–cf05)

Área, em hectares, ocupada por cada categoria fundiária em cada município e ano.

## Metodologia (cf01–cf04)

Implementada em [`osa.comum.geo.area_por_municipio_e_ano`](../../src/osa/comum/geo.py).

1. **Projeção:** as geometrias são reprojetadas para a Albers cônica equivalente do IBGE
   (SIRGAS 2000, `lat_1=-2 lat_2=-22 lat_0=-12 lon_0=-54`), que preserva áreas. Geometrias
   inválidas são corrigidas com `make_valid`.
2. **Recorte municipal:** cada feição é intersectada com a
   [malha municipal do IBGE](../fontes/ibge_malhas.md) mais recente. A parte fora do território
   municipal (por exemplo, UCs marinhas) é descartada.
3. **Sem sobreposição:** em cada município e ano, as feições vigentes da mesma categoria são
   **unidas (dissolve) antes do cálculo da área**. Se duas UCs de uso sustentável se sobrepõem,
   o trecho em comum conta uma única vez. Sobreposições *entre* categorias diferentes (por exemplo,
   TI e UC) não são removidas: cada categoria é calculada de forma independente.
4. **Série temporal:** cada feição passa a contar a partir de um ano de início (ver abaixo). As
   feições anteriores a 2002 contam desde 2002. Usa-se a geometria atual para todos os anos.
5. **Área calculada, não declarada:** a área vem da geometria e não dos atributos de área das
   fontes, que às vezes têm erros de digitação.
6. Municípios sem nenhuma feição da categoria recebem `Valor = 0`.

## Indicadores

| ID | Categoria | Fonte | Feições incluídas | Ano de início |
|---|---|---|---|---|
| cf01 | Terras Indígenas | [FUNAI](../fontes/funai.md), `tis_poligonais_portarias` | Todas as TIs com poligonal, em qualquer fase (em estudo, delimitada, declarada, homologada, encaminhada RI, regularizada) e modalidade | Data da primeira fase publicada. TIs sem nenhuma data contam desde 2002 |
| cf02 | UCs de Uso Sustentável | [ICMBio](../fontes/icmbio.md), `limiteucsfederais_a` | UCs federais com `grupouc = US` (Flona, Resex, APA, ARIE, RDS) | `criacaoano` |
| cf03 | Territórios Quilombolas | INCRA | _pendente_ | |
| cf04 | Assentamentos | INCRA | _pendente_ | |
| cf05 | Comunidades (Tô no Mapa) | Tô no Mapa | _pendente_ (contagem, não área) | |

## Limitações conhecidas

- **cf01:** TIs em estudo sem poligonal (163 pontos na camada `tis_pontos`) e aldeias (pontos)
  não têm área e ficam fora do cálculo. As áreas dos DSEIs não estão no GeoServer da FUNAI.
- **cf02:** a camada do ICMBio só tem UCs **federais** e **não inclui RPPNs**.
- **Geometria atual para toda a série:** reduções, ampliações ou extinções de UCs e TIs ao longo
  do tempo não são refletidas.
