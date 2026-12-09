import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Build is asset-only (no server at build time); data.json and charts/
// are read from public/ at runtime so every figure traces to
// outputs/benchmark_metrics.json via the export pipeline.
export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
  build: { outDir: "dist", assetsDir: "assets" },
});
