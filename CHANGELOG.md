# Cambios

Versionado semántico: un cambio de token o de clase que rompe algo sube la versión mayor.

## 0.3.0 (sin etiquetar)

Geometría real de los 78 concejos en `mapa_coloreado`.

* Límites oficiales del IGN (WFS INSPIRE, producto BDLJE, CC BY 4.0), simplificados sin huecos ni
  solapes: `src/diseno_asturias/geo/concejos.json` (52 KB) con `codigo_ine` de 33001 a 33078, nombre,
  trazado SVG, centroide y pares de concejos vecinos.
* Rejilla de teselas, un cuadrado por concejo (16 por 6, 11 KB): `concejos_teselas.json`. No hay
  colisiones y 156 de los 186 pares de vecinos reales quedan en celdas contiguas.
* `mapa_coloreado(..., geometria="real"|"teselas")`; los concejos se pasan con su `codigo_ine`. Sin
  `geometria` sigue aceptando trazados propios.
* Atribución a pie de mapa con la fórmula de la licencia del IGN: "Obra derivada de BDLJE Continua CC-BY
  4.0 ign.es" (el README anterior decía "© Instituto Geográfico Nacional de España", que no era la
  fórmula exigida). Una prueba falla si falta. Fuente y licencia en `geo/LEEME.md`.
* Accesibilidad: el mapa ya no se envuelve en `role="img"`. Cada concejo es un elemento de lista con
  nombre accesible (nombre, valor y clase) o un enlace si lleva `url`; la tabla alternativa se mantiene.
  El lienzo se desplaza en horizontal en pantallas estrechas (teselas de 26 px como mínimo).
* Vocabulario: *clase* para las bandas de valor del mapa (CSS `.clase--1` a `.clase--5`; `.tramo--N`
  sigue como alias) y *tramo* solo para los tramos de población.
* Las historias y la demostración usan los límites reales; los VALORES siguen siendo FICTICIOS y
  están marcados como tales. Historia nueva `teselas`.
* `scripts/geometria.py` regenera todo desde el IGN (`shapely` y `pyproj`, solo para regenerar).

Mapa interactivo de concejos (M2, M3 y M4 de la iteración 5b).

* `mapa_teselas`: un cuadrado por concejo sobre la rejilla real, cada uno un enlace a su ficha con
  nombre accesible (sin `role="img"`), de 28 px como mínimo. Hasta 5 indicadores en clases de valor;
  cuatro estados distintos de las clases, cada uno con texto y otra señal además del color: sin dato
  (`s/d`), datos insuficientes (`n/i`, rayado, `n` por debajo del mínimo), no evaluable (`n/e`) y borde
  discontinuo para concejos pequeños. Descripción textual generada (qué muestra, clase con más
  concejos, extremos, estados) y tabla alternativa por indicador. Sin JavaScript, un mapa por
  indicador apilados. Con `js/mapa_teselas.js` (2,8 KB comprimido): selector, panel con valor, `n` y
  fuente, resalte de los concejos del mismo tramo de población, flechas por la rejilla, anuncios
  `aria-live` y estado en el hash de la URL.
* `mapa_situacion`: miniatura con los 78 contornos reales y el concejo resaltado, texto alternativo
  propio (zona de Asturias y vecinos) y atribución del IGN a pie. Los trazados van en un `<symbol>`
  que se escribe una vez por página y cada miniatura lo reutiliza con `<use>`; menos de 60 KB por
  página.
* `embudo`: gráfico de embudo con límites de control al 95 % y 99,8 % calculados en Python (Poisson y
  binomial exactos, sobredispersión de Spiegelhalter), tabla alternativa y "X de Y evaluables", para
  reclamaciones por 10.000 habitantes y para la nota por tramo.
* Nuevos módulos `teselas.py` y `embudo.py`, y `geometria.situacion_texto`. Historias con datos
  FICTICIOS (incluye todos sin dato, `n` insuficiente, sin JavaScript y 320 px); el test runner de
  Storybook recorre con teclado las 78 teselas y comprueba el hash, el resalte y los avisos.
* CSS: 6,7 KB comprimidos en total (antes 5,3 KB).

## 0.2.0 (2026-12-21)

Siete componentes nuevos para las webs de la cartera (H1, H11, H12), cada uno con macro, variantes
en `historias/*.yaml` (33 historias nuevas, 83 en total), documentación y axe en verde a 320 y 1280 px.

* `tabla_filtrable`: filtros de año, entidad, materia y rango de importe, orden y paginación;
  funciona sin JavaScript (todas las filas visibles) y mejora con `js/tabla_filtrable.js`, que anuncia
  los resultados en una región `aria-live`.
* `buscador_concejo`: campo con `datalist` de los 78 concejos y lista de enlaces; `js/buscador_concejo.js`.
* `mapa_coloreado`: mapa SVG en 5 clases con leyenda, tabla alternativa ordenada y aviso de concejos
  pequeños. La geometría de las historias era FICTICIA; la real llegó en 0.3.0.
* `puntos_por_tramo`: diagrama de puntos con bandas, empates, mediana y "X de Y evaluables".
* `linea_temporal`: lista ordenada con fecha, hecho y fuente.
* `resumen_claro`: qué muestra, cifra clave, fecha y fuente, con etiqueta de IA opcional.
* `datos_descarga`: bloque "Datos" con CSV, JSON, fecha, responsable, licencia y diccionario.
* Ayudas Python `concejos.CONCEJOS`, `datos.lista_concejos` y `datos.cortes_por_quintiles`.
* Clases `.boton` y estilos de campos. Pares de contraste nuevos del mapa en `contraste.py`.
* CI (`.github/workflows/tests.yml`): ruff y pytest, y Storybook (build y axe), en push y pull request.
  No publica nada: la publicación espera la decisión R-4.
* El test runner de Storybook comprueba también el comportamiento con JavaScript de la tabla
  filtrable y del buscador.
* CSS: 5,3 KB comprimidos (21 KB sin comprimir). No se bajó de 12 KB sin comprimir: no es posible
  sin perder componentes; la medida del presupuesto sigue siendo el tamaño comprimido.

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
