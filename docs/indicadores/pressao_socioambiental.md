# Pressão socioambiental e notas por tema (0–100)

Calculadas em [`osa.indice`](../../src/osa/indice.py) e gravadas no CSV final junto com os
indicadores (`python -m osa consolidar`).

| Tipo | Conteúdo |
|---|---|
| `tema_producao`, `tema_categorias_fundiarias`, `tema_impactos_ambientais`, `tema_risco_climatico`, `tema_conflitos_sociais` | Nota de 0 a 100 de cada tema |
| `pressao_socioambiental` | Nota de 0 a 100 do conjunto dos temas |

Em todas as notas, **100 = maior pressão**.

## Método

1. **Nota de cada indicador:** percentil de 0 a 100 com zero fixo. Os valores são ordenados, o
   menor (em geral 0) recebe 0, o maior recebe 100, e empates recebem a mesma nota. Sem o zero
   fixo, os muitos municípios sem ocorrência (empatados em 0) ganhariam nota intermediária.
2. **Nota do tema:** média das notas dos indicadores do tema **disponíveis** no município e ano
   (se há 3 de 4, divide-se por 3), escalonada de novo de 0 a 100 pelo mesmo percentil.
3. **Pressão socioambiental:** média das notas dos temas **disponíveis** no município e ano, escalonada
   de 0 a 100 pelo mesmo percentil.

Decisões do projeto:

- Em todos os indicadores, valor maior = mais pressão, inclusive nas categorias fundiárias
  (mais povos e comunidades expostos).
- Valores absolutos, sem dividir pela área do município.
- Os percentis são calculados sobre toda a série 2002–2025, e não ano a ano, para que as notas
  sejam comparáveis no tempo.
- Temas sem série anual (**categorias fundiárias**, situação de 2025, e **risco climático**,
  anos de referência 2017 e 2020) entram com o mesmo valor em todos os anos.

## Leitura dos resultados

- **Temas com muitos zeros tendem a ficar binários.** Em conflitos sociais, a maioria dos
  municípios não tem nenhum registro no ano e fica em 0. Com os seis indicadores (CPT, MTE e CIMI)
  o efeito é menor, mas a média nacional do tema segue baixa (~12).
- **Mudanças na cobertura mudam o índice.** Como a média usa só os temas e indicadores disponíveis,
  anos em que entra ou sai uma fonte têm saltos que não são mudança real de pressão. Exemplo:
  2025 (sem rebanho bovino e sem o desmatamento sem ASV do ICV). Comparações entre esse ano e os
  demais pedem cautela.
