// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StandardPage } from "./standard-page";

describe("StandardPage", () => {
  it("affiche le titre en h1 et l’introduction", () => {
    render(<StandardPage intro="Texte d’introduction" title="Titre Wagtail" />);
    expect(screen.getByRole("heading", { level: 1, name: "Titre Wagtail" })).toBeInTheDocument();
    expect(screen.getByText("Texte d’introduction")).toBeInTheDocument();
  });
});
