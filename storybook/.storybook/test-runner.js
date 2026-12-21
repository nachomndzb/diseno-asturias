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
      .filter((el) => !el.closest('[role="region"][tabindex="0"], .mapa-teselas__lienzo'))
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


// mapa_teselas: con JavaScript, un solo tab stop, recorrido con flechas de las 78 teselas, resalte del tramo,
// selector con aviso aria-live y estado en el hash; sin JavaScript, todo visible y todas las teselas enlaces.
async function probarTeselas(page, id) {
  const sinJs = id.endsWith('sin-js');
  const raiz = page.locator('#storybook-root [data-mapa-teselas]');
  const visibles = () => raiz.locator('[data-indicador]:not([hidden])');
  const total = await raiz.locator('[data-indicador]').count();
  if (sinJs) {
    if ((await visibles().count()) !== total || total < 2) throw new Error(`${id}: sin JS deben verse los ${total} mapas`);
    if (await raiz.locator('[data-controles]').isVisible()) throw new Error(`${id}: sin JS los controles no deben verse`);
    if ((await raiz.locator('.tesela[tabindex]').count()) !== 0) throw new Error(`${id}: sin JS no hay tab stop propio`);
    const enlaces = await raiz.locator('[data-indicador]').first().locator('a.tesela[href]').count();
    if (enlaces !== 78) throw new Error(`${id}: sin JS deben verse 78 enlaces por mapa, hay ${enlaces}`);
    for (const fig of await raiz.locator('[data-indicador]').all()) {
      if (!(await fig.locator('details').count()) || !(await fig.locator('.leyenda').isVisible())) {
        throw new Error(`${id}: cada mapa lleva su leyenda y su tabla`);
      }
    }
    await raiz.locator('[data-indicador]').first().locator('a.tesela').first().focus();
    await page.keyboard.press('Tab');
    const siguiente = await page.evaluate(() => document.activeElement.getAttribute('data-ine'));
    if (!siguiente) throw new Error(`${id}: sin JS Tab debe pasar a la tesela siguiente`);
    return;
  }
  if (!(await raiz.locator('[data-controles]').isVisible())) throw new Error(`${id}: con JS los controles deben verse`);
  if ((await visibles().count()) !== 1) throw new Error(`${id}: con JS se ve un solo mapa`);
  const fig = visibles().first();
  const teselas = fig.locator('a.tesela');
  if ((await teselas.count()) !== 78) throw new Error(`${id}: debe haber 78 teselas`);
  if ((await fig.locator('a.tesela[tabindex="0"]').count()) !== 1) throw new Error(`${id}: un solo tab stop de entrada al mapa`);
  if (await raiz.locator('[role="img"]').count()) throw new Error(`${id}: role="img" ocultaría los enlaces`);

  // Recorrido con teclado: fila a fila con Inicio, flecha derecha y flecha abajo; tienen que salir las 78.
  const vistos = new Set();
  const actual = () => page.evaluate(() => document.activeElement.getAttribute('data-ine'));
  await fig.locator('a.tesela[tabindex="0"]').focus();
  await page.keyboard.press('Control+Home');
  vistos.add(await actual());
  for (let fila = 0; fila < 40; fila++) {
    await page.keyboard.press('Home');
    vistos.add(await actual());
    for (let i = 0; i < 40; i++) {
      const antes = await actual();
      await page.keyboard.press('ArrowRight');
      const despues = await actual();
      if (despues === antes) break;
      vistos.add(despues);
    }
    const antes = await actual();
    await page.keyboard.press('ArrowDown');
    if ((await actual()) === antes) break;
    vistos.add(await actual());
  }
  if (vistos.size !== 78) throw new Error(`${id}: el teclado recorrió ${vistos.size} de 78 teselas`);
  // y de vuelta por las flechas contrarias hasta la primera
  await page.keyboard.press('Control+End');
  const ultima = await actual();
  await page.keyboard.press('ArrowRight');
  if ((await actual()) !== ultima) throw new Error(`${id}: la flecha derecha no debe salir por el final`);
  await page.keyboard.press('ArrowLeft');
  if ((await actual()) === ultima) throw new Error(`${id}: la flecha izquierda debe moverse`);
  if ((await fig.locator('a.tesela[tabindex="0"]').count()) !== 1) throw new Error(`${id}: sigue habiendo un solo tab stop`);

  // El panel muestra el concejo enfocado.
  const nombre = await page.evaluate(() => document.activeElement.getAttribute('data-nombre'));
  const panel = await raiz.locator('[data-panel-texto]').textContent();
  if (!panel.includes(nombre) || !panel.includes('Fuente:')) throw new Error(`${id}: el panel no muestra ${nombre} y su fuente: ${panel}`);

  // Espacio resalta los concejos de su mismo tramo de población, sin apagar los demás; Escape lo quita.
  const vivo = raiz.locator('[data-vivo]');
  await page.keyboard.press(' ');
  const tramo = await page.evaluate(() => document.activeElement.getAttribute('data-tramo'));
  const mismos = await fig.locator(`a.tesela[data-tramo="${tramo}"]`).count();
  const resaltados = await fig.locator('a.tesela.tesela--mismo').count();
  if (tramo && resaltados !== mismos) throw new Error(`${id}: resaltados ${resaltados} de ${mismos} del mismo tramo`);
  if (tramo && (await fig.locator('a.tesela.tesela--elegida').count()) !== 1) throw new Error(`${id}: debe haber una tesela elegida`);
  if (resaltados >= 78) throw new Error(`${id}: el resalte no debe apagar ni cubrir todos los demás`);
  if (tramo && !(await vivo.textContent()).includes(`Resaltados ${mismos} concejos`)) {
    throw new Error(`${id}: la región aria-live no anuncia el resalte`);
  }
  await page.keyboard.press('Escape');
  if ((await fig.locator('a.tesela.tesela--mismo').count()) !== 0) throw new Error(`${id}: Escape no quitó el resalte`);

  // Selector de indicador: cambia el mapa y lo anuncia.
  const radios = raiz.locator('[data-selector] input[type="radio"]');
  const n = await radios.count();
  if (n > 1) {
    await radios.nth(1).check();
    if ((await visibles().count()) !== 1) throw new Error(`${id}: al cambiar de indicador debe verse un solo mapa`);
    const anuncio = await visibles().first().getAttribute('data-anuncio');
    if ((await vivo.textContent()) !== anuncio) throw new Error(`${id}: la región aria-live no anuncia el indicador`);
    if ((await visibles().first().locator('a.tesela[tabindex="0"]').count()) !== 1) throw new Error(`${id}: un tab stop tras cambiar`);
    await radios.nth(0).check();
  }
  // Tab sale del mapa.
  await visibles().first().locator('a.tesela[tabindex="0"]').focus();
  await page.keyboard.press('Tab');
  if (await page.evaluate(() => !!document.activeElement.closest('ul.teselas'))) throw new Error(`${id}: Tab debe salir del mapa`);

  if (id.endsWith('con-hash')) {
    // El estado vive en el hash de la URL.
    await visibles().first().locator('a.tesela').nth(10).focus();
    await page.keyboard.press(' ');
    const hash = await page.evaluate(() => location.hash);
    if (!/tramo=t\d/.test(hash) || !/concejo=\d{5}/.test(hash)) throw new Error(`${id}: el hash no guarda el resalte (${hash})`);
    await radios.nth(1).check();
    if (!(await page.evaluate(() => location.hash)).includes('indicador=')) throw new Error(`${id}: el hash no guarda el indicador`);
    await page.evaluate(() => { location.hash = '#indicador=' + document.querySelectorAll('[data-indicador]')[2].dataset.indicador + '&tramo=t2'; });
    await page.waitForTimeout(100);
    const clave = await visibles().first().getAttribute('data-indicador');
    const tercero = await raiz.locator('[data-indicador]').nth(2).getAttribute('data-indicador');
    if (clave !== tercero) throw new Error(`${id}: el hash no cambió el indicador (${clave})`);
    if ((await visibles().first().locator('a.tesela--mismo').count()) === 0) throw new Error(`${id}: el hash no resaltó el tramo`);
    await page.evaluate(() => { history.replaceState(null, '', location.pathname + location.search); });
  } else {
    // Intro abre la ficha (enlace nativo).
    await visibles().first().locator('a.tesela[tabindex="0"]').focus();
    await page.keyboard.press('Enter');
    await page.waitForTimeout(50);
    if (!(await page.evaluate(() => location.hash)).startsWith('#ficha-')) throw new Error(`${id}: Intro debe abrir la ficha`);
    await page.evaluate(() => { history.replaceState(null, '', location.pathname + location.search); });
  }
}

// Cada tesela mide 24 px CSS como mínimo, también a 320 px (el mapa se desplaza en horizontal).
async function medirTeselas(page, id) {
  const peque = await page.evaluate(() => [...document.querySelectorAll('#storybook-root a.tesela')]
    .filter((a) => a.offsetParent !== null)
    .map((a) => a.getBoundingClientRect())
    .filter((r) => r.width < 24 || r.height < 24).length);
  if (peque) throw new Error(`${id}: ${peque} teselas miden menos de 24 px`);
}

// mapa_situacion: el contorno resaltado se dibuja y todo use apunta a un trazado que existe.
async function probarSituacion(page, id) {
  const ok = await page.evaluate(() => {
    const raiz = document.querySelector('#storybook-root');
    const usos = [...raiz.querySelectorAll('svg.situacion use, .situacion use')];
    const existen = usos.every((u) => document.getElementById(u.getAttribute('href').slice(1)));
    const resalte = raiz.querySelector('.situacion__resalte');
    const caja = resalte.getBoundingClientRect();
    return { existen, dibujado: caja.width > 0 && caja.height > 0, trazados: raiz.querySelectorAll('symbol path').length };
  });
  if (!ok.existen || !ok.dibujado || ok.trazados !== 78) throw new Error(`${id}: miniatura mal dibujada ${JSON.stringify(ok)}`);
}

export default {
  async preVisit(page) {
    await injectAxe(page);
  },
  async postVisit(page, context) {
    await probarComportamiento(page, context.id);
    if (context.id.startsWith('componentes-mapa-de-teselas--')) await probarTeselas(page, context.id);
    if (context.id.startsWith('componentes-mapa-de-situacion--')) await probarSituacion(page, context.id);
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
    if (context.id.startsWith('componentes-mapa-de-teselas--')) await medirTeselas(page, context.id);
    const medida = await desbordamiento(page);
    if (medida.documento > medida.ancho || medida.cuerpo > medida.ancho) {
      throw new Error(
        `Desbordamiento horizontal a 320 px en ${context.id}: documento ${medida.documento} px, ` +
          `cuerpo ${medida.cuerpo} px, ventana ${medida.ancho} px. Elementos: ${medida.culpables.join(', ')}`,
      );
    }
  },
};
