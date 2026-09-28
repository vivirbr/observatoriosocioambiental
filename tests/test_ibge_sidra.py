from osa.fontes.ibge_sidra import interpretar

RESPOSTA = [
    {
        "id": "8331",
        "resultados": [
            {
                "classificacoes": [{"id": "782", "categoria": {"40137": "Borracha (látex coagulado)"}}],
                "series": [
                    {"localidade": {"id": "1100015"}, "serie": {"2020": "12", "2021": "-"}},
                    {"localidade": {"id": "1100023"}, "serie": {"2020": "...", "2021": "X"}},
                ],
            },
            {
                "classificacoes": [{"id": "782", "categoria": {"40468": "Borracha (látex líquido)"}}],
                "series": [{"localidade": {"id": "1100015"}, "serie": {"2020": "3", "2021": ".."}}],
            },
        ],
    }
]


def test_interpretar_simbolos_e_categorias():
    df = interpretar(RESPOSTA).set_index(["Geocodigo", "Ano", "Categoria"])["Valor"]
    assert df[(1100015, 2020, 40137)] == 12
    assert df[(1100015, 2021, 40137)] == 0  # "-" é zero absoluto
    assert df[(1100015, 2020, 40468)] == 3
    assert df[[(1100023, 2020, 40137), (1100023, 2021, 40137), (1100015, 2021, 40468)]].isna().all()
