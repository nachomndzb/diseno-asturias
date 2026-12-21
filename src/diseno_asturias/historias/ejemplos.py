"""Datos FICTICIOS generados para las historias y la demostración.

Todo es inventado y determinista (misma semilla, mismo resultado). Los concejos de la
geometría de prueba se llaman ``Concejo FICTICIO n`` y no se parecen al territorio real.
"""

from __future__ import annotations

import random
from typing import Any

from ..concejos import CONCEJOS
from ..datos import cortes_por_quintiles, lista_concejos

COLUMNAS_GEOMETRIA = 13
FILAS_GEOMETRIA = 6
LADO_X = 40
LADO_Y = 56


def concejos_buscador() -> list[dict[str, str]]:
    """Los 78 concejos con enlace de prueba (``#ficha-<id>``): ningún enlace real."""
    return lista_concejos("#ficha-{id}")


def _vertices(azar: random.Random) -> list[list[tuple[float, float]]]:
    """Rejilla de vértices con ruido: celdas vecinas comparten lados, como un mapa."""
    malla = []
    for j in range(FILAS_GEOMETRIA + 1):
        fila = []
        for i in range(COLUMNAS_GEOMETRIA + 1):
            borde = i in (0, COLUMNAS_GEOMETRIA) or j in (0, FILAS_GEOMETRIA)
            ruido = 4 if borde else 9
            x = i * LADO_X + azar.uniform(-ruido, ruido)
            y = j * LADO_Y + azar.uniform(-ruido, ruido)
            fila.append((x, y))
        malla.append(fila)
    return malla


def mapa_concejos() -> list[dict[str, Any]]:
    """78 celdas de geometría FICTICIA con población y tasa FICTICIAS (3 sin dato, 9 pequeñas)."""
    azar = random.Random(2099)
    malla = _vertices(azar)
    concejos = []
    for n in range(COLUMNAS_GEOMETRIA * FILAS_GEOMETRIA):
        j, i = divmod(n, COLUMNAS_GEOMETRIA)
        cuatro = [malla[j][i], malla[j][i + 1], malla[j + 1][i + 1], malla[j + 1][i]]
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in cuatro) + " Z"
        poblacion = int(10 ** azar.uniform(2.4, 5.0))
        # Los concejos pequeños oscilan más: justo lo que el aviso debe advertir.
        valor = round(max(0.5, azar.gauss(12, 3 + 2500 / poblacion)), 1)
        concejos.append(
            {
                "nombre": f"Concejo FICTICIO {n + 1}",
                "poblacion": poblacion,
                "valor": None if n in (7, 40, 66) else valor,
                "d": d,
                "tx": round(sum(x for x, _ in cuatro) / 4, 1),
                "ty": round(sum(y for _, y in cuatro) / 4, 1),
            }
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
