import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  loadHomeContent,
  getContentPageBySlug,
  getPagePreview,
  getStandardPageBySlug,
  loadContentCollection,
  loadHomePage,
  searchContentPages,
  WagtailApiError,
} from "./wagtail";

const page = {
  id: 1,
  title: "Page de test",
  intro: "Contenu de test",
};
const fallback = {
  title: "Page de repli",
  intro: "Texte de repli",
};
const fetchMock = vi.fn<typeof fetch>();

function firstRequestedUrl() {
  const input = fetchMock.mock.calls[0]?.[0];
  if (!input) {
    throw new Error("fetch was not called");
  }
  return new URL(input.toString());
}

function jsonResponse(body: unknown, status = 200) {
  const normalizedBody =
    typeof body === "object" &&
    body !== null &&
    "items" in body &&
    Array.isArray(body.items) &&
    !("meta" in body)
      ? { ...body, meta: { total_count: body.items.length } }
      : body;
  return new Response(JSON.stringify(normalizedBody), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

beforeEach(() => {
  fetchMock.mockReset();
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("Wagtail page client", () => {
  it("loads the requested section page with locale and pagination metadata", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        meta: { total_count: 25 },
        items: [
          {
            id: 2,
            title: "Réglementation",
            intro: "Résumé",
            meta: { type: "cms.RegulationPage", slug: "regle", locale: "fr" },
          },
        ],
      }),
    );

    const collection = await loadContentCollection(
      "regulations",
      "fr",
      2,
      12,
      "transport",
    );

    expect(collection).toMatchObject({
      totalCount: 25,
      page: 2,
      pageSize: 12,
    });
    expect(collection.items[0]?.title).toBe("Réglementation");
    expect(fetchMock.mock.calls[0]?.[1]).toEqual(
      expect.objectContaining({ cache: "no-store" }),
    );
    const url = firstRequestedUrl();
    expect(url.searchParams.get("type")).toBe("cms.RegulationPage");
    expect(url.searchParams.get("locale")).toBe("fr");
    expect(url.searchParams.get("limit")).toBe("12");
    expect(url.searchParams.get("offset")).toBe("12");
    expect(url.searchParams.get("search")).toBe("transport");
  });

  it("passes the selected CMS theme filter to the Wagtail API", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ meta: { total_count: 0 }, items: [] }));

    await loadContentCollection("regulations", "fr", 1, 12, "port", "commerce");

    expect(firstRequestedUrl().searchParams.get("search")).toBe("port");
    expect(firstRequestedUrl().searchParams.get("theme")).toBe("commerce");
  });

  it("loads the last available page when the requested page is out of range", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({ meta: { total_count: 13 }, items: [] }),
    );
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        meta: { total_count: 13 },
        items: [
          {
            id: 3,
            title: "Dernière ressource",
            meta: { type: "cms.ResourcePage", slug: "derniere-ressource" },
          },
        ],
      }),
    );

    const collection = await loadContentCollection("resources", "fr", 5, 12, "guide");

    expect(collection.page).toBe(2);
    expect(collection.items[0]?.title).toBe("Dernière ressource");
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(
      new URL(fetchMock.mock.calls[1]?.[0]?.toString() ?? "").searchParams.get("search"),
    ).toBe("guide");
  });

  it("loads only CMS content matching the active locale", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        items: [
          {
            id: 2,
            title: "Réglementation",
            intro: "Résumé",
            source_name: "Autorité",
            source_url: "https://example.test",
            issue_date: "2026-01-15",
            meta: { type: "cms.RegulationPage", slug: "regle", locale: "fr" },
          },
        ],
      }),
    );
    fetchMock.mockResolvedValueOnce(jsonResponse({ items: [] }));
    fetchMock.mockResolvedValueOnce(jsonResponse({ items: [] }));
    fetchMock.mockResolvedValueOnce(jsonResponse({ items: [] }));

    const content = await loadHomeContent("fr");

    expect(content.regulations.status).toBe("loaded");
    expect(content.regulations.items.map((item) => item.title)).toEqual([
      "Réglementation",
    ]);
    expect(fetchMock).toHaveBeenCalledTimes(4);
    expect(firstRequestedUrl().searchParams.get("type")).toBe("cms.RegulationPage");
    expect(firstRequestedUrl().searchParams.get("locale")).toBe("fr");
    expect(firstRequestedUrl().searchParams.get("order")).toBe("-issue_date");
  });

  it("requests upcoming events in API order and leaves undated events last", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        meta: { total_count: 2 },
        items: [
          {
            id: 11,
            title: "Événement sans date",
            starts_at: null,
            meta: { type: "cms.EventPage", slug: "evenement-sans-date" },
          },
          {
            id: 10,
            title: "Événement à venir",
            starts_at: "2027-01-12T10:00:00Z",
            meta: { type: "cms.EventPage", slug: "evenement-a-venir" },
          },
        ],
      }),
    );

    const collection = await loadContentCollection("events", "fr", 1);

    expect(collection.items.map((item) => item.title)).toEqual([
      "Événement à venir",
      "Événement sans date",
    ]);
    expect(firstRequestedUrl().searchParams.get("upcoming")).toBe("true");
    expect(firstRequestedUrl().searchParams.get("order")).toBe("starts_at");
  });

  it("loads only direct NewsPage children of the localized index", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        items: [
          {
            id: 17,
            title: "Actualités",
            meta: { type: "cms.StandardPage", slug: "actualites", locale: "fr" },
          },
        ],
      }),
    );
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        meta: { total_count: 1 },
        items: [
          {
            id: 18,
            title: "Information publiée",
            intro: "Résumé éditorial.",
            body: "Contenu éditorial.",
            source_name: "Source",
            source_url: "https://example.test/news",
            issue_date: "2026-04-30",
            cover_image_rendition: {
              url: "/media/images/news.fill-1200x675.jpg",
              full_url: "https://media.example.test/news.jpg",
              width: 1200,
              height: 675,
              alt: "Illustration",
            },
            cover_image_alt: "Image de l’actualité",
            cover_image_credit: "Crédit",
            meta: {
              type: "cms.NewsPage",
              slug: "information-publiee",
              locale: "fr",
              first_published_at: "2026-05-01T10:00:00Z",
            },
          },
        ],
      }),
    );

    const collection = await loadContentCollection("news", "fr", 1, 12, "transport");

    expect(collection.items.map((item) => item.title)).toEqual(["Information publiée"]);
    expect(collection.totalCount).toBe(1);
    expect(fetchMock).toHaveBeenCalledTimes(2);
    const parentUrl = new URL(fetchMock.mock.calls[0]?.[0]?.toString() ?? "");
    expect(parentUrl.searchParams.get("type")).toBe("cms.StandardPage");
    expect(parentUrl.searchParams.get("slug")).toBe("actualites");
    expect(parentUrl.searchParams.get("locale")).toBe("fr");
    const newsUrl = new URL(fetchMock.mock.calls[1]?.[0]?.toString() ?? "");
    expect(newsUrl.searchParams.get("type")).toBe("cms.NewsPage");
    expect(newsUrl.searchParams.get("child_of")).toBe("17");
    expect(newsUrl.searchParams.get("order")).toBe("-first_published_at");
    expect(newsUrl.searchParams.get("search")).toBe("transport");
    expect(collection.items[0]?.cover_image_rendition).toMatchObject({
      full_url: "https://media.example.test/news.jpg",
      width: 1200,
    });
  });

  it("returns an honest empty news listing when no localized index page exists", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ items: [] }));

    await expect(loadContentCollection("news", "fr", 1)).resolves.toEqual({
      items: [],
      totalCount: 0,
      page: 1,
      pageSize: 12,
    });
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("fails explicitly when the localized news index slug is ambiguous", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        items: [
          {
            id: 17,
            title: "Actualités",
            meta: { type: "cms.StandardPage", slug: "actualites", locale: "fr" },
          },
          {
            id: 19,
            title: "Autres actualités",
            meta: { type: "cms.StandardPage", slug: "actualites", locale: "fr" },
          },
        ],
      }),
    );

    await expect(loadContentCollection("news", "fr", 1)).rejects.toThrow(
      "Plusieurs pages CMS correspondent au parent Actualités « actualites ».",
    );
    expect(fetchMock).toHaveBeenCalledOnce();
  });

  it("marks a content section unavailable when its CMS request fails", async () => {
    const errorSpy = vi.spyOn(console, "error").mockImplementation(() => {});
    fetchMock.mockResolvedValue(new Response(null, { status: 503 }));

    const content = await loadHomeContent("fr");

    expect(content.regulations).toEqual({ status: "error", items: [] });
    expect(content.resources).toEqual({ status: "error", items: [] });
    expect(content.events).toEqual({ status: "error", items: [] });
    expect(content.glossary).toEqual({ status: "error", items: [] });
    expect(errorSpy).toHaveBeenCalledTimes(4);
  });

  it("searches CMS pages and excludes pages in other locales", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        items: [
          {
            id: 4,
            title: "Glossaire",
            meta: { type: "cms.GlossaryPage", slug: "glossaire", locale: "fr" },
          },
        ],
      }),
    );

    const results = await searchContentPages("transport", "fr");

    expect(results.map((item) => item.title)).toEqual(["Glossaire"]);
    expect(firstRequestedUrl().searchParams.get("search")).toBe("transport");
    expect(firstRequestedUrl().searchParams.get("locale")).toBe("fr");
  });

  it("loads type-specific page fields only after resolving the CMS page type", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        items: [
          {
            id: 8,
            title: "Règle test",
            meta: { type: "cms.RegulationPage", slug: "regle-test" },
          },
        ],
      }),
    );
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        items: [
          {
            id: 8,
            title: "Règle test",
            intro: "Résumé",
            source_name: "Autorité",
            source_url: "https://example.test/texte",
            meta: { type: "cms.RegulationPage", slug: "regle-test" },
          },
        ],
      }),
    );

    const page = await getContentPageBySlug("regle-test", "fr");

    expect(page?.source_name).toBe("Autorité");
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(new URL(fetchMock.mock.calls[0]?.[0]?.toString() ?? "").searchParams.get("locale"))
      .toBe("fr");
    expect(new URL(fetchMock.mock.calls[1]?.[0]?.toString() ?? "").searchParams.get("fields"))
      .toBe("intro,source_name,source_url,issue_date");
  });

  it("requests image and editorial fields for a NewsPage detail", async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        items: [
          {
            id: 21,
            title: "Actualité manuelle",
            meta: { type: "cms.NewsPage", slug: "actualite-manuelle" },
          },
        ],
      }),
    );
    fetchMock.mockResolvedValueOnce(
      jsonResponse({
        items: [
          {
            id: 21,
            title: "Actualité manuelle",
            intro: "Résumé éditorial.",
            body: "Contenu éditorial.",
            source_name: "Source",
            source_url: "https://example.test/actualite",
            issue_date: "2026-05-01",
            cover_image_rendition: {
              url: "/media/images/news.fill-1200x675.jpg",
              full_url: "https://media.example.test/news.jpg",
              width: 1200,
              height: 675,
              alt: "Illustration de test",
            },
            cover_image_alt: "Illustration de test",
            cover_image_credit: "Crédit",
            meta: { type: "cms.NewsPage", slug: "actualite-manuelle" },
          },
        ],
      }),
    );

    const newsPage = await getContentPageBySlug("actualite-manuelle", "fr");

    expect(newsPage?.body).toBe("Contenu éditorial.");
    expect(newsPage?.cover_image_rendition).toMatchObject({
      full_url: "https://media.example.test/news.jpg",
      alt: "Illustration de test",
    });
    expect(new URL(fetchMock.mock.calls[1]?.[0]?.toString() ?? "").searchParams.get("fields"))
      .toBe(
        "intro,body,source_name,source_url,issue_date,cover_image_rendition,cover_image_alt,cover_image_credit",
      );
  });

  it("encodes the slug and disables caching", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ items: [page] }));

    await getStandardPageBySlug("route / test");

    expect(fetchMock).toHaveBeenCalledWith(
      `${process.env.INTERNAL_API_URL ?? "http://backend:8000"}/api/v2/pages/?type=cms.StandardPage&slug=route%20%2F%20test&fields=intro`,
      expect.objectContaining({ cache: "no-store" }),
    );
    expect(fetchMock.mock.calls[0]?.[1]?.signal).toBeInstanceOf(AbortSignal);
  });

  it("returns null when the page list is empty", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ items: [] }));

    await expect(getStandardPageBySlug("absent")).resolves.toBeNull();
  });

  it("throws WagtailApiError for non-success responses", async () => {
    fetchMock.mockResolvedValueOnce(new Response(null, { status: 500 }));

    await expect(getStandardPageBySlug("page")).rejects.toBeInstanceOf(
      WagtailApiError,
    );
  });

  it("returns the provided fallback when the API request fails", async () => {
    const errorSpy = vi.spyOn(console, "error").mockImplementation(() => {});
    fetchMock.mockRejectedValueOnce(new Error("network unavailable"));

    await expect(loadHomePage(fallback)).resolves.toEqual(fallback);
    expect(errorSpy).toHaveBeenCalledOnce();
  });

  it("returns the provided fallback when the API request times out", async () => {
    const errorSpy = vi.spyOn(console, "error").mockImplementation(() => {});
    fetchMock.mockRejectedValueOnce(
      new DOMException("request timed out", "TimeoutError"),
    );

    await expect(loadHomePage(fallback)).resolves.toEqual(fallback);
    expect(errorSpy).toHaveBeenCalledOnce();
  });

  it("requests and returns a page preview using its content type and token", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(page));

    await expect(getPagePreview("cms.StandardPage", "token/with space")).resolves
      .toEqual(page);

    const url = firstRequestedUrl();
    expect(url.pathname).toBe("/api/v2/page_preview/");
    expect(url.searchParams.get("content_type")).toBe("cms.StandardPage");
    expect(url.searchParams.get("token")).toBe("token/with space");
    expect(fetchMock.mock.calls[0]?.[1]?.cache).toBe("no-store");
  });

  it("returns null for an invalid preview token", async () => {
    fetchMock.mockResolvedValueOnce(new Response(null, { status: 404 }));

    await expect(getPagePreview("cms.StandardPage", "invalid")).resolves.toBeNull();
  });
});
