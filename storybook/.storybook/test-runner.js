// Comprobaciones automáticas sobre cada historia del build servido en local:
// 1. axe con WCAG 2.0 A y AA, 2.1 AA y 2.2 AA, a 1280 px y a 320 px.
// 2. Ningún desbordamiento horizontal a 320 px.
// axe detecta solo una parte de los problemas: la revisión manual (S8) sigue siendo necesaria.
import { checkA11y, injectAxe } from 'axe-playwright';

const ETIQUETAS = ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'];
const ANCHOS = [
  { width: 1280, height: 800 },
  { width: 320, height: 640 },
];

async function desbordamiento(page) {
  return page.evaluate(() => {
    const ancho = document.documentElement.clientWidth;
    const culpables = [...document.querySelectorAll('#storybook-root *')]
      .filter((el) => el.getBoundingClientRect().right > ancho + 0.5)
      .filter((el) => !el.closest('[role="region"][tabindex="0"]'))
      .slice(0, 5)
      .map((el) => `${el.tagName.toLowerCase()}.${el.className}`);
    return {
      ancho,
      documento: document.documentElement.scrollWidth,
      cuerpo: document.body.scrollWidth,
      culpables,
    };
  });
}

export default {
  async preVisit(page) {
    await injectAxe(page);
  },
  async postVisit(page, context) {
    for (const tam of ANCHOS) {
      await page.setViewportSize(tam);
      await page.waitForTimeout(100);
      await checkA11y(page, '#storybook-root', {
        axeOptions: { runOnly: { type: 'tag', values: ETIQUETAS } },
        detailedReport: true,
        verbose: false,
        detailedReportOptions: { html: true },
      });
    }
    await page.setViewportSize({ width: 320, height: 640 });
    await page.waitForTimeout(100);
    const medida = await desbordamiento(page);
    if (medida.documento > medida.ancho || medida.cuerpo > medida.ancho) {
      throw new Error(
        `Desbordamiento horizontal a 320 px en ${context.id}: documento ${medida.documento} px, ` +
          `cuerpo ${medida.cuerpo} px, ventana ${medida.ancho} px. Elementos: ${medida.culpables.join(', ')}`,
      );
    }
  },
};
