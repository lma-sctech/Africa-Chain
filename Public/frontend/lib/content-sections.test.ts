import { describe, expect, it } from "vitest";
import {
  getContentSectionFromSlug,
  getContentSectionSlug,
} from "./content-sections";

describe("localized content section routes", () => {
  it("resolves section slugs in each supported locale", () => {
    expect(getContentSectionFromSlug("actualites", "fr")).toBe("news");
    expect(getContentSectionFromSlug("news", "en")).toBe("news");
    expect(getContentSectionFromSlug("الأخبار", "ar")).toBe("news");
    expect(getContentSectionFromSlug("reglementation", "fr")).toBe("regulations");
    expect(getContentSectionFromSlug("resources", "en")).toBe("resources");
    expect(getContentSectionFromSlug("الفعاليات", "ar")).toBe("events");
    expect(
      getContentSectionFromSlug(
        "%D8%A7%D9%84%D9%81%D8%B9%D8%A7%D9%84%D9%8A%D8%A7%D8%AA",
        "ar",
      ),
    ).toBe("events");
    expect(getContentSectionFromSlug("not-a-section", "fr")).toBeNull();
  });

  it("falls back to French section slugs for an unknown locale", () => {
    expect(getContentSectionSlug("glossary", "unknown")).toBe("glossaire");
  });
});
