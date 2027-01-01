import "./style.css";
import "./catalogue.css";
import "./workspace.css";
export const metadata = { title: "SC-Hub · Espace privé" };
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
