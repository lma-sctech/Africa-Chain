// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { DirectoryCollection } from "@/lib/directory";
import { DirectoryListPage } from "./directory-list-page";

const labels = {
  home: "Accueil",
  title: "Annuaire",
  intro: "Organisations publiées et vérifiées.",
  searchLabel: "Rechercher",
  searchPlaceholder: "Nom ou ville",
  country: "Pays",
  allCountries: "Tous les pays",
  taxonomy: "Catégorie",
  allTaxonomies: "Toutes les catégories",
  term: "Type",
  allTerms: "Tous les types",
  applyFilters: "Appliquer",
  empty: "Aucune fiche publiée.",
  noResults: "Aucun résultat.",
  loadError: "Annuaire indisponible.",
  resultCount: "Nombre de fiches : 1",
  pagination: "Pagination",
  previous: "Précédent",
  next: "Suivant",
  pageStatus: "Page 1 sur 1",
  viewListing: "Consulter la fiche",
  verified: "Organisation vérifiée",
};

const listing = {
  legal_name: "Organisation test",
  display_name: "Organisation test",
  slug: "organisation-test",
  city: "Rabat",
  country: { code: "MA", label_fr: "Maroc", label_en: "Morocco", label_ar: "المغرب" },
  website: "",
  taxons: [],
  source_name: "",
  source_url: "",
  collected_at: null,
  is_verified: true,
  public_description: "Description publique.",
  published_at: null,
  updated_at: "2026-01-01T00:00:00Z",
};

function renderDirectory(collection: DirectoryCollection | null, query = "") {
  return render(
    <DirectoryListPage
      collection={collection}
      countries={[]}
      labels={labels}
      locale="fr"
      query={query}
      country=""
      taxonomy=""
      taxonomies={[]}
      term=""
    />,
  );
}

describe("DirectoryListPage", () => {
  it("renders a published listing and a detail link", () => {
    renderDirectory({ items: [listing], totalCount: 1, page: 1, pageSize: 12 });

    expect(screen.getByRole("heading", { name: "Annuaire" })).toBeInTheDocument();
    expect(screen.getByText("Organisation vérifiée")).toBeInTheDocument();
    expect(screen.getByText("Rabat, Maroc")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Consulter la fiche" })).toHaveAttribute(
      "href",
      "/fr/annuaire/organisation-test",
    );
  });

  it("distinguishes an empty directory from no search matches and an API error", () => {
    const empty = renderDirectory({ items: [], totalCount: 0, page: 1, pageSize: 12 });
    expect(screen.getByText("Aucune fiche publiée.")).toBeInTheDocument();
    empty.unmount();

    renderDirectory({ items: [], totalCount: 0, page: 1, pageSize: 12 }, "Rabat");
    expect(screen.getByText("Aucun résultat.")).toBeInTheDocument();
  });

  it("shows a clear error state when the directory API is unavailable", () => {
    renderDirectory(null);

    expect(screen.getByRole("alert")).toHaveTextContent("Annuaire indisponible.");
  });
});
