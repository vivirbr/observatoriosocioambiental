# Observatório Socioambiental

Este repositório reúne **todo o processo de obtenção e processamento dos dados** distribuídos na plataforma [Observatório Socioambiental](https://www.observatoriosocioambiental.com.br/).

O objetivo é garantir **transparência e reprodutibilidade**: qualquer pessoa pode verificar de onde vêm os dados apresentados na plataforma, como eles foram tratados e reproduzir os resultados a partir das fontes originais.

## O que você encontra aqui

- **Obtenção dos dados**: scripts e rotinas de coleta a partir das fontes originais (download, consultas a APIs, raspagem etc.).
- **Processamento**: limpeza, padronização, integração e cálculo de indicadores.
- **Documentação**: descrição das fontes, metodologias e decisões adotadas em cada etapa.

## Estrutura do repositório

> A estrutura abaixo é uma proposta e deve ser atualizada conforme o repositório evoluir.

```
observatoriosocioambiental/
├── data/
│   ├── raw/          # Dados brutos, como obtidos das fontes (não versionados, se forem grandes)
│   └── processed/    # Dados processados, no formato distribuído pela plataforma
├── src/
│   ├── obtencao/     # Scripts de coleta dos dados
│   └── processamento/# Scripts de tratamento e cálculo de indicadores
├── docs/             # Metodologia e descrição das fontes
└── README.md
```

## Fontes de dados

| Conjunto de dados | Fonte | Link | Frequência de atualização |
|-------------------|-------|------|---------------------------|
| _a preencher_     |       |      |                           |

## Como reproduzir

1. Clone o repositório:
   ```bash
   git clone https://github.com/vivirbr/observatoriosocioambiental.git
   cd observatoriosocioambiental
   ```
2. Instale as dependências (_a definir_).
3. Execute as etapas de obtenção e, em seguida, de processamento (_a definir_).

## Como citar

Ao utilizar os dados ou o código deste repositório, cite a plataforma [Observatório Socioambiental](https://www.observatoriosocioambiental.com.br/) e este repositório.

## Licença

_A definir._

## Contato

Dúvidas, sugestões ou problemas com os dados podem ser reportados pelas [issues](https://github.com/vivirbr/observatoriosocioambiental/issues) deste repositório.
