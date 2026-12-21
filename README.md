# diseno-asturias

Sistema de diseño común de la cartera de transparencia de Asturias. Es un paquete de Python con
CSS plano (variables CSS, sin framework ni compilación), fuentes autoalojadas, macros Jinja y un
tema de ECharts. Es un proyecto independiente: no usa escudos, banderas ni identidad de ninguna
administración. Licencia MIT; las fuentes, SIL OFL 1.1.

Publicado en GitHub Pages (solo código y datos FICTICIOS):

- Storybook: <https://nachomndzb.github.io/diseno-asturias/>
- Demostración estática: <https://nachomndzb.github.io/diseno-asturias/demo/>

La demostración también está en el repositorio: `docs/demo/index.html`.

## Instalarlo desde una etiqueta de git

En el `pyproject.toml` del proyecto, fijando la versión:

```toml
dependencies = ["diseno-asturias @ git+https://github.com/nachomndzb/diseno-asturias@v0.2.0"]
```

O a mano: `pip install "git+https://github.com/nachomndzb/diseno-asturias@v0.2.0"`.
Para desarrollar el propio diseño: `pip install -e ".[dev]"`, y `ruff check . && pytest`.

## Usarlo en un proyecto

1. Añade el cargador de plantillas del diseño detrás de los tuyos:

   ```python
   from jinja2 import FileSystemLoader
   from diseno_asturias import copiar_activos, crear_entorno

   entorno = crear_entorno(FileSystemLoader("plantillas"))
   ...
   copiar_activos("docs")   # copia css/, fuentes/ y js/ a docs/diseno/
   ```

   `copiar_activos` sustituye esas tres carpetas dentro de `docs/diseno/` y no toca nada más.
   Todo se sirve desde el propio sitio, sin CDN.

2. Extiende la base y usa las macros:

   ```jinja
   {% extends "base.html" %}
   {% from "macros.html" import cabecera, pie, aviso, tabla, ficha_concejo, grafico %}
   {% block cabecera %}{{ cabecera("Mi proyecto", inicio="index.html", enlaces=enlaces) }}{% endblock %}
   {% block contenido %}
     {% call aviso("provisional") %}Los resultados pueden cambiar.{% endcall %}
     {{ tabla("ranking", "Ranking", columnas, filas, ordenable=True) }}
   {% endblock %}
   {% block pie %}{{ pie("2026", "2026-12-21") }}{% endblock %}
   ```

   Variables de `base.html`: `idioma` (por defecto `es`), `ruta_diseno` (por defecto `diseno`,
   relativa a la página) y el bloque `titulo`. Los macros no ven las variables de la plantilla;
   todo entra por parámetros. Para ordenar tablas añade
   `<script src="diseno/js/ordenar.js" defer></script>` (opcional; sin él la tabla funciona).

### Macros

| Macro | Para qué |
|---|---|
| `cabecera(marca, inicio, enlaces, actual, quienes_url, idiomas, idioma_actual)` | Cabecera sobre papel con etiqueta fija "Proyecto independiente" |
| `pie(edicion, generado, ...)` | Pie con licencias y aviso de independencia |
| `aviso(tipo)` con `{% call %}` | `provisional`, `ia` o `ficticio`; icono y palabra clave, nunca solo color |
| `aviso_provisional(texto)` | Atajo del aviso de datos provisionales |
| `etiqueta_ia(revisado_por)` | Etiqueta "Resumen generado con IA" |
| `procedencia(publicador, documento, fecha, pagina, huella, descarga, ancla)` | Cita de procedencia |
| `cifra(id, etiqueta, valor, unidad, fuente)` | Cifra con su procedencia pegada debajo |
| `tabla(id, titulo, columnas, filas, nota, ordenable)` | Tabla con `caption`, `scope`, región con teclado; `None` se pinta "No evaluable" |
| `ficha_concejo(nombre, ine, edicion, tramo, areas, ...)` | Ficha con indicadores y estados |
| `grafico(id, titulo, descripcion, svg, fuente, fecha, columnas, filas)` | `figure` con `figcaption`, SVG con `role="img"` y tabla alternativa |

| `tabla_filtrable(id, titulo, columnas, filas, nota, por_pagina)` | Tabla con filtros (año, entidad, materia, rango de importe) y orden. Sin JS se ven todas las filas; con `js/tabla_filtrable.js` filtra, ordena, pagina y anuncia el número de filas con `aria-live` |
| `buscador_concejo(id, concejos, ...)` | Campo con lista (datalist) de los 78 concejos que lleva a su ficha; la lista de enlaces funciona sin JS (`js/buscador_concejo.js` la mejora) |
| `mapa_coloreado(id, titulo, descripcion, concejos, cortes, unidad, fuente, fecha, ...)` | Mapa SVG de los 78 concejos (`geometria="real"` o `"teselas"`) con la tasa por habitante en 5 clases, cada concejo como elemento de lista con nombre accesible, atribución del IGN a pie de mapa, leyenda en lista, tabla alternativa ordenada y aviso de concejos pequeños |
| `mapa_teselas(id, titulo, descripcion, concejos, indicadores, umbral_pequeno, ...)` | Un cuadrado por concejo (78, rejilla real de 16 por 6), cada uno un enlace a su ficha. Hasta 5 indicadores en clases de valor, con estados propios para sin dato, datos insuficientes y no evaluable, y borde discontinuo para concejos pequeños. Sin JS, un mapa por indicador apilados con su tabla; con `js/mapa_teselas.js`, selector, panel, resalte del tramo de población, flechas, avisos `aria-live` y estado en el hash |
| `mapa_situacion(id, codigo_ine, alt, incluir_trazados)` | Miniatura de situación con los 78 contornos reales y el concejo resaltado; trazados en un `<symbol>` reutilizado con `<use>`, texto alternativo propio y atribución del IGN a pie |
| `embudo(id, titulo, descripcion, grupos, tipo, unidad, fuente, fecha, ...)` | Gráfico de embudo (funnel plot): valor frente a tamaño con límites de control al 95 % y 99,8 % calculados en Python (Poisson para tasas, binomial para proporciones), tabla alternativa y "X de Y evaluables" |
| `puntos_por_tramo(id, titulo, descripcion, tramos, minimo, maximo, bandas, unidad, fuente, fecha)` | Diagrama de puntos por tramo de población con bandas, empates apilados, mediana y "X de Y evaluables" |
| `linea_temporal(id, titulo, eventos)` | Lista ordenada con fecha, hecho y fuente |
| `resumen_claro(id, que_muestra, cifra, cifra_texto, actualizado, fuente, ...)` | Resumen en lenguaje claro para poner encima de un gráfico |
| `datos_descarga(id, actualizado, responsable, licencia, diccionario_url, csv_url, json_url, ...)` | Bloque "Datos": CSV, JSON, fecha, responsable, licencia y diccionario (H11) |

Ayudas en Python: `diseno_asturias.concejos.CONCEJOS` (los 78 nombres), `datos.lista_concejos("/concejos/{id}/")`
para el buscador y `datos.cortes_por_quintiles(valores)` para los cortes del mapa. Los macros de mapa y
de puntos formatean con coma decimal y punto de millares, sin filtros propios.

### Geometría real del mapa

`mapa_coloreado` lleva dos geometrías de los 78 concejos, con código INE de 33001 a 33078:

* `geometria="real"`: los límites oficiales del IGN simplificados (52 KB). Es una obra derivada.
* `geometria="teselas"`: un cuadrado por concejo en una rejilla de 16 columnas por 6 filas (11 KB),
  útil porque los concejos tienen áreas muy distintas. Se coloca a partir de los centroides reales
  con recocido simulado, de modo que 156 de los 186 pares de concejos vecinos quedan en celdas
  contiguas (lado o esquina). No hay dos concejos en la misma celda.

Cada concejo se pasa como `{"codigo_ine", "poblacion", "valor", "url"}`; el trazado y el nombre salen del
paquete (`diseno_asturias.geometria.cargar("real")`). Con `url`, el concejo es un enlace. Sin
`geometria`, el macro acepta trazados propios (`nombre`, `d`, `tx`, `ty`). Una *clase* es una banda de
valor (de 1 a 5); *tramo* se reserva para los tramos de población.

**Fuente y licencia.** Servicio WFS INSPIRE "Unidades administrativas de España" del Instituto Geográfico
Nacional (producto "Límites municipales, provinciales y autonómicos", BDLJE), licencia CC BY 4.0,
descargado el 21 de diciembre de 2026. La licencia del IGN
(<https://www.ign.es/resources/licencia/Condiciones_licenciaUso_IGN.pdf>) exige, para una obra derivada,
mostrar "a pie de mapa" la fórmula «Obra derivada de <identificador del producto> <fecha> CC-BY 4.0
<atribución de productores>». Con los valores de la tabla de productos
(<http://www.scne.es/productos.html>) es:

> Obra derivada de BDLJE Continua CC-BY 4.0 ign.es

El macro la imprime a pie de mapa, con `ign.es` como enlace, y una prueba falla si falta. El texto de la
licencia citado, la tabla de fuentes y el procedimiento completo están en
`src/diseno_asturias/geo/LEEME.md`.

**Regenerar** (necesita `shapely` y `pyproj`, que no son dependencias del paquete; el fichero bruto de
4 MB se descarga a una carpeta fuera de git, con una sola petición):

```sh
python -m venv /tmp/geo && /tmp/geo/bin/pip install shapely pyproj
/tmp/geo/bin/python scripts/geometria.py --bruto /tmp/ign-bruto
```

El script documenta la fuente, los parámetros (proyección ETRS89 / UTM 30N, simplificación de 250 m con
`shapely.coverage_simplify`, que no deja huecos ni solapes) y el algoritmo de las teselas.

El proyecto no redefine tokens. Si necesita uno nuevo, se pide en este repo. Lo propio va en un
`estilo-local.css`.

## Gráficos con ECharts (paso opcional, requiere Node)

El tema común está en `src/diseno_asturias/graficos/tema.json` (paleta categórica y tipografía).
Para dibujar un gráfico a SVG en el build, sin navegador:

```sh
cd src/diseno_asturias/graficos   # o la copia que uses
npm ci
node render.mjs ejemplo_barras.json salida.svg 720 380
```

### Mapa de teselas, miniatura de situación y embudo

`mapa_teselas` usa la rejilla de teselas anterior. Cada concejo se pasa como
`{"codigo_ine", "poblacion", "tramo", "url", "datos": {clave: {"valor", "n", "estado"}}}` y cada
indicador como `{"clave", "nombre", "unidad", "cortes", "fuente", "fecha"}` (más `n_minimo`, `n_nombre`,
`nombres_clases`, `etiquetas_valor` y `decimales`). Los estados salen de los datos: `valor` vacío es
*sin dato* (`s/d`), `n` por debajo de `n_minimo` es *datos insuficientes* (`n/i`, rayado, el valor no se
pinta como clase) y `"estado": "no_evaluable"` es *no evaluable* (`n/e`). Más de 5 indicadores dan error.
La lógica (clases, estados, textos accesibles y la descripción generada) está en
`diseno_asturias/teselas.py`; el macro solo la pinta. El mapa no se envuelve en `role="img"`: cada
tesela es un enlace con nombre accesible. Con JavaScript hay un solo tab stop de entrada, flechas por la
rejilla (Inicio y Fin en la fila, Ctrl con ellas en todo el mapa), Intro abre la ficha, la barra
espaciadora resalta los concejos del mismo tramo de población y Escape lo quita; el estado va en el hash
(`#indicador=...&tramo=t2&concejo=33036`, con `estado_en_hash=False` no se toca la URL).

`mapa_situacion` escribe los trazados una sola vez por página: si pones varias miniaturas, pasa
`incluir_trazados=False` a todas menos a la primera. Una miniatura pesa unos 44 KB con los trazados y
unos 830 bytes más por cada miniatura extra.

`embudo` calcula los límites en `diseno_asturias/embudo.py` (cuantiles exactos de Poisson y binomial,
con factor de sobredispersión de Spiegelhalter cuando es significativo). `tipo="tasa"` sirve para
reclamaciones por 10.000 habitantes (`multiplicador=10000`, eje de población logarítmico) y
`tipo="proporcion"` para la nota por tramo (`multiplicador=100`, un gráfico por grupo). Dibuja SVG
directamente, sin Node.

El SVG sale con `viewBox` y sin ancho fijo, y se pasa al macro `grafico` como cadena. Si un
proyecto no quiere Node, puede usar solo el CSS y las macros. El ejemplo
`ejemplo_barras.svg` ya está renderizado y lo usa la demostración.

## Demostración

```sh
python -m diseno_asturias.demo docs/demo
```

## Storybook

Se publica solo en cada cambio a `main`, si las pruebas pasan (`.github/workflows/pages.yml`).

Catálogo navegable por componente, con las comprobaciones automáticas. Node (versión en
`.nvmrc`) solo se usa dentro de `storybook/`; el paquete Python no lo necesita. Las historias no
tienen HTML propio: Python renderiza las macros con las variantes de
`src/diseno_asturias/historias/*.yaml` y Storybook las muestra con el CSS del paquete.

```sh
pip install -e ".[dev]"            # PyYAML incluido; con el entorno activado
cd storybook
npm ci
npm run storybook                  # http://localhost:6006 (regenera las historias antes)
npm run build-storybook            # genera storybook-static/
npx playwright install chromium    # una vez, para el test runner
npm run test-storybook             # sirve storybook-static en local y ejecuta axe y la prueba de 320 px
```

Si Python no es `python3`, indica el intérprete con `PYTHON=../.venv/bin/python npm run ...`.
Al añadir una macro hay que añadir su `historias/<macro>.yaml`: una prueba falla si falta.
axe (WCAG 2.0 A y AA, 2.1 AA y 2.2 AA) detecta solo una parte de los problemas; no sustituye a
la revisión manual con lector de pantalla.

## Tokens y accesibilidad

Los tokens están en `css/tokens.css`. `tests/test_contraste.py` calcula el contraste WCAG 2.2 de
cada par (texto 4,5:1; foco, bordes y gráficos 3:1). El foco es un anillo de 3 px en `#1a1a1a`
(`--foco`) o blanco sobre fondos oscuros (`--foco-inverso`). Los componentes funcionan sin
JavaScript. Tras cambiar algo, repasa a mano: teclado, zoom al 200 %, móvil de 320 px y lector de
pantalla; los tests no sustituyen esa revisión.

Presupuesto de peso: CSS por debajo de 12 KB comprimido (comprobado en los tests; en 0.2.0 son unos
5,3 KB comprimidos y 21 KB sin comprimir), cada JS opcional por debajo de 6 KB comprimido (`mapa_teselas.js`: unos 2,8 KB), fuentes por debajo de 60 KB por página (la página típica descarga Sans 400,
Sans 700 y Serif 700, unos 53 KB; `latin-ext` solo se descarga si aparecen ḷ, ḥ y similares).

## Fuentes

Source Sans 3 y Source Serif 4 (Adobe, SIL OFL 1.1), ficheros woff2 de Fontsource 5.3.2, que
empaqueta las versiones de Google Fonts sin modificar los contornos. Las licencias oficiales de
Adobe están en `src/diseno_asturias/fuentes/`.
