import {
  loadDirectoryCollection,
  type DirectoryListing,
} from "./directory";
import {
  searchContentPages,
  type WagtailContentPage,
} from "./wagtail";

export type SiteSearchResults = {
  content: WagtailContentPage[];
  organizations: DirectoryListing[];
};

export async function searchSite(
  query: string,
  locale: string,
): Promise<SiteSearchResults> {
  const [content, directory] = await Promise.all([
    searchContentPages(query, locale),
    loadDirectoryCollection({ query, page: 1, pageSize: 20 }),
  ]);
  return { content, organizations: directory.items };
}
