import AxeBuilder from "@axe-core/playwright";
import { expect, test, type APIRequestContext, type Page } from "@playwright/test";

const mailpitUrl = process.env.MAILPIT_URL ?? "http://localhost:8025";

async function openEmailLink(page: Page, link: string) {
  const emailUrl = new URL(link);
  await page.goto(`${emailUrl.pathname}${emailUrl.search}`);
}

async function findEmailLink(
  request: APIRequestContext,
  email: string,
  path: "verifier" | "reinitialiser",
): Promise<string | null> {
  const listing = await request.get(`${mailpitUrl}/api/v1/messages?limit=50`);
  if (!listing.ok()) return null;
  const payload = (await listing.json()) as {
    messages?: Array<{ ID: string; To?: Array<{ Address: string }> }>;
  };
  for (const message of payload.messages ?? []) {
    if (!message.To?.some((recipient) => recipient.Address.toLowerCase() === email.toLowerCase())) {
      continue;
    }
    const detailResponse = await request.get(`${mailpitUrl}/api/v1/message/${message.ID}`);
    if (!detailResponse.ok()) continue;
    const detail = (await detailResponse.json()) as { Text?: string };
    const escapedPath = path === "verifier" ? "verifier" : "reinitialiser";
    const link = detail.Text?.match(
      new RegExp(`http://localhost:3000/(?:fr|en|ar)/compte/${escapedPath}\\?[^\\s]+`),
    )?.[0];
    if (link) return link;
  }
  return null;
}

test("account registration, verification, email login, profile and password reset", async ({
  page,
  request,
}) => {
  const suffix = `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
  const username = `member-${suffix}`;
  const email = `${username}@example.test`;
  const password = `Africa-${suffix}-Chain-9082`;
  const newPassword = `Secure-${suffix}-Changed-9082`;

  await page.goto("/fr/compte/inscription");
  await expect(page.locator("form")).toHaveAttribute("data-hydrated", "true");
  await page.getByLabel(/Nom d.?utilisateur/).fill(username);
  await page.getByLabel("Adresse e-mail").fill(email);
  await page.getByLabel(/Mot de passe/).fill(password);
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page.locator('[role="status"]:not([data-indicator-status="true"])')).toContainText("lien de vérification");

  await expect.poll(() => findEmailLink(request, email, "verifier"), { timeout: 20_000 }).toBeTruthy();
  const verificationLink = await findEmailLink(request, email, "verifier");
  expect(verificationLink).toBeTruthy();
  await openEmailLink(page, verificationLink!);
  await page.getByRole("button", { name: "Vérifier mon adresse" }).click();
  await expect(page.locator('[role="status"]:not([data-indicator-status="true"])')).toContainText("Adresse vérifiée");
  await page.getByRole("link", { name: "Retour à la connexion" }).click();

  await page.getByLabel("Nom d’utilisateur ou adresse e-mail").fill(email);
  await page.getByLabel(/Mot de passe/).fill(password);
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page).toHaveURL(/\/fr\/compte\/profil$/);
  await expect(page.getByText(username, { exact: true })).toBeVisible();
  await page.getByLabel("Langue préférée").selectOption("ar");
  await page.getByRole("button", { name: "Enregistrer la langue" }).click();
  await expect(page.locator('[role="status"]:not([data-indicator-status="true"])')).toHaveText("Préférence enregistrée.");
  await page.reload();
  await expect(page.getByLabel("Langue préférée")).toHaveValue("ar");
  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await expect(page).toHaveURL(/\/fr\/compte\/connexion$/);

  await page.goto("/fr/compte/mot-de-passe-oublie");
  await page.getByLabel("Adresse e-mail").fill(email);
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page.locator('[role="status"]:not([data-indicator-status="true"])')).toContainText("lien de réinitialisation");
  await expect.poll(() => findEmailLink(request, email, "reinitialiser"), { timeout: 20_000 }).toBeTruthy();
  const resetLink = await findEmailLink(request, email, "reinitialiser");
  expect(resetLink).toBeTruthy();
  expect(new URL(resetLink!).pathname).toContain("/ar/");
  await openEmailLink(page, resetLink!);
  await page.getByLabel(/كلمة المرور/).fill(newPassword);
  await page.getByRole("button", { name: "متابعة" }).click();
  await expect(page.locator('[role="status"]:not([data-indicator-status="true"])')).toContainText("تم تغيير كلمة المرور.");

  await page.getByRole("link", { name: "العودة إلى تسجيل الدخول" }).click();
  await page.getByLabel("اسم المستخدم أو البريد الإلكتروني").fill(username);
  await page.getByLabel(/كلمة المرور/).fill(newPassword);
  await page.getByRole("button", { name: "متابعة" }).click();
  await expect(page).toHaveURL(/\/ar\/compte\/profil$/);
});

test("Arabic account page uses RTL and has no automated accessibility violations", async ({ page }) => {
  await page.goto("/ar/compte/connexion");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
});
