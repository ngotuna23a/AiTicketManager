import { defineConfig } from 'vite';

export default defineConfig({
  envDir: false,
  envPrefix: ['VITE_API_BASE_URL', 'VITE_APP_VERSION'],
  server: { host: '127.0.0.1', port: 5173, strictPort: true },
});
