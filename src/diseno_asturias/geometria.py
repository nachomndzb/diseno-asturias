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
