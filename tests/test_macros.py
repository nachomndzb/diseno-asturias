"""Las macros dan HTML válido con los atributos de accesibilidad."""

import re

import html5lib
import pytest

from diseno_asturias import copiar_activos, demo


def analizar(html: str):
    """Análisis estricto: cualquier error de sintaxis HTML falla."""
    return html5lib.HTMLParser(strict=True, namespaceHTMLElements=False).parse(html)


@pytest.fixture(scope="module")
def pagina(entorno):
    return entorno.get_template("demo.html").render(**demo.contexto())


@pytest.fixture(scope="module")
def arbol(pagina):
    return analizar(pagina)


def macro(entorno, plantilla: str) -> str:
    """Renderiza un fragmento y lo envuelve en un documento mínimo válido."""
    cuerpo = entorno.from_string(
        '{% from "macros.html" import cabecera, pie, aviso, aviso_provisional, etiqueta_ia,'
        " procedencia, cifra, tabla, ficha_concejo, grafico %}" + plantilla
    ).render(**demo.contexto())
    html = f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>t</title></head><body>{cuerpo}</body></html>'
    analizar(html)
    return cuerpo


def test_pagina_completa_html_valido(arbol):
    assert arbol.get("lang") == "es"


def test_ids_unicos_y_referencias_aria_existen(arbol):
    ids = [e.get("id") for e in arbol.iter() if e.get("id")]
    assert len(ids) == len(set(ids))
    for e in arbol.iter():
        for campo in ("aria-labelledby", "aria-describedby"):
            for ref in (e.get(campo) or "").split():
                assert ref in ids, (campo, ref)


def test_cabecera(entorno):
    html = macro(entorno, '{{ cabecera("Marca", enlaces=enlaces, idiomas=idiomas) }}')
    assert '<nav aria-label="Principal">' in html
    assert '<nav class="idiomas" aria-label="Idioma">' in html
    assert 'lang="ast" hreflang="ast"' in html
    assert "Proyecto independiente" in html


def test_cabecera_no_imita_una_web_oficial(entorno):
    html = macro(entorno, '{{ cabecera("Transparencia Concejos", enlaces=enlaces) }}')
    assert not re.search(r"Principado|Gobierno de|escudo|<img", html, re.I)


def test_pie_con_aviso_de_independencia(entorno):
    html = macro(entorno, '{{ pie("2099", "2099-01-15") }}')
    assert "Proyecto independiente. No es una web del Principado de Asturias" in html
    assert "<footer" in html and 'datetime="2099-01-15"' in html


@pytest.mark.parametrize(("tipo", "rol", "texto"), [
    ("provisional", "status", "Datos provisionales."),
    ("ia", "status", "Resumen generado con IA."),
    ("ficticio", "alert", "DATOS FICTICIOS."),
])
def test_avisos(entorno, tipo, rol, texto):
    html = macro(entorno, '{% call aviso("' + tipo + '") %}Texto.{% endcall %}')
    assert f'role="{rol}"' in html and texto in html
    assert 'aria-hidden="true"' in html  # el icono es decorativo; el significado va en texto


def test_etiqueta_ia(entorno):
    html = macro(entorno, '{{ etiqueta_ia("una persona") }}')
    assert "Resumen generado con IA" in html and "Revisado por una persona" in html


def test_procedencia_y_cifra(entorno):
    html = macro(entorno, '{{ cifra("c1", "Etiqueta", "10", "euros", fuente) }}')
    assert "<dl" in html and "<dt>Publicador</dt>" in html and 'id="c1"' in html
    assert '<a href="#c1">' in html  # ancla de la cifra
    assert "<details>" in html


def test_tabla_accesible(entorno):
    html = macro(entorno, '{{ tabla("t1", "Título", columnas, filas_tabla, ordenable=True) }}')
    assert 'role="region"' in html and 'aria-labelledby="t1-titulo"' in html
    assert 'tabindex="0"' in html
    assert '<caption id="t1-titulo">' in html
    assert html.count('scope="col"') == 3
    assert html.count('scope="row"') == 8
    assert html.count("No evaluable") == 2  # None no se pinta como cero
    assert 'class="ordenable"' in html and 'data-orden="92"' in html
    assert re.search(r'<th scope="col" class="num">Puntuación', html)


def test_ficha_de_concejo(entorno):
    html = macro(entorno, '{{ ficha_concejo("Nombre", "99999", "2099", "Tramo", areas, ficticio=True) }}')
    assert "<article" in html and "<h1" in html and "<h2" in html
    for estado in ("Cumple", "Cumple en parte", "No cumple", "No aplica", "No evaluable"):
        assert f"</svg>{estado}</span>" in html  # icono y texto, nunca solo color
    assert 'id="ind-demo-1"' in html and "FICTICIO" in html


def test_ficha_nivel_de_encabezado(entorno):
    html = macro(entorno, '{{ ficha_concejo("N", "1", "2099", "T", areas, nivel=2) }}')
    assert "<h2" in html and "<h3" in html and "<h1" not in html


def test_grafico_con_figcaption_descripcion_y_tabla(entorno):
    html = macro(
        entorno,
        '{{ grafico("g1", "Título", "Descripción.", svg, "Fuente", "2099-01-15", columnas_grafico, filas_grafico) }}',
    )
    assert "<figure" in html and "<figcaption>" in html and "Fuente: Fuente" in html
    assert 'role="img" aria-labelledby="g1-titulo g1-descripcion"' in html
    assert "<svg" in html and "viewBox" in html
    assert "<summary>Ver los datos en una tabla</summary>" in html
    assert html.count("<tr>") == 9  # cabecera + 8 filas: los mismos datos que el SVG


def test_autoescape(entorno):
    html = macro(entorno, '{% call aviso("ia") %}{{ "<script>x</script>" }}{% endcall %}')
    assert "<script>" not in html


def test_copiar_activos(tmp_path):
    salida = copiar_activos(tmp_path)
    assert (salida / "css" / "tokens.css").is_file()
    assert (salida / "fuentes" / "source-sans-3-latin-400-normal.woff2").is_file()
    assert (salida / "js" / "ordenar.js").is_file()
    (salida / "css" / "viejo.css").write_text("x")
    copiar_activos(tmp_path)  # idempotente y retira lo que sobra
    assert not (salida / "css" / "viejo.css").exists()


def test_demo_generada_marca_todo_como_ficticio(tmp_path):
    pagina = demo.generar(tmp_path)
    texto = pagina.read_text(encoding="utf-8")
    assert texto.count("FICTICI") > 20
    assert (tmp_path / "diseno" / "css" / "componentes.css").is_file()
    assert "http://" not in texto.replace("http://www.w3.org", "")


def test_tema_echarts_coincide_con_los_tokens(colores):
    import json

    from diseno_asturias import TEMA_ECHARTS

    tema = json.loads(TEMA_ECHARTS.read_text(encoding="utf-8"))
    assert tema["color"] == [colores[f"--serie-{n}"] for n in range(1, 9)]
    assert "Source Sans 3" in tema["textStyle"]["fontFamily"]
