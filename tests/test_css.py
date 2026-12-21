"""Sin URLs externas, recursos que existen y presupuesto de peso."""

import gzip
import re

from conftest import tokens


def _css(ruta_css):
    return sorted(ruta_css.glob("*.css"))


def test_sin_urls_externas(ruta_css):
    for f in _css(ruta_css):
        texto = f.read_text(encoding="utf-8")
        assert not re.search(r"https?:|//\w", texto.replace("/*", "").replace("*/", "")), f.name
        assert "@import" not in texto, f.name


def test_todo_url_apunta_a_un_fichero_local(ruta_css):
    encontrados = 0
    for f in _css(ruta_css):
        for ruta in re.findall(r"url\(([^)]+)\)", f.read_text(encoding="utf-8")):
            ruta = ruta.strip("'\"")
            assert not ruta.startswith(("http", "//", "data:")), ruta
            assert (f.parent / ruta).resolve().is_file(), ruta
            encontrados += 1
    assert encontrados == 8


def test_fuentes_con_display_swap(ruta_css):
    texto = (ruta_css / "fuentes.css").read_text(encoding="utf-8")
    assert texto.count("@font-face") == texto.count("font-display:swap") == 8


def test_peso_css_bajo_presupuesto(ruta_css):
    css = "".join(f.read_text(encoding="utf-8") for f in _css(ruta_css) if f.name != "fuentes.css")
    css += (ruta_css / "fuentes.css").read_text(encoding="utf-8")
    assert len(gzip.compress(css.encode(), 9)) < 12 * 1024


def test_tokens_usados_existen(ruta_css):
    definidos = set(re.findall(r"(--[\w-]+)\s*:", (ruta_css / "tokens.css").read_text()))
    for f in _css(ruta_css):
        for usado in re.findall(r"var\((--[\w-]+)", f.read_text(encoding="utf-8")):
            assert usado in definidos, (f.name, usado)
    assert tokens()
