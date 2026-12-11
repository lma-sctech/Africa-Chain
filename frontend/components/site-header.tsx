import Link from "next/link";
import { siteConfig } from "@/config/site";
import { LanguageSwitcher } from "@/components/language-switcher";

/**
 * Bandeau du site, repris de l'en-tête de la maquette v2 (.topbar / .brand) :
 * fond bleu nuit, marque en blanc et slogan. La navigation principale arrive en L1.
 */
export function SiteHeader({
  locale,
  tagline,
  homeLabel,
  languageLabel,
  menuLabel,
  navigationLabel,
  navigation,
}: {
  locale: string;
  tagline: string;
  homeLabel: string;
  languageLabel: string;
  menuLabel: string;
  navigationLabel: string;
  navigation: Array<{ label: string; href: string }>;
}) {
  return (
    <header className="bg-navy-800 text-white">
      <div className="mx-auto flex min-h-[76px] max-w-wrap flex-wrap items-center justify-between gap-x-6 gap-y-3 px-gutter py-3">
        <Link
          aria-label={`${siteConfig.name}, ${homeLabel}`}
          className="flex items-center gap-2"
          href={`/${locale}`}
        >
          {siteConfig.logo ? (
            // eslint-disable-next-line @next/next/no-img-element -- keep the logo placeholder generic until brand asset and delivery are approved
            <img alt={siteConfig.logo.alt} height={52} src={siteConfig.logo.src} width={52} />
          ) : null}
          <span className="flex flex-col leading-none">
            <strong className="text-[31px] font-extrabold tracking-[0.2px]">
              {siteConfig.name}
            </strong>
            <small className="mt-[5px] text-[11px] font-medium text-[#dfe7f3]">{tagline}</small>
          </span>
        </Link>
        <nav aria-label={navigationLabel} className="hidden lg:block">
          <ul className="flex flex-wrap items-center gap-x-5 gap-y-2 text-sm font-semibold">
            {navigation.map((item) => (
              <li key={item.href}>
                <Link className="rounded px-1 py-2 hover:text-orange-title" href={item.href}>
                  {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <details className="relative lg:hidden">
          <summary className="min-h-11 cursor-pointer rounded-lg border border-white/30 px-3 py-2 font-semibold">
            {menuLabel}
          </summary>
          <nav
            aria-label={menuLabel}
            className="absolute end-0 top-full z-20 mt-2 min-w-52 rounded-card bg-white p-2 text-navy-900 shadow-card"
          >
            <ul className="grid gap-1">
              {navigation.map((item) => (
                <li key={item.href}>
                  <Link className="block rounded px-3 py-2 hover:bg-blue-soft" href={item.href}>
                    {item.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        </details>
        <LanguageSwitcher current={locale} label={languageLabel} tone="light" />
      </div>
    </header>
  );
}
