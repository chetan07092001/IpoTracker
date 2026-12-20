import { existsSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const SNAPSHOT = fileURLToPath(new URL('../data/ipos.json', import.meta.url))

// Serves ../data/ipos.json at /data/ipos.json in dev and copies it into the build,
// so the app always reads the same static file it reads in production.
function ipoSnapshot() {
  return {
    name: 'ipo-snapshot',
    configureServer(server) {
      server.middlewares.use('/data/ipos.json', (_req, res) => {
        if (!existsSync(SNAPSHOT)) {
          res.statusCode = 404
          res.end('data/ipos.json not found. Run the collector: cd backend && python -m app.collector')
          return
        }
        res.setHeader('Content-Type', 'application/json; charset=utf-8')
        res.end(readFileSync(SNAPSHOT))
      })
    },
    generateBundle() {
      if (!existsSync(SNAPSHOT)) {
        this.error('data/ipos.json not found. Run the collector before building.')
      }
      this.emitFile({ type: 'asset', fileName: 'data/ipos.json', source: readFileSync(SNAPSHOT) })
    },
  }
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), ipoSnapshot()],
  // Relative base so the build works at any GitHub Pages path (/<repo>/) without configuration.
  base: './',
})
