/**
 * Identité du site, modifiable sans toucher aux composants (E-20).
 * Les textes traduisibles (slogan, description) vivent dans `messages/`.
 * Tant que `logo` vaut `null`, le nom s'affiche en texte.
 */
export type SiteLogo = { src: string; alt: string };

export const siteConfig: { name: string; logo: SiteLogo | null } = {
  name: "Africa-Chain",
  logo: null,
};
