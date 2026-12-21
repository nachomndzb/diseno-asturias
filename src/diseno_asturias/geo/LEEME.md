# Geometría de los concejos: fuente, licencia y atribución

Los ficheros de esta carpeta son una **obra derivada** de los límites municipales del Instituto
Geográfico Nacional (IGN):

* `concejos.json`: los 78 concejos como trazados SVG (límites reales simplificados), con `codigo_ine`,
  `nombre`, `d`, el punto del número (`tx`, `ty`), el `centroide` y los pares de concejos vecinos.
* `concejos_teselas.json`: un cuadrado por concejo en una rejilla de 16 columnas por 6 filas, colocado
  a partir de los centroides.

## Fuente

* Servicio WFS INSPIRE "Unidades administrativas de España" del IGN,
  <https://www.ign.es/wfs-inspire/unidades-administrativas>, capa `au:AdministrativeUnit`, municipios
  cuyo `nationalCode` empieza por `340333` (provincia 33, Asturias). El código INE del concejo es `33`
  más los tres últimos dígitos (34033333001 da 33001).
* Producto de la tabla del Sistema Cartográfico Nacional (<http://www.scne.es/productos.html>):
  "Límites municipales, provinciales y autonómicos", identificador `BDLJE`, fecha `Continua`,
  atribución de productores `ign.es`.
* Descargado el 21 de diciembre de 2026. Los 78 códigos y nombres coinciden uno a uno con
  `transparencia-concejos-asturias/data/concejos.csv`.
* Se proyecta a ETRS89 / UTM 30N (EPSG:25830) y se simplifica con `shapely.coverage_simplify`
  (tolerancia de 250 m), que conserva la topología: dos concejos vecinos comparten el mismo trazado, sin
  huecos ni solapes. El fichero bruto (4 MB) no está en git.

## Licencia

CC BY 4.0 (<https://creativecommons.org/licenses/by/4.0/legalcode>). El propio servicio la declara en
`<ows:AccessConstraints>`: "CC BY 4.0 ign.es".

## Atribución exacta

La licencia del IGN
(<https://www.ign.es/resources/licencia/Condiciones_licenciaUso_IGN.pdf>) dice, para obras derivadas:

> Cuando el usuario licenciado genere una obra derivada de uno o varios de los productos y servicios de
> datos del IGN, se añadirá «Obra derivada de» delante de la expresión general, con lo que quedará «Obra
> derivada de <identificador del producto> <fecha> CC-BY 4.0 <atribución de productores>».

Y sobre dónde mostrarla:

> Esta mención de atribución obligatoria se mostrará visible junto con los datos, de forma legible y a
> pie de mapa, imagen, presentación o ventana de visualización.

Con los valores de la tabla de productos, la fórmula es:

**Obra derivada de BDLJE Continua CC-BY 4.0 ign.es**

Es el campo `atribucion` de los dos ficheros JSON. El macro `mapa_coloreado` la muestra a pie de mapa,
con `ign.es` como enlace a <https://www.ign.es/>, y una prueba falla si falta. La licencia pide además
repetirla en los metadatos de un conjunto de datos nuevo (resumen, linaje y restricciones de acceso):
es lo que hace el campo `atribucion` junto a `fuente`, `url` y `licencia` de estos ficheros.

## Regenerar

```sh
python -m venv /tmp/geo && /tmp/geo/bin/pip install shapely pyproj
/tmp/geo/bin/python scripts/geometria.py --bruto /tmp/ign-bruto
```

`shapely` y `pyproj` solo hacen falta para regenerar; el paquete no los necesita.
