import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  base: '/assets/demo_hospitality/frontend/',
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  build: {
    outDir: '../demo_hospitality/public/frontend',
    emptyOutDir: true,
    target: 'es2018',
    sourcemap: false,
    cssCodeSplit: true,
    rollupOptions: {
      input: {
        landing: fileURLToPath(new URL('./src/landing/main.js', import.meta.url)),
        'demo-login': fileURLToPath(new URL('./src/login/main.js', import.meta.url)),
      },
      output: {
        entryFileNames: 'assets/[name].js',
        chunkFileNames: 'assets/[name]-[hash].js',
        assetFileNames: 'assets/[name][extname]',
        manualChunks: {
          vendor: ['vue'],
        },
      },
    },
  },
  test: {
    environment: 'jsdom',
    include: ['tests/**/*.test.js'],
  },
})
