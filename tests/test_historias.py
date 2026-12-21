"""Cada macro tiene historia y cada variante se renderiza a HTML válido."""

import re

import html5lib
import pytest

from diseno_asturias import RAIZ, crear_entorno
from diseno_asturias.historias import (
    CARPETA_YAML,
    cargar_componentes,
    generar_historias,
    macros_definidas,
    renderizar,
)

COMPONENTES = cargar_componentes()
VARIANTES = [(c, v) for c in COMPONENTES for v in c.variantes]
V0_1_0 = {
    "icono", "cabecera", "aviso", "aviso_provisional", "etiqueta_ia", "procedencia",
    "cifra", "tabla", "estado", "ficha_concejo", "grafico", "pie",
}


def _variante(componente: str, nombre: str):
    for c, v in VARIANTES:
        if c.nombre == componente and v.nombre == nombre:
            return c, v
    pytest.fail(f"falta la variante {componente}/{nombre}")


def test_cada_macro_tiene_historia():
    sin_historia = set(macros_definidas()) - {c.nombre for c in COMPONENTES}
    assert not sin_historia, f"macros sin historia en historias/*.yaml: {sorted(sin_historia)}"


def test_cada_yaml_corresponde_a_una_macro():
    assert {c.nombre for c in COMPONENTES} <= set(macros_definidas())


def test_estan_los_12_componentes_de_v0_1_0():
    assert V0_1_0 <= {c.nombre for c in COMPONENTES}


def test_nombre_de_fichero_igual_al_componente():
    for ruta in CARPETA_YAML.glob("*.yaml"):
        assert ruta.stem in {c.nombre for c in COMPONENTES}


def test_nombres_de_variante_unicos():
    for c in COMPONENTES:
        nombres = [v.nombre for v in c.variantes]
        assert len(nombres) == len(set(nombres)), c.nombre


@pytest.mark.parametrize("componente", COMPONENTES, ids=lambda c: c.nombre)
def test_variantes_descritas(componente):
    assert componente.descripcion
    assert componente.variantes
    for v in componente.variantes:
        assert v.descripcion, (componente.nombre, v.nombre)


@pytest.mark.parametrize(("componente", "variante"), VARIANTES, ids=lambda x: getattr(x, "nombre", x))
def test_variante_se_renderiza_a_html_valido(componente, variante):
    html = renderizar(componente, variante, crear_entorno())
    assert html.strip()
    documento = (
        '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>t</title></head>'
        f"<body>{html}</body></html>"
    )
    html5lib.HTMLParser(strict=True, namespaceHTMLElements=False).parse(documento)


def test_solo_datos_ficticios():
    exentos = {"icono", "estado", "mapa_situacion"}  # sin datos: glifo, palabra del sistema o geografía real
    for ruta in CARPETA_YAML.glob("*.yaml"):
        if ruta.stem not in exentos:
            assert "FICTICI" in ruta.read_text(encoding="utf-8"), ruta.name
    texto = "".join(p.read_text(encoding="utf-8") for p in CARPETA_YAML.glob("*.yaml"))
    assert "http://" not in texto
    assert all(d.endswith(".invalid") for d in re.findall(r"https://([\w.-]+)", texto))


def test_variantes_limite():
    _, tabla_vacia = _variante("tabla", "vacia")
    assert tabla_vacia.argumentos["filas"] == []
    c, doscientas = _variante("tabla", "doscientas_filas")
    html = renderizar(c, doscientas, crear_entorno())
    assert html.count("<tr>") == 201  # 200 filas y la de cabecera
    c, largo = _variante("tabla", "nombre_largo")
    assert "San Martín de los Montes" in renderizar(c, largo, crear_entorno())
    c, negativa = _variante("cifra", "negativa")
    assert "−3.482,10" in renderizar(c, negativa, crear_entorno())
    c, no_ev = _variante("cifra", "no_evaluable")
    assert "No evaluable" in renderizar(c, no_ev, crear_entorno())
    c, nulo = _variante("tabla", "con_no_evaluable")
    assert 'class="no-evaluable num"' in renderizar(c, nulo, crear_entorno())
    c, ast = _variante("tabla", "asturiano")
    html = renderizar(c, ast, crear_entorno())
    assert 'lang="ast"' in html
    assert all(ch in html for ch in "ḷḥḶ")
    _variante("ficha_concejo", "nombre_largo")


def test_generar_historias(tmp_path):
    generar_historias(tmp_path)
    for c in COMPONENTES:
        for v in c.variantes:
            assert (tmp_path / "generado" / c.nombre / f"{v.nombre}.html").is_file()
    assert len(list((tmp_path / "stories").glob("*.stories.js"))) == len(COMPONENTES)
    historia = (tmp_path / "stories" / "Tabla.stories.js").read_text(encoding="utf-8")
    assert "../generado/tabla/vacia.html?raw" in historia


def test_el_html_generado_sale_de_la_macro(tmp_path):
    """Storybook no tiene HTML propio: lo generado es la salida de la macro."""
    generar_historias(tmp_path)
    estado = (tmp_path / "generado" / "estado" / "cumple.html").read_text(encoding="utf-8")
    assert 'class="estado estado--cumple"' in estado
    assert "storybook" not in (RAIZ / "plantillas" / "macros.html").read_text(encoding="utf-8")


def test_tokens_json_coincide_con_pytest(tmp_path):
    """La página de tokens usa la misma función de contraste que las pruebas."""
    import json

    from conftest import contraste

    from diseno_asturias.contraste import PARES_GRAFICO, PARES_TEXTO, leer_tokens

    generar_historias(tmp_path)
    datos = json.loads((tmp_path / "generado" / "tokens.json").read_text(encoding="utf-8"))
    colores = leer_tokens()
    assert datos["colores"] == colores
    assert len(datos["pares"]) == len(PARES_TEXTO) + len(PARES_GRAFICO)
    for par in datos["pares"]:
        assert par["ratio"] == round(contraste(colores[par["fg"]], colores[par["bg"]]), 2)
        assert par["ratio"] >= par["minimo"], par
    mdx = (tmp_path / "generado" / "docs" / "tokens.mdx").read_text(encoding="utf-8")
    tinta_papel = f"{contraste(colores['--tinta'], colores['--papel']):.2f}".replace(".", ",")
    assert f"{tinta_papel}:1" in mdx  # 16,4 en el informe


def test_fondos_del_storybook_son_los_tokens(colores):
    preview = (RAIZ.parents[1] / "storybook" / ".storybook" / "preview.js").read_text()
    assert colores["--papel"] in preview
    assert colores["--blanco"] in preview
