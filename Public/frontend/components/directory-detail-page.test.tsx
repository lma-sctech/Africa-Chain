// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { DirectoryListing } from "@/lib/directory";
import { DirectoryDetailPage } from "./directory-detail-page";

const labels = {
  back: "Retour à l’annuaire",
  verified: "Organisation vérifiée",
  country: "Pays",
  city: "Ville",
  website: "Site web",
  source: "Source",
  sourceLink: "Consulter la source",
  claim: "Revendiquer cette fiche",
  categories: "Activités et catégories",
};

const listing: DirectoryListing = {
  legal_name: "Organisation test",
  display_name: "Organisation test",
  slug: "organisation-test",
  city: "Rabat",
  country: { code: "MA", label_fr: "Maroc", label_en: "Morocco", label_ar: "المغرب" },
  website: "https://example.test/",
  taxons: [],
  source_name: "Registre public",
  source_url: "javascript:alert(1)",
  collected_at: null,
  is_verified: true,
  public_description: "Description publique.",
  published_at: null,
  updated_at: "2026-01-01T00:00:00Z",
};

describe("DirectoryDetailPage", () => {
  it("renders organization details and only safe external URLs", () => {
    render(<DirectoryDetailPage labels={labels} listing={listing} locale="fr" />);

    expect(screen.getByRole("heading", { name: "Organisation test" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Retour à l’annuaire" })).toHaveAttribute(
      "href",
      "/fr/annuaire",
    );
    expect(screen.getByRole("link", { name: "https://example.test/" })).toHaveAttribute(
      "rel",
      "noopener noreferrer",
    );
    expect(screen.queryByRole("link", { name: "Consulter la source" })).toBeNull();
  });
});
