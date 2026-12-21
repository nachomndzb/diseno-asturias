import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const aqui = dirname(fileURLToPath(import.meta.url));
const raizRepo = resolve(aqui, '..', '..');

/** @type {import('@storybook/html-vite').StorybookConfig} */
export default {
  framework: '@storybook/html-vite',
  stories: ['../docs/*.mdx', '../generado/docs/*.mdx', '../stories/*.stories.js'],
  addons: ['@storybook/addon-a11y', '@storybook/addon-docs'],
  core: { disableTelemetry: true },
  // El CSS y las fuentes se leen del paquete Python, fuera de storybook/.
  viteFinal: async (config) => {
    config.server = config.server ?? {};
    config.server.fs = { ...(config.server.fs ?? {}), allow: [raizRepo] };
    return config;
  },
};
