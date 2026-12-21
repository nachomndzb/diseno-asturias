// Paso OPCIONAL de build: dibuja un gráfico ECharts a SVG en servidor (sin navegador).
// Uso: npm ci && node render.mjs opciones.json salida.svg [ancho] [alto]
// Las opciones son JSON de ECharts; el tema común es tema.json. El SVG sale con viewBox
// y sin ancho ni alto fijos para que se adapte al contenedor (CSS: width:100%).
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as echarts from "echarts";

const aqui = dirname(fileURLToPath(import.meta.url));
const [entrada, salida, ancho = "720", alto = "380"] = process.argv.slice(2);
if (!entrada || !salida) {
  console.error("Uso: node render.mjs opciones.json salida.svg [ancho] [alto]");
  process.exit(2);
}

echarts.registerTheme("asturias", JSON.parse(readFileSync(join(aqui, "tema.json"), "utf8")));
const opciones = { animation: false, ...JSON.parse(readFileSync(entrada, "utf8")) };
const grafico = echarts.init(null, "asturias", { renderer: "svg", ssr: true, width: +ancho, height: +alto });
grafico.setOption(opciones);
let svg = grafico.renderToSVGString();
grafico.dispose();

// Hace el SVG adaptable: conserva el viewBox y quita el tamaño fijo de la etiqueta raíz.
svg = svg.replace(/<svg([^>]*)>/, (_, atributos) => {
  let a = atributos.replace(/\s(width|height)="[^"]*"/g, "");
  if (!/viewBox=/.test(a)) a += ` viewBox="0 0 ${ancho} ${alto}"`;
  return `<svg${a}>`;
});
writeFileSync(salida, svg);
console.log(`${salida}: ${svg.length} bytes`);
