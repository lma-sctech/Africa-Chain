// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("next-intl/server", () => ({
  getTranslations: vi.fn(async () => () => "Chargement des contenus…"),
}));

import ContentLoading from "./loading";

describe("CMS route loading state", () => {
  it("announces loading accessibly and renders a reduced-motion-friendly skeleton", async () => {
    render(await ContentLoading());

    expect(screen.getByRole("status")).toHaveTextContent("Chargement des contenus…");
    expect(screen.getByRole("main")).toHaveAttribute("aria-busy", "true");
    expect(document.querySelector(".motion-reduce\\:animate-none")).toBeInTheDocument();
  });
});
