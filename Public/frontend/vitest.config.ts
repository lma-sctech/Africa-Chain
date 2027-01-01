import path from "node:path";
import { defineConfig } from "vitest/config";

export default defineConfig({
  // Le tsconfig garde `jsx: preserve` pour Next.js ; Vitest compile le JSX lui-même.
  esbuild: { jsx: "automatic" },
  resolve: {
    alias: { "@": path.resolve(__dirname) },
  },
  test: {
    include: ["**/*.test.{ts,tsx}"],
    exclude: ["node_modules/**", ".next/**"],
    // Les tests de composants (.tsx) déclarent `@vitest-environment jsdom` en tête de fichier.
    setupFiles: ["./vitest.setup.ts"],
  },
});
