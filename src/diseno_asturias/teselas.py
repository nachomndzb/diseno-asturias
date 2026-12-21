"""Preparación de los datos del macro ``mapa_teselas``.

Toda la lógica (clases de valor, estados, textos accesibles y descripción generada) vive aquí, en
Python, para poder probarla; el macro solo pinta lo que esta función devuelve. Vocabulario: una
*clase* es una banda de valor (1 a 5); *tramo* se reserva para los tramos de población.

Estados de una tesela, siempre distintos de las clases de valor:

* ``sd``: sin dato (no remitido, no publicado);
* ``ni``: datos insuficientes (``n`` por debajo del mínimo; el valor existe pero no se pinta);
* ``ne``: no evaluable (la metodología no permite calcularlo).
"""

from __future__ import annotations

import re
from typing import Any

from .geometria import cargar

MAX_INDICADORES = 5
MAX_CLASES = 5
SIGLAS = {"sd": "s/d", "ni": "n/i", "ne": "n/e"}
NOMBRES_ESTADO = {"sd": "Sin dato", "ni": "Datos insuficientes", "ne": "No evaluable"}
_SINONIMOS = {
    "sd": "sd",
    "sin_dato": "sd",
    "no_remitido": "sd",
    "ni": "ni",
    "insuficiente": "ni",
    "datos_insuficientes": "ni",
    "ne": "ne",
    "no_evaluable": "ne",
}
_CLAVE = re.compile(r"[a-z0-9][a-z0-9-]*")


def formato(valor: float | int, decimales: int = 1) -> str:
    """Número con coma decimal y punto de millares: ``formato(1234.5)`` da ``1.234,5``."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def plural(n: int, singular: str, plural_: str) -> str:
    return f"{formato(n, 0)} {singular if n == 1 else plural_}"


def clase_de(valor: float, cortes: list[float]) -> int:
    """Clase (1 a ``len(cortes) + 1``) de un valor: el número de cortes que alcanza, más uno."""
    return 1 + sum(valor >= corte for corte in cortes)


def estado_de(dato: dict[str, Any] | None, cortes: list[float], n_minimo: int | None) -> int | str:
    """Clase (entero) o estado (``"sd"``, ``"ni"``, ``"ne"``) de un concejo en un indicador."""
    dato = dato or {}
    explicito = dato.get("estado")
    if explicito:
        if explicito not in _SINONIMOS:
            raise ValueError(f"estado desconocido: {explicito!r}")
        return _SINONIMOS[explicito]
    if dato.get("valor") is None:
        return "sd"
    n = dato.get("n")
    if n_minimo is not None and n is not None and n < n_minimo:
        return "ni"
    return clase_de(dato["valor"], cortes)


def _lista_nombres(nombres: list[str]) -> str:
    if len(nombres) <= 3:
        return " y ".join([", ".join(nombres[:-1]), nombres[-1]] if len(nombres) > 2 else nombres)
    return f"{nombres[0]}, {nombres[1]} y {len(nombres) - 2} más"


def _leyenda(cortes: list[float], decimales: int, nombres: list[str] | None) -> list[dict]:
    filas = []
    for i in range(len(cortes) + 1):
        if i == 0:
            rango = f"menos de {formato(cortes[0], decimales)}"
        elif i == len(cortes):
            rango = f"{formato(cortes[-1], decimales)} o más"
        else:
            rango = (
                f"de {formato(cortes[i - 1], decimales)} a menos de {formato(cortes[i], decimales)}"
            )
        texto = f"Clase {i + 1}: {nombres[i]} ({rango})" if nombres else f"Clase {i + 1}: {rango}"
        filas.append({"clase": i + 1, "texto": texto})
    return filas


def _validar_indicadores(indicadores: list[dict[str, Any]]) -> None:
    if not 1 <= len(indicadores) <= MAX_INDICADORES:
        raise ValueError(f"mapa_teselas admite de 1 a {MAX_INDICADORES} indicadores")
    claves = [i["clave"] for i in indicadores]
    if len(set(claves)) != len(claves) or not all(_CLAVE.fullmatch(c) for c in claves):
        raise ValueError("las claves de indicador deben ser únicas, en minúsculas y sin espacios")
    for i in indicadores:
        cortes = i["cortes"]
        if not 1 <= len(cortes) <= MAX_CLASES - 1 or cortes != sorted(cortes):
            raise ValueError(
                f"{i['clave']}: cortes de 1 a {MAX_CLASES - 1} límites, de menor a mayor"
            )
        nombres = i.get("nombres_clases")
        if nombres and len(nombres) != len(cortes) + 1:
            raise ValueError(f"{i['clave']}: nombres_clases debe tener {len(cortes) + 1} nombres")


def _tramos(concejos: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Tramos de población en el orden de su concejo más pequeño, con clave ``t1``, ``t2``..."""
    menor: dict[str, float] = {}
    for c in concejos:
        t = c.get("tramo")
        if t:
            menor[t] = min(menor.get(t, float("inf")), c.get("poblacion") or 0)
    ordenados = sorted(menor, key=lambda t: (menor[t], t))
    return [{"clave": f"t{n}", "nombre": t} for n, t in enumerate(ordenados, start=1)]


def _descripcion(ind: dict[str, Any], items: list[dict[str, Any]], n_clases: int) -> str:
    total = len(items)
    unidad = ind["unidad"]
    evaluables = [i for i in items if isinstance(i["estado"], int)]
    partes = [
        "Cada cuadrado es un concejo, colocado según su posición en Asturias; el tamaño no "
        "representa el área.",
        f"Indicador: {ind['nombre']}"
        + (f", en {unidad}." if unidad and unidad.lower() not in ind["nombre"].lower() else "."),
    ]
    if not evaluables:
        partes.append(f"Ningún concejo de los {formato(total, 0)} es evaluable en este indicador.")
    else:
        partes.append(
            f"{formato(len(evaluables), 0)} de {formato(total, 0)} concejos son evaluables."
        )
        cuenta = {c: sum(i["estado"] == c for i in evaluables) for c in range(1, n_clases + 1)}
        maximo = max(cuenta.values())
        mayoria = [c for c, n in cuenta.items() if n == maximo]
        if len(mayoria) == 1:
            partes.append(
                f"La clase con más concejos es la {mayoria[0]}, con {formato(maximo, 0)}."
            )
        else:
            lista = " y ".join(
                [", ".join(str(c) for c in mayoria[:-1]), str(mayoria[-1])]
                if len(mayoria) > 2
                else [str(c) for c in mayoria]
            )
            partes.append(f"Las clases {lista} empatan con {formato(maximo, 0)} concejos cada una.")
        valores = sorted(i["valor"] for i in evaluables)
        alto = [i["nombre"] for i in evaluables if i["valor"] == valores[-1]]
        bajo = [i["nombre"] for i in evaluables if i["valor"] == valores[0]]
        d = ind.get("decimales", 1)
        if ind.get("etiquetas_valor"):
            pass  # indicador de sí o no: los extremos no dicen nada
        elif valores[0] == valores[-1]:
            partes.append(f"Todos los evaluables tienen el mismo valor, {formato(valores[0], d)}.")
        else:
            partes.append(
                f"El valor más alto es {_texto_valor(valores[-1], ind)} en {_lista_nombres(alto)}; "
                f"el más bajo, {_texto_valor(valores[0], ind)} en {_lista_nombres(bajo)}."
            )
    otros = []
    for estado, sin, con in (
        ("sd", "no tiene dato", "no tienen dato"),
        ("ni", "tiene datos insuficientes", "tienen datos insuficientes"),
        ("ne", "no es evaluable", "no son evaluables"),
    ):
        n = sum(i["estado"] == estado for i in items)
        if n:
            extra = ""
            if estado == "ni" and ind.get("n_minimo") is not None:
                extra = f" (n por debajo de {formato(ind['n_minimo'], 0)})"
            otros.append(f"{plural(n, 'concejo', 'concejos')} {sin if n == 1 else con}{extra}")
    if otros:
        partes.append(
            "De los demás, "
            + " y ".join([", ".join(otros[:-1]), otros[-1]] if len(otros) > 2 else otros)
            + "."
        )
    return " ".join(partes)


def _texto_valor(valor: float, ind: dict[str, Any]) -> str:
    etiquetas = ind.get("etiquetas_valor") or {}
    clave = f"{valor:g}"
    if clave in etiquetas:
        return etiquetas[clave]
    texto = formato(valor, ind.get("decimales", 1))
    return f"{texto} {ind['unidad']}" if ind.get("unidad") else texto


def preparar(
    concejos: list[dict[str, Any]],
    indicadores: list[dict[str, Any]],
    umbral_pequeno: int | None = None,
) -> dict[str, Any]:
    """Plan completo del macro ``mapa_teselas``.

    ``concejos``: ``{"codigo_ine", "poblacion", "tramo", "url", "datos": {clave: {"valor", "n",
    "estado"}}}``. ``indicadores``: ``{"clave", "nombre", "unidad", "cortes", "fuente", "fecha"}``
    más
    ``decimales``, ``n_minimo``, ``n_nombre``, ``nombres_clases`` y ``etiquetas_valor`` opcionales.
    """
    _validar_indicadores(indicadores)
    g = cargar("teselas")
    desconocidos = [c["codigo_ine"] for c in concejos if c["codigo_ine"] not in g["concejos"]]
    if desconocidos:
        raise ValueError(f"códigos INE desconocidos: {desconocidos}")
    if len({c["codigo_ine"] for c in concejos}) != len(concejos):
        raise ValueError("hay concejos repetidos")
    tramos = _tramos(concejos)
    clave_tramo = {t["nombre"]: t["clave"] for t in tramos}
    orden = sorted(concejos, key=lambda c: tuple(reversed(g["concejos"][c["codigo_ine"]]["celda"])))
    pequenos = [
        c
        for c in orden
        if umbral_pequeno is not None
        and c.get("poblacion") is not None
        and c["poblacion"] < umbral_pequeno
    ]
    plan_indicadores = []
    for ind in indicadores:
        cortes, decimales = ind["cortes"], ind.get("decimales", 1)
        n_minimo, n_nombre = ind.get("n_minimo"), ind.get("n_nombre", "casos")
        nombres = ind.get("nombres_clases")
        etiquetas = ind.get("etiquetas_valor") or {}
        items = []
        for c in orden:
            gc = g["concejos"][c["codigo_ine"]]
            dato = (c.get("datos") or {}).get(ind["clave"])
            estado = estado_de(dato, cortes, n_minimo)
            valor = (dato or {}).get("valor")
            n = (dato or {}).get("n")
            pequeno = c in pequenos
            tramo = c.get("tramo")
            poblacion = c.get("poblacion")
            vtxt = _texto_valor(valor, ind) if valor is not None else None
            ntxt = f"n = {formato(n, 0)} {n_nombre}" if n is not None else None
            if isinstance(estado, int):
                clase_txt = f"clase {estado}" + (f" ({nombres[estado - 1]})" if nombres else "")
                etiqueta = f"{gc['nombre']}: {vtxt}, {clase_txt}"
            elif estado == "ni":
                etiqueta = f"{gc['nombre']}: datos insuficientes {SIGLAS[estado]}"
            else:
                etiqueta = f"{gc['nombre']}: {NOMBRES_ESTADO[estado].lower()} {SIGLAS[estado]}"
            if ntxt:
                etiqueta += f", {ntxt}"
            if tramo:
                etiqueta += f"; tramo de población {tramo}"
            if pequeno:
                etiqueta += "; concejo pequeño"
            items.append(
                {
                    "codigo": c["codigo_ine"],
                    "nombre": gc["nombre"],
                    "url": c.get("url") or "#",
                    "col": gc["celda"][0],
                    "fila": gc["celda"][1],
                    "estado": estado,
                    "valor": valor,
                    "n": n,
                    "valor_txt": vtxt,
                    "poblacion": poblacion,
                    "tramo": clave_tramo.get(tramo, ""),
                    "tramo_nombre": tramo,
                    "pequeno": pequeno,
                    "etiqueta": etiqueta,
                    "texto": str(estado) if isinstance(estado, int) else SIGLAS[estado],
                    "clase_css": f"clase--{estado}"
                    if isinstance(estado, int)
                    else f"tesela--{estado}",
                }
            )
        n_clases = len(cortes) + 1
        evaluables = [i for i in items if isinstance(i["estado"], int)]
        presentes = [e for e in ("sd", "ni", "ne") if any(i["estado"] == e for i in items)]
        filas_tabla = []
        for i in sorted(
            items,
            key=lambda i: (
                0 if isinstance(i["estado"], int) else 1,
                -(i["valor"] if isinstance(i["estado"], int) else 0),
                ["ni", "sd", "ne"].index(i["estado"]) if isinstance(i["estado"], str) else 0,
                i["nombre"],
            ),
        ):
            ok = isinstance(i["estado"], int)
            filas_tabla.append(
                [
                    i["nombre"] + (" (pequeño)" if i["pequeno"] else ""),
                    {"valor": formato(i["poblacion"], 0), "orden": i["poblacion"]}
                    if i["poblacion"] is not None
                    else "No consta",
                    i["tramo_nombre"] or "No consta",
                    {"valor": _texto_valor(i["valor"], ind), "orden": i["valor"]}
                    if ok
                    else (None if i["estado"] == "ne" else NOMBRES_ESTADO[i["estado"]]),
                    {"valor": formato(i["n"], 0), "orden": i["n"]}
                    if i["n"] is not None
                    else "No consta",
                    {"valor": str(i["estado"]), "orden": i["estado"]} if ok else "Sin clase",
                ]
            )
        plan_indicadores.append(
            {
                "clave": ind["clave"],
                "nombre": ind["nombre"],
                "unidad": ind.get("unidad", ""),
                "fuente": ind["fuente"],
                "fecha": ind["fecha"],
                "n_minimo": n_minimo,
                "n_nombre": n_nombre,
                "items": items,
                "presentes": presentes,
                "leyenda": _leyenda(cortes, decimales, nombres),
                "n_evaluables": len(evaluables),
                "total": len(items),
                "resumen": _descripcion(
                    {**ind, "decimales": decimales, "etiquetas_valor": etiquetas}, items, n_clases
                ),
                "anuncio": f"Indicador: {ind['nombre']}. "
                f"{formato(len(evaluables), 0)} de {formato(len(items), 0)} concejos evaluables.",
                "tabla": filas_tabla,
            }
        )
    return {
        "columnas": g["rejilla"][0],
        "filas": g["rejilla"][1],
        "caja": g["caja"],
        "atribucion": g["atribucion"],
        "atribucion_url": g["atribucion_url"],
        "nota_derivada": g["nota_derivada"],
        "tramos": tramos,
        "pequenos": len(pequenos),
        "indicadores": plan_indicadores,
    }
