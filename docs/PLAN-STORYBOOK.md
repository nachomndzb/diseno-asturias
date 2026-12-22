# Plan: Storybook del sistema de diseño

Estado a 21-12-2026. Planifica Opus; ejecuta un agente Sonnet tarea a tarea, cada una en su rama y con su pull request; Opus revisa y fusiona.

## 1. Para qué

Hoy el catálogo es una sola página (`docs/demo/index.html`). Un Storybook da:

1. **Un catálogo navegable** de cada componente con sus variantes, para quien diseña y para los agentes que construyen las webs de los proyectos.
2. **Las comprobaciones que v0.1.0 dejó pendientes**, hechas componente a componente y en CI:
   - vista a 320 px;
   - accesibilidad automática con axe (WCAG 2.2 AA);
   - simulación de daltonismo;
   - regresión visual.
3. **Documentación viva:** tokens (color con su contraste, tipografía, espaciado) y uso de cada macro, generados desde el código.

## 2. Principio: una sola fuente de verdad

Los componentes son **macros Jinja** en `src/diseno_asturias/plantillas/macros.html`. Storybook no debe tener su propia copia en JavaScript, porque divergiría.

Por eso:

- Python renderiza cada macro con cada variante a HTML estático.
- Storybook (framework `@storybook/html-vite`) solo **muestra** ese HTML con el CSS real del paquete.
- Las variantes se definen una vez, en YAML, junto a las macros.

```
historias/*.yaml  ──python -m diseno_asturias.historias──▶  storybook/generado/<componente>/<variante>.html
                                                                      │
storybook/stories/*.stories.js  (generados, importan el HTML con ?raw) ◀┘
```

Contrapartida aceptada: los controles interactivos de Storybook (`args`) no cambian el HTML en vivo. Cada variante es una historia. Si más adelante hacen falta controles en vivo, se valora renderizar en el navegador con Nunjucks, pero solo con una prueba que compare su salida con la de Jinja.

Alternativa descartada por ahora: un catálogo propio en Python al estilo GOV.UK, sin Node. Es más simple, pero pierde los complementos de a11y, viewport, daltonismo y el test runner. Si Node en el repositorio resulta un problema, es el plan B.

## 3. Decisiones del responsable

| # | Decisión | Bloquea | Propuesta |
|---|---|---|---|
| D1 | Publicar el Storybook en GitHub Pages: hace falta repositorio público o un plan de pago | S7 | Público (solo código y datos FICTICIOS) |
| D2 | Regresión visual: capturas propias con Playwright guardadas en el repositorio (gratis) o un servicio como Chromatic (de pago) | S6 | Capturas propias |
| D3 | Versión de Node fijada para el repositorio | S1 | La LTS vigente, en `.nvmrc` |

## 4. Tareas

| # | Tarea | Qué entrega | Hecho cuando |
|---|---|---|---|
| S1 | **Andamiaje** | `storybook/` con `package.json` y lockfile, Storybook 9 (o la última estable) con `@storybook/html-vite` y los complementos `a11y`, `viewport`, `backgrounds` y `docs`. El CSS y las fuentes del paquete se cargan en `preview` desde `src/diseno_asturias/` (sin copiarlos a mano). `.nvmrc`. Node solo en esta carpeta; el paquete Python no depende de él | `npm ci && npm run storybook` abre un Storybook vacío con el CSS cargado; `npm run build-storybook` genera `storybook-static/` |
| S2 | **Variantes en YAML y renderizador** | `historias/<componente>.yaml` con las variantes de cada macro: los 12 componentes de v0.1.0 (icono, cabecera, aviso, aviso_provisional, etiqueta_ia, procedencia, cifra, tabla, estado, ficha_concejo, grafico, pie). Cada variante lleva nombre, descripción y argumentos, con datos marcados FICTICIOS. `python -m diseno_asturias.historias` renderiza cada una y genera los `*.stories.js` que la importan con `?raw` | Hay al menos una variante por macro y las variantes límite: tabla vacía, tabla de 200 filas, nombre largo de concejo, cifra negativa, "no evaluable", texto en asturiano con ḷ y ḥ. Una prueba en pytest falla si una macro no tiene historia |
| S3 | **Viewports y fondos** | Viewports propios: 320, 375, 768, 1024 y 1280 px. Fondos papel y blanco | Cada historia se ve a 320 px sin desbordar en horizontal. Se comprueba en S5 |
| S4 | **Documentación** | Página MDX de introducción (qué es, independencia, cómo instalar), página de tokens generada desde `tokens.css` (muestras de color con su contraste calculado por la misma función de las pruebas de Python, escalas tipográfica y de espaciado) y una página por componente con su uso en Jinja copiado de la macro | Las cifras de contraste de la página coinciden con las de `pytest` (misma fuente, exportada a JSON) |
| S5 | **Comprobaciones automáticas** | `@storybook/test-runner` con axe (etiquetas `wcag2a`, `wcag2aa`, `wcag21aa`, `wcag22aa`) en todas las historias, más una comprobación de que no hay desbordamiento horizontal a 320 px | `npm run test-storybook` en verde; una violación de axe rompe el CI |
| S6 | **Regresión visual** (según D2) | Capturas con Playwright de cada historia a 320 y 1280 px, guardadas en `storybook/capturas/`, comparadas en CI con umbral pequeño | Cambiar un token de color hace fallar la comparación; hay un comando para aceptar las capturas nuevas |
| S7 | **CI y publicación** | Workflow que, en cada PR, ejecuta pytest, el renderizador, el build de Storybook, el test runner y las capturas. En main, publica `storybook-static/` en GitHub Pages si D1 lo permite | El workflow está en verde en un PR de prueba; con D1 resuelta, la URL pública funciona |
| S8 | **Revisión manual** | Lista en `docs/REVISION-MANUAL.md`: VoiceOver (macOS e iOS) y NVDA sobre las historias de tabla, ficha y gráfico; daltonismo con el simulador de visión del complemento a11y (protanopía, deuteranopía, tritanopía, acromatopsia); zoom al 400 %. Resultado por componente | La lista está rellena para los 12 componentes, y lo que falle tiene una incidencia abierta |

Orden: S1 → S2 → (S3, S4 en paralelo) → S5 → S6 → S7 → S8. S8 la hace una persona; el agente prepara la lista y el simulador.

**Estado:** S6 hecha. Capturas en `storybook/capturas/` (generadas en Linux con la imagen de Playwright 1.66.1), umbral `threshold` 0,02 y `maxDiffPixelRatio` 0,1 %, comparación en el job `capturas` del CI. Detalle en `storybook/README.md`.

## 5. Reglas para el agente

- Las macros Jinja son la fuente de verdad: no se escribe HTML de componentes a mano en Storybook.
- Solo datos FICTICIOS, marcados como tales, en historias y capturas.
- Sin CDN: CSS, fuentes y JS salen del paquete.
- Node queda aislado en `storybook/`; `pip install` del paquete no lo necesita, y `storybook/node_modules` y `storybook-static/` van en `.gitignore`.
- `ruff check . && pytest` y `npm run test-storybook` en verde antes de cada PR.
- Commits en español terminados en `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`. Nada se publica sin D1.

## 6. Riesgos

| Riesgo | Mitigación |
|---|---|
| Divergencia entre la macro y lo que muestra Storybook | El HTML sale siempre del renderizador de Python, y una prueba exige historia por macro |
| Falsa seguridad con axe (detecta una parte de los problemas) | S8, la revisión manual con lectores de pantalla, sigue siendo obligatoria |
| Capturas frágiles por fuentes o por el antialiasing de cada sistema | Se generan en el contenedor del CI, con fuentes del paquete y un umbral pequeño |
| Peso de Node en un repositorio Python | Aislado en `storybook/`, con lockfile y versión fijada |
