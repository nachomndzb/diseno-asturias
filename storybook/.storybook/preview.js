// El CSS sale del paquete Python (src/diseno_asturias/css), sin copiarlo a mano. Sin CDN.
import '../../src/diseno_asturias/css/fuentes.css';
import '../../src/diseno_asturias/css/tokens.css';
import '../../src/diseno_asturias/css/base.css';
import '../../src/diseno_asturias/css/componentes.css';

// Mejoras opcionales con JavaScript: las historias las aplican salvo las marcadas sin_js.
import '../../src/diseno_asturias/js/tabla_filtrable.js';
import '../../src/diseno_asturias/js/buscador_concejo.js';
import '../../src/diseno_asturias/js/mapa_teselas.js';

document.documentElement.lang = 'es';

const mejorar = (historia, contexto) => {
  const caja = document.createElement('div');
  const html = historia();
  if (typeof html === 'string') caja.innerHTML = html;
  else caja.appendChild(html);
  if (!contexto.parameters.sinJs) {
    window.disenoTablaFiltrable(caja);
    window.disenoBuscadorConcejo(caja);
    window.disenoMapaTeselas(caja);
  }
  return caja;
};

/** @type {import('@storybook/html-vite').Preview} */
export default {
  tags: ['autodocs'],
  decorators: [mejorar],
  parameters: {
    layout: 'padded',
    // Anchos de prueba del sistema. 320 px es el mínimo: nada puede desbordar en horizontal.
    viewport: {
      options: {
        movil320: { name: 'Móvil pequeño 320', styles: { width: '320px', height: '640px' }, type: 'mobile' },
        movil375: { name: 'Móvil 375', styles: { width: '375px', height: '667px' }, type: 'mobile' },
        tableta768: { name: 'Tableta 768', styles: { width: '768px', height: '1024px' }, type: 'tablet' },
        escritorio1024: { name: 'Escritorio 1024', styles: { width: '1024px', height: '768px' }, type: 'desktop' },
        escritorio1280: { name: 'Escritorio 1280', styles: { width: '1280px', height: '800px' }, type: 'desktop' },
      },
    },
    // Los dos fondos reales del sistema: papel (por defecto) y blanco.
    backgrounds: {
      options: {
        papel: { name: 'Papel', value: '#fbf8f1' },
        blanco: { name: 'Blanco', value: '#ffffff' },
      },
    },
  },
  initialGlobals: {
    backgrounds: { value: 'papel' },
  },
};
