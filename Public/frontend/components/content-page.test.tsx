// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { WagtailContentPage } from "@/lib/wagtail";
import { ContentPage } from "./content-page";

const labels = {
  home: "Retour à l’accueil",
  standard: "Page",
  regulation: "Réglementation",
  resource: "Ressource",
  glossary: "Glossaire",
  event: "Événement",
  news: "Actualité",
  source: "Source",
  date: "Date",
  openSource: "Consulter la source",
  resourceLink: "Ouvrir la ressource",
  registrationLink: "Informations et inscription",
  location: "Lieu",
  imageUnavailable: "Image indisponible.",
  imageCredit: "Crédit de l’image",
};

const regulationPage: WagtailContentPage = {
  id: 8,
  title: "Règle test",
  intro: "Résumé de la règle.",
  source_name: "Autorité",
  source_url: "https://example.test/texte",
  issue_date: "2026-01-15",
  meta: {
    type: "cms.RegulationPage",
    slug: "regle-test",
    locale: "fr",
  },
};

describe("ContentPage", () => {
  it("renders a published CMS page with its type and safe source link", () => {
    render(<ContentPage labels={labels} locale="fr" page={regulationPage} />);

    expect(screen.getByRole("heading", { name: "Règle test" })).toBeInTheDocument();
    expect(screen.getByText("Réglementation")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Consulter la source" })).toHaveAttribute(
      "href",
      "https://example.test/texte",
    );
  });

  it("does not render a link for non-HTTP resource URLs", () => {
    render(
      <ContentPage
        labels={labels}
        locale="fr"
        page={{
          ...regulationPage,
          source_url: "javascript:alert(1)",
        }}
      />,
    );

    expect(screen.queryByRole("link", { name: "Consulter la source" })).toBeNull();
  });

  it("renders a manually edited news page with its image and source credit", () => {
    render(
      <ContentPage
        labels={labels}
        locale="fr"
        page={{
          id: 12,
          title: "Actualité éditoriale",
          intro: "Résumé de l’actualité.",
          body: "Premier paragraphe.\n\nSecond paragraphe.",
          source_name: "Source éditoriale",
          source_url: "https://example.test/actualite",
          issue_date: "2026-05-01",
          cover_image_rendition: {
            url: "/media/images/news.fill-1200x675.jpg",
            full_url: "https://media.example.test/news.jpg",
            width: 1200,
            height: 675,
            alt: "Texte alternatif du média",
          },
          cover_image_alt: "Illustration de l’actualité",
          cover_image_credit: "Crédit vérifié",
          meta: {
            type: "cms.NewsPage",
            slug: "actualite-editoriale",
            locale: "fr",
          },
        }}
      />,
    );

    expect(screen.getByText("Actualité")).toBeInTheDocument();
    expect(screen.getByText("Résumé de l’actualité.")).toBeInTheDocument();
    expect(screen.getByText(/Premier paragraphe/)).toBeInTheDocument();
    expect(
      screen.getByRole("img", { name: "Illustration de l’actualité" }),
    ).toHaveAttribute("src", "https://media.example.test/news.jpg");
    expect(screen.getByText("Crédit de l’image: Crédit vérifié")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Consulter la source" })).toHaveAttribute(
      "href",
      "https://example.test/actualite",
    );
  });
});
