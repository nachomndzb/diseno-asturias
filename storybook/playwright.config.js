// Regresión visual (S6): una captura por historia y ancho, comparada con la de storybook/capturas/.
// Las capturas de referencia se generan SOLO en Linux, con la imagen oficial de Playwright
// (ver npm run capturas:actualizar y el README): la tipografía cambia entre sistemas.
import { defineConfig } from '@playwright/test';

const PUERTO = 6008;

export default defineConfig({
  testDir: './pruebas-visuales',
  snapshotPathTemplate: 'capturas/{arg}-{projectName}{ext}',
  outputDir: 'resultados-capturas',
  reporter: [['list'], ['html', { open: 'never', outputFolder: 'informe-capturas' }]],
  fullyParallel: true,
  retries: 0,
  forbidOnly: !!process.env.CI,
  expect: {
    toHaveScreenshot: {
      // Color: distancia mínima por píxel (0 a 1; Playwright usa 0,2 por defecto, que deja pasar
      // cambios sutiles de tono). Con 0,02 se detecta un cambio de token de color pequeño.
      threshold: 0.02,
      // Y hasta un 0,1 % de píxeles distintos: absorbe el suavizado de bordes entre ejecuciones.
      maxDiffPixelRatio: 0.001,
      animations: 'disabled',
      caret: 'hide',
    },
  },
  use: { baseURL: `http://127.0.0.1:${PUERTO}`, reducedMotion: 'reduce' },
  projects: [
    { name: '320', use: { viewport: { width: 320, height: 640 } } },
    { name: '1280', use: { viewport: { width: 1280, height: 800 } } },
  ],
  webServer: {
    command: `npx http-server storybook-static -p ${PUERTO} -a 127.0.0.1 --silent`,
    url: `http://127.0.0.1:${PUERTO}`,
    reuseExistingServer: !process.env.CI,
  },
});
