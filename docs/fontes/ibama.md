# IBAMA — Termos de embargo e autos de infração

- **Instituição:** Instituto Brasileiro do Meio Ambiente e dos Recursos Naturais Renováveis (IBAMA)
- **Acesso:** dados abertos, atualização diária
  - https://dadosabertos.ibama.gov.br/dataset/fiscalizacao-termo-de-embargo
  - https://dadosabertos.ibama.gov.br/dataset/fiscalizacao-auto-de-infracao
- **Obtenção:** automática (`python -m osa obter ibama`)
- **Módulo:** [`src/osa/fontes/ibama.py`](../../src/osa/fontes/ibama.py)
- **Indicadores:** ia03

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `termo_de_embargo.csv` (~210 MB) | Um registro por termo de embargo: data, município (código IBGE), status, descrição, área, auto de infração vinculado |
| `auto_infracao_csv.zip` (~120 MB) | Autos de infração, um CSV por ano, com o tipo de infração (`TIPO_INFRACAO`) |

**Atenção:** os links do termo de embargo no portal CKAN estão quebrados (`dados/TERMOS/...`). O
arquivo atual está em `dados/TERMOS_DE_EMBARGO/TERMO_EMBARGO/termo_de_embargo.csv`.

## Como se identifica o embargo por desmatamento

O termo de embargo não tem um campo confiável de motivo para toda a série:

| Campo | Disponível desde |
|---|---|
| `TIPO_AREA` = "Desmatamento" | 2014 |
| Enquadramento legal do termo (arts. do Decreto 6.514/2008) | 2019 |
| `TIPO_INFRACAO` do **auto de infração vinculado** | toda a série (~100% dos embargos desde 2009; 45–80% entre 2002 e 2008) |

A pipeline usa o terceiro: conta o embargo quando o auto de infração vinculado é do tipo
**"Flora"**, ou seja, infrações contra a flora (desmatar, destruir ou danificar vegetação
nativa, APP, reserva legal etc.).

## Tratamento

- Um registro por `SEQ_TAD`. Excluem-se os cancelados (`SIT_CANCELADO = S`) e os com status
  "Cancelado", "Substituído por outro" ou "Excluído".
- Ano = ano de `DAT_EMBARGO`. Datas com erro de digitação (ex.: 2925) caem fora da série.
- Códigos de município que não existem na malha do IBGE são descartados (20 em set/2026).

## Limitações

- Entre 2002 e 2008, parte dos embargos não tem auto vinculado nos dados abertos, então a
  contagem desses anos está subestimada.
- "Flora" inclui algumas infrações que não são desmatamento em sentido estrito (ex.: transporte
  de madeira sem licença), mas a grande maioria é destruição ou supressão de vegetação.
