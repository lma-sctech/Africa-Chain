import { siteConfig } from "@/config/site";

/** Contenu d'une StandardPage Wagtail, présenté comme les cartes de la maquette. */
export function StandardPage({ title, intro }: { title: string; intro: string }) {
  return (
    <article className="rounded-card border border-line bg-white p-8 shadow-card md:p-12">
      <p className="mb-3 text-sm font-semibold uppercase tracking-wide text-orange">
        {siteConfig.name}
      </p>
      <h1 className="mb-4 text-3xl font-bold tracking-[-0.6px] text-navy-900 md:text-[36.5px] md:leading-[1.08]">
        {title}
      </h1>
      <p className="max-w-prose text-lg text-muted">{intro}</p>
    </article>
  );
}
