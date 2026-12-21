"""Página de tokens del Storybook, generada desde ``tokens.css``.

Las cifras de contraste salen de ``diseno_asturias.contraste``, la misma función que usan las
pruebas, y se exportan también a JSON para que se puedan cotejar.
"""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

from ..contraste import (
    GRAFICO,
    PARES_GRAFICO,
    PARES_TEXTO,
    TEXTO,
    contraste,
    leer_tokens,
    leer_tokens_no_color,
)


def datos_tokens() -> dict:
    colores = leer_tokens()
    pares = [
        {"fg": fg, "bg": bg, "ratio": round(contraste(colores[fg], colores[bg]), 2),
         "minimo": minimo, "tipo": tipo}
        for tipo, minimo, lista in (
            ("texto", TEXTO, PARES_TEXTO),
            ("no_texto", GRAFICO, PARES_GRAFICO),
        )
        for fg, bg in lista
    ]
    return {"colores": colores, "pares": pares, "otros": leer_tokens_no_color()}


def _num(valor: float) -> str:
    return f"{valor:.2f}".replace(".", ",")


def _fila_color(nombre: str, hexa: str) -> str:
    return (
        f"<tr><th scope=\"row\"><code>{nombre}</code></th><td><code>{hexa}</code></td>"
        f"<td><span style={{{{display:'inline-block',width:'4rem',height:'1.5rem',"
        f"background:'{hexa}',border:'1px solid #767676'}}}} role=\"img\" "
        f"aria-label=\"Muestra de {nombre}\"></span></td></tr>"
    )


def _fila_par(par: dict, colores: dict) -> str:
    ok = par["ratio"] >= par["minimo"]
    return (
        f"<tr><th scope=\"row\"><code>{par['fg']}</code> sobre <code>{par['bg']}</code></th>"
        f"<td><span style={{{{display:'inline-block',padding:'0.1rem 0.6rem',"
        f"color:'{colores[par['fg']]}',background:'{colores[par['bg']]}',"
        f"border:'1px solid #767676'}}}}>Aa</span></td>"
        f"<td className=\"num\">{_num(par['ratio'])}:1</td>"
        f"<td className=\"num\">{_num(par['minimo'])}:1</td>"
        f"<td>{'Cumple' if ok else 'No cumple'}</td></tr>"
    )


def _tabla(titulo: str, cabeceras: list[str], filas: list[str]) -> str:
    cab = "".join(f"<th scope=\"col\">{escape(c)}</th>" for c in cabeceras)
    return (
        f"<table>\n<caption>{escape(titulo)}</caption>\n<thead><tr>{cab}</tr></thead>\n"
        "<tbody>\n" + "\n".join(filas) + "\n</tbody>\n</table>\n"
    )


def mdx_tokens() -> str:
    datos = datos_tokens()
    colores = datos["colores"]
    otros = datos["otros"]
    escala = [k for k in otros if k.startswith("--t") and k[3:].lstrip("-").isdigit()]
    espacios = [k for k in otros if k.startswith("--e-")]
    partes = [
        "{/* Generado por python -m diseno_asturias.historias. No se edita a mano. */}",
        "import { Meta } from '@storybook/addon-docs/blocks';",
        "",
        '<Meta title="Sistema/Tokens" />',
        "",
        "# Tokens",
        "",
        "Los tokens están en `css/tokens.css` y el diseño no los redefine. Esta página se genera "
        "desde ese fichero. Las cifras de contraste las calcula la misma función que usan las "
        "pruebas de Python (`diseno_asturias.contraste`), así que coinciden con `pytest` por "
        f"construcción. Mínimos WCAG 2.2: texto {_num(TEXTO)}:1; foco, bordes y gráficos "
        f"{_num(GRAFICO)}:1.",
        "",
        "## Color",
        "",
        _tabla("Colores", ["Token", "Valor", "Muestra"],
               [_fila_color(k, v) for k, v in colores.items()]),
        "## Contraste del texto",
        "",
        _tabla("Pares de texto", ["Par", "Muestra", "Contraste", "Mínimo", "Resultado"],
               [_fila_par(p, colores) for p in datos["pares"] if p["tipo"] == "texto"]),
        "## Contraste de foco, bordes y gráficos",
        "",
        _tabla("Pares no textuales", ["Par", "Muestra", "Contraste", "Mínimo", "Resultado"],
               [_fila_par(p, colores) for p in datos["pares"] if p["tipo"] == "no_texto"]),
        "## Escala tipográfica",
        "",
        _tabla(
            "Tamaños",
            ["Token", "Valor", "Muestra"],
            [
                f"<tr><th scope=\"row\"><code>{k}</code></th><td><code>{otros[k]}</code></td>"
                f"<td><span style={{{{fontSize:'var({k})'}}}}>Transparencia municipal</span>"
                "</td></tr>"
                for k in escala
            ],
        ),
        "Familias: `--fuente-texto` (Source Sans 3), `--fuente-titulo` (Source Serif 4) y "
        "`--fuente-mono`.",
        "",
        "## Espaciado",
        "",
        _tabla(
            "Escala de espaciado",
            ["Token", "Valor", "Muestra"],
            [
                f"<tr><th scope=\"row\"><code>{k}</code></th><td><code>{otros[k]}</code></td>"
                f"<td><span style={{{{display:'inline-block',height:'0.75rem',"
                f"width:'var({k})',background:'#0b3d6e'}}}} role=\"img\" "
                f"aria-label=\"Barra de {otros[k]}\"></span></td></tr>"
                for k in espacios
            ],
        ),
        "## Forma y tamaños de objetivo",
        "",
        f"`--radio`: `{otros.get('--radio', '')}`. "
        f"`--objetivo-min`: `{otros.get('--objetivo-min', '')}` "
        "(tamaño mínimo de un objetivo táctil).",
        "",
    ]
    return "\n".join(partes)


def escribir_tokens(generado: Path) -> list[Path]:
    (generado / "docs").mkdir(parents=True, exist_ok=True)
    ruta_json = generado / "tokens.json"
    ruta_json.write_text(
        json.dumps(datos_tokens(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    ruta_mdx = generado / "docs" / "tokens.mdx"
    ruta_mdx.write_text(mdx_tokens(), encoding="utf-8")
    return [ruta_json, ruta_mdx]
