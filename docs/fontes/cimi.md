# CIMI — Relatório "Violência contra os Povos Indígenas no Brasil"

- **Instituição:** Conselho Indigenista Missionário (CIMI)
- **Acesso:** https://cimi.org.br/observatorio-da-violencia/edicoes-anteriores/
- **Obtenção:** automática (`python -m osa obter cimi`)
- **Módulo:** [`src/osa/fontes/cimi.py`](../../src/osa/fontes/cimi.py)
- **Indicadores:** cs06

## Edições

20 relatórios em PDF, em português: volumes 2003–2005 e 2006–2007 e um por ano de 2008 a 2025.
Os de **2006 a 2016** estão com link quebrado (404) no site do CIMI e são baixados do
**Internet Archive**. As cópias de 2013 e 2015 de algumas datas estão truncadas; o módulo usa
snapshots de dez/2022, que abrem por inteiro.

## Extração

Os relatórios são diagramados em duas colunas. O texto é extraído coluna a coluna, com
`pdfplumber`, e guardado em `data/interim/cimi/`. Cada caso é um bloco de campos rotulados
(TERRA INDÍGENA, POVO, MUNICÍPIO, VÍTIMA, DESCRIÇÃO…) sob um cabeçalho de categoria e de estado
com o total impresso.

O formato muda entre as edições:

| Edições | Estado e total | Rótulos |
|---|---|---|
| 2003–2007 | `Mato Grosso do Sul: 23 casos` | `Terra indígena (município): Buriti (Sidrolândia)`, casos iniciados por data |
| 2008–2012 | `AL – 2 caso(s) – 2 Vítima(s)` | capitalização irregular (`MUnicípio`, `descriÇÃo`) |
| 2013–2015 | não aparece no texto | `TERRA INDÍGENA:`, `DESCRIÇÃO:` |
| 2016–2019 | `MATO GROSSO DO SUL – 7 Casos` | maiúsculas |
| 2020–2025 | `Acre` / `1 caso` (duas linhas) | `VÍTIMA(S):`, `POVO(S):` |

Um caso novo começa numa data seguida de rótulo ou na repetição de certos rótulos. Há três
variantes dessa regra; para cada relatório usa-se a que reproduz mais totais impressos por
estado (`ler()` devolve a variante escolhida).

## Conferência

O número de casos lidos em cada bloco de estado é comparado com o total impresso no relatório.
Margem aceita pelo projeto (set/2026):

| Edição | Blocos de estado que batem | Casos localizados no município |
|---|---|---|
| 2003–2005 | 341/379 | 64% |
| 2006–2007 | 262/279 | 67% |
| 2008–2012 | 89–100% | 90–94% |
| 2013 | estado não aparece no texto | 52% |
| 2014–2015 | estado não aparece no texto | 82–88% |
| 2016–2025 | 94–100% (2010, 2012 e 2017: 100%) | 83–93% |

## Localização do caso

1. Campo MUNICÍPIO (o primeiro, se houver vários).
2. Na falta dele, a Terra Indígena: primeiro município listado pela FUNAI **na UF do caso**. O nome
   é comparado com variantes (sem parênteses como "(reestudo)", partes de nomes compostos) e
   com tolerância de grafia.
3. Em 2013–2015, sem UF no texto: o município ou a TI só são aceitos se o nome existir em uma
   única UF.

Ficam sem município os casos de "várias" TIs, os sem município nem TI, e os de TIs que não estão
na base da FUNAI (retomadas, aldeias, terras sem providência).

## Ano

Nos relatórios anuais, o ano do relatório. Nos volumes 2003–2005 e 2006–2007, o ano da data de
cada caso. Casos sem data herdam o ano do caso anterior no mesmo bloco de estado (as listas são
cronológicas). Casos em blocos sem nenhuma data ficam de fora (249 em 2003–2005, 197 em 2006–2007).
