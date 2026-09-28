# MTE — Cadastro de Empregadores ("lista suja")

- **Instituição:** Ministério do Trabalho e Emprego (MTE), Inspeção do Trabalho
- **Acesso:** https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/areas-de-atuacao/cadastro_de_empregadores.csv
- **Obtenção:** automática (`python -m osa obter mte`)
- **Módulo:** [`src/osa/fontes/mte.py`](../../src/osa/fontes/mte.py)
- **Indicadores:** cs05

## Conteúdo

Empregadores que submeteram trabalhadores a condições análogas às de escravo, com decisão
administrativa sem recurso: ano da ação fiscal, UF, empregador, endereço do estabelecimento,
trabalhadores envolvidos, CNAE, datas da decisão e da inclusão.

É uma **lista vigente**: cada empregador fica nela por dois anos após a inclusão. Não há
histórico oficial das versões anteriores, então a coleta de cada data guarda o retrato da lista
naquele momento (`data/raw/mte/<data>/`).

## Município

Não há coluna de município. Ele é extraído do fim do endereço do estabelecimento, que é texto
livre ([`municipio_do_endereco`](../../src/osa/fontes/mte.py)):

1. A UF é a do fim do endereço ("/MG"). A coluna UF é a da unidade que fiscalizou e às vezes
   difere.
2. Testa-se cada trecho separado por vírgula ou hífen, do último para o primeiro, removendo
   prefixos como "ZONA RURAL DE" e "MUNICÍPIO DE".
3. A comparação com os nomes do IBGE tolera erros de digitação (similaridade ≥ 0,88 na mesma
   UF, ex.: "COROMADEL" → Coromandel).
4. Endereços no DF vão para Brasília, único município do DF.

Em set/2026, 38 de 575 empregadores (143 de 4.698 trabalhadores) ficaram sem município:
"residência de <pessoa>" (trabalho doméstico), fiscalizações indiretas e áreas descritas como
limítrofes entre municípios.
