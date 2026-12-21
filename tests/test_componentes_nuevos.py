"""Componentes de It-3: tabla filtrable, buscador, mapa, puntos, línea temporal, resumen y datos."""

import re

import pytest

from diseno_asturias import RAIZ
from diseno_asturias.concejos import CONCEJOS, identificador
from diseno_asturias.datos import cortes_por_quintiles, lista_concejos
from diseno_asturias.historias import cargar_componentes, renderizar

NUEVOS = {
    "tabla_filtrable", "buscador_concejo", "mapa_coloreado", "puntos_por_tramo",
    "linea_temporal", "resumen_claro", "datos_descarga",
}
COMPONENTES = {c.nombre: c for c in cargar_componentes()}


def html(entorno, componente, variante):
    c = COMPONENTES[componente]
    v = next(v for v in c.variantes if v.nombre == variante)
    return renderizar(c, v, entorno)


def test_estan_los_siete_componentes_con_variantes_limite():
    assert NUEVOS <= set(COMPONENTES)
    for nombre in NUEVOS:
        assert len(COMPONENTES[nombre].variantes) >= 4, nombre


def test_hay_78_concejos_unicos():
    assert len(CONCEJOS) == len(set(CONCEJOS)) == 78
    assert identificador("Cangas de Onís") == "cangas-de-onis"
    assert lista_concejos("/c/{id}/")[0] == {"nombre": "Allande", "url": "/c/allande/"}


def test_tabla_filtrable_sin_js_muestra_todo(entorno):
    h = html(entorno, "tabla_filtrable", "paginada")
    assert h.count("<tr>") == 301
    assert "<tr hidden" not in h
    assert re.search(r'<fieldset class="filtrable__filtros" hidden>', h)  # solo aparece con JS
    assert 'role="status" aria-live="polite"' in h
    assert h.count('data-tipo="select"') == 3 and 'data-tipo="desde"' in h
    assert 'data-por-pagina="25"' in h


def test_buscador_tiene_los_78_enlaces_y_opciones(entorno):
    h = html(entorno, "buscador_concejo", "los_78")
    assert h.count("<option ") == 78 and h.count("<li><a ") == 78
    assert 'list="buscador-78-opciones"' in h and "<label" in h


def test_mapa_clases_leyenda_y_aviso(entorno):
    h = html(entorno, "mapa_coloreado", "completo")
    assert h.count('<g role="listitem" class="clase ') == 78
    for t in range(1, 6):
        assert f"clase--{t}" in h
    assert "n/e" in h and "Concejos pequeños." in h and 'class="leyenda"' in h
    assert "FICTICIOS" in h and "Obra derivada de BDLJE Continua" in h
    assert "Concejos pequeños." not in html(entorno, "mapa_coloreado", "sin_aviso")
    # la tabla alternativa va de mayor a menor y deja los "No evaluable" al final
    valores = [float(v.replace(",", ".")) for v in re.findall(r'<td class="num" data-orden="[\d.]+">([\d,]+)</td>\s*<td class="num">\d</td>', h)]
    assert valores == sorted(valores, reverse=True) and len(valores) == 75
    assert h.count("No evaluable") >= 3


def test_cortes_por_quintiles():
    cortes = cortes_por_quintiles([float(n) for n in range(100)] + [None])
    assert cortes == [20.0, 40.0, 60.0, 80.0]
    with pytest.raises(ValueError):
        cortes_por_quintiles([1.0, 2.0])


def test_puntos_x_de_y_empates_y_vacios(entorno):
    h = html(entorno, "puntos_por_tramo", "completo")
    assert re.search(r"\d+ de 14 evaluables", h) and "de 4 evaluables" in h
    assert 'role="img"' in h and "Mediana" in h
    empate = html(entorno, "puntos_por_tramo", "todos_empatan")
    assert "12 de 12 evaluables" in empate and empate.count('class="puntos__punto"') == 12
    assert empate.count("bottom: 0.3rem") == 1  # el resto se apila encima
    vacio = html(entorno, "puntos_por_tramo", "sin_evaluables")
    assert "0 de 14 evaluables" in vacio and 'class="puntos__punto"' not in vacio


def test_linea_temporal_es_una_lista_ordenada(entorno):
    h = html(entorno, "linea_temporal", "agenda")
    assert "<ol " in h and h.count("<li>") == 5 and h.count("<time datetime=") == 5
    assert h.count("Fuente:") == 5
    assert "Fuente no indicada" in html(entorno, "linea_temporal", "sin_fuente")


def test_resumen_claro(entorno):
    h = html(entorno, "resumen_claro", "con_ia")
    for texto in ("Qué muestra", "Cifra clave", "Actualizado", "Fuente", "Resumen generado con IA"):
        assert texto in h
    assert "Resumen generado con IA" not in html(entorno, "resumen_claro", "basico")


def test_datos_descarga_h11(entorno):
    h = html(entorno, "datos_descarga", "completo")
    for texto in ("Descargar en CSV", "Descargar en JSON", "Actualizado", "Responsable",
                  "Licencia", "Diccionario de datos"):
        assert texto in h
    assert "JSON" not in html(entorno, "datos_descarga", "solo_csv")


def test_js_nuevos_bajo_5_kb_comprimido():
    import gzip

    for nombre in ("tabla_filtrable.js", "buscador_concejo.js", "ordenar.js"):
        datos = (RAIZ / "js" / nombre).read_bytes()
        assert len(gzip.compress(datos, 9)) < 5 * 1024, nombre
