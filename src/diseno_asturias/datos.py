"""Ayudas para preparar datos de los macros ``mapa_coloreado`` y ``buscador_concejo``."""

from __future__ import annotations

from .concejos import CONCEJOS, identificador


def cortes_por_quintiles(valores: list[float | None], tramos: int = 5) -> list[float]:
    """Límites entre tramos con el mismo número de concejos (los ``None`` no cuentan).

    Devuelve ``tramos - 1`` cortes, de menor a mayor, para pasarlos a ``mapa_coloreado``.
    """
    ordenados = sorted(v for v in valores if v is not None)
    if len(ordenados) < tramos:
        raise ValueError("hacen falta al menos tantos valores como tramos")
    return [round(ordenados[len(ordenados) * k // tramos], 1) for k in range(1, tramos)]


def lista_concejos(plantilla_url: str) -> list[dict[str, str]]:
    """Los 78 concejos como ``{"nombre", "url"}``. ``plantilla_url`` lleva ``{id}``.

    Ejemplo: ``lista_concejos("/concejos/{id}/")`` da ``/concejos/cangas-de-onis/``.
    """
    return [{"nombre": n, "url": plantilla_url.format(id=identificador(n))} for n in CONCEJOS]
