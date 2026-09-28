from osa.fontes.tonomapa import interpretar

HTML = """
        var territorios = [
            {
                id: 5825,
                nome: 'Comunidade d\\'Água',
                publico: true,
                municipio: 'Carolina',
                estado: 'Maranhão',
                qtde_familias: 45,
                poligono: [[[-9.44, -40.81], [-9.45, -40.82]]],
                segmentos: ['Ribeirinhos'],
                poligonoMarker: [-9.44254916906775, -40.81498704254995],
                statusRevisao: "Validado",
                territorio_url: "/territorio/detail/5825/"
            },
            {
                id: 17,
                nome: 'Privada',
                publico: false,
                conflitos: [],
            },
        ];
"""


def test_interpretar():
    df = interpretar(HTML).set_index("id")
    assert list(df.index) == [5825, 17]
    publica = df.loc[5825]
    assert publica["publico"] and publica["municipio"] == "Carolina"
    assert (publica["lat"], publica["lon"]) == (-9.44254916906775, -40.81498704254995)
    assert publica["status_revisao"] == "Validado"
    assert not df.loc[17, "publico"]
    assert df.loc[17, "lat"] is None or df.loc[17, "lat"] != df.loc[17, "lat"]  # None ou NaN
