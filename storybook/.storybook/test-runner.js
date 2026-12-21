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

// Comportamiento con JavaScript de tabla_filtrable y buscador_concejo (las historias "sin-js" no lo mejoran).
async function probarComportamiento(page, id) {
  const sinJs = id.endsWith('sin-js');
  if (id.startsWith('componentes-tabla-filtrable--')) {
    const caja = page.locator('#storybook-root [data-filtrable]').first();
    const filas = caja.locator('tbody tr');
    const total = await filas.count();
    const visibles = () => caja.locator('tbody tr:not([hidden])').count();
    const filtros = caja.locator('.filtrable__filtros');
    if (sinJs) {
      if ((await visibles()) !== total) throw new Error(`${id}: sin JS deben verse las ${total} filas`);
      if (await filtros.isVisible()) throw new Error(`${id}: sin JS los filtros no deben verse`);
      return;
    }
    if (total === 0) return;
    const tam = Number(await caja.getAttribute('data-por-pagina')) || 0;
    if (tam && (await visibles()) !== Math.min(tam, total)) throw new Error(`${id}: la página debería tener ${tam} filas`);
    const selector = caja.locator('select').first();
    if ((await selector.count()) && (await selector.locator('option').count()) > 1) {
      const antes = await caja.locator('.filtrable__resultados').textContent();
      await selector.selectOption({ index: 1 });
      const despues = await caja.locator('.filtrable__resultados').textContent();
      if (antes === despues) throw new Error(`${id}: la región aria-live no cambió al filtrar`);
      const valor = await selector.inputValue();
      const columna = await selector.getAttribute('data-col');
      for (const celda of await caja.locator(`tbody tr:not([hidden]) > *:nth-child(${Number(columna) + 1})`).allTextContents()) {
        if (celda.trim() !== valor) throw new Error(`${id}: fila fuera del filtro (${celda})`);
      }
      await caja.locator('[data-accion="quitar"]').click();
      if (tam === 0 && (await visibles()) !== total) throw new Error(`${id}: quitar los filtros no devuelve todas las filas`);
    }
    if (tam) {
      await caja.locator('.paginacion button', { hasText: 'Siguiente' }).click();
      if (!(await caja.locator('.filtrable__resultados').textContent()).includes('Página 2')) {
        throw new Error(`${id}: la región aria-live no anuncia la página 2`);
      }
    }
  }
  if (id.startsWith('componentes-buscador-de-concejo--') && !sinJs) {
    const caja = page.locator('#storybook-root [data-buscador]').first();
    const enlaces = await caja.locator('.buscador__lista li').count();
    if (enlaces > 1) {
      await caja.locator('input').fill((await caja.locator('.buscador__lista li').first().textContent()).trim());
      const n = await caja.locator('.buscador__lista li:not([hidden])').count();
      if (n === enlaces || n === 0) throw new Error(`${id}: el campo no filtra la lista (${n} de ${enlaces})`);
      await caja.locator('input').fill('');
    }
  }
}

export default {
  async preVisit(page) {
    await injectAxe(page);
  },
  async postVisit(page, context) {
    await probarComportamiento(page, context.id);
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
