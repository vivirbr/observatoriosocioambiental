# Observatório Socioambiental

Este repositório reúne **todo o processo de obtenção e processamento dos dados** distribuídos na plataforma [Observatório Socioambiental](https://www.observatoriosocioambiental.com.br/).

O objetivo é garantir **transparência e reprodutibilidade**: qualquer pessoa pode verificar de onde vêm os dados apresentados na plataforma, como eles foram tratados e reproduzir os resultados a partir das fontes originais.

## O que você encontra aqui

- **Obtenção dos dados**: scripts e rotinas de coleta a partir das fontes originais (download, consultas a APIs, raspagem etc.).
- **Processamento**: limpeza, padronização, integração e cálculo de indicadores.
- **Documentação**: descrição das fontes, metodologias e decisões adotadas em cada etapa.

## Formato dos dados

O resultado final é **`data/processed/indicadores_consolidados.csv`**, gerado por `python -m osa consolidar`. Ele reúne todos os indicadores, as notas de 0 a 100 de cada tema (`tema_<tema>`) e o índice de **pressão socioambiental** (`pressao_socioambiental`); ver a [metodologia do índice](docs/indicadores/pressao_socioambiental.md).

No arquivo final, todos os valores têm 1 casa decimal (os cálculos usam a precisão completa). Cada indicador também gera seu próprio arquivo, `data/processed/<tema>/<tipo>.csv`. Todos os arquivos têm as colunas:

| Coluna | Descrição |
|---|---|
| `Geocodigo` | Código IBGE do município (7 dígitos) |
| `Ano` | Ano de referência (série de 2002 a 2025, conforme a disponibilidade da fonte) |
| `Valor` | Valor do indicador, na unidade informada no catálogo |
| `Tipo` | Identificador do indicador, por exemplo `pr06_soja_area_plantada` |

Indicadores espaciais usam a [malha municipal do IBGE](docs/fontes/ibge_malhas.md) de 2025 como referência.

Nos indicadores de área e de contagem, municípios sem ocorrência no ano aparecem com `Valor = 0`. Quando a fonte não tem dado para um município e ano (por exemplo, sigilo no IBGE ou município fora da cobertura), a linha não aparece. As exceções estão na documentação de cada indicador.

## Estrutura do repositório

```
observatoriosocioambiental/
├── catalogo/indicadores.yaml   # registro de todos os indicadores (id, tipo, fonte, unidade, status)
├── src/osa/
│   ├── fontes/                 # obtenção: um módulo por fonte, salva em data/raw/<fonte>/<data>/
│   ├── indicadores/            # processamento: um módulo por tema, uma função por indicador
│   ├── comum/                  # utilitários compartilhados (I/O, HTTP, validação, geo)
│   └── pipeline.py             # padroniza, valida e salva cada indicador
├── data/
│   ├── raw/                    # dados brutos baixados (não versionados)
│   ├── manual/                 # dados obtidos manualmente (versionados)
│   ├── interim/                # etapas intermediárias (não versionados)
│   └── processed/              # CSVs finais (não versionados)
├── docs/
│   ├── fontes/                 # origem, acesso e limitações de cada fonte
│   └── indicadores/            # metodologia de cada indicador
├── notebooks/                  # exploração (a pipeline não depende deles)
└── tests/
```

## Indicadores

O catálogo completo, com nome, descrição e unidade, está em [`catalogo/indicadores.yaml`](catalogo/indicadores.yaml). O status atual pode ser consultado com `python -m osa listar`.

| Tema | Indicadores | Fontes |
|---|---|---|
| [Produção](docs/indicadores/producao.md) | pr01–pr06 | [IBGE Sidra (PAM/PPM)](docs/fontes/ibge_sidra.md) |
| [Categorias fundiárias](docs/indicadores/categorias_fundiarias.md) | cf01–cf06 | [FUNAI](docs/fontes/funai.md), [CNUC/MMA](docs/fontes/mma_cnuc.md), [INCRA](docs/fontes/incra.md), [Tô no Mapa](docs/fontes/tonomapa.md) |
| [Impactos ambientais](docs/indicadores/impactos_ambientais.md) | ia01–ia04 | [INPE (Prodes)](docs/fontes/inpe_prodes.md), [ICV](docs/fontes/icv.md), [IBAMA](docs/fontes/ibama.md), [MapBiomas Fogo](docs/fontes/mapbiomas_fogo.md) |
| [Risco climático](docs/indicadores/risco_climatico.md) | rc01–rc02 | [AdaptaBrasil (MCTI)](docs/fontes/adaptabrasil.md) |
| [Conflitos sociais](docs/indicadores/conflitos_sociais.md) | cs01–cs06 | [CPT](docs/fontes/cpt.md), [MTE](docs/fontes/mte.md), [CIMI](docs/fontes/cimi.md) |
| [Pressão socioambiental](docs/indicadores/pressao_socioambiental.md) | `tema_*`, `pressao_socioambiental` | Calculados a partir dos indicadores acima (0–100) |

### Situação

**Todos os 24 indicadores estão prontos**, além das notas por tema e do índice de pressão socioambiental.

| ID | Indicador | Anos | Situação |
|---|---|---|---|
| pr01–pr06 | Borracha, rebanho bovino, cacau, café, dendê e soja | 2002–2025 (bovino até 2024) | ✅ |
| cf01 | Terras Indígenas (ha) | situação atual (2025) | ✅ |
| cf02 | UCs de Uso Sustentável (ha) | situação atual (2025) | ✅ |
| cf03 | Territórios Quilombolas (ha) | situação atual (2025) | ✅ |
| cf04 | Assentamentos (ha) | situação atual (2025) | ✅ |
| cf05 | Comunidades no Tô no Mapa | situação atual (2025) | ✅ |
| cf06 | Aldeias e Terras Indígenas em estudo | situação atual (2025) | ✅ |
| ia01 | Desmatamento Prodes (ha) | 2017–2025 | ✅ |
| ia02 | Desmatamento sem autorização de supressão (ha) | 2017–2024 | ✅ |
| ia03 | Embargos do IBAMA por dano à vegetação | 2002–2025 | ✅ |
| ia04 | Cicatriz de fogo (ha) | 2002–2025 | ✅ |
| rc01 | Risco de estresse hídrico (0–1) | 2020 | ✅ |
| rc02 | Risco para segurança alimentar (0–1) | 2017 | ✅ |
| cs01 | Conflitos por terra (CPT) | 2002–2025 | ✅ |
| cs02 | Conflitos pela água (CPT) | 2002–2025 | ✅ |
| cs03 | Trabalho escravo (CPT) | 2002–2025 | ✅ |
| cs04 | Pessoas vítimas de violência no campo (CPT) | 2002–2025 | ✅ |
| cs05 | Trabalhadores no cadastro de empregadores do MTE | 2018–2025 | ✅ |
| cs06 | Violência contra povos indígenas (CIMI) | 2003–2025 | ✅ |

### Fontes obtidas manualmente

A maioria das fontes é baixada automaticamente por `python -m osa obter <fonte>`. Três não são:

| Fonte | Onde colocar | Por quê |
|---|---|---|
| [INCRA](docs/fontes/incra.md) | `data/manual/incra/` (versionado) | Os servidores do INCRA não respondem de todas as redes |
| [ICV](docs/fontes/icv.md) | `data/manual/icv/` (o geodatabase fica fora do git, > 100 MB) | Base cedida pelo ICV |
| [CPT](docs/fontes/cpt.md) | `data/manual/cpt/` (fora do git: contém dados pessoais de vítimas) | Planilhas municipais cedidas pelo CEDOC; o painel público só tem totais por estado |

## Índice de pressão socioambiental

Além dos indicadores, o CSV final traz uma nota de 0 a 100 para cada tema (`tema_<tema>`) e o índice de **pressão socioambiental** (`pressao_socioambiental`), em que **100 = maior pressão**. O cálculo é feito por [`src/osa/indice.py`](src/osa/indice.py) ao rodar `python -m osa consolidar`:

1. **Nota de cada indicador (0–100):** percentil com zero fixo, calculado sobre toda a série 2002–2025. O menor valor (em geral 0) recebe 0, o maior recebe 100, e empates recebem a mesma nota.
2. **Nota de cada tema (0–100):** média das notas dos indicadores do tema disponíveis no município e ano, escalonada de novo de 0 a 100.
3. **Pressão socioambiental (0–100):** média das notas dos temas disponíveis no município e ano, escalonada de 0 a 100.

Regras adotadas:

- **Só entram os valores existentes.** Se num município e ano há 8 de 10 indicadores, a média é dividida por 8.
- **Valor maior = mais pressão** em todos os indicadores, inclusive nas categorias fundiárias.
- **Valores absolutos**, sem dividir pela área do município. Municípios grandes, sobretudo na Amazônia, tendem a ter notas mais altas por somarem mais hectares.
- **Temas sem série anual** (categorias fundiárias, situação de 2025, e risco climático, anos de referência 2017 e 2020) entram com o mesmo valor em todos os anos.

Cuidados de leitura: temas com muitos zeros, como conflitos sociais, tendem a ficar binários (a maioria dos municípios não tem registro no ano). Anos em que uma fonte entra ou sai (como 2025, sem rebanho bovino e sem o dado do ICV) têm saltos que não são mudança real de pressão. Detalhes em [`docs/indicadores/pressao_socioambiental.md`](docs/indicadores/pressao_socioambiental.md).

## Como reproduzir

Requer Python 3.11 ou superior.

```bash
git clone https://github.com/vivirbr/observatoriosocioambiental.git
cd observatoriosocioambiental
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,geo,pdf]"

python -m osa listar                   # indicadores e status
python -m osa obter ibge_sidra         # baixa os dados brutos de uma fonte
python -m osa processar --tema producao
python -m osa processar pr06           # ou indicadores específicos
python -m osa processar --todos        # todos os implementados
python -m osa consolidar               # CSV final com índice de pressão socioambiental

pytest                                 # testes
```

Os dados brutos e os resultados ficam em `data/`, fora do git. Cada coleta é guardada em `data/raw/<fonte>/<AAAA-MM-DD>/`, e o processamento usa sempre a coleta mais recente.

### Processamentos pesados

A maior parte dos indicadores roda em segundos ou poucos minutos. Os mais demorados:

| Indicador | Tempo aproximado | Observação |
|---|---|---|
| ia01 (Prodes) | ~20 min | ~740 MB de dados brutos |
| ia02 (ICV) | ~20 min | |
| ia04 (MapBiomas Fogo) | ~15 min **por ano** (~6 h no total) | ~3 GB de memória por processo. Rode fora do editor, com `OSA_PROCESSOS=1 nohup python -m osa processar ia04 > ia04.log 2>&1 &`. Cada ano fica salvo em `data/interim/` e uma execução interrompida retoma de onde parou. |
| cs06 (CIMI) | ~1 h na primeira vez | Extração de texto de 20 PDFs, guardada em cache |

### Como adicionar um indicador

1. Se a fonte for nova, crie `src/osa/fontes/<fonte>.py` com uma função `obter()` e documente a fonte em `docs/fontes/<fonte>.md`.
2. No módulo do tema, em `src/osa/indicadores/`, escreva uma função decorada com `@indicador("<id>")` que retorne um DataFrame com `Geocodigo`, `Ano` e `Valor`.
3. Mude o `status` do indicador para `implementado` em `catalogo/indicadores.yaml`.

## Como citar

Ao utilizar os dados ou o código deste repositório, cite a plataforma [Observatório Socioambiental](https://www.observatoriosocioambiental.com.br/) e este repositório.

## Licença

_A definir._

## Contato

Dúvidas, sugestões ou problemas com os dados podem ser reportados pelas [issues](https://github.com/vivirbr/observatoriosocioambiental/issues) deste repositório.
