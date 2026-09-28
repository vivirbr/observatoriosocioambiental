# ICV — Desmatamento Prodes × autorizações de supressão (ASV)

- **Instituição:** Instituto Centro de Vida (ICV)
- **Obtenção:** **manual**, arquivo fornecido pelo ICV
- **Arquivos:** `data/manual/icv/`
  - `prodes_amz_cerrado_sj_asv.gdb.zip` (~500 MB): **fora do git**, maior que o limite do GitHub
  - `nota-metodologica-bases-de-dados-pt.pdf`: nota metodológica do ICV (versionada)
- **Módulo:** [`src/osa/fontes/icv.py`](../../src/osa/fontes/icv.py)
- **Indicadores:** ia02
- **Recebido em:** 28/09/2026

## Conteúdo

O geodatabase tem duas camadas:

| Camada | Feições | Uso |
|---|---|---|
| `prodes_amz_cerrado_2009a2024_sj_asv_ibama_pontos_sj_asv_pol` | 1,79 milhão de polígonos Prodes (Amazônia e Cerrado, 2009–2024), com a classificação do ICV no campo `Indicio` | ia02 |
| `br_asvs_transp_ativa_julho2025_icv_cit` | 326 mil autorizações compiladas pelo ICV (jul/2025) | referência |

Valores de `Indicio`: `Sem ASV` (1.741.926), `ASV poligono` (52.144), `ASV ponto e poligono` (285), `ASV ponto` (245).

## Metodologia do ICV (resumo da nota)

- Autorizações (ASV e UAS) compiladas de órgãos estaduais e federais em jul/2025. Autorizações
  em ponto recebem um buffer de 60 m.
- Um polígono Prodes é considerado autorizado se intersecta **qualquer** autorização, sem área
  mínima de sobreposição.
- Prodes Amazônia Legal, Cerrado e Pantanal de 07/11/2024. O Pantanal tem só 79 polígonos no arquivo.

## Limitações

- **O arquivo não traz o cruzamento com embargos**, embora a nota o descreva. O ia02 considera
  apenas a ausência de ASV.
- Cobre só Amazônia e Cerrado, até 2024.
- A versão do Prodes usada pelo ICV (nov/2024, recorte da Amazônia Legal) difere da usada no
  ia01. Os dois indicadores não são diretamente comparáveis.
- Para atualizar, substitua o zip mantendo o nome e remova `data/interim/icv/`, que guarda a
  cópia descompactada.
