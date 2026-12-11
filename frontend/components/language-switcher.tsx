import Link from "next/link";
import { routing } from "@/i18n/routing";

const languageNames: Record<string, string> = {
  fr: "Français",
  ar: "العربية",
  en: "English",
};

const tones = {
  // Sur fond clair (pages de contenu).
  dark: "text-navy-900 hover:bg-blue-soft",
  // Sur le bandeau bleu nuit de l'en-tête, comme la navigation de la maquette.
  light: "text-white hover:bg-white/10",
};

export function LanguageSwitcher({
  label,
  current,
  tone = "dark",
}: {
  label: string;
  current?: string;
  tone?: keyof typeof tones;
}) {
  return (
    <nav aria-label={label}>
      <ul className="flex items-center gap-1 text-sm font-semibold">
        {routing.locales.map((locale) => (
          <li key={locale}>
            <Link
              aria-current={locale === current ? "true" : undefined}
              className={`inline-flex h-8 items-center rounded-full px-3 transition-colors ${tones[tone]} ${
                locale === current ? "btn-primary" : ""
              }`}
              href={`/${locale}`}
              hrefLang={locale}
              lang={locale}
            >
              {languageNames[locale]}
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
