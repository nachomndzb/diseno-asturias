// El CSS sale del paquete Python (src/diseno_asturias/css), sin copiarlo a mano. Sin CDN.
import '../../src/diseno_asturias/css/fuentes.css';
import '../../src/diseno_asturias/css/tokens.css';
import '../../src/diseno_asturias/css/base.css';
import '../../src/diseno_asturias/css/componentes.css';

document.documentElement.lang = 'es';

/** @type {import('@storybook/html-vite').Preview} */
export default {
  tags: ['autodocs'],
  parameters: {
    layout: 'padded',
  },
};
