"""Datos FICTICIOS generados para las historias y la demostración.

Todo es inventado y determinista (misma semilla, mismo resultado). Los límites del mapa son
reales (IGN); los VALORES (población y tasa) son inventados y no corresponden a ningún concejo.
"""

from __future__ import annotations

import math
import random
from typing import Any

from ..concejos import CONCEJOS, identificador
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


TRAMOS_POBLACION = [
    (2000, "Menos de 2.000 habitantes"),
    (10000, "De 2.000 a 10.000 habitantes"),
    (50000, "De 10.000 a 50.000 habitantes"),
    (float("inf"), "Más de 50.000 habitantes"),
]
FUENTE_FICTICIA = "Datos FICTICIOS de ejemplo"


def _tramo(poblacion: int) -> str:
    return next(nombre for tope, nombre in TRAMOS_POBLACION if poblacion < tope)


def teselas_concejos(caso: str = "completo") -> list[dict[str, Any]]:
    """Los 78 concejos con VALORES FICTICIOS de cinco indicadores, para ``mapa_teselas``.

    ``caso``: ``completo`` (todos los estados), ``sin_dato`` (ningún concejo tiene dato) o
    ``n_insuficiente`` (casi todas las tasas de reclamaciones tienen ``n`` por debajo del mínimo).
    """
    azar = random.Random(2095)
    concejos = []
    for n, codigo in enumerate(sorted(cargar("real")["concejos"])):
        nombre = cargar("real")["concejos"][codigo]["nombre"]
        poblacion = int(10 ** azar.uniform(2.4, 5.0))
        datos: dict[str, Any] = {}
        nota = min(100.0, max(0.0, round(azar.gauss(55, 22))))
        datos["nota"] = {"valor": nota, **({"estado": "no_evaluable"} if n % 19 == 5 else {})}
        sucesos = int(azar.gauss(poblacion / 1600, 2 + poblacion / 9000))
        sucesos = max(0, sucesos if caso != "n_insuficiente" else min(sucesos, 4 + n % 3))
        datos["reclamaciones"] = {"valor": round(sucesos / poblacion * 10000, 1), "n": sucesos}
        datos["cuentas"] = {"valor": float(azar.random() < 0.7)}
        if n % 23 == 9:
            datos["cuentas"] = {"estado": "no_remitido"}
        gasto = round(azar.gauss(1300, 380 + 150000 / poblacion))
        datos["gasto"] = {"valor": max(300, gasto)} if n % 20 != 3 else {"estado": "no_remitido"}
        datos["subvenciones"] = {"valor": round(max(0.0, azar.gauss(160, 90)), 1)}
        if caso == "sin_dato":
            datos = {}
        concejos.append({
            "codigo_ine": codigo, "poblacion": poblacion, "tramo": _tramo(poblacion),
            "url": f"#ficha-{identificador(nombre)}", "datos": datos,
        })
    return concejos


def teselas_indicadores(cuantos: int = 5, caso: str = "completo") -> list[dict[str, Any]]:
    """Definición de los indicadores FICTICIOS del ejemplo, de 1 a 5."""
    todos = [
        {"clave": "nota", "nombre": "Nota de transparencia", "unidad": "puntos de 100",
         "cortes": [20, 40, 60, 80], "decimales": 0, "fuente": FUENTE_FICTICIA,
         "fecha": "2099-01-15"},
        {"clave": "reclamaciones", "nombre": "Reclamaciones por 10.000 habitantes",
         "unidad": "reclamaciones por 10.000 habitantes", "cortes": [2, 4, 6, 8],
         "n_minimo": 5, "n_nombre": "reclamaciones", "fuente": FUENTE_FICTICIA,
         "fecha": "2099-01-15"},
        {"clave": "cuentas", "nombre": "Rendición de cuentas a la Sindicatura", "unidad": "",
         "cortes": [1], "decimales": 0, "nombres_clases": ["No rinde cuentas", "Rinde cuentas"],
         "etiquetas_valor": {"0": "no rinde cuentas", "1": "rinde cuentas"},
         "fuente": FUENTE_FICTICIA, "fecha": "2099-01-15"},
        {"clave": "gasto", "nombre": "Gasto por habitante", "unidad": "euros por habitante",
         "cortes": [800, 1100, 1400, 1700], "decimales": 0, "fuente": FUENTE_FICTICIA,
         "fecha": "2099-01-15"},
        {"clave": "subvenciones", "nombre": "Subvenciones recibidas por habitante",
         "unidad": "euros por habitante", "cortes": [50, 100, 150, 200],
         "fuente": FUENTE_FICTICIA, "fecha": "2099-01-15"},
    ]
    return todos[:cuantos]


def _poisson(azar: random.Random, lam: float) -> int:
    if lam > 30:
        return max(0, round(azar.gauss(lam, math.sqrt(lam))))
    limite, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= azar.random()
        if p <= limite:
            return k
        k += 1


def embudo_reclamaciones(vacio: bool = False) -> list[dict[str, Any]]:
    """Un grupo con 78 concejos FICTICIOS: habitantes y reclamaciones (3 sin dato, 3 atípicos)."""
    azar = random.Random(2096)
    puntos = []
    for k in range(1, 79):
        poblacion = int(10 ** azar.uniform(2.4, 5.43))
        tasa = 0.0006 * (3.2 if k in (11, 40, 63) else 0.2 if k == 25 else 1)
        sucesos = _poisson(azar, poblacion * tasa)
        sin_dato = vacio or k in (7, 33, 58)
        puntos.append({"nombre": f"Concejo FICTICIO {k}", "tamano": poblacion,
                       "sucesos": None if sin_dato else sucesos})
    return [{"nombre": None, "puntos": puntos}]


def embudo_notas() -> list[dict[str, Any]]:
    """Cuatro tramos de población FICTICIOS con indicadores cumplidos entre evaluables."""
    azar = random.Random(2094)
    grupos = []
    tramos = [("Menos de 2.000 habitantes", 39, 0.45), ("De 2.000 a 10.000", 20, 0.55),
              ("De 10.000 a 50.000", 15, 0.7), ("Más de 50.000", 4, 0.85)]
    for nombre, cuantos, p in tramos:
        puntos = []
        for k in range(1, cuantos + 1):
            evaluables = azar.randint(8, 30)
            cumplidos = sum(azar.random() < (0.95 if k == 3 else p) for _ in range(evaluables))
            puntos.append({"nombre": f"Concejo FICTICIO {k}", "tamano": evaluables,
                           "sucesos": None if k % 13 == 0 else cumplidos})
        grupos.append({"nombre": nombre, "puntos": puntos})
    return grupos


EJEMPLOS = {
    "concejos_buscador": concejos_buscador,
    "mapa_concejos": mapa_concejos,
    "mapa_cortes": mapa_cortes,
    "subvenciones_300": lambda: subvenciones(300),
    "subvenciones_24": lambda: subvenciones(24),
    "puntos_tramos": puntos_tramos,
    "puntos_tramos_vacios": lambda: puntos_tramos(vacio=True),
    "nombres_concejos": lambda: list(CONCEJOS),
    "teselas_concejos": teselas_concejos,
    "teselas_concejos_sin_dato": lambda: teselas_concejos("sin_dato"),
    "teselas_concejos_n_insuficiente": lambda: teselas_concejos("n_insuficiente"),
    "teselas_indicadores": teselas_indicadores,
    "teselas_indicadores_1": lambda: teselas_indicadores(1),
    "teselas_indicadores_sin_dato": lambda: teselas_indicadores(5, "sin_dato"),
    "teselas_indicadores_n_insuficiente": lambda: teselas_indicadores(5, "n_insuficiente"),
    "embudo_reclamaciones": embudo_reclamaciones,
    "embudo_vacio": lambda: embudo_reclamaciones(vacio=True),
    "embudo_notas": embudo_notas,
}
