from pathlib import Path

import pytest

from diseno_asturias import RAIZ, crear_entorno
from diseno_asturias.contraste import contraste, leer_tokens, luminancia  # noqa: F401

tokens = leer_tokens

CSS = RAIZ / "css"


@pytest.fixture(scope="session")
def colores() -> dict[str, str]:
    return leer_tokens()


@pytest.fixture(scope="session")
def entorno():
    return crear_entorno()


@pytest.fixture(scope="session")
def ruta_css() -> Path:
    return CSS
