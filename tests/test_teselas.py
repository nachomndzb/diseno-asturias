"""Macro mapa_teselas: una tesela por concejo, estados distintos, sin JS legible, contraste y peso del script."""

import gzip
import re

import pytest

from diseno_asturias import RAIZ
from diseno_asturias.contraste import contraste, leer_tokens
from diseno_asturias.geometria import cargar
from diseno_asturias.historias.ejemplos import (
    teselas_concejos,
    teselas_indicadores,
)
from diseno_asturias.teselas import clase_de, estado_de, formato, preparar

CSS = (RAIZ / "css" / "componentes.css").read_text(encoding="utf-8")
JS = (RAIZ / "js" / "mapa_teselas.js").read_text(encoding="utf-8")
MACRO = (
    '{% from "macros.html" import mapa_teselas %}'
    '{{ mapa_teselas("m", "Título", "Descripción.", concejos, indicadores, umbral_pequeno=umbral, '
    "estado_en_hash=hash) }}"
)


def pintar(entorno, concejos=None, indicadores=None, umbral=1000, hash=False):
    return entorno.from_string(MACRO).render(
        concejos=concejos if concejos is not None else teselas_concejos(),
        indicadores=indicadores if indicadores is not None else teselas_indicadores(),
        umbral=umbral,
        hash=hash,
    )


def figuras(html):
    return re.findall(r'<figure class="mapa-teselas__indicador".*?</figure>', html, re.S)


def teselas(figura):
    return re.findall(r"<a class=\"tesela[^>]*>", figura)


def atributo(etiqueta, nombre):
    return re.search(rf'{nombre}="([^"]*)"', etiqueta).group(1)


def texto(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


# --------------------------------------------------------------------------------- clases y estados


def test_clase_de_cuenta_los_cortes_alcanzados():
    cortes = [20, 40, 60, 80]
    assert [clase_de(v, cortes) for v in (0, 19.9, 20, 59.9, 60, 80, 100)] == [1, 1, 2, 3, 4, 5, 5]


def test_estado_de_distingue_clase_sin_dato_insuficiente_y_no_evaluable():
    c = [1, 2, 3, 4]
    assert estado_de({"valor": 2.5}, c, None) == 3
    assert estado_de({"valor": 2.5, "n": 40}, c, 5) == 3
    assert estado_de({"valor": 2.5, "n": 4}, c, 5) == "ni"  # existe, pero n por debajo del mínimo
    assert estado_de({"valor": None}, c, 5) == "sd"
    assert estado_de(None, c, 5) == "sd"
    assert estado_de({"valor": 9, "estado": "no_evaluable"}, c, 5) == "ne"
    assert estado_de({"estado": "no_remitido"}, c, 5) == "sd"
    # el cero es un valor, no un dato que falta
    assert estado_de({"valor": 0.0, "n": 50}, c, 5) == 1
    with pytest.raises(ValueError):
        estado_de({"estado": "raro"}, c, 5)


def test_formato_con_coma_decimal_y_punto_de_millares():
    assert formato(1234.5, 1) == "1.234,5" and formato(0.04, 2) == "0,04" and formato(78, 0) == "78"


# --------------------------------------------------------------------------------- el macro


def test_una_tesela_enlace_por_concejo_con_nombre_accesible_y_sin_role_img(entorno):
    html = pintar(entorno)
    assert 'role="img"' not in html  # ocultaría los enlaces a los lectores de pantalla
    figs = figuras(html)
    assert len(figs) == 5
    nombres = {c["nombre"] for c in cargar("teselas")["concejos"].values()}
    for fig in figs:
        t = teselas(fig)
        assert len(t) == 78
        etiquetas = [atributo(e, "aria-label") for e in t]
        assert all(re.search(r'href="#ficha-[a-z-]+"', e) for e in t)
        assert {et.split(":")[0] for et in etiquetas} == nombres
        assert all(": " in et for et in etiquetas)


def test_el_nombre_accesible_dice_el_valor_la_clase_el_tramo_y_el_estado(entorno):
    html = pintar(entorno)
    fig = figuras(html)[0]
    etiquetas = [atributo(e, "aria-label") for e in teselas(fig)]
    con_clase = [e for e in etiquetas if re.search(r", clase [1-5]", e)]
    assert con_clase and all("puntos de 100" in e and "tramo de población" in e for e in con_clase)
    assert any("no evaluable n/e" in e for e in etiquetas)
    reclamaciones = figuras(html)[1]
    assert any("n = " in atributo(e, "aria-label") for e in teselas(reclamaciones))


def test_orden_de_lectura_de_oeste_a_este_y_de_norte_a_sur(entorno):
    g = cargar("teselas")["concejos"]
    for fig in figuras(pintar(entorno)):
        celdas = [(g[atributo(e, "data-ine")]["celda"][1], g[atributo(e, "data-ine")]["celda"][0])
                  for e in teselas(fig)]
        assert celdas == sorted(celdas) and len(set(celdas)) == 78
        for e in teselas(fig):
            col, fila = int(atributo(e, "data-col")), int(atributo(e, "data-fila"))
            assert [col, fila] == g[atributo(e, "data-ine")]["celda"]
        estilos = re.findall(r'<li style="grid-column: (\d+); grid-row: (\d+)">', fig)
        assert len(estilos) == 78 and len(set(estilos)) == 78


def test_cada_tesela_mide_al_menos_24_px_css():
    lado = float(re.search(r"\.teselas \{[^}]*--lado: (\d+)px", CSS).group(1))
    assert lado >= 24
    assert "grid-template-columns: repeat(var(--columnas), minmax(var(--lado), 1fr))" in CSS
    assert re.search(r"\.teselas li \{ aspect-ratio: 1;", CSS)  # cuadradas: el alto sigue al ancho
    assert not re.search(r"\.tesela \{[^}]*(?<!-)(?:width|height): \d+px", CSS)


def test_cuatro_estados_distintos_de_las_clases_con_texto_y_otra_senal(entorno):
    html = pintar(entorno)
    figs = figuras(html)
    estados = {"tesela--sd": "s/d", "tesela--ne": "n/e"}
    for clase, siglas in estados.items():
        assert any(clase in e and f">{siglas}<" in fig for fig in figs for e in teselas(fig))
    insuficiente = pintar(entorno, teselas_concejos("n_insuficiente"),
                          teselas_indicadores(5, "n_insuficiente"))
    assert any("tesela--ni" in e for e in teselas(figuras(insuficiente)[1]))
    assert "n/i" in insuficiente
    # una señal que no es el color: el rayado de los insuficientes, el texto de cada estado y el borde
    assert re.search(r"\.tesela--ni[^{]*\{[^}]*repeating-linear-gradient", CSS)
    assert re.search(r"\.tesela\.pequeno \{ border: 2px dashed", CSS)
    # el texto nunca es el de una clase
    for fig in figs:
        for e in teselas(fig):
            if "clase--" not in e:
                assert re.search(r"tesela--(sd|ne|ni)", e)
    # y la leyenda los explica con palabras
    assert "Sin dato: no remitido" in html and "No evaluable: la metodología" in html
    assert "Datos insuficientes: n por debajo de 5 reclamaciones" in insuficiente


def test_un_dato_con_n_insuficiente_no_se_pinta_como_clase(entorno):
    html = pintar(entorno, teselas_concejos("n_insuficiente"), teselas_indicadores(5, "n_insuficiente"))
    fig = figuras(html)[1]
    ni = [e for e in teselas(fig) if "tesela--ni" in e]
    assert len(ni) > 40
    assert all("clase--" not in e for e in ni)
    assert re.search(r"(\d+) de 78 concejos son evaluables", fig)
    assert "tienen datos insuficientes (n por debajo de 5)" in texto(fig)


def test_todos_sin_dato_sigue_siendo_navegable_y_lo_dice(entorno):
    html = pintar(entorno, teselas_concejos("sin_dato"), teselas_indicadores(5, "sin_dato"))
    for fig in figuras(html):
        assert len(teselas(fig)) == 78 and all("tesela--sd" in e for e in teselas(fig))
        assert "Ningún concejo de los 78 es evaluable" in fig
        assert "<table" in fig


def test_maximo_de_cinco_indicadores(entorno):
    seis = teselas_indicadores(5) + [{**teselas_indicadores(1)[0], "clave": "otro"}]
    with pytest.raises(ValueError, match="de 1 a 5 indicadores"):
        pintar(entorno, indicadores=seis)
    with pytest.raises(ValueError):
        pintar(entorno, indicadores=[])
    assert len(figuras(pintar(entorno, indicadores=teselas_indicadores(5)))) == 5


def test_sin_javascript_se_ve_y_se_navega_todo(entorno):
    """Sin JS: un mapa por indicador, apilados, cada uno con leyenda, descripción y tabla; nada oculto salvo los controles."""
    html = pintar(entorno)
    figs = figuras(html)
    assert len(figs) == 5
    for fig in figs:
        assert " hidden" not in fig.split(">")[0]  # ninguna figura oculta
        assert 'class="leyenda"' in fig and "<table" in fig and "<details" in fig
        assert 'class="grafico__descripcion"' in fig
        assert "Saltar el mapa e ir a la tabla" in fig
        assert re.search(r'href="#m-\w+-datos"', fig) and re.search(r'id="m-\w+-datos"', fig)
        assert "Obra derivada de BDLJE Continua CC-BY 4.0" in texto(fig)
    # los controles solo salen con JavaScript
    assert re.search(r'<div class="mapa-teselas__controles" data-controles hidden>', html)
    assert 'data-solo-js hidden' in html
    # el aviso en vivo existe desde el principio (una región aria-live vacía)
    assert re.search(r'role="status" aria-live="polite" aria-atomic="true" data-vivo>', html)


def test_la_atribucion_del_ign_sale_a_pie_de_cada_mapa(entorno):
    for fig in figuras(pintar(entorno)):
        assert fig.index("</ul>") < fig.index("Obra derivada de") < fig.index('class="leyenda"')


def test_descripcion_generada_cuenta_clases_y_extremos():
    plan = preparar(teselas_concejos(), teselas_indicadores(), 1000)
    for ind in plan["indicadores"]:
        desc = ind["resumen"]
        evaluables = [i for i in ind["items"] if isinstance(i["estado"], int)]
        assert f"{len(evaluables)} de 78 concejos son evaluables" in desc
        cuenta = {}
        for i in evaluables:
            cuenta[i["estado"]] = cuenta.get(i["estado"], 0) + 1
        maximo = max(cuenta.values())
        mayoria = sorted(c for c, n in cuenta.items() if n == maximo)
        if len(mayoria) == 1:
            assert f"La clase con más concejos es la {mayoria[0]}, con {maximo}" in desc
        else:
            assert "empatan con" in desc and f"{maximo} concejos cada una" in desc
        if ind["clave"] != "cuentas":  # el sí o no no tiene extremos que contar
            valores = sorted(i["valor"] for i in evaluables)
            assert "El valor más alto es" in desc and "el más bajo" in desc
            alto = next(i["nombre"] for i in evaluables if i["valor"] == valores[-1])
            bajo = next(i["nombre"] for i in evaluables if i["valor"] == valores[0])
            assert alto in desc and bajo in desc
        for estado, frase in (("sd", "no tienen dato"), ("ni", "datos insuficientes"),
                              ("ne", "no son evaluables")):
            if any(i["estado"] == estado for i in ind["items"]):
                assert frase in desc, (ind["clave"], estado)


def test_descripcion_con_empate_de_clases():
    c = [{"codigo_ine": k, "poblacion": 5000, "tramo": "T", "url": "#", "datos": {"a": {"valor": v}}}
         for k, v in zip(("33001", "33002", "33003", "33004"), (1, 1, 5, 5), strict=True)]
    ind = {"clave": "a", "nombre": "A", "unidad": "u", "cortes": [3], "decimales": 0,
           "fuente": "F", "fecha": "2099-01-01"}
    desc = preparar(c, [ind])["indicadores"][0]["resumen"]
    assert "Las clases 1 y 2 empatan con 2 concejos cada una" in desc


def test_resalte_por_tramo_de_poblacion_opciones_y_atributos(entorno):
    html = pintar(entorno)
    opciones = re.findall(r'<option value="(t\d)">([^<]+)</option>', html)
    assert [n for _, n in opciones] == [
        "Menos de 2.000 habitantes", "De 2.000 a 10.000 habitantes",
        "De 10.000 a 50.000 habitantes", "Más de 50.000 habitantes"]
    claves = {k for k, _ in opciones}
    for e in teselas(figuras(html)[0]):
        assert atributo(e, "data-tramo") in claves
    assert "mismo tramo de población" in html


def test_aviso_de_concejos_pequenos_solo_con_umbral(entorno):
    con = pintar(entorno, umbral=1000)
    sin = pintar(entorno, umbral=None)
    assert "Concejos pequeños." in con and "Borde discontinuo: concejo pequeño" in con
    assert 'tesela clase clase--' in con and " pequeno" in con
    assert "Concejos pequeños." not in sin and " pequeno" not in sin


def test_estado_en_el_hash_solo_si_se_pide(entorno):
    assert " data-hash" in pintar(entorno, hash=True)
    assert " data-hash" not in pintar(entorno, hash=False)


def test_un_solo_indicador_no_lleva_selector(entorno):
    html = pintar(entorno, indicadores=teselas_indicadores(1))
    assert "data-selector" not in html and len(figuras(html)) == 1


def test_clase_para_el_valor_y_tramo_solo_para_la_poblacion(entorno):
    html = pintar(entorno)
    sin_datos = re.sub(r'data-tramo="[^"]*"', "", html)
    for m in re.finditer(r"[Tt]ramos?\b", texto(sin_datos)):
        assert texto(sin_datos)[m.end():m.end() + 14].startswith(" de población"), m.start()
    assert "Clase 1:" in html and "clase--1" in html


def test_la_tabla_alternativa_tiene_los_78_concejos_por_indicador(entorno):
    for fig in figuras(pintar(entorno)):
        assert fig.count("<tr>") == 79  # 78 filas y la de cabecera
        cabecera = re.findall(r'<th scope="col"[^>]*>(.*?)(?:<span|</th>)', fig)
        assert cabecera == ["Concejo", "Población", "Tramo de población", "Valor", "n", "Clase"]


def test_sin_rayas_ni_guiones_espaciados(entorno):
    html = pintar(entorno)
    comentarios = "\n".join(linea for linea in JS.splitlines() if linea.lstrip().startswith("//"))
    for malo in ("—", "–", " - "):
        assert malo not in texto(html), malo
        assert malo not in comentarios, malo


# --------------------------------------------------------------------------------- contraste real


def _regla(selector):
    """Declaraciones de la regla cuyo selector es exactamente ``selector``."""
    return re.search(r"(?m)^" + re.escape(selector) + r"\s*\{([^}]*)\}", CSS).group(1)


def _color(variable):
    return leer_tokens()[variable]


def test_contraste_del_css_real_texto_4_5_y_bordes_3():
    tokens = leer_tokens()
    for n in range(1, 6):
        regla = _regla(f".clase--{n}, .tramo--{n}")
        fondo = re.search(r"--c: var\((--[\w-]+)\)", regla).group(1)
        tinta = re.search(r"--tc: var\((--[\w-]+)\)", regla)
        tinta = tinta.group(1) if tinta else "--tinta"
        assert contraste(tokens[tinta], tokens[fondo]) >= 4.5, (n, tinta, fondo)
        # borde discontinuo del concejo pequeño contra su propio relleno
        borde = "--blanco" if n >= 4 else "--tinta"
        assert contraste(tokens[borde], tokens[fondo]) >= 3, (n, borde, fondo)
        # el contorno de cada tesela contra el papel y el blanco que la rodean
        assert contraste(tokens["--tinta-suave"], tokens["--papel"]) >= 3
    assert "border: 1px solid var(--tinta-suave)" in _regla(".tesela")  # el borde de las teselas
    assert "border-color: var(--blanco)" in _regla(".tesela.clase--4.pequeno, .tesela.clase--5.pequeno")
    # estados: texto 4,5 y bordes 3
    assert contraste(tokens["--tinta-suave"], tokens["--blanco"]) >= 4.5  # s/d
    assert contraste(tokens["--no-evaluable-texto"], tokens["--no-evaluable-fondo"]) >= 4.5  # n/e
    assert contraste(tokens["--tinta"], tokens["--blanco"]) >= 4.5  # n/i sobre su caja blanca
    assert contraste(tokens["--no-evaluable"], tokens["--papel"]) >= 3  # borde de s/d, n/e y n/i
    assert contraste(tokens["--no-evaluable"], tokens["--blanco"]) >= 3  # rayas de n/i
    # anillo del tramo y foco
    assert contraste(tokens["--tinta"], tokens["--blanco"]) >= 3
    assert contraste(tokens["--foco"], tokens["--papel"]) >= 3


def test_el_css_usa_estos_pares_y_no_otros_en_los_estados():
    assert re.search(r"\.tesela--sd[^{]*\{ --c: var\(--blanco\); --tc: var\(--tinta-suave\)", CSS)
    assert re.search(r"\.tesela--ne[^{]*\{ --c: var\(--no-evaluable-fondo\); --tc: var\(--no-evaluable-texto\)", CSS)
    assert re.search(r"\.tesela--ni \.tesela__txt \{ background: var\(--blanco\); color: var\(--tinta\)", CSS)


# --------------------------------------------------------------------------------- el script


def test_el_script_pesa_menos_de_6_kb_comprimido():
    comprimido = len(gzip.compress(JS.encode(), 9))
    assert comprimido < 6 * 1024, comprimido


def test_el_script_no_toca_la_red_ni_usa_dependencias():
    assert not re.search(r"https?:|fetch\(|XMLHttpRequest|\bimport\b|require\(", JS)
    for gancho in ("data-hash", "replaceState", "hashchange", "ArrowRight", "Escape", "aria-label"):
        assert gancho in JS, gancho


def test_el_script_esta_en_el_paquete_y_en_la_demostracion():
    assert (RAIZ / "js" / "mapa_teselas.js").is_file()
    demo = (RAIZ.parents[1] / "docs" / "demo" / "diseno" / "js" / "mapa_teselas.js")
    assert demo.is_file() and demo.read_text(encoding="utf-8") == JS
