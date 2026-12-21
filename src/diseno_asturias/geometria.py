"""Geometría de los 78 concejos para el macro ``mapa_coloreado``.

Dos geometrías precalculadas, en ``geo/``: ``real`` (límites del IGN simplificados) y ``teselas``
(un cuadrado por concejo). Ver ``geo/LEEME.md`` para la fuente, la licencia y la atribución, y
``scripts/geometria.py`` para regenerarlas.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any

CARPETA = Path(__file__).resolve().parent / "geo"
ARCHIVOS = {"real": "concejos.json", "teselas": "concejos_teselas.json"}


@cache
def cargar(nombre: str) -> dict[str, Any]:
    """Geometría ``real`` o ``teselas``.

    Devuelve ``caja`` (viewBox), ``atribucion`` y ``concejos``: un diccionario por código INE
    (``"33001"`` a ``"33078"``) con ``nombre``, ``d``, ``tx``, ``ty`` y ``centroide``.
    """
    if nombre not in ARCHIVOS:
        raise ValueError(f"geometria debe ser {' o '.join(ARCHIVOS)}, no {nombre!r}")
    datos = json.loads((CARPETA / ARCHIVOS[nombre]).read_text(encoding="utf-8"))
    datos["concejos"] = {c["codigo_ine"]: c for c in datos["concejos"]}
    return datos


def situacion_texto(codigo_ine: str) -> dict[str, Any]:
    """Texto de situación de un concejo para la miniatura: zona de Asturias y concejos vecinos.

    La zona sale de la posición del centroide en el mapa real: tercio occidental, central u
    oriental. Devuelve ``nombre``, ``zona`` (por ejemplo ``"el oriente de Asturias"``) y
    ``vecinos`` (nombres, por orden alfabético).
    """
    g = cargar("real")
    if codigo_ine not in g["concejos"]:
        raise ValueError(f"código INE desconocido: {codigo_ine!r}")
    ancho = float(g["caja"].split()[2])
    x = g["concejos"][codigo_ine]["centroide"][0] / ancho
    zona = "el occidente" if x < 1 / 3 else "el oriente" if x > 2 / 3 else "el centro"
    vecinos = sorted(
        g["concejos"][b if a == codigo_ine else a]["nombre"]
        for a, b in g["vecinos"] if codigo_ine in (a, b)
    )
    return {"nombre": g["concejos"][codigo_ine]["nombre"], "zona": f"{zona} de Asturias",
            "vecinos": vecinos}
