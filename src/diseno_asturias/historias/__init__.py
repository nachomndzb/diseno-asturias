"""Historias del Storybook: variantes de cada macro, definidas en YAML junto a las macros.

``python -m diseno_asturias.historias`` renderiza cada variante con Jinja a HTML estático y
genera los ``*.stories.js`` que lo importan. Las macros siguen siendo la única fuente de
verdad: Storybook solo muestra su salida con el CSS real del paquete.
"""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from jinja2 import Environment, FileSystemLoader

from .. import RAIZ, crear_entorno
from .ejemplos import EJEMPLOS
from .tokens import escribir_tokens

CARPETA_YAML = Path(__file__).resolve().parent
RAIZ_REPO = RAIZ.parents[1]
PLANTILLA_MACROS = RAIZ / "plantillas" / "macros.html"
SALIDA_POR_DEFECTO = RAIZ_REPO / "storybook"

_MACRO = re.compile(r"\{%-?\s*macro\s+(\w+)\((.*?)\)\s*-?%\}(.*?)\{%-?\s*endmacro", re.S)
_COMENTARIO = re.compile(r"\s*\{#-?(.*?)-?#\}", re.S)


@dataclass
class Variante:
    nombre: str
    descripcion: str
    argumentos: dict[str, Any]
    contenido: str | None = None
    envoltorio: str | None = None
    lang: str | None = None
    titulo: str | None = None
    sin_js: bool = False
    ancho: str | None = None


@dataclass
class Componente:
    nombre: str
    titulo: str
    descripcion: str
    variantes: list[Variante]
    pantalla_completa: bool = False
    uso: str = field(default="")


def macros_definidas() -> dict[str, dict[str, str]]:
    """Macros de ``macros.html``: nombre, firma y comentario de uso, leídos de la propia macro."""
    texto = PLANTILLA_MACROS.read_text(encoding="utf-8")
    macros = {}
    for nombre, firma, cuerpo in _MACRO.findall(texto):
        if nombre.startswith("_"):  # auxiliares internos: no son componentes
            continue
        comentario = _COMENTARIO.match(cuerpo)
        firma = " ".join(firma.split())
        macros[nombre] = {
            "firma": f"{nombre}({firma})",
            "comentario": " ".join(comentario.group(1).split()) if comentario else "",
        }
    return macros


def cargar_componentes() -> list[Componente]:
    componentes = []
    for ruta in sorted(CARPETA_YAML.glob("*.yaml")):
        datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
        variantes = [
            Variante(
                nombre=v["nombre"],
                descripcion=v.get("descripcion", ""),
                argumentos=v.get("argumentos", {}),
                contenido=v.get("contenido"),
                envoltorio=v.get("envoltorio"),
                lang=v.get("lang"),
                titulo=v.get("titulo"),
                sin_js=v.get("sin_js", False),
                ancho=v.get("ancho"),
            )
            for v in datos["variantes"]
        ]
        componentes.append(
            Componente(
                nombre=datos["componente"],
                titulo=datos["titulo"],
                descripcion=datos.get("descripcion", ""),
                variantes=variantes,
                pantalla_completa=datos.get("pantalla_completa", False),
            )
        )
    return componentes


def _expandir(valor: Any) -> Any:
    """Sustituye los marcadores ``@svg``, ``@filas`` y ``@ejemplo`` por su contenido."""
    if isinstance(valor, dict):
        if set(valor) == {"@svg"}:
            return (RAIZ / "graficos" / valor["@svg"]).read_text(encoding="utf-8")
        if set(valor) == {"@ejemplo"}:
            return EJEMPLOS[valor["@ejemplo"]]()
        if set(valor) == {"@filas"}:
            n = int(valor["@filas"])
            return [
                [
                    f"Concejo FICTICIO {i}",
                    {"valor": 100 - i % 100, "orden": 100 - i % 100},
                    None if i % 17 == 0 else {"valor": f"{1000 + i},50", "orden": 1000 + i + 0.5},
                ]
                for i in range(1, n + 1)
            ]
        return {k: _expandir(v) for k, v in valor.items()}
    if isinstance(valor, list):
        return [_expandir(v) for v in valor]
    return valor


def renderizar(componente: Componente, variante: Variante, entorno: Environment) -> str:
    """HTML de una variante, tal como lo pinta la macro."""
    argumentos = _expandir(variante.argumentos)
    cabecera = f'{{% from "macros.html" import {componente.nombre} %}}'
    if variante.contenido is not None:
        plantilla = (
            f"{cabecera}{{% call {componente.nombre}(**argumentos) %}}"
            "{{ contenido }}{% endcall %}"
        )
    else:
        plantilla = f"{cabecera}{{{{ {componente.nombre}(**argumentos) }}}}"
    html = entorno.from_string(plantilla).render(
        argumentos=argumentos, contenido=variante.contenido
    )
    if variante.envoltorio:
        html = f"<{variante.envoltorio}>{html}</{variante.envoltorio}>"
    if variante.lang:
        html = f'<div lang="{variante.lang}">{html}</div>'
    return html + "\n"


def _identificador(nombre: str) -> str:
    return "".join(parte.capitalize() for parte in re.split(r"[^0-9a-zA-Z]+", nombre) if parte)


def _etiqueta(nombre: str) -> str:
    texto = nombre.replace("_", " ")
    return texto[:1].upper() + texto[1:]


def _js(valor: str) -> str:
    import json

    return json.dumps(valor, ensure_ascii=False)


def _markdown_uso(componente: Componente, macros: dict[str, dict[str, str]]) -> str:
    macro = macros[componente.nombre]
    con_bloque = any(v.contenido is not None for v in componente.variantes)
    if con_bloque:
        llamada = "{% call " + macro["firma"] + " %}Texto{% endcall %}"
    else:
        llamada = "{{ " + macro["firma"] + " }}"
    partes = [componente.descripcion, "", "**Uso en Jinja**", "", "```jinja",
              f'{{% from "macros.html" import {componente.nombre} %}}', llamada, "```"]
    if macro["comentario"]:
        partes += ["", macro["comentario"]]
    return "\n".join(partes)


def generar_historias(salida: Path | str = SALIDA_POR_DEFECTO) -> list[Path]:
    """Escribe ``generado/<c>/<variante>.html`` y ``stories/*.stories.js`` en ``salida``."""
    salida = Path(salida)
    generado = salida / "generado"
    historias = salida / "stories"
    for carpeta in (generado, historias):
        if carpeta.exists():
            shutil.rmtree(carpeta)
        carpeta.mkdir(parents=True)
    entorno = crear_entorno(FileSystemLoader(RAIZ / "plantillas"))
    macros = macros_definidas()
    escritos = escribir_tokens(generado)
    for componente in cargar_componentes():
        carpeta = generado / componente.nombre
        carpeta.mkdir()
        importaciones, exportaciones = [], []
        for n, variante in enumerate(componente.variantes):
            (carpeta / f"{variante.nombre}.html").write_text(
                renderizar(componente, variante, entorno), encoding="utf-8"
            )
            importaciones.append(
                f"import v{n} from '../generado/{componente.nombre}/{variante.nombre}.html?raw';"
            )
            exportaciones.append(
                f"export const {_identificador(variante.nombre)} = {{\n"
                f"  name: {_js(variante.titulo or _etiqueta(variante.nombre))},\n"
                f"  render: () => v{n},\n"
                "  parameters: { docs: { description: { story: "
                f"{_js(variante.descripcion)} }} }}"
                + (", sinJs: true" if variante.sin_js else "")
                + (
                    ", globals: { viewport: { value: "
                    f"{_js(variante.ancho)}, isRotated: false }} }}"
                    if variante.ancho
                    else ""
                )
                + " },\n"
                "};"
            )
        parametros = [
            f"docs: {{ description: {{ component: {_js(_markdown_uso(componente, macros))} }} }}"
        ]
        if componente.pantalla_completa:
            parametros.append("layout: 'fullscreen'")
        ruta = historias / f"{_identificador(componente.nombre)}.stories.js"
        ruta.write_text(
            "// Generado por python -m diseno_asturias.historias. No se edita a mano.\n"
            + "\n".join(importaciones)
            + f"\n\nexport default {{\n  title: {_js('Componentes/' + componente.titulo)},\n"
            f"  parameters: {{ {', '.join(parametros)} }},\n}};\n\n"
            + "\n\n".join(exportaciones)
            + "\n",
            encoding="utf-8",
        )
        escritos.append(ruta)
    return escritos
