# Storybook del sistema de diseño

Solo muestra el HTML que renderizan las macros Jinja del paquete (ver `docs/PLAN-STORYBOOK.md`).

```
npm ci
npm run build-storybook   # genera storybook-static/ (necesita Python con el paquete instalado)
npm run test-storybook    # axe a 320 y 1280 px y sin desbordamiento horizontal
```

## Regresión visual (capturas)

Cada historia se captura a 320 y 1280 px (página completa) con Playwright y se compara con la
captura de referencia guardada en `storybook/capturas/` (`<id-de-historia>-<ancho>.png`).

| Orden | Qué hace |
|---|---|
| `npm run capturas` | Compara con las de referencia (necesita Linux; ver abajo). Si falla, deja las diferencias en `resultados-capturas/` y un informe en `informe-capturas/`. |
| `npm run capturas:docker` | Igual, dentro de Docker. Es lo que hay que usar en macOS y Windows. |
| `npm run capturas:actualizar` | Docker: reescribe las capturas de referencia. |
| `npm run capturas:aceptar` | Reescribe las de referencia en la máquina actual. Solo debe ejecutarse en Linux (lo hace el CI). |

Todas necesitan `storybook-static/` construido antes (`npm run build-storybook`).

### Por qué Linux y Docker

La tipografía se dibuja distinta en macOS, Windows y Linux, así que una captura hecha en un
portátil no coincide con la del CI. Las de referencia se generan siempre en Linux, con la imagen
oficial `mcr.microsoft.com/playwright:v1.66.1-noble`, que fija el mismo Chromium que usa el CI.
La versión de la imagen debe coincidir con la de `playwright` y `@playwright/test` en
`package.json` (1.66.1): al subir una, hay que subir las tres (también en
`docker-capturas.sh`, `.github/workflows/tests.yml` y `.github/workflows/capturas-actualizar.yml`)
y regenerar todas las capturas.

### Dos formas de actualizar las capturas de referencia

1. **Con Docker, en local:** `npm run build-storybook && npm run capturas:actualizar`, revisar
   las imágenes cambiadas con `git diff --stat` y confirmarlas.
2. **Sin Docker, en GitHub:** pestaña Actions, workflow "Actualizar capturas", "Run workflow"
   eligiendo la rama del pull request. Genera las capturas en Linux con la misma imagen, las
   sube como artefacto `capturas` y, con la casilla "confirmar" (por defecto), las guarda en un
   commit de esa rama. Ese commit lo hace `GITHUB_TOKEN`, que no lanza el CI por sí solo: sube
   después otro commit o ciérralo y ábrelo de nuevo para que corran las pruebas.

Antes de aceptar capturas nuevas, mira cada imagen cambiada: el cambio debe ser el que querías.

### Umbral

Dos ajustes en `playwright.config.js`:

- `threshold: 0.02` (distancia de color por píxel, de 0 a 1; el valor por defecto de Playwright es
  0,2). Con 0,2 un cambio sutil de tono de un token (por ejemplo `--acento` de `#0b3d6e` a
  `#0b4d7e`) pasaba sin detectarse: lo comprobamos en este mismo PR. Con 0,02 se detecta.
- `maxDiffPixelRatio: 0.001`: una captura falla si más del 0,1 % de sus píxeles difieren. En el
  mismo entorno Linux el resultado es casi determinista (animaciones desactivadas,
  `prefers-reduced-motion`, espera a `document.fonts.ready`), así que el margen solo cubre el
  suavizado de bordes. Más alto (1 %) dejaría pasar cambios reales en componentes pequeños dentro
  de una página larga.

En el CI, si la comparación falla, el artefacto `capturas-diferencias` contiene, por cada
historia, la captura esperada, la actual y la imagen de diferencias (`-diff.png`), además del
informe HTML de Playwright.

Todo el contenido de las historias es FICTICIO y no se carga nada de CDN.
