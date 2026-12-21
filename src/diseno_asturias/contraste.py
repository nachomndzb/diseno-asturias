"""Contraste WCAG 2.2 de los tokens de color: una sola fuente para las pruebas y para el Storybook.

``tests/test_contraste.py`` exige los mínimos; la página de tokens del Storybook muestra las
mismas cifras, calculadas por estas mismas funciones.
"""

from __future__ import annotations

import re
from pathlib import Path

from . import RAIZ

CSS = RAIZ / "css"


def leer_tokens(ruta: Path | None = None) -> dict[str, str]:
    """Colores hexadecimales de ``tokens.css``, por nombre de variable."""
    texto = (ruta or CSS / "tokens.css").read_text(encoding="utf-8")
    return dict(re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{6})\s*;", texto))


def leer_tokens_no_color(ruta: Path | None = None) -> dict[str, str]:
    """Resto de variables (tipografía, espaciado, forma), por nombre."""
    texto = (ruta or CSS / "tokens.css").read_text(encoding="utf-8")
    pares = re.findall(r"(--[\w-]+):\s*([^;]+);", texto)
    hexa = re.compile(r"#[0-9a-fA-F]{6}")
    return {k: " ".join(v.split()) for k, v in pares if not hexa.fullmatch(v.strip())}


def luminancia(hexa: str) -> float:
    canales = [int(hexa.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contraste(a: str, b: str) -> float:
    mayor, menor = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (mayor + 0.05) / (menor + 0.05)


TEXTO = 4.5  # WCAG 1.4.3
GRAFICO = 3.0  # WCAG 1.4.11 (foco, bordes, gráficos)

PARES_TEXTO = [
    ("--tinta", "--papel"), ("--tinta", "--blanco"), ("--tinta-suave", "--papel"),
    ("--tinta-suave", "--blanco"), ("--tinta-suave", "--fila"),
    ("--tinta-suave", "--no-evaluable-fondo"),
    ("--acento", "--papel"), ("--blanco", "--acento"),
    ("--enlace", "--papel"), ("--enlace", "--blanco"), ("--enlace-visitado", "--papel"),
    ("--enlace-visitado", "--blanco"), ("--tinta", "--fila"),
    ("--aviso-texto", "--aviso-fondo"), ("--ia-texto", "--ia-fondo"),
    ("--ficticio-texto", "--ficticio-fondo"),
    ("--no-evaluable-texto", "--no-evaluable-fondo"), ("--no-evaluable-texto", "--blanco"),
    ("--estado-cumple", "--blanco"), ("--estado-parcial", "--blanco"),
    ("--estado-no-cumple", "--blanco"),
    ("--blanco", "--tinta"),  # texto del enlace "saltar al contenido"
    # Número del tramo en cada concejo del mapa (tinta sobre claros, blanco sobre oscuros)
    ("--tinta", "--sec-1"), ("--tinta", "--sec-3"), ("--tinta", "--sec-4"),
    ("--blanco", "--sec-5"), ("--blanco", "--sec-7"),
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
    ("--serie-1", "--fila"),  # puntos del diagrama sobre las bandas
]
