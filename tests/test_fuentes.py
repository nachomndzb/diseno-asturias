"""Las fuentes cubren el asturiano y llevan su licencia."""

import pytest
from fontTools.ttLib import TTFont

from diseno_asturias import RAIZ

FUENTES = RAIZ / "fuentes"
ASTURIANO = "ñÑḷḥḶḤ"


@pytest.mark.parametrize("familia", ["source-sans-3", "source-serif-4"])
@pytest.mark.parametrize("peso", [400, 700])
def test_cubren_asturiano(familia, peso):
    cmap = {}
    for sub in ("latin", "latin-ext"):
        cmap.update(TTFont(FUENTES / f"{familia}-{sub}-{peso}-normal.woff2").getBestCmap())
    faltan = [c for c in ASTURIANO if ord(c) not in cmap]
    assert not faltan, faltan


def test_licencias_ofl():
    for nombre in ("OFL-source-sans-3.txt", "OFL-source-serif-4.txt"):
        texto = (FUENTES / nombre).read_text(encoding="utf-8")
        assert "SIL Open Font License, Version 1.1" in texto
