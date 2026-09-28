# MMA — Cadastro Nacional de Unidades de Conservação (CNUC)

- **Instituição:** Ministério do Meio Ambiente e Mudança do Clima (MMA)
- **Acesso:** portal de dados abertos — https://dados.mma.gov.br/dataset/unidadesdeconservacao
- **Obtenção:** automática (`python -m osa obter mma_cnuc`), com alternativa manual (ver abaixo)
- **Módulo:** [`src/osa/fontes/mma_cnuc.py`](../../src/osa/fontes/mma_cnuc.py)
- **Indicadores:** cf02

## Conteúdo

Versão `shp_cnuc_2025_08.zip`: 3.122 UCs com poligonal, sendo 2.101 de Uso Sustentável e 1.021
de Proteção Integral, nas esferas federal, estadual e municipal. Inclui 1.239 RPPNs. O zip também
traz a camada `cnuc_2025_08_pontos`, com 180 UCs sem poligonal, que não é usada.

## Como a versão é escolhida

1. `obter` consulta a API CKAN do portal e baixa o shapefile mais recente **com download direto**
   em `dados.mma.gov.br`.
2. Desde 2026, algumas versões saem só por link do **SharePoint**, que exige login (por exemplo,
   `CNUC_2026_07`). Nesse caso `obter` mostra um aviso com o link. Para usar essa versão, baixe o
   zip pelo navegador e salve em `data/manual/mma_cnuc/`, mantendo `cnuc_AAAA_MM` no nome.
3. `ler` usa a versão mais recente (pelo `AAAA_MM` do nome) entre a baixada e a manual.

## Observações

- O `.dbf` tem textos em UTF-8 truncados no meio de um caractere, o que impede a leitura direta.
  O módulo lê em latin-1 e decodifica de volta.
- O servidor do MMA às vezes fica muito lento (menos de 30 KB/s) e não aceita retomar downloads
  interrompidos.
