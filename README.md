# Observatório Socioambiental

Este repositório reúne **todo o processo de obtenção e processamento dos dados** distribuídos na plataforma [Observatório Socioambiental](https://www.observatoriosocioambiental.com.br/).

O objetivo é garantir **transparência e reprodutibilidade**: qualquer pessoa pode verificar de onde vêm os dados apresentados na plataforma, como eles foram tratados e reproduzir os resultados a partir das fontes originais.

## O que você encontra aqui

- **Obtenção dos dados**: scripts e rotinas de coleta a partir das fontes originais (download, consultas a APIs, raspagem etc.).
- **Processamento**: limpeza, padronização, integração e cálculo de indicadores.
- **Documentação**: descrição das fontes, metodologias e decisões adotadas em cada etapa.

## Formato dos dados

Todo indicador gera um arquivo `data/processed/<tema>/<tipo>.csv` com as colunas:

| Coluna | Descrição |
|---|---|
| `Geocodigo` | Código IBGE do município (7 dígitos) |
| `Ano` | Ano de referência (série de 2002 a 2025, conforme a disponibilidade da fonte) |
| `Valor` | Valor do indicador, na unidade informada no catálogo |
| `Tipo` | Identificador do indicador, por exemplo `pr06_soja_area_plantada` |

Indicadores espaciais usam a [malha municipal do IBGE](docs/fontes/ibge_malhas.md) de 2025 como referência.

Quando a fonte não tem dado para um município e ano, a linha não aparece. Quando a fonte informa zero, a linha aparece com `Valor = 0`.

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

O catálogo completo está em [`catalogo/indicadores.yaml`](catalogo/indicadores.yaml). O status atual pode ser consultado com `python -m osa listar`.

| Tema | Indicadores | Fontes |
|---|---|---|
| [Conflitos sociais](docs/indicadores/conflitos_sociais.md) | cs01–cs06 | CPT, [MTE](docs/fontes/mte.md), [CIMI](docs/fontes/cimi.md) |
| [Impactos ambientais](docs/indicadores/impactos_ambientais.md) | ia01–ia04 | [INPE (Prodes)](docs/fontes/inpe_prodes.md), [ICV](docs/fontes/icv.md), [IBAMA](docs/fontes/ibama.md), [MapBiomas Fogo](docs/fontes/mapbiomas_fogo.md) |
| Produção | pr01–pr06 | [IBGE Sidra (PAM/PPM)](docs/fontes/ibge_sidra.md) |
| [Risco climático](docs/indicadores/risco_climatico.md) | rc01–rc02 | [AdaptaBrasil (MCTI)](docs/fontes/adaptabrasil.md) |
| [Categorias fundiárias](docs/indicadores/categorias_fundiarias.md) | cf01–cf06 | [FUNAI](docs/fontes/funai.md), [CNUC/MMA](docs/fontes/mma_cnuc.md), [INCRA](docs/fontes/incra.md), [Tô no Mapa](docs/fontes/tonomapa.md) |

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

pytest                                 # testes
```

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
