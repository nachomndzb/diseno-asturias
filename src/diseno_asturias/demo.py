"""Página de demostración con todos los componentes y datos FICTICIOS.

    python -m diseno_asturias.demo [carpeta_de_salida]

Sin argumentos escribe en ``docs/demo``. Todos los datos son inventados.
"""

from __future__ import annotations

import sys
from pathlib import Path

from . import RAIZ, copiar_activos, crear_entorno
from .historias import ejemplos

FUENTE = {
    "publicador": "Organismo FICTICIO de ejemplo",
    "documento": "Memoria FICTICIA 2099",
    "fecha": "2099-01-15",
    "pagina": "12",
    "huella": "sha256:0000ficticio0000",
    "descarga": "https://ejemplo.invalid/memoria-ficticia.pdf",
}

COLUMNAS = [
    {"texto": "Concejo FICTICIO"},
    {"texto": "Puntuación", "num": True, "unidad": "puntos de 100"},
    {"texto": "Presupuesto por habitante", "num": True, "unidad": "euros"},
]
NOMBRES = [f"Concejo FICTICIO {n}" for n in range(1, 9)]
PUNTOS = [92, 81, 74, 66, 58, 47, 35, 21]
EUROS = [1210.5, 980.0, None, 1105.25, 890.4, None, 760.0, 702.8]


def _formato(n: float) -> str:
    return f"{n:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def contexto() -> dict:
    filas_tabla = [
        [
            nombre,
            {"valor": p, "orden": p},
            None if e is None else {"valor": _formato(e), "orden": e},
        ]
        for nombre, p, e in zip(NOMBRES, PUNTOS, EUROS, strict=True)
    ]
    filas_grafico = [[n, p] for n, p in zip(NOMBRES, PUNTOS, strict=True)]
    svg = (RAIZ / "graficos" / "ejemplo_barras.svg").read_text(encoding="utf-8")
    return {
        "ruta_diseno": "diseno",
        "idioma": "es",
        "enlaces": [
            {"url": "#avisos", "texto": "Avisos"},
            {"url": "#cifra", "texto": "Cifra"},
            {"url": "#tabla", "texto": "Tabla"},
            {"url": "#ficha", "texto": "Ficha"},
            {"url": "#grafico", "texto": "Gráfico"},
            {"url": "#navegacion", "texto": "Navegación"},
            {"url": "#mapa", "texto": "Mapa"},
            {"url": "#teselas", "texto": "Teselas"},
        ],
        "idiomas": [
            {"codigo": "es", "nombre": "Castellano", "url": "#"},
            {"codigo": "ast", "nombre": "Asturianu", "url": "#asturianu"},
        ],
        "fuente": FUENTE,
        "columnas": COLUMNAS,
        "filas_tabla": filas_tabla,
        "columnas_grafico": COLUMNAS[:2],
        "filas_grafico": filas_grafico,
        "svg": svg,
        "subvenciones": ejemplos.subvenciones(60),
        "columnas_subvenciones": [
            {"texto": "Subvención"},
            {"texto": "Año", "filtro": "select", "inverso": True},
            {"texto": "Entidad", "filtro": "select"},
            {"texto": "Materia", "filtro": "select"},
            {"texto": "Importe", "num": True, "unidad": "euros", "filtro": "rango"},
        ],
        "concejos_buscador": ejemplos.concejos_buscador(),
        "mapa_concejos": ejemplos.mapa_concejos(),
        "mapa_cortes": ejemplos.mapa_cortes(),
        "puntos_tramos": ejemplos.puntos_tramos(),
        "teselas_concejos": ejemplos.teselas_concejos(),
        "teselas_indicadores": ejemplos.teselas_indicadores(),
        "embudo_reclamaciones": ejemplos.embudo_reclamaciones(),
        "embudo_notas": ejemplos.embudo_notas(),
        "eventos": [
            {"fecha": "2099-01-10", "fecha_texto": "10 de enero de 2099",
             "hecho": "Reunión FICTICIA con vecinos de un barrio inventado.",
             "fuente": "Agenda FICTICIA", "url": "https://ejemplo.invalid/agenda/1"},
            {"fecha": "2099-02-28", "fecha_texto": "28 de febrero de 2099",
             "hecho": "Pleno FICTICIO: se aprueba un presupuesto inventado.",
             "fuente": "Acta FICTICIA"},
        ],
        "areas": [
            {
                "nombre": "Información económica",
                "indicadores": [
                    {"id": "demo-1", "nombre": "Presupuesto publicado", "estado": "cumple",
                     "valor": "1.210,50 euros por habitante", "fuente": FUENTE},
                    {"id": "demo-2", "nombre": "Ejecución trimestral", "estado": "parcial",
                     "valor": "3 de 4 trimestres", "fuente": FUENTE},
                    {"id": "demo-3", "nombre": "Deuda viva", "estado": "no_cumple",
                     "valor": None, "fuente": None},
                ],
            },
            {
                "nombre": "Información institucional",
                "indicadores": [
                    {"id": "demo-4", "nombre": "Agenda de la alcaldía", "estado": "no_aplica",
                     "valor": None, "fuente": None},
                    {"id": "demo-5", "nombre": "Retribuciones", "estado": "no_evaluable",
                     "valor": None, "fuente": None},
                ],
            },
        ],
    }


def generar(destino: str | Path = "docs/demo") -> Path:
    """Escribe ``index.html`` y los activos en ``destino`` y devuelve la ruta de la página."""
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    copiar_activos(destino)
    html = crear_entorno().get_template("demo.html").render(**contexto())
    pagina = destino / "index.html"
    pagina.write_text(html, encoding="utf-8")
    return pagina


def main() -> None:
    destino = sys.argv[1] if len(sys.argv) > 1 else "docs/demo"
    print(generar(destino))


if __name__ == "__main__":
    main()
