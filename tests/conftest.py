import re
from pathlib import Path

import pytest

from diseno_asturias import RAIZ, crear_entorno

CSS = RAIZ / "css"


def tokens() -> dict[str, str]:
    texto = (CSS / "tokens.css").read_text(encoding="utf-8")
    return dict(re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{6})\s*;", texto))


@pytest.fixture(scope="session")
def colores() -> dict[str, str]:
    return tokens()


@pytest.fixture(scope="session")
def entorno():
    return crear_entorno()


def luminancia(hexa: str) -> float:
    canales = [int(hexa.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contraste(a: str, b: str) -> float:
    mayor, menor = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (mayor + 0.05) / (menor + 0.05)


@pytest.fixture(scope="session")
def ruta_css() -> Path:
    return CSS
