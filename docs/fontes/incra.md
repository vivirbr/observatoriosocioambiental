# INCRA — Assentamentos e áreas quilombolas

- **Instituição:** Instituto Nacional de Colonização e Reforma Agrária (INCRA)
- **Acesso:** Acervo Fundiário / certificação — https://certificacao.incra.gov.br/csv_shp/export_shp.py
- **Obtenção:** **manual**. Os servidores do INCRA não respondem de todas as redes.
- **Arquivos:** `data/manual/incra/` (versionados no git)
- **Módulo:** [`src/osa/fontes/incra.py`](../../src/osa/fontes/incra.py)
- **Indicadores:** cf03, cf04
- **Download:** 28/09/2026

## Arquivos

| Arquivo | Feições | Uso |
|---|---|---|
| `Assentamento Brasil.zip` | 8.216 polígonos de projetos de assentamento (fases 3 a 7, todos já criados) | cf04, todos |
| `Áreas de Quilombolas.zip` | 444 polígonos de territórios quilombolas (RTID, portaria, decreto, títulos, CCDRU) | cf03, exceto `fase = TITULO ANULADO` |

## Como atualizar

1. Baixe os shapefiles **Brasil** de "Assentamento" e "Áreas de Quilombolas" pelo navegador.
2. Substitua os arquivos em `data/manual/incra/`, mantendo os nomes, e atualize a data acima.
3. Rode `python -m osa processar cf03 cf04`.

## Observações

- Há 119 códigos SIPRA repetidos em assentamentos (projetos divididos em mais de um polígono). A
  união das geometrias no cálculo evita contagem dupla.
- O campo `area_calc_` fica ~2–3% abaixo da área em Albers, provavelmente por ter sido calculado em
  outra projeção. A pipeline usa a área calculada em Albers.
