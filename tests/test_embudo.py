"""Gráfico de embudo: límites exactos de Poisson y binomial, posiciones, sobredispersión y macro."""

import math
import re

import pytest

from diseno_asturias.embudo import (
    NIVELES,
    Z,
    _z_de,
    cuantil_binomial,
    cuantil_poisson,
    limites,
    preparar,
    sobredispersion,
)
from diseno_asturias.historias.ejemplos import embudo_notas, embudo_reclamaciones

MACRO = (
    '{% from "macros.html" import embudo %}'
    '{{ embudo("e", "Título", "Descripción.", grupos, tipo, "u", "F", "2099-01-01", '
    "multiplicador=mult, eje_x=eje) }}"
)


def pintar(entorno, grupos, tipo="tasa", mult=10000, eje="log"):
    return entorno.from_string(MACRO).render(grupos=grupos, tipo=tipo, mult=mult, eje=eje)


def cdf_poisson(k, lam):
    """Función de distribución por recurrencia en logaritmos, independiente del código bajo prueba."""
    logaritmo, suma = -lam, 0.0
    for i in range(k + 1):
        suma += math.exp(logaritmo)
        logaritmo += math.log(lam / (i + 1))
    return suma


def cdf_binomial(k, n, p):
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


# --------------------------------------------------------------------------------- límites exactos


def test_cuantiles_de_poisson_conocidos():
    assert (cuantil_poisson(0.025, 10), cuantil_poisson(0.975, 10)) == (4, 17)
    assert (cuantil_poisson(0.001, 10), cuantil_poisson(0.999, 10)) == (2, 21)
    assert cuantil_poisson(0.025, 0.2) == 0  # con pocos casos esperados, el límite inferior es 0


def test_cuantiles_de_binomial_conocidos():
    assert (cuantil_binomial(0.025, 20, 0.5), cuantil_binomial(0.975, 20, 0.5)) == (6, 14)


@pytest.mark.parametrize("lam", [0.3, 1, 4, 10, 37, 150, 1200])
@pytest.mark.parametrize("p", [0.001, 0.025, 0.975, 0.999])
def test_el_cuantil_de_poisson_cumple_su_definicion(lam, p):
    k = cuantil_poisson(p, lam)
    assert cdf_poisson(k, lam) >= p - 1e-12
    assert k == 0 or cdf_poisson(k - 1, lam) < p


@pytest.mark.parametrize(("n", "pr"), [(5, 0.3), (20, 0.5), (30, 0.8), (12, 0.05)])
@pytest.mark.parametrize("p", [0.001, 0.025, 0.975, 0.999])
def test_el_cuantil_de_binomial_cumple_su_definicion(n, pr, p):
    k = cuantil_binomial(p, n, pr)
    assert cdf_binomial(k, n, pr) >= p - 1e-12
    assert k == 0 or cdf_binomial(k - 1, n, pr) < p


def test_los_valores_z_son_los_del_95_y_el_99_8():
    assert Z["95"] == pytest.approx(_z_de(0.975), abs=1e-5)
    assert Z["998"] == pytest.approx(_z_de(0.999), abs=1e-5)
    assert _z_de(0.5) == pytest.approx(0, abs=1e-9)
    assert NIVELES == {"95": 0.05, "998": 0.002}


@pytest.mark.parametrize("tipo", ["tasa", "proporcion"])
def test_los_limites_del_99_8_envuelven_a_los_del_95_y_se_estrechan_con_el_tamano(tipo):
    objetivo = 0.0006 if tipo == "tasa" else 0.55
    anterior = None
    for tamano in (30, 100, 400, 2000, 10000, 100000):
        lo95, hi95 = limites(tipo, tamano, objetivo, "95")
        lo998, hi998 = limites(tipo, tamano, objetivo, "998")
        assert lo998 <= lo95 <= hi95 <= hi998
        if tamano * objetivo >= 5:  # con pocos casos esperados el límite discreto puede quedar en 0
            assert lo95 <= objetivo <= hi95
        ancho = hi998 - lo998
        assert anterior is None or ancho <= anterior + 1e-12
        anterior = ancho


def test_limites_de_poisson_en_tasa():
    lo, hi = limites("tasa", 1000, 0.01, "95")  # media 10: cuantiles 4 y 17
    assert (lo, hi) == (4 / 1000, 17 / 1000)


def test_limites_de_binomial_en_proporcion_acotados_a_uno():
    lo, hi = limites("proporcion", 20, 0.5, "95")
    assert (lo, hi) == (6 / 20, 14 / 20)
    assert limites("proporcion", 10, 0.99, "998")[1] <= 1.0


def test_tipo_desconocido_da_error():
    with pytest.raises(ValueError):
        limites("media", 10, 0.5, "95")
    with pytest.raises(ValueError):
        preparar([], "media")


# --------------------------------------------------------------------------------- sobredispersión


def test_sin_sobredispersion_phi_es_uno():
    plan = preparar(embudo_reclamaciones(), "tasa", 10000)
    assert plan["grupos"][0]["phi"] == 1.0


def test_con_sobredispersion_los_limites_se_ensanchan():
    """Datos mucho más dispersos que Poisson: φ sale mayor que 1 y los límites crecen."""
    puntos = [{"nombre": f"C{k}", "tamano": 10000, "sucesos": 10 + (k % 2) * 40} for k in range(40)]
    phi = sobredispersion("tasa", [{**p} for p in puntos], 0.0025)
    assert phi > 3
    con = preparar([{"nombre": None, "puntos": puntos}], "tasa", 10000)["grupos"][0]
    sin = preparar([{"nombre": None, "puntos": puntos}], "tasa", 10000,
                   sobredispersion_=False)["grupos"][0]
    assert con["phi"] > 1 and sin["phi"] == 1.0
    assert sin["fuera_95"] > con["fuera_95"]  # con φ ya no se marcan como atípicos
    assert "factor φ" in con["descripcion"]
    assert limites("tasa", 10000, 0.0025, "95", phi=con["phi"])[1] > limites("tasa", 10000, 0.0025, "95")[1]


# --------------------------------------------------------------------------------- el plan y la posición


def test_la_posicion_de_cada_punto_sale_de_sus_limites_exactos():
    grupo = preparar(embudo_reclamaciones(), "tasa", 10000)["grupos"][0]
    meta = grupo["objetivo"]
    for p in grupo["puntos"]:
        lo95, hi95 = limites("tasa", p["tamano"], meta, "95")
        lo998, hi998 = limites("tasa", p["tamano"], meta, "998")
        t = p["sucesos"] / p["tamano"]
        esperado = ("sup998" if t > hi998 else "inf998" if t < lo998 else "sup95" if t > hi95
                    else "inf95" if t < lo95 else "dentro")
        assert p["pos"] == esperado
        # un suceso de Poisson fuera del 99,8 % ocurre con probabilidad menor que 0,1 % por cola
        if p["pos"] == "sup998":
            assert 1 - cdf_poisson(p["sucesos"] - 1, meta * p["tamano"]) <= 0.001 + 1e-9


def test_el_objetivo_es_el_cociente_de_las_sumas():
    grupo = preparar(embudo_reclamaciones(), "tasa", 10000)["grupos"][0]
    ev = [p for p in embudo_reclamaciones()[0]["puntos"] if p["sucesos"] is not None]
    assert grupo["objetivo"] == pytest.approx(sum(p["sucesos"] for p in ev) / sum(p["tamano"] for p in ev))
    fijo = preparar(embudo_reclamaciones(), "tasa", 10000, objetivo=0.001)["grupos"][0]
    assert fijo["objetivo"] == 0.001


def test_x_de_y_evaluables():
    plan = preparar(embudo_reclamaciones(), "tasa", 10000)
    assert (plan["evaluables"], plan["total"]) == (75, 78)
    assert plan["texto_evaluables"] == "75 de 78 evaluables"
    notas = preparar(embudo_notas(), "proporcion", 100, "lineal")
    assert [g["texto_evaluables"] for g in notas["grupos"]] == [
        "36 de 39 evaluables", "19 de 20 evaluables", "14 de 15 evaluables", "4 de 4 evaluables"]
    assert notas["total"] == 78


def test_ningun_evaluable_no_dibuja_nada():
    vacio = [{"nombre": None, "puntos": [{"nombre": "A", "tamano": 100, "sucesos": None},
                                         {"nombre": "B", "tamano": 0, "sucesos": 3}]}]
    plan = preparar(vacio, "tasa", 10000)
    g = plan["grupos"][0]
    assert g["curvas"] is None and g["puntos"] == [] and plan["texto_evaluables"] == "0 de 2 evaluables"
    assert "Ningún concejo de los 2 es evaluable" in g["descripcion"]
    assert all(fila[2:] == [None] * 6 for fila in plan["tabla"])


def test_las_curvas_se_calculan_en_python_y_quedan_dentro_del_marco():
    g = preparar(embudo_reclamaciones(), "tasa", 10000)["grupos"][0]
    for nivel in NIVELES:
        for lado in ("inf", "sup"):
            curva = g["curvas"][nivel][lado]
            assert len(curva) == 61
            assert all(g["x0"] - 0.1 <= x <= g["x1"] + 0.1 and g["y0"] - 0.1 <= y <= g["y1"] + 0.1
                       for x, y in curva)
    # el límite del 99,8 % superior queda por encima del del 95 % (menor y = más arriba)
    assert all(a[1] <= b[1] for a, b in zip(g["curvas"]["998"]["sup"], g["curvas"]["95"]["sup"],
                                            strict=True))


# --------------------------------------------------------------------------------- el macro


def test_macro_reclamaciones_tiene_imagen_descripcion_leyenda_y_tabla(entorno):
    grupos = embudo_reclamaciones()
    h = pintar(entorno, grupos)
    assert "75 de 78 evaluables." in h
    assert h.count('role="img"') == 1 and 'aria-labelledby="e-titulo e-g1-descripcion"' in h
    assert h.count("<polyline") == 4 and "embudo__objetivo" in h
    assert h.count("<tr>") == 79  # 78 concejos y la cabecera
    assert "Límites del 95 %" in h and "Límites del 99,8 %" in h and "Posición" in h
    assert 'class="leyenda embudo__leyenda"' in h
    # un punto por concejo evaluable
    assert len(re.findall(r'<(?:circle|rect|path) class="embudo__punto', h)) == 75 + 0
    assert "Concejo FICTICIO 7" in h and "No evaluable" in h  # los sin dato están en la tabla


def test_las_posiciones_se_distinguen_por_forma_y_por_texto_no_solo_por_color(entorno):
    h = pintar(entorno, embudo_reclamaciones())
    grupo = preparar(embudo_reclamaciones(), "tasa", 10000)["grupos"][0]
    assert h.count('<circle class="embudo__punto"') == sum(p["pos"] == "dentro" for p in grupo["puntos"])
    assert h.count("embudo__punto--95") == grupo["fuera_95"] - grupo["fuera_998"] + 1  # +1: la leyenda
    assert h.count("embudo__punto--998") == grupo["fuera_998"] + 1
    for texto in ("Dentro de los límites", "Por encima del límite del 99,8 %"):
        assert texto in h
    assert re.search(r"\.embudo__limite--95 \{[^}]*stroke-dasharray", open_css())  # y rayas distintas


def open_css():
    from diseno_asturias import RAIZ

    return (RAIZ / "css" / "componentes.css").read_text(encoding="utf-8")


def test_macro_nota_por_tramo_un_grafico_por_tramo(entorno):
    h = pintar(entorno, embudo_notas(), "proporcion", 100, "lineal")
    assert h.count('role="img"') == 4 and h.count("<polyline") == 16
    for nombre in ("Menos de 2.000 habitantes", "De 2.000 a 10.000", "Más de 50.000"):
        assert nombre in h
    assert "36 de 39 evaluables" in h and "73 de 78 evaluables." in h
    assert "Tramo de población" in h  # la columna de la tabla


def test_el_grafico_se_desplaza_en_horizontal_en_pantallas_estrechas(entorno):
    h = pintar(entorno, embudo_reclamaciones())
    assert 'role="region"' in h and 'tabindex="0"' in h and "se desplaza en horizontal" in h
    assert re.search(r"\.embudo__lienzo svg \{[^}]*min-width: 440px", open_css())


def test_sin_rayas_ni_guiones_espaciados_en_el_embudo(entorno):
    h = pintar(entorno, embudo_reclamaciones())
    texto = re.sub(r"<[^>]+>", " ", h)
    assert "—" not in texto and "–" not in texto and " - " not in texto
