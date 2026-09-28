# MapBiomas Fogo — Área queimada anual

- **Instituição:** MapBiomas
- **Acesso:** bucket público do MapBiomas —
  `https://storage.googleapis.com/mapbiomas-public/initiatives/brasil/collection_10/fire-col5/annual_burned_vectors_v1/`
- **Versão:** Coleção 5 (1985–2025)
- **Obtenção:** automática (`python -m osa obter mapbiomas_fogo`)
- **Módulo:** [`src/osa/fontes/mapbiomas_fogo.py`](../../src/osa/fontes/mapbiomas_fogo.py)
- **Indicadores:** ia04

## Por que vetores e não estatísticas prontas

O MapBiomas não publica tabela de área queimada por município para download:

- a página de estatísticas do site só traz cobertura do solo e irrigação;
- no Dataverse, a Coleção 5 de fogo não tem arquivos tabulares, e a Coleção 3 só tem bioma × estado;
- o painel da plataforma calcula as estatísticas sob demanda, por uma API não documentada.

Por isso a pipeline baixa os **polígonos anuais de área queimada** (um zip por ano, ~50–90 MB,
~500 mil polígonos) e calcula a área por município com o mesmo método dos demais indicadores de
área (recorte pela malha do IBGE, união por município, Albers).

## Validação

Para 2024 a soma nacional deu 30,2 Mha, compatível com o total divulgado pelo MapBiomas para o ano.

## Limitações

- O painel da plataforma já mostra a **Coleção 5.1** (out/2026); o bucket público tem a
  **Coleção 5**. Pode haver pequenas diferenças entre as duas.
- O MapBiomas também publica a área queimada **mensal**; o ia04 usa só a anual.
- O processamento é pesado: ~12 min e ~3 GB de memória por ano. Os anos rodam em paralelo; o
  número de processos é ajustado pela variável de ambiente `OSA_PROCESSOS` (padrão 2). Cada ano
  calculado fica salvo em `data/interim/mapbiomas_fogo/`, e uma execução interrompida retoma de
  onde parou. Em máquinas com pouca memória, rode fora do editor:
  `OSA_PROCESSOS=1 nohup python -m osa processar ia04 > ia04.log 2>&1 &`
