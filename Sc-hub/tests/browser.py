#!/usr/bin/env python3
"""Portal checks. No creation of test records on the workstation."""

import os
import sys

from playwright.sync_api import sync_playwright

if set(sys.argv) & {"--catalogue", "--register", "--launch"}:
    raise SystemExit("Écriture de test interdite sur le portail.")
config = os.environ
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(12000)
    page.on("pageerror", lambda e: print(str(e)[:120]))
    page.on("response", lambda r: print(r.status, r.url) if r.status >= 400 else None)
    page.goto("http://127.0.0.1:3170/")
    page.locator("[name=username]").fill(config.get("INITIAL_USERNAME", "admin"))
    page.locator("[name=password]").fill(config["INITIAL_PASSWORD"])

    def click(label):
        page.get_by_role("button", name=label, exact=True).click()

    click("Se connecter →")
    page.get_by_text("Règles actives").wait_for()
    print("Authentication OK")
    click("Campagne")
    if "--feeds" in sys.argv:
        click("Sources")
        for domain, language, title in [
            ("www.wto.org", "fr", "Test de titre"),
            ("www.imo.org", "ar", "اختبار"),
            ("www.irena.org", "en", "Test headline"),
        ]:
            page.get_by_label("Rechercher une source").fill(domain)
            page.locator(".sourceRow td:nth-child(2) button").first.click()
            page.get_by_role("dialog").get_by_role("button", name="Qualifier", exact=True).click()
            page.get_by_text("Tester un flux RSS ou Atom hors ligne", exact=True).click()
            box = page.get_by_label("XML du flux")
            panel = page.locator("details").filter(has=box)
            observed = []
            def track(request):
                if (request.method, request.url) != ("GET", "http://127.0.0.1:3170/api/v1/dashboard"):
                    observed.append((request.method, request.url.split("?")[0]))
            page.on("request", track)
            def check(xml, expected):
                box.fill(xml)
                click("Analyser le flux")
                result = panel.get_by_role("status").inner_text()
                assert expected in result, result
            url = "https://" + domain + "/test/article"
            item = f"<item><title>{title}</title><link>{url}</link><pubDate>Thu, 31 Dec 2026 10:00:00 GMT</pubDate></item>"
            rss = f'<rss version="2.0"><channel><language>{language}</language>{item}{item}</channel></rss>'
            check(rss,"1 lien(s) distinct(s) conforme(s) · 1 doublon(s) · 0 à revoir")
            check(rss.replace("31 Dec","31 Feb"), "date absente ou invalide")
            check(rss.replace("https://","http://"), "lien HTTPS simple")
            check(rss.replace(domain,"example.invalid"), "lien HTTPS simple")
            check(rss.replace("/test/article","/test/article?x=1"), "lien HTTPS simple")
            check(rss.replace("<language>", "<language>zz"), "langue à confirmer")
            check('<!DOCTYPE rss SYSTEM "https://example.invalid/external">'+rss, "XML refusé")
            check("<rss>", "XML illisible")
            atom = f'<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{language}"><entry><title>{title}</title><link href="{url}"/><updated>2026-12-31T12:00:00Z</updated></entry></feed>'
            check(atom,"1 lien(s) distinct(s) conforme(s) · 0 doublon(s) · 0 à revoir")
            check(atom.replace("2026-12-31","2026-02-30"),"date absente ou invalide")
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            click("Effacer le XML")
            assert not box.input_value() and not panel.get_by_role("status").count()
            page.remove_listener("request",track)
            assert not observed, observed
            page.set_viewport_size({"width":1280,"height":720})
            click("Retour au catalogue")
            print("Offline RSS/Atom OK",domain,language)
        click("Campagne")
    if "--research" in sys.argv:
        requests = []
        page.on("request", lambda r: requests.append(r.method)
                if r.method != "GET" or not r.url.startswith("http://127.0.0.1:3170/") else None)
        click("Sources")
        cards = page.locator(".siteList .sourceRow")
        page.get_by_role("button", name="Dossier", exact=True).first.wait_for()
        count = cards.count()
        assert count > 0
        click("Filtres")
        page.get_by_label("Canal", exact=True).select_option("RSS")
        assert cards.count() <= count
        page.locator(".facets button").click()
        page.locator(".metrics button").filter(has_text="Incompatibles").click()
        assert cards.count() <= count
        page.locator(".facets button").click()
        page.set_viewport_size({"width":390,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.get_by_label("Langue", exact=True).select_option("ar")
        assert cards.count() >= 2
        cards.first.get_by_role("button", name="Dossier", exact=True).click()
        pane = page.get_by_role("dialog")
        pane.get_by_text("Intérêt pour la veille", exact=True).wait_for()
        for tab in ("Rubriques","Canaux","Droits et champs","Références","Revue","Synthèse"):
            pane.get_by_role("button", name=tab, exact=True).click()
            assert pane.evaluate("e=>e.scrollWidth <= e.clientWidth"), tab
        click("Corriger le dossier")
        pane.locator("textarea").first.fill("Test local sans écriture")
        click("Annuler")
        click("Fermer")
        assert not requests
        page.set_viewport_size({"width":1280,"height":720})
        click("Campagne")
        print("Research OK, no writes or external requests")
    if "--pilot" in sys.argv:
        panel = page.locator("article.preview")
        click("Vérifier le pilote prioritaire")
        report = panel.get_by_role("note")
        report.get_by_text("Lancement bloqué", exact=True).wait_for()
        limits = page.request.get("http://127.0.0.1:3170/api/v1/dashboard").json()["limits"]
        assert panel.get_by_role("button", name="Confirmer le lancement").is_disabled()
        panel.locator("summary").click()
        for index in range(limits["sources"]):
            panel.locator(".candidates label").nth(index).get_by_role("checkbox").check()
        click("Contrôler ma sélection")
        report.get_by_text("Lancement bloqué", exact=True).wait_for()
        assert f"0 / {limits['sources']} admissibles" in report.inner_text()
        assert panel.get_by_role("button", name="Confirmer le lancement").is_disabled()
        assert "Atlas" not in page.locator("main").inner_text()
        print(report.inner_text())
        page.set_viewport_size({"width":390,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.set_viewport_size({"width":1280,"height":720})
        click("Planification")
        page.get_by_text("La planification est suspendue pendant le pilote manuel.").wait_for()
        click("Campagne")
    if "--qualification" in sys.argv:
        click("Sources")
        page.locator(".sourceRow td:nth-child(2) button").first.click()
        page.get_by_role("dialog").get_by_role("button", name="Qualifier", exact=True).click()
        click("Ajouter une rubrique")
        page.get_by_label("Nom de rubrique").fill("Exemple")
        page.get_by_label("Chemin sur ce domaine").fill("/exemple/")
        page.get_by_label("Liens des articles").fill("article a")
        page.get_by_label("Titre", exact=True).fill("h1")
        page.get_by_label("Date", exact=True).fill("time")
        page.get_by_text("3. Tester les sélecteurs hors ligne", exact=True).click()
        page.get_by_label("HTML de la liste").fill('<article><a href="/article">Atlas</a></article>')
        page.get_by_label("HTML de l’article").fill("<h1>Atlas</h1><time>2026-12-01</time>")
        with page.expect_response("**/sources/simulate") as simulation:
            click("Tester le plan")
        assert simulation.value.json()["matched"]
        page.get_by_text("Correspondances trouvées sur l’échantillon").wait_for()
        page.get_by_text("Liens distincts retenus · 1").wait_for()
        page.get_by_label("HTML de l’article").fill("<h1>تجربة</h1><time>2026-02-30</time>")
        click("Tester le plan")
        page.get_by_text("Date invalide.", exact=False).wait_for()
        page.set_viewport_size({"width":390, "height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        click("Retour au catalogue")
        click("Campagne")
        page.set_viewport_size({"width":1280,"height":720})
        print("Offline simulation OK")
    if "--preview" in sys.argv:
        # Read-only verification against the active catalogue, no campaign POST.
        writes = []
        page.on("request", lambda r: writes.append(r.method) if r.method != "GET" else None)
        data = page.request.get("http://127.0.0.1:3170/api/v1/sources/catalogue").json()
        active = [s for s in data if not s["archived"]]
        assert active and all(isinstance(s["blockers"], list) for s in active)
        panel = page.locator("article.preview")
        click("Tout sélectionner")
        budget = panel.get_by_role("status")
        assert f"{sum(min(10,s['pages']) for s in active)} pages maximum" in budget.inner_text()
        group = page.get_by_label("Groupe du catalogue")
        groups = sorted({s["group"] for s in active})
        for name in groups:
            group.select_option(value=name)
            expected = [s for s in active if s["group"] == name]
            assert panel.locator("input:checked").count() == len(expected)
            assert f"{sum(min(10,s['pages']) for s in expected)} pages maximum" in budget.inner_text()
        first = panel.locator("input").first
        first.uncheck()
        assert panel.locator("input:checked").count() == len(expected)-1
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        click("Modifier la sélection →")
        page.get_by_label("Langue", exact=True).select_option("en")
        assert not writes
        print("Preview OK", len(active), len(groups), sum(min(10,s["pages"]) for s in active))
        click("Campagne")
    if "--infra" in sys.argv:
        with page.expect_response("**/infrastructure/status") as result:
            click("Infrastructure")
        assert result.value.ok
        state = result.value.json()
        assert state["database"] and state["clock"]
        page.get_by_text("Serveur Ubuntu", exact=True).wait_for()
        print("Infrastructure OK", state)
        if "--verify-privacy" in sys.argv:
            assert state["privacy"]["catalogue_transport"], "Lecteur indisponible"
            with page.expect_response("**/infrastructure/verify") as check:
                click("Vérifier maintenant")
            assert check.value.status == 202
            # HTTP 202 confirms only the request. Require a new verdict from Ubuntu.
            previous = state["privacy"]["last_verified"]
            for _ in range(19):
                page.wait_for_timeout(2000)
                result = page.request.get("http://127.0.0.1:3170/api/v1/infrastructure/status")
                assert result.ok
                privacy = result.json()["privacy"]
                assert privacy["collection_allowed"] == privacy["outbound_policy_active"]
                assert privacy["collector_isolated"] is True
                if privacy["last_verified"] and privacy["last_verified"] != previous:
                    print("Fresh gateway verdict", privacy["last_verified"], privacy["reason"])
                    assert privacy["gateway_available"] is True, "Gateway check failed"
                    assert privacy["transport_mode"] == "feeds"
                    assert all(privacy[k] is True for k in ("dns_verified","direct_access_blocked",
                        "collection_allowed","catalogue_transport")), "Reader proof incomplete"
                    break
            else:
                raise AssertionError("No fresh gateway verdict within 38 seconds")
        click("Campagne")
    print(page.locator("main").inner_text()[:450])
    click("Déconnexion")
    page.locator("[name=password]").wait_for()
    browser.close()
