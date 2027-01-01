"""Read-only checks against actual catalogue and publications, no campaign launch."""
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.set_default_timeout(25000)
    base = "http://127.0.0.1:3170"
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)[:120]))
    page.goto(base)
    page.locator("[name=username]").fill(os.environ.get("INITIAL_USERNAME", "admin"))
    page.locator("[name=password]").fill(os.environ["INITIAL_PASSWORD"])

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def width():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.locator("h1").first.inner_text()

    click("Se connecter →")
    page.get_by_text("Règles actives").wait_for()
    data = page.request.get(base+"/api/v1/dashboard").json()
    sites = page.request.get(base+"/api/v1/sources/catalogue").json()
    active = [s for s in sites if not s["archived"]]
    page.on("request", lambda r: errors.append(r.method+" unexpected request")
            if not r.url.startswith(base+"/") or (r.method != "GET" and not (
                r.method=="POST" and r.url==base+"/api/v1/campaigns/preview")) else None)
    assert page.locator("#nav button").count() == 6
    page.locator(".ops .split button.line").first.click()
    page.locator(".sourceRow").first.wait_for()
    group = page.get_by_label("Groupe métier").input_value()
    assert group and page.locator(".sourceRow").count()==sum(s["group"]==group for s in active)
    click("Réinitialiser")
    rows = page.locator(".sourceRow")
    assert rows.count() == data["catalogue_count"]
    page.locator(".sourceView thead button").first.click()
    click("Compact")
    rows.first.locator("td:nth-child(2) button").click()
    page.get_by_role("dialog").get_by_role("button", name="Fermer").click()
    for site in active:
        q = site.get("qualification") or {}
        if q.get("rights") == "denied" or not any(
            section.get("format") in ("rss", "atom") for section in q.get("sections", [])
        ):
            continue
        page.get_by_title(site["name"]+" · "+site["url"], exact=True).click()
        page.get_by_role("dialog").get_by_role("button",name="Qualifier",exact=True).click()
        page.get_by_role("heading", name="3. Validation technique du flux").wait_for()
        assert page.get_by_role("button", name=f"Valider la version {q['version']}").is_disabled()
        assert page.locator("input[type=file]").count() == 1
        assert page.get_by_role("button",name="Vérifier le flux par URL").is_disabled()
        click("Retour au catalogue")
        print("OK validation hors ligne, sans envoi")
        break
    for site in active:
        if site.get("qualification") or (site.get("research") or {}).get("compatibility") != "Non testée":
            continue
        page.get_by_title(site["name"]+" · "+site["url"], exact=True).click()
        page.get_by_role("dialog").get_by_role("button",name="Qualifier",exact=True).click()
        page.get_by_text("Pour proposer des sélecteurs avec Scrapy",exact=False).wait_for(timeout=5000)
        click("Ajouter une rubrique")
        page.get_by_label("Chemin de la liste", exact=True).wait_for(timeout=5000)
        root = page.get_by_label("Dossier des articles (facultatif)", exact=True)
        assert root.is_visible() and not root.evaluate("el => el.required")
        click("Retirer cette rubrique")
        click("Retour au catalogue")
        print("OK rubrique HTML et dossier distinct, sans envoi")
        break
    for site in active:
        q = site.get("qualification") or {}
        sections = q.get("sections", [])
        if (len(sections) != 1 or sections[0].get("format") != "html"
                or q.get("rights") != "pending" or site["excerpt"] or site["kind"] == "both"
                or site["pages"] < 2 or sections[0].get("next_page")
                or (site.get("research") or {}).get("compatibility") == "Incompatible"):
            continue
        page.get_by_title(site["name"]+" · "+site["url"], exact=True).click()
        page.get_by_role("dialog").get_by_role("button",name="Qualifier",exact=True).click()
        page.get_by_role("heading",name="4. Qualification HTML sur Ubuntu").wait_for(timeout=5000)
        assert page.get_by_label("Chemin de la liste",exact=True).input_value() == sections[0]["path"]
        assert page.locator("input[type=file]").count() == 2
        assert page.get_by_role("button",name="Analyser avec Scrapy").is_disabled()
        click("Depuis une URL")
        assert page.get_by_label("URL HTTPS de l’article").is_disabled()
        assert page.get_by_role("button",name="Vérifier cette URL").is_disabled()
        click("Fichiers locaux")
        click("Retour au catalogue")
        print("OK brouillon HTML et verrou URL",site["name"])
    limit = data["limits"]["sources"]
    for i in range(min(limit, len(active))):
        rows.nth(i).get_by_role("checkbox").check()
    click("Préparer la sélection →")
    page.get_by_text(f"{min(limit,len(active))} source(s) sélectionnée(s)", exact=True).wait_for()
    assert page.get_by_role("button", name="Contrôler ma sélection").is_enabled()
    group = page.get_by_label("Groupe du catalogue")
    if any(s["group"]=="Veille RSS" for s in active):
        group.select_option(value="Veille RSS")
        expected=[s for s in active if s["group"]=="Veille RSS"]
        if 0 < len(expected) <= limit:
            from datetime import date
            start=page.get_by_label("Du",exact=True).input_value()
            end=page.get_by_label("Au",exact=True).input_value()
            assert (date.fromisoformat(end)-date.fromisoformat(start)).days == 9
            with page.expect_response(base+"/api/v1/campaigns/preview") as result:
                click("Contrôler ma sélection")
            report = result.value.json()
            assert set(report["ids"])=={s["id"] for s in expected}
            assert report["period"]==dict(start=start,end=end)
            confirm=page.get_by_role("button",name="Confirmer le lancement")
            confirm.wait_for()
            if not report["ready"]:
                assert confirm.is_disabled()
            click("Sans filtre de date")
            assert not confirm.count()
            click("10 derniers jours")
            page.get_by_label("Du",exact=True).fill(end)
            with page.expect_response(base+"/api/v1/campaigns/preview") as result:
                click("Contrôler ma sélection")
            assert result.value.json()["period"]==dict(start=end,end=end)
            print("OK dates", start,end,len(report["ids"]),report["eligible"],report["ready"])
    click("Publications")
    library = page.locator(".pub")
    assert library.locator(".headline").count() == min(len(data["publications"]),50)
    if data["publications"]:
        title = library.locator(".readbody h2").inner_text()
        assert title in [row["title"] for row in data["publications"]]
        assert not library.locator(".art").count()
        assert library.locator(".tabbar button").nth(2).locator("em").inner_text() == str(
            sum(p["favorite"] for p in data["publications"]))
        click("Réinitialiser")
        click("Tableau")
        library.locator(".wide table").wait_for()
        click("Lecture")
        page.get_by_label("Recherche", exact=True).fill(title)
        assert library.locator(".headline").count() >= 1
        click("Réinitialiser")
    for name in ("Planification", "Infrastructure", "Sources", "Vue d’ensemble", "Campagne", "Publications"):
        click(name)
        if name=="Infrastructure":
            page.get_by_text("Serveur Ubuntu",exact=True).wait_for()
            click("Figer")
            click("Reprendre")
        if name=="Sources":
            rows.first.wait_for()
        if name=="Campagne":
            page.get_by_text(f"{min(limit,len(active))} source(s) sélectionnée(s)", exact=True).wait_for()
        for w in (1440, 1024, 390, 360):
            page.set_viewport_size({"width": w, "height": 844})
            width()
        print("OK", name)
    assert not errors, errors
    click("Déconnexion")
    browser.close()
