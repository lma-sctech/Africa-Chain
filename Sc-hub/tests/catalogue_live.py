"""Check real dossier and campaign eligibility through the portal, never launch."""
from collections import Counter
import os

from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:3170"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page()
    page.route("**/*", lambda route: route.continue_() if (
        route.request.url.startswith(base + "/") and (
            route.request.method == "GET" or route.request.url in (
                base + "/api/v1/session", base + "/api/v1/campaigns/preview"
            )
        )) else route.abort())

    def click(label):
        page.get_by_role("button", name=label, exact=True).click()

    page.goto(base)
    page.locator("[name=username]").fill(os.environ.get("INITIAL_USERNAME", "admin"))
    page.locator("[name=password]").fill(os.environ["INITIAL_PASSWORD"])
    click("Se connecter →")
    page.get_by_text("Règles actives").wait_for()
    board = page.request.get(base + "/api/v1/dashboard").json()
    assert not board["campaign"]
    click("Sources")
    page.locator(".sourceRow").first.wait_for()
    sites = page.request.get(base + "/api/v1/sources/catalogue").json()
    active = {s["id"]: s for s in sites if not s["archived"]}
    assert page.locator(".sourceRow").count() == len(active) == board["catalogue_count"]
    for pk in active:
        record = page.request.get(f"{base}/api/v1/sources/{pk}/research").json()
        assert record["document"]["refs"] and record["document"]["checked"]
    click("Campagne")
    with page.expect_response("**/campaigns/preview") as result:
        click("Vérifier le pilote prioritaire")
    assert result.value.ok
    report = result.value.json()
    assert set(active) == {r["id"] for r in report["rows"]}
    page.get_by_role("note").wait_for()
    print("Transport", report["reason"], "Eligible", report["eligible"], "Ready", report["ready"])
    for row in report["rows"]:
        print(row["id"], row["host"], ",".join(row["blockers"]))
    print(Counter(reason for r in report["rows"] for reason in r["blockers"]))
    assert not page.request.get(base + "/api/v1/dashboard").json()["campaign"]
    click("Déconnexion")
    browser.close()
