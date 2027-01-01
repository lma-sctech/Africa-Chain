export type DirectoryCountry = {
  code: string;
  label_fr: string;
  label_en: string;
  label_ar: string;
};

export type DirectoryTerm = {
  slug: string;
  label_fr: string;
  label_en: string;
  label_ar: string;
};

export type DirectoryTaxonomy = {
  slug: string;
  label_fr: string;
  label_en: string;
  label_ar: string;
  terms: DirectoryTerm[];
};

export type DirectoryListing = {
  legal_name: string;
  display_name: string;
  slug: string;
  city: string;
  country: DirectoryCountry;
  website: string;
  taxons: DirectoryTerm[];
  source_name: string;
  source_url: string;
  collected_at: string | null;
  is_verified: boolean;
  public_description: string;
  published_at: string | null;
  updated_at: string;
};

export type DirectoryCollection = {
  items: DirectoryListing[];
  totalCount: number;
  page: number;
  pageSize: number;
};

export type DirectoryFilters = {
  countries: DirectoryCountry[];
  taxonomies: DirectoryTaxonomy[];
};

export type DirectoryQuery = {
  query?: string;
  country?: string;
  taxonomy?: string;
  term?: string;
  page?: number;
  pageSize?: number;
};

const requestTimeout = () => AbortSignal.timeout(5000);

function getApiUrl() {
  return process.env.INTERNAL_API_URL ?? "http://backend:8000";
}

export class DirectoryApiError extends Error {
  constructor(status: number) {
    super(`L’API de l’annuaire a répondu avec le statut ${status}.`);
    this.name = "DirectoryApiError";
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function requiredString(value: unknown, field: string): string {
  if (typeof value !== "string") {
    throw new Error(`L’API de l’annuaire a renvoyé un champ « ${field} » invalide.`);
  }
  return value;
}

function nullableString(value: unknown, field: string): string | null {
  if (value === null || typeof value === "string") {
    return value;
  }
  throw new Error(`L’API de l’annuaire a renvoyé un champ « ${field} » invalide.`);
}

function parseCountry(value: unknown): DirectoryCountry {
  if (!isRecord(value)) {
    throw new Error("L’API de l’annuaire a renvoyé un pays invalide.");
  }
  return {
    code: requiredString(value.code, "code"),
    label_fr: requiredString(value.label_fr, "label_fr"),
    label_en: requiredString(value.label_en, "label_en"),
    label_ar: requiredString(value.label_ar, "label_ar"),
  };
}

function parseTerm(value: unknown): DirectoryTerm {
  if (!isRecord(value)) {
    throw new Error("L’API de l’annuaire a renvoyé une taxonomie invalide.");
  }
  return {
    slug: requiredString(value.slug, "slug"),
    label_fr: requiredString(value.label_fr, "label_fr"),
    label_en: requiredString(value.label_en, "label_en"),
    label_ar: requiredString(value.label_ar, "label_ar"),
  };
}

function parseTaxonomy(value: unknown): DirectoryTaxonomy {
  if (!isRecord(value) || !Array.isArray(value.terms)) {
    throw new Error("L’API de l’annuaire a renvoyé une taxonomie invalide.");
  }
  return {
    slug: requiredString(value.slug, "slug"),
    label_fr: requiredString(value.label_fr, "label_fr"),
    label_en: requiredString(value.label_en, "label_en"),
    label_ar: requiredString(value.label_ar, "label_ar"),
    terms: value.terms.map(parseTerm),
  };
}

function parseListing(value: unknown): DirectoryListing {
  if (!isRecord(value) || !Array.isArray(value.taxons)) {
    throw new Error("L’API de l’annuaire a renvoyé une fiche invalide.");
  }
  if (typeof value.is_verified !== "boolean") {
    throw new Error("L’API de l’annuaire a renvoyé un statut de vérification invalide.");
  }
  return {
    legal_name: requiredString(value.legal_name, "legal_name"),
    display_name: requiredString(value.display_name, "display_name"),
    slug: requiredString(value.slug, "slug"),
    city: requiredString(value.city, "city"),
    country: parseCountry(value.country),
    website: requiredString(value.website, "website"),
    taxons: value.taxons.map(parseTerm),
    source_name: requiredString(value.source_name, "source_name"),
    source_url: requiredString(value.source_url, "source_url"),
    collected_at: nullableString(value.collected_at, "collected_at"),
    is_verified: value.is_verified,
    public_description: requiredString(value.public_description, "public_description"),
    published_at: nullableString(value.published_at, "published_at"),
    updated_at: requiredString(value.updated_at, "updated_at"),
  };
}

async function getJson(path: string): Promise<unknown> {
  const response = await fetch(`${getApiUrl()}${path}`, {
    cache: "no-store",
    signal: requestTimeout(),
  });
  if (!response.ok) {
    throw new DirectoryApiError(response.status);
  }
  return response.json();
}

export async function loadDirectoryCollection(
  query: DirectoryQuery = {},
): Promise<DirectoryCollection> {
  const params = new URLSearchParams();
  if (query.query) params.set("q", query.query);
  if (query.country) params.set("country", query.country);
  if (query.taxonomy) params.set("taxonomy", query.taxonomy);
  if (query.term) params.set("term", query.term);
  params.set("page", String(query.page ?? 1));
  params.set("page_size", String(query.pageSize ?? 12));

  const response = await getJson(`/api/v1/directory/organizations/?${params.toString()}`);
  if (
    !isRecord(response) ||
    !Array.isArray(response.results) ||
    typeof response.count !== "number" ||
    !Number.isInteger(response.count) ||
    response.count < 0
  ) {
    throw new Error("L’API de l’annuaire a renvoyé une liste invalide.");
  }

  return {
    items: response.results.map(parseListing),
    totalCount: response.count,
    page: query.page ?? 1,
    pageSize: query.pageSize ?? 12,
  };
}

export async function loadDirectoryFilters(): Promise<DirectoryFilters> {
  const [countriesResponse, taxonomiesResponse] = await Promise.all([
    getJson("/api/v1/directory/countries/"),
    getJson("/api/v1/directory/taxonomies/"),
  ]);
  if (!Array.isArray(countriesResponse) || !Array.isArray(taxonomiesResponse)) {
    throw new Error("L’API de l’annuaire a renvoyé des filtres invalides.");
  }
  return {
    countries: countriesResponse.map(parseCountry),
    taxonomies: taxonomiesResponse.map(parseTaxonomy),
  };
}

export async function getDirectoryListing(
  slug: string,
): Promise<DirectoryListing | null> {
  const response = await fetch(
    `${getApiUrl()}/api/v1/directory/organizations/${encodeURIComponent(slug)}/`,
    {
      cache: "no-store",
      signal: requestTimeout(),
    },
  );
  if (response.status === 404) {
    return null;
  }
  if (!response.ok) {
    throw new DirectoryApiError(response.status);
  }
  return parseListing(await response.json());
}

export function getDirectoryLabel(
  item: Pick<DirectoryCountry, "label_fr" | "label_en" | "label_ar">,
  locale: string,
): string {
  if (locale === "ar" && item.label_ar) return item.label_ar;
  if (locale === "en" && item.label_en) return item.label_en;
  return item.label_fr;
}
