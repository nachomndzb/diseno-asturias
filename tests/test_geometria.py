"""Geometría real y de teselas de los 78 concejos: códigos, trazados, tamaño, atribución y vecindad."""

import csv
import os
import re
from pathlib import Path

import pytest

from diseno_asturias import RAIZ
from diseno_asturias.concejos import CONCEJOS
from diseno_asturias.geometria import CARPETA, cargar
from diseno_asturias.historias import cargar_componentes, renderizar

CODIGOS = {f"330{n:02d}" for n in range(1, 79)}
ATRIBUCION = "Obra derivada de BDLJE Continua CC-BY 4.0 ign.es"
COMPONENTES = {c.nombre: c for c in cargar_componentes()}
NUMERO = r"-?\d+(?:\.\d+)?"
TRAZADO = re.compile(r"(?:M[-\d.]+ [-\d.]+(?:[lhv][-\d. ]+)*z)+")
CSV_CONCEJOS = Path(os.environ.get(
    "CONCEJOS_CSV", "/Users/xd-igalindo/src/transparencia-concejos-asturias/data/concejos.csv"))

# Pares de concejos que comparten frontera real y deben quedar en celdas contiguas (lado o esquina).
PARES = [
    ("Oviedo", "Llanera"), ("Oviedo", "Las Regueras"), ("Gijón", "Carreño"), ("Gijón", "Siero"),
    ("Gijón", "Villaviciosa"), ("Avilés", "Castrillón"), ("Avilés", "Corvera de Asturias"),
    ("Langreo", "San Martín del Rey Aurelio"), ("Mieres", "Lena"), ("Mieres", "Aller"),
    ("Cangas de Onís", "Onís"), ("Cangas de Onís", "Parres"), ("Llanes", "Ribadedeva"),
    ("Ribadesella", "Llanes"), ("Colunga", "Caravia"), ("Navia", "Coaña"),
    ("Castropol", "Tapia de Casariego"), ("Castropol", "Vegadeo"), ("Tineo", "Valdés"),
    ("Cudillero", "Pravia"), ("Llanera", "Corvera de Asturias"), ("Siero", "Noreña"),
    ("Ribadesella", "Parres"), ("Cabrales", "Peñamellera Alta"), ("Piloña", "Parres"),
    ("Villaviciosa", "Colunga"), ("Carreño", "Gozón"),
]


def html(entorno, variante):
    c = COMPONENTES["mapa_coloreado"]
    return renderizar(c, next(v for v in c.variantes if v.nombre == variante), entorno)


def sin_etiquetas(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))


@pytest.mark.parametrize("nombre", ["real", "teselas"])
def test_78_concejos_con_codigos_ine_33001_a_33078(nombre):
    g = cargar(nombre)
    assert set(g["concejos"]) == CODIGOS and len(g["concejos"]) == 78
    assert {c["nombre"] for c in g["concejos"].values()} == set(CONCEJOS)
    assert g["atribucion"] == ATRIBUCION and g["licencia"] == "CC BY 4.0"


@pytest.mark.skipif(not CSV_CONCEJOS.exists(), reason="no está transparencia-concejos-asturias")
def test_codigos_y_nombres_coinciden_uno_a_uno_con_concejos_csv():
    with CSV_CONCEJOS.open(encoding="utf-8") as f:
        csv_ = {r["codigo_ine"]: r["nombre"] for r in csv.DictReader(f)}
    for nombre in ("real", "teselas"):
        assert {k: c["nombre"] for k, c in cargar(nombre)["concejos"].items()} == csv_


@pytest.mark.parametrize("nombre", ["real", "teselas"])
def test_cada_trazado_svg_es_valido_y_cae_dentro_de_la_caja(nombre):
    g = cargar(nombre)
    ancho, alto = (float(v) for v in g["caja"].split()[2:])
    for c in g["concejos"].values():
        assert TRAZADO.fullmatch(c["d"]), c["codigo_ine"]
        for sub in re.findall(r"M[^Mz]*z", c["d"]):
            x, y = (float(v) for v in re.match(rf"M({NUMERO}) ({NUMERO})", sub).groups())
            ordenes = re.findall(r"([lhv])([-\d. ]+)", sub)
            assert ordenes, c["codigo_ine"]
            puntos = [(x, y)]
            for orden, texto in ordenes:
                nums = [float(v) for v in re.findall(NUMERO, texto)]
                if orden == "l":
                    assert len(nums) % 2 == 0 and len(nums) >= 4  # al menos tres vértices
                    pasos = list(zip(nums[0::2], nums[1::2], strict=True))
                else:
                    pasos = [(n, 0) if orden == "h" else (0, n) for n in nums]
                for dx, dy in pasos:
                    x, y = x + dx, y + dy
                    puntos.append((x, y))
            assert all(-0.5 <= px <= ancho + 0.5 and -0.5 <= py <= alto + 0.5 for px, py in puntos)
        assert 0 <= c["tx"] <= ancho and 0 <= c["ty"] <= alto


def test_tamano_por_debajo_del_objetivo():
    tamanos = {n: (CARPETA / f).stat().st_size for n, f in
               {"real": "concejos.json", "teselas": "concejos_teselas.json"}.items()}
    assert tamanos["real"] < 120_000 and tamanos["teselas"] < 120_000
    assert sum(tamanos.values()) < 120_000


@pytest.mark.parametrize("variante", ["completo", "teselas"])
def test_la_atribucion_del_ign_sale_a_pie_de_mapa(entorno, variante):
    h = html(entorno, variante)
    assert ATRIBUCION in sin_etiquetas(h).replace(" .", ".")
    assert 'href="https://www.ign.es/"' in h
    # a pie de mapa: después del lienzo y antes de la leyenda
    assert h.index("</svg>") < h.index("Obra derivada de") < h.index('class="leyenda"')


def test_sin_atribucion_en_la_geometria_el_mapa_no_pasa_la_prueba(entorno, monkeypatch):
    """Si alguien quita la atribución de los datos, la prueba de arriba tiene que fallar."""
    real = cargar("real")
    monkeypatch.setitem(real, "atribucion", " ign.es")
    assert ATRIBUCION not in sin_etiquetas(html(entorno, "completo"))


def test_teselas_sin_colisiones_con_filas_y_columnas_definidas():
    g = cargar("teselas")
    columnas, filas = g["rejilla"]
    celdas = [tuple(c["celda"]) for c in g["concejos"].values()]
    assert len(set(celdas)) == 78
    assert all(0 <= i < columnas and 0 <= j < filas for i, j in celdas)
    ancho, alto = (float(v) for v in g["caja"].split()[2:])
    assert (ancho, alto) == (columnas * 40, filas * 40)


def test_cada_tesela_mide_al_menos_24_px_css():
    g = cargar("teselas")
    ancho = float(g["caja"].split()[2])
    lado = float(re.search(r"h(\d+)v", next(iter(g["concejos"].values()))["d"]).group(1))
    css = (RAIZ / "css" / "componentes.css").read_text(encoding="utf-8")
    minimo = float(re.search(r"\.mapa--teselas \.grafico__lienzo svg \{ min-width: (\d+)px", css).group(1))
    assert minimo / ancho * lado >= 24


def test_veinte_pares_de_vecinos_reales_siguen_juntos_en_la_rejilla():
    real, teselas = cargar("real"), cargar("teselas")
    codigo = {c["nombre"]: k for k, c in real["concejos"].items()}
    vecinos = {tuple(sorted(p)) for p in real["vecinos"]}
    assert len(PARES) >= 20
    for a, b in PARES:
        assert tuple(sorted((codigo[a], codigo[b]))) in vecinos, f"{a} y {b} no son vecinos reales"
        (i, j), (u, w) = (teselas["concejos"][codigo[n]]["celda"] for n in (a, b))
        assert max(abs(i - u), abs(j - w)) <= 1, f"{a} y {b} quedan lejos en la rejilla"
    juntos = sum(
        max(abs(teselas["concejos"][x]["celda"][0] - teselas["concejos"][y]["celda"][0]),
            abs(teselas["concejos"][x]["celda"][1] - teselas["concejos"][y]["celda"][1])) <= 1
        for x, y in vecinos)
    assert juntos / len(vecinos) >= 0.8


@pytest.mark.parametrize("variante", ["completo", "teselas", "umbral_alto"])
def test_mapa_accesible_sin_role_img_y_con_un_elemento_nombrado_por_concejo(entorno, variante):
    h = html(entorno, variante)
    assert 'role="img"' not in h
    items = re.findall(r'<g role="listitem"[^>]*aria-label="([^"]+)"', h)
    assert len(items) == 78 and all(": " in i and ("clase" in i or "no evaluable" in i) for i in items)
    assert '<g role="list">' in h and "<details" in h and "<table" in h


def test_clase_para_bandas_de_valor_y_tramo_solo_para_poblacion(entorno):
    h = html(entorno, "completo")
    assert "clases de euros por habitante" in h and "Clase 1:" in h and "<th" in h
    assert "tramo" not in sin_etiquetas(h).lower()
    assert "tramo" not in re.sub(r'class="[^"]*"', "", h).lower()


def test_concejos_con_url_son_enlaces_con_nombre(entorno):
    plantilla = entorno.from_string(
        '{% from "macros.html" import mapa_coloreado %}'
        '{{ mapa_coloreado("m", "T", "D", concejos, [1, 2, 3, 4], "u", "F", "2099-01-01", geometria="real") }}')
    concejos = [{"codigo_ine": k, "poblacion": 5000, "valor": float(i % 6), "url": f"/c/{k}/"}
                for i, k in enumerate(sorted(CODIGOS))]
    h = plantilla.render(concejos=concejos)
    assert h.count("<a href=\"/c/330") == 78
    assert re.search(r'<a href="/c/33044/" aria-label="Oviedo: ', h)


def test_sin_geometria_el_macro_sigue_aceptando_trazados_propios(entorno):
    plantilla = entorno.from_string(
        '{% from "macros.html" import mapa_coloreado %}'
        '{{ mapa_coloreado("m", "T", "D", concejos, [1, 2, 3, 4], "u", "F", "2099-01-01") }}')
    h = plantilla.render(concejos=[{"nombre": "A", "poblacion": 10, "valor": 2.5,
                                    "d": "M0 0 L10 0 L10 10 Z", "tx": 5, "ty": 5}])
    assert "Obra derivada" not in h and 'aria-label="A: 2,5 u, clase 3"' in h


def test_geometria_desconocida_da_error():
    with pytest.raises(ValueError):
        cargar("hexagonos")
