# Tô no Mapa

- **Iniciativa:** IPAM, ISPN, Rede Cerrado e Instituto Cerrados
- **Acesso:** mapa público — https://tonomapa.org.br/mapa/ (conteúdo em
  https://tonomapa.eita.org.br/relatorios/mapa_publico)
- **Obtenção:** automática (`python -m osa obter tonomapa`)
- **Módulo:** [`src/osa/fontes/tonomapa.py`](../../src/osa/fontes/tonomapa.py)
- **Indicadores:** cf05

## Como os dados são obtidos

Não há API nem download. A página do mapa público traz, no próprio HTML, um array JavaScript
com todas as comunidades cadastradas. O módulo guarda a página em `data/raw/tonomapa/<data>/` e
extrai os campos com expressões regulares: id, nome, público, município, estado, famílias,
status de revisão e ponto de referência.

**Atenção:** se o site mudar o formato da página, a extração quebra. O teste
[`tests/test_tonomapa.py`](../../tests/test_tonomapa.py) documenta o formato esperado.

## Conteúdo (setembro/2026)

- 417 comunidades: 356 públicas e 61 não públicas, estas sem município nem localização.
- Status das públicas: Validado (330), Enviado ao PTT (15), Em processo de envio ao PTT (11).

## Atribuição ao município

Cada comunidade é contada no **município declarado no cadastro**, cruzado pelo nome (sem acentos
e sem diferenciar maiúsculas) com a malha do IBGE. Quando o nome não é encontrado, usa-se o
município que contém o ponto de referência. Em set/2026, todas as 356 foram encontradas pelo nome.
Em 28 casos o ponto cai num município vizinho, em geral territórios que cruzam a divisa.
