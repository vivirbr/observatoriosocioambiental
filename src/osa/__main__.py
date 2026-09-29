"""Linha de comando da pipeline.

    python -m osa listar
    python -m osa obter ibge_sidra
    python -m osa processar pr01 pr06
    python -m osa processar --tema producao
    python -m osa processar --todos
    python -m osa consolidar
"""

import argparse
import sys

import pandas as pd

from osa import catalogo, consolidacao, fontes, indicadores, pipeline


def cmd_listar(_args) -> None:
    implementados = indicadores.registro()
    tema_atual = None
    for ind in catalogo.carregar().values():
        if ind.tema != tema_atual:
            tema_atual = ind.tema
            print(f"\n{tema_atual}")
        marca = "x" if ind.id in implementados else " "
        print(f"  [{marca}] {ind.tipo:<36} fonte: {ind.fonte} ({ind.obtencao})")
    print(f"\nFontes implementadas: {', '.join(fontes.disponiveis())}")


def cmd_obter(args) -> None:
    for fonte in args.fontes:
        print(f"Obtendo {fonte}...")
        pasta = fontes.obter(fonte)
        print(f"  -> {pasta}")


def cmd_processar(args) -> int:
    todos = catalogo.carregar()
    if args.todos:
        ids = [i for i in todos if i in indicadores.registro()]
    elif args.tema:
        do_tema = [i for i, ind in todos.items() if ind.tema == args.tema]
        ids = [i for i in do_tema if i in indicadores.registro()]
        pendentes = sorted(set(do_tema) - set(ids))
        if pendentes:
            print(f"Ainda não implementados (ignorados): {', '.join(pendentes)}")
    else:
        ids = args.ids

    desconhecidos = [i for i in ids if i not in todos]
    if desconhecidos or not ids:
        print(f"Indicadores inválidos ou nenhum informado: {desconhecidos}", file=sys.stderr)
        return 2

    falhas = 0
    for id_ in ids:
        try:
            destino = pipeline.processar(id_)
            print(f"[ok]    {id_} -> {destino}")
        except Exception as e:  # segue para os próximos indicadores
            falhas += 1
            print(f"[falha] {id_}: {e}", file=sys.stderr)
    return 1 if falhas else 0


def cmd_consolidar(_args) -> None:
    destino, ausentes = consolidacao.consolidar()
    df = pd.read_csv(destino, usecols=["Tipo"])
    print(f"{destino}: {len(df)} linhas, {df['Tipo'].nunique()} indicadores")
    if ausentes:
        print(f"Sem CSV (não incluídos): {', '.join(ausentes)}")


def main() -> int:
    parser = argparse.ArgumentParser(prog="osa", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="comando", required=True)

    sub.add_parser("listar", help="lista indicadores do catálogo e o status")

    p_obter = sub.add_parser("obter", help="baixa os dados brutos de uma ou mais fontes")
    p_obter.add_argument("fontes", nargs="+")

    p_proc = sub.add_parser("processar", help="gera os CSVs dos indicadores")
    grupo = p_proc.add_mutually_exclusive_group()
    grupo.add_argument("ids", nargs="*", default=[])
    grupo.add_argument("--tema")
    grupo.add_argument("--todos", action="store_true", help="todos os indicadores implementados")

    sub.add_parser("consolidar", help="junta todos os indicadores em um único CSV")

    args = parser.parse_args()
    if args.comando == "listar":
        cmd_listar(args)
    elif args.comando == "obter":
        cmd_obter(args)
    elif args.comando == "processar":
        return cmd_processar(args)
    elif args.comando == "consolidar":
        cmd_consolidar(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
