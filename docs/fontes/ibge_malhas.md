# IBGE — Malha municipal

- **Instituição:** Instituto Brasileiro de Geografia e Estatística (IBGE)
- **Acesso:** https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/
- **Versão:** 2025 (`BR_Municipios_2025.zip`, SIRGAS 2000)
- **Obtenção:** automática (`python -m osa obter ibge_malhas`)
- **Módulo:** [`src/osa/fontes/ibge_malhas.py`](../../src/osa/fontes/ibge_malhas.py)
- **Uso:** base de todas as agregações espaciais por município ([`osa.comum.geo`](../../src/osa/comum/geo.py))

## Tratamento

- A malha tem 5.573 feições. As lagoas dos Patos (4300001) e Mirim (4300002) têm código próprio,
  mas não são municípios, e são excluídas. Restam 5.571 municípios.
- A versão em Albers usada nos cálculos fica em cache em `data/interim/ibge_malhas/`.
- A malha de 2025 é usada para todos os anos da série. Municípios criados depois de 2002
  (ex.: Boa Esperança do Norte/MT, 2025) aparecem em todos os anos com os limites atuais.
