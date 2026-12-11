// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { LanguageSwitcher } from "./language-switcher";

describe("LanguageSwitcher", () => {
  it("propose les trois langues avec hrefLang et marque la langue courante", () => {
    render(<LanguageSwitcher current="ar" label="Langue" />);

    const links = screen.getAllByRole("link");
    expect(links).toHaveLength(3);
    expect(links.map((link) => link.getAttribute("hrefLang"))).toEqual(["fr", "ar", "en"]);
    expect(screen.getByRole("link", { name: "العربية" })).toHaveAttribute("aria-current", "true");
    expect(screen.getByRole("link", { name: "Français" })).not.toHaveAttribute("aria-current");
    expect(screen.getByRole("navigation", { name: "Langue" })).toBeInTheDocument();
  });
});
