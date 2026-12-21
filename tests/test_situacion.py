"""Macro mapa_situacion: miniatura con los 78 contornos reales, trazados reutilizados y peso por página."""

import re

import pytest

from diseno_asturias.geometria import cargar, situacion_texto

ATRIBUCION = "Obra derivada de BDLJE Continua CC-BY 4.0 ign.es"


def pagina(entorno, *llamadas):
    cuerpo = "".join(llamadas)
    return entorno.from_string('{% from "macros.html" import mapa_situacion %}' + cuerpo).render()


def una(entorno, **kw):
    argumentos = ", ".join(f"{k}={v!r}" for k, v in kw.items())
    return pagina(entorno, '{{ mapa_situacion("s", "33036"' + (", " + argumentos if argumentos else "") + ") }}")


def test_los_78_trazados_salen_una_sola_vez_en_un_symbol(entorno):
    h = una(entorno)
    assert h.count("<symbol") == 1 and 'id="situacion-concejos"' in h
    ids = re.findall(r'<path id="situacion-(\d{5})"', h)
    assert sorted(ids) == sorted(cargar("real")["concejos"]) and len(ids) == 78


def test_varias_miniaturas_reutilizan_los_trazados_con_use(entorno):
    """En una página con tres miniaturas los 78 trazados no se repiten: hay 78 paths, no 234."""
    h = pagina(
        entorno,
        '{{ mapa_situacion("a", "33036") }}',
        '{{ mapa_situacion("b", "33044", incluir_trazados=False) }}',
        '{{ mapa_situacion("c", "33001", incluir_trazados=False) }}',
    )
    assert len(re.findall(r"<path ", h)) == 78
    assert h.count("<symbol") == 1
    usos = re.findall(r'<use href="#([\w-]+)"', h)
    assert len(usos) == 6  # el fondo y el concejo resaltado de cada miniatura
    assert usos.count("situacion-concejos") == 3
    ids = set(re.findall(r'id="([\w-]+)"', h))
    assert set(usos) <= ids  # todo use apunta a algo que existe
    assert len(re.findall(r'id="([\w-]+)"', h)) == len(ids)  # ni un id repetido


def test_la_miniatura_pesa_menos_de_60_kb_por_pagina(entorno):
    una_sola = una(entorno)
    assert len(una_sola.encode()) < 60_000
    tres = pagina(
        entorno,
        '{{ mapa_situacion("a", "33036") }}',
        '{{ mapa_situacion("b", "33044", incluir_trazados=False) }}',
        '{{ mapa_situacion("c", "33001", incluir_trazados=False) }}',
    )
    assert len(tres.encode()) < 60_000
    # cada miniatura de más cuesta unos centenares de bytes, no los 41 KB de los trazados
    extra = len(tres.encode()) - len(una_sola.encode())
    assert extra < 3_000, extra


def test_la_miniatura_es_una_imagen_con_texto_alternativo_propio(entorno):
    h = una(entorno)
    etiqueta = re.search(r'<svg viewBox="[^"]*" role="img" aria-label="([^"]+)"', h).group(1)
    assert etiqueta.startswith("Situación de Llanes en el oriente de Asturias. Limita con ")
    assert "Cabrales" in etiqueta and "Ribadesella" in etiqueta
    propio = una(entorno, alt="Situación de ejemplo en el centro.")
    assert 'aria-label="Situación de ejemplo en el centro."' in propio


def test_la_atribucion_del_ign_sale_a_pie(entorno):
    h = una(entorno)
    visible = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).replace(" .", ".")
    assert ATRIBUCION in visible and 'href="https://www.ign.es/"' in h
    assert h.rindex("</svg>") < h.index("Obra derivada de")


def test_el_concejo_resaltado_lleva_otra_senal_que_el_color(entorno):
    h = una(entorno)
    assert 'class="situacion__resalte"' in h and 'href="#situacion-33036"' in h
    assert 'class="situacion__anillo"' in h  # anillo discontinuo alrededor del concejo
    assert "Llanes, en el oriente de Asturias" in h  # y un pie de texto


def test_sin_role_img_envolviendo_enlaces_ni_valores(entorno):
    h = una(entorno)
    assert "<a href=\"#" not in h and "valor" not in h.lower()  # no lleva datos, solo geografía real


@pytest.mark.parametrize(
    ("codigo", "zona"),
    [("33001", "el occidente"), ("33044", "el centro"), ("33036", "el oriente"),
     ("33055", "el oriente"), ("33011", "el occidente"), ("33012", "el oriente")],
)
def test_zona_de_asturias_segun_el_centroide(codigo, zona):
    assert situacion_texto(codigo)["zona"] == f"{zona} de Asturias"


def test_vecinos_simetricos_y_codigo_desconocido():
    for a, b in cargar("real")["vecinos"][:30]:
        na, nb = cargar("real")["concejos"][a]["nombre"], cargar("real")["concejos"][b]["nombre"]
        assert nb in situacion_texto(a)["vecinos"] and na in situacion_texto(b)["vecinos"]
    with pytest.raises(ValueError):
        situacion_texto("99999")
