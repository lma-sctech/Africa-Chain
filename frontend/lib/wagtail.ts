import { getContentSectionSlug, type ContentSectionKey } from "./content-sections";

export type WagtailPage = {
  id: number;
  title: string;
  intro: string;
};

export type StandardPageContent = Pick<WagtailPage, "title" | "intro">;

export type WagtailImageRendition =
  | {
      url: string;
      full_url: string;
      width: number;
      height: number;
      alt: string;
    }
  | { error: string };

export type WagtailContentPage = {
  id: number;
  title: string;
  intro?: string;
  body?: string;
  source_name?: string;
  source_url?: string;
  issue_date?: string | null;
  cover_image_rendition?: WagtailImageRendition;
  cover_image_alt?: string;
  cover_image_credit?: string;
  resource_type?: string;
  resource_url?: string;
  definition?: string;
  starts_at?: string | null;
  ends_at?: string | null;
  location?: string;
  registration_url?: string;
  meta: {
    type: string;
    slug: string;
    locale?: string;
    first_published_at?: string | null;
  };
};

export type ContentCollection = {
  status: "loaded" | "error";
  items: WagtailContentPage[];
};

export type PaginatedContentCollection = {
  items: WagtailContentPage[];
  totalCount: number;
  page: number;
  pageSize: number;
};

export type ContentTaxonOption = { slug: string; label: string };

export type HomeContent = {
  regulations: ContentCollection;
  resources: ContentCollection;
  glossary: ContentCollection;
  events: ContentCollection;
};

type WagtailPagesResponse = {
  items: WagtailPage[];
};

const requestTimeout = () => AbortSignal.timeout(5000);

function getApiUrl() {
  return process.env.INTERNAL_API_URL ?? "http://backend:8000";
}

export class WagtailApiError extends Error {
  constructor(status: number) {
    super(`L’API Wagtail a répondu avec le statut ${status}.`);
    this.name = "WagtailApiError";
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function optionalString(value: unknown): string | undefined {
  return typeof value === "string" ? value : undefined;
}

function optionalNullableString(value: unknown): string | null | undefined {
  if (value === null || typeof value === "string") {
    return value;
  }
  return undefined;
}

function parseImageRendition(value: unknown): WagtailImageRendition | undefined {
  if (value === undefined || value === null) {
    return undefined;
  }
  if (!isRecord(value)) {
    throw new Error("L’API Wagtail a renvoyé une image mal formée.");
  }
  if (typeof value.error === "string") {
    return { error: value.error };
  }
  if (
    typeof value.url !== "string" ||
    typeof value.full_url !== "string" ||
    typeof value.width !== "number" ||
    !Number.isInteger(value.width) ||
    value.width <= 0 ||
    typeof value.height !== "number" ||
    !Number.isInteger(value.height) ||
    value.height <= 0 ||
    typeof value.alt !== "string"
  ) {
    throw new Error("L’API Wagtail a renvoyé une image sans métadonnées requises.");
  }
  let fullUrl: URL;
  try {
    fullUrl = new URL(value.full_url);
  } catch {
    throw new Error("L’API Wagtail a renvoyé une URL d’image invalide.");
  }
  if (fullUrl.protocol !== "http:" && fullUrl.protocol !== "https:") {
    throw new Error("L’API Wagtail a renvoyé une URL d’image invalide.");
  }
  return {
    url: value.url,
    full_url: fullUrl.href,
    width: value.width,
    height: value.height,
    alt: value.alt,
  };
}

function parseContentPage(value: unknown): WagtailContentPage {
  if (!isRecord(value) || !isRecord(value.meta)) {
    throw new Error("L’API Wagtail a renvoyé une page mal formée.");
  }

  const { id, title, meta } = value;
  if (
    typeof id !== "number" ||
    typeof title !== "string" ||
    typeof meta.type !== "string" ||
    typeof meta.slug !== "string"
  ) {
    throw new Error("L’API Wagtail a renvoyé une page sans métadonnées requises.");
  }

  return {
    id,
    title,
    intro: optionalString(value.intro),
    body: optionalString(value.body),
    source_name: optionalString(value.source_name),
    source_url: optionalString(value.source_url),
    issue_date: optionalNullableString(value.issue_date),
    cover_image_rendition: parseImageRendition(value.cover_image_rendition),
    cover_image_alt: optionalString(value.cover_image_alt),
    cover_image_credit: optionalString(value.cover_image_credit),
    resource_type: optionalString(value.resource_type),
    resource_url: optionalString(value.resource_url),
    definition: optionalString(value.definition),
    starts_at: optionalNullableString(value.starts_at),
    ends_at: optionalNullableString(value.ends_at),
    location: optionalString(value.location),
    registration_url: optionalString(value.registration_url),
    meta: {
      type: meta.type,
      slug: meta.slug,
      locale: optionalString(meta.locale),
      first_published_at: optionalNullableString(meta.first_published_at),
    },
  };
}

async function getContentPages(params: URLSearchParams): Promise<WagtailContentPage[]> {
  return (await getContentPagesResult(params)).items;
}

async function getContentPagesResult(
  params: URLSearchParams,
): Promise<{ items: WagtailContentPage[]; totalCount: number }> {
  const response = await fetch(`${getApiUrl()}/api/v2/pages/?${params.toString()}`, {
    cache: "no-store",
    signal: requestTimeout(),
  });

  if (!response.ok) {
    throw new WagtailApiError(response.status);
  }

  const result: unknown = await response.json();
  if (
    !isRecord(result) ||
    !Array.isArray(result.items) ||
    !isRecord(result.meta) ||
    typeof result.meta.total_count !== "number" ||
    !Number.isInteger(result.meta.total_count) ||
    result.meta.total_count < 0
  ) {
    throw new Error("L’API Wagtail a renvoyé une liste de pages mal formée.");
  }
  return {
    items: result.items.map(parseContentPage),
    totalCount: result.meta.total_count,
  };
}

async function getPagesByType(
  type: string,
  fields: string,
  locale: string,
  order?: string,
  upcoming = false,
): Promise<WagtailContentPage[]> {
  const params = new URLSearchParams({
    fields,
    limit: "6",
    locale,
    type,
  });
  if (order) {
    params.set("order", order);
  }
  if (upcoming) {
    params.set("upcoming", "true");
  }
  return getContentPages(params);
}

const sectionQueries: Record<
  ContentSectionKey,
  { type: string; fields: string; order?: string; upcoming?: boolean }
> = {
  news: {
    type: "cms.NewsPage",
    fields: "intro,body,source_name,source_url,issue_date,cover_image_rendition,cover_image_alt,cover_image_credit",
    order: "-first_published_at",
  },
  regulations: {
    type: "cms.RegulationPage",
    fields: "intro,source_name,source_url,issue_date",
    order: "-issue_date",
  },
  resources: {
    type: "cms.ResourcePage",
    fields: "intro,resource_type,resource_url",
  },
  glossary: {
    type: "cms.GlossaryPage",
    fields: "intro,definition",
  },
  events: {
    type: "cms.EventPage",
    fields: "intro,starts_at,ends_at,location,registration_url",
    order: "starts_at",
    upcoming: true,
  },
};

function sortSectionPages(
  section: ContentSectionKey,
  items: WagtailContentPage[],
): WagtailContentPage[] {
  if (section === "regulations") {
    return items.sort((left, right) =>
      (right.issue_date ?? "").localeCompare(left.issue_date ?? ""),
    );
  }
  if (section === "events") {
    return items.sort((left, right) => {
      if (left.starts_at === null || left.starts_at === undefined) {
        return right.starts_at === null || right.starts_at === undefined ? 0 : 1;
      }
      if (right.starts_at === null || right.starts_at === undefined) return -1;
      return left.starts_at.localeCompare(right.starts_at);
    });
  }
  return items;
}

async function loadCollection(
  section: ContentSectionKey,
  locale: string,
): Promise<ContentCollection> {
  try {
    const { type, fields, order, upcoming } = sectionQueries[section];
    let items = await getPagesByType(type, fields, locale, order, upcoming);
    items = sortSectionPages(section, items);
    return { status: "loaded", items };
  } catch (error) {
    console.error(`Impossible de charger la rubrique « ${section} ».`, error);
    return { status: "error", items: [] };
  }
}

export async function loadHomeContent(locale: string): Promise<HomeContent> {
  const [regulations, resources, glossary, events] = await Promise.all([
    loadCollection("regulations", locale),
    loadCollection("resources", locale),
    loadCollection("glossary", locale),
    loadCollection("events", locale),
  ]);
  return { regulations, resources, glossary, events };
}

export async function loadContentCollection(
  section: ContentSectionKey,
  locale: string,
  requestedPage: number,
  pageSize = 12,
  searchQuery = "",
  theme = "",
): Promise<PaginatedContentCollection> {
  const { type, fields, order, upcoming } = sectionQueries[section];
  const page = Number.isSafeInteger(requestedPage) && requestedPage > 0
    ? requestedPage
    : 1;
  const params = new URLSearchParams({
    fields,
    limit: String(pageSize),
    locale,
    offset: String((page - 1) * pageSize),
    type,
  });
  if (section === "news") {
    const parentSlug = getContentSectionSlug(section, locale);
    const parentResult = await getContentPagesResult(
      new URLSearchParams({
        limit: "2",
        locale,
        slug: parentSlug,
        type: "cms.StandardPage",
      }),
    );
    if (parentResult.totalCount > 1) {
      throw new Error(`Plusieurs pages CMS correspondent au parent Actualités « ${parentSlug} ».`);
    }
    const parentPage = parentResult.items[0];
    if (!parentPage) {
      return { items: [], totalCount: 0, page: 1, pageSize };
    }
    params.set("child_of", String(parentPage.id));
  }
  if (order) {
    params.set("order", order);
  }
  if (upcoming) {
    params.set("upcoming", "true");
  }
  if (searchQuery) {
    params.set("search", searchQuery);
  }
  if (theme) {
    params.set("theme", theme);
  }
  const result = await getContentPagesResult(params);
  const pageCount = Math.ceil(result.totalCount / pageSize);

  if (pageCount > 0 && page > pageCount) {
    return loadContentCollection(section, locale, pageCount, pageSize, searchQuery, theme);
  }

  return {
    items: sortSectionPages(section, result.items),
    totalCount: result.totalCount,
    page,
    pageSize,
  };
}

export async function loadContentThemeOptions(locale: string): Promise<ContentTaxonOption[]> {
  const params = new URLSearchParams({ kind: "theme", locale, page_size: "100" });
  const response = await fetch(`${getApiUrl()}/api/v1/taxonomy/taxa/?${params.toString()}`, {
    cache: "no-store",
    signal: requestTimeout(),
  });
  if (!response.ok) throw new WagtailApiError(response.status);
  const payload: unknown = await response.json();
  if (!isRecord(payload) || !Array.isArray(payload.results)) {
    throw new Error("L’API de taxonomie a renvoyé une liste invalide.");
  }
  return payload.results.flatMap((item): ContentTaxonOption[] => {
    if (!isRecord(item) || typeof item.slug !== "string" || typeof item.label !== "string") {
      return [];
    }
    return [{ slug: item.slug, label: item.label }];
  });
}

export async function searchContentPages(
  query: string,
  locale: string,
): Promise<WagtailContentPage[]> {
  const params = new URLSearchParams({
    limit: "20",
    locale,
    search: query,
  });
  return getContentPages(params);
}

export async function getContentPageBySlug(
  slug: string,
  locale: string,
): Promise<WagtailContentPage | null> {
  const pages = await getContentPages(new URLSearchParams({ locale, slug }));
  const page = pages[0];
  if (!page) {
    return null;
  }

  const fieldsByType: Record<string, string> = {
    "cms.StandardPage": "intro",
    "cms.NewsPage": "intro,body,source_name,source_url,issue_date,cover_image_rendition,cover_image_alt,cover_image_credit",
    "cms.RegulationPage": "intro,source_name,source_url,issue_date",
    "cms.ResourcePage": "intro,resource_type,resource_url",
    "cms.GlossaryPage": "intro,definition",
    "cms.EventPage": "intro,starts_at,ends_at,location,registration_url",
  };
  const fields = fieldsByType[page.meta.type];
  if (!fields) {
    return null;
  }

  const detailParams = new URLSearchParams({
    fields,
    locale,
    slug,
    type: page.meta.type,
  });
  const details = await getContentPages(detailParams);
  return details[0] ?? null;
}

// L’API Wagtail est exclue du schéma OpenAPI DRF du projet.
export async function getStandardPageBySlug(
  slug: string,
): Promise<WagtailPage | null> {
  const response = await fetch(
    `${getApiUrl()}/api/v2/pages/?type=cms.StandardPage&slug=${encodeURIComponent(slug)}&fields=intro`,
    {
      cache: "no-store",
      signal: requestTimeout(),
    },
  );

  if (!response.ok) {
    throw new WagtailApiError(response.status);
  }

  const result = (await response.json()) as WagtailPagesResponse;
  return result.items[0] ?? null;
}

export async function getPagePreview(
  contentType: string,
  token: string,
): Promise<WagtailPage | null> {
  const params = new URLSearchParams({ content_type: contentType, token });
  const response = await fetch(
    `${getApiUrl()}/api/v2/page_preview/?${params.toString()}`,
    {
      cache: "no-store",
      signal: requestTimeout(),
    },
  );

  if (response.status === 404) {
    return null;
  }
  if (!response.ok) {
    throw new WagtailApiError(response.status);
  }

  return (await response.json()) as WagtailPage;
}

export async function loadHomePage(
  fallback: StandardPageContent,
): Promise<StandardPageContent> {
  try {
    return (await getStandardPageBySlug("bienvenue")) ?? fallback;
  } catch (error) {
    console.error("Impossible de charger la page d’accueil depuis Wagtail.", error);
    return fallback;
  }
}
