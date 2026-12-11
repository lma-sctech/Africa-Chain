export type ContentSectionKey =
  | "news"
  | "regulations"
  | "resources"
  | "glossary"
  | "events";

const sectionSlugs: Record<string, Record<ContentSectionKey, string>> = {
  fr: {
    news: "actualites",
    regulations: "reglementation",
    resources: "ressources",
    glossary: "glossaire",
    events: "agenda",
  },
  en: {
    news: "news",
    regulations: "regulations",
    resources: "resources",
    glossary: "glossary",
    events: "events",
  },
  ar: {
    news: "الأخبار",
    regulations: "التنظيمات",
    resources: "الموارد",
    glossary: "المعجم",
    events: "الفعاليات",
  },
};

export function getContentSectionSlug(
  section: ContentSectionKey,
  locale: string,
): string {
  return (sectionSlugs[locale] ?? sectionSlugs.fr)[section];
}

export function getContentSectionFromSlug(
  slug: string,
  locale: string,
): ContentSectionKey | null {
  const slugs = sectionSlugs[locale] ?? sectionSlugs.fr;
  let normalizedSlug = slug;
  try {
    normalizedSlug = decodeURIComponent(slug);
  } catch {
    return null;
  }
  const entry = (Object.entries(slugs) as [ContentSectionKey, string][]).find(
    ([, sectionSlug]) => sectionSlug === normalizedSlug,
  );
  return entry?.[0] ?? null;
}
