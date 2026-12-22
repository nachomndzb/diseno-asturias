// Una prueba por historia (no por página de documentación). El listado sale del propio build.
import { readFileSync } from 'node:fs';
import { test, expect } from '@playwright/test';

const indice = JSON.parse(readFileSync(new URL('../storybook-static/index.json', import.meta.url), 'utf8'));
const historias = Object.values(indice.entries).filter((e) => e.type === 'story');

for (const h of historias) {
  test(h.id, async ({ page }) => {
    await page.goto(`/iframe.html?id=${h.id}&viewMode=story`);
    await page.waitForSelector('#storybook-root > *');
    await page.evaluate(() => document.fonts.ready);
    await expect(page).toHaveScreenshot(`${h.id}.png`, { fullPage: true });
  });
}
