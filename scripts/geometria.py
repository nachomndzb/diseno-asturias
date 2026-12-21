"""Genera la geometría de los 78 concejos de Asturias a partir de los límites oficiales del IGN.

Fuente: servicio WFS INSPIRE "Unidades administrativas de España" del Instituto Geográfico
Nacional (https://www.ign.es/wfs-inspire/unidades-administrativas), capa ``au:AdministrativeUnit``.
Licencia CC BY 4.0. Los límites son el producto "Límites municipales, provinciales y autonómicos"
(BDLJE) de la tabla de productos del SCNE; el mapa es una obra derivada (se simplifica y se
proyecta), así que la fórmula exigida por la licencia del IGN es
"Obra derivada de BDLJE Continua CC-BY 4.0 ign.es" (ver geo/LEEME.md).

Pasos (todo es determinista: mismos datos de entrada, mismo resultado):

1. Descarga de una sola petición los municipios cuyo ``nationalCode`` empieza por 340333
   (provincia 33, Asturias). El GML bruto (unos 4 MB) se guarda en ``--bruto``, fuera de git, y
   no se vuelve a pedir si ya está. El código INE del concejo es ``33`` más los tres últimos
   dígitos del ``nationalCode`` (34033333001 da 33001).
2. Proyecta de ETRS89 geográficas (EPSG:4258) a ETRS89 / UTM 30N (EPSG:25830).
3. Simplifica TODOS los concejos a la vez con ``shapely.coverage_simplify`` (Visvalingam sobre
   líneas compartidas): dos concejos vecinos comparten siempre el mismo trazado, así que no
   aparecen huecos ni solapes. Tolerancia por defecto: 250 m.
4. Descarta islotes de menos de 0,2 km2 y escribe cada concejo como trazado SVG (``d``) en un
   lienzo de 640 unidades de ancho, con una decimal y coordenadas relativas.
5. Calcula el centroide y un punto interior para el número del tramo (polo de inaccesibilidad
   del mayor polígono).
6. Genera la rejilla de teselas (``concejos_teselas.json``): un cuadrado por concejo. Se asigna
   cada concejo a una celda de una rejilla de 16 x 6 con una búsqueda local: se minimiza la
   suma de distancias al cuadrado entre el centroide real y el centro de la celda, más una
   penalidad por cada par de concejos vecinos (frontera real de más de 200 m) cuyas celdas no
   se tocan (lado o esquina). Se parte de una asignación voraz y se mejora con recocido
   simulado (semilla fija, 60.000 pasos: mover a una celda libre o intercambiar dos concejos).
   Cada concejo ocupa una celda distinta: no hay colisiones.

Uso (necesita shapely>=2.1 y pyproj, que no son dependencias del paquete)::

    python -m venv /tmp/geo && /tmp/geo/bin/pip install shapely pyproj
    /tmp/geo/bin/python scripts/geometria.py --bruto /tmp/ign-bruto

Escribe en ``src/diseno_asturias/geo/``. Se piden pocas peticiones y con User-Agent identificable.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

import shapely
from pyproj import Transformer
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import polylabel

URL = "https://www.ign.es/wfs-inspire/unidades-administrativas"
AGENTE = "diseno-asturias (https://github.com/nachomndzb/diseno-asturias)"
PREFIJO = "340333"  # país 34, provincia 33 (Asturias)
PRODUCTO = "BDLJE Continua"  # identificador y fecha del producto en http://www.scne.es/productos.html
ATRIBUCION = f"Obra derivada de {PRODUCTO} CC-BY 4.0 ign.es"
ANCHO = 640.0
MARGEN = 4.0
LADO_TESELA = 40
HUECO_TESELA = 2
COLUMNAS, FILAS = 16, 6
PESO_VECINOS = 6.0

NS = {
    "gml": "http://www.opengis.net/gml/3.2",
    "au": "http://inspire.ec.europa.eu/schemas/au/4.0",
    "gn": "http://inspire.ec.europa.eu/schemas/gn/4.0",
    "wfs": "http://www.opengis.net/wfs/2.0",
}
FILTRO = (
    '<fes:Filter xmlns:fes="http://www.opengis.net/fes/2.0">'
    '<fes:PropertyIsLike wildCard="*" singleChar="?" escapeChar="!">'
    f"<fes:ValueReference>nationalCode</fes:ValueReference><fes:Literal>{PREFIJO}*</fes:Literal>"
    "</fes:PropertyIsLike></fes:Filter>"
)


def descargar(carpeta: Path) -> Path:
    """Una sola petición WFS; si el fichero ya está, no se vuelve a pedir."""
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = carpeta / "asturias-municipios.gml"
    if destino.exists():
        return destino
    parametros = urllib.parse.urlencode({
        "service": "WFS", "version": "2.0.0", "request": "GetFeature",
        "typeNames": "au:AdministrativeUnit", "count": "100", "filter": FILTRO,
    })
    peticion = urllib.request.Request(f"{URL}?{parametros}", headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(peticion, timeout=180) as respuesta:
        destino.write_bytes(respuesta.read())
    return destino


def _anillo(elemento, transformador) -> list[tuple[float, float]]:
    numeros = [float(v) for v in elemento.find("gml:posList", NS).text.split()]
    lat, lon = numeros[0::2], numeros[1::2]  # EPSG:4258 viene en orden latitud, longitud
    xs, ys = transformador.transform(lon, lat)
    return list(zip(xs, ys, strict=True))


def leer(gml: Path) -> tuple[dict[str, tuple[str, MultiPolygon]], str]:
    """Devuelve {codigo_ine: (nombre, geometría en UTM 30N)} y la fecha del servicio."""
    transformador = Transformer.from_crs(4258, 25830, always_xy=True)
    raiz = ET.parse(gml).getroot()
    fecha = raiz.get("timeStamp", "")[:10]
    concejos = {}
    for unidad in raiz.iterfind(".//au:AdministrativeUnit", NS):
        codigo = unidad.find("au:nationalCode", NS).text
        nivel = unidad.find("au:nationalLevelName/*", NS).text
        if nivel != "Municipio":
            continue
        nombre = unidad.find("au:name//gn:text", NS).text
        poligonos = []
        for p in unidad.iterfind(".//gml:Polygon", NS):
            exterior = _anillo(p.find("gml:exterior/gml:LinearRing", NS), transformador)
            huecos = [_anillo(h, transformador) for h in p.iterfind("gml:interior/gml:LinearRing", NS)]
            poligonos.append(Polygon(exterior, huecos))
        concejos["33" + codigo[-3:]] = (nombre, MultiPolygon(poligonos))
    return concejos, fecha


def simplificar(concejos, tolerancia: float, area_minima: float):
    """Simplifica todos a la vez, conservando la topología, y quita islotes."""
    codigos = sorted(concejos)
    geometrias = shapely.coverage_simplify([concejos[c][1] for c in codigos], tolerancia)
    salida = {}
    for codigo, g in zip(codigos, geometrias, strict=True):
        partes = [p for p in getattr(g, "geoms", [g]) if p.area >= area_minima]
        salida[codigo] = (concejos[codigo][0], MultiPolygon(partes))
    return salida


def _ruta(anillos, a_svg) -> str:
    trozos = []
    for anillo in anillos:
        puntos = [a_svg(x, y) for x, y in anillo.coords[:-1]]
        previo = puntos[0]
        trozo = f"M{previo[0]:g} {previo[1]:g}l"
        deltas = []
        for p in puntos[1:]:
            deltas.append(f"{round(p[0] - previo[0], 1):g} {round(p[1] - previo[1], 1):g}")
            previo = p
        trozos.append(trozo + " ".join(deltas) + "z")
    return "".join(trozos).replace(" -", "-")


def trazados(concejos):
    """Convierte a rutas SVG; devuelve (caja, lista de dicts)."""
    minx, miny, maxx, maxy = shapely.union_all([g for _, g in concejos.values()]).bounds
    escala = (ANCHO - 2 * MARGEN) / (maxx - minx)
    alto = round((maxy - miny) * escala + 2 * MARGEN, 1)

    def a_svg(x, y):
        return (round((x - minx) * escala + MARGEN, 1), round((maxy - y) * escala + MARGEN, 1))

    lista = []
    for codigo, (nombre, g) in sorted(concejos.items()):
        anillos = []
        for p in g.geoms:
            anillos += [p.exterior, *p.interiors]
        mayor = max(g.geoms, key=lambda p: p.area)
        tx, ty = a_svg(*polylabel(mayor, 50.0).coords[0])
        cx, cy = a_svg(g.centroid.x, g.centroid.y)
        lista.append({
            "codigo_ine": codigo, "nombre": nombre, "d": _ruta(anillos, a_svg),
            "tx": tx, "ty": ty, "centroide": [cx, cy],
            "_utm": (g.centroid.x, g.centroid.y), "_geo": g,
        })
    return f"0 0 {ANCHO:g} {alto:g}", lista, escala


def vecinos(lista, originales) -> list[tuple[int, int]]:
    """Pares de concejos que comparten frontera real (más de 200 m de línea común).

    Se miden sobre la geometría SIN simplificar.
    """
    pares = []
    for i, a in enumerate(lista):
        ga = originales[a["codigo_ine"]][1]
        for j in range(i + 1, len(lista)):
            gb = originales[lista[j]["codigo_ine"]][1]
            if ga.boundary.intersection(gb.boundary).length > 200:
                pares.append((i, j))
    return pares


def teselas(lista, pares):
    """Asigna cada concejo a una celda de la rejilla (ver el docstring del módulo)."""
    xs = [c["_utm"][0] for c in lista]
    ys = [c["_utm"][1] for c in lista]
    ancho = max(xs) - min(xs)
    lado = ancho / (COLUMNAS - 1)
    # posición ideal en unidades de celda, centrando el alto sobrante
    ideal = [((x - min(xs)) / lado, (max(ys) - y) / lado) for x, y in zip(xs, ys, strict=True)]
    alto_usado = max(p[1] for p in ideal)
    desplazo = (FILAS - 1 - alto_usado) / 2
    ideal = [(x, y + desplazo) for x, y in ideal]
    celdas = [(i, j) for j in range(FILAS) for i in range(COLUMNAS)]
    vec = {k: [] for k in range(len(lista))}
    for a, b in pares:
        vec[a].append(b)
        vec[b].append(a)

    def coste_de(k, celda, asignado):
        i, j = celda
        c = (i - ideal[k][0]) ** 2 + (j - ideal[k][1]) ** 2
        for v in vec[k]:
            o = asignado.get(v)
            if o is not None:
                c += PESO_VECINOS * max(0, max(abs(i - o[0]), abs(j - o[1])) - 1) ** 2
        return c

    asignado: dict[int, tuple[int, int]] = {}
    libres = set(celdas)
    # voraz: primero los concejos con más vecinos, por orden de código
    for k in sorted(range(len(lista)), key=lambda k: (-len(vec[k]), k)):
        mejor = min(sorted(libres), key=lambda c: coste_de(k, c, asignado))
        asignado[k] = mejor
        libres.discard(mejor)

    def local(ks):
        """Coste de los concejos ``ks`` y de los pares de vecinos que los tocan (sin repetir)."""
        c = sum((asignado[k][0] - ideal[k][0]) ** 2 + (asignado[k][1] - ideal[k][1]) ** 2 for k in ks)
        vistos = set()
        for k in ks:
            for v in vec[k]:
                par = (min(k, v), max(k, v))
                if par in vistos:
                    continue
                vistos.add(par)
                (i, j), (u, w) = asignado[k], asignado[v]
                c += PESO_VECINOS * max(0, max(abs(i - u), abs(j - w)) - 1) ** 2
        return c

    # recocido simulado con semilla fija: mover a una celda libre o intercambiar dos concejos
    azar = random.Random(33)
    n = len(lista)
    pasos = 60000
    for paso in range(pasos):
        temperatura = 2.0 * (1 - paso / pasos) + 0.01
        k = azar.randrange(n)
        if azar.random() < 0.3 and libres:
            destino = azar.choice(sorted(libres))
            antes = local([k])
            origen = asignado[k]
            asignado[k] = destino
            delta = local([k]) - antes
            if delta <= 0 or azar.random() < math.exp(-delta / temperatura):
                libres.discard(destino)
                libres.add(origen)
            else:
                asignado[k] = origen
        else:
            m = azar.randrange(n)
            if m == k:
                continue
            antes = local([k, m])
            asignado[k], asignado[m] = asignado[m], asignado[k]
            delta = local([k, m]) - antes
            if delta > 0 and azar.random() >= math.exp(-delta / temperatura):
                asignado[k], asignado[m] = asignado[m], asignado[k]

    salida = []
    unidad = LADO_TESELA
    lado_dibujo = LADO_TESELA - HUECO_TESELA
    for k, c in enumerate(lista):
        i, j = asignado[k]
        x, y = i * unidad + HUECO_TESELA / 2, j * unidad + HUECO_TESELA / 2
        centro = [x + lado_dibujo / 2, y + lado_dibujo / 2]
        salida.append({
            "codigo_ine": c["codigo_ine"], "nombre": c["nombre"],
            "d": f"M{x:g} {y:g}h{lado_dibujo}v{lado_dibujo}h-{lado_dibujo}z",
            "tx": centro[0], "ty": centro[1], "centroide": centro, "celda": [i, j],
        })
    tocan = sum(
        1 for a, b in pares
        if max(abs(asignado[a][0] - asignado[b][0]), abs(asignado[a][1] - asignado[b][1])) <= 1
    )
    desplazamiento = sum(
        ((asignado[k][0] - ideal[k][0]) ** 2 + (asignado[k][1] - ideal[k][1]) ** 2) ** 0.5
        for k in asignado
    ) / len(lista)
    caja = f"0 0 {COLUMNAS * unidad} {FILAS * unidad}"
    return caja, salida, {"pares_vecinos": len(pares), "pares_que_se_tocan": tocan,
                          "desplazamiento_medio_celdas": round(desplazamiento, 2)}


def escribir(ruta: Path, datos: dict) -> int:
    texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    ruta.write_text(texto + "\n", encoding="utf-8")
    return len(texto.encode("utf-8"))


def main() -> None:
    raiz = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--bruto", type=Path, required=True, help="carpeta para el GML bruto (fuera de git)")
    ap.add_argument("--salida", type=Path, default=raiz / "src" / "diseno_asturias" / "geo")
    ap.add_argument("--tolerancia", type=float, default=250.0, help="metros (por defecto 250)")
    ap.add_argument("--area-minima", type=float, default=200_000.0, help="m2 de islote que se conserva")
    args = ap.parse_args()

    gml = descargar(args.bruto)
    concejos, fecha_servicio = leer(gml)
    assert len(concejos) == 78, f"se esperaban 78 concejos y hay {len(concejos)}"
    simples = simplificar(concejos, args.tolerancia, args.area_minima)
    geoms = [g for _, g in simples.values()]
    suma = sum(g.area for g in geoms)
    assert shapely.coverage_is_valid(geoms), "solapes entre concejos simplificados"
    assert abs(shapely.union_all(geoms).area - suma) < 1.0, "solapes entre concejos"
    huecos = shapely.union_all(geoms).difference(shapely.union_all(geoms).buffer(1).buffer(-1))
    print(f"cobertura válida; área {suma / 1e6:.1f} km2, huecos interiores {huecos.area:.0f} m2")
    caja, lista, escala = trazados(simples)
    pares = vecinos(lista, concejos)
    caja_t, lista_t, calidad = teselas(lista, pares)

    pares_codigos = [[lista[a]["codigo_ine"], lista[b]["codigo_ine"]] for a, b in pares]
    meta = {
        "fuente": "IGN, Unidades administrativas de España (WFS INSPIRE, au:AdministrativeUnit)",
        "url": URL, "licencia": "CC BY 4.0", "atribucion": ATRIBUCION, "atribucion_url": "https://www.ign.es/",
        "descargado": fecha_servicio or date.today().isoformat(),
        "proyeccion": "ETRS89 / UTM 30N (EPSG:25830)",
    }
    publicos = [{k: v for k, v in c.items() if not k.startswith("_")} for c in lista]
    t1 = escribir(args.salida / "concejos.json", {
        **meta, "nota_derivada": f"Límites simplificados y proyectados a ETRS89 / UTM 30N; datos descargados el {meta['descargado']}.",
        "caja": caja, "metros_por_unidad": round(1 / escala, 1),
        "simplificacion": f"shapely.coverage_simplify, tolerancia {args.tolerancia:g} m",
        "vecinos": pares_codigos, "concejos": publicos})
    t2 = escribir(args.salida / "concejos_teselas.json", {
        **meta, "nota_derivada": "Un cuadrado por concejo, colocado según el centroide de sus límites; el tamaño no representa el área.",
        "caja": caja_t, "rejilla": [COLUMNAS, FILAS],
        "algoritmo": "asignación a celdas por centroides con búsqueda local (ver scripts/geometria.py)",
        "calidad": calidad, "concejos": lista_t})
    print(f"concejos.json {t1} B, concejos_teselas.json {t2} B, {calidad}")


if __name__ == "__main__":
    main()
