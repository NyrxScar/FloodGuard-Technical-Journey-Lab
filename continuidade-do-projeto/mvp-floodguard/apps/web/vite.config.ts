import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
  build: {
    rollupOptions: {
      output: {
        // Separa as bibliotecas do código do app: o bundle único passava de
        // 500 kB (aviso do Vite) e qualquer mudança no app invalidava o cache
        // das libs no navegador.
        manualChunks(id: string) {
          if (!id.includes("node_modules")) return undefined;
          if (id.includes("leaflet")) return "vendor-mapa";
          if (/[\\/]node_modules[\\/](react|react-dom|react-router|react-router-dom|scheduler)[\\/]/.test(id)) return "vendor-react";
          return "vendor";
        },
      },
    },
  },
});
