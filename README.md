# diseno-asturias

Sistema de diseño común de la cartera de transparencia de Asturias. Es un paquete de Python con
CSS plano (variables CSS, sin framework ni compilación), fuentes autoalojadas, macros Jinja y un
tema de ECharts. Es un proyecto independiente: no usa escudos, banderas ni identidad de ninguna
administración. Licencia MIT; las fuentes, SIL OFL 1.1.

Catálogo de todos los componentes con datos FICTICIOS: `docs/demo/index.html`.

## Instalarlo desde una etiqueta de git

En el `pyproject.toml` del proyecto, fijando la versión:

```toml
dependencies = ["diseno-asturias @ git+https://github.com/nachomndzb/diseno-asturias@v0.1.0"]
```

O a mano: `pip install "git+https://github.com/nachomndzb/diseno-asturias@v0.1.0"`.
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

El SVG sale con `viewBox` y sin ancho fijo, y se pasa al macro `grafico` como cadena. Si un
proyecto no quiere Node, puede usar solo el CSS y las macros. El ejemplo
`ejemplo_barras.svg` ya está renderizado y lo usa la demostración.

## Demostración

```sh
python -m diseno_asturias.demo docs/demo
```

## Storybook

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

Presupuesto de peso: CSS por debajo de 12 KB comprimido (comprobado en los tests), JS opcional
por debajo de 5 KB, fuentes por debajo de 60 KB por página (la página típica descarga Sans 400,
Sans 700 y Serif 700, unos 53 KB; `latin-ext` solo se descarga si aparecen ḷ, ḥ y similares).

## Fuentes

Source Sans 3 y Source Serif 4 (Adobe, SIL OFL 1.1), ficheros woff2 de Fontsource 5.3.2, que
empaqueta las versiones de Google Fonts sin modificar los contornos. Las licencias oficiales de
Adobe están en `src/diseno_asturias/fuentes/`.
