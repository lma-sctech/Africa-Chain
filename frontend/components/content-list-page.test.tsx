// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { PaginatedContentCollection } from "@/lib/wagtail";
import { ContentListPage } from "./content-list-page";

const labels = {
  home: "Accueil",
  intro: "Parcourez les contenus.",
  empty: "Aucun contenu.",
  noResults: "Aucun résultat.",
  loadError: "Rubrique indisponible.",
  searchLabel: "Rechercher dans cette rubrique",
  searchPlaceholder: "Saisir un ou plusieurs mots",
  searchButton: "Rechercher",
  themeLabel: "Thème",
  allThemes: "Tous les thèmes",
  imageUnavailable: "Image indisponible.",
  imageCredit: "Crédit de l’image",
  source: "Source",
  location: "Lieu",
  resourceTypes: {
    guide: "Guide pratique",
    template: "Modèle de document",
    report: "Étude ou rapport",
  },
  previous: "Précédent",
  next: "Suivant",
  paginationLabel: "Pagination",
  pageStatus: "Page 2 sur 3",
};

const collection: PaginatedContentCollection = {
  totalCount: 25,
  page: 2,
  pageSize: 12,
  items: [
    {
      id: 8,
      title: "Règle de test",
      intro: "Un résumé éditorial.",
      meta: {
        type: "cms.RegulationPage",
        slug: "regle-de-test",
      },
    },
  ],
};

describe("ContentListPage", () => {
  it("renders localized content and working pagination links", () => {
    render(
      <ContentListPage
        collection={collection}
        labels={labels}
        locale="fr"
        section="regulations"
        title="Réglementation"
        query="transport"
      />,
    );

    expect(
      screen.getByRole("heading", { level: 1, name: "Réglementation" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Règle de test" })).toHaveAttribute(
      "href",
      "/fr/regle-de-test",
    );
    expect(screen.getByRole("link", { name: "Précédent" })).toHaveAttribute(
      "href",
      "/fr/reglementation?q=transport&page=1",
    );
    expect(screen.getByRole("link", { name: "Suivant" })).toHaveAttribute(
      "href",
      "/fr/reglementation?q=transport&page=3",
    );
    expect(screen.getByText("Page 2 sur 3")).toBeInTheDocument();
    expect(screen.getByRole("search")).toHaveAttribute("action", "/fr/reglementation");
    expect(screen.getByRole("searchbox")).toHaveValue("transport");
  });

  it("shows a clear error state and hides pagination when CMS is unavailable", () => {
    render(
      <ContentListPage
        collection={null}
        labels={labels}
        locale="fr"
        section="resources"
        title="Ressources"
        query=""
      />,
    );

    expect(screen.getByRole("alert")).toHaveTextContent("Rubrique indisponible.");
    expect(screen.queryByRole("navigation", { name: "Pagination" })).toBeNull();
  });

  it("renders the API-backed theme filter and preserves it in pagination", () => {
    render(
      <ContentListPage
        collection={collection}
        labels={labels}
        locale="fr"
        section="regulations"
        title="Réglementation"
        query="transport"
        theme="commerce"
        themes={[{ slug: "commerce", label: "Commerce" }]}
      />,
    );

    expect(screen.getByRole("combobox", { name: "Thème" })).toHaveValue("commerce");
    expect(screen.getByRole("link", { name: "Suivant" })).toHaveAttribute(
      "href",
      "/fr/reglementation?q=transport&theme=commerce&page=3",
    );
  });

  it("shows the publication date for NewsPage items", () => {
    const { container } = render(
      <ContentListPage
        collection={{
          ...collection,
          items: [
            {
              id: 10,
              title: "Actualité",
              intro: "Résumé.",
              cover_image_rendition: {
                url: "/media/images/news.fill-1200x675.jpg",
                full_url: "https://media.example.test/news.jpg",
                width: 1200,
                height: 675,
                alt: "Photo d’actualité",
              },
              cover_image_alt: "Illustration de l’actualité",
              meta: {
                type: "cms.NewsPage",
                slug: "actualite",
                first_published_at: "2026-05-01T10:00:00Z",
              },
            },
          ],
        }}
        labels={labels}
        locale="fr"
        section="news"
        title="Actualités"
        query=""
      />,
    );

    expect(container.querySelector("time")).toHaveAttribute(
      "dateTime",
      "2026-05-01T10:00:00Z",
    );
    expect(
      screen.getByRole("img", { name: "Illustration de l’actualité" }),
    ).toHaveAttribute("src", "https://media.example.test/news.jpg");
  });

  it("shows the editorial resource type for resource listings", () => {
    render(
      <ContentListPage
        collection={{
          ...collection,
          items: [
            {
              id: 9,
              title: "Guide test",
              intro: "Résumé du guide.",
              resource_type: "guide",
              meta: { type: "cms.ResourcePage", slug: "guide-test" },
            },
          ],
        }}
        labels={labels}
        locale="fr"
        section="resources"
        title="Ressources"
        query=""
      />,
    );

    expect(screen.getByText("Guide pratique")).toBeInTheDocument();
  });

  it("distinguishes an empty section from a search with no matches", () => {
    render(
      <ContentListPage
        collection={{ items: [], totalCount: 0, page: 1, pageSize: 12 }}
        labels={labels}
        locale="fr"
        section="glossary"
        title="Glossaire"
        query="transport"
      />,
    );

    expect(screen.getByText("Aucun résultat.")).toBeInTheDocument();
  });
});
