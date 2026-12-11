import Link from "next/link";
import { siteConfig } from "@/config/site";

export function SiteFooter({
  locale,
  tagline,
  navigation,
  navigationLabel,
}: {
  locale: string;
  tagline: string;
  navigation: Array<{ label: string; href: string }>;
  navigationLabel: string;
}) {
  return (
    <footer className="bg-navy-900 text-white">
      <div className="mx-auto grid max-w-wrap gap-6 px-gutter py-8 md:grid-cols-[1fr_auto] md:items-center">
        <div>
          <Link className="text-xl font-extrabold" href={`/${locale}`}>
            {siteConfig.name}
          </Link>
          <p className="mt-1 text-sm text-white/70">{tagline}</p>
        </div>
        <nav aria-label={navigationLabel}>
          <ul className="flex flex-wrap gap-x-5 gap-y-2 text-sm">
            {navigation.map((item) => (
              <li key={item.href}>
                <Link className="rounded py-1 hover:text-orange-title" href={item.href}>
                  {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </footer>
  );
}
