// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { HomeContent } from "@/lib/wagtail";
import { HomePage } from "./home-page";

const labels = {
  eyebrow: "Le hub logistique",
  title: "L’information logistique",
  description: "Réglementation, ressources et événements.",
  searchLabel: "Rechercher",
  searchPlaceholder: "Une ressource",
  searchButton: "Rechercher",
  quickAccess: "Explorer",
  regulations: "Réglementation",
  resources: "Ressources",
  glossary: "Glossaire",
  agenda: "Agenda",
  directory: "Annuaire",
  viewDirectory: "Parcourir l’annuaire",
  viewAll: "Tout voir",
  regulationsEmpty: "Pas encore de réglementation.",
  resourcesEmpty: "Pas encore de ressource.",
  glossaryEmpty: "Pas encore de terme.",
  agendaEmpty: "Pas encore d’événement.",
  directoryEmpty: "L’annuaire est en préparation.",
  loadError: "Rubrique indisponible.",
  source: "Source",
  location: "Lieu",
  resourceTypes: {
    guide: "Guide",
    template: "Modèle",
    report: "Rapport",
  },
};

const emptyCollection = { status: "loaded" as const, items: [] };
const emptyContent: HomeContent = {
  regulations: emptyCollection,
  resources: emptyCollection,
  glossary: emptyCollection,
  events: emptyCollection,
};

describe("HomePage", () => {
  it("renders a navigable home page and honest empty states", () => {
    render(<HomePage content={emptyContent} labels={labels} locale="fr" />);

    expect(
      screen.getByRole("heading", { level: 1, name: "L’information logistique" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("search")).toHaveAttribute("action", "/fr/recherche");
    expect(screen.getByText("Pas encore de réglementation.")).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Tout voir Réglementation" }),
    ).toHaveAttribute("href", "/fr/reglementation");
    expect(screen.getByText("L’annuaire est en préparation.")).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Parcourir l’annuaire" }),
    ).toHaveAttribute("href", "/fr/annuaire");
    expect(screen.getByRole("heading", { name: "Agenda" })).toHaveAttribute("id", "agenda-title");
  });

  it("shows a visible error instead of presenting an API failure as an empty result", () => {
    render(
      <HomePage
        content={{
          ...emptyContent,
          regulations: { status: "error", items: [] },
        }}
        labels={labels}
        locale="fr"
      />,
    );

    expect(screen.getByRole("alert")).toHaveTextContent("Rubrique indisponible.");
  });
});
