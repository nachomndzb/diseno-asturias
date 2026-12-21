# Cambios

Versionado semántico: un cambio de token o de clase que rompe algo sube la versión mayor.

## Sin publicar

* Storybook en `storybook/` (Storybook 10, `@storybook/html-vite`) con 50 historias de los 12
  componentes, tokens con su contraste y comprobación automática con axe y a 320 px.
* Corrección: el texto de un aviso con una palabra o URL muy larga desbordaba en horizontal a
  320 px (`.aviso__cuerpo` ahora tiene `min-width: 0` y parte las palabras largas).

## 0.1.0 (2026-12-21)

Primera entrega: el paquete y su demostración. Ningún proyecto de la cartera lo usa todavía.

* Tokens CSS (color, tipografía, espaciado) con el contraste de cada par comprobado en los tests.
* Componentes CSS y macros Jinja: cabecera independiente, pie con aviso de independencia,
  ficha de concejo, tabla de datos accesible, avisos (provisional, IA, ficticio), etiqueta
  "Resumen generado con IA", cita de procedencia, cifra con procedencia y figura de gráfico
  con tabla alternativa.
* Fuentes Source Sans 3 y Source Serif 4 autoalojadas (400 y 700, subconjuntos latin y
  latin-ext) con su licencia OFL. Cubren ñ, ḷ, ḥ, Ḷ y Ḥ.
* Corrección: foco visible de 3 px en `#1a1a1a` (16:1 sobre papel), que sustituye al naranja
  `#ff9800` del ranking (2,16:1, incumple WCAG 1.4.11).
* Corrección: `--no-evaluable` (`#767676`) solo vale para bordes; el texto sobre el relleno
  `#f0f0f0` usa `--no-evaluable-texto` (`#595959`, 6,1:1), porque `#767676` daba 3,99:1.
* Cifras corregidas respecto al informe: borde del aviso provisional 5,96:1 (informe: 5,7) y
  borde del aviso de IA 7,28:1 (informe: 6,3). Ambas cumplen.
* Tema común de ECharts (`graficos/tema.json`), script opcional `render.mjs` (Node) y ejemplo
  de barras ordenadas ya renderizado a SVG.
* `copiar_activos(destino)`, `crear_entorno()` y `python -m diseno_asturias.demo`.
