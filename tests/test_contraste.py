"""Contraste WCAG de cada par de colores de los tokens."""

import pytest
from conftest import contraste

from diseno_asturias.contraste import GRAFICO, PARES_GRAFICO, PARES_TEXTO, TEXTO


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
