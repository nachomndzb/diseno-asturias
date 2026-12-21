"""Sistema de diseño común de la cartera de transparencia de Asturias.

CSS plano con tokens, fuentes autoalojadas, macros Jinja y un tema común de ECharts.
Uso mínimo desde un generador de sitios estático::

    from diseno_asturias import copiar_activos, crear_entorno

    entorno = crear_entorno(FileSystemLoader("plantillas"))
    copiar_activos("docs")  # deja css/, fuentes/ y js/ en docs/diseno/
"""

from __future__ import annotations

import shutil
from pathlib import Path

from jinja2 import BaseLoader, ChoiceLoader, Environment, PackageLoader, select_autoescape

from . import embudo as _embudo
from . import teselas as _teselas
from .geometria import cargar as cargar_geometria
from .geometria import situacion_texto

__version__ = "0.3.0"

RAIZ = Path(__file__).resolve().parent
CARPETAS_ACTIVOS = ("css", "fuentes", "js")
TEMA_ECHARTS = RAIZ / "graficos" / "tema.json"


def cargador() -> PackageLoader:
    """Cargador Jinja con ``base.html`` y ``macros.html``; añádelo como segundo cargador."""
    return PackageLoader("diseno_asturias", "plantillas")


def crear_entorno(*cargadores: BaseLoader) -> Environment:
    """Entorno Jinja con autoescape que busca primero en tus cargadores y luego en el diseño."""
    entorno = Environment(
        loader=ChoiceLoader([*cargadores, cargador()]),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=False,
    )
    entorno.globals["geometria_concejos"] = cargar_geometria  # para mapa_coloreado
    entorno.globals["preparar_teselas"] = _teselas.preparar  # para mapa_teselas
    entorno.globals["preparar_embudo"] = _embudo.preparar  # para embudo
    entorno.globals["situacion_texto"] = situacion_texto  # para mapa_situacion
    return entorno


def copiar_activos(destino: str | Path, subcarpeta: str = "diseno") -> Path:
    """Copia css/, fuentes/ y js/ a ``destino/subcarpeta`` y devuelve esa ruta.

    Sustituye por completo esas tres carpetas, de modo que un fichero retirado del diseño
    no se queda en la salida. No toca nada más de ``destino``. Todo se sirve desde el
    propio sitio: sin CDN.
    """
    salida = Path(destino) / subcarpeta
    for carpeta in CARPETAS_ACTIVOS:
        objetivo = salida / carpeta
        if objetivo.exists():
            shutil.rmtree(objetivo)
        shutil.copytree(RAIZ / carpeta, objetivo, ignore=shutil.ignore_patterns("__pycache__"))
    return salida
