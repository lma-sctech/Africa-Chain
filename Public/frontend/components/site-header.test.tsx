// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { siteConfig } from "@/config/site";
import { SiteHeader } from "./site-header";

describe("SiteHeader", () => {
  it("affiche la marque, le slogan et un lien vers l’accueil de la langue", () => {
    render(
      <SiteHeader
        homeLabel="retour à l’accueil"
        languageLabel="Langue"
        locale="en"
        menuLabel="Menu"
        navigation={[{ href: "/en#reglementation", label: "Regulations" }]}
        navigationLabel="Main navigation"
        tagline="Connect · Inform · Facilitate"
      />,
    );

    const home = screen.getByRole("link", {
      name: new RegExp(`${siteConfig.name}.*Connect · Inform · Facilitate.*retour à l’accueil`),
    });
    expect(home).toHaveAttribute("href", "/en");
    expect(screen.getByText(siteConfig.name)).toBeInTheDocument();
    expect(screen.getByText("Connect · Inform · Facilitate")).toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: "Langue" })).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: "Regulations" })).toHaveLength(2);
  });
});
