"""Contraste WCAG de cada par de colores de los tokens."""

import pytest
from conftest import contraste

TEXTO = 4.5  # WCAG 1.4.3
GRAFICO = 3.0  # WCAG 1.4.11 (foco, bordes, gráficos)

PARES_TEXTO = [
    ("--tinta", "--papel"), ("--tinta", "--blanco"), ("--tinta-suave", "--papel"),
    ("--tinta-suave", "--blanco"), ("--tinta-suave", "--fila"), ("--tinta-suave", "--no-evaluable-fondo"),
    ("--acento", "--papel"), ("--blanco", "--acento"),
    ("--enlace", "--papel"), ("--enlace", "--blanco"), ("--enlace-visitado", "--papel"),
    ("--enlace-visitado", "--blanco"), ("--tinta", "--fila"),
    ("--aviso-texto", "--aviso-fondo"), ("--ia-texto", "--ia-fondo"),
    ("--ficticio-texto", "--ficticio-fondo"),
    ("--no-evaluable-texto", "--no-evaluable-fondo"), ("--no-evaluable-texto", "--blanco"),
    ("--estado-cumple", "--blanco"), ("--estado-parcial", "--blanco"),
    ("--estado-no-cumple", "--blanco"),
    ("--blanco", "--tinta"),  # texto del enlace "saltar al contenido"
]

PARES_GRAFICO = [
    ("--foco", "--papel"), ("--foco", "--blanco"), ("--foco", "--fila"),
    ("--foco-inverso", "--acento"),
    ("--aviso-borde", "--papel"), ("--aviso-borde", "--aviso-fondo"),
    ("--ia-borde", "--papel"), ("--ia-borde", "--ia-fondo"),
    ("--ficticio-borde", "--papel"), ("--ficticio-borde", "--ficticio-fondo"),
    ("--no-evaluable", "--blanco"), ("--no-evaluable", "--no-evaluable-fondo"),
    ("--tinta-suave", "--blanco"),
    *[(f"--serie-{n}", fondo) for n in range(1, 9) for fondo in ("--papel", "--blanco")],
    ("--sec-6", "--papel"), ("--sec-7", "--papel"),
]


@pytest.mark.parametrize(("fg", "bg"), PARES_TEXTO)
def test_texto_minimo_4_5(colores, fg, bg):
    assert contraste(colores[fg], colores[bg]) >= TEXTO, (fg, bg)


@pytest.mark.parametrize(("fg", "bg"), PARES_GRAFICO)
def test_no_texto_minimo_3(colores, fg, bg):
    assert contraste(colores[fg], colores[bg]) >= GRAFICO, (fg, bg)


def test_foco_corrige_el_naranja_antiguo(colores):
    assert contraste("#ff9800", colores["--blanco"]) < GRAFICO  # el defecto que detectó el informe
    assert contraste(colores["--foco"], colores["--papel"]) > 15


def test_valores_del_informe(colores):
    assert round(contraste(colores["--tinta"], colores["--papel"]), 1) == 16.4
    assert round(contraste(colores["--acento"], colores["--papel"]), 1) == 10.4
    assert round(contraste(colores["--enlace"], colores["--papel"]), 1) == 7.6


def test_paleta_pide_ocho_series(colores):
    assert [k for k in colores if k.startswith("--serie-")] == [f"--serie-{n}" for n in range(1, 9)]
