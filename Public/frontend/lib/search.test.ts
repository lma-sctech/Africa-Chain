import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { searchSite } from "./search";

const fetchMock = vi.fn<typeof fetch>();

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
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

describe("site search", () => {
  it("searches published CMS pages and directory listings in parallel", async () => {
    fetchMock.mockImplementation(async (input) => {
      const url = new URL(input.toString());
      if (url.pathname.endsWith("/api/v1/directory/organizations/")) {
        return jsonResponse({
          count: 1,
          next: null,
          previous: null,
          results: [
            {
              legal_name: "Transport Test",
              display_name: "Transport Test",
              slug: "transport-test",
              city: "Rabat",
              country: {
                code: "MA",
                label_fr: "Maroc",
                label_en: "Morocco",
                label_ar: "المغرب",
              },
              website: "",
              taxons: [],
              source_name: "",
              source_url: "",
              collected_at: null,
              is_verified: true,
              public_description: "",
              published_at: null,
              updated_at: "2026-01-01T00:00:00Z",
            },
          ],
        });
      }

      return jsonResponse({
        meta: { total_count: 1 },
        items: [
          {
            id: 1,
            title: "Règle de transport",
            meta: { type: "cms.RegulationPage", slug: "regle-transport", locale: "fr" },
          },
        ],
      });
    });

    const results = await searchSite("transport", "fr");

    expect(results.content.map((item) => item.title)).toEqual(["Règle de transport"]);
    expect(results.organizations.map((item) => item.slug)).toEqual(["transport-test"]);
    expect(fetchMock).toHaveBeenCalledTimes(2);
    const urls = fetchMock.mock.calls.map(([input]) => new URL(input.toString()));
    const contentUrl = urls.find((url) => url.pathname.endsWith("/api/v2/pages/"));
    expect(contentUrl?.searchParams.get("locale")).toBe("fr");
    expect(contentUrl?.searchParams.get("search")).toBe("transport");
    expect(contentUrl?.searchParams.get("limit")).toBe("20");
    expect(
      urls.find((url) => url.pathname.endsWith("/api/v1/directory/organizations/"))
        ?.searchParams.get("q"),
    ).toBe("transport");
  });

  it("surfaces API failures instead of returning partial results as complete", async () => {
    fetchMock.mockImplementation(async (input) => {
      const url = new URL(input.toString());
      return url.pathname.endsWith("/api/v1/directory/organizations/")
        ? new Response(null, { status: 503 })
        : jsonResponse({ meta: { total_count: 0 }, items: [] });
    });

    await expect(searchSite("transport", "fr")).rejects.toThrow(
      "L’API de l’annuaire a répondu avec le statut 503.",
    );
  });
});
