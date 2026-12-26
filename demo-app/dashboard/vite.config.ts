import { defineConfig } from 'vite'

// この Mac の中だけで待ち受ける
export default defineConfig({
  server: { host: '127.0.0.1', port: 5173, strictPort: true },
})
