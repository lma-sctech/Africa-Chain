import { afterEach } from "vitest";

// Ajoute les assertions DOM (`toBeInTheDocument`, `toBeDisabled`…) à `expect`.
import "@testing-library/jest-dom/vitest";

// Sans `globals: true`, Testing Library ne démonte pas les rendus tout seul.
afterEach(async () => {
  if (typeof document !== "undefined") {
    const { cleanup } = await import("@testing-library/react");
    cleanup();
  }
});
