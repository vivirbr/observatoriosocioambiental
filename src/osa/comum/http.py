"""Requisições HTTP com tentativas e user-agent de navegador.

Alguns servidores públicos (ex.: geoserver da FUNAI) recusam o user-agent padrão
das bibliotecas HTTP com 403.
"""

import time
from pathlib import Path

import requests

USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def _requisitar(url: str, params: dict | None, stream: bool, tentativas: int, timeout: int):
    for tentativa in range(1, tentativas + 1):
        try:
            resp = requests.get(
                url, params=params, stream=stream, timeout=timeout,
                headers={"User-Agent": USER_AGENT},
            )
            resp.raise_for_status()
            return resp
        except requests.RequestException:
            if tentativa == tentativas:
                raise
            time.sleep(5 * tentativa)


def get_json(url: str, params: dict | None = None, tentativas: int = 4, timeout: int = 180):
    return _requisitar(url, params, False, tentativas, timeout).json()


def baixar(url: str, destino: Path, params: dict | None = None,
           tentativas: int = 4, timeout: int = 600) -> Path:
    """Baixa `url` para `destino`. Grava em arquivo temporário e só renomeia ao final,
    para que um download interrompido não seja confundido com um completo."""
    if destino.exists():
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".parcial")
    with _requisitar(url, params, True, tentativas, timeout) as resp, open(parcial, "wb") as f:
        for bloco in resp.iter_content(chunk_size=1 << 20):
            f.write(bloco)
    parcial.rename(destino)
    return destino


def baixar_wfs(url_servico: str, camada: str, destino: Path, **kwargs) -> Path:
    """Baixa uma camada inteira de um serviço WFS (GeoServer) como GeoJSON."""
    params = {
        "service": "WFS",
        "version": "1.0.0",
        "request": "GetFeature",
        "typeName": camada,
        "outputFormat": "application/json",
    }
    return baixar(url_servico, destino, params=params, **kwargs)
