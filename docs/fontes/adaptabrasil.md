# AdaptaBrasil MCTI — Índices de risco climático

- **Instituição:** Ministério da Ciência, Tecnologia e Inovação (MCTI)
- **Acesso:** API usada pelo painel https://sistema.adaptabrasil.mcti.gov.br (não documentada)
- **Obtenção:** automática (`python -m osa obter adaptabrasil`)
- **Módulo:** [`src/osa/fontes/adaptabrasil.py`](../../src/osa/fontes/adaptabrasil.py)
- **Indicadores:** rc01, rc02

## Rotas

| Rota | Conteúdo |
|---|---|
| `/api/hierarquia` | Todos os indicadores: id, título, setor, anos disponíveis |
| `/api/mapa-dados/BR/municipio/<id>/<ano>/null` | Valor de cada município (com `geocod_ibge`) no ano de referência |

O cenário é `null` para o ano de referência (presente). Os anos 2030 e 2050 são projeções, que
exigem um cenário (otimista ou pessimista) e não são usadas.

## Indicadores baixados

| id | Indicador | Setor | Ano de referência | Uso |
|---|---|---|---|---|
| 2 | Índice de risco de impacto do estresse hídrico | Recursos hídricos | 2020 | rc01 |
| 5001 | Risco de impacto da seca na disponibilidade de alimentos | Segurança alimentar | 2017 | rc02 (a confirmar) |
| 5048 | Risco de impacto da seca no acesso e consumo de alimentos | Segurança alimentar | 2017 | rc02 (a confirmar) |

Escala de 0 (menor risco) a 1 (maior risco). Cobre 5.570 municípios; Boa Esperança do Norte/MT,
criado em 2025, não tem valor.
