"""Datos FICTICIOS generados para las historias y la demostración.

Todo es inventado y determinista (misma semilla, mismo resultado). Los límites del mapa son
reales (IGN); los VALORES (población y tasa) son inventados y no corresponden a ningún concejo.
"""

from __future__ import annotations

import random
from typing import Any

from ..concejos import CONCEJOS
from ..datos import cortes_por_quintiles, lista_concejos
from ..geometria import cargar


def concejos_buscador() -> list[dict[str, str]]:
    """Los 78 concejos con enlace de prueba (``#ficha-<id>``): ningún enlace real."""
    return lista_concejos("#ficha-{id}")


def mapa_concejos() -> list[dict[str, Any]]:
    """Los 78 concejos con código INE real y población y tasa FICTICIAS (3 sin dato, 9 pequeñas).

    La geometría (``real`` o ``teselas``) la pone el macro; aquí solo van los VALORES inventados.
    """
    azar = random.Random(2099)
    concejos = []
    for n, codigo in enumerate(sorted(cargar("real")["concejos"])):
        poblacion = int(10 ** azar.uniform(2.4, 5.0))
        # Los concejos pequeños oscilan más: justo lo que el aviso debe advertir.
        valor = round(max(0.5, azar.gauss(12, 3 + 2500 / poblacion)), 1)
        sin_dato = n in (7, 40, 66)
        concejos.append(
            {"codigo_ine": codigo, "poblacion": poblacion, "valor": None if sin_dato else valor}
        )
    return concejos


def mapa_cortes() -> list[float]:
    return cortes_por_quintiles([c["valor"] for c in mapa_concejos()])


def subvenciones(n: int = 300) -> list[list[Any]]:
    """Filas FICTICIAS de subvenciones: subvención, año, entidad, materia e importe."""
    azar = random.Random(2098)
    entidades = [f"Entidad FICTICIA {k}" for k in range(1, 6)]
    materias = ["Cultura", "Deporte", "Empleo", "Medio rural", "Servicios sociales"]
    filas = []
    for k in range(1, n + 1):
        importe = round(azar.uniform(300, 90000), 2)
        texto = f"{importe:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
        filas.append(
            [
                f"Subvención FICTICIA {k:03d}",
                str(azar.choice([2022, 2023, 2024, 2025])),
                azar.choice(entidades),
                azar.choice(materias),
                {"valor": texto, "orden": importe},
            ]
        )
    return filas


def puntos_tramos(vacio: bool = False) -> list[dict[str, Any]]:
    """Cinco tramos de población FICTICIOS con puntuaciones de 0 a 100, empates y no evaluables."""
    azar = random.Random(2097)
    tramos = []
    for nombre, cuantos in [("Menos de 500 habitantes", 14), ("De 500 a 2.000", 22),
                            ("De 2.000 a 10.000", 24), ("De 10.000 a 50.000", 14),
                            ("Más de 50.000", 4)]:
        puntos = []
        for k in range(cuantos):
            valor = None if k % 7 == 6 else float(azar.choice(range(5, 100, 5)))
            nombre_punto = f"Concejo FICTICIO {k + 1}"
            puntos.append({"nombre": nombre_punto, "valor": None if vacio else valor})
        tramos.append({"nombre": nombre, "puntos": puntos})
    return tramos


EJEMPLOS = {
    "concejos_buscador": concejos_buscador,
    "mapa_concejos": mapa_concejos,
    "mapa_cortes": mapa_cortes,
    "subvenciones_300": lambda: subvenciones(300),
    "subvenciones_24": lambda: subvenciones(24),
    "puntos_tramos": puntos_tramos,
    "puntos_tramos_vacios": lambda: puntos_tramos(vacio=True),
    "nombres_concejos": lambda: list(CONCEJOS),
}
