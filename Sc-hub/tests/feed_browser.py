"""Real portal on internal Compose network, manual workflow and read-only assertions."""
import time
from playwright.sync_api import sync_playwright, Error

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.set_default_timeout(18000)
    page.on("dialog", lambda dialog: dialog.accept())
    page.on("pageerror", lambda e: print("browser error", str(e)[:100]))
    base = "http://127.0.0.1:3170"
    for attempt in range(30):
        try:
            if page.goto(base).ok:
                break
        except Error:
            pass
        time.sleep(1)
    else:
        raise TimeoutError("Portal unavailable")

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def dashboard():
        return page.request.get(base+"/api/v1/dashboard").json()

    page.locator("[name=username]").fill("admin")
    page.locator("[name=password]").fill("isolated-tests-only")
    click("Se connecter →")
    page.get_by_text("Règles actives").wait_for()
    assert dashboard()["catalogue_count"] == 3 and not dashboard()["publications"]
    click("Sources")
    for lang in ("fr","ar","en"):
        host = f"{lang}.invalid"
        page.locator(".sourceRow").filter(has_text="Lab "+lang).locator("td:nth-child(2) button").click()
        page.get_by_role("dialog").get_by_role("button", name="Qualifier").click()
        assert page.get_by_label("Chemin du flux").input_value() == "/feed.xml"
        assert page.get_by_label("Rubrique des articles").input_value() == "/news/"
        if lang == "ar":
            xml = ('<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="ar"><entry>'
                   '<title>النقل</title><link href="https://ar.invalid/news/1"/>'
                   '<updated>2026-12-30T11:30:00Z</updated></entry></feed>')
        else:
            xml = (f'<rss version="2.0"><channel><language>{lang}</language><item>'
                   f'<title>Transport</title><link>https://{host}/news/1</link>'
                   '<pubDate>Wed, 30 Dec 2026 10:30:00 GMT</pubDate></item></channel></rss>')
        button = page.get_by_role("button", name="Valider la version 1")
        assert button.is_disabled()
        page.locator("input[type=file]").set_input_files(
            {"name":"sample.xml","mimeType":"application/xml","buffer":xml.encode()})
        assert button.is_disabled()
        page.get_by_label("Je confirme que ce fichier").check()
        with page.expect_response("**/sources/validate-feed") as check:
            button.click()
        assert check.value.ok and check.value.json()["qualification"]["validated_version"] == 1
        page.locator(".sourceRow").filter(has_text="Lab "+lang).get_by_text("Flux validé · v1").wait_for()
    assert not dashboard()["publications"] and dashboard()["campaign"] is None
    print("PASS validation RSS et Atom sans publication")
    click("Campagne")
    for cycle, expected in enumerate(((6,0,0), (0,1,5), (0,0,6)), 1):
        if cycle == 1:
            click("Tout sélectionner")
        page.get_by_label("Du", exact=True).fill("2026-12-30")
        page.get_by_label("Au", exact=True).fill("2026-12-30")
        click("Contrôler ma sélection")
        page.get_by_text("Sélection prête", exact=True).wait_for()
        with page.expect_response("**/api/v1/campaigns") as start:
            click("Confirmer le lancement")
        assert start.value.status == 202
        page.get_by_text("Bilan à examiner", exact=True).wait_for()
        board = dashboard()
        assert board["campaign"]["period"]==dict(start="2026-12-30",end="2026-12-30")
        jobs = board["campaign"]["jobs"]
        assert all(job["counts"].get("matched")==2 for job in jobs),jobs
        assert len(jobs) == 3 and all(j["state"]=="done" and j["counts"]["pages"]==1 for j in jobs), jobs
        counts = tuple(sum(j["counts"][k] for j in jobs) for k in ("new","changed","same"))
        assert counts == expected, counts
        items = board["publications"]
        assert len(items) == len({i["url"] for i in items}) == 6
        assert {i["language"] for i in items} == {"fr","ar","en"}
        assert all(i["published"]=="2026-12-30" and not i["excerpt"] for i in items)
        assert "SECRET-LAB" not in str(items)
        click("Publications")
        for title in ("Transport 1" + (" corrigé" if cycle>1 else ""), "النقل 2", "Shipping 2"):
            page.locator(".headline").filter(has_text=title).first.click()
            page.get_by_role("heading", name=title, exact=True).wait_for()
        click("Campagne")
        click("Clôturer")
        page.get_by_text("Préparer une campagne", exact=True).wait_for()
        assert dashboard()["campaign"] is None and len(dashboard()["publications"])==6
        print("PASS", cycle, counts)
    click("Déconnexion")
    browser.close()
