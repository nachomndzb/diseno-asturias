"""Gráfico de embudo (funnel plot) para el macro ``embudo``: límites de control calculados aquí.

Un embudo pone la tasa (o la proporción) de cada concejo frente a su tamaño y dibuja, alrededor
del valor global, los límites que cabría esperar solo por azar: al 95 % (dos desviaciones) y al
99,8 % (tres). Los concejos pequeños tienen límites anchos, así que un valor extremo de un
concejo de 300 vecinos no se confunde con uno de 200.000. Método de Spiegelhalter (2005),
https://doi.org/10.1002/sim.1970.

Dos tipos de dato:

* ``tasa``: sucesos entre exposición (reclamaciones entre habitantes), distribución de Poisson;
* ``proporcion``: aciertos entre casos (indicadores cumplidos entre evaluables), binomial.

Los límites son exactos (cuantiles de Poisson o binomial). Si hay sobredispersión (los puntos se
dispersan más de lo que el azar explica), el factor φ de Spiegelhalter ensancha los límites con
la aproximación normal y se avisa en el texto.
"""

from __future__ import annotations

import math
from typing import Any

from .teselas import formato, plural

NIVELES = {"95": 0.05, "998": 0.002}  # probabilidad total fuera de los límites
Z = {"95": 1.959964, "998": 3.090232}  # valor z de la normal para cada nivel
TIPOS = ("tasa", "proporcion")

# Marco del SVG (unidades del viewBox).
ANCHO, ALTO = 480, 300
MARGEN = {"izq": 52, "der": 20, "arr": 26, "abj": 46}


# ---------------------------------------------------------------- distribuciones exactas


def _pmf_poisson(k: int, lam: float) -> float:
    return math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1)) if lam > 0 else float(k == 0)


def _pmf_binomial(k: int, n: int, p: float) -> float:
    if p <= 0:
        return float(k == 0)
    if p >= 1:
        return float(k == n)
    logc = math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
    return math.exp(logc + k * math.log(p) + (n - k) * math.log1p(-p))


def cuantil_poisson(p: float, lam: float) -> int:
    """Menor ``k`` con P(X <= k) >= p para X de Poisson de media ``lam``."""
    if lam > 5000:  # aproximación normal con corrección de continuidad: sobra para dibujar
        z = _z_de(p)
        return max(0, math.ceil(lam + z * math.sqrt(lam) - 0.5))
    acumulada, k = 0.0, 0
    while True:
        acumulada += _pmf_poisson(k, lam)
        if acumulada >= p or k > lam + 40 * math.sqrt(lam + 1) + 50:
            return k
        k += 1


def cuantil_binomial(p: float, n: int, pr: float) -> int:
    """Menor ``k`` con P(X <= k) >= p para X binomial de ``n`` casos y probabilidad ``pr``."""
    acumulada = 0.0
    for k in range(n + 1):
        acumulada += _pmf_binomial(k, n, pr)
        if acumulada >= p:
            return k
    return n


def _z_de(p: float) -> float:
    """Cuantil de la normal estándar (algoritmo de Acklam, error por debajo de 1e-8)."""
    a = [
        -39.69683028665376,
        220.9460984245205,
        -275.9285104469687,
        138.357751867269,
        -30.66479806614716,
        2.506628277459239,
    ]
    b = [
        -54.47609879822406,
        161.5858368580409,
        -155.6989798598866,
        66.80131188771972,
        -13.28068155288572,
    ]
    c = [
        -0.007784894002430293,
        -0.3223964580411365,
        -2.400758277161838,
        -2.549732539343734,
        4.374664141464968,
        2.938163982698783,
    ]
    d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416]
    if p < 0.02425:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1
        )
    if p > 1 - 0.02425:
        return -_z_de(1 - p)
    q = p - 0.5
    r = q * q
    return (
        (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5])
        * q
        / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    )


# ---------------------------------------------------------------- límites


def limites(
    tipo: str, tamano: float, objetivo: float, nivel: str, phi: float = 1.0
) -> tuple[float, float]:
    """Límites inferior y superior, en la escala de ``objetivo`` (proporción de 0 a 1 o tasa).

    ``tamano`` es la exposición (habitantes) o el número de casos. ``nivel``: ``"95"`` o ``"998"``.
    """
    if tipo not in TIPOS:
        raise ValueError(f"tipo debe ser {' o '.join(TIPOS)}")
    cola = NIVELES[nivel] / 2
    if tipo == "tasa":
        media = objetivo * tamano
        varianza = media
    else:
        media = objetivo * tamano
        varianza = tamano * objetivo * (1 - objetivo)
    if phi > 1:  # sobredispersión: aproximación normal con la varianza multiplicada por φ
        ancho = Z[nivel] * math.sqrt(phi * varianza)
        bajo, alto = max(0.0, media - ancho), media + ancho
    elif tipo == "tasa":
        bajo = cuantil_poisson(cola, media)
        alto = cuantil_poisson(1 - cola, media)
    else:
        n = round(tamano)
        bajo = cuantil_binomial(cola, n, objetivo)
        alto = cuantil_binomial(1 - cola, n, objetivo)
    if tipo == "proporcion":
        alto = min(alto, tamano)
    return bajo / tamano, alto / tamano


def sobredispersion(tipo: str, puntos: list[dict[str, Any]], objetivo: float) -> float:
    """Factor φ de Spiegelhalter: media de los cuadrados de las puntuaciones z truncadas al 10 %.

    Solo se devuelve un φ mayor que 1 si la sobredispersión es significativa (aproximación
    normal a la distribución de φ, una cola al 5 %); si no, 1.
    """
    zs = []
    for p in puntos:
        esperado = objetivo * p["tamano"]
        varianza = esperado if tipo == "tasa" else p["tamano"] * objetivo * (1 - objetivo)
        if varianza > 0:
            zs.append((p["sucesos"] - esperado) / math.sqrt(varianza))
    if len(zs) < 10:
        return 1.0
    zs.sort()
    corte = max(1, len(zs) // 10)
    recortados = [min(max(z, zs[corte]), zs[-corte - 1]) for z in zs]
    phi = sum(z * z for z in recortados) / len(recortados)
    return phi if phi > 1 + 1.645 * math.sqrt(2 / (len(zs) - 1)) else 1.0


# ---------------------------------------------------------------- escalas y dibujo


def _techo(valor: float) -> float:
    """Redondea hacia arriba a 1, 2 o 5 por una potencia de diez."""
    if valor <= 0:
        return 1.0
    magnitud = 10 ** math.floor(math.log10(valor))
    for paso in (1, 2, 5, 10):
        if valor <= paso * magnitud:
            return paso * magnitud
    return 10 * magnitud


def _marcas_log(minimo: float, maximo: float) -> list[float]:
    """Marcas del eje logarítmico: potencias de diez o, si hay pocas, también 2 y 5 por ellas."""
    desde, hasta = math.floor(math.log10(minimo)), math.ceil(math.log10(maximo))
    todas = [m * 10.0**e for e in range(desde, hasta + 1) for m in (1, 2, 5)]
    dentro = [m for m in todas if minimo <= m <= maximo]
    potencias = [m for m in dentro if math.log10(m).is_integer()]
    return potencias if len(potencias) >= 3 else dentro


def _marca(valor: float) -> str:
    return formato(valor, 0 if valor >= 1 or valor == 0 else 1 if valor >= 0.1 else 2)


def _marcas_lineal(maximo: float) -> list[float]:
    paso = _techo(maximo / 4)
    return [paso * k for k in range(int(maximo / paso) + 1)]


def _grupo(
    grupo: dict[str, Any],
    tipo: str,
    multiplicador: float,
    eje_x: str,
    ajustar: bool,
    objetivo: float | None,
) -> dict[str, Any]:
    puntos, sin_dato = [], []
    for p in grupo["puntos"]:
        if p.get("sucesos") is None or not p.get("tamano"):
            sin_dato.append(p)
        else:
            puntos.append({**p, "tasa": p["sucesos"] / p["tamano"]})
    total = len(puntos) + len(sin_dato)
    res: dict[str, Any] = {
        "nombre": grupo.get("nombre"),
        "puntos": [],
        "sin_dato": sin_dato,
        "evaluables": len(puntos),
        "total": total,
        "texto_evaluables": f"{len(puntos)} de {total} evaluables",
    }
    if not puntos:
        res.update(objetivo=None, phi=1.0, curvas=None, marcas_x=[], marcas_y=[])
        return res
    suma_suc = sum(p["sucesos"] for p in puntos)
    suma_tam = sum(p["tamano"] for p in puntos)
    meta = objetivo if objetivo is not None else suma_suc / suma_tam
    phi = sobredispersion(tipo, puntos, meta) if ajustar else 1.0
    xs = [p["tamano"] for p in puntos]
    xmin, xmax = min(xs), max(xs)
    if eje_x == "log":
        holgura = 1.25 if xmax / xmin >= 1.5 else 2.0
        inf, sup = xmin / holgura, xmax * holgura
        marcas_x = _marcas_log(inf, sup)

        def px(v: float) -> float:
            return MARGEN["izq"] + (math.log10(v) - math.log10(inf)) / (
                math.log10(sup) - math.log10(inf)
            ) * (ANCHO - MARGEN["izq"] - MARGEN["der"])
    else:
        paso = _techo(xmax / 4)
        inf, sup = 0.0, math.ceil(xmax * 1.02 / paso) * paso
        marcas_x = _marcas_lineal(sup)

        def px(v: float) -> float:
            return MARGEN["izq"] + (v - inf) / (sup - inf) * (ANCHO - MARGEN["izq"] - MARGEN["der"])

    # Eje y
    if tipo == "proporcion":
        ymax = 1.0
    else:
        extremo = max(max(p["tasa"] for p in puntos), meta * 1.6)
        ymax = _techo(extremo * 1.1 * multiplicador) / multiplicador
    marcas_y = _marcas_lineal(ymax * multiplicador)

    def py(v: float) -> float:
        v = min(max(v, 0.0), ymax)
        return ALTO - MARGEN["abj"] - v / ymax * (ALTO - MARGEN["abj"] - MARGEN["arr"])

    # Curvas: se calculan en 60 tamaños repartidos por el eje (el primero y el último incluidos)
    pasos = 60
    curvas = {n: {"inf": [], "sup": []} for n in NIVELES}
    for k in range(pasos + 1):
        t = k / pasos
        v = (
            10 ** (math.log10(inf) + t * (math.log10(sup) - math.log10(inf)))
            if eje_x == "log"
            else max(inf + t * (sup - inf), 1)
        )
        if tipo == "proporcion":
            v = max(1, round(v))
        for n in NIVELES:
            lo, hi = limites(tipo, v, meta, n, phi)
            curvas[n]["inf"].append((round(px(v), 1), round(py(lo), 1)))
            curvas[n]["sup"].append((round(px(v), 1), round(py(hi), 1)))
    for p in puntos:
        lo95, hi95 = limites(tipo, p["tamano"], meta, "95", phi)
        lo998, hi998 = limites(tipo, p["tamano"], meta, "998", phi)
        t = p["tasa"]
        if t > hi998:
            pos = "sup998"
        elif t < lo998:
            pos = "inf998"
        elif t > hi95:
            pos = "sup95"
        elif t < lo95:
            pos = "inf95"
        else:
            pos = "dentro"
        res["puntos"].append(
            {
                **p,
                "x": round(px(p["tamano"]), 1),
                "y": round(py(t), 1),
                "pos": pos,
                "lim95": (lo95, hi95),
                "lim998": (lo998, hi998),
            }
        )
    res.update(
        objetivo=meta,
        phi=phi,
        curvas=curvas,
        marcas_x=[(_marca(m), round(px(m), 1)) for m in marcas_x],
        marcas_y=[(_marca(m), round(py(m / multiplicador), 1)) for m in marcas_y],
        y_objetivo=round(py(meta), 1),
    )
    res["x0"], res["x1"] = MARGEN["izq"], ANCHO - MARGEN["der"]
    res["y0"], res["y1"] = MARGEN["arr"], ALTO - MARGEN["abj"]
    return res


POSICIONES = {
    "dentro": "Dentro de los límites",
    "sup95": "Por encima del límite del 95 %",
    "inf95": "Por debajo del límite del 95 %",
    "sup998": "Por encima del límite del 99,8 %",
    "inf998": "Por debajo del límite del 99,8 %",
}


def _trazado(puntos: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:g},{y:g}" for x, y in puntos)


def preparar(
    grupos: list[dict[str, Any]],
    tipo: str,
    multiplicador: float = 1,
    eje_x: str = "log",
    sobredispersion_: bool = True,
    objetivo: float | None = None,
    decimales: int = 1,
    unidad: str = "",
) -> dict[str, Any]:
    """Plan del macro ``embudo``: un gráfico por grupo (por ejemplo, uno por tramo de población).

    ``grupos``: ``{"nombre", "puntos": [{"nombre", "tamano", "sucesos"}]}``. Un punto sin
    ``sucesos``
    (o con ``tamano`` 0) es "no evaluable" y no se dibuja, pero cuenta en "X de Y evaluables".
    ``objetivo`` fija el valor global (en la misma escala que ``sucesos / tamano``); por defecto
    es el cociente de las sumas de cada grupo.
    """
    if tipo not in TIPOS:
        raise ValueError(f"tipo debe ser {' o '.join(TIPOS)}")
    if eje_x not in ("log", "lineal"):
        raise ValueError("eje_x debe ser 'log' o 'lineal'")
    plan = [_grupo(g, tipo, multiplicador, eje_x, sobredispersion_, objetivo) for g in grupos]
    for g in plan:
        g["nombre_corto"] = g["nombre"]
        if g["curvas"]:
            g["trazados"] = {
                f"{lado}{n}": _trazado(g["curvas"][n][lado])
                for n in NIVELES
                for lado in ("inf", "sup")
            }
            g["objetivo_txt"] = formato(g["objetivo"] * multiplicador, decimales)
        fuera = {p: sum(q["pos"] == p for q in g["puntos"]) for p in POSICIONES if p != "dentro"}
        g["fuera"] = fuera
        g["fuera_998"] = fuera["sup998"] + fuera["inf998"]
        g["fuera_95"] = fuera["sup95"] + fuera["inf95"] + g["fuera_998"]
        g["descripcion"] = _descripcion_grupo(g, multiplicador, decimales, unidad)
    total = sum(g["total"] for g in plan)
    evaluables = sum(g["evaluables"] for g in plan)
    return {
        "grupos": plan,
        "total": total,
        "evaluables": evaluables,
        "texto_evaluables": f"{evaluables} de {total} evaluables",
        "posiciones": POSICIONES,
        "tabla": _tabla(plan, tipo, multiplicador, decimales),
    }


def _descripcion_grupo(g: dict[str, Any], mult: float, dec: int, unidad: str) -> str:
    if not g["evaluables"]:
        return f"Ningún concejo de los {g['total']} es evaluable: no hay nada que dibujar."
    partes = [
        f"{plural(g['evaluables'], 'concejo evaluable', 'concejos evaluables')} de {g['total']}.",
        f"El valor global es {formato(g['objetivo'] * mult, dec)}{' ' + unidad if unidad else ''}.",
    ]
    f = g["fuera"]
    if g["fuera_95"] == 0:
        partes.append(
            "Ningún concejo queda fuera de los límites del 95 %: las diferencias caben en el azar."
        )
    else:
        partes.append(
            f"{plural(g['fuera_95'], 'concejo queda', 'concejos quedan')} fuera de los límites "
            "del 95 %, "
            f"{g['fuera_998']} de ellos fuera de los del 99,8 % "
            f"({f['sup998'] + f['sup95']} por encima, {f['inf998'] + f['inf95']} por debajo)."
        )
    if g["phi"] > 1:
        partes.append(
            f"Los puntos se dispersan más de lo que explica el azar (factor φ = "
            f"{formato(g['phi'], 2)}), así que los límites se han ensanchado."
        )
    return " ".join(partes)


def _tabla(plan: list[dict[str, Any]], tipo: str, mult: float, dec: int) -> list[list[Any]]:
    filas = []
    for g in plan:
        for p in sorted(g["puntos"], key=lambda p: -p["tasa"]):
            lo95, hi95 = p["lim95"]
            lo998, hi998 = p["lim998"]
            filas.append(
                [
                    p["nombre"],
                    g["nombre"] or "Todos",
                    {"valor": formato(p["tamano"], 0), "orden": p["tamano"]},
                    {"valor": formato(p["sucesos"], 0), "orden": p["sucesos"]},
                    {"valor": formato(p["tasa"] * mult, dec), "orden": p["tasa"] * mult},
                    f"{formato(lo95 * mult, dec)} a {formato(hi95 * mult, dec)}",
                    f"{formato(lo998 * mult, dec)} a {formato(hi998 * mult, dec)}",
                    POSICIONES[p["pos"]],
                ]
            )
        for p in g["sin_dato"]:
            filas.append([p["nombre"], g["nombre"] or "Todos", None, None, None, None, None, None])
    return filas
