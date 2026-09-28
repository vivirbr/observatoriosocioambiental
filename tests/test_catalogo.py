from osa import catalogo, fontes, indicadores


def test_catalogo_consistente():
    todos = catalogo.carregar()
    assert len({i.tipo for i in todos.values()}) == len(todos)
    for ind in todos.values():
        assert ind.tipo.startswith(f"{ind.id}_")


def test_implementados_batem_com_catalogo():
    todos = catalogo.carregar()
    registrados = indicadores.registro()
    assert set(registrados) <= set(todos)
    for id_, ind in todos.items():
        assert (ind.status == "implementado") == (id_ in registrados), id_
        if id_ in registrados:
            assert ind.fonte in fontes.disponiveis()
